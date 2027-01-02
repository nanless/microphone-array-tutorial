🌐 [简体中文](../deep-dives/aec-advanced-filters.md) ｜ **English**

> **Layer 2 Advanced Deep Dive** | [Deep-Dives Overview](README.md) | [Unified Mathematical Toolbox](math-toolbox.md)

---

# Advanced Acoustic Echo Cancellation: Matrix Projections, Adaptive Filter Families, and PBFDKF

> **Prerequisite & Division of Scope with Chapter 6**: This manual serves as the mathematical and engineering depth extension for Chapter 6 (Acoustic Echo Cancellation). **Chapter 6 focuses on physical intuition, pipeline architecture, and practical tuning, whereas this handbook gathers complete long-form theorem proofs, optimal convergence bounds, and hybrid neural-physical complex gradient derivations.** It covers overlap-save frequency-domain adjoint proofs, subband adaptive filtering (SAF), proportionate adaptation (PNLMS/IPNLMS), affine projection (APA), recursive least squares (RLS), partitioned-block frequency-domain Kalman filtering (PBFDKF) closed-form convergence, WebRTC AEC3 / SpeexDSP switching criteria, and NKF-AEC / Align-ULCNet complex gradients. Notation follows the global charter `N1–N10` (1-based array indexing $m=1,\dots,M$, positive-exponent steering vectors, STFT indexing $[k,\ell]$, calligraphic objectives $\mathcal J$, and typed regularization constants; block index $m$ is retained locally in Sections 2–6 to match the Chapter 6 overlap-save equations). **Section 6 (PBFDKF) explicitly builds on the Chapter 9 linear Kalman state-space framework and [Math Card M-11](math-toolbox.md#card-m11) (Joseph-stabilized covariance updates)**; read the Chapter 9 predict-innovate-update cycle before studying the PBFDKF derivation.

---

## 1. Six Generations of Linear Adaptive Filters

The table below traces how six linear adaptive filter families address successive bottlenecks in acoustic echo cancellation:

| Transition | Bottleneck Addressed | Mathematical Modification | Practical Outcome | Intuitive Picture |
|---|---|---|---|---|
| **NLMS → IPNLMS** | Uniform steps waste budget on near-zero taps in sparse rooms | Insert diagonal gain matrix $\mathbf G$ weighted by $\lvert\hat w_l\rvert$ | Faster sparse startup and peak reconvergence | Allocate adaptation budget to active reflection peaks |
| **NLMS → APA** | Colored speech produces nearly collinear successive frames | Solve $K$ recent equations jointly via $(\mathbf G_n+\delta\mathbf I)^{-1}$ | Flattens short-term spectral tilt | Subtract old directions first, then step orthogonally |
| **APA → RLS** | Short $K$-sample window leaves long-range correlation | Track exponentially weighted inverse correlation $\mathbf P_n$ via Woodbury | Fully whitens input spectrum in few steps | Keep a full history ledger at $O(L^2)$ compute and memory |
| **NLMS → PBFDAF** | Long $L$-tap rooms overwhelm $2L$ time-domain MACs | Partition into $P$ blocks of length $N$ with $2N$-point overlap-save | Drops compute by an order of magnitude and whitens per bin | Split a long ruler into short blocks scaled per frequency |
| **PBFDAF → PBFDKF** | Fixed step size and 0/1 hard freeze clash on path change vs double-talk | Track state variance $P_{p,m}^-$ and disturbance variance $\Psi_m^{\mathrm{DFT}}$ | Continuous per-bin soft gating | Two gauges per bin: boost gain on path shift, brake on double-talk |

---

## 2. Overlap-Save Adjoint Projection Proof in the Frequency Domain

Every overlap-save matrix projection follows one rule: discard the first $N$ time-domain samples forward to drop circular wrap-around, and zero the last $N$ samples backward to prevent partition overlap.

### 2.1 Complementary Masks and Adjoint Gradient Derivation

At bin $k$, stack the current and past $P-1$ reference spectra into $\vec X_m(k)=[X_m(k),\ldots,X_{m-P+1}(k)]^\top$ and partition weights into $\vec W_m(k)=[W_{0,m}(k),\ldots,W_{P-1,m}(k)]^\top$. The unconstrained per-bin multi-tap candidate update is:

$$\Delta\vec W_m(k)=\mu\frac{\vec X_m^*(k)E_m(k)}{\|\vec X_m(k)\|_2^2+\delta},\qquad \widetilde{\vec W}_{m+1}(k)=\vec W_m(k)+\Delta\vec W_m(k).$$

Define two complementary real time-domain mask matrices (using $\mathbf J_{\mathrm{os}}$ for overlap-save selection to avoid colliding with innovation covariance $\mathbf S_m$):

| Operator & Transpose | Matrix Definition & Shape | Time-Domain Role | Frequency-Domain Projector |
|---|---|---|---|
| **Weight mask** $\mathbf U,\ \mathbf U^\top$ | $\mathbf U=[\mathbf I_N\ \mathbf 0_{N\times N}]^\top\in\mathbb{R}^{2N\times N}$ | $\mathbf U$ right-pads taps; $\mathbf U^\top$ extracts first $N$ valid taps | $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$ (zeros last $N$) |
| **Residual mask** $\mathbf J_{\mathrm{os}},\ \mathbf J_{\mathrm{os}}^\top$ | $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]\in\mathbb{R}^{N\times 2N}$ | $\mathbf J_{\mathrm{os}}$ extracts last $N$ valid outputs; $\mathbf J_{\mathrm{os}}^\top$ left-pads error | $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ (zeros first $N$) |
| **Complementarity** | $\mathbf U\mathbf U^\top+\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\mathbf I_{2N}$ | Disjoint halves; $\mathbf U^\top\mathbf U=\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$ | $\mathbf G+\mathbf C=\mathbf I_{2N}$ and $\mathbf G\mathbf C=\mathbf 0$ |

Let $\mathbf F\in\mathbb{C}^{2N\times 2N}$ denote the forward DFT matrix ($F_{kr}=e^{-\mathrm{j}2\pi kr/(2N)}$). From $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$, we have $\mathbf F^{-1}=\frac{1}{2N}\mathbf F^H$, $\mathbf F^H=2N\,\mathbf F^{-1}$, and $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$. Forming total prediction $\vec Q_m=\sum_{p=0}^{P-1}\vec W_{p,m}\odot\vec X_{m-p}\in\mathbb{C}^{2N}$, extracting valid error $\vec e_m=\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m\in\mathbb{R}^N$, and left-padding gives:

$$\begin{aligned}
\vec D_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec d_m,\qquad
\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1},\\
\vec E_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top(\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m)=\vec D_m-\mathbf C\vec Q_m.
\end{aligned}\tag{A-1}$$

Because $\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\neq\mathbf I_{2N}$, $\mathbf C$ couples all frequency bins, so $\vec E_m\neq\vec D_m-\vec Q_m$ in general. Omitting $\mathbf C$ injects discarded circular-convolution samples as false gradients even at exact convergence.

Writing the $p$-th partition linear convolution operator as $\mathbf A_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U$, the negative gradient of block residual energy $\mathcal J_m=\frac{1}{2}\|\vec e_m\|_2^2$ with respect to real taps $\vec w_p\in\mathbb{R}^N$ is $-\nabla_{\vec w_p}\mathcal J_m=\mathbf A_{p,m}^H\vec e_m$:

