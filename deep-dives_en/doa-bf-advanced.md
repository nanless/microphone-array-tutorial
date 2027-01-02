🌐 [简体中文](../deep-dives/doa-bf-advanced.md) ｜ **English**

> **Layer 2 Advanced Deep Dive** | [Deep-Dives Overview](README.md) | [Unified Mathematical Toolbox](math-toolbox.md)

---

# Advanced Coarrays, Wideband/Sparse DOA, CRLB, and Robust Beamforming

This handbook collects the advanced derivations supporting Chapters 3, 4, and 5. It covers nested and coprime difference coarrays, wideband subspace focusing (CSSM, RSS, WAVES, and TOPS) plus direct-path screening, sparse and gridless localization (SBL, FRIDA, and ANM) with neural SELD evolution, narrowband ULA and wideband Knapp–Carter Cramér–Rao lower bounds (CRLB), and robust beamforming via Cox KKT duality, worst-case norm-ball SOCP/RCB, and frequency-invariant beamforming (FIB). Supporting lemmas appear in the [Unified Mathematical Toolbox](math-toolbox.md).

---

## 1. Sparse Arrays and Nested/Coprime Difference Coarrays

<a name="sec-1-1"></a>

### 1.1 Closed-Form Sparse Constructions and Degrees of Freedom

On a half-wavelength grid $d_0 = \lambda/2$, spatial covariance entries $R_{ij} = \mathbb{E}[X_i X_j^*]$ for uncorrelated far-field sources depend only on pairwise differences $p_i - p_j$. Collecting unique lags yields the **difference coarray**. If a hole-free central segment spans $[-L, L]$ ($2L+1$ lags), spatial smoothing builds an $(L+1)\times(L+1)$ positive-semidefinite virtual covariance capable of resolving up to $L$ uncorrelated sources.

