🌐 [简体中文](../chapters/05_beamforming.md) ｜ **English**

> Chapter 5 · [Overview](00_overview.md) | Previous: [Chapter 4](04_doa-estimation.md) | Next: [Chapter 6](06_aec.md) · Math Prep: [Chapter 0 Gate 2B](00_math-foundations.md#sec-0-4)

---

## 5. Beamforming, Differentiable Hybrid Filters, and All-Neural Spatial Filtering

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should put on headphones for the zero-Oracle RealMAN and SpatialNet clinic below, then follow **Track 1 Core Backbone** (`§5.1` → `§5.2` → `§5.3` → `§5.4` → `§5.5` → `§5.6` → `§5.7` → `§5.9` → `§5.10`). **Speech or array engineers** can jump straight to [§5.3 MPDR self-cancellation and $O(M)$ WNG loading](#sec-5-3), [§5.6 GSC leakage guards](#sec-5-6), and [§5.9 differentiable hybrid and all-neural spatial filters](#sec-5-9).
> - **Three Time Tiers**: **Skim 30 min** (listen to the G04-BF real-audio clinic, grasp the Figure 200 roadmap, and walk through the 2-mic floor-fan check) | **Deep Read 110 min** (work through classical MVDR/LCMV/GSC/SDW-MWF proofs plus differentiable and all-neural architectures) | **Hands-On 140 min** (run Micro-Toys 06 and 15, the 4-Mic Lab, and core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 4](04_doa-estimation.md) DOA bearings and spatial covariance foundations. This chapter establishes the book's canonical derivations for **MVDR, WNG-constrained diagonal loading, LCMV, GSC, Frost, SDW-MWF, and Souden/GEV-BAN**, then bridges them to **2019–2026 differentiable and all-neural spectro-spatial filters**. [Chapter 6](06_aec.md) next tackles the strongest near-end interferer of all: echo from the device's own loudspeaker.

### Chapter Navigation: Takeaways, Evolution Roadmap, and Real-Audio Listening Clinic

**1. Chapter Goals and Dual-Track Reading Pace.** Chapter 4 located which direction the talker is speaking from. This chapter answers the next core question: **how do we combine multiple microphone signals to extract target speech cleanly while suppressing side interferers, room reverberation, and sensor noise?**

Classical linear arrays and modern neural spatial filters solve this task from complementary sides. Classical filters enforce exact distortionless physics with transparent failure bounds, whereas neural spatial filters learn nonstationary spectro-spatial structure directly from multichannel spectra. By the end of this chapter, you will master every canonical analytical beamformer without skipped algebra and trace how modern hybrid and streaming SSM models reach production accuracy.

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Classical Physics Backbone** | `§5.1` → `§5.2` (DSB) → `§5.3` (MVDR/MPDR & $O(M)$ WNG loading) → `§5.4` (superdirective & DMA) → `§5.5` (LCMV, binaural, SDW-MWF, Frost) → `§5.6` (GSC + ABM/TJR) → `§5.7` (Zelinski, McCowan, MCRA, OM-LSA) | Master exact delay alignment, adaptive nulling, self-cancellation rescue, multi-constraint flat tops, unconstrained online cancellation, and single-channel statistical post-filtering |
| **Track 2 · Differentiable Hybrid & All-Neural Frontiers (2019–2026)** | `§5.9.1` (CW-RTF, Souden, GEV-BAN, Differentiable MVDR/WNG-MVDR/ADL-MVDR, FaSNet-TAC, EaBNet, TaylorBeamformer, FT-JNF/McNet/NBSS/TF-GridNet, SpatialNet/oSpatialNet-Mamba & geometry-agnostic models) → `§5.9.2` (production checks) → `§5.10` | Master end-to-end covariance backpropagation, `[B, C, T, F]` tensor flows, causal streaming caches, CHiME-4/SMS-WSJ/RealMAN benchmarks, and Sim-to-Real failure boundaries |

**2. Five-Algorithm Evolution Roadmap and Core Acronyms.** Start by seeing how each classical and hybrid family repairs the weakness of its predecessor (Figure 200). Keep four frequent acronyms ready: **SCM** (Spatial Covariance Matrix), **RTF** (Relative Transfer Function), **MVDR / MPDR** (Minimum Variance / Minimum Power Distortionless Response built on noise-only $\mathbf R_{nn}$ versus total $\mathbf R_{xx}$), and **SPP** (per-bin Speech Presence Probability).

![Figure 200: Evolution roadmap of the five beamforming families in Chapter 5](../figures_en/fig200_beamforming_family_roadmap.png)

> **How to read Figure 200**: Left to right traces one repair chain. `01 DSB` aligns the target without inspecting noise. `02 MVDR` digs nulls onto interferers and adds diagonal loading against self-cancellation. `03 LCMV / GSC` supports multiple constraints via unconstrained online cancellation. `04 MWF / SDW-MWF` relaxes the $0\ \mathrm{dB}$ hard constraint using $\mu$ to trade noise reduction against distortion. `05 Neural Mask MVDR` lets deep networks estimate $\hat{\mathbf R}_{nn}$ while keeping a distortionless linear front end, paving the way for all-neural spectro-spatial filters.

**3. Primary Zero-Oracle Real-Audio Clinic (`G04-BF`: RealMAN 4-Mic + SpatialNet Official Demo).** Before reading a single equation, put on headphones at moderate volume and compare five authentic, zero-Oracle multichannel clips exported under one shared gain (`1.756`). The first three clips process a genuine moving Mandarin recording from RealMAN (`OfficeRoom3`, 4 physical mics, `3.45 s`, $16\ \mathrm{kHz}$) using zero ground-truth noise or DOA labels. The final two clips pair the official far-field reverberant input and neural output from Westlake University's SpatialNet demo (`4.50 s`, $16\ \mathrm{kHz}$).

| Track & Audio Link | Blind Algorithm & Source | SRMR Clarity | RMS / Peak | Audible Diagnostic Takeaway |
|---|---|---:|---:|---|
| 1. [Raw Single-Mic Baseline](../assets/real_audio_clinic_v3/audio/g04bf_single_mic_raw.wav) | RealMAN `OfficeRoom3` Mic 1 raw pickup | `13.42 dB` | `-17.21 / -1.13 dBFS` | Natural office reverberation and ambient room noise baseline |
| 2. [Blind GCC-PHAT 4-Mic DSB](../assets/real_audio_clinic_v3/audio/g04bf_blind_dsb.wav) | Blind TDOA `[0.00, 0.79, 0.97, 0.86]` samples + uniform sum | `13.26 dB` | `-16.99 / -1.00 dBFS` | Mild incoherent noise drop with zero self-cancellation risk; slight coloration during motion |
| 3. [Blind MCRA-SPP + GEVD-RTF MVDR](../assets/real_audio_clinic_v3/audio/g04bf_blind_mcra_mvdr.wav) | Blind MCRA-SPP (`mean SPP 0.376`) + GEVD RTF + `0.02` loading | **`14.05 dB`** | `-17.40 / -1.89 dBFS` | Noticeably cleaner background than DSB while keeping natural voice timbre without oracle noise |
| 4. [SpatialNet Official Demo Input](../assets/real_audio_clinic_v3/audio/g04bf_spatialnet_demo_in.wav) | WestlakeU SpatialNet far-field reverberant multi-mic input | `14.49 dB` | `-17.78 / -1.13 dBFS` | Heavy room reverberation and diffuse background clutter |
| 5. [SpatialNet Official Neural Output](../assets/real_audio_clinic_v3/audio/g04bf_spatialnet_demo_out.wav) | Paired `SpatialNet-small` all-neural spectro-spatial output | **`16.39 dB`** | `-22.41 / -1.13 dBFS` | Deep joint suppression of noise and late reverberation (`+1.90 dB` clarity gain) |

Inspect all five synchronized waveform-and-spectrogram plots side by side to see how energy tightens around harmonic speech formants from raw pickup to blind MVDR and all-neural SpatialNet:

| RealMAN Blind Classical Progression | WestlakeU All-Neural SpatialNet Pair |
|---|---|
| ![G04-BF Track 1: RealMAN raw single-mic baseline](../assets/real_audio_clinic_v3/plots/g04bf_single_mic_raw.webp) | ![G04-BF Track 4: SpatialNet official far-field input](../assets/real_audio_clinic_v3/plots/g04bf_spatialnet_demo_in.webp) |
| ![G04-BF Track 2: Blind GCC-PHAT 4-mic DSB](../assets/real_audio_clinic_v3/plots/g04bf_blind_dsb.webp) | ![G04-BF Track 5: SpatialNet official neural output](../assets/real_audio_clinic_v3/plots/g04bf_spatialnet_demo_out.webp) |
| ![G04-BF Track 3: Blind MCRA-SPP and GEVD-RTF MVDR](../assets/real_audio_clinic_v3/plots/g04bf_blind_mcra_mvdr.webp) | **Interactive Lab & Micro-Toys**: Sweep look angles and diagonal loading live in the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en), reproduce MPDR self-cancellation on real speech in [Micro-Toy 06](../micro_toys/toy06_mvdr_self_cancel.py), and run $O(M)$ WNG-constrained bisection on Track 1 via [Micro-Toy 15](../micro_toys/toy15_diff_mvdr_wng.py). |

**4. Companion Diagnostic Clinics (15-Mic LOCATA + Controlled Oracle vs. MPDR Mismatch Contrast).** Compare two additional reference sets to separate physical array aperture effects from covariance contamination:

- **Real-room 15-mic recording (LOCATA dev set; Talker A target, Talker B interferer, shared gain)**:
  [Single Mic Ch. 7](../assets/readme/cases/locata/before.wav) | [15-Mic DSB (−9.0 dB interferer)](../assets/readme/cases/locata/after.wav) | [15-Mic Loaded MVDR (−16.4 dB interferer)](../assets/readme/cases/locata/mvdr.wav) | [MVDR + Post-Filter (−21.9 dB interferer)](../assets/readme/cases/locata/focus.wav) (metadata in [LOCATA NOTICE](../assets/readme/cases/locata/NOTICE.txt) and [level chart](../assets/readme/cases/locata/levels-en.svg)).
- **Controlled Dual-Talker Diagnostic Clinic ($0^\circ$ target male + $+55^\circ$ interfering female; illustrates the theoretical pure-noise $\mathbf R_{nn}$ upper bound versus $12^\circ$-mismatched total-$\mathbf R_{xx}$ MPDR collapse)**:

| Diagnostic Clip | Mode & Covariance Source | Output SINR | Target Male Gain | Audible Result |
|---|---|---:|---:|---|
| 1. [Single-Mic Raw Mixture](../assets/real_audio_clinic/audio/g04_single_mic.wav) | Raw single-mic pickup | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Male and female voices overlap at equal loudness |
| 2. [4-Mic DSB](../assets/real_audio_clinic/audio/g04_dsb.wav) | Fixed equal-weight steering to $0^\circ$ | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Broad mainlobe attenuates the female talker only slightly |
| 3. [Oracle Pure-Noise $\mathbf R_{nn}$ MVDR Upper Bound](../assets/real_audio_clinic/audio/g04_mvdr.wav) | **Oracle pure-noise $\mathbf R_{nn}$** + exact $0^\circ$ steering | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | Illustrates theoretical ceiling when $\mathbf R_{nn}$ and steering are exact |
| 4. [$12^\circ$-Mismatched Total-$\mathbf R_{xx}$ MPDR](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | **Target-included $\mathbf R_{xx}$** + $12^\circ$ error | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | Target-contaminated MPDR mistakes the male voice for interference and cancels it |

> **Scope and Reproduction Note**: Primary listening tracks use zero-Oracle real multichannel recordings (RealMAN, LOCATA) and official paired neural outputs (WestlakeU SpatialNet), while diagnostic clips and end-of-chapter exercises isolate specific mathematical effects under controlled conditions (conventions in the [15-Minute Quick-Start](00a_quickstart.md)). Open-source library differences are catalogued in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

<a name="sec-5-1"></a>

### 5.1 Unified Problem Formulation

Think of a microphone array as a steerable **acoustic flashlight**. Compensating propagation delays before summing concentrates target speech into a bright **mainlobe**, leaves off-axis energy in weaker **sidelobes**, and—in adaptive arrays—carves dark **nulls** straight onto loud interferers.

In the STFT domain, we follow the book-wide index order $[k,\ell]$ with frequency bin $k$ first and frame $\ell$ second. Stack the $M$ complex microphone spectra into column vector $\vec x[k,\ell]\in\mathbb C^{M\times 1}$ and complex spatial weights into $\vec w[k,\ell]\in\mathbb C^{M\times 1}$. The scalar beamformer output is

$$y[k,\ell] = \vec{w}^H[k,\ell]\,\vec{x}[k,\ell].\tag{5-1}$$

Following our geometry and forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, a ULA places Mic 1 at $x_1=0$ and subsequent sensors along $+x$ with spacing $d$. Azimuth $\theta$ runs clockwise from broadside $+y$ toward $+x$, giving the $m$-th far-field steering entry ($m=1,\dots,M$)

$$a_m(f,\theta)=e^{+\mathrm{j}2\pi f(m-1)d\sin\theta/c}.\tag{5-2}$$

Single-bin derivations below omit $[k,\ell]$. Because Eq. (5-1) uses the conjugate inner product $y=\vec w^H\vec x$, the factor multiplying channel $x_m$ is $w_m^*=|w_m|e^{-\mathrm j\angle w_m}$. Magnitude $|w_m|$ scales channel volume, phase $-\angle w_m$ shifts waveform timing, and the $M$ channels then sum.

Acoustic noise fields decompose into three canonical spatial covariance models, distinguishing sensor self-noise $\mathbf R_{vv}$ from total interference-plus-noise $\mathbf R_{nn}$:

- **Spatially white noise** ($\mathbf R_{vv}=\phi_v\mathbf I$): independent microphone and preamp thermal noise that cannot be canceled by subtracting channels.
- **3D isotropic diffuse noise** ($\mathbf R_{\mathrm{diff}}=\phi_d\mathbf\Gamma$): late room reverberation with coherence entries $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)$. Planar 2D horizontal fields use $J_0(2\pi fd_{ij}/c)$ ([Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4)). At low frequencies and small spacings, $[\mathbf\Gamma]_{ij}\to 1$ so neighboring mics stay strongly in phase.
- **Directional point interference** ($\phi_i\vec a(\theta_i)\vec a^H(\theta_i)$): a rank-$1$ outer product locking inter-channel phase so phase rotation and subtraction can dig a deep null.

Two core metrics grade any weight vector $\vec w$ on robustness and noise suppression: **White Noise Gain (WNG)** and spherical diffuse **Directivity Index (DI)**:

$$\begin{aligned}
G_{\mathrm{WNG}}&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\vec{w}},\qquad
\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}G_{\mathrm{WNG}},\\
Q&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\mathbf{\Gamma}\vec{w}},\qquad
\mathrm{DI}=10\log_{10}Q.
\end{aligned}\tag{5-3}$$

Under distortionless constraint $\vec w^H\vec a=1$, $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$. On broadside pair $\vec a=[1,1]^\top$, equal weights $\vec w=[0.5,0.5]^\top$ halve white noise power to $0.5$ ($\mathrm{WNG}=+3.01\ \mathrm{dB}$). Opposing weights $\vec w=[+5,-4]^\top$ keep unit target gain ($5-4=1$), yet independent self-noise powers add to $5^2+(-4)^2=41$ ($\mathrm{WNG}=-16.13\ \mathrm{dB}$), blasting thermal hiss.

#### Time-Domain Filtering, STFT MTF Limits, and Causal Latency

