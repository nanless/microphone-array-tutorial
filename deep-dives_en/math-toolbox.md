🌐 [简体中文](../deep-dives/math-toolbox.md) ｜ **English**

> **Layer 2 Mathematical Quick-Reference** | [Deep-Dives Overview](README.md) | [Layer 4 Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md)

---

# Unified Mathematical Toolbox

This handbook unifies the advanced proofs and reference tools of *Microphone Array Signal Processing* into a single lookup manual. It covers complex linear algebra, matrix calculus, convex and majorization-minimization optimization, statistical inference, Kalman filtering, 3D rigid rotations, Z-domain multirate identities, and spherical harmonics. Readers encountering a dense derivation in Chapters 1 to 15 do not need to read this file sequentially. Use the chapter lookup index below to jump directly to the relevant card, following four stages: geometric intuition, canonical equations, a minimal hand calculation, and a collapsible complete proof.

> **Symbol Charter (`N1–N10`)**: Sensor indices are 1-based by default ($m=1,\dots,M$). Additive noise is $v_m[n]$, sensor noise covariance is $\mathbf R_{vv}$, and total interference-plus-noise covariance is $\mathbf R_{nn}$. Elementwise Hadamard product is $\odot$, column-wise Khatri–Rao product is $\diamond$, and Kronecker product is $\otimes$. STFT indices are written $[k,\ell]$. Absolute diagonal loading uses $\varepsilon$, and dimensionless relative loading uses $\alpha_{\mathrm{dl}}$. The imaginary unit is upright $\mathrm{j}$, real transpose is $^\top$, Hermitian transpose is $^H$, column vectors are $\vec a$, and matrices are $\mathbf R$.

---

## 1. Chapter Lookup Index (Ch.01–Ch.15)

