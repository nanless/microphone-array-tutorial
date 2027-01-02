🌐 [简体中文](../chapters/09_source-tracking.md) ｜ **English**

> **Chapter 9 · Source Tracking** | [Overview](00_overview.md) | Previous: [Chapter 8](08_speech-separation.md) | Next: [Chapter 10](10_engineering-practice.md)

---

## 9. Source Tracking

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to Group G08 below, then follow Track 1 straight through `§9.1 → §9.2.1–§9.2.4` (`KF → particle filter → circular mean`) and `§9.3–§9.5` (skip `[★★ Advanced]` `§9.2.5` on a first pass). **Engineers already comfortable with state estimation** can jump straight to [§9.2.1](#sec-9-2-1) (Joseph covariance, Mahalanobis gating, correlated STFT overlap trap), [§9.2.3](#sec-9-2-3) (comb resampling and `±179°` circular mean), [§9.2.5](#sec-9-2-5) (Langevin/UKF/IMM/3-D vMF), and [§9.4](#sec-9-4) (dual-clock closed loop and echo exclusion zones).
> - **Three time budgets**: Skim **45 min** (listen to G08 + Tracking Lab + KF/PF/PHD core figures) | Deep read **2.5 h** (work all 1-D/2-D KF, comb resampling, JPDA, and OSPA examples) | Hands-on **5 h** (run `toy10`, `codes/chapters/ch09/`, and all 23 exercises).
> - **Cross-chapter handoff**: Picking up single-frame localization from [Chapter 4](04_doa-estimation.md) and stationary multi-talker separation from [Chapter 8](08_speech-separation.md), this chapter stitches jittery snapshots into smooth trajectories via Kalman filtering, particle filtering, and multi-target association to steer real beamformers. Moving these offline algorithms onto embedded chips exposes WOLA latency, SRO clock drift, and cascade-order traps—handled next in [Chapter 10](10_engineering-practice.md).

> **Chapter in One Sentence**: Chapter 4's localization takes single-frame snapshots that vanish during pauses and jump on wall reflections. This chapter uses the **Kalman filter (the book's canonical reference)**, **particle filtering**, and **multi-target association** to stitch noisy snapshots into smooth trajectories that keep a beam locked onto moving talkers.

**What You Will Master:**

1. Hand-calculate 1-D and multivariate Kalman filters using the "trust seesaw" intuition, and block reverberant outlier peaks with Mahalanobis gating.
2. Grasp particle filtering through a four-panel comic and an equispaced comb, and avoid the `(+179° + (-179°)) / 2 = 0°` circular compass trap.
3. Understand how multi-target trackers pair detections to tracks (GNN / JPDA), count active speakers via PHD area integration and "observation cake slicing," and separate localization errors from ID swaps using `OSPA / GOSPA / MOTA`.
4. Connect localization, tracking, and beamforming through dual-clock timing, state-epoch extrapolation, loudspeaker echo exclusion zones, and a four-state track lifecycle machine.

**Listen First, Equations Second (Real Moving-Talker Clinic G08)**: The three $16\ \mathrm{kHz}$, $4.0\ \mathrm{s}$ real-voice clips below share one fixed export gain. They simulate a speaker walking smoothly from $-48^\circ$ on the left to $+48^\circ$ on the right over $4\ \mathrm{s}$ (lower your volume first). Pay close attention to loudness and high-frequency clarity during the off-axis intervals ($0\text{--}1.1\ \mathrm{s}$ and $2.9\text{--}4.0\ \mathrm{s}$):

| Clinic Clip (G08 Moving Talker Real Comparison) | Measured SNR | Off-Axis Behavior / Tracking Error | What to Listen For |
|---|---:|---|---|
| 1. [Single-Mic Moving Talker + Ambient Noise](../assets/real_audio_clinic/audio/g08_single_mic_moving.wav) | `2.00 dB` | Single-mic baseline | Voice moves from $-48^\circ$ to $+48^\circ$; room noise stays loud throughout |
| 2. [Fixed $0^\circ$ Broadside Beam](../assets/real_audio_clinic/audio/g08_fixed_beam_0deg.wav) | `10.97 dB` | Off-axis target `−1.01 dB` | Clear only near the center crossing; muffled when the talker leaves the main lobe |
| 3. [GCC-PHAT + Kalman Tracked Beam](../assets/real_audio_clinic/audio/g08_tracked_kalman_beam.wav) | **`11.42 dB`** | Off-axis `−0.14 dB` · `RMSE = 6.09°` | Kalman steering follows the talker continuously; voice stays bright across all $4\ \mathrm{s}$ |

**Zero-Install Interactive Sandbox & 10-Line Micro-Toy**:

