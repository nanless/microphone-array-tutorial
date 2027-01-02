🌐 [简体中文](../chapters/16_appendix-symbols-math.md) ｜ **English**

> **Appendix A (Chapter 16) · Symbols, Glossary & Numerical Lookup** | [Overview](00_overview.md) | Previous: [Chapter 15](15_target-extraction-diarization.md) | Next: [Appendix B](17_appendix-guide.md)

---

## Chapter 16 · Appendix A: Symbols, Glossary, and Mathematical Foundations

This appendix works alongside [Chapter 0](00_math-foundations.md), [Appendix B](17_appendix-guide.md), and [Appendix C](18_appendix-advanced-math.md). Chapter 0 (Gates 1A–2) and Appendix C (Gate 3) supply full mathematical derivations and quick-rescue cards. This appendix serves as the book's sole **Master Symbol Charter (`N1–N10`), Code Tensor Axis Table, Technical Glossary, and Four Numerical Quick-Reference Cards**. Appendix B handles study roadmaps, fault triage, and room simulation.

When encountering an unfamiliar symbol or term in the main chapters, check §16.1–§16.3 first. Jump via [Chapter 0 §0.6](00_math-foundations.md#sec-0-6) whenever you need a complete theorem proof. Section 16.4 offers 15 verification exercises (`E16-01`–`E16-15`) focused on bin indexing, complex conjugation, numerical library pitfalls, and PCM read-back limits.

> **Scope and Reproducibility Note**: The exercises and synthetic audio in this appendix test discrete signal processing and numerical linear algebra boundaries. Every calculation reproduces offline using pure NumPy scripts (`exercises_engineering`, `spatial_model_exercises`, and `appendix_a_experiments`). See [§16.4](#sec-16-4) and the [Exercises and Audio Research Guide](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) for read-only audio verification.

<a name="sec-16-1"></a>

### 16.1 Symbol Table

Typography matches §2.3 throughout the book: **italic letters denote scalars, overhead arrows denote column vectors, and bold capitals denote matrices**. Superscript $^H$ denotes Hermitian (conjugate) transpose, $^\top$ denotes plain transpose, and hat $\hat{\ }$ denotes an estimate. Following speech-processing convention, uppercase italics with frequency indices such as $X(f)$, $X(f_k,\ell)$, or $X_m[k,\ell]$ denote complex **scalars** at a single time-frequency bin.

Decorations and operators follow uniform rules across all chapters. A tilde $\tilde{\ }$ marks a transformed, whitened, or normalized quantity (such as whitened steering $\tilde{\vec a}$ or normalized cross-spectrum $\tilde G_{\mathrm{PHAT}}$). An overbar $\bar{\ }$ marks an arithmetic or time average (such as mean absorption $\bar\alpha$ or sample mean $\bar{\vec x}$). Superscript $(\cdot)^*$ denotes elementwise complex conjugation without transpose, $(\cdot)^+$ denotes the Moore–Penrose pseudoinverse, and subscript $(\cdot)_+$ clips negative scalar values or negative Hermitian eigenvalues to zero.

Matrix inequalities and norms are also standardized. $\mathbf A\succ\mathbf 0$ and $\mathbf A\succeq\mathbf 0$ denote Hermitian positive definite and positive semidefinite matrices, respectively. $\|\vec x\|_2=\sqrt{\vec x^H\vec x}$ is the Euclidean vector norm, $\|\mathbf A\|_F=\sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)}$ is the Frobenius norm, and $\|\mathbf A\|_2$ is the spectral norm (largest singular value).

The entire book uses the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ with $\mathrm{j}=\sqrt{-1}$. In the default planar array frame, mic 1 lies at the origin $x=0$ and mic 2 lies along $+x$. Broadside ($+y$) defines $0^\circ$, positive azimuth rotates clockwise toward mic 2, unit vector $\vec{u}$ points from the array toward the source, and the wave travels along $-\vec{u}$.

