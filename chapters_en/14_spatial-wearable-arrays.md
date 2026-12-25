🌐 [简体中文](../chapters/14_spatial-wearable-arrays.md) ｜ **English**

> **Chapter 14 · Extended Topic III (Spatial & Wearable Arrays)** | [Overview](00_overview.md) | Previous: [Chapter 13](13_distributed-enhancement.md) | Next: [Chapter 15](15_target-extraction-diarization.md) | Reference: [Appendix A](16_appendix-symbols-math.md) · [Appendix C](18_appendix-advanced-math.md)

---

## Chapter 14: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays

> **Dual-Track Reading Guide**: Unmarked subsections form the core track—walking through tetrahedral FOA encoding, head-tracked rotation and DirAC, wearable BSM-MagLS and reference mixing, and wind-robust air–bone fusion plus microsecond Hear-Through. Subsections marked `[★★ Advanced]` or `[★★★ Specialized]` house real-SH and SN3D/ACN conventions, open/rigid-sphere modal weights, the diffuseness bound proof, HOA $\max\text{-}r_E$ decoding, alternating-projection monotonic descent, HOA/BSM-MagLS comparison, and cross-modal MVDR/MMSE derivations; skip them on a first pass and return on demand.

<a name="sec-14-1"></a>

### 14.1 From Mono Speech Enhancement to Panoramic Spatial Capture and Wearable Audition

#### Unifying Both Ends Under the Same Physical Wave Equations

The tabletop circular arrays, linear soundbars, and ceiling conference arrays studied earlier mostly pursue a single mono objective: extract one distant talker cleanly for ASR or telephony. In panoramic spatial recording, Extended Reality (XR) headsets, smart glasses, True Wireless Stereo (TWS) earbuds, and digital hearing aids, however, two fundamental shifts occur.

First, **the desired output is no longer a directionally flattened mono waveform, but a 3D sound field or binaural ear-canal signal preserving externalized envelopment**. Whether encoding First-Order Ambisonics (FOA) from a compact four-capsule tetrahedron or synthesizing eardrum pressures from microphones on eyeglass frames, spatial filtering must preserve Interaural Time Differences (ITDs), Interaural Level Differences (ILDs), and diffuse ambience. When the wearer rotates their head, virtual sound images must counter-rotate smoothly so sources stay world-locked.

Second, **wearable form factors impose drastically different physical constraints and interference mechanisms**. A TWS earbud shell typically spans under $2\ \mathrm{cm}$—far smaller than low- and mid-frequency acoustic wavelengths. Strong head and pinna scattering invalidates free-field plane-wave steering vectors, while millimeter-scale turbulent wind buffeting outdoors readily swamps exposed air-conduction microphones.

At the same time, enabling active Hear-Through (Transparency Mode) exposes a severe delay bottleneck: even $2\ \mathrm{ms}$ of end-to-end processing latency causes electro-acoustic playback to interfere with passive leakage past the eartip, carving comb notches across the speech band. To overcome exposed air-mic limits, modern hearables pair outer microphones with occluded in-ear or bone-conduction sensors via cross-modal statistical fusion.

| Application Form Factor | Typical Sensor Suite | Target Output | Core Physical & Engineering Bottlenecks |
|---|---|---|---|
| Compact panoramic capture | Tetrahedral $4$-capsule spherical array | Orthonormal spherical harmonic streams & parametric scene metadata | High-frequency spatial aliasing, open-sphere radial nulls, multi-source interference bias |
| Smart glasses / XR headset pickup | $4$–$6$ irregular MEMS mics across temples and nose bridge | Binaural Signal Matching (BSM) or steerable beams | High-frequency phase wrapping inducing magnitude notches, head-shadow scattering |
| Binaural hearing-aid collaboration | $2$ mics per left/right earhook + wireless binaural link | Low-noise binaural audio preserving binaural cues | Single-target beamformers collapsing diffuse background noise into an in-head point source |
| TWS voice calls & Hear-Through | Outer dual air mics + occluded in-ear mic / bone VPU | Wind-robust own-voice uplink & natural Hear-Through | Spatially incoherent wind buffeting, high-frequency bone-conduction roll-off, leakage comb filtering |

Despite diverse form factors, all four systems share the same pressure–velocity wave equations, aperture-constrained spatial matching, and multi-sensor statistical fusion. This chapter moves step by step from 3D spherical harmonic capture and parametric intensity coding, through wearable binaural matching and interaural coherence preservation, to wind-robust cross-modal own-voice fusion and Hear-Through comb filtering.

#### Core Terminology and Prerequisite Roadmap

Rather than fronting a long glossary of acronyms, this chapter unfolds as a **four-act progression** where each term enters alongside its physical scene:

1. **Act I (§14.2): Panoramic capture and spherical-harmonic encoding**—picking four non-adjacent corners of a cube to decouple tetrahedral capsules into First-Order Ambisonics (FOA), and comparing open-sphere nulls against rigid-sphere scattering.
2. **Act II (§§14.3–14.4): Head-tracked rotation, intensity coding, and loudspeaker decoding**—seeing why turning your head left $+90^\circ$ requires the inverse matrix $\mathbf R^\top$, separating direct flux from diffuse reverberation via DirAC, and scaling to Higher-Order Ambisonics (HOA) playback.
3. **Act III (§§14.5–14.7): Wearable BSM-MagLS and externalized binaural space**—understanding why rigid high-frequency phase matching collapses magnitude toward zero, recovering loudness on the MagLS circle, and restoring out-of-head ambience with reference mixing $\beta$.
4. **Act IV (§§14.8–14.10): Wind-robust air–bone fusion and microsecond Hear-Through**—explaining why superdirective subtraction amplifies millimeter-scale wind turbulence, fusing outer air and inner bone sensors across bands, and quantifying $2\ \mathrm{ms}$ comb-filter notches.