| Chapter | Core Algorithms and Acoustic Tasks | Required Math Cards | Common Traps and Failure Boundaries |
|---|---|---|---|
| **Ch.01** Problem Definition | Coherent multi-mic gain, binaural cues, uncorrelated noise power | [M-01](#card-m01) Complex inner product & spectral theorem; [M-12](#card-m12) Diffuse coherence | Mixing $20\log_{10}$ amplitude and $10\log_{10}$ power; omitting DC removal before variance |
| **Ch.02** Signal Model | Near/far-field propagation, STFT, noise coloring, fractional delay | [M-01](#card-m01) Hermitian square-root coloring; [M-12](#card-m12) 3D $\operatorname{sinc}$; [M-14](#card-m14) Fractional delay | Flipping sign of delayed phase; multiplying $\pi$ twice inside NumPy `sinc` |
| **Ch.03** Array Geometry | Aperture resolution, spatial aliasing, nested/coprime coarrays | [M-03](#card-m03) SVD & conditioning; [M-05](#card-m05) Toeplitz/Vandermonde; [M-07](#card-m07) `vec`/Kronecker/Khatri–Rao | Writing $\mathbf B^H$ instead of $\mathbf B^\top$ in $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$; counting repeated lags as independent |
| **Ch.04** DOA Estimation | GCC/SRP, Chan/LM, MUSIC/ESPRIT, sparse recovery, CRLB | [M-02](#card-m02) Projection & Cholesky; [M-03](#card-m03) SVD/TLS/perturbation; [M-09](#card-m09) LM; [M-10](#card-m10) Complex Gaussian & CRLB; [M-16](#card-m16) $J_n$ | Coherent multipath rank loss; $L < M$ snapshot deficiency; large subspace rotation under narrow eigengap |
| **Ch.05** Beamforming | DSB, superdirective loading, MVDR/LCMV/Frost, MWF, SOCP, spherical BF | [M-01](#card-m01) Cauchy–Schwarz; [M-06](#card-m06) Rayleigh/GEV; [M-08](#card-m08) Wirtinger & LCMV/Frost; [M-11](#card-m11) Wiener–Hopf; [M-15](#card-m15) SOCP/SDP; [M-16](#card-m16) Rigid sphere | Missing conjugation on complex LCMV targets; inverting open-sphere nulls at $\kappa R = \pi$ |
| **Ch.06** Acoustic Echo Cancellation | NLMS, PBFDAF, subband AEC, APA, RLS, PBFDKF | [M-04](#card-m04) Woodbury & Schur; [M-05](#card-m05) Circulant DFT; [M-08](#card-m08) Wirtinger; [M-11](#card-m11) Kalman Joseph; [M-14](#card-m14) Polyphase & Noble | Omitting gradient constraint causing wrap-around aliasing; dropping Joseph form under fixed-point error |
| **Ch.07** Dereverberation (WPE) | Batch/online WPE, RLS-WPE, WPD, MINT exact inverse | [M-04](#card-m04) Woodbury; [M-10](#card-m10) Complex Gaussian NLL; [M-11](#card-m11) GLS; [M-14](#card-m14) Bézout inverse; [M-15](#card-m15) MM/IRLS | Unprotected zero variance during silence; common non-minimum-phase zeros blowing up MINT noise |
| **Ch.08** Speech Separation | AuxIVA, ILRMA, MNMF/FastMNMF, cACGMM/GSS, PIT | [M-02](#card-m02) Orthogonal projection & SI-SDR; [M-08](#card-m08) Matrix Wirtinger & log-det; [M-15](#card-m15) MM; [M-17](#card-m17) EM/IS-NMF & Hungarian | Missing conjugation in row updates; greedy assignment causing cross-block speaker swaps |
| **Ch.09** Source Tracking | Kalman, EKF/UKF/IMM, PF, GM-PHD, GNN, IMU fusion | [M-11](#card-m11) Kalman Joseph; [M-13](#card-m13) $\mathrm{SO}(3)$ & SLERP; [M-17](#card-m17) Markov/PF/PHD/Hungarian; [M-18](#card-m18) $\chi^2$ gating | Unwrapped azimuth jumps across $\pm 180^\circ$; non-symmetric covariance update losing PSD |
| **Ch.10** Engineering Practice | SRO resampling, fixed-point budget, decimation, RTF | [M-03](#card-m03) Conditioning; [M-14](#card-m14) Fractional delay roll-off & polyphase/Noble | Dividing RTF by window length instead of hop; linear interpolation losing $3\ \mathrm{dB}$ at $f_s/4$ |
| **Ch.11** Selection & Verification | Joint hardware/algorithm selection, Pareto, zero-failure bounds | [M-03](#card-m03) Loading tradeoff; [M-15](#card-m15) Convex hull & Pareto; [M-18](#card-m18) Binomial/Wilson/Bonferroni | Applying Wald intervals to zero failures; omitting family-wise error correction |
| **Ch.12** Acoustic Imaging | Dirty maps, PSF, DAMAS/NNLS, CSM fitting, gridless ANM | [M-07](#card-m07) Column-major `vec` & Khatri–Rao; [M-15](#card-m15) NNLS KKT, Gauss–Seidel, SDP Schur LMI | Clipping negative unconstrained least-squares entries instead of solving NNLS |
| **Ch.13** Distributed Arrays | Centralized/distributed MWF, DANSE, GEV compression | [M-02](#card-m02) Orthogonal projection; [M-06](#card-m06) GEV joint diagonalization; [M-11](#card-m11) Wiener–Hopf; [M-18](#card-m18) Spanning tree & spectral radius | Cycles in communication graphs causing positive feedback; undamped synchronous updates with $\rho \ge 1$ |
| **Ch.14** Spatial & Wearable Arrays | FOA/HOA, AmbiX/SOFA frames, head tracking, MagLS, air-bone fusion | [M-13](#card-m13) Four coordinate frames & SLERP; [M-15](#card-m15) MagLS; [M-16](#card-m16) Spherical harmonics & rigid sphere | Dropping transpose $\mathbf R^\top$ on passive head rotation; mixing Condon–Shortley sign into AmbiX |
| **Ch.15** Conditional TSE & Diarization | Cue modulation, distance bubble, TS-VAD log-odds fusion, DER matching | [M-10](#card-m10) Bayesian log-odds fusion; [M-17](#card-m17) EM & Hungarian permutation matching | Applying standard SI-SDR to target-silent segments ($0/0$ singularity); hard single-label clustering missing overlap |

---

## 2. Complex Linear Algebra and Matrix Factorization Cards

<a name="card-m01"></a>

### Card M-01: Complex Inner Product, Cauchy–Schwarz, and Hermitian Spectral Theorem

**1. Geometric Intuition**
Without conjugation, a non-zero complex vector such as $[1, \mathrm{j}]^\top$ produces zero squared length. The conjugate inner product $\vec u^H\vec v$ keeps every non-zero vector strictly positive in energy and ensures output power $\vec w^H\mathbf R\vec w$ is real. A Hermitian covariance matrix $\mathbf R = \mathbf R^H$ acts as pure real scaling along mutually orthogonal axes, so its square root $\mathbf R^{1/2}$ shapes white noise into any desired spatial correlation.

**2. Canonical Equations**

$$\begin{aligned}
\lvert\vec u^H \vec v\rvert^2 &\le (\vec u^H \vec u)(\vec v^H \vec v) = \|\vec u\|_2^2\,\|\vec v\|_2^2,\\
\operatorname{tr}(\mathbf A\mathbf B) &= \operatorname{tr}(\mathbf B\mathbf A),\qquad
\|\mathbf A\|_F = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)},\\
\mathbf R &= \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \sum_{m=1}^M \lambda_m\vec u_m\vec u_m^H,\qquad
\mathbf R^{\pm 1/2} = \mathbf U\boldsymbol{\Lambda}^{\pm 1/2}\mathbf U^H\quad(\mathbf R \succ \mathbf 0).
\end{aligned}\tag{M-1}$$

**3. Minimal $2\times 2$ Hand Calculation**
Take $\mathbf R = \begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix}$. Its characteristic equation $(2-\lambda)^2 - (\mathrm{j})(-\mathrm{j}) = (2-\lambda)^2 - 1 = 0$ yields real eigenvalues $\lambda_1 = 3$ and $\lambda_2 = 1$. The unit eigenvectors are $\vec u_1 = \frac{1}{\sqrt{2}}[1, -\mathrm{j}]^\top$ and $\vec u_2 = \frac{1}{\sqrt{2}}[1, +\mathrm{j}]^\top$. Checking orthogonality gives $\vec u_1^H\vec u_2 = \frac{1}{2}(1 + \mathrm{j}^2) = 0$, and $3\vec u_1\vec u_1^H + \vec u_2\vec u_2^H = \mathbf R$.

![Figure 116: Complex-plane Euler rotation, conjugate reflection, and rotating phasor superposition](../figures_en/fig116_euler_rotating_phasor.png)

*Figure 116: Complex-plane Euler rotation, conjugate mirroring, and rotating phasor superposition illustrating the geometry behind conjugate inner products and phase coherence.*

<details>
<summary>Expand Complete Proof: Cauchy–Schwarz, Real Eigenvalues, and Noise Coloring</summary>

1. **Cauchy–Schwarz**: If $\vec v = \vec 0$, both sides vanish. Otherwise set $\alpha = \frac{\vec v^H\vec u}{\vec v^H\vec v}$ and expand the non-negative residual norm:

$$\begin{aligned}
0 \le \|\vec u - \alpha\vec v\|_2^2
&= \vec u^H\vec u - \alpha\vec u^H\vec v - \alpha^*\vec v^H\vec u + \lvert\alpha\rvert^2\vec v^H\vec v\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}.
\end{aligned}$$

Multiplying by $\|\vec v\|_2^2$ yields the first line of Eq. (M-1), with equality only when $\vec u = \alpha\vec v$. Applied to single-source white-noise SNR, $\mathrm{SNR}_{\mathrm{out}} = \frac{\phi_s\lvert\vec w^H\vec a\rvert^2}{\sigma_n^2\|\vec w\|_2^2} \le \frac{\phi_s}{\sigma_n^2}\|\vec a\|_2^2$, proving matched filtering $\vec w \propto \vec a$ is optimal.

2. **Real Spectrum and Orthogonality**: For $\mathbf R\vec u = \lambda\vec u$ with $\vec u \neq \vec 0$, left-multiplying by $\vec u^H$ gives $\lambda\|\vec u\|_2^2 = \vec u^H\mathbf R\vec u$. Taking Hermitian transpose with $\mathbf R^H = \mathbf R$ yields $\lambda^*\|\vec u\|_2^2 = \lambda\|\vec u\|_2^2$, so $\lambda \in \mathbb{R}$. For $\lambda_1 \neq \lambda_2$, subtracting $\lambda_1\vec u_2^H\vec u_1 = \vec u_2^H\mathbf R\vec u_1 = \lambda_2\vec u_2^H\vec u_1$ forces $\vec u_2^H\vec u_1 = 0$.

3. **Noise Coloring**: For $\mathbf R \succ \mathbf 0$, $\mathbf R^{1/2}\mathbf R^{1/2} = \mathbf U\boldsymbol{\Lambda}^{1/2}(\mathbf U^H\mathbf U)\boldsymbol{\Lambda}^{1/2}\mathbf U^H = \mathbf R$ and $(\mathbf R^{1/2})^H = \mathbf R^{1/2}$. Transforming unit white noise $\vec z$ via $\vec v = \mathbf R^{1/2}\vec z$ produces $\mathbb{E}[\vec v\vec v^H] = \mathbf R^{1/2}\mathbf I_M(\mathbf R^{1/2})^H = \mathbf R$.

</details>

---

<a name="card-m02"></a>

### Card M-02: Orthogonal Projection, SI-SDR, and Cholesky Pre-Whitening

**1. Geometric Intuition**
Orthogonal projection splits an observation $\vec b$ into its shadow inside the column space $\mathcal R(\mathbf A)$ and a perpendicular residual satisfying the complex Pythagorean theorem. For strictly positive-definite covariance $\mathbf R \succ \mathbf 0$, the lower-triangular Cholesky factor $\mathbf R = \mathbf L\mathbf L^H$ costs half as much as eigendecomposition. Left-multiplying by $\mathbf L^{-1}$ maps a tilted correlated-noise ellipse back into an isotropic unit sphere.

**2. Canonical Equations**

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H,\qquad
\mathbf P_{\mathcal R(\mathbf A)}^\perp = \mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)},\\
\vec s_{\mathrm{target}} &= \frac{\vec s^\top\hat{\vec s}}{\|\vec s\|_2^2}\vec s,\qquad
\mathrm{SI\text{-}SDR} = 10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{target}}\|_2^2}{\|\hat{\vec s} - \vec s_{\mathrm{target}}\|_2^2}\right),\\
\mathbf R &= \mathbf L\mathbf L^H\;\Longleftrightarrow\;
L_{jj} = \sqrt{R_{jj} - \sum_{k=1}^{j-1}\lvert L_{jk}\rvert^2},\quad
L_{ij} = \frac{1}{L_{jj}}\!\left(R_{ij} - \sum_{k=1}^{j-1}L_{ik}L_{jk}^*\right)\ (i>j).
\end{aligned}\tag{M-2}$$

**3. Minimal $2\times 2$ Hand Calculation**
For $\mathbf R = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}$, solving column-by-column gives $L_{11} = 2$, $L_{21} = 1$, and $L_{22} = \sqrt{5-1} = 2$, so $\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}$ and $\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix}$. Multiplying confirms $\mathbf L^{-1}\mathbf R\mathbf L^{-H} = \mathbf I_2$. For $\vec s = [1, 1]^\top$ and $\hat{\vec s} = [3, 1]^\top$, $\vec s_{\mathrm{target}} = [2, 2]^\top$ and residual $[1, -1]^\top$ yield $\mathrm{SI\text{-}SDR} = 10\log_{10}(8/2) \approx +6.02\ \mathrm{dB}$.

![Figure 85: Column-space orthogonal projection, singular-value spectrum, Tikhonov loading, and rank-one Woodbury update](../figures_en/fig85_subspace_projection_svd.png)

*Figure 85: Column-space orthogonal projection into parallel and perpendicular components alongside singular-value spectra, Tikhonov shrinkage, and rank-one covariance updates.*

<details>
<summary>Expand Complete Proof: Subspace Orthogonality, Projector Properties, and Cholesky Validity</summary>

1. **Invertible Gram Matrix**: When $\mathbf A \in \mathbb{C}^{M\times K}$ has full column rank, $(\mathbf A^H\mathbf A)\vec z = \vec 0$ implies $\|\mathbf A\vec z\|_2^2 = 0$, so $\mathbf A\vec z = \vec 0$ and $\vec z = \vec 0$. Thus $\mathbf A^H\mathbf A \succ \mathbf 0$ is invertible. Requiring $\mathbf A^H(\vec b - \mathbf A\hat{\vec z}) = \vec 0$ gives $\hat{\vec z} = (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b$.

2. **Three Projector Properties**:
    - Hermitian symmetry: $\mathbf P^H = \mathbf A(\mathbf A^H\mathbf A)^{-H}\mathbf A^H = \mathbf P$.
    - Idempotence and binary spectrum: $\mathbf P^2 = \mathbf P$, so any eigenvalue satisfies $\lambda^2 = \lambda \in \{0, 1\}$.
    - Trace equals rank: $\operatorname{tr}(\mathbf P) = \operatorname{tr}\bigl((\mathbf A^H\mathbf A)^{-1}\mathbf A^H\mathbf A\bigr) = K$.
    - Pythagorean decomposition: $\vec b_\parallel^H\vec b_\perp = \vec b^H(\mathbf P - \mathbf P^2)\vec b = 0$, giving $\|\vec b\|_2^2 = \|\vec b_\parallel\|_2^2 + \|\vec b_\perp\|_2^2$.

3. **Numerical Boundary**: Nearly collinear columns square the condition number inside $\mathbf A^H\mathbf A$. Use QR or SVD to obtain an orthonormal basis $\mathbf U_r$ and form $\mathbf P = \mathbf U_r\mathbf U_r^H$. If an estimated covariance acquires negative eigenvalues, Cholesky fails at the square root and requires loading or eigenvalue flooring first.

</details>

---

<a name="card-m03"></a>

### Card M-03: SVD, Tikhonov Regularization, Eckart–Young, TLS, and Perturbation Bounds

**1. Geometric Intuition**
Any rectangular complex matrix $\mathbf G \in \mathbb{C}^{M\times N}$ rotates the input via $\mathbf V^H$, stretches along orthogonal axes by $\sigma_i$, and rotates the output via $\mathbf U$. Inverting a tiny singular value $\sigma_r$ amplifies noise by $1/\sigma_r$. Tikhonov loading $\varepsilon$ smoothly damps weak modes to $\sigma_i/(\sigma_i^2 + \varepsilon)$, whereas truncated SVD gives the optimal rank-$K$ approximation. In ESPRIT, both subarrays contain noise, requiring total least squares (TLS) and Weyl/Davis–Kahan perturbation bounds.

**2. Canonical Equations**

$$\begin{aligned}
\mathbf G &= \mathbf U\boldsymbol{\Sigma}\mathbf V^H = \sum_{i=1}^r \sigma_i\vec u_i\vec v_i^H,\qquad
\mathbf G^+ = \sum_{i=1}^r \frac{1}{\sigma_i}\vec v_i\vec u_i^H,\qquad
\kappa_2(\mathbf G^H\mathbf G) = \kappa_2(\mathbf G)^2,\\
\hat{\vec x}_\varepsilon &= (\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y = \sum_{i=1}^r \frac{\sigma_i}{\sigma_i^2 + \varepsilon}(\vec u_i^H\vec y)\vec v_i,\\
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_F^2 &= \sum_{i=K+1}^r \sigma_i^2,\qquad
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_2 = \sigma_{K+1},\\
\lvert\hat\lambda_i - \lambda_i\rvert &\le \|\mathbf E\|_2,\qquad
\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\|_2 \le \frac{\|\mathbf E\|_2}{\Delta_{\mathrm{gap}}}.
\end{aligned}\tag{M-3}$$

**3. Minimal $2\times 2$ Hand Calculation**
Let $\mathbf G = \frac{1}{\sqrt{2}}\begin{bmatrix}3 & -1\\ 3 & 1\end{bmatrix}$, giving $\mathbf G^\top\mathbf G = \operatorname{diag}(9, 1)$, singular values $\sigma_1 = 3$ and $\sigma_2 = 1$, and $\kappa_2(\mathbf G^H\mathbf G) = 9 = 3^2$. For subspace perturbation, adding $E_{12} = E_{21} = 0.5$ to $\mathbf R = \operatorname{diag}(5, 1)$ gives $\Delta_{\mathrm{gap}} = 4.0616$ and $\sin\Theta = 0.1222 \le 0.1231$. Narrowing to $\mathbf R = \operatorname{diag}(1.2, 1.0)$ raises rotation to $39.3^\circ$ ($\sin\Theta = 0.6340$).

![Figure 118: Three-step SVD geometry, ill-conditioned noise amplification, and Tikhonov damping](../figures_en/fig118_svd_geometry_conditioning.png)

*Figure 118: Three-step geometric action of SVD from unit circle to ellipsoid, contrasting ill-conditioned inverse noise blow-up against smooth Tikhonov damping.*

<details>
<summary>Expand Complete Proof: Tikhonov Spectral Completion, Eckart–Young via Weyl Interlacing, and TLS</summary>

1. **Tikhonov Spectral Shrinkage**: Rotate coordinates via $\tilde{\vec x} = \mathbf V^H\vec x$ and $\tilde{\vec y} = \mathbf U^H\vec y$. The objective $J_\varepsilon(\vec x) = \|\mathbf G\vec x - \vec y\|_2^2 + \varepsilon\|\vec x\|_2^2$ decouples across modes. Completing the complex square for mode $i$ gives:

$$\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2 = (\sigma_i^2 + \varepsilon)\left\lvert\tilde x_i - \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i\right\rvert^2 + \frac{\varepsilon}{\sigma_i^2 + \varepsilon}\lvert\tilde y_i\rvert^2.$$

Setting the squared term to zero and rotating back by $\mathbf V$ gives the second line of Eq. (M-3). Relative loading writes $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$ and requires a noise floor when $\operatorname{tr}(\mathbf R) = 0$.

2. **Eckart–Young–Mirsky Theorem**: Dimension counting yields Weyl's singular-value inequality $\sigma_{i+j-1}(\mathbf X + \mathbf Y) \le \sigma_i(\mathbf X) + \sigma_j(\mathbf Y)$. Write $\mathbf G = (\mathbf G - \mathbf B) + \mathbf B$ with $\sigma_{K+1}(\mathbf B) = 0$. Taking $(i, j) = (1, K+1)$ proves $\|\mathbf G - \mathbf B\|_2 \ge \sigma_{K+1}(\mathbf G)$. Summing squares for $(i, K+1)$ over $i = 1, \dots, r-K$ proves $\|\mathbf G - \mathbf B\|_F^2 \ge \sum_{j=K+1}^r \sigma_j^2(\mathbf G)$. Truncation $\mathbf G_K$ achieves both lower bounds simultaneously.

3. **Total Least Squares (TLS)**: Minimizing $\|\Delta\mathbf A\|_F^2 + \|\Delta\vec b\|_2^2$ subject to $(\mathbf A + \Delta\mathbf A)\vec x = \vec b + \Delta\vec b$ seeks the best rank-$n$ approximation $\hat{\mathbf C}$ of $\mathbf C = [\mathbf A, \vec b]$ with $\hat{\mathbf C}[\vec x^\top, -1]^\top = \vec 0$. Taking the trailing right singular vector $\vec v_{n+1} = [\vec v_{1:n, n+1}^\top, v_{n+1, n+1}]^\top$ gives $\hat{\vec x}_{\mathrm{TLS}} = -\vec v_{1:n, n+1} / v_{n+1, n+1}$ whenever $v_{n+1, n+1} \neq 0$ and $\sigma_n(\mathbf A) > \sigma_{n+1}(\mathbf C)$.

</details>

---

<a name="card-m04"></a>

### Card M-04: Woodbury Identity, Block LDU, Schur Complement, and Sylvester Identity

**1. Geometric Intuition**
Adding $K$ point interferers $\mathbf U\mathbf C\mathbf V$ ($K \ll M$) to an easily inverted base $\mathbf A$ bends the matrix along only $K$ directions, avoiding an $O(M^3)$ full inverse. Placing the auxiliary variables into an augmented block matrix shows that the Woodbury identity and Schur complement elimination are two orderings of the exact same elimination.

**2. Canonical Equations**

$$\begin{aligned}
(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1} &= \mathbf A^{-1} - \mathbf A^{-1}\mathbf U\bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)^{-1}\mathbf V\mathbf A^{-1},\\
\bigl(\sigma_n^2\mathbf I_M + \sigma_i^2\vec u\vec u^H\bigr)^{-1} &= \frac{1}{\sigma_n^2}\mathbf I_M - \frac{\sigma_i^2\vec u\vec u^H}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)},\\
\det\!\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix} &= \det(\mathbf A_{11})\,\det(\mathbf S_2),\qquad
\mathbf S_2 \triangleq \mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12},\\
\det(\mathbf I_M + \mathbf U\mathbf V) &= \det(\mathbf I_K + \mathbf V\mathbf U).
\end{aligned}\tag{M-4}$$

