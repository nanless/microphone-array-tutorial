🌐 [简体中文](../chapters/09_source-tracking.md) ｜ **English**

> **Chapter 9 · Source Tracking** | [Overview](00_overview.md) | Previous: [Chapter 8](08_speech-separation.md) | Next: [Chapter 10](10_engineering-practice.md)

---

## 9. Source Tracking

<a name="sec-9-1"></a>

### 9.1 Problem Formulation and Acoustic Specifics

#### Core Terminology and Reading Roadmap

Whereas Chapter 4's sound source localization answers "where did the sound come from in this frame?", this chapter's source tracking answers "combining previously accumulated observations, in which direction or position does the source currently reside, and how uncertain is that estimate?"

Start by opening the zero-install [Multi-Target Source Tracking Lab](../assets/readme/lab/tracking-lab.html?lang=en) ([open online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en)) to drag the $\chi^2$ gate threshold and compare GNN versus JPDA across a two-source crossing. Next, follow Worked Example 9-1 in [§9.2](#sec-9-2) to separate the motion prior from the measurement update, then check [E09-05](#e09-05) at the angular seam. When a beamformer consumes the track, read the dual-clock timing and real moving-talker clinic in [§9.4](#sec-9-4); subsections marked `[★★ Advanced]` or `[★★★ Specialized]` can be skipped on a first pass and revisited for nonlinear position fusion or random finite sets.

| Term | Meaning in This Chapter |
|---|---|
| Direction of Arrival (DOA) | Acoustic source direction relative to a designated array coordinate frame |
| Voice Activity Detection (VAD) | Judges whether acoustic speech evidence exists in the current frame; *not* equivalent to judging whether a speaker has left the room |
| State, Measurement, Innovation | Latent variable to be estimated, observation emitted by the localizer, and residual of current measurement minus predicted measurement |
| Prior, Posterior | Probability distribution of the state before and after incorporating the current frame's measurement |
| Covariance | Second central moment of estimation error; diagonal entries give component variances and off-diagonal entries capture linear error correlations |
| Track Label | Local persistent identifier maintained by the tracker; does not automatically equate to permanent speaker identity |

#### Directional States, Positional States, and Observability

Source tracking fuses noisy, pause-interrupted frame-by-frame localization estimates into smooth trajectories, supplying low-jitter causal look directions to adaptive beamformers.

State-vector design follows the available measurements and downstream requirements:

- Tracking horizontal azimuth alone typically uses a two-component state $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$ containing angle and angular velocity;
- Sharp turns or frequent starts and stops may augment angular acceleration $\ddot{\theta}_t$;
- Joint planar position tracking uses $\vec{s}_t=[x_t,y_t,\dot{x}_t,\dot{y}_t]^\top$, with a fixed array reference origin, axis orientation, and consistent length/time units.

The six [LOCATA tasks](https://www.locata.lms.tf.fau.de/tasks/) cover single or multiple sources and different combinations of source and array motion. During the 2018 challenge, participants received source ground truth for the development set; source positions and voice-activity annotations for the evaluation set were withheld.

The final public release provides recordings, array and source positions, source signals, and voice-activity annotations for both sets. Report the split, task number, and activity intervals when calculating framewise errors. [LOCATA final-release manual, §§2, 5–6](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf)

Compared with radar or visual tracking, indoor acoustic source tracking faces four prominent physical challenges:

- Natural speech contains abundant inter-syllable gaps and pauses, so measurements arrive intermittently and require VAD gating plus trajectory coasting across brief silences;
- Strong early room reflections induce non-Gaussian biases and angular outliers (spurious peaks);
- The number of active speakers in meetings and living rooms varies dynamically over time;
- Array-measured DOAs map strongly nonlinearly to Cartesian source coordinates.

Suppose a planar state comprises position and velocity $[x,y,\dot{x},\dot{y}]^\top$ with the array geometric center at $(x_0,y_0)$. Retaining the azimuth convention of Chapters 2–5 ("$+y$ axis as $0^\circ$, positive clockwise toward $+x$"), the noiseless azimuth measurement function is $\theta=\operatorname{atan2}(x-x_0,y-y_0)$ (for four-quadrant arctangent and angle wrapping, see [Chapter 0, §0.1](00_math-foundations.md#sec-0-1)).

Pay close attention to the argument order of `atan2`: the first argument here is the horizontal displacement $x-x_0$ (proportional to $\sin\theta$) and the second is the forward displacement $y-y_0$ (proportional to $\cos\theta$), which differs from the standard polar angle $\operatorname{atan2}(y-y_0,x-x_0)$.

For an array at $(0,0)$ and a source at $(1\ \mathrm{m},2\ \mathrm{m})$, our convention gives $\operatorname{atan2}(1,2)\approx 26.565^\circ$; swapping the arguments yields $\operatorname{atan2}(2,1)\approx 63.435^\circ$, measured from $+x$. Either convention is internally valid, but localizers, trackers, and beamformer steering vectors must share the same angle definition so beams do not steer off target.

From a geometric observability perspective, a single stationary array measuring azimuth alone cannot uniquely determine source range. For an array at the origin, sources at $(1\ \mathrm{m},1\ \mathrm{m})$ and $(2\ \mathrm{m},2\ \mathrm{m})$ sit on the same ray and both yield $45^\circ$; scaling coordinates radially by any positive factor leaves the azimuth unchanged.

Even across multiple frames, as long as the array stays stationary at the origin and the source moves at unknown constant velocity $\vec{p}(t)=\vec{p}_0+t\vec{v}$ (neglecting propagation delay for the moment), scaling initial position and velocity together by any $a>0$ gives $\vec{p}_a(t)=a\vec{p}(t)$ at every instant $t$. Because the positive factor $a$ cancels from the coordinate ratio, the four-quadrant arctangent satisfies $\operatorname{atan2}(ax,ay)=\operatorname{atan2}(x,y)$, yielding:

$$\begin{aligned}
\vec{p}(t)&=\vec{p}_0+t\vec{v},\\
\vec{p}_a(t)&=a\vec{p}_0+t(a\vec{v})=a\vec{p}(t),\\
h(\vec{p}_a(t))&=h(\vec{p}(t)).
\end{aligned}\tag{9-1}$$

The entire scaled trajectory produces identical instantaneous azimuths frame for frame (see Exercise [E09-17](#e09-17) for the 4-D Jacobian null-space proof and Fig. 56(a)–(b) below). Accumulating more frames reduces tangential angular noise but cannot resolve radial scale; replacing a linear Kalman filter with an Extended Kalman Filter (EKF) or Unscented Kalman Filter (UKF) still cannot recover true range from bearings-only data.

Recovering a 2-D or 3-D position requires range information, which can come from intersecting bearings from spatially separated subarrays, wavefront curvature in near-field time differences of arrival (TDOAs), or a change in observation geometry as the array moves.

For a constant-velocity target in two dimensions, [Payne (1989)](https://doi.org/10.1080/00207178908559665) derives the observability conditions for a moving observer measuring bearings alone.

Once position is observable, the tracker must handle the nonlinearity of $\operatorname{atan2}$. Two standard routes apply: an EKF linearizes the measurement locally via a first-order tangent plane at the predicted mean; a UKF skips derivatives and deterministically selects a small set of representative points around the prior mean (for example, $5$ points for a 2-D angular state or $9$ points for a 4-D planar state—not additional physical speakers), passes each through the original curved function, and recovers transformed moments by weighted summation (detailed in §9.2.3).

When a source passes close to the array so azimuth changes sharply with position, UKFs or particle filters outperform first-order EKFs; if a source passes straight through the array center $(x_0,y_0)$, azimuth is geometrically undefined and no filter can bypass that singularity. We begin below with the linear Kalman filter (KF), then build up to nonlinear observations and switching motion models.

<a name="sec-9-2"></a>

### 9.2 Single-Target Tracking

<a name="sec-9-2-1"></a>

#### 9.2.1 Kalman Prediction, Measurement Update, and Angular Boundaries

Let $t$ denote the discrete frame index, $\vec{s}_t\in\mathbb{R}^d$ the $d$-dimensional state column vector, and $\vec{z}_t\in\mathbb{R}^p$ the $p$-dimensional localizer observation. The linear state-space model reads:

$$\begin{aligned}
\vec{s}_t&=\mathbf{F}\vec{s}_{t-1}+\vec{v}_t,\\
\vec{z}_t&=\mathbf{H}\vec{s}_t+\vec{w}_t.
\end{aligned}\tag{9-2}$$

Here $\mathbf{F}\in\mathbb{R}^{d\times d}$ is the state transition matrix encoding deterministic frame-to-frame kinematics; $\mathbf{H}\in\mathbb{R}^{p\times d}$ maps the internal state into measurement space; and $\vec{v}_t\in\mathbb{R}^d$, $\vec{w}_t\in\mathbb{R}^p$ represent process noise (unmodeled accelerations or turns) and measurement noise (single-frame DOA error).

Standard Kalman derivations assume $\vec{v}_t$ and $\vec{w}_t$ are zero-mean white sequences, mutually uncorrelated and orthogonal to initial state error. This defines symmetric positive-semidefinite covariances $\mathbf{Q}=\mathbb{E}[\vec{v}_t\vec{v}_t^\top]$ ($d\times d$) and $\mathbf{R}=\mathbb{E}[\vec{w}_t\vec{w}_t^\top]$ ($p\times p$, typically positive definite for stable inversion).

In practice, systematic mounting-angle biases (nonzero noise mean) should be calibrated or augmented into the state, while heavily overlapping STFT windows introduce temporal error correlation that calls for cross-covariance modeling or state augmentation.

Given observations up to frame $t-1$, denote the prior predicted mean by $\hat{\vec{s}}_t^-$, prior error by $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-$, and prior covariance by $\mathbf{P}_t^-=\mathbb{E}[\vec{e}_t^-(\vec{e}_t^-)^\top]$. After incorporating $\vec{z}_t$, denote posterior mean, covariance, and Kalman gain by $\hat{\vec{s}}_t$, $\mathbf{P}_t$, and $\mathbf{K}_t\in\mathbb{R}^{d\times p}$.

Under these zero-mean uncorrelated second-order assumptions, the Kalman recursion achieves Linear Minimum Mean Square Error (LMMSE) optimality; if the initial state and noises are further jointly Gaussian, the posterior stays Gaussian and matches the exact Bayesian conditional mean (see [Chapter 0, §0.5](00_math-foundations.md#sec-0-5) and [Kalman, 1960](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)).

When checking physical units, entry $(i,j)$ of a covariance matrix carries the product of the units of state components $i$ and $j$. For two-component angular motion $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$ ($\mathrm{deg}$, $\mathrm{deg/frame}$), diagonal entries carry $\mathrm{deg}^2$ and $(\mathrm{deg/frame})^2$, off-diagonal entries carry $\mathrm{deg}^2/\mathrm{frame}$, and $\mathbf{H}=[1,\ 0]$. A three-component angular state $[\theta,\dot{\theta},\ddot{\theta}]^\top$ uses $\mathbf{H}=[1,\ 0,\ 0]$ and should not be misread as 3-D spatial coordinates.

When the localizer emits a single scalar azimuth ($p=1$), the measurement reduces to scalar $\theta_t^{\mathrm{obs}}$, and $\mathbf{R}$, $\mathbf{S}_t$ reduce to scalar variances written $R$ and $S_t$ in scalar equations while retaining boldface $\mathbf{R}$, $\mathbf{S}_t$ in general multivariate derivations.

Recursive Bayesian tracking operates as an alternating predict–gate–update loop. Figure 104 summarizes this cycle visually and previews how unimodal Gaussian Kalman filters contrast with multimodal particle filters:

![Figure 104: Recursive Bayesian tracking (predict–gate–update) and Kalman filter vs. particle filter](../figures_en/fig104_bayesian_kf_vs_pf.png)

Figure 104 provides a roadmap for the entire section: each frame extrapolates the previous posterior forward using the motion model (**predict**), screens out implausible reverberant outliers via statistical thresholds (**gate**), and blends accepted measurements with the prior according to their relative uncertainties (**update**). When the posterior stays unimodal and nearly symmetric, a Kalman filter tracks just one mean vector and covariance ellipse; when strong reflections or nonlinear geometry create skewed or multimodal posteriors, §9.2.4's particle filter represents the distribution with a cloud of weighted samples.

Before deriving individual filters, three probability fundamentals unify the entire recursive tracking framework: the law of total probability $p(x)=\int p(x\mid y)p(y)\,\mathrm{d}y$, Bayes' rule $p(x\mid z)\propto p(z\mid x)p(x)$, and the first-order Markov assumption (the current state depends only on the previous state, and the current measurement is conditionally independent of other frames given the current state).

Intuitively, single-target tracking is a two-beat cycle of shifting and sharpening a probability cloud. Prediction carries the previous posterior cloud forward under the motion model while process uncertainty naturally widens it; update scores every candidate state against the current localizer likelihood, lifting consistent states, flattening inconsistent ones, and renormalizing into the new posterior.

Denote measurements through frame $t$ by $\vec{z}_{1:t}=(\vec{z}_1,\ldots,\vec{z}_t)$. Given the previous posterior $p(\vec{s}_{t-1}\mid\vec{z}_{1:t-1})$, integrating over $\vec{s}_{t-1}$ with the Markov transition density $p(\vec{s}_t\mid\vec{s}_{t-1})$ yields the **Chapman–Kolmogorov prediction equation**:

$$\begin{aligned}
p(\vec{s}_t\mid\vec{z}_{1:t-1})
&=\int p(\vec{s}_t\mid\vec{s}_{t-1})\,
p(\vec{s}_{t-1}\mid\vec{z}_{1:t-1})\,\mathrm{d}\vec{s}_{t-1}.
\end{aligned}$$

Once measurement $\vec{z}_t$ arrives, weighting the predicted prior pointwise by the observation likelihood $p(\vec{z}_t\mid\vec{s}_t)$ and normalizing yields the **Bayesian measurement update equation**:

$$\begin{aligned}
p(\vec{s}_t\mid\vec{z}_{1:t})
&=\frac{p(\vec{z}_t\mid\vec{s}_t)\,p(\vec{s}_t\mid\vec{z}_{1:t-1})}
{p(\vec{z}_t\mid\vec{z}_{1:t-1})},\\
p(\vec{z}_t\mid\vec{z}_{1:t-1})
&=\int p(\vec{z}_t\mid\vec{s}_t)\,
p(\vec{s}_t\mid\vec{z}_{1:t-1})\,\mathrm{d}\vec{s}_t.
\end{aligned}$$

Reading every term: $\vec{s}_t\in\mathbb{R}^d$ is the hidden state, $p(\vec{s}_t\mid\vec{s}_{t-1})$ encodes motion dynamics, and $p(\vec{z}_t\mid\vec{s}_t)$ encodes localizer error statistics. The denominator $p(\vec{z}_t\mid\vec{z}_{1:t-1})$ is the marginal likelihood (normalizing constant) ensuring the posterior integrates to $1$ over the full state space (for a 1-D angular state, probability density carries units of $\mathrm{deg}^{-1}$ or $\mathrm{rad}^{-1}$).

The four filters introduced across this chapter are not four isolated formulas, but four solution routes to this same pair of integral equations:

- **KF**: Under linear-Gaussian models, both integrals have exact closed forms, keeping the posterior unimodal Gaussian so only mean and covariance need updating;
- **EKF**: Linearizes nonlinear functions locally via a first-order tangent plane at the predicted mean, then applies the Gaussian analytic update;
- **UKF**: Avoids derivatives by passing a small deterministic set of Sigma points through the nonlinear function to recover the first two moments approximately;
- **PF**: Drops the unimodal Gaussian shape assumption and performs Monte Carlo numerical integration with many weighted random samples, capturing skewed and multimodal posteriors.

To see one cycle in action, trace a two-bin discrete bearing space $\{0^\circ,10^\circ\}$: start from previous posterior $[0.8,\ 0.2]$ with transition rule "$0.75$ stay in the same bin, $0.25$ step to the neighbor." Discrete summation in the prediction step yields prior $[0.8\times 0.75+0.2\times 0.25,\ 0.8\times 0.25+0.2\times 0.75]=[0.65,\ 0.35]$, flattening the distribution.

Now suppose the current observation gives bin likelihoods $[0.2,\ 0.6]$. Multiplying elementwise produces $[0.13,\ 0.21]$ with normalizing denominator $0.34$, updating the posterior to $[13/34,\ 21/34]\approx[0.382,\ 0.618]$ and shifting mass toward $10^\circ$. In continuous high-dimensional non-Gaussian problems, these integrals rarely admit closed forms and grid integration scales exponentially with dimension, so practical trackers pick KF, EKF, UKF, or PF according to model structure.

**Intuition First: 1-D Kalman "Precision Addition."** Before writing the multivariate matrices, look at how a scalar Kalman update works. Define **precision** as inverse variance $\tau=1/\sigma^2$ ($\mathrm{deg}^{-2}$): tighter uncertainty means a sharper bell curve and higher precision. Multiplying a Gaussian prior $\mathcal{N}(\hat{s}^-,\sigma_{\mathrm{pred}}^2)$ by an independent measurement likelihood $\mathcal{N}(s,\sigma_{\mathrm{meas}}^2)$ adds their quadratic exponents directly:

$$\frac{(s-\hat{s}^-)^2}{\sigma_{\mathrm{pred}}^2}+\frac{(z-s)^2}{\sigma_{\mathrm{meas}}^2}
=\left(\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}\right)s^2
-2\left(\frac{\hat{s}^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right)s+C_0,$$

where $C_0$ does not depend on $s$. Matching $(s-\hat{s}^+)^2/\sigma_{\mathrm{post}}^2$ reads off the **precision-addition law** and precision-weighted mean:

$$\begin{aligned}
\frac{1}{\sigma_{\mathrm{post}}^2}&=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2},\\
\hat{s}^+&=\sigma_{\mathrm{post}}^2\left(\frac{\hat{s}^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right)
=\hat{s}^-+\frac{\sigma_{\mathrm{pred}}^2}{\sigma_{\mathrm{pred}}^2+\sigma_{\mathrm{meas}}^2}(z-\hat{s}^-).
\end{aligned}$$

Check this with quick numbers: take prior $\hat{s}^-=18^\circ$ with $\sigma_{\mathrm{pred}}=6.0^\circ$ (precision $1/36\approx 0.028\ \mathrm{deg}^{-2}$) and measurement $z=30^\circ$ with $\sigma_{\mathrm{meas}}=3.0^\circ$ (precision $1/9\approx 0.111\ \mathrm{deg}^{-2}$). Their precisions sum to $5/36\approx 0.139\ \mathrm{deg}^{-2}$, tightening posterior std to $\sigma_{\mathrm{post}}=\sqrt{36/5}\approx 2.68^\circ$. The innovation weight $K=36/(36+9)=0.80$ is the scalar Kalman gain, pulling the mean to $18^\circ+0.80(30^\circ-18^\circ)=27.6^\circ$, closer to the four-times-sharper measurement (see Fig. 155(a) below).

Lifting this scalar "extrapolate, then weight by uncertainty" rule to vectors and matrices yields the **Five-Step Kalman Filter (KF) Recursion** (for `[angle, angular velocity]` state):

1. **Predict state**:

    $$\hat{\vec{s}}^-_t = \mathbf{F}\hat{\vec{s}}_{t-1}.\tag{9-3}$$

2. **Predict covariance**:

    $$\begin{aligned}
    \mathbf{P}^-_t&=\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top
    +\mathbf{Q}.
    \end{aligned}\tag{9-4}$$

    Why does covariance prediction sandwich $\mathbf{P}_{t-1}$ between $\mathbf{F}$ and $\mathbf{F}^\top$? Subtracting Eq. (9-3) from Eq. (9-2) gives the prior error $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-=\mathbf{F}\vec{e}_{t-1}+\vec{v}_t$. Because $\vec{e}_{t-1}$ and current process noise $\vec{v}_t$ are zero mean and uncorrelated, cross-terms vanish in the outer-product expectation, yielding $\mathbf{P}_t^-=\mathbb{E}[(\mathbf{F}\vec{e}_{t-1}+\vec{v}_t)(\mathbf{F}\vec{e}_{t-1}+\vec{v}_t)^\top]=\mathbf{F}\mathbb{E}[\vec{e}_{t-1}\vec{e}_{t-1}^\top]\mathbf{F}^\top+\mathbb{E}[\vec{v}_t\vec{v}_t^\top]=\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top+\mathbf{Q}$. Thus $\mathbf{F}$ propagates and couples the previous frame's uncertainty into the current frame, and $\mathbf{Q}$ adds process noise from unmodeled motion. Under uncorrelated or positively correlated errors in constant-velocity coasting, angle variance grows across missed frames (see the pitfall box after Worked Example 9-1 for a negative cross-covariance counterexample).

3. **Compute Kalman gain**:

    $$\begin{aligned}
    \mathbf{S}_t&=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R},\\
    \mathbf{K}_t&=\mathbf{P}_t^-\mathbf{H}^\top\mathbf{S}_t^{-1}.
    \end{aligned}\tag{9-5}$$

    Similarly, substituting the measurement equation into the innovation gives $\vec{\nu}_t=\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-=\mathbf{H}\vec{e}_t^-+\vec{w}_t$; since $\vec{e}_t^-$ and $\vec{w}_t$ are uncorrelated, the outer-product expectation sandwiches $\mathbf{P}_t^-$ between $\mathbf{H}$ and $\mathbf{H}^\top$ to give total innovation covariance $\mathbf{S}_t=\mathbb{E}[\vec{\nu}_t\vec{\nu}_t^\top]=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R}$. For scalar DOA ($p=1$) holding the other variance fixed, smaller measurement variance $R$ raises angle gain while smaller predicted angle variance lowers it; avoid extrapolating that scalar monotonicity entry-by-entry to general multivariate gains.

4. **Update state**:

    $$\begin{aligned}
    \nu_t&=\theta_t^{\mathrm{obs}}-\mathbf{H}\hat{\vec{s}}_t^-,\\
    \hat{\vec{s}}_t&=\hat{\vec{s}}_t^-+\mathbf{K}_t\nu_t.
    \end{aligned}\tag{9-6}$$

    The residual $\nu_t$ is the *innovation*, measuring new information beyond prior prediction; in multivariate form $\vec{\nu}_t=\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-$ has covariance $\mathbf{S}_t$.

5. **Update covariance**:

    $$\begin{aligned}
    \mathbf{P}_t&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}^-_t.
    \end{aligned}\tag{9-7}$$

Whenever azimuths cross the branch cut of the representation interval, angular innovations in Eq. (9-6) should not use plain real subtraction. Fixing horizontal azimuths onto $[-180^\circ,180^\circ)$ defines the shortest circular wrap operator:

$$\begin{aligned}
b&=\alpha+180^\circ,\\
r&=b\bmod 360^\circ,\\
\operatorname{wrap}_{180}(\alpha)&=r-180^\circ.
\end{aligned}\tag{9-8}$$

Here $\bmod$ takes the nonnegative remainder $r\in[0^\circ,360^\circ)$ matching the positive divisor $360^\circ$. Step 4 wraps the raw difference $\Delta\theta_t=\theta_t^{\mathrm{obs}}-\mathbf{H}\hat{\vec{s}}_t^-$ as $\nu_t=\operatorname{wrap}_{180}(\Delta\theta_t)$.

After both prediction and update, wrap the angle component of the state back into $[-180^\circ,180^\circ)$; angular velocity $\dot{\theta}_t$ lives in the tangent space and should remain unwrapped. Keeping inputs near the principal interval before differencing also avoids unnecessary floating-point precision loss.

Consider an intuitive example: predicted azimuth is $+179^\circ$ and measured azimuth is $-179^\circ$. On the circle, the source stepped just $+2^\circ$ clockwise across the rear seam, yet plain subtraction yields $-358^\circ$. Without wrapping, the filter pulls the state almost a full revolution backward, and innovation gating falsely rejects a valid measurement.

At exact antipodal separation ($180^\circ$), clockwise and counterclockwise arcs tie in length and Eq. (9-8) returns $-180^\circ$ by convention, so innovation sign alone cannot resolve turn direction.

Keep two domain limits in mind as well: angle wrapping handles unimodal local Gaussians crossing a coordinate seam, whereas wide or front–back bimodal posteriors require circular statistics or particle filters. Conversely, a wall-mounted linear array operating over $[-90^\circ,90^\circ]$ has physically separate endfire limits and should not apply $360^\circ$ wrap-around.

<a name="sec-9-2-2"></a>

#### 9.2.2 Worked Example 9-1: Step-by-Step Hand Calculation of One Kalman Filter Cycle

Before deriving optimal gains and statistical gating, let us walk through one complete prediction-and-update cycle of Eqs. (9-3)–(9-7) with concrete numbers so the matrix mechanics become tangible.

**Inputs and model specification.** Consider a single speaker moving smoothly in azimuth relative to an array (a stationary speaker turning their head in place does not shift mouth location). Take two-component state $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$ in degrees ($\mathrm{deg}$) and degrees per frame ($\mathrm{deg/frame}$):

- Previous posterior mean: $\hat{\vec{s}}_{t-1}=[30,\ 0.5]^\top$ ($30^\circ$, moving at $+0.5^\circ/\mathrm{frame}$);
- Previous posterior covariance: $\mathbf{P}_{t-1}=\operatorname{diag}(4,0.25)$ (angle std $2^\circ$, velocity std $0.5\ \mathrm{deg/frame}$, zero correlation);
- State transition matrix ($1$-frame constant-velocity step): $\mathbf{F}=\begin{bmatrix}1&1\\0&1\end{bmatrix}$;
- Process noise covariance: $\mathbf{Q}=\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}$ (larger $\mathbf{Q}$ relaxes the motion prior);
- Observation model and reading: $\mathbf{H}=[1,\ 0]$, measurement $\theta_t^{\mathrm{obs}}=32^\circ$, and scalar measurement variance $R=25\ \mathrm{deg}^2$ ($5^\circ$ single-frame std, coarser than the prediction).

**Step 1: State prediction** $\hat{\vec{s}}_t^-=\mathbf{F}\hat{\vec{s}}_{t-1}$. Adding angular velocity onto azimuth gives:

$$\begin{aligned}
\hat{\vec{s}}_t^-&=\begin{bmatrix}1&1\\0&1\end{bmatrix}
\begin{bmatrix}30\\0.5\end{bmatrix}
=\begin{bmatrix}30+0.5\\0.5\end{bmatrix}
=\begin{bmatrix}30.5\\0.5\end{bmatrix}.
\end{aligned}$$

Before seeing the new measurement, the model extrapolates the source to $30.5^\circ$ at $0.5^\circ/\mathrm{frame}$.

**Step 2: Covariance prediction** ($\mathbf{P}_t^-$ via Eq. (9-4)). Multiply $\mathbf{F}\mathbf{P}_{t-1}$ first, then right-multiply by $\mathbf{F}^\top=\begin{bmatrix}1&0\\1&1\end{bmatrix}$:

$$\begin{aligned}
\mathbf{F}\mathbf{P}_{t-1}
&=\begin{bmatrix}1&1\\0&1\end{bmatrix}
\begin{bmatrix}4&0\\0&0.25\end{bmatrix}
=\begin{bmatrix}4&0.25\\0&0.25\end{bmatrix},\\
\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top
&=\begin{bmatrix}4+0.25&0.25\\0.25&0.25\end{bmatrix}
=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}.
\end{aligned}$$

Even before adding $\mathbf{Q}$, top-left angle variance grows from $4$ to $4.25$ and off-diagonal entries acquire $+0.25$ correlation because velocity uncertainty couples into angle prediction of the same sign. Adding $\mathbf{Q}$ gives:

$$\begin{aligned}
\mathbf{P}_t^-&=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}
+\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}
=\begin{bmatrix}4.35&0.25\\0.25&0.26\end{bmatrix},
\end{aligned}$$

giving a predicted angle std of $\sqrt{4.35}\approx 2.09^\circ$.

**Step 3: Kalman gain** $\mathbf{K}_t=\mathbf{P}_t^-\mathbf{H}^\top S_t^{-1}$. Since $\mathbf{H}=[1,\ 0]$ extracts the angle entry, $\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top=4.35$, yielding scalar innovation variance

$$\begin{aligned}
S_t&=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+R
=4.35+25=29.35\ \mathrm{deg}^2.
\end{aligned}$$

Dividing column 1 of $\mathbf{P}_t^-$ by $S_t$ yields the $2\times 1$ gain vector:

$$\begin{aligned}
\mathbf{K}_t&=\frac{1}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}
\approx\begin{bmatrix}0.148\\0.0085\end{bmatrix}.
\end{aligned}$$

To six decimals, $K_1\approx 0.148211$ and $K_2\approx 0.008518$. Their roles are transparent: because measurement variance ($25$) far exceeds predicted angle variance ($4.35$), angle adopts only $\approx 14.8\%$ of the innovation; meanwhile, positive cross-covariance $P_{21}^-=0.25>0$ lets the angle residual nudge angular velocity upward by $K_2\approx 0.0085\ (\mathrm{frame})^{-1}$.

**Step 4: State update** $\hat{\vec{s}}_t=\hat{\vec{s}}_t^-+\mathbf{K}_t\nu_t$. Innovation is $\nu_t=32^\circ-30.5^\circ=1.5^\circ$ (no seam crossing); substituting exact fractional gains gives

$$\begin{aligned}
\hat{\vec{s}}_t&=\begin{bmatrix}30.5\\0.5\end{bmatrix}
+\frac{1.5}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}
\approx\begin{bmatrix}30.722317\\0.512777\end{bmatrix}.
\end{aligned}$$

Posterior azimuth lands at $30.72^\circ$, leaning toward the tighter prediction, while angular velocity updates to $0.513^\circ/\mathrm{frame}$.

**Step 5: Covariance update** ($\mathbf{P}_t$ via Eq. (9-7)). Keep unrounded fractional gains $\mathbf{K}_t=[4.35,\ 0.25]^\top/29.35$ during hand calculation to avoid trailing-digit drift or asymmetric off-diagonals:

$$\begin{aligned}
\mathbf{I}-\mathbf{K}_t\mathbf{H}
&=\begin{bmatrix}1-4.35/29.35&0\\-0.25/29.35&1\end{bmatrix}
=\begin{bmatrix}25/29.35&0\\-0.25/29.35&1\end{bmatrix},\\
\mathbf{P}_t&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}_t^-
\approx\begin{bmatrix}3.705&0.213\\0.213&0.258\end{bmatrix}.
\end{aligned}$$

Checking exact fractions: $P_{11}=25\times 4.35/29.35\approx 3.705281$, $P_{12}=P_{21}=25\times 0.25/29.35\approx 0.212947$, and $P_{22}=0.26-0.25^2/29.35\approx 0.257871$, rounding to three decimals only at the end.

**Interpretation and failure boundaries.** Fusing the observation narrows angle variance from $4.35\ \mathrm{deg}^2$ to $3.705\ \mathrm{deg}^2$ (std from $2.09^\circ$ to $\approx 1.92^\circ$), confirming that even a coarse $5^\circ$-std reading improves on prediction alone when unbiased and properly calibrated.

If the speaker pauses on the next frame, Steps 3–5 are skipped while Steps 1–2 coast the state forward and widen variance—the mathematical engine behind §9.4's silence hold. Conversely, if the speaker stops abruptly or $32^\circ$ is replaced by an ungated $85^\circ$ wall-reflection outlier, nominal $\mathbf{P}_t$ still shrinks while actual direction error worsens sharply.

> **Common Pitfall: Does Every Predicted Variance Entry Always Increase?**
>
> In Worked Example 9-1, uncorrelated initial errors caused angle variance to rise from $4$ to $4.35$. Adding positive-semidefinite $\mathbf{Q}$ in Eq. (9-4), however, does *not* guarantee that every diagonal entry increases on every step. Propagating symmetric positive-definite $\mathbf{P}=\begin{bmatrix}4&-1\\-1&1\end{bmatrix}$ ($\det=3>0$) with $\mathbf{Q}=\mathbf{0}$ through $\mathbf{F}=\begin{bmatrix}1&1\\0&1\end{bmatrix}$ produces $\mathbf{P}^-=\begin{bmatrix}3&0\\0&1\end{bmatrix}$: error cancellation from the negative cross-covariance reduces angle variance from $4$ to $3$. Monotonic variance growth across dropouts holds in the usual case of uncorrelated or positively correlated constant-velocity errors.

#### Why the Gain Weights by Uncertainty

Building on §9.2.1's 1-D precision-addition intuition, two foundational questions remain: why does matrix gain Eq. (9-5) remain optimal even without Gaussianity, and why does production code prefer the longer **Joseph stabilized form** over Eq. (9-7)? Both follow from positive-semidefinite matrices and trace differentiation rules ([Appendix C, §18.4.1](18_appendix-advanced-math.md#sec-18-4-1)).

![Figure 155: 1-D Kalman precision-addition intuition and 2-D Mahalanobis chi-squared innovation gating](../figures_en/fig155_kalman_precision_chi2_gate.png)

Figure 155 pairs the update intuition with the gating rule developed next:

