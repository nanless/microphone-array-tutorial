🌐 [简体中文](../chapters/05_beamforming.md) ｜ **English**

> Chapter 5 · [Overview](00_overview.md) | Previous: [Chapter 4](04_doa-estimation.md) | Next: [Chapter 6](06_aec.md)

---

## 5. Beamforming

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§5.1` → `§5.2` → `§5.3` (core superdirectivity) → `§5.4` → `§5.5` (LCMV & SDW-MWF split) → `§5.6` → `§5.7` → `§5.9` → `§5.10` | Master DSB, superdirective, and MVDR/MPDR core, diagonal loading and mismatch guards, GSC architecture, single-channel post-filtering, and neural mask-guided beamforming selection |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§5.3.1` (higher-order DMA equalization roll-off), `§5.5.2` (time-domain Frost), `§5.8` (3D spherical-harmonics & rigid-sphere scattering), `§5.9` (GEV/BAN generalized eigenvalues) | Deep-dive into compact differential white-noise limits, time-domain projected updates, 3D spherical harmonics, and blind analytic normalization (BAN) |

<a name="sec-5-1"></a>

### 5.1 Unified Problem Formulation

Start with a visual picture: think of a microphone array as a steerable **acoustic flashlight**. The same spoken phrase arrives at different microphones at slightly different instants. Compensating those delays before summing concentrates target speech into a bright **mainlobe**, while off-axis reflections and ambient noise stay unaligned and fall into weaker **sidelobes**. Adaptive beamformers go one step further, carving a dark **null** directly toward a loud competing talker.

In the Short-Time Fourier Transform (STFT) domain, stack the $M$ complex microphone spectra at frame $\ell$ and frequency bin $k$ into a column vector $\vec x(k,\ell)\in\mathbb C^{M\times1}$, and let $\vec w(k,\ell)\in\mathbb C^{M\times1}$ be the complex spatial filter weight vector of equal length. Denoting Hermitian conjugate transpose by superscript $H$ (for complex inner products and Cauchy–Schwarz, see [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)), the scalar complex beamformer output at $(k,\ell)$ is

$$y(k,\ell) = \vec{w}^H(k,\ell)\,\vec{x}(k,\ell).\tag{5-1}$$

This chapter follows Chapter 2's geometry and phase conventions: on a Uniform Linear Array (ULA), Microphone 1 sits at the left origin $x_1=0$ and subsequent sensors sit along $+x$ at spacing $d$; azimuth $\theta$ is measured clockwise from broadside $+y$ toward $+x$, so positive-angle sources lie on the $+x$ side and unit direction vector $\vec u$ points from the array toward the source.

With arrival-time difference $\tau_{ij}=t_i-t_j$, a positive-angle far-field plane wave reaches right-hand elements earlier ($\tau_{21}=-d\sin\theta/c$). Referenced to Microphone 1, the $m$-th component ($m=1,\ldots,M$) of the free-field steering vector is

$$a_m(f,\theta)=e^{+\mathrm{j}2\pi f(m-1)d\sin\theta/c}.\tag{5-2}$$

Single-bin derivations below suppress $(k,\ell)$ or $f$. Because Eq. (5-1) fixes the conjugate inner product $y=\vec w^H\vec x$, the complex coefficient actually multiplying channel observation $x_m$ is $w_m^*$: for equal-weight delay-and-sum $\vec w=\vec a/M$, $w_m^*=a_m^*/M$ exactly cancels the phase advance of $a_m$. Every sign and conjugation rule in this chapter strictly obeys this convention.

Writing the complex multiplier in polar form as $w_m^*=|w_m|e^{-\mathrm j\angle w_m}$ turns every complex product in Eq. (5-1) into a concrete acoustic operation: magnitude $|w_m|$ adjusts the volume of microphone $m$, phase $-\angle w_m$ shifts that channel's waveform forward or backward in phase, and the $M$ scaled, phase-shifted signals are then summed. Along the look direction, waves align crest-to-crest and add constructively; along an interference direction, shifting two channels $180^\circ$ out of phase collides crests with troughs to cancel them. Throughout the rest of this chapter, read any complex weight vector $\vec w$ through this physical lens: adjust volume by $|w_m|$, shift phase by $-\angle w_m$, and sum.

The first half (§§5.2–5.5) develops constrained minimum-variance beamforming: Delay-and-Sum (DSB), Superdirective, and Minimum Variance Distortionless Response (MVDR) build a unified core, which §5.5 extends to multi-constraint LCMV before connecting to Speech Distortion Weighted Multichannel Wiener Filtering (SDW-MWF, §5.5.1) and time-domain Frost updates (§5.5.2).

The second half (§§5.6–5.9) covers the Generalized Sidelobe Canceler (GSC), post-filtering, spherical-harmonics 3D beamforming, and neural mask-guided architectures including Generalized Eigenvalue (GEV) beamforming.