**3. Minimal $2\times 2$ Hand Calculation**
Let $\sigma_n^2 = 1$, $\sigma_i^2 = 2$, and $\vec u = [1, 1]^\top$ ($\|\vec u\|_2^2 = 2$, $\mathrm{INR} = 4$). Then $\mathbf R = \mathbf I_2 + 2\vec u\vec u^\top = \begin{bmatrix}3 & 2\\ 2 & 3\end{bmatrix}$. The rank-one formula gives $\mathbf R^{-1} = \mathbf I_2 - \frac{2}{5}\begin{bmatrix}1 & 1\\ 1 & 1\end{bmatrix} = \frac{1}{5}\begin{bmatrix}3 & -2\\ -2 & 3\end{bmatrix}$, confirming $\mathbf R^{-1}\vec u = \frac{1}{5}\vec u = (1+\mathrm{INR})^{-1}\vec u$.

<details>
<summary>Expand Complete Proof: Block LDU Inversion, Woodbury-Schur Equivalence, and Sylvester Identity</summary>

1. **Block LDU Factorization**: For invertible $\mathbf A_{11}$, let $\mathbf L_{21} = \mathbf A_{21}\mathbf A_{11}^{-1}$ and $\mathbf U_{12} = \mathbf A_{11}^{-1}\mathbf A_{12}$. Elimination gives:

$$\mathbf M = \begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}\begin{bmatrix}\mathbf A_{11} & \mathbf 0\\ \mathbf 0 & \mathbf S_2\end{bmatrix}\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix},\qquad
\mathbf M^{-1} = \begin{bmatrix}\mathbf A_{11}^{-1} + \mathbf U_{12}\mathbf S_2^{-1}\mathbf L_{21} & -\mathbf U_{12}\mathbf S_2^{-1}\\ -\mathbf S_2^{-1}\mathbf L_{21} & \mathbf S_2^{-1}\end{bmatrix}.$$

Eliminating from the bottom-right block instead yields $[\mathbf M^{-1}]_{11} = (\mathbf A_{11} - \mathbf A_{12}\mathbf A_{22}^{-1}\mathbf A_{21})^{-1}$.

2. **Woodbury from Schur Complement**: Form $\mathbf M = \begin{bmatrix}\mathbf A & \mathbf U\\ \mathbf V & -\mathbf C^{-1}\end{bmatrix}$ with $\mathbf S_2 = -\mathbf C^{-1} - \mathbf V\mathbf A^{-1}\mathbf U$. Equating the two expressions for $[\mathbf M^{-1}]_{11}$ yields $(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1} = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$.

3. **Sylvester Determinant Identity**: Applying top-left and bottom-right block determinants to $\mathbf N = \begin{bmatrix}\mathbf I_M & -\mathbf U\\ \mathbf V & \mathbf I_K\end{bmatrix}$ yields $\det(\mathbf I_K + \mathbf V\mathbf U) = \det\mathbf N = \det(\mathbf I_M + \mathbf U\mathbf V)$.

</details>

---

<a name="card-m05"></a>

### Card M-05: Toeplitz, Circulant DFT Diagonalization, and Vandermonde Determinants

**1. Geometric Intuition**
Stationary ULA covariances are constant along diagonals (Toeplitz). Wrapping rows cyclically produces a circulant matrix whose eigenvectors are always the fixed Fourier basis, enabling PBFDAF to turn matrix convolution into $O(N\log N)$ elementwise FFT products. Far-field ULA steering matrices are Vandermonde matrices, which retain full rank if and only if spatial phase nodes are distinct.

**2. Canonical Equations**

$$\begin{aligned}
\mathbf F\mathbf C\mathbf F^H &= \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr)\qquad\Bigl(F_{kn} = \frac{1}{\sqrt{N}}e^{-\mathrm{j}\frac{2\pi}{N}kn}\Bigr),\\
\det\!\begin{bmatrix}1 & \cdots & 1\\ z_1 & \cdots & z_K\\ \vdots & \ddots & \vdots\\ z_1^{K-1} & \cdots & z_K^{K-1}\end{bmatrix} &= \prod_{1\le i < j \le K}(z_j - z_i),\qquad z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}.
\end{aligned}\tag{M-5}$$

**3. Minimal $2\times 2$ Hand Calculation**
For $\mathbf C = \begin{bmatrix}c_0 & c_1\\ c_1 & c_0\end{bmatrix}$, the 2-point DFT of $\vec c = [c_0, c_1]^\top$ is $[c_0+c_1, c_0-c_1]^\top$. With $\mathbf F = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}$, multiplying gives $\mathbf F\mathbf C\mathbf F^H = \operatorname{diag}(c_0+c_1, c_0-c_1)$. For a half-wavelength 2-mic ULA, two endfire sources at $\pm 90^\circ$ share $z_1 = z_2 = -1$, making the determinant $z_2 - z_1 = 0$.

<details>
<summary>Expand Complete Proof: Circulant Eigenbasis and Vandermonde Induction</summary>

1. **Circulant Diagonalization**: Let $C_{mn} = c_{(m-n)\bmod N}$ and take column $k$ of $\mathbf F^H$, $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}$. Substituting $r = (m-n)\bmod N$:

$$(\mathbf C\vec f_k)_m = \sum_{r=0}^{N-1} c_r\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}k(m-r)} = \left(\sum_{r=0}^{N-1} c_r e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)(\vec f_k)_m = \lambda_k(\vec f_k)_m.$$

Stacking all $N$ columns yields $\mathbf C\mathbf F^H = \mathbf F^H\operatorname{diag}(\operatorname{DFT}(\vec c))$, and left-multiplying by $\mathbf F$ proves Eq. (M-5).

2. **Vandermonde Induction**: Viewing $D_K(z_1, \dots, z_K)$ as a degree-$(K-1)$ polynomial in $z_K$, setting $z_K = z_i$ ($i < K$) duplicates two columns and zeroes the determinant. Thus $D_K$ contains $\prod_{i=1}^{K-1}(z_K - z_i)$, and expanding along the last column identifies the leading coefficient as $D_{K-1}$. Induction from $D_2 = z_2 - z_1$ completes the proof.

</details>

---

<a name="card-m06"></a>

### Card M-06: Rayleigh Quotient, GEV, and Whitening Congruence Diagonalization

**1. Geometric Intuition**
The standard Rayleigh quotient averages Hermitian eigenvalues weighted by squared projections along eigenaxes, so it stays bounded inside $[\lambda_{\min}, \lambda_{\max}]$. Under correlated noise $\mathbf R_{nn}$, maximizing SINR forms a generalized Rayleigh quotient. Cholesky pre-whitening maps the noise ellipsoid back to a sphere, turning GEV into a standard Hermitian eigenproblem and jointly diagonalizing both covariances by congruence.

**2. Canonical Equations**

$$\begin{aligned}
R(\mathbf H, \vec w) &= \frac{\vec w^H\mathbf H\vec w}{\vec w^H\vec w} \in [\lambda_M, \lambda_1],\\
\mathbf R_{ss}\vec\phi_m &= \lambda_m^{\mathrm{GEV}}\mathbf R_{nn}\vec\phi_m
\;\Longleftrightarrow\;
\bigl(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\bigr)\vec q_m = \lambda_m^{\mathrm{GEV}}\vec q_m\quad(\vec\phi_m = \mathbf L^{-H}\vec q_m),\\
\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} &= \mathbf I_M,\qquad
\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} = \boldsymbol{\Lambda}_{\mathrm{GEV}},\qquad
\tilde\lambda = \frac{\lambda^{\mathrm{GEV}}}{1 + \rho_{\mathrm{leak}}\lambda^{\mathrm{GEV}}}.
\end{aligned}\tag{M-6}$$

**3. Minimal $2\times 2$ Hand Calculation**
Let $\mathbf R_{nn} = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}$ ($\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}$, $\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix}$) and rank-one target $\vec a = [2, \mathrm{j}2]^\top$. Whitening gives $\mathbf L^{-1}\vec a = [1, -0.5+\mathrm{j}]^\top$, so $\lambda_{\max}^{\mathrm{GEV}} = 1 + 0.25 + 1 = 2.25$ ($+3.52\ \mathrm{dB}$), beating unwhitened matched filtering at $16/9 \approx 1.778$ ($+2.50\ \mathrm{dB}$), with $\vec w_{\mathrm{GEV}} \propto \mathbf R_{nn}^{-1}\vec a \propto [5-\mathrm{j}2, -2+\mathrm{j}4]^\top$.

![Figure 86: Hermitian Rayleigh quotient trajectory, GEV joint diagonalization, and Khatri–Rao virtual aperture](../figures_en/fig86_hermitian_rayleigh_gev.png)

*Figure 86: Hermitian Rayleigh quotient bounded by extreme eigenvalues, pre-whitened GEV joint diagonalization, and virtual aperture expansion via Khatri–Rao products.*

<details>
<summary>Expand Complete Proof: Contravariant Weight Duality, Congruence, and Leakage Compression</summary>