$$\begin{aligned}
\mathbf A_{p,m}^H\vec e_m
&=\mathbf U^\top\mathbf F^H\operatorname{diag}(\vec X_{m-p}^*)\,(\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\bigl(2N\,\mathbf F^{-1}\bigr)\operatorname{diag}(\vec X_{m-p}^*)\left(\frac{1}{2N}\mathbf F\right)\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\operatorname{IFFT}_{2N}(\vec X_{m-p}^*\odot\vec E_m).
\end{aligned}\tag{A-2}$$

Factors $2N$ and $1/(2N)$ cancel identically. The rightmost factor produces the left-padded error spectrum $\vec E_m$, the middle computes cross-correlation, and $\mathbf U^\top\operatorname{IFFT}_{2N}(\cdot)$ retains only the first $N$ valid taps. Mapping back via $\mathbf F\mathbf U$ applies the exact frequency-domain constraint projector $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$.

### 2.2 A Posteriori Residual, Single-Block Overshoot Counterexample, and Cross-Band Coupling

From $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$, we verify $\mathbf C\vec E_m=\vec E_m$. Without gradient projection and when $\delta\ll\sum_q\lvert X_{m-q}\rvert^2$, the a posteriori error shrinks as $\vec E_m^+\approx(1-\mu)\vec E_m$, requiring $0<\mu<2$.

Once projection $\mathbf G$ is applied, per-bin preconditioning $\operatorname{diag}(\vec R_m)^{-1}$ does not commute with $\mathbf G$, so individual blocks can overshoot slightly. Verify with $P=1, N=1$ ($2N=2$), $\mu=\delta=1$, stored reference $2$, zero weights, and input $x[1]=1, d[1]=1$. The window $u=[2,1]$ has DFT $X=(3,1)$, error $[0,1]$ has DFT $E=(1,-1)$, denominators are $(10,2)$, and candidate update is $\Delta\widetilde W=(3/10,-1/2)$. Taking the 2-point IFFT yields valid tap $\Delta w_0=\frac{1}{2}(3/10-1/2)=-0.1$ while $\mathbf G$ discards $+0.4$. Recomputing the residual gives $e^+=1-(-0.1)(1)=1.1>1$. Constrained PBFDAF still converges reliably in expectation under moderate step sizes and broadband excitation.

**Why per-bin normalization differs from time-domain NLMS**: For $N=2, P=1, \mu=\delta=1$, zero weights, $u=[0,0,1,2]$, and $d=[1,0]$, per-bin normalization yields $\Delta W=[3/10, (1+2\mathrm{j})/6, -1/2, (1-2\mathrm{j})/6]$ whose projected IFFT is $[1/30, 1/30]^\top$. Removing per-bin division yields projected $\operatorname{IFFT}(X^*\odot E)=[1, 0]^\top$, leaving tap 1 identically zero. Per-bin scaling rotates the update direction to whiten colored spectra.

**STFT cross-band coupling (CTF)**: Even for a 1-sample delay $y[n]=x[n-1]$ under a 2-point non-overlapping rectangular DFT ($X_{0,m}=x[2m]+x[2m+1]$, $X_{1,m}=x[2m]-x[2m+1]$), the output DC bin satisfies:

$$Y_{0,m}=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})+\frac{1}{2}(X_{0,m}+X_{1,m}).$$

Half of $Y_{0,m}$ leaks from the Nyquist bin $X_1$, proving that same-bin STFT filtering omits cross-band coupling ([Avargel & Cohen, 2007](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)).

**Holdout warning**: Training PBFDAF ($N=16, L=9, \mu=0.3, \delta=0.05$) on a period-8 pure tone for 4096 samples drives training MSE to $1.11\times 10^{-8}$, yet leaves $86.8\%$ relative tap error and $0.382$ broadband holdout MSE (versus $7.52\times 10^{-32}$ after white-noise training). Always validate identification with broadband holdout signals.

---

## 3. Subband Adaptive Filtering (SAF): Cross-Band Aliasing and Oversampling

### 3.1 Critically Sampled Two-Band Haar Analysis and Cross-Band Matrix

Perfect-reconstruction (PR) filter banks do not guarantee alias-free diagonal subband echo cancellation under critical sampling. Consider the orthogonal 2-band Haar transform (decimation factor 2):

$$u_0[m]=\frac{x[2m]+x[2m+1]}{\sqrt{2}},\qquad u_1[m]=\frac{x[2m]-x[2m+1]}{\sqrt{2}},\qquad \mathbf H=\frac{1}{\sqrt{2}}\begin{bmatrix}1&1\\1&-1\end{bmatrix}.\tag{A-3}$$

Splitting a fullband FIR into even taps $h[2r]$ and odd taps $h[2r+1]$ shows that even taps commute with $\mathbf H$, whereas odd taps swap parity across block boundaries. For a single-sample delay $d[n]=x[n-1]$, the block polyphase matrices $\mathbf P_0=\begin{bmatrix}0&0\\1&0\end{bmatrix}$ and $\mathbf P_1=\begin{bmatrix}0&1\\0&0\end{bmatrix}$ transform via $\mathbf G_k=\mathbf H\mathbf P_k\mathbf H^\top$ into the subband $z$-domain matrix ($z_b^{-1}=z_{\mathrm{full}}^{-2}$):

$$\mathbf G(z_b)=\mathbf G_0+z_b^{-1}\mathbf G_1=\frac{1}{2}\begin{bmatrix}1+z_b^{-1}&1-z_b^{-1}\\z_b^{-1}-1&-(1+z_b^{-1})\end{bmatrix}.\tag{A-4}$$