- **Interactive Lab**: Open the [Multi-Target Source Tracking Lab](../assets/readme/lab/tracking-lab.html?lang=en) ([open online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en)). Toggle **particle resampling** to watch weight collapse, flip the **`±179°` circular compass switch** to see arithmetic averaging point backward, adjust the $\chi^2$ gate slider, and compare **GNN vs. JPDA** across crossing paths.
- **Hands-On Micro-Toy**: Run the pure NumPy script [`micro_toys/toy10_kf_pf_circular.py`](../micro_toys/toy10_kf_pf_circular.py) with `--en` to test the KF seesaw, comb resampling, and `±179°` circular averaging. Full teaching code lives in `codes/chapters/ch09/`, and upstream library audits live in the [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

| Reading Track | Recommended Scope | Learning Goal |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§9.1` → `§9.2.1`–`§9.2.2` (KF seesaw & example) → `§9.2.3`–`§9.2.4` (PF, circular mean & simulation) → `§9.3` core (GNN/JPDA intuition, PHD area/cake, OSPA/GOSPA) → `§9.4`–`§9.5` | Complete the end-to-end chain: `KF → PF → circular mean → multi-target intuition → dual-clock closed loop` |
| **Track 2 · `[★★ Advanced]` & `[★★★ Specialized]`** | `§9.2.5` (variable-step/Langevin/EKF/UKF/IMM/3-D vMF selection) and [Advanced Deep Dive](../deep-dives_en/separation-tracking-advanced.md#3-advanced-tracking-itô-sdes-ukf-fourth-order-moments-and-gm-phd--ospa) | Dive on demand into exact Itô discretization, UKF fourth-order moments, spherical vMF, GM-PHD, and LMB proofs |

> **Scope and Notation Charter**: This chapter is the book's **canonical reference for Kalman filtering and state tracking**. To distinguish measurement noise cleanly from array spatial covariance matrices $\mathbf R_{xx}$ and $\mathbf R_{nn}$, this chapter writes **measurement noise covariance as $\mathbf R_{\mathrm{obs}}$** (scalar $R_{\mathrm{obs}}$), process noise covariance as $\mathbf Q$, small positive constants or diagonal loading as $\varepsilon$, and STFT bin–frame indices as $[k,\ell]$.

<a name="sec-9-1"></a>

### 9.1 Problem Formulation and Acoustic Specifics

Chapter 4's localizer answers one framewise question: where did sound come from in this frame? Feeding raw framewise DOA angles straight into a beamformer exposes four indoor acoustic failure modes immediately:

1. **Speech Pauses**: Natural speech contains frequent syllable gaps and pauses. When a talker stops speaking, raw DOA estimates drop out and an unassisted beam loses lock.
2. **Reverberant Outliers**: Strong early reflections off glass walls or tables create false peaks tens of degrees off target. Chasing those peaks jerks the beam away from the talker.
3. **Branch-Cut Jumps**: Omnidirectional circular arrays wrap azimuth onto $[-180^\circ,180^\circ)$. Walking across the rear seam flips readings from $+179^\circ$ to $-179^\circ$, fooling linear smoothers into spinning all the way around.
4. **Dynamic Speaker Counts and Crossings**: People enter, leave, and cross paths in meetings. Raw localizers emit unlabeled peaks and never tell you which peak belongs to whom.

| Term | Meaning in This Chapter |
|---|---|
| State, Measurement, Innovation | Latent variables to estimate (such as azimuth and angular velocity), localizer reading, and current reading minus prior prediction |
| Prior, Posterior | State distribution before and after fusing the current frame's measurement |
| Covariance Matrix | Second central moment of estimation error; diagonal entries give component variances and off-diagonal entries capture error correlation |
| Voice Activity Detection (VAD) | Indicates whether speech evidence is present in the current frame; does not mean a talker has left the room |
| Track ID | Local persistent label maintained by the tracker; not equivalent to permanent speaker identity across long pauses |

#### From 1-D Angular Tracking to Range Observability

Start with the simplest practical state: **1-D horizontal azimuth motion** $\vec s_t=[\theta_t,\dot\theta_t]^\top$, pairing azimuth with angular velocity. People walk smoothly. If a talker sits at $30^\circ$ moving right at $5^\circ/\mathrm s$, inertia predicts $30.5^\circ$ across a brief silent pause until speech resumes and pulls the estimate back to measured bearing.

Expand to a 4-D planar state $\vec s_t=[x_t,y_t,\dot x_t,\dot y_t]^\top$ only when recovering Cartesian coordinates $(x,y)$, such as across distributed arrays. Under our book's clockwise azimuth convention ($+y$ as $0^\circ$, positive toward $+x$), an array centered at $(x_0,y_0)$ measures noiseless bearing $\theta=\operatorname{atan2}(x-x_0,y-y_0)$. Notice that $x-x_0$ comes first—opposite to standard polar $\operatorname{atan2}(y-y_0,x-x_0)$—so every module must lock the same argument order.

One geometric limit governs all bearings-only tracking: **a single stationary array measuring azimuth alone can never resolve range**. Place the array at the origin. Scaling initial position and constant velocity together by any positive factor $a>0$ produces a scaled trajectory $\vec p_a(t)=a\vec p(t)$ whose positive scale cancels out of the coordinate ratio at every instant:

$$\begin{aligned}
\vec p(t)&=\vec p_0+t\vec v,\\
\vec p_a(t)&=a\vec p_0+t(a\vec v)=a\vec p(t),\\
h(\vec p_a(t))&=h(\vec p(t)).
\end{aligned}\tag{9-1}$$

Accumulating more frames or switching to nonlinear filters lowers angular noise but cannot recover radial distance (see [E09-17](#e09-17) for the 4-D null-space proof and Fig. 56(a)–(b) in §9.2.1). Estimating 2-D position requires intersecting bearings from multiple arrays, near-field wavefront curvature, or known array motion ([Payne, 1989](https://doi.org/10.1080/00207178908559665)). Let us now build single-target tracking from the ground up with the linear Kalman filter.

<a name="sec-9-2"></a>

### 9.2 Single-Target Tracking (Canonical Kalman Filter Reference)

<a name="sec-9-2-1"></a>

#### 9.2.1 Intuition First: The Kalman "Trust Seesaw" and Five-Step Recursion

Forget matrices for a moment. Picture guessing a walking colleague's direction in a conference room from two imperfect clues:

- **Clue A (Predicted Prior)**: From last second's angle and pace, you expect them at $2.0^\circ$, with wide uncertainty (variance $P^-=4.0\ \mathrm{deg}^2$, std $2.0^\circ$).
- **Clue B (Sensor Measurement)**: The array just measured $7.0^\circ$ in a quiet room, so the reading is sharp (variance $R_{\mathrm{obs}}=1.0\ \mathrm{deg}^2$, std $1.0^\circ$).

Whom should you trust? The Kalman filter works like an automatic **trust seesaw**: whichever source has smaller variance pulls the fused estimate proportionally toward itself. Defining scalar Kalman gain $K\in[0,1]$:

$$K=\frac{P^-}{P^-+R_{\mathrm{obs}}},\qquad
\hat\theta^+=\hat\theta^-+K(z-\hat\theta^-),\qquad
P^+=(1-K)P^-.\tag{9-2}$$

**Quick Mental Check (KF Trust Seesaw, matching Fig. 212)**:

- **Vague prediction ($P^-=4.0$) vs. sharp measurement ($R_{\mathrm{obs}}=1.0$)**: Eq. (9-2) gives $K=4.0/(4.0+1.0)=\mathbf{0.80}$. The fused bearing shifts to $\hat\theta^+=2.0^\circ+0.80\times(7.0^\circ-2.0^\circ)=\mathbf{6.0^\circ}$ ($80\%$ sensor), while posterior variance drops to $P^+=(1-0.80)\times 4.0=\mathbf{0.80\ \mathrm{deg}^2}$—sharper than either clue alone!
- **Sharp prediction ($P^-=1.0$) vs. noisy measurement ($R_{\mathrm{obs}}=4.0$)**: The seesaw tips the other way. Gain drops to $K=1.0/(1.0+4.0)=\mathbf{0.20}$, so $\hat\theta^+=2.0^\circ+0.20\times 5.0^\circ=\mathbf{3.0^\circ}$ ($80\%$ prior), rejecting sensor jitter.

![Figure 212: Kalman gain "trust seesaw" and 1-D Gaussian fusion intuition](../figures_en/fig212_kf_trust_seesaw.png)

Figure 212 makes this uncertainty weighting immediate. Top panel (a) fuses a broad prior ($x^-=2.0, P^-=4.0$, orange curve) with a sharp measurement ($z=7.0, R_{\mathrm{obs}}=1.0$, blue curve): the green posterior shifts $80\%$ right to $\hat x=6.0$ and narrows beyond both inputs ($P^+=0.80$). Bottom panel (b) maps the $[0,1]$ trust ruler—noisy measurements ($R_{\mathrm{obs}}\gg P^-$) push $K\to 0$ to hold the prior, whereas sharp readings ($P^-\gg R_{\mathrm{obs}}$) pull $K\to 1$.

Defining **precision** as inverse variance $\tau=1/\sigma^2$, 1-D Gaussian fusion obeys a handy **precision-addition law**. Multiplying two independent Gaussian densities adds their precisions directly and weights their means by precision:

$$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2},\qquad
\hat s^+=\sigma_{\mathrm{post}}^2\left(\frac{\hat s^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right).$$

For a prior at $18^\circ$ ($\sigma_{\mathrm{pred}}=6^\circ$, precision $1/36$) and measurement at $30^\circ$ ($\sigma_{\mathrm{meas}}=3^\circ$, precision $1/9$), total precision sums to $5/36\approx 0.139\ \mathrm{deg}^{-2}$. Posterior std tightens to $\sigma_{\mathrm{post}}\approx 2.68^\circ$ and the mean lands at $27.6^\circ$ ($K=0.80$), as plotted in Fig. 155(a).

![Figure 155: 1-D Kalman precision-addition intuition and 2-D Mahalanobis chi-squared innovation gating](../figures_en/fig155_kalman_precision_chi2_gate.png)

Now lift this scalar intuition to general vectors and matrices. Let $\vec s_t\in\mathbb R^d$ be the state, $\vec z_t\in\mathbb R^p$ the observation, and $\vec v_t\sim(\vec 0,\mathbf Q)$ and $\vec w_t\sim(\vec 0,\mathbf R_{\mathrm{obs}})$ zero-mean uncorrelated white noises in the linear model $\vec s_t=\mathbf F\vec s_{t-1}+\vec v_t$ and $\vec z_t=\mathbf H\vec s_t+\vec w_t$. Tracking cycles through **Predict → Gate → Update**, summarized alongside particle filtering in Fig. 104:

![Figure 104: Recursive Bayesian tracking (predict–gate–update) and Kalman filter vs. particle filter](../figures_en/fig104_bayesian_kf_vs_pf.png)

Figure 104 frames the entire chapter. In general continuous spaces, recursive Bayesian tracking alternates the prediction integral $p(\vec s_t\mid\vec z_{1:t-1})=\int p(\vec s_t\mid\vec s_{t-1})p(\vec s_{t-1}\mid\vec z_{1:t-1})\,\mathrm d\vec s_{t-1}$ with Bayesian update $p(\vec s_t\mid\vec z_{1:t})\propto p(\vec z_t\mid\vec s_t)p(\vec s_t\mid\vec z_{1:t-1})$. For linear-Gaussian models, both integrals close analytically into the **five-step Kalman recursion** ([Kalman, 1960](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf); matrix preliminaries in [Chapter 0, §0.5](00_math-foundations.md#sec-0-5)):

1. **State prediction**:

$$\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1}.\tag{9-3}$$

2. **Covariance prediction**: Taking the outer-product expectation of prior error $\vec e_t^-=\mathbf F\vec e_{t-1}+\vec v_t$ zeroes the uncorrelated cross-terms:

$$\mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q.\tag{9-4}$$

3. **Innovation covariance and optimal Kalman gain** (minimizing posterior error trace $\operatorname{tr}(\mathbf P_t)$):

$$\begin{aligned}
\mathbf S_t&=\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R_{\mathrm{obs}},\\
\mathbf K_t&=\mathbf P_t^-\mathbf H^\top\mathbf S_t^{-1}.
\end{aligned}\tag{9-5}$$

4. **State update** (for scalar azimuth $p=1$, write $\theta_t^{\mathrm{obs}}$ and scalar innovation $\nu_t$):

$$\begin{aligned}
\vec\nu_t&=\vec z_t-\mathbf H\hat{\vec s}_t^-,\\
\hat{\vec s}_t&=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t.
\end{aligned}\tag{9-6}$$

5. **Covariance update** (textbook shorthand vs. numerically robust **Joseph form**):

$$\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-.\tag{9-7}$$

In production code, subtracting nearly equal matrices in Eq. (9-7) can lose symmetry or produce negative variances at high SNR or under clamped gains. Expanding the outer-product expectation of posterior error $\vec e_t=(\mathbf I-\mathbf K_t\mathbf H)\vec e_t^--\mathbf K_t\vec w_t$ directly gives the **Joseph stabilized form** with $\mathbf A_t=\mathbf I-\mathbf K_t\mathbf H$, which guarantees symmetry and positive semidefiniteness for **any** fixed gain $\mathbf K_t$:

$$\mathbf P_t=\mathbf A_t\mathbf P_t^-\mathbf A_t^\top+\mathbf K_t\mathbf R_{\mathrm{obs}}\mathbf K_t^\top.\tag{9-8}$$

For any nonzero vector $\vec u$, $\vec u^\top\mathbf P_t\vec u=(\mathbf A_t^\top\vec u)^\top\mathbf P_t^-(\mathbf A_t^\top\vec u)+(\mathbf K_t^\top\vec u)^\top\mathbf R_{\mathrm{obs}}(\mathbf K_t^\top\vec u)\ge 0$ holds automatically. Take scalar $P^-=4, R_{\mathrm{obs}}=1$ with a clamped suboptimal gain $k=0.5$: Joseph Eq. (9-8) evaluates the true variance $1.25$, while shorthand $(1-k)P^-$ wrongly claims $2.0$. At overshoot $k=1.2$, shorthand even returns an impossible $-0.8$.

**Circular Angle Wrapping.** On an omnidirectional array spanning $[-180^\circ,180^\circ)$, predicted $+179^\circ$ and measured $-179^\circ$ are only $+2^\circ$ apart, yet plain subtraction yields $-358^\circ$. Wrap angular innovations onto the shortest circular arc before updating, and wrap only the angle state afterward—never wrap angular velocity, and never apply $360^\circ$ wrapping to a wall-mounted linear array restricted to $[-90^\circ,90^\circ]$:

$$\operatorname{wrap}_{180}(\alpha)=\bigl((\alpha+180^\circ)\bmod 360^\circ\bigr)-180^\circ.\tag{9-9}$$

**Innovation Gating: Blocking Wall-Reflection Outliers.** Screen every candidate peak before updating using the dimensionless **Normalized Innovation Squared (NIS)**, or squared Mahalanobis distance:

$$\varepsilon_\nu=\vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t,\qquad (p=1:\ \varepsilon_\nu=\nu_t^2/S_t).\tag{9-10}$$

Cholesky whitening $\mathbf S_t=\mathbf L\mathbf L^\top$ reveals that, prior to gating under a consistent model, $\varepsilon_\nu=\|\mathbf L^{-1}\vec\nu_t\|_2^2$ follows a $\chi_p^2$ distribution. In Fig. 155(b), 2-D $95\%$ and $99\%$ gates lie at $5.99$ and $9.21$, rejecting the reverberant outlier (red cross, $d_M^2=24.0$) before it contaminates the track.

For 1-D bearings ($p=1$), $\varepsilon_\nu\le 9$ matches a $3\sigma$ interval. Although $\varepsilon_\nu$ is dimensionless, converting degrees to radians requires scaling $\mathbf P$, $\mathbf Q$, and $\mathbf R_{\mathrm{obs}}$ together by $(\pi/180)^2$; otherwise gating breaks completely.

**Correlated-Measurement Trap Under Heavy STFT Overlap.** Standard $75\%$ STFT overlap correlates noise across adjacent frames ($|\rho|<1$). Treating consecutive readings as independent white noise makes the filter severely overconfident. Give static prior $x\sim\mathcal N(0,1)$ two unit readings $\vec z=[1,1]^\top$ with noise covariance $\mathbf R_{\mathrm{obs}}=\begin{bmatrix}1&\rho\\\rho&1\end{bmatrix}$; the exact joint posterior is

$$\mathbf K=\frac{[1,\ 1]}{3+\rho},\qquad
m^+=\frac{2}{3+\rho},\qquad
P^+=\frac{1+\rho}{3+\rho}.\tag{9-11}$$

A naive filter assuming $\rho=0$ fixes $\mathbf K_{\mathrm{naive}}=[1/3,1/3]$ and claims nominal variance $1/3\approx 0.333$. Plugging $\mathbf K_{\mathrm{naive}}$ into Joseph Eq. (9-8) exposes its true MSE as $(3+2\rho)/9$: at $\rho=0.9$, optimal variance is $0.487$ while naive MSE climbs to $0.533$, reaching $5/9\approx 0.556$ as $\rho\to 1$—worse than a single reading ($0.5$). Figure 56 unites bearings-only scale ambiguity and correlated-measurement degradation (proof in [E09-17](#e09-17)):

![Figure 56: Information limits of correlated measurements and bearings-only scale ambiguity](../figures_en/fig56_tracking_information.png)

Reading Fig. 56 pairs both fundamental boundaries cleanly. In top panels (a) and (b), trajectory $(1+t,2)$ and doubled trajectory $(2+2t,4)$ share identical azimuths at every instant, proving that a single stationary bearings-only array cannot resolve range. In bottom panel (c), optimal variance (solid blue) approaches the single-reading floor $0.5$ as $\rho\to 1$, while the naive independent filter claims a flat $0.333$ (dashed red) even as its true MSE (orange dash-dot) climbs to $0.556$.

<a name="sec-9-2-2"></a>

#### 9.2.2 Worked Example 9-1: Single-Step Kalman Filter Hand Check

Let us walk through Eqs. (9-3)–(9-7) with exact numbers for a smoothly moving speaker with state $\vec s_t=[\theta_t,\dot\theta_t]^\top$ ($\mathrm{deg}$, $\mathrm{deg/frame}$):

- Previous posterior: $\hat{\vec s}_{t-1}=[30,\ 0.5]^\top$, $\mathbf P_{t-1}=\operatorname{diag}(4,\ 0.25)$.
- Model and reading: $\mathbf F=\begin{bmatrix}1&1\\0&1\end{bmatrix}$, $\mathbf Q=\operatorname{diag}(0.1,\ 0.01)$, $\mathbf H=[1,\ 0]$, measurement $\theta_t^{\mathrm{obs}}=32^\circ$, and scalar variance $R_{\mathrm{obs}}=25\ \mathrm{deg}^2$ (std $5^\circ$).

**Step 1 (Predict state)**: $\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1}=[30+0.5,\ 0.5]^\top=[30.5,\ 0.5]^\top$.

**Step 2 (Predict covariance)**: Evaluate $\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$ via Eq. (9-4):

$$\mathbf P_t^-=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}+\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}=\begin{bmatrix}4.35&0.25\\0.25&0.26\end{bmatrix}.$$

Angle variance rises from $4$ to $4.35$ (std $2.09^\circ$). Positive off-diagonal correlation $+0.25$ appears because velocity errors push next-frame angles in the same direction.

**Step 3 (Kalman gain)**: Since $\mathbf H=[1,0]$ selects the top-left entry, $S_t=4.35+25=29.35\ \mathrm{deg}^2$, giving

$$\mathbf K_t=\frac{1}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}\approx\begin{bmatrix}0.148\\0.0085\end{bmatrix}.$$

Because measurement variance ($25$) far exceeds prediction variance ($4.35$), azimuth absorbs only $14.8\%$ of the innovation. Even without a velocity sensor, positive cross-covariance $0.25$ gently nudges angular velocity upward.

**Step 4 (Update state)**: Innovation is $\nu_t=32^\circ-30.5^\circ=1.5^\circ$ (no seam crossing). Keeping exact fractions gives

$$\hat{\vec s}_t=\begin{bmatrix}30.5\\0.5\end{bmatrix}+\frac{1.5}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}\approx\begin{bmatrix}30.722\\0.513\end{bmatrix}.$$

**Step 5 (Update covariance)**: Substituting unrounded fractional gains avoids rounding asymmetry:

$$\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-\approx\begin{bmatrix}3.705&0.213\\0.213&0.258\end{bmatrix}.$$

**Interpretation and boundaries**: Fusing the reading tightens angle std from $2.09^\circ$ to $1.92^\circ$. If the speaker pauses next frame, skip Steps 3–5 and coast via Steps 1–2 while variance grows naturally. Conversely, feeding an ungated $85^\circ$ wall reflection shrinks nominal covariance while dragging the track far off target. Note that negative initial cross-covariance can occasionally reduce a diagonal variance for one step, though uncorrelated or positively correlated states expand monotonically during dropouts.

The table below summarizes engineering trade-offs across six single-target tracker families:

| Family | Core Mechanism | Strengths | Limits and Scope |
|---|---|---|---|
| Moving Average / Median | Window smoothing or mode | Zero covariance recursion | High lag, misses maneuvers, vulnerable to multi-source clutter |
| Fixed-Gain $\alpha$-$\beta$ | Offline steady-state gains | Ultra-low compute | Mismatches under jittery frame rates or rapid SNR shifts |
| **Kalman Filter (KF)** | Linear-Gaussian prediction + uncertainty weighting | LMMSE optimal for linear-Gaussian models | Needs gating for outliers; unimodal assumption |
| EKF / UKF | Tangent linearization / Sigma-point moments | Handles nonlinear position-to-bearing maps | Still unimodal; distorts near array-center singularity |
| IMM | Multiple motion modes mixed each frame | Balances standing pauses with sudden walking | Compute scales with mode count; needs transition tuning |
| **Particle Filter (PF / SIR)** | Weighted random sample cloud | Captures non-Gaussian and multimodal posteriors | Needs resampling and clutter likelihoods to prevent collapse |

<a name="sec-9-2-3"></a>

#### 9.2.3 Particle Filter Four-Panel Comic, Equispaced Comb, and `±179°` Circular Mean

Kalman filters squeeze the posterior into one unimodal bell curve. When a strong wall reflection creates a direct peak and a mirror peak at once, a single ellipse lands in the empty gap between them. A **Particle Filter (PF)** drops the bell-curve assumption entirely: scatter a cloud of weighted "beads" (particles $\{\vec x_t^{(i)},w_t^{(i)}\}_{i=1}^N$), inflate beads that match the observation, and let the cloud shape trace any multimodal posterior directly.

![Figure 213: Particle filter four-panel comic and the ±179° circular compass trap](../figures_en/fig213_pf_comic_and_circular_compass.png)

Read the **four-panel comic** in Fig. 213(a) to grasp the full loop in ten seconds:

1. **Scatter beads (prior propagation)**: Push all $N$ beads forward one step using the motion model.
2. **Score and inflate/deflate (likelihood weighting)**: Score each bead against the new DOA reading. Beads near the peak grow fat (higher weight); distant beads shrink.
3. **Sweep with an equispaced comb (systematic resampling)**: Drag an equispaced comb across cumulative weights. Fat beads clone multiple copies; tiny beads vanish.
4. **Add jitter (process noise)**: Perturb the equal-weight clones slightly so they spread out instead of sticking on one exact point.

The standard **SIR / Bootstrap particle filter** draws proposals from the transition prior so transition and proposal densities cancel out, leaving:

$$\begin{aligned}
\tilde w_t^{(i)}&=w_{t-1}^{(i)}\,g(z_t\mid x_t^{(i)}),\\
w_t^{(i)}&=\frac{\tilde w_t^{(i)}}{\sum_{j=1}^N\tilde w_t^{(j)}},\qquad
N_{\mathrm{eff}}=\frac{1}{\sum_{i=1}^N\bigl(w_t^{(i)}\bigr)^2}.
\end{aligned}\tag{9-12}$$

Watch three details carefully. First, if the previous frame skipped resampling, old weights $w_{t-1}^{(i)}$ carry all past evidence—dropping them erases history (see [E09-07](#e09-07)). Second, **effective sample size $N_{\mathrm{eff}}$** tracks weight balance: $N_{\mathrm{eff}}=N$ for uniform weights and $N_{\mathrm{eff}}=1$ when one bead holds $100\%$ weight; systems usually resample only when $N_{\mathrm{eff}}<N/2$. Third, outlier robustness comes not from particles alone, but from adding a **uniform clutter floor** or heavy-tailed Student-$t$ tail to likelihood $g(z\mid x)$.

**3-Bead Equispaced Comb Hand Check**: Place $3$ bearing beads at $(10^\circ,\ 20^\circ,\ 30^\circ)$ with normalized weights $[0.1,\ 0.7,\ 0.2]$. Cumulative weights partition $[0,1)$ into three intervals: Bead 1 takes $[0,\ 0.1)$, fat Bead 2 takes $[0.1,\ 0.8)$, and Bead 3 takes $[0.8,\ 1.0)$. Draw one random start $u_0=0.15\in[0,1/3)$ for a **$3$-tooth equispaced comb** (spacing $1/3\approx 0.333$):

- Tooth 1 ($0.15$) lands in $[0.1,0.8)$ $\to$ picks fat Bead **$20^\circ$**.
- Tooth 2 ($0.483$) lands again in $[0.1,0.8)$ $\to$ clones fat Bead **$20^\circ$**.
- Tooth 3 ($0.817$) lands in $[0.8,1.0)$ $\to$ picks Bead 3 **$30^\circ$**.

Tiny Bead $10^\circ$ disappears, fat Bead $20^\circ$ clones twice, and the new cloud $(20^\circ,\ 20^\circ,\ 30^\circ)$ resets to equal weights $[1/3,\ 1/3,\ 1/3]$. Always compute point estimates **before** resampling while exact weights are intact (see [E09-03](#e09-03) for $N=4$ CDF indexing).

**Two Classic Failure Modes**: Skipping resampling across many frames causes **weight degeneracy**—for example, $3$ particles receiving $10$ identical readings concentrate $98.7\%$ weight onto one particle ($N_{\mathrm{eff}}\approx 1.03$). Conversely, resampling without adding process-noise jitter causes **sample impoverishment**: all particles collapse onto one value like $30^\circ$, reporting $N_{\mathrm{eff}}=N$ even though exploration is dead.

#### The Circular Compass Trap: Why `(+179° + (-179°)) / 2 = 0°` Fails Catastrophically

Point estimation hides a lethal trap at the $\pm 180^\circ$ seam. Look at the compass in Fig. 213(b) and try this quick mental check: suppose a speaker stands directly behind the array, and two equal-weight particles estimate **$+179^\circ$** and **$-179^\circ$**—just $2^\circ$ apart.

- **Arithmetic mean disaster**: Plain averaging computes $\frac{+179^\circ+(-179^\circ)}{2}=\mathbf{0^\circ}$. A speaker behind the array gets steered straight ahead—a **$180^\circ$ error**!
- **Unit-circle phasor rescue**: Convert each angle $\phi_i$ (in radians) to a unit arrow $(\cos\phi_i,\sin\phi_i)$ and average the vectors:

$$C=\frac{1}{2}\bigl(\cos 179^\circ+\cos(-179^\circ)\bigr)\approx -0.99985,\qquad S=\frac{1}{2}\bigl(\sin 179^\circ+\sin(-179^\circ)\bigr)=0.$$

Taking the four-quadrant arctangent gives $\bar\phi=\operatorname{atan2}(0,\ -0.99985)=\mathbf{180^\circ}$, pointing straight back to the speaker.

In general, the circular phasor mean and resultant concentration length $\rho\in[0,1]$ are defined as (see [E09-12](#e09-12) for the antipodal $\pm 90^\circ$ case where $\rho=0$):

$$C=\sum_{i=1}^N w_i\cos\phi_i,\qquad
S=\sum_{i=1}^N w_i\sin\phi_i,\qquad
\bar\phi=\operatorname{atan2}(S,C),\qquad
\rho=\sqrt{C^2+S^2}.\tag{9-13}$$

**2-D Circular von Mises Intuition.** Angles live on a circle, not the real line. A standard Gaussian $\exp(-(\theta-\mu)^2/(2\sigma^2))$ leaves a cut discontinuity at $\pm 180^\circ$. Replacing the squared angle difference with a periodic cosine yields the **2-D von Mises distribution**—the circular analog of a normal distribution:

$$f_{\mathrm{vM}}(\theta;\mu,\kappa_{\mathrm{vM}})=\frac{1}{2\pi I_0(\kappa_{\mathrm{vM}})}\exp\!\bigl(\kappa_{\mathrm{vM}}\cos(\theta-\mu)\bigr),\qquad \theta\in[-\pi,\pi).\tag{9-14}$$

Here $I_0(\cdot)$ is the zeroth-order modified Bessel normalization constant. For small offsets $\delta=\theta-\mu$, $\cos\delta\approx 1-\delta^2/2$, so the exponent reduces to $\exp(-\kappa_{\mathrm{vM}}\delta^2/2)$—dimensionless concentration $\kappa_{\mathrm{vM}}\ge 0$ acts just like local Gaussian precision $1/\sigma^2$. At $\kappa_{\mathrm{vM}}=0$ the density flattens into a uniform circle, while large $\kappa_{\mathrm{vM}}$ sharpens the peak. Use Eq. (9-14) for wide-error circular particle likelihoods.

#### 10-Line All-in-One Micro-Code & `toy10` Fault Injection

Verify all three core mechanisms—the KF seesaw, 3-bead comb resampling, and `±179°` circular averaging—in 10 lines of pure NumPy:

```python
import numpy as np
# 1) KF trust seesaw (matching Fig. 212): prior 2.0 deg (var 4.0) vs meas 7.0 deg (var 1.0) -> K=0.80, post=6.0 deg
K = 4.0 / (4.0 + 1.0); x_post = 2.0 + K * (7.0 - 2.0)
# 2) 3-bead systematic comb resampling: weights [0.1, 0.7, 0.2], offset u0=0.15
x3, w3 = np.array([10., 20., 30.]), np.array([0.1, 0.7, 0.2])
idx = np.searchsorted(np.cumsum(w3), 0.15 + np.arange(3) / 3.0)
# 3) +-179 deg circular mean vs arithmetic mean trap (0 deg error vs 180 deg exact)
ang = np.array([179.0, -179.0]); rad = np.radians(ang)
circ = np.degrees(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())) % 360
print(f"K={K:.2f}, x+={x_post:.1f} | comb={x3[idx]} | linear={ang.mean():.1f} vs circ={circ:.1f}")
```

Next, run the full micro-toy [`micro_toys/toy10_kf_pf_circular.py`](../micro_toys/toy10_kf_pf_circular.py) from the repository root with `--en` to trigger both classic failures via `--break`:

```bash
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --en
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --break linear_mean_179 --en
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --break no_resample --en
```

<a name="sec-9-2-4"></a>

#### 9.2.4 Single-Target Tracking Simulation and Dropout Boundaries

Figure 21 tests a $200$-particle mixture-likelihood filter (Gaussian target plus $0.1$ uniform clutter floor) under $20\%$ random wall reflections and a $10$-frame speech pause (frames $48$–$57$):

![Figure 21: Single-target particle-filter tracking and effective sample size evolution](../figures_en/fig21_tracking.png)

Comparing both panels yields two practical diagnostics:

- **Left panel (a)**: Scattered gray reflection outliers are absorbed smoothly by the uniform clutter floor, keeping the dashed red track locked onto the black sinusoidal truth. Across the shaded pause window, particles coast along their pre-pause negative angular velocity and re-lock immediately once speech resumes.
- **Right panel (b)**: Whenever $N_{\mathrm{eff}}$ drops below $N/2=100$, systematic resampling restores uniform weights. During the silent pause (frames $48$–$57$), no observations multiply the weights, so $N_{\mathrm{eff}}$ sits flat near $169$. **Do not mistake a high flat $N_{\mathrm{eff}}$ during silence for high confidence**—it only means weights stopped changing while particle spread keeps widening under process noise.

Pure NumPy implementations live in [`codes/chapters/ch09/core/tracking.py`](../codes/chapters/ch09/core/tracking.py), providing `ConstantVelocityKalman` (in seconds, with Joseph Eq. (9-8) and wrapping) and log-domain `CircularParticleFilter`. Cross-chapter baselines run via `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`.

<a name="sec-9-2-5"></a>

#### 9.2.5 Motion Switching and Nonlinear Observation Selection `[★★ Advanced]`

> First-pass readers can proceed straight to [§9.3 Multi-Target Tracking](#sec-9-3). Return here when handling variable frame intervals, distributed coordinate fusion, stop-and-go maneuvers, or 3-D spherical tracking. Full Itô stochastic integral proofs and UKF fourth-order moment derivations live in the [Advanced Deep Dive, §3](../deep-dives_en/separation-tracking-advanced.md#3-advanced-tracking-itô-sdes-ukf-fourth-order-moments-and-gm-phd--ospa).

**1. Variable Time Steps and Damped Velocity Models.** Dropped frames or asynchronous callbacks produce variable intervals $h>0$ ($\mathrm s$). Continuous white angular acceleration of intensity $q$ ($\mathrm{deg}^2/\mathrm s^3$) satisfies semigroup consistency $\mathbf Q(2h)=\mathbf F(h)\mathbf Q(h)\mathbf F(h)^\top+\mathbf Q(h)$ (derived in [E09-04](#e09-04)):

$$\mathbf F(h)=\begin{bmatrix}1&h\\0&1\end{bmatrix},\qquad
\mathbf Q(h)=q\begin{bmatrix}h^3/3&h^2/2\\h^2/2&h\end{bmatrix}.\tag{9-15}$$

Constant-velocity coasting can carry a beam past a talker who stops and falls silent. [Ward et al. (2003)](https://doi.org/10.1109/TSA.2003.818112) introduced the damped **Langevin (Ornstein–Uhlenbeck) velocity model** with damping rate $\beta>0$ and steady-state speed std $\bar v$. Setting $a=e^{-\beta h}$ and $b=\bar v\sqrt{1-a^2}$, velocity decays smoothly toward zero during pauses via $\dot\theta_t=a\dot\theta_{t-1}+bu_t$ ($u_t\sim\mathcal N(0,1)$). Exact $\mathbf F_{\mathrm{OU}}$ and $\mathbf Q_{\mathrm{OU}}$ formulas appear in [Advanced Deep Dive §3.1](../deep-dives_en/separation-tracking-advanced.md#31-variable-step-motion-and-exact-itô-discretization-ou-process), and the full Singer maneuvering acceleration derivation with cancellation-safe small-step expansions appears in [Advanced Deep Dive §3.4](../deep-dives_en/separation-tracking-advanced.md#34-singer-maneuvering-acceleration-model-and-small-step-cancellation-safe-discretization).

**2. Nonlinear Observations: EKF Tangent Jacobian vs. UKF Sigma Points.** For planar state $[x,y,\dot x,\dot y]^\top$, array center $(x_0,y_0)$, displacement $(a,b)=(x-x_0,y-y_0)$, and $r^2=a^2+b^2>0$, differentiating our azimuth convention $h=\operatorname{atan2}(a,b)$ gives the **EKF Jacobian** (checked in [E09-10](#e09-10)):

$$\mathbf H_t=\nabla_{\vec s}h(\hat{\vec s}_t^-)=\begin{bmatrix}b/r^2&-a/r^2&0&0\end{bmatrix},\qquad
\nu_t=\operatorname{wrap}_\pi\!\bigl(z_t-h(\hat{\vec s}_t^-)\bigr).\tag{9-16}$$

First-order EKF linearizes along a tangent plane and misses arc curvature. For $y=r_0\cos\delta\theta$ with $r_0=2\ \mathrm m$ and $\sigma_\theta=0.4\ \mathrm{rad}$, the exact mean is $r_0 e^{-\sigma_\theta^2/2}\approx 1.846\ \mathrm m$, whereas EKF predicts $2.00\ \mathrm m$.

The **Unscented Kalman Filter (UKF)** ([Julier & Uhlmann, 2004](https://doi.org/10.1109/JPROC.2003.823141)) avoids derivatives. For an $L$-dimensional prior $(\vec m,\mathbf P)$, set $\lambda=\alpha^2(L+\kappa)-L$ and $\mathbf A\mathbf A^\top=(L+\lambda)\mathbf P$ to build $2L+1$ symmetric Sigma points $\vec\chi_0=\vec m$, $\vec\chi_i=\vec m+\vec A_i$, and $\vec\chi_{i+L}=\vec m-\vec A_i$.

Assign weights $W_0^{(m)}=\lambda/(L+\lambda)$, $W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta$, and $W_i=1/[2(L+\lambda)]$ ($\beta=2$ for Gaussians). Propagating these points through $h(\cdot)$ cuts the polar cosine bias from $0.154\ \mathrm m$ to $0.0041\ \mathrm m$. Fourth-order proofs and negative-weight bounds appear in [Advanced Deep Dive §3.2](../deep-dives_en/separation-tracking-advanced.md#32-ekf-curvature-bias-and-ukf-fourth-order-moment-proof), and the even-function boundary is tested in [E09-11](#e09-11).

**3. Interacting Multiple Models (IMM) and the Spread-of-Means Law.** When talkers alternate between standing still and walking, **IMM** ([Blom & Bar-Shalom, 1988](https://doi.org/10.1109/9.1299)) runs $M$ motion modes in parallel and mixes initial states each frame using transition matrix $\mathbf T$. One identity recurs across IMM, JPDA, and GM-PHD—**Lemma 9-1 (Gaussian Mixture Spread-of-Means Law)**. Collapsing weighted Gaussians $(w_i,\vec m_i,\mathbf P_i)$ into one Gaussian sums weighted internal covariances plus the outer-product spread of their means:

$$\bar{\vec m}=\sum_i w_i\vec m_i,\qquad
\vec\delta_i=\vec m_i-\bar{\vec m},\qquad
\bar{\mathbf P}=\sum_i w_i\bigl(\mathbf P_i+\vec\delta_i\vec\delta_i^\top\bigr).\tag{9-17}$$

Each IMM frame runs four steps:

1. Mix initial states backward using $c_j=\sum_i\mu_i T_{ij}$ and $\mu_{i|j}=\mu_i T_{ij}/c_j$, feeding Eq. (9-17) to form $(\hat{\vec s}_j^0,\mathbf P_j^0)$.
2. Run each mode's predict-and-update filter in parallel.
3. Update mode probabilities $\mu_j^+\propto c_j e^{\ell_j}$ via log-sum-exp using complete normalized log-likelihoods $\ell_j=-\frac{1}{2}\ln(2\pi S_j)-\frac{\nu_j^2}{2S_j}$.
4. Merge outputs into $(\bar{\vec s},\bar{\mathbf P})$ via Eq. (9-17). During dropouts, skip Step 3 and advance $\vec\mu^+=\vec\mu\mathbf T$ (checked in [E09-09](#e09-09) and [E09-18](#e09-18)).

![Figure 125: EKF vs. UKF under polar nonlinearity and the four-stage IMM interaction loop](../figures_en/fig125_ekf_ukf_imm_tracking.png)

Figure 125 brings both concepts into one view. In left panel (a), the dashed EKF ellipse stays centered on the tangent at $y=2.0\ \mathrm m$, while UKF Sigma points track the curved cloud's true centroid at $1.85\ \mathrm m$. Right panel (b) diagrams the four-stage IMM cycle: interaction mixing → parallel filtering → likelihood update → combined output.

**4. 3-D Attitude Rotation, Tangent-Plane Projection, and Spherical vMF Conjugacy `[★★★ Specialized]`.** Mobile 3-D tracking aligns unit direction vectors across frames. With horizontal azimuth $\theta$ (clockwise from $+y$ toward $+x$), elevation $\phi_{\mathrm{el}}$ (toward $+z$), and array-to-world rotation $\mathbf R_{\mathrm{WA}}\in\mathrm{SO}(3)$, the unit vector transform, radial-free tangent projection, and solid-angle area element ($\beta=\phi_{\mathrm{el}}$) are:

$$\begin{aligned}
\vec u_{\mathrm A}&=\begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta\\\cos\phi_{\mathrm{el}}\cos\theta\\\sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\vec u_{\mathrm W}=\mathbf R_{\mathrm{WA}}\vec u_{\mathrm A},\qquad
\mathbf J=\frac{\mathbf I-\vec u\vec u^\top}{\|\vec v\|_2},\qquad
\mathbf C_u\approx\mathbf J\mathbf C_v\mathbf J^\top,\qquad
\mathrm d\Omega=\cos\beta\,\mathrm d\theta\,\mathrm d\beta.
\end{aligned}\tag{9-18}$$

The spherical **von Mises–Fisher (vMF) distribution** $f(\vec u;\vec m,k)=\frac{k}{4\pi\sinh k}e^{k\vec m^\top\vec u}$ removes zenith pole singularities. Multiplying by a directional likelihood $\propto e^{k_y\vec y^\top\vec u}$ adds natural parameter vectors directly: $\vec\eta^+=k_0\vec m_0+k_y\vec y$, $k_+=\|\vec\eta^+\|_2$, $\vec m_+=\vec\eta^+/k_+$, and Euclidean expectation $\mathbb E[\vec u]=(\coth k_+-1/k_+)\vec m_+$ (worked in [E09-20](#e09-20)).

<a name="sec-9-3"></a>

### 9.3 Multi-Target Tracking

<a name="sec-9-3-1"></a>

#### 9.3.1 Data Association and Target Count

When multiple talkers overlap, alternate turns, or cross paths, the localizer outputs an unlabeled detection set $Z_t=\{z_{t,1},\ldots,z_{t,m_t}\}$ each frame. Pauses cause missed detections and reflections add false alarms, so $m_t$ rarely equals the true speaker count. Multi-target trackers must therefore solve **data association** (matching peaks to tracks) and **cardinality estimation** (counting active sources) together. Five major families tackle this trade-off:

| Family | Representative Methods | Core Idea | Acoustic Strengths and Costs |
|---|---|---|---|
| Hard Assignment | **GNN (Hungarian)** | Minimum-cost 1-to-1 matching inside Mahalanobis gates | Lightweight and fast; slight noise near crossings causes ID swaps |
| Soft / Deferred Association | **JPDA / MHT** | Soft-weight all valid joint events, or keep branch trees until later frames | Preserves honest uncertainty at crossings; combinations grow fast in crowds |
| **Unlabeled RFS** | **PHD / GM-PHD / CPHD** | Propagate first-order intensity whose integral counts targets without explicit matching | Polynomial compute; native birth/death; no native track IDs |
| **Labeled RFS** | **LMB / $\delta$-GLMB** | Attach birth labels and existence probabilities $r^{(i)}$ to each potential source | Outputs continuous track IDs natively; requires hypothesis pruning |
| Track-Before-Detect / Neural | **TBD / Sequence Nets** | Consume continuous SRP-PHAT spatial spectra directly without peak thresholds | Preserves weak low-SNR syllables; demands consistent spectrum scaling or domain match |

<a name="sec-9-3-2"></a>

#### 9.3.2 Hard/Soft Association and PHD "Area Counting + Observation Cake Slicing"

First compare the two classic association routes—**GNN hard assignment** and **JPDA soft association**. In Fig. 105, Mahalanobis ellipses $d_{ij}^2\le\gamma_G$ screen distant clutter first; inside the overlapping gate zone, the two methods diverge:

![Figure 105: Multi-target Mahalanobis gating ellipses, Hungarian hard assignment, and JPDA soft weights](../figures_en/fig105_multitarget_gating_jpda.png)

- **GNN Augmented Cost Matrix**: For $T$ tracks and $m$ detections, append a $T\times T$ missed-detection diagonal block (diagonal cost $\gamma_G$) next to the $T\times m$ Mahalanobis cost block ($+\infty$ outside gates), then solve global minimum-cost 1-to-1 matching via the Hungarian algorithm. Minimum total cost does not always maximize matched pairs, and hard pairing at crossings makes covariances overconfident.
- **JPDA Joint Probabilistic Soft Association**: Enumerate all valid 1-to-1 joint events $A$ (each track gets at most one detection, each detection serves at most one track, with detection rate $p_D$ and Poisson clutter density $\lambda_{\mathrm c}$). Sum normalized event likelihoods into marginal weights $\beta_{ij}$, then apply **Lemma 9-1 (Eq. 9-17)** to include association-uncertainty spread (worked in [E09-23](#e09-23)):

$$\begin{aligned}
L(A)&=(1-p_D)^{T-|A|}\prod_{(i,j)\in A}\frac{p_D\,\mathcal N(\vec z_j;\hat{\vec z}_i,\mathbf S_{ij})}{\lambda_{\mathrm c}},\qquad
\beta_{ij}=\sum_{A:\,(i,j)\in A}\frac{L(A)}{\sum_{A'}L(A')},\\
\bar{\vec m}_i&=\sum_j\beta_{ij}\vec m_{ij},\qquad
\bar{\mathbf P}_i=\sum_j\beta_{ij}\bigl(\mathbf P_{ij}+(\vec m_{ij}-\bar{\vec m}_i)(\vec m_{ij}-\bar{\vec m}_i)^\top\bigr).
\end{aligned}\tag{9-19}$$

At exact crossing symmetry, JPDA honestly widens covariance yet can still cause track coalescence. **MHT** preserves both competing branches in a hypothesis tree and prunes once speaker velocities separate on subsequent frames.

#### Escaping $N!$ Association Explosion: PHD "Area Counting + Observation Cake Slicing"

With four or five people talking, enumerating all valid 1-to-1 matchings quickly hits an $N!$ combinatorial wall. The **Probability Hypothesis Density (PHD) filter** takes a clever shortcut: instead of numbering individuals, maintain one continuous "speaker density curve" across azimuth—the intensity function $D_t(\theta)$. Figure 214 captures both core visuals:

![Figure 214: PHD multi-target intuition: counting targets by area and association-free observation cake slicing](../figures_en/fig214_phd_area_cake_intuition.png)

- **Figure 214(a) (Area Under the Curve = Expected Speaker Count)**: Two humps rise at $-35^\circ$ and $+40^\circ$, each holding area $\approx 1.0$. The total integral $\int D(\theta)\,\mathrm d\theta = 2.0$ immediately reads "two expected speakers." When someone leaves, their hump shrinks away; when a new person speaks, a birth hump rises automatically.
- **Figure 214(b) ("Observation Cake Slicing" Without Assignment)**: Treat a fresh DOA reading $z=-32^\circ$ as one whole "observation cake." Instead of making a brittle binary match, slice the cake softly by likelihood: nearby Peak 1 ($-35^\circ$) claims $82\%$ and locks in, distant Peak 2 ($+40^\circ$) takes only $8\%$, and clutter $\kappa(z)$ absorbs $10\%$. Factorial matching drops to polynomial work.

Under independent point targets with survival probability $p_S$, detection probability $p_D$, birth intensity $\gamma_{\mathrm b,t}$, and Poisson clutter $\kappa_t$, the PHD recursion (**GM-PHD** in closed-form Gaussian mixtures, [Vo & Ma, 2006](https://doi.org/10.1109/TSP.2006.881190); full derivation in [Advanced Deep Dive §3.3](../deep-dives_en/separation-tracking-advanced.md#33-multi-target-filtering-gm-phd-lmb-and-ospa--gospa--mota)) alternates prediction (survival + birth) and update (missed-detection carry-over + cake slicing):

$$\begin{aligned}
D_{t|t-1}(\vec x)&=\gamma_{\mathrm b,t}(\vec x)+\int f_t(\vec x\mid\vec\xi)p_S(\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi,\\
D_t(\vec x)&=(1-p_D)D_{t|t-1}(\vec x)+\sum_{\vec z\in Z_t}\frac{p_D\,g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z)+\int p_D\,g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi}.
\end{aligned}\tag{9-20}$$

**One-Peak-to-Two-Peak Mental Check (Matching `2.08` in Fig. 156(a))**: Start with one speaker at $-20^\circ$ (weight $1.0, p_S=0.95$) and a birth exploration peak at $+26^\circ$ (weight $w_{\mathrm b}=0.30$). Receive detections $\{-20^\circ,+26^\circ\}$ with $p_D=0.9$, $\kappa=0.001$, and $q=0.10$.

The two detections lift the surviving peak by $0.988$ and the birth peak by $0.964$. Merging with missed-detection remnants $0.095$ and $0.030$ yields peak weights **$1.083$** and **$0.994$**—both well above the $0.5$ extraction cutoff—for a total expected count $\int D(\theta)\,\mathrm d\theta = 1.083+0.994\approx\mathbf{2.08}$. A weight slightly above $1$ is normal because PHD weights measure Poisson expected count, not $[0,1]$ existence probability.

![Figure 156: Multi-target GM-PHD intensity evolution and three-term OSPA/GOSPA decomposition](../figures_en/fig156_gmphd_intensity_ospa_gospa.png)

Check Fig. 156 directly against those numbers. Panel (a) plots the exact birth–death cycle: predicted $0.95$ plus birth $0.30$ splits into two confirmed peaks ($1.08$ at $-20^\circ$, $0.99$ at $+26^\circ$, total integral **$2.08$**), while an undetected old peak falls below $0.5$ and gets pruned. Panel (b) contrasts how **OSPA and GOSPA** score localization error, misses, and false alarms.

**Labeled Single-Bernoulli Empty Update and Track-Before-Detect (TBD) `[★★★ Specialized]`.** PHD and CPHD carry no track IDs. **LMB and $\delta$-GLMB** bind each potential target to an immutable birth label $\ell^{(i)}=(t_b,k)$ and existence probability $r^{(i)}\in[0,1]$. Upon receiving an empty measurement set $Z=\varnothing$, single-Bernoulli existence updates via (checked in [E09-13](#e09-13) and [E09-22](#e09-22)):

$$r^+=\Pr(\text{exists}\mid Z=\varnothing)=\frac{r(1-p_D)}{1-rp_D}.\tag{9-21}$$

At $r=0.8$, high detection rate $p_D=0.9$ drops $r^+$ sharply to $0.286$, whereas pause-mode $p_D=0.1$ holds steady at $0.783$. **Track-Before-Detect (TBD)** skips peak picking by feeding continuous spatial spectra into particle likelihoods $g_{\mathrm{TBD}}\propto[\max(P_{\mathrm{SRP}},0)]^\zeta+\varepsilon_0$ with clutter floor $\varepsilon_0>0$ (full derivations in [Advanced Deep Dive §3.3](../deep-dives_en/separation-tracking-advanced.md#33-multi-target-filtering-gm-phd-lmb-and-ospa--gospa--mota)).

<a name="sec-9-3-3"></a>

#### 9.3.3 Two-Target Crossing Experiment and Multi-Target Metrics (OSPA / GOSPA / MOTA)

The hand-verifiable crossing example below (linking to [E09-06](#e09-06)) exposes the classic "exact positions, swapped IDs" trap. Reproduce it via `.venv/bin/python -m codes.chapters.ch09.tracking_crossing_dropout_demo`.

Take $\Delta t=1\ \mathrm s$: Track A starts at $20^\circ$ moving $+10^\circ/\mathrm s$, Track B starts at $60^\circ$ moving $-10^\circ/\mathrm s$, with $\mathbf P_0=\mathbf I$, $\mathbf Q=\operatorname{diag}(0.1,0.01)$, and $R_{\mathrm{obs}}=1\ \mathrm{deg}^2$. At $t=2\ \mathrm s$ they cross at $40^\circ$ (truth A $=41^\circ$, B $=39^\circ$), and at $t=3\ \mathrm s$ Speaker A pauses briefly:

| $t$ (s) | Truth A / B | Detections (True ID) | Hard GNN A / B | Swaps | Hard Error A / B | Oracle Error A / B | A Angle Var ($\mathrm{deg}^2$) |
|---|---|---|---|---:|---:|---:|---:|
| 1 | 30° / 50° | 30°(A), 50°(B) | A / B | 0 | 0.00° / 0.00° | 0.00° / 0.00° | 0.68 |
| 2 | 41° / 39° | 39°(B), 41°(A) | **B / A** | **2** | **1.68° / 1.68°** | 0.32° / 0.32° | 0.68 |
| 3 | 50° / 30° | 30°(B), A silent | Miss / B | 0 | 1.00° / 0.36° | 1.00° / 0.36° | 1.80 |
| 4 | 60° / 20° | 60°(A), 20°(B) | A / B | 0 | 0.28° / 0.18° | 0.28° / 0.18° | 0.79 |

At $t=2\ \mathrm s$, an exact cost tie makes hard assignment swap both readings, quintupling angular error even though the unlabeled point set $\{39^\circ,41^\circ\}$ is exact! During A's silence at $t=3\ \mathrm s$, positive velocity inertia carries A safely past B and re-locks at $t=4\ \mathrm s$. Under a $5^\circ/\mathrm s$ beam slew limit, two silent steps add deterministic steering lags of $5^\circ$ and $10^\circ$.

**Three Core Multi-Target Metrics** (matching Fig. 156(b), worked in [E09-14](#e09-14) and [E09-22](#e09-22)): For truth set $X$ ($m$ points), estimate set $Y$ ($n\ge m$ points, symmetric if swapped), cutoff $c>0$, order $p\ge 1$, and truncated circular distance $d_c(x,y)=\min(c,d(x,y))$:

$$\begin{aligned}
d_p^{(c)}(X,Y)&=\left[\frac{1}{n}\left(\min_{\pi}\sum_{i=1}^m d_c(x_i,y_{\pi(i)})^p+c^p(n-m)\right)\right]^{1/p}&&\text{(OSPA)},\\
D_{\mathrm G}^p(X,Y)&=\min_{\mathcal M}\left[\sum_{(i,j)\in\mathcal M}d(x_i,y_j)^p+\frac{c^p}{2}(m+n-2|\mathcal M|)\right]&&\text{(GOSPA, }\alpha=2\text{)},\\
\mathrm{MOTA}&=1-\frac{\sum_t(\mathrm{FN}_t+\mathrm{FP}_t+\mathrm{IDSW}_t)}{\sum_t g_t}&&\text{(tracks ID swaps)}.
\end{aligned}\tag{9-22}$$

**Three-Line Hand Check (Matching Fig. 156(b))**: Take $X=\{10^\circ,50^\circ\}$ and $Y=\{12^\circ,90^\circ\}$ with $p=1$ and $c=10^\circ$. Pair $10^\circ\leftrightarrow 12^\circ$ has error $2^\circ$, while $90^\circ$ lies $40^\circ>10^\circ$ from $50^\circ$. **OSPA** ([Schuhmacher et al., 2008](https://doi.org/10.1109/TSP.2008.920469)) normalizes by $n=2$ to give $(2+10)/2=\mathbf{6.0^\circ}$, which easy static targets can dilute. **GOSPA** ([Rahmathullah et al., 2017](https://arxiv.org/abs/1601.05585)) leaves the distant pair unmatched, cleanly decomposing localization ($2^\circ$) + miss ($5^\circ$) + false alarm ($5^\circ$) $= \mathbf{12.0^\circ}$.

Both OSPA and GOSPA score unlabeled single-frame sets, so a cross-frame ID swap still scores $0^\circ$. Always report **MOTA / IDSW** ([Bernardin & Stiefelhagen, 2008](https://doi.org/10.1155/2008/246309)) or [HOTA](https://doi.org/10.1007/s11263-020-01375-2) alongside set distance: swapping two tracks on Frame 2 ($\mathrm{IDSW}_2=2$ out of $4$ total truth instances) drops `MOTA` from $1.0$ to $0.50$. Upstream open-source tracker API differences are cataloged in the [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#tracking-upstream-audit).

<a name="sec-9-4"></a>

### 9.4 Interfacing Localization, Tracking, and Beamforming

Integrating a tracker into production hardware rarely fails on filter equations—it fails on four system interfaces: **dual-clock alignment, loudspeaker echo exclusion, audio-visual lag retrodiction, and track lifecycle limits**.

#### Filtering, Prediction, and Fixed-Lag Smoothing

Denote the state estimate for epoch $u$ given data up to frame $t$ by $\hat{\vec s}_{u|t}$. Causal filtering sets $u=t$, forward prediction ($u>t$) feeds real-time beamformers, and smoothing ($u<t$) refines offline segments or captions. In linear-Gaussian models, one-step **Rauch–Tung–Striebel (RTS) backward smoothing** matches linear regression (worked in [E09-15](#e09-15)):

$$\begin{aligned}
\mathbf C_t&=\mathbf P_{t|t}\mathbf F_{t+1}^\top(\mathbf P_{t+1|t})^{-1},\\
\vec m_{t|t+1}&=\vec m_{t|t}+\mathbf C_t(\vec m_{t+1|t+1}-\vec m_{t+1|t}),\\
\mathbf P_{t|t+1}&=\mathbf P_{t|t}+\mathbf C_t(\mathbf P_{t+1|t+1}-\mathbf P_{t+1|t})\mathbf C_t^\top.
\end{aligned}\tag{9-23}$$

#### Loudspeaker Echo Exclusion Zones and Audio-Visual Lag Retrodiction

On smart speakers or camera conference bars, tap the localization branch after linear AEC or multichannel WPE (see [Chapter 10, §10.1 Fig. 22](10_engineering-practice.md#sec-10-1)), then add two protective gates:

1. **On-Device Loudspeaker Residual-Echo Exclusion Gate**: Loud far-end playback creates recurring nonlinear echo peaks at fixed loudspeaker angle $\theta_{\mathrm{spk}}$. NIS gating protects existing tracks, yet lets false peaks spawn "ghost tracks" locked onto the speaker. Combining far-end flag $I_{\mathrm{far}}$, double-talk flag $I_{\mathrm{dt}}$, exclusion half-width $\tau_{\mathrm{spk}}$, and circular offset $\delta(z)=|\operatorname{wrap}_{180}(z-\theta_{\mathrm{spk}})|$, filter detections before association and birth (see [E09-21](#e09-21)):

$$\widetilde Z_t=\begin{cases}
\{z\in Z_t:\ \delta(z)>\tau_{\mathrm{spk}}\},& I_{\mathrm{far}}=1,\ I_{\mathrm{dt}}=0,\\
Z_t,& \text{otherwise}.
\end{cases}\tag{9-24}$$

Pure far-end playback masks the loudspeaker sector; the moment double-talk activates ($I_{\mathrm{dt}}=1$), the mask lifts so users standing near the loudspeaker are not suppressed.

2. **Audio-Visual Lag Retrodiction and Camera FOV Handover**: Camera face or lip detectors typically trail audio by $\Delta t_{\mathrm{lag}}\in[30,150]\ \mathrm{ms}$, and camera–array baselines add near-field parallax ($15\ \mathrm{cm}$ baseline creates $8.53^\circ$ shift at $1\ \mathrm m$). When a speaker leaves the camera's field of view, setting visual detection rate $p_{D,v}=0$ in Eq. (9-21) keeps $r^+=r$ so audio takes over seamlessly.

When a delayed visual bearing $z_v(t_1)$ arrives for exposure epoch $t_1=t-\Delta t_{\mathrm{lag}}$, replaying a short history buffer matches exact joint Gaussian conditioning ($\mathbf K_Z=\mathbf C\mathbf S_Z^{-1}$, $m_{t|Z}=m_t^{\mathrm{prior}}+\mathbf K_Z(\vec Z-\bar{\vec Z})$, $P_{t|Z}=P_t^{\mathrm{prior}}-\mathbf C\mathbf S_Z^{-1}\mathbf C^\top$). Without replay, a **one-step retrodiction matrix** maps the current state back to $t_1$ under constant velocity—never stamp $z_v(t_1)$ with current $\mathbf H=[1,0]$ (checked in [E09-15](#e09-15) and [E09-22](#e09-22)):

$$\mathbf H_{\mathrm{retro}}=\mathbf H\mathbf F(-\Delta t_{\mathrm{lag}})=\begin{bmatrix}1&-\Delta t_{\mathrm{lag}}\end{bmatrix},\qquad
\nu_{\mathrm{retro}}=\operatorname{wrap}_{180}\!\bigl(z_v(t_1)-\mathbf H_{\mathrm{retro}}\hat{\vec s}_t^a\bigr).\tag{9-25}$$

#### State Epoch, Measurement Age, and the Dual-Clock Loop

A common threading bug confuses message publish time $t_{\mathrm{pub}}$ with state epoch $t_{\mathrm{state}}$, or confuses remaining extrapolation step with true measurement age. The table below separates all five clocks for a $16\ \mathrm{kHz}$, $512$-sample window (half-window $16\ \mathrm{ms}$) whose last accepted reading occurred at $1.000\ \mathrm s$:

| Timestamp | Example | Physical Meaning and Consumer Check |
|---|---|---|
| Last accepted observation $t_{\mathrm{last}}$ | $1.000\ \mathrm s$ | Window center of the latest gated detection; unchanged during dropouts |
| Full-window availability $t_{\mathrm{avail}}$ | $1.016\ \mathrm s$ | Earliest instant all samples in the window arrive for causal processing |
| Current state epoch $t_{\mathrm{state}}$ | $1.100\ \mathrm s$ | Time epoch of the published state; beamformer extrapolates from here ([E09-08](#e09-08)) |
| Message publish time $t_{\mathrm{pub}}$ | $1.105\ \mathrm s$ | System wall time when posted to the bus; measures compute + queue latency only |
| Beam apply time $t_{\mathrm{apply}}$ | $1.115\ \mathrm s$ | Remaining extrapolation is $15\ \mathrm{ms}$, but **measurement age** $t_{\mathrm{apply}}-t_{\mathrm{last}}=115\ \mathrm{ms}$ is stale |

How costly is a $40\ \mathrm{ms}$ timestamp mistake? Consider an $8$-mic half-wavelength linear array at $3\ \mathrm{kHz}$ tracking a $250^\circ/\mathrm s$ turn. If $t_{\mathrm{state}}$ reads $30^\circ$ and the beam applies $80\ \mathrm{ms}$ later, true bearing has moved to $50^\circ$.

Exact extrapolation holds $0\ \mathrm{dB}$ gain. Extrapolating $40\ \mathrm{ms}$ too short from $t_{\mathrm{pub}}$ steers to $40^\circ$ and drops to $-3.75\ \mathrm{dB}$—outside the half-power beamwidth. Skipping extrapolation altogether plunges into a $-24.20\ \mathrm{dB}$ sidelobe null. Keep control lag safely inside $\omega_{\max}\Delta t_{\mathrm{ctrl}}\ll \theta_{\mathrm{HPBW}}/2\approx 0.443\lambda/(Md\cos\theta_0)$.

![Figure 157: DOA–tracking–beamforming dual-clock loop, four-state lifecycle machine, and slew limiting](../figures_en/fig157_doa_track_beam_dual_clock.png)

Figure 157 ties the industrial conference-bar architecture together:

- **Left panel (a)**: The fast $100\ \mathrm{Hz}$ ($10\ \mathrm{ms}$) audio path streams enhanced speech continuously. Underneath, a slow $10\ \mathrm{Hz}$ ($100\ \mathrm{ms}$) control loop runs DOA estimation, gating, filtering, and lifecycle transitions, feeding slew-limited, interpolated look directions $\hat\theta(t)$ upward.
- **Right panel (b)**: The four-state machine (**`Tentative → Confirmed ↔ Coasting → Deleted`**) blocks one-frame clutter bursts and retires expired tracks. Below it, a transient reflection pulse at $2.2\text{--}3.0\ \mathrm s$ throws an unlimited beam nearly $50^\circ$ off target, while gating plus angular slew limiting ($\omega_{\max}$, solid green) holds steady on the true speaker.

Probabilistic trackers should also distinguish three reasons for missing a reading: dropped audio packets (no detection chance; predict only), normal frames with no peak (apply $1-p_D$ existence decay), and detected peaks rejected by gating.

<a id="same-recording-front-end"></a>

#### Where to Tap Localization: Post-Linear-AEC vs. Post-WPE

Should the localizer read multichannel spectra right after linear AEC or after multichannel WPE? Two complementary benchmarks give a clear engineering answer:

1. **Two-Mic Sparse-Reflection Synthetic Benchmark**: Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.front_end_recording`. An $8\ \mathrm{kHz}$ two-mic mix contains echo, three sparse reflections, and a moving target ($18^\circ\to 42^\circ$). Linear AEC cuts echo by $38.49\ \mathrm{dB}$. Adding two-mic WPE lifts tracked-beam SI-SDR from $-1.83\ \mathrm{dB}$ to $-0.72\ \mathrm{dB}$ ($+0.54\ \mathrm{dB}$ with activity-guided separation), yet raises DOA RMSE slightly from $15.94^\circ$ (tracked $16.17^\circ$) to $17.86^\circ$ (tracked $18.06^\circ$). With very few microphones, WPE can improve waveforms while slightly perturbing inter-mic phase.