Broadband speech can be processed either via per-bin STFT weighting with weighted overlap-add (WOLA) or via time-domain multichannel FIR filter-and-sum (Frost in §5.5.2). In the STFT domain, replacing long room convolution with per-bin multiplication relies on the **Multiplicative Transfer Function (MTF)** approximation, which degrades once reverberation time $T_{60}$ far exceeds the analysis window length ([Chapter 2 E02-14](02_basics-signal-model.md#e02-14)). Mapping frequency weights back to causal time-domain FIR filters requires three safeguards: conjugate symmetry for real waveforms, linear-convolution zero-padding against circular wrap-around, and a shared causal delay with fractional-delay interpolation (windowed $\operatorname{sinc}$ or Farrow) for oblique bearings ([Chapter 2 E02-20](02_basics-signal-model.md#e02-20)).

<a name="sec-5-2"></a>

### 5.2 Delay-and-Sum Beamformer (DSB): Aligning Everyone Before Singing in Unison

The **Delay-and-Sum Beamformer (DSB)** requires no online noise statistics. It aligns channel phases to target steering vector $\vec a(\theta_0)$ and averages equally (using $\vec a/\|\vec a\|_2^2$ when $|a_m|\ne 1$):

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

![Figure 196: Dual perspectives of Delay-and-Sum (DSB)—time-domain crest alignment and frequency-domain clock-hand alignment](../figures_en/fig196_dsb_clock_dial_alignment.png)

> **How to read Figure 196**: DSB performs the exact same alignment in time and frequency. Left panels (a)→(c) slide four staggered waveforms onto one green vertical line via delay lines. Right panels (b)→(d) multiply four fanned-out phasors by compensating phases $e^{+\mathrm{j}m\Delta\phi}$ to point all four hands to 3 o'clock ($0^\circ$) for full $4\times$ constructive summation.

#### Dual-Mic Hand Calculation, Array Factor, and the WNG Ceiling

Take two mics with $d=4\ \mathrm{cm}$, $f=1\ \mathrm{kHz}$, and $\theta_0=30^\circ$. Geometric delay is $\Delta\tau=58.3\ \mu\mathrm{s}$ ($0.366\ \mathrm{rad}\approx 21^\circ$), giving $\vec a=[1,e^{+\mathrm{j}0.366}]^\top$ and $\vec w_{\mathrm{DSB}}=\vec a/2$. In $y=\vec w^H\vec x$, Mic 2 gets multiplied by $w_2^*=0.5e^{-\mathrm{j}0.366}$ (delaying it by $58.3\ \mu\mathrm{s}$) for in-phase addition, halving independent white noise for a $+3.01\ \mathrm{dB}$ SNR gain.

Meanwhile, an interferer from opposite endfire $-90^\circ$ opens a $63^\circ$ residual gap between channels, shrinking amplitude to $0.853$ ($-1.38\ \mathrm{dB}$). Widening spacing to $d=\lambda/2$ with broadside steering $0^\circ$ puts an endfire $+90^\circ$ interferer $180^\circ$ out of phase, canceling it to zero.

With residual phase $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$, the unit-response ULA beampattern ([Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6)) is

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

Keep three DSB laws in mind:

- Large-array half-power beamwidth scales as $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$, and grating lobes appear once $d>\lambda/2$.
- Uniform first-sidelobe levels for $M=3,4,8,\infty$ are $-9.5,-11.3,-12.8,-13.3\ \mathrm{dB}$. Dolph–Chebyshev tapering lowers sidelobes at the cost of a wider mainlobe.
- By Cauchy–Schwarz ($1=|\vec w^H\vec a|^2\le M\|\vec w\|_2^2$), **no distortionless linear beamformer can exceed DSB's white-noise gain ceiling $G_{\mathrm{WNG}}\le M$**.

DSB's $+3.01\ \mathrm{dB}$ gain strictly assumes uncorrelated noise across channels. Compare these four equal-gain synthetic WAV clips at low volume:

- [Aligned Target Reference](../codes/chapters/ch05/audio/correlation_reference.wav) | [Single-Mic Noisy Input](../codes/chapters/ch05/audio/correlation_single.wav) | [Independent-Noise 2-Mic Average (+3.01 dB)](../codes/chapters/ch05/audio/correlation_independent.wav) | [Identical-Noise 2-Mic Average (0 dB gain)](../codes/chapters/ch05/audio/correlation_common.wav)

In short, DSB is never ill-conditioned, costs almost nothing, and maximizes WNG—making it the safest fallback baseline. However, it ignores where interferers sit and grows a wide mainlobe at low frequencies. Next we open the beamformer's eyes to noise statistics with adaptive MVDR.

<a name="sec-5-3"></a>

### 5.3 Minimum Variance Distortionless Response (MVDR and MPDR) and $O(M)$ WNG Loading

DSB treats every off-axis angle identically. **Minimum Variance Distortionless Response (MVDR, also called the Capon beamformer)** uses the noise spatial covariance $\mathbf R_{nn}=\mathbb E[\vec n\vec n^H]$ to minimize output noise power $\vec w^H\mathbf R_{nn}\vec w$ subject to passing the target undistorted ($\vec w^H\vec a(\theta_0)=1$):

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-6}$$

> **Inline Micro-Card: Three Rules of Wirtinger Complex Vector Derivatives**
>
> Real-valued power $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ depends on both $\vec w$ and $\vec w^*$, so it is not complex-analytic. Wirtinger calculus treats $\vec w$ and $\vec w^*$ formally as **independent variables**: holding $\vec w$ fixed and setting the gradient with respect to $\vec w^*$ to zero simultaneously zeros both real and imaginary gradients ([Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1)). Memorize three rules:
>
> 1. $\dfrac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$ (hold $\vec w$ constant; no factor of $2$);
> 2. $\dfrac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$, while $\dfrac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$;
> 3. Pair each complex constraint as $\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$ so the Lagrangian stays real-valued.

**Closed-Form Solution and Global Optimality.** Assume $\mathbf R_{nn}\succ\mathbf 0$ and $\vec a\ne\vec 0$, and let $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$. Form the real Lagrangian $L(\vec w,\lambda_{\mathrm{LM}})=\vec w^H\mathbf R_{nn}\vec w+\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$. Setting $\partial L/\partial\vec w^*=\vec 0$ yields $\mathbf R_{nn}\vec w-\lambda_{\mathrm{LM}}\vec a=\vec 0$, or $\vec w=\lambda_{\mathrm{LM}}\mathbf R_{nn}^{-1}\vec a$. Enforcing $1=\vec w^H\vec a=\lambda_{\mathrm{LM}}^* q$ gives real multiplier $\lambda_{\mathrm{LM}}=1/q$, establishing the book's **canonical MVDR closed-form weight** (with minimum residual noise power $P_{n,\min}=1/q$):

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-7}$$

Two checks confirm both global optimality and whitening geometry. First, write any feasible weight as $\vec w=\vec w_{\mathrm{MVDR}}+\Delta\vec w$ with $\Delta\vec w^H\vec a=0$; the cross-terms vanish identically, leaving $\vec w^H\mathbf R_{nn}\vec w=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}$. Second, defining whitened data $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ and dual weight $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$ (Figure 96(a)) turns noise into $\mathbf I$, where the matched filter $\tilde{\vec w}\propto\tilde{\vec a}$ maps back to $\vec w\propto\mathbf R_{nn}^{-1}\vec a$. Setting $\mathbf R_{nn}=\sigma_n^2\mathbf I_M$ recovers DSB Eq. (5-4) immediately.

#### Core Checkpoint 5: Pure-Real 2-Mic Floor-Fan Mental Math Example `[1.75, -0.75]`

Without touching a single imaginary number, 30 seconds of arithmetic connects DSB, MVDR, LCMV, WNG, and GSC.

**Scene**: Two microphones capture a front talker with identical in-phase amplitudes ($\vec a_0=[1,1]^\top$). A loud floor fan sits next to Mic 2, reaching Mics 1 and 2 with relative amplitude ratio $\vec a_i=[0.3,\,0.7]^\top$.

1. **DSB equal average** $\vec w_{\mathrm{DSB}}=[0.5,\,0.5]^\top$: Target speech gets $0.5+0.5=1$, while the fan still leaks $0.5\times 0.3+0.5\times 0.7=\mathbf{0.50}$. Norm squared is $\|\vec w\|_2^2=0.50$, giving $\mathrm{WNG}=\mathbf{+3.01\ \mathrm{dB}}$.
2. **Hard null (LCMV) and high-INR MVDR limit**: Enforce unit speech ($w_1+w_2=1$) and zero fan ($0.3w_1+0.7w_2=0\Rightarrow w_1=-\frac{7}{3}w_2$). Substituting gives $-\frac{4}{3}w_2=1$, so $w_2=-0.75$ and $w_1=+1.75$:

$$\vec w=[1.75,\,-0.75]^\top.$$

Verify both targets: speech gets $1.75\times 1+(-0.75)\times 1=\mathbf{1.00}$ undistorted, while the fan gets $1.75\times 0.3+(-0.75)\times 0.7=0.525-0.525=\mathbf{0}$. Whenever fan power dominates self-noise, MVDR Eq. (5-7) converges to these exact weights.
3. **White-noise penalty (WNG)**: Weight energy jumps to $\|\vec w\|_2^2=1.75^2+(-0.75)^2=3.625$, yielding $\mathrm{WNG}=10\log_{10}(1/3.625)\approx\mathbf{-5.59\ \mathrm{dB}}$. Canceling the fan amplifies uncorrelated self-noise $3.625\times$ above one mic ($8.60\ \mathrm{dB}$ worse than DSB).
4. **Previewing GSC (§5.6)**: Set fixed upper beam $\vec w_q=[0.5,0.5]^\top$ and blocking vector $\mathbf B=[1,-1]^\top$, which blocks speech ($1-1=0$) and isolates fan difference. A single scalar adaptive weight $h=-1.25$ yields $\vec w_q-h\mathbf B=[0.5,0.5]^\top-(-1.25)[1,-1]^\top=\mathbf{[1.75,-0.75]^\top}$. All five theories meet at one pair of numbers.

#### Worked Example 5-1: Complex 2-Mic MVDR—Why Does It Deliberately Rotate $2.73^\circ$ Short?

On a half-wavelength $2$-mic ULA ($d=\lambda/2$), place a $0^\circ$ target ($\vec a_0=[1,1]^\top$), a $+30^\circ$ interferer ($\vec a_i=[1,+\mathrm{j}]^\top$, power $10$), and unit white noise ($\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I_2=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$). Eq. (5-7) gives

$$\vec w_{\mathrm{MVDR}}=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\approx\begin{bmatrix}0.500+0.455\mathrm{j}\\0.500-0.455\mathrm{j}\end{bmatrix}.$$

Under $y=w_1^*x_1+w_2^*x_2$, Mics 1 and 2 scale by $0.676$ and rotate by $\mp 42.27^\circ$. At $0^\circ$, imaginary parts cancel to give $1.00$. At $+30^\circ$, the two interferer phasors separate by $174.55^\circ$, crushing interference by **$-23.84\ \mathrm{dB}$** (residual interference $0.041$ plus white noise $0.913$ equals $0.955$; $\mathrm{WNG}=+0.39\ \mathrm{dB}$).