1. **Contravariant Weight Transformation**: Keeping output invariant gives $y = \vec w^H\vec x = (\mathbf L^H\vec w)^H(\mathbf L^{-1}\vec x) = \tilde{\vec w}^H\tilde{\vec x}$, so $\vec w = \mathbf L^{-H}\tilde{\vec w}$. Substituting into the generalized Rayleigh quotient produces $\tilde{\vec w}^H(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H})\tilde{\vec w} / (\tilde{\vec w}^H\tilde{\vec w})$. Eigendecomposing the Hermitian matrix $\tilde{\mathbf R}_{ss} = \mathbf Q\boldsymbol{\Lambda}_{\mathrm{GEV}}\mathbf Q^H$ and setting $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$ yields $\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} = \mathbf I_M$ and $\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} = \boldsymbol{\Lambda}_{\mathrm{GEV}}$.

2. **Rank-One Closed Form and Speech Leakage**: For $\mathbf R_{ss} = \phi_s\vec a\vec a^H$, the sole non-zero eigenvalue is $\phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a$ with eigenvector $\vec w_{\mathrm{GEV}} \propto \mathbf R_{nn}^{-1}\vec a$. If noise covariance leaks $\rho_{\mathrm{leak}} > 0$ target speech, $\tilde{\mathbf R}_{nn} = \mathbf R_{nn} + \rho_{\mathrm{leak}}\mathbf R_{ss}$, rearranging $\mathbf R_{ss}\vec w = \tilde\lambda(\mathbf R_{nn} + \rho_{\mathrm{leak}}\mathbf R_{ss})\vec w$ yields $\tilde\lambda = \lambda^{\mathrm{GEV}} / (1 + \rho_{\mathrm{leak}}\lambda^{\mathrm{GEV}}) < 1/\rho_{\mathrm{leak}}$. The eigenvector direction stays intact, but downstream postfilters see compressed SNR estimates.

</details>

---

<a name="card-m07"></a>

### Card M-07: Column-Major Vectorization, Kronecker, Hadamard, and Khatri–Rao Products

**1. Geometric Intuition**
When an unknown matrix $\mathbf X$ sits inside $\mathbf A\mathbf X\mathbf B$, stacking columns via $\operatorname{vec}(\mathbf X)$ with the Kronecker product flattens the equation into a standard linear system. Vectorizing a physical covariance matrix pairs steering vectors through the column-wise Khatri–Rao product $\mathbf A^* \diamond \mathbf A$, producing pairwise sensor differences that synthesize a longer virtual **difference coarray**.

**2. Canonical Equations**

$$\begin{aligned}
\operatorname{vec}(\mathbf A\mathbf X\mathbf B) &= (\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X)\quad(\text{real transpose }\mathbf B^\top\text{, not }\mathbf B^H),\\
\operatorname{vec}\!\bigl(\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top\bigr) &= (\mathbf B \diamond \mathbf A)\vec p,\\
\operatorname{vec}(\mathbf R_{xx}) &= (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M)\quad\bigl(\mathbf R_{xx} = \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M\bigr).
\end{aligned}\tag{M-7}$$

**3. Minimal $2\times 2$ Hand Calculation**
For $\mathbf P = \begin{bmatrix}1 & 2\\ 0 & 3\end{bmatrix}$ and $\mathbf Q = \begin{bmatrix}4 & 5\\ 6 & 7\end{bmatrix}$, Hadamard product is $\mathbf P \odot \mathbf Q = \begin{bmatrix}4 & 10\\ 0 & 21\end{bmatrix}$ ($2\times 2$), Khatri–Rao is $\mathbf P \diamond \mathbf Q = \begin{bmatrix}4 & 10\\ 6 & 14\\ 0 & 15\\ 0 & 21\end{bmatrix}$ ($4\times 2$), and Kronecker $\mathbf P \otimes \mathbf Q$ is $4\times 4$. For sparse positions $\{0, 1, 3\}d$, pairwise lags $x_m - x_n$ span $\{-3, \dots, +3\}d$ (7 contiguous virtual sensors vs 5 for a 3-mic ULA).

<details>
<summary>Expand Complete Proof: Roth's Column Lemma, Schur Product Theorem, and Coarray Manifold</summary>

1. **Roth's Column Lemma**: Writing $\mathbf X = \sum_{j=1}^N \vec x_j\vec e_j^\top$, column $k$ of $\mathbf A\mathbf X\mathbf B$ equals $\sum_{j=1}^N B_{jk}\mathbf A\vec x_j = \sum_{j=1}^N (\mathbf B^\top)_{kj}\mathbf A\vec x_j$. Stacking columns produces $(\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X)$ with no complex conjugation, so $\mathbf B^\top$ remains unconjugated even for complex matrices.

2. **Diagonal Vectorization and Coarray**: Stacking columns of $\vec a_k\vec b_k^\top$ gives $\vec b_k \otimes \vec a_k$, so summing over $k$ yields $(\mathbf B \diamond \mathbf A)\vec p$. Setting $\mathbf B = \mathbf A^*$ produces virtual manifold entries $e^{-\mathrm{j}\kappa x_n\sin\theta_k}e^{+\mathrm{j}\kappa x_m\sin\theta_k} = e^{+\mathrm{j}\kappa(x_m - x_n)\sin\theta_k}$ located at difference lags $x_m - x_n$.

3. **Schur Product Theorem**: From the mixed-product property $(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D) = (\mathbf A\mathbf C)\otimes(\mathbf B\mathbf D)$, the eigenvalues of $\mathbf P\otimes\mathbf Q$ are $\{\lambda_i\mu_j\}$. When $\mathbf P, \mathbf Q \succeq \mathbf 0$, $\mathbf P\otimes\mathbf Q \succeq \mathbf 0$, and its principal submatrix $\mathbf P\odot\mathbf Q$ (indices $(i-1)N+i$) stays positive semidefinite.

</details>

---

## 3. Complex Calculus, Constrained Optimization, and Statistical Inference Cards

<a name="card-m08"></a>

### Card M-08: Wirtinger Vector/Matrix Calculus, MVDR/LCMV, and Frost Projection

**1. Geometric Intuition**
Real-valued power $J(\vec w) = \vec w^H\mathbf R\vec w$ is not holomorphic, yet treating $\vec w$ and $\vec w^*$ as formally independent lets us differentiate directly with respect to $\vec w^*$. The conjugate gradient points strictly uphill, whereas using $\nabla_{\vec w}J$ climbs backward along the imaginary axis. Minimizing power on $\mathbf C^H\vec w = \vec f$ aligns the gradient normal to the constraint plane (LCMV) or iteratively steps downhill and projects back (Frost).

**2. Canonical Equations**

$$\begin{aligned}
\nabla_{\vec w^*}(\vec a^H\vec w) &= \vec 0,\qquad
\nabla_{\vec w^*}(\vec w^H\vec a) = \vec a,\qquad
\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w,\\
\frac{\partial\operatorname{tr}(\mathbf A\mathbf W^H)}{\partial\mathbf W^*} &= \mathbf A,\qquad
\frac{\partial\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W)}{\partial\mathbf W^*} = \mathbf R\mathbf W,\qquad
\frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H},\\
\vec w_{\mathrm{LCMV}} &= \mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f,\qquad
\vec w_{\mathrm{MVDR}} = \frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a},\\
\vec w^{(t+1)} &= \mathbf P_\perp\bigl(\vec w^{(t)} - \mu\mathbf R\vec w^{(t)}\bigr) + \vec w_{\mathrm{q}},\qquad
0 < \mu < \frac{2}{\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)}.
\end{aligned}\tag{M-8}$$

**3. Minimal $2\times 2$ Hand Calculation**
For scalar $J(w) = \lvert w\rvert^2$ at $w_0 = \mathrm{j}$, the conjugate gradient is $\nabla_{w^*}J = +\mathrm{j}$, so $w_0 - \mu\mathrm{j} = (1-\mu)\mathrm{j}$ shrinks toward zero. Using $\nabla_w J = -\mathrm{j}$ diverges to $(1+\mu)\mathrm{j}$. For diagonal $\mathbf W = \operatorname{diag}(w_1, w_2)$, $\ln\lvert\det\mathbf W\rvert^2 = \sum_k\ln(w_k^*w_k)$ differentiates with respect to $w_k^*$ to $1/w_k^* = (\mathbf W^{-H})_{kk}$.

![Figure 120: Complex-plane Wirtinger steepest descent and MVDR/Frost constraint geometry](../figures_en/fig120_wirtinger_mvdr_frost_geometry.png)

*Figure 120: Conjugate steepest descent versus divergent holomorphic gradients in the complex plane, paired with MVDR tangent optimality and Frost projection on the constraint hyperplane.*

<details>
<summary>Expand Complete Proof: Steepest Descent, LCMV Optimality, Frost Convergence, and Log-Det/Burg</summary>

1. **Wirtinger Steepest Descent**: Defining $\nabla_{\vec w^*} \triangleq \frac{1}{2}(\nabla_{\vec w_{\mathrm R}} + \mathrm{j}\nabla_{\vec w_{\mathrm I}})$, the differential of real-valued $J$ is $\mathrm{d}J = 2\operatorname{Re}\{(\nabla_{\vec w^*}J)^H\delta\vec w\}$. By Cauchy–Schwarz, $\delta\vec w = -\mu\nabla_{\vec w^*}J$ maximizes descent rate with $\mathrm{d}J = -2\mu\|\nabla_{\vec w^*}J\|_2^2 \le 0$.

2. **LCMV Global Minimum**: Form real Lagrangian $\mathcal L(\vec w, \vec\lambda) = \vec w^H\mathbf R\vec w + \vec\lambda^H(\mathbf C^H\vec w - \vec f) + (\vec w^H\mathbf C - \vec f^H)\vec\lambda$. Setting $\nabla_{\vec w^*}\mathcal L = \mathbf R\vec w + \mathbf C\vec\lambda = \vec 0$ and enforcing $\mathbf C^H\vec w = \vec f$ gives $\vec w_{\mathrm{LCMV}}$. Any other feasible $\vec w = \vec w_* + \vec d$ satisfies $\mathbf C^H\vec d = \vec 0$, eliminating the cross term $\vec d^H\mathbf R\vec w_* = 0$ and proving $\vec w^H\mathbf R\vec w = \vec w_*^H\mathbf R\vec w_* + \vec d^H\mathbf R\vec d$.

3. **Frost Step-Size Bound**: With $\mathbf P_\perp = \mathbf I_M - \mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$ and $\vec w_{\mathrm q} = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$, error $\vec e^{(t)} = \vec w^{(t)} - \vec w_{\mathrm{LCMV}}$ lies inside $\mathcal N(\mathbf C^H)$ and obeys $\vec e^{(t+1)} = (\mathbf I_M - \mu\mathbf P_\perp\mathbf R\mathbf P_\perp)\vec e^{(t)}$. Because zero-eigenvalue modes along $\mathcal R(\mathbf C)$ carry zero error projection, stability requires $\lvert 1 - \mu\lambda_i\rvert < 1$ over positive eigenvalues of $\mathbf P_\perp\mathbf R\mathbf P_\perp$, yielding $0 < \mu < 2/\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)$.