- **Panel (a)** illustrates §9.2.1's exact numbers: multiplying the broad prior ($18^\circ,\ \sigma_{\mathrm{pred}}=6.0^\circ$) by the sharper measurement ($30^\circ,\ \sigma_{\mathrm{meas}}=3.0^\circ$) sums precision to $0.139\ \mathrm{deg}^{-2}$, sharpening posterior std to $\sigma_{\mathrm{post}}=2.68^\circ$ and pulling the center to $27.6^\circ$ with gain $K=0.80$.
- **Panel (b)** shows the 2-D innovation plane ($p=2$, $(\nu_\theta,\nu_{\dot\theta})$) with $\chi_2^2$ ellipses ($95\%$ gate $5.99$, $99\%$ gate $9.21$): normal detections fall inside while a reverberant outlier at $d_M^2=24.0>9.21$ is rejected before updating; when only a single azimuth angle is observed ($p=1$), this 2-D elliptical gate collapses to a 1-D $\chi_1^2$ innovation interval ($95\%$ threshold $3.84$, $99\%$ threshold $6.63$).

Now lift this intuition to general multivariate matrices without assuming Gaussianity. For **any** linear gain matrix $\mathbf{K}_t\in\mathbb{R}^{d\times p}$, substituting $\vec{z}_t=\mathbf{H}\vec{s}_t+\vec{w}_t$ into $\mathbf{K}_t(\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-)$ expresses posterior error $\vec{e}_t=\vec{s}_t-\hat{\vec{s}}_t$ in terms of prior error $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-$ and measurement noise $\vec{w}_t$:

$$\begin{aligned}
\vec{e}_t
&=\vec{s}_t-\hat{\vec{s}}_t^-
-\mathbf{K}_t(\mathbf{H}\vec{e}_t^-+\vec{w}_t)\\
&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\vec{e}_t^-
-\mathbf{K}_t\vec{w}_t.
\end{aligned}$$

Conditioned on pre-update history, $\vec{e}_t^-$ and $\vec{w}_t$ are zero mean and uncorrelated with covariances $\mathbf{P}_t^-$ and $\mathbf{R}$. For any fixed gain $\mathbf{K}_t$ (even suboptimal), cross-terms vanish in the outer-product expectation, yielding the **Joseph covariance update**:

$$\begin{aligned}
\mathbf{A}_t&=\mathbf{I}-\mathbf{K}_t\mathbf{H},\\
\mathbf{P}_t&=\mathbf{A}_t\mathbf{P}_t^-\mathbf{A}_t^\top
+\mathbf{K}_t\mathbf{R}\mathbf{K}_t^\top.
\end{aligned}\tag{9-9}$$

When gating or gain adapts to the current innovation, $\mathbf{K}_t$ cannot simply be pulled outside the expectation; Eq. (9-9) still gives a positive-semidefinite nominal recursion, while actual error covariance requires separate validation (see the [Kalman AEC derivation in Chapter 6](06_aec.md)).

Given Eq. (9-9), finding the optimal gain reduces to minimizing total posterior mean-square error—the trace $J(\mathbf{K}_t)=\operatorname{tr}(\mathbf{P}_t)$. In the scalar case ($d=p=1,H=1$), posterior error is $e^+=(1-k)e^--kw$; differentiating with respect to $k$ and setting to zero yields:

$$\begin{aligned}
J(k)&=\mathbb{E}[(s-\hat{s}^+)^2]=(1-k)^2P^-+k^2R,\\
J'(k)&=-2(1-k)P^-+2kR=0,\\
k_*&=\frac{P^-}{P^-+R}.
\end{aligned}\tag{9-10}$$

Check both the precision-addition law and Eq. (9-10) at $P^-=4\ \mathrm{deg}^2,R=1\ \mathrm{deg}^2$: prior precision $1/4$ plus measurement precision $1$ gives total precision $5/4$, so $P^+=4/5\ \mathrm{deg}^2$; Eq. (9-10) likewise gives $k_*=4/5$ and $P^+=(1/5)^2\times 4+(4/5)^2\times 1=4/5\ \mathrm{deg}^2$. Conversely, if a measurement carries unmodeled reverberant bias, artificially shrinking $R$ drags the estimate onto that bias.

Lifting the same derivative to matrices, write $\mathbf{S}_t=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R}$ and expand Eq. (9-9):

$$\begin{aligned}
\mathbf{P}_t
&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-
-\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top
+\mathbf{K}_t\mathbf{S}_t\mathbf{K}_t^\top.
\end{aligned}$$

Because transposition leaves the trace unchanged ($\operatorname{tr}(\mathbf{M}^\top)=\operatorname{tr}(\mathbf{M})$) and $\mathbf{P}_t^-$ is symmetric, the two linear cross-terms are transposes of each other and carry identical traces: $\operatorname{tr}(\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top)=\operatorname{tr}\bigl((\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)^\top\bigr)=\operatorname{tr}(\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)$, combining with factor $-2$ into $\operatorname{tr}(\mathbf{P}_t)=\operatorname{tr}(\mathbf{P}_t^-)-2\operatorname{tr}(\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)+\operatorname{tr}(\mathbf{K}_t\mathbf{S}_t\mathbf{K}_t^\top)$. Applying standard trace gradients—$\nabla_{\mathbf{K}}\operatorname{tr}(\mathbf{K}\mathbf{B})=\mathbf{B}^\top$ and $\nabla_{\mathbf{K}}\operatorname{tr}(\mathbf{K}\mathbf{S}\mathbf{K}^\top)=2\mathbf{K}\mathbf{S}$ for symmetric $\mathbf{P}_t^-,\mathbf{S}_t$—and setting the gradient to zero yields:

$$\begin{aligned}
\frac{\partial\operatorname{tr}(\mathbf{P}_t)}{\partial\mathbf{K}_t}
&=-2(\mathbf{H}\mathbf{P}_t^-)^\top
+2\mathbf{K}_t\mathbf{S}_t
=-2\mathbf{P}_t^-\mathbf{H}^\top
+2\mathbf{K}_t\mathbf{S}_t=\mathbf{0},\\
\mathbf{K}_t&=\mathbf{P}_t^-\mathbf{H}^\top\mathbf{S}_t^{-1},
\end{aligned}$$

which is optimal Kalman gain Eq. (9-5). Substituting $\mathbf{K}_t\mathbf{S}_t=\mathbf{P}_t^-\mathbf{H}^\top$ into the final term of the $\mathbf{P}_t$ expansion cancels the negative transpose term directly, leaving shorthand Eq. (9-7):

$$\begin{aligned}
\mathbf{P}_t&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^--\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top+(\mathbf{P}_t^-\mathbf{H}^\top)\mathbf{K}_t^\top\\
&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}_t^-.
\end{aligned}$$

**Direct Proof of Symmetry and Positive Semidefiniteness of the Joseph Form.** Multiply Eq. (9-9) on the left by $\vec{u}^\top$ and on the right by $\vec{u}$ for any nonzero $\vec{u}\in\mathbb{R}^d$, defining auxiliary vectors $\vec{v}=\mathbf{A}_t^\top\vec{u}\in\mathbb{R}^d$ and $\vec{y}=\mathbf{K}_t^\top\vec{u}\in\mathbb{R}^p$:

$$\begin{aligned}
\vec{u}^\top\mathbf{P}_t\vec{u}
&=\vec{u}^\top\mathbf{A}_t\mathbf{P}_t^-\mathbf{A}_t^\top\vec{u}
+\vec{u}^\top\mathbf{K}_t\mathbf{R}\mathbf{K}_t^\top\vec{u}\\
&=\vec{v}^\top\mathbf{P}_t^-\vec{v}
+\vec{y}^\top\mathbf{R}\vec{y}\ge 0.
\end{aligned}$$

Reading each term: whenever inputs satisfy $\mathbf{P}_t^-\succeq\mathbf{0}$ and $\mathbf{R}\succeq\mathbf{0}$, both quadratic forms on the right are nonnegative, so their sum is nonnegative and $\mathbf{P}_t\succeq\mathbf{0}$; both terms are also invariant under transposition, preserving symmetry automatically. By contrast, shorthand Eq. (9-7) subtracts nearly equal matrices ($\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-$), which at high SNR ($\mathbf{K}_t\mathbf{H}\approx\mathbf{I}$) or under suboptimal gains can lose symmetry or yield negative variances under rounding.

A quick numerical check illustrates this difference: still taking $P^-=4\ \mathrm{deg}^2,R=1\ \mathrm{deg}^2,H=1$, suppose a gain clamp selects suboptimal gain $k=1/2$ instead of optimal $4/5$. Joseph Eq. (9-9) evaluates the true posterior variance $(1-1/2)^2\cdot 4+(1/2)^2\cdot 1=1.25\ \mathrm{deg}^2$, whereas misapplying shorthand $(1-k)P^-$ (valid only at optimal $k_*$) wrongly reports $2.0\ \mathrm{deg}^2$.

Pushing further to an overshoot gain $k=1.2$, shorthand Eq. (9-7) even produces an impossible negative variance of $-0.8\ \mathrm{deg}^2$, while Joseph Eq. (9-9) still accurately evaluates to $(-0.2)^2\cdot 4+1.2^2\cdot 1=1.60\ \mathrm{deg}^2>0$.

Failure boundary: Joseph's positive-semidefinite guarantee depends on valid inputs $\mathbf{P}_t^-\succeq\mathbf{0}$ and $\mathbf{R}\succeq\mathbf{0}$. If an upstream operation corrupts an input covariance into an indefinite matrix with negative eigenvalues, Eq. (9-9) cannot repair it automatically, so implementations should still verify symmetry and positive semidefiniteness before updating.

#### Innovation Gating and Covariance Validity

Strong room reflections routinely create transient spurious peaks far from the true speaker, so innovations should be checked against prediction uncertainty before updating. For innovation $\vec{\nu}_t\in\mathbb{R}^p$ and covariance $\mathbf{S}_t$, the Normalized Innovation Squared (NIS, or squared Mahalanobis distance) is

$$\begin{aligned}
\epsilon_\nu&=\vec{\nu}_t^\top\mathbf{S}_t^{-1}\vec{\nu}_t,\\
p=1:\quad\epsilon_\nu&=\nu_t^2/S_t.
\end{aligned}\tag{9-11}$$