Rotating $2.73^\circ$ further to $\pm 45^\circ$ ($[0.5+0.5\mathrm j,0.5-0.5\mathrm j]^\top$) zeroes the interferer completely, yet pushes white noise up to $1.000$—making total output noise worse ($1.000>0.955$). MVDR balances total power optimally by placing its exact null slightly off at $+32.03^\circ$ (see [E05-02](#e05-02)).

![Figure 16: Comparison of DSB, MVDR, and superdirective beampatterns](../figures_en/fig16_beampattern.png)

> **How to read Figure 16**: Both panels show an $8$-mic ULA. In (a) at $d=0.5\lambda$, solid blue DSB has $-12.8\ \mathrm{dB}$ first sidelobes, whereas dashed red MVDR carves a **$-50.7\ \mathrm{dB}$** null onto $+20^\circ$ while lifting quiet left sidelobes by $1$–$3\ \mathrm{dB}$. In (b) at compact $d=0.2\lambda$, dash-dot green superdirectivity narrows the mainlobe dramatically (§5.4).

#### Core Alert: Pure-Noise MVDR vs. Target-Contaminated MPDR (Exact Sherman–Morrison Proof)

When clean noise-only intervals are unavailable, engineers often plug the **total observation covariance $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_t\vec a_t^H$** into Eq. (5-7). That beamformer is **MPDR (Minimum Power Distortionless Response)**. Suppose the real talker stands at $\vec a_t$ ($+3^\circ$) while the distortionless constraint pins empty space $\vec a_0$ ($0^\circ$). Because MPDR minimizes total output power, the louder the talker speaks, the more MPDR treats the real talker as the loudest interferer in the room and drives a deep null straight through $+3^\circ$.

Apply the **Sherman–Morrison rank-$1$ inverse identity** to $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_t\vec a_t^H$, defining quadratic forms $q_{ij}\triangleq \vec a_i^H\mathbf R_{nn}^{-1}\vec a_j$:

$$\mathbf R_{xx}^{-1}=\mathbf R_{nn}^{-1}-\frac{\phi_s\mathbf R_{nn}^{-1}\vec a_t\vec a_t^H\mathbf R_{nn}^{-1}}{1+\phi_s q_{tt}}.$$

Left-multiplying by $\vec a_0^H$ and right-multiplying by $\vec a_t$ (numerator) and $\vec a_0$ (denominator), then clearing the common factor $1+\phi_s q_{tt}$, gives MPDR's exact complex gain on the true target:

$$\vec w_{\mathrm{MPDR}}^H\vec a_t
=\frac{\vec a_0^H\mathbf R_{xx}^{-1}\vec a_t}{\vec a_0^H\mathbf R_{xx}^{-1}\vec a_0}
=\frac{q_{0t}-\dfrac{\phi_s q_{0t}q_{tt}}{1+\phi_s q_{tt}}}{q_{00}-\dfrac{\phi_s|q_{0t}|^2}{1+\phi_s q_{tt}}}
=\frac{q_{0t}}{q_{00}+\phi_s\bigl(q_{00}q_{tt}-|q_{0t}|^2\bigr)}.$$

Define the generalized squared cosine $\cos^2\psi=|q_{0t}|^2/(q_{00}q_{tt})\in[0,1]$ and nonnegative Cauchy–Schwarz mismatch $\Delta_{\mathrm{CS}}=q_{00}q_{tt}-|q_{0t}|^2=q_{00}q_{tt}\sin^2\psi\ge 0$:

- **Zero mismatch ($\sin\psi=0$)**: $\phi_s$ cancels out and MPDR matches MVDR identically.
- **Any slight mismatch ($\sin\psi>0$)**: The denominator grows linearly with target power $\phi_s$, so true target gain collapses as $1/\phi_s$—the cleaner the room, the harder MPDR cancels the user's voice.

Check the numbers on a half-wavelength $2$-mic white-noise array ($\mathbf R_{nn}=\mathbf I_2$, nominal $0^\circ$, true talker off by **$3^\circ$**, $\Delta_{\mathrm{CS}}=4\sin^2(\frac{\pi}{2}\sin 3^\circ)\approx 0.0270$):

- **Pure-noise MVDR** (target-free $\mathbf R_{nn}$): loses only **$-0.03\ \mathrm{dB}$** at $+3^\circ$.
- **Low-SNR $0\ \mathrm{dB}$ MPDR ($\phi_s=1$)**: drops only $-0.15\ \mathrm{dB}$, barely audible.
- **High-SNR $30\ \mathrm{dB}$ MPDR ($\phi_s=1000$)**: plunges to **$-23.25\ \mathrm{dB}$** (self-cancellation).
- **Diagonal loading rescue ($\varepsilon=100$)**: pulls target gain back to **$-1.12\ \mathrm{dB}$**.

![Figure 197: Stark contrast of MVDR vs. MPDR at 3-degree mismatch and diagonal-loading rescue](../figures_en/fig197_mvdr_vs_mpdr_3deg_self_cancel.png)

> **How to read Figure 197**: Nominal $0^\circ$ stays pinned at $0\ \mathrm{dB}$. Solid red $30\ \mathrm{dB}$ target-contaminated MPDR plunges **$-23.25\ \mathrm{dB}$** onto the real talker at $+3^\circ$, whereas solid blue pure-noise MVDR stays nearly flat at $-0.03\ \mathrm{dB}$. Adding diagonal loading $\varepsilon=100$ (dashed green) lifts the target back to $-1.12\ \mathrm{dB}$.

**10-Line MVDR vs. 30 dB MPDR Self-Cancellation Micro-Code** (reproduce both synthetic and real-WAV STFT results via [Micro-Toy 06](../micro_toys/toy06_mvdr_self_cancel.py)):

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
# Reproduce synthetic (-0.03 vs -23.25 dB) and real-WAV 2 kHz STFT (-0.06 vs -22.38 dB)
python micro_toys/toy06_mvdr_self_cancel.py --en
python micro_toys/toy06_mvdr_self_cancel.py --mode real --en
python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg --en
python micro_toys/toy06_mvdr_self_cancel.py --student --en
```

#### Diagonal Loading, $O(M)$ Eigendomain WNG Bisection, and RCB Secular Equivalence

**Diagonal loading** replaces $\hat{\mathbf R}_{nn}$ with $\hat{\mathbf R}_{nn}+\delta_{\mathrm{dl}}\mathbf I$. Physically, it injects virtual spatially white noise of variance $\delta_{\mathrm{dl}}$ per channel, penalizing large weight norms. For quick static tuning, use scale-invariant **relative diagonal loading** $\alpha_{\mathrm{dl}}\ge 0$:

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-8}$$

##### $O(M)$ Eigendomain WNG Bisection and RCB Secular Equivalence (Toy 15 Match)

Static $\alpha_{\mathrm{dl}}$, however, under-loads low-frequency diffuse bins and over-loads high-frequency point-interference bins. A cleaner formulation enforces an explicit per-bin WNG floor $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$ (equivalently $\|\vec w\|_2^2\le\gamma_{\max}=1/G_{\mathrm{WNG},\min}$, requiring $\gamma_{\max}\ge 1/\|\vec a_0\|_2^2$). By Cox–Zeskind–Owen KKT duality ([Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-5-1)), the dual multiplier is precisely the optimal loading $\delta_{\mathrm{dl}}^\star\ge 0$.

Take one eigendecomposition $\mathbf R_{nn}=\mathbf U\operatorname{diag}(\lambda_1,\dots,\lambda_M)\mathbf U^H$ and project $\vec z=\mathbf U^H\vec a_0$ ($c_m=|z_m|^2$). Then the squared weight norm becomes a scalar function evaluated in **$O(M)$ operations with zero repeated matrix inversions**:

$$\|\vec w(\delta_{\mathrm{dl}})\|_2^2
=\frac{\sum_{m=1}^{M} c_m/(\lambda_m+\delta_{\mathrm{dl}})^2}{\left(\sum_{m=1}^{M} c_m/(\lambda_m+\delta_{\mathrm{dl}})\right)^2},
\qquad
\frac{\mathrm d}{\mathrm d\delta_{\mathrm{dl}}}\|\vec w(\delta_{\mathrm{dl}})\|_2^2\le 0.$$

Because Cauchy–Schwarz guarantees strict monotonicity from unloaded MVDR ($\delta_{\mathrm{dl}}=0$) down to DSB ($1/\|\vec a_0\|_2^2$ as $\delta_{\mathrm{dl}}\to\infty$), scalar bisection locates the unique root $\delta_{\mathrm{dl}}^\star$ to $10^{-10}$ accuracy in 25–40 steps. Furthermore, enforcing worst-case steering uncertainty $\|\vec a-\vec a_0\|_2^2\le\varepsilon_a$ in the **Robust Capon Beamformer (RCB)** ([Li et al., 2003](https://doi.org/10.1109/TSP.2003.812831)) reduces to the strictly decreasing **secular equation**:

$$g(\lambda)=\sum_{m=1}^{M}\frac{|z_m|^2}{(1+\lambda\lambda_m)^2}=\varepsilon_a,\qquad \delta_{\mathrm{RCB}}=\frac{1}{\lambda^\star}.$$

Thus WNG-constrained diagonal loading and spherical-uncertainty RCB share the same eigendomain bisection solver.

```text
+-------------------------------------------------------------------------+
|  O(M) Eigendomain Bisection for WNG-Constrained MVDR (Zero Re-Inversion)|
+-------------------------------------------------------------------------+
  R_nn (M,M), a0 (M,), WNG_min_dB
       |
       v
  [1] Single Hermitian EVD: R_nn = U diag(lam) U^H; p = U^H a0; c = |p|^2
       |
       v
  [2] Check delta = 0: is WNG(0) >= WNG_min?
       |-- YES --> return unloaded MVDR (delta* = 0)
       |-- NO  --> [3] Double hi until WNG(hi) >= WNG_min
                        |
                        v
                   [4] Scalar O(M) bisection (25-60 steps) -> unique delta*
                        |
                        v
                   [5] Single back-projection: w* = U(p/(lam+delta*)) / norm
```

```python
import numpy as np

def mvdr_wng_bisection(R_nn, a0, wng_min_db=0.0, max_iter=40):
    """Find minimal loading delta* in O(M) eigendomain so WNG(delta*) >= wng_min_db."""
    a0_norm2 = float(np.real(np.vdot(a0, a0)))
    wng_target = min(10.0 ** (wng_min_db / 10.0), a0_norm2 * (1.0 - 1e-6))
    lam, U = np.linalg.eigh(0.5 * (R_nn + R_nn.conj().T))
    lam = np.maximum(lam, 1e-12)
    p = U.conj().T @ a0
    c = np.abs(p) ** 2

    def wng_lin(delta):
        inv_l = 1.0 / (lam + delta)
        return float((np.sum(c * inv_l) ** 2) / max(np.sum(c * (inv_l ** 2)), 1e-30))

    if wng_lin(0.0) >= wng_target:
        delta = 0.0
    else:
        lo, hi = 0.0, max(float(np.max(lam)), 1.0)
        while wng_lin(hi) < wng_target and hi < 1e12:
            hi *= 4.0
        for _ in range(max_iter):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if wng_lin(mid) < wng_target else (lo, mid)
        delta = hi

    u = U @ (p / (lam + delta))
    return u / np.vdot(a0, u), delta
```

Run [Micro-Toy 15](../micro_toys/toy15_diff_mvdr_wng.py) on an 8-mic compact array ($d=2\ \mathrm{cm}, f=400\ \mathrm{Hz}$) driven by the real-audio clinic Track 1: uncapped superdirective MVDR collapses to **`WNG = -49.1 dB`**, whereas $O(M)$ bisection finds $\delta^\star=1.7438$, pins **`WNG = 0.00 dB`**, holds $3^\circ$ target loss to **`-0.41 dB`**, and lifts perturbed SINR to **`+22.82 dB`**.

```bash
# Run O(M) eigendomain bisection directly on RealMAN Track 1 and test failure modes
python micro_toys/toy15_diff_mvdr_wng.py --real-wav assets/real_audio_clinic_v3/audio/g04bf_single_mic_raw.wav --en
python micro_toys/toy15_diff_mvdr_wng.py --break no_wng_cap --en
python micro_toys/toy15_diff_mvdr_wng.py --break mpdr_mismatch --en
python micro_toys/toy15_diff_mvdr_wng.py --verify --en
```

![Figure 96: Geometric view of MVDR—noise whitening ellipse and diagonal-loading continuum](../figures_en/fig96_mvdr_whitening_loading.png)

> **How to read Figure 96**: (a) Whitening by $\mathbf R_{nn}^{-1/2}$ squashes the elongated interference ellipse into a unit circle so dual weight $\tilde{\vec w}$ aligns with $\tilde{\vec a}$. (b) Sweeping $\alpha_{\mathrm{dl}}\in[10^{-4},40]$ on a $6$-mic endfire ULA traces high DI ($11.9\ \mathrm{dB}$) with deep negative WNG ($-18.3\ \mathrm{dB}$) on the left toward DSB (WNG $+7.8\ \mathrm{dB}$, DI $3.1\ \mathrm{dB}$) on the right; the green sweet spot $\alpha_{\mathrm{dl}}\approx 0.05$–$0.6$ balances both metrics.

<a id="locata-estimated-steering"></a>

#### Feeding Estimated DOA into Beamformers

Pass the $+34^\circ$ azimuth estimated in [Chapter 4 §4.3](04_doa-estimation.md#sec-4-3) on the public **LOCATA 15-mic DICIT recording** into loaded MVDR ($\alpha_{\mathrm{dl}}=0.1$, estimating $\hat{\mathbf R}_{nn}$ from Talker B's solo window $3.48$–$3.94\ \mathrm{s}$; minimum WNG $\approx 4.14\ \mathrm{dB}$). The table reports $300$–$3400\ \mathrm{Hz}$ band power changes relative to Mic 7 across independent Talker A ($[2.86,3.10)\ \mathrm{s}$) and Talker B ($[4.08,4.68)\ \mathrm{s}$) windows in dB (reproduction in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md); double-talk waveform in [Chapter 9](09_source-tracking.md#locata-dicit-front-end)):

| Steering Choice | DSB, A Window | DSB, B Window | MVDR, A Window | MVDR, B Window |
|---|---:|---:|---:|---:|
| Audio-estimated DOA ($+34^\circ$), plane wave | $-5.87$ | $-6.13$ | $-5.26$ | $-15.39$ |
| MoCap truth DOA ($+33.64^\circ$), plane wave | $-5.88$ | $-6.09$ | $-5.24$ | $-15.31$ |
| MoCap 3D position, spherical wave | $-3.55$ | $-8.96$ | $-4.87$ | **$-16.38$** |
| Deliberate $20^\circ$ error, plane wave | $-5.00$ | $-7.01$ | $-6.00$ | $-15.42$ |

Audio-estimated $+34^\circ$ matches motion-capture truth within $0.08\ \mathrm{dB}$ across every entry. Upgrading to a near-field spherical model improves both target preservation and interferer rejection, whereas a $20^\circ$ bias costs another $0.74\ \mathrm{dB}$ of target speech while barely altering interferer rejection.

<a name="sec-5-3-1"></a>

#### 5.3.1 Robust Beamforming and Wideband Frequency-Invariant Beamforming (FIB) Overview `[★★ Advanced]`

Field mismatch stems from four culprits: **steering errors, scarce snapshots, coherent early reflections, and target leakage into $\hat{\mathbf R}_{nn}$**. Beyond Eq. (5-8) and $O(M)$ WNG loading, three advanced defenses are proved in full inside the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-5-2):

1. **Worst-case norm-ball SOCP and Robust Capon (RCB)** ([Vorobyov et al., 2003](https://doi.org/10.1109/TSP.2002.806865); [Li et al., 2003](https://doi.org/10.1109/TSP.2003.812831)): Enforcing worst-case gain $\ge 1$ over steering ball $\|\vec e\|_2\le\varepsilon_a$ reduces via phase rotation to convex SOCP $\min\vec w^H\hat{\mathbf R}_{nn}\vec w\ \text{s.t.}\ \operatorname{Re}(\vec w^H\vec a_0)\ge 1+\varepsilon_a\|\vec w\|_2$. Its nominal gain rises above $1$ ([E05-13](#e05-13)) and matches RCB up to a positive scalar.
2. **Eigenspace projection** ([Chang and Yeh, 1992](https://doi.org/10.1109/8.202711)) **and interference-covariance reconstruction** ([Gu and Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)): The former projects nominal steering onto the dominant signal-plus-interference subspace, while the latter integrates the Capon spectrum outside the target sector to rebuild a target-free $\hat{\mathbf R}_{nn}$.
3. **Wideband Frequency-Invariant Beamforming (FIB)**: A fixed aperture narrows its mainlobe inversely with frequency, causing off-axis low-pass coloration. Continuous aperture scaling (harmonic nested subarrays) or WNG-bounded SOCP pattern matching flattens beamwidth across bands, though below $D/\lambda\lesssim 0.5$ physical aperture limits force a trade-off between wider beams and lower WNG.

| Field Symptom | Root Cause | Primary Fix | Companion / Fallback |
|---|---|---|---|
| Target drops under DOA jitter | Steering mismatch | $O(M)$ WNG bisection / SOCP / RCB | Derivative-constrained LCMV (§5.5) flat top |
| Muffled self-cancellation during speech | Target leakage | Better SPP gating or DNN masks (§5.9) | Sector-reconstructed SCM / eigenspace projection |
| Blow-up and hiss under few snapshots | Ill-conditioned SCM | Higher $\alpha_{\mathrm{dl}}$ + temporal smoothing | Drop hard constraints or fall back to DSB |

<a name="sec-5-4"></a>

### 5.4 Superdirective and Differential Microphone Arrays: MVDR in Diffuse Noise

Inside centimeter-scale earbuds or smart glasses, late room reverberation acts at low frequencies like a strongly correlated spherical diffuse field ($\mathbf R_{nn}=\phi_d\mathbf\Gamma$). Substituting $\mathbf R_{nn}=\mathbf\Gamma$ straight into Eq. (5-7) yields the **Superdirective Beamformer**, which maximizes diffuse-field Directivity Index (DI):

$$\vec w_{\mathrm{SD}}=\frac{\mathbf\Gamma^{-1}\vec a}{\vec a^H\mathbf\Gamma^{-1}\vec a}.\tag{5-9}$$

Superdirectivity faces hard physical limits at **both** ends of the spectrum:

- **Low-frequency WNG cliff ($d/\lambda\to 0$)**: Entries $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)\to 1$, so $\mathbf\Gamma$ approaches rank-$1$ singular $\vec 1\vec 1^\top$ with smallest eigenvalue scaling as $(d/\lambda)^{2(M-1)}$. Canceling nearly identical diffuse waves requires huge opposing weights, so unloaded WNG plummets to $-40$ to $-80\ \mathrm{dB}$.
- **High-frequency collapse ($d\ge\lambda/2$)**: At half-wavelength spacing, $\operatorname{sinc}(1)=0$ makes $\mathbf\Gamma=\mathbf I_M$, so superdirectivity collapses back into ordinary DSB with zero superdirective bonus; past $d>\lambda/2$, grating lobes admit diffuse noise and DI drops further.

**Uzkov's Theorem (1946) and the WNG–DI Seesaw.** At endfire ($\theta_0=\pm 90^\circ$) as $d/\lambda\to 0$, an $M$-element ULA reaches maximum diffuse directivity factor $Q_{\max}=M^2$ ($\mathrm{DI}_{\max}=20\log_{10}M$, or $6.02\ \mathrm{dB}$ for $2$ mics). At broadside, target and in-phase diffuse noise overlap, leaving $Q=1$ for a symmetric $2$-mic pair. Figures 198 and 15 map this Pareto seesaw.

![Figure 198: White Noise Gain (WNG) versus Directivity Index (DI) seesaw trade-off](../figures_en/fig198_wng_di_seesaw.png)

> **How to read Figure 198**: Pareto curve for a compact $4$-mic endfire array ($d=2\ \mathrm{cm}, f=1\ \mathrm{kHz}$) as relative loading $\alpha_{\mathrm{dl}}$ sweeps across regimes. Far left ($\alpha_{\mathrm{dl}}\approx 10^{-5}$) hits `+10.7 dB` DI at `−30.8 dB` WNG; the loaded sweet spot ($\alpha_{\mathrm{dl}}\approx 0.02$) holds `+6.6 dB` DI at `−2.7 dB` WNG; far right (DSB) hits `+6.0 dB` WNG at `+1.0 dB` DI.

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

Mass-producing DMAs requires watching three physical red lines:

- **$1/f^3$ MEMS noise-budget reversal**: Multiplying $1/f^2$ equalization power by low-frequency $1/f$ flicker noise can invert capsule rankings. A capsule leading by $1.6\ \mathrm{dB}$ A-weighted can perform $5\ \mathrm{dB}$ worse inside a $1\ \mathrm{cm}$ DMA ([Chapter 1 E01-11](01_problem-definition.md#e01-11)).
- **Proximity effect**: Spherical $1/r$ decay at $10\ \mathrm{cm}$ mouth distance boosts $100\ \mathrm{Hz}$ bass by $+9.3\ \mathrm{dB}$ on a cardioid.
- **Gasket-leak null collapse**: At $d=1\ \mathrm{cm}$ and $200\ \mathrm{Hz}$, true acoustic phase shift is only $2.1^\circ$. A $+5^\circ$ leak phase error makes rear noise $15.9\ \mathrm{dB}$ louder than front speech ([E05-16](#e05-16)).

<a name="sec-5-5"></a>

### 5.5 Linearly Constrained Minimum Variance (LCMV), Binaural Cues, and Wiener Filtering

To fix target gain, hard interferer nulls, or mainlobe derivative flatness simultaneously, stack $K_c<M$ linear constraints into full-column-rank matrix $\mathbf C\in\mathbb C^{M\times K_c}$ and place **conjugated** desired responses in $\vec f\in\mathbb C^{K_c}$ ($\mathbf C^H\vec w=\vec f$, so enforcing $g_k=\vec w^H\vec c_k$ passes $f_k=g_k^*$; see [E05-01](#e05-01)). Forming the real Lagrangian $L(\vec w,\vec\lambda)=\vec w^H\mathbf R_{nn}\vec w-(\vec w^H\mathbf C-\vec f^H)\vec\lambda-\vec\lambda^H(\mathbf C^H\vec w-\vec f)$ and setting $\partial L/\partial\vec w^*=\mathbf R_{nn}\vec w-\mathbf C\vec\lambda=\vec 0$ gives $\vec w=\mathbf R_{nn}^{-1}\mathbf C\vec\lambda$; enforcing $\mathbf C^H\vec w=\vec f$ solves $\vec\lambda=\mathbf G^{-1}\vec f$ and yields the **canonical LCMV closed-form solution** ($K_c=1$ reduces to MVDR Eq. 5-7):

$$\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\qquad
\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.\tag{5-11}$$

Every independent constraint consumes one complex degree of freedom, leaving $M-K_c$ nullspace dimensions for noise reduction. On a $3$-mic ULA pinning $0^\circ$ to $1$ and $+30^\circ$ to $0$, one free dimension remains: if Mic 3's noise floor jumps $9\times$, LCMV downweights Mic 3 automatically and cuts output noise by $3.12\ \mathrm{dB}$ while satisfying both constraints exactly.

**Centroid-Origin Proof and First-Order Derivative Flatness Constraint (Figure 50)**

Requiring a flat mainlobe peak at $\theta_0$ sets $\left.\frac{\partial|\vec w^H\vec a(\theta)|^2}{\partial\theta}\right|_{\theta_0}=2\operatorname{Re}\{(\vec w^H\vec a_0)^*(\vec w^H\vec a'(\theta_0))\}=0$, enforced linearly by adding $\vec a'(\theta_0)^H\vec w=0$. On a ULA, $\vec a'(\theta_0)=\mathrm j\frac{2\pi f\cos\theta_0}{c}\operatorname{diag}(x_1,\dots,x_M)\vec a(\theta_0)$. Why must the phase origin sit at the array **centroid** $\sum_{m=1}^M x_m=0$? Computing the inner product gives

$$\vec a(\theta_0)^H\vec a'(\theta_0)=\mathrm j\frac{2\pi f\cos\theta_0}{c}\sum_{m=1}^{M}x_m.$$

At the centroid, $\sum x_m=0$ makes $\vec a'(\theta_0)$ strictly orthogonal to $\vec a(\theta_0)$, so flatness imposes zero conflict with distortionless unit gain. Choosing Mic 1 as the origin ($x_m\ge 0$) forces $\vec a'(\theta_0)$ to overlap heavily with $\vec a(\theta_0)$, causing the two constraints to fight and collapsing WNG. On symmetric $3$-mic array $[-d,0,d]$ with $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, single-constraint MVDR $\vec w_V=[4,2,1]^\top/7$ achieves lower noise ($0.571$) but suffers $O(\phi^2)$ mismatch error, whereas zero-derivative LCMV $\vec w_D=[4,5,4]^\top/13$ shrinks small-angle error to $O(\phi^4)$ (nearly $25\times$ less distortion) at modest noise $0.769$ ([E05-14](#e05-14)).

![Figure 50: Local complex response flatness and noise trade-off under derivative constraints](../figures_en/fig50_derivative_constraints.png)

> **How to read Figure 50**: (a) The zero-derivative curve (orange) hugs the real axis horizontally while single-constraint MVDR (blue) bends downward immediately. (b) On a log scale, $\phi^4$ error sits $2$–$3$ orders of magnitude below $\phi^2$ at small angles. (c) Stacked bars show total noisy MSE, balancing speech timbre fidelity against noise floor.

**Planar Kronecker Decomposition and Binaural Spatial-Collapse Proof `[★★ Advanced]`.** First, when a rectangular array has separable noise $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$, joint MVDR factors identically into $\vec w_x\otimes\vec w_y$, yet separable nulling against an oblique interferer creates cross-hair nulls that collaterally wipe out bystanders ([E05-17](#e05-17)).

Second, consider a binaural headset with $M$ mics where target acoustic transfer functions to the left and right ears are $a_{\mathrm L},a_{\mathrm R}$. Single-constraint **Binaural MVDR (BMVDR)** enforces $\vec w_{\mathrm L}^H\vec a=a_{\mathrm L}$ and $\vec w_{\mathrm R}^H\vec a=a_{\mathrm R}$, yielding strictly collinear weights $\vec w_{\mathrm R}=(a_{\mathrm R}^*/a_{\mathrm L}^*)\vec w_{\mathrm L}$. Plugging this collinearity into the residual-noise interaural coherence gives

$$\Gamma_{n,\mathrm{out}}
=\frac{\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm R}}{\sqrt{(\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm L})(\vec w_{\mathrm R}^H\mathbf R_{nn}\vec w_{\mathrm R})}}
=\frac{(a_{\mathrm R}^*/a_{\mathrm L}^*)(\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm L})}{|a_{\mathrm R}^*/a_{\mathrm L}^*|(\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm L})}
=e^{\mathrm j\angle(a_{\mathrm R}^*/a_{\mathrm L}^*)}.$$

Its magnitude is identically $|\Gamma_{n,\mathrm{out}}|\equiv 1$ with the exact target ITD/ILD phase! Every off-axis interferer and ambient noise source collapses into a single point right on top of the target talker, destroying binaural unmasking. Three remedies restore natural spatiality ([Chapter 14 §14.7](14_spatial-wearable-arrays.md#sec-14-7)):

1. **BLCMV** ([Hadad et al., 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)): Adds a scaled interferer constraint $\eta\in(0,1)$ to attenuate the interferer by $20\log_{10}(1/\eta)\ \mathrm{dB}$ while preserving its true binaural cue ([E05-18](#e05-18)–[E05-20](#e05-20)):

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

2. **BMVDR-N (Partial Noise Mixing)**: Blends a small fraction $\beta\in[0.15,0.30]$ of raw reference ear pickup via $\vec w_e^{\mathrm{mix}}=(1-\beta)\vec w_e^{\mathrm{BMVDR}}+\beta\vec e_e$, pulling $|\Gamma_{n,\mathrm{out}}|$ rapidly back toward natural diffuse width.
3. **BMWF-IC**: Explicitly constrains output noise interaural cross-spectrum $\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm R}$ inside a joint binaural Wiener objective.

```text
+-------------------------------------------------------------------------+
|        Binaural Signal Flow: BMVDR Collapse vs. BLCMV / BMVDR-N         |
+-------------------------------------------------------------------------+
  M-mic headset STFT x[k,l] ---> [Left Ear Beam w_L^H x]  --> y_L
                            \--> [Right Ear Beam w_R^H x] --> y_R
                                             |
                                             v
        Residual Noise Interaural Coherence Audit |IC_out|:
          - BMVDR:   w_R || w_L  => |IC_out| = 1.00 (spatial collapse!)
          - BLCMV:   preserves target + scaled interferer ITD/ILD (eta > 0)
          - BMVDR-N: mixes beta in [0.15, 0.30] raw ear cue -> natural width
```

<a name="sec-5-5-1"></a>

#### 5.5.1 Multichannel Wiener Filtering (SDW-MWF), $\mu\to 0^+$ Limit, and GEVD R1-MWF

MVDR guards $0\ \mathrm{dB}$ target gain rigidly. At low-SNR bins, accepting slight target attenuation buys much stronger noise suppression. **Speech Distortion Weighted Multichannel Wiener Filtering (SDW-MWF)** ([Doclo et al., 2007](https://hal.science/hal-00499178v1/document)) needs no explicit steering vector: selector $\vec e_r$ picks the clean target image $\vec e_r^H\vec s$ at reference Mic $r$, and trade-off knob $\mu>0$ minimizes speech distortion $J_s=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r)$ plus $\mu$ times residual noise $J_n=\vec w^H\mathbf R_{nn}\vec w$. Zeroing the Wirtinger gradient gives

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

Setting $\mu=1$ yields standard MMSE **Multichannel Wiener Filtering (MWF)**; $\mu<1$ favors speech fidelity, while $\mu>1$ (typically $\mu\in[2,5]$ in noisy vehicles) pushes aggressive suppression (singular-noise case in [Appendix A E16-08](16_appendix-symbols-math.md#e16-08)).

**Exact Rank-1 Decomposition and Maximum-SNR Proof.** Suppose the target is rank-$1$ ($\mathbf R_{ss}=\phi_s\vec a\vec a^H$ with $a_r=1$) and $\mathbf R_{nn}\succ\mathbf 0$. Applying Sherman–Morrison to $(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}$ step by step gives

$$\begin{aligned}
(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r
&=\frac{1}{\mu}\!\left(\mathbf R_{nn}^{-1}-\frac{\phi_s\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{\mu+\phi_s q}\right)\phi_s\vec a\\
&=\frac{\phi_s}{\mu}\!\left(1-\frac{\phi_s q}{\mu+\phi_s q}\right)\mathbf R_{nn}^{-1}\vec a
=\frac{\phi_s q}{\mu+\phi_s q}\,\frac{\mathbf R_{nn}^{-1}\vec a}{q},
\end{aligned}$$

which factors SDW-MWF identically into **distortionless MVDR cascaded with a scalar single-channel Wiener post-filter**:

$$q=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\qquad
\vec w_{\mathrm{SDW}}=G_\mu\vec w_{\mathrm{MVDR}}.\tag{5-14}$$

Two properties follow immediately: as $\mu\to 0^+$, $G_\mu\to 1$ so SDW-MWF converges smoothly to distortionless MVDR; and because real scalar $G_\mu$ scales both signal and noise identically, **SDW-MWF attains the exact same maximum narrowband output SNR as MVDR for every $\mu>0$**.

##### GEVD Rank-1 Reduction (`R1-MWF`) Against Indefinite Subtraction

In real rooms, estimating $\hat{\mathbf R}_{ss}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ often produces negative eigenvalues under finite snapshots or full-rank reverberation tails ([E05-11](#e05-11)). Solving the generalized eigenproblem $\hat{\mathbf R}_{xx}\mathbf Q=\hat{\mathbf R}_{nn}\mathbf Q\boldsymbol\Lambda$ via Cholesky whitening $\hat{\mathbf R}_{nn}=\mathbf L\mathbf L^H$ and keeping only the dominant target mode $\lambda_{\max}>1$ guarantees positive semidefiniteness and cleanly filters noise-only bins:

```text
  R_xx, R_nn (F,M,M) -> [Cholesky L L^H = R_nn_reg] -> [EVD: L^-1 R_xx L^-H]
        |                                                   |
        v                                                   v
  If lam_max <= 1: floor e_r (-20 dB)       Else: lam_s = lam_max - 1
                                            q1 = L^-H v_max; h1 = L v_max
                                            w = (lam_s/(lam_s+mu)) h1[r]* q1
```

![Figure 146: Decomposition of rank-1 SDW-MWF into MVDR plus scalar Wiener post-filter and μ trade-off](../figures_en/fig146_sdw_mwf_decomposition.png)

> **How to read Figure 146 and tune $\mu$**: (a) Rank-$1$ SDW-MWF splits cleanly into Stage 1 spatial MVDR plus Stage 2 single-channel post-filter $G_\mu$. (b) Pareto curve of distortion vs. suppression: at $\xi_{\mathrm{out}}=1$ ($0\ \mathrm{dB}$), $\mu=0.1$ attenuates by only $-0.83\ \mathrm{dB}$ (fidelity focus), $\mu=1$ by $-6.02\ \mathrm{dB}$ (balanced), and $\mu=10$ by $-20.83\ \mathrm{dB}$ (heavy noise reduction with muffled voice).

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost Time-Domain Constrained Beamforming `[★★ Advanced]`

When hardware cannot tolerate STFT framing latency, the **Frost algorithm** ([Frost, 1972](https://doi.org/10.1109/PROC.1972.8817)) runs projected LMS directly on $J$-tap FIR filters across pre-aligned channels. Stack $M$ channels over $J$ taps into $\vec x[l]\in\mathbb C^{MJ}$ with block-diagonal constraint $\mathbf C=\mathbf I_J\otimes\vec 1_M$, quiescent weight $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$, and nullspace projector $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$. Because $\mathbf P^2=\mathbf P$ and $\mathbf C^H\mathbf P=\mathbf 0$, re-projecting onto $\mathbf P\vec v+\vec w_q$ after each unconstrained LMS move enforces $\mathbf C^H\vec w[l+1]=\vec f$ at every step and eliminates floating-point drift (mean stability requires $0<\mu_{\mathrm{step}}<2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$; hand check in [E05-06](#e05-06)):

$$\vec v[l]=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\qquad
\vec w[l+1]=\mathbf P\vec v[l]+\vec w_q.\tag{5-15}$$

<a name="sec-5-6"></a>

### 5.6 Generalized Sidelobe Canceller (GSC): Adaptive Cancellation Under Constraints

The **Generalized Sidelobe Canceller (GSC)** ([Griffiths and Jim, 1982](https://doi.org/10.1109/TAP.1982.1142739)) rewrites constrained LCMV as a spatial active-noise-cancelling headphone. The upper branch applies fixed quiescent weights $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ to capture target speech plus sidelobe interference $d$. The lower branch passes $\vec x$ through a **blocking matrix $\mathbf B\in\mathbb C^{M\times(M-K_c)}$** satisfying $\mathbf C^H\mathbf B=\mathbf 0$ to reject target speech and produce pure interference references $\vec u=\mathbf B^H\vec x$, which unconstrained adaptive filter $\vec h$ subtracts from $d$.

![Figure 17: Block diagram of the Generalized Sidelobe Canceller (GSC)](../figures_en/fig17_gsc.png)

For **any finite** $\vec h$, the combined weight satisfies every linear constraint identically:

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\qquad
e=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\qquad
\mathbf C^H\vec w=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

**Four Industrial Constructions of Blocking Matrix $\mathbf B$, ABM, and TJR Guard**

Choosing $\mathbf B$ governs both compute cost and leakage immunity:

1. **Adjacent-difference matrix** (pre-aligned single constraint $\vec c=\vec 1$): $B_{m,m}=1, B_{m+1,m}=-1$, sparse and multiplier-free.
2. **Griffiths–Jim Walsh–Hadamard matrix**: For $M=2^p$, drop the all-ones column of a Hadamard matrix to get orthogonal blocking channels.
3. **General QR / SVD nullspace** (arbitrary multi-constraint $\mathbf C$): Compute full QR decomposition $\mathbf C=[\mathbf Q_1,\mathbf Q_2]\mathbf R$ and set $\mathbf B=\mathbf Q_2$ ($\mathbf B^H\mathbf B=\mathbf I$), guaranteeing optimal conditioning.
4. **Hoshuyama Adaptive Blocking Matrix (ABM)**: In reverberant rooms, fixed free-field $\mathbf B$ leaks target reflections into $\vec u$. ABM runs coefficient-clamped NLMS filters $\vec h_{\mathrm{abm},m}$ using upper output $d$ to cancel target speech from each pre-aligned mic channel during target-active intervals, capping $\|\vec h_{\mathrm{abm},m}\|\le h_{\max}$ so it never absorbs interferers.

Under $\mathbf R_{nn}\succ\mathbf 0$ and any full-rank nullspace basis $\mathbf B$, minimizing $\mathbb E[|e|^2]$ yields $\vec h_{\mathrm{opt}}=(\mathbf B^H\mathbf R_{nn}\mathbf B)^{-1}\mathbf B^H\mathbf R_{nn}\vec w_q$. Writing $\mathbf R_{nn}$ in the unitary basis $\mathbf U=[\mathbf C(\mathbf C^H\mathbf C)^{-1/2},\,\mathbf B]$ and applying the $2\times 2$ block **Schur-complement inverse identity** verifies $\vec w_q-\mathbf B\vec h_{\mathrm{opt}}\equiv\mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f=\vec w_{\mathrm{LCMV}}$ element for element ([Breed and Strauss, 2002](https://doi.org/10.1109/LSP.2002.800506); verified in [E05-05](#e05-05)).

```text
+-------------------------------------------------------------------------+
|     Production GSC with Adaptive Blocking Matrix (ABM) & TJR Guard      |
+-------------------------------------------------------------------------+
  x[k,l] (M,) -+-> [Fixed Quiescent w_q] ----> d (target + sidelobe) -+
               |                                     |                |
               |                                     v                v
               |                         [TJR / SPP Guard FSM]      (-)->y
               |                         - Target high: freeze h,     ^
               |                           update ABM (clamped)       |
               |                         - Jammer high: update h      |
               |                           (Leaky NLMS + norm cap)    |
               |                                     |                |
               +-> [Blocking Matrix B / ABM] -> u ---+-> [Filter h] --+
```

```python
import numpy as np

def gsc_online_step(x, C, f_vec, state, mu=0.1, leaky=1e-4, tjr_db_th=3.0, eps=1e-8):
    """Single-bin online GSC with QR blocking, TJR freeze guard, and norm cap."""
    if "B" not in state:
        M, Kc = C.shape
        Q_full, _ = np.linalg.qr(C, mode="complete")
        state["B"] = Q_full[:, Kc:]
        state["w_q"] = C @ np.linalg.solve(C.conj().T @ C, f_vec)
        state["h"] = np.zeros(M - Kc, dtype=np.complex128)

    d = np.vdot(state["w_q"], x)
    u = state["B"].conj().T @ x
    e = d - np.vdot(state["h"], u)

    p_tar = abs(d) ** 2
    p_jam = float(np.real(np.vdot(u, u))) / max(len(u), 1)
    tjr_db = 10.0 * np.log10((p_tar + eps) / (p_jam + eps))
    if tjr_db < tjr_db_th:
        norm_u2 = float(np.real(np.vdot(u, u))) + eps
        state["h"] = (1.0 - leaky) * state["h"] + mu * np.conj(e) * u / norm_u2
        h_norm = float(np.linalg.norm(state["h"]))
        if h_norm > 5.0:
            state["h"] *= 5.0 / h_norm
    return e
```

#### Worked Example 5-3 and 2-Mic GSC Target-Leakage X-Ray (Figure 199)

On a half-wavelength $2$-mic ULA ($0^\circ$ target $\vec a_0=[1,1]^\top$, $60^\circ$ interferer $\vec a_{60}\approx[1,-0.913+0.409\mathrm j]^\top$), choose $\vec w_q=[0.5,0.5]^\top$ and $\mathbf B=[1,-1]^\top$. Upper leakage is $g_u\approx 0.044+0.204\mathrm j$, while the lower branch blocks target ($\mathbf B^H\vec a_0=0$) and extracts strong interference $g_\ell\approx 1.913-0.409\mathrm j$. The Wiener canceller weight and online complex NLMS update are

$$h_{\mathrm{opt}}=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*}\approx -0.107\mathrm{j},\tag{5-17}$$

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

**GSC's Achilles' heel: target leakage and self-cancellation.** If the talker steps off axis by $15^\circ$, target speech leaks into $u=x_1-x_2$. Unable to separate leaked speech from interference, adaptive filter $\vec h$ subtracts the talker out of the upper branch (Figure 199). Production GSC therefore pairs TJR/SPP update freezing (listen in [E05-10](#e05-10)), weight-norm capping, and an ABM.

![Figure 199: Internal signal-flow X-ray of a 2-mic GSC and target-leakage self-cancellation](../figures_en/fig199_gsc_two_mic_xray.png)

> **How to read Figure 199**: (a) Internal X-ray of $2$-mic GSC—on axis ($0^\circ$), $s_1=s_2$ leaves zero speech in $u=x_1-x_2$; at $15^\circ$ offset, speech leaks downward and gets subtracted by $\vec h$. (b) On-axis $0^\circ$ (green) holds `0.0 dB` target while crushing interference by `−12.5 dB`, whereas $15^\circ$ mismatch (hatched red) self-cancels the target voice by `−2.3 dB`.

<a name="sec-5-7"></a>

### 5.7 Post-Filtering: Bridging Single-Channel SPP to Neural Masks

Limited sensor count and small low-frequency apertures leave diffuse noise and late reverberation in the beamformer output. **Post-filtering** multiplies each output time–frequency bin by a real nonnegative gain $G[k,\ell]$. Three classic noise-estimation families cover the main trade-offs:

| Family | Key Reference | Core Mechanism and Boundary |
|---|---|---|
| **Zelinski cross-spectrum** | [Zelinski, 1988](https://doi.org/10.1109/ICASSP.1988.197172) | Estimates uncorrelated noise as $A-C$ on aligned channels and scales by $\|\vec w\|_2^2$; underestimates correlated low-frequency diffuse noise ([E05-07](#e05-07)) |
| **McCowan correction** | [McCowan and Bourlard, 2003](https://doi.org/10.1109/TSA.2003.818212) | Incorporates diffuse coherence $\Gamma_{ij}$ via $(A-C)/(1-\bar\Gamma)$; requires a denominator floor as $\bar\Gamma\to 1$ at low frequency |
| **LSA / OM-LSA** | [Ephraim and Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550); [Cohen and Berdugo, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf) | Log-spectral amplitude criterion + geometric blending with per-bin speech presence probability $p_s$, curbing musical noise |

The modern bias-corrected Zelinski output residual noise estimate ($M\ge 2$) is

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

Under correlated diffuse noise with pairwise coherence $\Gamma_{ij}=\operatorname{sinc}(2fd_{ij}/c)$, McCowan solves the two-equation system $\Phi_{ii}=\phi_s+\phi_n$ and $\operatorname{Re}\Phi_{ij}=\phi_s+\Gamma_{ij}\phi_n$ across pairs, giving

$$\hat\phi_{n,\mathrm{McCowan}}=\frac{A-C}{\max(1-\bar\Gamma,\,\varepsilon_\Gamma)},\qquad
\bar\Gamma=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\Gamma_{ij}.$$

Flooring $1-\bar\Gamma\ge\varepsilon_\Gamma$ (typically $0.1$–$0.2$) stops low-frequency variance blow-up as $\bar\Gamma\to 1$ ([E05-07](#e05-07)).

<a name="sec-5-7-1"></a>

#### 5.7.1 Time–Frequency Speech Presence Probability (SPP) and Blind MCRA Covariance Tracking

Frame-level VAD outputs only a hard $0/1$ switch for the whole frame. **Speech Presence Probability (SPP)** assigns a continuous probability to every bin $[k,\ell]$. **Minima Controlled Recursive Averaging (MCRA)** ([Cohen and Berdugo, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)) tracks sliding-window local power minima $S_{\min}[k,\ell]$ per bin, compares smoothed power $S[k,\ell]/S_{\min}[k,\ell]$ against threshold $\delta_{\mathrm{mcra}}$ to update speech-presence probability $p_n[k,\ell]$ (here $p_n\to 1$ signals speech and freezes noise tracking), and updates residual noise PSD $\hat\lambda_d[k,\ell]$:

$$\begin{aligned}
\tilde\alpha_d[k,\ell]&=\alpha_d+(1-\alpha_d)\,p_n[k,\ell],\\
\hat\lambda_d[k,\ell+1]&=\tilde\alpha_d[k,\ell]\hat\lambda_d[k,\ell]
+\big(1-\tilde\alpha_d[k,\ell]\big)|Y[k,\ell]|^2.
\end{aligned}\tag{5-20}$$

##### Blind MCRA-SPP Multichannel Noise Covariance Recursion (Zero-Oracle MVDR Loop)

This exact blind MCRA-SPP recursion powers **Track 3 of our primary G04-BF clinic**: using $(1-p_n[k,\ell])$ as a blind per-bin noise weight updates the multichannel covariance $\hat{\mathbf R}_{nn}[k,\ell]$ without any oracle noise labels, lifting RealMAN SRMR clarity from `13.42 dB` (raw mic) and `13.26 dB` (blind DSB) to `14.05 dB`.

<a name="sec-5-7-2"></a>

#### 5.7.2 Wiener, LSA, and OM-LSA Post-Filtering (with Figure 51)

Given output power $\Phi_{yy}$ and noise PSD $\hat\lambda_d$, the floored **single-channel Wiener post-filter** ($G_{\min}\in(0,1)$) is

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

![Figure 230: Unified classical beamforming workflow across MVDR-WNG, GSC, LCMV/Frost, SDW-MWF, and blind post-filtering](../figures_en/fig230_mvdr_wng_gsc_sdwmwf_unified_flow.png)

> **How to read Figure 230**: Four classical branches—eigendomain WNG-loaded MVDR, GSC with ABM and TJR freezing, LCMV/Frost, and SDW-MWF—all align along $\mathbf R_{nn}^{-1}\vec b$ under rank-1 targets, differing only by a real per-bin scalar. Appending blind MCRA-SPP and OM-LSA suppresses residual diffuse noise to close the classical front-end loop.

**Natural Bridge to Neural Spatial Filtering.** Both MCRA's $p_n[k,\ell]$ and OM-LSA's $p_s[k,\ell]$ rely on single-channel energy statistics to label each time–frequency bin as speech or noise, which falters under nonstationary competing talkers. Handing that time–frequency estimation role to deep networks—first as mask predictors inside analytical MVDR, then as differentiable layers and full spectro-spatial neural networks—defines modern multichannel speech enhancement (§5.9).

<a name="sec-5-8"></a>

### 5.8 Spherical-Harmonic 3D Beamforming (Extension Pointer)

Mounting microphones on a rigid spherical shell achieves mirror-free, rotation-invariant 3D beamforming via orthogonal spherical harmonics $Y_l^m(\Omega)$. An $N$-th-order sphere reaches the Uzkov-analogous maximum directivity $Q_{\max}=(N+1)^2$ in every 3D direction, with Tikhonov radial regularization guarding the low-frequency $(\kappa R)^{-2l}$ noise cliff. Full derivations—coordinates, open/rigid weights, FOA (ACN / SN3D) encoding, and head-tracked rotation—live in **[Chapter 14 §§14.2–14.4](14_spatial-wearable-arrays.md#sec-14-2)** and **[Appendix C §18.6](18_appendix-advanced-math.md#sec-18-6)** (see [E05-09](#e05-09) for tetrahedral sampling). Next, we turn to modern differentiable hybrid and all-neural spatial filters.

<a name="sec-5-9"></a>

### 5.9 Differentiable Hybrid Beamforming and All-Neural Spatial Filtering (2016–2026)

Modern multichannel enhancement has evolved through five distinct generations:

1. **Generation 1 (Mask-Guided Analytical Beamformers)**: Neural networks predict time–frequency masks $m_s, m_n$ to estimate $\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$ for analytical CW-RTF MVDR, Souden MVDR, or GEV-BAN, culminating in 2026 differentiable WNG-MVDR and distributed per-channel masking.
2. **Generation 2 (Structured Hybrid Replacement)**: Networks replace ill-conditioned matrix inversion and eigendecomposition directly with recurrent modules while keeping linear spatial summation (ADL-MVDR).
3. **Generation 3 (End-to-End Time-Domain & 3D Complex-Embedding Beamformers)**: Ultra-low-latency filter-and-sum with channel-invariant pooling (FaSNet-TAC) and causal 3D complex-embedding beamformers (EaBNet, TaylorBeamformer).
4. **Generation 4 (Dual-Axis Spectro-Spatial Networks & Streaming SSMs)**: Explicit alternation of cross-frequency and cross-time modeling—from 2-layer FT-JNF and 4-cue McNet to NBSS/NBC2, multi-channel TF-GridNet, SpatialNet, and linear-complexity causal Mamba architectures (`oSpatialNet-Mamba`, DeFT-Mamba, MCMamba, MC-SEMamba).
5. **Generation 5 (Geometry-Agnostic & Virtual-Aperture Models, 2025–2026)**: Spherical-harmonic channel dropout (AmbiDrop), 3D coordinate dynamic kernels (Geo-DConv + TACT), and generative virtual microphones (Spatial-Magnifier).

![Figure 97: Hybrid bridge from neural time-frequency masks to analytical beamforming](../figures_en/fig97_mask_guided_beamforming.png)

At fixed bin $k$, let $W_c=\sum_\ell m_c[k,\ell]$ be the mask sum for class $c\in\{s,n\}$ and $\varepsilon>0$ a positive floor. Nonnegative masks $m_c[k,\ell]\in[0,1]$ guarantee positive semidefinite spatial covariances (boundaries in [E05-12](#e05-12)):

$$D_c=\max(W_c,\varepsilon),\qquad
\mathbf Q_c=\sum_\ell m_c[k,\ell]\vec x[k,\ell]\vec x^H[k,\ell],\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.\tag{5-24}$$

<a name="sec-5-9-1"></a>

#### 5.9.1 Practical RTF Estimation (CW-RTF), Souden MVDR, and GEV-BAN Phase Restoration

In reverberant rooms without known array geometry, three algebraic solvers convert $(\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn})$ into spatial weights:

1. **Covariance Whitening RTF (CW-RTF)** ([Markovich-Golan and Gannot, 2015](https://doi.org/10.1109/ICASSP.2015.7178028); [Gannot et al., 2017](https://doi.org/10.1109/TASLP.2016.2647702)): Direct subtraction $\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ loses positive semidefiniteness at low SNR. Under $\mathbf R_{xx}=\phi_s\vec h\vec h^H+\mathbf R_{nn}$, Cholesky whitening $\mathbf R_{nn}=\mathbf L\mathbf L^H$ yields $\tilde{\mathbf R}_{xx}=\mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}=\phi_s(\mathbf L^{-1}\vec h)(\mathbf L^{-1}\vec h)^H+\mathbf I_M$, whose principal eigenvector $\vec v_{\max}$ is strictly parallel to $\mathbf L^{-1}\vec h$. Unwhitening and normalizing to reference Mic $r$ recovers the exact RTF before calling MVDR Eq. (5-7):

$$\begin{aligned}
\tilde{\mathbf R}_{xx}&=\hat{\mathbf R}_{nn}^{-1/2}\hat{\mathbf R}_{xx}\hat{\mathbf R}_{nn}^{-H/2},\qquad
\vec v_{\max}=\operatorname{PEV}(\tilde{\mathbf R}_{xx}),\\
\hat{\vec d}&=\hat{\mathbf R}_{nn}^{1/2}\vec v_{\max},\qquad
\hat{\vec a}_{\mathrm{CW}}=\hat{\vec d}/\hat d_r.
\end{aligned}\tag{5-25}$$

2. **Souden Trace-Normalized MVDR** ([Souden et al., 2010](https://doi.org/10.1109/TASL.2009.2025790)) **and GEV-BAN** ([Warsitz and Haeb-Umbach, 2007](https://doi.org/10.1109/TASL.2007.898454)): Maximizing narrowband output SNR $\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}$ yields $\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v$. For rank-$1$ $\mathbf R_{ss}=\phi_s\vec h\vec h^H$, $\mathbf R_{nn}^{-1}\mathbf R_{ss}\vec e_r=\phi_s h_r^*\mathbf R_{nn}^{-1}\vec h$ and $\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})=\phi_s\vec h^H\mathbf R_{nn}^{-1}\vec h$, so their ratio cancels $\phi_s$ without any eigendecomposition and anchors phase to $h_r s$:

$$\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v,\qquad
g_{\mathrm{BAN}}=\frac{\sqrt{\|\hat{\mathbf R}_{nn}\vec v\|_2^2/M}}{\vec v^H\hat{\mathbf R}_{nn}\vec v},\qquad
\vec w_{S,r}=\frac{\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss}\vec e_r}{\operatorname{tr}(\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss})}.\tag{5-26}$$

**Automatic Reference-Mic Selection and Cross-Frequency Phase Repair.** Choosing a blocked reference mic makes $\hat h_r\approx 0$ and destabilizes division. Production systems pick the highest-SNR reference mic automatically via $r^\star=\arg\max_r\sum_k[\hat{\mathbf R}_{ss}[k]]_{rr}/\sum_k[\hat{\mathbf R}_{nn}[k]]_{rr}$. Meanwhile, because GEV-BAN's $g_{\mathrm{BAN}}>0$ is real positive, each frequency bin retains an arbitrary eigenvector phase $e^{\mathrm j\varphi_k}$ that scrambles time-domain waveforms (Figure 68; proved in [E05-15](#e05-15)). Repairing GEV-BAN requires explicit phase alignment: either anchor to reference Mic $r$ via $\vec w[k]\leftarrow\vec w[k]e^{-\mathrm j\angle w_r[k]}$ or recurse across adjacent bins via $\vec w[k]\leftarrow\vec w[k]e^{-\mathrm j\angle(\vec w[k]^H\vec w[k-1])}$.

```text
+-------------------------------------------------------------------------+
|       Parallel Dataflow: Souden-MVDR vs. CW-RTF vs. GEV-BAN + Phase     |
+-------------------------------------------------------------------------+
  Masks m_s, m_n [B,F,T] + X [B,M,F,T]
        |
        v
  [Weighted SCM: R_ss, R_nn (F,M,M) + Hermitian sym + Relative diag load]
        |
        +---> [Souden-MVDR]: Pick best ref mic r* -> solve(R_nn, R_ss) e_r*
        |                    / tr(R_nn^-1 R_ss)  (EVD-free, differentiable)
        |
        +---> [CW-RTF MVDR]: Cholesky R_nn = L L^H -> PEV(L^-1 R_xx L^-H)
        |                    -> unwhiten d_hat -> MVDR Eq. (5-7)
        |
        +---> [GEV-BAN+PAN]: Cholesky GEVD -> w_gev -> scale by g_BAN
                             -> phase align exp(-j angle(w_ban[r*]))
```

```python
import numpy as np

def souden_mvdr_weights(R_ss, R_nn, diag_load=1e-4, ref_mic=None):
    """EVD-free Souden MVDR with automatic max-SNR reference mic and trace guard."""
    F, M, _ = R_nn.shape
    W = np.zeros((F, M), dtype=np.complex128)
    I_M = np.eye(M, dtype=np.complex128)
    if ref_mic is None:
        snr_m = np.real(np.diagonal(R_ss, axis1=1, axis2=2)).sum(axis=0) / (
            np.real(np.diagonal(R_nn, axis1=1, axis2=2)).sum(axis=0) + 1e-12
        )
        ref_mic = int(np.argmax(snr_m))

    for k in range(F):
        Rss = 0.5 * (R_ss[k] + R_ss[k].conj().T)
        Rnn = 0.5 * (R_nn[k] + R_nn[k].conj().T)
        tr_nn = max(float(np.real(np.trace(Rnn))), 1e-12)
        M_mat = np.linalg.solve(Rnn + (diag_load * tr_nn / M) * I_M, Rss)
        denom = float(np.real(np.trace(M_mat)))
        if denom <= 1e-10:
            W[k, ref_mic] = 1.0
        else:
            W[k] = M_mat[:, ref_mic] / denom
    return W, ref_mic
```

**Five-Way Algebraic Unification.** Under rank-$1$ target $\mathbf R_{ss}=\phi_s\vec b\vec b^H$ ($q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$), **MVDR, MPDR, GSC, Souden MVDR, GEV, and rank-1 SDW-MWF are all collinear along $\mathbf R_{nn}^{-1}\vec b$**, attaining the exact same maximum narrowband output SNR and differing only by a per-bin scalar post-filter:

| Mask Beamformer | Rank-1 Closed-Form Weight | Response to Reference Image $b_r S$ | Cross-Frequency Phase & Gain Fidelity |
|---|---|---|---|
| Raw GEV | $c\,\mathbf R_{nn}^{-1}\vec b$ | Arbitrary complex scalar | Both magnitude and phase distorted per bin |
| GEV-BAN (Eq. 5-26) | $e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\frac{\|\vec b\|_2}{\sqrt M}$ | Normalized gain, arbitrary phase $e^{-\mathrm j\varphi_c}$ | Restores magnitude spectrum; needs phase alignment |
| **CW-RTF / Souden MVDR** | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | **Exactly $1$** | Preserves reference magnitude & phase (full-rank limit in [E05-11](#e05-11)) |
| Rank-1 SDW-MWF (Eq. 5-14) | $G_\mu\vec w_{\mathrm{MVDR}}$ | Real Wiener shrinkage $G_\mu\in(0,1)$ | Zero extra phase bias; minimizes weighted MSE |

![Figure 68: Equal-power two-tone waveforms distorted by cross-frequency phase rotation](../figures_en/fig68_phase_reference.png)

> **How to read Figure 68**: Holding $500\ \mathrm{Hz}$ fixed and multiplying $1500\ \mathrm{Hz}$ by $-1$ (red) or $+\mathrm j$ (green) leaves steady-state power identical at $0.010$, yet visibly corrupts the waveform (MSE $0.000$, $0.020$, $0.010$), showing why cross-frequency phase anchoring matters.

##### Differentiable Mask-MVDR, Complex Cholesky Gradients, and 2026 WNG-MVDR

Early mask beamformers (Heymann et al., ICASSP 2016; Erdogan et al., Interspeech 2016) trained masks with fixed IRM/IBM targets disconnected from the linear solver. Modern pipelines backpropagate waveform SI-SDR or compressed complex-spectrum losses **directly through the differentiable Souden/MVDR linear solve** (Boeddeker et al., ICASSP 2018). For a Hermitian positive-definite linear solve $\mathbf R\vec u=\vec a$ with $\mathbf R=\hat{\mathbf R}_{nn}+\delta\mathbf I$ and real-valued training loss $\mathcal L$, the Wirtinger adjoint gradient is

$$\bar{\vec v}=\mathbf R^{-1}\bar{\vec u},\qquad
\frac{\partial\mathcal L}{\partial\mathbf R^*}=-\bar{\vec v}\,\vec u^H=-\mathbf R^{-1}\bar{\vec u}\,\vec u^H.\tag{5-27}$$

Because $\mathbf R^{-1}$ appears twice on the right-hand side of Eq. (5-27), near-singular noise covariances ($\lambda_{\min}\to 0$) amplify gradient norms as $1/\lambda_{\min}^2$ and trigger `NaN` explosions under `FP16`. Production pipelines therefore run Cholesky solves (`cholesky_solve`) plus relative trace regularization in `complex64`/`complex128` alongside gradient clipping.

For streaming operation without utterance-level delay, online recursive SCMs maintain an explicit state buffer `R_ss, R_nn: [F, M, M]` (at $F=257, M=6$ in `complex64`, exact state memory is $2\times 257\times 36\times 8\ \mathrm B = 144.6\ \mathrm{KiB}$, with latency locked to the STFT window, typically `32 ms`):

$$\hat{\mathbf R}_{cc}[k,\ell]=\alpha_{\mathrm f}\hat{\mathbf R}_{cc}[k,\ell-1]+(1-\alpha_{\mathrm f})\,m_c[k,\ell]\,\vec x[k,\ell]\vec x^H[k,\ell]\qquad (c\in\{s,n\}).$$

Three milestones define the differentiable hybrid frontier through 2026:

**1. Differentiable WNG-MVDR (Deng et al., Interspeech 2026, `arXiv:2606.24137`).** Instead of hand-tuning static diagonal loading against steering mismatch and self-noise, a dual-branch network predicts both per-bin noise masks (forming $\hat{\mathbf R}_{nn}[k]$) and a **frequency-varying white-noise-gain floor $\gamma[k]\in(0,M)$**. An implicit differentiable WNG-constrained MVDR layer solves for the optimal loading $\delta^\star(\gamma[k])$ inside the forward pass:

$$\vec w(\delta^\star)=\frac{\big(\hat{\mathbf R}_{nn}[k]+\delta^\star\mathbf I\big)^{-1}\vec a[k]}{\vec a^H[k]\big(\hat{\mathbf R}_{nn}[k]+\delta^\star\mathbf I\big)^{-1}\vec a[k]},\qquad
\text{s.t.}\;\|\vec w(\delta^\star)\|_2^2\le \frac{1}{\gamma[k]}.\tag{5-28}$$

Via the implicit function theorem, end-to-end waveform losses backpropagate directly through $\delta^\star(\gamma[k])$ without unrolling bisection iterations or requiring ground-truth $\gamma[k]$ labels.

**2. Online Distributed Per-Channel Masking (Middelberg et al., IWAENC 2026, [arXiv:2607.26623](https://arxiv.org/abs/2607.26623)).** In spatially distributed arrays where microphones sit at very different SNRs, pooling one shared mask across channels fails. Each node instead predicts its own mask $m_m[k,\ell]$ and pre-filters $\sqrt{m_m[k,\ell]}\,x_m[k,\ell]$ inside a causal sliding-window SCM update—yet as Section 3.1 of that study cautions (and [E05-12](#e05-12) proves by hand), unequal per-channel masks alter both target RTFs and covariance rank, requiring careful trade-offs.

![Figure 272: Differentiable robust WNG-MVDR architecture and RealMAN 32-mic sim-to-real gap](../figures_en/fig272_diff_wng_mvdr_and_realman_gap.png)

> **How to read Figure 272**: (a) Dual-branch differentiable WNG-MVDR predicts noise masks and frequency-wise floors $\gamma[k]$, backpropagating through implicit loading $\delta^\star$. (b) RealMAN 32-mic CER bars expose severe degradation from simulation-only neural training, underscoring real-data alignment and linear physical safeguards. Independently redrawn after Deng et al. (2026, `arXiv:2606.24137`) and Yang et al. (2024).

##### All-Deep Hybrid Beamforming: ADL-MVDR

**ADL-MVDR** (Zhang et al., ICASSP 2021, `arXiv:2008.06994`) eliminates matrix inversion and eigendecomposition altogether by feeding flattened frame-wise outer products $\Phi_{ss}[k,\ell],\Phi_{nn}[k,\ell]$ into two lightweight recurrent modules (`RNN_inv` and `RNN_pca`) that directly output frame-wise complex beam weights $\vec w[k,\ell]$ before final linear summation $y[k,\ell]=\vec w^H[k,\ell]\vec x[k,\ell]$.

```text
+-------------------------------------------------------------------------+
|   Hybrid Differentiable Frontier: Deng26 WNG-MVDR & ADL-MVDR Flows      |
+-------------------------------------------------------------------------+
[A] Deng26 Differentiable WNG-MVDR (arXiv:2606.24137)
  X [B,M,F,T] --+-> Branch 1 (Noise Mask Net) --> R_nn [B,F,M,M] --+
                |                                                   v
                +-> Branch 2 (WNG Floor Net)  --> gamma [B,F,1] -> [Diff.
                                                                    WNG-MVDR
                                                                    Layer]
                                                                      |
                    Waveform SI-SDR / L1 Loss <--- iSTFT <--- w^H X <-+

[B] ADL-MVDR (Zhang et al., ICASSP 2021, arXiv:2008.06994)
  X [B,2M,F,T] -> [cRM CNN/TCN] -> outer products Phi_ss, Phi_nn
       -> flatten [B*F, T, 2*M^2]
          |-- RNN_inv (2x GRU/LSTM -> replaces R_nn^-1) --+
          +-- RNN_pca (2x GRU/LSTM -> replaces PEV/RTF) --+-> LN + FC
                                                                |
              Waveform [B,L] <-- iSTFT <-- w^H X <-- w [B,F,T,M,2]
```

**Training, Causality, and Boundaries.** ADL-MVDR trains end-to-end with negative SI-SDR (512-point STFT, `32 ms` window / `16 ms` hop) and becomes strictly causal with unidirectional GRUs (`32 ms` algorithmic latency). However, its $2M^2$ input width ties it to a fixed channel count $M$ ($M\le 8$ in practice), and learned weights no longer guarantee exact analytical $\vec w^H\vec a=1$. Linear mask-MVDR preserves low ASR distortion (down to `1.77%` WER on CHiME-4 `et05_real` with strong SSL backends), yet remains bounded by $M-1$ spatial nulling degrees of freedom.

##### Time-Domain Channel-Invariant Multichannel Architecture: FaSNet-TAC

To break the STFT latency ceiling with learned spatial filters, **FaSNet-TAC** (Luo et al., ASRU 2019; ICASSP 2020, `arXiv:1910.14104`) replaces STFT framing with ultra-short `4 ms` time-domain windows (`64` samples @ $16\ \mathrm{kHz}$, `2 ms` hop) and normalized cross-correlation (NCC) cues. Its core innovation is **Transform–Average–Concatenate (TAC)** interleaved inside Dual-Path RNN (DPRNN) blocks: every channel passes through a shared nonlinear transform $\mathcal T(\cdot)$, averages symmetrically across all $M$ channels, and concatenates the global mean back to each channel via $\mathcal H(\cdot)$. By algebraic symmetry, FaSNet-TAC is **strictly invariant to both microphone permutation and channel count $M$**:

$$\vec g_m=\mathcal T(\vec f_m),\qquad
\bar{\vec g}=\frac{1}{M}\sum_{j=1}^M \vec g_j,\qquad
\tilde{\vec f}_m=\vec f_m+\mathcal H\!\left(\big[\vec g_m;\,\bar{\vec g}\big]\right).\tag{5-29}$$

```text
+-------------------------------------------------------------------------+
|       FaSNet-TAC Ultra-Low-Latency Time-Domain Filter-and-Sum           |
+-------------------------------------------------------------------------+
  Waveforms x [B,M,L] -> Frame (W=64/4ms, H=32/2ms) -> [B,M,T,64]
     |-> Stage 1: Pairwise NCC + shared 1D Conv -> [B,M,N,T]
     +-> B x [Channel-Independent DPRNN + TAC Block]:
           Transform: shared FC+PReLU -> f_m [B,M,N',T]
           Average:   f_avg = (1/M) sum_m f_m [B,1,N',T]  (perm/M inv.)
           Concat:    [f_m; f_avg] -> shared FC+LN -> [B,M,N,T]
     |-> Filter Head: time-domain FIR h_{s,m,t} [B,S,M,T,L_f]
     +-> Filter-and-Sum + OLA -> y [B,S,L]  (Causal latency: 2-8 ms!)
```

Trained with uPIT negative SI-SDR on dynamically simulated spatialized WSJ0-2mix (2–6 ad-hoc or fixed mics), FaSNet-TAC uses only **`0.7M–2.6M` parameters** and **`1–5 GMACs/s`**, achieving `2–8 ms` causal latency suitable for hearing aids. Its main weakness is uniform averaging inside TAC (Eq. 5-29): one severely noisy or occluded microphone degrades the pooled mean, and lacking explicit frequency decomposition caps its performance in heavy reverberation.

![Figure 269: FaSNet-TAC permutation-equivariant time-domain multichannel architecture](../figures_en/fig269_fasnet_tac_architecture.png)

> **How to read Figure 269**: (a) Two-stage time-domain filter-and-sum cuts causal algorithmic latency down to `2–8 ms` across arbitrary microphone counts. (b) The three-step TAC operator enforces exact permutation and channel-count equivariance. Independently redrawn after Luo et al. (2020, `arXiv:1910.14104`).

##### 3D Complex-Embedding and Taylor-Expansion Beamformers: EaBNet and TaylorBeamformer

**EaBNet** (Li et al., ICASSP 2022, `arXiv:2109.00265`) replaces classical $M\times M$ spatial covariances with a learned 3D complex embedding tensor $\tilde{\mathbf E}\in\mathbb C^{F\times T\times 64}$. Its **Embedding Module (EM)** uses a 5-stage causal 2D-GLU U-Net (`k=(2,3)` looking only at current and past 1 frame, frequency stride `2`) plus an 18-layer causal dilated S-TCN bottleneck (`dilation={1,2,4,8,16,32}`), followed by a frequency-shared **Beamforming Module (BM)** with 2-layer unidirectional LSTMs outputting frame-wise complex weights $\tilde{\mathbf M}[k,\ell]\in\mathbb C^M$:

$$\hat S_{\mathrm{bf}}[k,\ell]=\sum_{m=1}^{M}\tilde M_m^*[k,\ell]\,X_m[k,\ell],\qquad
\mathcal L_{\mathrm{comp}}=\left\|\,|S|^{0.5}e^{\mathrm j\theta_S}-|\hat S|^{0.5}e^{\mathrm j\theta_{\hat S}}\,\right\|_2^2.$$

```text
+-------------------------------------------------------------------------+
|       EaBNet Causal 3D Complex-Embedding Beamformer (2.84M, RTF 0.59)   |
+-------------------------------------------------------------------------+
  M-mic STFT X_in [B,2M,T,257]
     |-> [EM: 5x Causal 2D-GLU Conv (k=(2,3), s=(1,2), C=64)] -> [B,64,T,4]
     |-> [Bottleneck: flatten [B,256,T] -> 3x6 Causal Dilated S-TCM]
     |-> [5x Causal 2D-DeGLU + skip] -> 3D Embedding E [B,64,T,257] x2
     +-> [BM: reshape [B*257,T,128] -> LN -> 2x Uni-LSTM(64) -> 2x FC]
           |-> Weights M_tilde [B,257,T,M,2] -> Sum + Optional PostNet
```

Trained with Adam and power-compressed complex MMSE ($\beta=0.5$) on 9-mic simulated DNS data (`-5` to `+2 dB` SNR), EaBNet reaches **`2.84M` parameters**, **`7.42–7.45 GMACs/s`**, and measured **Intel Core i5-4300 CPU (`1.90 GHz`) `RTF = 0.59`**, with BM LSTM states occupying just `257.0 KiB` in FP32 ($2\times 2\times 257\times 64\times 4\ \mathrm B$). On 9-mic DNS simulation, EaBNet achieves **PESQ `2.90` / ESTOI `75.97%` / SDR `5.73 dB`** (`3.03 / 78.06% / 6.12 dB` with a GaGNet PostNet). **TaylorBeamformer** (Li et al., Interspeech 2022, `arXiv:2203.07195`) extends this paradigm by framing multichannel enhancement as a complex Taylor-series expansion: a zeroth-order spatial beamforming term isolates coarse target speech, while $Q$ higher-order spectral-spatial residual blocks refine nonlinear distortions iteratively:

$$\hat S[k,\ell]=\underbrace{\vec w_0^H[k,\ell]\,\vec x[k,\ell]}_{\text{0th-order linear spatial beamformer}}
+\sum_{q=1}^{Q}\underbrace{\frac{1}{q!}\,\mathcal G_q\!\left(\hat S^{(q-1)}[k,\ell],\,\mathbf Z[k,\ell]\right)}_{\text{orders }1\text{--}Q\text{: residual nonlinear refinement}}.\tag{5-30}$$

Both EaBNet and TaylorBeamformer remain tied to fixed microphone counts and lose tracking accuracy on fast-moving talkers (`7.2 dB` SDR for EaBNet versus `12.2 dB` for `oSpatialNet-Mamba`).

##### Dual-Axis Spectro-Spatial Networks: FT-JNF, McNet, NBSS/NBC2, and Multi-Channel TF-GridNet

Instead of compressing frequency axes through U-Net downsampling, Generation 4 networks preserve full STFT resolution `[B, C, T, F]` and alternate lightweight sequence models across the **frequency axis ($F$)** and **time axis ($T$)**:

1. **FT-JNF** ([Tesch and Gerkmann, *IEEE/ACM TASLP* 2023](https://doi.org/10.1109/TASLP.2022.3221046)): Proves that just **two stacked LSTMs** unlock strong nonlinear spatial filtering—**provided frequency scanning runs before time scanning**. Layer 1 (`F-LSTM`, bidirectional, `H=256`) scans `[B*T, F, 2M]` independently per frame (**zero temporal lookahead**) to integrate cross-frequency IPD slopes; Layer 2 (`T-LSTM`, `H=128`) scans `[B*F, T, 512]` per bin to track temporal stationarity before predicting a complex ratio mask (cIRM). Switching Layer 2 to a unidirectional LSTM yields strict `32 ms` causality with only **`1.2M–1.4M` parameters** and `257.0 KiB` FP32 state cache.
2. **McNet (Yang et al., ICASSP 2023, `arXiv:2211.08872`)**: Explicitly factors acoustic cues into a four-stage cascade—full-band spatial (along $F$) → narrowband spatial (along $T$) → subband spectral ($\pm N$ neighbor bins along $T$) → full-band spectral (along $F$)—reaching **`1.9M` parameters** (`29.7 GFLOPs/s` causal) and jumping CHiME-3 SDR from `16.9 dB` (FT-JNF) to **`19.0 dB`**.

![Figure 270: Architecture comparison of FT-JNF/McNet, EaBNet, and TaylorBeamformer](../figures_en/fig270_ftjnf_eabnet_taylorbf_arch.png)

> **How to read Figure 270**: Three compact designs sit side by side: (a) two-layer F-then-T FT-JNF expanding into four-cue McNet, (b) EaBNet replacing explicit SCMs with a 3D complex embedding, and (c) TaylorBeamformer decoupling zeroth-order linear beamforming from higher-order residual refinement. Independently redrawn after Tesch & Gerkmann (2023) and Li et al. (2022, `arXiv:2203.07195`).
3. **NBSS and NBC2 (Quan & Li, 2022–2024)**: Showed that even a pure narrowband network processing each frequency bin independently across time (`[B*F, T, 2M]`) performs implicit spatial-covariance clustering (NBSS), and adding lightweight cross-frequency self-attention or convolutions (NBC2) resolves cross-bin permutation ambiguity—laying the direct foundation for SpatialNet.
4. **Multi-Channel TF-GridNet** ([Wang et al., *IEEE/ACM TASLP* 2023](https://doi.org/10.1109/TASLP.2023.3304482)): Stacks `B_blk = 6` three-path blocks on `Z: [B, D, T, F]` ($D=48$) using `Wav+Mag+MC` composite loss:
   - **Path 1 (Intra-frame full-band along $F$)**: `Unfold(k=4, s=1)` → `[B*T, F', 4D]` → LN → BiLSTM (`H=192/256`) → `Deconv1d`;
   - **Path 2 (Subband temporal along $T$)**: `Unfold(k=4, s=1)` → `[B*F, T', 4D]` → LN → BiLSTM → `Deconv1d`;
   - **Path 3 (Cross-frame global self-attention along $T$)**: Pointwise compression to $E=4/8$ → flatten `[B, T, E*F]` → 4-head full-utterance MHSA for global speaker consistency.

```text
+-------------------------------------------------------------------------+
|     Dual-Axis Spectro-Spatial Comparison: FT-JNF vs. MC TF-GridNet      |
+-------------------------------------------------------------------------+
[FT-JNF: 2 Layers, 1.2M-1.4M]
  X [B,T,F,2M] -> F-BiLSTM [B*T,F,2M] (zero lookahead!)
               -> T-LSTM   [B*F,T,512] (Uni for causal) -> cIRM [B,F,T,2]

[Multi-Channel TF-GridNet: 6 Blocks, 8M-14.7M, 462 G MACs / 4 s]
  X [B,2M,T,F] -> Conv2d(3x3)+gLN -> Z [B,D,T,F]
    +-> Repeat 6x:
    |   (1) Intra-frame Unfold+BiLSTM+Deconv1d (along F) + res
    |   (2) Subband     Unfold+BiLSTM+Deconv1d (along T) + res
    |   (3) Cross-frame 4-Head MHSA on [B,T,E*F]         + res
    +-> Deconv2d(3x3) -> Target Complex Spectra [B,2S,T,F] -> iSTFT
```

![Figure 295: Multi-channel TF-GridNet official overall architecture](../figures_en/fig295_paper_mc_tfgridnet.png)

> **How to read Figure 295**: Each multi-channel TF-GridNet block cascades intra-frame full-band BiLSTM, subband temporal BiLSTM, and cross-frame multi-head self-attention for joint spectro-spatial complex spectral mapping. Source: Wang et al., *IEEE/ACM TASLP* 2023, `arXiv:2211.12433`, Fig. 2, CC BY 4.0.

On 6-mic SMS-WSJ, single-stage TF-GridNet achieves **`19.9 dB` SI-SDR**, and two-stage TF-GridNet bridged by a linear MFWF/MVDR beamformer reaches **`22.8 dB` SI-SDR / `3.89–4.08` PESQ / `6.76%–6.92%` WER** (and **`2.00%` WER** on CHiME-4 `et05_real` with joint ASR). Its drawbacks are heavy compute (`14.7M` / `462 G MACs` per 4 s clip) and $O(T^2)$ full-utterance attention memory on long meetings.

![Figure 296: Two-stage TF-GridNet + MFWF hybrid framework versus single-stage base TF-GridNet](../figures_en/fig296_paper_twostage_tfgridnet.png)

> **How to read Figure 296**: (a) The two-stage hybrid inserts a physical multi-frame Wiener filter between DNN1 initial separation and DNN2 refinement to combine spatial linearity with neural spectral repair. (b) Comparison against the single-stage base TF-GridNet backbone. Source: Wang et al., `arXiv:2211.12433` & `arXiv:2209.03952`, CC BY 4.0.

##### SpatialNet, Streaming `oSpatialNet-Mamba`, and Multi-Channel SSMs (2024–2026)

**1. SpatialNet and OnlineSpatialNet (`oSpatialNet-Mamba`).** **SpatialNet** ([Quan and Li, *IEEE/ACM TASLP* 2024](https://doi.org/10.1109/TASLP.2024.3357036)) strips away heavy `Unfold/Deconv` layers in favor of clean alternating **Cross-Band** and **Narrow-Band** blocks (`small`: $L=8, H=96, C'=192, C''=8$; `large`: $L=12, H=192, C'=384, C''=16$). Crucially, its Cross-Band block operates strictly frame-by-frame (`[B*T, F, H]`) using two `F-Conv1d(k=3)` layers flanking a bottleneck **Full-Band Linear** layer ($H\to C''\to F\times F\to H$) that aligns cross-frequency phase slopes with **zero temporal lookahead**.

Its streaming successor **OnlineSpatialNet (`oSpatialNet-Mamba`, Quan & Li, *IEEE SPL* 2024, `arXiv:2403.07675`)** replaces quadratic narrowband self-attention with a **causal selective State Space Model (Mamba)** whose discretization step $\Delta_\ell$ and input/output projections $\mathbf B_\ell, \mathbf C_\ell$ adapt dynamically to each incoming frame $\vec u_\ell$:

$$\begin{aligned}
\overline{\mathbf A}_\ell&=\exp(\Delta_\ell\mathbf A),\qquad
\overline{\mathbf B}_\ell=(\Delta_\ell\mathbf A)^{-1}\bigl(\exp(\Delta_\ell\mathbf A)-\mathbf I\bigr)\Delta_\ell\mathbf B_\ell,\\
\vec h_\ell&=\overline{\mathbf A}_\ell\vec h_{\ell-1}+\overline{\mathbf B}_\ell\vec u_\ell,\qquad
\vec y_\ell=\mathbf C_\ell\vec h_\ell.
\end{aligned}\tag{5-31}$$

Why does Eq. (5-31) beat both causal masked attention (`oSpatialNet-MSA`) and fixed-decay Retention (`oSpatialNet-Ret`)? When a speaker stands still, selective gating shrinks $\Delta_\ell$ to lock long-term spatial statistics indefinitely in $O(1)$ memory; the instant the speaker walks to a new angle, input-dependent $\Delta_\ell$ spikes to flush stale spatial history immediately.

```text
+-------------------------------------------------------------------------+
|   SpatialNet & Causal oSpatialNet-Mamba (1.4M, 18.4 GFLOPs/s, 32 ms)    |
+-------------------------------------------------------------------------+
  M-mic STFT X [B,F,T,2M] -> Causal 1D Conv (along T, k=5, left-pad)
                          -> Z [B,F,T,H]   (small: L=8, H=96; large: 12,192)
     |
     v  Stack L Layers of [Cross-Band Block -> Narrow-Band Block]:
  +--[Cross-Band Block: per-frame [B*T, F, H] -> ZERO lookahead!]---------+
  |   F-Conv1d(k=3)+SiLU -> Full-Band Linear (H->C''->F->F->C''->H)       |
  |                      -> F-Conv1d(k=3)+SiLU + residuals                |
  +-----------------------------------------------------------------------+
     |
     v
  +--[Narrow-Band Block: per-bin [B*F, T, H] -> implicit SCM tracking]----+
  |   (1) Offline: MHSA  |  Streaming: Causal Mamba SSM (Eq. 5-31, O(1))  |
  |   (2) T-ConvFFN: LN -> Linear(H->C') -> SiLU -> Left-pad DWConv1d(5)  |
  |                     -> Linear(C'->H) + residual                       |
  +-----------------------------------------------------------------------+
     |
     v  Linear(H -> 2*S_spk) -> [B,F,T,2*S_spk] -> iSTFT -> [B,S_spk,L]

  Explicit O(1) Streaming Cache per Layer (duration-independent):
    ssm_state [F, E_d, d_state] + conv_state [F, E_d, d_conv-1]
    + tconv_buf [F, C', 4]   (Total algorithmic latency = 32 ms window)
```

**Training Recipe (`ST+LF`).** Offline SpatialNet trains with negative SI-SDR (plus uPIT for multi-speaker separation) using Adam (`lr = 1e-3`, exponential decay $0.99^{\text{epoch}}$). Streaming `oSpatialNet-Mamba` introduces **Short-signal Training + Long-signal Fine-tuning (`ST+LF`)** with negative SNR loss and **AdamW (`weight_decay = 0.001`)**: short utterances converge spatial filters rapidly, and long moving-speaker fine-tuning unlocks minute-scale streaming extrapolation without state drift.

![Figure 271: SpatialNet and causal oSpatialNet-Mamba cross-band/narrow-band architecture with 32 ms cache manifest](../figures_en/fig271_spatialnet_ospatialnet_mamba_arch.png)

> **How to read Figure 271**: Panels (a)–(c) detail the alternating backbone, the frame-local zero-lookahead Cross-Band block, and the causal Narrow-Band Mamba block with its length-invariant 32 ms $O(1)$ state cache manifest. Independently redrawn after Quan & Li (2024).

**2. 2024 Multi-Channel Mamba Trio.** Three 2024 architectures extended selective SSMs across both speech enhancement and general sound separation:

- **DeFT-Mamba (Lee & Choi, 2024, `arXiv:2409.12413`)**: Combines gated local time–frequency convolutions (GCB) with hybrid position-wise Mamba blocks for universal multichannel separation, cutting 4 s compute from `462 G MACs` (TF-GridNet, `14.7M`) and `71.8 G MACs` (SpatialNet-large, `7.3M`) down to **`4.2M / 58.2 G MACs`** while outperforming both.
- **MCMamba (Ren et al., 2024, `arXiv:2409.10376`)**: Replaces all four RNN cue stages of McNet with Mamba blocks, reaching **`20.8 dB` SDR** non-causal and **`19.8 dB` SDR** strictly causal on CHiME-3.
- **MC-SEMamba-6 (Ting et al., 2024, `arXiv:2409.17898`)**: Expands single-channel SEMamba's front 2D convolution to 6 mics (~128 extra parameters per mic; **`2.3M` total**) with TF-Mamba blocks and magnitude/phase heads, setting **`3.07` WB-PESQ / `98.5%` STOI / `21.9 dB` SDR** on CHiME-3.

![Figure 297: DeFT-Mamba three-dimensional spectro-spatial-temporal architecture](../figures_en/fig297_paper_deft_mamba.png)

> **How to read Figure 297**: DeFT-Mamba pairs gated convolution blocks with Flash Attention and bidirectional Mamba2 feed-forward layers across frequency and time for compact multichannel separation and classification. Source: Lee et al., `arXiv:2409.12413`, Fig. 1, CC BY 4.0.

##### Geometry-Agnostic, Virtual-Aperture, and Variable-I/O Frontiers (2025–2026)

Fixed-input models break whenever a product changes microphone count or PCB spacing. Four recent strategies decouple the neural backbone from hardware geometry:

$$\begin{aligned}
\text{AmbiDrop:}\quad &\tilde{\mathbf X}_{\mathrm{SH}}[k,\ell]=\mathbf M_{\mathrm{drop}}\,\mathbf E_{\mathrm{ASM}}[k]\,\vec x[k,\ell]\in\mathbb C^{(N+1)^2},\\
\text{Geo-DConv+TACT:}\quad &\mathbf Z[k,\ell]=\operatorname{GeoDConv}\!\left(\mathbf X[k,\ell];\,\mathbf W_{\mathrm{dyn}}(\mathbf P)\right),\quad \mathbf P\in\mathbb R^{M\times 3}.
\end{aligned}$$

- **AmbiDrop (Tatarjitzky & Rafaely, 2025/2026, `arXiv:2509.14855`)**: Projects any $M$-mic array into a unified $N$-th-order spherical-harmonic domain via Ambisonics Signal Matching ($\mathbf E_{\mathrm{ASM}}$), then applies **channel-wise dropout** during synthetic training to mimic real high-frequency encoding errors—enabling zero-retraining transfer onto unseen AR glasses with only one tiny per-bin matrix multiply.
- **Geo-DConv + TACT (Liu et al., Interspeech 2026, `arXiv:2607.18658`)**: Feeds explicit 3D microphone coordinates $\mathbf P\in\mathbb R^{M\times 3}$ into a Topology-Aware Coordinate Transformer (TACT) that synthesizes dynamic convolution kernels $\mathbf W_{\mathrm{dyn}}(\mathbf P)$ ahead of a standard SpatialNet backbone. For any rigid device, $\mathbf W_{\mathrm{dyn}}(\mathbf P)$ computes **once at boot and caches permanently**, adding zero online coordinate compute (unlike blind ad-hoc arrays where TAC/VarArray remains required).
- **Spatial-Magnifier (Meta Reality Labs & KAIST, 2026, `arXiv:2605.04749`)**: Uses a STFT-domain GAN trained with spatial audio representation learning (SARL) to synthesize virtual microphones expanding compact wearable apertures, trading wider virtual aperture against potential generative hallucination risk for downstream ASR.
- **FlexIO and UniArray (Masuyama et al., ICASSP 2026, `arXiv:2510.21485`; UniArray, `arXiv:2503.05110`)**: Combine array-agnostic cross-channel communication layers with prompt-based output routing so a single weight set supports both variable microphone inputs ($1$–$5+$ channels) and variable target speaker outputs ($1$–$3+$ speakers), though asynchronous multi-device arrays still require upstream SRO/STO synchronization.

![Figure 298: AmbiDrop geometry-agnostic multichannel generalization architecture](../figures_en/fig298_paper_ambidrop.png)

> **How to read Figure 298**: (a) Training with spherical-harmonic channel dropout pairs with arbitrary-array ASM encoding at inference. (b) Six training layouts versus six unseen test geometries demonstrate zero-retraining hardware transfer. Source: Tatarjitzky & Rafaely (2025), `arXiv:2509.14855`, Figs. 1–3, CC BY 4.0.

**Critical Engineering Red Line: The RealMAN Sim-to-Real Reversal.** All-neural spatial filters achieve startling simulated scores, yet carry a sharp deployment trap. On the real-recorded **RealMAN 32-mic dataset (`arXiv:2406.19959`, Table 4)**, a SpatialNet trained purely on synthetic RIRs **degraded Mandarin ASR Character Error Rate (CER) from `19.9%` (unprocessed) to `26.5%`** (with SI-SDR `-2.6 dB`) because sub-millimeter capsule tolerances and housing diffraction violated its simulated training manifold. Retraining the identical model on real RealMAN recordings immediately dropped CER to **`16.0%`** (SI-SDR **`+6.1 dB`**, DNSMOS-OVR **`2.62`**). Always validate all-neural models on genuine device recordings—or pair them with linear mask-MVDR front ends when real training data is scarce.

<a name="sec-5-9-2"></a>

#### 5.9.2 Executable Baseline and Production Deployment Checks

Chapter 5's pure-NumPy reference code implements DSB, diffuse coherence, loaded MVDR / superdirectivity, LCMV, GSC, and Wiener post-filtering using uniform $y=\vec w^H\vec x$ and `(channel, freq, frame)` tensor order (transpose the first two axes when interfacing with Chapter 8's `(freq, channel, frame)` layout). Every solver uses linear solves rather than explicit matrix inversion and rejects singular or non-Hermitian inputs.

Before shipping analytical or neural spatial pipelines, verify four safeguards:

- **Empty-mask and ill-conditioning fallback**: Monitor condition number and $\mathrm{WNG}_{\mathrm{dB}}$ continuously, cross-fading click-free to previous weights or DSB during silence or double-talk shocks.
- **Third-party API formulas**: Check whether BAN includes the $1/\sqrt M$ factor, whether SDW-MWF hard-codes rank-$1$ trace shortcuts instead of full Eq. (5-13), and whether complex conjugation matches $y=\vec w^H\vec x$.
- **Real-device Sim-to-Real gate**: Verify both speech quality (DNSMOS/PESQ) and downstream ASR WER/CER on real device hardware before promoting any all-neural filter over a mask-MVDR hybrid.
- **Enhancement vs. imaging**: Acoustic imaging tools like Acoular (Chapter 12) output spatial power maps rather than listenable speech waveforms.

![Figure 231: Differentiable physical WNG-MVDR and end-to-end causal neural spatial filtering dual-route workflow](../figures_en/fig231_diff_mvdr_and_neural_spatial_flow.png)

> **How to read Figure 231**: From shared dynamic RIR and real-recording data, Route A runs differentiable WNG-MVDR with Wirtinger adjoint gradients in `Complex64` for distortion-free ASR, while Route B streams causal `oSpatialNet-Mamba` with an explicit 32 ms $O(1)$ cache for strong suppression and moving-speaker tracking.

<a name="sec-5-10"></a>

### 5.10 Master Comparison, International Benchmarks, and Engineering Selection

The table below compares every major classical, hybrid, and all-neural beamforming family across objective, required priors, fidelity/latency, and dominant failure modes:

| Method Family | Criterion | Priors / Statistics | Fidelity & Latency | Primary Failure Modes |
|---|---|---|---|---|
| **DSB** | Aligned equal average | Steering vector | Zero convergence lag; WNG hits ceiling $M$ | Wide low-frequency beam, no nulls, aliasing |
| **MVDR / $O(M)$ WNG-MVDR** | Min noise s.t. $\vec w^H\vec a=1$ | Noise-only $\mathbf R_{nn}$, steering/RTF | Preserves reference phase; WNG floor guaranteed | Ill-conditioning, mismatch, target-leakage cancellation |
| **Superdirective / DMA** | Max diffuse DI | Geometry, $\mathbf\Gamma$ or delay ratio | Precomputed / sub-ms latency | Low-frequency WNG crash, $1/f^3$ MEMS noise, gasket leaks |
| **LCMV / BLCMV** | Multi-constraint min noise | $\mathbf R_{nn}$, $\mathbf C,\vec f$ | Exact nulls, flat tops, binaural cues | Constraints exhaust DoFs; model mismatch |
| **GSC (+ ABM/TJR)** | Unconstrained nullspace LMS | $\vec w_q$, blocking $\mathbf B$ | Low time-domain latency; equals LCMV | Target leakage into lower branch triggers self-cancellation |
| **SDW-MWF / R1-MWF** | Minimize $J_s+\mu J_n$ | $\mathbf R_{ss},\mathbf R_{nn}$, ref mic | Continuous $\mu$ trade-off; zero extra phase bias | Stat mismatch; excessive $\mu$ muffles voice |
| **Mask / Diff. WNG-MVDR** | DNN SCM + analytical solve | Trained masks + multi-mic STFT | CW/Souden keeps phase; lowest ASR distortion | Limited to $M-1$ nulls; per-channel mask RTF bias |
| **ADL-MVDR / EaBNet** | Learned weights + linear sum | Fixed $M$-mic training data | Causal `32 ms` (`RTF 0.59` CPU for EaBNet) | Fixed geometry; weak fast-moving speaker tracking |
| **FaSNet-TAC** | Time-domain filter-and-sum | Ad-hoc / multi-mic waveforms | Ultra-low `2–8 ms`; $M$ & permutation invariant | Uniform TAC average hurt by bad/far mics |
| **SpatialNet / oSpatialNet-Mamba** | Cross-band + Narrow-band SSM | Multi-mic STFT (`ST+LF`) | Causal `32 ms`, $O(1)$ cache; tracks motion | Sensitive to Sim-to-Real mismatch; fixed $M$ without TACT |

**Cross-Benchmark Empirical Ledger (CHiME-3/4, SMS-WSJ, Streaming Motion, and RealMAN).**

Because benchmarks differ in mic count, room acoustics, and metric definitions, compare models strictly within the same dataset and protocol:

| Benchmark & Protocol | Model | Causal / Compute | Primary Reported Metrics |
|---|---|---|---|
| **CHiME-3 6-Mic** (Ref Ch. 5; noisy SDR `7.5 dB`, WB-PESQ `1.27`) | FT-JNF (2023) | Causal-ready / `1.2M–1.4M` | NB-PESQ `2.80` / WB-PESQ `2.23` / STOI `95.4%` / SDR `16.9 dB` |
| **CHiME-3 6-Mic** | McNet (2023) | Causal `1.9M` / `29.7 GFLOPs/s` | NB-PESQ `3.29` / WB-PESQ `2.67` / STOI `97.2%` / SDR `19.0 dB` |
| **CHiME-3 6-Mic** | MCMamba (2024) | Causal / Non-causal | Causal SDR **`19.8 dB`** (WB-PESQ `2.89`); Offline **`20.8 dB`** (`2.98`) |
| **CHiME-3 6-Mic** | MC-SEMamba-6 (2024) | Offline / `2.3M` | NB-PESQ **`3.50`** / WB-PESQ **`3.07`** / STOI **`98.5%`** / SDR **`21.9 dB`** |
| **CHiME-4 `et05_real` 6-Mic** | Mask-MVDR + WavLM ASR | Hybrid linear front end | ASR **WER `1.77%`** (linear phase fidelity benchmark) |
| **CHiME-4 `et05_real` 6-Mic** | MC TF-GridNet + ASR | Offline / `8M–14.7M` | ASR **WER `2.00%`** |
| **SMS-WSJ 6-Mic** (Separation + Dereverb) | MC TF-GridNet (1-stage / 2-stage) | Offline / `462 G MACs` (4 s) | SI-SDR `19.9 dB` (1-stage) / **`22.8 dB`**, PESQ `3.89–4.08`, WER `6.76%` |
| **SMS-WSJ 6-Mic** | SpatialNet-large (2024) | Offline / `6.5M–7.3M` | SI-SDR **`25.1 dB`** / SDR **`27.1 dB`** / NB-PESQ **`4.17`** / WER **`6.70%`** |
| **Streaming Static vs. Moving** (`oSpatialNet` Table I) | EaBNet (2022) | Causal `2.4M` / `4.4 GFLOPs/s` | Static SDR `8.9 dB` → Moving SDR `7.2 dB` |
| **Streaming Static vs. Moving** | `oSpatialNet-MSA` (2024) | Causal $O(T^2)$ | Moving SDR `10.8 dB` (degrades under long stale history) |
| **Streaming Static vs. Moving** | **`oSpatialNet-Mamba` (2024)** | Causal `1.4M` / `18.4 GFLOPs/s` | Static SDR **`15.2 dB`** (SI-SDR `13.7`) → Moving SDR **`12.2 dB`** (`10.7`) |
| **RealMAN 32-Mic Real** (`2406.19959` Table 4) | Unprocessed Mic 1 | Real device baseline | Mandarin ASR CER `19.9%` |
| **RealMAN 32-Mic Real** | SpatialNet (Sim-trained) | Real-array mismatch test | CER **`26.5%`** (worse than raw!), SI-SDR `-2.6 dB` |
| **RealMAN 32-Mic Real** | SpatialNet (RealMAN-trained) | Matched real training | CER **`16.0%`**, SI-SDR **`+6.1 dB`**, DNSMOS-OVR **`2.62`** |

Relative to reference Mic $\vec e_r$, linear beamformer **Noise Reduction** is defined as

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-32}$$

Always report true target gain and output SINR alongside $\mathrm{NR}_{\mathrm{ref}}$ so uniform gain attenuation cannot masquerade as noise reduction.

#### Matched-Input Benchmark: Nulls, WNG, and Target Loss

On a $4$-mic ULA ($x=[0,4,8,12]\ \mathrm{cm}$, $f=2\ \mathrm{kHz}$), steer nominally to $0^\circ$ while the **true target sits off at $10^\circ$** (power $1$) alongside a $40^\circ$ interferer (power $10$) and unit white noise (input SINR $-10.41\ \mathrm{dB}$). All four beamformers share exact $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I_4$ and are scored identically by Eq. (5-33):

$$P_s=|\vec w^H\vec a_{10}|^2,\qquad
P_{in}=10|\vec w^H\vec a_{40}|^2+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).\tag{5-33}$$

| Method | True $10^\circ$ Target Gain | $40^\circ$ Interferer Magnitude | Nominal WNG | Output SINR |
|---|---:|---:|---:|---:|
| DSB | $-0.35\ \mathrm{dB}$ | $0.524$ | $+6.02\ \mathrm{dB}$ | $-5.12\ \mathrm{dB}$ |
| MVDR | $-1.90\ \mathrm{dB}$ | $0.018$ | $+4.70\ \mathrm{dB}$ | **$+2.76\ \mathrm{dB}$** |
| Loaded MVDR ($\alpha_{\mathrm{dl}}=1$) | $-1.46\ \mathrm{dB}$ | $0.153$ | $+5.27\ \mathrm{dB}$ | $+1.28\ \mathrm{dB}$ |
| LCMV ($40^\circ$ hard null) | $-1.96\ \mathrm{dB}$ | $0$ | $+4.63\ \mathrm{dB}$ | $+2.66\ \mathrm{dB}$ |

Four rows summarize the analytical trade-off. MVDR boosts SINR by over $13\ \mathrm{dB}$, yet its narrower mainlobe attenuates the $10^\circ$-offset target by $1.90\ \mathrm{dB}$. LCMV's hard null spends extra white-noise margin, scoring slightly below MVDR in SINR. Diagonal loading recovers higher WNG and gentler target loss at the cost of a shallower interferer null.

<a name="sec-5-10-1"></a>

#### 5.10.1 Further Reading and System Selection Guidance

For a classic system-level foundation on far-field array geometry and ASR co-design, read Kumatani, McDonough, and Raj (*IEEE SPM*, 2012, [DOI](https://doi.org/10.1109/MSP.2012.2205285)). Their room-playback TIMIT tests ($T_{60}\approx 525\ \mathrm{ms}$) show that a compact $8.4\ \mathrm{cm}$ $32$-mic rigid sphere holds ASR WER steady at $10.2\%$ ($28^\circ$) and $9.7\%$ ($68^\circ$), whereas a $1.26\ \mathrm{m}$ $64$-mic linear array reaches $9.3\%$ at $28^\circ$ but degrades to $12.8\%$ near endfire ($68^\circ$) from aperture foreshortening. Combining that classical lesson with the 2024–2026 neural evidence yields one practical engineering rule:

- **ASR-critical or cross-device products without real multi-mic training data**: Deploy **causal neural masks + Souden/WNG-MVDR** (preserving linear distortionless guarantees and low WER).
- **Fixed-geometry consumer devices with real recordings and moderate NPU budgets**: Deploy **`oSpatialNet-Mamba` or causal MCMamba** for moving-talker streaming suppression at `32 ms` latency.
- **Hearing aids and ultra-low-latency wearables (`< 8 ms`)**: Pair **first-order DMA / WNG-capped superdirectivity / BLCMV** or **causal FaSNet-TAC**, adding AmbiDrop or Geo-DConv + TACT when spanning multiple form factors.

> **Chapter Summary and Cross-Chapter Handoff**: DSB sets the white-noise gain ceiling $M$. MVDR whitens interference via $\mathbf R_{nn}^{-1}$ to carve deep nulls while $O(M)$ WNG-constrained bisection shields against MPDR self-cancellation. Superdirective arrays and DMAs specialize MVDR to diffuse noise under strict WNG and airtightness limits. LCMV, BLCMV, SDW-MWF, Frost, and GSC cover multi-constraint control, binaural preservation, distortion trade-offs, and unconstrained online cancellation, while SPP post-filtering, differentiable WNG-MVDR, and streaming spectro-spatial Mamba networks extend physical arrays into complex nonstationary scenes. Carrying this spatial-filtering foundation forward, [Chapter 6 (Acoustic Echo Cancellation)](06_aec.md) confronts the loudest near-end interferer of all: echo from the device's own loudspeaker.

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

> 📄 Page Info: 15 numbered figures + 5 real-audio clinic spectrograms | [Back to Overview](00_overview.md)
