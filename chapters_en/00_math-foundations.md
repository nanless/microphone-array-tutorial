🌐 [简体中文](../chapters/00_math-foundations.md) ｜ **English**

> Chapter 0 · Previous: [15-Minute Quick-Start](00a_quickstart.md) | Next: [Chapter 1 Problem Definition](01_problem-definition.md) | [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## 0. Mathematical Foundations and Signal Analysis Preliminaries

When newcomers read microphone-array textbooks, the stumbling block is rarely physical acoustics itself—it is more often an unexpected complex conjugate, matrix inverse, or probability symbol appearing mid-derivation. This chapter builds every core mathematical tool used across the main track from elementary vectors and trigonometry in **strict linear, forward-dependency-free order**: complex exponentials never appear before complex numbers are defined, and determinants or eigenvalues never appear before matrices are introduced.

To keep the entry ramp gentle, this chapter splits the mathematical preparation into **five interleaved math stations** (**Gate 1A → Gate 1B → Gate 2A → Gate 2B → Gate 2C**). Instead of reading every derivation in one sitting, finish one station and jump straight into the unlocked acoustic chapters.

All advanced tools supporting extended special topics (**Gate 3**) live in [Appendix C: Advanced Mathematical Toolbox](18_appendix-advanced-math.md), which you can skip on a first pass and consult on demand. The book-wide notation table and acronym glossary live in [Appendix A §16.1–§16.2](16_appendix-symbols-math.md#sec-16-1).

| Math Station & Role | Exact Linear Scope (Zero Jumping) | Core Tools Covered | Chapters Unlocked Next |
|---|---|---|---|
| **Gate 1A: Entry Foundations** | [§0.1](#sec-0-1) (§0.1.1–§0.1.2) | Real dot products, trigonometric sum-to-product rules, default direction angles, decibel scales, elementary expectation & uncorrelated variance addition | [Chapter 1](01_problem-definition.md), [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) |
| **Gate 1B: Complex & Time–Frequency** | [§0.2](#sec-0-2) (§0.2.1–§0.2.5) | Spherical law of cosines & Fresnel approximation, complex phasors & Euler's formula, DFT/STFT & COLA, complex inner products & Hermitian eigendecomposition | [Chapter 2](02_basics-signal-model.md), [Chapter 3](03_array-geometry.md) core track |
| **Gate 2A: Matrix & Eigenvalue Engine** | [§0.3](#sec-0-3) (§0.3.1–§0.3.6) | Orthogonal projection & SI-SDR, Cholesky pre-whitening, SVD & regularization, Woodbury, Toeplitz/circulant, GEV | [Chapter 4 (DOA Estimation)](04_doa-estimation.md) |
| **Gate 2B: Complex Calculus & Optimization** | [§0.4](#sec-0-4) (§0.4.1–§0.4.3) | Wirtinger complex gradients, complex Lagrange multipliers, MVDR/LCMV/Frost projection, Gauss–Newton & LM iteration | [Chapter 5 (Beamforming)](05_beamforming.md), [Chapter 6 (AEC)](06_aec.md) |
| **Gate 2C: Complex Statistics & Filtering** | [§0.5](#sec-0-5) (§0.5.1–§0.5.4) | Bayes & complex Gaussians, Fisher information & CRLB, GLS/Wiener/Kalman filtering, 3D diffuse $\operatorname{sinc}$ | [Chapters 7–10](07_wpe-dereverberation.md) main track & [Chapter 11](11_selection-guide.md) |
| **Gate 3: Specialized Toolbox** | [Appendix C](18_appendix-advanced-math.md) ([§18.1](18_appendix-advanced-math.md#sec-18-1)–[§18.6](18_appendix-advanced-math.md#sec-18-6)) | Four-frame 3D bridge & $\mathrm{SO}(3)$/quaternions, $z$-domain/polyphase, low-rank truncation/Schur/tensors, matrix calculus/convex/MM, EM/non-Gaussian/PF/Hungarian/gating, Bessel & spherical harmonics | [Chapters 12–15](12_acoustic-imaging.md) special topics & `[★★★ Specialized]` (**skip on first pass**) |

> **Scope and Reproducibility Note**: This chapter presents five pen-and-paper **Worked Anchors** (`Worked Anchor 0-1`–`0-5`) and 14 core figures. Figures 84–87 visualize exercise results to cross-check the anchors, Figures 88, 116, 118, 120, 123, and 129–133 illustrate geometric, time–frequency, optimization, and sound-field mechanisms, and additional advanced figures appear in [Appendix C](18_appendix-advanced-math.md). The [English exercise index in §0.6.3](#sec-0-6-3) lists all sixteen pure-NumPy exercises (`E00-01`–`E00-16`) with runnable CLI commands for verification.

---

<a name="sec-0-1"></a>

### 0.1 Gate 1A: 3D Real Vectors, Decibels, and Elementary Variance (Unlocks Chapter 1)

> **Gate 1A Station Guide**: This station uses only high-school real vectors, trigonometry, and basic logarithms, with zero complex numbers or matrix decompositions. Finishing these two subsections unlocks [Chapter 1](01_problem-definition.md) and [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1).

<a name="sec-0-1-1"></a>

#### 0.1.1 3D Spatial Coordinates, Direction Angles, and the Default Unit Vector

The physical starting point of microphone arrays is straightforward: sound leaving the same source travels slightly different distances to differently placed microphones. Path-length differences create propagation delays, and on a single-frequency sinusoid a propagation delay appears as a phase offset. To describe path differences geometrically, let us review two elementary operations on 3D real vectors.

Given two 3D real column vectors $\vec a = [a_1, a_2, a_3]^\top$ and $\vec b = [b_1, b_2, b_3]^\top$, where superscript $^\top$ denotes the **transpose** swapping rows and columns, their **Euclidean dot product (inner product)** and **Euclidean $\ell_2$ norm (length)** are:

$$\begin{aligned}
\vec a^\top\vec b &= a_1 b_1 + a_2 b_2 + a_3 b_3 = \|\vec a\|_2\|\vec b\|_2\cos\gamma,\\
\|\vec a\|_2 &= \sqrt{\vec a^\top\vec a} = \sqrt{a_1^2 + a_2^2 + a_3^2},
\end{aligned}$$

where $\gamma \in [0, \pi]$ is the spatial angle between the two vectors. When $\|\vec u\|_2 = 1$, we call $\vec u$ a **unit direction vector**, and the signed projection length of any position vector $\vec r$ along $\vec u$ is simply the dot product $\vec r^\top\vec u$.

Next, let us review the three real trigonometric identities needed to combine sinusoidal waves. Starting from the angle-addition rules $\cos(\alpha\mp\beta) = \cos\alpha\cos\beta \pm \sin\alpha\sin\beta$ and $\sin(\alpha\mp\beta) = \sin\alpha\cos\beta \mp \cos\alpha\sin\beta$, adding or subtracting $\cos(\alpha+\beta)$ and $\cos(\alpha-\beta)$ and substituting $A = \alpha + \beta$, $B = \alpha - \beta$ (so $\alpha = \frac{A+B}{2}$ and $\beta = \frac{A-B}{2}$) gives the sum-to-product identities. Setting $\alpha = \beta = \delta/2$ in $\cos\delta = \cos^2(\delta/2) - \sin^2(\delta/2)$, applying $\cos^2 + \sin^2 = 1$, and rearranging gives the half-angle identities:

$$\begin{aligned}
\cos(\alpha \mp \beta) &= \cos\alpha\cos\beta \pm \sin\alpha\sin\beta,\\
\sin(\alpha \mp \beta) &= \sin\alpha\cos\beta \mp \cos\alpha\sin\beta,\\
\cos A + \cos B &= 2\cos\!\left(\frac{A+B}{2}\right)\cos\!\left(\frac{A-B}{2}\right),\\
\cos A - \cos B &= -2\sin\!\left(\frac{A+B}{2}\right)\sin\!\left(\frac{A-B}{2}\right),\\
1 - \cos\delta &= 2\sin^2\!\left(\frac{\delta}{2}\right),\qquad
1 + \cos\delta = 2\cos^2\!\left(\frac{\delta}{2}\right).
\end{aligned}\tag{0-1}$$

Using purely real trigonometry in Eq. (0-1), we can already see how the simplest two-microphone array selects a direction. Suppose two microphones receive equal-amplitude single-frequency waves separated by phase offset $\psi$, written $\cos(\omega t)$ and $\cos(\omega t - \psi)$ with continuous angular frequency $\omega = 2\pi f$ ($\mathrm{rad/s}$):

- **In-phase addition (delay-and-sum prototype)**: Substituting $A = \omega t$ and $B = \omega t - \psi$ into line 3 of Eq. (0-1) yields $\cos(\omega t) + \cos(\omega t - \psi) = 2\cos(\psi/2)\cos(\omega t - \psi/2)$. The output amplitude is $2\lvert\cos(\psi/2)\rvert$; because acoustic power scales with squared amplitude, squaring this ratio against unit single-mic amplitude $1^2$ and applying the half-angle rule $2\cos^2(\psi/2) = 1 + \cos\psi$ from Eq. (0-1) gives the power ratio $4\cos^2(\psi/2) = 2(1+\cos\psi)$. Testing three angles makes the pattern concrete: facing the source ($\psi = 0$) amplifies power $4\times$; a quarter-cycle lag ($\psi = \pi/2$) yields $2\times$ power; anti-phase ($\psi = \pm\pi$) cancels completely to zero.
- **Anti-phase subtraction (first-order differential prototype)**: Line 4 of Eq. (0-1) yields $\cos(\omega t) - \cos(\omega t - \psi) = -2\sin(\psi/2)\sin(\omega t - \psi/2)$; squaring amplitude $2\lvert\sin(\psi/2)\rvert$ and substituting $2\sin^2(\psi/2) = 1 - \cos\psi$ gives power ratio $4\sin^2(\psi/2) = 2(1-\cos\psi)$. Now $\psi = 0$ forms a null while $\psi = \pm\pi$ reaches the peak (see [Chapter 3 §3.1](03_array-geometry.md#sec-3-1), [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1), and [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3)).

Real sum-to-product formulas remain manageable for two microphones, but extending them to $8$ or $64$ microphones becomes cumbersome—which directly motivates introducing complex numbers and Euler's formula in §0.2.2.

To describe where a sound source sits in 2D or 3D space, Chapters 2–13 adopt a default right-handed Cartesian frame $(x, y, z)$: a linear array lies along the $x$-axis, $+y$ points straight ahead (broadside front), and $+z$ points upward. Horizontal azimuth $\theta_{\mathrm{book}}$ is measured **clockwise** from $+y$ toward $+x$, while elevation $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ tilts upward from the horizontal plane. Projecting a unit vector first onto the horizontal plane (length $\cos\phi_{\mathrm{el}}$) and then onto $x$ and $y$ gives the book's source-pointing unit vector:

$$\begin{aligned}
\vec u &= \begin{bmatrix}u_x\\ u_y\\ u_z\end{bmatrix}\\
&= \begin{bmatrix}
\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\
\cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\vec p &= r\vec u = \begin{bmatrix}x\\ y\\ z\end{bmatrix}.
\end{aligned}$$

To invert a known position $\vec p = [x, y, z]^\top \neq \vec 0$ back into spherical angles, first compute range $r = \sqrt{x^2+y^2+z^2}$ and elevation $\phi_{\mathrm{el}} = \arcsin(z/r)$. For horizontal azimuth, ordinary single-argument $\arctan(x/y)$ fails in two ways: it divides by zero whenever $y = 0$, and it outputs values strictly inside $(-\pi/2, \pi/2)$, so it cannot tell $(+1, +1)$ in quadrant I apart from $(-1, -1)$ in quadrant III—both give quotient $+1$, discarding half the circle.

Engineering code therefore uses the two-argument four-quadrant function $\operatorname{atan2}(\text{opposite}, \text{adjacent})$, which checks numerator and denominator signs separately to cover the full circle $(-\pi, \pi]$. In our book frame, $x = r\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}$ is the opposite side and $y = r\cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}$ is the adjacent side, so $\theta_{\mathrm{book}} = \operatorname{atan2}(x, y)$ (note $x$ first, $y$ second). Checking the $+x$-axis point $(x, y) = (1, 0)$ locks in the argument order: plain $\arctan(1/0)$ divides by zero, whereas $\operatorname{atan2}(1, 0) = +\pi/2 = +90^\circ$ points straight clockwise to the right, and broadside $(0, 1)$ gives $\operatorname{atan2}(0, 1) = 0^\circ$. Azimuth is non-unique only directly at the zenith or nadir poles where $\lvert z\rvert = r$ and horizontal projection vanishes.

![Figure 88: 3D spherical coordinate frames and rigid-body attitude rotation preview](../figures_en/fig88_spherical_coords_so3.png)

When reading Figure 88, compare the two geometric panels:

- **Panel (a) Book planar-array spherical frame**: The linear array lies along the $+x$ axis, $0^\circ$ broadside points along $+y$, and zenith points along $+z$. The red vector $\vec u$ points toward the source, the blue arc marks horizontal azimuth $\theta_{\mathrm{book}}$ measured clockwise from $+y$ toward $+x$, and the green arc marks elevation $\phi_{\mathrm{el}}$ above the horizontal plane.
- **Panel (b) Rigid-body attitude rotation preview (array frame $A \to$ world frame $W$)**: This panel previews the 3D yaw, pitch, and roll geometry between the dashed world axes and the solid tilted array axes without introducing any matrix formulas yet. Orthogonal rotation matrices, non-commutativity, and unit-quaternion SLERP are derived in full in [Appendix C §18.1](18_appendix-advanced-math.md#sec-18-1) once matrix algebra is in place.

When cross-reading spherical-harmonic beamforming ([Chapter 5 §5.8](05_beamforming.md#sec-5-8)) or spatial-audio `SOFA`/AmbiX standards ([Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)), consult [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) whenever you need the exact conversions across all four 3D coordinate frames.

<a name="sec-0-1-2"></a>

#### 0.1.2 Decibel Scales (dB), Power Ratios, and Elementary Expectation and Variance

Sound pressures and digital signal energies routinely span many orders of magnitude. Engineers compress these wide ratios using the base-10 logarithm $\log_{10}$ to form **decibels ($\mathrm{dB}$)**, turning multiplication into addition via $\log_{10}(ab) = \log_{10}a + \log_{10}b$ and $\log_{10}(a^k) = k\log_{10}a$.

The fundamental definition of decibels is always anchored to a **power (or energy, variance) ratio**. Only when the two compared quantities share the same acoustic impedance or normalization reference so that $P \propto \lvert A\rvert^2$ does pulling the exponent $2$ in front of the logarithm turn the factor $10$ into $20$:

$$\begin{aligned}
\Delta L_{\mathrm{dB}} &= 10\log_{10}\!\left(\frac{P_2}{P_1}\right)\\
&= 10\log_{10}\!\left(\frac{\lvert A_2\rvert^2}{\lvert A_1\rvert^2}\right)\\
&= 20\log_{10}\!\left(\frac{\lvert A_2\rvert}{\lvert A_1\rvert}\right).
\end{aligned}\tag{0-2}$$

Start with an immediate beginner ratio: when a waveform's amplitude halves ($\lvert A_2/A_1\rvert = 0.5$, cutting power to a quarter $P_2/P_1 = 0.25$), Eq. (0-2) gives $20\log_{10}(0.5) = 10\log_{10}(0.25) \approx -6.02\ \mathrm{dB}$.

The table below summarizes the most common decibel benchmarks in array engineering:

| Decibel Value $\Delta L_{\mathrm{dB}}$ | Linear Amplitude Ratio $\lvert A_2/A_1\rvert$ | Linear Power Ratio $P_2/P_1$ | Typical Acoustic & Array Engineering Meaning |
|---|---|---|---|
| $+6.02\ \mathrm{dB}$ | $\times 2$ | $\times 4$ | Free-field sound pressure when distance halves, or 2-mic coherent target power gain |
| $+3.01\ \mathrm{dB}$ | $\times \sqrt{2} \approx 1.414$ | $\times 2$ | Power doubling, or ideal 2-mic SNR gain against spatial white noise |
| $0\ \mathrm{dB}$ | $\times 1$ | $\times 1$ | Unity distortionless gain reference |
| $-3.01\ \mathrm{dB}$ | $\times 1/\sqrt{2} \approx 0.707$ | $\times 1/2$ | **Half-power point**: $-3\ \mathrm{dB}$ beamwidth and filter cutoff definition |
| $-6.02\ \mathrm{dB}$ | $\times 1/2 = 0.500$ | $\times 1/4$ | **Half-amplitude point**: waveform amplitude halved, power quartered |
| $-20.00\ \mathrm{dB}$ | $\times 0.1$ | $\times 0.01$ | Amplitude attenuated $10\times$, power attenuated $100\times$ |

**Elementary Expectation, Variance, Uncorrelated Sums, and Mean-Square Decomposition**

Why does summing two microphones boost aligned target power by $4\times$ ($+6\ \mathrm{dB}$) while independent circuit noise grows by only $2\times$ ($+3\ \mathrm{dB}$)? To see this without advanced probability theory, we start from simple discrete averages.

If a discrete random quantity $X$ takes values $x_r$ with probabilities $p_r$ ($\sum_r p_r = 1$), its **expectation (mean)** is the probability-weighted center $\mu_X = \mathbb{E}[X] = \sum_r p_r x_r$, and its **variance** measures average squared fluctuation around that center, $\operatorname{Var}(X) = \mathbb{E}[(X - \mu_X)^2]$. Whether two quantities $X_i, X_j$ move in step is measured by their **covariance** $\operatorname{Cov}(X_i, X_j) = \mathbb{E}[(X_i - \mu_i)(X_j - \mu_j)]$; when $\operatorname{Cov}(X_i, X_j) = 0$, they are **uncorrelated**.

Try a quick **two-microphone coin-flip toy example**. Suppose two microphones have independent thermal noise samples $X_1, X_2$ each taking $+1$ or $-1$ with equal probability $1/2$ (mean $0$, variance $1$). Adding them gives four equally likely pairs: $(+1,+1)\mapsto +2$, $(+1,-1)\mapsto 0$, $(-1,+1)\mapsto 0$, and $(-1,-1)\mapsto -2$.

Because opposite-sign fluctuations cancel half the time, the average squared sum is only $\frac{4+0+0+4}{4} = 2$ (power doubles). By contrast, an identical coherent speech sample $S_1 = S_2 \in \{+1, -1\}$ yields $S_1 + S_2 \in \{+2, -2\}$, with average square $\frac{4+4}{2} = 4$ (power quadruples).

Expanding the square explicitly for $M = 2$ shows where the cross-covariance term comes from:

$$\begin{aligned}
&\operatorname{Var}(a_1 X_1 + a_2 X_2)\\
&\quad = \mathbb{E}\!\Bigl[\bigl(a_1(X_1-\mu_1) + a_2(X_2-\mu_2)\bigr)^2\Bigr]\\
&\quad = a_1^2\operatorname{Var}(X_1) + a_2^2\operatorname{Var}(X_2)\\
&\qquad + 2a_1 a_2\operatorname{Cov}(X_1, X_2).
\end{aligned}$$

Generalizing to $M$ real random variables $X_1, \ldots, X_M$ with constant weights $a_1, \ldots, a_M$, expanding the squared centered sum $\sum_{i=1}^M a_i(X_i - \mu_i)$ term by term—and also decomposing the mean square $P_u = \frac{1}{N}\sum_{n=0}^{N-1} u[n]^2$ of any finite sequence $u[0], \ldots, u[N-1]$ into sample variance $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]-\bar u)^2$ around $\bar u = \frac{1}{N}\sum_{n=0}^{N-1} u[n]$ plus DC power $\bar u^2$—yields:

$$\begin{aligned}
\mathbb{E}\!\left[\sum_{i=1}^M a_i X_i\right] &= \sum_{i=1}^M a_i\,\mathbb{E}[X_i],\\
\operatorname{Var}\!\left(\sum_{i=1}^M a_i X_i\right)
&= \sum_{i=1}^M a_i^2\operatorname{Var}(X_i)\\
&\quad + 2\sum_{1\le i < j\le M} a_i a_j\operatorname{Cov}(X_i, X_j),\\
\operatorname{Var}\!\left(\sum_{i=1}^M a_i X_i\right)
&= \sum_{i=1}^M a_i^2\operatorname{Var}(X_i)\\
&\qquad \text{(if pairwise uncorrelated)},\\
P_u &= V_N + \bar u^2.
\end{aligned}\tag{0-3}$$

Verify the final identity $P_u = V_N + \bar u^2$: expanding $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]^2 - 2\bar u\,u[n] + \bar u^2)$ term by term yields $P_u - 2\bar u\cdot\bar u + \bar u^2 = P_u - \bar u^2$, which rearranges to $P_u = V_N + \bar u^2$. Check on the $4$-sample sequence $u = [3, 5, 3, 5]$: $\bar u = 4$, total mean square $P_u = (9+25+9+25)/4 = 17$, centered variance $V_N = (1+1+1+1)/4 = 1$, and indeed $1 + 4^2 = 17$. Skipping DC removal when measuring microphone noise floors mistakenly counts the DC offset power $\bar u^2$ as random noise.

Combining Eqs. (0-2) and (0-3) completes the $M$-element white-noise SNR gain ledger. When $M$ time-aligned target signals of unit amplitude are summed, target amplitude scales by $M$ and power by $M^2$, giving target gain $20\log_{10}M = 10\log_{10}(M^2)$. Meanwhile, $M$ pairwise uncorrelated noise channels of equal variance $\sigma^2$ have zero cross-covariances in Eq. (0-3), so noise power sums linearly to $M\sigma^2$, a gain of only $10\log_{10}M$. Subtracting the two gives net white-noise SNR gain $10\log_{10}M$: $+3.01\ \mathrm{dB}$ for $M = 2$, $+6.02\ \mathrm{dB}$ for $M = 4$ (verified in `E00-03`), and $+9.03\ \mathrm{dB}$ for $M = 8$.

![Figure 129 Decibel power/amplitude dual scale and uncorrelated noise square-sum convergence](../figures_en/fig129_db_scale_noise_averaging.png)

Read the two panels of Figure 129 side by side to connect decibel scales with array averaging:

- **Left panel (decibel dual ruler)**: Both power ratios ($10\log_{10}$) and amplitude ratios ($20\log_{10}$) share one decibel axis, placing $-3.01\ \mathrm{dB}$ (half power), $-6.02\ \mathrm{dB}$ (half amplitude), and $+6.02\ \mathrm{dB}$ ($2\times$ amplitude, $4\times$ power) in immediate alignment.
- **Right panel (uncorrelated noise averaging curve)**: With microphone count $M$ on the horizontal axis and dB gain on the vertical axis, coherent target power rises as $20\log_{10}M$ while uncorrelated white noise rises only as $10\log_{10}M$; the vertical gap between them is the net SNR gain $10\log_{10}M$, adding $+3.01\ \mathrm{dB}$ per doubling of $M$.

**Multi-Block Decibel Averaging Trap (AM–GM Proof)**

When scoring SNR or Echo Return Loss Enhancement (ERLE, [Chapter 6 §6.9](06_aec.md#sec-6-9)) across multiple speech blocks, averaging frame-wise $\mathrm{dB}$ values does not equal pooling linear powers first and taking $\mathrm{dB}$ once. Consider first two frames with equal denominator energies, for which the pooled ratio is the arithmetic mean of the two power ratios.

For any two positive power ratios $r_1, r_2 > 0$, non-negativity of a square gives the arithmetic–geometric mean (AM–GM) inequality:

$$\begin{aligned}
\bigl(\sqrt{r_1} - \sqrt{r_2}\bigr)^2 \ge 0
&\;\Longleftrightarrow\; r_1 - 2\sqrt{r_1 r_2} + r_2 \ge 0\\
&\;\Longleftrightarrow\; \sqrt{r_1 r_2} \le \frac{r_1 + r_2}{2}.
\end{aligned}$$

Since $\log_{10}$ is strictly increasing, applying $10\log_{10}$ to both sides turns the left-hand side into the arithmetic average of the two decibel scores:

$$\begin{aligned}
\frac{1}{2}\bigl(10\log_{10}r_1 + 10\log_{10}r_2\bigr)
&= 10\log_{10}\!\bigl(\sqrt{r_1 r_2}\bigr)\\
&\le 10\log_{10}\!\left(\frac{r_1 + r_2}{2}\right),
\end{aligned}$$

with equality only when $r_1 = r_2$ (the general $B$-frame version follows from Jensen's inequality in [Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)). For example, if two equal-denominator blocks achieve power ratios $4$ ($+6.02\ \mathrm{dB}$) and $16$ ($+12.04\ \mathrm{dB}$), the frame-wise $\mathrm{dB}$ average corresponds to geometric mean $\sqrt{64} = 8$ ($+9.03\ \mathrm{dB}$), whereas the pooled power ratio $(4+16)/2 = 10$ gives $+10.00\ \mathrm{dB}$. Exercise E00-03 repeats this equal-denominator comparison with ratios $1$ and $99$.

With denominator energy $D_i>0$ and power ratio $r_i$ in frame $i$, pooling energies gives $\sum_i D_i r_i/\sum_i D_i$. For the same ratios $4$ and $16$ with denominator energies $D_1 = 100$ and $D_2 = 1$, the two numerator energies are $100\times 4 = 400$ and $1\times 16 = 16$, giving pooled numerator $400 + 16 = 416$ and pooled denominator $100 + 1 = 101$; thus $10\log_{10}(416/101)\approx 6.15\ \mathrm{dB}$, below the equally weighted framewise mean of $9.03\ \mathrm{dB}$. A comparison by Jensen's inequality requires the same weights in both averages.

**Fixed-Point Uniform Quantization Noise and $\mathrm{SQNR} = 6.02B + 1.76\ \mathrm{dB}$** ([Chapter 10 §10.4](10_engineering-practice.md#sec-10-4))

A $B\text{-}\mathrm{bit}$ signed uniform quantizer spanning full scale $[-A, +A]$ has $2^B$ levels with step size $\Delta = \frac{2A}{2^B}$. When signal amplitude is much larger than $\Delta$ and varies across levels, rounding error $e$ fills one quantization cell $[-\Delta/2, +\Delta/2]$ evenly. Computing the deterministic cell-average mean-square error directly by elementary integration yields:

$$\begin{aligned}
\sigma_e^2 &= \frac{1}{\Delta}\int_{-\Delta/2}^{\Delta/2} e^2\,\mathrm{d}e
= \frac{1}{\Delta}\left[\frac{e^3}{3}\right]_{-\Delta/2}^{\Delta/2}\\
&= \frac{1}{\Delta}\left(\frac{\Delta^3}{24} + \frac{\Delta^3}{24}\right)
= \frac{\Delta^2}{12}.
\end{aligned}$$

A full-scale sinusoid $A\cos(\omega t)$ over one period $T_0 = 2\pi/\omega$ uses the half-angle rule $\cos^2(\omega t) = \frac{1+\cos(2\omega t)}{2}$ from Eq. (0-1) to give average power $P_s = \frac{A^2}{T_0}\int_0^{T_0}\frac{1+\cos(2\omega t)}{2}\,\mathrm{d}t = \frac{A^2}{2}$ (the cosine integrates to zero). Substituting $\Delta = 2A/2^B$ and taking $10\log_{10}$ yields the classic quantization SNR formula:

$$\begin{aligned}
\mathrm{SQNR}_{\mathrm{dB}} &= 10\log_{10}\!\left(\frac{A^2 / 2}{\Delta^2 / 12}\right)\\
&= 10\log_{10}\!\left(\frac{6A^2}{4A^2\cdot 2^{-2B}}\right)\\
&= 10\log_{10}\!\left(\frac{3}{2}\cdot 2^{2B}\right)
= 20B\log_{10}2 + 10\log_{10}(1.5)\\
&\approx 6.02B + 1.76\ \mathrm{dB}.
\end{aligned}\tag{0-4}$$

Each added bit adds roughly $6.02\ \mathrm{dB}$ of dynamic range (about $98.1\ \mathrm{dB}$ for a $16\text{-}\mathrm{bit}$ full-scale sine wave). The ratio of peak amplitude $A$ to root-mean-square level $A/\sqrt{2}$ is called the **crest factor**, which equals $\sqrt{2}$ (about $3.01\ \mathrm{dB}$) for a sinusoid; natural speech combines quiet syllables with sharp plosive spikes, pushing its crest factor to $13$–$15\ \mathrm{dB}$ (roughly $10$–$12\ \mathrm{dB}$ above a sine wave). Sizing full scale purely from sine waves would clip speech peaks, so practical designs reserve $10$–$15\ \mathrm{dB}$ of headroom above actual RMS levels.

> **Gate 1A Station Check-In**: You now have all mathematical tools needed for [Chapter 1 (Problem Formulation & Binaural Cues)](01_problem-definition.md) and [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1). Pause Chapter 0 here and read Chapter 1 to build acoustic intuition; return to [§0.2 Gate 1B](#sec-0-2) before starting Chapters 2–3.

---

<a name="sec-0-2"></a>

### 0.2 Gate 1B: Spherical Approximation, Complex Phasors, and Time–Frequency Foundations (Unlocks Chapters 2–3)

> **Gate 1B Station Guide**: This station covers near-field curvature, rotating phasors, DFT/STFT windows, and Hermitian covariance matrices. Finishing these five subsections unlocks [Chapter 2 (Acoustic Signal Model)](02_basics-signal-model.md) and the main track of [Chapter 3 (Array Geometry)](03_array-geometry.md).

<a name="sec-0-2-1"></a>

#### 0.2.1 Spherical Law of Cosines and Near-Field Fresnel Approximation

Let us first find the spatial angle $\gamma \in [0, \pi]$ subtended between two 3D directions $(\theta_1, \phi_{\mathrm{el},1})$ and $(\theta_2, \phi_{\mathrm{el},2})$. Computing the Euclidean dot product of the two default unit vectors $\vec u_1, \vec u_2$ from §0.1.1, factoring $\cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}$ out of the first two terms, and applying line 1 of Eq. (0-1), $\sin\theta_1\sin\theta_2 + \cos\theta_1\cos\theta_2 = \cos(\theta_1 - \theta_2)$, produces the **spherical law of cosines**:

$$\begin{aligned}
\cos\gamma &= \vec u_1^\top\vec u_2\\
&= (\cos\phi_{\mathrm{el},1}\sin\theta_1)(\cos\phi_{\mathrm{el},2}\sin\theta_2)\\
&\quad + (\cos\phi_{\mathrm{el},1}\cos\theta_1)(\cos\phi_{\mathrm{el},2}\cos\theta_2)\\
&\quad + \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}\\
&= \cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}\bigl(\sin\theta_1\sin\theta_2 + \cos\theta_1\cos\theta_2\bigr)\\
&\quad + \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}\\
&= \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}
+ \cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}\cos(\theta_1 - \theta_2).
\end{aligned}\tag{0-5}$$

Sanity-check two limits: when both directions lie in the horizontal plane ($\phi_{\mathrm{el},1} = \phi_{\mathrm{el},2} = 0^\circ$), Eq. (0-5) reduces to $\cos\gamma = \cos(\theta_1 - \theta_2)$; when the two directions coincide, $\cos\gamma = \sin^2\phi_{\mathrm{el}} + \cos^2\phi_{\mathrm{el}} = 1$, so $\gamma = 0$.

Next, how far must a source sit before its spherical wavefront can safely be approximated as a plane wave?

**Start with a 1D right-triangle bridge**: Place a source straight ahead at distance $r$ and a microphone offset laterally by $x$. They form a right triangle whose hypotenuse is $r_x = \sqrt{r^2 + x^2} = r\sqrt{1 + (x/r)^2}$. When $x \ll r$, applying $\sqrt{1+\varepsilon} \approx 1 + \frac{1}{2}\varepsilon$ gives:

$$\Delta r = \sqrt{r^2 + x^2} - r = r\left(\sqrt{1 + \frac{x^2}{r^2}} - 1\right) \approx \frac{x^2}{2r}.$$

Without any 3D vectors, this already shows the quadratic wavefront bulge scaling with $x^2/(2r)$. Now generalize to arbitrary 3D directions. Place the origin at the array geometric center $\vec 0$, a source at $\vec p = r\vec u$ ($r = \|\vec p\|_2 > 0$), and the $m$-th microphone at $\vec r_m$ with radial offset $\rho_m = \|\vec r_m\|_2$. Expanding the squared Euclidean norm of $\vec p - \vec r_m$ gives the exact propagation distance $r_m$:

$$\begin{aligned}
r_m &= \|\,r\vec u - \vec r_m\,\|_2
= \sqrt{(r\vec u - \vec r_m)^\top(r\vec u - \vec r_m)}\\
&= \sqrt{r^2\,\vec u^\top\vec u - 2r\,\vec r_m^\top\vec u + \vec r_m^\top\vec r_m}\\
&= r\sqrt{1 - \frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}}.
\end{aligned}\tag{0-6}$$

When the source is much farther than the array size ($\rho_m / r \ll 1$), define the small dimensionless quantity $\xi = -\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}$. Expand $f(\xi) = \sqrt{1 + \xi} = (1+\xi)^{1/2}$ around $\xi = 0$ via its second-order Taylor series $f(\xi) = f(0) + f'(0)\xi + \frac{1}{2!}f''(0)\xi^2 + O(\xi^3)$ by evaluating each derivative:

- Zeroth order: $f(0) = 1$;
- First derivative: $f'(\xi) = \frac{1}{2}(1+\xi)^{-1/2}$, so $f'(0) = \frac{1}{2}$;
- Second derivative: $f''(\xi) = -\frac{1}{4}(1+\xi)^{-3/2}$, so $f''(0) = -\frac{1}{4}$ and $\frac{1}{2!}f''(0) = -\frac{1}{8}$.

Thus $\sqrt{1+\xi} = 1 + \frac{1}{2}\xi - \frac{1}{8}\xi^2 + O(\xi^3)$. Expanding $\xi^2$ term by term and absorbing cubic and higher terms (using $\lvert\vec r_m^\top\vec u\rvert \le \rho_m$) gives:

$$\begin{aligned}
\xi^2 &= \left(-\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}\right)^2\\
&= \frac{4(\vec r_m^\top\vec u)^2}{r^2}
- \frac{4(\vec r_m^\top\vec u)\rho_m^2}{r^3}
+ \frac{\rho_m^4}{r^4}\\
&= \frac{4(\vec r_m^\top\vec u)^2}{r^2} + O\!\left(\frac{\rho_m^3}{r^3}\right).
\end{aligned}$$

Substituting $\xi$ and $\xi^2$ into the path difference $\Delta r_m = r_m - r = r\bigl(\frac{1}{2}\xi - \frac{1}{8}\xi^2 + O(\xi^3)\bigr)$ and multiplying through by $r$ turns $O(\rho_m^3/r^3)$ into $O(\rho_m^3/r^2)$, giving the **second-order Fresnel path-difference expansion**:

$$\begin{aligned}
\Delta r_m &= r_m - r
= r\Biggl[\frac{1}{2}\left(-\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}\right)\\
&\quad - \frac{1}{8}\cdot\frac{4(\vec r_m^\top\vec u)^2}{r^2} + O\!\left(\frac{\rho_m^3}{r^3}\right)\Biggr]\\
&= \underbrace{-\vec r_m^\top\vec u}_{\text{far-field plane wave }\Delta r_{m,1}}\\
&\quad + \underbrace{\frac{\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2}{2r}}_{\text{2nd-order curvature}}\\
&\quad + O\!\left(\frac{\rho_m^3}{r^2}\right).
\end{aligned}\tag{0-7}$$

Check dimensions and geometry: the first term $-\vec r_m^\top\vec u$ has units of meters and is independent of range $r$ (parallel plane wave); the second term places the squared perpendicular offset in the numerator and $2r$ in the denominator, also in meters, vanishing as $r \to \infty$.

For a 1D linear array along the $x$-axis ($\vec r_m = [x_m, 0, 0]^\top$) and a horizontal source ($\phi_{\mathrm{el}} = 0^\circ$), $\vec r_m^\top\vec u = x_m\sin\theta$, so the curvature term simplifies to $\frac{x_m^2\cos^2\theta}{2r}$. With total aperture $D$ ($\lvert x_m\rvert \le D/2$), broadside ($\cos\theta = 1$) gives maximum curvature path difference $\Delta r_{\mathrm{curv},\max} = \frac{(D/2)^2}{2r} = \frac{D^2}{8r}$.

Because a single-frequency wave spans $2\pi\ \mathrm{rad}$ per wavelength $\lambda = c/f$, requiring the edge-of-aperture curvature phase error to stay within $\pi/8\ \mathrm{rad}$ ($22.5^\circ$) defines the **Fraunhofer far-field distance** ([Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2)):

$$\frac{2\pi}{\lambda}\cdot\frac{D^2}{8r} \le \frac{\pi}{8}
\quad\Longleftrightarrow\quad
r \ge r_{\mathrm{F}} \triangleq \frac{2D^2}{\lambda}.$$

How much amplitude is lost at this boundary $r = r_{\mathrm{F}}$ when a uniform continuous aperture of length $D$ sums a broadside spherical wave using flat far-field delays? Pure real trigonometry gives the exact answer. Along $x \in [-D/2, D/2]$, substituting $r_{\mathrm{F}} = 2D^2/\lambda$ cancels the wavelength $\lambda$ cleanly:

$$\Delta\phi(x) = \frac{2\pi}{\lambda}\cdot\frac{x^2}{2r_{\mathrm{F}}} = \frac{2\pi}{\lambda}\cdot\frac{x^2}{2(2D^2/\lambda)} = \frac{\pi}{2}\left(\frac{x}{D}\right)^2,$$

which reaches $\frac{\pi}{2}\cdot\frac{1}{4} = \frac{\pi}{8}$ at both ends $x = \pm D/2$. Expanding $\cos(\omega t - \Delta\phi(x)) = \cos(\Delta\phi(x))\cos(\omega t) + \sin(\Delta\phi(x))\sin(\omega t)$ via line 1 of Eq. (0-1) separates the two quadrature parts.

Next, average across the aperture via $\frac{1}{D}\int_{-D/2}^{D/2}(\cdot)\,\mathrm{d}x$: changing variables to $u = x/D$ gives $x = Du$, $\mathrm{d}x = D\,\mathrm{d}u$, and limits $[-1/2, 1/2]$, so the factor $D$ cancels the leading $1/D$ exactly. The summed wave becomes $C\cos(\omega t) + S\sin(\omega t)$, where $C = \int_{-1/2}^{1/2}\cos(\frac{\pi}{2}u^2)\,\mathrm{d}u \approx 0.9847$ and $S = \int_{-1/2}^{1/2}\sin(\frac{\pi}{2}u^2)\,\mathrm{d}u \approx 0.1295$.

Finally, apply the auxiliary-angle identity: factor out $G_{\mathrm{F}} = \sqrt{C^2 + S^2}$, define $\cos\psi_0 = C/G_{\mathrm{F}}$ and $\sin\psi_0 = S/G_{\mathrm{F}}$ ($\cos^2\psi_0 + \sin^2\psi_0 = 1$), and reverse line 1 of Eq. (0-1):

$$\begin{aligned}
C\cos(\omega t) + S\sin(\omega t)
&= G_{\mathrm{F}}\bigl(\cos\psi_0\cos(\omega t) + \sin\psi_0\sin(\omega t)\bigr)\\
&= G_{\mathrm{F}}\cos(\omega t - \psi_0).
\end{aligned}$$

Hence the normalized coherent amplitude ratio relative to an ideal plane wave is:

$$\begin{aligned}
G_{\mathrm{F}}^2 &= \left(\int_{-1/2}^{1/2}\cos\!\left(\frac{\pi}{2}u^2\right)\mathrm{d}u\right)^2\\
&\quad + \left(\int_{-1/2}^{1/2}\sin\!\left(\frac{\pi}{2}u^2\right)\mathrm{d}u\right)^2,\\
G_{\mathrm{F}} &= \sqrt{C^2 + S^2} \approx 0.9932.
\end{aligned}$$

Converting via Eq. (0-2) in §0.1.2 gives $20\log_{10}(0.9932) \approx -0.06\ \mathrm{dB}$, showing that continuous-aperture amplitude drops by only about $0.7\%$ at the Fraunhofer boundary. Dense linear arrays ($M \ge 8$) also stay below $0.1\ \mathrm{dB}$ loss, whereas small sparse $3$–$4$-mic arrays—where edge sensors carry larger relative weight—lose roughly $0.13$–$0.15\ \mathrm{dB}$.

**Worked Anchor 0-1 (Default Unit Vector, Spherical Angle, and Near-Field Fresnel Path-Difference Verification; `E00-01` uses independent parameters).**

- **(1) Default unit vector and spherical angle**: Take book coordinates $\theta_{\mathrm{book}} = 60^\circ$, $\phi_{\mathrm{el}} = 30^\circ$, and $r = 2.0\ \mathrm{m}$. Substituting $\sin 30^\circ = \cos 60^\circ = 1/2$ and $\cos 30^\circ = \sin 60^\circ = \sqrt{3}/2$ into the default unit-vector formula from §0.1.1 yields:

    $$\begin{aligned}
    \vec u &= \begin{bmatrix}\frac{\sqrt{3}}{2}\cdot\frac{\sqrt{3}}{2}\\ \frac{\sqrt{3}}{2}\cdot\frac{1}{2}\\ \frac{1}{2}\end{bmatrix}\\
    &= \begin{bmatrix}0.750000\\ 0.433013\\ 0.500000\end{bmatrix},\\
    \vec p &= 2\vec u = \begin{bmatrix}1.500000\\ 0.866025\\ 1.000000\end{bmatrix}\ \mathrm{m}.
    \end{aligned}$$

    For a second direction $(\theta_2, \phi_{\mathrm{el},2}) = (0^\circ, 30^\circ)$, Eq. (0-5) gives $\cos\gamma = \sin^2 30^\circ + \cos^2 30^\circ\cos 60^\circ = \frac{1}{4} + \frac{3}{4}\cdot\frac{1}{2} = \frac{5}{8} = 0.625$, so $\gamma = \arccos(0.625) \approx 51.32^\circ$.

- **(2) Near-field Fresnel path-difference check**: Set $c = 343\ \mathrm{m/s}$, $f = 1715\ \mathrm{Hz}$ ($\lambda = 0.20\ \mathrm{m}$), and aperture $D = 0.40\ \mathrm{m}$, giving $r_{\mathrm{F}} = 2(0.40)^2 / 0.20 = 1.60\ \mathrm{m}$. For a broadside near-field source at $r = 1.00\ \mathrm{m} < r_{\mathrm{F}}$, $\theta = 0^\circ$ arriving at edge sensor $x_m = +0.20\ \mathrm{m}$:

    - Exact distance (Eq. (0-6)): $r_m = \sqrt{1.00^2 + 0.20^2} = \sqrt{1.04} \approx 1.019804\ \mathrm{m}$, so $\Delta r_{\mathrm{exact}} = +19.804\ \mathrm{mm}$.
    - First-order plane-wave approximation: $\Delta r_1 = -0.20\sin 0^\circ = 0\ \mathrm{mm}$, an error of $19.804\ \mathrm{mm}$ (phase error $360^\circ\times 19.804/200 \approx 35.65^\circ$, exceeding the $22.5^\circ$ tolerance).
    - Second-order Fresnel approximation (Eq. (0-7)): $\Delta r_2 = 0 + \frac{0.20^2\times 1^2}{2\times 1.00} = +20.000\ \mathrm{mm}$, cutting residual path error to $0.196\ \mathrm{mm}$ (phase error $0.35^\circ$, over $100\times$ more accurate).

This example shows that in the near field, a first-order plane-wave model misses vital wavefront curvature (the physical cue exploited by Chapter 15's distance bubble), whereas the second-order Fresnel expansion keeps phase error below $1^\circ$ even at $r \approx 0.6\,r_{\mathrm{F}}$. When the source sits very close to the array so $\lvert x_m\rvert/r \to 1$, higher-order Taylor terms matter and one should compute the exact square root in Eq. (0-6).

<a name="sec-0-2-2"></a>

#### 0.2.2 Complex Numbers, Euler's Formula, and Rotating Phasors

In §0.1.1 we saw that summing phase-shifted sinusoids across many sensors using real trigonometry quickly grows tedious. Introducing the imaginary unit $\mathrm{j} = \sqrt{-1}$ (so $\mathrm{j}^2 = -1$), any **complex number** takes the form $z = a + \mathrm{j}b \in \mathbb{C}$, with real part $a = \operatorname{Re}\{z\}$ and imaginary part $b = \operatorname{Im}\{z\}$, corresponding geometrically to the point $(a, b)$ on the 2D complex plane.

Four elementary rules cover all complex algebra in this book:

1. **Addition, subtraction, multiplication, and "multiplying by $\mathrm{j}$ = $90^\circ$ counterclockwise rotation"**: Expand like ordinary polynomials and replace $\mathrm{j}^2$ with $-1$, yielding $(a+\mathrm{j}b)(c+\mathrm{j}d) = (ac - bd) + \mathrm{j}(ad + bc)$. In particular, multiplying $(a, b)$ by $\mathrm{j}$ gives $\mathrm{j}(a+\mathrm{j}b) = -b + \mathrm{j}a$ (cycling $1 \to \mathrm{j} \to -1 \to -\mathrm{j} \to 1$), which preserves length while rotating the vector **$90^\circ$ counterclockwise**.
2. **Complex conjugation**: Flip the sign of the imaginary part, $z^* = a - \mathrm{j}b$. Geometrically, conjugation reflects $(a, b)$ across the horizontal real axis to $(a, -b)$, negating its angle $\phi \mapsto -\phi$; it obeys $(z_1 + z_2)^* = z_1^* + z_2^*$ and $(z_1 z_2)^* = z_1^* z_2^*$.
3. **Modulus and squared modulus**: Distance from the origin is $\lvert z\rvert = \sqrt{a^2 + b^2}$. Multiplying $z$ by its conjugate gives $z z^* = (a+\mathrm{j}b)(a-\mathrm{j}b) = a^2 + b^2 = \lvert z\rvert^2 \ge 0$, which is always real and non-negative. Complex division therefore rationalizes the denominator by multiplying top and bottom by $z_2^*$: $\frac{z_1}{z_2} = \frac{z_1 z_2^*}{\lvert z_2\rvert^2}$.
4. **Euler's formula and polar multiplication/division**: Recall the Maclaurin series $e^x = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \cdots$. Substituting $x = \mathrm{j}\phi$, using $\mathrm{j}^2 = -1, \mathrm{j}^3 = -\mathrm{j}, \mathrm{j}^4 = 1$, and grouping even and odd powers gives:

$$\begin{aligned}
e^{\mathrm{j}\phi}
&= 1 + \mathrm{j}\phi - \frac{\phi^2}{2!} - \mathrm{j}\frac{\phi^3}{3!} + \frac{\phi^4}{4!} + \cdots\\
&= \left(1 - \frac{\phi^2}{2!} + \frac{\phi^4}{4!} - \cdots\right)\\
&\quad + \mathrm{j}\left(\phi - \frac{\phi^3}{3!} + \frac{\phi^5}{5!} - \cdots\right)
= \cos\phi + \mathrm{j}\sin\phi.
\end{aligned}$$

A differential-equation check confirms the same result: setting $g(\phi) = \cos\phi + \mathrm{j}\sin\phi$ gives $g'(\phi) = -\sin\phi + \mathrm{j}\cos\phi = \mathrm{j}g(\phi)$ with $g(0) = 1$, matching $e^{\mathrm{j}\phi}$ identically. This yields **Euler's formula** and polar arithmetic:

$$\begin{aligned}
e^{\mathrm{j}\phi} &= \cos\phi + \mathrm{j}\sin\phi,\\
\cos\phi &= \frac{e^{\mathrm{j}\phi} + e^{-\mathrm{j}\phi}}{2},\qquad
\sin\phi = \frac{e^{\mathrm{j}\phi} - e^{-\mathrm{j}\phi}}{2\mathrm{j}},\\
z_1 z_2 &= (\lvert z_1\rvert e^{\mathrm{j}\phi_1})(\lvert z_2\rvert e^{\mathrm{j}\phi_2})\\
&= \lvert z_1\rvert\lvert z_2\rvert\,e^{\mathrm{j}(\phi_1+\phi_2)},\\
\frac{z_1}{z_2} &= \frac{\lvert z_1\rvert}{\lvert z_2\rvert}\,e^{\mathrm{j}(\phi_1-\phi_2)}.
\end{aligned}\tag{0-8}$$

**Real Sinusoids and the Complex Phasor Bridge (Reading a Cosine from a Rotating Arrow)**

Acoustic pressure in air is strictly real, so why do array calculations use complex numbers? Because any real single-frequency sinusoid can be read as the horizontal real-axis projection of an arrow spinning counterclockwise at steady angular speed $\omega$ in the complex plane:

$$\begin{aligned}
A\cos(\omega t + \phi)
&= \operatorname{Re}\!\bigl\{A e^{\mathrm{j}(\omega t + \phi)}\bigr\}\\
&= \operatorname{Re}\!\Bigl\{\underbrace{\bigl(A e^{\mathrm{j}\phi}\bigr)}_{\text{phasor }Z}\,e^{\mathrm{j}\omega t}\Bigr\}.
\end{aligned}$$

The static complex number $Z = A e^{\mathrm{j}\phi}$ is called a **phasor**; it packages time-independent amplitude $A$ and initial phase $\phi$ into one arrow. Since every same-frequency wave shares the spinning factor $e^{\mathrm{j}\omega t}$, summing real waves reduces to adding their stationary phasors tip-to-tail and taking the real part at the end.

Check a minimal hand example: add $\cos(\omega t) + \cos(\omega t - \pi/2)$. Their phasors are $Z_1 = 1$ and $Z_2 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$, whose sum is $Z = 1 - \mathrm{j}$ with modulus $\sqrt{1^2+(-1)^2} = \sqrt{2}$ and angle $-\pi/4$. The combined wave is immediately $\sqrt{2}\cos(\omega t - \pi/4)$, without touching a single trigonometric identity.

![Figure 116 Euler rotation, conjugate reflection, and rotating phasor superposition on the complex plane](../figures_en/fig116_euler_rotating_phasor.png)

When reading Figure 116, connect the two panels side by side:

- **Panel (a) Euler's formula and basic operations on the complex plane**: A unit-circle point $e^{\mathrm{j}\phi}$ splits into horizontal real part $\cos\phi$ and vertical imaginary part $\sin\phi$; conjugation $z^*$ mirrors the arrow across the real axis, while multiplying by $\mathrm{j}$ rotates it $90^\circ$ counterclockwise.
- **Panel (b) Rotating phasor projection and tip-to-tail addition**: As $Z e^{\mathrm{j}\omega t}$ rotates counterclockwise, its projection onto the real axis traces out $A\cos(\omega t+\phi)$ in time, and adding two same-frequency waves becomes tip-to-tail vector addition of their phasors.

Let us now solve the $M$-microphone summation left open in §0.1.1—deriving the **$M$-element uniform linear array beampattern factor (Dirichlet kernel)** used throughout Chapters 2, 3, and 5. First derive the finite geometric sum: for ratio $q \neq 1$, write $S = \sum_{m=0}^{M-1} q^m = 1 + q + \cdots + q^{M-1}$, multiply by $q$ to get $qS = q + q^2 + \cdots + q^M$, and subtract so every interior term cancels, giving $(1-q)S = 1 - q^M$ and hence $S = \frac{1-q^M}{1-q}$.

For any real phase increment $u \in \mathbb{R}$ ($u \neq 2k\pi$), set $q = e^{-\mathrm{j}u}$. Factor half the phase shift out of the numerator ($e^{-\mathrm{j}Mu/2}$) and denominator ($e^{-\mathrm{j}u/2}$), leaving the prefactor $e^{-\mathrm{j}(M-1)u/2}$, then apply $e^{\mathrm{j}\theta} - e^{-\mathrm{j}\theta} = 2\mathrm{j}\sin\theta$ from Eq. (0-8) and cancel $2\mathrm{j}$:

$$\begin{aligned}
A_M(u) &= \sum_{m=0}^{M-1} e^{-\mathrm{j}m u}
= \frac{1 - e^{-\mathrm{j}M u}}{1 - e^{-\mathrm{j}u}}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\frac{e^{\mathrm{j}Mu/2} - e^{-\mathrm{j}Mu/2}}{e^{\mathrm{j}u/2} - e^{-\mathrm{j}u/2}}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\,\frac{2\mathrm{j}\sin(M u/2)}{2\mathrm{j}\sin(u/2)}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\,\frac{\sin(M u/2)}{\sin(u/2)}\qquad(u \neq 2k\pi).
\end{aligned}\tag{0-9}$$

Sanity-check $M = 2$: Eq. (0-9) gives $A_2(u) = e^{-\mathrm{j}u/2}\frac{\sin u}{\sin(u/2)} = 2\cos(u/2)e^{-\mathrm{j}u/2}$, whose modulus $2\lvert\cos(u/2)\rvert$ exactly matches the real-trigonometry two-mic result from §0.1.1.

Across the book, the residual inter-element spatial phase difference after steering an equal-weight delay-and-sum beamformer to $\theta_0$ is written $\psi = \kappa d(\sin\theta - \sin\theta_0) = \frac{2\pi d}{\lambda}(\sin\theta - \sin\theta_0)$, with wavenumber $\kappa = 2\pi f/c = 2\pi/\lambda$ (consistent with [Chapter 2 §2.6.1](02_basics-signal-model.md#sec-2-6-1), [Chapter 5 Eq. (5-5)](05_beamforming.md#sec-5-2), and [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1)). Substituting $u = -\psi$ into Eq. (0-9) cancels the minus signs and gives the normalized complex ULA beampattern:

$$\begin{aligned}
\frac{1}{M}A_M(-\psi) &= \frac{1}{M}\sum_{m=0}^{M-1} e^{+\mathrm{j}m\psi}\\
&= e^{+\mathrm{j}\frac{M-1}{2}\psi}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.
\end{aligned}$$

Three fundamental array laws follow directly from Eq. (0-9):

- **Mainlobe peak**: At $\psi = 0$ (facing the steered angle), every term equals $1$, so the unnormalized sum reaches $M$ and the normalized gain is $1$.
- **Beamwidth and angular resolution**: At $M\psi/2 = \pm\pi$ ($\psi = \pm 2\pi/M$), the numerator hits its first zero while the denominator stays nonzero. For broadside steering ($\theta_0 = 0^\circ$), plugging $\psi = \frac{2\pi d}{\lambda}\sin\theta$ into $\psi = \pm\frac{2\pi}{M}$ and canceling $2\pi$ yields $\sin\theta_{\mathrm{null}} = \pm\frac{\lambda}{Md}$; under the small-angle approximation $\sin\theta_{\mathrm{null}} \approx \theta_{\mathrm{null}}$ (radians), the broadside angular resolution scale is $\theta_{\mathrm{null}} \approx \frac{\lambda}{Md} \approx \frac{\lambda}{D}$ with $D = (M-1)d$, so larger apertures carve narrower mainlobes.
- **Spatial grating lobes and half-wavelength spacing**: Whenever $\lvert\psi\rvert = 2\pi$, numerator and denominator vanish together again and the magnitude rebounds to the full mainlobe height, creating a **spatial grating lobe**. Because $\lvert\sin\theta - \sin\theta_0\rvert \le 2$ (equality at opposite endfire angles $\pm 90^\circ$), avoiding grating lobes for all steering and arrival angles requires $\frac{2\pi d}{\lambda}\cdot 2 < 2\pi$, yielding **$d < \lambda/2$**. At the boundary $d = \lambda/2$ steered to $+90^\circ$, a grating lobe just enters at $-90^\circ$ (see [Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6) and [Chapter 3 §3.2](03_array-geometry.md#sec-3-2)).
- **Concrete $d = 4\ \mathrm{cm}$ spacing check**: Many smart speakers and conference bars space adjacent microphones by $d = 4\ \mathrm{cm}$. At $c = 343\ \mathrm{m/s}$, setting $\lambda/2 = d$ gives the grating-lobe ceiling $f_{\max} = \frac{c}{2d} = \frac{343}{0.08} \approx 4288\ \mathrm{Hz}$, covering core speech pitch and the first two or three formants ($300$–$4000\ \mathrm{Hz}$). Above $4.3\ \mathrm{kHz}$, half a wavelength becomes shorter than the mic spacing, so waves from another angle produce the exact same phase shift modulo $2\pi$ and create directional ghost peaks.

**Continuous-Time Fourier Transform (CTFT), Time-Shift Phase Law, and Group Delay**

A general non-sinusoidal wave $x(t)$ decomposes into a continuous integral of rotating phasors across all frequencies. Throughout this book, we fix the forward analysis kernel $e^{-\mathrm{j}2\pi f t}$ and inverse synthesis kernel $e^{+\mathrm{j}2\pi f t}$, defining the **Continuous-Time Fourier Transform (CTFT)** and its inverse:

$$\begin{aligned}
X(f) &= \int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t,\\
x(t) &= \int_{-\infty}^{\infty} X(f)\,e^{+\mathrm{j}2\pi f t}\,\mathrm{d}f.
\end{aligned}$$

The forward integral has a simple geometric meaning: multiplying $x(t)$ by the counter-rotating factor $e^{-\mathrm{j}2\pi f t}$ spins the frequency-$f$ phasor back to rest so time integration accumulates its complex amplitude $X(f)$, while every other frequency keeps spinning and cancels out over time. If $x(t)$ is delayed by $\tau_0 > 0$ into $y(t) = x(t - \tau_0)$, substituting $u = t - \tau_0$ ($t = u + \tau_0$, $\mathrm{d}t = \mathrm{d}u$) yields:

$$\begin{aligned}
Y(f) &= \int_{-\infty}^{\infty} x(t - \tau_0)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t\\
&= \int_{-\infty}^{\infty} x(u)\,e^{-\mathrm{j}2\pi f(u + \tau_0)}\,\mathrm{d}u\\
&= e^{-\mathrm{j}2\pi f\tau_0}\int_{-\infty}^{\infty} x(u)\,e^{-\mathrm{j}2\pi f u}\,\mathrm{d}u\\
&= e^{-\mathrm{j}2\pi f\tau_0}\,X(f).
\end{aligned}\tag{0-10}$$

Equation (0-10) locks down our book-wide phase-sign convention: **a signal arriving later by $\tau_0 > 0$ acquires a negative phase lag $\phi(f) = -2\pi f\tau_0$ at positive frequencies $f > 0$**. Converting the far-field path difference $\Delta r_{m,1} = -\vec r_m^\top\vec u$ from Eq. (0-7) into arrival delay $\tau_m = -\vec r_m^\top\vec u / c$ and substituting into Eq. (0-10) gives the uniform far-field steering-vector entry:

$$a_m(\theta) = e^{-\mathrm{j}2\pi f\tau_m} = e^{+\mathrm{j}\kappa\vec r_m^\top\vec u} = e^{+\mathrm{j}\kappa x_m\sin\theta}.$$

Notice the double-negative sign cancellation here: for a horizontal linear array along the $x$-axis, a source on the right ($\theta > 0$, so $\sin\theta > 0$) reaches a right-side microphone ($x_m > 0$) **earlier** than the origin, giving a negative arrival delay $\tau_m = -x_m\sin\theta / c < 0$; plugging negative $\tau_m$ into the negative shift factor $e^{-\mathrm{j}2\pi f\tau_m}$ of Eq. (0-10) flips the sign to a positive phase lead $e^{+\mathrm{j}(2\pi f/c)x_m\sin\theta} = e^{+\mathrm{j}\kappa x_m\sin\theta}$.

For a ULA with positions $x_m = md$ ($m = 0, \ldots, M-1$) and equal-weight steering coefficients $w_m = \frac{1}{M}e^{+\mathrm{j}\kappa m d\sin\theta_0}$, conjugating $w_m$ to $w_m^* = \frac{1}{M}e^{-\mathrm{j}\kappa m d\sin\theta_0}$ and summing across sensors yields:

$$\begin{aligned}
&\sum_{m=0}^{M-1} w_m^* a_m(\theta)\\
&\quad = \frac{1}{M}\sum_{m=0}^{M-1} e^{-\mathrm{j}\kappa m d\sin\theta_0}\,e^{+\mathrm{j}\kappa m d\sin\theta}\\
&\quad = \frac{1}{M}\sum_{m=0}^{M-1} e^{+\mathrm{j}m\psi}
= \frac{1}{M}A_M(-\psi),
\end{aligned}$$

which recovers Eq. (0-9): at the steered angle $\theta = \theta_0$, the conjugate phases cancel exactly (§0.2.5 writes this inner product compactly as $\vec w^H\vec a(\theta)$).

> **Book-Wide Phase and Delay Sign Quick-Reference Box**
>
> | Quantity | Formula | Sign Rule of Thumb |
> |---|---|---|
> | Fourier time shift (Eq. (0-10)) | $x(t-\tau_0) \leftrightarrow e^{-\mathrm{j}2\pi f\tau_0}X(f)$ | Later arrival ($\tau_0 > 0$) $\to$ negative phase lag at $f > 0$ |
> | Far-field delay & steering vector | $\tau_m = -\frac{\vec r_m^\top\vec u}{c}$, $\ a_m = e^{+\mathrm{j}\kappa\vec r_m^\top\vec u}$ | Closer mic ($\vec r_m^\top\vec u > 0$) $\to$ early ($\tau_m < 0$) $\to$ positive phase lead |
> | Beamformer output $\vec w^H\vec x$ | $w_m \propto e^{+\mathrm{j}\kappa\vec r_m^\top\vec u_0}$, applied factor $w_m^*$ | Weights share the steering sign; conjugation in $\vec w^H\vec x$ cancels phase lead |
> | Discrete cross-correlation $R_{12}[q]$ | $R_{12}[q] = \sum_n x_1[n]x_2^*[n-q]$ | Peak at $q > 0$ means mic 1 arrives later than mic 2 |

For a general phase response $\phi(f)$, why does envelope delay depend on the derivative $\mathrm{d}\phi/\mathrm{d}f$ rather than the ratio $\phi/f$? Take two nearby cosines at $f_1 = f_0 - \Delta f$ and $f_2 = f_0 + \Delta f$, apply a first-order tangent approximation $\phi(f_0 \pm \Delta f) \approx \phi_0 \pm \phi'_0\Delta f$, and combine them with Eq. (0-1):

$$\begin{aligned}
&\quad\cos\!\bigl(2\pi f_1 t + \phi(f_1)\bigr) + \cos\!\bigl(2\pi f_2 t + \phi(f_2)\bigr)\\
&= 2\cos\!\bigl(2\pi\Delta f\,t + \phi'_0\Delta f\bigr)\cos\!\bigl(2\pi f_0 t + \phi_0\bigr)\\
&= 2\cos\!\left(2\pi\Delta f\!\left(t + \frac{\phi'_0}{2\pi}\right)\right)\\
&\quad \times \cos\!\left(2\pi f_0\!\left(t + \frac{\phi_0}{2\pi f_0}\right)\right).
\end{aligned}$$

Picture the final line above as a rapid $f_0$ carrier ripple wrapped inside a slowly beating $2\cos(2\pi\Delta f\cdot\cdots)$ loudness envelope (wave-packet pouch). Because a positive time delay $\tau > 0$ replaces $t$ by $t - \tau$, rewriting $t + \frac{\phi_0}{2\pi f_0} = t - \bigl(-\frac{\phi_0}{2\pi f_0}\bigr)$ and $t + \frac{\phi'_0}{2\pi} = t - \bigl(-\frac{\phi'_0}{2\pi}\bigr)$ explains the minus signs directly: the fast carrier shifts by the **phase delay** $\tau_p(f) = -\frac{\phi(f)}{2\pi f}$, while the slowly beating loudness envelope shifts by the **group delay** $\tau_g(f) = -\frac{1}{2\pi}\frac{\mathrm{d}\phi(f)}{\mathrm{d}f}$. For a pure delay $\phi(f) = -2\pi f\tau_0$, the negative slope $\phi'_0 = -2\pi\tau_0$ combines with the leading minus sign to recover $+\tau_0$.

For a pure time delay, unwrapped phase is a straight line through the origin, so both delays equal $\tau_0$. Watch for the **phase-wrapping** boundary: numerical `atan2` returns principal values in $(-\pi, \pi]$, jumping by $2\pi$ whenever $f\tau_0$ crosses a half-integer, so phase must be unwrapped before estimating slope or group delay ([Chapter 2 §2.3](02_basics-signal-model.md#sec-2-3), [Chapter 4 §4.2](04_doa-estimation.md#sec-4-2)).

Finally, look at spectral symmetry for real signals and the **physical meaning of negative frequency $-f$**. Because a real waveform satisfies $x^*(t) = x(t)$, conjugating both sides of the forward Fourier integral gives:

$$\begin{aligned}
X^*(f) &= \left(\int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t\right)^*\\
&= \int_{-\infty}^{\infty} x(t)\,e^{+\mathrm{j}2\pi f t}\,\mathrm{d}t\\
&= \int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi (-f) t}\,\mathrm{d}t = X(-f).
\end{aligned}$$

This is **Hermitian conjugate symmetry** $X(-f) = X^*(f)$: even magnitude $\lvert X(-f)\rvert = \lvert X(f)\rvert$ and odd phase $\phi(-f) = -\phi(f)$. Beginners often ask what a "negative frequency" means physically. Eq. (0-8) answers it directly via $\cos(2\pi f_0 t) = \frac{1}{2}e^{+\mathrm{j}2\pi f_0 t} + \frac{1}{2}e^{-\mathrm{j}2\pi f_0 t}$: a single counterclockwise phasor ($+f_0$) always carries an imaginary component, so it needs a matching **clockwise** conjugate partner ($-f_0$) whose imaginary part cancels it at every instant to leave a real sound wave.

<a name="sec-0-2-3"></a>

#### 0.2.3 Discrete Fourier Transform (DFT) and Circular Cross-Correlation

Sampling a continuous acoustic wave $x(t)$ at rate $f_s$ (period $T_s = 1/f_s$) into $x[n] = x(nT_s)$ replicates its spectrum periodically every $f_s$.

An everyday visual example of aliasing is the wagon-wheel effect in movies: when a camera films at 24 frames per second and a fast wheel rotates by more than half a spoke spacing per frame, the eye misreads rapid forward motion as slow backward spinning. Audio sampling behaves identically: by the **Nyquist–Shannon sampling theorem**, spectral replicas stay separated only when the highest signal frequency lies strictly below $f_s / 2$. Any component $f_0 > f_s/2$ folds to $\lvert f_0 - m f_s\rvert \le f_s/2$, such as an unfiltered $10\ \mathrm{kHz}$ tone at $f_s = 16\ \mathrm{kHz}$ folding down to $6\ \mathrm{kHz}$.

For a finite $N$-sample sequence $x[0], \ldots, x[N-1]$, the forward **Discrete Fourier Transform (DFT)**, inverse **IDFT**, and signed physical frequency axis (matching `numpy.fft.fftfreq` and real one-sided `rfftfreq`) are defined as:

$$\begin{aligned}
X[k] &= \sum_{n=0}^{N-1} x[n]\,e^{-\mathrm{j}\frac{2\pi}{N}kn}\qquad(0 \le k < N),\\
x[n] &= \frac{1}{N}\sum_{k=0}^{N-1} X[k]\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\qquad(0 \le n < N),\\
f_k^{\mathrm{full}} &= \begin{cases}
\dfrac{k}{N}f_s, & 0 \le k < \lceil N/2\rceil,\\
\dfrac{k - N}{N}f_s, & \lceil N/2\rceil \le k < N.
\end{cases}
\end{aligned}\tag{0-11}$$

Why does an upper-half index $N - k$ represent the negative frequency $-k f_s / N$? Because $e^{-\mathrm{j}2\pi n} = 1$ for every integer $n$, expanding the twiddle factor confirms:

$$\begin{aligned}
e^{-\mathrm{j}\frac{2\pi}{N}(N - k)n}
&= e^{-\mathrm{j}2\pi n}\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= e^{-\mathrm{j}\frac{2\pi}{N}(-k)n}.
\end{aligned}$$

For even $N$, two-sided `fftfreq` assigns the Nyquist bin $k = N/2$ to $-f_s/2$, whereas one-sided `rfftfreq` ($0 \le k \le \lfloor N/2\rfloor$) labels it $+f_s/2$; because $e^{\pm\mathrm{j}\pi n} = (-1)^n$ for every integer $n$, both refer to the same discrete frequency (consistent with [Appendix A Eq. (16-1)](16_appendix-symbols-math.md#sec-16-1)). In code, avoid plugging upper-half indices $k > N/2$ directly into steering vectors $e^{-\mathrm{j}2\pi f_k\tau}$ as above-Nyquist positive frequencies.

Three core DFT theorems—**Parseval energy conservation**, **circular convolution**, and **discrete cross-correlation**—all rest on one root-of-unity orthogonality sum. For any integer $d$: if $d$ is a multiple of $N$, every term $e^{-\mathrm{j}\frac{2\pi}{N}kd} = 1$ and the sum equals $N$; otherwise $q = e^{-\mathrm{j}\frac{2\pi}{N}d} \neq 1$ satisfies $q^N = e^{-\mathrm{j}2\pi d} = 1$, so the geometric sum $(1 - q^N)/(1 - q) = 0$. Summarizing, $\frac{1}{N}\sum_{k=0}^{N-1} e^{-\mathrm{j}\frac{2\pi}{N}kd} = \delta_N[d]$ (modulo-$N$ impulse).

**1. Parseval's Energy Conservation Theorem**

Intuitively, the DFT merely expresses a signal in an orthogonal complex-sinusoid basis, so total energy cannot appear or vanish. Expanding the frequency-domain sum of squared moduli via Eq. (0-11), exchanging finite summations, and substituting the root-of-unity sum (reducing to $\delta[n-m]$ for $0 \le n, m < N$) gives:

$$\begin{aligned}
&\frac{1}{N}\sum_{k=0}^{N-1}\lvert X[k]\rvert^2\\
&\quad = \frac{1}{N}\sum_{k=0}^{N-1}\left(\sum_{n=0}^{N-1}x[n]e^{-\mathrm{j}\frac{2\pi}{N}kn}\right)\\
&\qquad \times \left(\sum_{m=0}^{N-1}x^*[m]e^{+\mathrm{j}\frac{2\pi}{N}km}\right)\\
&\quad = \sum_{n=0}^{N-1}\sum_{m=0}^{N-1}x[n]x^*[m]\\
&\qquad \times \underbrace{\left(\frac{1}{N}\sum_{k=0}^{N-1}e^{-\mathrm{j}\frac{2\pi}{N}k(n-m)}\right)}_{\delta[n-m]}\\
&\quad = \sum_{n=0}^{N-1}\lvert x[n]\rvert^2.
\end{aligned}\tag{0-12}$$

**2. Circular Convolution Theorem and Zero-Padded Linear Equivalence**

Multiplying two $N$-point spectra pointwise ($Y[k] = X[k]H[k]$), substituting $X[k] = \sum_{r=0}^{N-1} x[r]e^{-\mathrm{j}\frac{2\pi}{N}kr}$ and $H[k] = \sum_{m=0}^{N-1} h[m]e^{-\mathrm{j}\frac{2\pi}{N}km}$ from Eq. (0-11), combining exponents, and taking the $N$-point IDFT yields:

$$\begin{aligned}
y_{\mathrm{circ}}[n]
&= \frac{1}{N}\sum_{k=0}^{N-1} X[k]H[k]\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \frac{1}{N}\sum_{k=0}^{N-1}\left(\sum_{r=0}^{N-1} x[r]e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)\left(\sum_{m=0}^{N-1} h[m]e^{-\mathrm{j}\frac{2\pi}{N}km}\right)e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \sum_{r=0}^{N-1}\sum_{m=0}^{N-1} x[r]h[m]\underbrace{\left(\frac{1}{N}\sum_{k=0}^{N-1}e^{+\mathrm{j}\frac{2\pi}{N}k(n-r-m)}\right)}_{\delta_N[n-r-m]}\\
&= \sum_{m=0}^{N-1} h[m]\,x\bigl[(n - m)\bmod N\bigr]
\triangleq (x \circledast_N h)[n],
\end{aligned}$$

where the modulo-$N$ impulse $\delta_N[n-r-m]$ uniquely picks out $r = (n - m)\bmod N$ inside $\{0, \ldots, N-1\}$.

Because the orthogonality sum selects $r \equiv n - m \pmod N$, spectral multiplication performs periodic **circular convolution**. Physical room propagation, however, is aperiodic **linear convolution** $y_{\mathrm{lin}}[n] = \sum_{m=0}^{L_h-1} h[m]x[n-m]$, whose nonzero support spans $L_{\mathrm{lin}} = L_x + L_h - 1$ samples. Without zero-padding ($N = L_x$), the $L_h - 1$ tail samples at $n \ge N$ wrap back modulo $N$ onto the start of the block, causing time-domain circular aliasing ([Chapter 6 §6.2.1](06_aec.md#sec-6-2-1)).

Zero-padding both sequences to length $N_{\mathrm{pad}} \ge L_x + L_h - 1$ before the FFT leaves enough room for the full linear tail so wrap-around never occurs:

$$\begin{aligned}
N_{\mathrm{pad}} &\ge L_x + L_h - 1 \;\Longrightarrow\\
\operatorname{IDFT}_{N_{\mathrm{pad}}}\!\bigl\{X_{\mathrm{pad}}[k]\,H_{\mathrm{pad}}[k]\bigr\}[n]
&= (x * h)[n]\\
&\qquad(0 \le n < L_x + L_h - 1).
\end{aligned}\tag{0-13}$$

**3. Discrete Cross-Correlation and the Wiener–Khinchin Theorem**

To measure the relative arrival delay between two microphones, slide the second waveform $x_2$ to the right by $q$ samples and compute its inner product with $x_1$: when $q$ matches the true propagation delay, the peaks line up and the sum reaches its maximum.

Verify the lag sign on a minimal $3$-sample pulse. Let mic 2 receive a unit pulse at $n = 0$, $x_2 = [1, 0, 0]$, and mic 1 receive it $1$ sample later, $x_1 = [0, 1, 0]$. Defining discrete cross-correlation $R_{12}[q] = \sum_{n\in\mathbb{Z}} x_1[n]x_2^*[n - q]$ (zero outside the sequence) gives:

- $q = -1$: $R_{12}[-1] = x_1[0]x_2^*[1] + x_1[1]x_2^*[2] = 0$;
- $q = 0$: $R_{12}[0] = x_1[0]x_2^*[0] + x_1[1]x_2^*[1] + x_1[2]x_2^*[2] = 0$;
- $q = +1$: $R_{12}[+1] = x_1[1]x_2^*[0] = 1\cdot 1 = 1$ (positive lag $+1$ means mic 1 arrives later than mic 2).

Swapping the two channels shifts the peak of $R_{21}[q]$ to $q = -1$. To move this operation into the frequency domain without skipping steps, define the time-reversed conjugated sequence $\tilde x_2[n] \triangleq x_2^*[-n]$, so $x_2^*[n - q] = \tilde x_2[q - n]$ and $R_{12}[q] = \sum_n x_1[n]\tilde x_2[q - n] = (x_1 * \tilde x_2)[q]$.

For finite sequences of lengths $L_1$ and $L_2$, avoiding circular wrap-around requires zero-padding to $N_{\mathrm{pad}} \ge L_1 + L_2 - 1$. Store the correlation in modulo-$N_{\mathrm{pad}}$ order as $R_{12}^{\mathrm{wrap}}[r]$—placing non-negative lags $q \ge 0$ at $r = q$ and negative lags $q < 0$ at the array tail $r = N_{\mathrm{pad}} + q$.

Likewise, the nonzero samples of the time-reversed conjugated sequence $\tilde x_2[n] = x_2^*[-n]$ live at negative indices $n = -m$ ($m = 0, \ldots, L_2 - 1$); inside an $N_{\mathrm{pad}}$-point circular DFT buffer, each $n = -m$ wraps to tail index $r = (N_{\mathrm{pad}} - m)\bmod N_{\mathrm{pad}}$ ($m = 0$ at $r = 0$, $m = 1$ at $r = N_{\mathrm{pad}} - 1$, and so on). Using $e^{-\mathrm{j}2\pi k} = 1$ for every integer $k$, the $N_{\mathrm{pad}}$-point DFT of $\tilde x_2$ simplifies cleanly:

$$\begin{aligned}
\tilde X_2[k] &= \sum_{m=0}^{L_2-1} x_2^*[m]\,e^{-\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}k\bigl((N_{\mathrm{pad}} - m)\bmod N_{\mathrm{pad}}\bigr)}\\
&= \sum_{m=0}^{L_2-1} x_2^*[m]\,\underbrace{e^{-\mathrm{j}2\pi k}}_{1}\,e^{+\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}km}\\
&= \left(\sum_{m=0}^{L_2-1} x_2[m]\,e^{-\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}km}\right)^*
= X_{2,\mathrm{pad}}^*[k].
\end{aligned}$$

This exact circular tail layout directly explains the negative-index shortcut in [Quick-Start (`00a`) Section 2](00a_quickstart.md): because negative lags $q < 0$ land at the IFFT buffer tail $N_{\mathrm{pad}} + q$, NumPy indexing `cc[lags]` automatically gathers negative and positive lags in contiguous order.

Combining this with Eq. (0-13)—and setting $x_1 = x_2$ to pair autocorrelation with power spectrum—yields the discrete cross-correlation and **Wiener–Khinchin theorem** (matching `scipy.signal.correlate`):

$$\begin{aligned}
R_{12}[q] &\triangleq \sum_{n\in\mathbb{Z}} x_1[n]\,x_2^*[n - q]\\
&\qquad \bigl(N_{\mathrm{pad}} \ge L_1 + L_2 - 1\bigr),\\
&\operatorname{DFT}_{N_{\mathrm{pad}}}\!\bigl\{R_{12}^{\mathrm{wrap}}\bigr\}[k]\\
&\quad = X_{1,\mathrm{pad}}[k]\,X_{2,\mathrm{pad}}^*[k],\\
S_{xx}[k] &= \operatorname{DFT}_{N_{\mathrm{pad}}}\!\bigl\{R_{xx}^{\mathrm{wrap}}\bigr\}[k]\\
&= \lvert X_{\mathrm{pad}}[k]\rvert^2.
\end{aligned}\tag{0-14}$$

Check the modulo layout on our $3$-sample pulse ($L_1 = L_2 = 3$, choosing $N_{\mathrm{pad}} = 6 \ge 5$): IDFT output indices $0, 1, 2, 3, 4, 5$ store lags $q = 0, +1, +2, -3, -2, -1$ in order. Thus $R_{12}^{\mathrm{wrap}} = [0, 1, 0, 0, 0, 0]^\top$ puts its peak $q = +1$ at index $1$, whereas $R_{21}^{\mathrm{wrap}} = [0, 0, 0, 0, 0, 1]^\top$ wraps $q = -1$ to index $6 - 1 = 5$. To inspect a centered lag search window, apply `fftshift` or index via $N_{\mathrm{pad}} + q$ ([Chapter 4 §4.2](04_doa-estimation.md#sec-4-2), GCC-PHAT).

**Worked Anchor 0-2 (Parseval Energy, Pointwise Linear Convolution, and Circular Aliasing Check; `E00-04` uses independent sequences).**

Take $L_x = 4$-sample input $x = [1, 1, -1, 0]^\top$ and $L_h = 3$-tap causal filter $h = [1, -0.5, 0.5]^\top$. Time-domain energy is $1^2 + 1^2 + (-1)^2 + 0^2 = 3.0$. With twiddle factor $W_4 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$, Eq. (0-11) gives the $4$-point DFT:

$$\begin{aligned}
X[0] &= 1 + 1 - 1 + 0 = 1,\\
X[1] &= 1 + 1(-\mathrm{j}) + (-1)(-1) + 0 = 2 - \mathrm{j},\\
X[2] &= 1 - 1 - 1 + 0 = -1,\\
X[3] &= 1 + 1(\mathrm{j}) + (-1)(-1) + 0 = 2 + \mathrm{j} = X^*[1].
\end{aligned}$$

Frequency-domain energy is $\frac{1}{4}\bigl(1^2 + (2^2+1^2) + (-1)^2 + (2^2+1^2)\bigr) = \frac{12}{4} = 3.0$, matching Eq. (0-12) identically. Expanding the $L_{\mathrm{lin}} = 4 + 3 - 1 = 6$-sample linear convolution $y_{\mathrm{lin}}[n] = \sum_{m=0}^2 h[m]x[n-m]$ sample by sample:

- $y[0] = 1(1) = 1.0$; $y[1] = 1(1) + (-0.5)(1) = 0.5$;
- $y[2] = 1(-1) + (-0.5)(1) + 0.5(1) = -1.0$; $y[3] = 1(0) + (-0.5)(-1) + 0.5(1) = 1.0$;
- $y[4] = (-0.5)(0) + 0.5(-1) = -0.5$; $y[5] = 0.5(0) = 0.0$.

Without zero-padding, an $N = 4$ FFT multiply wraps $y_{\mathrm{lin}}[4] = -0.5$ back onto $4 \bmod 4 = 0$, corrupting the first sample from $1.0$ to $1.0 + (-0.5) = 0.5$ and producing $[0.5, 0.5, -1.0, 1.0]^\top$. Zero-padding to $N_{\mathrm{pad}} = 8 \ge 6$ per Eq. (0-13) reproduces all six exact samples $[1.0, 0.5, -1.0, 1.0, -0.5, 0.0]^\top$.

<a name="sec-0-2-4"></a>

#### 0.2.4 Short-Time Fourier Transform (STFT), Window Functions, and COLA Reconstruction

Because speech spectra evolve every few tens of milliseconds, practical front-ends slice long recordings into overlapping short frames with an analysis window $w_a[r]$ of length $N$ and hop size $H$, forming the Short-Time Fourier Transform (STFT):

$$\begin{aligned}
X[k, \ell] &= \sum_{r=0}^{N-1} x[\ell H + r]\,w_a[r]\,e^{-\mathrm{j}\frac{2\pi}{N}kr}\\
&\qquad (0 \le k < N,\ \ell \in \mathbb{Z}).
\end{aligned}$$

> **Unified Book-Wide STFT Axis Convention**: Chapters 2, 5, and 8 and Appendix A place **frequency-bin index $k$ first and time-frame index $\ell$ second**, written $X_m[k, \ell]$, matching the default `F × T` 2D spectrogram layout in Python / SciPy / Librosa. Only Chapter 7 (WPE dereverberation) locally uses frame-first $X(n, f)$ to follow Nakatani and `nara_wpe` conventions; check axis order at software boundaries.

**What is spectral leakage?** Picture snipping $N$ samples out of a smooth endless sinusoid with a pair of scissors. The abrupt drop to zero at both cut edges creates sharp steps that require wide skirts of extra frequency components to synthesize. Mathematically, this hard cut multiplies the signal by a **rectangular window** in time, which convolves its ideal spectral line with the Dirichlet kernel in Eq. (0-9) and spills energy into neighboring bins.

Here $u = 2\pi(f - f_0)/f_s$ is the digital angular frequency offset from the tone (matching the phase increment $u$ in Eq. (0-9)), so the rectangular window spectrum is the $N$-point Dirichlet kernel $A_N(u) = e^{-\mathrm{j}\frac{N-1}{2}u}\frac{\sin(Nu/2)}{\sin(u/2)}$ with mainlobe peak $N$. Set $v = Nu/2$. For large $N$ and small $u$, $\sin(u/2) \approx u/2$ and the normalized magnitude is approximately $|\sin v/v|$. The first sidelobe falls between $v=\pi$ and $v=2\pi$. Setting the numerator of the derivative of $\sin v/v$ to zero gives $v\cos v-\sin v=0$, with a peak at $v\approx4.4934$, slightly before $3\pi/2$. The peak is about $-13.26\ \mathrm{dB}$ relative to the mainlobe ([Harris, 1978, Fig. 13](https://doi.org/10.1109/PROC.1978.10837)).

To suppress sidelobes, engineers often use a **periodic (DFT-even) Hann window**. The denominator below is $N$, and the stored samples run from $r=0$ to $r=N-1$. The first sample is zero and the next zero occurs at $r=N$, the start of the next period. The last stored sample is generally positive.

$$\begin{aligned}
w_{\mathrm{Hann}}[r] &= \frac{1}{2}\!\left(1 - \cos\frac{2\pi r}{N}\right)\\
&= \frac{1}{2} - \frac{1}{4}e^{+\mathrm{j}\frac{2\pi r}{N}} - \frac{1}{4}e^{-\mathrm{j}\frac{2\pi r}{N}}
\quad(0 \le r < N).
\end{aligned}$$

By the DFT frequency-shift property, multiplying by $e^{\pm\mathrm{j}\frac{2\pi r}{N}}$ shifts the spectrum by $\pm 1$ bin: $\sum_{r=0}^{N-1} w[r]e^{\pm\mathrm{j}\frac{2\pi r}{N}}e^{-\mathrm{j}\frac{2\pi}{N}kr} = W[(k\mp 1)\bmod N]$. The Hann spectrum is therefore $\frac{1}{2}A_N(u) - \frac{1}{4}A_N(u - \frac{2\pi}{N}) - \frac{1}{4}A_N(u + \frac{2\pi}{N})$.

Why does subtracting $\pm 1$-bin shifted copies collapse the far sidelobes? Plugging $u \pm \frac{2\pi}{N}$ into $A_N(u)$ flips $\sin(Nu/2 \pm \pi) = -\sin(Nu/2)$ while the linear phase prefactor $e^{-\mathrm{j}\frac{N-1}{2}(u \pm 2\pi/N)}$ simultaneously introduces a factor near $-1$, so the two minus signs cancel and the shifted far sidelobes match the sign of the central $\frac{1}{2}A_N(u)$. Combining them as $\frac{1}{2} - \frac{1}{4} - \frac{1}{4}$ therefore cancels the slow $1/u$ sidelobe tails against each other, dropping the first sidelobe to **$-31.5\ \mathrm{dB}$** (at twice the mainlobe width) and steepening roll-off from $6$ to $18\ \mathrm{dB/oct}$.

![Figure 130 STFT sliding-window framing and mainlobe–sidelobe trade-off across common windows](../figures_en/fig130_stft_window_tradeoff.png)

Read Figure 130 by pairing time-domain framing with frequency-domain window spectra:

- **Sliding-window framing view**: Frame length $N$ sets the analysis span and hop $H$ sets overlap; tapered windows such as Hann smoothly pull frame boundaries to zero, avoiding rectangular scissor cuts.
- **Window frequency-response view**: With relative frequency offset on the horizontal axis and normalized dB magnitude on the vertical axis, the rectangular window offers the narrowest mainlobe but a high $-13.3\ \mathrm{dB}$ first sidelobe, whereas Hann, Hamming, and Blackman trade wider mainlobes for progressively deeper sidelobe rejection.

To synthesize back to time when spectra are unmodified, take each frame's $N$-point IDFT (recovering $x[\ell H + r]w_a[r]$), multiply by a synthesis window $w_s[r]$, and overlap-add at hop $H$. Setting $r = n - \ell H$ (zero outside the window) gives:

$$\begin{aligned}
\hat x[n] &= \sum_{\ell \in \mathbb{Z}} \bigl(x[n]\,w_a[n - \ell H]\bigr)\,w_s[n - \ell H]\\
&= x[n]\underbrace{\sum_{\ell \in \mathbb{Z}} w_a[n - \ell H]\,w_s[n - \ell H]}_{g[n]}.
\end{aligned}$$

Without pointwise division, perfect reconstruction ($\hat x[n] = x[n]$) across the steady interior requires the **Constant / Weighted Overlap-Add (COLA / WOLA) condition**:

$$g[n] \triangleq \sum_{\ell \in \mathbb{Z}} w_a[n - \ell H]\,w_s[n - \ell H] = 1\qquad(\forall\,n \in \mathbb{Z}).\tag{0-15}$$

Let us check three classic periodic-Hann overlap sums step by step using only $\cos(\theta + \pi) = -\cos\theta$ and $\cos^2\theta = \frac{1+\cos 2\theta}{2}$:

1. **$50\%$ overlap ($H = N/2$) linear sum**: Adjacent frames differ in phase by $\pi$, so the two cosine terms cancel to $1$.
2. **$50\%$ overlap squared sum (common pitfall)**: Squaring both halves cancels the linear cosine term but leaves $\cos^2\frac{2\pi r}{N}$, producing a double-frequency ripple $\frac{1}{4}\cos\frac{4\pi r}{N}$ oscillating between $0.50$ and $1.00$.
3. **$75\%$ overlap ($H = N/4$) four-frame squared sum**: Pairing frames $q = 0, 2$ and $q = 1, 3$ forms two $50\%$-overlap squared sums shifted by $N/4$; the double-frequency cosine shifts by $\pi$ and cancels identically to the constant $1.5$.

Summarizing all three identities:

$$\begin{aligned}
&\text{(1) }50\%\text{ overlap (}H=N/2,\ 0 \le r < N/2\text{), linear sum:}\\
&\quad w_{\mathrm{Hann}}[r] + w_{\mathrm{Hann}}\!\left[r+\tfrac{N}{2}\right]\\
&\qquad = \frac{1-\cos\frac{2\pi r}{N}}{2} + \frac{1+\cos\frac{2\pi r}{N}}{2} = 1;\\
&\text{(2) }50\%\text{ (}0 \le r < N/2\text{), squared sum (counterexample):}\\
&\quad w_{\mathrm{Hann}}^2[r] + w_{\mathrm{Hann}}^2\!\left[r+\tfrac{N}{2}\right]
= \left(\frac{1-\cos\frac{2\pi r}{N}}{2}\right)^2 + \left(\frac{1+\cos\frac{2\pi r}{N}}{2}\right)^2\\
&\qquad = \frac{2 + 2\cos^2\frac{2\pi r}{N}}{4}
= \frac{1+\cos^2\frac{2\pi r}{N}}{2}
= \frac{3}{4} + \frac{1}{4}\cos\frac{4\pi r}{N} \in [0.50,\ 1.00];\\
&\text{(3) }75\%\text{ (}H=N/4,\ 0 \le r < N/4\text{), 4-frame squared:}\\
&\quad \sum_{q=0}^{3} w_{\mathrm{Hann}}^2\!\left[r+\tfrac{qN}{4}\right]
= \left(\frac{3}{4}+\frac{1}{4}\cos\frac{4\pi r}{N}\right)\\
&\qquad + \left(\frac{3}{4}-\frac{1}{4}\cos\frac{4\pi r}{N}\right) = 1.5.
\end{aligned}\tag{0-16}$$

With periodic Hann windows at both analysis and synthesis and $50\%$ overlap, the two window products sum to a value in $[0.5,1]$. The unnormalized amplitude varies by at most $6.02\ \mathrm{dB}$. The discrete samples reach $0.5$ at $r=N/4$, which requires $N$ to be divisible by $4$.

Equation (0-16) maps onto three standard practices: pure OLA with Hann analysis and rectangular synthesis ($50\%$ overlap, $g \equiv 1$); symmetric **square-root Hann** WOLA $w_a = w_s = \sqrt{w_{\mathrm{Hann}}}$ at $50\%$ overlap (keeping $w_a w_s = w_{\mathrm{Hann}}$ and $g \equiv 1$ while smoothing frame-edge discontinuities after spectral modification); or, when using full Hann on both ends, either dividing pointwise by nonzero $g[n]$ (the NOLA condition) or raising overlap to $75\%$ ($H = N/4$) and dividing by the constant $1.5$ (verified in `E00-05`).

![Figure 84 Complex phasor rotation, delay-induced linear phase slope, zero-padded linear convolution, and COLA overlap-add reconstruction](../figures_en/fig84_complex_phasor_fourier.png)

Figure 84 shows the results of `E00-03`–`E00-05` alongside the worked examples. On a narrow screen, [open the full-size figure](../figures_en/fig84_complex_phasor_fourier.png). Read the panels in order for phasors, delay-induced phase, convolution, and windowed synthesis.

- **Panel (a) Complex phasor addition**: At $f = 1\ \mathrm{kHz}$, direct phasor $Z_1 = 1$ (solid blue) and quarter-cycle delayed phasor $Z_2 = -\mathrm{j}$ at $\Delta\tau = 250\ \mu\mathrm{s}$ (dashed orange) add tip-to-tail into $Z = 1 - \mathrm{j}$ (solid red) of modulus $\sqrt{2} \approx 1.414$ and phase $-45^\circ$.
- **Panel (b) Pure-delay linear phase slope ($f_s = 16\ \mathrm{kHz}$)**: Delays of $1, 2, 4$ samples ($62.5, 125, 250\ \mu\mathrm{s}$) trace three straight negative-slope lines through the origin; blue markers show the three `E00-03` test bins.
- **Panel (c) Circular wrap-around vs. zero-padded linear convolution**: Blue stems and open circles mark the $6$-sample linear truth of `E00-04`, green squares mark the zero-padded $N_{\mathrm{pad}} = 8$ FFT inverse (exact overlap), and red triangles show unpadded $N = 4$ wrapping $y[4] = 0.5$ back onto $n = 0$ to yield $1.5$.
- **Panel (d) STFT synthesis denominator envelope ($N = 32$)**: Across the steady interior, $50\%$-overlap Hann OLA (blue) and sqrt-Hann WOLA (green) hold flat at $1.0$; $75\%$-overlap squared Hann (purple) holds flat at $1.5$; unnormalized $50\%$-overlap squared Hann (red) ripples sharply between $0.50$ and $1.00$.

When Chapters 4, 6, 7, or 10 call for $z$-transform poles and zeros, multichannel Bézout coprime inversion, fractional-delay roll-off, or multirate polyphase filterbanks, consult [Appendix C §18.2](18_appendix-advanced-math.md#sec-18-2).

<a name="sec-0-2-5"></a>

#### 0.2.5 Complex Vector Inner Products and Hermitian Spectral Decomposition

**Matrix Operations Warm-Up, Complex Inner-Product Norms, and Cauchy–Schwarz Inequality**

In the narrowband multichannel frequency domain, the complex phasors of $M$ microphones at a single bin form a column vector $\vec x = [x_1, \ldots, x_M]^\top \in \mathbb{C}^{M\times 1}$, while multichannel linear systems and second-order statistics are expressed by complex matrices $\mathbf A \in \mathbb{C}^{M\times K}$. Five core matrix rules support the rest of the book:

1. **Matrix multiplication and Hermitian transpose**: For $\mathbf A \in \mathbb{C}^{M\times K}$ and $\mathbf B \in \mathbb{C}^{K\times P}$, entry $(i, j)$ of the product is $(\mathbf A\mathbf B)_{ij} = \sum_{k=1}^K A_{ik}B_{kj}$, and order generally does not commute ($\mathbf A\mathbf B \neq \mathbf B\mathbf A$). The **Hermitian (conjugate) transpose** swaps rows with columns and conjugates every entry, $(\mathbf A^H)_{ij} = A_{ji}^*$, reversing products as $(\mathbf A\mathbf B)^H = \mathbf B^H\mathbf A^H$.
2. **$2\times 2$ determinant, inverse, and matrix rank**: The maximum number of linearly independent columns is the **rank** $\operatorname{rank}(\mathbf A)$. For a $2\times 2$ matrix, $\det\mathbf M = ad - bc \neq 0$ is necessary and sufficient for invertibility; its inverse swaps diagonal entries, negates off-diagonal entries, and divides by the determinant (Eq. (0-17)). For example, the symmetric matrix below has $\det = 3$, and multiplying by its inverse recovers $\mathbf I_2$:

   $$\mathbf M = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix},\qquad
   \mathbf M^{-1} = \frac{1}{3}\begin{bmatrix}2 & -1\\ -1 & 2\end{bmatrix}.$$

3. **Eigenvalues and eigenvectors**: A scalar $\lambda$ and nonzero vector $\vec v$ satisfying $\mathbf A\vec v = \lambda\vec v$ signify a direction that the transform only scales without rotating; they solve the characteristic equation $\det(\mathbf A - \lambda\mathbf I) = 0$. For the same matrix $\mathbf M$ above, solving $(2-\lambda)^2 - 1 = 0$ yields $\lambda_1 = 3$ ($\vec v_1 \propto [1, 1]^\top$) and $\lambda_2 = 1$ ($\vec v_2 \propto [1, -1]^\top$), summing to the trace $4$ and multiplying to the determinant $3$.
4. **Matrix trace and cyclic permutation**: The **trace** of a square matrix is the sum of its diagonal entries, $\operatorname{tr}(\mathbf C) = \sum_i C_{ii}$. For dimension-compatible $\mathbf A \in \mathbb{C}^{M\times K}$ and $\mathbf B \in \mathbb{C}^{K\times M}$, swapping the two finite sums establishes the **cyclic trace identity**:
   $$\begin{aligned}
   \operatorname{tr}(\mathbf A\mathbf B) &= \sum_{i=1}^M \sum_{j=1}^K A_{ij}B_{ji}\\
   &= \sum_{j=1}^K \sum_{i=1}^M B_{ji}A_{ij} = \operatorname{tr}(\mathbf B\mathbf A).
   \end{aligned}$$
5. **Vector and matrix norms**: Common vector norms are the $\ell_1$ norm $\|\vec x\|_1 = \sum_i \lvert x_i\rvert$ (measuring sparsity), Euclidean $\ell_2$ norm $\|\vec x\|_2 = \sqrt{\vec x^H\vec x} = \sqrt{\sum_i \lvert x_i\rvert^2}$ (square root of energy), and $\ell_\infty$ norm $\|\vec x\|_\infty = \max_i \lvert x_i\rvert$ (peak magnitude). Common matrix norms are the **Frobenius norm** $\|\mathbf A\|_F = \sqrt{\sum_{i,j}\lvert A_{ij}\rvert^2} = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)}$ and **spectral $\ell_2$ norm** $\|\mathbf A\|_2 = \max_{\|\vec x\|_2 = 1}\|\mathbf A\vec x\|_2$ (maximum amplification factor).

Collecting the four most frequently used formulas:

$$\begin{aligned}
\begin{bmatrix}a & b\\ c & d\end{bmatrix}^{-1}
&= \frac{1}{ad - bc}\begin{bmatrix}d & -b\\ -c & a\end{bmatrix}\quad(ad \neq bc),\\
\operatorname{tr}(\mathbf A\mathbf B) &= \operatorname{tr}(\mathbf B\mathbf A),\qquad
\|\mathbf A\|_F = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)},\\
\|\vec x\|_2^2 &= \vec x^H\vec x = \sum_{m=1}^M \lvert x_m\rvert^2.
\end{aligned}\tag{0-17}$$

**Why must a complex vector inner product conjugate one of its arguments?** A $2$-element counterexample shows why: take the nonzero vector $\vec x = [1, \mathrm{j}]^\top$. Without conjugation, $\vec x^\top\vec x = 1^2 + \mathrm{j}^2 = 1 - 1 = 0$, assigning zero length to a nonzero vector! Using the Hermitian inner product $\vec x^H\vec x = 1\cdot 1 + (-\mathrm{j})\cdot\mathrm{j} = 2$ guarantees a strictly positive real squared length for every nonzero complex vector.

Compared with the real dot product, the **complex inner product** $\langle\vec u, \vec v\rangle = \vec u^H\vec v = \sum_{m=1}^M u_m^* v_m$ obeys three key rules:

- **Conjugate symmetry**: Swapping the arguments conjugates the result, $\vec v^H\vec u = (\vec u^H\vec v)^*$.
- **Conjugate-linear on the left, linear on the right**: Scalars pull out conjugated from the left, $(\alpha\vec u)^H\vec v = \alpha^*(\vec u^H\vec v)$, and unchanged from the right, $\vec u^H(\beta\vec v) = \beta(\vec u^H\vec v)$.
- **Positive-definite length**: $\vec u^H\vec u = \sum_{m=1}^M \lvert u_m\rvert^2 \ge 0$, vanishing if and only if $\vec u = \vec 0$.

Throughout this book, a linear beamformer output is defined as the conjugate inner product $y = \vec w^H\vec x = \sum_{m=1}^M w_m^* x_m$. For any complex vectors $\vec u, \vec v \in \mathbb{C}^M$, the **Cauchy–Schwarz inequality** gives the tight upper bound on squared inner-product magnitude:

$$\lvert\vec u^H \vec v\rvert^2 \le (\vec u^H \vec u)(\vec v^H \vec v) = \|\vec u\|_2^2\,\|\vec v\|_2^2,\tag{0-18}$$

with equality if and only if $\vec u$ and $\vec v$ are complex-collinear ($\vec u = \alpha\vec v$ for some $\alpha \in \mathbb{C}$, or at least one vector is zero). Here is the full proof: if $\vec v = \vec 0$ both sides vanish; if $\vec v \neq \vec 0$, set the projection scalar $\alpha = \frac{\vec v^H\vec u}{\vec v^H\vec v}$ (with conjugate $\alpha^* = \frac{\vec u^H\vec v}{\vec v^H\vec v}$) and expand the non-negative squared norm of the residual $\vec u - \alpha\vec v$:

$$\begin{aligned}
0 \le \|\vec u - \alpha\vec v\|_2^2
&= (\vec u - \alpha\vec v)^H(\vec u - \alpha\vec v)\\
&= \vec u^H\vec u - \alpha\vec u^H\vec v - \alpha^*\vec v^H\vec u + \lvert\alpha\rvert^2\vec v^H\vec v\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}\\
&\quad - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}
+ \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}.
\end{aligned}$$

Moving the subtracted fraction to the left and multiplying by $\|\vec v\|_2^2 > 0$ yields Eq. (0-18), with equality solely when $\vec u - \alpha\vec v = \vec 0$.

Apply Eq. (0-18) directly to white-noise SNR optimization: suppose a single source has power $\phi_s$ and steering vector $\vec a$, while independent sensor noise has equal variance $\sigma_n^2$ per channel. Output target power is $\phi_s\lvert\vec w^H\vec a\rvert^2$ and output white-noise power is $\sigma_n^2\|\vec w\|_2^2$, so Eq. (0-18) gives:

$$\begin{aligned}
\mathrm{SNR}_{\mathrm{out}}
&= \frac{\phi_s\lvert\vec w^H\vec a\rvert^2}{\sigma_n^2\|\vec w\|_2^2}\\
&\le \frac{\phi_s}{\sigma_n^2}\,\|\vec a\|_2^2,
\end{aligned}$$

with equality if and only if $\vec w \propto \vec a$. Thus, in spatially white noise, the matched-filter delay-and-sum beamformer achieves the maximum possible linear-beamformer SNR ([Chapter 5 §5.2](05_beamforming.md#sec-5-2)).

**Hermitian Symmetry, Unitary Matrices, and Spectral Noise Coloring**

Using the expectation defined in §0.1.2, the **spatial covariance matrix** of a multichannel narrowband vector $\vec x \in \mathbb{C}^M$ is $\mathbf R_{xx} = \mathbb{E}[\vec x\vec x^H] \in \mathbb{C}^{M\times M}$ (subtracting the mean first when centered). For every microphone pair $(i, j)$, $(\mathbf R_{xx})_{ij} = \mathbb{E}[x_i x_j^*] = (\mathbb{E}[x_j x_i^*])^* = (\mathbf R_{xx})_{ji}^*$, so $\mathbf R_{xx}$ is automatically **Hermitian symmetric** ($\mathbf R^H = \mathbf R$).

The fastest way to read a spatial covariance matrix is to inspect each entry of the $2\times 2$ case $\mathbf R_{xx} = \begin{bmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{bmatrix}$:

| Matrix Entry | Formula | Physical Meaning (What Two Mics Observe) |
|---|---|---|
| Diagonal $R_{11},\ R_{22}$ | $\mathbb{E}[\lvert x_1\rvert^2],\ \mathbb{E}[\lvert x_2\rvert^2]$ | Average narrowband signal power at mic 1 and mic 2 (non-negative real) |
| Off-diagonal magnitude $\lvert R_{12}\rvert$ | $\lvert\mathbb{E}[x_1 x_2^*]\rvert$ | Degree of shared coherence: $0$ for white noise, $\sqrt{R_{11}R_{22}}$ for one point source |
| Off-diagonal phase $\angle R_{12}$ | $\arg\bigl(\mathbb{E}[x_1 x_2^*]\bigr)$ | Average inter-microphone phase difference encoding source direction (DOA) |
| Lower entry $R_{21}$ | $R_{12}^*$ | Complex-conjugate mirror of $R_{12}$; adds no independent parameter |

Why must complex output power be written as $\vec w^H\mathbf R\vec w$ rather than $\vec w^\top\mathbf R\vec w$? Taking $\mathbf R = \mathbf I_2$ and $\vec w = [1, \mathrm{j}]^\top$ gives $\vec w^\top\mathbf R\vec w = 1^2 + \mathrm{j}^2 = 0$, and general non-conjugated quadratic forms even turn complex!

Using the Hermitian quadratic form guarantees $(\vec w^H\mathbf R\vec w)^H = \vec w^H\mathbf R^H\vec w = \vec w^H\mathbf R\vec w \in \mathbb{R}$, and for any covariance matrix $\vec w^H\mathbf R_{xx}\vec w = \mathbb{E}[\lvert\vec w^H\vec x\rvert^2] \ge 0$. A Hermitian matrix with this property is **positive semidefinite** ($\mathbf R \succeq \mathbf 0$); if strictly positive for every nonzero $\vec w$, it is **positive definite** ($\mathbf R \succ \mathbf 0$).

The complex counterpart of a real orthogonal matrix is a **unitary matrix** $\mathbf U \in \mathbb{C}^{M\times M}$, whose columns are orthonormal under the complex inner product: $\mathbf U^H\mathbf U = \mathbf U\mathbf U^H = \mathbf I_M$ (so $\mathbf U^{-1} = \mathbf U^H$). Geometrically, left-multiplying by $\mathbf U$ is a rigid complex rotation preserving every vector norm $\|\mathbf U\vec v\|_2 = \|\vec v\|_2$ and inner product $(\mathbf U\vec a)^H(\mathbf U\vec b) = \vec a^H\vec b$.

Hermitian matrices are especially well behaved because all their eigenvalues are real and eigenvectors belonging to distinct eigenvalues are automatically orthogonal:

- **Real eigenvalues**: Let $\mathbf R\vec u = \lambda\vec u$ ($\vec u \neq \vec 0$). Left-multiplying by $\vec u^H$ gives $\lambda\|\vec u\|_2^2 = \vec u^H\mathbf R\vec u$. Taking the conjugate transpose of both sides and using $\mathbf R^H = \mathbf R$ yields $\lambda^*\|\vec u\|_2^2 = (\vec u^H\mathbf R\vec u)^H = \vec u^H\mathbf R\vec u = \lambda\|\vec u\|_2^2$. Since $\|\vec u\|_2^2 > 0$, we conclude $\lambda^* = \lambda \in \mathbb{R}$.
- **Orthogonal eigenvectors**: Let $\mathbf R\vec u_1 = \lambda_1\vec u_1$ and $\mathbf R\vec u_2 = \lambda_2\vec u_2$ with $\lambda_1 \neq \lambda_2$. Then $\vec u_2^H(\mathbf R\vec u_1) = \lambda_1\vec u_2^H\vec u_1$, while using Hermitian symmetry and real $\lambda_2$ gives $\vec u_2^H\mathbf R\vec u_1 = (\mathbf R\vec u_2)^H\vec u_1 = \lambda_2\vec u_2^H\vec u_1$. Subtracting gives $(\lambda_1 - \lambda_2)\vec u_2^H\vec u_1 = 0$, forcing $\vec u_2^H\vec u_1 = 0$.

**Minimal $2\times 2$ complex Hermitian hand example**: For the complex Hermitian matrix $\mathbf R$ below, solving $(2-\lambda)^2 - (\mathrm{j})(-\mathrm{j}) = (2-\lambda)^2 - 1 = 0$ gives positive real eigenvalues $\lambda_1 = 3$ and $\lambda_2 = 1$:

$$\begin{aligned}
\mathbf R &= \begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\\
\vec u_1 &= \frac{1}{\sqrt{2}}\begin{bmatrix}1\\ -\mathrm{j}\end{bmatrix},\qquad
\vec u_2 = \frac{1}{\sqrt{2}}\begin{bmatrix}1\\ +\mathrm{j}\end{bmatrix}.
\end{aligned}$$

Checking orthogonality gives $\vec u_1^H\vec u_2 = \frac{1}{2}\bigl(1\cdot 1 + (+\mathrm{j})(+\mathrm{j})\bigr) = \frac{1}{2}(1 - 1) = 0$, and $3\vec u_1\vec u_1^H + 1\vec u_2\vec u_2^H$ reproduces $\mathbf R$ identically.

The **Hermitian spectral theorem** guarantees that every Hermitian matrix diagonalizes via a unitary eigenvector matrix $\mathbf U$ as $\mathbf R = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$. When $\mathbf R \succ \mathbf 0$ (all $\lambda_m > 0$), this uniquely defines the **Hermitian positive-definite square root** $\mathbf R^{1/2}$ and its inverse $\mathbf R^{-1/2}$:

$$\begin{aligned}
\mathbf R &= \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \sum_{m=1}^M \lambda_m\vec u_m\vec u_m^H,\\
\mathbf R^{\pm 1/2} &= \mathbf U\boldsymbol{\Lambda}^{\pm 1/2}\mathbf U^H.
\end{aligned}\tag{0-19}$$

Verify both square-root properties in one line: using $\mathbf U^H\mathbf U = \mathbf I_M$, multiplying directly gives $\mathbf R^{1/2}\mathbf R^{1/2} = \mathbf U\boldsymbol{\Lambda}^{1/2}(\mathbf U^H\mathbf U)\boldsymbol{\Lambda}^{1/2}\mathbf U^H = \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \mathbf R$, and because every $\lambda_m > 0$ is real, $(\mathbf R^{1/2})^H = \mathbf U(\boldsymbol{\Lambda}^{1/2})^H\mathbf U^H = \mathbf R^{1/2}$ remains Hermitian.

**Correlated noise-coloring intuition**: Left-multiplying unit independent white noise $\vec z$ ($\mathbb{E}[\vec z\vec z^H] = \mathbf I_M$) by $\mathbf R^{1/2}$ creates $\vec v = \mathbf R^{1/2}\vec z$ with exact target covariance:

$$\begin{aligned}
\mathbb{E}\bigl[\vec v\vec v^H\bigr]
&= \mathbf R^{1/2}\,\mathbb{E}\bigl[\vec z\vec z^H\bigr]\,(\mathbf R^{1/2})^H\\
&= \mathbf R^{1/2}\mathbf I_M\mathbf R^{1/2} = \mathbf R.
\end{aligned}$$

This is the exact mechanism used in [Chapter 2 §2.5.2](02_basics-signal-model.md#sec-2-5-2) to shape independent Gaussian draws into 3D diffuse correlated room noise.

> **Gate 1B Station Check-In**: You now hold every mathematical tool needed for [Chapter 2 (Acoustic Signal Model)](02_basics-signal-model.md) and the main track of [Chapter 3 (Array Geometry)](03_array-geometry.md). Switch to Chapters 2–3 to build acoustic and geometric intuition, then return to [§0.3 Gate 2A](#sec-0-3) before starting Chapter 4.

---

<a name="sec-0-3"></a>

### 0.3 Gate 2A: Core Matrix Decompositions and Eigenvalue Tools (Unlocks Chapter 4)

> **Gate 2A Station Guide**: This first core-engine station builds subspace projection, Cholesky pre-whitening, SVD regularization, Woodbury updates, and eigendecompositions. Finishing this section unlocks [Chapter 4 (DOA Estimation)](04_doa-estimation.md).

<a name="sec-0-3-1"></a>

#### 0.3.1 Least Squares, Orthogonal Projection, and Pseudoinverse

In localization and separation, we constantly split an $M$-microphone observation into two pieces: the component lying inside the space spanned by target steering vectors, and the residual perpendicular to that space. For a complex matrix $\mathbf A \in \mathbb{C}^{M\times K}$ of rank $r = \operatorname{rank}(\mathbf A)$, the set of all linear combinations of its columns (or rows) is a subspace, and the number of vectors in a maximal linearly independent basis is its dimension.

Before reading the table, picture a concrete 3D scene: take a full-column-rank $3\times 2$ matrix $\mathbf A$ whose two non-collinear columns span a flat 2D tabletop passing through the origin—that plane is the **column space** $\mathcal R(\mathbf A)$, while the single vertical line poking straight out of the table is the **left nullspace** $\mathcal N(\mathbf A^H)$, perpendicular to every vector on the table. Meanwhile, because the two columns are linearly independent, no nonzero input is crushed to zero, so the **nullspace** $\mathcal N(\mathbf A)$ holds only $\{\vec 0\}$ and the entire 2D input plane forms the **conjugate row space** $\mathcal R(\mathbf A^H)$.

The fundamental theorem of linear algebra partitions the input space $\mathbb{C}^K$ and observation space $\mathbb{C}^M$ into two orthogonal complementary pairs (using $\mathbf A^H$ over $\mathbb{C}$):

| Fundamental Subspace | Definition | Ambient Space & Dim. | Typical Physical Meaning in Array Processing |
|---|---|---|---|
| Column space $\mathcal R(\mathbf A)$ | $\{\mathbf A\vec z : \vec z \in \mathbb{C}^K\}$ | $\mathbb{C}^M$, dim $r$ | Signal (or known-interference) subspace spanned by $K$ steering vectors |
| Left nullspace $\mathcal N(\mathbf A^H)$ | $\{\vec y \in \mathbb{C}^M : \mathbf A^H\vec y = \vec 0\}$ | $\mathbb{C}^M$, dim $M - r$ | MUSIC noise subspace or GSC blocking subspace orthogonal to the signal |
| Conjugate row space $\mathcal R(\mathbf A^H)$ | $\{\mathbf A^H\vec y : \vec y \in \mathbb{C}^M\}$ | $\mathbb{C}^K$, dim $r$ | Source-amplitude combinations uniquely identifiable from array data |
| Nullspace $\mathcal N(\mathbf A)$ | $\{\vec z \in \mathbb{C}^K : \mathbf A\vec z = \vec 0\}$ | $\mathbb{C}^K$, dim $K - r$ | Ambiguous source subspace invisible due to spatial aliasing or duplicate columns |

Verify orthogonality of both complementary pairs directly: for any $\mathbf A\vec z \in \mathcal R(\mathbf A)$ and $\vec y \in \mathcal N(\mathbf A^H)$ (so $\mathbf A^H\vec y = \vec 0$), their complex inner product is $(\mathbf A\vec z)^H\vec y = \vec z^H(\mathbf A^H\vec y) = 0$, giving $\mathcal R(\mathbf A) \perp \mathcal N(\mathbf A^H)$. Likewise, for any $\mathbf A^H\vec y \in \mathcal R(\mathbf A^H)$ and $\vec z \in \mathcal N(\mathbf A)$, $(\mathbf A^H\vec y)^H\vec z = \vec y^H(\mathbf A\vec z) = 0$, so $\mathcal R(\mathbf A^H) \perp \mathcal N(\mathbf A)$.

Why is the Gram matrix $\mathbf A^H\mathbf A \in \mathbb{C}^{K\times K}$ guaranteed to be invertible whenever $\mathbf A$ has full column rank ($r = K$)? Check its nullspace: if $(\mathbf A^H\mathbf A)\vec z = \vec 0$, left-multiplying by $\vec z^H$ gives $\|\mathbf A\vec z\|_2^2 = \vec z^H\mathbf A^H\mathbf A\vec z = 0$, forcing $\mathbf A\vec z = \vec 0$. Because the columns of $\mathbf A$ are linearly independent, $\vec z = \vec 0$ is the only solution, so $\mathbf A^H\mathbf A$ is nonsingular (satisfying the positive-definiteness condition of §0.2.5: $\|\mathbf A\vec z\|_2^2 > 0$).

Now solve least-squares projection: given an observation $\vec b \in \mathbb{C}^M$, find the closest vector $\vec b_\parallel = \mathbf A\hat{\vec z}$ inside $\mathcal R(\mathbf A)$. Geometrically, dropping a perpendicular from $\vec b$ onto the plane $\mathcal R(\mathbf A)$ requires the residual $\vec b_\perp = \vec b - \mathbf A\hat{\vec z}$ to be orthogonal to every column of $\mathbf A$, giving the complex normal equations:

$$\begin{aligned}
\mathbf A^H(\vec b - \mathbf A\hat{\vec z}) = \vec 0
&\;\Longleftrightarrow\;
(\mathbf A^H\mathbf A)\hat{\vec z} = \mathbf A^H\vec b\\
&\;\Longleftrightarrow\;
\hat{\vec z} = (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b.
\end{aligned}$$

Left-multiplying $\hat{\vec z}$ by $\mathbf A$ produces the column-space orthogonal projector $\mathbf P_{\mathcal R(\mathbf A)}$ and its complement $\mathbf P_{\mathcal R(\mathbf A)}^\perp$. Verify that the residual always lands in the left nullspace:

$$\begin{aligned}
&\mathbf A^H\bigl(\mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)}\bigr)\\
&\quad = \mathbf A^H - \bigl(\mathbf A^H\mathbf A\bigr)\bigl(\mathbf A^H\mathbf A\bigr)^{-1}\mathbf A^H\\
&\quad = \mathbf A^H - \mathbf A^H = \mathbf 0.
\end{aligned}$$

In particular, setting $K = 1$ and replacing $\mathbf A$ with a real clean speech reference $\vec s \in \mathbb{R}^{N\times 1}$ ($\vec s \neq \vec 0$) gives $\mathbf A^H = \vec s^\top$ and $\mathbf A^H\mathbf A = \|\vec s\|_2^2$.

Why does speech-separation evaluation favor **Scale-Invariant Signal-to-Distortion Ratio (SI-SDR)**? If an enhanced waveform sounds spotless but is simply half as loud as the reference, turning up the volume restores it completely, whereas raw sample subtraction penalizes the gain mismatch heavily. Projecting the estimate $\hat{\vec s}$ orthogonally onto $\vec s$ automatically fits the optimal gain $\alpha = \vec s^\top\hat{\vec s}/\|\vec s\|_2^2$, separating true target $\vec s_{\mathrm{target}}$ from irreducible perpendicular distortion $\vec e_{\mathrm{noise}}$ ([Chapter 8 §8.5](08_speech-separation.md#sec-8-5), [Chapter 15 §15.2](15_target-extraction-diarization.md#sec-15-2)):

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H,\\
\mathbf P_{\mathcal R(\mathbf A)}^\perp &= \mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)},\\
\vec s_{\mathrm{target}} &= \frac{\vec s^\top\hat{\vec s}}{\|\vec s\|_2^2}\,\vec s,\\
\vec e_{\mathrm{noise}} &= \hat{\vec s} - \vec s_{\mathrm{target}},\\
&\mathrm{SI\text{-}SDR}\\
&\quad = 10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{target}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).
\end{aligned}\tag{0-20}$$

Check SI-SDR on a $2$-sample speech toy example: let clean reference $\vec s = [1, 1]^\top$ and noisy estimate $\hat{\vec s} = [3, 1]^\top$. Eq. (0-20) yields target projection $\vec s_{\mathrm{target}} = \frac{4}{2}[1, 1]^\top = [2, 2]^\top$ (energy $8$) and residual $\vec e_{\mathrm{noise}} = [1, -1]^\top$ (energy $2$), giving $\mathrm{SI\text{-}SDR} = 10\log_{10}(8/2) \approx +6.02\ \mathrm{dB}$. Scaling $\hat{\vec s}$ by $5\times$ to $[15, 5]^\top$ multiplies both energies by $25$ and leaves SI-SDR strictly unchanged at $+6.02\ \mathrm{dB}$.

Verify three algebraic properties of $\mathbf P = \mathbf P_{\mathcal R(\mathbf A)}$:

- **Conjugate self-symmetry**: Denote $\mathbf M^{-H} \triangleq (\mathbf M^H)^{-1} = (\mathbf M^{-1})^H$; since $(\mathbf A^H\mathbf A)^H = \mathbf A^H\mathbf A$, we have $(\mathbf A^H\mathbf A)^{-H} = (\mathbf A^H\mathbf A)^{-1}$, and hence $\mathbf P^H = \mathbf A(\mathbf A^H\mathbf A)^{-H}\mathbf A^H = \mathbf P$ (satisfying Hermitian symmetry from §0.2.5).
- **Idempotence and $\{0, 1\}$ eigenvalues**: Direct multiplication gives $\mathbf P^2 = \mathbf A(\mathbf A^H\mathbf A)^{-1}(\mathbf A^H\mathbf A)(\mathbf A^H\mathbf A)^{-1}\mathbf A^H = \mathbf P$. If $\mathbf P\vec v = \lambda\vec v$ ($\vec v \neq \vec 0$), left-multiplying by $\mathbf P$ gives $\lambda\vec v = \mathbf P\vec v = \mathbf P^2\vec v = \lambda^2\vec v$, so $(\lambda^2 - \lambda)\vec v = \vec 0$ and every eigenvalue is strictly $0$ or $1$.
- **Trace equals subspace dimension**: Applying the cyclic trace identity in Eq. (0-17) gives $\operatorname{tr}(\mathbf P) = \operatorname{tr}\!\bigl((\mathbf A^H\mathbf A)^{-1}\mathbf A^H\mathbf A\bigr) = \operatorname{tr}(\mathbf I_K) = K$.

Because $\vec b = \vec b_\parallel + \vec b_\perp$ and the perpendicular residual obeys $\vec b_\parallel^H\vec b_\perp = \vec b^H\mathbf P^H(\mathbf I_M - \mathbf P)\vec b = \vec b^H(\mathbf P - \mathbf P^2)\vec b = 0$, expanding $\|\vec b_\parallel + \vec b_\perp\|_2^2 = \|\vec b_\parallel\|_2^2 + \vec b_\parallel^H\vec b_\perp + \vec b_\perp^H\vec b_\parallel + \|\vec b_\perp\|_2^2$ eliminates both cross terms, proving the complex Pythagorean identity $\|\vec b\|_2^2 = \|\vec b_\parallel\|_2^2 + \|\vec b_\perp\|_2^2$.

The second line of Eq. (0-20) also reveals SI-SDR's physical boundary: during target-speaker silence ($\vec s = \vec 0$), the denominator $\|\vec s\|_2^2 = 0$ creates a division-by-zero singularity, so Chapter 15 switches to dedicated silence-energy objectives in silent segments.

**Worked Anchor 0-3 (Entry-by-Entry Complex Column-Space Projection; `E00-06` uses an independent matrix).**

Take observation $\vec b = [1, 1, 0]^\top$ ($\|\vec b\|_2^2 = 2$) and full-column-rank $\mathbf A \in \mathbb{C}^{3\times 2}$ (note $+\mathrm{j}$ conjugates to $-\mathrm{j}$ in column 3 of $\mathbf A^H$):

$$\mathbf A = \begin{bmatrix}1 & 0\\ 0 & 1\\ \mathrm{j} & 1\end{bmatrix},\qquad
\mathbf A^H = \begin{bmatrix}1 & 0 & -\mathrm{j}\\ 0 & 1 & 1\end{bmatrix}.$$

Computing the Gram matrix, projection weights, and orthogonal decomposition step by step:

$$\begin{aligned}
\mathbf A^H\mathbf A &= \begin{bmatrix}1\cdot 1 + 0 + (-\mathrm{j})\mathrm{j} & 0 + 0 + (-\mathrm{j})\cdot 1\\ 0 + 0 + 1\cdot\mathrm{j} & 0 + 1\cdot 1 + 1\cdot 1\end{bmatrix}\\
&= \begin{bmatrix}2 & -\mathrm{j}\\ \mathrm{j} & 2\end{bmatrix}\quad(\det = 4 - 1 = 3),\\
(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\qquad
\mathbf A^H\vec b = \begin{bmatrix}1\\ 1\end{bmatrix},\\
\hat{\vec z} &= (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b = \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\end{bmatrix},\\
\vec b_\parallel &= \mathbf A\hat{\vec z} = \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\\ \mathrm{j}(2+\mathrm{j}) + (2-\mathrm{j})\end{bmatrix}\\
&= \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\\ 1+\mathrm{j}\end{bmatrix},\\
\vec b_\perp &= \vec b - \vec b_\parallel = \frac{1}{3}\begin{bmatrix}1-\mathrm{j}\\ 1+\mathrm{j}\\ -1-\mathrm{j}\end{bmatrix}.
\end{aligned}$$

Check orthogonality:

$$\begin{aligned}
\vec b_\parallel^H\vec b_\perp
&= \frac{1}{9}\bigl((2-\mathrm{j})(1-\mathrm{j}) + (2+\mathrm{j})(1+\mathrm{j})\\
&\quad + (1-\mathrm{j})(-1-\mathrm{j})\bigr)\\
&= \frac{1}{9}\bigl((1-\mathrm{j}3) + (1+\mathrm{j}3) - 2\bigr) = 0.
\end{aligned}$$

The squared norms are $\|\vec b_\parallel\|_2^2 = \frac{5+5+2}{9} = \frac{4}{3}$ and $\|\vec b_\perp\|_2^2 = \frac{2+2+2}{9} = \frac{2}{3}$, summing to $2 = \|\vec b\|_2^2$.

The numerical boundary of this closed form is conditioning: when columns of $\mathbf A$ are nearly collinear and $\det(\mathbf A^H\mathbf A) \approx 0$, explicitly inverting $\mathbf A^H\mathbf A$ amplifies round-off error by the squared condition number; practical code builds an orthonormal basis $\mathbf U_r$ via QR or SVD and evaluates the projector as $\mathbf P_{\mathcal R(\mathbf A)} = \mathbf U_r\mathbf U_r^H$ (§0.3.3).

<a name="sec-0-3-2"></a>

#### 0.3.2 Cholesky Factorization and Pre-Whitening

Computing a full eigendecomposition to form $\mathbf R^{1/2}$ is expensive inside iterative algorithms. For strictly positive-definite $\mathbf R \succ \mathbf 0$, the **Cholesky factorization** $\mathbf R = \mathbf L\mathbf L^H$ ($L_{jj} > 0$) runs at half the cost of Gaussian elimination; expanding $\mathbf L\mathbf L^H = \mathbf R$ in $2\times 2$ shows where the recursion comes from:

$$\begin{aligned}
&\begin{bmatrix}L_{11} & 0\\ L_{21} & L_{22}\end{bmatrix}
\begin{bmatrix}L_{11} & L_{21}^*\\ 0 & L_{22}\end{bmatrix}\\
&\quad = \begin{bmatrix}L_{11}^2 & L_{11}L_{21}^*\\ L_{21}L_{11} & \lvert L_{21}\rvert^2 + L_{22}^2\end{bmatrix}\\
&\quad = \begin{bmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{bmatrix}.
\end{aligned}$$

Matching entries gives $L_{11} = \sqrt{R_{11}}$, $L_{21} = R_{21}/L_{11}$, and $L_{22} = \sqrt{R_{22} - \lvert L_{21}\rvert^2}$, which generalizes column by column to any $M\times M$ Hermitian positive-definite matrix as:

$$\begin{aligned}
\mathbf R &= \mathbf L\mathbf L^H\quad\Longleftrightarrow\quad
L_{jj} = \sqrt{R_{jj} - \sum_{k=1}^{j-1}\lvert L_{jk}\rvert^2},\\
L_{ij} &= \frac{1}{L_{jj}}\!\left(R_{ij} - \sum_{k=1}^{j-1} L_{ik}L_{jk}^*\right)\qquad(i > j).
\end{aligned}$$

Plugging in a $2\times 2$ positive-definite example yields $L_{11} = 2$, $L_{21} = 1$, and $L_{22} = \sqrt{5-1} = 2$:

$$\mathbf R = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}
\quad\Longrightarrow\quad
\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}.$$

The inverse operation to coloring is **pre-whitening**: left-multiplying correlated noise $\vec v$ (with covariance $\mathbf R$) by $\mathbf L^{-1}$ (or $\mathbf R^{-1/2}$) yields covariance $\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H} = \mathbf I_M$, reshaping any tilted noise ellipsoid back into isotropic white noise (the core engine of GEV in §0.3.6 and WLS in §0.5.3).

![Figure 131 Hermitian covariance ellipsoid and Cholesky pre-whitening geometric transformation](../figures_en/fig131_hermitian_whitening_geometry.png)

Read Figure 131 from left to right to see the geometry of pre-whitening:

- **Left panel (correlated-noise ellipsoid)**: Correlated room noise stretches into a tilted equal-probability ellipse, with stronger variance along the correlated major axis and quieter variance along the minor axis.
- **Right panel (pre-whitened coordinates via $\mathbf L^{-1}$)**: Applying $\mathbf L^{-1}$ rescales and de-tilts the noise ellipse back into an isotropic unit circle ($\mathbf I$) while rotating the target vector, turning colored-noise optimization into a standard white-noise problem.

Keep invertibility distinct from positive definiteness: invertibility merely asks that $\lambda_m \neq 0$, whereas positive definiteness requires $\lambda_m > 0$. If covariance subtraction creates a negative eigenvalue, Cholesky halts on a negative square root and blind inversion produces unphysical negative power.

<a name="sec-0-3-3"></a>

#### 0.3.3 Singular Value Decomposition (SVD), Condition Number, and Tikhonov Regularization

**1. Geometric Intuition of SVD and a $2\times 2$ Ellipse Toy Example**

Acoustic imaging dictionaries ([Chapter 12 §12.7](12_acoustic-imaging.md#sec-12-7)) and binaural matching matrices ([Chapter 14 §14.5](14_spatial-wearable-arrays.md#sec-14-5)) involve rectangular or non-symmetric transfer matrices $\mathbf G \in \mathbb{C}^{M\times N}$ that cannot be eigendecomposed directly. The **Singular Value Decomposition (SVD)** captures a clean geometric fact: every linear matrix transform acts as three simple steps—"rotate the input space to align with principal axes ($\mathbf V^H$) $\to$ stretch each orthogonal axis independently by $\sigma_i$ ($\boldsymbol{\Sigma}$) $\to$ rotate into the output space ($\mathbf U$)"—mapping the unit circle onto an ellipse.

Check a hand-calculable $2\times 2$ toy matrix $\mathbf G$ and compute $\mathbf G^\top\mathbf G$:

$$\mathbf G = \frac{1}{\sqrt{2}}\begin{bmatrix}3 & -1\\ 3 & 1\end{bmatrix},\qquad
\mathbf G^\top\mathbf G = \begin{bmatrix}9 & 0\\ 0 & 1\end{bmatrix}.$$

Its columns are $\vec g_1 = \frac{3}{\sqrt{2}}[1, 1]^\top$ (length $3$ at $45^\circ$) and $\vec g_2 = \frac{1}{\sqrt{2}}[-1, 1]^\top$ (length $1$ at $135^\circ$). Reading off $\mathbf V = \mathbf I_2$, $\sigma_1 = 3$, $\sigma_2 = 1$, $\vec u_1 = \frac{1}{\sqrt{2}}[1, 1]^\top$, and $\vec u_2 = \frac{1}{\sqrt{2}}[-1, 1]^\top$, we see that $\mathbf G$ stretches the horizontal axis by $3$, leaves the vertical axis at $1$, and rotates the resulting ellipse counterclockwise by $45^\circ$.

For general $\mathbf G \in \mathbb{C}^{M\times N}$, $\mathbf G^H\mathbf G \in \mathbb{C}^{N\times N}$ is always Hermitian positive semidefinite, so Eq. (0-19) gives $\mathbf G^H\mathbf G = \mathbf V\boldsymbol{\Lambda}\mathbf V^H$. Define the **singular values** $\sigma_i = \sqrt{\lambda_i} > 0$ for the $r = \operatorname{rank}(\mathbf G)$ positive eigenvalues and the left singular vectors $\vec u_i = \frac{1}{\sigma_i}\mathbf G\vec v_i$ (so $\mathbf G\vec v_i = \sigma_i\vec u_i$). Checking orthonormality:

$$\begin{aligned}
\vec u_i^H\vec u_j &= \frac{1}{\sigma_i\sigma_j}\vec v_i^H(\mathbf G^H\mathbf G)\vec v_j\\
&= \frac{\lambda_j}{\sigma_i\sigma_j}\vec v_i^H\vec v_j = \delta_{ij},
\end{aligned}$$

where $\delta_{ij}$ is the Kronecker delta ($1$ if $i = j$, else $0$). For the remaining zero-eigenvalue columns ($j > r$, $\lambda_j = 0$), computing the squared norm gives $\|\mathbf G\vec v_j\|_2^2 = \vec v_j^H(\mathbf G^H\mathbf G)\vec v_j = \lambda_j\|\vec v_j\|_2^2 = 0$, so $\mathbf G\vec v_j = \vec 0$ identically.

Extending $\{\vec u_1, \ldots, \vec u_r\}$ to an $M\times M$ unitary matrix $\mathbf U$ and stacking all $N$ columns $\mathbf G\vec v_i = \sigma_i\vec u_i$ ($i \le r$) and $\mathbf G\vec v_j = \vec 0$ ($j > r$) side by side yields $\mathbf G\mathbf V = \mathbf U\boldsymbol{\Sigma}$; right-multiplying by $\mathbf V^H$ ($\mathbf V\mathbf V^H = \mathbf I_N$) closes the construction of the **full SVD** $\mathbf G = \mathbf U\boldsymbol{\Sigma}\mathbf V^H$ and its compact **thin SVD** $\mathbf G = \mathbf U_r\boldsymbol{\Sigma}_r\mathbf V_r^H$:

| Factor | Full SVD Shape | Thin SVD Shape | Geometric Role and Properties |
|---|---|---|---|
| $\mathbf U$ / $\mathbf U_r$ | $M\times M$ | $M\times r$ | Orthonormal basis of output space (first $r$ columns span $\mathcal R(\mathbf G)$) |
| $\boldsymbol{\Sigma}$ / $\boldsymbol{\Sigma}_r$ | $M\times N$ | $r\times r$ | Diagonal matrix of singular values $\sigma_1 \ge \cdots \ge \sigma_r > 0$ (axis stretches) |
| $\mathbf V^H$ / $\mathbf V_r^H$ | $N\times N$ | $r\times N$ | Orthonormal basis of input space (first $r$ columns span $\mathcal R(\mathbf G^H)$) |

For full-column-rank ($r = N$) matrices, the **$\ell_2$ condition number** $\kappa_2(\mathbf G) \triangleq \sigma_1 / \sigma_r \ge 1$ measures the aspect ratio between the longest and shortest semi-axes of the output ellipse. Setting $\tilde{\vec x} = \mathbf V^H\vec x$, unitary invariance gives $\|\mathbf G\vec x\|_2^2 = \sum_{i=1}^r \sigma_i^2\lvert\tilde x_i\rvert^2 \le \sigma_1^2\|\vec x\|_2^2$ (attained at $\vec x = \vec v_1$), so $\|\mathbf G\|_2 = \sigma_1$ and $\|\mathbf G^+\|_2 = 1/\sigma_r$. Here $\boldsymbol{\Sigma}^+ \in \mathbb{R}^{N\times M}$ is formed by transposing the shape of $\boldsymbol{\Sigma}$ and inverting each nonzero singular value $\sigma_i \mapsto 1/\sigma_i$ while keeping all zero entries at $0$. When $\mathbf G$ has full column rank ($r = N$), substituting thin SVD $\mathbf G = \mathbf U_N\boldsymbol{\Sigma}_N\mathbf V^H$ into the normal-equation left inverse from §0.3.1 confirms exact agreement:

$$(\mathbf G^H\mathbf G)^{-1}\mathbf G^H = (\mathbf V\boldsymbol{\Sigma}_N^2\mathbf V^H)^{-1}(\mathbf V\boldsymbol{\Sigma}_N\mathbf U_N^H) = \mathbf V\boldsymbol{\Sigma}_N^{-2}(\mathbf V^H\mathbf V)\boldsymbol{\Sigma}_N\mathbf U_N^H = \mathbf V\boldsymbol{\Sigma}_N^{-1}\mathbf U_N^H = \mathbf G^+.$$

Summarizing the **SVD**, **Moore–Penrose pseudoinverse** $\mathbf G^+$, and **normal-equation condition-number squaring law**:

$$\begin{aligned}
\mathbf G &= \mathbf U\boldsymbol{\Sigma}\mathbf V^H = \sum_{i=1}^r \sigma_i\,\vec u_i\vec v_i^H\qquad(\sigma_1 \ge \cdots \ge \sigma_r > 0),\\
\mathbf G^+ &= \mathbf V\boldsymbol{\Sigma}^+\mathbf U^H = \sum_{i=1}^r \frac{1}{\sigma_i}\,\vec v_i\vec u_i^H,\\
\kappa_2(\mathbf G^H\mathbf G) &= \frac{\sigma_1^2}{\sigma_r^2} = \kappa_2(\mathbf G)^2.
\end{aligned}\tag{0-21}$$

Note two numerical facts. First, if $r < N$, then $\mathbf G^H\mathbf G$ is singular with infinite standard $\ell_2$ condition number—do not report the ratio of nonzero singular values as its ordinary condition number. Second, in rank-deficient or underdetermined systems, any least-squares solution has the form $\vec x = \mathbf G^+\vec y + \vec z$ with $\vec z \in \mathcal N(\mathbf G)$; because $\mathbf G^+\vec y \in \mathcal R(\mathbf G^H) \perp \mathcal N(\mathbf G)$, the Pythagorean identity $\|\vec x\|_2^2 = \|\mathbf G^+\vec y\|_2^2 + \|\vec z\|_2^2$ proves that $\hat{\vec x} = \mathbf G^+\vec y$ uniquely achieves the minimum $\ell_2$ norm.

For full-column-rank least squares, prefer **QR factorization** ($\mathbf G = \mathbf Q\mathbf R$ via Gram–Schmidt or Householder reflections, solving triangular $\mathbf R\vec x = \mathbf Q^H\vec y$), which keeps the condition number at $\kappa_2(\mathbf G) = \sigma_1/\sigma_r$ rather than squaring it to $\kappa_2(\mathbf G)^2$ (squaring $\kappa_2 = 10^5$ to $10^{10}$ discards roughly $10$ double-precision digits).

**2. Ill-Conditioned Noise Amplification and Tikhonov / TSVD Regularization**

Suppose noisy data satisfy $\vec y = \vec y_0 + \Delta\vec y$ with $\vec y_0 = \mathbf G\vec x_{\mathrm{true}}$, and the true vector has **no blind nullspace component ($\vec x_{\mathrm{true}} \in \mathcal R(\mathbf G^H)$)** (automatic when $\mathbf G$ has full column rank). Then $\mathbf G^+\mathbf G\vec x_{\mathrm{true}} = \vec x_{\mathrm{true}}$ and applying the pseudoinverse gives $\mathbf G^+\vec y = \vec x_{\mathrm{true}} + \sum_{i=1}^r \frac{\vec u_i^H\Delta\vec y}{\sigma_i}\vec v_i$ (any nullspace component would be annihilated by $\mathbf G$ and unrecoverable). Any tiny singular value $\sigma_r \ll \sigma_1$ amplifies noise along $\vec u_r$ by $1/\sigma_r$.

Multiplying the two norm bounds $\|\Delta\vec x\|_2 = \|\mathbf G^+\Delta\vec y\|_2 \le \frac{1}{\sigma_r}\|\Delta\vec y\|_2$ and $\|\vec y_0\|_2 = \|\mathbf G\vec x_{\mathrm{true}}\|_2 \le \sigma_1\|\vec x_{\mathrm{true}}\|_2$ and dividing by $\|\vec x_{\mathrm{true}}\|_2\|\vec y_0\|_2$ (for nonzero $\vec x_{\mathrm{true}} \in \mathcal R(\mathbf G^H)$) yields the tight relative-error bound:

$$\frac{\|\Delta\vec x\|_2}{\|\vec x_{\mathrm{true}}\|_2} \le \kappa_2(\mathbf G)\frac{\|\Delta\vec y\|_2}{\|\vec y_0\|_2}.$$

![Figure 118 Three-step SVD geometry, ill-conditioned noise amplification, and Tikhonov damping](../figures_en/fig118_svd_geometry_conditioning.png)

When reading Figure 118, pair forward stretching on the left with ill-conditioned inversion on the right:

- **Panel (a) Three-step SVD transform and rank-1 truncation**: The input unit circle is rotated by $\mathbf V^H$, stretched along orthogonal axes by $(\sigma_1 = 3, \sigma_2 = 1)$, and rotated by $\mathbf U$ into a tilted ellipse; dropping the minor axis $\sigma_2$ yields the optimal rank-1 approximation along the major axis.
- **Panel (b) High-condition-number inversion and Tikhonov damping**: Inverting a flat ellipse via $\mathbf G^+$ stretches tiny noise along the minor axis by $1/\sigma_2$; adding Tikhonov parameter $\varepsilon$ smoothly damps weak-mode gain and blocks noise blow-up.

To tame weak-mode noise amplification, start with a **1D scalar Tikhonov special case**: for one scalar observation $y = \sigma x + n$, dividing by a tiny gain $\sigma = 0.01$ amplifies noise $100\times$. Adding a quadratic weight penalty $\varepsilon x^2$ ($\varepsilon > 0$) to $(\sigma x - y)^2$ and differentiating gives:

$$\hat x_\varepsilon = \frac{\sigma}{\sigma^2 + \varepsilon}\,y = \frac{\sigma^2}{\sigma^2 + \varepsilon}\cdot\frac{y}{\sigma}.$$

Strong channels ($\sigma^2 \gg \varepsilon$) keep weight $\approx 1$, whereas tiny channels ($\sigma^2 \ll \varepsilon$) roll smoothly down to $\sigma/\varepsilon \to 0$ instead of blowing up.

Now extend this idea to matrices via the **Tikhonov (ridge / diagonal-loading)** objective $J_\varepsilon(\vec x) = \|\mathbf G\vec x - \vec y\|_2^2 + \varepsilon\|\vec x\|_2^2$ with absolute loading $\varepsilon > 0$. Rotating coordinates unitarily via $\tilde{\vec x} = \mathbf V^H\vec x$ and $\tilde{\vec y} = \mathbf U^H\vec y$ ($\tilde y_i = \vec u_i^H\vec y$) decouples the matrix problem into independent scalar modes:

$$\begin{aligned}
J_\varepsilon(\vec x)
&= \|\boldsymbol{\Sigma}\tilde{\vec x} - \tilde{\vec y}\|_2^2 + \varepsilon\|\tilde{\vec x}\|_2^2\\
&= \sum_{i=1}^r \Bigl(\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2\Bigr)\\
&\quad + \sum_{i>r}^M \lvert\tilde y_i\rvert^2 + \varepsilon\sum_{i>r}^N \lvert\tilde x_i\rvert^2.
\end{aligned}$$

Completing the complex square in each term by expanding the quadratic expression and factoring out $(\sigma_i^2 + \varepsilon)$ yields:

$$\begin{aligned}
&\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2\\
&\quad = (\sigma_i^2 + \varepsilon)\lvert\tilde x_i\rvert^2
- \sigma_i\tilde x_i^*\tilde y_i\\
&\qquad - \sigma_i\tilde x_i\tilde y_i^* + \lvert\tilde y_i\rvert^2\\
&\quad = (\sigma_i^2 + \varepsilon)\left\lvert\tilde x_i - \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i\right\rvert^2\\
&\qquad + \frac{\varepsilon}{\sigma_i^2 + \varepsilon}\lvert\tilde y_i\rvert^2.
\end{aligned}$$

The unique minimizer sits at $\tilde x_i = \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i$ (with $\tilde x_i = 0$ for $i > r$). Rotating back via $\mathbf V$ and cross-checking against the regularized normal equation by substituting $\mathbf G = \mathbf U\boldsymbol{\Sigma}\mathbf V^H$ and $\mathbf I_N = \mathbf V\mathbf V^H$ confirms exact equivalence:

$$\begin{aligned}
(\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y
&= \mathbf V\bigl(\boldsymbol{\Sigma}^\top\boldsymbol{\Sigma} + \varepsilon\mathbf I_N\bigr)^{-1}\mathbf V^H\bigl(\mathbf V\boldsymbol{\Sigma}^\top\mathbf U^H\vec y\bigr)\\
&= \mathbf V\bigl(\boldsymbol{\Sigma}^\top\boldsymbol{\Sigma} + \varepsilon\mathbf I_N\bigr)^{-1}\boldsymbol{\Sigma}^\top\mathbf U^H\vec y
= \sum_{i=1}^r \frac{\sigma_i}{\sigma_i^2 + \varepsilon}(\vec u_i^H\vec y)\vec v_i.
\end{aligned}$$

This links the matrix formula directly to singular-value filtering, giving the closed-form **Tikhonov soft shrinkage** and **Truncated SVD (TSVD) hard threshold** (relative cutoff $\rho \ge 0$):

$$\begin{aligned}
\hat{\vec x}_\varepsilon &= (\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y\\
&= \sum_{i=1}^r w_i(\varepsilon)\,\frac{\vec u_i^H\vec y}{\sigma_i}\,\vec v_i,\\
w_i(\varepsilon) &\triangleq \frac{\sigma_i^2}{\sigma_i^2 + \varepsilon},\\
\hat{\vec x}_{\mathrm{TSVD}} &= \sum_{\sigma_i > \rho\sigma_1} \frac{\vec u_i^H\vec y}{\sigma_i}\,\vec v_i.
\end{aligned}\tag{0-22}$$

Check both limits: strong modes ($\sigma_i^2 \gg \varepsilon$) keep $w_i(\varepsilon) \to 1$ nearly unbiased, while ill-conditioned weak modes ($\sigma_i^2 \ll \varepsilon$) smoothly reduce the effective inverse gain from diverging $1/\sigma_i$ down to $\sigma_i/\varepsilon \to 0$.

Throughout the book we distinguish two diagonal-loading conventions: **absolute loading** $\mathbf R + \varepsilon\mathbf I$ ($\varepsilon$ carries power units, so rescaling the input alters regularization strength), and **dimensionless relative loading** $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$, which scales automatically with signal level but needs a small noise-floor guard when $\operatorname{tr}(\mathbf R) = 0$ (see `E00-07` and [Appendix A §16.3](16_appendix-symbols-math.md#sec-16-3)).

When studying ESPRIT or subspace perturbation analysis ([Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)), consult [Appendix C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1) for best low-rank approximation (Eckart–Young–Mirsky), Total Least Squares (TLS), and Weyl / Davis–Kahan subspace perturbation bounds.

<a name="sec-0-3-4"></a>

#### 0.3.4 Woodbury Matrix Inversion Identity

In Recursive Least Squares (RLS, [Chapter 6 §6.6.4](06_aec.md#sec-6-6-4)), online WPE ([Chapter 7 §7.4](07_wpe-dereverberation.md#sec-7-4)), and single-interferer analytic MVDR, a covariance matrix frequently takes the form "easy-to-invert base $\mathbf A \in \mathbb{C}^{M\times M}$ plus a low-rank update $\mathbf U\mathbf C\mathbf V$," where $\mathbf U \in \mathbb{C}^{M\times K}$, $\mathbf C \in \mathbb{C}^{K\times K}$, $\mathbf V \in \mathbb{C}^{K\times M}$, and $K \ll M$.

Start with the **1D scalar special case**: for positive $a$ and increment $c u^2$, ordinary fraction arithmetic rewrites the reciprocal of a sum as the original reciprocal minus a single correction:

$$\frac{1}{a + c u^2} = \frac{1}{a} - \frac{c u^2}{a(a + c u^2)} = a^{-1} - a^{-1}u\bigl(c^{-1} + u a^{-1} u\bigr)^{-1} u a^{-1}.$$

In an $M$-microphone array, adding one interferer $\sigma_i^2\vec u\vec u^H$ (rank $1$) or $K$ interferers $\mathbf U\mathbf C\mathbf V$ bends the base matrix only along $K$ directions, avoiding an $O(M^3)$ full re-inversion.

**Four-Step Block-Elimination Derivation of Woodbury**: Rather than memorizing the identity and multiplying afterward, solve $(\mathbf A + \mathbf U\mathbf C\mathbf V)\vec x = \vec b$ directly. Introduce the $K$-dimensional helper vector $\vec y \triangleq \mathbf C\mathbf V\vec x$; whenever $\mathbf A$, $\mathbf C$, and the small $K\times K$ matrix $\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U$ are invertible, four elimination steps suffice:

1. Rewrite the original system as $\mathbf A\vec x + \mathbf U\vec y = \vec b$ and solve for $\vec x = \mathbf A^{-1}(\vec b - \mathbf U\vec y)$;
2. Rewrite the helper definition as $\mathbf C^{-1}\vec y - \mathbf V\vec x = \vec 0$;
3. Substitute Step 1 into Step 2 to eliminate the high-dimensional vector $\vec x$:
   $$\begin{aligned}
   &\mathbf C^{-1}\vec y - \mathbf V\mathbf A^{-1}(\vec b - \mathbf U\vec y) = \vec 0\\
   &\quad \Longrightarrow\quad
   \bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)\vec y = \mathbf V\mathbf A^{-1}\vec b;
   \end{aligned}$$
4. Solve for $\vec y = (\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}\vec b$ and substitute back into Step 1 to obtain $\vec x = \bigl[\mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}\bigr]\vec b$.

Since $\vec b$ is arbitrary, the bracketed matrix is $(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}$, yielding the **Sherman–Morrison–Woodbury matrix inversion lemma** (reducing inversion from $O(M^3)$ to $O(K^3)$):

$$\begin{aligned}
&(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}\\
&\quad = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U\bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)^{-1}\mathbf V\mathbf A^{-1}.
\end{aligned}\tag{0-23}$$

Now specialize Eq. (0-23) step by step to the single-interferer **Sherman–Morrison rank-one inverse** by setting $K = 1$, $\mathbf A = \sigma_n^2\mathbf I_M$ ($\mathbf A^{-1} = \frac{1}{\sigma_n^2}\mathbf I_M$), $\mathbf U = \vec u$, $\mathbf C = [\sigma_i^2]$ ($\mathbf C^{-1} = \sigma_i^{-2}$), and $\mathbf V = \vec u^H$:

$$\begin{aligned}
\bigl(\sigma_n^2\mathbf I_M + \sigma_i^2\vec u\vec u^H\bigr)^{-1}
&= \frac{1}{\sigma_n^2}\mathbf I_M\\
&\quad - \frac{1}{\sigma_n^4}\vec u\left(\frac{1}{\sigma_i^2} + \frac{\vec u^H\vec u}{\sigma_n^2}\right)^{-1}\vec u^H\\
&= \frac{1}{\sigma_n^2}\mathbf I_M\\
&\quad - \frac{\sigma_i^2\,\vec u\vec u^H}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)}.
\end{aligned}\tag{0-24}$$

The second line multiplies top and bottom of the scalar fraction by $\sigma_n^2\sigma_i^2$. Multiplying Eq. (0-24) on the right by the interferer steering vector $\vec u$, with array-level interference-to-noise ratio $\mathrm{INR} = \frac{\sigma_i^2\|\vec u\|_2^2}{\sigma_n^2}$, yields:

$$\begin{aligned}
\mathbf R^{-1}\vec u
&= \frac{1}{\sigma_n^2}\vec u\\
&\quad - \frac{\sigma_i^2\|\vec u\|_2^2}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)}\,\vec u\\
&= \frac{1}{\sigma_n^2(1+\mathrm{INR})}\vec u.
\end{aligned}$$

Check a minimal $2\times 2$ integer example: set $\sigma_n^2 = 1$, $\sigma_i^2 = 2$, and $\vec u = [1, 1]^\top$ ($\|\vec u\|_2^2 = 2$, $\mathrm{INR} = 4$). Forming $\mathbf R = \mathbf I_2 + 2\vec u\vec u^\top$ and applying Eq. (0-24) gives:

$$\begin{aligned}
\mathbf R &= \begin{bmatrix}3 & 2\\ 2 & 3\end{bmatrix},\\
\mathbf R^{-1} &= \mathbf I_2 - \frac{2}{1 + 4}\begin{bmatrix}1 & 1\\ 1 & 1\end{bmatrix}
= \frac{1}{5}\begin{bmatrix}3 & -2\\ -2 & 3\end{bmatrix},
\end{aligned}$$

which satisfies $\mathbf R\mathbf R^{-1} = \mathbf I_2$ and $\mathbf R^{-1}\vec u = \frac{1}{5}\vec u = (1+\mathrm{INR})^{-1}\vec u$, showing exactly how covariance inversion carves an adaptive null of depth $(1+\mathrm{INR})^{-1}$ toward a strong interferer.

Watch a classic online-recursion boundary: repeating rank-one subtractive updates on an inverse covariance $\mathbf P$ across many frames gradually erodes Hermitian symmetry and positive definiteness through floating-point drift; periodically re-symmetrize $\mathbf P \leftarrow \frac{1}{2}(\mathbf P + \mathbf P^H)$ or use Cholesky / QR square-root recursions.

General block-matrix LDU factorization, Schur-complement inversion, and Sylvester's determinant identity are collected in [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2).

<a name="sec-0-3-5"></a>

#### 0.3.5 Toeplitz, Circulant Matrices, and DFT Diagonalization

Many fast algorithms and multi-source identifiability guarantees in array signal processing rest on three highly structured matrix families:

1. **Toeplitz matrices (stationary autocorrelation and ULA covariance)**: Every diagonal parallel to the main diagonal is constant, $T_{ij} = t_{i-j}$, needing only $O(N)$ parameters instead of $O(N^2)$. Stationary speech autocorrelation matrices and ULA diffuse-noise coherence matrices (Chapters 2, 4, 6) are Hermitian Toeplitz ($t_{-k} = t_k^*$).
2. **Circulant matrices (algebraic heart of FFT diagonalization)**: A special Toeplitz matrix in which each column cyclically shifts the preceding column downward by one entry, $C_{ij} = c_{(i-j)\bmod N}$. Let $\mathbf F$ be the unitary $N$-point DFT matrix with $F_{kn} = \frac{1}{\sqrt{N}}e^{-\mathrm{j}\frac{2\pi}{N}kn}$ ($\mathbf F^H\mathbf F = \mathbf I_N$). Acting with $\mathbf C$ on the $k$-th conjugate Fourier basis vector $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}$ and substituting $r = (m - n)\bmod N$ ($n \equiv m - r \pmod N$) gives:

$$\begin{aligned}
(\mathbf C\vec f_k)_m
&= \sum_{n=0}^{N-1} c_{(m-n)\bmod N}\,\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \sum_{r=0}^{N-1} c_r\,\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}k(m - r)}\\
&= \left(\sum_{r=0}^{N-1} c_r\,e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}km}\\
&= \lambda_k\,(\vec f_k)_m.
\end{aligned}$$

Note that $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn} = F_{kn}^* = (\mathbf F^H)_{nk}$, so $\vec f_k$ is precisely column $k$ of $\mathbf F^H$. Stacking all $N$ columns side by side gives $\mathbf C\mathbf F^H = \mathbf F^H\operatorname{diag}(\lambda_0, \ldots, \lambda_{N-1})$, and left-multiplying by $\mathbf F$ ($\mathbf F\mathbf F^H = \mathbf I_N$) yields line 1 of Eq. (0-25), $\mathbf F\mathbf C\mathbf F^H = \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr)$. Thus **every circulant matrix shares the exact same Fourier eigenvectors, and its eigenvalues are the $N$-point DFT of its first column $\vec c$**. Frequency-domain block adaptive filtering (FDAF, Chapter 6) relies on this property to replace matrix convolution with $O(N\log N)$ FFT scalar products.

3. **Vandermonde matrices (ULA manifold and multi-source identifiability)**: Under our §0.2.2 positive-phase convention, the steering matrix of an $M$-mic ULA for $K$ far-field sources has entries $A_{mk} = z_k^{m-1}$ ($m = 1, \ldots, M$, $z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}$)—a complex Vandermonde matrix. To evaluate the square $M = K$ determinant $D_K(z_1, \ldots, z_K)$:

    - View $D_K$ as a degree-$(K-1)$ polynomial in $z_K$. Whenever $z_K = z_i$ ($i < K$), two columns match and the determinant vanishes, so $D_K$ contains every linear factor $\prod_{i=1}^{K-1}(z_K - z_i)$.
    - Expanding along column $K$ shows the leading coefficient of $z_K^{K-1}$ is the $(K-1)\times(K-1)$ minor $D_{K-1}(z_1, \ldots, z_{K-1})$, so $D_K = D_{K-1}\prod_{i=1}^{K-1}(z_K - z_i)$. Inducting from $D_2 = z_2 - z_1$ produces the product formula:

$$\begin{aligned}
\mathbf F\mathbf C\mathbf F^H &= \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr),\\
&\det\!\begin{bmatrix}
1 & 1 & \cdots & 1\\
z_1 & z_2 & \cdots & z_K\\
\vdots & \vdots & \ddots & \vdots\\
z_1^{K-1} & z_2^{K-1} & \cdots & z_K^{K-1}
\end{bmatrix}\\
&\quad = \prod_{1 \le i < j \le K} (z_j - z_i).
\end{aligned}\tag{0-25}$$

Equation (0-25) gives the conditions for full column rank of the ULA steering matrix. The source count must satisfy $K\le M$, and the spatial phase nodes $z_1,\ldots,z_K$ must be pairwise distinct. Different directions can give the same node. At $d=\lambda/2$, for example, the $+90^\circ$ and $-90^\circ$ endfire directions both give $-1$. MUSIC and ESPRIT in Chapter 4 also require $K<M$. MUSIC needs at least one noise-subspace dimension, and ESPRIT needs at least $K$ rows in each shifted subarray to retain all signal dimensions.

![Figure 85 Column-space orthogonal projection, singular-value spectrum, Tikhonov diagonal loading, and Woodbury rank-one update](../figures_en/fig85_subspace_projection_svd.png)

Figure 85 visualizes `E00-06`–`E00-08` as an independent numerical parameter set cross-checking the four linear-algebra mechanisms of §0.3.1–§0.3.4:

- **Panel (a) Column-space projection and left-nullspace split**: In a length-preserving 2D orthogonal cross-section of `E00-06` ($\|\vec b\|_2^2 = 2.000$), $\vec b$ splits uniquely into column-space approximation $\vec b_\parallel = \mathbf P_{\mathcal R(\mathbf A)}\vec b$ (green arrow, $\|\vec b_\parallel\|_2^2 = 1.333$) and perpendicular residual $\vec b_\perp$ (red arrow, $\|\vec b_\perp\|_2^2 = 0.667$), satisfying the complex Pythagorean theorem.
- **Panel (b) Tikhonov spectral shrinkage factor**: Plotting $w(\sigma) = \sigma^2/(\sigma^2+\varepsilon)$ vs. log singular value $\sigma$ at $\varepsilon = 0.1$ (orange dash-dot), the strong mode $\sigma_1 = 10$ retains $0.999$ while the weak mode $\sigma_2 = 0.01$ is damped to roughly $10^{-3}$, blocking noise blow-up.
- **Panel (c) Perturbation amplification vs. shrinkage bias**: For fixed perturbation $\Delta\vec y = 0.10\vec u_2$, raising $\varepsilon$ from $10^{-6}$ to $10^2$ lowers noise amplification (red dashed) while gradually raising shrinkage bias (blue dash-dot), creating a distinct total-error valley (black solid) at $\varepsilon^\star \approx 0.3169$.
- **Panel (d) Woodbury rank-one interferer suppression depth ($\sigma_n^2 = 1$)**: The analytic curve $-20\log_{10}(1+\mathrm{INR})$ (blue) coincides with direct matrix-inversion samples (red dots); the green diamond marks `E00-08` at $\mathrm{INR} = 6$ ($7.78\ \mathrm{dB}$), yielding $1/7$ ($-16.90\ \mathrm{dB}$) attenuation.

<a name="sec-0-3-6"></a>

#### 0.3.6 Rayleigh Quotient and Generalized Eigenvalue Decomposition (GEV)

**Hermitian Rayleigh Quotient Extrema and Principal-Axis Bounds**

In principal component analysis and spatial power maximization, we ask: as a nonzero complex weight vector $\vec w \in \mathbb{C}^M \setminus \{\vec 0\}$ sweeps across all directions, what are the maximum and minimum values of the **Rayleigh quotient** $R(\mathbf H, \vec w) = \frac{\vec w^H\mathbf H\vec w}{\vec w^H\vec w}$? Here $\mathbf H = \mathbf H^H$ has descending real eigenvalues $\lambda_1 \ge \lambda_2 \ge \cdots \ge \lambda_M$.

First note **scale invariance**: multiplying $\vec w$ by any nonzero complex scalar $\alpha$ scales numerator and denominator equally by $\lvert\alpha\rvert^2$, so $R(\mathbf H, \alpha\vec w) = R(\mathbf H, \vec w)$. The quotient depends only on direction, so optimizing over $\mathbb{C}^M \setminus \{\vec 0\}$ is identical to optimizing on the unit sphere $\|\vec w\|_2 = 1$.

The geometric intuition is direct: Hermitian $\mathbf H$ defines $M$ orthogonal principal axes $\vec u_1, \ldots, \vec u_M$ whose energy gains are $\lambda_1, \ldots, \lambda_M$. Decomposing any vector $\vec w$ onto those axes turns the Rayleigh quotient into a weighted average of the eigenvalues, which can never exceed $\lambda_1$ or fall below $\lambda_M$.

Test three directions on the $2\times 2$ matrix $\mathbf H = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$ from §0.2.5 ($\lambda_1 = 3, \lambda_2 = 1$): $\vec w_a = [1, 0]^\top$ gives $R = 2/1 = 2$; the principal eigenvector $\vec w_b = [1, 1]^\top$ gives $R = 6/2 = 3 = \lambda_1$; and the minor eigenvector $\vec w_c = [1, -1]^\top$ gives $R = 2/2 = 1 = \lambda_2$.

Write out the full derivation: substitute the spectral decomposition $\mathbf H = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$ from Eq. (0-19) and rotate coordinates to $\vec z = \mathbf U^H\vec w$. Because $\mathbf U$ is unitary, $\vec z^H\vec z = \vec w^H\mathbf U\mathbf U^H\vec w = \|\vec w\|_2^2 > 0$. Defining non-negative weights $p_m = \lvert z_m\rvert^2 / \|\vec z\|_2^2 \ge 0$ ($\sum_{m=1}^M p_m = 1$) gives:

$$\begin{aligned}
R(\mathbf H, \vec w) &= \frac{\vec w^H\mathbf U\boldsymbol{\Lambda}\mathbf U^H\vec w}{\vec w^H\vec w}
= \frac{\vec z^H\boldsymbol{\Lambda}\vec z}{\vec z^H\vec z}\\
&= \sum_{m=1}^M \lambda_m\,\frac{\lvert z_m\rvert^2}{\|\vec z\|_2^2}
\in \bigl[\lambda_M,\ \lambda_1\bigr],\\
\lambda_k(\mathbf H) &= \max_{\dim\mathcal V = k}\ \min_{\vec w \in \mathcal V \setminus \{\vec 0\}} R(\mathbf H, \vec w),\\
\max_{\mathbf W^H\mathbf W = \mathbf I_K} \operatorname{tr}(\mathbf W^H\mathbf H\mathbf W) &= \sum_{k=1}^K \lambda_k.
\end{aligned}\tag{0-26}$$

The first line of Eq. (0-26) is the primary takeaway for a first pass: the Rayleigh quotient stays trapped strictly inside $[\lambda_{\min}, \lambda_{\max}]$, attaining the extremes if and only if $\vec w$ lies in the corresponding eigenspace.

> **Optional Note (Higher-Dimensional Subspace Extensions)**: The last two lines of Eq. (0-26) support multi-source subspace and distributed-compression proofs on demand. The second line (Courant–Fischer min–max principle) states that the weakest direction inside any $k$-dimensional subspace cannot exceed $\lambda_k$, reaching $\lambda_k$ for the top-$k$ eigenspace; the third line (Ky Fan's trace theorem) states that $K$ orthonormal beams capture at most $\sum_{k=1}^K \lambda_k$ total power.

**Generalized Rayleigh Quotient, Generalized Eigenvalue Problem (GEV), and Whitening Congruence Diagonalization**

Real room background noise is typically correlated across microphones ($\mathbf R_{nn} \neq \sigma^2\mathbf I_M$). Maximizing narrowband output signal-to-interference-plus-noise ratio (Max-SNR / GEV beamforming, [Chapter 5 §5.9](05_beamforming.md#sec-5-9) and [Chapter 13 §13.12](13_distributed-enhancement.md#sec-13-12)) then becomes maximizing the **generalized Rayleigh quotient** $\frac{\vec w^H\mathbf R_{ss}\vec w}{\vec w^H\mathbf R_{nn}\vec w}$, with target covariance $\mathbf R_{ss} \succeq \mathbf 0$ and noise covariance $\mathbf R_{nn} \succ \mathbf 0$.

Geometrically, correlated noise squashes the unit-noise sphere into a tilted ellipsoid, making raw direction comparisons unfair. A single coordinate stretch (**pre-whitening**) reshapes the noise ellipsoid back into a unit sphere, reducing the generalized quotient straight back to the ordinary standard Rayleigh quotient above!

Why does pre-whitening the data as $\tilde{\vec x} = \mathbf L^{-1}\vec x$ require transforming the weight vector contravariantly as $\tilde{\vec w} = \mathbf L^H\vec w$? Inserting $\mathbf L\mathbf L^{-1} = \mathbf I_M$ inside the invariant scalar output $y = \vec w^H\vec x$ shows this **data–weight whitening duality** immediately:

$$\begin{aligned}
y &= \vec w^H\vec x = \vec w^H\mathbf L\mathbf L^{-1}\vec x\\
&= \bigl(\mathbf L^H\vec w\bigr)^H\bigl(\mathbf L^{-1}\vec x\bigr)
= \tilde{\vec w}^H\tilde{\vec x}.
\end{aligned}$$

Inverting gives $\vec w = \mathbf L^{-H}\tilde{\vec w}$, where $\mathbf L^{-H} \triangleq (\mathbf L^H)^{-1}$ satisfies $(\mathbf L^{-H})^H = \bigl((\mathbf L^H)^H\bigr)^{-1} = \mathbf L^{-1}$ because inversion and conjugate transposition commute.

Numerically, avoid feeding the non-Hermitian product $\mathbf R_{nn}^{-1}\mathbf R_{ss}$ to a general non-symmetric eigensolver (round-off can produce spurious imaginary parts). Instead, Cholesky-factor $\mathbf R_{nn} = \mathbf L\mathbf L^H$ (§0.3.2) and apply the whitening change of variables above:

$$\begin{aligned}
\vec w^H\mathbf R_{ss}\vec w
&= \bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)^H\mathbf R_{ss}\bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)\\
&= \tilde{\vec w}^H\bigl(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\bigr)\tilde{\vec w}
= \tilde{\vec w}^H\tilde{\mathbf R}_{ss}\tilde{\vec w},\\
\vec w^H\mathbf R_{nn}\vec w
&= \bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)^H\mathbf L\mathbf L^H\bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)\\
&= \tilde{\vec w}^H\bigl(\mathbf L^{-1}\mathbf L\mathbf L^H\mathbf L^{-H}\bigr)\tilde{\vec w}
= \tilde{\vec w}^H\tilde{\vec w},\\
&\frac{\vec w^H\mathbf R_{ss}\vec w}{\vec w^H\mathbf R_{nn}\vec w}\\
&\quad = \frac{\tilde{\vec w}^H\,\tilde{\mathbf R}_{ss}\,\tilde{\vec w}}{\tilde{\vec w}^H\tilde{\vec w}},\\
\tilde{\mathbf R}_{ss} &\triangleq \mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}.
\end{aligned}\tag{0-27}$$

Check symmetry and semidefiniteness of the whitened target matrix $\tilde{\mathbf R}_{ss}$. Taking the conjugate transpose gives:

$$\begin{aligned}
\tilde{\mathbf R}_{ss}^H
&= (\mathbf L^{-H})^H\mathbf R_{ss}^H(\mathbf L^{-1})^H\\
&= \mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}
= \tilde{\mathbf R}_{ss},
\end{aligned}$$

and $\vec z^H\tilde{\mathbf R}_{ss}\vec z = (\mathbf L^{-H}\vec z)^H\mathbf R_{ss}(\mathbf L^{-H}\vec z) \ge 0$ for every $\vec z \in \mathbb{C}^M$. Thus $\tilde{\mathbf R}_{ss}$ is strictly Hermitian positive semidefinite and ready for a standard Hermitian eigensolver.

Diagonalize $\tilde{\mathbf R}_{ss} = \mathbf Q\boldsymbol{\Lambda}_{\mathrm{GEV}}\mathbf Q^H$ with unitary $\mathbf Q = [\vec q_1, \ldots, \vec q_M]$, so $\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\vec q_m = \lambda_m^{\mathrm{GEV}}\vec q_m$. Transforming back via $\vec\phi_m = \mathbf L^{-H}\vec q_m$ ($\vec q_m = \mathbf L^H\vec\phi_m$) and left-multiplying by $\mathbf L$ gives the generalized eigenproblem $\mathbf R_{ss}\vec\phi_m = \lambda_m^{\mathrm{GEV}}\mathbf R_{nn}\vec\phi_m$. Collecting $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$ achieves **simultaneous congruence diagonalization**:

$$\begin{aligned}
\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} &= \mathbf Q^H\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H}\mathbf Q = \mathbf I_M,\\
\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} &= \mathbf Q^H\tilde{\mathbf R}_{ss}\mathbf Q = \boldsymbol{\Lambda}_{\mathrm{GEV}}\\
&= \operatorname{diag}\!\bigl(\lambda_1^{\mathrm{GEV}}, \ldots, \lambda_M^{\mathrm{GEV}}\bigr).
\end{aligned}\tag{0-28}$$

Distinguish a **congruence transform** $\boldsymbol{\Phi}^H\mathbf R\boldsymbol{\Phi}$ from a **similarity transform** $\mathbf S^{-1}\mathbf R\mathbf S$: similarity preserves individual eigenvalues but destroys Hermitian symmetry whenever $\mathbf S$ is non-unitary, whereas congruence rescales individual eigenvalues yet always preserves Hermitian symmetry and semidefiniteness—allowing two covariances to be diagonalized simultaneously.

For a rank-one point target $\mathbf R_{ss} = \phi_s\vec a\vec a^H$, denote $\vec v = \mathbf L^{-1}\vec a$ so $\tilde{\mathbf R}_{ss} = \phi_s\vec v\vec v^H$. Direct multiplication verifies $\tilde{\mathbf R}_{ss}\vec v = \phi_s\vec v(\vec v^H\vec v) = (\phi_s\|\vec v\|_2^2)\vec v$ (while any $\vec z \perp \vec v$ obeys $\tilde{\mathbf R}_{ss}\vec z = \vec 0$), and $\|\vec v\|_2^2 = \vec a^H\mathbf L^{-H}\mathbf L^{-1}\vec a = \vec a^H(\mathbf L\mathbf L^H)^{-1}\vec a = \vec a^H\mathbf R_{nn}^{-1}\vec a$. Hence $\tilde{\mathbf R}_{ss}$ has a single nonzero eigenvalue $\lambda_{\max}^{\mathrm{GEV}} = \phi_s\|\mathbf L^{-1}\vec a\|_2^2 = \phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a$ with eigenvector $\vec q_1 \propto \mathbf L^{-1}\vec a$, mapping back to $\vec w_{\mathrm{GEV}} \propto \mathbf L^{-H}(\mathbf L^{-1}\vec a) = \mathbf R_{nn}^{-1}\vec a$.

Now derive the practical **speech-leakage eigenvalue compression law**. If estimated noise covariance absorbs $\epsilon > 0$ times the target speech ($\tilde{\mathbf R}_{nn} = \mathbf R_{nn} + \epsilon\mathbf R_{ss}$), substituting into the generalized eigenproblem and collecting $\mathbf R_{ss}\vec w$ terms gives:

$$\begin{aligned}
\mathbf R_{ss}\vec w &= \tilde\lambda(\mathbf R_{nn} + \epsilon\mathbf R_{ss})\vec w\\
\Longrightarrow\quad
(1 - \epsilon\tilde\lambda)\mathbf R_{ss}\vec w &= \tilde\lambda\mathbf R_{nn}\vec w\\
\Longrightarrow\quad
\mathbf R_{ss}\vec w &= \frac{\tilde\lambda}{1 - \epsilon\tilde\lambda}\mathbf R_{nn}\vec w.
\end{aligned}$$

Comparing with the leak-free equation gives $\frac{\tilde\lambda}{1 - \epsilon\tilde\lambda} = \lambda^{\mathrm{GEV}}$, hence $\tilde\lambda = \frac{\lambda^{\mathrm{GEV}}}{1 + \epsilon\lambda^{\mathrm{GEV}}}$. Although pure speech leakage leaves the eigenvector direction intact, it caps the generalized eigenvalue below $1/\epsilon$, artificially depressing post-filters that read $\lambda^{\mathrm{GEV}}$ (such as GEV-BAN or Wiener post-filters).

**Worked Anchor 0-4 (Near/Far Air-Conditioner Scenario: Integer Cholesky Whitening and Asymmetric Colored-Noise GEV Gain; `E00-09` uses symmetric noise).**

Picture two table microphones where mic 2 sits closer to an air-conditioner vent (noise power $5$ vs. $4$ at mic 1), while both pick up the same hum (cross-covariance $2$). This produces the asymmetric colored-noise matrix $\mathbf R_{nn}$ ($\det = 16$) below, paired with target steering vector $\vec a = [2, \mathrm{j}2]^\top$ ($\mathbf R_{ss} = \vec a\vec a^H$, $\|\vec a\|_2^2 = 8$). Combining $\mathbf R_{nn}^{-1}$ with the exact integer Cholesky factor $\mathbf L$ from §0.3.2 gives the whitened steering vector:

$$\begin{aligned}
\mathbf R_{nn} &= \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix},\qquad
\mathbf R_{nn}^{-1} = \frac{1}{16}\begin{bmatrix}5 & -2\\ -2 & 4\end{bmatrix},\\
\mathbf L &= \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix},\qquad
\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix},\\
\mathbf L^{-1}\vec a &= \begin{bmatrix}1\\ -0.5 + \mathrm{j}\end{bmatrix}.
\end{aligned}$$

Comparing unwhitened matched filtering ($\vec w = \vec a$) against GEV:

$$\begin{aligned}
\mathrm{SINR}_{\mathrm{MF}}
&= \frac{\|\vec a\|_2^4}{\vec a^H\mathbf R_{nn}\vec a}\\
&= \frac{64}{4(4) + 2(2)(-\mathrm{j}2) + 2(2)(\mathrm{j}2) + 5(4)}\\
&= \frac{64}{36} = \frac{16}{9} \approx 1.7778\quad(+2.50\ \mathrm{dB}),\\
\lambda_{\max}^{\mathrm{GEV}}
&= \|\mathbf L^{-1}\vec a\|_2^2 = 1^2 + (-0.5)^2 + 1^2\\
&= \frac{9}{4} = 2.2500\quad(+3.52\ \mathrm{dB}),\\
\vec w_{\mathrm{GEV}} &\propto \mathbf R_{nn}^{-1}\vec a
= \frac{1}{16}\begin{bmatrix}5 & -2\\ -2 & 4\end{bmatrix}\begin{bmatrix}2\\ \mathrm{j}2\end{bmatrix}\\
&= \frac{1}{8}\begin{bmatrix}5 - \mathrm{j}2\\ -2 + \mathrm{j}4\end{bmatrix}.
\end{aligned}$$

Under asymmetric colored noise, $\mathbf R_{nn}^{-1}$ jointly adjusts both channel amplitude ratio ($\sqrt{29} : \sqrt{20}$) and relative phase, gaining an extra $+1.02\ \mathrm{dB}$ of SINR without adding a microphone (when noise diagonals are equal as in `E00-09`, optimal weights equalize magnitude and tune only phase). Watch the practical boundary: when speech leakage coincides with steering-vector mismatch, a fixed distortionless constraint causes target self-cancellation ([Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1)).

![Figure 86 Hermitian Rayleigh quotient trajectory, generalized-eigenvalue joint diagonalization, and Khatri–Rao virtual aperture expansion](../figures_en/fig86_hermitian_rayleigh_gev.png)

Figure 86 visualizes `E00-09` and `E00-10`, cross-checking the Rayleigh quotient and GEV whitening of this section alongside the coarray virtual aperture of [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3):

- **Panel (a) Standard Hermitian Rayleigh quotient**: For the symmetric $2\times 2$ noise covariance $\mathbf R_{nn}$ in `E00-09` (diagonal $2$, off-diagonal $1$), the quotient $2 + \sin(2\psi)$ along real unit vectors $\vec w(\psi) = [\cos\psi, \sin\psi]^\top$ remains bounded strictly between $\lambda_{\min} = 1.0$ ($\psi = -45^\circ$) and $\lambda_{\max} = 3.0$ ($\psi = +45^\circ$).
- **Panel (b) Generalized Rayleigh quotient vs. unwhitened matched filter**: Under correlated noise, the unwhitened matched filter (blue dot at $\phi = 90^\circ$) achieves $\mathrm{SINR} = 1.00$, whereas the GEV optimum (red star at $\phi^\star \approx 143.1^\circ$) hits the global ceiling $\lambda_{\max} = 4/3 \approx 1.333$.
- **Panel (c) Whitening congruence transform (2D real-weight slice)**: The unit-noise ellipse $\vec w^\top\mathbf R_{nn}\vec w = 1$ (solid orange) squeezes to semi-axis $1/\sqrt{3}\approx 0.58$ along the positively correlated $+45^\circ$ direction while keeping $1.00$ along $-45^\circ$; Cholesky substitution $\tilde{\vec w} = \mathbf L^\top\vec w$ restores it to the unit circle (dashed blue).
- **Panel (d) Khatri–Rao difference-coarray virtual aperture**: With $3$ microphones, the sparse array $\{0, 1, 3\}d$ (blue bars) covers all $7$ lags from $-3d$ to $+3d$ with zero holes, whereas the ULA $\{0, 1, 2\}d$ (orange bars) spends redundancy on repeated $\pm 1d$ lags and reaches only $5$ lags (see [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) for the full Khatri–Rao derivation).

> **Gate 2A Station Check-In**: With projection, whitening, SVD, Woodbury, and eigendecompositions in hand, you have all matrix tools required for [Chapter 4 (DOA Estimation)](04_doa-estimation.md). Try GCC-PHAT, MUSIC, and ESPRIT in Chapter 4 first, then return to [§0.4 Gate 2B](#sec-0-4) before beamforming and AEC.

---

<a name="sec-0-4"></a>

### 0.4 Gate 2B: Complex Calculus, Constrained Beamforming, and Nonlinear Least Squares (Unlocks Chapters 5–6)

> **Gate 2B Station Guide**: This station bridges ordinary multivariable derivatives to complex gradients, MVDR/LCMV constrained beamforming, and nonlinear least squares. Finishing these three subsections unlocks [Chapter 5 (Beamforming)](05_beamforming.md) and [Chapter 6 (AEC)](06_aec.md).

<a name="sec-0-4-1"></a>

#### 0.4.1 Complex Wirtinger Calculus and Steepest Descent

When adjusting complex beamformer weights $\vec w = \vec w_{\mathrm{R}} + \mathrm{j}\vec w_{\mathrm{I}} \in \mathbb{C}^M$ to minimize real output power $J(\vec w) = \vec w^H\mathbf R\vec w \in \mathbb{R}$, first-year multivariable calculus is already enough to get started.

Test the simplest scalar parabolic bowl $J(w) = \lvert w\rvert^2 = w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2$. Treating $w_{\mathrm{R}}$ and $w_{\mathrm{I}}$ as two ordinary real coordinates, $J$ is a smooth bowl opening upward with its bottom at $(0, 0)$. At the point $w_0 = \mathrm{j}$—coordinates $(0, 1)$—ordinary real partial derivatives give the uphill gradient:

$$\left(\frac{\partial J}{\partial w_{\mathrm{R}}},\ \frac{\partial J}{\partial w_{\mathrm{I}}}\right) = (2w_{\mathrm{R}},\ 2w_{\mathrm{I}})\Big|_{(0,1)} = (0,\ 2).$$

Stepping opposite to $(0, 2)$ moves smoothly toward the minimum $(0, 0)$.

Splitting one scalar into two real numbers is effortless, yet splitting an $M$-microphone complex weight vector inflates compact $M\times M$ complex covariance matrices into awkward $2M\times 2M$ real block matrices.

To keep the exact geometry of real partial derivatives while staying in $M\times M$ complex form, pack the two real partials back into one complex number—with the $\frac{1}{2}$ factor neatly canceling the $2$ from squaring:

$$\frac{\partial J}{\partial w^*} \triangleq \frac{1}{2}\left(\frac{\partial J}{\partial w_{\mathrm{R}}} + \mathrm{j}\frac{\partial J}{\partial w_{\mathrm{I}}}\right).$$

On our bowl $J(w) = w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2$, this produces $\frac{1}{2}(2w_{\mathrm{R}} + \mathrm{j}\,2w_{\mathrm{I}}) = w$, which equals $+\mathrm{j}$ at $w_0 = \mathrm{j}$ (pointing uphill, so $-\mathrm{j}$ points straight to the origin).

Even better, holding $w$ fixed in $J(w) = w^* w$ and differentiating only with respect to $w^*$ gives the exact same answer $w$. This defines **Wirtinger calculus** ($\mathbb{CR}$-calculus; Wirtinger 1927; Brandwood 1983), treating $(\vec w, \vec w^*)$ as **formally independent variables**:

$$\begin{aligned}
\frac{\partial}{\partial\vec w}
&\triangleq \frac{1}{2}\left(\frac{\partial}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial}{\partial\vec w_{\mathrm{I}}}\right),\\
\frac{\partial}{\partial\vec w^*}
&\triangleq \frac{1}{2}\left(\frac{\partial}{\partial\vec w_{\mathrm{R}}} + \mathrm{j}\frac{\partial}{\partial\vec w_{\mathrm{I}}}\right).
\end{aligned}\tag{0-29}$$

Verify this algebraic independence on a single complex scalar $w = w_{\mathrm{R}} + \mathrm{j}w_{\mathrm{I}}$ (with $w^* = w_{\mathrm{R}} - \mathrm{j}w_{\mathrm{I}}$):

$$\begin{aligned}
\frac{\partial w}{\partial w} &= \frac{1}{2}\bigl(1 - \mathrm{j}(\mathrm{j})\bigr) = 1,\\
\frac{\partial w}{\partial w^*} &= \frac{1}{2}\bigl(1 + \mathrm{j}(\mathrm{j})\bigr) = 0,\\
\frac{\partial w^*}{\partial w^*} &= \frac{1}{2}\bigl(1 + \mathrm{j}(-\mathrm{j})\bigr) = 1,\\
\frac{\partial w^*}{\partial w} &= \frac{1}{2}\bigl(1 - \mathrm{j}(-\mathrm{j})\bigr) = 0.
\end{aligned}$$

Why does the product rule still hold for $\partial/\partial w^*$? Because $\partial/\partial w^*$ is simply a linear combination of the ordinary real partials $\partial/\partial w_{\mathrm{R}}$ and $\partial/\partial w_{\mathrm{I}}$, each obeying Leibniz's rule, so $\frac{\partial(fg)}{\partial w^*} = \frac{\partial f}{\partial w^*}g + f\frac{\partial g}{\partial w^*}$ follows automatically.

**Why does the conjugate derivative of a real quadratic form have no factor of $2$?** Check the 1D quadratic $J(w) = r\lvert w\rvert^2 = r(w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2)$ ($r \in \mathbb{R}$): real partials give $\partial J/\partial w_{\mathrm{R}} = 2r w_{\mathrm{R}}$ and $\partial J/\partial w_{\mathrm{I}} = 2r w_{\mathrm{I}}$, and substituting into Eq. (0-29) cancels the $2$ against $\frac{1}{2}$ to yield $\frac{\partial J}{\partial w^*} = r w$.

Treating $w$ and $w^*$ as independent variables gives the same answer directly: $r\cdot 1\cdot w + r w^*\cdot 0 = r w$. Brandwood (1983), Eqs. (6) and (13), retains $\frac{1}{2}$ in the complex gradient definition. Another convention defines the gradient as twice the conjugate partial derivative. Account for the factor of two when comparing step sizes. Both conventions give the same stationary points.

Extending the scalar rules entrywise to $\vec w \in \mathbb{C}^M$: $\vec a^H\vec w = \sum_m a_m^* w_m$ contains no $w_m^*$, so its conjugate derivative is zero; $\vec w^H\vec a = \sum_m w_m^* a_m$ differentiates to $a_m$; and the Hermitian form $\vec w^H\mathbf R\vec w = \sum_{m,i} w_m^* R_{mi} w_i$ treats $w_i$ as constant when differentiating with respect to $w_m^*$, leaving row product $\sum_i R_{mi} w_i = [\mathbf R\vec w]_m$. Writing $\nabla_{\vec w^*} \equiv \frac{\partial}{\partial\vec w^*}$ summarizes the **three vector Wirtinger identities** used throughout the book:

$$\begin{aligned}
\nabla_{\vec w^*}\bigl(\vec a^H\vec w\bigr) &= \vec 0,\qquad
\nabla_{\vec w^*}\bigl(\vec w^H\vec a\bigr) = \vec a,\\
\nabla_{\vec w^*}\bigl(\vec w^H\mathbf R\vec w\bigr) &= \mathbf R\vec w\qquad(\mathbf R = \mathbf R^H).
\end{aligned}\tag{0-30}$$

**Why does steepest descent point along $-\nabla_{\vec w^*}J$, whereas $-\nabla_{\vec w}J$ climbs uphill along the imaginary axis?** Write the first-order total differential of real $J(\vec w)$ under perturbation $\delta\vec w = \delta\vec w_{\mathrm{R}} + \mathrm{j}\delta\vec w_{\mathrm{I}}$. Because $J$ is real-valued, both real partials $\frac{\partial J}{\partial\vec w_{\mathrm{R}}}$ and $\frac{\partial J}{\partial\vec w_{\mathrm{I}}}$ are purely real vectors, so taking the conjugate transpose of $\nabla_{\vec w^*}J = \frac{1}{2}\bigl(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} + \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\bigr)$ simply flips $+\mathrm{j}$ to $-\mathrm{j}$ and transposes it, giving $(\nabla_{\vec w^*}J)^H = \frac{1}{2}\bigl(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\bigr)^\top$. Using $\operatorname{Re}\{(a - \mathrm{j}b)(c + \mathrm{j}d)\} = ac + bd$, pack both real gradients back into one complex inner product:

$$\begin{aligned}
\mathrm{d}J &= \left(\frac{\partial J}{\partial\vec w_{\mathrm{R}}}\right)^\top\delta\vec w_{\mathrm{R}}
+ \left(\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\right)^\top\delta\vec w_{\mathrm{I}}\\
&= 2\operatorname{Re}\Biggl\{\frac{1}{2}\left(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\right)^\top\\
&\qquad\qquad\cdot\bigl(\delta\vec w_{\mathrm{R}} + \mathrm{j}\delta\vec w_{\mathrm{I}}\bigr)\Biggr\}\\
&= 2\operatorname{Re}\Bigl\{\bigl(\nabla_{\vec w^*}J\bigr)^H\delta\vec w\Bigr\}.
\end{aligned}\tag{0-31}$$

By Cauchy–Schwarz (Eq. (0-18)), at fixed step norm $\|\delta\vec w\|_2$ choosing $\delta\vec w = -\mu\,\nabla_{\vec w^*}J$ ($\mu > 0$) produces the steepest decrease $\mathrm{d}J = -2\mu\|\nabla_{\vec w^*}J\|_2^2 \le 0$, and unconstrained stationarity equals $\nabla_{\vec w^*}J = \vec 0$.

Test the wrong-sign hazard on $J(w) = \lvert w\rvert^2$ at the imaginary point $w_0 = \mathrm{j}$: the conjugate gradient $\nabla_{w^*}J = w_0 = +\mathrm{j}$ steps to $w_0 - \mu\nabla_{w^*}J = (1 - \mu)\mathrm{j}$ toward the origin. By contrast, mistakenly using $\nabla_w J = w_0^* = -\mathrm{j}$ steps to $w_0 - \mu\nabla_w J = (1 + \mu)\mathrm{j}$, climbing uphill and diverging along the imaginary axis (shown in Figure 120a below; this is also why complex LMS in [Chapter 6 §6.1](06_aec.md#sec-6-1) conjugates the error).

> **Optional Note (Contrast with Classical Holomorphic Functions)**: Readers who have studied complex analysis may recall the Cauchy–Riemann equations ($\partial u/\partial w_{\mathrm{R}} = \partial v/\partial w_{\mathrm{I}}$ and $\partial u/\partial w_{\mathrm{I}} = -\partial v/\partial w_{\mathrm{R}}$, equivalent to $\partial f/\partial w^* \equiv 0$). Because a real power cost $J(w)$ has zero imaginary part, non-constant objectives never satisfy Cauchy–Riemann; Wirtinger operators bypass holomorphicity by packaging smooth real partials in compact complex notation.

Matrix Wirtinger derivatives for demixing matrices and positive-definite covariances—including log-determinant gradients and the global minimum proof of Burg matrix divergence—are collected in [Appendix C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1).

<a name="sec-0-4-2"></a>

#### 0.4.2 Complex Lagrange Multipliers, MVDR/LCMV, and Frost Projection

The geometry of Lagrange multipliers is simple: if you must stay on a line or flat plane (the constraint manifold) while searching for the lowest valley point, then at the optimum the steepest-uphill direction (the objective gradient) must be **strictly perpendicular to the constraint plane**—otherwise nudging slightly along the plane would lower the cost further. Being perpendicular to the plane means the gradient is a linear combination of the constraint normal vectors.

Let $\mathbf R \in \mathbb{C}^{M\times M}$ be strictly positive definite, $\mathbf C \in \mathbb{C}^{M\times K}$ ($K \le M$) have full column rank, and $\vec f \in \mathbb{C}^K$ hold desired responses. We minimize $\vec w^H\mathbf R\vec w$ subject to $\mathbf C^H\vec w = \vec f$.

Why write the Lagrange term as the conjugate-symmetric sum $2\operatorname{Re}\{\vec\lambda^H\vec h\} = \vec\lambda^H\vec h + \vec h^H\vec\lambda$? Expanding one constraint $h = h_{\mathrm R} + \mathrm{j}h_{\mathrm I} = 0$ with multiplier $\lambda = \lambda_{\mathrm R} + \mathrm{j}\lambda_{\mathrm I}$ gives $2\operatorname{Re}\{\lambda^* h\} = 2\lambda_{\mathrm R}h_{\mathrm R} + 2\lambda_{\mathrm I}h_{\mathrm I}$, which keeps the Lagrangian real while imposing $2K$ real multipliers on both the real and imaginary parts of $\mathbf C^H\vec w - \vec f = \vec 0$:

$$\begin{aligned}
\mathcal L(\vec w, \vec\lambda)
&= \vec w^H\mathbf R\vec w + \vec\lambda^H(\mathbf C^H\vec w - \vec f)\\
&\quad + (\vec w^H\mathbf C - \vec f^H)\vec\lambda.
\end{aligned}\tag{0-32}$$

Applying Eq. (0-30) to set $\nabla_{\vec w^*}\mathcal L = \vec 0$ (the middle term has no $\vec w^*$, so its derivative vanishes):

$$\begin{aligned}
\nabla_{\vec w^*}\mathcal L &= \mathbf R\vec w + \mathbf C\vec\lambda = \vec 0
\;\Longrightarrow\; \vec w = -\mathbf R^{-1}\mathbf C\vec\lambda,\\
\mathbf C^H\vec w &= -\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)\vec\lambda = \vec f\\
&\Longrightarrow\quad \vec\lambda = -\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f.
\end{aligned}$$

Because $\mathbf R \succ \mathbf 0$ and $\mathbf C$ has full column rank, the $K\times K$ matrix $\mathbf C^H\mathbf R^{-1}\mathbf C \succ \mathbf 0$ is strictly invertible. Substituting $\vec\lambda$ back into $\vec w$ gives $\vec w_{\mathrm{LCMV}}$; plugging $\vec w_{\mathrm{LCMV}}$ into $\vec w_{\mathrm{LCMV}}^H\mathbf R\vec w_{\mathrm{LCMV}}$ and canceling $\mathbf R^{-1}\mathbf R = \mathbf I_M$ and $(\mathbf C^H\mathbf R^{-1}\mathbf C)(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1} = \mathbf I_K$ via Hermitian symmetry gives:

$$\begin{aligned}
P_{\min}^{\mathrm{LCMV}}
&= \vec w_{\mathrm{LCMV}}^H\mathbf R\vec w_{\mathrm{LCMV}}\\
&= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\mathbf C^H\mathbf R^{-1}\mathbf R\mathbf R^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f\\
&= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f.
\end{aligned}$$

Including the single-constraint case $K = 1$ ($\mathbf C = \vec a$, $f = 1$) yields the closed-form **LCMV** and **MVDR** beamformers and their minimum output powers:

$$\begin{aligned}
\vec w_{\mathrm{LCMV}} &= \mathbf R^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f,\\
P_{\min}^{\mathrm{LCMV}} &= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f,\\
\vec w_{\mathrm{MVDR}} &= \frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a},\\
P_{\min}^{\mathrm{MVDR}} &= \frac{1}{\vec a^H\mathbf R^{-1}\vec a}.
\end{aligned}\tag{0-33}$$

Confirm global uniqueness by completing the square: write any other feasible weight ($\mathbf C^H\vec w = \vec f$) as $\vec w = \vec w_* + \vec d$ with $\vec w_* = \vec w_{\mathrm{LCMV}}$, so $\mathbf C^H\vec d = \vec 0$. Since $\mathbf R\vec w_* = \mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$, the cross term vanishes:

$$\begin{aligned}
\vec d^H\mathbf R\vec w_*
&= (\mathbf C^H\vec d)^H(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f = 0\\
&\Longrightarrow\quad
\vec w^H\mathbf R\vec w = \vec w_*^H\mathbf R\vec w_* + \vec d^H\mathbf R\vec d.
\end{aligned}$$

Because $\mathbf R \succ \mathbf 0$, any nonzero $\vec d$ strictly increases cost, proving $\vec w_*$ is the unique global minimizer.

Watch one conjugation detail in Eq. (0-33): if you specify complex beamformer gains $\vec w^H\vec c_k = g_k$ with nonzero imaginary part, then because $(\mathbf C^H\vec w)_k = (\vec w^H\vec c_k)^*$, the constraint vector entry must store the conjugate $f_k = g_k^*$.

![Figure 120 Complex-plane Wirtinger steepest descent and MVDR/Frost constraint geometry](../figures_en/fig120_wirtinger_mvdr_frost_geometry.png)

When reading Figure 120, link the complex gradient of §0.4.1 on the left to the constrained beamforming geometry of this section on the right:

- **Panel (a) Wirtinger steepest descent vs. wrong mirrored direction**: The green arrow $-\nabla_{w^*}J$ always points straight downhill perpendicular to the level circles, whereas the red arrow $-\nabla_w J$ agrees only on the real axis and climbs uphill along the imaginary axis.
- **Panel (b) MVDR tangent optimum and Frost projected-gradient path**: The closed-form MVDR weight is where the smallest noise-covariance ellipse touches the distortionless hyperplane $\vec a^H\vec w = 1$; the Frost projected gradient derived below zigzags from the quiescent point toward that exact tangent point.

**Worked Anchor 0-5 (Step-by-Step MVDR and Two-Constraint Hard-Null LCMV; `E00-11` uses complex interference).**

In a 3-mic array with target steering $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$ and interferer $\vec a_{\mathrm{int}} = [1, -1, 1]^\top$ ($\vec a_{\mathrm{tar}}^H\vec a_{\mathrm{int}} = 1$, $\|\vec a_{\mathrm{int}}\|_2^2 = 3$), let $\mathbf R = \mathbf I_3 + \vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$. By Eq. (0-24), $\mathbf R^{-1} = \mathbf I_3 - \frac{1}{4}\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$:

- **(1) Single-constraint MVDR**: $\mathbf R^{-1}\vec a_{\mathrm{tar}} = \vec a_{\mathrm{tar}} - \frac{1}{4}\vec a_{\mathrm{int}} = \frac{1}{4}[3, 5, 3]^\top$ and $\vec a_{\mathrm{tar}}^H\mathbf R^{-1}\vec a_{\mathrm{tar}} = 3 - \frac{1}{4} = \frac{11}{4}$, so Eq. (0-33) gives:

    $$\begin{aligned}
    \vec w_{\mathrm{MVDR}} &= \frac{1}{11}\begin{bmatrix}3\\ 5\\ 3\end{bmatrix},\qquad
    P_{\min}^{\mathrm{MVDR}} = \frac{4}{11} \approx 0.363636,\\
    \vec w_{\mathrm{MVDR}}^H\vec a_{\mathrm{int}} &= \frac{3 - 5 + 3}{11} = \frac{1}{11} \neq 0.
    \end{aligned}$$

- **(2) Two-constraint hard-null LCMV**: Set $\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$ and $\vec f = [1, 0]^\top$. Using $\mathbf R^{-1}\vec a_{\mathrm{int}} = \frac{1}{4}\vec a_{\mathrm{int}}$ and the $2\times 2$ inverse (Eq. (0-17)):

    $$\begin{aligned}
    \mathbf R^{-1}\mathbf C &= \frac{1}{4}\begin{bmatrix}3 & 1\\ 5 & -1\\ 3 & 1\end{bmatrix},\\
    \mathbf C^H\mathbf R^{-1}\mathbf C &= \frac{1}{4}\begin{bmatrix}11 & 1\\ 1 & 3\end{bmatrix}
    \quad\left(\det = \frac{33 - 1}{16} = 2\right),\\
    \bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1} &= \frac{1}{8}\begin{bmatrix}3 & -1\\ -1 & 11\end{bmatrix},\\
    \bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f &= \frac{1}{8}\begin{bmatrix}3\\ -1\end{bmatrix},\\
    \vec w_{\mathrm{LCMV}} &= \frac{1}{32}\begin{bmatrix}3\cdot 3 - 1\cdot 1\\ 3\cdot 5 - 1(-1)\\ 3\cdot 3 - 1\cdot 1\end{bmatrix}\\
    &= \begin{bmatrix}1/4\\ 1/2\\ 1/4\end{bmatrix},\\
    P_{\min}^{\mathrm{LCMV}} &= \frac{3}{8} = 0.375000.
    \end{aligned}$$

Hard-null LCMV enforces exact $\vec w^H\vec a_{\mathrm{tar}} = 1$ and $\vec w^H\vec a_{\mathrm{int}} = 0$, but narrowing the feasible set raises total output power by $\frac{3}{8} - \frac{4}{11} = \frac{1}{88} \approx 0.0114$ over MVDR; MVDR converges to the hard null only as interferer power tends to infinity.

**Frost Projected Wirtinger Gradient Descent and Step-Size Bound** ([Chapter 5 §5.5](05_beamforming.md#sec-5-5) and Figure 87a)

Online adaptive LCMV avoids inverting the covariance matrix every frame through a "step downhill, then project back onto the constraint plane" loop: take a small step along the negative conjugate gradient to $\vec z = \vec w^{(t)} - \mu\,\mathbf R\vec w^{(t)}$, then find the closest feasible point $\Pi_{\mathcal H}(\vec z) = \arg\min_{\mathbf C^H\vec w = \vec f}\|\vec w - \vec z\|_2^2$.

**Deriving the orthogonal projection formula**: Set $\Delta\vec w = \vec w - \vec z$, turning the constraint into $\mathbf C^H\Delta\vec w = \vec f - \mathbf C^H\vec z$. Applying Eq. (0-33) with $\mathbf R = \mathbf I_M$ gives the minimum-norm shift $\Delta\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}(\vec f - \mathbf C^H\vec z)$, and adding $\vec z$ back yields:

$$\begin{aligned}
\Pi_{\mathcal H}(\vec z) &= \vec z + \mathbf C(\mathbf C^H\mathbf C)^{-1}(\vec f - \mathbf C^H\vec z)\\
&= \mathbf P_\perp\vec z + \vec w_{\mathrm q},
\end{aligned}$$

with quiescent solution $\vec w_{\mathrm{q}} = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ and orthogonal complement projector $\mathbf P_\perp = \mathbf I_M - \mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$, satisfying $\mathbf C^H\mathbf P_\perp = \mathbf 0$ and $\mathbf P_\perp\vec w_{\mathrm{q}} = \vec 0$. Substituting $\vec z = \vec w^{(t)} - \mu\mathbf R\vec w^{(t)}$ yields the **Frost projected-gradient recursion** and its step-size stability bound:

$$\begin{aligned}
\vec w^{(t+1)} &= \mathbf P_\perp\bigl(\vec w^{(t)} - \mu\,\mathbf R\vec w^{(t)}\bigr) + \vec w_{\mathrm{q}},\\
\vec e^{(t+1)} &\triangleq \vec w^{(t+1)} - \vec w_{\mathrm{LCMV}}\\
&= \bigl(\mathbf I_M - \mu\,\mathbf P_\perp\mathbf R\mathbf P_\perp\bigr)\vec e^{(t)},\\
0 &< \mu < \frac{2}{\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)}.
\end{aligned}\tag{0-34}$$

Here is the full convergence proof: because both $\vec w^{(t)}$ and $\vec w_{\mathrm{LCMV}}$ lie in the constraint plane, their error $\vec e^{(t)} = \vec w^{(t)} - \vec w_{\mathrm{LCMV}}$ obeys $\mathbf C^H\vec e^{(t)} = \vec 0$, so $\mathbf P_\perp\vec e^{(t)} = \vec e^{(t)}$.

First verify the fixed-point split: because $\vec w_{\mathrm{LCMV}}$ satisfies $\mathbf C^H\vec w_{\mathrm{LCMV}} = \vec f$, expanding the projector directly gives $\mathbf P_\perp\vec w_{\mathrm{LCMV}} + \vec w_{\mathrm{q}} = \vec w_{\mathrm{LCMV}} - \mathbf C(\mathbf C^H\mathbf C)^{-1}(\mathbf C^H\vec w_{\mathrm{LCMV}}) + \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f = \vec w_{\mathrm{LCMV}}$. At the optimum, Eq. (0-33) also shows $\mathbf R\vec w_{\mathrm{LCMV}} = \mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f \in \mathcal R(\mathbf C)$, so $\mathbf P_\perp\mathbf R\vec w_{\mathrm{LCMV}} = \vec 0$. Subtracting $\vec w_{\mathrm{LCMV}} = \mathbf P_\perp\vec w_{\mathrm{LCMV}} + \vec w_{\mathrm{q}}$ from the update yields:

$$\begin{aligned}
\vec e^{(t+1)} &= \mathbf P_\perp\vec e^{(t)} - \mu\,\mathbf P_\perp\mathbf R\vec w^{(t)}\\
&\quad + \mu\,\mathbf P_\perp\mathbf R\vec w_{\mathrm{LCMV}}\\
&= \vec e^{(t)} - \mu\,\mathbf P_\perp\mathbf R\vec e^{(t)}\\
&= \bigl(\mathbf I_M - \mu\,\mathbf P_\perp\mathbf R\mathbf P_\perp\bigr)\vec e^{(t)}.
\end{aligned}$$

Eigendecomposing the Hermitian positive-semidefinite operator $\mathbf H_\perp \triangleq \mathbf P_\perp\mathbf R\mathbf P_\perp = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$ and rotating coordinates via $\tilde{\vec e}^{(t)} = \mathbf U^H\vec e^{(t)}$ decouples the matrix recursion into $M$ independent scalar modes $\tilde e_i^{(t+1)} = (1 - \mu\lambda_i)\tilde e_i^{(t)}$, so $\tilde e_i^{(t)} = (1 - \mu\lambda_i)^t\tilde e_i^{(0)}$.

A natural question arises here: $\mathbf P_\perp\mathbf R\mathbf P_\perp$ has $K$ zero eigenvalues ($\lambda_i = 0$, where $1 - \mu\cdot 0 = 1$ never shrinks) along the constraint column space $\mathcal R(\mathbf C)$—why do those zero modes not stall convergence? Precisely because every error vector obeys $\mathbf C^H\vec e^{(t)} = \vec 0$, meaning $\vec e^{(t)} \perp \mathcal R(\mathbf C)$, so its component along all $K$ zero-eigenvalue directions is identically zero ($\tilde e_i^{(0)} = 0$) from start to finish. Convergence therefore depends strictly on the remaining $M - K$ positive eigenvalues in $\mathcal N(\mathbf C^H)$, where $\lvert 1 - \mu\lambda_i\rvert < 1$ yields the exact stability interval $0 < \mu < 2/\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)$. In the rank-one interferer case of Figure 87a, $\mathbf P_\perp\mathbf R\mathbf P_\perp$ has nonzero eigenvalues $\{1, 19/3\}$; starting from $\vec w^{(0)} = \vec w_{\mathrm{q}}$ places the initial error entirely along the $\lambda_{\max} = 19/3$ eigenvector, so $\mu^\star = 3/19 \approx 0.1579$ converges to the exact MVDR solution on the very first iteration.

Convex optimization, Jensen's inequality, Second-Order Cone Programming (SOCP), NNLS KKT conditions, MagLS alternating projections, $\ell_1$ soft-thresholding, and Semidefinite Programming (SDP) are collected in [Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3).

<a name="sec-0-4-3"></a>

#### 0.4.3 Gauss–Newton and Levenberg–Marquardt Iteration

In near-field geometric localization ([Chapter 4 §4.4](04_doa-estimation.md#sec-4-4)), the TDOA residual vector $\vec r(\vec p)$ depends nonlinearly on source coordinates $\vec p$, so $\min_{\vec p}\frac{1}{2}\|\vec r(\vec p)\|_2^2$ has no single-shot linear solution. The geometric strategy is plain: at the current point $\vec p^{(t)}$, replace the curved residual with its local tangent plane, solve a linear least-squares step, and add a damping term to stop the step from overshooting the local tangent region.

Linearizing $\vec r(\vec p^{(t)} + \Delta\vec p) \approx \vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p$ with Jacobian $[\mathbf J]_{mi} = \partial r_m / \partial p_i$ and adding damping $\frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2$ ($\lambda_{\mathrm{LM}} \ge 0$), form the quadratic model and differentiate with respect to $\Delta\vec p$:

$$\begin{aligned}
\tilde J(\Delta\vec p) &= \frac{1}{2}\bigl\|\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\bigr\|_2^2\\
&\quad + \frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2,\\
\nabla_{\Delta\vec p}\tilde J &= \mathbf J^{(t)\top}\bigl(\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\bigr) + \lambda_{\mathrm{LM}}\Delta\vec p = \vec 0.
\end{aligned}$$

Rearranging yields the **Gauss–Newton / Levenberg–Marquardt (LM)** update:

$$\begin{aligned}
&\Bigl(\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\mathbf J\bigl(\vec p^{(t)}\bigr) + \lambda_{\mathrm{LM}}\mathbf I\Bigr)\Delta\vec p^{(t)}\\
&\qquad = -\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\vec r\bigl(\vec p^{(t)}\bigr),\\
&\vec p^{(t+1)} = \vec p^{(t)} + \Delta\vec p^{(t)}.
\end{aligned}\tag{0-35}$$

Check both damping extremes: for large $\lambda_{\mathrm{LM}}$, $\mathbf J^\top\mathbf J$ is negligible and $\Delta\vec p^{(t)} \approx -\frac{1}{\lambda_{\mathrm{LM}}}\mathbf J^\top\vec r$ behaves as safe gradient descent; near a small-residual minimum, shrinking $\lambda_{\mathrm{LM}} \to 0$ recovers pure Gauss–Newton with fast near-quadratic local convergence.

Check a minimal 1D example: solve $\sqrt{2} \approx 1.4142$ via $r(p) = p^2 - 2$ starting from $p^{(0)} = 1$, where $r(1) = -1$ and Jacobian $J(1) = 2p^{(0)} = 2$. Plugging into Eq. (0-35), pure Gauss–Newton ($\lambda_{\mathrm{LM}} = 0$) steps by $\Delta p = -\frac{2(-1)}{4} = +0.5$ to $p^{(1)} = 1.5$, whereas damped LM ($\lambda_{\mathrm{LM}} = 1$) takes the safer step $\Delta p = -\frac{2(-1)}{4 + 1} = +0.4$ to $p^{(1)} = 1.4$, closer to the root.

![Figure 132 Gauss–Newton linearization step and Levenberg–Marquardt damped trust region](../figures_en/fig132_gauss_newton_lm_step.png)

Read Figure 132 by comparing the local tangent approximation with the damped step path:

- **Pure Gauss–Newton step ($\lambda_{\mathrm{LM}} = 0$)**: Trusting the local tangent plane completely can overshoot where the residual curves sharply or becomes ill-conditioned.
- **LM damped trust-region trajectory ($\lambda_{\mathrm{LM}} > 0$)**: Increasing $\lambda_{\mathrm{LM}}$ shortens the step and smoothly rotates it toward steepest descent, letting solvers stay safe far from the minimum and accelerate near the valley floor.

Majorization–Minimization (MM) and Iteratively Reweighted Least Squares (IRLS) for smoothed $\ell_1$ and time-varying variance objectives are collected in [Appendix C §18.4.4](18_appendix-advanced-math.md#sec-18-4-4).

> **Gate 2B Station Check-In**: With Wirtinger gradients, MVDR/LCMV beamforming, and LM iteration mastered, you are ready for [Chapter 5 (Beamforming)](05_beamforming.md) and [Chapter 6 (AEC)](06_aec.md). Return to [§0.5 Gate 2C](#sec-0-5) when you move on to WPE dereverberation, separation, and tracking.

---

<a name="sec-0-5"></a>

### 0.5 Gate 2C: Complex Gaussian Statistics, CRLB, Wiener–Kalman Filtering, and Diffuse Fields (Unlocks Chapters 7–11)

> **Gate 2C Station Guide**: The final core-engine station builds complex Gaussian likelihoods, CRLB accuracy bounds, Wiener/Kalman filters, and diffuse noise coherence. Finishing these four subsections unlocks [Chapters 7–10](07_wpe-dereverberation.md) and [Chapter 11 (Selection Guide)](11_selection-guide.md).

<a name="sec-0-5-1"></a>

#### 0.5.1 Bayesian Inference, Complex Gaussians, and Covariance Estimation

**Bayesian Inference, Log-Odds, and the Three Estimation Criteria**

With expectation linearity, variance additivity, and sample mean-square decomposition already established in §0.1.2 (Eq. (0-3)), we add three inference pillars used throughout the book:

- **Bayes' rule, log-odds, and Sigmoid / Softmax**: Joint-probability symmetry $P(H_1\mid E)P(E) = P(E\mid H_1)P(H_1)$ gives Bayes' theorem. In voice activity detection (VAD) and multi-cue fusion ([Chapter 15 §15.5](15_target-extraction-diarization.md#sec-15-5)), taking the natural log of the posterior odds turns probability ratios into **log-odds** $\ell = \ln\frac{p}{1-p}$, converting products of conditionally independent cues into simple sums. Mapping real log-odds back to $(0, 1)$ probabilities gives the **Sigmoid** $\sigma(\ell) = \frac{1}{1+e^{-\ell}}$, generalizing to $K$ mutually exclusive classes via **Softmax**:

$$\begin{aligned}
\ln\frac{P(H_1\mid E)}{P(H_0\mid E)}
&= \ln\frac{P(H_1)}{P(H_0)}\\
&\quad + \ln\frac{P(E\mid H_1)}{P(E\mid H_0)},\\
\sigma(\ell) &= \frac{1}{1+e^{-\ell}},\\
\operatorname{softmax}_k(\vec z) &= \frac{e^{z_k}}{\sum_{j=1}^K e^{z_j}}.
\end{aligned}\tag{0-36}$$

- **Real Gaussian density and MLE / MAP / MMSE criteria**: An $M$-dimensional real Gaussian $\vec x \sim \mathcal N(\vec\mu, \boldsymbol{\Sigma})$ ($\boldsymbol{\Sigma} \succ \mathbf 0$) has density:

    $$\begin{aligned}
    p(\vec x) &= (2\pi)^{-M/2}(\det\boldsymbol{\Sigma})^{-1/2}\\
    &\quad \times \exp\!\left(-\frac{1}{2}(\vec x-\vec\mu)^\top\boldsymbol{\Sigma}^{-1}(\vec x-\vec\mu)\right).
    \end{aligned}$$

    Estimating unknown parameters $\theta$ from noisy data $\vec x$ uses three criteria:

    - **Maximum Likelihood (MLE)**: Maximizes $\arg\max_\theta p(\vec x\mid\theta)$ without assuming any prior;
    - **Maximum A Posteriori (MAP)**: Incorporates prior $p(\theta)$ and maximizes $\arg\max_\theta p(\vec x\mid\theta)p(\theta)$ (matching Tikhonov ridge regularization under a Gaussian prior);
    - **Minimum Mean-Square Error (MMSE)**: Let $\mu_{\theta|\vec x} \triangleq \mathbb{E}[\theta\mid\vec x]$ be the posterior mean. Adding and subtracting $\mu_{\theta|\vec x}$ inside the conditional MSE yields:

        $$\begin{aligned}
        \mathbb{E}\bigl[(\theta - \hat\theta)^2 \mid \vec x\bigr]
        &= \mathbb{E}\bigl[(\theta - \mu_{\theta|\vec x} + \mu_{\theta|\vec x} - \hat\theta)^2 \mid \vec x\bigr]\\
        &= \operatorname{Var}(\theta\mid\vec x) + (\hat\theta - \mu_{\theta|\vec x})^2
        \ge \operatorname{Var}(\theta\mid\vec x),
        \end{aligned}$$

        because the cross term vanishes via $\mathbb{E}[\theta - \mu_{\theta|\vec x}\mid\vec x] = 0$. Thus $\hat\theta_{\mathrm{MMSE}} = \mathbb{E}[\theta\mid\vec x]$ is uniquely optimal (coinciding with MAP in linear-Gaussian models, yielding the Wiener and Kalman filters of §0.5.3).

- **Population moments vs. finite-snapshot sample covariance**: Given $L$ snapshots $\{\vec x_\ell\}_{\ell=1}^L$ at one bin with sample mean $\bar{\vec x} = \frac{1}{L}\sum_\ell \vec x_\ell$, expanding the centered sample covariance $\hat{\mathbf C} = \frac{1}{L}\sum_\ell (\vec x_\ell - \bar{\vec x})(\vec x_\ell - \bar{\vec x})^H$ shows it differs from the uncentered second moment $\hat{\mathbf R} = \frac{1}{L}\sum_\ell \vec x_\ell\vec x_\ell^H$ by the rank-one outer product $\hat{\mathbf C} = \hat{\mathbf R} - \bar{\vec x}\bar{\vec x}^H$ (the complex-vector counterpart of $P_u = V_N + \bar u^2$ in Eq. (0-3)). Even for zero-mean populations, finite-snapshot $\bar{\vec x}$ is rarely zero; whenever $L < M$, $\operatorname{rank}(\hat{\mathbf R}) \le L < M$ guarantees singularity.

**Proper Complex Gaussians and the Real-DFT Endpoint Exception**

Characterizing a frequency-domain complex random vector $\vec z = \vec u + \mathrm{j}\vec v \in \mathbb{C}^M$ to second order requires both its Hermitian covariance $\mathbf R_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^H]$ and its unconjugated **pseudo-covariance** $\mathbf C_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^\top]$. Expanding both for a zero-mean scalar $z = u + \mathrm{j}v$:

$$\begin{aligned}
R_{zz} &= \mathbb{E}[\lvert z\rvert^2] = \sigma_u^2 + \sigma_v^2,\\
C_{zz} &= \mathbb{E}[z^2] = (\sigma_u^2 - \sigma_v^2) + \mathrm{j}\,2\mathbb{E}[uv].
\end{aligned}\tag{0-37}$$

A complex random vector is second-order **Proper** if and only if its centered pseudo-covariance vanishes ($\mathbf C_{zz} = \mathbf 0$); for a scalar this requires equal real/imaginary variances $\sigma_u^2 = \sigma_v^2$ and zero cross-covariance $\operatorname{Cov}(u, v) = 0$. Picture a scatter cloud of samples on the complex plane: the real part $\sigma_u^2 - \sigma_v^2$ measures how squashed the cloud is between the horizontal and vertical axes, while the imaginary part $2\mathbb{E}[uv]$ measures how tilted it is relative to those axes; only an isotropic circular cloud with neither squash nor tilt (compare the blue circle and dashed red ellipse in Figure 87b) has zero pseudo-covariance. Proper vectors may carry a nonzero mean $\vec\mu \neq \vec 0$, whereas the stronger property of **circular symmetry** ($\vec z \overset{d}{=} e^{\mathrm{j}\alpha}\vec z$) forces $\vec\mu = \vec 0$. For zero-mean complex Gaussians, propriety and circular symmetry are identical (Schreier & Scharf 2010).

**Why does the Proper complex Gaussian density drop the real Gaussian's $\frac{1}{2}$ factor?** Check the scalar zero-mean case $M = 1$ ($z = u + \mathrm{j}v$, total variance $R_{zz} = \sigma^2$). Since $C_{zz} = 0$, $u$ and $v$ are uncorrelated with equal variance $\sigma_u^2 = \sigma_v^2 = \sigma^2/2$, giving 2D real covariance $\boldsymbol{\Sigma}_2 = \frac{\sigma^2}{2}\mathbf I_2$. Plugging into the 2D real Gaussian density:

$$\begin{aligned}
p(u, v) &= \frac{1}{(2\pi)^{2/2}\sqrt{(\sigma^2/2)^2}}\\
&\quad \times \exp\!\left(-\frac{u^2 + v^2}{2(\sigma^2/2)}\right)\\
&= \frac{1}{\pi\sigma^2}\exp\!\left(-\frac{\lvert z\rvert^2}{\sigma^2}\right).
\end{aligned}$$

Both factors of $2$ cancel cleanly! Four steps using Hermitian eigendecomposition extend this straight to the $M$-dimensional **Proper complex Gaussian $\mathcal{CN}(\vec\mu, \mathbf R_{zz})$** density:

1. Eigendecompose $\mathbf R_{zz} \succ \mathbf 0$ as $\mathbf R_{zz} = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$ ($\lambda_m > 0$) and rotate coordinates via $\tilde{\vec z} = \mathbf U^H(\vec z - \vec\mu)$;
2. Splitting the unitary matrix of the inverse transform $\vec z - \vec\mu = \mathbf U\tilde{\vec z}$ into real and imaginary parts $\mathbf U = \mathbf A + \mathrm{j}\mathbf B$ maps $\mathbf U$ onto the $2M\times 2M$ real block matrix $\mathbf Q_{\mathrm{real}} = \begin{bmatrix}\mathbf A & -\mathbf B\\ \mathbf B & \mathbf A\end{bmatrix}$ in real-imaginary coordinates (while step 1's forward transform $\mathbf U^H = \mathbf A^\top - \mathrm{j}\mathbf B^\top$ corresponds to its transpose $\mathbf Q_{\mathrm{real}}^\top$); $\mathbf U^H\mathbf U = \mathbf I_M$ yields $\mathbf Q_{\mathrm{real}}^\top\mathbf Q_{\mathrm{real}} = \mathbf I_{2M}$, so both matrices are orthogonal with Jacobian determinant magnitude $\lvert\det\mathbf Q_{\mathrm{real}}\rvert = \lvert\det\mathbf Q_{\mathrm{real}}^\top\rvert = 1$ (volume-preserving rotation) and the density stays unchanged: $p(\vec z) = p(\tilde{\vec z})$;
3. Check the transformed second-order moments: covariance diagonalizes to $\mathbb{E}[\tilde{\vec z}\tilde{\vec z}^H] = \mathbf U^H\mathbf R_{zz}\mathbf U = \boldsymbol{\Lambda}$; for pseudo-covariance, taking the **plain transpose** (without conjugation) gives $\tilde{\vec z}^\top = (\vec z - \vec\mu)^\top(\mathbf U^H)^\top = (\vec z - \vec\mu)^\top\mathbf U^*$, so $\mathbb{E}[\tilde{\vec z}\tilde{\vec z}^\top] = \mathbf U^H\mathbf C_{zz}\mathbf U^* = \mathbf 0$ and the entries $\tilde z_m \sim \mathcal{CN}(0, \lambda_m)$ are mutually independent;
4. Multiply the $M$ scalar densities and substitute back $\prod_{m=1}^M \lambda_m = \det\mathbf R_{zz}$ and $\tilde{\vec z}^H\boldsymbol{\Lambda}^{-1}\tilde{\vec z} = (\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)$:

$$\begin{aligned}
p(\vec z) &= \prod_{m=1}^M \frac{1}{\pi\lambda_m}\exp\!\left(-\frac{\lvert\tilde z_m\rvert^2}{\lambda_m}\right)\\
&= \frac{1}{\pi^M\det(\mathbf R_{zz})}\exp\!\Bigl(-(\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)\Bigr).
\end{aligned}$$

For $L$ independent zero-mean snapshots, compute $-\frac{1}{L}\ln\prod_{\ell=1}^L p(\vec z_\ell)$ and drop the constant $M\ln\pi$. Applying the scalar-to-trace trick—a $1\times 1$ scalar equals its own trace, and cyclic permutation (Eq. (0-17)) moves $\vec z_\ell^H$ to the right—rewrites the quadratic average cleanly:

$$\frac{1}{L}\sum_{\ell=1}^L \vec z_\ell^H\mathbf R_{zz}^{-1}\vec z_\ell = \frac{1}{L}\sum_{\ell=1}^L \operatorname{tr}\!\bigl(\vec z_\ell^H\mathbf R_{zz}^{-1}\vec z_\ell\bigr) = \operatorname{tr}\!\left(\mathbf R_{zz}^{-1}\cdot\frac{1}{L}\sum_{\ell=1}^L \vec z_\ell\vec z_\ell^H\right) = \operatorname{tr}\!\bigl(\mathbf R_{zz}^{-1}\hat{\mathbf R}\bigr),$$

producing the exact average negative log-likelihood:

$$\begin{aligned}
p(\vec z) &= \frac{1}{\pi^M\det(\mathbf R_{zz})}\\
&\quad \times \exp\!\Bigl(-(\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)\Bigr),\\
\mathcal L_{\mathrm{NLL}}(\mathbf R_{zz})
&= -\frac{1}{L}\sum_{\ell=1}^L \ln p(\vec z_\ell) - M\ln\pi\\
&= \ln\det\mathbf R_{zz} + \operatorname{tr}\!\bigl(\mathbf R_{zz}^{-1}\hat{\mathbf R}\bigr).
\end{aligned}\tag{0-38}$$

Whenever $\hat{\mathbf R} \succ \mathbf 0$, Hermitian spectral decomposition from §0.2.5 alone proves that the maximum-likelihood estimate is uniquely $\hat{\mathbf R}_{\mathrm{MLE}} = \hat{\mathbf R}$. Evaluate the baseline $\mathcal L_{\mathrm{NLL}}(\hat{\mathbf R}) = \ln\det\hat{\mathbf R} + \operatorname{tr}(\hat{\mathbf R}^{-1}\hat{\mathbf R}) = \ln\det\hat{\mathbf R} + M$, and define $\mathbf M = \hat{\mathbf R}^{1/2}\mathbf R_{zz}^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$ with positive eigenvalues $\mu_1, \ldots, \mu_M > 0$. Using $\operatorname{tr}(\mathbf R_{zz}^{-1}\hat{\mathbf R}) = \operatorname{tr}(\mathbf M) = \sum_{m=1}^M \mu_m$ and $\det\mathbf M = \det(\hat{\mathbf R}) / \det(\mathbf R_{zz}) = \prod_{m=1}^M \mu_m$, subtracting line by line yields:

$$\begin{aligned}
\mathcal L_{\mathrm{NLL}}(\mathbf R_{zz}) - \mathcal L_{\mathrm{NLL}}(\hat{\mathbf R})
&= \bigl(\ln\det\mathbf R_{zz} + \operatorname{tr}(\mathbf R_{zz}^{-1}\hat{\mathbf R})\bigr) - \bigl(\ln\det\hat{\mathbf R} + M\bigr)\\
&= \operatorname{tr}(\mathbf M) - M - \ln\!\left(\frac{\det\hat{\mathbf R}}{\det\mathbf R_{zz}}\right)\\
&= \operatorname{tr}(\mathbf M) - M - \ln\det\mathbf M\\
&= \sum_{m=1}^M \bigl(\mu_m - 1 - \ln\mu_m\bigr) \ge 0.
\end{aligned}$$

Because $g(x) = x - 1 - \ln x$ satisfies $g'(x) = 1 - 1/x$ on $x > 0$ (decreasing on $(0, 1)$, increasing on $(1, \infty)$, with $g(1) = 0$), every summand is non-negative and equality holds if and only if every $\mu_m = 1$ ($\mathbf M = \mathbf I_M$, i.e., $\mathbf R_{zz} = \hat{\mathbf R}$). For an optional matrix-calculus derivation of the same stationary point, see [Appendix C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1) Eq. (18-8).

| Comparison Axis | $M$-D Real Gaussian $\mathcal N(\vec\mu, \boldsymbol{\Sigma})$ | $M$-D Proper (Circular if Zero-Mean) Complex Gaussian $\mathcal{CN}(\vec\mu, \mathbf R_{zz})$ |
|---|---|---|
| Second-order requirement | Symmetric positive definite $\boldsymbol{\Sigma} \succ \mathbf 0$ | Hermitian positive definite $\mathbf R_{zz} \succ \mathbf 0$ and centered $\mathbf C_{zz} = \mathbf 0$ |
| Normalization prefix | $(2\pi)^{-M/2}(\det\boldsymbol{\Sigma})^{-1/2}$ | $\pi^{-M}(\det\mathbf R_{zz})^{-1}$ (no $-1/2$ exponent) |
| Exponent & NLL factor | $-\frac{1}{2}(\vec x-\vec\mu)^\top\boldsymbol{\Sigma}^{-1}(\vec x-\vec\mu)$; $\frac{1}{2}\ln\det\boldsymbol{\Sigma}$ | $-(\vec z-\vec\mu)^H\mathbf R_{zz}^{-1}(\vec z-\vec\mu)$; $\ln\det\mathbf R_{zz}$ |
| Even-$N$ real-signal DFT bins | DC $k=0$ and Nyquist $k=N/2$ (purely real) | Interior complex bins $1 \le k < N/2$ |

**Proof of the real-signal DFT endpoint exception (Figure 87c and `E00-13`)**: Take an even-$N$ unitary DFT $X[k] = \frac{1}{\sqrt{N}}\sum_{n=0}^{N-1} x[n]e^{-\mathrm{j}\frac{2\pi}{N}kn}$ of real white noise $x[n] \sim \mathcal N(0, \sigma^2)$ ($\mathbb{E}[x[n]x[m]] = \sigma^2\delta[n-m]$). Its pseudo-variance is:

$$\begin{aligned}
C_{XX}[k] &= \mathbb{E}\bigl[X[k]^2\bigr]\\
&= \frac{1}{N}\sum_{n,m=0}^{N-1} \mathbb{E}[x[n]x[m]]\,e^{-\mathrm{j}\frac{2\pi}{N}k(n+m)}\\
&= \frac{\sigma^2}{N}\sum_{n=0}^{N-1} e^{-\mathrm{j}\frac{4\pi}{N}kn}.
\end{aligned}$$

For interior bins $1 \le k < N/2$, $2k$ is not a multiple of $N$, so the root-of-unity sum (§0.2.3) vanishes ($C_{XX}[k] = 0$, strictly circular). At DC ($k = 0$) and Nyquist ($k = N/2$), however, $e^{-\mathrm{j}\frac{4\pi}{N}kn} \equiv 1$, yielding $C_{XX}[0] = C_{XX}[N/2] = \sigma^2 \neq 0$: those two endpoints are purely real Gaussians and carry the real-Gaussian factor $\frac{1}{2}$ in exact log-likelihoods.

Latent-variable EM, KL and Itakura–Saito divergences, IS-NMF multiplicative updates, and non-Gaussian acoustic priors (spherical Laplace and cACG) are collected in [Appendix C §18.5.1](18_appendix-advanced-math.md#sec-18-5-1)–[§18.5.2](18_appendix-advanced-math.md#sec-18-5-2).

<a name="sec-0-5-2"></a>

#### 0.5.2 Fisher Information and the Cramér–Rao Lower Bound (CRLB)

For a given observation $\vec x$, the negative second derivative of its log likelihood at a specified parameter value is the observed information. A new observation can yield a different curve and a different peak. Under the regularity conditions below, averaging the negative curvature under the distribution at the true parameter gives the Fisher information $I(\theta)=-\mathbb E[\partial_\theta^2\ln p]=\mathbb E[(\partial_\theta\ln p)^2]$. A steeper expected drop away from the true parameter indicates that the observations distinguish nearby parameter values more precisely.

Differentiating the normalization identity $\int p(\vec x;\theta)\,\mathrm{d}\vec x = 1$ twice establishes both forms in two lines: the first derivative gives $\int (\partial_\theta\ln p)\,p\,\mathrm{d}\vec x = 0$, and differentiating again via the product rule with $\partial_\theta p = p\,\partial_\theta\ln p$ yields:

$$\begin{aligned}
0 &= \partial_\theta\int (\partial_\theta\ln p)\,p\,\mathrm{d}\vec x
= \int (\partial_\theta^2\ln p)\,p\,\mathrm{d}\vec x + \int (\partial_\theta\ln p)\,(\partial_\theta p)\,\mathrm{d}\vec x\\
&= \mathbb{E}\bigl[\partial_\theta^2\ln p\bigr] + \mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr]
\;\Longrightarrow\; -\mathbb{E}\bigl[\partial_\theta^2\ln p\bigr] = \mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr].
\end{aligned}$$

Assuming regularity conditions—differentiability of $p(\vec x;\vec\theta)$ in $\vec\theta \in \mathbb{R}^P$, parameter-independent support, valid differentiation under the integral, and finite positive-definite Fisher information—the error covariance of **any** unbiased estimator $\hat{\vec\theta}(\vec x)$ ($\mathbb{E}[\hat{\vec\theta}] = \vec\theta$) cannot beat the **Cramér–Rao Lower Bound (CRLB)** given by the inverse **Fisher Information Matrix (FIM)** $\mathbf I(\vec\theta)$:

$$\begin{aligned}
\operatorname{Cov}(\hat{\vec\theta}) &= \mathbb{E}\!\bigl[(\hat{\vec\theta} - \vec\theta)(\hat{\vec\theta} - \vec\theta)^\top\bigr] \succeq \mathbf I^{-1}(\vec\theta),\\
&[\mathbf I(\vec\theta)]_{ij}\\
&\quad = \mathbb{E}\!\bigl[\partial_{\theta_i}\ln p(\vec x;\vec\theta)\,\partial_{\theta_j}\ln p(\vec x;\vec\theta)\bigr],\\
[\mathbf I(\vec\theta)]_{ij}^{\mathrm{SB}} &= L\operatorname{tr}\!\bigl(\mathbf C^{-1}\partial_i\mathbf C\,\mathbf C^{-1}\partial_j\mathbf C\bigr)\\
&\quad + 2L\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\mathbf C^{-1}(\partial_j\vec\mu)\bigr\}.
\end{aligned}\tag{0-39}$$

Derive the scalar 1D CRLB step by step to see it is literally Cauchy–Schwarz. Using $\partial_\theta p = p\,\partial_\theta\ln p$, differentiate both $\int \hat\theta p\,\mathrm{d}\vec x = \theta$ and $\int p\,\mathrm{d}\vec x = 1$ with respect to $\theta$:

$$\begin{aligned}
\int \hat\theta(\vec x)\,\bigl(\partial_\theta\ln p\bigr)\,p(\vec x;\theta)\,\mathrm{d}\vec x &= 1,\\
\int \bigl(\partial_\theta\ln p\bigr)\,p(\vec x;\theta)\,\mathrm{d}\vec x &= 0,\\
\mathbb{E}\bigl[(\hat\theta - \theta)\,(\partial_\theta\ln p)\bigr] &= 1 - \theta\cdot 0 = 1,\\
1 &= \Bigl(\mathbb{E}\bigl[(\hat\theta - \theta)\,(\partial_\theta\ln p)\bigr]\Bigr)^2\\
&\le \mathbb{E}\bigl[(\hat\theta - \theta)^2\bigr]\,\mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr]\\
&= \operatorname{Var}(\hat\theta)\,I(\theta),\\
\operatorname{Var}(\hat\theta) &\ge \frac{1}{I(\theta)}.
\end{aligned}$$

For $L$ independent Proper complex Gaussian snapshots $\vec x_\ell \sim \mathcal{CN}(\vec\mu(\vec\theta), \mathbf C(\vec\theta))$, the final line of Eq. (0-39) gives the **Slepian–Bangs formula** combining covariance-variation and mean-variation terms (Stoica & Nehorai 1989, 1990; Kay 1993).

Under parameter-independent white noise $\mathbf C = \sigma_v^2\mathbf I_M$ ($\partial_i\mathbf C = \mathbf 0$), the trace term drops out. Define the $\ell$-th snapshot noise residual $\vec v_\ell \triangleq \vec x_\ell - \vec\mu(\vec\theta) \sim \mathcal{CN}(\vec 0, \sigma_v^2\mathbf I_M)$, whose derivative with respect to real $\theta_i$ is $\partial_i\vec v_\ell = -\partial_i\vec\mu$. Differentiating $\ln p = -\frac{1}{\sigma_v^2}\sum_{\ell=1}^L \vec v_\ell^H\vec v_\ell + \text{const}$ from Eq. (0-38) via the product rule cancels both minus signs into a plus sign:

$$\begin{aligned}
s_i &= \partial_i\ln p
= -\frac{1}{\sigma_v^2}\sum_{\ell=1}^L \bigl((\partial_i\vec v_\ell)^H\vec v_\ell + \vec v_\ell^H(\partial_i\vec v_\ell)\bigr)\\
&= \frac{1}{\sigma_v^2}\sum_{\ell=1}^L \bigl((\partial_i\vec\mu)^H\vec v_\ell + \vec v_\ell^H(\partial_i\vec\mu)\bigr)
= \frac{2}{\sigma_v^2}\sum_{\ell=1}^L \operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\vec v_\ell\bigr\}.
\end{aligned}$$

Now evaluate $\mathbb{E}[s_i s_j]$: independence and zero mean eliminate cross-snapshot products, leaving $L$ identical single-snapshot terms. Setting $a_i = (\partial_i\vec\mu)^H\vec v_\ell$, $a_j = (\partial_j\vec\mu)^H\vec v_\ell$ and expanding $2\operatorname{Re}\{a_i\} = a_i + a_i^*$, circularity $\mathbb{E}[\vec v_\ell\vec v_\ell^\top] = \mathbf 0$ kills $\mathbb{E}[a_i a_j] = (\partial_i\vec\mu)^H\mathbb{E}[\vec v_\ell\vec v_\ell^\top](\partial_j\vec\mu)^* = 0$ and leaves the exact factor of $2$:

$$\begin{aligned}
[\mathbf I(\vec\theta)]_{ij} &= \mathbb{E}[s_i s_j]
= \frac{L}{\sigma_v^4}\,\mathbb{E}\!\bigl[(a_i + a_i^*)(a_j + a_j^*)\bigr]\\
&= \frac{L}{\sigma_v^4}\Bigl(\underbrace{\mathbb{E}[a_i a_j] + \mathbb{E}[a_i^* a_j^*]}_{0} + \mathbb{E}[a_i a_j^*] + \mathbb{E}[a_i^* a_j]\Bigr)\\
&= \frac{L}{\sigma_v^4}\cdot 2\operatorname{Re}\!\Bigl\{(\partial_i\vec\mu)^H\underbrace{\mathbb{E}[\vec v_\ell\vec v_\ell^H]}_{\sigma_v^2\mathbf I_M}(\partial_j\vec\mu)\Bigr\}
= \frac{2L}{\sigma_v^2}\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H(\partial_j\vec\mu)\bigr\}.
\end{aligned}$$

Now apply the $2\times 2$ matrix inverse formula from §0.2.5 (Eq. (0-17)) to derive the exact 2-mic narrowband TDOA CRLB. Use microphone 1 as reference, write the inter-microphone delay as $\tau_{21} = t_2 - t_1$ (abbreviated as $\tau$ during this derivation), and let $\varphi$ be the initial phase at the reference microphone. The two-channel mean is $\vec\mu(\tau, \varphi) = A e^{\mathrm{j}\varphi}[1,\ e^{-\mathrm{j}\omega\tau}]^\top$ with $\mathrm{SNR} = \lvert A\rvert^2/\sigma_v^2$. Differentiating with respect to delay $\tau$ and initial phase $\varphi$:

$$\begin{aligned}
\partial_\tau\vec\mu &= A e^{\mathrm{j}\varphi}\begin{bmatrix}0\\ -\mathrm{j}\omega e^{-\mathrm{j}\omega\tau}\end{bmatrix},\\
\partial_\varphi\vec\mu &= \mathrm{j}A e^{\mathrm{j}\varphi}\begin{bmatrix}1\\ e^{-\mathrm{j}\omega\tau}\end{bmatrix}.
\end{aligned}$$

Substituting into the white-noise Slepian–Bangs formula (noting $(\partial_\tau\vec\mu)^H$ conjugates $-\mathrm{j}\omega$ to $+\mathrm{j}\omega$) produces the $2\times 2$ joint FIM:

$$\begin{aligned}
I_{\tau\tau} &= \frac{2L}{\sigma_v^2}\omega^2\lvert A\rvert^2 = 2L\omega^2\mathrm{SNR},\\
I_{\varphi\varphi} &= \frac{2L}{\sigma_v^2}(2\lvert A\rvert^2) = 4L\mathrm{SNR},\\
I_{\tau\varphi} &= \frac{2L}{\sigma_v^2}\operatorname{Re}\!\bigl\{(+\mathrm{j}\omega)(+\mathrm{j})\lvert A\rvert^2\bigr\} = -2L\omega\mathrm{SNR}.
\end{aligned}$$

If source phase $\varphi$ is known (active pilot ranging), delay variance is bounded by $1/I_{\tau\tau}$; in passive speech localization $\varphi$ is unknown, so inverting the $2\times 2$ matrix via Eq. (0-17) gives $[\mathbf I^{-1}]_{11} = \frac{I_{\varphi\varphi}}{I_{\tau\tau}I_{\varphi\varphi} - I_{\tau\varphi}^2} = (I_{\tau\tau} - I_{\tau\varphi}^2 / I_{\varphi\varphi})^{-1}$ and effective information $I_{\mathrm{eff}}(\tau) = L\omega^2\mathrm{SNR}$—unknown phase halves the information and widens the delay standard-deviation bound by $\sqrt{2}$ (see [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) Eq. (18-5) for general higher-dimensional block Schur complements).

![Figure 123 Fisher information curvature intuition and 2D Schur-complement marginal widening](../figures_en/fig123_fisher_curvature_schur_crlb.png)

When reading Figure 123, connect 1D log-likelihood curvature on the left with 2D nuisance-parameter projection on the right:

- **Panel (a) Curvature of the expected log likelihood**. The two curves use $-\tfrac12 I(\tau)(\Delta\tau)^2$ for the local change from the true delay. Greater curvature corresponds to a smaller standard-deviation bound $1/\sqrt{I(\tau)}$.
- **Panel (b) Tilted 2D $(\tau, \varphi)$ confidence ellipse and Schur-complement projection**: Knowing $\varphi$ takes a narrow horizontal slice through the ellipse, whereas unknown $\varphi$ projects the entire tilted ellipse vertically onto the $\tau$ axis, widening the marginal standard-deviation bound by exactly $\sqrt{2}$.

**Model-complexity penalties (optional reference for counting sources in Chapter 4)**. When counting unknown speakers in [Chapter 4 §4.6.5](04_doa-estimation.md#sec-4-6-5), raw likelihood always favors extra parameters—just as a high-degree polynomial overfits noise. Adding a parameter-count penalty $p_k$ to the negative log-likelihood produces the information criteria $\mathrm{AIC}$ and $\mathrm{MDL}$.

Under complex-Gaussian white noise, $k$ signal eigenvalues and a $k$-dimensional orthonormal signal subspace hold $p_k = k(2M - k)$ real degrees of freedom (excluding the constant $+1$ noise variance; detailed count in [Chapter 4 §4.6.5](04_doa-estimation.md#sec-4-6-5)). Because MDL scales its penalty by $\ln L$, it is strongly consistent at large $L$, and the Wax–Kailath (1985) likelihood compares the geometric and arithmetic means of the trailing $M - k$ noise eigenvalues:

$$\begin{aligned}
I_{\mathrm{eff}}(\tau) &= I_{\tau\tau} - \frac{I_{\tau\varphi}^2}{I_{\varphi\varphi}} = L\omega^2\mathrm{SNR},\\
\operatorname{Var}(\hat\tau) &\ge \frac{1}{4\pi^2 f^2 L\,\mathrm{SNR}},\\
\mathrm{AIC}(k) &= -2\ln\mathcal L(\hat{\vec\theta}_k) + 2p_k,\\
\mathrm{MDL}(k) &= -\ln\mathcal L(\hat{\vec\theta}_k) + \frac{1}{2}p_k\ln L,\\
-\ln\mathcal L_{\mathrm{WK}}(k) &= -L(M - k)\ln\!\left(\frac{G_k}{A_k}\right),\\
G_k &= \Bigl(\prod_{i=k+1}^M \hat\lambda_i\Bigr)^{1/(M-k)},\\
A_k &= \frac{1}{M-k}\sum_{i=k+1}^M \hat\lambda_i.
\end{aligned}\tag{0-40}$$

Notice the direct link between Wax–Kailath and the AM–GM inequality of §0.1.2: the geometric mean of the $M - k$ positive noise eigenvalues never exceeds their arithmetic mean, so the bracketed ratio stays $\le 1$ and the negative log-likelihood is always non-negative. It vanishes if and only if all noise eigenvalues are equal (a perfectly flat white-noise floor); overestimating $k$ barely trims the likelihood while triggering a steep jump in the complexity penalty $\frac{1}{2}p_k\ln L$.

A quick mental-math check for $M = 4$ microphones, $L = 100$ snapshots, and sample eigenvalues $\hat{\vec\lambda} = [100, 1, 1, 1]$ (one strong source plus flat white noise) makes this balance concrete:

- Guessing $k = 0$: across all four eigenvalues, $G_0 = 100^{1/4} \approx 3.162$ and $A_0 = 25.75$, giving a huge mismatch cost $-400\ln(3.162/25.75) \approx +838.9$ with $p_0 = 0$, so $\mathrm{MDL}(0) \approx 838.9$;
- Guessing $k = 1$: the trailing three noise eigenvalues $[1, 1, 1]$ are completely flat so the likelihood term is $0$, while $p_1 = 1(8 - 1) = 7$ gives $\mathrm{MDL}(1) = \frac{1}{2}\cdot 7\ln(100) \approx 16.1$ (minimum);
- Guessing $k = 2$: the trailing $[1, 1]$ still yields zero likelihood cost, but $p_2 = 2(8 - 2) = 12$ pushes the penalty up to $\mathrm{MDL}(2) = \frac{1}{2}\cdot 12\ln(100) \approx 27.6 > 16.1$.

MDL cleanly picks the true source count $k = 1$.

In the book's coordinates, $\tau_{21} = t_2 - t_1 = -d\sin\theta/c$. Switching to the opposite sign order $\tau_{12} = t_1 - t_2$ reverses the sign of the information cross term $I_{\tau\varphi}$, yet Eq. (0-40) squares that term, leaving the delay-variance bound unchanged.

For $M=2$, converting the delay bound to an angular bound gives the same deterministic CRLB as treating each snapshot's complex amplitude $s_\ell=A_\ell e^{\mathrm{j}\varphi_\ell}$ as unknown. The amplitude derivative $\partial_A\vec\mu$ is orthogonal to $\partial_\tau\vec\mu$ under $\operatorname{Re}\{\cdot\}$. An unknown real amplitude therefore costs no delay information. Each snapshot measures delay through the noisy inter-microphone phase difference. The unknown phase halves the information per snapshot whether it is shared across frames or estimated independently.

<a name="sec-0-5-3"></a>

#### 0.5.3 Wiener Filtering (Wiener–Hopf) and Kalman Filtering

**1. Gauss–Markov Theorem and Generalized / Weighted Least Squares (GLS / WLS)** ([Chapter 4 §4.4](04_doa-estimation.md#sec-4-4), [Chapter 7 §7.2](07_wpe-dereverberation.md#sec-7-2), [Appendix A §16.3](16_appendix-symbols-math.md#sec-16-3))

Consider the noisy linear model $\vec b = \mathbf A\vec x_* + \vec n$ with full-column-rank $\mathbf A \in \mathbb{C}^{m\times p}$ and zero-mean noise of known covariance $\mathbf C_{nn} = \mathbb{E}[\vec n\vec n^H] \succ \mathbf 0$. When channels carry unequal or correlated noise, ordinary least squares (OLS) weights all channels equally and loses efficiency.

Reuse **Cholesky pre-whitening** (§0.3.2): factor $\mathbf C_{nn} = \mathbf L\mathbf L^H$ and left-multiply by $\mathbf W = \mathbf L^{-1}$ to obtain $\tilde{\vec b} = \tilde{\mathbf A}\vec x_* + \tilde{\vec n}$ with white noise covariance $\mathbf I_m$. Using $\mathbf W^H\mathbf W = \mathbf C_{nn}^{-1}$, running OLS in whitened space minimizes:

$$\min_{\vec x}\|\tilde{\mathbf A}\vec x - \tilde{\vec b}\|_2^2
= (\mathbf A\vec x - \vec b)^H\mathbf C_{nn}^{-1}(\mathbf A\vec x - \vec b),$$

yielding Generalized Least Squares (GLS / WLS) and weighted orthogonality:

$$\begin{aligned}
\hat{\vec x}_{\mathrm{GLS}} &= \bigl(\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A\bigr)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}\vec b,\\
\operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) &= \bigl(\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A\bigr)^{-1},\\
\mathbf A^H\mathbf C_{nn}^{-1}(\mathbf A\hat{\vec x}_{\mathrm{GLS}} - \vec b) &= \vec 0,\\
\operatorname{Cov}(\tilde{\vec x}) - \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) &= \mathbf D\mathbf C_{nn}\mathbf D^H \succeq \mathbf 0.
\end{aligned}\tag{0-41}$$

Proof of the **Gauss–Markov Best Linear Unbiased Estimator (BLUE) theorem**: write $\mathbf G_{\mathrm{GLS}} = (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}$ and express any competing linear unbiased estimator as $\tilde{\vec x} = (\mathbf G_{\mathrm{GLS}} + \mathbf D)\vec b$. Unbiasedness $(\mathbf G_{\mathrm{GLS}} + \mathbf D)\mathbf A = \mathbf I_p$ together with $\mathbf G_{\mathrm{GLS}}\mathbf A = \mathbf I_p$ forces $\mathbf D\mathbf A = \mathbf 0$. Expanding the error covariance:

$$\begin{aligned}
\operatorname{Cov}(\tilde{\vec x}) &= (\mathbf G_{\mathrm{GLS}} + \mathbf D)\mathbf C_{nn}(\mathbf G_{\mathrm{GLS}} + \mathbf D)^H\\
&= \mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf G_{\mathrm{GLS}}^H
+ \mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H\\
&\quad + \mathbf D\mathbf C_{nn}\mathbf G_{\mathrm{GLS}}^H
+ \mathbf D\mathbf C_{nn}\mathbf D^H.
\end{aligned}$$

The cross term vanishes identically:

$$\begin{aligned}
\mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H
&= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf D^H\\
&= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}(\mathbf D\mathbf A)^H = \mathbf 0,
\end{aligned}$$

leaving:

$$\begin{aligned}
\operatorname{Cov}(\tilde{\vec x})
&= \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) + \mathbf D\mathbf C_{nn}\mathbf D^H\\
&\succeq \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}),
\end{aligned}$$

without any Gaussianity assumption.

Notably, under strong positive inter-channel noise correlation, GLS can even assign a **negative weight** to the noisier channel. For $\mathbf A = [1, 1]^\top$ and $\mathbf C_{nn}$ below ($\det\mathbf C_{nn} = 1\times 2 - 1.2^2 = 0.56$), the $2\times 2$ inverse formula (Eq. (0-17)) verifies this directly by hand:

$$\begin{aligned}
\mathbf C_{nn} &= \begin{bmatrix}1 & 1.2\\ 1.2 & 2\end{bmatrix},\qquad
\mathbf C_{nn}^{-1} = \frac{1}{0.56}\begin{bmatrix}2 & -1.2\\ -1.2 & 1\end{bmatrix},\\
\mathbf A^\top\mathbf C_{nn}^{-1} &= \frac{1}{0.56}\bigl[0.8,\ -0.2\bigr],\qquad
\mathbf A^\top\mathbf C_{nn}^{-1}\mathbf A = \frac{0.6}{0.56},\\
\vec g_{\mathrm{GLS}}^\top &= (\mathbf A^\top\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^\top\mathbf C_{nn}^{-1}
= \frac{1}{0.6}\bigl[0.8,\ -0.2\bigr] = \left[+\frac{4}{3},\ -\frac{1}{3}\right].
\end{aligned}$$

The optimal weights are roughly $[+1.333, -0.333]^\top$ (summing to $1$), subtracting common-mode noise to push the estimation variance below single-mic variance $1.0$ down to $0.56 / 0.6 = 14/15 \approx 0.933$.

**2. Wiener–Hopf Orthogonality Principle and MVDR + Post-Filter Equivalence**

For a random target $s$ (variance $\phi_s$) and multichannel observation $\vec x$ with cross-correlation $\vec r_{xs} = \mathbb{E}[\vec x s^*]$, expanding the mean-square error gives:

$$\begin{aligned}
\mathrm{MSE}(\vec w) &= \mathbb{E}\bigl[\lvert s - \vec w^H\vec x\rvert^2\bigr]\\
&= \phi_s - \vec w^H\vec r_{xs} - \vec r_{xs}^H\vec w + \vec w^H\mathbf R_{xx}\vec w.
\end{aligned}$$

Setting $\nabla_{\vec w^*}\mathrm{MSE} = -\vec r_{xs} + \mathbf R_{xx}\vec w = \vec 0$ via Eq. (0-30) yields the **Wiener–Hopf solution** $\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}\vec r_{xs}$ and the **orthogonality principle** (optimal residual is orthogonal to the observation space).

Now specialize to a single target plus uncorrelated interference-and-noise $\vec x = \vec a s + \vec n$. Writing total interference-plus-noise covariance uniformly as $\mathbf R_{nn}$ gives $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$ and $\vec r_{xs} = \phi_s\vec a$. Letting $\beta \triangleq \vec a^H\mathbf R_{nn}^{-1}\vec a$, verify the MVDR output SINR from Eq. (0-33): $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$ satisfies distortionless gain $\vec w_{\mathrm{MVDR}}^H\vec a = 1$ (output target power $\phi_s$) with output noise power $P_{\min}^{\mathrm{MVDR}} = 1/\beta$, so $\mathrm{SINR}_{\mathrm{MVDR}} = \phi_s / (1/\beta) = \phi_s\beta$.

Matching Eq. (0-23)'s Woodbury lemma with $\mathbf A = \mathbf R_{nn}$, $\mathbf U = \vec a$, $\mathbf C = [\phi_s]$ ($\mathbf C^{-1} = \phi_s^{-1}$), and $\mathbf V = \vec a^H$ gives $\mathbf R_{xx}^{-1}$ and then $\mathbf R_{xx}^{-1}\vec a$:

$$\begin{aligned}
\mathbf R_{xx}^{-1} &= \bigl(\mathbf R_{nn} + \phi_s\vec a\vec a^H\bigr)^{-1}\\
&= \mathbf R_{nn}^{-1} - \mathbf R_{nn}^{-1}\vec a\bigl(\phi_s^{-1} + \vec a^H\mathbf R_{nn}^{-1}\vec a\bigr)^{-1}\vec a^H\mathbf R_{nn}^{-1}\\
&= \mathbf R_{nn}^{-1} - \frac{\phi_s\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{1 + \phi_s\beta},\\
\mathbf R_{xx}^{-1}\vec a
&= \left(1 - \frac{\phi_s\beta}{1+\phi_s\beta}\right)\mathbf R_{nn}^{-1}\vec a
= \frac{\mathbf R_{nn}^{-1}\vec a}{1 + \phi_s\beta}.
\end{aligned}$$

Multiplying both sides by $\phi_s$ and inserting $\beta/\beta$ to factor out $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$:

$$\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}(\phi_s\vec a) = \frac{\phi_s\beta}{1 + \phi_s\beta}\cdot\frac{\mathbf R_{nn}^{-1}\vec a}{\beta} = \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1 + \mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},$$

which proves the classic decomposition: the multichannel Wiener filter factors identically into a **distortionless MVDR spatial beamformer cascaded with a real scalar Wiener post-filter** ([Chapter 5 §5.5.1](05_beamforming.md#sec-5-5-1)):

$$\begin{aligned}
\vec w_{\mathrm{W}} &= \mathbf R_{xx}^{-1}\vec r_{xs},\\
\mathbb{E}\!\bigl[(s - \vec w_{\mathrm{W}}^H\vec x)\vec x^H\bigr] &= \vec 0^\top,\\
\mathrm{MMSE} &= \phi_s - \vec r_{xs}^H\mathbf R_{xx}^{-1}\vec r_{xs},\\
\vec w_{\mathrm{W}} &= \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1 + \mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},\\
\mathrm{SINR}_{\mathrm{MVDR}} &= \phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a.
\end{aligned}\tag{0-42}$$

**3. Kalman Filter and Joseph Stabilized Covariance Update** ([Chapter 6 §6.6.5](06_aec.md#sec-6-6-5) and [Chapter 9 §9.2](09_source-tracking.md#sec-9-2))

**Prerequisite Refresher: 1D Scalar Kalman "Precision Addition" Warm-Up**. Before stepping into matrix recursions, consider fusing two independent noisy scalar estimates of the same static position: prior prediction $\hat s^-$ (variance $P^-$) and new sensor measurement $z$ (variance $R$). Inverse variances ($1/P^-$ and $1/R$) measure each source's **information precision**; weighting **inversely by variance (proportionally to precision)** gives:

$$\begin{aligned}
K &= \frac{1/R}{1/P^- + 1/R} = \frac{P^-}{P^- + R},\\
\hat s^+ &= (1 - K)\hat s^- + K z = \hat s^- + K(z - \hat s^-).
\end{aligned}$$

Applying uncorrelated variance addition (Eq. (0-3)) verifies precision addition directly:

$$P^+ = (1 - K)^2 P^- + K^2 R = \frac{R^2 P^- + (P^-)^2 R}{(P^- + R)^2} = \frac{P^- R}{P^- + R} \;\Longrightarrow\; \frac{1}{P^+} = \frac{1}{P^-} + \frac{1}{R}.$$

Check both limits: when the sensor is razor-sharp ($R \to 0$), $K \to 1$ (trust the new reading); when the sensor is very noisy ($R \to \infty$), $K \to 0$ (stick with the prediction), and fused precision always exceeds either source alone. The matrix Kalman filter generalizes this exact precision-addition law to vector states.

Consider a linear-Gaussian state-space model with transition $\vec s_t = \mathbf F\vec s_{t-1} + \vec w_t$ ($\vec w_t \sim \mathcal N(\vec 0, \mathbf Q)$) and observation $\vec z_t = \mathbf H\vec s_t + \vec v_t$ ($\vec v_t \sim \mathcal N(\vec 0, \mathbf R)$), where process noise, measurement noise, and prior errors are mutually independent. Four steps derive the entire recursion cleanly:

1. **Time prediction and prior error**: Predicting $\hat{\vec s}_{t|t-1} = \mathbf F\hat{\vec s}_{t-1|t-1}$ gives prior error $\tilde{\vec s}_{t|t-1} = \vec s_t - \hat{\vec s}_{t|t-1} = \mathbf F\tilde{\vec s}_{t-1|t-1} + \vec w_t$. Independence between $\vec w_t$ and past error eliminates cross terms, giving prior covariance $\mathbf P_{t|t-1} = \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q$.
2. **Innovation and error under an arbitrary gain $\mathbf K$**: The innovation $\vec\nu_t = \vec z_t - \mathbf H\hat{\vec s}_{t|t-1} = \mathbf H\tilde{\vec s}_{t|t-1} + \vec v_t$ has covariance $\mathbf S_t = \mathbb{E}[\vec\nu_t\vec\nu_t^\top] = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$. For **any** linear gain $\mathbf K$, updating $\hat{\vec s}_{t|t} = \hat{\vec s}_{t|t-1} + \mathbf K\vec\nu_t$ leaves posterior error:
   $$\begin{aligned}
   \tilde{\vec s}_{t|t} &= \vec s_t - \hat{\vec s}_{t|t}\\
   &= \tilde{\vec s}_{t|t-1} - \mathbf K(\mathbf H\tilde{\vec s}_{t|t-1} + \vec v_t)\\
   &= (\mathbf I - \mathbf K\mathbf H)\tilde{\vec s}_{t|t-1} - \mathbf K\vec v_t.
   \end{aligned}$$
3. **Joseph stabilized covariance and term-by-term expansion**: Taking $\mathbf P_{t|t}(\mathbf K) = \mathbb{E}[\tilde{\vec s}_{t|t}\tilde{\vec s}_{t|t}^\top]$ and using independence of $\tilde{\vec s}_{t|t-1}$ and $\vec v_t$ yields the **Joseph form** (a sum of two positive-semidefinite congruences); multiplying out and grouping $\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$ gives:

   $$\begin{aligned}
   \mathbf P_{t|t}(\mathbf K)
   &= (\mathbf I - \mathbf K\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K\mathbf H)^\top + \mathbf K\mathbf R\mathbf K^\top\\
   &= \mathbf P_{t|t-1} - \mathbf K\mathbf H\mathbf P_{t|t-1}\\
   &\quad - \mathbf P_{t|t-1}\mathbf H^\top\mathbf K^\top + \mathbf K\mathbf S_t\mathbf K^\top.
   \end{aligned}$$

4. **Completing the matrix square for the optimal gain (no matrix calculus required)**: Assuming $\mathbf S_t \succ \mathbf 0$, define the candidate gain $\mathbf K_t \triangleq \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$, which satisfies $\mathbf K_t\mathbf S_t = \mathbf P_{t|t-1}\mathbf H^\top$ and $\mathbf S_t\mathbf K_t^\top = \mathbf H\mathbf P_{t|t-1}$. Subtracting and adding $\mathbf K_t\mathbf S_t\mathbf K_t^\top$ in Step 3 completes the matrix square directly:

   $$\begin{aligned}
   \mathbf P_{t|t}(\mathbf K)
   &= \mathbf P_{t|t-1} - \mathbf K\mathbf S_t\mathbf K_t^\top
   - \mathbf K_t\mathbf S_t\mathbf K^\top + \mathbf K\mathbf S_t\mathbf K^\top\\
   &= \mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\\
   &\quad + \bigl(\mathbf K\mathbf S_t\mathbf K^\top - \mathbf K\mathbf S_t\mathbf K_t^\top
   - \mathbf K_t\mathbf S_t\mathbf K^\top + \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr)\\
   &= \bigl(\mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr)\\
   &\quad + (\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top.
   \end{aligned}$$

   Because $\mathbf S_t \succ \mathbf 0$, the final term $(\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top \succeq \mathbf 0$ is always positive semidefinite (every diagonal variance entry and the trace are non-negative) and vanishes if and only if $\mathbf K = \mathbf K_t$. Thus $\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$ simultaneously minimizes total MSE and every individual state variance.

Collecting the full Kalman recursion:

$$\begin{aligned}
\hat{\vec s}_{t|t-1} &= \mathbf F\hat{\vec s}_{t-1|t-1},\\
\mathbf P_{t|t-1} &= \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q,\\
\vec\nu_t &= \vec z_t - \mathbf H\hat{\vec s}_{t|t-1},\qquad
\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R,\\
\mathbf K_t &= \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1},\\
\hat{\vec s}_{t|t} &= \hat{\vec s}_{t|t-1} + \mathbf K_t\vec\nu_t,\\
\mathbf P_{t|t} &= (\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K_t\mathbf H)^\top\\
&\quad + \mathbf K_t\mathbf R\mathbf K_t^\top.
\end{aligned}\tag{0-43}$$

Why prefer the Joseph form over the textbook shorthand $(\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}$? The shorthand relies on exact cancellation of $-\mathbf P_{t|t-1}\mathbf H^\top\mathbf K_t^\top + \mathbf K_t\mathbf S_t\mathbf K_t^\top = \mathbf 0$ when $\mathbf K_t\mathbf S_t = \mathbf P_{t|t-1}\mathbf H^\top$. Under fixed-point quantization or approximate gains $\tilde{\mathbf K}_t$, that cancellation fails—the shorthand loses symmetry and can produce negative eigenvalues, whereas the Joseph form stays symmetric positive semidefinite (Bucy & Joseph 1968; see `E00-14`). For complex frequency-domain Kalman AEC ([Chapter 6 §6.6.5](06_aec.md#sec-6-6-5)), simply replace every $^\top$ in Eq. (0-43) with $^H$.

![Figure 87 Wirtinger projected gradient descent, complex Gaussian circularity vs. real-bin non-circularity, and Kalman Joseph covariance recursion](../figures_en/fig87_wirtinger_probability_bayesian.png)

Figure 87 visualizes `E00-11`, `E00-13`, and `E00-14`, matching the optimization and statistical derivations of §0.4–§0.5 panel by panel:

- **Panel (a) Frost projected Wirtinger gradient descent**: Starting from equal-weight delay-and-sum under Eq. (0-34), both step sizes converge rapidly within 10 steps toward the `E00-11` MVDR floor $7/19 \approx 0.368$ (below purple dash-dot hard-null LCMV power $3/8 = 0.375$). Here $\lambda_{\max} = 19/3$, stability limit is $6/19 \approx 0.3158$, and one-step optimum is $3/19 \approx 0.1579$, so green dashed $\mu = 0.16$ practically reaches the minimum on step 1.
- **Panel (b) Proper vs. improper complex Gaussian ($2\sigma$ contours)**: Blue dots and solid circle show Proper samples ($\lvert C_{zz}\rvert = 0$); red triangles and dashed ellipse show improper samples ($\lvert C_{zz}\rvert \approx 0.721$). Closed contours mark Mahalanobis radius $d = 2$ ($d^2 = 4$, theoretical 2D coverage $1 - e^{-2} \approx 86.5\%$).
- **Panel (c) Real white-noise $8$-point unitary DFT endpoint non-circularity**: All $8$ bins share variance $1.0$ (blue bars), whereas pseudo-variance magnitude (orange bars) equals $1.0$ strictly at DC ($k = 0$) and Nyquist ($k = 4$), highlighting their real-Gaussian nature.
- **Panel (d) Kalman prediction–innovation–Joseph covariance recursion**: Despite noisy single-frame variance $R = 3.0$ (blue dotted) and prior variance climbing near $6.0$ (orange dashed), Joseph updating drops position variance from $(\mathbf P_{1|0})_{11} = 5.000$ down to $(\mathbf P_{1|1})_{11} = 1.875$ on step 1 (solid green), settling near $2.0$.

Nonlinear state tracking (EKF / UKF / particle filtering / PHD), discrete Markov chains, Hungarian bipartite assignment, Mahalanobis $\chi^2$ gating, and statistical confidence bounds are collected in [Appendix C §18.5.2](18_appendix-advanced-math.md#sec-18-5-2)–[§18.5.4](18_appendix-advanced-math.md#sec-18-5-4).

<a name="sec-0-5-4"></a>

#### 0.5.4 3D Diffuse-Field Spatial Coherence and $\operatorname{sinc}$ Derivation

When modeling reverberant room noise ([Chapter 5 §5.1](05_beamforming.md#sec-5-1) and [Chapter 14 §14.8](14_spatial-wearable-arrays.md#sec-14-8)), a 3D isotropic diffuse field treats ambient sound as a superposition of uncorrelated equal-power plane waves arriving uniformly from every solid angle $\Omega = (\vartheta, \alpha)$ on the unit sphere $S^2$. Why does the spatial coherence between two omnidirectional microphones separated by $d = \|\vec r_i - \vec r_j\|_2$ at wavenumber $\kappa = 2\pi f/c$ simplify to a $\operatorname{sinc}$ function?

First picture the spherical area element $\mathrm{d}\Omega = \sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha$: at colatitude $\vartheta$, the horizontal circle of latitude has radius $\sin\vartheta$, so a small azimuthal step traces arc length $\sin\vartheta\,\mathrm{d}\alpha$; multiplying by the meridian step $\mathrm{d}\vartheta$ gives the surface patch area, integrating over the whole sphere to $\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi\sin\vartheta\,\mathrm{d}\vartheta = 4\pi$.

Because a 3D diffuse field arrives isotropically with equal power from every direction and has no preferred axis, we may choose the spherical north pole $+z$ directly along the line connecting the two microphones. A single plane wave at colatitude $\vartheta$ then produces inter-microphone phase factor $e^{\mathrm{j}\kappa d\cos\vartheta}$. Because plane waves from distinct directions $\Omega \neq \Omega'$ are statistically uncorrelated, all cross-direction terms vanish inside $\mathbb{E}[x_1 x_2^*]$, leaving only same-direction phase factors weighted uniformly by $1/(4\pi)$; normalizing by single-mic power turns spatial coherence into the unit-sphere average of $e^{\mathrm{j}\kappa d\cos\vartheta}$. Substituting $x = \cos\vartheta$ ($\mathrm{d}x = -\sin\vartheta\,\mathrm{d}\vartheta$, mapping $\vartheta = 0 \to \pi$ onto $x = +1 \to -1$ and canceling the minus sign when flipping limits) gives:

$$\begin{aligned}
\gamma_{\mathrm{3D}}(f)
&= \frac{1}{4\pi}\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi e^{\mathrm{j}\kappa d\cos\vartheta}\sin\vartheta\,\mathrm{d}\vartheta\\
&= \frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}\kappa d x}\,\mathrm{d}x
= \frac{1}{2}\left[\frac{e^{\mathrm{j}\kappa d x}}{\mathrm{j}\kappa d}\right]_{-1}^{1}\\
&= \frac{e^{\mathrm{j}\kappa d} - e^{-\mathrm{j}\kappa d}}{2\mathrm{j}\kappa d}
= \frac{\sin(\kappa d)}{\kappa d}\\
&= \operatorname{sinc}\!\left(\frac{2fd}{c}\right)\qquad
\left(\operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}\right).
\end{aligned}\tag{0-44}$$

Verify the final substitution explicitly: plugging in $\kappa = 2\pi f/c$ gives $\kappa d = \frac{2\pi f d}{c} = \pi\left(\frac{2fd}{c}\right)$, so $\frac{\sin(\kappa d)}{\kappa d} = \frac{\sin(\pi u)}{\pi u} = \operatorname{sinc}(u)$ with $u = 2fd/c$. Watch out for a classic Python coding bug: NumPy's `np.sinc(u)` uses this exact normalized $\frac{\sin(\pi u)}{\pi u}$ convention, so pass `np.sinc(2 * f * d / c)` directly—avoid multiplying an extra $\pi$ as `np.sinc(kappa * d)`, which shifts the first zero down to $1/\pi$ of its true frequency.

Check physical limits: as $d \to 0$ or $f \to 0$, $\gamma_{\mathrm{3D}} \to 1$ (long low-frequency waves arrive nearly in phase across nearby microphones, making diffuse noise strongly correlated); the first spatial zero occurs right at half-wavelength spacing $d = \lambda/2$ ($\kappa d = \pi$).

**Three-frequency $d = 4\ \mathrm{cm}$ diffuse-field check** ($c = 343\ \mathrm{m/s}$, dimensionless $u = 2fd/c$):

- **Low frequency $f = 500\ \mathrm{Hz}$**: $u = \frac{2\times 500\times 0.04}{343} \approx 0.1166$, $\gamma_{\mathrm{3D}} = \frac{\sin(0.1166\pi)}{0.1166\pi} \approx +0.978$—low-frequency ambient hum is nearly identical at both mics, resisting simple delay-and-sum suppression.
- **Mid frequency $f = 2000\ \mathrm{Hz}$**: $u \approx 0.4665$, $\gamma_{\mathrm{3D}} \approx +0.678$—coherence drops noticeably so spatial filtering starts paying off.
- **Half-wavelength zero $f = 4287.5\ \mathrm{Hz}$**: $u = 1.000$, $\gamma_{\mathrm{3D}} = \frac{\sin\pi}{\pi} = 0$—diffuse noise decorrelates completely for the first time before entering negative-coherence oscillations above this frequency.

![Figure 133 3D isotropic diffuse-field sinc and 2D cylindrical-field J0 spatial coherence](../figures_en/fig133_diffuse_coherence_sinc_j0.png)

Read Figure 133 along the normalized spacing axis $2fd/c = 2d/\lambda$ (alongside the $d = 4\ \mathrm{cm}$ frequency scale) to compare two classic diffuse-noise models:

- **3D spherical isotropic field $\operatorname{sinc}(2fd/c)$ (solid curve)**: Starts near $+1$ at low frequencies, crosses zero cleanly at $2d/\lambda = 1$ ($d = \lambda/2$), and decays as $1/(\kappa d)$.
- **2D horizontal cylindrical field $J_0(\kappa d)$ (dashed curve; Bessel derivation in [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1))**: Because energy stays concentrated in the horizontal plane, its first zero arrives earlier at $\kappa d \approx 2.405$ ($d \approx 0.383\lambda$) and its high-frequency sidelobes decay more slowly.

> **Gate 2C Station Check-In**: Congratulations—you have completed all five core math stations! You now hold every tool required for [Chapters 7–10](07_wpe-dereverberation.md) (WPE dereverberation, speech separation, source tracking, and embedded engineering) plus [Chapter 11](11_selection-guide.md). Consult [Appendix C: Advanced Mathematical Toolbox](18_appendix-advanced-math.md) on demand when studying [Chapters 12–15](12_acoustic-imaging.md) or `[★★★ Specialized]` sections.

---

<a name="sec-0-6"></a>

### 0.6 Book-Wide Mathematical Lookup Index and Foundation Exercises

<a name="sec-0-6-1"></a>

#### 0.6.1 Mathematical Dependency Map for Chapters 1–15 and Appendices A–B

Readers who already know parts of linear algebra or statistics can jump straight into Chapters 1–15 and Appendices A–B and use the table below to locate any prerequisite section or equation in this chapter (§0.1–§0.5) or [Appendix C](18_appendix-advanced-math.md) (§18.1–§18.6):

| Chapter | Core Acoustic & DSP Algorithms | Prerequisite Sections & Equations Here | Frequent Math Mistakes & Numerical Traps |
|---|---|---|---|
| [Chapter 1](01_problem-definition.md) ([Binaural Localization Cues](01_problem-definition.md#sec-1-2)) | Coherent multi-mic summation, SNR gain, and binaural localization cues | **Gate 1A**: §0.1.1 basic geometry; §0.1.2 Eqs. (0-2)–(0-3) decibels, elementary expectation, and uncorrelated variance addition (correlated noise coloring is in §0.2.5) | Mixing $20\log_{10}$ amplitude with $10\log_{10}$ uncorrelated noise power; treating raw $P_u$ with DC offset as noise variance |
| [Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2), [§2.5](02_basics-signal-model.md#sec-2-5), [§2.6](02_basics-signal-model.md#sec-2-6) | Near/far-field boundary, plane-wave Dirichlet kernel, STFT, and diffuse coloring | **Gate 1B**: §0.2.1 Eq. (0-7) Fresnel expansion; §0.2.2 Eqs. (0-9)–(0-10); §0.2.4 Eq. (0-15) COLA; §0.2.5 Eq. (0-19) noise coloring; advanced [§18.2.3](18_appendix-advanced-math.md#sec-18-2-3) Eq. (18-4) | Flipping the negative delay-phase sign at positive frequencies; double full-Hann windowing at $50\%$ overlap creating amplitude ripple |
| [Chapter 3 §3.2](03_array-geometry.md#sec-3-2), [§3.3](03_array-geometry.md#sec-3-3) | Aperture resolution, spatial aliasing, baseline calibration, and sparse coarrays | **Core (Gate 1B)**: §0.1.1, §0.2.1, and §0.2.2 Eq. (0-9) grating lobes. **Advanced §3.3.2**: §0.3.3 SVD; §0.3.5 Vandermonde; [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) Eq. (18-7) coarray | Mixing 2D/3D angle origins; writing $\mathbf B^H$ instead of $\mathbf B^\top$ in $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ |
| [Chapter 4 §4.2](04_doa-estimation.md#sec-4-2), [§4.4](04_doa-estimation.md#sec-4-4), [§4.6](04_doa-estimation.md#sec-4-6), [§4.7](04_doa-estimation.md#sec-4-7), [§4.8](04_doa-estimation.md#sec-4-8) | GCC-PHAT, SRP-PHAT, Chan/LM localization, Capon, MUSIC/Root-MUSIC/ESPRIT, sparse DOA, and MDL | **Gate 2A** (plus §0.4.3/§0.5.2): §0.2.3 Eq. (0-14); §0.3.1 Eq. (0-20); §0.4.2 Capon; §0.4.3 Eq. (0-35) LM; §0.5.2 Eq. (0-40) CRLB/MDL; advanced [§18.2](18_appendix-advanced-math.md#sec-18-2), [§18.3.1](18_appendix-advanced-math.md#sec-18-3-1) TLS/perturbation, [§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) $\ell_1$, [§18.6.1](18_appendix-advanced-math.md#sec-18-6-1) $J_n$ | Coherent strong reflections collapsing source-covariance rank so MUSIC misses peaks; sample subspace degeneracy when $L < M$ |
| [Chapter 5 §5.4](05_beamforming.md#sec-5-4), [§5.8](05_beamforming.md#sec-5-8) | DSB, superdirective loading, MVDR, LCMV, Frost/GSC, MWF, and spherical beamforming | **Gate 2B**: §0.2.5 Eq. (0-18); §0.3.6 Eq. (0-28) GEV; §0.4.2 Eq. (0-33) LCMV & Eq. (0-34) Frost; §0.5.4 Eq. (0-44); advanced [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) SOCP/SDP, [§18.6.2](18_appendix-advanced-math.md#sec-18-6-2)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3) Eqs. (18-20)–(18-21) | Forgetting complex conjugation on LCMV constraint right-hand sides; inverting low-frequency compact arrays without loading and destroying WNG |
| [Chapter 6 §6.1](06_aec.md#sec-6-1), [§6.2](06_aec.md#sec-6-2), [§6.6](06_aec.md#sec-6-6) | LMS/NLMS, FDAF, affine projection, RLS, and Kalman AEC | **Gate 2B**: §0.2.3 Eq. (0-13) zero-padded convolution; §0.3.4 Eq. (0-23) Woodbury; §0.3.5 circulant matrices; §0.4.1 Eq. (0-30); §0.5.3 Eq. (0-43); advanced [§18.2.4](18_appendix-advanced-math.md#sec-18-2-4) polyphase/Noble | Omitting gradient constraint zeroing in FDAF (circular aliasing); failing to freeze adaptation during double-talk so near-end speech corrupts the filter |
| [Chapter 7 §7.1](07_wpe-dereverberation.md#sec-7-1), [§7.2](07_wpe-dereverberation.md#sec-7-2), [§7.3](07_wpe-dereverberation.md#sec-7-3), [§7.4](07_wpe-dereverberation.md#sec-7-4), [§7.6](07_wpe-dereverberation.md#sec-7-6) | Offline/online multichannel WPE dereverberation and MINT inverse filtering | **Gate 2C**: §0.3.4 Woodbury; §0.5.1 Eq. (0-38); §0.5.3 Eq. (0-41); advanced [§18.2.2](18_appendix-advanced-math.md#sec-18-2-2) Eq. (18-3) Bézout coprimeness, [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) Kronecker, [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) Eq. (18-11) MM | Letting silent-frame variance $\lambda_{nf}\to 0$ divide by zero without a floor; ignoring the real-Gaussian $1/2$ factor at DC/Nyquist |
| [Chapter 8 §8.3](08_speech-separation.md#sec-8-3), [§8.6](08_speech-separation.md#sec-8-6) | AuxIVA, ILRMA, cACGMM/GSS spatial mixtures, PIT, and SI-SDR | §0.3.1 Eq. (0-20) SI-SDR; advanced [§18.4.1](18_appendix-advanced-math.md#sec-18-4-1) Eq. (18-8) matrix log-det, [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) Eq. (18-11) MM, [§18.5.1](18_appendix-advanced-math.md#sec-18-5-1)–[§18.5.3](18_appendix-advanced-math.md#sec-18-5-3) Eq. (18-12)/cACG/Eq. (18-15) | Frequency-bin permutation mismatch scrambling reconstructed spectra; greedy block stitching swapping speakers across silence |
| [Chapter 9 §9.2](09_source-tracking.md#sec-9-2), [§9.3](09_source-tracking.md#sec-9-3) | Kalman/EKF/UKF/IMM, particle filtering, vMF, PHD, and multi-target GNN association | §0.5.3 Eq. (0-43) Joseph; advanced [§18.1.2](18_appendix-advanced-math.md#sec-18-1-2)–[§18.1.3](18_appendix-advanced-math.md#sec-18-1-3) Eq. (18-2) $\mathrm{SO}(3)$/SLERP, [§18.5.2](18_appendix-advanced-math.md#sec-18-5-2)–[§18.5.4](18_appendix-advanced-math.md#sec-18-5-4) Eqs. (18-13)–(18-16) | Losing positive definiteness under quantization with shorthand $(\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P$; forgetting shortest-arc wrapping across $\pm 180^\circ$ |
| [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2), [§10.4](10_engineering-practice.md#sec-10-4) | Sampling-rate offset (SRO), fixed-point SQNR dynamic range, and RTF budgeting | §0.1.2 Eqs. (0-2), (0-4) dB & SQNR; §0.2.4 hop buffering; §0.3.3 conditioning; advanced [§18.2.3](18_appendix-advanced-math.md#sec-18-2-3)–[§18.2.4](18_appendix-advanced-math.md#sec-18-2-4) fractional delay & polyphase/Noble | Dividing RTF by frame length $N/f_s$ instead of hop duration $H/f_s$; confusing framewise dB averaging with pooled-energy dB |
| [Chapter 11 §11.3](11_selection-guide.md#sec-11-3), [§11.5](11_selection-guide.md#sec-11-5) | Joint geometry/algorithm selection, Pareto fronts, and statistical acceptance tests | §0.2.1 Fraunhofer distance $r_{\mathrm{F}} = 2D^2/\lambda$; §0.2.2 Eq. (0-9) resolution $\lambda/D$; §0.3.3 Tikhonov trade-off; advanced [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2) Pareto, [§18.5.4](18_appendix-advanced-math.md#sec-18-5-4) Eq. (18-16) Wilson & Bonferroni | Mistaking scenario-weight shifts for real algorithmic gains; using Wald intervals on zero-failure small samples to claim zero risk |
| [Chapter 12 §12.5](12_acoustic-imaging.md#sec-12-5), [§12.7](12_acoustic-imaging.md#sec-12-7) | Dirty beamforming map, PSF, DAMAS, NNLS, and CSM fitting | [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) Eqs. (18-6)–(18-7) vectorization; [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) Eq. (18-9) NNLS/DAMAS & SDP Schur LMI (gridless ANM) | Clipping negative unconstrained LS entries to zero as a fake NNLS solution; reporting uncalibrated power maps as $\mathrm{dB\ SPL}$ |
| [Chapter 13 §13.3](13_distributed-enhancement.md#sec-13-3), [§13.12](13_distributed-enhancement.md#sec-13-12) | Centralized/distributed multichannel Wiener filtering (DANSE) and GEV compression | §0.3.1 projection & subspaces (lossless theorem derived in [Chapter 13 §13.6](13_distributed-enhancement.md#sec-13-6)); §0.3.6 Eqs. (0-27)–(0-28) joint diagonalization; §0.5.3 Eq. (0-42) Wiener | Asynchronous node SRO breaking cross-node coherence; broadcasting fewer compressed channels than target subspace rank |
| [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2), [§14.6](14_spatial-wearable-arrays.md#sec-14-6) | FOA/HOA, ACN/SN3D/N3D, DirAC, BSM-MagLS binaural matching, and head tracking | §0.2.5 Eq. (0-18); advanced [§18.1](18_appendix-advanced-math.md#sec-18-1) Eqs. (18-1)–(18-2) SOFA/inverse head rotation/SLERP, [§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) Eq. (18-10) MagLS, [§18.6.2](18_appendix-advanced-math.md#sec-18-6-2)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3) Eqs. (18-20)–(18-21) | Dropping the transpose $\mathbf R^\top$ in passive head tracking; inverting open-sphere modal nulls at $\kappa R = \pi$ and blowing up sensor noise |
| [Chapter 15 §15.2](15_target-extraction-diarization.md#sec-15-2), [§15.3](15_target-extraction-diarization.md#sec-15-3), [§15.4](15_target-extraction-diarization.md#sec-15-4) | Conditional target extraction, near-field distance bubble, log-odds fusion, and DER | §0.2.1 Eq. (0-7) near-field curvature; §0.3.1 Eq. (0-20) SI-SDR zero-target singularity; §0.5.1 Eq. (0-36) log-odds/Sigmoid; advanced [§18.5.3](18_appendix-advanced-math.md#sec-18-5-3) Eq. (18-15) | Evaluating standard SI-SDR on silent target segments ($\vec 0/\lVert\vec 0\rVert_2$ undefined); assuming valid $\mathrm{DER}$ cannot exceed $100\%$ |
| [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1), [§16.3](16_appendix-symbols-math.md#sec-16-3) | Master symbol table, signed DFT frequency axis, WLS/GLS, and loading scale invariance | §0.2.3 Eq. (0-11) `fftfreq`; §0.3.3 Eqs. (0-21)–(0-22) pseudoinverse/TSVD/ridge; §0.5.3 Eq. (0-41) Gauss–Markov WLS | Reading upper DFT bins $k > N/2$ as positive frequencies above Nyquist; rescaling covariance without rescaling absolute diagonal loading |
| [Appendix B §17.4](17_appendix-guide.md#sec-17-4), [§17.5](17_appendix-guide.md#sec-17-5) | Study guide, engineering troubleshooting cards, formula sheet, and room simulation | All conservation checks in §0.1–§0.5 and [Appendix C](18_appendix-advanced-math.md) (condition number, energy conservation, orthogonal residual, Hermitian PSD, and phase slope) | Debugging solely by listening or end-to-end scores while skipping intermediate physical conservation and subspace assertions |

When debugging unexpected algorithm behavior, follow a three-step diagnostic order—"conservation laws first $\to$ matrix spectrum second $\to$ statistical assumptions last": verify Parseval energy (Eq. (0-12)) and COLA normalization (Eq. (0-15)) for framing/filtering; inspect minimum Hermitian eigenvalues and $\kappa_2$ for matrix inversions and subspaces; and check complex pseudo-covariance, Mahalanobis gating, and Joseph covariance symmetry for likelihood and tracking routines.

<a name="sec-0-6-2"></a>

#### 0.6.2 Classic Mathematical and Acoustic Signal Processing References

The definitions, theorems, and derivations in this chapter (§0.1–§0.5) and [Appendix C](18_appendix-advanced-math.md) (§18.1–§18.6) rest on the following foundational papers and textbooks:

- Wirtinger, W., *Zur formalen Theorie der Funktionen von mehr komplexen Veränderlichen*, *Mathematische Annalen* 97, 1927, pp. 357–375; and Brandwood, D. H., *A Complex Gradient Operator and Its Application in Adaptive Array Theory*, *IEE Proceedings F* 130(1), 1983, pp. 11–16: establish the complex Wirtinger differential operators and constrained beamforming calculus of §0.4 and [§18.4](18_appendix-advanced-math.md#sec-18-4).
- Horn, R. A. and Johnson, C. R., *Matrix Analysis* (2nd ed.), Cambridge University Press, 2012; Golub, G. H. and Van Loan, C. F., *Matrix Computations* (4th ed.), Johns Hopkins University Press, 2013; and Sidiropoulos, N. D. and Bro, R., *On the Uniqueness of Multilinear Decomposition of N-Way Arrays*, *Journal of Chemometrics* 14(3), 2000, pp. 229–239: cover the four fundamental subspaces, QR/SVD perturbation bounds, Woodbury identity, Schur complements, structured matrices, $\mathrm{SO}(3)$ rotations, Rayleigh quotients, and Kronecker/Khatri–Rao products in §0.2.5, §0.3, [§18.1](18_appendix-advanced-math.md#sec-18-1), and [§18.3](18_appendix-advanced-math.md#sec-18-3).
- Oppenheim, A. V. and Schafer, R. W., *Discrete-Time Signal Processing* (3rd ed.), Pearson, 2009; Griffin, D. W. and Lim, J. S., *Signal Estimation from Modified Short-Time Fourier Transform*, *IEEE TASSP* 32(2), 1984, pp. 236–243; and Smith, J. O., *Spectral Audio Signal Processing*, W3K Publishing (CCRMA), 2011: cover sampling, DFT/STFT leakage, COLA/WOLA reconstruction, Z-transform poles/zeros, and fractional-delay filtering in §0.2 and [§18.2](18_appendix-advanced-math.md#sec-18-2).
- Schreier, P. J. and Scharf, L. L., *Statistical Signal Processing of Complex-Valued Data: The Theory of Improper and Noncircular Signals*, Cambridge University Press, 2010: rigorously establishes covariance vs. pseudo-covariance, Proper/circular complex Gaussians, and real-endpoint DFT non-circularity in §0.5.1.
- Kay, S. M., *Fundamentals of Statistical Signal Processing: Estimation Theory* (Vol. 1), Prentice Hall, 1993; Stoica, P. and Nehorai, A., *MUSIC, Maximum Likelihood, and Cramér–Rao Bound*, *IEEE TASSP* 37(5), 1989, pp. 720–741 (and *Performance Study of Conditional and Unconditional Direction-of-Arrival Estimation*, *IEEE TASSP* 38(10), 1990, pp. 1783–1795); Wax, M. and Kailath, T., *Detection of Signals by Information Theoretic Criteria*, *IEEE TASSP* 33(2), 1985, pp. 387–392; Bucy, R. S. and Joseph, P. D., *Filtering for Stochastic Processes with Applications to Guidance*, Interscience, 1968; and Wilson, E. B., *Probable Inference, the Law of Succession, and Statistical Inference*, *Journal of the American Statistical Association* 22(158), 1927, pp. 209–212: establish the Slepian–Bangs FIM, CRLB, AIC/MDL, Gauss–Markov WLS, Wiener orthogonality, Joseph covariance recursion, and Wilson confidence intervals in §0.5.2–§0.5.3 and [§18.5.4](18_appendix-advanced-math.md#sec-18-5-4).
- Kuhn, H. W., *The Hungarian Method for the Assignment Problem*, *Naval Research Logistics Quarterly* 2(1–2), 1955, pp. 83–97; Hunter, D. R. and Lange, K., *A Tutorial on MM Algorithms*, *The American Statistician* 58(1), 2004, pp. 30–37; and Févotte, C. and Idier, J., *Algorithms for Nonnegative Matrix Factorization with the $\beta$-Divergence*, *Neural Computation* 23(9), 2011, pp. 2421–2456: establish Hungarian assignment ([§18.5.3](18_appendix-advanced-math.md#sec-18-5-3)), MM monotonic descent ([§18.4.4](18_appendix-advanced-math.md#sec-18-4-4)), and IS-NMF multiplicative updates ([§18.5.1](18_appendix-advanced-math.md#sec-18-5-1)).
- Williams, E. G., *Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*, Academic Press, 1999; Rafaely, B., *Fundamentals of Spherical Array Processing*, Springer, 2015; Nachbar, C., Zotter, F., Deleflie, E., and Sontacchi, A., *AmbiX — A Suggested Ambisonics Format*, *Ambisonics Symposium*, 2011; and Zotter, F. and Frank, M., *Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*, Springer, 2019: derive cylindrical/spherical Bessel functions, Jacobi–Anger expansion, rigid-sphere Wronskian, spherical harmonic addition theorem, and AmbiX ACN/SN3D standards in §0.5.4 and [§18.6](18_appendix-advanced-math.md#sec-18-6).

<a name="sec-0-6-3"></a>

#### 0.6.3 Overview of the Sixteen Runnable Mathematical Foundation Exercises

The sixteen exercises below (`E00-01`–`E00-16`) cover the core theorems of this chapter (§0.1–§0.5) and [Appendix C](18_appendix-advanced-math.md) (§18.1–§18.6). Each gives its input matrices and test points and uses parameters distinct from the worked examples. Choose an exercise by Gate in the index below and click its ID for the English question. The `--list` command prints the same IDs with Chinese titles. Work the problem on paper, then use the NumPy runner to check your intermediate and final results.

```bash
.venv/bin/python codes/chapters/ch00/chapter00_exercises.py --list
.venv/bin/python codes/chapters/ch00/chapter00_exercises.py --exercise E00-11 --json
```

The index table below tags all sixteen exercises by math station and difficulty tier (keeping all exercise IDs in their canonical order in place; the five problems marked `[★★★ Specialized]` pair with [Appendix C](18_appendix-advanced-math.md) for on-demand study):

| Exercise ID | Math Station | Difficulty Tier | Corresponding Section & Figure |
|---|---|---|---|
| [E00-01](#e00-01) | Gate 1B (with Appendix C 4-frame bridge) | Core Foundation | §0.1.1, §0.2.1 & [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) |
| [E00-02](#e00-02) | Gate 3 `[★★★ Specialized]` | Specialized | [Appendix C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2) (Chapters 9, 14) |
| [E00-03](#e00-03) | Gate 1A / 1B | Core Foundation | §0.1.2, §0.2.2 (Fig. 84a–b, Fig. 129) |
| [E00-04](#e00-04) | Gate 1B | Core Foundation | §0.2.3 (Fig. 84c) |
| [E00-05](#e00-05) | Gate 1B | Core Foundation | §0.2.4 (Fig. 84d, Fig. 130) |
| [E00-06](#e00-06) | Gate 2A | Core Derivation | §0.3.1 (Fig. 85a) |
| [E00-07](#e00-07) | Gate 2A | Core Derivation | §0.3.3 (Fig. 85b–c) |
| [E00-08](#e00-08) | Gate 2A (with Appendix C Schur complement) | Core Derivation | §0.3.4 & [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) (Fig. 85d) |
| [E00-09](#e00-09) | Gate 2A | Core Derivation | §0.3.2, §0.3.6 (Fig. 86a–c, Fig. 131) |
| [E00-10](#e00-10) | Gate 3 `[★★★ Specialized]` | Specialized | [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) (Fig. 86d; Chapters 3, 12) |
| [E00-11](#e00-11) | Gate 2B | Core Derivation | §0.4.1–§0.4.2 (Fig. 87a, Fig. 120) |
| [E00-12](#e00-12) | Gate 3 `[★★★ Specialized]` | Specialized | [Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2), [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) (Chapters 7, 12) |
| [E00-13](#e00-13) | Gate 2C | Core Derivation | §0.5.1–§0.5.2 (Fig. 87b–c) |
| [E00-14](#e00-14) | Gate 2C | Core Derivation | §0.5.3 (Fig. 87d) |
| [E00-15](#e00-15) | Gate 3 `[★★★ Specialized]` | Specialized | [Appendix C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3) (Chapters 8, 9, 15) |
| [E00-16](#e00-16) | Gate 3 `[★★★ Specialized]` | Specialized | [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3) (Chapters 5, 14) |

<a id="e00-01"></a>

#### E00-01: Spherical/AES69 Coordinate Transforms, Direction Cosines, and Second-Order Fresnel Path-Difference Approximation

**Problem.** *First-pass pacing note: on your first pass through Gate 1B, focus on the book Cartesian position $\vec p$, spherical angle $\gamma$ in part (1), and all of part (2)'s Fresnel check; the SH and AES69/SOFA four-frame conversions rely on [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) and can wait until Chapters 5 and 14.*

(1) Given book planar-array coordinates $\theta_{\mathrm{book}} = 30^\circ$, elevation $\phi_{\mathrm{el}} = 45^\circ$, and range $r = 1.5\ \mathrm{m}$, compute the SH counterclockwise azimuth $\alpha$, colatitude $\vartheta$, AES69/SOFA angles $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$, book Cartesian position $\vec p$, and AmbiX/SOFA local Cartesian position $\vec p_{\mathrm{AmbiX}}$; then use the spherical law of cosines to find the spatial angle $\gamma$ to a second direction $(\theta_2, \phi_{\mathrm{el},2}) = (-60^\circ, 0^\circ)$.

(2) At $c = 343\ \mathrm{m/s}$, $f = 3430\ \mathrm{Hz}$, and linear aperture $D = 0.20\ \mathrm{m}$, calculate the Fraunhofer boundary $r_{\mathrm{F}}$, and compare the exact path difference, first-order plane-wave error, and second-order Fresnel phase error for a near-field source at $r = 0.50\ \mathrm{m}$, $\theta = 30^\circ$ arriving at $x_m = +0.10\ \mathrm{m}$.

**Solution.** Applying [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) Eq. (18-1) and Eqs. (0-5)–(0-7) of this chapter:

- **(1) Four-frame bridge and spatial angle**: By Eq. (18-1), $\alpha = 90^\circ - 30^\circ = 60.0^\circ$, $\vartheta = 90^\circ - 45^\circ = 45.0^\circ$, $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}} = -30.0^\circ$, and $\delta_{\mathrm{SOFA}} = \phi_{\mathrm{el}} = +45.0^\circ$. Using $\sin 30^\circ = \frac{1}{2}$, $\cos 30^\circ = \frac{\sqrt{3}}{2}$, and $\sin 45^\circ = \cos 45^\circ = \frac{\sqrt{2}}{2}$:

    $$\begin{aligned}
    \vec u &= \begin{bmatrix}\frac{\sqrt{2}}{2}\cdot\frac{1}{2}\\ \frac{\sqrt{2}}{2}\cdot\frac{\sqrt{3}}{2}\\ \frac{\sqrt{2}}{2}\end{bmatrix}\\
    &= \begin{bmatrix}\frac{\sqrt{2}}{4}\\ \frac{\sqrt{6}}{4}\\ \frac{\sqrt{2}}{2}\end{bmatrix}
    \approx \begin{bmatrix}0.353553\\ 0.612372\\ 0.707107\end{bmatrix},\\
    \vec p &= 1.5\vec u \approx \begin{bmatrix}0.530330\\ 0.918559\\ 1.060660\end{bmatrix}\ \mathrm{m},\\
    \vec u_{\mathrm{AmbiX}} &= \begin{bmatrix}u_y\\ -u_x\\ u_z\end{bmatrix}
    = \begin{bmatrix}\frac{\sqrt{6}}{4}\\ -\frac{\sqrt{2}}{4}\\ \frac{\sqrt{2}}{2}\end{bmatrix}\\
    &\approx \begin{bmatrix}0.612372\\ -0.353553\\ 0.707107\end{bmatrix},\\
    \vec p_{\mathrm{AmbiX}} &= 1.5\vec u_{\mathrm{AmbiX}} \approx \begin{bmatrix}0.918559\\ -0.530330\\ 1.060660\end{bmatrix}\ \mathrm{m}.
    \end{aligned}$$

    Cross-checking from SOFA angles (exact $0.0$ error):

    $$\begin{aligned}
    &\bigl[\cos 45^\circ\cos(-30^\circ),\ \cos 45^\circ\sin(-30^\circ),\ \sin 45^\circ\bigr]^\top\\
    &\quad = \left[\frac{\sqrt{6}}{4},\ -\frac{\sqrt{2}}{4},\ \frac{\sqrt{2}}{2}\right]^\top
    = \vec u_{\mathrm{AmbiX}}.
    \end{aligned}$$

    For $(-60^\circ, 0^\circ)$, $\vec u_2 = [-\frac{\sqrt{3}}{2}, \frac{1}{2}, 0]^\top$ and $\theta_1 - \theta_2 = 90^\circ$, so both dot product and Eq. (0-5) yield $\cos\gamma = 0 + \frac{\sqrt{2}}{2}\cdot 1\cdot\cos 90^\circ = 0$ ($\gamma = 90.0^\circ$, strictly orthogonal).

- **(2) Near-field Fresnel accuracy**: Wavelength $\lambda = 343 / 3430 = 0.10\ \mathrm{m}$ gives $r_{\mathrm{F}} = 2(0.20)^2 / 0.10 = 0.80\ \mathrm{m} > 0.50\ \mathrm{m}$ (near field). By Eq. (0-6), $r_m = \sqrt{0.50^2 - 2(0.50)(0.10)(0.5) + 0.10^2} = \sqrt{0.21} \approx 0.458258\ \mathrm{m}$ and $\Delta r_{\mathrm{exact}} = \sqrt{0.21} - 0.50 \approx -0.041742\ \mathrm{m}$. The first-order plane-wave estimate $\Delta r_1 = -0.10\sin 30^\circ = -0.050000\ \mathrm{m}$ errs by $8.258\ \mathrm{mm}$ ($360^\circ\times 0.008258/0.10 \approx 29.73^\circ$ phase error); using $\cos^2 30^\circ = 0.75$ in Eq. (0-7) yields $\Delta r_2 = -0.05 + \frac{0.01\times 0.75}{2\times 0.50} = -0.042500\ \mathrm{m}$, cutting error to $0.758\ \mathrm{mm}$ ($2.73^\circ$ phase error—$10.9\times$ more accurate).

<a id="e00-02"></a>

#### E00-02: 3D Orthogonal Rotation Group $\mathrm{SO}(3)$ Composition, Norm-Preserving Inverse, and Rigid-Body Mapping [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.1](18_appendix-advanced-math.md#sec-18-1) (supports rigid-body attitude transforms in Chapters 9 and 14; see [Appendix C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2)).

**Problem.** Using [Appendix C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2) Eq. (18-2) for $\mathbf R_z(90^\circ)$ and $\mathbf R_y(90^\circ)$: (1) compute $\mathbf R_{zy} = \mathbf R_z(90^\circ)\mathbf R_y(90^\circ)$ and $\mathbf R_{yz} = \mathbf R_y(90^\circ)\mathbf R_z(90^\circ)$, compare their actions on $\vec e_x = [1, 0, 0]^\top$, and calculate the commutator Frobenius norm $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F$; (2) verify norm preservation and passive inverse recovery $\mathbf R_{zy}^\top(\mathbf R_{zy}\vec v) = \vec v$ on $\vec v = [1, 2, 2]^\top$.

**Solution.** Substituting $\cos 90^\circ = 0$ and $\sin 90^\circ = 1$ and multiplying in both orders:

$$\begin{aligned}
\mathbf R_{zy} &= \begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 1\end{bmatrix}
\begin{bmatrix}0 & 0 & 1\\ 0 & 1 & 0\\ -1 & 0 & 0\end{bmatrix}\\
&= \begin{bmatrix}0 & -1 & 0\\ 0 & 0 & 1\\ -1 & 0 & 0\end{bmatrix},\\
\mathbf R_{yz} &= \begin{bmatrix}0 & 0 & 1\\ 0 & 1 & 0\\ -1 & 0 & 0\end{bmatrix}
\begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 1\end{bmatrix}\\
&= \begin{bmatrix}0 & 0 & 1\\ 1 & 0 & 0\\ 0 & 1 & 0\end{bmatrix},\\
\mathbf R_{zy} - \mathbf R_{yz} &= \begin{bmatrix}0 & -1 & -1\\ -1 & 0 & 1\\ -1 & -1 & 0\end{bmatrix}.
\end{aligned}$$

- **(1) Orthogonality and non-commutativity**: $\mathbf R_{zy}^\top\mathbf R_{zy} = \mathbf I_3$ ($0.0$ error) and $\det\mathbf R_{zy} = +1.0$. Reading column 1 gives $\mathbf R_{zy}\vec e_x = [0, 0, -1]^\top$ vs. $\mathbf R_{yz}\vec e_x = [0, 1, 0]^\top$; the difference matrix has $6$ entries of $\pm 1$, so $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F = \sqrt{6} \approx 2.449490$.
- **(2) Norm preservation and inverse**: $\|\vec v\|_2 = \sqrt{1+4+4} = 3.0$, active rotation $\mathbf R_{zy}\vec v = [-2, 2, -1]^\top$ preserves norm $\sqrt{4+4+1} = 3.0$, and left-multiplying by $\mathbf R_{zy}^\top$ restores $[1, 2, 2]^\top$ (floating-point residual $\approx 2.22 \times 10^{-16}$).

<a id="e00-03"></a>

#### E00-03: Complex Phasor Addition, Microsecond Delay Phase Slope, and Amplitude/Power Decibel Scales

**Problem.** (1) At $f_0 = 1000\ \mathrm{Hz}$, find the resultant magnitude and phase when a unit direct phasor adds to a unit phasor delayed by $\tau_q = 250\ \mu\mathrm{s}$ or $\tau_d = 500\ \mu\mathrm{s}$. (2) A pure-delay channel exhibits unwrapped phases $\{-\pi/8, -3\pi/8, -5\pi/8\}\ \mathrm{rad}$ at $\{500, 1500, 2500\}\ \mathrm{Hz}$; verify linearity and solve for group delay $\tau_0$. (3) Compute the coherent target gain, uncorrelated white-noise gain, and net SNR gain of an $M = 4$ array, and compare framewise dB average vs. pooled-energy dB for two frames with equal denominator energies and power ratios $\{1,99\}$.

**Solution.** By Eqs. (0-8), (0-10), (0-2), and (0-3):

- **(1) Two-path phasors**: Period at $1000\ \mathrm{Hz}$ is $1000\ \mu\mathrm{s}$. Delay $\tau_q = 250\ \mu\mathrm{s}$ shifts phase by $-\pi/2$, yielding $1 + e^{-\mathrm{j}\pi/2} = 1 - \mathrm{j}$ of magnitude $\sqrt{2} \approx 1.414214$, power $2.0$, and phase $\operatorname{atan2}(-1, 1) = -45.0^\circ$; $\tau_d = 500\ \mu\mathrm{s}$ shifts by $-\pi$, canceling completely ($1 + e^{-\mathrm{j}\pi} = 0$).
- **(2) Linear phase slope**: Equal steps $\Delta f = 1000\ \mathrm{Hz}$ produce equal phase drops $-\pi/4\ \mathrm{rad}$ (strictly collinear), giving slope $\frac{\mathrm{d}\phi}{\mathrm{d}f} = -\frac{\pi}{4000}\ \mathrm{rad/Hz}$ and group delay $\tau_0 = -\frac{1}{2\pi}\left(-\frac{\pi}{4000}\right) = \frac{1}{8000}\ \mathrm{s} = 125.0\ \mu\mathrm{s}$.
- **(3) Decibel scales and AM–GM gap**: Coherent 4-mic sum scales target amplitude by $4$ (power $16$), giving $+12.0412\ \mathrm{dB}$; uncorrelated noise variances add to $4$, giving $+6.0206\ \mathrm{dB}$; net white-noise SNR gain is $+6.0206\ \mathrm{dB}$. For power ratios $\{1, 99\}$, geometric mean is $\sqrt{99} \approx 9.9499$ vs. arithmetic mean $50$:

    $$\begin{aligned}
    \overline{L}_{\mathrm{dB}} &= 10\log_{10}\sqrt{99} \approx +9.9782\ \mathrm{dB},\\
    L_{\mathrm{pool},\mathrm{dB}} &= 10\log_{10}(50) \approx +16.9897\ \mathrm{dB},\\
    L_{\mathrm{pool},\mathrm{dB}} - \overline{L}_{\mathrm{dB}} &\approx 7.0115\ \mathrm{dB}.
    \end{aligned}$$

<a id="e00-04"></a>

#### E00-04: DFT Parseval Energy Conservation, Circular Wrap-Around Aliasing, and Zero-Padded Linear Convolution

**Problem.** Given $x = [1, 2, -1, 0]^\top$ and $h = [1, 0.5, -0.5]^\top$: (1) compute the $4$-point DFT $X[k]$ and verify conjugate symmetry and Parseval's identity (Eq. (0-12)); (2) compute the $6$-sample linear convolution by hand, and compare unpadded $N = 4$ circular wrap-around error against zero-padded $N_{\mathrm{pad}} = 8$ FFT convolution.

**Solution.** Checking frequency-domain energy and convolution tails:

- **(1) DFT and Parseval**: With $W_4 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$:

    $$\begin{aligned}
    &\begin{bmatrix}X[0]\\ X[1]\\ X[2]\\ X[3]\end{bmatrix}\\
    &\quad = \begin{bmatrix}
    1 & 1 & 1 & 1\\
    1 & -\mathrm{j} & -1 & \mathrm{j}\\
    1 & -1 & 1 & -1\\
    1 & \mathrm{j} & -1 & -\mathrm{j}
    \end{bmatrix}\\
    &\qquad \times \begin{bmatrix}1\\ 2\\ -1\\ 0\end{bmatrix}\\
    &\quad = \begin{bmatrix}2\\ 2 - \mathrm{j}2\\ -2\\ 2 + \mathrm{j}2\end{bmatrix},
    \end{aligned}$$

    confirming $X[3] = X^*[1]$ and real endpoints $X[0], X[2]$. Time energy $1^2 + 2^2 + (-1)^2 + 0^2 = 6.0$ matches frequency energy $\frac{1}{4}(4 + 8 + 4 + 8) = 6.0$ ($0.0$ error).

- **(2) Linear convolution vs. circular wrap-around**: With $L_{\mathrm{lin}} = 4 + 3 - 1 = 6$, expanding $y_{\mathrm{lin}}[n] = \sum_{m=0}^2 h[m]x[n-m]$ gives:

    - $y[0] = 1(1) = 1.0$; $y[1] = 1(2) + 0.5(1) = 2.5$;
    - $y[2] = 1(-1) + 0.5(2) - 0.5(1) = -0.5$; $y[3] = 1(0) + 0.5(-1) - 0.5(2) = -1.5$;
    - $y[4] = 0.5(0) - 0.5(-1) = +0.5$; $y[5] = -0.5(0) = 0.0$.

    Unpadded $N = 4$ FFT multiplication ($H_4 = [1, 1.5 - \mathrm{j}0.5, 0, 1.5 + \mathrm{j}0.5]^\top$) wraps $y_{\mathrm{lin}}[4] = +0.5$ back onto index $0$, yielding $[1.5, 2.5, -0.5, -1.5]^\top$ ($\ell_2$ aliasing error $0.5$); padding to $N_{\mathrm{pad}} = 8 \ge 6$ via Eq. (0-13) matches all six truth samples with max error $5.55 \times 10^{-17}$.

<a id="e00-05"></a>

#### E00-05: COLA Perfect-Reconstruction Verification for Periodic Hann and Square-Root Hann Windows

**Problem.** Using an $N = 8$ periodic Hann window $w_{\mathrm{Hann}}[r] = \frac{1}{2}\bigl(1 - \cos\frac{2\pi r}{8}\bigr)$ ($r = 0, \ldots, 7$) on the $32$-sample test signal $x[n] = \cos\!\left(\frac{2\pi\cdot 3n}{32}\right) + 0.5\sin\!\left(\frac{2\pi\cdot 7n}{32}\right)$ ($n = 0, \ldots, 31$), compare steady-interior denominator envelopes and max reconstruction errors for: (1) $50\%$-overlap Hann analysis + rectangular synthesis OLA; (2) $50\%$-overlap symmetric sqrt-Hann WOLA; (3) unnormalized $50\%$-overlap double full Hann; (4) normalized $75\%$-overlap double full Hann.

**Solution.** The $8$-point periodic Hann tap vector is:

$$\begin{aligned}
\vec w_{\mathrm{Hann}}
&= \biggl[0,\ \frac{2-\sqrt{2}}{4},\ 0.5,\ \frac{2+\sqrt{2}}{4},\\
&\qquad 1.0,\ \frac{2+\sqrt{2}}{4},\ 0.5,\ \frac{2-\sqrt{2}}{4}\biggr]^\top\\
&\approx \bigl[0,\ 0.146447,\ 0.5,\ 0.853553,\\
&\qquad 1.0,\ 0.853553,\ 0.5,\ 0.146447\bigr]^\top.
\end{aligned}$$

- **Configs (1) & (2)**: By line 1 of Eq. (0-16) at $H = 4$, $w_{\mathrm{Hann}}[r] + w_{\mathrm{Hann}}[r+4] \equiv 1$, so both pure OLA and sqrt-Hann WOLA hold flat at $1.000000$ across $[4, 28)$ with max errors $2.22 \times 10^{-16}$ and $4.44 \times 10^{-16}$.
- **Config (3) counterexample**: Double full Hann at $H = 4$ obeys line 2 of Eq. (0-16):

    $$\begin{aligned}
    &w_{\mathrm{Hann}}^2[r] + w_{\mathrm{Hann}}^2[r + 4]\\
    &\quad = \frac{3}{4} + \frac{1}{4}\cos\frac{\pi r}{2} \in [0.50,\ 1.00],
    \end{aligned}$$

    peaking at $1.00$ ($r = 0, 4$) and dipping to $0.50$ ($r = 2, 6$; $6.0206\ \mathrm{dB}$ ripple), causing a $0.6929$ max reconstruction error on $x[n]$.

- **Config (4) $75\%$ overlap recovery**: Setting $H = 2$ covers each sample by $4$ frames; by line 3 of Eq. (0-16), the two double-frequency ripples cancel identically to $1.500000$ (check $r = 0$: $0^2 + 0.5^2 + 1^2 + 0.5^2 = 1.5$), restoring reconstruction error to $4.44 \times 10^{-16}$ after dividing by $1.5$.

<a id="e00-06"></a>

#### E00-06: Complex Column-Space Orthogonal Projector $\mathbf P_{\mathcal R(\mathbf A)}$, Idempotent Hermiticity, and Four-Subspace Decomposition

**Problem.** For full-column-rank $\mathbf A$ below and $\vec b = [1, 0, \mathrm{j}]^\top$:

$$\mathbf A = \begin{bmatrix}1 & 0\\ \mathrm{j} & 1\\ 0 & -\mathrm{j}\end{bmatrix},$$

compute $\mathbf P_{\mathcal R(\mathbf A)}$, the unit left-nullspace basis $\vec u_n \in \mathcal N(\mathbf A^H)$, and the orthogonal decomposition $\vec b = \vec b_\parallel + \vec b_\perp$; verify idempotence, orthogonality, and the Pythagorean identity.

**Solution.** Form $\mathbf A^H$, the Gram matrix ($\det = 3$), its inverse, and $\mathbf A(\mathbf A^H\mathbf A)^{-1}$:

$$\begin{aligned}
\mathbf A^H &= \begin{bmatrix}1 & -\mathrm{j} & 0\\ 0 & 1 & \mathrm{j}\end{bmatrix},\qquad
\mathbf A^H\mathbf A = \begin{bmatrix}2 & -\mathrm{j}\\ \mathrm{j} & 2\end{bmatrix},\\
(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\\
\mathbf A(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ \mathrm{j} & 1\\ -1 & -\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

Multiplying on the right by $\mathbf A^H$ yields Eq. (0-20):

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \frac{1}{3}\begin{bmatrix}2 & -\mathrm{j} & -1\\ \mathrm{j} & 2 & \mathrm{j}\\ -1 & -\mathrm{j} & 2\end{bmatrix},\\
\mathbf P_{\mathcal R(\mathbf A)}^\perp &= \mathbf I_3 - \mathbf P_{\mathcal R(\mathbf A)}\\
&= \frac{1}{3}\begin{bmatrix}1 & \mathrm{j} & 1\\ -\mathrm{j} & 1 & -\mathrm{j}\\ 1 & \mathrm{j} & 1\end{bmatrix} = \vec u_n\vec u_n^H.
\end{aligned}$$

Solving $\mathbf A^H\vec u = \vec 0$ ($u_1 - \mathrm{j}u_2 = 0$, $u_2 + \mathrm{j}u_3 = 0$) with $u_3 = 1$ gives $u_2 = -\mathrm{j}$, $u_1 = 1$, and normalized $\vec u_n = \frac{1}{\sqrt{3}}[1, -\mathrm{j}, 1]^\top$.

From $\mathbf A^H\vec b = [1, -1]^\top$ we get $\hat{\vec z} = \frac{1}{3}[2-\mathrm{j}, -2-\mathrm{j}]^\top$, $\vec b_\parallel = \frac{1}{3}[2-\mathrm{j}, -1+\mathrm{j}, -1+\mathrm{j}2]^\top$, and $\vec b_\perp = \frac{1}{3}[1+\mathrm{j}, 1-\mathrm{j}, 1+\mathrm{j}]^\top$. Checks confirm $\operatorname{tr}(\mathbf P_{\mathcal R(\mathbf A)}) = 2.0$, idempotence error $1.57 \times 10^{-16}$, $\lvert\vec b_\parallel^H\vec b_\perp\rvert \approx 6.48 \times 10^{-17}$, and $\frac{4}{3} + \frac{2}{3} = 2.0 = \|\vec b\|_2^2$ (Figure 85a).

<a id="e00-07"></a>

#### E00-07: SVD $\ell_2$ Condition Number, Ill-Conditioned Noise Amplification, and Tikhonov Diagonal Loading

**Problem.** Let $\mathbf G = \mathbf U\operatorname{diag}(10.0, 0.01)$ with $\mathbf V = \mathbf I_2$ and left singular matrix:

$$\mathbf U = [\vec u_1, \vec u_2] = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}.$$

Take $\vec x_{\mathrm{true}} = [1, 0]^\top$ and perturbation $\Delta\vec y = 0.10\vec u_2$ ($1\%$ relative perturbation). Compute $\kappa_2(\mathbf G)$, the unregularized inversion error, and the Tikhonov solution and error reduction at $\varepsilon = 0.10$.

**Solution.** Singular values $\sigma_1 = 10.0$, $\sigma_2 = 0.01$ give $\kappa_2(\mathbf G) = 1000.0$. Clean output $\vec y_0 = 10.0\vec u_1$ ($\|\vec y_0\|_2 = 10.0$) confirms $1\%$ relative perturbation:

- **Unregularized blow-up**: Since $\mathbf G^{-1}\vec u_1 = [0.1, 0]^\top$ and $\mathbf G^{-1}\vec u_2 = [0, 100]^\top$, $\hat{\vec x}_{\mathrm{unreg}} = [1.0, 10.0]^\top$, yielding error norm $10.0$—hitting the tight bound $\kappa_2(\mathbf G)\frac{\|\Delta\vec y\|_2}{\|\vec y_0\|_2} = 1000 \times 0.01 = 10.0$.
- **Tikhonov shrinkage ($\varepsilon = 0.10$)**: Applying Eq. (0-22) to $\vec u_1^H\vec y = 10.0$ and $\vec u_2^H\vec y = 0.10$:

    $$\begin{aligned}
    \hat x_1 &= \frac{\sigma_1}{\sigma_1^2 + \varepsilon}(\vec u_1^H\vec y)\\
    &= \frac{10}{100.1}\times 10 = \frac{100}{100.1} \approx 0.999001,\\
    \hat x_2 &= \frac{\sigma_2}{\sigma_2^2 + \varepsilon}(\vec u_2^H\vec y)\\
    &= \frac{0.01}{0.1001}\times 0.10 \approx 0.009990,\\
    \|\hat{\vec x}_{0.1} - \vec x_{\mathrm{true}}\|_2
    &= \sqrt{(-0.000999)^2 + 0.009990^2}\\
    &\approx 0.010040\quad(996.03\times\text{ reduction}).
    \end{aligned}$$

<a id="e00-08"></a>

#### E00-08: Sherman–Morrison–Woodbury Inversion Lemma, Rank-One Covariance Update, and Block Schur-Complement Determinant

**Problem.** *First-pass pacing note: on your first pass through Gate 2A, completing part (1) (rank-one Woodbury inverse and interferer null depth) is sufficient; part (2)'s block Schur-complement determinant relies on [Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) and can be deferred until needed.*

Let $\mathbf R = \mathbf I_3 + 2\vec u\vec u^H$ with $\vec u = [1, \mathrm{j}, -1]^\top$: (1) write $\mathbf R$ explicitly, compute $\mathbf R^{-1}$ via Eq. (0-24), and find the interferer compression ratio $\|\mathbf R^{-1}\vec u\|_2 / \|\vec u\|_2$; (2) partition $\mathbf R$ into top-left $2\times 2$ block $\mathbf A_{11}$ and scalar $a_{22}$, compute Schur complement $S$, and verify $\det\mathbf R = \det(\mathbf A_{11})\cdot S = 1 + 2\|\vec u\|_2^2$ ([Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) Eq. (18-5)).

**Solution.** Form the outer product $\vec u\vec u^H$ and covariance $\mathbf R$:

$$\begin{aligned}
\vec u\vec u^H &= \begin{bmatrix}1 & -\mathrm{j} & -1\\ \mathrm{j} & 1 & -\mathrm{j}\\ -1 & \mathrm{j} & 1\end{bmatrix},\\
\mathbf R &= \begin{bmatrix}3 & -\mathrm{j}2 & -2\\ \mathrm{j}2 & 3 & -\mathrm{j}2\\ -2 & \mathrm{j}2 & 3\end{bmatrix}.
\end{aligned}$$

- **(1) Rank-one inverse and null depth**: With $\|\vec u\|_2^2 = 3$, the denominator in Eq. (0-24) is $1 + 6 = 7$ ($\mathrm{INR} = 6 \approx 7.78\ \mathrm{dB}$):

    $$\begin{aligned}
    \mathbf R^{-1} &= \mathbf I_3 - \frac{2}{7}\vec u\vec u^H
    = \frac{1}{7}\begin{bmatrix}5 & \mathrm{j}2 & 2\\ -\mathrm{j}2 & 5 & \mathrm{j}2\\ 2 & -\mathrm{j}2 & 5\end{bmatrix},\\
    \mathbf R^{-1}\vec u &= \left(1 - \frac{6}{7}\right)\vec u = \frac{1}{7}\vec u,
    \end{aligned}$$

    matching direct inversion to $1.36 \times 10^{-16}$, with exact interferer attenuation $1/7 \approx 0.142857$ ($-16.90\ \mathrm{dB}$, green diamond in Figure 85d).

- **(2) Block Schur complement**: The top-left block $\mathbf A_{11}$ has $\det\mathbf A_{11} = 5$ and inverse:

    $$\mathbf A_{11} = \begin{bmatrix}3 & -\mathrm{j}2\\ \mathrm{j}2 & 3\end{bmatrix},\qquad
    \mathbf A_{11}^{-1} = \frac{1}{5}\begin{bmatrix}3 & \mathrm{j}2\\ -\mathrm{j}2 & 3\end{bmatrix}.$$

    With $\vec a_{12} = [-2, -\mathrm{j}2]^\top$ and $a_{22} = 3$, $\mathbf A_{11}^{-1}\vec a_{12} = \frac{1}{5}[-2, -\mathrm{j}2]^\top$, $\vec a_{12}^H\mathbf A_{11}^{-1}\vec a_{12} = \frac{8}{5}$, and $S = 3 - \frac{8}{5} = \frac{7}{5} = 1.4$. Thus $\det(\mathbf A_{11})\cdot S = 5 \times 1.4 = 7.0$, matching Sylvester's identity $1 + 2(3) = 7.0$.

<a id="e00-09"></a>

#### E00-09: Hermitian Rayleigh Quotient Extrema, Generalized Eigenvalue Problem (GEV), and Whitened Joint Diagonalization

**Problem.** Given rank-one target $\mathbf R_{ss} = \vec a\vec a^H$ ($\vec a = [1, \mathrm{j}]^\top$) and symmetric colored noise:

$$\mathbf R_{nn} = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix},$$

compute by hand the Cholesky factor $\mathbf L$, whitened steering vector $\mathbf L^{-1}\vec a$, generalized eigenvalues, joint diagonalizer $\boldsymbol{\Phi}$, and SINR gain over unwhitened matched filtering $\vec w = \vec a$.

**Solution.** Applying the Cholesky factorization in §0.3.2 and Eqs. (0-27)–(0-28):

- **Step 1 (Cholesky and forward solve)**: $L_{11} = \sqrt{2}$, $L_{21} = 1/\sqrt{2}$, $L_{22} = \sqrt{3/2}$. Solving $\mathbf L\vec y = \vec a$ gives $y_1 = \frac{1}{\sqrt{2}}$ and:

    $$\begin{aligned}
    \frac{1}{\sqrt{2}}\cdot\frac{1}{\sqrt{2}} + \sqrt{\frac{3}{2}}\,y_2 &= \mathrm{j}\\
    \Longrightarrow\quad
    y_2 &= \frac{-1/2 + \mathrm{j}}{\sqrt{3/2}} = \frac{-1 + \mathrm{j}2}{\sqrt{6}},\\
    \mathbf L &= \begin{bmatrix}\sqrt{2} & 0\\ \frac{1}{\sqrt{2}} & \sqrt{\frac{3}{2}}\end{bmatrix},\\
    \vec y &= \mathbf L^{-1}\vec a = \begin{bmatrix}\frac{1}{\sqrt{2}}\\ \frac{-1 + \mathrm{j}2}{\sqrt{6}}\end{bmatrix},\\
    \lambda_{\max}^{\mathrm{GEV}} &= \|\vec y\|_2^2 = \frac{1}{2} + \frac{5}{6} = \frac{4}{3}.
    \end{aligned}$$

- **Step 2 (Back-solve $\mathbf L^H\vec\phi_2 = \vec q_2$ and congruence check)**: Whitened $\tilde{\mathbf R}_{ss} = \vec y\vec y^H$ has eigenvalues $\{0, 4/3\}$ and principal unit eigenvector $\vec q_2 = \vec y / \|\vec y\|_2 = \frac{\sqrt{3}}{2}\vec y = \bigl[\frac{\sqrt{3}}{2\sqrt{2}},\ \frac{-1+\mathrm{j}2}{2\sqrt{2}}\bigr]^\top$. Expanding the upper-triangular system $\mathbf L^H\vec\phi_2 = \vec q_2$ row by row:

    $$\begin{aligned}
    \sqrt{\frac{3}{2}}\,\phi_{22} &= \frac{-1+\mathrm{j}2}{2\sqrt{2}}
    \;\Longrightarrow\; \phi_{22} = \frac{-1+\mathrm{j}2}{2\sqrt{3}},\\
    \sqrt{2}\,\phi_{21} + \frac{1}{\sqrt{2}}\,\phi_{22} &= \frac{\sqrt{3}}{2\sqrt{2}},\\
    \phi_{21} &= \frac{1}{2}\!\left(\frac{\sqrt{3}}{2} - \frac{-1+\mathrm{j}2}{2\sqrt{3}}\right)
    = \frac{2-\mathrm{j}}{2\sqrt{3}},
    \end{aligned}$$

    giving $\vec\phi_2 \approx [0.577350-\mathrm{j}0.288675,\ -0.288675+\mathrm{j}0.577350]^\top$ (equal magnitudes, relative phase $\phi^\star \approx 143.13^\circ$, red star in Figure 86b). Matrix $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$ satisfies $\|\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} - \mathbf I_2\|_F \approx 5.50 \times 10^{-16}$ and $\|\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} - \operatorname{diag}(0, 4/3)\|_F \approx 1.35 \times 10^{-16}$.

- **Step 3 (Gain comparison)**: Unwhitened matched filtering has denominator $\vec a^H\mathbf R_{nn}\vec a = [1, -\mathrm{j}]\begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}\begin{bmatrix}1\\ \mathrm{j}\end{bmatrix} = (2+\mathrm{j}) - \mathrm{j}(1+\mathrm{j}2) = 4$, so $\mathrm{SINR}_{\mathrm{MF}} = \frac{\lvert\vec a^H\vec a\rvert^2}{\vec a^H\mathbf R_{nn}\vec a} = \frac{4}{4} = 1.0000$; GEV reaches $4/3 \approx 1.333333$, a net gain of $10\log_{10}(4/3) \approx +1.2494\ \mathrm{dB}$.

<a id="e00-10"></a>

#### E00-10: Column-Major $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$, Kronecker Spectral Laws, and Khatri–Rao Coarray Identity [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) (supports tensor products and coarrays in Chapters 3, 7, and 12).

**Problem.** (1) For the complex $2\times 2$ matrices below, verify Eq. (18-6) $\operatorname{vec}(\mathbf A\mathbf X\mathbf B) = (\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ and compute the $\ell_2$ error when mistakenly substituting $\mathbf B^H$:

$$\begin{aligned}
\mathbf A &= \begin{bmatrix}1 & \mathrm{j}2\\ -\mathrm{j} & 0.5\end{bmatrix},\qquad
\mathbf X = \begin{bmatrix}2 & -1+\mathrm{j}\\ \mathrm{j}0.5 & 3\end{bmatrix},\\
\mathbf B &= \begin{bmatrix}1+\mathrm{j} & -0.5\\ 2 & 1-\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

(2) Verify Kronecker trace and eigenvalues for $\mathbf P = \operatorname{diag}(2, 5)$ and:

$$\mathbf Q = \begin{bmatrix}3 & 1\\ 1 & 3\end{bmatrix}.$$

(3) For sparse array $\{0, 1, 3\}d$ with $\psi_1 = 0.35\pi$, $\psi_2 = -0.55\pi$ ($A_{mk} = e^{+\mathrm{j}p_m\psi_k}$), $\vec p = [2, 1]^\top$, and $\sigma_v^2 = 0.25$, verify the Khatri–Rao coarray identity Eq. (18-7) and Schur Hadamard positive semidefiniteness.

**Solution.** Verifying all three tensor laws:

- **(1) Plain-transpose pitfall**: Stacking $\operatorname{vec}(\mathbf X) = [2,\ \mathrm{j}0.5,\ -1+\mathrm{j},\ 3]^\top$, forming plain transpose $\mathbf B^\top$ (imaginary signs unchanged), and multiplying out step by step:

  $$\begin{aligned}
  \mathbf B^\top &= \begin{bmatrix}1+\mathrm{j} & 2\\ -0.5 & 1-\mathrm{j}2\end{bmatrix},\\
  \mathbf A\mathbf X &= \begin{bmatrix}1 & -1+\mathrm{j}7\\ -\mathrm{j}1.75 & 2.5+\mathrm{j}\end{bmatrix},\\
  \mathbf A\mathbf X\mathbf B &= \begin{bmatrix}-1+\mathrm{j}15 & 12.5+\mathrm{j}9\\ 6.75+\mathrm{j}0.25 & 4.5-\mathrm{j}3.125\end{bmatrix}.
  \end{aligned}$$

  The right-hand side $(\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ recovers $[-1+\mathrm{j}15,\ 6.75+\mathrm{j}0.25,\ 12.5+\mathrm{j}9,\ 4.5-\mathrm{j}3.125]^\top$, matching $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ with $0.0$ max error; misusing $\mathbf B^H$ produces an $\ell_2$ error of $30.5328$.

- **(2) Kronecker spectrum**: $\operatorname{tr}(\mathbf P\otimes\mathbf Q) = \operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q) = (2+5)(3+3) = 42.0$; solving $(3-\lambda)^2 - 1 = 0$ gives $\operatorname{eig}(\mathbf Q) = \{2, 4\}$, which pairs with $\operatorname{eig}(\mathbf P) = \{2, 5\}$ into $\{4.0, 8.0, 10.0, 20.0\}$.
- **(3) Coarray aperture and Schur theorem**: Pairwise differences of $\{0, 1, 3\}$ cover all $7$ contiguous lags $\{-3, -2, -1, 0, +1, +2, +3\}$ (blue bars in Figure 86d); Eq. (18-7) $(\mathbf A^*\diamond\mathbf A)\vec p + 0.25\operatorname{vec}(\mathbf I_3)$ matches $\operatorname{vec}(\mathbf R_{xx})$ within $2.22 \times 10^{-16}$; the Hadamard product $(\mathbf A\mathbf A^H) \odot (\mathbf A\mathbf A^H)^*$ has minimum eigenvalue $+0.3093 > 0$, confirming the Schur product theorem.

<a id="e00-11"></a>

#### E00-11: Wirtinger Conjugate Gradient Verification and Closed-Form MVDR/LCMV via Lagrange Multipliers

**Problem.** For 3-mic covariance $\mathbf R = \mathbf I_3 + 2\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ with $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$ and $\vec a_{\mathrm{int}} = [1, \mathrm{j}, -1]^\top$: (1) at $\vec w_0 = [0.4-\mathrm{j}0.2,\ -0.3+\mathrm{j}0.5,\ 0.2+\mathrm{j}0.1]^\top$ and direction $\delta\vec w = [0.3+\mathrm{j}0.4,\ -0.2+\mathrm{j}0.1,\ 0.5-\mathrm{j}0.3]^\top$, verify Eq. (0-30) $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$ and Eq. (0-31) via central differences ($\epsilon = 10^{-6}$); (2) derive closed-form MVDR and two-constraint hard-null LCMV ($\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$, $\vec f = [1, 0]^\top$) weights and compare output powers.

**Solution.** Executing finite-difference checks and exact $2\times 2$ constraint inversion:

- **(1) Wirtinger derivative verification**: Analytic $\mathbf R\vec w_0 = [1.8-\mathrm{j}0.2,\ -0.3+\mathrm{j}1.9,\ -1.2+\mathrm{j}0.1]^\top$ matches central differences $\frac{1}{2}(\partial_{\vec w_{\mathrm{R}}}J + \mathrm{j}\partial_{\vec w_{\mathrm{I}}}J)$ within $7.74 \times 10^{-11}$; directional derivative $2\operatorname{Re}\{(\mathbf R\vec w_0)^H\delta\vec w\} = 0.160000$ matches within $8.42 \times 10^{-11}$.
- **(2) MVDR and hard-null LCMV**: Reusing $\mathbf R^{-1} = \mathbf I_3 - \frac{2}{7}\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ from `E00-08` ($\vec a_{\mathrm{int}}^H\vec a_{\mathrm{tar}} = -\mathrm{j}$, $\mathbf R^{-1}\vec a_{\mathrm{int}} = \frac{1}{7}\vec a_{\mathrm{int}}$):

    - **MVDR**: $\mathbf R^{-1}\vec a_{\mathrm{tar}} = \frac{1}{7}[7+\mathrm{j}2,\ 5,\ 7-\mathrm{j}2]^\top$ and $\vec a_{\mathrm{tar}}^H\mathbf R^{-1}\vec a_{\mathrm{tar}} = \frac{19}{7}$ substituted into Eq. (0-33) yield $\vec w_{\mathrm{MVDR}} = \frac{1}{19}[7+\mathrm{j}2,\ 5,\ 7-\mathrm{j}2]^\top$, $P_{\min}^{\mathrm{MVDR}} = \frac{7}{19} \approx 0.368421$, and residual $\vec w_{\mathrm{MVDR}}^H\vec a_{\mathrm{int}} = \frac{\mathrm{j}}{19}$.
    - **Two-constraint LCMV**: Constructing $\mathbf R^{-1}\mathbf C$ and $\mathbf G = \mathbf C^H\mathbf R^{-1}\mathbf C$:

        $$\begin{aligned}
        \mathbf R^{-1}\mathbf C &= \frac{1}{7}\begin{bmatrix}7+\mathrm{j}2 & 1\\ 5 & \mathrm{j}\\ 7-\mathrm{j}2 & -1\end{bmatrix},\\
        \mathbf G &= \mathbf C^H\mathbf R^{-1}\mathbf C = \frac{1}{7}\begin{bmatrix}19 & \mathrm{j}\\ -\mathrm{j} & 3\end{bmatrix},\\
        \det(7\mathbf G) &= 19\times 3 - (\mathrm{j})(-\mathrm{j}) = 56,\\
        \mathbf G^{-1} &= \frac{7}{56}\begin{bmatrix}3 & -\mathrm{j}\\ \mathrm{j} & 19\end{bmatrix} = \frac{1}{8}\begin{bmatrix}3 & -\mathrm{j}\\ \mathrm{j} & 19\end{bmatrix},\\
        \vec w_{\mathrm{LCMV}} &= (\mathbf R^{-1}\mathbf C)\bigl(\mathbf G^{-1}\vec f\bigr)\\
        &= \frac{1}{56}\begin{bmatrix}7+\mathrm{j}2 & 1\\ 5 & \mathrm{j}\\ 7-\mathrm{j}2 & -1\end{bmatrix}\begin{bmatrix}3\\ \mathrm{j}\end{bmatrix}\\
        &= \frac{1}{56}\begin{bmatrix}21+\mathrm{j}7\\ 14\\ 21-\mathrm{j}7\end{bmatrix}
        = \frac{1}{8}\begin{bmatrix}3+\mathrm{j}\\ 2\\ 3-\mathrm{j}\end{bmatrix},
        \end{aligned}$$

        yielding $P_{\mathrm{LCMV}} = (\mathbf G^{-1})_{11} = \frac{3}{8} = 0.375000$ ($\frac{1}{152} \approx 0.006579$ above MVDR) with exact interferer null (residual $3.69 \times 10^{-17}$).

<a id="e00-12"></a>

#### E00-12: NNLS KKT Complementary Slackness Check and Monotonic Majorization–Minimization (MM) Descent [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2) and [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) (supports NNLS/DAMAS and MM/IRLS in Chapters 7 and 12).

**Problem.** (1) Given $\mathbf P$ below and $\vec b = [1.0, -0.2]^\top$, compare unconstrained LS, clipped $\max(\vec q_{\mathrm{LS}}, \vec 0)$, and true NNLS against Eq. (18-9) KKT conditions. (2) Given $\mathbf A$ below and $\vec y = \mathbf A[1.5, 0, -0.8]^\top = [1.74, -0.10]^\top$:

$$\begin{aligned}
\mathbf P &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\\
\mathbf A &= \begin{bmatrix}1.0 & 0.6 & -0.3\\ 0.2 & 1.0 & 0.5\end{bmatrix}.
\end{aligned}$$

Compute step 1 of IRLS on $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + 0.05\sum_{i=1}^3\sqrt{\lvert x_i\rvert^2 + 10^{-4}}$ ($\delta = 10^{-2}$) from $\vec x^{(0)} = \vec 0$, and verify majorization and monotonic descent over $25$ iterations.

**Solution.** Checking KKT slackness and MM descent:

- **(1) NNLS vs. naive clipping**: Inverting $\mathbf P$ and multiplying by $\vec b = [1.0, -0.2]^\top$ gives the unconstrained solution $\vec q_{\mathrm{LS}}$:

    $$\begin{aligned}
    \mathbf P^{-1} &= \frac{4}{3}\begin{bmatrix}1 & -0.5\\ -0.5 & 1\end{bmatrix},\\
    \vec q_{\mathrm{LS}} &= \mathbf P^{-1}\vec b = \frac{4}{3}\begin{bmatrix}1.1\\ -0.7\end{bmatrix}
    = \begin{bmatrix}22/15\\ -14/15\end{bmatrix}.
    \end{aligned}$$

    Clipped $\vec q_{\mathrm{clip}} = [22/15, 0]^\top$ leaves residual $\mathbf P\vec q_{\mathrm{clip}} - \vec b = [7/15, 14/15]^\top$ with high cost $\frac{1}{2}\bigl((7/15)^2 + (14/15)^2\bigr) = 49/90 \approx 0.544444$ and nonzero active-component gradient $+0.933333 \neq 0$, violating Eq. (18-9). Projecting onto active column $\vec p_1 = [1.0, 0.5]^\top$ ($q_2^\star = 0$):

    $$\begin{aligned}
    q_1^\star &= \frac{\vec p_1^\top\vec b}{\|\vec p_1\|_2^2} = \frac{1.0 - 0.1}{1.25} = 0.72,\\
    \vec\mu^\star &= \mathbf P^\top(\mathbf P\vec q^\star - \vec b)\\
    &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix}\begin{bmatrix}-0.28\\ +0.56\end{bmatrix}\\
    &= \begin{bmatrix}0.00\\ +0.42\end{bmatrix} \ge \vec 0,
    \end{aligned}$$

    satisfying complementary slackness to $1.60 \times 10^{-16}$ with optimal cost $0.196000$.

- **(2) MM IRLS step 1 and 25-step convergence**: At $\vec x^{(0)} = \vec 0$, $J(\vec 0) = \frac{1}{2}(1.74^2 + 0.10^2) + 0.05(3\times 0.01) = 1.520300$, $w_i^{(0)} = 1/\delta = 100$, and $\lambda w_i^{(0)} = 5.0$. Forming the step-1 system from Eq. (18-11):

    $$\begin{aligned}
    \mathbf A^\top\mathbf A + 5\mathbf I_3
    &= \begin{bmatrix}6.04 & 0.80 & -0.20\\ 0.80 & 6.36 & 0.32\\ -0.20 & 0.32 & 5.34\end{bmatrix},\\
    \mathbf A^\top\vec y &= \begin{bmatrix}1.720\\ 0.944\\ -0.572\end{bmatrix},
    \end{aligned}$$

    solving gives $\vec x^{(1)} \approx [0.265378,\ 0.120299,\ -0.104386]^\top$ and $J(\vec x^{(1)}) \approx 0.989012$; across $25$ steps, $Q(\vec x^{(t+1)}\mid\vec x^{(t)}) \ge J(\vec x^{(t+1)})$ holds throughout and cost descends monotonically to $0.111532$.

<a id="e00-13"></a>

#### E00-13: Proper vs. Improper Complex Gaussian Pseudo-Covariance, Real-Endpoint DFT Exception, and Scalar Delay CRLB

**Problem.** (1) Compute $R_{zz}$ and $C_{zz}$ for zero-mean complex variables with $(\sigma_u^2, \sigma_v^2, \rho) = (0.5, 0.5, 0)$ and $(0.8, 0.2, 0.5)$. (2) Compute theoretical variance and pseudo-variance at every bin of an $8$-point unitary DFT of unit-variance real white noise. (3) At $f = 1000\ \mathrm{Hz}$, $\mathrm{SNR} = 10$, and $L = 25$, write the $2\times 2$ FIM and compute two-mic TDOA CRLB standard deviations for known vs. unknown initial phase.

**Solution.** Applying Eqs. (0-37) and (0-40):

- **(1) Propriety check**: Both have $R_{zz} = 1.0$. Case 1 yields $C_{zz} = 0$ (Proper circular); Case 2 yields $C_{zz} = (0.8 - 0.2) + \mathrm{j}2(0.5)\sqrt{0.16} = 0.6 + \mathrm{j}0.4$ with $\lvert C_{zz}\rvert = \sqrt{0.52} \approx 0.721110 > 0$ (dashed red ellipse in Figure 87b).
- **(2) $8$-point real-noise DFT**: Evaluating $C_{XX}[k] = \frac{1}{8}\sum_{n=0}^7 (-\mathrm{j})^{kn}$ (§0.5.1) gives zero at all interior bins $k \in \{1, 2, 3, 5, 6, 7\}$ (residual $\le 8.88 \times 10^{-16}$) and $C_{XX}[0] = C_{XX}[4] = +1.0$ at DC and Nyquist (Figure 87c).
- **(3) $2\times 2$ FIM and TDOA CRLB**: With $\omega = 2000\pi\ \mathrm{rad/s}$ and $L\cdot\mathrm{SNR} = 250$, the joint FIM is:

    $$\mathbf I(\tau, \varphi) = \begin{bmatrix}500\omega^2 & -500\omega\\ -500\omega & 1000\end{bmatrix}.$$

    Known phase uses $I_{\tau\tau} = 500\omega^2$; unknown phase uses Schur complement $I_{\mathrm{eff}}(\tau) = 500\omega^2 - \frac{(-500\omega)^2}{1000} = 250\omega^2$:

    $$\begin{aligned}
    \sigma_{\tau,\mathrm{known}} &= \frac{1}{2000\pi\sqrt{500}} \approx 7.1176\ \mu\mathrm{s},\\
    \sigma_{\tau,\mathrm{unknown}} &= \frac{1}{2000\pi\sqrt{250}}\\
    &= \sqrt{2}\,\sigma_{\tau,\mathrm{known}} \approx 10.0658\ \mu\mathrm{s}.
    \end{aligned}$$

<a id="e00-14"></a>

#### E00-14: LMMSE Wiener–Hopf Orthogonality Check and Linear-Gaussian Kalman Predict–Innovation–Joseph Update

**Problem.** (1) For $\vec x = \vec a s + \vec n$ with $\phi_s = 2.0$, $\vec a = [1, 1]^\top$, and $\mathbf R_{nn}$ below, compute $\vec w_{\mathrm{W}}$, $\mathrm{MMSE}$, verify $\mathbb{E}[e\vec x^H] = \vec 0^\top$, and check Eq. (0-42) MVDR + scalar Wiener factorization:

$$\mathbf R_{nn} = \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\qquad
\mathbf F = \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}.$$

(2) For state transition $\mathbf F$, $\mathbf H = [1, 0]$, $\mathbf Q = \operatorname{diag}(0, 1)$, $R = 3.0$, $\hat{\vec s}_{0|0} = [10, 2]^\top$, $\mathbf P_{0|0} = \operatorname{diag}(4, 1)$, and $z_1 = 13.5$, perform one Kalman predict/update step with Joseph covariance; then test quantized gain $\tilde{\mathbf K} = [0.75, 0.20]^\top$ to compare shorthand asymmetry against exact Joseph posterior covariance.

**Solution.** Verifying batch Wiener filtering and recursive Kalman updates:

- **(1) Wiener orthogonality and cascade**: With $\vec r_{xs} = [2, 2]^\top$ and total covariance:

    $$\mathbf R_{xx} = \begin{bmatrix}3.0 & 2.5\\ 2.5 & 3.0\end{bmatrix},$$

    we get $\vec w_{\mathrm{W}} = [4/11, 4/11]^\top \approx [0.363636, 0.363636]^\top$, zero orthogonality residual ($0.0$), and $\mathrm{MMSE} = 2 - \frac{16}{11} = \frac{6}{11} \approx 0.545455$. Meanwhile $\vec w_{\mathrm{MVDR}} = [0.5, 0.5]^\top$, noise power $0.75$, $\mathrm{SINR}_{\mathrm{MVDR}} = 8/3$, and scalar post-filter $\frac{8/3}{1+8/3} = \frac{8}{11}$ reproduce $[4/11, 4/11]^\top$ within $1.24 \times 10^{-16}$.

- **(2) Kalman and Joseph update**: From Eq. (0-43):

    - Predict:

        $$\begin{aligned}
        \hat{\vec s}_{1|0} &= \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}\begin{bmatrix}10\\ 2\end{bmatrix} = \begin{bmatrix}12\\ 2\end{bmatrix},\\
        \mathbf P_{1|0} &= \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}\begin{bmatrix}4 & 0\\ 0 & 1\end{bmatrix}\begin{bmatrix}1 & 0\\ 1 & 1\end{bmatrix}\\
        &\quad + \begin{bmatrix}0 & 0\\ 0 & 1\end{bmatrix} = \begin{bmatrix}5 & 1\\ 1 & 2\end{bmatrix};
        \end{aligned}$$

    - Innovation & gain: $\nu_1 = 13.5 - 12 = 1.5$, $S_1 = 8.0$, $\mathbf K_1 = [0.625, 0.125]^\top$, $\hat{\vec s}_{1|1} = [12.9375, 2.1875]^\top$;
    - Joseph expansion:

        $$\begin{aligned}
        \mathbf F_1 &\triangleq \mathbf I - \mathbf K_1\mathbf H = \begin{bmatrix}0.375 & 0\\ -0.125 & 1\end{bmatrix},\\
        &\mathbf P_{1|1}^{\mathrm{Joseph}}\\
        &\quad = \underbrace{\begin{bmatrix}0.703125 & 0.140625\\ 0.140625 & 1.828125\end{bmatrix}}_{\mathbf F_1\mathbf P_{1|0}\mathbf F_1^\top}\\
        &\qquad + \underbrace{\begin{bmatrix}1.171875 & 0.234375\\ 0.234375 & 0.046875\end{bmatrix}}_{\mathbf K_1 R\mathbf K_1^\top}\\
        &\quad = \begin{bmatrix}1.875 & 0.375\\ 0.375 & 1.875\end{bmatrix}\quad(\lambda_{\min} = 1.5 > 0).
        \end{aligned}$$

    - Perturbed gain $\tilde{\mathbf K} = [0.75, 0.20]^\top$: comparing the shorthand update against the true symmetric positive-definite Joseph covariance:

        $$\begin{aligned}
        (\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P_{1|0}
        &= \begin{bmatrix}1.25 & 0.25\\ 0.00 & 1.80\end{bmatrix},\\
        \mathbf P_{1|1}^{\mathrm{Joseph}}(\tilde{\mathbf K})
        &= \begin{bmatrix}2.00 & 0.45\\ 0.45 & 1.92\end{bmatrix},
        \end{aligned}$$

        the shorthand suffers asymmetry Frobenius norm $0.3536$ and deviates by $0.9052$ from the true Joseph covariance.

<a id="e00-15"></a>

#### E00-15: Permutation-Invariant Cost Matrix, Greedy Suboptimality Counterexample, and Hungarian Global Optimal Assignment [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3) (supports multi-speaker permutation and data association in Chapters 8, 9, and 15).

**Problem.** For the $3\times 3$ cost matrix $\mathbf C$ below (1-based math indices $1, 2, 3$):

$$\mathbf C = \begin{bmatrix}1 & 2 & 9\\ 2 & 9 & 9\\ 9 & 3 & 4\end{bmatrix},$$

compare greedy assignment against Hungarian global optimal assignment, construct dual potentials $(\vec u, \vec v)$ certifying zero duality gap (Eq. (18-15)), and confirm invariance under simultaneous row/column permutation $[3, 1, 2]$ (0-based `[2, 0, 1]`).

**Solution.** Comparing greedy lock-in with the Hungarian dual certificate (0-based Python indices in parentheses):

- **Greedy suboptimality**: Picking global minimum $C_{11} = 1$ locks out column 1, forcing row 2 onto cost $9$; greedy assignment $(1\mapsto 1,\ 2\mapsto 3,\ 3\mapsto 2)$ (`[0, 2, 1]`) costs $1 + 9 + 3 = 13.0$.
- **Hungarian reduction and dual certificate**: Row reduction subtracts $\vec u^{(0)} = [1, 2, 3]^\top$ and column reduction subtracts $\vec v^{(0)} = [0, 0, 1]^\top$, producing sequentially:

    $$\begin{aligned}
    \tilde{\mathbf C}^{(0)} &= \begin{bmatrix}0 & 1 & 8\\ 0 & 7 & 7\\ 6 & 0 & 1\end{bmatrix}\\
    &\longrightarrow\;
    \tilde{\mathbf C}^{(1)} = \begin{bmatrix}0 & 1 & 7\\ 0 & 7 & 6\\ 6 & 0 & 0\end{bmatrix}.
    \end{aligned}$$

    Covering all zeros with column 1 and row 3 leaves minimum uncovered entry $\delta = 1$ at $(1, 2)$; adding $\delta = 1$ to uncovered rows $1, 2$ and subtracting $\delta = 1$ from covered column $1$ gives $\vec u^{(1)} = [2, 3, 3]^\top$, $\vec v^{(1)} = [-1, 0, 1]^\top$. Shifting $\vec u + 1, \vec v - 1$ matches the solver's equivalent certificate $\vec u = [3, 4, 4]^\top$, $\vec v = [-2, -1, 0]^\top$:

    $$\begin{aligned}
    \mathbf C - (\vec u\vec 1^\top + \vec 1\vec v^\top)
    &= \begin{bmatrix}0 & 0 & 6\\ 0 & 6 & 5\\ 7 & 0 & 0\end{bmatrix} \ge \mathbf 0,\\
    \sum_{i=1}^3 u_i + \sum_{j=1}^3 v_j &= 11 - 3 = 8.0.
    \end{aligned}$$

    Optimal assignment $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$ (`[1, 0, 2]`) picks three zero-reduced-cost edges totaling $2 + 2 + 4 = 8.0$ (saving $5.0$ over greedy), with exact $0.0$ duality gap and invariant optimal cost $8.0$ under simultaneous permutation.

<a id="e00-16"></a>

#### E00-16: Cylindrical/Spherical Bessel Recurrence, Legendre Interval Orthogonality, and Spherical Harmonic Addition Theorem [★★★ Specialized]

`[★★★ Specialized]` Paired with [Appendix C §18.6](18_appendix-advanced-math.md#sec-18-6) (supports spherical-harmonic spatial audio in Chapter 5 §5.8 and Chapter 14).

**Problem.** (1) Evaluate $J_0(2), J_1(2), J_2(2)$ to check recurrence Eq. (18-17), and test Eq. (18-18) Jacobi–Anger truncation ($\lvert m\rvert \le 18$) at $\kappa r = 1.8$, $\alpha - \alpha_s = 0.65\ \mathrm{rad}$.

(2) At the first open-sphere null $\kappa R = \pi$, verify the Wronskian from $j_0'(x), y_0'(x)$ and compare $\lvert b_0(\pi)\rvert$ for open vs. rigid spheres.

(3) Use $5$-point Gauss–Legendre quadrature to check orthogonality of $P_0$–$P_3$ on $[-1, 1]$, verify odd parity $P_3(-0.6) + P_3(0.6) = 0$, and verify the addition theorem Eq. (18-21) for $l = 0$–$3$ at $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ and $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$.

**Solution.** Checking all three special-function identities:

- **(1) Cylindrical Bessel & Jacobi–Anger**: Power series give $J_0(2) \approx 0.223891$, $J_1(2) \approx 0.576725$, $J_2(2) \approx 0.352834$, obeying $\frac{2(1)}{2}J_1(2) = J_0(2) + J_2(2)$ within $2.22 \times 10^{-16}$; Jacobi–Anger truncated at $\lvert m\rvert \le 18$ matches $e^{\mathrm{j}1.8\cos 0.65}$ within $2.62 \times 10^{-16}$.
- **(2) Rigid-sphere Wronskian check**: From [Appendix C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2), $j_0(\pi) = 0$, $y_0(\pi) = +\frac{1}{\pi}$, $j_0'(\pi) = -\frac{1}{\pi}$, and $y_0'(\pi) = -\frac{1}{\pi^2}$, so $h_0^{(2)\prime}(\pi) = -\frac{1}{\pi} + \mathrm{j}\frac{1}{\pi^2}$ with modulus $\frac{\sqrt{\pi^2 + 1}}{\pi^2}$. Substituting into the Wronskian and Eq. (18-20):

    $$\begin{aligned}
    W\{j_0, y_0\}(\pi) &= 0\cdot\left(-\frac{1}{\pi^2}\right) - \left(-\frac{1}{\pi}\right)\cdot\frac{1}{\pi}\\
    &= \frac{1}{\pi^2} \approx 0.101321,\\
    \bigl\lvert b_0^{\mathrm{rigid}}(\pi)\bigr\rvert
    &= \frac{4\pi}{\pi^2\sqrt{(-1/\pi)^2 + (1/\pi^2)^2}}\\
    &= \frac{4}{\sqrt{1 + 1/\pi^2}}
    = \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.811562,
    \end{aligned}$$

    while the open sphere collapses to $\lvert 4\pi j_0(\pi)\rvert \approx 4.90 \times 10^{-16}$.

- **(3) Legendre orthogonality & addition theorem**: $5$-point Gauss–Legendre quadrature integrates all degree-$\le 9$ polynomials exactly, matching $\operatorname{diag}(2,\ 2/3,\ 2/5,\ 2/7)$ to Frobenius error $1.36 \times 10^{-16}$; $P_3(x) = \frac{1}{2}(5x^3 - 3x)$ obeys $\lvert P_3(-0.6) + P_3(0.6)\rvert = 0.0$; and Eq. (18-21) holds for $l = 0, 1, 2, 3$ to max error $8.33 \times 10^{-17}$.

---

> 📄 Page Info: 14 figures | [Back to Overview](00_overview.md)