<a id="locata-dicit-front-end"></a>

2. **15-Mic Real-Room LOCATA Benchmark**: Using DICIT Task 2 Recording 1 (two loudspeakers: near-end A at $33.64^\circ$, far-end playback B at $17.70^\circ$; cf. [Chapter 5](05_beamforming.md#locata-estimated-steering) and `codes.chapters.ch00.cross_chapter.locata_dicit_front_end`), four front-end chains over the double-talk window $[4.90,5.70)\ \mathrm s$ reveal a striking contrast:

| Front-End Conditioning | Sector Peak Error | Kalman Track Error | Tracked-Beam SI-SDR (dB) | With Blind Mask: Track Error / SI-SDR |
|---|---:|---:|---:|---|
| Raw Mixture | $16.98^\circ$ | $15.32^\circ$ | $-0.98$ | $16.17^\circ$ / $-1.18\ \mathrm{dB}$ |
| Linear AEC Only | $8.54^\circ$ | $5.25^\circ$ | $+1.03$ | $2.10^\circ$ / $-5.16\ \mathrm{dB}$ |
| 15-Mic WPE Only | $15.77^\circ$ | $13.27^\circ$ | $+1.32$ | $4.61^\circ$ / $-5.03\ \mathrm{dB}$ |
| **Linear AEC + 15-Mic WPE** | **$3.85^\circ$** | **$2.13^\circ$** | **$+4.39$** | $2.02^\circ$ / $+4.02\ \mathrm{dB}$ |

Two lessons stand out. First, on a 15-mic array in a reverberant room, combining linear AEC with multichannel WPE halves tracking error to $2.13^\circ$ and lifts tracked-beam SI-SDR to $+4.39\ \mathrm{dB}$. Second, blind separation masks can slightly refine bearings, yet applying them directly to the audio path risks permutation distortion (AEC-only SI-SDR drops from $+1.03$ to $-5.16\ \mathrm{dB}$). Evaluate both angular error and waveform quality before fixing the localization tap.

<a name="sec-9-5"></a>

### 9.5 Free-Field Moving-Source Two-Mic Audio and Exact Propagation Truth

> **Reproducibility Note**: Both synthetic two-mic datasets below follow deterministic spherical-wave propagation to verify retarded emission time, GCC-PHAT sign flips, Kalman dropout coasting, and half-sample lifecycle ticks (lower volume before listening; full metadata in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

#### Emission Time vs. Reception Time (Closed-Form Retarded Equation)

Place two omnidirectional mics at $(-0.05,0)\ \mathrm m$ and $(+0.05,0)\ \mathrm m$. A source starts at $(-0.8,1.5)\ \mathrm m$ and moves parallel to the array at $\vec v=(0.8,0)\ \mathrm{m/s}$ for $2\ \mathrm s$ ($f_s=16\ \mathrm{kHz}$, $c=343\ \mathrm{m/s}$). Listen and compare: [panning demo](../codes/chapters/ch09/audio/tracking_pan.wav) | [two-tone source](../codes/chapters/ch09/moving_audio/source.wav) | [static two-mic](../codes/chapters/ch09/moving_audio/static_array.wav) | [moving two-mic](../codes/chapters/ch09/moving_audio/moving_array.wav).

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch09/moving_audio/MANIFEST.json).

Moving sources distinguish **emission time $u$** from **reception time $t$**. With $\vec d_m=\vec p_0-\vec m_m$, squaring causal propagation $c(t-u)=\|\vec d_m+\vec v u\|$ ($u\le t$) defines $A=c^2-\|\vec v\|^2$, $B=c^2 t+\vec d_m^\top\vec v$, and $C=c^2 t^2-\|\vec d_m\|^2$. For subsonic motion, the unique causal emission time and Doppler shift are:

$$\begin{aligned}
u&=\frac{B-\sqrt{B^2-AC}}{A},\qquad
x_m(t)=\frac{1\ \mathrm m}{r_m(u)}s(u),\\
\frac{\mathrm du}{\mathrm dt}&=\frac{1}{1+\vec n_m(u)^\top\vec v/c},\qquad
f_{\mathrm{rx}}(t)=f_0\,\frac{\mathrm du}{\mathrm dt}.
\end{aligned}\tag{9-26}$$

As the source sweeps from $-28.07^\circ$ across broadside to $+27.83^\circ$, inter-mic lag $\tau_{1-0}$ flips smoothly from $+2.19$ samples to $-2.18$ samples. Pitch shifts slightly upward while approaching and downward while receding.

#### Noisy Two-Mic Localization, Tracking, and Half-Sample Lifecycle Clocks

Swap in a broadband $32$-tone source ($300\text{--}3400\ \mathrm{Hz}$), insert a silent pause across $0.82\text{--}1.08\ \mathrm s$, add independent white noise, and quantize to 16-bit PCM ([broadband source](../codes/chapters/ch09/tracking_audio/source.wav) | [noisy two-mic PCM](../codes/chapters/ch09/tracking_audio/array_noisy.wav)). Slicing with window $N_w=512$ and hop $160$ ($10\ \mathrm{ms}$) yields $197$ complete frames fed straight from decoded PCM through RMS gating, sub-sample GCC-PHAT, and constant-velocity KF (full check in [E09-16](#e09-16)).

An even-length window starting at sample $n_0$ has its geometric center at $n_0+(N_w-1)/2=n_0+255.5$, while causal full-window availability occurs at $n_0+512$—exactly $16.03125\ \mathrm{ms}$ later. Multiplying sample indices by $2$ forms an exact **half-sample integer tick clock** ($2f_s=32{,}000\ \mathrm{ticks/s}$) free of `.5` rounding ambiguity. With last active frame start $n_\ell$ and timeout $T_{\max}=0.20\ \mathrm s$ ($a_{\max}=6400$ ticks; checked in [E09-19](#e09-19)):

$$\begin{aligned}
k_{\mathrm{state}}&=2n_0+N_w-1,\qquad
k_{\mathrm{avail}}=2(n_0+N_w),\\
k_{\mathrm{last}}&=2n_\ell+N_w-1,\qquad
a_k=k_{\mathrm{avail}}-k_{\mathrm{last}}>a_{\max}\ \text{(timeout retire)}.
\end{aligned}\tag{9-27}$$

![Figure 39: Waveform-level localization and Kalman tracking of a noisy moving source](../figures_en/fig39_tracking_audio.png)

Figure 39 confirms the full waveform loop. Across all $173$ active frames, Kalman tracking cuts circular RMSE $\mathrm{RMSE}=\sqrt{\frac{1}{|\mathcal I|}\sum_{k\in\mathcal I}\operatorname{wrap}_{180}(\hat\theta_k-\theta_k)^2}$ from raw GCC-PHAT's $2.82^\circ$ down to $1.15^\circ$. Across the $24$-frame gray pause band, velocity inertia coasts cleanly ($0.35^\circ$ RMSE) while angle variance grows quadratically in panel (b) and sub-sample lag crosses zero smoothly in panel (c).

Connecting a single-slot four-state machine ($3$ consecutive hits to confirm, $0.20\ \mathrm s$ timeout to retire, expiry checked before new detections, monotonic non-reused IDs) to those same $197$ PCM frames produces Fig. 72:

![Figure 72: Disk two-mic PCM detections and single-slot tentative, confirmed, and retired states under two clocks](../figures_en/fig72_tracking_lifecycle.png)

Panel (b) traces `Tentative ID 1 → Confirmed ID 1 → No Track → Tentative ID 2 → Confirmed ID 2`: even when the same talker resumes after a $0.26\ \mathrm s$ pause, a bearing-only tracker assigns a fresh local ID. Panel (c) overlays the causal full-window clock (retiring at Frame $100$) against the offline window-center clock (retiring at Frame $102$), exposing the $2$-frame shift caused by the $16\ \mathrm{ms}$ half-window capture wait.

<a name="sec-9-6"></a>

### 9.6 Exercises

This chapter provides $23$ reproducible exercises (`E09-01`–`E09-23`) plus $4$ cross-module conceptual self-checks at the end. The table below groups all exercises into two progressive tiers:

| Tier | Exercise Range | Core Skills Practiced |
|---|---|---|
| **Tier 1 · Fundamentals & Core Derivations** | [E09-01](#e09-01)–[E09-09](#e09-09) | Time units in seconds, $\pm 180^\circ$ wrapping and NIS gating, particle weighting and systematic resampling, continuous vs. discrete $\mathbf Q$, crossing tracks, publish vs. state time, IMM spread of means |
| **Tier 2 · ★ Advanced Derivations, PCM Waveforms & Extensions** | [E09-10](#e09-10)–[E09-23](#e09-23) + Self-Checks | EKF/UKF boundaries, antipodal circular means and log-weights, PHD vs. Bernoulli, OSPA/GOSPA, RTS smoothing and OOSM, disk two-mic PCM clocks and lifecycle, correlated readings and scale null space, complete IMM log-likelihood, 3-D spherical vMF, residual-echo gating, audio-visual retrodiction, JPDA vs. GNN |

#### Implementation Notes and Reproducibility Scope

Tier 1 exercises run via `codes.chapters.ch00.cross_chapter.exercises_enhancement` (E09-01–E09-05), `codes.chapters.ch09.tracking_crossing_dropout_demo` (E09-06), the [tracking-timing exercise module](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py) (E09-07–E09-08), and the [enhancement-structure exercise module](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py) (E09-09).

Tier 2 exercises E09-10–E09-23 run uniformly via `.venv/bin/python -m codes.chapters.ch09.chapter09_experiments`. Exercises E09-16 and E09-19 read the companion two-mic PCM files directly, and all exercises verify physical bearings or propagation delays (full index in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a id="e09-01"></a>

#### E09-01: Switching Units from "Per Frame" to "Per Second"

Initial state $[30^\circ,5^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\operatorname{diag}(4,1)$; predict every $0.1\ \mathrm{s}$ using pre-discretized $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$ across two consecutive dropouts. Find the predicted state and covariance.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-01">
<summary>Hint and Full Solution (Vol. 3 · E09-01)</summary>

- **Starting hint**: Build the second-based transition matrix $\mathbf{F}(\Delta t)$ at $\Delta t=0.1\ \mathrm{s}$ first, then run two prediction-only steps $\mathbf{F}\mathbf{P}\mathbf{F}^\top+\mathbf{Q}$ to see variance grow.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-01](../solutions_en/exercises/ch09.md#e09-01)
</details>

<a id="e09-02"></a>

#### E09-02: Which Way Should the State Update Across ±180°?

Predicted azimuth $+179^\circ$, measured azimuth $-179^\circ$, predicted and measurement variances both $1\ \mathrm{deg}^2$, zero angle–velocity cross-covariance. Find the updated azimuth and variance.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-02">
<summary>Hint and Full Solution (Vol. 3 · E09-02)</summary>

- **Starting hint**: Wrap the raw $-358^\circ$ difference to the shortest circular innovation $+2^\circ$ via Eq. (9-9) first, then apply the scalar Kalman gain and wrap the posterior back to $(-180^\circ,+180^\circ]$.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-02](../solutions_en/exercises/ch09.md#e09-02)
</details>

<a id="e09-03"></a>

#### E09-03: Effective Sample Size and Systematic Resampling CDF Indices

Four particles carry normalized weights $[0.1,\ 0.2,\ 0.6,\ 0.1]$ with resampling threshold $N/2=2$. Check whether the threshold triggers resampling; then force systematic resampling at offset $u_0\approx 0.159240$ and tooth spacing $0.25$, listing zero-based ancestor indices.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-03">
<summary>Hint and Full Solution (Vol. 3 · E09-03)</summary>

- **Starting hint**: Compute $N_{\mathrm{eff}}=1/\sum w_i^2$ against $N/2$ first, then form the weight CDF and locate which bin each of the four equispaced comb teeth hits.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-03](../solutions_en/exercises/ch09.md#e09-03)
</details>

<a id="e09-04"></a>

#### E09-04: Both Are Called "White Noise"—Why Do Their $Q$ Matrices Differ?

For state $[\theta,\dot{\theta}]^\top$ ($\mathrm{deg}$, $\mathrm{deg/s}$) and step $\Delta t=0.1\ \mathrm{s}$, derive and compare numerically: (1) continuous-time white angular acceleration of PSD intensity $q=2\ \mathrm{deg}^2/\mathrm{s}^3$; (2) piecewise-constant discrete white angular acceleration held constant across each frame with variance $\sigma_a^2=4\ \mathrm{deg}^2/\mathrm{s}^4$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-04">
<summary>Hint and Full Solution (Vol. 3 · E09-04)</summary>

- **Starting hint**: Integrate the outer product of $[u,1]^\top$ over $[0,\Delta t]$ for the full-rank continuous model, and contrast it with the rank-1 outer product of $[\Delta t^2/2,\Delta t]^\top$ in the piecewise-constant model.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-04](../solutions_en/exercises/ch09.md#e09-04)
</details>

<a id="e09-05"></a>

#### E09-05: How Does Circular Innovation Wrapping Affect NIS Gating?

Predicted azimuth $+179^\circ$, measured azimuth $-179^\circ$, total innovation variance $S=4\ \mathrm{deg}^2$, NIS gate threshold $9$. Compare naive subtraction versus wrapped gating.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-05">
<summary>Hint and Full Solution (Vol. 3 · E09-05)</summary>

- **Starting hint**: Substitute both raw difference $-358^\circ$ and wrapped innovation $+2^\circ$ into Eq. (9-10) to compare $\varepsilon_\nu=\nu^2/S$ against gate threshold $9$.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-05](../solutions_en/exercises/ch09.md#e09-05)
</details>

<a id="e09-06"></a>

#### E09-06: At a Crossing, Why Can Set Positions Be Exact While Track Identities Swap?

Both tracks predict $40^\circ$ while measurements arrive in order $[39^\circ\text{ (B)},\ 41^\circ\text{ (A)}]$. Under §9.3.3's minimum-cost assignment and tie-breaking, find both residual sums of squares, ID mismatch count, and raw-set OSPA. Then coast $[20^\circ,10^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\mathbf{I}$, $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$, $\Delta t=1\ \mathrm{s}$ across two silent steps and apply a $5^\circ/\mathrm{s}$ beam slew limit.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-06">
<summary>Hint and Full Solution (Vol. 3 · E09-06)</summary>

- **Starting hint**: Compare the residual sums of squares and unlabeled OSPA for straight vs. swapped 1-to-1 pairings first, then run two dropout predictions under the $5^\circ/\mathrm{s}$ slew cap.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-06](../solutions_en/exercises/ch09.md#e09-06)
</details>

<a id="e09-07"></a>

#### E09-07: Why Must Sequential Particle Updates Multiply by Previous Weights?

Two static particles at $0^\circ$ and $10^\circ$ start at $[0.5,\ 0.5]$ and observe two conditionally independent measurements $z_1=0^\circ, z_2=0^\circ$ ($\sigma=10^\circ$, no resampling, zero process noise or clutter). Compare proper recursive weight multiplication against overwriting weights with single-frame likelihoods.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-07">
<summary>Hint and Full Solution (Vol. 3 · E09-07)</summary>

- **Starting hint**: Multiply the two frames' relative Gaussian likelihoods recursively via Eq. (9-12) and normalize, then contrast against overwriting prior weights with the latest likelihood alone.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-07](../solutions_en/exercises/ch09.md#e09-07)
</details>

<a id="e09-08"></a>

#### E09-08: `publish_time` Is Not `state_time`

A track state belongs to $t_{\mathrm{state}}=1.00\ \mathrm{s}$, publishes at $t_{\mathrm{pub}}=1.05\ \mathrm{s}$, and applies to beamforming at $t_{\mathrm{apply}}=1.08\ \mathrm{s}$ ($0.10\ \mathrm{s}$ validity horizon).

Given $[30^\circ,30^\circ/\mathrm{s}]^\top$, $\mathbf{P}=\begin{bmatrix}4&1\\1&9\end{bmatrix}$ (in $\mathrm{deg}^2$, $\mathrm{deg}^2/\mathrm{s}$, $\mathrm{deg}^2/\mathrm{s}^2$), and continuous white angular acceleration $q=2\ \mathrm{deg}^2/\mathrm{s}^3$ from [E09-04](#e09-04), compute the extrapolated state and covariance at $1.08\ \mathrm{s}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-08">
<summary>Hint and Full Solution (Vol. 3 · E09-08)</summary>

- **Starting hint**: Take the extrapolation span as $h=t_{\mathrm{apply}}-t_{\mathrm{state}}$ rather than transport lag, verify it stays within the validity horizon, and propagate via Eq. (9-15).
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-08](../solutions_en/exercises/ch09.md#e09-08)
</details>

<a id="e09-09"></a>

#### E09-09: Why Can't IMM Just Average the Variances of Its Two Models?

To test Lemma 9-1 (Eq. (9-17)) and IMM mixing in isolation, let two modes share a scalar angle state with previous posteriors $\vec{\mu}=[3/4,\ 1/4]$, means $\hat{s}_1=0^\circ, \hat{s}_2=10^\circ$, internal variances $P_1=1\ \mathrm{deg}^2, P_2=4\ \mathrm{deg}^2$, and row-stochastic $\mathbf{T}=\begin{bmatrix}0.9&0.1\\0.2&0.8\end{bmatrix}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-09">
<summary>Hint and Full Solution (Vol. 3 · E09-09)</summary>

- **Starting hint**: Compute mode priors via $\vec{\mu}\mathbf{T}$ and column-normalized mixing weights $\mu_{i|j}$ first, then apply Lemma 9-1 (Eq. (9-17)) to see the extra variance from mean spread.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-09](../solutions_en/exercises/ch09.md#e09-09)
</details>

<a id="e09-10"></a>

#### E09-10: Single-Step EKF Update Under Bearings-Only Azimuth

For 2-D planar position with array at $(0,0)$, prior mean $\vec{m}^-=[1,\ 2]^\top\ \mathrm{m}$, and $\mathbf{P}^-=\frac{1}{4}\mathbf{I}\ \mathrm{m}^2$, using $h(x,y)=\operatorname{atan2}(x,y)$, $R_{\mathrm{obs}}=0.01\ \mathrm{rad}^2$, and $z=h(\vec{m}^-)+0.1\ \mathrm{rad}$, compute the Jacobian, Kalman gain, and posterior, and verify why radial range stays unconstrained.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-10">
<summary>Hint and Full Solution (Vol. 3 · E09-10)</summary>

- **Starting hint**: Evaluate the tangent Jacobian $\mathbf{H}$ via Eq. (9-16) and run one EKF update, then check how $\mathbf{H}\vec{m}^-=0$ leaves radial variance completely unconstrained.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-10](../solutions_en/exercises/ch09.md#e09-10)
</details>

<a id="e09-11"></a>

#### E09-11: What the Unscented Transform Can—and Cannot—Recover

For scalar prior $x\sim\mathcal{N}(0,1)$, even measurement $h(x)=x^2$, scaled UT parameters $\alpha=1,\kappa=0,\beta=2$, and zero measurement noise, compare UT vs. EKF predicted mean and variance, and compute cross-covariance $P_{xy}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-11">
<summary>Hint and Full Solution (Vol. 3 · E09-11)</summary>

- **Starting hint**: Propagate the $3$ symmetric Sigma points through $h(x)=x^2$ to contrast with EKF's flat tangent, then check why even symmetry forces cross-covariance $P_{xy}$ to zero.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-11](../solutions_en/exercises/ch09.md#e09-11)
</details>

<a id="e09-12"></a>

#### E09-12: Circular Mean, Antipodal Ambiguity, and Positive Prior Support

(1) For two equal-weight particles at $+179^\circ$ and $-179^\circ$, compute arithmetic mean, circular mean Eq. (9-13), resultant length $\rho$, and $N_{\mathrm{eff}}$; repeat at $+90^\circ$ and $-90^\circ$. (2) For static particles at $0^\circ$ and $10^\circ$ starting at $[0.5,\ 0.5]$ under two independent frames with $\sigma=0.01^\circ$ (Frame 1 observes $10^\circ$, Frame 2 observes $0^\circ$), contrast log-domain positive prior support against explicit zero prior weights.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-12">
<summary>Hint and Full Solution (Vol. 3 · E09-12)</summary>

- **Starting hint**: Use Eq. (9-13) phasor sums to inspect the $\rho=0$ antipodal singularity at $\pm 90^\circ$ in Part 1, and contrast log-domain positive support against hard zero weights in Part 2.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-12](../solutions_en/exercises/ch09.md#e09-12)
</details>

<a id="e09-13"></a>

#### E09-13: PHD Cardinality Variance and Single-Bernoulli Empty-Measurement Existence Updating

(1) Over two mutually exclusive cells $\{a,b\}$: Model A always has $1$ target at $a$ or $b$ with probability $0.5$ each; Model B has either $0$ targets (probability $0.5$) or $2$ targets at $\{a,b\}$ (probability $0.5$). Compare PHD intensities, cardinality means, and cardinality variances, and run one Poisson PHD empty update at $\vec{D}^-=[0.5,\ 0.5]$, $p_D=0.8$.

(2) Switch to an "at most $1$ target" single-Bernoulli model (prior $r=0.8$). Observing $Z=\varnothing$, evaluate $r^+$ via Eq. (9-21) for $p_D=0.9$ and $p_D=0.1$, and contrast with matching-mean Poisson PHD.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-13">
<summary>Hint and Full Solution (Vol. 3 · E09-13)</summary>

- **Starting hint**: Compare cardinality variances for two equal-intensity models and run a Poisson empty update in Part 1, then evaluate Eq. (9-21) at high vs. low $p_D$ in Part 2.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-13](../solutions_en/exercises/ch09.md#e09-13)
</details>

<a id="e09-14"></a>

#### E09-14: Normalization Differences and Metric Boundaries Between OSPA and GOSPA

Given $X=\{32^\circ\}$ and $Y=\{30^\circ,70^\circ\}$ at $p=1, c=10^\circ$ ($\alpha=2$ in GOSPA), compute both distances. Insert an exact shared target at $100^\circ$ into both sets and compare. Finally verify on $A=\{0^\circ,10^\circ\}, B=\{0^\circ,11^\circ\}, C=\{1^\circ,11^\circ\}$ ($c=100^\circ$) why invalid $p=0.5<1$ breaks the triangle inequality.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-14">
<summary>Hint and Full Solution (Vol. 3 · E09-14)</summary>

- **Starting hint**: Evaluate Eq. (9-22) before and after adding a perfect target to contrast OSPA dilution against GOSPA invariance, then test the triangle inequality at $p=0.5$.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-14](../solutions_en/exercises/ch09.md#e09-14)
</details>

<a id="e09-15"></a>

#### E09-15: Fixed-Lag RTS Smoothing and Out-of-Sequence Measurement Fusion on a Random Walk

Consider scalar random walk $x_t=x_{t-1}+v_t, z_t=x_t+w_t$ with $x_0\sim\mathcal{N}(0,1)$ and independent $Q=R_{\mathrm{obs}}=1$. (1) Receiving $z_1=1, z_2=0$ in order, run two KF steps and refine $t=1$ via RTS Eq. (9-23). (2) For $z_1=2, z_2=-1$ arriving with $z_2$ first and delayed $z_1$ second, compare chronological replay (joint Gaussian conditioning), dropping $z_1$, and naively applying $z_1$ at $t=2$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-15">
<summary>Hint and Full Solution (Vol. 3 · E09-15)</summary>

- **Starting hint**: Run two forward KF steps and apply Eq. (9-23) backward gain $C_1$ in Part 1, then compare chronological replay, dropping $z_1$, and naive $t=2$ fusion in Part 2.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-15](../solutions_en/exercises/ch09.md#e09-15)
</details>

<a id="e09-16"></a>

#### E09-16: Timestamps and Scoring Denominators on the Disk Two-Mic PCM Waveform Pipeline

Verify §9.5's `tracking_audio` 16-bit two-mic PCM pipeline (checking the manifest and [`array_noisy.wav`](../codes/chapters/ch09/tracking_audio/array_noisy.wav) before re-running RMS gating, GCC-PHAT, and Kalman filtering). Derive exact frame count $197$, first/last state and availability timestamps, and subset RMSE aggregation rules.

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch09/tracking_audio/MANIFEST.json).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-16">
<summary>Hint and Full Solution (Vol. 3 · E09-16)</summary>

- **Starting hint**: Count complete frames from total sample length, window length, and hop size first, then separate active and dropout RMSE denominators.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-16](../solutions_en/exercises/ch09.md#e09-16)
</details>

<a id="e09-17"></a>

#### E09-17: Two Information Boundaries of Figure 56—Correlated Measurements and Bearings-Only Scale Ambiguity

Combining §9.1 Eq. (9-1), §9.2.1 Eq. (9-11), and Fig. 56, complete two derivations:

1. For static prior $x\sim\mathcal{N}(0,1)$ receiving two correlated readings $\vec{z}=[1,\ 1]^\top$ with noise covariance $\mathbf{R}_{\mathrm{obs}}=[1,\rho;\ \rho,1]$ ($\rho=0.9$), derive Eq. (9-11) and contrast against misassuming $\rho=0$ (including the naive estimator's true MSE).
2. For a stationary origin array observing $\vec{p}_0=[1,\ 2]^\top\ \mathrm{m}$ and $\vec{v}=[1,\ 0]^\top\ \mathrm{m/s}$ versus the $2\times$-scaled trajectory, tabulate bearings and ranges at $t=0,1,2\ \mathrm{s}$ and prove the 4-D Jacobian scale null space.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-17">
<summary>Hint and Full Solution (Vol. 3 · E09-17)</summary>

- **Starting hint**: Evaluate the exact joint Kalman update and Joseph true MSE first, then verify that scaling initial state lies in the Jacobian null space.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-17](../solutions_en/exercises/ch09.md#e09-17)
</details>

<a id="e09-18"></a>

#### E09-18: Complete Log-Likelihood and Consecutive-Dropout IMM Recursion

Two scalar random-walk modes ($1\ \mathrm{s}$ step) have $Q_1=0, Q_2=4\ \mathrm{deg}^2$, $R_{\mathrm{obs}}=1\ \mathrm{deg}^2$, identical initial state $(0^\circ, 1\ \mathrm{deg}^2)$, initial mode weights $(0.8,\ 0.2)$, and $\mathbf{T}=[0.9,0.1;\ 0.2,0.8]$. Given $z_1=3^\circ$ at $t=1$ and dropouts at $t=2,3$, compute mode weights and overall moments via §9.2.5's four IMM steps and Eq. (9-17).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-18">
<summary>Hint and Full Solution (Vol. 3 · E09-18)</summary>

- **Starting hint**: Include the normalizing $-\frac{1}{2}\ln(2\pi S_j)$ term in the mode log-likelihood at $t=1$, then propagate weights via $\vec\mu\mathbf T$ during dropouts.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-18](../solutions_en/exercises/ch09.md#e09-18)
</details>

<a id="e09-19"></a>

#### E09-19: Half-Sample Integer Tick Clock and 2-Frame Retirement Shift on Two-Mic PCM

Using §9.5's lifecycle state machine and Fig. 72's two-mic PCM setup—$N_w=512$, hop $160$, last active pre-silence frame $81$, timeout $T_{\max}=0.20\ \mathrm{s}$ ($a_{\max}=6400\ \mathrm{ticks}$)—hand-calculate age ticks on frames $99$–$102$ via Eq. (9-27). Show why causal availability and offline state-center clocks differ by $2$ frames in retirement index and confirmed count ($187$ vs. $189$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-19">
<summary>Hint and Full Solution (Vol. 3 · E09-19)</summary>

- **Starting hint**: Compute exact integer half-sample ticks for $k_{\mathrm{state}}$, $k_{\mathrm{avail}}$, and $k_{\mathrm{last}}$ across frames $99$–$102$ and compare against $a_{\max}=6400$.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-19](../solutions_en/exercises/ch09.md#e09-19)
</details>

<a id="e09-20"></a>

#### E09-20: 3-D Pose Transformation, Tangent-Plane Projection, and Spherical vMF Updating

Under §9.2.5's 3-D convention—azimuth $\theta$ clockwise from $+y$ toward $+x$, elevation $\phi_{\mathrm{el}}$ upward toward $+z$—rotate the array $+90^\circ$ right-handed around world $+z$ ($\mathbf{R}_{\mathrm{WA}}=[0,-1,0;\ 1,0,0;\ 0,0,1]$ in Eq. (9-18)).

Complete four calculations:

1. Transform array-local $(\theta_{\mathrm{A}},\phi_{\mathrm{el}})=(30^\circ,0^\circ)$ into world coordinates.
2. Compute tangent-plane covariance $\mathbf{C}_u$ for $\vec{v}=[0,\ 2,\ 0]^\top, \mathbf{C}_v=0.04\mathbf{I}$ via Eq. (9-18).
3. Compute equispaced lat–lon density distortion at $\phi_{\mathrm{el}}=80^\circ$ and uniform probability of a $10^\circ$ half-cone zenith cap via Eq. (9-18).
4. Compute posterior parameters and $\mathbb{E}[\vec{u}]$ for prior $\mathrm{vMF}([0,1,0]^\top,\ 3)$ and likelihood $\vec{y}=[1,0,0]^\top, k_y=4$ via §9.2.5's vMF conjugate update.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-20">
<summary>Hint and Full Solution (Vol. 3 · E09-20)</summary>

- **Starting hint**: Convert azimuth and elevation to unit vectors first, apply the rotation and tangent projector $\mathbf J$, then add vMF natural parameters directly.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-20](../solutions_en/exercises/ch09.md#e09-20)
</details>

<a id="e09-21"></a>

#### E09-21: On-Device Loudspeaker Residual-Echo Clutter Sector Gating

At $t=0$, a confirmed near-end track holds $\hat{\vec{s}}_0=[20^\circ,\ 0^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\operatorname{diag}(4,1)$, $\Delta t=1\ \mathrm{s}$, $\mathbf{Q}=\operatorname{diag}(1,0)$, and $R_{\mathrm{obs}}=4\ \mathrm{deg}^2$. The device loudspeaker sits at $\theta_{\mathrm{spk}}=-45^\circ$ with exclusion half-width $\tau_{\mathrm{spk}}=10^\circ$.

During far-end playback with near-end silence, residual echo emits a false peak at $z=-45^\circ$ every frame. Compute: (1) two-step hijacked posteriors without gating; (2) why $\varepsilon_\nu\le 9$ NIS gating alone still births a ghost track; (3) Eq. (9-24) behavior during far-end-only playback vs. double-talk ($I_{\mathrm{dt}}=1, Z_1=\{-45^\circ,\ 22^\circ\}$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-21">
<summary>Hint and Full Solution (Vol. 3 · E09-21)</summary>

- **Starting hint**: Check NIS rejection for the existing track first, then see how unassigned clutter enters the birth pool without Eq. (9-24).
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-21](../solutions_en/exercises/ch09.md#e09-21)
</details>

<a id="e09-22"></a>

#### E09-22: Audio-Visual Lag Retrodiction, Camera FOV Blind Spots, and Identity Metrics

Complete three connected calculations:

1. At $t_4=0.04\ \mathrm{s}$, an acoustic tracker holds $\hat{\vec{s}}_4^a=[13,\ 100]^\top$ ($13^\circ, 100^\circ/\mathrm{s}$) and $\mathbf{P}_4^a=[9,20;\ 20,100]$ (negligible short-window process noise) when a face bearing $z_v(t_1)=10^\circ$ ($R_v=1\ \mathrm{deg}^2$) exposed at $t_1=0.01\ \mathrm{s}$ arrives. Compare naive $\mathbf{H}=[1,\ 0]$, retrodiction Eq. (9-25), and history replay.
2. For a camera with horizontal FOV $[-45^\circ,+45^\circ]$ and in-FOV $p_{D,v}^{\mathrm{in}}=0.95$, compare FOV-aware vs. naive $p_{D,v}=0.95$ updates via Eq. (9-21) when a $+60^\circ$ acoustic track ($r=0.8$) receives an empty visual frame.
3. Against two-frame truth $\{\text{GT1}:-20^\circ,\ \text{GT2}:+20^\circ\}$, compare "Frame 2 ID swap" vs. "ID swap + $-45^\circ$ ghost track" on `OSPA` ($p=1, c=10^\circ$) and `MOTA` ($10^\circ$ match threshold) via Eq. (9-22).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-22">
<summary>Hint and Full Solution (Vol. 3 · E09-22)</summary>

- **Starting hint**: Map the current state back by $-\Delta t_{\mathrm{lag}}$ in Part 1, zero out-of-FOV $p_{D,v}$ in Part 2, and count $\mathrm{IDSW}$ alongside OSPA in Part 3.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-22](../solutions_en/exercises/ch09.md#e09-22)
</details>

<a id="e09-23"></a>

#### E09-23: JPDA Marginal Association Probabilities vs. Hard GNN Assignment on Symmetric Crossing Tracks

Consider single-frame 1-D updates for two symmetric crossing tracks (§9.3.1–§9.3.2): both share $P^-=2.0\ \mathrm{deg}^2$ and $R_{\mathrm{obs}}=2.0\ \mathrm{deg}^2$, so $S=4.0\ \mathrm{deg}^2$ and $K=0.5$. Take $P_D=1$ with zero clutter so only straight $\Theta_1=\{(1\to 1),(2\to 2)\}$ and swapped $\Theta_2=\{(2\to 1),(1\to 2)\}$ exist:

1. **Separated approach**: predicted $\hat\theta_1^-=-2.0^\circ, \hat\theta_2^-=+2.0^\circ$ with detections $z_1=-1.5^\circ, z_2=+1.5^\circ$. Compute joint weights, JPDA marginals $\beta_{jt}$, and posterior means/variances.
2. **Ambiguous crossing**: predicted $\hat\theta_1^-=-0.5^\circ, \hat\theta_2^-=+0.5^\circ$ with detections $z_1=-0.4^\circ, z_2=+0.4^\circ$. Contrast hard **GNN** against **JPDA**'s combined innovation $\bar\nu_1$ and spread-of-means inflation $\tilde P_1=K^2\bigl(\sum_j\beta_{j1}\nu_{j1}^2-\bar\nu_1^2\bigr)$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch09.md#e09-23">
<summary>Hint and Full Solution (Vol. 3 · E09-23)</summary>

- **Starting hint**: Compute Gaussian likelihood ratios for $\Theta_1$ and $\Theta_2$ first, then apply Lemma 9-1 to evaluate the spread-of-means variance term.
- **Full derivation and check**: See [solutions_en/exercises/ch09.md#e09-23](../solutions_en/exercises/ch09.md#e09-23)
</details>

#### Advanced Conceptual Self-Check Problems

After working through the runnable exercises above, test cross-module mastery with these four questions:

**1.** **KF hand calculation + silence coasting**: Starting from Worked Example 9-1's posterior ($[30.72,\ 0.513]^{\top}$, angle variance $3.705$), coast two silent frames with prediction only. Compute predicted angles and variances, and state how to set the beam slew limit.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Azimuth advances $+0.513^\circ$ per frame to $\approx 31.75^\circ$, while angle variance climbs $3.705\to 4.49\to 5.80$:

$$\begin{aligned}
\mathbf{P}_1^-
&\approx\begin{bmatrix}4.49&0.47\\0.47&0.27\end{bmatrix},\qquad
\mathbf{P}_2^-
\approx\begin{bmatrix}5.80&0.74\\0.74&0.28\end{bmatrix}.
\end{aligned}$$

During brief pauses the beam follows the coasted bearing. Scale the per-frame slew cap with $\omega_{\max}\Delta t$ instead of hardcoding a frame-rate-independent "3°–5°/frame."
</details>

**2.** **Data association comparison**: Tracks sit at A $=20^\circ$ and B $=60^\circ$ with detections $\{22^\circ,58^\circ\}$. Compare nearest-neighbor and JPDA, then inject a $19^\circ$ clutter peak and compare again.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Without clutter both assign $22^\circ\to$ A and $58^\circ\to$ B. Adding the $19^\circ$ false peak makes hard NN grab $19^\circ$ for A and drop true $22^\circ$, whereas JPDA weights $19^\circ$, $22^\circ$, and missed detection across valid 1-to-1 events. If clutter density $\kappa$ is set far too low, JPDA still favors closer $19^\circ$, so soft weights cannot replace calibrated $p_D$ and $\kappa$ ([Fortmann et al., 1983](https://doi.org/10.1109/JOE.1983.1145560)).
</details>

**3.** **PHD + OSPA**: PHD peak picking outputs $28^\circ$ and $-40^\circ$ against a single true speaker at $25^\circ$. Is target count right? Compute OSPA for $p=1, c=10^\circ$.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: One false alarm is present ($2$ vs. $1$). Matching $28^\circ\leftrightarrow 25^\circ$ ($3^\circ$) and penalizing unpaired $-40^\circ$ by $c=10^\circ$ over $n=2$ yields $\mathrm{OSPA}=(3^\circ+10^\circ)/2=6.5^\circ$.
</details>

**4.** **VAD gating + beam slew limiting**: A talker pauses for $5$ frames (coasting only). (a) How should WPE taps, spatial noise covariance, and post-filter noise PSD update? (b) How should the $5$-frame turn cap and post-timeout fallback behave?

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Freeze WPE taps once delayed buffer energy drops low enough to make the correlation matrix ill-conditioned (early pause frames still hold reverberant tails, so gate by regressor energy and floor thresholds). Once target speech and double-talk are both absent, update noise SCMs and post-filter noise PSDs. Cumulative $5$-frame slew caps near $5\omega_{\max}\Delta t$; once pause age or predicted variance exceeds threshold, stop coasting and freeze or widen the beam.
</details>

<a name="sec-9-7"></a>

### 9.7 Chapter Summary

1. **Kalman Filter (Canonical Reference) and Circular Geometry**: Uncertainty-weighted "trust seesaw" fusion and precision addition deliver optimal linear-Gaussian updates. Use Joseph covariance updates for positive semidefiniteness, apply $\operatorname{wrap}_{180}$ and Mahalanobis gating to reject seam jumps and wall reflections, and guard against bearings-only scale ambiguity and correlated-frame overconfidence.
2. **Particle Filtering and Circular Averaging**: Four-step SIR filtering—scatter, score, equispaced comb resample, jitter—captures arbitrary multimodal posteriors. Always compute angular means via unit-circle phasors $\operatorname{atan2}(\sum w_i\sin\phi_i,\sum w_i\cos\phi_i)$ to avoid the `±179° → 0°` reversal trap, and use 2-D von Mises likelihoods for wide angular errors.
3. **Multi-Target Tracking and Dual Metrics**: Progress from hard GNN and soft JPDA (with spread-of-means covariance) to association-free PHD (area counting plus observation cake slicing) and labeled LMB. Pair unlabeled set distances (`OSPA / GOSPA`) with identity continuity scores (`MOTA / IDSW`).
4. **Dual-Clock Acoustic Closed Loop**: Separate state epoch, publish time, and measurement age across fast/slow clocks. Combine loudspeaker echo exclusion, audio-visual lag retrodiction, and a slew-limited four-state lifecycle machine to steer real beamformers reliably.

> **End-of-Chapter Handoff**: This chapter completes the book's six core algorithmic pillars—localization, beamforming, echo cancellation, dereverberation, separation, and tracking—turning noisy framewise snapshots into smooth multi-target tracks inside a dual-clock closed loop. Algorithms that work cleanly offline still break on real chips under WOLA latency, SRO crystal drift, and cascade-order reversals. [Chapter 10: Engineering Practice, Evaluation, and Industrial Deployment](10_engineering-practice.md) next builds the real-time systems budget and bookwide evaluation suite.

---

> 📄 Page Info: 13 figures (including 3 native bilingual intuition figures, plus cross-reference to Fig. 22 in Ch. 10) | [Back to Overview](00_overview.md)
