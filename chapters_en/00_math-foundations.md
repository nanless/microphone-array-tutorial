🌐 [简体中文](../chapters/00_math-foundations.md) ｜ **English**

> Chapter 0 · Previous: [15-Minute Two-Mic Boot Camp](00a_quickstart.md) | Next: [Chapter 1: Problem Definition](01_problem-definition.md) | [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) | [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## 0. On-Demand Math Warm-Up & Book-Wide Tool Index

> **This chapter is not a gatekeeper before Chapter 1.** Beginners can jump straight into [Chapter 1](01_problem-definition.md); inline intuition and micro-toys explain every concept as it arises. Use this page as a **quick mental-math warm-up** and **master lookup index**. All full proofs and long derivations live in the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) (`M-01`–`M-18`) and [Appendix C](18_appendix-advanced-math.md).

| Warm-Up Card | Location & Figure | Confusion Resolved in One Line | Full Proof |
|---|---|---|---|
| **Card 1: Decibels & Noise Averaging** | [§0.1](#sec-0-1) (Fig. 129) | Doubling amplitude adds `+6 dB`, doubling power adds `+3 dB`, and $M$ mics gain $10\log_{10}M$ | [Chapter 1](01_problem-definition.md) |
| **Card 2: Phasors & Conjugate Inner Product** | [§0.2.2](#sec-0-2-2), [§0.2.5](#sec-0-2-5) | Delays rotate phasors by negative phase; beamformer inner products require conjugation $\vec w^H\vec a$ | [M-01](../deep-dives_en/math-toolbox.md#card-m01) |
| **Card 3: STFT & COLA Reconstruction** | [§0.2.3](#sec-0-2-3), [§0.2.4](#sec-0-2-4) (Fig. 84) | Unpadded FFTs wrap tails around; sqrt-Hann windows reconstruct speech losslessly | [M-05](../deep-dives_en/math-toolbox.md#card-m05) · [M-14](../deep-dives_en/math-toolbox.md#card-m14) |
| **Card 4: Pre-Whitening & Spatial Coherence** | [§0.3.2](#sec-0-3-2) (Fig. 131), [§0.5.4](#sec-0-5-4) (Fig. 133) | How $\mathbf R^{-1/2}$ turns tilted noise into a unit circle, and why low-frequency diffuse fields limit DSB | [M-02](../deep-dives_en/math-toolbox.md#card-m02) · [M-12](../deep-dives_en/math-toolbox.md#card-m12) |

The book-wide symbol table and bilingual glossary live in [Appendix A](16_appendix-symbols-math.md#sec-16-1).

---

<a name="sec-0-1"></a>

### 0.1 Warm-Up Card 1: 3D Bearings, Decibels, and Multi-Mic Noise Averaging (Pairs with Chapter 1)

<a name="sec-0-1-1"></a>

#### 0.1.1 3D Cartesian Frame and Default Bearing Angles

Chapters 2–13 share one right-handed Cartesian frame $(x, y, z)$. A linear array lies along the $x$-axis, $+y$ points straight ahead (broadside $0^\circ$), and $+z$ points upward. Horizontal azimuth $\theta_{\mathrm{book}}$ increases **clockwise** from $+y$ toward $+x$, while elevation $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ tilts upward from the horizontal plane. The source-pointing unit vector and four-quadrant angle recovery are:

$$
\vec u = \begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\ \cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\ \sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\theta_{\mathrm{book}} = \operatorname{atan2}(x, y),\qquad
\phi_{\mathrm{el}} = \arcsin\!\left(\frac{z}{r}\right). \tag{0-1}
$$

Avoid one classic coding bug: because $+y$ defines broadside $0^\circ$, pass `atan2(x, y)` with `x` first and `y` second. Rightward $(1, 0)$ yields `+90°` and broadside $(0, 1)$ yields `0°`. Conversions across all four international frames (AmbiX, SOFA, SH) and $\mathrm{SO}(3)$ rotations live in [Card M-13](../deep-dives_en/math-toolbox.md#card-m13) and [Appendix C §18.1](18_appendix-advanced-math.md#sec-18-1).

<a name="sec-0-1-2"></a>

#### 0.1.2 Dual Decibel Scales and the `+3 / +6 dB` Mental-Math Card

Decibels are always defined on a **power (energy or variance) ratio**. Only when both signals share the same impedance so that $P \propto |A|^2$ does pulling the exponent $2$ outside the logarithm turn $10$ into $20$:

$$
\Delta L_{\mathrm{dB}} = 10\log_{10}\!\left(\frac{P_2}{P_1}\right) = 20\log_{10}\!\left(\frac{|A_2|}{|A_1|}\right). \tag{0-2}
$$

Consider $M$ microphones with mutually uncorrelated self-noise. Aligning and summing target speech boosts coherent **amplitude** by $M$ (power by $M^2$, or $+20\log_{10}M\ \mathrm{dB}$), whereas $M$ independent noise streams add in **power** to $M$ times single-mic power ($+10\log_{10}M\ \mathrm{dB}$). Subtracting the two gives the net white-noise SNR gain:

$$
G_{\mathrm{SNR}}(M) = 20\log_{10} M - 10\log_{10} M = 10\log_{10} M\ \mathrm{dB}. \tag{0-3}
$$

**Mental-math benchmarks**: doubling power adds `+3.0 dB` and doubling amplitude adds `+6.0 dB`; a $10\times$ power jump adds `+10 dB` and a $10\times$ amplitude jump adds `+20 dB`. Every doubling of microphone count therefore adds `+3.01 dB` in ideal white noise (`+6.0 dB` for 4 mics, `+9.0 dB` for 8, `+12.0 dB` for 16). Figure 129 displays both scales and this SNR gap ([full size](../figures_en/fig129_db_scale_noise_averaging.png)):

![Figure 129: Decibel power/amplitude dual scales and coherent multi-mic summation gain](../figures_en/fig129_db_scale_noise_averaging.png)

Panel `(a)` highlights the $2\times$ slope difference between amplitude and power at `2×` and `10×`. Panel `(b)` shows the vertical gap between coherent target gain $20\log_{10}M$ (blue) and uncorrelated noise $10\log_{10}M$ (dashed red)—that gap is the net SNR gain. Fixed-point SQNR headroom is covered in [Chapter 10 §10.3](10_engineering-practice.md#sec-10-3).

---

<a name="sec-0-2"></a>

### 0.2 Warm-Up Cards 2 & 3: Phasors, STFT, and Conjugate Inner Products (Pairs with Chapters 2–3)

<a name="sec-0-2-1"></a>

#### 0.2.1 One-Line Intuition for the Near-Field / Far-Field Boundary

When a source sits far enough from a centered aperture of size $D$ that the center-to-edge spherical wavefront path error $\Delta r \approx \frac{(D/2)^2}{2r} = \frac{D^2}{8r}$ stays within $\lambda/16$ (phase error $\le \pi/8 = 22.5^\circ$), we can safely model it as a flat plane wave. That threshold is the **Fraunhofer far-field distance**:

$$
r_{\mathrm{F}} = \frac{2D^2}{\lambda} = \frac{2D^2 f}{c}. \tag{0-4}
$$

Quick check: for a $D = 0.10\ \mathrm{m}$ smart speaker at $3.43\ \mathrm{kHz}$ ($\lambda = 0.10\ \mathrm{m}$), $r_{\mathrm{F}} = 0.20\ \mathrm{m}$, so a talker at $1\ \mathrm{m}$ is well inside the far field. For a $1\ \mathrm{m}$ acoustic camera, $r_{\mathrm{F}}$ jumps to $20\ \mathrm{m}$. The second-order Fresnel expansion lives in [Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2) and [Card M-12](../deep-dives_en/math-toolbox.md#card-m12).

<a name="sec-0-2-2"></a>

#### 0.2.2 Warm-Up Card 2 (Part 1): Rotating Phasors and Negative Delay Phase

Viewing a cosine as the real-axis shadow of an arrow spinning on the unit circle turns time delays into complex multiplication ($\omega = 2\pi f$):

$$
e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi,\qquad
\cos\bigl(\omega(t - \tau)\bigr) = \operatorname{Re}\!\left\{e^{-\mathrm{j}\omega\tau}\,e^{\mathrm{j}\omega t}\right\}. \tag{0-5}
$$

Keep one sign rule fixed: **a positive arrival lag $\tau > 0$ rotates less far, multiplying the spectrum by negative phase $e^{-\mathrm{j}\omega\tau}$**. At $1000\ \mathrm{Hz}$, a $250\ \mu\mathrm{s}$ lag (quarter cycle) multiplies by $-\mathrm{j}$, while a $500\ \mu\mathrm{s}$ lag (half cycle) multiplies by $-1$ and cancels the original wave.

<a name="sec-0-2-3"></a>

#### 0.2.3 Warm-Up Card 3 (Part 1): Parseval Conservation and Zero-Padded Convolution

The discrete Fourier transform obeys **Parseval's energy conservation law**—total time-domain energy equals frequency-domain energy divided by $N$:

$$
\sum_{n=0}^{N-1} |x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1} |X[k]|^2. \tag{0-6}
$$

Multiplying two $N$-point FFTs directly computes **circular convolution**, wrapping the tail back onto the front. To match linear convolution exactly, zero-pad both sequences to length $N_{\mathrm{pad}} \ge L_x + L_h - 1$ first. Full details appear in [Card M-05](../deep-dives_en/math-toolbox.md#card-m05).

<a name="sec-0-2-4"></a>

#### 0.2.4 Warm-Up Card 3 (Part 2): STFT Framing and Lossless COLA Reconstruction

Slicing speech into windowed frames of length $N$ and hop $H$ produces the multichannel STFT $X_m[k, \ell]$. For inverse STFT overlap-add to reconstruct speech without amplitude ripple, the product of analysis window $w_a$ and synthesis window $w_s$ must sum to a positive constant—the **COLA condition**:

$$
g[n] = \sum_{\ell} w_s[n - \ell H]\,w_a[n - \ell H] = C > 0. \tag{0-7}
$$

At $50\%$ overlap, periodic Hann analysis with rectangular synthesis (OLA) or symmetric sqrt-Hann windows (WOLA) holds $g[n] = 1.0$ flat. Using full Hann on both ends ripples heavily at $50\%$ overlap and needs $75\%$ overlap to flatten at $1.5$. Figure 84 shows all three mechanisms ([full size](../figures_en/fig84_complex_phasor_fourier.png)):

![Figure 84: Linear delay phase slope, zero-padded linear convolution, and COLA overlap-add reconstruction](../figures_en/fig84_complex_phasor_fourier.png)

- **`(a)` Linear delay phase slope**: At $f_s = 16\ \mathrm{kHz}$, delays of $1$, $2$, and $4$ samples trace straight unwrapped lines $\phi(f) = -2\pi f\tau_0$; longer delays tilt steeper.
- **`(b)` Circular vs. zero-padded convolution**: Unpadded $N = 4$ FFT convolution (red triangles) wraps `y[4] = 0.5` into $n = 0$, whereas zero-padding to $N_{\mathrm{pad}} = 8$ (green squares) matches exact 6-sample linear convolution (blue circles).
- **`(c)` STFT window sum ($N = 32$)**: Both $50\%$ Hann OLA and sqrt-Hann WOLA stay flat at `1.0`. Unnormalized $50\%$ squared Hann oscillates between `0.50` and `1.00`, while $75\%$ overlap flattens to `1.5`.

<a name="sec-0-2-5"></a>

#### 0.2.5 Warm-Up Card 2 (Part 2): Conjugate Inner Product $\vec w^H\vec a$ and Hermitian Matrices

Stacking microphone phasors into a column vector leads to two core operations—the **conjugate inner product** and **Hermitian eigendecomposition** ($\mathbf R^H = \mathbf R$):

$$
\vec w^H \vec a = \sum_{m=1}^{M} w_m^*\, a_m,\qquad
\mathbf R = \mathbf U \boldsymbol\Lambda \mathbf U^H = \sum_{m=1}^{M} \lambda_m \vec u_m \vec u_m^H. \tag{0-8}
$$

**Why can you never drop the conjugate $^H$?** Check a two-mic example with $\vec a = [1, \mathrm{j}]^\top$ and matched weights $\vec w = \frac{1}{2}\vec a$:

- Using $\vec w^H\vec a = \frac{1}{2}(1 + (-\mathrm{j})\mathrm{j}) = \mathbf{1}$ cancels inter-mic phase and passes target speech at $100\%$.
- Dropping conjugation gives $\vec w^\top\vec a = \frac{1}{2}(1 + \mathrm{j}^2) = \mathbf{0}$, doubling the phase offset and canceling speech to silence.

This conjugation rule anchors [Chapter 2](02_basics-signal-model.md) and [Micro-Toy 02 (Steering Conjugation)](../micro_toys/toy02_steering_conjugate.py). See [Card M-01](../deep-dives_en/math-toolbox.md#card-m01) for the full spectral proof.

---

<a name="sec-0-3"></a>

### 0.3 Warm-Up Card 4 (Part 1) & Matrix Tool Index (Pairs with Chapters 3–5)

<a name="sec-0-3-1"></a>

#### 0.3.1 Least Squares, Orthogonal Projection, and Pseudoinverse (Index)

Least squares projects observations orthogonally onto the signal subspace so residuals stay perpendicular to the model. This underpins subspace DOA in [Chapter 4](04_doa-estimation.md) and SI-SDR in [Chapter 8](08_speech-separation.md); see [Card M-02](../deep-dives_en/math-toolbox.md#card-m02) for proofs and hand checks.

<a name="sec-0-3-2"></a>

#### 0.3.2 Eigenvalue Geometry and Symmetric Pre-Whitening $\mathbf R^{-1/2}$ (Figure 131)

Correlated room noise forms a tilted ellipsoid in channel space. In $\mathbf R = \mathbf U\boldsymbol\Lambda\mathbf U^H$, eigenvectors $\vec u_m$ point along principal axes of semi-length $\sqrt{\lambda_m}$. Left-multiplying by the **symmetric pre-whitening matrix** turns that ellipsoid into an isotropic unit circle:

$$
\tilde{\vec x} = \mathbf R^{-1/2}\vec x = \boldsymbol\Lambda^{-1/2}\mathbf U^H \vec x,\qquad
\tilde{\mathbf R} = \mathbb{E}[\tilde{\vec x}\tilde{\vec x}^H] = \mathbf I. \tag{0-9}
$$

![Figure 131: Hermitian covariance ellipsoid and three-step symmetric pre-whitening geometry](../figures_en/fig131_hermitian_whitening_geometry.png)

Figure 131 breaks spectral pre-whitening into two geometric moves. First, $\mathbf U^H$ rotates the tilted noise cloud onto the coordinate axes. Second, $\boldsymbol\Lambda^{-1/2}$ rescales it into an isotropic unit circle ($\tilde{\mathbf R} = \mathbf I$), transforming the target steering vector into $\mathbf R^{-1/2}\vec a$. Implementations often use Cholesky factorization $\mathbf R = \mathbf L\mathbf L^H$ to compute triangular whitening $\mathbf L^{-1}\vec x$ (equivalent up to a unitary rotation); see [Card M-02](../deep-dives_en/math-toolbox.md#card-m02).

<a name="sec-0-3-3"></a>

#### 0.3.3 Singular Value Decomposition (SVD), Condition Number, and Tikhonov Loading (Index)

Compact arrays produce ill-conditioned low-frequency covariance matrices. Absolute loading $\mathbf R + \varepsilon\mathbf I$ or relative loading $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$ lifts tiny singular values to prevent white-noise blow-up; see [Card M-03](../deep-dives_en/math-toolbox.md#card-m03) and [Chapters 3 & 5](05_beamforming.md).

<a name="sec-0-3-4"></a>

#### 0.3.4 Woodbury Matrix Inversion Identity (Index)

During frame-by-frame rank-one covariance updates, the Woodbury and Sherman–Morrison identities cut per-frame inversion cost from $O(M^3)$ to $O(M^2)$. Formulas and Schur complements appear in [Card M-04](../deep-dives_en/math-toolbox.md#card-m04) and [Chapters 6 & 7](06_aec.md).

<a name="sec-0-3-5"></a>

#### 0.3.5 Toeplitz, Circulant Matrices, and DFT Diagonalization (Index)

The DFT matrix diagonalizes every circulant matrix in one shot, giving PBFDAF its algebraic link from time-domain convolution to bin-wise multiplication. Full proofs and Vandermonde rank results live in [Card M-05](../deep-dives_en/math-toolbox.md#card-m05) and [Chapters 3 & 6](06_aec.md).

<a name="sec-0-3-6"></a>

#### 0.3.6 Rayleigh Quotient and Generalized Eigenvalue Decomposition (GEV) (Index)

Maximizing output SINR reduces to solving $\mathbf R_{ss}\vec w = \lambda\mathbf R_{nn}\vec w$—geometrically, pre-whitening noise before pointing at the strongest target direction. Joint diagonalization and leakage analysis appear in [Card M-06](../deep-dives_en/math-toolbox.md#card-m06) and [Chapters 5 & 13](05_beamforming.md).

---

<a name="sec-0-4"></a>

### 0.4 Complex Calculus & Constrained Optimization Index (Pairs with Chapters 4–6)

<a name="sec-0-4-1"></a>

#### 0.4.1 Wirtinger Complex Calculus and Steepest Descent (Index)

For real-valued objectives such as $\vec w^H\mathbf R\vec w$, treat $\vec w$ and $\vec w^*$ as formally independent variables. Setting $\nabla_{\vec w^*} J = \vec 0$ finds stationary points, and $-\nabla_{\vec w^*} J$ gives the steepest-descent direction; see [Card M-08](../deep-dives_en/math-toolbox.md#card-m08) and [Chapters 5, 6, 8](05_beamforming.md).

<a name="sec-0-4-2"></a>

#### 0.4.2 Complex Lagrange Multipliers, MVDR/LCMV, and Frost Projection (Index)

Minimizing noise power under linear distortionless constraints yields closed-form MVDR and LCMV weights, while Frost's algorithm projects gradients into the constraint nullspace online. Full derivations live in [Chapter 5 §5.3 and §5.5–§5.6](05_beamforming.md#sec-5-3) and [Card M-08](../deep-dives_en/math-toolbox.md#card-m08).

<a name="sec-0-4-3"></a>

#### 0.4.3 Gauss–Newton and Levenberg–Marquardt Iteration (Index)

Nonlinear least-squares problems such as near-field hyperbolic localization linearize locally and use LM damping to blend Gauss–Newton steps with gradient descent. Step rules and trust regions appear in [Card M-09](../deep-dives_en/math-toolbox.md#card-m09) and [Chapter 4](04_doa-estimation.md).

---

<a name="sec-0-5"></a>

### 0.5 Complex Statistics, Filtering Index & Warm-Up Card 4 (Part 2): Diffuse Coherence (Pairs with Chapters 7–11)

<a name="sec-0-5-1"></a>

#### 0.5.1 Bayesian Inference, Complex Gaussians, and Covariance Estimation (Index)

Interior STFT bins behave as circularly symmetric (proper) complex Gaussians with zero pseudo-covariance, whereas DC and Nyquist bins stay real and improper. Properness checks and log-odds fusion live in [Card M-10](../deep-dives_en/math-toolbox.md#card-m10) and [Chapters 7 & 15](07_wpe-dereverberation.md).

<a name="sec-0-5-2"></a>

#### 0.5.2 Fisher Information and the Cramér–Rao Lower Bound (CRLB) (Index)

The CRLB sets the physical variance floor for any unbiased estimator, letting you check whether DOA or TDOA algorithms approach the limit (paired with AIC/MDL for source counting). See [Card M-10](../deep-dives_en/math-toolbox.md#card-m10) and [Chapter 4](04_doa-estimation.md).

<a name="sec-0-5-3"></a>

#### 0.5.3 Wiener Filtering (Wiener–Hopf) and Kalman Filtering (Index)

The multichannel Wiener filter factors into an MVDR spatial beamformer followed by a scalar Wiener post-filter; dynamic Kalman tracking uses the symmetric Joseph covariance update to preserve positive definiteness. Full derivations appear in [Chapters 5, 6, 9](09_source-tracking.md) and [Card M-11](../deep-dives_en/math-toolbox.md#card-m11).

<a name="sec-0-5-4"></a>

#### 0.5.4 Warm-Up Card 4 (Part 2): 3D Diffuse-Field Spatial Coherence (Figure 133)

Room reverberation and ambient noise often arrive uniformly from all directions (an isotropic diffuse field). When mic spacing satisfies $d \ll \lambda$, low-frequency noise hits both sensors nearly in phase. Under a 3D spherical diffuse field, the spatial coherence across spacing $d$ is:

$$
\Gamma_{\mathrm{3D}}(f) = \frac{\sin(2\pi f d / c)}{2\pi f d / c} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right). \tag{0-10}
$$

Watch out for a common NumPy trap: `np.sinc(u)` already includes $\pi$, so call `np.sinc(2 * f * d / c)` without multiplying by `np.pi`. Compare both panels of Figure 133 ([full size](../figures_en/fig133_diffuse_coherence_sinc_j0.png)):

![Figure 133: Spatial coherence of 3D spherical sinc vs. 2D cylindrical J0 diffuse fields](../figures_en/fig133_diffuse_coherence_sinc_j0.png)

- **`(a)` Spatial coherence ($d = 4\ \mathrm{cm}$)**: Coherence approaches `1.0` at low frequencies (limiting DSB). The 3D $\operatorname{sinc}$ curve hits its first zero at $2d/\lambda = 1$ ($4.29\ \mathrm{kHz}$), while the 2D cylindrical $J_0$ curve crosses zero earlier at $3.28\ \mathrm{kHz}$.
- **`(b)` Delay density**: Spatial coherence is the Fourier transform of the arrival-delay distribution $p(\tau)$—a flat 3D box maps to $\operatorname{sinc}$, whereas a U-shaped 2D endfire-weighted density maps to $J_0$. Full proofs live in [Card M-12](../deep-dives_en/math-toolbox.md#card-m12) and [Card M-16](../deep-dives_en/math-toolbox.md#card-m16); spherical harmonics live in [Chapter 14](14_spatial-wearable-arrays.md) and [Appendix C §18.6](18_appendix-advanced-math.md#sec-18-6).

---

<a name="sec-0-6"></a>

### 0.6 Book-Wide Math Lookup Table & Sixteen Foundation Exercises

<a name="sec-0-6-1"></a>

#### 0.6.1 Mathematical Dependency Map for Chapters 1–15 and Appendices A–B

Whenever a derivation appears in later chapters, jump straight to its warm-up card here, its proof card (`M-01`–`M-18`) in the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01), or [Appendix C](18_appendix-advanced-math.md):

| Chapter | Core Algorithm Topics | Warm-Up Cards & Math Toolbox (`M-01`–`M-18`) |
|---|---|---|
| [Chapter 1](01_problem-definition.md) | Multi-mic gain, decibels & binaural cues | [§0.1](#sec-0-1) Eqs. (0-1)–(0-3); [M-01](../deep-dives_en/math-toolbox.md#card-m01), [M-12](../deep-dives_en/math-toolbox.md#card-m12) |
| [Chapter 2](02_basics-signal-model.md) | Steering vectors, STFT & diffuse coloring | [§0.2](#sec-0-2) Eqs. (0-4)–(0-8); [§0.5.4](#sec-0-5-4) Eq. (0-10); [M-01](../deep-dives_en/math-toolbox.md#card-m01), [M-12](../deep-dives_en/math-toolbox.md#card-m12), [M-14](../deep-dives_en/math-toolbox.md#card-m14) |
| [Chapter 3](03_array-geometry.md) | Aperture, grating lobes & sparse coarrays | [§0.1.1](#sec-0-1-1), [§0.2.2](#sec-0-2-2); [M-03](../deep-dives_en/math-toolbox.md#card-m03), [M-05](../deep-dives_en/math-toolbox.md#card-m05), [M-07](../deep-dives_en/math-toolbox.md#card-m07); [Appendix C §18.3](18_appendix-advanced-math.md#sec-18-3) |
| [Chapter 4](04_doa-estimation.md) | GCC/SRP, LM, MUSIC & CRLB | [§0.2.3](#sec-0-2-3), [§0.3](#sec-0-3); [M-02](../deep-dives_en/math-toolbox.md#card-m02), [M-03](../deep-dives_en/math-toolbox.md#card-m03), [M-09](../deep-dives_en/math-toolbox.md#card-m09), [M-10](../deep-dives_en/math-toolbox.md#card-m10), [M-16](../deep-dives_en/math-toolbox.md#card-m16) |
| [Chapter 5](05_beamforming.md) | DSB, MVDR/LCMV, GSC & spherical beams | [§0.2.5](#sec-0-2-5), [§0.3.2](#sec-0-3-2) Eq. (0-9); [M-01](../deep-dives_en/math-toolbox.md#card-m01), [M-06](../deep-dives_en/math-toolbox.md#card-m06), [M-08](../deep-dives_en/math-toolbox.md#card-m08), [M-11](../deep-dives_en/math-toolbox.md#card-m11), [M-15](../deep-dives_en/math-toolbox.md#card-m15), [M-16](../deep-dives_en/math-toolbox.md#card-m16) |
| [Chapter 6](06_aec.md) | NLMS, PBFDAF, RLS & PBFDKF | [§0.2.3](#sec-0-2-3); [M-04](../deep-dives_en/math-toolbox.md#card-m04), [M-05](../deep-dives_en/math-toolbox.md#card-m05), [M-08](../deep-dives_en/math-toolbox.md#card-m08), [M-11](../deep-dives_en/math-toolbox.md#card-m11), [M-14](../deep-dives_en/math-toolbox.md#card-m14) |
| [Chapter 7](07_wpe-dereverberation.md) | Batch/online WPE & MINT | [M-04](../deep-dives_en/math-toolbox.md#card-m04), [M-10](../deep-dives_en/math-toolbox.md#card-m10), [M-11](../deep-dives_en/math-toolbox.md#card-m11), [M-14](../deep-dives_en/math-toolbox.md#card-m14), [M-15](../deep-dives_en/math-toolbox.md#card-m15) |
| [Chapter 8](08_speech-separation.md) | AuxIVA, ILRMA, GSS & SI-SDR | [M-02](../deep-dives_en/math-toolbox.md#card-m02), [M-08](../deep-dives_en/math-toolbox.md#card-m08), [M-15](../deep-dives_en/math-toolbox.md#card-m15), [M-17](../deep-dives_en/math-toolbox.md#card-m17); [Appendix C §18.5](18_appendix-advanced-math.md#sec-18-5) |
| [Chapter 9](09_source-tracking.md) | Kalman, PF, PHD & gating | [M-11](../deep-dives_en/math-toolbox.md#card-m11), [M-13](../deep-dives_en/math-toolbox.md#card-m13), [M-17](../deep-dives_en/math-toolbox.md#card-m17), [M-18](../deep-dives_en/math-toolbox.md#card-m18) |
| [Chapter 10](10_engineering-practice.md) | SRO, fixed-point headroom, WOLA & RTF | [§0.1.2](#sec-0-1-2), [§0.2.4](#sec-0-2-4) Eq. (0-7); [M-03](../deep-dives_en/math-toolbox.md#card-m03), [M-14](../deep-dives_en/math-toolbox.md#card-m14) |
| [Chapter 11](11_selection-guide.md) | Pareto selection & confidence bounds | [§0.2.1](#sec-0-2-1) Eq. (0-4); [M-03](../deep-dives_en/math-toolbox.md#card-m03), [M-15](../deep-dives_en/math-toolbox.md#card-m15), [M-18](../deep-dives_en/math-toolbox.md#card-m18) |
| [Chapter 12](12_acoustic-imaging.md) | Acoustic cameras, DAMAS/NNLS & ANM | [M-07](../deep-dives_en/math-toolbox.md#card-m07), [M-15](../deep-dives_en/math-toolbox.md#card-m15); [Appendix C §18.3–§18.4](18_appendix-advanced-math.md#sec-18-3) |
| [Chapter 13](13_distributed-enhancement.md) | Distributed DANSE, GEV compression & sync | [M-02](../deep-dives_en/math-toolbox.md#card-m02), [M-06](../deep-dives_en/math-toolbox.md#card-m06), [M-11](../deep-dives_en/math-toolbox.md#card-m11), [M-18](../deep-dives_en/math-toolbox.md#card-m18) |
| [Chapter 14](14_spatial-wearable-arrays.md) | FOA/HOA, head rotation & MagLS | [M-13](../deep-dives_en/math-toolbox.md#card-m13), [M-15](../deep-dives_en/math-toolbox.md#card-m15), [M-16](../deep-dives_en/math-toolbox.md#card-m16); [Appendix C §18.1, §18.6](18_appendix-advanced-math.md#sec-18-1) |
| [Chapter 15](15_target-extraction-diarization.md) | Conditioned extraction, distance bubbles & DER | [§0.2.1](#sec-0-2-1); [M-02](../deep-dives_en/math-toolbox.md#card-m02), [M-10](../deep-dives_en/math-toolbox.md#card-m10), [M-17](../deep-dives_en/math-toolbox.md#card-m17) |
| [Appendix A](16_appendix-symbols-math.md) / [B](17_appendix-guide.md) | Symbol dictionary, signed DFT axis & triage | [§0.2.3](#sec-0-2-3), [§0.3.3](#sec-0-3-3); [M-03](../deep-dives_en/math-toolbox.md#card-m03), [M-11](../deep-dives_en/math-toolbox.md#card-m11) |

<a name="sec-0-6-2"></a>

#### 0.6.2 Classic Mathematical and Acoustic Signal Processing References

The warm-up cards here, the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01), and [Appendix C](18_appendix-advanced-math.md) draw on these foundational references:

- **Matrix Analysis & Numerical Linear Algebra**: Horn & Johnson, *Matrix Analysis* (2nd ed., Cambridge, 2012); Golub & Van Loan, *Matrix Computations* (4th ed., Johns Hopkins, 2013).
- **Time–Frequency DSP & Complex Calculus**: Oppenheim & Schafer, *Discrete-Time Signal Processing* (3rd ed., Pearson, 2009); Griffin & Lim, *IEEE TASSP* 32(2), 1984; Brandwood, *IEE Proc. F* 130(1), 1983 (Wirtinger gradients for adaptive arrays).
- **Complex Statistics, Estimation & Tracking**: Schreier & Scharf, *Statistical Signal Processing of Complex-Valued Data* (Cambridge, 2010); Kay, *Fundamentals of Statistical Signal Processing: Estimation Theory* (Prentice Hall, 1993); Bucy & Joseph, *Filtering for Stochastic Processes* (1968).
- **Spatial Acoustics & Optimization**: Williams, *Fourier Acoustics* (Academic Press, 1999); Rafaely, *Fundamentals of Spherical Array Processing* (Springer, 2015); Hunter & Lange, *A Tutorial on MM Algorithms* (2004).

<a name="sec-0-6-3"></a>

#### 0.6.3 Sixteen Runnable Mathematical Foundation Exercises

You do not need to finish all sixteen problems (`E00-01`–`E00-16`) before Chapter 1. Pick exercises matching the acoustic chapter you are reading, verify your math with the pure-NumPy CLI, and consult complete standalone solutions in Vol. 3 ([`solutions_en/exercises/ch00.md`](../solutions_en/exercises/ch00.md#e00-01)):

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list --en
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --exercise E00-11 --en --json
```

Quick selection by chapter: pair [E00-01](#e00-01) and [E00-03](#e00-03)–[E00-05](#e00-05) with Chapters 1–2; pair [E00-06](#e00-06)–[E00-09](#e00-09), [E00-11](#e00-11), and [E00-13](#e00-13)–[E00-14](#e00-14) with Chapters 3–7. The five problems tagged `[★★★ Specialized]` ([E00-02](#e00-02), [E00-10](#e00-10), [E00-12](#e00-12), [E00-15](#e00-15), [E00-16](#e00-16)) pair with [Appendix C](18_appendix-advanced-math.md) on demand.

<a id="e00-01"></a>

#### E00-01: Spherical/AES69 Coordinate Transforms, Direction Cosines, and Second-Order Fresnel Path-Difference Approximation

**Problem.** *Pacing note: on your first pass through Chapters 1–2, solve only for book position $\vec p$, angle $\gamma$ in part (1), and all of part (2). Leave SH and AES69/SOFA conversions ([Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)) for Chapters 5 and 14.*

(1) Given book planar-array coordinates $\theta_{\mathrm{book}} = 30^\circ$, elevation $\phi_{\mathrm{el}} = 45^\circ$, and range $r = 1.5\ \mathrm{m}$, find the SH counterclockwise azimuth $\alpha$, colatitude $\vartheta$, and AES69/SOFA angles $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$.

Then compute book Cartesian position $\vec p$ and AmbiX/SOFA local position $\vec p_{\mathrm{AmbiX}}$. Use the spherical law of cosines to find the angle $\gamma$ to a second direction $(\theta_2, \phi_{\mathrm{el},2}) = (-60^\circ, 0^\circ)$.

(2) At $c = 343\ \mathrm{m/s}$, $f = 3430\ \mathrm{Hz}$, and linear aperture $D = 0.20\ \mathrm{m}$, compute the Fraunhofer boundary $r_{\mathrm{F}}$. For a near-field source at $r = 0.50\ \mathrm{m}$, $\theta = 30^\circ$ hitting sensor $x_m = +0.10\ \mathrm{m}$, compare the exact path difference, first-order plane-wave error, and second-order Fresnel phase error.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-01">
<summary>Hint and Full Solution (Vol. 3 · E00-01)</summary>

- **Starting hint**: Write the spherical-to-Cartesian direction cosines first, then apply a second-order Taylor expansion to compare spherical and far-field path differences.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-01](../solutions_en/exercises/ch00.md#e00-01)
</details>

<a id="e00-02"></a>

#### E00-02: 3D Orthogonal Rotation Group $\mathrm{SO}(3)$ Composition, Norm-Preserving Inverse, and Rigid-Body Mapping [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.1](18_appendix-advanced-math.md#sec-18-1) (supports rigid-body attitude transforms in Chapters 9 and 14; see [Appendix C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2)).

**Problem.** Using Eq. (18-2) of [Appendix C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2) for $\mathbf R_z(90^\circ)$ and $\mathbf R_y(90^\circ)$: (1) compute $\mathbf R_{zy} = \mathbf R_z(90^\circ)\mathbf R_y(90^\circ)$ and $\mathbf R_{yz} = \mathbf R_y(90^\circ)\mathbf R_z(90^\circ)$. Compare their actions on $\vec e_x = [1, 0, 0]^\top$ and compute the commutator Frobenius norm $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F$.

(2) On $\vec v = [1, 2, 2]^\top$, verify norm preservation and transpose inverse recovery $\mathbf R_{zy}^\top(\mathbf R_{zy}\vec v) = \vec v$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-02">
<summary>Hint and Full Solution (Vol. 3 · E00-02)</summary>

- **Starting hint**: Verify orthogonality and determinant constraints of the rotation matrices first, then test whether changing multiplication order alters the result.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-02](../solutions_en/exercises/ch00.md#e00-02)
</details>

<a id="e00-03"></a>

#### E00-03: Complex Phasor Addition, Microsecond Delay Phase Slope, and Amplitude/Power Decibel Scales

**Problem.** (1) At $f_0 = 1000\ \mathrm{Hz}$, find the resultant magnitude and phase when a unit direct phasor adds to a unit phasor delayed by $\tau_q = 250\ \mu\mathrm{s}$ or $\tau_d = 500\ \mu\mathrm{s}$. (2) A pure-delay channel shows unwrapped phases $\{-\pi/8, -3\pi/8, -5\pi/8\}\ \mathrm{rad}$ at $\{500, 1500, 2500\}\ \mathrm{Hz}$; verify linearity and solve for group delay $\tau_0$. (3) Compute the coherent target gain, uncorrelated white-noise gain, and net SNR gain for $M = 4$ mics. Compare framewise dB averaging with pooled-energy dB for two equal-denominator frames with power ratios $\{1, 99\}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-03">
<summary>Hint and Full Solution (Vol. 3 · E00-03)</summary>

- **Starting hint**: Convert real sinusoids to complex phasors via Euler's formula, then keep amplitude ($20\log_{10}$) and power ($10\log_{10}$) dB conversions distinct.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-03](../solutions_en/exercises/ch00.md#e00-03)
</details>

<a id="e00-04"></a>

#### E00-04: DFT Parseval Energy Conservation, Circular Wrap-Around Aliasing, and Zero-Padded Linear Convolution

**Problem.** Given $x = [1, 2, -1, 0]^\top$ and $h = [1, 0.5, -0.5]^\top$: (1) compute the $4$-point DFT $X[k]$ and verify conjugate symmetry plus Parseval's identity in Eq. (0-6). (2) Compute the exact $6$-sample linear convolution by hand, and compare unpadded $N = 4$ circular wrap-around error against zero-padded $N_{\mathrm{pad}} = 8$ FFT convolution.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-04">
<summary>Hint and Full Solution (Vol. 3 · E00-04)</summary>

- **Starting hint**: Check Parseval energy under the DFT first, then compare circular wrap-around against zero-padded linear convolution support.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-04](../solutions_en/exercises/ch00.md#e00-04)
</details>

<a id="e00-05"></a>

#### E00-05: COLA Perfect-Reconstruction Verification for Periodic Hann and Square-Root Hann Windows

**Problem.** Apply the $N = 8$ periodic Hann window $w_{\mathrm{Hann}}[r] = \frac{1}{2}\bigl(1 - \cos\frac{2\pi r}{8}\bigr)$ ($r = 0, \ldots, 7$) to the $32$-sample test sequence $x[n] = \cos\!\left(\frac{2\pi\cdot 3n}{32}\right) + 0.5\sin\!\left(\frac{2\pi\cdot 7n}{32}\right)$ ($n = 0, \ldots, 31$).

Compare steady-interior denominator envelopes and maximum reconstruction errors across four setups: (1) $50\%$-overlap Hann analysis + rectangular synthesis OLA; (2) $50\%$-overlap symmetric sqrt-Hann WOLA; (3) unnormalized $50\%$-overlap double full Hann; (4) normalized $75\%$-overlap double full Hann.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-05">
<summary>Hint and Full Solution (Vol. 3 · E00-05)</summary>

- **Starting hint**: Sum all overlapping windows (or analysis–synthesis window products) over one hop period to test whether the overlap-add sum stays constant.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-05](../solutions_en/exercises/ch00.md#e00-05)
</details>

<a id="e00-06"></a>

#### E00-06: Complex Column-Space Orthogonal Projector $\mathbf P_{\mathcal R(\mathbf A)}$, Idempotent Hermiticity, and Four-Subspace Decomposition

**Problem.** For full-column-rank $\mathbf A$ below and $\vec b = [1, 0, \mathrm{j}]^\top$:

$$\mathbf A = \begin{bmatrix}1 & 0\\ \mathrm{j} & 1\\ 0 & -\mathrm{j}\end{bmatrix},$$

compute $\mathbf P_{\mathcal R(\mathbf A)}$, the unit left-nullspace basis $\vec u_n \in \mathcal N(\mathbf A^H)$, and the orthogonal decomposition $\vec b = \vec b_\parallel + \vec b_\perp$. Verify idempotence, residual orthogonality, and the Pythagorean norm identity.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-06">
<summary>Hint and Full Solution (Vol. 3 · E00-06)</summary>

- **Starting hint**: Construct the column-space projection matrix from normal equations first, then check idempotence, Hermiticity, and residual orthogonality.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-06](../solutions_en/exercises/ch00.md#e00-06)
</details>

<a id="e00-07"></a>

#### E00-07: SVD $\ell_2$ Condition Number, Ill-Conditioned Noise Amplification, and Tikhonov Diagonal Loading

**Problem.** Let $\mathbf G = \mathbf U\operatorname{diag}(10.0, 0.01)$ with $\mathbf V = \mathbf I_2$ and left singular matrix:

$$\mathbf U = [\vec u_1, \vec u_2] = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}.$$

Set $\vec x_{\mathrm{true}} = [1, 0]^\top$ and perturbation $\Delta\vec y = 0.10\vec u_2$ ($1\%$ relative error). Compute $\kappa_2(\mathbf G)$, the unregularized inversion error, and the Tikhonov solution and error reduction at $\varepsilon = 0.10$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-07">
<summary>Hint and Full Solution (Vol. 3 · E00-07)</summary>

- **Starting hint**: Measure ill-conditioning via the ratio of extreme singular values first, then trace how diagonal loading lifts small singular values to cap noise gain.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-07](../solutions_en/exercises/ch00.md#e00-07)
</details>

<a id="e00-08"></a>

#### E00-08: Sherman–Morrison–Woodbury Inversion Lemma, Rank-One Covariance Update, and Block Schur-Complement Determinant

**Problem.** *Pacing note: on pass one, complete part (1) for the rank-one Woodbury inverse and interferer null depth. Part (2) relies on [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) and can wait until needed.*

Let $\mathbf R = \mathbf I_3 + 2\vec u\vec u^H$ with $\vec u = [1, \mathrm{j}, -1]^\top$. (1) Write $\mathbf R$ explicitly, compute $\mathbf R^{-1}$ using the rank-one Woodbury formula in [Card M-04](../deep-dives_en/math-toolbox.md#card-m04), and find the compression ratio $\|\mathbf R^{-1}\vec u\|_2 / \|\vec u\|_2$.

(2) Partition $\mathbf R$ into top-left $2\times 2$ block $\mathbf A_{11}$ and scalar $a_{22}$. Compute Schur complement $S$ and verify Eq. (18-5) of [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2): $\det\mathbf R = \det(\mathbf A_{11})\cdot S = 1 + 2\|\vec u\|_2^2$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-08">
<summary>Hint and Full Solution (Vol. 3 · E00-08)</summary>

- **Starting hint**: Apply the Sherman–Morrison rank-1 update against direct inversion first, then eliminate a block row to write the Schur complement.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-08](../solutions_en/exercises/ch00.md#e00-08)
</details>

<a id="e00-09"></a>

#### E00-09: Hermitian Rayleigh Quotient Extrema, Generalized Eigenvalue Problem (GEV), and Whitened Joint Diagonalization

**Problem.** Given rank-one target $\mathbf R_{ss} = \vec a\vec a^H$ ($\vec a = [1, \mathrm{j}]^\top$) and symmetric colored noise:

$$\mathbf R_{nn} = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix},$$

compute by hand the Cholesky factor $\mathbf L$, whitened target vector $\mathbf L^{-1}\vec a$, generalized eigenvalues, and joint diagonalizer $\boldsymbol{\Phi}$. Compare the GEV optimal SINR against unwhitened matched filtering $\vec w = \vec a$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-09">
<summary>Hint and Full Solution (Vol. 3 · E00-09)</summary>

- **Starting hint**: Pre-whiten $\mathbf R_{nn}$ with its Cholesky factor $\mathbf L$ to turn the GEV problem into a standard Hermitian eigenproblem on $\mathbf L^{-1}\vec a$.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-09](../solutions_en/exercises/ch00.md#e00-09)
</details>

<a id="e00-10"></a>

#### E00-10: Column-Major $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$, Kronecker Spectral Laws, and Khatri–Rao Coarray Identity [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) (supports tensor products and coarrays in Chapters 3, 7, and 12).

**Problem.** (1) For the complex $2\times 2$ matrices below, verify Eq. (18-6) $\operatorname{vec}(\mathbf A\mathbf X\mathbf B) = (\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ and compute the $\ell_2$ error when substituting $\mathbf B^H$ by mistake:

$$\begin{aligned}
\mathbf A &= \begin{bmatrix}1 & \mathrm{j}2\\ -\mathrm{j} & 0.5\end{bmatrix},\qquad
\mathbf X = \begin{bmatrix}2 & -1+\mathrm{j}\\ \mathrm{j}0.5 & 3\end{bmatrix},\\
\mathbf B &= \begin{bmatrix}1+\mathrm{j} & -0.5\\ 2 & 1-\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

(2) Verify Kronecker trace and eigenvalues for $\mathbf P = \operatorname{diag}(2, 5)$ and:

$$\mathbf Q = \begin{bmatrix}3 & 1\\ 1 & 3\end{bmatrix}.$$

(3) For sparse array $\{0, 1, 3\}d$ with $\psi_1 = 0.35\pi$, $\psi_2 = -0.55\pi$ ($A_{mk} = e^{+\mathrm{j}p_m\psi_k}$), $\vec p = [2, 1]^\top$, and $\sigma_v^2 = 0.25$, verify the Khatri–Rao virtual aperture identity Eq. (18-7) and Hadamard positive semidefiniteness.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-10">
<summary>Hint and Full Solution (Vol. 3 · E00-10)</summary>

- **Starting hint**: Expand $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ column by column to verify dimensions, then rewrite diagonal covariance terms via the Khatri–Rao product.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-10](../solutions_en/exercises/ch00.md#e00-10)
</details>

<a id="e00-11"></a>

#### E00-11: Wirtinger Conjugate Gradient Verification and Closed-Form MVDR/LCMV via Lagrange Multipliers

**Problem.** Consider a 3-mic covariance $\mathbf R = \mathbf I_3 + 2\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ with $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$ and $\vec a_{\mathrm{int}} = [1, \mathrm{j}, -1]^\top$.

(1) At $\vec w_0 = [0.4-\mathrm{j}0.2,\ -0.3+\mathrm{j}0.5,\ 0.2+\mathrm{j}0.1]^\top$ along $\delta\vec w = [0.3+\mathrm{j}0.4,\ -0.2+\mathrm{j}0.1,\ 0.5-\mathrm{j}0.3]^\top$, use central finite differences ($\varepsilon = 10^{-6}$) to verify the Wirtinger conjugate gradient $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$ and directional derivative in [Card M-08](../deep-dives_en/math-toolbox.md#card-m08).

(2) Derive closed-form MVDR weights and two-constraint hard-null LCMV weights ($\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$, $\vec f = [1, 0]^\top$), then compare their output powers.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-11">
<summary>Hint and Full Solution (Vol. 3 · E00-11)</summary>

- **Starting hint**: Perturb $\vec w_0$ along $\delta\vec w$ to check $2\operatorname{Re}\{\delta\vec w^H\nabla_{\vec w^*}J\}$, then set the constrained Lagrangian conjugate gradient to zero.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-11](../solutions_en/exercises/ch00.md#e00-11)
</details>

<a id="e00-12"></a>

#### E00-12: NNLS KKT Complementary Slackness Check and Monotonic Majorization–Minimization (MM) Descent [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2) and [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) (supports NNLS/DAMAS and MM/IRLS in Chapters 7, 8, and 12).

**Problem.** (1) Given $\mathbf P$ below and $\vec b = [1.0, -0.2]^\top$, compare unconstrained LS, clipped $\max(\vec q_{\mathrm{LS}}, \vec 0)$, and true NNLS against Eq. (18-9) KKT conditions. (2) Given $\mathbf A$ below and noiseless observation $\vec y = \mathbf A[1.5, 0, -0.8]^\top = [1.74, -0.10]^\top$:

$$\begin{aligned}
\mathbf P &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\\
\mathbf A &= \begin{bmatrix}1.0 & 0.6 & -0.3\\ 0.2 & 1.0 & 0.5\end{bmatrix}.
\end{aligned}$$

In part (2), compute step 1 of IRLS on $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + 0.05\sum_{i=1}^3\sqrt{\lvert x_i\rvert^2 + 10^{-4}}$ ($\delta = 10^{-2}$) starting from $\vec x^{(0)} = \vec 0$. Verify majorization and monotonic descent across $25$ MM iterations.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-12">
<summary>Hint and Full Solution (Vol. 3 · E00-12)</summary>

- **Starting hint**: Check complementary slackness under non-negativity first, then construct a majorizing surrogate tangent at the current iterate.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-12](../solutions_en/exercises/ch00.md#e00-12)
</details>

<a id="e00-13"></a>

#### E00-13: Proper vs. Improper Complex Gaussian Pseudo-Covariance, Real-Endpoint DFT Exception, and Scalar Delay CRLB

**Problem.** (1) Compute variance $R_{zz}$ and pseudo-covariance $C_{zz}$ for zero-mean complex variables with $(\sigma_u^2, \sigma_v^2, \rho) = (0.5, 0.5, 0)$ and $(0.8, 0.2, 0.5)$. (2) Find theoretical variance and pseudo-variance at every bin of an $8$-point unitary DFT of unit-variance real white noise. (3) At $f = 1000\ \mathrm{Hz}$, $\mathrm{SNR} = 10$, and $L = 25$, write the $2\times 2$ FIM and compute two-mic TDOA CRLB standard deviations for known vs. unknown initial phase.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-13">
<summary>Hint and Full Solution (Vol. 3 · E00-13)</summary>

- **Starting hint**: Evaluate $\mathbb{E}[zz^*]$ versus $\mathbb{E}[zz]$ to separate proper from improper bins, then invert the $2\times 2$ Fisher matrix via Schur complement.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-13](../solutions_en/exercises/ch00.md#e00-13)
</details>

<a id="e00-14"></a>

#### E00-14: LMMSE Wiener–Hopf Orthogonality Check and Linear-Gaussian Kalman Predict–Innovation–Joseph Update

**Problem.** (1) For $\vec x = \vec a s + \vec n$ with $\phi_s = 2.0$, $\vec a = [1, 1]^\top$, and $\mathbf R_{nn}$ below, compute $\vec w_{\mathrm{W}}$ and $\mathrm{MMSE}$. Verify residual orthogonality $\mathbb{E}[e\vec x^H] = \vec 0^\top$ and the MVDR + scalar Wiener factorization in [Card M-11](../deep-dives_en/math-toolbox.md#card-m11):

$$\mathbf R_{nn} = \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\qquad
\mathbf F = \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}.$$

(2) Given transition $\mathbf F$, $\mathbf H = [1, 0]$, $\mathbf Q = \operatorname{diag}(0, 1)$, $R = 3.0$, $\hat{\vec s}_{0|0} = [10, 2]^\top$, $\mathbf P_{0|0} = \operatorname{diag}(4, 1)$, and $z_1 = 13.5$, compute one Kalman predict/update step with Joseph covariance.

Next, perturb the gain to $\tilde{\mathbf K} = [0.75, 0.20]^\top$ and compare the asymmetry of shorthand $(\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P_{1|0}$ against the exact Joseph covariance Frobenius distance.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-14">
<summary>Hint and Full Solution (Vol. 3 · E00-14)</summary>

- **Starting hint**: Factor $\vec w_{\mathrm{W}}$ with Woodbury to isolate MVDR plus a scalar gain, then evaluate both shorthand and Joseph posterior updates at $\tilde{\mathbf K}$.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-14](../solutions_en/exercises/ch00.md#e00-14)
</details>

<a id="e00-15"></a>

#### E00-15: Permutation-Invariant Cost Matrix, Greedy Suboptimality Counterexample, and Hungarian Global Optimal Assignment [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3) (supports multi-speaker permutation and data association in Chapters 8, 9, and 15).

**Problem.** For the $3\times 3$ cost matrix $\mathbf C$ below (1-based indices $1, 2, 3$):

$$\mathbf C = \begin{bmatrix}1 & 2 & 9\\ 2 & 9 & 9\\ 9 & 3 & 4\end{bmatrix},$$

compare greedy local assignment against Hungarian global optimal assignment. Construct dual potentials $(\vec u, \vec v)$ certifying zero duality gap via Eq. (18-15), and verify invariance under simultaneous row/column permutation $[3, 1, 2]$ (0-based `[2, 0, 1]`).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-15">
<summary>Hint and Full Solution (Vol. 3 · E00-15)</summary>

- **Starting hint**: Enumerate total costs across all valid permutations first, then contrast greedy local picks against globally optimal bipartite matching.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-15](../solutions_en/exercises/ch00.md#e00-15)
</details>

<a id="e00-16"></a>

#### E00-16: Cylindrical/Spherical Bessel Recurrence, Legendre Interval Orthogonality, and Spherical Harmonic Addition Theorem [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.6](18_appendix-advanced-math.md#sec-18-6) (supports spherical-harmonic spatial audio in Chapter 5 §5.8 and Chapter 14).

**Problem.** (1) Evaluate $J_0(2), J_1(2), J_2(2)$ to check recurrence Eq. (18-17), and verify Jacobi–Anger truncation ($\lvert m\rvert \le 18$) in Eq. (18-18) at $\kappa r = 1.8$, $\alpha - \alpha_s = 0.65\ \mathrm{rad}$.

(2) At the first open-sphere null $\kappa R = \pi$, check the Wronskian from $j_0'(x), y_0'(x)$ and compare $\lvert b_0(\pi)\rvert$ for open vs. rigid spheres.

(3) Use $5$-point Gauss–Legendre quadrature to verify orthogonality of $P_0$–$P_3$ on $[-1, 1]$ and odd parity $P_3(-0.6) + P_3(0.6) = 0$. Finally, verify the addition theorem Eq. (18-21) for orders $0$–$3$ at $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ and $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-16">
<summary>Hint and Full Solution (Vol. 3 · E00-16)</summary>

- **Starting hint**: Apply recurrence and orthogonality identities to simplify the integrals, then check angular dependence via the spherical-harmonic addition theorem.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-16](../solutions_en/exercises/ch00.md#e00-16)
</details>

---

> 📄 Page Info: 4 figures (Figs. 84, 129, 131, 133) | [Back to Overview](00_overview.md) | [Next: Chapter 1 Problem Definition](01_problem-definition.md) | [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01)
