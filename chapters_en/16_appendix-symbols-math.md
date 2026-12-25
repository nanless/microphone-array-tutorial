🌐 [简体中文](../chapters/16_appendix-symbols-math.md) ｜ **English**

> **Appendix A (Chapter 16) · Symbols, Glossary & Numerical Lookup** | [Overview](00_overview.md) | Previous: [Chapter 15](15_target-extraction-diarization.md) | Next: [Appendix B](17_appendix-guide.md)

---

## Chapter 16 · Appendix A: Symbols, Glossary, and Mathematical Reference

Use this appendix to check the notation shared across chapters, including conventions N1–N7, tensor shapes in code, the glossary and four quick-reference cards.

[Chapter 0](00_math-foundations.md) develops the mathematics for Gates 1A–2, and [Appendix C](18_appendix-advanced-math.md) covers Gate 3. Their worked derivations and exercises use the E00-01–E00-16 identifiers. [Appendix B](17_appendix-guide.md) provides the study roadmap, field guide, debugging help, domain formula card and end-to-end exercises.

When an unfamiliar symbol or term appears in the main text, check §16.1–§16.3 first to align conventions quickly; jump to [Chapter 0 §0.6](00_math-foundations.md#sec-0-6) whenever full theorem proofs are needed. Section 16.4 provides 15 computational exercises (`E16-01`–`E16-15`) targeting frequency-bin indexing, complex conjugation signs, numerical library traps, and quantized audio readback boundaries.

> **Scope and Reproducibility Note**: The exercises and synthetic audio fixtures in this appendix verify discrete signal-processing and numerical linear-algebra boundaries only. Every calculation runs offline in pure NumPy via `exercises_engineering`, `spatial_model_exercises`, and `appendix_a_experiments`; read-only audio checks and full fixture parameters appear in [§16.4](#sec-16-4) and the [Exercises and Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-16-1"></a>

### 16.1 Table of Symbols

The typographic conventions match §2.3: **italics denote scalars, overhead arrows denote column vectors, and bold uppercase letters denote matrices**. Superscript $^H$ denotes conjugate transpose (Hermitian transpose), superscript $^\top$ denotes ordinary transpose, and a circumflex $\hat{\ }$ denotes an estimator. Following speech signal processing convention, uppercase italic letters with a frequency argument—such as $X(f)$, $X(f_k,\ell)$, or $X_m[k,\ell]$—represent complex **scalars** at a single time–frequency cell.

For first-time readers checking equations, recurring **accents, operators, and matrix relations** follow one consistent grammar: tilde $\tilde{\ }$ marks a transformed, whitened, or normalized quantity (such as whitened steering $\tilde{\vec a}$ or normalized cross-spectrum $\tilde G_{\mathrm{PHAT}}$), and overbar $\bar{\ }$ marks an arithmetic or temporal mean (such as average absorption $\bar\alpha$ or sample mean $\bar{\vec x}$); superscript $(\cdot)^*$ denotes entrywise complex conjugation (without transpose), $(\cdot)^+$ denotes the Moore–Penrose pseudoinverse, and subscript $(\cdot)_+$ clips negative scalars or negative Hermitian eigenvalues to zero (projecting onto the non-negative reals or PSD cone); matrix inequalities $\mathbf A\succ\mathbf 0$ and $\mathbf A\succeq\mathbf 0$ mean Hermitian positive definite and positive semidefinite; and norms $\|\vec x\|_2=\sqrt{\vec x^H\vec x}$, $\|\mathbf A\|_F=\sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)}$, and $\|\mathbf A\|_2$ denote the vector Euclidean 2-norm, matrix Frobenius norm (root sum of squared entry moduli), and largest-singular-value spectral norm, respectively.

This monograph adopts the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ uniformly, where $\mathrm{j}=\sqrt{-1}$ is the imaginary unit. The default planar array frame places Microphone 1 at the origin $x=0$ and Microphone 2 along $+x$; broadside ($+y$) is $0^\circ$, positive azimuth increases clockwise toward $+x$, unit vector $\vec{u}$ points from the array toward the source, and the wave propagates along $-\vec{u}$.