4. **Log-Det and Burg Divergence**: Jacobi's rule $\mathrm{d}(\ln\det\mathbf X) = \operatorname{tr}(\mathbf X^{-1}\mathrm{d}\mathbf X)$ applied to $\ln\lvert\det\mathbf W\rvert^2$ with respect to $\mathbf W^*$ gives $\operatorname{tr}((\mathbf W^{-H})^\top\mathrm{d}\mathbf W^*)$, so the gradient is $\mathbf W^{-H}$. For $\mathcal L(\mathbf R) = \ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})$, setting $\mathbf M = \hat{\mathbf R}^{1/2}\mathbf R^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$ yields $\mathcal L(\mathbf R) - \mathcal L(\hat{\mathbf R}) = \sum_i(\mu_i - 1 - \ln\mu_i) \ge 0$, proving $\mathbf R = \hat{\mathbf R}$ is the unique global minimizer.

</details>

---

<a name="card-m09"></a>

### Card M-09: Gauss–Newton and Levenberg–Marquardt (LM) Iteration

**1. Geometric Intuition**
For nonlinear residual minimization $\min_{\vec p}\frac{1}{2}\|\vec r(\vec p)\|_2^2$ (such as near-field TDOA localization), a local tangent plane approximates the curved residual at the current iterate. Adding damping $\lambda_{\mathrm{LM}}$ acts as a trust region: large damping gives safe gradient-descent steps far from the minimum, while small damping switches to fast Gauss–Newton convergence near the valley floor.

**2. Canonical Equations**

$$\begin{aligned}
\Bigl(\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\mathbf J\bigl(\vec p^{(t)}\bigr) + \lambda_{\mathrm{LM}}\mathbf I\Bigr)\Delta\vec p^{(t)} &= -\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\vec r\bigl(\vec p^{(t)}\bigr),\\
\vec p^{(t+1)} &= \vec p^{(t)} + \Delta\vec p^{(t)}\qquad\Bigl([\mathbf J]_{mi} = \frac{\partial r_m}{\partial p_i}\Bigr).
\end{aligned}\tag{M-9}$$

**3. Minimal Hand Calculation**
To solve $\sqrt{2}$ via $r(p) = p^2 - 2$ starting at $p^{(0)} = 1$, we have $r(1) = -1$ and $J(1) = 2$. Pure Gauss–Newton ($\lambda_{\mathrm{LM}} = 0$) steps by $\Delta p = -\frac{2(-1)}{4} = +0.5$ to $p^{(1)} = 1.5$. Damped LM ($\lambda_{\mathrm{LM}} = 1$) steps by $\Delta p = -\frac{2(-1)}{4+1} = +0.4$ to $p^{(1)} = 1.4$, closer to $1.4142$.

![Figure 132: Nonlinear least squares comparing Gauss–Newton overshoot against Levenberg–Marquardt damping](../figures_en/fig132_gauss_newton_lm_step.png)

*Figure 132: Undamped Gauss–Newton overshoot versus smooth trust-region Levenberg–Marquardt trajectories on curved nonlinear least-squares contours.*

<details>
<summary>Expand Complete Proof: First-Order Linearization and Damping Limits</summary>

Expanding $\vec r(\vec p^{(t)} + \Delta\vec p) \approx \vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p$ and minimizing $\tilde J(\Delta\vec p) = \frac{1}{2}\|\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\|_2^2 + \frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2$ leads to $\nabla_{\Delta\vec p}\tilde J = \mathbf J^{(t)\top}(\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p) + \lambda_{\mathrm{LM}}\Delta\vec p = \vec 0$, yielding Eq. (M-9). When $\lambda_{\mathrm{LM}} \gg \|\mathbf J^\top\mathbf J\|_2$, the step reduces to $-\lambda_{\mathrm{LM}}^{-1}\mathbf J^\top\vec r$; as $\lambda_{\mathrm{LM}} \to 0$, it recovers pure Gauss–Newton.

</details>

---

<a name="card-m10"></a>

### Card M-10: Proper Complex Gaussian, Log-Odds, and Cramér–Rao Lower Bound (CRLB)

**1. Geometric Intuition**
A complex random vector requires checking its pseudo-covariance $\mathbf C_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^\top]$ alongside $\mathbf R_{zz}$. Only when $\mathbf C_{zz} = \mathbf 0$ (proper/circularly symmetric) do the factors of $1/2$ vanish from the density. DC and Nyquist bins of real even-length DFTs are purely real and violate circularity. The CRLB applies Cauchy–Schwarz to estimation error and log-likelihood slope, setting a floor on unbiased variance.

**2. Canonical Equations**

$$\begin{aligned}
\ln\frac{P(H_1\mid E)}{P(H_0\mid E)} &= \ln\frac{P(H_1)}{P(H_0)} + \ln\frac{P(E\mid H_1)}{P(E\mid H_0)},\qquad \sigma(\ell) = \frac{1}{1+e^{-\ell}},\\
p(\vec z) &= \frac{1}{\pi^M\det(\mathbf R_{zz})}\exp\!\Bigl(-(\vec z-\vec\mu)^H\mathbf R_{zz}^{-1}(\vec z-\vec\mu)\Bigr)\qquad(\mathbf C_{zz} = \mathbf 0),\\
\operatorname{Cov}(\hat{\vec\theta}) &\succeq \mathbf I^{-1}(\vec\theta),\qquad
[\mathbf I(\vec\theta)]_{ij}^{\mathrm{SB}} = L\operatorname{tr}\!\bigl(\mathbf C^{-1}\partial_i\mathbf C\,\mathbf C^{-1}\partial_j\mathbf C\bigr) + 2L\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\mathbf C^{-1}(\partial_j\vec\mu)\bigr\},\\
\operatorname{Var}(\hat\tau) &\ge \frac{1}{L\omega^2\mathrm{SNR}}\qquad(\text{2-mic narrowband TDOA with unknown phase}).
\end{aligned}\tag{M-10}$$

**3. Minimal $2\times 2$ Hand Calculation**
For two microphones with unknown TDOA $\tau$ and source phase $\varphi$, the $2\times 2$ Fisher information matrix is:

$$\mathbf I(\tau, \varphi) = 2L\,\mathrm{SNR}\begin{bmatrix}\omega^2 & -\omega\\ -\omega & 2\end{bmatrix},\qquad
\det\mathbf I = (2L\,\mathrm{SNR})^2\omega^2.$$

Inverting yields $[\mathbf I^{-1}]_{\tau\tau} = \frac{2}{2L\,\mathrm{SNR}\,\omega^2} = \frac{1}{L\omega^2\mathrm{SNR}}$. Compared with the known-phase bound $1/(2L\omega^2\mathrm{SNR})$, unknown phase halves the available timing information per frame.

![Figure 123: Expected log-likelihood curvature and 2D Schur-complement CRLB projection](../figures_en/fig123_fisher_curvature_schur_crlb.png)

*Figure 123: Local log-likelihood peak curvature governing Fisher information, paired with a 2D delay–phase ellipsoid showing how Schur-complement marginalization widens the CRLB.*

<details>
<summary>Expand Complete Proof: Proper Complex Density, DFT Endpoints, and Slepian–Bangs</summary>

1. **Proper Complex Density**: For scalar $z = u + \mathrm{j}v$ with $C_{zz} = 0$, $\sigma_u^2 = \sigma_v^2 = \sigma^2/2$ and $\operatorname{Cov}(u, v) = 0$. Substituting into the 2D real Gaussian cancels both factors of $2$, giving $\frac{1}{\pi\sigma^2}\exp(-\lvert z\rvert^2/\sigma^2)$. For $M$ dimensions, applying unitary rotation $\tilde{\vec z} = \mathbf U^H(\vec z - \vec\mu)$ has real Jacobian determinant $1$, diagonalizes covariance to $\boldsymbol{\Lambda}$, preserves $\mathbf U^H\mathbf C_{zz}\mathbf U^* = \mathbf 0$, and factors into $M$ independent scalars.

2. **Real DFT Endpoints**: For real white noise, unitary DFT pseudo-variance $C_{XX}[k] = \frac{\sigma^2}{N}\sum_{n=0}^{N-1}e^{-\mathrm{j}\frac{4\pi}{N}kn}$ vanishes for $1 \le k < N/2$ by orthogonality of roots of unity, but equals $\sigma^2 \neq 0$ at $k = 0$ and $k = N/2$. These real endpoints require the factor $1/2$ in exact log-likelihoods.

3. **Scalar CRLB and White-Noise Slepian–Bangs**: Differentiating $\int \hat\theta p\,\mathrm{d}\vec x = \theta$ and $\int p\,\mathrm{d}\vec x = 1$ gives $\mathbb{E}[(\hat\theta - \theta)\partial_\theta\ln p] = 1$; Cauchy–Schwarz yields $\operatorname{Var}(\hat\theta) \ge 1/I(\theta)$. For white circular noise $\vec v_\ell = \vec x_\ell - \vec\mu \sim \mathcal{CN}(\vec 0, \sigma_v^2\mathbf I_M)$, the score $s_i = \frac{2}{\sigma_v^2}\sum_\ell\operatorname{Re}\{(\partial_i\vec\mu)^H\vec v_\ell\}$ has zero unconjugated cross expectations, yielding $\mathbb{E}[s_i s_j] = \frac{2L}{\sigma_v^2}\operatorname{Re}\{(\partial_i\vec\mu)^H(\partial_j\vec\mu)\}$.

</details>

---

<a name="card-m11"></a>

### Card M-11: GLS, Wiener–Hopf, and Kalman Joseph Covariance Update

**1. Geometric Intuition**
Generalized least squares (GLS) pre-whitens colored sensor noise via Cholesky before applying ordinary least squares, even assigning negative weights to cancel correlated noise. Multichannel Wiener filtering factors exactly into distortionless MVDR followed by a single-channel scalar Wiener postfilter. Kalman filtering generalizes scalar precision addition to matrices, and the Joseph covariance form preserves positive semidefiniteness under numerical round-off.

**2. Canonical Equations**

$$\begin{aligned}
\hat{\vec x}_{\mathrm{GLS}} &= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}\vec b,\qquad
\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}\vec r_{xs} = \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1+\mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},\\
\hat{\vec s}_{t|t-1} &= \mathbf F\hat{\vec s}_{t-1|t-1},\qquad
\mathbf P_{t|t-1} = \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q,\\
\vec\nu_t &= \vec z_t - \mathbf H\hat{\vec s}_{t|t-1},\qquad
\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R,\qquad
\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1},\\
\hat{\vec s}_{t|t} &= \hat{\vec s}_{t|t-1} + \mathbf K_t\vec\nu_t,\qquad
\mathbf P_{t|t} = (\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K_t\mathbf H)^\top + \mathbf K_t\mathbf R\mathbf K_t^\top.
\end{aligned}\tag{M-11}$$

**3. Minimal $2\times 2$ Hand Calculation**
For $\mathbf A = [1, 1]^\top$ and $\mathbf C_{nn} = \begin{bmatrix}1 & 1.2\\ 1.2 & 2\end{bmatrix}$ ($\det = 0.56$), $\mathbf C_{nn}^{-1}\mathbf A = \frac{1}{0.56}[0.8, -0.2]^\top$, giving $\vec g_{\mathrm{GLS}} = [+\frac{4}{3}, -\frac{1}{3}]^\top$ and variance $14/15 \approx 0.933 < 1$. For scalar Kalman with prior variance $P^- = 5$ and observation variance $R = 3$, gain $K = 5/8 = 0.625$ gives Joseph posterior $P^+ = (0.375)^2\cdot 5 + (0.625)^2\cdot 3 = 1.875$ (precision check: $1/5 + 1/3 = 8/15 = 1/1.875$).