Unlike minimum-redundancy arrays (MRA, [Moffet, 1968](https://doi.org/10.1109/TAP.1968.1139138)), which require combinatorial search, two-level nested arrays ([Pal & Vaidyanathan, 2010](https://doi.org/10.1109/TSP.2010.2049264)) and coprime arrays ([Vaidyanathan & Pal, 2011](https://doi.org/10.1109/TSP.2010.2089682)) have closed-form constructions (with $N_1, N_2 \ge 1$ for nested subarrays and coprime integers $\gcd(M_1, M_2)=1, 1 < M_1 < M_2$):

$$\begin{aligned}
\text{Two-level nested:}\quad & S_1=\{0,\dots,N_1-1\},\quad S_2=\{m(N_1+1)-1\}_{m=1}^{N_2},\\
& M=N_1+N_2,\qquad L=N_2(N_1+1)-1,\\
\text{Prototype coprime:}\quad & S_p=\{mM_2\}_{m=0}^{M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\quad M=M_1+M_2-1,\quad L_p=M_1+M_2-1,\\
\text{Extended coprime:}\quad & S_e=\{mM_2\}_{m=0}^{2M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\quad M_e=2M_1+M_2-1,\quad L_e=M_1M_2+M_1-1.
\end{aligned}\tag{B-1}$$

**Why nested arrays reach $O(M^2)$ contiguous lags**: Differences between coarse outer ticks $m(N_1+1)-1 \in S_2$ and fine inner ticks $r \in S_1$ fill every residue $\{1,\dots,N_1\}$ modulo $N_1+1$, while outer-outer differences fill every multiple of $N_1+1$. Setting $N_1 = N_2 = M/2$ achieves $L = M^2/4 + M/2 - 1$ (for $M=6$, $\{0,1,2,3,7,11\}$ yields $L=11$ and a $12\times 12$ virtual array).

**First hole in prototype coprime arrays**: By Bézout's identity, unbounded differences $nM_1 - mM_2$ generate all integers. Within $0 \le m < M_1$ and $0 \le n < M_2$, forming $M_1 + M_2$ forces $(n-1)M_1 = (m+1)M_2$, whose smallest coprime solution $n = M_2 + 1$ exceeds the subarray length. Thus holes appear at $\pm(M_1 + M_2)$ (for $(3,4)$, $\{0,3,4,6,8,9\}$ has holes at $\pm 7$). Doubling the first subarray to $2M_1$ sensors fills the gap ($16 - 9 = 7$) and extends the hole-free segment to $L_e = M_1M_2 + M_1 - 1$.

<a name="sec-1-2"></a>

### 1.2 Khatri–Rao Coarray Model and 3-Mic to 4-Mic Hand Calculation

For $K$ uncorrelated sources with powers $P_k > 0$ and white noise $\sigma_v^2$, column-major vectorization ([Math Card M-07](math-toolbox.md#card-m07)) gives the virtual coarray observation model and lag averaging:

$$\operatorname{vec}(\mathbf R_{xx}) = (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M),\qquad
\hat r[\ell] = \frac{1}{N_\ell}\sum_{(i,j):\,p_i - p_j = \ell}\hat R_{ij}.\tag{B-2}$$

**Hand calculation ($M=3$ sparse array $\{0, 1, 3\}$ resolving $K=3 > M-1=2$ sources)**:
Take two unit-power uncorrelated sources at $\theta_1=0^\circ$ ($\vec a_1=[1,1,1]^\top$) and $\theta_2=+30^\circ$ ($\vec a_2=[1,\mathrm{j},-\mathrm{j}]^\top$) with $\sigma_v^2=0.1$. The physical covariance is:

$$\mathbf R_{xx} = \begin{bmatrix}2.1 & 1-\mathrm{j} & 1+\mathrm{j}\\ 1+\mathrm{j} & 2.1 & 0\\ 1-\mathrm{j} & 0 & 2.1\end{bmatrix}.$$

Indexing strictly by row position minus column position ($\ell = p_i - p_j$, so $\ell=+1$ reads $R_{10}$) yields $r[0]=2.1, r[1]=1+\mathrm{j}, r[2]=0, r[3]=1-\mathrm{j}$, forming the $4\times 4$ virtual Toeplitz matrix $T_{\alpha\beta} = r[\alpha-\beta] = \vec v_1\vec v_1^H + \vec v_2\vec v_2^H + 0.1\mathbf I_4$. Adding a third uncorrelated source at $\theta_3=-30^\circ$ ($\vec a_3=[1,-\mathrm{j},\mathrm{j}]^\top$) exhausts the $3\times 3$ physical noise subspace, yet the $4\times 4$ virtual matrix ($r[0]=3.1, r[\pm 1]=1, r[\pm 2]=-1, r[\pm 3]=1$) cleanly separates three signal eigenvalues $4.1$ from noise eigenvalue $0.1$ (eigenvector $[1,-1,1,-1]^\top$).

<a name="sec-1-3"></a>

### 1.3 Coarray Spatial Smoothing vs Harmonic Nested Subarrays

Direct sample-lag Toeplitz matrices need not be positive semidefinite, and single-snapshot outer products $\vec z\vec z^H$ collapse to rank 1. **Coarray spatial smoothing** ([Pal & Vaidyanathan, 2010](https://doi.org/10.1109/TSP.2010.2049264)) averages outer products of the $L+1$ columns of $\mathbf T$, restoring both signal rank and Hermitian positive semidefiniteness:

$$\mathbf R_{\mathrm{ss}} = \frac{1}{L+1}\sum_{q=0}^{L}\vec t_q\vec t_q^H = \frac{1}{L+1}\mathbf T\mathbf T^H \succeq \mathbf 0.$$

**Boundaries**: Strong coherent room reflections violate the equal-lag assumption in Eq. (B-2). Also distinguish narrowband Pal–Vaidyanathan coarrays from wideband **harmonic nested subarrays** (octave-spaced subarrays sharing center sensors, such as $d=2,4,8\ \mathrm{cm}$ with 9 physical mics to preserve beamwidth across octaves).

---

## 2. Wideband Subspace Focusing (CSSM / RSS / WAVES / TOPS) and Direct-Path Screening

<a name="sec-2-1"></a>

### 2.1 CSSM Focusing and RSS Unitary Procrustes Proof

Speech spans several kilohertz, so steering vectors vary across frequency bins $f_j$. **Coherent Signal-Subspace Method (CSSM)** ([Wang & Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667)) aligns manifolds via focusing matrices $\mathbf T_j\mathbf A_j \approx \mathbf A_0$ before averaging covariances across $J$ bins:

$$\mathbf R_{xx,f} = \frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H = \frac{1}{J}\sum_{j=1}^J \widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H + \frac{1}{J}\sum_{j=1}^J \sigma_j^2\mathbf T_j\mathbf T_j^H.\tag{B-3}$$

Non-unitary focusing ($\mathbf T_j\mathbf T_j^H \neq \mathbf I_M$) colors isotropic white noise. For example, taking $\mathbf T_1 = \mathbf I_2$ and $\mathbf T_2 = \begin{bmatrix}2&-1\\-1&2\end{bmatrix}$ amplifies the orthogonal noise axis to power $5$ (above target power $3$), causing standard eigendecomposition to pick the noise axis as the dominant source.

**RSS Unitary Focusing Proof** ([Hung & Kaveh, 1988](https://doi.org/10.1109/29.1655)): Minimizing $\|\mathbf A_0 - \mathbf T_j\mathbf A_j\|_F^2$ under $\mathbf T_j\mathbf T_j^H = \mathbf I_M$ eliminates $\|\mathbf T_j\mathbf A_j\|_F^2 = \|\mathbf A_j\|_F^2$ and reduces to maximizing $\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H)$. With SVD $\mathbf A(f_j)\mathbf A^H(f_0) = \mathbf U\boldsymbol\Sigma\mathbf V^H$ and unitary $\mathbf Z = \mathbf V^H\mathbf T_j\mathbf U$ ($\operatorname{Re}(Z_{ii}) \le 1$):

$$\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf U\boldsymbol\Sigma\mathbf V^H) = \sum_{i=1}^M \sigma_i\operatorname{Re}(Z_{ii}) \le \sum_{i=1}^M \sigma_i.$$

Equality holds at $\mathbf Z = \mathbf I_M$, giving $\mathbf T_j = \mathbf V\mathbf U^H$ (note the order $\mathbf V\mathbf U^H$). Unitary focusing preserves white noise while using frequency-dependent multipath phase shifts $e^{-\mathrm{j}2\pi f_j\Delta\tau}$ to restore coherent source rank.

<a name="sec-2-2"></a>

### 2.2 WAVES and Initial-Free TOPS Orthogonality Test

**WAVES** ([Di Claudio & Parisi, 2001](https://doi.org/10.1109/78.950774)) concatenates SNR-weighted focused signal subspaces across bins before a joint SVD.

**TOPS (Test of Orthogonality of Projected Subspaces)** ([Yoon, Kaplan & McClellan, 2006](https://doi.org/10.1109/TSP.2006.872581)) avoids preliminary coarse DOA focusing. Using diagonal phase shift $\boldsymbol\Phi(\Delta f_j, \theta) = \operatorname{diag}\bigl(e^{-\mathrm{j}2\pi(f_j-f_0)\tau_{m1}(\theta)}\bigr)$, project the reference signal subspace $\mathbf E_s(f_0)$ to each bin as $\mathbf U_j(\theta) = \boldsymbol\Phi(\Delta f_j, \theta)\mathbf E_s(f_0)$ and stack the $K\times(J-1)(M-K)$ orthogonality test matrix:

$$\mathbf D(\theta) = \Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\;\ldots,\;\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\qquad P_{\mathrm{TOPS}}(\theta) = \frac{1}{\sigma_{\min}(\mathbf D(\theta))}.\tag{B-4}$$

**Rank-drop proof**: Because $\mathbf E_s(f_0) = \mathbf A(f_0)\mathbf T$, the frequency-independent vector $\vec v_k = \mathbf T^{-1}\vec e_k$ satisfies $\mathbf E_s(f_0)\vec v_k = \vec a(f_0, \theta_k)$. Multiplying by $\boldsymbol\Phi(\Delta f_j, \theta_k)$ yields $\mathbf U_j(\theta_k)\vec v_k = \vec a(f_j, \theta_k) \perp \mathbf E_n(f_j)$ for all $j$, so $\vec v_k^H\mathbf D(\theta_k) = \vec 0^\top$ and $\sigma_{\min}(\mathbf D(\theta_k)) = 0$. Full row rank requires $(J-1)(M-K) \ge K$, and spacing must stay below half-wavelength at the highest active bin to avoid $2\pi$ aliasing.

<a name="sec-2-3"></a>

### 2.3 Direct-Path Screening in Reverberation: DPD, DP-RTF, and Blind $\mathrm{CDR}_{\mathrm{nodir}}$

Single-bin rank 1 does not prove direct-path dominance because a direct wave plus one coherent reflection still forms a rank-1 outer product. Three reverberation-robust screens are widely used:

1. **Direct-Path Dominance (DPD)** ([Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846); fast variant [Rafaely & Alhaiany, 2018](https://doi.org/10.1016/j.sigpro.2017.08.010)): Smooth spherical-harmonic covariances over local time-frequency patches and select bins with high top-two singular-value ratios.
2. **Direct-Path Relative Transfer Function (DP-RTF)** ([Li et al., 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)): Using cross-frame CTF commutativity $(a*y)_p = (b*x)_p$ eliminates unknown source $s_p$; for two taps ($Q=2$), $y_p = [x_p, x_{p-1}, y_{p-1}]\vec g$ yields direct ratio $g_0 = b_0/a_0$.
3. **Direction-Independent Coherent-to-Diffuse Ratio ($\mathrm{CDR}_{\mathrm{nodir}}$)** ([Schwarz & Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)): For known real diffuse coherence $\Gamma_n(f) = \operatorname{sinc}(2fd/c)$ and unknown unit-modulus direct coherence $\Gamma_s = e^{\mathrm{j}\phi_s}$, substituting $\Gamma_s = \Gamma_x + u(\Gamma_x - \Gamma_n)$ ($u = 1/\gamma$) into $\lvert\Gamma_s\rvert^2 = 1$ eliminates $\phi_s$ and solves a quadratic for $u$:

$$\begin{aligned}
a&=\lvert\Gamma_x-\Gamma_n\rvert^2,\qquad b=\lvert\Gamma_x\rvert^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad c_0=\lvert\Gamma_x\rvert^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-\lvert\Gamma_x\rvert^2}\qquad\bigl(\lvert\Gamma_n\rvert < 1-\varepsilon_{\mathrm{cdr}}\bigr).
\end{aligned}\tag{B-5}$$

Rational check: $\Gamma_n = 1/2, \Gamma_s = \mathrm{j}, \gamma = 2$ gives $\Gamma_x = \frac{1}{6} + \frac{2}{3}\mathrm{j}$, from which Eq. (B-5) recovers $\widehat{\mathrm{CDR}}_{\mathrm{nodir}} = 2$ and reliability weight $w_{\mathrm{CDR}} = \hat\gamma/(\hat\gamma+1) = 2/3$.

---

## 3. Sparse Recovery, Gridless Methods (ANM / FRIDA), and Neural SELD

<a name="sec-3-1"></a>

### 3.1 Overcomplete Dictionaries and Sparse Bayesian Learning (SBL)

On a dense steering dictionary $\boldsymbol\Phi = [\vec a(\theta_1),\dots,\vec a(\theta_{N_g})]$, complex LASSO minimizes $\frac{1}{2}\|\vec y - \boldsymbol\Phi\vec s\|_2^2 + \mu\|\vec s\|_1$ via ISTA soft thresholding ([Math Card M-15](math-toolbox.md#card-m15)). [L1-SVD (Malioutov et al., 2005)](https://doi.org/10.1109/TSP.2005.850882) compresses multiple snapshots with SVD and applies joint row-sparse $\ell_{2,1}$ regularization, while greedy OMP selects atoms sequentially without backtracking.

**Sparse Bayesian Learning (SBL)** ([Gerstoft et al., 2016](https://doi.org/10.1109/LSP.2016.2598550)) assigns each grid point an independent prior variance $\gamma_g \ge 0$, forming marginal covariance $\boldsymbol\Sigma_x = \sigma^2\mathbf I_M + \sum_g\gamma_g\vec a_g\vec a_g^H$. Differentiating $\mathcal L(\boldsymbol\gamma) = -\ln\det\boldsymbol\Sigma_x - \operatorname{tr}(\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx})$ yields the $\mu$-free SBL1 fixed-point update:

$$\gamma_g^{\mathrm{new}} = \gamma_g\left[\frac{\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\|_2^2 / L}{\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g}\right]^{1/2}.\tag{B-6}$$

**Off-grid mismatch**: On an 8-mic half-wavelength ULA with a $5^\circ$ dictionary, an on-grid source at $10.0^\circ$ recovers cleanly (weight $0.98$, relative residual $0.020$). Shifting the source to $12.5^\circ$ splits energy between $10^\circ$ ($49.1\%$) and $15^\circ$ ($50.9\%$), leaks spurious sidelobes at $-5^\circ$ and $+30^\circ$, and raises residual error by $1.75\times$.

<a name="sec-3-2"></a>

### 3.2 Gridless Continuous Recovery: FRIDA and Atomic Norm Minimization (ANM)

- **FRIDA** ([Pan et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952744); [extended draft](https://dokmanic.ece.illinois.edu/assets/pdf/Pan2016tv.pdf)): Maps arbitrary planar array covariances onto uniform complex exponentials via Bessel expansion and solves continuous azimuths using annihilating filters.
- **Atomic Norm Minimization (ANM)** ([Tang et al., 2013](https://doi.org/10.1109/TIT.2013.2277451); [Yang & Xie, 2015](https://doi.org/10.1109/TSP.2015.2420541)): Defines $\|\vec x\|_{\mathcal A} = \inf\{\sum_k\lvert c_k\rvert: \vec x = \sum_k c_k\vec a(\theta_k)\}$ over the continuum of steering vectors. For a full half-wavelength ULA ($d < \lambda/2$ requires [band-limited constraints](https://arxiv.org/abs/1605.02431)), Carathéodory–Vandermonde decomposition and the Schur-complement LMI ([Math Card M-15](math-toolbox.md#card-m15)) convert ANM into a finite-dimensional SDP:

$$\min_{t\ge 0,\,\vec u,\,\vec x\in\mathbb C^M}\; \frac{\mu}{2}\!\left(t + \frac{1}{M}\operatorname{tr}\bigl(\mathcal T(\vec u)\bigr)\right) + \frac{1}{2}\|\vec y - \vec x\|_2^2,\qquad \text{s.t.}\;\begin{bmatrix}\mathcal T(\vec u) & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0.\tag{B-7}$$

Continuous DOAs are extracted from the optimal Hermitian Toeplitz matrix $\mathcal T(\vec u^*)$ via Vandermonde decomposition or root-MUSIC. Sufficient minimum separation bounds are $\Delta u_{\min} \ge 4/(M-1)$ for $f_c \ge 128$ ([Candès & Fernandez-Granda, 2014](https://doi.org/10.1002/cpa.21455)) and $2.52/(M-1)$ for $f_c \ge 1000$ ([Fernandez-Granda, 2016](https://doi.org/10.1093/imaiai/iaw005)).

<a name="sec-3-3"></a>

### 3.3 Neural SELD Milestones and DCASE 2023–2026 Output Contracts

| Model Family | Input Representation | Backbone and Output Form | Key Deployment Boundary |
|---|---|---|---|
| **SELDnet** ([Adavanne et al., 2019](https://doi.org/10.1109/JSTSP.2018.2885636)) | Multichannel mag/phase or FOA intensity | Dual-branch CRNN (SED + Cartesian DOA) | Cannot separate overlapping same-class events |
| **SALSA / SALSA-Lite** ([Nguyen et al., 2022a](https://doi.org/10.1109/TASLP.2022.3173054); [2022b](https://doi.org/10.1109/ICASSP43922.2022.9746132)) | Log-linear spectra + principal eigenvector / normalized IPD | Pixel-aligned spatial-spectral tensor for CNN/Conformer | Requires cutoff above spatial aliasing limit |
| **CST-former** ([Shul & Choi, 2024](https://doi.org/10.1109/ICASSP48485.2024.10447181)) | FOA intensity or SALSA-Lite | Channel-frequency-time decoupled Transformer | Strong in overlap, higher compute than CRNN |
| **Cross3D / Neural-SRP** ([Díaz-Guerra et al., 2021](https://doi.org/10.1109/TASLP.2020.3040031); [Grinstein et al., 2024](https://doi.org/10.1109/OJSP.2023.3340057)) | 3D SRP maps or pairwise neural scores | Causal 3D CNN or geometry-agnostic Neural-SRP | Cross-array generalization still requires calibration |
| **icoDOA / IPDnet** ([Díaz-Guerra et al., 2023](https://doi.org/10.1109/TASLP.2022.3224282); [Wang et al., 2024](https://doi.org/10.1109/TASLP.2024.3507560)) | Icosahedral SRP / complex STFT | Spherical CNN soft-argmax / direct-path IPD | Verify pair ordering and finite symmetry group |
| **ACCDOA / mACCDOA** ([Shimada et al., 2021](https://doi.org/10.1109/ICASSP39728.2021.9413609); [2022](https://doi.org/10.1109/ICASSP43922.2022.9746384)) | FOA intensity or SALSA-Lite | Activity-coupled DOA vector (multi-track ADPIT) | Vector norm is not physical distance or calibrated probability |

**DCASE Task 3 contract evolution**:

| Edition | Primary Task Scope | Output Contract Note |
|---|---|---|
| [2023 (STARSS23)](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) | Direction-only SELD in real spatial sound scenes | Predicts active event classes and unit Cartesian DOA vectors |
| [2024](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) | Audio and audiovisual SELD with distance | Adds metric source distance estimation alongside DOA |
| [2025](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content) | Stereo SELD in regular video content | Third output component represents metric distance rather than vertical cosine $z$ |
| [2026](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) | Semantic acoustic imaging from 4-channel input | Predicts dense spatial energy masks (e.g., [SAID, 2026 preprint](https://arxiv.org/html/2609.31492v1)) |

---

## 4. Narrowband ULA and Wideband Knapp–Carter CRLB Proofs

<a name="sec-4-1"></a>

### 4.1 Narrowband ULA Deterministic Single-Source CRLB

Consider an $M$-sensor ULA with spacing $d$, $L_{\mathrm{snap}}$ independent snapshots, unknown deterministic source amplitudes $s_\ell = s_{R,\ell} + \mathrm{j}s_{I,\ell}$, and white noise $\mathcal{CN}(\vec 0, \sigma^2\mathbf I_M)$ ([Stoica & Nehorai, 1989](https://doi.org/10.1109/29.17564)), with $\mathrm{SNR} = \frac{1}{L_{\mathrm{snap}}\sigma^2}\sum_\ell\lvert s_\ell\rvert^2$.

For a single snapshot with real parameters $[\theta, s_R, s_I]^\top$, mean derivatives are $\vec g_\theta = s\vec a'$, $\vec g_R = \vec a$, and $\vec g_I = \mathrm{j}\vec a$. Substituting into the Slepian–Bangs formula ([Math Card M-10](math-toolbox.md#card-m10)) with $c = s\,\vec a^H\vec a'$ gives:

$$\mathbf J_1 = \frac{2}{\sigma^2}\begin{bmatrix}\lvert s\rvert^2\|\vec a'\|_2^2 & \operatorname{Re}(c) & \operatorname{Im}(c)\\ \operatorname{Re}(c) & M & 0\\ \operatorname{Im}(c) & 0 & M\end{bmatrix}.$$

Eliminating the $2\times 2$ nuisance block via Schur complement ([Math Card M-04](math-toolbox.md#card-m04)) gives effective single-snapshot information $J_{\theta,1} = \frac{2\lvert s\rvert^2}{\sigma^2}\|\vec a'_\perp\|_2^2$, where $\vec a'_\perp = (\mathbf I_M - \frac{\vec a\vec a^H}{M})\vec a'$ removes perturbations absorbed by unknown $s$. Summing over $L_{\mathrm{snap}}$ independent snapshots yields $J_\theta = 2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2$.

With 0-based indices $x_m = md$, centroid $\bar m = (M-1)/2$, and phase slope $\eta(\theta) = \frac{2\pi d}{\lambda}\cos\theta$, we have $\|\vec a'_\perp\|_2^2 = \eta^2(\theta)\frac{M(M^2-1)}{12}$. Canceling $2/12 = 1/6$ and inverting yields the radian variance bound:

$$\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta,\qquad G_\theta=M(M^2-1)\eta^2(\theta),\qquad \mathrm{CRLB}(\theta)=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}.\tag{B-8}$$

**Four scaling boundaries**:
1. **Endfire blowup**: $\cos\theta \to 0$ at $\theta \to \pm 90^\circ$ drives variance to infinity.
2. **Fixed spacing $1/M^3$ vs fixed aperture $1/M$**: Adding sensors at fixed spacing $d$ scales as $M^3 d^2$, whereas packing sensors into fixed aperture $D=(M-1)d$ scales only as $\frac{M(M+1)}{M-1}D^2 \sim MD^2$.
3. **Stochastic source correction**: Modeling $s_\ell$ as zero-mean complex Gaussian ([Stoica & Nehorai, 1990](https://doi.org/10.1109/29.60109)) multiplies Eq. (B-8) by $(1 + \frac{1}{M\cdot\mathrm{SNR}})$, degrading as $1/\mathrm{SNR}^2$ at very low SNR.
4. **Local curvature blind spot**: CRLB ignores global grating-lobe aliasing; verify unambiguous manifold visibility before quoting local bounds.

**Numerical check** ($M=6, d=1.4\ \mathrm{cm}, f=1\ \mathrm{kHz}, c=343\ \mathrm{m/s}, \theta=0^\circ, L_{\mathrm{snap}}=100, \mathrm{SNR}=10\ \mathrm{dB}$): Multiplying all five factors yields $1.381\times 10^4$, giving $\mathrm{CRLB}(0^\circ) \approx 4.344\times 10^{-4}\ \mathrm{rad}^2$ ($1.19^\circ$ std). At $60^\circ$, $\cos^2 60^\circ = 1/4$ doubles the std bound to $2.39^\circ$.

<a name="sec-4-2"></a>

### 4.2 Wideband Two-Channel Knapp–Carter CRLB

Differentiating the asymptotic Whittle log-likelihood $\ell(\tau) = \mathrm{const} + 2T\int_0^B \Phi_{\mathrm{ML}}(f)\operatorname{Re}\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\}\,\mathrm{d}f$ twice with respect to $\tau$ pulls down $-4\pi^2 f^2$. Taking negative expectation at $\tau_0$ and inverting yields the wideband TDOA lower bound:

$$\sigma_\tau^2 \ge \left[8\pi^2 T\int_0^B f^2\,\frac{\lvert\gamma_{12}(f)\rvert^2}{1 - \lvert\gamma_{12}(f)\rvert^2}\,\mathrm{d}f\right]^{-1}.\tag{B-9}$$

---

## 5. Robust Beamforming: Cox KKT, Worst-Case SOCP / RCB, and Wideband FIB

<a name="sec-5-1"></a>

### 5.1 Cox KKT Duality: WNG Constraint Equals Diagonally Loaded MVDR

Enforcing white-noise gain $G_{\mathrm{WNG}} \ge G_{\mathrm{WNG},\min}$ under $\vec w^H\vec a = 1$ bounds weight norm by $\|\vec w\|_2^2 \le \delta = 1/G_{\mathrm{WNG},\min}$ (feasible for $\delta \ge 1/\|\vec a\|_2^2$). The four-step proof of [Cox, Zeskind & Owen (1987)](https://doi.org/10.1109/TASSP.1987.1165054) runs as follows:

1. **Lagrangian stationarity**: Introducing multiplier $\varepsilon \ge 0$ for $\|\vec w\|_2^2 - \delta \le 0$ and setting $\partial\mathcal L/\partial\vec w^* = \vec 0$ yields diagonally loaded MVDR:

$$\vec w(\varepsilon) = \frac{(\hat{\mathbf R}_{nn} + \varepsilon\mathbf I)^{-1}\vec a}{\vec a^H(\hat{\mathbf R}_{nn} + \varepsilon\mathbf I)^{-1}\vec a}.\tag{B-10}$$

2. **Complementary slackness**: If $\|\vec w(0)\|_2^2 \le \delta$, take $\varepsilon^\star = 0$; otherwise $\varepsilon^\star > 0$ satisfies $\|\vec w(\varepsilon^\star)\|_2^2 = \delta$.
3. **Monotonicity**: With $\hat{\mathbf R}_{nn} = \sum_m \lambda_m\vec u_m\vec u_m^H$, $\alpha_m = \lvert\vec u_m^H\vec a\rvert^2$, and $S_k(\varepsilon) = \sum_m \alpha_m(\lambda_m+\varepsilon)^{-k}$, we have $\|\vec w(\varepsilon)\|_2^2 = S_2(\varepsilon)/S_1(\varepsilon)^2$. Differentiating via $S_k' = -kS_{k+1}$ gives:

$$\frac{\mathrm d}{\mathrm d\varepsilon}\!\left(\frac{S_2}{S_1^2}\right) = \frac{2(S_2^2 - S_1 S_3)}{S_1^3} \le 0,$$

where $S_2^2 \le S_1 S_3$ follows from Cauchy–Schwarz on $p_m = \sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-1/2}$ and $q_m = \sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-3/2}$.
4. **Unique finite root**: Whenever $\delta > 1/\|\vec a\|_2^2$ and the constraint is active, a unique finite positive loading $\varepsilon^\star > 0$ exists (scale-invariant engineering form: $\hat{\mathbf R}_{nn} + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I$).

<a name="sec-5-2"></a>

### 5.2 Worst-Case Norm-Ball SOCP, Robust Capon (RCB), and Covariance Reconstruction

When the true steering vector lies in the Euclidean ball $\mathcal U = \{\vec a_0 + \vec e : \|\vec e\|_2 \le \varepsilon_a\}$, requiring worst-case magnitude response $\ge 1$ ([Vorobyov, Gershman & Luo, 2003](https://doi.org/10.1109/TSP.2002.806865)) converts into a convex SOCP in three steps:

1. **Worst-case perturbation**: Since $\vec w^H\vec e$ fills a complex disk of radius $\varepsilon_a\|\vec w\|_2$, the minimum magnitude is $\max(0, \lvert\vec w^H\vec a_0\rvert - \varepsilon_a\|\vec w\|_2) \ge 1$.
2. **Phase invariance**: Rotating $\vec w$ by any unit phase leaves $\vec w^H\hat{\mathbf R}_{nn}\vec w$ and $\|\vec w\|_2$ unchanged, so we align $\vec w^H\vec a_0$ to the non-negative real axis to obtain a convex SOCP:

$$\min_{\vec w}\;\vec w^H\hat{\mathbf R}_{nn}\vec w,\qquad \text{s.t.}\;\operatorname{Re}(\vec w^H\vec a_0) \ge 1 + \varepsilon_a\|\vec w\|_2.\tag{B-11}$$

3. **Equivalence to RCB** ([Li, Stoica & Wang, 2003](https://doi.org/10.1109/TSP.2003.812831)): Robust Capon solves $\min_{\|\vec a-\vec a_0\|_2\le\varepsilon_a}\vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a$, whose KKT solution produces adaptive diagonal loading and matches Eq. (B-11) up to a positive scalar (identical SINR).

Against target leakage into $\hat{\mathbf R}_{nn}$ or low snapshot counts, pair SOCP/RCB with **eigenspace projection** ($\tilde{\vec a} = \mathbf U_s\mathbf U_s^H\vec a_0$, [Chang & Yeh, 1992](https://doi.org/10.1109/8.202711)) or **interference-plus-noise covariance reconstruction** over the complement sector $\bar\Theta$ ([Gu & Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)).

<a name="sec-5-3"></a>

### 5.3 Wideband Frequency-Invariant Beamforming (FIB) and Low-Frequency Limit

A fixed aperture narrows its beamwidth as $\theta_{\mathrm{HPBW}}(f) \propto c/(fD)$, coloring off-axis sounds like a low-pass filter. Two synthesis paths maintain constant beamwidth:

1. **Continuous aperture scaling (Ward–Kennedy–Williamson, 1995)**: Keeping electrical aperture $f\cdot D_{\mathrm{eff}}(f) = f_0 D_0$ constant via $w(x,f) = \frac{f}{f_0}g\bigl(\frac{f}{f_0}x\bigr)$ eliminates frequency from the beampattern integral under $u = (f/f_0)x$.
2. **SOCP beampattern matching with WNG floor**: For arbitrary discrete arrays, introducing epigraph variable $t$ solves the minimax synthesis globally:

$$\min_{t,\,\vec w(f_k)}\; t,\qquad \text{s.t.}\;\lvert\vec w^H(f_k)\vec a(\theta,f_k) - B_{\mathrm{des}}(\theta)\rvert \le t\ (\forall\theta\in\Theta),\quad \vec w^H(f_k)\vec a(\theta_0,f_k) = 1,\quad \|\vec w(f_k)\|_2 \le \frac{1}{\sqrt{G_{\mathrm{WNG},\min}}}.\tag{B-12}$$

**Low-frequency hard limit**: Effective aperture cannot exceed physical size $D$. Below $D/\lambda \lesssim 0.5$, forcing a narrow target pattern pushes the solver into superdirective subtraction and collapses WNG; designs must explicitly relax low-frequency beamwidth or accept lower WNG.

---

## Primary References

- Moffet, A. (1968), *Minimum-Redundancy Linear Arrays*, *IEEE TAP* 16(2), 172–175. [DOI](https://doi.org/10.1109/TAP.1968.1139138)
- Pal, P. & Vaidyanathan, P. P. (2010), *Nested Arrays: A Novel Approach to Array Processing with Enhanced Degrees of Freedom*, *IEEE TSP* 58(8), 4167–4181. [DOI](https://doi.org/10.1109/TSP.2010.2049264); Vaidyanathan, P. P. & Pal, P. (2011), *Sparse Sensing with Co-Prime Samplers and Arrays*, *IEEE TSP* 59(2), 573–586. [DOI](https://doi.org/10.1109/TSP.2010.2089682)
- Wang, H. & Kaveh, M. (1985), *Coherent Signal-Subspace Processing for the Detection and Estimation of Angles of Arrival of Multiple Wide-Band Sources*, *IEEE TASSP* 33(4), 823–831. [DOI](https://doi.org/10.1109/TASSP.1985.1164667); Hung, H. & Kaveh, M. (1988), *Focusing Matrices for Coherent Signal-Subspace Processing*, *IEEE TASSP* 36(8), 1272–1281. [DOI](https://doi.org/10.1109/29.1655)
- Yoon, Y. S., Kaplan, L. M. & McClellan, J. H. (2006), *TOPS: New DOA Estimator for Wideband Signals*, *IEEE TSP* 54(6), 1977–1989. [DOI](https://doi.org/10.1109/TSP.2006.872581)
- Tang, G. et al. (2013), *Compressed Sensing Off the Grid*, *IEEE TIT* 59(11), 7465–7490. [DOI](https://doi.org/10.1109/TIT.2013.2277451); Candès, E. J. & Fernandez-Granda, C. (2014), *Towards a Mathematical Theory of Super-Resolution*, *CPAM* 67(6), 906–956. [DOI](https://doi.org/10.1002/cpa.21455)
- Stoica, P. & Nehorai, A. (1989), *MUSIC, Maximum Likelihood, and Cramér–Rao Bound*, *IEEE TASSP* 37(5), 720–741. [DOI](https://doi.org/10.1109/29.17564)
- Cox, H., Zeskind, R. M. & Owen, M. M. (1987), *Robust Adaptive Beamforming*, *IEEE TASSP* 35(10), 1365–1376. [DOI](https://doi.org/10.1109/TASSP.1987.1165054); Vorobyov, S. A., Gershman, A. B. & Luo, Z.-Q. (2003), *Robust Adaptive Beamforming Using Worst-Case Performance Optimization*, *IEEE TSP* 51(2), 313–324. [DOI](https://doi.org/10.1109/TSP.2002.806865); Li, J., Stoica, P. & Wang, Z. (2003), *On Robust Capon Beamforming and Diagonal Loading*, *IEEE TSP* 51(7), 1702–1715. [DOI](https://doi.org/10.1109/TSP.2003.812831)
