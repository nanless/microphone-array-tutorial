🌐 [简体中文](../chapters/02_basics-signal-model.md) ｜ **English**

> Chapter 2 · [Overview](00_overview.md) | Previous: [Chapter 1](01_problem-definition.md) | Next: [Chapter 3](03_array-geometry.md)

---

## 2. Basics: What Happens When Sound Reaches an Array

> **Prerequisites & Three-Unit Pace**: Before starting this chapter, complete **[Chapter 0 · Gate 1B (Time–Frequency & Complex Vectors)](00_math-foundations.md#sec-0-2)**. The chapter flows through three units—*Unit A (Delay Model) → Unit B (Reverberation & STFT Covariance) → Unit C (Beampattern)*—each closing with a plain-language self-check; sections tagged `[★★ Advanced]` may be skipped on a first pass:
>
> 1. **Unit A (§2.1–2.3 · Delay Model)**: Lock in the "closer → earlier → phase lead" sign rule, near- vs. far-field intuition, and narrowband steering vectors.
> 2. **Unit B (§2.4–2.5 · Reverberation & STFT Covariance)**: Master RIR stages, $T_{60}$ vs. DRR, the STFT musical-staff grid, and spatial covariances (with real 16-mic river recordings).
> 3. **Unit C (§2.6 · Beampattern, plus §2.7 Advanced Near-Field)**: Read HPBW, SLL, DI, WNG, and the half-wavelength aliasing limit, then explore `[★★ Advanced]` spherical steering as needed.

<a name="sec-2-1"></a>

### 2.1 The Core Physical Fact: The Same Sound Reaches Different Microphones at Different Instants

Microphone arrays can localize talkers and enhance speech from one physical starting point: sound waves from a single source travel slightly different path lengths before reaching differently positioned microphones.

Following the chain *geometric path difference → propagation time delay → frequency-domain complex phase → multichannel statistical matrices → beampattern metrics*, this chapter first turns free-field direct sound into a verifiable linear-algebraic model, then introduces room reflections and short-time spectral representations, noting both when each idealization holds and how real recordings depart from it.

<a name="sec-2-1-1"></a>

#### 2.1.1 Fixing Coordinate Axes and TDOA Signs Upfront

Throughout this book's worked examples, we adopt a nominal speed of sound $c\approx343\ \mathrm{m/s}$, corresponding to dry air at roughly $20\ ^\circ\mathrm{C}$. Ambient temperature, humidity, and gas composition shift sound speed; precision formulas with validity ranges appear in [Cramer (1993), *JASA* 93(5)](https://doi.org/10.1121/1.405827).

Consider two microphones spaced $d=4\ \mathrm{cm}$ apart. When sound travels along the line joining the pair, the wavefront hits the nearer sensor first and the farther sensor later, reaching a maximum delay magnitude of $0.04/343\approx0.1166\ \mathrm{ms}$; when sound arrives perpendicular to the baseline, both sensors receive the wavefront simultaneously with zero delay. This arrival-time offset is the **Time Difference of Arrival (TDOA)**.

Because sign slips on delays and phases are the easiest mistake in array math, we lock down one consistent geometric convention before writing our first equation (for trigonometry and 3D direction cosines, see [Chapter 0 §0.1](00_math-foundations.md#sec-0-1)). Place microphone 1 at origin $x=0$ and microphone 2 at $x=d>0$; define **broadside** perpendicular to the baseline as $\theta=0^\circ$, with positive azimuth $\theta$ measured clockwise from $+y$ toward $+x$ (tilting toward microphone 2). Let unit vector $\vec u(\theta)$ point from the array toward the source so the wave propagates along $-\vec u(\theta)$, and define signed pairwise TDOA as $\tau_{ij}=t_i-t_j$.

Under this convention, whenever $\theta>0^\circ$, microphone 2 sits closer to the source so $t_2<t_1$, giving $\tau_{21}=t_2-t_1<0$ and $\tau_{12}=t_1-t_2>0$. Under a plane-wave model, dropping a perpendicular from microphone 1 onto the ray passing through microphone 2 forms a right triangle of hypotenuse $d$ whose angle between baseline and wavefront equals $\theta$; the opposite leg is therefore $d\sin\theta$, and dividing by $c$ gives the signed pairwise TDOAs:

$$\begin{aligned}
\tau_{12}&=t_1-t_2=\frac{d\sin\theta}{c},\\
\tau_{21}&=t_2-t_1=-\frac{d\sin\theta}{c}.
\end{aligned}$$

Here $d$ is inter-microphone spacing ($\mathrm{m}$), $\theta$ is source azimuth, and $c$ is sound speed ($\mathrm{m/s}$). When only magnitude matters, $|\tau_{12}|=d|\sin\theta|/c$ suffices; once substituted into equations distinguishing left from right, signs must stay intact. Keep one short mnemonic handy across the entire book: **"Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)"**—whichever microphone sits closer to the source receives the wavefront earlier (negative relative delay) and exhibits a positive frequency-domain phase lead in §2.3.

In the horizontal plane, $\theta=0^\circ$ is broadside (simultaneous arrival, zero delay), while **endfire** along the baseline corresponds to $\theta=\pm90^\circ$, where path difference reaches the full spacing $d$ and TDOA attains its maximum magnitude.

Unless stated otherwise, all horizontal azimuths in later chapters keep this convention. Three-dimensional elevation is denoted $\phi_{\mathrm{el}}$ (positive upward toward $+z$), while sensor polar angles and spherical-harmonic colatitudes are stated locally. Papers measuring angles from the array axis instead write $\Delta\tau=d\cos\theta/c$ (shifted by $90^\circ$), so always check zero-angle origin and rotation sense across references.

![Figure 2 Geometric origin of propagation delay and azimuth sign convention](../figures_en/fig02_dsin_geometry.png)

Read Figure 2 across its three panels to anchor these geometric relations visually:

- **Panel (a) Oblique plane-wave incidence**: Microphone 1 sits at $x=0$ and microphone 2 at $x=4\ \mathrm{cm}$. The vertical dashed gray line marks broadside $\theta=0^\circ$, the red ray points toward a far-field source at positive azimuth $\theta$, slanted blue lines show equal-phase wavefronts, and orange arrows show propagation toward the lower left. Dropping a perpendicular from microphone 1 onto the ray through microphone 2 forms a right triangle of hypotenuse $d$ whose solid red leg equals the extra path $d\sin\theta$, giving $\tau_{12}=d\sin\theta/c>0$ and $\tau_{21}=-\tau_{12}<0$.
- **Panel (b) Broadside incidence ($\theta=0^\circ$)**: Horizontal wavefronts strike both sensors simultaneously, yielding zero path difference and $\tau_{12}=0$.
- **Panel (c) Positive endfire incidence ($\theta=90^\circ$)**: Vertical wavefronts sweep leftward from microphone 2 to microphone 1 along the baseline, stretching path difference to $d$ and attaining $\tau_{12}=d/c$.

<a name="sec-2-1-2"></a>

#### 2.1.2 Discrete Sampling, Clock Synchronization, and Sound-Speed Mismatch

Digital hardware records discrete samples at fixed intervals rather than continuous waveforms. At $16\ \mathrm{kHz}$, adjacent samples lie $1/16000=62.5\ \mathrm{\mu s}$ apart, during which sound travels roughly $343\times62.5\times10^{-6}\approx2.14\ \mathrm{cm}$. Across a $4\ \mathrm{cm}$ pair, the maximum physical TDOA is only $\approx 116.6\ \mathrm{\mu s}$—less than two sample periods.

Picking cross-correlation peaks strictly at integer sample lags would quantize the entire hemisphere into just a few coarse bearings, so practical localizers use **subsample TDOA estimation**—via parabolic or sinc interpolation, zero-padded upsampling, or frequency-domain cross-phase slope fitting ([Chapter 4 §4.2](04_doa-estimation.md#sec-4-2)).

Likewise, avoid substituting two-point linear interpolation for higher-order fractional-delay filters in the time domain. Averaging two adjacent samples smooths out sharp edges: slowly varying low frequencies barely change, whereas rapidly alternating high frequencies partly cancel each other, applying a cosine low-pass filter $\cos(\pi f/f_s)$. At $4\ \mathrm{kHz}$ ($f_s=16\ \mathrm{kHz}$), it cuts channel magnitude by $-3.01\ \mathrm{dB}$ and collapses a $-48.66\ \mathrm{dB}$ null to $-10.67\ \mathrm{dB}$ (derivation and 8-tap windowed-sinc fix in Exercise [E02-20](#e02-20)).

**Real-Audio Clinic (G03 · Half-Sample Interpolation)**: Compare the same real Mandarin female speech shifted by $0.5$ sample via two-point linear interpolation vs. a 31-tap windowed-sinc kernel ($16\ \mathrm{kHz}$, shared export gain; lower volume first):

| Audio Clip (G03 · Shared Export Gain) | 4–7.5 kHz HF Change | Audible Phenomenon & Physics |
|---|---:|---|
| 1. [Half-Sample Linear Interp (Muffled Sibilants)](../assets/real_audio_clinic/audio/g03_half_sample_linear.wav) | **`-6.35 dB`** | Two-point averaging imposes a $\cos(\pi f/f_s)$ low-pass, visibly dulling female sibilants and air |
| 2. [Windowed-Sinc Fractional Delay (Transparent)](../assets/real_audio_clinic/audio/g03_half_sample_sinc.wav) | `-0.03 dB` | 31-tap windowed-sinc kernel delivers the same $0.5$-sample shift with flat, crisp highs |

Comparing microsecond delays also requires synchronized sampling clocks across channels. Integrated devices drive multichannel Analog-to-Digital Converters (ADCs) from one crystal oscillator, whereas distributed arrays of phones and laptops run on independent crystals. A $50\ \mathrm{ppm}$ relative clock offset accumulates $50\times10^{-6}\times3600=0.18\ \mathrm{s}$ of drift in one hour—over three orders of magnitude larger than acoustic TDOAs—requiring hardware clock sync or online Sampling Rate Offset (SRO) compensation ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)).

Even on one PCB sharing a master clock, analog filter tolerances, buffer muxing, or trace routing can introduce fixed inter-channel delays. Single-microphone amplitude calibration cannot detect timing offsets, so pre-deployment checks must verify inter-channel delay and phase consistency using a known acoustic source.

Mismatch between true ambient sound speed and the nominal software constant maps directly into angular bias. In $0\ ^\circ\mathrm{C}$ dry air ($c\approx 331\ \mathrm{m/s}$), a source at $\theta=60^\circ$ produces delay $\tau_{12}=d\sin 60^\circ/331$; inverting it with hardcoded $343\ \mathrm{m/s}$ gives

$$\begin{aligned}
\hat\theta&=\arcsin\!\left(\frac{343}{331}\sin 60^\circ\right)\\
&\approx63.8^\circ,
\end{aligned}$$

biasing the estimate toward endfire by $\approx 3.8^\circ$. Automotive cabins and outdoor arrays exposed to wide temperature swings typically read temperature sensors to update $c$ or jointly calibrate effective sound speed.

All path-difference expressions above assumed flat planar wavefronts. When a talker steps close to the array, spherical wavefront curvature and inter-sensor $1/r$ amplitude differences emerge, calling for a clear boundary between near-field and far-field models.

<a name="sec-2-2"></a>

### 2.2 Near Field and Far Field

<a name="sec-2-2-1"></a>

#### 2.2.1 What Spherical-Wave and Plane-Wave Models Each Retain or Omit

A point source in free space radiates expanding concentric spherical waves. Depending on source distance relative to array aperture, propagation models fall into two tiers:

- **Near-field model** (source close to the array): constant-phase wavefronts exhibit pronounced spherical curvature, source-to-sensor distances differ across the array, and received signals differ in **both arrival time and amplitude**;
- **Far-field model** (source range much larger than array aperture): the small patch of spherical wavefront hitting the array is nearly flat and approximated as a plane wave, sensor amplitudes are treated as equal, and inter-channel differences reduce to direction-dependent **relative time delays**.

Why does spherical-wave pressure amplitude decay strictly as $1/r$? Energy conservation makes this transparent: in lossless free space, total acoustic power $W$ radiated by an omnidirectional point source spreads uniformly across a sphere of area $4\pi r^2$, so intensity drops as $I(r)=W/(4\pi r^2)\propto 1/r^2$. Because intensity scales with squared pressure amplitude, pressure falls as $p\propto\sqrt{I}\propto 1/r$—doubling distance halves pressure and cuts intensity to one-quarter ($\approx -6.02\ \mathrm{dB}$ per doubling).

In the wave equation, write $\partial_r^2$ for taking two partial derivatives with respect to radius $r$ at fixed time $t$. A spherically symmetric free-field pressure wave satisfies the 3D wave equation $\nabla_r^2 p \triangleq \frac{1}{r^2}\partial_r\!\bigl(r^2\partial_r p\bigr) = c^{-2}\partial_t^2 p$, where $\nabla_r^2$ is the spherical radial Laplacian. Multiplying both sides by $r$ (the right-hand side becomes $c^{-2}\partial_t^2(rp)$ since $r$ does not depend on $t$) and applying the product rule to the left-hand side gives:

$$\begin{aligned}
r\nabla_r^2 p = \frac{1}{r}\partial_r\!\bigl(r^2\partial_r p\bigr)
&= \frac{1}{r}\bigl(2r\partial_r p + r^2\partial_r^2 p\bigr) \\
&= 2\partial_r p + r\partial_r^2 p
= \partial_r(p + r\partial_r p)
= \partial_r^2(rp),
\end{aligned}$$

which yields the 1D-form radial wave equation $\partial_r^2(rp) = c^{-2}\partial_t^2(rp)$. Setting $u(r,t)=rp=A\,s_0(t-r/c)$, the chain rule multiplies by $-1/c$ per $r$-derivative to give $u_{rr}=\frac{A}{c^2}s_0''(t-r/c)$ alongside $u_{tt}=A\,s_0''(t-r/c)$, satisfying $u_{rr}=c^{-2}u_{tt}$. Dividing by $r$ yields the outward spherical solution

$$p(r,t) = \frac{A}{r}\,s_0\!\left(t - \frac{r}{c}\right),$$

where $s_0(\cdot)$ is the emitted waveform and $A$ is a scale constant. Why does the minus sign in $t-r/c$ denote an **outward** wave? Tracking one wave crest holds $t-r/c = C$, or $r = c(t-C)$: as time $t$ increases, radius $r$ expands outward at speed $c$ (whereas $t+r/c$ shrinks inward). Together, $1/r$ and $r/c$ capture spreading loss and arrival delay.

<a name="sec-2-2-2"></a>

#### 2.2.2 Deriving Phase Tolerance from Path-Length Error

When can spherical waves safely be simplified into plane waves? Array literature widely cites the **Fraunhofer distance** $r_F=2D^2/\lambda$ (maximum aperture $D$, wavelength $\lambda=c/f$) as a reference scale for wavefront **phase curvature**. Deriving its geometry by hand reveals every assumption inside it.

Consider a centro-symmetric linear or planar aperture of half-aperture $a = D/2$ with a point source on the broadside normal at distance $r$ from the center:

1. **Exact spherical path-length difference**: A broadside plane wave hits center and edge sensors simultaneously, whereas a spherical wave travels $r$ to the center and $\sqrt{r^2+a^2}$ to the outermost sensor, leaving excess path $\Delta r=\sqrt{r^2+a^2}-r$.
2. **First-order Taylor expansion for $r\gg a$**: Factor out $r$, set $x=(a/r)^2\ll1$, and apply the first-order binomial approximation $\sqrt{1+x}\approx1+x/2$ from [Chapter 0 §0.2.1 Eq. (0-7)](00_math-foundations.md#sec-0-2-1):

    $$\begin{aligned}
    \Delta r &= \sqrt{r^2+a^2}-r
    = r\!\left(\sqrt{1+(a/r)^2}-1\right)\\
    &\approx r\cdot\frac{(a/r)^2}{2} = \frac{a^2}{2r}.
    \end{aligned}$$

3. **Applying the $\lambda/16$ phase-error tolerance**: Excess path $\Delta r$ creates phase error $2\pi\Delta r/\lambda$. Setting $\Delta r\le\lambda/16$ (limiting phase curvature error to $\pi/8=22.5^\circ$) gives

    $$\begin{aligned}
    \frac{a^2}{2r}\le\frac{\lambda}{16}
    \quad\Longrightarrow\quad r\ge\frac{8a^2}{\lambda}.
    \end{aligned}$$

    Substituting $a=D/2$ for a centered aperture yields $r\ge 2D^2/\lambda=r_F$; if the reference origin is off-center, keep maximum radius $a$ directly inside $8a^2/\lambda$.

Why pick $\lambda/16$ ($22.5^\circ$)? Take the center and one edge sensor and assume equal amplitudes. The two symmetric edge sensors are equidistant from a broadside source. The path-length difference calculated above is between the center and an edge.

Averaging their waves, which are misaligned by $\pi/8\ \mathrm{rad}$, using the real sum-to-product identity $\cos(\omega t)+\cos(\omega t-\pi/8)=2\cos(\pi/16)\cos(\omega t-\pi/16)$ gives a normalized amplitude of $\cos(\pi/16)\approx0.9808$, a $0.17\ \mathrm{dB}$ drop on a delay-and-sum mainlobe. Across a continuous uniform aperture, integrated loss is even smaller at $\approx 0.06\ \mathrm{dB}$ ([Chapter 0 §0.2.1](00_math-foundations.md#sec-0-2-1)).

This $\lambda/16$ tolerance stems from aperture antenna range testing (compare [ETSI ETR 273-1-1 Clause 7.2.3.1, p. 76](https://www.etsi.org/deliver/etsi_etr/200_299/2730101/01_60/etr_2730101e01p.pdf)). Adaptive beamformers steering deep cancellation nulls need tighter phase accuracy and correspondingly larger transition distances than $2D^2/\lambda$.

Without Taylor approximation, squaring both sides of $\sqrt{r^2+a^2}\le r+\lambda/16$ ($r\ge 0$) gives $r^2+a^2 \le r^2+\frac{\lambda r}{8}+\frac{\lambda^2}{256}$; canceling $r^2$ and solving for $r$ yields exact bound $r \ge \max\!\left(0,\; \frac{8a^2}{\lambda} - \frac{\lambda}{32}\right)$ (for tiny $a\le\lambda/16$, excess path stays below $\lambda/16$ even as $r\to 0$). Still, $r_F$ checks only broadside phase curvature—it replaces neither $r\gg D$ and $r\gg\lambda$ nor checks on $1/r_m$ amplitude ratios across sensors. Two examples highlight both pitfalls:

- On a compact $D=7\ \mathrm{cm}$ circular array at $1\ \mathrm{kHz}$ ($\lambda=0.343\ \mathrm{m}$), $r_F=2\times0.07^2/0.343\approx2.86\ \mathrm{cm}$. Yet lips at $3\ \mathrm{cm}$ completely violate $r\gg D$—sensor distances and $1/r_m$ amplitudes differ several-fold, so $r>2.86\ \mathrm{cm}$ does not justify a far-field plane-wave model.
- Conversely, on a $D=1.26\ \mathrm{m}$ conference-room linear array at $1\ \mathrm{kHz}$, $r_F=2\times1.26^2/0.343\approx9.26\ \mathrm{m}$. Inside a typical meeting room only a few meters wide, talkers remain permanently in the radiating near field, where plane-wave steering vectors incur notable curvature mismatch.

Fraunhofer distance is therefore a smooth scaling guide rather than an abrupt boundary. Before adopting a plane-wave model, check phase curvature at the highest operating frequency alongside $r/D$, dimensionless range $r/\lambda$ (often called "electrical distance" by analogy with antenna theory—unrelated to electricity, simply distance measured in wavelengths $\lambda$, just as $D/\lambda$ is "electrical size"), and inter-sensor amplitude ratios (tabulated in Exercise [E02-09](#e02-09)).

In close-talking headsets and handsets, picture three distinct acoustic zones: in the **reactive near field** (lips centimeters from a mic), air sloshes back and forth with the mouth before detaching into a traveling wave; in the **radiating Fresnel near field** (a meter or two from a large conference bar), waves travel outward yet stay noticeably curved; and in the **far field** (3 m from a small living-room speaker), local wavefronts are effectively flat.

In classical aperture field theory (Balanis, *Antenna Theory*, Ch. 2), the radiating Fresnel zone for large apertures spans $0.62\sqrt{D^3/\lambda} \le r < 2D^2/\lambda$. For an acoustically small monopole, once $\kappa r = 2\pi r/\lambda \lesssim 1$ ($\approx 36\ \mathrm{cm}$ at $150\ \mathrm{Hz}$, shrinking to $\approx 5.5\ \mathrm{cm}$ at $1\ \mathrm{kHz}$), the $1/r^2$ inertial velocity component overwhelms the $1/r$ traveling wave.

Just $r = 3\ \mathrm{cm}$ from the lips at $f = 150\ \mathrm{Hz}$, the near-field pressure-gradient component is **$12.1\times$ stronger** ($\approx +21.7\ \mathrm{dB}$) than the far-field wave—because pressure gradient grows as $1/r^2$ rather than $1/r$, close-talk pressure-gradient mics and differential arrays experience strong low-frequency bass boost, the **proximity effect** ([Chapter 5 §5.3](05_beamforming.md#sec-5-3)).

**[★★ Advanced] Linearized Momentum-Equation Derivation of the $12.1\times$ Proximity Factor (skippable on a first pass)**: To verify $1/(\kappa r)$ analytically, write single-frequency outward spherical pressure via [Chapter 0 §0.2.2](00_math-foundations.md#sec-0-2-2) as $p(r) = A\,e^{-\mathrm{j}\kappa r}/r$ ($\kappa = \omega/c = 2\pi/\lambda$). The linearized momentum equation $-\partial_r p = \mathrm{j}\omega\rho_0 v_r$ is simply **Newton's second law $F=ma$** for a tiny air parcel: pressure gradient $-\partial_r p$ is net force per unit volume, while $\rho_0\partial_t v_r = \mathrm{j}\omega\rho_0 v_r$ is mass density times acceleration. Applying the product rule with $\kappa/\omega=1/c$ and $1/\mathrm{j}=-\mathrm{j}$ yields:

$$\begin{aligned}
-\frac{\partial}{\partial r}\!\left(\frac{e^{-\mathrm{j}\kappa r}}{r}\right)
&=\left(\mathrm{j}\kappa + \frac{1}{r}\right)
\frac{e^{-\mathrm{j}\kappa r}}{r},\\
v_r(r)
&=\frac{1}{\mathrm{j}\omega\rho_0}\left(\mathrm{j}\kappa + \frac{1}{r}\right)p(r)
=\frac{1}{\rho_0}\left(\frac{\kappa}{\omega}+\frac{1}{\mathrm{j}\omega r}\right)p(r) \\
&=\frac{p(r)}{\rho_0 c}
\left(1 - \frac{\mathrm{j}}{\kappa r}\right).
\end{aligned}$$

The two bracketed terms split cleanly: the real unit term gives the in-phase $1/r$ traveling wave, while the imaginary $-\mathrm{j}/(\kappa r)$ term gives a $90^\circ$-quadrature reactive (inertial) component scaling as $p(r)/r \propto 1/r^2$. Both terms cross at equal magnitude precisely at electrical range $\kappa r = 2\pi r/\lambda = 1$, i.e., $r = c/(2\pi f)$. Substituting $r = 3\ \mathrm{cm} = 0.03\ \mathrm{m}$ and $f = 150\ \mathrm{Hz}$ gives $\kappa r = 2\pi\times 150\times 0.03 / 343 \approx 0.0824$ and

$$\frac{1}{\kappa r} \approx \mathbf{12.1}$$

($\approx +21.7\ \mathrm{dB}$), confirming the large close-talk low-frequency boost stated above.

![Figure 3 Near-field spherical-wave vs. far-field plane-wave acoustic models](../figures_en/fig03_near_far_field.png)

Figure 3 contrasts both propagation regimes visually:

- **Panel (a) Near-field spherical-wave model**: A red star marks an off-axis near-field point source, concentric blue arcs trace curved spherical wavefronts, and dashed orange rays show distances $r_1>r_2>r_3$ to three green microphones. Because both range and angle vary across sensors, the channels differ in nonlinear curvature delays and $1/r_m$ amplitudes, coupling range and bearing.
- **Panel (b) Far-field plane-wave model**: When the source moves far enough away, wavefronts intercepted locally straighten into parallel blue lines orthogonal to the red propagation vector, sweeping across all three sensors with nearly equal amplitudes and purely direction-dependent linear delays—the physical premise of §2.3.

> **Bridge to Near-Field Refinement**: This section gives the physical intuition and scale checks separating near and far fields; §§2.3–2.6 follow the far-field plane-wave core through steering vectors, room acoustics, STFT covariances, and beampattern metrics. The quantitative spherical steering vector with $1/r_m$ amplitude ratios, second-order Fresnel curvature expansion, and endfire degeneracy appear in **[§2.7 (Advanced Refinement)](#sec-2-7)** at the end of this chapter.

<a name="sec-2-3"></a>

### 2.3 Signal Model: Casting Staggered Arrival Times into Mathematics

Rather than memorizing a wall of symbols up front, every variable below is defined right where it enters. Just remember one book-wide typographic rule: **lightface italics** denote scalars ($s,\tau,f$, and single-bin spectra $X(f)$), **overhead arrows** denote column vectors ($\vec x,\vec a,\vec w$), **bold upright capitals** denote matrices ($\mathbf R,\mathbf I$), **upright $\mathrm{j}$** is the imaginary unit, $^\top$ is transpose, and $^H$ is Hermitian conjugate transpose. Consult the [Appendix A Master Notation Table](16_appendix-symbols-math.md#sec-16-1) anytime for full cross-chapter lookup.

With notation locked down, we turn geometric delays from §2.1 into a multichannel frequency-domain equation in three steps: write per-sensor time waveforms, convert time shifts into complex phase rotations, and stack all $M$ channels into a column vector.

<a name="sec-2-3-1"></a>

#### 2.3.1 Time Domain: Relative Time Shifts Across Microphones

Under a single far-field free-field source with sensor coordinates $\vec r_m$ ($m=1,2,\dots,M$), designate microphone 1 as the reference sensor and define each sensor's signed arrival delay relative to microphone 1 as $\tau_{m1}=t_m-t_1$. By plane-wave geometry (§2.1), the inner product $(\vec r_m-\vec r_1)^\top\vec u$ measures **how many meters closer toward the source** microphone $m$ sits relative to microphone 1; sitting closer means earlier arrival, placing a minus sign in front of relative delay:

$$\tau_{m1}=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c}.$$

Plug our two-microphone coordinates from §2.1 into this dot product to check agreement with trigonometry: in the horizontal plane with $\vec r_1=[0,0]^\top$, $\vec r_2=[d,0]^\top$ ($\vec r_2-\vec r_1=[d,0]^\top$), and clockwise azimuth $\theta$ from $+y$ toward $+x$ giving $\vec u(\theta)=[\sin\theta,\cos\theta]^\top$, componentwise multiplication yields

$$\begin{aligned}
(\vec r_2-\vec r_1)^\top\vec u(\theta)
&=d\cdot\sin\theta+0\cdot\cos\theta=d\sin\theta,
\end{aligned}$$

recovering $\tau_{21}=-(d\sin\theta)/c$ identically. On a Uniform Linear Array (ULA) arrayed along $+x$, any $\theta>0^\circ$ yields $\tau_{m1}<0$ for all $m>1$—sensors farther right receive the wavefront progressively earlier.

Taking direct arrival at microphone 1 as our waveform reference, the continuous-time signal observed at microphone $m$ reads

$$x_m(t) = s(t - \tau_{m1}) + v_m(t).$$

Check each physical quantity carefully:

- $x_m(t)$ is the waveform captured at channel $m\in\{1,\dots,M\}$ at continuous time $t$;
- $s(t)$ is the clean direct target waveform at reference microphone 1—absorbing bulk source-to-mic-1 propagation delay and $1/r$ attenuation once and for all, so under equal-amplitude far-field propagation it carries no subscript $m$ and appears on other sensors as shifted copy $s(t-\tau_{m1})$;
- $\tau_{m1}$ is the signed arrival delay ($\mathrm{s}$) of microphone $m$ relative to microphone 1, varying with source bearing (with $\tau_{11}=0$ identically);
- $v_m(t)$ lumps ambient background noise and sensor self-noise on channel $m$.

In the time domain, unknown bearing information $\tau_{m1}$ sits trapped inside the argument of unknown waveform $s(t-\tau_{m1})$, preventing clean algebraic separation of direction from source waveform. Taking the Fourier transform pulls time shifts out of the argument as multiplicative complex phase factors.

<a name="sec-2-3-2"></a>

#### 2.3.2 Frequency Domain: Phase Factors via Change of Variables

We adopt the forward continuous-time Fourier transform (complex phasors and Fourier properties are reviewed in [Chapter 0 §0.2](00_math-foundations.md#sec-0-2)); with $\omega=2\pi f$, the kernel reads $e^{-\mathrm{j}2\pi ft}=e^{-\mathrm{j}\omega t}$:

$$\begin{aligned}
X(f)&=\int_{-\infty}^{\infty}
x(t)e^{-\mathrm{j}2\pi ft}\,\mathrm{d}t.
\end{aligned}$$

Now apply this integral directly to a waveform delayed by $\tau_m$ seconds, $s(t-\tau_m)$. Introduce the change of variables $u=t-\tau_m$, so $t=u+\tau_m$, $\mathrm{d}t=\mathrm{d}u$, and the integration limits remain $-\infty$ to $+\infty$. Factoring the constant exponential $e^{-\mathrm{j}2\pi f\tau_m}$ outside the integral over $u$ gives:

$$\begin{aligned}
\mathcal{F}\{s(t-\tau_m)\}
&=\int_{-\infty}^{\infty} s(t-\tau_m)\,e^{-\mathrm{j}2\pi ft}\,\mathrm{d}t\\
&=\int_{-\infty}^{\infty} s(u)\,e^{-\mathrm{j}2\pi f(u+\tau_m)}\,\mathrm{d}u\\
&=e^{-\mathrm{j}2\pi f\tau_m}\int_{-\infty}^{\infty} s(u)\,e^{-\mathrm{j}2\pi fu}\,\mathrm{d}u\\
&=e^{-\mathrm{j}2\pi f\tau_m}\,S(f)
=e^{-\mathrm{j}\omega\tau_m}\,S(f).
\end{aligned}$$

Matching [Chapter 0 §0.2.2 Eq. (0-10)](00_math-foundations.md#sec-0-2-2), delaying a signal by $\tau_m$ multiplies its spectrum by a unit-modulus phase factor. Recall our §2.1.1 mnemonic **"Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)"**: lagging the reference ($\tau_m>0$) produces a negative phase lag $-2\pi f\tau_m$, whereas arriving earlier ($\tau_m<0$) flips the double negative into a positive phase lead.

Double-check directly on a real cosine $s(t)=\cos(2\pi ft)$: delaying by $\tau$ gives

$$\begin{aligned}
s(t-\tau)&=\cos\bigl(2\pi f(t-\tau)\bigr)
=\cos(2\pi ft - 2\pi f\tau)\\
&=\operatorname{Re}\!\bigl\{e^{-\mathrm{j}2\pi f\tau}
e^{+\mathrm{j}2\pi ft}\bigr\}.
\end{aligned}$$

Under DSP forward kernel $e^{-\mathrm{j}2\pi ft}$ and inverse kernel $e^{+\mathrm{j}2\pi ft}$, *later arrival $\tau>0$ always carries negative phase lag $e^{-\mathrm{j}2\pi f\tau}$*. When reading physical acoustics monographs that adopt harmonic synthesis factor $e^{-\mathrm{j}\omega t}$, keep in mind that delay exponents and steering-vector conjugates flip sign globally relative to DSP convention.

Geometrically, Euler's formula $e^{\mathrm{j}\phi}=\cos\phi+\mathrm{j}\sin\phi$ shows that $e^{-\mathrm{j}2\pi f\tau}$ has unit modulus $\sqrt{\cos^2(2\pi f\tau)+\sin^2(2\pi f\tau)}=1$—**a unit-length rotating phasor on the complex unit circle**. For $f>0$, positive lag $\tau>0$ rotates the phasor *clockwise* by $2\pi f\tau\ \mathrm{rad}$, whereas negative lag $\tau<0$ (early arrival) rotates it *counterclockwise* by $2\pi f|\tau|\ \mathrm{rad}$.

Sanity-check at a full-period delay $\tau=1/f$: phase rotation $-2\pi f(1/f)=-2\pi$ sweeps one complete clockwise revolution back to its starting point, matching a sinusoid shifted by one full period coinciding with itself.

![Figure 4 How time delay becomes complex phase rotation and cross-frequency phase slope](../figures_en/fig04_delay_phase.png)

Using the endfire delay magnitude $\tau=d/c=0.04/343\approx0.1166\ \mathrm{ms}$ of a $d=4\ \mathrm{cm}$ pair, Figure 4 ties waveform shift, complex phasor rotation, and cross-frequency phase slope together:

- **Panel (a) Time-domain waveform shift**: Solid blue shows a $1\ \mathrm{kHz}$ sinusoid $s(t)$ ($1\ \mathrm{ms}$ period), and dashed red shows delayed $s(t-\tau)$ at $\tau\approx0.117\ \mathrm{ms}$. The horizontal black arrow connecting matching falling edges shows positive lag $\tau>0$ shifting the waveform **rightward (later in time)**, matching microphone 1 lagging microphone 2 for positive endfire ($\tau=\tau_{12}=+d/c>0$).
- **Panel (b) Complex-plane phasor rotation**: Taking the reference phasor along $+1$ (blue arrow at $0^\circ$), at $f=1\ \mathrm{kHz}$ positive lag $\tau=+0.1166\ \mathrm{ms}$ rotates $e^{-\mathrm{j}2\pi f\tau}$ **clockwise** by $0.733\ \mathrm{rad}$ ($42^\circ$) into the fourth quadrant. Conversely, referencing microphone 2 to microphone 1 as in §2.3.3 makes early arrival $\tau_{21}=-0.1166\ \mathrm{ms}<0$, rotating $e^{-\mathrm{j}2\pi f\tau_{21}}$ by $+42^\circ$ **counterclockwise into the first quadrant**.
- **Panel (c) Straight-line phase across frequency**: Holding $\tau=0.1166\ \mathrm{ms}$ fixed up to $8\ \mathrm{kHz}$, unwrapped phase $\phi(f)=-2\pi f\tau$ traces a straight line through the origin of slope $-360\times1000\tau\approx-41.98\ ^\circ/\mathrm{kHz}$ (passing through $-42^\circ$, $-84^\circ$, and $-126^\circ$ at $1,2,3\ \mathrm{kHz}$). GCC-PHAT in [Chapter 4 §4.2](04_doa-estimation.md#sec-4-2) exploits this linear cross-frequency phase relation; observed complex spectra wrap into $[-180^\circ,180^\circ)$ at higher frequencies while noise and reflections perturb individual bins.

<a name="sec-2-3-3"></a>

#### 2.3.3 Multichannel Form: Steering Vector and Dimensionality Checks

Applying the frequency-shift property to channel $m\in\{1,\dots,M\}$ at frequency $f$ gives the scalar equation:

$$\begin{aligned}
X_m(f)&=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}\,S(f)
+V_m(f).
\end{aligned}$$

Here $X_m(f)$, $S(f)$, and $V_m(f)$ are complex scalars representing channel-$m$ observation, reference-mic target spectrum, and channel-$m$ noise at frequency $f$, while $e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}$ is a unit-modulus complex scalar. Writing projected baseline $d_{m1}=(\vec r_m-\vec r_1)^\top\vec u(\theta)$ with $\tau_{m1}=-d_{m1}/c$ expresses the $m$-th phase factor in two interchangeable forms:

$$\begin{aligned}
a_m(f,\theta)&=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}\\
&=e^{+\mathrm{j}(2\pi f/c)d_{m1}}
=e^{+\mathrm{j}\kappa d_{m1}}.
\end{aligned}$$

Stacking all $M$ scalar equations vertically into column vectors $\vec x(f)$, $\vec a(f,\theta)$, and $\vec v(f)$, and factoring shared scalar source spectrum $S(f)$ to the right gives:

$$\begin{aligned}
\begin{bmatrix}X_1(f)\\X_2(f)\\\vdots\\X_M(f)\end{bmatrix}
&=\begin{bmatrix}
e^{-\mathrm{j}2\pi f\tau_{11}(\theta)}\\
e^{-\mathrm{j}2\pi f\tau_{21}(\theta)}\\
\vdots\\
e^{-\mathrm{j}2\pi f\tau_{M1}(\theta)}
\end{bmatrix}S(f)
+\begin{bmatrix}V_1(f)\\V_2(f)\\\vdots\\V_M(f)\end{bmatrix}.
\end{aligned}$$

Suppressing explicit $(f)$ at a fixed frequency bin and writing lowercase italic scalar $s$ for $S(f)$ yields the narrowband far-field array observation equation used throughout this book:

$$\vec{x} = \vec{a}(\theta)\,s + \vec{v}.\tag{2-1}$$

Verify physical meaning, matrix shapes, and physical units on every symbol in Eq. (2-1):

- $\vec{x}\in\mathbb{C}^{M\times1}$ is the $M$-channel observed spectral column vector;
- $\vec{a}(\theta)\in\mathbb{C}^{M\times1}$ is the **steering vector**, whose first entry equals $1$ ($\tau_{11}=0$) and whose remaining entries encode relative plane-wave phases across the array from direction $\theta$;
- $s\in\mathbb{C}$ is the scalar target spectrum at microphone 1 ($1\times1$); multiplying $M\times1$ vector $\vec a(\theta)$ by scalar $s$ produces an $M\times1$ vector matching noise vector $\vec{v}\in\mathbb{C}^{M\times1}$;
- $\vec a(\theta)$ is dimensionless with unit-modulus entries under equal-amplitude far-field propagation ($\|\vec a(\theta)\|_2^2=M$), while $\vec x$, $s$, and $\vec v$ share identical physical amplitude units and DFT scaling conventions.

**Real audio vs. complex phasor bridge**: Microphones record real waveforms, yet Eq. (2-1) operates in $\mathbb{C}$ because each real single-frequency cosine $A\cos(\omega t+\phi)$ maps one-to-one to a complex phasor $A e^{\mathrm{j}\phi}$ packing amplitude and phase together so time shifts become simple multiplications. Once frequency-domain filtering finishes, taking $\operatorname{Re}\{Y e^{\mathrm{j}\omega t}\}$ (or calling `irfft` on conjugate-symmetric one-sided spectra in §2.5.3) restores playable real audio.

Localization algorithms probe observations $\vec x$ against candidate $\vec a(\theta)$ across directions to estimate unknown $\theta$; beamformers use known $\vec a(\theta_0)$ to design linear weights realigning staggered channel phases coherently.

**Worked Example: Steering Vector of a 3-Microphone Uniform Linear Array**

- **Inputs & convention**: Sensors 1, 2, 3 of a 3-mic ULA lie along $+x$ at $x=0,0.04,0.08\ \mathrm{m}$ ($d=0.04\ \mathrm{m}$), $c=343\ \mathrm{m/s}$, far-field tone at $\theta=+30^\circ$ and $f=1000\ \mathrm{Hz}$, referenced to microphone 1.
- **Step-by-step substitution**: Because $+30^\circ$ sits closer to right-hand sensors, arrival delays relative to microphone 1 are

    $$\begin{aligned}
    \tau_{21}&=-\frac{0.04\sin 30^\circ}{343}=-\frac{0.02}{343}
    \approx-58.31\ \mathrm{\mu s},\\
    \tau_{31}&=2\tau_{21}\approx-116.62\ \mathrm{\mu s}.
    \end{aligned}$$

    Evaluating $a_m=e^{-\mathrm{j}2\pi f\tau_{m1}}$ with unrounded delays gives inter-element phase step

    $$\begin{aligned}
    \Delta\phi&=-2\pi\times1000\times\left(-\frac{0.02}{343}\right)\\
    &=\frac{40\pi}{343}\approx+0.3664\ \mathrm{rad}
    \approx+20.99^\circ.
    \end{aligned}$$

- **Final result**:

    $$\begin{aligned}
    \vec a(1\ \mathrm{kHz},30^\circ)
    &=\begin{bmatrix}
    1 & e^{+\mathrm{j}0.3664} & e^{+\mathrm{j}0.7327}
    \end{bmatrix}^\top.
    \end{aligned}$$

- **Physical check & boundary**: Microphone 2 leads microphone 1 by $58.31\ \mathrm{\mu s}$ and microphone 3 leads by $116.62\ \mathrm{\mu s}$; under forward kernel $e^{-\mathrm{j}2\pi ft}$, *earlier arrival always manifests as positive phase lead* relative to the reference sensor. Once the talker steps into the near field or room walls add multipath reflections, inter-channel transfer ceases to be pure unit-modulus phase shifts, motivating the room impulse response model next.

> **Unit A Self-Check (§2.1–2.3 · Delay Model)**
> 1. Remember the sign rule: **Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)**; maximum delay across baseline $d$ is $d/c$.
> 2. Avoid two-point linear interpolation for fractional delays, or high-frequency sibilants and cancellation nulls collapse.
> 3. Far-field plane-wave checks require phase curvature ($r_F=2D^2/\lambda$), $r/D$, and $1/r_m$ amplitudes together; close-talk bass also enters the reactive near field ($1/(\kappa r)$).
> 4. Time shifts become unit-circle rotations $e^{-\mathrm{j}2\pi f\tau}$ in frequency, stacking into $\vec x=\vec a(\theta)s+\vec v$.

<a name="sec-2-4"></a>

### 2.4 Room Acoustics: Where Reverberation Actually Comes From

When someone speaks indoors, microphones capture not only the direct wave traveling straight from the talker's mouth, but also thousands of delayed reflections bouncing off the ceiling, floor, table, and walls. The Room Impulse Response describes how those reflections superpose into the recording, Reverberation Time measures how rapidly the acoustic tail decays, and Direct-to-Reverberant Ratio quantifies the energy balance between direct sound and reflections.

<a name="sec-2-4-1"></a>

#### 2.4.1 Room Impulse Response and Early vs. Late Reflections

With room geometry, temperature/humidity, and source/microphone positions held fixed, sound propagation obeys two everyday physical properties: **linearity** (doubling voice loudness doubles the recording, and two talkers speaking together produce the sum of their individual recordings) and **time-invariance** (clapping now or three seconds later produces the same echo waveform shifted by three seconds). Any channel obeying both is a **Linear Time-Invariant (LTI)** system.

In discrete time, a single crisp spike equal to $1$ at $n=0$ and $0$ everywhere else is the **unit impulse** $\delta[n]$; the room's full direct-plus-echo output to $\delta[n]$ is the **Room Impulse Response (RIR)**.

Before writing equations, inspect Figure 92 to connect spatial wall reflections directly with their arrival-time impulse sequence. Every specular wall bounce acts like free-field radiation from a **virtual mirror source** placed symmetrically behind the wall; higher-order bounces traverse longer distances, arriving later and weaker at the microphone.

![Figure 92: Image-Source Method (ISM) virtual-source geometry and three-stage Room Impulse Response anatomy](../figures_en/fig92_ism_rir_anatomy.png)

Read the two panels of Figure 92 side by side:

- **Panel (a) First- and second-order mirror sources in a rectangular room**: The solid black rectangle depicts the real room containing source $S$ (green dot) and microphone $M$ (blue square), surrounded by dashed virtual mirror rooms. The solid green segment is the shortest **direct path**; the orange single-bounce path off the top wall equals a straight ray from the **first-order virtual source $S_1$** (orange circle); the purple two-bounce path off the top and right walls equals a straight ray from the **second-order virtual source $S_2$** (purple circle).
- **Panel (b) Three-stage RIR anatomy and $T_{60}$ decay**: Plotting relative energy ($\mathrm{dB}$) against arrival time ($\mathrm{ms}$), paths line up in matching colors: the earliest green **direct sound** peak (about $-1.5\ \mathrm{dB}$ relative to the total response energy), sparse resolvable orange **early reflections**, and the dense exponentially decaying purple **late reverberation tail**. Above the impulses, the dark-red **Energy Decay Curve (EDC)** falls monotonically across the $-60\ \mathrm{dB}$ line, with the horizontal double arrow marking reverberation time $T_{60}$.

Combining both LTI properties yields discrete linear convolution in four simple steps:

1. **Split speech into impulses**: Represent any source sequence $u[n]$ as a train of timed spikes, $u[n]=\sum_k u[k]\delta[n-k]$;
2. **Record the zero-time template**: A unit impulse $\delta[n]$ at time $0$ produces the $Q$-tap RIR $h_m[n]$ at microphone $m$;
3. **Shift by time-invariance**: A unit impulse delayed to instant $k$, $\delta[n-k]$, yields the exact same response shifted later to $h_m[n-k]$;
4. **Scale and sum by linearity**: Weight each response by spike amplitude $u[k]$, sum over all past instants $k$, relabel elapsed lag $q=n-k$ (so $k=n-q$), and add channel noise $v_m[n]$ to obtain:

$$\begin{aligned}
x_m[n]&=\sum_{q=0}^{Q-1}h_m[q]\,u[n-q]+v_m[n].
\end{aligned}\tag{2-2}$$

Read Eq. (2-2) as a weighted sum of delayed echoes: every nonzero tap $h_m[q]$ represents a path delayed by $q$ samples and scaled by $h_m[q]$. Distinguish source excitation $u[n]$ in Eq. (2-2) from reference-mic signal $s(t)$ in Eq. (2-1): $u[n]$ sits at the talker's mouth so direct delay and $1/r$ attenuation live inside $h_m[q]$, whereas $s(t)$ in §2.3 already absorbs direct propagation to microphone 1.

Check the anechoic limit back to free-field Eq. (2-1): when walls absorb all sound, $h_m[q]$ reduces to a single direct tap $\alpha_m\delta[q-q_m]$, giving $x_m[n]=\alpha_m u[n-q_m]+v_m[n]$.

Returning to continuous time with direct lag $\tau_m$, setting $s(t)=\alpha_1 u(t-\tau_1)$ under far-field equal attenuation $\alpha_m/\alpha_1\approx1$ and relative delay $\tau_{m1}=\tau_m-\tau_1$ yields $x_m(t)=s(t-\tau_{m1})+v_m(t)$, whose Fourier transform recovers Eq. (2-1). Exercise E02-13 works out all 6 output samples of a 4-sample source convolved with a 3-tap RIR by hand.

Clapping your hands in an empty room reveals the direct burst and decaying tail audibly, yet a handclap recording is not a quantitative RIR because a clap has finite width, colored spectrum, and directional radiation. Quantitative measurement plays a controlled broadband signal (such as the exponential sine sweep in §2.4.4) followed by deconvolution.

Ordered by arrival time and algorithmic role, an indoor RIR divides into three stages (Figures 92(b) and 5(a)):

1. **Direct sound**: The earliest pulse along the unobstructed line of sight, whose inter-microphone time differences encode true source direction.
2. **Early reflections**: Sparse, individually resolvable pulses arriving within tens of milliseconds via one or two wall or table bounces. Architectural acoustics uses early-to-late ratios such as music clarity $C_{80}$ and speech clarity $C_{50}$ integrating up to $80\ \mathrm{ms}$ and $50\ \mathrm{ms}$ post-direct ([Lee et al., *JASA* 2018, Eq. (1)](https://doi.org/10.1121/1.5040480)). The vertical line $80\ \mathrm{ms}$ after direct sound ($92\ \mathrm{ms}$ absolute) in Figure 5(a) borrows this convention. Early reflections fuse perceptually to boost loudness for listeners, yet distort inter-microphone phase slopes and bias DOA estimates.
3. **Late reverberation**: A dense, exponentially decaying tail built from myriad higher-order bounces. Spatially, well-mixed late reverberation is often modeled as an isotropic diffuse field—underpinning Directivity Index (DI) in §2.6; temporally, it remains a linearly filtered tail of past speech with strong cross-frame correlation rather than white noise, which Chapter 7 Weighted Prediction Error (WPE) exploits to strip late tails.

![Figure 5 Fundamentals of room acoustics: RIR anatomy, Schroeder decay curve, and critical distance](../figures_en/fig05_room_acoustics.png)

Compare horizontal and vertical quantities across the three panels of Figure 5:

- **Panel (a) Room Impulse Response waveform**: Plotting normalized amplitude vs. time ($\mathrm{ms}$), the direct pulse sits at $12\ \mathrm{ms}$ (peak amplitude $1$), followed by four discrete early reflection spikes and an exponentially decaying late tail; the dashed line at $92\ \mathrm{ms}$ marks $80\ \mathrm{ms}$ post-direct. In strongly reflective or occluded rooms, the direct tap is not guaranteed to be the tallest peak.
- **Panel (b) Remaining energy decay curve and $T_{60}$**: Because bipolar oscillations obscure decay slopes, the vertical axis plots backward-integrated remaining energy in $\mathrm{dB}$ from time $t$ to $\infty$ (Schroeder integration below). The duration from $0\ \mathrm{dB}$ at direct arrival down to $-60\ \mathrm{dB}$ defines reverberation time $T_{60}$.
- **Panel (c) Direct-to-Reverberant Ratio and critical distance**: Plotting level ($\mathrm{dB}$) relative to the steady reverberant floor ($0\ \mathrm{dB}$ dashed red) vs. distance $d$ ($\mathrm{m}$), inverse-square direct sound follows $-20\log_{10}(d/d_c)$ (solid green). With $d_c=1.0\ \mathrm{m}$, direct energy dominates for $d<1.0\ \mathrm{m}$ ($\mathrm{DRR}>0\ \mathrm{dB}$), matches reverberant energy at $d=1.0\ \mathrm{m}$, and falls below it beyond $1.0\ \mathrm{m}$ ($\mathrm{DRR}<0\ \mathrm{dB}$).

<a name="sec-2-4-2"></a>

#### 2.4.2 Reverberation Time: Computing Decay from Acoustic Absorption

Once a sound source stops radiating, the time required for indoor acoustic energy to decay by $60\ \mathrm{dB}$ (to one-millionth of its initial value) is the **reverberation time** $T_{60}$ (Figure 5(b)). Standardized measurement procedures appear in [ISO 3382-1:2009](https://www.iso.org/standard/40979.html) (performance spaces) and [ISO 3382-2:2008](https://www.iso.org/standard/36201.html) (ordinary rooms).

Engineering sizing commonly uses **Sabine's formula**, introduced in Wallace C. Sabine's essay "Reverberation" in *Collected Papers on Acoustics* (1922; [bibliographic record](https://books.google.com/books/about/Collected_Papers_on_Acoustics.html?id=G25LAAAAMAAJ)):

$$\begin{aligned}
T_{60}&=\frac{0.161\,V}{A},\\
A&=\sum_i S_i\alpha_i.
\end{aligned}\tag{2-3}$$

Here $V$ is room volume ($\mathrm{m^3}$); $S_i$ and $\alpha_i\in[0,1]$ are surface area ($\mathrm{m^2}$) and energy absorption coefficient ($0$ total reflection, $1$ total absorption) of the $i$-th surface; and $A$ is **equivalent absorption area** ($\mathrm{m^2}$). Because wall, glass, carpet, and furniture absorption varies with frequency and angle, $T_{60}$ is typically budgeted per octave band.

Check typical numbers on a $5\ \mathrm{m}\times4\ \mathrm{m}\times2.8\ \mathrm{m}$ room ($V=56\ \mathrm{m^3}$): with furnishings giving $A=18\ \mathrm{m^2}$, Eq. (2-3) yields $T_{60}=0.161\times56/18\approx0.50\ \mathrm{s}$. Adding thick rugs or acoustic drapes raises $A$ and shortens $T_{60}$ proportionally.

Where does constant $0.161$ in Eq. (2-3) come from? Under an ideal diffuse field with weak absorption, evaluate incident energy flux per unit wall area first to derive mean free path, Sabine's formula, and critical distance step by step:

1. **Diffuse-field premise and hemispherical cosine flux integral**: Let reverberant energy density $E(t)$ ($\mathrm{J/m^3}$) be spatially uniform and isotropic over all $4\pi\ \mathrm{sr}$, carrying $E/(4\pi)$ per steradian.

    Taking a small wall patch $\mathrm{d}S$ with inward normal as polar axis $\vartheta=0$ in spherical coordinates $(\vartheta,\varphi)$, only the incident hemisphere ($0\le\vartheta\le\pi/2$, $0\le\varphi<2\pi$) strikes the wall. Over $1\ \mathrm{s}$, rays arriving at angle $\vartheta$ sweep out a slanted cylinder of base $\mathrm{d}S$, slant length $c$, and perpendicular height $c\cos\vartheta$, whose volume $c\cos\vartheta\,\mathrm{d}S$ delivers normal flux proportional to $c\cos\vartheta$.

    Why does solid angle carry the factor $\sin\vartheta$? Picture slicing a unit-radius globe along latitude circles: near the North Pole ($\vartheta\to 0$), a circle has tiny radius $\sin\vartheta$ and circumference $2\pi\sin\vartheta$; at the equator ($\vartheta=\pi/2$), circumference widens to $2\pi$. Multiplying ring circumference by strip width $\mathrm{d}\vartheta$ gives belt area $2\pi\sin\vartheta\,\mathrm{d}\vartheta$, or $\mathrm{d}\Omega=\sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\varphi$ per azimuth slice $\mathrm{d}\varphi$. Integrating and using $\int_0^{\pi/2}\sin\vartheta\cos\vartheta\,\mathrm{d}\vartheta=\bigl[\tfrac12\sin^2\vartheta\bigr]_0^{\pi/2}=\tfrac12$ yields incident wall energy flux $J_{\mathrm{in}}$ ($\mathrm{W/m^2}$):

    $$\begin{aligned}
    J_{\mathrm{in}}
    &=\int_0^{2\pi}\!\!\int_0^{\pi/2}\frac{E}{4\pi}
    (c\cos\vartheta)\sin\vartheta\,
    \mathrm{d}\vartheta\,\mathrm{d}\varphi\\
    &=\frac{E c}{4\pi}\cdot2\pi
    \int_0^{\pi/2}\sin\vartheta\cos\vartheta\,\mathrm{d}\vartheta
    =\frac{E c}{2}\cdot\frac{1}{2}
    =\frac{E c}{4}.
    \end{aligned}$$

2. **Wall-collision rate and mean free path**: With total surface area $S$ and total acoustic energy $E V$, total power hitting the walls equals $J_{\mathrm{in}} S = E c S/4$; dividing by $E V$ gives average wall collisions per second $\frac{J_{\mathrm{in}} S}{E V}=\frac{cS}{4V}$. Dividing distance traveled per second ($c$) by collisions per second ($cS/4V$) yields the convex-enclosure **mean free path** $\ell_{\mathrm{mfp}}=c/(cS/4V)=4V/S$ (for a cube of side $L_0$, $\ell_{\mathrm{mfp}}=4L_0^3/(6L_0^2)=2L_0/3$).
3. **Fractional energy loss rate**: Each bounce absorbs average fraction $\bar\alpha=A/S$, yielding fractional energy loss rate $\frac{cS\bar\alpha}{4V}=\frac{cA}{4V}$.
4. **First-order differential equation**:

    $$\begin{aligned}
    \frac{\mathrm{d}E(t)}{\mathrm{d}t}&=-\frac{cA}{4V}\,E(t)\\
    \Longrightarrow\quad E(t)&=E_0\,e^{-\frac{cA}{4V}t}.
    \end{aligned}$$

5. **Evaluating the $60\ \mathrm{dB}$ decay point**: $10\log_{10}(E(T_{60})/E_0) = -60\ \mathrm{dB}$ corresponds to $E(T_{60})/E_0=10^{-6}$ (one-millionth in energy, not $10^{-3}$). Setting $e^{-\frac{cA}{4V}T_{60}}=10^{-6}$, taking natural logs $\frac{cA}{4V}T_{60}=6\ln10$, and substituting $c=343\ \mathrm{m/s}$ gives:

    $$\begin{aligned}
    T_{60}&=\frac{24\ln10}{c}\frac{V}{A}
    \approx\frac{55.262}{343}\frac{V}{A}\\
    &\approx0.161\,\frac{V}{A}.
    \end{aligned}$$

Numerator $24\ln10$ comes from $6\ln10$ multiplied by geometric factor $4$ from the hemispherical flux integral, giving constant $0.161$ physical units of $\mathrm{s/m}$.

Steps 3–4 linearized discrete survival factor $(1-\bar\alpha)$ per bounce under weak absorption ($\bar\alpha\ll1$). In heavily treated rooms where $\bar\alpha$ is larger, $N_c=\frac{cS}{4V}t$ bounces leave survival fraction $(1-\bar\alpha)^{N_c} = e^{\frac{cS}{4V}t\ln(1-\bar\alpha)}$. Setting this equal to $10^{-6}$ at $t=T_{60}$ and taking natural logs yields **Eyring's reverberation formula** ([Eyring 1930](https://doi.org/10.1121/1.1915175)):

$$\begin{aligned}
\frac{cS}{4V}T_{60}\ln(1-\bar\alpha) &= -6\ln 10 \\
\Longrightarrow\quad T_{60}
&= \frac{-24\ln 10}{c}\frac{V}{S\ln(1-\bar\alpha)}
\approx \frac{-0.161\,V}{S\ln(1-\bar\alpha)}.
\end{aligned}$$

Do not worry about the minus sign in the numerator: because $0<1-\bar\alpha<1$, $\ln(1-\bar\alpha)$ is strictly negative, so the two minus signs cancel to give a positive $T_{60}$. Check both limits: as $\bar\alpha\to0^+$, $-\ln(1-\bar\alpha)\approx\bar\alpha$ reduces $S\bar\alpha=A$ back to Sabine's formula; as $\bar\alpha\to1^-$, $-\ln(1-\bar\alpha)\to+\infty$ drives Eyring's $T_{60}\to 0$ cleanly, whereas Sabine's formula retains $0.161V/S$ (of course an anechoic chamber no longer hosts a diffuse field).

When absorption is distributed highly unevenly across the three orthogonal wall pairs—such as an acoustically tiled ceiling and carpeted floor paired with bare glass side walls (the flat-room geometry in Exercise E02-19)—both Sabine and Eyring formulas drift from measurements because they rely on one global $\bar\alpha$. Fitzroy (*JASA*, 1959; see Kuttruff, *Room Acoustics*) gives the area-weighted three-axis estimate using opposing-pair areas $S_x,S_y,S_z$ and mean absorptions $\bar\alpha_x,\bar\alpha_y,\bar\alpha_z$:

$$\begin{aligned}
T_{60} &= \frac{0.161\,V}{S^2}
\biggl[\frac{S_x}{-\ln(1-\bar\alpha_x)} \\
&\quad + \frac{S_y}{-\ln(1-\bar\alpha_y)}
+ \frac{S_z}{-\ln(1-\bar\alpha_z)}\biggr].
\end{aligned}$$

<a name="sec-2-4-3"></a>

#### 2.4.3 Direct-to-Reverberant Ratio and Critical Distance

While $T_{60}$ characterizes tail duration, it does not say whether direct sound or reverberation dominates at the microphone. **Direct-to-Reverberant Ratio (DRR)** compares direct-path energy $E_d$ against reverberant energy $E_r$ at the sensor:

$$\begin{aligned}
\mathrm{DRR}&=10\log_{10}\frac{E_d}{E_r}
\ \text{(dB)}.
\end{aligned}$$

$\mathrm{DRR}>0\ \mathrm{dB}$ indicates direct-energy dominance and $\mathrm{DRR}<0\ \mathrm{dB}$ reverberant dominance. Comparing DRR numbers across studies requires matching the direct/reverberant window split, frequency band, and reference channel; in free space $\mathrm{DRR}\to +\infty\ \mathrm{dB}$, whereas complete line-of-sight blockage drives $\mathrm{DRR}\to -\infty\ \mathrm{dB}$.

As a talker steps farther away, direct energy falls off as $1/r^2$ ($\approx -6\ \mathrm{dB}$ per distance doubling) while steady diffuse reverberant density stays roughly uniform across the room. The distance at which direct and reverberant energy densities balance ($\mathrm{DRR}=0\ \mathrm{dB}$) is the **critical distance** $d_c$. For an omnidirectional source:

$$d_c\approx0.057\sqrt{\frac{V}{T_{60}}}\ \text{(m)}.\tag{2-4}$$

For a directional source (such as a human mouth radiating higher on-axis intensity than its spherical mean by source directivity factor $Q_{\mathrm{dir}}$, distinct from RIR length $Q$ in §2.4.1, with $Q_{\mathrm{dir}}=1$ omnidirectional), multiply $Q_{\mathrm{dir}}$ inside the radical: $d_c\approx0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$.

Reusing the incident wall flux $J_{\mathrm{in}}=E_r c/4$ from §2.4.2, critical distance follows in four steps:

1. **Direct energy density $E_d$**: An omnidirectional source of power $W$ ($\mathrm{W}$) yields spherical intensity $I_d=W/(4\pi r^2)$ ($\mathrm{W/m^2}=\mathrm{J/(s\cdot m^2)}$, energy crossing $1\ \mathrm{m^2}$ per second). Because sound advances $c\ \mathrm{m}$ each second, spreading that energy across an air column of length $c$ gives volume energy density $E_d=I_d/c=W/(4\pi r^2 c)$ ($\mathrm{J/m^3}$; multiplied by $Q_{\mathrm{dir}}$ for directional sources).
2. **Steady-state reverberant energy density $E_r$**: Absorbed wall power across equivalent absorption area $A$ equals $P_{\mathrm{abs}}=(E_r c/4)A$. Steady-state power balance $W = E_r cA/4$ gives $E_r=4W/(cA)$.
3. **Equating $E_d(d_c)=E_r$**: Canceling $W$ and $c$ from both sides gives

    $$\begin{aligned}
    \frac{W}{4\pi d_c^2c}&=\frac{4W}{cA}
    \quad\Longrightarrow\quad d_c^2=\frac{A}{16\pi}.
    \end{aligned}$$

    Notice that speaking louder or softer scales direct and reverberant fields identically in a linear room without changing $\mathrm{DRR}$ or $d_c$.

4. **Eliminating $A$ via Sabine's formula**: Substituting $A=0.161V/T_{60}$ from Eq. (2-3) and taking the square root gives

    $$\begin{aligned}
    d_c&=\sqrt{\frac{0.161\,V}{16\pi\,T_{60}}}
    =\sqrt{0.003203\,\frac{V}{T_{60}}}\\
    &\approx0.057\sqrt{\frac{V}{T_{60}}}\ \text{(m)},
    \end{aligned}$$

    where $0.057$ rounds $\sqrt{0.161/(16\pi)}\approx0.0566$ to two significant digits ($V$ in $\mathrm{m^3}$, $T_{60}$ in $\mathrm{s}$, $d_c$ in $\mathrm{m}$).

**Worked Synthesis: Connecting All Room-Acoustic Quantities on One Room**

On our $5\ \mathrm{m}\times4\ \mathrm{m}\times2.8\ \mathrm{m}$ room ($V=56\ \mathrm{m^3}$), total six-wall surface area is $S = 2\times(5\times4+5\times2.8+4\times2.8) = 90.4\ \mathrm{m^2}$; with $A=18\ \mathrm{m^2}$, mean absorption is $\bar\alpha=18/90.4\approx0.1991$:

| Acoustic Quantity | Formula Evaluated | Result |
|---|---|---:|
| Sabine reverberation time ($T_{60}$) | $0.161\times56/18$ | $0.5009\ \mathrm{s}$ |
| Eyring reverberation time ($T_{60}$) | $-0.161\times56/[90.4\ln(1-18/90.4)]$ | $0.4492\ \mathrm{s}$ |
| Omnidirectional critical distance ($Q_{\mathrm{dir}}=1$) | $\sqrt{18/(16\pi)}$ | $0.5984\ \mathrm{m}$ |
| Directional source critical distance ($Q_{\mathrm{dir}}=4$) | $\sqrt{4\times18/(16\pi)}$ | $1.1968\ \mathrm{m}$ |

Note: the first two rows show four decimals solely to verify the $0.161$ arithmetic (unrounded $24\ln 10/343\approx 0.161114$ yields $0.5012\ \mathrm{s}$ and $0.4495\ \mathrm{s}$); physical accuracy is at most two to three significant digits.

Three practical takeaways follow from this table:

- **Sabine vs. Eyring**: Because $-\ln(1-\bar\alpha)\approx0.2220>\bar\alpha\approx0.1991$, Eyring predicts slightly faster decay than Sabine for identical $A$; real-room accuracy depends on absorber placement and frequency band.
- **Directivity factor and room constant $R$**: Exact Sabine $\sqrt{Q_{\mathrm{dir}}A/(16\pi)}$ shows reverberation matching an omnidirectional talker by just $\approx 0.60\ \mathrm{m}$, whereas $Q_{\mathrm{dir}}=4$ doubles $d_c$ to $\approx 1.20\ \mathrm{m}$. Under Hopkins–Stryker energy accounting (where direct waves lose fraction $\bar\alpha$ on first reflection, leaving $W(1-\bar\alpha)$ for the reverberant field), $E_r = 4W/(cR)$ with **room constant** $R = \frac{S\bar\alpha}{1-\bar\alpha}$ and $d_c = \sqrt{Q_{\mathrm{dir}}R/(16\pi)}$; for this room, $R\approx 22.48\ \mathrm{m^2}$ raises omnidirectional $d_c$ to $0.669\ \mathrm{m}$ ($+11.7\%$ above Sabine's $0.598\ \mathrm{m}$).
- **Same $T_{60}$, very different DRR**: $d_c$ marks $\mathrm{DRR}=0\ \mathrm{dB}$. Inside one room sharing $T_{60}=0.6\ \mathrm{s}$, stepping closer lifts DRR from $0\ \mathrm{dB}$ to $+6\ \mathrm{dB}$—speech sounds markedly drier even though the tail decays at the exact same slope! Conversely, at $3\ \mathrm{m}$ in a $d_c=1.0\ \mathrm{m}$ room, $\mathrm{DRR}\approx-9.5\ \mathrm{dB}$ ($9\times$ more reverberant than direct energy; four-clip comparison in Exercise [E02-11](#e02-11)).

**Low-Frequency Breakdown of the Diffuse-Field Assumption: Schroeder Frequency**

Sabine's formula, critical distance, and the spherical $\operatorname{sinc}$ diffuse noise model in §2.6.7 all assume many overlapping room normal modes mix the field uniformly. Once frequency drops low enough that wavelength approaches room dimensions, sparsely separated discrete standing waves dominate (the **modal regime**)—just like humming in a tiled bathroom, where a few low notes boom loudly while neighboring pitches sound dead, and moving half a meter swings level by over ten decibels.

M. R. Schroeder (review in [Schroeder 1996, *JASA* 99(5)](https://doi.org/10.1121/1.414868)) set the crossover between the modal and **diffuse regimes** at threefold modal overlap $M_{\mathrm{ov}} = \Delta f_{-3\mathrm{dB}}\cdot\frac{\mathrm{d}N}{\mathrm{d}f} = 3$. Two quantities govern this crossover: single-mode half-power bandwidth $\Delta f_{-3\mathrm{dB}} = \frac{6\ln 10}{2\pi T_{60}} \approx \frac{2.20}{T_{60}}$ (longer $T_{60}$ makes each resonance peak narrower), and Weyl's modal density $\frac{\mathrm{d}N}{\mathrm{d}f} \approx \frac{4\pi V f^2}{c^3}$ (higher frequencies fit quadratically more 3D standing waves per hertz). Canceling $2\pi$ and dividing by $3$ ($12\ln 10 / 3 = 4\ln 10$) solves for $f$:

$$\begin{aligned}
\frac{6\ln 10}{2\pi T_{60}}\cdot\frac{4\pi V f^2}{c^3} &= 3 \\
\Longrightarrow\quad \frac{12\ln 10\cdot V f^2}{c^3 T_{60}} &= 3
\;\Longrightarrow\; f^2 = \frac{c^3 T_{60}}{4\ln 10\cdot V} \\
\Longrightarrow\quad f_{\mathrm{Sch}}
&= \sqrt{\frac{c^3}{4\ln 10}}\sqrt{\frac{T_{60}}{V}} \\
&\approx 2000\sqrt{\frac{T_{60}}{V}}\ \text{(Hz)}.
\end{aligned}$$

Here room volume $V$ is in $\mathrm{m^3}$ and $T_{60}$ is in $\mathrm{s}$ (at $c=343\ \mathrm{m/s}$, $\sqrt{c^3/(4\ln 10)}\approx 2093$ is conventionally rounded to $2000$).

Checking our $5\ \mathrm{m}\times4\ \mathrm{m}\times2.8\ \mathrm{m}$ room ($V=56\ \mathrm{m^3}$, lowest axial mode $c/(2\times5)=34.3\ \mathrm{Hz}$): Sabine $T_{60}\approx0.50\ \mathrm{s}$ yields $f_{\mathrm{Sch}}\approx2000\sqrt{0.50/56}\approx\mathbf{189\ \mathrm{Hz}}$ ($\approx 179\ \mathrm{Hz}$ using Eyring's $0.45\ \mathrm{s}$). In small living rooms and car cabins (where small volumes push $f_{\mathrm{Sch}}$ to $300\text{--}500\ \mathrm{Hz}$), vocal fundamentals sit inside the modal regime below $f_{\mathrm{Sch}}$, where Sabine decay and isotropic diffuse models should not be applied blindly.

Returning to Figure 5(b), extracting $T_{60}$ from a single RIR uses **[Schroeder backward energy integration](https://doi.org/10.1121/1.1909343)** (Energy Decay Curve, EDC), integrating remaining squared impulse energy from $t\ge t_0$ onward normalized to total energy at direct arrival $t_0$:

$$\begin{aligned}
E_{\mathrm{rem}}(t)&=\int_t^{\infty}h^2(\tau)\,\mathrm{d}\tau,\\
D(t)&=10\log_{10}\frac{E_{\mathrm{rem}}(t)}
{E_{\mathrm{rem}}(t_0)}.
\end{aligned}$$

Because $h^2(\tau)\ge0$, $D(t)$ is strictly monotonically non-increasing and smooths away waveform oscillations (discrete summation Eq. (2-17) is worked out in Exercise E02-11).

In Figure 5(b), nominal exponential $T_{60}=500\ \mathrm{ms}$ starts at direct arrival $t_0=12\ \mathrm{ms}$; after superposing $4$ early reflections with the late tail, the EDC crosses $-60\ \mathrm{dB}$ at $506\ \mathrm{ms}$ ($494\ \mathrm{ms}$ post-direct)—remember to subtract the $12\ \mathrm{ms}$ pre-arrival silence.

In real rooms, background noise flattens the decay curve well before $-60\ \mathrm{dB}$. Accordingly, [ISO 3382-2:2008 §3.5, §6](https://www.iso.org/standard/36201.html) and [ISO 26101-2:2024 §3.1 preview](https://cdn.standards.iteh.ai/samples/80878/f518546e15e14344a88592ebc8222e9b/ISO-26101-2-2024.pdf) fit linear slopes over clean mid-decay ranges and extrapolate to $60\ \mathrm{dB}$. Watch the naming: **$T_{20}$ is not the time for a $20\ \mathrm{dB}$ drop**—it multiplies the time from $-5$ to $-25\ \mathrm{dB}$ by $3$ to estimate full $60\ \mathrm{dB}$ decay, while $T_{30}$ multiplies the $-5$ to $-35\ \mathrm{dB}$ span by $2$.

Figure 136 pairs Schroeder backward-integrated $T_{20}/T_{60}$ slope fitting with critical-distance $d_c$ crossovers across room reverberation levels (click [open Figure 136 full resolution](../figures_en/fig136_schroeder_t60_critical_dist.png)):

![Figure 136: Schroeder backward-integrated T60/T20 decay curves and critical distance dc](../figures_en/fig136_schroeder_t60_critical_dist.png)

Read Figure 136 left to right: fitting the clean $-5$ to $-25\ \mathrm{dB}$ segment avoids both the initial direct drop and the late noise floor, while the right panel shows how longer $T_{60}$ pulls $d_c$ closer to the talker and pushes far-field pickup deep into negative DRR.

<a name="sec-2-4-4"></a>

#### 2.4.4 Simulating and Measuring Room Impulse Responses [★★ Advanced]

> **Reading Guide**: On a first pass, remember simply that simulations use the Image-Source Method (ISM) and real rooms use Exponential Sine Sweeps (ESS), then jump ahead to [§2.5](#sec-2-5). Return here when configuring ISM runs or measuring hardware RIRs.

Algorithm development relies on both ground-truth room simulations and real-room measurements.

**Geometric Image-Source (ISM) simulation**: Allen and Berkley's **Image-Source Method** ([Allen & Berkley 1979](https://doi.org/10.1121/1.382599)) replaces every specular wall bounce with free-field radiation from a virtual mirror source behind the wall (Figure 92(a)), summing images by path length and reflection order into a complete RIR.

Open-source `pyroomacoustics` provides a standard implementation (companion experiments use [pyroomacoustics 0.10.0](https://pypi.org/project/pyroomacoustics/0.10.0/)). When configuring ISM runs, distinguish **energy absorption** $\alpha$ from **pressure amplitude reflection** $\beta=\sqrt{1-\alpha}$, and always re-compute the Schroeder EDC on the synthesized RIR to verify actual decay under finite reflection order.

**Exponential Sine-Sweep (ESS) measurement**: To measure real rooms, industry widely uses Farina's **Exponential Sine Sweep** ([Farina 2000, AES 5093 §2](https://www.angelofarina.it/Public/papers/134-AES00.PDF); [AES record](https://aes.org/publications/elibrary-page/?id=10211)). A loudspeaker plays a sinusoid $\sin\varphi(t)$ over duration $T_s$ whose instantaneous frequency rises exponentially from $f_1$ to $f_2$ with rate constant $L_s = T_s/\ln(f_2/f_1)$, $f(t) = f_1 e^{t/L_s}$; integrating $2\pi f(\tau)$ from $0$ to $t$ yields the instantaneous phase:

$$\varphi(t) = \int_0^t 2\pi f_1 e^{\tau/L_s}\,\mathrm{d}\tau = 2\pi f_1 L_s\bigl(e^{t/L_s}-1\bigr).$$

The key practical advantage of an exponential sweep is that loudspeaker harmonic distortion separates automatically from the linear RIR. This follows directly from the exponential frequency law—consider the $k$-th harmonic ($k=2,3,\dots$) with instantaneous frequency $f_k(t) = k\,f(t)$:

$$\begin{aligned}
f_k(t) &= k\,f_1 e^{t/L_s} = f_1 e^{\ln k + t/L_s}\\
&= f_1 \exp\!\left(\frac{t + L_s\ln k}{L_s}\right)
= f(t + \Delta t_k),\\
\Delta t_k &= L_s\ln k = T_s\,\frac{\ln k}{\ln(f_2/f_1)}.
\end{aligned}$$

At time $t$, the $k$-th harmonic sweeps through the exact same frequency that the fundamental sweep only reaches $\Delta t_k$ seconds later. Upon deconvolution with the matched inverse filter—which compresses every frequency back to its fundamental arrival instant—the $k$-th harmonic impulse appears cleanly at negative lag $-\Delta t_k$ ahead of the linear IR.

Because the sweep traverses higher frequencies faster ($\mathrm{d}t/\mathrm{d}f = L_s/f \propto 1/f$), its magnitude spectrum rolls off as $|U(f)| \propto 1/\sqrt{f}$ (a pink slope of $-3\ \mathrm{dB/oct}$). In the time-reversed sweep, instantaneous frequency drops as $f_{\mathrm{rev}}(t) = f_2 e^{-t/L_s}$, so multiplying the reversed sweep by $e^{-t/L_s} \propto f$ adds $+6\ \mathrm{dB/oct}$ in magnitude—shifting the inverse-filter slope from $-3$ to $+3\ \mathrm{dB/oct}$ so the product $-3 + 3 = 0\ \mathrm{dB/oct}$ whitens the passband flat.

Provided the room stays time-invariant without clipping and recording captures the full post-sweep tail, requiring $L_s\ln 2$ to exceed the effective tail length separates the second harmonic cleanly from the linear IR (synchronized phase refinement in Novak et al., *JAES*, 2015). Exercise E02-17 steps from a 4-point hand calculation through $16\ \mathrm{kHz}$ sine-sweep audio to quantify regularization, noise, tail truncation, and 16-bit PCM quantization.

When playing sweeps is infeasible, blind $T_{60}$ or DRR estimation from speech obeys distinct identifiability limits: two-mic spatial coherence reflects direct-to-diffuse ratio directly, whereas $T_{60}$ requires tracking decay slopes across speech pauses. Upstream API details appear in [Source Research Manual 1](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

Having traced sound waves through the room to the microphones, we next organize multichannel discrete waveforms into the three-dimensional data arrays used by spatial algorithms.

<a name="sec-2-5"></a>

### 2.5 How Data Is Organized: STFT, Snapshots, and Covariance Matrices

Nearly every localization, beamforming, dereverberation, and separation algorithm in later chapters operates on one shared three-dimensional tensor representation: transform each microphone waveform into a Short-Time Fourier Transform (STFT) grid first, slice multichannel **snapshots** at each time-frequency bin second, and accumulate **spatial covariance matrices** across frames third.

<a name="sec-2-5-1"></a>

#### 2.5.1 From Waveforms to Per-Bin Short-Time Spectra

Speech is broadband and non-stationary. An utterance-wide magnitude spectrum does not directly show when phonemes or sources change, even though the complete complex DFT remains invertible.

The **Short-Time Fourier Transform (STFT)** lays a 1D waveform onto a 2D grid much like a **musical staff**: time runs left to right across frames $\ell$, pitch rises bottom to top across frequency bins $k$, and each complex entry stores both loudness (magnitude) and inter-channel phase. Each overlapping frame is multiplied by a tapered analysis window before the FFT—cutting abruptly with a flat box creates edge jumps that spill tone energy into neighboring bins (**spectral leakage**). Figure 6(b) maps magnitude to color while spatial phase remains intact inside the complex array.

Window length and hop size match downstream task needs: speech enhancement and beamforming commonly pair a $32\ \mathrm{ms}$ window with an $8\ \mathrm{ms}$ hop ($75\%$ overlap), whereas ASR feature extractors such as [Kaldi's standard MFCC recipe](https://kaldi-asr.org/doc/feat.html) pair a $25\ \mathrm{ms}$ frame with a $10\ \mathrm{ms}$ shift. Match sampling rate, window type, window length, and hop size when reproducing published systems.

For real analysis window $g[q]$ of length $N_w$ samples, hop size $H$ samples, and FFT size $N\ge N_w$, the unpadded forward STFT starting at frame $\ell=0$ (unnormalized forward FFT) reads:

$$\begin{aligned}
z_{m,\ell}[q]&=x_m[\ell H+q]\,g[q],\\
X_m[k,\ell]&=\sum_{q=0}^{N_w-1}z_{m,\ell}[q]\,
e^{-\mathrm{j}2\pi kq/N},\\
f_k&=\frac{kf_s}{N},\qquad 0\le k\le\lfloor N/2\rfloor.
\end{aligned}\tag{2-5}$$

Here $x_m[\cdot]$ is channel-$m$ real audio, $z_{m,\ell}[q]$ is the windowed frame ($q=0,\dots,N_w-1$), and $X_m[k,\ell]\in\mathbb{C}$ is the short-time complex coefficient at bin $k$, frame $\ell$. For real audio, each negative-frequency bin is simply the **complex conjugate** of its positive-frequency twin (same magnitude, opposite imaginary sign, zero extra information), so implementations store only one-sided non-negative bins $0\le k\le\lfloor N/2\rfloor$.

In a full two-sided $N$-point DFT array, upper indices $k>N/2$ represent negative physical frequencies $(k-N)f_s/N<0$, and for even $N$, bin $k=N/2$ is the shared Nyquist bin $\pm f_s/2$. Centered boundary padding or tail padding simply zero-extends $x_m$ prior to evaluating Eq. (2-5).

By default our educational code sets $N_w=N$, distinguishing them only when examining within-frame zero-padding ($N>N_w$). Using the periodic Hann window $g[q]=\tfrac12-\tfrac12\cos(2\pi q/N_w)$ ($q=0,\dots,N_w-1$), Exercise E02-12 works out every windowed sample, FFT bin, and overlap-add denominator on a 4-point sequence by hand.

**Worked Example: STFT Tensor Dimensions for 1 Second of 4-Microphone Audio**

Computing the exact frame and bin counts for 1 second of multichannel audio makes the STFT grid concrete right away.

- **Inputs & convention**: $M=4$ microphones, $f_s=16\ \mathrm{kHz}$, duration $1\ \mathrm{s}$ ($16000$ samples/channel), $32\ \mathrm{ms}$ analysis window, $8\ \mathrm{ms}$ hop, one-sided real FFT with zero extra FFT padding.
- **Step-by-step numbers**:

    - Window length $N_w=16000\times0.032=512$ samples ($N=512$);
    - Hop size $H=16000\times0.008=128$ samples, frame overlap $(512-128)/512=75\%$;
    - Counting only windows contained in the original signal: $\lfloor(16000-512)/128\rfloor+1=121+1=122$ frames;
    - One-sided real FFT bins per frame: $\lfloor 512/2\rfloor+1=257$ bins ($0\text{--}8\ \mathrm{kHz}$), bin spacing $f_s/N=16000/512=31.25\ \mathrm{Hz}$.

Bin grid spacing $31.25\ \mathrm{Hz}$ should not be confused with spectral two-tone resolution, which depends on window mainlobe width ([Harris 1978](https://doi.org/10.1109/PROC.1978.10837)).

Also watch boundary padding defaults in software libraries: our [spectral core module](../codes/chapters/ch02/core/spectral.py) defaults to `center=True`, prepending and appending half-windows ($256$ zeros each) plus tail completion to produce $126$ frames on $1\ \mathrm{s}$ of audio. Setting `center=False` disables half-window centering but still completes a partial final frame. Here exactly $122$ full windows fit. Adding one sample leaves $122$ full original windows and produces a padded 123rd frame. External libraries such as [SciPy `stft`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.stft.html) separate these two options explicitly via `boundary` and `padded`.

Distinguish boundary zero-padding (which adds *time frames*) from within-frame FFT zero-padding from $512$ to $1024$ (which refines *frequency bins*). Under our unpadded $122$-frame count, $1\ \mathrm{s}$ of 4-mic audio expands into $257\times122=31354$ time-frequency cells, each holding a $4\times1$ complex vector—providing $122$ snapshots per bin for covariance estimation next.

**From Broadband Delay to the Narrowband MTF Approximation and Finite-Window Error**

The STFT converts one broadband time-delay problem into parallel **approximately narrowband** subproblems. Because fixed delay $\tau$ induces phase rotation $-2\pi f_k\tau$ proportional to $f_k$, every bin $k$ uses its own steering vector $\vec a(f_k,\theta)$.

Why "approximately" narrowband? Finite window length $N_w$ gives each STFT bin a nonzero mainlobe passband width: components offset by $|\Delta f|\le B$ from bin center $f_k$ incur up to $2\pi B|\tau|\ \mathrm{rad}$ phase error when modeled at $f_k$. For a $32\ \mathrm{ms}$ window whose mainlobe half-width is on the order of $100\ \mathrm{Hz}$, plugging $B=125\ \mathrm{Hz}$ and $|\tau|=0.5\ \mathrm{ms}$ gives $2\pi\times 125\times 0.0005=\pi/8\ \mathrm{rad}=22.5^\circ$. Effective width $B$ is fixed by $N_w$—zero-padding the FFT interpolates bins without narrowing the mainlobe.

With a common direct-path timing reference, the largest inter-microphone propagation delay is at most about $D/c$, where $D$ is the array aperture. For a large array, use $2\pi B|\tau|$ to check the direct-path subband phase error. Then use the length of the significant reflection tail to assess $N_w\gg Q$. FFT zero-padding adds frequency samples and leaves both approximations unchanged.

Furthermore, when the analysis window is much longer than the primary channel impulse response ($N_w \gg Q$), time-domain linear convolution Eq. (2-2) is commonly approximated per bin as single-frame multiplication—the **Multiplicative Transfer Function (MTF) approximation**. Think of **camera shutter blur**: if an echo finishes well inside one $32\ \mathrm{ms}$ shutter frame, each frame stays self-contained (MTF holds); when a $500\ \mathrm{ms}$ room tail outlasts the shutter many times over, light streaks across consecutive frames and requires multi-frame Convolutive Transfer Function (CTF) modeling:

$$X_m[k,\ell] \approx H_m[k]\,S[k,\ell] + V_m[k,\ell].$$

Readers often ask: why not stretch the STFT window to $2\ \mathrm{s}$ so $N_w \gg Q$ holds even for $500\ \mathrm{ms}$ reverb? Comparing three window sizes shows the core trade-off:

| STFT Window Length | Frequency & Reverb Behavior | Speech Stationarity & Latency Cost |
|---|---|---|
| Too short (e.g., $8\ \mathrm{ms}$) | Wide subbands, much shorter than echoes; MTF breaks | Low latency, but coarse frequency resolution |
| Standard (e.g., $32\ \mathrm{ms}$) | Balanced time–frequency grid for direct & short paths | Matches $20\text{--}30\ \mathrm{ms}$ speech stationarity, yet misses $500\ \mathrm{ms}$ tails |
| Stretched (e.g., $2\ \mathrm{s}$) | Covers long tails so $N_w\gg Q$ | Blurs dozens of syllables and moving talkers, adding $2\ \mathrm{s}$ lag |

This dilemma is why long room reverberation calls for cross-frame CTF rather than giant windows. The free-field narrowband model $\vec x \approx \vec a(f_k,\theta)\,s + \vec v$ across Chapters 2–5 is a special case of MTF. Once a room reflection approaches or exceeds the analysis window length, however, per-frame multiplication departs noticeably from exact linear convolution.

Figure 45 illustrates this gap on a minimal 4-point toy example: source $u=[1,2,3,4]$ (padded with two trailing zeros for aligned comparison) and short reflection $h=[1,0,1/2]$, processed with a 4-point periodic Hann window, hop $2$, per-frame spectral multiplication, and **Weighted Overlap-Add (WOLA)** synthesis—applying an inverse FFT to each frame, multiplying by the synthesis window again, overlapping onto the time axis, and normalizing pointwise by the summed squared window (Eq. (2-9) in §2.5.3).

![Figure 45 Exact linear convolution vs. 4-point and 8-point zero-padded per-frame STFT multiplication](../figures_en/fig45_stft_convolution.png)

Compare the three panels top to bottom along shared output index $n=0\text{--}5$:

- **Panel (a) Exact time-domain linear convolution**: Blue stems show the true 6-sample linear convolution $[1,2,3.5,5,1.5,2]$, preserving reflection overlap at $n=2,3$ and the post-offset tail at $n=4,5$.
- **Panel (b) Per-frame 4-point FFT multiplication + WOLA**: Filled red squares output $[1,3,3,4.5,0,1]$, inflating $n=1$ spuriously to $3$. Four-point DFT multiplication performs **circular convolution**, joining both frame ends into a ring so echoes spilling past the right edge wrap back into the left edge like a snake passing through a screen wall and corrupt $n=1$.
- **Panel (c) Per-frame 8-point zero-padded multiplication (4-pt slice) + WOLA**: Filled purple squares output $[1,2,3,4.5,0,1]$. Within-frame zero-padding eliminates circular wrap-around at $n=1$ (restoring $2$), yet windowing and filtering do not commute ($g[0]=0$ erases source samples needed later in the convolution) and slicing back to 4 points drops cross-frame tails, leaving clear discrepancies across $n=2\text{--}5$. Exercise [E02-14](#e02-14) walks through the frame tables, window non-commutativity Eq. (2-18), and companion $16\ \mathrm{kHz}$ audio files.

> **[★★ Advanced] Exact STFT Convolution: Cross-Band Filtering and the CTF Model**
> On a first pass, remember simply that single-frame MTF multiplication requires $N_w \gg Q$. When room reverberation is much longer than one STFT frame (e.g., $T_{60}=0.5\ \mathrm{s}$ vs. a $32\ \mathrm{ms}$ window), Chapter 6 subband echo cancellation and Chapter 7 WPE dereverberation rely on the cross-frame convolutive representation below.

Whereas an infinite-length DTFT converts LTI convolution into exact bin-wise multiplication, under a finite-window STFT Avargel and Cohen ([2007, *IEEE TASLP* 15(4), §II Eqs. (7)–(11)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)) show that exact LTI convolution requires **cross-band filters** coupling both frames and frequency bins:

$$X_m[k,\ell] = \sum_{k'}\sum_{p} H_m[k,k',p]\,S[k',\ell-p] + V_m[k,\ell].$$

Dropping weaker cross-band terms ($k'\ne k$) while keeping a $P$-tap cross-frame convolution inside each subband $k$ yields the **Convolutive Transfer Function (CTF) model** ([Talmon, Cohen, and Gannot 2009, *IEEE TASLP* 17(4)](https://doi.org/10.1109/TASL.2008.2009576)):

$$X_m[k,\ell] \approx \sum_{p=0}^{P-1} H_m[k,p]\,S[k,\ell-p] + V_m[k,\ell].$$

Here $H_m[k,p]$ is the $p$-th frame tap of subband $k$, and required frame order scales roughly as $P \approx \lceil (Q + N_w - 1)/H \rceil$. When $N_w \gg Q$, dropping $p>0$ collapses CTF back to the single-frame MTF approximation above.

<a name="sec-2-5-2"></a>

#### 2.5.2 From Multichannel Snapshots to Spatial Second-Moment Matrices

Fixing frequency bin $k$ and frame $\ell$, stacking all $M$ complex sensor coefficients into an $M\times1$ column vector $\vec x(f_k,\ell)$ forms a **snapshot**—an instantaneous narrowband "spatial phase photograph" across the array (white cross on Figure 6(b)).

A single snapshot fluctuates randomly and has outer-product rank at most $1$. Collecting $L$ snapshots at bin $f_k$ (re-indexed $\ell=1,\dots,L$) and averaging their Hermitian outer products yields the sample **spatial second-moment matrix**—widely called the sample **spatial covariance matrix** (complex inner products and Hermitian eigendecomposition appear in [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)):

$$\begin{aligned}
\vec x_\ell&=\vec x(f_k,\ell),\\
\hat{\mathbf R}_{xx}(f_k)
&=\frac1L\sum_{\ell=1}^{L}\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{2-6}$$

Where clear from context, $\hat{\mathbf R}_{xx}(f_k)$ is shortened to $\hat{\mathbf R}(f_k)$. Notice that Eq. (2-6) averages $\vec x_\ell\vec x_\ell^H$ without subtracting sample mean $\bar{\vec x}=\frac1L\sum_{\ell=1}^L\vec x_\ell$. Even when the underlying process has zero **population mean**, finite-sample **empirical mean** $\bar{\vec x}$ rarely vanishes identically. Defining centered sample covariance $\hat{\mathbf C}_L$ with denominator $L$ satisfies:

$$\begin{aligned}
\hat{\mathbf C}_L
&=\frac1L\sum_{\ell=1}^{L}
(\vec x_\ell-\bar{\vec x})(\vec x_\ell-\bar{\vec x})^H,\\
\hat{\mathbf R}_{xx}
&=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^{H}.
\end{aligned}\tag{2-7}$$

Expanding the first line into four terms and substituting $\frac1L\sum_{\ell=1}^L\vec x_\ell=\bar{\vec x}$ gives:

$$\begin{aligned}
\hat{\mathbf C}_L
&=\frac1L\sum_{\ell=1}^{L}\bigl(
\vec x_\ell\vec x_\ell^H-\vec x_\ell\bar{\vec x}^H\\
&\quad -\bar{\vec x}\vec x_\ell^H+\bar{\vec x}\bar{\vec x}^H\bigr)\\
&=\hat{\mathbf R}_{xx}-\bar{\vec x}\bar{\vec x}^H.
\end{aligned}$$

Rearranging gives the second line of Eq. (2-7), the matrix counterpart of Chapter 1's scalar identity $P_u=V_N+\bar u^2$. Thus $\hat{\mathbf R}_{xx}$ and $\hat{\mathbf C}_L$ agree if and only if $\bar{\vec x}=\vec 0$; unbiased unknown-mean i.i.d. covariance uses denominator $L-1$ ($\frac{L}{L-1}\hat{\mathbf C}_L$).

Check this on two real snapshots $\vec x_1=[1,0]^\top$ and $\vec x_2=[1,2]^\top$: sample mean $\bar{\vec x}=[1,1]^\top$ has outer product $\bar{\vec x}\bar{\vec x}^H=\begin{bmatrix}1&1\\1&1\end{bmatrix}$, leaving uncentered $\hat{\mathbf R}_{xx}=\begin{bmatrix}1&1\\1&2\end{bmatrix}$ (rank $2$) whereas both centered $\hat{\mathbf C}_L=\begin{bmatrix}0&0\\0&1\end{bmatrix}$ and unbiased $\hat{\mathbf C}_{L-1}=\begin{bmatrix}0&0\\0&2\end{bmatrix}$ have rank $1$. The choice between them follows the signal model, never opportunistic invertibility.

Evaluate one two-mic outer product $\vec x=[1,2\mathrm{j}]^\top$ to inspect every entry:

$$\begin{aligned}
\vec x\vec x^H
&=\begin{bmatrix}1\\2\mathrm{j}\end{bmatrix}
\begin{bmatrix}1 & -2\mathrm{j}\end{bmatrix}
=\begin{bmatrix}1&-2\mathrm{j}\\2\mathrm{j}&4\end{bmatrix}.
\end{aligned}$$

Conjugate transposition turns $2\mathrm{j}$ into $-2\mathrm{j}$. Main-diagonal entries $1$ and $4$ are squared magnitudes $|X_1|^2, |X_2|^2$ (non-negative real channel energies); off-diagonal entries $X_1X_2^*=-2\mathrm{j}$ and $X_2X_1^*=+2\mathrm{j}$ are complex conjugates ($\mathbf R^H=\mathbf R$, **Hermitian**) whose phase angles preserve inter-channel phase lags.

Why does averaging outer products across frames lock onto source bearing despite random speech phases? Write frame $\ell$ in polar form as $X_{1,\ell}=A_\ell e^{\mathrm{j}\psi_\ell}$ and $X_{2,\ell}=A_\ell e^{\mathrm{j}(\psi_\ell+\phi)}$, where $\psi_\ell$ jumps randomly with spoken syllables while $\phi$ is fixed by direction:

$$\begin{aligned}
X_{2,\ell}X_{1,\ell}^*
&= \bigl(A_\ell e^{\mathrm{j}(\psi_\ell+\phi)}\bigr)
\bigl(A_\ell e^{-\mathrm{j}\psi_\ell}\bigr) \\
&= A_\ell^2 e^{\mathrm{j}(\psi_\ell+\phi-\psi_\ell)}
= A_\ell^2 e^{\mathrm{j}\phi}.
\end{aligned}$$

The unknown speech phase $e^{\mathrm{j}\psi_\ell}$ cancels out identically in every frame, letting fixed directional phasors $A_\ell^2 e^{\mathrm{j}\phi}$ accumulate coherently across frames.

Different algorithms feed different statistics into this same machinery: Capon scanning and MUSIC localization form mixture $\hat{\mathbf R}_{xx}$, whereas [§5.4 MVDR beamforming](05_beamforming.md#sec-5-4) ideally requires interference-plus-noise covariance $\hat{\mathbf R}_{nn}$ (or sensor-noise $\hat{\mathbf R}_{vv}$ when only self-noise is present; substituting mixture $\hat{\mathbf R}_{xx}$ yields MPDR).

Next inspect the population second moment under $K$ far-field sources $\vec x=\mathbf A\vec s+\vec v$, with $M\times K$ steering matrix $\mathbf A=[\vec a(\theta_1),\dots,\vec a(\theta_K)]$, source covariance $\mathbf R_{ss}=\mathbb{E}[\vec s\vec s^H]$, noise covariance $\mathbf R_{vv}=\mathbb{E}[\vec v\vec v^H]$, and $K\times M$ source–noise cross-covariance $\mathbf C_{sv}=\mathbb{E}[\vec s\vec v^H]$. Expanding $(\mathbf A\vec s+\vec v)(\vec s^H\mathbf A^H+\vec v^H)$ and pulling constant $\mathbf A$ outside expectation gives:

$$\begin{aligned}
\mathbf R_{xx}=\mathbb{E}[\vec x\vec x^H]
&=\mathbb{E}\bigl[(\mathbf A\vec s+\vec v)(\vec s^H\mathbf A^H+\vec v^H)\bigr] \\
&=\mathbf A\mathbb{E}[\vec s\vec s^H]\mathbf A^H+\mathbb{E}[\vec v\vec v^H]
+\mathbf A\mathbb{E}[\vec s\vec v^H]+\mathbb{E}[\vec v\vec s^H]\mathbf A^H \\
&=\mathbf A\mathbf R_{ss}\mathbf A^H+\mathbf R_{vv}
+\mathbf A\mathbf C_{sv}
+\mathbf C_{sv}^H\mathbf A^H.
\end{aligned}$$

The familiar textbook split $\mathbf A\mathbf R_{ss}\mathbf A^H + \sigma^2\mathbf I$ rests on two independent assumptions: zero source–noise correlation ($\mathbf C_{sv}=\mathbf 0$) and **spatially white noise** ($\mathbf R_{vv}=\sigma^2\mathbf I$) at the current bin.

Spatial whiteness requires equal noise powers and zero cross-channel correlation at each bin. The common power $\sigma^2(f)$ may vary with frequency, giving temporally colored noise. Uncorrelated channels with unequal powers still have a diagonal covariance, with unequal diagonal entries. See [Chapter 1 Exercise E01-03](01_problem-definition.md#e01-03) for the corresponding weights. Assess source–noise correlation separately. In [E02-15](#e02-15), $\mathbf R_{vv}=\mathbf I$ and $\mathbf C_{sv}\ne\mathbf 0$, and the cross terms cancel the source contribution to $\mathbf R_{xx}$.

![Figure 6 End-to-end data pipeline from waveform framing to spatial covariance eigenspectrum](../figures_en/fig06_stft_cov.png)

Trace the array dataflow across panels `(a) → (b) → (c) → (d)` of Figure 6:

- **Panel (a) Overlapping windowed framing**: Over the first $200\ \mathrm{ms}$ of a $1.2\ \mathrm{s}$, $16\ \mathrm{kHz}$ synthetic harmonic signal (gray), dashed blue boxes and bell curves show a $32\ \mathrm{ms}$ ($512$-sample) periodic Hann window hopping every $8\ \mathrm{ms}$ ($128$ samples, $75\%$ overlap).
- **Panel (b) Single-mic spectrogram & snapshot extraction**: Zooming into the $0\text{--}3\ \mathrm{kHz}$ low-frequency speech band of the $0\text{--}8\ \mathrm{kHz}$ one-sided spectrum vs. frame start time ($\mathrm{ms}$) in relative digital dB ($[-60, 0]\ \mathrm{dB}$), the white cross marks frame $\ell=60$ ($480\ \mathrm{ms}$), bin $k=20$ ($625\ \mathrm{Hz}$)—slicing all $M$ channels at $(k,\ell)$ forms snapshot $\vec x(f_k,\ell)$.
- **Panel (c) Spatial covariance magnitude $|\mathbf R_{xx}|$**: Panels `(c)` and `(d)` switch to an analytical 8-mic half-wavelength ULA example (two uncorrelated far-field sources at $-20^\circ$ and $30^\circ$ with powers $10$ and $5$, plus unit spatially white noise $\mathbf I_8$) so matrix structure stands out free of sampling jitter. Main-diagonal entries all equal $10+5+1=16$, and every diagonal of constant lag $i-j$ shares uniform magnitude (a **Hermitian Toeplitz** pattern) because equal-lag ULA pairs share identical baseline $(i-j)d$, while directional phases live in the off-diagonal arguments.
- **Panel (d) Eigenvalue spectrum & subspace split**: Plotting the $8$ eigenvalues of `(c)` in $10\log_{10}(\lambda_m/1)\ \mathrm{dB}$ places the $K=2$ red bars well above $0\ \mathrm{dB}$ (2D **signal subspace**) and the trailing $M-K=6$ bars flat on the $0\ \mathrm{dB}$ floor (6D **noise subspace**). Chapter 4 MUSIC exploits orthogonality between true steering vectors and the noise subspace; coherent early reflections or scarce snapshots blur this step in practice.

On finite data, estimating $\hat{\mathbf R}_{xx}(f_k)$ via Eq. (2-6) hits two practical algebraic boundaries:

1. **Rank deficiency under scarce snapshots**: Summing $L$ rank-one outer products bounds rank by

    $$\operatorname{rank}(\hat{\mathbf R}_{xx})\le \min(M,L).$$

    Whenever $L<M$, uncentered $\hat{\mathbf R}_{xx}$ is guaranteed singular—like trying to solve $8$ unknowns from only $2$ equations without enough independent information to invert the matrix. Subtracting empirical mean $\bar{\vec x}$ in $\hat{\mathbf C}_L$ imposes $\sum_{\ell=1}^L(\vec x_\ell-\bar{\vec x})=\vec 0$ and caps rank at $L-1$, making $\hat{\mathbf C}_L$ singular whenever $L\le M$.

2. **Correlated overlapping frames & ill-conditioned inversion**: Even for $L\ge M$, $75\%$-overlapping STFT frames share three-quarters of their samples, leaving effective degrees of freedom well below $L$ so small eigenvalues fluctuate near zero and amplify $\hat{\mathbf R}^{-1}$ in Capon/MVDR. Practical estimators therefore pair condition-number monitoring with regularization.

Two remedies stabilize finite-sample covariances. First is **linear shrinkage** (closely tied to diagonal loading in [Chapter 5 §5.4](05_beamforming.md#sec-5-4)), pulling $\hat{\mathbf R}_{xx}$ toward scaled identity $\bar\sigma_x^2\mathbf I$ with $\bar\sigma_x^2=\operatorname{tr}\hat{\mathbf R}_{xx}/M$:

$$\begin{aligned}
\hat{\mathbf R}_{\mathrm{shrink}}(f_k)
&=(1-\rho)\,\hat{\mathbf R}_{xx}(f_k)
+\rho\,\bar\sigma_x^2\mathbf I,
\end{aligned}\tag{2-8}$$

where $\rho\in[0,1]$ shifts every eigenvalue $\lambda_i\ge 0$ to $(1-\rho)\lambda_i+\rho\bar\sigma_x^2$—strictly positive whenever $\bar\sigma_x^2>0$ and $\rho>0$, while leaving all-zero inputs cleanly at zero.

Second is weighting snapshots by speech/noise **time-frequency masks** to isolate target vs. interference-plus-noise covariances ([Chapter 8 §8.4](08_speech-separation.md#sec-8-4))—suppressing target leakage while reducing effective snapshot count during silence or overlap, so masked covariances are usually paired with shrinkage or loading.

**Matrix Coloring and Positive-Semidefinite Boundaries for Spatially Correlated Noise**

Conversely, synthesizing multichannel diffuse or directional test noise with a prescribed unit-diagonal **spatial coherence matrix** $\mathbf\Gamma(f)$ from uncorrelated white noise $\vec z$ ($\mathbb{E}[\vec z\vec z^H]=\mathbf I_M$; spherical/cylindrical methods in [Habets et al., *JASA* 2008](https://doi.org/10.1121/1.2987429)) seeks a coloring matrix $\mathbf C$ such that $\vec v=\mathbf C\vec z$ satisfies $\mathbf C\mathbf C^H=\mathbf\Gamma(f)$.

Non-negative output power for arbitrary weights requires $\mathbf\Gamma(f)$ to be Hermitian positive semidefinite (PSD). Applying the spectral decomposition $\mathbf\Gamma=\mathbf U\mathbf\Lambda\mathbf U^H$ ([Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)) and taking Hermitian square root $\mathbf C=\mathbf\Gamma^{1/2}=\mathbf U\mathbf\Lambda^{1/2}\mathbf U^H$ verifies directly:

$$\begin{aligned}
\mathbb{E}[\vec v\vec v^H]
&= \mathbf C\,\mathbb{E}[\vec z\vec z^H]\,\mathbf C^H
= \mathbf C\mathbf I_M\mathbf C^H
= \mathbf U\mathbf\Lambda^{1/2}\mathbf U^H\mathbf U\mathbf\Lambda^{1/2}\mathbf U^H
= \mathbf U\mathbf\Lambda\mathbf U^H
= \mathbf\Gamma.
\end{aligned}$$

Unlike lower-triangular Cholesky factorization—which needs strict positive definiteness and breaks on rank-deficient boundaries such as DC diffuse noise ($\mathbf\Gamma(0)=\vec 1\vec 1^\top$, rank $1$) or the Chapter 1 E01-01 four-mic bound $\rho=-1/3$—$\mathbf\Gamma^{1/2}$ stays exact and unique across all PSD boundaries. Matrices with negative eigenvalues beyond numerical tolerance (e.g., $\rho=-0.4$ giving $\lambda_{\min}=-0.2$) should be rejected explicitly as unphysical (see the [spatial-coherence and A-weighting core module](../codes/chapters/ch01/core/spatial_coherence_and_dba.py)).

<a name="sec-2-5-3"></a>

#### 2.5.3 STFT Synthesis: NOLA and Real-Spectrum Endpoints [★★ Advanced]

After frequency-domain beamforming or masking, short-time spectra must synthesize back into playable real waveforms. Our [spectral core module](../codes/chapters/ch02/core/spectral.py) arranges multichannel STFT tensors as `channels × freq_bins × frames` ($M\times F\times L$), from which the [covariance core module](../codes/chapters/ch03/core/covariance.py) accumulates $F$ matrices of shape $M\times M$.

On unmodified spectra, inverse real FFT recovers windowed frame $z_{m,\ell}[q]=x_m[\ell H+q]g[q]$. Multiplying again by the tapered synthesis window $g[q]$—which smoothly cross-fades frame edges and suppresses clicks whenever spectral edits create boundary steps—overlap-adding across frames covering sample $n$, and dividing by squared-window sum $D_g[n]$ executes **Weighted Overlap-Add (WOLA)**:

$$\begin{aligned}
q_\ell&=n-\ell H,\qquad
D_g[n]=\sum_\ell g^2[q_\ell],\\
\hat x_m[n]
&=\frac{1}{D_g[n]}\sum_\ell g[q_\ell]\,z_{m,\ell}[q_\ell].
\end{aligned}\tag{2-9}$$

Here $q_\ell=n-\ell H$ is local frame offset (zero outside $[0,N_w-1]$). Substituting unmodified $z_{m,\ell}[q_\ell]=x_m[n]g[q_\ell]$ turns the numerator into $x_m[n]\sum_\ell g^2[q_\ell]=x_m[n]D_g[n]$, giving exact reconstruction wherever $D_g[n]>0$—the **Nonzero Overlap-Add (NOLA)** condition ([SciPy `check_NOLA`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html)). To prevent tiny denominators from amplifying rounding noise, our `istft` requires $D_g[n]>10^{-12}$.

Enabling `center=True` pads each end by half a window. For a periodic Hann window with a half-window hop, centering puts the first sample under a nonzero window weight. Reconstruction still requires checking $D_g[n]$ at every retained sample. For example, with both window length and hop set to $8$, frames do not overlap and the zero first tap leaves samples inside the record uncovered even when centering is enabled.

For offline synthesis, pass the original sample count as `length` to discard extra samples added when the final frame was padded. A real-time system has to wait until the required samples arrive. Its latency budget includes the window, the hop, and hardware buffering. See [Chapter 10 §10.1.1](10_engineering-practice.md#sec-10-1-1) for how these delays arise.

When algorithms modify a one-sided spectrum before inverse transformation, **real-signal Hermitian endpoint constraints** apply: DC ($k=0$) must be purely real, and for even $N$, self-conjugate Nyquist ($k=N/2$) must also be purely real. Checking Eq. (2-5) confirms why: $k=0$ uses pure-real weights $e^0=1$ and $k=N/2$ uses pure-real alternating weights $e^{-\mathrm{j}\pi q}=(-1)^q$, so summing real samples produces strictly real outputs. For odd $N$, no Nyquist bin exists and top bin $k=(N-1)/2$ remains a general complex positive frequency.

Matching [NumPy `irfft`](https://numpy.org/doc/stable/reference/generated/numpy.fft.irfft.html), our synthesizer ignores imaginary parts written onto DC or even-$N$ Nyquist (Exercise E02-12). Even when every single frame obeys endpoint symmetry, modified overlapping frames generally disagree on shared samples—Exercise E02-18 shows how WOLA resolves conflicts via least squares.

<a name="sec-2-5-4"></a>

#### 2.5.4 Recursive Covariance: Initialization and Effective Weight [★★ Advanced]

Offline batch processing averages across an utterance via Eq. (2-6); real-time streaming systems tracking moving talkers and non-stationary noise update covariances frame by frame via a forgetting-factor **Exponential Moving Average (EMA)**. At bin $f_k$ with non-negative frame mask weight $q_\ell\ge0$ ($q_\ell=1$ unmasked) and forgetting factor $\alpha\in(0,1)$, starting from $\mathbf S_0=\mathbf 0$ and $b_0=0$:

$$\begin{aligned}
\mathbf S_\ell&=\alpha\,\mathbf S_{\ell-1}
+(1-\alpha)\,q_\ell\,\vec x_\ell\vec x_\ell^H,\\
b_\ell&=\alpha\,b_{\ell-1}+(1-\alpha)\,q_\ell,\qquad
\hat{\mathbf R}_\ell=\frac{\mathbf S_\ell}{b_\ell}.
\end{aligned}$$

Why propagate scalar weight $b_\ell$ alongside matrix $\mathbf S_\ell$? Unmasked ($q_\ell\equiv1$) from zero initialization, step 1 produces $\mathbf S_1=(1-\alpha)\vec x_1\vec x_1^H$, shrunk to $(1-\alpha)$ of true scale; dividing by $b_\ell=1-\alpha^\ell$ removes startup bias immediately.

Exercise E02-05 verifies steps 1–3 by hand, while Exercise E02-07 shows how $\alpha$ rescales with hop size to hold physical time constant $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$ fixed. Starting from zero or PSD $\mathbf S_0$ with non-negative weights preserves algebraic Hermitian positive semidefiniteness at every step.

When every frame at a bin has zero mask weight ($b_\ell=0$), zero valid observations exist—production code should flag missing statistics and fall back to the prior valid matrix or fixed beamforming rather than adding $\varepsilon$ into the denominator to fabricate an all-zero matrix. When positive weights are uniformly small, dividing by $\max_t q_t$ before accumulation keeps $\hat{\mathbf R}$ unchanged while preventing underflow (Exercise E02-06).

Small asymmetric rounding drift is cleaned via $\frac12(\hat{\mathbf R}+\hat{\mathbf R}^H)$, and trace-relative diagonal loading $\alpha_{\mathrm{dl}}\bar\sigma_R^2\mathbf I$ ($\bar\sigma_R^2=\operatorname{tr}(\hat{\mathbf R})/M$) scales regularization automatically with signal level. Deploying online covariance estimation also calls for voice-activity gating, condition-number monitoring, and singular fallback policies (runnable streaming baselines in the [cross-chapter spatial baselines script](../codes/chapters/ch00/cross_chapter/ch02_05_baselines.py)).

<a name="sec-2-5-5"></a>

#### 2.5.5 Real Recordings: Why Cross-Terms Cannot Be Casually Dropped

Textbook derivations often assume that uncorrelated noise drops by $1/M$ upon $M$-mic averaging, yet real acoustic environments rarely behave that way. Test this directly on synchronized 16-channel recordings from the `NRIVER` (rushing river) scene of the public [DEMAND multichannel ambient noise corpus](https://zenodo.org/records/1227121).

Slicing the leading $10\ \mathrm{s}$ at $16\ \mathrm{kHz}$ (`[0, 160000)`, $N_{\mathrm{sig}}=160000$ samples/channel), we form equal-weight averages $y[n]=\frac1M\sum_{m=1}^M x_m[n]$ across channels $1\text{--}2$ and $1\text{--}16$ (CC BY-SA 3.0; English provenance and R01 guide in [Real-Array Recording Exercise R01](../codes/chapters/README_EN.md#real-audio-r01), raw WAVs in [`ch02/real_audio/`](../codes/chapters/ch02/real_audio/)).

Dividing signed 16-bit PCM integers by $32768$ into full-scale normalized floating-point values and evaluating uncentered cross-channel second moments $R_{ij}=\frac{1}{N_{\mathrm{sig}}}\sum_{n=0}^{N_{\mathrm{sig}}-1}x_i[n]x_j[n]$ splits averaged mean-square power into diagonal vs. off-diagonal cross-terms:

$$\begin{aligned}
&\frac{1}{N_{\mathrm{sig}}}\sum_{n=0}^{N_{\mathrm{sig}}-1}y^2[n]\\
&\quad =\frac{1}{M^2}\sum_{i=1}^{M}\sum_{j=1}^{M}R_{ij}\\
&\quad =\frac{1}{M^2}\sum_{i=1}^{M}R_{ii}
+\frac{1}{M^2}\sum_{i\ne j}R_{ij}.
\end{aligned}$$

Term 1 ($\frac{1}{M^2}\sum_{i=1}^M R_{ii}$) gives the uncorrelated prediction keeping true per-channel variances without assuming equal gains, while Term 2 ($\frac{1}{M^2}\sum_{i\ne j}R_{ij}$) sums spatial cross-correlations:

| Averaged Channels | Diagonal-Only Predicted Power | Actual Averaged Power (with Cross-Terms) | Deviation vs. Diagonal Prediction (dB) |
|---|---:|---:|---:|
| Channels 1–2 ($M=2$) | $5.653\times10^{-6}$ | $6.684\times10^{-6}$ | $+0.73$ |
| Channels 1–16 ($M=16$) | $6.857\times10^{-7}$ | $1.810\times10^{-6}$ | $+4.21$ |

Powers are reported in dimensionless digital full-scale squared ($\mathrm{FS}^2$, uncalibrated to $\mathrm{Pa}^2$). Actual averaged power is measured from the rounded exported PCM; export rounding adds a minor difference relative to the unquantized arithmetic mean.

The physical lesson stands out clearly: rushing river water is a spatially extended propagating sound field rather than independent electronic hiss, yielding a strongly positive sum of off-diagonal $R_{ij}$ ($i\ne j$).

Averaging 2 channels underpredicts residual noise by $\approx 0.73\ \mathrm{dB}$; averaging all 16 channels accumulates $16\times15=240$ ordered cross-terms, leaving actual residual noise **$4.21\ \mathrm{dB}$ higher** ($2.64\times$ in power) than naive "$1/M$" white-noise scaling. Listen directly to the four archived DEMAND 16-mic real river recordings below (common gain $1$; lower volume first, full 1-second logs in [Real River Recording Experiment R01](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#51-r01-spatial-channel-cross-terms-in-real-16-mic-river-recordings-dedicated-manifest-4-wavs)):

- [Channel 1 single-mic river reference](../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav) (single-channel baseline)
- [2-channel zero-delay average](../codes/chapters/ch02/real_audio/demand_nriver_mean02_10s.wav) (residual noise `+0.73 dB` above independent white-noise prediction)
- [16-channel zero-delay average](../codes/chapters/ch02/real_audio/demand_nriver_mean16_10s.wav) (residual noise `+4.21 dB` above independent prediction; low-frequency rushing water remains clearly audible)
- [16-channel synchronized raw river recording (download for analysis)](../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav)

Listening cues: toggle between the first clip (`ch01`) and the third (`mean16`), first focusing on high frequencies—fine water-splash hiss visibly softens after 16-mic averaging—and then shifting attention to low frequencies, where the deep rushing-water rumble persists clearly in `mean16`. Because short high-frequency wavelengths decorrelate faster across sensors while long low-frequency wavelengths add nearly in phase, your ears hear directly how strong low-frequency spatial coherence erodes the ideal $10\log_{10}M$ gain.

Electronic white-noise "$10\log_{10}M$" gains therefore do not carry over automatically to real ambient fields.

<a name="sec-2-5-6"></a>

#### 2.5.6 How Speech Signals Reshape Estimation Conditions

While the narrowband equations above hold for arbitrary waveforms, natural human speech has three time-frequency traits that shape downstream algorithms:

1. **Wideband span with harmonic pitch structure**: Voiced vowels pack dense pitch harmonics across hundreds of hertz while unvoiced fricatives extend above several kilohertz. Strong vowel periodicity causes raw time-domain cross-correlation to create periodic pitch peaks rivaling the true TDOA peak—motivating spectral whitening in GCC-PHAT ([Chapter 4 §4.2](04_doa-estimation.md#sec-4-2)).
2. **Short-time quasi-stationarity vs. long-term non-stationarity**: Vocal-tract articulation stays roughly stable over $20\text{--}30\ \mathrm{ms}$ yet jumps abruptly across syllables and pauses, motivating tens-of-milliseconds STFT windows paired with forgetting-factor or mask-gated covariance tracking.
3. **Approximate W-disjoint orthogonality (time-frequency sparsity)**: Even when two or three talkers overlap in time, unfolding the mixture onto a fine STFT grid leaves most individual $(f_k,\ell)$ cells dominated by one talker—enabling Chapter 8 spatial clustering and mask-based covariance estimation ([Chapter 8 §8.4](08_speech-separation.md#sec-8-4)), though heavy reverberation smears energy across frames and erodes sparsity.

Spanning several octaves simultaneously creates a geometric tension: at low frequencies wavelengths are meters long so compact arrays exhibit wide mainlobes, whereas at high frequencies—above $\approx 4.3\ \mathrm{kHz}$ at $4\ \mathrm{cm}$ spacing, or $\approx 5.7\ \mathrm{kHz}$ at $3\ \mathrm{cm}$—inter-sensor spacing exceeds half a wavelength and spatial aliasing can occur. Balancing resolution, aliasing, and noise amplification quantitatively requires the four beam metrics developed next.

> **Unit B Self-Check (§2.4–2.5 · Reverberation & STFT Covariance)**
> 1. An RIR splits into direct sound, early reflections, and late tail; $T_{60}$ governs tail decay rate while DRR governs direct-to-reverb balance, and the two vary independently.
> 2. STFT maps audio onto a *time × frequency* musical staff; single-frame MTF holds only when $N_w\gg Q$, whereas long echoes streak across frames like shutter blur (requiring CTF).
> 3. Spatial covariance $\hat{\mathbf R}_{xx}$ stores channel powers on the diagonal and cross-channel phases off-diagonal; scarce snapshots cause rank deficiency, fixed via shrinkage or diagonal loading.
> 4. Real ambient fields (like 16-mic river noise) carry positive cross-channel correlation, breaking naive $10\log_{10}M$ white-noise predictions.

<a name="sec-2-6"></a>

### 2.6 How to Judge Whether a Beam Is Good: Reading a Beampattern First

Judging a beamformer cannot stop at vague praise like "strong directivity." Instead, it requires answering four distinct questions: how narrow the main peak is around the target direction (Half-Power Beamwidth, HPBW), how high the worst off-axis leakage sits (Side Lobe Level, SLL), by how many decibels it improves SNR inside an isotropic diffuse reverberant field (Directivity Index, DI), and whether internal microphone electronic self-noise is attenuated or amplified at the output (White Noise Gain, WNG).

Write out narrowband linear spatial filtering at a single frequency first. For weight column vector $\vec w\in\mathbb{C}^{M\times1}$ and snapshot $\vec x\in\mathbb{C}^{M\times1}$, the scalar beamformer output $y$ and complex spatial response $B(f,\Omega)$ to a unit plane wave arriving from 3D direction $\Omega$ read:

$$\begin{aligned}
y&=\vec w^H\vec x,\\
B(f,\Omega)&=\vec w^H\vec a(f,\Omega).
\end{aligned}\tag{2-10}$$

**Term-by-term reading**: Expanding the Hermitian inner product $\vec w^H\vec x = \sum_{m=1}^{M} w_m^* X_m$ conjugates each weight $w_m^*$, flipping its phase sign so it cancels the propagation phase accumulated at sensor $m$. Check a two-mic oblique example: for target steering vector $\vec a=[1, e^{+\mathrm{j}\phi}]^\top$ (mic 2 leads by $\phi$) and delay-and-sum weights $\vec w=\frac{1}{2}[1, e^{+\mathrm{j}\phi}]^\top$, conjugate transposition produces row vector $\vec w^H=\frac{1}{2}[1, e^{-\mathrm{j}\phi}]$, giving

$$\vec w^H\vec a = \frac{1}{2}\bigl(1\cdot 1 + e^{-\mathrm{j}\phi}e^{+\mathrm{j}\phi}\bigr) = \frac{1}{2}(1+1) = 1.$$

Conjugation $^H$ is precisely what cancels $e^{-\mathrm{j}\phi}$ against $e^{+\mathrm{j}\phi}$ to align both channels in phase; plain transpose $\vec w^\top\vec a$ would double the phase offset to $e^{+\mathrm{j}2\phi}$ instead.

When the weights satisfy the **distortionless constraint** $\vec w^H\vec a(f,\Omega_0)=1$ toward target direction $\Omega_0$, the reference-mic target component arriving from $\Omega_0$ passes through with unit gain and zero phase shift. Dividing a plotted curve by its peak so the maximum touches $0\ \mathrm{dB}$ is purely a visual convention for comparing shapes; seeing a $0\ \mathrm{dB}$ peak on a plot does not by itself prove $\vec w^H\vec a=1$.

Take the simplest two-mic example: when both sensors already receive the target in phase ($\vec a=[1,1]^\top$) and we apply equal weights $\vec w=[1/2,1/2]^\top$, the target response stays $B=\frac12+\frac12=1$. Meanwhile, uncorrelated white noises of variance $\sigma^2$ combine to $\sigma^2\bigl((1/2)^2+(1/2)^2\bigr)=\sigma^2/2$, halving noise power at unchanged target power for a $10\log_{10}2\approx3.01\ \mathrm{dB}$ SNR gain.

Plotting directional magnitude gain $|B(f,\Omega)|$ across angle at fixed frequency forms a **beampattern**. Picture an acoustic **flashlight**: the main lobe is the bright central spot aimed at the talker, side lobes are dim rings spilling sideways, nulls are dark blind spots aimed at an interferer, and a grating lobe ($d>\lambda/2$) is a full-brightness ghost twin spot lighting up an unwanted direction just as brightly as the target. Locate four anatomical landmarks on Figure 7(a) first:

- **Main lobe**: The primary peak centered on the steered target bearing ($30^\circ$ here), where sensor signals add constructively in phase;
- **Half-Power Beamwidth (HPBW)**: The angular span between the two points on either flank of the mainlobe where gain drops by $\approx 3.01\ \mathrm{dB}$ (half power), marked by the horizontal red double arrow;
- **Side lobes**: Secondary local peaks flanking the mainlobe caused by spatial-frequency ringing from finite aperture truncation, through which off-axis interferers leak attenuated into the output;
- **Nulls**: Directions where the weighted complex channel vectors sum to zero, so $|B(f,\Omega)|=0$ (sharp downward notches on a dB plot). Nulls on a single-frequency plot hold at that frequency; wideband interferers encounter frequency-shifting null positions unless broadband constraints are imposed.

![Figure 7 Beampattern anatomy and spatial-aliasing grating lobes](../figures_en/fig07_beampattern_anatomy.png)

Figure 7(a) uses half-wavelength spacing to label the main features of a beampattern, while Figure 7(b) fixes the steering angle at $\theta_0=60^\circ$ to compare half-wavelength and one-wavelength spacing:

- **Panel (a) Alias-free beampattern anatomy**: Plotting normalized gain ($\mathrm{dB}$) across horizontal angle ($[-90^\circ, 90^\circ]$) for an 8-mic ULA at $d=\lambda/2$ steered equally to $\theta_0=30^\circ$, the mainlobe stands cleanly at $30^\circ$ with $-3.01\ \mathrm{dB}$ width $\approx 14.8^\circ$ (the narrow-beam formula below gives $\approx 14.7^\circ$), highest sidelobe $\approx -12.8\ \mathrm{dB}$ (dashed orange), and crisp cancellation nulls on both sides.
- **Panel (b) Grating lobe at one-wavelength spacing**: Steering the same 8-mic ULA to $\theta_0=60^\circ$, the dashed blue curve keeps $d=\lambda/2$ with a single $0\ \mathrm{dB}$ peak at $60^\circ$. Doubling the spacing to $d=\lambda$ (solid red) narrows the $60^\circ$ mainlobe while creating an equally tall $0\ \mathrm{dB}$ replica peak at $\theta\approx-7.7^\circ$—a **grating lobe** that makes the array unable to tell $60^\circ$ from $-7.7^\circ$ at this frequency.

<a name="sec-2-6-1"></a>

#### 2.6.1 Half-Power Beamwidth: How Wide Is the Mainlobe?

**Half-Power Beamwidth (HPBW)** is the angular separation between the two points on either side of the mainlobe peak where power response drops to $1/2$ of its peak. On a decibel scale, half power is $10\log_{10}(0.5)\approx-3.01\ \mathrm{dB}$, corresponding to an amplitude ratio of $1/\sqrt{2}\approx0.7071$ ($20\log_{10}(1/\sqrt{2})\approx-3.01\ \mathrm{dB}$). Thus "half-power points" and "$-3\ \mathrm{dB}$ points" refer to the same angles, whereas half amplitude is $-6.02\ \mathrm{dB}$ (quarter power).

In conventional delay-and-sum spatial scanning, HPBW serves as a useful empirical resolution scale, though whether two nearby sources split into two peaks also depends on source coherence, power ratio, the array factor, and the peak-selection rule. For an $M$-element equal-weight ULA of spacing $d$ steered to $\theta_0$ away from endfire at moderate-to-large $M$, HPBW (in $\mathrm{rad}$) obeys the classic narrow-beam approximation:

$$\begin{aligned}
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md\cos\theta_0}.
\end{aligned}\tag{2-11}$$

Where do the constant $0.886$ and denominator $Md$ come from? To align exponents with a geometric series starting at power $0$, we temporarily use 0-based indices $m=0,1,\dots,M-1$ (positions $md$, shifted by $1$ from our book-wide 1-based numbering). With wavenumber $\kappa=2\pi/\lambda$, weights $w_m=\frac1M e^{+\mathrm{j}\kappa md\sin\theta_0}$, and steering entries $a_m(\theta)=e^{+\mathrm{j}\kappa md\sin\theta}$, defining residual inter-element phase $\psi=\kappa d(\sin\theta-\sin\theta_0)$ gives

$$w_m^* a_m(\theta) = \frac{1}{M}e^{-\mathrm{j}\kappa md\sin\theta_0}\,e^{+\mathrm{j}\kappa md\sin\theta} = \frac{1}{M}e^{\mathrm{j}m\psi}.$$

Substituting into Eq. (2-10) and setting $u=-\psi=\kappa d(\sin\theta_0-\sin\theta)$ in the finite geometric-series identity from [Chapter 0 §0.2.2 Eq. (0-9)](00_math-foundations.md#sec-0-2-2)—factoring half-angle phasors $e^{\mathrm{j}M\psi/2}$ and $e^{\mathrm{j}\psi/2}$ and applying $e^{-\mathrm{j}\alpha}-e^{\mathrm{j}\alpha}=-2\mathrm{j}\sin\alpha$—yields the complex array factor $\frac{1}{M}A_M(-\psi)$ (consistent with [Chapter 5 Eq. (5-5)](05_beamforming.md#sec-5-2)) for $\psi\notin 2\pi\mathbb{Z}$:

$$\begin{aligned}
B(\psi)&=\frac{1}{M}\sum_{m=0}^{M-1}e^{\mathrm{j}m\psi}
=\frac{1}{M}\frac{1-e^{\mathrm{j}M\psi}}{1-e^{\mathrm{j}\psi}} \\
&=\frac{1}{M}\frac{e^{\mathrm{j}M\psi/2}\bigl(e^{-\mathrm{j}M\psi/2}-e^{\mathrm{j}M\psi/2}\bigr)}
{e^{\mathrm{j}\psi/2}\bigl(e^{-\mathrm{j}\psi/2}-e^{\mathrm{j}\psi/2}\bigr)} \\
&=e^{\mathrm{j}(M-1)\psi/2}\,
\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.
\end{aligned}$$

Taking the modulus leaves the discrete **Dirichlet kernel** $|B(\psi)|=|\sin(M\psi/2)|/|M\sin(\psi/2)|$. For large $M$ and small $|\psi|\ll1$ near the mainlobe, $M\sin(\psi/2)\approx M\psi/2$.

Setting $x=M\psi/2$ and solving $|\sin x/x|=1/\sqrt{2}$ numerically gives $x_{3\mathrm{dB}}\approx1.39156$, or one-sided phase half-width $\psi_{3\mathrm{dB}}=2x_{3\mathrm{dB}}/M$. Differentiating $\psi(\theta)=\kappa d(\sin\theta-\sin\theta_0)$ gives $\left.\frac{\mathrm{d}\psi}{\mathrm{d}\theta}\right|_{\theta_0}=\kappa d\cos\theta_0$, so linearizing $\Delta\psi\approx\kappa d\cos\theta_0\,\Delta\theta$ produces the full two-sided beamwidth:

$$\begin{aligned}
\mathrm{HPBW}=2\Delta\theta
&\approx\frac{2\psi_{3\mathrm{dB}}}{(2\pi d/\lambda)\cos\theta_0}\\
&=\frac{2\times1.39156}{\pi}\,\frac{\lambda}{Md\cos\theta_0}
\approx\frac{0.886\,\lambda}{Md\cos\theta_0}.
\end{aligned}$$

Tracing this derivation makes both the physical scaling laws and the breakdown boundaries of Eq. (2-11) transparent:

- **Electrical aperture & steering broadening**: Larger array length in wavelengths (higher frequency or wider aperture) sharpens the mainlobe; steering away from broadside ($\cos 0^\circ=1$) toward endfire ($\theta_0\to\pm90^\circ$) foreshortens the projected aperture and broadens the mainlobe. Checking Figure 7(a) ($M=8$, $d=\lambda/2$, $\theta_0=30^\circ$) gives $0.886/(4\cos 30^\circ) \approx 0.2558\ \mathrm{rad} \approx 14.7^\circ$, closely matching exact numerical $14.8^\circ$.
- **$Md$ vs. physical span $(M-1)d$**: The Dirichlet denominator carries $Md$, whereas the center-to-center physical span between end sensors is $D_{\mathrm{phys}}=(M-1)d$. The two are close at large $M$, but should be kept distinct on 3- or 4-mic arrays.
- **Avoid plugging low-frequency wide beams blindly into Eq. (2-11)**: Small-angle linearization breaks down once the mainlobe grows wide. On a $7\ \mathrm{cm}$ array at $1\ \mathrm{kHz}$ ($\lambda=0.343\ \mathrm{m}$), $0.886\lambda/0.07\approx4.34\ \mathrm{rad}\approx249^\circ$, exceeding the entire $[-90^\circ,90^\circ]$ visible range. At low frequencies or steep steering angles, evaluate the exact array factor directly to see whether $-3.01\ \mathrm{dB}$ crossings even exist ([Chapter 3 Worked Example 3-4](03_array-geometry.md#sec-3-2-3)); achieving low-frequency directivity on centimeter-scale arrays requires differential or superdirective weighting ([Chapter 5 §5.3](05_beamforming.md#sec-5-3)).

<a name="sec-2-6-2"></a>

#### 2.6.2 Side Lobe Level: How Much Leaks In from Other Directions?

**Side Lobe Level (SLL)** is the decibel ratio of the tallest sidelobe peak inside the visible angular domain to the mainlobe peak. On an equal-weight ULA with large $M$ whose first sidelobe falls inside visible space, the Dirichlet kernel near the mainlobe approaches the continuous rectangular-aperture pattern $\sin x/x$.

Differentiating $\sin x/x$ by the quotient rule and setting the derivative to zero gives:

$$\frac{\mathrm{d}}{\mathrm{d}x}\!\left(\frac{\sin x}{x}\right) = \frac{x\cos x - \sin x}{x^2} = 0
\;\Longrightarrow\; x\cos x = \sin x
\;\Longrightarrow\; \tan x = x.$$

Solving numerically places the first sidelobe at $x\approx4.4934$, where $\lvert\sin(4.4934)/4.4934\rvert\approx0.2172$ yields the textbook asymptotic SLL of $20\log_{10}0.2172\approx-13.26\ \mathrm{dB}$ ($\approx 0.047$ in power).

By Fourier duality, uniform sensor weights act as a hard rectangular spatial window accompanied by sinc sidelobe ringing. Tapering weights higher in the middle and softer at the edges (Hamming or Dolph–Chebyshev shading) lowers sidelobes substantially at the price of a wider mainlobe, whereas suppressing specific strong interferers without widening the mainlobe calls for adaptive MVDR nulling ([Chapter 5 §5.4](05_beamforming.md#sec-5-4)).

On small-channel-count arrays, actual SLL departs noticeably from the $-13.26\ \mathrm{dB}$ limit. On Figure 7(a)'s 8-mic ULA at $30^\circ$, visible SLL is $\approx -12.8\ \mathrm{dB}$; on a 2-mic half-wave broadside pair, the mainlobe rolls monotonically down to endfire nulls with zero sidelobes in visible space.

On a 4-mic half-wave ULA at broadside $\theta_0=0^\circ$ ($u=\sin\theta$, $\psi=\pi u$), applying the double-angle sine identity twice and substituting $z=\cos(\pi|u|/2)$ (so $\cos(\pi u)=2z^2-1$) locates the peak across the first sidelobe region $1/2<|u|<1$ ($0<z<1/\sqrt{2}$):

$$\begin{aligned}
|B(u)|&=\left|\frac{\sin(2\pi u)}{4\sin(\pi u/2)}\right|\\
&=\left|\frac{4\sin(\pi u/2)\cos(\pi u/2)\cos(\pi u)}
{4\sin(\pi u/2)}\right|\\
&=\bigl|\cos(\pi u/2)\cos(\pi u)\bigr|
=\bigl|z(2z^2-1)\bigr|,\\
\frac{\mathrm{d}}{\mathrm{d}z}(2z^3-z)&=6z^2-1=0
\;\Longrightarrow\; z=\frac{1}{\sqrt{6}},\\
|B|_{\max}&=\frac{2}{3\sqrt{6}}\approx0.2722.
\end{aligned}$$

Converting to decibels gives an exact SLL of $20\log_{10}[2/(3\sqrt{6})]\approx-11.30\ \mathrm{dB}$—nearly $2\ \mathrm{dB}$ higher than the large-array $-13.26\ \mathrm{dB}$ limit.

<a name="sec-2-6-3"></a>

#### 2.6.3 Directivity Index: Target-Direction Advantage in a Diffuse Field

Inside late room reverberation arriving evenly from all directions, checking a single sidelobe peak is insufficient. Instead, we measure the ratio of target-direction power response to spherical-average power response across all directions: the **Directivity Index (DI)**. Note that local turbulent wind noise consists of low-coherence non-acoustic pressure fluctuations rather than an acoustic diffuse field, so acoustic DI does not measure wind-noise rejection.

Under a 3D spherically isotropic diffuse field, let target power be $P_s$ and total isotropic noise power be $P_n$. Single-mic input SNR is $P_s/P_n$; beamformer output target power becomes $|B(\Omega_0)|^2 P_s$ while output diffuse noise power becomes $\bigl(\frac{1}{4\pi}\int_{4\pi}|B(\Omega)|^2\,\mathrm{d}\Omega\bigr)P_n$. Dividing output SNR by input SNR cancels $P_s/P_n$, giving DI in decibels:

$$\begin{aligned}
\mathrm{DI}&=10\log_{10}\frac{|B(\Omega_0)|^2}
{\frac{1}{4\pi}\int_{4\pi} |B(\Omega)|^2\,\mathrm{d}\Omega}.
\end{aligned}\tag{2-12}$$

Here $\Omega=(\theta,\phi_{\mathrm{el}})$ is the 3D direction and $\Omega_0$ is the target direction. Because elevation $\phi_{\mathrm{el}}\in[-\pi/2,\pi/2]$ is complementary to the polar angle (colatitude) $\vartheta=\frac{\pi}{2}-\phi_{\mathrm{el}}$ of §2.4.2 ($\sin\vartheta=\cos\phi_{\mathrm{el}}$), the solid-angle element reads $\mathrm{d}\Omega = \cos\phi_{\mathrm{el}}\,\mathrm{d}\theta\,\mathrm{d}\phi_{\mathrm{el}}$ and integrates to $4\pi$ over the full sphere. Notice that $|B(\Omega)|^2$ is squared before integrating, summing mutually uncorrelated directional powers rather than integrating complex $B(\Omega)$ first.

Only axisymmetric patterns (such as uniform linear arrays) reduce this 2D spherical integral to a 1D integral, as contrasted numerically against 2D horizontal circular averaging in Exercise [E02-10](#e02-10). For positive finite numerator and denominator, every ideal omnidirectional single mic has $\mathrm{DI}=0\ \mathrm{dB}$; larger $\mathrm{DI}$ indicates stronger diffuse-reverberation rejection, which is the core design objective of superdirective beamforming in [Chapter 5 §5.3](05_beamforming.md#sec-5-3).

<a name="sec-2-6-4"></a>

#### 2.6.4 White Noise Gain: How Uncorrelated Sensor Self-Noise Enters the Output

Every electret or MEMS microphone and preamplifier generates thermal and electronic self-noise. At a given frequency bin, we model this internal self-noise as equal-variance ($\sigma^2$), cross-channel uncorrelated spatially white noise $\mathbf R_{vv}=\sigma^2\mathbf I$ (if shared power-rail ripple injects correlated electrical hum, measure the dark-noise covariance first).

**White Noise Gain (WNG)** is the output-to-input SNR improvement ratio under spatially white noise. Extending Chapter 1 Eq. (1-13) to complex weights $\vec w\ne\vec 0$, we denote the linear ratio by $\mathrm{WNG}$ and its decibel value by $\mathrm{WNG}_{\mathrm{dB}}$:

$$\begin{aligned}
\mathrm{WNG}&=\frac{|\vec w^H\vec a(\theta_0)|^2}{\|\vec w\|_2^2},\\
\mathrm{WNG}_{\mathrm{dB}}&=10\log_{10}\mathrm{WNG}.
\end{aligned}\tag{2-13}$$

Direct substitution verifies Eq. (2-13): single-mic input SNR is $|s|^2/\sigma^2$; filtering through $\vec w$ gives output target power $|\vec w^H\vec a(\theta_0)|^2|s|^2$ and output white-noise power

$$\vec w^H(\sigma^2\mathbf I)\vec w = \sigma^2\sum_{m=1}^{M} w_m^* w_m = \sigma^2\sum_{m=1}^{M}|w_m|^2 = \sigma^2\|\vec w\|_2^2.$$

Dividing output SNR by $|s|^2/\sigma^2$ cancels $|s|^2/\sigma^2$ and leaves Eq. (2-13).

Under the distortionless constraint $\vec w^H\vec a(\theta_0)=1$, linear WNG reduces to the reciprocal squared weight norm $\mathrm{WNG}=1/\|\vec w\|_2^2$:

- Whenever large opposing weights push $\|\vec w\|_2^2>1$, we get $\mathrm{WNG}<1$ and $\mathrm{WNG}_{\mathrm{dB}}<0\ \mathrm{dB}$. A negative dB value does not mean negative power; it means **output electronic self-noise is louder than on a single microphone**, accompanied by heightened sensitivity to gain, phase, and position tolerances.
- For equal-amplitude far-field steering vectors ($\|\vec a(\theta_0)\|_2^2=M$), Cauchy–Schwarz $|\vec w^H\vec a|^2\le\|\vec w\|_2^2\|\vec a\|_2^2$ caps linear $\mathrm{WNG}$ at $M$ ($10\log_{10}M\ \mathrm{dB}$), attained uniquely when $\vec w\propto\vec a(\theta_0)$—equal-weight Delay-and-Sum (DSB).

DI and WNG form a classic seesaw on compact arrays, analyzed systematically in [Bitzer & Simmer 2001, §2.2.3, §2.2.5](https://doi.org/10.1007/978-3-662-04619-7_2): forcing high low-frequency DI on a centimeter-scale aperture demands large weight norms and low WNG, so practical designs constrain DI and WNG jointly ([Chapter 5 §5.3](05_beamforming.md#sec-5-3) and Figure 15).

<a name="sec-2-6-5"></a>

#### 2.6.5 Resolution Scale and Spatial Aliasing

Conventional delay-and-sum beamwidth $\sim\lambda/D$ sets the non-adaptive Rayleigh resolution scale, but it is not an unbreakable limit for all estimators. Subspace methods such as MUSIC and ESPRIT in Chapter 4 resolve sources closer than $\lambda/D$ (**super-resolution**) when manifold accuracy, SNR, and snapshot count suffice, at the cost of greater sensitivity to coherent multipath and calibration mismatch.

The hard geometric counterpart to mainlobe width is **spatial aliasing (grating lobes)**. Once spacing $d$ grows too large relative to $\lambda$, distinct physical bearings imprint identical modulo-$2\pi$ discrete phase sequences across all sensors. On Figure 7(b)'s 8-mic ULA steered to $\theta_0=60^\circ$ at $d=\lambda$, the minus branch of the grating-lobe condition $\sin\theta-\sin\theta_0=\pm\lambda/d$ gives

$$\begin{aligned}
\sin\theta&=\sin 60^\circ-1\approx0.8660-1=-0.1340\\
\Longrightarrow\quad\theta&=\arcsin(-0.1340)\approx-7.7^\circ,
\end{aligned}$$

This gives the full-height $0\ \mathrm{dB}$ grating lobe at $-7.7^\circ$ in Figure 7(b). With both endfire directions included, the spacing condition for no grating lobes is $d<\lambda/2$, or $f<c/(2d)$. The thresholds for $4\ \mathrm{cm}$ and $2\ \mathrm{cm}$ spacing are $4.29\ \mathrm{kHz}$ and $8.58\ \mathrm{kHz}$, respectively. Repetition of spatial phase is analogous to spectral folding in time sampling. The following derivation checks what happens at the equality.

**The Half-Wavelength Boundary and Endfire Ambiguity** (three steps):

1. Adjacent sensors experience plane-wave phase lag $\psi = 2\pi d\sin\theta/\lambda$ (measured from broadside);
2. If $\sin\theta-\sin\theta_0=m\lambda/d$ for any nonzero integer $m$, the inter-sensor phases differ by $2\pi m$. The two directions have the same steering vector, producing an equally high grating lobe.
3. Because $\sin\in[-1,1]$ bounds $|\sin\theta-\sin\theta_0|\le2$, setting $d<\lambda/2$ forces $\lambda/d>2$, leaving zero real solutions across visible space. Conversely, $d>\lambda/2$ forfeits full-field protection—whether a grating lobe enters visible space at a given steering angle $\theta_0$ depends on whether $\sin\theta_0 \pm \lambda/d$ lands inside $[-1,1]$.

Check the exact boundary $d=\lambda/2$: steering to $\theta_0=-90^\circ$ leaves $\sin(+90^\circ)-\sin(-90^\circ)=2=\lambda/d$, giving $+\pi$ and $-\pi$ inter-sensor phases (differing by $2\pi$) at opposite endfires. Strict uniqueness over closed $[-90^\circ,90^\circ]$ thus requires $d<\lambda/2$; the engineering rule "$d\le\lambda/2$" simply excludes endfire-to-endfire boundary degeneracy.

**[★★ Advanced] Unified Wave-Vector $\vec k$-Space and Reciprocal-Lattice Perspective (skippable on a first pass)**: Spatial aliasing mirrors time-domain sampling aliasing directly. Sampling a waveform every $T_s$ seconds creates periodic spectral copies spaced by $f_s=1/T_s$ that alias if they enter the signal band; placing microphones every $d$ meters samples space discretely, creating periodic wavenumber copies whose repeat points form the **reciprocal lattice**.

Formally, define the propagation **wave vector** $\vec k=-\kappa\vec u=-\frac{2\pi}{\lambda}\vec u$ ($\mathrm{rad/m}$), giving steering entries $a_m(\vec k)=e^{-\mathrm{j}\vec k^\top(\vec r_m-\vec r_1)}$. Real 3D propagating waves live on the sphere $\|\vec k\|_2=\omega/c$ (projecting onto a disk of radius $\omega/c$ for a planar array), and any reciprocal-lattice copy landing inside that visible set produces a grating lobe.

On a 1D ULA of spacing $d$, visible wavenumbers span $[-\kappa,+\kappa]$ (width $2\kappa$) while reciprocal copies sit $2\pi/d$ apart, so keeping copies outside visible space across all steering angles requires $2\pi/d > 2\kappa = 4\pi/\lambda \iff d < \lambda/2$; applying the same rule to a hexagonal grid gives $d<\lambda/\sqrt{3}$ in [Chapter 3 §3.2.2](03_array-geometry.md#sec-3-2-2) (Johnson & Dudgeon 1993; Van Trees 2002).

<a name="sec-2-6-6"></a>

#### 2.6.6 Theoretical Precision Floor: The Cramér–Rao Lower Bound

Whereas HPBW gauges when two nearby sources can be separated, single-source localization asks a statistical question: given sensor coordinates, SNR, and observation duration, what is the smallest bearing variance achievable by any unbiased estimator? That statistical benchmark is the **Cramér–Rao Lower Bound (CRLB)**. On a first reading, focus on the five physical levers that govern localization precision rather than matrix inversions:

- **Effective aperture $D$ and directional projection $\cos\theta$**: Wider aperture increases inter-sensor phase sensitivity to small angle shifts and lowers the variance floor. As a source approaches endfire ($\theta\to\pm90^\circ$), the projected aperture shrinks and precision degrades rapidly.
- **Sensor count $M$**: Expanding an array outward at fixed spacing $d$ enlarges aperture simultaneously, dropping variance rapidly as $1/M^3$; packing more sensors inside a fixed enclosure span $D$ improves variance only linearly as $1/M$.
- **Operating frequency and wavelength $\lambda$**: Higher frequencies (shorter wavelengths) increase the electrical size of the same physical array, steepening phase slope and sharpening local bearing precision.
- **Per-sensor SNR and independent snapshot count $L_{\mathrm{snap}}$**: Higher SNR or more stationary independent snapshots lower variance inversely; keep in mind that heavily overlapped STFT frames share samples, so effective independent snapshots are fewer than raw frame count.
- **Local curvature vs. global aliasing**: CRLB measures only local log-likelihood curvature around the true angle and cannot detect global grating lobes. Once spacing exceeds half a wavelength and creates a replica peak, CRLB can still report a tiny local standard deviation even when no estimator can separate the true bearing from the alias.

The complete partitioned Schur-complement derivation for a narrowband uniform linear array, closed-form Eq. (4-30), and the worked observation-budget table on a 6-mic tabletop array (Worked Example 4-6) appear together in **[Chapter 4 §4.8.2](04_doa-estimation.md#sec-4-8-2)**, ready to study alongside DOA estimation algorithms.

<a name="sec-2-6-7"></a>

#### 2.6.7 Worked Example 2-1: DI and WNG on the Same Array

Consider an $M=4$ half-wavelength ULA ($d=\lambda/2$, physical span $1.5\lambda$) steered to broadside ($\theta_0=0^\circ$) with equal-weight delay-and-sum ($w_m=1/4$). We verify why both metrics coincide at $\approx 6\ \mathrm{dB}$ at this exact spacing:

- **WNG in dB**: At broadside $\vec a(0^\circ)=[1,1,1,1]^\top$ and $\vec w=[1/4,1/4,1/4,1/4]^\top$, $\vec w^H\vec a=1$ and $\|\vec w\|_2^2=4\times(1/16)=1/4$ hit the linear ceiling $\mathrm{WNG}=4$, giving $\mathrm{WNG}_{\mathrm{dB}} = 10\log_{10}4 \approx$ **6.02 dB** ($\approx$ **6 dB**);
- **DI**: Integrating the 4-mic half-wavelength DSB pattern over the full 3D sphere in Eq. (2-12) (worked out term by term in E02-10) yields the identical $\mathrm{DI} = 10\log_{10}4 \approx$ **6.02 dB** ($\approx$ **6 dB**).

    Why does 3D spherically isotropic $\mathrm{DI}$ equal electronic $\mathrm{WNG}_{\mathrm{dB}}$ identically at $d=\lambda/2$? First rewrite the denominator of Eq. (2-12) in matrix form to link DI directly with the diffuse spatial coherence matrix $\mathbf\Gamma_{\mathrm{3D}}$:

    $$\begin{aligned}
    \frac{1}{4\pi}\int_{4\pi}|B(\Omega)|^2\,\mathrm{d}\Omega
    &= \frac{1}{4\pi}\int_{4\pi}\vec w^H\vec a(\Omega)\vec a^H(\Omega)\vec w\,\mathrm{d}\Omega \\
    &= \vec w^H\!\left(\frac{1}{4\pi}\int_{4\pi}\vec a(\Omega)\vec a^H(\Omega)\,\mathrm{d}\Omega\right)\!\vec w
    = \vec w^H\mathbf\Gamma_{\mathrm{3D}}\vec w.
    \end{aligned}$$

    Entry $(m,n)$ of $\mathbf\Gamma_{\mathrm{3D}}$ is the spatial coherence between two omnidirectional microphones spaced by $d=r_{mn}$. Three steps derive it from independent plane waves: treat a 3D isotropic diffuse field as infinitely many uncorrelated equal-power plane waves from all directions; each direction $\Omega$ contributes inter-sensor phase shift $e^{\mathrm{j}\kappa d\cos\vartheta}$; because distinct directions are uncorrelated, normalized coherence is the uniform spherical average of $e^{\mathrm{j}\kappa d\cos\vartheta}$ over $4\pi$ steradians ([Chapter 0 §0.5.4 Eq. (0-44)](00_math-foundations.md#sec-0-5-4); [Cook et al., *JASA* 1955](https://doi.org/10.1121/1.1908122)).

    **Note the temporary coordinate tilt**: Earlier sections kept the polar axis vertical; here, so the wave angle depends on a single polar coordinate $\vartheta$, we temporarily tip the sphere to align the **North Pole axis ($\vartheta=0$) along the two-mic baseline**. With solid-angle element $\mathrm{d}\Omega=\sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha$, substituting $u=\cos\vartheta$ ($\mathrm{d}u=-\sin\vartheta\,\mathrm{d}\vartheta$, swapping limits to drop the minus sign) yields:

    $$\begin{aligned}
    \Gamma_{\mathrm{3D}}(f,d)
    &=\frac{1}{4\pi}\int_{0}^{2\pi}\!\!\int_{0}^{\pi}
    e^{\mathrm{j}\kappa d\cos\vartheta}
    \sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha\\
    &=\frac{2\pi}{4\pi}\int_{-1}^{1}
    e^{\mathrm{j}\kappa d u}\,\mathrm{d}u
    =\frac{1}{2}\left[
    \frac{e^{\mathrm{j}\kappa d u}}{\mathrm{j}\kappa d}
    \right]_{-1}^{1}\\
    &=\frac{e^{\mathrm{j}\kappa d}-e^{-\mathrm{j}\kappa d}}
    {2\mathrm{j}\,\kappa d}
    =\frac{\sin(\kappa d)}{\kappa d}\\
    &=\frac{\sin(2\pi d/\lambda)}{2\pi d/\lambda}
    =\operatorname{sinc}\!\left(\frac{2d}{\lambda}\right).
    \end{aligned}$$

    At half-wavelength spacing $d=\lambda/2$, sensors separated by $q=|m-n|$ lags satisfy $2r_{mn}/\lambda=q$, giving $\operatorname{sinc}(q) = 0$ for every distinct pair ($q\ne0$). Hence $\mathbf\Gamma_{\mathrm{3D}}=\mathbf I_M$, the DI denominator simplifies to $\vec w^H\mathbf I_M\vec w=\|\vec w\|_2^2$, and the DI formula matches electronic $\mathrm{WNG}_{\mathrm{dB}}$ identically.

    *Convention note*: Throughout this book ([Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4), [Chapter 5 §5.1](05_beamforming.md#sec-5-1), [Appendix A](16_appendix-symbols-math.md#sec-16-1)), normalized $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$ ($\operatorname{sinc}(0)=1$) places zeros at nonzero integers $q$; papers using unnormalized $\sin x/x$ place the same zeros at $q\pi$.

    In automotive cabins or acoustically tiled, carpeted low-ceiling conference rooms where vertical reflections are heavily absorbed, residual noise hugs the horizontal plane closer to a 2D cylindrical diffuse field with coherence $J_0(\kappa d)$ (Exercise E02-19 quantifies the zero-crossing shift and excess noise leakage).

Scaling takeaway: at half-wavelength spacing under 3D diffuse statistics, 4-mic DSB delivers $\approx 6\ \mathrm{dB}$ on both $\mathrm{WNG}_{\mathrm{dB}}$ and $\mathrm{DI}$. At low frequencies ($d\ll\lambda/2$) where diffuse noise becomes strongly correlated ($\operatorname{sinc}(2d/\lambda)\approx1$), DSB keeps $\mathrm{WNG}_{\mathrm{dB}} = 6\ \mathrm{dB}$ while $\mathrm{DI}$ collapses toward $0\ \mathrm{dB}$; switching to superdirective weights lifts $\mathrm{DI}$ at the cost of plunging $\mathrm{WNG}_{\mathrm{dB}}$.

This also explains what you heard in [§2.5.5](#sec-2-5-5) on the 16-mic DEMAND river recording: long low-frequency wavelengths put $d\ll\lambda/2$ with $\operatorname{sinc}(2d/\lambda)\approx 1$, so deep water rumble adds almost in phase with DI near $0\ \mathrm{dB}$, whereas shorter high-frequency wavelengths decorrelate near zero and soften the splash hiss noticeably.

All four metrics above rest on far-field plane-wave manifolds. When a talker moves close to the array and enters the near field (§2.2), steering vectors, scan grids, and parameter vectors need to incorporate range explicitly.

> **Unit C Self-Check (§2.6 · Beampattern & Four Yardsticks)**
> 1. Conjugate transpose $^H$ in $y=\vec w^H\vec x$ cancels propagation phases; normalizing a plot's peak to $0\ \mathrm{dB}$ does not prove $\vec w^H\vec a=1$.
> 2. HPBW measures mainlobe width, SLL measures sidelobe leakage, DI measures diffuse-reverb suppression, and WNG guards against self-noise blow-up; on compact arrays DI and WNG trade off sharply.
> 3. Guaranteeing zero full-field ghost grating lobes requires $d<\lambda/2$; at $d=\lambda/2$ in a 3D isotropic diffuse field, 4-mic DSB attains $\mathrm{DI}=\mathrm{WNG}_{\mathrm{dB}}=6.02\ \mathrm{dB}$.
> 4. With Unit C complete, you are ready for [Chapter 3 Array Geometry](03_array-geometry.md); continue into `[★★ Advanced]` §2.7 whenever working with close-talk headsets or large conference bars.

<a name="sec-2-7"></a>

### 2.7 Near-Field Model: Spherical Steering, Range Observability, and Model Selection [★★ Advanced]

> **Reading Guide (Connecting §2.2)**: This section turns the near-field spherical-wave intuition from §2.2 into quantitative equations, deriving the $1/r_m$ spherical steering vector, the second-order Fresnel curvature expansion, and endfire degeneracy. On a first pass, you may jump straight into Chapter 3 and return here whenever working with close-talk or large-aperture arrays.

Far-field plane-wave delays depend solely on bearing ($\theta$ in 2D, $(\theta,\phi_{\mathrm{el}})$ in 3D) and cannot infer source distance from relative phase alone. When a talker moves close enough for wavefront curvature to matter, true sensor-to-source distances modulate both propagation phases and $1/r_m$ amplitudes, opening up range observability under suitable geometry.

<a name="sec-2-7-1"></a>

#### 2.7.1 Reference-Microphone-Normalized Spherical Steering Vector

For an isotropic free-field point source at $\vec p$ and omnidirectional microphone $m$ at $\vec r_m$ separated by Euclidean distance $r_m=\|\vec p-\vec r_m\|_2>0$, complex acoustic pressure decays inversely with range while accumulating propagation phase $-2\pi f r_m/c$:

$$\frac{e^{-\mathrm{j}2\pi f r_m/c}}{r_m},\qquad
r_m=\|\vec p-\vec r_m\|_2.$$

Using the same normalization as §2.3—referencing direct arrival at microphone 1 by absorbing $\frac{1}{r_1}e^{-\mathrm{j}2\pi f r_1/c}$ into scalar $s$—yields the **near-field spherical-wave steering vector** $\vec a(f,\vec p)$ parameterized by 3D position $\vec p$:

$$\begin{aligned}
\phi_m&=\frac{2\pi f}{c}(r_m-r_1),\\
a_m(f,\vec p)&=\frac{r_1}{r_m}e^{-\mathrm{j}\phi_m}.
\end{aligned}\tag{2-14}$$

Contrast Eq. (2-14) against far-field steering across two structural changes:

1. **Exact spherical phase $\phi_m$**: Multiplies exact distance difference $r_m-r_1$ ($\mathrm{m}$) by $\kappa=2\pi f/c$, preserving wavefront curvature instead of linearizing to $-(\vec r_m-\vec r_1)^\top\vec u$;
2. **Inverse-distance amplitude ratio $r_1/r_m$**: Sensors closer to the source than microphone 1 have $|a_m|>1$ and farther sensors have $|a_m|<1$, with $a_1(f,\vec p)=1$ at the reference sensor.

On baffled enclosures or directional capsules, hardware directional gain ratios $G_m(f,\Omega_m)/G_1(f,\Omega_1)$ multiply atop $r_1/r_m$, so calibration and ranging should separate enclosure shadowing from geometric $r_1/r_m$.

<a name="sec-2-7-2"></a>

#### 2.7.2 Range Observability and Unidentifiable Degeneracies

How does a near-field array extract range $r$ from phase? Center the coordinate origin at the array centroid, place the source at $\vec p=r\vec u$ ($r=\|\vec p\|_2>0$, $\|\vec u\|_2=1$), and denote sensor offsets from the centroid by $\vec q_m$.

Expand the exact squared distance and factor out $r^2$:

$$\begin{aligned}
r_m^2&=\|r\vec u-\vec q_m\|_2^2\\
&=r^2-2r\,\vec u^\top\vec q_m+\|\vec q_m\|_2^2
=r^2(1+\xi),\\
\xi&=-\frac{2\vec u^\top\vec q_m}{r}
+\frac{\|\vec q_m\|_2^2}{r^2}.
\end{aligned}$$

For $\delta=\|\vec q_m\|_2/r\ll1$, apply the second-order Taylor expansion of $g(\xi)=(1+\xi)^{1/2}$ around $\xi=0$ (see [Chapter 0 §0.2.1 Eq. (0-7)](00_math-foundations.md#sec-0-2-1)): from $g(0)=1$, $g'(0)=\frac12$, and $g''(0)=\frac12(-\frac12)=-\frac14$, dividing by $2!=2$ produces the second-order coefficient $-\frac18$:

$$\begin{aligned}
\sqrt{1+\xi}
&=1+\frac12\xi-\frac18\xi^2+O(\xi^3).
\end{aligned}$$

Substitute $\xi=-\frac{2\vec u^\top\vec q_m}{r}+\frac{\|\vec q_m\|_2^2}{r^2}$ and retain terms through $O(\delta^2)$. The linear term contributes $\frac12\xi=-\frac{\vec u^\top\vec q_m}{r}+\frac{\|\vec q_m\|_2^2}{2r^2}$, while the quadratic term contributes $-\frac18\xi^2=-\frac18\cdot\frac{4(\vec u^\top\vec q_m)^2}{r^2}+O(\delta^3)=-\frac{(\vec u^\top\vec q_m)^2}{2r^2}+O(\delta^3)$.

Multiplying back by $r$ and collecting like powers yields the second-order Fresnel range expansion:

$$\begin{aligned}
r_m&=r\sqrt{1+\xi}\\
&=r\biggl(1-\frac{\vec u^\top\vec q_m}{r}
+\frac{\|\vec q_m\|_2^2}{2r^2}\\
&\quad -\frac{(\vec u^\top\vec q_m)^2}{2r^2}+O(\delta^3)\biggr)\\
&=r-\vec u^\top\vec q_m
+\frac{\|\vec q_m\|_2^2-(\vec u^\top\vec q_m)^2}{2r}\\
&\quad +O\!\left(\frac{\|\vec q_m\|_2^3}{r^2}\right).
\end{aligned}\tag{2-15}$$

Specializing Eq. (2-15) to a 1D ULA along $+x$ ($\vec q_m=[x_m,0]^\top$, $\vec u=[\sin\theta,\cos\theta]^\top$) gives $\vec u^\top\vec q_m = x_m\sin\theta$ and numerator $x_m^2(1-\sin^2\theta)=x_m^2\cos^2\theta$, matching the law-of-cosines expansion

$$r_m = \sqrt{r^2 - 2rx_m\sin\theta + x_m^2} \approx r - x_m\sin\theta + \frac{x_m^2\cos^2\theta}{2r},$$

used directly in Exercise [E02-09](#e02-09) and [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3): curvature peaks at broadside ($\theta=0^\circ$) and vanishes identically at endfire ($\cos\theta=0$).

Check dimensions and limits first: every term carries meters ($\mathrm{m}$), such as $\|\vec q_m\|_2^2/(2r)$ having units $\mathrm{m}^2/\mathrm{m}=\mathrm{m}$, and as $r\to\infty$ the quadratic term vanishes as $1/r$ to recover a far-field plane wave. Equation (2-15) separates three physical orders:

- **Zeroth-order common range $r$**: Cancels out identically upon subtracting reference $r_1$, conveying no relative phase cue;
- **First-order linear projection $-\vec u^\top\vec q_m$**: Depends solely on unit bearing $\vec u$, providing the far-field DOA cue;
- **Second-order curvature $\frac{\|\vec q_m\|_2^2-(\vec u^\top\vec q_m)^2}{2r}$**: Writing the transverse sensor offset perpendicular to line of sight $\vec u$ as $\vec q_{m,\perp}$, the numerator equals $\|\vec q_{m,\perp}\|_2^2$. At broadside ($\vec u^\top\vec q_m=0$) with edge offset $D/2$, this recovers the Fraunhofer excess path $D^2/(8r)$ from §2.2. Smaller $r$ and wider transverse aperture amplify quadratic curvature, making $r$ observable from phase.

Equation (2-15) also exposes an instructive geometric degeneracy: on a collinear array when a near-field point source lies strictly along **endfire** ($\vec q_m \parallel \vec u$ for every $m$), transverse offsets vanish identically, exact distances equal the first-order linear term, and **spherical phase curvature vanishes identically**.

Phase alone then conveys zero curvature range cue, even though inverse-distance amplitude ratios $r_1/r_m$ remain large—at $0.2\ \mathrm{m}$ endfire in E02-09, the nearest sensor receives $2\times$ the center amplitude despite $0^\circ$ phase curvature error. Whenever $D^2/(r\lambda)\ll1$, single-aperture ranging becomes ill-conditioned, and robust 3D localization deploys spatially separated subarrays for triangulation.

Figure 137 contrasts near-field spherical curvature, $1/r_m$ amplitude ratios, and plane-wave phase mismatch across broadside and endfire geometries (click [open Figure 137 full resolution](../figures_en/fig137_nearfield_wavefront_mismatch.png)):

![Figure 137: Near-field spherical wavefront curvature, 1/rm amplitude decay, and plane-wave phase mismatch](../figures_en/fig137_nearfield_wavefront_mismatch.png)

Notice the twin diagnostic cues in Figure 137: broadside near-field waves bend quadratically in phase relative to a plane wave, whereas endfire near-field waves show zero phase curvature yet strong $1/r_m$ amplitude contrast—confirming that near-field checks must inspect phase and amplitude together.

<a name="sec-2-7-3"></a>

#### 2.7.3 Model Selection Must Check Both Phase and Amplitude

Combining §2.2 and §2.7, choosing between far-field $\vec a(f,\theta)$ and near-field $\vec a(f,\vec p)$ requires checking three criteria at the **highest operating frequency** (shortest wavelength $\lambda_{\min}$):

1. Whether the half-aperture ratio satisfies $r\gg a$;
2. Whether quadratic curvature phase stays inside algorithmic tolerance ($r>2D^2/\lambda_{\min}$ for conventional beams, stricter for deep adaptive nulls);
3. Whether the closest-to-farthest amplitude ratio $r_{\max}/r_{\min}$ remains close to $1$.

Violating any of the three calls for the spherical manifold Eq. (2-14) and expanding Chapter 4 search grids from pure bearing to bearing–range or 3D Cartesian grids (as in [Chapter 4 §4.3](04_doa-estimation.md#sec-4-3) SRP-PHAT). Closed-form three-microphone broadside *acoustic distance bubbles* exploiting Eq. (2-15) curvature to preserve a near talker while nulling a co-directional far interferer—along with their $d^4$ self-noise boundary—are derived in [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3).

With the physical and mathematical foundations of array signal processing firmly in place—spanning geometric delays, complex phasors, near/far-field manifolds, room acoustics, STFT/WOLA framing, spatial covariances, and beampattern metrics—Chapter 3 turns to physical sensor layouts across linear, circular, planar, spherical, and sparse coarray geometries.

<a name="sec-2-8"></a>

### 2.8 Chapter Exercises

> **Scope & Reproduction Note**: Companion synthetic WAVs isolate single-step propagation and STFT effects (shared conventions in the [15-Minute Quick-Start](00a_quickstart.md) and [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)). Run `E02-01`–`E02-06` via the [cross-chapter spatial exercise script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), `E02-07`–`E02-08` via the [spatial precision exercise script](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py) and [spatial model exercise script](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py), and `E02-09`–`E02-20` via the [Chapter 2 companion experiment script](../codes/chapters/ch02/chapter02_experiments.py).

| Tier | Exercise IDs | Topics & Study Path |
|---|---|---|
| **Core & Foundations** | `E02-01`–`E02-17`, `E02-20` | STFT frame counts & NOLA, channel phase signs, covariance normalization & time constants, one-sided Parseval power & window factors, near-field amplitude/phase error, DI integrals, $T_{60}$ vs. DRR, short RIR & MTF convolution, source–noise correlation counterexample, ESS deconvolution, and fractional-delay interpolation |
| **★★ Advanced & Cross-Chapter** | `E02-18`, `E02-19` | `E02-18` analyzes orthogonal STFT consistency projection boundaries; parts 1–2 of `E02-19` connect directly to §2.6.7 and [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4) / [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1) diffuse coherence zeros, while part 3 (superdirective weights) is best revisited after [Chapter 5 §5.3](05_beamforming.md#sec-5-3) |

<a id="e02-01"></a>

#### E02-01: Why Does the Same Recording Yield Two Different Frame Counts?

On a $1\ \mathrm{s}$, $8\ \mathrm{kHz}$ signal with $256$-sample window and $64$-sample hop, compare `center=False` vs. `center=True`, and compare $256$-point vs. $512$-point real FFTs on the same $256$-sample frame: which array dimensions change, and what physical information remains unchanged?

**Reference Solution**: Window length is $8000\times0.032=256$ samples ($32\ \mathrm{ms}$), hop is $8000\times0.008=64$ samples ($8\ \mathrm{ms}$, $75\%$ overlap). Here the uncentered last frame fits exactly, so `center=False` gives $\lfloor(8000-256)/64\rfloor+1=122$ frames; `center=True` pads $128$ zeros at each end to length $8256$, yielding $\lfloor(8256-256)/64\rfloor+1=126$ frames.

Apply NumPy’s real FFT to the same windowed 256-sample frame with the two length arguments. In the tutorial STFT helper, the `n_fft` argument also sets the frame length.

Taking $256$-point vs. $512$-point one-sided real FFTs outputs $256/2+1=129$ vs. $512/2+1=257$ frequency bins at spacings $8000/256=31.25\ \mathrm{Hz}$ vs. $8000/512=15.625\ \mathrm{Hz}$. Within-frame zero-padding interpolates the DTFT grid more finely without increasing observation duration or narrowing window mainlobe resolution; similarly, the $4$ extra boundary-padded frames contain zero newly captured acoustic samples.

<a id="e02-02"></a>

#### E02-02: Checking Channel Order Using Complex Covariance.

Each of two channels has power $2$, with microphone 1 leading microphone 2 in phase by $30^\circ$. Construct two snapshots $\vec x$ and $-\vec x$ with zero empirical mean, and compute the second-moment matrix, eigenvalues, and off-diagonal phase after swapping channel order.

**Reference Solution**: Take $\vec x=\sqrt{2}\,[e^{\mathrm{j}\pi/6},1]^\top$. Because $\vec x$ and $-\vec x$ share identical outer products, their two-frame average has diagonals $R_{11}=R_{22}=2$, upper-right entry $R_{12}=2e^{\mathrm{j}\pi/6}=\sqrt{3}+\mathrm{j}$, and lower-left entry $R_{21}=R_{12}^*=\sqrt{3}-\mathrm{j}$, with $\det = 4-|R_{12}|^2=0$, trace $4$, and eigenvalues $\{0, 4\}$.

If PCB wiring or audio channel indexing swaps the two channels without swapping sensor coordinates in software, $R_{12}$ conjugates to $\sqrt{3}-\mathrm{j}$, flipping phase from $+30^\circ$ to $-30^\circ$ and mirroring estimated bearings left-to-right.

Check conjugation conventions on third-party cross-spectral routines as well: [SciPy `csd(x, y)`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.csd.html) computes $X^*Y$, whereas Eq. (2-6) places $X_1X_2^*$ in entry $(1,2)$.

Test with an 8-point unit impulse: placing mic 1 at sample $1$ ($X_1=e^{-\mathrm{j}\pi/4}$ at bin $1$) and mic 2 at sample $0$ ($X_2=1$) makes $X_1X_2^*$ and $X_1^*X_2$ conjugates whose IDFTs peak at circular lags $+1$ (index $1$) vs. $-1$ (index $7$). Because both conventions produce valid Hermitian PSD matrices, checking non-negative eigenvalues alone does not catch flipped conjugation; verify once with a known-delay impulse.

<a id="e02-03"></a>

#### E02-03: With Plenty of Overlap, Why Can the Very First Sample Still Be Unrecoverable?

Draw $1\ \mathrm{s}$ of $8\ \mathrm{kHz}$ zero-mean Gaussian samples (seed `20260922`) using a $256$-point periodic Hann window and $64$-sample hop, comparing `center=True` vs. `center=False` STFT/iSTFT round-trips.

**Reference Solution**: With `center=True` trimmed back to the original length, double-precision round-trip maximum absolute error stays below $10^{-12}$. With `center=False` (no leading half-window pad), initial sample $n=0$ is covered solely by frame $0$'s leading tap $g[0]=0$, forcing denominator $D_g[0]=0$ in Eq. (2-9) and violating [SciPy's NOLA condition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html).

Accordingly, our `istft` raises an explicit non-invertibility error rather than silently zeroing sample $0$. Checking "$75\%$ overlap" is not enough—every retained sample must satisfy $D_g[n]>0$. Causal streaming systems without lookahead padding either use asymmetric nonzero startup windows or discard the initial half-window ramp.

<a id="e02-04"></a>

#### E02-04: Does a Nonzero Mask Sum Guarantee an Invertible Covariance?

Given three two-channel snapshots $[1,0]^\top$, $[0,1]^\top$, and $[1,1]^\top$, evaluate $\sum_t q_t\vec x_t\vec x_t^H/\sum_t q_t$ under masks $[1,0,1]$ vs. $[1,0,0]$, and test whether doubling the first mask to $[2,0,2]$ alters the result.

**Reference Solution**: Mask $[1,0,1]$ averages frames 1 and 3 (weight sum $2$), whereas $[1,0,0]$ retains only frame 1:

$$\mathbf R_A=\begin{bmatrix}1&1/2\\1/2&1/2\end{bmatrix},\qquad
\mathbf R_B=\begin{bmatrix}1&0\\0&0\end{bmatrix}.$$

$\mathbf R_A$ has $\det = 1/4$ and full rank $2$ (invertible), whereas $\mathbf R_B$ has $\det = 0$ and rank $1$ (singular). Scaling $[1,0,1]$ to $[2,0,2]$ cancels $2$ between numerator and denominator, leaving $\mathbf R_A$ unchanged (see [E02-06](#e02-06) for rescaling safeguards across wide dynamic ranges).

Effective weight concentration $L_w=(\sum_t q_t)^2/\sum_t q_t^2$ equals $2$ vs. $1$ here, yet large $L_w$ alone does not guarantee full rank—$100$ identical collinear snapshots with $q_t=1$ give $L_w=100$ and rank $1$. When $q_t\equiv 0$, reject estimation explicitly rather than dividing by a tiny constant.

<a id="e02-05"></a>

#### E02-05: Why Is Recursive Covariance Biased Low at Startup?

For constant snapshot $\vec x=[1,2]^\top$ initialized at $\mathbf S_0=\mathbf 0$ under $\mathbf S_t=0.5\mathbf S_{t-1}+0.5\vec x\vec x^H$, evaluate unnormalized $\mathbf S_t$, cumulative weight $b_t$, and normalized $\mathbf S_t/b_t$ across steps $t=1,2,3$.

**Reference Solution**: With $\mathbf Q=\vec x\vec x^H = \begin{bmatrix}1&2\\2&4\end{bmatrix}$, steps $1,2,3$ accumulate $0.5\mathbf Q$, $(0.5^2+0.5)\mathbf Q=0.75\mathbf Q$, and $(0.5^3+0.5^2+0.5)\mathbf Q=0.875\mathbf Q$:

| Step $t$ | Cumulative Weight $b_t=1-2^{-t}$ | Unnormalized $\mathbf S_t$ | Normalized $\mathbf S_t/b_t$ |
|---:|---:|---|---|
| 1 | $0.500$ | $0.500\mathbf Q$ | $\mathbf Q$ |
| 2 | $0.750$ | $0.750\mathbf Q$ | $\mathbf Q$ |
| 3 | $0.875$ | $0.875\mathbf Q$ | $\mathbf Q$ |

The slow ramp-up of $\mathbf S_t$ is purely a zero-initialization artifact ($b_t<1$) rather than growing signal power; dividing by $b_t$ restores unbiased $\mathbf Q$ immediately at step 1 (while keeping rank $1$, since scale correction adds no spatial diversity). Under frame skipping, VAD pauses, or soft masks, propagate $b_t=\alpha b_{t-1}+(1-\alpha)q_t$ dynamically rather than hardcoding $1-2^{-t}$.

<a id="e02-06"></a>

#### E02-06: Does a Tiny Mask Value Mean No Data Exists?

Extending the positive scale invariance of [E02-04](#e02-04) on snapshots $[1,0]^\top, [0,1]^\top, [1,1]^\top$ to unnormalized soft masks spanning multiple orders of magnitude, test $q_t=c\,[1,0,1]$ for $c\in\{10^{-4},1,10^4\}$ on both normalized $\hat{\mathbf R}$ and distortionless MVDR weights. Explain why direct weighted accumulation runs into numerical trouble when unnormalized soft masks are uniformly tiny (or huge), and how to distinguish uniformly small positive weights from all-zero empty frames.

**Reference Solution**: For any positive scale factor $c>0$, dividing the weighted outer-product sum $c\begin{bmatrix}2&1\\1&1\end{bmatrix}$ by total weight $2c$ cancels $c$ algebraically. Thus $c\in\{10^{-4},1,10^4\}$ all recover the same $\hat{\mathbf R}=\begin{bmatrix}1&1/2\\1/2&1/2\end{bmatrix}$ as in [E02-04](#e02-04) and leave distortionless MVDR weights $\vec w_{\mathrm{MVDR}}=\hat{\mathbf R}^{-1}\vec a/(\vec a^H\hat{\mathbf R}^{-1}\vec a)$ strictly invariant.

In practice, unnormalized soft masks produced from log-likelihoods can span a wide dynamic range. Multiplying or squaring very small weights directly (such as computing $L_w=(\sum_t q_t)^2/\sum_t q_t^2$ from E02-04) can underflow intermediate values to zero in finite precision and trigger division by zero; conversely, squaring very large weights can overflow. Hardcoding an arbitrary absolute threshold such as "declare silence whenever $\sum_t q_t<10^{-3}$" also misclassifies valid low-amplitude soft masks as empty frames.

When converting log weights to masks, subtract the maximum log weight at each frequency and normalize with **log-sum-exp**. Before accumulating the covariance, divide the positive weights at that frequency by their maximum $q_{\max}=\max_t q_t$. The largest weight becomes $1$. The common factor cancels in $\hat{\mathbf R}$, and the rescaled weights avoid unnecessary underflow or overflow.

If $q_t=0$ for every frame, the bin contains no observations with positive weight. Use the previous valid covariance or a fixed beam for this bin. Adding a small denominator would return a zero matrix with no observational basis. See [the covariance implementation](../codes/chapters/ch03/core/covariance.py) and [the spatial exercises](../codes/chapters/ch00/cross_chapter/exercises_spatial.py).

<a id="e02-07"></a>

#### E02-07: Under the Same Forgetting Factor, Why Does Changing Hop Size Slow Tracking Down?

Under $\mathbf S_t=\alpha\mathbf S_{t-1}+(1-\alpha)\mathbf Q_t$ at fixed $\alpha=0.98$, compare the $1/e$ decay time constant $\tau_{\mathrm{ema}}$ across update intervals $\Delta t_{\mathrm{upd}}=8\ \mathrm{ms}$ vs. $16\ \mathrm{ms}$, and compute the $\alpha$ values required to maintain a $\tau_{\mathrm{ema}}=0.4\ \mathrm{s}$ physical time constant in both cases.

**Reference Solution**: Convert discrete update steps to physical seconds first ($\Delta t_{\mathrm{upd}}=H/f_s$ when updating every frame). After $k$ updates, the initial state weight decays to $\alpha^k$. Equating $\alpha^{t/\Delta t_{\mathrm{upd}}}=e^{-t/\tau_{\mathrm{ema}}}$ at $t=k\,\Delta t_{\mathrm{upd}}$ gives $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$ and inverse formula $\alpha=e^{-\Delta t_{\mathrm{upd}}/\tau_{\mathrm{ema}}}$:

| Update Interval $\Delta t_{\mathrm{upd}}$ | Time Constant $\tau_{\mathrm{ema}}$ at Fixed $\alpha=0.98$ | Required $\alpha=e^{-\Delta t_{\mathrm{upd}}/\tau_{\mathrm{ema}}}$ for $\tau_{\mathrm{ema}}=0.4\ \mathrm{s}$ |
|---:|---:|---:|
| $0.008\ \mathrm{s}$ | $0.3960\ \mathrm{s}$ | $0.9802$ |
| $0.016\ \mathrm{s}$ | $0.7920\ \mathrm{s}$ | $0.9608$ |

Doubling hop size from $8\ \mathrm{ms}$ to $16\ \mathrm{ms}$ halves updates per second. Keeping $\alpha=0.98$ doubles the memory tail from $\approx 0.40\ \mathrm{s}$ to $\approx 0.79\ \mathrm{s}$ and makes adaptive beams lag behind moving talkers, so recompute $\alpha=e^{-\Delta t_{\mathrm{upd}}/\tau_{\mathrm{ema}}}$ whenever hop size or frame decimation changes (during VAD freeze, state holds constant rather than decaying with wall-clock time).

Asymptotic EMA weights $q_k=(1-\alpha)\alpha^k$ ($k\ge0$) satisfy $\sum_{k=0}^\infty q_k=1$ and $\sum_{k=0}^\infty q_k^2=(1-\alpha)/(1+\alpha)$, giving $L_w=(1+\alpha)/(1-\alpha)=99$ at $\alpha=0.98$. Because overlapping STFT frames share samples, $L_w=99$ is far fewer than $99$ independent snapshots.

<a id="e02-08"></a>

#### E02-08: Why Doesn't the Sum of Squared One-Sided Spectral Magnitudes Equal Signal Power?

On four real unwindowed samples $x=[1,0,-1,0]$, NumPy's unnormalized forward `rfft(x)` returns `[0, 2, 0]`. Compute original four-sample mean square, then zero-pad the FFT to 8 points and check whether original mean square changes.

**Reference Solution**:

1. **Time-domain ground truth**: $(1^2+0^2+(-1)^2+0^2)/4=0.5$ (discrete mean square; $\mathrm{Pa}^2$ if calibrated).
2. **Restoring omitted negative-frequency energy**: By unnormalized $N$-point two-sided Parseval's identity, zero-padding leaves time-domain energy unchanged: $\sum_{n=0}^{N_x-1}|x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1}|X[k]|^2$. Full 4-point DFT is `[0, 2, 0, 2]`, whereas `rfft` uses conjugate symmetry ($|X[N-k]|^2=|X[k]|^2$) to store only `[0, 2, 0]`. Interior positive bins paired with conjugate negative bins therefore carry weight $2$, while unpaired DC ($k=0$) and even-$N$ Nyquist ($k=N/2$) carry weight $1$; folding the sum into one-sided $X_+[k]$ and dividing by $N_x$ yields original mean square $P_x$:

    $$\begin{aligned}
    E_x&=\sum_{n=0}^{N_x-1}|x[n]|^2\\
    &=\frac{1}{N}\sum_{k=0}^{\lfloor N/2\rfloor}c_k|X_+[k]|^2,\\
    P_x&=\frac{1}{N N_x}\sum_{k=0}^{\lfloor N/2\rfloor}c_k|X_+[k]|^2,\\
    c_k&=\begin{cases}
    1,&k\in\mathcal{E},\\
    2,&k\notin\mathcal{E},
    \end{cases}
    \end{aligned}\tag{2-16}$$

    where self-conjugate endpoint set is $\mathcal{E}=\{0\}$ for odd $N$ and $\mathcal{E}=\{0,N/2\}$ for even $N$. At $N_x=N=4$, weighted sum $1\times0^2+2\times2^2+1\times0^2=8$ divided by $N N_x=16$ gives $P_x=8/16=0.5$.

3. **Five representative sequences & zero-padding checks** ("Weighted Sum" = $\sum_k c_k|X_+[k]|^2$):

    | Sequence & Operation | Support $N_x$ | FFT $N$ | Weighted Sum | Original Mean Square $P_x$ |
    |---|---:|---:|---:|---:|
    | $[1,0,-1,0]$, unpadded | 4 | 4 | 8 | $0.5000$ |
    | $[1,1,1,1]$, pure DC | 4 | 4 | 16 | $1.0000$ |
    | $[1,-1,1,-1]$, pure Nyquist | 4 | 4 | 16 | $1.0000$ |
    | $[1,0,-1,0]$, padded with 4 zeros | 4 | 8 | 16 | $0.5000$ |
    | $[1,-1,0]$, odd-length FFT | 3 | 3 | 6 | $0.6667$ |

Zero-padding $[1,0,-1,0]$ to $N=8$ yields one-sided $[0,1+\mathrm{j},2,1-\mathrm{j},0]$ with weighted sum $2\times(2+4+2)=16$; dividing by $N N_x=8\times4=32$ preserves $P_x=0.5$ identically (dividing by $N^2=64$ dilutes power across the 4 appended zeros to $0.25$).

On odd $N=3$ without a Nyquist bin, $[0, 1.5+\mathrm{j}\sqrt{3}/2]$ carries weight $c_1=2$ on its top bin to give $6/(3\times3)=2/3$. Meanwhile, one-sided periodogram PSD $S_{xx}[k]=c_k|X_+[k]|^2/(f_s N_x)$ ($\text{power}/\mathrm{Hz}$) multiplied by bin width $f_s/N$ sums straight back to Eq. (2-16) ([NumPy `rfft`](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html), [SciPy `periodogram`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html)).

<a id="e02-09"></a>

#### E02-09: When Phase Error Is Tiny, Can Amplitude Differences Be Ignored?

Three omnidirectional mics sit at $x=[-0.1,0,0.1]\ \mathrm{m}$ referenced to the center mic at $c=343\ \mathrm{m/s}$, $f=1\ \mathrm{kHz}$. Compare exact spherical steering against equal-amplitude plane-wave steering at ranges $0.2\ \mathrm{m}$ and $2\ \mathrm{m}$ across broadside $0^\circ$ and positive endfire $90^\circ$.

**Reference Solution**: At broadside $0^\circ$, outer sensors sit at $\sqrt{r^2+0.1^2}$ vs. center $r$; at endfire $90^\circ$ ($r>0.1\ \mathrm{m}$ along $+x$), distances are $[r+0.1,\,r,\,r-0.1]$. By Eq. (2-14), amplitude ratio is $r/r_m$ and unwrapped spherical-minus-planar phase error is $-360f\,[r_m-r+x_m\sin\theta]/c$ (deg):

| Source Range & Bearing | Left / Center / Right Amplitude $r/r_m$ | Left / Center / Right Phase Error (°) |
|---|---|---|
| $0.2\ \mathrm{m}$, $0^\circ$ | $0.894427$ / $1$ / $0.894427$ | $-24.776814$ / $0$ / $-24.776814$ |
| $2\ \mathrm{m}$, $0^\circ$ | $0.998752$ / $1$ / $0.998752$ | $-2.622269$ / $0$ / $-2.622269$ |
| $0.2\ \mathrm{m}$, $90^\circ$ | $0.666667$ / $1$ / $2.000000$ | $0$ / $0$ / $0$ |
| $2\ \mathrm{m}$, $90^\circ$ | $0.952381$ / $1$ / $1.052632$ | $0$ / $0$ / $0$ |

At $0.2\ \mathrm{m}$ broadside, $\sqrt{0.05}\approx0.2236068\ \mathrm{m}$ gives $0.0236068\ \mathrm{m}$ excess path and $-24.78^\circ$ phase error.

Notably, row 3 ($0.2\ \mathrm{m}$, $90^\circ$ endfire) has collinear distances $0.3,0.2,0.1\ \mathrm{m}$ minus $0.2\ \mathrm{m}$ matching planar projections $\mp0.1\ \mathrm{m}$ identically, giving **exact $0^\circ$ phase curvature error**—yet the right sensor at $0.1\ \mathrm{m}$ receives **$2\times$ the center amplitude and $3\times$ the left amplitude**. Near-field checks should always inspect phase curvature and amplitude ratios together.

<a id="e02-10"></a>

#### E02-10: Why Do Spherical Averaging and Horizontal Circular Averaging Give Different DI Values?

On a 4-element half-wavelength broadside Uniform Linear Array with $w_m=1/4$ and axial direction cosine $u$, normalized response $B(u)=\tfrac14\sum_{m=0}^{3}e^{\mathrm{j}\pi mu}$ satisfies $B(0)=1$. Compute the average power response and Directivity Index (DI) under a 3D spherically isotropic sound field vs. a 2D horizontal circularly isotropic sound field, compare both against $\mathrm{WNG}_{\mathrm{dB}}$, and explain the geometric reason why the two DI values differ.

**Reference Solution**:

- **3D spherically isotropic field**: Axisymmetric spherical solid-angle integration maps onto $u\in[-1,1]$ with uniform density $\frac12\,\mathrm{d}u$:

    $$\begin{aligned}
    \overline{P}_{\mathrm{3D}}
    &=\frac12\int_{-1}^{1}|B(u)|^2\,\mathrm{d}u\\
    &=\frac{1}{16}\sum_{m=0}^{3}\sum_{n=0}^{3}
    \frac12\int_{-1}^{1}e^{\mathrm{j}\pi(m-n)u}\,\mathrm{d}u\\
    &=\frac{1}{16}\Biggl[4\cdot 1\\
    &\quad +\sum_{m\ne n}\frac{1}{2}\left[
    \frac{e^{\mathrm{j}\pi(m-n)u}}{\mathrm{j}\pi(m-n)}
    \right]_{-1}^{1}\Biggr]\\
    &=\frac{1}{16}\Biggl[4+\sum_{m\ne n}
    \frac{\sin[\pi(m-n)]}{\pi(m-n)}\Biggr]
    =\frac{4}{16}=\frac14,
    \end{aligned}$$

    since the $4$ diagonal integrals ($m=n$) equal $1$ while off-diagonals vanish via $\frac{\sin[\pi(m-n)]}{\pi(m-n)}=0$—giving $\mathrm{DI}_{\mathrm{3D}} = -10\log_{10}(1/4) = 10\log_{10}4\approx6.020600\ \mathrm{dB}$, matching $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}4$ identically.

- **2D horizontal circularly isotropic field**: Averaging $|B(\sin\theta)|^2$ uniformly over $\theta\in[0,2\pi)$ yields $\overline{P}_{\mathrm{2D}}\approx0.168327$, or $\mathrm{DI}_{\mathrm{2D}}\approx7.7385\ \mathrm{dB}$.

    Why higher? Uniform $\theta$ lingers near endfire $\theta=\pm90^\circ$ where $\mathrm{d}u=\cos\theta\,\mathrm{d}\theta\to0$, concentrating integration weight right where $B(\pm 1)=0$ and shrinking denominator power. When reading a paper's DI curves, check whether the integral runs over the 3D sphere or the 2D horizontal circle.

<a id="e02-11"></a>

#### E02-11: With the Same Reverberation Time, Can DRR Still Differ?

Using a shared synthetic source and explicitly separated RIR components—direct tap at $12\ \mathrm{ms}$ plus a stochastic reflection tail starting $20\ \mathrm{ms}$ post-direct built from a fixed Gaussian sequence multiplied by envelope $\exp[-3\ln(10)t/T_{60}]$ and scaled to target energy—compare three nominal pairs: $(T_{60},\mathrm{DRR})=(0.2\ \mathrm{s},0\ \mathrm{dB})$, $(0.6\ \mathrm{s},0\ \mathrm{dB})$, and $(0.6\ \mathrm{s},6\ \mathrm{dB})$.

**Reference Solution**:

1. **Five-point hand calculation of backward energy integration**: Take $h=[1,0,0.5,0,0.25]$ (tap $0$ direct, rest reflections). Squared taps $[1,0,1/4,0,1/16]$ sum backward from right to left into $[21/16,\,5/16,\,5/16,\,1/16,\,1/16]$, normalizing by $21/16$ to $[1,\,5/21,\,5/21,\,1/21,\,1/21]$. Direct energy $E_d=1$ and reflection energy $E_r=5/16$ give $\mathrm{DRR}=10\log_{10}(16/5)\approx 5.051500\ \mathrm{dB}$. Prepending two leading propagation-delay zeros shifts the curve rightward by $2$ samples without changing decay relative to direct arrival.
2. **Decoupling DRR from $T_{60}$ on exponential tails**: For discrete $h[n]$ of length $N_h$, discrete Schroeder remaining energy $E[n]$ and dB decay $D[n]$ normalized at $n_0$ ($E[n_0]>0$) read:

    $$\begin{aligned}
    E[n]&=\sum_{q=n}^{N_h-1}|h[q]|^2,\\
    D[n]&=10\log_{10}\frac{E[n]}{E[n_0]}.
    \end{aligned}\tag{2-17}$$

    Squaring amplitude envelope $\exp[-3\ln(10)t/T_{60}]$ yields $\bigl(e^{-3\ln(10)t/T_{60}}\bigr)^2 = e^{-6\ln(10)t/T_{60}} = \bigl(e^{\ln 10}\bigr)^{-6t/T_{60}} = 10^{-6t/T_{60}}$ (dropping to $10^{-6}$, or $-60\ \mathrm{dB}$, at $t=T_{60}$), so $T_{60}$ independently sets tail slope while overall tail gain sets $E_r/E_d$ ($E_r=E_d$ at $0\ \mathrm{dB}$ vs. $E_r=10^{-0.6}E_d\approx0.251189E_d$ at $6\ \mathrm{dB}$). At $f_s=16\ \mathrm{kHz}$, tail length $1.2\ \mathrm{s}$, and seed `2026092802`, compare $-60\ \mathrm{dB}$ crossings under full-RIR vs. tail-only normalization:

| Nominal $T_{60}$ (s) / DRR (dB) | Full-RIR First $-60\ \mathrm{dB}$ Post-Direct (ms) | Tail-Only Normalized First $-60\ \mathrm{dB}$ Post-Tail-Start (ms) |
|---|---:|---:|
| $0.2$ / $0$ | $209.7500$ | $199.6875$ |
| $0.6$ / $0$ | $587.6250$ | $600.6250$ |
| $0.6$ / $6$ | $550.1875$ | $600.6250$ |

Comparing rows 2 and 3 makes the mechanism clear: both share the identical $0.6\ \mathrm{s}$ exponential tail profile, with row 3 scaling total tail energy down by $6\ \mathrm{dB}$. Normalized to tail-start energy alone (right column), both cross $-60\ \mathrm{dB}$ at $600.6250\ \mathrm{ms}$.

Normalized to full RIR energy $E[n_0]$ including the strong direct tap (middle column), stepping past the direct tap drops row 3 down a steep initial step so remaining tail energy hits $-60\ \mathrm{dB}$ of total energy earlier at $550.1875\ \mathrm{ms}$—which is why ISO 3382 fits decay slope $\beta$ ($T_{60}=-60/\beta$) starting from $-5\ \mathrm{dB}$ below the direct step.

Listen at a fixed playback volume to hear how decay rate differs from reverberation level across four companion WAVs (details in [Room Decay Audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#decay-drr-audio)):

- [Delay-aligned dry reference](../codes/chapters/ch07/audio/room_decay_dry.wav)
- [Short decay / 0 dB DRR](../codes/chapters/ch07/audio/room_decay_short_drr0.wav)
- [Long decay / 0 dB DRR](../codes/chapters/ch07/audio/room_decay_long_drr0.wav)
- [Long decay / 6 dB DRR](../codes/chapters/ch07/audio/room_decay_long_drr6.wav)

<a id="e02-12"></a>

#### E02-12: How Does a 4-Point STFT Window, Transform, and Reconstruct?

For frame $x=[1,2,3,4]$, periodic Hann window $g=[0,1/2,1,1/2]$, and unnormalized $N=4$ FFT, compute the windowed frame and one-sided spectrum, then check hop-$2$ overlap synthesis.

**Reference Solution**: Elementwise windowing gives $z=[0,1,3,2]$. Evaluating the 4-point DFT ($e^{-\mathrm{j}\pi kq/2}$) gives DC $Z[0]=0+1+3+2=6$, positive bin $Z[1]=0+1(-\mathrm{j})+3(-1)+2(\mathrm{j})=-3+\mathrm{j}$, and Nyquist $Z[2]=0-1+3-2=0$, i.e., `rfft(z)=[6, -3+1j, 0]`. Single-frame `irfft` returns windowed $z=[0,1,3,2]$ where $g[0]=0$ has erased $x[0]=1$.

Extending input to $6$ samples $[1,2,3,4,5,6]$ across frames starting at $0$ and $2$: frame $2$ windows $[3,4,5,6]$ into $[0,2,5,3]$; multiplying synthesis windows and overlap-adding via Eq. (2-9) gives numerators $[0,1/2,3,2,5,3/2]$ and denominators $D_g[n]=[0,1/4,1,1/2,1,1/4]$.

At interior shared sample $n=3$ where both windows equal $1/2$, numerator $(1/2)^2x[3]+(1/2)^2x[3]=x[3]/2$ divided by $1/4+1/4=1/2$ recovers $x[3]=4$ exactly; at unpadded left endpoint $n=0$, $D_g[0]=0$ leaves $x[0]$ unrecoverable, reproducing the exact `center=False` boundary breakdown seen in E02-03.

**Follow-up: What does `irfft` output if imaginary parts are injected onto one-sided endpoints?** Using a rectangular window: at even `n=4`, `irfft([4+9j, 0, 0], n=4)` returns `[1, 1, 1, 1]` and `irfft([0, 0, 4+9j], n=4)` returns `[1, -1, 1, -1]`, discarding $+9\mathrm{j}$ on self-conjugate DC and Nyquist.

At odd `n=5`, however, top bin $k=2$ in `irfft([0, 0, 1j], n=5)` is not Nyquist—paired with $-\mathrm{j}$ at $k=3$, it synthesizes real sinusoid $x[n]=-\frac25\sin(4\pi n/5) \approx [0,-0.2351,0.3804,-0.3804,0.2351]$, so blindly zeroing the last bin's imaginary part on odd $N$ deletes valid high-frequency audio.

<a id="e02-13"></a>

#### E02-13: How Does a Single Reflection Alter Six Output Samples?

Convolve source $u=[1,2,0,-1]$ with discrete RIR $h=[1,0,0.5]$ (zero outside support) retaining the full tail without truncation.

**Reference Solution**: By Eq. (2-2), $x[n]=u[n]+0.5\,u[n-2]$ spans $4+3-1=6$ samples:

| Sample $n$ | Direct $u[n]$ | Reflection $0.5\,u[n-2]$ | Output $x[n]$ |
|---:|---:|---:|---:|
| 0 | $1$ | $0$ | $1$ |
| 1 | $2$ | $0$ | $2$ |
| 2 | $0$ | $0.5$ | $0.5$ |
| 3 | $-1$ | $1$ | $0$ |
| 4 | $0$ | $0$ | $0$ |
| 5 | $0$ | $-0.5$ | $-0.5$ |

Inspect sample $n=3$: direct $-1$ meets delayed reflection $+1$ (from peak $2$ two samples earlier) in exact **destructive interference**, zeroing $x[3]=0$.

Total energies reflect this directly: direct energy is $1+4+0+1=6$ and standalone reflection energy is $0.25\times6=1.5$, yet combined output energy is $1+4+0.25+0+0+0.25=5.5<6$ due to negative coherent cross-term $2\sum_n u[n](0.5u[n-2])=-2$ ($6+1.5-2=5.5$). Energies add directly only for orthogonal or uncorrelated signals—coherent early reflections can cancel direct speech just as readily as reinforce it.

<a id="e02-14"></a>

#### E02-14: After Zero-Padding the FFT, Does Per-Frame Multiplication (MTF) Equal Full Linear Convolution?

Take source $u=[1,2,3,4]$ and filter $h=[1,0,1/2]$ (full linear convolution length $4+3-1=6$, zero-extending $u$ to $[1,2,3,4,0,0]$ for aligned 6-sample comparison).

Using 4-point periodic Hann analysis and synthesis windows $g=[0,1/2,1,1/2]$ at hop $2$ with `center=True` frame starts $-2,0,2,4$, compare exact time-domain linear convolution, 4-point per-frame FFT circular multiplication, and 8-point zero-padded per-frame linear multiplication (keeping the leading 4 samples per frame prior to WOLA Eq. (2-9)).

**Reference Solution**:

1. **Exact 6-sample linear convolution**: $x[n]=u[n]+\frac12 u[n-2] = [1,2,3.5,5,1.5,2]$ (e.g., $4+2/2=5$ at $n=3$, plus post-offset tail $1.5, 2$).
2. **Unfiltered round-trip check**: Across $[0, 5]$, $D_g[n]=[1,1/2,1,1/2,1,1/2] > 0$ recovers $[1,2,3,4,0,0]$ identically:

    | Frame Start $b$ | Sliced 4-Point Source | Windowed $z_b$ |
    |---:|---|---|
    | $-2$ | $[0,0,1,2]$ | $[0,0,1,1]$ |
    | $0$ | $[1,2,3,4]$ | $[0,1,3,2]$ |
    | $2$ | $[3,4,0,0]$ | $[0,2,0,0]$ |
    | $4$ | $[0,0,0,0]$ | $[0,0,0,0]$ |

3. **4-point circular vs. 8-point padded per-frame products**: 4-point multiplication computes $v_4[q]=z[q]+\frac12 z[(q-2)\bmod 4]$ (wrapping frame tails onto frame heads); 8-point zero-padding computes exact 6-point frame convolution, yet standard WOLA slices only leading 4 samples $v_8[q]=z[q]+\frac12 z[q-2]$ (discarding overflow at $q=4,5$):

    | Frame Start $b$ | 4-Point Circular $v_4$ | Leading 4 of 8-Point Linear $v_8$ |
    |---:|---|---|
    | $-2$ | $[0.5,0.5,1,1]$ | $[0,0,1,1]$ |
    | $0$ | $[1.5,2,3,2.5]$ | $[0,1,3,2.5]$ |
    | $2$ | $[0,2,0,1]$ | $[0,2,0,1]$ |
    | $4$ | $[0,0,0,0]$ | $[0,0,0,0]$ |

4. **WOLA synthesis comparison**: At $n=1$, 4-point WOLA gives $(1\cdot\frac12+2\cdot\frac12)/(1/2)=3$ (wrap-around error) while 8-point WOLA recovers $(\frac12+\frac12)/(1/2)=2$. At $n=3$, however, *both* give $(2.5\cdot\frac12+2\cdot\frac12)/(1/2)=4.5$—missing $0.5$ from true $5$.

    | Computation Path | 6-Sample Output |
    |---|---|
    | Exact time-domain linear convolution | $[1,2,3.5,5,1.5,2]$ |
    | 4-point per-frame FFT product + WOLA | $[1,3,3,4.5,0,1]$ |
    | 8-point padded per-frame product (4-pt slice) + WOLA | $[1,2,3,4.5,0,1]$ |

Why does within-frame zero-padding still miss exact linear convolution? Compare convolving first then windowing ($w_b[q]$) against windowing first then convolving ($v_b[q]$) over $q\in\{0,1,2,3\}$:

$$\begin{aligned}
w_b[q]&=g[q]\sum_{p=0}^{Q-1}h[p]\,u[b+q-p],\\
v_b[q]&=\sum_{p=0}^{Q-1}h[p]\,u[b+q-p]\,g[q-p],\\
w_b[q]-v_b[q]&=\sum_{p=0}^{Q-1}h[p]\,u[b+q-p]\\
&\quad \times\bigl(g[q]-g[q-p]\bigr).
\end{aligned}\tag{2-18}$$

The cause is non-commutativity $g[q]-g[q-p]\ne0$ (with $g=0$ outside $[0,3]$): a $p$-sample-delayed tap weights earlier input $u[b+q-p]$ by current window $g[q]$ in true convolution, whereas pre-windowing multiplied it by shifted $g[q-p]$. At $b=0,q=2$, $w_0[2]=g[2](u[2]+\frac12 u[0])=3.5$, whereas $v_0[2]=g[2]u[2]+\frac12 g[0]u[0]=3$ because $g[0]=0$ already zeroed $u[0]=1$ before the FFT ran.

See Fig. 45 in [§2.5.1](#sec-2-5-1) for the side-by-side plot of all three 6-sample outputs. Exact block frequency-domain FIR filtering requires overlap-add keeping full $N_w+Q-1$ tails or overlap-save / PBFDAF in Chapter 6 [§6.2.1](06_aec.md#sec-6-2-1).

**Companion Audio Comparison**: Three $16\ \mathrm{kHz}$ synthetic WAVs render this on a $2\ \mathrm{s}$ four-chord source filtered by a unit direct tap plus a $320$-sample ($20\ \mathrm{ms}$), $0.5$-gain reflection ($512$-point periodic Hann / $128$-hop `center=True` STFT):

- [Unfiltered STFT round-trip](../codes/chapters/ch02/stft_audio/stft_roundtrip.wav) (unfiltered tail-padded dry source check, double-precision error $<10^{-16}$ vs. dry source)
- [Exact time-domain convolution](../codes/chapters/ch02/stft_audio/full_convolution.wav) (true filtered benchmark $x_{\mathrm{full}}[n]$)
- [Per-frame multiplicative approximation](../codes/chapters/ch02/stft_audio/framewise_mtf.wav) (single-frame MTF output $\hat x[n]$)
- [STFT convolution metadata](../codes/chapters/ch02/stft_audio/MANIFEST.json) (records parameters and error metrics for all three WAVs)

Referenced to $x_{\mathrm{full}}[n]$ across all $N=32320$ samples, define MSE and dimensionless relative error energy $\varepsilon_E$:

$$\begin{aligned}
e[n]&=\hat x[n]-x_{\mathrm{full}}[n],\qquad
\mathrm{MSE}=\frac1N\sum_{n=0}^{N-1}e^2[n],\\
\varepsilon_E&=\frac{\sum_{n=0}^{N-1}e^2[n]}
{\sum_{n=0}^{N-1}x_{\mathrm{full}}^2[n]}.
\end{aligned}\tag{2-19}$$

Because the $320$-sample reflection delay already spans $62.5\%$ of the $512$-sample analysis window, per-frame MTF multiplication incurs $\mathrm{MSE}\approx6.30\times10^{-4}$ and relative error energy $\varepsilon_E\approx17.9\%$ against exact convolution (while the unfiltered round-trip's $\mathrm{MSE}\approx7.07\times10^{-4}$ vs. full convolution simply reflects the absent reflection), quantifying why exceeding the short-window regime forces the transition from MTF to CTF (details in the [STFT convolution core module](../codes/chapters/ch02/core/stft_convolution.py) and [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a id="e02-15"></a>

#### E02-15: Noise Is Spatially White—Why Is No Signal Eigenvalue Visible?

In two-mic model $\vec x=\vec a s+\vec v$ with $\vec a=[1,1]^\top$, let independent Rademacher variables $s,\xi_1,\xi_2 \in \{-1, +1\}$ each take $\pm 1$ with probability $1/2$ (zero mean, unit variance), and construct noise:

$$\begin{aligned}
v_1&=-\frac{s}{2}+\frac{\xi_1}{2}+\frac{\xi_2}{\sqrt{2}},\\
v_2&=-\frac{s}{2}+\frac{\xi_1}{2}-\frac{\xi_2}{\sqrt{2}}.
\end{aligned}$$

Evaluate $\mathbf R_{vv}$, source–noise cross-covariance $\mathbf C_{sv}$, and mixture $\mathbf R_{xx}$, contrasting against the cross-term-omitted formula.

**Reference Solution**:

1. **Exact enumeration over all 8 equiprobable population states** ($1/8$ probability each—exact population expectation with zero finite-sample variance). Defining $a=(-s+\xi_1)/2$ and $b=(s+\xi_1)/2$ writes $\vec v=[a+\xi_2/\sqrt{2},\,a-\xi_2/\sqrt{2}]^\top$ and $\vec x=[b+\xi_2/\sqrt{2},\,b-\xi_2/\sqrt{2}]^\top$:

    | $s$ | $\xi_1$ | $\xi_2$ | $a=(-s+\xi_1)/2$ | $b=(s+\xi_1)/2$ |
    |---:|---:|---:|---:|---:|
    | $-1$ | $-1$ | $-1$ | $0$ | $-1$ |
    | $-1$ | $-1$ | $1$ | $0$ | $-1$ |
    | $-1$ | $1$ | $-1$ | $1$ | $0$ |
    | $-1$ | $1$ | $1$ | $1$ | $0$ |
    | $1$ | $-1$ | $-1$ | $-1$ | $0$ |
    | $1$ | $-1$ | $1$ | $-1$ | $0$ |
    | $1$ | $1$ | $-1$ | $0$ | $1$ |
    | $1$ | $1$ | $1$ | $0$ | $1$ |

2. **Confirming exact spatial whiteness of $\vec v$**: Zero pairwise correlations give $\mathbb{E}[v_1^2]=\mathbb{E}[v_2^2]=(-1/2)^2+(1/2)^2+(1/\sqrt{2})^2=1$ and $\mathbb{E}[v_1v_2]=1/4+1/4-1/2=0$, so $\mathbf R_{vv}=\mathbb{E}[\vec v\vec v^H]=\mathbf I_2$ is strictly spatially white.
3. **Nonzero source–noise cross-covariance**: Shared $-s/2$ gives $\mathbb{E}[sv_1]=\mathbb{E}[sv_2]=-1/2$, i.e., $\mathbf C_{sv}=[-1/2,-1/2]$. Expanding full second moment for $\vec x=\mathbf A\vec s+\vec v$:

    $$\begin{aligned}
    \mathbf C_{sv}&=\mathbb{E}[\vec s\vec v^H],\\
    \mathbf R_{xx}&=\mathbf A\mathbf R_{ss}\mathbf A^H+\mathbf R_{vv}
    +\mathbf A\mathbf C_{sv}+\mathbf C_{sv}^H\mathbf A^H.
    \end{aligned}\tag{2-20}$$

    With $\vec a\vec a^H = \mathbf J=\begin{bmatrix}1&1\\1&1\end{bmatrix}$, cross-terms $\vec a\mathbf C_{sv}$ and $\mathbf C_{sv}^H\vec a^H$ each equal $-\frac12\mathbf J$, summing to $-\mathbf J$ and canceling $\mathbf J$ completely in Eq. (2-20):

    $$\mathbf R_{xx}=\mathbf J+\mathbf I_2-\mathbf J=\mathbf I_2.$$

Checking $x_1=s/2+\xi_1/2+\xi_2/\sqrt{2}$ and $x_2=s/2+\xi_1/2-\xi_2/\sqrt{2}$ directly confirms unit variances and zero correlation: $\mathbf R_{xx}=\mathbf I_2$ has eigenvalues $\{1, 1\}$ with zero excess signal eigenvalue.

Blindly dropping cross-terms into $\vec a\vec a^H+\mathbf R_{vv}=\begin{bmatrix}2&1\\1&2\end{bmatrix}$ falsely predicts $\{3, 1\}$—proving that subspace source enumeration requires both spatial whiteness and source–noise orthogonality independently.

<a id="e02-16"></a>

#### E02-16: Why Can't Amplitude Correction and Power Correction Share the Same Factor on a Hann Window?

Using an 8-point periodic Hann window and unnormalized forward DFT, compare a unit-amplitude bin-centered cosine at $k_0=2$ against the equiprobable ensemble of all $256$ binary sequences in $\{-1,+1\}^8$. Compute coherent gain, incoherent power factor, and Equivalent Noise Bandwidth (ENBW), verifying tone amplitude vs. noise power normalizations.

**Reference Solution**: For length-$N$ real window $g[q]$ ($\sum_q g[q]\ne0$), define coherent gain $G_g$, power factor $U_g$, and ENBW in DFT bins ([Harris 1978, §II–IV](https://doi.org/10.1109/PROC.1978.10837)):

$$\begin{aligned}
G_g&=\frac1N\sum_{q=0}^{N-1}g[q],\qquad
U_g=\frac1N\sum_{q=0}^{N-1}g^2[q],\\
\mathrm{ENBW}_{\mathrm{bins}}
&=\frac{N\sum_q g^2[q]}{\bigl(\sum_q g[q]\bigr)^2}
=\frac{U_g}{G_g^2}.
\end{aligned}\tag{2-21}$$

1. **Exact constants for 8-point periodic Hann**: With $a=(2-\sqrt{2})/4, b=(2+\sqrt{2})/4$ ($a+b=1, a^2+b^2=3/4$), $g=[0,a,1/2,b,1,b,1/2,a]$ gives $\sum_q g[q]=4$ and $\sum_q g^2[q]=1+2(\frac14)+2(\frac34)=3$: $G_g=1/2$, $U_g=3/8=0.375$, and $\mathrm{ENBW}_{\mathrm{bins}}=(3/8)/(1/4)=1.5$ ($1.5\,f_s/N\ \mathrm{Hz}$), showing $G_g^2=1/4\ne U_g=3/8$.
2. **Coherent tone peak scales with $G_g$**: $x[q]=\cos(2\pi\cdot 2q/8)=[1,0,-1,0,1,0,-1,0]$ (MS $0.5$) windows to $z=[0,0,-1/2,0,1,0,-1/2,0]$ with $Z[2]=2$; dividing $2|Z[2]|$ by $NG_g=4$ recovers exact unit tone amplitude $1$.
3. **Stationary white-noise power scales with $U_g$**: Across all $256$ sequences $\vec\xi\in\{-1,1\}^8$ ($\mathbb{E}[\vec\xi\vec\xi^\top]=\mathbf I_8$, unit MS), $g^2[q]\xi_q^2=g^2[q]$ gives exact windowed MS $U_g=3/8$ on every realization:

    | Input Signal | Raw MS | Windowed MS | Corrected by $U_g=3/8$ | Mis-Corrected by $G_g^2=1/4$ |
    |---|---:|---:|---:|---:|
    | 8-pt $k_0=2$ unit cosine | $0.5$ | $0.1875$ | $0.5$ | $0.75$ |
    | $256$-sequence $\pm1$ ensemble | $1$ | $0.375$ | $1$ | $1.5$ |

For tone amplitude, check how much the window spreads the opposite-frequency component. Let $G[k]$ be the DFT of the window. Expand the real cosine $A\cos(2\pi k_0 q/N+\phi)$ at interior bin $k_0$ into two complex exponentials to obtain

$$Z[k_0]=\frac{A}{2}\big(e^{\mathrm{j}\phi}G[0]+e^{-\mathrm{j}\phi}G[(2k_0)\bmod N]\big)$$

The correction $2|Z[k_0]|/|G[0]|$ is exact for every initial phase when $G[0]\ne0$ and the second term vanishes. It is approximate when the second term is small. The periodic Hann window in this exercise has $G[4]=0$. Using the same correction on a unit cosine at $k_0=1$ with initial phase $\phi=0$ under an eight-point symmetric Hann window gives about $1.044$. DC and even-length Nyquist bins need no factor of two.

Dividing noise power by coherent $G_g^2$ overestimates white-noise PSD by $\mathrm{ENBW}_{\mathrm{bins}}=1.5\times$ ($+1.76\ \mathrm{dB}$). For broadband noise PSD, divide by $f_s\sum_q g^2[q]$ ([SciPy `periodogram`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html)). On non-stationary short ramps like $[1,2,3,4]$ in E02-12, dividing by $U_g$ yields window-square-weighted MS $28/3\approx9.333$ vs. raw $7.5$.

<a id="e02-17"></a>

#### E02-17: Given a Known Excitation Signal, How Do We Invert an Unknown Acoustic Path?

Reversing E02-13 and E02-14—where $h$ was known and $x$ computed—simulate acoustic room measurement (known-excitation system identification; contrast Chapter 7 MINT, which assumes known multichannel paths to invert an unknown source):

1. Given two-tap test excitation $u=[1,1/2]$ and ground-truth three-tap path $h=[1,0,1/2]$ (yielding full linear convolution output $x=[1,1/2,1/2,1/4]$), compute the unregularized bin-wise 4-point DFT division, then derive both the 4-point circular-space Tikhonov regularized solution at $\varepsilon=1/4$ and the time-domain regularized solution under a known 3-tap finite-support prior, explaining why the two differ;
2. Replace the excitation with Nyquist-null sequence $u=[1,1]$ (output $[1,1,1/2,1/2]$), and contrast identifiability under bin-wise 4-point division vs. 3-tap time-domain convolution-matrix inversion;
3. Using the companion $16\ \mathrm{kHz}$ Exponential Sine Sweep (ESS) audio suite, analyze the error mechanisms of preserving the full reverb tail, additive measurement noise, and 16-bit PCM quantization.

**Reference Solution**:

1. **Four-point noiseless rational example and bin-wise division**: Zero-padding $u=[1,1/2]$ and $h=[1,0,1/2]$ to $4$ points gives unnormalized DFTs:

    | 4-Point Bin $k$ | Excitation $U[k]$ | Output $X[k]$ | True Path $H[k]$ |
    |---:|---|---|---|
    | 0 | $3/2$ | $9/4$ | $3/2$ |
    | 1 | $1-\mathrm{j}/2$ | $1/2-\mathrm{j}/4$ | $1/2$ |
    | 2 | $1/2$ | $3/4$ | $3/2$ |
    | 3 | $1+\mathrm{j}/2$ | $1/2+\mathrm{j}/4$ | $1/2$ |

    Because $X[k]=U[k]H[k]$ with all $U[k]\ne 0$, IDFT of $X[k]/U[k]$ recovers $[1,0,1/2,0]$ exactly.

2. **Additive measurement noise & Tikhonov regularized deconvolution**: Under $X[k]=U[k]H[k]+V[k]$, direct division $X[k]/U[k] = H[k]+V[k]/U[k]$ diverges severely wherever $|U[k]|\ll1$. Penalizing $|z|^2$ per bin via Tikhonov regularization gives:

    $$\begin{aligned}
    \widehat H[k]&=\mathop{\arg\min}_{z\in\mathbb{C}}
    \Bigl(|U[k]z-X[k]|^2+\varepsilon|z|^2\Bigr),\\
    \widehat H[k]&=\frac{U^*[k]X[k]}{|U[k]|^2+\varepsilon}.
    \end{aligned}\tag{2-22}$$

    Equation (2-22) needs no complex calculus—high-school completing the square suffices. Writing $U=U[k]$, $X=X[k]$, and $D=|U|^2+\varepsilon>0$, expand and group terms:

    $$\begin{aligned}
    |Uz-X|^2+\varepsilon|z|^2
    &= D|z|^2 - U^*Xz - UX^*z^* + |X|^2 \\
    &= D\left|z-\frac{U^*X}{D}\right|^2
    + |X|^2 - \frac{|U^*X|^2}{D}.
    \end{aligned}$$

    Only the first non-negative term depends on $z$, vanishing uniquely at $z=U^*X/D$, which gives Eq. (2-22) ($\varepsilon\ge0$ shares the dimension of $|U[k]|^2$; the sweep experiment below parameterizes dimensionless $\varepsilon=\rho\max_k|U[k]|^2$). Substituting $X[k]=U[k]H[k]+V[k]$ into Eq. (2-22) separates shrinkage bias from noise gain:

    $$\begin{aligned}
    \widehat H[k]&=\gamma_k H[k]
    +\frac{U^*[k]V[k]}{|U[k]|^2+\varepsilon},\\
    \gamma_k&=\frac{|U[k]|^2}{|U[k]|^2+\varepsilon}.
    \end{aligned}\tag{2-23}$$

    Plugging the noiseless table above with $\varepsilon=1/4$ gives $|U[k]|^2 = [9/4,5/4,1/4,5/4]$, $\gamma_k = [9/10,5/6,1/2,5/6]$, and $\widehat H=[27/20,5/12,3/4,5/12]$, whose 4-point IDFT is $\widehat h=[11/15,\,3/20,\,19/60,\,3/20]$. Notice tap $4$ becomes nonzero ($3/20$) because unconstrained bin-wise inversion optimizes across all $4$ circular taps freely.

3. **Finite-support prior & spectral-null identifiability**: Under a known 3-tap causal support, the time-domain linear model reads $\vec x=\mathbf T_u\vec h$:

    $$\mathbf T_u=\begin{bmatrix}
    1&0&0\\
    1/2&1&0\\
    0&1/2&1\\
    0&0&1/2
    \end{bmatrix}.$$

    Solving the 3D regularized normal equations $(\mathbf T_u^\top\mathbf T_u+\frac14\mathbf I_3)\vec h=\mathbf T_u^\top\vec x$ yields exact rational $\vec h=[67/84,\,3/28,\,8/21]^\top$, distinct from truncating $\widehat h$.

    For Nyquist-null excitation $u=[1,1]$, 4-point DFT division hits $0/0$ at $k=2$ ($[1,-1,1,-1]$ lies in the circular nullspace), yet under 3-tap support the leading $3\times 3$ block of $\mathbf T_u$ is unit-diagonal lower triangular ($\det = 1$), uniquely recovering $h_0=1,h_1=0,h_2=1/2$ from $[1,1,1/2,1/2]$ (reference implementation in the [deconvolution core module](../codes/chapters/ch02/core/deconvolution.py)).

4. **Long-sequence digital sine-sweep audio verification (full tail, noise, and quantization)**: Following §2.4.4's Exponential Sine Sweep (ESS; [Farina 2000 §2](https://www.angelofarina.it/Public/papers/134-AES00.PDF); synchronized phase refinement in Novak et al., 2015), integrating instantaneous frequency $f(t)=f_1\exp[t\ln(f_2/f_1)/T_s]$ gives phase and discrete sweep sequence:

    $$\begin{aligned}
    L_s&=\frac{T_s}{\ln(f_2/f_1)},\qquad
    \varphi(t)=2\pi f_1 L_s\left(e^{t/L_s}-1\right),\\
    u[n]&=A_s\,a[n]\sin\varphi(n/f_s).
    \end{aligned}\tag{2-24}$$

    Distinct from §2.4.4's time-reversed harmonic-separation inverse filter, the companion audio experiment below applies Eq. (2-22)'s bin-wise circular Tikhonov regularized inverse directly to a purely linear two-tap FIR to isolate tail truncation, additive noise, and 16-bit PCM quantization.

    At $f_s=16\ \mathrm{kHz}$, a $2\ \mathrm{s}$ ($32000$-sample) sweep from $f_1=100\ \mathrm{Hz}$ to $f_2=6000\ \mathrm{Hz}$ ($A_s=0.2$, $10\ \mathrm{ms}$ fades) drives two-tap FIR path $h[0]=0.8, h[160]=0.25$ (full response retains the $160$-sample reflection tail for $32160$ samples), archived as four companion WAVs and metadata:

    - [Sweep excitation](../codes/chapters/ch02/sweep_audio/sweep_source.wav)
    - [Complete response](../codes/chapters/ch02/sweep_audio/sweep_complete.wav)
    - [Noisy response](../codes/chapters/ch02/sweep_audio/sweep_noisy.wav)
    - [Tail-cut response](../codes/chapters/ch02/sweep_audio/sweep_cut.wav)
    - [Sweep audio manifest](../codes/chapters/ch02/sweep_audio/MANIFEST.json)

    Define full-$N_{\mathrm{FFT}}=65536$ relative IR error energy $\varepsilon_h$:

    $$\begin{aligned}
    \varepsilon_h&=\frac{1}{\sum_{n=0}^{N_{\mathrm{FFT}}-1}|h[n]|^2}\\
    &\quad \times\sum_{n=0}^{N_{\mathrm{FFT}}-1}|\widehat h[n]-h[n]|^2.
    \end{aligned}\tag{2-25}$$

    Four representative comparisons appear below (all 12 floating-point and 16-bit PCM diagnostic settings appear in [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)):

    | Experimental Condition | Relative $\rho$ | Floating-Point Full-IR $\varepsilon_h$ | 16-Bit PCM Readback $\varepsilon_h$ | Core Physical Takeaway |
    |---|---:|---:|---:|---|
    | Complete tail, noiseless | $0$ | $1.37\times10^{-23}$ | $0.423$ | Weak stopband ($6\text{--}8\ \mathrm{kHz}$) denominator amplifies 16-bit quantization noise |
    | Complete tail, noiseless | $10^{-8}$ | $0.131$ | $0.133$ | Small regularization suppresses stopband division amplification |
    | Complete tail, noisy ($\sigma=0.003$) | $0$ / $10^{-4}$ | $1.07\times10^5$ / $0.249$ | $6.60\times10^4$ / $0.249$ | Unregularized estimate buried in noise; $\rho=10^{-4}$ stabilizes with band-limited shrinkage |
    | $160$-sample tail truncated | $0$ / $10^{-6}$ | $290$ / $0.264$ | $301$ / $0.264$ | Premature stop breaks linear-convolution tail, amplifying unregularized error hundreds of times ($\sim 300\times$) |

    Consequently, practical RIR measurements should record trailing silence longer than $T_{60}$, apply in-band regularization matched to the measurement noise floor, and restrict evaluation to the loudspeaker's truly excited passband.

<a id="e02-18"></a>

#### E02-18: Every Frame Inverts Cleanly—Why Is It Still an Inconsistent STFT?

E02-12 checked single-frame real DC and Nyquist constraints. Now keep every frame's real-spectrum endpoints completely valid and test **whether adjacent overlapping frames impose contradictory demands on shared time-domain samples**. With 4-point rectangular window $g=[1,1,1,1]$, hop $H=2$, and `center=True` over a 4-sample domain (three frames at starts $-2,0,2$ with flat $D_g[n]\equiv 2$, strictly satisfying NOLA), prescribe three valid one-sided spectra $Y_\ell[k]$ ($k=0,1,2$):

| Frame Start | Prescribed $[Y_\ell[0],Y_\ell[1],Y_\ell[2]]$ | Single-Frame `irfft` Sequence |
|---:|---|---|
| $-2$ | $[0,0,0]$ | $[0,0,0,0]$ |
| $0$ | $[0,2,0]$ | $[1,0,-1,0]$ |
| $2$ | $[0,0,0]$ | $[0,0,0,0]$ |

Identify which samples suffer inter-frame conflicts, compute the WOLA-synthesized waveform $\widehat x$ via Eq. (2-9) and re-analyzed consistent spectrum $P(Y)$, and verify Pythagoras's theorem across the original energy, consistent projection, and conflict residual.

**Reference Solution**:

1. **Pinpointing inter-frame contradiction**: Every frame has real DC and Nyquist, yet global sample $n=0$ is demanded to equal $0$ by frame $-2$ (at local $q=2$) *and* simultaneously demanded to equal $1$ by frame $0$ (at local $q=0$). Likewise $n=2$ is demanded to equal $-1$ and $0$. *No* 4-sample real waveform has this STFT.
2. **WOLA least-squares compromise**: Equation (2-9) averages $(0+1)/2=1/2$ at $n=0$ and $(-1+0)/2=-1/2$ at $n=2$, outputting $\widehat x=[1/2,0,-1/2,0]$ (minimizing $(x[0]-0)^2+(x[0]-1)^2$).
3. **Re-analyzing $\widehat x$ changes the STFT**: Taking the forward STFT of $\widehat x=[1/2,0,-1/2,0]$ gives:

    | Frame Start | Sliced 4-Point Frame | Re-Analyzed One-Sided $P(Y)$ |
    |---:|---|---|
    | $-2$ | $[0,0,1/2,0]$ | $[1/2,-1/2,1/2]$ |
    | $0$ | $[1/2,0,-1/2,0]$ | $[0,1,0]$ |
    | $2$ | $[-1/2,0,0,0]$ | $[-1/2,-1/2,-1/2]$ |

Center bin $k=1$ shrank from $2$ to $1$ while $\pm 1/2$ leaked into the flanking frames. Denoting forward STFT by $\mathcal{S}$ and perfect-reconstruction WOLA by $\mathcal{T}$ ($\mathcal{T}\mathcal{S}x=x$), $P(Y)=\mathcal{S}(\mathcal{T}Y)$ is an idempotent projector:

$$\begin{aligned}
P(Y)&=\mathcal{S}(\mathcal{T}Y),\\
P(P(Y))&=P(Y),\\
Y&=P(Y)\quad\text{defines STFT consistency}.
\end{aligned}\tag{2-26}$$

Under Parseval bin weights $c=[1,2,1]$ from E02-08, squared spectral distance

$$\begin{aligned}
D(Y,Z)&=\sum_\ell\sum_{k=0}^{2}
c_k|Y_\ell[k]-Z_\ell[k]|^2
\end{aligned}\tag{2-27}$$

splits input energy $D(Y,0)=2\times2^2=8$ orthogonally into consistent $D(P(Y),0)=1+2+1=4$ plus discarded inconsistent $D(Y,P(Y))=1+2+1=4$, satisfying Pythagoras's identity $8=4+4$.

This classic least-squares projection comes from [Griffin & Lim 1984, §II Eqs. (4)–(6)](https://doi.org/10.1109/TASSP.1984.1164317) ([PDF](https://dub.ucsd.edu/CATbox/Reader/GriffinLimMSTFT.pdf)) and matches [SciPy `istft`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.istft.html); it is verified in the [STFT consistency core module](../codes/chapters/ch02/core/stft_consistency.py) and leveraged in Chapter 8 to refine neural speech-separation outputs.

<a id="e02-19"></a>

#### E02-19: By How Much Do Coherence Zeros Differ Between Spherical and Cylindrical Diffuse Fields?

> **Cross-Chapter Note**: Parts 1–2 connect directly to §2.6.7, [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4), and [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1). Part 3 uses closed-form superdirective weights, so on a first pass complete parts 1–2 and revisit part 3 after reading [Chapter 5 §5.3](05_beamforming.md#sec-5-3).

For two omnidirectional mics spaced at $d=4\ \mathrm{cm}=0.04\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$, $\kappa=2\pi f/c$), derive 3D spherical vs. 2D horizontal cylindrical diffuse coherence functions and their first zero-crossing frequencies.

Next, place a 3D-designed endfire ($\theta_0=+90^\circ$, $\vec a(f)=[1,e^{\mathrm{j}\kappa d}]^\top$) superdirective pair inside a 2D cylindrical cabin field and evaluate predicted vs. actual noise power and DI in the low-frequency limit and at $500\ \mathrm{Hz}$, $3282.0\ \mathrm{Hz}$, and $4287.5\ \mathrm{Hz}$ (implemented in the [diffuse-field and fractional-delay core module](../codes/chapters/ch02/core/diffuse_and_fractional.py)).

**Reference Solution**:

1. **Closed-form spherical vs. circular integrals**: Full derivations appear in [Chapter 0 §0.5.4 Eq. (0-44)](00_math-foundations.md#sec-0-5-4) and [Appendix C §18.6.1 Eq. (18-17)](18_appendix-advanced-math.md#sec-18-6-1) (seminal 3D $\operatorname{sinc}$ derivation and measurement in [Cook et al., *JASA* 1955](https://doi.org/10.1121/1.1908122)): aligning the polar axis along the baseline ($u=\cos\vartheta\in[-1,1]$) vs. integrating around horizontal azimuth $\alpha\in[0,2\pi)$ gives:

    $$\begin{aligned}
    \Gamma_{\mathrm{3D}}(f,d)
    &=\frac{1}{2}\int_{-1}^{1}e^{\mathrm{j}\kappa d u}\,\mathrm{d}u\\
    &=\frac{1}{2}\left[
    \frac{e^{\mathrm{j}\kappa d u}}{\mathrm{j}\kappa d}
    \right]_{-1}^{1}\\
    &=\frac{\sin(\kappa d)}{\kappa d}
    =\operatorname{sinc}\!\left(\frac{2fd}{c}\right),\\
    \Gamma_{\mathrm{2D}}(f,d)
    &=\frac{1}{2\pi}\int_0^{2\pi}
    e^{\mathrm{j}\kappa d\cos\alpha}\,\mathrm{d}\alpha
    =J_0(\kappa d).
    \end{aligned}\tag{2-28}$$

    Picture the zeroth-order Bessel function $J_0(x)$ as the cross-section of circular ripples after dropping a pebble into a pond: starting at $1$ at $x=0$, it oscillates up and down with decaying amplitude like a damped cosine, crossing zero first at $2.4048$ rather than $\pi\approx 3.1416$ for $\operatorname{sinc}$. Low-frequency Taylor expansions $1-(\kappa d)^2/6$ (3D) vs. $1-(\kappa d)^2/4$ (2D) show faster horizontal decorrelation in 2D ($\mathbb{E}[\cos^2\alpha]=1/2 > \mathbb{E}[\cos^2\vartheta]=1/3$) when ceiling and carpet absorption removes steep elevation waves.

2. **First zero crossing shifts $23.45\%$ lower**: 3D hits zero at $\kappa d=\pi$, $f_{0,\mathrm{3D}}=c/(2d)=343/0.08 =$ **4287.5 Hz** (where 2D is already strongly negative at $J_0(\pi)\approx\mathbf{-0.3042}$).

    2D hits zero at the first root of $J_0$, $j_{0,1}\approx2.4048\ \mathrm{rad}$, giving $f_{0,\mathrm{2D}}=c\,j_{0,1}/(2\pi d) \approx$ **3282.0 Hz**—$23.45\%$ lower, where 3D is still $+0.2794$.

3. **Excess noise leakage & DI inflation inside a 2D cabin**: For distortionless $\vec w^H\vec a=1$, actual 2D output noise power and directivity factor read:

    $$\begin{aligned}
    P_{\mathrm{out,2D}}(\vec w)
    &=\vec w^H\mathbf{\Gamma}_{\mathrm{2D}}\vec w,\\
    Q_{\mathrm{2D}}(\vec w)
    &=\frac{|\vec w^H\vec a|^2}
    {\vec w^H\mathbf{\Gamma}_{\mathrm{2D}}\vec w}.
    \end{aligned}\tag{2-29}$$

    In the low-frequency limit $\kappa d\to 0^+$, any distortionless first-order endfire pattern has the form $B(\vartheta)=\alpha+(1-\alpha)\cos\vartheta$ ($B(0)=1$). Using $\mathbb{E}_{\mathrm{3D}}[\cos^2\vartheta]=1/3$ and $\mathbb{E}_{\mathrm{2D}}[\cos^2\alpha]=1/2$, its 3D and 2D diffuse output powers are $P_{\mathrm{3D}}(\alpha)=\alpha^2+\frac{1}{3}(1-\alpha)^2$ and $P_{\mathrm{2D}}(\alpha)=\alpha^2+\frac{1}{2}(1-\alpha)^2$.

    Setting each derivative to zero: $2\alpha-\frac{2}{3}(1-\alpha)=0$ yields the 3D-optimal hypercardioid at $\alpha=1/4$ (null $\arccos(-1/3)\approx 109.47^\circ$, $P_{\mathrm{out,3D}}=1/4$, $\mathrm{DI}_{\mathrm{3D}}=6.02\ \mathrm{dB}$). Placed in a 2D cylindrical cabin, it leaks $P_{\mathrm{2D}}(1/4)=\frac{1}{16}+\frac{9}{32}=\frac{11}{32}=\mathbf{0.34375}$ (**$+1.38\ \mathrm{dB}$** extra noise), dropping actual 2D DI to $10\log_{10}(32/11)\approx\mathbf{4.64\ \mathrm{dB}}$.

    Minimizing $P_{\mathrm{2D}}(\alpha)$ via $2\alpha-(1-\alpha)=0$ gives the 2D-optimal hypercardioid at $\alpha=1/3$ (null $120^\circ$, $P_{\mathrm{out,2D}}=1/3$, $4.77\ \mathrm{dB}$, with a milder WNG penalty). At finite frequencies, evaluating $\vec w_{\mathrm{SD,3D}}=\mathbf{\Gamma}_{\mathrm{3D}}^{-1}\vec a/(\vec a^H\mathbf{\Gamma}_{\mathrm{3D}}^{-1}\vec a)$ (derived in [Chapter 0 §0.4.2](00_math-foundations.md#sec-0-4-2) and [Chapter 5 §5.3](05_beamforming.md#sec-5-3)) across all three frequencies gives:

    | Frequency (Hz) | $\Gamma_{\mathrm{3D}}$ / $\Gamma_{\mathrm{2D}}$ | 3D Pred. DI (dB) | Actual 2D DI (dB) | 2D Excess Noise (dB) | 2D-Optimal DI (dB) |
    |---:|---|---:|---:|---:|---:|
    | $500.0$ | $+0.9778$ / $+0.9667$ | $5.98$ | $4.60$ | $+1.38$ | $4.74$ |
    | $3282.0$ | $+0.2794$ / $0.0000$ | $4.18$ | $2.91$ | $+1.27$ | $3.01$ |
    | $4287.5$ | $0.0000$ / $-0.3042$ | $3.01$ | $1.86$ | $+1.15$ | $1.86$ |

    At $4287.5\ \mathrm{Hz}$ ($\kappa d=\pi$, $\vec a=[1,-1]^\top$), the 3D model assumes zero noise correlation ($\vec w_{\mathrm{SD,3D}}=[1/2,-1/2]^\top$, predicting $3.01\ \mathrm{dB}$), whereas negative 2D coherence $J_0(\pi)\approx-0.3042$ adds constructively under subtraction to $(1-J_0(\pi))/2\approx0.6521$, reducing actual gain to $1.86\ \mathrm{dB}$. Fixed superdirective designs for car cabins and low-ceiling conference rooms should calibrate prior coherence against empty-cabin measurements rather than hardcoding 3D $\operatorname{sinc}$.

<a id="e02-20"></a>

#### E02-20: Why Does Half-Sample Linear Interpolation Ruin High-Frequency Beams and Nulls?

At $f_s=16\ \mathrm{kHz}$, suppose time-domain alignment requires integer delay $M_0$ on channel 1 and half-sample delay $M_0+0.5$ on channel 2. Applying two-point linear interpolation $y[n]=\frac12 x[n]+\frac12 x[n-1]$ to channel 2:

1. Hand-calculate magnitude response at DC, $4\ \mathrm{kHz}$ ($f_s/4$), and $8\ \mathrm{kHz}$ (Nyquist) on 4-point sequences;
2. Evaluate equal-weight DSB target loss and two-mic blocking-subtraction null residual;
3. Switch to a causal DC-normalized $8$-tap Hamming-windowed sinc FIR ($D=3.5$ samples, delaying channel 1 by $3$ integer samples to match group delay) and compare at $1,4,6,8\ \mathrm{kHz}$, noting the Type-II Nyquist boundary.

**Reference Solution**:

1. **Two-point linear interpolator response & 4-point check**: With $\Omega_{\mathrm{d}}=2\pi f/f_s\in[0,\pi]$, fractional $\eta\in[0,1]$ linear interpolation and causal DC-normalized $K_{\mathrm{tap}}=2M_h$-tap windowed sinc ($D=(M_h-1)+\eta$) read:

    $$\begin{aligned}
    H_{\mathrm{lin}}(\Omega_{\mathrm{d}};\eta)
    &=(1-\eta)+\eta e^{-\mathrm{j}\Omega_{\mathrm{d}}},\\
    H_{\mathrm{lin}}(\Omega_{\mathrm{d}};0.5)
    &=e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}
    \cos\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right),\\
    h_{\mathrm{wsinc}}[n]
    &=w[n]\,\operatorname{sinc}(n-D)\\
    &\quad \Big/\sum_{q=0}^{K_{\mathrm{tap}}-1}w[q]\,\operatorname{sinc}(q-D).
    \end{aligned}\tag{2-30}$$

    Setting $\eta=0.5$ in the first line and factoring out half-angle phasor $e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}$ gives the second line: $\frac{1}{2}(1+e^{-\mathrm{j}\Omega_{\mathrm{d}}}) = e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}\frac{e^{\mathrm{j}\Omega_{\mathrm{d}}/2}+e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}}{2} = e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}\cos(\Omega_{\mathrm{d}}/2)$. Factor $\cos(\Omega_{\mathrm{d}}/2)$ reveals the cause directly: while phase $e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}$ is exact, magnitude suffers a cosine low-pass roll-off.

    Checking 4-point kernel $h_{\mathrm{lin},4}=[1/2,1/2,0,0]$ (DFT $[1,\,0.5-0.5\mathrm{j},\,0,\,0.5+0.5\mathrm{j}]$): DC $[1,1,1,1]\to[1,1,1,1]$ ($0\ \mathrm{dB}$); $8\ \mathrm{kHz}$ $[1,-1,1,-1]\to[0,0,0,0]$ (**$-\infty\ \mathrm{dB}$ complete Nyquist notch**). At quarter-rate $4\ \mathrm{kHz}$, $[1,0,-1,0]\to[0.5,0.5,-0.5,-0.5]$ samples an underlying sinusoid at $\pm 45^\circ$ whose peak amplitude shrinks to $1/\sqrt{2}\approx\mathbf{0.7071}$ (**$-3.01\ \mathrm{dB}$**).

2. **High-frequency degradation when pairing integer and half-sample channels**: With group-delay-compensated $\tilde H = H(\Omega_{\mathrm{d}})e^{+\mathrm{j}D\Omega_{\mathrm{d}}}$, two-mic DSB target gain drops to $\frac12|1+\tilde H|$ while blocking-matrix null leakage rises to $|1-\tilde H|$. Comparing linear interpolation against the symmetric $8$-tap Hamming-windowed sinc (first half $\approx [-0.00733,0.03248,-0.13734,0.61219]$, second half mirrored):

    | Frequency (kHz) | Linear Interp. DSB (dB) | Linear Blocking Leakage (dB) | 8-Tap Sinc DSB (dB) | 8-Tap Sinc Blocking Leakage (dB) |
    |---:|---:|---:|---:|---:|
    | $1$ | $-0.08$ | $-34.33$ | $+0.02$ | $-44.89$ |
    | $4$ | $-1.38$ | $-10.67$ | $+0.02$ | $-48.66$ |
    | $6$ | $-3.21$ | $-4.19$ | $-0.97$ | $-13.47$ |
    | $8$ | $-6.02$ | $0.00$ | $-6.02$ | $0.00$ |

3. **Engineering takeaway & Type-II Nyquist boundary**: At $4\ \mathrm{kHz}$ inside core consonant speech, two-point linear interpolation degrades cancellation nulls to **$-10.67\ \mathrm{dB}$**, whereas an $8$-tap Hamming-windowed sinc (with $M_h-1=3$ integer delay on channel 1) deepens the null to **$-48.66\ \mathrm{dB}$** (nearly $38\ \mathrm{dB}$ improvement; $16$ taps pushes $6\ \mathrm{kHz}$ to $-45.14\ \mathrm{dB}$).

    Finally, inspect $8\ \mathrm{kHz}$ ($\Omega_{\mathrm{d}}=\pi$): *every* even-length symmetric ($h[n]=h[K_{\mathrm{tap}}-1-n]$, Type-II) linear-phase FIR at $\eta=0.5$ cancels in pairs under alternating sum $\sum_{n=0}^{K_{\mathrm{tap}}-1}(-1)^n h[n] = 0$. High-fidelity time-domain wideband beamformers therefore pair higher-order windowed-sinc or Lagrange fractional-delay filters with a slight oversampling guard band below $f_s/2$.

---

> 📄 Page Info: 10 figures | [Back to Overview](00_overview.md)