![Figure 87: Wirtinger projected descent, circular complex Gaussian symmetry, and Kalman Joseph covariance recursion](../figures_en/fig87_wirtinger_probability_bayesian.png)

*Figure 87: Projected gradient convergence, proper versus improper complex Gaussian scatter clouds, real-DFT endpoint non-circularity, and positive-definite Kalman Joseph covariance updates.*

<details>
<summary>Expand Complete Proof: Gauss–Markov BLUE, MWF-MVDR Equivalence, and Matrix Completion for Kalman Gain</summary>

1. **Gauss–Markov Theorem**: Let $\mathbf G_{\mathrm{GLS}} = (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}$. Any other linear unbiased estimator $(\mathbf G_{\mathrm{GLS}} + \mathbf D)\vec b$ obeys $\mathbf D\mathbf A = \mathbf 0$, which eliminates the cross term $\mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H = \mathbf 0$ and leaves $\operatorname{Cov}(\tilde{\vec x}) = \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) + \mathbf D\mathbf C_{nn}\mathbf D^H \succeq \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}})$.

2. **MWF = MVDR + Scalar Wiener**: For $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$ and $\beta = \vec a^H\mathbf R_{nn}^{-1}\vec a$, rank-one Woodbury yields $\mathbf R_{xx}^{-1}\vec a = \mathbf R_{nn}^{-1}\vec a / (1 + \phi_s\beta)$. Multiplying by $\phi_s$ and identifying $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$ with $\mathrm{SINR}_{\mathrm{MVDR}} = \phi_s\beta$ proves Eq. (M-11).

3. **Kalman Gain by Pure Square Completion**: For arbitrary $\mathbf K$, posterior error $\tilde{\vec s}_{t|t} = (\mathbf I - \mathbf K\mathbf H)\tilde{\vec s}_{t|t-1} - \mathbf K\vec v_t$ produces the Joseph covariance $\mathbf P_{t|t}(\mathbf K)$. Collecting $\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$ and setting $\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$ yields:

$$\mathbf P_{t|t}(\mathbf K) = \bigl(\mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr) + (\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top.$$

Since $\mathbf S_t \succ \mathbf 0$, the quadratic term vanishes uniquely at $\mathbf K = \mathbf K_t$, minimizing every state error variance. Complex frequency-domain Kalman filters (PBFDKF) simply replace all transposes $^\top$ with $^H$.

</details>

---

<a name="card-m12"></a>

### Card M-12: 3D Isotropic Diffuse Coherence ($\operatorname{sinc}$) and Spherical Propagation

**1. Geometric Intuition**
A 3D isotropic diffuse field superposes independent plane waves arriving uniformly from all solid angles. Two closely spaced microphones receive nearly in-phase low-frequency energy (coherence near $+1$). At half-wavelength spacing $d = \lambda/2$, positive and negative phase shifts over the sphere cancel completely, creating the first zero crossing.

**2. Canonical Equations**

$$\gamma_{\mathrm{3D}}(f) = \frac{\sin(\kappa d)}{\kappa d} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right)\qquad\left(\kappa = \frac{2\pi f}{c},\ \operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}\right).\tag{M-12}$$

**3. Minimal $2\times 2$ Hand Calculation**
With $d = 4\ \mathrm{cm}$ and $c = 343\ \mathrm{m/s}$, $f = 500\ \mathrm{Hz}$ gives $u = 2fd/c \approx 0.1166$ and $\gamma_{\mathrm{3D}} \approx +0.978$. At $f = 2000\ \mathrm{Hz}$, $u \approx 0.4665$ and $\gamma_{\mathrm{3D}} \approx +0.678$. At half-wavelength $f = 4287.5\ \mathrm{Hz}$, $u = 1.000$ and $\gamma_{\mathrm{3D}} = 0$. The 2-mic coherence matrix is $\boldsymbol{\Gamma}(f) = \begin{bmatrix}1 & \gamma_{\mathrm{3D}}(f)\\ \gamma_{\mathrm{3D}}(f) & 1\end{bmatrix}$.

<details>
<summary>Expand Complete Proof: Solid-Angle Integration and 2D Cylindrical Comparison</summary>

Align the polar $+z$ axis along the microphone pair. Independent plane waves eliminate cross-angle expectations, leaving the spherical average of $e^{\mathrm{j}\kappa d\cos\vartheta}$. Substituting $x = \cos\vartheta$ gives:

$$\gamma_{\mathrm{3D}}(f) = \frac{1}{4\pi}\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi e^{\mathrm{j}\kappa d\cos\vartheta}\sin\vartheta\,\mathrm{d}\vartheta = \frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}\kappa d x}\,\mathrm{d}x = \frac{\sin(\kappa d)}{\kappa d}.$$

In Python, `np.sinc(u)` already includes $\pi$, so pass `2*f*d/c` rather than `kappa*d`. If noise is confined to the horizontal plane, the integral becomes $J_0(\kappa d_\parallel)$ (Card [M-16](#card-m16)), crossing zero earlier at $\kappa d_\parallel \approx 2.4048$.

</details>

---

## 4. Rotations, Z-Domain Multirate, Convexity, Inference, and Spherical Harmonics

<a name="card-m13"></a>

### Card M-13: Four 3D Coordinate Frames, $\mathrm{SO}(3)$ Rotations, and Quaternion SLERP

**1. Geometric Intuition**
Planar array conventions, spherical harmonics, and AmbiX/SOFA libraries differ in azimuth origin and rotation direction, so they must be bridged through a shared Cartesian basis. Rigid 3D rotations form $\mathrm{SO}(3)$ ($\mathbf R^{-1} = \mathbf R^\top$, non-commutative). Euler angles lose a degree of freedom at pitch $\beta = \pm 90^\circ$ (gimbal lock). Unit quaternions and great-circle SLERP interpolation avoid singularities and interpolate at constant angular velocity.

**2. Canonical Equations**

$$\begin{aligned}
\alpha &= 90^\circ - \theta_{\mathrm{book}},\quad \vartheta = 90^\circ - \phi_{\mathrm{el}},\quad \phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}},\quad \vec p_{\mathrm{AmbiX}} = [y, -x, z]^\top,\\
\mathbf q &= \begin{bmatrix}\cos(\phi/2)\\ \sin(\phi/2)\vec k\end{bmatrix},\qquad
\mathbf R(\mathbf q) = \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\mathbf I_3 + 2\vec q_v\vec q_v^\top + 2q_w[\vec q_v]_\times \in \mathrm{SO}(3),\\
\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; t) &= \frac{\sin\bigl((1-t)\Omega\bigr)}{\sin\Omega}\mathbf q_0 + \frac{\sin(t\Omega)}{\sin\Omega}\mathbf q_1\qquad(\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0).
\end{aligned}\tag{M-13}$$

**3. Minimal Hand Calculation**
A $90^\circ$ yaw around $+z$ corresponds to $\mathbf q_1 = [\frac{\sqrt{2}}{2}, 0, 0, \frac{\sqrt{2}}{2}]^\top$, whose top-left $2\times 2$ rotation block is $\begin{bmatrix}0 & -1\\ 1 & 0\end{bmatrix}$. Interpolating from $\mathbf q_0 = [1, 0, 0, 0]^\top$ to $\mathbf q_1$ at $t = 0.5$ gives $\Omega = 45^\circ$, weight $\frac{\sin 22.5^\circ}{\sin 45^\circ} \approx 0.5412$, and midpoint $[\cos 22.5^\circ, 0, 0, \sin 22.5^\circ]^\top$ ($45^\circ$ yaw). Flip $\mathbf q_1 \leftarrow -\mathbf q_1$ whenever $\mathbf q_0^\top\mathbf q_1 < 0$ to follow the shortest arc.

![Figure 88: 3D spherical coordinate frames and rigid-body attitude preview](../figures_en/fig88_spherical_coords_so3.png)

*Figure 88: Textbook planar-array azimuth–elevation reference frame alongside 3D rigid-body attitude rotation for verifying axis signs and passive inverse transforms.*

<details>
<summary>Expand Complete Proof: Gimbal Lock, Sandwich Product to Rodrigues, and SLERP</summary>

1. **Gimbal Lock and Passive Inverse**: Setting $\beta = 90^\circ$ in $\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_x(\gamma)$ collapses yaw and roll into the single difference $(\alpha - \gamma)$, losing one axis. When a head-worn array rotates actively by $\mathbf R_{\mathrm{head}}$, stationary world sources transform passively into the head frame via $\mathbf R_{\mathrm{head}}^\top\vec v_{\mathrm{world}}$.

2. **Sandwich Product and Rodrigues Formula**: Embedding $\vec v$ as $\mathbf v = [0, \vec v^\top]^\top$ and expanding $\mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$ with the BAC-CAB identity $\vec q_v\times(\vec q_v\times\vec v) = (\vec q_v^\top\vec v)\vec q_v - \|\vec q_v\|_2^2\vec v$ cancels the scalar part and yields $\vec v' = \mathbf R(\mathbf q)\vec v$. Substituting half-angles recovers Rodrigues' formula $\vec v' = (\cos\phi)\vec v + (1-\cos\phi)(\vec k^\top\vec v)\vec k + (\sin\phi)(\vec k\times\vec v)$, and $(-\mathbf q)$ yields the identical rotation (double cover).

3. **SLERP Derivation**: Constructing orthonormal basis vector $\mathbf u_\perp = (\mathbf q_1 - \cos\Omega\,\mathbf q_0)/\sin\Omega$ in the 2D plane spanned by $\mathbf q_0, \mathbf q_1$ and rotating by $t\Omega$ gives $\cos(t\Omega)\mathbf q_0 + \sin(t\Omega)\mathbf u_\perp$, which simplifies via the sine difference identity to Eq. (M-13).

</details>

---

<a name="card-m14"></a>

### Card M-14: Z-Domain Stability, Bézout Coprime Inverse, Fractional Delay, and Polyphase Noble Identities

**1. Geometric Intuition**
Room impulse responses contain non-minimum-phase zeros outside the unit circle, making single-channel causal inversion unstable. The multichannel **Bézout identity** proves that coprime rooms sharing no common zeros admit exact finite-length FIR inverses (MINT). In subband AEC and PDM decimation, **polyphase decomposition with Noble identities** moves filtering to the low-rate branch, cutting computation by a factor of $D$ without loss.

**2. Canonical Equations**

$$\begin{aligned}
\sum_{m=1}^{M} H_m(z)\,G_m(z) &= 1\quad(\text{Bézout coprime inverse}),\\
h_{\mathrm{ideal}}[n] &= \operatorname{sinc}(n - \tau),\qquad
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm d}})\bigr\rvert = \sqrt{1 - 4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm d}/2)},\\
H(z) &= \sum_{p=0}^{D-1} z^{-p}E_p(z^D),\qquad
E(z^D)\to(\downarrow D) \equiv (\downarrow D)\to E(z).
\end{aligned}\tag{M-14}$$

