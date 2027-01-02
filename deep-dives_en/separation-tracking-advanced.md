🌐 [简体中文](../deep-dives/separation-tracking-advanced.md) ｜ **English**

> **Layer 2 Advanced Deep Dive** | [Deep-Dives Overview](README.md) | [Unified Mathematical Toolbox](math-toolbox.md)

---

# Advanced Dereverberation, Speech Separation, and Multi-Target Tracking

This handbook provides the extended derivations and failure boundaries for Chapters 7, 8, and 9. It covers multichannel exact inverse filtering (MINT and Cross-Relation) and complex weighted online RLS-WPE, full-rank MNMF/FastMNMF, TRINICON, OverIVA, and cACGMM matrix-perturbation monotonicity, plus Itô SDE discretization for Ornstein–Uhlenbeck motion, UKF fourth-order moment accuracy, GM-PHD/LMB/OSPA/GOSPA multi-target tracking, and the Singer maneuvering acceleration model. Supporting matrix calculus and statistical lemmas appear in the [Unified Mathematical Toolbox](math-toolbox.md).

---

## 1. Advanced Dereverberation: MINT, Cross-Relation, and Online RLS-WPE

### 1.1 Multichannel Inverse Theorem (MINT) and Sylvester Rank Boundaries

Room impulse responses typically contain non-minimum-phase zeros outside the unit circle (such as $H_1(z) = 1 - 2z^{-1}$), causing single-channel causal inversion to blow up exponentially as $2^n$. **MINT** ([Miyoshi & Kaneda, 1988](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)) replaces polynomial division with a finite-length FIR combination across $M \ge 2$ microphones:

$$\sum_{m=1}^{M} H_m(z)\,U_m(z) = z^{-d_0},\qquad \mathcal H\vec u = \vec e_{d_0},\tag{C-1}$$

where $\mathcal H \in \mathbb{R}^{(N_h+N_u+1)\times M(N_u+1)}$ is the generalized Sylvester convolution matrix. Reaching any legal delay $d_0$ (full row rank) requires $N_u \ge \lceil(N_h - M + 1)/(M - 1)\rceil$:

- **Two microphones ($M = 2, N_u = N_h - 1$)**: Square $\mathcal H$ has full rank if and only if $H_1(z)$ and $H_2(z)$ are coprime (sharing no non-zero finite root) with non-degenerate endpoints.
- **Three or more microphones ($M \ge 3$)**: Coprimeness alone does not guarantee full row rank at the minimum order. For $M = 3, N_h = 2, N_u = 0$, the coprime polynomials $H_1 = 1+z^{-1}+z^{-2}$, $H_2 = 2+2z^{-1}+3z^{-2}$, and $H_3 = 3+3z^{-1}+5z^{-2}$ yield rank-2 $\mathcal H = \begin{bmatrix}1&2&3\\1&2&3\\1&3&5\end{bmatrix}$, leaving delays $0$ and $1$ unachievable while delay $2$ is solved by $\vec u = [-2, 1, 0]^\top$.

**Near-common-zero noise amplification**: For two-tap paths $H_1 = 1+a z^{-1}$ and $H_2 = 1+b z^{-1}$ under $u_1 + u_2 = 1$, exact weights are $u_1 = -b/(a-b)$ and $u_2 = a/(a-b)$. When $a = 0.5$ and $b = 0.49$, weights explode to $u_1 = -49$ and $u_2 = 50$, amplifying independent noise by $(-49)^2 + 50^2 = 4901\times$ ($+36.9\ \mathrm{dB}$). Adding direct-constrained regularization $\varepsilon_{\mathrm{MINT}} = \sigma^2 / P_s$ retains mild reflection ($\lvert r\rvert = 0.33$) while cutting noise amplification to $545\times$ and total MSE by roughly two-thirds.

### 1.2 Cross-Relation (CR) Blind Identification and Stereophonic AEC Duality

For noiseless $M$-channel SIMO observations $x_m[n] = (h_m * s)[n]$, convolution commutativity yields the **Cross-Relation (CR)** identity (Xu et al., 1995):

$$x_i[n] * h_j[n] - x_j[n] * h_i[n] = 0\quad(\forall\,1 \le i < j \le M),\qquad \begin{bmatrix}\mathbf X_2 & -\mathbf X_1\end{bmatrix}\begin{bmatrix}\vec h_1\\ \vec h_2\end{bmatrix} = \vec 0\ (M=2).\tag{C-2}$$

This is the exact algebraic twin of the stereophonic AEC non-uniqueness nullspace $(g_2 * x_1) - (g_1 * x_2) = 0$. Stacking all $\binom{M}{2}$ pairs forms $\mathbf X_{\mathrm{CR}}\vec h = \vec 0$, whose 1D right nullspace identifies the rooms up to a global scalar under coprime true order and persistent excitation. In real rooms, CR + MINT breaks down under additive noise, near-common zeros, and order overestimation ($L > L_{\mathrm{true}}$ inflates the nullspace to dimension $L - L_{\mathrm{true}} + 1$).