Both off-diagonal cross-terms $G_{01}=(1-z_b^{-1})/2$ and $G_{10}=(z_b^{-1}-1)/2$ are non-zero ([Gilloire & Vetterli, 1992](https://doi.org/10.1109/78.149989)). Feeding $x=[1,1\mid 0,0]$ sets highband input $u_1[m]\equiv 0$, yet the delayed output $d=[0,1\mid 1,0]$ has non-zero highband energy $[-1/\sqrt{2}, +1/\sqrt{2}]$. A diagonal subband model outputs zero in the highband, whereas the full cross-band matrix reconstructs it exactly.

### 3.2 Full Cross-Band Adaptation, Oversampled Banks, and NSAF

For an unknown $L$-tap FIR, the full 2-band adaptive update uses $2\times 2\times K$ weights ($K=\lfloor L/2\rfloor+1$) normalized by joint input energy across both subbands:

$$\hat d_{\mathrm{sb},i}=\sum_{j=0}^{1}\sum_{k=0}^{K-1}W_{i,j,k}U_{j,k},\qquad D=\varepsilon_{\mathrm{nlms}}+\sum_{j=0}^{1}\sum_{k=0}^{K-1}U_{j,k}^2,\qquad W_{i,j,k}^{+}=W_{i,j,k}+\mu\frac{(d_{\mathrm{sb},i}-\hat d_{\mathrm{sb},i})U_{j,k}}{D}.\tag{A-5}$$

Because $4K$ cross-band parameters exceed the original $L$ taps, industrial systems adopt two alternatives:

1. **Oversampled filter banks**: Decimate by fewer than the number of subbands with high stopband attenuation, suppressing inter-band aliasing below the noise floor so diagonal updates suffice.
2. **Normalized Subband Adaptive Filtering (NSAF)** ([Lee & Gan, 2004](https://doi.org/10.1109/LSP.2004.833445)): Use whitened subband errors to update a single fullband time-domain weight vector directly, eliminating synthesis aliasing and parameter inflation.

---

## 4. Proportionate Adaptation (PNLMS / IPNLMS) and Affine Projection (APA)

### 4.1 IPNLMS: Weighted Minimum-Disturbance Adaptation

For sparse echo paths, PNLMS ([Duttweiler, 2000](https://doi.org/10.1109/89.861368)) and IPNLMS ([Benesty & Gay, 2002](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/); [Benesty et al., 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1026.pdf)) blend uniform and proportionate steps via $\kappa\in[-1,1]$:

$$g_l=\frac{1-\kappa}{2L}+\frac{(1+\kappa)\lvert\hat w_l\rvert}{2\|\hat{\vec w}\|_1+\varepsilon_g},\qquad \hat{\vec w}^{+}=\hat{\vec w}+\mu\frac{e\,\mathbf G\vec x}{\vec x^\top\mathbf G\vec x+\delta}\quad\bigl(\mathbf G=\operatorname{diag}(g_0,\ldots,g_{L-1})\bigr).\tag{A-6}$$

When $\delta\to 0$ and $\mu=1$, Eq. (A-6) uniquely minimizes $\frac{1}{2}\Delta\vec w^\top\mathbf G^{-1}\Delta\vec w$ subject to $\vec x^\top\Delta\vec w=e$, granting larger taps lower penalty $g_l^{-1}$ and larger steps. Stability requires $0<\mu<2$. Setting $\kappa=-1$ recovers standard NLMS with $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$, while $\kappa=+1$ stalls at zero initialization; practical designs use $\kappa\in[-0.5,0]$.

**Two-tap check** ($\hat{\vec w}=[0.8,0.2]^\top, \vec x=[1,1]^\top, d=1.2, \mu=1, e=0.2$): Neglecting regularization, $\kappa=0$ yields $g=[0.65, 0.35]$ and step $[0.13, 0.07]^\top$ versus uniform $[0.10, 0.10]^\top$. With explicit $\varepsilon_g=2, \delta=0.25$ at $\kappa=0$, we obtain $g=[0.45, 0.30]$ ($g_0+g_1=0.75\neq 1$), denominator $1.0$, and step $[0.09, 0.06]^\top$.

### 4.2 Affine Projection (APA): Push-Through Reduction and AR(1) Noise Amplification

**1. Regularized Projection and Push-Through Identity**
Stack the $K_n\le K$ most recent regressors into $\mathbf U_n=[\vec x_n,\ldots,\vec x_{n-K_n+1}]\in\mathbb{R}^{L\times K_n}$, recompute the entire window error with the current old weights $\vec e_n^-=\vec d_n-\mathbf U_n^\top\vec w_{n-1}$, and form $\mathbf G_n=\mathbf U_n^\top\mathbf U_n$ ([Ozeki & Umeda, 1984](https://doi.org/10.1002/ecja.4400670503); [Rey et al., 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1033.pdf)). Minimizing $\|\mathbf U_n^\top\Delta\vec w-\vec e_n^-\|_2^2+\delta\|\Delta\vec w\|_2^2$ gives $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)\Delta\vec w_\delta=\mathbf U_n\vec e_n^-$. Applying the push-through identity $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}\mathbf U_n=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}$ reduces per-sample complexity from $O(L^3)$ to $O(LK_n^2+K_n^3)$:

$$(\mathbf G_n+\delta\mathbf I_{K_n})\vec\alpha_{\delta,n}=\vec e_n^-,\qquad \vec w_n=\vec w_{n-1}+\mu\mathbf U_n\vec\alpha_{\delta,n},\qquad \vec e_n^+=\bigl[\mathbf I_{K_n}-\mu\mathbf G_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}\bigr]\vec e_n^-.\tag{A-7}$$

Setting $K_n=1$ recovers NLMS. After double-talk freezing, flush the $K$-sample projection observation buffer (while keeping filter weights) so lingering near-end speech does not corrupt weights upon resuming.

**2. Gram–Schmidt Pre-Whitening and $1/(1-\rho^2)$ Noise Amplification for $K=2$**
Define empirical projection $\hat\rho_n=(\vec x_n^\top\vec x_{n-1})/\|\vec x_{n-1}\|_2^2$ and orthogonal innovation $\vec\phi_n=\vec x_n-\hat\rho_n\vec x_{n-1}$. Writing $\mathbf U_n=[\vec\phi_n,\vec x_{n-1}]\mathbf T_n$ with $\mathbf T_n=\begin{bmatrix}1&0\\\hat\rho_n&1\end{bmatrix}$ diagonalizes $\mathbf G_n$, giving:

$$\Delta\vec w_n=\mu\frac{e_0^--\hat\rho_n e_1^-}{\|\vec\phi_n\|_2^2}\,\vec\phi_n+\mu\frac{e_1^-}{\|\vec x_{n-1}\|_2^2}\,\vec x_{n-1}.\tag{A-8}$$

Under an AR(1) input $x[n]=\rho x[n-1]+u_{\mathrm{in}}[n]$ ($\lvert\rho\rvert<1$), $\vec\phi_n\approx\vec u_{\mathrm{in},n}$ acts as a first-order pre-whitening filter, accelerating convergence. However, its squared norm shrinks to $\|\vec\phi_n\|_2^2\approx(1-\rho^2)L\sigma_x^2$. Under independent white observation noise of variance $\sigma_v^2$, steady-state weight perturbation scales up sharply:

$$\mathbb{E}\!\left[\|\Delta\vec w_{\perp}^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]\approx\frac{1}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2},\qquad \mathbb{E}\!\left[\|\Delta\vec w_n^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]=\mu^2\sigma_v^2\operatorname{tr}(\mathbf G_n^{-1})\approx\frac{2}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2}.$$

At $\rho=0.98$ ($1-\rho^2=0.0396$), orthogonal noise variance is amplified by $25.25\times$ ($+14.0\ \mathrm{dB}$), and two-step total injection by $50.5\times$. Raising projection order $K$ in noisy environments therefore requires reducing $\mu$ or raising $\delta$.

---

## 5. Recursive Least Squares (RLS): Full-History Whitening and Four Hard Limits

### 5.1 Exponentially Weighted Least Squares and Woodbury Recursion

For an aligned real $L$-tap FIR, RLS minimizes the exponentially weighted cost with forgetting factor $0<\lambda\le 1$ and initial regularization $\delta>0$ (matching [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html)):

$$\mathcal J_n(\vec w)=\sum_{i=0}^{n}\lambda^{n-i}(d[i]-\vec w^\top\vec x_i)^2+\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2.$$

The normal equations $\mathbf R_n\vec w_n=\vec p_n$ evolve via rank-one updates $\mathbf R_n=\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top$ ($\mathbf R_{-1}=\delta\mathbf I_L$) and $\vec p_n=\lambda\vec p_{n-1}+\vec x_n d[n]$. Applying the Sherman–Morrison identity ([Math Card M-04](math-toolbox.md#card-m04)) to $\mathbf P_n=\mathbf R_n^{-1}$ with $\vec q_n=\mathbf P_{n-1}\vec x_n$ verifies $\mathbf P_n\vec x_n=\vec K_n$ and yields the $O(L^2)$ RLS recursion:

$$\vec q_n=\mathbf P_{n-1}\vec x_n,\qquad \vec K_n=\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n},\qquad \vec w_n=\vec w_{n-1}+\vec K_n(d[n]-\vec w_{n-1}^\top\vec x_n),\qquad \mathbf P_n=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top).\tag{A-9}$$

**Two-tap cross-check** ($L=2, \lambda=1/2, \delta=1, \vec w_{-1}=\vec 0$, $\mathbf P_{-1}=\mathbf I_2$): Feeding $(\vec x_0=[1,0]^\top, d[0]=1)$ gives $\vec K_0=[2/3, 0]^\top$, $\vec w_0=[2/3, 0]^\top$, and $\mathbf P_0=\operatorname{diag}(2/3, 2)$. Next, $(\vec x_1=[1,1]^\top, d[1]=2)$ gives $\vec K_1=[4/19, 12/19]^\top$, $\vec w_1=[18/19, 16/19]^\top$, and $\mathbf P_1=\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}$, matching the batch normal matrix $\mathbf R_1=\begin{bmatrix}7/4&1\\1&5/4\end{bmatrix}$ identically.

### 5.2 Effective Memory Length and Four Practical Barriers

For weights $a_j=\lambda^j$, the steady-state weight sum and effective sample count are ([MathWorks Recursive Estimation Docs](https://www.mathworks.com/help/ident/ref/recursiveleastsquaresestimator.html)):

$$A_\infty=\frac{1}{1-\lambda},\qquad N_{\mathrm{eff},\infty}=\frac{1+\lambda}{1-\lambda}\qquad(0<\lambda<1).$$

At $\lambda=0.99$, $A_\infty=100$ and $N_{\mathrm{eff},\infty}=199$. Standard full-matrix RLS faces four engineering barriers in AEC: extreme vulnerability to double-talk, exponential covariance windup $\mathbf P_n=\lambda^{-1}\mathbf P_{n-1}$ during far-end silence, loss of positive definiteness under finite-precision subtraction (requiring QR/Householder square-root updates), and quadratic $O(L^2)$ memory ($128\ \mathrm{MiB}$ in float64 at $L=4096$).

---

## 6. Partitioned-Block Frequency-Domain Kalman Filter (PBFDKF)

> **Prerequisite**: This section builds directly on the Chapter 9 Kalman state-space framework and [Math Card M-11](math-toolbox.md#card-m11). By decoupling path-change uncertainty $P_{p,m}^-$ from observation disturbance variance $\Psi_m^{\mathrm{DFT}}$, PBFDKF achieves automatic per-bin soft gating during double-talk and rapid reconvergence during path shifts ([Enzner & Vary, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013); [Enzner State-Space FDAF Overview](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html); [Kuech, Mabande & Enzner, 2014](https://doi.org/10.1109/ICASSP.2014.6853806)).

### 6.1 Time-Domain State Space and Scalar Per-Bin Diagonal Recursion

Model the time-varying $L$-tap echo path $\vec h_n$ as a first-order Markov process observed under near-end speech $s[n]$ and background noise $v[n]$:

$$\vec h_n=a\vec h_{n-1}+\Delta\vec h_n,\qquad d[n]=\vec x_n^\top\vec h_n+s[n]+v[n].\tag{A-10}$$

Process covariance $\mathbf Q=\operatorname{Cov}(\Delta\vec h_n)$ tracks echo-path drift, whereas $\Psi=\operatorname{Var}(s[n]+v[n])$ tracks near-end speech and noise. Dropping bin index $k$, the scalar diagonal per-bin complex Kalman recursion is (widely linear non-circular boundary in [Dini & Mandic, 2010](https://www.commsp.ee.ic.ac.uk/~mandic/research/WL_Complex_Stuff/Dini_Mandic_Augmented_Kalman_Filter_Analysis_SSPD_2010.pdf)):

$$\begin{aligned}
\hat W_m^-&=aW_{m-1},\qquad P_m^-=\lvert a\rvert^2 P_{m-1}+\Phi_m,\\
E_m&=D_m-X_m\hat W_m^-,\qquad K_m=\frac{P_m^- X_m^*}{\lvert X_m\rvert^2 P_m^-+\Psi_m},\\
W_m&=\hat W_m^-+K_m E_m,\qquad P_m=(1-K_m X_m)P_m^-.
\end{aligned}\tag{A-11}$$

**Wirtinger derivation**: Writing posterior error $\widetilde W_m=(1-K_m X_m)\widetilde W_m^--K_m U_m$ yields posterior MSE $P_m(K_m)=\lvert 1-K_m X_m\rvert^2 P_m^-+\lvert K_m\rvert^2\Psi_m$. Setting $\partial P_m/\partial K_m^*=-(1-K_m X_m)X_m^* P_m^-+K_m\Psi_m=0$ solves $K_m=P_m^- X_m^*/S_m$ ($S_m=\lvert X_m\rvert^2 P_m^-+\Psi_m$). Substituting back cancels $-K_m^* X_m^* P_m^-$ against $\lvert K_m\rvert^2 S_m$, leaving $P_m=(1-K_m X_m)P_m^-$.

**Variance estimation boundaries**: Steady-state Markov energy yields $\hat\Phi_m(k)\approx(1-\lvert a\rvert^2)\lvert W_m(k)\rvert^2$ ($a\in[0.99,0.9999]$). Because total innovation variance $S_m=\lvert X_m\rvert^2 P_m^-+\Psi_m$ mixes path mismatch and double-talk, raw $\lvert E_m\rvert^2$ should not replace $\Psi_m$ during startup or path changes; constrained single-frame MLE is $\hat\Psi_m=\max(0,\lvert E_m\rvert^2-\lvert X_m\rvert^2 P_m^-)$ followed by smoothing.

**Scalar and complex check**: With $W_{m-1}=0.2, P_{m-1}=0.5, a=1, \Phi_m=0.1, X_m=2, D_m=1.4, \Psi_m=0.4$, we obtain $P_m^-=0.6$, $E_m=1.0$, $S_m=2.8$, $K_m=3/7\approx 0.4286$, $W_m=22/35\approx 0.6286$, and $P_m=3/35\approx 0.0857$. Raising $\Psi_m$ to $4$ during double-talk shrinks $K_m$ to $3/16$. For pure imaginary $X=\mathrm{j}$ with $P^-=\Psi=1$, conjugation gives $K=-\mathrm{j}/2$ ($KX=+1/2>0$); dropping conjugation flips the sign and diverges.

### 6.2 Full Time-Domain Joseph Form and Exact Bridge to RLS

In the real time-domain matrix state space ($\mathbf A, \mathbf Q, \Psi$), the Joseph-stabilized Kalman recursion is:

$$\begin{aligned}
\hat{\vec h}_n^-&=\mathbf A\hat{\vec h}_{n-1},\qquad \mathbf P_n^-=\mathbf A\mathbf P_{n-1}\mathbf A^\top+\mathbf Q,\qquad S_n=\vec x_n^\top\mathbf P_n^-\vec x_n+\Psi,\\
\vec K_n&=\mathbf P_n^-\vec x_n/S_n,\qquad \hat{\vec h}_n=\hat{\vec h}_n^-+\vec K_n(d[n]-\vec x_n^\top\hat{\vec h}_n^-),\\
\mathbf P_n&=(\mathbf I_L-\vec K_n\vec x_n^\top)\mathbf P_n^-(\mathbf I_L-\vec K_n\vec x_n^\top)^\top+\vec K_n\Psi\vec K_n^\top.
\end{aligned}\tag{A-12}$$

Setting $\mathbf A=\mathbf I_L$, $\Psi=1$, and $\mathbf P_n^-=\lambda^{-1}\mathbf P_{n-1}$ (equivalently $\mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$) collapses the gain to $\vec K_n=\mathbf P_{n-1}\vec x_n/(\lambda+\vec x_n^\top\mathbf P_{n-1}\vec x_n)$, uniting Eq. (A-12) identically with RLS Eq. (A-9).

### 6.3 Four-Step Reduction from Dense PBFDKF Mother Equations to Practical Recursion

Stack all $P$ partition weight spectra into $\vec w_m=[\vec W_{0,m}^\top,\ldots,\vec W_{P-1,m}^\top]^\top\in\mathbb{C}^{2NP}$. Define partition observation blocks $\mathbf H_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\in\mathbb{C}^{N\times 2N}$ and $\mathbf H_m=[\mathbf H_{0,m},\ldots,\mathbf H_{P-1,m}]\in\mathbb{C}^{N\times 2NP}$. With disturbance covariance $\mathbf\Psi_m\succ\mathbf 0$, the dense mother equations are:

$$\begin{aligned}
\hat{\vec w}_m^-&=\mathbf A\hat{\vec w}_{m-1},\qquad \mathbf P_m^-=\mathbf A\mathbf P_{m-1}\mathbf A^H+\mathbf Q,\\
\vec e_m^-&=\vec d_m-\mathbf H_m\hat{\vec w}_m^-,\qquad \mathbf S_m=\mathbf H_m\mathbf P_m^-\mathbf H_m^H+\mathbf\Psi_m,\\
\mathbf K_m&=\mathbf P_m^-\mathbf H_m^H\mathbf S_m^{-1},\qquad \hat{\vec w}_m=\hat{\vec w}_m^-+\mathbf K_m\vec e_m^-,\\
\mathbf P_m&=(\mathbf I_{2NP}-\mathbf K_m\mathbf H_m)\mathbf P_m^-.
\end{aligned}\tag{A-13}$$

To avoid $O((2NP)^2)$ covariance storage, approximate $\mathbf P_m^-$ as block-diagonal with per-partition per-bin scalar priors $P_{p,m}^-(k)=\lvert a\rvert^2 P_{p,m-1}(k)+\Phi_{p,m}(k)$ and left-padded error spectrum $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$. Four algebraic steps complete the reduction:

**Step 1: Projector Idempotence and Adjoint Operators**
From $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$, $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$, and $\mathbf F^H=2N\,\mathbf F^{-1}$, the overlap-save projector $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ satisfies $\mathbf C^2=\mathbf C=\mathbf C^H$ with constant diagonal $C_{kk}=\frac{N}{2N}$ (or $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$ for general hop size):

$$\mathbf H_{p,m}^H=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top,\qquad \mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf H_{p,m}=\mathbf C\operatorname{diag}(\vec X_{m-p}),\qquad \mathbf H_{p,m}^H\mathbf J_{\mathrm{os}}\mathbf F^H=\operatorname{diag}(\vec X_{m-p}^*)\mathbf C.$$

**Step 2: Prove $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C$ for DFT Innovation Covariance**
Define $\mathbf S_m^{\mathrm{DFT}}\triangleq\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m\mathbf J_{\mathrm{os}}\mathbf F^H$ and $\mathbf D\triangleq\operatorname{diag}(d_0,\ldots,d_{2N-1})$ with $d_k=\sum_{q=0}^{P-1}\lvert X_{m-q}(k)\rvert^2 P_{q,m}^-(k)$. Under diagonal prior covariance, $\mathbf S_m^{\mathrm{DFT}}=\mathbf C\mathbf D\mathbf C+\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf\Psi_m\mathbf J_{\mathrm{os}}\mathbf F^H$. Assuming smooth $d_j\approx d_k$ over the mainlobe of $\mathbf C$, diagonal entries simplify via idempotence:

$$(\mathbf C\mathbf D\mathbf C)_{kk}=\sum_{j=0}^{2N-1}\lvert C_{kj}\rvert^2 d_j\approx d_k\sum_{j=0}^{2N-1}\lvert C_{kj}\rvert^2=d_k(\mathbf C^2)_{kk}=d_k C_{kk}=\frac{N}{2N}\,d_k.$$

Thus the scaling factor is $\frac{N}{2N}$, not $(\frac{N}{2N})^2$, giving $S_m^{\mathrm{DFT}}(k)\approx\frac{N}{2N}d_k+\Psi_m^{\mathrm{DFT}}(k)$.

**Step 3: Parseval Scaling Factor $N$ and Partition Gain**
For white noise $\mathbf S_m=\sigma_S^2\mathbf I_N$, $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^H=2N\,\mathbf C$ gives $S_m^{\mathrm{DFT}}(k)=N\sigma_S^2$. Inverting in the DFT domain therefore introduces factor $N$: $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\approx N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$. Substituting $\mathbf H_{p,m}^H$ combines $\frac{1}{2N}$ and $N$ into $\frac{N}{2N}$:

$$\mathbf K_{p,m}\vec e_m^-\approx\operatorname{diag}\!\left(\frac{\frac{N}{2N}\,\vec P_{p,m}^-\odot\vec X_{m-p}^*}{\vec S_m^{\mathrm{DFT}}}\right)\vec E_m^-=\operatorname{diag}(\vec K_{p,m})\vec E_m^-.$$

**Step 4: Posterior Variance Contraction and Six-Step Block Loop**
Approximating the diagonal of $\mathbf K_{p,m}\mathbf H_{p,m}\approx\operatorname{diag}(\vec K_{p,m})\mathbf C\operatorname{diag}(\vec X_{m-p})$ by $C_{kk}=\frac{N}{2N}$ yields the practical per-partition per-bin PBFDKF update (retaining $\frac{N}{2N}$ to represent general $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$):

$$\begin{aligned}
S_m^{\mathrm{DFT}}&=\frac{N}{2N}\sum_{q=0}^{P-1}\lvert X_{m-q}\rvert^2 P_{q,m}^- + \Psi_m^{\mathrm{DFT}},\qquad
K_{p,m}=\frac{\frac{N}{2N}\,P_{p,m}^- X_{m-p}^*}{S_m^{\mathrm{DFT}}},\\
\widetilde W_{p,m}&=\hat W_{p,m}^-+K_{p,m}E_m^-,\qquad
P_{p,m}=\left(1-\frac{N}{2N}\,K_{p,m}X_{m-p}\right)P_{p,m}^-.
\end{aligned}\tag{A-14}$$

Each block $m$ executes six steps: (1) time prediction for $\hat W_{p,m}^-$ and $P_{p,m}^-$; (2) overlap-save prior residual $\vec e_m^-$ and padded spectrum $\vec E_m^-$; (3) variance updates for $\Psi_m^{\mathrm{DFT}}$ and $\Phi_{p,m}$; (4) state and variance updates via Eq. (A-14); (5) constraint projection $\vec W_{p,m}=\mathbf G\widetilde{\vec W}_{p,m}$; and (6) reference delay-line shift.

**Minimal two-block hand check** ($N=2, P=1$, $\frac{N}{2N}=\frac{1}{2}$, true $h=[1,0]$, $a=1, \Phi_m=0$, $W_{0,-1}=0, P_{0,-1}=2$):

1. **Block $m=0$ (far-end single-talk, $\Psi_0^{\mathrm{DFT}}=1/2$)**: $u_0=[0,0,1,0]$ gives $\vec X_0=\vec E_0^-=[1,-1,1,-1]^\top$. Eq. (A-14) yields $S_0^{\mathrm{DFT}}=3/2$, $K_{0,0}=\frac{2}{3}X_0^*$, $\vec w_{0,0}=[2/3, 0]^\top$, and $P_{0,0}=4/3$.
2. **Block $m=1$ (double-talk burst, near-end $\vec s_1=[2,0]^\top$)**: $u_1=[1,0,1,0]$ gives $\vec X_1=[2,0,2,0]^\top$ and $\vec e_1^-=[7/3,0]^\top$. At active bins $k\in\{0,2\}$:
    - **Missed double-talk ($\Psi_1^{\mathrm{DFT}}=1/2$)**: $K_{0,1}=8/19$, pushing tap 0 past true value $1$ to $22/19\approx 1.158$ ($P_{0,1}=44/57$).
    - **Elevated variance ($\Psi_1^{\mathrm{DFT}}=10$)**: $K_{0,1}=2/19$, moving tap 0 gently to $15/19\approx 0.789$ ($P_{0,1}=68/57\approx 1.193$), absorbing the burst via soft gating.

**Boundary**: Eq. (A-14) neglects cross-bin and cross-partition correlations; correlated stereophonic playback requires keeping $2\times 2$ cross-channel blocks per partition (such as SD-PBFDKF in [Zhu et al., 2021](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf)).

### 6.4 Closed-Form Convergence of PBFDKF Gain and State-Transition Covariance

Eq. (A-14) defines the per-block PBFDKF recursion, yet practical tuning still requires answers to three analytical questions. First, what closed-form steady-state variance does $P_{p,m}(k)$ approach under stationary excitation? Second, how are the optimal process covariance $\Phi_{p,m}(k)$ and residual-echo PSD determined? Third, how does the overlap ratio $\rho_{\mathrm{os}}=R_{\mathrm{hop}}/M_{\mathrm{DFT}}$ ($\rho_{\mathrm{os}}=1/2$ for 50% overlap-save) govern the convergence rate and steady-state misadjustment?

**1. Scalar Discrete Algebraic Riccati Equation (DARE) and Unique Positive Root**

Fix bin $k$ and analyze a single partition ($P=1$) under stationary broadband excitation $\mathbb{E}[\lvert X[k,\ell]\rvert^2]=\sigma_X^2>0$, Markov decay $\alpha=\lvert a\rvert^2\in(0,1]$, constant process variance $\phi=\Phi>0$, and disturbance variance $r=\Psi^{\mathrm{DFT}}>0$. Define effective excitation $s\triangleq\rho_{\mathrm{os}}\sigma_X^2>0$. From Eq. (A-14), the posterior variance satisfies:

$$K[k,\ell]\,X[k,\ell]=\frac{s\,P^-[k,\ell]}{s\,P^-[k,\ell]+r},\qquad
P[k,\ell]=\left(1-\rho_{\mathrm{os}}\frac{s\,P^-[k,\ell]}{s\,P^-[k,\ell]+r}\right)P^-[k,\ell]=\frac{(1-\rho_{\mathrm{os}})s\bigl(P^-[k,\ell]\bigr)^2+r\,P^-[k,\ell]}{s\,P^-[k,\ell]+r}.$$

Combining this map with steady-state prediction $P_\infty^-=\alpha P_\infty+\phi$ and clearing the positive denominator $sP_\infty^-+r$ yields a quadratic DARE in $P_\infty^-$:

$$\underbrace{\bigl[1-\alpha(1-\rho_{\mathrm{os}})\bigr]s}_{A_q>0}\,(P_\infty^-)^2 + \underbrace{\bigl[(1-\alpha)r-s\phi\bigr]}_{B_q}\,P_\infty^- - r\phi = 0.\tag{A-15}$$

Because $\alpha\in(0,1]$ and $\rho_{\mathrm{os}}\in(0,1]$, we have $1-\alpha(1-\rho_{\mathrm{os}})\ge\rho_{\mathrm{os}}>0$ and hence $A_q>0$. Together with $-r\phi<0$, the discriminant $\Delta_q=B_q^2+4A_qr\phi$ strictly exceeds $B_q^2$, guaranteeing a **unique positive steady-state variance and optimal steady-state gain magnitude**:

$$P_\infty^-(k)=\frac{-B_q+\sqrt{B_q^2+4A_q r\phi}}{2A_q},\qquad
\lvert K_\infty(k)\rvert=\frac{\rho_{\mathrm{os}} P_\infty^-(k)\,\sigma_X(k)}{s\,P_\infty^-(k)+r}.\tag{A-16}$$

**Four limit checks**:

- **No-overlap scalar KF ($\rho_{\mathrm{os}}=1$)**: $A_q=s$, reducing at $\alpha=1$ to $P_\infty^-=(\phi+\sqrt{\phi^2+4\phi r/s})/2$, matching classical random-walk Kalman theory.
- **Static echo path ($\phi\to 0,\ \alpha=1$)**: $B_q=0$ and $r\phi=0$, so $P_\infty^-\to 0$ at rate $O(1/\ell)$.
- **Heavy double-talk ($r\to\infty,\ \alpha<1$)**: Expanding for $B_q\approx(1-\alpha)r\gg\sqrt{A_q r\phi}$ gives $P_\infty^-\to\phi/(1-\alpha)=\sigma_W^2$ while $\lvert K_\infty\rvert=O(1/r)\to 0$, braking adaptation smoothly.
- **High-SNR single-talk ($r\to 0,\ s\phi>0$)**: $P_\infty^-\to\phi/[1-\alpha(1-\rho_{\mathrm{os}})]$. At $\rho_{\mathrm{os}}=1/2$ and $\alpha=1$, $P_\infty^-=2\phi$, reflecting that 50% overlap-save observes half of the $2N$ spectral degrees of freedom per block.

**2. Contraction Bound, Optimal Process Covariance, and SS-RES**

Denote the one-step variance update by $P_{\ell+1}^-=\mathcal T(P_\ell^-)\triangleq\alpha P_\ell+\phi$. Differentiating $\mathcal T(P)$ for $P>0$ yields:

$$\mathcal T'(P)=\alpha\left[1-\rho_{\mathrm{os}}+\rho_{\mathrm{os}}\left(\frac{r}{sP+r}\right)^2\right]\in\bigl(\alpha(1-\rho_{\mathrm{os}}),\ \alpha\bigr).$$

For any positive excitation $s>0$ and $\alpha<1$ (or $P\ge P_{\min}>0$), $\mathcal T$ is a strict monotone contraction with constant $\gamma_{\mathrm{con}}=\sup_{P\ge P_{\min}}\mathcal T'(P)<1$. Hence $\lvert P_\ell^--P_\infty^-\rvert\le\gamma_{\mathrm{con}}^\ell\lvert P_0^--P_\infty^-\rvert$ converges geometrically from any positive initialization $P_0^-$.

From stationary Markov second-moment balance $\mathbb{E}[\lvert W_p\rvert^2]=\lvert a\rvert^2\mathbb{E}[\lvert W_p\rvert^2]+\Phi_p$, adding an echo-path-change boost $\Delta\Phi_{\mathrm{epc}}[k,\ell]$ produces the optimal state-transition covariance and the **state-space residual-echo PSD (SS-RES)** directly from posterior variances:

$$\Phi_p^\star[k,\ell]=(1-\lvert a\rvert^2)\,\mathbb{E}\!\left[\lvert W_p[k,\ell]\rvert^2\right]+\Delta\Phi_{\mathrm{epc}}[k,\ell],\qquad
\hat\Phi_{e_{\mathrm{res}}}[k,\ell]=\rho_{\mathrm{os}}\sum_{p=0}^{P-1}\lvert X[k,\ell-p]\rvert^2 P_p[k,\ell].\tag{A-17}$$

**Numerical check**: Set $\rho_{\mathrm{os}}=1/2$, $\sigma_X^2=4$ ($s=2$), $\alpha=0.98$, $\phi=0.04$, and $r=0.5$. Eq. (A-15) gives $A_q=1.02$ and $B_q=-0.07$; Eq. (A-16) yields $P_\infty^-\approx 0.1785$, posterior $P_\infty\approx 0.1413$, $K_\infty X\approx 0.4165$, and local contraction rate $\alpha(1-\rho_{\mathrm{os}}K_\infty X)\approx 0.7759$ (reducing initial error below $8\%$ in 10 blocks).

**Failure boundary**: If a sudden path shift occurs while $\Delta\Phi_{\mathrm{epc}}=0$ and raw $\lvert E^-\rvert^2$ is plugged into $\Psi^{\mathrm{DFT}}$, the jump in error is misclassified as double-talk, inflating $r$ and stalling adaptation. Practical systems pair PBFDKF with a shadow filter or energy-ratio detector that raises $\Delta\Phi_{\mathrm{epc}}>0$ during far-end single-talk path shifts.

---

## 7. Algorithm Selection Matrix and Industrial Engine Comparison

### 7.1 Selection Matrix Across Seven Linear Adaptive Architectures

| Algorithm | Primary Per-Sample Cost | Convergence Drivers | Double-Talk Control | Target Use Case |
|---|---|---|---|---|
| Time-domain NLMS | $O(L)$; about $2L$ with energy recursion | Input spectral spread, step size, path drift | External freeze or continuous step control | Short paths or minimal baselines |
| Proportionate IPNLMS | $O(L)$ plus proportionate weights | Faster on sparse peaks; modest gain on dense tails | External double-talk control required | Sparse acoustic impulse responses |
| Affine Projection APA | Direct $O(LK^2+K^3)$ | Order $K$, column correlation, $\delta$, noise | Must flush $K$-frame buffer after freeze | Low orders ($K=2$–$4$) for colored speech |
| Partitioned PBFDAF | Unconstrained $O(\log N+L/N)$; constrained adds $O((L/N)\log N)$ | Per-bin power scaling, block $N$, constraint rate | External freeze or continuous control | Mainstream real-time medium/long rooms |
| Subband SAF | Filter bank plus low-rate short filters | Subband flatness, oversampling, cross-band terms | External double-talk control required | Pipelines with existing oversampled banks |
| Full-Matrix RLS | $O(L^2)$ compute and memory | Forgetting $\lambda$, init loading, silence guard | Highly fragile under double-talk and silence | Very low-order blocks or offline benchmarks |
| Frequency Kalman PBFDKF | PBFDAF plus state and noise variances | Accuracy of $\mathbf Q$ and $\mathbf\Psi$ estimates | Intrinsic per-bin soft gating via $\mathbf\Psi$ | Time-varying paths requiring smooth double-talk |

### 7.2 Industrial Variants: WebRTC AEC3 vs SpeexDSP

| Engineering Axis | WebRTC AEC3 | SpeexDSP |
|---|---|---|
| **Core Frequency Engine** | Reblocks $10\ \mathrm{ms}$ host frames into 64-sample blocks ($2N=128$ radix-2 FFT, $4\ \mathrm{ms}$ at $16\ \mathrm{kHz}$ low band) | Alternate unconstrained MDF (AUMDF); for $P>1$, projects partition $p=0$ every block and rotates tail partitions once per block, cutting constraint transforms to $2/P$ |
| **Dual-Filter / Learning Rate** | **Main and shadow filters**: conservative main filter guards double-talk; aggressive NLMS-like shadow tracks path changes; cross-faded selection plus 5-block reset copying main back to shadow | Linear regression of output versus estimated echo power spectrum estimates echo leakage and continuously adapts learning rate ([Valin, 2007](https://jmvalin.ca/papers/valin_tasl2007.pdf)) |
| **Delay & Timing Traps** | Ring buffer with two-stage delay tracking (downsampled matched filter histogram plus main-filter peak block alignment); clamps host-reported delay to $0$–$500\ \mathrm{ms}$ | Async play/capture wrapper bypasses raw mic frames on reference underrun or early capture startup; queues mono frame lengths and does not handle interleaved multichannel streams |
| **Post-Processing & Debug** | Linear ERLE drives residual spectrum estimation (linear scale, exponential tail, saturation margin) into RES/CNG; always log both linear residual and post-RES output | Separate preprocessor handles residual suppression; inspect underrun counters and inject staggered impulses across channels before tuning |

### 7.3 WebRTC AEC3 Main/Shadow Filter Switching Criteria and Linear ERLE Confidence Estimation

Chapter 6 outlines how WebRTC AEC3 (Chromium `modules/audio_processing/aec3/`) reblocks $10\ \mathrm{ms}$ host frames into 64-sample blocks ($2N=128$ FFT, 65 one-sided bins). Upstream code renames the legacy main and shadow filters to `RefinedFilter` and `CoarseFilter`. Below we detail the switching mathematics and linear ERLE confidence estimator.

**1. Dual-Filter Parallel Adaptation and Asymmetric Hysteresis Switching**

For block $\ell$ ($N=64$), define block energies $E_{\mathrm{ref}}^2[\ell]=\|\vec e_{\mathrm{ref}}[\ell]\|_2^2$, $E_{\mathrm{crs}}^2[\ell]=\|\vec e_{\mathrm{crs}}[\ell]\|_2^2$, and $D^2[\ell]=\|\vec d[\ell]\|_2^2$. The coarse (shadow) filter uses an aggressive NLMS-like step to track sudden path changes, whereas the refined (main) filter uses a conservative quasi-Kalman step (`RefinedFilterUpdateGain`) driven by online echo-leakage variance to resist double-talk.

`SubtractorOutputAnalyzer` tracks a consecutive win counter $c_{\mathrm{sw}}[\ell]$ and switches or resets coefficients under asymmetric hysteresis thresholds (typical defaults $\eta_{\mathrm{sw}}\approx 0.7$, $\eta_d\approx 0.5$, $\eta_{\mathrm{div}}\approx 1.5$, $N_{\mathrm{sw}}=5$ blocks):

$$\begin{cases}
\mathbf W_{\mathrm{ref}}\leftarrow\mathbf W_{\mathrm{crs}},\ c_{\mathrm{sw}}\leftarrow 0, & \text{if } E_{\mathrm{crs}}^2[\ell]<\eta_{\mathrm{sw}}E_{\mathrm{ref}}^2[\ell]\ \text{and}\ E_{\mathrm{crs}}^2[\ell]<\eta_d D^2[\ell]\ \text{for } N_{\mathrm{sw}}\text{ blocks},\\[4pt]
\mathbf W_{\mathrm{crs}}\leftarrow\mathbf W_{\mathrm{ref}},\ c_{\mathrm{sw}}\leftarrow 0, & \text{if } E_{\mathrm{crs}}^2[\ell]>\eta_{\mathrm{div}}E_{\mathrm{ref}}^2[\ell]\ \text{ (shadow divergence reset)}.
\end{cases}\tag{A-18}$$

The condition $E_{\mathrm{crs}}^2[\ell]<\eta_d D^2[\ell]$ ensures the shadow filter replaces the main filter only when it delivers genuine echo reduction rather than matching a diverged main path. Conversely, if double-talk pushes the aggressive shadow filter to diverge, the second branch immediately restores the conservative main weights into the shadow filter.

```text
  x[l] (aligned) ─┬─► RefinedFilter (main: quasi-Kalman) ─► e_ref, y_ref
                  └─► CoarseFilter  (shadow: fast NLMS)  ─► e_crs, y_crs
                                     │
                                     ▼
                [SubtractorOutputAnalyzer Hysteresis Rule (A-18)]
                  5-block shadow win -> W_ref <- W_crs (takeover)
                  E_crs^2 > 1.5 E_ref^2 -> W_crs <- W_ref (reset)
                                     │
                                     ▼
                [ErleEstimator Asymmetric Smooth + Reverb -> R^2 (A-19)]
                                     │
                                     ▼
                [SuppressionGain + CNG Floor -> 10 ms Output Frame]
```

**2. Per-Bin Linear ERLE Confidence and Residual-Echo PSD Coupling**

Whenever far-end excitation exceeds threshold ($\bar X^2[k,\ell]>\tau_X$) and predicted echo rises above the noise floor, `ErleEstimator` forms instantaneous linear cancellation $\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell]=\bar Y_{\mathrm{ref}}^2[k,\ell]/\max(\bar E_{\mathrm{ref}}^2[k,\ell],\varepsilon_{\mathrm{reg}})$. To avoid overestimating cancellation during double-talk while dropping confidence rapidly on path shifts, AEC3 applies **slow-rise, fast-fall asymmetric smoothing** ($0<\alpha_{\uparrow}\ll\alpha_{\downarrow}<1$):

$$\begin{aligned}
\widehat{\mathrm{ERLE}}[k,\ell] &= \begin{cases}
(1-\alpha_{\uparrow})\,\widehat{\mathrm{ERLE}}[k,\ell-1]+\alpha_{\uparrow}\,\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell], & \widehat{\mathrm{ERLE}}_{\mathrm{inst}}>\widehat{\mathrm{ERLE}}[k,\ell-1],\\
(1-\alpha_{\downarrow})\,\widehat{\mathrm{ERLE}}[k,\ell-1]+\alpha_{\downarrow}\,\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell], & \text{otherwise},
\end{cases}\\[4pt]
R_{\mathrm{rev}}^2[k,\ell] &= \gamma_{\mathrm{rev}}R_{\mathrm{rev}}^2[k,\ell-1]+(1-\gamma_{\mathrm{rev}})\,\beta_{\mathrm{rev}}\bar Y_{\mathrm{ref}}^2[k,\ell],\\[4pt]
R^2[k,\ell] &= \begin{cases}
\dfrac{\bar Y_{\mathrm{ref}}^2[k,\ell]}{\max\!\bigl(\widehat{\mathrm{ERLE}}_{\mathrm{eff}}[k,\ell],\,1\bigr)} + R_{\mathrm{rev}}^2[k,\ell], & \text{linear unsaturated regime},\\[6pt]
\kappa_{\mathrm{sat}}\,\widehat{\mathrm{ERL}}[k,\ell]\,\bar X^2[k,\ell] + R_{\mathrm{rev}}^2[k,\ell], & \text{saturated regime (SaturatedEcho)}.
\end{cases}
\end{aligned}\tag{A-19}$$

Here $\widehat{\mathrm{ERLE}}_{\mathrm{eff}}[k,\ell]\in[1,\mathrm{ERLE}_{\max}]$ combines per-bin and fullband lower-bound confidence, while $\gamma_{\mathrm{rev}}\in(0,1)$ tracks late reverberation beyond the 48–52 ms linear filter span. `SuppressionGain` maps $R^2[k,\ell]$, residual power, and noise PSD into a smooth Wiener gain $G[k,\ell]$, and CNG fills deep suppression notches with power-matched comfort noise.

---

## 8. End-to-End Complex Gradient Derivations for Hybrid Neural AEC (NKF-AEC and Align-ULCNet)

Chapter 6 introduces hybrid neural-physical AEC pipelines. When recursive linear filters or latent alignment modules are trained end-to-end inside complex neural networks, gradients must propagate cleanly through recursive state updates and power-compressed spectral losses. Using Wirtinger calculus ([Math Card M-07](math-toolbox.md#card-m07)), this section derives the exact complex gradients for **NKF-AEC** and **Align-ULCNet**.

### 8.1 NKF-AEC: Complex GRU Kalman Gain and TBPTT Adjoint Recursion

**Neural Kalman Filtering (NKF-AEC)** ([Yang et al., 2022](https://arxiv.org/abs/2207.11388); surveyed in [Seidel et al., 2025](https://arxiv.org/abs/2501.16367)) retains a linear $L$-tap frequency-domain filter $\hat{\vec h}[k,\ell]\in\mathbb{C}^L$ with reference lag vector $\vec x[k,\ell]\in\mathbb{C}^L$ at each bin $k$. A lightweight complex GRU shared across all bins (KGNet, hidden width $L^2+2$; $18$ units and $5.3\mathrm{K}$ total parameters at $L=4$) predicts the complex Kalman gain $\vec k_\theta[k,\ell]\in\mathbb{C}^L$:

$$E[k,\ell]=D[k,\ell]-\vec x^\top[k,\ell]\hat{\vec h}[k,\ell-1],\qquad
\hat{\vec h}[k,\ell]=\hat{\vec h}[k,\ell-1]+\vec k_\theta[k,\ell]\,E[k,\ell].$$

Define the linear state-transition operator $\mathbf M[k,\ell]\triangleq\mathbf I_L-\vec k_\theta[k,\ell]\vec x^\top[k,\ell]\in\mathbb{C}^{L\times L}$, so $\hat{\vec h}[k,\ell]=\mathbf M[k,\ell]\hat{\vec h}[k,\ell-1]+\vec k_\theta[k,\ell]D[k,\ell]$. For a real-valued spectral loss over a truncated window $\ell=1,\dots,T_b$, $\mathcal J_{\mathrm{NKF}}(\theta)=\sum_{\ell=1}^{T_b}\sum_k\mathcal L\bigl(E[k,\ell], S[k,\ell]\bigr)$, introduce the adjoint state $\vec\lambda[k,\ell]\triangleq\frac{\partial\mathcal J_{\mathrm{NKF}}}{\partial\hat{\vec h}^*[k,\ell]}\in\mathbb{C}^L$.

Because both $E[k,\ell]$ and $\hat{\vec h}[k,\ell]$ are holomorphic in $\hat{\vec h}[k,\ell-1]$, substituting $\mathrm dE[k,\ell]=-\vec x^\top[k,\ell]\mathrm d\hat{\vec h}[k,\ell-1]$ and $\mathrm d\hat{\vec h}[k,\ell]=\mathbf M[k,\ell]\mathrm d\hat{\vec h}[k,\ell-1]+E[k,\ell]\mathrm d\vec k_\theta[k,\ell]$ into the real total differential $\mathrm d\mathcal J_{\mathrm{NKF}}$ and collecting conjugate-transpose coefficients yields the **exact reverse-time Wirtinger adjoint recursion and KGNet gradient**:

$$\begin{aligned}
\frac{\partial\mathcal J_{\mathrm{NKF}}}{\partial\vec k_\theta^*[k,\ell]} &= E^*[k,\ell]\,\vec\lambda[k,\ell],\\
\vec\lambda[k,\ell-1] &= \bigl(\mathbf I_L-\vec x^*[k,\ell]\vec k_\theta^H[k,\ell]\bigr)\vec\lambda[k,\ell] - \frac{\partial\mathcal L}{\partial E^*[k,\ell]}\,\vec x^*[k,\ell] + \vec g_{\mathrm{in}}[k,\ell],
\end{aligned}\tag{A-20}$$

with terminal condition $\vec\lambda[k,T_b]=\vec 0$ (if the loss also supervises the posterior error $E^+[k,\ell]=D[k,\ell]-\vec x^\top[k,\ell]\hat{\vec h}[k,\ell]$, add $-\frac{\partial\mathcal L}{\partial(E^+)^*}\vec x^*[k,\ell]$ to $\vec\lambda[k,\ell]$). Here $\vec g_{\mathrm{in}}[k,\ell]$ denotes the indirect neural gradient returning through KGNet input features $[\Delta\hat{\vec h}, E]$.

**Stability boundary**: Reverse-time backpropagation multiplies $\vec\lambda$ repeatedly by $\mathbf I_L-\vec x^*[k,\tau]\vec k_\theta^H[k,\tau]$. If its spectral radius exceeds $1$ across a batch, long-horizon TBPTT explodes exponentially or pushes the adaptive weights off the physical echo path. Training therefore requires bounded truncation length $T_b$, gradient norm clipping, or an explicit upper-bound constraint on linear residual error (constrained recursive training).

### 8.2 Align-ULCNet: Latent Cross-Attention Alignment and Compressed Complex Spectrum Gradient

**Align-ULCNet** ([Shetu et al., 2024](https://arxiv.org/abs/2410.13620)) encodes the linear AEC residual $E[k,\ell]$ and unaligned far-end reference $X[k,\ell]$ into causal latent streams $\vec z_{\mathrm{near}}[\ell]$ and $\vec z_{\mathrm{far}}[\ell]$. A **latent time-alignment (TA) cross-attention module** softly aligns candidate lags $d\in\{0,\dots,d_{\max}-1\}$:

$$\alpha[\ell,d]=\frac{\exp\!\bigl(\langle\vec q[\ell],\vec k[\ell-d]\rangle/\sqrt{d_k}\bigr)}{\sum_{j=0}^{d_{\max}-1}\exp\!\bigl(\langle\vec q[\ell],\vec k[\ell-j]\rangle/\sqrt{d_k}\bigr)},\qquad
\vec z_{\mathrm{far}}^{\mathrm{al}}[\ell]=\sum_{d=0}^{d_{\max}-1}\alpha[\ell,d]\,\vec v[\ell-d].$$

Even if a sudden delay jump unlocks the linear front end, the softmax alignment gradient $\frac{\partial\vec z_{\mathrm{far}}^{\mathrm{al}}}{\partial\langle\vec q,\vec k_d\rangle}=\alpha[\ell,d]\bigl(\vec v[\ell-d]-\vec z_{\mathrm{far}}^{\mathrm{al}}[\ell]\bigr)/\sqrt{d_k}$ stays smooth and bounded, re-centering far-end energy in latent space without gradient discontinuity.

To preserve quiet consonants alongside complex phase accuracy, the decoder output $\hat S[k,\ell]$ is trained with a **power-law compressed magnitude-plus-complex loss** at exponent $c\in(0,1)$ (typically $c=0.3$). With stabilizer $\varepsilon_{\mathrm{reg}}>0$, define safe magnitude $r_{\hat S}=(\lvert\hat S\rvert^2+\varepsilon_{\mathrm{reg}})^{1/2}$ and compressed spectrum $\tilde S=r_{\hat S}^{c-1}\hat S$ (similarly $r_S, \tilde S_{\mathrm{tar}}$):

$$\mathcal J_{\mathrm{comp}}=\sum_{k,\ell}\Bigl[(1-\alpha_{\mathrm c})\bigl(r_S^c[k,\ell]-r_{\hat S}^c[k,\ell]\bigr)^2 + \alpha_{\mathrm c}\bigl\lvert\tilde S_{\mathrm{tar}}[k,\ell]-\tilde S[k,\ell]\bigr\rvert^2\Bigr].\tag{A-21}$$

**Step-by-step Wirtinger gradient**: Dropping $[k,\ell]$ and writing $z=\hat S$, $r=(\lvert z\rvert^2+\varepsilon_{\mathrm{reg}})^{1/2}$, $\tilde z=r^{c-1}z$, and $\delta_{\mathrm c}=\tilde z-\tilde S_{\mathrm{tar}}$, we differentiate using $\frac{\partial r}{\partial z^*}=\frac{z}{2r}$:

$$\frac{\partial (r^c)}{\partial z^*}=\frac{c}{2}r^{c-2}z,\qquad
\frac{\partial \tilde z}{\partial z^*}=\frac{c-1}{2}r^{c-3}z^2,\qquad
\frac{\partial \tilde z^*}{\partial z^*}=r^{c-1}+\frac{c-1}{2}r^{c-3}\lvert z\rvert^2.$$

Applying the product rule and combining $\delta_{\mathrm c}\lvert z\rvert^2+\delta_{\mathrm c}^*z^2=2\operatorname{Re}(\delta_{\mathrm c}z^*)z$ gives the exact end-to-end complex gradient:

$$\frac{\partial\mathcal J_{\mathrm{comp}}}{\partial\hat S^*[k,\ell]}=(1-\alpha_{\mathrm c})\,c\bigl(r_{\hat S}^c-r_S^c\bigr)r_{\hat S}^{c-2}\hat S + \alpha_{\mathrm c}\Bigl[r_{\hat S}^{c-1}\delta_{\mathrm c}+(c-1)\,r_{\hat S}^{c-3}\operatorname{Re}\bigl(\delta_{\mathrm c}\hat S^*\bigr)\,\hat S\Bigr].\tag{A-22}$$

**Limit and singularity checks**:

- **Uncompressed limit ($c=1$)**: The $(c-1)$ term vanishes and the complex branch simplifies to the standard MSE gradient $\hat S-S$.
- **Exact phase alignment ($\varepsilon_{\mathrm{reg}}\to 0,\ \angle\hat S=\angle S$)**: Here $\operatorname{Re}(\delta_{\mathrm c}\hat S^*)=(r_{\hat S}^c-r_S^c)r_{\hat S}$, so the complex branch collapses to $[1+(c-1)]r_{\hat S}^{c-2}(r_{\hat S}^c-r_S^c)\hat S$, matching the magnitude branch identically.
- **Silent-bin singularity**: Without $\varepsilon_{\mathrm{reg}}$, $r_{\hat S}^{c-1}=\lvert\hat S\rvert^{-0.7}\to\infty$ as $\lvert\hat S\rvert\to 0$ at $c=0.3$, producing `NaN` gradients on silent bins. Keep $\varepsilon_{\mathrm{reg}}\in[10^{-12},10^{-8}]$ inside the square root together with gradient clipping.

---

## Primary References

- Avargel, Y. & Cohen, I. (2007), *System Identification in the Short-Time Fourier Transform Domain With Crossband Filtering*, *IEEE TASLP* 15(4), 1305–1319. [PDF](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)
- Gilloire, A. & Vetterli, M. (1992), *Adaptive Filtering in Subbands with Critical Sampling: Analysis, Experiments, and Application to Acoustic Echo Cancellation*, *IEEE TSP* 40(8), 1862–1875. [DOI](https://doi.org/10.1109/78.149989)
- Lee, K. A. & Gan, W. S. (2004), *Improving Convergence of the NLMS Algorithm Using Constrained Subband Updates*, *IEEE SPL* 11(9), 736–739. [DOI](https://doi.org/10.1109/LSP.2004.833445)
- Duttweiler, D. L. (2000), *Proportionate Normalized Least-Mean-Squares Adaptation in Echo Cancelers*, *IEEE TSAP* 8(5), 508–518. [DOI](https://doi.org/10.1109/89.861368); Benesty, J. & Gay, S. L. (2002), *An Improved PNLMS Algorithm*, *ICASSP 2002*. [Link](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/)
- Ozeki, K. & Umeda, T. (1984), *An Adaptive Filtering Algorithm Using an Orthogonal Projection to an Affine Subspace*, *IEICE* 67-A(5), 19–27. [DOI](https://doi.org/10.1002/ecja.4400670503)
- Enzner, G. & Vary, P. (2006), *Frequency-Domain Adaptive Kalman Filter for Acoustic Echo Control in Hands-Free Telephones*, *Signal Processing* 86(6), 1140–1156. [DOI](https://doi.org/10.1016/j.sigpro.2005.09.013)
- Kuech, F., Mabande, E. & Enzner, G. (2014), *State-Space Architecture of the Partitioned-Block-Based Acoustic Echo Controller*, *ICASSP 2014*, 1295–1299. [DOI](https://doi.org/10.1109/ICASSP.2014.6853806)
- Valin, J.-M. (2007), *On Adjusting the Learning Rate in Frequency Domain Echo Cancellation with Double-Talk*, *IEEE TASLP* 15(3), 1030–1034. [PDF](https://jmvalin.ca/papers/valin_tasl2007.pdf)
- Zhu, Z. et al. (2021), *Stereophonic Acoustic Echo Cancellation Using State-Space Partitioned-Block Frequency-Domain Kalman Filter*, *Interspeech 2021*. [PDF](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf)
- Yang, D., Jiang, F., Wu, W., Fang, X. & Cao, M. (2022), *Low-Complexity Acoustic Echo Cancellation with Neural Kalman Filtering*, *arXiv:2207.11388*. [arXiv](https://arxiv.org/abs/2207.11388)
- Seidel, E., Haubner, T., Brendel, A., Kellermann, W. et al. (2025), *State-Space Acoustic Echo Cancellation Meets Deep Learning*, *IEEE Signal Processing Magazine*, *arXiv:2501.16367*. [arXiv](https://arxiv.org/abs/2501.16367)
- Shetu, S. S., Desiraju, N. K., Mack, W. & Habets, E. A. P. (2024), *Align-ULCNet: Towards Low-Complexity and Robust Acoustic Echo and Noise Reduction*, *arXiv:2410.13620*. [arXiv](https://arxiv.org/abs/2410.13620)