On a first pass, open the interactive [Pipeline, Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en) to drag Hear-Through delay and head-yaw sliders live. Review [Chapter 1, §1.2](01_problem-definition.md#sec-1-2), [Chapter 2, §2.3](02_basics-signal-model.md#sec-2-3), [Chapter 5, §§5.4–5.5](05_beamforming.md#sec-5-4), and [Chapter 0, §0.1/§0.4](00_math-foundations.md#sec-0-1) as needed; $\mathrm{SO}(3)$ rotations and spherical harmonics appear in [Appendix C, §18.1](18_appendix-advanced-math.md#sec-18-1) and [§18.6](18_appendix-advanced-math.md#sec-18-6).

Throughout this chapter we use the book's forward Fourier kernel $e^{-\mathrm{j}2\pi f t}$ and conjugate inner-product beamformer output $y = \vec w^H \vec x$. This convention corresponds to the positive-frequency phasor factor $e^{+\mathrm{j}\omega t}$, with angular frequency $\omega = 2\pi f$ and wavenumber $\kappa = \omega / c$.

<a name="sec-14-2"></a>

### 14.2 First-Order Ambisonics (FOA) and Tetrahedral Array Encoding

Picture wrapping a transparent globe around the array center. Any 3D sound field arriving from all directions decomposes into standard **"directional petal templates"** (spherical harmonics) painted on that globe, much like musical chords decompose into pure sine harmonics. Order $0$ is a single uniform sphere **$W$** recording total omnidirectional pressure; order $1$ adds three orthogonal figure-of-eight petals **$X$ (front–back), $Y$ (left–right), and $Z$ (up–down)** recording which way sound pushes. Together, these four channels form **First-Order Ambisonics (FOA)**, enough to rotate an entire 3D scene or aim virtual microphones anywhere.

Stacking sharper higher-order petals ($l = 2, 3, \ldots, N$) yields $(N+1)^2$ channels known as **Higher-Order Ambisonics (HOA)**, sharpening spatial resolution at the cost of more capsules and heavier low-frequency equalization. The `[★★★ Specialized]` subsection right below documents coordinate and scaling conversions needed for code; on a first read, note the $W/X/Y/Z$ definitions in Eqs. (14-1)–(14-2) and move straight to tetrahedral encoding.

#### Spherical Angles, First-Order Real Spherical Harmonics, and SN3D / ACN Conventions [★★★ Specialized]

Before modeling 3D spatial sound capture, align the three coordinate conventions encountered across this book (visualized geometrically in [Chapter 0, §0.1, Fig. 88](00_math-foundations.md#sec-0-1)):

| Coordinate Convention | Right-Handed Axes | Azimuth & Elevation Definition | Conversion to Chapter 14 $\theta$ |
|---|---|---|---|
| **Ambisonic / `SOFA` listener-local** (this chapter; AmbiX / ISO / AES69) | $+x$ front, $+y$ left, $+z$ up | $\theta \in (-\pi, \pi]$ counter-clockwise from $+x$ toward $+y$; elevation $\phi \equiv \phi_{\mathrm{el}} \in [-\pi/2, \pi/2]$ upward | Chapter baseline angle $\theta$ |
| **Planar array broadside** ([Chapter 3, §3.1](03_array-geometry.md#sec-3-1) / [Appendix A, §16.1](16_appendix-symbols-math.md#sec-16-1)) | $+y_{\mathrm{book}}$ broadside front, $+x_{\mathrm{book}}$ right, $+z_{\mathrm{book}}$ up | $\theta_{\mathrm{book}}$ clockwise from $+y_{\mathrm{book}}$ | $[x, y, z]^\top = [y_{\mathrm{book}}, -x_{\mathrm{book}}, z_{\mathrm{book}}]^\top$, $\theta \equiv -\theta_{\mathrm{book}} \pmod{360^\circ}$ |
| **Same-basis mathematical SH** ([Appendix C, §18.1.1 Eq. (18-1)](18_appendix-advanced-math.md#sec-18-1-1) / [Chapter 5, §5.8](05_beamforming.md#sec-5-8)) | Unrotated planar-array Cartesian basis | Mathematical azimuth $\alpha$ counter-clockwise from $+x_{\mathrm{book}}$ toward $+y_{\mathrm{book}}$ | $\alpha = (90^\circ - \theta_{\mathrm{book}}) \bmod 360^\circ$ ($90^\circ$ offset from $\theta$) |

Wrapping this front-aligned listener-local azimuth $\theta$ into $(-180^\circ, 180^\circ]$, the unit direction vector **pointing from the array center toward a far-field source** is:

$$\vec n_{\mathrm{src}}(\theta,\phi)
=\begin{bmatrix}n_x\\n_y\\n_z\end{bmatrix}
=\begin{bmatrix}
\cos\phi\cos\theta\\
\cos\phi\sin\theta\\
\sin\phi
\end{bmatrix}.
\tag{14-1}$$

Inspect the four functions in Eq. (14-1): constant $1$ is the omnidirectional zeroth-order ($l = 0$) monopole, while $n_x, n_y, n_z$ trace figure-of-eight cosine dipoles along front–back, left–right, and up–down—the three orthogonal first-order ($l = 1$) real spherical harmonics (plotted in [Appendix C, §18.6.3, Fig. 89](18_appendix-advanced-math.md#sec-18-6-3)).

Under **SN3D (Schmidt Semi-Normalized 3D)** scaling, zeroth- and first-order real harmonics share a directional peak magnitude of $1$. The legacy **FuMa (Furse–Malham channel-and-weighting convention)** scaled $W$ by $1/\sqrt{2}$, whereas modern toolchains standardize on AmbiX: **ACN (Ambisonic Channel Number)** channel ordering with SN3D normalization.

To connect the unit-sphere orthonormal basis $Y_{l,m}^{\mathrm{ortho}}$ of [Appendix C, §18.6.3](18_appendix-advanced-math.md#sec-18-6-3) and [Chapter 5, §5.8](05_beamforming.md#sec-5-8) ($\int_{S^2}|Y_{l,m}^{\mathrm{ortho}}|^2\,\mathrm{d}\Omega = 1$) with **N3D (Normalized 3D, unit sphere-mean-square)** and **SN3D** used in `spharpy` and `spaudiopy`, all three obey exact conversion at arbitrary $(l, m)$:

$$Y_{l,m}^{\mathrm{N3D}}(\Omega)
=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}(\Omega)
=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}(\Omega).$$

Verifying peak magnitudes and sphere-mean-square values $\frac{1}{4\pi}\int_{S^2}|\cdot|^2\,\mathrm{d}\Omega$ at $l = 1$ ($2l + 1 = 3$):

- $Y_{1,m}^{\mathrm{SN3D}}$ ($n_y, n_z, n_x$) has directional peak $1$ and sphere-mean-square $1/3$;
- multiplying by $\sqrt{3}$ gives $Y_{1,m}^{\mathrm{N3D}}$ with peak $\sqrt{3}$ and sphere-mean-square $1$ (sphere integral $4\pi$);
- dividing by $\sqrt{4\pi}$ gives $Y_{1,m}^{\mathrm{ortho}}$ with peak $\sqrt{3/(4\pi)}$ and sphere integral $1$.

At $l = 0$, $Y_{0,0}^{\mathrm{N3D}} = Y_{0,0}^{\mathrm{SN3D}} = 1$ while $Y_{0,0}^{\mathrm{ortho}} = 1/\sqrt{4\pi}$. For a plane wave of origin pressure phasor $p \in \mathbb{C}$ arriving from $\vec n_{\mathrm{src}}(\theta,\phi)$, ideal first-order B-format in Cartesian `WXYZ` order and standard `ACN` order is:

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\begin{bmatrix}W & X & Y & Z\end{bmatrix}^\top\\
&=p\begin{bmatrix}1 & n_x & n_y & n_z\end{bmatrix}^\top,\\
\vec b_{\mathrm{ACN}}
&=\begin{bmatrix}W & Y & Z & X\end{bmatrix}^\top\\
&=p\begin{bmatrix}1 & n_y & n_z & n_x\end{bmatrix}^\top.
\end{aligned}\tag{14-2}$$

Using $\vec b_{\mathrm{WXYZ}} = [W, X, Y, Z]^\top$ aligns the last three components directly with $[x, y, z]^\top$ during 3D rotation and intensity derivations. For standard file I/O, a fixed permutation switches cleanly between `WXYZ` and ACN indices $[0, 1, 2, 3] \leftrightarrow [W, Y, Z, X]$ (handled bidirectionally by `reorder_foa`).

Before proceeding, let us connect these real Ambisonics harmonics cleanly to the complex spherical harmonics used earlier. In [Appendix C, §18.6.3 Eq. (18-21)](18_appendix-advanced-math.md#sec-18-6-3) and [Chapter 5, §5.8 Eq. (5-24)](05_beamforming.md#sec-5-8), unit-sphere orthonormal complex spherical harmonics $Y_l^m(\Omega)$ ($l \ge 0$, $m = -l, \ldots, +l$) satisfy $\int_{S^2} Y_l^m(\Omega) Y_{l'}^{m'*}(\Omega)\,\mathrm{d}\Omega = \delta_{ll'}\delta_{mm'}$ and conjugate symmetry $Y_l^{-m}(\Omega) = (-1)^m Y_l^{m*}(\Omega)$. Throughout this book, **$l$** denotes spherical harmonic order and **$m$** denotes degree.

Real and complex spherical harmonics mirror real Fourier series ($\cos m\theta, \sin m\theta$) versus complex exponentials ($e^{\pm\mathrm{j}m\theta}$): at each order $l$, both span the same $(2l+1)$-dimensional subspace via a unitary pairing of $\pm m$. The **Spherical Harmonic Addition Theorem** acts as a "spherical dot product": summing conjugate products across all $2l+1$ degrees at two directions $\Omega_1, \Omega_2$ cancels axis orientation completely, leaving a function of **only the angle $\gamma$ between the two directions**.

Under AmbiX (omitting Condon–Shortley $(-1)^m$ from real harmonics so $l=1$ dipoles $Y, Z, X$ carry positive signs), unit-sphere orthonormal real harmonics $Y_{l,m}^{\mathrm{ortho}}$ relate to complex $Y_l^m$ by:

$$\begin{aligned}
Y_{l,0}^{\mathrm{ortho}} &= Y_l^0,\qquad
Y_{l,m}^{\mathrm{ortho}}
=\frac{Y_l^{-m}+(-1)^m Y_l^m}{\sqrt{2}}\quad(m>0),\\
Y_{l,-m}^{\mathrm{ortho}}
&=\frac{\mathrm{j}\bigl[Y_l^{-m}-(-1)^m Y_l^m\bigr]}{\sqrt{2}}\quad(m>0).
\end{aligned}$$

Inverting back to complex harmonics uses linear combinations for $m > 0$:

$$\begin{aligned}
Y_l^{m} &= \frac{(-1)^m}{\sqrt{2}}
\bigl(Y_{l,m}^{\mathrm{ortho}} + \mathrm{j}Y_{l,-m}^{\mathrm{ortho}}\bigr),\\
Y_l^{-m} &= \frac{1}{\sqrt{2}}
\bigl(Y_{l,m}^{\mathrm{ortho}} - \mathrm{j}Y_{l,-m}^{\mathrm{ortho}}\bigr).
\end{aligned}$$

Each $\pm m$ pair maps through $\mathbf T_m = \frac{1}{\sqrt{2}}\begin{bmatrix}\mathrm{j} & -\mathrm{j}(-1)^m\\ 1 & (-1)^m\end{bmatrix}$, which satisfies $\mathbf T_m \mathbf T_m^H = \mathbf I_2$. Because the real–complex change of basis is unitary within each order $l$, the inner-product sum stays strictly identical in real and complex bases.

Writing $\cos\gamma = \vec u(\Omega_1)^\top \vec u(\Omega_2)$ and letting $P_l$ denote the $l$-th Legendre polynomial, the general-order $l$ **Spherical Harmonic Addition Theorem** ([Appendix C, §18.6.3 Eq. (18-21)](18_appendix-advanced-math.md#sec-18-6-3)) reads in both complex and real SN3D conventions:

$$\begin{aligned}
\frac{4\pi}{2l+1}\sum_{m=-l}^{l}
Y_l^m(\Omega_1)\,Y_l^{m*}(\Omega_2)
&= P_l(\cos\gamma),\\
\sum_{m=-l}^{l}
Y_{l,m}^{\mathrm{SN3D}}(\Omega_1)\,Y_{l,m}^{\mathrm{SN3D}}(\Omega_2)
&= P_l(\cos\gamma).
\end{aligned}$$

Why does the prefactor disappear in SN3D? Because $Y_{l,m}^{\mathrm{SN3D}} = \sqrt{\frac{4\pi}{2l+1}}\,Y_{l,m}^{\mathrm{ortho}}$, multiplying two SN3D harmonics already supplies the exact $\frac{4\pi}{2l+1}$ factor—so the order-$l$ SN3D inner product equals $P_l(\cos\gamma)$ directly.

To check this conversion numerically at $l = 1$, set $\Omega_1$ along $+x$ ($\vec u_1 = [1, 0, 0]^\top$) and $\Omega_2$ at horizontal $\theta = 60^\circ$ ($\vec u_2 = [1/2, \sqrt{3}/2, 0]^\top$, angle $\gamma = 60^\circ$). Substituting $Y_1^{\pm 1} = \mp\sqrt{\frac{3}{8\pi}}(n_x \pm \mathrm{j}n_y)$ verifies the real–complex bridge:

$$\begin{aligned}
Y_{1,+1}^{\mathrm{ortho}}
&= \frac{Y_1^{-1} - Y_1^{+1}}{\sqrt{2}}
= \sqrt{\frac{3}{4\pi}}\,n_x,\\
Y_{1,-1}^{\mathrm{ortho}}
&= \frac{\mathrm{j}(Y_1^{-1} + Y_1^{+1})}{\sqrt{2}}
= \sqrt{\frac{3}{4\pi}}\,n_y,
\end{aligned}$$

and multiplying by $\sqrt{4\pi/3}$ restores positive $n_x$ and $n_y$.

Checking the Addition Theorem gives $\frac{4\pi}{3}\cdot\frac{3}{8\pi}(e^{-\mathrm{j}\pi/3} + e^{+\mathrm{j}\pi/3}) = \cos 60^\circ = \frac{1}{2}$ in the complex basis and $1\cdot\frac{1}{2} + 0\cdot\frac{\sqrt{3}}{2} + 0 = \frac{1}{2} = P_1(\cos 60^\circ)$ in real SN3D. **Failure Boundary**: Converting complex harmonics from Condon–Shortley libraries to AmbiX without multiplying odd $m$ by $(-1)^m$ negates dipoles $X, Y$, rotating the horizontal scene by $180^\circ$.

#### Exact A-Format to B-Format Encoding Matrix for a Regular Tetrahedron

Because four physical dipole capsules cannot occupy one mathematical point simultaneously, the classic compact 3D capture geometry is the **Regular Tetrahedral Microphone Array**. Picture a cube and **pick four non-adjacent corners**: they automatically inscribe a regular tetrahedron on the sphere.

Ordering the four capsule look-direction unit vectors conventionally as Front-Left-Up (`FLU`), Front-Right-Down (`FRD`), Back-Left-Down (`BLD`), and Back-Right-Up (`BRU`)—collectively raw **A-format**—produces the direction matrix $\mathbf U \in \mathbb{R}^{4 \times 3}$:

$$\begin{aligned}
\mathbf U
&=\bigl[\vec u_1,\vec u_2,\vec u_3,\vec u_4\bigr]^\top\\
&=\frac{1}{\sqrt{3}}\begin{bmatrix}
+1 & +1 & +1\\
+1 & -1 & -1\\
-1 & +1 & -1\\
-1 & -1 & +1
\end{bmatrix}.
\end{aligned}\tag{14-3}$$

This alternating-corner layout unlocks clean **sum-and-difference decoupling** (Fig. 171(a)): along every axis ($x, y, z$), two capsules point positive and two point negative. Adding all four cancels every directional term to leave omnidirectional pressure $W$, while subtracting the rear pair from the front pair cancels $W$, left–right, and up–down to isolate $X$. Algebraically, those two symmetries are $\vec 1_4^\top \mathbf U = \vec 0^\top$ and $\mathbf U^\top \mathbf U = \frac{4}{3}\mathbf I_3$.

Under the low-frequency coincident-capsule model, let capsule $q \in \{1..4\}$ have first-order cardioid directivity parameter $\alpha \in (0, 1)$ (standard cardioid $\alpha = 1/2$). Its response to a plane wave from $\vec n_{\mathrm{src}}$ with origin pressure $p$ sums omnidirectional $(1 - \alpha)p$ and directional $\alpha(\vec u_q^\top\vec n_{\mathrm{src}})p$:

$$\vec a
=(1-\alpha)p\vec 1_4+\alpha p\mathbf U\vec n_{\mathrm{src}}.
\tag{14-4}$$

We recover $W = p$ and $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$ in two explicit steps using our orthogonality identities:

1. **Extract $W$**: Left-multiply $\vec a$ by $\vec 1_4^\top$. Because $\vec 1_4^\top \mathbf U = \vec 0^\top$, the directional term vanishes and $\vec 1_4^\top \vec a = 4(1 - \alpha)p$; dividing by $4(1 - \alpha)$ yields $W = p = \frac{1}{4(1 - \alpha)}\vec 1_4^\top\vec a$.
2. **Extract $[X, Y, Z]^\top$**: Left-multiply $\vec a$ by $\mathbf U^\top$. Because $\mathbf U^\top \vec 1_4 = \vec 0$, the omnidirectional term vanishes and $\mathbf U^\top\vec a = \alpha p(\mathbf U^\top\mathbf U)\vec n_{\mathrm{src}} = \frac{4\alpha}{3}p\vec n_{\mathrm{src}}$; multiplying by $\frac{3}{4\alpha}$ gives $[X, Y, Z]^\top = p\vec n_{\mathrm{src}} = \frac{3}{4\alpha}\mathbf U^\top\vec a$.

Absorbing $\frac{3}{4\alpha}$ into $\mathbf U^\top$ (simplifying $\frac{3}{4\alpha}\cdot\frac{1}{\sqrt{3}} = \frac{\sqrt{3}}{4\alpha}$) gives the $4 \times 4$ real encoding matrix $\mathbf E_{\mathrm{A}\to\mathrm{B}}$ into `WXYZ` SN3D B-format:

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\mathbf E_{\mathrm{A}\to\mathrm{B}}\vec a,\\
\mathbf E_{\mathrm{A}\to\mathrm{B}}
&=\begin{bmatrix}
g_W & g_W & g_W & g_W\\
g_1 & g_1 & -g_1 & -g_1\\
g_1 & -g_1 & g_1 & -g_1\\
g_1 & -g_1 & -g_1 & g_1
\end{bmatrix},
\end{aligned}\tag{14-5}$$

with omnidirectional gain $g_W = \frac{1}{4(1 - \alpha)}$ and dipole gain $g_1 = \frac{\sqrt{3}}{4\alpha}$. Standard cardioids ($\alpha = 1/2$) evaluate to $g_W = \frac{1}{2}$ and $g_1 = \frac{\sqrt{3}}{2} \approx 0.866025$.

Checking the two singular limits clarifies physical observability: as $\alpha \to 0$ (four coincident omnis), $g_1 \to \infty$ because spatial pressure gradients disappear; as $\alpha \to 1$ (four pure figure-of-eights), $g_W \to \infty$ because the four dipoles sum identically to zero and lose $W$.

![Figure 171: Tetrahedral first-order Ambisonics encoding and spherical-array radial equalization](../figures_en/fig171_tetrahedron_foa_open_rigid_eq.png)

Figure 171 pairs tetrahedral encoding with the spherical radial equalization analyzed next. **Panel (a)** maps the four alternating cube corners (`FLU`, `FRD`, `BLD`, `BRU`) and the orthogonal sum/difference A-format-to-B-format equations. **Panel (b)** plots magnitude and equalization gain versus $\kappa R = 2\pi f R / c$: the open-sphere zeroth mode (dashed red) plunges to a deep null at $\kappa R = \pi$, rigid-sphere scattering (solid blue/purple) removes every null while adding $+3.5\ \mathrm{dB}$ first-order low-frequency sensitivity, and Tikhonov radial EQ (solid green, $\lambda_{\mathrm{reg}} = 0.05$) caps low-frequency boost at $+20\ \mathrm{dB}$ instead of letting unregularized inversion (dotted gray) blow up sensor noise.

#### Open-Sphere vs. Rigid-Sphere Radial Modal Weights and the $\kappa R = \pi$ Forbidden Null [★★ Advanced]

Physical tetrahedral capsules sit at finite radius $R > 0$ rather than a zero-volume point. On an acoustically transparent **open sphere** of radius $R$ with omnidirectional pressure sensors, an incident unit plane wave $p(R,\Omega) = e^{+\mathrm{j}\kappa R\,\vec n_{\mathrm{src}}^\top\vec u(\Omega)}$ expands via Jacobi–Anger into $\sum_{l=0}^{\infty}(2l+1)\mathrm{j}^l j_l(\kappa R)P_l(\vec n_{\mathrm{src}}^\top\vec u)$.

Use the zeroth- and first-order SN3D real harmonics, whose absolute peaks equal $1$, in the continuous **sphere-mean projection**:

$$\tilde{B}_{l,m}(\kappa R)
=\frac{1}{4\pi}\int_{S^2}p(R,\Omega)\,
Y_{l,m}^{\mathrm{SN3D}}(\Omega)\,\mathrm{d}\Omega.$$

Why does the factor $2l + 1 = 3$ in the first-order Jacobi–Anger term $3\mathrm{j}\,j_1(\kappa R)(\vec n_{\mathrm{src}}^\top\vec u)$ disappear from the final radial weight? Continuous isotropic integration of direction cosines satisfies $\frac{1}{4\pi}\int_{S^2}(\vec n_{\mathrm{src}}^\top\vec u)\vec u\,\mathrm{d}\Omega = \frac{1}{3}\vec n_{\mathrm{src}}$.

The resulting $1/3$ cancels $2l + 1 = 3$ identically, so $\tilde{B}_{l,m}(\kappa R) = b_l^{\mathrm{open}}(\kappa R)\,Y_{l,m}^{\mathrm{SN3D}}(\Omega_{\mathrm{src}})$. The sphere-mean-normalized open-sphere weights below equal the open-sphere weights in [Chapter 5, §5.8 Eq. (5-24)](05_beamforming.md#sec-5-8) divided by $4\pi$. At $\kappa R=\pi$, the zeroth-order mode $b_0^{\mathrm{open}}$ reaches its first positive-frequency null, and the first-order mode has $b_1^{\mathrm{open}}(\pi)=\mathrm{j}/\pi$:

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)
&=j_0(\kappa R)
=\frac{\sin(\kappa R)}{\kappa R},\\
b_1^{\mathrm{open}}(\kappa R)
&=\mathrm{j}\,j_1(\kappa R)\\
&=\mathrm{j}\,\frac{\sin(\kappa R)-\kappa R\cos(\kappa R)}
{(\kappa R)^2}.
\end{aligned}\tag{14-6}$$

Approximating this continuous integral by discrete equal-weight quadrature $\frac{1}{4}[\vec 1_4, \mathbf U]^\top\vec p$ on a four-capsule tetrahedron introduces an important aliasing boundary. In general, a **spherical $t$-design** is an equal-weight point set on the unit sphere whose sample average integrates every spherical polynomial up to degree $t$ exactly.

Although Eq. (14-3) satisfies $\frac{1}{4}\mathbf U^\top\mathbf U = \frac{1}{3}\mathbf I_3$, a four-point tetrahedron is only a **spherical $2$-design**—exact only for harmonic products with $l_1 + l_2 \le 2$, while third-order moments remain nonzero. Second-order quadrupole modes ($l = 2$) therefore alias into first-order channels ($l = 1$) even below $\kappa R = 1$.

A quick hand check makes this concrete: for a horizontal wave at $\theta = 45^\circ, \phi = 0^\circ$ ($\vec n_{\mathrm{src}} = [1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$), the capsule projections are $\mathbf U\vec n_{\mathrm{src}} = [\sqrt{2/3}, 0, 0, -\sqrt{2/3}]^\top$. Setting the tetrahedral phase shift $\phi_0 = \kappa R\sqrt{2/3}$, the four open-sphere pressures are $[e^{+\mathrm{j}\phi_0}, 1, 1, e^{-\mathrm{j}\phi_0}]^\top$; applying $\frac{1}{4}\mathbf U^\top\vec p$ and Euler's identities gives:

$$\begin{aligned}
X&=\frac{1}{4\sqrt{3}}\bigl(e^{+\mathrm{j}\phi_0}+1-1-e^{-\mathrm{j}\phi_0}\bigr)
=\frac{\mathrm{j}}{2\sqrt{3}}\sin\!\left(\kappa R\sqrt{\tfrac{2}{3}}\right),\\
Z&=\frac{1}{4\sqrt{3}}\bigl(e^{+\mathrm{j}\phi_0}-1-1+e^{-\mathrm{j}\phi_0}\bigr)
=\frac{1}{2\sqrt{3}}\!\left[\cos\!\left(\kappa R\sqrt{\tfrac{2}{3}}\right)-1\right],\\
\frac{|Z|}{|X|}&=\frac{1-\cos\phi_0}{|\sin\phi_0|}
=\left|\tan\!\left(\frac{\phi_0}{2}\right)\right|
=\left|\tan\!\left(\frac{\kappa R}{\sqrt{6}}\right)\right|,\qquad \sin\phi_0 \ne 0.
\end{aligned}$$

When $X=0$, the ratio is undefined. Report the two magnitudes separately in that case. Why does a purely horizontal wave leak into vertical channel $Z$? Geometrically, both front-left `FLU` and back-right `BRU` sit in the **upper hemisphere** ($+z$), while `FRD` and `BLD` sit in the **lower hemisphere** ($-z$). A $45^\circ$ horizontal wave reaches `FLU` early ($e^{+\mathrm{j}\phi_0}$), `FRD`/`BLD` in the middle ($1$), and `BRU` late ($e^{-\mathrm{j}\phi_0}$), so the upper sum $2\cos\phi_0$ falls below the lower sum $2$; their difference $2(\cos\phi_0 - 1)$ fails to cancel, creating spurious vertical leakage $Z$.

Before equalization, $Z$ already shows $|Z|/|X| \approx 20.70\%$ leakage at $\kappa R = 0.5$ and $43.26\%$ at $\kappa R = 1.0$. Commercial tetrahedral arrays usually adopt cardioid rather than omnidirectional capsules, combining monopole and radial-gradient responses to alter Eq. (14-6) and soften the open-sphere null at $\kappa R = \pi$.

Equation (14-6) exposes two physical boundaries for spherical arrays: the first positive-frequency null of the zeroth-order open-sphere mode at $\kappa R = \pi$ and low-frequency white-noise amplification (compare radial curves in [Appendix C, §18.6.3, Fig. 89](18_appendix-advanced-math.md#sec-18-6-3)). We unpack the open-sphere null, rigid-sphere scattering, and Tikhonov radial equalization step by step below.

Two lines of elementary calculus show why the open-sphere zeroth mode must vanish at $\kappa R = \pi$: align the wave's arrival direction with the north pole ($\vec n_{\mathrm{src}}^\top\vec u = \cos\vartheta$), integrate $e^{\mathrm{j}\kappa R\cos\vartheta}$ over latitude rings of area $2\pi\sin\vartheta\,\mathrm{d}\vartheta$, and substitute $t = \cos\vartheta \in [-1, 1]$:

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)
&=\frac{1}{4\pi}\int_{0}^{\pi}e^{\mathrm{j}\kappa R\cos\vartheta}\,2\pi\sin\vartheta\,\mathrm{d}\vartheta\\
&=\frac{1}{2}\int_{-1}^{1}e^{\mathrm{j}\kappa R t}\,\mathrm{d}t
=\left.\frac{e^{\mathrm{j}\kappa R t}}{2\mathrm{j}\kappa R}\right|_{-1}^{1}
=\frac{\sin(\kappa R)}{\kappa R}.
\end{aligned}$$

The physics now jump off the page: at $\kappa R = \pi$, **the sphere diameter $2R$ equals one exact wavelength $\lambda$**, so integrating from the back pole ($t = -1$) to the front pole ($t = +1$) spans one full wave cycle whose positive and negative halves cancel identically. Physically, this matches an interior standing wave whose node lies on the transparent sphere. Mounting capsules on a solid rigid ball physically fills the interior so no interior cavity standing wave can form; waves can only diffract around the hard surface, filling every null (Fig. 171(b)).

Using [Appendix C, §18.6.2 Eq. (18-19)](18_appendix-advanced-math.md#sec-18-6-2), radial Helmholtz solutions outside $r \ge R$ combine standing spherical Bessel functions $j_l(\kappa r)$ with outgoing spherical Hankel functions of the second kind $h_l^{(2)}(\kappa r) = j_l(\kappa r) - \mathrm{j}y_l(\kappa r)$. Let us compute the exact rigid-sphere modal weights and confirm why no zeros remain.

Specifically, for $r \ge R$, write the $(l, m)$ total pressure as incident plus scattered wave with unknown coefficient $c_l$ (starting in the $4\pi$-normalized orthonormal convention of [Appendix C, §18.6.2](18_appendix-advanced-math.md#sec-18-6-2) and [Chapter 5, §5.8](05_beamforming.md#sec-5-8)):

$$p_{lm}(r)
= 4\pi\mathrm{j}^l\bigl[j_l(\kappa r)
+ c_l\,h_l^{(2)}(\kappa r)\bigr]Y_l^{m*}(\Omega_{\mathrm{src}}).$$

By Euler's radial momentum equation $\mathrm{j}\omega\rho_0 u_r = -\partial_r p$, zero radial velocity at the rigid boundary imposes the **Neumann boundary condition** $\left.\partial_r p_{lm}\right|_{r=R} = 0$. Differentiating with respect to $r$ pulls out $\kappa$ via the chain rule and solves for $c_l$:

$$\kappa\bigl[j_l'(\kappa R) + c_l\,h_l^{(2)\prime}(\kappa R)\bigr] = 0
\;\;\Longrightarrow\;\;
c_l = -\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}.$$

Substituting $c_l$ back at $r = R$ (writing $\xi = \kappa R$) over a common denominator gives the orthonormal rigid-sphere weight $b_l(\kappa R)$:

$$\begin{aligned}
b_l(\xi)
&= 4\pi\mathrm{j}^l\left[j_l(\xi)
-\frac{j_l'(\xi)}{h_l^{(2)\prime}(\xi)}h_l^{(2)}(\xi)\right]\\
&= 4\pi\mathrm{j}^l\,
\frac{j_l(\xi)h_l^{(2)\prime}(\xi)
-j_l'(\xi)h_l^{(2)}(\xi)}{h_l^{(2)\prime}(\xi)}.
\end{aligned}$$

Expanding $h_l^{(2)}(\xi) = j_l(\xi) - \mathrm{j}y_l(\xi)$ in the numerator and applying the spherical Bessel **Wronskian identity** $j_l(\xi)y_l'(\xi) - j_l'(\xi)y_l(\xi) = 1/\xi^2$ ([Appendix C, §18.6.2](18_appendix-advanced-math.md#sec-18-6-2)):

$$\begin{aligned}
j_l(\xi)h_l^{(2)\prime}(\xi) - j_l'(\xi)h_l^{(2)}(\xi)
&= j_l(j_l' - \mathrm{j}y_l') - j_l'(j_l - \mathrm{j}y_l)\\
&= -\mathrm{j}\bigl(j_l y_l' - j_l' y_l\bigr)
= -\frac{\mathrm{j}}{\xi^2}.
\end{aligned}$$

Simplifying $\mathrm{j}^l(-\mathrm{j}) = \mathrm{j}^{l-1}$ and dividing by $4\pi$ for this chapter's sphere-mean convention $b_l^{\mathrm{rigid}}(\kappa R)$ ($b_0^{\mathrm{rigid}}(0) = 1$) yields:

$$b_l(\kappa R)
=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},
\qquad
b_l^{\mathrm{rigid}}(\kappa R)
=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.$$

Every term now has a clear role: the numerator has constant magnitude, while the denominator $h_l^{(2)\prime}(\xi) = j_l'(\xi) - \mathrm{j}y_l'(\xi)$ never vanishes on the positive real axis because $j_l'$ and $y_l'$ share no common zeros. Under our phasor convention $e^{+\mathrm{j}\omega t}$, outgoing waves require $h_l^{(2)}(\kappa r)$; copying $h_l^{(1)}(\kappa r)$ from $e^{-\mathrm{j}\omega t}$ texts conjugates scattering phase completely.

For $l = 0$, elementary functions confirm zero-free behavior directly without special-function tables: combining $j_0(\xi) = \frac{\sin\xi}{\xi}$ and $y_0(\xi) = -\frac{\cos\xi}{\xi}$ gives $h_0^{(2)}(\xi) = \frac{\mathrm{j}}{\xi}e^{-\mathrm{j}\xi}$, whose derivative $h_0^{(2)\prime}(\xi) = \frac{\xi - \mathrm{j}}{\xi^2}e^{-\mathrm{j}\xi}$ yields:

$$b_0^{\mathrm{rigid}}(\kappa R)=\frac{e^{+\mathrm{j}\kappa R}}{1+\mathrm{j}\kappa R},
\qquad
\big|b_0^{\mathrm{rigid}}(\kappa R)\big|=\frac{1}{\sqrt{1+(\kappa R)^2}}>0.$$

Thus $|b_0^{\mathrm{rigid}}|$ remains strictly positive at every frequency. At the open-sphere null $\kappa R = \pi$, $|b_0^{\mathrm{open}}(\pi)| = 0$, whereas $|b_0^{\mathrm{rigid}}(\pi)| = 1/\sqrt{1 + \pi^2} \approx 0.3033 > 0$.

Next check the low-frequency dipole limit $x = \kappa R \ll 1$: differentiating $y_1(x) \approx -1/x^2$ gives $y_1'(x) \approx 2/x^3$ while $j_1'(x) \approx 1/3$ is negligible, so $h_1^{(2)\prime}(x) \approx -2\mathrm{j}/x^3$:

$$b_1^{\mathrm{rigid}}(x)
\approx \frac{1}{x^2(-2\mathrm{j}/x^3)}
=\mathrm{j}\frac{x}{2}
=\frac{3}{2}\!\left(\mathrm{j}\frac{x}{3}\right)
\approx \frac{3}{2}\,b_1^{\mathrm{open}}(x).$$

Rigid diffraction expands effective first-order aperture by $3/2\times$, adding $20\log_{10}(3/2) \approx +3.52\ \mathrm{dB}$ sensitivity ([Chapter 3, E03-17](03_array-geometry.md#e03-17)). The rigid surface removes these exact zeros in individual radial modes. A sampled array can still mix higher orders into lower ones, and its low-frequency $(\kappa R)^l$ roll-off remains.

Four first-order Ambisonics capsules supply four channels. The rough scale $\kappa R\approx 1$, or $f_{\mathrm{alias}}\approx c/(2\pi R)$, indicates where higher-order contamination becomes a design concern. The tetrahedral example above already shows leakage below this scale. [E14-02](#e14-02) relates the estimate to an array radius.

An $N$-th-order Ambisonics encoder needs at least $(N+1)^2$ spherical capsule channels. Their positions must also resolve the retained modes. Use $f_{\mathrm{alias}} \approx Nc/(2\pi R)$ as a design estimate, then check higher-order leakage for the actual layout and error budget ([Rafaely et al., 2007](https://doi.org/10.1109/TSP.2006.888896)). At low frequencies, modes decay as $(\kappa R)^l$, so radial inversion $1/b_l(\kappa R)$ amplifies sensor noise at $+6l\ \mathrm{dB/oct}$ ([Chapter 5, §5.8](05_beamforming.md#sec-5-8)).

The design parameter $\lambda_{\mathrm{reg}}$ controls how strongly the equalizer inverts each radial mode. Where $|b_l| \gg \lambda_{\mathrm{reg}}$, the filter approximately inverts $b_l$. Where $|b_l| \ll \lambda_{\mathrm{reg}}$, the retained modal response approaches zero. For a given $\lambda_{\mathrm{reg}}$, measuring signal and noise power in the mode is still needed to establish its SNR.

To derive the closed-form filter, minimize modal equalization error plus white-noise penalty $|d_l b_l - 1|^2 + \lambda_{\mathrm{reg}}^2 |d_l|^2$ via the Wirtinger gradient with respect to $d_l^*$ ([Chapter 0, §0.4.1](00_math-foundations.md#sec-0-4-1)):

$$\bigl(|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2\bigr)d_l(\kappa R)
- b_l^*(\kappa R) = 0.$$

Solving gives the **Tikhonov radial equalization filter** and its retained modal response $h_l^{\mathrm{reg}}$ (quantitatively audited in [E14-16](#e14-16), where $\lambda_{\mathrm{reg}}$ is coded as $\beta$):

$$\begin{aligned}
d_l(\kappa R)
&= \frac{b_l^*(\kappa R)}
{|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2},\\
h_l^{\mathrm{reg}}(\kappa R)
&= d_l(\kappa R)\,b_l(\kappa R)
= \frac{|b_l(\kappa R)|^2}
{|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2}.
\end{aligned}$$

By AM–GM ($|b_l|^2 + \lambda_{\mathrm{reg}}^2 \ge 2\lambda_{\mathrm{reg}}|b_l|$), modal gain obeys the strict ceiling $|d_l(\kappa R)| \le \frac{1}{2\lambda_{\mathrm{reg}}}$, peaking at $|b_l| = \lambda_{\mathrm{reg}}$.

When $|b_l| \gg \lambda_{\mathrm{reg}}$, $h_l^{\mathrm{reg}}$ is close to $1$ and that mode is largely retained. When $|b_l| \ll \lambda_{\mathrm{reg}}$, $|d_l| \approx |b_l|/\lambda_{\mathrm{reg}}^2$, so higher modes can fade out smoothly at low frequency. At $|b_l|=\lambda_{\mathrm{reg}}$, the retained amplitude response is exactly $1/2$.

On a $32$-capsule rigid sphere ($R = 4.2\ \mathrm{cm}, c = 343\ \mathrm{m/s}$) with $\lambda_{\mathrm{reg}} = 0.05$ (gain cap $1/(2\times 0.05) = 10 \leftrightarrow +20.0\ \mathrm{dB}$), we can compare 3D Plane-Wave Decomposition (PWD) spatial resolution and $\kappa R = 0.5$ ($650\ \mathrm{Hz}$) $\mathrm{WNG}/Q$ directly across $N = 1, 2, 4$:

| Order $N$ (Channels) | Max 3D DI / $-3\ \mathrm{dB}$ HPBW | Estimated Aliasing Scale $f_{\mathrm{alias}}$ | LF Boost Slope | $\kappa R=0.5$ Unreg / Reg $\mathrm{WNG}/Q$ |
|---|---|---|---|---|
| $N=1$ ($4$ ch) | $6.02\ \mathrm{dB}$ / $104.9^\circ$ | $1.30\ \mathrm{kHz}$ | $+6\ \mathrm{dB/oct}$ | $-4.95\ \mathrm{dB}$ / $-4.88\ \mathrm{dB}$ |
| $N=2$ ($9$ ch) | $9.54\ \mathrm{dB}$ / $65.0^\circ$ | $2.60\ \mathrm{kHz}$ | $+12\ \mathrm{dB/oct}$ | $-19.18\ \mathrm{dB}$ / $-12.00\ \mathrm{dB}$ |
| $N=4$ ($25$ ch) | $13.98\ \mathrm{dB}$ / $37.7^\circ$ | $5.20\ \mathrm{kHz}$ | $+24\ \mathrm{dB/oct}$ | $-60.17\ \mathrm{dB}$ / $-12.03\ \mathrm{dB}$ |

The table captures HOA's core trade-off clearly: stepping from $N = 1$ to $N = 4$ narrows beamwidth from $104.9^\circ$ to $37.7^\circ$ and quadruples the estimated aliasing scale $f_{\mathrm{alias}}$, yet unregularized $\mathrm{WNG}/Q$ at $650\ \mathrm{Hz}$ plunges by $> 55\ \mathrm{dB}$ to $-60.17\ \mathrm{dB}$.

Enabling $\lambda_{\mathrm{reg}} = 0.05$ automatically rolls off $l = 3, 4$ at low frequencies and holds $\mathrm{WNG}/Q$ at $-12.03\ \mathrm{dB}$ ($\approx +3.0\ \mathrm{dB}$ net WNG at $Q = 32$). **Failure Boundary**: Setting $\lambda_{\mathrm{reg}}$ overly large sacrifices mid-band modal response $h_l^{\mathrm{reg}}$, wasting the spatial resolution paid for by extra capsules ([E14-16](#e14-16)).

<a name="sec-14-3"></a>

### 14.3 Three-Dimensional Sound-Field Rotation and Head-Tracked Coordinate Transforms

Once a microphone array sits on a listener's head, turning the head by $30^\circ$ deals conventional beamformers three simultaneous blows. First, a fixed forward mainlobe swings $30^\circ$ off the stationary talker. Second, an adaptive beamformer's previously learned noise covariance $\mathbf R_{nn}$ goes stale, aiming its spatial nulls $30^\circ$ away from room interferers until it re-converges. Third, asymmetric head and pinna scattering reshapes sensor amplitudes with angle, so simple phase delays cannot steer the manifold back—motivating spherical-harmonic rotation and head-tracked transforms.

#### Cascaded Euler Rotation Matrices and Zeroth-Order Invariance

FOA's decisive advantage for spatial production and XR rendering is that **rotating an entire 3D sound scene arbitrarily requires neither counting sources nor separating streams—just one $4 \times 4$ real orthogonal matrix multiplication on B-format**. By Eq. (14-2), scalar pressure $W = p$ stays rotationally invariant, while $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$ transforms identically to a Cartesian 3-vector.

Adopting intrinsic right-handed $Z$-$Y$-$X$ Euler angles (see [Appendix C, §18.1](18_appendix-advanced-math.md#sec-18-1) for $\mathrm{SO}(3)$ and quaternion SLERP), we denote yaw about $+z$, pitch about $+y$, and roll about $+x$ by $(\phi_z, \phi_y, \phi_x)$ to avoid colliding with §14.2 directivity $\alpha$ and §14.7 mixing ratio $\beta$:

$$\begin{aligned}
\mathbf R_z(\phi_z)&=\begin{bmatrix}
\cos\phi_z & -\sin\phi_z & 0\\
\sin\phi_z & \cos\phi_z & 0\\
0 & 0 & 1
\end{bmatrix},\\
\mathbf R_y(\phi_y)&=\begin{bmatrix}
\cos\phi_y & 0 & \sin\phi_y\\
0 & 1 & 0\\
-\sin\phi_y & 0 & \cos\phi_y
\end{bmatrix},\\
\mathbf R_x(\phi_x)&=\begin{bmatrix}
1 & 0 & 0\\
0 & \cos\phi_x & -\sin\phi_x\\
0 & \sin\phi_x & \cos\phi_x
\end{bmatrix}.
\end{aligned}\tag{14-7}$$

Multiplying $\mathbf R_{\mathrm{scene}}(\phi_z,\phi_y,\phi_x) = \mathbf R_z(\phi_z)\mathbf R_y(\phi_y)\mathbf R_x(\phi_x) \in \mathrm{SO}(3)$ gives an orthogonal matrix satisfying $\mathbf R_{\mathrm{scene}}^\top = \mathbf R_{\mathrm{scene}}^{-1}$ and $\det\mathbf R_{\mathrm{scene}} = +1$. Placing a scalar $1$ in the top-left corner yields the $4 \times 4$ active scene-rotation matrix on $\vec b_{\mathrm{WXYZ}}$:

$$\vec b'_{\mathrm{WXYZ}}
=\begin{bmatrix}
1 & \vec 0^\top\\
\vec 0 & \mathbf R_{\mathrm{scene}}(\phi_z,\phi_y,\phi_x)
\end{bmatrix}\vec b_{\mathrm{WXYZ}}.
\tag{14-8}$$

Finite 3D rotations do not commute: a $90^\circ$ yaw followed by a $90^\circ$ pitch differs from a $90^\circ$ pitch followed by a $90^\circ$ yaw. Always verify IMU Euler axis order during system integration.

Extending rotation to $N$-th-order HOA keeps every spherical-harmonic order $l = 0, 1, \ldots, N$ inside its own invariant subspace without cross-order mixing. An $(N+1)^2$-channel HOA vector rotates via a block-diagonal orthogonal matrix:

$$\mathbf D_{\mathrm{HOA}} = \operatorname{blkdiag}\bigl(1, \mathbf D^{(1)}, \ldots, \mathbf D^{(N)}\bigr).$$

Each $(2l+1) \times (2l+1)$ real Wigner-D block $\mathbf D^{(l)}$ can be built recursively from $\mathbf D^{(1)}$ via the Ivanic–Ruedenberg recurrence; in `WXYZ` channel order, the first-order block reduces directly to $\mathbf D^{(1)} = \mathbf R_{\mathrm{scene}}$ in Eq. (14-8).

#### Active Scene Rotation Versus Inverse Head-Tracking Counter-Rotation

In XR headsets and head-tracked earbuds, the most common sign error confuses **"rotating a virtual source actively"** with **"counter-rotating a static world scene when the wearer turns their head."** Picture sitting in front of a living-room TV at world $+x_w$ ($\vec n_{\mathrm{world}} = [1, 0, 0]^\top$, $\vec b_{\mathrm{world}} = [1, 1, 0, 0]^\top$).

When you turn your head left by $\phi_z = +90^\circ$, your nose points along $+y_w$ and your **right ear faces the TV**. Relative to your head, the stationary TV has swung clockwise $-90^\circ$ to due right along $-y_{\mathrm{head}}$ ($\vec n_{\mathrm{head}} = [0, -1, 0]^\top$). Whenever head pose relative to the world is $\mathbf R_{\mathrm{head}} = \mathbf R_{\mathrm{scene}}$, mapping a world-locked scene into head coordinates requires the **inverse (transpose)** $\mathbf R_{\mathrm{head}}^\top$:

$$\vec b_{\mathrm{head}}
=\begin{bmatrix}
1 & \vec 0^\top\\
\vec 0 & \mathbf R_{\mathrm{scene}}^\top(\phi_z,\phi_y,\phi_x)
\end{bmatrix}\vec b_{\mathrm{world}}.
\tag{14-9}$$

Omitting the transpose $^\top$ in Eq. (14-9) maps the TV to head-$+y_{\mathrm{head}}$ (left ear) instead of $-y_{\mathrm{head}}$ (right ear)—a $180^\circ$ left–right reversal ([E14-03](#e14-03)).

![Figure 172: Ambisonics head-tracked rendering: why inverse rotation R^T is required](../figures_en/fig172_ambisonic_head_tracking_rt.png)

Figure 172 contrasts the three views directly: **Panel (a)** shows the physical scene (TV fixed at $+x_w$ while the head turns left $+90^\circ$); **Panel (b)** applies $\mathbf R^\top$ so the virtual TV stays anchored at the right ear; **Panel (c)** shows the missing-transpose bug $\mathbf R$, which flips the sound image $180^\circ$ to the left ear. Test this live in the [Pipeline, Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en).

Before binaural HRIR convolution, verify two additional engineering boundaries: first, validate `SOFA` (AES69-2022) spherical-vs.-Cartesian attributes and left/right ear polarity; second, keep total Motion-to-Sound latency (IMU + wireless link + audio buffer) within dynamic perceptual limits so rapid head turns do not drag world-locked images ([E14-15](#e14-15)).

<a name="sec-14-4"></a>

### 14.4 Active Intensity, Total Energy Density, and Parametric Spatial Audio (DirAC)

#### Pressure–Velocity Phase and Sign Conventions Under Euler's Momentum Equation

Linear first-order decoding alone (such as virtual cardioids) produces wide spatial mainlobes that blur localization and color timbre. Pulkki's (2007) **Directional Audio Coding (DirAC)** takes a parametric route: within one critical band at one instant, human hearing resolves one dominant direction plus ambient diffuseness. At each STFT bin $(k, \ell)$, DirAC estimates energy transport direction and diffuse fraction from origin pressure $p \in \mathbb{C}$ and 3D particle velocity $\vec u = [u_x, u_y, u_z]^\top \in \mathbb{C}^3$.

Notation note for §14.4: $\vec u$ denotes complex acoustic particle velocity ($\mathrm{m/s}$), whereas dimensionless unit direction vectors for sources, capsules, and loudspeakers are written $\vec n_{\mathrm{src}}, \vec u_q$, and $\vec u_\ell$. In a linear inviscid fluid of static density $\rho_0$, Newton's second law $\rho_0 \partial_t \vec u = -\nabla p$ maps under phasor factor $e^{+\mathrm{j}\omega t}$ ($\partial_t \leftrightarrow +\mathrm{j}\omega$) to $+\mathrm{j}\omega\rho_0\vec u = -\nabla p$.

A plane wave from source direction $\vec n_{\mathrm{src}}$ propagates along $\vec d_{\mathrm{prop}} = -\vec n_{\mathrm{src}}$. Under [Chapter 3, §3.1](03_array-geometry.md#sec-3-1), points closer to the source lead in phase: $\varphi = \kappa\vec n_{\mathrm{src}}^\top\vec r$ and $p(\vec r) = p_0 e^{\mathrm{j}\varphi}$. Taking the spatial gradient gives $\nabla p = +\mathrm{j}\kappa \vec n_{\mathrm{src}} p$; substituting into $+\mathrm{j}\omega\rho_0\vec u = -\nabla p$, dividing both sides by $\mathrm{j}\omega\rho_0$, and using $\kappa / \omega = 1/c$ yields:

$$\begin{aligned}
\vec u
&=-\frac{p}{\rho_0 c}\vec n_{\mathrm{src}}
=+\frac{p}{\rho_0 c}\vec d_{\mathrm{prop}}\\
&=-\frac{1}{\rho_0 c}\begin{bmatrix}X & Y & Z\end{bmatrix}^\top.
\end{aligned}\tag{14-10}$$

Equation (14-10) separates two frequently confused signs: in-phase particle velocity $\vec u$ points along **net acoustic energy propagation** $\vec d_{\mathrm{prop}}$, whereas FOA $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$ points **back toward the source** $\vec n_{\mathrm{src}} = -\vec d_{\mathrm{prop}}$.

Splitting complex intensity $\vec I_c = \frac{1}{2}p^*\vec u = \vec I_a + \mathrm{j}\vec I_r$ separates two familiar wave behaviors. In a traveling wave, pressure $p$ and velocity $\vec u$ oscillate in phase so $p^*\vec u$ is purely real ($\vec I_r = \vec 0$), yielding **active intensity** $\vec I_a$—like steady river current carrying energy downstream. In a standing wave or reactive near field, $p$ and $\vec u$ are $90^\circ$ out of phase (like a pendulum stopping at peak displacement) so $p^*\vec u$ is purely imaginary ($\vec I_a = \vec 0$), yielding **reactive intensity** $\vec I_r$—like bathtub waves sloshing locally with zero net outflow. Summing potential and kinetic densities gives **time-averaged total energy density** $E$:

$$\begin{aligned}
\vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec u\},\\
\vec I_r&=\frac{1}{2}\operatorname{Im}\{p^*\vec u\},\\
E&=\frac{|p|^2}{4\rho_0 c^2}+\frac{\rho_0\|\vec u\|_2^2}{4}.
\end{aligned}\tag{14-11}$$

The $1/4$ factor combines $1/2$ (converting peak squared to time-mean-square) with the physical $1/2$ in $\frac{p^2(t)}{2\rho_0 c^2}$ and $\frac{1}{2}\rho_0\|\vec u(t)\|_2^2$.

Check a single free-field traveling wave ($\|\vec u\|_2 = |p|/(\rho_0 c)$): potential and kinetic densities each equal $\frac{|p|^2}{4\rho_0 c^2}$, giving $E = \frac{|p|^2}{2\rho_0 c^2}$ and $\|\vec I_a\|_2 = \frac{|p|^2}{2\rho_0 c} = cE$—all acoustic energy flows forward at speed $c$. Writing $\bar{\vec I}_a = \mathbb{E}[\vec I_a]$, whenever $\|\bar{\vec I}_a\|_2 > 0$ the unit source DOA is $\hat{\vec n}_{\mathrm{DOA}} = -\bar{\vec I}_a / \|\bar{\vec I}_a\|_2$.

#### Rigorous Proof That Diffuseness $\psi \in [0, 1]$ [★★ Advanced]

In reverberant, standing-wave, or multi-source fields where energy sloshes locally or cancels partially, net flux $\|\mathbb{E}[\vec I_a]\|_2$ falls below $c\,\mathbb{E}[E]$, motivating dimensionless **diffuseness** $\psi$:

$$\psi
=1-\frac{\|\mathbb{E}[\vec I_a]\|_2}{c\,\mathbb{E}[E]}.
\tag{14-12}$$

Why is $\psi \in [0, 1]$ guaranteed for *arbitrary* complex pressures, 3D velocities, and snapshot distributions? On a single snapshot, applying $\|\operatorname{Re}\{p^*\vec u\}\|_2 \le |p|\,\|\vec u\|_2$ and completing the square yields:

$$\begin{aligned}
cE-\|\vec I_a\|_2
&=\frac{|p|^2}{4\rho_0 c}+\frac{\rho_0 c\|\vec u\|_2^2}{4}
-\frac{1}{2}\|\operatorname{Re}\{p^*\vec u\}\|_2\\
&\ge\frac{|p|^2}{4\rho_0 c}+\frac{\rho_0 c\|\vec u\|_2^2}{4}
-\frac{1}{2}|p|\,\|\vec u\|_2\\
&=\frac{1}{4}\left(\frac{|p|}{\sqrt{\rho_0 c}}
-\sqrt{\rho_0 c}\,\|\vec u\|_2\right)^2\ge 0.
\end{aligned}\tag{14-13}$$

Taking expectations over snapshots via Jensen's triangle inequality gives $\|\bar{\vec I}_a\|_2 \le \mathbb{E}[\|\vec I_a\|_2]$. Combining this with the expectation of Eq. (14-13) gives $0 \le \|\bar{\vec I}_a\|_2 \le c\,\mathbb{E}[E]$; dividing by $c\,\mathbb{E}[E] > 0$ proves $0 \le \psi \le 1$.

The equality conditions pinpoint both physical endpoints:

- For finite positive mean energy, $\psi=0$ holds if and only if, at the measurement point, $\vec u=p\hat{\vec d}/(\rho_0 c)$ for almost every nonzero-energy snapshot, with a fixed real unit propagation direction $\hat{\vec d}$. A single free-field traveling wave satisfies this condition. A coherent sum of waves can also satisfy it at one point.
- $\psi = 1 \iff \mathbb{E}[\vec I_a] = \vec 0$—covering isotropic diffuse reverberation, equal-amplitude opposing standing waves, and pure $90^\circ$-quadrature reactive near fields.

For example, set $\rho_0 c=1$ with two plane waves traveling at $\pm 60^\circ$ from $+x$, each having pressure phasor $1$ and particle velocity $\vec u_{1,2} = [1/2, \pm\sqrt{3}/2, 0]^\top$ by Eq. (14-10). Add a third wave traveling along $-x$ ($\vec d_{\mathrm{prop},3} = [-1, 0, 0]^\top$) with pressure phasor $-1/2$, whose velocity is $\vec u_3 = (-1/2)[-1, 0, 0]^\top = [+1/2, 0, 0]^\top$. Summing all three gives $p = 1 + 1 - 1/2 = 3/2$, $u_x = 1/2 + 1/2 + 1/2 = 3/2$, and $u_y = \sqrt{3}/2 - \sqrt{3}/2 + 0 = 0$, leaving $\vec u = (3/2)\hat{\vec x}$ and $\psi = 0$ despite three waves.

Now consider an uncorrelated mix of one stationary plane wave ($E_{\mathrm{dir}}$, $\|\mathbb{E}[\vec I_{a,\mathrm{dir}}]\|_2 = c E_{\mathrm{dir}}$) and an isotropic diffuse field ($E_{\mathrm{diff}}$, $\mathbb{E}[\vec I_{a,\mathrm{diff}}] = \vec 0$). Zero cross-expectation yields $\mathbb{E}[E] = E_{\mathrm{dir}} + E_{\mathrm{diff}}$ and net flux $c E_{\mathrm{dir}}$. Defining linear Direct-to-Diffuse Ratio $\mathrm{DDR}_{\mathrm{lin}} = E_{\mathrm{dir}} / E_{\mathrm{diff}}$ and canceling $c$ in Eq. (14-12) produces Figure 76(c)'s curve:

$$\psi
=1-\frac{c E_{\mathrm{dir}}}{c(E_{\mathrm{dir}}+E_{\mathrm{diff}})}
=\frac{E_{\mathrm{diff}}}{E_{\mathrm{dir}}+E_{\mathrm{diff}}}
=\frac{1}{1+\mathrm{DDR}_{\mathrm{lin}}}.$$

DirAC splits each time–frequency tile into a **direct stream** of energy $(1 - \psi)E$ panned toward $\hat{\vec n}_{\mathrm{DOA}}$ and a **diffuse stream** of energy $\psi E$ fed through decorrelators around the listener.

This short-time parametric model now anchors major spatial audio standards. In the 5G immersive conversational codec **3GPP TS 26.253 (IVAS)** (2024–2025), DirAC underpins **Metadata-Assisted Spatial Audio (MASA)**, combining $1$–$2$ transport channels with compact direction, diffuseness, and coherence metadata. On the volumetric media side, **ISO/IEC 23090-4:2025 (MPEG-I Immersive Audio)** extends 3DoF Ambisonics and HRTF rendering to full 6DoF acoustics with occlusion, diffraction, and Doppler effects.

#### Worked Calculation 14-1: Single Wave, In-Phase Dual Waves, and Quadrature Dual Waves

Setting normalized medium constants $\rho_0 = 1, c = 1$, we evaluate three canonical wavefields (`active_intensity_and_diffuseness`):

1. **Single $+x$-propagating plane wave** ($p = 1, \vec u = [1, 0, 0]^\top$): Eq. (14-11) gives $\vec I_a = [0.5, 0, 0]^\top$ ($\|\vec I_a\|_2 = 0.5$), $E = 0.25 + 0.25 = 0.5$, and $\psi = 1 - 0.5/0.5 = 0$.

2. **Two equal-amplitude orthogonal waves in phase ($\Delta\phi = 0^\circ$)**: Wave 1 along $+x$ ($p_1 = 1, \vec u_1 = [1, 0, 0]^\top$) plus Wave 2 along $+y$ ($p_2 = 1, \vec u_2 = [0, 1, 0]^\top$) give $p = 2$ and $\vec u = [1, 1, 0]^\top$ ($\|\vec u\|_2^2 = 2$):

    $$\begin{aligned}
    \vec I_a&=\frac{1}{2}\operatorname{Re}\{2\times[1,1,0]^\top\}
    =[1,1,0]^\top,\\
    \|\vec I_a\|_2&=\sqrt{2},\qquad
    E=\frac{|2|^2}{4}+\frac{2}{4}=1.5,\\
    \psi&=1-\frac{\sqrt{2}}{1.5}
    =1-\frac{2\sqrt{2}}{3}\approx 0.057191.
    \end{aligned}$$

    Flux points along $[1, 1, 0]^\top / \sqrt{2}$—the **$45^\circ$ phantom direction** midway between both waves. Constructive pressure interference ($|p|^2 = 4 > 2$) makes potential density ($1.0$) exceed kinetic density ($0.5$), creating slight instantaneous diffuseness $\psi \approx 0.057191$.

3. **Two equal-amplitude orthogonal waves in $90^\circ$ quadrature ($\Delta\phi = 90^\circ$)**: Setting $p_2 = \mathrm{j}, \vec u_2 = [0, \mathrm{j}, 0]^\top$ gives $p = 1 + \mathrm{j}$ ($|p|^2 = 2$), $\vec u = [1, \mathrm{j}, 0]^\top$ ($\|\vec u\|_2^2 = 2$), and $p^*\vec u = [1 - \mathrm{j},\ 1 + \mathrm{j},\ 0]^\top$:

    $$\begin{aligned}
    \vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec u\}
    =[0.5,0.5,0]^\top,\\
    \vec I_r&=\frac{1}{2}\operatorname{Im}\{p^*\vec u\}
    =[-0.5,+0.5,0]^\top,\\
    \|\vec I_a\|_2&=\frac{1}{\sqrt{2}},\qquad E=0.5+0.5=1.0,\\
    \psi&=1-\frac{1/\sqrt{2}}{1.0}
    =1-\frac{1}{\sqrt{2}}\approx 0.292893.
    \end{aligned}$$

**What this shows**: Shifting phase from $0^\circ$ to $90^\circ$ keeps the phantom azimuth at $45^\circ$ while converting part of forward transport into transverse reactive sloshing $\vec I_r = [-0.5, +0.5, 0]^\top$, raising $\psi$ from $0.057191$ to $0.292893$. If both waves are uncorrelated across frames, the long-window average converges to the same $1 - 1/\sqrt{2} \approx 0.292893$ (see Figure 76(a)–(b)).

**Where single-direction parameterization breaks down**: DirAC summarizes each time–frequency tile with **one single net flux arrow** $\vec I_a$, like reading two crossing river currents off a single weathervane. Two orthogonal streams ($+x$ and $+y$) merge into a diagonal $45^\circ$ phantom arrow where neither talker stands, while two equal head-on talkers ($+x$ and $-x$) cancel net flux to $\mathbb{E}[\vec I_a] = \vec 0$ and $\psi = 1$, tricking the decoder into rendering two crisp voices as pure diffuse reverberation ([E14-05](#e14-05)).

#### Reading Figure 76 and Multi-Source Boundaries of Parametric Spatial Coding

![Figure 76: FOA active-intensity parametric analysis: dual-wave interference, diffuseness mapping, and open-sphere modal boundaries](../figures_en/fig76_foa_intensity_diffuseness.png)

Figure 76 connects dual-wave interference, DDR mapping, and spherical modal bounds across four panels:

- **Panel (a) Active-intensity norm and total energy density of orthogonal waves**: Across $\Delta\phi \in [0^\circ, 180^\circ]$ ($\rho_0 = c = 1$), solid blue $E(\Delta\phi) = 1 + \frac{1}{2}\cos\Delta\phi$ and dashed red $\|\vec I_a(\Delta\phi)\|_2 = \frac{\sqrt{2}}{2}(1 + \cos\Delta\phi)$ mark our $0^\circ$ and $90^\circ$ anchors. At $\Delta\phi = 180^\circ$ ($p = 0$ node), $\|\vec I_a\|_2 = 0$ while kinetic energy retains $E = 0.5$.
- **Panel (b) Instantaneous diffuseness vs. phase difference**: Solid purple rises from $0.057$ ($0^\circ$) through $0.293$ ($90^\circ$) to $1.000$ ($180^\circ$), illustrating why practical DirAC smooths $\vec I_a$ and $E$ over short windows.
- **Panel (c) Direct-to-Diffuse Ratio (DDR) mapping**: Plots $\psi = 1/(1 + \mathrm{DDR}_{\mathrm{lin}})$ against $\mathrm{DDR} = 10\log_{10}(E_{\mathrm{dir}}/E_{\mathrm{diff}}) \in [-15, +20]\ \mathrm{dB}$, crossing $\psi = 0.5$ at $\mathrm{DDR} = 0\ \mathrm{dB}$. Note that this steady-field energy ratio $\mathrm{DDR}$ is distinct from the early/late RIR ratio $\mathrm{DRR}$ in [Chapter 2, §2.4.3](02_basics-signal-model.md#sec-2-4-3).
- **Panel (d) Open-sphere radial modal magnitudes**: Over $\kappa R \in [0.05, 4.5]$, solid blue $|b_0(\kappa R)|$ plunges to zero at $\kappa R = \pi$ (red dotted), while dashed orange $|b_1(\kappa R)|$ vanishes as $\kappa R \to 0$, peaks at $\approx 0.436$ near $\kappa R \approx 2.08$, and hits its first dipole null at $\kappa R \approx 4.493$ ($\tan(\kappa R) = \kappa R$), framing the usable bandwidth of compact spherical arrays.

#### Higher-Order Ambisonic (HOA) Loudspeaker Decoding and Dual-Band $\max\text{-}r_E$ Weights [★★ Advanced]

As seen above, single-direction parametric coding (DirAC) collapses overlapping equal-power talkers into phantom directions or false diffuseness. When studios, cinemas, or VR domes need to reproduce multiple simultaneous sources over $L$ physical loudspeakers without relying on time-varying DOA estimates, engineers turn to linear **Higher-Order Ambisonic (HOA) loudspeaker decoding** (see Zotter & Frank, 2019), distributing $K = (N+1)^2$ harmonic channels via a fixed matrix $\mathbf D$.

For $L$ loudspeakers at unit directions $\{\vec u_\ell\}_{\ell=1}^L$ with real feed-gain vector $\vec d = [d_1, \ldots, d_L]^\top$, let $\mathbf Y_L \in \mathbb{R}^{L \times K}$ denote the $N$-th-order HOA spherical-harmonic sampling matrix. Four linear decoder families $\mathbf D \in \mathbb{R}^{L \times K}$ cover uniform to irregular layouts:

| Decoder | Core Formula (N3D Convention) | Target Layout | Strengths & Limitations |
|---|---|---|---|
| **Sampling (SAD)** | $\mathbf D_{\mathrm{SAD}} = \mathbf Y_L / L$ | Uniform spherical $t$-design ($t \ge 2N$) | Zero matrix inversion; SN3D requires order column factors (e.g., $[1,3,3,3]/L$ at $N=1$) |
| **Mode-Matching (MMD)** | $\mathbf D_{\mathrm{MMD}} = \mathbf Y_L(\mathbf Y_L^\top\mathbf Y_L)^{-1}$ | Full-column-rank rigs with $L \ge K$ | Exact reproduction up to order $N$; ill-conditioned on 5.1/7.1.4 or missing-floor layouts |
| **Energy-Preserving (EPAD)** | $\mathbf Y_L = \mathbf U\boldsymbol\Sigma\mathbf V^\top \Rightarrow \mathbf D_{\mathrm{EPAD}} \propto \mathbf U\mathbf V^\top$ | Irregular rigs with $L \ge K$ (Zotter et al., 2012) | Enforces orthonormal columns without inverting tiny singular values; direction-invariant total energy |
| **All-Round (AllRAD)** | $\mathbf D_{\mathrm{AllRAD}} = \mathbf G_{\mathrm{VBAP}}\,\mathbf D_{\mathrm{virt}}$ | Arbitrary irregular cinema rigs (Zotter & Frank, 2012) | Decodes to a virtual uniform $t$-design, then maps via Vector Base Amplitude Panning (VBAP) with a lower-void sink |

Two caveats apply in practice. First, $\mathbf Y_L / L$ for SAD assumes sphere-mean-orthonormal real N3D harmonics (and matching input normalization); under SN3D, a first-order tetrahedron gives $\mathbf Y_L^\top\mathbf Y_L / L = \operatorname{diag}(1, 1/3, 1/3, 1/3)$, requiring column factors $[1, 3, 3, 3]/L$ rather than bare $1/L$. Second, retaining all $K$ modes in EPAD requires $L \ge K$; when $L < K$, select a reduced subspace basis first.

In the table above, **VBAP (Vector Base Amplitude Panning)** decomposes any virtual loudspeaker direction across the closest enclosing triangle (3D) or pair (2D) of physical speakers, mapping regular virtual feeds smoothly onto irregular cinema rigs.

**How EPAD preserves loudspeaker feed energy**: Given thin SVD $\mathbf Y_L = \mathbf U\boldsymbol\Sigma\mathbf V^\top$, orthonormal columns satisfy $\mathbf U^\top\mathbf U = \mathbf V^\top\mathbf V = \mathbf I_K$. Dropping $\boldsymbol\Sigma$ via $\mathbf D_{\mathrm{EPAD}} = c_0\mathbf U\mathbf V^\top$ gives $\mathbf D_{\mathrm{EPAD}}^\top\mathbf D_{\mathrm{EPAD}} = c_0^2\mathbf I_K$.

For any unit plane wave in N3D convention, the addition theorem in §14.2 gives constant squared norm $\|\vec b\|_2^2 = \sum_{l=0}^N (2l+1)P_l(1) = K$. The sum of squared loudspeaker feed gains is:

$$\begin{aligned}
\|\vec d\|_2^2
&=\|\mathbf D_{\mathrm{EPAD}}\vec b\|_2^2
=\vec b^\top\bigl(c_0^2\mathbf V\mathbf U^\top\mathbf U\mathbf V^\top\bigr)\vec b\\
&=c_0^2\|\vec b\|_2^2
=c_0^2 K,
\end{aligned}$$

This sum is independent of incidence angle, and computing it requires no inversion of small singular values. It approximates total radiated power up to a scale factor when the loudspeakers have comparable radiation efficiencies and their sound fields interact negligibly. With coherent playback, the radiated power also depends on phase and propagation. See [Zotter, Pomberger, and Noisternig, 2012, §4 and Eqs. (30)–(31)](https://doi.org/10.3813/AAA.918490).

Practical Ambisonics decoders further apply frequency-dependent modal weights—Basic, $\max\text{-}r_E$, or in-phase. Below $\approx 700\ \mathrm{Hz}$, wavelengths exceed head size so speaker pressures add **coherently** at the ears and localization tracks interaural phase; **Basic decoding** ($g_l = 1$) accurately reproduces the **Gerzon velocity vector** $\vec r_V = \frac{\sum_\ell d_\ell \vec u_\ell}{\sum_\ell d_\ell}$, where negative rear gains $d_{\mathrm{rear}} < 0$ times $-\vec n_s$ actually assist forward pointing.

Above $\approx 700\ \mathrm{Hz}$ or away from the central sweet spot, speaker contributions combine **incoherently in power** ($d_\ell^2 \ge 0$) and localization follows the **Gerzon energy vector** $\vec r_E$: Basic decoding's antiphase negative rear gains square into positive energy $d_{\mathrm{rear}}^2 > 0$ at $-\vec n_s$, actively pulling the perceived image backward behind the head. Tapering higher-order weights $g_l$ trades slightly wider mainlobes for suppressed rear energy or strictly non-negative speaker feeds.

Take a centrally symmetric $D$-dimensional spherical $3$-design loudspeaker array and a unit source direction $\vec n_s$ in the span of the layout. A horizontal ring uses horizontal source directions, while a spherical layout accepts any 3D direction. Unit speaker vectors $\{\vec u_\ell\}_{\ell=1}^L$ satisfy zero odd moments $\sum_\ell \vec u_\ell = \vec 0$ and $\sum_\ell (\vec u_\ell^\top\vec n_s)^2\vec u_\ell = \vec 0$, with isotropic second moment $\sum_\ell (\vec u_\ell^\top\vec n_s)^2 = L/D$. Consider first-order loudspeaker feeds $d_\ell(\vec n_s) = \frac{1}{L}(1 + D g_1 \vec u_\ell^\top\vec n_s)$ with dipole weight $g_1 \ge 0$ (matching Eq. (14-29) in [E14-14](#e14-14)). The $3$-design moments give the sum of squared feed gains and the direction vectors weighted by those gains squared:

$$\begin{aligned}
\sum_{\ell=1}^L d_\ell^2
&=\frac{1}{L^2}\sum_{\ell=1}^L\bigl(1
+2D g_1\vec u_\ell^\top\vec n_s
+D^2 g_1^2(\vec u_\ell^\top\vec n_s)^2\bigr)
=\frac{1+D g_1^2}{L},\\
\sum_{\ell=1}^L d_\ell^2\vec u_\ell
&=\frac{1}{L^2}\sum_{\ell=1}^L
2D g_1(\vec u_\ell^\top\vec n_s)\vec u_\ell
=\frac{2g_1}{L}\,\vec n_s.
\end{aligned}$$

Dividing numerator by denominator cancels $1/L$ to yield **Gerzon's energy vector** $\vec r_E = \frac{\sum_\ell d_\ell^2\vec u_\ell}{\sum_\ell d_\ell^2} = \frac{2g_1}{1 + D g_1^2}\vec n_s$ (Eq. (14-29)). Differentiating $f(g_1) = \frac{2g_1}{1 + D g_1^2}$ and setting the numerator to zero solves for the optimal $\max\text{-}r_E$ weight $g_1^\star$:

$$f'(g_1)
=\frac{2(1+D g_1^2)-2g_1(2D g_1)}{(1+D g_1^2)^2}
=\frac{2(1-D g_1^2)}{(1+D g_1^2)^2}=0
\;\;\Longrightarrow\;\;
g_1^\star=\frac{1}{\sqrt{D}}.$$

Hence $g_1^\star = 1/\sqrt{2} \approx 0.7071$ for 2D rings ($D = 2$) and $g_1^\star = 1/\sqrt{3} \approx 0.5774$ for 3D spheres ($D = 3$), achieving peak $\|\vec r_E\|_{\max} = 1/\sqrt{D}$. Generalizing to 3D $N$-th-order HOA (with order strictly $l = 0, 1, \ldots, N$), the three canonical modal weight families are ($\max\text{-}r_E$ approximation from Zotter & Frank, 2012):

$$\begin{aligned}
g_l^{\mathrm{basic}} &= 1,\qquad
g_l^{\max\text{-}r_E}
\approx P_l\!\left(\cos\frac{137.9^\circ}{N+1.51}\right),\\
g_l^{\mathrm{in\text{-}phase}}
&= \frac{N!(N+1)!}{(N-l)!(N+l+1)!},\qquad l=0,1,\ldots,N.
\end{aligned}$$

Substituting $N = 1$ checks all three 3D families at a glance: Basic gives $g_1 = 1$, $\max\text{-}r_E$ approximates $g_1 \approx \cos 54.94^\circ \approx 0.5744$ (closely matching exact $1/\sqrt{3} \approx 0.5774$), and in-phase gives $g_1 = \frac{1!\cdot 2!}{0!\cdot 3!} = 1/3$.

Evaluating the opposite-side speaker ($\vec u_\ell = -\vec n_s$) under in-phase gives $1 + 3(1/3)(-1) = 0$, so every loudspeaker feed gain is non-negative. First-order in-phase in 2D uses $g_1 = 1/2$. The table uses each mode's own front peak for half-power beamwidth and rear amplitude. For the drop in rear feed power, both modes use the same zero-order feed gain $1/L$ (see [E14-14](#e14-14)).

| Modal Weight Family | 1st-Order 3D Weight & $-3\ \mathrm{dB}$ HPBW | Sidelobes & Sweet-Spot Size | Target Use Case |
|---|---|---|---|
| **Basic** (all-$1$) | $g_1 = 1.000$; narrowest mainlobe ($104.9^\circ$) | Strong antiphase rear lobe ($-0.50$); smallest sweet spot | $< 700\ \mathrm{Hz}$ velocity-vector ($\vec r_V$) band & centered listening |
| **$\max\text{-}r_E$** | $g_1 = 1/\sqrt{3} \approx 0.577$; moderate mainlobe ($114.9^\circ$) | Normalized rear amplitude $-0.268$. With equal zero-order gain, rear feed power is $8.73\ \mathrm{dB}$ below Basic. Medium sweet spot | $> 700\ \mathrm{Hz}$ dual-band crossover in studios & VR domes |
| **in-phase** | $g_1 = 1/3 \approx 0.333$; widest mainlobe ($131.1^\circ$) | Zero negative sidelobes (all gains $\ge 0$); widest sweet spot | Concert halls, domes & multi-listener off-center cinemas |

In deployment, avoid applying 2D ring weights ($1/\sqrt{2}$) to a 3D spherical rig—rear antiphase crosstalk worsens—and always include phase-matched crossover filters plus diffuse-field gain compensation around $700\ \mathrm{Hz}$ to prevent loudness steps. Once high-frequency magnitude relaxation is developed in §14.6, we will compare SH-domain **HOA-MagLS** directly against sensor-domain **BSM-MagLS**.

<a name="sec-14-5"></a>

### 14.5 Wearable Irregular Micro-Aperture Arrays and Binaural Signal Matching (BSM)

#### Eyeglass Temples, Head Shadowing, and the BSM Objective

Before deriving wearable binaural synthesis, distinguish **Binaural Signal Matching (BSM)** here from **binaural LCMV / MVDR** in [Chapter 5, §5.5](05_beamforming.md#sec-5-5) and [§5.9](05_beamforming.md#sec-5-9). Binaural LCMV/MVDR targets hearing-aid noise reduction by imposing distortionless constraints on known talker directions and adapting to live noise covariance $\mathbf R_{nn}$. By contrast, BSM targets panoramic spatial capture on AR/VR headsets and smart glasses, designing fixed time-invariant filters that approximate the wearer's full-sphere free-field binaural HRTF manifold across all directions simultaneously.

Moving from spherical arrays to smart glasses or ear-worn devices breaks spherical harmonic orthogonality immediately: $M$ miniature microphones sit asymmetrically across nose pads, brow rims, and temples around a strongly scattering human head.

Whether sound wraps smoothly around the head or casts an acoustic shadow depends on comparing wavelength $\lambda$ against head circumference $2\pi a$. Recalling the rigid-sphere parameter $\kappa R$ from §14.2 and binaural cues from [Chapter 1, §1.2](01_problem-definition.md#sec-1-2), model an adult head as a rigid sphere of radius $a \approx 8.75\ \mathrm{cm}$ (matching the $a \approx 8.5\ \mathrm{cm}$ top-down schematic in Fig. 113(b), §14.9), parameterized by $\kappa a = 2\pi a / \lambda$.

When $\lambda \gg 2\pi a$ ($\kappa a \ll 1$), waves bend cleanly around the skull with near-zero ILD, leaving ITD dominant; when $\lambda \lesssim 2\pi a$ ($\kappa a \gtrsim 1$), the head acts as a baffle, boosting ipsilateral reflection while plunging the contralateral ear into a $10$–$20\ \mathrm{dB}$ high-frequency shadow (strong ILD). Setting the diffraction crossover $\kappa a = \frac{2\pi f a}{c} = 1$ defines the head-shadow frequency:

$$f_{\mathrm{hs}} = \frac{c}{2\pi a}.$$

With $c = 343\ \mathrm{m/s}$ and $a \approx 8.75\ \mathrm{cm}$ ($2\pi a \approx 55.0\ \mathrm{cm}$), $f_{\mathrm{hs}} \approx 624\ \mathrm{Hz}$ ($\approx 620\ \mathrm{Hz}$; at Fig. 113(b)'s $a \approx 8.5\ \mathrm{cm}$ schematic radius, $f_{\mathrm{hs}} \approx 642\ \mathrm{Hz}$). Thus at $200\ \mathrm{Hz}$ ($\lambda \approx 1.72\ \mathrm{m}$), $\kappa a \approx 0.32 \ll 1$ bends freely around the head, whereas at $4000\ \mathrm{Hz}$ ($\lambda \approx 8.6\ \mathrm{cm} \approx a$), $\kappa a \approx 6.4 \gg 1$ casts a pronounced shadow.

Look ahead to **Fig. 113(b)** in §14.9: four blue **Frame mics ($M = 4$)** sit along the front eyeglass rim rather than at the eardrums, so off-axis waves experience distinct diffraction delays and attenuation relative to ipsilateral ear `L` and shadowed ear `R`. **Failure Boundary**: Substituting free-field plane-wave steering vectors above $f_{\mathrm{hs}} \approx 620\ \mathrm{Hz}$ systematically mispredicts both contralateral ILDs and inter-mic phases.

How, then, can irregular sensor observations $\vec x(f) \in \mathbb{C}^{M \times 1}$ linearly synthesize $\hat p_e(f) = \vec w_e^H(f)\vec x(f)$ matching left ($e = \mathrm{L}$) and right ($e = \mathrm{R}$) eardrum pressures?

**BSM** adopts a direct modeling approach: sample $Q$ discrete directions $\Omega_1, \ldots, \Omega_Q$ around the head in an anechoic chamber or boundary-element simulation. At frequency $f$ (omitted below), let $\vec h(\Omega_q) \in \mathbb{C}^{M \times 1}$ denote the array manifold vector and $p_e(\Omega_q) \in \mathbb{C}$ denote the target-ear HRTF. Stacking all $Q$ directions yields $\mathbf H \in \mathbb{C}^{M \times Q}$ and $\vec p_e \in \mathbb{C}^{Q \times 1}$:

$$\begin{aligned}
\mathbf H&=\bigl[\vec h(\Omega_1),\ldots,\vec h(\Omega_Q)\bigr]
\in\mathbb{C}^{M\times Q},\\
\vec p_e&=\bigl[p_e(\Omega_1),\ldots,p_e(\Omega_Q)\bigr]^\top
\in\mathbb{C}^{Q\times 1}.
\end{aligned}\tag{14-14}$$

Check the conjugation carefully under $\hat p_e(\Omega_q) = \vec w_e^H \vec h(\Omega_q)$. Stacking all $Q$ directions into a row vector writes $\hat{\vec p}_e^\top = \vec w_e^H \mathbf H$; taking the Hermitian transpose $^H$ of both sides reverses the product order and turns $(\hat{\vec p}_e^\top)^H = \hat{\vec p}_e^*$, yielding **$\mathbf H^H \vec w_e = \hat{\vec p}_e^*$**. Thus left-multiplying column $\vec w_e$ by $\mathbf H^H$ fits the **conjugated target vector $\vec p_e^*$**; dropping the conjugate flips phase and reverses left/right ITD lead–lag.

#### Normal Equations for Complex Least-Squares BSM (BSM-LS)

Introduce non-negative directional quadrature weights $\mathbf W_\Omega = \operatorname{diag}(w_{\Omega,1}, \ldots, w_{\Omega,Q})$ (compensating grid solid angles or emphasizing the frontal view) and absolute diagonal loading $\varepsilon \ge 0$ per book convention N6 (limiting self-noise amplification without colliding with acoustic wavelength $\lambda$). **BSM-LS** minimizes:

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\bigl(\mathbf H^H\vec w_e-\vec p_e^*\bigr)^H
\mathbf W_\Omega\bigl(\mathbf H^H\vec w_e-\vec p_e^*\bigr)\\
&\quad+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-15}$$

Expanding Eq. (14-15) into a Hermitian quadratic form in $\vec w_e$ and $\vec w_e^H$:

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\vec w_e^H\bigl(\mathbf H\mathbf W_\Omega\mathbf H^H
+\varepsilon\mathbf I_M\bigr)\vec w_e\\
&\quad-\vec w_e^H\mathbf H\mathbf W_\Omega\vec p_e^*
-\vec p_e^\top\mathbf W_\Omega\mathbf H^H\vec w_e\\
&\quad+\vec p_e^\top\mathbf W_\Omega\vec p_e^*.
\end{aligned}$$

Taking the Wirtinger gradient with respect to $\vec w_e^*$ ([Chapter 0, §0.4](00_math-foundations.md#sec-0-4); [Appendix A, §16.3](16_appendix-symbols-math.md#sec-16-3)), let $\mathbf G = \mathbf H\mathbf W_\Omega\mathbf H^H$ and $\vec b_e = \mathbf H\mathbf W_\Omega\vec p_e^*$:

$$\frac{\partial J_{\mathrm{LS}}}{\partial \vec w_e^*}
=(\mathbf G+\varepsilon\mathbf I_M)\vec w_e-\vec b_e=\vec 0.$$

Whenever $\mathbf A = \mathbf G + \varepsilon\mathbf I_M$ is strictly positive definite, left-multiplying by $\mathbf A^{-1}$ yields the unique closed-form minimizer:

$$\begin{aligned}
\mathbf A
&=\mathbf G+\varepsilon\mathbf I_M,\\
\vec w_{e,\mathrm{LS}}
&=\mathbf A^{-1}\vec b_e
=\mathbf A^{-1}\mathbf H\mathbf W_\Omega\vec p_e^*.
\end{aligned}\tag{14-16}$$

Below $\approx 1.5\ \mathrm{kHz}$, wavelengths exceed head width, HRTF phase varies gently across angle, and human ITD sensitivity peaks; BSM-LS Eq. (14-16) fits both phase and magnitude accurately. Above $1.5$–$2\ \mathrm{kHz}$, however, rigid complex LS suffers severe magnitude collapse (Fig. 173).

![Figure 173: Wearable binaural signal matching: high-frequency phase-mismatch magnitude collapse and MagLS circle projection](../figures_en/fig173_wearable_bsm_phase_collapse.png)

Figure 173 previews the bridge from §14.5 to §14.6: **Panel (a)** illustrates irregular smart-glasses microphones displaced centimeters from eardrums $p_{\mathrm{L}}, p_{\mathrm{R}}$ under $10$–$20\ \mathrm{dB}$ contralateral head shadow and rapid phase wrapping; **Panel (b)** shows complex-plane geometry where rigid BSM-LS collapses output to $0$ (error $1 < 4$ versus $+1$), whereas BSM-MagLS relaxes the target to the dashed magnitude circle $|z| = m_{e,q}$ and projects output radially onto $+1$ to restore full loudness.

Individual anatomical mismatch creates a second boundary. Equation (14-14) assumes $\vec p_e$ matches the wearer's ears; substituting a generic dummy-head HRTF (such as KEMAR) preserves coarse left–right ITD/ILD cues, but shifts individual $6$–$12\ \mathrm{kHz}$ pinna notches—triggering **front–back reversals** and **elevation collapse** on the **Cone of Confusion**. Production spatial engines therefore pair dynamic head tracking (resolving front/back via live ITD gradients) with 3D pinna scans, anthropometric nearest-neighbor selection, or personalized BEM modeling.

Public benchmarks and motion-robust architectures for smart glasses and body-worn arrays provide clear engineering baselines:

| Benchmark or Method | Hardware Form Factor | Core Problem Addressed | Scope & Limitations |
|---|---|---|---|
| **EasyCom** (Donley et al., 2021) | $6$-mic AR glasses + egocentric video + 6DoF pose | Real noisy multi-talker conversation enhancement | Realistic head motion and reverberation; single fixed frame geometry |
| **Project Aria** (Engel et al., 2023) | $7$-mic egocentric research glasses | Multimodal spatial audio, localization, and egocentric perception | Research reference platform; higher power than consumer earbuds |
| **Subspace Hybrid MVDR** (Hafezi et al., 2023) | Head-worn multi-mic array (ICASSP 2023) | Non-stationary noise covariance under rapid head turns | Combines fixed dictionary beams with PCA adaptive post-filtering |
| **Deformable Wearable Array** (Corey & Singer, 2019) | Eyeglasses linked with chest/collar mics | Inter-sensor coordinate deformation during body motion | Relaxes rigid mounting, at the cost of aperture uncertainty |

Together, these studies show that accurate head-scattering manifold calibration and motion robustness often matter more on wearables than raw microphone count.

<a name="sec-14-6"></a>

### 14.6 High-Frequency Magnitude Least-Squares (BSM-MagLS) and Alternating Phase Projection

#### Why Rigid High-Frequency Phase Matching Carves Deep Magnitude Notches

Why does fitting complex phase hurt high-frequency magnitude so severely? Compare degrees of freedom: smart glasses carry roughly $M = 4$ microphones to fit $Q = 72+$ HRTF directions. Above $4\ \mathrm{kHz}$ ($\lambda \approx 8.6\ \mathrm{cm}$), a few centimeters of offset between eyeglass mics and the ear canal makes $p_e(\Omega_q)$ wrap rapidly in phase across angle—far faster than a $4$-dimensional subspace can follow.

Complex-plane geometry exposes the collapse immediately (Fig. 173(b)). Suppose a direction targets $-1$ (unit magnitude, $180^\circ$ phase) where the low-dimensional array can only emit non-negative reals. Outputting $+1$ incurs squared error $|1 - (-1)|^2 = 4$, whereas **going silent at $0$** cuts squared error fourfold to $|0 - (-1)|^2 = 1$. Forced to match rigid phase, BSM-LS prefers shutting off ($0$) over the opposite sign ($+1$), digging deep notches that sound hollow and dull.

Psychoacoustic **Duplex Theory** unlocks the solution: behavioral sensitivity to pure-tone fine-structure ITD weakens around $1.5\ \mathrm{kHz}$, while higher-frequency localization relies primarily on **ILD and monaural pinna spectral magnitudes** $|p_e(\Omega_q)|$. Geometrically, **BSM-MagLS** relaxes each target from a rigid point $p_e(\Omega_q)$ to **the entire circle of radius $m_{e,q} = |p_e(\Omega_q)|$** (Fig. 173(b)). Why does letting go of high-frequency absolute phase actually *rescue* spatial realism? Because stopping BSM-LS from zeroing out phase-conflicted directions preserves left–right ILD contrast and high-frequency pinna notches intact (Schörkhuber et al., 2018; Madmoni et al., 2020 / 2025).

#### Alternating Phase Projection and Proof of Monotonic Descent [★★ Advanced]

Replacing fixed $\vec p_e^*$ in Eq. (14-15) with variable-phase $\vec m_e \odot e^{-\mathrm{j}\vec\phi}$ (where $\vec m_e = [m_{e,1},\ldots,m_{e,Q}]^\top \ge 0$ and $\odot$ denotes entry-wise Hadamard multiplication; cf. [Appendix A, §16.1](16_appendix-symbols-math.md#sec-16-1)) gives:

$$\begin{aligned}
J_{\mathrm{MagLS}}(\vec w_e,\vec\phi)
&=\bigl\|\mathbf W_\Omega^{1/2}\bigl(\mathbf H^H\vec w_e
-\vec m_e\odot e^{-\mathrm{j}\vec\phi}\bigr)\bigr\|_2^2\\
&\quad+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-17}$$

By the reverse triangle inequality, every direction $q$ satisfies:

$$\begin{aligned}
\bigl|(\mathbf H^H\vec w_e)_q-m_{e,q}e^{-\mathrm{j}\phi_q}\bigr|^2
&=\bigl|\hat p_e(\Omega_q)-m_{e,q}e^{\mathrm{j}\phi_q}\bigr|^2\\
&\ge\bigl(|\hat p_e(\Omega_q)|-m_{e,q}\bigr)^2,
\end{aligned}$$

If both the target magnitude $m_{e,q}$ and the synthesized magnitude $|\hat p_e(\Omega_q)|$ are positive, equality requires the same phase, $\phi_q=\angle\hat p_e(\Omega_q)$ modulo $2\pi$. If either magnitude is zero, every phase gives the same error and the previous phase can be retained. Choosing a minimizing phase in each direction reduces Eq. (14-17) to weighted magnitude MSE plus the regularizer.

The alternating solver reuses $\mathbf A=\mathbf G+\varepsilon\mathbf I_M$ from Eq. (14-16) in two intuitive moves: **Step 1 (lock targets, turn filter knobs)** holds target phases $\vec\phi^{(t)}$ fixed and solves one closed-form linear system for $\vec w_e^{(t+1)}$; **Step 2 (slide each target radially to the nearest point on the circle)** keeps $\vec w_e^{(t+1)}$ fixed and sets $\phi_q^{(t+1)} = \angle\hat p_e^{(t+1)}(\Omega_q)$:

$$\begin{aligned}
\vec w_e^{(t+1)}&=\mathbf A^{-1}\mathbf H\mathbf W_\Omega
\bigl(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}}\bigr),\\
\phi_q^{(t+1)}
&=\angle\bigl(\vec w_e^{(t+1)H}\vec h(\Omega_q)\bigr),\\
&\quad q=1,\ldots,Q.
\end{aligned}\tag{14-18}$$

Whenever $\vec w_e^{(t+1)H}\vec h(\Omega_q) = 0$, retain the previous phase $\phi_q^{(t+1)} = \phi_q^{(t)}$. Writing $J^{(t)} = J(\vec w_e^{(t)}, \vec\phi^{(t)})$, monotonic descent follows in two steps:

1. **Weight update at fixed phase (lock targets, turn knobs).** For fixed $\vec\phi^{(t)}$ and positive definite $\mathbf A$, the cost $J(\vec w_e,\vec\phi^{(t)})$ is strictly convex in $\vec w_e$. The first line of Eq. (14-18) gives the unique minimizer, so $J(\vec w_e^{(t+1)},\vec\phi^{(t)})\le J^{(t)}$.
2. **Phase projection at fixed weights (slide targets onto circle).** $\varepsilon\|\vec w_e^{(t+1)}\|_2^2$ stays constant and all $Q$ directions decouple; setting $\phi_q^{(t+1)} = \angle\hat p_e^{(t+1)}(\Omega_q)$ achieves the lower bound $(|\hat p| - m)^2$ at every direction, so $J^{(t+1)} \le J(\vec w_e^{(t+1)}, \vec\phi^{(t)})$.

Combining the inequalities gives $J^{(t+1)}\le J^{(t)}$. The objective values converge because they are bounded below by zero. When $\varepsilon=0$, $M=Q$, and $\mathbf H$ is invertible, one weight update matches the prescribed phases. As $\varepsilon\to\infty$, the penalty drives $\|\vec w_e\|_2$ to zero. The normal matrix stays fixed, so its Cholesky factorization can be computed once before iteration. The accompanying NumPy code calls a general linear solver on the lower triangular factor and on its conjugate transpose in each iteration. A dedicated triangular solver can exploit their structure directly.

Use the preceding bin's solution to initialize local optimization at the current bin. [Schörkhuber et al., 2018, Eqs. (12)–(15)](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf#page=3) also apply a common phase rotation to reduce the difference between neighboring filters.

An efficient bin-by-bin recursive approximation starts from the low-frequency complex LS solution and predicts the next bin's phase by adding an expected phase advance $\Delta_\phi$ ([Hold et al., 2023](https://acris.aalto.fi/ws/portalfiles/portal/104923196/DAGA2023_Holdetal_MagLS_Phase_Continuation.pdf#page=3)):

$$\phi_q(f_k)=\angle\bigl[\vec w_e^H(f_{k-1})\vec h(\Omega_q,f_{k-1})\bigr]+\Delta_\phi,$$

followed by one linear solve against the current target magnitudes. The advance $\Delta_\phi$ can be set to zero, or estimated from low-frequency phase progression—either globally via the zeroth-order channel or per direction—to keep group delay smooth across frequency.

For dynamic head tracking, head-tracked BSM counter-rotates the target HRTF grid via $p_e(\mathbf R_{\mathrm{head}}^\top \Omega_q)$ to keep sound images world-locked (Madmoni et al., 2025). Under either iterative or recursive workflows, avoid independent phase jumps across adjacent bins: random inter-bin discontinuities produce severe **non-causal pre-ringing and wrap-around truncation artifacts** after IFFT into finite-length FIR filters, so cross-frequency phase continuity and global group-delay alignment are required before time-domain export.

#### Worked Calculation 14-2: Two-Mic Three-Direction BSM-LS Broadside Null vs. One-Step MagLS Recovery

Consider $M = 2$ brow-mounted microphones across $Q = 3$ directions (`bsm_ls_weights` & `bsm_magls_weights`). Following §14.2's SOFA / AmbiX listener-local azimuth convention, left endfire is $+90^\circ$, frontal broadside is $0^\circ$, and right endfire is $-90^\circ$ (opposite in sign to the clockwise $\theta$ in [Chapter 3, §3.1](03_array-geometry.md#sec-3-1)).

With equal weights $\mathbf W_\Omega = \mathbf I_3$, $\varepsilon = 0$, and unit-magnitude $\vec p_e$ carrying phase flip $-1$ at broadside $0^\circ$:

$$\mathbf H
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.
\tag{14-19}$$

**BSM-LS closed form**: $\mathbf H\mathbf H^H$ has diagonal entries $3$, off-diagonal entries $1(-\mathrm{j}) + 1(1) + 1(+\mathrm{j}) = 1$, and determinant $3 \times 3 - 1 \times 1 = 8$:

$$\mathbf H\mathbf H^H
=\begin{bmatrix}3 & 1\\1 & 3\end{bmatrix},\qquad
(\mathbf H\mathbf H^H)^{-1}
=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}.$$

With $\mathbf H\vec p_e^* = [1 - 1 + 1,\; \mathrm{j} - 1 - \mathrm{j}]^\top = [1, -1]^\top$, Eq. (14-16) gives:

$$\begin{aligned}
\vec w_{\mathrm{LS}}
&=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}
\begin{bmatrix}1\\-1\end{bmatrix}
=\begin{bmatrix}1/2\\-1/2\end{bmatrix},\\
\hat{\vec p}_{\mathrm{LS}}
&=\begin{bmatrix}
(1-\mathrm{j})/2 & 0 & (1+\mathrm{j})/2
\end{bmatrix}^\top,\\
|\hat{\vec p}_{\mathrm{LS}}|
&=\begin{bmatrix}1/\sqrt{2} & 0 & 1/\sqrt{2}\end{bmatrix}^\top.
\end{aligned}$$

Instead of flat $0\ \mathrm{dB}$ (magnitude $1$), BSM-LS drops endfire power by $-3.01\ \mathrm{dB}$ and creates an **exact $0$ ($-\infty\ \mathrm{dB}$) null straight ahead at broadside $0^\circ$**, incurring mean magnitude MSE $\frac{4 - 2\sqrt{2}}{3} \approx 0.390524$.

**BSM-MagLS in 1 step**: Starting from $\vec m_e = [1, 1, 1]^\top$ and $\vec\phi^{(0)} = [0, 0, 0]^\top$, the right-hand vector becomes $\mathbf H[1, 1, 1]^\top = [3, 1]^\top$, yielding:

$$\vec w_{\mathrm{MagLS}}^{(1)}
=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}
\begin{bmatrix}3\\1\end{bmatrix}
=\frac{1}{8}\begin{bmatrix}8\\0\end{bmatrix}
=\begin{bmatrix}1\\0\end{bmatrix}.$$

Checking $\vec w_{\mathrm{MagLS}}^{(1)H}\mathbf H = [1, 1, 1]$ confirms flat $0\ \mathrm{dB}$ across all three angles—**driving magnitude MSE to $0.0$ in a single step.**

**What this example shows**: In underdetermined high-frequency matching, releasing perceptually insensitive absolute phase degrees of freedom stops the array from sacrificing on-axis energy to compromise with conflicting phase reversals.

**Boundary note**: Applying unconstrained MagLS below $1.5\ \mathrm{kHz}$ allows independent left/right free phases to corrupt low-frequency ITDs, so production binaural renderers cross over smoothly from **low-frequency BSM-LS to high-frequency BSM-MagLS**.

#### Architectural Comparison: SH-Domain HOA-MagLS vs. Sensor-Domain BSM-MagLS [★★ Advanced]

With both HOA (§§14.2–14.4) and BSM-MagLS (§14.6) established, we can contrast the two complementary binaural MagLS architectures—**HOA-MagLS** (Schörkhuber et al., 2018) and **BSM-MagLS** (Madmoni et al., 2020 / 2025):

| Dimension | **HOA-MagLS (Spherical-Harmonic Domain)** | **BSM-MagLS (Microphone Sensor Domain)** |
|---|---|---|
| **Input stream** | Encoded $(N+1)^2$-channel HOA stream (spherical array or virtual scene) | Raw $M$-channel observations $\vec x(f)$ on an irregular wearable array |
| **Band crossover** | Start with the order-based frequency scale $\frac{N c}{2\pi r_{\mathrm{head}}}$ and check the transition from complex LS below to MagLS above | Start near $1.5$–$2\ \mathrm{kHz}$, the binaural perceptual transition region (BSM-LS below, BSM-MagLS above) |
| **Head tracking** | Lightweight block-diagonal Wigner-D inverse rotation in §14.3 (reducing to Eq. (14-9) at $N=1$) | Counter-rotates or recomputes target HRTF grid $p_e(\mathbf R_{\mathrm{head}}^\top\Omega_q)$ in sensor domain |
| **Best-fit hardware** | Spherical Ambisonic capture, VR audio engines, broadcast masters | Head-scattered irregular smart glasses and AR headsets |

When an encoded HOA stream is available, HOA-MagLS can improve the high-frequency HRTF magnitude fit at the available order and retain Wigner-D head tracking. The input order still limits the spatial detail the renderer can recover. On an irregular array subject to head scattering, BSM-MagLS fits the binaural HRTFs directly in the microphone domain. See [Schörkhuber et al., 2018, Eq. (12) and results](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf#page=3).

<a name="sec-14-7"></a>

### 14.7 Spatial Cue Preservation and Reference Mixing in Binaural Beamforming

#### From Binaural MVDR Collinear Collapse to Reference Mixing and the Role of BSM-MagLS

On binaural hearing aids and hearables, **where residual background noise sounds located** matters just as much as target intelligibility. Diffuse room noise naturally exhibits low mid- and high-frequency **Interaural Coherence (IC)** near zero, evoking spacious externalized envelopment.

As proven in [Chapter 5, §5.5](05_beamforming.md#sec-5-5), imposing single-target distortionless constraints $\vec w_e^H \vec a = a_{r_e}$ ($e \in \{\mathrm{L}, \mathrm{R}\}$) across an $M$-microphone binaural wearable array with reference sensors $r_{\mathrm{L}}, r_{\mathrm{R}}$ yields the closed-form **Binaural MVDR (BMVDR)** beamformer with a strictly collinear rank-one structure:

$$\vec w_{e,\mathrm{BMVDR}}
=\frac{\mathbf R_{nn}^{-1}\vec a}
{\vec a^H\mathbf R_{nn}^{-1}\vec a}a_{r_e}^*,
\qquad e\in\{\mathrm{L},\mathrm{R}\}.
\tag{14-20}$$

Writing the complex scalar ratio $\eta = a_{r_{\mathrm{R}}}^* / a_{r_{\mathrm{L}}}^*$, the right-ear filter equals $\vec w_{\mathrm{R},\mathrm{BMVDR}} = \eta\,\vec w_{\mathrm{L},\mathrm{BMVDR}}$. Denoting per-ear output noise variances by $\sigma_{\mathrm{L},\mathrm{out}}^2, \sigma_{\mathrm{R},\mathrm{out}}^2$ and cross-ear noise covariance by $r_{\mathrm{LR}}$, substituting into the interaural coherence $\mathrm{IC}_{\mathrm{out}} = |r_{\mathrm{LR}}| / \sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2\sigma_{\mathrm{R},\mathrm{out}}^2}$ defined below in Eq. (14-22) pulls $|\eta|$ cleanly out of numerator and denominator:

$$\begin{aligned}
r_{\mathrm{LR}}(0)
&=\eta\,\sigma_{\mathrm{L},\mathrm{out}}^2(0),\qquad
\sigma_{\mathrm{R},\mathrm{out}}^2(0)
=|\eta|^2\sigma_{\mathrm{L},\mathrm{out}}^2(0),\\
\mathrm{IC}_{\mathrm{out}}(0)
&=\frac{|\eta|\,\sigma_{\mathrm{L},\mathrm{out}}^2(0)}
{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(0)\cdot
|\eta|^2\sigma_{\mathrm{L},\mathrm{out}}^2(0)}}=1.
\end{aligned}$$

Regardless of how diffuse $\mathbf R_{nn}$ is, output interaural coherence locks strictly to $\mathrm{IC}_{\mathrm{out}} \equiv 1$—the $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}} \equiv 1$ "in-head collapse" of [Chapter 5, §5.5](05_beamforming.md#sec-5-5). Why does $\mathrm{IC} = 1$ yank ambience inside the head? Because both ears now receive identical noise waveforms up to one fixed gain and delay, just like playing a mono track over stereo headphones—stripping away the random inter-ear differences the brain relies on to sense a wide surrounding room.

Picture wearing hearing aids in a lively café: under pure BMVDR, clinking dishes and background chatter collapse from around the room into one cramped point inside your skull, right on top of the talker. Blending in a small fraction $\beta$ of raw ear microphones opens an acoustic vent that returns background ambience outside the head while keeping target localization exact (Fig. 174).

![Figure 174: Binaural MVDR spatial collapse mechanism and reference-mixing factor β envelopment–SNR trade-off](../figures_en/fig174_binaural_mvdr_collapse_beta.png)

Figure 174 summarizes this trade-off: **Panel (a)** contrasts rank-one in-head collapse at $\beta = 0$ against restored externalization at $\beta = 0.25$; **Panel (b)** plots residual-noise coherence (solid blue) against monaural SNR gain (dashed orange), showing $\mathrm{IC}_{\mathrm{out}}$ falling to $0.74$ at $\beta = 0.25$ for only $0.82\ \mathrm{dB}$ of SNR cost.

**Real-Voice Binaural Listening Clinic (G11 Part 1 — Headphones Required)**: Compare these two $16\ \mathrm{kHz}$, $3.6\ \mathrm{s}$, common-gain stereo clips synthesized from real speech and measured SADIE II KU100 HRIRs:

| Stereo Clip (Use Headphones) | Processing | Measured Residual Noise Coherence | What to Listen For |
|---|---|---|---|
| 1. [Binaural BMVDR Collapse](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) | Pure BMVDR ($\beta = 0$) | **$0.943$** | Residual room noise pulls tightly inside the center of the head |
| 2. [BMVDR + Ref Mix $\beta = 0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav) | $25\%$ raw binaural mix | **$0.618$** | Noise reduction stays strong while ambience opens naturally outside the head |

Unlike BSM-MagLS above, which uses fixed filters to fit full-sphere HRTFs, adaptive hearing-aid noise reduction must keep high noise attenuation while restoring diffuse ambience. Alongside BLCMV for directional interferers ([Chapter 5, §5.5](05_beamforming.md#sec-5-5)), the classic ultra-low-complexity solution for diffuse noise is **reference microphone mixing**.

#### Analytical IC-vs.-SNR Trade-Off Under Reference Microphone Mixing $\beta$

**BMVDR with Reference Mixing** forms a convex blend of $(1 - \beta)$ BMVDR and $\beta \in [0, 1]$ raw left/right reference microphones (selector vectors $\vec e_{r_{\mathrm{L}}}, \vec e_{r_{\mathrm{R}}}$):

$$\begin{aligned}
\tilde{\vec w}_{\mathrm{L}}(\beta)
&=(1-\beta)\vec w_{\mathrm{L},\mathrm{BMVDR}}
+\beta\vec e_{r_{\mathrm{L}}},\\
\tilde{\vec w}_{\mathrm{R}}(\beta)
&=(1-\beta)\vec w_{\mathrm{R},\mathrm{BMVDR}}
+\beta\vec e_{r_{\mathrm{R}}}.
\end{aligned}\tag{14-21}$$

Check target distortionlessness first: since $\vec w_{e,\mathrm{BMVDR}}^H \vec a = a_{r_e}$ and $\vec e_{r_e}^H \vec a = a_{r_e}$, every $\beta \in [0, 1]$ satisfies:

$$\tilde{\vec w}_e^H(\beta)\vec a=(1-\beta)a_{r_e}+\beta a_{r_e}=a_{r_e}.$$

Thus **target ITD and ILD remain completely distortionless at any mixing ratio**, while linearly independent $\vec e_{r_{\mathrm{L}}}$ and $\vec e_{r_{\mathrm{R}}}$ break rank-one collinearity whenever $\beta > 0$.

Writing per-ear output noise variance $\sigma_{e,\mathrm{out}}^2(\beta)$ ($e \in \{\mathrm{L}, \mathrm{R}\}$) and cross-ear noise covariance $r_{\mathrm{LR}}(\beta)$, the unsquared magnitude output coherence $\mathrm{IC}_{\mathrm{out}}(\beta) \in [0, 1]$ relates to [Chapter 5, §5.5](05_beamforming.md#sec-5-5)'s magnitude-squared coherence via $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}} = \mathrm{IC}_{\mathrm{out}}^2$:

$$\begin{aligned}
\sigma_{e,\mathrm{out}}^2(\beta)
&=\tilde{\vec w}_e^H(\beta)\,\mathbf R_{nn}\,
\tilde{\vec w}_e(\beta),\\
r_{\mathrm{LR}}(\beta)
&=\tilde{\vec w}_{\mathrm{L}}^H(\beta)\,\mathbf R_{nn}\,
\tilde{\vec w}_{\mathrm{R}}(\beta),\\
\mathrm{IC}_{\mathrm{out}}(\beta)
&=\frac{|r_{\mathrm{LR}}(\beta)|}
{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(\beta)\,
\sigma_{\mathrm{R},\mathrm{out}}^2(\beta)}}.
\end{aligned}\tag{14-22}$$

In the positive symmetric $\gamma_{\mathrm{in}} = 0.2$ example below, $\mathrm{IC}_{\mathrm{out}}(\beta)$ decreases monotonically with $\beta$. In general, however, monotonicity does not always hold. For negatively correlated noise with covariance:

$$\mathbf R_{nn}=\begin{bmatrix}1 & -0.5\\ -0.5 & 1\end{bmatrix},$$

the symmetric formula below ($\gamma_{\mathrm{in}} = -0.5$) gives $\sigma_{\mathrm{out}}^2(\beta) = 0.25 + 0.75\beta^2$ and $r_{\mathrm{LR}}(\beta) = 0.25 - 0.75\beta^2$, so $\mathrm{IC}_{\mathrm{out}}(\beta) = \frac{|0.25 - 0.75\beta^2|}{0.25 + 0.75\beta^2}$ drops to zero at $\beta = 1/\sqrt{3} \approx 0.577$ and then rebounds to $0.5$ at $\beta = 1$.

#### Worked Calculation 14-3: Diffuse-Field IC Collapse and Mixing Recovery (with Figure 77)

Evaluate a symmetric $M = 2$ binaural array (`binaural_coherence_with_mixing`) with $r_{\mathrm{L}} = 1, r_{\mathrm{R}} = 2$ ($0$-based `(0, 1)`), frontal target $\vec a = [1, 1]^\top$, $\phi_s = 1$ ($0\ \mathrm{dB}$ input SNR), unit noise variances, and real input coherence $\gamma_{\mathrm{in}} = 0.2$:

1. **Pure BMVDR ($\beta = 0$)**: Because $\mathbf R_{nn}^{-1}[1, 1]^\top = \frac{1}{1+\gamma_{\mathrm{in}}}[1, 1]^\top$, Eq. (14-20) normalizes to $\vec w_{\mathrm{L}} = \vec w_{\mathrm{R}} = [0.5, 0.5]^\top$. Output variance drops to $\sigma_{\mathrm{out}}^2 = (1 + \gamma_{\mathrm{in}})/2 = 0.6$ ($+2.22\ \mathrm{dB}$ SNR gain), while $r_{\mathrm{LR}}(0) = 0.6$ collapses $\mathrm{IC}_{\mathrm{out}}(0) = 1.00000$.

2. **Reference mixing $\beta \in (0, 1]$**: Eq. (14-21) gives $\tilde{\vec w}_{\mathrm{L}} = \frac{1}{2}[1+\beta, 1-\beta]^\top$ and $\tilde{\vec w}_{\mathrm{R}} = \frac{1}{2}[1-\beta, 1+\beta]^\top$. Expanding the quadratic forms $\tilde{\vec w}_{\mathrm{L}}^H\mathbf R_{nn}\tilde{\vec w}_{\mathrm{L}}$ and $\tilde{\vec w}_{\mathrm{L}}^H\mathbf R_{nn}\tilde{\vec w}_{\mathrm{R}}$ gives:

    $$\begin{aligned}
    \sigma_{\mathrm{out}}^2(\beta)
    &=\tfrac{1}{4}\bigl[(1+\beta)^2+(1-\beta)^2
    +2\gamma_{\mathrm{in}}(1-\beta^2)\bigr]\\
    &=\frac{1+\gamma_{\mathrm{in}}}{2}
    +\frac{1-\gamma_{\mathrm{in}}}{2}\beta^2
    =0.6+0.4\beta^2,\\
    r_{\mathrm{LR}}(\beta)
    &=\tfrac{1}{4}\bigl[2(1-\beta^2)
    +\gamma_{\mathrm{in}}\bigl((1+\beta)^2+(1-\beta)^2\bigr)\bigr]\\
    &=\frac{1+\gamma_{\mathrm{in}}}{2}
    -\frac{1-\gamma_{\mathrm{in}}}{2}\beta^2
    =0.6-0.4\beta^2,\\
    \mathrm{IC}_{\mathrm{out}}(\beta)
    &=\frac{0.6-0.4\beta^2}{0.6+0.4\beta^2}
    =\frac{3-2\beta^2}{3+2\beta^2}.
    \end{aligned}$$

Check three key operating points:

- **$\beta = 0.2$**: $\sigma_{\mathrm{out}}^2 = 0.616$ ($+2.10\ \mathrm{dB}$ SNR gain, just $0.11\ \mathrm{dB}$ below pure BMVDR) with $\mathrm{IC}_{\mathrm{out}} = 73/77 \approx 0.94805$;
- **$\beta = 0.5$**: $\sigma_{\mathrm{out}}^2 = 0.700$ ($+1.55\ \mathrm{dB}$ gain) while $\mathrm{IC}_{\mathrm{out}}$ falls significantly to $5/7 \approx 0.71429$;
- **$\beta = 1.0$**: raw pass-through restores $\mathrm{IC}_{\mathrm{out}} = 0.20000$ at $0\ \mathrm{dB}$ SNR gain.

Beyond scalar reference mixing, Marquardt, Hohmann, & Doclo (2015) and Marquardt & Doclo (2018) generalize IC preservation to **coherence-constrained binaural multi-channel Wiener filtering (BMWF-IC)** and **partial noise estimation with spectral postfiltering**, achieving finer noise-reduction versus spatial-envelopment trade-offs on general asymmetric hearing-aid arrays.

![Figure 77: High-frequency Binaural Signal Matching (BSM-LS vs. MagLS) and diffuse-noise interaural coherence preservation](../figures_en/fig77_bsm_ls_vs_magls.png)

Figure 77 synthesizes §§14.5–14.7 across four panels:

- **Panel (a) Two-mic three-direction benchmark**: At broadside $0^\circ$, red BSM-LS drops to $0$ while endfires drop to $1/\sqrt{2} \approx 0.707$; green BSM-MagLS matches gray target $1.0$ across all three angles in one step.
- **Panel (b) $4\ \mathrm{kHz}$ left-ear ($+90^\circ$) azimuthal pattern**: A $2.5\ \mathrm{cm}$-radius 4-mic ring ($Q = 72$ angles, $\mathbf W_\Omega = \mathbf I_{72}, \varepsilon = 0.05$, head-shadow envelope $1 + 0.55\sin\varphi$; see [E14-06](#e14-06) for the coarser $Q = 12$ check) fits the left-ear target (solid gray). Dashed red BSM-LS suffers $> 12\ \mathrm{dB}$ contralateral ripples across $210^\circ$–$330^\circ$ (MSE $0.2483$), whereas dash-dot green $25$-iter BSM-MagLS tracks the envelope smoothly (MSE $0.00058$).
- **Panel (c) Monotonic BSM-MagLS descent**: Confirms $J^{(t+1)} \le J^{(t)}$ across $t = 1..25$, with most reduction occurring in the first $10$ iterations.
- **Panel (d) BMVDR reference-mixing $\beta$ trade-off**: Dual y-axes separate spatial fidelity from noise reduction over $\beta \in [0, 1]$. The solid purple curve (left axis; markers at $\beta = 0, 0.2, 0.5, 1.0$) drops smoothly from $1.0$ to $0.2$, while the dashed orange curve (right axis) tracks monaural SNR gain from $+2.22\ \mathrm{dB}$ to $0\ \mathrm{dB}$—showing that modest mixing ($\beta \in [0.3, 0.5]$) recovers wide ambience at tiny SNR cost.

<a name="sec-14-8"></a>

### 14.8 Turbulent Wind-Noise Physics on Micro-Aperture Wearable Arrays

#### Why Corcos Convective Turbulence Coherence Lengths Are Far Shorter Than Acoustic Wavelengths

When walking briskly, cycling, or taking calls on a breezy street wearing TWS earbuds, the primary disturbance facing two-microphone beamformers is **turbulent wind noise**. Beginners often picture wind as a far-field low-frequency acoustic wave that a $d = 1.5\ \mathrm{cm}$ differential pair should cancel cleanly. Physically, the opposite occurs: wind rumble at a microphone diaphragm is *not* an acoustic wave traveling at $c \approx 343\ \mathrm{m/s}$, but **local turbulent boundary-layer hydrodynamic pseudo-sound** shed across pinna folds and earbud edges.

The **Corcos (1964) turbulent wall-pressure cross-spectral model** captures this speed gap like a **bullet train versus a slow stroll**: acoustic waves cross a $1.5\ \mathrm{cm}$ earbud at $343\ \mathrm{m/s}$ in tens of microseconds so both mics see nearly identical pressure, whereas shed wind eddies drift at $U_c \approx 2$–$5\ \mathrm{m/s}$ ($0.6$–$0.8\,U_\infty$) and break apart before reaching the second mic. Across streamwise spacing $d$, wind spatial coherence magnitude $\gamma_{\mathrm{wind}}(f)$ decays exponentially with convective wavenumber $\kappa_c = 2\pi f / U_c$, in stark contrast to 3D isotropic acoustic diffuse coherence $\gamma_{\mathrm{acoustic}}(f)$:

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}
\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)\\
&=\frac{\sin(2\pi fd/c)}{2\pi fd/c}.
\end{aligned}\tag{14-23}$$

Here $\alpha_{\mathrm{long}} \approx 0.14$ streamwise (cross-stream decay is even steeper at $\alpha_{\mathrm{lat}} \approx 0.7$). Note that Eq. (14-23) gives the coherence **magnitude**; under phasor factor $e^{+\mathrm{j}\omega t}$, the full streamwise complex coherence of downstream mic $2$ relative to upstream mic $1$ carries the convective phase lag $\Gamma_{21,\mathrm{wind}}(f) = \gamma_{\mathrm{wind}}(f)\,e^{-\mathrm{j}2\pi f d / U_c}$.

Plugging earbud numbers $d = 0.015\ \mathrm{m}, U_c = 3.0\ \mathrm{m/s}, c = 343\ \mathrm{m/s}$ exposes the huge contrast at $250\ \mathrm{Hz}$ and $1000\ \mathrm{Hz}$:

- **Far-field diffuse sound**: At $250\ \mathrm{Hz}$, the acoustic phase product $2\pi fd / c \approx 0.0687\ \mathrm{rad}$ keeps $\gamma_{\mathrm{acoustic}} \approx 0.9992$—ambient sound is nearly identical across both mics.
- **Convective wind turbulence**: At $250\ \mathrm{Hz}$, $2\pi fd / U_c = 2.5\pi \approx 7.854\ \mathrm{rad}$ drops coherence magnitude to $\gamma_{\mathrm{wind}} \approx 0.333$ with $e^{-\mathrm{j}2.5\pi} = -\mathrm{j}$ ($\operatorname{Re}\{\Gamma_{21,\mathrm{wind}}\} = 0$); by $1000\ \mathrm{Hz}$, magnitude plunges to $0.012$—nearly **spatially uncorrelated** across $15\ \mathrm{mm}$.

#### Mechanism of Superdirective Wind-Noise Amplification and Detection Gating

Seeing that wind buffeting is spatially incoherent explains why [Chapter 5, §5.3 superdirective beamformers](05_beamforming.md#sec-5-3) amplify wind outdoors. For a two-mic endfire differential output $y = x_1 - e^{-\mathrm{j}\omega\tau} x_2$ (target propagating mic $1 \to 2$, $x_2 = e^{-\mathrm{j}\kappa d} x_1$), let both mics share wind variance $\sigma_w^2$ and cross-spectrum $\mathbb{E}[v_2 v_1^*] = \sigma_w^2\gamma_{\mathrm{wind}}(f)e^{\mp\mathrm{j}2\pi f d/U_c}$ (minus downstream, plus upstream). Expanding differential wind variance alongside target response gives:

$$\begin{aligned}
|H_{\mathrm{card}}(f)|
&=\bigl|1-e^{-\mathrm{j}2\kappa d}\bigr|=2|\sin(\kappa d)|
\quad(\tau=d/c),\\
|H_{\mathrm{dip}}(f)|
&=\bigl|1-e^{-\mathrm{j}\kappa d}\bigr|=2|\sin(\kappa d/2)|
\quad(\tau=0),\\
\sigma_{\mathrm{diff,wind}}^2(f)
&=\mathbb{E}\bigl[\lvert v_1-e^{-\mathrm{j}\omega\tau}v_2\rvert^2\bigr]\\
&=2\sigma_w^2-2\operatorname{Re}\bigl\{
e^{-\mathrm{j}\omega\tau}\mathbb{E}[v_2 v_1^*]\bigr\}\\
&=2\sigma_w^2\bigl[1-\gamma_{\mathrm{wind}}(f)
\cos(2\pi fd/U_c\pm\omega\tau)\bigr].
\end{aligned}$$

The plus sign in $\pm\omega\tau$ corresponds to downstream flow (mic $1 \to 2$, adding internal delay $\tau$ to convective lag $d/U_c$), and the minus sign to upstream flow. Once wind becomes spatially incoherent ($\gamma_{\mathrm{wind}} \to 0$), the cross term vanishes and differential noise immediately doubles to $2\sigma_w^2$ ($+3.01\ \mathrm{dB}$).

At $250\ \mathrm{Hz}$ ($\lambda = 1.37\ \mathrm{m}$) and $d = 1.5\ \mathrm{cm}$, a **three-step causal chain** explains the wind blow-up:

1. **Subtraction cancels $\approx 86\%$ of speech**: Because $d \ll \lambda$ ($\kappa d \approx 0.0687\ \mathrm{rad}$), cardioid subtraction ($\tau = d/c$) shrinks desired speech amplitude to $2\sin(\kappa d) \approx 0.137$, wiping out $\approx 86.3\%$ of target loudness;
2. **Forced $7.3\times$ ($+17.25\ \mathrm{dB}$) equalization**: Restoring flat speech gain forces an equalization boost of $1/[2\sin(\kappa d)] \approx 7.3\times$ for a cardioid—or $14.6\times$ ($+23.26\ \mathrm{dB}$) for a zero-delay dipole ($\tau = 0$);
3. **Incoherent wind explodes by $\approx +20.3\ \mathrm{dB}$**: Unlike correlated far-field sound, uncorrelated wind doubles in power upon subtraction ($+3.01\ \mathrm{dB}$ for dipole at $\cos 2.5\pi = 0$; $+3.11\ \mathrm{dB}$ downstream or $+2.91\ \mathrm{dB}$ upstream for cardioid). Adding the equalization boost leaves output low-band wind **$+20.2$ to $+20.4\ \mathrm{dB}$ ($\approx +20.3\ \mathrm{dB}$, cardioid) and $+26.3\ \mathrm{dB}$ (dipole)** louder than a single bare mic.

Commercial hearables therefore run real-time wind detectors tracking **low-frequency inter-mic coherence drops plus steep sub-$500\ \mathrm{Hz}$ energy tilt**. When $50$–$500\ \mathrm{Hz}$ coherence falls below acoustic bounds amid surging low-band power, the pipeline boosts diagonal loading (relaxing toward delay-and-sum) or hands low-frequency capture over to occluded internal sensors.

**Strouhal Vortex-Shedding Physics of Open-Cell Foam and Fur Windscreens**: Airflow at speed $U$ past a bare bluff body (such as a microphone capsule or earbud stem of diameter $D$) sheds Kármán vortices at the **Strouhal frequency** $f_{\mathrm{St}} = \mathrm{St}\,U / D$ (written $f_{\mathrm{St}}$ to distinguish it from sampling rate $f_s$; $\mathrm{St} \approx 0.2$ for cylindrical stems in subcritical flow). At cycling speed $U = 5\ \mathrm{m/s}$ and $D = 6\ \mathrm{mm}$, shedding falls at $f_{\mathrm{St}} = 0.2 \times 5 / 0.006 \approx 167\ \mathrm{Hz}$—right inside human vocal fundamentals, where simple high-pass filtering cannot remove it cleanly.

Open-cell foam and fur ("deadcat") windscreens suppress wind via **two coupled mechanisms**:

1. **Enlarged aerodynamic diameter**: Expanding effective diameter $D_{\mathrm{eff}} \gg D$ lowers vortex-shedding frequency and moves turbulent eddy formation away from the diaphragm so evanescent pressure decays before reaching the port.
2. **Porous spatial averaging**: Small convective eddies ($\ell_c \sim U_c / \omega \ll D_{\mathrm{eff}}$) average out across the porous surface, whereas long-wavelength acoustic waves ($\kappa D_{\mathrm{eff}} \ll 1$) pass with minimal cancellation.

Thick windscreens deliver $15$–$30\ \mathrm{dB}$ of low-frequency wind rejection at a cost of $1$–$4\ \mathrm{dB}$ high-frequency insertion loss, degrading rapidly when clogged by sweat or rain. Ultra-compact TWS earbuds cannot fit thick foam and therefore combine recessed mesh ports with §14.8 Corcos coherence detection and §14.9 cross-modal own-voice fusion.

<a name="sec-14-9"></a>

### 14.9 Cross-Modal Own-Voice Fusion of Air-Conduction and Occluded In-Ear / Bone-Conduction Sensors

#### Ear-Canal Occlusion Effect and High-Frequency Bone-Conduction Roll-Off

When the wearer speaks, own-voice energy reaches an earbud along two complementary physical pathways: airborne radiation diffracting around the cheek to outer **air-conduction microphones**, and vocal-tract, mandible, and skull-cartilage vibrations exciting pressure inside the eartip-sealed ear canal (captured by an inward **In-Ear Microphone**) or driving a **Voice Pickup Unit (VPU)** bone-conduction accelerometer pressed against the ear-canal wall.

![Figure 113: Acoustic anatomy of wearable micro-arrays and cross-modal own-voice pathways](../figures_en/fig113_wearable_own_voice_anatomy.png)

Figure 113 links both wearable acoustic regimes side by side. **Panel (a)** illustrates cross-modal own-voice pathways: outer air-conduction mics sit directly in Corcos wind while capturing natural broadband fricatives, whereas occluded in-ear mics and bone-conduction VPUs remain shielded behind the eartip. **Panel (b)** connects back to §14.5, showing four blue **Frame mics ($M = 4$)** arrayed along the front brow of an $a \approx 8.5\ \mathrm{cm}$ head, where high-frequency head shadow (ILD) and diffraction delay (ITD) mandate head-mounted BSM manifolds.

Focusing on Panel (a)'s air–bone synergy, imagine saying crisp sibilants like "sixty-four" in a stiff breeze: low-frequency vowel energy travels cleanly through skull tissue into the sealed ear canal without wind interference, while the high-frequency `/s/` hiss above $2\ \mathrm{kHz}$ cannot cross bone and relies on the outer air mic once wind turbulence fades. Two complementary bands emerge:

- **Low-frequency occlusion boost and wind isolation**: Plug your ears while speaking or crunching a cracker and your head immediately booms—the sealed canal acts like a tiny bicycle pump trapping skull vibrations that would otherwise vent outward. Across $100$–$800\ \mathrm{Hz}$, this **Occlusion Effect (OE)** elevates low-frequency in-ear own-voice pressure (depending on seal, insertion depth, and sensor placement) while physically shielding the canal from external wind and ambient noise.
- **High-frequency bone roll-off and naive-equalization hiss**: Above $2\ \mathrm{kHz}$ across unvoiced fricatives and plosives (`/s/`, `/sh/`, `/t/`), soft-tissue and housing coupling steeply attenuates bone conduction—precisely where outdoor wind turbulence fades and outer air mics retain clean SNR. Multiplying a single in-ear sensor by naive inverse gain $1/H_{\mathrm{occ}}(f)$ boosts internal circuit thermal noise tens-fold into loud high-frequency hiss.

During hardware selection, distinguish an **in-ear feedback microphone** from a **bone-conduction accelerometer (VPU)**. Although the unified linear model below combines both into $H_{\mathrm{occ}}(f)$, a bone-conduction VPU's mechanical bandwidth typically rolls off above $1$–$2\ \mathrm{kHz}$ and depends heavily on contact pressure against concha cartilage, so loose fit causes amplitude and phase drift. Moreover, while a VPU rejects airborne noise, it directly picks up footsteps, chewing, swallowing, and housing rubs, requiring voice activity detection and online relative-transfer-function tracking.

#### Derivation of Distortionless Cross-Modal MVDR and Wiener Post-Filtered (MMSE) Fusion [★★ Advanced]

Stack outer reference air-mic spectrum $Y_{\mathrm{air}}(f)$ atop occluded in-ear / VPU spectrum $Y_{\mathrm{in}}(f)$ into $\vec y(f) \in \mathbb{C}^{2 \times 1}$, choosing **clean outer-mic own-voice $S_{\mathrm{air}}(f)$** as our natural-timbre reference (suppressing $f$):

$$\begin{aligned}
\vec y
&=\begin{bmatrix}Y_{\mathrm{air}}\\Y_{\mathrm{in}}\end{bmatrix}
=\vec c\,S_{\mathrm{air}}+\vec v,\\
\vec c
&=\begin{bmatrix}1\\H_{\mathrm{occ}}\end{bmatrix},\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H].
\end{aligned}\tag{14-24}$$

Here $H_{\mathrm{occ}} \in \mathbb{C}$ is the cross-modal own-voice relative transfer function ($|H_{\mathrm{occ}}| > 1$ at low frequencies, $|H_{\mathrm{occ}}| \ll 1$ at high frequencies; tracked online during quiet wind-free own-voice segments). Own-voice PSD is $\phi_s = \mathbb{E}[|S_{\mathrm{air}}|^2] > 0$, noise covariance $\mathbf R_{nn} \succ \mathbf 0$ combines wind, ambient noise, and sensor thermal floors, and speech is uncorrelated with noise ($\mathbb{E}[S_{\mathrm{air}}\vec v^H] = \vec 0^\top$).

Minimizing output noise $\vec g^H\mathbf R_{nn}\vec g$ subject to the distortionless constraint $\vec g^H \vec c = 1$ follows [Chapter 5, §5.4](05_beamforming.md#sec-5-4) directly to yield **cross-modal MVDR fusion** $\vec g_{\mathrm{MVDR}}$.

Next, minimize mean-square error $\mathbb{E}[|\vec g^H\vec y - S_{\mathrm{air}}|^2]$. Under uncorrelated speech and noise, $\mathbf R_{yy} = \phi_s\vec c\vec c^H + \mathbf R_{nn}$ and $\mathbb{E}[\vec y S_{\mathrm{air}}^*] = \phi_s\vec c$. Expanding MSE and setting its Wirtinger gradient with respect to $\vec g^*$ to zero ([Chapter 0, §0.4.1](00_math-foundations.md#sec-0-4-1)) yields:

$$\begin{aligned}
\mathrm{MSE}(\vec g)
&=\vec g^H\mathbf R_{yy}\vec g
-\phi_s\vec g^H\vec c-\phi_s\vec c^H\vec g+\phi_s,\\
\frac{\partial\,\mathrm{MSE}}{\partial\vec g^*}
&=\mathbf R_{yy}\vec g-\phi_s\vec c=\vec 0
\;\;\Longrightarrow\;\;
\vec g_{\mathrm{MMSE}}=\phi_s\mathbf R_{yy}^{-1}\vec c.
\end{aligned}$$

Applying the Sherman–Morrison rank-one inverse identity ([Chapter 0, §0.3.4](00_math-foundations.md#sec-0-3-4)) gives:

$$\begin{aligned}
\mathbf R_{yy}^{-1}\vec c
&=\left(\mathbf R_{nn}^{-1}
-\frac{\phi_s\mathbf R_{nn}^{-1}\vec c\vec c^H\mathbf R_{nn}^{-1}}
{1+\phi_s\vec c^H\mathbf R_{nn}^{-1}\vec c}\right)\vec c\\
&=\frac{\mathbf R_{nn}^{-1}\vec c}
{1+\phi_s\vec c^H\mathbf R_{nn}^{-1}\vec c}.
\end{aligned}$$

Multiplying both sides by $\phi_s$, then multiplying numerator and denominator by the positive scalar $\vec c^H\mathbf R_{nn}^{-1}\vec c$ to isolate $\gamma_{\mathrm{out}} = \phi_s(\vec c^H\mathbf R_{nn}^{-1}\vec c)$ and $\vec g_{\mathrm{MVDR}}$, factors the **MMSE multi-channel Wiener solution** cleanly into cross-modal MVDR cascaded with a scalar Wiener post-filter:

$$\begin{aligned}
\vec g_{\mathrm{MVDR}}
&=\frac{\mathbf R_{nn}^{-1}\vec c}
{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\sigma_{\mathrm{out,MVDR}}^2
&=\frac{1}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\gamma_{\mathrm{out}}
&=\phi_s\bigl(\vec c^H\mathbf R_{nn}^{-1}\vec c\bigr),\\
\vec g_{\mathrm{MMSE}}
&=\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}
\vec g_{\mathrm{MVDR}}.
\end{aligned}\tag{14-25}$$

Substituting the normal equation $\mathbf R_{yy}\vec g_{\mathrm{MMSE}} = \phi_s\vec c$ back into the expanded $\mathrm{MSE}(\vec g)$ cancels the first two terms ($\vec g_{\mathrm{MMSE}}^H(\phi_s\vec c) - \phi_s\vec g_{\mathrm{MMSE}}^H\vec c = 0$); applying $\vec c^H\vec g_{\mathrm{MVDR}} = 1$ yields the closed-form minimum MSE:

$$\begin{aligned}
\mathrm{MSE}_{\mathrm{MMSE}}
&=\phi_s\bigl(1-\vec c^H\vec g_{\mathrm{MMSE}}\bigr)\\
&=\phi_s\left(1-\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}\right)
=\frac{\phi_s}{1+\gamma_{\mathrm{out}}}.
\end{aligned}$$

Under uncorrelated channel noises $\mathbf R_{nn} = \operatorname{diag}(\sigma_{\mathrm{air}}^2, \sigma_{\mathrm{in}}^2)$ with $q = \vec c^H\mathbf R_{nn}^{-1}\vec c$:

$$\begin{aligned}
q
&=\frac{1}{\sigma_{\mathrm{air}}^2}
+\frac{|H_{\mathrm{occ}}|^2}{\sigma_{\mathrm{in}}^2},\\
g_{\mathrm{MVDR},2}
&=\frac{H_{\mathrm{occ}}/\sigma_{\mathrm{in}}^2}{q}.
\end{aligned}$$

Thus **fused output SINR equals the exact algebraic sum of outer-mic SNR and in-ear SNR**—classic **Maximal Ratio Combining (MRC)**, where each sensor votes in proportion to its local SNR at that frequency so the cleaner channel takes over automatically.

When heavy wind swamps the outer mic at low frequencies ($\sigma_{\mathrm{air}}^2 \to \infty$), $\vec g_{\mathrm{MVDR}} \to [0, 1/H_{\mathrm{occ}}^*]^\top$; the conjugate star ensures that conjugate inner-product filtering $\hat S = g_2^* Y_{\mathrm{in}} = (1/H_{\mathrm{occ}})(H_{\mathrm{occ}}S_{\mathrm{air}} + v_{\mathrm{in}})$ cancels both magnitude and phase of $H_{\mathrm{occ}}$ to restore natural timbre. When bone conduction vanishes at high frequencies ($H_{\mathrm{occ}} \to 0$), $\vec g_{\mathrm{MVDR}} \to [1, 0]^\top$ automatically shuts off in-ear noise amplification.

When severe wind and ambient noise overwhelm even high-frequency air paths—leaving only low-pass body-conducted cues—modern hearables pair linear MVDR/MMSE front-ends with **lightweight neural bandwidth extension**: from time-domain SEANet (Tagliasacchi et al., 2020), through low-latency **Configurable EBEN** (Hauret et al., 2023), to memory-constrained hybrid Transformer–Mamba **TRAMBA** (Sui et al., 2024).

#### Worked Calculation 14-4: Cross-Modal Fusion Under 250 Hz Wind vs. 4000 Hz Roll-Off

With unit own-voice power $\phi_s = 1.0$, evaluate Eq. (14-25) at $250\ \mathrm{Hz}$ and $4000\ \mathrm{Hz}$ (`cross_modal_mvdr_mmse`):

1. **Low frequency $250\ \mathrm{Hz}$ (heavy outer wind + ear-canal occlusion boost)**: $H_{\mathrm{occ}} = 2.0$ ($\vec c = [1, 2]^\top$), outer wind $\sigma_{\mathrm{air}}^2 = 4.0$ (air SINR $-6.02\ \mathrm{dB}$), sealed in-ear floor $\sigma_{\mathrm{in}}^2 = 0.04$ (in-ear SINR $100 \leftrightarrow +20.00\ \mathrm{dB}$):

    $$\begin{aligned}
    \mathbf R_{nn}^{-1}\vec c
    &=\begin{bmatrix}1/4.0 & 2.0/0.04\end{bmatrix}^\top
    =\begin{bmatrix}0.25 & 50\end{bmatrix}^\top,\\
    \vec c^H\mathbf R_{nn}^{-1}\vec c
    &=0.25+100=\frac{401}{4},\\
    \vec g_{\mathrm{MVDR}}(250\ \mathrm{Hz})
    &=\frac{4}{401}\begin{bmatrix}0.25\\50\end{bmatrix}
    =\begin{bmatrix}1/401\\200/401\end{bmatrix}.
    \end{aligned}$$

    Distortionless check: $\frac{1}{401}(1) + \frac{200}{401}(2) = 1$. Outer wind weight drops to $0.00249$ while the in-ear channel receives $\approx 0.5$ de-occlusion gain, reaching $\mathrm{SINR}_{\mathrm{out}} = 100.25$ (**$+20.01\ \mathrm{dB}$**, $> 26\ \mathrm{dB}$ above the outer mic).

2. **High frequency $4000\ \mathrm{Hz}$ (wind subsided + severe bone roll-off)**: $H_{\mathrm{occ}} = 0.1$ ($-20\ \mathrm{dB}$, $\vec c = [1, 0.1]^\top$), outer ambient $\sigma_{\mathrm{air}}^2 = 0.05$ (air SINR $+13.01\ \mathrm{dB}$), in-ear floor $\sigma_{\mathrm{in}}^2 = 0.04$ (in-ear SNR $-6.02\ \mathrm{dB}$). Naive $10\times$ inverse equalization would blow $\sigma_{\mathrm{in}}^2$ up $100\times$ to $4.0$ ($+20.00\ \mathrm{dB}$ penalty). Substituting into Eq. (14-25):

    $$\begin{aligned}
    \mathbf R_{nn}^{-1}\vec c
    &=\begin{bmatrix}1/0.05 & 0.1/0.04\end{bmatrix}^\top
    =\begin{bmatrix}20 & 2.5\end{bmatrix}^\top,\\
    \vec c^H\mathbf R_{nn}^{-1}\vec c
    &=20+0.25=\frac{81}{4},\\
    \vec g_{\mathrm{MVDR}}(4000\ \mathrm{Hz})
    &=\frac{4}{81}\begin{bmatrix}20\\2.5\end{bmatrix}
    =\begin{bmatrix}80/81\\10/81\end{bmatrix}.
    \end{aligned}$$

    Distortionless check: $(80 + 1)/81 = 1$. The outer air mic supplies $80/81 \approx 98.8\%$ of high-frequency speech, reaching $\mathrm{SINR}_{\mathrm{out}} = 20.25$ (**$+13.06\ \mathrm{dB}$**) with no high-frequency noise blow-up.

#### Reading Figure 78: Why Naive Inverse Equalization Amplifies High-Frequency Noise by 20 dB

![Figure 78: Wearable wind-noise physics and air/in-ear cross-modal MVDR own-voice fusion](../figures_en/fig78_own_voice_fusion.png)

Figure 78 aligns theoretical wind coherence, wideband fusion SINR, dual-tone target gain, and decomposed PCM MSEs:

- **Panel (a) Acoustic diffuse vs. turbulent wind coherence at $1.5\ \mathrm{cm}$ spacing**: Solid blue diffuse sound stays $> 0.95$ up to $2\ \mathrm{kHz}$, whereas dashed red Corcos wind ($U_c = 3\ \mathrm{m/s}, \alpha_{\mathrm{long}} = 0.14$) plunges toward zero within a few hundred Hz.
- **Panel (b) Cross-modal fused output SINR across $100$–$6000\ \mathrm{Hz}$**: Even under monotone log-frequency interpolation of $H_{\mathrm{occ}}(f)$ and $\sigma_{\mathrm{air}}^2(f)$, solid green fused SINR traces a crossover valley—starting at $+20.01\ \mathrm{dB}$ ($250\ \mathrm{Hz}$), dipping to $+6.34\ \mathrm{dB}$ near $2.37\ \mathrm{kHz}$, and rising to $+13.06\ \mathrm{dB}$ ($4000\ \mathrm{Hz}$)—strictly enveloping both single-modality curves everywhere.
- **Panel (c) Dual-frequency target amplitude gain ($250\ \mathrm{Hz}$ / $4\ \mathrm{kHz}$)**: Grouped bars compare $250\ \mathrm{Hz}$ (blue) and $4000\ \mathrm{Hz}$ (hatched orange) target amplitude ratios against the dashed distortionless baseline `1.0`. Outer wind (`1.00 / 1.00`), naive inverse EQ (`1.00 / 1.00`), and MVDR fusion (`1.00 / 1.00`) keep both tones flat, whereas raw occluded in-ear distorts them to `2.00 / 0.10`.
- **Panel (d) Steady-window reference MSE breakdown ($\mathrm{MSE} \times 10^{-3}$)**: Stacked bars split total PCM MSE (black dots, in units of $10^{-3}$) into target distortion (hatched purple) and residual noise (hatched red). Outer wind (`20.3`) is pure wind noise; raw occluded in-ear (`9.45`) is dominated by timbre distortion; naive inverse EQ eliminates distortion yet inflates high-frequency noise $100\times$ back to `20.0`; cross-modal MVDR fusion collapses both terms to `0.30` (**`−18.3 dB`** noise reduction relative to outer wind).

**Real-Voice Wind & Air–Bone Fusion Clinic (G11 Part 2)**: Compare these three $16\ \mathrm{kHz}$, $3.6\ \mathrm{s}$, common-gain clips built from real speech and real low-frequency wind noise:

| Real-Voice Clip | Sensor Path & Processing | Measured Output SNR | What to Listen For |
|---|---|---|---|
| 1. [Outer Air Mic in Strong Wind](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) | Exposed outer air-conduction mic | **$-4.00\ \mathrm{dB}$** | Heavy sub-$400\ \mathrm{Hz}$ wind rumble masks vocal pitch |
| 2. [In-Ear / Bone Sensor](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) | Sealed ear-canal / bone pickup | **$+26.97\ \mathrm{dB}$** | Wind vanishes, yet tissue roll-off above $1\ \mathrm{kHz}$ muffles consonants |
| 3. [Cross-Modal Air–Bone Fusion](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav) | Cross-modal MVDR + MMSE fusion | **$+24.59\ \mathrm{dB}$** | Draws clean lows from bone and crisp highs from air simultaneously |

<a name="sec-14-10"></a>

### 14.10 TWS Hear-Through (Transparency Mode) and Processing-Delay Comb Filtering

#### Coherent Superposition of Passive Ear-Canal Leakage and Active Electro-Acoustic Playback

Beyond transmitting own voice cleanly, in-ear devices must also let users hear the outside world naturally via **Hear-Through (Transparency Mode)**: outer microphones capture ambient sound, digital filters compensate passive eartip attenuation, and the miniature speaker (receiver) plays it back into the ear canal.

Physically, external sound reaches the eardrum through **two parallel paths**, not one. Low- and mid-frequency waves leak directly around the silicone eartip seal (**passive acoustic leakage**), while the **active electro-acoustic path** arrives delayed by ADC anti-aliasing, DSP buffering/filtering, DAC reconstruction, and transducer propagation.

![Figure 114: Physical dual-path model of Hear-Through mode and the origin of comb filtering](../figures_en/fig114_hear_through_leakage_path.png)

Figure 114 connects the physical ear-canal paths directly to the resulting comb-filter spectrum:

- **Panel (a) Ear-canal dual-path acoustic model**: Shows the eardrum sum $Y(f) = \bigl(g_{\mathrm{leak}} + g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}}\bigr)S(f)$, where $g_{\mathrm{leak}} \in \mathbb{R}$ is near-zero-delay passive leakage gain, $g_{\mathrm{ht}} \in \mathbb{R}$ is active DSP Hear-Through gain, and $\tau_{\mathrm{proc}} \ge 0$ is net arrival delay relative to passive leakage.
- **Panel (b) Comb-filter notches ($g_{\mathrm{leak}} = 0.45, g_{\mathrm{ht}} = 0.55$)**: Constructive peaks reach $0.45 + 0.55 = 1.0$ ($0\ \mathrm{dB}$) while destructive notches drop to $|0.45 - 0.55| = 0.10$ ($-20\ \mathrm{dB}$). Solid red ($\tau_{\mathrm{proc}} = 0.5\ \mathrm{ms}$) carves deep $-20\ \mathrm{dB}$ notches at $1, 3, 5\ \mathrm{kHz}$; dashed green ($\tau_{\mathrm{proc}} = 0.1\ \mathrm{ms}$) pushes the **1st notch to $5\ \mathrm{kHz}$** (avoiding deep dips below $4\ \mathrm{kHz}$), though it is not flat across voice frequencies—rolling gently to $-1.8\ \mathrm{dB}$ at $2\ \mathrm{kHz}$, $-4.5\ \mathrm{dB}$ at $3\ \mathrm{kHz}$, and $-9.8\ \mathrm{dB}$ at $4\ \mathrm{kHz}$.

The combined eardrum transfer function $H_{\mathrm{total}}(f)$ and power gain $|H_{\mathrm{total}}(f)|^2$ follow directly:

$$\begin{aligned}
H_{\mathrm{total}}(f)
&=g_{\mathrm{leak}}
+g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}},\\
|H_{\mathrm{total}}(f)|^2
&=g_{\mathrm{leak}}^2+g_{\mathrm{ht}}^2\\
&\quad+2g_{\mathrm{leak}}g_{\mathrm{ht}}
\cos(2\pi f\tau_{\mathrm{proc}}).
\end{aligned}\tag{14-26}$$

For same-polarity paths ($g_{\mathrm{leak}} g_{\mathrm{ht}} > 0$) of comparable gain, delays of an odd number of half-periods $2\pi f_m \tau_{\mathrm{proc}} = (2m + 1)\pi$ ($\cos = -1$) carve periodic **destructive comb notches**:

$$f_m
=\frac{2m+1}{2\tau_{\mathrm{proc}}},\qquad
m=0,1,2,\ldots
\tag{14-27}$$

Equation (14-27) yields the decisive latency scale: when passive and active gains are comparable, pushing the first notch $f_0 = 1/(2\tau_{\mathrm{proc}})$ to at least $5\ \mathrm{kHz}$ requires **$\tau_{\mathrm{proc}} \le 100\ \mu\mathrm{s}$** (a path- and band-specific design condition rather than a universal perceptual limit). By contrast, a typical $16\ \mathrm{ms}$-frame, $8\ \mathrm{ms}$-hop STFT voice pipeline (arrival delay $\tau_{\mathrm{proc}} = 8\ \mathrm{ms}$) puts the first notch at $62.5\ \mathrm{Hz}$ with notches every $125\ \mathrm{Hz}$ alternating with constructive $+6\ \mathrm{dB}$ peaks at $f_m^{\mathrm{peak}} = m/\tau_{\mathrm{proc}}$, creating harsh metallic coloration.

Two hardware realities refine Eq. (14-26): first, passive eartip leakage $g_{\mathrm{leak}}(f)$ is low-pass, giving peak-to-notch depth $20\log_{10}\frac{\bigl||g_{\mathrm{leak}}(f)| - |g_{\mathrm{ht}}(f)|\bigr|}{|g_{\mathrm{leak}}(f)| + |g_{\mathrm{ht}}(f)|}$ that becomes deepest where $|g_{\mathrm{leak}}(f)| = |g_{\mathrm{ht}}(f)|$; second, reversed receiver leads or inverted DSP sign ($g_{\mathrm{leak}} g_{\mathrm{ht}} < 0$) flip the cosine sign, turning $f = 0\ \mathrm{Hz}$ and the low bass into a broadband cancellation hole.

Inside a complete hearable control loop, feedforward Hear-Through interacts with three coupled constraints:

- **Acoustic feedback howling**: Sound from the receiver leaks back to the outer mic along $H_{\mathrm{fb}}(f)$. Write positive-feedback loop gain $L(z) = G_{\mathrm{ht}}(z)H_{\mathrm{fb}}(z)$ and assess stability via closed-loop poles or the full Nyquist criterion (a single frequency with $|L|>1$ is not a general sufficient condition for instability), reserving stability margin for high-frequency equalization and acoustic feedback cancellation (AFC).
- **Hybrid ANC / Hear-Through cross-fading**: Modern earbuds morph smoothly between noise cancellation and transparency by cross-fading coefficients on the same ultra-low-latency feedforward/feedback biquad filters.
- **Active Occlusion Effect Cancellation (OEC)**: Outer Hear-Through alone may not eliminate sealed-canal low-frequency own-voice boom; closed-loop OEC via the inward feedback mic and receiver attenuates occlusion directly (Liebich & Vary, 2022; their 2018 dedicated DSP prototype achieved $\approx 40\ \mu\mathrm{s}$ analog-to-analog latency, though full devices must still verify net path delay and OEC bandwidth).

#### Worked Calculation 14-5: 250 Hz Comb Notch at 2 ms Latency and Reading Figure 79

Even at $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$ ($D = 32$ samples at $f_s = 16\ \mathrm{kHz}$), speech still sounds like **talking inside a tin bucket**. Setting $g_{\mathrm{leak}} = g_{\mathrm{ht}} = 1.0$ in Eqs. (14-26)–(14-27) exposes the exact comb spectrum in three quick checks (`hear_through_response`; full design budget in [E14-11](#e14-11)):

1. **First notch and notch grid**: $f_0 = \frac{1}{2\tau_{\mathrm{proc}}} = \frac{1}{2 \times 0.002} = 250\ \mathrm{Hz}$ ($32$ samples equals half a cycle, so $e^{-\mathrm{j}\pi} = -1$ cancels $H_{\mathrm{total}}$ to $0$), carving $9$ notches spaced every $500\ \mathrm{Hz}$ across $[0, 4500]\ \mathrm{Hz}$ ($250, 750, \ldots, 4250\ \mathrm{Hz}$).
2. **Constructive peaks**: Even multiples ($500, 1000, \ldots, 4000\ \mathrm{Hz}$) align in phase ($8$ full cycles at $4000\ \mathrm{Hz}$), doubling amplitude to $2.0$ ($+6.02\ \mathrm{dB}$) and reinforcing the metallic coloration.
3. **Microsecond transparency ceiling**: Pushing $f_0 \ge 5\ \mathrm{kHz}$ demands $\tau_{\mathrm{proc}} \le 100\ \mu\mathrm{s}$; limiting phase lag below $30^\circ$ ($\pi/6$) up to $2\ \mathrm{kHz}$ tightens the bound further to $\tau_{\max} = 1/(12 \times 2000)\ \mathrm{s} \approx 41.67\ \mu\mathrm{s}$.

**Real-Voice Hear-Through Clinic (G11 Part 3)**: Auditioning $2.0\ \mathrm{ms}$ versus $0.1\ \mathrm{ms}$ path latency on real speech makes the tin-bucket comb coloration unmistakable (you can also sweep delay live in the [Pipeline, Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en)):

| Real-Voice Clip | Path Latency | Comb-Notch Spacing | What to Listen For |
|---|---|---|---|
| 1. [Hear-Through 2.0 ms Comb](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) | $2.0\ \mathrm{ms}$ | First notch $250\ \mathrm{Hz}$; every $500\ \mathrm{Hz}$ | Distinct hollow metallic bucket coloration across voice |
| 2. [Hear-Through 0.1 ms Transparent](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) | $0.1\ \mathrm{ms}$ | First notch pushed to $5000\ \mathrm{Hz}$ | Natural transparent timbre with no metallic ringing |

![Figure 79: TWS Hear-Through processing delay and passive-leakage comb-filtering artifacts](../figures_en/fig79_hear_through_comb.png)

Figure 79 verifies Hear-Through comb filtering across three panels:

- **Panel (a) Equal-gain leakage-plus-playback power response**: Solid red ($\tau = 2.0\ \mathrm{ms}$, display floor $-30\ \mathrm{dB}$) carves deep notches at $250\ \mathrm{Hz}$ and odd multiples while peaking at $+6.0\ \mathrm{dB}$ at even multiples; dashed blue ($\tau = 0.1\ \mathrm{ms}$) has no exact null in the plotted band. Its first null is at $5000\ \mathrm{Hz}$, and the gain falls as the frequency approaches it.
- **Panel (b) First notch frequency $f_0 = 1/(2\tau)$ vs. delay $\tau$**. The log-log line has slope $-1$ and marks $(0.1\ \mathrm{ms}, 5\ \mathrm{kHz})$ and $(2.0\ \mathrm{ms}, 250\ \mathrm{Hz})$. At the green threshold $\tau = 0.125\ \mathrm{ms}$, the first notch lies at exactly $4\ \mathrm{kHz}$. A shorter delay places the notch above $4\ \mathrm{kHz}$.
- **Panel (c) Dual-frequency PCM check ($\tau = 2.0\ \mathrm{ms}$)**: Compares steady-window peak amplitudes of clean reference (`0.10` at both tones) against the $2\ \mathrm{ms}$ comb output: $250\ \mathrm{Hz}$ ($\tau = 0.5$ cycle) cancels to `0.00` (`0×` notch), while $4000\ \mathrm{Hz}$ ($\tau = 8$ cycles) doubles in phase to `0.20` (`2.0×`, `+6.0 dB`).

#### Microsecond Time-Domain Hardware Pipelines and Milliwatt Compute Budgets

This microsecond-vs.-millisecond latency split (see [Chapter 10, §10.1](10_engineering-practice.md#sec-10-1) for end-to-end latency budgets and [Chapter 11, §11.3](11_selection-guide.md#sec-11-3)–[§11.4](11_selection-guide.md#sec-11-4) for compact micro-array and power selection) dictates **heterogeneous dual-path audio SoC architectures**:

1. **Ultra-low-latency sample-by-sample coprocessor (ANC & Hear-Through)**: Sample-by-sample IIR biquads or short FIRs avoid framing delay. For example, a $32$-tap linear-phase FIR at $96\ \mathrm{kHz}$ has group delay $(32-1)/(2\times96000)\ \mathrm{s}\approx161.46\ \mu\mathrm{s}$; full budgets also include ADC/DAC, transducer, and acoustic propagation delays, using the net arrival delay relative to passive leakage in Eq. (14-26).
2. **Block-based WOLA DSP / NPU pipeline (uplink denoising, cross-modal fusion & spatial rendering)**: Taking $16\ \mathrm{kHz}$ WOLA ($N = 256 \leftrightarrow 16\ \mathrm{ms}$, hop $H = 128 \leftrightarrow 8\ \mathrm{ms}$ cadence), executing Eq. (14-25) across $129$ bins for $M = 3$ channels (dual outer + in-ear) stores `complex64` ($8$-byte) covariances in just $129 \times 9 \times 8 = 9288$ bytes of on-chip SRAM ([E14-12](#e14-12)).

**Wearable ANC and voice-uplink coexistence**: Matching [Chapter 6, §6.1](06_aec.md#sec-6-1)'s physical divide between digital waveform subtraction (AEC) and in-air acoustic superposition (ANC / Hear-Through), hybrid-ANC earbuds share outer feedforward (FF) and ear-canal feedback (FB) microphones across ANC and uplink calls, creating two coupled loops:

- **Ear-canal secondary-path $S(z)$ echo cancellation**: During calls, far-end speech plus ANC anti-noise from the receiver couples through the **secondary path $S(z)$** (the acoustic path from earbud speaker through the sealed canal to the FB mic) into the FB mic, often $+10$ to $+25\ \mathrm{dB}$ louder than bone-conducted own voice. Linear in-ear echo cancellation using the known drive signal and online $\hat S(z)$ must subtract playback *before* §14.9 cross-modal fusion to protect uplink quality and $H_{\mathrm{occ}}(f)$ tracking.
- **`FxLMS` gating during own-voice speech**: Adaptive feedback/hybrid ANC relies on **Filtered-x LMS (`FxLMS`)**—an adaptive update that pre-filters reference noise by $\hat S(z)$ to compensate the ear-canal path—to minimize FB error; unchecked own-voice energy entering FB can drive `FxLMS` to diverge or cancel the wearer's voice. Production hearables use an own-voice activity detector (OVAD, combining FF/FB energy ratios and coherence) to freeze or throttle `FxLMS` and transition to OEC.

**Bluetooth Classic Hands-Free Profile (HFP) vs. BLE LE Audio uplink trade-offs**: Wireless transport profiles directly bound whether spatial multi-channel audio can leave the earbuds. Bluetooth Classic **HFP (Hands-Free Profile)** runs over synchronous connection-oriented links (`SCO` / `eSCO`), whereas **BLE LE Audio** introduces **Connected Isochronous Streams (CIS)** and **Broadcast Isochronous Streams (BIS)**:

| Wireless Profile | Codecs & Bandwidth | Uplink Topology | Spatial Front-End Implication |
|---|---|---|---|
| **Bluetooth Classic HFP** (`SCO` / `eSCO`) | $8\ \mathrm{kHz}$ `CVSD`, $16\ \mathrm{kHz}$ `mSBC`, HFP 1.9 $32\ \mathrm{kHz}$ `LC3-SWB` | **Mono uplink only**; active mic usually drops downlink to voice mode | Earbud SoC must collapse beamforming and §14.9 fusion into a single mono stream on device |
| **LE Audio** (`CIS` / `BIS`) | Example LC3 setting: $48\ \mathrm{kHz}$, $10\ \mathrm{ms}$, $100$ octets per frame, or $80\ \mathrm{kbit/s}$ per channel | A `CIS` carries negotiated one-way or bidirectional unicast audio streams; a `BIS` carries broadcast audio | Concurrent uplinks from both earbuds and a downlink require the earbuds and host to support and configure the corresponding source and sink streams |

The LC3 example uses BAP configuration `48_2_1`. Its per-channel payload rate is $100\times8/0.010=80000\ \mathrm{bit/s}$. BAP defines maximum transport latency and presentation delay separately. Reporting end-to-end latency also requires measurements from capture input to application output on the device. Binaural fusion depends on the time and rate offsets between the two sampled channels, as discussed in [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2) and [Chapter 13](13_distributed-enhancement.md). [Bluetooth SIG, BAP §4.4, Tables 4.1 and 5.2](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/BAP_v1.0/out/en/index-en.html).

<a name="sec-14-11"></a>

### 14.11 Reproducible Code Entry Points, Synthetic Audio Comparisons, and Exercises (E14-01–E14-16)

> **Companion Code, Synthetic Listening Audio, and Reproducibility**: Pure-NumPy kernels and all 16 exercise runners reside under `codes/chapters/ch14/` (covering tetrahedral FOA, BSM-MagLS, cross-modal fusion, and $\max\text{-}r_E$/SOFA verification). Run `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` and `generate_wearable_audio --check` to reproduce exercises and audit $6$ deterministic $16\,\mathrm{kHz}$ dual-tone WAVs read-only (teaching mechanism benchmarks rather than real ear-canal or wind-tunnel recordings; lower headphone volume before listening because of $4$–$5\,\mathrm{kHz}$ pure tones).
>
> Synthetic listening clips & verification ledger: [Clean Dual-Tone Ref](../codes/chapters/ch14/wearable_audio/wearable_clean_ref.wav) | [Outer 2-Mic Wind](../codes/chapters/ch14/wearable_audio/wearable_air_wind_2ch.wav) | [Raw Occluded In-Ear](../codes/chapters/ch14/wearable_audio/wearable_inear_occluded.wav) | [Naive Equalized In-Ear](../codes/chapters/ch14/wearable_audio/wearable_inear_equalized.wav) | [Cross-Modal MVDR Fused](../codes/chapters/ch14/wearable_audio/wearable_fused_output.wav) | [Hear-Through 2 ms Comb](../codes/chapters/ch14/wearable_audio/wearable_hearthrough_comb.wav) | [Three-tier audio manifest](../codes/chapters/ch14/wearable_audio/MANIFEST.json).
>
> Complete module lists, synthesis parameters, plotting commands, and external library interface audits live in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and the [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

Three-tier verification logs analytical expectations, pre-export `float64` components, and decoded 16-bit integer WAV steady-window ratios (scaled by $32768$) separately (audited in [E14-13](#e14-13)):

$$\mathrm{NMSE}_{\mathrm{PCM}}
=\frac{\sum_{n=1600}^{30399}\bigl(Y_{\mathrm{int}}[n]
-D_{\mathrm{int}}[n]\bigr)^2}
{\sum_{n=1600}^{30399}D_{\mathrm{int}}[n]^2}.
\tag{14-28}$$

The $16$ exercises below preserve their canonical IDs `E14-01`–`E14-16` and are grouped into two study tiers:

| Study Tier | Exercise IDs | Core Skills | Text & Cross-Chapter Links |
|---|---|---|---|
| **Core Foundations & Derivations** | [E14-01](#e14-01)–[E14-05](#e14-05) | FOA tetrahedral encoding, open-sphere null, 3D rotation, DirAC diffuseness | §§14.2–14.4 |
| **Core Foundations & Derivations** | [E14-06](#e14-06)–[E14-11](#e14-11) | BSM-MagLS, reference-mixed IC, Corcos wind, cross-modal fusion, Hear-Through comb | §§14.5–14.10 |
| **★ Advanced & Cross-Chapter Extensions** | [E14-12](#e14-12)–[E14-16](#e14-16) | SoC compute/SRAM, 3-tier WAV check, `max-rE` decoding, `SOFA` lag, rigid-sphere $N=2$ HOA | §§14.2/14.4/14.10 & Chs. 5, 10, 11 |

<a id="e14-01"></a>

#### E14-01: Tetrahedral A-Format to SN3D B-Format Encoding and Channel Ordering

**Problem.** Verify $\vec 1_4^\top\mathbf U = \vec 0^\top$ and $\mathbf U^\top\mathbf U = \frac{4}{3}\mathbf I_3$ in Eq. (14-3). At $\alpha = 0.5$, hand-calculate A-format responses to a unit wave at $\theta = 45^\circ, \phi = 0^\circ$ and encode into `WXYZ` and `ACN` SN3D B-format via Eq. (14-5).

**Solution.** Each column of $\mathbf U$ has two $+1/\sqrt{3}$ and two $-1/\sqrt{3}$ entries (sum $0$, squared norm $4/3$, cross-column inner product $(1 - 1 - 1 + 1)/3 = 0$). At $\theta = 45^\circ, \phi = 0^\circ$, $\vec n_{\mathrm{src}} = [1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$ gives via Eq. (14-4) ($\alpha = 0.5$):

- Capsules 1 (FLU) & 4 (BRU) ($u_{q,x} + u_{q,y} = \pm 2/\sqrt{3}$): $a_1 = \frac{1}{2} + \frac{1}{\sqrt{6}} \approx 0.908248$, $a_4 = \frac{1}{2} - \frac{1}{\sqrt{6}} \approx 0.091752$;
- Capsules 2 (FRD) & 3 (BLD): $+1/\sqrt{3} - 1/\sqrt{3} = 0 \implies a_2 = a_3 = 0.5$.

Left-multiplying Eq. (14-5) ($g_W = 1/2, g_1 = \sqrt{3}/2$) yields $W = 1, X = 1/\sqrt{2}, Y = 1/\sqrt{2}, Z = 0$, i.e., `WXYZ` $= [1, 1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$ and `ACN` ($[W, Y, Z, X]^\top$) $= [1, 1/\sqrt{2}, 0, 1/\sqrt{2}]^\top$.

<a id="e14-02"></a>

#### E14-02: Open-Sphere Modal Null $\kappa R = \pi$ and Spatial Aliasing Ceiling

**Problem.** For open-sphere tetrahedral radius $R = 1.5\ \mathrm{cm}$ at $c = 343\ \mathrm{m/s}$, find: (1) first $b_0(\kappa R) = 0$ null $f_{\mathrm{null}}$; (2) $\kappa R = 1$ estimated aliasing scale $f_{\mathrm{alias}}$; (3) $|b_1(\kappa R)|$ and inverse-EQ dB boost at $f = 100\ \mathrm{Hz}$, plus the spherical 2-design discrete leakage boundary below $\kappa R = 1$.

**Solution.** Evaluating each part in turn:

- **(1) First omnidirectional null**: $\kappa R = \pi \implies f_{\mathrm{null}} = c / (2R) = 343 / 0.03 \approx 11433.33\ \mathrm{Hz}$, where $b_0(\pi) = 0$ and the omnidirectional sum loses zeroth-order pressure completely.
- **(2) Estimated first-order aliasing scale**: $\kappa R = 1 \implies f_{\mathrm{alias}} = c / (2\pi R) \approx 3639.34\ \mathrm{Hz}$, a design scale for significant contamination. The four-capsule geometry can already leak higher orders below it.
- **(3) Low-frequency EQ & 2-design leakage**: At $100\ \mathrm{Hz}$, $\kappa R = 3\pi / 343 \approx 0.0274775$ gives $|b_1| \approx 0.0091585$ via Eq. (14-6), needing $-20\log_{10}(0.0091585) \approx +40.76\ \mathrm{dB}$ boost—mandating WNG gain limiting. From §14.2's spherical 2-design ratio $|Z|/|X| = \left|\tan(\kappa R/\sqrt{6})\right|$, a horizontal $\theta = 45^\circ$ wave leaks $20.70\%$ at $\kappa R = 0.5$ and $43.26\%$ at $\kappa R = 1.0$.

<a id="e14-03"></a>

#### E14-03: Active 3D Scene Rotation Versus Head-Tracked Counter-Rotation

**Problem.** Given world Source A at $+x$ ($\vec b_A = [1, 1, 0, 0]^\top$) and Source B at $+y$ ($\vec b_B = [1, 0, 1, 0]^\top$): (1) rotate the scene actively by yaw $\phi_z = +90^\circ$; (2) hold the scene fixed while the wearer yaws left $\phi_z = +90^\circ$; (3) verify non-commutativity of $+90^\circ$ yaw and $+90^\circ$ pitch.

**Solution.** $\mathbf R_z(\pi/2)$ maps $+x \to +y$ and $+y \to -x$:

- **(1) Active scene rotation**: Left-multiplying by $\mathbf R_z(\pi/2)$ maps Source A to $[1, 0, 1, 0]^\top$ ($+y$).
- **(2) Wearer head yaw $+90^\circ$**: Applying $\mathbf R_z^\top(\pi/2)$ via Eq. (14-9) maps world-$+x$ Source A to $[1, 0, -1, 0]^\top$ (due right $-y_{\mathrm{head}}$) and world-$+y$ Source B to $[1, 1, 0, 0]^\top$ (straight ahead $+x_{\mathrm{head}}$).
- **(3) Non-commutativity**: $\mathbf R_z(\pi/2)\mathbf R_y(\pi/2) - \mathbf R_y(\pi/2)\mathbf R_z(\pi/2)$ has $6$ entries of $\pm 1$ with Frobenius norm $\sqrt{6} \approx 2.4495 > 0$.

<a id="e14-04"></a>

#### E14-04: Endpoint Verification of Active Intensity, Reactive Intensity, and Diffuseness $\psi \in [0, 1]$

**Problem.** At $\rho_0 = c = 1$, compute $\vec I_a, \vec I_r, E, \psi$ for: (1) traveling wave $p = 1, \vec u = [1, 0, 0]^\top$; (2) standing-wave pressure antinode $p = 2, \vec u = \vec 0$; (3) pure quadrature reactive field $p = 1, \vec u = [\mathrm{j}, 0, 0]^\top$.

**Solution.** Substituting into Eqs. (14-11)–(14-12):

- **(1) Traveling wave**: $\vec I_a = [0.5, 0, 0]^\top, \vec I_r = \vec 0, E = 0.5, \psi = 0$.
- **(2) Standing-wave pressure antinode**: $\vec I_a = \vec 0, \vec I_r = \vec 0, E = 1.0, \psi = 1.0$; because net active flux vanishes, dominant DOA is undefined and code should flag an invalid direction and skip normalization.
- **(3) Pure quadrature reactive field**: $p^*\vec u = [\mathrm{j}, 0, 0]^\top \implies \vec I_a = \vec 0, \vec I_r = [0.5, 0, 0]^\top, E = 0.5, \psi = 1.0$.

<a id="e14-05"></a>

#### E14-05: DirAC Direct/Diffuse Energy Split and Opposing-Talker Failure Mode

**Problem.** (1) Split $E = 1.0, \psi = 1 - 1/\sqrt{2}$ ($\Delta\phi = 90^\circ$) into $(1 - \psi)E$ and $\psi E$; (2) average two equal-power four-phase-orthogonal opposing sources along $+x$ and $-x$ ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) to expose DirAC's multi-source boundary.

**Solution.**

- (1) Direct $(1 - \psi)E = \frac{1}{\sqrt{2}} \approx 0.707107$, diffuse $\psi E = 1 - \frac{1}{\sqrt{2}} \approx 0.292893$ (sum $= 1.0$).
- (2) Snapshot $k$ has $p_k = 1 + e^{\mathrm{j}\phi_k}, u_{x,k} = 1 - e^{\mathrm{j}\phi_k}$: four-snapshot averages give $\mathbb{E}[|p|^2] = \mathbb{E}[|u_x|^2] = 2 \implies \mathbb{E}[E] = 1.0$, whereas $p_k^* u_{x,k} = -2\mathrm{j}\sin\phi_k$ is purely imaginary so $\mathbb{E}[\vec I_a] = \vec 0$ and $\psi = 1.0$—routing $100\%$ of two opposing talkers into diffuse decorrelators. Co-channel multi-source scenes require HOA or subspace parametric methods (spatial reassignment or COMEDIE covariance-eigenvalue diffuseness estimation, Epain & Jin, 2016).

<a id="e14-06"></a>

#### E14-06: One-Step BSM-MagLS Exact Recovery and Monotonicity Verification

**Problem.** (1) On the two-mic three-direction array of Eq. (14-19) (Worked Calculation 14-2), run $1$ step of BSM-MagLS from zero initial phase and verify exact match to target magnitudes; (2) as a coarse-grid check alongside Figure 77(b)'s $Q = 72$ grid, run $25$ iterations of BSM-MagLS on a $2.5\ \mathrm{cm}$ 4-mic ring at $4\ \mathrm{kHz}$ across $Q = 12$ azimuths (target $1 + 0.60\sin\varphi$, $\varepsilon = 0.05$), checking monotonic objective descent and lower magnitude MSE than BSM-LS.

**Solution.**

- **(1) Exact one-step recovery**: Matching Worked Calculation 14-2, zero-phase initialization gives $\vec w^{(1)} = [1, 0]^\top$ and $|\hat{\vec p}| = [1, 1, 1]^\top$, driving magnitude MSE to $0.0$ in one step (eliminating BSM-LS's broadside null and $(4 - 2\sqrt{2})/3 \approx 0.390524$ error).
- **(2) Coarse $Q = 12$ monotonicity check**: Running `E14-06` in `chapter14_exercises` yields BSM-LS magnitude MSE $\approx 0.2441$, whereas $25$ BSM-MagLS iterations cut it to $\approx 0.00049$ (exact $0.000485$, $\le 0.34\ \mathrm{dB}$ peak deviation) while strictly satisfying $J^{(t+1)} - J^{(t)} \le 0$ at every step.

<a id="e14-07"></a>

#### E14-07: Directional Quadrature Weighting vs. Tikhonov Regularization in BSM

**Problem.** On Eq. (14-19) with frontal priority $\mathbf W_\Omega = \operatorname{diag}(1, 4, 1)$, compare $\vec w$, $\|\vec w\|_2^2$, and frontal $|\hat p_2|$ at $\varepsilon = 0$ vs. $\varepsilon = 2.0$.

**Solution.**

$$\begin{aligned}
\mathbf H\mathbf W_\Omega\mathbf H^H
&=\begin{bmatrix}6 & 4\\4 & 6\end{bmatrix},\\
\mathbf H\mathbf W_\Omega\vec p_e^*
&=\begin{bmatrix}-2 & -4\end{bmatrix}^\top.
\end{aligned}$$

(1) $\varepsilon = 0$ ($\det = 20$): $\vec w = [0.2, -0.8]^\top$, $\hat p_2 = -0.6$ ($|\hat p_2| = 0.6$, eliminating the null), $\|\vec w\|_2^2 = 0.68$. (2) $\varepsilon = 2.0$ (diagonals $8, \det = 48$): $\vec w = [0, -0.5]^\top$, cutting $\|\vec w\|_2^2$ to $0.25$ ($4.35\ \mathrm{dB}$ less WNG amplification) with $|\hat p_2| = 0.5$.

<a id="e14-08"></a>

#### E14-08: Fine Trade-Off Between Interaural Coherence and Noise Reduction via Reference Mixing $\beta$

**Problem.** In Worked Calculation 14-3's symmetric binaural model ($\gamma_{\mathrm{in}} = 0.2$), verify pure BMVDR ($\beta = 0$) coherence and gain, then solve for the minimum mixing ratio $\beta_{\min}$ enforcing $\mathrm{IC}_{\mathrm{out}} \le \mathrm{IC}_{\max} = 0.5$ along with retained monaural SNR gain.

**Solution.** From Worked Calculation 14-3, pure BMVDR ($\beta = 0$) achieves $\sigma_{\mathrm{out}}^2 = 0.6$ ($+2.22\ \mathrm{dB}$ SNR gain) while collapsing background coherence to $\mathrm{IC}_{\mathrm{out}}(0) = 1.00000$.

Imposing $(3 - 2\beta^2)/(3 + 2\beta^2) \le 1/2$ gives $6 - 4\beta^2 \le 3 + 2\beta^2$, i.e., $6\beta^2 \ge 3$ and $\beta \ge 1/\sqrt{2} \approx 0.707107$. At $\beta_{\min} = 1/\sqrt{2}$, $\sigma_{\mathrm{out}}^2 = 0.6 + 0.4(0.5) = 0.8$, holding $\mathrm{IC}_{\mathrm{out}} = 0.50000$ with distortionless target cues and $+0.9691\ \mathrm{dB}$ collaborative SNR gain.

<a id="e14-09"></a>

#### E14-09: Corcos Wind Coherence vs. Acoustic Diffuse Coherence Across Frequency

**Problem.** At $d = 1.5\ \mathrm{cm}, U_c = 3.0\ \mathrm{m/s}, \alpha_{\mathrm{long}} = 0.14, c = 343\ \mathrm{m/s}$, evaluate $\gamma_{\mathrm{wind}}(f)$ and $\gamma_{\mathrm{acoustic}}(f)$ across $f \in \{100, 250, 500, 1000, 2000\}\ \mathrm{Hz}$.

**Solution.** Substituting $\frac{2\pi d}{U_c} = 0.01\pi\ \mathrm{s}$ into Eq. (14-23):

- $100\ \mathrm{Hz}$: $\gamma_{\mathrm{wind}} = e^{-0.14\pi} \approx 0.64415$, $\gamma_{\mathrm{acoustic}} \approx 0.99987$;
- $250\ \mathrm{Hz}$: $\gamma_{\mathrm{wind}} = e^{-0.35\pi} \approx 0.33302$, $\gamma_{\mathrm{acoustic}} \approx 0.99921$;
- $500\ \mathrm{Hz}$: $\gamma_{\mathrm{wind}} = e^{-0.70\pi} \approx 0.11090$, $\gamma_{\mathrm{acoustic}} \approx 0.99686$;
- $1000\ \mathrm{Hz}$: $\gamma_{\mathrm{wind}} = e^{-1.40\pi} \approx 0.01230$, $\gamma_{\mathrm{acoustic}} \approx 0.98746$;
- $2000\ \mathrm{Hz}$: $\gamma_{\mathrm{wind}} = e^{-2.80\pi} \approx 0.00015$, $\gamma_{\mathrm{acoustic}} \approx 0.95042$.

Above $500\ \mathrm{Hz}$, wind degenerates nearly to spatially white diagonal noise while ambient sound stays above $0.95$ up to $2\ \mathrm{kHz}$, making the cross-mic coherence gap a reliable physical discriminator between wind buffeting and far-field sound.

<a id="e14-10"></a>

#### E14-10: Cross-Modal MVDR and Wiener Post-Filtered MMSE Weights

**Problem.** Using the two parameter sets from Worked Calculation 14-4 ($\phi_s = 1$)—low frequency $250\ \mathrm{Hz}$ ($H_{\mathrm{occ}} = 2.0$, $\mathbf R_{nn} = \operatorname{diag}(4.0, 0.04)$) and high frequency $4000\ \mathrm{Hz}$ ($H_{\mathrm{occ}} = 0.1$, $\mathbf R_{nn} = \operatorname{diag}(0.05, 0.04)$)—evaluate the Eq. (14-25) Wiener post-filter gains, $\vec g_{\mathrm{MMSE}}$, and minimum mean-square error $\mathrm{MSE}_{\mathrm{MMSE}}$, plus the naive single-in-ear noise inflation factor at $4000\ \mathrm{Hz}$.

**Solution.** Evaluating each frequency:

- **(1) $250\ \mathrm{Hz}$**: Given $\mathrm{SINR}_{\mathrm{out}} = 100.25 = 401/4$, the scalar Wiener gain is $401/405 \approx 0.990123$, $\vec g_{\mathrm{MMSE}} = [1/405, 200/405]^\top$, and $\mathrm{MSE}_{\mathrm{MMSE}} = 4/405 \approx 0.009877$.
- **(2) $4000\ \mathrm{Hz}$**: Given $\mathrm{SINR}_{\mathrm{out}} = 20.25 = 81/4$, the scalar Wiener gain is $81/85 \approx 0.952941$, $\vec g_{\mathrm{MMSE}} = [80/85, 10/85]^\top$, and $\mathrm{MSE}_{\mathrm{MMSE}} = 4/85 \approx 0.047059$.
- **(3) Naive inverse-EQ comparison**: Multiplying a single in-ear mic by $1/0.1 = 10$ at $4000\ \mathrm{Hz}$ inflates self-noise variance from $0.04$ to $10^2 \times 0.04 = 4.0$ ($+20.00\ \mathrm{dB}$), which is $81\times$ higher than fused cross-modal MVDR residual noise variance ($4/81 \approx 0.04938$).

<a id="e14-11"></a>

#### E14-11: Hear-Through Comb-Notch Enumeration and Phase-Lag Ceiling

**Problem.** At $g_{\mathrm{leak}} = g_{\mathrm{ht}} = 1.0$: (1) list all notches in $[0, 4500]\ \mathrm{Hz}$ at $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$; (2) find the maximum active-to-passive arrival delay $\tau_{\max}$ keeping their phase lag $\le 30^\circ$ ($\pi/6\ \mathrm{rad}$) across $f \le 2000\ \mathrm{Hz}$.

**Solution.**

- **(1) Notch enumeration**: From Eq. (14-27), $f_m = 250(2m + 1)\ \mathrm{Hz}$ for $m = 0..8$ gives $9$ notches: $250, 750, 1250, 1750, 2250, 2750, 3250, 3750, 4250\ \mathrm{Hz}$.
- **(2) Phase-lag limit**: Enforcing $2\pi(2000)\tau_{\max} \le \pi/6$ yields $\tau_{\max} = 1/24000\ \mathrm{s} \approx 41.67\ \mu\mathrm{s}$, where combined amplitude stays at $2\cos 15^\circ \approx 1.9319$ with no destructive dip.

<a id="e14-12"></a>

#### E14-12: Ultra-Low-Power Compute, SRAM, and Frame-Cadence Budgets

**Problem.** Compare two pipelines on the same wearable audio SoC: (1) a 3-channel (dual outer air mics + single in-ear mic) uplink WOLA cross-modal pipeline at $f_s = 16\ \mathrm{kHz}$, FFT length $N = 256$, and hop $H = 128$—compute window duration, frame hop cadence, non-negative FFT bin count, and SRAM bytes for `complex64` noise covariances; (2) a $16$-tap mono time-domain Hear-Through FIR at $96\ \mathrm{kHz}$—compute sample period and MAC/s.

**Solution.**

- (1) Uplink analysis window is $256 / 16000 = 16.0\ \mathrm{ms}$ and steady frame hop cadence is $H / f_s = 128 / 16000 = 8.0\ \mathrm{ms}$. Per [Chapter 10, §10.4.2 Eq. (10-20)](10_engineering-practice.md#sec-10-4-2), the RTF denominator uses the $8.0\ \mathrm{ms}$ new-audio hop rather than the $16.0\ \mathrm{ms}$ window. Non-negative bins equal $256/2 + 1 = 129$; storing one $3 \times 3$ `complex64` ($8$-byte) covariance per bin takes $129 \times 9 \times 8 = 9288$ bytes ($18576$ bytes in `complex128`).
- (2) Single-sample period at $96\ \mathrm{kHz}$ is $10^6 / 96000 \approx 10.417\ \mu\mathrm{s}$, requiring $96000 \times 16 = 1.536 \times 10^6\ \mathrm{MAC/s}$ ($\approx 1.54\ \mathrm{MMAC/s}$) per ear—easily sustained by a milliwatt-class hardware filter coprocessor.

<a id="e14-13"></a>

#### E14-13: Three-Tier Reconciliation Across All Six Wearable Synthetic WAVs

**Problem.** Run `E14-13` in `chapter14_exercises` to verify steady-window $[1600, 30400)$ analytical, `float64`, and 16-bit PCM MSEs across `wearable_air_wind_2ch` (Ch 0), `wearable_inear_equalized`, `wearable_fused_output`, and `wearable_hearthrough_comb` relative to `wearable_clean_ref`. Explain the $\approx 7.83 \times 10^{-9}$ causal boundary delta ($4000\ \mathrm{Hz}$ projection delta $\approx 3.64 \times 10^{-8}$) on `wearable_hearthrough_comb`.

**Solution.** Over the $28800$-sample integer-cycle steady window:

- Outer wind Ch 0: analytical & float $= 0.020 + 0.00025 = 0.020250$, 16-bit PCM $\approx 0.020250$ ($\mathrm{NMSE} \approx 2.025$);
- Naive inverse-EQ in-ear: zero target distortion, $100\times$ high-frequency noise boost gives analytical & float $= 0.00005 + 0.020 = 0.020050$, 16-bit PCM $\approx 0.020049$ ($\mathrm{NMSE} \approx 2.005$);
- Cross-modal MVDR fused: analytical & float $= 0.005/100.25 + 0.005/20.25 \approx 0.00029679$, 16-bit PCM $\approx 0.00029680$ ($\mathrm{NMSE} \approx 0.02968$, $> 67\times$ lower than single-modality);
- Hear-Through $2\ \mathrm{ms}$ comb: infinite steady-state analytical $= 0.005 + 0.005 = 0.010000$, causal finite-window `float64` sits $\approx 7.83 \times 10^{-9}$ lower, and 16-bit PCM reads $\approx 0.010001$ ($\mathrm{NMSE} \approx 1.00011$). That tiny delta arises because the causal delayed copy at $n \in [1600, 1632)$ reads $n - 32 \in [1568, 1600)$ at the top of the raised-cosine fade-in ramp ($0.999013 \to 1.0$), clearly separating infinite steady-state formulas from finite causal boundaries.

<a id="e14-14"></a>

#### E14-14: First-Order Ambisonic Energy-Vector ($\max\text{-}r_E$) Decoding and Sidelobe Suppression

**Problem.** Consider an $L$-loudspeaker centrally symmetric $D$-dimensional spherical 3-design isotropic layout whose first and third directional moments vanish ($\sum_\ell \vec u_\ell = \vec 0$, $\sum_\ell (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$) with second moment $\mathbf U^\top\mathbf U = \frac{L}{D}\mathbf P_D$. The unit source direction lies in the layout's span, so $\mathbf P_D\vec n_s=\vec n_s$. Here $D = 2$ uses a horizontal regular hexagon ($L = 6, \mathbf P_2 = \operatorname{diag}(1, 1, 0)$) and $D = 3$ uses a regular octahedron ($L = 6, \mathbf P_3 = \mathbf I_3$; §14.2's 4-point tetrahedron is only a 2-design).

A first-order decoder feeds loudspeaker $\ell$ with dipole weight $g_1 \ge 0$: (1) prove the sum of squared feed gains $\sum_\ell d_\ell^2$ is independent of $\vec n_s$, derive Gerzon's energy vector $\vec r_E$, and find optimal $g_1^{\star}$ maximizing $\|\vec r_E\|_2$ for $D = 2, 3$; (2) for $\vec n_s = [1, 0, 0]^\top$, evaluate $\|\vec r_E\|_2$, minimum gain, and rear feed power relative to Basic under Basic ($g_1 = 1$), $\max\text{-}r_E$, and in-phase ($g_1 = 1/D$) decoding. Use the same zero-order feed gain $1/L$ in each mode.

**Solution.** (1) On a $D \in \{2, 3\}$ spherical 3-design, $\vec n_s$ satisfies $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s) = 0$, $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s)^2 = L / D$, and $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$.

Squaring $d_\ell(\vec n_s) = \frac{1}{L}(1 + D g_1 \vec u_\ell^\top\vec n_s)$ and summing cancels the linear cross-term, leaving $\sum_\ell d_\ell^2 = (1 + D g_1^2)/L$ independent of $\vec n_s$. Likewise $\sum_\ell d_\ell^2\vec u_\ell$ cancels zeroth- and second-order odd terms to leave $\frac{2g_1}{L}\vec n_s$; dividing and canceling $1/L$ yields:

$$\begin{aligned}
d_\ell(\vec n_s)
&=\frac{1}{L}\bigl(1+D\,g_1\,\vec u_\ell^\top\vec n_s\bigr),\\
\vec r_E
&=\frac{\sum_{\ell=1}^L d_\ell^2\vec u_\ell}
{\sum_{\ell=1}^L d_\ell^2}
=\frac{2g_1}{1+D\,g_1^2}\,\vec n_s.
\end{aligned}\tag{14-29}$$

Differentiating $f(g_1) = 2g_1 / (1 + Dg_1^2)$ sets $2(1 - D g_1^2) = 0$, giving $g_1^{\star} = 1 / \sqrt{D}$. Thus 2D rings ($D = 2$) follow the positive root of Chebyshev polynomial $T_2(g_1) = 2g_1^2 - 1 = 0$ ($1/\sqrt{2} \approx 0.707107$), while 3D spheres ($D = 3$) follow the positive root of Legendre polynomial $P_2(g_1) = \frac{1}{2}(3g_1^2 - 1) = 0$ ($1/\sqrt{3} \approx 0.577350$); do not interchange the two.

(2) Evaluating at $\vec n_s = [1, 0, 0]^\top$ (matching the companion Ambisonic decoding kernel and `E14-14`):

- **2D Regular Hexagon ($D = 2, L = 6$)**: Basic ($g_1 = 1$) gives $\|\vec r_E\|_2 = 2/3 \approx 0.666667$ and rear gain $-1/6 \approx -0.166667$; $\max\text{-}r_E$ ($g_1 = 1/\sqrt{2}$) raises $\|\vec r_E\|_2$ to $1/\sqrt{2} \approx 0.707107$ (energy spread $2\arccos\|\vec r_E\|_2 = 90.00^\circ$), lowers rear gain to $(1 - \sqrt{2})/6 \approx -0.069036$, and yields rear feed power $7.66\ \mathrm{dB}$ below Basic; in-phase ($g_1 = 0.5$) zeroes rear gain while keeping $\|\vec r_E\|_2 = 2/3$.
- **3D Regular Octahedron ($D = 3, L = 6$)**: Basic ($g_1 = 1$) gives $[2/3, -1/3, 1/6, 1/6, 1/6, 1/6]$, $\|\vec r_E\|_2 = 0.500000$, and a $-1/3$ rear lobe; 3D $\max\text{-}r_E$ ($g_1 = 1/\sqrt{3}$) lifts $\|\vec r_E\|_2$ to $1/\sqrt{3} \approx 0.577350$, cuts rear gain to $(1 - \sqrt{3})/6 \approx -0.122008$, with rear feed power $8.73\ \mathrm{dB}$ below Basic; 3D in-phase ($g_1 = 1/3$) gives non-negative $[1/3, 0, 1/6, 1/6, 1/6, 1/6]$, with zero rear feed and $\|\vec r_E\|_2=0.5$.

<a id="e14-15"></a>

#### E14-15: SOFA Binaural Coordinate Conventions and Head-Tracking Latency Bounds

**Problem.** (1) Under AES69-2022 (`SOFA 2.1`) `SimpleFreeFieldHRIR`, `ReceiverPosition` uses listener-local coordinates ($+x$ front, $+y$ left, $+z$ up) while `ListenerView`/`ListenerUp` give global directions; spherical triplets `[az_deg, el_deg, r_m]` convert via $x = r\cos\phi\cos\theta$, $y = r\cos\phi\sin\theta$, and $z = r\sin\phi$. Compute exact Cartesian coordinates for `[30, 45, 1.5]`, and diagnose the failures triggered under default pose by omitting `Type = "spherical"` on receiver matrix $\begin{bmatrix}90 & 0 & 0.09\\ -90 & 0 & 0.09\end{bmatrix}$ versus swapping ears to $\begin{bmatrix}0 & -0.09 & 0\\ 0 & +0.09 & 0\end{bmatrix}$.

(2) For a horizontal-plane ($\phi = 0^\circ$) unit plane wave $\lvert p\rvert = 1$ under head yaw rate $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$, derive angular lag and FOA chord error for $\tau_{\mathrm{lag}} = 20\ \mathrm{ms}$, $80\ \mathrm{ms}$, and $\hat\tau = 65\ \mathrm{ms}$ linear lookahead (including steady lag and sudden-stop overshoot).

**Solution.** (1) Substituting $\theta = 30^\circ$ ($\cos 30^\circ = \sqrt{3}/2$), $\phi = 45^\circ$ ($\cos 45^\circ = \sin 45^\circ = \sqrt{2}/2$), and $r = 3/2\ \mathrm{m}$ yields exact Cartesian coordinates $[3\sqrt{6}/8, 3\sqrt{2}/8, 3\sqrt{2}/4]^\top \approx [0.918559, 0.530330, 1.060660]^\top\ \mathrm{m}$ (norm $= 1.5\ \mathrm{m}$).

Under default pose, left-ear axis $\vec v_{\mathrm{up}} \times \vec v_{\mathrm{view}}$ points along $+y$, mapping valid spherical ears to Left $[0, +0.09, 0]^\top\ \mathrm{m}$ and Right $[0, -0.09, 0]^\top\ \mathrm{m}$ (a head yaw does not re-project local ear coordinates onto the global left axis). Omitting `Type = "spherical"` misreads $90^\circ$ as $x = +90\ \mathrm{m}$, whereas $y_{\mathrm{L}} = -0.09\ \mathrm{m} < 0$ mirror-swaps left/right ITD & ILD (detected by `audit_sofa_simple_freefield_geometry` via local ear-sign, symmetry, and head-radius heuristics).

(2) Let lag $\tau_{\mathrm{lag}}$ induce azimuth offset $\delta = \Delta\theta_{\mathrm{lag}} \in [0, \pi]$. Under pure yaw, $W$ and $Z$ stay invariant while the squared horizontal dipole difference expands as:

$$\begin{aligned}
\|\vec b_{\mathrm{lag}}-\vec b_{\mathrm{ideal}}\|_2^2
&=|p|^2\cos^2\phi\bigl[(\cos(\theta-\delta)-\cos\theta)^2\\
&\quad+(\sin(\theta-\delta)-\sin\theta)^2\bigr]\\
&=|p|^2\cos^2\phi\,(2-2\cos\delta)\\
&=4|p|^2\cos^2\phi\,\sin^2(\delta/2).
\end{aligned}$$

Taking the square root gives:

$$\begin{aligned}
\Delta\theta_{\mathrm{lag}}
&=|\dot\theta_{\mathrm{yaw}}|\,\tau_{\mathrm{lag}},\\
\|\vec b_{\mathrm{lag}}-\vec b_{\mathrm{ideal}}\|_2
&=2|p|\cos\phi\,\sin(\Delta\theta_{\mathrm{lag}}/2).
\end{aligned}\tag{14-30}$$

At $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$ ($\lvert p\rvert = 1, \phi = 0^\circ$):

- **Low-latency link ($\tau_{\mathrm{lag}} = 20\ \mathrm{ms}$)**: $\Delta\theta_{\mathrm{lag}} = 3.60^\circ$ (chord $2\sin 1.80^\circ \approx 0.062822$), slightly above static frontal MAA ($\approx 1^\circ$–$2^\circ$) yet safely inside dynamic MAMA ($\approx 4^\circ$–$6^\circ$) during rapid turns;
- **Buffered wireless link ($\tau_{\mathrm{lag}} = 80\ \mathrm{ms}$)**: $\Delta\theta_{\mathrm{lag}} = 14.40^\circ$ (chord $\approx 0.250666$), exceeding static MAA sevenfold and visibly dragging world-locked images;
- **Linear lookahead ($\hat\tau = 65\ \mathrm{ms}$)**: cuts steady-turn lag to $\lvert 80 - 65\rvert = 15\ \mathrm{ms}$ ($2.70^\circ$, chord $\approx 0.047120$), but a sudden stop incurs $\lvert\dot\theta_{\mathrm{yaw}}\rvert\hat\tau = 11.70^\circ$ reverse overshoot—motivating $20$–$40\ \mathrm{ms}$ horizons with angular-acceleration damping.

<a id="e14-16"></a>

#### E14-16: Rigid-Sphere Higher-Order Ambisonics ($N=2$, 9-Channel vs. $N=1$, 4-Channel) Radial Mode Boost and Low-Frequency WNG Amplification

**Problem.** Consider a rigid solid spherical array of radius $R = 4.2\ \mathrm{cm}$ (commercial $Q = 32$-capsule Eigenmike em32 scale) at $c = 343\ \mathrm{m/s}$, using §14.2 sphere-mean normalization ($b_0^{\mathrm{rigid}}(0) = 1$, with the rigid-sphere weights in [Appendix C, §18.6.2 Eq. (18-20)](18_appendix-advanced-math.md#sec-18-6-2) divided by $4\pi$):

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&=\mathrm{j}^l\!\left[j_l(\kappa R)
-\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}\,
h_l^{(2)}(\kappa R)\right]\\
&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

Compare first-order FOA ($N = 1$, $4$ channels) against second-order HOA ($N = 2$, $9$ channels) at $\kappa R \in \{0.2, 0.5, 1.0\}$:

1. Compute physical frequency $f$, modal magnitudes $\lvert b_l^{\mathrm{rigid}}\rvert$, and unregularized boosts $20\log_{10}(1/\lvert b_l^{\mathrm{rigid}}\rvert)$, verifying low-frequency slopes ($+20\ \mathrm{dB/dec}$ for $l = 1$ vs. $+40\ \mathrm{dB/dec}$ for $l = 2$);
2. Apply §14.2's Tikhonov radial equalization $d_l(\kappa R) = b_l^{\mathrm{rigid}*} / (\lvert b_l^{\mathrm{rigid}}\rvert^2 + \lambda_{\mathrm{reg}}^2)$ ($\lambda_{\mathrm{reg}} = \beta = 0.05$), comparing regularized gains, retained responses $h_l^{\mathrm{reg}} = d_l b_l^{\mathrm{rigid}}$, PWD beamformer $\mathrm{WNG}^{(N)}/Q$ (plus $\mathrm{WNG}_{Q=32}^{(N)}$), and mean N3D channel noise $\bar{G}_{\mathrm{noise}}^{(N)}$, showing why practical HOA encoders gracefully roll back from $N = 2$ to $N = 1$ below cutoff.

**Solution.** (1) From $f = \kappa R \cdot c / (2\pi R)$, $\kappa R \in \{0.2, 0.5, 1.0\}$ map to $f \approx 259.95, 649.88, 1299.77\ \mathrm{Hz}$. Expanding the derivatives of $h_l^{(2)}(x)$ yields exact rational identities ($x = \kappa R$):

$$\begin{aligned}
\frac{1}{\lvert b_0^{\mathrm{rigid}}(x)\rvert^2}
&=1+x^2,\qquad
\frac{1}{\lvert b_1^{\mathrm{rigid}}(x)\rvert^2}
=\frac{4}{x^2}+x^2,\\
\frac{1}{\lvert b_2^{\mathrm{rigid}}(x)\rvert^2}
&=\frac{81}{x^4}+\frac{9}{x^2}-2+x^2.
\end{aligned}$$

Retaining leading terms for $x \ll 1$ gives $\lvert b_1^{\mathrm{rigid}}(x)\rvert \approx x/2$ ($+20\ \mathrm{dB/dec}$ inverse boost) and $\lvert b_2^{\mathrm{rigid}}(x)\rvert \approx x^2/9$ ($+40\ \mathrm{dB/dec}$). By AM–GM, the Tikhonov filter obeys $\lvert d_l\rvert \le \frac{1}{2\lambda_{\mathrm{reg}}} = 10$ ($+20.00\ \mathrm{dB}$, attained at $\lvert b_l\rvert = \lambda_{\mathrm{reg}}$). Evaluating all operating points (`E14-16`):

| $\kappa R$ ($f$) | Order $l$ (Channels) | $\lvert b_l^{\mathrm{rigid}}\rvert$ | Unreg Boost (dB) | Reg Gain $\lvert d_l\rvert$ (dB) | Retained Response $h_l^{\mathrm{reg}}$ |
|---|---|---:|---:|---:|---:|
| $0.2$ ($259.95\ \mathrm{Hz}$) | $l=0$ ($1$) | $0.980581$ | $+0.17$ | $+0.15$ | $0.9974$ |
| $0.2$ ($259.95\ \mathrm{Hz}$) | $l=1$ ($3$) | $0.099980$ | $+20.00$ | $+18.06$ | $0.7999$ |
| $0.2$ ($259.95\ \mathrm{Hz}$) | $l=2$ ($5$) | $0.004435$ | $+47.06$ | $+4.91$ | $0.0078$ |
| $0.5$ ($649.88\ \mathrm{Hz}$) | $l=0$ ($1$) | $0.894427$ | $+0.97$ | $+0.94$ | $0.9969$ |
| $0.5$ ($649.88\ \mathrm{Hz}$) | $l=1$ ($3$) | $0.248069$ | $+12.11$ | $+11.76$ | $0.9610$ |
| $0.5$ ($649.88\ \mathrm{Hz}$) | $l=2$ ($5$) | $0.027418$ | $+31.24$ | $+18.52$ | $0.2312$ |
| $1.0$ ($1299.77\ \mathrm{Hz}$) | $l=0$ ($1$) | $0.707107$ | $+3.01$ | $+2.97$ | $0.9950$ |
| $1.0$ ($1299.77\ \mathrm{Hz}$) | $l=1$ ($3$) | $0.447214$ | $+6.99$ | $+6.88$ | $0.9877$ |
| $1.0$ ($1299.77\ \mathrm{Hz}$) | $l=2$ ($5$) | $0.106000$ | $+19.49$ | $+17.75$ | $0.8180$ |

Stepping from $\kappa R = 0.5$ down to $0.2$ ($0.3979\ \mathrm{dec}$), unregularized boost climbs by $7.89\ \mathrm{dB}$ ($19.84\ \mathrm{dB/dec}$) for $l = 1$ and $15.82\ \mathrm{dB}$ ($39.76\ \mathrm{dB/dec}$) for $l = 2$. At $\kappa R = 1.0$, $\lvert b_0\rvert = 1/\sqrt{2}$, $\lvert b_1\rvert = 1/\sqrt{5}$, and $\lvert b_2\rvert = 1/\sqrt{89}$; at $260\ \mathrm{Hz}$, unregularized $l = 2$ gain explodes to $225.50\times$ ($+47.06\ \mathrm{dB}$).

(2) Across $Q$ uniform spherical capsules forming a spherical $2N$-design, mean N3D channel white-noise gain and $N$-th-order PWD beamformer WNG satisfy:

$$\begin{aligned}
\bar{G}_{\mathrm{noise}}^{(N)}
&=\frac{1}{(N+1)^2}\sum_{l=0}^{N}(2l+1)\,\lvert d_l\rvert^2,\\
\frac{\mathrm{WNG}^{(N)}}{Q}
&=\frac{\bigl(\sum_{l=0}^{N}(2l+1)\,d_l b_l^{\mathrm{rigid}}\bigr)^2}
{\sum_{l=0}^{N}(2l+1)\,\lvert d_l\rvert^2}.
\end{aligned}$$

Comparing $N = 1$ ($4$ ch) vs. $N = 2$ ($9$ ch) without regularization and at $\lambda_{\mathrm{reg}} = 0.05$ ($Q = 32$ in parentheses):

| $\kappa R$ | Order (Ch) | Unreg $\mathrm{WNG}/Q$ ($Q=32$) (dB) | Reg $\mathrm{WNG}/Q$ ($Q=32$) (dB) | Unreg Mean Ch Noise $\bar{G}_{\mathrm{noise}}$ (dB) | Reg Mean Ch Noise $\bar{G}_{\mathrm{noise}}$ (dB) |
|---|---|---:|---:|---:|---:|
| $0.2$ | $N=1$ ($4$) | $-12.75$ ($+2.30$) | $-12.23$ ($+2.82$) | $+18.77$ | $+16.84$ |
| $0.2$ | $N=2$ ($9$) | $-34.97$ ($-19.92$) | $-12.47$ ($+2.58$) | $+44.52$ | $+13.65$ |
| $0.5$ | $N=1$ ($4$) | $-4.95$ ($+10.10$) | $-4.88$ ($+10.18$) | $+10.97$ | $+10.63$ |
| $0.5$ | $N=2$ ($9$) | $-19.18$ ($-4.13$) | $-12.00$ ($+3.05$) | $+28.72$ | $+16.50$ |
| $1.0$ | $N=1$ ($4$) | $-0.26$ ($+14.79$) | $-0.25$ ($+14.80$) | $+6.28$ | $+6.18$ |
| $1.0$ | $N=2$ ($9$) | $-7.56$ ($+7.49$) | $-6.86$ ($+8.19$) | $+17.10$ | $+15.43$ |

At $\kappa R = 0.2$ ($260\ \mathrm{Hz}$), unregularized $N = 2$ drops $32$-capsule WNG by $22.22\ \mathrm{dB}$ from $+2.30\ \mathrm{dB}$ ($N = 1$) down to $-19.92\ \mathrm{dB}$ (mean channel noise $+44.52\ \mathrm{dB}$).

Applying $\lambda_{\mathrm{reg}} = 0.05$ automatically folds $l = 2$ gain back to $+4.91\ \mathrm{dB}$ ($h_2^{\mathrm{reg}} = 0.0078$), recovering $+22.50\ \mathrm{dB}$ of WNG to $+2.58\ \mathrm{dB}$ (mean channel noise $+13.65\ \mathrm{dB}$) so the encoder smoothly behaves like $N = 1$. Moving upward through $\kappa R = 0.5$ ($650\ \mathrm{Hz}$, $h_2^{\mathrm{reg}} = 0.2312$, $+7.18\ \mathrm{dB}$ recovery) to $\kappa R = 1.0$ ($1300\ \mathrm{Hz}$) cleanly unlocks full second-order resolution ($h_2^{\mathrm{reg}} = 0.8180$, $\mathrm{WNG}_{Q=32} = +8.19\ \mathrm{dB}$).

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

---

> 📄 Page Info: 10 figures | [Back to Overview](00_overview.md)
