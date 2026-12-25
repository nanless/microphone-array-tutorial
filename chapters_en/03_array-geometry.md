🌐 [简体中文](../chapters/03_array-geometry.md) ｜ **English**

> Chapter 3 · [Overview](00_overview.md) | Previous: [Chapter 2](02_basics-signal-model.md) | Next: [Chapter 4](04_doa-estimation.md)

---

## 3. Array Geometries

A line, a ring, a planar array and microphones distributed around a room can give different observations of the same source. This chapter asks how microphone placement makes directions distinguishable and how errors in sensor positions or channel responses affect that distinction.

Starting from three-dimensional sensor coordinates, you will calculate relative arrival times and steering vectors by hand. You will also distinguish geometric mirror ambiguities from narrowband spatial aliasing, and compare array layouts for a specified noise model and frequency band.

| Symbol or Acronym | Meaning and Unit in This Chapter |
|---|---|
| $\vec r_m$, $\vec u$ | 3D coordinates of the $m$-th microphone (unit: $\mathrm{m}$); unit direction vector pointing from the array toward the sound source (dimensionless) |
| $c,f,\lambda,\kappa$ | Speed of sound ($\mathrm{m/s}$, taken as $343\ \mathrm{m/s}$ in worked examples), frequency ($\mathrm{Hz}$), wavelength $\lambda=c/f$ ($\mathrm{m}$), and wavenumber $\kappa=2\pi f/c$ ($\mathrm{rad/m}$) |
| $\theta,\phi_{\mathrm{el}}$ | Horizontal azimuth measured clockwise from $+y$ toward $+x$; elevation measured upward from the horizontal plane toward $+z$; evaluated in radians inside trigonometric functions |
| Delay-and-Sum Beamforming (DSB) | Equal-weight averaging across channels after compensating propagation phases toward the target direction |
| White Noise Gain (WNG) | Target power gain divided by the squared Euclidean norm of the weight vector, measuring the SNR multiplication factor against independent identically distributed (i.i.d.) sensor self-noise |
| Time Difference of Arrival (TDOA) | Signed arrival-time difference between two microphones, $\tau_{ij}=t_i-t_j$ (unit: $\mathrm{s}$) |
| Half-Power Beamwidth (HPBW) | Angular width between the nearest points on either side of the mainlobe peak where power drops to half its maximum ($\approx -3.01\ \mathrm{dB}$); no numerical value is forced when no half-power crossing exists in the visible angular domain |

This chapter retains the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ established in Chapter 2. Audio channels, rows of the coordinate matrix, and entries of the steering vector must strictly follow identical element ordering. Except in §3.4 and discussions of acoustic baffles, free-field formulas assume that all channels are synchronously sampled, omnidirectional, and matched in magnitude and phase response.

<a name="sec-3-1"></a>

### 3.1 Overview of Array Topologies

![Figure 8 Common microphone array geometries](../figures_en/fig08_geometries.png)

Figure 8 summarizes the eight geometric configurations most frequently encountered in commercial products and academic research. Note when reading the figure that the planar subfigures are drawn to contrast topological layouts rather than to share a common metric scale. Let us examine their design intent in order from simplest to most general:

- **Subfigures (a) and (b) — Endfire versus broadside operation on the same two-microphone baseline**: Both subfigures depict the same pair of blue microphones (separated by $4$ schematic units); the sole difference is the direction of arrival of the orange plane wave. In (a), vertical wavefronts propagate from right to left along the line connecting the two sensors, sweeping across the right microphone before the left microphone; this is **endfire** operation—true wireless stereo (TWS) earbud stems and top-and-bottom handset dual-microphone designs routinely point their baseline toward the user's mouth and apply delay-and-subtract processing to suppress rear noise. In (b), horizontal wavefronts propagate from top to bottom perpendicular to the baseline, arriving at both microphones simultaneously; this is **broadside** operation—laptop display bezels and tablets typically space two microphones left-to-right so that a user seated in front lies on the broadside principal axis. This pair illustrates directly that "endfire" and "broadside" describe the geometric relationship between the target direction and the baseline, rather than two different pieces of dual-microphone hardware.
- **Subfigure (c) — 4-microphone Uniform Linear Array (ULA)**: Four microphones are spaced at equal intervals $d$ along a single straight line. For a given sensor count and alias-free spacing, a ULA concentrates every element onto one axis to maximize axial aperture, making it widely used in soundbars and television set-top boxes; the trade-off is that it resolves only a one-dimensional cone angle around the array axis and cannot distinguish elevation from front–back mirror directions.
- **Subfigure (d) — 4-microphone square / planar array**: Four microphones form a 2D square (the dashed gray circumscribed circle indicates that it can equivalently be viewed as a 4-element uniform circular array). Because it possesses two orthogonal horizontal baselines (transverse and longitudinal), it can jointly estimate two in-plane direction cosines; however, whenever the array plane is acoustically open on both sides, symmetric mirror points in the upper and lower half-spaces still produce identical arrival-time differences.
- **Subfigure (e) — 6-microphone Uniform Circular Array plus center microphone ($6+1$ UCA)**: Six blue elements are distributed uniformly every $60^\circ$ around a circle, supplemented by a center reference microphone marked with a red star at the origin. Its projected aperture across $360^\circ$ of horizontal azimuth is balanced without the endfire blind zone of a linear array, making it the classic topology for tabletop smart speakers and puck-style conference speakerphones.
- **Subfigure (f) — 32-microphone Fibonacci quasi-uniform spherical array**: Sensors populate a 3D spherical shell along a deterministic spherical spiral lattice so that baselines span all three $(x,y,z)$ coordinates simultaneously, leaving no planar mirror blind spots over the full $4\pi$ steradians of solid angle; it is widely deployed in spherical-harmonic sound-field recording, robot audition heads, and acoustic cameras.
- **Subfigure (g) — 12-microphone logarithmic spiral array ($r_k=r_0 a^k$)**: Sensors expand outward along a spiral whose radius grows exponentially. Short inner baselines work at higher frequencies, and long outer baselines help narrow the mainlobe at lower frequencies. Aperiodic spacing breaks up the periodic grating lobes of a regular lattice. Use the full array coordinates to check the usable frequency band and field of view ([Chapter 12](12_acoustic-imaging.md)).
- **Subfigure (h) — Distributed / irregular array**: Five nodes are scattered at irregular room-scale coordinates (the dashed gray polygon delineates their convex hull). Multi-meter baselines yield exceptional geometric sensitivity and spatial diversity against occlusion, but individual nodes typically run on independent sampling clocks and experience strongly unequal direct-to-reverberant ratios, requiring joint deployment with the cross-device clock synchronization and distributed cooperation algorithms of Chapters 10 and 13.

One common beginner misconception warrants immediate clarification: arranging bare omnidirectional microphones in a circle or a line does not cause the hardware itself to form a directional mainlobe. Sensor coordinates merely determine the inter-channel time-delay differences imprinted by arriving sound waves. Actual directional mainlobes and nulls are synthesized by backend signal-processing weights; changing the weight vector on the same physical array produces an entirely different spatial response.

Stepping into 3D space also clarifies the geometric ceiling of any two-microphone baseline: two sensors provide only a single scalar delay observation. Only when the source stays in a single-valued semicircle on one side of a known plane can one delay uniquely specify one angle.

Picture a pencil lying along the two-microphone baseline: holding the pencil fixed and revolving a ray at angle $\beta$ around the shaft sweeps out a circular cone. Every 3D direction on that cone produces identical two-microphone delays—the **cone of confusion**. Breaking 3D ambiguities and equalizing sensitivity requires adding sensors and expanding the array's spatial dimension.

The table below compares six mainstream multi-microphone geometries across directional coverage, strengths, limitations, and typical host devices. "Coverage" indicates the angular domain resolvable from geometry alone; "Strengths" and "Limitations" summarize physical properties in beamforming and subspace DOA—such as Multiple Signal Classification (MUSIC) and ESPRIT (detailed in [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)); and "Typical Applications" lists common form factors rather than a context-free ranking:

| Geometry | Coverage | Strengths | Limitations | Typical Applications |
|---|---|---|---|---|
| **Uniform Linear Array (ULA)** | One-sided 1D $\pm90^\circ$ | Shift-invariant element spacing and Toeplitz structure; largest axial aperture for fixed $M$ and spacing | 3D cone of confusion around array axis; $\mathrm{d}\tau/\mathrm{d}\theta\to0$ near endfire severely amplifies angle errors | Soundbars, linear conference bars |
| **Uniform Circular Array (UCA)** | Horizontal $360^\circ$ azimuth | Balanced effective projected aperture across all horizontal azimuths, no endfire blind zone | Discrete rotational symmetry for finite $M$; a single coplanar ring retains upper/lower half-space mirror ambiguity | Smart speakers, tabletop conference pucks |
| **Square / Planar Array** | Single-sided hemisphere | Two non-collinear baselines jointly estimate 3D azimuth and elevation | Symmetric mirror directions on opposite sides of the array plane share identical delays; requires a baffle or half-space prior | Wall-mounted panels, display-bezel all-in-ones |
| **Spherical Array (Rigid / Open)** | Full $4\pi$ steradians | Uniform 3D geometric sensitivity; expands directly into orthogonal spherical harmonics | High physical volume and channel count; rigid spheres require scattering manifolds, open spheres are ill-conditioned at spherical Bessel zeros | Robot audition heads, Ambisonics capture |
| **Spiral / Logarithmic Array** | Depends on coplanarity | Short and long baselines suit different bands. Aperiodic spacing breaks up periodic grating lobes | Lacks shift invariance. Check directional ambiguities for the band and field of view | Acoustic cameras, broadband array research |
| **Distributed / Irregular Array** | Depends on 3D node span | Meter-scale span yields high spatial diversity, boosting occlusion resilience and near-field 3D localization accuracy | Nodes exhibit independent crystal clock drift, unequal path loss, and packet drops; relies on clock sync and self-calibration | Large multi-node conference rooms, robot networks |

Reading this table against product goals makes topology selection clear: if a tabletop smart speaker only needs **$360^\circ$ horizontal azimuth** localization, a planar UCA suffices. If a drone or ceiling terminal must also tell sounds from above apart from sounds below, any coplanar array hits a "calm-lake reflection" mirror ambiguity: a bird above a still lake and its reflection beneath the water sit at identical distances from every buoy on the surface. Likewise, symmetric directions above and below an open coplanar array share identical TDOAs, so out-of-plane elements or acoustic shadowing from a rigid housing are required.

<a name="sec-3-1-1"></a>

#### 3.1.1 From Sensor Coordinates to Directional Response and 3D Coordinate Conventions

To unify all of the geometries above under one mathematical framework, we first establish our sensor indexing and coordinate conventions.

