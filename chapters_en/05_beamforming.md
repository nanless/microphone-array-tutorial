🌐 [简体中文](../chapters/05_beamforming.md) ｜ **English**

> Chapter 5 · [Overview](00_overview.md) | Previous: [Chapter 4](04_doa-estimation.md) | Next: [Chapter 6](06_aec.md) · Math Prep: [Chapter 0 Gate 2B](00_math-foundations.md#sec-0-4)

---

## 5. Beamforming

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should put on headphones for the 15-mic LOCATA and G04 real-speech contrasts below, then follow **Track 1 Core Backbone** (`§5.1` → `§5.2` → `§5.3` → `§5.4` → `§5.5` → `§5.6` → `§5.7` → `§5.9` → `§5.10`). **Speech or array engineers** can jump straight to [§5.3 MPDR self-cancellation and diagonal loading](#sec-5-3), [§5.6 GSC leakage guards](#sec-5-6), and [§5.9 neural mask CW/Souden MVDR](#sec-5-9).
> - **Three Time Tiers**: **Skim 25 min** (listen to both real-audio sets and grasp the Figure 200 roadmap plus the 2-mic floor-fan check) | **Deep Read 90 min** (work through the unified MVDR/LCMV/SDW-MWF/GSC derivation) | **Hands-On 120 min** (run Toy 06, the 4-Mic Lab, and core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 4](04_doa-estimation.md) DOA bearings and precision bounds. This chapter establishes the book's canonical derivations for **MVDR, LCMV, MWF, and diagonal loading** and extends them to neural mask hybrids. [Chapter 6](06_aec.md) next tackles the strongest near-end interferer of all: echo from the device's own loudspeaker (AEC).

### Chapter Navigation: Takeaways, Evolution Roadmap, and Real-Audio Listening Hook

**1. Chapter Goals and Dual-Track Reading Pace.** Chapter 4 located which direction the talker is speaking from. This chapter answers the next core question: **how do we combine multiple microphone waveforms to extract the target talker cleanly while suppressing side interferers and room noise?**

This chapter serves as the book's single authoritative derivation source for **MVDR, LCMV, MWF, and diagonal loading**. By the end, you will connect DSB, MVDR, LCMV, WNG, and GSC through one real-valued 2-mic floor-fan example, see why a $3^\circ$ pointing error causes $-23.25\ \mathrm{dB}$ self-cancellation in target-contaminated MPDR, and master modern neural mask-guided MVDR.

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§5.1` → `§5.2` (DSB) → `§5.3` (MVDR / MPDR & diagonal loading) → `§5.4` (superdirective WNG trade-off) → `§5.5` (LCMV & SDW-MWF) → `§5.6` (GSC) → `§5.7` (SPP post-filtering) → `§5.9` (DNN mask MVDR / GEV-BAN) → `§5.10` | Follow the full chain: fixed alignment → adaptive nulling → diffuse special case → multi-constraint & Wiener trade-offs → online GSC → SPP & neural mask beamforming |
| **Track 2 · `[★★ Advanced]` (Read on Demand)** | `§5.3.1` (robust SOCP / RCB / FIB), `§5.4.1` (1st/higher-order DMA & gasket leaks), `§5.5.2` (time-domain Frost), `§5.8` (3D spherical-harmonic pointer) | Dive into mismatch-robust convex optimization (full proofs in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-5-1)), differential airtightness limits, low-latency projection, and spherical harmonics |

**2. Five-Algorithm Evolution Roadmap and Core Acronyms.** Start by seeing how each beamforming family fixes the weakness of its predecessor (Figure 200). Keep four frequent acronyms ready: **SCM** (Spatial Covariance Matrix), **RTF** (Relative Transfer Function), **MVDR / MPDR** (Minimum Variance / Minimum Power Distortionless Response built on noise-only $\mathbf R_{nn}$ vs. total $\mathbf R_{xx}$), and **SPP** (per-bin Speech Presence Probability).

![Figure 200: Evolution roadmap of the five beamforming families in Chapter 5](../figures_en/fig200_beamforming_family_roadmap.png)

> **How to read Figure 200**: Left to right traces one repair chain. `01 DSB` aligns the target without looking at noise. `02 MVDR` digs nulls onto interferers and adds diagonal loading against self-cancellation. `03 LCMV / GSC` supports multiple constraints via unconstrained online cancellation. `04 MWF / SDW-MWF` relaxes the $0\ \mathrm{dB}$ hard constraint using $\mu$ to trade noise reduction against distortion. `05 Neural Mask MVDR` lets deep learning estimate $\hat{\mathbf R}_{nn}$ while preserving a distortionless linear front end.

**3. Real-Audio Listening Hook (15-Mic LOCATA + G04 Real Dual-Talker Clinic).** Before reading a single equation, put on headphones at moderate volume and compare two real recordings directly. You can also open the zero-install [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en) to sweep look angle and diagonal loading live:

- **Real-room 15-mic recording (LOCATA dev set; Talker A target, Talker B interferer, shared gain)**:
  [Single Mic Ch. 7](../assets/readme/cases/locata/before.wav) | [15-Mic DSB (−9.0 dB interferer)](../assets/readme/cases/locata/after.wav) | [15-Mic Loaded MVDR (−16.4 dB interferer)](../assets/readme/cases/locata/mvdr.wav) | [MVDR + Post-Filter (−21.9 dB interferer)](../assets/readme/cases/locata/focus.wav) (metadata in [LOCATA NOTICE](../assets/readme/cases/locata/NOTICE.txt) and [level chart](../assets/readme/cases/locata/levels-en.svg)).
- **G04 Real 4-Mic Mandarin Male/Female Clinic ($0^\circ$ target male + $+55^\circ$ interfering female + real room noise—distinguish pure-noise MVDR from target-contaminated MPDR!)**:

| Listening Clip | Mode & Covariance Source | Output SINR | Target Male Gain | Audible Result |
|---|---|---:|---:|---|
| 1. [Single-Mic Raw Mixture](../assets/real_audio_clinic/audio/g04_single_mic.wav) | Raw single-mic pickup | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Male and female voices overlap at equal loudness |
| 2. [4-Mic DSB](../assets/real_audio_clinic/audio/g04_dsb.wav) | Fixed equal-weight steering to $0^\circ$ | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Broad mainlobe attenuates the female talker only slightly |
| 3. [Exact Pure-Noise $\mathbf R_{nn}$ MVDR](../assets/real_audio_clinic/audio/g04_mvdr.wav) | **Pure-noise $\mathbf R_{nn}$** + exact $0^\circ$ steering | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | Deep null wipes out $+55^\circ$ female; male voice emerges clean |
| 4. [$12^\circ$-Mismatched Total-$\mathbf R_{xx}$ MPDR](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | **Target-included $\mathbf R_{xx}$** + $12^\circ$ error (tiny loading) | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | Target-contaminated MPDR mistakes the male voice for interference and cancels it |

> **Scope and Reproduction Note**: Main-text audio combines real multichannel room recordings (LOCATA) with real Mandarin voices (AISHELL-3 / OpenSLR SLR28), while mathematical verification exercises use controlled synthetic WAVs (conventions in the [15-Minute Quick-Start](00a_quickstart.md)). Open-source library differences are catalogued in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

<a name="sec-5-1"></a>

### 5.1 Unified Problem Formulation

Think of a microphone array as a steerable **acoustic flashlight**. Compensating propagation delays before summing concentrates target speech into a bright **mainlobe**, leaves off-axis energy in weaker **sidelobes**, and—in adaptive arrays—carves dark **nulls** straight onto loud interferers.

In the STFT domain, we follow the book-wide index order $[k,\ell]$ (frequency bin $k$ first, frame $\ell$ second). Stack the $M$ complex microphone spectra into column vector $\vec x[k,\ell]\in\mathbb C^{M\times 1}$ and complex spatial weights into $\vec w[k,\ell]\in\mathbb C^{M\times 1}$. The scalar beamformer output is

$$y[k,\ell] = \vec{w}^H[k,\ell]\,\vec{x}[k,\ell].\tag{5-1}$$

Following our geometry and forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, a ULA places Mic 1 at $x_1=0$ and subsequent sensors along $+x$ with spacing $d$. Azimuth $\theta$ runs clockwise from broadside $+y$ toward $+x$, giving the $m$-th ($m=1,\dots,M$) far-field steering entry

$$a_m(f,\theta)=e^{+\mathrm{j}2\pi f(m-1)d\sin\theta/c}.\tag{5-2}$$

Single-bin derivations below omit $[k,\ell]$. Because Eq. (5-1) uses the conjugate inner product $y=\vec w^H\vec x$, the factor actually multiplying channel $x_m$ is $w_m^*=|w_m|e^{-\mathrm j\angle w_m}$: magnitude $|w_m|$ scales channel volume, phase $-\angle w_m$ shifts waveform timing, and the $M$ channels then sum.

Acoustic noise fields decompose into three canonical spatial covariance models (following rule N2 to distinguish sensor self-noise $\mathbf R_{vv}$ from total interference-plus-noise $\mathbf R_{nn}$):

- **Spatially white noise** ($\mathbf R_{vv}=\phi_v\mathbf I$): independent microphone and preamp thermal noise that cannot be canceled by subtracting channels.
- **3D isotropic diffuse noise** ($\mathbf R_{\mathrm{diff}}=\phi_d\mathbf\Gamma$): late room reverberation with coherence entries $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)$ (2D horizontal fields use $J_0(2\pi fd_{ij}/c)$; [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4)). At low frequencies and small spacings, $[\mathbf\Gamma]_{ij}\to 1$ so neighboring mics stay highly in phase.
- **Directional point interference** ($\phi_i\vec a(\theta_i)\vec a^H(\theta_i)$): a rank-$1$ outer product locking inter-channel phase so phase rotation and subtraction can dig a deep null.

Two core metrics grade any weight vector $\vec w$ on robustness and noise suppression: **White Noise Gain (WNG)** and spherical diffuse **Directivity Index (DI)**:

$$\begin{aligned}
G_{\mathrm{WNG}}&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\vec{w}},\qquad
\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}G_{\mathrm{WNG}},\\
Q&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\mathbf{\Gamma}\vec{w}},\qquad
\mathrm{DI}=10\log_{10}Q.
\end{aligned}\tag{5-3}$$

Under distortionless constraint $\vec w^H\vec a=1$, $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$. A quick numerical check shows its bite: on broadside pair $\vec a=[1,1]^\top$, equal weights $\vec w=[0.5,0.5]^\top$ halve white noise power to $0.5$ ($\mathrm{WNG}=+3.01\ \mathrm{dB}$). Aggressive opposing weights $\vec w=[+5,-4]^\top$ keep unit target gain ($5-4=1$), yet independent self-noise powers add in quadrature to $5^2+(-4)^2=41$ ($\mathrm{WNG}=-16.13\ \mathrm{dB}$), blasting hiss!

#### Time-Domain Filtering and Frequency-Domain Weights

Broadband speech can be processed either via per-bin STFT weighting with overlap-add or via time-domain multichannel FIR filter-and-sum (such as Frost in §5.5.2). Mapping frequency weights back to causal time-domain filters requires three safeguards: conjugate symmetry for real outputs, zero-padding against circular wrap-around, and a shared causal reference delay with fractional-delay FIR interpolation (Farrow or windowed $\operatorname{sinc}$) for oblique angles ([Chapter 2 E02-20](02_basics-signal-model.md#e02-20)).

<a name="sec-5-2"></a>

### 5.2 Delay-and-Sum Beamformer (DSB): Aligning Everyone Before Singing in Unison

The **Delay-and-Sum Beamformer (DSB)** requires no online noise statistics. It aligns channel phases to target steering vector $\vec a(\theta_0)$ and averages equally (or uses $\vec a/\|\vec a\|_2^2$ when $|a_m|\ne 1$):

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

![Figure 196: Dual perspectives of Delay-and-Sum (DSB)—time-domain crest alignment and frequency-domain clock-hand alignment](../figures_en/fig196_dsb_clock_dial_alignment.png)

> **How to read Figure 196**: DSB performs the exact same alignment in time and frequency. Left panels (a)→(c) slide four staggered waveforms onto one green vertical line via delay lines. Right panels (b)→(d) multiply four fanned-out phasors by compensating phases $e^{+\mathrm{j}m\Delta\phi}$ to point all four hands to 3 o'clock ($0^\circ$) for full $4\times$ constructive summation.

#### Dual-Mic Hand Calculation, Array Factor, and the WNG Ceiling

Take two mics with $d=4\ \mathrm{cm}$, $f=1\ \mathrm{kHz}$, and $\theta_0=30^\circ$. Geometric delay is $\Delta\tau=58.3\ \mu\mathrm{s}$ ($0.366\ \mathrm{rad}\approx 21^\circ$), giving $\vec a=[1,e^{+\mathrm{j}0.366}]^\top$ and $\vec w_{\mathrm{DSB}}=\vec a/2$. In $y=\vec w^H\vec x$, Mic 2 gets multiplied by $w_2^*=0.5e^{-\mathrm{j}0.366}$ (delaying it by $58.3\ \mu\mathrm{s}$) for in-phase addition, halving independent white noise for a $+3.01\ \mathrm{dB}$ SNR gain.

Meanwhile, an interferer from opposite endfire $-90^\circ$ opens a $63^\circ$ residual gap between channels, shrinking amplitude to $0.853$ ($-1.38\ \mathrm{dB}$). Widening spacing to $d=\lambda/2$ with broadside steering $0^\circ$ puts an endfire $+90^\circ$ interferer $180^\circ$ out of phase, canceling it to zero.

With residual phase $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$, the unit-response ULA beampattern (derived in [Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6)) is

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

Keep three DSB laws in mind:

- Large-array half-power beamwidth scales as $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$, and grating lobes appear once $d>\lambda/2$.
- Uniform first-sidelobe levels for $M=3,4,8,\infty$ are $-9.5,-11.3,-12.8,-13.3\ \mathrm{dB}$. Dolph–Chebyshev tapering lowers sidelobes at the cost of a wider mainlobe.
- By Cauchy–Schwarz ($1=|\vec w^H\vec a|^2\le M\|\vec w\|_2^2$), **no distortionless linear beamformer can exceed DSB's white-noise gain ceiling $G_{\mathrm{WNG}}\le M$**.

DSB's $+3.01\ \mathrm{dB}$ gain strictly assumes uncorrelated noise across channels. Compare these four equal-gain synthetic WAV clips at low volume:

- [Aligned Target Reference](../codes/chapters/ch05/audio/correlation_reference.wav) | [Single-Mic Noisy Input](../codes/chapters/ch05/audio/correlation_single.wav) | [Independent-Noise 2-Mic Average (+3.01 dB)](../codes/chapters/ch05/audio/correlation_independent.wav) | [Identical-Noise 2-Mic Average (0 dB gain)](../codes/chapters/ch05/audio/correlation_common.wav)

In short, DSB is never ill-conditioned, costs almost nothing, and maximizes WNG—making it the safest fallback baseline. However, it ignores where interferers sit and grows a fat mainlobe at low frequencies. Next we open the beamformer's eyes to noise statistics with adaptive MVDR.

<a name="sec-5-3"></a>

### 5.3 Minimum Variance Distortionless Response (MVDR and MPDR) and Diagonal Loading

DSB treats every off-axis angle identically. **Minimum Variance Distortionless Response (MVDR, also called the Capon beamformer)** uses the noise spatial covariance $\mathbf R_{nn}=\mathbb E[\vec n\vec n^H]$ to minimize output noise power $\vec w^H\mathbf R_{nn}\vec w$ subject to passing the target undistorted ($\vec w^H\vec a(\theta_0)=1$):

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-6}$$

> **Inline Micro-Card: Three Rules of Wirtinger Complex Vector Derivatives**
>
> Real-valued power $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ depends on both $\vec w$ and $\vec w^*$, so it is not complex-analytic. Wirtinger calculus treats $\vec w$ and $\vec w^*$ formally as **independent variables**: holding $\vec w$ fixed and setting the gradient with respect to $\vec w^*$ to zero simultaneously zeros both real and imaginary gradients ([Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1)). Memorize three rules:
>
> 1. $\dfrac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$ (hold $\vec w$ constant; no factor of $2$!);
> 2. $\dfrac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$, while $\dfrac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$;
> 3. Pair each complex constraint as $\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$ so the Lagrangian stays real-valued.

**Closed-Form Solution and Global Optimality.** Assume $\mathbf R_{nn}\succ\mathbf 0$ and $\vec a\ne\vec 0$, and let $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$. Forming the real Lagrangian $L(\vec w,\lambda_{\mathrm{LM}})=\vec w^H\mathbf R_{nn}\vec w+\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$ and setting $\partial L/\partial\vec w^*=\vec 0$ yields $\mathbf R_{nn}\vec w-\lambda_{\mathrm{LM}}\vec a=\vec 0$, or $\vec w=\lambda_{\mathrm{LM}}\mathbf R_{nn}^{-1}\vec a$. Enforcing $1=\vec w^H\vec a=\lambda_{\mathrm{LM}}^* q$ gives real multiplier $\lambda_{\mathrm{LM}}=1/q$, establishing the book's **canonical MVDR closed-form weight** (minimum residual noise power $P_{n,\min}=1/q$):

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-7}$$

Two short checks confirm both global optimality and whitening geometry. First, write any feasible weight as $\vec w=\vec w_{\mathrm{MVDR}}+\Delta\vec w$ with $\Delta\vec w^H\vec a=0$; the cross-terms vanish identically, leaving $\vec w^H\mathbf R_{nn}\vec w=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}$, so Eq. (5-7) is the unique global minimizer. Second, defining whitened data $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ and dual weight $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$ (Figure 96(a)) turns noise into $\mathbf I$, where the matched filter $\tilde{\vec w}\propto\tilde{\vec a}$ maps back to $\vec w\propto\mathbf R_{nn}^{-1}\vec a$.

#### Core Checkpoint 5: Pure-Real 2-Mic Floor-Fan Mental Math Example `[1.75, -0.75]` (Five Concepts in One!)

Without touching a single imaginary number, 30 seconds of arithmetic links DSB, MVDR, LCMV, WNG, and GSC together!

**Scene**: Two microphones capture a front talker with identical in-phase amplitudes ($\vec a_0=[1,1]^\top$). A loud floor fan sits right next to Mic 2, reaching Mics 1 and 2 with relative amplitude ratio $\vec a_i=[0.3,\,0.7]^\top$ (over twice as loud on Mic 2).

1. **DSB equal average** $\vec w_{\mathrm{DSB}}=[0.5,\,0.5]^\top$: Target speech gets $0.5+0.5=1$, while the fan still leaks $0.5\times 0.3+0.5\times 0.7=\mathbf{0.50}$ (half power). Norm squared is $\|\vec w\|_2^2=0.50$, giving $\mathrm{WNG}=\mathbf{+3.01\ \mathrm{dB}}$.
2. **Hard null (LCMV) and high-INR MVDR limit**: Enforce unit speech ($w_1+w_2=1$) and zero fan ($0.3w_1+0.7w_2=0\Rightarrow w_1=-\frac{7}{3}w_2$). Substituting gives $-\frac{4}{3}w_2=1$, so $w_2=-0.75$ and $w_1=+1.75$:

$$\vec w=[1.75,\,-0.75]^\top.$$

Verify both targets: speech gets $1.75\times 1+(-0.75)\times 1=\mathbf{1.00}$ undistorted, while the fan gets $1.75\times 0.3+(-0.75)\times 0.7=0.525-0.525=\mathbf{0}$ (complete silence!). Whenever fan power dominates self-noise, MVDR Eq. (5-7) converges to these exact weights.
3. **White-noise penalty (WNG)**: Weight energy jumps to $\|\vec w\|_2^2=1.75^2+(-0.75)^2=3.0625+0.5625=\mathbf{3.625}$, yielding $\mathrm{WNG}=10\log_{10}(1/3.625)\approx\mathbf{-5.59\ \mathrm{dB}}$. Canceling the fan amplifies uncorrelated self-noise $3.625\times$ above one mic ($8.60\ \mathrm{dB}$ worse than DSB).
4. **Previewing GSC (§5.6)**: Set fixed upper beam $\vec w_q=[0.5,0.5]^\top$ and blocking vector $\mathbf B=[1,-1]^\top$ (which blocks speech $1-1=0$ and isolates fan difference). A single scalar adaptive weight $h=-1.25$ yields $\vec w_q-h\mathbf B=[0.5,0.5]^\top-(-1.25)[1,-1]^\top=\mathbf{[1.75,-0.75]^\top}$—all five theories meet at one pair of numbers!

#### Worked Example 5-1: Complex 2-Mic MVDR—Why Does It Deliberately Rotate $2.73^\circ$ Short?

On a half-wavelength $2$-mic ULA ($d=\lambda/2$), place a $0^\circ$ target ($\vec a_0=[1,1]^\top$), a $+30^\circ$ interferer ($\vec a_i=[1,+\mathrm{j}]^\top$, power $10$), and unit white noise ($\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I_2=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$). Eq. (5-7) gives

$$\vec w_{\mathrm{MVDR}}=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\approx\begin{bmatrix}0.500+0.455\mathrm{j}\\0.500-0.455\mathrm{j}\end{bmatrix}.$$

Under $y=w_1^*x_1+w_2^*x_2$, Mics 1 and 2 scale by $0.676$ and rotate by $\mp 42.27^\circ$. At $0^\circ$, imaginary parts cancel to give $1.00$. At $+30^\circ$, the two interferer phasors separate by $174.55^\circ$, crushing interference by **$-23.84\ \mathrm{dB}$** (residual interference $0.041$ + white noise $0.913$ = total noise $0.955$; $\mathrm{WNG}=+0.39\ \mathrm{dB}$).

Rotating $2.73^\circ$ further to $\pm 45^\circ$ ($[0.5+0.5\mathrm j,0.5-0.5\mathrm j]^\top$) zeroes the interferer completely, yet pushes white noise up to $1.000$—making total output noise worse ($1.000>0.955$)! MVDR balances total power optimally by placing its exact null slightly off at $+32.03^\circ$ (see [E05-02](#e05-02)).

![Figure 16: Comparison of DSB, MVDR, and superdirective beampatterns](../figures_en/fig16_beampattern.png)

> **How to read Figure 16**: Both panels show an $8$-mic ULA. In (a) at $d=0.5\lambda$, solid blue DSB has $-12.8\ \mathrm{dB}$ first sidelobes, whereas dashed red MVDR carves a **$-50.7\ \mathrm{dB}$** null onto $+20^\circ$ while lifting quiet left sidelobes by $1$–$3\ \mathrm{dB}$. In (b) at compact $d=0.2\lambda$, dash-dot green superdirectivity narrows the mainlobe dramatically (§5.4).

#### Core Alert: Pure-Noise MVDR vs. Target-Contaminated MPDR (Just $3^\circ$ Error Cancels $-23.25\ \mathrm{dB}$!)

When clean noise-only intervals are unavailable, engineers often plug the **total observation covariance $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$** directly into Eq. (5-7). That beamformer is **MPDR (Minimum Power Distortionless Response)**.

Here is its lethal trap in plain English. Suppose the real talker stands at $+3^\circ$ while the distortionless constraint is pinned to empty space at $0^\circ$. The louder the talker speaks, the more MPDR—which minimizes total output power—sees that talker as the loudest interferer in the room. It holds $0^\circ$ at $1$ and drives a deep null straight through the real talker at $+3^\circ$!

Applying the Sherman–Morrison rank-$1$ inverse identity (with $q_0=\vec a^H\mathbf R_{nn}^{-1}\vec a$, $q_t=\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$, $r=\vec a^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$, and nonnegative Cauchy–Schwarz mismatch $\Delta_{\mathrm{CS}}=q_0q_t-|r|^2\ge 0$), MPDR's exact response to the true target is

$$\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}=\frac{r}{q_0+\phi_s\Delta_{\mathrm{CS}}}.$$

- **Zero mismatch ($\Delta_{\mathrm{CS}}=0$)**: $\phi_s$ cancels out and MPDR equals MVDR identically.
- **Slight mismatch ($\Delta_{\mathrm{CS}}>0$)**: True target response collapses as $1/\phi_s$ as input SNR grows!

Check the stark numbers on a half-wavelength $2$-mic white-noise array ($\mathbf R_{nn}=\mathbf I_2$, nominal $0^\circ$, true talker off by just **$3^\circ$**, so $\Delta_{\mathrm{CS}}=4\sin^2(\frac{\pi}{2}\sin 3^\circ)\approx 0.0270$):

- **Pure-noise MVDR** (target-free $\mathbf R_{nn}$): loses only **$-0.03\ \mathrm{dB}$** at $+3^\circ$.
- **Low-SNR $0\ \mathrm{dB}$ MPDR ($\phi_s=1$)**: drops only $-0.15\ \mathrm{dB}$, barely audible.
- **High-SNR $30\ \mathrm{dB}$ MPDR ($\phi_s=1000$)**: plunges to **$-23.25\ \mathrm{dB}$**—the cleaner the room, the harder a $3^\circ$ error crushes the user's voice!
- **Diagonal loading rescue ($\varepsilon=100$)**: pulls target gain straight back to **$-1.12\ \mathrm{dB}$**.

![Figure 197: Stark contrast of MVDR vs. MPDR at 3-degree mismatch and diagonal-loading rescue](../figures_en/fig197_mvdr_vs_mpdr_3deg_self_cancel.png)

> **How to read Figure 197**: Nominal $0^\circ$ stays pinned at $0\ \mathrm{dB}$. Solid red $30\ \mathrm{dB}$ target-contaminated MPDR plunges **$-23.25\ \mathrm{dB}$** onto the real talker at $+3^\circ$, whereas solid blue pure-noise MVDR stays nearly flat at $-0.03\ \mathrm{dB}$. Adding diagonal loading $\varepsilon=100$ (dashed green) lifts the target back to $-1.12\ \mathrm{dB}$.

**10-Line MVDR vs. 30 dB MPDR Self-Cancellation Micro-Code** (explore the full demo in [Micro-Toy 06](../micro_toys/toy06_mvdr_self_cancel.py)):

```python
import numpy as np

def mvdr_resp_db(R, a_nom, a_true, loading=0.0):
    u = np.linalg.solve(R + loading * np.eye(len(a_nom)), a_nom)
    w = u / (a_nom.conj() @ u)
    return 20.0 * np.log10(abs(w.conj() @ a_true))

a0 = np.array([1.0, 1.0])
a3 = np.array([1.0, np.exp(1j * np.pi * np.sin(np.deg2rad(3.0)))])
Rnn = np.eye(2, dtype=complex)
Rxx = 1000.0 * np.outer(a3, a3.conj()) + Rnn
print(f"MVDR: {mvdr_resp_db(Rnn,a0,a3):.2f} dB | MPDR: {mvdr_resp_db(Rxx,a0,a3):.2f} dB | Loaded: {mvdr_resp_db(Rxx,a0,a3,100):.2f} dB")
```

```bash
# Reproduce the -0.03 dB vs. -23.25 dB cliff and ill-conditioned zero-loading blow-up
python micro_toys/toy06_mvdr_self_cancel.py --en
python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg --en
python micro_toys/toy06_mvdr_self_cancel.py --break zero_loading --en
python micro_toys/toy06_mvdr_self_cancel.py --student --en
```

#### Diagonal Loading (Canonical Reference) and LOCATA Real-Recording Evaluation

**Diagonal loading** replaces $\hat{\mathbf R}_{nn}$ with $\hat{\mathbf R}_{nn}+\varepsilon\mathbf I$. Physically, it injects virtual independent white noise of variance $\varepsilon$ per channel, penalizing large weight norms. By Cox–Zeskind–Owen duality, this is equivalent to enforcing a white-noise gain floor $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$ with a unique positive $\varepsilon^\star>0$ whenever active (see the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-5-1) for the KKT proof and [E05-04](#e05-04) for closed-form inversion). In practice, use scale-invariant **relative diagonal loading** $\alpha_{\mathrm{dl}}\ge 0$:

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-8}$$

![Figure 96: Geometric view of MVDR—noise whitening ellipse and diagonal-loading continuum](../figures_en/fig96_mvdr_whitening_loading.png)

> **How to read Figure 96**: (a) Whitening by $\mathbf R_{nn}^{-1/2}$ squashes the elongated interference ellipse into a unit circle so dual weight $\tilde{\vec w}$ aligns with $\tilde{\vec a}$. (b) Sweeping $\alpha_{\mathrm{dl}}\in[10^{-4},40]$ on a $6$-mic endfire ULA traces high DI ($11.9\ \mathrm{dB}$) with deep negative WNG ($-18.3\ \mathrm{dB}$) on the left toward DSB (WNG $+7.8\ \mathrm{dB}$, DI $3.1\ \mathrm{dB}$) on the right; the green sweet spot $\alpha_{\mathrm{dl}}\approx 0.05$–$0.6$ balances both metrics (scored on unloaded physical covariances).

<a id="locata-estimated-steering"></a>

#### Feeding Estimated DOA into Beamformers

Pass the $+34^\circ$ azimuth estimated in [Chapter 4 §4.3](04_doa-estimation.md#sec-4-3) on the public **LOCATA 15-mic DICIT recording** directly into loaded MVDR ($\alpha_{\mathrm{dl}}=0.1$, estimating $\hat{\mathbf R}_{nn}$ from Talker B's solo window $3.48$–$3.94\ \mathrm{s}$; minimum WNG $\approx 4.14\ \mathrm{dB}$). The table reports $300$–$3400\ \mathrm{Hz}$ band power changes relative to Mic 7 across independent Talker A ($[2.86,3.10)\ \mathrm{s}$) and Talker B ($[4.08,4.68)\ \mathrm{s}$) windows (in dB; full reproduction in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md), double-talk waveform in [Chapter 9](09_source-tracking.md#locata-dicit-front-end)):

| Steering Choice | DSB, A Window | DSB, B Window | MVDR, A Window | MVDR, B Window |
|---|---:|---:|---:|---:|
| Audio-estimated DOA ($+34^\circ$), plane wave | $-5.87$ | $-6.13$ | $-5.26$ | $-15.39$ |
| MoCap truth DOA ($+33.64^\circ$), plane wave | $-5.88$ | $-6.09$ | $-5.24$ | $-15.31$ |
| MoCap 3D position, spherical wave | $-3.55$ | $-8.96$ | $-4.87$ | **$-16.38$** |
| Deliberate $20^\circ$ error, plane wave | $-5.00$ | $-7.01$ | $-6.00$ | $-15.42$ |

Three lessons stand out. First, audio-estimated $+34^\circ$ matches motion-capture truth within $0.08\ \mathrm{dB}$ across every entry. Second, upgrading to a near-field spherical model improves both target preservation and interferer rejection. Third, a deliberate $20^\circ$ bias barely changes interferer suppression while costing another $0.74\ \mathrm{dB}$ of target voice—always evaluate target distortion alongside noise reduction.

<a name="sec-5-3-1"></a>

#### 5.3.1 Robust Beamforming and Wideband Frequency-Invariant Beamforming (FIB) Overview `[★★ Advanced]`

Field mismatch stems from four culprits: **steering errors, scarce snapshots, coherent early reflections, and target leakage into $\hat{\mathbf R}_{nn}$**. Beyond fixed relative loading in Eq. (5-8), four advanced defenses are derived in full inside the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-5-2) and summarized below:

1. **Worst-case norm-ball SOCP and Robust Capon (RCB)** ([Vorobyov et al., 2003](https://doi.org/10.1109/TSP.2002.806865); [Li et al., 2003](https://doi.org/10.1109/TSP.2003.812831)): Enforcing worst-case gain $\ge 1$ over steering ball $\|\vec e\|_2\le\varepsilon_a$ reduces via phase rotation to convex SOCP $\min\vec w^H\hat{\mathbf R}_{nn}\vec w\ \text{s.t.}\ \operatorname{Re}(\vec w^H\vec a_0)\ge 1+\varepsilon_a\|\vec w\|_2$. Its nominal gain rises above $1$ ([E05-13](#e05-13)) and matches RCB up to a positive scalar.
2. **Eigenspace projection** ([Chang and Yeh, 1992](https://doi.org/10.1109/8.202711)) **and interference-covariance reconstruction** ([Gu and Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)): The former projects nominal steering onto the dominant signal-plus-interference subspace, while the latter integrates the Capon spectrum outside the target sector to rebuild a target-free $\hat{\mathbf R}_{nn}$.
3. **Wideband Frequency-Invariant Beamforming (FIB)**: A fixed aperture narrows its mainlobe inversely with frequency, causing off-axis low-pass coloration. Continuous aperture scaling (Ward–Kennedy–Williamson) or WNG-bounded SOCP pattern matching flattens beamwidth across bands, though below $D/\lambda\lesssim 0.5$ physical aperture limits force a trade-off between wider beams and lower WNG.

| Field Symptom | Root Cause | Primary Fix | Companion / Fallback |
|---|---|---|---|
| Target drops under DOA jitter | Steering mismatch | Relative loading / SOCP / RCB | Derivative-constrained LCMV (§5.5) flat top |
| Muffled self-cancellation during speech | Target leakage | Better SPP gating or DNN masks (§5.9) | Sector-reconstructed SCM / eigenspace projection |
| Blow-up and hiss under few snapshots | Ill-conditioned SCM | Higher $\alpha_{\mathrm{dl}}$ + temporal smoothing | Drop hard constraints or fall back to DSB |

<a name="sec-5-4"></a>

### 5.4 Superdirective and Differential Microphone Arrays: MVDR in Diffuse Noise

Having derived general MVDR in Eq. (5-7), examine one pivotal special case. Inside centimeter-scale earbuds or smart glasses, late room reverberation acts at low frequencies like a strongly correlated spherical diffuse field ($\mathbf R_{nn}=\phi_d\mathbf\Gamma$). Substituting $\mathbf R_{nn}=\mathbf\Gamma$ straight into Eq. (5-7) yields the **Superdirective Beamformer**, which maximizes diffuse-field Directivity Index (DI):

$$\vec w_{\mathrm{SD}}=\frac{\mathbf\Gamma^{-1}\vec a}{\vec a^H\mathbf\Gamma^{-1}\vec a}.\tag{5-9}$$

Placing superdirectivity after MVDR exposes its Achilles' heel immediately. In the compact low-frequency limit ($d/\lambda\to 0$), $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)\to 1$, so $\mathbf\Gamma$ approaches rank-$1$ singular matrix $\vec 1\vec 1^\top$. To cancel nearly identical diffuse waves across sensors, Eq. (5-9) assigns huge opposing weights—suppressing diffuse noise while exploding uncorrelated thermal self-noise so **WNG collapses to deep negative decibels**!

**Uzkov's Theorem (1946) and the WNG–DI Seesaw.** At endfire ($\theta_0=\pm 90^\circ$) as $d/\lambda\to 0$, an $M$-element ULA reaches maximum diffuse directivity factor $Q_{\max}=M^2$ ($\mathrm{DI}_{\max}=20\log_{10}M$, or $6.02\ \mathrm{dB}$ for $2$ mics). At broadside, target and in-phase diffuse noise overlap, leaving only $Q=1$ for a symmetric $2$-mic pair. Figures 198 and 15 map this Pareto seesaw:

![Figure 198: White Noise Gain (WNG) versus Directivity Index (DI) seesaw trade-off](../figures_en/fig198_wng_di_seesaw.png)

> **How to read Figure 198**: Pareto curve for a compact $4$-mic endfire array ($d=2\ \mathrm{cm}, f=1\ \mathrm{kHz}$) as relative loading $\alpha_{\mathrm{dl}}$ sweeps across regimes. Far left (superdirective, $\alpha_{\mathrm{dl}}\approx 10^{-5}$) hits `+10.7 dB` DI but collapses to `−30.8 dB` WNG; the loaded sweet spot ($\alpha_{\mathrm{dl}}\approx 0.02$) holds `+6.6 dB` DI at `−2.7 dB` WNG; far right (DSB) hits `+6.0 dB` WNG but only `+1.0 dB` DI.

**Worked Example 5-2 (Spacing Cost Table for 2-Mic Endfire Superdirectivity).** Under 3D diffuse coherence $\rho=\operatorname{sinc}(2d/\lambda)$ at endfire $90^\circ$, shrinking $d/\lambda$ inflates weight magnitude and crushes WNG. At $d=0.05\lambda$, $\vec w_{\mathrm{SD}}\approx[0.50-2.36\mathrm j,\,-0.25+2.40\mathrm j]^\top$ relies on canceling large opposite imaginary terms, amplifying a $1\%$ gain error nearly $5\times$ harder than DSB (exact bound in [E05-03](#e05-03)):

| Element Spacing $d$ | $0.5\lambda$ | $0.1\lambda$ | $0.05\lambda$ | $0.02\lambda$ | $0.01\lambda$ |
|---|---:|---:|---:|---:|---:|
| Single-channel weight $\lvert w_i\rvert$ | $0.50$ | $1.24$ | $2.41$ | $5.98$ | $11.94$ |
| $\mathrm{WNG}_{\mathrm{dB}}$ | $+3.0\ \mathrm{dB}$ | $-4.9\ \mathrm{dB}$ | $-10.6\ \mathrm{dB}$ | $-18.5\ \mathrm{dB}$ | $-24.6\ \mathrm{dB}$ |
| $\mathrm{DI}$ | $+3.0\ \mathrm{dB}$ | $+5.9\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ |

![Figure 15: Frequency-dependent WNG versus DI trade-off on a 6-mic circular array](../figures_en/fig15_wng_di.png)

> **How to read Figure 15**: Both panels evaluate a $6$-mic circular array ($4\ \mathrm{cm}$ radius). In (a), DSB holds flat at $+7.78\ \mathrm{dB}$ WNG, while superdirectivity drops to $-43.7\ \mathrm{dB}$ at $100\ \mathrm{Hz}$ and crosses $0\ \mathrm{dB}$ near $2.4\ \mathrm{kHz}$. In (b), superdirectivity sustains an over-$10.5\ \mathrm{dB}$ diffuse DI plateau across $400$–$1500\ \mathrm{Hz}$ before merging with DSB.

<a name="sec-5-4-1"></a>

#### 5.4.1 Differential Microphones: From First-Order Cardioid to Higher-Order Designs and Gasket Leakage `[★★ Advanced]`

TWS earbuds and smart glasses routinely implement superdirectivity directly in time as **Differential Microphone Arrays (DMAs)**. Given endfire spacing $d$ and acoustic delay $T=d/c$ (front axis $\varphi=0$), delaying the rear mic by $\tau=\alpha T$ ($\alpha\in[0,1]$) and subtracting gives $y(t)=x_1(t)-x_2(t-\alpha T)$. For a $d=1.5\ \mathrm{cm}$ cardioid ($\alpha=1,\tau\approx 44\ \mu\mathrm s$), rear noise hits the rear mic first, gets delayed $44\ \mu\mathrm s$ internally, and cancels identically against the front mic, whereas front speech separates by $88\ \mu\mathrm s$ and passes through. First-order small-spacing expansion ($\kappa d\ll 1$) gives ([Elko and Pong, 1997](https://doi.org/10.1109/ICASSP.1997.599609)):

$$\begin{aligned}
H(\omega,\varphi)&\approx\mathrm{j}\kappa d(\alpha+\cos\varphi),\qquad
D(\varphi)=\frac{\alpha+\cos\varphi}{\alpha+1},\\
\varphi_{\mathrm{null}}&=\arccos(-\alpha),\qquad
Q(\alpha)=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}\tag{5-10}$$

| First-Order Pattern | Delay Ratio $\alpha$ | Null Angle $\varphi_{\mathrm{null}}$ | Directivity $Q$ | $\mathrm{DI}$ | Optimality Criterion |
|---|---:|---:|---:|---:|---|
| Dipole (Figure-8) | $0$ | $90.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | Side null |
| **Hypercardioid** | $1/3$ | $109.5^\circ$ | **$4$** | **$6.02\ \mathrm{dB}$** | Maximum 3D DI (Uzkov limit) |
| Supercardioid | $1/\sqrt 3$ | $125.3^\circ$ | $3.73$ | $5.72\ \mathrm{dB}$ | Maximum front-to-back ratio ($11.4\ \mathrm{dB}$) |
| Cardioid | $1$ | $180.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | Broad rear null |

![Figure 145: First- and second-order DMA polar patterns and low-frequency equalization WNG penalty](../figures_en/fig145_dma_patterns_eq_cost.png)

> **How to read Figure 145**: (a) Polar patterns for all four first-order designs plus second-order cardioid. (b) After equalizing the $+6\ \mathrm{dB/oct}$ (first-order) and $+12\ \mathrm{dB/oct}$ (second-order) low-frequency roll-off on a $d=1.5\ \mathrm{cm}$ array, WNG at $200\ \mathrm{Hz}$ drops to $-22.8\ \mathrm{dB}$ (first-order) and $-47.4\ \mathrm{dB}$ (second-order).

Mass-producing first-order DMAs requires watching three physical red lines:

- **$1/f^3$ MEMS noise-budget reversal**: Multiplying $1/f^2$ equalization power by low-frequency $1/f$ flicker noise can invert capsule rankings. A capsule leading by $1.6\ \mathrm{dB}$ A-weighted can perform $5\ \mathrm{dB}$ worse inside a $1\ \mathrm{cm}$ DMA ([Chapter 1 E01-11](01_problem-definition.md#e01-11)).
- **Proximity effect**: Spherical $1/r$ decay at $10\ \mathrm{cm}$ mouth distance boosts $100\ \mathrm{Hz}$ bass by $+9.3\ \mathrm{dB}$ on a cardioid.
- **Gasket-leak null collapse**: At $d=1\ \mathrm{cm}$ and $200\ \mathrm{Hz}$, true acoustic phase shift is only $2.1^\circ$. A $+5^\circ$ leak phase error makes rear noise $15.9\ \mathrm{dB}$ louder than front speech ([E05-16](#e05-16)).

<a name="sec-5-5"></a>

### 5.5 Linearly Constrained Minimum Variance (LCMV) and Multichannel Wiener Filtering

To fix target gain, hard interferer nulls, or mainlobe derivative flatness simultaneously, stack $K_c$ linear constraints into full-column-rank matrix $\mathbf C\in\mathbb C^{M\times K_c}$ and place **conjugated** desired responses in $\vec f\in\mathbb C^{K_c}$ ($\mathbf C^H\vec w=\vec f$, so enforcing $g_k=\vec w^H\vec c_k$ passes $f_k=g_k^*$; see [E05-01](#e05-01)). Zeroing the Wirtinger gradient of the real Lagrangian yields the **canonical LCMV closed-form solution** ($K_c=1$ reduces to MVDR Eq. 5-7):

$$\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\qquad
\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.\tag{5-11}$$

Every independent constraint consumes one complex degree of freedom, leaving $M-K_c$ nullspace dimensions for noise reduction. On a $3$-mic ULA pinning $0^\circ$ to $1$ and $+30^\circ$ to $0$, one free dimension remains: if Mic 3's noise floor jumps $9\times$, LCMV downweights Mic 3 automatically and cuts output noise by $3.12\ \mathrm{dB}$ while satisfying both constraints exactly.

**First-Order Derivative Flatness Constraint (Figure 50).** Adding $\vec a'(0)^H\vec w=0$ on symmetric $3$-mic array $[-d,0,d]$ (phase center at $0$) flattens the sharp mainlobe peak into a plateau. Under $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, single-constraint MVDR $\vec w_V=[4,2,1]^\top/7$ achieves lower noise ($0.571$) but leaves a nonzero imaginary slope with $O(\phi^2)$ mismatch error. Zero-derivative LCMV $\vec w_D=[4,5,4]^\top/13$ enforces symmetry and shrinks small-angle error to $O(\phi^4)$ (nearly $25\times$ less distortion) at a modest noise rise to $0.769$ ([E05-14](#e05-14)).

![Figure 50: Local complex response flatness and noise trade-off under derivative constraints](../figures_en/fig50_derivative_constraints.png)

> **How to read Figure 50**: (a) The zero-derivative curve (orange) hugs the real axis horizontally while single-constraint MVDR (blue) bends downward immediately. (b) On a log scale, $\phi^4$ error sits $2$–$3$ orders of magnitude below $\phi^2$ at small angles. (c) Stacked bars show total noisy MSE, balancing speech timbre fidelity against noise floor.

**Two Structural Notes `[★★ Advanced]`.** First, **planar Kronecker decomposition**: when a rectangular array has separable noise $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$, joint MVDR factors exactly into $\vec w_x\otimes\vec w_y$, yet separable nulling against an oblique interferer creates cross-hair nulls that collaterally wipe out bystanders ([E05-17](#e05-17)). Second, **binaural beamforming (BMVDR vs. BLCMV)**: single-constraint BMVDR makes left and right weights collinear, collapsing all background cues to mono. **BLCMV** ([Hadad et al., 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)) adds a scaled interferer constraint $\eta\in(0,1)$ to attenuate the interferer by $20\log_{10}(1/\eta)\ \mathrm{dB}$ while preserving its binaural location ([E05-18](#e05-18)–[E05-20](#e05-20); wearable arrays in [Chapter 14 §14.7](14_spatial-wearable-arrays.md#sec-14-7)):

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

<a name="sec-5-5-1"></a>

#### 5.5.1 Multichannel Wiener Filtering (MWF / SDW-MWF) and Rank-1 Decomposition

MVDR guards $0\ \mathrm{dB}$ target gain rigidly. At very low-SNR bins, accepting slight target attenuation buys much stronger noise reduction. **Speech Distortion Weighted Multichannel Wiener Filtering (SDW-MWF)** ([Doclo et al., 2007](https://hal.science/hal-00499178v1/document)) needs no explicit steering vector: selector $\vec e_r$ picks the clean target image $\vec e_r^H\vec s$ at reference Mic $r$, and trade-off knob $\mu>0$ jointly minimizes speech distortion $J_s=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r)$ and output noise $J_n=\vec w^H\mathbf R_{nn}\vec w$. Zeroing the Wirtinger gradient gives

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

Setting $\mu=1$ yields standard MMSE **Multichannel Wiener Filtering (MWF)**; $\mu<1$ favors fidelity and $\mu>1$ pushes aggressive suppression (singular-noise edge case in [Appendix A E16-08](16_appendix-symbols-math.md#e16-08)). Under a rank-$1$ target $\mathbf R_{ss}=\phi_s\vec a\vec a^H$ ($a_r=1$) and $\mathbf R_{nn}\succ\mathbf 0$, applying Sherman–Morrison to Eq. (5-13) factors SDW-MWF identically into **distortionless MVDR cascaded with a scalar single-channel Wiener post-filter** (converging smoothly to MVDR as $\mu\to 0^+$):

$$q=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\qquad
\vec w_{\mathrm{SDW}}=G_\mu\vec w_{\mathrm{MVDR}}.\tag{5-14}$$

Notice that $\xi_{\mathrm{out}}=\phi_s q$ is precisely the MVDR output a priori SNR! When strong reverberation makes $\mathbf R_{ss}$ full rank, Eq. (5-14) breaks down and you must solve Eq. (5-13) directly ([E05-11](#e05-11)).

![Figure 146: Decomposition of rank-1 SDW-MWF into MVDR plus scalar Wiener post-filter and μ trade-off](../figures_en/fig146_sdw_mwf_decomposition.png)

> **How to read Figure 146 and tune $\mu$**: (a) Rank-$1$ SDW-MWF splits cleanly into Stage 1 spatial MVDR plus Stage 2 single-channel post-filter $G_\mu$. (b) Pareto curve of distortion vs. suppression: at $\xi_{\mathrm{out}}=1$ ($0\ \mathrm{dB}$), $\mu=0.1$ attenuates by only $-0.83\ \mathrm{dB}$ (fidelity focus), $\mu=1$ by $-6.02\ \mathrm{dB}$ (balanced), and $\mu=10$ by $-20.83\ \mathrm{dB}$ (heavy noise reduction with muffled voice).

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost Time-Domain Constrained Beamforming `[★★ Advanced]`

When hardware cannot tolerate STFT framing latency, the **Frost algorithm** ([Frost, 1972](https://doi.org/10.1109/PROC.1972.8817)) runs projected LMS directly on $J$-tap FIR filters across pre-aligned channels. With block-diagonal constraint $\mathbf C=\mathbf I_J\otimes\vec 1_M$, quiescent solution $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$, and nullspace projector $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$, each step takes an unconstrained gradient move and re-projects to stop rounding drift (mean stability requires $0<\mu_{\mathrm{step}}<2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$; hand calculation in [E05-06](#e05-06)):

$$\vec v[l]=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\qquad
\vec w[l+1]=\mathbf P\vec v[l]+\vec w_q.\tag{5-15}$$

<a name="sec-5-6"></a>

### 5.6 Generalized Sidelobe Canceller (GSC): Adaptive Cancellation Under Constraints

The **Generalized Sidelobe Canceller (GSC)** ([Griffiths and Jim, 1982](https://doi.org/10.1109/TAP.1982.1142739)) rewrites constrained LCMV as a spatial active-noise-cancelling headphone. The upper branch applies fixed quiescent weights $\vec w_q$ ($\mathbf C^H\vec w_q=\vec f$) to capture target plus sidelobe interference $d$. The lower branch passes $\vec x$ through a **blocking matrix $\mathbf B$** satisfying $\mathbf C^H\mathbf B=\mathbf 0$ (adjacent differences, unitary QR, or an Adaptive Blocking Matrix, ABM) to block target speech and extract pure interference references $\vec u=\mathbf B^H\vec x$, which unconstrained adaptive filter $\vec h$ subtracts from $d$.

![Figure 17: Block diagram of the Generalized Sidelobe Canceller (GSC)](../figures_en/fig17_gsc.png)

For **any finite** $\vec h$, the combined weight satisfies the linear constraints by construction. Under $\mathbf R_{nn}\succ\mathbf 0$ and a full nullspace basis, the Wiener optimum $\vec h_{\mathrm{opt}}=(\mathbf B^H\mathbf R_{nn}\mathbf B)^{-1}\mathbf B^H\mathbf R_{nn}\vec w_q$ matches LCMV / MVDR element for element ([Breed and Strauss, 2002](https://doi.org/10.1109/LSP.2002.800506); verified in [E05-05](#e05-05)):

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\qquad
e=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\qquad
\mathbf C^H\vec w=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

#### Worked Example 5-3 and 2-Mic GSC Target-Leakage X-Ray (Figure 199)

On a half-wavelength $2$-mic ULA ($0^\circ$ target $\vec a_0=[1,1]^\top$, $60^\circ$ interferer $\vec a_{60}\approx[1,-0.913+0.409\mathrm j]^\top$), choose $\vec w_q=[0.5,0.5]^\top$ and $\mathbf B=[1,-1]^\top$. Upper leakage is $g_u\approx 0.044+0.204\mathrm j$, while the lower branch blocks target ($\mathbf B^H\vec a_0=0$) and extracts strong interference $g_\ell\approx 1.913-0.409\mathrm j$. The Wiener canceller weight and online complex NLMS update are

$$h_{\mathrm{opt}}=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*}\approx -0.107\mathrm{j},\tag{5-17}$$

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

**GSC's Achilles' heel: target leakage and self-cancellation.** If the talker steps off axis (say $15^\circ$), target speech no longer cancels inside the blocking output $u=x_1-x_2$ and leaks into the lower branch. Unable to tell leaked speech from interference, the adaptive filter $\vec h$ subtracts the talker straight out of the upper branch (Figure 199). Practical GSC therefore requires three guards: (1) **freeze $\vec h$ updates** whenever speech presence probability is high (listen in [E05-10](#e05-10)); (2) cap weight norms to prevent blow-up; and (3) deploy an Adaptive Blocking Matrix (ABM) to track room transfer functions.

![Figure 199: Internal signal-flow X-ray of a 2-mic GSC and target-leakage self-cancellation](../figures_en/fig199_gsc_two_mic_xray.png)

> **How to read Figure 199**: (a) Internal X-ray of $2$-mic GSC—on axis ($0^\circ$), $s_1=s_2$ leaves zero speech in the lower blocking output $u=x_1-x_2$; at $15^\circ$ offset, speech leaks downward and gets subtracted by adaptive filter $\vec h$. (b) Computed bar chart: on-axis $0^\circ$ (green) holds `0.0 dB` target while crushing interference by `−12.5 dB`, whereas $15^\circ$ mismatch (hatched red) self-cancels the target voice by `−2.3 dB`.

<a name="sec-5-7"></a>

### 5.7 Post-Filtering: Bridging Single-Channel SPP to Neural Masks

Limited sensor count and small low-frequency apertures leave diffuse noise and late reverberation in the beamformer output. **Post-filtering** multiplies each output time–frequency bin by a real nonnegative gain $G[k,\ell]$. Three classic noise-estimation families cover the main trade-offs:

| Family | Key Reference | Core Mechanism and Boundary |
|---|---|---|
| **Zelinski cross-spectrum** | [Zelinski, 1988](https://doi.org/10.1109/ICASSP.1988.197172) | Estimates uncorrelated noise as $A-C$ on aligned channels and scales by $\|\vec w\|_2^2$; underestimates correlated low-frequency diffuse noise ([E05-07](#e05-07)) |
| **McCowan correction** | [McCowan and Bourlard, 2003](https://doi.org/10.1109/TSA.2003.818212) | Divides by $1-\Gamma_{12}$ to correct diffuse coherence; needs a denominator floor as $\Gamma_{12}\to 1$ at low frequency |
| **LSA / OM-LSA** | [Ephraim and Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550); [Cohen and Berdugo, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf) | Log-spectral amplitude criterion + geometric blending with per-bin speech presence probability $p_s$, curbing musical noise |

The modern bias-corrected Zelinski output residual noise estimate ($M\ge 2$) is

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

<a name="sec-5-7-1"></a>

#### 5.7.1 Time–Frequency Speech Presence Probability (SPP) and MCRA

Frame-level VAD outputs only a hard $0/1$ switch for the whole frame. **Speech Presence Probability (SPP)** assigns a continuous probability to every bin $[k,\ell]$. **Minima Controlled Recursive Averaging (MCRA)** ([Cohen and Berdugo, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)) tracks sliding-window power minima per bin to derive gating probability $p_n[k,\ell]$ (here $p_n\to 1$ signals speech and freezes noise tracking; do not invert it as noise probability) and recursively updates residual noise PSD $\hat\lambda_d[k,\ell]$ (rule N4):

$$\begin{aligned}
\tilde\alpha_d[k,\ell]&=\alpha_d+(1-\alpha_d)\,p_n[k,\ell],\\
\hat\lambda_d[k,\ell+1]&=\tilde\alpha_d[k,\ell]\hat\lambda_d[k,\ell]
+\big(1-\tilde\alpha_d[k,\ell]\big)|Y[k,\ell]|^2.
\end{aligned}\tag{5-20}$$

<a name="sec-5-7-2"></a>

#### 5.7.2 Wiener, LSA, and OM-LSA Post-Filtering (with Figure 51)

Given output power $\Phi_{yy}$ and noise PSD $\hat\lambda_d$, the floored **single-channel Wiener post-filter** ($G_{\min}\in(0,1)$, guarding the denominator against zero) is

$$r=\hat\lambda_d/\Phi_{yy},\qquad
G=\max(1-r,G_{\min}),\qquad
\hat S=GY.\tag{5-21}$$

Matching perceptual log-loudness, the **LSA** estimator defines a priori SNR $\xi=\phi_s/\hat\lambda_d$, a posteriori SNR $\gamma=|Y|^2/\hat\lambda_d$, and $\nu=\frac{\xi}{1+\xi}\gamma$, coupled with Decision-Directed (DD) smoothing ($\alpha_{\mathrm{DD}}\in[0.95,0.98]$) to suppress variance:

$$\begin{aligned}
G_{H_1}&=\frac{\xi}{1+\xi}\exp\!\left(\frac{1}{2}E_1(\nu)\right),\qquad
E_1(\nu)=\int_\nu^\infty\frac{e^{-t}}{t}\,\mathrm{d}t,\\
\hat\xi[k,\ell]&=\alpha_{\mathrm{DD}}\frac{|G[k,\ell-1]Y[k,\ell-1]|^2}{\hat\lambda_d[k,\ell-1]}
+(1-\alpha_{\mathrm{DD}})\max\!\big(\gamma[k,\ell]-1,\,0\big).
\end{aligned}\tag{5-22}$$

Introducing prior speech-absence probability $q_0=P(H_0)$ and Bayesian posterior $p_s$ produces the **OM-LSA geometric gain**:

$$\begin{aligned}
\Lambda&=(1+\xi)\exp\!\left(-\frac{\gamma\xi}{1+\xi}\right),\qquad
p_s=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1},\\
G&=G_{H_1}^{p_s}G_{\min}^{1-p_s}.
\end{aligned}\tag{5-23}$$

![Figure 51: Prior absence probability, Bayesian speech posterior, and geometric vs. arithmetic gain blending](../figures_en/fig51_omlsa_probability.png)

> **How to read Figure 51**: Here $\xi=3$, $G_{H_1}=0.8$, and $G_{\min}=0.1$. In (a), posterior $p_s$ rises monotonically toward $1$ with $\gamma$ (at $\gamma=4$, $q_0=0.5$ gives $p_s=0.834$ and $q_0=0.2$ gives $p_s=0.953$). In (b), by weighted AM–GM, geometric blending (solid) approaches floor $G_{\min}$ more gently than arithmetic mixing (dashed blue), curbing musical artifacts.

<a name="sec-5-7-3"></a>

#### 5.7.3 Musical Noise and Worked Example 5-4

Rapidly fluctuating bin gains create metallic warbling called **musical noise**. Three practical knobs suppress it: raising gain floor $G_{\min}$ (e.g., to $-12\ \mathrm{dB}$), increasing DD smoothing $\alpha_{\mathrm{DD}}$, and using spectral over-subtraction $\alpha_{\mathrm{os}}>1$ conservatively.

**Worked Example 5-4 (Zelinski Underestimation Under Correlated Noise).** Consider three aligned mics with target $\phi_s=3$, correlated noise $\mathbf R_{nn}=0.7\mathbf I+0.3\vec 1\vec 1^\top$, and equal weights $\vec w=\vec 1/3$. True output noise is $0.533$, calling for Wiener gain $0.849$. Ignoring positive correlation, Zelinski Eq. (5-19) absorbs the $0.3$ common noise into speech, underestimating noise as $0.233$ and setting an overly high gain of $0.934$.

**Natural Bridge to Neural Masks.** Both MCRA's $p_n[k,\ell]$ and OM-LSA's $p_s[k,\ell]$ rely on single-channel energy statistics to label each time–frequency bin as speech or noise, which falters under nonstationary competing talkers. Handing that "time–frequency labeler" role to a deep neural network and feeding its soft masks back into §5.3 MVDR to estimate clean $\hat{\mathbf R}_{nn}$ and $\hat{\mathbf R}_{ss}$ produces modern industry's dominant **neural mask-guided beamformer** (§5.9).

<a name="sec-5-8"></a>

### 5.8 Spherical-Harmonic 3D Beamforming (Extension Pointer)

Mounting microphones on a rigid spherical shell achieves mirror-free, rotation-invariant 3D beamforming via orthogonal spherical harmonics $Y_l^m(\Omega)$. An $N$-th-order sphere reaches the Uzkov-analogous maximum directivity $Q_{\max}=(N+1)^2$ in every 3D direction, with Tikhonov radial regularization guarding the low-frequency $(\kappa R)^{-2l}$ noise cliff. Full derivations—coordinates, open/rigid weights, FOA (ACN / SN3D) encoding, and head-tracked rotation—live in **[Chapter 14 §§14.2–14.4](14_spatial-wearable-arrays.md#sec-14-2)** and **[Appendix C §18.6](18_appendix-advanced-math.md#sec-18-6)** (see [E05-09](#e05-09) for tetrahedral sampling). Next, we turn to neural mask-guided beamforming.

<a name="sec-5-9"></a>

### 5.9 Deep Neural Network (DNN) Mask-Guided Beamforming

**Mask-based statistical beamforming** marries deep learning's nonstationary scene awareness with analytical beamforming's distortionless guarantees. Instead of rewriting waveforms directly, the network acts as an intelligent time–frequency labeler predicting real nonnegative soft masks $m_s[k,\ell], m_n[k,\ell]\in[0,1]$. Mask-weighted multichannel snapshots then build spatial covariances for analytical MVDR, Souden, or GEV solvers (Figure 97).

![Figure 97: Hybrid bridge from neural time-frequency masks to analytical beamforming](../figures_en/fig97_mask_guided_beamforming.png)

At fixed bin $k$, let $W_c=\sum_\ell m_c[k,\ell]$ be the mask sum for class $c\in\{s,n\}$ and $\varepsilon>0$ a positive floor. Batch mask spatial covariances are guaranteed positive semidefinite by mask nonnegativity (streaming pipelines use causal exponential forgetting $\lambda_{\mathrm{f}}$; boundaries in [E05-12](#e05-12)):

$$D_c=\max(W_c,\varepsilon),\qquad
\mathbf Q_c=\sum_\ell m_c[k,\ell]\vec x[k,\ell]\vec x^H[k,\ell],\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.\tag{5-24}$$

<a name="sec-5-9-1"></a>

#### 5.9.1 Practical RTF Estimation (CS vs. CW) and Souden MVDR / GEV-BAN Unity

Once $\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$ are available, three geometry-free solvers complete the chapter's algebraic unification in reverberant rooms:

1. **Covariance Whitening RTF (CW-RTF)** ([Markovich-Golan and Gannot, 2015](https://doi.org/10.1109/ICASSP.2015.7178028); [Gannot et al., 2017](https://doi.org/10.1109/TASLP.2016.2647702)): Unlike direct subtraction $\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ (CS), which can lose positive semidefiniteness under finite snapshots, CW whitens by $\hat{\mathbf R}_{nn}^{-1/2}$, extracts the Principal Eigenvector ($\operatorname{PEV}$), unwhitens, and normalizes to reference Mic $r$ before invoking MVDR Eq. (5-7):

$$\begin{aligned}
\tilde{\mathbf R}_{xx}&=\hat{\mathbf R}_{nn}^{-1/2}\hat{\mathbf R}_{xx}\hat{\mathbf R}_{nn}^{-H/2},\qquad
\vec v_{\max}=\operatorname{PEV}(\tilde{\mathbf R}_{xx}),\\
\hat{\vec d}&=\hat{\mathbf R}_{nn}^{1/2}\vec v_{\max},\qquad
\hat{\vec a}_{\mathrm{CW}}=\hat{\vec d}/\hat d_r.
\end{aligned}\tag{5-25}$$

2. **Souden Trace-Normalized MVDR** ([Souden et al., 2010](https://doi.org/10.1109/TASL.2009.2025790)) **and GEV + Blind Analytic Normalization (BAN)** ([Warsitz and Haeb-Umbach, 2007](https://doi.org/10.1109/TASL.2007.898454)): Maximizing the narrowband output-SNR Rayleigh quotient $\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}$ yields generalized eigenproblem $\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v$, paired either with positive scalar $g_{\mathrm{BAN}}$ or Souden's reference-mic closed form:

$$\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v,\qquad
g_{\mathrm{BAN}}=\frac{\sqrt{\|\hat{\mathbf R}_{nn}\vec v\|_2^2/M}}{\vec v^H\hat{\mathbf R}_{nn}\vec v},\qquad
\vec w_{S,r}=\frac{\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss}\vec e_r}{\operatorname{tr}(\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss})}.\tag{5-26}$$

**Five-Way Algebraic Unification.** Under a rank-$1$ target model $\mathbf R_{ss}=\phi_s\vec b\vec b^H$ ($q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$), **MVDR, MPDR, GSC, Souden MVDR, GEV, and rank-1 SDW-MWF are all collinear along the exact same optimal direction $\mathbf R_{nn}^{-1}\vec b$**. Every one attains the identical maximum narrowband output SNR, differing only by a per-frequency scalar post-filter!

**The "synchronized stopwatch" picture: why industry prefers Souden / CW-MVDR over raw GEV-BAN.** Imagine hundreds of frequency bins as musicians playing together. **Souden MVDR** automatically multiplies by $b_r^*$—avoiding division by near-zero $b_r$ while syncing every bin to the reference microphone's "stopwatch"—preserving both amplitude and cross-frequency phase. **GEV-BAN**, using real positive scalar $g_{\mathrm{BAN}}>0$, equalizes loudness across bins but leaves an arbitrary phase rotation $e^{\mathrm j\varphi_c}$ at each frequency. Each musician resets their stopwatch randomly, so per-bin SNR looks spotless while the reconstructed time-domain waveform scrambles irreversibly (Figure 68; unfixable by any constant delay, proved in [E05-15](#e05-15)).

| Mask Beamformer | Rank-1 Closed-Form Weight | Response to Reference Image $b_r S$ | Cross-Frequency Phase & Gain Fidelity |
|---|---|---|---|
| Raw GEV | $c\,\mathbf R_{nn}^{-1}\vec b$ | Arbitrary complex scalar | Both magnitude and phase distorted per bin |
| GEV-BAN (Eq. 5-26) | $e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\frac{\|\vec b\|_2}{\sqrt M}$ | Normalized gain, arbitrary phase $e^{-\mathrm j\varphi_c}$ | Restores magnitude spectrum; loses reference phase |
| **CW-RTF / Souden MVDR** | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | **Exactly $1$** | Preserves reference magnitude & phase (full-rank limit in [E05-11](#e05-11)) |
| Rank-1 SDW-MWF (Eq. 5-14) | $G_\mu\vec w_{\mathrm{MVDR}}$ | Real Wiener shrinkage $G_\mu\in(0,1)$ | Zero extra phase bias; minimizes weighted MSE |

![Figure 68: Equal-power two-tone waveforms distorted by cross-frequency phase rotation](../figures_en/fig68_phase_reference.png)

> **How to read Figure 68**: Holding $500\ \mathrm{Hz}$ fixed and multiplying $1500\ \mathrm{Hz}$ by $-1$ (red) or $+\mathrm j$ (green) leaves steady-state power identical at $0.010$, yet visibly corrupts the waveform (MSE $0.000$, $0.020$, $0.010$), proving why cross-frequency phase anchoring matters.

**Evolution of Neural Spatial Filtering.** After early mask-plus-MVDR hybrids (Heymann 2016; Erdogan 2016), researchers introduced neural weight predictors such as FaSNet and EaBNet.

More recent end-to-end designs include nonlinear time–frequency filtering (FT-JNF, [Tesch and Gerkmann, 2023](https://doi.org/10.1109/TASLP.2022.3221046)), full-band/subband mapping (TF-GridNet, [Wang et al., 2023](https://doi.org/10.1109/TASLP.2023.3304482)), and streaming narrowband–crossband architectures (SpatialNet, [Quan and Li, 2024](https://doi.org/10.1109/TASLP.2024.3357036)). End-to-end models raise ceiling scores but surrender hard distortionless and WNG guarantees. For cross-array generalization and low ASR error rates, **causal neural masks + CW/Souden MVDR + WNG guards** remain the production workhorse.

<a name="sec-5-9-2"></a>

#### 5.9.2 Executable Baseline and Deployment Checks

Chapter 5's pure-NumPy reference code implements DSB, diffuse coherence, loaded MVDR / superdirectivity, LCMV, GSC, and Wiener post-filtering using uniform $y=\vec w^H\vec x$ and `(channel, freq, frame)` tensor order (transpose the first two axes when interfacing with Chapter 8's `(freq, channel, frame)` layout). Every solver uses linear solves rather than explicit matrix inversion and rejects singular or non-Hermitian inputs.

Before shipping or wrapping external libraries, verify three safeguards:

- **Empty-mask and ill-conditioning fallback**: Monitor condition number and $\mathrm{WNG}_{\mathrm{dB}}$ continuously, falling back click-free to previous weights or DSB on empty masks or double-talk shocks.
- **Third-party API formulas**: Check whether BAN includes the $1/\sqrt M$ factor and whether SDW-MWF hard-codes rank-$1$ trace shortcuts instead of full Eq. (5-13).
- **Enhancement vs. imaging**: Acoustic imaging tools like Acoular (Chapter 12) output spatial power maps rather than listenable speech waveforms.

<a name="sec-5-10"></a>

### 5.10 Master Comparison of Beamforming Algorithms

The table below compares every major beamforming family across objective, required statistics, fidelity, and dominant failure modes:

| Method | Criterion | Priors / Statistics | Fidelity & Latency | Primary Failure Modes |
|---|---|---|---|---|
| **DSB** | Aligned equal average | Steering vector | Zero convergence lag; WNG hits ceiling $M$ | Fat low-frequency beam, no nulls, aliasing |
| **MVDR / Loaded MVDR** | Min noise s.t. $\vec w^H\vec a=1$ | Noise-only $\mathbf R_{nn}$, steering/RTF | Preserves reference phase; needs SCM smoothing | Ill-conditioning, mismatch, target-leakage cancellation |
| **Superdirective / DMA** | Max diffuse DI | Geometry, $\mathbf\Gamma$ or delay ratio | Precomputed / sub-ms latency | Low-frequency WNG crash, $1/f^3$ MEMS noise, gasket leaks |
| **LCMV** | Multi-constraint min noise | $\mathbf R_{nn}$, $\mathbf C,\vec f$ | Exact nulls, flat tops, binaural cues | Constraints exhaust DoFs; model mismatch |
| **GSC** | Unconstrained nullspace LMS | $\vec w_q$, blocking $\mathbf B$ | Low time-domain latency; equals LCMV at convergence | Target leakage into lower branch triggers self-cancellation |
| **MWF / SDW-MWF** | Minimize $J_s+\mu J_n$ | $\mathbf R_{ss},\mathbf R_{nn}$, ref mic | Continuous $\mu$ trade-off; zero extra phase bias | Stat mismatch; excessive $\mu$ muffles voice |
| **Mask + MVDR** | DNN SCM + analytical solve | Trained masks + multi-mic STFT | CW/Souden keeps phase; low ASR distortion | Mask leakage, unseen-array mismatch |
| **All-Neural Spatial** | Loss-driven end-to-end map | Training set & fixed geometry | Lookahead-dependent; no hard analytic bounds | Unseen-array generalization, NPU compute limits |

Relative to reference Mic $\vec e_r$, linear beamformer **Noise Reduction** is defined as

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-27}$$

Always report true target gain and output SINR alongside $\mathrm{NR}_{\mathrm{ref}}$ so uniform gain attenuation cannot masquerade as noise reduction.

#### Matched-Input Benchmark: Nulls, WNG, and Target Loss

On a $4$-mic ULA ($x=[0,4,8,12]\ \mathrm{cm}$, $f=2\ \mathrm{kHz}$), steer nominally to $0^\circ$ while the **true target sits off at $10^\circ$** (power $1$) alongside a $40^\circ$ interferer (power $10$) and unit white noise (input SINR $-10.41\ \mathrm{dB}$). All four beamformers share exact $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I_4$ and are scored identically by Eq. (5-28):

$$P_s=|\vec w^H\vec a_{10}|^2,\qquad
P_{in}=10|\vec w^H\vec a_{40}|^2+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).\tag{5-28}$$

| Method | True $10^\circ$ Target Gain | $40^\circ$ Interferer Magnitude | Nominal WNG | Output SINR |
|---|---:|---:|---:|---:|
| DSB | $-0.35\ \mathrm{dB}$ | $0.524$ | $+6.02\ \mathrm{dB}$ | $-5.12\ \mathrm{dB}$ |
| MVDR | $-1.90\ \mathrm{dB}$ | $0.018$ | $+4.70\ \mathrm{dB}$ | **$+2.76\ \mathrm{dB}$** |
| Loaded MVDR ($\alpha_{\mathrm{dl}}=1$) | $-1.46\ \mathrm{dB}$ | $0.153$ | $+5.27\ \mathrm{dB}$ | $+1.28\ \mathrm{dB}$ |
| LCMV ($40^\circ$ hard null) | $-1.96\ \mathrm{dB}$ | $0$ | $+4.63\ \mathrm{dB}$ | $+2.66\ \mathrm{dB}$ |

Four rows summarize the entire chapter. MVDR boosts SINR by over $13\ \mathrm{dB}$, yet its narrower mainlobe attenuates the $10^\circ$-offset target by $1.90\ \mathrm{dB}$. LCMV's hard null spends extra white-noise margin, scoring slightly below MVDR in SINR. Diagonal loading recovers higher WNG and gentler target loss at the cost of a shallower interferer null.

<a name="sec-5-10-1"></a>

#### 5.10.1 Further Reading: Kumatani et al.'s Far-Field Speech Array Survey

For a classic system-level overview, read Kumatani, McDonough, and Raj (*IEEE SPM*, 2012, [DOI](https://doi.org/10.1109/MSP.2012.2205285)). Their room-playback TIMIT tests ($T_{60}\approx 525\ \mathrm{ms}$) confirm our geometry lessons. A compact $8.4\ \mathrm{cm}$ $32$-mic rigid sphere holds ASR Word Error Rate (WER) steady at $10.2\%$ ($28^\circ$) and $9.7\%$ ($68^\circ$). By contrast, a $1.26\ \mathrm{m}$ $64$-mic linear array reaches $9.3\%$ at $28^\circ$ but degrades to $12.8\%$ near endfire ($68^\circ$) from aperture foreshortening. Higher front-end SNR never guarantees lower back-end WER—co-validate both ends.

> **Chapter Summary and Cross-Chapter Handoff**: DSB sets the white-noise gain ceiling $M$. MVDR whitens interference via $\mathbf R_{nn}^{-1}$ to carve deep nulls while diagonal loading shields against MPDR self-cancellation. Superdirective arrays and DMAs specialize MVDR to diffuse noise under strict WNG and airtightness limits. LCMV, SDW-MWF, and GSC cover multi-constraint control, distortion trade-offs, and unconstrained online cancellation, while SPP post-filtering and neural masks extend physical arrays into complex nonstationary scenes. Carrying this spatial-filtering foundation forward, [Chapter 6 (Acoustic Echo Cancellation)](06_aec.md) confronts the loudest near-end interferer of all: echo from the device's own loudspeaker (AEC).

<a name="sec-5-11"></a>

### 5.11 Chapter Exercises

This section gathers all 20 reproducible exercises for Chapter 5 (`E05-01`–`E05-20`), keeping every ID and anchor intact. Run `E05-01`–`E05-02` in the [spatial constraints set](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), `E05-03` in the [spatial precision set](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py), and `E05-04` in the [spatial model set](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py). Run `E05-05`–`E05-17` via the [Chapter 5 experiment suite](../codes/chapters/ch05/chapter05_experiments.py) and `E05-18`–`E05-20` via the [binaural beamforming demo](../codes/chapters/ch05/examples/binaural_beamforming_demo.py) (CLI details in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

The table below organizes all 20 exercises into three tiers—complete Fundamentals and Core Derivations first, then pick starred Advanced extensions as needed:

| Tier | Exercise IDs | Core Topics & Sections |
|---|---|---|
| **Fundamentals** | [E05-01](#e05-01)–[E05-04](#e05-04), [E05-16](#e05-16) | Complex constraint conjugation (§5.5), MVDR null drift & WNG error bound (§5.3), minimum diagonal loading (§5.3), first-order DMA WNG & gasket leak (§5.4.1) |
| **Core Derivations** | [E05-05](#e05-05)–[E05-08](#e05-08), [E05-10](#e05-10), [E05-11](#e05-11), [E05-15](#e05-15) | GSC nullspace unity & freeze (§5.6), Frost projection (§5.5.2), post-filtering (§5.7), MPDR self-cancellation (§5.3), GEV/Souden/MWF unity & phase distortion (§5.9) |
| **★ Advanced & Cross-Chapter** | [E05-09](#e05-09), [E05-12](#e05-12)–[E05-14](#e05-14), [E05-17](#e05-17)–[E05-20](#e05-20) | First-order SH tetrahedron sampling (§5.8), mask nonnegativity & rank jump (§5.9), SOCP norm-ball constraint (§5.3.1), derivative-constrained MSE (§5.5), Kronecker planar array (§5.5), binaural BMVDR/BLCMV cues (§5.5) |

> **Cross-Chapter Linked Exercises**: Three earlier exercises pair directly with this chapter's derivations—
>
> - [Chapter 1 E01-11](01_problem-definition.md#e01-11): MEMS vs. ECM $1/f^3$ differential self-noise budget reversal (links to §5.4.1);
> - [Chapter 2 E02-19](02_basics-signal-model.md#e02-19): 3D spherical vs. 2D cylindrical diffuse coherence mismatch in superdirective arrays (links to §§5.1, 5.4);
> - [Chapter 3 E03-17](03_array-geometry.md#e03-17): rigid-sphere $1.5\times$ low-frequency effective aperture gain (links to §5.8).

<a id="e05-01"></a>

#### E05-01: Why Must Complex Constraints Be Conjugated First?

Set $\mathbf R_{nn}=\mathbf I_2$ and $\mathbf C=\mathbf I_2$, desiring actual complex output responses $\vec w^H\mathbf C=[1,\ +\mathrm{j}]$ on the two basis columns. Compute the weights and actual output responses when passing $[1,\ +\mathrm{j}]^\top$ verbatim as $\vec f$ into Eq. (5-11) versus passing its conjugate $[1,\ -\mathrm{j}]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-01">
<summary>Hint and Full Solution (Vol. 3 · E05-01)</summary>

- **Starting hint**: Substitute $\mathbf R_{nn}=\mathbf I_2$ and $\mathbf C=\mathbf I_2$ into Eq. (5-11) to simplify $\vec w=\vec f$, then evaluate $\vec w^H\mathbf C$ under $y=\vec w^H\vec x$ for both $[1,+\mathrm{j}]^\top$ and its conjugate $[1,-\mathrm{j}]^\top$ to compare the imaginary-part sign.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-01](../solutions_en/exercises/ch05.md#e05-01)
</details>

<a id="e05-02"></a>

#### E05-02: Why Is MVDR Interference Attenuation Not an Exact Null?

Continue Worked Example 5-1's half-wavelength $2$-mic ULA with $0^\circ$ target $\vec a_0=[1,1]^\top$, $30^\circ$ interferer $\vec a_i=[1,+\mathrm{j}]^\top$, and white noise variance $1$. Let linear $\mathrm{INR}=\beta>0$, so $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$, and derive the MVDR weights, $30^\circ$ interferer response, and exact null position in $[-90^\circ,90^\circ]$ for $\beta=1,10,100$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-02">
<summary>Hint and Full Solution (Vol. 3 · E05-02)</summary>

- **Starting hint**: Invert the $2\times 2$ matrix $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$ in Eq. (5-7) to obtain $\vec w(\beta)$, then evaluate $B(30^\circ)=\vec w^H\vec a_i$ and solve $w_1^*+w_2^*e^{\mathrm{j}\pi\sin\theta}=0$ to track how the exact null moves with $\beta$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-02](../solutions_en/exercises/ch05.md#e05-02)
</details>

<a id="e05-03"></a>

#### E05-03: How Does White Noise Gain Bound Worst-Case Steering Error?

With nominal $2$-mic steering $\vec a_0=[1,1]^\top$, compare equal-weight $\vec w_A=[0.5,0.5]^\top$ and differential $\vec w_B=[2,-1]^\top$. Given $\|\vec a_{\mathrm{true}}-\vec a_0\|_2\le\varepsilon_a=0.02$, derive the exact upper bound on $|\vec w^H\vec a_{\mathrm{true}}-1|$ and construct the worst-case perturbation achieving equality.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-03">
<summary>Hint and Full Solution (Vol. 3 · E05-03)</summary>

- **Starting hint**: Write the steering error as $\vec e=\vec a_{\mathrm{true}}-\vec a_0$, use $\vec w^H\vec a_0=1$ to reduce the deviation to $|\vec w^H\vec e|$, and apply the Cauchy–Schwarz inequality to tie the worst-case bound to $\|\vec w\|_2=1/\sqrt{G_{\mathrm{WNG}}}$ and the antiparallel perturbation achieving equality.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-03](../solutions_en/exercises/ch05.md#e05-03)
</details>

<a id="e05-04"></a>

#### E05-04: Minimum Diagonal Loading Required for a Target White Noise Gain

Consider $2$-mic nominal target $\vec a=[1,1]^\top$, interferer $\vec b=[1,+\mathrm{j}]^\top$, unloaded $\mathbf R_{nn}=\mathbf I_2+10\vec b\vec b^H=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$, and absolute loading $\mathbf R_\varepsilon=\mathbf R_{nn}+\varepsilon\mathbf I_2$ ($\varepsilon\ge 0$).

Find the minimum absolute loading $\varepsilon^\star$, corresponding relative factor $\alpha_{\mathrm{dl}}^\star$ in Eq. (5-8), and unloaded interference penalty required to guarantee linear $G_{\mathrm{WNG}}\ge 1.6$ ($2.0412\ \mathrm{dB}$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-04">
<summary>Hint and Full Solution (Vol. 3 · E05-04)</summary>

- **Starting hint**: Parameterize $\mathbf R_\varepsilon$ with $h=11+\varepsilon$, solve Eq. (5-7) for $\vec w_\varepsilon$ and $\|\vec w_\varepsilon\|_2^2$ in closed form, invert $\|\vec w_\varepsilon\|_2^2\le 1/1.6$ for the minimum $\varepsilon^\star$, and substitute $\vec w_{\varepsilon^\star}$ back into the unloaded $\mathbf R_{nn}$ to evaluate interference cost.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-04](../solutions_en/exercises/ch05.md#e05-04)
</details>

<a id="e05-05"></a>

#### E05-05: GSC Nullspace Equivalence to LCMV and Single-Snapshot / Coherent Cancellation Boundaries

Verify two aspects of GSC's algebraic equivalence and statistical boundaries:

1. **Equivalence under a non-orthogonal blocking matrix**: For $3$-mic target $\vec a=\vec 1$, $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, $\vec w_q=\vec 1/3$, and non-orthogonal $\mathbf B=\begin{bmatrix}1&1\\-1&0\\0&-1\end{bmatrix}$, solve for Wiener $\vec h_{\mathrm{opt}}$, verify exact equality with MVDR/LCMV, and check target response for arbitrary $\vec h=[1+2\mathrm{j},-3\mathrm{j}]^\top$.
2. **Single-snapshot zeroing and correlated interference cancellation**: On Worked Example 5-3's single frame ($s=i=1$), compare population $h_{\mathrm{opt}}$ against single-frame zeroing $h_{\mathrm{single}}=(d/u)^*$. Next take orthogonal model $\vec a=[1,1]^\top$, $\vec b=\mathbf B=[1,-1]^\top$, $\mathbb{E}[|s|^2]=\mathbb{E}[|i|^2]=1$, and $\mathbb{E}[is^*]=\rho\in[0,1]$, and derive population $h_{\mathrm{opt}}$ and total output power $\mathbb{E}[|e|^2]$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-05">
<summary>Hint and Full Solution (Vol. 3 · E05-05)</summary>

- **Starting hint**: For part 1, form $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B$ and $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q$ to solve for $\vec h_{\mathrm{opt}}$ and verify $\mathbf B^H\vec a=\vec 0$; for part 2, solve $d-h^*u=0$ on the single frame, then use $\mathbb E[ud^*]=2\rho$ in the correlated model to derive $h_{\mathrm{opt}}$ and $\mathbb E[|e|^2]$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-05](../solutions_en/exercises/ch05.md#e05-05)
</details>

<a id="e05-06"></a>

#### E05-06: What Does One Frost Projection Step Actually Correct?

Consider a $2$-mic, $2$-tap ($M=2,J=2$) time-domain Frost beamformer stacked as `[current 2 mics, previous 2 mics]`, with §5.5.2 block-diagonal $\mathbf C=\mathbf I_2\otimes\vec 1_2$, $\vec f=[1,0]^\top$, $\vec w_0=[0.5,0.5,0,0]^\top$, $\vec x=[1,3,2,0]^\top$, and $\mu_{\mathrm{step}}=0.1$. Compare one unconstrained LMS step against Eq. (5-15) Frost projection.

Next verify complex conjugation on $\mathbf C=[1,+\mathrm{j},0]^\top$, $f=1$, $\vec w_0=\mathbf C/2$, and $\vec x=[1,2\mathrm{j},1-\mathrm{j}]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-06">
<summary>Hint and Full Solution (Vol. 3 · E05-06)</summary>

- **Starting hint**: Compute one unconstrained LMS step $\vec v=\vec w_0-\mu_{\mathrm{step}}y^*\vec x$ to measure how far $\mathbf C^H\vec v$ drifts from $\vec f$, then apply $\mathbf P=\mathbf I-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$ plus $\vec w_q$ to restore the constraint hyperplane, keeping track of conjugation in $y^*$ and $\mathbf C^H$ for the complex case.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-06](../solutions_en/exercises/ch05.md#e05-06)
</details>

<a id="e05-07"></a>

#### E05-07: Zelinski's Nonnegativity Identity, McCowan's Boundary, and OM-LSA Gain Combination

Analyze three properties of §5.7's post-filtering noise estimators and probabilistic gain blending:

1. **Zelinski nonnegativity and mismatch bias**: For $3$-mic, $3$-snapshot $\mathbf X=\begin{bmatrix}1&\mathrm{j}&2\\2\mathrm{j}&1&0\\-1&2&\mathrm{j}\end{bmatrix}$ and $\mathbf\Phi=\frac{1}{3}\mathbf X\mathbf X^H$, compute $\hat\phi_{n,\mathrm{in}}=A-C$ from Eq. (5-19). Prove it equals the mean pairwise squared channel difference (hence always $\ge 0$), and test noiseless mismatched inputs $[1,0.8]^\top$ and $[1,+\mathrm{j}]^\top$.
2. **McCowan coherence correction and $\rho\to 1$ blow-up**: For aligned $2$-mic $A=\phi_s+\sigma_n^2$ and $C=\phi_s+\rho\sigma_n^2$ (known diffuse coherence $\rho$), solve for $(\sigma_n^2,\phi_s)$. Evaluate the exact equal-weight Wiener gain at $\phi_s=3,\sigma_n^2=1,\rho=0.3$, and compare noise-estimate error under a $+0.01$ cross-spectrum perturbation at $\rho=0.3$ versus $\rho=0.99$.
3. **OM-LSA Bayes posterior and geometric vs. arithmetic gain blending**: Following §5.7.2 Eq. (5-23) and Figure 51, fix $\xi=3$, $\gamma=4$, $G_{H_1}=0.8$, and $G_{\min}=0.1$. Across $q_0\in\{0.5,\,0.2,\,0,\,1\}$, compute posterior $p_s$, geometric gain $G_{\mathrm{geo}}=G_{H_1}^{p_s}G_{\min}^{1-p_s}$, and arithmetic mix $G_{\mathrm{arith}}=p_s G_{H_1}+(1-p_s)G_{\min}$, then explain interior vs. endpoint behavior via AM–GM.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-07">
<summary>Hint and Full Solution (Vol. 3 · E05-07)</summary>

- **Starting hint**: For part 1, expand the sum of pairwise squared differences $\hat{\mathbb E}[|x_i-x_j|^2]$ and match it to $A-C$; for part 2, invert the linear system in $(A,C)$ for $(\sigma_n^2,\phi_s)$ and inspect the $1/(1-\rho)$ error blow-up as $\rho\to 1$; for part 3, compute $\nu$, $\Lambda$, and $p_s$ via Eq. (5-23), then compare $G_{\mathrm{geo}}$ and $G_{\mathrm{arith}}$ using weighted AM–GM.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-07](../solutions_en/exercises/ch05.md#e05-07)
</details>

<a id="e05-08"></a>

#### E05-08: Why Does Target Leakage in MPDR Trigger Self-Cancellation Under Steering Mismatch?

With true white noise $\mathbf I_2$ and fixed constraint $\vec a=[1,1]^\top$, substitute target-contaminated $\mathbf I_2+\eta\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$ ($\eta\in\{0,1,10,100\}$) into Eq. (5-7) per §5.3 MPDR. Compare weights, true target response, and output white-noise power for exact match ($\vec a_{\mathrm{true}}=\vec a$) versus mismatch ($\vec a_{\mathrm{true}}=\vec b=[1,+\mathrm{j}]^\top$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-08">
<summary>Hint and Full Solution (Vol. 3 · E05-08)</summary>

- **Starting hint**: Show first that under exact match the target term $\eta|\vec w^H\vec a|^2=\eta$ is constant and leaves the optimal weights unchanged; under mismatch, recognize that $\mathbf I_2+\eta\vec b\vec b^H$ has the same structure as the interferer covariance in E05-02 and track how $\vec w^H\vec b$ collapses as $\eta$ grows.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-08](../solutions_en/exercises/ch05.md#e05-08)
</details>

<a id="e05-09"></a>

#### E05-09: Why Might Four Microphones Fail to Sample Four First-Order Spherical Harmonics?

Using unnormalized real basis $[1,x,y,z]$ spanning the same 4D space as $l=0,1$ in [Appendix C Eq. (18-21)](18_appendix-advanced-math.md#sec-18-6-3), compare the $4\times 4$ sampling matrix $\mathbf A$, Gram matrix, rank, singular values, and condition number for four equatorial points $(\pm 1,0,0),(0,\pm 1,0)$ versus four regular-tetrahedron vertices $\frac{1}{\sqrt 3}(\pm 1,\pm 1,\pm 1)$ (even number of minus signs).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-09">
<summary>Hint and Full Solution (Vol. 3 · E05-09)</summary>

- **Starting hint**: Substitute each 4-mic coordinate set into the row basis $[1,x,y,z]$ to form $4\times 4$ matrix $\mathbf A$; check why the equatorial $z$-column vanishes (rank deficiency), then compute $\mathbf A^\top\mathbf A$ for the regular tetrahedron to inspect column orthogonality and condition number.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-09](../solutions_en/exercises/ch05.md#e05-09)
</details>

<a id="e05-10"></a>

#### E05-10: Why Does Sample-by-Sample GSC Require Freezing Target Leakage?

In a $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ ($32000$-sample) time-domain GSC pipeline, target $s[n]$ speaks only on $[0.6,2.0)\ \mathrm{s}$ and interferer $i[n]$ only on $[0,0.5)\ \mathrm{s}$. A $-4\%$ target gain error on Mic $2$ yields $d=0.98s+0.75i$ and blocking output $u=0.02s+0.25i$.

Run real sample-by-sample NLMS via Eq. (5-18) ($h=0,\ \mu_{\mathrm{step}}=0.1,\ \varepsilon=10^{-8}$). Predict and verify projection gain $g_p$ and normalized RMSE over steady-state window $[16000,30000)$ across "always-adapt" versus "freeze after interferer" using these four synthetic WAVs:

- [Target Reference](../codes/chapters/ch05/audio/gsc_reference.wav) | [Dual-Mic Input](../codes/chapters/ch05/audio/gsc_array.wav) | [Always-Adapt Output](../codes/chapters/ch05/audio/gsc_always_adapt.wav) | [Gate-Frozen Output](../codes/chapters/ch05/audio/gsc_gate_frozen.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-10">
<summary>Hint and Full Solution (Vol. 3 · E05-10)</summary>

- **Starting hint**: Analyze the two active intervals separately: during the interferer-only segment $[0,0.5)\ \mathrm{s}$, NLMS converges toward $h=0.75/0.25=3$, whereas in the target-only segment $[0.6,2.0)\ \mathrm{s}$, continued adaptation drives $h$ toward $0.98/0.02=49$ via the $0.02s$ leakage and cancels the target.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-10](../solutions_en/exercises/ch05.md#e05-10)
</details>

<a id="e05-11"></a>

#### E05-11: Reference Image, Scale Distortion, and Full-Rank Breakdown Across GEV, Souden MVDR, and MWF

Fixing $\mathbf R_{nn}=\operatorname{diag}(2,1)$ and source power $\phi_s=3$, test two parts of §5.9.1's unity:

1. **Scaling and total MSE**: With $\vec a=[1,1]^\top$ and $\mathbf R_{ss}=3\vec a\vec a^H$ (reference Mic $1$), compare GEV eigenvector $\vec v$ normalized to $v_2=1$, $2\vec v$, MVDR, and standard MWF ($\mu=1$) in output SNR and reference MSE.
2. **Souden complex reference image and full-rank breakdown**: Switch to unnormalized $\vec b=[2,1+\mathrm{j}]^\top$ ($\mathbf R_{ss}=3\vec b\vec b^H$), compute Eq. (5-26) Souden weights $\vec w_{S,r}$ for $r=1,2$, and compare against Mic-$2$ MWF. Finally switch to full-rank target $\mathbf R_{ss}=\operatorname{diag}(2,1)$, $\mathbf R_{nn}=\mathbf I_2$ ($r=1$) and contrast general Eq. (5-13) against rank-$1$ trace shortcuts and Souden trace normalization.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-11">
<summary>Hint and Full Solution (Vol. 3 · E05-11)</summary>

- **Starting hint**: For part 1, compute $\mathbf R_{nn}^{-1}\vec a$ and $q=\vec a^H\mathbf R_{nn}^{-1}\vec a$ to verify that all four weight vectors are collinear (yielding identical output SNR) while differing sharply in total MSE $J_s+J_n$; for part 2, evaluate Eq. (5-26) for $r=1,2$ to check complex reference preservation, then contrast general Eq. (5-13) against the rank-$1$ trace formula on full-rank $\mathbf R_{ss}=\operatorname{diag}(2,1)$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-11](../solutions_en/exercises/ch05.md#e05-11)
</details>

<a id="e05-12"></a>

#### E05-12: Mask Nonnegativity, Effective Sample Size, and Rank Jumps from Per-Channel Pre-Filtering

Verify two mathematical boundaries of §5.9 mask statistics:

1. **Nonnegativity and Kish $N_{\mathrm{eff}}$**: On orthogonal frames $\vec x_1=[1,0]^\top,\vec x_2=[0,1]^\top$ in Eq. (5-24) ($\varepsilon=10^{-12}$), explain why negative masks $[2,-1]$ must be rejected. Compare weight sum $W$, nonzero frame count, and effective sample size $N_{\mathrm{eff}}=(\sum_\ell m_\ell)^2/\sum_\ell m_\ell^2$ across $[1,1]$, $[1,0]$, and tiny equal masks $[c,c]$ with $0<c\ll\varepsilon$.
2. **Per-channel square-root mask pre-filtering**: On two identical frames $\vec x_1=\vec x_2=[1,1]^\top$ (true rank $1$), form $\vec z_\ell=\sqrt{\vec m_\ell}\odot\vec x_\ell$ before averaging outer products. Compare constant unequal masks $\vec m_1=\vec m_2=[1,1/4]^\top$ and alternating masks $\vec m_1=[1,1/4]^\top,\vec m_2=[1/4,1]^\top$ on RTF and covariance rank (see [Middelberg et al., accepted at IWAENC 2026, §3.1](https://arxiv.org/abs/2607.26623)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-12">
<summary>Hint and Full Solution (Vol. 3 · E05-12)</summary>

- **Starting hint**: For part 1, inspect $\vec v^H\hat{\mathbf R}_{cc}\vec v=\sum_\ell m_c|\vec v^H\vec x_\ell|^2/D_c$ to see how negative weights break positive semidefiniteness and compare $W$ vs. Kish $N_{\mathrm{eff}}$ under uniform scaling; for part 2, average the pre-filtered outer products directly to see how unequal masks bias RTFs and alternating masks inflate rank from $1$ to $2$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-12](../solutions_en/exercises/ch05.md#e05-12)
</details>

<a id="e05-13"></a>

#### E05-13: Why Does a Worst-Case Norm-Ball Constraint Not Hold Unit Nominal Gain?

For $2$-mic nominal steering $\vec a_0=[1,1]^\top$, white noise $\mathbf R_{nn}=\mathbf I_2$, and uncertainty ball $\|\vec e\|_2\le\varepsilon_a=0.2$, solve §5.3.1's worst-case optimization analytically without a convex solver, and verify nominal response and true $G_{\mathrm{WNG}}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-13">
<summary>Hint and Full Solution (Vol. 3 · E05-13)</summary>

- **Starting hint**: Rewrite the worst-case ball constraint as $|\vec w^H\vec a_0|-\varepsilon_a\|\vec w\|_2\ge 1$, apply Cauchy–Schwarz ($|\vec w^H\vec a_0|\le\|\vec a_0\|_2\|\vec w\|_2$) to bound $\|\vec w\|_2$ and find the collinear optimum $\vec w=[t,t]^\top$, then compute nominal $G_{\mathrm{WNG}}$ from the full definition in Eq. (5-3) rather than $1/\|\vec w\|_2^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-13](../solutions_en/exercises/ch05.md#e05-13)
</details>

<a id="e05-14"></a>

#### E05-14: Local Complex-Response Flatness vs. Total Noisy Dual-Tone MSE Under Derivative Constraints

Using §5.5 Figure 50's $3$-mic array ($[-0.04,0,0.04]\ \mathrm{m},\ f_s=16\ \mathrm{kHz}$) and $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, compare single-constraint MVDR $\vec w_V=[4,2,1]^\top/7$ and zero-derivative LCMV $\vec w_D=[4,5,4]^\top/13$.

The test signal is a dual-tone cosine arriving at offset $\theta_s\approx 7.8439^\circ$ ($1\ \mathrm{kHz}$ and $3\ \mathrm{kHz}$ correspond to $\phi=0.1,0.3\ \mathrm{rad}$, amplitude $0.08$ each) in white noise of variance $0.02^2\operatorname{diag}(1,2,4)$. Verify complex responses at $\phi=0.2\ \mathrm{rad}$, and compare analytical expected MSE against actual synthetic WAV MSE over $[2400,29600)$:

- [Common Reference](../codes/chapters/ch05/derivative_audio/derivative_reference.wav) | [3-Mic Observation](../codes/chapters/ch05/derivative_audio/derivative_array.wav) | [Single-Constraint Output](../codes/chapters/ch05/derivative_audio/derivative_single.wav) | [Derivative-Constrained Output](../codes/chapters/ch05/derivative_audio/derivative_constrained.wav) | [Standalone audio manifest](../codes/chapters/ch05/derivative_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-14">
<summary>Hint and Full Solution (Vol. 3 · E05-14)</summary>

- **Starting hint**: Substitute the symmetric 3-mic steering vector $\vec a(\phi)=[e^{-\mathrm{j}\phi},1,e^{+\mathrm{j}\phi}]^\top$ into $\vec w_V^H\vec a(\phi)$ and $\vec w_D^H\vec a(\phi)$ to see how symmetry cancels the first-order imaginary phase bias, then decompose total dual-tone MSE into target distortion power across both tones plus output noise power $\vec w^H\mathbf R_{nn}\vec w$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-14](../solutions_en/exercises/ch05.md#e05-14)
</details>

<a id="e05-15"></a>

#### E05-15: Identical Per-Bin SNR—Why Does Cross-Frequency Phase Rotation Still Corrupt the Waveform?

Using §5.9 Figure 68's dual-tone model ($500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$ cosines of amplitude $0.1$ each; steady-state window $[2400,29600)$ of $27200$ samples), hold the $500\ \mathrm{Hz}$ weight fixed and scale the $1500\ \mathrm{Hz}$ weight by $c=-1$ (**high-frequency sign flip**) and $c=+\mathrm{j}$ (**high-frequency quadrature**). Compute steady-state power, reference error power $P_e$, and NMSE, prove that no constant delay $\tau$ can compensate either distortion, and listen to these three synthetic WAVs:

- [Original Phase Reference](../codes/chapters/ch05/phase_audio/phase_reference.wav) | [High-Frequency Sign Flip](../codes/chapters/ch05/phase_audio/phase_flip.wav) | [High-Frequency Quadrature](../codes/chapters/ch05/phase_audio/phase_quadrature.wav) | [Standalone audio manifest](../codes/chapters/ch05/phase_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-15">
<summary>Hint and Full Solution (Vol. 3 · E05-15)</summary>

- **Starting hint**: Verify equal steady-state power and $P_e$ via orthogonal cosine powers first; to prove no constant delay $\tau$ can compensate either distortion, test whether $2\pi f_1\tau\equiv 0$ and $2\pi f_2\tau\equiv\Delta\phi\pmod{2\pi}$ admit any common solution at $f_1=500\ \mathrm{Hz}$ and $f_2=1500\ \mathrm{Hz}$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-15](../solutions_en/exercises/ch05.md#e05-15)
</details>

<a id="e05-16"></a>

#### E05-16: Low-Frequency White-Noise Amplification and $5^\circ$ Gasket Leakage in a First-Order DMA

Take a compact endfire $2$-mic first-order cardioid DMA ($\alpha=1$, $d=1\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, equalized to exact unit on-axis gain). Derive the exact equalized linear WNG formula, compute $\mathrm{WNG}_{\mathrm{dB}}$ at $200\ \mathrm{Hz}$ and $100\ \mathrm{Hz}$, and evaluate the rear $180^\circ$ residual magnitude gain at $200\ \mathrm{Hz}$ when Mic $2$ suffers a $\delta\phi=+5^\circ$ gasket-leakage phase shift.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-16">
<summary>Hint and Full Solution (Vol. 3 · E05-16)</summary>

- **Starting hint**: Write the unequalized endfire cardioid response $B_{\mathrm{raw}}(f,0^\circ)=1-e^{-\mathrm{j}2\kappa d}$ with magnitude $2|\sin(\kappa d)|$, combine it with $\|\vec w_{\mathrm{raw}}\|_2^2=2$ to derive $G_{\mathrm{WNG}}(f)=2\sin^2(\kappa d)$, and then multiply Mic 2 by $e^{+\mathrm{j}\delta\phi}$ to compute the $180^\circ$ rear leakage relative to the nominal and actual forward gain.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-16](../solutions_en/exercises/ch05.md#e05-16)
</details>

<a id="e05-17"></a>

#### E05-17: When Is Planar Kronecker Decomposition Exact—and When Does It Collaterally Wipe Out Bystanders?

Consider a $2\times 2$ uniform rectangular planar array with $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$ and broadside target $(0,0)$:

1. **Exact equivalence under separable noise**: Set $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$, where

    $$\mathbf R_x=\begin{bmatrix}2&-\mathrm{j}\\\mathrm{j}&2\end{bmatrix},\qquad
    \mathbf R_y=\operatorname{diag}(1,3).$$

    Prove that Kronecker MVDR equals joint $4\times 4$ MVDR and compute the complex weights.

2. **Cross-hair nulls under an oblique interferer**: Switch to white noise $\mathbf I_4$ plus a single oblique point interferer at $(\pi/2,\pi/2)$, comparing separable nulling beams against joint $4\times 4$ LCMV on $G_{\mathrm{WNG}}$ and bystander $(\pi/2,0)$ power.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-17">
<summary>Hint and Full Solution (Vol. 3 · E05-17)</summary>

- **Starting hint**: For part 1, apply the Kronecker mixed-product identity $(\mathbf R_x\otimes\mathbf R_y)^{-1}=\mathbf R_x^{-1}\otimes\mathbf R_y^{-1}$ to factor Eq. (5-7) into two $2$-element beamformers; for part 2, compare a separable 1D-nulled weight against joint $4\times 4$ LCMV on bystander $(\pi/2,0)$ gain and $\|\vec w\|_2^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-17](../solutions_en/exercises/ch05.md#e05-17)
</details>

<a id="e05-18"></a>

#### E05-18: Both Ears Preserve the Target—Does the Interferer's Spatial Cue Survive?

Consider a $3$-mic array with target $\vec a=[1,1,1]^\top$, interferer $\vec b=[1,-1,1]^\top$, and white noise $\mathbf R_{nn}=\mathbf I_3$. Choose Mics $1$ and $2$ as left and right references (original interferer ratio $b_{\mathrm{R}}/b_{\mathrm{L}}=-1$, out of phase). Hand-calculate binaural BMVDR versus Eq. (5-12) BLCMV ($\eta=1/3$) weights, comparing interferer outputs and right/left complex ratios.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-18">
<summary>Hint and Full Solution (Vol. 3 · E05-18)</summary>

- **Starting hint**: Write the single-constraint BMVDR weights $\vec w_{\mathrm L},\vec w_{\mathrm R}$ first to see why they are collinear and collapse the interferer's right/left ratio; then stack Eq. (5-12) into $\mathbf C=[\vec a,\vec b]$ and apply Eq. (5-11) per ear to verify both target and interferer ratios.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-18](../solutions_en/exercises/ch05.md#e05-18)
</details>

<a id="e05-19"></a>

#### E05-19: Preserving One Directional Ratio—Is Ambient Background Spatiality Preserved Too?

Using E05-18's three binaural weight pairs under unit white noise $\mathbf R_{vv}=\mathbf I_3$, compute per-ear background powers $P_e=\|\vec w_e\|_2^2$, interaural cross-power $C_{\mathrm{LR}}=\vec w_{\mathrm{L}}^H\vec w_{\mathrm{R}}$, and normalized interaural coherence magnitude $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm{L}}P_{\mathrm{R}}}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-19">
<summary>Hint and Full Solution (Vol. 3 · E05-19)</summary>

- **Starting hint**: Take the three left/right weight pairs $(\vec w_{\mathrm L},\vec w_{\mathrm R})$ from E05-18 and evaluate $P_e=\|\vec w_e\|_2^2$, $C_{\mathrm{LR}}=\vec w_{\mathrm L}^H\vec w_{\mathrm R}$, and $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm L}P_{\mathrm R}}$ under $\mathbf R_{vv}=\mathbf I_3$ to see how spending degrees of freedom raises background interaural coherence.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-19](../solutions_en/exercises/ch05.md#e05-19)
</details>

<a id="e05-20"></a>

#### E05-20: If the Interferer Is Nulled Completely, Can Its Interaural Phase Still Be Evaluated?

Complete three checks based on E05-18:

1. Set interferer scaling to hard null $\eta=0$, find the weights, and inspect the right/left ratio.
2. Change interferer steering to complex $\vec b=[1,+\mathrm{j},1]^\top$ with $\eta=1/3$ and state the conjugated constraint entry for Eq. (5-11) on the right ear.
3. Listen on headphones to the four common-gain stereo synthetic WAVs containing a $500\ \mathrm{Hz}$ target, a $1500\ \mathrm{Hz}$ anti-phase interferer, and a $750/1000/1250\ \mathrm{Hz}$ orthogonal background:

- [Raw Left/Right Reference Passthrough](../codes/chapters/ch05/binaural_beamforming_audio/binaural_input.wav) | [Binaural BMVDR](../codes/chapters/ch05/binaural_beamforming_audio/binaural_bmvdr.wav) | [Binaural BLCMV ($\eta=1/3$)](../codes/chapters/ch05/binaural_beamforming_audio/binaural_blcmv.wav) | [Binaural Interferer Null ($\eta=0$)](../codes/chapters/ch05/binaural_beamforming_audio/binaural_null.wav) | [Standalone audio manifest](../codes/chapters/ch05/binaural_beamforming_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch05.md#e05-20">
<summary>Hint and Full Solution (Vol. 3 · E05-20)</summary>

- **Starting hint**: For part 1, reuse $\mathbf G=\mathbf C^H\mathbf C$ from E05-18 with constraint vector $[1,0]^\top$ to see why zeroing both ears makes the interferer ratio $0/0$; for part 2, conjugate the desired right-ear response $\vec w_{\mathrm R}^H\vec b=+\mathrm{j}/3$ to set $f_{2,\mathrm R}$ in Eq. (5-11); for part 3, listen on headphones for the $1500\ \mathrm{Hz}$ interferer collapsing to center, keeping anti-phase, or vanishing.
- **Full derivation and check**: See [solutions_en/exercises/ch05.md#e05-20](../solutions_en/exercises/ch05.md#e05-20)
</details>

---

> 📄 Page Info: 15 figures | [Back to Overview](00_overview.md)