**3. Minimal $2\times 2$ Hand Calculation**
Consider non-minimum-phase channels $H_1(z) = 1 - 2z^{-1}$ (zero $+2$) and $H_2(z) = 1 - 3z^{-1}$ (zero $+3$). Matching powers of $z^{-1}$ solves $g_1 + g_2 = 1$ and $2g_1 + 3g_2 = 0$, giving $G_1 = 3, G_2 = -2$. Changing $H_2$ to a near-common zero $1 - 2.01z^{-1}$ explodes weights to $G_1 = 201, G_2 = -200$, amplifying independent noise by $10\log_{10}(201^2 + 200^2) \approx +49.05\ \mathrm{dB}$. Two-point linear interpolation at $\alpha = 0.5$ has magnitude $\lvert\cos(\Omega_{\mathrm d}/2)\rvert$, dropping $-3\ \mathrm{dB}$ at $f_s/4$.

![Figure 130: STFT overlap-add (COLA) reconstruction and window mainlobe–sidelobe trade-off](../figures_en/fig130_stft_window_tradeoff.png)

*Figure 130: Constant overlap-add (COLA) perfect reconstruction across shifted STFT frames alongside the mainlobe resolution versus sidelobe leakage trade-off of standard windows.*

<details>
<summary>Expand Complete Proof: BIBO Unit-Circle Stability, Linear Roll-Off, and Noble Identity</summary>

1. **BIBO Stability and Coprime Inversion**: A causal pole $1/(1 - p z^{-1})$ has impulse response $p^n u[n]$, which is absolutely summable if and only if $\lvert p\rvert < 1$. Non-minimum-phase zeros outside the unit circle become unstable poles upon single-channel inversion. When $M$ FIR rooms share no common root, the Sylvester convolution matrix spans the target impulse, guaranteeing an exact FIR inverse (Miyoshi & Kaneda 1988).

2. **Linear Interpolation Roll-Off**: Multiplying $H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm d}}) = (1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm d}}$ by its conjugate yields $(1-\alpha)^2 + \alpha^2 + 2\alpha(1-\alpha)\cos\Omega_{\mathrm d} = 1 - 4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm d}/2)$. Wideband systems should use windowed $\operatorname{sinc}$ or Farrow fractional-delay filters instead.

3. **Noble Decimation Identity**: Because $E(z^D)$ has non-zero taps only at multiples of $D$, filtering before decimating produces $\sum_n e[n]x[(k-n)D]$, identical to decimating $x_\downarrow[k] = x[kD]$ before convolving with $e[n]$. Polyphase restructuring preserves the total transfer function, so insufficient stopband attenuation still causes aliasing.

</details>

---

<a name="card-m15"></a>

### Card M-15: Convex Optimization (KKT / SOCP / SDP LMI), MagLS, and MM / IRLS

**1. Geometric Intuition**
In convex optimization, every local minimum is global. Non-negativity constraints (NNLS) force each coordinate either to sit strictly positive with zero gradient or to hit the zero wall with non-negative uphill slope. Worst-case steering mismatch forms a second-order cone (SOCP), while quadratic power bounds convert via Schur complement into linear matrix inequalities (SDP LMI). Majorization-minimization (MM) places a tangent quadratic bowl above a difficult cost and jumps to the bowl bottom to guarantee monotonic descent.

**2. Canonical Equations**

$$\begin{aligned}
\vec q^\star &\ge \vec 0,\qquad \vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b) \ge \vec 0,\qquad q_i^\star g_i(\vec q^\star) = 0,\\
\vec x^H\mathbf A\vec x &\le t\ (\mathbf A \succ \mathbf 0)\;\Longleftrightarrow\;\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0,\qquad
\operatorname{prox}_{\tau\lvert\cdot\rvert}(z) = \frac{z}{\lvert z\rvert}\max(\lvert z\rvert - \tau, 0),\\
d_k^{(t)} &= m_k\frac{(\mathbf A\vec c^{(t)})_k}{\lvert(\mathbf A\vec c^{(t)})_k\rvert},\quad \vec c^{(t+1)} = \mathbf A^+\vec d^{(t)}\quad(\text{MagLS}),\\
\vec x^{(t+1)} &= \Bigl(\mathbf A^H\mathbf A + \lambda\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\Bigr)^{-1}\mathbf A^H\vec y,\qquad w_i^{(t)} = \frac{1}{\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}}\quad(\text{IRLS}).
\end{aligned}\tag{M-15}$$

**3. Minimal Hand Calculation**
For $\mathbf A = \operatorname{diag}(2, 4)$ and $\vec x = [1, 1]^\top$, $\vec x^H\mathbf A\vec x = 6$. The $3\times 3$ LMI matrix $\begin{bmatrix}0.5 & 0 & 1\\ 0 & 0.25 & 1\\ 1 & 1 & t\end{bmatrix}$ has minimum eigenvalue $0$ at $t = 6$, $+0.0408$ at $t = 7$ (feasible), and $-0.0567$ at $t = 5$ (infeasible). For 1D IRLS on $J(x) = \frac{1}{2}(x-2)^2 + \sqrt{x^2+1}$ from $x^{(0)} = 0$ ($J = 3.0$), solving $(1+1)x^{(1)} = 2$ gives $x^{(1)} = 1$, confirming $J(1) \approx 1.9142 \le Q(1\mid 0) = 2.0 \le J(0) = 3.0$.

<details>
<summary>Expand Complete Proof: NNLS KKT Sufficiency, MagLS Monotonicity, SDP Schur LMI, and IRLS Upper Bound</summary>

1. **NNLS KKT Sufficiency**: For any feasible $\vec q = \vec q^\star + \Delta\vec q \ge \vec 0$, expanding gives $f(\vec q) = f(\vec q^\star) + \vec g(\vec q^\star)^\top(\vec q - \vec q^\star) + \frac{1}{2}\|\mathbf P\Delta\vec q\|_2^2 \ge f(\vec q^\star)$ because $\vec g(\vec q^\star)^\top\vec q^\star = 0$ and $\vec g(\vec q^\star)^\top\vec q \ge 0$. Projected Gauss–Seidel monotonically decreases NNLS cost and converges to KKT points (DAMAS).

2. **MagLS Monotonicity**: Projecting $z_k = r_k e^{\mathrm{j}\alpha_k}$ onto the target magnitude torus $\lvert d_k\rvert = m_k$ minimizes $r_k^2 + m_k^2 - 2r_k m_k\cos(\alpha_k - \beta_k)$ by matching phase $\beta_k = \alpha_k$. Alternating phase alignment and linear least-squares fitting guarantees non-increasing magnitude error, though non-convexity permits local minima.

3. **SDP Schur LMI**: Congruence factorization $\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} = \begin{bmatrix}\mathbf I & \mathbf 0\\ \vec x^H\mathbf A & 1\end{bmatrix}\begin{bmatrix}\mathbf A^{-1} & \mathbf 0\\ \mathbf 0 & t - \vec x^H\mathbf A\vec x\end{bmatrix}\begin{bmatrix}\mathbf I & \mathbf A\vec x\\ \mathbf 0 & 1\end{bmatrix}$ preserves positive semidefiniteness; with $\mathbf A^{-1} \succ \mathbf 0$, the block matrix is PSD if and only if $t - \vec x^H\mathbf A\vec x \ge 0$.

4. **IRLS Square-Root Majorizer**: For $u, u^{(t)} > 0$, $\sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}} - \sqrt{u} = \frac{(\sqrt{u}-\sqrt{u^{(t)}})^2}{2\sqrt{u^{(t)}}} \ge 0$ gives an exact tangent quadratic upper bound. Substituting $u_i = \lvert x_i\rvert^2 + \delta^2$ and setting the Wirtinger gradient to zero produces Eq. (M-15), guaranteeing $J(\vec x^{(t+1)}) \le Q(\vec x^{(t+1)}\mid\vec x^{(t)}) \le J(\vec x^{(t)})$.

</details>

---

<a name="card-m16"></a>

### Card M-16: Cylindrical Bessel $J_0$, Helmholtz Equation, Rigid-Sphere Null Removal, and Spherical Harmonics

**1. Geometric Intuition**
Horizontal 2D diffuse noise replaces 3D $\operatorname{sinc}$ coherence with $J_0(\kappa d_\parallel)$. Spherical harmonics $Y_l^m$ serve as the Fourier series on the unit sphere. Open spherical arrays suffer radial standing-wave nulls at $j_l(\kappa R) = 0$. Mounting microphones on a rigid sphere forces zero normal velocity; combining incident and scattered waves collapses the numerator into a non-vanishing Wronskian, eliminating exact nulls at all positive frequencies.

**2. Canonical Equations**

$$\begin{aligned}
\gamma_{\mathrm{2D}}(f) &= J_0(\kappa d_\parallel),\qquad
e^{\mathrm{j}\kappa r\cos(\alpha-\alpha_s)} = \sum_{m=-\infty}^{\infty}\mathrm{j}^m J_m(\kappa r)e^{\mathrm{j}m(\alpha-\alpha_s)},\\
b_l^{\mathrm{rigid}}(\kappa R) &= \frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\qquad
\bigl\lvert b_l^{\mathrm{rigid}}(\kappa R)\bigr\rvert = \frac{4\pi}{(\kappa R)^2\,\bigl\lvert h_l^{(2)\prime}(\kappa R)\bigr\rvert} > 0\quad(e^{+\mathrm{j}\omega t}\text{ convention}),\\
\sum_{m=-l}^{l} Y_l^m(\Omega_1)\bigl(Y_l^m(\Omega_2)\bigr)^* &= \frac{2l+1}{4\pi}P_l(\vec u_1^\top\vec u_2),\qquad
e^{\mathrm{j}\kappa\vec u_s^\top\vec r} = \sum_{l=0}^{\infty}\sum_{m=-l}^{l} 4\pi\mathrm{j}^l j_l(\kappa r)Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*.
\end{aligned}\tag{M-16}$$

**3. Minimal Hand Calculation**
At the open-sphere zeroth-order null $\kappa R = \pi$, $j_0(\pi) = 0$ leaves an open sphere completely blind. On a rigid sphere, $j_0'(\pi) = -1/\pi$ and $y_0'(\pi) = -1/\pi^2$ give $\lvert h_0^{(2)\prime}(\pi)\rvert = \frac{1}{\pi}\sqrt{1 + 1/\pi^2}$, so Eq. (M-16) yields $\lvert b_0^{\mathrm{rigid}}(\pi)\rvert = \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.8116$, maintaining full sensitivity.

<details>
<summary>Expand Complete Proof: Wronskian Identity, Rigid-Sphere Null Removal, Addition Theorem, and AmbiX</summary>