> **Element Indexing Convention (Zero-Based $m=0,\dots,M-1$ Throughout This Chapter's Core Sections)**
>
> To align naturally with integer lattices and companion array indices, this chapter's coordinate, lattice, ULA array-factor, coarray, and calibration sections (§3.1.1, §3.1.3, §3.2.2, §3.2.3, §3.3, §3.4, plus Exercises E03-01, E03-07–E03-11, and E03-14–E03-18) consistently use **zero-based indexing $m=0,1,\dots,M-1$**, with **Mic 0** as reference. This differs from the book-wide default **one-based indexing $m=1,2,\dots,M$** only by the index shift $m'=m-1$ (zero-based Mic 0, Mic 1, and Mic $M-1$ map to one-based Mic 1, Mic 2, and Mic $M$, and total ULA span is identically $(M-1)d$). To stay continuous with Chapter 2's two-microphone notation, only Worked Examples 3-1 and 3-2 and their companion exercises (E03-02, E03-05, E03-06, E03-12) explicitly retain one-based labels $x_1,x_2$.

Under this convention, a ULA along $+x$ has element coordinates $\vec r_m=(md,0,0)^\top$ ($m=0,\dots,M-1$). An $M$-microphone horizontal UCA of radius $r$ has coordinates $\vec r_m=(r\cos\alpha_m,r\sin\alpha_m,0)^\top$, where $\alpha_m=2\pi m/M$ is the polar mounting angle measured counterclockwise from $+x$. Keep this mounting angle $\alpha_m$ distinct from the source azimuth $\theta$, which is measured clockwise from $+y$.

By the law of cosines or half-angle sine identity, the chord length between adjacent UCA sensors is $2r\sin(\pi/M)$. When $M$ is even, antipodal pairs pass through the origin so maximum spacing equals the diameter $2r$; when $M$ is odd, maximum spacing shrinks to $2r\sin\bigl(\frac{M-1}{2M}\pi\bigr)<2r$.

Next, let us decompose a 3D source direction $(\theta,\phi_{\mathrm{el}})$ step by step into the Cartesian components of unit direction vector $\vec u=[u_x,u_y,u_z]^\top$ (for 3D spherical projections, see [Chapter 0 §0.1](00_math-foundations.md#sec-0-1)):

1. **Vertical decomposition first**: Raising the source ray from the horizontal $xy$-plane by elevation $\phi_{\mathrm{el}}\in[-90^\circ,90^\circ]$, unit length gives vertical component $u_z=\sin\phi_{\mathrm{el}}$ and horizontal-plane shadow length $\cos\phi_{\mathrm{el}}\ge0$.
2. **In-plane decomposition of the horizontal shadow**: Since azimuth $\theta$ starts at broadside $+y$ and increases clockwise toward $+x$, the opposite side of that shadow lies along $+x$ ($u_x=\cos\phi_{\mathrm{el}}\sin\theta$) and the adjacent side along $+y$ ($u_y=\cos\phi_{\mathrm{el}}\cos\theta$). Squaring and summing verifies unit norm: $(u_x^2+u_y^2)+u_z^2=\cos^2\phi_{\mathrm{el}}+\sin^2\phi_{\mathrm{el}}=1$.

Taking microphone $0$ at $\vec r_0$ as reference, the relative propagation delay $\tau_{m0}=t_m-t_0$ and the $m$-th entry of the free-field far-field steering vector follow directly from the inner product:

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m0}&=-\frac{(\vec r_m-\vec r_0)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m0}}.
\end{aligned}\tag{3-1}$$

For the reference sensor itself, $\tau_{00}=0$ and $a_0=1$ identically. The minus sign in line 2 of Eq. (3-1) reflects simple geometry: $\vec u$ points **from the array toward the source**, while the wavefront travels opposite to $\vec u$. The inner product $(\vec r_m-\vec r_0)^\top\vec u$ measures how far sensor $m$ protrudes toward the source relative to sensor $0$: a positive projection means shorter travel and earlier arrival ($\tau_{m0}=t_m-t_0<0$), so $e^{-\mathrm{j}2\pi f\tau_{m0}}$ yields a positive phase advance.

At a fixed frequency $f$, collecting the steering vector $\vec a(f,\vec u)=[a_0,\dots,a_{M-1}]^\top$ across every admissible 3D direction $\vec u$ forms the **array manifold**. Beginners can view it directly as a continuous lookup table mapping **direction $\to$ multichannel complex phase fingerprint**: each incoming direction imprints a signature phase pattern across the sensors, and localization or beamforming algorithms match real recordings against this table.

Let us cross-check against [§2.3](02_basics-signal-model.md#sec-2-3)'s horizontal hand calculation: for a ULA with $d=0.04\ \mathrm{m}$, $\theta=30^\circ$, and $\phi_{\mathrm{el}}=0^\circ$, we have $\vec u=[0.5,\sqrt{3}/2,0]^\top$. The projection of Mic 1 relative to Mic 0 is $0.04\times0.5=0.02\ \mathrm{m}$, giving $\tau_{10}=-0.02/343\approx-58.31\ \mathrm{\mu s}$ and $+20.99^\circ$ steering phase at $1\ \mathrm{kHz}$, matching Chapter 2.

Rigid-body translation of the entire array (adding any constant $\vec r_{\mathrm{shift}}$ to every $\vec r_m$) leaves $\vec r_m-\vec r_0$ invariant, so far-field relative steering vectors are unchanged. Switching the reference sensor merely multiplies $\vec a(f,\vec u)$ by a common scalar phase without altering inter-channel relative phases.

**3D Coordinate-Frame Cross-Reference (Book Convention, SOFA, and Spherical-Harmonic Colatitude)**: Mismatched 3D angle conventions are a common source of interface errors when loading public HRTF databases or spherical-array calibrations. Figure 138 serves as this book's single authoritative side-by-side reference unifying all four 3D coordinate frames—book azimuth/elevation, polar mounting angle, AES69 (**Spatially Oriented Format for Acoustics, SOFA**), and spherical-harmonic colatitude—so later chapters can point straight back here.

![Figure 138 Unified comparison of the book's four 3D spatial coordinate systems and angle sign conventions](../figures_en/fig138_unified_3d_coordinates.png)

When reading Figure 138, check two sign and origin conversions first (the full Cartesian matrix conversion for SOFA appears in [Appendix C §18.1.1 Eq. (18-1)](18_appendix-advanced-math.md#sec-18-1-1)):

- **Azimuth origin and handedness**: Book azimuth $\theta$ runs **clockwise** from front $+y$ toward right $+x$. SOFA azimuth instead runs **counterclockwise** from front $+x$ toward left $+y$, obeying $\phi_{\mathrm{SOFA}} \equiv -\theta \pmod{360^\circ}$, while elevation matches $\delta_{\mathrm{SOFA}}=\phi_{\mathrm{el}}\in[-90^\circ,+90^\circ]$. UCA mounting angle $\alpha_m$ runs counterclockwise from $+x$ toward $+y$.
- **The $90^\circ$ shift between elevation and colatitude**: Spherical-harmonic beamforming ([Appendix C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3), [§5.8](05_beamforming.md#sec-5-8), [§14.2](14_spatial-wearable-arrays.md#sec-14-2), and [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1)) measures polar angle downward from the $+z$ zenith as **colatitude** $\vartheta = 90^\circ - \delta_{\mathrm{SOFA}} \in [0^\circ, 180^\circ]$. The horizontal equator sits at $\vartheta = 90^\circ$, not $0^\circ$: passing SOFA elevation $\delta_{\mathrm{SOFA}}$ directly into a colatitude interface collapses the equator ($\delta_{\mathrm{SOFA}}=0^\circ$) onto the overhead zenith $(0,0,1)$, and folds lower-hemisphere sources (such as $\delta_{\mathrm{SOFA}}=-30^\circ$) into the upper hemisphere with a $180^\circ$ azimuth flip.

Numerical verification helpers live in the [Chapter 1 spatial-coherence and coordinate module](../codes/chapters/ch01/core/spatial_coherence_and_dba.py), and `libmysofa` spherical interpolation details appear in [Source Research Manual 1](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md). The table below cross-checks six unit-distance ($r=1\ \mathrm{m}$) directions across all four representations:

| Physical Direction | Book Azimuth $\theta$ | SOFA Spherical $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$ | SH Colatitude $\vartheta$ | SOFA Cartesian $(x, y, z)\ [\mathrm{m}]$ |
|---|---|---|---|---|
| Horizontal straight ahead | $0^\circ$ | $0^\circ,\ 0^\circ$ | $90^\circ$ | $(1, 0, 0)$ |
| Horizontal due right | $+90^\circ$ | $-90^\circ$ (or $270^\circ$), $0^\circ$ | $90^\circ$ | $(0, -1, 0)$ |
| Horizontal due left | $-90^\circ$ | $+90^\circ,\ 0^\circ$ | $90^\circ$ | $(0, 1, 0)$ |
| Horizontal straight behind | $\pm 180^\circ$ | $180^\circ,\ 0^\circ$ | $90^\circ$ | $(-1, 0, 0)$ |
| Overhead zenith | arbitrary (polar singularity) | $0^\circ,\ +90^\circ$ | $0^\circ$ | $(0, 0, 1)$ |
| $30^\circ$ front-right, $+30^\circ$ elevation | $+30^\circ$ | $-30^\circ$ (or $330^\circ$), $+30^\circ$ | $60^\circ$ | $(0.75, -0.4330, 0.5)$ |

<a name="sec-3-1-2"></a>

#### 3.1.2 Worked Example 3-1: Differential Dual-Microphone Earbud — Synthesizing a Cardioid Pattern Across a 1 cm Spacing

The stem of a wireless Bluetooth earbud (TWS) is only a few centimeters long. Place two ideal omnidirectional microphones spaced by $d=1\ \mathrm{cm}$ front-to-back along the endfire axis pointing toward the talker's mouth. To stay continuous with Chapter 2's two-microphone notation, Worked Examples 3-1 and 3-2 temporarily use one-based labels $x_1$ (front) and $x_2$ (rear), which are completely equivalent to zero-based indices $0,1$.

At $1\ \mathrm{kHz}$, the acoustic wavelength is $\lambda=34.3\ \mathrm{cm}$—more than thirty times the array spacing. Applying Chapter 2's equal-weight delay-and-sum beamformer (DSB) yields a nearly omnidirectional sphere with almost no directional selectivity. Miniature devices instead achieve a frontal cardioid pattern via a **first-order Differential Microphone Array (DMA)**, developed systematically in [Chapter 5 §5.3](05_beamforming.md#sec-5-3).

Before computing numbers, check one intuitive question: can subtracting a real-scaled rear channel directly, $y(t)=x_1(t)-g\,x_2(t)$, suppress the rear while preserving the front? No. Letting $\phi_{\mathrm d}=2\pi fd/c$ denote the one-way spacing phase angle, a frontal wave lags at the rear sensor by $-\phi_{\mathrm d}$ while a rear wave leads by $+\phi_{\mathrm d}$; for any real scalar $g$, the conjugate magnitudes $|1-ge^{-\mathrm{j}\phi_{\mathrm d}}|$ and $|1-ge^{+\mathrm{j}\phi_{\mathrm d}}|$ are identical, so front and back responses stay strictly symmetric.

Notice also that front–back symmetry does not always mean a figure-of-eight pattern. Only equal gain $g=1$ cancels broadside waves to zero to produce a figure-of-eight; $g=0$ gives a single-mic omnidirectional circle, while $g=0.5$ leaves a broadside magnitude of $|1-0.5|=0.5$ (verified in [Exercise E03-05](#e03-05)).

To break front–back symmetry and cancel rear noise exactly, we **insert an intentional electrical delay equal to the inter-microphone acoustic travel time $\tau_0=d/c$ into the rear channel** before subtraction:

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-2}$$

Here $x_1$ is the front microphone closer to the mouth, $x_2$ is the rear microphone, and the second line follows from the Fourier time-shift property ([§2.3.2](02_basics-signal-model.md#sec-2-3-2)). Let us work through five steps at $d=0.01\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and $f=1000\ \mathrm{Hz}$:

1. **One-way endfire propagation delay and spacing phase angle**: Let $\Delta\tau>0$ denote the travel time across spacing $d$:

    $$\begin{aligned}
    \Delta\tau&=\frac{d}{c}=\frac{0.01}{343}
    \approx29.15\ \mathrm{\mu s},
    \end{aligned}$$

    which at $f=1\ \mathrm{kHz}$ corresponds to a one-way spacing phase angle (denoted $\phi_{\mathrm d}$ throughout this chapter to distinguish it from channel phase mismatch $\Delta\phi_m$ in §3.4) of

    $$\begin{aligned}
    \phi_{\mathrm d}&=2\pi f\Delta\tau
    =\frac{2\pi\times1000\times0.01}{343}\\
    &\approx0.1832\ \mathrm{rad}\approx10.50^\circ.
    \end{aligned}$$

2. **Rear incidence ($180^\circ$) — acoustic head start caught up exactly by electrical delay**: Rear interference hits $x_2$ first and arrives at $x_1$ after $\Delta\tau=d/c$, so $x_1(t)=x_2(t-d/c)$. Equation (3-2) applies that same electrical delay $d/c$ to $x_2$, so the two inputs entering the subtractor match identically, yielding $y(t)=0$ and an exact cancellation null at $180^\circ$.

3. **Frontal incidence ($0^\circ$) — factoring out the half-angle phase to compute residual magnitude**: Frontal speech hits $x_1$ first, reaches $x_2$ after $\Delta\tau$, and is delayed by another $\Delta\tau$ electrically—a total offset of $2\Delta\tau$ ($2\phi_{\mathrm d}\approx21.0^\circ$). With unit single-mic input amplitude, the complex output is $1-e^{-\mathrm{j}2\phi_{\mathrm d}}$. Factoring out the half-angle phase $e^{-\mathrm{j}\phi_{\mathrm d}}$ reveals Euler's sine identity without skipping steps:

    $$\begin{aligned}
    1-e^{-\mathrm{j}2\phi_{\mathrm d}}
    &=e^{-\mathrm{j}\phi_{\mathrm d}}
    \bigl(e^{+\mathrm{j}\phi_{\mathrm d}}-e^{-\mathrm{j}\phi_{\mathrm d}}\bigr)\\
    &=e^{-\mathrm{j}\phi_{\mathrm d}}\,(2\mathrm{j}\sin\phi_{\mathrm d}).
    \end{aligned}$$

    Since $|e^{-\mathrm{j}\phi_{\mathrm d}}|=1$ and $|\mathrm{j}|=1$, taking the magnitude (at unrounded $\phi_{\mathrm d}\in(0,\pi)$) gives

    $$\begin{aligned}
    |Y|&=2\sin\phi_{\mathrm d}
    \approx2\sin(0.18318\ \mathrm{rad})\approx0.3643.
    \end{aligned}$$

    This factor $2\sin\phi_{\mathrm d}$ has a direct geometric meaning on the unit circle: $1$ and $e^{-\mathrm{j}2\phi_{\mathrm d}}$ lie on the unit circle separated by central angle $2\phi_{\mathrm d}$, so $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|$ is simply the **unit-circle chord length**. Bisecting the isosceles triangle of side $1$ gives half-chord $\sin\phi_{\mathrm d}$ and full chord $2\sin\phi_{\mathrm d}$. In decibels, $20\log_{10}0.3643\approx\mathbf{-8.77\ \mathrm{dB}}$ (roughly **$-8.8\ \mathrm{dB}$**): frontal speech survives, yet the short chord across $21^\circ$ attenuates the signal by nearly $9\ \mathrm{dB}$.

4. **Output SNR penalty and gain-makeup check — why subtracting independent self-noise doubles noise power**: Beginners often assume subtracting two channels also subtracts their noise floor. Let $v_1(t)$ and $v_2(t)$ be zero-mean, equal-variance ($\sigma_v^2$), statistically independent sensor self-noises, so $\mathbb{E}[v_1(t)v_2(t-d/c)]=0$. After Eq. (3-2), $v_{\mathrm{out}}(t)=v_1(t)-v_2(t-d/c)$ has mean-square power

    $$\begin{aligned}
    \mathbb{E}\bigl[v_{\mathrm{out}}^2(t)\bigr]
    &=\mathbb{E}\bigl[v_1^2(t)\bigr]\\
    &\quad-2\mathbb{E}\bigl[v_1(t)v_2(t-d/c)\bigr]
    +\mathbb{E}\bigl[v_2^2(t-d/c)\bigr]\\
    &=\sigma_v^2-0+\sigma_v^2=2\sigma_v^2.
    \end{aligned}$$

    Because the cross-term vanishes and $(-1)^2=+1$, **adding or subtracting two independent noises strictly doubles output noise power**, raising the floor by $10\log_{10}2\approx+3.01\ \mathrm{dB}$. Combining the $8.77\ \mathrm{dB}$ speech drop with the $3.01\ \mathrm{dB}$ noise rise yields a total white-noise SNR loss of $8.77+3.01\approx\mathbf{11.78\ \mathrm{dB}}$ (about **$-11.8\ \mathrm{dB}$**).

    A quick **gain-makeup check** confirms why post-amplification cannot rescue SNR: applying a $+8.77\ \mathrm{dB}$ ($2.745\times$ amplitude) digital boost restores frontal speech to unity ($0\ \mathrm{dB}$), yet amplifies the doubled self-noise by the exact same $+8.77\ \mathrm{dB}$. Output noise therefore ends up **$+11.78\ \mathrm{dB}$** above a single mic ($1/(2\sin^2\phi_{\mathrm d})\approx15.07\times$ power), leaving the $-11.78\ \mathrm{dB}$ WNG penalty intact. Smaller $d$ or lower $f$ drives $\phi_{\mathrm d}\to0$ and steepens this makeup-noise penalty.

5. **What channel gain mismatch destroys first**: The rear null relies on "$1-1=0$." If the rear mic is just $1\%$ more sensitive than the front mic (actual gain ratio $1.01$, a $+0.086\ \mathrm{dB}$ tolerance), rear interference leaves residual amplitude $|1-1.01|=0.01$ ($-40\ \mathrm{dB}$ relative to single-mic input). Normalizing to the mismatched frontal mainlobe peak gives

    $$\begin{aligned}
    |B_{\mathrm{front}}|
    &=|1-1.01\,e^{-\mathrm{j}2\phi_{\mathrm d}}|\\
    &=\sqrt{(1-1.01\cos 2\phi_{\mathrm d})^2+(1.01\sin 2\phi_{\mathrm d})^2}
    \approx0.3663,\\
    20\log_{10}\frac{0.01}{|B_{\mathrm{front}}|}
    &\approx20\log_{10}\frac{0.01}{0.3663}
    \approx-31.28\ \mathrm{dB}.
    \end{aligned}$$

    Keep the two denominators distinct: $-40\ \mathrm{dB}$ is relative to a single mic input, whereas **$-31.3\ \mathrm{dB}$** is the true normalized beampattern null depth. Even a $1\%$ gain error fills an infinite null up to roughly $-31\ \mathrm{dB}$, highlighting why miniature DMAs demand tight capsule matching and factory calibration (see [Exercise E03-12](#e03-12) for audible synthetic comparisons).

Extending to an arbitrary horizontal angle $\beta\in[0^\circ,180^\circ]$ relative to front endfire, acoustic travel from front to rear adds phase lag $\phi_{\mathrm d}\cos\beta$ on top of electrical lag $\phi_{\mathrm d}$, giving total phase lag $\phi_{\mathrm d}(1+\cos\beta)$. In the electrically small limit $\phi_{\mathrm d}=2\pi fd/c\to 0^+$, first-order Taylor expansion $1-e^{-\mathrm{j}x}\approx\mathrm{j}x$ gives

$$\begin{aligned}
&\frac{1-e^{-\mathrm{j}\phi_{\mathrm d}(1+\cos\beta)}}{1-e^{-\mathrm{j}2\phi_{\mathrm d}}}\\
&\qquad\approx\frac{\mathrm{j}\phi_{\mathrm d}(1+\cos\beta)}{\mathrm{j}2\phi_{\mathrm d}}
=\frac{1+\cos\beta}{2},
\end{aligned}$$

canceling $\mathrm{j}\phi_{\mathrm d}$ identically so the normalized pattern converges to the frequency-invariant cardioid ($1,0.5,0$ at $0^\circ,90^\circ,180^\circ$).

Checking the white-noise-gain definition $\mathrm{WNG}(f)=|\vec w^H\vec a|^2/\|\vec w\|_2^2$ on Eq. (3-2), the weight vector $\vec w=[1,\,-e^{+\mathrm{j}\phi_{\mathrm d}}]^\top$ (satisfying $\vec w^H\vec x=X_1-e^{-\mathrm{j}\phi_{\mathrm d}}X_2$) has squared norm $\|\vec w\|_2^2=|1|^2+|-e^{+\mathrm{j}\phi_{\mathrm d}}|^2=2$, while frontal target power gain is $|Y|^2=(2\sin\phi_{\mathrm d})^2=4\sin^2\phi_{\mathrm d}$. Dividing gives $\mathrm{WNG}(f)=4\sin^2\phi_{\mathrm d}/2=2\sin^2\phi_{\mathrm d}$ ($-11.78\ \mathrm{dB}$ at $1\ \mathrm{kHz}$).

Cascading a scalar bass-boost equalizer scales both target and self-noise identically without improving $\mathrm{WNG}_{\mathrm{dB}}$. Complete arbitrary-angle cardioid/supercardioid derivations, higher-order DMAs, and $1/f^3$ noise budgets are developed in [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1).

<a name="sec-3-1-3"></a>

#### 3.1.3 Geometric Rank, Mirror Symmetry, and Phase Ambiguity

Why does a linear array have a cone of confusion, a planar array an upper/lower mirror ambiguity, and only a non-coplanar array unique 3D direction recovery? Checking the **rank of the baseline matrix** makes this transparent. Stacking the $M-1$ relative baseline row vectors $\vec b_m^\top=(\vec r_m-\vec r_0)^\top$ ($m=1,\dots,M-1$) into an $(M-1)\times3$ matrix $\mathbf G$ and collecting signed TDOAs into $\vec\tau=[\tau_{10},\dots,\tau_{M-1,0}]^\top\in\mathbb{R}^{M-1}$ turns Eq. (3-1) into a linear system plus unit-sphere constraint:

$$\mathbf G\vec u=-c\vec\tau,\qquad
\|\vec u\|_2=1.\tag{3-3}$$

In plain terms, $\operatorname{rank}(\mathbf G)$ counts how many **independent spatial dimensions** the microphone baselines span—$1$ along a line, $2$ across a flat plane, and $3$ once sensors extend into height—directly determining how many directional degrees of freedom pure time delays lock down:

- **Collinear array ($\operatorname{rank}(\mathbf G)=1$)**: All baselines share one axis (say $x$), locking only $u_x$. Whenever $|u_x|<1$, the remaining relation $u_y^2+u_z^2=1-u_x^2>0$ cuts a circle of radius $\sqrt{1-u_x^2}$ on the unit sphere—precisely the cone of confusion (shrinking to a single point only at endfire $u_x=\pm1$). Adding more sensors along the same line never raises the rank above $1$.
- **Non-collinear planar array ($\operatorname{rank}(\mathbf G)=2$)**: For a circular or square array in the $xy$-plane, the third column vanishes ($b_{m,z}=0$). The system uniquely fixes $(u_x,u_y)$, leaving two symmetric vertical solutions $u_z=\pm\sqrt{1-u_x^2-u_y^2}$ whenever $u_x^2+u_y^2<1$. For example, $(u_x,u_y)=(0.3,0.4)$ gives $u_z=\pm\sqrt{0.75}\approx\pm0.866$: both mirror directions produce identical delays across arbitrarily many coplanar mics (verified in [Exercise E03-14](#e03-14)).
- **3D non-coplanar array ($\operatorname{rank}(\mathbf G)=3$)**: At least one microphone steps out of the plane so $\mathbf G$ achieves full column rank $3$, uniquely recovering $\vec u=-\mathbf G^+(c\vec\tau)$ from noiseless signed TDOAs, where $\mathbf G^+=(\mathbf G^\top\mathbf G)^{-1}\mathbf G^\top$ is the full-column-rank Moore–Penrose pseudoinverse ([Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3)).

Engineering design cannot stop at algebraic full rank; we also must check **numerical conditioning**. Picture a tripod on a flat tabletop (coplanar, $\operatorname{rank}(\mathbf G)=2$): lifting a fourth sensor onto a $4\ \mathrm{cm}$ wooden block breaks upper/lower mirroring cleanly. Slipping just a few sheets of **A4 paper** ($0.4\ \mathrm{mm}$ thick) underneath still yields algebraic rank $3$, yet the condition number balloons $100\times$ so a $1\ \mathrm{\mu s}$ TDOA jitter distorts the normal component wildly or pushes it outside $[-1,1]$ (dissected in §3.2.1 Figure 46 and [Exercise E03-14](#e03-14) across $h=0,40,4,0.4\ \mathrm{mm}$).

**[★★ Advanced] Geometric Fisher Information Tensor for Arrival-Time Errors (Beginners may skip to the three-layout comparison)**

The baseline matrix also determines how timing errors amplify into direction errors. First, if $\mathbf G$ has full column rank and the $M-1$ TDOA errors are zero-mean with covariance $\sigma_\tau^2\mathbf I_{M-1}$, then the unconstrained linear least-squares estimate $\hat{\vec u}_{\mathrm{lin}}=-c(\mathbf G^\top\mathbf G)^{-1}\mathbf G^\top\hat{\vec\tau}$ is a linear map of the error vector and has covariance $c^2\sigma_\tau^2(\mathbf G^\top\mathbf G)^{-1}$—requiring no Gaussian assumption.

Next, suppose timing errors originate from independent zero-mean Gaussian **per-sensor TOA** errors $t_m=t_{m,\mathrm{true}}+e_m$ of common variance $\sigma_t^2>0$. Every relative delay $\tau_{m0}=t_m-t_0$ subtracts the same reference error $e_0$, giving diagonal variance $\operatorname{Var}(e_m-e_0)=2\sigma_t^2$ and off-diagonal covariance $\operatorname{Cov}(e_m-e_0,e_k-e_0)=\operatorname{Var}(e_0)=\sigma_t^2$. Hence the TDOA covariance has rank-one structure $\boldsymbol{\Sigma}_\tau=\sigma_t^2(\mathbf I_{M-1}+\vec 1\vec 1^\top)$.

Applying Sherman–Morrison ([Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4)), verify the inverse directly by multiplication:

$$\begin{aligned}
&\left(\mathbf I_{M-1}+\vec 1\vec 1^\top\right)
\left(\mathbf I_{M-1}-\frac1M\vec 1\vec 1^\top\right)\\
&\qquad=\mathbf I_{M-1}+\left(1-\frac1M-\frac{M-1}{M}\right)\vec 1\vec 1^\top
=\mathbf I_{M-1},
\end{aligned}$$

so $\boldsymbol{\Sigma}_\tau^{-1}=\sigma_t^{-2}(\mathbf I_{M-1}-\frac1M\vec 1\vec 1^\top)$. Substituting this into the **unconstrained $\mathbb{R}^3$** Gaussian Fisher information matrix ([Chapter 0 §0.5](00_math-foundations.md#sec-0-5)) treats $\vec u\in\mathbb{R}^3$ as a free 3D vector prior to projecting onto the tangent plane of the unit sphere $\|\vec u\|_2=1$.

To expand $\mathbf G^\top\boldsymbol{\Sigma}_\tau^{-1}\mathbf G$ without skipping steps, note that row $m$ of $\mathbf G$ is $(\vec r_m-\vec r_0)^\top$ ($m=1,\dots,M-1$) while the $m=0$ term $\vec r_0-\vec r_0=\vec 0$ contributes zero, so we can include $m=0$:

$$\begin{aligned}
\mathbf G^\top\mathbf G
&=\sum_{m=0}^{M-1}(\vec r_m-\vec r_0)(\vec r_m-\vec r_0)^\top,\\
\mathbf G^\top\vec 1
&=\sum_{m=0}^{M-1}(\vec r_m-\vec r_0)
=M(\bar{\vec r}-\vec r_0),
\end{aligned}$$

where $\bar{\vec r}=\frac1M\sum_{m=0}^{M-1}\vec r_m$ is the array centroid. Letting $\mathbf R_c$ have rows $(\vec r_m-\bar{\vec r})^\top$ and writing $\vec r_m-\vec r_0=(\vec r_m-\bar{\vec r})+(\bar{\vec r}-\vec r_0)$, cross-terms vanish via $\sum_{m=0}^{M-1}(\vec r_m-\bar{\vec r})=\vec 0$, eliminating $\vec r_0$:

$$\begin{aligned}
\operatorname{Cov}_{\text{i.i.d.\ TDOA}}(\hat{\vec u}_{\mathrm{lin}})
&=c^2\sigma_\tau^2\,(\mathbf G^\top\mathbf G)^{-1},\\
\mathbf F_u^{\text{i.i.d.\ TOA}}
&=\frac{1}{c^2}\mathbf G^\top\boldsymbol{\Sigma}_\tau^{-1}\mathbf G\\
&=\frac{1}{c^2\sigma_t^2}\left[\mathbf G^\top\mathbf G
-\frac{1}{M}(\mathbf G^\top\vec 1)(\mathbf G^\top\vec 1)^\top\right]\\
&=\frac{1}{c^2\sigma_t^2}\sum_{m=0}^{M-1}(\vec r_m-\bar{\vec r})(\vec r_m-\bar{\vec r})^\top\\
&=\frac{1}{c^2\sigma_t^2}\,\mathbf R_c^\top\mathbf R_c.
\end{aligned}$$

The resulting geometry tensor $\mathbf R_c^\top\mathbf R_c$ depends solely on sensor dispersion around the array centroid, completely independent of which microphone was chosen as reference. Comparing three canonical layouts:

- **Symmetric spherical array**: $\mathbf R_c^\top\mathbf R_c\propto\mathbf I_3$, yielding equal eigenvalues and an isotropic 3D CRLB across all directions;
- **Horizontal planar UCA ($M\ge3$)**: By the discrete trigonometric orthogonality identities for $\alpha_m=2\pi m/M$ ($\sum_{m=0}^{M-1}\cos^2\alpha_m=\sum_{m=0}^{M-1}\sin^2\alpha_m=M/2$ and $\sum_{m=0}^{M-1}\cos\alpha_m\sin\alpha_m=0$), $\mathbf R_c^\top\mathbf R_c=\operatorname{diag}(\frac{M}{2}r^2,\frac{M}{2}r^2,0)$ is isotropic in the $xy$-plane yet singular along $z$;
- **Near-planar orthogonal array**: $\mathbf G=\operatorname{diag}(d,d,h)$ ($h\le d$) under i.i.d. TDOA noise has $\lambda_{\min}(\mathbf G^\top\mathbf G)=h^2$, so normal-component variance scales as $1/h^2$ (standard deviation as $1/h$).

**Failure boundary**: Eq. (3-3) and the Fisher tensors above assume unwrapped true delays $\vec\tau$; single-frequency modulo-$2\pi$ wrapped phases can still suffer narrowband spatial aliasing even when $\operatorname{rank}(\mathbf G)=3$ (§3.2.2).

Beyond global dimensionality ambiguities, **local angle sensitivity** also varies sharply with incidence angle. On a two-sensor line along $x$ (Mic 1 at $x=0$, Mic 2 at $x=d$), the derivative of $\tau_{12}=d\sin\theta/c$ vanishes near endfire $\theta\to\pm90^\circ$—the same geometric foreshortening discussed in [Chapter 2 §2.6.6](02_basics-signal-model.md#sec-2-6-6).

![Figure 139 Geometric rank-deficiency mirror ambiguities and endfire $1/\cos\theta$ error amplification](../figures_en/fig139_rank_ambiguity_endfire_error.png)

Figure 139 pairs these global and local geometric limits side by side: the left panels contrast rank-$1$ collinear cones, rank-$2$ planar mirrors, and rank-$3$ out-of-plane disambiguation, while the right panel traces how fixed TDOA jitter amplifies as $1/\cos\theta$ near endfire and exits the real arcsine domain past $\tau_{\max}=d/c$. Let us calculate how starkly one $10\ \mathrm{\mu s}$ delay error behaves at broadside versus near endfire.

<a name="sec-3-1-4"></a>

#### 3.1.4 Worked Example 3-2: Endfire Sensitivity — Impact of the Same 10 μs Error Across Directions

Starting from $\tau_{12}=t_1-t_2=\frac{d}{c}\sin\theta$ (with $\theta$ in radians when differentiating), taking the first-order differential yields the small-angle perturbation relation

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta,\\
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-4}$$

Equation (3-4) highlights the core scaling: **converting a fixed TDOA error $\delta\tau_{12}$ into an angular error divides by $\cos\theta$**.

- **Inputs and setup**: Take a $d=4\ \mathrm{cm}=0.04\ \mathrm{m}$ baseline (matching [§4.4](04_doa-estimation.md#sec-4-4)) with $c=343\ \mathrm{m/s}$, and apply a subsample TDOA error $\delta\tau_{12}=10\ \mathrm{\mu s}$ ($0.16$ samples at $16\ \mathrm{kHz}$) at broadside $\theta=0^\circ$ and near endfire $\theta=85^\circ$.
- **Direction 1 — Broadside ($\theta=0^\circ$)**: Here $\cos 0^\circ=1$, where the sine slope is steepest and linearization is highly accurate:

    $$\begin{aligned}
    \delta\theta&\approx\frac{343\times10\times10^{-6}}{0.04}
    =0.08575\ \mathrm{rad}\approx4.91^\circ.
    \end{aligned}$$

    A $10\ \mathrm{\mu s}$ delay error near broadside shifts the angle by roughly **$4.9^\circ$** (exact $\arcsin(0.08575)\approx4.92^\circ$).

- **Direction 2 — Near endfire ($\theta=85^\circ$)**: First-order linearization breaks down here ($4.91^\circ/\cos 85^\circ\approx56.4^\circ$ is severely misleading) because the physical ceiling is $\tau_{\max}=0.04/343\approx116.62\ \mathrm{\mu s}$ while the true delay at $85^\circ$ is $\tau_{12}=(0.04/343)\sin 85^\circ\approx116.17\ \mathrm{\mu s}$, sitting right against the ceiling. Positive and negative perturbations behave asymmetrically:

    - A $+10\ \mathrm{\mu s}$ error produces $126.17\ \mathrm{\mu s}>\tau_{\max}$, giving $c\hat\tau_{12}/d\approx1.082>1$, outside the real domain $[-1,1]$ of $\arcsin$ so no physical angle exists. Production software should log an explicit out-of-range flag (see all four cases in [Exercise E03-02](#e03-02));
    - A $-10\ \mathrm{\mu s}$ error yields $\hat\tau_{12}=116.1743-10=106.1743\ \mathrm{\mu s}$; substituting into exact $\arcsin$ gives

        $$\begin{aligned}
        \hat\theta&=\arcsin\!\left(
        \frac{343\times106.1743\times10^{-6}}{0.04}\right)\\
        &\approx65.57^\circ,
        \end{aligned}$$

        pulling the angle from $85^\circ$ down to $65.6^\circ$—a **$19.4^\circ$** bias, roughly four times the broadside error.

- **Engineering takeaway and boundary**: Because linear arrays suffer this asymmetric "positive error out-of-bounds, negative error magnified severalfold" compression near endfire, wide-field soundbars must either widen the baseline and raise SNR to shrink $\delta\tau_{12}$, or switch to a circular or bent multi-axis layout to keep edge directions in a high-sensitivity projected aperture zone.

<a name="sec-3-2"></a>

### 3.2 Four Design Rules

When screening microphone layouts under enclosure and budget constraints, check four design rules in sequence: electrical aperture across the band, target angular coverage, chassis baffle scattering, and SNR gains versus microphone count and compute cost. Two worked examples then pin down exact numbers for circular and linear arrays.

<a name="sec-3-2-1"></a>

#### 3.2.1 Check Aperture, Coverage, Baffle, and Microphone Count First

1. **Conventional angular resolution scales with the wavelength-to-aperture ratio (order $\lambda/D$)**: At $1\ \mathrm{kHz}$, a $7.5\ \mathrm{cm}$ tabletop circular array spans less than a quarter-wavelength, leaving its equal-weight mainlobe wider than a semicircle; only above $4\ \mathrm{kHz}$ does the mainlobe narrow to tens of degrees (Worked Example 3-3). Higher frequencies enlarge $D/\lambda$ but push the array toward spatial aliasing and magnify millimeter position tolerances, so aperture design must balance low-frequency resolution against high-frequency alias-free bounds.
2. **Circular and linear arrays serve different directional priors**: A ULA concentrates its aperture near broadside and loses projected aperture and sensitivity near endfire. A UCA maintains uniform horizontal projected aperture across $360^\circ$, while a 3D spherical array adds elevation coverage. Whether a linear or circular layout suits distant speech recognition depends on device placement, room reverberation, and talker distribution rather than any context-free ranking; see the survey by [Kumatani, McDonough, and Raj (2012)](https://doi.org/10.1109/MSP.2012.2205285) and [CMU lecture handout](https://course.ece.cmu.edu/~ece792/handouts/KumataniEtAl12.pdf).
3. **Rigid enclosures and acoustic baffles must enter the array manifold**: Real capsules sit flush-mounted in smart-speaker shells, display bezels, or robot heads rather than floating in free space. For two sensors diametrically opposite on a rigid sphere of radius $a=5\ \mathrm{cm}$ (diameter $10\ \mathrm{cm}$), vanishing normal particle velocity magnifies low-frequency ($\kappa a\ll1$) effective delay to **$1.5\times$** free space (Kuhn 1977, *JASA*), while high frequencies ($\kappa a\gg1$) transition to Woodworth (1938) creeping-wave diffraction with rear acoustic shadowing.

   Ignoring the enclosure creates severe cross-band DOA distortion: for a talker at true $\theta=30^\circ$, inverting with the nominal $10\ \mathrm{cm}$ free-field diameter misreads the angle as **$48.6^\circ$** ($+18.6^\circ$ bias) in the low-frequency Rayleigh regime versus **$30.8^\circ$** in the high-frequency creeping-wave regime, smearing broadband peaks.

   Beyond **$|\theta|>41.8^\circ$** at low frequencies (or **$|\theta|>63.4^\circ$** at high frequencies), measured TDOAs overflow the free-field ceiling $2a/c$ completely (see [E03-17](#e03-17)). Practical systems therefore require analytical scattering manifolds or anechoic measurements rather than a fixed "virtual aperture" multiplier.

4. **Microphone count trades diminishing SNR returns against hardware and compute cost**: Under ideal target alignment and i.i.d. sensor self-noise, equal-weight DSB yields linear $\mathrm{WNG}=M$, or $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}M$—**each doubling of sensor count improves white-noise SNR by only about $3.01\ \mathrm{dB}$** ($2\to4$, $4\to8$, and $8\to16$ mics each add $3\ \mathrm{dB}$). Meanwhile, ADC routing grows, spatial covariance storage and updates scale as $O(M^2)$, and dense inversion or eigendecomposition scales as $O(M^3)$.

**Out-of-plane height and numerical conditioning (near-planar sensitivity)**: Connecting Design Rule 2 with §3.1.3, raising one microphone out of a planar array breaks upper/lower mirroring, yet the height $h$ directly governs how strongly timing jitter amplifies into normal-component errors.

Consider four synchronized ideal microphones at $(0,0,0)$, $(0.04,0,0)$, $(0,0.04,0)$, and $(0,0,h)\ \mathrm{m}$, giving baseline matrix $\mathbf G=\operatorname{diag}(0.04,0.04,h)$. Perturbing only the third TDOA by $\Delta\tau_z$ and inverting the linear part of Eq. (3-3) without a unit-norm constraint yields the normal-component shift

$$\begin{aligned}
\hat{\vec u}_{\mathrm{lin}}&=-c\mathbf G^{-1}\hat{\vec\tau},\\
\Delta\vec u_{\mathrm{lin}}
&=\hat{\vec u}_{\mathrm{lin}}-\vec u
=-c\mathbf G^{-1}\Delta\vec\tau,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-5}$$

For true direction $\vec u_+=(0.3,0.4,\sqrt{0.75})^\top$ under a $+1\ \mathrm{\mu s}$ perturbation on the third TDOA, Figure 46 plots error amplification and mirror TDOA separation across $h\in\{0.4,4,40\}\ \mathrm{mm}$:

![Figure 46 Unconstrained linear component sensitivity and mirror TDOA gap in near-planar layouts](../figures_en/fig46_near_planar_sensitivity.png)

Read the left and right log–log panels of Figure 46 together:

- **Subfigure (a) — Log–log slope $-1$ amplification of normal error**: Plotting $|\Delta u_{z,\mathrm{lin}}|=c|\Delta\tau_z|/h$ against height $h$ climbs by $100\times$ from $0.0086$ to $0.8575$ as $h$ shrinks from $40\ \mathrm{mm}$ to $0.4\ \mathrm{mm}$ (with $\kappa_2(\mathbf G)$ rising from $1$ to $100$). Superposed on true $u_z\approx 0.8660$, a $-1\ \mathrm{\mu s}$ perturbation pushes $\hat u_{z,\mathrm{lin}}=1.7235$, exiting $|\hat u_z|\le 1$.
- **Subfigure (b) — Physical mirror TDOA margin**: The physical delay gap $2hu_z/c$ separating upper and lower mirror directions drops along a slope-$+1$ line from $201.99\ \mathrm{\mu s}$ to $2.02\ \mathrm{\mu s}$. Checking 3D array geometry therefore requires verifying minimum out-of-plane baseline and condition number alongside $\operatorname{rank}(\mathbf G)=3$ (complete four-height tables, elevation Jacobian, and unit-sphere constrained solving appear in [Exercise E03-14](#e03-14)).

<a name="sec-3-2-2"></a>

#### 3.2.2 Worked Example 3-3: Numbers for a 6-Microphone Circular Ring

(Beginners who prefer 1D linear-array grating-lobe intuition first may read §3.2.3 and Figure 93 first, then return here for the 2D circular ring.)

A 6-microphone uniform circular ring is a classic tabletop smart-speaker layout. To keep this worked example easy to follow, the **core four steps** below first pin down spacing, aliasing limit, electrical size, and exact beamwidth directly; the **advanced derivations** that follow then supply the dual-lattice sufficiency proof and continuous-ring Bessel $J_0$ analysis.

Taking diameter $D=7.5\ \mathrm{cm}$ (radius $r=3.75\ \mathrm{cm}=0.0375\ \mathrm{m}$) and $c=343\ \mathrm{m/s}$ in free space, work through the four core steps:

1. **Step 1 — Adjacent inter-microphone spacing**: Six elements spaced every $2\pi/6=\pi/3$ ($60^\circ$) form an inscribed regular hexagon. Adjacent sensors and the center form a $60^\circ$ equilateral triangle, so chord length equals radius:

    $$\begin{aligned}
    d&=2r\sin\!\left(\frac{\pi}{6}\right)
    =2\times0.0375\times0.5\\
    &=0.0375\ \mathrm{m}=3.75\ \mathrm{cm}.
    \end{aligned}$$

2. **Step 2 — From conservative adjacent-chord check to exact hexagonal layer-spacing aliasing ceiling**: Applying the sufficient half-wavelength rule $d\le\lambda/2$ to adjacent sensors yields a conservative check $f_{\mathrm{check}}=c/(2d)=343/(2\times0.0375)\approx4573\ \mathrm{Hz}$ ($\approx 4.6\ \mathrm{kHz}$): below $4.6\ \mathrm{kHz}$, no adjacent pair exceeds $\pm\pi$ phase difference, so aliasing cannot occur.

    Under $16\ \mathrm{kHz}$ sampling (Nyquist $8\ \mathrm{kHz}$), however, the ring's exact horizontal alias-free ceiling is **$5.28\ \mathrm{kHz}$** ($d<\lambda/\sqrt{3}\approx0.577\lambda$; theorem in [Tucker, Zhao, Ahmad, and Potter 2022, *IEEE SPL* §V-B](https://doi.org/10.1109/LSP.2022.3224834) and [open-access full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9757818/)). Listing all six vertices at $\alpha_m=m\pi/3$ makes the layout immediate: $(d,0)$, $(\tfrac12 d,+\tfrac{\sqrt{3}}{2}d)$, $(-\tfrac12 d,+\tfrac{\sqrt{3}}{2}d)$, $(-d,0)$, $(-\tfrac12 d,-\tfrac{\sqrt{3}}{2}d)$, and $(\tfrac12 d,-\tfrac{\sqrt{3}}{2}d)$ all fall on **three horizontal lines** $y=-\frac{\sqrt{3}}{2}d$, $y=0$, and $y=+\frac{\sqrt{3}}{2}d$, spaced vertically by **$d_\perp=\frac{\sqrt{3}}{2}d$**.

    Comparing front $\theta=0^\circ$ ($\vec u=[0,1,0]^\top$) against rear $\theta=180^\circ$ ($\vec v=[0,-1,0]^\top$), the difference $\vec u-\vec v=[0,2,0]^\top$ has zero $x$-component, collapsing the ring onto a 3-layer ULA of spacing $d_\perp=\frac{\sqrt{3}}{2}d$ along $y$. Avoiding integer-cycle wrap-around requires this layer spacing to remain strictly below half a wavelength:

    $$\begin{aligned}
    d_\perp=\frac{\sqrt{3}}{2}d<\frac{\lambda}{2}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{\sqrt{3}}\approx0.577\lambda.
    \end{aligned}$$

    With $d=0.0375\ \mathrm{m}$, $f_*=c/(\sqrt{3}d)\approx \mathbf{5280.8\ \mathrm{Hz}}$ ($\approx 5.28\ \mathrm{kHz}$).

    Why does this integer-wavelength rule govern any 3D array? Picture each sensor's complex phase as a clock hand: turning by an integer number of full revolutions ($2\pi k$) lands on the exact same dial position. Requiring $a_m(f,\vec u)=a_m(f,\vec v)$ across baseline $\vec b_m=\vec r_m-\vec r_0$ means the phase difference $\frac{2\pi}{\lambda}\vec b_m^\top(\vec u-\vec v)$ equals $2\pi k_m$ ($k_m\in\mathbb{Z}$); dividing both sides by $2\pi$ yields the general aliasing condition ($\mathbb{Z}$ denotes the integers):

    $$\begin{aligned}
    \frac{\vec b_m^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
    \qquad(m=1,\dots,M-1).
    \end{aligned}\tag{3-6}$$

3. **Step 3 — Aperture-to-wavelength ratio**: With outer diameter $D=2r=7.5\ \mathrm{cm}=0.075\ \mathrm{m}$, compare electrical size at $1\ \mathrm{kHz}$ and $4\ \mathrm{kHz}$:

    - At $1\ \mathrm{kHz}$: $\lambda=0.343\ \mathrm{m}$, giving $D/\lambda=0.075/0.343\approx0.219$—**barely one-fifth of a wavelength**;
    - At $4\ \mathrm{kHz}$: $\lambda=0.08575\ \mathrm{m}$, giving $D/\lambda=0.075/0.08575\approx0.875$—approaching a full wavelength.

4. **Step 4 — Exact equal-weight beamwidth of the circular ring**: The rough scale $\lambda/D$ ($4.57\ \mathrm{rad}$ at $1\ \mathrm{kHz}$, $1.14\ \mathrm{rad}$ at $4\ \mathrm{kHz}$) is only an order-of-magnitude guide—do not apply the ULA formula $0.886\lambda/D$ to a ring. With $\kappa=2\pi f/c$, an arriving wave has phase $\kappa\,\vec r_m^\top\vec u_\theta$ at mic $m$, while steering to $\theta_0$ multiplies by conjugate weight $e^{-\mathrm{j}\kappa\vec r_m^\top\vec u_{\theta_0}}$, leaving residual phase $\psi_m$ (shifting the reference only adds a common phase leaving $|B|$ unchanged). Equal-weight averaging across the 6-element ring (without a 7th center mic) gives

    $$\begin{aligned}
    \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
    \psi_m&=\kappa\,\vec r_m^\top(\vec u_\theta-\vec u_{\theta_0}),\\
    B(f,\theta;\theta_0)
    &=\frac1M\sum_{m=0}^{M-1}e^{\mathrm{j}\psi_m}.
    \end{aligned}\tag{3-7}$$

    At $\theta=\theta_0$, every $\psi_m=0$ so $B=1$. Solving $|B(f,\theta;0^\circ)|^2=1/2$ ($\approx -3.0103\ \mathrm{dB}$) via bisection yields the exact beamwidths below (reproduced in the [Chapter 3 numerical experiment suite](../codes/chapters/ch03/chapter03_experiments.py)):

| Frequency (kHz) | Electrical Size $D/\lambda$ | Exact 6-Mic Ring HPBW (°) | Physical Behavior and Engineering Assessment |
|---:|---:|---:|---|
| $1$ | $0.219$ | $220.23$ | Half-power crossings lie at $\pm110.12^\circ$; mainlobe exceeds a semicircle with weak low-frequency selectivity |
| $4$ | $0.875$ | $47.31$ | Mainlobe narrows to ~47°, providing clear horizontal directional focusing |

Because a circular ring scans all $360^\circ$ of azimuth, doubling the one-sided half-width $110.12^\circ$ at $1\ \mathrm{kHz}$ validly gives $220.23^\circ>180^\circ$—do not confuse this with a ULA restricted to $[-90^\circ,90^\circ]$.

**[★★ Advanced] Why Is $d<\lambda/\sqrt{3}$ Sufficient for *Every* Horizontal Direction Pair? (Dual-Lattice Shortest-Vector Proof)**

Checking $0^\circ$ versus $180^\circ$ proves only **necessity**—could an oblique pair alias at a lower frequency? Set $\vec w=(\vec u-\vec v)/\lambda$ and picture a 2D wavenumber map before computing.

Because any two horizontal unit vectors differ by length at most $2$, every physically reachable $\vec w$ stays inside a disk of radius $2/\lambda$ centered at the origin. Meanwhile, the "aliasing danger points" where all baselines wrap by full cycles form a discrete grid called the **dual (reciprocal) lattice** (cf. [Chapter 2 §2.6.5](02_basics-signal-model.md#sec-2-6-5)). If the closest nonzero danger point sits outside radius $2/\lambda$, the physical disk touches zero danger points and no horizontal pair can alias. Let us compute that shortest distance in three steps:

- **Step 1 — Primitive lattice basis**: Referencing $\vec r_0=(d,0)^\top$, choose primitive hexagonal vectors $\vec v_1=(-\frac12 d,\frac{\sqrt{3}}{2}d)^\top$ and $\vec v_2=(-\frac12 d,-\frac{\sqrt{3}}{2}d)^\top$. Checking all five baselines $\vec b_m=\vec r_m-\vec r_0$ ($m=1,\dots,5$) gives $\vec v_1$, $2\vec v_1+\vec v_2$, $2\vec v_1+2\vec v_2$, $\vec v_1+2\vec v_2$, and $\vec v_2$—every baseline is an integer combination of $\vec v_1,\vec v_2$. Setting $\mathbf V=[\vec v_1,\vec v_2]$, Eq. (3-6) holds iff $\mathbf V^\top\vec w=[k_1,k_2]^\top\in\mathbb{Z}^2$.
- **Step 2 — Dual basis and shortest nonzero dual vector**: Left-multiplying by $(\mathbf V^\top)^{-1}$ and setting $[\vec w_1,\vec w_2]=(\mathbf V^\top)^{-1}$ (enforcing $\vec v_i^\top\vec w_j=\delta_{ij}$) yields $\vec w=k_1\vec w_1+k_2\vec w_2$. Inverting the $2\times2$ matrix $\mathbf V^\top$ directly ($\det\mathbf V^\top=\frac{\sqrt{3}}{2}d^2$):

    $$\begin{aligned}
    (\mathbf V^\top)^{-1}
    &=\begin{bmatrix}
    -\frac{d}{2} & \frac{\sqrt{3}}{2}d\\
    -\frac{d}{2} & -\frac{\sqrt{3}}{2}d
    \end{bmatrix}^{-1}
    =\frac{2}{\sqrt{3}d^2}
    \begin{bmatrix}
    -\frac{\sqrt{3}}{2}d & -\frac{\sqrt{3}}{2}d\\
    \frac{d}{2} & -\frac{d}{2}
    \end{bmatrix}\\
    &=\begin{bmatrix}
    -\frac{1}{d} & -\frac{1}{d}\\
    \frac{1}{\sqrt{3}d} & -\frac{1}{\sqrt{3}d}
    \end{bmatrix},
    \end{aligned}$$

    whose columns give $\vec w_1=(-1/d,+\frac{1}{\sqrt{3}d})^\top$ and $\vec w_2=(-1/d,-\frac{1}{\sqrt{3}d})^\top$ ($\vec v_1^\top\vec w_1=1$, $\vec v_1^\top\vec w_2=0$). Any nonzero integer pair $(k_1,k_2)$ has squared dual-vector norm

    $$\begin{aligned}
    \|k_1\vec w_1+k_2\vec w_2\|_2^2
    &=\left(-\frac{k_1+k_2}{d}\right)^2
    +\left(\frac{k_1-k_2}{\sqrt{3}d}\right)^2\\
    &=\frac{4(k_1^2+k_1k_2+k_2^2)}{3d^2}.
    \end{aligned}$$

    Because any nonzero integer pair obeys $k_1^2+k_1k_2+k_2^2=(k_1+\frac12 k_2)^2+\frac34 k_2^2\ge 1$, the shortest nonzero dual-lattice norm is strictly $\|\vec w\|_{\min}=\frac{2}{\sqrt{3}d}$.

- **Step 3 — Compare physical span against $\|\vec w\|_{\min}$**: Any two distinct horizontal unit vectors obey $0<\|\vec u-\vec v\|_2\le 2$, so

    $$\begin{aligned}
    \|\vec w\|_2&=\frac{\|\vec u-\vec v\|_2}{\lambda}
    \le\frac{2}{\lambda}<\frac{2}{\sqrt{3}d}
    =\|\vec w\|_{\min}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{\sqrt{3}}.
    \end{aligned}$$

Whenever $d<\lambda/\sqrt{3}$, $\vec w$ cannot reach any nonzero dual-lattice point, proving that Eq. (3-6) has no solution for *any* horizontal pair. At equality $\lambda_*=\sqrt{3}d$, $0^\circ$ and $180^\circ$ alias identically, and [Exercise E03-08](#e03-08) explicitly constructs an $8\ \mathrm{kHz}$ horizontal aliased pair. This criterion governs horizontal narrowband aliasing only; a coplanar ring still retains the rank-$2$ vertical mirror ambiguity of §3.1.3 at all frequencies.

**[★★ Advanced] Continuous-Ring Bessel $J_0$ Approximation, Phase Modes, and How the 7th Center Mic Fills the $J_0=0$ Blind Spot**

For elevation $\phi_{\mathrm{el}}$, substituting $\vec r_m=(r\cos\alpha_m,r\sin\alpha_m,0)^\top$ into Eq. (3-1) gives phase $\kappa r\cos\phi_{\mathrm{el}}\sin(\theta+\alpha_m)$, foreshortening the effective radius to $r_{\mathrm{eff}}=r\cos\phi_{\mathrm{el}}$ and widening horizontal HPBW by $1/\cos\phi_{\mathrm{el}}$. At fixed elevation $\phi_{\mathrm{el}}$ and offset $\Delta\theta=\theta-\theta_0$, the sum-to-product identity turns the residual phase into a single cosine:

$$\sin(\theta+\alpha)-\sin(\theta_0+\alpha)
=2\sin\frac{\Delta\theta}{2}
\cos\!\left(\alpha+\frac{\theta+\theta_0}{2}\right).$$

Taking $M\to\infty$ turns Eq. (3-7) into a circular integral; applying the zeroth-order Bessel integral $\frac{1}{2\pi}\int_0^{2\pi} e^{\mathrm{j}z\cos\varphi}\,\mathrm{d}\varphi=J_0(z)$ ([Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1); Van Trees 2002, Part IV Ch. 4; Rafaely 2019) gives

$$\begin{aligned}
B_{\mathrm{ring}}(\Delta\theta,\phi_{\mathrm{el}})
&=J_0\!\left(2\kappa r\cos\phi_{\mathrm{el}}
\sin\frac{\Delta\theta}{2}\right),\\
\mathrm{HPBW}_{\mathrm{ring}}
&\approx\frac{2x_{\mathrm{hp}}}{\pi}
\frac{\lambda}{D\cos\phi_{\mathrm{el}}}
\approx\frac{0.717\,\lambda}{D\cos\phi_{\mathrm{el}}}
\quad(\mathrm{rad},\; D\cos\phi_{\mathrm{el}}\gg\lambda),
\end{aligned}$$

where $x_{\mathrm{hp}}\approx1.1264$ solves $J_0(x)=1/\sqrt{2}$. Solving $2\kappa r\sin(\Delta\theta/2)=x_{\mathrm{hp}}$ directly at $\phi_{\mathrm{el}}=0$ predicts $220.28^\circ$ at $1\ \mathrm{kHz}$ and $47.31^\circ$ at $4\ \mathrm{kHz}$, matching the discrete 6-mic ring within $0.05^\circ$. Meanwhile, the first sidelobe of $J_0$ sits at $|J_0(3.8317)|\approx0.4028$ (**$-7.90\ \mathrm{dB}$**), noticeably higher than a ULA's $-13.26\ \mathrm{dB}$ because every element clusters along the rim.

Expanding a horizontal plane wave's circular phase kernel $e^{\mathrm{j}\kappa r\cos\varphi}$ as a Fourier series in angle $\varphi$ gives the **Jacobi–Anger expansion** ([Appendix C §18.6.1 Eq. (18-18)](18_appendix-advanced-math.md#sec-18-6-1)):

$$e^{\mathrm{j}\kappa r\cos\varphi}
=\sum_{n=-\infty}^{\infty}\mathrm{j}^n\,J_n(\kappa r)\,e^{\mathrm{j}n\varphi}.$$

Each $e^{\mathrm{j}n\varphi}$ is the $n$-th azimuthal **phase mode**, weighted radially by $J_n(\kappa r)$. Because an open ring samples only the incident wave, standing-wave nulls appear wherever $J_n(\kappa r)=0$—for the zeroth omnidirectional mode ($n=0$), $J_0(2.4048)=0$ hits **$f_0=2.4048\,c/(2\pi r)\approx3.50\ \mathrm{kHz}$** at $r=3.75\ \mathrm{cm}$. Sampling with $M=6$ elements leaves only a tiny mode-$\pm6$ aliasing ripple bounded by $2|J_6(2.4048)|\approx\mathbf{0.0068}$, so equalizing mode $0$ from the outer ring alone blows up self-noise by over $100\times$.

**How does Figure 8(e)'s 7th center microphone cure this $J_0=0$ blind spot?** Sitting at radius $r_{\mathrm{center}}=0$, its zeroth-mode radial weight is $J_0(\kappa\cdot 0)=J_0(0)=1$ at every frequency, so it never suffers a standing-wave zero. Combining it with the outer ring lifts the omnidirectional response well away from zero—even equal-weight averaging across $6+1$ mics stays above $1/7$ right at $3.50\ \mathrm{kHz}$—eliminating the $100\times$ noise blow-up. Keep the scope distinct: the center mic fixes the $3.50\ \mathrm{kHz}$ **zeroth-mode standing-wave null**, but does not break the $8\ \mathrm{kHz}$ horizontal aliasing pair ([Exercise E03-08](#e03-08)).

**Multi-frequency disambiguation above $5.28\ \mathrm{kHz}$ (Figure 47)**: Above $5.28\ \mathrm{kHz}$, practical systems score broadband DOA jointly across multiple frequencies or guide high-frequency beamformer weights with low-frequency DOA estimates.

Multi-frequency scoring relies on one algebraic step: **a talker's raw source complex amplitude varies arbitrarily and is unknown across frequency bins**. At each bin, we therefore eliminate the unknown common scalar $\beta$ by least-squares projection and compare only the normalized spatial coherence $\rho_f$ and normalized residual $\epsilon_f$ between true steering vector $\vec a_t$ and candidate $\vec a_c$ (both nonzero):

$$\begin{aligned}
\hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}
\|\vec a_t-\beta\vec a_c\|_2^2
=\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
\rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
\epsilon_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}
{\|\vec a_t\|_2^2}=1-\rho_f^2.
\end{aligned}\tag{3-8}$$

Geometrically, $\hat\beta\vec a_c$ is the orthogonal projection of observed steering vector $\vec a_t$ onto the 1D complex line spanned by candidate $\vec a_c$, making residual $\vec a_t-\hat\beta\vec a_c$ perpendicular to $\vec a_c$. Dividing the complex Pythagorean relation $\|\vec a_t\|_2^2=\|\hat\beta\vec a_c\|_2^2+\|\vec a_t-\hat\beta\vec a_c\|_2^2$ by $\|\vec a_t\|_2^2$ gives projection fraction $\rho_f^2$ and residual fraction $\epsilon_f=1-\rho_f^2$. Figure 47 illustrates this mechanism on our 6-microphone circular ring:

![Figure 47 Multi-frequency relative manifold comparison on a 6-microphone circular ring](../figures_en/fig47_hexagon_multifrequency.png)

Read Figure 47 in two steps:

- **Subfigure (a) — Horizontal geometry and aliased direction pair**: Plots the six ring sensors alongside true direction $\vec u$ ($\approx 48.69^\circ$) and spurious direction $\vec v$ ($\approx 131.31^\circ$) symmetric across $+x$, whose baseline path-difference projections are integer multiples of the $8\ \mathrm{kHz}$ wavelength.
- **Subfigure (b) — Dual-frequency normalized spatial coherence scan**: Scanning candidate azimuths $0^\circ$–$180^\circ$ plots $\rho_f^2$ from Eq. (3-8). The dashed $8\ \mathrm{kHz}$ curve hits $1$ at both $\vec u$ and $\vec v$ (exact single-frequency aliasing), while the solid $4\ \mathrm{kHz}$ curve suppresses $\vec v$ to $1/9\approx0.111$ (normalized residual $\epsilon_f=8/9$), cleanly breaking the $8\ \mathrm{kHz}$ ambiguity.

The complete 6-channel hand check, synthetic dual-tone WAV verification, and an octave-spaced ULA counterexample ($2\ \mathrm{kHz}$ and $4\ \mathrm{kHz}$ remaining jointly aliased) appear in [Exercise E03-15](#e03-15)—reminding us that broadband disambiguation depends on whether the frequency set breaks common integer-cycle periods rather than merely counting bins.

<a name="sec-3-2-3"></a>

#### 3.2.3 Worked Example 3-4: ULA Mainlobe Width Calculation

Next, let us test Chapter 2's narrow-mainlobe approximation on a compact 4-microphone ULA. First specialize Eq. (3-7) to a ULA along $+x$ with $\vec r_m=(md,0,0)^\top$ ($m=0,\dots,M-1$): each element phase is $\psi_m=m\psi$, where $\psi=\kappa d(\sin\theta-\sin\theta_0)=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$. Summing the finite geometric series with ratio $e^{\mathrm{j}\psi}$ and factoring out the half-angle phase ([Chapter 0 §0.2.2 Eq. (0-9)](00_math-foundations.md#sec-0-2-2)) gives

$$\begin{aligned}
\sum_{m=0}^{M-1}e^{\mathrm{j}m\psi}
&=\frac{1-e^{\mathrm{j}M\psi}}{1-e^{\mathrm{j}\psi}}\\
&=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{\sin(\psi/2)},\\
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\qquad(\psi\neq2k\pi).
\end{aligned}$$

Now take $M=4$, $d=3\ \mathrm{cm}=0.03\ \mathrm{m}$, and equal-weight DSB steered to broadside $\theta_0=0^\circ$. Physical end-to-end span is $(M-1)d=9\ \mathrm{cm}$, while Eq. (2-11) at broadside ($\cos 0^\circ=1$, in radians) gives

$$\mathrm{HPBW}\approx\frac{0.886\,\lambda}{Md}.\tag{3-9}$$

Notice the Dirichlet-kernel scale $Md=12\ \mathrm{cm}$ in the denominator is larger than the $9\ \mathrm{cm}$ physical span. Evaluating at $1\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$:

- **At $1\ \mathrm{kHz}$ (approximation breaks down)**: Here $\lambda=0.343\ \mathrm{m}$. Plugging blindly into Eq. (3-9) yields $0.886\times0.343/0.12\approx2.532\ \mathrm{rad}\approx145.1^\circ$, which is **not** the true HPBW. At endfire $\theta=90^\circ$, adjacent phase shift is $\psi=2\pi d/\lambda=0.06\pi/0.343\approx0.5495\ \mathrm{rad}$; substituting into the exact Dirichlet kernel above gives

    $$\begin{aligned}
    \bigl|B(90^\circ)\bigr|
    &=\left|\frac{\sin(4\times0.5495/2)}
    {4\sin(0.5495/2)}\right|\\
    &\approx0.8208,
    \end{aligned}$$

    or $20\log_{10}0.82077\approx-1.72\ \mathrm{dB}$, strictly above the $-3.01\ \mathrm{dB}$ threshold. Across the entire visible span $[-90^\circ,90^\circ]$, **no half-power crossing exists**; software must report "no crossing" instead of fabricating $145.1^\circ$ or $180^\circ$.

- **At $8\ \mathrm{kHz}$ (valid narrow-mainlobe regime, check grating lobes simultaneously)**: Here $\lambda=0.042875\ \mathrm{m}$ ($\approx 4.29\ \mathrm{cm}$), and Eq. (3-9) estimates

    $$\begin{aligned}
    \mathrm{HPBW}&\approx\frac{0.886\times0.042875}{0.12}\\
    &\approx0.3166\ \mathrm{rad}\approx18.14^\circ.
    \end{aligned}$$

    Bisection on the exact array factor gives **$18.73^\circ$** (within $3.2\%$). Still, we must check spatial aliasing separately: from $d(\sin\theta-\sin\theta_0)=n\lambda$ ($n\ne0$, [Chapter 2 §2.6.5](02_basics-signal-model.md#sec-2-6-5)), keeping $|\psi|<2\pi$ across scan sector $|\theta_0|\le\theta_{\max}$ against all visible angles $\theta\in[-90^\circ,90^\circ]$ requires

    $$|\sin\theta-\sin\theta_0|\le 1+|\sin\theta_{\max}|<\frac{\lambda}{d}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{1+|\sin\theta_{\max}|}.$$

    At broadside ($\theta_{\max}=0^\circ$) the limit relaxes to $d/\lambda<1$, so $d/\lambda=0.03/0.042875\approx0.700$ produces no grating lobe at $\theta_0=0^\circ$ ($\sin\theta=\pm1.429$ lies outside $[-1,1]$). Widening scan range to $\theta_{\max}=60^\circ$ tightens the bound to $1/(1+\sin 60^\circ)\approx0.536<0.700$: steering to $\theta_0=60^\circ$ creates an equal-height $0\ \mathrm{dB}$ grating lobe at $\sin\theta=\sin 60^\circ-1.429\approx-0.563$ ($\theta\approx-34.27^\circ$). Full endfire scan ($\theta_{\max}=90^\circ$) recovers $d<\lambda/2$ (reproduced in the [Chapter 3 numerical experiment suite](../codes/chapters/ch03/chapter03_experiments.py)). High-frequency mainlobe sharpness and full-field alias protection must always be verified separately.

Placing 1D uniform spatial sampling directly beside undergraduate time-domain Nyquist sampling makes grating lobes immediately transparent:

| Comparison Axis | Uniform Time-Domain Sampling | Uniform 1D Spatial Sampling (ULA) |
|---|---|---|
| **Sampling Interval** | Sampling period $T_s = 1/f_s$ | Element spacing $d$ |
| **Bandwidth / Wavenumber Support** | Frequency $f\in[-f_{\max},\,f_{\max}]$ | Axial wavenumber $k_x=\kappa\sin\theta\in[-\kappa,\,\kappa]$ |
| **Nyquist Alias-Free Condition** | $f_s\ge 2f_{\max}$ | $d<\lambda/2$ (spatial rate $2\pi/d>2\kappa$) |
| **Undersampling Artifact** | Spectral aliasing (false low frequencies) | Spatial grating lobes (false mainlobes) |

![Figure 93 Spatial aliasing mechanism and ULA grating-lobe map](../figures_en/fig93_spatial_aliasing_grating.png)

Figure 93 visualizes both the wavefront mechanism and the broadband grating-lobe map of a ULA:

- **Subfigure (a) — Wavefront coincidence mechanism at $d=\lambda$**: When four ULA sensors (labeled $m_1\text{--}m_4$ in 1-based notation, matching zero-based Mic $0\text{--}3$ here) are spaced by one full wavelength, a $0^\circ$ broadside wave (blue horizontal wavefronts propagating top-to-bottom) hits all sensors in phase; meanwhile, a $+90^\circ$ endfire wave (red-brown vertical wavefronts arriving from $+x$ and propagating right-to-left $\leftarrow$ across $m_4\text{--}m_1$) advances by one full cycle ($2\pi\ \mathrm{rad}$) per spacing. Both directions produce identical sensor phases, creating a full-height spurious grating lobe.
- **Subfigure (b) — Broadband beampattern of an 8-mic ULA ($d=5\ \mathrm{cm}$, steered to $\theta_0=45^\circ$)**: Horizontal axis is arrival azimuth ($-90^\circ\text{--}+90^\circ$), vertical axis is frequency ($0.5\text{--}8\ \mathrm{kHz}$), and color encodes response ($\mathrm{dB}$). Below the dashed red full-field limit $f_{\mathrm{alias}}=c/(2d)=3.43\ \mathrm{kHz}$, only the true mainlobe at $+45^\circ$ appears. Once frequency crosses the $\theta_0=45^\circ$ onset $c/[d(1+\sin 45^\circ)]\approx 4.02\ \mathrm{kHz}$, the dotted orange $0\ \mathrm{dB}$ grating lobe enters from $-90^\circ$ and sweeps toward broadside (reaching $\approx -8.65^\circ$ at $8\ \mathrm{kHz}$).

**Hands-on grating-lobe experiment**: Open the [online 4-Mic Beamforming Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) (or the [local interactive lab](../assets/readme/lab/array-lab.html), adding `?lang=en` when served locally), steer off broadside, and drag the spacing $d$ and frequency $f$ sliders past $d=\lambda/2$ to watch a full-height $0\ \mathrm{dB}$ grating lobe emerge from endfire and sweep inward.

![Figure 9 Microphone count, ideal white noise gain, and multichannel data scale](../figures_en/fig09_tradeoffs.png)

Figure 9 plots the SNR benefit and data-structure growth of Design Rule 4 side by side:

- **Subfigure (a) — Logarithmic growth of ideal WNG with $M$**: Plotting $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}M$ ($\mathrm{dB}$) for equal-weight DSB under exact alignment and i.i.d. sensor noise shows steep early gains ($3\ \mathrm{dB}$ at 2 mics, $6\ \mathrm{dB}$ at 4 mics) followed by flattening—illustrating the "$3\ \mathrm{dB}$ per doubling" law.
- **Subfigure (b) — Scaling of multichannel data structures**: Plotting on a base-$2$ log axis contrasts raw channels $M$ (linear), unordered sensor pairs $M(M-1)/2$ used by GCC-PHAT (quadratic), and full $M^2$ covariance entries for adaptive beamformers and subspace methods (with $O(M^3)$ compute for dense inversion or eigendecomposition).

<a name="sec-3-2-4"></a>

#### 3.2.4 Step-by-Step Checklist for Array Geometry Selection

When translating these four rules into a hardware kickoff, follow this five-step checklist instead of fixing an industrial housing first and asking algorithms to overcome physical deficits:

1. **Fix operating band and angular coverage**: Specify $[f_{\min},f_{\max}]$ and field of view first—1D single-sided coverage fits a linear array, $360^\circ$ horizontal fits a planar UCA, and full $4\pi$ or vertical elevation requires a non-coplanar 3D or spherical array.
2. **Lock alias-free spacing ceiling $d_{\max}$ from $f_{\max}$**: Use $d_{\max}=c/(2f_{\max})$ for a ULA and $d_{\max}=c/(\sqrt{3}f_{\max})$ for a 6-mic circular ring. At $f_{\max}=4\ \mathrm{kHz}$ ($c=343\ \mathrm{m/s}$), a ULA allows at most $4.29\ \mathrm{cm}$ and a 6-mic ring up to $4.95\ \mathrm{cm}$; wider bands can use §3.3.3 harmonic nested subarrays or multi-frequency localization.
3. **Verify low-frequency directivity from $f_{\min}$ and enclosure envelope $D_{\max}$**: Estimate minimum aperture from $\mathrm{HPBW}\sim\lambda_{\max}/D$ ($\lambda_{\max}=c/f_{\min}$) and verify via Eq. (3-7). When $D_{\max}\ll\lambda_{\max}$ (earbuds, glasses), conventional DSB is nearly omnidirectional, calling for differential ([§5.3](05_beamforming.md#sec-5-3)) or superdirective arrays with tighter channel tolerances.
4. **Balance $M$, WNG, degrees of freedom, and compute**: Weigh target white-noise gain $10\log_{10}M$, simultaneous interferer count (capped at $M-1$), and $O(M^2)\text{--}O(M^3)$ covariance compute and routing cost.
5. **Cross-check scattering, boundary reflections, and tolerances**: Audit near-planar height conditioning (Figure 46 and [E03-14](#e03-14)), rigid-chassis scattering ([E03-17](#e03-17)), tabletop reflections and acoustic-port resonances (§3.4.2), plus high-frequency coordinate and low-frequency port-seal tolerances (§3.4.4)—substituting anechoic measured manifolds whenever free-field models deviate past spec.

**Spherical Arrays: Why Open Spheres Have Nulls While Rigid Spheres Do Not**

When a product requires full $4\pi$-steradian coverage (such as the 32-microphone sphere in Figure 8(f)), designers face a basic mechanical choice: suspend capsules on a thin wireframe as an acoustically transparent **open sphere**, or flush-mount them on a solid **rigid sphere**. Under our unified spherical-harmonic order $l=0,1,2,\dots$ (radius $R$), their radial mode gains $b_l(\kappa R)$ behave very differently:

$$\begin{aligned}
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l\,j_l(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

Here the prime in $h_l^{(2)\prime}(x)=\mathrm{d}h_l^{(2)}(x)/\mathrm{d}x$ denotes the first derivative of the spherical Hankel function of the second kind with respect to dimensionless argument $x=\kappa R$, coming directly from the zero-radial-velocity boundary condition on a rigid shell.

Why does an open sphere develop blind frequencies? Because it samples only the free-field incident wave, its $l$-th mode weight is proportional to spherical Bessel function $j_l(\kappa R)$. For the zeroth omnidirectional mode $j_0(\kappa R)=\sin(\kappa R)/(\kappa R)$, whenever diameter $D=2R$ equals one wavelength $\lambda$ ($\kappa R=\pi$), surface pressures cancel identically into a standing-wave null $j_0(\pi)=0$—at $R=4.2\ \mathrm{cm}$, $f=c/(2R)\approx4.08\ \mathrm{kHz}$ wipes out the $l=0$ mode and causes direct radial inversion to blow up sensor noise.

Why does a rigid sphere remove every null? Its hard surface enforces zero normal particle velocity ($\left.\partial p_{\mathrm{tot}}/\partial r\right|_{r=R}=0$), exciting an outgoing scattered wave (described by $h_l^{(2)}$) in phase quadrature with the incident standing wave.

By the spherical Bessel–Hankel Wronskian identity ([Appendix C §18.6.2 Eq. (18-20)](18_appendix-advanced-math.md#sec-18-6-2)), the zeros of the incident and scattered components never coincide, guaranteeing $|b_l^{\mathrm{rigid}}(\kappa R)|>0$ at all $f>0$. Even at $\kappa R=\pi$ where the open sphere hits zero, the rigid sphere retains $|b_0^{\mathrm{rigid}}(\pi)|/(4\pi)=1/\sqrt{\pi^2+1}\approx0.303$ (visualized in [Appendix C §18.6.3 Figure 89(b)](18_appendix-advanced-math.md#sec-18-6-3)).

Commercial spherical arrays (such as the Eigenmike) therefore mount capsules on rigid spheres; full spherical-harmonic beamforming, modal aliasing ($\kappa R>N$), and Tikhonov radial equalization are developed in [Chapter 5 §5.8](05_beamforming.md#sec-5-8) and [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2).

With fixed sensor count $M$, since stretching a uniform spacing past half a wavelength invites grating lobes, can we arrange those same few sensors to enlarge total aperture without triggering periodic grating lobes? That leads directly to sparse arrays and difference coarrays next.

<a name="sec-3-3"></a>

### 3.3 Sparse Arrays and Difference Coarrays

<a name="sec-3-3-1"></a>

#### 3.3.1 The Coarray Concept: From Sensor Positions to Pairwise Lags

Recall the dilemma of a ULA: with $M=6$ sensors and alias-free spacing $d=\lambda/2$, placing them on $\{0,1,2,3,4,5\}\,(\lambda/2)$ caps physical span at $5\,(\lambda/2)$. Meanwhile, a ULA has heavy baseline redundancy—lag $1$ is measured $5$ times ($1-0,\dots,5-4$), lag $2$ is measured $4$ times, and baselines beyond $5$ are never sampled at all.

A **sparse array** works like a **missing-tick ruler**: an ordinary ruler needs $12$ marks to measure every integer length from $1$ to $11$, yet placing just $6$ marks at $\{0,1,2,3,7,11\}$ lets pairwise tick differences ($7-3=4$, $7-2=5$, $11-3=8$, $11-0=11$) measure every integer distance from $1$ through $11$ without gaps.

Sparse microphone layouts likewise relocate redundant elements farther out to sample short and long baselines with fewer physical sensors. Early 1D–3D designs appear in [Pumphrey (1993, *JASA*)](https://doi.org/10.1121/1.406821), and continuous planar sparse designs in [Yan et al. (2016, *IET MAP*)](https://doi.org/10.1049/iet-map.2015.0775). Here we focus on the classic **half-wavelength integer-grid sparse linear array**, populating a subset of integer ticks of unit $d_0=\lambda/2$.

Why do second-order spatial statistics depend on *pairwise position differences* rather than absolute positions? For a plane wave from $\vec u$, channel $i$ carries phase $e^{\mathrm{j}\kappa\vec r_i^\top\vec u}$ and channel $j$ carries $e^{\mathrm{j}\kappa\vec r_j^\top\vec u}$. Forming covariance entry $R_{ij}=\mathbb{E}[X_i X_j^*]$ conjugates channel $j$, flipping the sign in its exponent to produce a **position difference**:

$$\begin{aligned}
&e^{\mathrm{j}\kappa \vec r_i^\top\vec u}
\cdot\bigl(e^{\mathrm{j}\kappa \vec r_j^\top\vec u}\bigr)^*\\
&\qquad= e^{\mathrm{j}\kappa (\vec r_i-\vec r_j)^\top\vec u}.
\end{aligned}$$

This subtraction in the exponent is the core of coarray theory: cross-correlation phases for stationary uncorrelated sources depend only on ordered pair differences $\vec r_i-\vec r_j$. Collecting and deduplicating integer differences $p_i-p_j$ across all $M\times M$ ordered pairs (including self-pairs $i=j$) defines the **difference coarray**.

Compare two 6-microphone layouts in $\lambda/2$ units (see Figure 10 below):

- **6-microphone ULA** $\{0,1,2,3,4,5\}$: pairwise differences yield only $\{0,\pm1,\pm2,\pm3,\pm4,\pm5\}$—**$11$** contiguous signed lags;
- **6-microphone nested array** $\{0,1,2,3,7,11\}$: following Pal and Vaidyanathan (2010) with $(N_1,N_2)=(3,3)$, inner dense subarray $\{0,1,2\}$ (stride $1$) and outer sparse subarray $\{3,7,11\}$ (stride $N_1+1=4$) fill $\{0,\pm1,\dots,\pm11\}$ with zero gaps—**$23$** contiguous signed lags.

**General algebraic constructions and DOF formulas (MRA, two-level nested, and coprime arrays)**: Historically, [Moffet (1968, *IEEE TAP*)](https://doi.org/10.1109/TAP.1968.1139138) introduced **Minimum Redundancy Arrays (MRAs)**—for $M=6$, $\{0,1,2,6,10,13\}$ covers $[-13,13]$ ($27$ contiguous lags, virtual ULA dimension $14$), though general $M$ requires combinatorial search.

Structured sparse arrays by Pal and Vaidyanathan provide closed-form contiguous half-spans $L$ covering $2L+1$ hole-free lags $[-L,L]$; after spatial smoothing into an $(L+1)\times(L+1)$ PSD virtual covariance (detailed in §3.3.2 and [E03-07](#e03-07)), subspace algorithms can resolve up to $L$ uncorrelated sources. First define the two integer parameter pairs: for a two-level nested array, $N_1,N_2\ge1$ are the sensor counts of the inner dense and outer sparse subarrays; for a coprime array, $M_1,M_2$ are coprime integers satisfying $\gcd(M_1,M_2)=1$ and $1<M_1<M_2$ that set the two subarrays' strides and counts:

- **Two-level nested**:

    $$\begin{aligned}
    S_1&=\{0,\dots,N_1-1\},\qquad
    S_2=\{m(N_1+1)-1\}_{m=1}^{N_2},\\
    M&=N_1+N_2,\qquad
    L=N_2(N_1+1)-1.
    \end{aligned}$$

- **Prototype coprime**:

    $$\begin{aligned}
    S_p&=\{mM_2\}_{m=0}^{M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\\
    M&=M_1+M_2-1,\qquad
    L_p=M_1+M_2-1.
    \end{aligned}$$

- **Extended coprime**:

    $$\begin{aligned}
    S_e&=\{mM_2\}_{m=0}^{2M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\\
    M_e&=2M_1+M_2-1,\qquad
    L_e=M_1M_2+M_1-1.
    \end{aligned}$$

Why do $O(M)$ physical sensors in a nested array generate $O(M^2)$ contiguous lags? Picture a **base-$(N_1+1)$ ruler**: subtracting inner fine ticks $p_j=r\in S_1$ from outer coarse ticks $p_i=m(N_1+1)-1\in S_2$ produces $p_i-p_j=(m-1)(N_1+1)+(N_1-r)$, sweeping every nonzero remainder $\{1,\dots,N_1\}$ inside each block of width $N_1+1$, while differences within $S_2$ fill all multiples of $N_1+1$.

Together, $N_1+N_2$ physical ticks populate all $N_2(N_1+1)$ consecutive lags $0\text{--}[N_2(N_1+1)-1]$ without gaps. For even $M$, taking $N_1=N_2=M/2$ maximizes the span at $L=M^2/4+M/2-1=\mathcal{O}(M^2)$—for example, $M=6$ with $N_1=N_2=3$ gives $\{0,1,2\}\cup\{3,7,11\}$, $L=11$, and virtual dimension $L+1=12$.

Intuitively, a coprime array ([Vaidyanathan and Pal 2011](https://doi.org/10.1109/TSP.2010.2089682)) works like a **Vernier caliper**: two sparse scales with coprime strides $M_1,M_2$ stagger their ticks so pairwise differences synthesize fine unit-step lags. If the strides share a common factor—for example $M_1=2$ and $M_2=4$—every sensor sits on an even tick and no difference can ever produce an odd lag.

By Bézout's identity, unbounded combinations $nM_1-mM_2$ reach every integer whenever $\gcd(M_1,M_2)=1$. Within the prototype bounds $0\le m<M_1$ and $0\le n<M_2$, however, solving $nM_1-mM_2=M_1+M_2$ gives $(n-1)M_1=(m+1)M_2$, which by coprimality forces $m=M_1-1,n=M_2+1$ (and reversing signs forces $m=M_1+1$)—just out of range.

Consequently, the prototype's first lag hole appears at $\pm(M_1+M_2)$, leaving $L_p=M_1+M_2-1=\mathcal{O}(M)$ (Figure 10's $(3,4)$ prototype $\{0,3,4,6,8,9\}$ covers $[-6,6]$ with holes at $\pm7$). Doubling the first subarray to $2M_1$ sensors extends the hole-free segment to $L_e=M_1M_2+M_1-1=\mathcal{O}(M_1M_2)$: for $(3,4)$ with 9 sensors, the extended subarrays $\{0,4,8,12,16,20\}$ and $\{0,3,6,9\}$ plug the missing lag $7$ via $16-9=7$, spanning $[-14,14]$ for a $15\times15$ virtual matrix.

When studying coarrays, keep three physical distinctions clear:

1. **Virtual lag count is not independent physical channels**: Those $23$ lags come from reorganizing $6\times6=36$ covariance entries rather than recording $23$ independent waveforms. One-sided contiguous lags $0,\dots,L$ build an $(L+1)\times(L+1)$ virtual covariance ($6\times6$ for ULA, $12\times12$ for nested). With uncorrelated sources and ample snapshots, subspace methods leverage this $12\times12$ matrix to exceed the physical $M-1=5$ source limit, yet resolvable sources never equal the two-sided lag count $23$.
2. **Distinguish physical aperture, two-sided lag span, and virtual ULA aperture**: The array $\{0,1,2,3,7,11\}$ spans $L=11$ in $\lambda/2$ units. Its signed lags run from $-11$ to $+11$, spanning $2L=22$. The reconstructed 12-element virtual ULA still spans $L=11$. Contiguous lags give direction-finding algorithms access to virtual-ULA second-order statistics. Evaluate the sidelobes of a direct physical-array beam separately.
3. **Compare conventional beamforming at equal physical aperture**: Comparing span-$5$ ULA against span-$11$ nested array mixes different apertures. Fixing total physical span at $0.11\ \mathrm{m}$ for $6$ mics at $4\ \mathrm{kHz}$ broadside equal-weight DSB (weight $1/6$, i.i.d. noise), Eq. (3-7) yields (reproduced in the [Chapter 3 numerical experiment suite](../codes/chapters/ch03/chapter03_experiments.py)):

| Equal-Aperture 6-Mic Layout ($x$-coordinates in $\mathrm{m}$) | Exact HPBW (°) | Linear WNG | $\mathrm{WNG}_{\mathrm{dB}}$ (dB) |
|---|---:|---:|---:|
| Uniformly spaced ULA: $0, 0.022, 0.044, 0.066, 0.088, 0.11$ | $33.867$ | $6$ | $7.782$ |
| Nested sparse array: $0, 0.01, 0.02, 0.03, 0.07, 0.11$ | $33.869$ | $6$ | $7.782$ |

At a matched aperture of $0.11\ \mathrm{m}$, equal-weight DSB gives both layouts a beamwidth of about $33.87^\circ$ and the same WNG. With the nested array's wide outer gaps, its peak sidelobe reaches $-5.60\ \mathrm{dB}$ at $\pm61.9^\circ$, compared with $-12.43\ \mathrm{dB}$ for the ULA.

The nested array's $1\ \mathrm{cm}$ short baseline helps distinguish directions at the example frequency of $4\ \mathrm{kHz}$. All baselines are integer multiples of $1\ \mathrm{cm}$. At $f=c/(2\times0.01)=17.15\ \mathrm{kHz}$, the two endfire directions therefore have identical normalized steering vectors. Localization from virtual lags shares this physical ambiguity.

![Figure 10 Sparse arrays and difference coarrays](../figures_en/fig10_sparse_array.png)

Comparing the left and right panels of Figure 10 displays physical positions versus signed difference lags across three 6-mic linear layouts (in $\lambda/2$ units):

- **Top row — Uniform linear array $\{0,1,2,3,4,5\}$**: Six adjacent elements span only $-5$ to $+5$ ($11$ contiguous lags);
- **Middle row — Nested array $\{0,1,2,3,7,11\}$**: The same 6 elements fill $-11$ to $+11$ ($23$ contiguous lags) with no holes, supporting a $12\times12$ virtual covariance;
- **Bottom row — Coprime array $\{0,3,4,6,8,9\}$**: The union of coprime subarrays spans $-9$ to $+9$ ($17$ distinct lags) but leaves $\pm7$ empty (**coarray holes**). Without matrix completion, the hole-free central segment is $-6$ to $+6$ ($13$ lags), yielding a $7\times7$ virtual matrix (checked in [E03-11](#e03-11)).

<a name="sec-3-3-2"></a>

#### 3.3.2 How the Physical Covariance Produces Virtual Lags [★★★ Specialized]

> **[★★★ Specialized]** The virtual-covariance reconstruction, Khatri–Rao vectorization, and Exercise [E03-07](#e03-07) in this subsection prepare for subspace super-resolution in [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6), drawing on Stage 3 tools in [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3). Beginners may skip this subsection on a first pass after finishing §3.3.1 and Figure 10, continuing directly to §3.3.3 and §3.4, and return when studying subspace DOA.

Let us write out step by step how virtual uniform-array statistics arise from physical covariances. At one frequency bin, assume $K$ zero-mean, **pairwise uncorrelated** far-field sources (reference powers $P_k>0$, directions $\vec u_k$), matched ideal channels, and additive white noise of variance $\sigma_v^2$ uncorrelated with all sources. With $\vec b_{ij}=\vec r_i-\vec r_j$ and $\kappa=2\pi f/c$, population covariance entries $R_{ij}=\mathbb{E}[X_i X_j^*]$ and finite-sample equal-lag averages $\hat r[\ell]$ are

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa\vec b_{ij}^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{N_\ell}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}.
\end{aligned}\tag{3-10}$$

Here $\delta_{ij}=1$ for $i=j$ and $0$ otherwise; integer $p_i$ is the half-wavelength grid tick ($x_i=p_i\lambda/2$, so $\kappa x_i=\pi p_i$), and $N_\ell$ is the multiplicity of lag $\ell$ ([E03-01](#e03-01) confirms multiplicities sum to $M^2$).

Vectorizing $\mathbf R_{xx}=\mathbf A\operatorname{diag}(\vec p)\mathbf A^H+\sigma_v^2\mathbf I_M$ column-by-column into an $M^2$-length vector rewrites Eq. (3-10) as the **Khatri–Rao virtual-aperture equation** (derived in [Appendix C §18.3.3 Eq. (18-7)](18_appendix-advanced-math.md#sec-18-3-3)):

$$\operatorname{vec}(\mathbf R_{xx})
=(\mathbf A^*\diamond\mathbf A)\vec p
+\sigma_v^2\operatorname{vec}(\mathbf I_M).$$

Here $\mathbf A=[\vec a_1,\dots,\vec a_K]\in\mathbb{C}^{M\times K}$ is the physical steering matrix, $\mathbf A^*\diamond\mathbf A\in\mathbb{C}^{M^2\times K}$ is the column-wise Khatri–Rao product, $\vec p=[P_1,\dots,P_K]^\top\in\mathbb{R}^K$ collects source powers, and $\operatorname{vec}(\mathbf R_{xx})\in\mathbb{C}^{M^2}$, $\operatorname{vec}(\mathbf I_M)\in\mathbb{R}^{M^2}$ are column-stacked vectors. Column $k$ becomes $\vec a_k^*\otimes\vec a_k$, whose entries $a_{j,k}^*a_{i,k}=e^{\mathrm{j}\kappa(x_i-x_j)\sin\theta_k}$ act as a single-snapshot observation on virtual sensors placed at all differences $x_i-x_j$ driven by positive real power vector $\vec p$.

Inspecting line 1: white noise $\sigma_v^2$ sits solely on zero lag $\ell=0$, while every source term depends only on $\ell=p_i-p_j$. Averaging sample covariance entries with $p_i-p_j=\ell$ therefore estimates the virtual lag sequence $\hat r[\ell]$.

Keep two boundaries in mind: distinct pairs often share a microphone and snapshot window, so errors are correlated and variance does not simply shrink as $1/N_\ell$; furthermore, coherent sources introduce cross-terms $e^{\mathrm{j}\pi(p_i\sin\theta_1-p_j\sin\theta_2)}$ that depend on $p_i$ and $p_j$ separately, breaking equal-lag equality ([E03-07](#e03-07)).

To see how a **small physical covariance $\mathbf R_{xx}$ builds a larger virtual Toeplitz matrix $\mathbf T$**, work through a 3-physical-to-4-virtual hand example:

- **Setup**: Three physical sensors sit at half-wavelength ticks $\{p_0,p_1,p_2\}=\{0,1,3\}$ (tick $2$ vacant). Two unit-power ($P_1=P_2=1$) uncorrelated sources arrive from $\theta_1=0^\circ$ ($\sin 0^\circ=0$) and $\theta_2=+30^\circ$ ($\sin 30^\circ=1/2$), with i.i.d. white noise $\sigma_v^2=0.1$.
- **Step 1 — Physical steering vectors and $3\times3$ covariance $\mathbf R_{xx}$**: With $a_m(\theta)=e^{\mathrm{j}\pi p_m\sin\theta}$ on $\{0,1,3\}$:

    - $\theta_1=0^\circ$: $\vec a(0^\circ)=[1,\,1,\,1]^\top$;
    - $\theta_2=30^\circ$: phases $0,\pi/2,3\pi/2$ give $\vec a(30^\circ)=[1,\,\mathrm{j},\,-\mathrm{j}]^\top$.

    Summing outer products plus $0.1\mathbf I_3$ gives (rows/columns indexed by $0,1,3$):

    $$\begin{aligned}
    \mathbf R_{xx}
    &=\vec a(0^\circ)\vec a(0^\circ)^H+\vec a(30^\circ)\vec a(30^\circ)^H+0.1\mathbf I_3\\
    &=\begin{bmatrix}1&1&1\\1&1&1\\1&1&1\end{bmatrix}\\
    &\quad +\begin{bmatrix}
    1&-\mathrm{j}&\mathrm{j}\\
    \mathrm{j}&1&-1\\
    -\mathrm{j}&-1&1
    \end{bmatrix}
    +0.1\mathbf I_3\\
    &=\begin{bmatrix}
    2.1 & 1-\mathrm{j} & 1+\mathrm{j}\\
    1+\mathrm{j} & 2.1 & 0\\
    1-\mathrm{j} & 0 & 2.1
    \end{bmatrix}.
    \end{aligned}$$

- **Step 2 — Extract contiguous lags $r[-3]\text{--}r[+3]$ via $\ell=p_i-p_j$** (in code, always compute **row position minus column position** when reading $\hat R_{ij}$: for $\ell=+1=p_1-p_0$, read `R[1, 0]` rather than `R[0, 1]`, or every lag conjugates and flips all estimated DOA signs):

    - $\ell=0$ (diagonals): $r[0]=2.1$;
    - $\ell=+1$ ($p_1-p_0=1$, entry $R_{10}$): $r[1]=1+\mathrm{j}$;
    - $\ell=+2$ ($p_2-p_1=2$, entry $R_{21}$): $r[2]=0$;
    - $\ell=+3$ ($p_2-p_0=3$, entry $R_{20}$): $r[3]=1-\mathrm{j}$;
    - Negative lags by conjugation $r[-\ell]=r[\ell]^*$: $r[-1]=1-\mathrm{j}$, $r[-2]=0$, $r[-3]=1+\mathrm{j}$.

- **Step 3 — Assemble $4\times4$ virtual Toeplitz matrix $T_{\alpha\beta}=r[\alpha-\beta]$ ($\alpha,\beta\in\{0,1,2,3\}$)**:

    $$\begin{aligned}
    \mathbf T&=\begin{bmatrix}
    r[0] & r[-1] & r[-2] & r[-3]\\
    r[1] & r[0] & r[-1] & r[-2]\\
    r[2] & r[1] & r[0] & r[-1]\\
    r[3] & r[2] & r[1] & r[0]
    \end{bmatrix}\\
    &=\begin{bmatrix}
    2.1 & 1-\mathrm{j} & 0 & 1+\mathrm{j}\\
    1+\mathrm{j} & 2.1 & 1-\mathrm{j} & 0\\
    0 & 1+\mathrm{j} & 2.1 & 1-\mathrm{j}\\
    1-\mathrm{j} & 0 & 1+\mathrm{j} & 2.1
    \end{bmatrix}.
    \end{aligned}$$

- **Verification, $K=3>M-1$ breakthrough, and finite-sample spatial smoothing**: Although tick $2$ has no physical sensor, $p_2-p_1=2$ supplies $r[2]=0$. Define 4D virtual steering vectors $\vec v_1=[1,1,1,1]^\top$ and $\vec v_2=[1,\mathrm{j},-1,-\mathrm{j}]^\top$: directly checking inner products gives $\vec v_1^H\vec v_2=1+\mathrm{j}-1-\mathrm{j}=0$, $\|\vec v_1\|_2^2=\|\vec v_2\|_2^2=4$, and $\mathbf T=\vec v_1\vec v_1^H+\vec v_2\vec v_2^H+0.1\mathbf I_4$. Hence $\mathbf T\vec v_1=4.1\vec v_1$, $\mathbf T\vec v_2=4.1\vec v_2$, and the orthogonal 2D noise subspace has eigenvalue $0.1$, separating signal and noise cleanly.

    Now add a 3rd unit-power uncorrelated source at $\theta_3=-30^\circ$ ($\vec a(-30^\circ)=[1,-\mathrm{j},\mathrm{j}]^\top$) on the same $M=3$ physical sensors: the $3\times3$ physical covariance $\mathbf R_{xx}$ has no noise subspace left (conventional physical MUSIC resolves at most $M-1=2$ sources).

    In the $4\times4$ virtual matrix $\mathbf T$, however, the new virtual steering vector $\vec v_3=[1,-\mathrm{j},-1,\mathrm{j}]^\top$ is orthogonal to both $\vec v_1$ and $\vec v_2$ with $\|\vec v_3\|_2^2=4$, yielding real lags $r[0]=3.1,r[\pm1]=1,r[\pm2]=-1,r[\pm3]=1$ and eigenvalues $4.1,4.1,4.1,0.1$ (noise eigenvector $[1,-1,1,-1]^\top$)—genuinely resolving **$K=3>M-1=2$** sources.

    Watch two boundaries in practice: first, taking an outer product $\vec z\vec z^H$ directly on the deduplicated virtual lag vector $\vec z=[r[-L],\dots,r[+L]]^\top$ acts like a single virtual snapshot whose rank is always $1$, collapsing whenever $K\ge2$; second, plugging finite-sample averages $\hat r[\ell]$ directly into $\mathbf T$ **does not guarantee positive semidefiniteness** ([E03-07](#e03-07) shows single snapshot $[1,0,1]^\top$ giving eigenvalue $-1/3$). Subspace pipelines therefore apply **coarray spatial smoothing** ([Pal and Vaidyanathan 2010, Section IV](https://doi.org/10.1109/TSP.2010.2049264)):

    $$\mathbf R_{\mathrm{ss}}
    =\frac{1}{L+1}\sum_{q=0}^{L}\vec t_q\vec t_q^H
    =\frac{1}{L+1}\mathbf T\mathbf T^H.$$

    In our $4\times4$ example, the four columns $\vec t_0=[r[0],r[1],r[2],r[3]]^\top$, $\vec t_1=[r[-1],r[0],r[1],r[2]]^\top$, $\vec t_2=[r[-2],r[-1],r[0],r[1]]^\top$, and $\vec t_3=[r[-3],r[-2],r[-1],r[0]]^\top$ are literally four sliding virtual subarrays stepping across contiguous lags $[-3,+3]$. Averaging their outer products both restores full signal-subspace rank and guarantees $\vec v^H\mathbf R_{\mathrm{ss}}\vec v=\frac{1}{L+1}\|\mathbf T^H\vec v\|_2^2\ge0$ for all $\vec v$, preserving Hermitian PSD (see [E03-07](#e03-07) Eq. (3-16) for the single-snapshot counterexample and squared-eigenvalue mapping).

In practice, coarray spatial smoothing translates directly into five NumPy steps (with `X` of shape `(M, N_snap)` and integer grid ticks `p`):

```python
import numpy as np

# 1. Sample physical covariance R_hat (M, M)
R_hat = (X @ X.conj().T) / X.shape[1]
# 2. Average strictly by row-minus-column lag = p[i] - p[j] (e.g., lag=+1 reads R_hat[1, 0])
buckets = {}
for i, pi in enumerate(p):
    for j, pj in enumerate(p):
        buckets.setdefault(pi - pj, []).append(R_hat[i, j])
r_lag = {lag: np.mean(vals) for lag, vals in buckets.items()}
# 3. Find hole-free half-span L around 0 and assemble (L+1, L+1) Toeplitz T
L = 0
while (L + 1) in r_lag and -(L + 1) in r_lag:
    L += 1
T = np.array([[r_lag[a - b] for b in range(L + 1)] for a in range(L + 1)])
# 4. Spatial smoothing restores full signal rank and Hermitian PSD
R_ss = (T @ T.conj().T) / (L + 1)
# 5. Eigendecompose (np.linalg.eigh returns ascending eigenvalues) for Chapter 4 MUSIC / ESPRIT
eigvals, eigvecs = np.linalg.eigh(R_ss)
```

<a name="sec-3-3-3"></a>

#### 3.3.3 Costs and Boundaries: Coarray Holes, Broadband Speech, and Reverberation

Nested arrays ([Pal and Vaidyanathan 2010](https://doi.org/10.1109/TSP.2010.2049264)) and coprime arrays ([Vaidyanathan and Pal 2011](https://doi.org/10.1109/TSP.2010.2089682), *IEEE TSP* 59(2)) are well established in radar and narrowband sensing, yet indoor speech arrays face three practical hurdles:

1. **Strong reliance on second-order uncorrelated statistics and ample snapshots**: Lifting snapshots into the second-order correlation domain demands enough stationary frames to tame lag-averaging variance, while coherent early indoor reflections directly violate the equal-lag invariance of Eq. (3-10);
2. **Broadband frequencies and subarray selection**: Fixed physical coordinates change in wavelength units with frequency. Away from $f_0$, each bin can build its own exact-coordinate manifold, while coherent multi-frequency aggregation requires focusing or alignment.

    One octave-organized aperture construction uses **harmonic nested subarrays**: uniform subarrays with doubling spacings ($d,2d,4d,\dots$) overlap around a common center, sharing coincident elements so larger spacings handle lower bands and smaller spacings handle higher bands. Doubling $f$ while halving $d$ preserves $fd$ and the array factor at corresponding octave points; within each band frequency still varies, so strictly constant beamwidth requires frequency-dependent weights and transition bands.

    For example, three symmetric 5-mic subarrays at $d=2,4,8\ \mathrm{cm}$ have half-wavelength ceilings $8.58,4.29,2.14\ \mathrm{kHz}$ serving $4\text{--}8$, $2\text{--}4$, and $1\text{--}2\ \mathrm{kHz}$. Their union $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$ needs only **9 physical microphones**. This chooses physical aperture per band, whereas Pal–Vaidyanathan nested coarrays extend a narrowband virtual array in second-order statistics—the shared word "nested" does not make them identical;

3. **Physical mutual coupling in dense inner subarrays**: Closely packed inner elements experience stronger acoustic scattering and PCB crosstalk than outer sparse elements.

Finally, distinguish a single-device sparse array (rigid chassis, shared ADC clock) from a multi-device distributed array, whose primary challenges include independent crystal clock drift and unknown node coordinates. That leads into our final topic: hardware mismatches and array calibration.

<a name="sec-3-4"></a>

### 3.4 Array Calibration: When Every Microphone Behaves Slightly Differently

Sections 3.1–3.3 assumed matched microphone gain and phase responses, exact coordinates, and zero housing diffraction or electrical crosstalk. Step onto a mass-production floor, however, and reality looks very different: MEMS capsules carry $\pm1\ \mathrm{dB}$ factory sensitivity scatter, dust-mesh adhesive varies port by port, injection-molded housings have sub-millimeter tolerances, and a single swapped PDM clock edge or inverted wire flips one channel's polarity by $180^\circ$.

First hear what a single inverted-polarity channel does to real female speech (two clips from Real-Audio Clinic group G03 sharing one common export gain; lower headphone volume first):

- 1-mic inverted-polarity sum (direct speech cancels out, measured level drop **$-32.42\ \mathrm{dB}$**): [Listen to polarity-inversion collapse](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav)
- Polarity-corrected sum (clear, natural speech restored immediately, reference **$0.00\ \mathrm{dB}$**): [Listen to polarity-corrected recovery](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav)

One flipped sign turns coherent broadside addition into severe self-cancellation, knocking direct speech down by more than $32\ \mathrm{dB}$ into thin residual leakage. Whenever the real manifold departs from the nominal steering vector, MUSIC peaks shift and widen while superdirective and differential nulls fill in rapidly.

This section models complex channel gains, inter-channel mutual coupling, and sensor position errors, showing what is identifiable, where intrinsic ambiguities live, and how factory calibration verifies arrays in practice.

<a name="sec-3-4-1"></a>

#### 3.4.1 Gain–Phase Self-Calibration Using Multi-Position Unknown Sources

First distinguish **anchor-based calibration with known source directions** from **blind self-calibration estimating directions and channel gains jointly**. Known-direction calibration plays controlled signals in an anechoic chamber or jig to solve directly for complex gains. Blind self-calibration requires an upfront **identifiability check**: if two distinct "(directions + channel phases)" parameterizations produce identical noiseless observations, driving residuals to zero cannot tell them apart.

Fix one frequency bin and consider $q=1,\dots,Q$ single-source scenarios, each with $t=1,\dots,T$ snapshots across zero-based channels $m=0,\dots,M-1$. Let $\boldsymbol{\theta}\in\mathbb{R}^Q$ be true angles, $\mathbf S\in\mathbb{C}^{Q\times T}$ unknown reference source spectra, $\vec g\in\mathbb{C}^M$ channel complex gains, and $\vec x_{qt},\vec n_{qt}\in\mathbb{C}^M$ observations and noise (this section and §3.4.2 temporarily use frame index $t$ and noise $\vec n_{qt}$ to distinguish multi-scenario and post-coupling noise). Assuming constant gains across scenarios:

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{qt}
&=\operatorname{diag}(\vec g)\,\vec a(\theta_q)\,s_{qt}
+\vec n_{qt},\\
J&=\sum_{q,t,m}|e_{qtm}|^2,\qquad
e_{qtm}=x_{qtm}-g_m a_m(\theta_q)s_{qt}.
\end{aligned}\tag{3-11}$$

Here $\Delta g_m(f)>-1$ is relative amplitude error, $\Delta\phi_m(f)$ is phase error ($\mathrm{rad}$), and $\operatorname{diag}(\vec g)$ scales each channel independently (cross-channel coupling follows in §3.4.2).

First note global scale ambiguity: multiplying every $g_m$ by a nonzero scalar $c_0$ while dividing every $s_{qt}$ by $c_0$ leaves $g_m s_{qt}$ invariant. Relative calibration therefore takes Mic 0 as reference and fixes $g_0=1$, while absolute SPL sensitivity is set separately with an acoustic calibrator.

**Key identifiability warning — even after fixing $g_0=1$, a ULA retains an intrinsic ambiguity between direction sine and linear inter-channel phase slope.** With ULA steering entries $a_m(\theta)=e^{\mathrm{j}\kappa md\sin\theta}$ ($\kappa=2\pi f/c$), any real shift $\delta$ keeping shifted sines inside $[-1,1]$ defines spurious angles $\theta'_q$ and gains $g'_m$:

$$\begin{aligned}
\sin\theta'_q&=\sin\theta_q+\delta,\qquad
g'_m=g_m\,e^{-\mathrm{j}\kappa md\delta},\\
g'_m a_m(\theta'_q)
&=g_m\,e^{-\mathrm{j}\kappa md\delta}
\cdot e^{\mathrm{j}\kappa md(\sin\theta_q+\delta)}\\
&=g_m a_m(\theta_q).
\end{aligned}$$

Notice that Mic 0 still obeys $g'_0=1$ and all magnitudes $|g'_m|=|g_m|$ stay unchanged; adding a **linear phase ramp** $-\kappa md\delta$ shifts every scenario's direction sine by $\delta$.

Geometrically, imposing a linear phase ramp proportional to sensor index $m$ looks to every incoming wavefront just like **rotating the entire array by a phantom angle**. Without an external known-direction anchor, blind self-calibration cannot tell whether channel phases carry a linear ramp or the whole room rotated along $\sin\theta$ by $\delta$. On a 4-mic ULA ($d=0.04\ \mathrm{m}$, $f=1\ \mathrm{kHz}$, $c=343\ \mathrm{m/s}$) with true angles $[-40^\circ,0^\circ,35^\circ]$, setting $\delta=0.15$ shifts the angles to $[-29.524^\circ,8.627^\circ,46.351^\circ]$ while rotating Mic 1 by $-\kappa d(0.15)\approx-6.297^\circ$, leaving maximum observation discrepancy $\approx 7.0\times10^{-16}$.

Does combining multiple frequencies resolve this lock? It depends on the hardware phase mechanism:

- Estimating arbitrary $g_m(f)$ independently per bin lets each bin multiply by $e^{-\mathrm{j}2\pi f md\delta/c}$ and absorb $\delta$;
- If unknown phase comes from a **fixed physical time delay** $\epsilon_m$ ($g_m(f)=h_m e^{-\mathrm{j}2\pi f\epsilon_m}$), shifted delay $\epsilon'_m=\epsilon_m+md\delta/c$ cancels the angle shift at every frequency;
- Only when the exact same constant complex gain holds at two frequencies $f_1\ne f_2$ does $(f_2-f_1)md\delta/c\in\mathbb{Z}$ rule out nonzero $\delta$ via minimum period $c/(d|f_2-f_1|)$ ($8.575>2$ at $d=0.04\ \mathrm{m}$, $|f_2-f_1|=1\ \mathrm{kHz}$).

Consequently, practical broadband calibration (see [Sachar, Silverman, and Patterson 2005](https://doi.org/10.1109/TSA.2004.834459)) uses known-direction sources, restricts online updates to magnitudes only ([Tashev 2004](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf)), or supplies an external phase anchor (joint eigenstructure analysis in [Weiss and Friedlander 1990](https://doi.org/10.1007/BF01201215)).

**Single-channel least-squares calibration under known directions**: With known calibration directions and high-SNR reference predictors $z_i$ ($i=1,\dots,Q$), observations $y_i=g z_i+n_i$ admit the closed-form complex gain estimate

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}
\sum_{i=1}^{Q}|y_i-g z_i|^2,\\
\hat g&=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-12}$$

Setting $A=\sum_{i=1}^Q|z_i|^2>0$ and $B=\sum_{i=1}^Q z_i^* y_i$, expanding $|y_i-g z_i|^2$ and completing the square in complex scalar $g$ yields

$$\begin{aligned}
\sum_{i=1}^Q|y_i-g z_i|^2
&=A|g|^2-2\operatorname{Re}(g^*B)\\
&\quad+\sum_{i=1}^Q|y_i|^2\\
&=A\left|g-\frac{B}{A}\right|^2
+\sum_{i=1}^Q|y_i|^2-\frac{|B|^2}{A}.
\end{aligned}$$

Because $A>0$, the first term is nonnegative and vanishes uniquely at $\hat g=B/A$, yielding line 2 of Eq. (3-12) (with conjugation $z_i^*$ in the numerator; worked by hand in [E03-10](#e03-10)).

Keep two vectors distinct: the **fitted residual** $\vec r=\vec y-\hat g\vec z$ always satisfies $\vec z^H\vec r=0$ by optimality, whereas finite-sample **true noise** $\vec n=\vec y-g\vec z$ typically has $\vec z^H\vec n\ne0$, so orthogonality never proves unbiasedness. Using a noisy reference mic $X_0$ directly as $z_i$ also inflates the denominator by reference noise power and attenuates $\hat g$ toward zero (errors-in-variables bias in [E03-13](#e03-13)).

The companion [self-calibration demo](../codes/chapters/ch03/examples/self_calibration_demo.py) and [channel calibration module](../codes/chapters/ch03/core/calibration.py) demonstrate anchored self-calibration on a 4-mic ULA across $3$ unknown scenarios ($48$ snapshots each inside $[-60^\circ,60^\circ]$), fixing $g_0=1$ and anchoring Mic 1's phase relative to Mic 0 before running a 3-step alternating-minimization loop (reproduction command in the Chapter Exercises note box):

1. **Fix $\theta_q$ and $\vec g$, update source spectra $s_{qt}$ in closed form**: Setting $\vec h_q=\operatorname{diag}(\vec g)\vec a(\theta_q)$, project each snapshot via $s_{qt}=(\vec h_q^H\vec x_{qt})/\|\vec h_q\|_2^2$;
2. **Fix $\vec g$ (profiling out $s_{qt}$ in closed form via step 1), update each scenario DOA $\theta_q$**: Run a 1D angular grid search plus local refinement for each scenario to minimize its profiled residual;
3. **Fix $s_{qt}$ and $\theta_q$, update channel gains $g_m$ via Eq. (3-12)**: Keep $g_0=1$ and hold Mic 1's external phase anchor fixed (updating only its positive magnitude along that phase ray), iterating until cost $J$ converges.

In a numerical check with complex Gaussian noise RMS $0.005$, the true $0^\circ$ anchor converges in 21 iterations, recovering $[-40^\circ,0^\circ,35^\circ]$ as $[-39.994^\circ,-0.012^\circ,34.997^\circ]$ (cost $0.011823\to 0.011719$). Feeding a $+5^\circ$ anchor error on noiseless data still converges to residual $1.1\times10^{-28}$ while shifting angles to $[-49.631^\circ,-6.840^\circ,27.031^\circ]$—confirming that **tiny residuals prove internal consistency, not anchor accuracy**.

**Tracking relative magnitudes from a diffuse background**: MEMS aging, dust-mesh clogging, or temperature drift induce slow magnitude mismatches. When background noise in a selected band is approximately isotropic and diffuse, ideal omnidirectional sensors receive identical background PSD, allowing auto-power ratios to track relative magnitudes. VAD / SPP and low inter-mic coherence help select background frames, subject to verifying the diffuse-field premise.

Staying consistent with this section's zero-based indexing $m=0,\dots,M-1$ and taking **Mic 0** as reference, with common diffuse PSD $\Phi_{\mathrm{diff}}(f)$ and uncorrelated sensor self-noise variance $\sigma_{v,m}^2(f)$:

$$\begin{aligned}
\mathbb{E}\bigl[\lvert X_m(f,t)\rvert^2\bigr]
&= \lvert g_m(f)\rvert^2\,\Phi_{\mathrm{diff}}(f)\\
&\quad + \sigma_{v,m}^2(f),\\
\bar\Phi_{mm}(f,t)
&= \alpha\,\bar\Phi_{mm}(f,t-1) + (1-\alpha)\,\lvert X_m(f,t)\rvert^2,\\
\hat\gamma_m(f)
&= \sqrt{\frac{\bar\Phi_{mm}(f)}{\bar\Phi_{00}(f)}}.
\end{aligned}$$

When diffuse ambient sound dominates self-noise on both Mic 0 and Mic $m$, the population power ratio approaches $\lvert g_m(f)\rvert^2/\lvert g_0(f)\rvert^2$, and scaling by $1/\hat\gamma_m(f)$ reduces slowly varying gain mismatch; $0\le\alpha<1$ trades tracking speed against variance.

A fixed $\alpha$ does not drive estimation variance to zero over time: for independent frame powers $Z_t=\lvert X_m(f,t)\rvert^2$ of variance $\sigma_Z^2$, stationary smoothed variance remains $(1-\alpha)\sigma_Z^2/(1+\alpha)$ ($\sigma_Z^2/3$ at $\alpha=0.5$), and taking a square root of a ratio is generally biased. Unlike [Tashev (2004, §§2–4)](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf), which interpolates dominant-speaker energy by direction, diffuse auto-power tracking requires checking three conditions:

1. **Auto-power carries magnitude only**: $\lvert X_m\rvert^2$ drops phase $\Delta\phi_m(f)$, so phase calibration still requires cross-spectra or known-direction measurements;
2. **Directional / anisotropic background bias**: A nearby vent or laptop fan delivers uneven power across capsules; without low-coherence gating, $\hat\gamma_m(f)$ mistakes proximity for higher sensitivity;
3. **Quiet-room self-noise contamination**: When $\sigma_{v,m}^2(f)$ rivals or exceeds $\Phi_{\mathrm{diff}}(f)$, similar circuit noise floors pull ratios toward $1$ and hide port clogging unless minimum diffuse-SNR gating blocks updates.

Three numerical checks between Mic 0 (reference) and Mic 1 illustrate these cases:

- **Dust clogging under diffuse dominance**: If Mic 1 drops $-3.0\ \mathrm{dB}$ relative to Mic 0 (power ratio $10^{-3/10}\approx 0.5012$), $\bar\Phi_{11}/\bar\Phi_{00}=0.5012$ gives $\hat\gamma_1\approx 0.7080$ (exact $10^{-3/20}\approx 0.7079$), and compensating by $1/\hat\gamma_1\approx 1.4125$ restores $0.0\ \mathrm{dB}$ match;
- **Un-gated directional fan bias**: On matched healthy mics ($\lvert g_0\rvert=\lvert g_1\rvert=1$), adding a fan near Mic 1 ($0.5\,\Phi_{\mathrm{diff}}$ at Mic 0, $2.0\,\Phi_{\mathrm{diff}}$ at Mic 1, a $+6.02\ \mathrm{dB}$ difference) atop unit $\Phi_{\mathrm{diff}}$ yields ratio $(1+2.0)/(1+0.5)=2.0000$ and $\hat\gamma_1=\sqrt{2}\approx 1.4142$, introducing **$+3.01\ \mathrm{dB}$** bias (wrongly attenuating Mic 1; approaching $+6.0\ \mathrm{dB}$ if the fan dominates);
- **Quiet-room self-noise bias**: Returning to the $-3.0\ \mathrm{dB}$ clogged Mic 1 when $\sigma_v^2=\Phi_{\mathrm{diff}}$ ($0\ \mathrm{dB}$ diffuse-to-self-noise ratio) pulls the ratio to $(0.5012+1)/(1+1)=0.7506$ and $\hat\gamma_1\approx 0.8664$ ($-1.25\ \mathrm{dB}$), leaving $1.75\ \mathrm{dB}$ uncorrected.

<a name="sec-3-4-2"></a>

#### 3.4.2 Mutual Coupling Compensation: Inverting the Crosstalk Matrix

Diagonal gains $\operatorname{diag}(\vec g)$ capture per-channel mismatches only. When compact PCB traces or shared power rails induce angle-independent linear electrical crosstalk, an $M\times M$ coupling matrix $\mathbf C(f)$ maps the ideal steering vector to $\mathbf C(f)\vec a(f,\theta)$ (classical analysis in Friedlander and Weiss 1991, *IEEE TAP*). By contrast, housing acoustic diffraction and shadowing vary with arrival angle $\theta$ and should be stored directly as measured manifolds $\vec a_{\mathrm{meas}}(f,\theta)$ rather than forced into a fixed matrix $\mathbf C(f)$.

![Figure 140 Three major array hardware mismatches (gain/phase, mutual coupling, and position error) and their sensitivity scaling](../figures_en/fig140_array_hardware_mismatch.png)

Figure 140 contrasts gain/phase mismatch, inter-channel mutual coupling, and sensor position offsets side by side: small gain and coupling errors fill differential or superdirective nulls and amplify readout noise first, whereas millimeter position errors convert linearly with frequency into steering phase distortion, hitting high bands hardest. Below we handle regularized coupling inversion first, then quantify position calibration and tolerance budgets in §3.4.3 and §3.4.4.

Given invertible $\mathbf C$, can we simply left-multiply by $\mathbf C^{-1}$? First identify **where noise enters relative to coupling**. With clean uncoupled signal $\vec s$, pre-coupling acoustic noise $\vec n_{\mathrm{pre}}$, and post-coupling ADC readout noise $\vec n_{\mathrm{post}}$:

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})
+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x
&=\vec s+\vec n_{\mathrm{pre}}
+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-13}$$

Comparing the two noise terms in Eq. (3-13), exact inversion restores $\vec n_{\mathrm{pre}}$ unchanged, but scales post-coupling noise by $\mathbf C^{-1}$. When strong coupling makes $\mathbf C$ nearly singular ($\sigma_{\min}\ll1$), gain $1/\sigma_{\min}$ magnifies readout noise dramatically. Remember also that condition number $\sigma_{\max}/\sigma_{\min}$ measures inter-mode contrast only, whereas absolute amplification depends on the singular values themselves ($0.01\mathbf I$ has condition number $1$ yet amplifies post-coupling noise $100\times$).

The standard remedy uses Tikhonov regularized least squares with our unified absolute diagonal loading parameter $\varepsilon>0$ (or dimensionless relative loading $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$):

$$\begin{aligned}
J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}
&=\mathbf C^H\vec x.
\end{aligned}\tag{3-14}$$

Implementations solve the positive-definite normal equations directly without explicit inversion. As derived via SVD in [Chapter 0 §0.3.3 Eq. (0-22)](00_math-foundations.md#sec-0-3-3), exact inversion maps singular value $\sigma\mapsto 1/\sigma$, whereas Eq. (3-14) applies bounded filter factor $\sigma/(\sigma^2+\varepsilon)$—taming noise blow-up along weak modes while shrinking signal transmission to $\sigma^2/(\sigma^2+\varepsilon)$ (worked by hand for $\kappa_2=19$ and $\varepsilon=0.01$ in [E03-09](#e03-09)).

Mechanical packaging also introduces two **boundary-reflection and acoustic-resonance mismatches**:

- **Tabletop half-space rigid reflection and comb filtering**: Mounting a conference puck flush on a rigid table ($h\to0$) sums direct and reflected waves nearly in phase, adding roughly $+6.02\ \mathrm{dB}$ without in-band comb notches. Elevating the array to height $h$ (e.g., $h=2\ \mathrm{cm}$) creates a $2h$ round-trip path for overhead waves and carves evenly spaced deep notches at odd half-wave frequencies $f=(2k+1)c/(4h)$ ($k=0,1,2,\dots$, starting at $f_{\mathrm{notch}}=c/(4h)\approx4.29\ \mathrm{kHz}$)—resembling the teeth of a comb, hence **comb filtering**—which shift with elevation.
- **MEMS acoustic-port Helmholtz resonance**: Acoustic ports into a MEMS front cavity act as miniature Helmholtz resonators. **Short straight front-cavity ports typically resonate around $8\text{--}15\ \mathrm{kHz}$, whereas elongated narrow sound ducts or compliant elastomer boots pull the resonance down into $3\text{--}8\ \mathrm{kHz}$**, creating multi-decibel gain peaks and steep phase shifts. Unit-to-unit scatter in glue thickness, dust-mesh damping, or port alignment shifts these peaks and worsens high-frequency mismatch. The full hardware acoustic-cavity model, waterproof ePTFE membranes, and mechanical isolation are developed centrally in [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2), while low-frequency gasket micro-leaks appear in §3.4.4 and [E03-18](#e03-18).

<a name="sec-3-4-3"></a>

#### 3.4.3 Sensor Position Self-Calibration: Anchor-Based Surveying vs. Anchor-Free SLAM

**Sensor position errors** from mechanical tolerances or ad-hoc placement translate directly into steering-phase mismatches at high frequencies. At $8\ \mathrm{kHz}$, $\lambda=343/8000\approx4.29\ \mathrm{cm}$. Under far-field plane waves, the phase shift equals the projection of the relative baseline position error onto $\vec u$. With coordinate errors $\Delta\vec r_m$ and $\Delta\vec r_0$ and relative baseline error $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_0$ ($\mathrm{m}$), substituting into Eq. (3-1) and canceling nominal coordinates yields (in $\mathrm{rad}$):

$$\begin{aligned}
\Delta\phi_m
&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-15}$$

Check three directions for a $2\ \mathrm{mm}$ offset along $+x$ (reference exact): at $+y$ broadside ($\theta=0^\circ$), projection and phase error are $0^\circ$; at $\theta=30^\circ$, projection is $1\ \mathrm{mm}$ giving $\approx 8.4^\circ$ at $8\ \mathrm{kHz}$; at $+x$ endfire ($\theta=90^\circ$), the full $2\ \mathrm{mm}$ gives $2\pi\times0.002/0.042875\approx0.293\ \mathrm{rad}$ ($\approx 16.8^\circ$).

Calibrating 3D microphone positions follows two tracks:

- **Anchor-based geometric calibration**: Playing calibration sounds from known directions $\vec u_q$ ($q=1,\dots,Q$) lets multichannel TDOAs invert for baseline $\vec b$. Even with an unknown constant hardware capture delay $\delta_t$, stacking equivalent path offset $\ell_t=c\delta_t$ into $\vec p_{\mathrm{cal}}=(\vec b^\top,\ell_t)^\top$ and direction rows into $\mathbf U\in\mathbb{R}^{Q\times3}$ yields a dimensionless augmented linear model (multiplying $\delta_t$ by $c$ converts seconds to meters for numerical scaling so all columns of $\mathbf D$ stay in $[-1,1]$ instead of mixing units $343\times$ apart):

  $$\begin{aligned}
  \tau_q&=-\frac{\vec u_q^\top\vec b}{c}+\delta_t,\qquad
  \mathbf D=[-\mathbf U,\ \vec 1_Q],\\
  \mathbf D\vec p_{\mathrm{cal}}&=c\vec\tau.
  \end{aligned}$$

  Because $-\vec u_q^\top\vec b/c$ varies with $\vec u_q$ while $\delta_t$ stays fixed, linear least squares separates $\vec b$ from $\delta_t$ whenever $\operatorname{rank}(\mathbf D)=4$.

  Watch out for one subtle rank trap: even when four non-coplanar directions span $\mathbb{R}^3$ ($\operatorname{rank}(\mathbf U)=3$), if all four share a **common elevation angle** ($u_{q,z}$ constant), height $b_z$ and constant delay $\delta_t$ cannot be separated. Physically, moving a speaker around the room at fixed elevation never changes its vertical projection $-b_z u_{q,z}$, so that constant geometric offset merges indistinguishably with constant hardware lag $c\delta_t$. Algebraically, column 3 ($-u_{q,z}$) of $\mathbf D$ becomes proportional to column 4 ($\vec 1_Q$), dropping $\operatorname{rank}(\mathbf D)<4$; breaking the tie requires calibration sources at two or more elevations (complete least-squares model and $500\ \mathrm{Hz}$ audio check appear in [E03-16](#e03-16) Eqs. (3-18)–(3-19)).

- **Anchor-free geometric self-calibration**: Jointly estimating unknown source trajectories and sensor coordinates. By Euclidean distance invariance, internal distances or TDOAs without external anchors cannot determine global rigid-body translation, rotation, or reflection (nor scale from far-field bearings alone; see Rockah and Schultheiss 1987, *IEEE TASSP*). Pinning Mic 0 at the origin, Mic 1 on $+x$, and Mic 2 in the $+xy$ half-plane selects a local coordinate gauge.

  Also check receiver synchronization: Time-of-Arrival (TOA) solvers require known emission instants and cannot be fed TDOA measurements directly. For hardware-synchronized receivers with unknown emission times, see [Zhayida et al. (2016, §§2, 5–6)](https://arxiv.org/abs/1610.02392) (upstream code notes in [Spatial and Tracking Source Study](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)), while asynchronous multi-device nodes also need the clock-drift tracking of [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2).

<a name="sec-3-4-4"></a>

#### 3.4.4 Mismatch Sensitivity Summary: What Breaks First and by How Much

The table below summarizes five representative hardware mismatches, their first algorithmic victims, quantitative impact, and countermeasures. Use these figures as scaling benchmarks and compute product limits for your own aperture and band (for subspace perturbation bounds, see Swindlehurst and Kailath 1992, *IEEE TSP*):

| Mismatch Type | Illustrative Scale | First Quantity Impacted | Quantitative Impact at This Scale | Engineering Countermeasures |
|---|---|---|---|---|
| Gain mismatch | $1\%$ ($\approx 0.1\ \mathrm{dB}$) | Differential / superdirective nulls | Rear residual $-40\ \mathrm{dB}$ vs. single mic; $\approx -31\ \mathrm{dB}$ normalized to frontal mainlobe | Measure relative gain in controlled sound field and compensate |
| Phase mismatch | $2^\circ$ (high band) | High-band steering & nulls | Equivalent to $0.24\ \mathrm{mm}$ path error at $8\ \mathrm{kHz}$; shifts MUSIC peaks and raises sidelobes | Per-frequency relative complex response calibration |
| Position error | $2\ \mathrm{mm}$ projected | High-band steering vector | $\approx 2.1^\circ$ at $1\ \mathrm{kHz}$ (two-channel subtraction residual $\approx -29\ \mathrm{dB}$, exact $-28.72\ \mathrm{dB}$); rising to $\approx 16.8^\circ$ at $8\ \mathrm{kHz}$ (residual degrading to $\approx -11\ \mathrm{dB}$, exact $-10.69\ \mathrm{dB}$) | Anchor-based or anchor-free 3D position calibration |
| Coupling & scattering | Housing & $f$-dependent | Null depth & sidelobe floor | Departs from free-field plane-wave manifold; cannot be captured by a constant aperture multiplier | Measured acoustic manifold or Tikhonov-regularized inverse |
| Clock drift | $50\ \mathrm{ppm}$ rate offset | Systematic TDOA drift | Accumulates $0.18\ \mathrm{s}$ slip over $1\ \mathrm{h}$, overwhelming microsecond acoustic TDOAs | Shared hardware clock or online clock-drift tracking/resampling |

Keep four engineering principles in mind when applying this table:

1. **Check the decibel denominator**: In row 1, $-40\ \mathrm{dB}$ normalizes the rear residual to single-mic input, whereas normalized beam null depth divides by the attenuated frontal response ($0.3663$ in Worked Example 3-1), leaving only about $-31\ \mathrm{dB}$.
2. **Contrast high-frequency geometric error against low-frequency acoustic-vent mismatch**: A $2\ \mathrm{mm}$ position error grows linearly with frequency ($\approx 2.1^\circ$ / $-29\ \mathrm{dB}$ residual at $1\ \mathrm{kHz}$, climbing to $\approx 16.8^\circ$ / $-11\ \mathrm{dB}$ at $8\ \mathrm{kHz}$). By contrast, a micron-scale gap in one MEMS foam sealing gasket shifts its first-order acoustic high-pass corner from $25\ \mathrm{Hz}$ up to $80\ \mathrm{Hz}$, adding low-frequency phase lead $\arctan(f_c/f)$.

   This failure easily escapes factory screening: at $1\ \mathrm{kHz}$, the level gap is only **$-0.025\ \mathrm{dB}$** (far inside even a tight $\pm 0.2\ \mathrm{dB}$ gate), yet at $100\ \mathrm{Hz}$ the leaky channel picks up a **$24.6^\circ$** ($24.62^\circ$) parasitic phase lead—**$11.7\times$** larger than the entire $2.10^\circ$ propagation phase across a $2\ \mathrm{cm}$ baseline—flipping a cardioid backward to **$-1.22\ \mathrm{dB}$** front-to-back ratio (full model in [E03-18](#e03-18)). Production lines must therefore add a $100\text{--}125\ \mathrm{Hz}$ low-frequency gain–phase gate alongside $1\ \mathrm{kHz}$ checks.

   On-chip calibration primitives also differ in scope: [ADI SigmaStudio Offline Microphone Match](https://wiki.analog.com/resources/tools-software/sigmastudio/toolbox/adialgorithms/offlinemicrophonematch) aligns broadband level only. On TI TAC5x1x codecs, `Phase Calibration` adds pure integer modulator-clock delay (linear phase vs. frequency), suited to pipeline or path offsets rather than curved high-pass poles; frequency-dependent equalization instead uses programmable digital biquad filters—up to $3$ stages per channel ([TI Application Note SLAAEH6, 2024](https://www.ti.com/lit/pdf/SLAAEH6)).

3. **Distinguish two counting definitions for clock drift**: $50\ \mathrm{ppm}$ is the relative rate offset between two nodes (two $\pm50\ \mathrm{ppm}$ crystals can differ by up to $100\ \mathrm{ppm}$). Over $1\ \mathrm{h}$ ($3600\ \mathrm{s}$) at nominal $16\ \mathrm{kHz}$, sample counts diverge by $2880$ samples ($0.18\ \mathrm{s}$ at nominal rate); comparing physical timestamps of identical index $n=57600000$ gives $n|1/f_1-1/f_2|=0.18/1.00005\approx0.179991\ \mathrm{s}$.
4. **Traceable production calibration workflow**: Follow *measure in controlled field $\to$ persist coefficients with metadata $\to$ verify on held-out directions*. Bind calibration tables with serial number, channel order, coordinate units, reference sensor index, sample rate, frequency grid, temperature/humidity, and checksums—and reject mismatched tables in firmware immediately.

The [array geometry and steering-vector kernel](../codes/chapters/ch03/core/geometry.py) implements plane-wave and spherical-wave steering vectors adhering to [§2.1](02_basics-signal-model.md#sec-2-1) and Eq. (3-1) so readers can sanity-check axes and conjugation signs before loading measured manifolds. With array geometry and calibration established, Chapter 4 launches into multichannel algorithms, unpacking source localization (DOA estimation) from GCC-PHAT to subspace and neural methods.

<a name="sec-3-5"></a>

### 3.5 Chapter Exercises

> **Scope & Reproduction Note**: Exercises assume $c=343\ \mathrm{m/s}$ unless stated otherwise; shared synthetic-audio conventions live in the [15-Minute Quick-Start](00a_quickstart.md) and [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md). Run `.venv/bin/python -m codes.chapters.ch03.chapter03_experiments` for the main suite, alongside the [cross-chapter spatial exercises](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), [coarray covariance exercise](../codes/chapters/ch03/coarray_covariance_exercise.py), and [self-calibration demo](../codes/chapters/ch03/examples/self_calibration_demo.py).

The index below tiers all 18 exercises in place into two levels—beginners can work through Tier 1 first and return to Tier 2 when studying Chapters 4, 5, and 14:

| Tier | Exercises & Topics |
|---|---|
| **Core & Foundations (15 exercises)** | **Geometry & Near/Far Field**: [E03-02](#e03-02) (endfire out-of-range), [E03-03](#e03-03) (azimuth conversion), [E03-04](#e03-04) (spherical-wave error), [E03-14](#e03-14) (near-planar height sensitivity);<br>**Differential & Spatial Aliasing**: [E03-05](#e03-05) (2-mic subtraction symmetry), [E03-08](#e03-08) (hexagonal aliasing), [E03-12](#e03-12) (1% gain-mismatch audio), [E03-15](#e03-15) (dual-frequency disambiguation audio);<br>**Coarray Counting & Calibration**: [E03-01](#e03-01) (lag multiplicities), [E03-06](#e03-06) (DOA vs. phase error), [E03-09](#e03-09) (regularized coupling inverse), [E03-10](#e03-10) (complex gain hand check), [E03-13](#e03-13) (noisy-reference bias), [E03-16](#e03-16) (anchored baseline & delay audio), [E03-18](#e03-18) (MEMS leak low-freq phase) |
| **★ Advanced & Cross-Chapter Extensions (3 exercises, optional on first pass)** | [E03-07](#e03-07) (virtual covariance, spatial smoothing & coherent failure $\to$ [Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)); [E03-11](#e03-11) (coprime lag holes $\to$ [Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)); [E03-17](#e03-17) (rigid-sphere scattering manifold & overflow $\to$ [Ch. 5 §5.8](05_beamforming.md#sec-5-8), [Ch. 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)) |

<a id="e03-01"></a>

#### E03-01: Equal Difference Lags — Do They Have Equal Observation Counts?

For integer grid positions $\{0,1,2,3,4,5\}$ and $\{0,1,2,3,7,11\}$ (in half-wavelength units), enumerate all ordered sensor pairs including self-pairs, compute the multiplicity of each difference lag, and verify the sum of multiplicities.

**Reference Solution**: Both 6-mic layouts contain $6\times6=36$ ordered pairs, with zero-lag ($\ell=0$) multiplicity $6$. The ULA $\{0,1,2,3,4,5\}$ spans $-5\text{ to }5$ ($11$ positions) with triangular multiplicities $1,2,3,4,5,6,5,4,3,2,1$ (sum $36$).

The nested array $\{0,1,2,3,7,11\}$ covers $-11\text{ to }11$ ($23$ positions) without gaps; positive lags $1\text{--}11$ have multiplicities $3,2,1,2,1,1,1,1,1,1,1$ (symmetric negative lags, total $6+2\times15=36$). Pairs averaged in Eq. (3-10) share sensors and snapshots, so errors are not independent; one-sided lags $0\text{--}11$ build a $12\times12$ virtual covariance, not $23$ physical channels or $22$ resolvable sources.

<a id="e03-02"></a>

#### E03-02: Separating Out-of-Range Delays from Large Angle Errors

Continuing Worked Example 3-2 (Mic 1 at $x=0$, Mic 2 at $x=d=4\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, $\tau_{12}=-\tau_{21}=d\sin\theta/c$), apply $\pm10\ \mathrm{\mu s}$ perturbations at true angles $0^\circ$ and $85^\circ$, invert via exact arcsine, summarize the four validity states, and specify the interface policy when arguments leave $[-1,1]$.

**Reference Solution**: With physical ceiling $\tau_{\max}=d/c\approx116.62\ \mathrm{\mu s}$ ($85^\circ$ true delay $\approx 116.17\ \mathrm{\mu s}$), exact arcsine inversions $\hat\theta=\arcsin(c\hat\tau_{12}/d)$ (verified in the [cross-chapter spatial exercises](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)) give:

| True Angle $\theta$ | Delay Error (μs) | Normalized Argument $c\hat\tau_{12}/d$ | Validity Flag `valid` | Inverted Angle $\hat\theta$ |
|---:|---:|---:|---|---|
| $0^\circ$ | $-10$ | $-0.0858$ | `true` | $-4.92^\circ$ |
| $0^\circ$ | $+10$ | $+0.0858$ | `true` | $+4.92^\circ$ |
| $85^\circ$ | $-10$ | $+0.9104$ | `true` | $+65.57^\circ$ (bias $-19.43^\circ$) |
| $85^\circ$ | $+10$ | $+1.0819$ | `false` | `null` (no real solution) |

Production software should flag out-of-range cases explicitly with `valid=false` and `null` rather than silently clamping to $90^\circ$; any downstream tracker that clips for state continuity must still retain the out-of-range flag for gating.

<a id="e03-03"></a>

#### E03-03: Why Does the Same Direction Have Two Different Azimuth Numbers?

Given unit direction $\vec u=[-1/2,-1/\sqrt{2},1/2]^\top$, recover azimuth and elevation under this book's convention ($0^\circ$ at $+y$, positive clockwise toward $+x$), substitute back to verify, and compare with standard polar convention ($0^\circ$ at $+x$, counterclockwise toward $+y$).

**Reference Solution**: From Eq. (3-1), $u_z=1/2$ gives $\phi_{\mathrm{el}}=\arcsin(1/2)=30^\circ$, and $\theta=\operatorname{atan2}(u_x,u_y)$ at $(-1/2,-1/\sqrt{2})$ yields $\approx -144.74^\circ$ (reconstructing $\vec u$ within $<10^{-14}$).

Under polar convention $\alpha=\operatorname{atan2}(u_y,u_x)\approx-125.26^\circ$, the two relate by $\theta=90^\circ-\alpha\pmod{360^\circ}$. When calling [NumPy `arctan2(y, x)` / `atan2(y, x)`](https://numpy.org/doc/2.0/reference/generated/numpy.atan2.html), pass `(u_x, u_y)` in `(ordinate, abscissa)` order (use `numpy.arctan2` when supporting NumPy 1.x).

<a id="e03-04"></a>

#### E03-04: When Is a Spherical Wave Sufficiently Close to a Plane Wave?

Three mics sit at $(-0.05,0)$, $(0,0)$, and $(0.05,0)\ \mathrm{m}$ (center reference, $c=343\ \mathrm{m/s}$). A source at azimuth $30^\circ$ stands at $r\in\{0.2,0.5,2,20\}\ \mathrm{m}$. Compare exact spherical delays against planar projections, compute 3-channel RMS delay error, and convert to $4\ \mathrm{kHz}$ phase error.

**Reference Solution**: Source position is $(r/2,\sqrt{3}r/2)$, exact range $d_m=\sqrt{r^2-2rx_m\sin 30^\circ+x_m^2}$, spherical delay $(d_m-r)/343$, and planar delay $-x_m\sin 30^\circ/343$. At $r=0.2\ \mathrm{m}$, exact relative paths are $\approx [29.13,0,-19.72]\ \mathrm{mm}$ versus planar $[25,0,-25]\ \mathrm{mm}$. Taking 3-channel RMS and multiplying by $360f$ at $4\ \mathrm{kHz}$:

| Source Range $r$ (m) | 3-Channel Delay Error RMS (μs) | $4\ \mathrm{kHz}$ Unwrapped Phase Error RMS (°) |
|---:|---:|---:|
| $0.2$ | $11.28$ | $16.24$ |
| $0.5$ | $4.47$ | $6.44$ |
| $2$ | $1.12$ | $1.61$ |
| $20$ | $0.11$ | $0.16$ |

At $r=0.2\ \mathrm{m}$, normalized spherical amplitude ratios $r/d_m$ are $\approx [0.8729,1,1.1094]$; beyond $2\ \mathrm{m}$, both curvature phase error and amplitude spread converge cleanly to the plane-wave model.

<a id="e03-05"></a>

#### E03-05: Why Isn't Front–Back Symmetry Necessarily a Figure-of-Eight?

Two ideal omnidirectional mics spaced by $1\ \mathrm{cm}$ ($c=343\ \mathrm{m/s}$, $1\ \mathrm{kHz}$): first evaluate $y=x_1-gx_2$ without electrical delay for $g=0,0.5,1$ at front endfire, rear endfire, and broadside; then set $g=1$, add rear delay $d/c$, and compare endfire responses.

**Reference Solution**: With one-way spacing phase $\phi_{\mathrm d}=2\pi fd/c\approx0.1832\ \mathrm{rad}$, undelayed front and rear responses $1-ge^{\mp\mathrm{j}\phi_{\mathrm d}}$ share squared magnitude $1+g^2-2g\cos\phi_{\mathrm d}$, while broadside has magnitude $|1-g|$ (unnormalized):

| Real Gain $g$ | Front Endfire Magnitude | Rear Endfire Magnitude | Broadside Magnitude |
|---:|---:|---:|---:|
| $0$ | $1.0000$ | $1.0000$ | $1.0000$ |
| $0.5$ | $0.5165$ | $0.5165$ | $0.5000$ |
| $1$ | $0.1829$ | $0.1829$ | $0.0000$ |

All three rows are front–back symmetric, yet only $g=1$ nulls broadside into a figure-of-eight; adding rear delay $d/c$ at $g=1$ boosts front endfire to $2\sin\phi_{\mathrm d}\approx0.3643$ and cancels rear endfire to $0$, forming a unidirectional cardioid.

<a id="e03-06"></a>

#### E03-06: Direction Error or Channel Phase Error?

Two synchronized mics sit at $x_1=0$ and $x_2=d=8.575\ \mathrm{cm}$ ($c=343\ \mathrm{m/s}$, $1\ \mathrm{kHz}$). Following [§2.3](02_basics-signal-model.md#sec-2-3), Mic 1 is reference while Mic 2 has constant unknown complex gain $g$. Calibration sources at $+30^\circ$ and $-30^\circ$ yield measured ratios $q_\theta=X_2/X_1$ of $1.2e^{\mathrm{j}75^\circ}$ and $1.2e^{-\mathrm{j}15^\circ}$.

Find ideal steering ratios and $g$; compute the angle bias if $g=1$ is assumed on the $+30^\circ$ measurement; explain why one unknown-direction observation cannot separate DOA from phase error.

**Reference Solution**:

1. **Ideal geometric phase ratios**: At $1\ \mathrm{kHz}$, $d=\lambda/4=0.08575\ \mathrm{m}$ and $\psi(\theta)=(\pi/2)\sin\theta$, giving $\pm45^\circ$ and $a_2/a_1=e^{\pm\mathrm{j}45^\circ}$ at $\pm30^\circ$ (unknown source amplitude cancels in $X_2/X_1$).
2. **Channel gain and uncalibrated bias**: Both measurements give identical $g=1.2e^{\mathrm{j}30^\circ}\approx1.0392+0.6\mathrm{j}$. Omitting calibration assigns all $75^\circ$ to geometry ($90^\circ\sin\hat\theta=75^\circ$), giving $\hat\theta=\arcsin(5/6)\approx56.44^\circ$—a **$26.44^\circ$** bias.
3. **Single unknown-direction non-identifiability**: Given only $q=1.2e^{\mathrm{j}75^\circ}$, "DOA $30^\circ$ + phase $+30^\circ$" and "DOA $0^\circ$ + phase $+75^\circ$" yield the exact same ratio. One known direction fixes constant $g$, while the second cross-checks angle independence (no severe housing diffraction).

<a id="e03-07"></a>

#### E03-07: Constructing Virtual 4-Element Statistics from a 3-Microphone Covariance

Continuing §3.3.2 on $p=\{0,1,3\}$ (half-wavelength units) with two uncorrelated unit-power sources ($0^\circ,+30^\circ$, $\sigma_v^2=0.1$), check Hermitian symmetry, eigenvalues, and physical channels of $4\times4$ virtual Toeplitz matrix $T_{ij}=r[i-j]$, then test a single-snapshot non-PSD counterexample, spatial smoothing, and coherent-source breakdown.

**Reference Solution**:

1. **Population-statistics check**: Matrix $\mathbf T$ in §3.3.2 from $r[0]=2.1,r[1]=1+\mathrm{j},r[2]=0,r[3]=1-\mathrm{j}$ satisfies $\mathbf T=\mathbf T^H$ with eigenvalues $4.1,4.1,0.1,0.1$ ($4$ is the lag-index dimension; physical channels remain $3$).

2. **Finite-sample loss of positive semidefiniteness**: Single snapshot $\vec x=[1,0,1]^\top$ has PSD outer product $\vec x\vec x^H$ (eigenvalues $2,0,0$), yet lag averaging gives $\hat r[0]=2/3,\hat r[\pm3]=1$ and $0$ elsewhere, whose $4\times4$ Toeplitz matrix has negative eigenvalue $-1/3$ ($5/3,2/3,2/3,-1/3$). Coarray spatial smoothing ([Pal and Vaidyanathan 2010, Section IV](https://doi.org/10.1109/TSP.2010.2049264); [`CoarrayACMBuilder1D` in doatools](https://github.com/morriswmz/doatools.py), pinned in the [upstream source lockfile](../codes/chapters/ch00/SOURCES.lock.json)) averages column outer products:

    $$\begin{aligned}
    \mathbf R_{\mathrm{ss}}
    &=\frac14\sum_{q=0}^{3}\vec t_q\vec t_q^H
    =\frac14\mathbf T\mathbf T^H.
    \end{aligned}\tag{3-16}$$

    For every $\vec v$, $\vec v^H\mathbf R_{\mathrm{ss}}\vec v=\frac14\|\mathbf T^H\vec v\|_2^2\ge0$. Because $\mathbf T=\mathbf T^H$, $\mathbf R_{\mathrm{ss}}=\frac14\mathbf T^2$ maps eigenvalues via $\lambda\mapsto\lambda^2/4$, turning $5/3,2/3,2/3,-1/3$ into nonnegative $25/36,1/9,1/9,1/36$ (units square from $\mathrm{V}^2$ to $\mathrm{V}^4$).

3. **Coherent-source breakdown**: Two noiseless sources playing **identical waveforms** at $0^\circ$ and $30^\circ$ on $p=\{0,1,2\}$ fix every snapshot proportional to $\vec v=[2,1+\mathrm{j},0]^\top$. In $\mathbf R=\vec v\vec v^H$, the two lag-$+1$ entries differ ($R_{10}=2+2\mathrm{j}$ vs. $R_{21}=0$), invalidating Eq. (3-10).

<a id="e03-08"></a>

#### E03-08: Comparing All Six Channels Together — Can Two Directions Still Share Identical Phases?

Take Worked Example 3-3's 6-mic ring ($r=0.0375\ \mathrm{m}$, reference $m=0$ at $(r,0)$). Compute critical aliasing frequency $f_*=c/(\sqrt{3}r)$ and check $\theta=0^\circ$ vs. $180^\circ$; then construct two horizontal directions at $8\ \mathrm{kHz}$ with identical 6D steering vectors, and test whether a 7th center mic breaks the pair.

**Reference Solution**:

1. **Critical frequency check**: From $343/(\sqrt{3}\times0.0375)$, $f_*\approx5280.8\ \mathrm{Hz}$ ($\lambda_*=\sqrt{3}r$). At $f_*$, $\theta=0^\circ$ and $180^\circ$ yield integer cycle differences $[0,1,1,0,-1,-1]\in\mathbb{Z}^6$, satisfying Eq. (3-6) exactly.
2. **Explicit $8\ \mathrm{kHz}$ aliased pair**: At $8\ \mathrm{kHz}$ ($\lambda=0.042875\ \mathrm{m}<\lambda_*$), set

    $$\begin{aligned}
    b&=\frac{\lambda}{\sqrt{3}r}\approx0.6601,\qquad
    a=\sqrt{1-b^2}\approx0.7512,\\
    \vec u&=(a,b,0)^\top,\qquad\qquad\ \ \,
    \vec v=(a,-b,0)^\top.
    \end{aligned}$$

    Their azimuths are $\operatorname{atan2}(a,b)\approx48.69^\circ$ and $\operatorname{atan2}(a,-b)\approx131.31^\circ$. Because $\vec u-\vec v=(0,2b,0)^\top$, all six baselines yield exact integers $[0,1,1,0,-1,-1]$ at $8\ \mathrm{kHz}$, making the 6D steering vectors identical to double precision.

    Adding a 7th center mic at $(0,0,0)$ as in Figure 8(e) does not break this pair: the radial baseline from $(r,0,0)$ to $(0,0,0)$ lies along $x$, orthogonal to $\vec u-\vec v$ ($0$ cycles), so channel 7 observes identical phase too.

<a id="e03-09"></a>

#### E03-09: The Coupling Matrix Is Invertible — Why Is Post-Compensation Noise Still Large?

Given $\vec x=\mathbf C\vec s+\vec n$ with coupling matrix

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix}$$

and independent unit-variance noise $\vec n$ added **after** coupling ($\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$), compare exact inversion against Tikhonov regularization in Eq. (3-14) with $\varepsilon=0.01$ (field `regularization_eta` in the companion script).

**Reference Solution**: Symmetric $\mathbf C$ has eigenvalues $\lambda_+=1.9$ and $\lambda_-=0.1$ ($\kappa_2=19$) along orthonormal common-mode $[1,1]^\top/\sqrt{2}$ and differential-mode $[1,-1]^\top/\sqrt{2}$.

- **Exact inverse $\mathbf C^{-1}$**: Modal gains $1/1.9$ and $1/0.1=10$ raise per-channel post-coupling noise variance to $\frac12\bigl[(1/1.9)^2+10^2\bigr]\approx50.14$ (pre-coupling noise $\mathbf C(\vec s+\vec n)$ would stay at variance $1$).
- **Tikhonov regularization ($\varepsilon=0.01$)**: Eq. (3-14) sets modal gains to $1.9/(1.9^2+0.01)\approx0.5249$ and $0.1/(0.1^2+0.01)=5$, cutting per-channel noise variance to $\frac12(0.5249^2+5^2)\approx12.64$. Common-mode transmission stays $0.9972$ while differential-mode transmission drops to $0.5$, showing the exact noise–fidelity trade-off.

<a id="e03-10"></a>

#### E03-10: Hand-Calculating a Complex Channel Calibration Factor from Two Observations

Known clean input $\vec z=[1,2\mathrm{j}]^\top$ and true gain $g=1+0.5\mathrm{j}$ suffer additive noise $\vec n=[0.1,-0.2\mathrm{j}]^\top$, yielding $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$. Estimate $\hat g$ via Eq. (3-12), compute residuals and squared norm, and state how to handle $\vec z=\vec 0$.

**Reference Solution**: Excitation energy is $\vec z^H\vec z=1+4=5$; conjugating $z_2^*=-2\mathrm{j}$ in Eq. (3-12) gives

$$\begin{aligned}
\sum_{i=1}^2 z_i^* y_i
&=(1)(1.1+0.5\mathrm{j})
+(-2\mathrm{j})(-1+1.8\mathrm{j})\\
&=1.1+0.5\mathrm{j}+3.6+2\mathrm{j}=4.7+2.5\mathrm{j},
\end{aligned}$$

so $\hat g=(4.7+2.5\mathrm{j})/5=0.94+0.5\mathrm{j}$. Prediction $\hat g\vec z=[0.94+0.5\mathrm{j},-1+1.88\mathrm{j}]^\top$ leaves residual $\vec r=[0.16,-0.08\mathrm{j}]^\top$ with squared norm $0.032$.

Contrast two inner products: finite-sample true noise correlates with input as $\vec z^H\vec n=-0.3\ne0$, biasing $\hat g-g=-0.06$, whereas the fitted residual satisfies $\vec z^H\vec r=0$ identically. When $\vec z=\vec 0$, excitation energy vanishes and calibration must be rejected.

<a id="e03-11"></a>

#### E03-11: A Coprime Array Has 17 Lags — Why Can't Its Virtual Matrix Directly Use Dimension 9?

The coprime array in Figure 10 sits at $\{0,3,4,6,8,9\}$ in half-wavelength units. Enumerate all $36$ ordered pairs for distinct lags, multiplicities, holes, and hole-free central segment; compare with the 6-mic ULA and nested array.

**Reference Solution**: Positive lags are $\{1,2,3,4,5,6,8,9\}$ (multiplicities $2,2,3,2,2,2,1,1$), giving $1+2\times8=17$ distinct signed lags (sum $36$) with **$\pm7$ missing**:

| 6-Mic Integer-Grid Topology | Physical Span (grid units) | Distinct Signed Lags | Hole-Free Central Segment | Hole-Free Virtual Matrix Dimension |
|---|---:|---:|---|---:|
| ULA: $0,1,2,3,4,5$ | $5$ | $11$ | $-5\text{ to }5$ | $6$ |
| Nested array: $0,1,2,3,7,11$ | $11$ | $23$ | $-11\text{ to }11$ | $12$ |
| Coprime array: $0,3,4,6,8,9$ | $9$ | $17$ | $-6\text{ to }6$ | $7$ |

A $9\times9$ virtual Toeplitz matrix needs every lag from $-8$ to $8$; because $\pm7$ are missing, truncating to $-6\text{ to }6$ without sparse completion gives a $7\times7$ virtual matrix.

<a id="e03-12"></a>

#### E03-12: How Does a 1% Gain Error Turn into Audible Rear Leakage?

Four $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ ($32000$-sample) synthetic WAVs accompany Worked Example 3-1's $d=1\ \mathrm{cm}$ first-order DMA (retaining one-based labels $x_1,x_2$ here before returning to zero-based $x_0,x_1$ in [E03-16](#e03-16)–[E03-18](#e03-18)).

With reference delay $b=2\ \mathrm{ms}$ and $\tau=d/c$, frontal target $F(t)$ is a $1\ \mathrm{kHz}$ tone (amplitude $0.25$) over $[0.1,0.7)\ \mathrm{s}$ and rear interferer $B(t)$ is a $1.6\ \mathrm{kHz}$ tone (amplitude $0.25$, both with $10\ \mathrm{ms}$ linear ramps) over $[0.9,1.5)\ \mathrm{s}$. The rear channel has $+1\%$ gain error ($1.01$):

$$\begin{aligned}
x_1(t)&=F(t-b)+B(t-b-\tau),\\
x_2(t)&=1.01\bigl[F(t-b-\tau)+B(t-b)\bigr].
\end{aligned}$$

Uncalibrated DMA forms $x_1(t)-x_2(t-\tau)$, while calibrated DMA forms $x_1(t)-x_2(t-\tau)/1.01$. Compute steady-state amplitudes and decibel levels for both segments and compare with the WAV files below:

- Dual-channel raw input: [Play 2-mic observation](../codes/chapters/ch03/audio/dma_calibration_array.wav)
- Ideal frontal differential reference: [Play target reference](../codes/chapters/ch03/audio/dma_calibration_target.wav)
- $1\%$ gain-mismatched output: [Play gain-mismatched output](../codes/chapters/ch03/audio/dma_calibration_mismatch.wav)
- Known-gain calibrated output: [Play calibrated output](../codes/chapters/ch03/audio/dma_calibration_corrected.wav)

**Reference Solution**: Fitting sine/cosine phasors over steady windows $[0.15,0.65)\ \mathrm{s}$ and $[0.95,1.45)\ \mathrm{s}$ ($8000$ samples each), the $1\ \mathrm{kHz}$ ideal frontal gain $2\sin(2\pi\times1000\tau)\approx0.3643$ times $0.25$ yields amplitude $\approx 0.09108$.

In the $1.6\ \mathrm{kHz}$ rear segment, uncalibrated subtraction leaks $0.01\times0.25=0.00250$ ($-40.0\ \mathrm{dB}$ vs. single mic). Compared cross-frequency against $1\ \mathrm{kHz}$ frontal output ($0.09157$) this gives $-31.28\ \mathrm{dB}$ (matching Worked Example 3-1 at $1\ \mathrm{kHz}$); properly normalized to the $1.6\ \mathrm{kHz}$ frontal mainlobe ($|B_{\mathrm{front}}(1.6\ \mathrm{kHz})|=|1-1.01e^{-\mathrm{j}2\phi_{\mathrm d}(1.6\ \mathrm{kHz})}|\approx0.58080$), the same-frequency null depth is **$-35.28\ \mathrm{dB}$**. Dividing by $1.01$ restores exact rear cancellation:

| Evaluated File & Steady Scoring Window | Floating-Point Tone Amplitude | WAV (PCM16) Readback Fitted Amplitude |
|---|---:|---:|
| Target reference / Known-gain calibrated, front $1\ \mathrm{kHz}$ | $0.09108$ | $0.09108$ |
| $1\%$ gain-mismatched output, front $1\ \mathrm{kHz}$ | $0.09157$ | $0.09157$ |
| $1\%$ gain-mismatched output, rear $1.6\ \mathrm{kHz}$ | $0.00250$ | $0.00250$ |
| Target reference / Known-gain calibrated, rear $1.6\ \mathrm{kHz}$ | $0$ (machine epsilon) | $0$ |

<a id="e03-13"></a>

#### E03-13: When the Reference Microphone Is Noisy, Why Does a Smaller Residual Still Give the Wrong Gain?

Consider a noiseless-output channel $y_i=2s_i$ ($g=2$) where only a noisy reference $z_i=s_i+e_i$ (independent error $e_i$) is available. Estimate $\hat g$ via Eq. (3-12) from the four equal-weight observations below:

| Observation $i$ | Clean Input $s_i$ | Reference Noise $e_i$ | Observed Reference $z_i$ | Output $y_i$ |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $0.5$ | $1.5$ | $2$ |
| $2$ | $1$ | $-0.5$ | $0.5$ | $2$ |
| $3$ | $-1$ | $0.5$ | $-0.5$ | $-2$ |
| $4$ | $-1$ | $-0.5$ | $-1.5$ | $-2$ |

All amplitudes share one unit and $g$ is dimensionless. Compute $\hat g$, fitted residuals, squared norm, and orthogonality to $\vec z$; compare with the residual using true gain $2$. Does repeating these four rows $100$ times remove the bias?

**Reference Solution**:

1. **Noise cross-terms cancel in numerator while noise energy persists in denominator**: Since $\sum s_i e_i=0$, $\sum s_i^2=4$, and $\sum e_i^2=1$, Eq. (3-12) gives

    $$\begin{aligned}
    \vec z^H\vec y&=1.5\times2+0.5\times2\\
    &\quad+(-0.5)\times(-2)+(-1.5)\times(-2)=8,\\
    \vec z^H\vec z&=1.5^2+0.5^2+(-0.5)^2+(-1.5)^2=5,\\
    \hat g&=\frac{8}{5}=1.6.
    \end{aligned}$$

    Clean $\vec s$ would give $8/4=2$; noisy $\vec z$ adds $\sum e_i^2=1$ to the denominator, biasing OLS down to $1.6$.

2. **Smaller training residual does not mean true gain recovery**: Predicting $1.6\vec z=[2.4,0.8,-0.8,-2.4]^\top$ gives

    $$\begin{aligned}
    \vec r&=\vec y-1.6\vec z=[-0.4,1.2,-1.2,0.4]^\top,\\
    \|\vec r\|_2^2&=0.16+1.44+1.44+0.16=3.2,\\
    \vec z^H\vec r&=1.5\times(-0.4)+0.5\times1.2\\
    &\quad+(-0.5)\times(-1.2)+(-1.5)\times0.4=0.
    \end{aligned}$$

    Multiplying $\vec z$ by true $g=2$ yields error $-2\vec e=[-1,1,-1,1]^\top$ with squared norm $4>3.2$. OLS minimizes prediction error from noisy $z$ rather than structural parameter error in $y=gs$.

3. **Stacking observations never cures errors-in-variables bias**: Repeating $100\times$ gives $800/500=1.6$. For zero-mean uncorrelated $z=s+e$, $y=gs$ with $P_s=\mathbb{E}[|s|^2]>0$ and $P_e=\mathbb{E}[|e|^2]$:

    $$\begin{aligned}
    \mathbb{E}[z^*y]&=g\,\mathbb{E}[(s+e)^*s]=gP_s,\qquad
    \mathbb{E}[|z|^2]=P_s+P_e,\\
    g_{\mathrm{ratio}}
    &=\frac{\mathbb{E}[z^*y]}{\mathbb{E}[|z|^2]}
    =\frac{gP_s}{P_s+P_e}.
    \end{aligned}\tag{3-17}$$

    Large-sample OLS converges to $g_{\mathrm{ratio}}=2/1.25=1.6$ (ratio of expectations differs from finite-sample expectation of a ratio). Removing the bias requires high reference SNR ($P_e\ll P_s$) or total least squares ([Appendix C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1)) / instrumental variables.

<a id="e03-14"></a>

#### E03-14: From Coplanar Mirroring to Near-Planar Full Rank — How Does Out-of-Plane Height Govern Normal Sensitivity?

Four synchronized ideal mics sit at $(0,0,0)$, $(0.04,0,0)$, $(0,0.04,0)$, and $(0,0,h)\ \mathrm{m}$ with Mic 0 as reference; mirror directions are $\vec u_\pm=(0.3,0.4,\pm\sqrt{0.75})^\top$ with true $\vec u_+$.

Complete three tasks: (1) check TDOAs and rank for $h=0$ (coplanar 3-mic array); (2) evaluate $\operatorname{rank}(\mathbf G)$, $\kappa_2(\mathbf G)$, third TDOA, and mirror TDOA gap for $h=0.04,0.004,0.0004\ \mathrm{m}$; (3) keeping horizontal TDOAs exact and adding $+1\ \mathrm{\mu s}$ to the third TDOA, evaluate the **unconstrained linear inverse** via Eq. (3-5) and explain why it cannot serve directly as a unit direction.

**Reference Solution**:

1. **Coplanar degeneracy ($h=0$) vs. four height regimes**: At $h=0$, both horizontal baselines project onto $0.012\ \mathrm{m}$ and $0.016\ \mathrm{m}$ for both $\vec u_\pm$, giving identical TDOAs $[-34.99,-46.65]\ \mathrm{\mu s}$ with $\operatorname{rank}(\mathbf G)=2$. Adding Mic 3 at $h>0$ yields $\mathbf G=\operatorname{diag}(0.04,0.04,h)$ (rank $3$, $\kappa_2=0.04/h$, $\tau_z=-h\sqrt{0.75}/343$, mirror gap $2h\sqrt{0.75}/343$):

    | 4th Mic Height $h$ (mm) | $\operatorname{rank}(\mathbf G)$ | Condition Number $\kappa_2(\mathbf G)$ | True 3rd TDOA (μs) | Upper/Lower Mirror TDOA Gap (μs) |
    |---:|---:|---:|---:|---:|
    | $0$ (purely planar) | $2$ | $\infty$ (singular) | No 3rd baseline | $0$ |
    | $40$ | $3$ | $1$ | $-100.99$ | $201.99$ |
    | $4$ | $3$ | $10$ | $-10.10$ | $20.20$ |
    | $0.4$ | $3$ | $100$ | $-1.01$ | $2.02$ |

    Every $10\times$ drop in $h$ shrinks the physical mirror margin $10\times$, reaching $0$ at $h=0$ (non-coplanarity removes broadband delay mirrors; high-frequency narrowband operation must still check Eq. (3-6) for aliasing).

2. **Unconstrained normal error amplification**: With $\Delta\vec\tau=(0,0,10^{-6})^\top\ \mathrm{s}$, Eq. (3-5) in §3.2.1 gives $\Delta u_{z,\mathrm{lin}}=-c\,\Delta\tau_z/h$ (using $c\Delta\tau_z=0.343\ \mathrm{mm}$):

    | 4th Mic Height $h$ (mm) | $\Delta u_{z,\mathrm{lin}}$ from $+1\ \mathrm{\mu s}$ | Unconstrained $\hat u_{z,\mathrm{lin}}$ | Squared Norm $\lVert\hat{\vec u}_{\mathrm{lin}}\rVert_2^2$ |
    |---:|---:|---:|---:|
    | $40$ | $-0.0086$ | $0.8575$ | $0.9852$ |
    | $4$ | $-0.0858$ | $0.7803$ | $0.8588$ |
    | $0.4$ | $-0.8575$ | $0.0085$ | $0.2501$ |

    At $h=0.4\ \mathrm{mm}$, a $1\ \mathrm{\mu s}$ jitter shifts $u_z$ by $0.8575$. Differentiating $u_z=\sin\phi_{\mathrm{el}}$ relates small normal perturbations ($|\Delta u_z|\ll\cos\phi_{\mathrm{el}}$) to elevation error:

    $$\begin{aligned}
    u_z&=\sin\phi_{\mathrm{el}}
    \implies\mathrm{d}u_z=\cos\phi_{\mathrm{el}}\,\mathrm{d}\phi_{\mathrm{el}},\\
    \delta\phi_{\mathrm{el}}
    &\approx\frac{\delta u_z}{\cos\phi_{\mathrm{el}}}
    =-\frac{c\,\Delta\tau_z}{h\cos\phi_{\mathrm{el}}}.
    \end{aligned}$$

    At $\phi_{\mathrm{el}}=\arcsin(\sqrt{0.75})=60^\circ$, $1/\cos 60^\circ=2$ doubles angular error further, with a second singularity near zenith/nadir ($|\phi_{\mathrm{el}}|\to90^\circ$).

3. **Why unit-sphere constraint $\|\vec u\|_2=1$ matters**: Exact horizontal TDOAs fix $\hat u_x=0.3,\hat u_y=0.4$, allowing only $\hat u_z=\pm 0.8660$. Yet at $h=0.4\ \mathrm{mm}$ the unconstrained norm squared drops to $0.2501$, and $-1\ \mathrm{\mu s}$ yields $\hat u_{z,\mathrm{lin}}\approx1.7235>1$. Naively dividing by norm would distort accurate $(0.3,0.4)$, so practical 3D localizers enforce $\|\vec u\|_2=1$ weighted by noise covariance and flag $\hat u_x^2+\hat u_y^2>1$. See Figure 46 in §3.2.1 for the log–log sensitivity and mirror TDOA gap plots.

<a id="e03-15"></a>

#### E03-15: Allowing Unknown Per-Frequency Source Amplitudes — Can Multiple Frequencies Still Separate Aliased Directions?

Using [E03-08](#e03-08)'s 6-mic ring ($r=0.0375\ \mathrm{m}$, reference at $(r,0,0)$), fix the horizontal aliased pair constructed at the **$8\ \mathrm{kHz}$ wavelength** (keeping geometric unit vectors fixed across frequencies):

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

where $b=(343/8000)/(\sqrt{3}r)\approx0.6601$ and $a=\sqrt{1-b^2}\approx0.7512$. Allowing unknown per-frequency source complex amplitudes, evaluate normalized residuals at $4\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$ via Eq. (3-8) in §3.2.2, verify floating-point and PCM16 residuals on synthetic 6-channel WAVs, and construct an octave-spaced ULA counterexample.

**Reference Solution**:

1. **Per-channel phase-difference cycles at $8\ \mathrm{kHz}$ vs. $4\ \mathrm{kHz}$**: With $\vec u-\vec v=(0,2b,0)^\top$, cycle differences $\vec b_m^\top(\vec u-\vec v)/\lambda_f$ across $m=0,\dots,5$ are:

    | Frequency | Per-Channel Phase Difference (cycles) | Elementwise Steering Ratio $a_m(f,\vec u)/a_m(f,\vec v)$ |
    |---|---|---|
    | $8\ \mathrm{kHz}$ | $[0,1,1,0,-1,-1]$ | $[1,1,1,1,1,1]$ |
    | $4\ \mathrm{kHz}$ | $[0,1/2,1/2,0,-1/2,-1/2]$ | $[1,-1,-1,1,-1,-1]$ |

    At $8\ \mathrm{kHz}$ every difference is an integer cycle so the steering vectors coincide; at $4\ \mathrm{kHz}$, four channels flip sign ($-1$), preventing any single scalar from matching $\vec a(f,\vec v)$ to $\vec a(f,\vec u)$.

2. **Hand calculation via Eq. (3-8)**: With $\|\vec a_t\|_2^2=\|\vec a_c\|_2^2=6$, testing $\vec v$ at $4\ \mathrm{kHz}$ yields $\vec a_c^H\vec a_t=1-1-1+1-1-1=-2$, $\hat\beta=-1/3$, $\rho_f=1/3$, $\rho_f^2=1/9$, and $\epsilon_f=8/9$. At $8\ \mathrm{kHz}$, $\vec a_c^H\vec a_t=6$, giving $\hat\beta=1,\rho_f^2=1,\epsilon_f=0$:

    | Frequency (kHz) | Candidate Direction | Normalized Coherence Power $\rho_f^2$ | Normalized Residual $\epsilon_f$ |
    |---:|---|---:|---:|
    | $4$ | True direction $\vec u$ | $1$ | $0$ |
    | $4$ | Aliased candidate $\vec v$ | $1/9$ | $8/9$ |
    | $8$ | True direction $\vec u$ | $1$ | $0$ |
    | $8$ | Aliased candidate $\vec v$ | $1$ | $0$ |

    See Figure 47 in §3.2.2 for the ring geometry and dual-frequency coherence scan.

3. **Six-channel synthetic audio verification**: The companion [geometry audio generator](../codes/chapters/ch03/examples/generate_geometry_audio.py) and [dual-tone phasor kernel](../codes/chapters/ch03/core/geometry_audio.py) synthesize three $32\ \mathrm{kHz}$, $2\ \mathrm{s}$ dual-tone ($4/8\ \mathrm{kHz}$) WAVs (stereo soundcards may downmix 6-channel files):

    - [Center source reference: mono](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
    - [Direction $\vec u$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
    - [Direction $\vec v$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

    Over steady window $[0.15,1.85)\ \mathrm{s}$ (integer-cycle equivalence applies to steady carrier phase, whereas ramps still carry true delays), fitting measured phasors and evaluating Eq. (3-8) against $\vec v$ matches analytical values closely (full intermediates in the [companion audio manifest](../codes/chapters/ch03/geometry_audio/MANIFEST.json)):

    | Frequency (kHz) | Ideal Analytical Residual | Floating-Point Residual | PCM16 Readback Residual |
    |---:|---:|---:|---:|
    | $4$ | $8/9\approx0.8889$ | $0.8889$ | $0.8889$ |
    | $8$ | $0$ | $\approx1.6\times10^{-24}$ | $\approx3.9\times10^{-9}$ |

    At $8\ \mathrm{kHz}$, the PCM16 residual ($\approx 3.9\times10^{-9}$) sits at the 16-bit quantization floor of true candidate $\vec u$ ($\approx 3.5\text{--}3.9\times10^{-9}$), while $4\ \mathrm{kHz}$ separates the residual cleanly to $8/9$.

4. **Octave ULA counterexample**: On a 4-mic ULA with $d=0.1\ \mathrm{m}$ ($x_m=0.1m$) and directions $\sin\theta_\pm=\pm0.8575$ ($\pm59.04^\circ$), adjacent path difference is $0.1715\ \mathrm{m}$. At $2\ \mathrm{kHz}$ ($\lambda=0.1715\ \mathrm{m}$) and octave $4\ \mathrm{kHz}$ ($\lambda=0.08575\ \mathrm{m}$), sensor $m$ shifts by $m$ and $2m$ cycles, leaving $\epsilon_f=0$ at both bins. Adding a non-commensurate bin ($1\ \mathrm{kHz}$ gives $m/2$ cycles, ratio $[1,-1,1,-1]$, $\rho_f=0,\epsilon_f=1$) resolves the tie.

<a id="e03-16"></a>

#### E03-16: Can Known Source Directions Separate Microphone Coordinates from a Fixed Channel Delay?

Reference Mic 0 sits at the origin while Mic 1 sits at unknown 3D baseline $\vec b=(b_x,b_y,b_z)^\top$ ($\mathrm{m}$) with constant relative delay $\delta_t$ ($\delta_t>0$ means extra lag, zero clock drift, $c=343\ \mathrm{m/s}$).

Calibration sources from known directions $+x,-x,+y,+z$ yield signed TDOAs $\tau_q=t_{1,q}-t_{0,q}$ generated from true $\vec b=(0.04,0.03,0.02)^\top\ \mathrm{m}$ and $\delta_t=20\ \mathrm{\mu s}$ (invert using directions, TDOAs, and $c$ only):

| Known Training Direction | Observed $\tau_q$ (μs) |
|---|---:|
| $+x$ | $-96.62$ |
| $-x$ | $+136.62$ |
| $+y$ | $-67.46$ |
| $+z$ | $-38.31$ |

Complete three tasks: (1) form the linear calibration system for $(\vec b,\delta_t)$, invert all four unknowns, and predict TDOA on held-out direction $(0.6,0.8,0)^\top$; (2) replace training directions with azimuths $0^\circ,90^\circ,180^\circ,270^\circ$ at common elevation $30^\circ$, check ranks of $\mathbf U$ and $\mathbf D$, and determine whether $b_z$ and $\delta_t$ separate; (3) verify PCM16 phase inversion on $500\ \mathrm{Hz}$ audio.

**Reference Solution**:

1. **Augmented linear model and opposite-direction elimination**: Adding constant hardware lag $\delta_t$ to Eq. (3-1), setting $\ell_t=c\delta_t$ ($\mathrm{m}$), and collecting $\vec p_{\mathrm{cal}}=(b_x,b_y,b_z,\ell_t)^\top\in\mathbb{R}^4$:

    $$\begin{aligned}
    \tau_q&=-\frac{\vec u_q^\top\vec b}{c}+\delta_t,\qquad
    \ell_t=c\delta_t,\\
    \vec p_{\mathrm{cal}}&=(b_x,b_y,b_z,\ell_t)^\top,\qquad
    \mathbf D=[-\mathbf U,\vec 1_Q],\\
    \mathbf D\vec p_{\mathrm{cal}}&=c\vec\tau.
    \end{aligned}\tag{3-18}$$

    Row $q$ of $\mathbf U\in\mathbb{R}^{Q\times3}$ is $\vec u_q^\top$, and dimensionless $\mathbf D$ keeps condition number invariant to time units. Adding and subtracting $\tau_{+x}=-b_x/c+\delta_t$ and $\tau_{-x}=+b_x/c+\delta_t$ isolates $\delta_t$ and $b_x$ (unrounded double precision):

    $$\begin{aligned}
    \delta_t&=\frac{\tau_{+x}+\tau_{-x}}{2}=20\ \mathrm{\mu s},\qquad
    \ell_t=c\delta_t=0.00686\ \mathrm{m},\\
    b_x&=\frac{c}{2}(\tau_{-x}-\tau_{+x})=0.04\ \mathrm{m},\\
    b_y&=c(\delta_t-\tau_{+y})=0.03\ \mathrm{m},\\
    b_z&=c(\delta_t-\tau_{+z})=0.02\ \mathrm{m}.
    \end{aligned}$$

    The four-row design matrix

    $$\mathbf D=\begin{bmatrix}
    -1&0&0&1\\
    1&0&0&1\\
    0&-1&0&1\\
    0&0&-1&1
    \end{bmatrix}$$

    has $\operatorname{rank}(\mathbf D)=4$ and $\kappa_2(\mathbf D)\approx3.23$. On held-out $(0.6,0.8,0)^\top$, projection $0.048\ \mathrm{m}$ predicts $\tau=-0.048/343+20\ \mathrm{\mu s}\approx-119.94\ \mathrm{\mu s}$.

    Conversely, omitting $\delta_t$ ($\delta_t=0$) keeps $b_x=0.04\ \mathrm{m}$ via $\pm x$ symmetry but absorbs $c\delta_t=6.86\ \mathrm{mm}$ into single-sided $y,z$, misestimating $(0.04,0.0231,0.0131)\ \mathrm{m}$.

2. **Augmented rank deficiency at common $30^\circ$ elevation**: Every direction shares $u_{q,z}=\sin 30^\circ=1/2$:

    $$\mathbf U=\begin{bmatrix}
    0&\sqrt{3}/2&1/2\\
    \sqrt{3}/2&0&1/2\\
    0&-\sqrt{3}/2&1/2\\
    -\sqrt{3}/2&0&1/2
    \end{bmatrix}.$$

    Although $\operatorname{rank}(\mathbf U)=3$, column 3 of $\mathbf D=[-\mathbf U,\vec 1_4]$ equals $-1/2$ times column 4, dropping $\operatorname{rank}(\mathbf D)=3<4$.

    Raising $b_z$ by $10\ \mathrm{mm}$ and $\ell_t$ by $5\ \mathrm{mm}$ (spurious $(0.04,0.03,0.03)\ \mathrm{m}$ with $\delta_t\approx34.58\ \mathrm{\mu s}$) shifts every $30^\circ$-elevation path by $-(1/2)\times10+5=0$, so adding azimuths on the same cone never separates $b_z$ from $\delta_t$. Similarly, any common timing bias across all runs leaves zero held-out residual and requires an independent hardware reference ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)).

3. **Overdetermined least-squares kernel and $500\ \mathrm{Hz}$ audio verification**: For $Q\ge4$ noisy directions, solve via equal-weight least squares (implemented in the [anchored baseline calibration module](../codes/chapters/ch03/core/baseline_calibration.py), rejecting rank deficiency explicitly):

    $$\begin{aligned}
    \hat{\vec p}_{\mathrm{cal}}
    &=\underset{\vec v\in\mathbb{R}^4}{\arg\min}
    \|\mathbf D\vec v-c\vec\tau\|_2^2,\\
    \hat{\vec b}&=\hat{\vec p}_{\mathrm{cal},1:3},\qquad
    \hat\delta_t=\frac{\hat p_{\mathrm{cal},4}}{c},\\
    \hat{\vec\tau}&=\mathbf D\hat{\vec p}_{\mathrm{cal}}/c,\qquad
    \vec r_\tau=\vec\tau-\hat{\vec\tau}.
    \end{aligned}\tag{3-19}$$

    Under i.i.d. TDOA variance $\sigma_\tau^2\mathbf I_Q$, estimation covariance and perturbation bound follow from $\sigma_{\min}(\mathbf D)$:

    $$\begin{aligned}
    \operatorname{Cov}(\hat{\vec p}_{\mathrm{cal}})
    &=c^2\sigma_\tau^2\,(\mathbf D^\top\mathbf D)^{-1},\\
    \|\Delta\vec p_{\mathrm{cal}}\|_2
    &\le\frac{c}{\sigma_{\min}(\mathbf D)}\|\Delta\vec\tau\|_2.
    \end{aligned}$$

    The companion [baseline audio generator](../codes/chapters/ch03/examples/generate_baseline_audio.py) and [continuous-tone phasor kernel](../codes/chapters/ch03/core/baseline_audio.py) synthesize six $16\ \mathrm{kHz}$, $2\ \mathrm{s}$, $500\ \mathrm{Hz}$ WAVs:

    - [Source reference: mono](../codes/chapters/ch03/baseline_audio/baseline_source.wav)
    - [$+x$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_px.wav)
    - [$-x$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_nx.wav)
    - [$+y$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_py.wav)
    - [$+z$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_pz.wav)
    - [Held-out direction: stereo](../codes/chapters/ch03/baseline_audio/baseline_heldout.wav)

    Unwrapped phase inversion from $-\operatorname{Arg}(z_1 z_0^*)\in(-\pi,\pi]$ over all directions requires

    $$\begin{aligned}
    |\tau_{\max}|&=\frac{\|\vec b\|_2}{c}+|\delta_t|
    <\frac{1}{2f_{\mathrm{cal}}}\\
    &\Longleftrightarrow\quad
    f_{\mathrm{cal}}<\frac{1}{2\bigl(\|\vec b\|_2/c+|\delta_t|\bigr)}.
    \end{aligned}$$

    With $\|\vec b\|_2\approx5.385\ \mathrm{cm}$ and $|\delta_t|=20\ \mathrm{\mu s}$, $|\tau_{\max}|\approx177.0\ \mathrm{\mu s}$ and **$f_{\mathrm{cal}}<2824.8\ \mathrm{Hz}$**, giving ample margin for $500\ \mathrm{Hz}$ (half-period $1\ \mathrm{ms}$).

    Over integer-cycle steady window $[0.15,1.85)\ \mathrm{s}$ ($850$ cycles), extracting $\tau=-\operatorname{Arg}(z_1 z_0^*)/(2\pi\times500)$ and solving Eq. (3-19) recovers all four unknowns within $<3\ \mathrm{\mu m}$ and $<1\ \mathrm{ns}$ (full intermediates in the [companion audio manifest](../codes/chapters/ch03/baseline_audio/MANIFEST.json)):

    | Inverted Parameter | True / Floating-Point Inversion | PCM16 Readback Inversion |
    |---|---:|---:|
    | $b_x$ (mm) | $40.000$ | $39.997$ |
    | $b_y$ (mm) | $30.000$ | $30.001$ |
    | $b_z$ (mm) | $20.000$ | $20.000$ |
    | $\delta_t$ (μs) | $20.000$ | $20.000$ |

    On held-out $(0.6,0.8,0)^\top$, PCM16 prediction and measurement both round to $-119.94\ \mathrm{\mu s}$, within $2.1\ \mathrm{ns}$ of truth (prediction error $1.92\ \mathrm{ns}$, measurement error $2.06\ \mathrm{ns}$, difference $0.14\ \mathrm{ns}$).

<a id="e03-17"></a>

#### E03-17: Why Does a Rigid Enclosure Bias Angles Inverted with a Free-Field Steering Vector?

Flush-mount two ideal omnidirectional mics diametrically opposite on a rigid sphere of radius $a=5\ \mathrm{cm}=0.05\ \mathrm{m}$ (diameter $2a=10\ \mathrm{cm}$): Mic 0 at $(-a,0,0)$ and Mic 1 at $(+a,0,0)$, $c=343\ \mathrm{m/s}$, with horizontal plane waves from $\theta\in\{20^\circ,30^\circ,45^\circ,60^\circ\}$.

Derive $\tau_{10}$ in the Rayleigh limit ($\kappa a\ll1$) and Woodworth regime ($\kappa a\gg1$), and compute free-field inversion biases and out-of-range critical angles. The companion [rigid-sphere scattering and vent-leak module](../codes/chapters/ch03/core/baffle_and_vent.py) checks the low-frequency limit via truncated spherical harmonics (`tau_10_sphere_s` divides principal phase by $-2\pi f$; cross-frequency comparisons require choosing phase unwrapping or time-domain arrival).

**Reference Solution**:

1. **Low-frequency $1.5\times$ expansion vs. high-frequency creeping arc**: Under $e^{-\mathrm{j}2\pi ft}$, rigid boundary condition $\partial p_{\mathrm{tot}}/\partial r=0$ at $r=a$ yields the normalized rigid-sphere radial weight $\tilde b_l(\kappa a)=b_l^{\mathrm{rigid}}(\kappa a)/(4\pi\mathrm{j}^l)=-\mathrm{j}/[(\kappa a)^2 h_l^{(2)\prime}(\kappa a)]$ using unified spherical order $l$ ([Appendix C §18.6.2 Eq. (18-20)](18_appendix-advanced-math.md#sec-18-6-2); [§5.8](05_beamforming.md#sec-5-8)).

    For $x=\kappa a\ll1$, differentiating $y_0(x)\sim-x^{-1}$ and $y_1(x)=-\cos x/x^2-\sin x/x\sim-x^{-2}$ gives $h_0^{(2)\prime}(x)\sim-\mathrm{j}x^{-2}$ and $h_1^{(2)\prime}(x)=j_1'(x)-\mathrm{j}y_1'(x)\sim-2\mathrm{j}x^{-3}$, yielding the first two low-frequency limits:

    $$\begin{aligned}
    \tilde b_0(\kappa a)&\approx\frac{-\mathrm{j}}{(\kappa a)^2(-\mathrm{j}(\kappa a)^{-2})}=1,\\
    \tilde b_1(\kappa a)&\approx\frac{-\mathrm{j}}{(\kappa a)^2(-2\mathrm{j}(\kappa a)^{-3})}
    =\frac{\kappa a}{2}.
    \end{aligned}$$

    Compared against free-field $j_1(\kappa a)\approx\kappa a/3$, the rigid dipole term $3\mathrm{j}\,\tilde b_1(\kappa a)\approx+\mathrm{j}\frac32\kappa a$ (vs. $+\mathrm{j}\kappa a$ in free space) magnifies low-frequency effective TDOA to **$1.5\times$** free space (Kuhn 1977, *JASA*; truncated series at $\theta=30^\circ$ gives $1.500$ at $20\ \mathrm{Hz}$ and $1.515$ at $200\ \mathrm{Hz}$).

    For $\kappa a\gg1$, consider the horizontal circular cross-section: the incident wavefront passes through the center $O$ and through $T=(-a\cos\theta,a\sin\theta)$ at the same instant because the radius $\overrightarrow{OT}$ is perpendicular to $\vec u=(\sin\theta,\cos\theta)$.

    The incident ray reaching $T$ along $-\vec u$ is therefore tangent to the sphere at $T$.

    Because the central angle between $T$ and shadowed Mic 0 at $(-a,0)$ is $\angle TOM_0=\theta$, the creeping wave hugs arc $T\to M_0$ of length $a\theta$ (lagging by $a\theta/c$) while illuminated Mic 1 at $(+a,0)$ leads by $a\sin\theta/c$ (Woodworth 1938; [Chapter 1 §1.2](01_problem-definition.md#sec-1-2)):

    $$\begin{aligned}
    \tau_{10,\mathrm{LF}}^{\mathrm{sphere}}(\theta)
    &\approx-\frac{3a\sin\theta}{c}\\
    &=1.5\,\tau_{10}^{\mathrm{free}}(\theta)
    \qquad(\kappa a\ll1),\\
    \tau_{10,\mathrm{HF}}^{\mathrm{Woodworth}}(\theta)
    &\approx-\frac{a(\theta+\sin\theta)}{c}
    \qquad(\kappa a\gg1),\\
    \hat\theta_{\mathrm{free}}(\tau_{10})
    &=\arcsin\!\left(-\frac{c\,\tau_{10}}{2a}\right).
    \end{aligned}\tag{3-20}$$

    For $\theta\in[-\pi/2,\pi/2]$ (radians), the high-frequency expansion factor $\frac12(1+\theta/\sin\theta)$ rises from $1.000\times$ at $0^\circ$ to $(1+\pi/2)/2\approx\mathbf{1.285\times}$ at $90^\circ$.

2. **Free-field overestimation and arcsine overflow**: Inverting with nominal diameter $2a=0.10\ \mathrm{m}$ yields:

    | True $\theta$ | Free-Field $\tau_{10}^{\mathrm{free}}$ (μs) | Low-Freq $\tau_{10,\mathrm{LF}}$ (μs) | Low-Freq Free-Field $\hat\theta_{\mathrm{LF}}$ | High-Freq $\tau_{10,\mathrm{HF}}$ (μs) | High-Freq Free-Field $\hat\theta_{\mathrm{HF}}$ |
    |---:|---:|---:|---|---:|---|
    | $20^\circ$ | $-99.71$ | $-149.57$ | $30.87^\circ$ ($+10.87^\circ$ bias) | $-100.74$ | $20.21^\circ$ ($+0.21^\circ$ bias) |
    | $30^\circ$ | $-145.77$ | $-218.66$ | $48.59^\circ$ ($+18.59^\circ$ bias) | $-149.21$ | $30.78^\circ$ ($+0.78^\circ$ bias) |
    | $45^\circ$ | $-206.15$ | $-309.23$ | Out of range (arg $1.061>1$) | $-217.57$ | $48.27^\circ$ ($+3.27^\circ$ bias) |
    | $60^\circ$ | $-252.49$ | $-378.73$ | Out of range (arg $1.299>1$) | $-278.90$ | $73.06^\circ$ ($+13.06^\circ$ bias) |

3. **Critical angles and broadband smearing**: Rayleigh TDOAs overflow $2a/c$ past $|\theta|>\arcsin(2/3)\approx\mathbf{41.81}^\circ$, and Woodworth TDOAs overflow past $|\theta|>\mathbf{63.37}^\circ$ ($\theta+\sin\theta=2$). For one talker at $30^\circ$, free-field inversion predicts $\approx48.6^\circ$ at low frequencies versus $\approx30.8^\circ$ at high frequencies, smearing broadband peaks and proving why rigid housings need scattering or measured manifolds.

<a id="e03-18"></a>

#### E03-18: Matched Within Tolerance at 1 kHz — Why Does Phase Diverge by 24.6° at 100 Hz?

Two MEMS mics spaced by $d=2\ \mathrm{cm}=0.02\ \mathrm{m}$ form a first-order cardioid DMA ($c=343\ \mathrm{m/s}$). Sealed front Mic 0 has high-pass corner $f_{c0}=25\ \mathrm{Hz}$; rear Mic 1 has a gasket micro-leak shifting its corner up to $f_{c1}=80\ \mathrm{Hz}$.

Under $e^{-\mathrm{j}2\pi ft}$: (1) write the causal first-order high-pass response and check $1\ \mathrm{kHz}$ QC sensitivity; (2) compute $100\ \mathrm{Hz}$ phase mismatch versus maximum acoustic propagation phase; (3) evaluate $100\ \mathrm{Hz}$ cardioid front-to-back ratio (FBR).

**Reference Solution**:

1. **Causal first-order high-pass model and $1\ \mathrm{kHz}$ QC blind spot**: Modeling gasket leak plus vent as a lumped RC high-pass filter (stable left-half-plane pole with $\mathrm{j}f/f_c$):

    $$\begin{aligned}
    H_{\mathrm{LF}}(f;f_c)
    &=\frac{\mathrm{j}(f/f_c)}{1+\mathrm{j}(f/f_c)},\\
    \bigl|H_{\mathrm{LF}}(f;f_c)\bigr|
    &=\frac{1}{\sqrt{1+(f_c/f)^2}},\\
    \arg H_{\mathrm{LF}}(f;f_c)
    &=\arctan\!\left(\frac{f_c}{f}\right),\\
    \Delta\phi_{\mathrm{vent}}(f)
    &=\arctan\!\left(\frac{f_{c1}}{f}\right)
    -\arctan\!\left(\frac{f_{c0}}{f}\right).
    \end{aligned}\tag{3-21}$$

    At $1000\ \mathrm{Hz}$, $|H_0|\approx0.9997$ and $|H_1|\approx0.9968$—only **$-0.025\ \mathrm{dB}$** level difference, invisible to standard $\pm1\ \mathrm{dB}$ or $\pm0.2\ \mathrm{dB}$ level gates even though $3.14^\circ$ phase mismatch already exists.

2. **$100\ \mathrm{Hz}$ phase error reaches $11.7\times$ acoustic phase**: At $100\ \mathrm{Hz}$, Mic 0 has magnitude $4/\sqrt{17}\approx0.9701$ and phase $14.04^\circ$; leaky Mic 1 drops to $5/\sqrt{41}\approx0.7809$ ($-1.89\ \mathrm{dB}$) while its phase leaps to $38.66^\circ$. By the arctangent difference identity:

    $$\begin{aligned}
    \Delta\phi_{\mathrm{vent}}(100\ \mathrm{Hz})
    &=\arctan\!\left(\frac{4}{5}\right)
    -\arctan\!\left(\frac{1}{4}\right)\\
    &=\arctan\!\left(\frac{4/5-1/4}{1+(4/5)(1/4)}\right)\\
    &=\arctan\!\left(\frac{11}{24}\right)
    \approx\mathbf{24.62}^\circ.
    \end{aligned}$$

    Across $d=2\ \mathrm{cm}$ at $100\ \mathrm{Hz}$, maximum travel time $58.31\ \mathrm{\mu s}$ spans only $\phi_{\mathrm d}=720^\circ/343\approx\mathbf{2.10}^\circ$. The parasitic gasket shift is **$11.73\times$** the true acoustic phase (equivalent to a spurious $684\ \mathrm{\mu s}$ lead).

3. **Cardioid beam reversal at $100\ \mathrm{Hz}$**: With one-way spacing phase $\phi_{\mathrm d}=4\pi/343\ \mathrm{rad}$ and cardioid $Y=X_0-e^{-\mathrm{j}\phi_{\mathrm d}}X_1$, matched flat sensors ($H_0=H_1=1$) have frontal gain $0.0733$ and matched sealed $25\ \mathrm{Hz}$ sensors have frontal gain $\mathbf{0.0711}$, both with exact rear null ($+\infty\ \mathrm{dB}$ FBR).

    With the leaky rear gasket, frontal gain $|H_0-H_1 e^{-\mathrm{j}2\phi_{\mathrm d}}|$ becomes **$0.3621$** while rear leakage $|H_0-H_1|$ rises to **$0.4167$**—**rear sensitivity overtakes frontal sensitivity**, flipping FBR negative to **$-1.22\ \mathrm{dB}$**. Production lines for differential or superdirective wearables and conference mics must therefore add a $100\text{--}125\ \mathrm{Hz}$ relative gain–phase gate to catch leaky seals (see [Exercises and Audio Overview](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and [First-Order DMA Gain Mismatch and Calibration](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#61-inverted-polarity-and-first-order-differential-gain-mismatch-main-manifest-8-wavs-e03-12-e10-09)).

---

> 📄 Page Info: 9 figures | [Back to Overview](00_overview.md)