### 1.3 Complex Weighted Online RLS-WPE and Silence-Windup Protection

With zero continuous loading ($\varepsilon = 0$) and decaying prior $\mathbf R_0$, define $\mathbf\Psi_\ell = \mathbf R_\ell^{-1}$ for $\mathbf R_\ell = \alpha\mathbf R_{\ell-1} + \lambda_\ell^{-1}\vec q_\ell\vec q_\ell^H$ and $\vec r_\ell = \alpha\vec r_{\ell-1} + \lambda_\ell^{-1}\vec q_\ell X_\ell^*$. Applying the Sherman–Morrison identity ([Math Card M-04](math-toolbox.md#card-m04)) confirms $\mathbf\Psi_\ell(\vec q_\ell/\lambda_\ell) = \vec k_\ell$ and yields the $O(D^2)$ online RLS-WPE recursion ([Drude et al., 2018](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)):

$$\vec k_\ell = \frac{\mathbf\Psi_{\ell-1}\vec q_\ell}{\alpha\lambda_\ell + \vec q_\ell^H\mathbf\Psi_{\ell-1}\vec q_\ell},\qquad
\mathbf\Psi_\ell = \frac{1}{\alpha}\Bigl(\mathbf\Psi_{\ell-1} - \vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1}\Bigr),\qquad
\vec g_\ell = \vec g_{\ell-1} + \vec k_\ell\bigl(E_\ell^{\mathrm{prior}}\bigr)^*.\tag{C-3}$$

**Two silence-divergence mechanisms**: First, during silence ($\vec q_\ell \approx \vec 0$), $\mathbf\Psi_\ell \approx \alpha^{-1}\mathbf\Psi_{\ell-1}$ grows exponentially; at $\alpha = 0.99$ ($8\ \mathrm{ms}$ hop), just $8\ \mathrm{s}$ (1000 frames) inflates $\mathbf\Psi$ by $2.32\times 10^4$, driving the first resumption gain to $70.06$ and producing a **`+36.80 dB` onset blast**. Second, unprotected $\lambda_\ell \to 0$ removes denominator damping. Production pipelines must pair a causal power floor $\lambda_{\min}$ with energy-gated freeze and convex diagonal pullback whenever $e_\ell = \lvert X_\ell\rvert^2 + \|\vec q_\ell\|_2^2 < \tau_e$:

$$\vec g_\ell = \vec g_{\ell-1},\qquad \mathbf\Psi_\ell = (1-\beta)\mathbf\Psi_{\ell-1} + \beta\delta^{-1}\mathbf I_D\qquad(0 \le \beta \le 1,\ e_\ell < \tau_e).\tag{C-4}$$

---

## 2. Advanced Separation: OverIVA, FastMNMF, TRINICON, and cACGMM Perturbation

### 2.1 Full-Rank MNMF, FastMNMF Joint Diagonalization, and TRINICON

For underdetermined mixtures ($N > M$) or reverberant full-rank sources, **MNMF** models each source image as $\vec c_{n}[k,\ell] \sim \mathcal{CN}(\vec 0, \lambda_n[k,\ell]\mathbf G_n[k])$, with mixture covariance $\mathbf R[k,\ell] = \sum_n \lambda_n[k,\ell]\mathbf G_n[k]$ and multichannel Wiener reconstruction $\hat{\vec c}_n = \mathbf R_n\mathbf R^{-1}\vec x$.

**FastMNMF** ([Sekiguchi et al., 2019](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf); [2020](https://doi.org/10.1109/TASLP.2020.3019181)) assumes a shared invertible diagonalizer $\mathbf Q[k]$ satisfying $\mathbf Q[k]\mathbf G_n[k]\mathbf Q^H[k] = \operatorname{diag}(\vec g_n[k])$. With $\tilde{\vec x}[k,\ell] = \mathbf Q[k]\vec x[k,\ell]$ and $d_m[k,\ell] = \sum_n \lambda_n[k,\ell]g_{n,m}[k]$, per-frame $O(M^3)$ inversions collapse into scalar divisions ($54\times$ lower cost at $M=16$):

$$J_{\mathrm{FastMNMF}} = \sum_{k,\ell,m}\left(\frac{\lvert\tilde x_m[k,\ell]\rvert^2}{d_m[k,\ell]} + \ln d_m[k,\ell]\right) - 2L\sum_k\ln\lvert\det\mathbf Q[k]\rvert.\tag{C-5}$$

The trailing Jacobian $-2L\sum_k\ln\lvert\det\mathbf Q[k]\rvert$ balances scaling invariance when multiplying $\mathbf Q$ by $2$ and $\vec g_n$ by $4$. Algebraically, any two Hermitian PSD matrices are jointly diagonalizable by congruence, whereas three or more generally are not. **TRINICON** operates directly in the time domain with long FIR demixing filters exploiting non-whiteness, non-stationarity, and non-Gaussianity, bypassing frequency permutation ambiguity at the cost of slow convergence and large parameter counts.

### 2.2 OverIVA: Schur-Complement Orthogonality and Closed-Form Background Block

When $M > N_{\mathrm{tar}}$, pre-reducing dimensions via PCA can discard weak target speakers into the nullspace of strong noise. **OverIVA** ([Scheibler & Ono, 2019](https://arxiv.org/html/1905.07880v2)) retains all $M$ channels by splitting $\mathbf W$ into target rows $\mathbf W_{\mathrm{tar}} \in \mathbb{C}^{N_{\mathrm{tar}}\times M}$ (Laplace prior) and stationary Gaussian background rows $\mathbf U \in \mathbb{C}^{M_{\mathrm{bg}}\times M}$ ($M_{\mathrm{bg}} = M - N_{\mathrm{tar}}$).

Eliminating optimal background covariance $\hat{\mathbf R}_{\mathrm{bg}} = \mathbf\Sigma_{\mathrm{bb}}$ and applying the Schur-complement determinant identity ([Math Card M-04](math-toolbox.md#card-m04)) to $\mathbf W\mathbf C\mathbf W^H = \begin{bmatrix}\mathbf\Sigma_{\mathrm{tt}} & \mathbf\Sigma_{\mathrm{tb}}\\ \mathbf\Sigma_{\mathrm{tb}}^H & \mathbf\Sigma_{\mathrm{bb}}\end{bmatrix}$ proves:

$$\ln\det\mathbf\Sigma_{\mathrm{bb}} - 2\ln\lvert\det\mathbf W\rvert = -\ln\det\!\bigl(\mathbf\Sigma_{\mathrm{tt}} - \mathbf\Sigma_{\mathrm{tb}}\mathbf\Sigma_{\mathrm{bb}}^{-1}\mathbf\Sigma_{\mathrm{tb}}^H\bigr) + \ln\det\mathbf C \ge -\ln\det\mathbf\Sigma_{\mathrm{tt}} + \ln\det\mathbf C.$$

The minimum holds uniquely when $\mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H = \mathbf 0$. Parameterizing $\mathbf U = [\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$ and partitioning $\mathbf C\mathbf W_{\mathrm{tar}}^H = [\mathbf C_1^\top, \mathbf C_2^\top]^\top$ gives the closed-form refresh:

$$\mathbf U\mathbf C\mathbf W_{\mathrm{tar}}^H = \mathbf J\mathbf C_1 - \mathbf C_2 = \mathbf 0 \;\Longrightarrow\; \mathbf J = \mathbf C_2\mathbf C_1^{-1}.\tag{C-6}$$

Because $\mathbf C \succ \mathbf 0$ does not guarantee invertibility of the subblock $\mathbf C_1$, implementations should permute reference channels if $\mathbf C_1$ becomes ill-conditioned.

### 2.3 cACGMM Matrix Perturbation, MM Monotonicity, and Activity-Gating Pitfall

In Guided Source Separation (GSS), for unit-sphere normalized vectors $\vec z_\ell = \vec Y_\ell/\|\vec Y_\ell\|_2$ and fixed responsibilities $\gamma_\ell \ge 0$, the cACG shape subproblem is ([Boeddeker et al., 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf); [Ito et al., 2016](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)):

$$J_{\mathrm{cACG}}(\mathbf B) = \sum_\ell \gamma_\ell\bigl[\ln\det\mathbf B + M\ln(\vec z_\ell^H\mathbf B^{-1}\vec z_\ell)\bigr].\tag{C-7}$$

**1. First-order matrix perturbation**: Using $\delta(\mathbf B^{-1}) = -\mathbf B^{-1}(\delta\mathbf B)\mathbf B^{-1}$ and $\delta\ln\det\mathbf B = \operatorname{tr}(\mathbf B^{-1}\delta\mathbf B)$ yields:

$$\delta J_{\mathrm{cACG}}(\mathbf B) = \operatorname{tr}\!\left[\sum_\ell \gamma_\ell\left(\mathbf B^{-1} - M\frac{\mathbf B^{-1}\vec z_\ell\vec z_\ell^H\mathbf B^{-1}}{\vec z_\ell^H\mathbf B^{-1}\vec z_\ell}\right)\delta\mathbf B\right] = 0.$$

Multiplying on both sides by $\mathbf B$ and substituting old $\mathbf B^{(r)}$ into the denominator yields the M-step fixed-point update with trace normalization:

$$q_\ell^{(r)} = \vec z_\ell^H(\mathbf B^{(r)})^{-1}\vec z_\ell,\qquad \widetilde{\mathbf B}^{(r+1)} = \frac{M}{\sum_\ell\gamma_\ell}\sum_\ell\frac{\gamma_\ell}{q_\ell^{(r)}}\vec z_\ell\vec z_\ell^H,\qquad \mathbf B^{(r+1)} = M\frac{\widetilde{\mathbf B}^{(r+1)}}{\operatorname{tr}\widetilde{\mathbf B}^{(r+1)}}.\tag{C-8}$$

**2. MM monotonicity proof**: Set precision $\mathbf P = \mathbf B^{-1} \succ \mathbf 0$ and $\mathbf S^{(r)} = \widetilde{\mathbf B}^{(r+1)}$. Upper-bounding concave $\ln(\vec z_\ell^H\mathbf P\vec z_\ell)$ by its tangent at $q_\ell^{(r)}$ produces the convex surrogate $J_{\mathrm{cACG}}^+(\mathbf B\mid\mathbf B^{(r)}) = (\sum_\ell\gamma_\ell)[-\ln\det\mathbf P + \operatorname{tr}(\mathbf P\mathbf S^{(r)})] + \mathrm{const}$, uniquely minimized at $\mathbf B = \mathbf S^{(r)}$. Since trace scaling preserves $J_{\mathrm{cACG}}$, unregularized updates decrease cost monotonically; rank-deficient directions require shrinkage $(1-\delta)\mathbf B + \delta\mathbf I_M$.

**3. Activity-gated mixture weight pitfall**: Under binary gates $a_{j\ell}$, conditional log-likelihood $\sum_\ell\ln(\sum_j a_{j\ell}\pi_j p_j(\vec z_\ell)) - \sum_\ell\ln(\sum_j a_{j\ell}\pi_j)$ contains $\pi_j$ in both terms, so standard ungated averaging $\pi_j \leftarrow \frac{1}{L}\sum_\ell \gamma_{j\ell}$ does not guarantee monotonic likelihood ascent.

---

## 3. Advanced Tracking: Itô SDEs, UKF Fourth-Order Moments, and GM-PHD / OSPA

### 3.1 Variable-Step Motion and Exact Itô Discretization (OU Process)

Under variable time step $h > 0$, continuous white acceleration of intensity $q$ yields semigroup-consistent matrices:

$$\mathbf F(h) = \begin{bmatrix}1 & h\\ 0 & 1\end{bmatrix},\qquad \mathbf Q(h) = q\begin{bmatrix}h^3/3 & h^2/2\\ h^2/2 & h\end{bmatrix}.\tag{C-9}$$

To stop speakers from drifting during pauses, [Ward, Lehmann & Williamson (2003)](https://doi.org/10.1109/TSA.2003.818112) introduced the damped **Langevin (Ornstein–Uhlenbeck, OU) SDE** $\mathrm d\dot\theta + \beta\dot\theta\,\mathrm dt = \sqrt{2\beta}\bar v\,\mathrm dW_t$ ($\beta > 0$, steady-state velocity std $\bar v$). Integrating with factor $e^{\beta t}$, swapping integration order for $\theta(h) = \theta(0) + \int_0^h\dot\theta(\tau)\,\mathrm d\tau$, and applying Itô isometry ($\mathbb{E}[\int f\,\mathrm dW\int g\,\mathrm dW] = \int fg\,\mathrm du$) with $a = e^{-\beta h}$ yields:

$$\mathbf F_{\mathrm{OU}}(h) = \begin{bmatrix}1 & (1-a)/\beta\\ 0 & a\end{bmatrix},\qquad
\mathbf Q_{\mathrm{OU}}(h) = \bar v^2\begin{bmatrix}\dfrac{2\beta h - 3 + 4a - a^2}{\beta^2} & \dfrac{(1-a)^2}{\beta}\\ \dfrac{(1-a)^2}{\beta} & 1 - a^2\end{bmatrix}.\tag{C-10}$$

For small $x = \beta h < 10^{-2}$, replace the top-left numerator with $\frac{2}{3}x^3 - \frac{1}{2}x^4$ to prevent catastrophic cancellation. Holding $q = 2\beta\bar v^2$ fixed as $\beta \to 0$ recovers Eq. (C-9).

### 3.2 EKF Curvature Bias and UKF Fourth-Order Moment Proof

Under the book's clockwise azimuth convention ($a = r\sin\theta, b = r\cos\theta$), the observation Jacobian is $\mathbf H_t = [b/r^2,\ -a/r^2,\ 0,\ 0]$. First-order EKF drops quadratic curvature: for $y = r_0\cos\delta\theta$ ($r_0 = 2\ \mathrm m, \sigma_\theta = 0.4\ \mathrm{rad}$), exact expectation is $r_0 e^{-\sigma_\theta^2/2} \approx 1.846\ \mathrm m$, while EKF predicts $2.00\ \mathrm m$ ($0.154\ \mathrm m$ bias).

**UKF fourth-order proof** ([Julier & Uhlmann, 2004](https://doi.org/10.1109/JPROC.2003.823141)): For $x \sim \mathcal N(\mu, \sigma^2)$ and $y = a + b(x-\mu) + c(x-\mu)^2 + d(x-\mu)^3 + \cdots$, exact moments are $\mathbb{E}[y] = a + c\sigma^2 + O(\sigma^4)$ and $\operatorname{Var}(y) = b^2\sigma^2 + 2c^2\sigma^4 + 6bd\sigma^4 + O(\sigma^6)$. Propagating sigma points $\chi_0 = \mu, \chi_\pm = \mu \pm \sqrt{1+\lambda}\,\sigma$ ($\lambda = \alpha^2(1+\kappa)-1$) with $W_0^{(c)} = \frac{\lambda}{1+\lambda} + 1 - \alpha^2 + \beta$ gives $\bar y_{\mathrm{UT}} = a + c\sigma^2 + O(\sigma^4)$ and:

$$S_y = b^2\sigma^2 + \bigl(1 + \lambda - \alpha^2 + \beta\bigr)c^2\sigma^4 + 2bd(1+\lambda)\sigma^4 + O(\sigma^6).\tag{C-11}$$

Setting $\kappa = 0$ ($1 + \lambda = \alpha^2$) and $\beta = 2$ matches the exact $2c^2\sigma^4$ coefficient for any quadratic function of a Gaussian. On $y = 2\cos\theta$, UKF cuts mean bias from $0.154\ \mathrm m$ to $0.0041\ \mathrm m$. When $\lambda < 0$ creates negative $W_0^{(c)}$, $\mathbf S_y$ remains PSD in exact arithmetic whenever $\beta + \alpha^2\kappa/L \ge 0$, though tiny $\alpha$ risks cancellation; use $\alpha \in [0.1, 1]$ or square-root UKF ([van der Merwe & Wan, 2001](https://doi.org/10.1109/ICASSP.2001.940586)). For circular angles, unwrap sigma points locally around $y_0$ via $\operatorname{wrap}_\pi$.

### 3.3 Multi-Target Filtering: GM-PHD, LMB, and OSPA / GOSPA / MOTA

**1. GM-PHD closed-form recursion**
For a random finite set $X_t$, the **PHD** intensity $D_t(\vec x)$ integrates over region $A$ to the expected target count $\mathbb{E}[\lvert X_t \cap A\rvert]$. Under linear-Gaussian dynamics, **GM-PHD** ([Vo & Ma, 2006](https://doi.org/10.1109/TSP.2006.881190)) propagates a Gaussian mixture in polynomial $J_{t|t-1} \times \lvert Z_t\rvert$ time without enumerating global assignments:

$$\begin{aligned}
D_{t|t-1}(\vec x) &= \gamma_{\mathrm b,t}(\vec x) + \int f_t(\vec x\mid\vec\xi)p_S(\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi,\\
D_t(\vec x) &= (1 - p_D)D_{t|t-1}(\vec x) + \sum_{\vec z\in Z_t}\frac{p_D\,g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z) + \int p_D\,g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi},\\
w_t^{(j)}(\vec z) &= \frac{p_D w_{t|t-1}^{(j)} q_t^{(j)}(\vec z)}{\kappa_t(\vec z) + p_D\sum_l w_{t|t-1}^{(l)} q_t^{(l)}(\vec z)}.
\end{aligned}\tag{C-12}$$

**One-peak-to-two-peak hand check**: With one surviving speaker at $-20^\circ$ ($w_1 = 1.0, p_S = 0.95$), a birth component at $+26^\circ$ ($w_{\mathrm b} = 0.30$), and measurements $\{-20^\circ, +26^\circ\}$ ($p_D = 0.9, \kappa = 0.001, q = 0.10$), detection weights $0.988$ and $0.964$ merge with missed terms $0.095$ and $0.030$ into peaks $1.083$ and $0.994$ (both above the $0.5$ extraction threshold, total expected count $2.08$).

**2. LMB / $\delta$-GLMB and Single-Bernoulli Empty-Measurement Update**
PHD and CPHD lack native track identities. **LMB / $\delta$-GLMB** attach immutable birth labels $\ell^{(i)} = (t_b, k)$ and existence probabilities $r^{(i)}$. Upon an empty measurement $Z = \varnothing$, single-Bernoulli existence updates via $r^+ = \frac{r(1-p_D)}{1 - r p_D}$ (for $r = 0.8$, dropping to $0.286$ if $p_D = 0.9$ vs staying at $0.783$ during pauses with $p_D = 0.1$). **TOMHT** ([Reid, 1979](https://doi.org/10.1109/TAC.1979.1102177)) and **RBMCDA** ([McCormack et al., 2021](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf)) preserve competing association branches until later frames resolve crossing speakers.

**3. Multi-Target Metrics: OSPA, GOSPA, and MOTA / IDSW**
For ground truth $X$ ($m$ points), estimates $Y$ ($n \ge m$ points), cutoff $c > 0$, and order $p \ge 1$:

$$\begin{aligned}
d_p^{(c)}(X,Y) &= \left[\frac{1}{n}\left(\min_{\pi}\sum_{i=1}^m d_c(x_i, y_{\pi(i)})^p + c^p(n-m)\right)\right]^{1/p}\quad(\text{OSPA}),\\
D_{\mathrm G}^p(X,Y) &= \min_{\mathcal M}\left[\sum_{(i,j)\in\mathcal M} d(x_i, y_j)^p + \frac{c^p}{2}(m + n - 2\lvert\mathcal M\rvert)\right]\quad(\text{GOSPA},\ \alpha=2),\\
\mathrm{MOTA} &= 1 - \frac{\sum_t(\mathrm{FN}_t + \mathrm{FP}_t + \mathrm{IDSW}_t)}{\sum_t g_t}.
\end{aligned}\tag{C-13}$$

**Three-term check**: For $X = \{10^\circ, 50^\circ\}$ and $Y = \{12^\circ, 90^\circ\}$ ($p=1, c=10^\circ$), localization error is $2^\circ$ and the second pair exceeds $c$. OSPA divides by $n = 2$ to give $6.0^\circ$ ([Schuhmacher et al., 2008](https://doi.org/10.1109/TSP.2008.920469)), while GOSPA sums localization ($2^\circ$), missed ($5^\circ$), and false ($5^\circ$) into $12.0^\circ$ ([Rahmathullah et al., 2017](https://arxiv.org/abs/1601.05585)).

Because OSPA and GOSPA score unlabeled single-frame sets, always report `MOTA`/`IDSW` ([Bernardin & Stiefelhagen, 2008](https://doi.org/10.1155/2008/246309)) or `HOTA` ([Luiten et al., 2021](https://doi.org/10.1007/s11263-020-01375-2)) to catch track swaps.

### 3.4 Singer Maneuvering Acceleration Model and Small-Step Cancellation-Safe Discretization

Constant-velocity (CV) models lag when a talker makes a sharp turn or stops abruptly, whereas constant-acceleration (CA) models overshoot during steady walks or pauses. [Singer (1970)](https://doi.org/10.1109/TAES.1970.310128) bridges both regimes inside a single 3-D state $\vec x(t)=[\theta(t),\,\dot\theta(t),\,a(t)]^\top$ by modeling acceleration as a zero-mean exponentially correlated Gauss–Markov process.

**1. Continuous-Time SDE and White-Noise Spectral Density**

Let $\tau_m>0$ ($\mathrm s$) be the mean maneuver duration, $\alpha=1/\tau_m$ ($\mathrm s^{-1}$) the maneuver decay rate, and $\sigma_m^2$ ($\mathrm{deg}^2/\mathrm s^4$) the stationary acceleration variance so that $R_{aa}(\tau)=\sigma_m^2 e^{-\alpha|\tau|}$. Denoting angular velocity by $v(t)=\dot\theta(t)$, the continuous dynamics read:

$$\dot\theta(t)=v(t),\qquad \dot v(t)=a(t),\qquad \dot a(t)=-\alpha\,a(t)+w(t),\tag{C-14}$$

or $\dot{\vec x}(t)=\mathbf A\vec x(t)+\mathbf G\,w(t)$ with $\mathbf A=\begin{bmatrix}0&1&0\\0&0&1\\0&0&-\alpha\end{bmatrix}$, $\mathbf G=[0,0,1]^\top$, and continuous white noise $\mathbb{E}[w(t)w(\tau)]=2\alpha\sigma_m^2\,\delta(t-\tau)$ ($S_w=2\alpha\sigma_m^2$). Applying the integrating factor from [§3.1](#31-variable-step-motion-and-exact-itô-discretization-ou-process) gives $\lim_{t\to\infty}\operatorname{Var}[a(t)]=S_w/(2\alpha)=\sigma_m^2$, confirming the noise intensity $2\alpha\sigma_m^2$.

**2. Step-by-Step Derivation of $\mathbf F_{\mathrm{Singer}}(T,\alpha)$**

Expand $\mathbf F_{\mathrm{Singer}}(T,\alpha)=e^{\mathbf A T}=\sum_{k=0}^\infty\frac{T^k}{k!}\mathbf A^k$. Direct multiplication gives $\mathbf A^2=\begin{bmatrix}0&0&1\\0&0&-\alpha\\0&0&\alpha^2\end{bmatrix}$ and by induction $\mathbf A^k=(-\alpha)^{k-2}\mathbf A^2$ for all $k\ge 2$. Summing each entry of the third column against $e^{-\alpha T}=\sum_{k=0}^\infty\frac{(-\alpha T)^k}{k!}$ yields:

- Entry $(3,3)$: $1+\sum_{k=1}^\infty\frac{(-\alpha T)^k}{k!}=e^{-\alpha T}$;
- Entry $(2,3)$: $\sum_{k=1}^\infty\frac{T^k}{k!}(-\alpha)^{k-1}=\frac{1-e^{-\alpha T}}{\alpha}$;
- Entry $(1,3)$: $\sum_{k=2}^\infty\frac{T^k}{k!}(-\alpha)^{k-2}=\frac{e^{-\alpha T}-1+\alpha T}{\alpha^2}$.

Collecting all entries gives the exact discrete state-transition matrix:

$$\mathbf F_{\mathrm{Singer}}(T,\alpha)=\begin{bmatrix}
1 & T & \dfrac{\alpha T-1+e^{-\alpha T}}{\alpha^2}\\[6pt]
0 & 1 & \dfrac{1-e^{-\alpha T}}{\alpha}\\[6pt]
0 & 0 & e^{-\alpha T}
\end{bmatrix}.\tag{C-15}$$

Limit check: as $u=\alpha T\to 0$, expanding $e^{-u}=1-u+u^2/2-u^3/6+\cdots$ gives $F_{13}\to T^2/2$, $F_{23}\to T$, and $F_{33}\to 1$, recovering the exact constant-acceleration (CA) transition matrix.

**3. Exact Discrete Process-Noise Covariance $\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)$**

With impulse response $\vec g(s)=\mathbf F_{\mathrm{Singer}}(s,\alpha)\mathbf G=\bigl[\frac{\alpha s-1+e^{-\alpha s}}{\alpha^2},\,\frac{1-e^{-\alpha s}}{\alpha},\,e^{-\alpha s}\bigr]^\top$, Itô isometry integrates $\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)=2\alpha\sigma_m^2\int_0^T\vec g(s)\vec g(s)^\top\,\mathrm ds$. Substituting $x=\alpha s$ ($\mathrm ds=\mathrm dx/\alpha$) and integrating term-by-term gives the symmetric PSD closed form:

$$\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)=
\begin{bmatrix}
q_{11} & q_{12} & q_{13}\\
q_{12} & q_{22} & q_{23}\\
q_{13} & q_{23} & q_{33}
\end{bmatrix},\tag{C-16}$$

where, letting $u=\alpha T$, the six upper-triangular entries are:

$$\begin{aligned}
q_{11}&=\frac{\sigma_m^2}{\alpha^4}\!\left(1-e^{-2u}+2u+\frac{2}{3}u^3-2u^2-4u e^{-u}\right),\\
q_{12}&=\frac{\sigma_m^2}{\alpha^3}\!\left(e^{-2u}+1-2e^{-u}+2u e^{-u}-2u+u^2\right),\\
q_{13}&=\frac{\sigma_m^2}{\alpha^2}\!\left(1-e^{-2u}-2u e^{-u}\right),\\
q_{22}&=\frac{\sigma_m^2}{\alpha^2}\!\left(4e^{-u}-3-e^{-2u}+2u\right),\\
q_{23}&=\frac{\sigma_m^2}{\alpha}\!\left(1-e^{-u}\right)^2,\qquad
q_{33}=\sigma_m^2\!\left(1-e^{-2u}\right).
\end{aligned}\tag{C-17}$$

Consistency checks: Eqs. (C-15)–(C-17) satisfy $\mathbf Q(2T)=\mathbf F(T)\mathbf Q(T)\mathbf F(T)^\top+\mathbf Q(T)$ identically. Holding $S_w=2\alpha\sigma_m^2$ fixed as $\alpha\to 0$ recovers the white-jerk CA covariance; holding $q_{\mathrm{cv}}=2\sigma_m^2/\alpha$ fixed as $\alpha\to\infty$ reduces the top-left $2\times 2$ block to Eq. (C-9).

**4. Cancellation-Safe Taylor Expansion for Small Steps ($u=\alpha T<10^{-3}$)**

For $u\ll 1$, terms through $O(u^4)$ inside Eq. (C-17) cancel nearly identically: evaluating the $q_{11}$ bracket directly in IEEE 754 float64 suffers $13.2\%$ relative error at $u=10^{-3}$ and flips negative ($-1.14\times 10^{-17}$ vs. true $+1.00\times 10^{-21}$) at $u=10^{-4}$, destroying positive semidefiniteness. Switch to the following Taylor expansions whenever $u=\alpha T<10^{-3}$ (three terms keep the relative error of $q_{11}$ below $6\times 10^{-11}$ and all six covariance entries below $4\times 10^{-10}$ at $u=10^{-3}$):

$$\begin{aligned}
F_{13}&=T^2\!\left(\frac{1}{2}-\frac{u}{6}+\frac{u^2}{24}-\frac{u^3}{120}\right),\qquad
F_{23}=T\!\left(1-\frac{u}{2}+\frac{u^2}{6}-\frac{u^3}{24}\right),\\
q_{11}&=2\alpha\sigma_m^2 T^5\!\left(\frac{1}{20}-\frac{u}{36}+\frac{5u^2}{504}\right),\qquad
q_{12}=2\alpha\sigma_m^2 T^4\!\left(\frac{1}{8}-\frac{u}{12}+\frac{5u^2}{144}\right),\\
q_{13}&=2\alpha\sigma_m^2 T^3\!\left(\frac{1}{6}-\frac{u}{6}+\frac{11u^2}{120}\right),\qquad
q_{22}=2\alpha\sigma_m^2 T^3\!\left(\frac{1}{3}-\frac{u}{4}+\frac{7u^2}{60}\right),\\
q_{23}&=2\alpha\sigma_m^2 T^2\!\left(\frac{1}{2}-\frac{u}{2}+\frac{7u^2}{24}\right),\qquad
q_{33}=2\alpha\sigma_m^2 T\!\left(1-u+\frac{2u^2}{3}\right).
\end{aligned}\tag{C-18}$$

**5. Parameter Calibration for Acoustic Sharp Turns and Abrupt Stops**

Under Singer's ternary maneuver prior (zero acceleration with probability $P_0$, peak $\pm a_{\max}$ each with probability $P_{\max}$, uniform otherwise), $\sigma_m^2=\frac{a_{\max}^2}{3}(1+4P_{\max}-P_0)$. Typical ranges for indoor talkers $1.5$–$3\ \mathrm m$ from an array are:

| Acoustic Motion Regime | Mean Duration $\tau_m$ (s) | Decay Rate $\alpha=1/\tau_m$ ($\mathrm s^{-1}$) | Peak Accel. $a_{\max}$ ($\mathrm{deg/s^2}$) | Suggested $\sigma_m$ ($\mathrm{deg/s^2}$) |
|---|---|---|---|---|
| Seated posture shift / slow head turn | $5$–$10$ | $0.1$–$0.2$ | $5$–$10$ | $1.4$–$2.8$ ($P_0\approx 0.85$) |
| Steady walk / gentle turn | $2$–$5$ | $0.2$–$0.5$ | $15$–$30$ | $7$–$14$ ($P_0\approx 0.60$) |
| Sharp turn / abrupt stop-and-go | $0.5$–$1.5$ | $0.67$–$2.0$ | $45$–$90$ | $31$–$61$ ($P_0\approx 0.20$) |

Failure boundary: during prolonged silence, Singer damps acceleration $a(t)$ by $e^{-\alpha T}$ but lets velocity $\dot\theta(t)$ keep coasting (unlike OU Eq. (C-10), which damps velocity itself toward zero). Pair Singer with pause-timeout freezing or combine it with an OU/stationary mode inside an IMM filter when long silent stops are common.

---

## Primary References

- Singer, R. A. (1970), *Estimating Optimal Tracking Filter Performance for Manned Maneuvering Targets*, *IEEE Trans. Aerosp. Electron. Syst.* AES-6(4), 473–483. [DOI](https://doi.org/10.1109/TAES.1970.310128)

- Miyoshi, M. & Kaneda, Y. (1988), *Inverse Filtering of Room Acoustics*, *IEEE TASSP* 36(2), 145–152. [PDF](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)
- Drude, L., Heymann, J., Boeddeker, C. & Haeb-Umbach, R. (2018), *NARA-WPE: A Python Package for Weighted Prediction Error Dereverberation in Numpy and Tensorflow for Online and Offline Processing*, *ITG 2018*. [PDF](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)
- Sekiguchi, K. et al. (2020), *Fast Multichannel Nonnegative Matrix Factorization with Directivity-Aware Jointly-Diagonalizable Spatial Covariance Matrices for Blind Source Separation*, *IEEE/ACM TASLP* 28, 2610–2625. [DOI](https://doi.org/10.1109/TASLP.2020.3019181)
- Scheibler, R. & Ono, N. (2019), *Independent Vector Analysis with More Microphones Than Sources*, *WASPAA 2019*. [arXiv](https://arxiv.org/html/1905.07880v2)
- Boeddeker, C. et al. (2018), *Front-End Processing for the CHiME-5 Dinner Party Scenario*, *CHiME5 Workshop*. [PDF](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf); Ito, N., Araki, S. & Nakatani, T. (2016), *Complex Angular Central Gaussian Mixture Model for Directional Statistics in Mask-Based Microphone Array Signal Processing*, *EUSIPCO 2016*. [PDF](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)
- Ward, D. B., Lehmann, E. A. & Williamson, R. C. (2003), *Particle Filtering Algorithms for Tracking an Acoustic Source in a Reverberant Environment*, *IEEE TSAP* 11(6), 826–836. [DOI](https://doi.org/10.1109/TSA.2003.818112)
- Julier, S. J. & Uhlmann, J. K. (2004), *Unscented Filtering and Nonlinear Estimation*, *Proc. IEEE* 92(3), 401–422. [DOI](https://doi.org/10.1109/JPROC.2003.823141); van der Merwe, R. & Wan, E. (2001), *The Square-Root Unscented Kalman Filter*, *ICASSP 2001*. [DOI](https://doi.org/10.1109/ICASSP.2001.940586)
- Vo, B.-N. & Ma, W.-K. (2006), *The Gaussian Mixture Probability Hypothesis Density Filter*, *IEEE TSP* 54(11), 4091–4104. [DOI](https://doi.org/10.1109/TSP.2006.881190)
- Schuhmacher, D., Vo, B.-T. & Vo, B.-N. (2008), *A Consistent Metric for Performance Evaluation of Multi-Object Filters*, *IEEE TSP* 56(8), 3447–3457. [DOI](https://doi.org/10.1109/TSP.2008.920469); Rahmathullah, A. S. et al. (2017), *Generalized Optimal Sub-Pattern Assignment Metric*, *FUSION 2017*. [arXiv](https://arxiv.org/abs/1601.05585)