Under a consistent linear-Gaussian model, accurate association, and positive-definite $\mathbf{S}_t$, $\epsilon_\nu$ **prior to gating** follows a $\chi_p^2$ distribution. Four lines via Cholesky factorization ([Chapter 0, §0.3](00_math-foundations.md#sec-0-3)) explain why: since $\mathbf{S}_t$ is symmetric positive definite, write $\mathbf{S}_t=\mathbf{L}\mathbf{L}^\top$ and define the whitened innovation $\tilde{\vec{\nu}}_t=\mathbf{L}^{-1}\vec{\nu}_t$:

$$\begin{aligned}
\mathbb{E}[\tilde{\vec{\nu}}_t]&=\mathbf{L}^{-1}\mathbb{E}[\vec{\nu}_t]=\vec{0},\\
\mathbb{E}[\tilde{\vec{\nu}}_t\tilde{\vec{\nu}}_t^\top]&=\mathbf{L}^{-1}\mathbf{S}_t\mathbf{L}^{-\top}=\mathbf{L}^{-1}(\mathbf{L}\mathbf{L}^\top)\mathbf{L}^{-\top}=\mathbf{I}_p,\\
\epsilon_\nu&=\vec{\nu}_t^\top(\mathbf{L}\mathbf{L}^\top)^{-1}\vec{\nu}_t=(\mathbf{L}^{-1}\vec{\nu}_t)^\top(\mathbf{L}^{-1}\vec{\nu}_t)\\
&=\|\tilde{\vec{\nu}}_t\|_2^2=\sum_{i=1}^p \tilde{\nu}_{t,i}^2.
\end{aligned}$$

A linear transform preserves Gaussianity, and covariance $\mathbf{I}_p$ means the $p$ whitened components are independent standard normals $\mathcal{N}(0,1)$, whose sum of squares follows $\chi_p^2$ by definition. As a quick 2-D diagonal check, for uncorrelated $\vec{\nu}=[4^\circ,\ 1^\circ/\mathrm{frame}]^\top$ and $\mathbf{S}=\operatorname{diag}(4,\ 0.25)$ (stds $2^\circ$ and $0.5^\circ/\mathrm{frame}$), whitening divides each entry by its std to give $[2,\ 2]^\top$, so $\epsilon_\nu=2^2+2^2=8$, falling outside the $95\%$ ellipse ($5.99$) yet inside the $99\%$ ellipse ($9.21$) of Fig. 155(b). For $p=1$, $\epsilon_\nu\le 9$ matches a $3\sigma$ interval with $\approx 0.27\%$ false-rejection rate (for NIS/NEES consistency tests, see Bar-Shalom, Li & Kirubarajan, 2001).

Keep four caveats in mind when using Eq. (9-11) in practice:

1. Passing the gate does not imply a "$99.7\%$ posterior probability that this peak came from the target";
2. Rejecting out-of-gate samples truncates the surviving innovation distribution, invalidating untruncated $\chi_p^2$ goodness-of-fit tests;
3. Circular Gaussianity holds only locally for narrow angular errors (see Exercise [E09-05](#e09-05) for $\pm 180^\circ$ wrapping);
4. NIS is dimensionless: converting degrees to radians (scale $a=\pi/180$) requires scaling $\mathbf{P},\mathbf{Q},\mathbf{R}$ by $a^2$ simultaneously, lest $\epsilon_\nu$ shrink artificially by $\approx 3.05\times 10^{-4}$ and break gating.

Beyond single-frame outliers, heavily overlapping STFT windows (such as $75\%$ overlap) correlate consecutive measurement errors across time. Updating blindly under a white-noise independence assumption creates severe nominal overconfidence and degrades true mean-square error.

Consider a minimal analytical contrast: static scalar prior $x\sim\mathcal{N}(0,1)$ receives two unit readings $z_1=1, z_2=1$ whose noises have correlation $\rho$ ($|\rho|<1$). Splitting them into two separate scalar updates leaves no entry for cross-frame correlation $\rho$; stacking both readings into one 2-D measurement vector $\vec{z}=[1,\ 1]^\top=\begin{bmatrix}1\\1\end{bmatrix}x+\vec{w}$ (giving a $2\times 1$ matrix $\mathbf{H}=[1,\ 1]^\top$) lets the $2\times 2$ noise covariance $\mathbf{R}=\begin{bmatrix}1&\rho\\\rho&1\end{bmatrix}$ feed correlation faithfully into the Kalman gain. Because prior variance $P^-=1$ enters both readings, the joint innovation covariance is $\mathbf{S}=\mathbf{H}P^-\mathbf{H}^\top+\mathbf{R}=\begin{bmatrix}2&1+\rho\\1+\rho&2\end{bmatrix}$.

Computing the $2\times 2$ determinant $\det(\mathbf{S})=4-(1+\rho)^2=(1-\rho)(3+\rho)$, inverting, and multiplying row vector $\mathbf{H}^\top=[1,\ 1]$ from the left shows explicitly how factor $1-\rho$ cancels:

$$\begin{aligned}
\mathbf{S}^{-1}&=\frac{1}{(1-\rho)(3+\rho)}
\begin{bmatrix}2&-(1+\rho)\\-(1+\rho)&2\end{bmatrix},\\
\mathbf{H}^\top\mathbf{S}^{-1}&=\frac{[1,\ 1]}{(1-\rho)(3+\rho)}
\begin{bmatrix}2&-(1+\rho)\\-(1+\rho)&2\end{bmatrix}
=\frac{[2-(1+\rho),\ -(1+\rho)+2]}{(1-\rho)(3+\rho)}
=\frac{[1-\rho,\ 1-\rho]}{(1-\rho)(3+\rho)},\\
\mathbf{K}&=P^-\mathbf{H}^\top\mathbf{S}^{-1}
=\frac{[1,\ 1]}{3+\rho}.
\end{aligned}$$

Substituting into $m^+=\mathbf{K}\vec{z}$ and $P^+=P^--\mathbf{K}\mathbf{H}P^-$ yields the exact posterior:

$$\begin{aligned}
\mathbf{K}&=\frac{[1,\ 1]}{3+\rho},\\
m^+&=\frac{2}{3+\rho},\\
P^+&=1-\mathbf{K}\mathbf{H}=\frac{1+\rho}{3+\rho}.
\end{aligned}\tag{9-12}$$

Now compare a naive filter that ignores correlation ($\rho=0$), fixing suboptimal gain $\mathbf{K}_{\mathrm{naive}}=[1/3,\ 1/3]$ and reporting a flat nominal variance of $1/3$. Substituting $\mathbf{K}_{\mathrm{naive}}$ and the true covariance $\mathbf{R}$ into Joseph Eq. (9-9) reveals the naive estimator's **true mean-square error**:

$$\begin{aligned}
\mathrm{MSE}_{\mathrm{naive}}
&=\bigl(1-\mathbf{K}_{\mathrm{naive}}\mathbf{H}\bigr)^2 P^-
+\mathbf{K}_{\mathrm{naive}}\mathbf{R}\mathbf{K}_{\mathrm{naive}}^\top\\
&=\left(\frac{1}{3}\right)^2\cdot 1
+\frac{1+1+2\rho}{9}
=\frac{3+2\rho}{9}.
\end{aligned}$$

At $\rho=0.9$, the exact optimal posterior variance is $19/39\approx 0.487$; the naive filter claims an overconfident $1/3\approx 0.333$, while its actual MSE climbs to $(3+1.8)/9=8/15\approx 0.533$, worse than optimal. As $\rho\to 1$, exact variance approaches the single-measurement limit $1/2$, whereas naive MSE worsens to $5/9\approx 0.556$—poorer than using just one observation.

Figure 56 unites the bearings-only scale ambiguity of §9.1 Eq. (9-1) with the correlated-measurement information limit of Eq. (9-12) (see Exercise [E09-17](#e09-17)):

![Figure 56: Information limits of correlated measurements and bearings-only scale ambiguity](../figures_en/fig56_tracking_information.png)

Reading the three panels of Fig. 56 highlights both information boundaries side by side:

- **Top-left panel (a)** plots constant-velocity trajectory $\vec{p}(t)=(1+t,2)$ and doubled trajectory $2\vec{p}(t)=(2+2t,4)$ in planar $(x,y)$ meters, showing rays from the stationary origin piercing matching time points at $t=0,1,2\ \mathrm{s}$;
- **Top-right panel (b)** shows identical instantaneous azimuth curves across all time, confirming that a single stationary bearings-only array cannot separate range from speed scale;
- **Bottom wide panel (c)** plots posterior variance and true MSE versus noise correlation $\rho\in[0,1)$: the solid blue curve $P^+=(1+\rho)/(3+\rho)$ degrades smoothly from $1/3$ toward the single-measurement limit $1/2$; the dashed red line stays flat at the misreported nominal variance $1/3$; and the dash-dotted orange curve shows the naive estimator's true MSE $(3+2\rho)/9$ climbing linearly from $1/3$ up to $5/9\approx 0.56$ as $\rho\to 1$, far above its nominal claim.

#### Fixed-Gain Filters and Selecting Single-Target Trackers

With the linear Kalman recursion in hand, let us compare six single-target acoustic tracking families side by side.

Among them, $\alpha$-$\beta$ and $\alpha$-$\beta$-$\gamma$ filters replace time-varying gain Eq. (9-5) with fixed offline constants to skip online covariance recursions. When hop rate, kinematics, and noise variances remain stationary and the constants match the steady-state algebraic Riccati solution, they equal steady-state KF; whenever frame rate jitters or SNR swings, fixed gains cannot rebalance weights (see [Ekstrand, 2012, §9.1](https://doi.org/10.1155/2012/870890) and [Kosuge & Ito, 2002](https://doi.org/10.9746/sicetr1965.38.361)).

| Method | Principle | Strengths | Limitations | Best Suited For |
|---|---|---|---|---|
| Moving Average / Median / Histogram Mode | Average is linear smoothing; median/mode are nonlinear summaries | Simple, no covariance recursion | Implicit local stationarity; high lag, poor on maneuvers, blurs multiple sources | Slow single targets with dense observations (baseline) |
| $\alpha$-$\beta$ / $\alpha$-$\beta$-$\gamma$ | Updates position, velocity (and acceleration) predictions with fixed gains | No online Riccati covariance recursion | Heuristic gains may be suboptimal; cannot adapt when noise statistics shift | Resource-constrained single-target tracking at steady frame rate |
| **Kalman Filter (KF)** | Linear-Gaussian Bayesian recursion (predict + innovation-weighted update) | Achieves MMSE/LMMSE when linear-Gaussian model holds | Dense cost $\approx O(d^3+p^3)$; scalar DOA is tiny, yet sensitive to outliers and requires $\mathbf{Q}/\mathbf{R}$ tuning | Clean or gated DOA observations under near-linear kinematics |
| EKF / UKF | First-order linearization / unscented transform for nonlinearities | Handles nonlinear Cartesian-to-angle mappings | EKF sensitive to linearization error; standard symmetric/scaled UKF propagates $2L+1$ Sigma points | Position-level tracking across distributed subarrays |
| Interacting Multiple Model (IMM) | Mixes initial states via Markov transition probabilities, predicts/updates per mode, reweights by innovation likelihood | Smoothly switches across preset motion regimes | Compute scales with mode count; unmodeled maneuvers still mismatch; requires transition tuning | Start–stop–walk maneuvering speaker scenarios |
| **Particle Filter (PF) / SIR** | Weighted particle ensemble approximating posterior; predict, weight, resample on demand | Represents nonlinear, non-Gaussian, multimodal posteriors | Outlier robustness hinges on likelihood + clutter model; subject to weight degeneracy and sample impoverishment | Multimodal reverberant observations or strongly nonlinear dynamics |

Selection progresses along two axes: **kinematic complexity**—a two-state constant-velocity KF handles gentle motion in barely a dozen scalar MACs per frame, upgrading to IMM for frequent start–stop walking—and **measurement geometry and tails**—linear far-field azimuth uses KF, multi-subarray Cartesian fusion uses EKF/UKF, and heavily reverberant rooms spawning simultaneous direct and mirror-image peaks benefit from circular particle filters with clutter-mixture likelihoods.

<a name="sec-9-2-3"></a>

#### 9.2.3 Motion-Model Switching and Nonlinear Measurements

Beginners often conflate two orthogonal design axes: constant-velocity, damped-velocity, and IMM answer "what temporal kinematics does the source follow?", whereas EKF, UKF, and particle filters answer "how are distributions or moments propagated through nonlinear mappings?" The two combine freely—for example, each kinematic mode inside a distributed-array IMM can run its own EKF or UKF.

#### Nonuniform Time Steps and Continuous-Time Process Noise [★★ Advanced]

**Step 1: Continuous White-Acceleration Integral Over Variable Steps.** Worked Example 9-1 hid frame duration inside "per-frame" units; real embedded pipelines experience variable intervals $h>0$ ($\mathrm{s}$) from dropped frames, VAD gating, or asynchronous sensors. Working in seconds with $\vec{s}=[\theta,\dot{\theta}]^\top$ ($\mathrm{deg}$, $\mathrm{deg/s}$) driven by continuous white angular acceleration of PSD $q$, an infinitesimal acceleration impulse occurring with remaining time $u\in[0,h]$ changes end-of-step velocity by $1$ unit and angle by $u$ units, giving outer-product kernel $\begin{bmatrix}u\\1\end{bmatrix}[u,\ 1]=\begin{bmatrix}u^2&u\\u&1\end{bmatrix}$. Integrating entrywise over $[0,h]$ ($\int_0^h u^2\mathrm{d}u=h^3/3$, $\int_0^h u\,\mathrm{d}u=h^2/2$, $\int_0^h 1\,\mathrm{d}u=h$; see Exercise [E09-04](#e09-04)) yields:

$$\mathbf{F}(h)=\begin{bmatrix}1&h\\0&1\end{bmatrix},\qquad
\mathbf{Q}(h)=q\begin{bmatrix}h^3/3&h^2/2\\h^2/2&h\end{bmatrix}.\tag{9-13}$$

With angle in $\mathrm{deg}$, $q$ has units $\mathrm{deg}^2/\mathrm{s}^3$, placing matrix entries in $\mathrm{deg}^2$, $\mathrm{deg}^2/\mathrm{s}$, and $\mathrm{deg}^2/\mathrm{s}^2$. Checking $\mathbf{Q}(2h)=\mathbf{F}(h)\mathbf{Q}(h)\mathbf{F}(h)^\top+\mathbf{Q}(h)$ confirms that two steps of $h$ match one step of $2h$ identically; mistakenly writing $2\mathbf{Q}(h)$ drops three-quarters of angle variance. Whenever code changes hop size, recompute $\mathbf{Q}(h)$ via Eq. (9-13).

**Step 2: Damped-Velocity Motion for Indoor Speech (Langevin / OU).** Constant-velocity models let nonzero velocity inertia drift the beam out of the room during pauses. To fix this, [Ward, Lehmann & Williamson (2003, *IEEE TSAP*)](https://doi.org/10.1109/TSA.2003.818112) introduced a first-order **Langevin (Ornstein–Uhlenbeck, OU) damped-velocity process** with damping rate $\beta>0$ ($\mathrm{s}^{-1}$), steady-state velocity std $\bar{v}$, $a=e^{-\beta h}$, and $b=\bar{v}\sqrt{1-a^2}$:

$$\dot{\theta}_t=a\,\dot{\theta}_{t-1}+b\,u_t\quad(u_t\sim\mathcal{N}(0,1)),\qquad
\theta_t=\theta_{t-1}+h\,\dot{\theta}_{t-1}.\tag{9-14}$$

Why choose $b=\bar{v}\sqrt{1-a^2}$? Taking variances on both sides when $u_t$ is independent of $\dot{\theta}_{t-1}$ and $\operatorname{Var}(\dot{\theta}_{t-1})=\bar{v}^2$ gives $\operatorname{Var}(\dot{\theta}_t)=a^2\bar{v}^2+b^2=a^2\bar{v}^2+(1-a^2)\bar{v}^2=\bar{v}^2$: the injected noise restores the exact fraction $(1-a^2)\bar{v}^2$ damped out each step, holding steady-state velocity variance constant at $\bar{v}^2$.

**Step 3: Exact Discretization of the Continuous-Time OU Process.** When step $h$ varies and exact semigroup consistency between two steps of $h$ and one step of $2h$ is needed, integrate the continuous-time OU stochastic differential equation directly. **On a first pass, you only need the closed-form discrete matrices $\mathbf{F}_{\mathrm{OU}}(h)$ and $\mathbf{Q}_{\mathrm{OU}}(h)$ below; feel free to skip the stochastic-integral derivation.**

Physically, velocity undergoes viscous damping $-\beta\dot{\theta}$ plus white agitation $\sqrt{2\beta}\bar{v}\,\mathrm{d}W_t$, while angle integrates velocity:

- **Integrating factor**: Multiply $\mathrm{d}\dot{\theta}+\beta\dot{\theta}\,\mathrm{d}t=\sqrt{2\beta}\bar{v}\,\mathrm{d}W_t$ by $e^{\beta t}$, integrate over $[0,h]$, and multiply by $e^{-\beta h}$ to get $\dot{\theta}(h)=e^{-\beta h}\dot{\theta}(0)+\sqrt{2\beta}\bar{v}\int_0^h e^{-\beta(h-s)}\,\mathrm{d}W_s$.
- **Swapping integrals**: Integrate $\theta(h)=\theta(0)+\int_0^h\dot{\theta}(\tau)\,\mathrm{d}\tau$ over $\tau\in[s,h]$ first to get $\theta(h)=\theta(0)+\frac{1-e^{-\beta h}}{\beta}\dot{\theta}(0)+\sqrt{2\beta}\bar{v}\int_0^h\frac{1-e^{-\beta(h-s)}}{\beta}\,\mathrm{d}W_s$.
- **Itô isometry**: Letting $u=h-s$ and $a=e^{-\beta h}$, evaluate $\mathbb{E}[\int_0^h f\,\mathrm{d}W\int_0^h g\,\mathrm{d}W]=\int_0^h fg\,\mathrm{d}u$ to obtain:

$$\mathbf{F}_{\mathrm{OU}}(h)=\begin{bmatrix}1&(1-a)/\beta\\0&a\end{bmatrix},\qquad
\mathbf{Q}_{\mathrm{OU}}(h)=\bar{v}^2\begin{bmatrix}\dfrac{2\beta h-3+4a-a^2}{\beta^2}&\dfrac{(1-a)^2}{\beta}\\\dfrac{(1-a)^2}{\beta}&1-a^2\end{bmatrix}.$$

When $x=\beta h<10^{-2}$ in double precision, evaluate the top-left numerator via its Taylor series $\frac{2}{3}x^3-\frac{1}{2}x^4$ to avoid cancellation. Holding $q=2\beta\bar{v}^2$ fixed as $\beta\to 0$ recovers Eq. (9-13) identically, while holding $\bar{v}$ fixed yields noiseless constant velocity. For any $\beta>0$, coasted velocity decays as $e^{-\beta t}$ and steady-state variance stays capped at $\bar{v}^2$.

**Step 4: Comparing Four Single-Motion Models and the Singer Transition.** The table compares four indoor and robotic motion models:

| Motion Model | State Vector | Core Dynamical Mechanism | Typical Scenarios and Boundaries |
|---|---|---|---|
| Constant Velocity (CV) | $[\theta,\dot{\theta}]^\top$ or $[x,y,\dot{x},\dot{y}]^\top$ | Undamped random walk on velocity, Eq. (9-13) | Brief smooth motion; prone to velocity drift across long silences |
| **Langevin Damped Velocity** | $[\theta,\dot{\theta}]^\top$ or position–velocity | Velocity damps toward zero as $e^{-\beta h}$, Eq. (9-14) | Start–stop speakers in meeting rooms and homes (default single model for indoor acoustics) |
| Singer Correlated Acceleration (Singer, 1970) | $[x,\dot{x},\ddot{x}]^\top$ (per axis) | First-order Markov damped acceleration $\ddot{x}_t=e^{-\alpha_{\mathrm{s}}h}\ddot{x}_{t-1}+w_{a,t}$ | Frequent acceleration/deceleration maneuvers, bridging CV and constant acceleration (CA) |
| Constant Turn Rate (CTR) | $[x,y,v_x,v_y,\omega]^\top$ | Velocity vector rotates along a circular arc at angular rate $\omega$ (nonlinear transition) | Walking around a conference table or turning vehicles/robots; requires EKF/UKF |

In the Singer model ([Singer, 1970, *IEEE TAES* AES-6(4):473–483](https://doi.org/10.1109/TAES.1970.310128)), the per-axis $3\times 3$ transition matrix approaches CA as $\alpha_{\mathrm{s}}\to 0$ and reverts to CV as $\alpha_{\mathrm{s}}\to\infty$:

$$\mathbf{F}_{\mathrm{Singer}}(h)=\begin{bmatrix}1&h&(e^{-\alpha_{\mathrm{s}}h}+\alpha_{\mathrm{s}}h-1)/\alpha_{\mathrm{s}}^2\\0&1&(1-e^{-\alpha_{\mathrm{s}}h})/\alpha_{\mathrm{s}}\\0&0&e^{-\alpha_{\mathrm{s}}h}\end{bmatrix}.$$

#### EKF: Differentiating Under Our Azimuth Convention [★★ Advanced]

**Step 1: Local Tangent Linearization and Our Azimuth Jacobian.** Mapping planar coordinates $[x,y,\dot{x},\dot{y}]^\top$ to azimuth $\theta=\operatorname{atan2}(x-x_0,y-y_0)$ bends rectangular grids into polar fans. The EKF replaces $z_t=h(\vec{s}_t)+w_t$ with a first-order tangent plane at $\hat{\vec{s}}_t^-$: $h(\vec{s}_t)\approx h(\hat{\vec{s}}_t^-)+\mathbf{H}_t(\vec{s}_t-\hat{\vec{s}}_t^-)$ where $\mathbf{H}_t=\partial h/\partial\vec{s}^\top\big|_{\hat{\vec{s}}_t^-}$, then applies Eqs. (9-5) and (9-9) for $S_t$, $\mathbf{K}_t$, and $\mathbf{P}_t$.

Setting $a=x-x_0$, $b=y-y_0$, and $r^2=a^2+b^2>0$ under our clockwise-from-$+y$ convention gives polar coordinates $a=r\sin\theta$ and $b=r\cos\theta$. Taking total differentials yields $\mathrm{d}a=\sin\theta\,\mathrm{d}r+r\cos\theta\,\mathrm{d}\theta$ and $\mathrm{d}b=\cos\theta\,\mathrm{d}r-r\sin\theta\,\mathrm{d}\theta$; multiplying by $\cos\theta$ and $-\sin\theta$ and adding eliminates $\mathrm{d}r$ without ever dividing by $b$, so the formula stays smooth across $b=0$ ($r>0$):

$$\begin{aligned}
\cos\theta\,\mathrm{d}a-\sin\theta\,\mathrm{d}b&=r(\cos^2\theta+\sin^2\theta)\,\mathrm{d}\theta=r\,\mathrm{d}\theta,\\
\mathrm{d}\theta&=\frac{\cos\theta}{r}\,\mathrm{d}a-\frac{\sin\theta}{r}\,\mathrm{d}b=\frac{b}{r^2}\,\mathrm{d}x-\frac{a}{r^2}\,\mathrm{d}y.
\end{aligned}$$

Reading off $\partial h/\partial x=+b/r^2$ and $\partial h/\partial y=-a/r^2$ (with zero velocity partials) and evaluating at $\hat{\vec{s}}_t^-$ gives the $1\times 4$ Jacobian and wrapped innovation:

$$\mathbf{H}_t=\nabla_{\vec{s}}h(\hat{\vec{s}}_t^-)=\begin{bmatrix}b/r^2&-a/r^2&0&0\end{bmatrix},\qquad
\nu_t=\operatorname{wrap}_{\pi}\!\bigl(z_t-h(\hat{\vec{s}}_t^-)\bigr).\tag{9-15}$$

Units and sign check: the first two entries carry $\mathrm{rad/m}$ and oppose standard polar $\operatorname{atan2}(y-y_0,x-x_0)$. At $(a,b)=(1,2)\ \mathrm{m}$ ($r^2=5\ \mathrm{m}^2$), stepping right increases clockwise azimuth ($\partial h/\partial x=+0.4\ \mathrm{rad/m}$) while stepping forward pulls azimuth toward $0^\circ$ ($\partial h/\partial y=-0.2\ \mathrm{rad/m}$; see Exercise [E09-10](#e09-10)).

**Step 2: Polar Curvature Bias and Three Implementation Safeguards.** In reverse, fixing range at $r_0$ with $\delta\theta\sim\mathcal{N}(0,\sigma_\theta^2)$ yields $y=r_0\cos\delta\theta$ and $\mathbb{E}[y]\approx r_0(1-\sigma_\theta^2/2)<r_0$. For the exact mean, Euler's identity $\cos\delta\theta=\operatorname{Re}(e^{\mathrm{j}\delta\theta})$ and the zero-mean Gaussian characteristic function $\mathbb{E}[e^{\mathrm{j}t\delta\theta}]=e^{-t^2\sigma_\theta^2/2}$ at $t=1$ (equivalently summing the even Gaussian moments of the cosine Taylor series) yield $\mathbb{E}[\cos\delta\theta]=e^{-\sigma_\theta^2/2}$. First-order EKF drops $-\frac{1}{2}r_0\delta\theta^2$ and leaves the mean on the tangent at $r_0$, whereas the real probability cloud bends inward into a banana shape (Fig. 125(a)). At $r_0=2\ \mathrm{m}$ and $\sigma_\theta=0.4\ \mathrm{rad}$ ($\approx 22.9^\circ$), EKF predicts $2.00\ \mathrm{m}$, second-order expansion gives $1.84\ \mathrm{m}$, and exact $\mathbb{E}[y]=r_0 e^{-\sigma_\theta^2/2}=2e^{-0.08}\approx 1.846\ \mathrm{m}$—a $0.15\ \mathrm{m}$ EKF overestimate.

When coding Eq. (9-15), keep three checks: multiply $\mathbf{H}_t$ by $180/\pi$ if measurements are in degrees; compute innovation $\nu_t$ from exact $h(\hat{\vec{s}}_t^-)$ rather than $\mathbf{H}_t\hat{\vec{s}}_t^-$; and remember $\|\mathbf{H}_t\|=1/r\to\infty$ as $r\to 0$.

#### UKF: Propagating Sigma Points and Nonlinear Moments [★★ Advanced]

**Step 1: 1-D Third-Order Expansion—Why Zero Derivatives Gain an Order.** The Unscented Transform (UT) represents the prior with symmetric Sigma points offset by columns of a covariance square root (Cholesky factor $\mathbf{P}=\mathbf{L}\mathbf{L}^\top$, [Chapter 0, §0.3](00_math-foundations.md#sec-0-3)), maps each point through $h$, and combines moments by weighted sum (Fig. 125(a)).

For 1-D $x\sim\mathcal{N}(\mu,\sigma^2)$ and $y=g(x)=a+b(x-\mu)+c(x-\mu)^2+d(x-\mu)^3+\cdots$, Gaussian moments yield exact $\mathbb{E}[y]=a+c\sigma^2+O(\sigma^4)$ and $\operatorname{Var}(y)=b^2\sigma^2+2c^2\sigma^4+6bd\sigma^4+O(\sigma^6)$. Setting $\lambda=\alpha^2(1+\kappa)-1$, $s=\sqrt{1+\lambda}>0$, points $\chi_0=\mu,\chi_{\pm}=\mu\pm s\sigma$, mean weights $W_0^{(m)}=\lambda/(1+\lambda),W_{\pm}^{(m)}=1/[2(1+\lambda)]$, and $W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta$, odd powers cancel symmetrically and $s^2=1+\lambda$ cancels the denominator to give $\bar{y}_{\mathrm{UT}}=a+c\sigma^2+O(\sigma^4)$. Writing the three deviations around $\bar{y}_{\mathrm{UT}}$ as $\delta y_0=-c\sigma^2+O(\sigma^4)$ and $\delta y_{\pm}=\pm bs\sigma+c(s^2-1)\sigma^2\pm ds^3\sigma^3+O(\sigma^4)$ (with $s^2-1=\lambda$) and expanding $S_y=W_0^{(c)}\delta y_0^2+W_+^{(c)}\delta y_+^2+W_-^{(c)}\delta y_-^2$ to order $\sigma^4$:

$$\begin{aligned}
W_0^{(c)}\delta y_0^2&=\left(\frac{\lambda}{1+\lambda}+1-\alpha^2+\beta\right)c^2\sigma^4+O(\sigma^6),\\
W_+^{(c)}\delta y_+^2+W_-^{(c)}\delta y_-^2&=\frac{1}{1+\lambda}\Bigl[b^2(1+\lambda)\sigma^2+c^2\lambda^2\sigma^4+2bd(1+\lambda)^2\sigma^4\Bigr]+O(\sigma^6),\\
S_y&=b^2\sigma^2+\Bigl(\frac{\lambda+\lambda^2}{1+\lambda}+1-\alpha^2+\beta\Bigr)c^2\sigma^4+2bd(1+\lambda)\sigma^4+O(\sigma^6).
\end{aligned}$$

The fractional $\lambda$ terms combine into $(\lambda+\lambda^2)/(1+\lambda)=\lambda$, giving total $c^2\sigma^4$ coefficient $1+\lambda-\alpha^2+\beta$. Unlike first-order EKF ($\bar{y}=a, S_y=b^2\sigma^2$), UKF captures curvature without derivatives, and at $\kappa=0$ ($1+\lambda=\alpha^2$) with $\beta=2$ the coefficient equals $2$, matching the exact Gaussian variance $2c^2\sigma^4$ of any quadratic function—explaining why $\beta=2$ is standard for Gaussian priors.

**Step 2: Multivariate $2L+1$ Sigma Points and Moment Propagation.** For an $L$-dimensional prior $(\vec{m},\mathbf{P})$, set $\lambda=\alpha^2(L+\kappa)-L$ ($L+\lambda>0$), factor $\mathbf{A}\mathbf{A}^\top=(L+\lambda)\mathbf{P}$, and take columns $\vec{A}_i$ ($i=1,\ldots,L$; non-central weights $i=1,\ldots,2L$):

$$\begin{aligned}
\vec{\chi}_0&=\vec{m},\qquad \vec{\chi}_i=\vec{m}+\vec{A}_i,\qquad \vec{\chi}_{i+L}=\vec{m}-\vec{A}_i,\\
W_0^{(m)}&=\frac{\lambda}{L+\lambda},\qquad W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta,\\
W_i^{(m)}&=W_i^{(c)}=\frac{1}{2(L+\lambda)}.
\end{aligned}\tag{9-16}$$

Weights sum to $1$ and symmetric offsets cancel to recover $\vec{m}$; because the matrix product equals the sum of column outer products $\mathbf{A}\mathbf{A}^\top=\sum_{i=1}^L\vec{A}_i\vec{A}_i^\top=(L+\lambda)\mathbf{P}$, summing the weighted outer products of all $2L$ offset points gives $\sum_{i=1}^L\frac{2}{2(L+\lambda)}\vec{A}_i\vec{A}_i^\top=\frac{1}{L+\lambda}\mathbf{A}\mathbf{A}^\top=\mathbf{P}$, recovering $\mathbf{P}$ identically. Passing each point through $h$ gives $\vec{y}_i=h(\vec{\chi}_i)$; with $\delta\vec{y}_i=\vec{y}_i-\bar{\vec{y}}$ and $\delta\vec{s}_i=\vec{\chi}_i-\vec{m}$, Euclidean transformed moments are:

$$\bar{\vec{y}}=\sum_{i=0}^{2L} W_i^{(m)}\vec{y}_i,\qquad
\mathbf{S}_y=\sum_{i=0}^{2L} W_i^{(c)}\delta\vec{y}_i\delta\vec{y}_i^\top,\qquad
\mathbf{P}_{sy}=\sum_{i=0}^{2L} W_i^{(c)}\delta\vec{s}_i\delta\vec{y}_i^\top.\tag{9-17}$$

Setting $\mathbf{S}=\mathbf{S}_y+\mathbf{R}$ and $\mathbf{K}=\mathbf{P}_{sy}\mathbf{S}^{-1}$ gives $\vec{m}^+=\vec{m}+\mathbf{K}(\vec{z}-\bar{\vec{y}})$ and $\mathbf{P}^+=\mathbf{P}-\mathbf{K}\mathbf{S}\mathbf{K}^\top$. Both updates connect directly to linear Eqs. (9-5) and (9-7): in a linear model $\mathbf{P}^-\mathbf{H}^\top$ is precisely the state–measurement cross-covariance $\mathbf{P}_{sy}$, so $\mathbf{K}=\mathbf{P}_{sy}\mathbf{S}^{-1}$ requires no explicit Jacobian $\mathbf{H}$; substituting $\mathbf{H}\mathbf{P}^-=\mathbf{P}_{sy}^\top=(\mathbf{K}\mathbf{S})^\top=\mathbf{S}\mathbf{K}^\top$ into Eq. (9-7) ($\mathbf{P}^+=\mathbf{P}^--\mathbf{K}\mathbf{H}\mathbf{P}^-$) yields the $\mathbf{H}$-free update $\mathbf{P}^+=\mathbf{P}-\mathbf{K}\mathbf{S}\mathbf{K}^\top$. On $y=2\cos\theta$ ($\theta\sim\mathcal{N}(0,0.4^2)$, $\alpha=1,\kappa=0,\beta=2$), three points $0,\pm 0.4\ \mathrm{rad}$ yield $\bar y_{\mathrm{UT}}=2\cos(0.4)\approx 1.8421\ \mathrm{m}$ versus exact $1.8462\ \mathrm{m}$, shrinking error from $0.154\ \mathrm{m}$ to $0.0041\ \mathrm{m}$.

**Step 3: Negative Central Weights, 1-D Positive-Variance Check, and SR-UKF.** When $\lambda<0$, $W_0^{(m)}$ or $W_0^{(c)}$ turns negative, raising a natural fear of negative variance. Test $L=1, \alpha=0.5, \kappa=0, \beta=2$: $\lambda=-0.75$ gives $W_0^{(m)}=-3$, $W_0^{(c)}=-0.25<0$, and side weights $2$. Passing $x\sim\mathcal{N}(0,1)$ through $y=x^2$ places $\chi_0=0, \chi_{\pm}=\pm 0.5$ with outputs $y_0=0, y_{\pm}=0.25$, mean $\bar{y}=(-3)(0)+2(0.25)+2(0.25)=1.0$, and variance:

$$S_y=(-0.25)(0-1)^2+2(0.25-1)^2+2(0.25-1)^2=-0.25+1.125+1.125=2.0>0.$$

Although the center term is $-0.25$, the two positive side terms ($+2.25$) outweigh it and recover exact $\operatorname{Var}(x^2)=2$! More generally, letting $q=L/(L+\lambda)>0$, with $\vec{\mu}_+, \mathbf{C}_+$ the unweighted mean and covariance of the $2L$ side outputs and $\vec{\Delta}=\vec{y}_0-\vec{\mu}_+$, Eq. (9-17) rearranges to $\mathbf{S}_y=q\mathbf{C}_++q^2(\beta+\alpha^2\kappa/L)\vec{\Delta}\vec{\Delta}^\top$, which stays positive semidefinite in exact arithmetic whenever $\beta+\alpha^2\kappa/L\ge 0$.

Numerical danger stems instead from **tiny $\alpha$ causing floating-point cancellation** (for $L=4, \alpha=10^{-3}, \kappa=0, \beta=2$, $W_0^{(c)}\approx -999{,}996$), which can break positive definiteness and fail Cholesky. Prefer moderate $\alpha\in[0.1,1], \kappa\ge 0, \beta=2$ or use a **Square-Root UKF (SR-UKF)** that updates Cholesky factors directly with checked downdates ([van der Merwe & Wan, 2001](https://doi.org/10.1109/ICASSP.2001.940586)).

**Step 4: Local Unwrapping for Circular Azimuths.** Across $\pm 180^\circ$, arithmetic averaging puts $+179^\circ$ and $-179^\circ$ at $0^\circ$. Use unit-phasor mean Eq. (9-30) when all weights are nonnegative; when $W_0^{(m)}<0$ on one local arc, unwrap around $y_0=h(\vec{\chi}_0)$ via $\tilde{y}_i=y_0+\operatorname{wrap}_\pi(y_i-y_0)$ and wrap the weighted sum back to $\bar{y}$. Wrap point residuals $\delta y_i=\operatorname{wrap}_\pi(y_i-\bar{y})$, actual innovation $\operatorname{wrap}_\pi(z-\bar{y})$, and circular state residuals $\delta s_i=\operatorname{wrap}_\pi(\chi_i-m)$ alike—at $m=179^\circ$ with points $-179^\circ, 177^\circ$, wrapping both sides yields $+4\ \mathrm{deg}^2$ instead of $-356\ \mathrm{deg}^2$. See Exercise [E09-11](#e09-11) and [Julier & Uhlmann (2004)](https://doi.org/10.1109/JPROC.2003.823141).

#### IMM: Interacting Mixing Before Prediction and Update [★★ Advanced]

**Step 1: Spread-of-Means Covariance Law (Lemma 9-1).** Merging multiple Gaussian clouds into one ellipse must capture both internal spread and center separation. For two zero-variance point masses ($P_1=P_2=0$) of weight $0.5$ at $\pm 1^\circ$, average internal variance is $0$ yet true variance is $0.5(-1)^2+0.5(+1)^2=1\ \mathrm{deg}^2$.

Let index $I$ pick component $i$ with probability $w_i$ ($\sum_i w_i=1$) and conditional moments $(\vec{m}_i,\mathbf{P}_i)$. Writing $\bar{\vec{m}}=\sum_i w_i\vec{m}_i$, $\vec{\delta}_i=\vec{m}_i-\bar{\vec{m}}$, and $\vec{x}-\bar{\vec{m}}=(\vec{x}-\vec{m}_i)+\vec{\delta}_i$, cross-terms vanish since $\mathbb{E}[\vec{x}-\vec{m}_i\mid I=i]=\vec{0}$:

$$\begin{aligned}
\bar{\mathbf{P}}
&=\sum_i w_i\,\mathbb{E}\Bigl[\bigl((\vec{x}-\vec{m}_i)+\vec{\delta}_i\bigr)\bigl((\vec{x}-\vec{m}_i)+\vec{\delta}_i\bigr)^\top\Bigm| I=i\Bigr]\\
&=\sum_i w_i\bigl(\mathbf{P}_i+\vec{\delta}_i\vec{\delta}_i^\top\bigr).
\end{aligned}\tag{9-18}$$

This collapses to simple averaging when $\vec{\delta}_i=\vec{0}$, while placing mass in the valley if modes are far apart. We invoke Lemma 9-1 directly in **IMM mixing Eq. (9-19), IMM fusion Eq. (9-22), JPDA Eq. (9-32), and GM-PHD merging (§9.3.2)**.

**Step 2: Backward Mixing and Mode Probability Updates.** Indoor speakers alternate between standing and brisk walking. Running a static bank of isolated stationary and constant-velocity filters in parallel reacts sluggishly when a talker stands still for several seconds and suddenly walks off, because the moving filter has drifted or over-tightened on stationary data. The Interacting Multiple Model (IMM; [Blom & Bar-Shalom, 1988, *IEEE TAC* 33(8):780–783](https://doi.org/10.1109/9.1299)) works instead like a relay handoff before every frame: $M$ parallel modes linked by Markov transition matrix $T_{ij}=P(m_t=j\mid m_{t-1}=i)$ blend their starting states before prediction so the moving mode immediately launches from the stationary mode's sharp position estimate.

Before prediction, each target mode $j$ normalizes joint path weights $[\mu_i T_{ij}]$ **column-wise** by Bayes' rule to obtain backward mixing weights $\mu_{i|j}$:

$$\mu_{i|j}=P(m_{t-1}=i\mid m_t=j,\mathbf{Z}_{1:t-1})=\frac{P(m_{t-1}=i,m_t=j\mid\mathbf{Z}_{1:t-1})}{P(m_t=j\mid\mathbf{Z}_{1:t-1})}=\frac{\mu_i T_{ij}}{\sum_{l=1}^{M}\mu_l T_{lj}}=\frac{\mu_i T_{ij}}{c_j},$$

and invokes Lemma 9-1 to mix its initial state $(\hat{\vec{s}}_j^0,\mathbf{P}_j^0)$:

$$\begin{aligned}
c_j&=\sum_{i=1}^{M}\mu_i T_{ij},\qquad \mu_{i|j}=\frac{\mu_i T_{ij}}{c_j},\\
\hat{\vec{s}}_j^0&=\sum_{i=1}^{M}\mu_{i|j}\hat{\vec{s}}_i,\qquad
\vec{\delta}_{ij}=\hat{\vec{s}}_i-\hat{\vec{s}}_j^0,\qquad
\mathbf{P}_j^0=\sum_{i=1}^{M}\mu_{i|j}\bigl(\mathbf{P}_i+\vec{\delta}_{ij}\vec{\delta}_{ij}^\top\bigr).
\end{aligned}\tag{9-19}$$

Filter $j$ predicts and updates independently to yield $(\hat{\vec{s}}_j^+,\mathbf{P}_j^+)$ and predictive observation density $L_j=p(\vec{z}_t\mid m_t=j,\mathbf{Z}_{1:t-1})$, updating mode probabilities by Bayes' rule:

$$\mu_j^+=\frac{c_jL_j}{\sum_k c_kL_k}.\tag{9-20}$$

Two-mode check (1 static, 2 CV): with $\vec{\mu}=[0.8,0.2]$ and $T_{11}=0.9,T_{12}=0.1,T_{21}=0.2,T_{22}=0.8$, path weights $0.72,0.04,0.08,0.16$ sum column-wise to $c_1=0.76, c_2=0.24$, giving backward weights $(18/19,1/19)\approx(0.947,0.053)$ for Mode 1 and $(1/3,2/3)$ for Mode 2 (full rational arithmetic in Exercise [E09-09](#e09-09)). Keep $\mathbf{T}$ matched to hop duration, embed unequal state dimensions before mixing, and unwrap azimuths locally.

#### Mode Likelihood Normalization, Coasting Through Dropouts, and Bias Boundaries in IMM [★★ Advanced]

In Eq. (9-20), $L_j$ must be the **full normalized density including its prefactor**. To prevent floating-point underflow to zero when exponentiating small likelihoods, subtract the maximum log-weight $m=\max_k \ln a_k$ (keeping the largest exponential at $e^0=1$) in the log-sum-exp update:

$$\begin{aligned}
\ell_j&=\ln L_j=-\frac{1}{2}\ln(2\pi S_j)-\frac{\nu_j^2}{2S_j},\qquad \ln a_j=\ln c_j+\ell_j,\\
m&=\max_k \ln a_k,\qquad \mu_j^+=\exp\!\Bigl(\ln a_j-m-\ln\sum_k e^{\ln a_k-m}\Bigr).
\end{aligned}\tag{9-21}$$

The prefactor $-\frac{1}{2}\ln(2\pi S_j)$ penalizes overly wide high-variance modes so the tighter stationary mode reclaims weight at $\nu_j=0$. A second call to Lemma 9-1 then outputs the overall fused estimate:

$$\bar{\vec{s}}=\sum_{j=1}^{M}\mu_j^+\hat{\vec{s}}_j^+,\qquad
\vec{\delta}_j=\hat{\vec{s}}_j^+-\bar{\vec{s}},\qquad
\bar{\mathbf{P}}=\sum_{j=1}^{M}\mu_j^+\bigl(\mathbf{P}_j^++\vec{\delta}_j\vec{\delta}_j^\top\bigr).\tag{9-22}$$

During speech pauses, skip $L_j$, propagate $\vec{\mu}^+=\vec{\mu}\mathbf{T}$ alongside Eq. (9-19) mixing and prediction, and retain spread-of-means terms in Eq. (9-22) (Exercise [E09-18](#e09-18)). Note that mode weights judge relative fit only within the bank and cannot separate a fixed mounting bias from motion.

![Figure 125: EKF vs. UKF under polar nonlinear transformation and the four-stage IMM interacting-mixing loop](../figures_en/fig125_ekf_ukf_imm_tracking.png)

*Figure 125. (a) Independent range and angle perturbations about $(r,\theta)=(2\ \mathrm{m},0)$: first-order EKF linearization gives $\sigma_x=0.80\ \mathrm{m}$ and $\sigma_y=0.035\ \mathrm{m}$, with dashed-ellipse $1.5\sigma$ semiaxes $1.5\sigma_x=1.20\ \mathrm{m}$ and $1.5\sigma_y=0.0525\ \mathrm{m}$, while angular sigma points predict mean $y\approx 1.84\ \mathrm{m}$ near the analytic $1.85\ \mathrm{m}$. (b) The four-stage IMM loop.*

Figure 125 connects both threads of §9.2.3: **Panel (a)** contrasts the tangent-linearized EKF ellipse center against the analytic star and curved UKF centroid; **Panel (b)** links Eqs. (9-19)–(9-22) into a closed cycle of backward mixing, parallel filtering, full-density mode reweighting, and Lemma 9-1 fusion.

#### 3-D Directions: Known Pose, Tangent Planes, and Spherical Distributions [★★★ Specialized]

**Step 1: Pose Rotation and Tangent-Plane Projection.** For 3-D tracking on mobile devices or robots, state which coordinate frame hosts the unit look vector (unknown ego-pose enters Acoustic SLAM; [Evers & Naylor, 2018](https://doi.org/10.1109/TASLP.2018.2828321)). With azimuth $\theta$ clockwise from $+y$ toward $+x$, elevation $\phi_{\mathrm{el}}$ upward toward $+z$, and known rotation $\mathbf{R}_{\mathrm{WA}}\in\mathrm{SO}(3)$:

$$\vec{u}_{\mathrm{A}}=\begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta\\\cos\phi_{\mathrm{el}}\cos\theta\\\sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\vec{u}_{\mathrm{W}}=\mathbf{R}_{\mathrm{WA}}\vec{u}_{\mathrm{A}}.\tag{9-23}$$

Normalizing a nonzero 3-D vector $\vec{v}$ ($r=\|\vec{v}\|_2$) to $\vec{u}=\vec{v}/r$: differentiating $r^2=\vec{v}^\top\vec{v}$ gives $2r\,\mathrm{d}r=2\vec{v}^\top\mathrm{d}\vec{v}$, hence $\mathrm{d}r=(\vec{v}/r)^\top\mathrm{d}\vec{v}=\vec{u}^\top\mathrm{d}\vec{v}$. Substituting into the quotient rule $\mathrm{d}(\vec{v}/r)=(\mathrm{d}\vec{v}-\vec{u}\,\mathrm{d}r)/r=\frac{\mathbf{I}-\vec{u}\vec{u}^\top}{r}\mathrm{d}\vec{v}$ yields the orthogonal tangent-plane Jacobian ($\mathbf{J}\vec{u}=\vec{0}$ removes radial perturbations):

$$\mathrm{d}\vec{u}=\mathbf{J}\,\mathrm{d}\vec{v},\qquad
\mathbf{J}=\frac{\mathbf{I}-\vec{u}\vec{u}^\top}{r},\qquad
\mathbf{C}_u\approx\mathbf{J}\mathbf{C}_v\mathbf{J}^\top.\tag{9-24}$$

**Step 2: Polar Singularities and Conjugate vMF Updating.** Two spherical traps deserve care: at zenith/nadir ($\phi_{\mathrm{el}}=\pm 90^\circ$), $\vec{u}=[0,0,\pm 1]^\top$ stays smooth while $\theta$ becomes undefined; second, writing $\beta=\phi_{\mathrm{el}}$, the solid-angle area element ($\mathrm{sr}$) shrinks toward the poles as $\cos\beta$:

$$\mathrm{d}\Omega=\cos\beta\,\mathrm{d}\theta\,\mathrm{d}\beta.\tag{9-25}$$

Equal weights on equispaced lat–lon grids inflate polar density by $1/\cos 80^\circ\approx 5.76\times$ at $\phi_{\mathrm{el}}=80^\circ$. Defined on $\mathbb{S}^2$ solid-angle measure, the **von Mises–Fisher (vMF) distribution** avoids polar singularities (denoting mean direction $\vec{m}=\vec{\mu}_{\mathrm{vMF}}$ and concentration $k=\kappa_{\mathrm{vMF}}\ge 0$ to distinguish from $\mu_j$ and clutter $\kappa_t$):

$$f(\vec{u};\vec{m},k)=C(k)e^{k\vec{m}^\top\vec{u}},\qquad
C(k)=\frac{k}{4\pi\sinh k}\ (k>0),\qquad C(0)=\frac{1}{4\pi}.\tag{9-26}$$

Intuitively, for a small angle $\delta$ between $\vec{u}$ and $\vec{m}$, $\vec{m}^\top\vec{u}=\cos\delta\approx 1-\delta^2/2$ so $e^{k\vec{m}^\top\vec{u}}\propto e^{-k\delta^2/2}$: concentration $k$ acts as the spherical "precision" $1/\sigma^2$ (angular std $\approx 1/\sqrt{k}\ \mathrm{rad}$). Multiplying prior $\mathrm{vMF}(\vec{m}_0,k_0)$ by directional likelihood $\propto\exp(k_y\vec{y}^\top\vec{u})$ yields the closed-form conjugate posterior ($k_+>0$), generalizing 1-D precision-weighted averaging to the unit sphere:

$$\vec{\eta}^+=k_0\vec{m}_0+k_y\vec{y},\qquad
k_+=\|\vec{\eta}^+\|_2,\qquad \vec{m}_+=\vec{\eta}^+/k_+,\tag{9-27}$$

with Euclidean expectation $\mathbb{E}[\vec{u}]=A(k_+)\vec{m}_+$ and $A(k)=\coth k-1/k<1$ ([Traa & Smaragdis, 2014](https://www.mit.edu/~paris/pubs/traa-mlsp2014.pdf); Exercise [E09-20](#e09-20)).

<a name="sec-9-2-4"></a>

#### 9.2.4 Worked Example 9-2: Particle Weighting and Resampling

While Kalman filters represent posteriors as unimodal Gaussians (and IMM as finite Gaussian mixtures), a **Particle Filter (PF)** approximates the posterior directly with $N$ weighted samples $\{\vec{x}_t^{(i)},w_t^{(i)}\}_{i=1}^N$, naturally representing skewed, heavy-tailed, or multimodal shapes.

A common misconception is that switching to a particle filter automatically eliminates outlier sensitivity. If the likelihood stays a narrow pure Gaussian, a $40^\circ$ wall-reflection outlier still collapses near-true particle weights; real robustness comes from gating, heavy-tailed Student-$t$ likelihoods, or "Gaussian target + uniform clutter" mixture likelihoods.

The true trajectory posterior $p(\vec{x}_{0:t}\mid\vec{z}_{1:t})$ is often multimodal or non-standard, so we cannot draw samples from it directly. Importance sampling takes a simple workaround: draw $N$ particles from an easy-to-sample **proposal distribution** $q(\vec{x}_{0:t}\mid\vec{z}_{1:t})$, then invoke the identity $\int f(x)p(x)\,\mathrm{d}x=\int f(x)\frac{p(x)}{q(x)}q(x)\,\mathrm{d}x$ to multiply each particle by the correction ratio $p/q$—upweighting regions where true density exceeds the proposal and downweighting regions where it falls short—to approximate the posterior without bias.

Using the chain rule of conditional probability, factor the proposal sequentially across frames as $q(\vec{x}_{0:t}\mid\vec{z}_{1:t})=q(\vec{x}_t\mid\vec{x}_{0:t-1},\vec{z}_{1:t})\,q(\vec{x}_{0:t-1}\mid\vec{z}_{1:t-1})$. Combining conditional measurement independence with first-order Markov dynamics factors the trajectory posterior into the previous posterior times two new factors:

$$\begin{aligned}
p(\vec{x}_{0:t}\mid\vec{z}_{1:t})
&\propto p(\vec{z}_t\mid\vec{x}_t)\,
p(\vec{x}_t\mid\vec{x}_{t-1})\,
p(\vec{x}_{0:t-1}\mid\vec{z}_{1:t-1}).
\end{aligned}$$

Dividing by the sequential proposal and substituting previous weight $w_{t-1}^{(i)}\propto p(\vec{x}_{0:t-1}^{(i)}\mid\vec{z}_{1:t-1})/q(\vec{x}_{0:t-1}^{(i)}\mid\vec{z}_{1:t-1})$, whenever the current proposal depends only on $(\vec{x}_{t-1},\vec{z}_t)$ we obtain the **general Sequential Importance Sampling (SIS) weight recursion**:

$$\begin{aligned}
w_t^{(i)}&\propto w_{t-1}^{(i)}\,
\frac{p(\vec{z}_t\mid\vec{x}_t^{(i)})\,
p(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)})}
{q(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)},\vec{z}_t)}.
\end{aligned}$$

Reading every term: $w_{t-1}^{(i)}$ holds all historical evidence up to frame $t-1$; the numerator multiplies measurement likelihood $p(\vec{z}_t\mid\vec{x}_t^{(i)})$ by motion transition density $p(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)})$; and the denominator $q(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)},\vec{z}_t)$ is the actual sampling proposal density (matching the transition density's units so their ratio is dimensionless).

The standard **Sequential Importance Resampling (SIR / Bootstrap) filter** chooses the prior state transition itself as the proposal:

$$\begin{aligned}
q(\vec{x}_t\mid\vec{x}_{t-1},\vec{z}_t)
&=p(\vec{x}_t\mid\vec{x}_{t-1}).
\end{aligned}$$

Transition density in the numerator and proposal density in the denominator **cancel identically**. Writing measurement likelihood as $g(z_t\mid x_t^{(i)})$, unnormalized weights as $\tilde{w}_t^{(i)}$, and normalized weights as $w_t^{(i)}$ ($\sum_i w_t^{(i)}=1$), the update reduces to multiplying previous weights by the current likelihood:

$$\begin{aligned}
\tilde{w}_t^{(i)}&=w_{t-1}^{(i)}g(z_t\mid x_t^{(i)}),\\
w_t^{(i)}&=\frac{\tilde{w}_t^{(i)}}{\sum_j \tilde{w}_t^{(j)}}.
\end{aligned}\tag{9-28}$$

Whenever the previous frame skipped resampling, $w_{t-1}^{(i)}$ carries all accumulated past evidence and must be retained (see Exercise [E09-07](#e09-07) for what happens if old weights are discarded).

Check the general SIS correction ratio on two particles: start with uniform previous weights $w_{t-1}=[0.5,\ 0.5]$, motion transition probabilities $p(\vec{x}_t\mid\vec{x}_{t-1})=[0.8,\ 0.2]$, and equal likelihoods $p(\vec{z}_t\mid\vec{x}_t)=[0.5,\ 0.5]$. Sampling from a uniform proposal $q=[0.5,\ 0.5]$ to cover tails gives unnormalized SIS weights $[0.5\times 0.5\times 0.8/0.5,\ 0.5\times 0.5\times 0.2/0.5]=[0.4,\ 0.1]$, normalizing accurately to $[0.8,\ 0.2]$; dropping the $p/q$ factor would wrongly produce $[0.5,\ 0.5]$.

Failure boundary: because the Bootstrap proposal $q=p(\vec{x}_t\mid\vec{x}_{t-1})$ ignores the current observation $\vec{z}_t$ when drawing particles, a very sharp measurement likelihood paired with a wide motion prediction sends most particles into low-likelihood regions and triggers rapid weight degeneracy—requiring either more particles or a measurement-informed proposal.

Implementations maintain log-weights $\ln w_t^{(i)}$ normalized via log-sum-exp. A tiny weight may print as `0.0` in linear float due to underflow, yet remains inside the positive support so long as its log-weight is finite; only explicit zero priors or resampling elimination permanently remove support (see Exercise [E09-12](#e09-12)).

Let us trace weighting, effective sample size, mean estimation, and systematic resampling on $N=10$ particles.

**Inputs and model specification.** Suppose the previous frame resampled to equal weights ($w_{t-1}^{(i)}=1/10$), and kinematic propagation placed $10$ candidate azimuths ($\mathrm{deg}$, away from $\pm 180^\circ$) at:

$$\begin{aligned}
(x_1,\ldots,x_5)&=(25,27,28,30,30),\\
(x_6,\ldots,x_{10})&=(31,32,33,35,40).
\end{aligned}$$

The localizer outputs $\theta^{\mathrm{obs}}=31^\circ$ with Gaussian measurement std $\sigma=5^\circ$ ($\sigma^2=25\ \mathrm{deg}^2$).

**Steps 1–2: Likelihood Weighting and Normalization.** Common equal prior weights and Gaussian prefactor $(2\pi\sigma^2)^{-1/2}$ cancel upon normalization, leaving $\tilde{w}_i=\exp\!\bigl(-(x_i-31)^2/50\bigr)$. Dividing by $\sum_{i=1}^{10}\tilde{w}_i\approx 7.8359$ produces normalized weights $w_i$ and cumulative sums $C_i=\sum_{j=1}^i w_j$ for Step 5 (unrounded weights sum strictly to $1$):

| Particle $i$ | Angle $x_i$ ($\mathrm{deg}$) | $(x_i-31)^2$ | Unnormalized $\tilde{w}_i$ | Normalized $w_i$ | Cumulative $C_i$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 36 | 0.4868 | 0.0621 | 0.0621 |
| 2 | 27 | 16 | 0.7261 | 0.0927 | 0.1548 |
| 3 | 28 | 9 | 0.8353 | 0.1066 | 0.2614 |
| 4 | 30 | 1 | 0.9802 | 0.1251 | 0.3865 |
| 5 | 30 | 1 | 0.9802 | 0.1251 | 0.5116 |
| 6 | 31 | 0 | 1.0000 | 0.1276 | 0.6392 |
| 7 | 32 | 1 | 0.9802 | 0.1251 | 0.7643 |
| 8 | 33 | 4 | 0.9231 | 0.1178 | 0.8821 |
| 9 | 35 | 16 | 0.7261 | 0.0927 | 0.9747 |
| 10 | 40 | 81 | 0.1979 | 0.0253 | 1.0000 |

Particle $10$ at $40^\circ$ is a **far prior candidate** (not a measurement outlier) whose weight drops to $0.0253$.

**Step 3: Effective sample size $N_{\mathrm{eff}}$.** Multiplying likelihoods without resampling eventually collapses weights onto one or two particles (**weight degeneracy**). Effective Sample Size (ESS, $N_{\mathrm{eff}}$) tracks active diversity:

$$N_{\mathrm{eff}}=\frac{1}{\sum_i w_i^2}.\tag{9-29}$$

With $\sum_{i=1}^{10}w_i^2\approx 0.1101$, $N_{\mathrm{eff}}\approx 9.08$. A quick mental check explains the name: if exactly $k$ active particles split all weight evenly ($1/k$ each) while the remaining $N-k$ carry zero weight, then $\sum_i w_i^2=k(1/k)^2=1/k$ and Eq. (9-29) returns exactly $N_{\mathrm{eff}}=k$ (spanning from $1$ for one dominant particle to $N=10$ for uniform weights). Practical filters resample only when $N_{\mathrm{eff}}<N_{\mathrm{th}}$ (often $N/2$).

**Step 4: Extract posterior mean before resampling.** Weighted averaging inside the narrow $25^\circ$–$40^\circ$ sector yields $\hat{\theta}=\sum_{i=1}^{10}w_i x_i\approx 30.65^\circ$, pulling the prior mean $31.10^\circ$ toward $31^\circ$. Always extract point estimates **before** resampling, since resampling adds random duplication jitter and resets weights to $1/N$.

**Step 5: Systematic Resampling via an "equispaced comb."** Although $N_{\mathrm{eff}}\approx 9.08>5$ would normally skip resampling, we run one pass to trace index selection. Partition $[0,1)$ into $[C_{i-1},C_i)$ ($C_0=0$), draw **one** offset $u_0\sim\mathcal{U}[0,1/N)$, and place comb teeth at $u_k=u_0+(k-1)/N$ ($k=1,\ldots,N$) to pick each ancestor $i$ satisfying $C_{i-1}\le u_k<C_i$, resetting all weights to $1/N$.

Drawing $u_0=0.0637$ places teeth at $0.0637,0.1637,\ldots,0.9637$, producing equal-weight particles $(27,28,30,30,30,31,32,32,33,35)$ while dropping $25^\circ$ and $40^\circ$. Highest-weight particle $31^\circ$ ($0.1276>0.1$) is guaranteed at least one tooth, reflecting systematic resampling's unbiased expectation ($\mathbb{E}[n_i]=Nw_i$) with copy counts bounded within $\pm 1$.

**Two Classic Particle-Filter Counterexamples: Degeneracy and Impoverishment.**

- **Counterexample A (Repeated updates without resampling $\to$ weight degeneracy)**: Take three fixed particles at $(29^\circ,30^\circ,31^\circ)$ with uniform weights $[1/3,1/3,1/3]$ observing $z_t=30^\circ$ ($\sigma=1^\circ$) repeatedly. Single-frame likelihood ratios are $[e^{-0.5},1,e^{-0.5}]$; after $5$ frames without resampling, normalized weights shrink to $[0.0705,0.8590,0.0705]$ ($N_{\mathrm{eff}}\approx 1.34$), and after $10$ frames the center particle holds $98.7\%$ of all mass ($N_{\mathrm{eff}}\approx 1.03$).
- **Counterexample B (Zero process noise after resampling $\to$ sample impoverishment)**: If resampling copies all $N$ particles onto $30^\circ$ and the next propagation step adds zero process noise, particles stay locked at $30^\circ$ forever even if the speaker moves to $35^\circ$. Despite uniform weights ($N_{\mathrm{eff}}=N$), tracking has completely failed; injecting process noise restores diversity.

#### Circular Mean, Resampling, and Outliers Are Distinct Problems

For omnidirectional arrays spanning $[-\pi,\pi)$, Step 4 maps particle angles $\phi_i$ (radians) onto unit vectors and forms the weighted resultant:

$$\begin{aligned}
C&=\sum_i w_i\cos\phi_i,\\
S&=\sum_i w_i\sin\phi_i,\\
\bar{\phi}&=\operatorname{atan2}(S,C),\\
\rho&=\sqrt{C^2+S^2}.
\end{aligned}\tag{9-30}$$

Resultant length $\rho\in[0,1]$ measures directional concentration ($\rho=1$ for identical angles, $\rho=0$ for undefined mean). Keep $N_{\mathrm{eff}}$ and $\rho$ distinct: half the particles at $+90^\circ$ and half at $-90^\circ$ with equal weights achieves maximum $N_{\mathrm{eff}}=N$ alongside $\rho=0$, signaling an antipodal bimodal posterior where a single mean is meaningless (see Exercise [E09-12](#e09-12)).

Keep algorithmic roles distinct as well: systematic resampling focuses particles on high-weight regions without creating new information or filtering outliers. Auxiliary Particle Filters (APFs) pre-screen promising ancestors using the current observation, yet as [Pitt & Shephard (1999)](https://www.nuffield.ox.ac.uk/economics/papers/1999/w13/pittshephard.pdf) note, proposal efficiency still cannot substitute for a realistic reverberation-aware observation likelihood.

<a name="sec-9-2-5"></a>

#### 9.2.5 Single-Target Tracking Simulation and Dropout Boundaries

Figure 21 illustrates how a "Gaussian target + uniform clutter" mixture likelihood and dropout coasting work together in a sector SIR particle filter simulation (seed `22001`; per-frame logs in the [Fig. 21 numerical report](../codes/chapters/ch09/reports/figure21_tracking.json)):

- **True trajectory and outliers**: True azimuth follows $60^\circ+40^\circ\sin(2\pi t/120)$; each frame adds $7^\circ$-std Gaussian noise and, with $0.2$ probability, replaces the reading with a uniform outlier on $[0^\circ,120^\circ]$ simulating strong wall-reflection spurious peaks;
- **Contiguous dropout segment**: Zero-based frames 48–57 ($10$ frames) simulate a pause; $25$ outlier draws occurred across all $120$ frames ($3$ inside the masked gap, leaving $22$ across the $110$ active frames), and particles coast at constant velocity during dropout;
- **Particle filter settings**: $N=200$ particles, $0.1$ uniform clutter weight, and per-frame process noise stds of $1^\circ$ (angle) and $0.25^\circ/\mathrm{frame}$ (velocity);
- **Blind initialization and finite-sector fold-back**: Frame $0$ scatters particles uniformly across $[0^\circ,120^\circ]$; to represent a wall-mounted finite search domain, particles crossing $0^\circ$ or $120^\circ$ fold specularly back inside the sector.

![Figure 21: Single-target particle-filter acoustic tracking and effective sample size monitoring](../figures_en/fig21_tracking.png)

Walking through both panels of Fig. 21:

- **Panel (a) (Trajectory, outlier rejection, and dropout coasting)**: Gray dots show raw readings with $20\%$ wall-reflection outliers; the dashed red posterior mean hugs the black sine curve because the $0.1$ clutter floor absorbs far outliers without pulling the main cluster away. Across the shaded 10-frame dropout (frames 48–57, descending from $83.51^\circ$ to $66.26^\circ$), the red curve coasts smoothly downward-right (from $84.88^\circ$ to $76.70^\circ$) on pre-pause velocity inertia before reconverging at frame 58; orange ticks mark resampling instants triggered whenever $N_{\mathrm{eff}}<N/2$.
- **Panel (b) (Pre-resampling effective sample size $N_{\mathrm{eff}}$)**: Aligned horizontally with (a), plotting $N_{\mathrm{eff}}$ from Eq. (9-29) against threshold $N/2=100$. Uniform initialization at frame $0$ and clutter bursts drive $N_{\mathrm{eff}}$ below $100$ and trigger resampling. Across frames 48–57, weights stay frozen at their frame-47 values and $N_{\mathrm{eff}}$ holds flat near $169.0$—do not mistake high dropout $N_{\mathrm{eff}}$ for high confidence, as spatial spread widens every frame. When multiple speakers talk simultaneously, forcing all particles into one mean lands in the empty gap between them; Fig. 156(a) in §9.3 shows how PHD intensity represents both speaker count and bearings together.

#### Executable Single-Target Interfaces and Safeguards

The [Chapter 9 core tracking module](../codes/chapters/ch09/core/tracking.py) implements constant-velocity filter `ConstantVelocityKalman`, $[-180^\circ,180^\circ)$ circular wrapping, systematic resampling, and circular particle filter `CircularParticleFilter`, runnable via `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`.

Four API contracts mirror our derivations directly:

- **Physical time units and Joseph updates**: `ConstantVelocityKalman` uses `[deg, deg/s]` in seconds. Each frame calls `predict(dt)` with elapsed seconds `dt`, calls `update()` via Joseph Eq. (9-9) when a valid DOA arrives, and coasts on dropouts; variable `dt` requires recomputing $\mathbf{Q}(h)$ via Eq. (9-13).
- **Narrow-error regime of wrapped Gaussian–clutter mixtures**: `CircularParticleFilter` evaluates a 1-D Gaussian on $\operatorname{wrap}_{180}(z-\theta^{(i)})$ mixed with uniform density $1/360\ \mathrm{deg}^{-1}$. Truncated tails are negligible when std $\ll 180^\circ$; for hundred-degree spreads, switch to exact von Mises or wrapped-normal densities.
- **Log-weight underflow protection and antipodal detection**: Likelihoods accumulate in the log domain so distant observations do not wipe out positive prior support; whenever antipodal symmetry drives $\rho$ in Eq. (9-30) near zero, the API raises an error instead of returning rounding-noise angles. `resample_if_needed()` defaults to threshold $N/2$ ($0$ disables resampling).
- **Integration checklist**: Before product deployment, validate bounded-sector limits (no $360^\circ$ wrap-around), delayed/out-of-sequence readings (Exercise [E09-15](#e09-15)), long-silence timeout fallback, and track lifecycle rules.

Summarizing single-target tracking: prediction bridges brief pauses via kinematics (KF/Langevin/IMM), updates suppress jitter and wall reflections via geometry (linear/EKF/UKF) plus outlier guards (NIS gating or clutter mixtures), and VAD/activity logic switches between predict-and-update and coasting.

<a name="sec-9-3"></a>

### 9.3 Multi-Target Tracking

<a name="sec-9-3-1"></a>

#### 9.3.1 Data Association and Target Cardinality

When multiple speakers take turns, talk simultaneously, or walk past each other, the tracker receives an unlabeled measurement set $Z_t=\{z_{t,1},\ldots,z_{t,m_t}\}$ on each frame. Due to speech pauses and reverberant false peaks, $m_t$ need not match the true speaker count, and the localizer provides no label telling which peak belongs to which existing track.

Multi-target acoustic tracking must therefore solve two coupled problems jointly: **data association** (matching measurements to tracks) and **cardinality estimation** (estimating how many active or persistent speakers exist). The table below compares six major paradigms:

| Method Family | Representatives | Core Idea | Acoustic Behavior |
|---|---|---|---|
| Data Association + Single-Target Filters | Joint Probabilistic Data Association (JPDA), Multiple Hypothesis Tracking (MHT) | Enumerates soft single-frame association probabilities or multi-frame hypothesis trees | Combinatorial hypotheses grow rapidly with dense clutter and crossing tracks |
| Multi-Target Particle Methods | Particle-level association or joint state sampling (incl. RBMCDA, particle–Kalman hybrid association) | Splits kinematic, association, and cardinality uncertainties across particles and analytic Kalman filters | Complexity and cardinality priors depend on exact Rao–Blackwell factorization rather than naive "one particle cloud per target" |
| **Random Finite Set (RFS) / Probability Hypothesis Density (PHD) Filters** | PHD, Cardinalized PHD (CPHD), Sequential Monte Carlo PHD (SMC-PHD) | PHD propagates first-order intensity whose integral gives expected target count; CPHD propagates full cardinality distribution alongside | Avoids explicit association enumeration, but carries no persistent track IDs natively; state extraction relies on peak picking/clustering (see [Liu et al. 2018 particle-flow acoustic PHD](https://arxiv.org/pdf/1812.01570)) |
| Labeled Multi-Bernoulli (LMB) / $\delta$-Generalized Labeled Multi-Bernoulli ($\delta$-GLMB) | Birth-labeled RFS filters | Attaches unique birth labels to candidate sources, propagating existence probabilities and spatial densities | Natively outputs persistent labeled trajectories; compute scales with hypothesis truncation budgets |
| Track-Before-Detect (TBD) | Propagates directly over calibrated continuous spatial spectra or likelihood maps | Bypasses hard peak-picking thresholds to preserve weak sub-threshold directional cues at low SNR | Requires cross-frame scale-calibrated spectra and explicit clutter statistics; uncalibrated neural `softmax` scores cannot serve directly as likelihoods |
| Sequential Neural Networks | Recurrent Neural Network (RNN) / Transformer sequence models | Learns voice activity dynamics and trajectory smoothing end to end | Bounded by training acoustic domain coverage; identity preservation depends on permutation training criteria and speaker embeddings |

Tracing the progression across this table: classical pipelines pick spatial peaks first and solve point-to-track matching via JPDA (single-frame soft marginalization) or MHT (multi-frame deferred pruning); unlabeled RFS filters (PHD/CPHD) bypass assignment by compressing the target set into a first-order intensity density, with labeled RFS filters (LMB/$\delta$-GLMB) restoring persistent IDs; and TBD or neural sequence models remove hard front-end peak thresholds so weak syllables are preserved.

<a name="sec-9-3-2"></a>

#### 9.3.2 Three-Frame Association Hand Calculation and Method Overview

Before running hand numbers, Fig. 105 contrasts the three geometric building blocks of multi-target association: Mahalanobis validation gating ellipses, one-to-one Hungarian hard assignment (GNN), and JPDA soft marginal weights:

![Figure 105: Multi-target Mahalanobis gating ellipses, Hungarian hard assignment, and JPDA soft association weights](../figures_en/fig105_multitarget_gating_jpda.png)

In Figure 105(a), the Mahalanobis gates retain candidates satisfying $d_1^2<\gamma_G$ or $d_2^2<\gamma_G$ (abbreviated as $\gamma$ on the plot) for the respective track. Distant clutter is discarded before assignment.

In panel (b), the two gates overlap and share measurements $z_1,z_2$. A Hungarian assignment selects one mutually exclusive pairing. JPDA sums joint-event probabilities to obtain marginal weights such as $0.72/0.28$. The spread between the candidate updated means contributes to the track's uncertainty.

#### GNN and the Augmented Hungarian Cost Matrix

Once each track's Mahalanobis validation ellipse $d_{ij}^2=\vec{\nu}_{ij}^\top\mathbf{S}_{ij}^{-1}\vec{\nu}_{ij}$ (Eq. (9-11)) filters out distant clutter, greedy sequential Nearest Neighbour (NN) lets an earlier track steal the only feasible measurement from an adjacent track. **Global Nearest Neighbour (GNN)** instead applies linear bipartite assignment via the Hungarian algorithm ([Appendix C, §18.5.3](18_appendix-advanced-math.md#sec-18-5-3)) to find a globally minimum-cost one-to-one assignment.

Suppose $T$ active tracks face $m$ measurements under Mahalanobis gate threshold $\gamma_G$ (subscript $G$ keeps the gate distinct from TBD temperature $\zeta$, PHD birth intensity $\gamma_{\mathrm{b},t}$, and GOSPA matching set $\mathcal{M}$). Concatenating the $T\times m$ gated measurement block $\mathbf{C}_{\mathrm{obs}}$ with a $T\times T$ diagonal **missed-detection block** $\mathbf{C}_{\mathrm{miss}}$ forms $\mathbf{C}_{\mathrm{aug}}=[\mathbf{C}_{\mathrm{obs}}\ \ \mathbf{C}_{\mathrm{miss}}]$:

$$(\mathbf{C}_{\mathrm{obs}})_{ij}=\begin{cases}d_{ij}^2,& d_{ij}^2\le\gamma_G,\\+\infty,& d_{ij}^2>\gamma_G,\end{cases}\qquad
(\mathbf{C}_{\mathrm{miss}})_{ik}=\begin{cases}\gamma_G,& k=i,\\+\infty,& k\neq i.\end{cases}$$

Entry $(i,j)$ of the left block holds the squared Mahalanobis distance (setting $+\infty$ outside the gate), while column $i$ of the right block is track $i$'s dedicated miss column carrying penalty $\gamma_G$ on the diagonal and $+\infty$ off-diagonal. Running the Hungarian algorithm solves $\min\sum_{i=1}^T(\mathbf{C}_{\mathrm{aug}})_{i,\pi(i)}$ in $O(\max(T,m)^3)$ time; if all pairing costs equal $1$ and the miss penalty is $9$, both complete assignments tie at $2$ and costs alone cannot establish identity.

Test a two-track, two-detection example with $\gamma_G=9$ and $\mathbf{C}_{\mathrm{obs}}=\begin{bmatrix}0&8\\8&+\infty\end{bmatrix}$, forming $\mathbf{C}_{\mathrm{aug}}=\begin{bmatrix}0&8&9&+\infty\\8&+\infty&+\infty&9\end{bmatrix}$. Matching both tracks costs $8+8=16$, whereas matching Track 1 to $z_1$ and leaving Track 2 missed costs only $0+9=9<16$. Thus minimum total cost does not always maximize match count first—cardinality priority needs a two-stage pass or miss penalty $>T\gamma_G$. The [Stone Soup](https://github.com/dstl/Stone-Soup) neighbor-association module separates `NearestNeighbour` from `GlobalNearestNeighbour` explicitly (see [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#tracking-upstream-audit)).

Failure boundary: GNN emits a hard $0/1$ decision every frame. Inside an overlap zone like Fig. 105(a)–(b), slight measurement noise can flip hard pairings abruptly while each Kalman update shrinks covariance as if pairing were certain, creating overconfidence. Retaining honest attribution uncertainty motivates soft **JPDA** below.

**Three-frame association worked example.** Let two constant-velocity tracks predict azimuths across frames $t=1,2,3$ at Track A: $20^\circ,30^\circ,40^\circ$ and Track B: $60^\circ,50^\circ,40^\circ$, observing $Z_1=\{22^\circ,58^\circ\}$, $Z_2=\{15^\circ,31^\circ,48^\circ\}$, and $Z_3=\{39^\circ,41^\circ\}$ with independent zero-mean Gaussian residuals ($\sigma=3^\circ, S=9\ \mathrm{deg}^2$):

- **Frame 1 (well separated)**: Straight pairing (A$\to 22^\circ$, B$\to 58^\circ$) has squared residual sum $2^2+(-2)^2=8$ (likelihood $\propto e^{-8/18}\approx 0.641$), while swapped residuals reach $\pm 38^\circ$, normalizing straight pairing to $1.0000$.
- **Frame 3 (exact crossing)**: Both tracks predict $40^\circ$; straight and swapped pairings tie at squared sum $2$, giving equal posterior $0.5$ each—single-frame geometry cannot tell who is who.
- **Frame 2 (clutter peak at $15^\circ$)**: With three detections for two tracks, exact posteriors require detection probability $p_D$ and Poisson clutter spatial density $\lambda_{\mathrm{c}}$.

#### JPDA: Joint Probabilistic Data Association [★★ Advanced]

Scoring measurements independently per track creates contradictions such as two tracks simultaneously claiming the same peak with $90\%$ probability. **Joint Probabilistic Data Association (JPDA)** instead enumerates every valid one-to-one **joint association event** $A$ (at most one measurement per track and one track per measurement), computes each global posterior $P(A\mid\mathbf{Z}_t)$, and sums probabilities over all events containing pair $(i,j)$ to obtain marginal weight $\beta_{ij}$.

Suppose $T$ active tracks face $\mathbf{Z}_t=\{\vec{z}_1,\ldots,\vec{z}_m\}$. In event $A$, $d=|A|\in\{0,\ldots,\min(T,m)\}$ tracks are detected, $T-d$ are missed, and the remaining $m_{\mathrm{c}}=m-d$ unassigned measurements come from uniform Poisson clutter of spatial density $\lambda_{\mathrm{c}}$ with expected count $\Lambda=\lambda_{\mathrm{c}}V$ (or $\kappa(\vec{z}_j)$ if non-uniform).

The pre-cancellation joint likelihood multiplies three factors:

- The $d$ detected tracks contribute $p_D^d\prod_{(i,j)\in A}\mathcal{N}(\vec{z}_j;\hat{\vec{z}}_i,\mathbf{S}_{ij})$;
- The $T-d$ missed tracks contribute $(1-p_D)^{T-d}$;
- The $m_{\mathrm{c}}$ clutter points multiply unordered Poisson count probability $e^{-\Lambda}\Lambda^{m_{\mathrm{c}}}/m_{\mathrm{c}}!$, spatial densities $(\lambda_{\mathrm{c}}/\Lambda)^{m_{\mathrm{c}}}$, and $m_{\mathrm{c}}!$. **Why multiply by $m_{\mathrm{c}}!$?** Because a Poisson clutter process draws $m_{\mathrm{c}}$ unlabeled false points, producing the ordered observation slice $(\vec{z}_{j_1},\ldots,\vec{z}_{j_{m_{\mathrm{c}}}})$ requires summing over all $m_{\mathrm{c}}!$ equivalent unlabeled clutter-to-measurement bijections; each mapping contributes the same joint density $(\lambda_{\mathrm{c}}/\Lambda)^{m_{\mathrm{c}}}$, so summing multiplies by $m_{\mathrm{c}}!$ and cancels the Poisson $m_{\mathrm{c}}!$ and $\Lambda^{m_{\mathrm{c}}}$ to leave $e^{-\Lambda}\lambda_{\mathrm{c}}^{m-d}$.

Canceling the event-independent all-clutter product $e^{-\Lambda}\lambda_{\mathrm{c}}^m$ upon normalization gives the **general $T$-track joint event weight** $L(A)$ and **marginal association probabilities** $\beta_{ij}$:

$$\begin{aligned}
L(A)&=(1-p_D)^{T-d}\prod_{(i,j)\in A}\frac{p_D\,\mathcal{N}(\vec{z}_j;\hat{\vec{z}}_i,\mathbf{S}_{ij})}{\lambda_{\mathrm{c}}},\qquad
P(A\mid\mathbf{Z}_t)=\frac{L(A)}{\sum_{A'}L(A')},\\
\beta_{ij}&=\sum_{A:\,(i,j)\in A}P(A\mid\mathbf{Z}_t),\qquad \beta_{i0}=1-\sum_{j=1}^{m}\beta_{ij}.
\end{aligned}\tag{9-31}$$

Remember that $L(A)$ weights an **entire multi-target joint event $A$**: moving one detection from clutter to a track multiplies by dimensionless ratio $p_D\mathcal{N}(\cdot)/\lambda_{\mathrm{c}}$.

Walk through all $7$ valid events for $T=2, m=2$ with $p_D=0.8$ and density ratios $\ell_{11}=\ell_{22}=5, \ell_{12}=\ell_{21}=1$. Evaluating Eq. (9-31) event by event gives the complete ledger below:

| Joint Event $A$ | Track 1 Match | Track 2 Match | Detections $d$ | Weight Formula $L(A)$ | Value | Normalized Prob. $P(A\mid\mathbf{Z}_t)$ |
|---|---|---|---:|---|---:|---:|
| $A_1$ | Meas. 1 | Meas. 2 | 2 | $(0.8\times 5)(0.8\times 5)$ | 16.00 | $80/93\approx 0.8602$ |
| $A_2$ | Meas. 2 | Meas. 1 | 2 | $(0.8\times 1)(0.8\times 1)$ | 0.64 | $16/465\approx 0.0344$ |
| $A_3$ | Meas. 1 | Miss | 1 | $(1-0.8)(0.8\times 5)$ | 0.80 | $4/93\approx 0.0430$ |
| $A_4$ | Miss | Meas. 2 | 1 | $(1-0.8)(0.8\times 5)$ | 0.80 | $4/93\approx 0.0430$ |
| $A_5$ | Meas. 2 | Miss | 1 | $(1-0.8)(0.8\times 1)$ | 0.16 | $4/465\approx 0.0086$ |
| $A_6$ | Miss | Meas. 1 | 1 | $(1-0.8)(0.8\times 1)$ | 0.16 | $4/465\approx 0.0086$ |
| $A_7$ | Miss | Miss | 0 | $(1-0.8)^2$ | 0.04 | $1/465\approx 0.0022$ |

The seven weights sum identically to $18.60$. Marginalizing Track 1 reads straight off the table: events containing Track 1 $\to$ Meas. 1 are $A_1, A_3$, giving $\beta_{11}=(16.00+0.80)/18.60=28/31\approx 0.9032$; events $A_2, A_5$ give $\beta_{12}=(0.64+0.16)/18.60=4/93\approx 0.0430$; and miss events $A_4, A_6, A_7$ give $\beta_{10}=(0.80+0.16+0.04)/18.60=5/93\approx 0.0538$, summing strictly to $1$.

Returning to **Frame 2 with clutter** ($T=2, m=3$, $p_D=0.9$, $\lambda_{\mathrm{c}}=0.01\ \mathrm{deg}^{-1}$, $g(z\mid\theta)=(3\sqrt{2\pi})^{-1}\exp[-(z-\theta)^2/18]$): Track A ($30^\circ\to 31^\circ$) yields ratio $12.579$ and Track B ($50^\circ\to 48^\circ$) yields $10.648$.

Each track chooses among $4$ options ($3$ measurements or miss), giving $4^2=16$ raw combinations; subtracting the $3$ invalid collisions where both tracks claim the same measurement leaves $4^2-3=13$ valid events. All $13$ valid events sum to $\approx 110.600$, led by "A$\to 31^\circ$, B$\to 48^\circ$" ($108.499$, weight $0.9810$), "A$\to 31^\circ$, B missed" ($1.132$, $0.0102$), and "A missed, B$\to 48^\circ$" ($0.958$, $0.0087$). Summing marginals gives A$\to 31^\circ\approx 0.9912$ and B$\to 48^\circ\approx 0.9897$, letting clutter absorb $15^\circ$; for larger scenes, cluster gates first and keep only top-$K$ events.

#### Post-Association Mean and Covariance Moment Matching [★★ Advanced]

Given single-track marginals $\beta_j$ ($\sum_j\beta_j=1$, $j=0$ for miss), JPDA invokes **Lemma 9-1 (Eq. (9-18))** to collapse conditioned posteriors $\mathcal{N}(\vec{m}_j,\mathbf{P}_j)$ into one Gaussian, adding the **association spread-of-means term** $\sum_j\beta_j\vec{\delta}_j\vec{\delta}_j^\top$:

$$\bar{\vec{m}}=\sum_j\beta_j\vec{m}_j,\qquad
\vec{\delta}_j=\vec{m}_j-\bar{\vec{m}},\qquad
\bar{\mathbf{P}}=\sum_j\beta_j\bigl(\mathbf{P}_j+\vec{\delta}_j\vec{\delta}_j^\top\bigr).\tag{9-32}$$

Check a 1-D scalar track (prior mean $0$, variance $4$, $R=1$, gain $K=0.8$) facing equal-weight ($\beta_1=\beta_2=0.5$) readings $\pm 2$: conditioned means are $\pm 1.6$ with variance $0.8$, so Eq. (9-32) yields $0.8+0.5(-1.6)^2+0.5(+1.6)^2=3.36$, whereas pre-averaging readings to $0$ misreports $0.8$ ([Fortmann et al., 1983, §II](https://doi.org/10.1109/JOE.1983.1145560); Exercise [E09-23](#e09-23)). Collapsing to one Gaussian every frame can still pull crossing tracks together (**track coalescence**).

#### Multi-Frame Hypotheses, Labels, and Track-Before-Detect [★★★ Specialized]

Three advanced paradigms tackle the Frame 3 crossing ambiguity:

- **Multiple Hypothesis Tracking (MHT)—Frame 3 fork, Frame 4 maneuver resolution, and pruning**: Rather than merging at Frame 3, MHT retains competing history branches and defers pruning ([Reid, 1979](https://doi.org/10.1109/TAC.1979.1102177)). Extending Frame 3—both tracks predict $40^\circ$ at velocities $\pm 10^\circ/\mathrm{frame}$, observing $Z_3=\{39^\circ,41^\circ\}$ with gains $K_\theta=0.5, K_{\dot\theta}=0.5$—into Frame 4:
    - **Frame 3 fork (exact tie)**: Splits into $H_1$ (A$\to 41^\circ$ updates to $(40.5^\circ,+10.5^\circ/\mathrm{frame})$, B$\to 39^\circ$ to $(39.5^\circ,-10.5^\circ/\mathrm{frame})$) and $H_2$ (A$\to 39^\circ$ to $(39.5^\circ,+9.5^\circ/\mathrm{frame})$, B$\to 41^\circ$ to $(40.5^\circ,-9.5^\circ/\mathrm{frame})$), with equal single-frame likelihoods.
    - **Frame 4 turn/acceleration tie-breaker**: Propagating one step predicts $(51.0^\circ,29.0^\circ)$ for $H_1$ and $(49.0^\circ,31.0^\circ)$ for $H_2$. When both speakers pull slightly faster apart to $Z_4=\{52^\circ,28^\circ\}$, $H_1$ incurs squared residual sum $1^2+(-1)^2=\mathbf{2\ \mathrm{deg}^2}$, whereas $H_2$ incurs $3^2+(-3)^2=\mathbf{18\ \mathrm{deg}^2}$. At $S=9\ \mathrm{deg}^2$, the likelihood ratio jumps to $\exp\!\bigl((18-2)/18\bigr)=\exp(8/9)\approx 2.43$ ($70.9\%$ vs. $29.1\%$), breaking the Frame 3 tie (strictly mirror-symmetric paths still need voice or visual cues). Production **Track-Oriented MHT (TOMHT)** uses **Murty's $K$-best assignment**, Maximum Weight Independent Set (MWIS) selection, and **$N$-scan pruning**.

- **Persistent track labels and single-target empty-observation existence update**: Bind each source to an immutable birth label $\ell^{(i)}=(t_b,k)$ with existence probability $r^{(i)}\in[0,1]$ and conditional density $p^{(i)}(\vec{x})$ (extended to multi-target LMB below). For one candidate (prior $r$, detection $p_D$) receiving $Z=\varnothing$, total probability $(1-r)+r(1-p_D)=1-rp_D$ gives the single-Bernoulli update ([Vo & Ma, 2006 preprint, §II-B](https://www.ee.cuhk.edu.hk/~wkma/publications/gmphd_2col.pdf)):

    $$r^+=\Pr(\text{present}\mid Z=\varnothing)=\frac{r(1-p_D)}{1-rp_D},\qquad 0\le r,p_D\le 1,\quad 1-rp_D>0.\tag{9-33}$$

    Starting from $r=0.8$, high detectability $p_D=0.9$ drops $r^+$ sharply to $0.08/0.28\approx 0.286$, whereas pause-regime $p_D=0.1$ keeps $r^+$ near $0.72/0.92\approx 0.783$ (see Exercise [E09-13](#e09-13)).

- **Track-Before-Detect (TBD) SRP-PHAT pseudo-likelihood and Activity-Coupled Cartesian DOA (ACCDOA)**: TBD feeds continuous spatial spectra $P_{\mathrm{SRP}}(\vec{x})$ directly into particle weights ([Ward et al., 2003](https://doi.org/10.1109/TSA.2003.818112)). With peak-sharpening temperature $\zeta>0$ (distinct from gate $\gamma_G$) and clutter floor $\epsilon_0>0$:

    $$g_{\mathrm{TBD}}\!\bigl(P_{\mathrm{SRP}}\mid\vec{x}_t^{(i)}\bigr)
    \propto\bigl[\max\!\bigl(P_{\mathrm{SRP}}(\vec{x}_t^{(i)}),0\bigr)\bigr]^\zeta+\epsilon_0
    \quad\text{or}\quad
    \exp\!\bigl(\zeta\,\widetilde{P}_{\mathrm{SRP}}(\vec{x}_t^{(i)})\bigr).\tag{9-34}$$

    Here $\widetilde{P}_{\mathrm{SRP}}$ is the calibrated noise-normalized spectrum; uncalibrated neural `softmax` scores normalize to $1$ even on noise and cannot act directly as likelihoods. Practical TBD pairs with **Stochastic Region Contraction (SRC)** or coarse-grid interpolation, and Chapter 4's ACCDOA still needs downstream tracking and label association.

#### PHD Intensity: Expected Target Count and Single-Frame Update [★★★ Specialized]

Active speaker count $N_t$ fluctuates randomly over $0,1,2,\ldots$ with no natural ordering. A **Random Finite Set (RFS)** $X_t=\{\vec{x}_{t,1},\ldots,\vec{x}_{t,N_t}\}$ behaves like a bag holding a random number of unlabeled marbles, where both count $N_t$ and locations $\vec{x}_{t,i}$ are random.

The **Probability Hypothesis Density (PHD)** propagates only the first-order intensity $D_t(\vec{x})$: slicing bearing space into tiny infinitesimal cells $\mathrm{d}\vec{x}$ small enough to hold at most one speaker, the local expected count $D_t(\vec{x})\,\mathrm{d}\vec{x}$ approximates the probability that one speaker occupies that cell, so summing cells gives $\int_A D_t(\vec{x})\,\mathrm{d}\vec{x}$ as the **expected target count** in region $A$, and $\hat{N}_t=\int D_t(\vec{x})\,\mathrm{d}\vec{x}$ gives total expected speakers. PHD skips explicit association enumeration but carries neither track IDs nor cardinality variance; CPHD adds cardinality variance yet still carries no IDs (Exercise [E09-13](#e09-13)).

Under independent point targets, Poisson clutter $\kappa_t(\vec{z})$, and birth intensity $\gamma_{\mathrm{b},t}(\vec{x})$ (subscript $\mathrm{b}$ denotes birth, distinct from gate $\gamma_G$), with surviving intensity $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$, **prediction** reads:

$$D_{t|t-1}(\vec{x})=\gamma_{\mathrm{b},t}(\vec{x})+\int f_t(\vec{x}\mid\vec{\xi})s_t(\vec{\xi})\,\mathrm{d}\vec{\xi}.\tag{9-35}$$

Writing $D_t^-(\vec{x})=D_{t|t-1}(\vec{x})$ and $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$, the closed-form **PHD update** is:

$$\begin{aligned}
\eta_t(\vec{z})&=\kappa_t(\vec{z})+\int g_t(\vec{z}\mid\vec{\xi})u_t(\vec{\xi})\,\mathrm{d}\vec{\xi},\\
D_t(\vec{x})&=[1-p_D(\vec{x})]D_t^-(\vec{x})+\sum_{\vec{z}\in Z_t}\frac{g_t(\vec{z}\mid\vec{x})u_t(\vec{x})}{\eta_t(\vec{z})}.
\end{aligned}\tag{9-36}$$

Equation (9-36) splits cleanly into **missed-detection retention** plus **per-measurement Bayesian bidding**, where each measurement allocates share $I_t(\vec{z})/\eta_t(\vec{z})\le 1$ across targets and $\kappa_t(\vec{z})/\eta_t(\vec{z})$ to clutter.

Check two discrete cells with predicted masses $\vec{D}^-=[0.8,0.6]^\top$, $p_D=1$, likelihoods $\vec{g}=[0.9,0.1]^\top$, and clutter $\kappa=0.1$: total pool $\eta=0.1+0.72+0.06=0.88$ awards cell 1 $9/11\approx 0.818$, cell 2 $3/44\approx 0.068$, and clutter $5/44\approx 0.114$. Changing to $p_D=0.5$ gives detectable masses $[0.4,0.3]^\top$, $\eta_t=0.49$, detected shares $36/49$ and $3/49$, plus missed mass $0.7$, totaling $733/490\approx 1.496$. Note that specular reflections and extended near-field sources can violate independent clutter and point-target assumptions.

#### GM-PHD Random Finite Set Recursion [★★★ Specialized]

Under linear-Gaussian model Eq. (9-2) with constant $p_S, p_D$, **Gaussian-Mixture PHD (GM-PHD)** parameterizes $D_{t-1}(\vec{x})=\sum_{j=1}^{J_{t-1}}w_{t-1}^{(j)}\mathcal{N}(\vec{x};\vec{m}_{t-1}^{(j)},\mathbf{P}_{t-1}^{(j)})$ in four closed-form steps ([Vo & Ma, 2006, *IEEE TSP* 54(11):4091–4104](https://doi.org/10.1109/TSP.2006.881190)); whereas JPDA/MHT enumerate global one-to-one association hypotheses whose count explodes factorially with tracks and detections, GM-PHD performs only $J_{t|t-1}\times m$ pairwise local KF updates in Step 2, reducing association cost to polynomial scaling:

- **Step 1 (Prediction)**: Combine birth Gaussians $\gamma_{\mathrm{b},t}(\vec{x})=\sum_{i=1}^{J_{\mathrm{b},t}}w_{\mathrm{b},t}^{(i)}\mathcal{N}(\vec{x};\vec{m}_{\mathrm{b},t}^{(i)},\mathbf{P}_{\mathrm{b},t}^{(i)})$ with KF-predicted surviving components scaled by $p_S$ into $J_{t|t-1}=J_{t-1}+J_{\mathrm{b},t}$ predicted components.
- **Step 2 (Update)**: Keep $J_{t|t-1}$ missed-detection components $(1-p_D)w_{t|t-1}^{(j)}$, and pair each $\vec{z}\in Z_t$ with each predicted component via standard KF updates ($\mathbf{S}_t^{(j)}=\mathbf{H}\mathbf{P}_{t|t-1}^{(j)}\mathbf{H}^\top+\mathbf{R}$, $q_t^{(j)}(\vec{z})=\mathcal{N}(\vec{z};\mathbf{H}\vec{m}_{t|t-1}^{(j)},\mathbf{S}_t^{(j)})$):

    $$w_t^{(j)}(\vec{z})=\frac{p_D w_{t|t-1}^{(j)}q_t^{(j)}(\vec{z})}{\kappa_t(\vec{z})+p_D\sum_{l=1}^{J_{t|t-1}}w_{t|t-1}^{(l)}q_t^{(l)}(\vec{z})}.$$

- **Steps 3–4 (Pruning, Lemma 9-1 merging, and extraction)**: Drop components below $T_{\mathrm{thresh}}$; gather neighbors $\mathcal{L}$ within Mahalanobis distance $U$ around the heaviest anchor $j$, merge via **Lemma 9-1 (Eq. (9-18))**—for example, $(w_1=0.6,m_1=30^\circ,P_1=1)$ and $(w_2=0.3,m_2=32^\circ,P_2=1)$ at distance $4\le U=4$ merge into $\tilde{w}=0.9>0.5,\tilde{m}\approx 30.67^\circ,\tilde{P}\approx 1.89\ \mathrm{deg}^2$—and extract all means with $\tilde{w}_t^{(k)}>0.5$ (under strong nonlinearities, use SMC-PHD; [Mahler, 2003](https://doi.org/10.1109/TAES.2003.1261119); [Evers & Naylor, 2018](https://doi.org/10.1109/TSP.2017.2775590); [Liu et al., 2019](https://openresearch.surrey.ac.uk/esploro/outputs/journalArticle/Audio-Visual-Particle-Flow-SMC-PHD-Filtering-for/99513411302346)).

**Minimal Hand Check: How GM-PHD Splits 1 Peak into 2 Peaks.** Tracing Fig. 156(a), suppose one confirmed talker sits at $-20^\circ$ ($w_1=1.0, p_S=0.95$) alongside a weak birth probe at $+26^\circ$ ($w_{\mathrm{b}}=0.30$). Prediction yields surviving mass $0.95$ at $-20^\circ$ and birth mass $0.30$ at $+26^\circ$ (dashed blue and dotted orange curves in Fig. 156(a)).

Now two detections arrive at $z_1=-20^\circ$ and $z_2=+26^\circ$ ($p_D=0.9$, $\kappa=0.001\ \mathrm{deg}^{-1}$, negligible cross-likelihood across $46^\circ$, matched likelihood $q=0.10\ \mathrm{deg}^{-1}$):

- Detection $z_1=-20^\circ$ lifts the surviving peak to $w_1(z_1)=0.0855/(0.001+0.0855)\approx 0.988$;
- Detection $z_2=+26^\circ$ lifts the $0.30$ birth probe to $w_2(z_2)=0.027/(0.001+0.027)\approx 0.964$;
- Merging with missed-detection remnants $(1-0.9)\times 0.95=0.095$ at $-20^\circ$ and $(1-0.9)\times 0.30=0.030$ at $+26^\circ$ yields exact local weights $0.988+0.095=1.083$ and $0.964+0.030=0.994$, summing to $1.083+0.994\approx 2.08$. A local weight slightly above $1$ is not an arithmetic slip: PHD weights represent Poisson **local expected counts** rather than existence probabilities capped at $1$, so a strong match combined with its missed-detection remnant can slightly exceed $1$. Both green peaks sit well above the $0.5$ extraction threshold, cleanly turning $1$ peak into $2$ extracted talkers.

![Figure 156: Multi-target GM-PHD intensity evolution and three-way OSPA vs. GOSPA error decomposition](../figures_en/fig156_gmphd_intensity_ospa_gospa.png)

Figure 156 bridges intensity recursion into multi-target scoring: **Panel (a)** visualizes the exact 1-to-2 peak split above (predicted $\approx 0.95$ + birth $\approx 0.30 \to$ schematic steady-state integral $2.00$ at $-20^\circ$ and $+26^\circ$, corresponding to the exact arithmetic sum $2.08$ above), while **Panel (b)** previews §9.3.3's **OSPA vs. GOSPA** contrast—when one miss and one false alarm leave total count unchanged, GOSPA exposes all three terms explicitly ($2+5+5=12$) whereas normalized OSPA reads $6.0$. The table below summarizes the RFS hierarchy:

| RFS → PHD → LMB Progression | Propagated Object & Representation | Cardinality Estimation Mechanism | Track Identity & Acoustic Scope |
|---|---|---|---|
| **RFS (Random Finite Set)** | Full multi-target set posterior $p_t(X_t\mid Z_{1:t})$ | Exact arbitrary cardinality distribution | Unified theoretical foundation; direct numerical integration is intractable |
| **PHD / GM-PHD** | First-order intensity $D_t(\vec{x})$ (Eqs. (9-35)–(9-36)) | Spatial integral (weight sum) gives expected count | No explicit association enumeration; no track IDs, count jitters under misses |
| **CPHD** | Intensity $D_t(\vec{x})$ plus discrete cardinality law $p_t(n)$ | Propagates cardinality distribution and variance | Suppresses single-frame miss count jumps; still carries no native track IDs |
| **LMB / $\delta$-GLMB** | Birth-labeled Bernoulli components $\{(r^{(i)},p^{(i)},\ell^{(i)})\}$ (Eq. (9-33)) | Sum of existence probabilities $\sum_i r^{(i)}$ | Native persistent track IDs; overly tight hypothesis pruning can drop crossing branches |

<a name="sec-9-3-3"></a>

#### 9.3.3 Executable Baselines and Two-Target Crossing Experiment

Next, a hand-verifiable two-target crossing experiment illustrates the classic trap of zero set-localization error paired with swapped track identities, followed by formal definitions of unlabeled set distances (OSPA / GOSPA) and identity-aware tracking metrics (MOTA / IDSW).

#### Two-Target Crossing, Brief Dropout, and Beam Slew-Rate Limiting

The [two-target crossing and slew-rate demo script](../codes/chapters/ch09/tracking_crossing_dropout_demo.py) demonstrates two-target crossing, single-source pause, and beam slew limiting on deterministic trajectories, runnable via `.venv/bin/python -m codes.chapters.ch09.tracking_crossing_dropout_demo`.

Setting $\Delta t=1\ \mathrm{s}$ for mental arithmetic: Track A starts at $[20^\circ,+10^\circ/\mathrm{s}]^\top$ and Track B at $[60^\circ,-10^\circ/\mathrm{s}]^\top$, both with $\mathbf{P}_0=\mathbf{I}$, $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$, and $R=1\ \mathrm{deg}^2$.

Ground-truth bearings across four steps are $t=1\ \mathrm{s}:(30^\circ,50^\circ)$, $t=2\ \mathrm{s}:(41^\circ,39^\circ)$, $t=3\ \mathrm{s}:(50^\circ,30^\circ)$, and $t=4\ \mathrm{s}:(60^\circ,20^\circ)$.

Association uses gated Global Nearest Neighbour (GNN; see §9.3.2 for the augmented cost matrix and cardinality-first boundary) one-to-one assignment within a $15^\circ$ gate: this baseline maximizes gated match count first, then minimizes sum of squared circular residuals, breaking ties by track and measurement list order.

The turning point hits at $t=2\ \mathrm{s}$: both Track A and Track B predict $40^\circ$, while ground truth is symmetric at $A=41^\circ, B=39^\circ$ (arriving in order $[39^\circ\text{ (B)},\ 41^\circ\text{ (A)}]$). Straight and swapped pairings tie at $2\ \mathrm{deg}^2$, so tie-breaking assigns $39^\circ\to$ A and $41^\circ\to$ B ($2$ identity mismatches). Stripping labels leaves identical raw sets $\{39^\circ,41^\circ\}$ with $0^\circ$ raw-set OSPA via Eq. (9-37) below.

The table compares hard GNN against oracle ground-truth association (diagnostic upper bound only):

| $t$ ($\mathrm{s}$) | Truth A / B | Measurements & True Origin | Assigned to A / B | ID Mismatches | Hard-GNN Angle Error A / B ($\mathrm{deg}$) | Oracle-Assoc Angle Error A / B ($\mathrm{deg}$) | Track A Angle Variance ($\mathrm{deg}^2$) |
|---|---|---|---|---:|---:|---:|---:|
| 1 s | $30^\circ$ / $50^\circ$ | $30^\circ$(A), $50^\circ$(B) | A / B | 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0.68 |
| 2 s | $41^\circ$ / $39^\circ$ | $39^\circ$(B), $41^\circ$(A) | B / A | 2 | 1.68 / 1.68 | 0.32 / 0.32 | 0.68 |
| 3 s | $50^\circ$ / $30^\circ$ | $30^\circ$(B), A silent | Miss / B | 0 | 1.00 / 0.36 | 1.00 / 0.36 | 1.80 |
| 4 s | $60^\circ$ / $20^\circ$ | $60^\circ$(A), $20^\circ$(B) | A / B | 0 | 0.28 / 0.18 | 0.28 / 0.18 | 0.79 |

Three key patterns emerge along the timeline:

1. **Fivefold error jump at $t=2\ \mathrm{s}$**: Even while nominal variance remains at $0.68\ \mathrm{deg}^2$, misassociation pulls A to $39.32^\circ$ and slows its velocity to $9.68^\circ/\mathrm{s}$, multiplying actual angle error from $0.32^\circ$ to $1.68^\circ$.
2. **Matching magnitudes at $3\ \mathrm{s}$ and $4\ \mathrm{s}$ come from symmetry**: Because true positions $41^\circ/39^\circ$ at $t=2\ \mathrm{s}$ straddle $40^\circ$ symmetrically, hard GNN and oracle association inherit equal-magnitude, opposite-sign offsets—$49.00^\circ/30.36^\circ$ vs. $51.00^\circ/29.64^\circ$ at $t=3\ \mathrm{s}$ and $59.72^\circ/20.18^\circ$ vs. $60.28^\circ/19.82^\circ$ at $t=4\ \mathrm{s}$.
3. **Velocity inertia bridges the $t=3\ \mathrm{s}$ pause**: Speaker A's dropout widens Track A's variance to $1.80\ \mathrm{deg}^2$, yet positive velocity carries A toward $50^\circ$ clear of B's $30^\circ$ detection, allowing clean re-acquisition at $4\ \mathrm{s}$ ($0.79\ \mathrm{deg}^2$).

The same script checks **beam slew-rate limiting** during coasting: coasting two seconds from $[20^\circ,10^\circ/\mathrm{s}]^\top, \mathbf{P}_0=\mathbf{I}$ advances predicted bearings to $30^\circ, 40^\circ$ and angle variances via Eq. (9-4) to $2.10, 5.21\ \mathrm{deg}^2$. Capping beam steering at $5^\circ/\mathrm{s}$ limits actual look directions to $25^\circ$ and $30^\circ$, producing $5^\circ$ and $10^\circ$ deterministic lag; slew caps must therefore be tuned jointly with hop length, peak speaker speed, and beamwidth.

**Interactive Crossing & Gating Experiment**: Open the [Multi-Target Source Tracking Lab](../assets/readme/lab/tracking-lab.html?lang=en) ([open online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en)) and select the two-source crossing preset. Run **hard GNN** first to observe an identity swap at the crossing (`IDSW = 2`), then switch to **soft JPDA** to compare `IDSW = 0` continuity while dragging the $\chi^2$ gate threshold to see clutter rejection versus missed detections in real time.

#### OSPA: Normalized Set Distance Across Localization and Cardinality

On each frame, multi-target trackers output an estimated set $Y=\{y_1,\ldots,y_n\}$ against ground truth $X=\{x_1,\ldots,x_m\}$; whenever $m\neq n$, ordinary RMSE is undefined. **Optimal Subpattern Assignment (OSPA)** unifies localization error and cardinality error into one metric with physical angle/distance units ([Schuhmacher, Vo & Vo, 2008, *IEEE TSP* 56(8):3447–3457](https://doi.org/10.1109/TSP.2008.920469)).

Choose base distance $d(x,y)$—shortest wrapped difference $|\operatorname{wrap}_{180}(\theta_1-\theta_2)|$ on the circle, or ordinary absolute difference on bounded sectors—along with cutoff $c>0$ and order $1\le p<\infty$. Define $d_c(x,y)=\min\{c,d(x,y)\}$ and $a_{ij}=d_c(x_i,y_j)^p$.

For $n\ge m>0$, let $\pi$ range over injections from $\{1,\ldots,m\}$ into $\{1,\ldots,n\}$, solve minimum assignment sum $J_*$ via the Hungarian algorithm, add cardinality penalty $C=c^p(n-m)$, divide by larger cardinality $n$, and take the $p$-th root:

$$\begin{aligned}
J_*&=\min_{\pi}\sum_{i=1}^m a_{i,\pi(i)},\\
C&=c^p(n-m),\\
d_p^{(c)}(X,Y)&=\left(\frac{J_*+C}{n}\right)^{1/p}.
\end{aligned}\tag{9-37}$$

When $m>n>0$, swap $X$ and $Y$ for symmetry; empty-to-empty scores $0$, and empty-to-nonempty scores $c$. Note that $J_*+C$ divides once by $\max(m,n)$, so cross-algorithm benchmarks must lock identical $(p,c)$ and base-distance conventions.

#### GOSPA: Decomposing Localization, Missed Targets, and False Alarms Without Dilution

Dividing by $\max(m,n)$ creates a dilution effect in OSPA: adding several easily localized stationary speakers inflates $\max(m,n)$ and lowers OSPA even though a missed target or false alarm was never fixed. **Generalized OSPA (GOSPA)** drops cardinality normalization and, at $\alpha=2$ ($p\ge 1,c>0$), cleanly splits total $p$-th power error into **localization, missed-target, and false-alarm costs** (visualized in Fig. 156(b) above; [Rahmathullah et al., 2017](https://arxiv.org/abs/1601.05585)).

Letting $\mathcal{M}$ range over partial one-to-one matchings of size $|\mathcal{M}|$ between $X$ ($m$ points) and $Y$ ($n$ points), each of the $(m-|\mathcal{M}|)$ misses and $(n-|\mathcal{M}|)$ false alarms incurs penalty $c^p/2$:

$$\begin{aligned}
J_{\mathrm{loc}}&=\sum_{(i,j)\in\mathcal{M}}d(x_i,y_j)^p,\qquad
J_{\mathrm{card}}=\frac{c^p}{2}(m+n-2|\mathcal{M}|),\\
J&=J_{\mathrm{loc}}+J_{\mathrm{card}},\qquad
D_{\mathrm{G}}^p=\min_{\mathcal{M}} J.
\end{aligned}\tag{9-38}$$

Taking the root yields $D_{\mathrm{G}}=(D_{\mathrm{G}}^p)^{1/p}$ (additivity holds on pre-root $D_{\mathrm{G}}^p$ when $p>1$). Equation (9-38) needs no explicit $\min\{c,\cdot\}$ cap: whenever $d>c$, leaving the pair unmatched costs $c^p/2+c^p/2=c^p<d^p$, so optimization automatically rejects pairs beyond $c$.

At the boundary tie $d=c$, canonical decomposition retains only strictly $d<c$ pairs. At $p=1, c=10^\circ$, truth $0^\circ$ versus estimate $10^\circ$ decomposes into $5^\circ$ miss, $5^\circ$ false alarm, and $0^\circ$ localization (see Exercise [E09-14](#e09-14)).

A three-line hand calculation matches the stacked bar in Fig. 156(b) directly: take truth $X=\{10^\circ,\ 50^\circ\}$ ($m=2$) and estimate $Y=\{12^\circ,\ 90^\circ\}$ ($n=2$) with $p=1, c=10^\circ, \alpha=2$:

- **Localization**: pairing $12^\circ\leftrightarrow 10^\circ$ incurs $|12^\circ-10^\circ|=2^\circ<c$, contributing $2.0^\circ$;
- **OSPA**: $90^\circ$ and $50^\circ$ lie $40^\circ>c$ apart, capping at $10^\circ$ and dividing by $n=2$ to yield $d_1^{(10)}(X,Y)=(2^\circ+10^\circ)/2=6.0^\circ$;
- **GOSPA**: leaving the far pair unmatched charges one miss at $50^\circ$ ($c/2=5^\circ$) plus one false alarm at $90^\circ$ ($c/2=5^\circ$), summing directly to $D_{\mathrm{G}}=2^\circ+5^\circ+5^\circ=12.0^\circ$, matching all three bar segments in Fig. 156(b).

Keep in mind that both OSPA and GOSPA re-solve optimal pairings on **single-frame unlabeled sets**. If ground truth stays at $\{-20^\circ,+20^\circ\}$ across two frames while the tracker swaps `ID1` and `ID2` on Frame 2, both OSPA and GOSPA report $0^\circ$ even though downstream separation bound to `ID1` switched speakers.

The [LOCATA evaluation](https://arxiv.org/pdf/1909.01008) reports OSPA for unlabeled set errors and track fragmentations per second for continuity on multi-source Tasks 2, 4, and 6. Figure 9 reports this fragmentation rate, counting both track swaps and broken tracks.

For a separate identity-sensitive evaluation, [Bernardin and Stiefelhagen’s CLEAR MOT metrics (2008)](https://doi.org/10.1155/2008/246309) report multiple object tracking accuracy (MOTA) and identity switches (IDSW).

Given $g_t$ active truths on frame $t$, retain previous truth-to-ID pairings within $\tau_{\mathrm{match}}$ before minimum-distance matching; let $\mathrm{FN}_t$, $\mathrm{FP}_t$, and $\mathrm{IDSW}_t$ count missed targets, false alarms, and switches:

$$\begin{aligned}
E_{\mathrm{tot}}
&=\sum_t\bigl(\mathrm{FN}_t+\mathrm{FP}_t
+\mathrm{IDSW}_t\bigr),\\
\mathrm{MOTA}
&=1-\frac{E_{\mathrm{tot}}}{\sum_t g_t}.
\end{aligned}\tag{9-39}$$

Scoring that two-frame ID swap: $\sum g_t=4$ with $\mathrm{FN}=\mathrm{FP}=0$ and $\mathrm{OSPA}=0^\circ$, yet $\mathrm{IDSW}_2=2$ pulls `MOTA` down to $1-2/4=0.50$; adding one $-45^\circ$ echo false track ($\mathrm{FP}_2=1$) drops `MOTA` to $0.25$. Under heavy clutter `MOTA` can even turn negative (see Exercise [E09-22](#e09-22)). For balanced trajectory evaluation, see Higher Order Tracking Accuracy (HOTA) in [Luiten et al., 2021](https://doi.org/10.1007/s11263-020-01375-2) and trajectory metrics in [García-Fernández et al., 2020](https://arxiv.org/abs/1605.01177).

#### Upstream Open-Source Implementations and Operating Boundaries

Do not assume identical conventions simply because class names match textbook terms. FilterPy provides EKF, UKF, and IMM skeletons, yet combined `predict_update()` differs subtly from separate `predict()`/`update()` calls on Jacobian evaluation points and dropout IMM fusion should be checked against Eq. (9-19); Stone Soup provides JPDA and GM-PHD pruning/merging modules whose birth support, pruned mass, and track coalescence warrant verification (detailed audit notes in our [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#tracking-upstream-audit)).

Porting radar or 2-D vision code to microphone arrays requires adapting three contracts at once: apply circular angle wrapping to innovations and NIS gates; convert clutter intensity $\kappa$ from false alarms per $\mathrm{m}^2$ into angular measure (expected reflection peaks per radian or steradian); and reflect both localizer misses and natural speech pauses in $p_D$ instead of constant high radar $p_D$.

For MHT reference reading, [Stone Soup](https://github.com/dstl/Stone-Soup)'s multi-frame assignment example (pinned in the [upstream source manifest](../codes/chapters/ch00/SOURCES.lock.json)) combines `MFAHypothesiser` with an OR-Tools integer-programming `MFADataAssociator` for 3-scan sliding assignment and N-scan pruning on three fixed targets without dynamic birth/death.

A practical acoustic hybrid is **Rao–Blackwellized Monte Carlo Data Association (RBMCDA)**: particles sample discrete association histories and birth/death events, while conditioned on each particle's association history, continuous kinematics propagate analytically via closed-form Kalman filters. The Spatial Audio Framework (SAF) adopts this split ([McCormack et al., EUSIPCO 2021, §III](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf)). Academic MATLAB reference codes for CPHD and LMB/$\delta$-GLMB are available at [Ba-Tuong Vo's research page](https://ba-tuong.vo-au.com/codes.html); commercial deployments should re-implement from published equations and benchmark parameter calibration.

<a name="sec-9-4"></a>

### 9.4 Interfaces Across Localization, Tracking, and Beamforming

#### Filtering, Prediction, and Online Fixed-Lag Smoothing

Denoting by $\hat{\vec{s}}_{u|t}$ the state estimate for epoch $u$ given measurements up to time $t$, the ordering of $u$ versus $t$ separates three tasks ([Kalman, 1960](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)): $u=t$ is **causal filtering**, $u>t$ is **prediction**, and $u<t$ is **smoothing**.

Smoothing is not limited to offline recordings: online transcription and captioning routinely run 1–3 frame **fixed-lag smoothing**, refining trajectories tens of milliseconds in the past for buffered downstream stages; such lagged smoothed angles, however, should not steer a zero-wait real-time beamformer.

Under a linear-Gaussian model with transition $\mathbf{F}_{t+1}$ and nonsingular $\mathbf{P}_{t+1|t}$, given filtered $(\vec{m}_{t|t},\mathbf{P}_{t|t})$, predicted $(\vec{m}_{t+1|t},\mathbf{P}_{t+1|t})$, and updated $(\vec{m}_{t+1|t+1},\mathbf{P}_{t+1|t+1})$, one backward step of the **Rauch–Tung–Striebel (RTS) smoother** reads:

$$\begin{aligned}
\mathbf{C}_t
&=\mathbf{P}_{t|t}\mathbf{F}_{t+1}^\top
(\mathbf{P}_{t+1|t})^{-1},\\
\vec{a}_t&=\vec{m}_{t+1|t+1}-\vec{m}_{t+1|t},\\
\mathbf{B}_t&=\mathbf{P}_{t+1|t+1}-\mathbf{P}_{t+1|t},\\
\vec{m}_{t|t+1}&=\vec{m}_{t|t}+\mathbf{C}_t\vec{a}_t,\\
\mathbf{P}_{t|t+1}
&=\mathbf{P}_{t|t}+\mathbf{C}_t\mathbf{B}_t\mathbf{C}_t^\top.
\end{aligned}\tag{9-40}$$

Joint Gaussian conditioning makes Eq. (9-40) transparent—its structure mirrors the scalar linear-regression slope $\operatorname{Cov}(X,Y)/\operatorname{Var}(Y)$: conditioned on observations up to $t$, the cross-covariance between $\vec{s}_t$ and $\vec{s}_{t+1}=\mathbf{F}_{t+1}\vec{s}_t+\vec{v}_{t+1}$ is $\mathbf{P}_{t|t}\mathbf{F}_{t+1}^\top$, so gain $\mathbf{C}_t$ divides that cross-covariance by total predicted variance $\mathbf{P}_{t+1|t}$ to apportion how much of step-$(t+1)$'s revision $\vec{a}_t$ stems from epoch $t$ versus newly injected process noise. On a 1-D random walk ($F=1$) with $m_{1|1}=2/3, P_{1|1}=2/3$ and $Q=1$ ($P_{2|1}=5/3$), the smoother gain is $C_1=(2/3)/(5/3)=2/5$; when step $2$'s measurement pulls the mean to $m_{2|2}=1/4$ ($a_1=-5/12$), passing $2/5$ back revises epoch $1$ to $m_{1|2}=2/3+(2/5)(-5/12)=1/2$ (full scalar derivation in Exercise [E09-15](#e09-15)).

Because measurement updating ensures $\mathbf{P}_{t+1|t+1}\preceq\mathbf{P}_{t+1|t}$, negative-semidefinite $\mathbf{B}_t$ tightens historical uncertainty via $\mathbf{C}_t\mathbf{B}_t\mathbf{C}_t^\top$ (wrap angular differences $\vec{a}_t$ before smoothing).

For zero-wait real-time calls, beamformers need forward prediction ($u>t$). End-to-end connections appear in **Fig. 22** of [Chapter 10, §10.1](10_engineering-practice.md#sec-10-1); here we focus on data-plane and control-plane boundaries around the tracker:

- **Data-plane tap (`X0` or `X_wpe` in Fig. 22(b)).** Localization and tracking use multichannel complex spectra before beamforming. `X0` follows per-microphone linear AEC, and `X_wpe` follows MIMO-WPE. The examples below compare the taps on synthetic two-microphone audio and a 15-mic LOCATA recording. A single-channel post-filter or narrow beamformer discards some inter-microphone evidence.
- **Direction output and control plane (`D` and `C_ctrl`)**: The tracker sends smoothed or extrapolated bearings, covariances, and timestamps via **`D`** to analytic beamformers without interfering in GSS mask iterations, while **`C_ctrl`** supplies VAD, far-end activity, and Double-Talk Detection (DTD).

Two control-plane safeguards are essential in commercial smart speakers, conference bars, and smart displays:

- **Loudspeaker residual-echo sector gating**: During loud far-end playback, even after linear AEC removes direct echo, speaker nonlinearities, enclosure vibration, and early reflections often leave coherent energy near the **fixed mechanical loudspeaker azimuth** $\theta_{\mathrm{spk}}$. Ungated peaks can hijack existing tracks; even if NIS Eq. (9-11) blocks them, consecutive rejected peaks entering track birth still spawn a confirmed "ghost track" at $\theta_{\mathrm{spk}}$. Combining far-end flag $I_{\mathrm{far}}\in\{0,1\}$, double-talk flag $I_{\mathrm{dt}}\in\{0,1\}$, and exclusion half-width $\tau_{\mathrm{spk}}$ with $\delta(z)=|\operatorname{wrap}_{180}(z-\theta_{\mathrm{spk}})|$, filter measurements **before association and birth**:

    $$\begin{aligned}
    \widetilde{Z}_t
    &=\begin{cases}
    \{z\in Z_t:\ \delta(z)>\tau_{\mathrm{spk}}\},&
    I_{\mathrm{far}}=1,\ I_{\mathrm{dt}}=0,\\
    Z_t,&\text{otherwise}.
    \end{cases}
    \end{aligned}\tag{9-41}$$

    During far-end-only playback, peaks inside the speaker sector are removed; once DTD signals near-end double-talk ($I_{\mathrm{dt}}=1$), the sector immediately opens so a person speaking directly in front of the device is not muted.

    **Field Insight (Why an Exclusion Sector Beats NIS Gating Alone)**: Imagine a smart speaker playing audio from $-45^\circ$ (exclusion half-width $10^\circ$) while a near-end user at $+20^\circ$ pauses. Without gating, residual $-45^\circ$ echo drags the $+20^\circ$ track more than $56^\circ$ off course to $-36.4^\circ$ in two steps, pulling the beam straight onto the loudspeaker. Single-track NIS gating ($\epsilon_\nu=422.5>9$) protects the $+20^\circ$ track, yet unclaimed $-45^\circ$ peaks flow into track birth and confirm a ghost track after $3$ frames; only pre-association sector gating Eq. (9-41) blocks both hijacking and ghost birth while unblocking immediately on double-talk (worked out in Exercise [E09-21](#e09-21)).

- **Audio-visual multimodal fusion: parallax calibration, Active Speaker Detection (ASD), and lag retrodiction**: Conference bars combining camera boxes with acoustic tracking (Vermaak et al., 2001, *Proc. IEEE ICCV*) must resolve three mismatches:

    1. **Camera–array extrinsics and near-field parallax**: For rotation $\mathbf{R}_{\mathrm{cm}}\in\mathrm{SO}(3)$ and translation $\vec{t}_{\mathrm{cm}}=\vec{p}_{\mathrm{mic}}-\vec{p}_{\mathrm{cam}}$, a source at range $r$ and array unit direction $\vec{u}_{\mathrm{A}}$ sits in camera coordinates at $\vec{p}_{\mathrm{C}}=\mathbf{R}_{\mathrm{cm}}(r\vec{u}_{\mathrm{A}}+\vec{t}_{\mathrm{cm}})$. Near-field parallax scales as $\|\vec{t}_{\mathrm{cm}}\|/r\ \mathrm{rad}$—a $15\ \mathrm{cm}$ baseline creates $\arctan(0.15)\approx 8.53^\circ$ parallax at $1\ \mathrm{m}$, exceeding typical DOA gates and requiring extrinsic calibration plus near-field depth compensation.
    2. **Lip-motion ASD and FOV blind-spot takeover**: Plain face boxes pull beams toward silent listeners; correlating lip motion with audio envelope produces visual speech activity $p_{\mathrm{lip}}$ for joint weighting. Outside the camera's horizontal Field of View (FOV), visual detectability drops strictly to $p_{D,v}(\theta)=0$, so Bernoulli Eq. (9-33) gives $r^+=r$ ("out of camera sight" does not mean "left the room"), letting acoustic DOA hold the track seamlessly.
    3. **Out-of-Sequence Measurements (OOSM) and lag retrodiction**: Acoustic DOA updates every 10–20 ms while vision lags by $\Delta t_{\mathrm{lag}}\in[30,150]\ \mathrm{ms}$. Replaying a short buffered window in capture-timestamp order equals joint Gaussian conditioning. Denoting prior mean $m_t^{\mathrm{prior}}$, variance $P_t^{\mathrm{prior}}$, joint observation vector $\vec{Z}$ with mean $\bar{\vec{Z}}$ and covariance $\mathbf{S}_Z$, and cross-covariance $\mathbf{C}$:

        $$\begin{aligned}
        \mathbf{K}_Z&=\mathbf{C}\mathbf{S}_Z^{-1},\qquad
        m_{t\mid Z}=m_t^{\mathrm{prior}}+\mathbf{K}_Z\bigl(\vec{Z}-\bar{\vec{Z}}\bigr),\\
        P_{t\mid Z}&=P_t^{\mathrm{prior}}-\mathbf{C}\mathbf{S}_Z^{-1}\mathbf{C}^\top.
        \end{aligned}\tag{9-42}$$

        Under zero-mean priors (Exercise [E09-15](#e09-15)), this simplifies to $m_{t\mid Z}=\mathbf{K}_Z\vec{Z}$. For local constant velocity with negligible short-window process noise, a lightweight alternative constructs one-step retrodictive matrix $\mathbf{H}_{\mathrm{retro}}$ mapping current state $\hat{\vec{s}}_t^a$ back to image exposure instant $t_1=t-\Delta t_{\mathrm{lag}}$:

        $$\begin{aligned}
        \mathbf{H}_{\mathrm{retro}}
        &=\mathbf{H}\mathbf{F}(-\Delta t_{\mathrm{lag}})
        =\begin{bmatrix}1&-\Delta t_{\mathrm{lag}}\end{bmatrix},\\
        \nu_{\mathrm{retro}}
        &=\operatorname{wrap}_{180}\!\bigl(z_v(t_1)
        -\mathbf{H}_{\mathrm{retro}}\hat{\vec{s}}_t^a\bigr).
        \end{aligned}\tag{9-43}$$

        The intuition behind Eq. (9-43) is direct: under constant velocity across a short lag, if current angle and rate are $\theta_t$ and $\dot{\theta}_t$, then stepping backward $\Delta t_{\mathrm{lag}}$ seconds to camera exposure time gives $\theta_{t_1}=\theta_t-\Delta t_{\mathrm{lag}}\dot{\theta}_t=[1,\ -\Delta t_{\mathrm{lag}}][\theta_t,\dot{\theta}_t]^\top$, turning the late face bearing into an unbiased linear measurement of current state $\hat{\vec{s}}_t^a$ without replaying history. When replay or retrodiction is unavailable, drop stale boxes safely rather than stamping them onto the current frame with $\mathbf{H}=[1,\ 0]$ (see Exercises [E09-15](#e09-15) and [E09-22](#e09-22)).

#### State Timestamps, Activity, and Track Lifecycle

To connect trackers and beamformers across asynchronous threads without subtle timing bugs, published track messages should separate these coordinate, clock, and probability fields explicitly:

| Published Track Field | Meaning and Units | Mandatory Consumer Checks |
|---|---|---|
| Coordinate Frame ID (`frame_id`) | Array, device, or world frame; angle zero reference and positive orientation | Match steering-vector convention; `frame_id` here is coordinate frame, *not* audio frame index |
| Audio Frame Index | Sequential index of the audio block used for localization | Useful for input replay/debugging; never a substitute for sample timestamps below |
| `measurement_time` | Sample timestamp represented by the localization measurement, such as the window center | Track separately from window completion and message arrival |
| `available_time` | Earliest time at which the analysis window is complete | Allow for the second half of the window if timestamps refer to its center |
| `state_time` | Epoch to which published state and covariance belong | May differ from `measurement_time` after prediction or smoothing; forward extrapolation starts *here* |
| `publish_time` | Wall/system timestamp when track message was published | Measures compute and scheduling latency |
| `apply_time` | Sample timestamp of the first audio block multiplied by new beam weights | Convert onto same clock domain as `state_time`; use matching device pose if array rotates |
| State & Covariance | Angle/angular velocity or position/velocity plus matching covariance | Units, dimension, circular innovation wrapping, confidence intervals |
| Voice Activity Probability | Evidence that target is vocalizing in current frame | Calibration, detection window, and silence-hold policy |
| Target Existence Probability | Probability that the tracked physical source remains present | Birth, survival, and missed-detection models; never substitute raw VAD directly |
| `track_id` & Lifecycle State | Birth, tentative, confirmed, retired/deleted rules and ID reuse policy | Local `track_id` never equates to permanent speaker identity |
| `last_update` / Validity Horizon | Timestamp of most recent real measurement update and max coasting budget | Hold, widen beam, or revert to search mode upon timeout |

At $30^\circ/\mathrm{s}$, a direction estimate that precedes beam application by $80\ \mathrm{ms}$ lags by $2.4^\circ$ if reused directly. Window completion marks data availability. The extrapolation interval is $t_{\mathrm{apply}}-t_{\mathrm{state}}$. If the producer already predicted to beam application and updated `state_time`, the remaining interval is zero. Propagate the covariance along with the state as in [E09-08](#e09-08).

A plane-wave example isolates the effect of a $40\ \mathrm{ms}$ timestamp mix-up. Use the eight-microphone ULA from Chapter 5 with $d=\lambda/2$ at $3\ \mathrm{kHz}$. The prescribed azimuth is $30^\circ$ at $t_{\mathrm{state}}$ and increases at $250^\circ/\mathrm{s}$. The message is published after $40\ \mathrm{ms}$, and the beam applies at $t_{\mathrm{state}}+80\ \mathrm{ms}$.

At $t_{\mathrm{apply}}$, true azimuth reaches $\theta=50^\circ$; mistaking $t_{\mathrm{pub}}$ for `state_time` extrapolates only $40\ \mathrm{ms}$ to $\theta_b=40^\circ$. Evaluating the $8$-mic delay-and-sum array factor magnitude:

$$\begin{aligned}
B(\theta,\theta_b)
&=\frac{1}{8}\left|\sum_{m=0}^{7}
e^{\mathrm{j}\pi m(\sin\theta-\sin\theta_b)}\right|,
\end{aligned}$$

gives $3\ \mathrm{kHz}$ target gains of **$-24.20\ \mathrm{dB}$** (no extrapolation, near a sidelobe null), **$-3.75\ \mathrm{dB}$** (wrongly extrapolating from `publish_time`, outside the $-3\ \mathrm{dB}$ mainlobe), and **$0\ \mathrm{dB}$** (accurate extrapolation from `state_time`).

More generally, a ULA of aperture $Md$ steered to $\theta_0$ has half-power beamwidth $\theta_{\mathrm{HPBW}}\approx 0.886\,\lambda/(Md\cos\theta_0)$ (rad), yielding the steering-lag tolerance:

$$\begin{aligned}
\omega_{\max}\Delta t_{\mathrm{ctrl}}
&\ll\frac{\theta_{\mathrm{HPBW}}}{2}
\approx 0.443\frac{\lambda}{Md\cos\theta_0}.
\end{aligned}$$

For $Md=4\lambda, \theta_0=50^\circ$, linear half-beamwidth is $\approx 9.9^\circ$; exact $\sin\theta$ asymmetry gives $9.11^\circ$ toward broadside and $11.35^\circ$ toward endfire (the $\theta_b=40^\circ$ beam's upper $-3\ \mathrm{dB}$ edge sits at $48.96^\circ$), explaining the $-3.75\ \mathrm{dB}$ drop. Larger apertures and higher frequencies suffer even steeper attenuation from timestamp errors.

#### From Active Measurements to Track Birth, Confirmation, and Deletion

A single-frame localization peak might be speech, a door slam, or a reflection. Production trackers filter transients via a **track lifecycle state machine**: unassociated peaks spawn **tentative tracks**, promote to **confirmed tracks** after accumulating enough gated hits, coast through brief pauses, and **retire/delete** once **measurement age** (time since the last valid gated measurement) exceeds the hold ceiling—assigning a brand-new `track_id` if someone speaks from that direction later.

Debuggers often confuse "remaining extrapolation step" with "measurement age." The table below lays out all five clock milestones for a $512$-sample window at $16\ \mathrm{kHz}$ (half-window $\approx 16\ \mathrm{ms}$) whose last valid detection centered at $1.000\ \mathrm{s}$:

| Clock Milestone | Example Reading | Physical Meaning and Relationship |
|---|---|---|
| Last valid measurement time $t_{\mathrm{last}}$ | $1.000\ \mathrm{s}$ | Window center of most recent gated DOA hit; never refreshed on missed frames |
| Full-window availability time $t_{\mathrm{avail}}$ | $1.016\ \mathrm{s}$ | Earliest causal instant when second half of window finishes capturing ($\approx 16\ \mathrm{ms}$ after center) |
| Current predicted state time $t_{\mathrm{state}}$ | $1.100\ \mathrm{s}$ | Epoch to which tracker kinematics have already coasted the state |
| Message publish time $t_{\mathrm{pub}}$ | $1.105\ \mathrm{s}$ | System clock when filter/prediction finishes writing to message bus |
| Beam apply time $t_{\mathrm{apply}}$ | $1.115\ \mathrm{s}$ | Instant new weights multiply audio: remaining extrapolation is just $t_{\mathrm{apply}}-t_{\mathrm{state}}=15\ \mathrm{ms}$, yet **measurement age** has reached $t_{\mathrm{apply}}-t_{\mathrm{last}}=115\ \mathrm{ms}$ |

Reading the bottom row settles the distinction: even though remaining extrapolation is only $15\ \mathrm{ms}$, the underlying acoustic evidence is already $115\ \mathrm{ms}$ old and must trigger timeout under a $100\ \mathrm{ms}$ blind-coasting spec (see [Chapter 10, Exercise E10-17](10_engineering-practice.md#e10-17)). We run this exact lifecycle state machine and its half-sample integer clock over 197 frames decoded from a synthetic two-mic PCM signal (Fig. 72) immediately after Fig. 39 in §9.5.

State machines and probabilistic updates must also separate three causes of "no associated measurement on frame $t$": **dropped audio packet**, **processed audio packet with zero peaks**, and **detected peak rejected by gating**. Case 1 had no observation opportunity and runs prediction only; Case 2 observed $\varnothing$ and multiplies existence or mode weights by $(1-p_D)$—for example, two modes at $[0.5,\ 0.5]$ with $p_D=[0.9,\ 0.1]$ shift to $[0.1,\ 0.9]$ on an empty detection, whereas a dropped packet leaves $[0.5,\ 0.5]$ unchanged (Exercises [E09-13](#e09-13) and [E09-18](#e09-18)).

Figure 22(b) provides two localization taps. First inspect Figure 157's dual-clock loop and slew-rate guardrail, then listen to the **Real Moving-Talker Clinic (G08)** to hear fixed-beam drop-off versus Kalman-tracked lock before comparing `X0` and `X_wpe` across synthetic two-mic and 15-mic LOCATA recordings.

![Figure 157: Dual-clock DOA–tracking–beamforming loop, four-state lifecycle machine, and slew-rate guard against transient interference](../figures_en/fig157_doa_track_beam_dual_clock.png)

Figure 157 highlights two deployment guardrails:

- **Panel (a)** connects the $100\ \mathrm{Hz}$ ($10\ \mathrm{ms}$) fast beamforming path with the $10\ \mathrm{Hz}$ ($100\ \mathrm{ms}$) slow localization-and-tracking block, passing rate-limited interpolated bearings $\hat{\theta}(t)$ back up to beam weight switching.
- **Panel (b)** links the four-state lifecycle (`Tentative → Confirmed ↔ Coasting → Deleted`) to steering protection: during a $2.2$–$3.0\ \mathrm{s}$ transient interference pulse, an unlimited beam jumps nearly $50^\circ$ off target, whereas gated, slew-limited tracking ($\omega_{\max}$) stays locked onto the true trajectory.

**Real-Voice Listening Clinic (G08 Moving-Talker Tracking Comparison)**: These three $16\ \mathrm{kHz}$, $4.0\ \mathrm{s}$, common-gain clips (LibriSpeech `test-clean` male speech plus OpenSLR 28 real room/steady noise) move a speaker linearly from $-48^\circ$ to $+48^\circ$ over $4\ \mathrm{s}$. Lower headphone volume first and listen to off-axis segments ($0$–$1.1\ \mathrm{s}$ and $2.9$–$4.0\ \mathrm{s}$), or open the [Multi-Target Source Tracking Lab](../assets/readme/lab/tracking-lab.html?lang=en) to test gating interactively:

| Listening Clip (G08 Shared Export Gain) | Measured SNR | Off-Axis Level / Tracking Error | What to Hear |
|---|---:|---|---|
| 1. [Single-Mic Moving Talker + Noise](../assets/real_audio_clinic/audio/g08_single_mic_moving.wav) | `2.00 dB` | Single-mic baseline | Real speech sweeps from $-48^\circ$ to $+48^\circ$ in steady ambient noise |
| 2. [Fixed $0^\circ$ Beamformer](../assets/real_audio_clinic/audio/g08_fixed_beam_0deg.wav) | `10.97 dB` | Off-axis target `−1.01 dB` | Crisp near $2\ \mathrm{s}$ broadside crossing; muffled level drop on start/end edges |
| 3. [GCC-PHAT + Kalman Tracked Beam](../assets/real_audio_clinic/audio/g08_tracked_kalman_beam.wav) | **`11.42 dB`** | Off-axis `−0.14 dB` · `RMSE = 6.09°` | Continuous Kalman steering keeps speech bright and steady end-to-end |

Turning to tap selection in Fig. 22(b): in the synthetic two-mic example with sparse reflections below, WPE after AEC improves the waveform score while localization and tracking errors rise slightly; in the 15-mic LOCATA recording, adding WPE after AEC more than halves both angular errors, showing why target-device tests must score waveforms and bearings together.

<a id="same-recording-front-end"></a>

#### Comparing enhancement and localization on one two-microphone recording

Start with the two-mic sparse-reflection experiment ([source](../codes/chapters/ch00/cross_chapter/front_end_recording.py)): running the command below synthesizes six seconds of $8\ \mathrm{kHz}$ two-channel 16-bit PCM and decodes it before every stage:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.front_end_recording
```

Two artificial broadband near-end sources carry distinct envelopes—one moves on the right from $18^\circ$ to $42^\circ$, the other stays on the left at $-32^\circ$—alongside playback echo and three sparse reflections delayed by $\approx 32, 56, 80\ \mathrm{ms}$. During the initial $1\ \mathrm{s}$ near-end silence, a $32$-tap NLMS filter learns each mic's echo path and freezes weights; the AEC residual enters a $256$-point STFT (hop $64$), testing both tapping **`X0` (after AEC)** directly for localization and tapping **`X_wpe` (after 2-mic WPE)**.

SRP-PHAT scans $0^\circ$–$60^\circ$ every $16$ frames, feeding a Kalman tracker that steers a delay-and-sum beamformer, while a parallel branch feeds `X_wpe` and activity intervals to Chapter 8's guided separator.

| First microphone or separated output | Right-source SI-SDR (dB) | Left-source SI-SDR (dB) |
|---|---:|---:|
| Original first-microphone mixture | −7.73 | −6.51 |
| First microphone after AEC | −3.31 | −1.91 |
| First microphone after AEC and WPE | −2.35 | −0.82 |
| Activity-guided separation after AEC and WPE | 0.54 | 4.13 |

Over $[2,5.5)\ \mathrm{s}$, linear AEC suppresses known echo energy by $38.49\ \mathrm{dB}$, and adding WPE raises the tracked delay-and-sum beamformer's right-source SI-SDR from $-1.83\ \mathrm{dB}$ to $-0.72\ \mathrm{dB}$. Across the $38$ observation centers, however, right-source direction RMSE moves the opposite way: tapping **`X0` (AEC only)** yields $15.94^\circ$ raw ($16.17^\circ$ tracked), whereas tapping **`X_wpe` (AEC + WPE)** increases it slightly to $17.86^\circ$ ($18.06^\circ$ tracked).

With only two microphones and sparse reflections, short-tap WPE improves enhancement clarity while perturbing inter-channel bearing phase slightly—precisely why Fig. 22(b) keeps the optional **`X0` pre-WPE tap** available for localization. Adding `--blind` (with pinned `ssspy` from [Chapter 8](08_speech-separation.md#sec-8-7)) runs $20$-iteration blind AuxIVA, raising best-matched mean SI-SDR from $-1.64\ \mathrm{dB}$ (AEC only) to $2.90\ \mathrm{dB}$ (AEC + WPE), though output slots swap and still need external identity tracking.

<a id="locata-dicit-front-end"></a>

#### Echo, dereverberation and tracking in one two-loudspeaker recording

Now compare the two taps on a real-room recording using **LOCATA Development Set Task 2, Recording 1 (DICIT 15-mic array)**—two stationary loudspeakers playing VCTK speech (ODC Attribution 1.0; [LOCATA data](https://zenodo.org/records/3630471) · [Recording notes](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf) · [Chapter 5 comparison](05_beamforming.md#locata-estimated-steering)).

Loudspeaker 3 serves as near-end target A (optical truth $33.64^\circ$, used for scoring only) and Loudspeaker 4 as far-end playback B ($17.70^\circ$), using B's digital playback track as the echo reference (located upstream of the loudspeaker, distinct from a hardware electrical loopback). Resampling to $16\ \mathrm{kHz}$ partitions the take into five clear single-talk and double-talk windows:

| Time (s) | What the microphones hear | Use |
|---|---|---|
| $[2.65,2.85)$ | A only | Align A ($938$-sample delay), initialize SRP-PHAT at $34^\circ$, and identify A's separation slot |
| $[2.91,3.10)$ | A only | Check near-end target preservation independently |
| $[3.48,3.94)$ | B only | Align B ($936$-sample delay) and fit $15$ $1024$-tap echo filters |
| $[4.08,4.68)$ | B only | Measure held-out echo reduction (ERLE) |
| $[4.90,5.70)$ | A and B together | Compare waveform SI-SDR and tracking RMSE across all four routes |

First confirm the linear AEC baseline: on B's held-out window, ERLE reaches $7.69\ \mathrm{dB}$ at Mic 7 with a $15$-mic median of $5.46\ \mathrm{dB}$ ($2.28$–$7.71\ \mathrm{dB}$); on A's held-out window, the amplitude of Mic 7 projected onto the aligned A reference changes by $-0.04\ \mathrm{dB}$. This measures the component along the reference and does not capture distortion orthogonal to it. During double talk, total 15-mic energy drops by $1.15\ \mathrm{dB}$ (combining A and B without separating their individual changes).

Next compare "Raw / AEC only / WPE only / AEC then WPE" over the double-talk window. WPE uses all $15$ mics ($512$-point STFT, hop $128$, delay $3$ frames, $5$ taps, $2$ iterations); blind AuxIVA reads Mics 7 and 5 for $20$ iterations, identifies A's slot from A single-talk energy, and derives a TF power-share mask (keeping bins with $\ge 50\%$ A share for localization and applying continuous shares to the beamformer).

| Input | Mic 7 | Fixed initial angle | Tracked angle | Masked and tracked |
|---|---:|---:|---:|---:|
| Raw | −2.68 | 0.05 | −0.98 | −1.18 |
| AEC only | −0.37 | 1.20 | 1.03 | −5.16 |
| WPE only | 0.05 | 2.15 | 1.32 | −5.03 |
| AEC then WPE | 4.40 | 4.21 | 4.39 | 4.02 |

| Input | Sector peak error | Kalman track error | Masked Kalman track error |
|---|---:|---:|---:|
| Raw | 16.98° | 15.32° | 16.17° |
| AEC only | 8.54° | 5.25° | 2.10° |
| WPE only | 15.77° | 13.27° | 4.61° |
| AEC then WPE | 3.85° | 2.13° | 2.02° |

Reading both tables together contrasts sharply with the 2-mic sparse-reflection case:

1. **Localization in this LOCATA recording**: The search spans $22^\circ$ on either side of the initial estimate at $+34^\circ$, giving $[12^\circ,56^\circ]$. On raw audio, the sector peak often falls toward playback source B at $17.7^\circ$ ($16.98^\circ$ raw, $15.32^\circ$ Kalman). Linear AEC halves DOA error to $8.54^\circ$ (Kalman $5.25^\circ$), and adding 15-mic WPE—tapping **`X_wpe`** in Fig. 22(b)—cuts sector-peak error in half again to **$3.85^\circ$** and Kalman error to **$2.13^\circ$**, while boosting tracked-beam SI-SDR to **$+4.39\ \mathrm{dB}$**.
2. **Waveform fidelity vs. separation-mask trade-off**: Under WPE only, the slot chosen during A single talk drifts in double talk ($-9.54\ \mathrm{dB}$ vs. $-1.23\ \mathrm{dB}$ on slot 2), so masking shrinks track error from $13.27^\circ$ to $4.61^\circ$ while collapsing beam SI-SDR to $-5.03\ \mathrm{dB}$. Even on the best AEC + WPE route, masking trims track error slightly ($2.13^\circ\to 2.02^\circ$) at a small waveform cost ($4.39\to 4.02\ \mathrm{dB}$), so keeping the unmasked linear beam path is preferable when speech fidelity is paramount.

Additional protocol details: best-matched two-voice AuxIVA mean SI-SDR is $-9.51\ \mathrm{dB}$ raw and $-3.95\ \mathrm{dB}$ after WPE alone; angle errors average $12$ eight-frame SRP-PHAT blocks in double talk (first block centered at $4.948\ \mathrm{s}$, ready at $4.992\ \mathrm{s}$ to steer the STFT frame centered at $4.992\ \mathrm{s}$); WPE and AuxIVA run offline over the full take.

To reproduce locally, download LOCATA `dev.zip`, prepare `ssspy` per [Chapter 8](08_speech-separation.md#sec-8-7), ensure `ffmpeg` is installed, and run ([source](../codes/chapters/ch00/cross_chapter/locata_dicit_front_end.py) · [report](../codes/chapters/ch09/reports/locata_dicit_front_end.json); add `--wav-dir /tmp/locata-front-end-wav` for six shared-gain listening WAVs, lowering volume before playback):

```bash
unzip dev.zip 'dev/task2/recording1/dicit/*' \
  'dev/task2/recording1/benchmark2/position_source_loudspeaker*.txt' \
  -d /tmp/locata-front-end
.venv/bin/python -m codes.chapters.ch00.cross_chapter.locata_dicit_front_end \
  /tmp/locata-front-end
```

<a name="sec-9-5"></a>

### 9.5 Two-Microphone Free-Field Moving-Source Audio and Propagation Ground Truth

> **Scope and Reproducibility Note**: The two free-field two-microphone audio sets in this section are synthesized from deterministic kinematic propagation models to verify retarded emission times, GCC-PHAT localization, Kalman dropout coasting, and single-slot lifecycle clock boundaries by hand; they do not include room reverberation or natural human maneuvers (for real-room multichannel evaluation, see §9.4's LOCATA experiment). Complete scripts, random seeds, and asset contracts are archived in the [Exercises and Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

#### Emission Time Versus Reception Time

Lower playback volume before listening. Earlier perceptual panning demos modulated left/right channel gains without physical inter-microphone propagation delays:

- [Amplitude-panned listening demo](../codes/chapters/ch09/audio/tracking_pan.wav)

To verify retarded propagation times and Doppler phase shifts firsthand on physical array waveforms, this section provides standalone free-field synthesized samples (parameters, shared export gain, and ground-truth checkpoints live in the [free-field moving-audio manifest](../codes/chapters/ch09/moving_audio/MANIFEST.json)):

- [Original two-tone source](../codes/chapters/ch09/moving_audio/source.wav)
- [Two-mic output fixed at starting position](../codes/chapters/ch09/moving_audio/static_array.wav)
- [Two-mic output moving linearly](../codes/chapters/ch09/moving_audio/moving_array.wav)

Geometry and sampling setup: $f_s=16\ \mathrm{kHz}$, duration $2\ \mathrm{s}$; two omnidirectional microphones placed along the $x$-axis at $\vec{m}_0=(-0.05,0)\ \mathrm{m}$ and $\vec{m}_1=(0.05,0)\ \mathrm{m}$ ($0.1\ \mathrm{m}$ spacing). The source begins at $\vec{p}_0=(-0.8,1.5)\ \mathrm{m}$ and travels rightward parallel to the array at constant velocity $\vec{v}=(0.8,0)\ \mathrm{m/s}$, with sound speed $c=343\ \mathrm{m/s}$.

Moving-source modeling hinges on distinguishing **acoustic emission time $u$** from **microphone-$m$ reception sample time $t$**. Under a low-Mach spherical $1/r$ spreading model, each discrete reception instant $t$ requires inverting its retarded emission time $u$:

$$\begin{aligned}
r_m(u)&=\|\vec{p}_0+\vec{v}u-\vec{m}_m\|,\\
t&=u+r_m(u)/c,\\
x_m(t)&=\frac{1\ \mathrm{m}}{r_m(u)}s(u).
\end{aligned}\tag{9-44}$$

**Closed-form quadratic solution for retarded emission time $u$.** For a given reception instant $t$, let $\vec{d}_m=\vec{p}_0-\vec{m}_m$ denote the initial vector from mic $m$ to the source at $u=0$, so $\vec{p}_0+\vec{v}u-\vec{m}_m=\vec{d}_m+\vec{v}u$. Causality requires emission prior to reception ($u\le t$), so writing $c(t-u)=\|\vec{d}_m+\vec{v}u\|\ge 0$ and squaring both sides yields:

$$\begin{aligned}
c^2(t^2-2tu+u^2)&=\|\vec{d}_m\|^2+2(\vec{d}_m^\top\vec{v})u+\|\vec{v}\|^2u^2,\\
(c^2-\|\vec{v}\|^2)u^2&-2\bigl(c^2t+\vec{d}_m^\top\vec{v}\bigr)u\\
&\quad +\bigl(c^2t^2-\|\vec{d}_m\|^2\bigr)=0.
\end{aligned}$$

Set $A=c^2-\|\vec{v}\|^2$, $B=c^2t+\vec{d}_m^\top\vec{v}$, and $C=c^2t^2-\|\vec{d}_m\|^2$. For any subsonic source ($\|\vec{v}\|<c$), the leading coefficient is positive ($A>0$, upward parabola), and evaluating $Q(u)=Au^2-2Bu+C$ at $u=t$ gives $Q(t)=-\|\vec{d}_m+\vec{v}t\|^2\le 0$.

Hence $t$ always lies between the two real roots ($u_-\le t\le u_+$): the larger root $u_+>t$ is the spurious non-causal "advanced" branch $c(t-u)=-r_m(u)$ introduced by squaring, so **causality ($u\le t$) uniquely selects the smaller root**:

$$\begin{aligned}
u&=\frac{B-\sqrt{B^2-AC}}{A}.
\end{aligned}$$

Checking the stationary limit $\vec{v}=\vec{0}$: $A=c^2$, $B=c^2t$, and $\sqrt{B^2-AC}=c\|\vec{d}_m\|$, so the smaller root yields $u=t-\|\vec{d}_m\|/c$, matching fixed propagation delay exactly.

Source waveform $s(u)$ superposes $220\ \mathrm{Hz}$ and $320\ \mathrm{Hz}$ tones with a $20\ \mathrm{ms}$ onset fade-in, exported across all three WAVs at one shared gain. Differentiating $t=u+r_m(u)/c$ with respect to $u$ and letting $\vec{n}_m(u)$ denote the unit vector from mic $m$ toward $\vec{p}(u)$ gives instantaneous time dilation:

$$\begin{aligned}
\vec{n}_m(u)&=\frac{\vec{p}_0+\vec{v}u-\vec{m}_m}{r_m(u)},\\
r'_m(u)&=\vec{n}_m(u)^\top\vec{v},\\
\frac{\mathrm{d}t}{\mathrm{d}u}&=1+r'_m(u)/c,\\
\frac{\mathrm{d}u}{\mathrm{d}t}&=\frac{1}{1+r'_m(u)/c}.
\end{aligned}\tag{9-45}$$

Subsonic speed ($|r'_m(u)|\le\|\vec{v}\|<c$) guarantees $\mathrm{d}t/\mathrm{d}u>0$ and a unique inverse $u(t)$. For a single emitted sinusoid $s(u)=\cos(2\pi f_0 u)$, the received wave is $\cos\bigl(2\pi f_0 u(t)\bigr)$; differentiating its instantaneous phase with respect to reception time $t$ and dividing by $2\pi$ yields the Doppler-shifted frequency $f_{\mathrm{rx}}(t)=\frac{1}{2\pi}\frac{\mathrm{d}}{\mathrm{d}t}[2\pi f_0 u(t)]=f_0\,\mathrm{d}u/\mathrm{d}t=f_0/[1+r'_m(u)/c]$: approaching broadside ($r'_m(u)<0$) nudges pitch slightly higher, while receding ($r'_m(u)>0$) lowers it slightly (Mach number here is $\approx 0.00233$; for high-Mach convective monopole factors, see [Kayser & Dragna, 2026](https://acoustique.ec-lyon.fr/publi/kayser_applacoust26.pdf)).

Ground-truth checkpoints are logged every $160$ samples ($10\ \mathrm{ms}$; generator in the [moving-source synthesis script](../codes/chapters/ch09/examples/moving_source_audio.py)):

- **Azimuth sweep**: Starting at $(-0.8,1.5)\ \mathrm{m}$ ($u=0\ \mathrm{s}$) gives $\theta_0\approx -28.07^\circ$; $u=0.99\ \mathrm{s}$ passes near broadside at $-0.31^\circ$; $u=1.99\ \mathrm{s}$ reaches $+27.83^\circ$.
- **Signed TDOA flip**: Defining same-wavefront delay $\tau_{1-0}(u)=[r_1(u)-r_0(u)]/343$: starting on the left gives $\tau_{1-0}(0)\approx +0.1372\ \mathrm{ms}$ ($+2.19$ samples, mic 1 lagging); finishing on the right flips sign to $\tau_{1-0}(1.99)\approx -0.1361\ \mathrm{ms}$ ($-2.18$ samples), illustrating why localizers should preserve TDOA sign.

Note that this manifest column records same-wavefront delays by emission time $u$, whereas receivers slice fixed reception windows $t$. For real reverberant human-motion benchmarking, LOCATA Task 3 (static array, moving speaker; [Evers et al., 2020](https://doi.org/10.1109/TASLP.2020.2990485)) provides aligned dev-set position truth.

#### End-to-End Closed Loop from Noisy Two-Mic PCM Waveforms to Localization and Tracking

Next we run the complete closed loop—"**noisy two-mic PCM waveform $\to$ RMS energy gating $\to$ GCC-PHAT localization $\to$ Kalman filtering & silence coasting**"—archived with per-frame logs in the [tracking-audio manifest](../codes/chapters/ch09/tracking_audio/MANIFEST.json) and core implementation in the [two-mic waveform tracking module](../codes/chapters/ch09/core/tracking_audio.py). Lower playback volume before listening:

- [Source reference: 32-tone harmonic stack with one pause](../codes/chapters/ch09/tracking_audio/source.wav)
- [Noisy two-mic received array signal after moving propagation](../codes/chapters/ch09/tracking_audio/array_noisy.wav)

**Signal synthesis and pause design.** Geometry, trajectory, and sound speed match the previous subsection ($16\ \mathrm{kHz}$, $2\ \mathrm{s}$). To provide rich broadband phase cues for GCC-PHAT, the source sums $32$ equal-amplitude tones from $300$ to $3400\ \mathrm{Hz}$ at $100\ \mathrm{Hz}$ steps (amplitude $1/\sqrt{32}$ each), using fixed random seed `9001` for $32$ uniform initial phases and independent Gaussian sensor noise on both channels (pre-export std $0.01$).

Both ends carry $20\ \mathrm{ms}$ linear fades, with a simulated mid-utterance pause on the emission axis: linear fade-out over $0.80$–$0.82\ \mathrm{s}$, zero silence over $0.82$–$1.08\ \mathrm{s}$, and linear fade-in over $1.08$–$1.10\ \mathrm{s}$. Both WAVs share one export gain ($\approx 0.4023$) scaling global peak to $0.7$ before 16-bit PCM quantization; localization and tracking read strictly from the decoded 16-bit PCM file without peeking at the clean source or position truth.

**Per-frame RMS gating and GCC-PHAT localization.** Window length $N_w=512$ and hop $160$ ($10\ \mathrm{ms}$) slice $32{,}000$ samples into $\lfloor(32000-512)/160\rfloor+1=197$ complete frames.

Each frame checks unwindowed two-channel RMS amplitude: referred to pre-export scale, only frames with $\mathrm{RMS}>0.04$ run localization while quieter frames mark a dropout. Active frames multiply by a symmetric Hann window and call Chapter 4's `gcc_phat(ch1, ch0)` with parabolic sub-sample interpolation inside $|\tau|\le 0.1/343\ \mathrm{s}$, mapping to azimuth via the far-field plane-wave relation:

$$\begin{aligned}
\theta^{\mathrm{obs}}
&=\arcsin\!\left(-\frac{343\,\tau_{1-0}}{0.1}\right).
\end{aligned}$$

Any interpolated delay nudging outside $[-1,1]$ marks a dropout rather than clipping to $\pm 90^\circ$. Two mics along the $x$-axis share front–back mirror symmetry; principal $\arcsin\in[-90^\circ,90^\circ]$ selects the $+y$ forward half-plane where the source travels.

**Kalman parameters and state timeline.** The first valid azimuth $z_0$ initializes $[z_0,\ 0]^\top$ and $\mathbf{P}_0=\operatorname{diag}(4,\ 400)$; subsequent frames step $h=0.01\ \mathrm{s}$ via Eqs. (9-3)–(9-4) with $q=100\ \mathrm{deg}^2/\mathrm{s}^3$ in Eq. (9-13), updating at $R=4\ \mathrm{deg}^2$ on active frames and coasting on dropouts (the $352$-sample overlap correlates adjacent errors; see Eq. (9-12) and Exercise [E09-17](#e09-17)).

For a $512$-sample reception window starting at zero-based sample $n_0$, its geometric center sits at $n_0+255.5$ while full-window causal availability arrives at $n_0+512$:

$$\begin{aligned}
t_{\mathrm{state}}&=\frac{n_0+255.5}{16000},\\
t_{\mathrm{available}}&=\frac{n_0+512}{16000},\\
\Delta t&=t_{\mathrm{available}}-t_{\mathrm{state}}
=16.03125\ \mathrm{ms}.
\end{aligned}\tag{9-46}$$

Window-center state thus lags causal capture completion by $\approx 16.03\ \mathrm{ms}$ before FFT or scheduling latency. A tiny $N_w=4$ window clarifies why the center ends in `.5` while availability is integer $N_w$: zero-based samples $\{0,1,2,3\}$ average to midpoint $(0+1+2+3)/4=1.5=(N_w-1)/2$, whereas completing sample $3$ (each occupying one sample period) makes the full block available at $4/f_s$, a gap of $4-1.5=2.5$ samples; scaling to $N_w=512$ gives $(512-255.5)/16000=16.03125\ \mathrm{ms}$. Ground-truth evaluation angles invert retarded emission arriving at the array center at $t_{\mathrm{state}}$. The manifest tracks `state_time_s`, `measurement_time_s`, and `last_valid_measurement_time_s`: state-axis age is `state_time_s - last_valid_measurement_time_s`, whereas real-time hardware checks timeout via `available_time_s - last_valid_measurement_time_s`.

![Figure 39: Waveform localization and Kalman tracking on a noisy moving source](../figures_en/fig39_tracking_audio.png)

Walking through the three panels of Fig. 39 from disk 16-bit PCM processing—all horizontal axes aligned to window-center `state_time`, with the central gray band marking the $24$ RMS-gated silent frames spanning $0.83596875$–$1.06596875\ \mathrm{s}$:

- **Panel (a) (True azimuth, GCC-PHAT observations, and KF track)**: Dots show raw GCC-PHAT readings over the $173$ active frames fluctuating by $\approx 2^\circ$–$3^\circ$; the dashed red Kalman track smooths high-frequency jitter and bridges the gray silent gap smoothly on pre-pause velocity slope.
- **Panel (b) (Angle variance $P_{11}$ evolution)**: Initializing at $4\ \mathrm{deg}^2$, active updates rapidly compress variance to steady state; upon entering the gray gap, unanchored angle variance rises almost quadratically—signaling eroding confidence to downstream beam controllers—before dropping back upon re-acquisition.
- **Panel (c) (Sub-sample TDOA comparison)**: True retarded TDOA matches parabolic GCC-PHAT peaks smoothly from $+2.19$ samples on the left through zero to $-2.18$ samples on the right.

Quantifying tracking accuracy over frame subset $\mathcal{I}$ via wrapped circular RMSE ($e_k=\operatorname{wrap}_{180}(\hat{\theta}_k-\theta_k)$):

$$\begin{aligned}
\mathrm{RMSE}_{\mathcal{I}}
&=\sqrt{\frac{1}{|\mathcal{I}|}\sum_{k\in\mathcal{I}}e_k^2}.
\end{aligned}\tag{9-47}$$

The $197$ total frames split into $173$ active frames ($1$ initialization + $172$ updates) and $24$ silent coasting frames. Across those $173$ active frames, Kalman filtering cuts raw GCC-PHAT PCM RMSE from $2.82^\circ$ down to $1.15^\circ$; the $24$ silent frames achieve $0.35^\circ$ RMSE because our source crosses broadside at constant velocity matching the motion model (if a talker stops or reverses mid-pause, coasting error climbs steeply; full four-decimal PCM vs. float comparisons and frame-count checks appear in Exercise [E09-16](#e09-16)).

#### Single-Slot Lifecycle and Clock Boundaries on the Two-Mic PCM Recording

Now run §9.4's track lifecycle state machine directly on the exact same $197$-frame 16-bit two-mic PCM recording just constructed (frames 0–81 and 106–196 active, frames 82–105 silent) to observe how causal availability clocks and offline window-center clocks diverge at the retirement threshold.

A causal tracker makes detection and lifecycle decisions only at full-window availability $t_{\mathrm{avail}}$, while the observation evidence belongs to window center $t_{\mathrm{last}}$ (not refreshed during dropouts). For an even window $N_w=512$ covering $n_0,\ldots,n_0+511$, the geometric center falls at half-sample index $n_0+(N_w-1)/2=n_0+255.5$.

Multiplying every sample index by $2$ defines an exact **half-sample integer clock** running at $2f_s$ ticks per second ($32{,}000\ \mathrm{ticks/s}$ at $16\ \mathrm{kHz}$), turning $255.5\times 2$ into exact integer $511$ and eliminating `.5` floating-point ambiguity. For window start $n_0$, length $N_w$, last active start $n_\ell$, and timeout $T_{\max}$ ($0.20\ \mathrm{s}\Rightarrow a_{\max}=6400$), integer ticks and age $a_k$ are:

$$\begin{aligned}
k_{\mathrm{state}}&=2n_0+N_w-1,\\
k_{\mathrm{avail}}&=2(n_0+N_w),\\
k_{\mathrm{last}}&=2n_\ell+N_w-1,\\
a_k&=k_{\mathrm{avail}}-k_{\mathrm{last}},\\
a_{\max}&=T_{\max}(2f_s).
\end{aligned}\tag{9-48}$$

Retirement becomes the exact integer inequality $a_k>a_{\max}$ (retaining on equality), and each frame **checks timeout retirement before processing new measurements**, preventing the first post-silence peak from reviving an expired `track_id`. With $3$ consecutive hits to confirm, $T_{\max}=0.20\ \mathrm{s}$, and non-reused monotonic IDs, causal availability spawns tentative `ID 1` at frame $0$ ($0.032\ \mathrm{s}$), confirms at frame $2$ ($0.052\ \mathrm{s}$), retires at frame $100$ ($1.032\ \mathrm{s}$), and then spawns `ID 2` at frame $106$ ($1.092\ \mathrm{s}$) before re-confirming at frame $108$ ($1.112\ \mathrm{s}$; full tick-by-tick arithmetic and offline-clock comparison in [E09-19](#e09-19)).

![Figure 72: Disk two-mic PCM detections and single-slot tentative, confirmed, and retired states across two clock conventions](../figures_en/fig72_tracking_lifecycle.png)

Inspecting all three panels of Fig. 72 (demo in the [lifecycle demo script](../codes/chapters/ch09/examples/tracking_lifecycle_demo.py)) ties the lifecycle state machine together:

- **Top panel (a)** overlays the same disk two-mic PCM GCC-PHAT detections from Fig. 39, the $24$-frame gray silent dropout region, and the continuous Kalman reference track;
- **Middle panel (b)** traces the discrete single-slot staircase from first causal availability $0.032\ \mathrm{s}$ through `Tentative ID 1` $\to$ `Confirmed ID 1` $\to$ `No Track` $\to$ `Tentative ID 2` $\to$ `Confirmed ID 2`, showing why even the same speaker resuming along the same path after a $0.26\ \mathrm{s}$ pause splits into two local IDs under bearing-and-energy gating;
- **Bottom panel (c)** compares measurement age under the causal full-window clock (retiring at frame $100$, $1.032\ \mathrm{s}$) and the offline window-center clock (retiring at frame $102$, $1.052\ \mathrm{s}$) against the $0.20\ \mathrm{s}$ threshold, isolating the $2$-frame shift caused by the $\approx 16\ \mathrm{ms}$ half-window capture delay. The state machine expects a complete frame stream at `hop_samples=160` including missing-observation rows, so skipped frames do not turn isolated distant peaks into three consecutive hits.

<a name="sec-9-6"></a>

### 9.6 Exercises

This chapter provides $23$ reproducible exercises (`E09-01`–`E09-23`) plus $4$ cross-module conceptual self-checks at the end. For progressive study, the table below groups all exercises into two tiers:

| Tier | Exercise Range | Core Skills Practiced |
|---|---|---|
| **Tier 1 · Fundamentals & Core Derivations** | [E09-01](#e09-01)–[E09-09](#e09-09) | Time units in seconds, $\pm 180^\circ$ wrapping and NIS gating, particle weighting and systematic resampling, continuous vs. discrete $\mathbf{Q}$, crossing tracks, `publish_time` vs. `state_time`, IMM spread of means |
| **Tier 2 · ★ Advanced Derivations, PCM Waveforms & Cross-Chapter Extensions** | [E09-10](#e09-10)–[E09-23](#e09-23) + Self-Checks | EKF/UKF boundaries, antipodal circular means and log-weights, PHD vs. Bernoulli, OSPA/GOSPA, RTS smoothing and OOSM, disk two-mic PCM clocks and lifecycle, correlated measurements and scale null space, complete IMM log-likelihood, 3-D spherical vMF, residual-echo gating, audio-visual retrodiction, JPDA vs. GNN |

#### Implementation Notes and Reproducibility Scope

Tier 1 exercises execute via `codes.chapters.ch00.cross_chapter.exercises_enhancement` (E09-01–E09-05), `codes.chapters.ch09.tracking_crossing_dropout_demo` (E09-06), the [tracking-timing exercise module](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py) (E09-07–E09-08), and the [enhancement-structure exercise module](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py) (E09-09); Tier 2 exercises E09-10–E09-23 run uniformly via `.venv/bin/python -m codes.chapters.ch09.chapter09_experiments` (full index in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a id="e09-01"></a>

#### E09-01: Switching Units from "Per Frame" to "Per Second"

Initial state $[30^\circ,5^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\operatorname{diag}(4,1)$; predict every $0.1\ \mathrm{s}$ using pre-discretized $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$ across two consecutive dropouts.

**Solution**: With $\mathbf{F}=\begin{bmatrix}1&0.1\\0&1\end{bmatrix}$, angle advances $5\times 0.1=0.5^\circ$ per step to $[30.5,\ 5]^\top$ and $[31.0,\ 5]^\top$ (forgetting $\Delta t=0.1$ would mis-extrapolate to $40^\circ$). Equation (9-4) yields:

$$\begin{aligned}
\mathbf{P}_1^-&=\begin{bmatrix}4.11&0.1\\0.1&1.01\end{bmatrix},\\
\mathbf{P}_2^-
&=\begin{bmatrix}4.2401&0.201\\0.201&1.02\end{bmatrix}.
\end{aligned}$$

Whenever hop duration changes, re-integrate $\mathbf{Q}$ from the continuous-time model (Exercise [E09-04](#e09-04)).

<a id="e09-02"></a>

#### E09-02: Which Way Should the State Update Across ±180°?

Predicted azimuth $+179^\circ$, measured azimuth $-179^\circ$, predicted and measurement variances both $1\ \mathrm{deg}^2$, zero angle–velocity cross-covariance. Find updated azimuth and variance.

**Solution**: Raw difference $-358^\circ$ wraps via Eq. (9-8) to shortest innovation $\nu=+2^\circ$. Scalar gain $K_1=1/(1+1)=0.5$ advances $+179^\circ+0.5\times 2^\circ=+180^\circ$, normalizing into $[-180^\circ,180^\circ)$ as $-180^\circ$, with posterior variance $(1-0.5)\times 1=0.5\ \mathrm{deg}^2$. Note this circular wrap applies to $360^\circ$ arrays, not bounded endfire sectors.

<a id="e09-03"></a>

#### E09-03: Effective Sample Size and Systematic Resampling CDF Indices

Four particles carry normalized weights $[0.1,\ 0.2,\ 0.6,\ 0.1]$ with resampling threshold $N/2=2$. Check whether threshold triggers resampling; then force systematic resampling at offset $u_0\approx 0.159240$ and tooth spacing $0.25$, listing zero-based ancestor indices.

**Solution**: Sum of squared weights $0.01+0.04+0.36+0.01=0.42$ gives $N_{\mathrm{eff}}=1/0.42\approx 2.381>2$ via Eq. (9-29), skipping resampling under threshold gating.

Cumulative sums $[0.1,\ 0.3,\ 0.9,\ 1.0]$ met by comb teeth $0.15924,0.40924,0.65924,0.90924$ (`numpy.random.default_rng(0)` draw divided by $4$) pick zero-based ancestors `[1, 2, 2, 3]`, resetting weights to $0.25$ (compare [Stone Soup's resampling tutorial](https://stonesoup.readthedocs.io/en/v1.5/auto_tutorials/sampling/ResamplingTutorial.html)).

<a id="e09-04"></a>

#### E09-04: Both Are Called "White Noise"—Why Do Their $Q$ Matrices Differ?

For state $[\theta,\dot{\theta}]^\top$ ($\mathrm{deg}$, $\mathrm{deg/s}$) and step $\Delta t=0.1\ \mathrm{s}$, derive and compare numerically: (1) continuous-time white angular acceleration of PSD intensity $q=2\ \mathrm{deg}^2/\mathrm{s}^3$; (2) piecewise-constant discrete white angular acceleration held constant across each frame with variance $\sigma_a^2=4\ \mathrm{deg}^2/\mathrm{s}^4$.

**Solution**: Under continuous white acceleration, an impulse at remaining time $u\in[0,\Delta t]$ propagates via $[u,\ 1]^\top$; integrating the outer product yields Eq. (9-13):

$$\begin{aligned}
\mathbf{Q}_c
&=q\int_0^{\Delta t}
\begin{bmatrix}u^2&u\\u&1\end{bmatrix}\mathrm{d}u
=q\begin{bmatrix}
\Delta t^3/3&\Delta t^2/2\\
\Delta t^2/2&\Delta t
\end{bmatrix}
\approx\begin{bmatrix}0.000667&0.01\\0.01&0.2\end{bmatrix}.
\end{aligned}$$

Under piecewise-constant acceleration $a$, angle shifts by $\frac{1}{2}a\Delta t^2$ and velocity by $a\Delta t$ along $\vec{G}=[\Delta t^2/2,\ \Delta t]^\top=[0.005,\ 0.1]^\top$, giving $\mathbf{Q}_d=\sigma_a^2\vec{G}\vec{G}^\top=[0.0001,0.002;\ 0.002,0.04]$ with units $\mathrm{deg}^2$, $\mathrm{deg}^2/\mathrm{s}$, and $\mathrm{deg}^2/\mathrm{s}^2$.

Notice $q$ and $\sigma_a^2$ have different dimensions ($\mathbf{Q}_c$ is rank $2$, single-step $\mathbf{Q}_d$ is rank $1$); distinguish `Q_continuous_white_noise()` from `Q_discrete_white_noise()` in libraries such as [FilterPy's discretization module](https://filterpy.readthedocs.io/en/latest/_modules/filterpy/common/discretization.html).

<a id="e09-05"></a>

#### E09-05: How Does Circular Innovation Wrapping Affect NIS Gating?

Predicted azimuth $+179^\circ$, measured azimuth $-179^\circ$, total innovation variance $S=4\ \mathrm{deg}^2$, NIS gate threshold $9$. Compare naive subtraction versus wrapped gating.

**Solution**: Naive subtraction gives $-358^\circ$ and Eq. (9-11) gives $\epsilon_\nu=(-358)^2/4=32{,}041\gg 9$, falsely rejecting a valid reading; Eq. (9-8) wraps to $+2^\circ$ and $\epsilon_\nu=2^2/4=1\le 9$, passing cleanly. Ensure denominator $S=\mathbf{H}\mathbf{P}^-\mathbf{H}^\top+R$ sums both prediction and measurement variances.

<a id="e09-06"></a>

#### E09-06: At a Crossing, Why Can Set Positions Be Exact While Track Identities Swap?

Both tracks predict $40^\circ$ while measurements arrive in order $[39^\circ\text{ (B)},\ 41^\circ\text{ (A)}]$. Under §9.3.3's minimum-cost assignment and tie-breaking, find both residual sums of squares, ID mismatch count, and raw-set OSPA; then coast $[20^\circ,10^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\mathbf{I}$, $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$, $\Delta t=1\ \mathrm{s}$ across two silent steps and apply a $5^\circ/\mathrm{s}$ beam slew limit.

**Solution**: Both pairings tie at $1^2+1^2=2\ \mathrm{deg}^2$, so tie-breaking assigns $39^\circ\to$ A and $41^\circ\to$ B ($2$ ID mismatches), while unlabeled sets coincide at $\{39^\circ,41^\circ\}$ for raw $\mathrm{OSPA}=0^\circ$ via Eq. (9-37). Two-step coasting predicts $30^\circ,40^\circ$ with angle variances $2.10\ \mathrm{deg}^2, 5.21\ \mathrm{deg}^2$, whereas the $5^\circ/\mathrm{s}$-limited beam reaches only $25^\circ$ and $30^\circ$.

<a id="e09-07"></a>

#### E09-07: Why Must Sequential Particle Updates Multiply by Previous Weights?

Two static particles at $0^\circ$ and $10^\circ$ start at $[0.5,\ 0.5]$ and observe two conditionally independent measurements $z_1=0^\circ, z_2=0^\circ$ ($\sigma=10^\circ$, no resampling, zero process noise/clutter). Compare proper recursive weight multiplication against overwriting weights with single-frame likelihoods.

**Solution**: By Eq. (9-28), dropping common Gaussian prefactors leaves relative likelihood $[1,\ e^{-10^2/(2\times 10^2)}]=[1,\ e^{-0.5}]$. Frame 1 normalizes to $[1,\ e^{-0.5}]/(1+e^{-0.5})\approx [0.6225,\ 0.3775]$; multiplying again on Frame 2 gives $[1,\ e^{-1}]/(1+e^{-1})\approx [0.7311,\ 0.2689]$, properly accumulating both independent observations.

Overwriting old weights stalls Frame 2 at $[0.6225,\ 0.3775]$, discarding Frame 1. This assumes two genuinely independent frames rather than feeding the same audio frame twice (see the [Stone Soup Particle Filter tutorial](https://stonesoup.readthedocs.io/en/v1.9.1/auto_tutorials/04_ParticleFilter.html)).

<a id="e09-08"></a>

#### E09-08: `publish_time` Is Not `state_time`

A track state belongs to $t_{\mathrm{state}}=1.00\ \mathrm{s}$, publishes at $t_{\mathrm{pub}}=1.05\ \mathrm{s}$, and applies to beamforming at $t_{\mathrm{apply}}=1.08\ \mathrm{s}$ ($0.10\ \mathrm{s}$ validity horizon).

Given $[30^\circ,30^\circ/\mathrm{s}]^\top$, $\mathbf{P}=\begin{bmatrix}4&1\\1&9\end{bmatrix}$ (in $\mathrm{deg}^2$, $\mathrm{deg}^2/\mathrm{s}$, $\mathrm{deg}^2/\mathrm{s}^2$), and continuous white angular acceleration $q=2\ \mathrm{deg}^2/\mathrm{s}^3$ from [E09-04](#e09-04), compute the extrapolated state and covariance at $1.08\ \mathrm{s}$.

**Solution**: Extrapolate across $h=t_{\mathrm{apply}}-t_{\mathrm{state}}=0.08\ \mathrm{s}$ (valid since $0.08\ \mathrm{s}\le 0.10\ \mathrm{s}$) rather than bus transit delay $0.03\ \mathrm{s}$. Azimuth reaches $30^\circ+30(0.08)=32.4^\circ$, and covariance propagates to angle $4+2(0.08)(1)+0.08^2(9)+2(0.08^3)/3\approx 4.2179$, off-diagonal $1+0.08(9)+2(0.08^2)/2=1.7264$, and velocity $9+2(0.08)=9.16$:

$$\begin{aligned}
\mathbf{P}_{1.08}
&\approx\begin{bmatrix}4.2179&1.7264\\1.7264&9.16\end{bmatrix}.
\end{aligned}$$

If upstream pre-predicts to $1.08\ \mathrm{s}$, it must stamp `state_time = 1.08` to prevent double extrapolation; if consumption slips to $1.20\ \mathrm{s}$ ($>0.10\ \mathrm{s}$), reject and trigger fallback search. Recomputation code for E09-07–E09-08 lives in the [tracking-timing exercise module](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py) (compare [Stone Soup's OOSM example](https://stonesoup.readthedocs.io/en/v1.9.1/auto_examples/oosm/KalmanFilterOOSMExample.html)).

<a id="e09-09"></a>

#### E09-09: Why Can't IMM Just Average the Variances of Its Two Models?

To test Lemma 9-1 (Eq. (9-18)) and IMM mixing Eq. (9-19) in isolation, let two modes share a scalar angle state with previous posteriors $\vec{\mu}=[3/4,\ 1/4]$, means $\hat{s}_1=0^\circ, \hat{s}_2=10^\circ$, internal variances $P_1=1\ \mathrm{deg}^2, P_2=4\ \mathrm{deg}^2$, and row-stochastic $\mathbf{T}=\begin{bmatrix}0.9&0.1\\0.2&0.8\end{bmatrix}$.

**Solution**:

1. **Mode prediction probabilities $c_j$**: Entering Mode 1 gives $(3/4)(9/10)+(1/4)(1/5)=29/40$; entering Mode 2 gives $3/40+8/40=11/40$, summing to $1$.
2. **Backward mixing weights, mixed means, and total variances**: Evaluating $\mu_{i|j}=\mu_iT_{ij}/c_j$ (column-normalized) in Eq. (9-19):

| Statistic | Target Mode 1 | Target Mode 2 |
|---|---:|---:|
| Backward mixing weights from old modes 1, 2 | $27/29,\ 2/29$ | $3/11,\ 8/11$ |
| Mixed mean ($\mathrm{deg}$) | $20/29\approx 0.6897$ | $80/11\approx 7.2727$ |
| Within-mode variance sum ($\mathrm{deg}^2$) | $35/29\approx 1.2069$ | $35/11\approx 3.1818$ |
| Spread-of-means term ($\mathrm{deg}^2$) | $5400/841\approx 6.4209$ | $2400/121\approx 19.8347$ |
| Total mixed variance ($\mathrm{deg}^2$) | $6415/841\approx 7.6278$ | $2785/121\approx 23.0165$ |

For Target Mode 1, spread of means $(27/29)(0-20/29)^2+(2/29)(10-20/29)^2=5400/841$ matches second-moment minus squared mean identically. Total variance $7.63\ \mathrm{deg}^2$ exceeding both $1$ and $4$ is expected because the $10^\circ$ mean gap carries most of the uncertainty; omitting it leaves just $1.21\ \mathrm{deg}^2$ and underestimates switch risk.

3. **Mode likelihood update and upstream check**: Given $L_1=0.2, L_2=0.8$, Eq. (9-20) gives $\vec{\mu}^+=[29/73,\ 44/73]\approx [0.3973,\ 0.6027]$. Boundary checks: $\mathbf{T}=\mathbf{I}$ prevents mixing; skip division if $c_j=0$; unwrap locally across $\pm 180^\circ$. In [FilterPy](https://github.com/rlabbe/filterpy)'s IMM implementation, check asymmetric $\mathbf{T}$ numerically because its docstring orientation differs from `mu @ M` (script in the [enhancement-structure exercise module](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py); upstream notes in [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#tracking-upstream-audit)).

<a id="e09-10"></a>

#### E09-10: Single-Step EKF Update Under Bearings-Only Azimuth

For 2-D planar position with array at $(0,0)$, prior mean $\vec{m}^-=[1,\ 2]^\top\ \mathrm{m}$, and $\mathbf{P}^-=\frac{1}{4}\mathbf{I}\ \mathrm{m}^2$, using $h(x,y)=\operatorname{atan2}(x,y)$, $R=0.01\ \mathrm{rad}^2$, and $z=h(\vec{m}^-)+0.1\ \mathrm{rad}$, compute the Jacobian, Kalman gain, posterior mean/covariance, and verify why radial range stays unconstrained.

**Solution**:

1. **Jacobian and innovation**: $r^2=5\ \mathrm{m}^2$ gives $\mathbf{H}=[2/5,\ -1/5]=[0.4,\ -0.2]\ \mathrm{rad/m}$ via Eq. (9-15), prior bearing $\operatorname{atan2}(1,2)\approx 0.4636\ \mathrm{rad}$, and $\nu=0.1\ \mathrm{rad}$.
2. **Innovation variance and Kalman gain**:

$$\begin{aligned}
S&=\mathbf{H}\mathbf{P}^-\mathbf{H}^\top+R
=\frac{1}{4}\bigl[(2/5)^2+(-1/5)^2\bigr]+0.01
=0.06\ \mathrm{rad}^2,\\
\mathbf{K}&=\frac{1}{0.06}\begin{bmatrix}0.1\\-0.05\end{bmatrix}
=\begin{bmatrix}5/3\\-5/6\end{bmatrix}\ \mathrm{m/rad}.
\end{aligned}$$

3. **Posterior and radial check**: $\vec{m}^+=\vec{m}^-+0.1\mathbf{K}=[7/6,\ 23/12]^\top\approx [1.1667,\ 1.9167]^\top\ \mathrm{m}$, and with $\mathbf{H}\mathbf{P}^-=[0.1,\ -0.05]$:

$$\begin{aligned}
\mathbf{P}^+&=\mathbf{P}^--\mathbf{K}\mathbf{H}\mathbf{P}^-
=\begin{bmatrix}1/12&1/12\\1/12&5/24\end{bmatrix}\ \mathrm{m}^2,
\end{aligned}$$

matching Joseph Eq. (9-9). Along radial $\vec{r}=[1,\ 2]^\top$, $\mathbf{H}\vec{r}=0$, so radial variance $\vec{r}^\top\mathbf{P}^+\vec{r}/\|\vec{r}\|^2$ stays frozen at $1/4\ \mathrm{m}^2$: one bearing narrows tangential spread only.

<a id="e09-11"></a>

#### E09-11: What the Unscented Transform Can—and Cannot—Recover

For scalar prior $x\sim\mathcal{N}(0,1)$, even measurement $h(x)=x^2$, scaled UT parameters $\alpha=1,\kappa=0,\beta=2$, and zero measurement noise, compare UT vs. EKF predicted mean and variance, and compute cross-covariance $P_{xy}$.

**Solution**:

1. **Sigma points and predicted mean**: At $L=1$, $\lambda=0$ places $3$ points via Eq. (9-16) at $0,+1,-1$ with mean weights $[0,\ 1/2,\ 1/2]$ and covariance weights $[2,\ 1/2,\ 1/2]$. Propagating $y_i=\chi_i^2$ yields $0,1,1$ and $\bar{y}=1$.
2. **Propagated variance**: Central covariance weight $W_0^{(c)}=2$ supplies curvature compensation via Eq. (9-17):

    $$S_y=2(0-1)^2+\frac{1}{2}(1-1)^2+\frac{1}{2}(1-1)^2=2,$$

    matching exact normal moments $\operatorname{Var}(x^2)=3-1^2=2$; EKF sees $h'(0)=0$ and outputs mean $0$ and variance $0$.

3. **Sign unidentifiability**: Both $\chi_{1,2}=\pm 1$ give $y_i-\bar{y}=0$ while $\chi_0-0=0$, so $P_{xy}=0$ and $K=0$. Because $z=x^2$ erases sign, the true posterior is symmetric bimodal at $\pm\sqrt{z}$ and no unimodal linear update can pick left versus right.

<a id="e09-12"></a>

#### E09-12: Circular Mean, Antipodal Ambiguity, and Positive Prior Support

(1) For two equal-weight particles at $+179^\circ$ and $-179^\circ$, compute arithmetic mean, circular mean Eq. (9-30), resultant length $\rho$, and $N_{\mathrm{eff}}$; repeat at $+90^\circ$ and $-90^\circ$. (2) For static particles at $0^\circ$ and $10^\circ$ starting at $[0.5,\ 0.5]$ under two independent frames with $\sigma=0.01^\circ$ (Frame 1 observes $10^\circ$, Frame 2 observes $0^\circ$), contrast log-domain positive prior support against explicit zero prior weights.

**Solution**:

1. **Circular statistics and antipodal ambiguity**: On $\pm 179^\circ$, arithmetic averaging yields $0^\circ$, whereas Eq. (9-30) cancels sines and sums cosines to $-\cos 1^\circ$, giving $-180^\circ$ and $\rho=\cos 1^\circ\approx 0.9998$. On $\pm 90^\circ$, both cancel ($\rho=0$), leaving circular mean undefined. Both pairs yield $N_{\mathrm{eff}}=2$ via Eq. (9-29), showing high $N_{\mathrm{eff}}$ does not imply unimodality.
2. **Log-weight protection vs. true zero prior**: Frame 1 creates a log-likelihood gap of $-500{,}000$; internal finite log-weights $[-500{,}000,\ 0]$ print in linear float as `[0.0, 1.0]`, yet Frame 2 swings back $+500{,}000$ to restore $[0.5,\ 0.5]$. Saving linear `0.0` back into state permanently kills $0^\circ$; conversely, explicit zero prior (log-weight $-\infty$) locks posteriors strictly at $[0,\ 1]$.

<a id="e09-13"></a>

#### E09-13: PHD Cardinality Variance and Single-Bernoulli Empty-Measurement Existence Updating

(1) Over two mutually exclusive cells $\{a,b\}$: Model A always has $1$ target at $a$ or $b$ with probability $0.5$ each; Model B has either $0$ targets (probability $0.5$) or $2$ targets at $\{a,b\}$ (probability $0.5$). Compare PHD intensities, cardinality means, and cardinality variances, and run one Poisson PHD empty update at $\vec{D}^-=[0.5,\ 0.5]$, $p_D=0.8$.

(2) Switch to an "at most $1$ target" single-Bernoulli model (prior $r=0.8$); observing $Z=\varnothing$, evaluate $r^+$ via Eq. (9-33) for $p_D=0.9$ and $p_D=0.1$, and contrast with matching-mean Poisson PHD.

**Solution**:

1. **Identical PHD intensity with different cardinality laws**: Both models share PHD intensity $\vec{D}=[0.5,\ 0.5]$ and mean count $1$, yet Model A has cardinality variance $0$ while Model B has variance $1$—motivating CPHD. At $Z_t=\varnothing$ and $p_D=0.8$, Eq. (9-36) retains $\vec{D}^+=(1-0.8)\vec{D}^-=[0.1,\ 0.1]$ ($\hat{N}^+=0.2$).
2. **Single-Bernoulli vs. Poisson PHD empty update**: Eq. (9-33) gives:

| $p_D$ | "Present & Missed" Prob. | Total $\Pr(Z=\varnothing)=1-rp_D$ | Bernoulli Posterior $r^+$ | Poisson PHD Expected Count $(1-p_D)\cdot 0.8$ |
|---:|---:|---:|---:|---:|
| 0.9 | $2/25$ | $7/25$ | $2/7\approx 0.2857$ | $2/25=0.08$ |
| 0.1 | $18/25$ | $23/25$ | $18/23\approx 0.7826$ | $18/25=0.72$ |

High detectability ($p_D=0.9$) drops existence sharply to $\approx 0.286$, whereas pause-regime detectability ($p_D=0.1$) barely shifts presence ($0.783$). Poisson PHD omits denominator $1-rp_D$ because it tracks unbounded expected count rather than binary existence.

<a id="e09-14"></a>

#### E09-14: Normalization Differences and Metric Boundaries Between OSPA and GOSPA

Given $X=\{32^\circ\}$ and $Y=\{30^\circ,70^\circ\}$ at $p=1, c=10^\circ$ ($\alpha=2$ in GOSPA), compute both distances; insert an exact shared target at $100^\circ$ into both sets and compare; finally verify on $A=\{0^\circ,10^\circ\}, B=\{0^\circ,11^\circ\}, C=\{1^\circ,11^\circ\}$ ($c=100^\circ$) why invalid $p=0.5<1$ breaks the triangle inequality.

**Solution**:

1. **Initial sets and dilution**: Matching $30^\circ\leftrightarrow 32^\circ$ ($2^\circ$) leaves $70^\circ$ as a false alarm: OSPA Eq. (9-37) gives $(2^\circ+10^\circ)/2=6^\circ$, while GOSPA Eq. (9-38) adds $c/2=5^\circ$ without dividing by $n$, giving $7^\circ$. Inserting shared $100^\circ$ dilutes OSPA to $(2^\circ+10^\circ)/3=4^\circ$ whereas GOSPA stays invariant at $7^\circ$ (for one empty set vs. $k$ targets, OSPA is constant $c=10^\circ$ while GOSPA is $5k^\circ$).
2. **Necessity of $p\ge 1$**: Invalid $p=0.5$ gives $d(A,B)=d(B,C)=0.25^\circ$ yet $d(A,C)=1^\circ>0.25^\circ+0.25^\circ$, violating the triangle inequality.

<a id="e09-15"></a>

#### E09-15: Fixed-Lag RTS Smoothing and Out-of-Sequence Measurement Fusion on a Random Walk

Consider scalar random walk $x_t=x_{t-1}+v_t, z_t=x_t+w_t$ with $x_0\sim\mathcal{N}(0,1)$ and independent $Q=R=1$. (1) Receiving $z_1=1, z_2=0$ in order, run two KF steps and refine $t=1$ via RTS Eq. (9-40); (2) for $z_1=2, z_2=-1$ arriving with $z_2$ first and delayed $z_1$ second, compare chronological replay (verified by Eq. (9-42)), dropping $z_1$, and naively applying $z_1$ at $t=2$.

**Solution**:

1. **Forward KF and one-step RTS**: Step 1 yields $P_{1|0}=2, K_1=2/3, m_{1|1}=P_{1|1}=2/3$; Step 2 yields $P_{2|1}=5/3, K_2=5/8, m_{2|2}=1/4, P_{2|2}=5/8$. Smoother gain $C_1=(2/3)/(5/3)=2/5$ in Eq. (9-40) gives:

$$\begin{aligned}
m_{1|2}&=\frac{2}{3}+\frac{2}{5}\left(\frac{1}{4}-\frac{2}{3}\right)=\frac{1}{2},\\
P_{1|2}&=\frac{2}{3}+\left(\frac{2}{5}\right)^2\left(\frac{5}{8}-\frac{5}{3}\right)=\frac{1}{2}.
\end{aligned}$$

One future reading narrows epoch-$1$ variance to $1/2$, yet the estimate still belongs strictly to epoch $1$.

2. **Three OOSM policies**: In-order replay of $z_1=2, z_2=-1$ yields $m_2=-1/8, P_2=5/8$. Checking Eq. (9-42): $\mathbf{S}_Z=[3,2;\ 2,4]$, $\mathbf{C}=[2,\ 3]$, and $\mathbf{K}_Z=[1/4,\ 5/8]$ reproduce $(-1/8,\ 5/8)$ identically. Predicting two steps on $z_2=-1$ yields $(-3/4,\ 3/4)$ and stays unbiased if late $z_1$ is dropped; naively updating with $z_1=2$ as a $t=2$ reading flips the mean to $+3/7$ with overconfident variance $3/7$:

| Policy | Final State Epoch | Mean | Variance |
|---|---:|---:|---:|
| In-order replay / joint conditioning | 2 | $-1/8$ | $5/8$ |
| Drop delayed measurement | 2 | $-3/4$ | $3/4$ |
| Naively apply as current independent measurement | 2 | $3/7$ | $3/7$ |

Whenever replay or retrodiction is unavailable, drop expired measurements instead of stamping them onto the current frame.

<a id="e09-16"></a>

#### E09-16: Timestamps and Scoring Denominators on the Disk Two-Mic PCM Waveform Pipeline

Verify §9.5's `tracking_audio` 16-bit two-mic PCM pipeline (checking the manifest and [`array_noisy.wav`](../codes/chapters/ch09/tracking_audio/array_noisy.wav) before re-running RMS gating, GCC-PHAT, and Kalman filtering): derive exact frame count $197$, first/last state and availability timestamps, and subset RMSE aggregation rules.

**Solution**:

1. **Exact frame count and dual timestamps**: With $32{,}000$ samples, window $512$, hop $160$, and no tail padding, the final frame $196$ covers $[31{,}360,\ 31{,}872)$, yielding $197$ complete frames. By Eq. (9-46), frame $0$ sits at $0.01596875\ \mathrm{s}$ (state) and $0.032\ \mathrm{s}$ (available, gap $16.03125\ \mathrm{ms}$); frame $196$ sits at $1.97596875\ \mathrm{s}$ and $1.992\ \mathrm{s}$.
2. **Denominators and aggregation**: RMS gating and physical TDOA bounds yield $173$ active frames and $24$ dropout frames (do not slice reception frames by emission-axis $0.82$–$1.08\ \mathrm{s}$ silence because propagation delay, window length, and noise intervene). By Eq. (9-47), active-frame PCM RMSE is $2.8226^\circ$ raw vs. $1.1505^\circ$ KF, and dropout coasting is $0.3526^\circ$. Combine overall RMSE by summing unrooted squared errors across subsets, dividing by $197$, and taking one square root.

<a id="e09-17"></a>

#### E09-17: Two Information Boundaries of Figure 56—Correlated Measurements and Bearings-Only Scale Ambiguity

Combining §9.1 Eq. (9-1), §9.2.1 Eq. (9-12), and Fig. 56, complete two derivations:

1. For static prior $x\sim\mathcal{N}(0,1)$ receiving two correlated readings $\vec{z}=[1,\ 1]^\top$ with noise covariance $\mathbf{R}=[1,\rho;\ \rho,1]$ ($\rho=0.9$), derive Eq. (9-12) and contrast against misassuming $\rho=0$ (including the naive estimator's true MSE);
2. For a stationary origin array observing $\vec{p}_0=[1,\ 2]^\top\ \mathrm{m}$ and $\vec{v}=[1,\ 0]^\top\ \mathrm{m/s}$ versus the $2\times$-scaled trajectory, tabulate bearings and ranges at $t=0,1,2\ \mathrm{s}$ and prove the 4-D Jacobian scale null space.

**Solution**:

1. **Correlated innovation covariance and overconfidence**: With $\mathbf{H}=[1,\ 1]^\top$, $\mathbf{S}=[2,1+\rho;\ 1+\rho,2]$ yields Eq. (9-12). At $\rho=0.9$, $\det(\mathbf{S})=0.39$ gives exact $m^+=20/39\approx 0.5128$ and $P^+=19/39\approx 0.4872$; the naive $\rho=0$ estimator gives $m^+=2/3$ and nominal variance $1/3\approx 0.3333$, while its true MSE via Joseph Eq. (9-9) is $(3+2\rho)/9=8/15\approx 0.5333$ (as $\rho\to 1$, exact $P^+\to 0.5$ while naive MSE degrades to $5/9\approx 0.5556$).
2. **Bearings-only scale null space**: By Eq. (9-1), bearings match identically while ranges double:

| $t$ ($\mathrm{s}$) | Baseline Position ($\mathrm{m}$) | Shared Azimuth ($\mathrm{deg}$) | Baseline Range ($\mathrm{m}$) | $2\times$-Scaled Range ($\mathrm{m}$) |
|---:|---|---:|---:|---:|
| 0 | $(1,2)$ | 26.5651 | 2.2361 | 4.4721 |
| 1 | $(2,2)$ | 45.0000 | 2.8284 | 5.6569 |
| 2 | $(3,2)$ | 56.3099 | 3.6056 | 7.2111 |

Multiplying Eq. (9-15)'s gradient $[b/r^2,\ -a/r^2]$ by $[\mathbf{I},\ t\mathbf{I}]$ and removing positive factors $1/r(t)^2$ produces the stacked Jacobian:

$$\begin{aligned}
\mathbf{J}_0
&=\begin{bmatrix}
2&-1&0&0\\
2&-2&2&-2\\
2&-3&4&-6
\end{bmatrix}.
\end{aligned}$$

Row reduction gives $\operatorname{rank}(\mathbf{J}_0)=3$, and multiplying by scaling vector $\vec{u}=[1,\ 2,\ 1,\ 0]^\top$ gives $\mathbf{J}_0\vec{u}=\vec{0}$, proving radial scale stays in the null space.

<a id="e09-18"></a>

#### E09-18: Complete Log-Likelihood and Consecutive-Dropout IMM Recursion

Two scalar random-walk modes ($1\ \mathrm{s}$ step) have $Q_1=0, Q_2=4\ \mathrm{deg}^2$, $R=1\ \mathrm{deg}^2$, identical initial state $(0^\circ, 1\ \mathrm{deg}^2)$, initial mode weights $(0.8,\ 0.2)$, and $\mathbf{T}=[0.9,0.1;\ 0.2,0.8]$. Given $z_1=3^\circ$ at $t=1$ and dropouts at $t=2,3$, compute mode weights and overall moments via Eqs. (9-19), (9-21), and (9-22).

**Solution**:

1. **Update at $t=1$**: Predicted weights $(0.8,\ 0.2)\mathbf{T}=(0.76,\ 0.24)$, predicted variances $1, 5\ \mathrm{deg}^2$, shared innovation $3^\circ$, and $S_1=2, S_2=6\ \mathrm{deg}^2$. Complete Gaussian densities Eq. (9-21) give $L_1\approx 0.029733\ \mathrm{deg}^{-1}$ and $L_2\approx 0.076933\ \mathrm{deg}^{-1}$, normalizing to $\vec{\mu}^+\approx (0.5503,\ 0.4497)$ (at $\nu=0^\circ$, tighter Mode 1 wins by peak ratio $\sqrt{3}$). Updated means $1.5^\circ, 2.5^\circ$ and variances $1/2, 5/6\ \mathrm{deg}^2$ fuse via Eq. (9-22) into mean $1.9497^\circ$ and variance $0.8974\ \mathrm{deg}^2$.
2. **Dropouts at $t=2,3$**: Without likelihoods, propagate $\vec{\mu}\mathbf{T}$, apply Eq. (9-19) mixing, and add $Q_2=4\ \mathrm{deg}^2$ on Mode 2:

| State Epoch ($\mathrm{s}$) | Mode 1 Prob. | Mode 2 Prob. | Overall Mean ($\mathrm{deg}$) | Overall Variance ($\mathrm{deg}^2$) |
|---|---:|---:|---:|---:|
| 1 (post-update) | 0.5503 | 0.4497 | 1.9497 | 0.8974 |
| 2 (prediction only) | 0.5852 | 0.4148 | 1.9497 | 2.5564 |
| 3 (prediction only) | 0.6097 | 0.3903 | 1.9497 | 4.1178 |

Because lossless mixing at $F=1$ preserves overall moments, each dropout step adds exactly $Q_2$ times Mode 2's predicted probability (code in the [IMM teaching module](../codes/chapters/ch09/core/imm_teaching.py)).

<a id="e09-19"></a>

#### E09-19: Half-Sample Integer Tick Clock and 2-Frame Retirement Shift on Two-Mic PCM

Using §9.5's lifecycle state machine and Fig. 72's two-mic PCM setup—$N_w=512$, hop $160$, last active pre-silence frame $81$, timeout $T_{\max}=0.20\ \mathrm{s}$ ($a_{\max}=6400\ \mathrm{ticks}$)—hand-calculate age ticks on frames $99$–$102$ via Eq. (9-48) to show why causal availability and offline state-center clocks differ by $2$ frames in retirement index and confirmed frames ($187$ vs. $189$).

**Solution**:

1. **Last valid tick**: Frame $81$ starts at $n_\ell=81\times 160=12{,}960$, giving $k_{\mathrm{last}}=2(12{,}960)+511=26{,}431$ ($0.82596875\ \mathrm{s}$) via Eq. (9-48).
2. **Causal availability clock**: Frame $99$ has $k_{\mathrm{avail}}=32{,}704$ and age $a_{99}=6273\le 6400$ ($0.1960\ \mathrm{s}$, retained); frame $100$ reaches $k_{\mathrm{avail}}=33{,}024$ and $a_{100}=6593>6400$ ($0.2060\ \mathrm{s}$), retiring `ID 1` immediately (frame $106$ spawns `ID 2`, frame $108$ confirms; $187$ confirmed published frames).
3. **Offline window-center clock**: $k_{\mathrm{state}}-k_{\mathrm{last}}$ equals $6400$ at frame $101$ (retained on equality) and retires at frame $102$ ($6720>6400$; $189$ confirmed frames)—exactly $2$ frames later.

<a id="e09-20"></a>

#### E09-20: 3-D Pose Transformation, Tangent-Plane Projection, and Spherical vMF Updating

Under §9.2.3's 3-D convention—azimuth $\theta$ clockwise from $+y$ toward $+x$, elevation $\phi_{\mathrm{el}}$ upward toward $+z$—rotate the array $+90^\circ$ right-handed around world $+z$ ($\mathbf{R}_{\mathrm{WA}}=[0,-1,0;\ 1,0,0;\ 0,0,1]$ in Eq. (9-23)).

Complete four calculations:

1. Transform array-local $(\theta_{\mathrm{A}},\phi_{\mathrm{el}})=(30^\circ,0^\circ)$ into world coordinates;
2. Compute tangent-plane covariance $\mathbf{C}_u$ for $\vec{v}=[0,\ 2,\ 0]^\top, \mathbf{C}_v=0.04\mathbf{I}$ via Eq. (9-24);
3. Compute equispaced lat–lon density distortion at $\phi_{\mathrm{el}}=80^\circ$ and uniform probability of a $10^\circ$ half-cone zenith cap via Eq. (9-25);
4. Compute posterior parameters and $\mathbb{E}[\vec{u}]$ for prior $\mathrm{vMF}([0,1,0]^\top,\ 3)$ and likelihood $\vec{y}=[1,0,0]^\top, k_y=4$ via Eqs. (9-26)–(9-27).

**Solution**:

1. **Pose rotation**: Eq. (9-23) gives $\vec{u}_{\mathrm{A}}=[1/2,\ \sqrt{3}/2,\ 0]^\top$; multiplying by $\mathbf{R}_{\mathrm{WA}}$ gives $\vec{u}_{\mathrm{W}}=[-\sqrt{3}/2,\ 1/2,\ 0]^\top$, i.e., world azimuth $\theta_{\mathrm{W}}=-60^\circ$, elevation $0^\circ$ ($\mathbf{R}_{\mathrm{WA}}^\top$ inverts it; clockwise $\theta$ minus counterclockwise yaw gives $\operatorname{wrap}_{180}(30^\circ-90^\circ)=-60^\circ$).
2. **Tangent-plane projection**: $r=2, \vec{u}=[0,\ 1,\ 0]^\top$ gives $\mathbf{J}=\operatorname{diag}(0.5,\ 0,\ 0.5)$ and $\mathbf{C}_u\approx\operatorname{diag}(0.01,\ 0,\ 0.01)$ via Eq. (9-24), stripping radial perturbations.
3. **Polar singularity and solid angle**: At $\phi_{\mathrm{el}}=90^\circ$, azimuth is undefined. By Eq. (9-25), equal lat–lon grid weights inflate density at $80^\circ$ by $1/\cos 80^\circ\approx 5.7588\times$, and a $10^\circ$ zenith cap covers only $(1-\cos 10^\circ)/2\approx 0.007596$ of the sphere.
4. **Conjugate vMF update**: Eq. (9-27) yields $\vec{\eta}^+=[4,\ 3,\ 0]^\top$, $k_+=5$, $\vec{m}_+=[0.8,\ 0.6,\ 0]^\top$, and $\theta_+\approx 53.1301^\circ$ (distinct from $3:4$ linear average $51.43^\circ$). Since $A(5)=\coth 5-1/5\approx 0.8001<1$, $\mathbb{E}[\vec{u}]=A(5)\vec{m}_+$ lies inside the unit ball (code in the [spherical tracking module](../codes/chapters/ch09/core/spherical_tracking.py)).

<a id="e09-21"></a>

#### E09-21: On-Device Loudspeaker Residual-Echo Clutter Sector Gating

At $t=0$, a confirmed near-end track holds $\hat{\vec{s}}_0=[20^\circ,\ 0^\circ/\mathrm{s}]^\top$, $\mathbf{P}_0=\operatorname{diag}(4,1)$, $\Delta t=1\ \mathrm{s}$, $\mathbf{Q}=\operatorname{diag}(1,0)$, and $R=4\ \mathrm{deg}^2$. The device loudspeaker sits at $\theta_{\mathrm{spk}}=-45^\circ$ with exclusion half-width $\tau_{\mathrm{spk}}=10^\circ$.

During far-end playback with near-end silence, residual echo emits a false peak at $z=-45^\circ$ every frame. Compute: (1) two-step hijacked posteriors without gating; (2) why $\epsilon_\nu\le 9$ NIS gating alone still births a ghost track; (3) Eq. (9-41) behavior during far-end-only playback vs. double-talk ($I_{\mathrm{dt}}=1, Z_1=\{-45^\circ,\ 22^\circ\}$).

**Solution**:

1. **Two-step hijacking without gating**: Step 1 predicts $[20,\ 0]^\top$, $\mathbf{P}_1^-=[6,1;\ 1,1]$, $S_1=10$, $\mathbf{K}_1=[0.6,\ 0.1]^\top$; ingesting $-45^\circ$ pulls state to $\hat{\vec{s}}_1=[-19,\ -6.5]^\top$ and $\mathbf{P}_1=[2.4,0.4;\ 0.4,0.9]$. Step 2 predicts $[-25.5,\ -6.5]^\top$, $S_2=9.1$, $\mathbf{K}_2=[51/91,\ 13/91]^\top$; ingesting $-45^\circ$ again yields:

$$\begin{aligned}
\hat{\vec{s}}_2
&=\begin{bmatrix}-255/7\\-65/7\end{bmatrix}
\approx\begin{bmatrix}-36.4286\\-9.2857\end{bmatrix},
\end{aligned}$$

dragging the track over $56^\circ$ off course in two steps.

2. **Why NIS alone cannot block ghost birth**: Eq. (9-11) gives $\epsilon_{\nu,1}=422.5>9$, shielding the $+20^\circ$ track, yet unclaimed detections flow into track birth where $3$ consecutive $-45^\circ$ echo peaks confirm a ghost track `ID_echo`.
3. **Sector gating Eq. (9-41) and double-talk unblocking**: During far-end-only playback, $-45^\circ$ is stripped before association and birth, coasting $[20^\circ,\ 0^\circ/\mathrm{s}]^\top$ cleanly (variance $4\to 6\to 10\ \mathrm{deg}^2$) with zero ghost births; during double-talk, unblocking lets $+22^\circ$ update the track ($\nu=2^\circ, \epsilon_\nu=0.4\le 9$) to $[21.2^\circ,\ +0.2^\circ/\mathrm{s}]^\top$ (code in the [echo-gating and AV-fusion module](../codes/chapters/ch09/core/echo_av_fusion.py)).

<a id="e09-22"></a>

#### E09-22: Audio-Visual Lag Retrodiction, Camera FOV Blind Spots, and Identity Metrics

Complete three connected calculations:

1. At $t_4=0.04\ \mathrm{s}$, an acoustic tracker holds $\hat{\vec{s}}_4^a=[13,\ 100]^\top$ ($13^\circ, 100^\circ/\mathrm{s}$) and $\mathbf{P}_4^a=[9,20;\ 20,100]$ (negligible short-window process noise) when a face bearing $z_v(t_1)=10^\circ$ ($R_v=1\ \mathrm{deg}^2$) exposed at $t_1=0.01\ \mathrm{s}$ ($\Delta t_{\mathrm{lag}}=0.03\ \mathrm{s}$) arrives—compare naive $\mathbf{H}=[1,\ 0]$, retrodiction Eq. (9-43), and history replay;
2. For a camera with horizontal FOV $[-45^\circ,+45^\circ]$ and in-FOV $p_{D,v}^{\mathrm{in}}=0.95$, compare FOV-aware vs. naive $p_{D,v}=0.95$ updates via Eq. (9-33) when a $+60^\circ$ acoustic track ($r=0.8$) receives an empty visual frame;
3. Against two-frame truth $\{\text{GT1}:-20^\circ,\ \text{GT2}:+20^\circ\}$, compare "Frame 2 ID swap" vs. "ID swap + $-45^\circ$ ghost track" on `OSPA` Eq. (9-37) ($p=1, c=10^\circ$) and `MOTA` Eq. (9-39) ($10^\circ$ match threshold).

**Solution**:

1. **Unbiased lag retrodiction**: Naive $\mathbf{H}=[1,\ 0]$ pulls the state backward to $[10.3^\circ,\ 94^\circ/\mathrm{s}]^\top$. Applying Eq. (9-43) with $\mathbf{H}_{\mathrm{retro}}=[1,\ -0.03]$ predicts $10^\circ$ ($\nu_{\mathrm{retro}}=0^\circ$), keeping unbiased mean $[13^\circ,\ 100^\circ/\mathrm{s}]^\top$; $S_{\mathrm{retro}}=8.89$ and $\mathbf{K}_{\mathrm{retro}}=[840/889,\ 1700/889]^\top$ tighten covariance to:

$$\begin{aligned}
\mathbf{P}_4^{\mathrm{retro}}
&=\begin{bmatrix}135/127&500/127\\500/127&60000/889\end{bmatrix}
\approx\begin{bmatrix}1.0630&3.9370\\3.9370&67.4916\end{bmatrix},
\end{aligned}$$

matching backward-replay-and-forward-propagation entry for entry.

2. **FOV blind-spot protection**: Since $+60^\circ$ lies outside FOV, $p_{D,v}(60^\circ)=0$ leaves $r^+=0.8$ intact via Eq. (9-33); naively applying $0.95$ drops $r^+$ to $1/6\approx 0.1667$, falsely killing off-camera talkers.
3. **Orthogonal roles of `OSPA` and `MOTA`**:

| Evaluated Sequence | Frame 1 / Frame 2 `OSPA` | $\mathrm{FN}$ | $\mathrm{FP}$ | $\mathrm{IDSW}$ | Sequence `MOTA` |
|---|---|---|---|---|---|
| Frame 2 ID swap only | $0^\circ$ / $0^\circ$ | $0$ | $0$ | $2$ | $1-2/4=0.50$ |
| ID swap + Frame 2 $-45^\circ$ false track | $0^\circ$ / $10/3^\circ$ ($\approx 3.33^\circ$) | $0$ | $1$ | $2$ | $1-3/4=0.25$ |

Unlabeled `OSPA` misses pure ID swaps while `MOTA` catches $\mathrm{IDSW}=2$ (code in the [echo-gating and AV-fusion module](../codes/chapters/ch09/core/echo_av_fusion.py)).

<a id="e09-23"></a>

#### E09-23: JPDA Marginal Association Probabilities vs. Hard GNN Assignment on Symmetric Crossing Tracks

Consider single-frame 1-D updates for two symmetric crossing tracks (§9.3.1–§9.3.2): both share $P^-=2.0\ \mathrm{deg}^2$ and $R=2.0\ \mathrm{deg}^2$, so $S=4.0\ \mathrm{deg}^2$ and $K=0.5$. Take $P_D=1$ with zero clutter so only straight $\Theta_1=\{(1\to 1),(2\to 2)\}$ and swapped $\Theta_2=\{(2\to 1),(1\to 2)\}$ exist:

1. **Separated approach**: predicted $\hat\theta_1^-=-2.0^\circ, \hat\theta_2^-=+2.0^\circ$ with detections $z_1=-1.5^\circ, z_2=+1.5^\circ$. Compute joint weights, JPDA marginals $\beta_{jt}$, and posterior means/variances;
2. **Ambiguous crossing**: predicted $\hat\theta_1^-=-0.5^\circ, \hat\theta_2^-=+0.5^\circ$ with detections $z_1=-0.4^\circ, z_2=+0.4^\circ$. Contrast hard **GNN** against **JPDA**'s combined innovation $\bar\nu_1$ and spread-of-means inflation $\tilde P_1=K^2\bigl(\sum_j\beta_{j1}\nu_{j1}^2-\bar\nu_1^2\bigr)$.

**Solution**:

1. **Separated approach (straight event dominates)**: Innovations are $\nu_{11}=+0.5^\circ, \nu_{22}=-0.5^\circ$ and $\nu_{21}=+3.5^\circ, \nu_{12}=-3.5^\circ$. Dropping common prefactors gives relative kernels:

   $$\begin{aligned}
   w(\Theta_1)&\propto e^{-1/16}\approx 0.939413,\qquad
   w(\Theta_2)\propto e^{-49/16}\approx 0.046771.
   \end{aligned}$$

   Since $w(\Theta_2)/w(\Theta_1)=e^{-3}$, exact JPDA marginals are:

   $$\beta_{11}=\beta_{22}=\frac{1}{1+e^{-3}}\approx 0.952574,\qquad
   \beta_{21}=\beta_{12}=\frac{1}{1+e^{3}}\approx 0.047426.$$

   Hard GNN gives $\hat\theta_{1,\mathrm{GNN}}^+=-1.75^\circ$ and $P_{\mathrm{GNN}}=1.0\ \mathrm{deg}^2$; JPDA gives $\bar\nu_1\approx +0.642278^\circ$, $\hat\theta_{1,\mathrm{JPDA}}^+\approx -1.678861^\circ$, and via Lemma 9-1 (Eq. (9-18)) and Eq. (9-32) adds spread inflation $\tilde P_1\approx 0.101647\ \mathrm{deg}^2$ for total variance $1.101647\ \mathrm{deg}^2$.

2. **Ambiguous crossing (honest variance inflation and coalescence)**: Innovations shrink to $\pm 0.1^\circ$ and $\pm 0.9^\circ$ with weight ratio $e^{-0.2}$, yielding:

   $$\beta_{11}=\beta_{22}=\frac{1}{1+e^{-0.2}}\approx 0.549834,\qquad
   \beta_{21}=\beta_{12}=\frac{1}{1+e^{0.2}}\approx 0.450166.$$

   At $45.02\%$ swap chance, Track 1 compares as follows (Track 2 is antisymmetric):

   | Quantity | Hard GNN (assumes $\beta_{11}=1$) | Soft JPDA ($\beta_{11}\approx 0.5498,\;\beta_{21}\approx 0.4502$) |
   |---|---:|---:|
   | Effective innovation ($\mathrm{deg}$) | $+0.100000$ | $\bar\nu_1=+0.460133$ |
   | Track 1 posterior mean ($\mathrm{deg}$) | $-0.450000$ | $-0.269934$ |
   | Posterior track separation ($\mathrm{deg}$) | $0.900000$ | $0.539867$ (pulled inward) |
   | Spread-of-means inflation $\tilde P_1$ ($\mathrm{deg}^2$) | $0.000000$ | $+0.039603$ |
   | Total posterior variance $P_1^+$ ($\mathrm{deg}^2$) | $1.000000$ (overconfident) | $1.039603$ |

   Since both conditioned posteriors share variance $P_c=1.0\ \mathrm{deg}^2$, Eq. (9-32) equals $\tilde P_1=K^2\beta_{11}\beta_{21}(\nu_{21}-\nu_{11})^2\approx 0.039603\ \mathrm{deg}^2>0$. JPDA avoids hard GNN's overconfidence at the cost of pulling track separation inward from $0.90^\circ$ to $0.54^\circ$ (track coalescence; verified in the [Chapter 9 experiment runner](../codes/chapters/ch09/chapter09_experiments.py)).

#### Advanced Conceptual Self-Check Problems

After working through the runnable exercises above, use these four cross-module questions to check system-level mastery:

1. **KF hand calculation + silence coasting**: Starting from Worked Example 9-1's posterior ($[30.72,\ 0.513]^{\top}$, angle variance $3.705$), coast two silent frames with prediction only, compute predicted angles and variances, and state how to set the beam slew limit.

    **Key Points**: Azimuth advances $+0.513^\circ$ per frame to $\approx 31.75^\circ$, while angle variance climbs $3.705\to 4.49\to 5.80$:

    $$\begin{aligned}
    \mathbf{P}_1^-
    &\approx\begin{bmatrix}4.49&0.47\\0.47&0.27\end{bmatrix},\qquad
    \mathbf{P}_2^-
    \approx\begin{bmatrix}5.80&0.74\\0.74&0.28\end{bmatrix}.
    \end{aligned}$$

    During brief pauses the beam follows the coasted bearing; scale the per-frame slew cap with $\omega_{\max}\Delta t$ rather than hardcoding a frame-rate-independent "3°–5°/frame."

2. **Data association comparison**: Tracks sit at A $=20^\circ$ and B $=60^\circ$ with detections $\{22^\circ,58^\circ\}$; compare Nearest Neighbour and JPDA, then inject a $19^\circ$ clutter peak and compare again.

    **Key Points**: Without clutter both assign $22^\circ\to$ A and $58^\circ\to$ B. Adding the $19^\circ$ false peak makes hard NN grab $19^\circ$ for A and discard true $22^\circ$, whereas JPDA enumerates all valid one-to-one events to weight $19^\circ$, $22^\circ$, and missed detection. If clutter intensity $\kappa$ is miscalibrated far too low, JPDA will still favor closer $19^\circ$, showing soft weights cannot replace calibrated $p_D$ and $\kappa$ ([Fortmann et al., 1983](https://doi.org/10.1109/JOE.1983.1145560)).

3. **PHD + OSPA**: PHD peak picking outputs $28^\circ$ and $-40^\circ$ against a single true speaker at $25^\circ$. Is target count right? Compute OSPA for $p=1, c=10^\circ$.

    **Key Points**: One false alarm is present ($2$ vs. $1$). Matching $28^\circ\leftrightarrow 25^\circ$ ($3^\circ$) and penalizing unpaired $-40^\circ$ by $10^\circ$ over $n=2$ yields $\mathrm{OSPA}=(3^\circ+10^\circ)/2=6.5^\circ$.

4. **VAD gating + beam slew limiting**: A talker pauses for $5$ frames (coasting only). (a) How should WPE taps, spatial noise covariance, and post-filter noise PSD update? (b) How should the $5$-frame turn budget and post-timeout fallback behave?

    **Key Points**: Freeze WPE taps once delayed buffer energy drops low enough to make the correlation matrix ill-conditioned (early pause frames still contain reverberant tails, so gate by regressor energy and floor thresholds rather than raw target VAD alone); once both target speech and double-talk are absent, update noise SCMs and post-filter noise PSDs. Cumulative $5$-frame slew scales as $\approx 5\omega_{\max}\Delta t$; once pause duration or predicted variance exceeds threshold, halt coasting and freeze or widen the beam.

<a name="sec-9-7"></a>

### 9.7 Chapter Summary

Starting from single-frame localization jitter and speech pauses, this chapter built a systematic acoustic source-tracking framework:

1. **Physical filtering foundations**: Angular innovations and means obey circular topology ($\operatorname{wrap}_{180}$ and phasor means), time intervals enter state transitions and continuous white-acceleration noise integrals explicitly in seconds, and practitioners must guard against both the bearings-only radial scale null space and correlated-frame overconfidence (where naive updates worsen true MSE to $(3+2\rho)/9$).
2. **Kinematics and nonlinear modeling**: Indoor talkers combine pauses, walking, and turns, motivating trade-offs across constant-velocity KF, damped Langevin/Singer models, IMM switching, EKF/SR-UKF, 3-D tangent-plane/vMF spherical tracking, and particle filters (including SRP-PHAT TBD); mixture covariance merging across IMM, JPDA, and GM-PHD is unified by Lemma 9-1's spread-of-means law.
3. **Multi-target association and evaluation**: Multi-source tracking balances crossing disambiguation and changing speaker counts—from Hungarian GNN, mutually exclusive JPDA, and deferred MHT to association-free RFS filters (PHD/CPHD/LMB)—requiring joint evaluation with unlabeled set distances (OSPA/GOSPA) and identity metrics (MOTA/IDSW).
4. **Closed-loop acoustic engineering**: Combining Fig. 22's optional `X0` / `X_wpe` localization taps, half-sample integer lifecycle clocks, loudspeaker residual-echo sector gating, audio-visual extrinsic parallax calibration and lag retrodiction, plus beam slew limiting and WPE/noise-update coordination enables reliable tracking in real conference rooms and mobile devices.

---

> 📄 Page Info: 10 figures (plus cross-reference to Fig. 22 in Ch. 10) | [Back to Overview](00_overview.md)