Spherical-harmonic formulas conventionally use azimuth $\alpha$ measured counterclockwise from $+x$ and colatitude $\vartheta$ measured downward from $+z$. Before calling spherical harmonic basis functions or external libraries, convert our azimuth $\theta$ and elevation $\phi_{\mathrm{el}}$ via $\alpha=\pi/2-\theta$ (wrapped modulo $2\pi$) and $\vartheta=\pi/2-\phi_{\mathrm{el}}$; see [§5.8](05_beamforming.md#sec-5-8).

International standard AmbiX and First-Order Ambisonics (FOA) adopt a 3D right-handed frame with $+x$ due front, $+y$ due left, and $+z$ due up, measuring azimuth counterclockwise from $+x$ toward $+y$ and elevation upward toward $+z$. For the full basis conversion against our planar frame, see [Extended Topic III §14.2](14_spatial-wearable-arrays.md#sec-14-2).

To prevent notation clashes across chapters, the entire monograph enforces seven cross-chapter notation rules (`N1–N7`):

| Rule | Global Monograph Convention | Scope and Boundary Notes |
|---|---|---|
| **N1 Sensor Indexing** | 1-based by default ($m=1,\ldots,M$, Mic 1 at reference origin) | 0-based ($m=0,\ldots,M-1$) is restricted to geometric series, DFT, UCA, and Chapter 3 coordinate/grid/coarray derivations, declared locally before use |
| **N2 Noise & Covariances** | Time-domain sensor noise is always $v_m[n]$; covariances separate sensor noise $\mathbf R_{vv}$ from total interference-plus-noise $\mathbf R_{nn}$ | Avoids collision with sample index $n$; Chapter 5 uses $c\in\{s,n\}$ ($\hat{\mathbf R}_{cc}$) for generic speech/noise class indices |
| **N3 Product Operators** | $\odot$ uniquely denotes the Hadamard element-wise product; $\diamond$ uniquely denotes the column-wise Khatri–Rao product | $\otimes$ denotes the Kronecker product; covariance vectorization is written $(\mathbf A^*\diamond\mathbf A)\vec q$ ([§18.3.3](18_appendix-advanced-math.md#sec-18-3-3), [§12.7](12_acoustic-imaging.md#sec-12-7)) |
| **N4 Residual Noise PSD** | Residual noise power spectral density estimate is uniformly $\hat{\lambda}_d$ | Applies at the beamformer output ([§5.7](05_beamforming.md#sec-5-7) and Fig. 51). The input spatially white noise variance in [§5.4](05_beamforming.md#sec-5-4) is $\sigma_n^2$ |
| **N5 STFT & Tensor Axes** | Mathematical STFT indices default to frequency first, frame second: $[k,\ell]$ or $(k,\ell)$ | Monograph-wide default (including Chs. 5 and 15) places bin first and frame second; code array axis order is listed below |
| **N6 Diagonal Loading** | Absolute loading is $\varepsilon$ ($\mathbf R+\varepsilon\mathbf I$, with $\varepsilon_{\mathrm{MINT}}$ for Ch. 7 regularized MINT); relative loading is $\alpha_{\mathrm{dl}}$ ($\mathbf R+\alpha_{\mathrm{dl}}\bar\sigma^2\mathbf I$) | $\varepsilon$ shares units with $\mathbf R$ while $\alpha_{\mathrm{dl}}$ is dimensionless; distinct from bare $\alpha$ (absorption coefficient or spherical azimuth) |
| **N7 Angular Freq. & Coherence** | Continuous angular frequency is $\omega=2\pi f$ ($\mathrm{rad/s}$); discrete digital angular frequency is $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$) | Binaural noise magnitude-squared coherence is written $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ (§5.1, §14.7) |

**Symbol and operator overloading** (consistent with §2.3): Because array processing, adaptive filtering, and multi-target tracking grew from distinct traditions, a few base letters recur in different roles across chapters. Always follow the local equation definition.

Specifically, wavenumber is written $\kappa=2\pi f/c$, whereas §6.6 uses $\kappa\in[-1,1]$ for the IPNLMS mixing factor and Chapter 7 uses $k$ for WPE lag index; $D$ may denote aperture or PHD intensity; $\lambda$ may denote wavelength, forgetting factor, WPE variance, or eigenvalue; $K$ may denote source count or prediction order; and $\varepsilon$ denotes absolute diagonal loading in Chapter 5 versus SRO in Chapters 10 and 13. By contrast, product operators follow Rule N3 globally ($\odot$ for Hadamard, $\diamond$ for Khatri–Rao).

When indexing an STFT grid in this table, $k$ defaults to the frequency-bin index, $\ell$ to the frame index, $n$ to the discrete time-sample index, and $t$ to continuous time. When moving between equations across chapters and companion NumPy implementations, align both mathematical index order and array axis order via the table below:

| STFT & Array Tensor Notation | Math Index Order | Code Tensor Shape | Scope & Conversion Convention |
|---|---|---|---|
| $X_m[k,\ell]$, $X(f_k,\ell)$, $\vec{x}(k,\ell)$ | (bin $k$, frame $\ell$) | `(C, F, T)` (default tutorial STFT interface) | Monograph default (Chs. 0, 2–5, 15; Ch. 15 standardizes STFT to $[k,\ell]$ and speaker index to $c$ or $s$, distinct from bin $k$) |
| $X_m(f,t)$, $\vec x_f(t)$, $\vec{x}_{ft}$ | (bin $f$, frame $t$) | `(F, C, T)` (via `swapaxes(0, 1)`) | Ch. 8 blind separation & mask beamforming |
| $X(n,f)$ | (frame $n$, discrete bin $f$) | `(F, C, T)` (via `swapaxes(0, 1)`) | Ch. 7 WPE & Appendix B formula card (frame first in math) |
| Steering $\vec a(f_k,\theta)$ / weights $\vec w(f_k)$ | Per-bin vector $\in\mathbb{C}^M$ | `(F, C)` | Multi-frequency beamforming & DOA scanning interfaces |
| Spatial covariance $\mathbf R_{xx}(f_k)$ | Per-bin Hermitian matrix $\in\mathbb{C}^{M\times M}$ | `(F, C, C)` | Sample covariance, MVDR, MUSIC, and acoustic imaging CSM |

The **one-sided spectrum** of a real-valued signal spans $0\leq k\leq\lfloor N/2\rfloor$, corresponding to non-negative physical frequencies $f_k=kf_s/N$ (Hz). When storing a full $N$-point DFT, the upper half represents negative frequencies: $k>N/2$ for even $N$ or $k>(N-1)/2$ for odd $N$ maps to $(k-N)f_s/N$. For even $N$, the Nyquist bin $k=N/2$ is self-conjugate and conventionally labeled $+f_s/2$ in a one-sided spectrum; avoid misreading trailing full-DFT bins as positive frequencies near $+f_s$ (worked bin by bin in [E16-06](#e16-06)).

Whenever a unique signed representative frequency must be assigned to every bin of a **full two-sided spectrum**, this monograph follows NumPy's `fftfreq` layout:

$$f_k^{\mathrm{full}}=
\begin{cases}
kf_s/N,&0\leq k<\lceil N/2\rceil,\\
(k-N)f_s/N,&\lceil N/2\rceil\leq k<N.
\end{cases}\tag{16-1}$$

For even $N$, the Nyquist bin is labeled $-f_s/2$ in Eq. (16-1) and $+f_s/2$ in the one-sided convention. Because $e^{-\mathrm{j}\pi n}=e^{+\mathrm{j}\pi n}=(-1)^n$ agrees at every integer sample $n$, both labels refer to the exact same discrete bin rather than two observations. See the [NumPy `fftfreq`](https://numpy.org/doc/stable/reference/generated/numpy.fft.fftfreq.html) and [`rfftfreq`](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html) references (NumPy 2.5, verified 2026-09-28).

The tables below organize monograph symbols into six topic groups, pairing each physical definition with typical NumPy array shapes and cross-chapter collision notes.

**(1) Acoustic Propagation, Geometry, and Coordinate Frames**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $M$, $d$, $D$ | Number of microphones, adjacent element spacing, total array aperture (scalars); 1-based indexing by default ($m=1,\ldots,M$), 0-based locally for DFT and Ch. 3 coarrays (Rule N1); distinguish aperture $D$ from PHD intensity $D(\vec x)$ |
| $c$, $\lambda$, $f$, $f_k$ | Speed of sound (typically $343\ \mathrm{m/s}$), wavelength, continuous physical frequency (Hz), non-negative one-sided DFT bin frequency $f_k=kf_s/N$; full-DFT negative bins follow Eq. (16-1); `rfftfreq` shape `(F,)` |
| $\omega$, $\Omega_{\mathrm{d}}$ | Continuous angular frequency $\omega=2\pi f$ ($\mathrm{rad/s}$) and discrete digital angular frequency $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$, Rule N7) |
| $\kappa=2\pi f/c$ | Wavenumber ($\mathrm{rad/m}$), rendering spatial phase $\kappa d$ dimensionless and distinct from bin index $k$; §6.6 IPNLMS mixing $\kappa\in[-1,1]$, condition number $\kappa_2(\mathbf{A})$, and $\kappa_{\mathrm{vMF}}$ are local symbols |
| $\theta$, $\theta_0$ | Source azimuth angle and beamformer look direction measured clockwise from broadside ($+y$); endfire lies at $\pm90^\circ$; pitfall: spherical-harmonic and AmbiX azimuth run counterclockwise from $+x$ |
| $\vec{u}(\theta)$ | Unit vector pointing from the array reference origin toward the sound source, code shape `(3,)` or `(2,)`; wave propagation vector is $-\vec{u}$ (sign flip mirrors DOA estimates) |
| $\phi_{\mathrm{el}}$, $\vec{u}(\theta,\phi_{\mathrm{el}})$ (3D direction) | Elevation angle positive upward from horizontal toward $+z$ over $[-90^\circ,90^\circ]$; azimuth remains positive from $+y$ toward $+x$. Azimuth is undefined at zenith/nadir, and spherical area element carries $\cos\phi_{\mathrm{el}}$ (E09-20) |
| $\vec{r}_m$, $\vec{p}$ | 3D position vector of microphone $m$ (array coordinates shape `(M, 3)`) and near-field point-source position vector (shape `(3,)`) |
| $\tau_{ij}$, TDOA | $\tau_{ij}=t_i-t_j$, Time Difference of Arrival; under a far-field plane wave relative to Mic 1, $\tau_{m1}=-(\vec{r}_m-\vec{r}_1)^\top\vec{u}/c$, code shape `(M,)` or pairwise `(M, M)` |
| $V$, $A$, $S$, $\bar{\alpha}$ | Room volume ($\mathrm{m}^3$), equivalent absorption area ($\mathrm{m}^2$), total interior surface area ($\mathrm{m}^2$), and average absorption coefficient (§2.4); distinguish surface area $S$ from distributed target dimension $S$ |
| $Q_{\mathrm{dir}}$ (Ch. 2 source directivity) | Source directivity factor ($Q_{\mathrm{dir}}=1$ for an omnidirectional source), entering critical distance $d_c\approx 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ (§2.4); subscript $\mathrm{dir}$ separates it from distributed broadcast dimension $Q$ and Kalman process covariance $\mathbf Q$ |
| $T_{60}$, DRR, $d_c$, $C_{50}$ | Reverberation time (s), Direct-to-Reverberant Ratio (dB), critical distance (m), and speech clarity index $C_{50}$: dB ratio of direct plus early energy within $50\ \mathrm{ms}$ to late reverberation beyond $50\ \mathrm{ms}$ |
| $\mathrm{SO}(3)$, $\mathbf{R}_{\mathrm{WA}}$ (3D pose) | 3D special orthogonal rotation group $\mathrm{SO}(3)=\{\mathbf{R}\in\mathbb{R}^{3\times 3}:\mathbf{R}^\top\mathbf{R}=\mathbf{I},\ \det\mathbf{R}=+1\}$ ([§18.1](18_appendix-advanced-math.md#sec-18-1)); $\mathbf{R}_{\mathrm{WA}}$ (shape `(3, 3)`) maps local array vectors to world frame with inverse $\mathbf{R}_{\mathrm{WA}}^\top$; distinct from spatial covariances |
| $\mathbf{q}$, $\circ_{\mathrm{H}}$, $[\vec{v}]_\times$ (quaternions) | Unit quaternion $\mathbf{q}=[q_w,\vec{q}_v^\top]^\top$ (shape `(4,)`) with $\|\mathbf{q}\|_2=1$ and double cover $\mathbf{q}\sim-\mathbf{q}$ for gimbal-lock-free 3D rotations; $\circ_{\mathrm{H}}$ is the unified Hamilton quaternion product (distinct from Kronecker $\otimes$), and $[\vec{v}]_\times$ is the skew-symmetric cross-product matrix (shape `(3, 3)`, [§18.1](18_appendix-advanced-math.md#sec-18-1), [§16.3.2](#sec-16-3-2)) |

**(2) Time–Frequency Transforms, Linear Algebra, and Array Statistical Models**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $f_s$, $N$, $N_w$, $H$ | Sampling rate (Hz), DFT/FFT length $N$, STFT analysis window length $N_w$ ($N\geq N_w$; defaults to $N=N_w$ without zero-padding, Eq. (2-5)), and hop size $H$ |
| $t$, $n$, $k$, $\ell$, $L$, $L_{\mathrm{snap}}$ | Continuous time, sample index, frequency-bin index, frame index, and snapshot count; Ch. 2 Eqs. (2-6)–(2-7) use $L$, CRLB uses $L_{\mathrm{snap}}$ (distinct from filter taps $L$), Ch. 8 locally uses $T$ for frame count |
| $z^{-1}$, $H(z)$ (Z-domain operators) | Discrete-time one-sample delay operator $z^{-1}$ and LTI transfer function $H(z)=\sum_n h[n]z^{-n}$; evaluating on the unit circle $z=e^{\mathrm{j}\Omega_{\mathrm{d}}}$ yields the DTFT response ([§18.2](18_appendix-advanced-math.md#sec-18-2), [§7.6](07_wpe-dereverberation.md#sec-7-6)) |
| $v_m[n]$, $\vec{v}(f_k,\ell)$ | Time-domain additive sensor noise at microphone $m$ (shape `(M, T_s)`) and frequency-domain multi-channel sensor-noise vector (shape `(C, F, T)`, Rule N2); total interference-plus-noise vector is written $\vec{n}$ |
| $\mathbf{R}_{xx}$, $\hat{\mathbf{R}}_{xx}$, $\mathbf{R}_{vv}$, $\mathbf{R}_{nn}$, $\mathbf{R}_{ss}$, $\hat{\mathbf{R}}_{cc}$ | Population and sample observation spatial covariances (shorthand $\mathbf{R}, \hat{\mathbf{R}}$, code shape `(F, C, C)`, §2.5); Rule N2 separates sensor noise $\mathbf{R}_{vv}$, total interference-plus-noise $\mathbf{R}_{nn}$, and target $\mathbf{R}_{ss}$; Ch. 5 generic class covariance is $\hat{\mathbf{R}}_{cc}$ ($c\in\{s,n\}$); distinct from Kalman measurement covariance $\mathbf R$ |
| $\mathbf{\Gamma}$, $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ | Spatial coherence matrix of a 3D spherically isotropic diffuse noise field (shape `(F, C, C)`, 2D horizontal model in §5.1) and binaural noise magnitude-squared coherence $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ (Rule N7, §5.1, §14.7) |
| $\sigma^2$ | Noise variance (average power); uncorrelated equal-power spatially white noise has covariance $\sigma^2\mathbf{I}$ |
| $\mathbf{P}_{\mathcal{R}(\mathbf{A})}$, $\mathbf{P}_{\mathcal{R}(\mathbf{A})}^\perp$ (subspaces) | Orthogonal projection matrix $\mathbf{A}(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$ onto the column space of full-column-rank $\mathbf{A}$ and its orthogonal complement $\mathbf{I}-\mathbf{P}_{\mathcal{R}(\mathbf{A})}$ (shape `(M, M)`); both are idempotent and Hermitian ([§0.3.1](00_math-foundations.md#sec-0-3-1)) |
| $\mathbf{U}, \boldsymbol{\Sigma}, \mathbf{V}, \sigma_i$ (SVD) | Unitary left/right singular-vector matrices and descending non-negative singular values $\sigma_1\ge\sigma_2\ge\cdots\ge 0$ in $\mathbf{A}=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^H$ ([§0.3.3](00_math-foundations.md#sec-0-3-3)); pitfall: `np.linalg.svd` returns $\mathbf V^H$ directly rather than $\mathbf V$ |
| $\mathbf{A}^+$ (Moore–Penrose pseudoinverse) | Unified monograph notation for the matrix pseudoinverse (distinct from $^\dagger$ in some texts); equals $(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$ for full column rank and $\mathbf{V}\boldsymbol{\Sigma}^+\mathbf{U}^H$ in general ([§0.3.3](00_math-foundations.md#sec-0-3-3), [§16.3.3](#sec-16-3-3), [E16-05](#e16-05)); pitfall: do not mechanically replace $\mathbf R^{-1}$ in MVDR under singular $\mathbf R$ |
| $\kappa_2(\mathbf{A})$ (2-norm condition number) | For a full-rank matrix, ratio of largest to smallest singular value $\sigma_{\max}(\mathbf{A})/\sigma_{\min}(\mathbf{A})\ge 1$, quantifying inversion sensitivity; singular square matrices have infinite ordinary condition number ([§0.3.3](00_math-foundations.md#sec-0-3-3), [§16.3.3](#sec-16-3-3)) |
| $\partial/\partial\vec{w}^*$, $\partial/\partial z^*$ (Wirtinger) | Complex conjugate partial derivative for real-valued cost functions, holding $\vec{w}$ constant while differentiating with respect to $\vec{w}^*$; $\partial J/\partial\vec{w}^*=\vec{0}$ zeroes both real and imaginary gradients ([§0.4.1](00_math-foundations.md#sec-0-4-1), §16.3.2) |
| $\mathcal{CN}(\vec{\mu},\mathbf{R})$ (proper complex Gaussian) | Proper complex Gaussian distribution with mean $\vec{\mu}$, covariance $\mathbf{R}$, and zero pseudo-covariance $\mathbb{E}[(\vec{z}-\vec{\mu})(\vec{z}-\vec{\mu})^\top]=\mathbf{0}$; real-signal DFT DC and even-$N$ Nyquist bins are exceptions ([§0.5.1](00_math-foundations.md#sec-0-5-1), [§16.3.2](#sec-16-3-2)) |
| $\otimes$, $\odot$, $\diamond$, $\operatorname{vec}(\cdot)$ | Rule N3 operator split: $\otimes$ is the Kronecker product; $\odot$ uniquely denotes same-shape or broadcast Hadamard element-wise product (§5, §6, §8, [§14.5–§14.6](14_spatial-wearable-arrays.md#sec-14-5), [§15.2](15_target-extraction-diarization.md#sec-15-2)); $\diamond$ uniquely denotes the column-wise Khatri–Rao product obeying $(\mathbf B\diamond\mathbf A)\vec q$ ([§18.3.3](18_appendix-advanced-math.md#sec-18-3-3), §3.3, [§12.7](12_acoustic-imaging.md#sec-12-7)); $\operatorname{vec}(\cdot)$ is column-major vectorization (`order='F'` in NumPy) |

**(3) Sound Source Localization (DOA), Beamforming, and Acoustic Imaging**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $\Phi(f)$ | GCC frequency weighting in §4.2 (shape `(F,)`) versus signal/noise PSD in §5.7; distinguish by chapter context |
| $\tilde{G}_{\mathrm{PHAT}}$ (Ch. 4 PHAT cross-spectrum) | Unit-magnitude normalized cross-power spectrum $\tilde G_{\mathrm{PHAT}}=G_{12}/(|G_{12}|+\delta)$ with denominator safeguard (shape `(F,)`, §4.2); distinct from raw $G_{12}$ and cross-node $\hat G_{12}$ |
| $U_{\mathrm{zp}}$ (Ch. 4 zero-padding factor) | Frequency-domain zero-padding oversampling factor for sub-sample GCC-PHAT peak interpolation (integer scalar, §4.2; halve the old Nyquist bin for even $N$ and $U_{\mathrm{zp}}>1$); subscript $\mathrm{zp}$ separates it from distributed node count $U$ |
| $\mathbf{W}_{\mathrm{Chan}}$ (Ch. 4 Chan weighting) | Two-stage WLS covariance weighting matrix in Chan's closed-form hyperbolic near-field localizer (shape `(M-1, M-1)`, §4.4); subscript $\mathrm{Chan}$ separates it from demixing $\mathbf W_f$ and whitening $\mathbf W$ |
| $\mathbf{E}_n$, $\mathbf{E}_s$, $\boldsymbol{\Psi}$ (Ch. 4 subspaces) | Noise-subspace eigenvector basis (shape `(M, M-K)`), signal-subspace eigenvector basis (shape `(M, K)`), and ESPRIT rotational invariance operator $\boldsymbol{\Psi}$ (shape `(K, K)`, §4.6) |
| $\psi$ | Residual inter-element spatial phase difference after steering compensation (§2.6, §5.2); E09-20 uses $\psi$ for $+z$ yaw, and [§14.4](14_spatial-wearable-arrays.md#sec-14-4) Eq. (14-12) uses $\psi\in[0,1]$ for sound-field diffuseness |
| $\vec{a}(\theta)$, $\vec{w}$ | Array steering vector and narrowband complex beamformer weight vector (single-bin shape `(M,)`, multi-bin `(F, C)`); output $y=\vec w^H\vec x$ requires conjugating $\vec w$ in code |
| WNG, DI, HPBW, SLL | White Noise Gain (dB), Directivity Index (dB), Half-Power Beamwidth (deg), Side-Lobe Level (dB); always state 3D spherical vs. 2D horizontal diffuse-field basis for DI |
| $\mathbf{C}$, $\vec{f}$ | LCMV linear constraint matrix (shape `(M, K_c)`) and desired response vector (shape `(K_c,)`) satisfying $\mathbf{C}^H\vec{w}=\vec{f}$ (§5.5); pitfall: a desired complex response $g_k=\vec w^H\vec c_k$ enters $\vec f$ conjugated as $f_k=g_k^*$ |
| $\vec{e}_r$ | Reference-microphone selector (shape `(M,)`): standard basis vector with $1$ at entry $r$ and $0$ elsewhere for MWF and SDW-MWF ([§5.5.1](05_beamforming.md#sec-5-5-1)) |
| $\mathbf{B}$ | Generalized Sidelobe Canceller (GSC) blocking matrix (shape `(M, M-1)`) satisfying $\mathbf{B}^H\vec{a}(\theta_0)=\vec{0}$ (§5.6); distinct from Ch. 8 NMF spectral basis $\mathbf T_n$ |
| $\hat{\lambda}_d$ | Residual noise power spectral density estimate (Rule N4, single-channel shape `(F, T)`, Ch. 5 post-filtering and Fig. 51) |
| $\mu_{\mathrm{SDW}}$ | Speech-distortion-versus-noise trade-off weight in SDW-MWF ([§5.5.1](05_beamforming.md#sec-5-5-1)); unrelated to NLMS step size $\mu_{\mathrm{NLMS}}$ |
| $\varepsilon$, $\varepsilon_{\mathrm{MINT}}$ (absolute loading & MINT reg.) | Rule N6 absolute diagonal loading $\mathbf{R}+\varepsilon\mathbf{I}$ (same units as $\mathbf{R}$, covering Chs. 5 and 14 covariance/BSM ridge regularization); Ch. 7 regularized MINT uses $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ ([§5.4](05_beamforming.md#sec-5-4), [§7.6](07_wpe-dereverberation.md#sec-7-6), [E16-09](#e16-09)) |
| $\alpha_{\mathrm{dl}}$ (relative diagonal loading) | Rule N6 dimensionless trace-relative diagonal loading $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ with $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$ (also local $\eta$ in [E16-09](#e16-09)), keeping weights and $\kappa_2$ invariant under input scaling; requires a floor on silent frames ([§5.4](05_beamforming.md#sec-5-4), [§16.3.3](#sec-16-3-3)) |
| $\delta$ (squared weight-norm ceiling) | For unit target response, $\|\vec{w}\|_2^2\le\delta=1/G_{\min}$ enforces a minimum linear white noise gain $G_{\min}$; locally denotes the Ridge penalty in Eq. (16-3) and appendix exercises ([§5.4](05_beamforming.md#sec-5-4), [§16.3.3](#sec-16-3-3)) |
| $\epsilon$ (steering-error ball radius) | Euclidean uncertainty-ball radius $\|\vec{e}\|_2\le\epsilon$ bounding steering mismatch in worst-case SOCP robust beamforming, distinct from absolute diagonal loading $\varepsilon$ ([§5.4.1](05_beamforming.md#sec-5-4-1)) |
| RTF | Relative Transfer Function in beamforming (shape `(F, C)`); Real-Time Factor in system benchmarking, equal to processing time divided by newly advanced hop duration $H/f_s$ (overlap samples are not double-counted; per-frame ratio is `frame_service_rtf`) |
| $\mathbf{A}$, $\mathbf{P}$, $\vec{q}$, $\vec{b}$ (Topic I imaging) | Acoustic imaging propagation dictionary (shape `(M, N_grid)`), Point Spread Function (PSF) matrix (shape `(N_grid, N_grid)`), candidate source strength vector, and dirty map vector (shape `(N_grid,)`); $P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$; distinct from Kalman $\mathbf{P}$ (§12.4) |
| CSM, $\mathbf{R}$, $p_{\mathrm{ref}}$, $\nu$ (Topic I imaging) | Cross-Spectral Matrix (shape `(F, M, M)`) and airborne reference pressure $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$; uncalibrated digital amplitudes require sensitivity calibration before reporting $\mathrm{Pa}^2$ or dB SPL (§12.3); $\nu\ge 1$ is the functional beamforming order (`gamma` in Acoular, [§12.11](12_acoustic-imaging.md#sec-12-11)) |

**(4) Acoustic Echo Cancellation (AEC), Dereverberation (WPE), and Real-Time Systems**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $x[n], d[n], y[n], \hat{y}[n], e[n]$, $h[n], \hat{\vec{w}}, \lambda$, $E_y, E_e$, ERLE, SER | AEC playback reference, mic signal, **true echo**, **linear estimated echo**, and residual (time-domain shape `(T_s,)`), true path and filter taps (shape `(L_h,)`), RLS forgetting factor ($0<\lambda\leq 1$), pure echo energy $E_y$, residual echo energy $E_e$, ERLE, and SER (§6.1, §6.6, §6.9) |
| $\mu_{\mathrm{NLMS}}$, $\varepsilon_{\mathrm{NLMS}}$ | NLMS step size (ideal noiseless contraction $0<\mu_{\mathrm{NLMS}}<2$) and positive denominator safeguard sharing input energy units to prevent silence division by zero (§6.1); distinct from $\mu_{\mathrm{SDW}}$ |
| $G(k,f)$, $\lambda_{nf}$, $\Delta$, $K$ | WPE linear prediction filter taps (code shape `(F, M*K, M)`), early-speech time-varying variance $\lambda_{nf}=\lambda(n,f)$ (shape `(F, T)`, aligned with Ch. 7 `(n,f)` frame-first indexing), protection delay frames $\Delta$, and prediction order $K$; Ch. 7 uses $k$ for lag frame and $f$ for discrete bin index (§7.1) |
| $L_{\mathrm{e2e}}, L_p$ (Ch. 10 latency) | Critical-path end-to-end latency $L_{\mathrm{e2e}}=\max_p L_p$ on a streaming DAG, summing lookahead, buffering, compute, scheduling, and decoding delays (Eq. (10-2)) |
| $L_{\Sigma\Delta}$ (Ch. 10 PDM order) | Order of the $\Sigma\Delta$ noise-shaping modulator inside a digital PDM microphone; start evaluating single-stage CIC orders from $N\ge L_{\Sigma\Delta}+1$ and verify against in-band aliased noise and droop budgets ([§10.2](10_engineering-practice.md#sec-10-2)) |

**(5) Speech Separation, Target Extraction, Diarization, and Source Tracking**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $N_{\mathrm{tar}}$ (Ch. 8 OverIVA) | Number of individually extracted target sources ($N_{\mathrm{tar}}<M$), distinct from total physical sources $N$ in Eq. (8-1); remaining channels capture background interference |
| $\mathbf{W}_f$, $\pi$ (Ch. 8 separation) | Blind source separation demixing matrix at bin $f$ (multi-bin shape `(F, N, M)`, $\hat{\vec{s}}_{ft}=\mathbf{W}_f\vec{x}_{ft}$) and output source permutation mapping $\pi$ (§8.1, §8.3); distinct from Chan weighting $\mathbf W_{\mathrm{Chan}}$ |
| $\mathbf{T}_n$, $\mathbf{H}_n$ (Ch. 8 ILRMA / NMF) | Non-negative spectral basis template matrix $\mathbf{T}_n\in\mathbb{R}_+^{F\times K}$ (also written $\mathbf B_n$ in some papers; disambiguated to $\mathbf T_n$ to avoid GSC blocking matrix $\mathbf B$) and temporal activation matrix $\mathbf{H}_n\in\mathbb{R}_+^{K\times T}$ for speaker $n$, forming $\mathbf\Lambda_n=\mathbf T_n\mathbf H_n$ (§8.3) |
| $\mathrm{SI\text{-}SDR}$, $\mathrm{CI\text{-}SDR}$ | Scale-Invariant SDR (scalar projection, §8.5, §10.5) and Convolutive-Transfer-Function Invariant SDR (short causal FIR Toeplitz subspace projection permitting benign short filtering, §8.5) |
| $\mathrm{cpWER}, \mathrm{tcpWER}, \mathrm{ORC\text{-}WER}, \mathrm{sa\text{-}WER}$ | Multi-speaker meeting WER metrics: Concatenated Minimum-Permutation (`cpWER`), Time-Constrained (`tcpWER`), Optimal Reference Combination (`ORC-WER`), and Speaker-Attributed (`sa-WER`; §10.5, §11.2, §15.7) |
| $\mathcal{C}, \vec{e}, \vec{\gamma}, \vec{\beta}$; $\mathcal{L}_{\mathrm{dual}}$, $\tau_{\mathrm{floor}}$ (Topic IV) | Prior target clue, conditioning embedding (shape `(D_emb,)`), and FiLM scale/bias vectors; dual-state loss uniting active negative SI-SDR with silent mixture-energy floor ([§15.2](15_target-extraction-diarization.md#sec-15-2)) |
| $r_F=2D^2/\lambda$, $\phi(r), \phi_1$, $\vec{w}_{\mathrm{bubble}}$ (Topic IV) | Fraunhofer far-field boundary $r_F=2D^2/\lambda$, spherical curvature phase lag $\phi(r)=-\frac{2\pi}{\lambda}(\sqrt{r^2+d^2}-r)$ ($\phi_1=\phi(r_1)$), and 3-mic broadside distance-bubble second-order difference weights (shape `(3,)`, [§15.3](15_target-extraction-diarization.md#sec-15-3)) |
| $\mathrm{DER}$, $E_{\mathrm{miss}}$, $E_{\mathrm{FA}}$, $E_{\mathrm{conf}}$ (Topic IV) | Diarization Error Rate and frame-level missed speech, false alarm, and speaker confusion counts; legitimate $\mathrm{DER}$ can exceed $100\%$ under heavy false alarms ([§15.4](15_target-extraction-diarization.md#sec-15-4)) |
| $\gamma_{c,\ell}$, $m_{c,\ell}^{\mathrm{tar}}$, $m_{c,\ell}^{\mathrm{int}}$; $\Delta t_{\mathrm{av}}, \alpha_\ell$ (Topic IV) | TS-VAD marginal activity posteriors and frame-level target-only and target-absent weights for speaker $c$ at frame $\ell$ (shape `(S, T)`, [§15.5](15_target-extraction-diarization.md#sec-15-5); standalone diarization texts also use subscripts $k, t$, whereas $c, \ell$ or $s, \ell$ avoid collision with bin $k$ alongside STFT $[k,\ell]$); audio–visual camera lag and visual visibility confidence gate ([§15.6](15_target-extraction-diarization.md#sec-15-6)) |
| $\mathbf{P}$, $\mathbf{K}$, $\mathbf{Q}$, $\mathbf{R}$, $\mathbf{F}$, $\mathbf{H}$ | Six core Kalman filter matrices: error covariance $\mathbf{P}$, Kalman gain $\mathbf{K}$, process noise covariance $\mathbf{Q}$, measurement noise covariance $\mathbf{R}$, state transition $\mathbf{F}$, and observation matrix $\mathbf{H}$ (code shapes `(d_x, d_x)`, `(d_x, d_z)`, `(d_z, d_z)`, etc., §9.2; distinct from spatial covariance $\mathbf R_{xx}$) |
| $\vec{\nu}_t$, $\mathbf{S}_t$, $N_{\mathrm{eff}}$ (Ch. 9 tracking) | Kalman innovation vector (shape `(d_z,)`) and innovation covariance (shape `(d_z, d_z)`) at step $t$, plus particle-filter effective sample size $N_{\mathrm{eff}}=1/\sum_i (w_t^{(i)})^2$ (§9.2) |
| $\mu_j$, $c_j$, $L_j$ (Ch. 9 IMM) | Interacting Multiple Model (IMM) mode posterior, Markov-mixed mode prior, and mode-conditional likelihood density; angular $L_j$ has units $\mathrm{deg}^{-1}$, and missed detections emit no new $L_j$ (E09-18) |
| $\kappa_{\mathrm{vMF}}$, $\vec{\mu}_{\mathrm{vMF}}$, $A(\kappa)$ (directional stats) | von Mises–Fisher (vMF) dimensionless concentration, unit mean direction (shape `(3,)`), and mean resultant length (abbreviated $k,\vec{m}$ in E09-20); uniform $\kappa_{\mathrm{vMF}}=0$ has undefined mean direction |
| PHD / RFS | Probability Hypothesis Density (PHD) and Random Finite Set (RFS, §9.3) |

**(6) Distributed Arrays, Spatial Sound Fields, and Wearable Arrays**

| Symbol | Meaning, Typical Code Shape & Pitfalls |
|---|---|
| $U, u$ (Topic II distributed) | Total node count and node index in a Wireless Acoustic Sensor Network (WASN); node $u$ has $M_u$ local microphones for total $M=\sum_{u=1}^U M_u$; distinct from zero-padding factor $U_{\mathrm{zp}}$ |
| $S, Q$ (Topic II distributed) | Latent common target dimension and per-node broadcast dimension; classical DANSE convergence theorems typically require $Q=S$; distinct from room-acoustics directivity factor $Q_{\mathrm{dir}}$ |
| $z_u, \vec{z}_u, \vec{z}_{-u}, \mathbf{F}_u, \mathbf{P}_u$ (Topic II DANSE) | Locally compressed broadcast of node $u$: scalar $z_u=\vec{f}_u^H\vec{x}_u$ for $Q=1$ or $\vec{z}_u=\mathbf{F}_u^H\vec{x}_u$ (compression matrix $\mathbf{F}_u$ shape `(M_u, Q)`) in general; $\vec{z}_{-u}$ stacks broadcasts from the other $U-1$ nodes; $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$ is the normalized transmit matrix in tree-based TI-DANSE ([§13.5](13_distributed-enhancement.md#sec-13-5), [§13.9](13_distributed-enhancement.md#sec-13-9), [§13.11](13_distributed-enhancement.md#sec-13-11)) |
| $\mathbf{T}_u, \vec{h}_u, \vec{f}_u, \vec{g}_u$ (Topic II DANSE) | $\mathbf{T}_u^H$ maps global observations to node $u$'s local-plus-broadcast input; $\vec{h}_u=[\vec{f}_u^\top,\vec{g}_u^\top]^\top$ (single-source shape `(M_u + (U-1)*Q,)`) combines local weights $\vec{f}_u$ and neighbor broadcast weights $\vec{g}_u$ |
| $\varepsilon, f_d, \hat{G}_{12}$ (SRO & cross-node CSD) | Relative Sampling Rate Offset $\varepsilon=(f_d-f_s)/f_s$ (in ppm), actual rate $f_d=f_s(1+\varepsilon)$, cumulative drift $\Delta t(T)\approx\varepsilon T$; cross-node sample cross-spectral density is written $\hat G_{12}$ (shape `(F,)`) to avoid collision with diffuse coherence $\mathbf\Gamma$ and diagonal loading $\varepsilon$ (§10.2, §13.15) |
| $W, X, Y, Z$, $\vec{b}_{\mathrm{WXYZ}}$, $\vec{b}_{\mathrm{ACN}}$, $\phi_0$ (Topic III FOA) | First-Order Ambisonics (FOA) SN3D omnidirectional and three dipole channels, in intuitive order $[W,X,Y,Z]^\top$ vs. standard ACN order $[W,Y,Z,X]^\top$ (shape `(4, T_s)` or `(4, F, T)`); $\phi_0$ denotes tetrahedral reference phase shift ([§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $l$, $m$ (spherical-harmonic order & degree) | Globally unified order $l\ge 0$ and degree $-l\le m\le l$ of spherical harmonics $Y_{l,m}$ and spherical Bessel/Hankel functions $j_l,y_l,h_l^{(2)}$; Chapter 14 writes the maximum HOA order as $N$ ($(N+1)^2$ channels) and reserves $L$ for loudspeaker count, while single-section derivations or Chapter 5 also write maximum order as $L$ ($(L+1)^2$ modes); distinct from discrete sample index $n$ ([§18.6.2](18_appendix-advanced-math.md#sec-18-6-2), [§5.8](05_beamforming.md#sec-5-8), [§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $J_n, j_l, y_l, h_l^{(2)}, P_l^m, Y_{l,m}$ | Cylindrical Bessel $J_n$, spherical Bessel $j_l, y_l$, spherical Hankel $h_l^{(2)}=j_l-\mathrm{j}y_l$, associated Legendre $P_l^m$, and spherical harmonics $Y_{l,m}$ ([§18.6](18_appendix-advanced-math.md#sec-18-6), [§5.8](05_beamforming.md#sec-5-8), [§14.2](14_spatial-wearable-arrays.md#sec-14-2)); conversion $Y_{l,m}^{\mathrm{N3D}}=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$ introduces factor $4\pi$ between Ch. 14 $b_l(\kappa R)$ and orthonormal $4\pi\mathrm{j}^l j_l(\kappa R)$ |
| $b_l(\kappa R)$, $\lambda_{\mathrm{reg}}$ (Topic III spherical modes) | $l$-th order radial modal strength of a radius-$R$ spherical array in SN3D convention (shape `(N+1, F)`; Chapter 14 writes the maximum HOA order as $N$ and reserves $L$ for loudspeaker count, while single-section derivations or Chapter 5 also write maximum order as $L$); an open sphere hits $b_0^{\mathrm{open}}(\pi)=0$ at $\kappa R=\pi$, whereas a rigid sphere avoids positive real zeros via $h_l^{(2)\prime}(\kappa R)$; $\lambda_{\mathrm{reg}}$ is the Tikhonov radial-equalization regularization parameter, written $\beta$ in code ([§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| $\vec{n}_{\mathrm{src}}, \vec{u}$; $\vec{I}_a, \vec{I}_r$, $E, \psi$; $\vec{r}_E$ (Topic III DirAC / HOA) | Source-direction unit vector $\vec{n}_{\mathrm{src}}$, 3D particle-velocity phasor $\vec{u}$ (shape `(3,)`), active/reactive intensity, energy density, and diffuseness; for finite positive $\bar E$, $\psi=1-\|\bar{\vec I}_a\|_2/(c\bar E)\in[0,1]$; $\vec{r}_E$ is the Gerzon energy vector used for HOA $\max\text{-}r_E$ decoding weights ([§14.4](14_spatial-wearable-arrays.md#sec-14-4)) |
| $\mathbf{H}, \vec{p}_e, \vec{\phi}$; $\mathrm{IC}, \beta$ (Topic III BSM / binaural) | Wearable $Q$-direction manifold matrix (shape `(M, Q)`), target-ear HRTF vector (shape `(Q,)`), and MagLS free-phase vector ($\mathbf{H}^H\vec{w}_e$ fitting $\vec{p}_e^*$, ridge loading uses Rule N6 $\varepsilon$, [§14.5](14_spatial-wearable-arrays.md#sec-14-5)–[§14.6](14_spatial-wearable-arrays.md#sec-14-6)); Interaural Coherence and reference mixing factor $\beta\in[0,1]$ ([§14.7](14_spatial-wearable-arrays.md#sec-14-7)) |
| $U_c, \gamma_{\mathrm{wind}}(f)$; $H_{\mathrm{occ}}(f)$; $\tau_{\mathrm{proc}}$ (Topic III wearable) | Corcos turbulent wind convection velocity and coherence ([§14.8](14_spatial-wearable-arrays.md#sec-14-8)); occluded inner-mic own-voice transfer function relative to outer mic ([§14.9](14_spatial-wearable-arrays.md#sec-14-9)); active hear-through latency ([§14.10](14_spatial-wearable-arrays.md#sec-14-10)) |

The qualifier "residual" in $\psi$ is defined relative to the look angle $\theta_0$: after a ULA applies delays steered toward $\theta_0$, the remaining inter-element phase difference for an arrival at $\theta$ is

$$\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0).$$

Because $d/\lambda$ and the sine difference are dimensionless, $\psi$ has units of radians. When $\theta=\theta_0$, $\psi=0$ and channels add in phase at the mainlobe peak; departing from $\theta_0$ governs mainlobe width, nulls, and sidelobes (§5.2).

Under a 3D spherically isotropic diffuse noise field, the spatial coherence between microphones $i$ and $j$ at frequency $f$ is

$$\begin{gathered}
[\mathbf{\Gamma}]_{ij}=\operatorname{sinc}(2fd_{ij}/c),\\
\operatorname{sinc}(x)=\frac{\sin(\pi x)}{\pi x}.
\end{gathered}$$

Here $d_{ij}=\|\vec{r}_i-\vec{r}_j\|_2$ is sensor spacing, $f$ is frequency (Hz), and $c$ is sound speed, with $[\mathbf{\Gamma}]_{ij}=1$ at $i=j$ or $f=0$. This $\operatorname{sinc}$ law assumes 3D spherical arrival; in a 2D horizontal diffuse field it becomes the cylindrical Bessel function $J_0(2\pi fd_{ij}/c)$, and the two models are not interchangeable (§5.1).

**Quick Notation Verification**: Suppose an $M=6$-element array has unit-modulus steering $|\vec{a}|=[1,\ldots,1]^\top$ and uncorrelated equal-power white sensor noise. Find the White Noise Gain (WNG) of distortionless equal-weight DSB ($\vec{w}^H\vec{a}=1$), and inspect the eigenvalues and eigenvectors of $\operatorname{diag}(4,1)$.

Equal-weight DSB sets $\vec{w}=\vec{a}/M$ with $\|\vec{w}\|_2^2=M\cdot(1/M)^2=1/M$, yielding linear $\mathrm{WNG}=1/\|\vec{w}\|_2^2=6$, or $10\log_{10}6\approx 7.78\ \mathrm{dB}$. For $\operatorname{diag}(4,1)$, characteristic equation $(4-\lambda)(1-\lambda)=0$ gives eigenvalues $4$ and $1$ with orthonormal eigenvectors $[1,0]^\top$ and $[0,1]^\top$, which span orthogonal energy axes in sensor space rather than directly pointing to physical source bearings.

<a name="sec-16-2"></a>

### 16.2 Glossary of Terms

The tables below organize recurring core terms from the main text across seven modules on a strict one-term-per-row basis for clean lookup and interactive hover popovers.

#### Signal Processing and Mathematical Foundations

| Term | Explanation |
|---|---|
| Short-Time Fourier Transform (STFT) | Slices a continuous long waveform at fixed hop intervals into overlapping short frames, applies a window function, and computes a frame-by-frame DFT to produce a 2D complex time–frequency representation. Window length and hop size trade off frequency resolution, short-time speech stationarity, and algorithmic latency; under the narrowband approximation, wideband time-domain convolution decomposes into bin-wise complex multiply-accumulate operations (§2.5) |
| Constant Overlap-Add (COLA) | When slicing audio into windowed frames and stitching them back together, overlapping windows must sum to a flat constant everywhere so playback volume does not pulse up and down. Formally, shifted products of analysis and synthesis windows sum to a non-zero constant across the steady time axis ($\sum_\ell w_{\mathrm{syn}}[n-\ell H]w_{\mathrm{ana}}[n-\ell H]=C$), yielding constant-gain reconstruction of unmodified spectra without pointwise normalization; with pointwise normalization, non-zero sum everywhere suffices ([§0.2.4](00_math-foundations.md#sec-0-2-4), §2.5) |
| Weighted Overlap-Add (WOLA) | Applies window functions on both STFT analysis and synthesis sides (such as paired square-root Hann windows) to suppress block-boundary discontinuities and time-domain aliasing induced by spectral modification ([§0.2.4](00_math-foundations.md#sec-0-2-4), §2.5) |
| Overlap-Add (OLA) | Block FFT linear convolution method that zero-pads non-overlapping input blocks to length $N\ge B+L_h-1$, multiplies in frequency, and sums the $L_h-1$ overlapping output tail samples across consecutive blocks ([E16-07](#e16-07)) |
| Overlap-Save (OLSave) | Block FFT linear convolution method that prepends $L_h-1$ prior input samples to each block for circular convolution, discards the first $L_h-1$ aliased samples, and concatenates the $B$ valid outputs; abbreviated `OLSave` to avoid colliding with Ordinary Least Squares (`OLS`) (§6.2, §16.3.4) |
| Snapshot | At a single frame and single frequency bin, the $M$-dimensional complex column vector formed by stacking the complex spectral values of all $M$ microphones in channel order—representing one spatial sample captured by the array at that time–frequency cell (§2.5) |
| Spatial Covariance Matrix $\mathbf{R}_{xx}$, $\hat{\mathbf{R}}_{xx}$ | Population second moment $\mathbf{R}_{xx}=\mathbb{E}[\vec{x}\vec{x}^H]$ and snapshot outer-product average $\hat{\mathbf{R}}_{xx}=\frac{1}{L}\sum_\ell \vec{x}_\ell\vec{x}_\ell^H$ (shorthand $\mathbf{R},\hat{\mathbf{R}}$; noise written $\mathbf{R}_{vv}$ or $\mathbf{R}_{nn}$). Without subtracting the sample mean, $\hat{\mathbf{R}}_{xx}$ is an uncentered second moment; it matches centered sample covariance only when the batch mean is identically zero. Serves as the core input to Capon, MVDR, and MUSIC (Eqs. (2-6)–(2-7)) |
| Eigendecomposition and Subspaces | Decomposes a Hermitian matrix into real eigenvalues and orthonormal eigenvectors. Interpreting the eigenvectors of the $K$ largest eigenvalues as the $K$-dimensional signal subspace requires simultaneously a full-rank source covariance, full-column-rank steering matrix, source count $K<M$, spatially white isotropic noise, zero source–noise cross-second-moments, and an exact manifold model; the remaining eigenvectors associated with the noise floor span the noise subspace (Fig. 6d, §4.6) |
| Overdetermined System | A linear system having more equations than unknowns; the coefficient matrix rank determines the number of independent constraints. Admits an exact solution when the right-hand observation vector lies inside the column space of the coefficient matrix, and otherwise seeks a minimum-residual-norm approximate solution via least squares. In TDOA localization, pairwise time differences across microphone pairs often share a common reference arrival time, so adding extra pair equations does not add an equal number of independent geometric constraints (§4.4) |
| Hyperbolic Localization | In 2D planar geometry, a non-degenerate range difference measured between a pair of microphones traces one branch of a hyperbola with those two sensors as foci; in 3D space it traces one sheet of a two-sheeted hyperboloid. Intersecting multiple independent baselines localizes a near-field source, though collinear or endfire degenerate geometries may fail to yield a unique intersection (§4.4) |
| Rayleigh Resolution Limit | Conventional delay-and-sum mainlobe angular width scales on the order of $\lambda/D$ (smaller apertures or lower frequencies broaden the mainlobe), limiting non-adaptive angular separation of closely spaced sources (§2.6) |
| Super-Resolution | Capability of subspace estimators (such as MUSIC and ESPRIT) to resolve multiple sources separated by less than the Rayleigh limit $\lambda/D$ when the manifold is calibrated, SNR and snapshot counts are adequate, and sources are not fully coherent (§4.6) |
| Beampattern | With beamformer weights held fixed, the magnitude (or power gain) of the complex spatial response to unit plane waves plotted as a function of incidence angle, used to read off mainlobe width, sidelobe height, and interferer null locations visually (Fig. 7a) |
| Degrees of Freedom (DOF) | Number of independently adjustable parameter dimensions in an optimization problem. Narrowband $M$-microphone beamformer weights possess $M$ complex DOFs; each **linearly independent complex equality constraint** consumes $1$ complex DOF, redundant constraints consume no extra DOFs, and mutually inconsistent constraints render the feasible set empty (§5.5). Sparse arrays expand virtual sensor count in second-order statistics via the difference coarray, but virtual lags cannot be equated directly to physical microphone channels (§3.3) |
| Finite Impulse Response (FIR) Filter | Discrete-time linear filter whose current output is a finite weighted sum of recent input samples and whose impulse response vanishes identically beyond a finite number of taps; inherently BIBO-stable (Bounded-Input, Bounded-Output: finite inputs always produce finite outputs without blowing up) and foundational to time-domain beamforming, adaptive AEC, and polyphase filtering (§5.1, §6.1) |
| Tap | A single multiply-accumulate coefficient of a Finite Impulse Response (FIR) filter. A "128-tap filter" has 128 impulse-response coefficients corresponding to a polynomial in $z^{-1}$ of maximum degree (order) 127—always check the off-by-one convention between "filter length/taps" and "filter order" across papers and library APIs (§6.1) |
| Precedence Effect (Law of the First Wavefront) | When direct sound and short-delay early reflections with similar spectral characteristics arrive sequentially at the two ears from different directions, human directional perception is dominated primarily by the first-arriving direct wavefront; this does not mean reflection energy or coloration is ignored entirely. [Chapter 1](01_problem-definition.md)'s comparison of binaural cues and machine arrays states the definition and cites Wallach et al. (1949), while §2.4 covers room impulse response modeling |
| Method of Lagrange Multipliers | Classical analytical technique for equality-constrained extremum problems: incorporates linear constraints into the objective via Lagrange multipliers to construct a real-valued Lagrangian, then sets the complex conjugate Wirtinger gradient to zero to derive closed-form MVDR and LCMV weights ([§0.4.2](00_math-foundations.md#sec-0-4-2), §5.4, §16.3.2) |
| GCC-PHAT Spectral Phase Weighting | At every non-zero cross-spectrum bin, divides the cross-power spectrum $G_{12}(f)$ by its magnitude $\lvert G_{12}(f)\rvert$ so all frequency bins carry unit magnitude and retain phase difference alone (zero-magnitude bins require denominator regularization or skipping). Equalizes the **frequency-domain magnitude spectral envelope** of a single channel pair—it does NOT spatially whiten multi-channel correlated noise (§4.2; see [Knapp & Carter, 1976](https://doi.org/10.1109/TASSP.1976.1162830)) |
| Spatial Noise Whitening | Given a known Hermitian positive-definite noise covariance $\mathbf{R}_{nn}$ at a fixed frequency bin, left-multiplies snapshots by a whitening matrix $\mathbf{W}$ satisfying $\mathbf{W}\mathbf{R}_{nn}\mathbf{W}^H=\mathbf{I}$, while **simultaneously transforming** the target steering vector to $\mathbf{W}\vec{a}$. Eliminates inter-channel noise correlation and variance imbalance—never confuse with bin-wise scalar GCC-PHAT normalization ([E16-04](#e16-04)) |
| Normalized sinc Function | Defined uniformly throughout this monograph as $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$. Governs two-microphone spatial coherence in a 3D spherically isotropic diffuse field, whereas a 2D horizontally isotropic field obeys $J_0(2\pi fd/c)$ (§5.1). Parts of the mathematics literature write $\operatorname{sinc}(x)$ for unnormalized $\sin x/x$; verify the factor $\pi$ before substituting |
| Signal-to-Noise Ratio (SNR) | Ratio of target signal power to noise power, usually expressed in dB via $10\log_{10}$; subtracting reference-channel input SNR from array-processed output SNR gives array SNR gain. Acoustic Echo Cancellation (AEC) separately uses Signal-to-Echo Ratio (SER) for near-end speech power over far-end echo power; always document the reference measurement point and averaging interval (§5.1, §6.1) |
| Decibel (dB) | Logarithmic scale expressing a physical ratio relative to a reference: power or energy ratios take $10\log_{10}$, whereas amplitude quantities such as sound pressure or voltage take $20\log_{10}$. The two formulas yield identical decibel numbers if and only if numerator and denominator share the same impedance proportionality where power scales with squared amplitude ([§0.1.2](00_math-foundations.md#sec-0-1-2), §16.3.1) |
| Fast Fourier Transform (FFT) | Divide-and-conquer fast algorithm computing the Discrete Fourier Transform (DFT) of an $N$-sample time frame across $N$ discrete frequency bins, reducing arithmetic complexity from $O(N^2)$ to $O(N\log N)$; STFT applies FFTs across sliding windowed frames (§2.5) |
| Deep Neural Network (DNN) | Parametric model composed of stacked linear projections and nonlinear activations trained on large-scale labeled or self-supervised audio corpora. Commonly deployed in array front-ends to predict time–frequency masks, DOA posterior distributions, or direct complex spectral mappings (§4.7, §5.9) |
| Far Field | Propagation regime where source range greatly exceeds array aperture so wavefronts approximate plane waves, inter-channel amplitudes nearly match, and steering depends solely on arrival direction; checked jointly via Fraunhofer distance $2D^2/\lambda$ and $r\gg D$ (§2.2) |
| Near Field | Propagation regime close to the array where spherical wavefront curvature and $1/r$ spreading amplitude differences cannot be ignored; steering depends on full 3D source coordinates and enables acoustic distance bubbles (§2.2, §15.3) |

#### Room Acoustics

| Term | Explanation |
|---|---|
| Room Impulse Response (RIR) | Under stationary source/microphone positions and linear time-invariant acoustic propagation, the complete time-domain signal received at a microphone in response to a unit impulse emitted at the source (comprising direct sound, early reflections, and late reverberation); linearly convolving a dry source signal with the RIR synthesizes the reverberant microphone observation (§2.4) |
| Reverberation Time ($T_{60}$) | Time in seconds required for indoor acoustic energy density to decay by $60\ \mathrm{dB}$ after a steady-state sound source is switched off; varies with room volume, boundary absorption materials, and measurement frequency band |
| Direct-to-Reverberant Ratio (DRR) | Energy ratio between the direct-path component of an RIR and the sum of all reflected/reverberant components; positive dB values indicate direct-path dominance, whereas negative dB values indicate reverberant energy exceeds direct sound |
| Speech Clarity Index ($C_{50}$) | Decibel ratio of impulse-response energy in the first $50\ \mathrm{ms}$ (direct sound plus beneficial early reflections) to late reverberation energy beyond $50\ \mathrm{ms}$; widely used alongside spatial-covariance principal eigenvalues for channel-quality selection in far-field multi-channel meeting ASR (§2.4, §17.3) |
| Critical Distance ($d_c$) | Source-to-receiver distance at which direct-path energy equals steady-state diffuse reverberant energy ($\mathrm{DRR}=0\ \mathrm{dB}$) for a given source directivity; under Sabine's approximation, $d_c\approx0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ where $Q_{\mathrm{dir}}$ is the source directivity factor, reducing to $0.057\sqrt{V/T_{60}}$ only for an omnidirectional source $Q_{\mathrm{dir}}=1$ (§2.4) |
| Image-Source Method (ISM) | Geometric room-acoustics simulation method replacing specular reflections off rigid or partially absorbing planar walls with free-space radiation from virtual mirror-image sources behind the walls (Allen & Berkley, 1979); forms the core shoebox engine of `pyroomacoustics` |
| Diffuse Noise Field | Idealized statistical sound-field model in which acoustic energy arrives with uniform average power and random phase from all spatial directions without a dominant propagation vector. Late room reverberation tails are well approximated as spherically diffuse, whereas localized turbulent wind noise across a microphone windscreen has an extremely short correlation length and does NOT obey acoustic diffuse-field coherence |

#### Adaptive Filtering, Enhancement, and Separation

| Term | Explanation |
|---|---|
| Least Mean Squares (LMS) | Simplest stochastic-gradient adaptive filter with $O(L)$ per-sample cost; converges slowly on colored speech excitations and requires input-power-dependent step-size tuning ([§5.6](05_beamforming.md#sec-5-6), [§6.1](06_aec.md#sec-6-1)) |
| Normalized Least Mean Squares (NLMS) | Normalizes the LMS step size dynamically by current input-frame energy $\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{NLMS}}$, stabilizing convergence across wide speech level swings; workhorse of real-time AEC and GSC ([§5.6](05_beamforming.md#sec-5-6), [§6.1](06_aec.md#sec-6-1)) |
| Recursive Least Squares (RLS) | Whitens colored excitations via forgetting factor $\lambda$ and recursive inversion of the input correlation matrix, converging faster than NLMS at higher compute and numerical-stability cost ([§6.6](06_aec.md#sec-6-6)) |
| Frequency-Domain Kalman Filter (FDKF) | Embeds a state-space model inside partitioned-block frequency-domain adaptive filtering to regulate per-bin step sizes dynamically, unifying double-talk robustness with fast path tracking ([§6.6](06_aec.md#sec-6-6)) |
| Affine Projection Algorithm (APA) | Projects updates onto the affine subspace spanned by the most recent $K$ time-domain sample observations (projection order $K$, distinct from PBFDAF partition count $P$) to accelerate decorrelation on colored speech relative to single-step NLMS ([§6.6](06_aec.md#sec-6-6)) |
| Weighted Power Minimization Distortionless Response (WPD) | Unified convolutive beamformer combining multi-channel WPE late-reverberation prediction and distortionless spatial filtering inside one joint quadratic objective; under fixed steering and shared variance weights, it factors equivalently into MIMO-WPE cascaded with weighted MPDR ([§7.6](07_wpe-dereverberation.md#sec-7-6), [E07-07](07_wpe-dereverberation.md#e07-07)) |
| Multiple-Input/Output Inverse Theorem (MINT) | A single microphone usually cannot stably invert room reverberation because room zeros fall outside the unit circle, yet multiple microphones can combine finite filters into a clean dry impulse as long as all channels share no common blind spot (common zero). Formally, write the finite room transfer functions as polynomials in the delay variable $q=z^{-1}$: a causal FIR bank can produce an undelayed unit impulse when the channels have no zero shared by all, including at $q=0$; a delayed target can preserve a shared pure delay. Nearly shared roots or small changes in the paths can amplify noise, which motivates regularized inversion with $\varepsilon_{\mathrm{MINT}}$ ([§7.6](07_wpe-dereverberation.md#sec-7-6), [E07-16](07_wpe-dereverberation.md#e07-16)) |
| Musical Noise | Isolated random narrowband spectral peaks left behind by classical spectral subtraction or overly aggressive real masking under fluctuating noise-power estimates, perceived after inverse STFT as twinkling water-droplet or metallic tonal artifacts (§5.7) |
| Blind Source Separation (BSS) | Family of methods recovering individual sources from multichannel mixtures without known mixing channels or prior target clues, spanning ICA, IVA, AuxIVA, ILRMA, and MNMF ([§8.1](08_speech-separation.md#sec-8-1)–[§8.3](08_speech-separation.md#sec-8-3)) |
| Independent Component Analysis (ICA) | Estimates a per-bin demixing matrix $\mathbf{W}_f$ by maximizing non-Gaussian statistical independence; independent bin-wise solutions leave inter-frequency permutation ambiguity requiring external alignment (§8.3) |
| Independent Vector Analysis (IVA) | Bundles all frequency-bin complex components of each source into a single spherical joint distribution vector so cross-frequency permutation consistency is enforced directly by the source prior (§8.3) |
| Non-negative Matrix Factorization (NMF) | Approximates a non-negative magnitude or power spectrogram as the product of a low-rank spectral basis dictionary matrix $\mathbf T_n$ and a temporal activation matrix $\mathbf H_n$; single-channel NMF carries no spatial phase information and does not by itself yield a multi-channel spatial demixing filter ([§8.3](08_speech-separation.md#sec-8-3)) |
| AuxIVA | Auxiliary-function-based (Majorization–Minimization) tuning-free iterative solver for Independent Vector Analysis; after outputting separated complex spectra, projection-back rescaling is still required to restore physical reference-microphone units ([§8.3](08_speech-separation.md#sec-8-3)) |
| Independent Low-Rank Matrix Analysis (ILRMA) | Unifies a determined linear spatial demixing model (AuxIVA) with per-source low-rank NMF power spectral models under a single joint negative log-likelihood objective optimized via alternating updates ([§8.3](08_speech-separation.md#sec-8-3)) |
| Multichannel NMF (MNMF) | Fits both an NMF time–frequency power spectrogram and a full-rank spatial covariance matrix per source, reconstructing spatial source images via multichannel Wiener filtering. Note that writing down an underdetermined mixture likelihood does not guarantee practical parameter identifiability from finite observations ([§8.3](08_speech-separation.md#sec-8-3)) |
| FastMNMF | Standard MNMF spends heavy compute inverting large per-source spatial matrices at every bin; FastMNMF assumes all sources' spatial matrices can be diagonalized together in one shared coordinate frame, turning matrix inversions into fast scalar divisions. Formally, it constrains all sources' spatial covariance matrices at each frequency bin to be jointly diagonalizable by a shared nonsingular transformation matrix; optimizing that diagonalizer must retain the log-determinant Jacobian term in the likelihood ([§8.3](08_speech-separation.md#sec-8-3) and E08-18–E08-19) |
| Complex Angular Central Gaussian Mixture Model (cACGMM) | Strips away loudness swings from each time–frequency snapshot so only inter-microphone directional ratios remain, then clusters those directional vectors to assign every cell softly to the best-matching talker. Formally, it models unit-norm-normalized multi-channel complex directional vectors via a mixture distribution and uses the EM algorithm to estimate per-source time–frequency posterior masks; directional normalization removes absolute acoustic power scaling ([§8.4.2](08_speech-separation.md#sec-8-4-2)) |
| Continuous Speech Separation (CSS) | Segments long streaming audio into overlapping sliding windows, separates each window independently, and aligns output permutation $\pi$ across consecutive windows before stitching; requires coordinating overlap-region identity matching, amplitude scaling, and phase continuity ([§8.6](08_speech-separation.md#sec-8-6)) |
| Target Speaker Extraction (TSE) | Extracts solely a designated talker from multi-speaker mixtures by conditioning on an enrolled voiceprint embedding, spatial zone/distance bubble, or visual lip-motion clue ([§8.6](08_speech-separation.md#sec-8-6), [Extended Topic IV §15.1](15_target-extraction-diarization.md#sec-15-1)) |
| Feature-wise Linear Modulation (FiLM) | Projects a target conditioning embedding into channel-wise affine scale $\vec{\gamma}$ and bias $\vec{\beta}$ vectors to modulate backbone features via $\vec{\gamma}\odot\mathbf H+\vec{\beta}$ ([Extended Topic IV §15.2](15_target-extraction-diarization.md#sec-15-2)) |
| Transform-Average-Concatenate (TAC) | Core cross-channel interaction building block for array-geometry-agnostic and variable-microphone-count front-ends: each channel passes through a shared transform, averages permutation-invariantly across active channels, and concatenates back onto each channel for permutation-equivariant outputs; variable-length batch zero-padding requires valid-channel masking ([§17.3](17_appendix-guide.md#sec-17-3), [E17-09](17_appendix-guide.md#e17-09)) |
| Permutation Invariant Training (PIT) | Supervised training objective for separation networks: evaluates utterance-level loss across all output channel permutations $\pi$ and backpropagates gradients through the minimum-error assignment; single-window PIT alone does not maintain consistent speaker-to-slot assignment across long multi-window streams (§8.1) |
| Convolutive-Transfer-Function Invariant SDR (CI-SDR) | Whereas standard SI-SDR penalizes even a one-sample shift or mild tonal tilt as severe distortion, CI-SDR allows a tiny linear filter to align the reference before scoring so only audible leakage and artifacts are penalized. Formally, it extends SI-SDR's scalar projection to orthogonal projection onto a short causal FIR Toeplitz subspace, tolerating benign fractional delays and short linear equalization in multi-channel and reverberant separation benchmarks ([§8.5](08_speech-separation.md#sec-8-5)) |
| Distributed Adaptive Node-Specific Signal Estimation (DANSE) | Distributed array algorithm in which each node broadcasts only low-dimensional linearly compressed local signals to neighbors while iteratively updating its receive combination weights $\vec{h}_u$. Algorithmic parameter-update asynchrony and hardware crystal sampling-clock asynchrony are two completely distinct physical phenomena requiring separate remedies ([Extended Topic II](13_distributed-enhancement.md)) |
| Generalized Eigenvalue Decomposition (GEVD) | Acts like putting on glasses that flatten background noise to uniform brightness before spotting the strongest target direction, splitting the mixture into clean principal components in the noise metric. Formally, it jointly diagonalizes mixture and noise spatial covariances in the metric of the noise covariance: GEVD-MWF performs low-rank target covariance reconstruction from dominant generalized eigenvectors to robustify Wiener filtering, distinct from the GEV beamformer that directly maximizes output SNR ([Extended Topic II §13.12](13_distributed-enhancement.md#sec-13-12)) |
| Speaker Diarization | Answers "who spoke when" across a multi-party recording; hard single-label clustering faces a positive theoretical error lower bound whenever speech overlaps ([Extended Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)) |
| Diarization Error Rate (DER) | Sum of missed speech, false alarm, and speaker confusion durations divided by total positive reference speaker duration; legitimate DER can exceed $100\%$ under heavy false alarms ([Extended Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)) |
| End-to-End Neural Diarization (EEND) | Including dynamic-attractor EEND-EDA, frames diarization as multi-label frame-wise binary classification to handle overlapped speech beyond single-label clustering bounds ([Extended Topic IV §15.4](15_target-extraction-diarization.md#sec-15-4)) |
| Target-Speaker Voice Activity Detection (TS-VAD) | Emits parallel multi-speaker frame-wise overlap activity posteriors from speaker embeddings and spatial–spectral cues, often feeding GSS beamforming ([Extended Topic IV §15.5](15_target-extraction-diarization.md#sec-15-5)) |
| Serialized Output Training (SOT) | Trains an end-to-end ASR decoder to emit overlapped multi-speaker transcripts sequentially separated by speaker-change tokens without explicit multi-stream waveform separation ([Extended Topic IV §15.7](15_target-extraction-diarization.md#sec-15-7)) |
| Diarization-Conditioned Whisper (DiCoW) | Injects frame-level speaker diarization activity masks into Whisper encoder representations for conditioned end-to-end target-speaker transcription ([Extended Topic IV §15.7](15_target-extraction-diarization.md#sec-15-7)) |

#### Beamforming and Array Metrics

| Term | Explanation |
|---|---|
| Steering Vector $\vec{a}(\theta)$ | At a given frequency and source direction (or near-field coordinate), the $M$-dimensional column vector of complex transfer responses across microphones relative to the reference point; contains pure propagation phase shifts for an ideal unbaffled far-field omnidirectional array, and both inter-channel amplitude ratios and phase differences for near-field spherical waves or baffled measured manifolds (§2.3) |
| Uniform Linear Array (ULA) | Spaces microphones evenly along a straight line; analytically transparent but subject to 3D cone-of-confusion ambiguity around the array axis and endfire broadening ([§3.1](03_array-geometry.md#sec-3-1)) |
| Uniform Circular Array (UCA) | Spaces microphones evenly around a circle to deliver nearly uniform $360^\circ$ horizontal azimuth coverage in smart speakers and conference devices ([§3.2](03_array-geometry.md#sec-3-2)) |
| Beam Steering | Compensating inter-microphone propagation delays or phase shifts according to a candidate look direction's steering vector so that the mainlobe points toward the desired spatial direction |
| Mainlobe and Sidelobe | Respectively, the high-gain central lobe containing the look direction on a beampattern and secondary local peaks outside the mainlobe; window tapers trade wider mainlobes for lower sidelobes (Fig. 7a, §5.2) |
| Spatial Null | Deep directional notch on a beampattern where response magnitude approaches zero; adaptive beamformers (MVDR, LCMV) place nulls on point interferers to minimize output interference power (Fig. 7a, §5.4) |
| Grating Lobe | Spatial aliasing lobe equal in height to the mainlobe caused by inter-element spacing violating the spatial Nyquist criterion; occurs in ULAs at high frequencies or wide steering angles, rendering true and aliased directions indistinguishable by linear spatial filtering (§2.6, Fig. 7b) |
| White Noise Gain (WNG) | Ratio of output SNR to single-channel input SNR under spatially uncorrelated equal-variance white sensor noise; subject to $\vec{w}^H\vec{a}=1$ under unit-modulus steering, equal-weight DSB attains the maximum possible WNG of $10\log_{10}M\ \mathrm{dB}$ (§2.6) |
| Directivity Index (DI) | Decibel ratio of beamformer power response in the look direction to its average power response over an isotropic diffuse noise field; always state whether the 3D spherical or 2D horizontal diffuse-field convention is used (§2.6) |
| Half-Power Beamwidth (HPBW) | Angular span between the $-3\ \mathrm{dB}$ (half-power) crossings flanking the mainlobe peak; report explicitly as unclosed whenever either side never drops below $-3\ \mathrm{dB}$ across the scanned domain (§2.6, §5.2) |
| Side-Lobe Level (SLL) | Decibel height of the highest secondary peak relative to the mainlobe peak; report explicitly as absent when no local secondary peak exists over the scanned angular domain (§2.6, §5.2) |
| Cramér–Rao Lower Bound (CRLB / CRB) | Draws a physical precision ceiling telling you the tightest accuracy any unbiased estimator can possibly reach for a given microphone count, snapshot duration, and SNR—no tuning can beat it under the same model. Formally, under a specified observation probability model and regularity conditions, it gives the matrix lower bound on the error covariance of any unbiased parameter estimator; altering noise statistics, nuisance parameters, or estimator bias changes the bound itself ([§2.6.6](02_basics-signal-model.md#sec-2-6-6), [§4.8.2](04_doa-estimation.md#sec-4-8-2)) |
| Delay-and-Sum Beamformer (DSB) | Foundational data-independent spatial filter that aligns inter-channel propagation delays or phase shifts toward the look direction before averaging. It maximizes white noise gain and tolerates calibration error well, though its mainlobe is broad and it cannot adaptively null point interferers ([§5.2](05_beamforming.md#sec-5-2)) |
| Minimum Variance Distortionless Response (MVDR) | Adaptive beamformer minimizing output noise (or interference-plus-noise) variance subject to the linear distortionless constraint $\vec{w}^H\vec{a}=1$; in reverberant rooms, free-field steering vectors are commonly replaced by target early Relative Transfer Functions (§5.4) |
| Minimum Power Distortionless Response (MPDR) | Adaptive beamformer minimizing total observed output power $\vec{w}^H\mathbf{R}_{xx}\vec{w}$ subject to $\vec{w}^H\vec{a}=1$. It coincides with MVDR given exact steering, a rank-one target uncorrelated with interference plus noise, and $\mathbf R_{nn}\succ\mathbf 0$. When the true and nominal steering vectors are noncollinear, the target component can cause self-cancellation. Diagonal loading can reduce it ([§5.4](05_beamforming.md#sec-5-4), [E05-08](05_beamforming.md#e05-08)) |
| Linearly Constrained Minimum Variance (LCMV) | Adaptive beamformer minimizing output noise variance subject to multiple linear equality constraints $\mathbf C^H\vec w=\vec f$ (e.g., passing the target while nulling known interferer bearings); observe conjugation $f_k=g_k^*$ and 1 complex DOF consumed per independent constraint ([§5.5](05_beamforming.md#sec-5-5), [§16.3.2](#sec-16-3-2)) |
| Generalized Sidelobe Canceller (GSC) | Decomposes a linearly constrained beamformer into a fixed distortionless branch and an adaptive sidelobe-cancelling branch behind blocking matrix $\mathbf B$ ($\mathbf B^H\vec a(\theta_0)=\vec 0$), enabling unconstrained online adaptive updates with leakage gating under steering mismatch ([§5.6](05_beamforming.md#sec-5-6)) |
| Multichannel Wiener Filter (MWF) | Minimizes mean-square error between beamformer output and the target speech image $s_r=\vec{e}_r^H\vec{s}$ at reference microphone $r$; under a rank-1 single-point target it factors into distortionless MVDR cascaded with a single-channel Wiener post-filter ([§5.5.1](05_beamforming.md#sec-5-5-1)) |
| Speech Distortion Weighted MWF (SDW-MWF) | Generalized MWF (Eq. (5-13)) governed by trade-off weight $\mu_{\mathrm{SDW}}>0$ balancing noise reduction against speech distortion; strictly positive-definite $\mathbf{R}_{nn}$ suffices to guarantee weights vanish as $\mu\to\infty$ ([§5.5.1](05_beamforming.md#sec-5-5-1), [E05-11](05_beamforming.md#e05-11), [E16-08](#e16-08)) |
| Relative Transfer Function (RTF) | Complex ratio of each microphone channel's target acoustic transfer function to that of a designated reference microphone; depending on estimation window length, an RTF captures both direct sound and early reflections, matching physical room images more faithfully than an anechoic plane-wave vector (§5.4) |
| Diagonal Loading | Adding positive constants to the main diagonal of a sample covariance matrix prior to inversion to curb condition number and improve robustness against steering mismatch and finite-snapshot estimation error. Under Rule N6, absolute loading is written $\mathbf{R}+\varepsilon\mathbf{I}$ (same units as $\mathbf{R}$), while relative loading is $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ ($\alpha_{\mathrm{dl}}$ dimensionless, $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$, scale-invariant condition number and weights; §5.4, §16.3.3) |
| Coherent Sources | Multiple wave arrivals at the same frequency that are deterministic complex scalar multiples of one another (e.g., direct sound plus a strong specular wall reflection), causing rank deficiency in the source covariance matrix and breaking standard MUSIC's full-rank signal-subspace premise; rank can be restored on ULAs of sufficient size via spatial smoothing (§4.6) |
| Spatial Smoothing | In Chapter 4, partitioning a ULA into overlapping subarrays and averaging their second-order covariances to decorrelate coherent arrivals at the cost of reduced effective aperture (entries scale as squared amplitude); in Chapter 3 difference-coarray smoothing, forming outer-product matrices from fourth-order virtual-lag statistics (entries scale as fourth power of amplitude)—do not conflate their input statistics or physical premises ([§4.6](04_doa-estimation.md#sec-4-6), [§3.3](03_array-geometry.md#sec-3-3)) |
| Difference Coarray | Collects every pairwise spacing vector between physical microphones and lines them up into a longer "virtual array" in second-order correlation space to resolve more sources than physical mics. Formally, it is the set of all signed spatial vector differences $\vec{r}_m-\vec{r}_{m'}$ between physical sensor coordinates; under mutually uncorrelated quasi-stationary sources and matched gains, rearranging second-order cross-correlations synthesizes a higher-dimensional virtual ULA covariance, though symmetric positive/negative lag span should not be misread as doubling physical aperture (§3.3) |
| Generalized Eigenvalue (GEV) Beamformer | Maximizes the output target-to-noise generalized Rayleigh quotient (output SNR) directly by solving for the principal generalized eigenvector, typically paired with Blind Analytic Normalization (BAN) post-filtering behind neural mask estimators (§5.9) |
| Blind Analytic Normalization (BAN) | Real scalar post-filter cascaded behind a GEV beamformer to remove arbitrary eigenvector scaling and blindly restore array RMS magnitude gain across frequencies. Because it corrects magnitude only, arbitrary per-bin phase shifts remain and can distort time-domain waveforms ([§5.9](05_beamforming.md#sec-5-9), Fig. 68) |
| Guided Source Separation (GSS) | Meeting separation framework (§8.4). Speaker activity intervals constrain the cACGMM components and help align their identities across frequencies. The estimated masks weight the target and interference covariances for beamforming. In [Extended Topic IV §15.5](15_target-extraction-diarization.md#sec-15-5), the frame-level simplification multiplies TS-VAD marginal probabilities to estimate the target-only weight $m_{c,\ell}^{\mathrm{tar}}$, assuming speaker activities are conditionally independent given the observed features |
| W-Disjoint Orthogonality (WDO) | When two people speak at once, most tiny tiles on a fine time–frequency spectrogram are dominated by only one voice—like two drawings occupying different pixels—so per-tile masking can separate them. Formally, it assumes high-energy STFT supports of distinct speech sources rarely overlap, which is strictly stronger than inner-product orthogonality (for example, $[1,1]$ and $[1,-1]$ have zero inner product yet non-disjoint support at both coordinates) and weakens under heavy reverberation or dense overlap (§8.6; see [Yılmaz & Rickard, 2004](https://doi.org/10.1109/TSP.2004.828896)) |
| FOA / HOA (First- and Higher-Order Ambisonics) | Spherical-harmonic representation of a local 3D sound field: First-Order Ambisonics (FOA) combines omnidirectional pressure $W$ with three orthogonal dipoles $X,Y,Z$ (ACN order $[W,Y,Z,X]$), while Higher-Order Ambisonics (HOA) extends to higher orders for sharper spatial selectivity—Chapter 14 writes the maximum HOA order as $N$ ($(N+1)^2$ channels) and reserves $L$ for loudspeaker count, while single-section derivations or Chapter 5 also write maximum order as $L$ ([Extended Topic III §14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| Directional Audio Coding (DirAC) | Splits the surrounding sound field in every frequency band into two accounts—direct sound coming from a clear bearing and diffuse ambiance arriving from all around—and renders each separately. Formally, it is a parametric spatial audio representation estimating instantaneous active intensity, energy density, DOA, and diffuseness $\psi\in[0,1]$ from FOA pressure and velocity to synthesize direct and diffuse streams ([Extended Topic III §14.4](14_spatial-wearable-arrays.md#sec-14-4)) |
| Binaural Signal Matching (BSM) | Linearly combines microphone signals from an irregular wearable array (such as smart glasses) to approximate target-ear HRTFs via $\mathbf H^H\vec w_e\approx\vec p_e^*$ ([Extended Topic III §14.5](14_spatial-wearable-arrays.md#sec-14-5)) |
| Magnitude Least Squares (MagLS) | High-frequency BSM criterion relaxing absolute phase via alternating phase projection to avoid severe directional magnitude notches caused by spatial phase wrapping ([Extended Topic III §14.6](14_spatial-wearable-arrays.md#sec-14-6)) |
| Interaural Coherence (IC) | Normalized cross-correlation magnitude between left- and right-ear background fields; binaural MVDR collapses background IC toward $1$ ("in-head collapse"), mitigated by mixing reference-mic signals with factor $\beta$ ([Extended Topic III §14.7](14_spatial-wearable-arrays.md#sec-14-7)) |
| Acoustic Distance Bubble | Second-order spatial difference beamformer exploiting spherical wavefront curvature inside the Fraunhofer far-field boundary (Fresnel quadratic-phase curvature criterion) $r_F=2D^2/\lambda$ to null co-directional far-field plane waves while passing a nearby talker; requires guarding against $d^4$ WNG collapse on miniature apertures at low frequencies ([Extended Topic IV §15.3](15_target-extraction-diarization.md#sec-15-3)) |

#### Acoustic Imaging and Spatial Analysis

| Term | Explanation |
|---|---|
| Cross-Spectral Matrix (CSM) | Hermitian matrix $\hat{\mathbf{R}}$ formed in acoustic imaging by averaging multi-channel complex snapshot outer products over a fixed frequency band; Diagonal Removal (DR) is commonly applied to suppress uncorrelated wind and sensor self-noise, though zeroing the diagonal can break positive semidefiniteness ([§12.3](12_acoustic-imaging.md#sec-12-3)) |
| Point Spread Function (PSF) | Spatial power response matrix $P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$ produced across all scan grid points $i$ by an isolated unit-strength point source at grid point $j$ under fixed scanning weights, governing mainlobe broadening and sidelobe leakage in a conventional dirty map ([§12.4](12_acoustic-imaging.md#sec-12-4)) |
| DAMAS (Deconvolution Approach for the Mapping of Acoustic Sources) | Solves the non-negative linear system $\mathbf{P}\vec{q}\approx\vec{b}$ ($\vec{q}\ge\vec{0}$) via non-negative Gauss–Seidel iterations, deconvolving PSF sidelobes out of the dirty map $\vec{b}$ to recover uncorrelated source mean-square strength distributions ([§12.5](12_acoustic-imaging.md#sec-12-5)) |
| CLEAN-SC (CLEAN based on Spatial Source Coherence) | Iteratively locates the peak of the current dirty map and strips away the peak together with its **empirically measured spatially coherent sidelobes** directly from the measured CSM, improving tolerance to modest manifold mismatch over ideal-PSF methods while remaining bounded by spatial resolution and coherent-source cancellation ([§12.8](12_acoustic-imaging.md#sec-12-8)) |
| Covariance Matrix Fitting (CMF) | Bypasses dirty-map projection to invert source powers directly by minimizing $\|\hat{\mathbf{R}}-\mathbf{A}\operatorname{diag}(\vec{q})\mathbf{A}^H\|_F^2$—equivalently $\|\operatorname{vec}(\hat{\mathbf{R}})-(\mathbf{A}^*\diamond\mathbf{A})\vec{q}\|_2^2$ via the Khatri–Rao dictionary—subject to $\vec{q}\ge\vec{0}$ ([§12.7](12_acoustic-imaging.md#sec-12-7)) |
| Non-Negative Least Squares (NNLS) | Minimizes quadratic error $\|\mathbf{H}\vec{q}-\vec{y}\|_2^2$ subject to $\vec{q}\ge\vec{0}$; its optimum obeys KKT complementarity conditions ensuring physically non-negative inverted powers, serving as the core convex subproblem across DAMAS, CMF, and spectral decompositions ([§18.4.2](18_appendix-advanced-math.md#sec-18-4-2), [§12.5](12_acoustic-imaging.md#sec-12-5)) |

#### Localization and Tracking

| Term | Explanation |
|---|---|
| Time Difference of Arrival (TDOA) | Defined throughout this monograph as $\tau_{ij}=t_i-t_j$, the signed arrival-time difference of a wavefront between microphones $i$ and $j$; forms the fundamental observable for far-field bearing estimation and near-field hyperbolic localization (§2.1) |
| Direction of Arrival (DOA) | Incidence angle of a sound source relative to the array coordinate frame (1D azimuth or 2D azimuth–elevation). Two-microphone TDOAs on compact consumer arrays typically span tens to hundreds of microseconds, mapping under the far-field plane-wave model to arrival angle via sensor spacing and sound speed (§4.1, §4.4) |
| Inter-channel Phase Difference (IPD) | Phase-angle difference $\angle(X_i X_j^*)$ between two microphones at a single time–frequency cell, commonly encoded via $(\cos\mathrm{IPD}, \sin\mathrm{IPD})$ when feeding neural separation, multi-channel TS-VAD, or VarArray front-ends to avoid phase-wrapping discontinuities (§4.2, §8.6, §15.5) |
| Interaural Time Difference (ITD) | Defined throughout this monograph as left-ear arrival time minus right-ear arrival time ($t_{\mathrm{L}}-t_{\mathrm{R}}$, positive for right-side sources); low-frequency fine-structure phase supplies primary ITD, supplemented by high-frequency envelope ITD ([Chapter 1 §1.2](01_problem-definition.md#sec-1-2)) |
| Interaural Level Difference (ILD) | Defined throughout this monograph as right-ear level minus left-ear level ($L_{\mathrm{R}}-L_{\mathrm{L}}$, positive for right-side sources); dominated by high-frequency head shadowing, with notable low-frequency ILD in the near field ([Chapter 1 §1.2](01_problem-definition.md#sec-1-2)) |
| Head-Related Transfer Function (HRTF) | Direction-dependent frequency-domain filtering imparted by the head, pinnae, and torso; directional spectral notches sculpted by the pinna provide crucial monaural cues for elevation perception and front–back disambiguation ([Chapter 1](01_problem-definition.md), HRTF subsection) |
| Cocktail Party Effect | Remarkable ability of human auditory perception to focus selective attention on a single talker amid competing conversations and ambient noise; corresponding machine array tasks span directional beamforming, blind source separation, and conditional target speaker extraction ([Chapter 1](01_problem-definition.md), §8.1) |
| GCC-PHAT | Generalized Cross-Correlation with Phase Transform weighting: normalizes non-zero cross-spectral bins to unit magnitude prior to inverse DFT and searches for the dominant peak over physically feasible delays. Strong room reflections, low SNR, harmonic periodicity, or zero-cross-spectrum bins can induce competing spurious peaks (§4.2, [E16-12](#e16-12)) |
| Steered Response Power with Phase Transform (SRP-PHAT) | Robust localization baseline accumulating pairwise GCC-PHAT values across all microphone pairs over a candidate directional or 3D spatial grid to locate the global energy maximum (§4.3) |
| Capon (Minimum-Variance Spatial Spectrum) | High-resolution spatial spectrum evaluating adaptive minimum-variance output power $1/(\vec a^H\hat{\mathbf R}^{-1}\vec a)$ across candidate bearings without requiring known source count, given an invertible or loaded covariance (§4.5) |
| MUSIC (Multiple Signal Classification) | Super-resolution subspace DOA estimator exploiting orthogonality between true steering vectors and the noise subspace; requires known source count $K<M$, full-rank source covariance (or spatial smoothing for coherent sources), and calibrated manifolds (§4.6) |
| ESPRIT (Estimation of Signal Parameters via Rotational Invariance Techniques) | Parametric subspace estimator solving algebraically for eigenvalues of the rotational invariance operator $\boldsymbol{\Psi}$ between shift-invariant subarrays without grid search, contingent on shift-invariant geometry (§4.6) |
| Sound Event Localization and Detection (SELD) | Jointly predicts active acoustic event class labels and their 3D spatial directions or ranges over time (core DCASE benchmark task, §17.2) |
| Activity-Coupled Cartesian DOA (ACCDOA) | Encodes class-wise event activity probability as the vector norm of a 3D unit direction vector, unifying SELD classification and direction regression in a single output branch (§4.7, §17.2) |
| Geometric Dilution of Precision (GDOP) | Factor quantifying how sensor geometry magnifies timing measurement jitter into position or angular error; small effective apertures, nearly collinear baselines, or endfire incidence inflate tiny TDOA perturbations into large localization errors (§4.4) |
| Voice Activity Detection (VAD) | Frame-level detector determining whether human speech is present, widely used to gate DOA outputs and control when noise versus target spatial covariance matrices are updated |
| Time–Frequency Mask | Soft membership weight or complex gain defined across cells of an STFT grid. May take real values in $[0,1]$ to weight snapshot outer-product accumulation for spatial covariance estimation, or multiply complex STFT spectra directly (with complex masks adjusting phase as well); implementations must state domain bounds and target operator explicitly (§5.9, §8.1, §8.4) |
| Innovation | Residual $\vec{\nu}_t$ in a Kalman filter formed by subtracting the predicted measurement (projected from the one-step-ahead state prediction) from the actual measurement received at step $t$; carries new observational information weighted by the Kalman gain to update the state estimate (§9.2) |
| Extended Kalman Filter (EKF) | Nonlinear Kalman variant that linearizes state-transition or measurement equations locally around the current estimate via first-order Jacobian matrices; vulnerable to truncation bias under strong nonlinearity (§9.2) |
| Unscented Kalman Filter (UKF) | Nonlinear Kalman variant propagating mean and covariance directly through nonlinear functions using deterministically chosen sigma points, typically reducing truncation bias over EKF while still requiring positive-definite covariance maintenance (§9.2) |
| Joint Probabilistic Data Association (JPDA) | Multi-target data-association filter updating tracks via soft marginal-probability weights over gated measurements, suited to clutter rejection for a known number of closely spaced targets (§9.3) |
| Multiple Hypothesis Tracking (MHT) | Multi-scan tracking framework maintaining and pruning a tree of measurement-to-track association hypotheses to defer hard decisions across track crossings and clutter (§9.3) |
| Labeled Multi-Bernoulli (LMB) Filter | Assigns every candidate talker in the room a numbered "ID card" and updates both whether that person is still present and where they are at every frame, eliminating post-hoc track stitching. Formally, it is a Random Finite Set multi-target tracker directly propagating labeled existence probabilities and spatial densities to maintain track identities natively (§9.3) |
| Track-Before-Detect (TBD) | Skips hard detection thresholding to accumulate weak low-SNR acoustic tracks directly across continuous spatial-spectrum likelihood surfaces over multiple frames (§9.3) |
| Cone of Confusion | A 1D uniform linear array senses only the projection cosine of wave propagation along the array axis, so identical inter-element delays sweep out a 3D cone of revolution around that axis; a 2D planar array exhibits mirror-image ambiguity between upper and lower hemispheres across the array plane—two distinct geometric ambiguities (§3.1) |
| Particle Resampling | Whenever effective particle count $N_{\mathrm{eff}}$ drops too low as a few particles monopolize weight, draws a new particle set randomly with replacement according to normalized weights and resets weights to $1/N_p$; high-weight particles have higher expected replication counts, via stochastic sampling rather than hard thresholding ([§9.2.4 Worked Example 9-2](09_source-tracking.md#sec-9-2-4)) |
| Probability Hypothesis Density (PHD) Filter | Instead of assigning fixed IDs as talkers enter and leave, maintains a continuously updated "crowd heat map" over space whose integral over any region tells you how many talkers are expected inside it. Formally, it propagates the first-order intensity function $D(\vec{x})$ of a multi-target point process within the Random Finite Set (RFS) framework; practical trackers extract state estimates from intensity peaks or Gaussian-mixture components, though local peak count does not identically equal true target cardinality (§9.3) |
| Optimal Sub-Pattern Assignment (OSPA) | A combined multi-target tracking scorecard that deducts points both for angular localization error and for missed or extra false tracks, judging accuracy and completeness in one number. Formally, it is a unified multi-target metric jointly penalizing spatial localization error and cardinality (missed-target or false-track) mismatches (§9.3.3, §10.5) |

#### Systems and Hardware

| Term | Explanation |
|---|---|
| Acoustic Echo Cancellation (AEC) | Feeds the known loudspeaker playback reference signal $x[n]$ into an adaptive filter to identify the loudspeaker-to-microphone acoustic echo path online and subtract the linear echo estimate $\hat{y}[n]$ from microphone capture $d[n]$ (§6.1) |
| Double-Talk Detection (DTD) | Real-time detector identifying simultaneous far-end loudspeaker playback and near-end user speech, freezing or throttling linear adaptive filter updates during double-talk so strong near-end speech does not corrupt converged echo weights ([§6.4](06_aec.md#sec-6-4)) |
| Echo Return Loss Enhancement (ERLE) | Decibel attenuation of pure acoustic echo power achieved by linear or full-chain AEC over a common evaluation window; measured on hardware recordings during far-end single-talk with a silent near end. During double-talk where pure echo and near-end speech cannot be isolated, avoid misreporting total mixture-to-residual power ratio as ERLE ([§6.9](06_aec.md#sec-6-9)) |
| Weighted Prediction Error (WPE) Dereverberation | Skips an early-reflection protection delay $\Delta$ in the STFT domain to linearly predict and subtract late reverberation tails from past multi-channel frames, alternating filter updates with time-varying early-speech variance estimation $\lambda_{nf}$ (§7.1) |
| Scale-Invariant Signal-to-Distortion Ratio (SI-SDR) | Orthogonal scalar projection of an estimate onto the clean target yielding a scale-invariant signal-to-residual energy ratio in dB; invariant to overall gain scaling yet sensitive to time shifts and linear filtering (§8.5, §10.5) |
| Short-Time Objective Intelligibility (STOI) | Compares short-time (~$384\ \mathrm{ms}$) octave-band temporal envelope correlations between clean and enhanced speech to output a $[0,1]$ intelligibility proxy (§10.5) |
| Perceptual Evaluation of Speech Quality (PESQ) | Intrusive ITU-T P.862 signal-level perceptual quality predictor (superseded by ITU-T P.863 / POLQA); serves as an objective proxy rather than human subjective listening (§10.5) |
| Word Error Rate (WER) | Sum of ASR substitution, deletion, and insertion errors divided by reference word count; primary end-to-end task metric for far-field recognition front-ends (§10.5) |
| Concatenated Minimum-Permutation WER (`cpWER`) | Concatenates all utterances per speaker and takes the minimum WER over speaker permutations, jointly scoring transcription accuracy and speaker attribution (§10.5, §15.7) |
| Time-Constrained Minimum-Permutation WER (`tcpWER`) | Adds a timestamp-overlap collar to `cpWER` to prevent cross-turn word borrowing over long recordings (core CHiME-8 metric; §10.5, §15.7) |
| Optimal Reference Combination WER (`ORC-WER`) | Finds the optimal assignment of reference utterances to output streams to evaluate pure content separation quality without penalizing cross-utterance stream switching (§11.2, §15.7) |
| Speaker-Attributed WER (`sa-WER`) | Scores per-speaker ASR outputs directly against known enrolled reference speaker identities without free permutation search (§15.7) |
| SDR / SIR / SAR (BSS Eval Metrics) | Classical three-way BSS Eval decomposition: Signal-to-Distortion, Signal-to-Interference, and Signal-to-Artifacts ratios. Legacy `bss_eval_sources` allows short FIR alignment filters on references, so report package versions and distinguish from SI-SDR (§10.5) |
| Sampling Rate Offset (SRO) | Relative sampling-rate mismatch $\varepsilon=(f_d-f_s)/f_s$ (usually in ppm) across devices driven by independent crystal oscillators, causing linearly accumulating time drift and frequency-domain phase rotation that destroys cross-device coherence and beam nulls; eliminated via hardware clock sync or continuous fractional-delay resampling (§10.2, §13.15) |
| Automatic Gain Control (AGC) | Dynamically adjusts output gain during active speech to stabilize loudness and prevent digital clipping; requires silence noise-floor gating and peak limiting, and should not be placed unlocked ahead of LTI-dependent AEC or linear beamforming stages ([§10.1](10_engineering-practice.md#sec-10-1), [§10.3.4](10_engineering-practice.md#sec-10-3-4)) |
| Q1.15 (16-Bit Signed Fixed-Point Format) | Standard 16-bit signed fixed-point format in audio DSPs: 1 sign bit plus 15 fractional bits mapping integers $X\in[-32768,32767]$ to $x=X/2^{15}\in[-1,\,1-2^{-15}]$. Products carry 30 fractional bits and require wide accumulation plus final rounding/saturation, while covariance squaring risks underflow on quiet far-field speech ([§10.4.1](10_engineering-practice.md#sec-10-4-1), [E10-05](10_engineering-practice.md#e10-05)) |
| MEMS Microphone | Miniature condenser or electret microphone fabricated on silicon dies via Micro-Electro-Mechanical Systems semiconductor processes, prized for compact footprint and tight reflow-soldering phase/gain matching across consumer and automotive arrays |
| Pulse Density Modulation (PDM) | High-oversampling ($1$–$3.072\ \mathrm{MHz}$) 1-bit digital microphone interface decimated to multi-bit PCM via on-chip CIC and halfband filters; two microphones can share one data line on opposite clock edges (§10.2) |
| Inter-IC Sound (I2S) | Synchronous two-channel serial PCM audio bus carrying bit clock, left/right word select, and serial data; multi-mic arrays scale across multiple data lanes or move to TDM (§10.2) |
| Time-Division Multiplexing (TDM) | Synchronous serial audio bus packing multiple PCM microphone channels (e.g., 4/8/16 slots) into one frame period; all array channels must lock onto a single shared master clock domain (§10.2) |
| A-Weighted Decibels (dBA) | Sound pressure level filtered through the IEC standard A-weighting curve approximating human ear low-frequency insensitivity; avoid comparing datasheet self-noise figures in dBA directly against unweighted linear dB SPL |
| Acoustic Overload Point (AOP) | Maximum input sound pressure level (typically specified at $1\ \mathrm{kHz}$ under rated supply voltage) at which microphone output Total Harmonic Distortion (THD) reaches a datasheet threshold such as $10\%$ (§10.2) |
| Array Aperture | Maximum physical span $D$ across the outer geometry of an array. Conventional beamwidth scales with $\lambda/D$ (up to geometry, steering angle, and taper factors), though aperture alone does not uniquely dictate ultimate DOA precision under subspace or nonlinear estimators ([§3.1](03_array-geometry.md#sec-3-1), [§2.6](02_basics-signal-model.md#sec-2-6)) |
| Array Manifold | Complete locus of steering vectors swept across all candidate directions (or near-field positions) at a fixed frequency, characterizing the full complex spatial response of an array; see §2.3 for free-field geometric manifolds and §3.4, §10.2 for anechoic-chamber measured manifolds incorporating enclosure diffraction |
| Audio Front-End (AFE) | Signal processing pipeline situated between physical microphone capture and downstream ASR, voice codecs, or acoustic event detection—typically cascading AEC, WPE dereverberation, beamforming, post-filtering, and automatic gain control (§10.1) |
| Double-Talk | Operating regime in which far-end loudspeaker playback and near-end user speech arrive at the microphones simultaneously. Because residual $e[n]$ contains strong near-end speech rather than pure echo-path modeling error, unthrottled adaptive updates cause weight divergence and distort near-end voice quality ([§6.4](06_aec.md#sec-6-4)) |
| Mean Opinion Score (MOS) | Arithmetic mean of human listener quality ratings collected under controlled protocols (such as ITU-T P.800 / P.808); non-intrusive neural MOS predictors provide approximate proxies valid only inside their training distributions (§10.5) |
| CHiME Challenge Series | Flagship international public benchmark series for far-field multi-channel speech recognition, separation, and diarization; task setups, array geometries, and baseline pipelines across editions are detailed in Appendix B §17.2 |
| Keyword Spotting (KWS) | Lightweight always-on recognition module listening for predefined wake words; tap-point selection, compute/power budgeting, and false-wake acceptance checks across standby versus playback states are covered in [§10.3.3](10_engineering-practice.md#sec-10-3-3), [§10.4.2](10_engineering-practice.md#sec-10-4-2), and [§10.7](10_engineering-practice.md#sec-10-7) |
| Bill of Materials (BOM) | Complete parts list and component quantities required to manufacture hardware at scale; BOM cost must be priced at target volume tiers, while tooling molds, production-line acoustic calibration tact time, and software licensing fees must be budgeted separately in total engineering cost (§11.1) |
| Head and Torso Simulator (HATS) | Electroacoustic measurement manikin equipped with standardized acoustic-impedance ear simulators, pinnae, and torso diffraction geometry; internal measurement microphones sit at reference planes representing eardrum pressure per [ITU-T P.58 (03/2023, §§3.1.3–3.1.5, 9.2)](https://www.itu.int/rec/T-REC-P.58/en) and [ITU-T P.57 (06/2021)](https://www.itu.int/rec/T-REC-P.57/en) (verified 2026-09-28) |
| Non-Linear Processing / Residual Echo Suppression (NLP / RES) | Frequency-domain gain or neural mask suppression stage cascaded behind linear AEC to attenuate residual echo left by micro-speaker harmonic distortion, enclosure vibration, or abrupt path changes; see [§6.5](06_aec.md#sec-6-5) for suppression-versus-double-talk trade-offs and [§6.8](06_aec.md#sec-6-8) for system architecture (distinguish NLP by context from Natural Language Processing) |
| Partitioned-Block Frequency-Domain Adaptive Filter (PBFDAF) | Slices a long acoustic echo impulse response into equal-length short partitions and executes block convolution and gradient updates via overlap-save (`OLSave`) FFTs, covering long room echo tails while maintaining low algorithmic block latency (§6.2) |
| Improved Proportionate NLMS (IPNLMS) | Distributes adaptive step sizes across taps in proportion to current tap magnitudes to accelerate convergence on sparse echo paths. Whereas original papers denote the mixing factor by $\alpha$, Chapter 6 writes $\kappa\in[-1,1]$: $\kappa=-1$ (with matched denominator $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$) reduces to uniform NLMS, $\kappa=1$ is pure proportionate updating (stalling from an all-zero initialization), and $\kappa=0$ balances uniform floor with sparse dominant taps (§6.6) |
| Comfort Noise Generation (CNG) | Injects low-level stationary noise shaped to match the ambient spectral envelope whenever post-filtering or AEC NLP suppresses silent intervals to near-digital-zero, preventing jarring "dead-air gating" pumping artifacts ([§6.5](06_aec.md#sec-6-5)) |
| Personalized AEC (pAEC) | Joint neural front-end conditioned on an enrolled user's speaker embedding to cancel far-end echo while simultaneously suppressing non-target bystander speech in the room; enrollment workflows and on-device biometric privacy safeguards are discussed in [§6.5](06_aec.md#sec-6-5) |
| Barge-In | Interactive scenario in which a near-end user speaks a wake word or voice command while a smart speaker or automotive head unit is playing loud TTS prompts or music; demands that AEC preserve utterance-initial syllables cleanly under negative SER so VAD and KWS trigger reliably (§6.5) |
| Weighted Terminal Coupling Loss (TCLw) | Core telecommunication certification metric quantifying full-path loudspeaker-to-microphone echo attenuation in hands-free terminals; pass thresholds, test stimuli, and convergence conditioning times must follow the specific standard governing the target market ([§6.9](06_aec.md#sec-6-9)) |
| Occlusion Effect (OE) | Sealing the ear canal boosts bone-conducted own-voice low frequencies inside the canal while shielding against external wind turbulence, enabling cross-modal own-voice fusion with outer microphones ([Extended Topic III §14.9](14_spatial-wearable-arrays.md#sec-14-9)) |
| Active Hear-Through | Replays outer-microphone ambient sound into the sealed ear canal in real time to restore environmental awareness; end-to-end latency must stay within hundreds of microseconds to prevent speech-band comb filtering against passive acoustic leakage ([Extended Topic III §14.10](14_spatial-wearable-arrays.md#sec-14-10)) |

<a name="sec-16-3"></a>

### 16.3 Frequently Used Mathematical and Numerical Quick-Reference Cards

This section focuses strictly on pure mathematical identities, complex-conjugation rules, and numerical library traps, distilling reference levels, complex-matrix and Wirtinger identities, regularization boundaries, and NumPy / SciPy / Acoular / BSM pitfalls into four compact cards. For domain-specific acoustic and array algorithm formulas (propagation, DOA, beamforming, AEC, WPE, tracking), see [Appendix B §17.5](17_appendix-guide.md#sec-17-5); full step-by-step proofs and worked derivations appear in [Chapter 0](00_math-foundations.md) ([§0.1](00_math-foundations.md#sec-0-1)–[§0.5](00_math-foundations.md#sec-0-5)) and [Appendix C](18_appendix-advanced-math.md) ([§18.1](18_appendix-advanced-math.md#sec-18-1)–[§18.6](18_appendix-advanced-math.md#sec-18-6)).

<a name="sec-16-3-1"></a>

#### 16.3.1 Decibels and Acoustic Units Quick-Reference Card

This monograph uses forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ uniformly: a time delay $x(t-\tau)$ produces frequency-domain phase shift $e^{-\mathrm{j}2\pi f\tau}$, and the far-field plane-wave steering component is $a_m=e^{-\mathrm{j}2\pi f\tau_{m1}}=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}$ (derivation in [§0.2.2](00_math-foundations.md#sec-0-2-2), §2.3). Under identical load impedance, power ratios take $10\log_{10}(P_2/P_1)$ while pressure/amplitude ratios take $20\log_{10}(|A_2|/|A_1|)$; for benchmark decibel scales and averaging pitfalls see [Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2).

Referenced engineering decibel scales carry explicit units and should not be subtracted or mixed across reference bases:

| Reference Scale | Defining Base | Practical Usage Note |
|---|---|---|
| **$\mathrm{dB\ SPL}$** | Airborne reference RMS pressure $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$ | Computes $20\log_{10}(p_{\mathrm{rms}}/p_{\mathrm{ref}})$; uncalibrated digital amplitudes cannot be labeled dB SPL |
| **$\mathrm{dBFS}$** | Digital full-scale peak (signed PCM16 full scale $32768$) | Always $\le 0\ \mathrm{dBFS}$; measures ADC clipping headroom and fixed-point dynamic range |
| **$\mathrm{dBA}$** | IEC A-weighting filter applied on top of dB SPL | Models low-frequency ear insensitivity; keep datasheet dBA self-noise separate from unweighted linear dB SPL |

<a name="sec-16-3-2"></a>

#### 16.3.2 Complex Matrix and Wirtinger Identities Quick-Reference Card

| Category | Core Identity / Closed-Form Solution | Preconditions & Full Derivation |
|---|---|---|
| Complex inner product & sample second moment | $\|\vec x\|_2^2=\vec x^H\vec x$<br>$\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^H$ | Complex squared norm requires conjugation; $\hat{\mathbf R}_{xx}=\hat{\mathbf C}_L$ iff batch sample mean $\bar{\vec x}=\vec 0$ (derivation in [§0.2.5](00_math-foundations.md#sec-0-2-5), [§0.5.1](00_math-foundations.md#sec-0-5-1)) |
| Circularly symmetric complex Gaussian exceptions | For zero-mean complex Gaussians, proper and circularly symmetric iff pseudo-covariance $\mathbb{E}[\vec z\vec z^\top]=\mathbf 0$ | Real-signal DFT DC ($k=0$) and even-length Nyquist ($k=N/2$) bins are real; nonzero variance implies nonzero pseudo-covariance (derivation in [§0.5.1](00_math-foundations.md#sec-0-5-1), §7.2) |
| Three Wirtinger gradient rules | $\frac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$, $\frac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$, $\frac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$ | $\mathbf R=\mathbf R^H$; write real constraint term $2\operatorname{Re}\{\lambda^*(\vec w^H\vec a-1)\}$ (derivation in [§0.4.1](00_math-foundations.md#sec-0-4-1)) |
| Orthogonal projection & OLS / GLS | $\mathbf P_{\mathcal R(\mathbf A)}=\mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H$<br>$\hat{\vec x}_{\mathrm{WLS}}=(\mathbf A^H\mathbf C^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C^{-1}\vec b$ | Full-column-rank $\mathbf A$, noise covariance $\mathbf C=\mathbf L\mathbf L^H\succ\mathbf 0$; Cholesky whitening $\mathbf W=\mathbf L^{-1}$ must left-multiply both $\mathbf A$ and $\vec b$ (derivation in [§0.3.1](00_math-foundations.md#sec-0-3-1), [§0.5.3](00_math-foundations.md#sec-0-5-3), [E16-15](#e16-15)) |
| MVDR / LCMV closed forms | $\vec w_{\mathrm{MVDR}}=\frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a}$<br>$\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | $\mathbf R\succ\mathbf 0$, full-column-rank $\mathbf C$; in $\mathbf C^H\vec w=\vec f$, target complex response $g_k=\vec w^H\vec c_k$ requires conjugation $f_k=g_k^*$ (derivation in [§0.4.2](00_math-foundations.md#sec-0-4-2), §5.4–§5.5) |
| Woodbury / Sherman–Morrison | $(\mathbf A+\mathbf U\mathbf C\mathbf V)^{-1}=\mathbf A^{-1}-\mathbf A^{-1}\mathbf U$<br>$\cdot(\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$<br>rank-1 $(\mathbf A+\vec u\vec v^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec v^H\mathbf A^{-1}}{1+\vec v^H\mathbf A^{-1}\vec u}$ | Preconditions: $\mathbf A\in\mathbb C^{M\times M}$, $\mathbf C\in\mathbb C^{K\times K}$, and $\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U$ are all invertible (rank-1 needs $1+\vec v^H\mathbf A^{-1}\vec u\ne 0$). Cuts online inversion from $O(M^3)$ to $O(M^2)$; periodically re-symmetrize $\frac{1}{2}(\mathbf P+\mathbf P^H)$ ([§0.3.4](00_math-foundations.md#sec-0-3-4)) |
| Column-major $\operatorname{vec}$ / Kronecker / Khatri–Rao | $(\mathbf B_1\otimes\mathbf A_1)(\mathbf B_2\otimes\mathbf A_2)=(\mathbf B_1\mathbf B_2)\otimes(\mathbf A_1\mathbf A_2)$<br>$\operatorname{vec}(\mathbf A\mathbf X\mathbf B^\top)=(\mathbf B\otimes\mathbf A)\operatorname{vec}(\mathbf X)$<br>$\operatorname{vec}(\mathbf A\operatorname{diag}(\vec q)\mathbf A^H)=(\mathbf A^*\diamond\mathbf A)\vec q$ | Unifies difference coarrays (§3.3), separable planar arrays (§5.5), and CMF imaging (§12.7); keep left-factor conjugation $\mathbf A^*$ (derivation in [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3)) |
| Unit quaternions & SLERP | $\mathbf R(\mathbf q)=(q_w^2-\lVert\vec q_v\rVert_2^2)\mathbf I_3+2\vec q_v\vec q_v^\top+2q_w[\vec q_v]_\times$<br>$\mathbf R(\mathbf q_2\circ_{\mathrm H}\mathbf q_1)=\mathbf R(\mathbf q_2)\mathbf R(\mathbf q_1)$<br>$\operatorname{SLERP}=\frac{\sin((1-t)\Omega)}{\sin\Omega}\mathbf q_0+\frac{\sin(t\Omega)}{\sin\Omega}\mathbf q_1$ | $\mathbf q=[q_w,\vec q_v^\top]^\top$ with unit norm $\lVert\mathbf q\rVert_2=1$ and double cover $\mathbf q\sim-\mathbf q$; $\circ_{\mathrm H}$ is the Hamilton product, $[\vec q_v]_\times$ is the skew-symmetric cross-product matrix, $t\in[0,1]$, and $\cos\Omega=\mathbf q_0^\top\mathbf q_1\ge 0$ selects the shortest arc (use normalized linear interpolation near $\Omega=0$; [§18.1.3](18_appendix-advanced-math.md#sec-18-1-3), §9.2.3, §14.3) |
| Polyphase & Noble identities | $H(z)=\sum_{p=0}^{D-1}z^{-p}E_p(z^D)$<br>$E(z^D)\!\to\!(\downarrow D)\equiv(\downarrow D)\!\to\!E(z)$<br>$(\uparrow U)\!\to\!E(z^U)\equiv E(z)\!\to\!(\uparrow U)$ | Moves qualifying filters to the low-rate side, cutting decimation-$D$ convolution MAC rate to $1/D$ (derivation in [§18.2.4](18_appendix-advanced-math.md#sec-18-2-4), §6.6.1, §10.2) |
| Schur-complement LMI & SDP | $\vec x^H\mathbf A\vec x\le t\;(\mathbf A\succ\mathbf 0)\Longleftrightarrow\begin{bmatrix}\mathbf A^{-1} & \vec x \\ \vec x^H & t\end{bmatrix}\succeq\mathbf 0$ | Converts convex quadratic/SOCP bounds to LMIs for robust beamforming & gridless ANM (derivation in [§18.3.2](18_appendix-advanced-math.md#sec-18-3-2), [§18.4.3](18_appendix-advanced-math.md#sec-18-4-3), §5.4, §12.11) |

For zero-padded finite-length complex sequences, this book defines discrete cross-correlation by conjugating the second sequence (derivation in [§0.2.3](00_math-foundations.md#sec-0-2-3), matching `scipy.signal.correlate`). Swapping inputs satisfies $R_{21}[q]=R_{12}^*[-q]$; if Channel 1 lags Channel 2 by $q>0$ samples, the magnitude peak lands at positive lag $q$ (worked check in [E16-12](#e16-12)):

$$R_{12}[q]=\sum_{n\in\mathbb{Z}}x_1[n]x_2^*[n-q].\tag{16-2}$$

<a name="sec-16-3-3"></a>

#### 16.3.3 Regularization, Pseudoinverse, and Condition-Number Scaling Quick-Reference Card

In least squares $\min_{\vec x}\|\mathbf A\vec x-\vec b\|_2^2$ (thin SVD $\mathbf A=\sum_i \sigma_i\vec u_i\vec v_i^H$) and adaptive covariance inversion, different regularizers and truncation operators exhibit distinct filter factors and physical units (complete SVD decoupling derivation in [§0.3.3](00_math-foundations.md#sec-0-3-3)):

$$\begin{aligned}
\hat{\vec x}_{\mathrm{TSVD}}
&=\sum_{\sigma_i>\rho\sigma_{\max}}\frac{\vec u_i^H\vec b}{\sigma_i}\vec v_i,\\
(\mathbf A^H\mathbf A+\delta\mathbf I)\hat{\vec x}_\delta
&=\mathbf A^H\vec b
\;\Longleftrightarrow\;
\hat{\vec x}_\delta=\sum_i\frac{\sigma_i}{\sigma_i^2+\delta}(\vec u_i^H\vec b)\vec v_i.
\end{aligned}\tag{16-3}$$

| Operator / Strategy | Parameter Units | Weak-Direction Mechanism | Typical Failure Boundary & Exercise |
|---|---|---|---|
| Absolute diagonal loading $\mathbf R+\varepsilon\mathbf I$ (MINT uses $\varepsilon_{\mathrm{MINT}}$) | Same units as $\mathbf R$ (Rule N6) | Uniform eigenvalue shift $+\varepsilon$ | Effective regularization strength shifts under overall input level scaling ([E16-09](#e16-09)) |
| Trace-relative loading $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ | Dimensionless ($\bar{\sigma}^2=\operatorname{tr}\mathbf{R}/M$) | Scales loading proportionally with mean channel power | Keeps weights and $\kappa_2$ scale-invariant; fails on all-zero silent frames $\operatorname{tr}\mathbf{R}=0$ without a positive floor ([E16-09](#e16-09)) |
| Truncated SVD (TSVD / `lstsq(rcond=ρ)`) | Relative cutoff $\rho$ dimensionless | Hard-zeroes $\sigma_i\le\rho\sigma_{\max}$ via a step filter factor | Do not treat dimensionless `rcond` as an additive Ridge parameter $\delta$ ([E16-11](#e16-11)) |
| Ridge (zeroth-order Tikhonov) | $\delta$ has units of $\mathbf A^H\mathbf A$ | Smooth soft shrinkage $\sigma_i^2/(\sigma_i^2+\delta)$ | Attenuates weak axes continuously rather than hard-zeroing; residual satisfies $\mathbf A^H\hat{\vec r}_\delta=-\delta\hat{\vec x}_\delta$ ([E16-11](#e16-11)) |
| Moore–Penrose pseudoinverse $\mathbf R^+$ | Depends on rank cutoff | Annihilates $\operatorname{null}(\mathbf R)$ directly | For singular $\mathbf R$ when target steering projects onto $\operatorname{null}(\mathbf R)$, $\mathbf R^+$ contradicts the true $\varepsilon\to 0^+$ MVDR limit ([E16-05](#e16-05)) |
| Explicit normal equations $\mathbf A^H\mathbf A$ vs. QR / SVD | — | For full-column-rank $\mathbf A$, explicit squaring inflates the condition number to $\kappa_2(\mathbf A^H\mathbf A)=\kappa_2(\mathbf A)^2$ | For $\kappa_2(\mathbf A)\gtrsim10^8$, roundoff may obscure weak directions in `float64` normal equations; prefer QR/SVD ([§0.3.3](00_math-foundations.md#sec-0-3-3)) |
| Total Least Squares (TLS) | Same scale as $[\mathbf A,\vec b]$ (no extra penalty) | SVD of augmented $[\mathbf A,\vec b]$ gives<br>$\hat{\vec x}_{\mathrm{TLS}}=-\vec v_{1:n,n+1}/v_{n+1,n+1}$ | Requires $\sigma_n(\mathbf A)>\sigma_{n+1}([\mathbf A,\vec b])$ or noise blows up near degeneracy; underpins TLS-ESPRIT ([§18.3.1](18_appendix-advanced-math.md#sec-18-3-1), §4.6) |
| Weyl & Davis–Kahan bounds | $\lVert\mathbf E\rVert_2$ and gap $\Delta_{\mathrm{gap}}$ share power units | $\lvert\lambda_i(\hat{\mathbf R})-\lambda_i(\mathbf R)\rvert\le\lVert\mathbf E\rVert_2$;<br>$\lVert\sin\Theta(\hat{\mathbf U}_s,\mathbf U_s)\rVert_2\le\lVert\mathbf E\rVert_2/\Delta_{\mathrm{gap}}$ | $\Delta_{\mathrm{gap}}=\lambda_K(\mathbf R)-\lambda_{K+1}(\hat{\mathbf R})>0$; as $\lVert\mathbf E\rVert_2$ approaches $\Delta_{\mathrm{gap}}$, the bound widens; actual subspace rotation still depends on perturbation direction ([§18.3.1](18_appendix-advanced-math.md#sec-18-3-1), §4.6) |

<a name="sec-16-3-4"></a>

#### 16.3.4 NumPy / SciPy Numerical Pitfalls Quick-Reference Card

Figure 177 brings together multi-channel STFT tensor layouts and the four numerical traps most likely to cause silent bugs in array-processing code:

![Figure 177: Multi-channel STFT tensor layouts and four frequent NumPy / SciPy numerical traps](../figures_en/fig177_stft_tensor_numpy_traps.png)

Start with Panel (a): the upper blue stack `(C, F, T)` stores one `F×T` spectrogram per microphone along the channel axis, convenient for per-channel filtering and plotting; calling `np.transpose(X, (1, 2, 0))` produces the lower green stack `(F, T, C)`, where each time–frequency cell directly exposes a `C`-dimensional spatial snapshot $\vec x[k,\ell]$. Per-frequency batch solvers such as WPE and blind separation also commonly use `(F, C, T)` via `np.swapaxes(X, 0, 1)`, so assert channel and bin sizes explicitly at module boundaries.

Panel (b) pairs four red-wrong versus green-right reference cards: Card 01 highlights `A.conj().T` instead of unconjugated `A.T`; Card 02 enforces weights of $1$ on DC and even-$N$ Nyquist bins and $2$ on interior bins when summing `rfft` one-sided energy—because a real signal's full DFT obeys conjugate symmetry $X[N-k]=X^*[k]$ (so each omitted negative bin carries the same squared magnitude as its positive twin, whereas self-conjugate DC and even-$N$ Nyquist have no separate negative mirror); Card 03 contrasts unscaled absolute loading against trace-relative loading with a silence floor; and Card 04 separates `np.cov` (which demeans and divides by $L-1$ by default) from the uncentered sample second moment `(X @ X.conj().T) / L`.

**Monograph Conjugation and Third-Party Library Pitfalls (NumPy / SciPy / Acoular / BSM)**:

| Common API / Library Convention | Implicit Default Behavior & Classic Pitfall | Correct Engineering Verification | Section or Exercise |
|---|---|---|---|
| Complex weights & conjugation polarity (`A.T` vs. `A.conj().T`) | NumPy `.T` omits conjugation, flipping steering phases and corrupting covariances; entering desired response $g_k=\vec w^H\vec c_k$ unconjugated into LCMV $\mathbf C^H\vec w=\vec f$ mirrors the target phase | Always use `A.conj().T` for Hermitian transpose, conjugate weights in $y=\vec w^H\vec x$, set $f_k=g_k^*$ in LCMV, and verify complex phase on a $2\times 2$ toy case | [§16.3.2](#sec-16-3-2), [E16-10](#e16-10) |
| `np.fft.fftfreq` vs. `rfftfreq` | Upper half of a full two-sided DFT stores negative frequencies (last bin $k=N-1$ is $-f_s/N$); even-$N$ Nyquist bin $k=N/2$ is labeled $-f_s/2$ two-sided vs. $+f_s/2$ one-sided; real signals satisfy conjugate symmetry $X[N-k]=X^*[k]$, so `rfft` drops the redundant negative half | Map signed frequencies via Eq. (16-1); do not read trailing indices as $> f_s/2$; in one-sided Parseval energy sums, weight unique self-conjugate DC and even-$N$ Nyquist bins by $1$ and every interior bin (carrying an omitted conjugate twin) by $2$ | [E16-06](#e16-06) |
| STFT axis order `(C, F, T)` / `(F, C, T)` / `(F, T, C)` | Default tutorial STFT interface outputs `(C, F, T)`, whereas WPE and separation solvers often expect `(F, C, T)` and snapshot views use `(F, T, C)`; mixing them silently swaps channels with bins | Call `np.swapaxes(X, 0, 1)` or `np.transpose(X, (1, 2, 0))` explicitly across module boundaries and assert dimensions match physical channel and bin counts | [§16.1](#sec-16-1), Fig. 177 |
| `np.cov(X)` vs. sample second moment | `np.cov(X)` subtracts the sample mean and divides by $L-1$ by default, differing from the uncentered second moment $\frac{1}{L}\mathbf X\mathbf X^H$ and capping rank at $\min(M,L-1)$ under few snapshots | Decide explicitly whether mean subtraction matches the signal model; compute uncentered moments via `(X @ X.conj().T) / L` and check the rank-1 gap $\bar{\vec x}\bar{\vec x}^H$ | [E16-02](#e16-02), Fig. 177 |
| `np.linalg.eigh(A)`<br>`UPLO='L'` or `UPLO='U'` | Uses the triangle selected by `UPLO` (lower by default) and treats the imaginary parts of the diagonal as zero | Check Hermitian error $\|\hat{\mathbf R}-\hat{\mathbf R}^H\|_F$ using a scale-aware rounding tolerance, then compute the spectrum of the checked matrix and assess positive semidefiniteness | [E16-13](#e16-13) |
| `np.linalg.lstsq(A, b, rcond=...)` | Returns an empty `residuals` array `[]` whenever $m\le p$ or the matrix is numerically rank-deficient (even when true residual is non-zero) | Do not read `residuals == []` as zero error; always recompute $\|\mathbf A\hat{\vec x}-\vec b\|_2$ explicitly and keep dimensionless `rcond` distinct from Ridge penalty $\delta$ | [E16-11](#e16-11) |
| `scipy.special.logsumexp(x, axis=...)` | Exponentiating finite log scores before summing can overflow, for example in $\log(e^{1000}+e^{999})$ | Reduce over candidates using $m+\log\sum_i e^{x_i-m}$ with $m=\max_i x_i$ (giving about $1000.3133$); for masked candidates, ensure at least one finite score per group before normalizing | [Chapter 8, §8.4](08_speech-separation.md#sec-8-4) |
| `R.ravel()` vs. `R.ravel(order='F')` | NumPy flattens row-major (C order) by default, swapping off-diagonal complex conjugates on Hermitian matrices and breaking Roth's lemma and Khatri–Rao dictionaries | Always pass column-major `order='F'` for $\operatorname{vec}(\cdot)$, and retain left-factor conjugation in $\mathbf A^*\diamond\mathbf A$ | [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) |
| `scipy.signal.correlate(x1, x2)` | Conjugates the second argument per Eq. (16-2); omitting conjugation in custom complex cross-correlation can make real and imaginary parts self-cancel the true alignment peak to zero | Verify lag sign and conjugation on shifted complex unit impulses; swapping inputs satisfies $R_{21}[q]=R_{12}^*[-q]$ | [E16-12](#e16-12) |
| Block FFT convolution & Cholesky whitening | For overlap-add with $B$ new samples and $L_h$ taps, $N<B+L_h-1$ causes circular aliasing, and omitting the overlap drops the cross-block response; whitening $\vec b$ without whitening $\mathbf A$ silently cuts target gain | Overlap-Add (`OLA`) zero-pads disjoint inputs and sums overlapping output tails; Overlap-Save (`OLSave`) carries $L_h-1$ old inputs into each block, discards the first $L_h-1$ circular outputs, and concatenates valid samples; apply Cholesky whitening $\mathbf W=\mathbf L^{-1}$ **simultaneously** to $\mathbf A$ and $\vec b$ | [E16-01](#e16-01), [E16-07](#e16-07), [E16-15](#e16-15) |
| Acoular acoustic imaging conventions | The four `steer_type` modes (`true level`, `true location`, `classic`, `inverse`) normalize steering differently; `BeamformerFunctional` (order `gamma` = $\nu$) takes $\mathbf R^{1/\nu}$, which fails on negative eigenvalues introduced by Diagonal Removal (DR) | Select `steer_type` to match source-level vs. peak-location goals, calibrate microphone sensitivities before reporting $\mathrm{Pa}^2$ or dB SPL, keep `r_diag=False` for functional beamforming, and verify CSM conjugation under $e^{-\mathrm{j}\omega t}$ | [§12.3](12_acoustic-imaging.md#sec-12-3), [§12.11](12_acoustic-imaging.md#sec-12-11) |
| BSM / MagLS & spherical libraries (AmbiX / `SOFA` / `sph_harm_y`) | AmbiX and `SOFA` measure azimuth counterclockwise from $+x$ (opposite to our planar $+y$ clockwise frame) and store channels in ACN order `[W,Y,Z,X]` rather than `[W,X,Y,Z]`; SciPy's modern `sph_harm_y(n, m, theta, phi)` takes this book's order $l$ (SciPy's degree `n`), degree $m$ (SciPy's order `m`), colatitude `theta`, and azimuth `phi` (deprecated `sph_harm(m, n, theta, phi)` inverted both `(m, n)` and `(azimuth, colatitude)`); N3D, SN3D, and orthonormal harmonics differ by $\sqrt{2l+1}$ and $\sqrt{4\pi}$; BSM linear fit $\mathbf H^H\vec w_e\approx\vec p_e^*$ conjugates the target HRTF | Convert bearings via $\alpha=\pi/2-\theta$ and $\vartheta=\pi/2-\phi_{\mathrm{el}}$, verify `(n, m, theta, phi)` order in `sph_harm_y` along with ACN channel order and harmonic normalization before decoding, switch BSM to MagLS above phase-wrapping frequencies, and apply Rule N6 loading ($\varepsilon/\alpha_{\mathrm{dl}}$) | [§14.2](14_spatial-wearable-arrays.md#sec-14-2), [§14.5–§14.6](14_spatial-wearable-arrays.md#sec-14-5) |

<a name="sec-16-4"></a>

### 16.4 Computational Exercises

The 15 exercises below complement [Chapter 0 §0.6.3](00_math-foundations.md#sec-0-6-3): whereas `E00-01`–`E00-16` focus on step-by-step theorem verification and foundational algebra, `E16-01`–`E16-15` target **engineering numerical pitfalls, scientific-library defaults, and synthetic-audio counterexamples**. Work each short sequence or small matrix through on paper first, then verify with the scripts indexed below:

| Difficulty Tier | Exercise IDs | Core Topics | Verification Entry Point |
|---|---|---|---|
| **Foundations** (FFT, convolution, statistics & APIs) | [E16-01](#e16-01), [E16-02](#e16-02), [E16-03](#e16-03), [E16-04](#e16-04) | FFT zero-padding, uncentered vs. centered covariance, zero-residual rank deficiency, PHAT vs. whitening | `codes.chapters.ch00.cross_chapter.exercises_engineering` |
| **Foundations** (DFT axis, blocks & conjugation traps) | [E16-06](#e16-06), [E16-07](#e16-07), [E16-10](#e16-10), [E16-12](#e16-12), [E16-13](#e16-13) | Two-/one-sided FFT grid, block convolution tails, complex LS orthogonality, correlation conjugation, `eigh` checks | `codes.chapters.appendix_a.appendix_a_experiments` |
| **Core Derivations & Counterexamples** | [E16-05](#e16-05) | Pseudoinverse vs. diagonal-loading MVDR limit under singular covariance | `codes.chapters.ch00.cross_chapter.spatial_model_exercises` |
| **Core Derivations & Counterexamples** | [E16-08](#e16-08), [E16-09](#e16-09), [E16-11](#e16-11), [E16-14](#e16-14), [E16-15](#e16-15) | SDW-MWF limit, loading scale invariance, TSVD vs. Ridge, diagonal/correlated GLS and whitening | `codes.chapters.appendix_a.appendix_a_experiments` |

Run all three verification scripts from the repository root. The `appendix_a_experiments` runner also performs read-only manifest verification on the audio assets of E16-07 and E16-14:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
```

<a id="e16-01"></a>

#### E16-01: Why FFT Multiplication Requires Zero-Padding

Given two zero-indexed short sequences $x=[1,2]$ and $h=[1,0.5]$, hand-calculate their full linear convolution sample by sample, then compare frequency-domain multiplication and inverse FFT using length $N=2$ directly versus zero-padding to $N=3$.

**Solution**: Evaluating the discrete linear convolution sum $y[n]=\sum_k h[k]x[n-k]$ sample by sample gives $y[0]=1\times1=1$, $y[1]=1\times0.5+2\times1=2.5$, and $y[2]=2\times0.5=1$, for a full linear convolution length of $2+2-1=3$ samples: $[1,2.5,1]$.

Using FFT length $N=2$ directly computes 2-point circular convolution: the tail sample $1$ belonging at $n=2$ wraps modulo $2$ back onto $n=0$, yielding $[1+1,2.5]=[2,2.5]$ and corrupting the leading sample via time-domain aliasing.

Only after zero-padding both sequences to $N\geq 3$ does frequency-domain multiplication reproduce finite-length linear convolution identically. Mathematically, FFT length need not be a power of two; composite lengths affect only radix speed. For continuous audio streams, intra-block zero-padding must also be paired with Overlap-Add or Overlap-Save to carry cross-block tails forward—see [E16-07](#e16-07).

<a id="e16-02"></a>

#### E16-02: Why Uncentered Second Moments Do Not Always Equal Covariance

At a fixed frequency bin, two snapshots ($L=2$) are observed across two microphones: $\vec{x}_1=[1,\mathrm{j}]^\top$ and $\vec{x}_2=[1,-\mathrm{j}]^\top$. Dividing both estimators by snapshot count $L=2$ (rather than unbiased $L-1$), compute the uncentered sample second-moment matrix $\hat{\mathbf{R}}$ and the sample-mean-subtracted centered sample covariance $\hat{\mathbf{C}}_2$, and state the rank upper bound imposed by subtracting the sample mean across $L$ snapshots in general.

**Solution**: Forming the two outer products step by step (conjugate-transposing the right factor):

$$\begin{aligned}
\vec x_1\vec x_1^H&=\begin{bmatrix}
1&-\mathrm{j}\\\mathrm{j}&1
\end{bmatrix},\\
\vec x_2\vec x_2^H&=\begin{bmatrix}
1&\mathrm{j}\\-\mathrm{j}&1
\end{bmatrix}.
\end{aligned}$$

Summing the two outer products and dividing by $2$ cancels the off-diagonal imaginary entries, yielding $\hat{\mathbf{R}}=\mathbf{I}$ of full rank $2$. Next, the sample mean is $\bar{\vec x}=(\vec x_1+\vec x_2)/2=[1,0]^\top$; subtracting $\bar{\vec x}$ leaves residuals $[0,\mathrm{j}]^\top$ and $[0,-\mathrm{j}]^\top$, whose averaged outer products yield centered covariance $\hat{\mathbf{C}}_2=\operatorname{diag}(0,1)$ of rank $1$, obeying $\hat{\mathbf{R}}-\hat{\mathbf{C}}_2=\bar{\vec x}\bar{\vec x}^H$.

Channel 1 stays constant at $1$ across both frames, carrying non-zero power yet zero fluctuation around its sample mean, so mean subtraction removes that component and lowers matrix rank by $1$. More generally, the $L$ centered residuals sum identically to $\vec{0}$ and span at most an $(L-1)$-dimensional subspace, capping the rank of centered sample covariance at $\min(M, L-1)$.

For instance, centering $L=2$ snapshots forces rank $\le 1$; avoid reading this algebraic finite-sample drop as physical evidence of a single acoustic source. Note also the conjugation check on Channel 2: energy comes from $\mathrm{j}\cdot\mathrm{j}^*=1$, whereas ordinary transpose gives $\mathrm{j}^2=-1$, an unphysical negative power.

<a id="e16-03"></a>

#### E16-03: Does Zero Residual Imply Unique Parameters?

Consider the rank-deficient linear system with coefficient matrix and observation vector:

$$\mathbf{A}=\begin{bmatrix}1&1\\2&2\end{bmatrix},\qquad
\vec{b}=\begin{bmatrix}2\\4\end{bmatrix}.$$

Write out the general complex solution to $\mathbf{A}\vec{x}=\vec{b}$, find the unique solution of minimum Euclidean norm, and state the effective rank reported by `numpy.linalg.lstsq`.

**Solution**: Because Row 2 equals twice Row 1, both equations collapse to $x_1+x_2=2$, giving general complex solution $\vec{x}(t)=[t,2-t]^\top$ ($t\in\mathbb{C}$). Computing the squared complex Euclidean norm takes the squared modulus of every entry: at $t=\mathrm{j}$, this yields $|\mathrm{j}|^2+|2-\mathrm{j}|^2=6$, whereas omitting conjugation gives the complex number $2-4\mathrm{j}$.

Expanding $|2-t|^2=(2-t)(2-t^*)=4-2(t+t^*)+|t|^2$ with $t+t^*=2\operatorname{Re}t$ and completing the square step by step:

$$\begin{aligned}
\left\|\begin{bmatrix}t\\2-t\end{bmatrix}\right\|_2^2
&=|t|^2+|2-t|^2\\
&=|t|^2+\bigl(4-4\operatorname{Re}t+|t|^2\bigr)\\
&=2|t|^2-4\operatorname{Re}t+4\\
&=2\bigl(|t|^2-2\operatorname{Re}t+1\bigr)+2\\
&=2|t-1|^2+2.
\end{aligned}$$

Since $|t-1|^2\geq 0$ vanishes uniquely at $t=1$, the minimum-norm solution is $\hat{\vec{x}}_{\min}=[1,1]^\top$ with matrix rank $1$. Checking singular values, $\mathbf{A}^H\mathbf{A}=\begin{bmatrix}5&5\\5&5\end{bmatrix}$ has trace $10$ and determinant $0$, yielding eigenvalues $10,0$ and exact singular values $\sqrt{10},0$; float64 SVD truncates the $\sim 10^{-16}$ tail to rank $1$ via `rcond`.

Zero residual shows only that $\vec{b}$ lies inside $\operatorname{col}(\mathbf{A})$—it does not guarantee unique parameter identifiability. Repeating row $[1,1]$ a hundred times leaves $\operatorname{rank}(\mathbf{A})=1$; only adding a linearly independent direction (such as $[1,-1]$) decouples the two unknowns from data alone.

<a id="e16-04"></a>

#### E16-04: Does Spectral Phase Weighting Spatially Whiten Noise?

At a fixed frequency bin, let two-channel zero-mean noise have spatial covariance $\mathbf{R}_{nn}=\operatorname{diag}(4,1)$ (in identical channel units). Construct a diagonal spatial whitening matrix $\mathbf{W}$ transforming the noise covariance into the identity matrix; if the original target steering vector is $\vec{a}=[1,1]^\top$, what steering vector must be used after whitening? Finally, determine whether GCC-PHAT phase weighting of the cross-spectrum can substitute for spatial whitening.

**Solution**: Because Channel 1 has $4\times$ the noise variance ($2\times$ the standard deviation) of Channel 2, scaling Channel 1 by $1/2$ and Channel 2 by $1$ equalizes noise power:

$$\mathbf{W}=\begin{bmatrix}1/2&0\\0&1\end{bmatrix},\qquad
\mathbf{W}\mathbf{R}_{nn}\mathbf{W}^H
=\begin{bmatrix}(1/2)^2\!\times4&0\\0&1^2\!\times1\end{bmatrix}
=\mathbf{I},\qquad
\mathbf{W}\vec{a}=\begin{bmatrix}1/2\\1\end{bmatrix}.$$

Equalizing noise eigenvalues from $(4,1)$ to $(1,1)$ also changes the target amplitude ratio to $\tilde{\vec{a}}=\mathbf{W}\vec{a}=[1/2,1]^\top$. Applying $\mathbf{W}$ to snapshots while still steering with $[1,1]^\top$ introduces self-inflicted mismatch; as Chapter 4 E04-11 shows, omitting this transform shifts the peak from $0^\circ$ to $-4.8^\circ$, returning to $0^\circ$ once $\mathbf{W}\vec{a}$ is used.

Now inspect GCC-PHAT's operation $G_{12}(f)/|G_{12}(f)|$: it acts on the **scalar cross-power spectrum of a single channel pair at one frequency bin**. Whenever $G_{12}(f)\neq 0$, dividing by its modulus projects that scalar onto the unit circle (for example, $X_1=2, X_2=1$ gives cross-spectrum $2$, normalized to $1$) without applying any channel-gain matrix $\mathbf{W}$ to the snapshot vector.

Moreover, because the two noise channels are uncorrelated, the theoretical noise cross-spectrum is $G_{n_1 n_2}(f)=0$, carrying no information about the $4:1$ channel variance ratio. GCC-PHAT equalizes broadband **frequency-domain magnitude coloration** rather than **spatial noise covariance** across channels (verified in `E16-04` of the [cross-chapter engineering exercises module](../codes/chapters/ch00/cross_chapter/exercises_engineering.py)).

<a id="e16-05"></a>

#### E16-05: In a Singular Covariance Matrix, Does Replacing the Inverse with the Pseudoinverse Always Yield MVDR?

Examine the MVDR optimization problem under a singular positive-semidefinite noise covariance:

$$\mathbf{R}=\begin{bmatrix}0&0\\0&1\end{bmatrix},\qquad
\vec{a}=\begin{bmatrix}1\\1\end{bmatrix},\qquad
\min_{\vec{w}}\ \vec{w}^H\mathbf{R}\vec{w}
\quad\text{s.t. }\vec{w}^H\vec{a}=1.$$

Physically, Channel 1 is noiseless ($0$ noise power) in this idealized model while Channel 2 has noise power $1$, and the target arrives with unit gain on both channels. Because $\mathbf{R}$ is singular, Chapter 5 Eq. (5-9)'s invertibility premise fails. Solve respectively for the exact constrained optimum, the mechanical Moore–Penrose pseudoinverse substitution, and the positive diagonal-loading limit $\varepsilon\to 0^+$, and state when the pseudoinverse happens to work.

**Solution**:

**Step 1: Solve the constrained optimization problem directly.** Writing $\vec{w}=[w_1,w_2]^\top$, the distortionless constraint reads $w_1^*+w_2^*=1$ and output noise power reads $\vec{w}^H\mathbf{R}\vec{w}=|w_2|^2\geq 0$. Choosing $w_2=0, w_1=1$ satisfies the constraint and achieves lower bound $0$, so the unique global optimum relies purely on noiseless Channel 1: $\vec{w}_*=[1,0]^\top$.

**Step 2: Check mechanical substitution with the Moore–Penrose pseudoinverse $\mathbf{R}^+$.** For diagonal $\mathbf{R}$, $\mathbf{R}^+=\operatorname{diag}(0,1)$. Substituting $\mathbf{R}^+$ directly into Eq. (5-9) yields

$$\vec{w}_+=\frac{\mathbf{R}^+\vec{a}}{\vec{a}^H\mathbf{R}^+\vec{a}}
=\begin{bmatrix}0\\1\end{bmatrix}.$$

The denominator is $1$, no exception or `NaN` occurs, and $\vec{w}_+^H\vec{a}=1$ holds—yet true output noise power is $|1|^2=1$. The pseudoinverse zeroes out the null space, discarding **the exact noiseless Channel 1 direction** that can pass the target at zero noise cost.

**Step 3: Compare against the continuous positive diagonal-loading limit $\varepsilon\to 0^+$.** Following Rule N6, adding positive absolute loading $\varepsilon>0$ (also written $\delta$ in some texts) makes $\mathbf R_\varepsilon=\mathbf R+\varepsilon\mathbf I=\operatorname{diag}(\varepsilon,1+\varepsilon)$ strictly positive definite, so Eq. (5-9) gives

$$\begin{aligned}
\vec{w}_\varepsilon
&=\frac{[1/\varepsilon,\ 1/(1+\varepsilon)]^\top}{1/\varepsilon+1/(1+\varepsilon)}\\
&=\frac{1}{1+2\varepsilon}\begin{bmatrix}1+\varepsilon\\\varepsilon\end{bmatrix}.
\end{aligned}$$

Evaluating true output noise power $\vec w_\varepsilon^H\mathbf R\vec w_\varepsilon = \varepsilon^2/(1+2\varepsilon)^2$ against original $\mathbf R$ gives:

| Method or Loading | Weight 1 | Weight 2 | True Output Noise Power |
|---|---:|---:|---:|
| Mechanical pseudoinverse | 0.000000 | 1.000000 | 1.000000 |
| $\varepsilon=1$ | 0.666667 | 0.333333 | 0.111111 |
| $\varepsilon=0.1$ | 0.916667 | 0.083333 | 0.006944 |
| $\varepsilon=0.01$ | 0.990196 | 0.009804 | 0.000096 |
| Direct constrained optimum | 1.000000 | 0.000000 | 0.000000 |

Every row sums to $1$, and as positive loading $\varepsilon$ decreases from $1$ to $0.01$, weight shifts smoothly onto Channel 1, converging continuously to $[1,0]^\top$ as $\varepsilon\to 0^+$—opposite to the pseudoinverse $[0,1]^\top$ in Row 1.

**When does the pseudoinverse happen to work?** Keeping $\mathbf{R}=\operatorname{diag}(0,1)$ while changing steering to $\vec{a}=[0,1]^\top$ (inside $\operatorname{col}(\mathbf{R})$) forces $w_2=1$ for constant noise power $1$, making $[0,1]^\top$ optimal.

In general, let $\vec{a}_0$ be the orthogonal projection of $\vec{a}$ onto $\operatorname{null}(\mathbf{R})$: whenever $\vec{a}_0\neq\vec{0}$, $\vec{a}_0/\|\vec{a}_0\|_2^2$ achieves zero noise distortionlessly; only when $\vec{a}_0=\vec{0}$ ($\vec{a}\in\operatorname{col}(\mathbf{R})$) does the normalized pseudoinverse solve MVDR. Real microphones always have positive thermal self-noise, so practical designs apply diagonal loading matched to the physical noise floor (verified in `E16-05` of the [spatial-model exercises module](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)).

<a id="e16-06"></a>

#### E16-06: Is the Last Bin of a Full FFT a Positive Frequency Near the Sampling Rate?

Let DFT length be $N=8$ and sampling rate be $f_s=8\ \mathrm{kHz}$ (unscaled forward DFT, $1/N$-scaled inverse DFT). List the signed representative frequencies of the full two-sided DFT across $k=0,\ldots,7$ alongside the non-negative frequencies retained by a real one-sided FFT; then find the non-zero spectral bins and Parseval energies of $x[n]=\cos(2\pi n/8)$ and alternating sequence $z[n]=(-1)^n$ ($n=0,\ldots,7$).

**Solution**:

**Frequency-grid check.** Bin spacing is $f_s/N=1\ \mathrm{kHz}$. Under Eq. (16-1)'s two-sided `fftfreq` convention, $k=0,\ldots,7$ map to $[0,1,2,3,-4,-3,-2,-1]\ \mathrm{kHz}$; under one-sided `rfftfreq`, $k=0,\ldots,4$ map to $[0,1,2,3,4]\ \mathrm{kHz}$.

Hence trailing bin $k=7$ represents signed frequency $-1\ \mathrm{kHz}$: because $e^{+\mathrm{j}2\pi(7)n/8}=e^{-\mathrm{j}2\pi n/8}$ at all integer $n$, avoid reading $k=7$ as $+7\ \mathrm{kHz}$. Likewise, $k=4$ is labeled $-4\ \mathrm{kHz}$ in two-sided spectra and $+4\ \mathrm{kHz}$ in one-sided spectra, marking the exact same Nyquist bin.

**Spectrum and Parseval check.** Expanding $\cos(2\pi n/8)=0.5(e^{+\mathrm{j}\pi n/4}+e^{-\mathrm{j}\pi n/4})$ gives non-zero 8-point DFT values solely at $X[1]=X[7]=4$; when building steering vectors on a full two-sided DFT, $k=1$ uses $+1\ \mathrm{kHz}$ and $k=7$ uses $-1\ \mathrm{kHz}$. Meanwhile $(-1)^n=e^{\pm\mathrm{j}\pi n}$ is non-zero solely at Nyquist bin $Z[4]=8$.

Checking Parseval's theorem $\sum_{n=0}^7|x[n]|^2=\frac{1}{8}\sum_{k=0}^7|X[k]|^2$: the cosine accumulates $4^2/8=2$ from each of $k=1$ and $k=7$, totaling $4$; the alternating sequence has a single Nyquist bin contributing $8^2/8=8$. Thus on a one-sided real spectrum, interior bins ($1\leq k\leq N/2-1$) double their energy for omitted conjugates, whereas self-conjugate DC ($k=0$) and even-length Nyquist ($k=N/2$) bins are counted once and stay purely real.

![Figure 43: Signed full-DFT frequencies versus one-sided real-FFT frequencies for N = 8](../figures_en/fig43_fft_frequencies.png)

Figure 43 visualizes both mappings side by side: horizontal axes show bin index $k$ and vertical axes show physical frequency (kHz). Subplot (a) plots the 8-point `fftfreq` layout rising across $k=0$–$3$ to $+3\ \mathrm{kHz}$, jumping to $-4\ \mathrm{kHz}$ at $k=4$, and climbing back to $-1\ \mathrm{kHz}$ at $k=7$; Subplot (b) shows one-sided `rfftfreq` retaining $k=0$–$4$ with $k=4$ at $+4\ \mathrm{kHz}$. Both panels mark the Nyquist bin at $k=4$ with a purple hollow diamond (recomputed in the [Appendix A experiments module](../codes/chapters/appendix_a/appendix_a_experiments.py)).

<a id="e16-07"></a>

#### E16-07: When Processing Continuous Signals in Blocks, Can Filter Tails Be Discarded?

Given discrete input $x=[1,2,3,4]$ and two-tap causal FIR filter $h=[1,0.5]$ processed in streaming blocks of $B=2$ new samples per block, compute the full linear convolution first, then contrast valid Overlap-Add against naive block-wise 2-point FFT multiplication and concatenation.

**Solution**: Direct linear convolution over the whole sequence yields $[1,2.5,4,5.5,2]$ (length $4+2-1=5$). Slicing into blocks of $B=2$ convolved with length $L_h=2$ produces $B+L_h-1=3$ output samples per block, requiring block FFT length $\ge 3$ plus cross-block tail accumulation as tabulated below:

| Input Block | Length-3 Block Linear Convolution | Placement on Global Timeline |
|---|---|---|
| $[1,2]$, starting at $n=0$ | $[1,2.5,1]$ | Placed at $n=0,1,2$ |
| $[3,4]$, starting at $n=2$ | $[3,5.5,2]$ | Placed at $n=2,3,4$ |

Inspect the overlap at global index $n=2$: Block 1's trailing sample ($1$ at $n=2$) and Block 2's leading sample ($3$ at $n=2$) land on the exact same global timestamp, summing to $1+3=4$ and reconstructing $[1,2.5,4,5.5,2]$ identically.

Now contrast two common implementation bugs: Bug 1 skips zero-padding and runs 2-point circular convolutions, producing $[2,2.5]$ and $[5,5.5]$ concatenated into $[2,2.5,5,5.5]$—tails wrap onto block heads and $n=4$ vanishes. Bug 2 zero-pads each block to length 3 yet truncates sample 3 to concatenate $[1,2.5,3,5.5]$, dropping Block 1's carry-over tail $1$ at $n=2$ as well as $n=4$. Intra-block zero-padding and cross-block tail accumulation are both needed.

![Figure 44: Overlap-add tail carry-over versus erroneous circular wrap-around in block convolution](../figures_en/fig44_fft_block_boundary.png)

Figure 44 demonstrates this boundary behavior on $16\ \mathrm{kHz}$ impulse audio: horizontal axes show time (dashed vertical line at Block 1 boundary $n=512$, $32\ \mathrm{ms}$) and vertical axes show normalized amplitude. Both panels share block size $B=512$, a sparse 121-tap FIR filter ($h[0]=1, h[120]=0.6$), and a dry impulse at $n=500$ ($31.25\ \mathrm{ms}$).

Subplot (a) shows valid overlap-add linear convolution: the main pulse sits at $n=500$ while the $120$-sample echo crosses the boundary cleanly to $n=620$ ($38.75\ \mathrm{ms}$). Subplot (b) shows unpadded 512-point circular convolution: the echo wraps modulo $512$ backward to $620-512=108$ ($6.75\ \mathrm{ms}$), creating an acausal pre-echo pulse before the direct impulse.

Audition the three companion [mathematically synthesized audio files](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)—all $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ mono PCM16 with common export gain $1$ and $10$ impulses of amplitude $0.3$ (lower playback volume first):

- [Dry impulse train](../codes/chapters/appendix_a/audio/math_block_dry.wav)
- [Valid linear FIR](../codes/chapters/appendix_a/audio/math_block_linear.wav)
- [Erroneous block circular](../codes/chapters/appendix_a/audio/math_block_circular.wav)

The experiment runner verifies manifest digests read-only and inspects PCM16 readback: main pulse $9830/32768\approx 0.299988$, valid echo at $n=620$ and wrapped ghost pulse at $n=108$ both equal to $5898/32768\approx 0.179993$ (with the circular file reading $0$ at true echo index $n=620$).

<a id="e16-08"></a>

#### E16-08: Do SDW-MWF Weights Always Vanish as the Noise Weight Goes to Infinity?

Fix target speech spatial covariance $\mathbf{R}_{ss}=\operatorname{diag}(1,0)$ and reference-channel selector $\vec{e}_r=[1,0]^\top$. Compare singular positive-semidefinite noise covariance $\mathbf{R}_{nn}=\operatorname{diag}(0,1)$ against strictly positive-definite $\mathbf{R}_{nn}=\mathbf{I}$: setting $\mathbf M_\mu=\mathbf R_{ss}+\mu\mathbf R_{nn}$ in Chapter 5 Eq. (5-13), $\vec w_\mu=\mathbf M_\mu^{-1}\mathbf R_{ss}\vec e_r$, evaluate $\vec w_\mu$ at $\mu=1,10,10^6$ and determine the limit as $\mu\to\infty$.

**Solution**:

**Case 1: Noise covariance has a non-trivial null space ($\mathbf{R}_{nn}=\operatorname{diag}(0,1)$).** For every finite $\mu>0$, $\mathbf R_{ss}+\mu\mathbf R_{nn}=\operatorname{diag}(1,\mu)$ is strictly invertible. Multiplying $\mathbf{R}_{ss}\vec{e}_r=[1,0]^\top$ by $\operatorname{diag}(1,1/\mu)$ yields $\vec{w}_\mu=[1,0]^\top$ at $\mu=1, 10, 10^6$, so the limit remains $[1,0]^\top$ because Channel 1 sits inside the noise null space where $\mu$ exerts no penalty.

**Case 2: Strictly positive-definite noise covariance ($\mathbf{R}_{nn}=\mathbf{I}$).** Now $\mathbf M_\mu=\operatorname{diag}(1+\mu,\mu)$, giving $\vec{w}_\mu=[1/(1+\mu),0]^\top$: across $\mu=1,10,10^6$ the first weight decays through $0.5$, $\approx 0.090909$, and $\approx 9.99999\times10^{-7}$, converging strictly to $\vec{0}$ as $\mu\to\infty$.

Strict positive definiteness suffices to guarantee that the weights vanish as $\mu\to\infty$. Invertibility at every finite $\mu>0$ can still preserve a target component in the noise null space, as Case 1 shows. Recompute Cases 1 and 2 in the [Appendix A experiments module](../codes/chapters/appendix_a/appendix_a_experiments.py). For a particular target, the weights can vanish with a singular noise covariance. For example, take $\mathbf R_{ss}=\mathbf I$ and $\mathbf R_{nn}=\operatorname{diag}(1,0)$ while keeping the first channel as reference. Then $\vec w_\mu=[1/(1+\mu),0]^\top\to\vec 0$.

<a id="e16-09"></a>

#### E16-09: How Absolute vs. Relative Diagonal Loading Behave Under Overall Input Scaling

Let a two-microphone array ($M=2$) at a fixed frequency bin have spatial covariance $\mathbf{R}=\operatorname{diag}(4,1)$ and target steering vector $\vec{a}=[1,1]^\top$. Following Rule N6, apply absolute loading $\varepsilon=1$ (also written $\delta=1$) versus relative loading $\alpha_{\mathrm{dl}}=0.4$ (also written $\eta=0.4$) to compute MVDR weights via Chapter 5 Eq. (5-9) and loaded condition numbers; then scale input level to $10\mathbf{R}=\operatorname{diag}(40,10)$ with parameters fixed and re-evaluate.

**Solution**:

**Step 1: Initial covariance.** Average diagonal power is $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M=(4+1)/2=2.5$, so relative loading adds $\alpha_{\mathrm{dl}}\bar{\sigma}^2=0.4\times 2.5=1$, matching absolute $\varepsilon=1$ to produce $\mathbf{D}=\operatorname{diag}(5,2)$.

For any positive $2\times 2$ diagonal matrix $\mathbf{D}=\operatorname{diag}(d_1,d_2)$, Eq. (5-9) gives $\mathbf{D}^{-1}\vec{a}=[1/d_1,1/d_2]^\top$ divided by $(d_1+d_2)/(d_1 d_2)$, simplifying to $\vec{w}=[d_2/(d_1+d_2),\ d_1/(d_1+d_2)]^\top=[2/7,5/7]^\top$ with $\kappa_2(\mathbf{D})=5/2=2.5$.

**Step 2: Divergence after scaling covariance by $10\times$.** For $10\mathbf{R}=\operatorname{diag}(40,10)$, average power rises to $25$: fixed absolute loading $\varepsilon=1$ adds $1$ to give $\operatorname{diag}(41,11)$, whereas dimensionless relative loading $\alpha_{\mathrm{dl}}=0.4$ scales proportionally to add $10$, giving $\operatorname{diag}(50,20)$:

| Regime | Loaded Matrix $\mathbf{D}$ | MVDR Weights $\vec{w}$ | $\kappa_2(\mathbf{D})$ |
|---|---|---|---:|
| Initial, both schemes | $\operatorname{diag}(5,2)$ | $[2/7,5/7]^\top$ | $2.5$ |
| $10\mathbf{R}$, absolute $\varepsilon=1$ | $\operatorname{diag}(41,11)$ | $[11/52,41/52]^\top$ | $41/11\approx3.7273$ |
| $10\mathbf{R}$, relative $\alpha_{\mathrm{dl}}=0.4$ | $\operatorname{diag}(50,20)$ | $[2/7,5/7]^\top$ | $2.5$ |

Compare Rows 2 and 3: under $10\times$ scaling, the relative-loaded matrix scales uniformly by $10$, canceling from Eq. (5-9) to keep $\vec{w}=[2/7,5/7]^\top$ and $\kappa_2=2.5$ invariant; fixed absolute loading gets diluted, raising $\kappa_2$ to $\approx 3.7273$ and shifting weights to $[11/52,41/52]^\top$.

Choose unit-matched absolute loading on SPL-calibrated hardware anchored to sensor thermal self-noise, and dimensionless relative loading (with a small positive floor for silent frames $\mathbf{R}=\mathbf{0}$) on uncalibrated streams with wide talker-level swings.

<a id="e16-10"></a>

#### E16-10: What Is a Complex Least-Squares Residual Orthogonal To?

Given single-column complex design matrix $\mathbf{A}=[1,\mathrm{j}]^\top$ and observation $\vec{b}=[1,1]^\top$ with scalar unknown $x\in\mathbb{C}$ and residual $\vec{r}=\mathbf{A}x-\vec{b}$, find the OLS estimate $\hat{x}$, squared residual norm $\|\hat{\vec{r}}\|_2^2$, and inner product $\mathbf{A}^H\hat{\vec{r}}$; then check what happens if $\mathbf{A}^H$ is mistakenly coded as ordinary transpose $\mathbf{A}^\top$.

**Solution**: Taking $\mathbf{A}^H=[1,-\mathrm{j}]$ gives left-hand scalar $\mathbf{A}^H\mathbf{A}=1+(-\mathrm{j})\mathrm{j}=2$ and right-hand projection $\mathbf{A}^H\vec{b}=1-\mathrm{j}$, solving to $\hat{x}=(1-\mathrm{j})/2$. Subtracting $\vec b=[1,1]^\top$ from $\mathbf A\hat x=0.5[1-\mathrm{j},1+\mathrm{j}]^\top$ gives the optimal residual and squared norm:

$$\begin{gathered}
\hat{\vec r}=\frac{1}{2}\begin{bmatrix}
-1-\mathrm{j}\\-1+\mathrm{j}
\end{bmatrix},\\
\|\hat{\vec r}\|_2^2=\frac{1}{2}+\frac{1}{2}=1.
\end{gathered}$$

Checking the complex Euclidean inner product $\mathbf A^H\hat{\vec r}$: $(-1-\mathrm{j})/2 + (-\mathrm{j})(-1+\mathrm{j})/2 = 0$, confirming strict orthogonality. Conversely, coding ordinary transpose $\mathbf{A}^\top$ yields $\mathbf{A}^\top\mathbf{A}=1^2+\mathrm{j}^2=0$, causing division by zero on a full-column-rank vector (`E16-10` in the [Appendix A experiments module](../codes/chapters/appendix_a/appendix_a_experiments.py)).

<a id="e16-11"></a>

#### E16-11: Are Numerical Rank-Cutoff Truncation and Ridge Regularization the Same Operation?

Given ill-conditioned diagonal matrix $\mathbf{A}=\operatorname{diag}(1,10^{-8})$ and observation $\vec{b}=[1,10^{-8}]^\top$ (exact solution $[1,1]^\top$), call `numpy.linalg.lstsq` with `rcond=1e-10` versus `rcond=1e-6` to record numerical rank and true residual norm; then compute the Ridge analytical solution of Eq. (16-3) at $\delta=10^{-16}$ and contrast them.

**Solution**:

**Step 1: Hard truncation across `rcond` cutoffs.** The singular values are $\sigma_1=1$ and $\sigma_2=10^{-8}$. At `rcond=1e-10`, both stay active, reporting rank $2$, exact solution $[1,1]^\top$, and zero residual; at `rcond=1e-6`, $\sigma_2<10^{-6}$ is hard-zeroed, reporting rank $1$ and truncated solution $[1,0]^\top$ with true residual $[0,-10^{-8}]^\top$ (2-norm $10^{-8}$).

Note the API trap: because $m=2\le p=2$, `lstsq` returns an empty `residuals` array on both calls—even when the second call has a $10^{-8}$ residual—so engineering code should always compute $\|\mathbf{A}\hat{\vec{x}}-\vec{b}\|_2$ explicitly.

**Step 2: Soft shrinkage under Ridge at $\delta=10^{-16}$.** Substituting $\delta=10^{-16}$ into $(1+\delta)x_1=1$ and $(10^{-16}+\delta)x_2=10^{-16}$ of Eq. (16-3) gives exact solution $\hat{\vec{x}}_\delta=[1/(1+10^{-16}),\ 1/2]^\top$ (rounding to $1.0$ in float64 on entry 1).

Along the weak axis, $\delta=\sigma_2^2=10^{-16}$, so soft shrinkage $\frac{\sigma_2^2}{\sigma_2^2+\delta}=\frac{1}{2}$ halves component 2 smoothly instead of hard-zeroing it, with $\mathbf A^H\hat{\vec r}_\delta = -\delta\hat{\vec x}_\delta$. Dimensionless `rcond` and unit-bearing $\delta$ solve distinct mathematical problems.

<a id="e16-12"></a>

#### E16-12: Does Omitting Conjugation in Complex Cross-Correlation Cancel the True Delay Peak?

For zero-padded complex sequences starting at $n=0$, $x_2=[1,\mathrm{j},0]$ and $x_1=[0,1,\mathrm{j}]$ (Channel 1 equals Channel 2 delayed by exactly $1$ sample), evaluate $R_{12}[q]$ and $R_{21}[q]$ via Eq. (16-2) across $q=-2,-1,0,1,2$, then check what happens if conjugation on the second argument is omitted.

**Solution**: Evaluating $R_{12}[q]=\sum_n x_1[n]x_2^*[n-q]$: lags $q=-2,-1$ give $0$; $q=0$ gives $1\times\mathrm{j}^*=-\mathrm{j}$ at $n=1$; $q=1$ aligns both samples for $1\times 1^*+\mathrm{j}\times\mathrm{j}^*=2$; and $q=2$ gives $\mathrm{j}\times 1^*=\mathrm{j}$ at $n=2$.

The five lags read $[0,0,-\mathrm{j},2,\mathrm{j}]$, peaking at true delay $q=+1$. Substituting $m=n-q$ proves $R_{21}[q]=R_{12}^*[-q]$, yielding $[-\mathrm{j},2,\mathrm{j},0,0]$ peaking at $q=-1$ with conjugate reversal.

If a bug omits conjugation and computes $\sum_n x_1[n]x_2[n-q]$, the true alignment $q=1$ gives $1\times 1+\mathrm{j}\times\mathrm{j}=1-1=0$, collapsing the five lags to $[0,0,\mathrm{j},0,\mathrm{j}]$ and canceling the true peak completely to zero.

<a id="e16-13"></a>

#### E16-13: Does `eigh` Returning Finite Eigenvalues Prove the Input Is a Valid Covariance Matrix?

Pass into `numpy.linalg.eigh` first the $2\times 2$ non-symmetric upper-triangular real matrix $\mathbf A$ (Row 1 $[1,100]$, Row 2 $[0,2]$, testing both `UPLO='L'` and `UPLO='U'`), and second the complex-diagonal matrix $\mathbf D=\operatorname{diag}(1+5\mathrm{j}, 2-3\mathrm{j})$. Using the returned $\boldsymbol\Lambda$ and $\mathbf E$, evaluate the eigen-residual $\|\mathbf A\mathbf E-\mathbf E\boldsymbol\Lambda\|_F$ against the **actual input matrix**.

**Solution**: With default `UPLO='L'`, `eigh` ignores the upper-triangular $100$ completely, treating $\mathbf{A}$ as $\operatorname{diag}(1,2)$ to return $(1,2)$ and $\mathbf{E}=\mathbf{I}$, leaving residual $\|\mathbf A-\operatorname{diag}(1,2)\|_F=100$.

Switching to `UPLO='U'` mirrors $100$ into the lower-left entry and solves $(1-\lambda)(2-\lambda)-10000=0$ to return $1.5\pm\sqrt{10000.25}$ ($\approx -98.50125$ and $101.50125$), whose residual against true $\mathbf A$ is still $100$ by unitary invariance. On $\mathbf D$, `eigh` strips diagonal imaginary parts to return $(1,2)$ with residual $\sqrt{5^2+(-3)^2}=\sqrt{34}\approx 5.831$.

Per the [NumPy `eigh` documentation](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html), `eigh` reads only the triangle selected by `UPLO` and ignores diagonal imaginary parts. Before eigendecomposing an estimated cross-spectral matrix, check Hermitian error $\|\hat{\mathbf{R}}-\hat{\mathbf{R}}^H\|_F$ with a scale-aware tolerance, then inspect eigenvalues for positive semidefiniteness.

<a id="e16-14"></a>

#### E16-14: How Known Diagonal Noise Covariance Changes Least Squares and Two-Channel Audio Output

(1) **Single-snapshot analytical diagonal-weighting model**: Extending [Chapter 1 E01-03](01_problem-definition.md#e01-03) to matrix GLS orthogonality and 5-WAV PCM16 verification, consider $\vec{b}=\mathbf{A}x_*+\vec{n}$ with $\mathbf{A}=[1,1]^\top$ and zero-mean noise of known diagonal covariance $\mathbf{C}=\operatorname{diag}(1,4)$. Compare OLS and WLS/GLS estimates and residual orthogonality on $\vec{b}=[0,2]^\top$, then prove by completing the square that weights $(4/5,1/5)$ minimize ensemble variance among all linear unbiased estimators.

(2) **Two-channel synthetic audio verification**: Construct a two-channel observation sharing a common target source, $x_1[n]=s[n]+n_1[n]$ and $x_2[n]=s[n]+n_2[n]$, at $f_s=16000\ \mathrm{Hz}$ over $32000$ samples ($2.0\ \mathrm{s}$) with linear ramp taper $e[n]=\min(1,n/640,(31999-n)/640)$:

$$\begin{aligned}
s[n]&=0.2e[n]\cos(2\pi\cdot 700n/16000),\\
n_1[n]&=0.03e[n]\cos(2\pi\cdot 3500n/16000),\\
n_2[n]&=0.06e[n]\cos(2\pi\cdot 4000n/16000).
\end{aligned}$$

Over the steady interior window $\mathcal{W}=\{1600,\ldots,30399\}$ ($N_{\mathcal{W}}=28800$ samples $=1.8\ \mathrm{s}$), compare analytical MSEs against actual exported PCM16 readback errors for OLS $(1/2,1/2)$, GLS $(4/5,1/5)$, and Reversed weights $(1/5,4/5)$.

**Solution**:

**Step 1: Analytical WLS orthogonality and Gauss–Markov minimum-variance proof.** On $\vec{b}=[0,2]^\top$, equal-weight OLS gives $\hat{x}_{\mathrm{OLS}}=1$. Substituting $\mathbf{C}^{-1}=\operatorname{diag}(1,1/4)$ into WLS gives the denominator and numerator scalars:

$$\begin{aligned}
\mathbf{A}^H\mathbf{C}^{-1}\mathbf{A}
&=[1,1]\begin{bmatrix}1&0\\0&1/4\end{bmatrix}\begin{bmatrix}1\\1\end{bmatrix}
=1+\frac{1}{4}=\frac{5}{4},\\
\mathbf{A}^H\mathbf{C}^{-1}\vec{b}
&=1\cdot 0+\frac{1}{4}\cdot 2=\frac{1}{2},
\end{aligned}$$

so $\hat{x}_{\mathrm{WLS}}=(1/2)/(5/4)=2/5$; for general $\vec{b}=[b_1,b_2]^\top$, $\hat{x}_{\mathrm{WLS}}=\frac{4}{5}(b_1+\frac{1}{4}b_2)=\frac{4}{5}b_1+\frac{1}{5}b_2$, favoring quieter Channel 1.

The WLS residual $\hat{\vec r}_{\mathrm{WLS}}=\mathbf{A}\hat{x}_{\mathrm{WLS}}-\vec{b}=[2/5,-8/5]^\top$ satisfies weighted orthogonality $\mathbf{A}^H\mathbf{C}^{-1}\hat{\vec r}_{\mathrm{WLS}}=1\cdot\frac{2}{5}+\frac{1}{4}\cdot(-\frac{8}{5})=0$ with weighted cost $\frac{4}{25}+\frac{1}{4}\cdot\frac{64}{25}=\frac{4}{5}$, while Euclidean $\mathbf{A}^H\hat{\vec r}_{\mathrm{WLS}}=-6/5\neq 0$; OLS residual $[1,-1]^\top$ incurs weighted cost $1+\frac{1}{4}=\frac{5}{4}$.

Any complex linear unbiased estimator takes the form $\hat{x}(t)=t b_1+(1-t)b_2$ ($t\in\mathbb{C}$). Expanding $|1-t|^2=1-2\operatorname{Re}t+|t|^2$ and factoring out $5$ completes the square step by step:

$$\begin{aligned}
V(t)&=|t|^2\cdot 1+|1-t|^2\cdot 4\\
&=|t|^2+4\bigl(1-2\operatorname{Re}t+|t|^2\bigr)\\
&=5|t|^2-8\operatorname{Re}t+4\\
&=5\!\left(|t|^2-\frac{8}{5}\operatorname{Re}t+\frac{16}{25}\right)+\left(4-\frac{16}{5}\right)\\
&=5\!\left|t-\frac{4}{5}\right|^2+\frac{4}{5}.
\end{aligned}$$

Because the squared term vanishes uniquely at $t=4/5$, WLS weights $(4/5,1/5)$ uniquely attain minimum variance $4/5$, versus $5/4$ for OLS ($t=1/2$).

**Step 2: Two-channel steady-window analytical errors versus PCM16 readback.** Over the $N_{\mathcal{W}}=28800$-sample steady window, $700$, $3500$, and $4000\ \mathrm{Hz}$ complete exact integer cycles with zero cross-products: target power is $P_s=0.2^2/2=0.02$, and interferer powers are $P_{n_1}=0.03^2/2=0.00045$ and $P_{n_2}=0.06^2/2=0.0018$ ($1:4$ ratio). Under $y[n]=w_1 x_1[n]+w_2 x_2[n]$ ($w_1+w_2=1$), define window MSE and dimensionless NMSE:

$$\begin{aligned}
\mathrm{MSE}_{\mathcal{W}}
&=\frac{1}{N_{\mathcal{W}}}\sum_{n\in\mathcal{W}}|y[n]-s[n]|^2,\\
\mathrm{NMSE}_{\mathcal{W}}
&=\frac{\sum_{n\in\mathcal{W}}|y[n]-s[n]|^2}
{\sum_{n\in\mathcal{W}}|s[n]|^2}.
\end{aligned}\tag{16-4}$$

Because $s[n]$ cancels out and the interference tones are orthogonal, analytical MSE equals $w_1^2 P_{n_1}+w_2^2 P_{n_2}$. Across the five $16\ \mathrm{kHz}$ synthetic WAVs (common gain $1$, full integer sums logged in the [standalone audio manifest](../codes/chapters/appendix_a/weighted_audio/MANIFEST.json)), analytical and readback errors compare as follows:

| Weighting Scheme | Term-by-Term Error Mean Square | Analytical MSE | Actual PCM MSE | Analytical NMSE | Actual PCM NMSE |
|---|---|---:|---:|---:|---:|
| OLS $(1/2,1/2)$ | $0.25(0.00045)+0.25(0.0018)$ | $5.6250\times 10^{-4}$ | $5.6250\times 10^{-4}$ | 0.028125 | 0.028125 |
| GLS $(4/5,1/5)$ | $0.64(0.00045)+0.04(0.0018)$ | $3.6000\times 10^{-4}$ | $3.5997\times 10^{-4}$ | 0.018000 | 0.017998 |
| Reversed $(1/5,4/5)$ | $0.04(0.00045)+0.64(0.0018)$ | $1.1700\times 10^{-3}$ | $1.1700\times 10^{-3}$ | 0.058500 | 0.058497 |

GLS suppresses the squared weight on noisy Channel 2 to $0.04$, cutting NMSE from OLS's $0.028125$ to $0.018000$; Reversed places heavy weight on the noisy channel and raises NMSE to $0.058500$. Gain comes from **matching weights to the true noise covariance** rather than unequal weighting itself; tiny trailing-digit differences reflect 16-bit fixed-point rounding without changing the ordering.

![Figure 60: Known relative noise weights and common-target output error](../figures_en/fig60_weighted_noise.png)

Figure 60 places the analytical values alongside PCM16 readback errors: left Subplot (a) shows dimensionless channel weights across the three combiners (each pair summing to $1$); right Subplot (b) draws green bars for steady-window analytical $\mathrm{MSE}\times 10^{-4}$ ($5.63$, $3.60$, $11.7$) overlaid with white diamonds marking actual PCM16 readback, showing tight agreement. Because $P_s=0.02=1/50$, absolute $\mathrm{MSE}$ equals $1/50$ of $\mathrm{NMSE}$. Audition the five companion WAVs below; the stereo input carries $x_1$ on Left and $x_2$ on Right (lower playback volume first):

- [Target reference](../codes/chapters/appendix_a/weighted_audio/weighted_target.wav)
- [2-channel input](../codes/chapters/appendix_a/weighted_audio/weighted_array.wav)
- [OLS output](../codes/chapters/appendix_a/weighted_audio/weighted_ols.wav)
- [GLS output](../codes/chapters/appendix_a/weighted_audio/weighted_gls.wav)
- [Reversed-weight output](../codes/chapters/appendix_a/weighted_audio/weighted_reversed.wav)

Run `appendix_a_experiments` for recomputation and `.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check` for read-only asset verification (synthesis core in the [weighted-noise core module](../codes/chapters/appendix_a/core/weighted_audio.py)); when noise is correlated across channels, move to the matrix whitening framework below.

<a id="e16-15"></a>

#### E16-15: Why Correlated Noise Produces Negative Weights, and What Else Must Change After Whitening

Suppose two channels observe a shared unknown deterministic scalar $x_*$ via $\vec{b}=\vec{a}x_*+\vec{n}$ with $\mathbf{A}=\vec{a}=[1,1]^\top$ and zero-mean noise $\vec{n}$ of known spatial covariance

$$\mathbf{C}=\begin{bmatrix}1&3/2\\3/2&4\end{bmatrix}.$$

Inter-channel noise correlation is $(3/2)/\sqrt{1\times 4}=3/4$; leading principal minors $1>0$ and $\det(\mathbf{C})=4-9/4=7/4>0$ confirm $\mathbf{C}$ is strictly positive definite with an invertible Cholesky factor (no Gaussian assumption required). Find the minimum-variance linear unbiased combiner $\hat{x}=\vec{h}^H\vec{b}$, compare it against OLS and diagonal-only weighting, recompute via explicit Cholesky whitening, and quantify the bias caused by omitting design-vector whitening.

**Solution**:

**Step 1: Hand-calculate full GLS weights retaining off-diagonal correlation.** Unbiasedness requires $\vec{h}^H\vec{a}=1$. Writing $q_c=\vec a^H\mathbf C^{-1}\vec a$, the §16.3.2 GLS closed form gives $\vec h=\mathbf C^{-1}\vec a/q_c$. Inverting the $2\times 2$ matrix via adjugate formula:

$$\mathbf{C}^{-1}=\frac{4}{7}
\begin{bmatrix}4&-3/2\\-3/2&1\end{bmatrix}.\tag{16-5}$$

Multiplying $\vec{a}=[1,1]^\top$ gives $\mathbf{C}^{-1}\vec{a}=[10/7,-2/7]^\top$ and denominator $\vec{a}^H\mathbf{C}^{-1}\vec{a}=8/7$, dividing to $\vec{h}=[5/4,-1/4]^\top$. Channel 2 receives a **negative weight** $-1/4$, while $5/4-1/4=1$ keeps the target response distortionless.

Why does a negative weight reduce noise? Taking the linear minimum mean-square projection of $n_2$ onto $n_1$ gives the projection coefficient $\frac{\mathbb{E}[n_2 n_1^*]}{\mathbb{E}[|n_1|^2]}=\frac{C_{21}}{C_{11}}=\frac{3/2}{1}=\frac{3}{2}$, which decomposes $n_2=(3/2)n_1+\xi$ orthogonally so that residual $\xi=n_2-(3/2)n_1$ satisfies $\mathbb{E}[\xi n_1^*]=C_{21}-\frac{3}{2}C_{11}=0$ with residual variance $4-9/4=7/4$. Substituting into output noise $(5/4)n_1-(1/4)n_2=(7/8)n_1-(1/4)\xi$ partially cancels common-mode noise $n_1$, leaving orthogonal variance $(7/8)^2(1)+(1/4)^2(7/4)=7/8$. Linear spatial weights can legitimately be negative or exceed $1$; avoid applying $[0,1]$ mask intuition here.

**Step 2: Evaluate ensemble variances under the same true covariance $\mathbf{C}$.** Every unbiased combiner $\vec{h}$ incurs error $\vec{h}^H\vec{n}$ whose true variance must be evaluated against full $\vec{h}^H\mathbf{C}\vec{h}$:

| Scheme | Effective Weights on Raw $\vec{b}$ | Target Response | True Error Variance |
|---|---|---:|---:|
| OLS | $[1/2,1/2]^\top$ | 1 | $2$ |
| Diagonal variances only | $[4/5,1/5]^\top$ | 1 | $32/25=1.28$ |
| Full-covariance GLS | $[5/4,-1/4]^\top$ | 1 | $7/8=0.875$ |

Checking quadratic forms: OLS gives $0.25(1)+0.25(4)+2(0.25)(1.5)=2$; diagonal-only gives $(16+4+12)/25=1.28$; full GLS raises self-power terms to $29/16$ yet gains negative cross-power $-15/16$ to drop total variance to $14/16=0.875$.

**Step 3: Complex completion of the square for global uniqueness.** Parameterizing any complex unbiased weight as $\vec{h}=[t,1-t]^\top$ ($t\in\mathbb{C}$), write $V(t)=|t|^2+4|1-t|^2+3\operatorname{Re}\{t^*(1-t)\}$. Expanding $4|1-t|^2=4(1-2\operatorname{Re}t+|t|^2)$ and using $\operatorname{Re}(t^*)=\operatorname{Re}t$ to simplify $3\operatorname{Re}\{t^*(1-t)\}=3(\operatorname{Re}t-|t|^2)$ gives:

$$\begin{aligned}
V(t)&=|t|^2+4\bigl(1-2\operatorname{Re}t+|t|^2\bigr)+3\bigl(\operatorname{Re}t-|t|^2\bigr)\\
&=2|t|^2-5\operatorname{Re}t+4\\
&=2\!\left(|t|^2-\frac{5}{2}\operatorname{Re}t+\frac{25}{16}\right)+\left(4-\frac{25}{8}\right)\\
&=2\!\left|t-\frac{5}{4}\right|^2+\frac{7}{8}.
\end{aligned}\tag{16-6}$$

Since $2|t-5/4|^2\geq 0$ vanishes uniquely at $t=5/4$, $[5/4,-1/4]^\top$ uniquely achieves minimum variance $7/8$ over all complex linear unbiased estimators.

**Step 4: Recompute via Cholesky whitening.** Writing lower-triangular $\mathbf{L}=\begin{bmatrix}l_{11}&0\\l_{21}&l_{22}\end{bmatrix}$ ($l_{11},l_{22}>0$) and equating $\mathbf{L}\mathbf{L}^H=\mathbf{C}$ entry by entry yields $l_{11}=\sqrt{1}=1$, $l_{21}=(3/2)/1=3/2$, and $l_{22}=\sqrt{4-9/4}=\sqrt{7}/2$. Inverting this $2\times 2$ lower-triangular factor ($\det\mathbf{L}=\sqrt{7}/2$) gives $\mathbf{W}=\mathbf{L}^{-1}$:

$$\begin{aligned}
\mathbf{L}&=\begin{bmatrix}1&0\\3/2&\sqrt{7}/2\end{bmatrix},\\
\mathbf W&=\frac{2}{\sqrt{7}}\begin{bmatrix}
\sqrt{7}/2&0\\-3/2&1
\end{bmatrix}
=\frac{1}{\sqrt{7}}\begin{bmatrix}
\sqrt{7}&0\\-3&2
\end{bmatrix}.
\end{aligned}\tag{16-7}$$

Although lower-triangular $\mathbf{W}$ is not Hermitian, $\mathbf{W}\mathbf{C}\mathbf{W}^H=\mathbf{I}$ holds identically. Left-multiplying both design vector and observation by $\mathbf{W}$ yields $\vec{b}'=\vec{a}'x_*+\vec{n}'$ with $\mathbb{E}[\vec{n}'\vec{n}'^H]=\mathbf{I}$ (matching [LAPACK Users' Guide](https://netlib.org/lapack/lug/node28.html)) and whitened design vector $\vec{a}'=\mathbf{W}\vec{a}=\frac{1}{\sqrt{7}}[\sqrt{7},\,-3+2]^\top=[1,\,-1/\sqrt{7}]^\top$.

Solving OLS in whitened space uses $\vec{a}'^H\vec{a}'=1+1/7=8/7$ to form $\vec h'=\vec a'/(8/7)=[7/8,\,-\sqrt{7}/8]^\top$. Mapping back via $\mathbf{W}^H$ recovers the raw-coordinate weights:

$$\mathbf{W}^H\vec{h}'
=\frac{1}{\sqrt{7}}\begin{bmatrix}\sqrt{7}&-3\\0&2\end{bmatrix}
\begin{bmatrix}7/8\\-\sqrt{7}/8\end{bmatrix}
=\begin{bmatrix}7/8+3/8\\-2/8\end{bmatrix}
=\begin{bmatrix}5/4\\-1/4\end{bmatrix},$$

matching the direct GLS solution of Step 1 identically.

**Step 5: Quantify the attenuation bias from omitting design-vector whitening.** If code replaces $\vec{b}$ with $\mathbf{W}\vec{b}$ yet leaves $[1,1]^\top$ untouched to apply $\vec{h}'_{\mathrm{wrong}}=[1/2,1/2]^\top$, effective raw weights become $\vec h_{\mathrm{wrong}}=\mathbf W^H[1/2,1/2]^\top=[(1-3/\sqrt{7})/2,\ 1/\sqrt{7}]^\top$, reducing target response to

$$\begin{aligned}
H_{\mathrm{wrong}}&=\vec{h}_{\mathrm{wrong}}^H\vec{a},\\
&=\frac{1-1/\sqrt{7}}{2},\\
&\approx0.3110177635.
\end{aligned}\tag{16-8}$$

Execution raises no runtime warnings and noise is whitened, yet nearly $70\%$ of target amplitude is silently attenuated. On $\vec{b}=[0,2]^\top$, OLS, diagonal-only, and full GLS output $1$, $2/5$, and $-1/2$ respectively ($-1/2$ is a noisy parameter estimate, not a negative variance), whereas the mismatched pipeline outputs $2/\sqrt{7}\approx 0.7559$.

See `correlated_gls_demo()` in the [Appendix A experiments module](../codes/chapters/appendix_a/appendix_a_experiments.py) for full verification. On physical arrays with covariance or gain errors, large opposing weights amplify mismatch, which motivates the diagonal-loading WNG constraints of Chapter 5.

---

> 📄 Page Info: 4 figures (Figures 43, 44, 60, 177) | [Back to Overview](00_overview.md)