On a first pass, open the zero-install [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally) to drag steering angle, spacing, and diagonal loading—or click the *Spatial Aliasing Alert* and *Superdirective + Loading* presets—while listening live. Next, work through the two-microphone calculation in [§5.2](#sec-5-2), then check Worked Example 5-2, Figure 16, and the real dual-talker clinic in [§5.4](#sec-5-4). When hard nulls at specified angles are needed, continue to [§5.5](#sec-5-5).

| Acronym | Full Term | Role in This Chapter |
|---|---|---|
| SCM | Spatial Covariance Matrix | Describes per-channel powers and inter-channel spatial correlations |
| RTF | Relative Transfer Function | Ratio of target acoustic transfer functions across microphones relative to a reference microphone |
| MPDR / MVDR | Minimum Power / Minimum Variance Distortionless Response | Distortionless beamformers built from total covariance $\mathbf R_{xx}$ vs. noise-only covariance $\mathbf R_{nn}$ |
| VAD / SPP | Voice Activity Detection / Speech Presence Probability | Frame-level speech decision / per-time-frequency soft speech presence probability |
| INR | Interference-to-Noise Ratio | Power ratio of directional interference to single-mic uncorrelated white noise |
| LMS / NLMS / RLS | Least Mean Squares / Normalized LMS / Recursive Least Squares | Unconstrained adaptive recursive filter update algorithms |
| ABM | Adaptive Blocking Matrix | Target-blocking matrix adapted online to track observed statistics |

> **Scope & Reproduction Note**: Listening examples in the main text feature real multichannel room recordings (15-mic LOCATA) and a 4-mic real Mandarin male/female voice clinic (§5.4), while mathematical verification exercises retain controlled synthetic audio (see the [15-Minute Quick-Start](00a_quickstart.md)); pure-NumPy solvers live in `codes/chapters/ch05/` and third-party library notes in the [Spatial Processing & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

Practical acoustic backgrounds are decomposed into three canonical spatial correlation models:

- **Spatially white noise**: models microphone or preamplifier self-noise when channels have equal noise power and are uncorrelated, giving $\mathbf R_{vv}=\phi_v\mathbf I$. If self-noise is the only unwanted component, the total interference-plus-noise covariance is $\mathbf R_{nn}=\mathbf R_{vv}$. White Noise Gain (WNG) quantifies the beamformer's sensitivity to that noise. Wind produces pressure fluctuations that may remain correlated between nearby microphones, depending on spacing and frequency. See the example in [Chapter 14 §14.8](14_spatial-wearable-arrays.md#sec-14-8).
- **Isotropic diffuse noise**: represents late room reverberation or ambient background mixed uniformly across directions via repeated wall reflections, $\mathbf R_{\mathrm{diff}}=\phi_d\mathbf\Gamma$. As proved by spherical integration in [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4) Eq. (0-44), the normalized 3D spherically isotropic spatial coherence matrix has entries $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)$ with $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$. At low frequencies and small spacings $[\mathbf\Gamma]_{ij}\to 1$ (highly in-phase across sensors, enabling compact differential arrays); at half-wavelength multiples $[\mathbf\Gamma]_{ij}=0$; and at high frequencies or wide spacings $\mathbf\Gamma\to\mathbf I$. For a 2D cylindrical diffuse field confined to the horizontal plane, the coherence becomes $J_0(2\pi fd_{ij}/c)$ ([Habets and Gannot, *JASA*, 2008](https://israelcohen.com/wp-content/uploads/2018/05/JASA_Nov2008.pdf)).
- **Directional point interference**: represents a competing talker or another localized source. A single point interferer contributes a rank-$1$ term $\phi_i\vec a(\theta_i)\vec a^H(\theta_i)$: for a two-microphone pair with inter-sensor phase difference $\psi_i=2\pi f d\sin\theta_i/c$, this outer product expands explicitly to $\phi_i\begin{bmatrix}1&e^{-\mathrm j\psi_i}\\e^{+\mathrm j\psi_i}&1\end{bmatrix}$. Its second row is simply the first row times the constant $e^{+\mathrm j\psi_i}$ (rank $1$), reflecting a locked phase relation across sensors that can be wiped out completely by phase-rotating and subtracting the second channel; by contrast, spatially white noise $\phi_v\mathbf I_2=\begin{bmatrix}\phi_v&0\\0&\phi_v\end{bmatrix}$ has all zero off-diagonals (full rank $2$), so independent channel fluctuations cannot be canceled by any linear combination. At a finite interference-to-noise ratio, MVDR may leave a small response at the interference direction, as [Exercise E05-02](#e05-02) shows.

Following [Chapter 2 §§2.6.3–2.6.4](02_basics-signal-model.md#sec-2-6-3), the White Noise Gain (WNG) and diffuse-field Directivity Factor $Q$ (and Directivity Index, DI) of any weight $\vec w$ for desired steering vector $\vec a$ are

$$\begin{aligned}
G_{\mathrm{WNG}}&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\vec{w}},\qquad
\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}G_{\mathrm{WNG}},\\
Q&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\mathbf{\Gamma}\vec{w}},\qquad
\mathrm{DI}=10\log_{10}Q.
\end{aligned}\tag{5-3}$$

Why does diffuse-field output power equal the quadratic form $\vec w^H\mathbf\Gamma\vec w$? For a unit plane wave arriving from solid angle $\Omega$, the beamformer response is $B(\Omega)=\vec w^H\vec a(\Omega)$. Averaging $|B(\Omega)|^2=\vec w^H\vec a(\Omega)\vec a^H(\Omega)\vec w$ uniformly over the sphere $4\pi$ pulls the direction-independent weight $\vec w$ outside the integral:

$$\begin{aligned}
&\frac{1}{4\pi}\int_{4\pi}|B(\Omega)|^2\,\mathrm{d}\Omega\\
&\qquad=\vec w^H\!\left[\frac{1}{4\pi}\int_{4\pi}\vec a(\Omega)\vec a^H(\Omega)\,\mathrm{d}\Omega\right]\!\vec w\\
&\qquad=\vec w^H\mathbf\Gamma\vec w,
\end{aligned}$$

whose bracketed $(i,j)$ entry is precisely $\frac{1}{4\pi}\int_{4\pi}e^{\mathrm j\kappa\vec u(\Omega)^\top(\vec r_i-\vec r_j)}\,\mathrm{d}\Omega=\operatorname{sinc}(2fd_{ij}/c)=[\mathbf\Gamma]_{ij}$ ([Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4) Eq. (0-44)), where $\kappa=2\pi f/c=2\pi/\lambda$ is the acoustic wavenumber, $\vec r_i,\vec r_j\in\mathbb R^3$ are the 3D positions of microphones $i$ and $j$, and $d_{ij}=\|\vec r_i-\vec r_j\|_2$ is their spacing.

**Term-by-term reading (Eq. 5-3)**:

- **Numerator $|\vec w^H\vec a|^2$**: dimensionless power gain along the desired look direction, fixed identically at $1$ under the distortionless constraint $\vec w^H\vec a=1$;
- **Denominators $\vec w^H\vec w=\|\vec w\|_2^2$ and $\vec w^H\mathbf\Gamma\vec w$**: normalized output powers for spatially white noise and 3D isotropic diffuse noise, respectively. Their ratios $G_{\mathrm{WNG}}$ and $Q$ are dimensionless SNR improvement factors; under $\vec w^H\vec a=1$, $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$ shows directly that larger weights amplify sensor self-noise and channel mismatch more severely.

**A quick numerical picture of WNG**: take a broadside $2$-mic pair with target $\vec a=[1,1]^\top$ and unit-variance independent self-noise per channel. Equal averaging $\vec w=[0.5,0.5]^\top$ keeps unit target gain while halving white noise to $0.5^2+0.5^2=0.5$ ($\mathrm{WNG}_{\mathrm{dB}}=+3.01\ \mathrm{dB}$).

By contrast, aggressive cancellation weights $\vec w=[+5,-4]^\top$ still preserve broadside speech ($5-4=1$), yet independent self-noise powers add in quadrature to $5^2+(-4)^2=41$. Output self-noise jumps $+16.13\ \mathrm{dB}$ above a single mic ($\mathrm{WNG}_{\mathrm{dB}}=-16.13\ \mathrm{dB}$), an **$82\times$** ($19.14\ \mathrm{dB}$) penalty relative to DSB.

#### Time-Domain Filtering and Frequency-Domain Weights

Core derivations in this chapter live in the narrowband frequency domain. For broadband speech, systems either apply per-bin STFT weights with overlap-add ([§2.5](02_basics-signal-model.md#sec-2-5)) or pass each channel through a multi-tap time-domain FIR filter before summing—a **filter-and-sum** architecture (exemplified by [Frost, *Proc. IEEE*, 1972](https://doi.org/10.1109/PROC.1972.8817) in §5.5.2).

Mapping per-bin complex weights back to a realizable causal time-domain system obeys three physical constraints: (i) real impulse responses require conjugate symmetry between positive and negative frequencies; (ii) finite-DFT pointwise multiplication must avoid circular-convolution wrap-around (see [Chapter 2 E02-14](02_basics-signal-model.md#e02-14)); and (iii) compensating propagation lag requires a uniform **causal modeling reference delay** ([Grimm et al., *EURASIP JASP*, 2016, §5.1](https://doi.org/10.1186/s13634-016-0375-6)).

For example, at $f_s=16\ \mathrm{kHz}$ with $x_1[n]=s[n]$ and $x_2[n]=s[n-8]$, reserving an $8$-sample ($0.5\ \mathrm{ms}$) reference delay enables causal output $y[n]=(x_1[n-8]+x_2[n])/2=s[n-8]$. In discrete frequency this multiplies by linear phase $e^{-\mathrm{j}8\Omega_{\mathrm{d}}}$ ($\Omega_{\mathrm{d}}=2\pi f/f_s$), leaving steady-state magnitude unchanged while shifting the waveform, so waveform MSE evaluations should declare whether this fixed latency has been removed.

Furthermore, oblique incidence generally produces fractional sample delays, so broadband time-domain pre-alignment relies on **fractional-delay FIR filters** (such as windowed $\operatorname{sinc}$ or Farrow polynomial interpolators) to avoid high-frequency cancellation from integer rounding or two-point linear interpolation (see [Chapter 2 E02-20](02_basics-signal-model.md#e02-20)). One may also synthesize **frequency-invariant (constant-beamwidth)** filterbanks across subbands (§5.4.2) to prevent off-axis spectral coloration.

<a name="sec-5-2"></a>

### 5.2 Delay-and-Sum Beamformer (DSB): Aligning Everyone Before Singing in Unison

Delay-and-Sum requires no online noise statistics; it aligns channel phases to desired steering vector $\vec a(\theta_0)$ and averages equally:

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

In [Chapter 4, E04-07](04_doa-estimation.md#e04-07), the SRP-PHAT peak from the four-channel WAV supplies $\theta_0$. The exercise aligns the channels in time to Mic 1 before summing, and $a_m^*$ applies the corresponding phase correction here. Work through the results for the estimated and reversed angles before reading the beam patterns below.

For unit-modulus steering ($|a_m|=1$), Eq. (5-4) satisfies $\vec w_{\mathrm{DSB}}^H\vec a(\theta_0)=1$; under near-field amplitude decay or unequal sensor gains ($|a_m|\ne 1$), the unit-distortionless spatial matched filter generalizes to $\vec a/\|\vec a\|_2^2$.

#### Dual-Microphone Delay-and-Sum Hand Calculation

Take two omnidirectional microphones spaced by $d=4\ \mathrm{cm}$ at $f=1\ \mathrm{kHz}$, $\theta_0=30^\circ$, and $c=343\ \mathrm{m/s}$:

1. Geometric delay $\Delta\tau=d\sin 30^\circ/c=0.02/343\approx 58.3\ \mu\mathrm{s}$, propagation phase shift $\Delta\phi=2\pi f\Delta\tau\approx 0.366\ \mathrm{rad}$ ($21.0^\circ$);
2. Mic 2 arrives first, $\tau_{21}=-58.3\ \mu\mathrm{s}$, giving steering vector $\vec a=[1,\,e^{+\mathrm{j}0.366}]^\top$ and DSB weights $\vec w_{\mathrm{DSB}}=\vec a/2$, verifying $\vec w_{\mathrm{DSB}}^H\vec a=1$;
3. In $y=\vec w^H\vec x$, Mic 2 is multiplied by $w_2^*=0.5e^{-\mathrm{j}0.366}$ (delaying it by $58.3\ \mu\mathrm{s}$) for in-phase addition; under i.i.d. equal-variance white noise, target power stays $1$ while noise power halves to $0.5^2+0.5^2=0.5$, lifting output SNR by $10\log_{10}2\approx 3.01\ \mathrm{dB}$;
4. **Why does an off-axis sound get quieter?** Suppose another $1\ \mathrm{kHz}$ wave arrives from opposite endfire $\theta=-90^\circ$ (wavelength $\lambda=c/f=0.343\ \mathrm{m}$): it reaches Mic 1 first and Mic 2 later with propagation phase $2\pi d\sin(-90^\circ)/\lambda\approx -0.733\ \mathrm{rad}$ ($-42.0^\circ$). Adding Mic 2's fixed weight shift $-0.366\ \mathrm{rad}$ opens the residual angle between the two length-$0.5$ phasors to $-1.099\ \mathrm{rad}$ ($-63.0^\circ$), shrinking their resultant length to $|0.5+0.5e^{-\mathrm j 1.099}|=\cos(1.099/2)\approx 0.853$ ($-1.38\ \mathrm{dB}$). Attenuation is modest only because $d=4\ \mathrm{cm}$ is far below half a wavelength ($17.15\ \mathrm{cm}$); widening spacing to $d=\lambda/2$ with broadside steering $0^\circ$ ($\vec w=[0.5,0.5]^\top$) makes an endfire $+90^\circ$ interferer arrive exactly $180^\circ$ out of phase ($\vec a=[1,-1]^\top$), canceling identically to zero.

#### Array Factor, Sidelobes, and the White-Noise Gain Ceiling

With wavelength $\lambda=c/f$ and residual adjacent-element phase difference $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$, the finite geometric series in [Chapter 2 §§2.6.1–2.6.5](02_basics-signal-model.md#sec-2-6-1) gives the unit-response DSB ULA beampattern:

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

Key engineering properties of Eq. (5-5) (full derivations and geometric proofs in [Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6)):

- **Mainlobe and grating lobes**: the first null sits at $\psi=2\pi/M$, giving large-array broadside half-power beamwidth $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$; whenever $d>\lambda/2$ admits $\psi=2\pi l$ ($l\ne 0$) inside the visible region, unit-magnitude spatial-aliasing grating lobes appear. For small spacings and tiny arrays, solve $|B_{\mathrm{DSB}}(\psi)|^2=1/2$ directly: e.g., a broadside $2$-mic pair at $d=\lambda/8$ has minimum normalized power $\cos^2(\pi/8)\approx 0.854$ ($-0.69\ \mathrm{dB}$) over all $|\theta|\le 90^\circ$, with neither nulls nor $-3\ \mathrm{dB}$ points.
- **Finite-$M$ first sidelobe level and window tapering**: uniform weighting approaches $-13.26\ \mathrm{dB}$ first sidelobe only as $M\to\infty$; evaluating Eq. (5-5) directly gives first sidelobe peaks of $-9.54\ \mathrm{dB}$, $-11.30\ \mathrm{dB}$, $-12.80\ \mathrm{dB}$, and $-13.15\ \mathrm{dB}$ for $M=3,4,8,16$ ($M=2$ has no sidelobe peak). To suppress sidelobes, apply Hann or equiripple **Dolph–Chebyshev** tapering ([Dolph, *Proc. IRE*, 1946](https://doi.org/10.1109/JRPROC.1946.225956)), remembering when calling [SciPy `chebwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.chebwin.html) to divide its default peak-normalized coefficients by their sum $\sum w_m$ to maintain unit target gain.
- **Hard WNG ceiling $G_{\mathrm{WNG}}\le M$**: for unit-modulus steering ($\|\vec a\|_2^2=M$) and any distortionless linear weight $\vec w^H\vec a=1$, Cauchy–Schwarz gives $1=|\vec w^H\vec a|^2\le\|\vec w\|_2^2\|\vec a\|_2^2=M\|\vec w\|_2^2$; dividing by $M\|\vec w\|_2^2$ and inverting yields $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2\le M$, with equality if and only if $\vec w=\vec w_{\mathrm{DSB}}$ (see [Chapter 2 §2.6.4](02_basics-signal-model.md#sec-2-6-4)). Every attempt to carve nulls or narrow the low-frequency mainlobe necessarily surrenders part of $G_{\mathrm{WNG}}$.

The $3.01\ \mathrm{dB}$ gain above requires **uncorrelated channel noise**. Listen in order to these four $16\ \mathrm{kHz}$, $2\ \mathrm{s}$, common-gain synthetic clips (aligned target, per-channel noise standard deviation $0.07$; lower playback volume first):

- [Aligned Target Reference](../codes/chapters/ch05/audio/correlation_reference.wav) | [Single-Mic Noisy Observation](../codes/chapters/ch05/audio/correlation_single.wav) | [2-Mic Average, Independent Noise ($3.01\ \mathrm{dB}$ Reduction)](../codes/chapters/ch05/audio/correlation_independent.wav) | [2-Mic Average, Identical Noise ($0\ \mathrm{dB}$ Gain)](../codes/chapters/ch05/audio/correlation_common.wav)

In summary, DSB attains the maximum possible WNG under accurate steering and spatially white noise with zero ill-conditioning risk and minimal compute, making it the universal fallback baseline. However, it becomes nearly omnidirectional at low frequencies where aperture is much smaller than wavelength, and cannot steer nulls at unknown strong interferers.

<a name="sec-5-3"></a>

### 5.3 Superdirective Beamforming: The WNG–DI Trade-Off

Because low-frequency diffuse noise is highly correlated across closely spaced microphones ($[\mathbf\Gamma]_{ij}\to 1$), minimizing spherical diffuse-field output noise power $\vec w^H\mathbf\Gamma\vec w$ subject to $\vec w^H\vec a=1$ directly maximizes Directivity Factor $Q$ (and DI). This is **Superdirective beamforming**—its closed form is derived in full generality for any $\mathbf R_{nn}$ in §5.4; here we specialize to $\mathbf R_{nn}=\mathbf\Gamma$ to inspect its physical trade-off:

$$\begin{aligned}
\min_{\vec w}\;&\vec w^H\mathbf\Gamma\vec w,\qquad
\text{s.t.}\;\vec w^H\vec a=1,\\
\vec w_{\mathrm{SD}}&=(\vec a^H\mathbf\Gamma^{-1}\vec a)^{-1}
\mathbf\Gamma^{-1}\vec a.
\end{aligned}\tag{5-6}$$

The physical intuition behind Eq. (5-6) fits in three sentences: at low frequencies where wavelength far exceeds sensor spacing, diffuse noise arrives nearly in phase at adjacent microphones; superdirective weights subtract channels with large, nearly opposite coefficients to wipe out that common-mode diffuse noise while exploiting the tiny endfire travel-time difference to rebuild unit target gain; yet independent sensor self-noise cannot cancel across channels, so those large opposing weights amplify electronic white noise quadratically.

As $f\to 0$ or spacing vanishes, $\mathbf\Gamma\to\vec 1\vec 1^\top$ degenerates into a rank-$1$ singular matrix. In the small-spacing limit $d/\lambda\to 0$, **Uzkov's theorem (1946)** proves that an $M$-element isotropic ULA steered to **endfire** ($\theta_0=\pm 90^\circ$) in a 3D spherical diffuse field approaches maximum directivity factor $Q_{\max}=M^2$, or $\mathrm{DI}_{\max}=20\log_{10}M\ \mathrm{dB}$ (for instance, $Q_{\max}=4\leftrightarrow 6.02\ \mathrm{dB}$ for a 2-mic hypercardioid).

**[★★★ Specialized]** Legendre orthogonality proof of Uzkov's bound: define the endfire axial angle $\varphi\in[0,\pi]$ measured from the steered endfire axis ($\varphi=0$ front endfire, $\varphi=\pi$ rear). As $d/\lambda\to 0$, finite differences along an $M$-element endfire ULA synthesize all degree-$\le(M-1)$ polynomials in $\cos\varphi$, expanding as $D(\varphi)=\sum_{l=0}^{M-1}c_l P_l(\cos\varphi)$ (spherical orthogonality in [Appendix C §§18.6.2–18.6.3](18_appendix-advanced-math.md#sec-18-6-2)).

Using $P_l(1)=1$ and $\frac{1}{2}\int_{-1}^1 P_l(u)P_p(u)\,\mathrm{d}u=\frac{1}{2l+1}\delta_{lp}$ (via $u=\cos\varphi$) expands the spherical average power into a diagonal sum, and Cauchy–Schwarz on $\sum c_l=\sum\bigl(\frac{c_l}{\sqrt{2l+1}}\bigr)\sqrt{2l+1}$ gives

$$\begin{aligned}
&\frac{1}{2}\int_0^\pi |D(\varphi)|^2\sin\varphi\,\mathrm{d}\varphi\\
&\quad=\sum_{l=0}^{M-1}\sum_{p=0}^{M-1}c_l c_p^*\\
&\qquad\times\frac{1}{2}\int_{-1}^1 P_l(u)P_p(u)\,\mathrm{d}u\\
&\quad=\sum_{l=0}^{M-1}\frac{|c_l|^2}{2l+1},\\
Q&=\frac{\left|\sum_{l=0}^{M-1}c_l\right|^2}{\sum_{l=0}^{M-1}\frac{|c_l|^2}{2l+1}}\\
&\le\sum_{l=0}^{M-1}(2l+1)=M^2.
\end{aligned}$$

Note that **broadside limits sit far below $M^2$** (a symmetric 2-mic broadside pair achieves only $Q=1$, see Worked Example 5-1 Step 2). Extracting extra low-frequency directivity requires aggressive out-of-phase subtraction between adjacent channels, causing weight norms to grow large and $G_{\mathrm{WNG}}$ to drop deeply negative—so practical designs apply diagonal loading or a WNG floor constraint.

#### Worked Example 5-1: Superdirective Weights and White-Noise Gain

**Inputs and convention**: A compact $2$-mic ULA at $d=0.05\lambda$, with 3D spherical diffuse coherence $\rho=\operatorname{sinc}(0.1)\approx 0.9836316$; intermediates kept in double precision, displayed to four decimals.

1. **Ill-conditioning of $\mathbf\Gamma$**: $\det\mathbf\Gamma=1-\rho^2\approx 0.0325$, eigenvalues $1.9836$ and $0.0164$ (condition number $\kappa_2\approx 121$), and $\mathbf\Gamma^{-1}\approx\begin{bmatrix}30.80&-30.29\\-30.29&30.80\end{bmatrix}$.
2. **Broadside degeneration ($\theta_0=0^\circ$)**: a broadside target arrives simultaneously at both sensors ($\vec a_0=[1,1]^\top$), sharing the exact in-phase signature of low-frequency diffuse noise; subtracting the two channels would cancel the target right along with the noise, leaving no way to extract extra directivity. Algebraically, $\vec a_0$ is already a symmetric eigenvector of $\mathbf\Gamma$, so $\vec w_{\mathrm{SD}}=[0.5,0.5]^\top=\vec w_{\mathrm{DSB}}$, giving $\mathrm{WNG}_{\mathrm{dB}}\approx +3.01\ \mathrm{dB}$ and $Q=2/(1+\rho)\approx 1.008$ ($\mathrm{DI}\approx +0.04\ \mathrm{dB}$).
3. **Endfire solution ($\theta_0=90^\circ$)**: $\psi=0.1\pi\approx 0.3142\ \mathrm{rad}$, $\vec a=[1,\,0.9511+0.3090\mathrm{j}]^\top$; computing the intermediate vector $\vec v=\mathbf\Gamma^{-1}\vec a\approx[1.9869-9.3616\mathrm j,\,-1.0033+9.5174\mathrm j]^\top$ and normalization denominator $Q=\vec a^H\vec v\approx 3.9737$ gives $\vec w_{\mathrm{SD}}=\vec v/Q\approx[0.5000-2.3559\mathrm{j},\,-0.2525+2.3951\mathrm{j}]^\top$ ($|w_1|=|w_2|\approx 2.41$).
4. **Large-number cancellation mechanism**: $w_1^*a_1\approx 0.5000+2.3559\mathrm{j}$ and $w_2^*a_2\approx 0.5000-2.3559\mathrm{j}$ rely on huge opposite imaginary parts canceling to yield unit response $1$.
5. **Evaluating $\mathrm{WNG}_{\mathrm{dB}}$ and $\mathrm{DI}$**: $\|\vec w_{\mathrm{SD}}\|_2^2\approx 11.60\implies\mathrm{WNG}_{\mathrm{dB}}\approx\mathbf{-10.6\ dB}$, buying $Q\approx 3.9737\implies\mathrm{DI}\approx +5.99\ \mathrm{dB}$ (hugging the $6.02\ \mathrm{dB}$ two-mic ceiling). By comparison, endfire DSB achieves $\mathrm{WNG}_{\mathrm{dB}}=+3.01\ \mathrm{dB}$ and $\vec w_{\mathrm{DSB}}^H\mathbf\Gamma\vec w_{\mathrm{DSB}}=(1+\rho\cos 0.1\pi)/2\approx 0.9677\implies Q\approx 1.033$, i.e., **$\mathrm{DI}\approx +0.14\ \mathrm{dB}$**.
6. **Gain-mismatch amplification**: a $+1\%$ amplitude error on Mic 2 ($\vec a_{\mathrm{mis}}=[1,1.01e^{+\mathrm{j}0.3142}]^\top$) shifts the superdirective output to $1.0050-0.0236\mathrm{j}$—a $2.41\%$ error, nearly $5\times$ DSB's $0.5\%$ deviation (tight bound in [E05-03](#e05-03)).
7. **Sweeping $d/\lambda$ at endfire ($90^\circ$)**:

| Element Spacing $d$ | $0.5\lambda$ | $0.1\lambda$ | $0.05\lambda$ | $0.02\lambda$ | $0.01\lambda$ |
|---|---|---|---|---|---|
| Per-Channel Weight Modulus $\lvert w_i\rvert$ | $0.50$ | $1.24$ | $2.41$ | $5.98$ | $11.94$ |
| $\mathrm{WNG}_{\mathrm{dB}}$ | $+3.0\ \mathrm{dB}$ | $-4.9\ \mathrm{dB}$ | $-10.6\ \mathrm{dB}$ | $-18.5\ \mathrm{dB}$ | $-24.6\ \mathrm{dB}$ |
| $\mathrm{DI}$ | $+3.0\ \mathrm{dB}$ | $+5.9\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ |

Below $d=0.05\lambda$, DI is already saturated at $6.02\ \mathrm{dB}$, while every halving of spacing (or octave drop in frequency) lowers $\mathrm{WNG}_{\mathrm{dB}}$ by another $\approx 6\ \mathrm{dB}$.

![Figure 15 WNG–DI trade-off](../figures_en/fig15_wng_di.png)

**How to read Figure 15**: The array is a $6$-mic UCA with $4\ \mathrm{cm}$ radius and adjacent chord, steered toward $+x$ ($\theta_0=90^\circ$, $c=343\ \mathrm{m/s}$). Across the logarithmic $100$–$8000\ \mathrm{Hz}$ axis, solid blue plots DSB while dashed red plots superdirective weights with $10^{-6}$ relative diagonal loading (scored against unloaded true $\mathbf\Gamma$). Diagonal loading simply adds a small positive multiple of $\mathbf I$ to lift near-zero eigenvalues of $\mathbf\Gamma$ (formally defined in §5.4 Eq. (5-10)):

- **Left panel `(a) Spatially white noise`**: DSB holds flat at $10\log_{10}6\approx 7.78\ \mathrm{dB}$, whereas the dashed red curve drops to $-43.72\ \mathrm{dB}$ at $100\ \mathrm{Hz}$. Near $300$–$400\ \mathrm{Hz}$ an inflection occurs as loading crosses higher-order small eigenvalues of $\mathbf\Gamma$; the curve then climbs across the $0\ \mathrm{dB}$ single-mic reference near **$2.37\ \mathrm{kHz}$ ($\approx 2.4\ \mathrm{kHz}$)** and merges with DSB above $4\ \mathrm{kHz}$.
- **Right panel `(b) 3D isotropic diffuse noise`**: DSB starts at just $0.02\ \mathrm{dB}$ at $100\ \mathrm{Hz}$, peaks around $8.20\ \mathrm{dB}$ near $4.27\ \mathrm{kHz}$, and dips from sidelobes; superdirective already reaches $8.62\ \mathrm{dB}$ at $100\ \mathrm{Hz}$, sustains a $>10.5\ \mathrm{dB}$ plateau across the $400$–$1500\ \mathrm{Hz}$ core speech band, and converges naturally to DSB at high frequencies.

Before deployment, run four routine checks on computed weights: (i) $\mathrm{WNG}_{\mathrm{dB}}$ margin; (ii) $2$-norm condition number $\kappa_2=\lambda_{\max}/\lambda_{\min}$ of the inverted matrix; (iii) high-SPL peak headroom and clipping rate; (iv) Monte Carlo random amplitude/phase mismatch sweeps based on component tolerances to bound gain ripple and null drift.

<a name="sec-5-3-1"></a>

#### 5.3.1 Differential Microphone Arrays: From First-Order Cardioid to Higher-Order Designs

Earbuds, smart glasses, and compact speakers frequently employ **Differential Microphone Arrays (DMAs)** that combine tightly spaced subtraction, internal delay, and frequency equalization to synthesize spatial-gradient patterns. Consider an endfire pair along the $x$ axis separated by $d$: front Mic 1 at $x=0$ and rear Mic 2 at $x=d$, with **front look direction along $-x$** (a front wave reaches Mic 1 first and Mic 2 later). Measuring axial angle $\varphi\in[0,\pi]$ from $-x$ ($\varphi=0$ front, $\varphi=180^\circ$ rear along $+x$), its relation to §5.1's broadside azimuth $\theta\in[-90^\circ,+90^\circ]$ is simply $\varphi=90^\circ+\theta$, so $\cos\varphi=-\sin\theta$ and the propagation delay at Mic 2 relative to Mic 1 is $\tau_p(\varphi)=(d/c)\cos\varphi=-d\sin\theta/c$, matching $\tau_{21}$'s sign convention identically.

**Time-domain wave-packet intuition (why a $44\ \mu\mathrm s$ delay blocks rear noise)**: On a typical earbud pair spaced by $d=1.5\ \mathrm{cm}$ ($c=343\ \mathrm{m/s}$), sound takes $T=d/c\approx 43.7\ \mu\mathrm s$ ($\approx 44\ \mu\mathrm s$) to cross between microphones. A first-order cardioid forms $y(t)=x_1(t)-x_2(t-T)$, delaying the rear mic by another $44\ \mu\mathrm s$ before subtracting:

- **Rear noise ($\varphi=180^\circ$)**: reaches the rear mic first and arrives at the front mic $44\ \mu\mathrm s$ later; adding the $44\ \mu\mathrm s$ internal delay aligns both packets identically so subtraction cancels them to zero.
- **Front speech ($\varphi=0^\circ$)**: reaches the front mic first, arrives at the rear mic $44\ \mu\mathrm s$ later, and gets delayed another $44\ \mu\mathrm s$—separating the two packets by $2T\approx 87.5\ \mu\mathrm s$ so their difference survives cleanly.

Generalizing to an adjustable internal delay ratio, set $y(t)=x_1(t)-g\,x_2(t-\tau)$ with gain $g=1$, internal delay $\tau=\alpha T$ ($T=d/c$, dimensionless delay ratio $\alpha\in[0,1]$), and acoustic wavenumber $\kappa=\omega/c=2\pi f/c=2\pi/\lambda$ ($\omega=2\pi f$).

For $\kappa d\ll 1$, write the small phase angle $x=\omega[\tau+\tau_p(\varphi)]=\kappa d(\alpha+\cos\varphi)$ and expand $e^{-\mathrm jx}=1-\mathrm jx+\mathcal O(x^2)$, which rearranges directly to $1-e^{-\mathrm jx}\approx +\mathrm jx$. Substituting and normalizing on-axis gain at $\varphi=0$ gives the closed-form first-order DMA frequency response, frequency-invariant low-frequency pattern, and spherical diffuse directivity factor ([Elko and Pong, *ICASSP*, 1997](https://doi.org/10.1109/ICASSP.1997.599609)):

$$\begin{aligned}
H(\omega,\varphi)&=1-g\,e^{-\mathrm{j}\omega[\tau+\tau_p(\varphi)]}\\
&\approx\mathrm{j}\kappa d(\alpha+\cos\varphi)\quad(g=1,\,\kappa d\ll 1),\\
D(\varphi)&=\frac{\alpha+\cos\varphi}{\alpha+1},\\
\varphi_{\mathrm{null}}&=\arccos(-\alpha),\\
Q(\alpha)&=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}\tag{5-7}$$

Here the directivity factor $Q(\alpha)$ follows by inverting the spherical average power integral (substituting $u=\cos\varphi,\ \mathrm{d}u=-\sin\varphi\,\mathrm{d}\varphi$):

$$\begin{aligned}
&\frac{1}{2}\int_0^\pi D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi\\
&\quad=\frac{1}{2(\alpha+1)^2}\int_{-1}^{1}(\alpha+u)^2\,\mathrm{d}u\\
&\quad=\frac{\alpha^2+1/3}{(\alpha+1)^2},\\
Q(\alpha)&=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}$$

Differentiating $Q(\alpha)$ gives numerator $2(\alpha+1)(1/3-\alpha)=0$, yielding the **hypercardioid** $\alpha=1/3$ that attains the two-mic Uzkov ceiling $Q_{\max}=4$. Maximizing instead the Front-to-Back power Ratio (FBR),

$$\begin{aligned}
\mathrm{FBR}
&=\frac{\int_0^{\pi/2}D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi}
{\int_{\pi/2}^\pi D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi}\\
&=\frac{\alpha^2+\alpha+1/3}{\alpha^2-\alpha+1/3},
\end{aligned}$$

applying the quotient rule sets its numerator $(2\alpha+1)(\alpha^2-\alpha+1/3)-(\alpha^2+\alpha+1/3)(2\alpha-1)=2(1/3-\alpha^2)=0$, yielding the **supercardioid** $\alpha=1/\sqrt 3$ with linear $\mathrm{FBR}=7+4\sqrt 3\approx 13.928$ ($11.44\ \mathrm{dB}$). The four canonical first-order patterns compare as follows:

| First-Order Pattern | Delay Ratio $\alpha$ | Null Axial Angle $\varphi_{\mathrm{null}}$ | Spherical Directivity $Q$ | Directivity Index $\mathrm{DI}$ | Primary Design Criterion |
|---|---:|---:|---:|---:|---|
| Dipole (Figure-8) | $0$ | $90.00^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | Pure pressure gradient, broadside null |
| Hypercardioid | $1/3$ | $109.47^\circ$ | **$4$** | **$6.02\ \mathrm{dB}$** | Maximizes 3D spherical diffuse $Q$ |
| Supercardioid | $1/\sqrt 3$ | $125.26^\circ$ | $2+\sqrt 3\approx 3.732$ | $5.72\ \mathrm{dB}$ | Maximizes Front-to-Back power Ratio (FBR) |
| Cardioid | $1$ | $180.00^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | Broad rear null (unidirectional pickup) |

![Figure 145: First- and second-order DMA polar patterns and low-frequency equalization white-noise penalty](../figures_en/fig145_dma_patterns_eq_cost.png)

**How to read Figure 145**: Panel `(a)` compares dipole, hypercardioid, supercardioid, cardioid, and second-order cardioid polar patterns; its legend rewrites $D(\varphi)$ as a convex mix of omnidirectional and dipole terms $D(\varphi)=\alpha_1+(1-\alpha_1)\cos\varphi$ with normalized omnidirectional weight $\alpha_1=\alpha/(1+\alpha)$, matching $\alpha=0,1/3,1/\sqrt 3,1$ ($\alpha_1=0,0.25,0.366,0.50$) and nulls at $90^\circ,109.47^\circ,125.26^\circ,180^\circ$. Panel `(b)` quantifies the $d=1.5\ \mathrm{cm}$ low-frequency penalty: flattening the first- and second-order slopes drops $200\ \mathrm{Hz}$ WNG to $-22.8\ \mathrm{dB}$ and $-47.4\ \mathrm{dB}$, far below the $-10\ \mathrm{dB}$ warning line and $+3.0\ \mathrm{dB}$ DSB baseline.

Four physical effects dominate real-world first-order DMA deployment:

1. **$+6\ \mathrm{dB/oct}$ high-pass slope, equalizer boost, and the $1/f^3$ MEMS self-noise budget**: under the conjugate inner product $y=w_1^*x_1+w_2^*x_2$ of Eq. (5-1), multiplying $x_2$ by $-e^{-\mathrm{j}\omega\tau}$ requires conjugated weight $w_2=(-e^{-\mathrm{j}\omega\tau})^*=-e^{+\mathrm{j}\omega\tau}$. Thus unequalized weights $\vec w_{\mathrm{raw}}=[1,\,-e^{+\mathrm{j}\omega\tau}]^\top$ have fixed squared norm $\|\vec w_{\mathrm{raw}}\|_2^2=2$, while on-axis gain $H(\omega,0)\approx\mathrm{j}\kappa d(1+\alpha)$ rises linearly with frequency ($+6.02\ \mathrm{dB/oct}$). Substituting into Eq. (5-3) gives the low-frequency white-noise gain

    $$\begin{aligned}
    G_{\mathrm{WNG}}&=\frac{|H(\omega,0)|^2}{2}\approx\frac{1}{2}(1+\alpha)^2(\kappa d)^2\\
    &=2\pi^2(1+\alpha)^2\left(\frac{d}{\lambda}\right)^2.
    \end{aligned}$$

    Flattening on-axis response to unity with a $1/(\mathrm{j}\omega)$ integrator therefore boosts uncorrelated self-noise power as $1/G_{\mathrm{WNG}}\propto 1/f^2$—a $4\times$ ($+6\ \mathrm{dB}$) jump per descending octave, requiring gain capping and high-pass roll-off near $100$–$150\ \mathrm{Hz}$. Crucially, **white-noise SNR already falls into a trough before equalization**: small-spacing subtraction cancels nearly in-phase low-frequency speech down to $\propto f$ while preserving uncorrelated sensor noise intact, and the equalizer simply lifts both the shrunken voice and the self-noise floor together by the same factor, making low-frequency hiss audible.

    Crucially, this interacts with the low-frequency $1/f$ MEMS flicker noise introduced in [Chapter 1 §1.1.5](01_problem-definition.md#sec-1-1-5): when $d\ll\lambda$, subtraction attenuates low-frequency speech $\propto f$, equalization boosts power $\propto 1/f^2$, and multiplying by a MEMS $1/f$ floor produces an output self-noise PSD climbing as **$1/f^3$**.

    In the quantitative budget of [Chapter 1 E01-11](01_problem-definition.md#e01-11), a MEMS sensor with a $1\ \mathrm{kHz}$ $1/f$ corner and half the high-frequency thermal floor wins by **$1.59\ \mathrm{dB}$** A-weighted on $50\ \mathrm{Hz}$–$8\ \mathrm{kHz}$ (and **$1.91\ \mathrm{dB}$** over the full $20\ \mathrm{Hz}$–$20\ \mathrm{kHz}$ band), yet degrades by **$\approx 5\ \mathrm{dB}$** ($+4.86\ \mathrm{dB}$ continuous asymptotic, $+5.02\ \mathrm{dB}$ discrete sum over $100$–$4000\ \mathrm{Hz}$) once paired into a $1\ \mathrm{cm}$ endfire differential array—a nearly $7\ \mathrm{dB}$ reversal. Compact-array sensor selection must therefore inspect unweighted low-frequency noise PSDs alongside the dynamic-range budgets of [Chapter 10](10_engineering-practice.md#sec-10-4).

2. **Proximity Effect and reverberant DI degradation**: the derivation above assumes far-field plane waves. When a talker's mouth sits close to an earbud or handheld mic ($r\sim 10$–$20\ \mathrm{cm}$, $\kappa r\lesssim 1$), the spherical-wave pressure gradient obeys

    $$\frac{\partial}{\partial r}\!\left(\frac{e^{-\mathrm{j}\kappa r}}{r}\right)
    =-\left(\mathrm{j}\kappa+\frac{1}{r}\right)\frac{e^{-\mathrm{j}\kappa r}}{r}.$$

    For an on-axis source at distance $r$ from front Mic 1 and $r+d$ from rear Mic 2, referencing pressure to front Mic 1 gives rear-to-front spherical-wave ratio $\frac{r}{r+d}e^{-\mathrm j\kappa d}=\frac{1}{1+d/r}e^{-\mathrm j\kappa d}$. Applying internal delay $\tau=\alpha d/c$ before subtracting and expanding to first order for $d\ll r$ and $\kappa d\ll 1$ ($\frac{1}{1+d/r}\approx 1-d/r$, $e^{-\mathrm j\kappa d(1+\alpha)}\approx 1-\mathrm j\kappa d(1+\alpha)$) yields:

    $$\begin{aligned}
    H_{\mathrm{near}}
    &=1-\frac{1}{1+d/r}e^{-\mathrm j\kappa d(1+\alpha)}\\
    &\approx 1-\!\left(1-\frac{d}{r}\right)\!\bigl(1-\mathrm j\kappa d(1+\alpha)\bigr)\\
    &\approx d\!\left[\mathrm j\kappa(1+\alpha)+\frac{1}{r}\right].
    \end{aligned}$$

    Because internal delay $\tau=\alpha d/c$ shifts only the rear channel's phase (producing $\mathrm j\kappa(1+\alpha)$) without altering spherical geometric spreading $1/(1+d/r)$, the real $1/r$ term does not carry $1+\alpha$. Comparing against far-field response $H_{\mathrm{far}}\approx\mathrm{j}\kappa d(1+\alpha)$ gives a magnitude boost ratio of about $\sqrt{1+1/[\kappa r(1+\alpha)]^2}$. At $f=100\ \mathrm{Hz}$ and $r=0.1\ \mathrm m$, this is $14.89\ \mathrm{dB}$ for a dipole ($\alpha=0$) and $9.27\ \mathrm{dB}$ for a cardioid ($\alpha=1$).

    The proximity effect offsets part of the $+6\ \mathrm{dB/oct}$ roll-off and makes bass response sensitive to mouth distance. In a reverberant room, strong early reflections arriving in the main lobe can also reduce effective DI below the free-field value.

3. **MEMS gasket leakage destroying the cardioid null (production pitfall)**: On a compact $d=1\ \mathrm{cm}$ earbud at $200\ \mathrm{Hz}$, true acoustic phase difference $\kappa d$ is only $2.10^\circ$. A microscopic silicone gasket leak acts as a high-pass acoustic vent and easily adds $3^\circ$–$15^\circ$ of parasitic phase shift—larger than the acoustic path itself. At $\delta\phi=+5^\circ$, the rear $180^\circ$ gain rises to $1.19\times$ ($+1.52\ \mathrm{dB}$) above the nominal unit front gain while the actual front response drops to $0.191$, making **the rear $15.90\ \mathrm{dB}$ louder than the front** and inverting the cardioid into a rear-facing pickup (exact derivation in [E05-16](#e05-16)). Mass-produced DMAs therefore require airtight seal screening and low-frequency phase pairing.

4. **Single-frequency check and higher-order trade-offs**: for $d=2\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, and cardioid $\alpha=1$ ($T\approx 58.31\ \mu\mathrm{s}$), raw on-axis response $H_f=H(\omega,0)=1-e^{-\mathrm j 2\kappa d}=2\mathrm j e^{-\mathrm j\kappa d}\sin(\kappa d)$ has exact magnitude $|H_f|=2|\sin(\kappa d)|$; at $500\ \mathrm{Hz}$ ($\kappa d\approx 0.1832\ \mathrm{rad}$), $|H_f|\approx 0.3643$, equalized $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(|H_f|^2/2)\approx -11.78\ \mathrm{dB}$, and $1\%$ gain mismatch fills the rear null to $-31.23\ \mathrm{dB}$ (normalized to nominal on-axis gain); at $\kappa d=\pi$ ($\approx 8.58\ \mathrm{kHz}$) on-axis comb cancellation sets the upper band edge.

    Cascading $N$-th-order differentials (e.g., second-order hypercardioid $Q_{\max}=9\leftrightarrow 9.54\ \mathrm{dB}$) shrinks unequalized low-frequency on-axis gain to $\mathcal O((\kappa d)^N)$, scaling equalized white-noise power as $(\lambda/d)^{2N}$ ($+6N\ \mathrm{dB/oct}$; see [Elko, 2004](https://doi.org/10.1007/1-4020-7769-6_2) and [Benesty and Chen, Springer, 2013](https://doi.org/10.1007/978-3-642-33753-6)). Practical compact arrays therefore split bands: first-order or DSB at very low frequencies, higher-order differential in midband, and conventional beamforming at high frequencies.

<a name="sec-5-4"></a>

### 5.4 Minimum Variance Distortionless Response (MVDR and MPDR)

DSB and superdirective arrays inspect geometry alone without knowing which direction in the room is currently noisy. The **Minimum Variance Distortionless Response (MVDR / Capon)** beamformer estimates the noise-plus-interference spatial covariance $\mathbf R_{nn}=\mathbb{E}[\vec n\vec n^H]$ directly from noise observations, giving the output noise power for any weight vector:

$$\mathbb{E}\!\left[|\vec w^H\vec n|^2\right]=\mathbb{E}\!\left[(\vec w^H\vec n)(\vec w^H\vec n)^H\right]=\vec w^H\mathbb{E}[\vec n\vec n^H]\vec w=\vec w^H\mathbf R_{nn}\vec w.$$

While holding unit response along the desired look direction ($\vec w^H\vec a(\theta_0)=1$), MVDR automatically suppresses every direction carrying actual interference power to minimize total output noise:

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-8}$$

**Complex-Vector Wirtinger Derivatives**

In real calculus, minimizing a quadratic $ax^2$ sets $2ax=0$. Over complex vectors, real-valued output power $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ depends on both $\vec w$ and $\vec w^*$, making it non-holomorphic so standard complex derivatives do not exist.

Wirtinger calculus ([Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1); geometric view in [Chapter 0 §0.4.2 Figure 120](00_math-foundations.md#sec-0-4-2)) treats $\vec w$ and $\vec w^*$ as formally independent variables: setting the conjugate gradient $\partial L/\partial\vec w^*=\tfrac{1}{2}(\nabla_{\vec w_{\mathrm R}}L+\mathrm j\nabla_{\vec w_{\mathrm I}}L)=\vec 0$ simultaneously sets both real and imaginary gradients to zero.

Two rules clear up the most common points of confusion:

- **Why write $2\operatorname{Re}[\lambda(1-\vec w^H\vec a)]=\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w)$?** A single complex term $\lambda(1-\vec w^H\vec a)$ is not real; adding its complex conjugate forces the Lagrangian $L(\vec w,\lambda)\in\mathbb R$ to stay real, encoding both $\operatorname{Re}(\vec w^H\vec a)=1$ and $\operatorname{Im}(\vec w^H\vec a)=0$ cleanly.
- **Why is there NO factor of $2$ in $\partial(\vec w^H\mathbf R_{nn}\vec w)/\partial\vec w^*=\mathbf R_{nn}\vec w$?** Because $\vec w$ is held constant when differentiating with respect to $\vec w^*$, the quadratic form is merely *linear* in $\vec w^*$; in real coordinates, the factor of $2$ from $\partial(w_{\mathrm R}^2+w_{\mathrm I}^2)/\partial w_{\mathrm R}=2w_{\mathrm R}$ cancels against the $\tfrac{1}{2}$ inside $\partial/\partial w^*$. Likewise, $\partial(\vec w^H\vec a)/\partial\vec w^*=\vec a$ while $\partial(\vec a^H\vec w)/\partial\vec w^*=\vec 0$.

**Lagrange-multiplier derivation**: Assume $\mathbf R_{nn}$ is Hermitian positive definite and $\vec a\ne\vec 0$, so $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$. Build the real Lagrangian $L(\vec w,\lambda)$, set $\partial L/\partial\vec w^*=\vec 0$, and enforce $\vec w^H\vec a=1$:

$$\begin{aligned}
L(\vec w,\lambda)
&=\vec w^H\mathbf R_{nn}\vec w+\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w),\\
\frac{\partial L}{\partial\vec w^*}
&=\mathbf R_{nn}\vec w-\lambda\vec a=\vec 0
\implies\vec w=\lambda\mathbf R_{nn}^{-1}\vec a,\\
1&=\vec w^H\vec a=\lambda^*(\vec a^H\mathbf R_{nn}^{-1}\vec a)=\lambda^* q
\implies\lambda=\frac{1}{q}.
\end{aligned}$$

When snapshot count $L<M$ causes singularity, avoid blindly substituting the Moore–Penrose pseudoinverse (see [Appendix A E16-05](16_appendix-symbols-math.md#e16-05)). Substituting $\lambda=1/q$ back yields the closed-form MVDR weights, with minimum residual noise power $P_{n,\min}=\vec w_{\mathrm{MVDR}}^H\mathbf R_{nn}\vec w_{\mathrm{MVDR}}=1/q$:

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-9}$$

**Completing-the-square global-minimum proof**: For any feasible $\vec w$ obeying $\vec w^H\vec a=1$, define $\Delta\vec w=\vec w-\vec w_{\mathrm{MVDR}}$ so $\Delta\vec w^H\vec a=0$. The cross term $\Delta\vec w^H\mathbf R_{nn}\vec w_{\mathrm{MVDR}}=\frac{1}{q}\Delta\vec w^H\vec a=0$ vanishes identically:

$$\begin{aligned}
\vec w^H\mathbf R_{nn}\vec w
&=(\vec w_{\mathrm{MVDR}}+\Delta\vec w)^H\mathbf R_{nn}(\vec w_{\mathrm{MVDR}}+\Delta\vec w)\\
&=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}.
\end{aligned}$$

Because $\mathbf R_{nn}\succ\mathbf 0$, equality holds if and only if $\Delta\vec w=\vec 0$, proving Eq. (5-9) is the unique **global minimum** rather than a mere stationary point.

**Contragredient whitening geometry**: Think of currency conversion: if you rescale an itemized bill (observation $\vec x$) from dollars to yen via exchange operator $\mathbf R_{nn}^{-1/2}$, unit-price weights ($\vec w$) must transform inversely by $\mathbf R_{nn}^{+1/2}$ so total spend $y=\vec w^H\vec x$ stays unchanged.

Formally, eigen-decomposing Hermitian positive-definite $\mathbf R_{nn}=\mathbf U\mathbf\Lambda\mathbf U^H$ (all eigenvalues positive) defines its Hermitian positive-definite square root $\mathbf R_{nn}^{1/2}=\mathbf U\mathbf\Lambda^{1/2}\mathbf U^H$ and inverse square root $\mathbf R_{nn}^{-1/2}=\mathbf U\mathbf\Lambda^{-1/2}\mathbf U^H$ (obeying $\mathbf R_{nn}^{1/2}\mathbf R_{nn}^{1/2}=\mathbf R_{nn}$). Define whitened observation $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$, whitened steering $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$, and the **contragredient** weight $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$. After whitening, the noise covariance becomes the identity $\mathbb E[\tilde{\vec n}\tilde{\vec n}^H]=\mathbf R_{nn}^{-1/2}\mathbf R_{nn}\mathbf R_{nn}^{-1/2}=\mathbf I$, turning the problem into minimizing $\|\tilde{\vec w}\|_2^2$ subject to $\tilde{\vec w}^H\tilde{\vec a}=\vec w^H\vec a=1$; by Cauchy–Schwarz ($1=|\tilde{\vec w}^H\tilde{\vec a}|^2\le\|\tilde{\vec w}\|_2^2\|\tilde{\vec a}\|_2^2$), the minimum norm holds if and only if $\tilde{\vec w}\propto\tilde{\vec a}$:

$$\begin{aligned}
y&=\vec w^H\vec x=(\mathbf R_{nn}^{+1/2}\vec w)^H(\mathbf R_{nn}^{-1/2}\vec x)
=\tilde{\vec w}^H\tilde{\vec x},\\
\tilde{\vec w}\propto\tilde{\vec a}
&\iff \mathbf R_{nn}^{+1/2}\vec w\propto\mathbf R_{nn}^{-1/2}\vec a
\iff \vec w\propto\mathbf R_{nn}^{-1}\vec a.
\end{aligned}$$

In whitened space, the optimal weight aligns collinearly with $\tilde{\vec a}$ (matched filtering), and mapping back yields $\vec w\propto\mathbf R_{nn}^{-1}\vec a$ (see Figure 96(a) below).

**Term-by-term reading (Eq. 5-9)**:

- **Numerator $\mathbf R_{nn}^{-1}\vec a\in\mathbb C^{M\times 1}$**: combines noise whitening, target matching, and mapping back to sensor space in one operator, carrying units of inverse noise power;
- **Denominator $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$**: positive real scalar with the same units, normalizing target response strictly to dimensionless $1$ while its reciprocal $1/q$ equals minimum residual noise power.

For spatially white noise $\mathbf R_{nn}=\sigma_n^2\mathbf I$ with $\sigma_n^2>0$, Eq. (5-9) gives the normalized matched filter $\vec a/\|\vec a\|_2^2$. When each steering entry has unit magnitude, $\|\vec a\|_2^2=M$ and the result is conventional equal-weight DSB. Isotropic diffuse noise with $\mathbf R_{nn}=\phi_d\mathbf\Gamma$, $\phi_d>0$, and invertible $\mathbf\Gamma$ gives the superdirective beamformer in Eq. (5-6). At DC, $\mathbf\Gamma$ for a multi-microphone array has rank one and requires regularization before using the inverse formula.

**Essential distinction: MPDR vs. MVDR and target self-cancellation under mismatch (Van Trees, *Optimum Array Processing*, 2002)**

When clean target-free segments are unavailable and one replaces $\mathbf R_{nn}$ in Eq. (5-9) with the **total observation covariance $\mathbf R_{xx}$**, the filter is termed **Minimum Power Distortionless Response (MPDR)**, $\vec w_{\mathrm{MPDR}}=\frac{\mathbf R_{xx}^{-1}\vec a}{\vec a^H\mathbf R_{xx}^{-1}\vec a}$.

Before running the algebra, picture why MPDR fails so dramatically under tiny pointing errors: suppose the true talker stands at $+3^\circ$ while the distortionless constraint locks $0^\circ$ ($\vec w^H\vec a(0^\circ)=1$), which is just empty space. Because MPDR minimizes total output power in $\mathbf R_{xx}$, the louder the real talker speaks at $+3^\circ$, the more the optimizer treats that talker as the loudest interferer in the room—protecting empty space at $0^\circ$ while carving a deep null straight onto the talker at $+3^\circ$. The derivation below quantifies this **target self-cancellation**.

Assume uncorrelated zero-mean target and noise with true steering vector $\vec a_{\mathrm{true}}$ and source power $\phi_s$, so $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$. Applying the Sherman–Morrison rank-$1$ inverse identity ([Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4)) to expand $\mathbf R_{xx}^{-1}$, and defining $q_0=\vec a^H\mathbf R_{nn}^{-1}\vec a$, $q_t=\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$, and $r=\vec a^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$ (because $\mathbf R_{nn}^{-1}$ is Hermitian, the reverse inner product equals $\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a=r^*$), yields step by step:

$$\begin{aligned}
\mathbf R_{xx}^{-1}
&=\mathbf R_{nn}^{-1}
-\frac{\phi_s}{1+\phi_s q_t}\\
&\quad\times\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1},\\
\mathbf R_{xx}^{-1}\vec a
&=\mathbf R_{nn}^{-1}\vec a\\
&\quad-\frac{\phi_s r^*}{1+\phi_s q_t}\,\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}},\\
\vec a^H\mathbf R_{xx}^{-1}\vec a
&=q_0-\frac{\phi_s |r|^2}{1+\phi_s q_t}\\
&=\frac{q_0+\phi_s(q_0 q_t-|r|^2)}{1+\phi_s q_t},\\
\vec a^H\mathbf R_{xx}^{-1}\vec a_{\mathrm{true}}
&=r-\frac{\phi_s r q_t}{1+\phi_s q_t}\\
&=\frac{r}{1+\phi_s q_t},\\
\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}&\\
&=\frac{\vec a^H\mathbf R_{xx}^{-1}\vec a_{\mathrm{true}}}{\vec a^H\mathbf R_{xx}^{-1}\vec a}\\
&=\frac{r}{q_0+\phi_s\bigl(q_0 q_t-|r|^2\bigr)}.
\end{aligned}$$

The common factor $(1+\phi_s q_t)$ cancels identically between numerator and denominator. Setting whitened vectors $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$ and $\tilde{\vec a}_{\mathrm{true}}=\mathbf R_{nn}^{-1/2}\vec a_{\mathrm{true}}$, Cauchy–Schwarz guarantees

$$\begin{aligned}
\Delta_{\mathrm{CS}}
&\triangleq q_0 q_t-|r|^2\\
&=\|\tilde{\vec a}\|_2^2\|\tilde{\vec a}_{\mathrm{true}}\|_2^2\\
&\quad-|\tilde{\vec a}^H\tilde{\vec a}_{\mathrm{true}}|^2\ge 0,
\end{aligned}$$

with equality **if and only if** $\vec a_{\mathrm{true}}=c\vec a$ (collinear):

- **Exact match or pure complex-scale mismatch ($\Delta_{\mathrm{CS}}=0$)**: the $\phi_s$ term vanishes, $\mathbf R_{xx}^{-1}\vec a=(1+\phi_s q_t)^{-1}\mathbf R_{nn}^{-1}\vec a$, the positive scalar cancels identically, and $\vec w_{\mathrm{MPDR}}=\vec w_{\mathrm{MVDR}}$ with constant true response $c$;
- **Noncollinear shape mismatch ($\Delta_{\mathrm{CS}}>0$)**: MPDR treats the mismatched target outer product $\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$ inside $\mathbf R_{xx}$ as interference. For $r\ne0$, the magnitude of the true response approaches $|r|/(\phi_s\Delta_{\mathrm{CS}})$ asymptotically as target power $\phi_s$ grows. [E05-08](#e05-08) works through this noncollinear case. For $r=0$, the response in the true target direction is exactly zero for every $\phi_s$. Estimating target-free $\hat{\mathbf R}_{nn}$ with VAD/SPP or neural masks keeps the target contribution out of this solve.

**Numerical check: how a $3^\circ$ pointing error causes MPDR self-cancellation at high SNR**

Take a half-wavelength $2$-mic ULA ($d=\lambda/2$) in white noise $\mathbf R_{nn}=\mathbf I_2$, steered nominally to $0^\circ$ ($\vec a=[1,1]^\top$) while the true talker sits just **$3^\circ$** off-axis ($\phi_3=\pi\sin 3^\circ\approx 0.1644\ \mathrm{rad}$, $\vec a_{\mathrm{true}}=[1,e^{+\mathrm j\phi_3}]^\top$). Direct substitution yields $q_0=q_t=2$; factoring out the half-angle gives $r=1+e^{+\mathrm j\phi_3}=2e^{+\mathrm j\phi_3/2}\cos(\phi_3/2)$, so $|r|=2\cos(\phi_3/2)\approx 1.9932$ and $\Delta_{\mathrm{CS}}=4-4\cos^2(\phi_3/2)=4\sin^2(\phi_3/2)\approx 0.0270$:

- **At $0\ \mathrm{dB}$ input SNR ($\phi_s=1$)**: $|\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}|=1.9932/(2+0.0270)\approx 0.983$ ($-0.15\ \mathrm{dB}$, virtually untouched);
- **At $30\ \mathrm{dB}$ input SNR ($\phi_s=1000$)**: $|\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}|=1.9932/(2+26.97)\approx 0.0688$ (**$-23.25\ \mathrm{dB}$**)—just a $3^\circ$ steering error triggers over $23\ \mathrm{dB}$ of target self-cancellation in a quiet high-SNR scene!

#### Worked Example 5-2: Numerical Derivation of a 2-Mic MVDR Beamformer

**Inputs and convention**: Half-wavelength $2$-mic ULA ($d=\lambda/2$), target at $0^\circ$ ($\vec a_0=[1,1]^\top$), interferer at $+30^\circ$ (adjacent phase shift $\pi\sin 30^\circ=\pi/2$, so $\vec a_i=[1,e^{+\mathrm j\pi/2}]^\top=[1,+\mathrm{j}]^\top$, power $10$), per-mic white noise variance $1$ ($\mathrm{INR}=10\ \mathrm{dB}$).

1. **Covariance and inverse**: adding white noise to $10\vec a_i\vec a_i^H=10\begin{bmatrix}1&-\mathrm j\\+\mathrm j&1\end{bmatrix}$ gives $\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$, $\det\mathbf R_{nn}=121-100=21$ (eigenvalues $21,1$, condition number $21$), $\mathbf R_{nn}^{-1}=\frac{1}{21}\begin{bmatrix}11&+10\mathrm{j}\\-10\mathrm{j}&11\end{bmatrix}$.
2. **Complex weights**: $\mathbf R_{nn}^{-1}\vec a_0=\frac{1}{21}[11+10\mathrm{j},\,11-10\mathrm{j}]^\top$, denominator $q=22/21$ (minimum residual total noise $1/q=21/22\approx 0.9545$), giving

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}
&=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\\
&\approx\begin{bmatrix}0.5000+0.4545\mathrm{j}\\0.5000-0.4545\mathrm{j}\end{bmatrix}.
\end{aligned}$$

3. **Translating complex weights into physical scaling and phase rotation**: Because $y=w_1^*x_1+w_2^*x_2$ takes the conjugate inner product, the actual multipliers acting on the two channels are $w_1^*=0.5000-0.4545\mathrm{j}$ (scale $\sqrt{221}/22\approx 0.6757$, clockwise rotation $-42.27^\circ$) and $w_2^*=0.5000+0.4545\mathrm{j}$ (scale $0.6757$, counterclockwise rotation $+42.27^\circ$). The table below tracks how the two rotated phasors combine across three key angles:

| Arrival Angle & Steering | Mic 1 via $w_1^*$ | Mic 2 via $w_2^*$ | Angle Between Phasors | Composite Response | Physical Picture |
|---|---|---|---|---|---|
| $0^\circ$ target ($[1,\,1]^\top$) | $0.6757\angle -42.27^\circ$ | $0.6757\angle +42.27^\circ$ | $84.55^\circ$ | $1.0000$ ($0.00\ \mathrm{dB}$) | Imaginary parts $\mp 0.4545\mathrm j$ cancel, leaving exact real $1$ |
| $+30^\circ$ interferer ($[1,\,+\mathrm j]^\top$) | $0.6757\angle -42.27^\circ$ | $+90^\circ$ lead $+42.27^\circ\to 0.6757\angle +132.27^\circ$ | **$174.55^\circ$** | $\frac{1+\mathrm j}{22}\approx 0.0643$ (**$-23.84\ \mathrm{dB}$**) | Two equal-length arrows nearly oppose head-on, suppressing interference |
| $-30^\circ$ off-side ($[1,\,-\mathrm j]^\top$) | $0.6757\angle -42.27^\circ$ | $-90^\circ$ lag $+42.27^\circ\to 0.6757\angle -47.73^\circ$ | **$5.45^\circ$** | $\frac{21-21\mathrm j}{22}\approx 1.350$ (**$+2.61\ \mathrm{dB}$**) | Nearly collinear addition creates modest overshoot on the quiet side |

4. **Why MVDR intentionally under-rotates by $2.73^\circ$**: Residual interference power $10\times(\sqrt 2/22)^2\approx 0.0413$ plus white noise $\|\vec w\|_2^2=221/242\approx 0.9132$ sums exactly to $0.9545=1/q$ ($G_{\mathrm{WNG}}=242/221\approx 1.095\leftrightarrow +0.39\ \mathrm{dB}$, conceding $2.62\ \mathrm{dB}$ vs. DSB). Twisting an extra $2.73^\circ$ to hard-null $\pm 45^\circ$ ($\vec w_{\mathrm{null}}=[0.5+0.5\mathrm j,\,0.5-0.5\mathrm j]^\top$) opens the $+30^\circ$ separation to $180^\circ$ and zeroes interference, yet raises per-channel magnitude to $0.7071$ and pushes white noise to $1.0000>0.9545$. MVDR stops $2.73^\circ$ short, leaving the exact null at $+32.03^\circ$ ([E05-02](#e05-02); also $+15^\circ\to -5.05\ \mathrm{dB}$, $+45^\circ\to -8.62\ \mathrm{dB}$).

![Figure 16 Beampattern comparison](../figures_en/fig16_beampattern.png)

**How to read Figure 16**: Each panel compares two algorithms on the same eight-microphone ULA. The patterns are normalized at $0^\circ$, with responses below $-40\ \mathrm{dB}$ plotted at the same floor. On a narrow screen, [open the full-size figure](../figures_en/fig16_beampattern.png) to check the angle labels and line styles.

- **Left panel (a) $d = 0.5\lambda$**: DSB (solid blue) is symmetric, with first sidelobes at about $-12.8\ \mathrm{dB}$. MVDR (dashed red), with $\mathbf R_{nn}=\mathbf I+10\vec a_{20^\circ}\vec a_{20^\circ}^H$, has a **$-50.7\ \mathrm{dB}$** response toward the $+20^\circ$ interferer and raises some sidelobes on the left by about $1$–$3\ \mathrm{dB}$.
- **Right panel (b) $d = 0.2\lambda$**: On the identical compact aperture, DSB (solid blue) widens markedly, whereas superdirective beamforming (dash-dot green, relative diagonal loading $10^{-6}$) narrows the mainlobe substantially—illustrating the compact-aperture trade of WNG for directivity.

#### Diagonal Loading, WNG Constraint, and LOCATA Real-Recording Comparison

To guard robustness while suppressing interference, append a White Noise Gain floor $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$ (written $G_{\mathrm{WNG},\min}$ to distinguish it from §5.7's post-filter gain floor $G_{\min}$) alongside $\vec w^H\vec a=1$, i.e., $\|\vec w\|_2^2\le\delta=1/G_{\mathrm{WNG},\min}$. Feasibility requires $\delta\ge 1/\|\vec a\|_2^2$ ($\delta\ge 1/M$ for unit-modulus steering $\|\vec a\|_2^2=M$).

The standard practical implementation is **diagonal loading**, replacing the estimated covariance with $\hat{\mathbf R}_{nn}+\varepsilon\mathbf I$. Physically, this tells the solver to imagine an extra layer of uncorrelated virtual white noise of variance $\varepsilon$ on every microphone—immediately penalizing huge weights and pulling the beamformer back from fragile deep nulls toward stable WNG headroom.

**Four-step Cox duality proof ([Cox, Zeskind, and Owen, *IEEE TASSP*, 1987](https://doi.org/10.1109/TASSP.1987.1165054))**: Intuitively, $\|\vec w\|_2^2\le\delta$ acts like a spring-loaded guard wall whose pushback force is the nonnegative multiplier $\varepsilon\ge 0$: if the unloaded weight stays inside, no force acts ($\varepsilon=0$); if it tries to cross, the wall applies just enough diagonal-loading pushback $\varepsilon^\star>0$ to hold it on the boundary.

1. **Lagrangian and KKT stationarity**: introducing a nonnegative multiplier $\varepsilon\ge 0$ for $\|\vec w\|_2^2-\delta\le 0$ forms

   $$\begin{aligned}
   \mathcal L(\vec w,\lambda,\varepsilon)
   &=\vec w^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)\vec w-\varepsilon\delta\\
   &\quad+\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w).
   \end{aligned}$$

   Setting $\partial\mathcal L/\partial\vec w^*=\vec 0$ yields

   $$\vec w(\varepsilon)=\frac{(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a}{\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a},$$

   proving that **WNG-constrained MVDR is dual-equivalent to diagonally loaded MVDR**.

2. **Complementary slackness**: by $\varepsilon(\|\vec w(\varepsilon)\|_2^2-\delta)=0$, if the unloaded optimum already obeys $\|\vec w(0)\|_2^2\le\delta$, then $\varepsilon^\star=0$; otherwise $\varepsilon^\star>0$ and the optimum lies strictly on the boundary $\|\vec w(\varepsilon^\star)\|_2^2=\delta$.

3. **Monotonicity of weight norm in $\varepsilon$**: eigen-expand $\hat{\mathbf R}_{nn}=\sum_{m=1}^M\lambda_m\vec u_m\vec u_m^H$ (the eigenvectors of a Hermitian matrix are orthonormal, $\vec u_i^H\vec u_j=\delta_{ij}$) with $\alpha_m=|\vec u_m^H\vec a|^2\ge 0$ and $S_k(\varepsilon)=\sum_{m=1}^M\alpha_m(\lambda_m+\varepsilon)^{-k}$. Substituting $(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a=\sum_{m=1}^M\frac{\vec u_m^H\vec a}{\lambda_m+\varepsilon}\vec u_m$ into numerator and denominator, orthonormality gives $\|(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\|_2^2=S_2(\varepsilon)$ and $\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a=S_1(\varepsilon)$; differentiating via $S_k'(\varepsilon)=-kS_{k+1}(\varepsilon)$ gives:

   $$\begin{aligned}
   \|\vec w(\varepsilon)\|_2^2
   &=\|(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\|_2^2\\
   &\quad\times\bigl(\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\bigr)^{-2}\\
   &=\frac{S_2(\varepsilon)}{S_1(\varepsilon)^2},\\
   \frac{\mathrm{d}}{\mathrm{d}\varepsilon}\!\left(\frac{S_2}{S_1^2}\right)&\\
   &=\frac{-2S_3 S_1^2-S_2\cdot 2S_1(-S_2)}{S_1^4}\\
   &=\frac{2(S_2^2-S_1 S_3)}{S_1^3}\le 0.
   \end{aligned}$$

   Setting $p_m=\sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-1/2}$ and $q_m=\sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-3/2}$, Cauchy–Schwarz gives $S_2^2\le S_1 S_3$. Whenever $\vec a$ projects onto at least two distinct eigenvalues, $\|\vec w(\varepsilon)\|_2^2$ decreases strictly monotonically toward $1/\|\vec a\|_2^2$.

4. **Feasibility and boundary cases**: budgets $\delta<1/\|\vec a\|_2^2$ are infeasible, and equality $\delta=1/\|\vec a\|_2^2$ admits only $\vec a/\|\vec a\|_2^2$ in the $\varepsilon\to\infty$ limit (e.g., the $2$-mic expression $\|\vec w(\varepsilon)\|_2^2=1/2+50/(11+\varepsilon)^2$ stays strictly above $1/2$). For any strict interior budget $\delta>1/\|\vec a\|_2^2$ with an active constraint, a unique finite loading root $\varepsilon^\star>0$ exists (closed-form inversion in [E05-04](#e05-04)).

For scale invariance, this book reserves $\varepsilon$ for absolute diagonal loading and dimensionless $\alpha_{\mathrm{dl}}\ge 0$ for relative diagonal loading (consistent with Chapter 4 Capon notation, while distinguishing it from DMA delay ratio $\alpha$):

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-10}$$

![Figure 96 Geometric intuition of MVDR—noise whitening ellipse and diagonal-loading continuum](../figures_en/fig96_mvdr_whitening_loading.png)

**How to read Figure 96**: The two panels connect MVDR's spatial geometry directly to diagonal loading:

- **Left panel `(a) Noise whitening and weight rotation`**: In the original space, colored strong interference stretches the **noise spatial-covariance ellipse** along the interferer principal axis, and whitening $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ compresses it back to an isotropic unit circle; $\vec w_{\mathrm{MVDR}}$ rotates away from the interferer axis in sensor space while keeping target projection, and its contragrediently transformed counterpart $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$ aligns collinearly with whitened steering $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$.
- **Right panel `(b) Diagonal-loading continuum`**: For a six-microphone endfire ULA ($d=2.5\ \mathrm{cm}$, $f=1\ \mathrm{kHz}$, spherical diffuse noise), the plotted sweep starts at $\alpha_{\mathrm{dl}}=10^{-4}$ with $\mathrm{DI}=11.86\ \mathrm{dB}$ and $\mathrm{WNG}=-18.30\ \mathrm{dB}$. At the right endpoint, $\alpha_{\mathrm{dl}}=40$, the response approaches DSB: WNG is $7.77\ \mathrm{dB}$ and DI is $3.10\ \mathrm{dB}$. In the shaded band (about $0.05$–$0.6$), WNG starts at $-0.04\ \mathrm{dB}$ at $0.05$ and crosses zero by $0.051$. Further loading improves WNG at the expense of some DI. Score the designed weights on the **unloaded physical covariances**, using independent equal-variance white noise for WNG and diffuse noise for DI.

**Real-Voice Listening Clinic (G04 Dual-Talker 4-Mic Comparison)**: To hear both deep interference nulling and target self-cancellation firsthand, compare this $16\ \mathrm{kHz}$, $3.6\ \mathrm{s}$, common-gain 4-mic real-voice set (real AISHELL-3 Mandarin male/female speech plus real room noise from OpenSLR SLR28 / REVERB 2014) mixing a $0^\circ$ target male voice with a $+55^\circ$ interfering female voice at equal level (lower headphone volume first; for live slider tuning, open the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html), where English website links append `?lang=en` automatically or you can switch language at top-right when opening locally, and try the *Spatial Aliasing Alert* and *Superdirective + Loading* presets):

| Listening Clip | Beamformer & Condition | Measured Output SINR | Target Gain | What to Listen For |
|---|---|---:|---:|---|
| 1. [Single-Mic Raw Mix](../assets/real_audio_clinic/audio/g04_single_mic.wav) | Raw single microphone | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Male target and $+55^\circ$ female interferer overlap at equal loudness |
| 2. [4-Mic Delay-and-Sum](../assets/real_audio_clinic/audio/g04_dsb.wav) | Fixed $0^\circ$ DSB | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Wide sidelobes reduce the female interferer only slightly |
| 3. [Exact MVDR (noise-only covariance $\mathbf R_{nn}$)](../assets/real_audio_clinic/audio/g04_mvdr.wav) | Exact MVDR with noise-only covariance $\mathbf R_{nn}$ (deep null at $+55^\circ$) | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | Interfering voice drops away cleanly ($+26.22\ \mathrm{dB}$ gain) |
| 4. [$12^\circ$ Mismatched MPDR (total covariance $\mathbf R_{xx}$)](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | $12^\circ$ mismatched MPDR with total covariance $\mathbf R_{xx}$ (tiny loading) | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | Target-present covariance mistakes the $0^\circ$ target for interference and hollows it out |

**Real multichannel room recording comparison (public LOCATA dataset).** Use [LOCATA dev](https://zenodo.org/records/3630471) Task 2 Recording 1, a $15$-mic $48\ \mathrm{kHz}$ DICIT recording where A is the target, B is the competing talker, and Mic $7$ is the reference. Optically measured loudspeaker and microphone positions give spherical-wave travel times.

Estimate $\hat{\mathbf R}_{nn}$ from the $3.48$–$3.94\ \mathrm{s}$ B-only interval ($41$ frames), set $\alpha_{\mathrm{dl}}=0.1$, and apply loaded MVDR across $250$–$6000\ \mathrm{Hz}$ with raised-cosine tapers blending into DSB outside the band (minimum WNG $\approx 4.14\ \mathrm{dB}$). The table reports $300$–$3400\ \mathrm{Hz}$ band powers on two held-out single-talker windows relative to Mic $7$ ($0\ \mathrm{dB}$).

| Single-Talker Test Window | Delay-and-Sum vs. Mic 7 | MVDR vs. Mic 7 | MVDR vs. Delay-and-Sum |
|---|---:|---:|---:|
| A (target), $2.65$–$3.10\ \mathrm{s}$ | $-2.42\ \mathrm{dB}$ | $-3.28\ \mathrm{dB}$ | $-0.86\ \mathrm{dB}$ |
| B (interferer), $4.08$–$4.68\ \mathrm{s}$ | $-8.96\ \mathrm{dB}$ | $-16.38\ \mathrm{dB}$ | $-7.42\ \mathrm{dB}$ |

Relative to DSB, MVDR lowers band-integrated total power by $7.42\ \mathrm{dB}$ in window B and $0.86\ \mathrm{dB}$ in window A. Because each single-talker recording blends direct speech, room reflections, and background noise, total power alone cannot separate clean-target attenuation from dereverberation or denoising without a clean reference. Compare the four common-gain $48\ \mathrm{kHz}$ 15-mic LOCATA clips in order:

- [Raw Mic 7](../assets/readme/cases/locata/before.wav) | [15-Mic DSB](../assets/readme/cases/locata/after.wav) | [15-Mic Loaded MVDR](../assets/readme/cases/locata/mvdr.wav) | [MVDR + Postfilter](../assets/readme/cases/locata/focus.wav) (attribution and plots in [LOCATA Notice](../assets/readme/cases/locata/NOTICE.txt) and [level plot](../assets/readme/cases/locata/levels-en.svg)).

<a id="locata-estimated-steering"></a>

#### Steering with the estimated direction

Take $+34^\circ$ from the $[2.59,2.82)\ \mathrm{s}$ scan in [Chapter 4 §4.3](04_doa-estimation.md#sec-4-3) to compute plane-wave delays relative to Mic 7 for DSB and loaded MVDR. Repeating with the optical azimuth ($+33.64^\circ$) isolates angle-estimation error, while using optical 3D positions for spherical-wave delays isolates propagation-model curvature. All four MVDR runs share the same B-only covariance, loading, and frequency tapers.

Score on a separate A-only window ($[2.86,3.10)\ \mathrm{s}$) and the B-only window ($[4.08,4.68)\ \mathrm{s}$). After common-gain export, integrate $300$–$3400\ \mathrm{Hz}$ power with identical Hann weighting; entries report dB power changes relative to raw Mic 7 in the same window. The final row intentionally shifts the estimate by $-20^\circ$ to probe large pointing error.

| Steering | DSB, A Window | DSB, B Window | MVDR, A Window | MVDR, B Window |
|---|---:|---:|---:|---:|
| Estimated azimuth, plane wave | −5.87 | −6.13 | −5.26 | −15.39 |
| Optical azimuth, plane wave | −5.88 | −6.09 | −5.24 | −15.31 |
| Optical position, spherical wave | −3.55 | −8.96 | −4.87 | −16.38 |
| Estimated azimuth minus $20^\circ$, plane wave | −5.00 | −7.01 | −6.00 | −15.42 |

Under the same plane-wave model, the two azimuths differ by less than $0.08\ \mathrm{dB}$ across all four comparisons. Switching DSB to measured-distance spherical delays lifts window A by $\approx 2.32\ \mathrm{dB}$ and lowers window B by $\approx 2.83\ \mathrm{dB}$, showing that range curvature still matters once azimuth is accurate. Under the $-20^\circ$ offset, MVDR lowers window B by only $0.03\ \mathrm{dB}$ further while dropping window A by $0.74\ \mathrm{dB}$—an effect missed if only window B is checked.

To reproduce the comparison, extract `dev/task2/recording1/` from the [LOCATA development set](https://zenodo.org/records/3630471) `dev.zip` (preserving `dev/`), install FFmpeg, and run the [recording example](../codes/chapters/ch05/examples/locata_estimated_steering.py) from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch05.examples.locata_estimated_steering \
    /path/to/locata
```

For overlap intervals where A and B speak together, see the [Chapter 9 experiment on the same recording](09_source-tracking.md#locata-dicit-front-end), which includes A's original playback waveform reference.

<a name="sec-5-4-1"></a>

#### 5.4.1 Robust Beamforming Methods [★★ Advanced]

This subsection and §5.4.2 use convex second-order cone optimization and subspace projections; on a first pass, feel free to jump ahead to §§5.5–5.6 for multi-constraint LCMV and adaptive GSC cancellation, then return here for robustness hardening.

Practical beamformer mismatch stems from four root causes: **A. steering-vector mismatch**, **B. finite-snapshot covariance error**, **C. coherent interference / strong early reflections**, and **D. target leakage into $\hat{\mathbf R}_{nn}$ causing self-cancellation**. Beyond fixed diagonal loading, four classical hardening routes apply:

1. **Worst-case norm-ball optimization (SOCP) and Robust Capon Beamforming (RCB)**: assuming true steering lies in Euclidean ball $\mathcal U=\{\vec a_0+\vec e:\|\vec e\|_2\le\epsilon_a\}$ around nominal $\vec a_0$ (writing the uncertainty radius as $\epsilon_a$ to keep it distinct from diagonal loading $\varepsilon$), enforcing $|\vec w^H\vec a|\ge 1$ over all $\vec a\in\mathcal U$ ([Vorobyov, Gershman, and Luo, *IEEE TSP*, 2003](https://doi.org/10.1109/TSP.2002.806865)) converts into a convex SOCP in three steps:

    Write $z=\vec w^H\vec a_0$ for the nominal complex response. If $\vec w\ne\vec 0$, the possible changes $\vec w^H\vec e$ fill a disk of radius $\epsilon_a\|\vec w\|_2$.

    For $z\ne 0$, moving toward the origin by $\rho=\min(|z|,\epsilon_a\|\vec w\|_2)$ attains the minimum magnitude; choose $\vec e=-(z/|z|)\rho\,\vec w/\|\vec w\|_2^2$.

    If $z=0$ (including $\vec w=\vec 0$), the choice $\vec e=\vec 0$ attains zero. The worst-case response constraint is therefore:

    $$\begin{aligned}
    &\min_{\|\vec e\|_2\le\epsilon_a}|\vec w^H(\vec a_0+\vec e)|\\
    &\qquad=\max\!\bigl(0,\,|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2\bigr)\ge 1.
    \end{aligned}$$

    Second, by **phase-rotation invariance**, multiplying $\vec w$ by any unit phase $e^{\mathrm j\phi}$ leaves both $\vec w^H\hat{\mathbf R}_{nn}\vec w$ and $\|\vec w\|_2$ unchanged, so we may rotate $\vec w$ until $\vec w^H\vec a_0$ is real and nonnegative, turning nonconvex $|\vec w^H\vec a_0|$ into linear $\operatorname{Re}(\vec w^H\vec a_0)$ (nominal gain sits above $1$; hand proof in [E05-13](#e05-13)):

    $$\min_{\vec w}\;\vec w^H\hat{\mathbf R}_{nn}\vec w,\qquad
    \text{s.t.}\;\operatorname{Re}(\vec w^H\vec a_0)\ge 1+\epsilon_a\|\vec w\|_2.$$

    Third, compare **RCB intuition** ([Li, Stoica, and Wang, *IEEE TSP*, 2003](https://doi.org/10.1109/TSP.2003.812831)): over the same ball $\mathcal U$, RCB solves $\min_{\vec a}\ \vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a\ \text{s.t.}\ \|\vec a-\vec a_0\|_2\le\epsilon_a$ to find the corrected steering vector $\hat{\vec a}$ maximizing the Capon power estimate $(\vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a)^{-1}$, whose KKT condition yields adaptive diagonal loading and optimal weights matching worst-case SOCP up to a positive scalar (identical normalized pattern and output SINR).

2. **Eigenspace-projection beamforming ([Chang and Yeh, *IEEE TAP*, 1992](https://doi.org/10.1109/8.202711))**: eigen-decomposes the observation covariance and collects the $P$ orthonormal eigenvectors of its largest eigenvalues (the dominant signal-plus-interference subspace, $P<M$) as columns of $\mathbf U_s\in\mathbb C^{M\times P}$ ($\mathbf U_s^H\mathbf U_s=\mathbf I_P$), then orthogonally projects nominal steering as $\tilde{\vec a}=\mathbf U_s\mathbf U_s^H\vec a_0$ before solving, curbing noise-subspace jitter and small-angle cancellation; risks dropping weak targets into the noise subspace at low SNR.
3. **Spatial-spectrum integration covariance reconstruction ([Gu and Leshem, *IEEE TSP*, 2012](https://doi.org/10.1109/TSP.2012.2194289))**: computes Capon spectrum $\hat P(\theta)=[\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)]^{-1}$, excises target sector $\Theta_{\mathrm{tar}}$, and integrates over complement $\bar\Theta=\Theta\setminus\Theta_{\mathrm{tar}}$ to rebuild clean $\hat{\mathbf R}_{nn}=\int_{\bar\Theta}\hat P(\theta)\vec a(\theta)\vec a^H(\theta)\,\mathrm{d}\theta$, paired with QCQP online steering refinement; discrete grids require aligned $\Delta\theta$ scaling and white-noise floor matching.
4. **Forward–Backward Spatial Smoothing (FBSS)**: for Class-C coherent interferers on ULAs, subarray smoothing via [Chapter 4 §4.6.1](04_doa-estimation.md#sec-4-6-1) Eq. (4-18) restores rank ([Pillai and Kwon, 1989](https://doi.org/10.1109/29.17496)) at the cost of reduced aperture and subarray-level weighting; speech enhancement more commonly folds beneficial early reflections into the target RTF constraint.

The troubleshooting matrix below summarizes remedies; every tuning change should be verified jointly on target distortion, output SINR, and $\mathrm{WNG}_{\mathrm{dB}}$:

| Observed Symptom | Root Cause | Primary Remedy | Alternative / Combined |
|---|---|---|---|
| DOA jitter noticeably attenuates target | A. Steering mismatch | Worst-case SOCP / RCB (set $\epsilon_a$ from error spread) | Derivative-constrained LCMV (§5.5) flat mainlobe |
| Performance swings across hardware batches | A. Channel mismatch | Factory calibration + SOCP / RCB | Raise diagonal loading |
| Muffled / canceled voice after noisy segments | D. Target leakage | Improve VAD/SPP and noise estimation | Eigenspace projection / spectral reconstruction |
| Ill-conditioned inverse with few snapshots | B. Estimation error | Relative diagonal loading + covariance smoothing | Reduce order or drop hard constraints |
| Deeply negative low-frequency WNG, hissy floor | Intrinsic to superdirective | WNG floor constraint & band-split loading | Lower-order DMA |

<a name="sec-5-4-2"></a>

#### 5.4.2 Frequency-Invariant Beamforming (FIB) and Convex SOCP Synthesis [★★ Advanced]

For any fixed physical aperture $D$, the broadside half-power beamwidth $\theta_{\mathrm{HPBW}}(f)\approx 0.886\,\lambda/(D\cos\theta_0)\propto c/(fD)$ narrows inversely with frequency. Although on-axis target speech at $\theta_0$ passes with flat unit gain, broadband sources or reflections arriving off-axis fall inside the wide low-frequency mainlobe yet get strongly attenuated at high frequencies—imposing an angle-dependent **low-pass spectral coloration filter**.

Eliminating off-axis coloration requires synthesizing a **Frequency-Invariant Beamformer (FIB)** whose beamwidth stays steady across frequency via two canonical routes:

1. **Continuous-aperture dilation and shading (Ward–Kennedy–Williamson principle; *JASA* 97(2):1023–1034, 1995)**: Keeping the free-field beampattern independent of frequency requires holding the electrical aperture product constant, $f\cdot D_{\mathrm{eff}}(f)=f_0 D_0$. Scaling a prototype spatial window $g(u)$ at reference frequency $f_0$ ($\lvert u\rvert\le D_0/2$) as $w(x,f)$ and substituting $u=(f/f_0)x$ ($\mathrm{d}u=(f/f_0)\,\mathrm{d}x$) removes $f$ identically from the integral:

    $$\begin{aligned}
    w(x,f)&=\frac{f}{f_0}\,g\!\left(\frac{f}{f_0}x\right),\\
    B(\theta,f)&=\int w^*(x,f)\,e^{+\mathrm{j}\frac{2\pi f}{c}x\sin\theta}\,\mathrm{d}x\\
    &=\int g^*(u)\,e^{+\mathrm{j}\frac{2\pi f_0}{c}u\sin\theta}\,\mathrm{d}u.
    \end{aligned}$$

    Discretizing onto physical microphones yields **FIR filter-and-sum** (outer elements naturally acquire lower low-pass cutoffs so active aperture shrinks smoothly with frequency) and octave-banded **harmonic nested subarrays** sharing central elements (see [Chapter 3 §3.3.3](03_array-geometry.md#sec-3-3-3)).

2. **Convex SOCP broadband pattern matching with a WNG floor**: For arbitrary discrete or irregular geometries, minimize worst-case complex pattern mismatch against a frequency-independent target $B_{\mathrm{des}}(\theta)$ over an angular grid $\Theta$ at each bin $f_k$, subject to distortionless and WNG floor constraints $G_{\mathrm{WNG},\min}$:

    $$\begin{aligned}
    \min_{\vec w(f_k)}\;&\max_{\theta\in\Theta}\;\lvert\vec w^H(f_k)\vec a(\theta,f_k)-B_{\mathrm{des}}(\theta)\rvert\\
    \text{s.t.}\;&\vec w^H(f_k)\vec a(\theta_0,f_k)=1,\\
    &\lVert\vec w(f_k)\rVert_2^2\le\frac{1}{G_{\mathrm{WNG},\min}}.
    \end{aligned}$$

    Introducing a scalar ceiling variable $t$ (known in optimization as an epigraph variable) rewrites "minimize the worst mismatch across all angles" as "lower the ceiling $t$ while keeping every angle's mismatch below $t$." Each per-angle bound $\lvert\vec w^H(f_k)\vec a(\theta,f_k)-B_{\mathrm{des}}(\theta)\rvert\le t$ and the norm bound $\lVert\vec w(f_k)\rVert_2\le 1/\sqrt{G_{\mathrm{WNG},\min}}$ become standard second-order cone constraints solvable to global optimality in polynomial time ([Appendix C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2), sharing the same convex machinery as §5.4.1).

Keep in mind the **low-frequency physical aperture limit**: effective aperture cannot exceed physical span $D$. Once $D/\lambda\lesssim 0.5$, the array cannot passively sustain a narrow target beamwidth $B_{\mathrm{des}}(\theta)$—forcing tight matching pushes the solver into §5.3's superdirective cancellation and WNG collapse. Below $D/\lambda\lesssim 0.5$, every feasible FIB must explicitly trade low-frequency beamwidth against WNG headroom.

<a name="sec-5-5"></a>

### 5.5 Linearly Constrained Minimum Variance (LCMV): Multi-Constraint, Derivative Flatness, and Binaural Fidelity

When several linear response conditions must hold simultaneously—such as target unity gain, hard interferer nulls, or mainlobe flatness—stack the $K_c$ independent constraint vectors into full-column-rank $\mathbf C=[\vec c_1,\ldots,\vec c_{K_c}]\in\mathbb C^{M\times K_c}$ and conjugated desired responses into $\vec f\in\mathbb C^{K_c\times 1}$, minimizing $\vec w^H\mathbf R_{nn}\vec w$ subject to $\mathbf C^H\vec w=\vec f$.

Introducing vector Lagrange multiplier $\vec\lambda\in\mathbb C^{K_c\times 1}$, forming the real Lagrangian, setting the Wirtinger gradient to zero, and left-multiplying by $\mathbf C^H\mathbf R_{nn}^{-1}$ to enforce $\mathbf C^H\vec w=\vec f$ yields:

$$\begin{aligned}
L(\vec w,\vec\lambda)
&=\vec w^H\mathbf R_{nn}\vec w+\vec\lambda^H(\vec f-\mathbf C^H\vec w)\\
&\quad+(\vec f-\mathbf C^H\vec w)^H\vec\lambda,\\
\frac{\partial L}{\partial\vec w^*}
&=\mathbf R_{nn}\vec w-\mathbf C\vec\lambda=\vec 0
\implies\vec w=\mathbf R_{nn}^{-1}\mathbf C\vec\lambda,\\
\vec f&=\mathbf C^H\vec w=(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)\vec\lambda
\implies\vec\lambda=\mathbf G^{-1}\vec f.
\end{aligned}$$

Substituting $\vec\lambda$ back produces closed-form **LCMV**:

$$\begin{aligned}
\mathbf G&=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\\
\vec w_{\mathrm{LCMV}}&=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.
\end{aligned}\tag{5-11}$$

**Term-by-term reading (Eq. 5-11)**: Each column of $\mathbf C\in\mathbb C^{M\times K_c}$ encodes one spatial linear constraint and $\vec f\in\mathbb C^{K_c\times 1}$ holds the conjugated target responses; $\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C$ is the constraint Gram matrix in whitened noise space whose inverse $\mathbf G^{-1}$ decouples interacting constraints before $\mathbf R_{nn}^{-1}\mathbf C$ maps back to $M$ sensor weights. When $K_c=1$, $\mathbf C=\vec a$, and $\vec f=1$, Eq. (5-11) reduces identically to Eq. (5-9) MVDR.

**Conjugation rule and DOF ledger**: Actual output response is $\vec w^H\vec c_k=f_k^*$, so specifying a non-real desired response $g_k$ requires passing its conjugate $f_k=g_k^*$ into $\vec f$ (tested in [E05-01](#e05-01)). Each independent constraint consumes $1$ complex DOF, leaving $M-K_c$ nullspace dimensions for adaptive noise reduction; at $K_c=M$, $\vec w=(\mathbf C^H)^{-1}\vec f$ freezes into a fixed filter independent of $\mathbf R_{nn}$.

For instance, adding a hard $+30^\circ$ null ($\mathbf C=[\vec a_0,\vec a_i]$, $\vec f=[1,0]^\top$) in Worked Example 5-2 locks $\vec w_{\mathrm{LCMV}}=[0.5+0.5\mathrm{j},\,0.5-0.5\mathrm{j}]^\top$ for every $\mathbf R_{nn}\succ\mathbf 0$, carving a $-\infty\ \mathrm{dB}$ null at $+30^\circ$ while lowering $\mathrm{WNG}_{\mathrm{dB}}$ to $0\ \mathrm{dB}$ (below MVDR's $+0.39\ \mathrm{dB}$).

**Contrast with a $3$-mic array ($1$ DOF left for noise suppression)**: Keep the exact same two constraints on a half-wavelength $3$-mic ULA—unit gain at $0^\circ$ ($\vec a_0=[1,1,1]^\top$) and a hard null at $+30^\circ$ (adjacent phase step $\pi/2$, giving phases $0,\pi/2,\pi$, so $\vec a_i=[1,+\mathrm j,-1]^\top$). With $M-K_c=1$ remaining complex DOF, LCMV can still adaptively reject noise:

- Under equal white noise $\mathbf R_{nn}=\mathbf I_3$, LCMV chooses $\vec w=[0.375+0.125\mathrm j,\,0.25,\,0.375-0.125\mathrm j]^\top$ with output noise just $0.375$ ($4.26\ \mathrm{dB}$ below the $2$-mic hard null's $1.000$).
- If Mic 3 becomes noisy ($\mathbf R_{nn}=\operatorname{diag}(1,1,9)$), keeping the fixed weights would inflate output noise to $1.625$. Using its single spare DOF, LCMV shrinks Mic 3 to $|w_3|\approx 0.132$ with $\vec w\approx[0.4583+0.3750\mathrm j,\,0.4167-0.3333\mathrm j,\,0.1250-0.0417\mathrm j]^\top$, maintaining exact $1$ at $0^\circ$ and $0$ at $+30^\circ$ while halving output noise to **$0.7917$** ($-3.12\ \mathrm{dB}$).

**First-order derivative flatness constraint and local complex-response trade-off (with Figure 50)**: Against small DOA jitter, arrays often pair unit gain with a **zero first-derivative constraint** $\dot{\vec a}_0^H\vec w=0$. Geometrically, a sharp peaked mainlobe loses gain immediately if the talker shifts by a few degrees, whereas setting the first derivative to zero shaves the peak into a level plateau so both gain and phase stay flat across small head movements.

On a center-referenced $3$-mic ULA at $[-d,0,d]$ with spatial phase step $\phi=2\pi fd\sin\theta/c$, $\vec a(\phi)=[e^{-\mathrm{j}\phi},1,e^{+\mathrm{j}\phi}]^\top$ has broadside derivative $\vec a'(0)=[-\mathrm{j},0,+\mathrm{j}]^\top$.

Why must the phase origin sit at the array center? Referencing left-end Mic 1 ($[0,d,2d]$) multiplies the complex beampattern by an angle-dependent linear phase $e^{+\mathrm j\phi}$, making the complex first derivative nonzero even when the magnitude pattern is symmetric; centering the origin lets symmetric real weights produce a purely real response that flattens magnitude and phase together. Under unequal noise $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$:

- Single-constraint MVDR avoids noisy Mic 3 via asymmetric weights $\vec w_V=[4,2,1]^\top/7$, minimizing output noise to $4/7\approx 0.5714$. Substituting into $B_V(\phi)=\vec w_V^H\vec a(\phi)=\frac{1}{7}(4e^{-\mathrm j\phi}+2+e^{+\mathrm j\phi})$ and expanding via Euler's formula yields $B_V(\phi)=(2+5\cos\phi-3\mathrm{j}\sin\phi)/7$, which retains nonzero imaginary slope $B'_V(0)=-3\mathrm{j}/7$, causing angle-dependent group-delay dispersion and $\mathcal O(\phi^2)$ complex error $|B_V(\phi)-1|^2$.
- Adding $\mathbf C=[\vec a(0),\vec a'(0)]$, $\vec f=[1,0]^\top$: conjugate-transposing flips the imaginary signs to $\vec a'(0)^H=[+\mathrm j,0,-\mathrm j]$, so $\vec a'(0)^H\vec w=\mathrm j(w_1-w_3)=0$ forces $w_1=w_3$ and $2w_1+w_2=1\implies w_2=1-2w_1$. Substituting into $J(w_1)=|w_1|^2+2|1-2w_1|^2+4|w_1|^2=13|w_1|^2-8\operatorname{Re}(w_1)+2$ and setting $\partial J/\partial w_1^*=13w_1-4=0$ yields $w_1=w_3=4/13$, $w_2=5/13$, i.e., $\vec w_D=[4,5,4]^\top/13$. Substituting into $B_D(\phi)=\vec w_D^H\vec a(\phi)=\frac{1}{13}(4e^{-\mathrm j\phi}+5+4e^{+\mathrm j\phi})$ cancels the imaginary parts identically, producing purely real $B_D(\phi)=(5+8\cos\phi)/13$ with zero first derivative and $\mathcal O(\phi^4)$ squared error, at higher noise $10/13\approx 0.7692$ (while nominal $G_{\mathrm{WNG}}$ rises from $2.333$ to $2.965$ due to more uniform weighting).

![Figure 50 Local complex response and noise cost of derivative constraints](../figures_en/fig50_derivative_constraints.png)

**How to read Figure 50**: Upper-left `(a)` traces complex responses in the complex plane versus $\phi$ (green star = ideal $(1,0)$): the orange zero-derivative curve glides gently along the real axis, whereas blue single-constraint MVDR bends immediately downward via $-\frac{3}{7}\mathrm{j}\phi$ ($1\ \mathrm{kHz}/\phi=0.1$ and $3\ \mathrm{kHz}/\phi=0.3$ markers pull noticeably off $(1,0)$).

Upper-right `(b)` confirms two to three orders of magnitude smaller small-angle error ($\phi^4$ vs. $\phi^2$). The bottom stacked bars compare noisy dual-tone total MSE ([E05-14](#e05-14)): derivative constraints slash purple target distortion by nearly $25\times$, yet taller gray noise bars lift expected total MSE from $2.8906\times 10^{-4}$ to $3.1014\times 10^{-4}$—highlighting the trade-off between local target fidelity and noisy total MSE.

**[★★ Advanced]** **Kronecker planar decomposition**: On an $M_x\times M_y$ uniform rectangular array, steering factors as $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$ (mixed-product identity in [Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)). Under separable noise $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$, applying $(\mathbf R_x\otimes\mathbf R_y)^{-1}=\mathbf R_x^{-1}\otimes\mathbf R_y^{-1}$ and the mixed-product rule factors joint MVDR identically into two 1D MVDRs (see [E05-17](#e05-17) Eq. (5-33)):

$$\begin{aligned}
\mathbf R_{nn}^{-1}\vec a
&=(\mathbf R_x^{-1}\otimes\mathbf R_y^{-1})(\vec a_x\otimes\vec a_y)\\
&=(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y),\\
\vec w_{\mathrm{joint}}
&=\frac{(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y)}{q_x q_y}\\
&=\vec w_x\otimes\vec w_y,
\end{aligned}$$

where $q_x=\vec a_x^H\mathbf R_x^{-1}\vec a_x$ and $q_y=\vec a_y^H\mathbf R_y^{-1}\vec a_y$, slashing inversion cost from $O((M_x M_y)^3)$ to $O(M_x^3+M_y^3)$. Under a single oblique interferer $(\psi_{xi},\psi_{yi})$, however, any separable pattern factors as $B_x(\psi_x)B_y(\psi_y)$; zeroing it forces $B_x(\psi_{xi})=0$ or $B_y(\psi_{yi})=0$, carving full-column or full-row "cross-hair null troughs" that collaterally attenuate bystanders (hand check in [E05-17](#e05-17)).

**[★★ Advanced]** **Binaural beamforming (BMVDR collapse and BLCMV)**: Smart glasses and hearing aids synthesize left and right outputs $Y_{\mathrm{L}}=\vec w_{\mathrm{L}}^H\vec x$ and $Y_{\mathrm{R}}=\vec w_{\mathrm{R}}^H\vec x$. Human hearing locates sounds from subtle timing and level differences between the two ears; when processing forces every surrounding sound into the same ear-to-ear ratio as the frontal target, the entire acoustic scene flattens into a single mono point in the center of the head—known as **binaural spatial-cue collapse**.

Preserving only the target image $\vec w_e^H\vec a=a_e$ ($e\in\{\mathrm{L},\mathrm{R}\}$) under shared $\mathbf R_{nn}$ forces single-constraint **BMVDR** weights to align collinearly with $\vec w_0=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}$: $\vec w_{\mathrm{L}}=a_{\mathrm{L}}^*\vec w_0$ and $\vec w_{\mathrm{R}}=a_{\mathrm{R}}^*\vec w_0$. Checking the conjugate scalar factor confirms $(a_e^*\vec w_0)^H\vec a=(a_e^*)^*(\vec w_0^H\vec a)=a_e\cdot 1=a_e$.

This immediately exposes why all spatial cues collapse: for *any* input component $\vec x$, the output Interaural Transfer Function (ITF) reduces identically to the target's own ratio:

$$\begin{aligned}
\mathrm{ITF}_{\mathrm{out}}
&=\frac{Y_{\mathrm{R}}}{Y_{\mathrm{L}}}
=\frac{\vec w_{\mathrm{R}}^H\vec x}{\vec w_{\mathrm{L}}^H\vec x}\\
&=\frac{a_{\mathrm{R}}\,\vec w_0^H\vec x}{a_{\mathrm{L}}\,\vec w_0^H\vec x}
=\frac{a_{\mathrm{R}}}{a_{\mathrm{L}}}.
\end{aligned}$$

Writing residual ear noise as $v_e=\vec w_e^H\vec n$, define the interaural Magnitude-Squared Coherence $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}\triangleq\frac{|\mathbb E[v_{\mathrm{L}}v_{\mathrm{R}}^*]|^2}{\mathbb E[|v_{\mathrm{L}}|^2]\,\mathbb E[|v_{\mathrm{R}}|^2]}$. Substituting the collinear weights forces numerator and denominator to match identically:

$$\begin{aligned}
\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}
&=|\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{R}}|^2\\
&\quad\times\bigl[(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}})(\vec w_{\mathrm{R}}^H\mathbf R_{nn}\vec w_{\mathrm{R}})\bigr]^{-1}\\
&=|a_{\mathrm{L}}a_{\mathrm{R}}^*|^2(\vec w_0^H\mathbf R_{nn}\vec w_0)^2\\
&\quad\times\bigl[|a_{\mathrm{L}}|^2|a_{\mathrm{R}}|^2(\vec w_0^H\mathbf R_{nn}\vec w_0)^2\bigr]^{-1}\\
&\equiv 1,
\end{aligned}$$

pulling every interferer and ambient noise component onto the target direction.

Let $\vec b\in\mathbb C^{M\times 1}$ denote the interferer's steering vector (or RTF), with left and right reference-ear components $b_{\mathrm{L}},b_{\mathrm{R}}$. To attenuate the interferer while keeping its spatial cue, **Binaural LCMV (BLCMV; [Hadad, Doclo, and Gannot, *IEEE/ACM TASLP*, 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf))** adds a scaled constraint with $\eta\in(0,1)$:

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

With $\mathbf C=[\vec a,\vec b]$, the solver uses $\mathbf C^H\vec w_e=\vec f_e$ with $\vec f_e=[a_e^*,\eta b_e^*]^\top$. The output constraints in Eq. (5-12) are the conjugates of these solver constraints. For $b_{\mathrm L}=1$ and $b_{\mathrm R}=-\mathrm{j}$, the interferer outputs are $\eta$ and $-\mathrm{j}\eta$, preserving the right-to-left ratio $-\mathrm{j}$.

Whenever $\eta>0$ and $b_{\mathrm{L}},b_{\mathrm{R}}\ne 0$, interference drops by $20\log_{10}(1/\eta)\ \mathrm{dB}$ while preserving right/left complex ratio $b_{\mathrm{R}}/b_{\mathrm{L}}$ identically (hand derivations and audio in [E05-18](#e05-18)–[E05-20](#e05-20); Binaural Signal Matching for irregular wearables in [Chapter 14 §§14.5–14.7](14_spatial-wearable-arrays.md#sec-14-5)). Under an MSE criterion, **Binaural MWF (BMWF)** and partial noise estimation (MWF-N; [Doclo et al., *Speech Communication*, 2007](https://hal.science/hal-00499178v1/document); [Cornelis et al., *IEEE TASLP*, 2010](https://doi.org/10.1109/TASL.2009.2028374)) similarly mix a fraction of reference-ear noise into the target term to balance noise reduction and spatiality.

<a name="sec-5-5-1"></a>

#### 5.5.1 Multichannel Wiener Filtering and the Rank-1 Target Model

When mild target attenuation in noisy bins is acceptable for lower total error, the **Speech Distortion Weighted Multichannel Wiener Filter (SDW-MWF; [Doclo et al., *Speech Communication*, 2007](https://hal.science/hal-00499178v1/document))** avoids explicit steering vectors by using canonical unit selection vector $\vec e_r\in\mathbb R^{M\times 1}$ ($1$ in entry $r$, $0$ elsewhere) to target reference Mic $r$'s clean speech image $s_{\mathrm{ref}}=\vec e_r^H\vec s$.

Splitting total output as $\vec w^H\vec x=\vec w^H\vec s+\vec w^H\vec n$ gives target waveform error $\vec w^H\vec s-\vec e_r^H\vec s=(\vec w-\vec e_r)^H\vec s$, whose expectation expands directly into target distortion power $J_s$ and output noise power $J_n$:

$$\begin{aligned}
J_s&=\mathbb E\!\left[\bigl|(\vec w-\vec e_r)^H\vec s\bigr|^2\right]\\
&=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r),\\
J_n&=\mathbb E\!\left[|\vec w^H\vec n|^2\right]
=\vec w^H\mathbf R_{nn}\vec w.
\end{aligned}$$

Minimize the weighted cost $J(\vec w)=J_s+\mu J_n$ with $\mu>0$. Setting the Wirtinger gradient $\partial J/\partial\vec w^*=\mathbf R_{ss}(\vec w-\vec e_r)+\mu\mathbf R_{nn}\vec w$ to zero gives the following unique solution when $\mathbf R_{ss}+\mu\mathbf R_{nn}$ is invertible.

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

Setting $\mu=1$ under $\mathbb{E}[\vec s\vec n^H]=\mathbf 0$ recovers MMSE MWF. Values $\mu>1$ favor noise reduction, and $\mu<1$ favors fidelity. If $\mathbf R_{nn}\succ\mathbf 0$, then $\vec w_{\mathrm{SDW}}\to\vec 0$ as $\mu\to\infty$. A singular $\mathbf R_{nn}$ can preserve target components in its null space even when the sum in Eq. (5-13) is invertible. See [Appendix A E16-08](16_appendix-symbols-math.md#e16-08).

Under the **rank-$1$ target model** $\mathbf R_{ss}=\phi_s\vec a\vec a^H$ with $a_r=1$, we have $\mathbf R_{ss}\vec e_r=\phi_s\vec a$. The MVDR factorization below also requires $\mathbf R_{nn}\succ\mathbf 0$.

Applying Sherman–Morrison ([Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4)) to $(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}$ then factors Eq. (5-13) into MVDR cascaded with a scalar Wiener post-filter ([Grimm et al., 2016](https://doi.org/10.1186/s13634-016-0375-6)):

$$\begin{aligned}
&(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}\phi_s\vec a\\
&\quad=\Biggl(\frac{1}{\mu}\mathbf R_{nn}^{-1}\\
&\qquad-\frac{\frac{\phi_s}{\mu^2}\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{1+\frac{\phi_s}{\mu}q}\Biggr)\phi_s\vec a\\
&\quad=\left(\frac{\phi_s}{\mu}-\frac{\frac{\phi_s^2}{\mu^2}q}{1+\frac{\phi_s}{\mu}q}\right)\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s}{\mu}\!\left(1-\frac{\phi_s q}{\mu+\phi_s q}\right)\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s}{\mu+\phi_s q}\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s q}{\mu+\phi_s q}\cdot\frac{\mathbf R_{nn}^{-1}\vec a}{q},
\end{aligned}$$

that is,

$$\begin{aligned}
q&=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\\
\vec w_{\mathrm{SDW}}&=G_\mu\vec w_{\mathrm{MVDR}}.
\end{aligned}\tag{5-14}$$

Because MVDR keeps output target power at $\phi_s|\vec w_{\mathrm{MVDR}}^H\vec a|^2=\phi_s$ while cutting residual noise power to $1/q$, their ratio $\xi_{\mathrm{out}}=\phi_s/(1/q)=\phi_s q$ is precisely the MVDR output a priori SNR, and $\mu\to 0^+$ smoothly drives $G_\mu\to 1$ back to distortionless MVDR. If strong reverberation raises the target covariance rank above one, the scalar factorization in Eq. (5-14) and the trace shortcut lose their rank-$1$ premise. Use the general form in Eq. (5-13) (see [E05-11](#e05-11)).

![Figure 146: Decomposition of SDW-MWF into MVDR cascaded with a scalar Wiener post-filter and the μ trade-off](../figures_en/fig146_sdw_mwf_decomposition.png)

**How to read Figure 146 and the $\mu=0.1/1/10$ trade-off**: Panel `(a)` follows the input vector $\vec x(k,\ell)$ from Eq. (5-1) and scalar gain $G_\mu$ from Eq. (5-14), splitting rank-$1$ SDW-MWF into a distortionless MVDR spatial stage followed by scalar Wiener gain $G_\mu=\xi_{\mathrm{out}}/(\mu+\xi_{\mathrm{out}})$. Panel `(b)` plots total noise reduction against the speech distortion index displayed in percent (`%`, i.e., $100\times|1-G_\mu|^2\%$), marking $\mu=0, 0.1, 1, 10$ along the Pareto frontier. The table below compares three settings at $\xi_{\mathrm{out}}=1$ ($0\ \mathrm{dB}$) and $\xi_{\mathrm{out}}=4$ ($+6.02\ \mathrm{dB}$):

| Trade-Off $\mu$ | Gain $G_\mu$ at $\xi_{\mathrm{out}}=1$ ($0\ \mathrm{dB}$) | Gain $G_\mu$ at $\xi_{\mathrm{out}}=4$ ($+6\ \mathrm{dB}$) | Fidelity vs. Noise-Reduction Profile |
|---:|---:|---:|---|
| $0.1$ | $0.9091$ ($-0.83\ \mathrm{dB}$) | $0.9756$ ($-0.21\ \mathrm{dB}$) | Fidelity-first; hugs distortionless MVDR with gentle noisy-bin attenuation |
| $1.0$ | $0.5000$ ($-6.02\ \mathrm{dB}$) | $0.8000$ ($-1.94\ \mathrm{dB}$) | Standard MMSE MWF; balanced trade-off between speech distortion and noise |
| $10.0$ | $0.0909$ ($-20.83\ \mathrm{dB}$) | $0.2857$ ($-10.88\ \mathrm{dB}$) | Aggressive denoising; heavily attenuates noisy bins, risking dry or muffled speech |

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost Beamformer: Time-Domain Constrained Updates [★★ Advanced]

When hardware latency budgets forbid long-window STFT framing, the **Frost algorithm ([Frost, *Proc. IEEE*, 1972](https://doi.org/10.1109/PROC.1972.8817))** solves time-domain LCMV online across $J$-tap FIR filters per channel. Using complex conjugation to unify real and complex baseband/subband forms, stack $M$ channels across $J$ tap instants into $\vec w[l],\vec x[l]\in\mathbb C^{MJ}$ with output $y[l]=\vec w^H[l]\vec x[l]$.

After broadband coarse and fractional-delay pre-alignment (Farrow or windowed $\operatorname{sinc}$ FIR) aligns the target across sensors, every microphone sees the identical target sample $s[l-j]$ at tap $j$, so the $M$-channel weighted sum at tap $j$ equals $\bigl(\sum_{m=1}^M w_{m,j}^*\bigr)s[l-j]=f_j^* s[l-j]$. Fixing each tap slice sum to $f_j$ therefore locks the array into a fixed single-channel FIR response for the target while letting per-channel weights adapt freely against interference, defining the $MJ\times J$ block-diagonal constraint matrix:

$$\begin{aligned}
\mathbf C&=\operatorname{blockdiag}(\vec 1_M,\ldots,\vec 1_M)
=\mathbf I_J\otimes\vec 1_M\in\mathbb R^{MJ\times J},\\
\mathbf C^H\vec w&=\vec f.
\end{aligned}$$

Define minimum-norm quiescent solution $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ and orthogonal nullspace projector $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$, which satisfy $\mathbf P^H=\mathbf P$, $\mathbf P^2=\mathbf P$, $\mathbf C^H\mathbf P=\mathbf 0$, and $\mathbf C^H\vec w_q=\vec f$.

Each Frost iteration takes an unconstrained gradient step followed by full re-projection to stop finite-precision drift (writing step size $\mu_{\mathrm{step}}>0$ to distinguish it from §5.5.1's $\mu$):

$$\begin{aligned}
\vec v[l]&=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\\
\vec w[l+1]&=\mathbf P\vec v[l]+\vec w_q.
\end{aligned}\tag{5-15}$$

**Mean-convergence step-size bound**: Let $\vec w_{\mathrm{opt}}$ be the LCMV optimum, satisfying $\mathbf P\vec w_{\mathrm{opt}}+\vec w_q=\vec w_{\mathrm{opt}}$ and $\mathbf P\mathbf R_{xx}\vec w_{\mathrm{opt}}=\mathbf P\mathbf C\vec\lambda=\vec 0$. Defining mean weight error $\vec v_e[l]=\mathbb{E}[\vec w[l]]-\vec w_{\mathrm{opt}}$ (in the nullspace, so $\mathbf P\vec v_e[l]=\vec v_e[l]$), taking expectations of Eq. (5-15) under the standard independence assumption and substituting $\mathbb{E}[\vec w[l]]=\vec w_{\mathrm{opt}}+\vec v_e[l]$ cancels $\mathbf P\mathbf R_{xx}\vec w_{\mathrm{opt}}=\vec 0$:

$$\begin{aligned}
\vec v_e[l+1]&=\mathbf P(\mathbf I-\mu_{\mathrm{step}}\mathbf R_{xx})\vec v_e[l]\\
&=(\mathbf P-\mu_{\mathrm{step}}\mathbf P\mathbf R_{xx}\mathbf P)\vec v_e[l],\\
0&<\mu_{\mathrm{step}}<\frac{2}{\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)}.
\end{aligned}$$

Assuming $\mathbf R_{xx}\succ\mathbf 0$, every eigenmode in the constraint nullspace has $\lambda_k(\mathbf P\mathbf R_{xx}\mathbf P)>0$ and contracts as $(1-\mu_{\mathrm{step}}\lambda_k)^l$, so mean convergence across all nullspace modes ($|1-\mu_{\mathrm{step}}\lambda_k|<1$) holds if and only if $\mu_{\mathrm{step}}$ obeys the bound above.

Single-step real and complex constraint checks appear in [E05-06](#e05-06). Frost projection and the Generalized Sidelobe Canceler (GSC) below compare as follows:

| Aspect | Frost (1972) | GSC |
|---|---|---|
| Domain & constraint mechanism | Time-domain FIR (or complex subband), re-projects onto hyperplane via $\mathbf P$ every step | Frequency or time domain; fixed upper branch + blocking matrix reduces to unconstrained problem |
| Adaptive algorithm | Projected LMS (step bounded by $2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$) | Lower branch freely plugs in NLMS, APA, or RLS |
| Mismatch risk | Off-aligned target leaks into LMS | Target leaks into lower blocking branch, triggering self-cancellation |
| Latency components | No STFT frame wait, but includes pre-alignment, FIR group delay, and DMA buffers | Frequency-domain version adds STFT window and hop latency |

<a name="sec-5-6"></a>

### 5.6 Generalized Sidelobe Canceler (GSC): Adaptive Cancellation Under Constraints

The **Generalized Sidelobe Canceler (GSC; [Griffiths and Jim, *IEEE TAP*, 1982](https://doi.org/10.1109/TAP.1982.1142739))** explicitly splits Frost's orthogonal decomposition into two parallel upper and lower paths. Think of GSC as a spatial active-noise-canceling headphone: the upper branch acts as the main pickup carrying target speech plus sidelobe interference, while the lower branch acts like an exterior reference mic whose blocking matrix strips out target speech, leaving a clean interference sample that an adaptive filter shapes into an exact replica to subtract away.

![Figure 17 GSC architecture](../figures_en/fig17_gsc.png)

**How to read Figure 17**: Solid black arrows trace the live audio path at frame $\ell$. Input $\vec x[\ell]$ feeds fixed quiescent branch $\vec w_q^H$ ($\vec w_q^H\vec a=1$) to form target-plus-sidelobe reference $d[\ell]$ ($s+i$), while the lower path passes through blocking matrix $\mathbf B^H$ ($\mathbf B^H\vec a=\vec 0$) to strip target speech into an $(M-K_c)$-dimensional interference reference $\vec u[\ell]$ (pure $i$), filtered by $\vec h^H[\ell]$ into $z[\ell]$ and subtracted to yield a priori residual $e[\ell]=d[\ell]-z[\ell]\approx s$.

Upper-left dashed orange lines show geometric configuration flow, and lower dashed purple arrows show causal "emit $e[\ell]$ first, update $\vec h[\ell+1]$ afterward" feedback.

**Structural distortionless identity and three blocking-matrix constructions**: For full-column-rank $\mathbf C\in\mathbb C^{M\times K_c}$ with $\mathbf C^H\vec w_q=\vec f$ and full-column-rank $\mathbf B\in\mathbb C^{M\times(M-K_c)}$ obeying $\mathbf C^H\mathbf B=\mathbf 0$, the composite weight satisfies the constraints identically for **every finite** $\vec h$:

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\\
e&=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\\
\mathbf C^H\vec w&=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

Three constructions of $\mathbf B$ dominate practice: (i) **pre-aligned adjacent differencing $\mathbf B_{\mathrm{diff}}$** (real bidiagonal $\pm 1$, zero complex multiplies, slightly higher condition number from non-orthogonal columns); (ii) **trailing $M-K_c$ columns of unitary QR decomposition** ($\mathbf B=\mathbf Q_2$, supporting arbitrary multi-constraints with $\mathbf B^H\mathbf B=\mathbf I$); and (iii) **Adaptive Blocking Matrix (ABM)**, which tracks room RTF during high-SPP target frames to remove early reflections while freezing during interference frames so $\vec h$ can adapt.

#### Worked Example 5-3: How GSC Subtracts an Interference Replica

**Inputs and convention**: Half-wavelength $2$-mic ULA, target at $0^\circ$ ($\vec a_0=[1,1]^\top$), interferer at $60^\circ$ ($\psi_{60}=\frac{\sqrt 3}{2}\pi\approx 2.7207\ \mathrm{rad}$, $\vec a_{60}\approx[1,-0.9127+0.4086\mathrm{j}]^\top$). Take $\vec w_q=[0.5,0.5]^\top$ and $\mathbf B=[1,-1]^\top$, reducing the lower branch to a single complex scalar $h$.

1. **Upper-branch interference leakage**: $g_u=\vec w_q^H\vec a_{60}\approx 0.0436+0.2043\mathrm{j}$ ($|g_u|\approx 0.2089\leftrightarrow -13.60\ \mathrm{dB}$).
2. **Lower-branch target blocking and interference pickup**: $\mathbf B^H\vec a_0=0$, while $g_\ell=\mathbf B^H\vec a_{60}\approx 1.9127-0.4086\mathrm{j}$ ($|g_\ell|\approx 1.9559$, yielding a clean high-SIR interference reference).
3. **Single-frame ledger ($s=1,i=1$)**: $\vec x\approx[2.0000,\,0.0873+0.4086\mathrm{j}]^\top$, giving $d\approx 1.0436+0.2043\mathrm{j}$ and $u\approx 1.9127-0.4086\mathrm{j}$.
4. **Population MMSE solution**: under exact target blocking ($\mathbf B^H\vec a_0=0$), the lower branch carries only interference $u=g_\ell i$ while $d=s+g_u i$; with zero-mean uncorrelated target and interferer ($\mathbb{E}[is^*]=0$), cross-correlation $\mathbb E[ud^*]=g_\ell g_u^*\mathbb E[|i|^2]$ and variance $\mathbb E[|u|^2]=|g_\ell|^2\mathbb E[|i|^2]$ give $h_{\mathrm{opt}}=g_\ell g_u^*/|g_\ell|^2=g_u^*/g_\ell^*$, and conjugating both sides gives $h_{\mathrm{opt}}^*=g_u/g_\ell$:

$$\begin{aligned}
h_{\mathrm{opt}}&=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*},\\
h_{\mathrm{opt}}^*&=\frac{g_u}{g_\ell}\approx +0.1068\mathrm{j}\\
&\implies h_{\mathrm{opt}}\approx -0.1068\mathrm{j}.
\end{aligned}\tag{5-17}$$

Check cancellation: $h_{\mathrm{opt}}^*u\approx 0.0436+0.2043\mathrm{j}\implies e=d-h_{\mathrm{opt}}^*u=1.0000=s$. Avoid forcing single-frame zeroing $h^*=d/u$, which annihilates target and interferer alike (see [E05-05](#e05-05)).

5. **Online complex NLMS approximation**: at frame $l$, compute a priori residual $e_l=d_l-h_l^*u_l$, then take an unconstrained update (step size $0<\mu_{\mathrm{step}}<2$):

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

Check conjugation: expanding $|e_l|^2=(d_l-h_l^*u_l)(d_l^*-h_l u_l^*)$, Wirtinger differentiation ([Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1)) yields $\partial|e_l|^2/\partial h_l^*=-u_l e_l^*$, so the negative conjugate-gradient descent increment is $+u_l e_l^*$.

6. **Quantitative target-leakage diagnosis**: if the talker drifts to $\theta=2^\circ$, the lower branch leaks $\mathbf B^H\vec a(2^\circ)=1-e^{+\mathrm{j}\pi\sin 2^\circ}\approx 0.0060-0.1094\mathrm{j}$ ($\approx 1.2\%$ power ratio). Without freezing adaptation during target speech, NLMS drives $|h|$ toward $\approx 9.1$ and cancels the desired voice to silence (audio comparison in [E05-10](#e05-10)). Practical GSCs pair three safeguards: (i) freeze or shrink step size at high SPP; (ii) bound weight norm (leaky NLMS or spherical projection); (iii) employ an ABM.

**Forward proof of GSC equivalence to LCMV and MVDR** ([Breed and Strauss, *IEEE SPL*, 2002](https://doi.org/10.1109/LSP.2002.800506)): Three steps show how GSC converts constrained minimization losslessly into unconstrained Wiener filtering matching Eq. (5-11) element for element.

**Step 1: Affine-subspace surjectivity and unconstrained Wiener equation.** Take any feasible weight obeying $\mathbf C^H\vec w=\vec f$. Then $\vec w_q-\vec w$ satisfies $\mathbf C^H(\vec w_q-\vec w)=\vec 0$ and lies in the $(M-K_c)$-dimensional nullspace $\mathcal N(\mathbf C^H)$. Because full-column-rank $\mathbf B$ obeys $\mathbf C^H\mathbf B=\mathbf 0$, its columns span all of $\mathcal N(\mathbf C^H)$, guaranteeing a unique unconstrained $\vec h\in\mathbb C^{M-K_c}$ with $\vec w=\vec w_q-\mathbf B\vec h$.

Writing $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B$ and $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q$, setting the unconstrained Wirtinger gradient of residual power $J(\vec h)$ to zero yields:

$$\begin{aligned}
\mathbf C^H(\vec w_q-\vec w)&=\vec 0
\iff \exists!\,\vec h\in\mathbb C^{M-K_c}:\;\vec w=\vec w_q-\mathbf B\vec h,\\
J(\vec h)&=\mathbb E[|d-\vec h^H\vec u|^2]\\
&=\mathbb E[|d|^2]-\vec h^H\vec r_{ud}-\vec r_{ud}^H\vec h+\vec h^H\mathbf R_{uu}\vec h,\\
\frac{\partial J}{\partial\vec h^*}&=\mathbf R_{uu}\vec h-\vec r_{ud}=\vec 0
\implies\vec h_{\mathrm{opt}}=\mathbf R_{uu}^{-1}\vec r_{ud}.
\end{aligned}$$

**Step 2: Forward verification of two projection identities.** For $\mathbf R_{nn}\succ\mathbf 0$, substitute $\vec h_{\mathrm{opt}}=\mathbf R_{uu}^{-1}\vec r_{ud}$ into $\vec w_{\mathrm{GSC}}=\vec w_q-\mathbf B\vec h_{\mathrm{opt}}$, and left-multiply both $\vec w_{\mathrm{GSC}}$ and Eq. (5-11) $\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f$ by $\mathbf C^H$ and $\mathbf B^H\mathbf R_{nn}$:

$$\begin{aligned}
\mathbf C^H\vec w_{\mathrm{GSC}}
&=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h_{\mathrm{opt}}\\
&=\vec f=\mathbf C^H\vec w_{\mathrm{LCMV}},\\
\mathbf B^H\mathbf R_{nn}\vec w_{\mathrm{GSC}}
&=\vec r_{ud}-\mathbf R_{uu}\mathbf R_{uu}^{-1}\vec r_{ud}=\vec 0,\\
\mathbf B^H\mathbf R_{nn}\vec w_{\mathrm{LCMV}}
&=(\mathbf B^H\mathbf C)\mathbf G^{-1}\vec f=\vec 0.
\end{aligned}$$

**Step 3: Nonsingularity and the MVDR special case.** Stacking both identities gives $[\mathbf C,\,\mathbf R_{nn}\mathbf B]^H(\vec w_{\mathrm{GSC}}-\vec w_{\mathrm{LCMV}})=\vec 0$. If $\mathbf C\vec\alpha+\mathbf R_{nn}\mathbf B\vec\beta=\vec 0$, left-multiplying by $\mathbf B^H$ and using $\mathbf B^H\mathbf C=\mathbf 0$ yields $(\mathbf B^H\mathbf R_{nn}\mathbf B)\vec\beta=\vec 0$.

Since $\mathbf B^H\mathbf R_{nn}\mathbf B\succ\mathbf 0$, $\vec\beta=\vec 0$, and full column rank of $\mathbf C$ forces $\vec\alpha=\vec 0$, so $[\mathbf C,\,\mathbf R_{nn}\mathbf B]$ is invertible and $\vec w_{\mathrm{GSC}}=\vec w_{\mathrm{LCMV}}$ identically. In the special case of a single distortionless constraint ($K_c=1$, $\mathbf C=\vec a$, $\vec f=1$), Eq. (5-11) reduces to Eq. (5-9), so a single-constraint full-nullspace GSC converges element for element to **MVDR**.

<a name="sec-5-7"></a>

### 5.7 Post-Filtering

Limited by sensor count and low-frequency aperture, spatial beamformers still leave residual diffuse noise, late reverberation, and sidelobe interference. **Post-filtering** follows the beamformer output, estimating residual noise power per time–frequency bin and applying a nonnegative real spectral gain. Three classical approaches progress along noise-correlation assumptions and perceptual criteria:

| Classical Route | Key Papers | Core Assumption & Noise Estimator | Strengths & Failure Boundaries |
|---|---|---|---|
| **Zelinski Cross-Spectral** | [Zelinski, *ICASSP*, 1988](https://doi.org/10.1109/ICASSP.1988.197172); [Li and Akagi, *IWAENC*, 2005](https://www.iwaenc.org/proceedings/2005/papers/S02-05.pdf) | Aligned channels, uncorrelated noise; estimates $A-C$ and scales by $\|\vec w\|_2^2$ to output | Guaranteed $A-C\ge 0$ under uniform averaging ([E05-07](#e05-07)); underestimates correlated low-frequency noise; mismatch mimics noise |
| **McCowan Diffuse Correction** | [McCowan and Bourlard, *IEEE TSAP*, 2003](https://doi.org/10.1109/TSA.2003.818212) | Incorporates theoretical diffuse coherence $\Gamma_{ij}$ to isolate correlated noise | Fixes Zelinski's low-to-mid-band bias; unstable as $\Gamma_{ij}\to 1$ ($1-\Gamma_{ij}\to 0$), requiring denominator flooring ([E05-07](#e05-07)) |
| **LSA / OM-LSA** | [Ephraim and Malah, *TASSP*, 1985](https://doi.org/10.1109/TASSP.1985.1164550); [Cohen and Berdugo, *SP*, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf); [Habets and Cohen, 2006](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) | Minimizes log-magnitude MSE with per-bin speech presence probability $p_s$ | Matches logarithmic loudness and suppresses musical noise; relies on accurate MCRA tracking and SNR smoothing |

Modern implementations scale Zelinski's input noise estimate by beamformer white-noise gain energy $\|\vec w\|_2^2$ rather than using the original over-suppressing input ratio $C/A$ ($M\ge 2$):

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

The mechanism behind Eq. (5-19) is straightforward: for pre-aligned channel signals $x_i=s+n_i$ with zero-mean uncorrelated target and equal-variance uncorrelated noise of power $\phi_n$, auto-spectra equal $\Phi_{ii}=\mathbb E[|x_i|^2]=\phi_s+\phi_n$ while cross-spectra equal $\Phi_{ij}=\mathbb E[x_i x_j^*]=\phi_s$ ($i\ne j$). Subtracting eliminates unknown target power $\phi_s$ directly ($\Phi_{ii}-\Phi_{ij}=\phi_n$), averaging across all channels and pairs gives $\hat\phi_{n,\mathrm{in}}=A-C$, and multiplying by $\|\vec w\|_2^2$ scales uncorrelated noise to the beamformer output. When two aligned channels share known real diffuse coherence $\Gamma_{12}=\rho$, we have $\Phi_{ii}=\phi_s+\phi_n$ and $\operatorname{Re}\Phi_{12}=\phi_s+\rho\phi_n$, which solve directly to McCowan's two-mic correction $\hat\phi_{n,\mathrm{in}}=(A-C)/(1-\rho)$ (full derivation and $\rho\to 1$ instability in [E05-07](#e05-07)).

<a name="sec-5-7-1"></a>

#### 5.7.1 Per-Time-Frequency Speech Presence Probability (SPP) and MCRA

Unlike binary frame-level VAD, **Speech Presence Probability (SPP)** assigns a continuous soft probability to every time–frequency bin $(k,\ell)$. In code, keep two probabilities distinct: $p_n(k,\ell)$ gating recursive noise-spectrum updates, and posterior $p_s(k,\ell)$ blending log-domain enhancement gains. Note carefully: **$p_n(k,\ell)$ is still a speech presence probability (not a noise presence probability!)**—the subscript $n$ only indicates that it gates the noise-PSD update, so $p_n\to 1$ during strong speech and $p_n\to 0$ during pure noise; avoid swapping $p_n$ and $1-p_n$ in implementation.

To track slowly varying background noise without waiting for long pauses, **Minima Controlled Recursive Averaging (MCRA; [Cohen and Berdugo, *IEEE SPL*, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf))** tracks the local sliding-window minimum of smoothed power per bin, derives update probability $p_n(k,\ell)$ from the smoothed-to-minimum ratio, and modulates the output residual noise PSD estimate $\hat\lambda_d(k,\ell)$ ([§5.4](#sec-5-4) uses $\sigma_n^2$ for the input spatially white noise variance at each microphone) via time-varying forgetting factor $\tilde\alpha_d(k,\ell)$:

$$\begin{aligned}
\tilde\alpha_d(k,\ell)&=\alpha_d+(1-\alpha_d)\,p_n(k,\ell),\\
\hat\lambda_d(k,\ell+1)&=\tilde\alpha_d(k,\ell)\hat\lambda_d(k,\ell)\\
&\quad+\big(1-\tilde\alpha_d(k,\ell)\big)|Y(k,\ell)|^2.
\end{aligned}\tag{5-20}$$

Here $\alpha_d\in(0,1)$ is the base smoothing constant: during active speech ($p_n\to 1$), $\tilde\alpha_d\to 1$ freezes the noise template; in noise-only bins ($p_n\to 0$), $\tilde\alpha_d\to\alpha_d$ tracks new noise levels rapidly. **IMCRA ([Cohen, *IEEE TSAP*, 2003](https://israelcohen.com/wp-content/uploads/2018/05/SAP_Sep2003.pdf))** adds a two-pass coarse screen to sharpen weak speech-edge tracking. Frame-aligned $1-p_n(k,\ell)$ can also feed back to gate upstream GSC step sizes and MVDR noise-covariance updates.

<a name="sec-5-7-2"></a>

#### 5.7.2 Wiener, LSA, and OM-LSA Post-Filtering (with Figure 51)

Given beamformer output $Y(k,\ell)=\vec w^H\vec x=S+N$ (with zero-mean uncorrelated $S$ and $N$), residual noise PSD estimate $\hat\lambda_d$ (from $\vec w^H\hat{\mathbf R}_{nn}\vec w$ or MCRA tracking), and total power $\Phi_{yy}=\phi_s+\hat\lambda_d$, minimizing single-channel MSE $\mathbb E[|S-GY|^2]=\phi_s(1-G)^2+\hat\lambda_d G^2$ over real gain $G$ yields the ideal Wiener gain $G=\frac{\phi_s}{\phi_s+\hat\lambda_d}=1-\frac{\hat\lambda_d}{\Phi_{yy}}$. Adding gain floor $G_{\min}\in(0,1)$ produces single-channel real Wiener post-filtering:

$$\begin{aligned}
r&=\hat\lambda_d/\Phi_{yy},\qquad
G=\max(1-r,G_{\min}),\qquad
\hat S=GY.
\end{aligned}\tag{5-21}$$

Protect the denominator with a positive power floor if $\Phi_{yy}$ can be zero. For example, the [Wiener gain implementation](../codes/chapters/ch05/core/beamforming.py) divides by $\max(\Phi_{yy},\varepsilon)$. The gain floor $G_{\min}$ applies after division, so a silent bin can still produce $0/0$ if only the gain is floored.

For an ideal rank-$1$ target and consistent statistics, MVDR followed by the Wiener gain in Eq. (5-21) equals standard MWF ($\mu=1$ in Eq. (5-14)) when neither floor affects the result. For example, if total beamformer output power is $0.505$ and noise power is $0.5$, the Wiener gain is about $0.00990$. Setting $G_{\min}=0.1$ makes the cascade apply a gain of $0.1$, above the standard MWF gain. The cascade lets each stage be tuned separately. Full-rank SDW-MWF avoids explicit steering vectors.

Moving to the log-spectral amplitude criterion, define per-bin **a priori SNR** $\xi(k,\ell)=\phi_s(k,\ell)/\hat\lambda_d(k,\ell)$, **a posteriori SNR** $\gamma(k,\ell)=|Y(k,\ell)|^2/\hat\lambda_d(k,\ell)$, and combined variable $\nu=\frac{\xi}{1+\xi}\gamma$. Keep the two SNRs distinct: a posteriori SNR $\gamma$ is the directly observed ratio of noisy bin energy to noise floor in the current frame, whereas a priori SNR $\xi$ is the true clean-speech-to-noise power ratio, which cannot be observed directly and must be tracked smoothly via the decision-directed recursion below.

Under circular complex Gaussian speech presence ($H_1$), Ephraim–Malah (1985) minimized $\mathbb{E}[(\ln|S|-\ln|\hat S|)^2\mid Y,H_1]$ to obtain **conditional LSA gain $G_{H_1}$**, paired with **Decision-Directed (DD) a priori SNR recursion** (typical $\alpha_{\mathrm{DD}}\in[0.95,0.98]$):

$$\begin{aligned}
G_{H_1}&=\frac{\xi}{1+\xi}\exp\!\left(\frac{1}{2}E_1(\nu)\right),\\
E_1(\nu)&=\int_\nu^\infty\frac{e^{-t}}{t}\,\mathrm{d}t,\\
\hat\xi(k,\ell)&=\alpha_{\mathrm{DD}}\frac{|G(k,\ell-1)Y(k,\ell-1)|^2}{\hat\lambda_d(k,\ell-1)}\\
&\quad +(1-\alpha_{\mathrm{DD}})\max\!\big(\gamma(k,\ell)-1,\,0\big).
\end{aligned}\tag{5-22}$$

Evaluating $E_1(\nu)$ requires $\nu>0$, and the SNR formulas need a positive floor for the noise power denominator. Handle zero input explicitly or guard zero and very small SNRs before computing the exponential integral. The $\gamma=0$ point in Figure 51 uses a fixed $G_{H_1}$ and illustrates the posterior probability at that boundary.

Combine speech-absent hypothesis $H_0: Y\sim\mathcal{CN}(0,\hat\lambda_d)$ (prior absence probability $q_0=P(H_0)\in(0,1)$, floor gain $G_{\min}$) and speech-present hypothesis $H_1: Y\sim\mathcal{CN}(0,\hat\lambda_d+\phi_s)$ (conditional gain $G_{H_1}$). Substituting the circular complex Gaussian density $f(Y;\sigma^2)=\frac{1}{\pi\sigma^2}\exp(-|Y|^2/\sigma^2)$ reduces the likelihood ratio $\Lambda=f_0(Y)/f_1(Y)$ to

$$\begin{aligned}
\Lambda=\frac{f_0(Y)}{f_1(Y)}
&=\frac{\hat\lambda_d+\phi_s}{\hat\lambda_d}\\
&\quad\times\exp\!\left[-|Y|^2\left(\frac{1}{\hat\lambda_d}-\frac{1}{\hat\lambda_d+\phi_s}\right)\right]\\
&=(1+\xi)\exp\!\left(-\gamma\frac{\xi}{1+\xi}\right).
\end{aligned}$$

Dividing numerator and denominator of Bayes' rule by $(1-q_0)f_1(Y)$ gives posterior $p_s=P(H_1\mid Y)=\frac{(1-q_0)f_1(Y)}{(1-q_0)f_1(Y)+q_0 f_0(Y)}=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1}$. Minimizing unconditional log-magnitude MSE $\mathbb{E}[(\ln|S|-\ln|\hat S|)^2\mid Y]$ formally yields $p_s\mathbb{E}[\ln|S|\mid Y,H_1]+(1-p_s)\mathbb{E}[\ln|S|\mid Y,H_0]$.

Because $S=0$ under $H_0$ sends unconstrained $\ln|S|\to-\infty$, OM-LSA enforces floor gain $G_{H_0}=G_{\min}$, replacing the $H_0$ term with $\ln(G_{\min}|Y|)$. Rearranging to $\ln G=p_s\ln G_{H_1}+(1-p_s)\ln G_{\min}$ and exponentiating gives the **OM-LSA geometric gain combination** (Cohen and Berdugo, 2001):

$$\begin{aligned}
\Lambda&=(1+\xi)\exp\!\left(-\frac{\gamma\xi}{1+\xi}\right),\qquad
p_s=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1},\\
G&=G_{H_1}^{p_s}G_{\min}^{1-p_s}.
\end{aligned}\tag{5-23}$$

**Hand check and Figure 51 interpretation**: At $\xi=3$, $\gamma=4$, we obtain $\nu=3$ and $\Lambda=4e^{-3}\approx 0.199148$ (Eq. (5-22) gives $E_1(3)\approx 0.01305\implies G_{H_1}\approx 0.7549$).

To isolate probability blending purely, Figure 51 fixes $G_{H_1}=0.8$ and $G_{\min}=0.1$: at $q_0=0.5$, $p_s\approx 0.833925$ and $G\approx 0.566382$; when the prior favors speech ($q_0=0.2$), the same $\gamma=4$ lifts $p_s\approx 0.952574$ and $G\approx 0.724870$.

![Figure 51 Prior, posterior speech presence probability, and conditional gain combination](../figures_en/fig51_omlsa_probability.png)

**How to read Figure 51**: The horizontal axis plots a posteriori SNR $\gamma=|Y|^2/\hat\lambda_d\in[0,10]$, with vertical dotted lines and dots marking the $\gamma=4$ hand check. Left panel `(a)` shows that $p_s$ remains nonzero even at $\gamma=0$ (a complex Gaussian speech phasor can pass near zero) and saturates toward $1$ for $\gamma>6$.

Right panel `(b)` contrasts Eq. (5-23)'s geometric blend (solid/dash-dot) against same-weight arithmetic blending $p_s G_{H_1}+(1-p_s)G_{\min}$ (dashed blue). By weighted AM–GM, geometric blending never exceeds arithmetic blending (strictly lower whenever $0<p_s<1$ and $G_{H_1}\ne G_{\min}$, merging at the endpoints), pulling low-to-mid-SNR transitions smoothly toward $G_{\min}$ to curb isolated noise spikes (in live OM-LSA, $G_{H_1}(\xi,\gamma)$ also adapts with $\gamma$).

<a name="sec-5-7-3"></a>

#### 5.7.3 Musical Noise and Three Tuning Parameters

Large variance in short-time noise periodograms causes instantaneous per-bin gains to fluctuate wildly, leaving isolated narrowband spectral peaks that invert into harsh warbling tones called **musical noise**. Practical tuning balances three knobs:

- **Moderate gain floor $G_{\min}$** (e.g., $-12\ \mathrm{dB}$): masks isolated spikes under a smooth residual floor;
- **Decision-directed smoothing $\alpha_{\mathrm{DD}}$** (Eq. 5-22): suppresses a priori SNR jitter, though excessive values smear unvoiced onsets;
- **Over-subtraction factor $\alpha_{\mathrm{os}}>1$**: replaces Eq. (5-21) with $1-\alpha_{\mathrm{os}}r$, suppressing noise more aggressively while risking consonant erosion.

#### Worked Example 5-4: Residual Noise Spectral Estimation and Per-Bin Gain

**Inputs and convention**: Three aligned microphones, target power $\phi_s=3$, true noise covariance $\mathbf R_{nn}=0.7\mathbf I+0.3\vec 1\vec 1^\top$, equal-weight beamformer $\vec w=\vec 1/3$, $G_{\min}=0$.

1. **True beamformer output and ideal Wiener gain**: input auto-spectra $\Phi_{ii}=4$, cross-spectra $\Phi_{ij}=3.3$; true output noise $\Phi_{n,\mathrm{out}}=\vec w^H\mathbf R_{nn}\vec w=(3+6\times 0.3)/9=8/15\approx 0.5333$, total output power $\Phi_{yy}=3+8/15=53/15$, yielding true optimal gain $G_{\mathrm{true}}=1-(8/15)/(53/15)=45/53\approx 0.8491$.
2. **Zelinski bias when ignoring coherence**: Eq. (5-19) yields $\hat\phi_{n,\mathrm{in}}=4-3.3=0.7$ (positively correlated noise is mistaken for target), scaling to estimated output noise $0.7/3=7/30\approx 0.2333$ (less than half the truth) and over-generous gain $\hat G=1-(7/30)/(53/15)=99/106\approx 0.9340$, under-suppressing noise noticeably.

Multiplying a single time–frequency bin by real scalar $G$ does not alter that individual bin's narrowband SNR; however, assigning near-$1$ gain to high-SNR harmonics and near-$G_{\min}$ gain to noisy valleys substantially boosts overall broadband SNR integrated across frequency and time.

<a name="sec-5-8"></a>

### 5.8 Spherical-Harmonics Domain Beamforming: Spherical Array Example [★★★ Specialized]

This section develops spherical-harmonic beamforming. On a first reading, you can continue to §5.9 and return here for spherical arrays or the wearable systems in Chapter 14.

Spherical harmonics play the role of a **Fourier series on the sphere**. Just as sines and cosines describe a periodic curve, orthonormal surface modes describe a pressure pattern around a sphere. Order $l=0$ gives an omnidirectional monopole. Order $l=1$ has three dipole modes along $x,y,z$. Higher orders resolve finer angular structure.

Linear and planar arrays suffer effective aperture foreshortening when steered toward endfire or high elevation, widening their mainlobe and introducing mirror ambiguity. Achieving full-sphere 3D steering with an identical beam shape at every solid angle is most naturally formulated by projecting spherical surface pressure onto the orthonormal basis of **Spherical Harmonics (SH)**.

**Exact coordinate bridge** (matching [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) Eq. (18-1)): complex orthonormal harmonics $Y_l^m(\Omega)$ use colatitude $\vartheta\in[0,\pi]$ (downward from $+z$) and mathematical azimuth $\alpha\in[0,2\pi)$ (counterclockwise from $+x$ toward $+y$). This book's planar azimuth $\theta$ (clockwise from $+y$ toward $+x$) and elevation $\phi_{\mathrm{el}}$ map via $\alpha=(\pi/2-\theta)\bmod 2\pi$ and $\vartheta=\pi/2-\phi_{\mathrm{el}}$. When calling [SciPy `sph_harm_y(n, m, theta, phi)`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.sph_harm_y.html), parameter `n` corresponds to order $l$, `theta` expects colatitude $\vartheta$, and `phi` expects azimuth $\alpha$.

**Spherical expansion and rigid-sphere null elimination**: Let the sphere radius be **$R$** (radial coordinate $r$) and wavenumber $\kappa=2\pi f/c$. For a unit plane wave from solid angle $\Omega_s$, applying the plane-wave spherical-harmonic identity (**Jacobi–Anger expansion**, derived in [Appendix C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2)) yields the order-$N$ truncated SH expansion of surface pressure:

$$\begin{aligned}
\int_{S^2} Y_l^{m*}(\Omega)Y_p^q(\Omega)\,\mathrm{d}\Omega&=\delta_{lp}\delta_{mq},\\
p(\Omega)&\approx\sum_{l=0}^N\sum_{m=-l}^l p_{lm}Y_l^m(\Omega),\\
p_{lm}&=b_l(\kappa R)Y_l^{m*}(\Omega_s),\\
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l j_l(\kappa R).
\end{aligned}\tag{5-24}$$

**Term-by-term reading (Eq. 5-24)**:

- **$Y_l^m(\Omega)$** (order $l=0,\ldots,N$, degree $m=-l,\ldots,+l$): orthonormal complex surface basis functions on the unit sphere, with $2l+1$ modes at order $l$ and $(N+1)^2$ modes total up to order $N$;
- **$p_{lm}$**: complex modal coefficient projecting surface pressure $p(\Omega)$ onto $Y_l^m$, factoring into frequency/radius response $b_l(\kappa R)$ times pure source direction $Y_l^{m*}(\Omega_s)$;
- **$j_l(\kappa R)$**: $l$-th-order spherical Bessel function of the first kind, describing standing-wave radial amplitude on an acoustically transparent open sphere.

Stripping frequency and radius dependence yields pure directional modal coefficients $\varphi_{lm}=p_{lm}/b_l(\kappa R)\approx Y_l^{m*}(\Omega_s)$. As proved by the Wronskian identity in [Appendix C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2) Eq. (18-20) (visualized directly in [Appendix C §18.6.3 Figure 89](18_appendix-advanced-math.md#sec-18-6-3)), an **open sphere** develops standing-wave pressure nulls wherever $j_l(\kappa R)=0$—for example, at $R=4.2\ \mathrm{cm}$ the zeroth-order null $\kappa R=\pi$ strikes at $f=c/(2R)\approx 4083\ \mathrm{Hz}$.

Commercial spherical arrays (such as the $32$-mic Eigenmike) mount sensors flush on a solid **rigid sphere**. Under the $e^{+\mathrm{j}\omega t}$ convention, outgoing scattered waves take $l$-th-order spherical Hankel functions $h_l^{(2)}$, and enforcing zero normal velocity $\left.\frac{\partial p}{\partial r}\right|_{r=R}=0$ gives the radial filter, where the prime denotes differentiation with respect to the dimensionless argument $h_l^{(2)\prime}(\kappa R)\triangleq\left.\frac{\mathrm d h_l^{(2)}(z)}{\mathrm d z}\right|_{z=\kappa R}$:

$$b_l^{\mathrm{rigid}}(\kappa R)=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2 h_l^{(2)\prime}(\kappa R)}.$$

Its modulus stays strictly positive for all positive frequencies, eliminating open-sphere internal nulls while adding up to $+6\ \mathrm{dB}$ high-frequency baffle gain. In 2D, uniform circular arrays use phase-mode processing, where open-circle cylindrical Bessel nulls are mitigated by rigid cylindrical baffles or Concentric Circular Microphone Arrays (CCMA; [Huang, Chen, and Benesty, *IEEE/ACM TASLP*, 2018](https://doi.org/10.1109/TASLP.2018.2862826)).

**Axisymmetric SH beamforming and 3D rotation invariance**: Starting from radially equalized directional modes $\varphi_{lm}=Y_l^{m*}(\Omega_s)$, assign per-order real gains $c_l$ and conjugated steering weights $w_{lm}^*=c_l Y_l^m(\Omega_0)$ toward look direction $\Omega_0$. Summing over $m$ via the **Spherical Harmonics Addition Theorem** ([Appendix C §18.6.3 Eq. (18-21)](18_appendix-advanced-math.md#sec-18-6-3)) yields

$$\begin{aligned}
y(\Omega_0,\Omega_s)
&=\sum_{l=0}^{N}\sum_{m=-l}^{l} w_{lm}^*\,\varphi_{lm}\\
&=\sum_{l=0}^{N} c_l\sum_{m=-l}^{l} Y_l^m(\Omega_0)\,Y_l^{m*}(\Omega_s)\\
&=\sum_{l=0}^{N} c_l\,\frac{2l+1}{4\pi}\,P_l(\cos\Theta)\qquad
\bigl(\cos\Theta=\vec u_0^\top\vec u_s\bigr).
\end{aligned}$$

Because the response depends solely on angular separation $\Theta$ between $\Omega_0$ and $\Omega_s$, the beampattern is strictly **3D rotation-invariant**—maintaining identical beamwidth and sidelobes at every azimuth and elevation. Since $\sum_{l=0}^N(2l+1)=(N+1)^2$ and $P_l(1)=1$, choosing uniform order weights $c_l=\frac{4\pi}{(N+1)^2}$ guarantees unit on-axis gain $y(0)=1$ and attains maximum 3D spherical directivity $Q_{\max}=(N+1)^2$. This shares the exact algebraic root of §5.3's Uzkov theorem: matching truncation order $N$ to degree $M-1$ of an $M$-element line array ($M=N+1$) recovers the same Legendre weight sum $\sum_{l=0}^N(2l+1)=(N+1)^2$, except that a sphere attains this ceiling along every 3D direction rather than only at endfire.

At $N=1$, this sets $c_0=c_1=4\pi/4=\pi$; substituting $P_0(\cos\Theta)=1$ and $P_1(\cos\Theta)=\cos\Theta$ term by term yields $y(\Theta)=\pi\cdot\frac{1}{4\pi}\cdot 1+\pi\cdot\frac{3}{4\pi}\cos\Theta=\frac{1}{4}(1+3\cos\Theta)$—identical to §5.3.1 Eq. (5-7)'s $\alpha=1/3$ first-order hypercardioid, with a null at $109.47^\circ$ and $Q=(1+1)^2=4$ ($6.02\ \mathrm{dB}$) in every look direction (explaining why the rigid sphere outperforms the long linear array near endfire in §5.10.1).

**Minimal $N=1$ (4-mic) SH sampling matrix worked anchor**: On a discrete $M$-mic sphere, sensor pressures satisfy $\vec p=\mathbf Y\vec p_{\mathrm{lm}}$. Linearly recombining the $l=1$ conjugate pair $Y_1^{\pm 1}$ via $(Y_1^{-1}-Y_1^1)/\sqrt 2$ and $\mathrm j(Y_1^{-1}+Y_1^1)/\sqrt 2$ yields four real orthonormal modes $\bigl[\frac{1}{\sqrt{4\pi}},\,\sqrt{\frac{3}{4\pi}}x,\,\sqrt{\frac{3}{4\pi}}y,\,\sqrt{\frac{3}{4\pi}}z\bigr]$, where $(x,y,z)$ are the Cartesian coordinates of the unit sensor direction vector.

In First-Order Ambisonics (FOA; [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)), the standard **ACN channel order** lists these four modes for $(l,m)=(0,0),(1,-1),(1,0),(1,+1)$ as `[W, Y, Z, X]` (a column permutation that leaves orthogonality and condition number unchanged). Placing four microphones on regular-tetrahedron vertices $\vec u_q=(x_q,y_q,z_q)\in\frac{1}{\sqrt 3}\{(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)\}$ cancels $\sqrt 3$ with $1/\sqrt 3$ identically so every matrix entry becomes $\pm\frac{1}{\sqrt{4\pi}}$:

$$\begin{aligned}
\mathbf Y_{\mathrm{tet}}
&=\frac{1}{\sqrt{4\pi}}
\begin{bmatrix}
1 & 1 & 1 & 1\\
1 & 1 & -1 & -1\\
1 & -1 & 1 & -1\\
1 & -1 & -1 & 1
\end{bmatrix},\\
\mathbf Y_{\mathrm{tet}}^\top\mathbf Y_{\mathrm{tet}}
&=\frac{1}{\pi}\mathbf I_4.
\end{aligned}$$

All four columns are mutually orthogonal with equal norm, attaining optimal condition number $\kappa_2(\mathbf Y_{\mathrm{tet}})=1$ so a single transpose-scale $\hat{\vec p}_{\mathrm{lm}}=\pi\mathbf Y_{\mathrm{tet}}^\top\vec p$ cleanly isolates all four modes. By contrast, placing four microphones on the equator ($z_q\equiv 0$) zeroes column $4$, dropping rank to $3$ with a complete vertical blind spot (full singular-value comparison in [E05-09](#e05-09)).

**Low-frequency modal WNG cliff and Tikhonov radial inversion**: At low electrical sizes $\kappa R\ll 1$, small-argument asymptotics give $j_l(\kappa R)\sim\frac{(\kappa R)^l}{(2l+1)!!}$, where double factorial $(2l+1)!!=1\cdot 3\cdot 5\cdots(2l+1)$. Both open- and rigid-sphere modal weights decay as $\lvert b_l(\kappa R)\rvert\propto(\kappa R)^l$ (the rigid baffle adds only a constant factor $\frac{2l+1}{l+1}$ for $l\ge 1$). Direct inverse equalization $1/b_l(\kappa R)$ amplifies uncorrelated sensor white noise in order-$l$ modes as

$$\frac{1}{\lvert b_l(\kappa R)\rvert^2}=\mathcal O\!\left((\kappa R)^{-2l}\right),$$

creating a **$+6l\ \mathrm{dB/oct}$** noise cliff ($+18\ \mathrm{dB/oct}$ for $l=3$, $+24\ \mathrm{dB/oct}$ for $l=4$) analogous to §5.3.1's $N$-th-order DMA boost. Practical designs therefore apply **Tikhonov-regularized radial inversion** ([Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3)):

$$\begin{aligned}
d_l(\kappa R)&=\frac{b_l^*(\kappa R)}{\lvert b_l(\kappa R)\rvert^2+\beta^2},\\
|d_l(\kappa R)|&=\frac{|b_l|}{|b_l|^2+\beta^2}\le\frac{1}{2\beta}.
\end{aligned}$$

The gain ceiling $1/(2\beta)$ follows directly from AM–GM ($|b_l|^2+\beta^2\ge 2\beta|b_l|$), peaking at $|b_l(\kappa R)|=\beta$ and rolling smoothly back to $0$ as $|b_l|\to 0$. Choosing $\beta$ thus hard-caps peak radial boost (e.g., $\beta=0.05$ caps single-mode gain at $20\ \mathrm{dB}$, or $10\times$), paired with band-split unlocking once $\kappa R\gtrsim l$. Five implementation steps summarize spherical-harmonics beamforming:

1. **Select order and sensor count**: choose $N\approx\lceil\kappa_{\max}R\rceil$ and $M\ge(N+1)^2$; for example, $R=4.2\ \mathrm{cm}$ at $4\ \mathrm{kHz}$ gives $\kappa R\approx 3.08$, requiring $N=4$ and $M\ge 25$;
2. **Check sampling conditioning**: inspect the discrete sampling matrix $\mathbf Y$ condition number ([E05-09](#e05-09));
3. **Regularize radial inversion**: apply Tikhonov radial filter $d_l(\kappa R)$ to protect low-frequency WNG;
4. **Synthesize modal beams**: form beams in $\varphi_{lm}$ via Wigner-$D$ rotation or modal MVDR;
5. **Verify conventions end-to-end**: test Condon–Shortley signs and $(\vartheta,\alpha)$ mapping on synthetic plane waves.

One firm high-frequency boundary governs truncation: above $\kappa R>N$, unsampled harmonics of order $>N$ alias back into lower-order channels, degrading modal orthogonality and null depth. First-Order Ambisonics (FOA) ACN/SN3D conventions, A-to-B encoding, and head-tracked inverse rotation are detailed in [Chapter 14 §§14.2–14.4](14_spatial-wearable-arrays.md#sec-14-2).

<a name="sec-5-9"></a>

### 5.9 Deep Neural Network (DNN) Beamforming

Classical adaptive beamformers struggle most to estimate $\mathbf R_{nn}$ and $\mathbf R_{ss}$ stably under nonstationary strong noise and overlapping speech. **Mask-based statistical hybrid beamforming** splits the job cleanly: instead of letting a neural network overwrite waveforms directly—which risks nonlinear distortion and ASR mismatch—the network acts strictly as an "intelligent time–frequency labeler" predicting real nonnegative masks $m_s(k,\ell), m_n(k,\ell)\in[0,1]$ that score how speech-like or noise-like each bin is, while linear analytical MVDR executes the actual spatial denoising with low distortion.

MVDR enforces unit response for a specified steering vector. If the actual target transfer function differs, the beamformer can attenuate the target.

![Figure 97 Neural time–frequency mask-guided analytical beamforming (hybrid architecture bridge)](../figures_en/fig97_mask_guided_beamforming.png)

**How to read Figure 97**: The diagram separates two distinct paths. The upper blue dashed branch is a **nonlinear statistical side-path**: the network predicts target and noise masks $m_s(k,\ell), m_n(k,\ell)$ from multichannel STFT features $\vec x(k,\ell)$, accumulates spatial covariances $\hat{\mathbf R}_{ss}(k)$ and $\hat{\mathbf R}_{nn}(k)$, and solves analytically for complex weights $\vec w(k)$.

The lower green branch applies the estimated weights to the original multichannel complex spectrum and reconstructs the output estimate $\hat s[n]$ by inverse STFT. For fixed weights, $\vec w^H\vec x$ is linear in its input.

When the masks are estimated from the recording, changing the input can also change the weights, so the complete system need not obey superposition. Evaluate target response, perceptual quality, and downstream recognition error on the same recordings.

At fixed bin $k$, defining class $c\in\{s,n\}$ mask weight sum $W_c=\sum_\ell m_{c,\ell}$ and floor $\epsilon>0$, the batch mask-weighted Spatial Covariance Matrix (SCM) is

$$\begin{aligned}
D_c&=\max(W_c,\epsilon),\\
\mathbf Q_c&=\sum_\ell m_{c,\ell}\vec x_\ell\vec x_\ell^H,\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.
\end{aligned}\tag{5-25}$$

Masks must be real nonnegative scalars to guarantee Hermitian positive semidefiniteness of $\hat{\mathbf R}_{cc}$ ([E05-12](#e05-12) tests negative masks and effective sample size $N_{\mathrm{eff}}$). Real-time streaming calls replace batch summation with causal forgetting-factor recursion ($\lambda_{\mathrm{f}}\in(0,1)$):

$$\begin{aligned}
\hat{\mathbf R}_{cc}[\ell]
&=\lambda_{\mathrm{f}}\hat{\mathbf R}_{cc}[\ell-1]\\
&\quad+(1-\lambda_{\mathrm{f}})m_{c,\ell}\vec x_\ell\vec x_\ell^H,
\end{aligned}$$

falling back smoothly to prior valid weights, DSB, or reference-mic passthrough whenever masks vanish or condition numbers spike.

<a name="sec-5-9-1"></a>

#### 5.9.1 Practical RTF Estimation (CS vs. CW) and Algebraic Unity of Mask-Based Beamformers [★★ Advanced]

Given $\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$, avoiding target cancellation in reverberant rooms hinges on **practical Relative Transfer Function (RTF) estimation**, which follows two principal routes:

1. **Covariance Subtraction (CS)**: forms $\hat{\mathbf R}_{ss}^{\mathrm{CS}}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$, extracts its principal eigenvector $\vec v_{\max}$, and normalizes by reference channel $r$ to get $\hat{\vec a}_{\mathrm{CS}}=\vec v_{\max}/v_{\max,r}$. Under ideal rank-$1$ $\mathbf R_{ss}=\phi_s\vec b\vec b^H$, checking $\mathbf R_{ss}\vec b=\phi_s(\vec b^H\vec b)\vec b=(\phi_s\|\vec b\|_2^2)\vec b$ confirms that $\vec b$ is the sole nonzero-eigenvalue eigenvector, so $\vec v_{\max}$ is strictly collinear with $\vec b$. With finite snapshots, however, subtraction can lose positive semidefiniteness, and spatially colored estimation residuals in $\hat{\mathbf R}_{nn}$ directly bias the principal eigenvector.
2. **Covariance Whitening (CW / GEV-RTF; [Markovich-Golan and Gannot, *ICASSP*, 2015](https://doi.org/10.1109/ICASSP.2015.7178028); [Gannot et al., *IEEE/ACM TASLP*, 2017](https://doi.org/10.1109/TASLP.2016.2647702))**: whitens $\hat{\mathbf R}_{xx}$ (or $\hat{\mathbf R}_{ss}$) via the Hermitian inverse square root $\hat{\mathbf R}_{nn}^{-1/2}$, extracts the principal eigenvector $\vec v_{\max}=\operatorname{PEV}(\cdot)$ in the whitened domain, unwhitens back to sensor space, and normalizes by reference channel $r$:

$$\begin{aligned}
\tilde{\mathbf R}_{xx}&=\hat{\mathbf R}_{nn}^{-1/2}\hat{\mathbf R}_{xx}\hat{\mathbf R}_{nn}^{-H/2},\\
\vec v_{\max}&=\operatorname{PEV}(\tilde{\mathbf R}_{xx}),\\
\hat{\vec d}&=\hat{\mathbf R}_{nn}^{1/2}\vec v_{\max},\qquad
\hat{\vec a}_{\mathrm{CW}}=\hat{\vec d}/\hat d_r.
\end{aligned}\tag{5-26}$$

Verify the whitening mechanism: when $\mathbf R_{xx}=\phi_s\vec b\vec b^H+\mathbf R_{nn}$, $\tilde{\mathbf R}_{xx}=\phi_s(\mathbf R_{nn}^{-1/2}\vec b)(\mathbf R_{nn}^{-1/2}\vec b)^H+\mathbf I_M$ flattens arbitrary colored noise $\mathbf R_{nn}$ into white identity $\mathbf I_M$. Its unique principal eigenvector aligns strictly with $\mathbf R_{nn}^{-1/2}\vec b$, and left-multiplying by $\mathbf R_{nn}^{1/2}$ recovers $\vec b$ without bias—operating purely on positive-definite matrices and avoiding CS indefiniteness.

Alongside explicit RTF estimation followed by Eq. (5-9), two other mainstay mask-based beamformers are **Generalized Eigenvalue (GEV) + Blind Analytic Normalization (BAN; [Warsitz and Haeb-Umbach, *IEEE TASLP*, 2007](https://doi.org/10.1109/TASL.2007.898454))** and **Souden trace-normalized MVDR ([Souden, Benesty, and Affes, *IEEE TASLP*, 2010](https://doi.org/10.1109/TASL.2009.2025790))**.

**Deriving GEV from the Max-SNR Rayleigh quotient**: Without fixing a reference channel, seek the weight $\vec v$ maximizing narrowband output SNR $\mathrm{SNR}_{\mathrm{out}}(\vec v)=\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}$. Differentiating this generalized Rayleigh quotient ([Chapter 0 §0.3.6 Eq. (0-28)](00_math-foundations.md#sec-0-3-6)) with respect to $\vec v^*$ by the quotient rule sets the stationarity condition:

$$\begin{aligned}
&\frac{\partial}{\partial\vec v^*}\!\left(\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}\right)\\
&\quad=\frac{1}{(\vec v^H\hat{\mathbf R}_{nn}\vec v)^2}
\Bigl[\hat{\mathbf R}_{ss}\vec v\,(\vec v^H\hat{\mathbf R}_{nn}\vec v)\\
&\qquad-(\vec v^H\hat{\mathbf R}_{ss}\vec v)\,\hat{\mathbf R}_{nn}\vec v\Bigr]=\vec 0,\\
&\iff \hat{\mathbf R}_{ss}\vec v=\lambda\hat{\mathbf R}_{nn}\vec v,\\
&\lambda=\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}
=\mathrm{SNR}_{\mathrm{out}}(\vec v).
\end{aligned}$$

Thus the peak output SNR equals the largest generalized eigenvalue $\lambda_{\max}$, attained by principal generalized eigenvector $\vec v$. Crucially, scaling $\vec v$ by any nonzero complex scalar $c(k)=|c(k)|e^{\mathrm j\varphi_c(k)}$ multiplies numerator and denominator by $|c(k)|^2$ and cancels out identically, leaving both the GEV equation and per-bin SNR untouched.

**Synchronized-stopwatch intuition (Souden MVDR vs. GEV phase)**: Think of each frequency bin as a musician and inverse STFT as an orchestra playing together. **Souden MVDR** (and CW-RTF MVDR) locks every bin to the same reference-microphone stopwatch ($b_r$), so all harmonics stay aligned and reconstruct the time-domain envelope cleanly.

By contrast, **raw GEV** and **GEV-BAN** solve an independent eigensystem per bin—like giving each musician an unsynchronized stopwatch—so peaks and troughs collide upon synthesis even when every bin's magnitude and SNR are exact. Practical pipelines therefore apply normalization (BAN) or switch to Souden MVDR:

$$\begin{aligned}
\hat{\mathbf R}_{ss}\vec v&=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v,\\
g_{\mathrm{BAN}}&=\frac{\sqrt{\|\hat{\mathbf R}_{nn}\vec v\|_2^2/M}}{\vec v^H\hat{\mathbf R}_{nn}\vec v},\\
\vec w_{S,r}&=\frac{\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss}\vec e_r}
{\operatorname{tr}(\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss})}.
\end{aligned}\tag{5-27}$$

**Five-way beamformer algebraic unification (up to a scalar post-filter under rank-$1$ target)**: Whenever the target obeys the rank-$1$ model $\mathbf R_{ss}=\phi_s\vec b\vec b^H$, with reference-normalized RTF $\vec a=\vec b/b_r$, matched total covariance $\mathbf R_{xx}=\mathbf R_{nn}+\mathbf R_{ss}$, and $q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$, all five mainstream beamformers—**MVDR, MPDR, GSC, GEV, and rank-$1$ SDW-MWF**—align strictly along $\mathbf R_{nn}^{-1}\vec b$, achieve the identical peak narrowband output SNR $\phi_s q_b$, and differ only by a per-bin complex scalar post-filter (using cyclic trace invariance $\operatorname{tr}(\mathbf R_{nn}^{-1}\vec b\vec b^H)=\vec b^H\mathbf R_{nn}^{-1}\vec b=q_b$, and writing the unknown complex scalar $\frac{\phi_s(\vec b^H\vec v)}{\lambda}$ from left-multiplying the GEV equation by $\mathbf R_{nn}^{-1}$ simply as $c$):

$$\begin{aligned}
&\text{MPDR / GSC:}\\
&\quad\vec w_{\mathrm{MPDR}}=\vec w_{\mathrm{GSC}}=\vec w_{\mathrm{MVDR}}
=\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b},\\
&\text{GEV:}\\
&\quad\phi_s(\vec b^H\vec v)\vec b=\lambda\mathbf R_{nn}\vec v
\implies\vec v=c\,\mathbf R_{nn}^{-1}\vec b,\\
&\text{Souden:}\\
&\quad\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})
=\phi_s\operatorname{tr}(\mathbf R_{nn}^{-1}\vec b\vec b^H)\\
&\qquad=\phi_s q_b,\\
&\quad\vec w_{S,r}=\frac{\phi_s b_r^*\mathbf R_{nn}^{-1}\vec b}{\phi_s q_b}
=\vec w_{\mathrm{MVDR}},\\
&\text{SDW-MWF:}\\
&\quad\vec w_{\mathrm{SDW}}=\frac{\phi_s q_b}{\mu+\phi_s q_b}\,\vec w_{\mathrm{MVDR}}
\quad\text{(Eq. 5-14).}
\end{aligned}$$

**Forward three-step blind derivation of $g_{\mathrm{BAN}}$**: Raw GEV designates no reference channel and knows neither unknown transfer vector $\vec b$ nor arbitrary solver factor $c=|c|e^{\mathrm j\varphi_c}\ne 0$. BAN aims to restore the array-RMS target magnitude response $|\vec w_{\mathrm{BAN}}^H\vec b|=\|\vec b\|_2/\sqrt M$ (unit modulus when all sensors share equal gain):

1. **Blindly recover scaled $\vec b$**: left-multiplying $\vec v=c\mathbf R_{nn}^{-1}\vec b$ by known $\mathbf R_{nn}$ yields $\mathbf R_{nn}\vec v=c\vec b$, giving numerator $\|\mathbf R_{nn}\vec v\|_2/\sqrt M=|c|\|\vec b\|_2/\sqrt M$;
2. **Replace the unknown inner product by an observable quadratic form**: directly compute $\vec v^H\mathbf R_{nn}\vec v=|c|^2\vec b^H\mathbf R_{nn}^{-1}\vec b=|c|^2 q_b$;
3. **Divide to cancel $|c|$**: the real positive scalar $g_{\mathrm{BAN}}>0$ turns unknown $|c|$ into $1/|c|$, yielding Eq. (5-27)'s closed form:

$$\begin{aligned}
g_{\mathrm{BAN}}
&=\frac{\|\mathbf R_{nn}\vec v\|_2/\sqrt M}{\vec v^H\mathbf R_{nn}\vec v}\\
&=\frac{|c|\|\vec b\|_2/\sqrt M}{|c|^2 q_b}
=\frac{\|\vec b\|_2/\sqrt M}{|c|q_b},\\
\vec w_{\mathrm{BAN}}
&=g_{\mathrm{BAN}}\vec v
=e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\cdot\frac{\|\vec b\|_2}{\sqrt M},\\
\vec w_{\mathrm{BAN}}^H\vec b
&=e^{-\mathrm j\varphi_c}\frac{\|\vec b\|_2}{\sqrt M}.
\end{aligned}$$

Because real $g_{\mathrm{BAN}}>0$ cancels only magnitude $|c|$ and leaves eigenvector phase $e^{\mathrm j\varphi_c}$ uncorrected, conjugate inner multiplication leaves complex response $e^{-\mathrm j\varphi_c}\frac{\|\vec b\|_2/\sqrt M}{b_r}$ relative to reference image $b_r S$. The table below summarizes all five mask-based forms:

| Beamformer | Closed-Form Weights (Rank-$1$ $\mathbf R_{ss}=\phi_s\vec b\vec b^H$) | Response to Reference Image $b_r S$ | Cross-Frequency Magnitude & Phase |
|---|---|---|---|
| Raw GEV (Eq. 5-27) | $c\,\mathbf R_{nn}^{-1}\vec b$ (arbitrary nonzero $c\in\mathbb C$) | Arbitrary complex scalar | Both magnitude and phase distorted per bin |
| GEV-BAN (Eq. 5-27) | $e^{\mathrm{j}\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\cdot\frac{\lVert\vec b\rVert_2}{\sqrt M}$ | $e^{-\mathrm{j}\varphi_c}\frac{\lVert\vec b\rVert_2/\sqrt M}{b_r}$ (array-RMS normalized; unit modulus if $\lvert b_m\rvert=\lvert b_r\rvert$) | Blindly restores magnitude, not reference phase |
| CW-RTF MVDR (Eqs. 5-26 + 5-9) | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | Exact $1$ (aligned to $b_r S$) | Preserves full reference magnitude and phase |
| Souden MVDR (Eq. 5-27) | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | Exact $1$ (avoids dividing by $b_r$) | Preserves complex reference image (breaks at full rank) |
| Rank-$1$ SDW-MWF (Eqs. 5-13/5-14) | $\frac{\phi_s q_b}{\mu+\phi_s q_b}\cdot\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | Real Wiener shrinkage $G_\mu\in(0,1)$ | Zero phase distortion, minimizes weighted reference MSE |

Notice Souden's elegance: because right-multiplying $\mathbf R_{ss}=\phi_s\vec b\vec b^H$ by $\vec e_r$ selects the $r$-th entry $b_r^*$ of row vector $\vec b^H=[b_1^*,\ldots,b_M^*]$, the product $\mathbf R_{ss}\vec e_r=\phi_s\vec b(\vec b^H\vec e_r)=\phi_s b_r^*\vec b$ automatically attaches conjugate factor $b_r^*$ without dividing by $b_r$ (avoiding blow-up at reference-channel notches), and $\vec w_{S,r}^H\vec b=b_r$ recovers the reference image $b_r S$ identically (numerical check and full-rank breakdown in [E05-11](#e05-11)).

> **Reciprocal Transmit-Side Dual: Acoustic Contrast Control (ACC)**
> Eq. (5-27)'s generalized eigenvalue problem has an exact transmit-side mirror in automotive and personal sound zones called **Acoustic Contrast Control (ACC; [Choi and Kim, *JASA*, 2002](https://doi.org/10.1121/1.1456926))**. ACC tunes $M$ loudspeaker weights $\vec q$ to maximize the bright-to-dark acoustic potential-energy ratio $\frac{\vec q^H\mathbf R_B\vec q}{\vec q^H\mathbf R_D\vec q}\iff\mathbf R_B\vec q=\lambda_{\max}\mathbf R_D\vec q$, with bright-zone matrix $\mathbf R_B$ mirroring $\hat{\mathbf R}_{ss}$ and dark-zone matrix $\mathbf R_D$ mirroring $\hat{\mathbf R}_{nn}$. When the bright zone shrinks to one far-field point ($\mathbf R_B=\vec a\vec a^H$) and the dark zone is the full sphere ($\mathbf R_D=\mathbf\Gamma$), ACC reduces to Eq. (5-6)'s superdirective weights, while low-frequency array effort ($\|\vec q\|_2^2$) and diagonal loading mirror receive-side WNG collapse.

**Minimal hand check and mask-scaling boundary**:

- **Unequal-noise $2$-mic weighting**: for $\hat{\mathbf R}_{nn}=\operatorname{diag}(2,1)$ and $\hat{\vec a}=[1,1]^\top$, Eq. (5-9) yields $\vec w_{\mathrm{MVDR}}=[1/3,2/3]^\top$, automatically assigning double weight to quieter Mic $2$ and lowering output noise to $2/3$ (vs. DSB's $3/4$);
- **Mask-scale invariance and empty-mask fallback**: across two orthogonal dual-mic snapshot groups (two frames each: $[1,1]^\top,[1,1]^\top,[1,-1]^\top,[1,-1]^\top$), rescaling all nonzero target masks by $10^{-3}$ leaves weights unchanged provided the mask sum stays above the floor ($W_c>\epsilon$; divide by peak mask before summing to avoid underflow), whereas an all-zero mask triggers safe fallback to the reference mic.

**Evolution of neural spatial filtering architectures**: Moving from mask-guided analytical beamformers to end-to-end neural spatial filters trades provable linear distortionless/WNG bounds for a higher ceiling in strong reverberation. The table below summarizes five mainstream paradigms (multi-talker separation continues in Chapter 8):

| Paradigm | Representative Models & Papers | Core Mechanism & Breakthrough | Primary Engineering Constraints |
|---|---|---|---|
| Mask + analytical hybrid | [Heymann et al., *ICASSP*, 2016](https://doi.org/10.1109/ICASSP.2016.7471664); [Erdogan et al., *Interspeech*, 2016](https://doi.org/10.21437/Interspeech.2016-552); [Beamnet, 2017](https://doi.org/10.1109/ICASSP.2017.7953173); [Boeddeker et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952140) | DNN predicts masks; analytical layer solves MVDR/GEV with end-to-end ASR fine-tuning | Bound by second-order stationarity & rank-$1$ model; mask leakage cancels target |
| Neural filter-and-sum / weight prediction | **FaSNet** ([Luo et al., *ASRU*, 2019](https://doi.org/10.1109/ASRU46091.2019.9003849)); **EaBNet** ([Li et al., *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746432)); [Gu et al., *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3229261) | Predicts complex spatial weights or time-domain filters directly from neural backbones | No hard distortionless or WNG analytical bounds; limited cross-geometry transfer |
| Joint spectro-temporal nonlinear filtering | **FT-JNF** ([Tesch and Gerkmann, *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3221046)) | Alternates recurrent layers along frequency and time for nonlinear spatial filtering | Surpasses linear DOF limits, but carries higher FLOPs and lookahead than linear MVDR |
| Full-band / sub-band complex mapping | **TF-GridNet** ([Wang et al., *TASLP*, 2023](https://doi.org/10.1109/TASLP.2023.3304482)) | Combines intra-frame, sub-band, and cross-frame attention/RNNs, often feeding MVDR/MWF | Heavy parameter and memory-bandwidth footprint; favored offline or on high-compute hosts |
| Narrowband–cross-band & streaming SSM | **SpatialNet** ([Quan and Li, *TASLP*, 2024](https://doi.org/10.1109/TASLP.2024.3357036)); McNet & Retention / Mamba causal streaming variants | Extracts spatial cues in narrowband layers, merges broadband semantics across bands | Requires careful edge-NPU budgeting for lookahead, cache, and cross-array calibration |

Overall, all-neural spectro-spatial models remove second-order stationarity and rank-$1$ limits, achieving a higher ceiling under strong reverberation and non-Gaussian interference at the cost of hard distortionless and WNG guarantees. For production far-field ASR and real-time conferencing, cross-array generalization, lookahead latency, and on-device NPU budgets therefore govern the choice between hybrid analytical beamforming and all-neural filtering.

#### From Per-Bin SNR to Complex Waveform Reference (with Figure 68)

Continuing the synchronized-stopwatch picture: GEV-BAN restores per-bin magnitude yet leaves arbitrary phase $e^{\mathrm{j}\varphi_c}$. Scaling a bin's weight by nonzero complex $c$ multiplies the output spectrum by its conjugate $c^*$ ($\widetilde{\vec w}=c\vec w\implies\widetilde Y=c^*Y$).

When $|c|=1$, per-bin power and SNR stay untouched, yet inconsistent cross-frequency phase rotations still corrupt the time-domain waveform—**and no constant global delay $\tau$ can undo them**. On $500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$, keeping $500\ \mathrm{Hz}$ aligned requires $500\tau=l\in\mathbb Z$, which forces $1500\tau=3l\in\mathbb Z$ and can never supply the half-cycle flip or quarter-cycle shift needed at $1500\ \mathrm{Hz}$ (full proof and listening clips in [E05-15](#e05-15)).

Figure 68 demonstrates this on a noiseless $500\ \mathrm{Hz}+1500\ \mathrm{Hz}$ dual cosine (amplitude $0.1$ each), leaving $500\ \mathrm{Hz}$ untouched while multiplying the $1500\ \mathrm{Hz}$ weight by $-1$ and $+\mathrm{j}$:

![Figure 68 Equal-power dual-frequency components and reference waveform](../figures_en/fig68_phase_reference.png)

**How to read Figure 68**: `(a)` plots common-clock, common-gain decoded waveforms—the blue reference peaks constructively at $+0.20$ at $t=0$, red **high-frequency sign-flipped** (weight $\times (-1)$) starts at $0$ with shifted peaks/troughs, and green high-frequency quadrature (weight $\times (+\mathrm{j})$, output $\times (-\mathrm{j})$) exhibits asymmetric skewed peaks. `(b)` extracts the $1500\ \mathrm{Hz}$ relative phases as $0^\circ$, $+180^\circ$, and $-90^\circ$, confirming the conjugate rule that weight $\times(+\mathrm{j})$ lags the output by $90^\circ$.

`(c)` compares steady-state average power and waveform MSE side by side with three-decimal labels: all three waveforms share identical average power $0.010$, whereas their MSE against the reference is $0.000$, $0.020$ ($\mathrm{NMSE}=2$), and $0.010$ ($\mathrm{NMSE}=1$), with PCM measurements closely matching the analytic values (apart from tiny quantization differences).

Whenever a reliable RTF $\vec a$ with $g=\vec w^H\vec a\ne 0$ is available, divide by conjugate $\vec w_{\mathrm{cal}}=\vec w/g^*$ to lock zero-phase reference alignment—checking directly gives $\vec w_{\mathrm{cal}}^H\vec a=(\vec w/g^*)^H\vec a=\frac{1}{(g^*)^*}\vec w^H\vec a=g/g=1$, whereas dividing by unconjugated $g$ yields $g/g^*=e^{+\mathrm j 2\angle g}$ and doubles the phase error. Likewise, Eq. (5-25) requires a scalar mask shared across all channels; applying per-channel square-root masks before covariance estimation alters inter-channel amplitude ratios and, if masks vary across frames, can raise the rank of the target covariance (see [E05-12](#e05-12)).

<a name="sec-5-9-2"></a>

#### 5.9.2 Executable Baselines and Deployment Checks

This book's [beamforming core module](../codes/chapters/ch05/core/beamforming.py) provides pure-NumPy implementations of DSB, spherical coherence, relatively loaded superdirective/MVDR, LCMV, orthogonal-blocking GSC, and single-channel Wiener post-filtering. The module standardizes on $Y=\vec w^H\vec x$ and STFT layout `(channel, freq, frame)`—call `swapaxes(0, 1)` before interfacing with Chapter 8's `(freq, channel, frame)` layout—and uses `np.linalg.solve` throughout while rejecting singular or non-Hermitian inputs.

Production state machines should record window length, hop, reference channel, forgetting factor, and update cadence, continuously monitor condition numbers, $\mathrm{WNG}_{\mathrm{dB}}$, and peak output levels, and freeze or cross-fade click-free back to DSB during empty masks or double-talk.

Before reusing third-party open-source beamforming libraries (interface summaries appear in [Spatial Processing & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)), verify three recurring interface discrepancies:

1. **BAN scaling and RTF normalization convention**: some open-source implementations omit the $/M$ factor inside Eq. (5-27)'s square root (shifting output amplitude by $\sqrt M$), and several RTF estimators do not divide by the reference channel internally—callers must normalize explicitly and guard against reference-channel notches;
2. **Hard-coded rank-$1$ trace shortcut in SDW-MWF**: general full-rank targets require solving Eq. (5-13), $(\mathbf R_{ss}+\mu\mathbf R_{nn})\vec w=\mathbf R_{ss}\vec e_r$; substituting the rank-$1$ trace denominator $\mu+\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})$ produces systematic weight bias in reverberant full-rank fields ([E05-11](#e05-11) gives an exact counterexample);
3. **Speech-enhancement waveform vs. acoustic-imaging power maps**: spherical-harmonic toolkits (`sound_field_analysis`, SAF) target modal encoding, acoustic-imaging packages (Chapter 12's Acoular DAMAS/CLEAN-SC) emit spatial sound-power heatmaps rather than playable enhanced speech, and real-time voice-call quantile noise trackers are lightweight approximations rather than full IMCRA/OM-LSA implementations.

<a name="sec-5-10"></a>

### 5.10 Comprehensive Comparison of Beamforming Algorithms

First trace the chapter's five-stage backbone (`DSB → MVDR → LCMV → GSC → SDW-MWF`) in four columns to see what bottleneck each step fixes, what algebra changes, and what price it pays:

| Stage & Bottleneck Solved | Key Mathematical Change | Capability Gained | Physical Picture & Trade-Off |
|---|---|---|---|
| **DSB** (start: align before sum) | $\vec w=\vec a/M$, phase-align only | Reaches maximum white-noise gain $G_{\mathrm{WNG}}=M$ with zero convergence lag | Fixed flashlight; widens at low frequencies and cannot steer nulls at unknown interferers |
| **→ MVDR** (cannot null strong directional interferers) | Insert $\mathbf R_{nn}^{-1}$ to minimize $\vec w^H\mathbf R_{nn}\vec w$ s.t. $\vec w^H\vec a=1$ | Whitens colored noise then matches target, carving automatic deep nulls | Vulnerable to steering mismatch or target leakage into $\hat{\mathbf R}_{nn}$; needs loading |
| **→ LCMV** (one constraint cannot lock nulls or flatness) | Lift scalar constraint to multi-column $\mathbf C^H\vec w=\vec f$ | Simultaneously enforces target gain, hard nulls, derivative flatness, or binaural cues | Each constraint spends $1$ complex DOF, leaving $M-K_c$ dimensions for denoising |
| **→ GSC** (matrix inversion hinders low-latency tracking) | Split into fixed $\vec w_q$ plus blocking matrix $\mathbf B$ and unconstrained $\vec h$ | Runs online NLMS/RLS in the nullspace; steady state matches LCMV/MVDR identically | Target leakage into the lower branch causes rapid self-cancellation; needs SPP gating/ABM |
| **→ SDW-MWF** (strict unity gain leaves heavy low-SNR noise) | Minimize $J_s+\mu J_n$ without an explicit steering vector | Rank-$1$ form factors into MVDR plus scalar Wiener gain $G_\mu$ tuned by $\mu$ | Trades mild controlled speech attenuation for lower total MSE; full rank needs Eq. (5-13) |

The table below compares all ten representative beamforming methods across optimization objective, required priors/statistics, target preservation, phase fidelity and streaming latency, failure modes, and dominant compute:

| Method | Objective / Fixed Rule | Required Priors / Statistics | Target Preservation Condition | Phase Fidelity & Streaming Latency | Primary Failure Modes | Dominant Compute |
|---|---|---|---|---|---|---|
| DSB | Steered equal-weight average | Steering vector or delays | Accurate steering | Linear phase; zero convergence lag | Poor resolution, aliasing, steering error | Delay/phase shift + sum |
| Superdirective | Maximize DI in diffuse field | Geometry and $\mathbf\Gamma$ | Accurate model & unit response | Exact phase; precomputable offline | Low-frequency WNG collapse, mismatch | Per-bin linear solve |
| DMA | Small-spacing gradient subtraction | Spacing, internal delay, EQ | $\kappa d\ll 1$ and airtight seal | Equalizable $+90^\circ$; sub-ms latency | Self-noise and gasket-leak amplification | Time-domain delay, short FIR |
| MVDR | Minimum noise under unit gain | Clean noise $\mathbf R_{nn}$, steering/RTF | Constraint equals true RTF | Preserves reference phase; window/recursive lag | Covariance error, target leakage, mismatch | SCM estimation & solve |
| LCMV | Minimum power under multi-constraints | SCM, constraints $\mathbf C,\vec f$ | Feasible matched constraints | Controllable multi-angle phase; same as MVDR | DOF exhaustion, constraint mismatch | MVDR + small-matrix solve |
| GSC | Unconstrained nullspace cancellation | Quiescent path, blocking $\mathbf B$ | Exact blocking without leakage | Linear phase; low latency in time domain | Target leakage into lower branch | Blocking transform + NLMS |
| MWF | Minimum reference-target MSE | $\mathbf R_{ss},\mathbf R_{nn}$, reference mic | Allows mild target attenuation | Real rank-$1$ scaling preserves phase; same as MVDR | Statistical mismatch, poor reference mic | Second-order stats & solve |
| SDW-MWF | Minimize $J_s+\mu J_n$ | $\mathbf R_{ss},\mathbf R_{nn}$, $\mu>0$ | $\mu$ dials distortion smoothly | Real rank-$1$ scaling preserves phase; same as MVDR | Statistical mismatch, poor $\mu$ choice | Second-order stats & solve |
| Mask + MVDR/GEV | DNN masks $\to$ SCM $\to$ analytical solve | Multichannel STFT + masks | CW/Souden keep phase; GEV-BAN drifts | High batch latency; moderate causal streaming | Mask leakage, out-of-domain array shift | DNN inference + linear solve |
| End-to-End Neural | Loss-driven complex spectrum / waveform | Labeled data & fixed geometry | Loss-driven, no hard guarantee | Modeled directly; set by lookahead frames | Cross-geometry generalization, NPU cost | Deep neural forward pass |

A geometric design such as DSB, a fixed superdirective beam or a DMA needs no adaptation interval. Its useful range depends on the aperture and white-noise gain. MVDR, LCMV, GSC, MWF and SDW-MWF use second-order statistics to track interference. When estimating those statistics online, check for target leakage.

With nonstationary interference or overlapping talkers, a learned mask can guide the statistical estimate, or a neural system can estimate the output directly. A practical far-field ASR or conferencing design combines a causal mask with CW or Souden MVDR and a white-noise-gain check.

Referenced to Microphone $r$ ($\vec e_r$), linear beamformer **Noise Reduction** is defined as

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-28}$$

Report true target gain $20\log_{10}|\vec w^H\vec a_{\mathrm{true}}|$ and output SINR alongside $\mathrm{NR}_{\mathrm{ref}}$ so globally shrinking weights cannot artificially inflate noise-reduction decibels.

#### Common-Input Comparison: Nulls, WNG, and Target Distortion

Take a $4$-mic ULA at $x=[0,0.04,0.08,0.12]\ \mathrm{m}$ with $c=343\ \mathrm{m/s}$ and $f=2\ \mathrm{kHz}$, nominally steered to $0^\circ$ while the **true target is offset to $10^\circ$** (power $1$), with a point interferer at $40^\circ$ (power $10$) and per-mic white noise variance $1$ (single-mic input SINR $\approx -10.41\ \mathrm{dB}$).

All four beamformers share exact $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I$ and nominal $\vec a_0$, with LCMV adding a hard $40^\circ$ null and loaded MVDR setting $\alpha_{\mathrm{dl}}=1$ in Eq. (5-10) before scoring against unloaded $\mathbf R_{in}$ (reproduction via the [common-input beamformer demo](../codes/chapters/ch05/beamformer_common_input_demo.py)):

$$\begin{aligned}
P_s&=|\vec w^H\vec a_{10}|^2,\qquad
P_i=10|\vec w^H\vec a_{40}|^2,\\
P_{in}&=P_i+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).
\end{aligned}\tag{5-29}$$

| Method | True Target Gain (dB) | Interferer Gain $\lvert\vec w^H\vec a_{40}\rvert$ | Nominal WNG (dB) | Output SINR (dB) |
|---|---:|---:|---:|---:|
| DSB | $-0.35$ | $0.5241$ | $6.02$ | $-5.12$ |
| MVDR | $-1.90$ | $0.0175$ | $4.70$ | $2.76$ |
| Loaded MVDR ($\alpha_{\mathrm{dl}}=1$) | $-1.46$ | $0.1534$ | $5.27$ | $1.28$ |
| LCMV ($40^\circ$ null) | $-1.96$ | $0$ (analytic constraint) | $4.63$ | $2.66$ |

These four rows distill the entire chapter's trade-offs: MVDR lifts output SINR by over $13\ \mathrm{dB}$ to $+2.76\ \mathrm{dB}$, yet its sharper mainlobe attenuates the $10^\circ$-mismatched target by $1.90\ \mathrm{dB}$; LCMV's hard null spends extra white-noise and target margin, yielding slightly lower output SINR ($2.66\ \mathrm{dB}$) than MVDR; loaded MVDR recovers higher WNG ($5.27\ \mathrm{dB}$) and gentler target loss ($-1.46\ \mathrm{dB}$) at the price of a shallower interferer null.

<a name="sec-5-10-1"></a>

#### 5.10.1 Further Reading: Kumatani et al.'s Far-Field Speech Array Survey

A recommended deep dive is the survey by Kumatani, McDonough, and Raj (*IEEE SPM*, 2012, 29(6):127–140; [DOI](https://doi.org/10.1109/MSP.2012.2205285); [hosted PDF](https://course.ece.cmu.edu/~ece792/handouts/KumataniEtAl12.pdf)). Their Tables 4–5 report the fourth decoding pass after acoustic-model adaptation on room-playback TIMIT benchmarks ($T_{60}\approx 525\ \mathrm{ms}$, $37$ speakers, $3241$ words), vividly illustrating the physical conclusions of §§5.3 and 5.8.

Specifically, a compact $8.4\ \mathrm{cm}$ diameter $32$-mic rigid Eigenmike using spherical-harmonic superdirective beamforming holds ASR Word Error Rate (WER) steady at $10.2\%$ ($28^\circ$) and $9.7\%$ ($68^\circ$), outperforming DSB on the same sphere ($12.0\%/13.5\%$). By contrast, a $1.26\ \mathrm{m}$ $64$-mic linear array achieves $9.3\%$ at $28^\circ$ but degrades to $12.8\%$ near endfire ($68^\circ$) due to projected aperture foreshortening. Bear in mind that objective front-end SNR gains do not automatically translate into lower back-end ASR WER—front-end and back-end should be co-validated.

> **Chapter Summary**: DSB anchors the WNG ceiling $M$; superdirective arrays and DMAs trade WNG for low-frequency directivity subject to airtight matching; MVDR/MPDR, LCMV, Frost, and GSC solve constrained minimum variance across complementary structures while SDW-MWF unifies spatial and spectral MSE trade-offs; MCRA, LSA, and OM-LSA suppress residual background noise; rigid spherical harmonics unlock isotropic 3D steering; and mask-based statistical hybrids (CS/CW/Souden/GEV) plus all-neural spectro-spatial filters extend beamforming into strongly reverberant, nonstationary scenes. Evaluate every beamformer jointly on target distortion, $\mathrm{WNG}_{\mathrm{dB}}$, noise reduction, latency, and downstream task metrics.

<a name="sec-5-11"></a>

### 5.11 Chapter Exercises

This section gathers all 20 reproducible exercises for Chapter 5 (`E05-01`–`E05-20`), keeping every canonical ID and anchor unchanged. Reproduction entries span five groups: `E05-01`–`E05-02` in the [spatial constraints exercise set](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), `E05-03` in the [spatial precision exercise set](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py), `E05-04` in the [spatial model exercise set](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py), `E05-05`–`E05-17` in the [Chapter 5 experiment runner](../codes/chapters/ch05/chapter05_experiments.py), and `E05-18`–`E05-20` in the [binaural beamforming demo](../codes/chapters/ch05/examples/binaural_beamforming_demo.py) (full CLI commands in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

The table below organizes all 20 exercises into three study tiers—work through Fundamentals and Core Derivations first, then pick starred Advanced extensions as needed:

| Tier | Exercise IDs | Core Topics & Sections |
|---|---|---|
| **Fundamentals** | [E05-01](#e05-01)–[E05-04](#e05-04), [E05-16](#e05-16) | Complex constraint conjugation (§5.5), MVDR null drift & WNG error bound (§5.4), minimum diagonal loading (§5.4), first-order DMA WNG & gasket leak (§5.3.1) |
| **Core Derivations** | [E05-05](#e05-05)–[E05-08](#e05-08), [E05-10](#e05-10), [E05-11](#e05-11), [E05-15](#e05-15) | GSC nullspace unity & freeze (§5.6), Frost projection (§5.5.2), post-filtering (§5.7), MPDR self-cancellation (§5.4), GEV/Souden/MWF unity & phase distortion (§5.9) |
| **★ Advanced & Cross-Chapter** | [E05-09](#e05-09), [E05-12](#e05-12)–[E05-14](#e05-14), [E05-17](#e05-17)–[E05-20](#e05-20) | First-order SH tetrahedron sampling (§5.8), mask nonnegativity & rank jump (§5.9), SOCP norm-ball constraint (§5.4.1), derivative-constrained MSE (§5.5), Kronecker planar array (§5.5), binaural BMVDR/BLCMV cues (§5.5) |

> **Cross-Chapter Linked Exercises**: Three earlier exercises pair directly with this chapter's derivations—
>
> - [Chapter 1 E01-11](01_problem-definition.md#e01-11): MEMS vs. ECM $1/f^3$ differential self-noise budget reversal (links to §5.3.1);
> - [Chapter 2 E02-19](02_basics-signal-model.md#e02-19): 3D spherical vs. 2D cylindrical diffuse coherence mismatch in superdirective arrays (links to §§5.1, 5.3);
> - [Chapter 3 E03-17](03_array-geometry.md#e03-17): rigid-sphere $1.5\times$ low-frequency effective aperture gain (links to §5.8).

<a id="e05-01"></a>

#### E05-01: Why Must Complex Constraints Be Conjugated First?

Set $\mathbf R_{nn}=\mathbf I_2$ and $\mathbf C=\mathbf I_2$, desiring actual complex output responses $\vec w^H\mathbf C=[1,\ +\mathrm{j}]$ on the two basis columns. Compute the weights and actual output responses when passing $[1,\ +\mathrm{j}]^\top$ verbatim as $\vec f$ into Eq. (5-11) versus passing its conjugate $[1,\ -\mathrm{j}]^\top$.

**Reference Answer**: With $\mathbf C=\mathbf I_2$, Eq. (5-11) gives $\vec w=\vec f$ directly. Passing $[1,+\mathrm{j}]^\top$ verbatim produces actual output $\vec w^H\mathbf C=[1,-\mathrm{j}]$ with flipped imaginary sign; only conjugating first to $\vec f=[1,-\mathrm{j}]^\top$ produces exact output $[1,+\mathrm{j}]$. Unit tests for binaural BLCMV or complex RTF constraints should include non-real targets to catch missing conjugations.

<a id="e05-02"></a>

#### E05-02: Why Is MVDR Interference Attenuation Not an Exact Null?

Continue Worked Example 5-2's half-wavelength $2$-mic ULA with $0^\circ$ target $\vec a_0=[1,1]^\top$, $30^\circ$ interferer $\vec a_i=[1,+\mathrm{j}]^\top$, and white noise variance $1$. Let linear $\mathrm{INR}=\beta>0$, so $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$, and derive the MVDR weights, $30^\circ$ interferer response, and exact null position in $[-90^\circ,90^\circ]$ for $\beta=1,10,100$.

**Reference Answer**: Expanding $\mathbf R_{nn}=\begin{bmatrix}1+\beta&-\mathrm j\beta\\+\mathrm j\beta&1+\beta\end{bmatrix}$ gives $\det\mathbf R_{nn}=1+2\beta$, $\mathbf R_{nn}^{-1}\vec a_0=\frac{1}{1+2\beta}[1+\beta+\mathrm j\beta,\,1+\beta-\mathrm j\beta]^\top$, and $q=\frac{2(1+\beta)}{1+2\beta}$.

Dividing cancels $1+2\beta$ and, with $\gamma_\beta=\frac{\beta}{2(\beta+1)}$, gives $\vec w(\beta)=[1/2+\mathrm{j}\gamma_\beta,\ 1/2-\mathrm{j}\gamma_\beta]^\top$ and $B(30^\circ)=w_1^*+\mathrm j w_2^*=\frac{1+\mathrm{j}}{2(\beta+1)}\ne 0$. Solving $w_1^*+w_2^*e^{\mathrm{j}\pi\sin\theta}=0$ yields $e^{\mathrm j\pi\sin\theta}=-w_1^*/w_2^*=e^{\mathrm j(\pi-2\arctan 2\gamma_\beta)}$, locating the exact null at $\theta_{\mathrm{null}}=\arcsin\!\big(1-\frac{2}{\pi}\arctan\frac{\beta}{\beta+1}\big)$:

| Linear INR $\beta$ | $30^\circ$ Interferer Magnitude (dB) | Exact Null Angle $\theta_{\mathrm{null}}$ |
|---:|---:|---:|
| $1$ | $-9.03$ | $44.82^\circ$ |
| $10$ | $-23.84$ | $32.03^\circ$ |
| $100$ | $-43.10$ | $30.21^\circ$ |

At low INR, MVDR protects white-noise headroom and places the null off at $44.82^\circ$; as $\beta\to\infty$, the null migrates toward $30^\circ$ and converges to the hard-null LCMV filter.

<a id="e05-03"></a>

#### E05-03: How Does White Noise Gain Bound Worst-Case Steering Error?

With nominal $2$-mic steering $\vec a_0=[1,1]^\top$, compare equal-weight $\vec w_A=[0.5,0.5]^\top$ and differential $\vec w_B=[2,-1]^\top$. Given $\|\vec a_{\mathrm{true}}-\vec a_0\|_2\le\epsilon_a=0.02$, derive the exact upper bound on $|\vec w^H\vec a_{\mathrm{true}}-1|$ and construct the worst-case perturbation achieving equality.

**Reference Answer**: From $\vec w^H\vec a_0=1$ and Cauchy–Schwarz, $|\vec w^H\vec e|\le\epsilon_a\|\vec w\|_2=\epsilon_a/\sqrt{G_{\mathrm{WNG}}}$, giving worst-case gain lower bound $\max(0,1-\epsilon_a/\sqrt{G_{\mathrm{WNG}}})$, attained identically by the anti-collinear perturbation $\vec e_{\mathrm{worst}}=-\epsilon_a\vec w/\|\vec w\|_2$:

| Weight Vector | Linear WNG | WNG (dB) | Complex Error Bound | Gain Lower Bound | Worst-Case Perturbation $\vec e_{\mathrm{worst}}$ |
|---|---:|---:|---:|---:|---|
| $\vec w_A=[0.5,0.5]^\top$ | $2.0$ | $3.0103$ | $0.014142$ | $0.985858$ | $[-0.014142,$ $-0.014142]^\top$ |
| $\vec w_B=[2,-1]^\top$ | $0.2$ | $-6.9897$ | $0.044721$ | $0.955279$ | $[-0.017889,$ $+0.008944]^\top$ |

$G_{\mathrm{WNG}}$ is not merely an electronic self-noise metric—it is the exact geometric ruler of sensitivity to steering mismatch.

<a id="e05-04"></a>

#### E05-04: Minimum Diagonal Loading Required for a Target White Noise Gain

Consider $2$-mic nominal target $\vec a=[1,1]^\top$, interferer $\vec b=[1,+\mathrm{j}]^\top$, unloaded $\mathbf R_{nn}=\mathbf I_2+10\vec b\vec b^H=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$, and absolute loading $\mathbf R_\varepsilon=\mathbf R_{nn}+\varepsilon\mathbf I_2$ ($\varepsilon\ge 0$).

Find the minimum absolute loading $\varepsilon^\star$, corresponding relative factor $\alpha_{\mathrm{dl}}^\star$ in Eq. (5-10), and unloaded interference penalty required to guarantee linear $G_{\mathrm{WNG}}\ge 1.6$ ($2.0412\ \mathrm{dB}$).

**Reference Answer**: Setting $h=11+\varepsilon$ gives $\mathbf R_\varepsilon=\begin{bmatrix}h&-10\mathrm j\\+10\mathrm j&h\end{bmatrix}$ with $\det\mathbf R_\varepsilon=h^2-100$, $\mathbf R_\varepsilon^{-1}\vec a=\frac{1}{h^2-100}[h+10\mathrm j,\,h-10\mathrm j]^\top$, and $q=\frac{2h}{h^2-100}$. Dividing in Eq. (5-9) and evaluating $\|\vec w_\varepsilon\|_2^2=1/2+50/h^2$ yields closed-form weights and WNG:

$$\begin{aligned}
\vec w_\varepsilon&=\big[\tfrac12+5\mathrm{j}/h,\ \tfrac12-5\mathrm{j}/h\big]^\top,\\
G_{\mathrm{WNG}}(\varepsilon)&=\frac{1}{1/2+50/(11+\varepsilon)^2}.
\end{aligned}\tag{5-30}$$

Enforcing $\|\vec w_\varepsilon\|_2^2\le 1/1.6=5/8\iff 50/h^2\le 1/8\iff h^2\ge 400\iff h\ge 20$ yields minimum absolute loading $\varepsilon^\star=20-11=9$; since $\operatorname{tr}(\mathbf R_{nn})/2=11$, $\alpha_{\mathrm{dl}}^\star=9/11\approx 0.818182$ (all four cases $\alpha_{\mathrm{dl}}=0, 9/11, 1, 20/11$ below are scored against unloaded $\mathbf R_{nn}$):

| Absolute Loading $\varepsilon$ | Relative Loading $\alpha_{\mathrm{dl}}=\varepsilon/11$ | Linear WNG | Interferer Power Gain $\lvert\vec w^H\vec b\rvert^2$ | Unloaded Output Noise Power |
|---:|---:|---:|---:|---:|
| $0$ | $0.000000$ | $1.095023$ | $0.004132$ | $0.954545$ |
| $9$ | $0.818182$ | $1.600000$ | $0.125000$ | $1.875000$ |
| $11$ | $1.000000$ | $1.657534$ | $0.148760$ | $2.090909$ |
| $20$ | $1.818182$ | $1.811499$ | $0.229448$ | $2.846514$ |

As $\varepsilon\to\infty$, $G_{\mathrm{WNG}}\to 2$; requesting $G_{\mathrm{WNG}}\ge 2.1$ is strictly infeasible.

<a id="e05-05"></a>

#### E05-05: GSC Nullspace Equivalence to LCMV and Single-Snapshot / Coherent Cancellation Boundaries

Verify two aspects of GSC's algebraic equivalence and statistical boundaries:

1. **Equivalence under a non-orthogonal blocking matrix**: for $3$-mic target $\vec a=\vec 1$, $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, $\vec w_q=\vec 1/3$, and non-orthogonal $\mathbf B=\begin{bmatrix}1&1\\-1&0\\0&-1\end{bmatrix}$, solve for Wiener $\vec h_{\mathrm{opt}}$, verify exact equality with MVDR/LCMV, and check target response for arbitrary $\vec h=[1+2\mathrm{j},-3\mathrm{j}]^\top$.
2. **Single-snapshot zeroing and correlated interference cancellation**: on Worked Example 5-3's single frame ($s=i=1$), compare population $h_{\mathrm{opt}}$ against single-frame zeroing $h_{\mathrm{single}}=(d/u)^*$; next take orthogonal model $\vec a=[1,1]^\top,\ \vec b=\mathbf B=[1,-1]^\top$, $\mathbb{E}[|s|^2]=\mathbb{E}[|i|^2]=1$, $\mathbb{E}[is^*]=\rho\in[0,1]$, and derive population $h_{\mathrm{opt}}$ and total output power $\mathbb{E}[|e|^2]$.

**Reference Answer**:

1. $\mathbf B^H\vec a=\vec 0$ guarantees $\vec w^H\vec a=1$ for every $\vec h$ (including $[1+2\mathrm{j},-3\mathrm{j}]^\top$). Direct multiplication gives $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B=\begin{bmatrix}3&1\\1&5\end{bmatrix}$ ($\det=14$) and $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q=[-1/3,-1]^\top$, solving to $\vec h_{\mathrm{opt}}=\frac{1}{14}\begin{bmatrix}5&-1\\-1&3\end{bmatrix}\begin{bmatrix}-1/3\\-1\end{bmatrix}=[-1/21,\,-4/21]^\top$ and composite weight $\vec w=\vec w_q-\mathbf B\vec h_{\mathrm{opt}}=[4/7,\,2/7,\,1/7]^\top$ (output noise $4/7$), matching Eq. (5-9) identically—$\mathbf B$ need only be full column rank spanning the nullspace, not orthogonal.
2. Forcing $e=0$ on one frame of Worked Example 5-3 yields $h_{\mathrm{single}}\approx 0.5-0.213610\mathrm{j}$, exploiting accidental frame phase to annihilate target and interferer alike. Under correlated interference, $d=s$ and $u=2i$, giving $\mathbb E[|u|^2]=4$ and $\mathbb E[ud^*]=2\mathbb E[is^*]=2\rho$; Eq. (5-17) then gives $h_{\mathrm{opt}}=2\rho/4=\rho/2$, $e=s-\rho i$, and $\mathbb{E}[|e|^2]=1-2\rho^2+\rho^2=1-\rho^2$. At $\rho=1$ (fully coherent early reflection $i=s$), even though $\vec w^H\vec a=1$ still holds, the composite filter places response $-1$ on the reflection so output power vanishes identically—proving that ungated GSC cancels coherent direct sound along with its reflection.

<a id="e05-06"></a>

#### E05-06: What Does One Frost Projection Step Actually Correct?

Consider a $2$-mic, $2$-tap ($M=2,J=2$) time-domain Frost beamformer stacked as `[current 2 mics, previous 2 mics]`, with §5.5.2 block-diagonal $\mathbf C=\mathbf I_2\otimes\vec 1_2$, $\vec f=[1,0]^\top$, $\vec w_0=[0.5,0.5,0,0]^\top$, $\vec x=[1,3,2,0]^\top$, and $\mu_{\mathrm{step}}=0.1$, and compare one unconstrained LMS step against Eq. (5-15) Frost projection.

Next verify complex conjugation on $\mathbf C=[1,+\mathrm{j},0]^\top$, $f=1$, $\vec w_0=\mathbf C/2$, and $\vec x=[1,2\mathrm{j},1-\mathrm{j}]^\top$.

**Reference Answer**: In the real case, $y=2$ and unconstrained LMS yields $\vec v=[0.3,-0.1,-0.4,0]^\top$ (tap sums $0.2,-0.4$, violating constraints); projecting with $\mathbf P=\mathbf I_4-\frac{1}{2}\mathbf C\mathbf C^\top$ and adding $\vec w_q=\vec w_0$ gives $\vec w_1=[0.7,\,0.3,\,-0.2,\,0.2]^\top$, restoring $\mathbf C^\top\vec w_1=[1,0]^\top$ exactly.

In the complex case, $y=1.5$, $\vec v=[0.35,0.2\mathrm{j},-0.15+0.15\mathrm{j}]^\top$ ($\mathbf C^H\vec v=0.55$), and projection restores $\vec w_1=[0.575,\,0.425\mathrm{j},\,-0.15+0.15\mathrm{j}]^\top$ with $\mathbf C^H\vec w_1=1$.

<a id="e05-07"></a>

#### E05-07: Zelinski's Nonnegativity Identity, McCowan's Boundary, and OM-LSA Gain Combination

Analyze three properties of §5.7's post-filtering noise estimators and probabilistic gain blending:

1. **Zelinski nonnegativity and mismatch bias**: for $3$-mic, $3$-snapshot $\mathbf X=\begin{bmatrix}1&\mathrm{j}&2\\2\mathrm{j}&1&0\\-1&2&\mathrm{j}\end{bmatrix}$ and $\mathbf\Phi=\frac{1}{3}\mathbf X\mathbf X^H$, compute $\hat\phi_{n,\mathrm{in}}=A-C$ from Eq. (5-19), prove it identically equals the mean pairwise squared channel difference (hence always $\ge 0$), and test noiseless mismatched inputs $[1,0.8]^\top$ and $[1,+\mathrm{j}]^\top$.
2. **McCowan coherence correction and $\rho\to 1$ blow-up**: for aligned $2$-mic $A=\phi_s+\sigma_n^2$ and $C=\phi_s+\rho\sigma_n^2$ (known diffuse coherence $\rho$), solve for $(\sigma_n^2,\phi_s)$, evaluate the exact equal-weight output Wiener gain at $\phi_s=3,\sigma_n^2=1,\rho=0.3$, and compare noise-estimate error under a $+0.01$ cross-spectrum perturbation at $\rho=0.3$ versus $\rho=0.99$.
3. **OM-LSA Bayes posterior and geometric vs. arithmetic gain blending**: following §5.7.2 Eq. (5-23) and Figure 51 with linear a priori SNR $\xi=3$, a posteriori SNR $\gamma=4$, given conditional gain $G_{H_1}=0.8$, and gain floor $G_{\min}=0.1$, compute posterior speech presence probability $p_s$, OM-LSA geometric gain $G_{\mathrm{geo}}=G_{H_1}^{p_s}G_{\min}^{1-p_s}$, and same-weight arithmetic mix $G_{\mathrm{arith}}=p_s G_{H_1}+(1-p_s)G_{\min}$ across $q_0\in\{0.5,\,0.2,\,0,\,1\}$, and explain the interior versus endpoint behavior via the AM–GM inequality.

**Reference Answer**:

1. $A=(2+5/3+2)/3=17/9$ and $C=(0-1/3+2/3)/3=1/9$, giving $\hat\phi_{n,\mathrm{in}}=16/9$. Expanding the sum over all $M(M-1)/2$ pairs (each sensor's auto-spectrum $\Phi_{ii}$ pairs once with the other $M-1$ sensors) gives

    $$\begin{aligned}
    &\sum_{1\le i<j\le M}\hat{\mathbb E}[|x_i-x_j|^2]\\
    &\quad=\sum_{1\le i<j\le M}\bigl(\Phi_{ii}+\Phi_{jj}-2\operatorname{Re}\Phi_{ij}\bigr)\\
    &\quad=(M-1)\sum_{i=1}^M\Phi_{ii}
      -2\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij}\\
    &\quad=M(M-1)(A-C).
    \end{aligned}$$

    Dividing by $M(M-1)$ proves $A-C=\frac{1}{M(M-1)}\sum_{i<j}\hat{\mathbb{E}}[\lvert x_i-x_j\rvert^2]\ge 0$ (here pairwise mean-square differences are $11/3,14/3,7/3$, divided by $6$ equals $16/9$), guaranteeing nonnegativity under uniform averaging; yet noiseless gain mismatch $[1,0.8]^\top$ and phase misalignment $[1,+\mathrm{j}]^\top$ fabricate false noise estimates of $0.02$ and $1$, respectively.

2. Eliminating yields $\sigma_n^2=\frac{A-C}{1-\rho}$ and $\phi_s=\frac{C-\rho A}{1-\rho}$. At $\rho=0.3$ ($A=4,C=3.3$), this recovers $\sigma_n^2=1,\phi_s=3$ exactly, with equal-weight output noise $(1+0.3)/2=0.65$ and Wiener gain $3/3.65=60/73\approx 0.8219$. A $+0.01$ cross-spectrum perturbation incurs $\Delta\widehat{\sigma_n^2}=-0.01/(1-\rho)$: only $-0.0143$ at $\rho=0.3$, yet amplified $100\times$ to $-1.0$ at $\rho=0.99$ (wiping out the noise estimate completely), and singular at $\rho=1$.
3. Here $\nu=\gamma\xi/(1+\xi)=3$ and likelihood ratio $\Lambda=(1+\xi)e^{-\nu}=4e^{-3}\approx 0.199148$. Substituting into Eq. (5-23) gives the four cases below (reproduced by the probability-combination check in the chapter's experiment runner, fixing $G_{H_1}=0.8$ to isolate Bayes blending without running the full LSA integral or MCRA recursion):

| Prior Absence $q_0$ | Speech-Presence Posterior $p_s$ | OM-LSA Geometric Gain $G_{\mathrm{geo}}$ | Arithmetic Mix $G_{\mathrm{arith}}$ |
|---:|---:|---:|---:|
| $0.5$ | $0.833925$ | $0.566382$ | $0.683748$ |
| $0.2$ | $0.952574$ | $0.724870$ | $0.766802$ |
| $0$ | $1.000000$ | $0.800000$ | $0.800000$ |
| $1$ | $0.000000$ | $0.100000$ | $0.100000$ |

By the weighted AM–GM inequality, strict inequality $G_{\mathrm{geo}}<G_{\mathrm{arith}}$ holds throughout the interior $0<p_s<1$ ($q_0=0.5,0.2$), pulling transition-region gains more smoothly toward floor $G_{\min}$ to curb musical noise; equality holds only at the degenerate prior endpoints $q_0=0$ ($p_s=1$, locking at $G_{H_1}=0.8$) and $q_0=1$ ($p_s=0$, locking at $G_{\min}=0.1$).

<a id="e05-08"></a>

#### E05-08: Why Does Target Leakage in MPDR Trigger Self-Cancellation Under Steering Mismatch?

With true white noise $\mathbf I_2$ and fixed constraint $\vec a=[1,1]^\top$, substitute target-contaminated $\mathbf I_2+\eta\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$ ($\eta\in\{0,1,10,100\}$) into Eq. (5-9) per §5.4 MPDR. Compare weights, true target response, and output white-noise power for exact match ($\vec a_{\mathrm{true}}=\vec a$) versus mismatch ($\vec a_{\mathrm{true}}=\vec b=[1,+\mathrm{j}]^\top$).

**Reference Answer**: Under exact match, target power merely shifts feasible objectives by constant $\eta$, holding weights at DSB $[0.5,0.5]^\top$ and white noise at $0.5$. Under mismatch, $\mathbf I_2+\eta\vec b\vec b^H$ is algebraically identical to E05-02's interferer model: $\vec w(\eta)=[1/2+\mathrm{j}\frac{\eta}{2(\eta+1)},\ 1/2-\mathrm{j}\frac{\eta}{2(\eta+1)}]^\top$, giving true target response $\vec w^H\vec b=\frac{1+\mathrm{j}}{2(\eta+1)}$:

| Target SNR $\eta$ | True Target Response $\vec w^H\vec b$ | Output White-Noise Power $\lVert\vec w\rVert_2^2$ |
|---:|---:|---:|
| $0$ | $0.5+0.5\mathrm{j}$ | $0.500000$ |
| $1$ | $0.25+0.25\mathrm{j}$ | $0.625000$ |
| $10$ | $(1+\mathrm{j})/22$ | $0.913223$ |
| $100$ | $(1+\mathrm{j})/202$ | $0.990148$ |

The higher the input SNR ($\eta=100$), the more severely MPDR self-cancels the mismatched target (over $43\ \mathrm{dB}$ attenuation) while nearly doubling output white noise.

<a id="e05-09"></a>

#### E05-09: Why Might Four Microphones Fail to Sample Four First-Order Spherical Harmonics?

Using the unnormalized real basis $[1,x,y,z]$ spanning the same 4D space as $l=0,1$ in Eq. (5-24), compare the $4\times 4$ sampling matrix $\mathbf A$, Gram matrix, rank, singular values, and condition number for four equatorial points $(\pm 1,0,0),(0,\pm 1,0)$ versus four regular-tetrahedron vertices $\frac{1}{\sqrt 3}(\pm 1,\pm 1,\pm 1)$ (even number of minus signs).

**Reference Answer**: All four equatorial points have $z=0$, making column $4$ identically zero: $\mathbf A_{\mathrm{eq}}^\top\mathbf A_{\mathrm{eq}}=\operatorname{diag}(4,2,2,0)$, singular values $[2,\sqrt 2,\sqrt 2,0]$, rank $3$ (infinite condition number), and a complete vertical dipole blind spot.

Regular-tetrahedron vertices achieve full rank $4$ with $\mathbf A_{\mathrm{tet}}^\top\mathbf A_{\mathrm{tet}}=\operatorname{diag}(4,4/3,4/3,4/3)$, singular values $[2,2/\sqrt 3,2/\sqrt 3,2/\sqrt 3]$, and condition number $\sqrt 3$ in this real basis (reaching the optimal $1$ under Eq. (5-24)'s orthonormal spherical harmonics)—explaining why FOA capsule arrays universally adopt regular tetrahedra (connecting to [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)).

<a id="e05-10"></a>

#### E05-10: Why Does Sample-by-Sample GSC Require Freezing Target Leakage?

In a $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ ($32000$-sample) time-domain GSC pipeline, target $s[n]$ speaks only on $[0.6,2.0)\ \mathrm{s}$ and interferer $i[n]$ only on $[0,0.5)\ \mathrm{s}$; a $-4\%$ target gain error on Mic $2$ yields $d=0.98s+0.75i$ and blocking output $u=0.02s+0.25i$.

Running real sample-by-sample NLMS via Eq. (5-18) ($h=0,\ \mu_{\mathrm{step}}=0.1,\ \varepsilon=10^{-8}$), predict and verify projection gain $g_p$ and normalized RMSE over steady-state window $[16000,30000)$ across "always-adapt" versus "freeze after interferer" using the four synthetic WAVs below:

- [Target Reference](../codes/chapters/ch05/audio/gsc_reference.wav) | [Dual-Mic Input](../codes/chapters/ch05/audio/gsc_array.wav) | [Always-Adapt Output](../codes/chapters/ch05/audio/gsc_always_adapt.wav) | [Gate-Frozen Output](../codes/chapters/ch05/audio/gsc_gate_frozen.wav)

**Reference Answer**: During $[0,0.5)\ \mathrm{s}$, $h$ converges to $0.75/0.25=3$ to cancel the interferer; once target speech starts at $0.6\ \mathrm{s}$, the frozen chain preserves $0.98s-3(0.02s)=0.92s$, whereas the always-adapt chain grows rapidly toward $0.98/0.02=49$ and cancels the target speech. Steady-state `PCM16` measurements (see [Section 8.1 of the Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#81-correlated-noise-averaging-and-gsc-target-leakage-freezing-main-manifest-8-wavs-e01-03-e05-10)): always-adapt gives $g_p=0.0000$, normalized error $1.0000$; gate-frozen gives $g_p=0.9200$, normalized error $0.0800$.

<a id="e05-11"></a>

#### E05-11: Reference Image, Scale Distortion, and Full-Rank Breakdown Across GEV, Souden MVDR, and MWF

Fixing $\mathbf R_{nn}=\operatorname{diag}(2,1)$ and source power $\phi_s=3$, test two parts of §5.9.1's unity:

1. **Scaling and total MSE**: with $\vec a=[1,1]^\top$ and $\mathbf R_{ss}=3\vec a\vec a^H$ (reference Mic $1$), compare GEV eigenvector $\vec v$ normalized to $v_2=1$, $2\vec v$, MVDR, and standard MWF ($\mu=1$) in output SNR and reference MSE.
2. **Souden complex reference image and full-rank breakdown**: switch to unnormalized $\vec b=[2,1+\mathrm{j}]^\top$ ($\mathbf R_{ss}=3\vec b\vec b^H$), compute Eq. (5-27) Souden weights $\vec w_{S,r}$ for $r=1,2$, and compare against Mic-$2$ MWF; finally switch to full-rank target $\mathbf R_{ss}=\operatorname{diag}(2,1)$, $\mathbf R_{nn}=\mathbf I_2$ ($r=1$) and contrast general Eq. (5-13) against rank-$1$ trace shortcuts and Souden trace normalization.

**Reference Answer**:

1. First compute $\mathbf R_{nn}^{-1}\vec a=[1/2,1]^\top$ and $q=\vec a^H\mathbf R_{nn}^{-1}\vec a=3/2$, giving identical peak output SNR $\lambda_{\max}=\phi_s q=3\times\frac{3}{2}=4.5$, MVDR weights $\frac{2}{3}[1/2,1]^\top=[1/3,2/3]^\top$, and standard MWF ($\mu=1$) scaled by $G_1=\frac{4.5}{1+4.5}=9/11$ to $[3/11,6/11]^\top$; total MSE $J_s+J_n$ varies dramatically across scales:

| Weight Scheme | Target Response $g$ | Output Noise $J_n$ | Target Distortion $J_s$ | Total MSE $J_s+J_n$ |
|---|---:|---:|---:|---:|
| GEV $\vec v=[1/2,1]^\top$ | $3/2$ | $3/2$ | $3/4$ | $9/4\ (2.25)$ |
| $2\vec v=[1,2]^\top$ | $3$ | $6$ | $12$ | $18$ |
| MVDR $[1/3,2/3]^\top$ | $1$ | $2/3$ | $0$ | $2/3\ (\approx 0.6667)$ |
| MWF $[3/11,6/11]^\top$ | $9/11$ | $54/121$ | $12/121$ | $6/11\ (\approx 0.5455)$ |

2. For $\vec b=[2,1+\mathrm{j}]^\top$, $\mathbf R_{nn}^{-1}\vec b=[1,\,1+\mathrm j]^\top$ gives $q_b=2\cdot 1+|1+\mathrm j|^2=4$, $\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})=\phi_s q_b=12$, and $\vec w_{S,r}=b_r^*\mathbf R_{nn}^{-1}\vec b/4$: reference Mic $1$ yields $\vec w_{S,1}=[1/2,(1+\mathrm{j})/2]^\top$ (target response $2$, noise $1$); reference Mic $2$ yields $\vec w_{S,2}=[(1-\mathrm{j})/4,1/2]^\top$ (preserving complex reference image $1+\mathrm{j}$ exactly, noise $1/2$), while Mic-$2$ MWF scales it by $12/13$ to total MSE $6/13<1/2$. Under full-rank $\mathbf R_{ss}=\operatorname{diag}(2,1),\ \mathbf R_{nn}=\mathbf I_2$: general Eq. (5-13) gives $\operatorname{diag}(3,2)^{-1}[2,0]^\top=[2/3,0]^\top$, whereas misapplying rank-$1$ trace denominator $1+\operatorname{tr}\mathbf R_{ss}=4$ wrongly produces $[1/2,0]^\top$; meanwhile Souden trace normalization yields $[2,0]^\top/3=[2/3,0]^\top$ with reference distortion $(2/3-1)^2\cdot 2=2/9$, losing distortionlessness.

<a id="e05-12"></a>

#### E05-12: Mask Nonnegativity, Effective Sample Size, and Rank Jumps from Per-Channel Pre-Filtering

Verify two mathematical boundaries of §5.9 mask statistics:

1. **Nonnegativity and Kish $N_{\mathrm{eff}}$**: on orthogonal frames $\vec x_1=[1,0]^\top,\vec x_2=[0,1]^\top$ in Eq. (5-25) ($\epsilon=10^{-12}$), explain why negative masks $[2,-1]$ must be rejected, and compare weight sum $W$, nonzero frame count, and effective sample size $N_{\mathrm{eff}}=(\sum_\ell m_\ell)^2/\sum_\ell m_\ell^2$ across $[1,1]$, $[1,0]$, and tiny equal masks $[c,c]$ with $0<c\ll\epsilon$.
2. **Per-channel square-root mask pre-filtering**: on two identical frames $\vec x_1=\vec x_2=[1,1]^\top$ (true rank $1$), form $\vec z_\ell=\sqrt{\vec m_\ell}\odot\vec x_\ell$ before averaging outer products; compare constant unequal masks $\vec m_1=\vec m_2=[1,1/4]^\top$ and alternating masks $\vec m_1=[1,1/4]^\top,\vec m_2=[1/4,1]^\top$ on RTF and covariance rank (see [Middelberg et al., 2026 preprint §3.1](https://arxiv.org/pdf/2607.26623)).

**Reference Answer**:

1. Negative mask $[2,-1]$ produces indefinite $\operatorname{diag}(2,-1)$, violating power nonnegativity and breaking solvers; among nonnegative masks, $[1,0]$ is rank-deficient $\operatorname{diag}(1,0)$, while tiny equal masks $[c,c]$ have $2$ nonzero frames and $N_{\mathrm{eff}}=2$ yet weight sum $W=2c\ll\epsilon$ triggers denominator floor $D=\epsilon$, rescaling the output from $\frac{1}{2}\mathbf I_2$ down to $(c/\epsilon)\mathbf I_2$ and breaking scalar scale invariance. Uniform positive rescaling should preserve the normalized covariance and Kish count, so a small $W$ alone is not evidence of insufficient observations; activity evidence requires mask calibration and effective-sample assessment.
2. Constant unequal masks fabricate pseudo-RTF $\widetilde{\vec a}=[1,1/2]^\top$; designing MVDR $[4/5,2/5]^\top$ on it and applying it to raw $[1,1]^\top$ creates $6/5=1.2$ ($20\%$ gain distortion). Alternating masks yield $\mathbf R_{\mathrm{alt}}=\begin{bmatrix}5/8&1/2\\1/2&5/8\end{bmatrix}$ with eigenvalues $[9/8,1/8]$, **increasing matrix rank from $1$ to $2$**, whereas a shared scalar mask (mean $5/8$) strictly preserves rank $1$ and true RTF $[1,1]^\top$.

<a id="e05-13"></a>

#### E05-13: Why Does a Worst-Case Norm-Ball Constraint Not Hold Unit Nominal Gain?

For $2$-mic nominal steering $\vec a_0=[1,1]^\top$, white noise $\mathbf R_{nn}=\mathbf I_2$, and uncertainty ball $\|\vec e\|_2\le\epsilon_a=0.2$, solve §5.4.1's worst-case optimization analytically without a convex solver, and verify nominal response and true $G_{\mathrm{WNG}}$.

**Reference Answer**: Worst-case gain over the ball is $\max(0,|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2)$, converting the problem to

$$\min_{\vec w}\;\|\vec w\|_2^2,\qquad \text{s.t.}\;|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2\ge 1.\tag{5-31}$$

By Cauchy–Schwarz $|\vec w^H\vec a_0|\le\sqrt 2\|\vec w\|_2$, the constraint requires $(\sqrt 2-\epsilon_a)\|\vec w\|_2\ge 1$, giving norm lower bound $\|\vec w\|_2\ge 1/(\sqrt 2-\epsilon_a)$ for $\epsilon_a<\sqrt 2$. Choosing collinear real weights $\vec w=[t,t]^\top$ ($\|\vec w\|_2=\sqrt 2 t$) attains equality at $\sqrt 2 t=1/(\sqrt 2-\epsilon_a)$, i.e., $t=1/(2-\sqrt 2\epsilon_a)\approx 0.582358$.

Nominal gain is $2t\approx 1.164716>1$ because nominal gain must sit above $1$ so that subtracting the uncertainty disk $\epsilon_a\|\vec w\|_2\approx 0.164716$ lands worst-case gain exactly on $1$.

At $\epsilon_a\ge\sqrt 2$, the ball contains zero and the problem is infeasible. Evaluate nominal WNG from full Eq. (5-3), $G_{\mathrm{WNG}}=(2t)^2/(2t^2)=2$, rather than $1/\|\vec w\|_2^2\approx 1.4743$.

<a id="e05-14"></a>

#### E05-14: Local Complex-Response Flatness vs. Total Noisy Dual-Tone MSE Under Derivative Constraints

Using §5.5 Figure 50's $3$-mic array ($[-0.04,0,0.04]\ \mathrm{m},\ f_s=16\ \mathrm{kHz}$) and $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$, compare single-constraint MVDR $\vec w_V=[4,2,1]^\top/7$ and zero-derivative LCMV $\vec w_D=[4,5,4]^\top/13$.

The test signal is a dual-tone cosine arriving at offset $\theta_s\approx 7.8439^\circ$, where $1\ \mathrm{kHz}$ and $3\ \mathrm{kHz}$ correspond to $\phi=0.1,0.3\ \mathrm{rad}$ with amplitude $0.08$ each, in white noise of variance $0.02^2\operatorname{diag}(1,2,4)$. Verify complex responses at $\phi=0.2\ \mathrm{rad}$, and compare analytical expected MSE against actual float and `PCM16` readback MSE over $[2400,29600)$ using the synthetic WAVs below:

- [Common Reference](../codes/chapters/ch05/derivative_audio/derivative_reference.wav) | [3-Mic Observation](../codes/chapters/ch05/derivative_audio/derivative_array.wav) | [Single-Constraint Output](../codes/chapters/ch05/derivative_audio/derivative_single.wav) | [Derivative-Constrained Output](../codes/chapters/ch05/derivative_audio/derivative_constrained.wav) | [Standalone audio manifest](../codes/chapters/ch05/derivative_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

**Reference Answer**: At $\phi=0.2\ \mathrm{rad}$, $B_V(0.2)\approx 0.985762-0.085144\mathrm{j}$ (noticeable imaginary phase bias) whereas $B_D(0.2)\approx 0.987733$ (purely real). With per-tone steady-state power $0.0032$, clean target distortion $P_{\mathrm{err},s}=0.0032(|B(0.1)-1|^2+|B(0.3)-1|^2)$ plus expected noise compares against measured total MSE as follows:

| Fixed Weight Scheme | Expected Target Distortion | Expected Output Noise | Expected Total MSE | Actual Float Total MSE | Actual `PCM16` Total MSE |
|---|---:|---:|---:|---:|---:|
| Single-Constraint MVDR $[4,2,1]^\top/7$ | $6.0486\times 10^{-5}$ | $2.2857\times 10^{-4}$ | $2.8906\times 10^{-4}$ | $2.8562\times 10^{-4}$ | $2.8563\times 10^{-4}$ |
| Zero-Derivative LCMV $[4,5,4]^\top/13$ | $2.4476\times 10^{-6}$ | $3.0769\times 10^{-4}$ | $3.1014\times 10^{-4}$ | $3.0708\times 10^{-4}$ | $3.0709\times 10^{-4}$ |

Zero-derivative constraints slash complex target distortion by nearly $25\times$, yet admitting more noisy Mic-$3$ variance raises total MSE slightly by $\approx 7.3\%$ at this noise level (tiny float-vs.-expected differences come from finite $27200$-sample noise realization and sample cross-terms).

<a id="e05-15"></a>

#### E05-15: Identical Per-Bin SNR—Why Does Cross-Frequency Phase Rotation Still Corrupt the Waveform?

Using §5.9 Figure 68's dual-tone model with $500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$ cosines of amplitude $0.1$ each (steady-state window $[2400,29600)$ of $27200$ samples), hold the $500\ \mathrm{Hz}$ weight fixed and scale the $1500\ \mathrm{Hz}$ weight by $c=-1$ (**high-frequency sign flip**) and $c=+\mathrm{j}$ (**high-frequency quadrature**). Compute steady-state power, reference error power $P_e$, and NMSE, prove that no constant global delay $\tau$ can compensate either distortion, and listen to the three synthetic WAVs below:

- [Original Phase Reference](../codes/chapters/ch05/phase_audio/phase_reference.wav) | [High-Frequency Sign Flip](../codes/chapters/ch05/phase_audio/phase_flip.wav) | [High-Frequency Quadrature](../codes/chapters/ch05/phase_audio/phase_quadrature.wav) | [Standalone audio manifest](../codes/chapters/ch05/phase_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

**Reference Answer**: Because $\widetilde Y=c^*Y$, $c=-1$ produces $y_F=0.1(C_{500}-C_{1500})$ while $c=+\mathrm{j}$ multiplies output by $-\mathrm{j}$ to convert cosine into sine, $y_Q=0.1(C_{500}+S_{1500})$. All three share exact analytical steady-state power $0.01$, while error power and `PCM16` NMSE diverge:

| Synthetic Signal | Analytical Steady-State Power | Analytical Error Power $P_e$ | Analytical NMSE | Actual `PCM16` NMSE |
|---|---:|---:|---:|---:|
| Original phase reference $s$ | $0.01$ | $0$ | $0$ | $0$ |
| High-frequency sign flip $y_F$ | $0.01$ | $0.02$ | $2$ | $2.000030$ |
| High-frequency quadrature $y_Q$ | $0.01$ | $0.01$ | $1$ | $1.000036$ |

**Proof of non-compensability by constant delay**: Suppose $y(t)=s(t-\tau)$ for some constant $\tau$. Zero phase shift at $500\ \mathrm{Hz}$ forces $500\tau=l\in\mathbb Z$, implying $1500\tau=3l\in\mathbb Z$, which can never equal the half-integer $m+1/2$ needed for sign flip or quarter-integer $m+1/4$ needed for quadrature. Q.E.D.

<a id="e05-16"></a>

#### E05-16: Low-Frequency White-Noise Amplification and $5^\circ$ Gasket Leakage in a First-Order DMA

Take a compact endfire $2$-mic first-order cardioid DMA ($\alpha=1$, $d=1\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, equalized to exact unit on-axis gain). Derive the exact equalized linear WNG formula, compute $\mathrm{WNG}_{\mathrm{dB}}$ at $200\ \mathrm{Hz}$ and $100\ \mathrm{Hz}$, and evaluate the rear $180^\circ$ residual magnitude gain at $200\ \mathrm{Hz}$ when Mic $2$ suffers a $\delta\phi=+5^\circ$ gasket-leakage phase shift.

**Reference Answer**: Raw cardioid ($\alpha=1$) on-axis response is $B_{\mathrm{raw}}(f,0^\circ)=1-e^{-\mathrm j 2\kappa d}=2\mathrm j e^{-\mathrm j\kappa d}\sin(\kappa d)$ with magnitude $2|\sin(\kappa d)|$ and $\|\vec w_{\mathrm{raw}}\|_2^2=2$; under a Mic-$2$ leakage phase shift $e^{+\mathrm j\delta\phi}$, raw rear response at $180^\circ$ is $1-e^{+\mathrm j\delta\phi}$ (magnitude $2\sin(\delta\phi/2)$). Normalizing by nominal on-axis gain gives exact equalized WNG and $180^\circ$ leakage magnitude:

$$\begin{aligned}
G_{\mathrm{WNG}}(f)&=2\sin^2(\kappa d),\\
|B_{\mathrm{leak}}(f,180^\circ)|&=\frac{\sin(\delta\phi/2)}{\sin(\kappa d)}.
\end{aligned}\tag{5-32}$$

- **$200\ \mathrm{Hz}$** ($\kappa_1 d\approx 0.036637\ \mathrm{rad}\approx 2.10^\circ$): $G_{\mathrm{WNG}}\approx 2.6833\times 10^{-3}\implies\mathrm{WNG}_{\mathrm{dB}}\approx -25.71\ \mathrm{dB}$;
- **$100\ \mathrm{Hz}$** ($\kappa_2 d\approx 0.018318\ \mathrm{rad}$): $G_{\mathrm{WNG}}\approx 6.7105\times 10^{-4}\implies\mathrm{WNG}_{\mathrm{dB}}\approx -31.73\ \mathrm{dB}$ (dropping another $6.02\ \mathrm{dB}$ per descending octave);
- **$5^\circ$ gasket leak ($200\ \mathrm{Hz}$)**: $|B_{\mathrm{leak}}|=\sin(2.5^\circ)/\sin(0.036637)\approx\mathbf{1.1909}$ ($+1.52\ \mathrm{dB}$ relative to the nominal unit front response). Under that same mismatch, raw front response becomes $1-e^{\mathrm j(\delta\phi-2\kappa d)}$, giving actual front magnitude $|B_{\mathrm{mis}}(0^\circ)|=|\sin(\delta\phi/2-\kappa d)|/\sin(\kappa d)\approx 0.191$ and an actual rear/front ratio of $20\log_{10}(1.1909/0.1910)\approx 15.90\ \mathrm{dB}$ because $5^\circ$ parasitic phase shift is over twice the $2.10^\circ$ true acoustic phase difference (pure-NumPy implementation in the [DMA & Kronecker module](../codes/chapters/ch05/core/dma_kronecker.py)).

<a id="e05-17"></a>

#### E05-17: When Is Planar Kronecker Decomposition Exact—and When Does It Collaterally Wipe Out Bystanders?

Consider a $2\times 2$ uniform rectangular planar array with $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$ and broadside target $(0,0)$:

1. **Exact equivalence under separable noise**: set $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$, where

    $$\mathbf R_x=\begin{bmatrix}2&-\mathrm{j}\\\mathrm{j}&2\end{bmatrix},\qquad
    \mathbf R_y=\operatorname{diag}(1,3).$$

    Prove that Kronecker MVDR equals joint $4\times 4$ MVDR and compute the complex weights.

2. **Cross-hair nulls under an oblique interferer**: switch to white noise $\mathbf I_4$ plus a single oblique point interferer at $(\pi/2,\pi/2)$, comparing separable nulling beams against joint $4\times 4$ LCMV on $G_{\mathrm{WNG}}$ and bystander $(\pi/2,0)$ power.

**Reference Answer**:

1. By $(\mathbf A\otimes\mathbf B)^{-1}=\mathbf A^{-1}\otimes\mathbf B^{-1}$ and the mixed-product property, separable noise factors joint MVDR identically into the Kronecker product of two 1D MVDRs. On an $8\times 8$ array this factorization cuts $O(M^3)$ solves by $256\times$ (see [Yang et al., *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683768), [Cohen, Benesty, and Chen, *IEEE/ACM TASLP*, 2019](https://doi.org/10.1109/TASLP.2019.2895241), and J. Benesty, I. Cohen, and J. Chen, *Array Processing: Kronecker Product Beamforming*, Springer, 2019):

    $$\begin{aligned}
    \vec w_{\mathrm{joint}}
    &=\frac{(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y)}{q_x q_y}\\
    &=\vec w_x\otimes\vec w_y=\vec w_{\mathrm{kron}}.
    \end{aligned}\tag{5-33}$$

    Inverting each 1D factor gives $\mathbf R_x^{-1}=\frac{1}{3}\begin{bmatrix}2&\mathrm j\\-\mathrm j&2\end{bmatrix}$, $q_x=4/3\implies\vec w_x=\frac{1}{4}[2+\mathrm{j},2-\mathrm{j}]^\top$, and $\mathbf R_y^{-1}=\operatorname{diag}(1,1/3)$, $q_y=4/3\implies\vec w_y=\frac{1}{4}[3,1]^\top$.

    Their Kronecker product yields $\vec w_{\mathrm{kron}}=\frac{1}{16}[6+3\mathrm{j},\,2+\mathrm{j},\,6-3\mathrm{j},\,2-\mathrm{j}]^\top$, achieving minimum output noise $1/(q_x q_y)=9/16$.

2. A single oblique point interferer $\vec a_i=[1,\mathrm{j},\mathrm{j},-1]^\top$ breaks covariance separability. Separable patterns $B(\psi_x,\psi_y)=B_x(\psi_x)B_y(\psi_y)$ can only carve full-row or full-column "cross-hair troughs"; for joint $4\times 4$ LCMV with $\mathbf C=[\vec a_0,\vec a_i]$, forming the $2\times 2$ Gram matrix $\mathbf G=\mathbf C^H\mathbf C=\begin{bmatrix}4&2\mathrm j\\-2\mathrm j&4\end{bmatrix}$ ($\det\mathbf G=12$, $\mathbf G^{-1}=\frac{1}{12}\begin{bmatrix}4&-2\mathrm j\\2\mathrm j&4\end{bmatrix}$) gives $\vec w_{\mathrm{joint}}=\mathbf C\mathbf G^{-1}[1,0]^\top=\frac{1}{6}(2\vec a_0+\mathrm j\vec a_i)=\frac{1}{6}[2+\mathrm{j},1,1,2-\mathrm{j}]^\top$ with a localized point null. Evaluating the bystander direction $(\pi/2,0)$ with steering $\vec a_{\mathrm{by}}=[1,\mathrm j]^\top\otimes[1,1]^\top=[1,1,\mathrm j,\mathrm j]^\top$ gives $\vec w_{\mathrm{joint}}^H\vec a_{\mathrm{by}}=\frac{1}{6}[(2-\mathrm j)+1+\mathrm j+(2+\mathrm j)\mathrm j]=\frac{1+\mathrm j}{3}$ and preserved power $|\frac{1+\mathrm j}{3}|^2=2/9\approx 0.222$:

| Beamforming Design | $(0,0)$ Target | $(\pi/2,\pi/2)$ Interferer | Linear $G_{\mathrm{WNG}}$ | Bystander $(\pi/2,0)$ Preserved Power |
|---|---:|---:|---:|---:|
| Dual-subarray nulling Kronecker | $1$ | $0$ | $1.00$ ($0.00\ \mathrm{dB}$) | **$0$ (completely attenuated)** |
| $x$-only nulling Kronecker | $1$ | $0$ | $2.00$ ($3.01\ \mathrm{dB}$) | **$0$ (entire column attenuated)** |
| **Joint $4\times 4$ LCMV** | **$1$** | **$0$** | **$3.00$ ($4.77\ \mathrm{dB}$)** | $2/9\approx 0.222$ (nonzero transmission; approximately $6.53\ \mathrm{dB}$ attenuation) |

<a id="e05-18"></a>

#### E05-18: Both Ears Preserve the Target—Does the Interferer's Spatial Cue Survive?

On a $3$-mic array with target $\vec a=[1,1,1]^\top$, interferer $\vec b=[1,-1,1]^\top$, left/right references at Mics $1$ and $2$ (original interferer right/left ratio $b_{\mathrm{R}}/b_{\mathrm{L}}=-1$, out of phase), and white noise $\mathbf R_{nn}=\mathbf I_3$, hand-calculate binaural BMVDR versus Eq. (5-12) BLCMV ($\eta=1/3$) weights, comparing interferer outputs and right/left complex ratios.

**Reference Answer**: BMVDR collapses both ears to $[1,1,1]^\top/3$, giving identical interferer outputs $+1/3$ and collapsing the right/left ratio from $-1$ to $+1$ (pulling the interferer straight onto the target center).

For BLCMV with $\mathbf C=[\vec a,\vec b]$, compute $\mathbf G=\mathbf C^H\mathbf C=\begin{bmatrix}3&1\\1&3\end{bmatrix}$ and $\mathbf G^{-1}=\frac{1}{8}\begin{bmatrix}3&-1\\-1&3\end{bmatrix}$. Substituting into $\vec w_e=\mathbf C\mathbf G^{-1}[1,\eta b_e^*]^\top$ gives left ($b_{\mathrm L}=1$) $\mathbf G^{-1}[1,1/3]^\top=[1/3,0]^\top\implies\vec w_{\mathrm L}=[1,1,1]^\top/3$ and right ($b_{\mathrm R}=-1$) $\mathbf G^{-1}[1,-1/3]^\top=[5/12,-1/4]^\top\implies\vec w_{\mathrm R}=[1,4,1]^\top/6$:

| Binaural Scheme | Left Weight $\vec w_{\mathrm{L}}$ | Right Weight $\vec w_{\mathrm{R}}$ | Interferer Output $(Y_{\mathrm{L}},Y_{\mathrm{R}})$ | Interferer Right/Left Ratio |
|---|---|---|---|---|
| Raw reference passthrough | $[1,0,0]^\top$ | $[0,1,0]^\top$ | $(1,\ -1)$ | $-1$ (out of phase) |
| Binaural BMVDR | $[1,1,1]^\top/3$ | $[1,1,1]^\top/3$ | $(1/3,\ +1/3)$ | $+1$ (collapsed onto target) |
| Binaural BLCMV ($\eta=1/3$) | $[1,1,1]^\top/3$ | $[1,4,1]^\top/6$ | $(1/3,\ -1/3)$ | $-1$ (anti-phase preserved) |

<a id="e05-19"></a>

#### E05-19: Preserving One Directional Ratio—Is Ambient Background Spatiality Preserved Too?

Using E05-18's three binaural weight pairs under unit white noise $\mathbf R_{vv}=\mathbf I_3$, compute per-ear background powers $P_e=\|\vec w_e\|_2^2$, interaural cross-power $C_{\mathrm{LR}}=\vec w_{\mathrm{L}}^H\vec w_{\mathrm{R}}$, and normalized interaural coherence magnitude $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm{L}}P_{\mathrm{R}}}$.

**Reference Answer**: Raw passthrough gives $P_{\mathrm{L}}=P_{\mathrm{R}}=1, C_{\mathrm{LR}}=0$ (zero coherence, retaining this example's zero-coherence reference background; naturalness still requires listening evaluation), while BMVDR gives $P_{\mathrm{L}}=P_{\mathrm{R}}=C_{\mathrm{LR}}=1/3$ (coherence collapses to $1$).

BLCMV gives $P_{\mathrm{L}}=1/3$, $P_{\mathrm{R}}=1/2$, and $C_{\mathrm{LR}}=1/3$, yielding coherence magnitude $\frac{1/3}{\sqrt{(1/3)(1/2)}}=\sqrt{2/3}\approx 0.8165$ ($\mathrm{MSC}=2/3$). On a $3$-mic array, adding the interferer constraint leaves only $1$ DOF, so preserving the point interferer cue still incurs modest right-ear noise and partial background correlation.

<a id="e05-20"></a>

#### E05-20: If the Interferer Is Nulled Completely, Can Its Interaural Phase Still Be Evaluated?

Complete three checks based on E05-18:

1. Set interferer scaling to hard null $\eta=0$, find the weights, and inspect the right/left ratio;
2. Change interferer steering to complex $\vec b=[1,+\mathrm{j},1]^\top$ with $\eta=1/3$ and state the conjugated constraint entry for Eq. (5-11) on the right ear;
3. Listen on headphones to the four common-gain stereo synthetic WAVs containing a $500\ \mathrm{Hz}$ target, a $1500\ \mathrm{Hz}$ anti-phase interferer, and a $750/1000/1250\ \mathrm{Hz}$ orthogonal background:

- [Raw Left/Right Reference Passthrough](../codes/chapters/ch05/binaural_beamforming_audio/binaural_input.wav) | [Binaural BMVDR](../codes/chapters/ch05/binaural_beamforming_audio/binaural_bmvdr.wav) | [Binaural BLCMV ($\eta=1/3$)](../codes/chapters/ch05/binaural_beamforming_audio/binaural_blcmv.wav) | [Binaural Interferer Null ($\eta=0$)](../codes/chapters/ch05/binaural_beamforming_audio/binaural_null.wav) | [Standalone audio manifest](../codes/chapters/ch05/binaural_beamforming_audio/MANIFEST.json) | [Audio parameters & reproduction notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)

**Reference Answer**:

1. At $\eta=0$, reusing E05-18's $\mathbf G=\begin{bmatrix}3&1\\1&3\end{bmatrix}$ yields $\mathbf G^{-1}[1,0]^\top=[3/8,-1/8]^\top\implies[1,2,1]^\top/4$ at both ears, zeroing the interferer into a $0/0$ ratio—IPD benchmarks should enforce a residual-energy threshold.
2. For $b_{\mathrm{R}}=+\mathrm{j}$, desired right-ear response $\vec w_{\mathrm{R}}^H\vec b=+\mathrm{j}/3$ requires passing conjugate $f_{2,\mathrm{R}}=-\mathrm{j}/3$ into Eq. (5-11).
3. Steady-state `PCM16` signed $1500\ \mathrm{Hz}$ cosine amplitudes measure $\approx +0.04000$ in both ears for BMVDR (collapsed in phase), $+0.04000$ and $-0.04000$ for BLCMV (exact anti-phase), and just $\approx 2.8\times 10^{-7}$ quantization floor for the hard-null clip.

---

> 📄 Page Info: 10 figures | [Back to Overview](00_overview.md)
