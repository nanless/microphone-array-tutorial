🌐 [简体中文](../chapters/00_math-foundations.md) ｜ **English**

> Chapter 0 · Previous: [15-Minute Two-Mic Boot Camp](00a_quickstart.md) | Next: [Chapter 1: Problem Definition](01_problem-definition.md) | [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) | [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## 0. On-Demand Math Warm-Up & Book-Wide Tool Index

This chapter is a practical, **on-demand mathematical warm-up workbench for multichannel arrays**. Spend 20 minutes walking through its four core blocks and tiny hand-calculable examples before [Chapter 1](01_problem-definition.md), or consult individual sections whenever an unfamiliar equation appears in later chapters. Every derivation and all 16 foundation exercises here are completely self-contained with zero forward dependencies; long-form proofs remain available in the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) (`M-01`–`M-18`).

Multichannel array math centers on **four core warm-up blocks**:

| Core Warm-Up Block | Location & Figure | Core Array Question Answered | Full Proof |
|---|---|---|---|
| **Block 1: Complex Phasors & Euler's Formula** | [§0.1](#sec-0-1) (Fig. 129), [§0.2.1](#sec-0-2-1), [§0.2.2](#sec-0-2-2) | Bearing convention, decibel scales, $\lambda/16$ far-field limit & negative delay phase | [Chapters 1–2](01_problem-definition.md) |
| **Block 2: Inner Products, Projections & Hermitian Covariance** | [§0.2.5](#sec-0-2-5), [§0.3.1](#sec-0-3-1), [§0.3.2](#sec-0-3-2) (Fig. 131) | Conjugate inner product $\vec w^H\vec a$, orthogonal residual projection & symmetric pre-whitening | [M-01](../deep-dives_en/math-toolbox.md#card-m01) · [M-02](../deep-dives_en/math-toolbox.md#card-m02) |
| **Block 3: Eigendecomposition, SVD & Generalized Rayleigh Quotient** | [§0.3.3](#sec-0-3-3), [§0.3.4](#sec-0-3-4), [§0.3.6](#sec-0-3-6) | Diagonal loading for ill-conditioned inverses, rank-one Woodbury updates & max-SINR GEV | [M-03](../deep-dives_en/math-toolbox.md#card-m03) · [M-06](../deep-dives_en/math-toolbox.md#card-m06) |
| **Block 4: DFT, STFT & Convolution Theorem** | [§0.2.3](#sec-0-2-3), [§0.2.4](#sec-0-2-4) (Fig. 84), [§0.3.5](#sec-0-3-5) | Parseval conservation, zero-padded linear convolution, COLA windows & circulant diagonalization | [M-05](../deep-dives_en/math-toolbox.md#card-m05) · [M-14](../deep-dives_en/math-toolbox.md#card-m14) |

The unified symbol charter `N1–N10` and bilingual glossary live in [Appendix A](16_appendix-symbols-math.md#sec-16-1).

---

<a name="sec-0-1"></a>

### 0.1 Warm-Up Block 1 (Part 1): 3D Bearings, Decibels, and Multi-Mic Noise Averaging (Pairs with Chapter 1)

<a name="sec-0-1-1"></a>

#### 0.1.1 3D Cartesian Frame and Default Bearing Angles

Chapters 2–13 share one right-handed Cartesian frame $(x, y, z)$. A linear array lies along the $x$-axis (mic 1 at origin $x=0$, mic 2 on $+x$), $+y$ points straight ahead (broadside $0^\circ$), and $+z$ points upward. Horizontal azimuth $\theta_{\mathrm{book}}$ increases **clockwise** from $+y$ toward $+x$, while elevation $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ tilts upward from the horizontal plane. The source-pointing unit vector and four-quadrant angle recovery are:

$$
\vec u = \begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\ \cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\ \sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\theta_{\mathrm{book}} = \operatorname{atan2}(x, y),\qquad
\phi_{\mathrm{el}} = \arcsin\!\left(\frac{z}{r}\right). \tag{0-1}
$$

**Tiny hand check & physical intuition**: For a horizontal source ($\phi_{\mathrm{el}}=0^\circ$) to the right at $(x, y) = (1, 0)$, we get $\theta_{\mathrm{book}} = \operatorname{atan2}(1, 0) = +90^\circ$ and $\vec u = [1, 0, 0]^\top$, so sound reaches mic 2 on $+x$ first. At broadside $(0, 1)$, $\theta_{\mathrm{book}} = 0^\circ$ and both mics receive the wave simultaneously. Always pass `atan2(x, y)` in code with `x` first.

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

**Tiny hand check & mental benchmarks**: Doubling power adds `+3.01 dB` and doubling amplitude adds `+6.02 dB`; a $10\times$ power jump adds `+10 dB` and a $10\times$ amplitude jump adds `+20 dB`. Plugging in $M = 4$ mics gives $4^2 = 16\times$ coherent target power (`+12.04 dB`) over $4\times$ uncorrelated noise power (`+6.02 dB`), leaving `+6.02 dB` net SNR gain. Every doubling of mic count adds `+3.01 dB` (`+9.03 dB` for 8 mics, `+12.04 dB` for 16). Figure 129 displays both scales and this SNR gap ([full size](../figures_en/fig129_db_scale_noise_averaging.png)):

![Figure 129: Decibel power/amplitude dual scales and coherent multi-mic summation gain](../figures_en/fig129_db_scale_noise_averaging.png)

Panel `(a)` highlights the $2\times$ slope difference between amplitude and power at `2×` and `10×`. Panel `(b)` shows the vertical gap between coherent target gain $20\log_{10}M$ (blue) and uncorrelated noise $10\log_{10}M$ (dashed red)—that gap is the net SNR gain.

---

<a name="sec-0-2"></a>

### 0.2 Warm-Up Blocks 1 (Part 2), 4 & 2 (Part 1): Phasors, DFT/STFT, and Conjugate Inner Products

<a name="sec-0-2-1"></a>

#### 0.2.1 Fraunhofer Far-Field Boundary (Strict $\lambda/16$ Phase Limit)

For a source at range $r$ from a centered aperture of size $D$, a second-order Taylor expansion shows the center-to-edge spherical wavefront path error is $\Delta r = \sqrt{r^2 + (D/2)^2} - r \approx \frac{(D/2)^2}{2r} = \frac{D^2}{8r}$. Requiring $\Delta r \le \lambda/16$ (phase error $\Delta\phi = \frac{2\pi}{\lambda}\Delta r \le \frac{\pi}{8} = 22.5^\circ$) makes the plane-wave model safe and defines the **Fraunhofer far-field distance**:

$$
r_{\mathrm{F}} = \frac{2D^2}{\lambda} = \frac{2D^2 f}{c}. \tag{0-4}
$$

**Tiny hand check & physical intuition**: For a $D = 0.10\ \mathrm{m}$ desktop speaker at $f = 3430\ \mathrm{Hz}$ ($\lambda = 0.10\ \mathrm{m}$), $r_{\mathrm{F}} = 2 \times 0.01 / 0.10 = 0.20\ \mathrm{m}$, so a talker at $1\ \mathrm{m}$ is well inside the far field. For a $D = 1.0\ \mathrm{m}$ acoustic camera at the same frequency, $r_{\mathrm{F}} = 20\ \mathrm{m}$, so indoor tests require a near-field spherical model. The Fresnel expansion follows in [Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2).

<a name="sec-0-2-2"></a>

#### 0.2.2 Block 1 Core: Complex Phasors, Euler's Formula, and Negative Delay Phase

Viewing a cosine as the real-axis shadow of an arrow spinning counterclockwise on the unit circle turns time delays into complex multiplication ($\omega = 2\pi f$):

$$
e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi,\qquad
\cos\bigl(\omega(t - \tau)\bigr) = \operatorname{Re}\!\left\{e^{-\mathrm{j}\omega\tau}\,e^{\mathrm{j}\omega t}\right\}. \tag{0-5}
$$

Using the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ fixes one physical sign rule: **a positive arrival lag $\tau > 0$ rotates less far, multiplying the spectrum by negative phase $e^{-\mathrm{j}\omega\tau}$**. Consequently, for a source at $\theta > 0^\circ$ (closer to mic 2), $\tau_{21} = -d\sin\theta/c < 0$ and the far-field steering vector carries a positive exponent $a_m(f,\theta) = e^{-\mathrm{j}2\pi f\tau_{m1}} = e^{+\mathrm{j}2\pi f d(m-1)\sin\theta/c}$.

**Tiny hand check & physical intuition**: Take a $1000\ \mathrm{Hz}$ tone (period $1000\ \mu\mathrm{s}$) with unit direct phasor $1$. A $250\ \mu\mathrm{s}$ lag (quarter cycle) multiplies by $e^{-\mathrm{j}\pi/2} = -\mathrm{j}$, giving sum magnitude $|1 - \mathrm{j}| = \sqrt{2}$ (`+3.01 dB`). A $500\ \mu\mathrm{s}$ lag (half cycle) multiplies by $e^{-\mathrm{j}\pi} = -1$, giving $1 + (-1) = 0$—a comb-filter null.

<a name="sec-0-2-3"></a>

#### 0.2.3 Block 4 (Part 1): DFT Parseval Conservation and the Convolution Theorem

The discrete Fourier transform (DFT) obeys **Parseval's energy conservation law**—total time-domain energy equals frequency-domain energy divided by $N$:

$$
\sum_{n=0}^{N-1} |x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1} |X[k]|^2. \tag{0-6}
$$

By the **convolution theorem**, bin-wise multiplication $Y[k] = H[k]X[k]$ computes length-$N$ **circular convolution**, wrapping the tail back onto the front. To match acoustic **linear convolution** exactly, zero-pad both sequences to $N_{\mathrm{pad}} \ge L_x + L_h - 1$ before taking the FFT.

**Tiny hand check & physical intuition**: First, for $x = [1, 0, -1, 0]^\top$, its 4-point DFT is $X = [0, 2, 0, 2]^\top$; time energy $1^2 + (-1)^2 = 2$ matches frequency energy $\frac{1}{4}(2^2 + 2^2) = 2$. Second, linear convolution of $x = [1, 1]$ and $h = [1, 1]$ equals $[1, 2, 1]$, whereas unpadded 2-point FFT multiplication wraps the trailing `1` into $n=0$ to yield $[2, 2]$. Zero-padding to $N_{\mathrm{pad}} = 4$ recovers $[1, 2, 1, 0]$ exactly—explaining why Chapter 6 PBFDAF discards the aliased first half-block.

<a name="sec-0-2-4"></a>

#### 0.2.4 Block 4 (Part 2): STFT Framing and Lossless COLA Reconstruction

Slicing non-stationary speech into windowed frames of length $N$ and hop $H$ produces the multichannel STFT $X_m[k, \ell]$ (bin $k$ first, frame $\ell$ second). For inverse STFT overlap-add to reconstruct speech without amplitude ripple, analysis window $w_a$ and synthesis window $w_s$ must satisfy the **COLA condition**:

$$
g[n] = \sum_{\ell} w_s[n - \ell H]\,w_a[n - \ell H] = C > 0. \tag{0-7}
$$

**Tiny hand check & physical intuition**: For the $N = 8$ periodic Hann window $w[r]$ ($r = 0, \dots, 7$) with values $[0,\, 0.1464,\, 0.5,\, 0.8536,\, 1,\, 0.8536,\, 0.5,\, 0.1464]$ at $50\%$ overlap ($H = 4$), every sample sums two entries four taps apart: $0+1=1$, $0.1464+0.8536=1$, and $0.5+0.5=1$, staying flat at `1.000`. Thus $50\%$-overlap Hann OLA and symmetric sqrt-Hann WOLA both achieve perfect reconstruction, whereas double full Hann ripples at $50\%$ overlap and flattens to `1.5` at $75\%$ overlap. Figure 84 shows all three effects ([full size](../figures_en/fig84_complex_phasor_fourier.png)):

![Figure 84: Linear delay phase slope, zero-padded linear convolution, and COLA overlap-add reconstruction](../figures_en/fig84_complex_phasor_fourier.png)

- **`(a)` Linear delay phase slope**: At $f_s = 16\ \mathrm{kHz}$, delays of $1$, $2$, and $4$ samples trace straight unwrapped lines $\phi(f) = -2\pi f\tau_0$; longer delays tilt steeper.
- **`(b)` Circular vs. zero-padded convolution**: Unpadded $N = 4$ FFT convolution (red triangles) wraps `y[4] = 0.5` into $n = 0$, whereas zero-padding to $N_{\mathrm{pad}} = 8$ (green squares) matches exact 6-sample linear convolution (blue circles).
- **`(c)` STFT window sum ($N = 32$)**: Both $50\%$ Hann OLA and sqrt-Hann WOLA stay flat at `1.0`. Unnormalized $50\%$ squared Hann oscillates between `0.50` and `1.00`, while $75\%$ overlap flattens to `1.5`.

<a name="sec-0-2-5"></a>

#### 0.2.5 Block 2 (Part 1): Conjugate Inner Product $\vec w^H\vec a$ and Hermitian Eigendecomposition

Stacking $M$ microphone phasors into a column vector anchors array filtering on the **conjugate inner product** and **Hermitian eigendecomposition** ($\mathbf R^H = \mathbf R$):

$$
\vec w^H \vec a = \sum_{m=1}^{M} w_m^*\, a_m,\qquad
\mathbf R = \mathbf U \boldsymbol\Lambda \mathbf U^H = \sum_{m=1}^{M} \lambda_m \vec u_m \vec u_m^H. \tag{0-8}
$$

**Tiny hand check & physical intuition (why conjugation $^H$ is essential)**: Take two mics with steering vector $\vec a = [1, \mathrm{j}]^\top$ and matched weights $\vec w = \frac{1}{2}\vec a$:

- With conjugation, $\vec w^H\vec a = \frac{1}{2}\bigl(1\cdot 1 + (-\mathrm{j})\cdot\mathrm{j}\bigr) = \frac{1}{2}(1+1) = \mathbf{1}$ cancels inter-mic phase and passes target speech at $100\%$.
- Dropping conjugation gives $\vec w^\top\vec a = \frac{1}{2}(1 + \mathrm{j}^2) = \mathbf{0}$, doubling the phase offset and canceling speech to silence.

In NumPy, always write `A.conj().T` for Hermitian transpose (`.T` alone skips conjugation); see [Micro-Toy 02](../micro_toys/toy02_steering_conjugate.py) and [Card M-01](../deep-dives_en/math-toolbox.md#card-m01).

---

<a name="sec-0-3"></a>

### 0.3 Warm-Up Blocks 2 (Part 2), 3 & 4 (Part 3): Projections, Pre-Whitening, SVD & Rayleigh Quotients

<a name="sec-0-3-1"></a>

#### 0.3.1 Block 2 (Part 2): Least Squares and Orthogonal Projection

For a full-column-rank matrix $\mathbf A$ and observation $\vec b$, least squares $\hat{\vec s} = (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b$ projects $\vec b$ orthogonally onto the column space $\mathcal R(\mathbf A)$ via $\mathbf P_{\mathcal R(\mathbf A)} = \mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H$, which is idempotent ($\mathbf P^2 = \mathbf P$) and Hermitian ($\mathbf P^H = \mathbf P$).

**Tiny hand check & physical intuition**: For steering vector $\vec a = [1, 1]^\top$ and 2-mic observation $\vec b = [3, 1]^\top$, we get $\mathbf P = \frac{1}{2}\begin{bmatrix}1 & 1\\ 1 & 1\end{bmatrix}$, signal projection $\vec b_\parallel = \mathbf P\vec b = [2, 2]^\top$, and orthogonal residual $\vec b_\perp = [1, -1]^\top$. Check $\vec a^H\vec b_\perp = 0$ and $\|\vec b_\parallel\|_2^2 + \|\vec b_\perp\|_2^2 = 8 + 2 = 10 = \|\vec b\|_2^2$. In [Chapter 4](04_doa-estimation.md) MUSIC localization, true source angles are found where the noise-subspace projection $\|\mathbf P_\perp\vec a(\theta)\|_2^2$ vanishes; see [Card M-02](../deep-dives_en/math-toolbox.md#card-m02).

<a name="sec-0-3-2"></a>

#### 0.3.2 Block 2 (Part 3): Hermitian Covariance Geometry and Symmetric Pre-Whitening $\mathbf R^{-1/2}$ (Figure 131)

Correlated room noise forms a tilted ellipsoid in channel space. In $\mathbf R = \mathbf U\boldsymbol\Lambda\mathbf U^H$, eigenvectors $\vec u_m$ align with principal axes of semi-length $\sqrt{\lambda_m}$. Left-multiplying by the **symmetric pre-whitening matrix** reshapes that ellipsoid into an isotropic unit circle:

$$
\tilde{\vec x} = \mathbf R^{-1/2}\vec x = \boldsymbol\Lambda^{-1/2}\mathbf U^H \vec x,\qquad
\tilde{\mathbf R} = \mathbb{E}[\tilde{\vec x}\tilde{\vec x}^H] = \mathbf I. \tag{0-9}
$$

**Tiny hand check & physical intuition**: For 2-mic colored noise $\mathbf R = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$, eigenvalues are $\lambda_1 = 3$ along the in-phase axis $\vec u_1 = \frac{1}{\sqrt{2}}[1,1]^\top$ and $\lambda_2 = 1$ along the anti-phase axis $\vec u_2 = \frac{1}{\sqrt{2}}[1,-1]^\top$. Pre-whitening $\mathbf R^{-1/2}$ shrinks the noisy in-phase axis by $1/\sqrt{3} \approx 0.577$ while leaving the quiet axis at $1$, yielding white noise $\tilde{\mathbf R} = \mathbf I_2$.

![Figure 131: Hermitian covariance ellipsoid and three-step symmetric pre-whitening geometry](../figures_en/fig131_hermitian_whitening_geometry.png)

Figure 131 breaks spectral pre-whitening into two moves: $\mathbf U^H$ rotates the tilted cloud onto coordinate axes, and $\boldsymbol\Lambda^{-1/2}$ rescales it into a unit circle while mapping the target vector to $\mathbf R^{-1/2}\vec a$. Cholesky factorization $\mathbf R = \mathbf L\mathbf L^H$ offers triangular whitening $\mathbf L^{-1}\vec x$ up to a unitary rotation; see [Card M-02](../deep-dives_en/math-toolbox.md#card-m02).

<a name="sec-0-3-3"></a>

#### 0.3.3 Block 3 (Part 1): Singular Value Decomposition (SVD), Condition Number, and Diagonal Loading

For any matrix $\mathbf G = \mathbf U\boldsymbol\Sigma\mathbf V^H$, the $\ell_2$ condition number $\kappa_2(\mathbf G) = \sigma_{\max}/\sigma_{\min}$ measures worst-case noise amplification under inversion. Compact arrays produce ill-conditioned low-frequency covariances, stabilized by absolute loading $\mathbf R + \varepsilon_{\mathrm{dl}}\mathbf I$ or relative loading $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$.

**Tiny hand check & physical intuition**: For $\mathbf G = \operatorname{diag}(10, 0.01)$, $\kappa_2 = 1000$, so a $0.01$ sensor perturbation along the weak singular direction is amplified $100\times$ by unregularized inversion. Adding Tikhonov loading $\varepsilon_{\mathrm{dl}} = 0.10$ in $(\mathbf G^H\mathbf G + \varepsilon_{\mathrm{dl}}\mathbf I)^{-1}\mathbf G^H$ cuts the weak-direction gain to $0.01 / (0.01^2 + 0.10) \approx 0.10$, preventing white-noise blow-up in [Chapter 5](05_beamforming.md); see [Card M-03](../deep-dives_en/math-toolbox.md#card-m03).

<a name="sec-0-3-4"></a>

#### 0.3.4 Block 3 (Part 2): Woodbury / Sherman–Morrison Rank-One Inversion

During recursive rank-one updates $\mathbf R_{\mathrm{new}} = \mathbf R + \beta\vec u\vec u^H$, the Sherman–Morrison identity cuts per-frame inversion cost from $O(M^3)$ to $O(M^2)$:

$$
(\mathbf R + \beta\vec u\vec u^H)^{-1} = \mathbf R^{-1} - \frac{\beta\,\mathbf R^{-1}\vec u\vec u^H\mathbf R^{-1}}{1 + \beta\,\vec u^H\mathbf R^{-1}\vec u}.
$$

**Tiny hand check & physical intuition**: Add an interferer of power $2$ along $\vec u = [1, 1]^\top$ ($\|\vec u\|_2^2 = 2$) onto white noise $\mathbf I_2$, so $\mathbf R = \mathbf I_2 + 2\vec u\vec u^H$. The identity gives $\mathbf R^{-1} = \mathbf I_2 - \frac{2}{5}\vec u\vec u^H$, and checking the interferer gives $\mathbf R^{-1}\vec u = \frac{1}{5}\vec u$—multiplying by $\mathbf R^{-1}$ automatically attenuates the interferer by $5\times$. This drives MVDR nulling in Chapter 5 and online RLS/WPE updates in Chapters 6–7; see [Card M-04](../deep-dives_en/math-toolbox.md#card-m04).

<a name="sec-0-3-5"></a>

#### 0.3.5 Block 4 (Part 3): Toeplitz, Circulant Matrices, and DFT Diagonalization

A linear time-invariant filter forms a Toeplitz matrix; completing periodic shifts produces a **circulant matrix** $\mathbf C$, which the DFT matrix diagonalizes in one shot—its eigenvalues equal the DFT of its first column.

**Tiny hand check & physical intuition**: The $2\times 2$ circulant matrix $\mathbf C = \begin{bmatrix}3 & 1\\ 1 & 3\end{bmatrix}$ has first column $[3, 1]^\top$, whose 2-point DFT is $[3+1, 3-1] = [4, 2]$—exactly the eigenvalues of $\mathbf C$. That is why [Chapter 6](06_aec.md) PBFDAF turns long time-domain echo convolution into independent bin-wise multiplications; see [Card M-05](../deep-dives_en/math-toolbox.md#card-m05).

<a name="sec-0-3-6"></a>

#### 0.3.6 Block 3 (Part 3): Generalized Rayleigh Quotient and GEV Beamforming

Maximizing output SINR maximizes the **generalized Rayleigh quotient** $\operatorname{SINR}(\vec w) = \frac{\vec w^H\mathbf R_{ss}\vec w}{\vec w^H\mathbf R_{nn}\vec w}$, solved by the generalized eigenvalue problem $\mathbf R_{ss}\vec w = \lambda\mathbf R_{nn}\vec w$. Geometrically, pre-whiten noise with $\mathbf R_{nn}^{-1/2}$ first, then point toward the strongest whitened target direction.

**Tiny hand check & physical intuition**: Take target $\vec a = [1, \mathrm{j}]^\top$ ($\mathbf R_{ss} = \vec a\vec a^H$) and colored noise $\mathbf R_{nn} = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$ ($\mathbf R_{nn}^{-1} = \frac{1}{3}\begin{bmatrix}2 & -1\\ -1 & 2\end{bmatrix}$):

- Unwhitened matched filtering $\vec w = \vec a$ yields target power $|\vec a^H\vec a|^2 = 4$ over noise power $\vec a^H\mathbf R_{nn}\vec a = 4$, giving $\mathrm{SINR} = 1.00$ (`0.00 dB`).
- The GEV weight $\vec w_{\mathrm{opt}} \propto \mathbf R_{nn}^{-1}\vec a = \frac{1}{3}[2-\mathrm{j},\, -1+2\mathrm{j}]^\top$ attains $\lambda_{\max} = \vec a^H\mathbf R_{nn}^{-1}\vec a = \frac{4}{3} \approx 1.333$ (`+1.25 dB`), harvesting `+1.25 dB` extra SINR by exploiting noise correlation.

This example underpins GEV beamforming in [Chapter 5](05_beamforming.md) and distributed compression in [Chapter 13](13_distributed-enhancement.md); see [Card M-06](../deep-dives_en/math-toolbox.md#card-m06).

---

<a name="sec-0-4"></a>

### 0.4 Complex Calculus & Constrained Optimization Warm-Up (Pairs with Chapters 4–6)

<a name="sec-0-4-1"></a>

#### 0.4.1 Wirtinger Complex Calculus and Steepest Descent

Real-valued costs such as $J(\vec w) = \vec w^H\mathbf R\vec w$ are not complex-analytic, yet treating $\vec w$ and $\vec w^*$ as formally independent variables zeroes real and imaginary gradients together: solve $\nabla_{\vec w^*} J = \vec 0$ for stationary points and step along $-\nabla_{\vec w^*} J$ for steepest descent.

**Tiny hand check & physical intuition**: For scalar cost $J(w) = |w - 1|^2 = (w-1)(w^*-1)$, holding $w$ fixed gives $\frac{\partial J}{\partial w^*} = w - 1 = 0$, yielding $w^\star = 1$. Likewise, $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$; see [Card M-08](../deep-dives_en/math-toolbox.md#card-m08) and [Chapters 5, 6, 8](05_beamforming.md).

<a name="sec-0-4-2"></a>

#### 0.4.2 Complex Lagrange Multipliers and Closed-Form MVDR/LCMV

Minimizing noise power $\vec w^H\mathbf R\vec w$ subject to distortionless response $\vec w^H\vec a = 1$ forms $\mathcal L = \vec w^H\mathbf R\vec w - \lambda(\vec w^H\vec a - 1)$. Setting $\nabla_{\vec w^*}\mathcal L = \mathbf R\vec w - \lambda\vec a = \vec 0$ gives $\vec w = \lambda\mathbf R^{-1}\vec a$, and enforcing $\vec w^H\vec a = 1$ yields $\lambda = (\vec a^H\mathbf R^{-1}\vec a)^{-1}$ and closed-form MVDR weights $\vec w_{\mathrm{MVDR}} = \frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a}$. Multi-constraint LCMV and online Frost projection live in [Chapter 5 §5.3, §5.5–§5.6](05_beamforming.md#sec-5-3) and [Card M-08](../deep-dives_en/math-toolbox.md#card-m08).

<a name="sec-0-4-3"></a>

#### 0.4.3 Gauss–Newton and Levenberg–Marquardt (LM) Iteration

Nonlinear least-squares problems such as near-field hyperbolic localization linearize the residual $\vec r(\vec p + \Delta\vec p) \approx \vec r + \mathbf J\Delta\vec p$ and solve $(\mathbf J^\top\mathbf J + \mu\mathbf I)\Delta\vec p = -\mathbf J^\top\vec r$. Small $\mu$ yields fast Gauss–Newton steps, while larger $\mu$ smoothly blends into robust gradient descent when $\mathbf J$ becomes ill-conditioned; see [Card M-09](../deep-dives_en/math-toolbox.md#card-m09) and [Chapter 4](04_doa-estimation.md).

---

<a name="sec-0-5"></a>

### 0.5 Complex Statistics, Filtering & Diffuse-Field Spatial Coherence (Pairs with Chapters 7–11)

<a name="sec-0-5-1"></a>

#### 0.5.1 Bayesian Inference, Proper Complex Gaussians, and Real-Bin Exceptions

Interior STFT bins behave as **proper (circularly symmetric) complex Gaussians** with zero pseudo-covariance $C_{zz} = \mathbb{E}[zz] = 0$, fully described by variance $R_{zz} = \mathbb{E}[|z|^2]$. Only the real-valued DC ($k=0$) and Nyquist ($k=N/2$) bins break circularity with $C_{zz} = R_{zz} \ne 0$; see [Card M-10](../deep-dives_en/math-toolbox.md#card-m10) and [Chapters 7 & 15](07_wpe-dereverberation.md).

<a name="sec-0-5-2"></a>

#### 0.5.2 Fisher Information and the Cramér–Rao Lower Bound (CRLB)

No unbiased estimator can achieve variance below the inverse Fisher information matrix (CRLB). In two-mic narrowband delay estimation, higher frequency $f$, higher SNR, or more snapshots $L$ tighten the delay standard-deviation floor as an inverse square root, benchmarking DOA estimators in [Chapter 4](04_doa-estimation.md); see [Card M-10](../deep-dives_en/math-toolbox.md#card-m10).

<a name="sec-0-5-3"></a>

#### 0.5.3 Wiener Filtering (Wiener–Hopf) and Joseph Kalman Covariance

Under $\vec x = \vec a s + \vec n$, applying Woodbury factors the multichannel Wiener filter $\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}\vec a\phi_s$ into a distortionless MVDR beamformer cascaded with a scalar Wiener post-filter. In [Chapter 9](09_source-tracking.md) dynamic tracking, updating posterior covariance via the symmetric Joseph form $\mathbf P = (\mathbf I - \mathbf K\mathbf H)\mathbf P^-(\mathbf I - \mathbf K\mathbf H)^\top + \mathbf K\mathbf R\mathbf K^\top$ preserves positive semidefiniteness even under perturbed gains $\mathbf K$; see [Card M-11](../deep-dives_en/math-toolbox.md#card-m11).

<a name="sec-0-5-4"></a>

#### 0.5.4 3D Diffuse-Field Spatial Coherence Intuition (Figure 133)

Room reverberation and ambient noise often arrive uniformly from all directions (an isotropic diffuse field). When mic spacing satisfies $d \ll \lambda$, low-frequency noise hits both sensors nearly in phase. Under a 3D spherical diffuse field, spatial coherence across spacing $d$ is:

$$
\Gamma_{\mathrm{3D}}(f) = \frac{\sin(2\pi f d / c)}{2\pi f d / c} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right). \tag{0-10}
$$

**Tiny hand check & NumPy note**: At $d = 4\ \mathrm{cm}$ and $c = 343\ \mathrm{m/s}$, $f = 500\ \mathrm{Hz}$ gives $2fd/c \approx 0.117$ and $\Gamma_{\mathrm{3D}} \approx 0.978$ (nearly in-phase noise that DSB barely reduces), hitting its first zero at $f = c/(2d) \approx 4288\ \mathrm{Hz}$. Because `np.sinc(u)` already includes $\pi$, call `np.sinc(2 * f * d / c)` without multiplying by `np.pi`. Inspect Figure 133 ([full size](../figures_en/fig133_diffuse_coherence_sinc_j0.png)):

![Figure 133: Spatial coherence of 3D spherical sinc vs. 2D cylindrical J0 diffuse fields](../figures_en/fig133_diffuse_coherence_sinc_j0.png)

- **`(a)` Spatial coherence ($d = 4\ \mathrm{cm}$)**: Coherence approaches `1.0` at low frequencies (limiting DSB). The 3D $\operatorname{sinc}$ curve hits its first zero at $2d/\lambda = 1$ ($4.29\ \mathrm{kHz}$), while the 2D cylindrical $J_0$ curve crosses zero earlier at $3.28\ \mathrm{kHz}$.
- **`(b)` Delay density**: Spatial coherence is the Fourier transform of the arrival-delay distribution $p(\tau)$—a flat 3D box maps to $\operatorname{sinc}$, whereas a U-shaped 2D endfire-weighted density maps to $J_0$. Full proofs live in [Card M-12](../deep-dives_en/math-toolbox.md#card-m12).

---

<a name="sec-0-6"></a>

### 0.6 Book-Wide Math Lookup Table & Sixteen Foundation Exercises

<a name="sec-0-6-1"></a>

#### 0.6.1 Mathematical Dependency Map for Chapters 1–15 and Appendices A–B

Whenever a derivation appears in later chapters, jump straight to its warm-up block here, its proof card (`M-01`–`M-18`) in the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01), or optional specialized tools in [Appendix C](18_appendix-advanced-math.md):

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

The warm-up blocks here and the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) draw on these foundational references:

- **Matrix Analysis & Numerical Linear Algebra**: Horn & Johnson, *Matrix Analysis* (2nd ed., Cambridge, 2012); Golub & Van Loan, *Matrix Computations* (4th ed., Johns Hopkins, 2013).
- **Time–Frequency DSP & Complex Calculus**: Oppenheim & Schafer, *Discrete-Time Signal Processing* (3rd ed., Pearson, 2009); Griffin & Lim, *IEEE TASSP* 32(2), 1984; Brandwood, *IEE Proc. F* 130(1), 1983 (Wirtinger gradients for adaptive arrays).
- **Complex Statistics, Estimation & Tracking**: Schreier & Scharf, *Statistical Signal Processing of Complex-Valued Data* (Cambridge, 2010); Kay, *Fundamentals of Statistical Signal Processing: Estimation Theory* (Prentice Hall, 1993); Bucy & Joseph, *Filtering for Stochastic Processes* (1968).
- **Spatial Acoustics & Optimization**: Williams, *Fourier Acoustics* (Academic Press, 1999); Rafaely, *Fundamentals of Spherical Array Processing* (Springer, 2015); Hunter & Lange, *A Tutorial on MM Algorithms* (2004).

<a name="sec-0-6-3"></a>

#### 0.6.3 Sixteen Runnable Mathematical Foundation Exercises

All sixteen exercises (`E00-01`–`E00-16`) below include every required formula inline so you can solve them directly without forward lookups. Verify your calculations via the pure-NumPy CLI and check standalone solutions in Vol. 3 ([`solutions_en/exercises/ch00.md`](../solutions_en/exercises/ch00.md#e00-01)):

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list --en
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --exercise E00-11 --en --json
```

Quick selection by chapter: pair [E00-01](#e00-01) and [E00-03](#e00-03)–[E00-05](#e00-05) with Chapters 1–2; pair [E00-06](#e00-06)–[E00-09](#e00-09), [E00-11](#e00-11), and [E00-13](#e00-13)–[E00-14](#e00-14) with Chapters 3–7. The five problems tagged `[★★★ Specialized]` ([E00-02](#e00-02), [E00-10](#e00-10), [E00-12](#e00-12), [E00-15](#e00-15), [E00-16](#e00-16)) pair nicely with Chapters 8–14 on demand.

<a id="e00-01"></a>

#### E00-01: Spherical/AES69 Coordinate Transforms, Direction Cosines, and Second-Order Fresnel Path-Difference Approximation

**Problem.** Spherical-harmonic and AES69/SOFA conventions map from book angles $(\theta_{\mathrm{book}}, \phi_{\mathrm{el}})$ via counterclockwise azimuth $\alpha = 90^\circ - \theta_{\mathrm{book}}$, colatitude $\vartheta = 90^\circ - \phi_{\mathrm{el}}$, SOFA angles $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}}$ and $\delta_{\mathrm{SOFA}} = \phi_{\mathrm{el}}$, and AmbiX/SOFA local Cartesian coordinates $\vec p_{\mathrm{AmbiX}} = [y, -x, z]^\top$.

(1) Given book planar-array coordinates $\theta_{\mathrm{book}} = 30^\circ$, elevation $\phi_{\mathrm{el}} = 45^\circ$, and range $r = 1.5\ \mathrm{m}$, find $(\alpha, \vartheta)$, $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$, book Cartesian position $\vec p$, and $\vec p_{\mathrm{AmbiX}}$. Use the spherical law of cosines to find the angle $\gamma$ to a second direction $(\theta_2, \phi_{\mathrm{el},2}) = (-60^\circ, 0^\circ)$.

(2) At $c = 343\ \mathrm{m/s}$, $f = 3430\ \mathrm{Hz}$, and linear aperture $D = 0.20\ \mathrm{m}$, compute the Fraunhofer boundary $r_{\mathrm{F}}$ via Eq. (0-4). For a near-field source at $r = 0.50\ \mathrm{m}$, $\theta = 30^\circ$ hitting sensor $x_m = +0.10\ \mathrm{m}$, compare the exact path difference, first-order plane-wave error, and second-order Fresnel phase error.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-01">
<summary>Hint and Full Solution (Vol. 3 · E00-01)</summary>

- **Starting hint**: Apply the inline coordinate mappings to obtain Cartesian direction cosines first, then use a second-order Taylor expansion for the spherical path difference.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-01](../solutions_en/exercises/ch00.md#e00-01)
</details>

<a id="e00-02"></a>

#### E00-02: 3D Orthogonal Rotation Group $\mathrm{SO}(3)$ Composition, Norm-Preserving Inverse, and Rigid-Body Mapping [★★★ Specialized]

**Problem.** Define the right-handed elementary rotation matrices:

$$\mathbf R_z(\gamma) = \begin{bmatrix}\cos\gamma & -\sin\gamma & 0\\ \sin\gamma & \cos\gamma & 0\\ 0 & 0 & 1\end{bmatrix},\qquad
\mathbf R_y(\beta) = \begin{bmatrix}\cos\beta & 0 & \sin\beta\\ 0 & 1 & 0\\ -\sin\beta & 0 & \cos\beta\end{bmatrix}.$$

Using $\mathbf R_z(90^\circ)$ and $\mathbf R_y(90^\circ)$: (1) compute $\mathbf R_{zy} = \mathbf R_z(90^\circ)\mathbf R_y(90^\circ)$ and $\mathbf R_{yz} = \mathbf R_y(90^\circ)\mathbf R_z(90^\circ)$. Compare their actions on $\vec e_x = [1, 0, 0]^\top$ and compute the commutator Frobenius norm $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F$.

(2) On $\vec v = [1, 2, 2]^\top$, verify norm preservation and transpose inverse recovery $\mathbf R_{zy}^\top(\mathbf R_{zy}\vec v) = \vec v$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-02">
<summary>Hint and Full Solution (Vol. 3 · E00-02)</summary>

- **Starting hint**: Verify orthogonality and determinant constraints of both rotation matrices first, then test whether changing multiplication order alters the action on $\vec e_x$.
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

**Problem.** Let $\mathbf R = \mathbf I_3 + 2\vec u\vec u^H$ with $\vec u = [1, \mathrm{j}, -1]^\top$. (1) Write $\mathbf R$ explicitly, compute $\mathbf R^{-1}$ using the rank-one Sherman–Morrison formula in [§0.3.4](#sec-0-3-4), and find the compression ratio $\|\mathbf R^{-1}\vec u\|_2 / \|\vec u\|_2$.

(2) Partition $\mathbf R$ into top-left $2\times 2$ block $\mathbf A_{11}$, upper-right vector $\vec a_{12}$, lower-left $\vec a_{21} = \vec a_{12}^H$, and scalar $a_{22}$. Compute the Schur complement $S = a_{22} - \vec a_{21}\mathbf A_{11}^{-1}\vec a_{12}$ and verify the determinant identity $\det\mathbf R = \det(\mathbf A_{11})\cdot S = 1 + 2\|\vec u\|_2^2$.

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

**Problem.** (1) For the complex $2\times 2$ matrices below, verify the column-major identity $\operatorname{vec}(\mathbf A\mathbf X\mathbf B) = (\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ and compute the $\ell_2$ error when substituting $\mathbf B^H$ by mistake:

$$\begin{aligned}
\mathbf A &= \begin{bmatrix}1 & \mathrm{j}2\\ -\mathrm{j} & 0.5\end{bmatrix},\qquad
\mathbf X = \begin{bmatrix}2 & -1+\mathrm{j}\\ \mathrm{j}0.5 & 3\end{bmatrix},\\
\mathbf B &= \begin{bmatrix}1+\mathrm{j} & -0.5\\ 2 & 1-\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

(2) Verify the Kronecker trace law $\operatorname{tr}(\mathbf P\otimes\mathbf Q)=\operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q)$ and eigenvalues for $\mathbf P = \operatorname{diag}(2, 5)$ and:

$$\mathbf Q = \begin{bmatrix}3 & 1\\ 1 & 3\end{bmatrix}.$$

(3) For sparse array $\{0, 1, 3\}d$ with $\psi_1 = 0.35\pi$, $\psi_2 = -0.55\pi$ ($A_{mk} = e^{+\mathrm{j}p_m\psi_k}$), $\vec p = [2, 1]^\top$, and $\sigma_v^2 = 0.25$, verify the column-wise Khatri–Rao coarray identity $\operatorname{vec}(\mathbf A\operatorname{diag}(\vec p)\mathbf A^H) = (\mathbf A^*\diamond\mathbf A)\vec p$ and Hadamard positive semidefiniteness.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-10">
<summary>Hint and Full Solution (Vol. 3 · E00-10)</summary>

- **Starting hint**: Expand $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ column by column to verify dimensions, then rewrite diagonal covariance terms via the Khatri–Rao product.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-10](../solutions_en/exercises/ch00.md#e00-10)
</details>

<a id="e00-11"></a>

#### E00-11: Wirtinger Conjugate Gradient Verification and Closed-Form MVDR/LCMV via Lagrange Multipliers

**Problem.** Consider a 3-mic covariance $\mathbf R = \mathbf I_3 + 2\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ with $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$ and $\vec a_{\mathrm{int}} = [1, \mathrm{j}, -1]^\top$.

(1) At $\vec w_0 = [0.4-\mathrm{j}0.2,\ -0.3+\mathrm{j}0.5,\ 0.2+\mathrm{j}0.1]^\top$ along $\delta\vec w = [0.3+\mathrm{j}0.4,\ -0.2+\mathrm{j}0.1,\ 0.5-\mathrm{j}0.3]^\top$, use central finite differences ($\varepsilon = 10^{-6}$) to verify the Wirtinger conjugate gradient $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$ and directional derivative from [§0.4.1](#sec-0-4-1).

(2) Derive closed-form MVDR weights and two-constraint hard-null LCMV weights ($\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$, $\vec f = [1, 0]^\top$), then compare their output powers.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-11">
<summary>Hint and Full Solution (Vol. 3 · E00-11)</summary>

- **Starting hint**: Perturb $\vec w_0$ along $\delta\vec w$ to check $2\operatorname{Re}\{\delta\vec w^H\nabla_{\vec w^*}J\}$, then set the constrained Lagrangian conjugate gradient to zero.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-11](../solutions_en/exercises/ch00.md#e00-11)
</details>

<a id="e00-12"></a>

#### E00-12: NNLS KKT Complementary Slackness Check and Monotonic Majorization–Minimization (MM) Descent [★★★ Specialized]

**Problem.** (1) Given $\mathbf P$ below and $\vec b = [1.0, -0.2]^\top$, compare unconstrained LS, clipped $\max(\vec q_{\mathrm{LS}}, \vec 0)$, and true NNLS against the NNLS KKT conditions: $q_i \ge 0$, gradient $g_i = [\mathbf P^\top(\mathbf P\vec q - \vec b)]_i \ge 0$, and complementary slackness $q_i g_i = 0$. (2) Given $\mathbf A$ below and noiseless observation $\vec y = \mathbf A[1.5, 0, -0.8]^\top = [1.74, -0.10]^\top$:

$$\begin{aligned}
\mathbf P &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\\
\mathbf A &= \begin{bmatrix}1.0 & 0.6 & -0.3\\ 0.2 & 1.0 & 0.5\end{bmatrix}.
\end{aligned}$$

In part (2), apply the concave tangent bound $\sqrt{u} \le \sqrt{u_0} + \frac{u - u_0}{2\sqrt{u_0}}$ to $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + 0.05\sum_{i=1}^3\sqrt{\lvert x_i\rvert^2 + 10^{-4}}$ ($\delta = 10^{-2}$), compute step 1 of IRLS from $\vec x^{(0)} = \vec 0$, and verify majorization and monotonic descent across $25$ MM iterations.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-12">
<summary>Hint and Full Solution (Vol. 3 · E00-12)</summary>

- **Starting hint**: Check gradient non-negativity and complementary slackness first, then form a quadratic majorizer using the square-root tangent bound.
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

**Problem.** (1) For $\vec x = \vec a s + \vec n$ with $\phi_s = 2.0$, $\vec a = [1, 1]^\top$, and $\mathbf R_{nn}$ below, compute $\vec w_{\mathrm{W}}$ and $\mathrm{MMSE}$. Verify residual orthogonality $\mathbb{E}[e\vec x^H] = \vec 0^\top$ and the MVDR + scalar Wiener factorization in [§0.5.3](#sec-0-5-3):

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

**Problem.** For the $3\times 3$ cost matrix $\mathbf C$ below (1-based indices $1, 2, 3$):

$$\mathbf C = \begin{bmatrix}1 & 2 & 9\\ 2 & 9 & 9\\ 9 & 3 & 4\end{bmatrix},$$

compare greedy local assignment against Hungarian global optimal assignment. Construct feasible dual potentials $(\vec u, \vec v)$ satisfying $u_i + v_j \le C_{ij}$ that certify zero duality gap $\sum_i u_i + \sum_j v_j = \sum_i C_{i,\pi(i)}$, and verify invariance under simultaneous row/column permutation $[3, 1, 2]$ (0-based `[2, 0, 1]`).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-15">
<summary>Hint and Full Solution (Vol. 3 · E00-15)</summary>

- **Starting hint**: Enumerate total costs across all valid permutations first, then contrast greedy local picks against globally optimal bipartite matching.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-15](../solutions_en/exercises/ch00.md#e00-15)
</details>

<a id="e00-16"></a>

#### E00-16: Cylindrical/Spherical Bessel Recurrence, Legendre Interval Orthogonality, and Spherical Harmonic Addition Theorem [★★★ Specialized]

**Problem.** Complete the three cylindrical/spherical-field numerical checks below:

1. Evaluate $J_0(2), J_1(2), J_2(2)$ to check the recurrence $J_{n+1}(x) = \frac{2n}{x}J_n(x) - J_{n-1}(x)$, and verify the truncated Jacobi–Anger expansion ($\lvert m\rvert \le 18$) $e^{\mathrm{j}\kappa r\cos(\alpha-\alpha_s)} = \sum_m \mathrm{j}^m J_m(\kappa r)e^{\mathrm{j}m(\alpha-\alpha_s)}$ at $\kappa r = 1.8$, $\alpha - \alpha_s = 0.65\ \mathrm{rad}$.
2. At the first open-sphere null $\kappa R = \pi$, check the Wronskian $j_0(x)y_0'(x) - j_0'(x)y_0(x) = 1/x^2$ from $j_0'(x), y_0'(x)$ and compare $\lvert b_0(\pi)\rvert$ for open vs. rigid spheres.
3. Use $5$-point Gauss–Legendre quadrature to verify orthogonality of $P_0$–$P_3$ on $[-1, 1]$ and odd parity $P_3(-0.6) + P_3(0.6) = 0$. Finally, verify the addition theorem $\sum_{m=-n}^{n}Y_n^m(\vartheta_1,\alpha_1)(Y_n^m(\vartheta_2,\alpha_2))^* = \frac{2n+1}{4\pi}P_n(\cos\gamma)$ for orders $0$–$3$ at $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ and $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch00.md#e00-16">
<summary>Hint and Full Solution (Vol. 3 · E00-16)</summary>

- **Starting hint**: Apply recurrence and orthogonality identities to simplify the integrals, then check angular dependence via the spherical-harmonic addition theorem.
- **Full derivation and check**: See [solutions_en/exercises/ch00.md#e00-16](../solutions_en/exercises/ch00.md#e00-16)
</details>

---

> 📄 Page Info: 4 figures (Figs. 84, 129, 131, 133) | [Back to Overview](00_overview.md) | [Next: Chapter 1 Problem Definition](01_problem-definition.md) | [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01)