Spherical-harmonic formulas often switch to azimuth $\alpha$ measured counterclockwise from $+x$ and colatitude $\vartheta$ measured downward from $+z$. Before invoking spherical-harmonic bases or external libraries, convert via $\alpha=\pi/2-\theta$ (wrapped modulo $2\pi$) and $\vartheta=\pi/2-\phi_{\mathrm{el}}$ (see [§5.8](05_beamforming.md#sec-5-8)).

Standard AmbiX and First-Order Ambisonics (FOA) use a right-handed listener frame with $+x$ forward, $+y$ left, and $+z$ up. Azimuth runs counterclockwise from $+x$ toward $+y$, and elevation runs positive toward $+z$. Basis conversions between AmbiX and the planar array frame appear in [Special Topic III §14.2](14_spatial-wearable-arrays.md#sec-14-2).

To prevent cross-chapter symbol collisions in prose and code, this book enforces ten master notation rules (`N1–N10`):

| Rule | Cross-Chapter Standard | Scope and Disambiguation |
|---|---|---|
| **N1 Element Indexing** | Default 1-based ($m=1,\ldots,M$, mic 1 as reference origin); local 0-based switches explicitly to $i=0,\ldots,M-1$ | Whenever DFTs, geometric sums, UCAs, or Chapter 3 coarrays use 0-based indexing, switch to $i$ and declare it before the equation |
| **N2 Noise & Covariance** | Time-domain sensor noise is always $v_m[n]$; spatial covariances use the $\mathbf R$ family: self-noise $\mathbf R_{vv}$, interference-plus-noise $\mathbf R_{nn}$, observation $\mathbf R_{xx}$ | $\mathbf C$ is reserved for LCMV constraint matrices ($\mathbf C^H\vec w=\vec f$); centered sample covariance is $\hat{\mathbf C}_L$, and general linear-model noise covariance (§0.5.3, E16-14/15) is $\mathbf C_v$ or declared locally |
| **N3 Matrix Products** | $\odot$ uniquely denotes the Hadamard elementwise product; $\diamond$ uniquely denotes the column-wise Khatri–Rao product | $\otimes$ denotes the Kronecker product; covariance vectorization always writes $(\mathbf A^*\diamond\mathbf A)\vec q$ ([§18.3.3](18_appendix-advanced-math.md#sec-18-3-3), [§12.7](12_acoustic-imaging.md#sec-12-7)) |
| **N4 Residual Noise & Variance** | Post-filter residual noise PSD estimate is $\hat{\lambda}_d$; local STFT speech variance is $\sigma^2_{k,\ell}$ | $\hat{\lambda}_d$ spans Chapter 5 post-filtering (Fig. 51); $\sigma^2_{k,\ell}$ spans WPE and time-varying Gaussian models aligned with $[k,\ell]$ |
| **N5 Unique STFT Subscript & Tensor** | STFT time-frequency indexing is uniquely $[k,\ell]$ (frequency bin $k$ first, frame $\ell$ second) | Unifies scattered literature habits into $[k,\ell]$; default code tensor axis order is `(C, F, T)` (conversions tabulated below) |
| **N6 No Bare ε; Five Scoped Small Quantities** | Avoid bare ε; use five semantic symbols: $\varepsilon_{\mathrm{dl}}$, $\alpha_{\mathrm{dl}}$, $\varepsilon_{\mathrm{nlms}}$, $\rho_{\mathrm{sro}}$, $\delta_{\mathrm{err}}$ | Absolute loading $\varepsilon_{\mathrm{dl}}$ (short $\varepsilon$, MINT $\varepsilon_{\mathrm{MINT}}$); relative loading $\alpha_{\mathrm{dl}}$ (dimensionless); NLMS guard $\varepsilon_{\mathrm{nlms}}$; SRO $\rho_{\mathrm{sro}}$; robust steering error-ball radius $\delta_{\mathrm{err}}$ |
| **N7 Angular Frequency, Coherence & Particle Velocity** | Analog $\omega=2\pi f$ ($\mathrm{rad/s}$); digital $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$); acoustic particle velocity phasor $\vec v_{\mathrm{p}}$ | Binaural noise magnitude-squared coherence is $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ (§5.1, §14.7); $\vec v_{\mathrm{p}}$ stays strictly distinct from unit direction $\vec u$ |
| **N8 Spherical Order & Objective** | Maximum spherical-harmonic order is $N_{\mathrm{sh}}$ (total $(N_{\mathrm{sh}}+1)^2$ channels; short $N$ in Ch. 5 & 14); cost objective is $\mathcal J$ | $L$ is reserved for loudspeaker count, filter taps, or snapshots (not spherical order); calligraphic $\mathcal J$ avoids collision with Bessel $J_n$ |
| **N9 Manifold Matrix & RTF Disambiguation** | Array steering manifold matrix is $\mathbf A$; Real-Time Factor is $\mathrm{RTF}_{\mathrm{cpu}}$, and Relative Transfer Function vector is $\vec h_{\mathrm{rtf}}$ | $\mathrm{RTF}_{\mathrm{cpu}}$ strictly divides processing time by hop duration $H/f_s$, eliminating ambiguity with relative transfer function $\vec h_{\mathrm{rtf}}$ |
| **N10 Typesetting & Numerical Style** | Upright $\mathrm{j}$, real transpose $^\top$, Hermitian $^H$, expectation $\mathbb E[\cdot]$, column vector $\vec a$, matrix $\mathbf R$, upright text subscripts $\mathrm{...}$ | Use one delimiter style for inline formulas and one for display formulas; equation numbers stay strictly sequential per chapter; complex Hermitian transpose in NumPy is always `A.conj().T` |

**Local Sub-Domain Conventions**: A few classic letters retain traditional local meanings—such as wavenumber $\kappa=2\pi f/c$ vs. §6.6 IPNLMS mixing $\kappa\in[-1,1]$, aperture $D$ vs. PHD intensity $D(\vec x)$, forgetting factor/wavelength/eigenvalue $\lambda$, and source count vs. WPE order $K$. Rules `N1–N10` hold globally, and every formula declares local units and dimensions before first use.

When translating equations into Python code, align mathematical `[k, l]` indexing and NumPy tensor axes using this table:

| STFT and Array Tensor Notation | Mathematical Subscript Order | Code Tensor Axis Order | Scope and Conversion Convention |
|---|---|---|---|
| $X_m[k,\ell]$, $\vec x[k,\ell]$ | (frequency bin $k$, frame $\ell$) | `(C, F, T)` (default book STFT interface) | Unique mathematical subscript; take `X[m]` directly for single-mic spectrograms |
| Per-frequency batch view $\mathbf X_k$ | (bin $k$, channel $m$, frame $\ell$) | `(F, C, T)` via `np.swapaxes(X, 0, 1)` | Batched per-frequency linear solves in Ch. 7 WPE and Ch. 8 BSS/mask beamforming |
| Per-bin snapshot view $\vec x[k,\ell]$ | (bin $k$, frame $\ell$, channel $m$) | `(F, T, C)` via `np.transpose(X, (1, 2, 0))` | Direct $C$-dimensional spatial snapshot extraction per TF bin (Fig. 177a) |
| Manifold $\mathbf A(f_k)$ / weights $\vec w[k]$ | $\mathbf A\in\mathbb C^{M\times K}$ / $\vec w\in\mathbb C^M$ | `(F, C, K)` / `(F, C)` | Steering manifold, DOA scanning, and wideband beamforming (Rule N9) |
| Spatial covariance $\mathbf R_{xx}[k]$ | Per-bin Hermitian $\in\mathbb C^{M\times M}$ | `(F, C, C)` | Sample covariance, MVDR, MUSIC, and acoustic imaging CSM |
| Neural batched multichannel spectrum $\mathcal X$ | (batch $B$, channel $C$, frame $T$, bin $F$) | `[B, C, T, F]` (real/imag stacked `[B, 2C, T, F]`) | Standard 4D batch layout for neural spatio-spectral, streaming Mamba, and differentiable hybrid models; explicitly declare mic order, `ref_mic`, and real/imag stacking axis across frameworks |

A real signal's **one-sided spectrum** spans $0\leq k\leq\lfloor N/2\rfloor$, mapping to non-negative physical frequencies $f_k=kf_s/N$ (Hz). In a full $N$-point DFT, upper bins represent negative frequencies: $(k-N)f_s/N$ for $k>N/2$ (even $N$) or $k>(N-1)/2$ (odd $N$). For even $N$, the Nyquist bin $k=N/2$ is self-conjugate and usually labeled $+f_s/2$ in one-sided plots. Never misread the last bin of a full DFT as a high positive frequency near $+f_s$ (see [E16-06](#e16-06)).

To assign every bin of a **full two-sided spectrum** a unique signed representative frequency, this book matches NumPy's `fftfreq` convention:

$$f_k^{\mathrm{full}}=
\begin{cases}
kf_s/N,&0\leq k<\lceil N/2\rceil,\\
(k-N)f_s/N,&\lceil N/2\rceil\leq k<N.
\end{cases}\tag{16-1}$$

Under even $N$, Eq. (16-1) labels the Nyquist bin $-f_s/2$, whereas one-sided spectra label it $+f_s/2$. Because $e^{-\mathrm{j}\pi n}=e^{+\mathrm{j}\pi n}=(-1)^n$ holds at every integer sample $n$, both denote the exact same discrete bin rather than two distinct measurements. See the [NumPy `fftfreq` documentation](https://numpy.org/doc/stable/reference/generated/numpy.fft.fftfreq.html) and [`rfftfreq` documentation](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html) (NumPy 2.5, verified 2026-09-28).

The seven tables below group all symbols by topic, listing typical code array shapes and common pitfalls.

**(1) Acoustic Propagation, Geometry, and Coordinate Frames**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $M$, $m$, $i$, $d$, $D$ | Mic count, 1-based index ($m=1,\ldots,M$), local 0-based index ($i=0,\ldots,M-1$, Rule N1), adjacent spacing, and total aperture; distinguish aperture $D$ from PHD intensity $D(\vec x)$ |
| $c$, $\lambda$, $f$, $f_k$ | Sound speed (typically $343\ \mathrm{m/s}$), wavelength, continuous frequency (Hz), and one-sided DFT bin frequency $f_k=kf_s/N$; full DFT negative bins follow Eq. (16-1); `rfftfreq` shape `(F,)` |
| $\omega$, $\Omega_{\mathrm{d}}$ | Continuous analog angular frequency $\omega=2\pi f$ ($\mathrm{rad/s}$) and discrete digital angular frequency $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$, Rule N7) |
| $\kappa=2\pi f/c$ | Acoustic wavenumber ($\mathrm{rad/m}$), keeping $\kappa d$ dimensionless and distinct from bin index $k$; local symbols include §6.6 IPNLMS $\kappa\in[-1,1]$, condition number $\kappa_2(\mathbf{A})$, and vMF concentration $\kappa_{\mathrm{vMF}}$ |
| $\theta$, $\theta_0$ | Source azimuth and beam look angle measured clockwise from broadside ($+y$, scalar in rad or deg); endfire lies at $\pm90^\circ$; spherical harmonics and AmbiX instead measure counterclockwise from $+x$ |
| $\vec{u}(\theta)$ | Unit vector pointing from array reference toward the source, shape `(3,)` or `(2,)`; wave propagation travels along $-\vec{u}$, so flipping sign mirrors DOA |
| $\phi_{\mathrm{el}}$, $\vec{u}(\theta,\phi_{\mathrm{el}})$ (3D direction) | Elevation positive from horizontal plane toward $+z$ over $[-90^\circ,90^\circ]$; azimuth remains clockwise from $+y$ toward $+x$; azimuth is undefined at poles, and spherical area element uses $\cos\phi_{\mathrm{el}}$ (E09-20) |
| $\vec{r}_m$, $\vec{p}$ | 3D position of mic $m$ (full array shape `(M, 3)`) and near-field source position (shape `(3,)`) |
| $\tau_{ij}$, TDOA | $\tau_{ij}=t_i-t_j$, Time Difference of Arrival; under far-field plane waves, $\tau_{m1}=-(\vec{r}_m-\vec{r}_1)^\top\vec{u}/c$, shape `(M,)` or pairwise `(M, M)` |
| $V$, $A$, $S$, $\bar{\alpha}$ | Room volume ($\mathrm{m}^3$), equivalent absorption area ($\mathrm{m}^2$), total surface area ($\mathrm{m}^2$), and mean absorption coefficient (§2.4); distinguish surface area $S$ from distributed target dimension $S$ |
| $Q_{\mathrm{dir}}$ (Ch. 2 source directivity) | Source directivity factor ($Q_{\mathrm{dir}}=1$ for omnidirectional), used in critical distance $d_c\approx 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ (§2.4); subscript avoids collision with broadcast dimension $Q$ and Kalman $\mathbf Q$ |
| $T_{60}$, DRR, $d_c$, $C_{50}$ | Reverberation time (s), Direct-to-Reverberant Ratio (dB), critical distance (m), and clarity index $C_{50}$ (dB ratio of first $50\ \mathrm{ms}$ energy to post-$50\ \mathrm{ms}$ energy) |
| $\mathrm{SO}(3)$, $\mathbf{R}_{\mathrm{WA}}$ (3D pose) | 3D special orthogonal rotation group $\mathrm{SO}(3)=\{\mathbf{R}\in\mathbb{R}^{3\times 3}:\mathbf{R}^\top\mathbf{R}=\mathbf{I},\ \det\mathbf{R}=+1\}$ ([§18.1](18_appendix-advanced-math.md#sec-18-1)); $\mathbf{R}_{\mathrm{WA}}$ (shape `(3, 3)`) maps array frame to world frame with inverse $\mathbf{R}_{\mathrm{WA}}^\top$ |
| $\mathbf{q}$, $\circ_{\mathrm{H}}$, $[\vec{v}]_\times$ (quaternions) | Lock-free 3D unit quaternion $\mathbf{q}=[q_w,\vec{q}_v^\top]^\top$ (shape `(4,)`), $\|\mathbf{q}\|_2=1$, double cover $\mathbf{q}\sim-\mathbf{q}$; $\circ_{\mathrm{H}}$ is Hamilton product (distinct from Kronecker $\otimes$), and $[\vec{v}]_\times$ is skew-symmetric cross-product matrix `(3, 3)` ([§18.1](18_appendix-advanced-math.md#sec-18-1), [§16.3.2](#sec-16-3-2)) |

**(2) Time-Frequency Transforms, Linear Algebra, and Array Statistics**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $f_s$, $N$, $N_w$, $H$ | Sampling rate (Hz), DFT/FFT size $N$, STFT window length $N_w$ ($N\geq N_w$; default $N=N_w$ without zero padding, Eq. (2-5)), and hop size $H$ |
| $t$, $n$, $k$, $\ell$, $L$, $L_{\mathrm{snap}}$ | Continuous time, discrete sample index, frequency bin, frame index, and snapshot count; Ch. 2 Eqs. (2-6)–(2-7) use $L$, CRLB uses $L_{\mathrm{snap}}$ to separate from tap length $L$, and Ch. 8 locally uses $T$ for frames |
| $z^{-1}$, $H(z)$ (Z-domain) | Unit-sample delay operator $z^{-1}$ and LTI transfer function $H(z)=\sum_n h[n]z^{-n}$; setting $z=e^{\mathrm{j}\Omega_{\mathrm{d}}}$ yields the DTFT ([§18.2](18_appendix-advanced-math.md#sec-18-2), [§7.6](07_wpe-dereverberation.md#sec-7-6)) |
| $v_m[n]$, $\vec{v}(f_k,\ell)$ | Time-domain additive sensor noise at mic $m$ (shape `(M, T_s)`) and frequency-domain noise column vector (shape `(C, F, T)`, Rule N2); total interference-plus-noise vector is $\vec{n}$ |
| $\mathbf{R}_{xx}$, $\hat{\mathbf{R}}_{xx}$, $\mathbf{R}_{vv}$, $\mathbf{R}_{nn}$, $\mathbf{R}_{ss}$, $\hat{\mathbf{R}}_{cc}$ | Population and sample spatial covariance matrices (short $\mathbf{R},\hat{\mathbf{R}}$, shape `(F, C, C)`, §2.5); Rule N2 separates self-noise $\mathbf{R}_{vv}$, total interference-plus-noise $\mathbf{R}_{nn}$, and target $\mathbf{R}_{ss}$; Ch. 5 uses $\hat{\mathbf{R}}_{cc}$ ($c\in\{s,n\}$); Kalman measurement noise uses $\mathbf R_{\mathrm{obs}}$ to avoid collision |
| $\mathbf{\Gamma}$, $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ | 3D isotropic diffuse noise spatial coherence matrix (shape `(F, C, C)`; 2D ring model in §5.1) and binaural noise magnitude-squared coherence $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ (Rule N7, §5.1, §14.7) |
| $\sigma^2$, $\sigma^2_{k,\ell}$ | Stationary noise variance (white covariance $\sigma^2\mathbf I$) and time-varying speech variance $\sigma^2_{k,\ell}$ at bin $[k,\ell]$ (Rule N4, used in WPE and complex Gaussian models) |
| $\mathcal J$ (cost objective) | Unified optimization objective symbol (Rule N8), kept distinct from cylindrical Bessel $J_n$ and scenario count $J$ |
| $\mathbf{P}_{\mathcal{R}(\mathbf{A})}$, $\mathbf{P}_{\mathcal{R}(\mathbf{A})}^\perp$ (projections) | Orthogonal projector onto $\mathcal R(\mathbf A)$ for full-column-rank $\mathbf A$: $\mathbf{A}(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$ and complement $\mathbf{I}-\mathbf{P}_{\mathcal{R}(\mathbf{A})}$ (shape `(M, M)`), both idempotent and Hermitian ([§0.3.1](00_math-foundations.md#sec-0-3-1)) |
| $\mathbf{U}, \boldsymbol{\Sigma}, \mathbf{V}, \sigma_i$ (SVD) | Left/right unitary singular matrices and non-negative singular values $\sigma_1\ge\sigma_2\ge\cdots\ge 0$ of $\mathbf{A}=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^H$ ([§0.3.3](00_math-foundations.md#sec-0-3-3)); `np.linalg.svd` returns $\mathbf V^H$, not $\mathbf V$ |
| $\mathbf{A}^+$ (Moore–Penrose pseudoinverse) | Book-wide pseudoinverse symbol (avoiding $^\dagger$); equals $(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$ for full column rank, and $\mathbf{V}\boldsymbol{\Sigma}^+\mathbf{U}^H$ generally ([§0.3.3](00_math-foundations.md#sec-0-3-3), [§16.3.3](#sec-16-3-3), [E16-05](#e16-05)); do not blindly substitute for singular MVDR inverses |
| $\kappa_2(\mathbf{A})$ (2-norm condition number) | Ratio $\sigma_{\max}(\mathbf{A})/\sigma_{\min}(\mathbf{A})\ge 1$ for full-rank matrices measuring inversion sensitivity; rank-deficient square matrices have infinite condition number ([§0.3.3](00_math-foundations.md#sec-0-3-3), [§16.3.3](#sec-16-3-3)) |
| $\partial/\partial\vec{w}^*$, $\partial/\partial z^*$ (Wirtinger) | Conjugate complex derivative for real-valued costs: treat $\vec w$ as constant while differentiating with respect to $\vec w^*$; setting $\partial\mathcal J/\partial\vec w^*=\vec 0$ zeroes real and imaginary gradients jointly ([§0.4.1](00_math-foundations.md#sec-0-4-1), §16.3.2) |
| $\mathcal{CN}(\vec{\mu},\mathbf{R})$ (proper complex Gaussian) | Complex Gaussian with mean $\vec{\mu}$, covariance $\mathbf{R}$, and vanishing pseudo-covariance $\mathbb{E}[(\vec{z}-\vec{\mu})(\vec{z}-\vec{\mu})^\top]=\mathbf{0}$; DC and even-length Nyquist bins of real DFTs are real-valued exceptions ([§0.5.1](00_math-foundations.md#sec-0-5-1), [§16.3.2](#sec-16-3-2)) |
| $\otimes$, $\odot$, $\diamond$, $\operatorname{vec}(\cdot)$ | Rule N3 operators: $\otimes$ Kronecker; $\odot$ Hadamard elementwise (§5, §6, §8, [§14.5–§14.6](14_spatial-wearable-arrays.md#sec-14-5), [§15.2](15_target-extraction-diarization.md#sec-15-2)); $\diamond$ column-wise Khatri–Rao giving $(\mathbf B\diamond\mathbf A)\vec q$ ([§18.3.3](18_appendix-advanced-math.md#sec-18-3-3), §3.3, [§12.7](12_acoustic-imaging.md#sec-12-7)); $\operatorname{vec}(\cdot)$ stacks columns (`order='F'` in NumPy) |

**(3) Localization (DOA), Beamforming, and Acoustic Imaging**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $\Phi(f)$ | GCC frequency-domain weighting in §4.2 (shape `(F,)`); signal or noise PSD in §5.7 (resolved by chapter context) |
| $\tilde{G}_{\mathrm{PHAT}}$ (Ch. 4 PHAT cross-spectrum) | Magnitude-normalized unit-modulus cross-spectrum $\tilde G_{\mathrm{PHAT}}=G_{12}/(|G_{12}|+\delta)$ (shape `(F,)`, §4.2); distinct from raw $G_{12}$ and cross-node $\hat G_{12}$ |
| $U_{\mathrm{zp}}$ (Ch. 4 zero-padding factor) | Frequency-domain zero-padding oversampling factor for GCC-PHAT subsample interpolation (positive integer, §4.2; halve the old Nyquist bin when $N$ is even and $U_{\mathrm{zp}}>1$); distinct from node count $U$ |
| $\mathbf{W}_{\mathrm{Chan}}$ (Ch. 4 Chan weights) | Two-step WLS error-covariance weight matrix in Chan's hyperbolic near-field solver (shape `(M-1, M-1)`, §4.4); distinct from unmixing $\mathbf W_f$ and whitening $\mathbf W$ |
| $\mathbf{E}_n$, $\mathbf{E}_s$, $\boldsymbol{\Psi}$ (Ch. 4 subspaces) | Noise subspace basis `(M, M-K)`, signal subspace basis `(M, K)`, and ESPRIT rotational operator $\boldsymbol{\Psi}$ `(K, K)` linking shift-invariant subarrays (§4.6) |
| $\psi$ | Residual inter-element spatial phase after steering compensation (§2.6, §5.2); locally denotes yaw angle in E09-20 and sound-field diffuseness $\psi\in[0,1]$ in [Special Topic III §14.4](14_spatial-wearable-arrays.md#sec-14-4) Eq. (14-12) |
| $\vec{a}(\theta)$, $\mathbf{A}$, $\vec{w}$ | Steering vector `(M,)`, manifold matrix $\mathbf A$ `(M, K)` or `(M, N_grid)` (Rule N9), and narrowband complex beam weights $\vec w$; output $y=\vec w^H\vec x$ conjugates $\vec w$ |
| WNG, DI, HPBW, SLL | White Noise Gain (dB), Directivity Index (dB), Half-Power Beamwidth (deg), and Side-Lobe Level (dB); always state 3D spherical vs. 2D ring diffuse-field DI |
| $\mathbf{C}$, $\vec{f}$ (LCMV constraints) | Linear constraint matrix `(M, K_c)` and target response vector `(K_c,)` satisfying $\mathbf{C}^H\vec{w}=\vec{f}$ (§5.5); desired response $g_k=\vec w^H\vec c_k$ requires conjugation $f_k=g_k^*$; distinct from $\hat{\mathbf C}_L$ and $\mathbf C_v$ (Rule N2) |
| $\vec{e}_r$ | Reference-mic selector vector `(M,)` with $1$ in entry $r$ and $0$ elsewhere, used in MWF and SDW-MWF ([§5.5.1](05_beamforming.md#sec-5-5-1)) |
| $\mathbf{B}$ | GSC blocking matrix `(M, M-1)` satisfying $\mathbf{B}^H\vec{a}(\theta_0)=\vec{0}$ (§5.6); distinct from NMF spectral basis $\mathbf T_c$ in Ch. 8 |
| $\hat{\lambda}_d$ | Estimated residual noise PSD (Rule N4, single-channel shape `(F, T)`, Ch. 5 post-filter and Fig. 51) |
| $\mu_{\mathrm{SDW}}$ | Speech-distortion vs. noise-reduction trade-off weight in SDW-MWF ([§5.5.1](05_beamforming.md#sec-5-5-1)); unrelated to NLMS step size $\mu_{\mathrm{NLMS}}$ |
| $\varepsilon_{\mathrm{dl}}$, $\varepsilon_{\mathrm{MINT}}$ (absolute loading & MINT) | Rule N6 absolute diagonal loading $\mathbf{R}+\varepsilon_{\mathrm{dl}}\mathbf{I}$ (short $\varepsilon$; same units as $\mathbf R$, spanning Ch. 5/14 inversions and BSM ridge) and MINT regularization $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ ([§5.3](05_beamforming.md#sec-5-3), [§7.6](07_wpe-dereverberation.md#sec-7-6), [E16-09](#e16-09)) |
| $\alpha_{\mathrm{dl}}$ (relative loading) | Rule N6 dimensionless trace-relative loading $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ with $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$ (also $\eta$ locally in [E16-09](#e16-09)); invariant to uniform scaling, requires a positive floor on silent frames ([§5.3](05_beamforming.md#sec-5-3), [§16.3.3](#sec-16-3-3)) |
| $\delta$ (weight-norm bound) | Under unity distortionless response, $\|\vec{w}\|_2^2\le\delta=1/G_{\min}$ caps linear WNG above $G_{\min}$; also denotes the ridge penalty locally in Eq. (16-3) ([§5.3](05_beamforming.md#sec-5-3), [§16.3.3](#sec-16-3-3)) |
| $\delta_{\mathrm{err}}$ (steering error ball) | Rule N6 worst-case robust beamforming (SOCP) steering error-ball radius $\|\vec{e}\|_2\le\delta_{\mathrm{err}}$, kept distinct from $\varepsilon_{\mathrm{dl}}$ ([§5.3.1](05_beamforming.md#sec-5-3-1), [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)) |
| $\vec h_{\mathrm{rtf}}$ vs. $\mathrm{RTF}_{\mathrm{cpu}}$ | Rule N9 disambiguation: Relative Transfer Function vector $\vec h_{\mathrm{rtf}}$ `(F, C)` vs. Real-Time Factor $\mathrm{RTF}_{\mathrm{cpu}}$ (processing time divided by hop duration $H/f_s$) |
| $\mathbf{A}$, $\mathbf{P}$, $\vec{q}$, $\vec{b}$ (Topic I imaging) | Propagation dictionary `(M, N_grid)`, Point Spread Function matrix `(N_grid, N_grid)` with $P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$, candidate source powers `(N_grid,)`, and dirty map `(N_grid,)`; distinct from Kalman $\mathbf P$ (§12.4) |
| CSM, $\mathbf{R}$, $p_{\mathrm{ref}}$, $\nu$ (Topic I imaging) | Cross-Spectral Matrix `(F, M, M)` and air reference pressure $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$ (never label uncalibrated digital levels as $\mathrm{Pa}^2$ or dB SPL, §12.3); functional beamforming order $\nu\ge 1$ (`gamma` in Acoular, [§12.11](12_acoustic-imaging.md#sec-12-11)) |

**(4) Echo Cancellation (AEC), Dereverberation (WPE), and Real-Time Systems**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $x[n], d[n], y[n], \hat{y}[n], e[n]$, $h[n], \hat{\vec{w}}, \lambda$, $E_y, E_e$, ERLE, SER | AEC far-end playback reference, mic signal, **true echo**, **linear echo estimate**, and residual `(T_s,)`; true path and filter taps `(L_h,)`; RLS forgetting factor ($0<\lambda\leq 1$); pure echo energy $E_y$, residual echo energy $E_e$, ERLE, and SER (§6.1, §6.6, §6.9) |
| $\mu_{\mathrm{NLMS}}$, $\varepsilon_{\mathrm{nlms}}$ | NLMS step size ($0<\mu_{\mathrm{NLMS}}<2$ for noiseless contraction) and denominator guard $\varepsilon_{\mathrm{nlms}}$ (Rule N6, input-energy units to prevent silence division by zero, §6.1); distinct from $\mu_{\mathrm{SDW}}$ |
| $\mathbf G_k$, $\sigma^2_{k,\ell}$, $\Delta$, $K$ | WPE prediction weights `(F, M*K, M)`, early-speech time-varying variance $\sigma^2_{k,\ell}$ `(F, T)` (Rules N4/N5), prediction delay frames $\Delta$, and prediction order $K$ (§7.1) |
| $L_{\mathrm{e2e}}, L_p$ (Ch. 10 latency) | Critical-path end-to-end latency $L_{\mathrm{e2e}}=\max_p L_p$, where each path $L_p$ sums lookahead, buffering, compute, scheduling, and decoding delays (§10.1 Eq. (10-2)) |
| $L_{\Sigma\Delta}$ (Ch. 10 PDM order) | Order of the $\Sigma\Delta$ noise-shaping modulator inside a digital PDM mic; size single-stage CIC order starting from $N\ge L_{\Sigma\Delta}+1$ and verify foldback noise and passband droop ([§10.2](10_engineering-practice.md#sec-10-2)) |

**(5) Separation, Target Extraction, Diarization, and Source Tracking**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $N_{\mathrm{tar}}$ (Ch. 8 OverIVA) | Number of extracted target sources ($N_{\mathrm{tar}}<M$), distinct from total physical sources $N$ in Eq. (8-1); remaining channels absorb background |
| $\mathbf{W}_f$, $\pi$ (Ch. 8 separation) | Per-frequency BSS unmixing matrix `(F, N, M)` yielding $\hat{\vec{s}}_{ft}=\mathbf{W}_f\vec{x}_{ft}$ and source permutation map $\pi$ (§8.1, §8.3); distinct from $\mathbf W_{\mathrm{Chan}}$ |
| $\mathbf{T}_c$, $\mathbf{H}_c$ (Ch. 8 ILRMA / NMF) | Speaker-$c$ non-negative spectral basis $\mathbf{T}_c\in\mathbb{R}_+^{F\times R}$ and activation matrix $\mathbf{H}_c\in\mathbb{R}_+^{R\times T}$ (NMF rank $R$), giving $\mathbf\Lambda_c=\mathbf T_c\mathbf H_c$ (§8.3); uses $\mathbf T_c$ to avoid GSC blocking matrix $\mathbf B$ and $R$ to avoid source/WPE order $K$ |
| $\mathrm{SI\text{-}SDR}$, $\mathrm{CI\text{-}SDR}$ | Scale-Invariant SDR (scalar orthogonal projection, §8.5, §10.5) and Convolutive-Invariant SDR (short causal FIR Toeplitz projection tolerating benign short filtering, §8.5) |
| $\mathrm{cpWER}, \mathrm{tcpWER}, \mathrm{ORC\text{-}WER}, \mathrm{sa\text{-}WER}$ | Four multi-talker meeting WERs: concatenated min-permutation, time-constrained min-permutation, optimal reference combination, and speaker-attributed WER (§10.5, §11.2, §15.7) |
| $\mathcal{C}, \vec{e}, \vec{\gamma}, \vec{\beta}$; $\mathcal{L}_{\mathrm{dual}}$, $\tau_{\mathrm{floor}}$ (Topic IV) | Target enrollment cue, conditioning embedding `(D_emb,)`, FiLM scale/shift vectors, and dual-state active/silent loss with relative energy floor ([§15.2](15_target-extraction-diarization.md#sec-15-2)) |
| $r_F=2D^2/\lambda$, $\phi(r), \phi_1$, $\vec{w}_{\mathrm{bubble}}$ (Topic IV) | Fraunhofer far-field scale $r_F=2D^2/\lambda$, spherical wavefront curvature lag $\phi(r)=-\frac{2\pi}{\lambda}(\sqrt{r^2+d^2}-r)$ ($\phi_1=\phi(r_1)$), and 3-mic second-order distance-bubble weights `(3,)` ([§15.3](15_target-extraction-diarization.md#sec-15-3)) |
| $\mathrm{DER}$, $E_{\mathrm{miss}}$, $E_{\mathrm{FA}}$, $E_{\mathrm{conf}}$ (Topic IV) | Diarization Error Rate and frame-level miss, false-alarm, and speaker-confusion counts; valid $\mathrm{DER}$ can exceed $100\%$ under heavy false alarms ([§15.4](15_target-extraction-diarization.md#sec-15-4)) |
| $\gamma_{c,\ell}$, $m_{c,\ell}^{\mathrm{tar}}$, $m_{c,\ell}^{\mathrm{int}}$; $\Delta t_{\mathrm{av}}, \alpha_\ell$ (Topic IV) | Speaker-$c$ frame-$\ell$ TS-VAD posterior and exclusive-target / silence mask weights `(S, T)` ([§15.5](15_target-extraction-diarization.md#sec-15-5)), avoiding STFT `[k, l]` collisions; positive A/V pipeline lag and visual confidence gate ([§15.6](15_target-extraction-diarization.md#sec-15-6)) |
| $\mathbf{P}$, $\mathbf{K}$, $\mathbf{Q}$, $\mathbf{R}_{\mathrm{obs}}$, $\mathbf{F}$, $\mathbf{H}$ | Six core Kalman matrices: state covariance $\mathbf{P}$, gain $\mathbf{K}$, process noise $\mathbf{Q}$, measurement noise $\mathbf{R}_{\mathrm{obs}}$, transition $\mathbf{F}$, and observation $\mathbf{H}$ (§9.2), shapes `(d_x, d_x)`, `(d_x, d_z)`, `(d_z, d_z)`; subscript $\mathrm{obs}$ disambiguates from spatial covariance $\mathbf R_{xx}$ |
| $\vec{\nu}_t$, $\mathbf{S}_t$, $N_{\mathrm{eff}}$ (Ch. 9 tracking) | Kalman innovation vector `(d_z,)` and innovation covariance `(d_z, d_z)` at step $t$, plus effective particle sample size $N_{\mathrm{eff}}=1/\sum_i (w_t^{(i)})^2$ (§9.2) |
| $\mu_j$, $c_j$, $L_j$ (Ch. 9 IMM) | Interacting Multiple Model mode posterior, mixed prior, and conditional likelihood density ($L_j$ has units $\mathrm{deg}^{-1}$ for bearing; missed frames generate no new $L_j$, E09-18) |
| $\kappa_{\mathrm{vMF}}$, $\vec{\mu}_{\mathrm{vMF}}$, $A(\kappa)$ (spherical probability) | von Mises–Fisher concentration, unit mean direction `(3,)`, and mean resultant length (locally $k,\vec m$ in E09-20); uniform limit has no unique mean; distinct from IMM $\mu_j$ and PHD clutter $\kappa_t(\vec z)$ |
| PHD / RFS | Probability Hypothesis Density and Random Finite Set multi-target tracking framework (§9.3) |

**(6) Distributed Arrays, Spatial Audio, and Wearable Arrays**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $U, u$ (Topic II distributed) | Node count and node index in a distributed acoustic sensor network; node $u$ has $M_u$ local mics, total $M=\sum_{u=1}^U M_u$; distinct from zero-padding $U_{\mathrm{zp}}$ |
| $S, Q$ (Topic II distributed) | Latent common target dimension and compressed broadcast dimension per node; classic DANSE convergence typically requires $Q=S$; distinct from $Q_{\mathrm{dir}}$ |
| $z_u, \vec{z}_u, \vec{z}_{-u}, \mathbf{F}_u, \mathbf{P}_u$ (Topic II DANSE) | Node-$u$ compressed broadcast: scalar $z_u=\vec{f}_u^H\vec{x}_u$ ($Q=1$) or vector $\vec{z}_u=\mathbf{F}_u^H\vec{x}_u$ with $\mathbf{F}_u$ `(M_u, Q)`; $\vec{z}_{-u}$ stacks the other $U-1$ broadcasts; $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$ is the tree TI-DANSE normalized send matrix ([§13.5](13_distributed-enhancement.md#sec-13-5), [§13.9](13_distributed-enhancement.md#sec-13-9), [§13.11](13_distributed-enhancement.md#sec-13-11)) |
| $\mathbf{T}_u, \vec{h}_u, \vec{f}_u, \vec{g}_u$ (Topic II DANSE) | $\mathbf{T}_u^H$ maps network-wide observations to node $u$'s local-plus-broadcast view; $\vec{h}_u=[\vec{f}_u^\top,\vec{g}_u^\top]^\top$ `(M_u+(U-1)*Q,)` combines local weights $\vec f_u$ and remote weights $\vec g_u$ |
| $\rho_{\mathrm{sro}}, f_d, \hat{G}_{12}$ (SRO & cross-node PSD) | Relative sampling rate offset $\rho_{\mathrm{sro}}=(f_d-f_s)/f_s$ (ppm, Rule N6), actual rate $f_d=f_s(1+\rho_{\mathrm{sro}})$, drift $\Delta t(T)\approx\rho_{\mathrm{sro}} T$; cross-node sample cross-spectrum $\hat G_{12}$ `(F,)`, distinct from $\mathbf\Gamma$ and $\varepsilon_{\mathrm{dl}}$ (§10.2, §13.15) |
| $W, X, Y, Z$, $\vec{b}_{\mathrm{WXYZ}}$, $\vec{b}_{\mathrm{ACN}}$, $\phi_0$ (Topic III FOA) | SN3D First-Order Ambisonics omnidirectional and dipole channels in intuitive `[W,X,Y,Z]` vs. standard ACN `[W,Y,Z,X]` order (`(4, T_s)` or `(4, F, T)`); $\phi_0$ is tetrahedral reference phase shift ([§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $N_{\mathrm{sh}}$, $l$, $m$ (spherical harmonics) | Maximum spherical-harmonic order $N_{\mathrm{sh}}$ giving $(N_{\mathrm{sh}}+1)^2$ channels (short $N$ in Ch. 5 & 14; Rule N8 keeps $L$ for loudspeakers); order $l\ge 0$ and degree $-l\le m\le l$ for $Y_{l,m}, j_l, y_l, h_l^{(2)}$ ([§18.6.2](18_appendix-advanced-math.md#sec-18-6-2), [§5.8](05_beamforming.md#sec-5-8), [§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $J_n, j_l, y_l, h_l^{(2)}, P_l^m, Y_{l,m}$ | Cylindrical Bessel $J_n$, spherical Bessel $j_l,y_l$, spherical Hankel $h_l^{(2)}=j_l-\mathrm{j}y_l$, associated Legendre $P_l^m$, and spherical harmonics $Y_{l,m}$ ([§18.6](18_appendix-advanced-math.md#sec-18-6)); $Y_{l,m}^{\mathrm{N3D}}=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$, removing $4\pi$ from Ch. 14 $b_l(\kappa R)$ |
| $b_l(\kappa R)$, $\varepsilon_{\mathrm{reg}}$ (Topic III sphere modes) | Order-$l$ radial modal gain `(N_sh+1, F)` for radius-$R$ spherical array (SN3D scale); open sphere hits zero at $b_0^{\mathrm{open}}(\pi)=0$, rigid sphere removes positive real zeros via $h_l^{(2)\prime}(\kappa R)$; $\varepsilon_{\mathrm{reg}}$ is Tikhonov radial regularization ([§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $\vec{n}_{\mathrm{src}}, \vec{v}_{\mathrm{p}}$; $\vec{I}_a, \vec{I}_r$, $E, \psi$; $\vec{r}_E$ (Topic III DirAC / HOA) | Source arrival unit vector, 3D particle velocity phasor $\vec v_{\mathrm{p}}$ `(3,)` (Rule N7, distinct from $\vec u$), active/reactive intensity, energy density, and diffuseness $\psi=1-\|\bar{\vec I}_a\|_2/(c\bar E)\in[0,1]$; Gerzon energy vector $\vec r_E$ for HOA $\max\text{-}r_E$ decoding ([§14.4](14_spatial-wearable-arrays.md#sec-14-4)) |
| $\mathbf{A}, \mathbf{M}_{\mathrm{reg}}, \vec{p}_e, \vec{\phi}$; $\mathrm{IC}, \beta$ (Topic III BSM / binaural) | Wearable $Q$-direction manifold $\mathbf A$ `(M, Q)` (Rule N9), regularized normal matrix $\mathbf{M}_{\mathrm{reg}}=\mathbf{A}\mathbf{W}_\Omega\mathbf{A}^H+\varepsilon\mathbf{I}_M$, target-ear HRTF $\vec p_e$ `(Q,)`, and MagLS free-phase vector $\vec\phi$ fitting $\mathbf{A}^H\vec{w}_e\approx\vec{p}_e^*$ with Rule N6 ridge $\varepsilon$ ([§14.5](14_spatial-wearable-arrays.md#sec-14-5)–[§14.6](14_spatial-wearable-arrays.md#sec-14-6)); Interaural Coherence and reference-mic mix $\beta\in[0,1]$ ([§14.7](14_spatial-wearable-arrays.md#sec-14-7)) |
| $U_c, \gamma_{\mathrm{wind}}(f)$; $H_{\mathrm{occ}}(f)$; $\tau_{\mathrm{proc}}$ (Topic III wearables) | Corcos convective wind speed and spatial coherence ([§14.8](14_spatial-wearable-arrays.md#sec-14-8)); occluded in-ear-to-outer-mic self-voice transfer function ([§14.9](14_spatial-wearable-arrays.md#sec-14-9)); active hear-through processing latency ([§14.10](14_spatial-wearable-arrays.md#sec-14-10)) |

**(7) Modern Neural, Generative, and Full-Duplex LLM Front-Ends**

| Symbol | Meaning, Typical Code Shape, and Disambiguation Notes |
|---|---|
| $\tau\in[0,1]$, $\vec v_\theta(\vec x_\tau,\tau\mid\vec y)$ | Continuous diffusion / flow-matching time axis $\tau\in[0,1]$ and conditional velocity field (same shape as target feature) evolving prior $\vec x_0$ along $\mathrm d\vec x_\tau/\mathrm d\tau=\vec v_\theta$ toward clean speech $\vec x_1$; distinguish from TDOA $\tau_{ij}$ by context ([§7.6](07_wpe-dereverberation.md#sec-7-6), [§8.6](08_speech-separation.md#sec-8-6), Eq. (18-23)) |
| $\Delta_\ell$, $\mathbf h_\ell$ (Mamba SSM) | Input-dependent discretization step $\Delta_\ell>0$ and fixed-size recurrent hidden state $\mathbf h_\ell$ `(B, D_model, D_state)` at frame $\ell$ in Selective State-Space Models, enabling $O(1)$ per-frame streaming cache; subscript $\ell$ separates $\Delta_\ell$ from WPE prediction delay $\Delta$ ([§5.9](05_beamforming.md#sec-5-9), [§6.5.2](06_aec.md#sec-6-5-2)) |
| $\eta_{\mathrm{oa}}$ (Observation Addition floor) | Codec-preserving Observation Addition (OA) floor for full-duplex speech LLM front-ends (locally $\gamma_{\mathrm{oa}}$ in §6.5.2; typical `0.10–0.20`), mixing back linear residual via $\hat S_{\mathrm{oa}}=(1-\eta_{\mathrm{oa}})\hat S_{\mathrm{enh}}+\eta_{\mathrm{oa}}E$ or a gain floor to preserve plosive onsets and paralinguistics ([§6.5.2](06_aec.md#sec-6-5-2)) |
| $\vec e_s$ (speaker / target embedding) | Unit-norm target speaker voiceprint or conditioning cue embedding `(D_emb,)` ($\|\vec e_s\|_2=1$; locally $\vec e_{\mathrm{enroll}}$ in §6.5.3 and $\vec e$ in §15.2), driving FiLM modulation and cosine gating ([§6.5.3](06_aec.md#sec-6-5-3), [§15.2](15_target-extraction-diarization.md#sec-15-2)) |
| `[B, C, T, F]` & channel-order contract | Standard 4D multichannel neural tensor layout (batch $B \times$ channel $C \times$ frame $T \times$ bin $F$; real-only backends stack `[B, 2C, T, F]`); every module interface must declare physical mic ordering, `ref_mic`, and transpose mapping to single-clip NumPy `(C, F, T)` ([§5.9](05_beamforming.md#sec-5-9), [§10.4](10_engineering-practice.md#sec-10-4)) |
| $\mathbf D(\alpha,\beta,\gamma)$, $\mathbf D^{(l)}$, $d_{m',m}^{(l)}(\beta)$ | Block-diagonal Wigner-D rotation matrix $\operatorname{blkdiag}(\mathbf D^{(0)},\ldots,\mathbf D^{(N_{\mathrm{sh}})})$ and real orthogonal Wigner small-$d$ matrix on $\mathrm{SO}(3)$ (each order-$l$ block has size $(2l+1)\times(2l+1)$ with zero cross-order leakage), driving real-time HOA head-tracking rotation ([§14.3](14_spatial-wearable-arrays.md#sec-14-3), Eq. (18-24)) |

In the table above, "residual" phase $\psi$ is measured relative to beam look direction $\theta_0$. After steering a ULA toward $\theta_0$, a plane wave arriving from $\theta$ leaves an adjacent-element residual phase difference of:

$$\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0).$$

Both $d/\lambda$ and the sine difference are dimensionless, so $\psi$ is in radians. At $\theta=\theta_0$, $\psi=0$ and channels add in phase to form the mainlobe peak; off-axis shifts in $\psi$ govern beamwidth, null locations, and sidelobes (§5.2).

Under a 3D spherically isotropic diffuse noise field, the spatial coherence between mics $i$ and $j$ at frequency $f$ is:

$$\begin{gathered}
[\mathbf{\Gamma}]_{ij}=\operatorname{sinc}(2fd_{ij}/c),\\
\operatorname{sinc}(x)=\frac{\sin(\pi x)}{\pi x}.
\end{gathered}$$

Here $d_{ij}=\|\vec{r}_i-\vec{r}_j\|_2$ is the mic spacing, $f$ is frequency (Hz), and $c$ is sound speed, with continuous limit $[\mathbf{\Gamma}]_{ij}=1$ at $i=j$ or $f=0$. If noise arrives isotropically only within the 2D horizontal plane, the coherence switches to $J_0(2\pi fd_{ij}/c)$; never mix the two models (§5.1).

**Quick Symbol Verification Example**: Take an $M=6$-mic array with unit-modulus steering $|\vec{a}|=[1,\ldots,1]^\top$ and independent equal-power sensor noise. Under distortionless constraint $\vec{w}^H\vec{a}=1$, equal-weight DSB sets $\vec{w}=\vec{a}/M$, giving $\|\vec{w}\|_2^2=1/M$. Linear WNG is therefore $1/\|\vec{w}\|_2^2=6$, or $10\log_{10}6\approx 7.78\ \mathrm{dB}$. For diagonal covariance $\operatorname{diag}(4,1)$, eigenvalues are $4$ and $1$ with orthonormal eigenvectors $[1,0]^\top$ and $[0,1]^\top$, spanning principal axes of observation space rather than physical source directions directly.

<a name="sec-16-2"></a>

### 16.2 Glossary

Use the quick alphabetical and symbol lookup index first, then browse full definitions across seven domain modules below (these entries also drive interactive site popovers):

| Prefix / Group | Fast Term & Symbol Lookup (Domain Module in Parentheses) |
|---|---|
| **A – E** | `ACCDOA` (Localization), `AEC / AFE / AGC / AOP / DNSMOS` (Systems), `APA / AuxIVA / BSS / cACGMM / CI-SDR / CSS / DANSE / DER / DiCoW / EEND` (Enhancement & Separation), `BAN / BSM / CRLB / DSB / DirAC` (Beamforming), `BOM / CHiME / CNG / dBA / DTD / ERLE` (Systems), `CLEAN-SC / CMF / CSM / DAMAS` (Imaging), `COLA / dB / DNN / DRR` (Foundations/Room), `EKF` (Localization) |
| **F – L** | `FastMNMF / FDKF / FiLM / GEVD / LMS` (Enhancement & Separation), `FFT / FIR` (Foundations), `FOA / HOA / GEV / GSC / GSS / HPBW / IC / LCMV` (Beamforming), `GCC-PHAT / GDOP / HRTF / ILD / IPD / ITD / JPDA / LMB` (Localization), `HATS / I2S / IPNLMS / KWS` (Systems) |
| **M – R** | `MagLS / MPDR / MVDR / MWF / RTF` (Beamforming), `MEMS / MOS / NLP / OA / RES / OE / pAEC / PBFDAF / PDM / PESQ / PGA` (Systems), `MHT / MUSIC / OSPA / PHD` (Localization), `Mamba SSM / MINT / MNMF / NLMS / NMF / OT-CFM / PIT / RLS` (Enhancement & Separation), `NNLS / PSF` (Imaging), `OLA / OLSave / RIR` (Foundations/Room), `ORC-WER` (Systems) |
| **S – Z** | `sa-WER / SDR / SI-SDR / SRO / STOI / TCLw / TDM / WER / WPE / xrun` (Systems), `SDW-MWF / SLL / UCA / ULA / WDO / Wigner-D / WNG` (Beamforming), `SELD / SRP-PHAT / TBD / TDOA / UKF / VAD` (Localization), `sinc / SNR / STFT / WOLA` (Foundations), `SOT / TAC / TS-VAD / TSE / uPIT / WPD` (Enhancement & Separation), `barge-in` (Systems) |
| **Core Symbols** | $\vec a / \mathbf A$ (steering/manifold), $\mathbf C$ (LCMV constraints), $\mathbf D^{(l)}$ (Wigner-D), $\Delta_\ell / \mathbf h_\ell$ (Mamba SSM), $\vec e_s$ (speaker embedding), $\varepsilon_{\mathrm{dl}} / \alpha_{\mathrm{dl}} / \varepsilon_{\mathrm{nlms}} / \rho_{\mathrm{sro}} / \delta_{\mathrm{err}}$ (Rule N6), $\eta_{\mathrm{oa}}$ (OA floor), $\vec h_{\mathrm{rtf}}$ vs. $\mathrm{RTF}_{\mathrm{cpu}}$ (Rule N9), $\mathcal J$ vs. $J_n$ (Rule N8), $N_{\mathrm{sh}}$ (spherical order), $\sigma^2_{k,\ell} / \hat\lambda_d$ (Rule N4), $\tau / \vec v_\theta$ (flow matching), $\vec v_{\mathrm{p}}$ (particle velocity), $\odot / \diamond / \otimes$ (Rule N3) |

#### Signals and Mathematical Foundations

| Term | Definition |
|---|---|
| STFT (Short-Time Fourier Transform) | Slices a continuous waveform into overlapping windowed frames at fixed hop size and computes per-frame DFTs, forming a 2D complex time-frequency spectrum. Window length and hop balance frequency resolution, speech stationarity, and latency; under narrowband assumptions, time-domain convolution turns into per-bin multiplication (§2.5). |
| COLA (Constant Overlap-Add) | Requires shifted analysis-synthesis window products to sum to a flat nonzero constant across steady frames, $\sum_\ell w_{\mathrm{syn}}[n-\ell H]w_{\mathrm{ana}}[n-\ell H]=C$, ensuring uniform gain during unmodified reconstruction without per-sample division ([§0.2.4](00_math-foundations.md#sec-0-2-4), §2.5). |
| WOLA (Weighted Overlap-Add) | Applies matched windows (such as paired square-root Hann windows) at both STFT analysis and synthesis to suppress block-edge discontinuities and time aliasing after spectral edits ([§0.2.4](00_math-foundations.md#sec-0-2-4), §2.5). |
| OLA (Overlap-Add) | Block FFT linear convolution splitting input into non-overlapping $B$-sample blocks, zero-padding to $N\ge B+L_h-1$, multiplying in frequency, and adding overlapping $(L_h-1)$-sample tails ([E16-07](#e16-07)). |
| OLSave (Overlap-Save) | Block FFT linear convolution prepending $L_h-1$ past input samples to each block, performing circular convolution, and discarding the leading $L_h-1$ aliased outputs; abbreviated `OLSave` to avoid collision with Ordinary Least Squares `OLS` (§6.2, §16.3.4). |
| Snapshot | The $M$-dimensional column vector stacking all $M$ microphone complex spectra at one frequency bin and one frame—one spatial sample of the wavefield (§2.5). |
| Spatial Covariance Matrix $\mathbf{R}_{xx}, \hat{\mathbf{R}}_{xx}$ | Population second moment $\mathbf{R}_{xx}=\mathbb{E}[\vec{x}\vec{x}^H]$ and sample outer-product average $\hat{\mathbf{R}}_{xx}=\frac{1}{L}\sum_\ell \vec{x}_\ell\vec{x}_\ell^H$ (short $\mathbf{R},\hat{\mathbf{R}}$; noise $\mathbf{R}_{vv},\mathbf{R}_{nn}$). Without mean subtraction, $\hat{\mathbf{R}}_{xx}$ is an uncentered second moment matching centered covariance only when the sample mean is zero (Eqs. (2-6)–(2-7)). |
| Eigendecomposition and Subspaces | Factors a Hermitian matrix into real eigenvalues and orthonormal eigenvectors. Interpreting the top $K$ eigenvectors as a $K$-dimensional signal subspace requires full-rank source covariance, full-column-rank manifold, $K<M$, spatially white noise, uncorrelated signal and noise, and accurate manifold modeling; the remaining eigenvectors span the noise subspace (Fig. 6d, §4.6). |
| Overdetermined Linear System | A linear system with more equations than unknowns, whose independent constraints equal the coefficient matrix rank. Exact solutions exist when observations lie in the column space; otherwise least squares minimizes residual norm. Shared reference arrivals in TDOA create redundant equations that do not add independent geometric constraints (§4.4). |
| Hyperbolic Localization | In 2D, a non-degenerate range difference between two mics defines one branch of a hyperbola (one sheet of a hyperboloid in 3D). Intersecting independent baselines locates near-field sources, though collinear or endfire layouts can lose unique intersections (§4.4). |
| Rayleigh Resolution Limit | Conventional Delay-and-Sum mainlobe width scales as $\lambda/D$, limiting non-adaptive separation of closely spaced sources at small apertures or low frequencies (§2.6). |
| Super-Resolution | Subspace algorithms (MUSIC, ESPRIT) that resolve sources closer than the Rayleigh limit $\lambda/D$ given accurate manifolds, high SNR, adequate snapshots, and non-coherent sources (§4.6). |
| Beampattern | Angular response magnitude (or power gain) of a fixed beamformer to plane waves across arrival angles, revealing mainlobe width, sidelobe levels, and interference nulls (Fig. 7a). |
| Degrees of Freedom (DOF) | Independent adjustable parameters in an optimization. A narrowband $M$-mic beamformer has $M$ complex DOFs; each **linearly independent complex equality constraint** consumes 1 DOF, redundant constraints consume 0, and conflicting constraints leave an empty feasible set (§5.5). Difference coarrays expand virtual second-order lags without adding physical channels (§3.3). |
| FIR Filter (Finite Impulse Response) | Outputs a finite weighted sum of recent input samples. Its impulse response ends after $L$ taps, guaranteeing BIBO stability and easy linear phase—forming the backbone of wideband beamforming, AEC, and polyphase banks (§5.1, §6.1). |
| Tap | One multiply-accumulate coefficient of an FIR filter. A "128-tap filter" has 128 coefficients and polynomial order 127 in $z^{-1}$; watch for this off-by-one distinction in papers and code (§6.1). |
| Precedence Effect | When direct sound and short early reflections arrive from different angles, human localization is dominated by the earliest arrival without erasing reflection loudness or timbre. See [Chapter 1](01_problem-definition.md) (Wallach et al., 1949) and §2.4. |
| Method of Lagrange Multipliers | Analytic solver for equality-constrained optimization: fold constraints into a real-valued Lagrangian and set conjugate gradients to zero to derive closed-form MVDR and LCMV weights ([§0.4.2](00_math-foundations.md#sec-0-4-2), §5.3, §16.3.2). |
| GCC-PHAT Spectral Phase Weighting | Divides each nonzero cross-spectrum bin $G_{12}(f)$ by $|G_{12}(f)|$ (with a guard denominator), flattening spectral magnitude to keep pure phase differences. It equalizes **frequency-domain spectral shape** for one pair and does **not** whiten spatially correlated multichannel noise; see §4.2 and [Knapp & Carter, 1976](https://doi.org/10.1109/TASSP.1976.1162830). |
| Spatial Noise Whitening | Left-multiplies a multichannel observation by $\mathbf{W}$ such that $\mathbf{W}\mathbf{R}_{nn}\mathbf{W}^H=\mathbf{I}$ for positive definite $\mathbf{R}_{nn}$, while transforming steering vectors jointly to $\mathbf{W}\vec{a}$. Distinct from scalar per-bin PHAT weighting ([E16-04](#e16-04)). |
| sinc Function | Normalized convention $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$ throughout this book. 3D spherical diffuse coherence follows $\operatorname{sinc}(2fd/c)$, while 2D ring coherence follows $J_0(2\pi fd/c)$ (§5.1). Always verify the factor of $\pi$ against pure-math texts using $\sin x/x$. |
| SNR (Signal-to-Noise Ratio) | Ratio of target signal power to noise power, usually in dB via $10\log_{10}$; output minus reference input SNR gives array SNR gain. AEC also uses Signal-to-Echo Ratio (SER); always state reference taps and evaluation windows (§5.1, §6.1). |
| dB (Decibel) | Logarithmic ratio relative to a reference: $10\log_{10}$ for power/energy ratios and $20\log_{10}$ for pressure/voltage amplitudes. Both match only when power scales identically with squared amplitude across numerator and denominator ([§0.1.2](00_math-foundations.md#sec-0-1-2), §16.3.1). |
| FFT (Fast Fourier Transform) | Divide-and-conquer algorithm computing an $N$-point DFT in $O(N\log N)$ rather than $O(N^2)$; STFT applies FFTs across sliding windowed frames (§2.5). |
| DNN (Deep Neural Network) | Stacked linear layers and nonlinear activations trained on labeled or self-supervised audio. In array front-ends, DNNs predict time-frequency masks, DOA posteriors, or complex enhanced spectra (§4.7, §5.9). |
| Far Field | Regime where source distance greatly exceeds aperture ($r\gg D$, $r\gtrsim 2D^2/\lambda$), so wavefronts look planar and steering vectors carry equal amplitude with pure phase shifts (§2.2). |
| Near Field | Regime close to the array where spherical wavefront curvature and $1/r$ amplitude spread matter; steering depends on full 3D coordinates and enables acoustic distance bubbles (§2.2, §15.3). |

#### Room Acoustics

| Term | Definition |
|---|---|
| RIR (Room Impulse Response) | Complete time-domain response (direct sound, early reflections, late reverberation) from an impulse at a fixed source to a fixed mic under LTI acoustics; convolving dry speech with the RIR synthesizes mic audio (§2.4). |
| $T_{60}$ | Reverberation time (seconds) for steady-state room acoustic energy density to decay by $60\ \mathrm{dB}$ after source switch-off; depends on room volume, wall absorption, and frequency band. |
| Direct-to-Reverberant Ratio (DRR) | Energy ratio in dB between direct path and all reflections in an RIR; positive values mean direct sound dominates, negative values mean reverberation dominates. |
| $C_{50}$ (Speech Clarity Index) | Ratio in dB of RIR energy in the first $50\ \mathrm{ms}$ (direct plus useful early reflections) to energy after $50\ \mathrm{ms}$, commonly paired with spatial covariance eigenvalues for channel selection (§2.4, §17.3). |
| Critical Distance $d_c$ | Source-to-mic distance where direct and diffuse reverberant energies are equal ($\mathrm{DRR}=0\ \mathrm{dB}$). Sabine approximation gives $d_c\approx 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$, reducing to $0.057\sqrt{V/T_{60}}$ only for omnidirectional $Q_{\mathrm{dir}}=1$ (§2.4). |
| Image-Source Method | Geometric acoustics simulation replacing wall reflections with virtual mirror sources behind room boundaries (Allen & Berkley, 1979), powering shoebox simulation in `pyroomacoustics`. |
| Diffuse Noise Field | Ideal statistical field with equal uncorrelated acoustic energy arriving uniformly from all directions. Late room tails approximate 3D diffuse fields, whereas local microphone wind turbulence has very short spatial coherence and does not. |

#### Adaptive Filtering, Enhancement, and Separation

| Term | Definition |
|---|---|
| LMS (Least Mean Squares) | Simplest $O(L)$ stochastic-gradient adaptive filter; converges slowly on colored speech inputs and depends heavily on input power scaling ([§5.6](05_beamforming.md#sec-5-6), [§6.1](06_aec.md#sec-6-1)). |
| NLMS (Normalized LMS) | Normalizes the LMS step by instantaneous frame energy $\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}$ to stabilize convergence under fluctuating speech levels; core building block for AEC and GSC ([§5.6](05_beamforming.md#sec-5-6), [§6.1](06_aec.md#sec-6-1)). |
| RLS (Recursive Least Squares) | Uses forgetting factor $\lambda$ and recursive inverse correlation updates to whiten colored inputs, converging faster than NLMS at higher compute and numerical-care cost ([§6.6](06_aec.md#sec-6-6)). |
| FDKF (Frequency-Domain Kalman Filter) | State-space formulation of partitioned frequency-domain adaptive filtering that adapts per-bin step sizes naturally for double-talk robustness and fast path-change tracking ([§6.6](06_aec.md#sec-6-6)). |
| APA (Affine Projection Algorithm) | Projects updates onto the affine subspace of the $K$ most recent input vectors (distinct from PBFDAF partition count $P$), accelerating convergence on colored speech over single-step NLMS ([§6.6](06_aec.md#sec-6-6)). |
| WPD (Weighted Power Minimization Distortionless Response) | Unified convolutional beamformer combining multichannel WPE prediction and distortionless spatial filtering in one quadratic objective; equivalent to MIMO-WPE cascaded with weighted MPDR under fixed steering and shared variance weights ([§7.6](07_wpe-dereverberation.md#sec-7-6), [E07-07](07_wpe-dereverberation.md#e07-07)). |
| MINT (Multiple-Input/Output Inverse Theorem) | Single-mic room paths typically have non-minimum-phase zeros outside the unit circle and resist stable inversion. Writing $M$ FIR room paths as polynomials in $q=z^{-1}$, if they share **no common complex root** (including $q=0$), finite causal FIR inverse filters recover an exact impulse (or delayed impulse when sharing $q=0$). Near-common zeros amplify noise, mitigated by $\varepsilon_{\mathrm{MINT}}$ ([§7.6](07_wpe-dereverberation.md#sec-7-6), [E07-16](07_wpe-dereverberation.md#e07-16)). |
| Musical Noise | Random isolated narrowband tonal artifacts—sounding like metallic chirps or water droplets—left by spectral subtraction or aggressive real masks when noise PSD estimates fluctuate (§5.7). |
| BSS (Blind Source Separation) | Recovers independent sources from multichannel mixtures with unknown mixing paths and minimal priors, covering ICA, IVA, AuxIVA, ILRMA, and MNMF ([§8.1](08_speech-separation.md#sec-8-1)–[§8.3](08_speech-separation.md#sec-8-3)). |
| ICA (Independent Component Analysis) | Exploits non-Gaussian statistical independence to estimate per-bin unmixing $\mathbf{W}_f$; solving bins independently leaves cross-frequency permutation ambiguity requiring alignment (§8.3). |
| IVA (Independent Vector Analysis) | Couples all frequency components of each source into one spherical multivariate prior to resolve cross-frequency permutation ambiguity directly during optimization (§8.3). |
| NMF (Non-Negative Matrix Factorization) | Approximates a non-negative magnitude or power spectrogram as low-rank spectral dictionary $\mathbf T_n$ times activations $\mathbf H_n$; single-channel NMF carries no spatial phase ([§8.3](08_speech-separation.md#sec-8-3)). |
| AuxIVA | Step-size-free Majorization–Minimization solver for IVA; separated spectra still require projection back to restore physical scale at the reference mic ([§8.3](08_speech-separation.md#sec-8-3)). |
| ILRMA (Independent Low-Rank Matrix Analysis) | Unifies determined linear unmixing (AuxIVA) and per-source NMF low-rank spectral models under one negative log-likelihood objective ([§8.3](08_speech-separation.md#sec-8-3)). |
| MNMF (Multichannel NMF) | Models each source with an NMF spectrogram and a full-rank spatial covariance matrix, reconstructing source images via Wiener filtering; writing an underdetermined model does not guarantee finite-sample identifiability ([§8.3](08_speech-separation.md#sec-8-3)). |
| FastMNMF | Constrains all source spatial covariances at each bin to be jointly diagonalized by one nonsingular transform, replacing heavy matrix inversions with scalar divisions. Optimizing the diagonalizer must retain the log-determinant Jacobian term ([§8.3](08_speech-separation.md#sec-8-3), E08-18–E08-19). |
| cACGMM | Complex Angular Central Gaussian Mixture Model: strips frame loudness by normalizing each multichannel snapshot to unit norm, then clusters spatial direction fingerprints via EM to output soft TF masks; normalization discards absolute SPL scale ([§8.4.2](08_speech-separation.md#sec-8-4-2)). |
| CSS (Continuous Speech Separation) | Slides overlapping processing chunks over long audio, aligns output slot permutations $\pi$ across adjacent chunks, and stitches continuous streams while tracking identity, scale, and phase ([§8.6](08_speech-separation.md#sec-8-6)). |
| TSE (Target Speaker Extraction) | Extracts only one specified speaker from overlapping audio conditioned on a voiceprint, spatial bearing/distance, or lip video ([§8.6](08_speech-separation.md#sec-8-6), [Topic IV §15.1](15_target-extraction-diarization.md#sec-15-1)). |
| FiLM (Feature-wise Linear Modulation) | Maps a target conditioning embedding into per-channel affine scale $\vec{\gamma}$ and shift $\vec{\beta}$, injecting priors into a backbone via $\vec{\gamma}\odot\mathbf H+\vec{\beta}$ ([Topic IV §15.2](15_target-extraction-diarization.md#sec-15-2)). |
| TAC (Transform-Average-Concatenate) | Permutation-symmetric cross-channel block for variable-mic arrays: transforms each channel with shared weights, pools a permutation-invariant mean, and concatenates back for permutation-equivariant outputs; zero-padded batches require valid-channel masks ([§17.3](17_appendix-guide.md#sec-17-3), [E17-09](17_appendix-guide.md#e17-09)). |
| PIT / uPIT (Permutation / Utterance-Level Permutation Invariant Training) | Trains supervised separators by picking the output-to-target permutation $\pi$ with minimum loss; utterance-level uPIT locks one permutation across all frames of an utterance to stop frame swapping, but still requires an energy-floor loss on silent slots to prevent SI-SDR divergence (§8.1, [§8.6](08_speech-separation.md#sec-8-6), [§15.2](15_target-extraction-diarization.md#sec-15-2)). |
| OT-CFM (Optimal Transport Conditional Flow Matching) | Builds straight probability paths $\vec x_\tau=(1-\tau)\vec x_0+\tau\vec x_1$ between prior noise $\vec x_0$ and clean speech $\vec x_1$, training $\vec v_\theta(\vec x_\tau,\tau\mid\vec y)$ to regress constant velocity $\vec x_1-\vec x_0$ for few-step ($1$–$5$ NFE) Euler sampling ([§7.6](07_wpe-dereverberation.md#sec-7-6), [§8.6](08_speech-separation.md#sec-8-6), Eq. (18-23)). |
| Mamba SSM (Selective State-Space Model) | Modulates continuous linear state dynamics via input-dependent step sizes $\Delta_\ell$, capturing long-range spatio-spectral context in $O(T)$ compute with fixed $O(1)$ per-frame hidden cache $\mathbf h_\ell$ for low-latency streaming beamformers and hybrid AEC ([§5.9](05_beamforming.md#sec-5-9), [§6.5.2](06_aec.md#sec-6-5-2)). |
| CI-SDR (Convolutive-Invariant SDR) | Generalizes scalar SI-SDR projection to a short causal FIR Toeplitz subspace, tolerating benign fractional delays and mild spectral tilt while penalizing true crosstalk and artifacts ([§8.5](08_speech-separation.md#sec-8-5)). |
| DANSE | Distributed Adaptive Node-Specific Signal Estimation: nodes broadcast low-dimensional linearly compressed signals to neighbors and update receive weights $\vec{h}_u$. Algorithmic update asynchrony and hardware crystal SRO are separate effects requiring distinct handling ([Topic II](13_distributed-enhancement.md)). |
| GEVD (Generalized Eigenvalue Decomposition) | Jointly diagonalizes mixture and noise covariances in the whitened noise metric. GEVD-MWF uses dominant generalized eigenvectors for low-rank target covariance estimation—distinct from the max-SNR GEV beamformer ([Topic II §13.12](13_distributed-enhancement.md#sec-13-12)). |
| Speaker Diarization | Answers "who spoke when" over long recordings; hard single-label clustering faces a strict theoretical error floor during overlapping speech ([Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)). |
| DER (Diarization Error Rate) | Sum of missed speech, false-alarm, and speaker-confusion durations divided by total reference speech duration (strictly positive); valid DER can exceed $100\%$ under high false alarms ([Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)). |
| EEND (End-to-End Neural Diarization) | Frames diarization (including EEND-EDA attractors) as multi-label per-frame binary classification, directly overcoming the single-label overlap floor ([Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)). |
| TS-VAD (Target-Speaker VAD) | Outputs simultaneous per-frame overlap activity posteriors for enrolled speakers from voiceprints and spatio-spectral cues, often feeding meeting GSS beamformers ([Topic IV §15.5](15_target-extraction-diarization.md#sec-15-5)). |
| SOT (Serialized Output Training) | Decodes overlapping talkers sequentially inside one end-to-end ASR token stream using speaker-change tokens, skipping explicit multichannel audio separation ([Topic IV §15.7](15_target-extraction-diarization.md#sec-15-7)). |
| DiCoW (Diarization-Conditioned Whisper) | Injects frame-level diarization activity masks into Whisper encoder features for target-conditioned multi-talker ASR ([Topic IV §15.7](15_target-extraction-diarization.md#sec-15-7)). |

#### Beamforming and Array Metrics

| Term | Definition |
|---|---|
| Steering Vector $\vec{a}(\theta)$ | Complex transfer-response column vector across mics relative to the reference point at a given frequency and source angle (or 3D point). Free-field far-field vectors hold pure phase shifts; near-field or baffled hardware manifolds carry both amplitude and phase differences (§2.3). |
| ULA (Uniform Linear Array) | Microphones spaced equally along one line; algebraically simple, with cone-of-confusion symmetry around the axis and degraded angular resolution near endfire ([§3.1](03_array-geometry.md#sec-3-1)). |
| UCA (Uniform Circular Array) | Microphones spaced equally on a circle, giving nearly uniform $360^\circ$ azimuthal coverage suited to smart speakers and conference pucks ([§3.2](03_array-geometry.md#sec-3-2)). |
| Steering | Compensating inter-channel propagation delays or phase shifts according to a candidate steering vector so the mainlobe points toward a chosen direction. |
| Mainlobe and Sidelobe | The central high-gain lobe centered on the look direction versus secondary off-axis peaks; spatial tapering widens the mainlobe to lower sidelobes (Fig. 7a, §5.2). |
| Spatial Null | A deep response notch in the beampattern aimed by adaptive beamformers (MVDR, LCMV) toward directional interferers to cancel their power (Fig. 7a, §5.3). |
| Grating Lobe | Spatial aliasing replica equal in height to the mainlobe when element spacing violates spatial Nyquist at high frequency or large steering angles, making true and aliased angles indistinguishable (§2.6, Fig. 7b). |
| White Noise Gain (WNG) | Ratio of output SNR to single-mic input SNR under spatially uncorrelated equal-power white noise. Under $\vec{w}^H\vec{a}=1$ and unit-modulus steering, equal-weight DSB attains the maximum $10\log_{10}M\ \mathrm{dB}$ (§2.6). |
| Directivity Index (DI) | Ratio in dB of beamformer power gain at look direction to mean power gain in an isotropic diffuse field; always specify 3D spherical vs. 2D horizontal integration (§2.6). |
| HPBW (Half-Power Beamwidth) | Angular span between the two $-3\ \mathrm{dB}$ points flanking the mainlobe peak; report "unclosed" if either side stays above $-3\ \mathrm{dB}$ across the scan range (§2.6, §5.2). |
| SLL (Side-Lobe Level) | Height in dB of the highest secondary local peak relative to the mainlobe peak; report "no sidelobes" if no local secondary peak exists (§2.6, §5.2). |
| CRLB / CRB (Cramér–Rao Lower Bound) | Theoretical variance floor for any unbiased parameter estimator under a specified likelihood model and regularity assumptions. Changing noise models, nuisance parameters, or allowing biased estimators alters the bound ([§2.6.6](02_basics-signal-model.md#sec-2-6-6), [§4.8.2](04_doa-estimation.md#sec-4-8-2)). |
| DSB (Delay-and-Sum Beamformer) | Data-independent spatial filter aligning channels to the target angle and summing with equal or tapered weights. Maximizes WNG and robustness to mismatch, but has wide mainlobes and cannot place adaptive nulls ([§5.2](05_beamforming.md#sec-5-2)). |
| MVDR (Minimum Variance Distortionless Response) | Adaptive beamformer minimizing output noise (or interference-plus-noise) variance subject to $\vec{w}^H\vec{a}=1$; reverberant rooms often replace free-field steering with target early RTFs (§5.3). |
| MPDR (Minimum Power Distortionless Response) | Minimizes total observation power $\vec{w}^H\mathbf{R}_{xx}\vec{w}$ subject to $\vec{w}^H\vec{a}=1$. Matches MVDR for an exact rank-1 target uncorrelated with $\mathbf R_{nn}\succ\mathbf 0$, yet suffers target self-cancellation under steering mismatch unless diagonally loaded ([§5.3](05_beamforming.md#sec-5-3), [E05-08](05_beamforming.md#e05-08)). |
| LCMV (Linearly Constrained Minimum Variance) | Minimizes output noise variance under multiple linear constraints $\mathbf C^H\vec w=\vec f$ (target distortionless plus explicit nulls); note conjugation $f_k=g_k^*$ and 1 DOF per independent constraint ([§5.5](05_beamforming.md#sec-5-5), [§16.3.2](#sec-16-3-2)). |
| GSC (Generalized Sidelobe Canceller) | Splits linearly constrained beamforming into a fixed quiescent distortionless branch and an unconstrained adaptive sidelobe-cancelling branch behind blocking matrix $\mathbf B$ ($\mathbf B^H\vec a(\theta_0)=\vec 0$); requires target-leakage gating under mismatch ([§5.6](05_beamforming.md#sec-5-6)). |
| MWF (Multichannel Wiener Filter) | Minimizes MSE between output and target speech image $s_r=\vec{e}_r^H\vec{s}$ at reference mic $r$; for a rank-1 point source, decomposes into distortionless MVDR plus a single-channel Wiener post-filter ([§5.5.1](05_beamforming.md#sec-5-5-1)). |
| SDW-MWF (Speech Distortion Weighted MWF) | Adds parameter $\mu_{\mathrm{SDW}}>0$ (Eq. (5-13)) to trade noise suppression against speech distortion; strictly positive definite $\mathbf R_{nn}$ ensures weights vanish as $\mu\to\infty$ ([§5.5.1](05_beamforming.md#sec-5-5-1), [E05-11](05_beamforming.md#e05-11), [E16-08](#e16-08)). |
| Relative Transfer Function (RTF) | Complex ratio of each microphone's target acoustic transfer function to the reference microphone's transfer function; captures direct path plus early reflections better than free-field plane waves (§5.3, §5.9). |
| Diagonal Loading | Adds a positive diagonal term before inverting a covariance matrix to reduce condition number and boost mismatch robustness. Rule N6 separates absolute loading $\mathbf{R}+\varepsilon\mathbf{I}$ from scale-invariant relative loading $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ where $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$ (§5.3, §16.3.3). |
| Coherent Sources | Sources whose per-bin signals are fixed complex multiples of one another (e.g., direct sound plus strong specular reflection), making source covariance rank-deficient and breaking standard MUSIC unless spatial smoothing applies on a shift-invariant array (§4.6). |
| Spatial Smoothing | In Ch. 4, averages second-order subarray covariances along a ULA to decorrelate coherent sources at the cost of aperture (amplitude-squared units). In Ch. 3, coarray spatial smoothing builds outer products of virtual lags (fourth-power amplitude units); do not conflate the two ([§4.6](04_doa-estimation.md#sec-4-6), [§3.3](03_array-geometry.md#sec-3-3)). |
| Difference Coarray | Set of all signed pairwise coordinate differences between physical mics. For uncorrelated stationary sources and matched gains, reshaping second-order correlations builds a longer virtual ULA covariance without doubling physical aperture (§3.3). |
| GEV Beamformer | Maximizes the generalized Rayleigh quotient (output SNR) via the principal generalized eigenvector of $(\mathbf R_{ss},\mathbf R_{nn})$, usually paired with Blind Analytic Normalization (BAN) behind neural masks (§5.9). |
| BAN (Blind Analytic Normalization) | Real scalar post-filter behind GEV beamforming that removes arbitrary eigenvector scale and restores array RMS magnitude gain; it fixes amplitude only, leaving cross-frequency phase jumps unhandled ([§5.9](05_beamforming.md#sec-5-9), Fig. 68). |
| GSS (Guided Source Separation) | Meeting separation framework (§8.4) using diarization activity bounds to guide cACGMM components, resolve cross-bin permutations, and compute mask-weighted target/interference covariances. Frame-level simplification in [Topic IV §15.5](15_target-extraction-diarization.md#sec-15-5) multiplies TS-VAD posteriors under conditional independence into exclusive target weights $m_{c,\ell}^{\mathrm{tar}}$. |
| WDO (W-Disjoint Orthogonality) | Assumes at most one speech source dominates each narrow STFT time-frequency bin—a condition strictly stronger than inner-product orthogonality (e.g., $[1,1]$ and $[1,-1]$ are orthogonal yet share support). Heavy reverb and dense overlap weaken WDO; see §8.6 and [Yılmaz & Rickard, 2004](https://doi.org/10.1109/TSP.2004.828896). |
| FOA / HOA (First- and Higher-Order Ambisonics) | Expands local 3D sound fields in spherical harmonics: FOA carries omnidirectional $W$ and three dipoles $X,Y,Z$ (ACN order `[W,Y,Z,X]`); HOA extends to order $N_{\mathrm{sh}}$ with $(N_{\mathrm{sh}}+1)^2$ channels (short $N$ in Ch. 5 & 14; $L$ loudspeakers) for sharper spatial resolution ([§5.8](05_beamforming.md#sec-5-8), [Topic III §14.2](14_spatial-wearable-arrays.md#sec-14-2)). |
| Wigner-D Matrix | Block-diagonal unitary/orthogonal matrix $\mathbf D(\alpha,\beta,\gamma)=\operatorname{blkdiag}(\mathbf D^{(0)},\ldots,\mathbf D^{(N_{\mathrm{sh}})})$ rotating spherical-harmonic coefficients under $\mathrm{SO}(3)$ without cross-order mixing, powering real-time HOA head-tracking rendering ([§14.3](14_spatial-wearable-arrays.md#sec-14-3), Eq. (18-24)). |
| DirAC (Directional Audio Coding) | Splits FOA sound fields per bin into directional and diffuse components by estimating active intensity, energy density, DOA, and diffuseness $\psi\in[0,1]$ from pressure and particle velocity ([Topic III §14.4](14_spatial-wearable-arrays.md#sec-14-4)). |
| BSM (Binaural Signal Matching) | Fits complex weights of an irregular wearable array (e.g., smart glasses) directly to target-ear HRTFs via $\mathbf A^H\vec w_e\approx\vec p_e^*$ ([Topic III §14.5](14_spatial-wearable-arrays.md#sec-14-5)). |
| MagLS (Magnitude Least-Squares) | Relaxes high-frequency absolute phase matching via alternating projections to eliminate severe BSM magnitude notches when wearable spacing wraps spatial phase ([Topic III §14.6](14_spatial-wearable-arrays.md#sec-14-6)). |
| IC (Interaural Coherence) | Normalized cross-correlation magnitude between left and right binaural background outputs; binaural MVDR pushes $\mathrm{IC}\to 1$ causing in-head collapse unless partially mixed with reference mics via $\beta$ ([Topic III §14.7](14_spatial-wearable-arrays.md#sec-14-7)). |
| Acoustic Distance Bubble | Second-order spatial difference filter inside $r_F=2D^2/\lambda$ exploiting spherical wavefront curvature to null far-field sources along the same azimuth while passing near-field speech; micro-apertures face $\mathrm{WNG}\propto d^4$ low-frequency collapse ([Topic IV §15.3](15_target-extraction-diarization.md#sec-15-3)). |

#### Acoustic Imaging and Spatial Analysis

| Term | Definition |
|---|---|
| CSM (Cross-Spectral Matrix) | Hermitian matrix $\hat{\mathbf{R}}$ averaging multichannel outer products in a fixed frequency band for acoustic imaging. Diagonal Removal (DR) suppresses uncorrelated wind/self-noise yet can break positive semidefiniteness ([§12.3](12_acoustic-imaging.md#sec-12-3)). |
| PSF (Point Spread Function) | Spatial power-response matrix $P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$ of a fixed scan beamformer to a unit point source across all grid nodes, governing dirty-map blur and sidelobe leakage ([§12.4](12_acoustic-imaging.md#sec-12-4)). |
| DAMAS (Deconvolution Approach for the Mapping of Acoustic Sources) | Solves non-negative linear system $\mathbf{P}\vec{q}\approx\vec{b}$ ($\vec{q}\ge\vec{0}$) via projected Gauss–Seidel iterations to strip PSF sidelobes and recover uncorrelated source powers ([§12.5](12_acoustic-imaging.md#sec-12-5)). |
| CLEAN-SC (CLEAN Based on Spatial Source Coherence) | Iteratively peels dominant peaks and their **measured spatially coherent sidelobes** directly from the CSM rather than an ideal free-field PSF, tolerating moderate manifold mismatch while still limited by resolution and coherent source pairs ([§12.8](12_acoustic-imaging.md#sec-12-8)). |
| CMF (Covariance Matrix Fitting) | Skips dirty-map projection to minimize $\|\hat{\mathbf{R}}-\mathbf{A}\operatorname{diag}(\vec{q})\mathbf{A}^H\|_F^2$ over $\vec{q}\ge\vec{0}$, rewritten via Khatri–Rao dictionary as $\|\operatorname{vec}(\hat{\mathbf{R}})-(\mathbf{A}^*\diamond\mathbf{A})\vec{q}\|_2^2$ ([§12.7](12_acoustic-imaging.md#sec-12-7)). |
| NNLS (Non-Negative Least Squares) | Convex quadratic problem minimizing $\|\mathbf{H}\vec{q}-\vec{y}\|_2^2$ subject to $\vec{q}\ge\vec{0}$, characterized by KKT complementary slackness; foundational to DAMAS, CMF, and spectral decompositions ([§18.4.2](18_appendix-advanced-math.md#sec-18-4-2), [§12.5](12_acoustic-imaging.md#sec-12-5)). |

#### Localization and Tracking

| Term | Definition |
|---|---|
| TDOA (Time Difference of Arrival) | Signed arrival-time difference $\tau_{ij}=t_i-t_j$ of a wavefront between mics $i$ and $j$, serving as the core observable for far-field DOA and near-field hyperbolic localization (§2.1). |
| DOA (Direction of Arrival) | Incoming wave angle relative to the array frame (1D azimuth or 2D azimuth-elevation). Compact consumer arrays see TDOAs of tens to hundreds of microseconds, mapped to angles via spacing and sound speed under far-field assumptions (§4.1, §4.4). |
| IPD (Inter-channel Phase Difference) | Phase difference $\angle(X_i X_j^*)$ between two mics at one TF bin, typically fed as $(\cos\mathrm{IPD}, \sin\mathrm{IPD})$ into neural separators, TS-VAD, or VarArray front-ends to avoid wrap jumps (§4.2, §8.6, §15.5). |
| ITD (Interaural Time Difference) | Left minus right ear arrival time ($t_{\mathrm{L}}-t_{\mathrm{R}}$, positive for right-side sources); low frequencies supply fine-structure ITD while high frequencies supply envelope ITD ([Ch. 1 §1.2](01_problem-definition.md#sec-1-2)). |
| ILD (Interaural Level Difference) | Right minus left ear sound level ($L_{\mathrm{R}}-L_{\mathrm{L}}$, positive for right-side sources); driven mainly by high-frequency head shadowing, plus $1/r^2$ spread for close near-field sources ([Ch. 1 §1.2](01_problem-definition.md#sec-1-2)). |
| HRTF (Head-Related Transfer Function) | Direction-dependent filtering of incoming sound by the head, pinnae, and torso; pinna spectral notches provide critical cues for elevation and front-back disambiguation ([Ch. 1](01_problem-definition.md)). |
| Cocktail Party Effect | Human auditory ability to focus on one talker amid overlapping voices and noise; machine counterparts span directional beamforming, BSS, and TSE ([Ch. 1](01_problem-definition.md), §8.1). |
| GCC-PHAT | Phase-Transform-weighted Generalized Cross-Correlation: normalizes nonzero cross-spectrum bins to unit magnitude before inverse FFT peak search within physical delay limits. Heavy reverb, low SNR, strong harmonics, or zero bins can create competing peaks (§4.2, [E16-12](#e16-12)). |
| SRP-PHAT (Steered-Response Power PHAT) | Sums pairwise GCC-PHAT scores across a candidate bearing or 3D spatial grid to pick the global energy peak—a robust baseline localizer (§4.3). |
| Capon (Minimum Variance Spatial Spectrum) | High-resolution spatial spectrum $1/(\vec a^H\hat{\mathbf R}^{-1}\vec a)$ requiring no prior source count, provided the covariance is invertible or diagonally loaded (§4.5). |
| MUSIC (Multiple Signal Classification) | Super-resolution localizer forming sharp pseudospectrum peaks where steering vectors lie orthogonal to the noise subspace; requires known $K<M$, full-rank source covariance, and accurate manifolds (§4.6). |
| ESPRIT (Estimation of Signal Parameters via Rotational Invariance Techniques) | Extracts DOAs algebraically from eigenvalues of rotational operator $\boldsymbol\Psi$ linking two shift-invariant subarrays without grid search, trading generality for strict geometry symmetry (§4.6). |
| SELD (Sound Event Localization and Detection) | Jointly predicts active acoustic event classes and their 3D directions/distances (core DCASE benchmark, §17.2). |
| ACCDOA (Activity-Coupled Cartesian DOA) | Encodes class activity probability as the Euclidean norm of a 3D Cartesian direction vector, unifying SELD detection and localization into one regression head (§4.7, §17.2). |
| GDOP (Geometric Dilution of Precision) | Amplification factor converting timing jitter into position or bearing error; small apertures, near-collinear baselines, and endfire look directions inflate GDOP sharply (§4.4). |
| VAD (Voice Activity Detection) | Classifies speech presence frame by frame to gate DOA outputs and control target/noise covariance updates. |
| Time-Frequency Mask | Per-bin gain or posterior weight on the STFT grid. Real masks in $[0,1]$ weight covariance outer products or filter magnitudes directly; complex masks also modify phase. Always state range and target signal (§5.9, §8.1, §8.4). |
| Innovation | Measurement residual $\vec{\nu}_t$ (actual minus predicted observation) in Kalman filtering, carrying new information scaled by the Kalman gain to update the state (§9.2). |
| EKF (Extended Kalman Filter) | Linearizes nonlinear state or observation models via first-order Jacobians around the current estimate; strong nonlinearities introduce truncation bias (§9.2). |
| UKF (Unscented Kalman Filter) | Propagates deterministic Sigma points directly through nonlinear transforms to recover mean and covariance with lower truncation error than EKF, while still requiring positive definite covariances (§9.2). |
| JPDA (Joint Probabilistic Data Association) | Updates a fixed number of nearby tracks via marginal posterior weights over valid measurement-to-track associations under clutter (§9.3). |
| MHT (Multiple Hypothesis Tracking) | Maintains and prunes multi-frame association hypothesis trees, deferring hard decisions until future frames resolve crossings and clutter (§9.3). |
| LMB (Labeled Multi-Bernoulli Filter) | Random Finite Set filter maintaining per-target identity labels, existence probabilities, and spatial densities to output continuous labeled tracks natively (§9.3). |
| TBD (Track-Before-Detect) | Bypasses hard frame-level thresholding by accumulating weak spatial-spectrum likelihoods across frames in low-SNR scenes (§9.3). |
| Cone of Confusion | Rotational ambiguity around a 1D linear array axis where all angles sharing the same axial cosine yield identical delays—distinct from a 2D planar array's top-bottom normal mirror ambiguity (§3.1). |
| Resampling (Particle Filter) | When effective sample size $N_{\mathrm{eff}}$ drops too low, draws a fresh particle set with replacement proportional to normalized weights and resets weights to $1/N_p$; stochastic sampling rather than hard thresholding ([§9.2.3](09_source-tracking.md#sec-9-2-3)). |
| PHD (Probability Hypothesis Density) Filter | Propagates the first-order intensity density $D(\vec x)$ of a Random Finite Set; integrating $D(\vec x)$ over a region gives the expected target count inside it. Local peak count need not equal exact target count (§9.3). |
| OSPA (Optimal Subpattern Assignment) | Unified multi-target tracking metric penalizing both localization angle/position error and cardinality error (missed or false targets) on one scale (§9.3.3, §10.5). |

#### Systems and Hardware

| Term | Definition |
|---|---|
| AEC (Acoustic Echo Cancellation) | Uses the known loudspeaker playback reference $x[n]$ to adaptively identify the acoustic echo path and subtract estimated echo $\hat{y}[n]$ from microphone capture $d[n]$ (§6.1). |
| DTD (Double-Talk Detection) | Detects simultaneous far-end playback and near-end speech to freeze or throttle linear AEC adaptation before near-end speech corrupts filter weights ([§6.4](06_aec.md#sec-6-4)). |
| ERLE (Echo Return Loss Enhancement) | Pure-echo power attenuation in dB within one evaluation window, normally measured during far-end single-talk. Never report total-signal power ratio as ERLE during double-talk unless pure echo is separated ([§6.9](06_aec.md#sec-6-9)). |
| WPE (Weighted Prediction Error) | Linearly predicts and subtracts late reverberation tails in the STFT domain from frames beyond prediction delay $\Delta$, alternating with early-speech variance updates $\sigma^2_{k,\ell}$ (§7.1). |
| SI-SDR (Scale-Invariant SDR) | Projects an estimate orthogonally onto dry reference speech via one scalar before computing signal-to-residual dB ratio; invariant to global gain, yet sensitive to time shifts and linear filtering (§8.5, §10.5). |
| STOI (Short-Time Objective Intelligibility) | Measures octave-band envelope correlation between clean and processed speech over $384\ \mathrm{ms}$ windows as a $[0,1]$ intelligibility proxy (§10.5). |
| PESQ (Perceptual Evaluation of Speech Quality) | Intrusive ITU-T P.862 perceptual quality proxy (succeeded by P.863 POLQA); an objective predictor, never a substitute for human listening scores (§10.5). |
| WER (Word Error Rate) | Sum of ASR word substitutions, deletions, and insertions divided by total reference words—the primary end-to-end task metric for far-field speech recognition (§10.5). |
| cpWER (Concatenated Minimum-Permutation WER) | Concatenates each speaker's utterances into one stream and minimizes WER over all speaker permutations, testing accuracy and cross-utterance attribution jointly (§10.5, §15.7). |
| tcpWER (Time-Constrained Minimum-Permutation WER) | Adds a timestamp overlap collar to cpWER to block cross-session word matching across long recordings; core CHiME-8 metric (§10.5, §15.7). |
| ORC-WER (Optimal Reference Combination WER) | Finds the minimum-WER assignment of known reference utterances to output streams, isolating pure content separation without penalizing cross-utterance slot swaps (§11.2, §15.7). |
| sa-WER (Speaker-Attributed WER) | Scores transcripts directly against fixed known speaker IDs without permutation search, suited to enrolled target-extraction systems (§15.7). |
| SDR / SIR / SAR (BSS Eval Metrics) | BSS Eval signal-to-distortion, interference, and artifact decomposition; classic `bss_eval_sources` permits short FIR reference alignment, so state library version and keep distinct from SI-SDR (§10.5). |
| SRO (Sampling Rate Offset) | Relative clock rate mismatch $\rho_{\mathrm{sro}}=(f_d-f_s)/f_s$ (ppm, Rule N6) across independent crystals, causing linearly growing delay drift and phase rotation that breaks coherence and nulls unless corrected by shared clocks or ASRC (§10.2, §13.15). |
| PGA (Programmable Gain Amplifier) | Analog pre-amplification stage between a microphone and ADC lifting millivolt signals into ADC dynamic range. Excess gain causes irreversible ADC clipping harmonics, and all array channels must lock identical PGA settings to preserve amplitude/phase calibration ([§10.2](10_engineering-practice.md#sec-10-2), [Appendix B §17.4](17_appendix-guide.md#sec-17-4)). |
| xrun (Buffer Overrun / Underrun) | Real-time audio driver glitch covering capture overrun (DMA overwrites unread frames) and playback underrun (DAC starves and inserts zeros). Either event shifts capture-to-reference lag abruptly by one block, triggering sudden AEC divergence and clicks ([§10.2.1](10_engineering-practice.md#sec-10-2-1), [Appendix B §17.4](17_appendix-guide.md#sec-17-4)). |
| AGC (Automatic Gain Control) | Dynamically adjusts output gain during speech activity to steady loudness and prevent clipping; requires silence-floor gating and should not precede linear LTI stages such as AEC or beamforming ([§10.1](10_engineering-practice.md#sec-10-1), [§10.3.4](10_engineering-practice.md#sec-10-3-4)). |
| Q1.15 (16-bit Signed Fixed-Point) | Embedded DSP format with 1 sign bit and 15 fractional bits representing $x=X/2^{15}\in[-1,\,1-2^{-15}]$ for $X\in[-32768,32767]$. Products hold 30 fractional bits requiring wide accumulators, rounding/saturation, and underflow guards ([§10.4.1](10_engineering-practice.md#sec-10-4-1), [E10-05](10_engineering-practice.md#e10-05)). |
| MEMS Microphone | Micro-Electro-Mechanical Systems silicon-diaphragm microphone offering compact packaging and tight reflow-solder consistency across consumer and automotive arrays. |
| PDM (Pulse Density Modulation) | Oversampled ($1$–$3.072\ \mathrm{MHz}$) 1-bit digital microphone stream decimated on-chip via CIC and half-band filters to PCM; one data line multiplexes two mics via rising/falling clock edges (§10.2). |
| I2S (Inter-IC Sound) | Two-channel synchronous serial PCM bus using bit clock, word-select clock, and data line; larger arrays use multi-data-line I2S or TDM (§10.2). |
| TDM (Time-Division Multiplexing) | Synchronous serial bus packing multiple PCM mic channels (e.g., 4/8/16 slots) inside one frame sync cycle under a shared master clock (§10.2). |
| dBA | A-weighted sound pressure level applying the IEC filter that attenuates low frequencies to match ear sensitivity; never compare directly against unweighted linear dB SPL in noise-floor sheets. |
| AOP (Acoustic Overload Point) | Maximum input SPL at which microphone output THD reaches a datasheet limit (often $10\%$ at $1\ \mathrm{kHz}$ and specified supply voltage, §10.2). |
| Aperture | Largest physical span $D$ across an array. Conventional mainlobe width scales with $\lambda/D$ (factor varies with layout, steering, and taper), though aperture alone does not fix subspace or nonlinear accuracy ([§3.1](03_array-geometry.md#sec-3-1), [§2.6](02_basics-signal-model.md#sec-2-6)). |
| Array Manifold | Full collection of steering vectors across all candidate directions (or positions) at a given frequency—ideal free-field geometry (§2.3) or anechoic in-enclosure calibration (§3.4, §10.2). |
| AFE (Audio Front End) | Signal-processing pipeline between microphone capture and downstream ASR, call codecs, or event detection, typically cascading AEC, WPE, beamforming, post-NS, and AGC (§10.1). |
| Double-Talk | Simultaneous far-end loudspeaker playback and near-end speech entering the microphone. Residual $e[n]$ carries strong near-end speech, so unthrottled AEC adaptation diverges and degrades near-end audio ([§6.4](06_aec.md#sec-6-4)). |
| MOS (Mean Opinion Score) | Arithmetic mean of subjective quality ratings gathered under international protocols (ITU-T P.800 / P.808); reference-free neural MOS predictors are approximate proxies valid only within their training domain (§10.5). |
| DNSMOS (Reference-Free Neural MOS Proxy) | Neural predictor of speech quality, background suppression, and overall listening score (such as ITU-T P.835 sub-scores); it does not verify phonetic fidelity, so generative hallucinations can yield high DNSMOS alongside severe ASR WER degradation ([§10.5](10_engineering-practice.md#sec-10-5)). |
| OA (Observation Addition Floor $\eta_{\mathrm{oa}}$) | Blends a small fraction $\eta_{\mathrm{oa}}$ (locally $\gamma_{\mathrm{oa}}$) of linear residual or raw audio back after gating or neural enhancement to stop aggressive suppression from clipping plosive onsets and paralinguistic cues needed by full-duplex speech LLM codecs ([§6.5.2](06_aec.md#sec-6-5-2)). |
| CHiME | Flagship international challenge series for distant multi-microphone speech recognition, separation, and enhancement (see Appendix B §17.2 and the ecosystem yearbook). |
| KWS (Keyword Spotting) | Lightweight real-time wake-word detector; see [§10.3.3](10_engineering-practice.md#sec-10-3-3), [§10.4.2](10_engineering-practice.md#sec-10-4-2), and [§10.7](10_engineering-practice.md#sec-10-7) for standby vs. barge-in tap points, power budgets, and false-wake gates. |
| BOM (Bill of Materials) | Complete list of production components and quantities; price BOM at target volume tiers, listing tooling, factory acoustic calibration, and software royalties separately (§11.1). |
| HATS (Head and Torso Simulator) | Standardized electroacoustic mannequin with impedance ear simulators, pinnae, and torso diffraction; internal measurement mics reference eardrum SPL per [ITU-T P.58 (03/2023, §§3.1.3–3.1.5, 9.2)](https://www.itu.int/rec/T-REC-P.58/en) and [ITU-T P.57 (06/2021)](https://www.itu.int/rec/T-REC-P.57/en) (verified 2026-09-28). |
| NLP / RES (Nonlinear Processing / Residual Echo Suppression) | Post-AEC spectral gain or neural mask removing nonlinear speaker harmonics, cabinet rattles, and path-jump residuals ([§6.5](06_aec.md#sec-6-5), [§6.8](06_aec.md#sec-6-8)); distinguish NLP from Natural Language Processing by context. |
| PBFDAF | Partitioned Block Frequency-Domain Adaptive Filter: splits a long echo tail into short blocks processed with `OLSave` FFT convolution and gradient updates, balancing low latency, long tail coverage, and compute (§6.2). |
| IPNLMS | Improved Proportionate NLMS: allocates step sizes proportionally to current tap magnitudes for fast convergence on sparse echo paths. Ch. 6 writes the mixing parameter as $\kappa\in[-1,1]$: $\kappa=-1$ with $\varepsilon_{\mathrm{nlms}}=L\delta_{\mathrm{IPNLMS}}$ recovers NLMS, $\kappa=1$ is pure proportionate (stalls from zeros), and $\kappa=0$ balances uniform and sparse updates (§6.6). |
| CNG (Comfort Noise Generation) | Injects spectrally matched low-level stationary noise into silent segments suppressed by RES/NS so calls avoid abrupt dead-air pumping ([§6.5](06_aec.md#sec-6-5)). |
| pAEC (Personalized AEC) | Neural front-end conditioned on an enrolled user voiceprint to remove far-end echo and background talkers jointly; see [§6.5](06_aec.md#sec-6-5) for local privacy controls. |
| Barge-In | Speaking a wake word or command while the device plays loud TTS or music, requiring AEC to preserve near-end speech onsets for VAD and KWS (§6.5). |
| TCLw (Weighted Terminal Coupling Loss) | Core certification metric measuring full-chain echo attenuation from loudspeaker drive to uplink output; check target standard clauses for test signals, warmup time, and limits ([§6.9](06_aec.md#sec-6-9)). |
| OE (Occlusion Effect) | Sealed ear canal boosts low-frequency bone-conducted self-voice while shielding out external wind turbulence, enabling cross-modal in-ear/outer-mic fusion ([Topic III §14.9](14_spatial-wearable-arrays.md#sec-14-9)). |
| Hear-Through | Real-time playback of equalized outer-mic ambient sound inside an earbud for situational awareness; demands sub-$100\ \mu\mathrm{s}$ latency to avoid speech-band comb filtering with passive leakage ([Topic III §14.10](14_spatial-wearable-arrays.md#sec-14-10)). |

<a name="sec-16-3"></a>

### 16.3 Mathematical and Numerical Quick-Reference Cards

This section consolidates pure mathematical identities, complex conjugation rules, regularization limits, and NumPy/SciPy/Acoular/BSM implementation traps into four cards. Domain acoustic formulas (propagation, DOA, beamforming, AEC, WPE, tracking) live in [Appendix B §17.5](17_appendix-guide.md#sec-17-5), while complete proofs live in [Chapter 0](00_math-foundations.md) ([§0.1](00_math-foundations.md#sec-0-1)–[§0.5](00_math-foundations.md#sec-0-5)) and [Appendix C](18_appendix-advanced-math.md) ([§18.1](18_appendix-advanced-math.md#sec-18-1)–[§18.6](18_appendix-advanced-math.md#sec-18-6)).

<a name="sec-16-3-1"></a>

#### 16.3.1 Decibel Scales and Acoustic Units Card

Under forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, time delay $x(t-\tau)$ produces phase shift $e^{-\mathrm{j}2\pi f\tau}$, so far-field plane-wave steering entries read $a_m=e^{-\mathrm{j}2\pi f\tau_{m1}}=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}$ ([§0.2.2](00_math-foundations.md#sec-0-2-2), §2.3). At matched impedance, power ratios use $10\log_{10}(P_2/P_1)$ and amplitude/pressure ratios use $20\log_{10}(|A_2|/|A_1|)$ (see [Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2) for quick conversions and averaging traps).

Always write explicit decibel reference suffixes and never subtract values across incompatible scales:

| Reference Scale | Reference Definition | Engineering Usage |
|---|---|---|
| **$\mathrm{dB\ SPL}$** | Air reference RMS pressure $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$ | $20\log_{10}(p_{\mathrm{rms}}/p_{\mathrm{ref}})$; never label uncalibrated digital PCM as dB SPL |
| **$\mathrm{dBFS}$** | Digital full-scale peak (signed PCM16 peak $32768$) | Always $\le 0\ \mathrm{dBFS}$; measures ADC clipping headroom and fixed-point dynamic range |
| **$\mathrm{dBA}$** | dB SPL passed through IEC A-weighting filter | Approximates low-frequency ear sensitivity; never mix with unweighted linear dB SPL |

<a name="sec-16-3-2"></a>

#### 16.3.2 Complex Matrix and Wirtinger Identities Card

| Category | Core Identity / Closed-Form Result | Conditions and Proof Link |
|---|---|---|
| Complex inner product & second moment | $\|\vec x\|_2^2=\vec x^H\vec x$<br>$\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^H$ | Squared complex norms require conjugation; $\hat{\mathbf R}_{xx}=\hat{\mathbf C}_L$ only when $\bar{\vec x}=\vec 0$ ([§0.2.5](00_math-foundations.md#sec-0-2-5), [§0.5.1](00_math-foundations.md#sec-0-5-1)) |
| Proper complex Gaussian exception | Zero-mean complex Gaussian is circularly symmetric $\Longleftrightarrow$ pseudo-covariance $\mathbb{E}[\vec z\vec z^\top]=\mathbf 0$ | DC ($k=0$) and even-length Nyquist ($k=N/2$) bins of real DFTs are real, so nonzero variance gives nonzero pseudo-covariance ([§0.5.1](00_math-foundations.md#sec-0-5-1), §7.2) |
| Three Wirtinger rules | $\frac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$, $\frac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$, $\frac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$ | Requires $\mathbf R=\mathbf R^H$; write real Lagrangian constraints as $2\operatorname{Re}\{\lambda^*(\vec w^H\vec a-1)\}$ ([§0.4.1](00_math-foundations.md#sec-0-4-1)) |
| Orthogonal projection & OLS / GLS | $\mathbf P_{\mathcal R(\mathbf A)}=\mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H$<br>$\hat{\vec x}_{\mathrm{WLS}}=(\mathbf A^H\mathbf C^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C^{-1}\vec b$ | Full-column-rank $\mathbf A$, $\mathbf C=\mathbf L\mathbf L^H\succ\mathbf 0$; whitening $\mathbf W=\mathbf L^{-1}$ must left-multiply both $\mathbf A$ and $\vec b$ ([§0.3.1](00_math-foundations.md#sec-0-3-1), [§0.5.3](00_math-foundations.md#sec-0-5-3), [E16-15](#e16-15)) |
| MVDR / LCMV closed forms | $\vec w_{\mathrm{MVDR}}=\frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a}$<br>$\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | $\mathbf R\succ\mathbf 0$, full-column-rank $\mathbf C$; desired response $g_k=\vec w^H\vec c_k$ needs conjugation $f_k=g_k^*$ ([§0.4.2](00_math-foundations.md#sec-0-4-2), §5.3, §5.5) |
| Woodbury / Sherman–Morrison | $(\mathbf A+\mathbf U\mathbf C\mathbf V)^{-1}=\mathbf A^{-1}-\mathbf A^{-1}\mathbf U$<br>$\cdot(\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$<br>Rank-1: $(\mathbf A+\vec u\vec v^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec v^H\mathbf A^{-1}}{1+\vec v^H\mathbf A^{-1}\vec u}$ | Requires invertible $\mathbf A$, $\mathbf C$, and $\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U$ ($1+\vec v^H\mathbf A^{-1}\vec u\ne 0$ for rank-1); drops online inverse cost from $O(M^3)$ to $O(M^2)$; re-symmetrize $\frac{1}{2}(\mathbf P+\mathbf P^H)$ periodically ([§0.3.4](00_math-foundations.md#sec-0-3-4)) |
| Column-major $\operatorname{vec}$ / Kronecker / Khatri–Rao | $(\mathbf B_1\otimes\mathbf A_1)(\mathbf B_2\otimes\mathbf A_2)=(\mathbf B_1\mathbf B_2)\otimes(\mathbf A_1\mathbf A_2)$<br>$\operatorname{vec}(\mathbf A\mathbf X\mathbf B^\top)=(\mathbf B\otimes\mathbf A)\operatorname{vec}(\mathbf X)$<br>$\operatorname{vec}(\mathbf A\operatorname{diag}(\vec q)\mathbf A^H)=(\mathbf A^*\diamond\mathbf A)\vec q$ | Unifies difference coarrays (§3.3), separable planar arrays (§5.5), and CMF imaging (§12.7); keep left conjugate $\mathbf A^*$ ([§18.3.3](18_appendix-advanced-math.md#sec-18-3-3)) |
| Unit quaternions & SLERP | $\mathbf R(\mathbf q)=(q_w^2-\lVert\vec q_v\rVert_2^2)\mathbf I_3+2\vec q_v\vec q_v^\top+2q_w[\vec q_v]_\times$<br>$\mathbf R(\mathbf q_2\circ_{\mathrm H}\mathbf q_1)=\mathbf R(\mathbf q_2)\mathbf R(\mathbf q_1)$<br>$\operatorname{SLERP}=\frac{\sin((1-t)\Omega)}{\sin\Omega}\mathbf q_0+\frac{\sin(t\Omega)}{\sin\Omega}\mathbf q_1$ | $\|\mathbf q\|_2=1$, double cover $\mathbf q\sim-\mathbf q$, Hamilton product $\circ_{\mathrm H}$, skew-symmetric $[\vec q_v]_\times$, $t\in[0,1]$, $\cos\Omega=\mathbf q_0^\top\mathbf q_1\ge 0$ for shortest arc; fall back to normalized linear lerp near $\Omega=0$ ([§18.1.3](18_appendix-advanced-math.md#sec-18-1-3), §9.2.5, §14.3) |
| Polyphase & Noble identities | $H(z)=\sum_{p=0}^{D-1}z^{-p}E_p(z^D)$<br>$E(z^D)\!\to\!(\downarrow D)\equiv(\downarrow D)\!\to\!E(z)$<br>$(\uparrow U)\!\to\!E(z^U)\equiv E(z)\!\to\!(\uparrow U)$ | Moves matching filters to the low-rate side, cutting decimation MAC rate by $1/D$ ([§18.2.4](18_appendix-advanced-math.md#sec-18-2-4), §6.6.1, §10.2) |
| Schur-complement LMI & SDP | $\vec x^H\mathbf A\vec x\le t\;(\mathbf A\succ\mathbf 0)\Longleftrightarrow\begin{bmatrix}\mathbf A^{-1} & \vec x \\ \vec x^H & t\end{bmatrix}\succeq\mathbf 0$ | Converts convex quadratic/SOCP constraints into LMIs for robust beamforming and gridless ANM ([§18.3.2](18_appendix-advanced-math.md#sec-18-3-2), [§18.4.3](18_appendix-advanced-math.md#sec-18-4-3), §5.3.1, §12.11) |

For finite zero-padded complex sequences, discrete cross-correlation conjugates the second input (matching `scipy.signal.correlate`, [§0.2.3](00_math-foundations.md#sec-0-2-3)). Swapping inputs obeys $R_{21}[q]=R_{12}^*[-q]$, and a positive delay of $q>0$ samples on channel 1 places the magnitude peak at positive lag $q$ ([E16-12](#e16-12)):

$$R_{12}[q]=\sum_{n\in\mathbb{Z}}x_1[n]x_2^*[n-q].\tag{16-2}$$

<a name="sec-16-3-3"></a>

#### 16.3.3 Regularization, Pseudoinverse, and Condition Number Units Card

In least squares $\min_{\vec x}\|\mathbf A\vec x-\vec b\|_2^2$ (thin SVD $\mathbf A=\sum_i \sigma_i\vec u_i\vec v_i^H$) and covariance inversion, regularization methods differ sharply in filter factors and parameter units (full derivation in [§0.3.3](00_math-foundations.md#sec-0-3-3)):

$$\begin{aligned}
\hat{\vec x}_{\mathrm{TSVD}}
&=\sum_{\sigma_i>\rho\sigma_{\max}}\frac{\vec u_i^H\vec b}{\sigma_i}\vec v_i,\\
(\mathbf A^H\mathbf A+\delta\mathbf I)\hat{\vec x}_\delta
&=\mathbf A^H\vec b
\;\Longleftrightarrow\;
\hat{\vec x}_\delta=\sum_i\frac{\sigma_i}{\sigma_i^2+\delta}(\vec u_i^H\vec b)\vec v_i.
\end{aligned}\tag{16-3}$$

| Operator / Strategy | Parameter Units | Weak-Direction Mechanism | Failure Boundary & Exercise |
|---|---|---|---|
| Absolute diagonal loading $\mathbf R+\varepsilon_{\mathrm{dl}}\mathbf I$ (short $\varepsilon$, MINT $\varepsilon_{\mathrm{MINT}}$) | Same units as $\mathbf R$ (Rule N6) | Shifts all eigenvalues uniformly by $+\varepsilon_{\mathrm{dl}}$ | Relative strength shifts whenever input amplitude scales ([E16-09](#e16-09)) |
| Trace-relative loading $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ | Dimensionless ($\bar{\sigma}^2=\operatorname{tr}\mathbf{R}/M$) | Scales loading automatically with mean channel power | Keeps weights and $\kappa_2$ scale-invariant; add a positive floor when $\operatorname{tr}\mathbf R=0$ ([E16-09](#e16-09)) |
| Truncated SVD (`lstsq(rcond=ρ)`) | Dimensionless relative cutoff $\rho$ | Hard-zeroes singular values $\sigma_i\le\rho\sigma_{\max}$ | Do not confuse dimensionless `rcond` with additive ridge penalty $\delta$ ([E16-11](#e16-11)) |
| Ridge / 0th-order Tikhonov | $\delta$ has units of $\mathbf A^H\mathbf A$ | Smooth shrinkage factor $\sigma_i^2/(\sigma_i^2+\delta)$ | Shrinks weak modes smoothly rather than zeroing them; $\mathbf A^H\hat{\vec r}_\delta=-\delta\hat{\vec x}_\delta$ ([E16-11](#e16-11)) |
| Moore–Penrose pseudoinverse $\mathbf R^+$ | Depends on rank cutoff | Drops the null space of $\mathbf R$ completely | For singular $\mathbf R$ whose null space overlaps $\vec a$, $\mathbf R^+$ contradicts the true $\varepsilon\to 0^+$ MVDR limit ([E16-05](#e16-05)) |
| Normal equations $\mathbf A^H\mathbf A$ vs. QR / SVD | — | Explicitly forming $\mathbf A^H\mathbf A$ squares condition number to $\kappa_2(\mathbf A)^2$ | For $\kappa_2(\mathbf A)\gtrsim 10^8$ in `float64`, prefer QR/SVD directly ([§0.3.3](00_math-foundations.md#sec-0-3-3)) |
| Total Least Squares (TLS) | Shared scale of $[\mathbf A,\vec b]$ | Last right singular vector of $[\mathbf A,\vec b]$: $\hat{\vec x}_{\mathrm{TLS}}=-\vec v_{1:n,n+1}/v_{n+1,n+1}$ | Requires $\sigma_n(\mathbf A)>\sigma_{n+1}([\mathbf A,\vec b])$; amplifies noise near degeneracy; powers TLS-ESPRIT ([§18.3.1](18_appendix-advanced-math.md#sec-18-3-1), §4.6) |
| Weyl & Davis–Kahan bounds | $\lVert\mathbf E\rVert_2$ & $\Delta_{\mathrm{gap}}$ share power units | $\lvert\lambda_i(\hat{\mathbf R})-\lambda_i(\mathbf R)\rvert\le\lVert\mathbf E\rVert_2$; $\lVert\sin\Theta(\hat{\mathbf U}_s,\mathbf U_s)\rVert_2\le\lVert\mathbf E\rVert_2/\Delta_{\mathrm{gap}}$ | $\Delta_{\mathrm{gap}}=\lambda_K(\mathbf R)-\lambda_{K+1}(\hat{\mathbf R})>0$; bound widens as $\lVert\mathbf E\rVert_2\to\Delta_{\mathrm{gap}}$, though actual tilt depends on perturbation direction ([§18.3.1](18_appendix-advanced-math.md#sec-18-3-1), §4.6) |

<a name="sec-16-3-4"></a>

#### 16.3.4 NumPy / SciPy Numerical Traps Card

Figure 177 maps multichannel STFT tensor axis layouts alongside four silent numerical bugs encountered frequently when implementing array code:

![Figure 177: Multichannel STFT tensor axis ordering and NumPy / SciPy numerical implementation cheatsheet](../figures_en/fig177_stft_tensor_numpy_traps.png)

Panel (a) compares tensor layouts visually. The blue stack `(C, F, T)` stacks each microphone's `F×T` spectrogram along the channel axis for single-channel filtering or plotting. Calling `np.transpose(X, (1, 2, 0))` builds the green `(F, T, C)` stack so every bin directly slices a $C$-dimensional spatial snapshot $\vec x[k,\ell]$. Batched per-frequency solvers (WPE and BSS) typically call `np.swapaxes(X, 0, 1)` to get `(F, C, T)`. Always assert channel and frequency counts across module boundaries.

Panel (b) pairs four red-wrong / green-right code cards. Card 01 enforces `A.conj().T` instead of `.T` for complex Hermitian transposes. Card 02 shows one-sided `rfft` Parseval weighting: multiply DC and even-length Nyquist bins by $1$ (each is unique and self-conjugate), and multiply every interior bin by $2$ to account for its symmetric conjugate mirror $X[N-k]=X^*[k]$. Card 03 contrasts fixed absolute loading against scale-invariant trace-relative loading. Card 04 separates mean-subtracted `np.cov` (dividing by $L-1$) from uncentered array second moments `(X @ X.conj().T) / L`.

**Cross-Library Pitfall Checklist (NumPy / SciPy / Acoular / BSM)**:

| Interface / Convention | Hidden Default & Typical Bug | Safe Engineering Verification | Section / Exercise |
|---|---|---|---|
| Complex weights & conjugation (`A.T` vs. `A.conj().T`) | `.T` drops conjugation and flips steering phases; plugging desired LCMV response $g_k=\vec w^H\vec c_k$ into $\mathbf C^H\vec w=\vec f$ without conjugating mirrors complex phase targets | Always use `A.conj().T`; conjugate $\vec w$ in $y=\vec w^H\vec x$; set $f_k=g_k^*$ in LCMV and test on a $2\times 2$ complex example | [§16.3.2](#sec-16-3-2), [E16-10](#e16-10) |
| `np.fft.fftfreq` vs. `rfftfreq` | Upper bins of full DFT are negative frequencies (last bin $k=N-1$ is $-f_s/N$); even-$N$ Nyquist is $-f_s/2$ two-sided vs. $+f_s/2$ one-sided; `rfft` omits mirrored negative bins | Align signed frequencies via Eq. (16-1); for one-sided Parseval energy, weight DC and even-length Nyquist by $1$ and all mirrored interior bins by $2$ | [E16-06](#e16-06) |
| STFT axes `(C, F, T)` / `(F, C, T)` / `(F, T, C)` | Book STFT defaults to `(C, F, T)`, WPE/BSS often expect `(F, C, T)`, and per-bin snapshots use `(F, T, C)`; mismatched shapes silently confuse channels with frequencies | Transpose explicitly with `swapaxes` or `transpose`, and assert axis sizes against mic count and bin count | [§16.1](#sec-16-1), Fig. 177 |
| `np.cov(X)` vs. sample second moment | `np.cov(X)` subtracts sample means and divides by $L-1$, differing from uncentered $\frac{1}{L}\mathbf X\mathbf X^H$; centering also caps rank at $\min(M,L-1)$ | Compute `(X @ X.conj().T) / L` explicitly for uncentered second moments, and verify the $\bar{\vec x}\bar{\vec x}^H$ gap | [E16-02](#e16-02), Fig. 177 |
| `np.linalg.eigh(A)` (`UPLO='L'` or `'U'`) | Reads only one triangle (lower by default) and zeroes diagonal imaginary parts silently without raising errors | Check Hermitian symmetry error $\|\hat{\mathbf R}-\hat{\mathbf R}^H\|_F$ against scale before eigendecomposition | [E16-13](#e16-13) |
| `np.linalg.lstsq(A, b, rcond=...)` | Returns empty `residuals == []` whenever $m\le p$ or the matrix is numerically rank-deficient, even with large true residual | Never interpret empty `residuals` as zero error; compute $\|\mathbf A\hat{\vec x}-\vec b\|_2$ explicitly and separate `rcond` from ridge $\delta$ | [E16-11](#e16-11) |
| `scipy.special.logsumexp(x, axis=...)` | Direct exponentiation of large log-scores (such as $\log(e^{1000}+e^{999})$) overflows float64 | Stabilize via $m+\log\sum_i e^{x_i-m}$ with $m=\max_i x_i$ (giving $\approx 1000.3133$); ensure each group has at least one finite entry | [Ch. 8 §8.4](08_speech-separation.md#sec-8-4) |
| `R.ravel()` vs. `R.ravel(order='F')` | NumPy flattens row-major (`'C'`) by default, swapping off-diagonal conjugates on Hermitian matrices and breaking Roth/Khatri–Rao identities | Pass `order='F'` for every $\operatorname{vec}(\cdot)$ call and preserve left conjugation in $\mathbf A^*\diamond\mathbf A$ | [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) |
| `scipy.signal.correlate(x1, x2)` | Conjugates the second input per Eq. (16-2); dropping conjugation in custom complex correlation cancels true delay peaks | Validate lag sign and conjugation on two shifted complex impulses; check $R_{21}[q]=R_{12}^*[-q]$ | [E16-12](#e16-12) |
| Block FFT convolution & Cholesky whitening | Using $N<B+L_h-1$ causes circular wrap-around; dropping OLA tails breaks continuity; whitening only $\vec b$ without $\mathbf A$ distorts targets | Zero-pad and add tails in OLA; prepend $L_h-1$ history samples and discard the first $L_h-1$ outputs in OLSave; apply $\mathbf W=\mathbf L^{-1}$ to **both** $\mathbf A$ and $\vec b$ | [E16-01](#e16-01), [E16-07](#e16-07), [E16-15](#e16-15) |
| Acoular acoustic imaging conventions | Four `steer_type` modes (`true level`, `true location`, `classic`, `inverse`) normalize steering differently; fractional powers $\mathbf R^{1/\nu}$ in `BeamformerFunctional` (`gamma` $= \nu$) break on negative eigenvalues from diagonal removal | Match `steer_type` to the metric, keep uncalibrated outputs out of $\mathrm{Pa}^2$/dB SPL, set `r_diag=False` for functional beamforming, and align CSM conjugation with $e^{-\mathrm{j}\omega t}$ | [§12.3](12_acoustic-imaging.md#sec-12-3), [§12.11](12_acoustic-imaging.md#sec-12-11) |
| BSM / MagLS & spherical libraries (`SOFA` / `sph_harm_y`) | AmbiX/`SOFA` azimuth runs counterclockwise from $+x$ with ACN order `[W,Y,Z,X]`. SciPy's `sph_harm_y(n, m, theta, phi)` takes degree `n` (book $l$), order `m`, colatitude `theta`, and azimuth `phi` (deprecated `sph_harm` reversed both pairs). N3D, SN3D, and orthonormal bases differ by $\sqrt{2l+1}$ and $\sqrt{4\pi}$; BSM fits $\mathbf A^H\vec w_e\approx\vec p_e^*$ with conjugated right-hand side | Convert angles via $\alpha=\pi/2-\theta$ and $\vartheta=\pi/2-\phi_{\mathrm{el}}$ first; verify `sph_harm_y` argument order, ACN order, and scaling; switch BSM to MagLS at high frequencies using Rule N6 loading ($\varepsilon/\alpha_{\mathrm{dl}}$) | [§14.2](14_spatial-wearable-arrays.md#sec-14-2), [§14.5–§14.6](14_spatial-wearable-arrays.md#sec-14-5) |

##### Ten Modern Deep-Learning and Edge-Array Numerical Traps

Combining classical array algebra with deep neural networks or deploying streaming models to embedded edge targets introduces ten recurring numerical failure modes. The quick-reference table below maps each trap's symptoms, root cause, quantitative detection threshold, and remediation chapter:

| # | Engineering Trap | Observed Symptom | Numerical / Physical Root Cause | Quantitative Detection Threshold | Remediation & Chapter Link |
|---:|---|---|---|---|---|
| 1 | Complex linear-solver autodiff $1/\lambda_{\min}^2$ gradient explosion | Differentiable MVDR/GEV backprop suddenly emits `NaN`, especially under `FP16` mixed precision | Adjoint gradient in Eq. (5-27) and Eq. (18-22) contains two factors of $\mathbf R^{-1}$, scaling norm as $1/\lambda_{\min}^2$ as $\lambda_{\min}\to 0$ | $\kappa_2(\mathbf R)>10^5$, $\lambda_{\min}/\bar\sigma^2<10^{-5}$, or `grad_norm > 1e3` | Isolate covariance solves in `FP32/Complex64`, use Cholesky solve with trace-relative loading $\alpha_{\mathrm{dl}}\ge 10^{-3}$, and clip gradient norm ([§5.9](05_beamforming.md#sec-5-9), [§18.6.3](18_appendix-advanced-math.md#sec-18-6-3)) |
| 2 | uPIT / absent-target silence SI-SDR gradient divergence | Loss spikes on silent slots or all-silent target clips, causing silent collapse or interferer leakage | At $\vec s=\vec 0$, standard SI-SDR denominator $\|\vec s\|_2^2=0$ becomes singular, turning tiny residual energy into unbounded negative loss | Reference energy $<-60\ \mathrm{dBFS}$ or $>90\%$ silent frames scored by raw SI-SDR | Switch to dual-state energy-floor loss $\mathcal L_{\mathrm{dual}}$ with silence gating ([§8.6](08_speech-separation.md#sec-8-6), [§15.2](15_target-extraction-diarization.md#sec-15-2)) |
| 3 | Unsupported `Complex64` ONNX ops on edge NPU/DSP | Exported ONNX/TFLite fails to compile on CMSIS-NN, HiFi DSP, or NPU, or silently falls back to slow CPU | Embedded toolchains and fixed-point compilers generally omit native complex tensors and dynamic `torch.stft/istft` operators | Graph contains `Complex64` tensors, dynamic STFT ops, or NPU fallback $>0\%$ | Move STFT/iSTFT to host fixed-point FFT or real 1D convs; keep core graph purely real in `[B, 2C, T, F]` ([§10.4](10_engineering-practice.md#sec-10-4)) |
| 4 | Unmaintained or reset causal conv/GRU streaming state cache | Offline clip sounds clean, but frame-by-frame streaming clicks every chunk or drifts over long audio | Causal left-padding buffers and GRU/Mamba hidden states $\mathbf h_\ell$ are zero-reset per chunk instead of carried forward | Framewise streaming-vs-offline error $>-50\ \mathrm{dB}$ or chunk-edge second-difference spike $>6\sigma$ | Enforce explicit `state_in -> state_out` static ring buffers and gate builds with streaming-vs-offline parity tests ([§10.3](10_engineering-practice.md#sec-10-3), [§10.4](10_engineering-practice.md#sec-10-4)) |
| 5 | `complex64` WPE long-silence zero-division locking permanent `NaN` | Online RLS-WPE freezes into permanent `NaN` or silence after several seconds of quiet and never recovers | Silence drives $\sigma^2_{k,\ell}\to 0$ so inverse variance overflows, while 24-bit `complex64` mantissa loses positive definiteness above $\kappa_2>10^7$ | Per-bin $\kappa_2>10^6$, or negative/non-finite diagonal entries in inverse correlation matrix | Promote normal equations to `complex128`, enforce dual relative+absolute variance floors, and add finite-state watchdog resets ([§7.4](07_wpe-dereverberation.md#sec-7-4), [§7.5](07_wpe-dereverberation.md#sec-7-5)) |
| 6 | ARM64 negative-float-to-unsigned index cast out-of-bounds | DOA works on x86 hosts but collapses negative bearings to zero or skewed angles on ARM64 boards | Casting negative floats directly to `unsigned int` is C/C++ UB: ARM64 `fcvtzu` clamps negatives to `0`, whereas x86 wraps around | Cross-architecture bearing delta $>0.1^\circ$ or negative azimuth sector folded to $0^\circ$ | Round to signed `int32_t` first, add center offset, and clamp explicitly to `[0, N-1]` ([§4.3](04_doa-estimation.md#sec-4-3)) |
| 7 | High DNSMOS masking generative phonetic hallucination that breaks WER | Diffusion/flow-matching models boost DNSMOS strongly yet degrade downstream ASR WER with plausible-sounding wrong words | Strong generative priors invent missing high-frequency consonants under low SNR; reference-free DNSMOS scores naturalness, not content fidelity | DNSMOS rises $>0.3$ while ASR WER worsens $>5\%$ relative | Gate releases jointly on ASR WER / `tcpWER`, and add physical observation consistency or OA floor $\eta_{\mathrm{oa}}$ ([§6.5.2](06_aec.md#sec-6-5-2), [§7.6](07_wpe-dereverberation.md#sec-7-6), [§10.5](10_engineering-practice.md#sec-10-5)) |
| 8 | Simulated RIR train-test leakage causing real-device degradation on RealMAN | Shoebox ISM synthetic test gains look strong, yet real conference rooms or RealMAN recordings degrade | Shared room dimensions, fixed geometry, or ideal point-source priors overfit synthetic RIR fingerprints and fail on real enclosure diffraction | Synthetic-vs-real benchmark gap $>4\ \mathrm{dB}$ or real-recording WER regression | Strictly separate train/test rooms and RIR sets, mix measured RIRs/noise, and validate blind on real benchmarks ([§10.6](10_engineering-practice.md#sec-10-6)) |
| 9 | Sudden beam switching breaking upstream linear AEC echo path | In beamformer-before-AEC cascades, moving talkers trigger loud echo bursts lasting hundreds of milliseconds | Time-varying weights $\vec w(\ell)$ sit after the room path, abruptly altering effective echo response $h_{\mathrm{eff}}=\sum_m w_m^* h_m$ and invalidating LTI AEC | Far-end single-talk ERLE drops $>10\ \mathrm{dB}$ within $50\ \mathrm{ms}$ after a beam switch | Prefer multichannel AEC before adaptive beamforming; under tight compute, run independent AECs behind fixed sub-beams ([§6.7.1](06_aec.md#sec-6-7-1), [§10.1](10_engineering-practice.md#sec-10-1)) |
| 10 | Uncompensated blind SRO causing periodic high-frequency cancellation | Asynchronous wireless devices start clean, then lose high frequencies periodically and collapse spatial coherence | Clock skew $\rho_{\mathrm{sro}}$ induces linear lag drift $\rho_{\mathrm{sro}}T$ and phase slip $2\pi f\rho_{\mathrm{sro}}T$, hitting destructive cancellation every half cycle | $|\rho_{\mathrm{sro}}|>5\ \mathrm{ppm}$ and $T>1/(4f_{\max}|\rho_{\mathrm{sro}}|)$ (just $0.625\ \mathrm{s}$ for $90^\circ$ slip at $8\ \mathrm{kHz}$, $50\ \mathrm{ppm}$) | Share hardware master clock when wired; run blind DWACD SRO tracking with continuous fractional-delay compensation on wireless nodes ([§10.2](10_engineering-practice.md#sec-10-2), [§13.15](13_distributed-enhancement.md#sec-13-15)) |

<a name="sec-16-4"></a>

### 16.4 Computational Exercises

These 15 exercises complement [Chapter 0 §0.6.3](00_math-foundations.md#sec-0-6-3). Whereas `E00-01`–`E00-16` verify step-by-step mathematical theorems, `E16-01`–`E16-15` target **engineering numerical traps, library defaults, and synthetic audio counterexamples**. Work the small matrices and short sequences on paper before running the verification scripts:

| Tier | Exercise IDs | Core Topics | Verification Entry Point |
|---|---|---|---|
| **Foundational** (FFT, stats & APIs) | [E16-01](#e16-01), [E16-02](#e16-02), [E16-03](#e16-03), [E16-04](#e16-04) | FFT zero-padding, centering second moments, rank-deficient zero residuals, PHAT vs. spatial whitening | `codes.chapters.ch00.cross_chapter.exercises_engineering` |
| **Foundational** (DFT, blocks & conjugation) | [E16-06](#e16-06), [E16-07](#e16-07), [E16-10](#e16-10), [E16-12](#e16-12), [E16-13](#e16-13) | Two-sided vs. one-sided bins, block-convolution tails, complex LS orthogonality, correlation conjugation, `eigh` checks | `codes.chapters.appendix_a.appendix_a_experiments` |
| **Core Counterexamples** | [E16-05](#e16-05) | Pseudoinverse vs. $\varepsilon\to 0^+$ MVDR limit under singular covariance | `codes.chapters.ch00.cross_chapter.spatial_model_exercises` |
| **Core Counterexamples** | [E16-08](#e16-08), [E16-09](#e16-09), [E16-11](#e16-11), [E16-14](#e16-14), [E16-15](#e16-15) | SDW-MWF limits, loading scale invariance, TSVD vs. ridge, diagonal/correlated GLS and whitening | `codes.chapters.appendix_a.appendix_a_experiments` |

Run all three verification modules from the repository root (`appendix_a_experiments` also checks the read-only WAV manifests for E16-07 and E16-14):

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
```

<a id="e16-01"></a>

#### E16-01: Why FFT Multiplication Requires Zero Padding

Given two 0-indexed sequences $x=[1,2]$ and $h=[1,0.5]$, compute their full linear convolution by hand. Then compare inverse FFT multiplication at $N=2$ against zero-padding to $N=3$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-01">
<summary>Hint and Full Solution (Vol. 3 · E16-01)</summary>

- **Starting hint**: Compare the linear convolution length $L_x+L_h-1=3$ against 2-point circular wrap-around before zero-padding both sequences to $N=3$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-01](../solutions_en/exercises/ch16.md#e16-01)
</details>

<a id="e16-02"></a>

#### E16-02: Why Uncentered Second Moments Do Not Always Equal Covariance

Observe two snapshots ($L=2$) across two microphones at one bin: $\vec{x}_1=[1,\mathrm{j}]^\top$ and $\vec{x}_2=[1,-\mathrm{j}]^\top$. Dividing both by $L=2$ (not $L-1$), compute the uncentered sample second moment $\hat{\mathbf{R}}$ and the mean-subtracted centered covariance $\hat{\mathbf{C}}_2$. State the general rank ceiling of centered covariance for $L$ snapshots.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-02">
<summary>Hint and Full Solution (Vol. 3 · E16-02)</summary>

- **Starting hint**: Compute sample mean $\bar{\vec x}$ first and check the rank-1 difference $\hat{\mathbf R}-\hat{\mathbf C}_2=\bar{\vec x}\bar{\vec x}^H$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-02](../solutions_en/exercises/ch16.md#e16-02)
</details>

<a id="e16-03"></a>

#### E16-03: Does Zero Residual Imply a Unique Parameter Vector?

Consider the rank-deficient linear system:

$$\mathbf{A}=\begin{bmatrix}1&1\\2&2\end{bmatrix},\qquad
\vec{b}=\begin{bmatrix}2\\4\end{bmatrix}.$$

Write the complete complex solution set satisfying $\mathbf{A}\vec{x}=\vec{b}$, find its minimum-2-norm solution, and state the effective rank returned by `numpy.linalg.lstsq`.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-03">
<summary>Hint and Full Solution (Vol. 3 · E16-03)</summary>

- **Starting hint**: Identify the 1D null space of $\mathbf A$ first, then pick the solution orthogonal to that null space.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-03](../solutions_en/exercises/ch16.md#e16-03)
</details>

<a id="e16-04"></a>

#### E16-04: Can Spectral Phase Weighting Whiten Spatially Correlated Noise?

At a fixed frequency bin, two-channel zero-mean noise has spatial covariance $\mathbf{R}_{nn}=\operatorname{diag}(4,1)$ in matched units. Construct a diagonal whitening matrix $\mathbf{W}$ yielding identity noise covariance. If the original steering vector is $\vec{a}=[1,1]^\top$, find the transformed steering vector, and explain whether GCC-PHAT weighting on the cross-spectrum can replace this spatial whitening step.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-04">
<summary>Hint and Full Solution (Vol. 3 · E16-04)</summary>

- **Starting hint**: Apply $\mathbf W=\mathbf R_{nn}^{-1/2}$ to both noise and steering vector, then compare against scalar cross-spectrum normalization.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-04](../solutions_en/exercises/ch16.md#e16-04)
</details>

<a id="e16-05"></a>

#### E16-05: Under Singular Covariance, Does Swapping Inverse for Pseudoinverse Always Yield MVDR?

Examine the constrained MVDR problem under positive semidefinite singular covariance:

$$\mathbf{R}=\begin{bmatrix}0&0\\0&1\end{bmatrix},\qquad
\vec{a}=\begin{bmatrix}1\\1\end{bmatrix},\qquad
\min_{\vec{w}\,:\,\vec{w}^H\vec{a}=1}\ \vec{w}^H\mathbf{R}\vec{w}.$$

Channel 1 is noiseless, channel 2 has unit noise power, and target gain is $1$ on both channels; $\mathbf{R}$ is singular, violating Ch. 5 Eq. (5-9). Compute the exact constrained minimizer, the mechanical Moore–Penrose pseudoinverse formula, and the positive diagonal-loading limit $\varepsilon\to 0^+$. State when the pseudoinverse formula agrees.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-05">
<summary>Hint and Full Solution (Vol. 3 · E16-05)</summary>

- **Starting hint**: Write the null space of $\mathbf R$ first, then compare direct constraint minimization, $\mathbf R^+$, and $(\mathbf R+\varepsilon\mathbf I)^{-1}$ as $\varepsilon\to 0^+$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-05](../solutions_en/exercises/ch16.md#e16-05)
</details>

<a id="e16-06"></a>

#### E16-06: Is the Last Bin of a Full FFT a Positive Frequency Near $f_s$?

Set DFT size $N=8$ and $f_s=8\ \mathrm{kHz}$ (forward DFT unscaled, inverse DFT scaled by $1/N$). List signed two-sided frequencies for $k=0,\ldots,7$ and non-negative one-sided frequencies. Find nonzero bin indices and Parseval energies for $x[n]=\cos(2\pi n/8)$ and $z[n]=(-1)^n$ ($n=0,\ldots,7$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-06">
<summary>Hint and Full Solution (Vol. 3 · E16-06)</summary>

- **Starting hint**: Use Eq. (16-1) to map bins $k\ge 4$ to negative frequencies, and check the Parseval weights for interior vs. Nyquist bins.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-06](../solutions_en/exercises/ch16.md#e16-06)
</details>

<a id="e16-07"></a>

#### E16-07: Can Block-Convolution Tails Be Discarded During Streaming?

Filter input $x=[1,2,3,4]$ with two-tap causal FIR $h=[1,0.5]$ in streaming blocks of $B=2$ samples. Compute full linear convolution first, then compare exact Overlap-Add (OLA) against naive per-block 2-point FFT multiplication and concatenation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-07">
<summary>Hint and Full Solution (Vol. 3 · E16-07)</summary>

- **Starting hint**: Zero-pad each block to $N\ge B+L_h-1=3$ and add the overlapping 1-sample tail across block boundaries.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-07](../solutions_en/exercises/ch16.md#e16-07)
</details>

<a id="e16-08"></a>

#### E16-08: Does SDW-MWF Always Vanish as Noise Weight Grows Without Bound?

Fix target covariance $\mathbf{R}_{ss}=\operatorname{diag}(1,0)$ and reference selector $\vec{e}_r=[1,0]^\top$. Test both singular noise $\mathbf{R}_{nn}=\operatorname{diag}(0,1)$ and positive definite noise $\mathbf{R}_{nn}=\mathbf{I}$. With $\mathbf M_\mu=\mathbf R_{ss}+\mu\mathbf R_{nn}$, evaluate Eq. (5-13) $\vec w_\mu=\mathbf M_\mu^{-1}\mathbf R_{ss}\vec e_r$ at $\mu=1,10,10^6$ and as $\mu\to\infty$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-08">
<summary>Hint and Full Solution (Vol. 3 · E16-08)</summary>

- **Starting hint**: Check the diagonal entries of $\mathbf M_\mu$ directly; notice channel 1 has zero noise in the singular case.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-08](../solutions_en/exercises/ch16.md#e16-08)
</details>

<a id="e16-09"></a>

#### E16-09: How Do Absolute and Relative Diagonal Loading Differ Under Input Scaling?

For a two-mic array ($M=2$), set $\mathbf{R}=\operatorname{diag}(4,1)$ and $\vec{a}=[1,1]^\top$. Under Rule N6, compare absolute loading $\varepsilon=1$ (also $\delta=1$) against trace-relative loading $\alpha_{\mathrm{dl}}=0.4$ (also $\eta=0.4$). Compute MVDR weights (Ch. 5 Eq. (5-9)) and loaded 2-norm condition numbers. Then scale input covariance to $10\mathbf{R}=\operatorname{diag}(40,10)$ with identical parameters and recompute.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-09">
<summary>Hint and Full Solution (Vol. 3 · E16-09)</summary>

- **Starting hint**: Compare how the ratio of loading to $\operatorname{tr}(\mathbf R)/M$ changes when $\mathbf R$ scales by $10\times$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-09](../solutions_en/exercises/ch16.md#e16-09)
</details>

<a id="e16-10"></a>

#### E16-10: What Is the Complex Least-Squares Residual Orthogonal To?

Take single-column complex design matrix $\mathbf{A}=[1,\mathrm{j}]^\top$, observation $\vec{b}=[1,1]^\top$, and scalar unknown $x\in\mathbb{C}$. With residual $\vec{r}=\mathbf{A}x-\vec{b}$, find OLS estimate $\hat{x}$, squared norm $\|\hat{\vec{r}}\|_2^2$, and inner product $\mathbf{A}^H\hat{\vec{r}}$. Then inspect what breaks if $\mathbf{A}^H$ is mistakenly replaced by plain transpose $\mathbf{A}^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-10">
<summary>Hint and Full Solution (Vol. 3 · E16-10)</summary>

- **Starting hint**: Evaluate $\mathbf A^H\mathbf A$ versus $\mathbf A^\top\mathbf A$—notice that $[1,\mathrm j][1,\mathrm j]^\top=0$!
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-10](../solutions_en/exercises/ch16.md#e16-10)
</details>

<a id="e16-11"></a>

#### E16-11: Are Numerical Rank Truncation and Ridge Regularization the Same Operation?

Given ill-conditioned $\mathbf{A}=\operatorname{diag}(1,10^{-8})$ and $\vec{b}=[1,10^{-8}]^\top$ (exact solution $[1,1]^\top$), call `numpy.linalg.lstsq` with `rcond=1e-10` and `rcond=1e-6`, logging numerical rank and true residual. Contrast against the analytic Ridge solution from Eq. (16-3) at $\delta=10^{-16}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-11">
<summary>Hint and Full Solution (Vol. 3 · E16-11)</summary>

- **Starting hint**: Compare the step-function cutoff of `rcond` at $\sigma_2/\sigma_1=10^{-8}$ against the smooth $1/2$ ridge shrinkage at $\delta=\sigma_2^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-11](../solutions_en/exercises/ch16.md#e16-11)
</details>

<a id="e16-12"></a>

#### E16-12: Can Dropping Conjugation in Complex Correlation Cancel the True Delay Peak?

Given 0-indexed complex sequences $x_2=[1,\mathrm{j},0]$ and $x_1=[0,1,\mathrm{j}]$ (zero outside; $x_1$ lags $x_2$ by 1 sample), evaluate Eq. (16-2) at $q=-2,-1,0,1,2$ for both $R_{12}[q]$ and swapped $R_{21}[q]$. Then check what happens at $q=1$ if conjugation on the second sequence is omitted.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-12">
<summary>Hint and Full Solution (Vol. 3 · E16-12)</summary>

- **Starting hint**: Evaluate $1\cdot 1^* + \mathrm{j}\cdot\mathrm{j}^*$ versus $1\cdot 1 + \mathrm{j}\cdot\mathrm{j}$ at lag $q=1$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-12](../solutions_en/exercises/ch16.md#e16-12)
</details>

<a id="e16-13"></a>

#### E16-13: Does `eigh` Returning Finite Eigenvalues Prove the Input Is a Covariance Matrix?

Pass two invalid matrices into `numpy.linalg.eigh`: upper-triangular non-symmetric real $\mathbf A$ (rows $[1,100]$ and $[0,2]$, testing both `UPLO='L'` and `UPLO='U'`), and diagonal $\mathbf D=\operatorname{diag}(1+5\mathrm{j},\,2-3\mathrm{j})$. Using returned eigenvalues $\boldsymbol\Lambda$ and eigenvectors $\mathbf E$, compute the residual $\|\mathbf A\mathbf E-\mathbf E\boldsymbol\Lambda\|_F$ against the **original** inputs.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-13">
<summary>Hint and Full Solution (Vol. 3 · E16-13)</summary>

- **Starting hint**: Check which matrix triangle `eigh` silently mirrors and ignores, then multiply back by the unmodified input.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-13](../solutions_en/exercises/ch16.md#e16-13)
</details>

<a id="e16-14"></a>

#### E16-14: How Known Diagonal Noise Covariance Changes Least Squares and Two-Channel Audio

(1) **Single-snapshot analytic diagonal model**: Extending [Chapter 1 E01-03](01_problem-definition.md#e01-03), take $\vec{b}=\mathbf{A}x_*+\vec{n}$ with $\mathbf{A}=[1,1]^\top$ and known noise covariance $\mathbf{C}=\operatorname{diag}(1,4)$. On $\vec{b}=[0,2]^\top$, compare OLS and WLS/GLS estimates plus residual orthogonality, and complete the square to prove $(4/5,1/5)$ minimizes variance among all unbiased linear estimators.

(2) **Two-channel synthetic audio check**: Synthesize $x_1[n]=s[n]+n_1[n]$ and $x_2[n]=s[n]+n_2[n]$ at $f_s=16000\ \mathrm{Hz}$ for $32000$ samples ($2.0\ \mathrm{s}$) with end taper $e[n]=\min(1,n/640,(31999-n)/640)$:

$$\begin{aligned}
s[n]&=0.2e[n]\cos(2\pi\cdot 700n/16000),\\
n_1[n]&=0.03e[n]\cos(2\pi\cdot 3500n/16000),\\
n_2[n]&=0.06e[n]\cos(2\pi\cdot 4000n/16000).
\end{aligned}$$

Inside steady window $\mathcal{W}=\{1600,\ldots,30399\}$ ($28800$ samples, $1.8\ \mathrm{s}$), compare analytic MSE and 16-bit PCM read-back error for OLS $(1/2,1/2)$, GLS $(4/5,1/5)$, and reversed weights $(1/5,4/5)$.

Companion listening (bundled synthetic PCM; listen in this order):

- [Target reference](../codes/chapters/appendix_a/weighted_audio/weighted_target.wav)
- [2-channel input](../codes/chapters/appendix_a/weighted_audio/weighted_array.wav)
- [OLS output](../codes/chapters/appendix_a/weighted_audio/weighted_ols.wav)
- [GLS output](../codes/chapters/appendix_a/weighted_audio/weighted_gls.wav)
- [Reversed-weight output](../codes/chapters/appendix_a/weighted_audio/weighted_reversed.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/appendix_a/weighted_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-14">
<summary>Hint and Full Solution (Vol. 3 · E16-14)</summary>

- **Starting hint**: Weight each channel inversely by its noise variance, then check weighted orthogonality $\mathbf A^H\mathbf C^{-1}\hat{\vec r}=0$.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-14](../solutions_en/exercises/ch16.md#e16-14)
</details>

<a id="e16-15"></a>

#### E16-15: Why Correlated Noise Yields Negative Weights, and What Else Must Transform After Whitening?

Two channels observe one unknown deterministic scalar $x_*$ via $\vec{b}=\vec{a}x_*+\vec{n}$ with $\mathbf{A}=\vec{a}=[1,1]^\top$ and known zero-mean noise covariance:

$$\mathbf{C}=\begin{bmatrix}1&3/2\\3/2&4\end{bmatrix}.$$

Inter-channel correlation is $(3/2)/\sqrt{4}=3/4$; positive leading minors ($1>0$ and $7/4>0$) confirm $\mathbf C\succ\mathbf 0$ with an invertible Cholesky factor (no Gaussian assumption needed). Find minimum-variance unbiased weights $\hat{x}=\vec{h}^H\vec{b}$, compare against OLS and diagonal weighting, verify via explicit Cholesky whitening, and inspect the bias caused by whitening $\vec b$ while forgetting to whiten $\mathbf A$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch16.md#e16-15">
<summary>Hint and Full Solution (Vol. 3 · E16-15)</summary>

- **Starting hint**: Write the GLS normal equations and Cholesky whitening transform $\mathbf W=\mathbf L^{-1}$, then transform $\vec a$ and $\vec b$ jointly.
- **Full derivation and check**: See [solutions_en/exercises/ch16.md#e16-15](../solutions_en/exercises/ch16.md#e16-15)
</details>

---

> 📄 Page Info: 1 Figure (Figure 177) | [Back to Overview](00_overview.md)