1. **Wronskian and Null Removal**: Separating $(\nabla^2 + \kappa^2)p = 0$ in spherical coordinates yields $(x^2 f')' + [x^2 - l(l+1)]f = 0$. Cross-multiplying equations for $j_l$ and $y_l$ proves $\frac{\mathrm d}{\mathrm d x}\bigl(x^2 W\{j_l, y_l\}(x)\bigr) = 0$; large-argument asymptotics fix the constant at $1$, giving $W\{j_l, y_l\}(x) = 1/x^2$. Under $e^{+\mathrm{j}\omega t}$, outgoing scattering uses $h_l^{(2)} = j_l - \mathrm{j}y_l$. Enforcing $R_l'(\kappa R) = 0$ solves $c_l = -j_l'/h_l^{(2)\prime}$, collapsing total pressure to $-\mathrm{j}W\{j_l, y_l\}/h_l^{(2)\prime}$ as in Eq. (M-16). Because simultaneous $j_l'(x_0) = y_l'(x_0) = 0$ would contradict $W = 1/x_0^2 > 0$, no positive-frequency null exists.

2. **Addition Theorem and AmbiX**: Summing $m \in \{-1, 0, +1\}$ for $l = 1$ yields $\frac{3}{4\pi}\vec u_1^\top\vec u_2 = \frac{3}{4\pi}P_1(\vec u_1^\top\vec u_2)$, making axisymmetric modal beams rotation-invariant. AmbiX ($\mathrm{ACN} = l^2 + l + m$) omits Condon–Shortley phase $(-1)^m$ and uses the listener frame $\vec u_{\mathrm{AmbiX}}$; N3D scales SN3D by $\sqrt{2l+1}$ and orthonormal harmonics by $\sqrt{4\pi}$.

3. **Gauss–Legendre Quadrature**: Using the $Q$ roots of $P_Q(x)$ as nodes integrates polynomials up to degree $2Q - 1$ exactly: writing $f = q P_Q + r$ ($\deg q, \deg r \le Q - 1$) eliminates $\int_{-1}^1 q P_Q\,\mathrm{d}x = 0$ by orthogonality and $P_Q(x_q) = 0$ at nodes, leaving exact integration of $r$.

</details>

---

<a name="card-m17"></a>

### Card M-17: EM / ELBO, Itakura–Saito Divergence, Non-Gaussian Priors, PF/PHD, and Hungarian Assignment

**1. Geometric Intuition**
EM is the mirror dual of MM: it constructs a tangent lower bound (ELBO) below the latent-variable log-likelihood so every step climbs monotonically. Itakura–Saito (IS) divergence is scale-invariant and penalizes underestimation steeply, matching zero-mean complex Gaussian spectral likelihood and protecting weak high-frequency consonants. Heavy-tailed super-Gaussian speech priors break Gaussian rotation ambiguity, while Hungarian assignment resolves permutation matching globally without greedy traps.

**2. Canonical Equations**

$$\begin{aligned}
\ln p(\vec x; \theta) &\ge \mathcal F(q, \theta) = \ln p(\vec x; \theta) - D_{\mathrm{KL}}\bigl(q(z)\,\|\,p(z\mid\vec x; \theta)\bigr),\\
D_{\mathrm{IS}}(v \| \hat v) &= \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1,\qquad
\mathbf H \leftarrow \mathbf H \odot \left(\frac{\mathbf W^\top(\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V)}{\mathbf W^\top\hat{\mathbf V}^{\odot(-1)}}\right)^{\odot(1/2)},\\
\operatorname{wrap}_{180}(\Delta\theta) &= \bigl((\Delta\theta + 180^\circ)\bmod 360^\circ\bigr) - 180^\circ,\qquad
N_{\mathrm{eff}} = \frac{1}{\sum_{i=1}^{N_p}(w_t^{(i)})^2},\\
\min_{\pi\in\mathcal S_K}\sum_{i=1}^K C_{i,\pi(i)} &= \max_{u_i + v_j \le C_{ij}}\left(\sum_{i=1}^K u_i + \sum_{j=1}^K v_j\right).
\end{aligned}\tag{M-17}$$

**3. Minimal Hand Calculation**
For IS-NMF with $\mathbf V = [4, 1]^\top$, $\mathbf W = \begin{bmatrix}1 & 2\\ 2 & 1\end{bmatrix}$, and $\mathbf H^{(0)} = [1, 1]^\top$, $\hat{\mathbf V}^{(0)} = [3, 3]^\top$ has $D_{\mathrm{IS}}^{(0)} \approx 0.4776$. One update yields $\mathbf H^{(1)} = [\sqrt{2/3}, 1]^\top$ and drops divergence to $0.4173$. For cost $\mathbf C = \begin{bmatrix}2 & 4 & 7\\ 3 & 9 & 8\\ 8 & 4 & 5\end{bmatrix}$, greedy selection picks $2+4+8 = 14$. Hungarian dual potentials $\vec u = [4, 5, 4]^\top$ and $\vec v = [-2, 0, 1]^\top$ certify optimal matching $(1\mapsto 2, 2\mapsto 1, 3\mapsto 3)$ with cost $12$ and zero duality gap.

<details>
<summary>Expand Complete Proof: IS-NMF Auxiliary Update, Non-Gaussian Models, and Hungarian $O(K^3)$ Termination</summary>

1. **IS-NMF Multiplicative Update**: Define normalized shares $\alpha_{fkt} = W_{fk}H_{kt}^{(r)}/\hat v_{ft}^{(r)}$. Applying Jensen's inequality to convex $1/\hat v_{ft}$ gives $\frac{1}{\hat v_{ft}} \le \sum_k \frac{W_{fk}(H_{kt}^{(r)})^2}{(\hat v_{ft}^{(r)})^2 H_{kt}}$. Linearizing concave $\ln\hat v_{ft}$ gives $\sum_k \frac{W_{fk}}{\hat v_{ft}^{(r)}}H_{kt} + \text{const}$. Minimizing the decoupled surrogate $c_1/H_{kt} + c_2 H_{kt}$ yields $H_{kt}^{(r+1)} = \sqrt{c_1/c_2}$, matching Eq. (M-17) (Févotte & Idier 2011).

2. **Non-Gaussian Priors and PHD**: Spherical Laplace priors $p(\vec s) \propto \exp(-\|\vec s\|_2/\sigma)$ couple frequencies in AuxIVA to prevent permutation mismatch. Complex angular central Gaussian (cACG) distributions $p(\tilde{\vec z}; \mathbf B) \propto (\det\mathbf B)^{-1}(\tilde{\vec z}^H\mathbf B^{-1}\tilde{\vec z})^{-M}$ model normalized directional fingerprints for GSS. Markov stationary distributions obey $\vec\pi_\infty^\top\mathbf P = \vec\pi_\infty^\top$, while PHD intensity integrates over region $A$ to expected target count $\mathbb{E}[\lvert X_t \cap A\rvert]$.

3. **Hungarian Strong Duality**: For feasible dual potentials $u_i + v_j \le C_{ij}$, every assignment satisfies $\sum_i C_{i,\pi(i)} = \sum_i u_i + \sum_j v_j + \sum_i \tilde C_{i,\pi(i)} \ge \sum_i u_i + \sum_j v_j$. Selecting $K$ independent zero-reduced-cost edges certifies global optimality. Shifting potentials by uncovered minimum $\delta > 0$ expands the zero-edge graph in at most $K$ phases, terminating in $O(K^3)$ operations.

</details>

---

<a name="card-m18"></a>

### Card M-18: Statistical Gating ($\chi^2$ / Wilson / Bonferroni) and Distributed Spectral Radius

**1. Geometric Intuition**
Tracking and acceptance testing require uncertainty bounds rather than point estimates. Whitened Kalman innovation energy follows a $\chi^2_m$ distribution for outlier gating. Zero-failure acceptance needs an exact binomial upper bound because Wald intervals collapse to zero width. Multi-metric evaluation uses Bonferroni correction to bound family-wise false positives. In distributed microphone arrays, iterative updates converge if and only if the iteration matrix spectral radius satisfies $\rho(\mathbf M) < 1$.

**2. Canonical Equations**

$$\begin{aligned}
d_t^2 &= \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t \sim \chi^2_m,\qquad
p_U(k=0) = 1 - \alpha^{1/n},\qquad
P\!\left(\bigcup_{i=1}^K E_i\right) \le \sum_{i=1}^K P(E_i),\\
p_{\mathrm{Wilson}} &= \frac{1}{1 + z^2/n}\left(\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}\right),\qquad
\rho(\mathbf M) \triangleq \max_i\lvert\lambda_i(\mathbf M)\rvert < 1.
\end{aligned}\tag{M-18}$$

**3. Minimal Hand Calculation**
To guarantee failure rate below $1\%$ at $95\%$ confidence ($\alpha = 0.05$) with zero failures, $n = 298$ gives $p_U = 1.00024\%$ (still above $1\%$), so at least $n = 299$ passes are required ($p_U = 0.99691\%$). The $95\%$ $\chi^2_m$ gates are $3.84$ ($m=1$), $5.99$ ($m=2$), and $7.81$ ($m=3$). If synchronous iteration $\mathbf M_{\mathrm J}$ has eigenvalues $\{-1.2, 0.6, 0.6\}$ ($\rho = 1.2$, divergent), half-damping $0.5\mathbf I + 0.5\mathbf M_{\mathrm J}$ shifts eigenvalues to $\{-0.1, 0.8, 0.8\}$ ($\rho = 0.8 < 1$, convergent).

<details>
<summary>Expand Complete Proof: $\chi^2$ Whitening, Wilson Quadratic Root, and Spanning-Tree Acyclicity</summary>

1. **Mahalanobis $\chi^2_m$ Gate**: Whitening innovation via $\tilde{\vec\nu}_t = \mathbf S_t^{-1/2}\vec\nu_t \sim \mathcal N(\vec 0, \mathbf I_m)$ makes $d_t^2 = \sum_{i=1}^m \tilde\nu_{t,i}^2 \sim \chi^2_m$. Even under an exact model, a $95\%$ gate still rejects roughly $5\%$ of valid measurements.

2. **Binomial Bound and Wilson Interval**: Solving $(1 - p_U)^n = \alpha$ gives $p_U = 1 - \alpha^{1/n}$. Retaining unknown variance $p(1-p)/n$ in $(\hat p - p)^2 = z^2 p(1-p)/n$ forms $(1 + z^2/n)p^2 - (2\hat p + z^2/n)p + \hat p^2 = 0$, whose roots give Eq. (M-18).

3. **Spanning Trees and Spectral Radius**: Pruning a $U$-node connected graph to a $(U-1)$-edge spanning tree gives unique paths between nodes, preventing feedback loops in subtree aggregation (TI-DANSE). Error recursion $\vec e^{(t+1)} = \mathbf M\vec e^{(t)}$ vanishes for arbitrary initial states if and only if $\rho(\mathbf M) < 1$.

</details>

---

## Primary References

- Wirtinger, W. (1927), *Zur formalen Theorie der Funktionen von mehr komplexen Veränderlichen*, *Mathematische Annalen* 97, 357–375; Brandwood, D. H. (1983), *A Complex Gradient Operator and Its Application in Adaptive Array Theory*, *IEE Proc. F* 130(1), 11–16.
- Horn, R. A. & Johnson, C. R. (2012), *Matrix Analysis* (2nd ed.), Cambridge University Press; Golub, G. H. & Van Loan, C. F. (2013), *Matrix Computations* (4th ed.), Johns Hopkins University Press.
- Schreier, P. J. & Scharf, L. L. (2010), *Statistical Signal Processing of Complex-Valued Data*, Cambridge University Press; Kay, S. M. (1993), *Fundamentals of Statistical Signal Processing: Estimation Theory*, Prentice Hall.
- Bucy, R. S. & Joseph, P. D. (1968), *Filtering for Stochastic Processes with Applications to Guidance*, Wiley; Miyoshi, M. & Kaneda, Y. (1988), *Inverse Filtering of Room Acoustics*, *IEEE TASSP* 36(2), 145–152.
- Févotte, C. & Idier, J. (2011), *Algorithms for Nonnegative Matrix Factorization with the $\beta$-Divergence*, *Neural Computation* 23(9), 2421–2456; Yu, Y., Wang, T. & Samworth, R. J. (2015), *A Useful Variant of the Davis–Kahan Theorem for Statisticians*, *Biometrika* 102(2), 315–323.
- Rafaely, B. (2019), *Fundamentals of Spherical Array Processing* (2nd ed.), Springer; Zotter, F. & Frank, M. (2019), *Ambisonics*, Springer.
