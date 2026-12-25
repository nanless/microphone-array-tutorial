🌐 [简体中文](../chapters/04_doa-estimation.md) ｜ **English**

> Chapter 4 · [Overview](00_overview.md) | Previous: [Chapter 3](03_array-geometry.md) | Next: [Chapter 5](05_beamforming.md)

---

## 4. Sound Source Localization (Direction of Arrival, DOA)

In engineering practice, sound source localization begins by separating two tasks: finding a direction and determining full coordinates. Direction of Arrival (DOA) gives only the angle of a source relative to the array, which a far-field plane-wave model can support. Full spatial localization additionally estimates source range, typically relying on near-field spherical wavefront curvature or triangulation across distributed baselines.

This chapter begins with two-microphone delay estimation by cross-correlation, then develops grid scanning, geometric solvers and near-field mismatch, adaptive spatial spectra, subspace methods and source counting. The final sections cover sparse recovery, learning-based localization, and theoretical precision bounds.

On a first pass, use Figure 12 in [§4.2](#sec-4-2) to check which microphone receives the signal first, the delay in sample periods, and the side of the array indicated by the estimated angle. Then read [§4.3](#sec-4-3) to see how several microphone pairs select a location together. When you need to distinguish overlapping speakers, continue to subspace methods and source counting in [§4.6](#sec-4-6).

| Acronym | Full Term | Role in This Chapter |
|---|---|---|
| TDOA | Time Difference of Arrival | Relative arrival-time difference of a single source between two microphones |
| GCC / PHAT | Generalized Cross-Correlation; Phase Transform | Weights the cross-spectrum in the frequency domain before inverse transformation to extract delay from the peak |
| SRP | Steered Response Power | Aggregates pairwise cross-correlation responses across microphone pairs at candidate geometric positions |
| ULA / UCA | Uniform Linear Array; Uniform Circular Array | Two canonical benchmark array geometries |
| MUSIC | Multiple Signal Classification | Tests orthogonality between candidate steering vectors and the observed noise subspace |
| ESPRIT | Estimation of Signal Parameters via Rotational Invariance Techniques | Exploits translational or phase-mode invariance to solve multiple source directions in closed form |
| MVDR | Minimum Variance Distortionless Response | Minimizes total array output power subject to unit gain in the candidate direction |
| DRR / RIR | Direct-to-Reverberant Ratio; Room Impulse Response | Energy ratio of direct sound to reflections, and acoustic room propagation impulse response |
| DFT / IDFT | Discrete Fourier Transform; Inverse DFT | FFT (Fast Fourier Transform) and IFFT are fast algorithms for computing them |
| STFT | Short-Time Fourier Transform | Slices multichannel time-domain waveforms into per-frequency, per-frame complex phasor observations |

Throughout this chapter, column vectors are denoted with arrows ($\vec a,\vec w,\vec x$), matrices in upright bold capitals ($\mathbf A,\mathbf I$), and spatial covariance matrices with double subscripts ($\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$). Finite-snapshot sample estimates carry a hat ($\hat{\mathbf R}_{xx}$) to distinguish them from scalar cross-correlation functions $R_{x_1x_2}(\tau)$ and integer-lag correlation sequences $R[l]$.

In addition, complex conjugate transpose is written $^H$, real transpose $^\top$, the imaginary unit upright $\mathrm{j}$, and expectation $\mathbb{E}[\cdot]$; $M$ denotes the number of microphone channels and $K$ the number of sources. Throughout the chapter, eigenvalues are ordered **descending** by default: $\lambda_1\ge\lambda_2\ge\cdots\ge\lambda_M$. Whenever snapshot statistics, Hermitian eigendecomposition, or complex vector derivatives arise, cross-reference [Chapter 0 Mathematical Foundations](00_math-foundations.md#sec-0-6) and [Appendix A Mathematical Tools](16_appendix-symbols-math.md).

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§4.1` → `§4.2` (GCC-PHAT sign & subsample) → `§4.3` → `§4.4` → `§4.5` → `§4.6.1–4.6.2` (ULA MUSIC/ESPRIT) → `§4.6.5` → `§4.8` | Master delay conventions and subsample estimation, SRP-PHAT scanning, geometric/near-field solvers, Capon/MUSIC/ESPRIT core, AIC/MDL source counting, and resolution/CRLB limits |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§4.2` (WDO/DUET), `§4.6.2` (UCA-ESPRIT), `§4.6.3` (wideband focusing), `§4.6.4` (DPD/CDR), `§4.7` (sparse/atomic-norm/neural SELD) | Explore sparse dual-mic TF localization, circular phase modes and Bessel nulls, CSSM/RSS/WAVES/TOPS wideband focusing, direct-path frame screening, and gridless/learned localization |

> **Scope & Reproduction Note**: Companion synthetic WAVs verify delay signs, subsample alignment, and covariance rank behavior (shared conventions in the [15-Minute Quick-Start](00a_quickstart.md); full script index in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)). Run `E04-01`–`E04-07` and `E04-09` via the [cross-chapter spatial exercise module](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), `E04-08` via the [two-source resolution Monte Carlo script](../codes/chapters/ch04/doa_resolution_trials.py), `E04-10`–`E04-11` via the [spatial precision](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py) and [spatial model exercise modules](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py), and `E04-12`–`E04-24` via the [Chapter 4 experiment suite](../codes/chapters/ch04/chapter04_experiments.py).

<a name="sec-4-1"></a>

### 4.1 Overview: Four Algorithmic Families

```
Sound Source Localization Algorithms
├── Two-stage methods: estimate pairwise TDOAs first, then solve geometry (§4.2, §4.4)
│     └── Example: GCC-PHAT delay estimation followed by multi-pair geometric and near-field solvers
├── Spatial scanning: inspect candidate directions or positions and pick maximum response (§4.3, §4.5)
│     └── Examples: SRP-PHAT, Bartlett, Capon
├── Subspace methods: relate candidate directions to observed signal and noise subspaces (§4.6)
│     └── Examples: MUSIC, root-MUSIC, ESPRIT, wideband focusing, and AIC/MDL source enumeration
└── Sparse & learning-based methods: exploit directional sparsity or labeled direction data (§4.7)
      └── Examples: LASSO/SBL, atomic norm, neural SELD; require verifying priors or training conditions
```

To build visual intuition for a "spatial spectrum" before diving into equations, Figure 11 plots Bartlett, Capon, and MUSIC spectra side by side on the same two-source narrowband scene. Two true sources sit at $-20^\circ$ and $30^\circ$ ($50^\circ$ apart) in front of an $M=8$ half-wavelength Uniform Linear Array (ULA), with $20\ \mathrm{dB}$ input SNR (total signal power per sensor relative to single-sensor white noise power) and $400$ independent snapshots forming $\hat{\mathbf R}_{xx}$.

To keep matrix inversion numerically stable under finite snapshots, the Capon curve adds a tiny stabilizing noise floor of one part per million along the covariance diagonal (diagonal loading, defined formally in [§4.5](#sec-4-5)); MUSIC is supplied the true source count $K=2$.

Figure 11 intentionally uses a wide $50^\circ$ separation, anechoic free-field propagation, and high SNR solely to reveal the canonical shape of the three spectra. Once reverberant rooms or closely spaced sources enter the picture, peak broadening and merging worsen noticeably; close-source resolution success rates are tested separately via repeated Monte Carlo trials in [§4.8.1](#sec-4-8-1).

![Figure 11 Comparison of DOA spatial spectrum estimators](../figures_en/fig11_doa_spectrum.png)

When reading Figure 11, first distinguish the vertical-axis meanings of the upper and lower panels rather than comparing peak heights across panels:

- **Figure 11(a) — Beam-scanning spatial spectra**: The horizontal axis is candidate azimuth ($-90^\circ$ to $90^\circ$), the vertical axis is output power normalized to each curve's own maximum (in dB), and vertical dashed gray lines with top inverted triangles mark the true DOAs at $-20^\circ$ and $30^\circ$. The solid blue Bartlett spectrum is the average output power of conventional delay-and-sum beamforming steered across azimuth; limited by the $8$-element ULA aperture, its two mainlobes are broad and leave $-12$ to $-18\ \mathrm{dB}$ sidelobe ripples. The dashed red Capon/MVDR spectrum adaptively suppresses off-axis leakage while keeping unit gain in the steered direction, narrowing both main peaks and flattening the non-source background floor to roughly $-26\ \mathrm{dB}$.
- **Figure 11(b) — MUSIC pseudospectrum**: Plots the logarithmic reciprocal of the squared projection energy of each candidate steering vector onto the noise subspace, likewise normalized to $0\ \mathrm{dB}$ at its peak. The solid green curve forms razor-thin needle peaks at $-20^\circ$ and $30^\circ$ because under the ideal model each true steering vector is orthogonal to the noise subspace, driving the projection residual denominator toward zero.

Comparing the two panels directly: without loading, Capon's vertical axis measures physical filtered output power (in dB; loaded scores also include a regularization term, explained in §4.5), whereas MUSIC pseudospectrum height reflects only degree of orthogonality rather than physical source power.

> **Hands-On Sandbox**: Before working through the derivations, open the [DOA Estimation & Spatial Spectrum Sandbox](../assets/readme/lab/doa-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally) to watch GCC-PHAT, Bartlett, and MUSIC respond live. Drag the two source handles or select the *Close-Pair Super-Resolution* preset to observe mainlobe merging; then toggle **Coherent Reflection** on (or pick *Coherent Reflection Collapse*) to watch the second eigenvalue collapse, MUSIC peaks break down, and the MDL source-count estimate drop from $2$ to $1$.

Likewise, avoid determining the number of sources merely by counting spectral peaks—strong sidelobes, coherent reflections, or scarce snapshots can spawn false peaks or merge twin peaks into one. Subspace methods such as MUSIC and ESPRIT require estimating the independent signal dimension $K<M$ before localization ([§4.6.5](#sec-4-6-5) derives eigen-gap, AIC, and MDL criteria systematically), whereas dual-channel cross-correlation delay estimation needs no prior source count. We begin with the most fundamental two-microphone case.

<a name="sec-4-2"></a>

### 4.2 GCC-PHAT: Aligning Two Recordings to Find the Best-Matching Shift

#### Delay Sign Convention and Time- vs. Frequency-Domain Computation

Before deriving delay formulas, let us fix the coordinate geometry and sign conventions. This chapter follows [§§2.1–2.3](02_basics-signal-model.md#sec-2-1) across the book: two microphones lie along the $x$-axis with Microphone 1 at the origin $x=0$ and Microphone 2 at $x=d>0$. Prose derivations in this chapter use $1$-based indexing $m=1,\dots,M$ with linear-array coordinates $(m-1)d$, matching the $0$-based indexing $m'=0,\dots,M-1$ of Chapter 3 and the code exercises via the simple shift $m'=m-1$.

Broadside ($+y$-axis) defines $0^\circ$, and clockwise rotation toward Microphone 2 ($+x$ side) defines positive azimuth $\theta>0$. Letting $\vec u$ denote the unit direction vector pointing from the array toward the source, the plane wave propagates along $-\vec u$, and the arrival-time difference between Microphones $i$ and $j$ is defined as $\tau_{ij}=t_i-t_j$.

Under the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, the relative propagation delay referenced to Microphone 1 and the $m$-th component of the narrowband steering vector are

$$\begin{aligned}
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\theta)&=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}.
\end{aligned}$$

When a source lies at positive azimuth ($\theta>0$), the wavefront reaches the rightmost Microphone 2 first and the leftmost Microphone 1 later, so $t_1>t_2$, giving $\tau_{21}=t_2-t_1<0$ and $\tau_{12}=t_1-t_2>0$. Keep this simple physical picture in mind: **$\tau_{12}>0$ means "sound reaches Mic 1 later than Mic 2,"** so ideal noiseless continuous waveforms satisfy $x_1(t)=x_2(t-\tau_{12})$.

How do we recover this shift from two recordings? The most direct method slides the second discrete sequence $x_2[n]$ left and right by integer sample lags $l$, multiplies pointwise by $x_1[n]$, and sums to locate the shift where the two waveforms interlock most tightly:

$$\begin{aligned}
R[l]&=\sum_n x_1[n]x_2[n-l],\\
\hat\tau_{12}&=\frac{\arg\max_l R[l]}{f_s}.
\end{aligned}\tag{4-1}$$

In Eq. (4-1), integer lag $l$ is measured in samples and dividing by $f_s$ converts it into seconds. Shifting the earlier sequence $x_2$ rightward by $l>0$ samples via $x_2[n-l]$ aligns it with the later sequence $x_1[n]$, so $R[l]$ peaks at positive lag $l>0$, matching $\tau_{12}>0$.

Consistent with [Chapter 0 §0.2](00_math-foundations.md#sec-0-2) and [Appendix A](16_appendix-symbols-math.md), for complex baseband sequences the second factor takes complex conjugation $x_2^*[n-l]$. Complex correlation is itself complex-valued: for $x_1=[0,\mathrm{j}]$ and $x_2=[1,0]$, the complex correlation at $l=+1$ equals $\mathrm{j}$, so taking the real part erases the true peak to $0$. Searching signed real maxima via Eq. (4-1) is self-consistent when both real audio channels share matched polarity, while peaks in $|R[l]|$ can be used when the two channels have an unknown constant phase difference.

Evaluating all lags directly in the time domain for length-$N$ sequences costs $O(N^2)$ multiply-adds. By the Fourier cross-correlation theorem, time-domain sliding inner products equal pointwise cross-power spectral multiplication $X_1(f)X_2^*(f)$ in frequency (conjugating channel 2 before multiplying by channel 1) followed by one inverse transform; inserting a frequency-domain weight $\Phi(f)$ yields the Generalized Cross-Correlation (GCC) framework:

$$\begin{aligned}
G_\Phi(f)&=\Phi(f)X_1(f)X_2^*(f),\\
R_{x_1x_2}(\tau)&=\int_{-\infty}^{\infty}G_\Phi(f)
e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f,\\
\hat\tau_{12}&=\arg\max_\tau R_{x_1x_2}(\tau).
\end{aligned}\tag{4-2}$$

Eq. (4-2) is written as a continuous-frequency integral to show its symmetry clearly: when real signals and a real even weight $\Phi(f)=\Phi(-f)$ satisfy conjugate symmetry $G_\Phi(-f)=G_\Phi^*(f)$, positive- and negative-frequency imaginary parts cancel identically, yielding a real-valued correlation curve $R_{x_1x_2}(\tau)$.

Why does phase encode time delay? Transforming the pure delay relation $x_1(t)=x_2(t-\tau_0)$ to frequency gives $X_1(f)=X_2(f)e^{-\mathrm{j}2\pi f\tau_0}$, so the cross-spectrum is

$$X_1(f)X_2^*(f)=|X_2(f)|^2\,e^{-\mathrm{j}2\pi f\tau_0}.$$

The cross-spectral phase $\angle\{X_1(f)X_2^*(f)\}=-2\pi f\tau_0$ is a straight line through the origin with slope $-2\pi\tau_0$ versus frequency $f$. For instance, at $\tau_0=58.3\ \mu\mathrm{s}$, the phase at $1\ \mathrm{kHz}$ and $2\ \mathrm{kHz}$ is roughly $-0.366\ \mathrm{rad}$ and $-0.733\ \mathrm{rad}$, respectively. When the inverse transform in Eq. (4-2) scans to $\tau=\tau_0$, the kernel $e^{+\mathrm{j}2\pi f\tau_0}$ flattens that negative phase slope to $0\ \mathrm{rad}$ across all bins so every frequency adds constructively in phase to build the main peak.

In code, watch the conjugation order in `X1 * X2.conj()`: the conjugate belongs on reference channel `X2`. Writing `X1.conj() * X2` flips the phase slope to $+2\pi f\tau_0$, inverting the sign of both $\hat\tau_{12}$ and $\hat\theta$ so every right-side source is reported on the left.

Real speech concentrates energy heavily in low-frequency formants: unweighted cross-correlation ($\Phi(f)=1$) preserves the source power spectrum $|X_2(f)|^2$, producing the shifted autocorrelation $R_{x_2x_2}(\tau-\tau_0)$ with a broad peak. The **Phase Transform (PHAT)** sets $\Phi(f)=1/|X_1(f)X_2^*(f)|$, flattening the in-band ($[-B,B]$) cross-spectral magnitude to unit modulus $e^{-\mathrm{j}2\pi f\tau_0}$ so every active bin votes equally (using normalized $\operatorname{sinc}(u)=\frac{\sin(\pi u)}{\pi u}$):

$$\begin{aligned}
R^{\mathrm{CC}}_{x_1x_2}(\tau)
&=\mathcal F^{-1}\!\big\{|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}\big\}\\
&=R_{x_2x_2}(\tau-\tau_0),\\
R^{\mathrm{PHAT}}_{x_1x_2}(\tau)
&=\int_{-B}^{B} e^{+\mathrm{j}2\pi f(\tau-\tau_0)}\,\mathrm{d}f\\
&=2B\operatorname{sinc}\!\big(2B(\tau-\tau_0)\big)
\xrightarrow{B\to\infty}\delta(\tau-\tau_0).
\end{aligned}$$

A simple clock-hand picture shows why PHAT turns a broad hump into a needle. Picture $10$ frequency bins as $10$ clock hands whose lengths reflect bin energy and whose angles reflect phase. In ordinary cross-correlation, the $2$ low-frequency formant hands are huge while the $8$ high-frequency hands are tiny. Shifting $\tau$ away from $\tau_0$ barely rotates the two long hands, so their sum stays large and smears into a wide mound.

PHAT stretches all $10$ hands to the **exact same unit length $1$**. At the true delay $\tau=\tau_0$, the inverse kernel $e^{+\mathrm{j}2\pi f\tau_0}$ aligns all $10$ hands straight to $12$ o'clock, stacking them into a tall needle of height $10$. Move $\tau$ slightly off truth and the high-frequency hands spin rapidly around the dial, canceling out and collapsing the peak. Note the boundary: if a high-frequency bin holds only noise, stretching its hand injects random phase jitter.

A quick speech bandwidth comparison makes this gap tangible. Vowel energy clusters in $300$–$1000\ \mathrm{Hz}$ (effective bandwidth $\approx 700\ \mathrm{Hz}$), while consonant harmonics and fricatives reach $4000\ \mathrm{Hz}$ ($\approx 3700\ \mathrm{Hz}$ band). Ordinary CC is dominated by formants, giving a first-null half-width of $1/(2\times 700)\approx 0.71\ \mathrm{ms}$ (over $11$ samples at $16\ \mathrm{kHz}$—spanning most of a $4\ \mathrm{cm}$ pair's visible region). PHAT equalizes $300$–$4000\ \mathrm{Hz}$ and narrows that half-width to $1/(2\times 3700)\approx 0.135\ \mathrm{ms}$ ($\approx 2.2$ samples), standing out as a sharp needle.

**Boundary notes [★★ Advanced]: per-frame normalization bias and discrete FFT edges**. On a first pass, keep two practical rules—choose $N_{\mathrm{fft}}\ge N_1+N_2-1$ to avoid wrap-around, and move tail negative lags ahead of the head—and jump straight to Figure 28. The two notes below document subtle edge cases encountered in implementation.

First, ideal PHAT normalizes both speech and noise cross-products to unit modulus, written $\tilde G_{\mathrm{PHAT}}=V_1V_2^*/|V_1V_2^*|$. The expectation of these normalized weights can be nonzero even when the population noise cross-spectrum vanishes. Take $V_2=e^{\mathrm{j}\Theta}$ with $\Theta$ uniform on $[0,2\pi)$, and let $V_1$ equal $V_2$ with probability $3/4$ or $-3V_2$ with probability $1/4$, independently of $\Theta$. Both variables are zero-mean with $\mathbb E[V_1V_2^*]=0$, yet $\mathbb E[\tilde G_{\mathrm{PHAT}}]=1/2$. Denominator protection or band selection limits weak-bin impact.

Second, an $N_{\mathrm{fft}}$-point DFT/IDFT computes circular cross-correlation of period $N_{\mathrm{fft}}$. For ordinary cross-correlation of lengths $N_1$ and $N_2$, taking $N_{\mathrm{fft}}\ge N_1+N_2-1$ (commonly a power of two, costing $O(N_{\mathrm{fft}}\log N_{\mathrm{fft}})$) prevents positive and negative lags from wrapping into each other. Use `rfft` (`np.fft.rfftfreq(Nfft, 1/fs)`) with `np.fft.irfft(G, n=Nfft)` for one-sided real spectra, or `fft` (`np.fft.fftfreq(Nfft, 1/fs)`) with `np.fft.ifft(G)` for two-sided spectra; even-length Nyquist bins carry labels $+f_s/2$ and $-f_s/2$ respectively. Take `.real` on symmetric real outputs and keep complex values for complex inputs. Signed lags sit at opposite array ends:

- **Nonnegative lags reside at the head of the array**: indices $m=0,1,\ldots,N_1-1$ map directly to integer lags $l=0,+1,\ldots,+(N_1-1)$ (Mic 1 arriving simultaneously or later);
- **Negative lags wrap to the tail of the array**: negative integer lags $l=-(N_2-1),\ldots,-2,-1$ (Mic 1 arriving earlier than Mic 2) wrap modulo $N_{\mathrm{fft}}$ to $m=N_{\mathrm{fft}}-(N_2-1),\ldots,N_{\mathrm{fft}}-1$;
- **Unwrapping and physical-aperture cropping**: Prepend tail slice `c[Nfft - (N2 - 1):]` to `c[:N1]` (empty tail if $N_2=1$) to order lags from $-(N_2-1)$ to $+(N_1-1)$, then restrict peak search to the physical visible interval $|l|/f_s\le d/c$.

For ordinary cross-correlation ($\Phi(f)=1$), this layout matches Eq. (4-1) up to rounding. Nonlinear PHAT normalization breaks this exact invariance, so changing $N_{\mathrm{fft}}$ slightly alters lag values: for $x_1=[1,1]$ and $x_2=[1]$, ordinary CC equals $1$ at lags $0,1$, whereas PHAT gives $[0.5,0.5]$ at $N_{\mathrm{fft}}=2$ and roughly $[0.6036,0.6036]$ at $N_{\mathrm{fft}}=4$. Always log FFT length, weighting rule, and search interval when comparing PHAT code.

![Figure 28 Time-domain sliding inner product equals frequency-domain conjugate product plus IFFT](../figures_en/fig28_gcc_two_ways.png)

Figure 28 walks through this entire "zero-padding + conjugate multiplication + tail unwrapping" workflow using unweighted cross-correlation ($\Phi(f)=1$):

- **Figure 28(a) — Input signals**: Horizontal axis shows sample index $n$ (first $36$ samples displayed) for two length-$128$ sequences ($N_1=N_2=128$); the blue circle line $x_2[n]$ arrives first, while the red square line $x_1[n]$ is prepended with $4$ zeros so it arrives strictly $4$ samples later.
- **Figure 28(b) — Direct time-domain summation**: Horizontal axis converted to lag in milliseconds ($4$ samples $= +0.25\ \mathrm{ms}$ at $16\ \mathrm{kHz}$), vertical axis normalized cross-correlation; blue stems evaluate Eq. (4-1) at each integer lag, with the red dashed line marking the $1.0$ peak at $+4$ samples.
- **Figure 28(c) — Zero-padded cross-spectral magnitude**: Linear cross-correlation requires at least $128+128-1=255$ points, so we take $N_{\mathrm{fft}}=256$ and plot normalized $|X_1[k]X_2^*[k]|$ over $0$–$4\ \mathrm{kHz}$.
- **Figure 28(d) — Rearranged IFFT output**: After taking `ifft` on the $256$-point cross-spectrum and shifting negative lags from the tail to the left, the solid red curve hits the black triangle peak exactly at `lag = 4`; the green inset box at lower right reports the maximum absolute difference $\max|R_{\mathrm{td}}-R_{\mathrm{fft}}|$ across all lags as just $3.55\times 10^{-15}$, purely double-precision rounding.

#### 8-Point Impulse Hand Calculation: Exact Time–Frequency Agreement

To verify conjugation placement and signs by hand beyond any doubt, let us walk an elementary $N=8$-point impulse pair through both time-domain Eq. (4-1) and frequency-domain DFT/IDFT using the unified integer-lag notation $R[l]$.

**Inputs and convention**: Take length $N=8$ ($n=0,1,\ldots,7$) and set

- $x_1=[0,0,3,0,0,0,0,0]$, with nonzero impulse $3$ at $n=2$, representing Mic 1 arriving $2$ samples after Mic 2;
- $x_2=[2,0,0,0,0,0,0,0]$, with nonzero impulse $2$ at $n=0$.

Linear cross-correlation Eq. (4-1) is $R[l]=\sum_{n=0}^{7}x_1[n]x_2[n-l]$, treating out-of-range indices as $0$. Although full linear cross-correlation of two length-$8$ sequences generally requires zero-padding to at least $8+8-1=15$ points, at the three lags $l=0,1,2$ examined here, the accessed indices $2-l\in\{2,1,0\}$ all fall inside $0\ldots 7$ with no boundary wrap-around, so an $8$-point DFT/IDFT matches linear cross-correlation identically at these three lags.

**Step 1 — Direct time-domain substitution**. Because $x_1[n]$ is nonzero only at $n=2$, the sum collapses to the single term $R[l]=3\,x_2[2-l]$:

| Trial Lag $l$ (samples) | Accessed $x_2$ Index $2-l$ | Product | Cross-Correlation $R[l]$ |
|---:|---:|---|---:|
| $0$ | $2$ | $3\times 0$ | $0$ |
| $1$ | $1$ | $3\times 0$ | $0$ |
| $2$ | $0$ | $3\times 2$ | $6$ |

The maximum lands at $\hat l=+2$ ($R[2]=6$), correctly indicating that $x_1$ lags $x_2$ by $2$ samples.

**Step 2 — Frequency-domain DFT conjugate multiplication and IDFT**. Define the $8$-point twiddle factor $W_8=e^{-\mathrm{j}2\pi/8}$ and $X[k]=\sum_{n=0}^{7}x[n]W_8^{kn}$ ($k=0,\ldots,7$). Only $n=0$ is nonzero in $x_2[n]$, so $X_2[k]=2$ across every bin; only $n=2$ is nonzero in $x_1[n]$, giving $X_1[k]=3W_8^{2k}=3e^{-\mathrm{j}\pi k/2}$. Listing all $8$ bins:

$$\begin{aligned}
X_1&=[3,-3\mathrm{j},-3,3\mathrm{j},
3,-3\mathrm{j},-3,3\mathrm{j}],\\
X_2^*&=[2,2,2,2,2,2,2,2],\\
G[k]&=X_1[k]X_2^*[k]\\
&=[6,-6\mathrm{j},-6,6\mathrm{j},
6,-6\mathrm{j},-6,6\mathrm{j}].
\end{aligned}$$

Next define the inverse kernel $E_l[k]=e^{+\mathrm{j}2\pi kl/8}$ and evaluate $r[l]=\frac{1}{8}\sum_{k=0}^{7}G[k]E_l[k]$ at $l=0,1,2$:

1. At $l=0$, the $8$-term sum is $(6-6\mathrm{j}-6+6\mathrm{j})\times 2=0$ by pairwise cancellation of real and imaginary parts, so $r[0]=0=R[0]$;
2. At $l=1$, $G[k]E_1[k]=6e^{-\mathrm{j}\pi k/2}e^{+\mathrm{j}\pi k/4}=6(e^{-\mathrm{j}\pi/4})^k$, which completes one uniform geometric progression around the unit circle for $k=0,\ldots,7$ and sums to zero, so $r[1]=0=R[1]$;
3. At $l=2$, $G[k]E_2[k]=6e^{-\mathrm{j}\pi k/2}e^{+\mathrm{j}\pi k/2}=6$, unwinding every delay phase so eight real $6$'s add in phase to $r[2]=48/8=6=R[2]$.

**Result and boundary note**: Time-domain sliding and frequency-domain IDFT yield the identical values $0,0,6$ at $l=0,1,2$ with peak $\hat l=+2$. Applying ideal PHAT normalization here merely rescales the $l=2$ peak from $6$ to $1$ while leaving all other lags at $0$, because a single impulse already has a flat spectrum ($|G[k]|=6$). PHAT's ability to flatten spectral envelopes and sharpen the main correlation peak emerges only when the source spectrum itself is strongly colored, such as formant-rich speech.

#### Spectral Weightings, Weak-Bin Protection, and Channel Polarity

Varying the frequency-domain weight $\Phi(f)$ in Eq. (4-2) produces the classical family of GCC delay estimators. Before reading the table, fix three second-order spectral quantities: the **auto-power spectra** $G_{11}(f)=\mathbb{E}[|X_1(f)|^2]$ and $G_{22}(f)=\mathbb{E}[|X_2(f)|^2]$ measure each channel's average power at frequency $f$, while the **cross-power spectrum** $G_{12}(f)=\mathbb{E}[X_1(f)X_2^*(f)]$ measures their complex cross-correlation (hats $\hat G_{ij}$ denote multi-frame sample estimates).

Dividing the squared cross-spectrum by the product of the two auto-spectra defines the dimensionless **magnitude-squared coherence** $|\gamma_{12}(f)|^2=|G_{12}(f)|^2/[G_{11}(f)G_{22}(f)]\in[0,1]$, which equals $1$ for a noiseless single source and $0$ for noise whose population cross-spectrum is zero, wherever both powers are positive. Finite-frame estimates fluctuate. [Chapter 2 §2.5.2](02_basics-signal-model.md#sec-2-5-2) distinguishes source–noise correlation from correlation across noise channels. The table below contrasts five classic weightings; systematic derivations appear in [Knapp and Carter (*IEEE TASSP*, 1976)](https://doi.org/10.1109/TASSP.1976.1162830):

| Weighting Name | Spectral Weight $\Phi(f)$ | Design Motivation and Operating Boundary |
|---|---|---|
| Classical Cross-Correlation (CC) | $1$ | Preserves spectral magnitude; robust for flat-spectrum sources in stationary additive white noise, but broadens peaks severely on narrowband or formant-dominated speech |
| Roth Processor | $1/(\hat G_{11}(f)+\varepsilon)$ | Inverse-filters by the smoothed auto-spectrum of channel 1; under $G_{12}=X_1X_2^*$, gives $G_{12}/G_{11}=H_{21}^*$ in the noiseless unfloored case, so its inverse transform is the conjugate time reversal of the channel-1-to-2 response |
| Smoothed Coherence Transform (SCOT) | $1/\sqrt{\hat G_{11}(f)\hat G_{22}(f)}$ | Symmetric whitening by the geometric mean of smoothed auto-spectra; requires specifying recursive or Welch multi-frame averaging for $\hat G_{11},\hat G_{22}$ |
| **Phase Transform (PHAT)** | $1/(\lvert X_1(f)X_2^*(f)\rvert+\varepsilon)$ | Flattens cross-spectral magnitude and retains per-bin phase; weak, low-SNR bins have unreliable phase and need floor protection |
| Maximum Likelihood (ML / Hannan–Thomson) | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | Asymptotically achieves the broadband CRLB for stationary zero-mean Gaussian signal in uncorrelated Gaussian noise; model breaks down under coherent reverberant multipath |

Comparing Maximum Likelihood (ML) weighting with PHAT exposes a clean algebraic bridge: $\Phi_{\mathrm{ML}}(f)$ equals the PHAT weight $1/|G_{12}(f)|$ multiplied by the per-bin SNR confidence factor $|\gamma_{12}(f)|^2 / (1-|\gamma_{12}(f)|^2)$.

A two-bin check makes this intuition concrete: suppose two bins share $|G_{12}|=1$, with clean bin 1 at $|\gamma_{12}|^2=0.9$ and noisy bin 2 at $|\gamma_{12}|^2=0.1$. PHAT gives both bins equal weight $1$, whereas ML gives bin 1 weight $0.9/0.1=9$ and bin 2 weight $0.1/0.9\approx 0.111$—an $81\times$ preference for the clean bin. Also note that plugging a single unsmoothed frame directly into SCOT makes $\sqrt{|X_1|^2|X_2|^2}$ identical to $|X_1X_2^*|$; SCOT diverges from per-frame PHAT only under multi-frame statistical averaging.

**Step-by-step derivation of the Hannan–Thomson ML weight** [★★ Advanced]. Consider the noisy Knapp–Carter dual-channel model:

$$x_1(t)=s(t-\tau)+v_1(t),\qquad x_2(t)=\alpha s(t)+v_2(t)\quad(\alpha>0),$$

where $s,v_1,v_2$ are mutually uncorrelated zero-mean stationary Gaussian processes with strictly positive noise PSDs, ensuring $0<|\gamma_{12}(f)|^2<1$ on active bins. Under the complex Gaussian model $[X_1(f),X_2(f)]^\top\sim\mathcal{CN}(\vec 0,\mathbf S(f;\tau))$ with $G_{12}^0(f)=|G_{12}(f)|=\alpha G_{ss}(f)$, the spectral density matrix and its determinant are

$$\begin{aligned}
\mathbf S(f;\tau)&=\begin{bmatrix}G_{11}&G_{12}^0e^{-\mathrm{j}2\pi f\tau}\\G_{12}^0e^{+\mathrm{j}2\pi f\tau}&G_{22}\end{bmatrix},\\
\det\mathbf S(f;\tau)&=G_{11}G_{22}-(G_{12}^0)^2\\
&=G_{11}G_{22}\big(1-|\gamma_{12}(f)|^2\big)>0.
\end{aligned}$$

Notice that $\det\mathbf S(f;\tau)$ does not depend on $\tau$ and stays strictly positive so $\mathbf S$ is invertible (a noiseless model has $|\gamma_{12}|\equiv 1$, making $\det\mathbf S\equiv 0$ singular). Writing all four entries of the $2\times 2$ inverse explicitly:

$$\begin{aligned}
\mathbf S^{-1}(f;\tau)
&=\frac{1}{G_{11}G_{22}(1-|\gamma_{12}|^2)}\\
&\quad\times\begin{bmatrix}G_{22}&-G_{12}^0e^{-\mathrm{j}2\pi f\tau}\\-G_{12}^0e^{+\mathrm{j}2\pi f\tau}&G_{11}\end{bmatrix}.
\end{aligned}$$

Substituting $|\gamma_{12}|^2=(G_{12}^0)^2/(G_{11}G_{22})$ simplifies the off-diagonal magnitude directly to

$$\begin{aligned}
&\frac{G_{12}^0}{G_{11}G_{22}(1-|\gamma_{12}|^2)}\\
&\qquad=\frac{|\gamma_{12}|^2}{G_{12}^0(1-|\gamma_{12}|^2)}=\Phi_{\mathrm{ML}}(f).
\end{aligned}$$

How do per-bin complex Gaussian densities combine into a broadband likelihood? By [Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1), a single-bin vector $\vec X_k\sim\mathcal{CN}(\vec 0,\mathbf S_k)$ has negative log-likelihood $\ln\det(\pi\mathbf S_k)+\vec X_k^H\mathbf S_k^{-1}\vec X_k=\ln\det(\pi\mathbf S_k)+\operatorname{tr}(\mathbf S_k^{-1}\hat{\mathbf S}_k)$, where $\hat{\mathbf S}(f)=\begin{bmatrix}\hat G_{11}&\hat G_{12}\\\hat G_{12}^*&\hat G_{22}\end{bmatrix}$ is the sample spectral matrix.

Over duration $T$ and bandwidth $B$, positive frequency bins have spacing $\Delta f=1/T$ and become asymptotically independent across frequency (the Whittle approximation), converting the discrete bin sum into a Riemann integral $\sum_k(\cdot)=T\sum_k(\cdot)\,\Delta f\approx T\int_0^B(\cdot)\,\mathrm{d}f$. Multiplying $\mathbf S^{-1}$ by $\hat{\mathbf S}$ and taking the trace collects $\ln\det(\pi\mathbf S)$ and both diagonal entries into a $\tau$-independent constant, leaving twice the real part of the conjugate off-diagonal pair:

$$\begin{aligned}
\ell(\tau)&=-T\int_0^B\operatorname{tr}\!\big(\mathbf S^{-1}(f;\tau)\hat{\mathbf S}(f)\big)\,\mathrm{d}f\\
&=\mathrm{const}+T\int_0^B\Phi_{\mathrm{ML}}(f)\Big(\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\\
&\qquad\qquad+\hat G_{12}^*(f)e^{-\mathrm{j}2\pi f\tau}\Big)\,\mathrm{d}f\\
&=\mathrm{const}+2T\int_0^B\Phi_{\mathrm{ML}}(f)\\
&\qquad\qquad\times\operatorname{Re}\!\big\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\big\}\,\mathrm{d}f.
\end{aligned}$$

By conjugate symmetry of real signals, the right-hand integral equals $T\int_{-B}^{B}\Phi_{\mathrm{ML}}(f)\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f$, so maximizing $\ell(\tau)$ matches Eq. (4-2) with $\Phi_{\mathrm{ML}}(f)$. Sanity-checking limits: pure-noise bins ($|\gamma_{12}|^2\to 0$) automatically receive zero weight, and differentiating $\ell(\tau)$ twice directly gives the broadband CRLB Eq. (4-31) in §4.8.2. Under strong coherent multipath reverberation, however, reflections correlate with direct sound and the uncorrelated-noise optimality premise breaks down.

In multi-frame PHAT implementations, also distinguish **normalization order** and **weak-bin denominator protection rules**:

- **PHAT normalization and cross-frame averaging do not commute**: because dividing by $|G|$ is nonlinear, normalizing per frame first and averaging afterward yields a different outcome from averaging cross-spectra first and normalizing afterward. With two real cross-spectral frames $G_1=+1$ and $G_2=-9$, per-frame PHAT gives $+1$ and $-1$, averaging to $0$ (equal-weight cancellation), whereas averaging first yields $-4$ and normalizing then outputs $-1$ (dominated by the high-energy frame).
- **Differences among three small-denominator protection rules**: let $g_{\max}=\max|G|$ be the peak cross-spectral magnitude for the current pair and $\delta=\varepsilon g_{\max}$ the relative threshold. Three common denominator protection rules produce normalized cross-spectra $\tilde G_{\mathrm{PHAT}}$ as

$$\begin{aligned}
\tilde G_{\mathrm{PHAT,add}}&=\frac{G}{|G|+\delta},\\
\tilde G_{\mathrm{PHAT,floor}}&=\frac{G}{\max(|G|,\delta)},\\
\tilde G_{\mathrm{PHAT,gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&|G|\le\delta.
\end{cases}
\end{aligned}\tag{4-3}$$

Taking $g_{\max}=1$ and $\delta=0.01$ compares their output magnitudes across four representative cross-spectral amplitudes $g=|G|$:

| Cross-Spectral Magnitude $g=\lvert G\rvert$ | Additive $\lvert\tilde G_{\mathrm{PHAT,add}}\rvert$ | Denominator Floor $\lvert\tilde G_{\mathrm{PHAT,floor}}\rvert$ | Hard Gate $\lvert\tilde G_{\mathrm{PHAT,gate}}\rvert$ |
|---:|---:|---:|---:|
| $1$ | $0.990099$ | $1$ | $1$ |
| $0.01$ | $0.5$ | $1$ | $0$ |
| $0.001$ | $0.090909$ | $0.1$ | $0$ |
| $0$ | $0$ | $0$ | $0$ |

In the second row, $g=0.01=\delta$. Additive regularization gives a weight magnitude of $0.5$, a floor in the denominator preserves unit magnitude, and hard gating sets the weight to zero.

With the relative threshold $\delta=\varepsilon g_{\max}$ above, a positive gain on either channel preserves the cross-spectral phase and the position of the positive correlation peak. Reversing one channel's polarity multiplies it by $-1$. The signed real correlation flips, so the true peak becomes a trough. Check polarity and silence before interpreting a direction. The function `gcc_phat` raises an error on all-zero input.

#### From Delay Peak to Angle: Interpolation, 4-Mic Subsample Alignment, and Figure 12's Model

Once the dual-mic delay estimate $\hat\tau_{12}$ is obtained, under the plane-wave assumption on the front half-plane ($\theta\in[-90^\circ,90^\circ]$), inverting $c\tau_{12}=d\sin\theta$ gives the azimuth estimate:

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

Before invoking $\arcsin$, check the **physical visible region**: every real 3D plane wave obeys $|\sin\theta|\le 1$, so arrival-time difference cannot exceed the endfire transit time $|\tau_{12}|\le\tau_{\max}=d/c$. If the global lag-axis peak falls decisively in the invisible region $|c\hat\tau_{12}/d|>1$, the peak is inconsistent with the assumed microphone spacing and synchronized direct-path model. Reflections, noise, or mismatched sources can lead to the wrong peak, and clock misalignment can shift it. Flag the frame for inspection or restrict the search to $|\tau|\le d/c$ before peak picking. Clipping an out-of-range lag to endfire would turn an invalid peak into an angle estimate.

If an external convention measures angle from the array axis, replace $\arcsin$ with $\arccos$ in Eq. (4-4). Even inside the visible region, a single baseline retains a 3D cone of confusion and horizontal front–back mirror ambiguity, requiring non-collinear baselines to disambiguate, as shown in [§3.1 Geometric Identifiability](03_array-geometry.md#sec-3-1).

Implementing Eq. (4-4) accurately faces two main precision bottlenecks: **coarse integer sample grids** and **inter-channel phase mismatch**. At $f_s=16\ \mathrm{kHz}$, one sample period is $T_s=62.5\ \mu\mathrm{s}$; for a compact $d=4\ \mathrm{cm}$ spacing, stepping from lag $0$ to lag $1$ jumps directly from $0^\circ$ to $\arcsin(cT_s/d)\approx 32.4^\circ$. Two closed-form subsample refinement methods are standard:

1. **Three-point parabolic local interpolation**: fits a quadratic $q(t)=at^2+bt+c$ at local ticks $t\in\{-1,0,+1\}$ through $y_{-1}=R[l^*-1], y_0=R[l^*], y_{+1}=R[l^*+1]$. Solving gives $c=y_0$, $b=(y_{+1}-y_{-1})/2$, and $a=(y_{-1}-2y_0+y_{+1})/2$; setting $q'(t)=2at+b=0$ yields the vertex shift $\Delta l=-b/(2a)$ in line 1 of Eq. (4-5);
2. **Frequency-domain $U_{\mathrm{zp}}$-fold zero-padded real trigonometric interpolation**: for the one-sided cross-spectrum $H_k$ ($k=0,\ldots,N/2$) of an even-$N$ real sequence, DC $k=0$ and the old Nyquist bin $k=N/2$ each appear once in the two-sided spectrum while interior conjugate pairs $k=1,\ldots,N/2-1$ appear in pairs.

The continuous trigonometric interpolant $g(t)$ (with $t$ in original sample periods) and the three-point parabolic offset are

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

If the three-point curvature denominator $D_R$ in Eq. (4-5) is zero, the quadratic fit has no usable vertex. Skip interpolation and keep the integer lag $l^*$.

For $U_{\mathrm{zp}}$-fold zero-padded interpolation with one-sided `irfft`, halve the old Nyquist coefficient $H_{N/2}\leftarrow\tfrac{1}{2}H_{N/2}$ only when the original length $N$ is even and $U_{\mathrm{zp}}>1$. The old Nyquist bin then becomes an interior positive bin, and `irfft` adds its conjugate partner. Multiply the inverse-transform output by $U_{\mathrm{zp}}$ to compensate for the $1/(U_{\mathrm{zp}}N)$ normalization in `irfft`.

Testing $U_{\mathrm{zp}}=2$ zero-padding on an $N=8$ all-ones one-sided spectrum $H=[1,1,1,1,1]$ (theoretical half-sample value $g(0.5)\approx 0.628417437$) contrasts three variants:

| Zero-Padding Procedure | $t=0$ (zero lag) | $t=1$ (original sample $1$) | $t=2$ (original sample $2$) |
|---|---:|---:|---:|
| Direct zero-pad + $16$-point `irfft` (no halving, no $\times 2$) | $0.5625$ | $-0.0625$ | $+0.0625$ |
| Multiply by $2$, omit halving the old Nyquist bin | $1.1250$ | $-0.1250$ | $+0.1250$ |
| **Halve old Nyquist bin and multiply by $2$** | **$1.0000$** | **$0.0000$** | **$0.0000$** |

Only the third row agrees with Eq. (4-5) to $10^{-16}$ across all $16$ half-sample points, strictly preserving every original integer sample. Uncalibrated differences between channel phase responses also alter the shape or position of the correlation peak, with the component linear in frequency contributing an extra group delay (see [§10.2](10_engineering-practice.md#sec-10-2)).

![Figure 12 Principle of GCC-PHAT](../figures_en/fig12_gcc_phat.png)

On a narrow screen, [open the full-size figure](../figures_en/fig12_gcc_phat.png) to trace the waveforms, the correlation peak, and the angle diagram in order.

Let us trace the complete numerical pipeline in Figure 12—from waveform shift through $16\times$ frequency-domain interpolation to angle inversion. The simulation uses a $4096$-sample bandlimited random source over $300$–$6000\ \mathrm{Hz}$, exact frequency-domain fractional delay plus Gaussian white noise of standard deviation $0.05$, and an $8192$-point FFT with $U_{\mathrm{zp}}=16$ zero-padded interpolation:

- **Figure 12(a) — Zoomed two-channel waveforms**: Displays the $2.0$–$2.5\ \mathrm{ms}$ window for $d=4\ \mathrm{cm}$ and true $\theta=30^\circ$, where theoretical $\tau_0=d\sin 30^\circ/c=0.02/343\approx 58.309\ \mu\mathrm{s}$ ($\approx 0.933$ samples at $16\ \mathrm{kHz}$). The blue circle curve (Mic 2) arrives earlier, while the red square curve (Mic 1) shifts rightward by roughly $58\ \mu\mathrm{s}$.
- **Figure 12(b) — GCC-PHAT curve on the $16\times$ refined grid**: Vertical dotted gray lines mark original integer sample ticks ($62.5\ \mu\mathrm{s}$ spacing), and green dash-dotted lines bracket the visible region $\pm d/c\approx\pm 116.6\ \mu\mathrm{s}$. Raw integer peak picking can only choose lag $1$ ($62.5\ \mu\mathrm{s}\Rightarrow 32.4^\circ$); $16\times$ trigonometric interpolation refines the step to $\Delta\tau=62.5/16=3.90625\ \mu\mathrm{s}$, placing the red triangle peak at fine index $15$, $\hat\tau_{12}=15\Delta\tau=58.59375\ \mu\mathrm{s}$ (annotated $58.6\ \mu\mathrm{s}$, or $0.9375$ samples), close to the $58.3\ \mu\mathrm{s}$ true-delay line.
- **Figure 12(c) — Plane-wave geometry and angle inversion**: Substituting $\tau_{\mathrm{est}}=58.59375\ \mu\mathrm{s}$ into Eq. (4-4) yields $\hat\theta=\arcsin(343\,\tau_{\mathrm{est}}/0.04)\approx 30.16^\circ$, deviating from the $30^\circ$ truth by only about $0.16^\circ$.

**6-step executable GCC-PHAT checklist**: Without reading the advanced boundary note above, these six steps (roughly 20 lines of pure NumPy) implement a complete wrap-safe, floor-protected, subsample dual-mic localizer:

```python
import numpy as np

def gcc_phat_doa(x1, x2, fs, d, c=343.0, eps=1e-12):
    n1, n2 = len(x1), len(x2)
    # 1. Zero-pad to Nfft >= N1 + N2 - 1 so positive and negative lags never wrap
    nfft = 1 << (n1 + n2 - 2).bit_length()
    # 2. One-sided real FFT and cross-spectrum (conjugate X2 to preserve sign)
    G = np.fft.rfft(x1, n=nfft) * np.fft.rfft(x2, n=nfft).conj()
    # 3. Reject zero-energy silence and apply scale-invariant relative PHAT floor
    g_max = np.max(np.abs(G))
    if g_max == 0.0:
        raise ValueError("zero-energy input")
    G_phat = G / np.maximum(np.abs(G), eps * g_max)
    # 4. Inverse FFT and prepend tail negative lags onto [-(N2-1), +(N1-1)]
    cc = np.fft.irfft(G_phat, n=nfft)
    cc = np.concatenate([cc[nfft - (n2 - 1):], cc[:n1]])
    lags = np.arange(-(n2 - 1), n1)
    # 5. Search integer lags covering |lag| <= ceil(fs*d/c), then fit 3-point parabola on full cc
    max_lag = int(np.ceil(fs * d / c))
    vis_idx = np.flatnonzero(np.abs(lags) <= max_lag)
    idx = int(vis_idx[np.argmax(cc[vis_idx])])
    delta = 0.0
    if 0 < idx < len(cc) - 1:
        denom = 2.0 * (cc[idx - 1] - 2.0 * cc[idx] + cc[idx + 1])
        if abs(denom) > 1e-15:
            delta = (cc[idx - 1] - cc[idx + 1]) / denom
    # 6. Convert lag to seconds and invert azimuth via Eq. (4-4)
    tau_12 = (lags[idx] + delta) / fs
    return tau_12, float(np.degrees(np.arcsin(np.clip(c * tau_12 / d, -1.0, 1.0))))
```

**Four-microphone subsample delay table**: Extending this fractional delay to a multichannel array, take a $4$-element ULA at $x=0,0.04,0.08,0.12\ \mathrm{m}$ with far-field source $\theta=30^\circ$, $c=343\ \mathrm{m/s}$, and $f_s=16\ \mathrm{kHz}$, so the inter-element delay is again $58.309\ \mu\mathrm{s}$ ($0.932945$ samples). To causally delay the earlier channels (Mics 2–4) into phase alignment with the latest-arriving Mic 1, the relative arrival times and required causal compensation delays are:

| Microphone $m$ | Arrival Delay Relative to Mic $1$, $\tau_{m1}$ ($\mu\mathrm{s}$) | Required Causal Delay to Align with Mic $1$ (samples) |
|---:|---:|---:|
| $1$ | $0$ | $0$ |
| $2$ | $-58.309$ | $0.932945$ |
| $3$ | $-116.618$ | $1.865889$ |
| $4$ | $-174.927$ | $2.798834$ |

Equal-weight averaging without subsample alignment suffers severe high-frequency phase cancellation; end-of-chapter Exercise [E04-07](#e04-07) works out the $-4.32\ \mathrm{dB}$ phasor loss at the $2298\ \mathrm{Hz}$ harmonic by hand and compares steady-state mean-square errors across four synthetic WAV files.

#### Reverberation Experiment: Joint Effect of $T_{60}$ and DRR

Inside real rooms, wall reflections superpose a train of delayed, attenuated copies onto the direct path, raising the GCC-PHAT background floor and often producing taller false peaks. Reporting reverberation time $T_{60}$ alone without the Direct-to-Reverberant Ratio (DRR) cannot predict localization trends.

Figure 13 runs a two-factor experiment separating the joint effects of $T_{60}$ and DRR: at $16\ \mathrm{kHz}$, fix direct-impulse energy at $1$ per channel (true $\tau_{12}=-9$ samples, i.e., $-0.5625\ \mathrm{ms}$), generate independent exponentially decaying random reflection tails of length $1.1T_{60}$ per channel with total tail energy normalized to target $\mathrm{DRR}\in\{+6,\,0,\,-6\}\ \mathrm{dB}$, and sweep $T_{60}\in\{0.1,\,0.4,\,0.8\}\ \mathrm{s}$ across $9$ conditions.

Each cell runs $150$ deterministic-seed trials (full linear convolution cropped to a $1024$-sample $64\ \mathrm{ms}$ frame with zero sensor white noise), applying Eq. (4-3)'s additive protection with fixed floor $10^{-10}$ in the denominator; a trial succeeds if the estimated peak lands within $-9\pm 1$ samples (per-trial records are archived in the [Figure 13 reverberation trial report](../codes/chapters/ch04/reports/figure13_gcc_reverb.json)):

| Target DRR | $T_{60}=0.1\ \mathrm{s}$ | $T_{60}=0.4\ \mathrm{s}$ | $T_{60}=0.8\ \mathrm{s}$ |
|---|---:|---:|---:|
| $+6\ \mathrm{dB}$ | $150$ | $150$ | $150$ |
| $0\ \mathrm{dB}$ | $149$ | $148$ | $150$ |
| $-6\ \mathrm{dB}$ | $50$ | $57$ | $68$ |

The bottom row exposes the **energy-dilution effect at fixed DRR**: when total reflection-tail energy is locked to roughly $4\times$ direct energy ($\mathrm{DRR}=-6\ \mathrm{dB}$), $T_{60}=0.1\ \mathrm{s}$ packs all $4\times$ energy tightly right behind the direct sound so individual early reflection taps have high amplitude and easily spawn taller false spikes; $T_{60}=0.8\ \mathrm{s}$ spreads the same energy budget across an $8\times$ longer decay axis, lowering individual reflection tap heights so fewer single spikes outgrow the direct peak.

Inside a real physical room, however, stepping away from the array attenuates direct energy as $1/r^2$ against a nearly uniform reverberant field, sharply worsening DRR. Therefore, **reverberant localization metrics should always report both $T_{60}$ and $\mathrm{DRR}$ (or source distance)**.

Engineering defenses against low-DRR reverberation rely on three main tactics: prioritizing syllable onset transients; accumulating multi-frame sliding histograms or feeding the Chapter 9 Kalman gated tracker; or blindly estimating the **Coherent-to-Diffuse Ratio (CDR)** from a diffuse-field coherence prior to down-weight reverberation-dominated bins (see [§4.6.4](#sec-4-6-4) and [E04-23](#e04-23)).

![Figure 13 Joint effect of T60 and DRR on GCC-PHAT](../figures_en/fig13_gcc_reverb.png)

Reading all three panels of Figure 13:

- **Figure 13(a) — Single-frame correlation curves at $\mathrm{DRR}=0\ \mathrm{dB}$** (generated with a fixed deterministic random seed; see the companion script): horizontal axis shows delay ($-4$ to $4\ \mathrm{ms}$), with the dashed black line at true $-0.5625\ \mathrm{ms}$. The solid green curve ($T_{60}=0.1\ \mathrm{s}$) exhibits strong early-reflection side peaks near $0.4$ around $0$–$0.5\ \mathrm{ms}$, whereas the dotted red curve ($T_{60}=0.8\ \mathrm{s}$) spreads reflection energy into lower, more uniform ripples.
- **Figure 13(b) — Hit rate over $150$ trials with $95\%$ Wilson confidence intervals**: $\mathrm{DRR}=+6\ \mathrm{dB}$ and $0\ \mathrm{dB}$ stay close to $100\%$, while $\mathrm{DRR}=-6\ \mathrm{dB}$ drops to $33\%$–$45\%$ across all three decay times.
- **Figure 13(c) — Peak-to-median contrast**: vertical axis shows $\max g/(\operatorname{median}|g|+10^{-12})$ (solid markers and shaded bands denote medians and interquartile ranges across $150$ trials), stratifying cleanly across $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$.

#### Dual-Microphone Multi-Speaker Localization via Time–Frequency Sparsity (WDO / DUET) [★★ Advanced]

A two-microphone GCC-PHAT estimate that keeps one global peak per frame has trouble representing several simultaneous talkers. The time–frequency representation provides another clue. Ideal **W-Disjoint Orthogonality (WDO)** means the sources occupy disjoint sets of time–frequency bins. For some speech signals and analysis windows, most of one talker's energy falls in bins where other talkers are weak. This is a useful approximation ([Yılmaz and Rickard, §III](https://personal.math.ubc.ca/~oyilmaz/preprints/duet_YR.pdf#page=4)).

Exploiting this sparsity, **DUET (Degenerate Unmixing Estimation Technique)** by [Yılmaz and Rickard (*IEEE TSP*, 2004)](https://doi.org/10.1109/TSP.2004.828896) forms the complex spectral ratio $X_2(k,\ell)/X_1(k,\ell)=\hat a(k,\ell)e^{-\mathrm{j}2\pi f_k\hat\delta(k,\ell)}$ at each active bin, extracting instantaneous relative symmetric attenuation $\hat\alpha(k,\ell)=\hat a-\hat a^{-1}$ and relative delay

$$\hat\delta(k,\ell)=-\frac{1}{2\pi f_k}\arg\!\left(\frac{X_2(k,\ell)}{X_1(k,\ell)}\right)\quad(f_k>0).$$

Using the symmetric mapping $\hat\alpha=\hat a-\hat a^{-1}$ instead of raw ratio $\hat a$ keeps left and right sources balanced on the histogram axis: equal amplitude $\hat a=1$ maps to $0$, and swapping channels ($\hat a\mapsto 1/\hat a$) simply flips the sign (e.g., $2-1/2=+1.5$ vs. $1/2-2=-1.5$) instead of cramping $(0,1)$ against $(1,\infty)$. Note that $\hat\delta=\tau_{21}=-\tau_{12}$, and sensor spacing must stay below half the shortest wavelength to avoid phase wrapping. DUET then accumulates a power-weighted smoothed 2D histogram on the $(\alpha,\delta)$ plane with weights $|X_1 X_2|^p f_k^q$.

The histogram can form several peaks when sources have distinguishable attenuation and delay pairs and each dominates enough bins. Two sources with the same attenuation and delay fall in the same cluster. Strong reverberation can reduce the number of bins dominated by one source, broadening the clusters or making them overlap.

> A single microphone pair is easily misled by an isolated reflection spike at low DRR or under multiple sources. Section 4.3 introduces SRP-PHAT, projecting every microphone pair's full correlation curve onto a spatial grid for joint voting.

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT: Accumulating Spatial Response Across Microphone Pairs

Dual-mic GCC-PHAT inspects just one pair and fails whenever a wall reflection outgrows the direct peak. Steered Response Power (SRP) changes perspective: at every candidate spatial point $\vec r$, compute the geometric predicted delay $\tau_{ij}(\vec r)$ for every microphone pair $(i,j)$, look up each pair's GCC-PHAT value at that predicted delay, sum across pairs, and choose the location with the highest total score:

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

Here the near-field predicted arrival-time difference is $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$, where $d_m(\vec r)=\|\vec r_m-\vec r\|$ is the Euclidean distance from candidate point $\vec r$ to Microphone $m$. Fixing a non-degenerate range difference for one pair traces one branch of a hyperbola in the plane (§4.4).

Why is Eq. (4-6)—a sum of cross-correlations over distinct pairs $i<j$—called Steered Response **Power**? First check the positive phase-advance sign: sound traveling from $\vec r$ to Mic $m$ undergoes propagation lag $t_m(\vec r)=d_m(\vec r)/c$, multiplying its spectrum by $e^{-\mathrm{j}2\pi ft_m(\vec r)}$. Steering to $\vec r$ therefore applies the **phase-advance kernel** $e^{+\mathrm{j}2\pi ft_m(\vec r)}$ to cancel every channel's lag and align the direct wave in phase.

Start with $M=2$ microphones and expand $(a+b)(a^*+b^*)=|a|^2+|b|^2+2\operatorname{Re}\{ab^*\}$. Plugging in phase-advanced whitened spectra $a=\tilde X_1(f)e^{+\mathrm{j}2\pi ft_1(\vec r)}$ and $b=\tilde X_2(f)e^{+\mathrm{j}2\pi ft_2(\vec r)}$ with $t_1-t_2=\tau_{12}(\vec r)$ yields

$$|a+b|^2=\underbrace{|a|^2+|b|^2}_{2\text{ (position-independent)}}+2\operatorname{Re}\!\Bigl\{\tilde X_1(f)\tilde X_2^*(f)e^{+\mathrm{j}2\pi f\tau_{12}(\vec r)}\Bigr\}.$$

The first two squares form a flat constant $2$ independent of $\vec r$, while the cross-term integrates over frequency to twice the dual-mic GCC-PHAT. Extending directly to $M$ microphones with $\tilde X_m(f)=X_m(f)/|X_m(f)|$ splits $|Y(f,\vec r)|^2$ into $M$ diagonal auto-terms and $M(M-1)$ off-diagonal cross-terms:

$$\begin{aligned}
|Y(f,\vec r)|^2
&=\left|\sum_{m=1}^M\tilde X_m(f)
e^{+\mathrm{j}2\pi ft_m(\vec r)}\right|^2\\
&=\sum_{m=1}^M|\tilde X_m(f)|^2
+2\sum_{1\le i<j\le M}\operatorname{Re}\!\Bigl\{\\
&\qquad\tilde X_i(f)\tilde X_j^*(f)
e^{+\mathrm{j}2\pi f\tau_{ij}(\vec r)}\Bigr\}.
\end{aligned}$$

The first term $\sum_{m=1}^M|\tilde X_m(f)|^2$ does not depend on candidate coordinate $\vec r$ at all—it is a constant pedestal across the map. Subtracting it and integrating over frequency leaves exactly twice the pairwise sum of $R^{\mathrm{PHAT}}_{x_ix_j}(\tau_{ij}(\vec r))$, derived systematically in [DiBiase (Ph.D. Thesis, Brown University, 2000)](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf). Dropping the diagonal auto-powers saves compute and removes directionless sensor self-noise bias.

#### Geometric Prediction, Discrete Implementation, and Acceleration Families

A concrete living-room example shows how multi-pair voting rescues a fooled pair. Take $4$ microphones in a rectangle ($6$ pairs) with a talker at $0^\circ$ and a strong glass-wall reflection at $+45^\circ$. Suppose pair $(1,2)$ scores $0.70$ at $0^\circ$ but hits a false $0.85$ peak at $+45^\circ$; single-pair GCC-PHAT jumps to $+45^\circ$.

The other $5$ pairs have different orientations, so the reflection scatters to an average score of $0.25$ at $+45^\circ$ while all five score $0.75$ at $0^\circ$. Summing all $6$ pairs yields $0.70+5\times 0.75=\mathbf{4.45}$ at $0^\circ$ versus $0.85+5\times 0.25=\mathbf{2.10}$ at $+45^\circ$, recovering the true direction; see [§9.4](09_source-tracking.md#sec-9-4) for feeding multi-peak extractions into a tracker.

The reference [SRP-PHAT implementation](../codes/chapters/ch04/core/doa.py) (`srp_phat`) performs far-field azimuth scanning by summing cross-terms directly over the supplied $F$ nonnegative frequency bins and $L$ STFT frames, using far-field plane-wave predicted delays $\tau_{ij}(\theta)=-(\vec r_i-\vec r_j)^\top\vec u(\theta)/c$. Let $B=M(M-1)/2$ denote the total number of unordered microphone pairs (distinct from the signal bandwidth $B$ in §4.2), $G_{ij}(k,\ell)=X_i(k,\ell)X_j^*(k,\ell)$ the raw cross-spectrum, and $\tilde G_{\mathrm{PHAT},ij}(k,\ell)$ its whitened version (shortened to $G,\tilde G_{\mathrm{PHAT}}$ below):

$$\begin{aligned}
g_{ij}&=\max_{k,\ell}|G_{ij}(k,\ell)|,\\
\tilde G_{\mathrm{PHAT}}&=\begin{cases}
G/|G|,&|G|>\varepsilon g_{ij},\\
0,&\text{otherwise},
\end{cases}\\
\overline G_{\mathrm{PHAT},ij}(k)&=\frac1L\sum_{\ell=1}^L \tilde G_{\mathrm{PHAT},ij}(k,\ell),\\
\tau_{ij}(\theta)&=-\frac{(\vec r_i-\vec r_j)^\top\vec u(\theta)}{c},\\
v_{ij}(k,\theta)&=e^{+\mathrm{j}2\pi f_k\tau_{ij}(\theta)},\\
C_{ij}(\theta)&=\frac1F\sum_{k=1}^F
\operatorname{Re}\{\overline G_{\mathrm{PHAT},ij}v_{ij}\},\\
S(\theta)&=\frac1B\sum_{i<j}C_{ij}(\theta).
\end{aligned}\tag{4-7}$$

Comparing Eq. (4-7) with the continuous power expansion, note three implementation details: first, it normalizes per frame with hard-gated PHAT before averaging across frames; second, it averages one-sided bins equally without doubling interior positive bins; third, the denominators remain fixed at $L,F,B$ even when weak bins are gated to zero, so callers should verify peak prominence rather than trusting `argmax` on a flat score array.

In NumPy, Eq. (4-7) vectorizes cleanly in three steps without nested loops: pack the frame-averaged whitened cross-spectra into `G_bar` of shape `(B, F)`; precompute the phase-advance table `V` across $N_g$ candidate angles with shape `(N_g, B, F)`; then evaluate all grid scores at once via `S = np.einsum("bf,gbf->g", G_bar, V).real / (B * F)`.

**Three classical acceleration families for SRP-PHAT**. Brute-force full-grid scanning costs $O(N_{\mathrm{grid}}B)$ (via IFFT lookup) or $O(N_{\mathrm{grid}}BF)$ (direct frequency sum), which becomes heavy in 3D rooms or large arrays. Practical systems rely on three acceleration strategies:

1. **Hierarchical Volumetric Branch-and-Bound (H-SRP / Volumetric SRP)**: recursively partitions the search space from coarse to fine voxels, computes an upper bound on the achievable SRP score inside each coarse voxel from its per-pair delay bounds $[\tau_{ij,\min},\tau_{ij,\max}]$, safely prunes entire voxels whose upper bound falls below the current best candidate, and refines surviving regions—reducing evaluations by one to two orders of magnitude without missing the global optimum.
2. **Low-Rank SVD Projection (SVD-PHAT)**: introduced by [Grondin and Glass (*ICASSP*, 2019)](https://doi.org/10.1109/ICASSP.2019.8683253). It stacks the complex steering phase table across all $N_{\mathrm{grid}}$ candidate points, $B$ pairs, and $F$ bins into a matrix $\mathbf W\in\mathbb C^{N_{\mathrm{grid}}\times BF}$, whose effective numerical rank $K_{\mathrm{svd}}\ll\min(N_{\mathrm{grid}},BF)$ is low because neighboring grid points and bins have strongly correlated phases.

    Computing an offline truncated SVD $\mathbf W\approx\mathbf U\mathbf S\mathbf V^H$ lets online inference project the current whitened cross-spectrum vector $\vec y\in\mathbb C^{BF}$ into $K_{\mathrm{svd}}$ dimensions via $\vec z=\mathbf V^H\vec y$ at cost $O(K_{\mathrm{svd}}BF)$, then take real inner products with rows $\vec d_q^\top$ of $\mathbf D=\mathbf U\mathbf S$.

    Normalizing $\vec d_q^*$ and $\vec z$ enables $k$-d tree nearest-neighbor search to reduce the $O(K_{\mathrm{svd}}N_{\mathrm{grid}})$ row scan, though this matches the original low-rank SRP ranking only when candidate row norms are approximately equal, and the online projection itself remains linear in $BF$.

3. **Steering-Vector Merging of Parallel Pairs (SMP-PHAT)**: see [Grondin et al. (2022)](https://arxiv.org/html/2203.14409v1). On regular geometries (uniform linear, rectangular planar, or cubic arrays), many distinct microphone pairs share the exact same displacement vector $\vec r_i-\vec r_j$ and therefore identical far-field predicted delays $\tau_{ij}(\theta)$. SMP-PHAT sums the whitened cross-spectra of parallel equal-baseline pairs directly in the frequency domain before taking IFFTs and table lookups, eliminating redundant transforms.

#### Worked Example 4-1: Six-Pair Accumulation in SRP-PHAT

**Inputs and convention**: A planar $4$-mic rectangular array sits at $\vec r_1=(0,0)$, $\vec r_2=(0.04,0)$, $\vec r_3=(0,0.03)$, and $\vec r_4=(0.04,0.03)\ \mathrm{m}$ ($4\ \mathrm{cm}\times 3\ \mathrm{cm}$); the true point source sits at $\vec p=(2.0,1.5)\ \mathrm{m}$. Take $c=343\ \mathrm{m/s}$ and $f_s=16\ \mathrm{kHz}$ (one sample period corresponds to path length $c/f_s=0.0214375\ \mathrm{m}$).

To isolate waveform noise, model each pair's correlation curve by an ideal normalized $\operatorname{sinc}$ peak: at delay mismatch $\Delta\delta$ samples from the true delay, the correlation equals $\sin(\pi\Delta\delta)/(\pi\Delta\delta)$ ($1$ at $\Delta\delta=0$).

**Step 1 — True distances and pairwise delays from the true source**: Compute $d_i=\|\vec p-\vec r_i\|$:

| Microphone $i$ | Distance Expression | $d_i\ (\mathrm{m})$ |
|---:|---|---:|
| $1$ | $\sqrt{2^2+1.5^2}=\sqrt{6.25}$ | $2.500000$ |
| $2$ | $\sqrt{1.96^2+1.5^2}=\sqrt{6.0916}$ | $2.468117$ |
| $3$ | $\sqrt{2^2+1.47^2}=\sqrt{6.1609}$ | $2.482116$ |
| $4$ | $\sqrt{1.96^2+1.47^2}=\sqrt{6.0025}$ | $2.450000$ |

Convert each pair's true delay to samples via $\delta_{ij}=(d_i-d_j)/0.0214375$: e.g., $\delta_{12}=(2.500000-2.468117)/0.0214375\approx +1.4873$ samples.

**Step 2 — Compare Candidate A $(2.0,1.5)\ \mathrm{m}$ (true source) against Candidate B $(0.5,0.5)\ \mathrm{m}$ (near-range point in nearly the same direction)**: Distances from B to the four microphones are approximately $0.707107, 0.679412, 0.686222, 0.657647\ \mathrm{m}$. The six delay mismatches $\Delta\delta_{ij}=\delta_{ij}(\vec r_B)-\delta_{ij}$ and $\operatorname{sinc}$ scores are:

| Pair $(i,j)$ | Truth (A's prediction) | B's prediction | B's mismatch $\Delta\delta_{ij}$ | B's $\operatorname{sinc}$ score |
|---|---:|---:|---:|---:|
| $(1,2)$ | $+1.4873$ | $+1.2919$ | $-0.1954$ | $0.9384$ |
| $(1,3)$ | $+0.8342$ | $+0.9742$ | $+0.1400$ | $0.9681$ |
| $(1,4)$ | $+2.3324$ | $+2.3071$ | $-0.0252$ | $0.9990$ |
| $(2,3)$ | $-0.6530$ | $-0.3177$ | $+0.3354$ | $0.8250$ |
| $(2,4)$ | $+0.8451$ | $+1.0152$ | $+0.1701$ | $0.9531$ |
| $(3,4)$ | $+1.4981$ | $+1.3329$ | $-0.1652$ | $0.9557$ |

**Result and failure boundary**: Candidate A attains the full score $6.0000$; Candidate B sums (without intermediate rounding) to $5.6392$. Even though B sits nearly two meters from the true source, its similar azimuth combined with the tiny $5\ \mathrm{cm}$ diagonal aperture keeps its score at $94\%$ of the peak. By contrast, a candidate in another quadrant at $(-1.0,1.5)\ \mathrm{m}$ contributes roughly $0.12,0.83,0.10,0.05,0.86,0.12$, dropping the total to $2.08$. Consequently, centimeter-scale arrays have poor radial range sensitivity and depend heavily on subsample delay interpolation.

![Figure 14 SRP-PHAT spatial grid accumulation](../figures_en/fig14_srp_grid.png)

Sharpening localization along range requires expanding the array aperture. Figure 14 illustrates a meter-scale distributed $4$-mic array at $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$ with true source at $(5.5,3.8)\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and a Gaussian correlation-peak model of standard deviation $\sigma_\tau=1/6000\ \mathrm{s}\approx 166.7\ \mu\mathrm{s}$ per pair:

- **Figure 14(a) — Candidate-point geometry**: Four blue dots mark the $4\ \mathrm{m}\times 3\ \mathrm{m}$ microphones, the red five-pointed star marks the true source, the green square marks a candidate point $\vec r$ on a schematic coarse grid, and four dotted orange segments depict computing range differences to form predicted delays $\tau_{ij}(\vec r)$.
- **Figure 14(b) — Accumulated score heatmap on a $90\times 68$ grid**: Evaluates the mean of all six pairwise Gaussian correlation scores over $x\in[-0.5,7.0]\ \mathrm{m}$, $y\in[-0.5,5.2]\ \mathrm{m}$ (color scale $0$–$1$ denotes normalized mean correlation rather than physical acoustic intensity). Six bright iso-TDOA hyperbolic bands intersect at the upper right, forming a single bright peak around the white circle true source $(5.500,3.800)\ \mathrm{m}$. The red star marking the highest-scoring discrete grid point falls at $(5.5674,3.8388)\ \mathrm{m}$, about $0.0778\ \mathrm{m}$ from the truth—it maximizes the six-pair TDOA Gaussian score and need not coincide with the grid point closest in Euclidean distance ([E04-12](#e04-12) verifies the exact difference between the two).

**Grid quantization error bound**: Grid step $\Delta$ is *not* an error lower bound—if the true source lands directly on a grid node, quantization error is $0$. On a 1D uniform grid $\{0^\circ,2^\circ,4^\circ\}$ ($\Delta=2^\circ$), true angles $2^\circ,2.5^\circ,3^\circ$ have nearest-grid errors of $0^\circ,0.5^\circ,1^\circ$, so the ideal nearest-grid maximum quantization bias is bounded above by $\Delta/2$; under reverberation when a wrong side peak wins, actual errors can far exceed $\Delta/2$.

**Estimating a steering angle from a real recording**. Use the first DICIT recording from Task 2 of the [LOCATA development set](https://zenodo.org/records/3630471). From the speech-activity interval where loudspeaker A speaks alone, take $[2.59,2.82)\ \mathrm{s}$ and use the 15 nominal microphone coordinates in Table 1 of the [LOCATA release documentation](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf) to predict delays.

With $1024$-sample windows and a $512$-sample hop, $20$ complete frames fall inside this interval. Using their $375$–$3000\ \mathrm{Hz}$ bins to scan $-90^\circ$ to $+90^\circ$ in $1^\circ$ steps (measured clockwise from the array's $+y$ axis toward $+x$) places the peak at $+34^\circ$, compared with $+33.64^\circ$ from optical motion capture expressed in array coordinates (optical data serve only as the reference check; the sector and single-speaker interval are given).

Pass $+34^\circ$ to the [recording comparison in Chapter 5 §5.4](05_beamforming.md#sec-5-4) and score it on another A-only excerpt and a B-only excerpt from the same recording. Because the scan estimates horizontal azimuth, that comparison also checks what happens when the beamformer uses measured source-to-microphone distances instead.

You can listen directly to this **LOCATA 15-mic real-room localization and steering case** bundled with the repository ($48\ \mathrm{kHz}$, shared export gain $4$; see [dataset notice](../assets/readme/cases/locata/NOTICE.txt) and [level plot](../assets/readme/cases/locata/levels-en.svg)) to hear how passing an accurate DOA estimate to delay-and-sum and MVDR progressively suppresses interferer B:

| Real 15-Mic Audio Clip | Localization & Steering Role | 300–3400 Hz Interferer-Only Reduction vs. Raw Mic |
|---|---|---:|
| [1. Raw Single Mic](../assets/readme/cases/locata/before.wav) | Reference channel 7 (talkers A, B, and room reverb) | `0.00 dB` baseline |
| [2. 15-Mic Delay-and-Sum](../assets/readme/cases/locata/after.wav) | Steered to talker A's estimated azimuth | `8.96 dB` reduction |
| [3. 15-Mic Loaded MVDR](../assets/readme/cases/locata/mvdr.wav) | Distortionless toward A with an adaptive null on B | `16.38 dB` reduction |
| [4. Full-Band MVDR + Postfilter](../assets/readme/cases/locata/focus.wav) | Adds a B-direction monitor branch for extra attenuation | `21.90 dB` reduction |

> When direct-path TDOAs for every pair have already been reliably extracted and associated with a single source, we can switch to the algebraic two-stage geometric solvers of Section 4.4.

<a name="sec-4-4"></a>

### 4.4 Geometric Solvers for Two-Stage Localization

Multiplying a pair's measured delay $\tau_{ij}$ by sound speed $c$ yields the signed range difference $c\tau_{ij}$, tracing one branch of a hyperbola in 2D (one sheet of a hyperboloid in 3D; zero delay degenerates to the perpendicular bisector, endfire to a ray). Choosing Microphone $1$ as the common reference, the range differences of the remaining $M-1$ microphones form a nonlinear geometric system:

$$\begin{aligned}
d_i(\vec p)&=\|\vec p-\vec r_i\|,\\
d_i(\vec p)-d_1(\vec p)&=c\tau_{i1},\\
i&=2,\ldots,M.
\end{aligned}\tag{4-8}$$

Why only $M-1$ of the $M(M-1)/2$ pairs are independent is derived in [E04-10](#e04-10). Eq. (4-8) provides $M-1$ independent equations: general near-field localization requires at least $3$ non-collinear microphones in 2D and $4$ in 3D (coplanar arrays retain an upper/lower mirror ambiguity). By contrast, Chan's two-step closed-form solver below augments the reference range $R_1=\|\vec p-\vec r_1\|$ as an independent first-stage unknown, thus requiring at least $4$ microphones in 2D and $5$ in 3D with a full-column-rank geometry matrix.

#### Worked Example 4-2: Numerical TDOA Geometric Solver—Turning Two Delays into a Direction

**Inputs and convention**: Three microphones lie coplanar on the horizontal plane $z=0$ in a right-angle L-shape: $\vec r_1=(0,0,0)$, $\vec r_2=(0.04,0,0)\ \mathrm{m}$, $\vec r_3=(0,0.04,0)\ \mathrm{m}$ ($d=4\ \mathrm{cm}$), $c=343\ \mathrm{m/s}$. Measured arrival-time differences relative to Mic $1$ are $\tau_{21}=+0.0583\ \mathrm{ms}$ and $\tau_{31}=+0.0825\ \mathrm{ms}$. Find the 3D arrival direction $(\theta,\phi_{\mathrm{el}})$ and explain the planar mirror ambiguity.

**Step 1 — Convert to signed path differences**: $c\tau_{21}=343\times 0.0583\times 10^{-3}=0.0199969\ \mathrm{m}\approx 2.00\ \mathrm{cm}$ and $c\tau_{31}=343\times 0.0825\times 10^{-3}=0.0282975\ \mathrm{m}\approx 2.83\ \mathrm{cm}$.

**Step 2 — Solve horizontal direction cosines**: In the far field, $c\tau_{i1}=-(\vec r_i-\vec r_1)^\top\vec u$, so $c\tau_{21}=-du_x$ and $c\tau_{31}=-du_y$:

$$\begin{aligned}
u_x&=-\frac{0.0199969}{0.04}=-0.4999225,\\
u_y&=-\frac{0.0282975}{0.04}=-0.7074375.
\end{aligned}$$

Remember that $u_x,u_y$ are coordinate projections of the 3D unit vector—do not plug them separately into the 1D dual-mic $\arcsin$ formula.

**Step 3 — Visible-region check and vertical component $u_z$**: Check the unit-disk condition $u_x^2+u_y^2\approx 0.2499225+0.5004678=0.7503903\le 1$, which is physically consistent and gives

$$u_z=\pm\sqrt{1-0.7503903}\approx\pm 0.499610.$$

If measurement noise pushes $u_x^2+u_y^2>1$, the observation has left the 3D visible region and taking a real square root is invalid. The $\pm$ sign reflects the upper/lower hemisphere mirror ambiguity of any $z=0$ coplanar array; assuming an upper-hemisphere source on a tabletop array selects $u_z=+0.499610$.

**Step 4 — Convert to azimuth $\theta$ and elevation $\phi_{\mathrm{el}}$**: Under this book's coordinates, the three unit-vector entries are $u_x=\cos\phi_{\mathrm{el}}\sin\theta$, $u_y=\cos\phi_{\mathrm{el}}\cos\theta$, and $u_z=\sin\phi_{\mathrm{el}}$, giving

$$\begin{aligned}
\theta&=\operatorname{atan2}(u_x,u_y)\\
&=\operatorname{atan2}(-0.4999225,-0.7074375)\approx -144.75^\circ,\\
\phi_{\mathrm{el}}&=\arcsin(u_z)=\arcsin(0.499610)\approx 29.97^\circ.
\end{aligned}$$

In external software measuring azimuth counterclockwise from $+x$, $\varphi=\operatorname{atan2}(u_y,u_x)\approx -125.25^\circ$, satisfying $\theta\equiv 90^\circ-\varphi\pmod{360^\circ}$. The four-decimal input delays came from rounding the reference direction $\vec u_{\mathrm{ref}}=(-0.5,-\sqrt{2}/2,+0.5)^\top$ (exact angles $-144.74^\circ,30^\circ$) to $0.1\ \mu\mathrm{s}$ steps, which alone introduces roughly $0.02^\circ$–$0.03^\circ$ of rounding drift.

**Step 5 — Back-substitution and near-field curvature error**: Substituting the recovered $\vec u$ back into $c\tau_{i1}=-\vec u\cdot\vec r_i$ reproduces $+0.0583\ \mathrm{ms}$ and $+0.0825\ \mathrm{ms}$ exactly.

Placing the source along $\vec u_{\mathrm{ref}}$ at near-field range $L=2\ \mathrm{m}$ yields spherical-wave delays from Eq. (4-8) of $\tau_{21}\approx 0.059175\ \mathrm{ms}$ and $\tau_{31}\approx 0.083036\ \mathrm{ms}$, exceeding the far-field values by only $1.49\%$ and $0.70\%$ (shrinking to $0.30\%$ and $0.14\%$ at $L=10\ \mathrm{m}$), confirming that centimeter-scale arrays can safely use the plane-wave model at medium-to-far range.

#### Chan's Two-Step Closed-Form Weighted Solver and Local Iteration [★★ Advanced]

**Route 1 — Chan's Two-Step Closed-Form Weighted Least Squares**. The hyperbolic system Eq. (4-8) is nonlinear because of the square roots $\|\vec p-\vec r_i\|$. The clever idea of [Chan and Ho (*IEEE TSP*, 1994)](https://doi.org/10.1109/78.301830) splits the problem into two linear passes: Stage 1 temporarily treats the unknown reference range $R_1=\|\vec p-\vec r_1\|$ as an extra variable so squaring cancels $\|\vec p\|^2$ identically; Stage 2 then re-imposes the geometric constraint $R_1^2=\|\vec p-\vec r_1\|^2$ via a second linear weighted least-squares step.

First check the algebra on a minimal 2D toy example: set $\vec r_1=(0,0)$, $\vec r_2=(1,0)$, and true source $\vec p=(0,1)$, so $R_1=1$, $d_2=\sqrt{2}$, and signed range difference $b_2=d_2-R_1=\sqrt{2}-1$. Now walk through the exact three-step cancellation.

Write $b_i=c\tau_{i1}$ ($i=2,\ldots,M$), rearrange Eq. (4-8) as $\|\vec p-\vec r_i\|=b_i+R_1$, and square both sides:

$$\|\vec p\|^2-2\vec r_i^\top\vec p+\|\vec r_i\|^2=b_i^2+2b_iR_1+R_1^2.$$

Substitute $R_1^2=\|\vec p-\vec r_1\|^2=\|\vec p\|^2-2\vec r_1^\top\vec p+\|\vec r_1\|^2$ into the right-hand side; the nonlinear $\|\vec p\|^2$ cancels identically from both sides. Grouping terms and dividing by $2$ gives

$$\begin{aligned}
&(\vec r_1-\vec r_i)^\top\vec p-b_iR_1\\
&\qquad=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)=h_i.
\end{aligned}$$

Check our toy example: the left-hand side evaluates to $(-1,0)\cdot(0,1)-(\sqrt{2}-1)\cdot 1=1-\sqrt{2}$, and the right-hand side evaluates to $\tfrac12\big((\sqrt{2}-1)^2+0-1\big)=\tfrac12(3-2\sqrt{2}-1)=1-\sqrt{2}$—an exact match.

Define the augmented unknown vector $\vec\xi_1=[\vec p^\top,R_1]^\top$ (avoiding $\vec\theta$ to prevent collision with azimuth) and $(M-1)\times(D+1)$ design matrix with rows $\mathbf G_{i-1,:}=[(\vec r_1-\vec r_i)^\top,-b_i]$ so $\mathbf G\vec\xi_1=\vec h$. To avoid colliding with the ESPRIT rotational operator $\boldsymbol\Psi$ in §4.6.2, we denote Chan's two-stage weighting covariance matrices by $\mathbf W_{\mathrm{Chan}}$ and $\mathbf W'_{\mathrm{Chan}}$:

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\\
h_i&=\tfrac12(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\vec h,\\
\mathbf W_{\mathrm{Chan}}&=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\\
\mathbf W'_{\mathrm{Chan}}&=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

Unpacking the error propagation and weighting matrices of both stages in Eq. (4-9):

1. **Stage-1 weighting matrix $\mathbf W_{\mathrm{Chan}}$ and sensor threshold**: In 2D, $\vec\xi_1=[p_x,p_y,R_1]^\top$ has $3$ unknowns, requiring $M\ge 4$ microphones ($M\ge 5$ in 3D). Write noisy range differences as $b_i=b_i^0+c\,\delta\tau_i$, where $\delta\tau_i$ is the TDOA error and true values obey $b_i^0+R_1^0=d_i^0$. Substituting into the stage-1 equation residual $\psi_i=h_i-\mathbf G_{i-1,:}\vec\xi_1^0$ and subtracting the exact noiseless identity yields

    $$\begin{aligned}
    \psi_i&=\tfrac12\big(b_i^2-(b_i^0)^2\big)+(b_i-b_i^0)R_1^0\\
    &=c(b_i^0+R_1^0)\delta\tau_i+\tfrac{1}{2}c^2(\delta\tau_i)^2\\
    &=c\,d_i^0\,\delta\tau_i+\tfrac{1}{2}c^2(\delta\tau_i)^2\approx c\,d_i^0\,\delta\tau_i.
    \end{aligned}$$

    In vector form $\vec\psi\approx c\mathbf B\,\delta\vec\tau$, where $\mathbf Q=\mathbb{E}[\delta\vec\tau\,\delta\vec\tau^\top]$ is the $(M-1)\times(M-1)$ TDOA measurement error covariance and $\mathbf B=\operatorname{diag}(d_2^0,\ldots,d_M^0)$ holds true source-to-microphone distances. Forming the outer-product expectation gives $\mathbf W_{\mathrm{Chan}}=\mathbb{E}[\vec\psi\vec\psi^\top]\approx c^2\mathbf B\mathbf Q\mathbf B$, with units $\mathrm{m}^4$ matching $h_i^2$.

    Because $d_i^0$ are initially unknown, implementations first compute a preliminary estimate $\hat{\vec\xi}_1^{(0)}$ using $\mathbf W_{\mathrm{Chan}}\approx\mathbf Q$, form $\hat{\mathbf B}$ from its implied distances, and run one refinement pass with $\hat{\mathbf W}_{\mathrm{Chan}}=c^2\hat{\mathbf B}\mathbf Q\hat{\mathbf B}$, simultaneously obtaining the covariance estimate $\operatorname{Cov}(\hat{\vec\xi}_1)\approx(\mathbf G^\top\hat{\mathbf W}_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}$.

2. **Stage-2 quadratic constraint and square-root failure boundary**: Stage 1 treats $R_1$ and $\vec p$ as independent variables, so noisy solutions violate $R_1^2=\|\vec p-\vec r_1\|^2$. Define relative coordinates $\vec\delta=\vec p-\vec r_1=[\delta_x,\delta_y]^\top$ and stack the squared Stage-1 estimates into $\vec y_2=[(\hat\delta_x^{(1)})^2,\,(\hat\delta_y^{(1)})^2,\,(\hat R_1^{(1)})^2]^\top$. Here $\mathbf G_2$ encodes three linear equations in $[\delta_x^2,\delta_y^2]^\top$: the first two keep $\delta_x^2\approx(\hat\delta_x^{(1)})^2$ and $\delta_y^2\approx(\hat\delta_y^{(1)})^2$, while the third restores the Pythagorean constraint $\delta_x^2+\delta_y^2\approx(\hat R_1^{(1)})^2$. Denoting Stage-1 error by $\vec e_1=[e_x,e_y,e_R]^\top$, expand each squared difference:

    $$\begin{aligned}
    \mathbf G_2&=\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}\in\mathbb R^{3\times 2},\\
    (\hat\delta_k^{(1)})^2-(\delta_k^0)^2&=2\delta_k^0 e_k+e_k^2\approx 2\delta_k^0 e_k,\\
    (\hat R_1^{(1)})^2-(R_1^0)^2&=2R_1^0 e_R+e_R^2\\
    &\approx 2R_1^0 e_R.
    \end{aligned}$$

    Defining the diagonal error-propagation matrix $\mathbf B'=\operatorname{diag}(\hat\delta_x^{(1)},\hat\delta_y^{(1)},\hat R_1^{(1)})$, the stage-2 residual obeys $\vec\psi'\approx 2\mathbf B'\vec e_1$, introducing the factor $2^2=4$ in $\mathbf W'_{\mathrm{Chan}}=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'$.

    Solving WLS under $\mathbf W'_{\mathrm{Chan}}$ for $[\widehat{\delta_x^2},\widehat{\delta_y^2}]^\top$, taking square roots with signs copied from Stage 1, and adding back $\vec r_1$ approaches the near-field CRLB at low noise.

    Two practical **engineering failure modes** bound Stage 2: first, when a source approaches a reference coordinate axis ($\hat\delta_x^{(1)}\to 0$ or $\hat\delta_y^{(1)}\to 0$), $\mathbf B'$ and $\mathbf W'_{\mathrm{Chan}}$ become singular and the quadratic error term $e_k^2$ is no longer negligible; second, strong noise or near-axis geometry can drive $\widehat{\delta_k^2}<0$, causing real square roots to fail. Both regimes require regularizing or pseudoinverting $\mathbf W'_{\mathrm{Chan}}$, or keeping Stage 1 and refining via Levenberg–Marquardt iteration below.

**Route 2 — Taylor-series local linearization (Gauss–Newton / Levenberg–Marquardt iteration)**. When only the minimum sensor count is available (e.g., $3$ mics in 2D) or a coarse grid initialization $\vec p$ exists, stack measured range differences $\vec z=[c\tau_{21},\ldots,c\tau_{M1}]^\top$, predictions $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$, and residuals $\boldsymbol\varepsilon=\vec z-\vec h(\vec p)$ (measured minus predicted).

First-order Taylor expansion $\vec h(\vec p+\Delta\vec p)\approx\vec h(\vec p)+\mathbf J\Delta\vec p$ leads to the Gauss–Newton normal equations; adding a damping factor $\mu\ge 0$ prevents overshoot from distant initial guesses or ill-conditioning, yielding the Levenberg–Marquardt (LM) update:

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\boldsymbol\varepsilon,\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p.
\end{aligned}\tag{4-10}$$

Setting $\mu=0$ recovers undamped Gauss–Newton; reversing the residual definition to $\vec h-\vec z$ flips the update sign. Differentiating $d_i(\vec p)=\|\vec p-\vec r_i\|_2$ ($\vec p\ne\vec r_i$) produces the **unit line-of-sight vector** $\vec v_i(\vec p)$ from Microphone $i$ toward $\vec p$, whose difference forms row $i-1$ of the $(M-1)\times D$ Jacobian matrix:

$$\begin{aligned}
\vec v_i(\vec p)&=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\\
\mathbf J_{i-1,:}&=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).
\end{aligned}\tag{4-11}$$

In the far field, all line-of-sight vectors become nearly parallel and $\mathbf J$ degenerates along the radial range direction. Numerical solvers prefer QR or SVD over forming $\mathbf J^\top\mathbf J$; because sharing reference $t_1$ correlates errors across rows, upgrading to Generalized Least Squares (GLS) when error covariance $\mathbf C$ is known reduces total localization variance (full one-step hand calculation and Gauss–Markov comparison in [E04-14](#e04-14)), while strong outliers are rejected via RANSAC or Huber robust losses.

#### Geometric Dilution of Precision (GDOP) and Local Validity Range

An identical $10\ \mu\mathrm{s}$ delay jitter causes vastly different angular errors at broadside versus endfire—an effect termed **Geometric Dilution of Precision (GDOP)**. Differentiating the far-field dual-mic relation $\tau=(d/c)\sin\theta$ gives $\mathrm{d}\tau=(d\cos\theta/c)\,\mathrm{d}\theta$, hence $\mathrm{d}\theta=\frac{c}{d\cos\theta}\mathrm{d}\tau$. When $\cos\theta$ is bounded away from zero and $\sigma_\tau$ is small, first-order error propagation gives

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

Eq. (4-12) reveals two physical levers:

- **Aperture lever $1/d$**: at broadside ($\theta=0^\circ$) with $d=4\ \mathrm{cm}$, $\sigma_\tau=10\ \mu\mathrm{s}$ translates to roughly $4.9^\circ$ standard deviation; doubling the spacing halves the angular standard deviation.
- **Azimuth-cosine lever $1/|\cos\theta|$**: at $\theta=60^\circ$, $\cos 60^\circ=0.5$ doubles the standard deviation and quadruples variance; near endfire ($\theta\to\pm 90^\circ$), linearization breaks down and one should evaluate Eq. (4-4) and the visible region directly.

On 3D horizontal planar arrays (such as tabletop circular or rectangular arrays), elevation suffers severe **Vertical Dilution of Precision (VDOP)**. Differentiating $u_z^2=\sin^2\phi_{\mathrm{el}}=1-u_x^2-u_y^2$ gives $2\sin\phi_{\mathrm{el}}\cos\phi_{\mathrm{el}}\,\mathrm{d}\phi_{\mathrm{el}}=-2u_x\mathrm{d}u_x-2u_y\mathrm{d}u_y$; canceling the factor $2$ yields $\mathrm{d}\phi_{\mathrm{el}}=-(u_x\mathrm{d}u_x+u_y\mathrm{d}u_y)/(\sin\phi_{\mathrm{el}}\cos\phi_{\mathrm{el}})$.

As a source approaches the array plane ($\phi_{\mathrm{el}}\to 0^\circ$), $\sin\phi_{\mathrm{el}}\to 0$ drives elevation error amplification toward infinity. Purely planar arrays therefore measure horizontal azimuth reliably, whereas accurate low-elevation estimation requires physical vertical aperture.

![Figure 94 Schematic of TDOA hyperbolic intersections and far-field Geometric Dilution of Precision (GDOP)](../figures_en/fig94_tdoa_hyperbolas_gdop.png)

Reading both panels of Figure 94 summarizes the geometric precision behavior of two-stage localization:

- **Figure 94(a) — Near-field hyperbolic intersection**: iso-TDOA hyperbolas from two orthogonal baselines cross at a wide angle at the near-field source, constraining both bearing and range tightly; farther from the array, each hyperbola merges onto its dashed far-field asymptote.
- **Figure 94(b) — Near- vs. far-field uncertainty under fixed delay error $\pm\Delta\tau$**: because the two hyperbolic families intersect at a wide angle in the near field, the green uncertainty patch stays compact in both range and bearing; in the far field they run nearly parallel, stretching the red uncertainty patch sharply along range.

Following the same constant-width delay-band geometry from Figure 94(b) also clarifies Eq. (4-12)'s angular dilution: as a source rotates from broadside toward endfire, the hyperbolic asymptote sector widens as $1/|\cos\theta|$, magnifying the bearing uncertainty produced by the same $\pm\Delta\tau$.

#### Near-Field Model Mismatch: Same Angle, Different Range Still Alters the Steering Vector

Step 5 of Worked Example 4-2 verified that a compact array can safely use the plane-wave model beyond $2\ \mathrm{m}$. Conversely, when a talker leans within tens of centimeters of a tabletop array, how large is the mismatch from clinging to a far-field plane-wave model?

Take an $M=3$ ULA at $x_1=-5\ \mathrm{cm},x_2=0,x_3=+5\ \mathrm{cm}$ ($y=0$), with a point source at range $r=20\ \mathrm{cm}$ from the center mic and azimuth $\theta=30^\circ$, i.e., $(0.10000,0.17321)\ \mathrm{m}$. True spherical distances are $[0.22913,0.20000,0.18028]\ \mathrm{m}$, giving true path differences relative to the center mic $\boldsymbol\delta_{\mathrm{sph}}=[+29.13,\ 0,\ -19.72]\ \mathrm{mm}$.

Applying the far-field formula $-x_m\sin 30^\circ$ predicts symmetric $[+25.00,\ 0,\ -25.00]\ \mathrm{mm}$, incurring errors of $+4.13,0,+5.28\ \mathrm{mm}$. The RMS path mismatch is $\sqrt{(4.13^2+0+5.28^2)/3}\approx 3.87\ \mathrm{mm}$, equivalent to $11.3\ \mu\mathrm{s}$ of delay mismatch—or roughly $16.2^\circ$ RMS phase mismatch at $4\ \mathrm{kHz}$.

**Anchor algorithm: range $\times$ angle spherical scanning**. Using the same $3$-mic array ($c=343\ \mathrm{m/s}$, checking geometric delays only), compute planar coordinates $\vec p(r,\theta)=(r\sin\theta,r\cos\theta)$, spherical path differences $\delta_m=d_m-d_2$, and the 3-channel TDOA RMS mismatch relative to $\delta_m^{\mathrm{obs}}$. Including the identically zero center-reference term $m=2$ makes the denominator $3$:

$$\begin{aligned}
e_m&=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J=\sqrt{\frac13\sum_{m=1}^3e_m^2}.
\end{aligned}\tag{4-13}$$

Evaluating $J$ on a $3\times 3$ grid for observations $\boldsymbol\delta^{\mathrm{obs}}=[+29.13,0,-19.72]\ \mathrm{mm}$ (delays $[+84.9,0,-57.5]\ \mu\mathrm{s}$) generated by truth $(0.20\ \mathrm{m},30^\circ)$ gives the table below; for wideband near-field ML localization, see [Chen, Hudson, and Yao (*IEEE TSP*, 2002)](https://doi.org/10.1109/TSP.2002.800420):

| Candidate Range $r$ | $\theta=20^\circ$ | $\theta=30^\circ$ | $\theta=40^\circ$ |
|---:|---:|---:|---:|
| $0.20\ \mathrm{m}$ | $18.6\ \mu\mathrm{s}$ | **$0.0\ \mu\mathrm{s}$** | $17.1\ \mu\mathrm{s}$ |
| $0.50\ \mathrm{m}$ | $18.6\ \mu\mathrm{s}$ | $6.8\ \mu\mathrm{s}$ | $19.7\ \mu\mathrm{s}$ |
| $2.00\ \mathrm{m}$ | $20.1\ \mu\mathrm{s}$ | $10.2\ \mu\mathrm{s}$ | $21.1\ \mu\mathrm{s}$ |

**Result and unobservability boundary**: The grid zeroes out uniquely at $(0.20\ \mathrm{m},30^\circ)$, yet along $\theta=30^\circ$ the mismatch jumps $6.8\ \mu\mathrm{s}$ from $0.20\ \mathrm{m}$ to $0.50\ \mathrm{m}$ and only another $3.4\ \mu\mathrm{s}$ from $0.50\ \mathrm{m}$ to $2.00\ \mathrm{m}$. Because $\partial\tau/\partial r$ decays as $O(1/r^2)$, once range greatly exceeds array aperture, the cost valley flattens into a long trough and the system should honestly report "range unobservable; outputting DOA only."

**Unified inverse-range $\rho = 1/r$ near- and far-field parameterization**. The $O(1/r^2)$ sensitivity decay also explains why parameterizing directly by metric range $r\in[r_{\min},\infty)$ suffers from unbounded truncation and vanishing Jacobians as $r\to\infty$. Replacing distance with **wavefront curvature (inverse range)** $\rho = 1/r \ge 0$ (in $\mathrm{m}^{-1}$) packs infinity into a compact box. Much like the distant ocean horizon looks flat ($\rho=0$) while a basketball held up close curves sharply ($r=0.2\ \mathrm{m}\Rightarrow\rho=5\ \mathrm{m}^{-1}$), the bounded box $\rho\in[0,5]\ \mathrm{m}^{-1}$ spans from $20\ \mathrm{cm}$ to an ideal plane wave without arbitrary range cutoffs or vanishing gradients.

Taking the array center at $\vec r_0 = \vec 0$ and unit look vector $\vec u$ toward the source $\vec p = \vec u/\rho$, the exact spherical distance from microphone $m$ is

$$r_m(\theta,\rho) = \frac{1}{\rho}\sqrt{1 - 2\rho(\vec r_m^\top\vec u) + \rho^2\|\vec r_m\|_2^2}.$$

Subtracting the center range $r_0 = 1/\rho$, rationalizing the numerator by multiplying top and bottom by $1+\sqrt{1-2\rho(\vec r_m^\top\vec u)+\rho^2\|\vec r_m\|_2^2}$, and expanding in $\rho$ yields the differential path length:

$$\begin{aligned}
\Delta r_m(\theta,\rho)
&= r_m - r_0 \\
&= \bigl[-2(\vec r_m^\top\vec u) + \rho\|\vec r_m\|_2^2\bigr]\\
&\quad\times\Bigl(1 + \sqrt{1 - 2\rho(\vec r_m^\top\vec u) + \rho^2\|\vec r_m\|_2^2}\Bigr)^{-1} \\
&= -\vec r_m^\top\vec u
  + \frac{\rho}{2}\Bigl(\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2\Bigr) \\
&\quad + O\bigl(\rho^2\|\vec r_m\|_2^3\bigr).
\end{aligned}$$

Rationalization eliminates $1/\rho$ catastrophic cancellation and holds identically for all $\rho \ge 0$. At $\rho = 0$, it reduces smoothly to the far-field plane-wave path difference $-\vec r_m^\top\vec u$, while its derivative with respect to $\rho$ remains the finite constant $\frac{1}{2}\bigl(\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2\bigr)=\frac{1}{2}r_{m,\perp}^2$.

By the Pythagorean theorem, $\|\vec r_m\|_2^2-(\vec r_m^\top\vec u)^2$ is simply the squared **perpendicular distance** $r_{m,\perp}^2$ from Mic $m$ to the source line-of-sight axis. There is no $r\to\infty$ singularity; curvature information vanishes only when transverse aperture collapses (such as ULA endfire, where $r_{m,\perp}=0$).

Consequently, 2D search or Gauss–Newton optimization over the compact box $(\theta,\rho)\in[-\pi/2,\pi/2]\times[0,\rho_{\max}]$ ($\rho_{\max}=1/r_{\min}$) covers far-field ($\rho=0$) and near-field ($\rho>0$) sources seamlessly, bridging Chapter 4 DOA directly to [near-field acoustic imaging in Chapter 12](12_acoustic-imaging.md#sec-12-2) and [acoustic distance bubbles in Chapter 15](15_target-extraction-diarization.md#sec-15-3).

Checking curvature phase on the same $3$-mic ULA ($x_m\in\{-5,0,+5\}\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, $f=4\ \mathrm{kHz}$): at $\theta=30^\circ$, $\rho=0$ yields far-field path differences $[+25.00,0,-25.00]\ \mathrm{mm}$ ($0^\circ$ curvature phase).

Moving the source to $r=0.50\ \mathrm{m}$ ($\rho=2.0\ \mathrm{m}^{-1}$) shifts exact path differences to $[+26.78,0,-23.03]\ \mathrm{mm}$, giving a curvature increment of $[+1.78,0,+1.97]\ \mathrm{mm}$ (close to the quadratic term $\frac{1}{2}\rho x_m^2\cos^2 30^\circ=+1.875\ \mathrm{mm}$).

At $4\ \mathrm{kHz}$, this induces $[+7.48^\circ,0^\circ,+8.27^\circ]$ of curvature phase (RMS $6.44^\circ$); at broadside $\theta=0^\circ$, both outer mics experience $+2.49\ \mathrm{mm}$ path increment and $+10.47^\circ$ curvature phase.

> Two-stage geometric solvers require associating pairwise TDOAs to the same source beforehand, which suffers combinatorial blow-up under concurrent talkers. Section 4.5 returns to frequency-domain spatial covariance matrices to inspect multiple candidate sources simultaneously on a single angular spectrum.

<a name="sec-4-5"></a>

### 4.5 Beam-Scanning Methods: Bartlett and Capon

Beam-scanning methods form the $M\times M$ sample spatial covariance matrix $\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^{L}\vec x_\ell\vec x_\ell^H$ from $L$ STFT snapshots $\vec x_\ell=\vec x(f_k,\ell)$ at a fixed narrowband bin $f_k$, steer a spatial filter across each candidate direction $\theta$, and record the output power spectrum (omitting the fixed bin argument $f_k$ below).

**Conventional beam scanning (Bartlett spatial spectrum)**. Applying complex weights $\vec w$ yields per-frame output $y_\ell=\vec w^H\vec x_\ell$, whose average output power is $\frac{1}{L}\sum_{\ell=1}^L |y_\ell|^2=\frac{1}{L}\sum_{\ell=1}^L \vec w^H\vec x_\ell\vec x_\ell^H\vec w=\vec w^H\hat{\mathbf R}_{xx}\vec w$. Setting unnormalized delay-and-sum weights $\vec w=\vec a(\theta)$ gives:

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

Implementations vary only by constant scaling: unit-norm weights $\vec w=\vec a(\theta)/\sqrt M$ preserve white-noise power and divide the spectrum by $M$; unit-gain weights $\vec w=\vec a(\theta)/M$ satisfy $\vec w^H\vec a(\theta)=1$ and divide output power by $M^2$. Whenever $\|\vec a(\theta)\|_2=\sqrt M$ is constant across angles, these scalings leave peak positions unchanged.

Comparing with §4.3's expansion shows that replacing $\hat{\mathbf R}_{xx}$ with the PHAT-whitened cross-spectral matrix and dropping its diagonal turns Bartlett scanning into single-frequency SRP-PHAT. Because its weights align only the steered angle without suppressing other directions, Bartlett resolution is limited by the conventional mainlobe width.

**Adaptive minimum-variance scanning (Capon / MVDR spatial spectrum)**. At each scan angle $\theta$, [Capon (1969, Eq. (18))](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) solves for the optimal complex weight vector minimizing total output power $\vec w^H\hat{\mathbf R}_{xx}\vec w$ subject to the distortionless constraint $\vec w^H\vec a(\theta)=1$:

$$\min_{\vec w\in\mathbb C^M}\;\vec w^H\hat{\mathbf R}_{xx}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta)=1.$$

No complex calculus is needed to certify the global optimum—only the Hermitian positive-definite square root $\hat{\mathbf R}_{xx}^{1/2}$ ([Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)) and the Cauchy–Schwarz inequality ([Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)). Assuming $\hat{\mathbf R}_{xx}\succ\mathbf 0$, insert $\hat{\mathbf R}_{xx}^{1/2}\hat{\mathbf R}_{xx}^{-1/2}=\mathbf I_M$ inside the unit-gain constraint:

$$\begin{aligned}
1&=\big|\vec w^H\vec a(\theta)\big|^2\\
&=\Big|\big(\hat{\mathbf R}_{xx}^{1/2}\vec w\big)^H
\big(\hat{\mathbf R}_{xx}^{-1/2}\vec a(\theta)\big)\Big|^2\\
&\le\big(\vec w^H\hat{\mathbf R}_{xx}\vec w\big)
\big(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)\big).
\end{aligned}$$

Setting $q(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)>0$ and dividing by $q(\theta)$ establishes the strict lower bound $\vec w^H\hat{\mathbf R}_{xx}\vec w\ge 1/q(\theta)$. Cauchy–Schwarz achieves equality if and only if the two vectors are collinear, i.e., $\hat{\mathbf R}_{xx}^{1/2}\vec w_o=\lambda\hat{\mathbf R}_{xx}^{-1/2}\vec a(\theta)\iff\vec w_o=\lambda\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)$.

Enforcing $\vec w_o^H\vec a(\theta)=1$ fixes $\lambda=1/q(\theta)$, giving the unique global optimal weight and minimum output power (for the equivalent Wirtinger Lagrangian derivation, see [Chapter 0 §0.4.2](00_math-foundations.md#sec-0-4-2) and [Chapter 5 §5.4](05_beamforming.md#sec-5-4)):

$$\begin{aligned}
\vec w_o&=\frac{\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)},\\
\vec w_o^H\hat{\mathbf R}_{xx}\vec w_o&=\frac{1}{q(\theta)},
\end{aligned}$$

which gives the Capon spatial spectrum:

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

When scanning away from a true source, the optimizer uses remaining degrees of freedom to attenuate the true source and depress $P_C(\theta)$; when scanning onto a true source, the distortionless constraint forces it to pass the source, forming a sharp peak.

When snapshot count $L<M$, $\hat{\mathbf R}_{xx}$ is singular, so practical code applies diagonal loading and solves linear systems instead of explicit inversion: stack grid steering columns into `A_grid`, compute `R_inv_A = np.linalg.solve(R_dl, A_grid)`, then form `q = np.sum(A_grid.conj() * R_inv_A, axis=0).real` and `P_C = 1.0 / q`. Always distinguish power-dimensioned **absolute loading** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$ from scale-invariant dimensionless **relative loading** $\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$.

Also distinguish the loaded Capon score from physical output power. Write $\mathbf R_{\mathrm{dl}}=\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$ and weights $\vec w_\varepsilon=\mathbf R_{\mathrm{dl}}^{-1}\vec a/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)$.

The loaded Capon score $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\mathbf R_{\mathrm{dl}}\vec w_\varepsilon$ exceeds physical output power $\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon$ by $\varepsilon\|\vec w_\varepsilon\|_2^2$.

With $\hat{\mathbf R}_{xx}=\operatorname{diag}(1,9)$, $\vec a=[1,1]^\top$, and $\varepsilon=5$, the two quantities are $4.2$ and $1.3$, respectively; reports should state which quantity is plotted.

#### Worked Example 4-3: Bartlett vs. Capon—Two Readings of the Same $\hat{\mathbf{R}}_{xx}$

**Inputs and convention**: Consider an $M=2$ half-wavelength ULA ($\vec a(\theta)=[1,e^{+\mathrm{j}\pi\sin\theta}]^\top$) with one source at $\theta=0^\circ$ (power $1$) and independent per-channel white noise variance $\sigma^2=0.25$ (input SNR $6.02\ \mathrm{dB}$). The ideal population covariance is $\hat{\mathbf R}_{xx}=\vec a_0\vec a_0^H+0.25\mathbf I=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$.

**Bartlett spectrum (Eq. 4-14)**: Expanding the $2\times 2$ products explicitly:

- At $\theta=0^\circ$ ($\vec a_0=[1,1]^\top$): $[1,1]\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}\begin{bmatrix}1\\1\end{bmatrix}=[2.25,2.25]\begin{bmatrix}1\\1\end{bmatrix}=\mathbf{4.5}$;
- At $\theta=30^\circ$ ($\vec a_{30}=[1,+\mathrm{j}]^\top$, $\vec a_{30}^H=[1,-\mathrm{j}]$): $[1,-\mathrm{j}]\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}\begin{bmatrix}1\\\mathrm{j}\end{bmatrix}=(1.25+\mathrm{j})+(-\mathrm{j}+1.25)=\mathbf{2.5}$.

This yields a peak-to-valley ratio of only $4.5/2.5=1.8$ ($2.55\ \mathrm{dB}$).

**Capon spectrum (Eq. 4-15)**: $\det\hat{\mathbf R}_{xx}=1.25^2-1=0.5625$ and $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$.

- At $\theta=0^\circ$: numerator $[1,1]\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}\begin{bmatrix}1\\1\end{bmatrix}=0.5$, giving $q(0^\circ)=0.5/0.5625=8/9\implies P_C(0^\circ)=\mathbf{1.125}$ (signal power $1$ plus averaged white noise $0.125$);
- At $\theta=30^\circ$: numerator $[1,-\mathrm{j}]\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}\begin{bmatrix}1\\\mathrm{j}\end{bmatrix}=2.5$, giving $q(30^\circ)=2.5/0.5625=40/9\implies P_C(30^\circ)=9/40=\mathbf{0.225}$.

Capon widens the peak-to-valley ratio to $1.125/0.225=\mathbf{5.0}$ ($6.99\ \mathrm{dB}$). At $30^\circ$, the optimal weight $\vec w_{\mathrm{opt}}=[0.5-0.4\mathrm{j},\,-0.4+0.5\mathrm{j}]^\top$ drives the complex response at the true $0^\circ$ source down to $0.1-0.1\mathrm{j}$ (power gain $0.02$), striking the minimum-total-power trade-off between suppressing $0^\circ$ leakage and limiting white-noise amplification.

> When the source count $K$ is known or estimable, can we strip away the noise floor and exploit the geometric orthogonality between signal and noise subspaces directly? Section 4.6 develops subspace algorithms and source enumeration systematically.

<a name="sec-4-6"></a>

### 4.6 Subspace Methods: MUSIC, ESPRIT, Wideband Focusing, and Source Enumeration

Subspace methods orthogonally decompose the $M$-dimensional observation space into a $K$-dimensional **signal subspace** and an $(M-K)$-dimensional **noise subspace**; for complex inner-product spaces, orthogonal projection, and SVD background, see [Chapter 0 §0.3](00_math-foundations.md#sec-0-3).

> **Reading Priority for Section 4.6**
>
> - **Essential on first pass**: [§4.6.1](#sec-4-6-1) (MUSIC and coherent multipath spatial smoothing), the dedicated **root-MUSIC** subsection immediately following it, and [§4.6.5](#sec-4-6-5) (AIC and MDL source-count estimation), which build the core subspace mechanism and source-count prerequisite.
> - **Read on demand for engineering and research**: [§4.6.2](#sec-4-6-2) (ESPRIT and UCA phase-mode), [§4.6.3](#sec-4-6-3) (wideband coherent subspace focusing), and [§4.6.4](#sec-4-6-4) (direct-path screening under strong reverberation); feel free to skim these on a first reading and return when tackling circular arrays or heavy reverberation.

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC and Coherent Multipath Spatial Smoothing (FBSS)

**Three steps of MUSIC (Multiple Signal Classification)**, originally formulated by [Schmidt (*IEEE TAP*, 1986)](https://doi.org/10.1109/TAP.1986.1143830). Before reading the matrix proof, picture a 3D room for $M=3$ microphones and $K=2$ uncorrelated sources. The two true steering vectors span the room's 2D floor—the **signal subspace**—while the vertical plumb line rising straight to the ceiling is the remaining 1D **noise subspace**.

Scanning candidate angle $\theta$ is like waving a fixed-length stick (candidate steering vector $\vec a(\theta)$) around the room and measuring its **shadow length** $\|\mathbf E_n^H\vec a(\theta)\|_2$ on that vertical plumb line. The instant the stick lies flat on the floor (hitting a true source direction), its shadow collapses to $0$; inverting the squared shadow turns that zero denominator into a razor-thin spike. Tilting the stick off the floor leaves a nonzero shadow and drops the curve back to a low baseline (in $\mathbb C^M$, perpendicularity means zero Hermitian inner product).

Turning that geometric picture into an algorithm gives the three steps of MUSIC:

1. Perform Hermitian eigendecomposition on the $M\times M$ sample covariance $\hat{\mathbf R}_{xx}$ with eigenvalues ordered **descending**: the leading $K$ eigenvectors span the **signal subspace** $\mathbf E_s\in\mathbb C^{M\times K}$, and the trailing $M-K$ eigenvectors span the **noise subspace** $\mathbf E_n\in\mathbb C^{M\times(M-K)}$ (requiring $K<M$). Watch out for the **ascending-order trap** in `vals, vecs = np.linalg.eigh(R_hat)`: NumPy returns eigenvalues from smallest to largest, so the $M-K$ noise eigenvectors sit first as `E_n = vecs[:, :M - K]` (or reverse columns via `vecs = vecs[:, ::-1]` first); slicing the wrong end swaps signal and noise subspaces completely;
2. Under an ideal array manifold and spatially white noise, every true steering vector lies strictly inside the signal subspace and is orthogonal to the noise subspace;
3. Scan candidate directions $\theta$ and define the pseudospectrum as the reciprocal of the squared projection norm onto the noise subspace:

    $$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**Three-step proof of orthogonality**. First pin down every symbol in the narrowband observation model $\vec x=\mathbf A\vec s+\vec v$: the steering matrix $\mathbf A=[\vec a(\theta_1),\dots,\vec a(\theta_K)]\in\mathbb C^{M\times K}$ stacks the $K$ true steering vectors.

The complex source-amplitude vector is $\vec s=[s_1,\dots,s_K]^\top\in\mathbb C^K$ with covariance $\mathbf R_{ss}=\mathbb E[\vec s\vec s^H]\in\mathbb C^{K\times K}$, and zero-mean additive noise $\vec v\in\mathbb C^M$ has covariance $\mathbf R_{nn}=\mathbb E[\vec v\vec v^H]$ (for pure sensor white noise, $\mathbf R_{nn}=\mathbf R_{vv}=\sigma^2\mathbf I_M$).

**Step 1 — Expand the population covariance**. When zero-mean sources and noise are uncorrelated ($\mathbb E[\vec s\vec v^H]=\mathbf 0$) and background noise is pure spatially white sensor noise ($\mathbf R_{nn}=\mathbf R_{vv}=\sigma^2\mathbf I_M$), expanding the outer-product expectation term by term gives

$$\begin{aligned}
\mathbf R_{xx}
&=\mathbb E\big[(\mathbf A\vec s+\vec v)(\mathbf A\vec s+\vec v)^H\big]\\
&=\mathbf A\mathbb E[\vec s\vec s^H]\mathbf A^H+\mathbb E[\vec v\vec v^H]\\
&\quad+\mathbf A\underbrace{\mathbb E[\vec s\vec v^H]}_{\mathbf 0}
+\underbrace{\mathbb E[\vec v\vec s^H]}_{\mathbf 0}\mathbf A^H\\
&=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.
\end{aligned}\tag{4-17}$$

**Step 2 — White noise shifts eigenvalues without changing eigenvectors**. Denote the noiseless signal covariance by $\mathbf R_s=\mathbf A\mathbf R_{ss}\mathbf A^H$. When $K<M$, $\mathbf A$ has full column rank, and no sources are perfectly coherent ($\mathbf R_{ss}\succ\mathbf 0$), $\mathbf R_s$ is Hermitian positive semidefinite of rank $K$, with descending eigenvalues $\mu_1\ge\cdots\ge\mu_K>0$ and $\mu_{K+1}=\cdots=\mu_M=0$.

For any eigenpair $\mathbf R_s\vec u_i=\mu_i\vec u_i$, adding $\sigma^2\mathbf I_M$ gives

$$\mathbf R_{xx}\vec u_i=(\mathbf R_s+\sigma^2\mathbf I_M)\vec u_i=(\mu_i+\sigma^2)\vec u_i.$$

Thus $\mathbf R_{xx}$ and $\mathbf R_s$ share the exact same orthonormal eigenvectors: the leading $K$ eigenvalues $\lambda_i=\mu_i+\sigma^2>\sigma^2$ span the signal subspace $\mathbf E_s$, and the trailing $M-K$ eigenvalues equal $\sigma^2$ and span the noise subspace $\mathbf E_n$.

**Step 3 — Strict positive definiteness of $\mathbf R_{ss}$ forces orthogonality**. Take any noise eigenvector $\vec e$, which obeys $\mathbf R_{xx}\vec e=\sigma^2\vec e$. Substituting Eq. (4-17), canceling $\sigma^2\vec e$ on both sides, and left-multiplying by $\vec e^H$ produces a quadratic form:

$$\begin{aligned}
(\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M)\vec e=\sigma^2\vec e
&\;\Longrightarrow\;\mathbf A\mathbf R_{ss}\mathbf A^H\vec e=\vec 0,\\
(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)&=0.
\end{aligned}$$

Because $\mathbf R_{ss}\succ\mathbf 0$ is strictly positive definite, $\vec z^H\mathbf R_{ss}\vec z=0$ holds if and only if $\vec z=\vec 0$, forcing $\mathbf A^H\vec e=\vec 0$. This step pinpoints **the exact algebraic root of coherent-source failure**: if two sources become fully coherent so $\mathbf R_{ss}$ loses rank, a nonzero vector $\mathbf A^H\vec e\ne\vec 0$ can still annihilate the quadratic form, breaking orthogonality.

Stacking all $M-K$ noise eigenvectors into $\mathbf E_n$ yields $\mathbf E_n^H\mathbf A=\mathbf 0$, i.e., $\mathbf E_n^H\vec a(\theta_k)=\vec 0$ for every true source. Rewriting the denominator of Eq. (4-16) through the noise projector $\mathbf E_n\mathbf E_n^H$ gives

$$\|\mathbf E_n^H\vec a(\theta)\|_2^2=\vec a^H(\theta)(\mathbf E_n\mathbf E_n^H)\vec a(\theta),$$

which vanishes at every true source angle to create a sharp pseudospectrum peak and remains strictly positive off-source. Under colored noise $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$, left-multiply **both** the observation covariance and every candidate steering vector by a whitening matrix $\mathbf W=\mathbf R_{nn}^{-1/2}$ (see [E04-11](#e04-11)).

![Figure 95 Schematic of MUSIC subspace orthogonality and coherent multipath spatial smoothing](../figures_en/fig95_music_subspace_smoothing.png)

Figure 95 illustrates both core subspace mechanisms side by side: under ideal white noise and uncorrelated sources, every true steering vector lies wholly inside $\operatorname{span}(\mathbf E_s)$ with zero projection onto $\operatorname{span}(\mathbf E_n)$, producing sharp peaks in Eq. (4-16) while off-source vectors leave nonzero residuals; under fully coherent multipath, direct and reflected steering vectors lock into a single composite direction, collapsing signal-subspace rank until subarray spatial smoothing breaks the phase lock and restores full rank.

**Worked Example 4-4: Minimal Calculable MUSIC—Verifying Orthogonality Term by Term**

**Inputs and convention**: An $M=3$ half-wavelength ULA ($\zeta=e^{+\mathrm{j}\pi\sin\theta}$, $\vec a(\theta)=[1,\zeta,\zeta^2]^\top$) with a single source at $\theta=0^\circ$ (power $1$, noiseless $\sigma^2=0$).

1. **Population covariance**: $\vec a(0^\circ)=[1,1,1]^\top$, so $\mathbf R_{xx}(0^\circ)=\vec 1\vec 1^\top$ (all-ones matrix). Notice that while scanning candidate angles in Steps 2–4, **the observation matrix stays fixed at this $\mathbf R_{xx}(0^\circ)$**—only the test steering vector $\vec a(\theta)$ changes.
2. **Eigenvalues and noise basis**: The all-ones matrix has rank $1$ and trace $3$, so its descending eigenvalues are $\lambda_1=3,\ \lambda_2=\lambda_3=0$. Take orthonormal noise basis vectors summing to zero: $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$ and $\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$ ($\mathbf E_n=[\vec e_2,\vec e_3]$).
3. **Check true direction $0^\circ$**: $\vec a^H(0^\circ)\vec e_2=0$ and $\vec a^H(0^\circ)\vec e_3=0$; the denominator vanishes identically and the pseudospectrum diverges to infinity.
4. **Compare off-source angle $30^\circ$**: With $\vec a_{30}=[1,+\mathrm{j},-1]^\top$, $\vec a_{30}^H\vec e_2=(1+\mathrm{j})/\sqrt 2$ (squared modulus $1$) and $\vec a_{30}^H\vec e_3=(3-\mathrm{j})/\sqrt 6$ (squared modulus $5/3$), so the denominator equals $8/3$ and $P_{\mathrm{MU}}(30^\circ)=3/8=0.375$.

**Coherent multipath rank collapse and Forward–Backward Spatial Smoothing (FSS / FBSS)**. When a reflection is a delayed copy of direct sound, $S_2(f)=q(f)S_1(f)$, normalizing direct-path power to $\mathbb E[|S_1(f)|^2]=1$ yields source covariance $\mathbf R_{ss}=\begin{bmatrix}1&q^*\\q&|q|^2\end{bmatrix}$ with determinant $|q|^2-|q|^2=0$ and rank $1$. Returning to the 3D room picture, the 2D floor spanned by two independent sources collapses into a single 1D stick—the noise subspace expands to swallow both true steering directions, so standard MUSIC fails.

In practice, this collapse is deceptively convincing: consider two half-wavelength mics receiving equal-amplitude in-phase $0^\circ$ direct sound plus a $30^\circ$ specular reflection ($\vec v=[2,\,1+\mathrm{j}]^\top$). Single-frequency covariance still has strict rank $1$, unit coherence magnitude, and eigenvalue ratio $61$ under $0.1\mathbf I_2$ white noise—looking just like a clean single source—yet single-source MUSIC places a $17.49$ false peak at **$14.48^\circ$** while both true angles score only $3.0$ (full calculation and WAV check in [E04-20](#e04-20)). High single-bin coherence never rules out a strong specular reflection.

How do we break that phase lock? Since time snapshots stay locked together, we **slide across space to create pseudo-snapshots**: slicing a uniform linear array into overlapping shifted subarrays advances each incoming wave by an *angle-dependent* phase step from one subarray to the next; averaging subarray covariances decorrelates the locked cross-terms and reopens a full-rank signal subspace.

A minimal 4-mic check makes this tangible (full calculation in [E04-04](#e04-04)): two in-phase coherent sources at $\mp 30^\circ$ produce the rank-$1$ composite vector $\vec v=[2,0,-2,0]^\top$. Slicing the first $3$ elements $\vec u_1=[2,0,-2]^\top$ and last $3$ elements $\vec u_2=[0,-2,0]^\top$ gives two orthogonal vectors whose average $\frac{1}{2}(\vec u_1\vec u_1^H+\vec u_2\vec u_2^H)$ has eigenvalues $[4,2,0]$, restoring rank $2$.

Formally, **Forward Spatial Smoothing (FSS)** by [Shan, Wax, and Kailath (*IEEE TASSP*, 1985)](https://doi.org/10.1109/TASSP.1985.1164649) partitions an $M$-element ULA into $L$ overlapping $P$-element subarrays ($P=M-L+1$). Define inter-element phase steps $\psi_k=\frac{2\pi d}{\lambda}\sin\theta_k$ and the unitary diagonal matrix $\mathbf D=\operatorname{diag}(e^{+\mathrm{j}\psi_1},\ldots,e^{+\mathrm{j}\psi_K})$ (obeying $\mathbf D^H=\mathbf D^{-1}$).

Shifting right by $l-1$ elements multiplies column $k$ by $e^{+\mathrm{j}(l-1)\psi_k}$, so the $l$-th subarray manifold obeys $\mathbf A^{(l)}=\mathbf A_P\mathbf D^{l-1}$ ($l=1,\ldots,L$, with $\mathbf A_P\in\mathbb C^{P\times K}$, $\mathbf R_{\mathrm f}\in\mathbb C^{P\times P}$, and $\overline{\mathbf R}_{ss}\in\mathbb C^{K\times K}$). Using $(\mathbf D^{l-1})^H=\mathbf D^{-(l-1)}$ and averaging across all $L$ subarrays gives

$$\begin{aligned}
\mathbf R_{\mathrm f}
&=\frac{1}{L}\sum_{l=1}^{L}\mathbf R_{xx}^{(l)}\\
&=\mathbf A_P\overline{\mathbf R}_{ss}\mathbf A_P^H+\sigma^2\mathbf I_P,\\
\overline{\mathbf R}_{ss}
&=\frac{1}{L}\sum_{l=1}^{L}\mathbf D^{l-1}\mathbf R_{ss}\mathbf D^{-(l-1)}.
\end{aligned}$$

In code, there is no need to re-slice raw waveforms—simply average the $L$ diagonal $P\times P$ sub-blocks of the full $M\times M$ sample covariance: `R_f = sum(R_hat[l:l + P, l:l + P] for l in range(L)) / L`.

For $K$ fully coherent sources ($\mathbf R_{ss}=\vec c\vec c^H$, $c_k\ne 0$), define the $L\times K$ Vandermonde matrix $[\mathbf V_L]_{l,k}=(e^{+\mathrm{j}\psi_k})^{l-1}$ ($l=1,\ldots,L$) and stack shifted amplitude columns into $\mathbf C_{\mathrm f}\in\mathbb C^{K\times L}$ to write the smoothed source covariance in Gram form:

$$\begin{aligned}
\mathbf C_{\mathrm f}
&=[\vec c,\,\mathbf D\vec c,\,\ldots,\,\mathbf D^{L-1}\vec c]
=\operatorname{diag}(\vec c)\mathbf V_L^\top,\\
\overline{\mathbf R}_{ss}
&=\frac{1}{L}\mathbf C_{\mathrm f}\mathbf C_{\mathrm f}^H.
\end{aligned}$$

Whenever $L\ge K$ and the angles are unaliased (distinct $e^{+\mathrm{j}\psi_k}$), the $L\times K$ Vandermonde matrix $\mathbf V_L$ has full column rank $K$, restoring $\operatorname{rank}(\overline{\mathbf R}_{ss})=K$.

Combining $L\ge K$ with $P>K$ (to retain a noise subspace) yields $M=P+L-1\ge (K+1)+K-1=2K$: forward smoothing requires at least $M\ge 2K$ microphones, resolving at most $\lfloor M/2\rfloor$ fully coherent sources at reduced effective aperture $(P-1)d$.

Exploiting ULA centrosymmetry, **Forward–Backward Spatial Smoothing (FBSS)** by [Pillai and Kwon (*IEEE TASSP*, 1989)](https://doi.org/10.1109/29.17496) introduces the $P\times P$ real symmetric anti-diagonal exchange matrix $\mathbf J$ ($\mathbf J^H=\mathbf J$ and $\mathbf J^2=\mathbf I_P$). Checking entry $p$ ($p=1,\dots,P$) of the conjugate-reversed steering vector gives $e^{-\mathrm{j}(P-p)\psi}=e^{-\mathrm{j}(P-1)\psi}e^{+\mathrm{j}(p-1)\psi}$.

Thus the manifold obeys $\mathbf J\vec a_P^*(\theta)=e^{-\mathrm{j}(P-1)\psi}\vec a_P(\theta)$, or in matrix form $\mathbf J\mathbf A_P^*=\mathbf A_P\mathbf D^{-(P-1)}$. Averaging $\mathbf R_{\mathrm f}$ with its conjugate-reversed copy gives

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J\mathbf R_{\mathrm f}^*\mathbf J\big).\tag{4-18}$$

Here $\mathbf R_{\mathrm{fb}}\in\mathbb C^{P\times P}$. In NumPy, pre- and post-multiplying by $\mathbf J$ simply flips rows and columns simultaneously without constructing $\mathbf J$: `R_fb = 0.5 * (R_f + np.flip(R_f.conj(), axis=(0, 1)))`.

Using $(\mathbf A_P\overline{\mathbf R}_{ss}\mathbf A_P^H)^*=\mathbf A_P^*\overline{\mathbf R}_{ss}^*(\mathbf A_P^*)^H$, $\mathbf J^H=\mathbf J$, $\mathbf J\mathbf A_P^*=\mathbf A_P\mathbf D^{-(P-1)}$, and $\mathbf D^*=\mathbf D^{-1}$ step by step (combining exponents $-(P-1)-(l-1)=-(P+l-2)$):

$$\begin{aligned}
\mathbf J\mathbf R_{\mathrm f}^*\mathbf J
&=(\mathbf J\mathbf A_P^*)\overline{\mathbf R}_{ss}^*(\mathbf J\mathbf A_P^*)^H\\
&\quad+\sigma^2\mathbf J\mathbf I_P\mathbf J\\
&=\mathbf A_P\!\Bigl(\frac{1}{L}\sum_{l=1}^{L}\mathbf D^{-(P+l-2)}\\
&\qquad\times\mathbf R_{ss}^*\mathbf D^{+(P+l-2)}\Bigr)\!\mathbf A_P^H
+\sigma^2\mathbf I_P,
\end{aligned}$$

which adjoins $L$ conjugate-reversed columns $\mathbf D^{-(P+l-2)}\vec c^*$ (block $\mathbf C_{\mathrm b}$) beside $\mathbf C_{\mathrm f}$. Restoring a $K$-dimensional signal subspace requires full-column-rank $\mathbf A_P$, $\operatorname{rank}[\mathbf C_{\mathrm f},\mathbf C_{\mathrm b}]=K$, and $P\ge K+1$. The column-count condition $2L\ge K$ is necessary; away from degenerate phases, minimum sensor count drops from FSS's $2K$ to **$M\ge\lceil 3K/2\rceil$** (source capacity **$\lfloor 2M/3\rfloor$**).

Keep the failure boundary in mind: spatial smoothing requires shift-symmetric geometry, shrinks effective aperture, and FBSS can still lose rank at specific degenerate phases—for example, with $K=3,L=2,P=4$ and $\vec c=\mathbf D^{-(P+L-2)/2}\vec 1$, the backward columns merely reverse the forward columns, capping rank at $2$ (a $K=2$ degenerate phase case is also noted in [E04-04](#e04-04)).

#### root-MUSIC: ULA Polynomial Rooting

For a ULA, **root-MUSIC polynomial rooting** converts angular grid search into polynomial root finding on the complex plane (see the Z-plane unit-circle geometry in [Appendix C §18.2, Fig. 117(a)](18_appendix-advanced-math.md#sec-18-2)). Set $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$, steering vector $\vec a(z)=[1,z,\ldots,z^{M-1}]^\top$, and noise projector $\mathbf Q=\mathbf E_n\mathbf E_n^H$.

Five steps turn the unit-circle MUSIC denominator into a root-finding polynomial:

**Step 1 — Analytic continuation off the unit circle**. On $|z|=1$, $z^*=1/z=z^{-1}$, so the conjugate transpose $\vec a^H(z)=[1,z^*,\ldots,(z^*)^{M-1}]$ coincides identically with the analytic row vector $\vec a^\top(z^{-1})=[1,z^{-1},\ldots,z^{-(M-1)}]$.

Replacing $\vec a^H(z)$ by $\vec a^\top(z^{-1})$ extends the denominator to all nonzero $z\in\mathbb C\setminus\{0\}$ as $f(z)=\vec a^\top(z^{-1})\mathbf Q\vec a(z)=\sum_{m,n}Q_{mn}z^{n-m}$. Collecting like powers along each diagonal and multiplying through by $z^{M-1}$ yields the degree-$2(M-1)$ polynomial:

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}f(z)=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

Two NumPy details prevent sign bugs: diagonal sum $r=n-m$ matches `np.diagonal(Q, offset=r).sum()`, and `np.roots(coeffs)` expects **descending powers** (`coeffs = [np.diagonal(Q, offset=r).sum() for r in range(M - 1, -M, -1)]`); reversing the order yields reciprocal roots and flips every estimated angle.

**Step 2 — Conjugate symmetry of coefficients**. Because $\mathbf Q=\mathbf E_n\mathbf E_n^H$ is Hermitian ($Q_{mn}=Q_{nm}^*$), swapping summation indices $(m,n)$ proves $c_{-r}=c_r^*$ in one line:

$$\begin{aligned}
c_{-r}&=\sum_{n-m=-r}Q_{mn}=\sum_{m-n=r}Q_{nm}^*\\
&=\left(\sum_{n'-m'=r}Q_{m'n'}\right)^*=c_r^*.
\end{aligned}$$

**Step 3 — Conjugate-reciprocal mirror-root proof and polar geometry**. For any nonzero $z_0$, evaluating $f$ at $1/z_0^*$, taking the complex conjugate, and applying $c_r^*=c_{-r}$ with $q=-r$ gives

$$\begin{aligned}
&\bigl(f(1/z_0^*)\bigr)^*\\
&\qquad=\left(\sum_{r=-(M-1)}^{M-1}c_r(z_0^*)^{-r}\right)^*\\
&\qquad=\sum_{r=-(M-1)}^{M-1}c_r^*z_0^{-r}\\
&\qquad=\sum_{r=-(M-1)}^{M-1}c_{-r}z_0^{-r}\\
&\qquad=\sum_{q=-(M-1)}^{M-1}c_qz_0^q=f(z_0).
\end{aligned}$$

Hence $f(z_0)=0\iff f(1/z_0^*)=0$: off-circle roots always appear in conjugate-reciprocal pairs. In polar form, $z_0=\rho e^{\mathrm{j}\phi}$ pairs with $1/z_0^*=\rho^{-1}e^{\mathrm{j}\phi}$—sharing the **exact same phase angle $\phi$** at **reciprocal radii** ($(\rho,\phi)\leftrightarrow(\rho^{-1},\phi)$), straddling the unit circle along the same radial ray.

**Step 4 — Why noiseless true sources are double roots on $|z|=1$**. Along the unit circle $z=e^{\mathrm{j}\psi}$, $f(e^{\mathrm{j}\psi})=\|\mathbf E_n^H\vec a(e^{\mathrm{j}\psi})\|_2^2\ge 0$ is a smooth nonnegative real function. At any noiseless true source $z_0=e^{\mathrm{j}\psi_k}$ it touches its global minimum $0$, so both the function value and its tangential derivative vanish simultaneously:

$$\begin{aligned}
f(z_0)&=0,\\
\left.\frac{\mathrm{d}}{\mathrm{d}\psi}f(e^{\mathrm{j}\psi})\right|_{\psi_k}
&=\mathrm{j}z_0f'(z_0)=0\\
&\Longrightarrow\;f'(z_0)=0.
\end{aligned}$$

Every noiseless true source is therefore a **double root** on $|z|=1$; under finite-snapshot noise, that double root splits along the same radial ray into a tight mirror pair $(\rho e^{\mathrm{j}\phi},\rho^{-1}e^{\mathrm{j}\phi})$.

**Step 5 — Angle recovery and 3-mic sanity check**. Retain the inside root from each conjugate-reciprocal pair and select the $K$ pairs closest to the unit circle. In the noiseless case, a double root on the circle represents one direction.

For $d<\lambda/2$, the principal phase $\arg z_k\in(-\pi,\pi]$ uniquely determines the azimuth on $[-90^\circ,90^\circ]$. At $d=\lambda/2$, both endfire directions give $z=-1$; the half-open interval $(-90^\circ,90^\circ]$ represents them by the same endpoint $+90^\circ$:

$$\hat\theta_k=\arcsin\!\left(\frac{\lambda}{2\pi d}\arg z_k\right).$$

Checking Worked Example 4-4's $M=3$ half-wavelength ULA with a $0^\circ$ source (full details in [E04-19](#e04-19)): $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$ gives $c_0=2,c_{\pm 1}=-2/3,c_{\pm 2}=-1/3$, factoring cleanly into $p(z)=-\frac{1}{3}(z-1)^2(z^2+4z+1)$. Its four roots separate cleanly into the unit-circle double root $z_{1,2}=1$ ($\arg z_1=0\Rightarrow\hat\theta=0^\circ$) and the spurious reciprocal real pair $z_{3,4}=-2\pm\sqrt 3$ ($\approx -0.268$ and $-3.732$), far off the unit circle.

> **Wideband incoherent combination (NormMUSIC and denominator aggregation)**: Because speech spans many bins, the simplest incoherent wideband extension normalizes each bin's pseudospectrum by its own peak before averaging (`NormMUSIC`), though normalizing flat pure-noise bins still injects a full-height floor. A more robust alternative aggregates noise-projection denominators directly across frequency, $P_{\mathrm{incoh}}(\theta)=\big[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2\big]^{-1}$, avoiding boosting noisy bins; both benefit from high-SNR bin selection.

**Reading jump cue**: If you are following the "Essential on first pass" route from the top of Section 4.6, you can jump directly to [§4.6.5 Source Count Estimation (AIC and MDL)](#sec-4-6-5) now to finish the source-count prerequisite $K$, and return to the advanced subspace methods in §§4.6.2–4.6.4 on demand.

<a name="sec-4-6-2"></a>

#### 4.6.2 Rotational Invariance Subspace Methods (LS/TLS-ESPRIT and UCA-ESPRIT) [★★ Advanced]

When an array possesses **shift-invariant subarrays** (such as the first $P$ elements and last $P$ elements of a ULA displaced by $\Delta d$), ESPRIT ([Roy and Kailath, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.32276)) bypasses grid search and recovers all DOAs in closed form from the eigenvalues of a $K\times K$ matrix.

Why does an algorithm built on linear **translation** carry **rotational** invariance in its name? Because shifting a subarray by $\Delta d$ in physical space multiplies the $k$-th steering vector by unit-modulus phase shift $\zeta_k=e^{+\mathrm{j}\psi_k}$ ($\psi_k=2\pi\Delta d\sin\theta_k/\lambda$), which **rotates** the vector counterclockwise by $\psi_k$ radians in the complex plane—**translation in space is rotation in the complex plane**. Even after eigendecomposition mixes the $K$ steering vectors via an unknown invertible matrix $\mathbf T$, those complex rotations survive intact as the eigenvalues of the $K\times K$ operator linking the two subarray blocks.

Check a minimal 3-mic single-source toy example first: on a half-wavelength ULA at $30^\circ$, $\vec a=[1,\mathrm{j},-1]^\top$. The first two rows $\vec e_1=[1,\mathrm{j}]^\top$ and last two rows $\vec e_2=[\mathrm{j},-1]^\top$ obey $\vec e_2=\mathrm{j}\,\vec e_1$, so $\Psi=\zeta_1=\mathrm{j}$ has argument $+\pi/2$, inverting via $\arcsin((\pi/2)/\pi)=30^\circ$ with no grid search.

Now derive the general $K$-source form. One unified signal subspace $\mathbf E_s\in\mathbb C^{M\times K}$ must be extracted from the **single full-array covariance $\hat{\mathbf R}_{xx}$**, then sliced into two blocks via selection matrices $\mathbf J_1,\mathbf J_2\in\mathbb R^{P\times M}$—never eigendecompose the two subarrays separately, or they acquire distinct change-of-basis matrices $\mathbf T_1\ne\mathbf T_2$, turning the operator into $\mathbf T_1^{-1}\mathbf D\mathbf T_2$ and breaking similarity to $\mathbf D$ (counterexample in [E04-13](#e04-13)).

Under full-rank white-noise assumptions, the $K$ orthonormal columns of $\mathbf E_s$ and the $K$ steering columns of $\mathbf A$ **form two bases of the exact same $K$-dimensional signal subspace**. Hence a unique invertible change-of-basis matrix $\mathbf T\in\mathbb C^{K\times K}$ satisfies $\mathbf E_s=\mathbf A\mathbf T$, while shift invariance gives $\mathbf A_2=\mathbf A_1\mathbf D$ with $\mathbf D=\operatorname{diag}(\zeta_1,\ldots,\zeta_K)$.

Provided the subarray manifold itself has full column rank $\operatorname{rank}(\mathbf A_1)=K$ (full rank of $\mathbf A$ alone is insufficient), we can write $\mathbf A_1=\mathbf E_{s1}\mathbf T^{-1}$ and substitute into $\mathbf E_{s2}=\mathbf A_1\mathbf D\mathbf T$ to eliminate $\mathbf A_1$, yielding the rotational-invariance equation and angle inversion:

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$\begin{aligned}
u_k&=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).
\end{aligned}\tag{4-21}$$

Why does the unknown basis matrix $\mathbf T$ leave all eigenvalues unchanged? Let $\vec e_k\in\mathbb R^K$ be the $k$-th standard unit basis vector (so $\mathbf D\vec e_k=\zeta_k\vec e_k$) and left-multiply the nonzero vector $\mathbf T^{-1}\vec e_k$ by $\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T$:

$$\begin{aligned}
\boldsymbol\Psi(\mathbf T^{-1}\vec e_k)
&=(\mathbf T^{-1}\mathbf D\mathbf T)(\mathbf T^{-1}\vec e_k)\\
&=\mathbf T^{-1}(\mathbf D\vec e_k)\\
&=\mathbf T^{-1}(\zeta_k\vec e_k)
=\zeta_k(\mathbf T^{-1}\vec e_k).
\end{aligned}$$

Thus $\boldsymbol\Psi$ and $\mathbf D$ share the exact same $K$ complex eigenvalues $\zeta_1,\ldots,\zeta_K$. A concrete $4$-mic check makes both basis invariance and spacing aliasing vivid: with dual sources at $\mp 30^\circ$ ($\mathbf D=\operatorname{diag}(-\mathrm{j},+\mathrm{j})$) mixed by non-orthogonal $\mathbf T=\begin{bmatrix}1&1\\0&1\end{bmatrix}$, the shift operator $\boldsymbol\Psi=\begin{bmatrix}-\mathrm{j}&-2\mathrm{j}\\0&+\mathrm{j}\end{bmatrix}$ is non-unitary yet keeps exact eigenvalues $\mp\mathrm{j}$ and recovers $\mp 30^\circ$. Widening spacing to $d=\lambda$, however, silently folds a $40^\circ$ source onto $-20.93^\circ$ with healthy matrix conditioning—geometric aliasing must be prevented at array design time (worked details in [E04-13](#e04-13)).

Using the principal branch $\arg\hat\zeta_k\in(-\pi,\pi]$ distinguishes both endfire directions on the closed angular interval when $\Delta d<\lambda/2$; at $\Delta d=\lambda/2$ the two endpoints share phase $\pi$; avoid taking $|\arg\hat\zeta_k|$, which collapses left and right angles, and negate the right-hand side of Eq. (4-21) if the two subarrays are swapped.

![Figure 141 root-MUSIC unit-circle rooting and ESPRIT dual-subarray shift invariance](../figures_en/fig141_root_music_esprit_geometry.png)

Figure 141 places both grid-free subspace geometries side by side. The left panel shows root-MUSIC on the complex Z-plane: true sources appear as conjugate-reciprocal root pairs hugging $|z|=1$ whose phase angles invert directly to azimuths, while spurious noise roots sit well away from the circle. The right panel illustrates ESPRIT partitioning a ULA into two overlapping subarrays shifted by $\Delta d$; their signal-subspace blocks differ only by the directional phase-rotation matrix $\mathbf D$, allowing closed-form angle recovery from the eigenvalues of a $K\times K$ matrix.

**Least-Squares (LS) vs. Total Least-Squares (TLS) ESPRIT**. Under finite noisy snapshots, both $\mathbf E_{s1}$ and $\mathbf E_{s2}$ are perturbed. LS-ESPRIT attributes all error to $\mathbf E_{s2}$ and minimizes $\|\mathbf E_{s2}-\mathbf E_{s1}\boldsymbol\Psi\|_F^2$, giving $\mathbf E_{s1}^{+}\mathbf E_{s2}$.

**TLS-ESPRIT** handles perturbations symmetrically in both subarrays. Rewriting noiseless $\mathbf E_{s2}=\mathbf E_{s1}\boldsymbol\Psi$ as $[\mathbf E_{s1},\,\mathbf E_{s2}]\begin{bmatrix}\boldsymbol\Psi\\-\mathbf I_K\end{bmatrix}=\mathbf 0$ shows that the horizontally stacked matrix $\mathbf E=[\mathbf E_{s1},\,\mathbf E_{s2}]\in\mathbb C^{P\times 2K}$ has exact rank $K$.

Taking the SVD $[\mathbf E_{s1},\,\mathbf E_{s2}]=\mathbf U\boldsymbol\Sigma\mathbf V^H$ (equivalently eigendecomposing $2K\times 2K$ matrix $\mathbf E^H\mathbf E$), the Eckart–Young–Mirsky theorem ([Appendix C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1)) guarantees that keeping the top $K$ singular triplets gives the minimum Frobenius-norm rank-$K$ approximation $[\hat{\mathbf E}_{s1},\,\hat{\mathbf E}_{s2}]$.

Its exact $K$-dimensional right nullspace is spanned by the trailing $K$ columns of the $2K\times 2K$ matrix $\mathbf V=\begin{bmatrix}\mathbf V_{11}&\mathbf V_{12}\\\mathbf V_{21}&\mathbf V_{22}\end{bmatrix}\in\mathbb C^{2K\times 2K}$ (four $K\times K$ blocks), giving $\hat{\mathbf E}_{s1}\mathbf V_{12}+\hat{\mathbf E}_{s2}\mathbf V_{22}=\mathbf 0$. Moving the first term right gives $\hat{\mathbf E}_{s2}\mathbf V_{22}=-\hat{\mathbf E}_{s1}\mathbf V_{12}$; multiplying on the right by $\mathbf V_{22}^{-1}$ when invertible yields $\hat{\mathbf E}_{s2}=\hat{\mathbf E}_{s1}(-\mathbf V_{12}\mathbf V_{22}^{-1})$, matching Eq. (4-20):

$$\begin{aligned}
\widehat{\boldsymbol\Psi}_{\mathrm{LS}}&=\mathbf E_{s1}^{+}\mathbf E_{s2},\\
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}&=-\mathbf V_{12}\mathbf V_{22}^{-1}.
\end{aligned}\tag{4-22}$$

Watch the `np.linalg.svd` return trap in Python: `_, _, Vh = np.linalg.svd(E)` returns the conjugate transpose $\mathbf V^H$ rather than $\mathbf V$, so first compute `V = Vh.conj().T` before slicing `V12 = V[:K, K:]` and `V22 = V[K:, K:]` to solve `-np.linalg.solve(V22.T, V12.T).T`.

When slicing overlapping subarrays in code (e.g., `E_s[:-1]` and `E_s[1:]`), copy the slices before applying any in-place row weighting so shared memory buffers do not alter the companion subarray. ESPRIT fails if the two subarrays are eigendecomposed separately, if $\operatorname{rank}(\mathbf A_1)<K$, if coherent multipath is not decorrelated, or if $\Delta d>\lambda/2$ causes phase wrapping.

**Uniform Circular Array Phase-Mode ESPRIT (UCA-ESPRIT)**. Consider an open $M$-element UCA of radius $r$ with sensor polar angles $\gamma_m=2\pi m/M$, horizontal mathematical azimuth $\varphi=\pi/2-\theta$ (polar $\varphi$ runs counterclockwise from $+x$, complementary to book azimuth $\theta$ clockwise from $+y$; see [Figure 138](03_array-geometry.md#sec-3-1-1)), and wavenumber $\kappa=2\pi f/c$. Its element-domain steering entries $a_m(\varphi)=e^{+\mathrm{j}\kappa r\cos(\varphi-\gamma_m)}$ lack linear translational invariance.

The key idea is to take a discrete Fourier transform around the circle into **phase-mode beamspace**, then divide out the frequency-dependent cylindrical Bessel radial gain so azimuth $\varphi$ becomes a uniform Vandermonde phase progression $e^{-\mathrm{j}n\varphi}$ across mode order $n$. For first-order modes $n\in\{-1,0,+1\}$, the equalized steering vector is approximately $[e^{+\mathrm{j}\varphi},1,e^{-\mathrm{j}\varphi}]^\top$, whose adjacent rows differ by the exact scalar shift $e^{-\mathrm{j}\varphi}$—identical to a 3-element ULA.

Starting from the Jacobi–Anger expansion $a_m(\varphi)=\sum_{\ell=-\infty}^{\infty}\mathrm{j}^\ell J_\ell(\kappa r)e^{\mathrm{j}\ell(\gamma_m-\varphi)}$ (using temporary $0$-based sensor indexing $m=0,1,\ldots,M-1$ per Convention N1 to match the circular DFT) and applying discrete circular-harmonic transform rows $f_{n,m}=\frac{1}{M}e^{-\mathrm{j}n\gamma_m}$:

$$\begin{aligned}
b_n(\varphi)
&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)\\
&=\sum_{\ell=-\infty}^{\infty}\mathrm{j}^\ell J_\ell(\kappa r)e^{-\mathrm{j}\ell\varphi}\\
&\quad\times\left(\frac{1}{M}\sum_{m=0}^{M-1}e^{\mathrm{j}(\ell-n)\frac{2\pi m}{M}}\right).
\end{aligned}$$

By discrete root-of-unity orthogonality, the inner sum equals $1$ when $\ell=n+qM$ ($q\in\mathbb Z$) and $0$ otherwise. Separating the $q=0$ principal mode from $q\ne 0$ circular wrap-around aliases and dividing by radial weight $w_n=1/[\mathrm{j}^n J_n(\kappa r)]$ away from Bessel zeros $J_n(\kappa r)=0$ ($\mathbf B_{\mathrm{pm}}=\mathbf W_r\mathbf F_h$) yields

$$\begin{aligned}
b_n(\varphi)
&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)\\
&=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\epsilon_n(\varphi),\\
\epsilon_n(\varphi)
&=\sum_{q\ne 0}\mathrm{j}^{n+qM}J_{n+qM}(\kappa r)e^{-\mathrm{j}(n+qM)\varphi},\\
\tilde{\vec a}(\varphi)
&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)\\
&\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)
&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

Because $|J_\ell(\kappa r)|$ decays rapidly once $|\ell|>\kappa r$ (see [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)), truncating to $|n|\le N_m$ under $M>2\kappa r+2$ suppresses leading circular aliasing $|J_{n\pm M}(\kappa r)|$ to negligible levels.

Notice that radial equalization $\mathbf B_{\mathrm{pm}}$ is non-unitary: sensor white noise $\sigma^2\mathbf I$ transforms into mode noise covariance $\sigma^2\mathbf W_{\mathrm n}$ ($\mathbf W_{\mathrm n}=\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$), which equals diagonal $\sigma^2\operatorname{diag}(|w_n|^2)/M$ for equally spaced sensors and distinct modes.

Implement mode-domain whitening and angle recovery in three steps: (1) form $\mathbf R_{\mathrm w}=\mathbf W_{\mathrm n}^{-1/2}(\mathbf B_{\mathrm{pm}}\hat{\mathbf R}_{xx}\mathbf B_{\mathrm{pm}}^H)\mathbf W_{\mathrm n}^{-1/2}$ and extract its top $K$ eigenvectors $\mathbf E_{s,\mathrm w}$; (2) undo whitening via $\mathbf E_s=\mathbf W_{\mathrm n}^{1/2}\mathbf E_{s,\mathrm w}$; (3) slice the first $2N_m$ and last $2N_m$ rows of $\mathbf E_s$ to get eigenvalues $\hat\zeta_k\approx e^{-\mathrm{j}\varphi_k}$—note the minus sign in line 4 of Eq. (4-23), so $\hat\varphi_k=-\arg\hat\zeta_k$ and book azimuth is $\hat\theta_k=\pi/2-\hat\varphi_k$ wrapped to $(-\pi,\pi]$ (replace $\mathbf W_{\mathrm n}$ by $\mathbf B_{\mathrm{pm}}\mathbf R_{nn}\mathbf B_{\mathrm{pm}}^H$ for colored noise). Even in a noiseless ideal case, a finite-element circular array retains residual circular aliasing error.

Note that this derivation presents horizontal 1D radially equalized phase-mode ESPRIT; for 2D localization with unknown elevation, [Mathews and Zoltowski (*IEEE TSP*, 1994)](https://doi.org/10.1109/78.317861) exploit cylindrical Bessel recurrence identities in real beamspace to bypass inverting elevation-dependent $J_n(\kappa r\sin\vartheta)$. The hard boundary of open circular arrays is the set of singular zeros $J_n(\kappa r)=0$, which commercial smart speakers routinely eliminate using rigid cylindrical or spherical baffles (numerical verification and $M=8$ vs. $M=4$ aliasing contrast in [E04-22](#e04-22)).

<a name="sec-4-6-3"></a>

#### 4.6.3 Wideband Coherent Subspace Focusing (CSSM / RSS / WAVES / TOPS) [★★ Advanced]

Think of each frequency bin as a protractor with a different angular scale: the same arrival angle spans coarse phase ticks at low frequencies and dense ticks at high frequencies, so averaging raw covariances across bins blurs peaks just like combining centimeter and inch ruler readings directly. Wideband focusing applies a transformation matrix to rotate every bin's ruler into the common coordinate frame of reference frequency $f_0$ before pooling statistics, simultaneously increasing effective snapshots and averaging out coherent reflection cross-terms across frequency.

Speech spans several kilohertz, so a single arrival angle corresponds to different steering vectors at different bins $f_j$. The **Coherent Signal-Subspace Method (CSSM)** by [Wang and Kaveh (*IEEE TASSP*, 1985)](https://doi.org/10.1109/TASSP.1985.1164667) picks a reference frequency $f_0$ and applies $M\times M$ focusing matrices $\mathbf T_j$ to align manifolds ($\mathbf T_j\mathbf A_j\approx\mathbf A_0$) before averaging covariances across frequency. Writing $\widetilde{\mathbf A}_j=\mathbf T_j\mathbf A_j$, the equal-weight focused total and noise covariances across $J$ bins are

$$\begin{aligned}
\mathbf R_{xx,s,f}&=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H,\\
\mathbf R_{nn,f}&=\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H,\\
\mathbf R_{xx,f}&=\mathbf R_{xx,s,f}+\mathbf R_{nn,f}.
\end{aligned}\tag{4-24}$$

Equation (4-24) displays the theoretical signal–noise split; in actual code, given per-bin sample covariances $\hat{\mathbf R}_{xx}(f_j)$, one computes the focused covariance directly via

$$\hat{\mathbf R}_{xx,f}=\frac{1}{J}\sum_{j=1}^J \mathbf T_j\hat{\mathbf R}_{xx}(f_j)\mathbf T_j^H.$$

**Why should focusing matrices be unitary (RSS orthogonal Procrustes construction)?** Look at the second line of Eq. (4-24): whenever $\mathbf T_j$ is non-unitary ($\mathbf T_j\mathbf T_j^H\ne\mathbf I_M$), isotropic white noise is distorted into colored noise and can even grow a pure-noise eigenvalue larger than the true signal eigenvalue. Figure 48 visualizes this effect directly (full $2$-mic, $2$-frequency exact calculation and whitening matrix $\mathbf W$ in [E04-17](#e04-17)):

![Figure 48 Signal and noise eigenvalues after non-unitary focusing](../figures_en/fig48_focus_noise.png)

Figure 48 illustrates equal-weight two-frequency focusing on two microphones with $\mathbf T_1=\mathbf I_2$ and non-unitary $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$: both preserve the broadside target steering vector $\vec a=[1,1]^\top$ identically, yet turn the focused total and noise covariances into $\mathbf R_{xx,f}=\begin{bmatrix}4&-1\\-1&4\end{bmatrix}$ and $\mathbf R_{nn,f}=\begin{bmatrix}3&-2\\-2&3\end{bmatrix}$. Comparing the left and right panels:

- **Figure 48(a) — Unwhitened non-unitary focusing**: preserves the target steering axis $\vec a/\sqrt 2$ exactly (noise power $1$, total signal-plus-noise power $3$), yet amplifies noise along the orthogonal pure-noise axis $\vec q/\sqrt 2$ to $5$ (higher than the target axis's $3$), tricking plain eigendecomposition into selecting the pure-noise axis as the dominant signal direction;
- **Figure 48(b) — Jointly whitened correction**: whitening by the focused noise covariance $\mathbf R_{nn,f}$ flattens both noise floors back to $1$, restoring the target axis as the highest bar ($3$) against $1$ on the orthogonal axis and recovering the true principal eigenvector.

To prevent noise coloring at the source, **Rotational Signal-Subspace (RSS) focusing** by [Hung and Kaveh (*IEEE TASSP*, 1988)](https://doi.org/10.1109/29.1655) enforces the unitary constraint $\mathbf T_j\mathbf T_j^H=\mathbf I_M$. Choose $P_{\mathrm{foc}}\ge K$ coarse initial focusing angles to form $\mathbf A_j,\mathbf A_0\in\mathbb C^{M\times P_{\mathrm{foc}}}$. Expanding $\|\mathbf A_0-\mathbf T_j\mathbf A_j\|_F^2=\operatorname{tr}\!\big((\mathbf A_0-\mathbf T_j\mathbf A_j)^H(\mathbf A_0-\mathbf T_j\mathbf A_j)\big)$, unitarity $\mathbf T_j^H\mathbf T_j=\mathbf I_M$ eliminates $\mathbf T_j$ from the quadratic term via $\|\mathbf T_j\mathbf A_j\|_F^2=\operatorname{tr}(\mathbf A_j^H\mathbf T_j^H\mathbf T_j\mathbf A_j)=\|\mathbf A_j\|_F^2$:

$$\begin{aligned}
\|\mathbf A_0-\mathbf T_j\mathbf A_j\|_F^2
&=\|\mathbf A_0\|_F^2+\|\mathbf A_j\|_F^2\\
&\quad-2\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H),
\end{aligned}$$

so minimization is equivalent to maximizing $\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H)$. Substituting the SVD $\mathbf A(f_j)\mathbf A^H(f_0)=\mathbf U\boldsymbol\Sigma\mathbf V^H$ and setting $\mathbf Z=\mathbf V^H\mathbf T_j\mathbf U$: as a product of unitary matrices, $\mathbf Z$ is unitary with unit-norm columns, so $\operatorname{Re}(Z_{ii})\le|Z_{ii}|\le\sqrt{\sum_m|Z_{mi}|^2}=1$. Cyclic trace invariance then gives

$$\begin{aligned}
\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf U\boldsymbol\Sigma\mathbf V^H)
&=\operatorname{Re}\operatorname{tr}\!\big((\mathbf V^H\mathbf T_j\mathbf U)\boldsymbol\Sigma\big)\\
&=\sum_{i=1}^{M}\sigma_i\operatorname{Re}(Z_{ii})
\le\sum_{i=1}^{M}\sigma_i.
\end{aligned}$$

Equality holds at $\mathbf Z=\mathbf V^H\mathbf T_j\mathbf U=\mathbf I_M$; multiplying on the left by $\mathbf V$ and on the right by $\mathbf U^H$ yields the optimal unitary focusing matrix $\mathbf T_j=\mathbf V\mathbf U^H$ (note the factor order $\mathbf V\mathbf U^H$, not $\mathbf U\mathbf V^H$). Checking $\mathbf T_j\mathbf T_j^H=\mathbf V\mathbf U^H\mathbf U\mathbf V^H=\mathbf I_M$ confirms that white noise remains unchanged.

After wideband focusing, **averaging across frequencies can weaken coherence** between paths. A direct path and one coherent reflection give rank $1$ at each frequency, but a fixed delay $\Delta\tau$ makes their relative phase $e^{-\mathrm{j}2\pi f_j\Delta\tau}$ vary across frequencies. If their steering vectors are linearly independent and the complex path ratio differs across the chosen bins, averaging after alignment can restore rank $2$. Exact cancellation of the coherence cross terms also depends on phases and averaging weights. Figure 49 illustrates a case with exact cancellation ([E04-18](#e04-18)).

![Figure 49 Two-frequency steering and unitary focusing for coherent sources](../figures_en/fig49_coherent_frequency_rank.png)

Observe the rank restoration from $1$ to $2$ across Figure 49:

- **Figure 49(a) — Unfocused baselines**: single-frequency $1\ \mathrm{kHz}$ (blue bars), single-frequency $3\ \mathrm{kHz}$ (orange bars), and unfocused cross-frequency averaging (green bars) all possess only a single nonzero eigenvalue of $8$, locking rank at $1$;
- **Figure 49(b) — After unitary permutation focusing**: aligning the $3\ \mathrm{kHz}$ manifold onto $1\ \mathrm{kHz}$ via the known unitary permutation before averaging restores two equal nonzero eigenvalues $4,4$ plus two zero eigenvalues, reconstructing both the 2D signal subspace and 2D noise subspace.

If the complex path ratio is the same at every chosen bin, the averaged signal covariance stays rank $1$. For example, between $1$ and $3\ \mathrm{kHz}$ a delay of $0.5\ \mathrm{ms}$ turns the relative phase by exactly one cycle. With a fixed amplitude ratio, this leaves the same complex ratio at both bins. Try other frequencies or, where the array geometry permits, consider spatial smoothing.

Two classic evolutions extend wideband subspace aggregation further:

- **WAVES (Weighted Average of Signal Subspaces)**: by [Di Claudio and Parisi (*IEEE TSP*, 2001)](https://doi.org/10.1109/78.950774), stacks SNR-weighted focused signal subspaces from every bin and computes a unified SVD, curbing degradation from low-SNR bins.
- **TOPS (Test of Orthogonality of Projected Subspaces)**: by [Yoon, Kaplan, and McClellan (*IEEE TSP*, 2006)](https://doi.org/10.1109/TSP.2006.872581), eliminates initial coarse focusing angles altogether. Its intuition is to shift the reference bin's signal subspace to other frequencies using the candidate angle $\theta$ and test whether it becomes orthogonal to all noise subspaces simultaneously.

    Check a single source ($K=1$) first: the reference signal subspace has one column $\vec e_s(f_0)=\vec a(f_0,\theta_1)/\sqrt M$. Under $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}$, shifting by $\Delta f_j=f_j-f_0$ obeys $a_m(f_j,\theta)=e^{-\mathrm{j}2\pi\Delta f_j\tau_{m1}(\theta)}a_m(f_0,\theta)$.

    Form the diagonal frequency-shift matrix:

    $$\begin{aligned}
    \boldsymbol\Phi(\Delta f_j,\theta)
    &=\operatorname{diag}\!\Bigl(e^{-\mathrm{j}2\pi\Delta f_j\tau_{11}(\theta)},\\
    &\qquad\ldots,\,e^{-\mathrm{j}2\pi\Delta f_j\tau_{M1}(\theta)}\Bigr).
    \end{aligned}$$

    At the true angle $\theta=\theta_1$, the shifted vector $\boldsymbol\Phi(\Delta f_j,\theta)\vec e_s(f_0)$ equals $\vec a(f_j,\theta_1)/\sqrt M$ and is orthogonal to every $\mathbf E_n(f_j)$.

    For general $K\ge 1$, project the reference signal subspace $\mathbf E_s(f_0)\in\mathbb C^{M\times K}$ via $\mathbf U_j(\theta)=\boldsymbol\Phi(\Delta f_j,\theta)\mathbf E_s(f_0)$ and horizontally concatenate the $K\times(J-1)(M-K)$ orthogonality test matrix $\mathbf D(\theta)$ against each bin's noise subspace $\mathbf E_n(f_j)\in\mathbb C^{M\times(M-K)}$:

    $$\begin{aligned}
    \mathbf D(\theta)
    &=\Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\\
    &\qquad\ldots,\,\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
    P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
    \end{aligned}\tag{4-25}$$

    Why does $\sigma_{\min}(\mathbf D(\theta_k))$ vanish at any true source angle $\theta_k$? Because $\mathbf E_s(f_0)=\mathbf A(f_0)\mathbf T$ guarantees a frequency-independent nonzero vector $\vec v_k=\mathbf T^{-1}\vec e_k\in\mathbb C^K$ satisfying $\mathbf E_s(f_0)\vec v_k=\vec a(f_0,\theta_k)$.

    Left-multiplying by $\boldsymbol\Phi(\Delta f_j,\theta_k)$ yields $\mathbf U_j(\theta_k)\vec v_k=\vec a(f_j,\theta_k)$ across all $j=1,\ldots,J-1$, so $\vec v_k^H\mathbf U_j^H(\theta_k)\mathbf E_n(f_j)=\vec 0^\top$ for every block simultaneously, making $\vec v_k^H\mathbf D(\theta_k)=\vec 0^\top$ and dropping the row rank of $\mathbf D(\theta_k)$ so $\sigma_{\min}(\mathbf D(\theta_k))\to 0$. Inverting $\sigma_{\min}$ in Eq. (4-25) thus creates sharp peaks at true sources, just like MUSIC.

    The size condition $(J-1)(M-K)\ge K$ allows $\mathbf D(\theta)$ to have full row rank. Check separately for rank loss at other angles.

    For example, choose $M=2$, $K=1$, $f_0=1\ \mathrm{kHz}$, $f_1=3\ \mathrm{kHz}$, $d=0.1715\ \mathrm m$, and $c=343\ \mathrm{m/s}$. The phase shifts for the true angle $-30^\circ$ and candidate $+30^\circ$ differ by $2\pi$, so they give the same $\boldsymbol\Phi$ and both make the $1\times1$ matrix $\mathbf D(\theta)$ zero.

    An implementation can concatenate the blocks in Eq. (4-25) or stack their conjugate transposes vertically. Frequency selection and array geometry affect ambiguity, and performance also depends on the source count and per-bin SNR. The paper adds a projection in Eqs. (37)–(38) to mitigate estimated-subspace errors. That projection requires sensor spacing below half the wavelength at the highest processed frequency.

<a name="sec-4-6-4"></a>

#### 4.6.4 Direct-Path Screening Under Strong Reverberation (DPD / DP-RTF / CDR) [★★ Advanced]

Rather than restoring collapsed rank, another effective reverberation strategy leverages speech time–frequency sparsity to **screen for clean bins dominated by direct sound before localizing**. First clarify a common misconception: **single-frequency rank $1$ or unit dual-mic coherence does not prove direct-path dominance.**

When direct sound $\vec a$ and a single strong reflection $\beta\vec b$ share a common source $S$, their single-bin composite vector $(\vec a+\beta\vec b)S$ still produces a strict rank-$1$ outer product and unit coherence magnitude, yet its principal eigenvector points along the composite interference manifold rather than the true direct angle (worked counterexample in [E04-20](#e04-20)). Reliable direct-path screening therefore relies on cross-frequency, cross-frame, or diffuse-field coherence cues:

1. **Direct-Path Dominance (DPD) test**: [Nadiri and Rafaely (*IEEE/ACM TASLP*, 2014)](https://doi.org/10.1109/TASLP.2014.2337846) apply local "time-frame $\times$ adjacent-frequency" smoothing in the spherical-harmonics domain of a spherical array (where direction decouples from frequency) and check the ratio of the largest to second-largest singular value. A single dominant directional path remains approximately rank $1$ across neighboring frequencies (high ratio), while distinguishable overlapping paths lift the second singular value. Because a single strong reflection can also pass this test, a high ratio identifies a dominant-path candidate rather than independently proving physical direct-path identity. [Rafaely and Alhaiany (*Signal Processing* 143:42–47, 2018)](https://doi.org/10.1016/j.sigpro.2017.08.010) later proposed a fast directivity-based DPD alternative avoiding cross-frequency smoothing and SVDs.
2. **Direct-Path Relative Transfer Function (DP-RTF)**: introduced by [Li, Girin, Horaud, and Gannot (*IEEE/ACM TASLP*, 2016)](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf). Intuitively, a long room response at a fixed STFT bin is approximated by a short cross-frame **Convolutive Transfer Function (CTF)** whose leading tap carries the earliest direct sound while later taps carry reflections. For two taps ($Q=2$), the two channels obey $x_p=a_0s_p+a_1s_{p-1}$ and $y_p=b_0s_p+b_1s_{p-1}$.

    Invoking two-channel convolution commutativity $(a*y)_p=(b*x)_p$ cancels unknown source $s_p$ identically—substituting $x_p,y_p$ shows both $a_0y_p+a_1y_{p-1}$ and $b_0x_p+b_1x_{p-1}$ expand to $a_0b_0s_p+(a_0b_1+a_1b_0)s_{p-1}+a_1b_1s_{p-2}$. Dividing through by $a_0\ne 0$ and rearranging gives an observation-only linear regression (note plain transpose $\vec z_p^\top\vec g$, not conjugate transpose):

    $$\begin{aligned}
    \vec z_p&=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\\
    \vec g&=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\\
    y_p&=\vec z_p^\top\vec g.
    \end{aligned}\tag{4-26}$$

    Solving for the leading component $g_0=b_0/a_0$ isolates the direct-path ratio from delayed reflections. This requires the direct path and early reflections to separate across STFT frames plus sufficient persistent excitation for a full-column-rank design matrix (5-frame hand elimination and stationary-tone rank collapse counterexample in [E04-21](#e04-21)).

3. **Dual-mic direction-free Coherent-to-Diffuse Ratio weighting ($\mathrm{CDR}_{\mathrm{nodir}}$)**: introduced by [Schwarz and Kellermann (*IEEE/ACM TASLP* 23(6):1006–1018, 2015, Eq. (25))](https://doi.org/10.1109/TASLP.2015.2418571). The physical insight is concise: 3D isotropic diffuse reverberation has a known real spatial coherence $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$ (normalized $\sin(\pi x)/(\pi x)$) determined solely by spacing, whereas an unknown-direction direct plane wave has unit-modulus complex coherence $\Gamma_s=e^{\mathrm{j}\phi_s}$. Using $|\Gamma_s|^2=1$ removes unknown direction phase $\phi_s$ completely, solving the direct-to-diffuse energy ratio $\gamma$ blindly.

    Assume mutually uncorrelated coherent and diffuse components, with each component having the same power at both microphones. Sum their cross-spectra and autospectra, and let $\gamma$ be the coherent-to-diffuse power ratio at that frequency. The observed complex coherence is $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$, set $u=1/\gamma>0$, and solve for $\Gamma_s=\Gamma_x+u(\Gamma_x-\Gamma_n)$. Taking squared moduli with real $\Gamma_n$ expands to

    $$\begin{aligned}
    1&=|\Gamma_x|^2+2u\big(|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\}\big)\\
    &\quad+u^2|\Gamma_x-\Gamma_n|^2,
    \end{aligned}$$

    or quadratic $au^2+2bu+c_0=0$. When $\Gamma_x\ne\Gamma_n$ and $|\Gamma_x|<1$, we have $a>0$ and $c_0<0$. The roots have opposite signs, and the unique positive root is $u=(-b+\sqrt{b^2-ac_0})/a$. Multiplying top and bottom of $\gamma=1/u=a/(-b+\sqrt{b^2-ac_0})$ by $(b+\sqrt{b^2-ac_0})$ turns the denominator into $(b^2-ac_0)-b^2=-ac_0=a(1-|\Gamma_x|^2)$ and cancels $a>0$, yielding the closed form below. For finite CDR, the reliability weight is $w_{\mathrm{CDR}}=\hat\gamma/(\hat\gamma+1)$.

    $$\begin{aligned}
    a&=|\Gamma_x-\Gamma_n|^2,\\
    b&=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\\
    c_0&=|\Gamma_x|^2-1,\\
    \widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
    \end{aligned}\tag{4-27}$$

    Checking exact rationals at $\Gamma_n=1/2,\Gamma_s=\mathrm{j},\gamma=2$ gives $\Gamma_x=\frac{1}{6}+\frac{2}{3}\mathrm{j}$, from which Eq. (4-27) recovers exact $\widehat{\mathrm{CDR}}_{\mathrm{nodir}}=2$ and $w_{\mathrm{CDR}}=2/3$ (full derivation and checks in [E04-23](#e04-23)).

    Use the mixture model directly at the boundaries. With $|\Gamma_n|<1$, $\Gamma_x=\Gamma_n$ is purely diffuse, with CDR and weight both $0$. If $|\Gamma_x|=1$, the observation is purely coherent. CDR tends to infinity and the weight tends to $1$.

    At DC, the two microphones have zero propagation phase difference, so $\Gamma_s=\Gamma_n=1$ and all mixture ratios give the same observed coherence. At nearby frequencies the two coherences can be too close for a stable estimate. The tutorial's `cdr_nodir` rejects $|\Gamma_n|\ge 1-\epsilon$.

<a name="sec-4-6-5"></a>

#### 4.6.5 Source Count Estimation (AIC and MDL Information Criteria)

MUSIC, ESPRIT, and TOPS all presuppose knowledge of the independent source count $K<M$: underestimating $K$ pushes genuine signal eigenvectors into the noise subspace and ruins orthogonality; overestimating $K$ pulls noise eigenvectors into the signal subspace and breeds false peaks (and ESPRIT additionally requires $K\le P\le M-1$). The intuitive **eigen-gap** inspection scans descending sample eigenvalues $\hat\lambda_1\ge\cdots\ge\hat\lambda_M$ for the drop separating signal eigenvalues from the flat noise floor $\sigma^2$, yet low SNR or scarce snapshots scatter trailing noise eigenvalues randomly, making manual thresholds fragile.

To remove manual thresholding, [Wax and Kailath (*ICASSP*, 1984)](https://doi.org/10.1109/ICASSP.1984.1172389) and [*IEEE TASSP* 33(2):387–392, 1985](https://doi.org/10.1109/TASSP.1985.1164557) (note differing equation numbering between the two papers) derived closed-form Akaike Information Criterion (AIC) and Minimum Description Length (MDL) scores under i.i.d. zero-mean circularly symmetric complex Gaussian snapshots ($N\ge M$ ensuring strictly positive sample eigenvalues) and spatially white noise $\mathbf R_{nn}=\sigma^2\mathbf I$ ($\sigma^2>0$).

**Step 1 — Trailing arithmetic/geometric means and maximum-likelihood mismatch**. For candidate count $k\in\{0,1,\ldots,M-1\}$, treat the smallest $M-k$ eigenvalues as the white-noise tail and define their arithmetic mean $a_k$ and geometric mean $g_k$:

$$\begin{aligned}
a_k&=\frac{1}{M-k}\sum_{i=k+1}^{M}\hat\lambda_i,\\
g_k&=\left(\prod_{i=k+1}^{M}\hat\lambda_i\right)^{1/(M-k)}.
\end{aligned}\tag{4-28}$$

Why does dividing the tail's arithmetic mean $a_k$ by its geometric mean $g_k$ test whether the noise floor is flat? Spatially white noise puts equal power along every noise axis, so the true tail eigenvalues form a level plateau. By the AM–GM inequality, $a_k/g_k\ge 1$ always holds, and **$a_k/g_k=1$ (zero log-mismatch) if and only if every tail eigenvalue is identical**.

A quick mental check illustrates this: a flat tail $[1,1]$ gives $a/g=1/1=1$, whereas leaving a power-$9$ signal inside the tail as $[9,1]$ raises the arithmetic mean to $5$ against geometric mean $3$, pushing $a/g=5/3\approx 1.67$ ($\ln(5/3)\approx 0.51$). AIC and MDL sweep the cut point $k$ rightward until flattening the tail saves less mismatch than the added parameter penalty. We now derive that mismatch strictly via maximum likelihood.

Given $N$ i.i.d. circularly symmetric complex Gaussian snapshots $\vec x_1,\ldots,\vec x_N\sim\mathcal{CN}(\vec 0,\mathbf R_k)$ with sample covariance $\hat{\mathbf R}_{xx}=\frac{1}{N}\sum_{n=1}^N\vec x_n\vec x_n^H$, applying [Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1) and the cyclic trace trick $\vec x_n^H\mathbf R_k^{-1}\vec x_n=\operatorname{tr}(\mathbf R_k^{-1}\vec x_n\vec x_n^H)$ gives the joint negative log-likelihood:

$$\begin{aligned}
-\ln p(\vec x_1,\ldots,\vec x_N;\mathbf R_k)
&=NM\ln\pi+N\ln\det\mathbf R_k\\
&\quad+\sum_{n=1}^N\operatorname{tr}\!\big(\mathbf R_k^{-1}\vec x_n\vec x_n^H\big)\\
&=NM\ln\pi+N\Big[\ln\det\mathbf R_k
+\operatorname{tr}\!\big(\mathbf R_k^{-1}\hat{\mathbf R}_{xx}\big)\Big].
\end{aligned}$$

Write the candidate covariance in spectral form $\mathbf R_k=\mathbf U\boldsymbol\Lambda_k\mathbf U^H$ with descending eigenvalues $\lambda_1\ge\cdots\ge\lambda_k\ge\sigma^2=\cdots=\sigma^2$. Because $\ln\det\mathbf R_k$ is independent of $\mathbf U$, the rearrangement inequality (von Neumann's trace inequality) minimizes a sum of products by pairing large values with small ones—so minimizing $\operatorname{tr}(\mathbf R_k^{-1}\hat{\mathbf R}_{xx})$ aligns model eigenvectors with descending sample eigenvectors, pairing the largest reciprocal weights $1/\sigma^2$ with the smallest trailing eigenvalues $\hat\lambda_{k+1},\ldots,\hat\lambda_M$.

Once the eigenbasis is aligned, the first $k$ terms decouple into independent scalar functions $\ln\lambda_i+\hat\lambda_i/\lambda_i$; setting the derivative $1/\lambda_i-\hat\lambda_i/\lambda_i^2=0$ sets each free signal eigenvalue to its exact MLE $\lambda_i=\hat\lambda_i$ (automatically preserving $\hat\lambda_k\ge a_k$). Dropping the constant $NM\ln\pi$ leaves

$$\begin{aligned}
&N\!\Bigl[\sum_{i=1}^k(\ln\hat\lambda_i+1)+(M-k)\ln\sigma^2\\
&\qquad+\frac{1}{\sigma^2}\sum_{i=k+1}^M\hat\lambda_i\Bigr].
\end{aligned}$$

Differentiating with respect to $\sigma^2$ and setting $\frac{M-k}{\sigma^2}-\frac{1}{\sigma^4}\sum_{i=k+1}^M\hat\lambda_i=0$ yields the ML noise variance $\hat\sigma^2=a_k$. Substituting $\hat\sigma^2=a_k$ simplifies the trace to a constant:

$$\begin{aligned}
\operatorname{tr}(\mathbf R_k^{-1}\hat{\mathbf R}_{xx})
&=\sum_{i=1}^k\frac{\hat\lambda_i}{\hat\lambda_i}\\
&\quad+\sum_{i=k+1}^M\frac{\hat\lambda_i}{a_k}\\
&=k+(M-k)=M.
\end{aligned}$$

Noting from Eq. (4-28) that $\sum_{i=k+1}^M\ln\hat\lambda_i=(M-k)\ln g_k$ and subtracting the $k$-independent constant $N(M+\sum_{i=1}^M\ln\hat\lambda_i)$ reduces the negative log-likelihood mismatch exactly to

$$\begin{aligned}
F_k&=N\!\left[(M-k)\ln a_k-\sum_{i=k+1}^M\ln\hat\lambda_i\right]\\
&=N(M-k)(\ln a_k-\ln g_k)
=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right)\ge 0.
\end{aligned}$$

By the AM–GM inequality ([Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2)), $a_k\ge g_k>0$ always holds, vanishing if and only if all trailing eigenvalues are equal; at $k=M-1$ only one tail eigenvalue remains so $F_{M-1}\equiv 0$, causing pure ML to overfit without a complexity penalty.

**Step 2 — Exact accounting of the $\nu_k=k(2M-k)+1$ real free parameters**. The spectral model $\mathbf R_k=\sigma^2\mathbf I_M+\sum_{i=1}^k(\lambda_i-\sigma^2)\vec u_i\vec u_i^H$ has five real degree-of-freedom entries:

1. **Eigenvalues and noise floor ($k+1$)**: $k$ real signal eigenvalues plus $1$ common noise variance $\sigma^2$;
2. **Raw complex eigenvector entries ($2Mk$)**: $k$ columns of length $M$, each with real and imaginary parts;
3. **Unit-norm constraints ($-k$)**: each column satisfies $\|\vec u_i\|_2^2=1$, removing $1$ real DOF;
4. **Pairwise complex orthogonality ($-k(k-1)$)**: $\binom{k}{2}$ pairs satisfy $\vec u_i^H\vec u_m=0$, imposing $2$ real constraints (real and imaginary parts) per pair;
5. **Per-column global phase invariance ($-k$)**: outer products $(e^{\mathrm{j}\phi_i}\vec u_i)(e^{\mathrm{j}\phi_i}\vec u_i)^H=\vec u_i\vec u_i^H$ are invariant to $k$ arbitrary column phases.

Summing all five entries gives $\nu_k=(k+1)+2Mk-k-k(k-1)-k=k(2M-k)+1$. Checking the $k$-dependent count $k(2M-k)=k(8-k)$ for $M=4$ gives $0,7,12,15$ at $k=0,1,2,3$ (plus the shared $+1$ yielding $1,8,13,16$, where $k=3$ fills all $M^2=16$ real DOFs of an unconstrained $4\times 4$ Hermitian matrix).

Dropping constants shared across all candidates yields the complex-Gaussian AIC and MDL criteria (always using natural logarithms $\ln$; real-valued Gaussian models carry different coefficients and should not be mixed):

$$\begin{aligned}
F_k&=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right),\\
\mathrm{AIC}(k)&=2F_k+2k(2M-k),\\
\mathrm{MDL}(k)&=F_k+\frac{k(2M-k)}{2}\ln N,\\
\hat K&=\underset{0\le k<M}{\arg\min}\;\mathrm{Score}(k).
\end{aligned}\tag{4-29}$$

Rescaling MDL by $2$ onto AIC's twice-negative-log-likelihood scale ($2F_k+k(2M-k)\ln N$) reveals the exact distinction: whenever $N\ge 8$, $\ln N>2$, so MDL penalizes complexity more strongly and is **strongly consistent**—meaning its probability of selecting the exact true count $K$ approaches $100\%$ as $N\to\infty$, with neither misses nor overestimates. AIC penalizes more lightly, reducing missed detections on weak sources or short windows while retaining a nonzero asymptotic overestimation probability.

**Worked Example 4-5: Hand Verification of MDL and AIC Decision Divergence**

Set $M=4$ and $N=100$, and evaluate MDL on sample eigenvalues $[9,\,4,\,1.1,\,0.9]$. For $k=1$, the tail $[4,1.1,0.9]$ gives $a_1=2$, $g_1=3.96^{1/3}\approx 1.582092$, $F_1=300\ln(a_1/g_1)\approx 70.319752$, MDL penalty $\frac{1}{2}\times 7\ln 100\approx 16.118096$, and total $86.437847$. All four rows (computed unrounded and displayed to six decimal places) are:

| Candidate $k$ | Arithmetic Mean $a_k$ | Geometric Mean $g_k$ | Likelihood Fit $F_k$ | MDL Penalty | Total $\mathrm{MDL}(k)$ |
|---:|---:|---:|---:|---:|---:|
| $0$ | $3.750000$ | $2.443343$ | $171.355476$ | $0.000000$ | $171.355476$ |
| $1$ | $2.000000$ | $1.582092$ | $70.319752$ | $16.118096$ | $86.437847$ |
| $2$ | $1.000000$ | $0.994987$ | $1.005034$ | $27.631021$ | **$28.636055$** |
| $3$ | $0.900000$ | $0.900000$ | $0.000000$ | $34.538776$ | $34.538776$ |

Stepping $k=1\to 2$ drops mismatch by $69.31$, easily beating the $11.51$ penalty increase; stepping $k=2\to 3$ saves only $1.01$ against a $6.91$ penalty increase, locking $\hat K_{\mathrm{MDL}}=2$. Keeping the same eigenvalues while changing only the parameter to $N=4$ yields scores $6.854219,7.664820,8.357968,10.397208$ and selects $0$.

Now nudge the trailing pair slightly apart to $[9,\,4,\,1.2,\,0.8]$ ($N=100$) and compare AIC versus MDL from Eq. (4-29):

| Candidate $k$ | Shared Mismatch $F_k$ | AIC Penalty | Total $\mathrm{AIC}(k)$ | MDL Penalty | Total $\mathrm{MDL}(k)$ |
|---:|---:|---:|---:|---:|---:|
| $0$ | $174.432642$ | $0$ | $348.865283$ | $0.000000$ | $174.432642$ |
| $1$ | $73.396918$ | $14$ | $160.793835$ | $16.118096$ | $89.515013$ |
| $2$ | $4.082199$ | $24$ | $32.164399$ | $27.631021$ | **$31.713221$** |
| $3$ | $0.000000$ | $30$ | **$30.000000$** | $34.538776$ | $34.538776$ |

From $k=2$ to $k=3$, AIC's fit drop $2F_2\approx 8.16$ exceeds its penalty jump of $6$, choosing $\hat K_{\mathrm{AIC}}=3$, whereas MDL's fit drop of $4.08$ falls short of its $6.91$ penalty jump, holding at $\hat K_{\mathrm{MDL}}=2$. Because the two criteria differ by a factor of $2$, avoid comparing raw AIC $30.0$ directly against MDL $31.71$.

Spatially colored noise, coherent rank collapse (requiring spatial smoothing with an upper bound $K_{\max}$), and heavily overlapped STFT frames all violate the i.i.d. white-noise assumption; repeated-trial evaluations appear in Exercises [E04-05](#e04-05) and [E04-06](#e04-06).

![Figure 142 Direct-path dominance (DPD) under reverberation and AIC/MDL source-count elbows](../figures_en/fig142_dpd_reverb_aic_mdl.png)

Figure 142 pairs the two front-end subspace gates side by side. The left panel contrasts the local singular-value ratio (DPD) distributions of direct-dominated versus reverberant frames, showing how screening out low-ratio bins stabilizes bearing estimates. The right panel links the descending sample eigenvalue staircase to the AIC and MDL score curves, highlighting the valley elbow at the true source count $K$ where fit gains level off while complexity penalties keep climbing. Try switching between *Coherent Reflection Collapse* and *Mismatched Source Count K* in the [DOA Estimation & Spatial Spectrum Sandbox](../assets/readme/lab/doa-lab.html?lang=en) to observe eigenvalues, MDL counts, and MUSIC peaks update together.

> From GCC and SRP to beam scanning and subspace methods, every estimator so far relied on explicit propagation physics or second-order covariance geometry. When snapshots are scarce or strong reverberation defies clean analytical models, Section 4.7 explores sparse reconstruction and learning-based localization.

<a name="sec-4-7"></a>

### 4.7 Sparse Reconstruction and Learning-Based Localization

All methods above build localization either on pointwise spatial scanning or on decomposing multi-snapshot sample covariances. When snapshots are extremely scarce—even down to a single frequency-domain snapshot—one can exploit the **sparsity prior** that only a tiny handful of directions are simultaneously active. Conversely, when strong room reverberation and nonstationary noise defy clean analytical models, one can train **deep localization networks** on direction-labeled data. The roadmap table below ties all three localization generations together before we examine sparse and neural methods (near-field curvature mismatch and inverse-range parameterization were developed in §4.4):

| Generation | Representative Methods | Core Bottleneck Addressed | Key Mathematical / Structural Shift | Primary Operating Assumptions |
|---|---|---|---|---|
| **Gen 1: Classical (§§4.2–4.6)** | GCC-PHAT, SRP-PHAT, Capon, MUSIC, ESPRIT | Fast single- or multi-source bearing recovery from explicit propagation physics | Phase whitening, multi-pair voting, adaptive nulls, or subspace orthogonality | Calibrated geometry; subspace methods also require ample snapshots, known $K$, and white noise |
| **Gen 2: Sparse & Gridless (§4.7, first half)** | LASSO, L1-SVD, OMP, SBL, FRIDA, ANM | Scarce snapshots (down to one) or eliminating discrete-grid peak splitting | Convex $\ell_1$/$\ell_{2,1}$ penalties, Bayesian pruning, or Toeplitz SDP recovery | Directional sparsity holds; discrete dictionaries face off-grid mismatch; ANM needs ULA structure and SDP compute |
| **Gen 3: Neural SELD (§4.7, second half)** | SELDnet, SALSA-Lite, CST-former, Neural-SRP, ACCDOA, SAID | Heavy reverberation, nonstationary noise, and joint detection + DOA + range | Physics-aligned spectro-spatial inputs (FOA intensity / normalized IPD) + neural directional/mask heads | Training data must cover target geometry, rooms, and classes; cross-room generalization must be verified |

#### Overcomplete Dictionary and $\ell_1$ Sparse Reconstruction (LASSO, L1-SVD, and OMP)

Discretize the angular visible region into $N_g=N_{\mathrm{grid}}\gg M$ dense candidate directions $\{\theta_1,\ldots,\theta_{N_g}\}$ and stack their steering vectors into an overcomplete manifold dictionary $\boldsymbol\Phi=[\vec a(\theta_1),\ldots,\vec a(\theta_{N_g})]\in\mathbb C^{M\times N_g}$. Under the noisy single-snapshot model $\vec y=\boldsymbol\Phi\vec s+\vec v$, relaxing the combinatorial constraint $\|\vec s\|_0\le K$ to convex $\ell_1$ regularization yields complex LASSO:

$$\begin{aligned}
\hat{\vec s}&=\arg\min_{\vec s\in\mathbb C^{N_g}}\;
\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1,\\
\|\vec s\|_1&=\sum_{g=1}^{N_g}|s_g|.
\end{aligned}$$

Why does replacing $\ell_0$ with convex $\ell_1$ still drive entries exactly to zero? Geometrically, the $\ell_1$ level set is a **sharp-cornered diamond (cross-polytope)** whose vertices point along the coordinate axes, so an expanding quadratic ellipse tends to strike an axis corner first and zero out non-source entries. The classic solver **ISTA (Iterative Shrinkage-Thresholding Algorithm)** alternates one gradient step $\vec z=\vec s+\alpha\boldsymbol\Phi^H(\vec y-\boldsymbol\Phi\vec s)$ with deadzone shrinkage—zeroing entries with $|z_g|\le\alpha\mu$ and shrinking larger magnitudes by $\alpha\mu$ at fixed phase ([Appendix C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3)).

Avoid stamping every sparse-localization paper with the same generic "single-snapshot, source-count-free" label. Classic [L1-SVD (Malioutov et al., *IEEE TSP*, 2005)](https://doi.org/10.1109/TSP.2005.850882), for instance, first compresses a multi-snapshot data matrix via SVD into a low-dimensional subspace before minimizing a joint row-sparse $\ell_{2,1}$ norm:

$$\begin{aligned}
\|\mathbf S\|_{2,1}
&=\sum_{g=1}^{N_g}\|\mathbf S_{g,:}\|_2\\
&=\sum_{g=1}^{N_g}\sqrt{\sum_{\ell=1}^{L}|S_{g,\ell}|^2},
\end{aligned}$$

which aggregates each angle row's energy across snapshots via $\ell_2$ (sharing active angles across frames) and sums row norms via $\ell_1$ (zeroing entire non-source rows), combining multi-snapshot gain with sparse support recovery.

When compute is tight and convex solvers are undesirable, the lightest greedy baseline is **Orthogonal Matching Pursuit (OMP)**: starting from residual $\vec r=\vec y$, each step selects the dictionary atom with largest residual correlation $g^*=\arg\max_g|\vec a_g^H\vec r|$, adds it to support set $\mathcal S$, solves a small least-squares projection on $\mathcal S$ to update $\vec r=\vec y-\boldsymbol\Phi_{\mathcal S}\hat{\vec s}_{\mathcal S}$, and repeats until $K$ directions are chosen or residual energy drops below the noise floor. OMP is fast, but cannot backtrack if closely spaced sources mislead an early greedy pick, whereas convex $\ell_1$ and SBL weigh all atoms jointly.

#### Sparse Bayesian Learning (SBL) [★★ Advanced]

Whereas LASSO requires hand-tuning a single global penalty $\mu$, [Gerstoft et al. (*IEEE SPL*, 2016)](https://doi.org/10.1109/LSP.2016.2598550) introduced Sparse Bayesian Learning (SBL) to array DOA by assigning each candidate grid angle $g$ its own unknown prior variance hyperparameter $\gamma_g\ge 0$: directions without real sources automatically shrink $\gamma_g\to 0$ and prune themselves out.

Check a single grid atom $\vec a_1$ ($\|\vec a_1\|_2^2=M$) to see the mechanism: the marginal observation variance along $\vec a_1$ is $\sigma^2+M\gamma_1$, so whenever observed projected power falls below the noise floor, maximum marginal likelihood drives $\gamma_1$ to zero.

Across $N_g$ grid atoms, set $\boldsymbol\Gamma_{\mathrm{sbl}}=\operatorname{diag}(\gamma_1,\ldots,\gamma_{N_g})$ with $\vec s\sim\mathcal{CN}(\vec 0,\boldsymbol\Gamma_{\mathrm{sbl}})$ independent of white noise $\vec v\sim\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$.

Integrating out latent amplitudes $\vec s$ (marginalization $p(\vec x;\boldsymbol\gamma)=\int p(\vec x|\vec s)p(\vec s;\boldsymbol\gamma)\,\mathrm{d}\vec s$)—or directly taking $\mathbb E[\vec x\vec x^H]=\boldsymbol\Phi\mathbb E[\vec s\vec s^H]\boldsymbol\Phi^H+\mathbb E[\vec v\vec v^H]$ for independent $\vec s,\vec v$ in $\vec x=\boldsymbol\Phi\vec s+\vec v$—yields a zero-mean complex Gaussian marginal $\vec x\sim\mathcal{CN}(\vec 0,\boldsymbol\Sigma_x)$ with covariance

$$\begin{aligned}
\boldsymbol\Sigma_x
&=\sigma^2\mathbf I_M+\boldsymbol\Phi\boldsymbol\Gamma_{\mathrm{sbl}}\boldsymbol\Phi^H\\
&=\sigma^2\mathbf I_M+\sum_{g=1}^{N_g}\gamma_g\vec a_g\vec a_g^H.
\end{aligned}$$

Form the marginal log-likelihood $\mathcal L(\boldsymbol\gamma)=-\ln\det\boldsymbol\Sigma_x-\operatorname{tr}(\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx})$ and apply two matrix-derivative identities:

$$\begin{aligned}
\frac{\partial\ln\det\boldsymbol\Sigma_x}{\partial\gamma_g}
&=\operatorname{tr}\!\big(\boldsymbol\Sigma_x^{-1}\vec a_g\vec a_g^H\big)\\
&=\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g,\\
\frac{\partial\boldsymbol\Sigma_x^{-1}}{\partial\gamma_g}
&=-\boldsymbol\Sigma_x^{-1}\vec a_g\vec a_g^H\boldsymbol\Sigma_x^{-1}.
\end{aligned}$$

Setting $\partial\mathcal L/\partial\gamma_g=0$ yields the stationarity condition:

$$\begin{aligned}
&-\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g\\
&\qquad+\vec a_g^H\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx}\boldsymbol\Sigma_x^{-1}\vec a_g=0.
\end{aligned}$$

Substituting multi-snapshot sample covariance $\hat{\mathbf R}_{xx}=\frac{1}{L}\mathbf X\mathbf X^H$ rewrites the second term as $\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\|_2^2/L$. At any interior stationary point, numerator and denominator match (ratio $=1$), with a nonnegative numerator and a positive denominator. Gerstoft et al. obtain the following SBL1 update by introducing the squared ratio of the old and new variances in their Eq. (21):

$$\begin{aligned}
\gamma_g^{\mathrm{new}}
&=\gamma_g\left[
\frac{\bigl\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\bigr\|_2^2/L}
     {\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g}
\right]^{1/2}.
\end{aligned}$$

The numerator measures the power of the whitened observation projected onto the whitened atom. For a positive current variance, a ratio above $1$ increases it, a ratio between $0$ and $1$ reduces it, and a ratio of $1$ leaves it unchanged. Only a ratio of zero sets the variance to zero in a single update. This step has no LASSO regularization parameter $\mu$.

The noise variance update in the paper’s Eq. (27) uses the selected $K$ directions and therefore requires a source count.

All discrete-grid sparse methods (LASSO, L1-SVD, SBL) still share **off-grid basis mismatch**. A concrete $8$-mic half-wavelength check on a $5^\circ$ coarse grid shows how sharply energy leaks: an on-grid source at $10.0^\circ$ collapses to a single LASSO atom (weight $0.98$, zero sidelobes, relative residual $0.020$). Shift that same source to midpoint $12.5^\circ$ and energy splits across $10^\circ$ ($49.1\%$) and $15^\circ$ ($50.9\%$), nearly halving peak weight while leaking spurious sidelobes at $-5^\circ$ and $+30^\circ$ and raising relative residual by $1.75\times$ (full ISTA check and SELD threshold coupling in [E04-24](#e04-24)). That splitting directly motivates the gridless methods below.

#### Gridless Continuous-Parameter Methods: FRIDA and Atomic Norm Minimization (ANM) [★★★ Specialized]

To eliminate discrete grid quantization at the root, gridless methods recover parameters directly over the continuous angular domain:

- **FRIDA (Finite-Rate-of-Innovation DOA Estimation)**: see [Pan et al. (*ICASSP*, 2017)](https://doi.org/10.1109/ICASSP.2017.7952744) and the [extended manuscript](https://dokmanic.ece.illinois.edu/assets/pdf/Pan2016tv.pdf). Under a 2D far-field uncorrelated point-source model, it maps cross-channel covariances of an arbitrary known planar array into uniformly sampled sums of complex exponentials via Bessel expansion, then recovers continuous horizontal azimuths using an annihilating filter.
- **Atomic Norm Minimization (ANM)**: see [Tang et al. (*IEEE TIT*, 2013)](https://doi.org/10.1109/TIT.2013.2277451) and [Yang and Xie (*IEEE TSP*, 2015)](https://doi.org/10.1109/TSP.2015.2420541). Its geometric idea is to treat all continuous-angle steering vectors as an infinite dictionary $\mathcal A=\{\vec a(\theta):\theta\in[-90^\circ,90^\circ]\}$ and define the continuous $\ell_1$ analog—the **atomic norm**—as the smallest total amplitude needed to synthesize $\vec x$:

$$\begin{aligned}
\|\vec x\|_{\mathcal A}
&=\inf\!\Bigl\{\sum_k |c_k|:\;\vec x=\sum_k c_k\vec a(\theta_k),\\
&\qquad\quad\theta_k\in[-90^\circ,90^\circ]\Bigr\}.
\end{aligned}$$

Assume a fully observed $M$-element ULA with spacing $d=\lambda/2$. Over the visible half-space, the adjacent-sensor phase $\psi=2\pi(d/\lambda)\sin\theta$ spans $[-\pi,\pi]$, covering the whole unit circle with the same atom at the two endfire directions.

For $d<\lambda/2$, the visible directions cover only an arc, which requires a [frequency-selective constraint](https://arxiv.org/abs/1605.02431).

For the full circle, let $\vec y$ denote the noisy observation and $\vec x$ the denoised signal. The Carathéodory–Vandermonde decomposition gives the following semidefinite program (SDP) for $\min_{\vec x}\frac{1}{2}\|\vec y-\vec x\|_2^2+\mu\|\vec x\|_{\mathcal A}$:

$$\begin{aligned}
\min_{t\ge 0,\,\vec u,\,\vec x\in\mathbb C^M}\;
&\frac{\mu}{2}\!\left(t+\frac{1}{M}\operatorname{tr}\big(\mathcal T(\vec u)\big)\right)\\
&+\frac{1}{2}\|\vec y-\vec x\|_2^2,\\
\text{s.t.}\quad
&\begin{bmatrix}\mathcal T(\vec u)&\vec x\\\vec x^H&t\end{bmatrix}\succeq\mathbf 0.
\end{aligned}$$

Here $\mathcal T(\vec u)$ is the $M\times M$ **Hermitian Toeplitz matrix** generated by first column $\vec u=[u_0,\ldots,u_{M-1}]^\top$—every diagonal parallel to the main diagonal is constant, obeying $[\mathcal T(\vec u)]_{mn}=u_{m-n}$ (with $u_{-r}=u_r^*$ and real diagonal $u_0\in\mathbb R$).

Write $\mathbf T=\mathcal T(\vec u)$. By the **Schur complement** ([Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)), the block matrix is positive semidefinite exactly when $\mathbf T\succeq\mathbf 0$, $\vec x$ belongs to the column space of $\mathbf T$, and $\vec x^H\mathbf T^{+}\vec x\le t$. Intuitively, this block constraint acts as an energy guardrail bounding $\vec x^H\mathbf T^+\vec x$ below $t$, so minimizing $\frac{1}{2}(t+\operatorname{tr}(\mathbf T)/M)$ turns an infinite continuous dictionary search into a finite-dimensional SDP.

For singular $\mathbf T$, the pseudoinverse drops any null-space component, so the condition $\mathbf T\mathbf T^+\vec x=\vec x$ must also be checked. For example, $\mathbf T=[0]$, $\vec x=[1]$, $t=0$ satisfy the scalar inequality, yet the block matrix has eigenvalue $-1$.

With all three conditions, the minimum of $\frac{1}{2}(t+\operatorname{tr}(\mathbf T)/M)$ equals $\|\vec x\|_{\mathcal A}$.

With only sensor subset $\Omega$ observed, retain a latent full-ULA vector $\vec x$ and replace the data term by $\frac12\|\vec y_\Omega-\mathbf P_\Omega\vec x\|_2^2$ (where $\mathbf P_\Omega$ selects observed rows) rather than subtracting a short vector from full-length $\vec x$. Once optimal $\mathcal T(\vec u^*)$ is found, Vandermonde decomposition or root-MUSIC / ESPRIT reads off the continuous angles directly.

The practical boundary of ANM is that interior-point SDP solvers scale steeply with sensor count $M$ and structurally rely on ULA (or Toeplitz-embeddable) array geometries.

> **Sufficient separation for gridless convex recovery**: In the noiseless continuous complex-exponential model, define circular frequency distance $d_{\mathbb T}(u_i,u_j)=\min_{k\in\mathbb Z}|u_i-u_j-k|$, with minimum $\Delta u_{\min}$ over distinct sources. For symmetric spectral cutoff $f_c$ and $M=2f_c+1$ samples, [Candès and Fernandez-Granda (*CPAM*, 2014)](https://doi.org/10.1002/cpa.21455) prove exact convex recovery of arbitrary complex phases when $f_c\ge128$ and $\Delta u_{\min}\ge2/f_c=4/(M-1)$. [Fernandez-Granda (*Information and Inference*, 2016)](https://doi.org/10.1093/imaiai/iaw005) tightens the sufficient separation to $1.26/f_c=2.52/(M-1)$ for $f_c\ge1000$. These are theoretical guarantees within the stated model rather than universal physical resolution limits.

#### Learning-Based Localization and the Evolution of Neural SELD

In strong reverberation and nonstationary interference, data-driven localization trains neural networks on direction-labeled multichannel speech to learn the mapping from acoustic features to source directions. Evaluating any neural localizer requires inspecting **front-end input features**, **network backbone and output tensor semantics**, and **cross-room/cross-array generalization assumptions** separately (detailed architectures and reproduction boundaries in [Spatial Processing & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)):

| Representative Route / Milestone | Input Feature Construction | Network and Output Representation | Boundaries to Verify Before Use |
|---|---|---|---|
| Multi-pair GCC classification ([Xiao et al., 2015](https://doi.org/10.1109/ICASSP.2015.7178484); [Zhao–Ritz, 2021](https://www.apsipa.org/proceedings/2021/pdfs/0000974.pdf)) | Multi-pair GCC-PHAT vectors or 2D feature maps | MLP / CNN discrete angle classification scores | Class spacing caps resolution; changing geometry requires retraining |
| Multichannel phase-map CNN ([Chakrabarty–Habets, 2019](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Chakrabarty2019.pdf)) | Multichannel STFT phase spectrograms | Discrete azimuth posterior probabilities | Peak picking in the original paper assumes known active source count |
| **SELDnet** ([Adavanne et al., *IEEE JSTSP*, 2019](https://doi.org/10.1109/JSTSP.2018.2885636)) | Multichannel spectral magnitudes and phases (or FOA intensity vectors) | Dual-branch CRNN outputting Sound Event Detection (SED) and Cartesian DOA in parallel | Foundational end-to-end SELD baseline; early dual branches struggle to separate overlapping same-class sources |
| **SALSA / SALSA-Lite** ([Nguyen et al., *IEEE/ACM TASLP*, 2022](https://doi.org/10.1109/TASLP.2022.3173054); [Nguyen et al., *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746132)) | Log-linear spectrogram + frequency-aligned principal eigenvector / normalized IPD | Pixel-aligned multichannel spectro-spatial tensor fed into CNN/Conformer | Preserves physical frequency–space alignment; high-frequency aliased bands above half-wavelength require truncation |
| **CST-former** ([Shul and Choi, *ICASSP*, 2024](https://doi.org/10.1109/ICASSP48485.2024.10447181)) | FOA spectra + intensity vectors / mic-array SALSA-Lite features | Channel–Frequency–Time three-axis decoupled self-attention Transformer | Strong overlapping multi-source performance in reverberation; higher compute and data cost than lightweight CRNNs |
| **Cross3D / Neural-SRP** ([Díaz-Guerra et al., *TASLP*, 2021](https://doi.org/10.1109/TASLP.2020.3040031); [Grinstein et al., *IEEE OJSP*, 2024](https://doi.org/10.1109/OJSP.2023.3340057)) | 3D SRP-PHAT volumetric maps or pairwise neural features projected onto arbitrary candidate coordinates | Causal 3D CNN tracking or geometry-agnostic neural SRP spatial scoring | Bridges classical arbitrary-geometry SRP (§4.3) with neural DOA; cross-array generalization still requires checking calibration and reverberation coverage |
| **icoDOA** ([Díaz-Guerra et al., *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3224282)) | SRP-PHAT response maps sampled on an icosahedral spherical grid | Spherical convolutions + soft-argmax continuous 3D direction | Benchmark against direct argmax on the same SRP grid; 60 discrete rotational symmetries remain a finite-group approximation |
| **IPDnet** ([Wang et al., *TASLP*, 2024](https://doi.org/10.1109/TASLP.2024.3507560)) | Multichannel complex STFT spectra | Estimates clean direct-path Interchannel Phase Differences (IPD), then inverts geometrically | Verify microphone-pair ordering and cross-array generalization scope |
| **ACCDOA / mACCDOA** ([Shimada et al., *ICASSP*, 2021](https://doi.org/10.1109/ICASSP39728.2021.9413609); [Shimada et al., *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746384)) | Multichannel spectro-spatial features (often FOA intensity vectors or SALSA-Lite) | 3D vectors coupling activity score and direction (multi-track with ADPIT) | Vector norm is an activity score rather than physical distance and needs calibration before treating as probability; single-track cannot hold two same-class sources |

Two physical threads unify this progression.

First, **input features moved from raw complex spectra to physically aligned spectro-spatial representations**. For First-Order Ambisonics (FOA, encoding a tetrahedral array into four channels $W,X,Y,Z$; see [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)), the **pseudo-intensity vector** $\vec I(k,\ell)\propto\operatorname{Re}\!\big\{W^*(k,\ell)[X(k,\ell),Y(k,\ell),Z(k,\ell)]^\top\big\}$ aligns pixel-for-pixel with log-mel spectrograms.

Under a single dominant plane wave it points along $+\vec u_s$ toward the source, opposite to physical active acoustic intensity $\frac{1}{2}\operatorname{Re}\{p\vec v^*\}$ along $-\vec u_s$; multiple sources can cancel it (two equal, in-phase opposing waves sum to $[2,0,0,0]$ with zero pseudo-intensity).

For general open arrays, **SALSA** and lightweight **SALSA-Lite** stack normalized principal eigenvectors or frequency-normalized IPDs $\arg(X_m X_1^*)/(2\pi f_k)$ directly onto linear spectral channels so convolutions and **CST-former**'s three-axis attention jointly capture harmonic structure and directional cues.

Second, **output representations evolved from decoupled dual branches to unified geometric–semantic acoustic maps**. Single-track ACCDOA uses vector norm as an activity score and direction as orientation: for example, an external counterclockwise-from-$+x$ output `(0.433, 0.25)` corresponds to $\operatorname{atan2}(0.25,0.433)\approx 30^\circ$, i.e., $60^\circ$ clockwise from $+y$ in this book's convention, and its norm $0.5$ counts as inactive under threshold $0.6$. Its norm is not automatically a calibrated activity probability: an always-active source appearing with equal probability at two opposing bearings can have zero conditional-mean vector while true activity probability is $1$.

Multi-track **multi-ACCDOA** paired with Auxiliary Duplicating Permutation Invariant Training (ADPIT; [Shimada et al., *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746384); [DCASE2022 official baseline](https://github.com/sharathadavanne/seld-dcase2022)) resolves same-class same-frame collisions, though per-frame track indices still require a Chapter 9 tracker to form persistent cross-time identities.

**Do not mix output formats across DCASE Task 3 editions**. DCASE SELD benchmarks evolve each year, so verify the edition and channel conventions before reusing baseline code:

- **2023 Task 3**: [STARSS23](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) includes distance metadata, yet official evaluation scores direction only;
- **2024 Task 3**: first integrated [source distance estimation](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) into the joint metrics;
- **2025 Task 3**: pivoted to [stereo audio from regular video content](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content), scoring horizontal sector azimuth and distance; the third output coordinate becomes metric range rather than vertical direction cosine $z$, so avoid legacy 3D unit-vector normalization;
- **2026 Task 3**: expanded to [Semantic Acoustic Imaging](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes), using spherical energy masks derived from a $32$-channel spherical array as training targets while taking only $4$-channel tetrahedral (or FOA) inputs at evaluation to output framewise class labels, confidences, and dense spatial energy masks. Addressing this task, **SAID** ([2026 preprint](https://arxiv.org/html/2609.31492v1)) projects 4-channel spectral magnitudes and sine/cosine phases onto a directional feature grid and decodes 2D spatial energy masks, activities, and event classes in parallel across fixed-capacity slots (e.g., $16$ slots); implementation details live in the [SAID section of the Spatial Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#said-semantic-imaging), and distinctions from physical acoustic imaging appear in [Chapter 12 §12.1](12_acoustic-imaging.md#sec-12-1).

Audio-only **distance** estimation relies on three physical cues: (i) fine TDOA variations from near-field spherical wavefront curvature (model mismatch and inverse-range $\rho=1/r$ parameterization are detailed in [§4.4](#sec-4-4)); (ii) DRR (negatively correlated with range inside a given room, though modulated by room geometry and directivity); and (iii) absolute sound pressure level (heavily confounded by talker vocal effort and unreliable alone). Comparisons among learning-based localizers should lock identical training rooms, SNR ranges, $T_{60}$ distributions, and array geometry.

![Figure 143 Off-grid sparse leakage vs. gridless localization and neural SELD (ACCDOA)](../figures_en/fig143_sparse_gridless_seld_accdoa.png)

Figure 143 aligns the geometry of both modern families in one view. The first part contrasts off-grid energy splitting and spurious sidelobe leakage on a discrete dictionary against exact continuous-domain recovery via gridless methods. The second part illustrates neural SELD's unified ACCDOA representation, where a 3D vector's orientation encodes arrival direction while its norm encodes event activity confidence—allowing one continuous regression head to solve detection and localization jointly.

#### Executable Baselines and Engineering Implementation Notes

This book's pure-NumPy reference baselines live in the Chapter 4 [core DOA localization module](../codes/chapters/ch04/core/doa.py) and [circular phase-mode and CDR module](../codes/chapters/ch04/core/uca_cdr.py) (`gcc_phat`, `srp_phat`, `bartlett_spectrum`, `capon_spectrum`, `music_spectrum`, `esprit_ula`, `aic_source_count`, `mdl_source_count`, plus circular phase-mode and CDR kernels). Steering vectors are unified in the Chapter 3 [array geometry module](../codes/chapters/ch03/core/geometry.py), and end-to-end pipelines live in the [Chapters 2–5 baseline runner](../codes/chapters/ch00/cross_chapter/ch02_05_baselines.py).

Before deploying or integrating external libraries (such as `pyroomacoustics`, `doatools`, or ODAS), check four verification gates:

1. **Tensor axis order and angle zero**: This book stores sensor coordinates as `(channel, dim)`, STFTs as `(channel, freq, frame)`, and azimuth clockwise from $+y$ toward $+x$; many external packages use `(dim, channel)` or counterclockwise-from-$+x$ angles—verify end-to-end on a small analytical test case before connecting modules;
2. **Numerical solvers and degeneracy safeguards**: Solve linear systems rather than explicitly inverting matrices in Capon/MVDR; increase relative diagonal loading or gracefully fall back to SRP-PHAT / Bartlett on ill-conditioned covariances rather than emitting `NaN`; `eigh` in MUSIC accepts noiseless rank-deficient matrices, yet successful eigendecomposition does not prove that $K$ or white-noise assumptions hold;
3. **Active band and ambient sound speed**: Explicitly log sample rate, channel wiring order, temperature-dependent sound speed, active frequency band, grid step, and peak-prominence threshold;
4. **External library version and interface alignment**: Before reusing external open-source localization packages, verify their version-specific conventions and geometry assumptions; interface differences and reproduction notes are summarized in [Spatial Processing & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

<a name="sec-4-8"></a>

### 4.8 Comprehensive Comparison and Resolution Boundaries

Having surveyed all four families, the table below compares them across inputs/outputs, source-count priors, model requirements, typical failure modes, and dominant computational cost:

| Method | Primary Input $\to$ Output | Source Count $K$ Required? | Key Model Assumptions | Typical Failure Modes | Dominant Compute |
|---|---|---|---|---|---|
| GCC-PHAT | Channel pair $\to$ one main TDOA | No | Single dominant source, adequate bandwidth, synchronized channels | Multi-source peak pairing ambiguity; wrong peak under reverb or low SNR | FFT: $O(N\log N)$ |
| SRP-PHAT | Multi-pair GCC $\to$ angle/position response map | Peak-selection rule if finding multiple peaks | Known geometry & sound speed; search region covers truth | Grid error, broad peaks, multipath false peaks | Lookup $O(N_{\mathrm{grid}}M^2)$; heavily accelerated by H-SRP / SVD-PHAT / SMP-PHAT |
| Bartlett | Covariance $\to$ conventional spatial spectrum | No; peak rule for multiple sources | Known steering model | Wide mainlobe; sidelobe or mismatch false peaks | Covariance $O(TM^2)$ + scan $O(N_{\mathrm{grid}}M^2)$ |
| Capon | Covariance & steering vectors $\to$ adaptive spectrum | No; peak rule for multiple sources | Loaded covariance stably solvable, accurate manifold | Scarce snapshots, ill-conditioning, coherent multipath, manifold mismatch | Solve $O(M^3)$ + scan $O(N_{\mathrm{grid}}M^2)$ |
| MUSIC / root-MUSIC | Noise subspace $\to$ pseudospectrum / polynomial roots | Yes | $K<M$, full-rank source covariance, white or whitened noise | Wrong $K$, coherent sources, finite snapshots, calibration error | Eigendecomposition $O(M^3)$, plus scan for MUSIC |
| ESPRIT (ULA / UCA) | Shift/mode subarray signal subspace $\to$ parameters | Yes | Shift-invariant subarrays or valid circular phase-mode equalization | Subarray geometry mismatch, coherent sources, spatial aliasing, Bessel zeros | Eigendecomposition / SVD $O(M^3)$ |
| Sparse / gridless methods | Dictionary or continuous model $\to$ sparse DOAs | Depends on regularization & solver | Sparse sources, accurate manifold, separation bound satisfied | Off-grid mismatch, convex/SDP overhead, low-SNR bias | Depends on solver, grid size, and iterations |
| Learning-based (SELD) | Multichannel spectro-spatial features $\to$ DOA / range / events | Depends on output format | Training covers target array, rooms, and source counts | Train–test domain shift, miscalibrated confidence | Tied to backbone, hardware, and batch size |

**Evolutionary arc and engineering selection order**. Vertically, GCC $\to$ SRP evolves from single-pair hard peak picking to multi-pair spatial voting; Bartlett $\to$ Capon adds adaptive distortionless suppression to cut sidelobes; MUSIC and ESPRIT strip away the noise floor for super-resolution and eliminate scanning via rotational invariance; sparse and learning methods bring spatial sparsity or large-scale reverberation data priors.

First check what the array can resolve given its aperture, GDOP/VDOP, spatial aliasing limit and subsample timing precision. If labeled data or embedded compute are scarce, start with a coarse-to-fine or otherwise accelerated SRP-PHAT baseline.

With reliable amplitude and phase calibration and enough snapshots, Capon can scan its spatial spectrum without a source-count parameter. MUSIC and ESPRIT additionally need a supplied or estimated signal-subspace dimension $K$. Evaluate a learned localizer against the analytical baseline using the same protocol in held-out rooms.

**Online localization confidence and track-loss criteria**. Production pipelines feeding a Chapter 9 tracker or Chapter 5 beamformer combine three diagnostics. First, **peak prominence** such as $\max g/(\operatorname{median}|g|+10^{-12})$ flags sharp peaks, though a single strong specular reflection can also yield high prominence. Second, **frame-to-frame circular consistency** tracks shortest angular distance across the $\pm 180^\circ$ seam. Third, **beam energy and VAD gating** freeze updates during silence and trigger track release and reacquisition after sustained misses (see Figures 39 and 72 in Chapter 9).

**Real dual-talker listening check: why a $12^\circ$ DOA bias breaks adaptive beamforming**. Localization accuracy directly governs downstream enhancement. The four real-voice clips below ($16\ \mathrm{kHz}$, shared export gain $0.8935$) combine public Mandarin male/female speech (AISHELL-3) and real room noise from OpenSLR SLR28 / REVERB 2014, with a $0^\circ$ target male voice overlapping a $+55^\circ$ interfering female voice at equal loudness:

| Real-Voice Clip | Array & Steering State | Output SINR | Target Male Gain | Audible Result |
|---|---|---:|---:|---|
| [1. Single-Mic Mix](../assets/real_audio_clinic/audio/g04_single_mic.wav) | $0^\circ$ male + $55^\circ$ female + room noise | `-0.04 dB` | `0.00 dB` | Both talkers overlap at equal loudness |
| [2. 4-Mic Delay-and-Sum](../assets/real_audio_clinic/audio/g04_dsb.wav) | Mainlobe steered to $0^\circ$ | `+0.77 dB` | `0.00 dB` | Broad sidelobes leave the $+55^\circ$ interferer audible |
| [3. 4-Mic Exact MVDR](../assets/real_audio_clinic/audio/g04_mvdr.wav) | Accurate $0^\circ$ steering + noise-only covariance deep null | `+26.18 dB` | `0.00 dB` | Interferer drops sharply and the target emerges cleanly |
| [4. $12^\circ$ Mismatched MPDR (target-present covariance)](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | Front-end DOA off by $12^\circ$ (tiny loading) | `+6.54 dB` | **`-5.92 dB`** | Adaptive filter mistakes the $0^\circ$ target for interference and cancels it |

Comparing clips 3 and 4 makes the stakes immediate: accurate DOA enables a $+26\ \mathrm{dB}$ SINR leap with noise-only MVDR, whereas when the covariance $\hat{\mathbf R}_{xx}$ contains target speech (the MPDR regime examined in [Chapter 5 §5.4](05_beamforming.md#sec-5-4)), a $12^\circ$ pointing bias causes the adaptive filter to treat the $0^\circ$ target as interference and carve a null that attenuates it by nearly $6\ \mathrm{dB}$ (ideal noise-only MVDR using $\mathbf R_{nn}$ does not suffer this severe self-cancellation). Quantifying resolution thresholds and error floors below—and adding robust loading in Chapter 5—are therefore essential engineering steps.

<a name="sec-4-8-1"></a>

#### 4.8.1 Two-Source Resolution: Define Success First, Then Repeat Trials

Figure 11 at the chapter opening showed only a single snapshot draw at $50^\circ$ separation. Let us now test close-source separation quantitatively via reproducible Monte Carlo trials: an $M=8$ half-wavelength ULA observes two uncorrelated unit-power circularly symmetric complex Gaussian narrowband sources placed symmetrically at $\pm\Delta\theta/2$ ($\Delta\theta\in\{50^\circ,15^\circ,8^\circ\}$), anechoic and unperturbed.

Compare two regimes—high SNR with ample snapshots ($20\ \mathrm{dB}$, $400$ snapshots, per-channel noise variance $0.02$) and low SNR with scarce snapshots ($0\ \mathrm{dB}$, $64$ snapshots, noise variance $2$)—paired on identical inputs over $200$ reproducible trials using fixed random seeds in the [two-source resolution Monte Carlo script](../codes/chapters/ch04/doa_resolution_trials.py).

All three spectra are evaluated on a $0.5^\circ$ grid over $[-60^\circ,60^\circ]$, picking the two highest local peaks separated by at least $3^\circ$; a trial counts as successful **only if both angle errors are simultaneously $\le 3^\circ$** (missing peaks, oversized errors, and numerical failures remain in the $200$-trial denominator):

| Regime | Method | $50^\circ$: Success / 200 | $15^\circ$: Success / 200 | $8^\circ$: Success / 200 |
|---|---|---:|---:|---:|
| 20 dB, 400 snapshots | Bartlett | 200 | 200 | 0 |
| 20 dB, 400 snapshots | Capon ($\alpha_{\mathrm{dl}}=10^{-6}$) | 200 | 200 | 200 |
| 20 dB, 400 snapshots | MUSIC, $K=2$ | 200 | 200 | 200 |
| 0 dB, 64 snapshots | Bartlett | 200 | 197 | 0 |
| 0 dB, 64 snapshots | Capon ($\alpha_{\mathrm{dl}}=10^{-6}$) | 200 | 200 | 0 |
| 0 dB, 64 snapshots | MUSIC, $K=2$ | 200 | 200 | 99 |

At $20\ \mathrm{dB}$ and $400$ snapshots, narrowing separation to $8^\circ$ (smaller than the $\approx 14^\circ$ conventional mainlobe width of an $8$-element ULA) causes Bartlett to fail all $200$ times ($0\%$, $95\%$ Wilson interval $[0,1.9\%]$) due to mainlobe merging, while Capon and known-$K=2$ MUSIC score $200/200$ ($[98.1\%,100\%]$).

Dropping to $0\ \mathrm{dB}$ and $64$ snapshots collapses Capon at $8^\circ$ to $0/200$ ($199$ localization errors, $1$ merged peak), introduces $3$ errors for Bartlett at $15^\circ$ ($197/200$), and leaves even oracle-$K=2$ MUSIC at just $99/200$ ($49.5\%$, $[42.6\%,56.4\%]$). Speaking of "super-resolution" without stating SNR, snapshot count, and source-count priors has no engineering meaning (single-factor ablation in [E04-08](#e04-08)).

<a name="sec-4-8-2"></a>

#### 4.8.2 Theoretical Precision Floors: Narrowband ULA and Wideband Knapp–Carter CRLB

The Monte Carlo trials above benchmark specific algorithms empirically. From theory, given array geometry, SNR, and observation length, what is the smallest error variance achievable by any locally unbiased estimator? That statistical yardstick is the **Cramér–Rao Lower Bound (CRLB)**. Here we derive the narrowband multi-sensor ULA CRLB right alongside the wideband dual-channel Knapp–Carter CRLB (circular complex Gaussians and Fisher information basics appear in [Chapter 0 §0.5](00_math-foundations.md#sec-0-5)).

**Part 1 — Single-source narrowband ULA CRLB derivation**. Every CRLB depends strictly on its signal and noise model (full multi-source matrix derivation in [Stoica and Nehorai, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17564)). Adopt the **single-source, narrowband far-field, deterministic unknown source waveform** model: $L_{\mathrm{snap}}$ independent snapshots with unknown deterministic complex amplitudes $s_\ell$ treated as nuisance parameters (preventing amplitude fluctuations from masquerading as angle cues).

The array is an $M$-sensor ULA of spacing $d$ in spatially white circular complex Gaussian noise of variance $\sigma^2$, with per-sensor linear $\mathrm{SNR}=\frac{1}{L_{\mathrm{snap}}\sigma^2}\sum_{\ell=1}^{L_{\mathrm{snap}}}|s_\ell|^2$.

Why do unknown complex source amplitudes project angular information onto the orthogonal complement? Start with a single snapshot ($L_{\mathrm{snap}}=1$): the observation mean is $\vec\mu(\theta,s_R,s_I)=(s_R+\mathrm{j}s_I)\vec a(\theta)$ (writing $s=s_R+\mathrm{j}s_I$) in known-variance spatially white circular complex Gaussian noise $\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$.

For the real parameter vector $\boldsymbol\eta=[\theta,s_R,s_I]^\top$, the mean derivatives are $\vec g_\theta=s\vec a'$, $\vec g_R=\vec a$, and $\vec g_I=\mathrm{j}\vec a$. Substituting into the Slepian–Bangs formula $[\mathbf J_1]_{pq}=\frac{2}{\sigma^2}\operatorname{Re}\{\vec g_p^H\vec g_q\}$ (the factor $2$ comes from independent real and imaginary components), using $\|\vec a\|_2^2=M$ and $\operatorname{Re}\{\vec a^H(\mathrm{j}\vec a)\}=0$, and setting $c=s\,\vec a^H\vec a'$ gives the $3\times 3$ partitioned Fisher matrix:

$$\mathbf J_1=\frac{2}{\sigma^2}\begin{bmatrix}
|s|^2\|\vec a'\|_2^2 & \operatorname{Re}(c) & \operatorname{Im}(c)\\
\operatorname{Re}(c) & M & 0\\
\operatorname{Im}(c) & 0 & M
\end{bmatrix}.$$

Taking the **block Schur complement** ([Appendix C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) and [Chapter 0 §0.5.2](00_math-foundations.md#sec-0-5-2)) of the lower-right $2\times 2$ nuisance block $\frac{2M}{\sigma^2}\mathbf I_2$ and using $(\operatorname{Re}c)^2+(\operatorname{Im}c)^2=|s|^2|\vec a^H\vec a'|^2$ yields the single-snapshot effective bearing Fisher information:

$$\begin{aligned}
J_{\theta,1}
&=\frac{2|s|^2}{\sigma^2}\!\left(\|\vec a'\|_2^2
-\frac{|\vec a^H\vec a'|^2}{M}\right)\\
&=\frac{2|s|^2}{\sigma^2}\|\vec a'_\perp\|_2^2,
\end{aligned}$$

where $\vec a'_\perp=\bigl(\mathbf I_M-\frac{\vec a\vec a^H}{M}\bigr)\vec a'$ is the orthogonal projection of $\vec a'$ perpendicular to $\vec a$ (variations along $\vec a$ are absorbed completely by unknown $s$). Across $L_{\mathrm{snap}}$ independent snapshots whose nuisance amplitudes are uncoupled, the effective Fisher informations simply sum:

$$\begin{aligned}
J_\theta
&=\sum_{\ell=1}^{L_{\mathrm{snap}}}J_{\theta,\ell}\\
&=\frac{2}{\sigma^2}\!\left(\sum_{\ell=1}^{L_{\mathrm{snap}}}|s_\ell|^2\right)
\|\vec a'_\perp\|_2^2\\
&=2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2.
\end{aligned}$$

To simplify centering, we temporarily adopt $0$-based indexing on the ULA, $x_m=md$ ($m=0,1,\dots,M-1$; centered squared sums are identical under $1$-based indexing), defining $\mathbf D_m=\operatorname{diag}(0,1,\dots,M-1)$, mean index $\bar m=(M-1)/2$, and phase gradient $\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta$. Differentiating $a_m(\theta)=e^{+\mathrm{j}\frac{2\pi d}{\lambda}m\sin\theta}$ entry by entry and expanding the projection gives

$$\begin{aligned}
\vec a'(\theta)&=\mathrm{j}\eta(\theta)\mathbf D_m\vec a(\theta),\\
\frac{\vec a^H\vec a'}{M}&=\mathrm{j}\eta(\theta)\frac{1}{M}\sum_{m=0}^{M-1}m=\mathrm{j}\eta(\theta)\bar m,\\
\vec a'_\perp&=\left(\mathbf I-\frac{\vec a\vec a^H}{M}\right)\vec a'=\mathrm{j}\eta(\theta)(\mathbf D_m-\bar m\mathbf I)\vec a(\theta),\\
\|\vec a'_\perp\|_2^2&=\eta^2(\theta)\sum_{m=0}^{M-1}(m-\bar m)^2\\
&=\eta^2(\theta)\frac{M(M^2-1)}{12}.
\end{aligned}$$

Substituting $\|\vec a'_\perp\|_2^2=\eta^2(\theta)\frac{M(M^2-1)}{12}$ into $J_\theta=2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2$ cancels the factor $2$ (from real and imaginary Gaussian components) against $12$ into $2/12=1/6$, giving $J_\theta=\frac{1}{6}L_{\mathrm{snap}}\,\mathrm{SNR}\,M(M^2-1)\eta^2(\theta)$; inverting yields the constant $6$ in the numerator of the unbiased azimuth variance floor (in $\mathrm{rad}^2$):

$$\begin{aligned}
\eta(\theta)&=\frac{2\pi d}{\lambda}\cos\theta,\\
G_\theta&=M(M^2-1)\eta^2(\theta),\\
\mathrm{CRLB}(\theta)&=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}.
\end{aligned}\tag{4-30}$$

Dimensional and limit check: $\eta(\theta)$ is dimensionless ($\mathrm{rad}/\mathrm{rad}$), so $\mathrm{CRLB}(\theta)$ has units of $\mathrm{rad}^2$; variance tends to zero as $L_{\mathrm{snap}}\to\infty$ or $\mathrm{SNR}\to\infty$. Four physical takeaways follow from Eq. (4-30):

1. **Endfire degradation ($\cos\theta\to 0$)**: $\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta$ is inter-sensor phase sensitivity per radian; approaching endfire ($\theta\to\pm 90^\circ$) sends $\eta(\theta)\to 0$ and $\mathrm{CRLB}(\theta)\to\infty$, matching GDOP Eq. (4-12).
2. **Fixed spacing ($1/M^3$) vs. fixed aperture ($1/M$)**: $M(M^2-1)$ comes from centered squared indices $\frac{M(M^2-1)}{12}$ (identical under $0$-based or $1$-based indexing). **Fixing spacing $d$** while adding sensors outward grows physical aperture so $M(M^2-1)d^2\sim M^3d^2$ cuts variance as $1/M^3$; **fixing total span $D=(M-1)d$** while packing sensors denser inside sets $d=D/(M-1)$ so $M(M^2-1)d^2=\frac{M(M+1)}{M-1}D^2\sim MD^2$ improves variance only linearly as $1/M$—do not claim $1/M^3$ gains inside a fixed enclosure.
3. **Deterministic vs. stochastic source models at low SNR**: Eq. (4-30) holds for the deterministic (conditional) unknown-source model. Under the **stochastic (unconditional)** circular-Gaussian source model ([Stoica and Nehorai, *IEEE TASSP*, 1990](https://doi.org/10.1109/29.60109); Van Trees, *Optimum Array Processing*, 2002, §8.4), the single-source ULA CRLB acquires an extra factor $\bigl(1+\frac{1}{M\cdot\mathrm{SNR}}\bigr)$: negligible when $M\cdot\mathrm{SNR}\gg 1$, but scaling as $1/\mathrm{SNR}^2$ in the low-SNR regime ($M\cdot\mathrm{SNR}\ll 1$).
4. **Local curvature vs. global aliasing**: CRLB evaluates *local* log-likelihood curvature around true $\theta$ and cannot detect *global* grating lobes. On a $4$-mic ULA at $d=\lambda$, $\theta=+30^\circ$ and $\theta=-30^\circ$ share identical steering vector $[1,-1,1,-1]^\top$; plugging $L_{\mathrm{snap}}=100,\ \mathrm{SNR}=10$ into Eq. (4-30) produces a small local bound $\approx 0.105^\circ$ even though no estimator can distinguish $-30^\circ$ from $+30^\circ$. Verify global manifold identifiability before quoting CRLB.

**Worked Example 4-6: Evaluating All Five Narrowband ULA CRLB Factors and Comparing Observation Budgets**

**Inputs and convention**: $M=6$-mic ULA, spacing $d=1.4\ \mathrm{cm}=0.014\ \mathrm{m}$ (physical span $7.0\ \mathrm{cm}$), $c=343\ \mathrm{m/s}$, $f=1\ \mathrm{kHz}$ ($\lambda=0.343\ \mathrm{m}$). Baseline broadside condition takes $\theta=0^\circ$ ($\cos 0^\circ=1$), $L_{\mathrm{snap}}=100$ independent snapshots, and per-sensor $\mathrm{SNR}=10\ \mathrm{dB}$; also compare $0\ \mathrm{dB}$, $20\ \mathrm{dB}$, $1000$ snapshots, and off-broadside $60^\circ$.

**Step-by-step substitution**: At $10\ \mathrm{dB}$ ($\mathrm{SNR}=10$), the five denominator factors in Eq. (4-30) are:

- **Independent snapshots**: $L_{\mathrm{snap}}=100$;
- **Linear SNR**: $\mathrm{SNR}=10$;
- **Index-moment factor**: $M(M^2-1)=6\times 35=210$;
- **Squared electrical spacing**: $(2\pi d/\lambda)^2=(0.028\pi/0.343)^2\approx 0.06577$;
- **Direction projection factor**: $\cos^2 0^\circ=1$.

Multiplying all five gives $L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta\approx 1.381\times 10^4$, so

$$\begin{aligned}
\mathrm{CRLB}(0^\circ)
&\approx\frac{6}{100\times 10\times 210\times 0.06577}\\
&\approx 4.344\times 10^{-4}\ \mathrm{rad}^2.
\end{aligned}$$

**Observation-budget comparison** (taking square root and multiplying by $180/\pi$ for degree standard-deviation floor):

| Observation Budget | Variance Floor $\mathrm{CRLB}$ ($\mathrm{rad}^2$) | Std. Dev. Floor (°) | Physical Scaling Relation |
|---|---:|---:|---|
| $100$ snapshots, $10\ \mathrm{dB}$, $0^\circ$ (baseline) | $4.344\times 10^{-4}$ | $1.19$ | Baseline condition |
| $100$ snapshots, $0\ \mathrm{dB}$, $0^\circ$ | $4.344\times 10^{-3}$ | $3.78$ | $-10\ \mathrm{dB}$ SNR scales std. dev. by $\sqrt{10}$ |
| $100$ snapshots, $20\ \mathrm{dB}$, $0^\circ$ | $4.344\times 10^{-5}$ | $0.38$ | $+10\ \mathrm{dB}$ SNR shrinks std. dev. by $1/\sqrt{10}$ |
| $1000$ snapshots, $10\ \mathrm{dB}$, $0^\circ$ | $4.344\times 10^{-5}$ | $0.38$ | $10\times$ independent snapshots algebraically equivalent to $+10\ \mathrm{dB}$ |
| $100$ snapshots, $10\ \mathrm{dB}$, $60^\circ$ | $1.738\times 10^{-3}$ | $2.39$ | $\cos^2 60^\circ=1/4$ quadruples variance and doubles std. dev. |

**Physical note and boundaries**: Raising SNR by $10\ \mathrm{dB}$ and accumulating $10\times$ independent snapshots are algebraically equivalent, yet accumulating $10\times$ stationary snapshots demands a much longer dwell window during which moving talkers may shift bearing; indoors, overlapping-frame correlation reduces effective independent snapshots, while early reflections and channel phase mismatch inject systematic bias outside this unbiased floor.

**Part 2 — Wideband dual-channel Knapp–Carter CRLB**. Continuing from the dual-channel stationary broadband Gaussian model and Whittle log-likelihood $\ell(\tau)=\mathrm{const}+2T\int_0^B\Phi_{\mathrm{ML}}(f)\operatorname{Re}\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\}\,\mathrm{d}f$ derived in §4.2, differentiating twice with respect to $\tau$ brings down $(\mathrm{j}2\pi f)^2=-4\pi^2 f^2$.

In the asymptotic Whittle model, $\mathbb{E}[\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau_0}]=|G_{12}(f)|$ at the true delay. A finite-window estimate can be biased. For two channels observing the same unit-power white source with a one-sample lag, a rectangular window of length $N$ includes only $N-1$ pairs of matching samples, so the expected normalized cross-spectrum equals $(N-1)/N$ times the population value. Taking the negative expectation of the second derivative of the asymptotic log-likelihood cancels $|G_{12}(f)|$ in $\Phi_{\mathrm{ML}}(f)$, yielding the broadband Fisher information:

$$\begin{aligned}
\mathcal I(\tau_0)
&=-\mathbb{E}\!\left[\left.\frac{\partial^2\ell}{\partial\tau^2}\right|_{\tau_0}\right]\\
&=8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f.
\end{aligned}$$

Inverting yields the Knapp–Carter broadband CRLB for any locally unbiased delay estimator:

$$\begin{aligned}
\sigma_\tau^2
&\ge\Biggl[8\pi^2 T\int_0^B f^2\\
&\qquad\times\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\Biggr]^{-1}.
\end{aligned}\tag{4-31}$$

Comparing Eq. (4-30) and Eq. (4-31) clarifies both regimes: the narrowband ULA bound scales with squared frequency $(2\pi f d/c)^2$, whereas the broadband dual-channel bound integrates frequency-squared weighting (mean-square effective bandwidth) times the coherence SNR factor $|\gamma_{12}(f)|^2/(1-|\gamma_{12}(f)|^2)$ across the band, before mapping into angular variance via the geometric Jacobian Eq. (4-12). Always check whether a cited CRLB assumes a known deterministic waveform in single-channel noise or an unknown random source across two channels (hand calculation of local Fisher information for a known-waveform single-channel model appears in [E04-15](#e04-15)).

![Figure 144 Two-source resolution threshold curves and narrowband ULA / wideband CRLB](../figures_en/fig144_resolution_threshold_crlb.png)

Figure 144 brings empirical resolution cliffs and theoretical error floors into one frame. The left panel traces resolution success rates across SNR and source separation, showing the sharp threshold beyond which super-resolution methods collapse. The right panel plots the narrowband ULA bound Eq. (4-30) alongside the wideband dual-channel bound Eq. (4-31) across SNR, aperture, and off-broadside angles, giving a hard physical benchmark for array sizing and acceptance testing.

<a name="sec-4-9"></a>

### 4.9 Chapter Exercises

This section collects all 24 reproducible exercises for Chapter 4 in their original `E04-01`–`E04-24` order. To support a progressive self-study path without changing any exercise ID or anchor, the table below groups them in place into two tiers:

| Tier | Recommended Exercises | Core Topics Covered |
|---|---|---|
| **Foundational & Core** | `E04-01`–`E04-12`, `E04-14`–`E04-16`, `E04-19`–`E04-21` | GCC-PHAT sign & subsample alignment, SRP grids & geometric/GLS solvers, MUSIC/root-MUSIC/ESPRIT mechanics, AIC/MDL, two-source resolution, local CRLB, and DP-RTF |
| **★ Advanced & Research Extensions** | `E04-13`, `E04-17`, `E04-18`, `E04-22`, `E04-23`, `E04-24` | ESPRIT basis invariance, wideband unitary/non-unitary focusing, UCA phase modes & Bessel zeros ([Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)), blind CDR screening, $\ell_1$ off-grid mismatch, and SELD $F_{20^\circ}$ coupling |

<a id="e04-01"></a>

#### E04-01: Swapping Two Recordings—How Should the Delay Change?

At $f_s=16\ \mathrm{kHz}$, construct two signals such that Microphone $1$ arrives $3$ samples later than Microphone $2$ (using leading zero-padding rather than circular shift). Run `gcc_phat` on both a single impulse and a fixed-seed broadband random sequence, then swap the two channels and recompute; also check how an all-zero silent input is handled and test the physical visible region for $d=4\ \mathrm{cm}$.

**Reference Answer**: Mic $1$ lagging by $3$ samples gives $\tau_{12}=+3/16000=+187.5\ \mu\mathrm{s}$, and swapping channels flips it to $-187.5\ \mu\mathrm{s}$ ($+3$ and $-3$ samples), with identical peak locations for impulse and broadband random inputs. An all-zero input carries no cross-spectral energy, so `gcc_phat` raises an explicit exception rather than reporting $0^\circ$.

Visible-region check: $187.5\ \mu\mathrm{s}$ corresponds to a path difference of $343\times 187.5\times 10^{-6}\approx 6.43\ \mathrm{cm}$, exceeding $d=4\ \mathrm{cm}$ ($|c\tau_{12}/d|>1$), so no real plane-wave angle exists. See noisy alignment comparisons in [Section 4.1 of the Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#41-delay-alignment-and-equal-weight-averaging-main-manifest-5-wavs-e01-01-e01-05-e04-01).

<a id="e04-02"></a>

#### E04-02: Why Can Two Sources Produce Only One Large Eigenvalue?

Take a $4$-element half-wavelength ULA ($d=\lambda/2$) with two unit-power sources at $-30^\circ$ and $+30^\circ$ and zero sensor noise. Write out the $4\times 4$ population covariance $\mathbf R_{xx}$ and compute its descending eigenvalues for (i) uncorrelated sources ($\mathbf R_{ss}=\mathbf I_2$) and (ii) completely in-phase coherent sources ($\mathbf R_{ss}=\vec 1\vec 1^\top$).

**Reference Answer**: At half-wavelength spacing, the two steering vectors at $\mp 30^\circ$ are $\vec a_1=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ and $\vec a_2=[1,+\mathrm{j},-1,-\mathrm{j}]^\top$, each with squared norm $4$ and mutually orthogonal ($\vec a_1^H\vec a_2=0$).

For uncorrelated sources, $\mathbf R_{xx}=\mathbf A\mathbf A^H$ supports eigenvalue $4$ along each orthogonal steering direction, giving descending eigenvalues $[4,4,0,0]$ (rank $2$). For completely in-phase coherent sources, the observation collapses to a single composite vector $(\vec a_1+\vec a_2)s=[2,0,-2,0]^\top s$, concentrating all squared norm into one dimension with descending eigenvalues $[8,0,0,0]$—two physical sources remain, yet the second-order covariance rank collapses to $1$.

<a id="e04-03"></a>

#### E04-03: Can MUSIC Eliminate Ambiguity Caused by Sensor Spacing?

Widen the $4$-element ULA spacing to a full wavelength $d=\lambda$, compare the steering vectors at $-30^\circ$ and $+30^\circ$, add white noise $0.1\mathbf I_4$ to the rank-$1$ population covariance of a single true source, and compute the MUSIC pseudospectrum at both candidate directions.

**Reference Answer**: At $d=\lambda$, the adjacent inter-element phase shift is $2\pi\sin(\pm 30^\circ)=\pm\pi$, and since $e^{-\mathrm{j}\pi}=e^{+\mathrm{j}\pi}=-1$, both $-30^\circ$ and $+30^\circ$ produce the **exact same steering vector** $[1,-1,1,-1]^\top$. Their noise-subspace projections vanish identically (the code floors denominators at $10^{-15}$, giving $\approx 10^{15}$ at both angles). Super-resolution improves statistical resolution only and cannot eliminate geometric spatial aliasing; disambiguation requires tighter spacing, broadband frequency fusion, or non-uniform geometry.

<a id="e04-04"></a>

#### E04-04: How Does Spatial Smoothing Restore a Two-Dimensional Signal Subspace?

Continuing E04-02's noiseless in-phase coherent two-source reception, extract two overlapping $3$-element subarrays $\{1,2,3\}$ and $\{2,3,4\}$ ($L=2,P=3$), compute the forward spatially smoothed covariance $\mathbf R_{\mathrm{sm}}$, its eigenvalues, and its aperture cost; then test whether Eq. (4-18)'s **Forward–Backward Spatial Smoothing (FBSS)** restores rank $2$ without subarray splitting ($L=1,P=4$).

**Reference Answer**: From E04-02 the composite vector is $\vec v=[2,0,-2,0]^\top$, giving subarray vectors $\vec u_1=[2,0,-2]^\top$ and $\vec u_2=[0,-2,0]^\top$. Equal-weight averaging yields

$$\begin{aligned}
\mathbf R_{\mathrm{sm}}&=\frac{1}{2}\big(\vec u_1\vec u_1^H+\vec u_2\vec u_2^H\big)\\
&=\begin{bmatrix}2&0&-2\\0&2&0\\-2&0&2\end{bmatrix}.
\end{aligned}$$

Testing orthogonal vectors $[1,0,-1]^\top,[0,1,0]^\top,[1,0,1]^\top$ gives descending eigenvalues $[4,2,0]$, successfully restoring a 2D signal subspace and 1D noise subspace at the cost of shrinking effective aperture from $3d$ to $2d$.

Under Eq. (4-18) FBSS with no splitting ($L=1,P=4$), the conjugate-reversed vector $\mathbf J\vec v^*=[0,-2,0,2]^\top$ is orthogonal to $\vec v$, so $\mathbf R_{\mathrm{fb}}=\frac{1}{2}(\vec v\vec v^H+(\mathbf J\vec v^*)(\mathbf J\vec v^*)^H)$ directly yields descending eigenvalues $[4,4,0,0]$—restoring rank $2$ while keeping the full $3d$ aperture. Note that if relative source phase happens to be $\pi/2$ so $\mathbf J\vec v^*$ aligns with $\vec v$, subarray shifting is still required.

<a id="e04-05"></a>

#### E04-05: Recomputing MDL and Testing Invalid Inputs

Recompute all four MDL scores in Worked Example 4-5 of §4.6.5 ($M=4,N=100$, eigenvalues $[9,4,1.1,0.9]$), and mentally evaluate $\hat K$ when all eigenvalues equal $[1,1,1,1]$. If all eigenvalues are multiplied by an arbitrary small positive constant $c>0$ (for example, $c=10^{-6}$), does the selected source count change? If the smallest eigenvalue equals $0$, may one silently add a tiny constant and treat the output as standard MDL?

**Reference Answer**: The four MDL scores are $171.355476, 86.437847, \mathbf{28.636055}, 34.538776$, selecting $\hat K=2$; for $[1,1,1,1]$, every mismatch term vanishes and the smallest penalty selects $\hat K=0$.

Any positive scale factor $c>0$ cancels identically inside $a_k/g_k$, leaving both scores and decision invariant; the reference [`mdl_source_count` function](../codes/chapters/ch04/core/doa.py) evaluates $\ln a_k-\ln g_k$ in log-domain with max-shift to prevent product underflow at tiny amplitudes. Zero or negative eigenvalues violate the $\sigma^2>0$ likelihood model, so the function raises an explicit error rather than silently altering the spectrum with diagonal loading.

<a id="e04-06"></a>

#### E04-06: How Does MDL Behave When Snapshots Truly Decrease?

Take a $4$-mic half-wavelength ULA with $f=1000\ \mathrm{Hz}$, $c=343\ \mathrm{m/s}$, and $d=0.1715\ \mathrm{m}$, observing two narrowband sources at $-30^\circ$ and $+30^\circ$. Compare seven statistical regimes: white-noise regimes fix per-channel variance at $1$ with independent source powers $p\in\{1,0.1\}$; the coherent regime shares one unit-power sequence across both sources; the sourceless colored-noise regime sets noise covariance $\operatorname{diag}(9,4,1,1)$.

Form $\hat{\mathbf R}_{xx}=\frac{1}{N}\mathbf X\mathbf X^H$ from zero-mean circular complex Gaussian snapshots and pass it to `mdl_source_count` over $200$ trials each (see the [MDL repeated-trial script](../codes/chapters/ch04/examples/mdl_repeated_trials.py)); verify population eigenvalues and explain all four failure mechanisms.

**Reference Answer**: At $\pm 30^\circ$ on a half-wavelength $4$-mic ULA, both steering vectors have squared norm $4$ and are orthogonal, so independent dual sources have population eigenvalues $[1+4p,1+4p,1,1]$; in-phase coherent sources collapse to rank $1$ with squared norm $8$, yielding $[9,1,1,1]$. Outcomes over $200$ trials (with two-sided $95\%$ Wilson intervals):

| Regime | $N$ | Population Eigenvalues (descending) | Counts of Output $[0,1,2,3]$ in 200 Trials | Match Rate to Physical Count; 95% CI |
|---|---:|---|---|---|
| Independent dual sources, $p=1$ | $100$ | $[5,5,1,1]$ | $[0,0,200,0]$ | 100.0%; [98.1%, 100.0%] |
| Independent dual sources, $p=1$ | $16$ | $[5,5,1,1]$ | $[4,19,163,14]$ | 81.5%; [75.5%, 86.3%] |
| Independent dual sources, $p=0.1$ | $100$ | $[1.4,1.4,1,1]$ | $[199,1,0,0]$ | 0.0%; [0.0%, 1.9%] |
| Independent dual sources, $p=0.1$ | $16$ | $[1.4,1.4,1,1]$ | $[192,7,1,0]$ | 0.5%; [0.1%, 2.8%] |
| Fully coherent dual sources, $p=1$ | $100$ | $[9,1,1,1]$ | $[0,199,1,0]$ | 0.5%; [0.1%, 2.8%] |
| Sourceless, spatially white noise | $100$ | $[1,1,1,1]$ | $[200,0,0,0]$ | 100.0%; [98.1%, 100.0%] |
| Sourceless, spatially colored noise | $100$ | $[9,4,1,1]$ | $[0,0,200,0]$ | 0.0%; [0.0%, 1.9%] |

Four distinct mechanisms emerge: (i) cutting snapshots from $100$ to $16$ causes sample-eigenvalue scatter yielding $23$ misses and $14$ overestimates; (ii) at low power $p=0.1$, likelihood gains fail to overcome the $\ln N$ penalty so nearly all trials output $0$; (iii) coherent dual sources genuinely have signal-subspace rank $1$, which MDL faithfully reports ($199/200$); (iv) sourceless colored noise breaks the flat-tail assumption and triggers $200/200$ false detections of $2$ sources.

<a id="e04-07"></a>

#### E04-07: Computing 4-Mic Subsample Delays and Separating Ideal Phasors from Actual WAVs

Using the §4.2 $4$-mic ULA at $x=0,0.04,0.08,0.12\ \mathrm{m}$ with $\theta=30^\circ$, $c=343\ \mathrm{m/s}$, and $f_s=16\ \mathrm{kHz}$ (inter-element delay $58.309\ \mu\mathrm{s}=0.932945$ samples), examine a noiseless pure tone at the sixth harmonic $f=6\times 383=2298\ \mathrm{Hz}$: by how many decibels does equal-weight averaging without alignment attenuate amplitude?

Then read the four synthetic WAVs below and compute per-sample MSE relative to the noiseless reference on steady-state window $20$–$1980\ \mathrm{ms}$ (slice `320:31680`) for unaligned versus fractionally aligned averaging.

- [Noiseless Mic 1 Reference](../codes/chapters/ch04/audio/fractional_reference.wav) | [4-Channel Raw Array Input](../codes/chapters/ch04/audio/fractional_array.wav) | [Unaligned 4-Mic Average](../codes/chapters/ch04/audio/fractional_unaligned.wav) | [Geometrically Aligned 4-Mic Average](../codes/chapters/ch04/audio/fractional_aligned.wav)

**Reference Answer**: At $f=2298\ \mathrm{Hz}$, inter-element phase shift is $\Delta\psi=2\pi f\Delta\tau\approx 0.84191\ \mathrm{rad}$. Equal-weight unaligned averaging has phasor magnitude $\frac{1}{4}|\sum_{m=0}^3 e^{\mathrm{j}m\Delta\psi}|\approx 0.607893$, a loss of $20\log_{10}(0.607893)\approx -4.32345\ \mathrm{dB}$, whereas exact alignment restores $1$ ($0\ \mathrm{dB}$).

On the $31360$-sample steady-state slice (16-bit WAV decoded by dividing by $32768$, with no gain or shift fitting), MSE relative to the noiseless reference drops from $0.004222704806$ (unaligned) to $0.000082220157$ (geometrically aligned)—over an order-of-magnitude error-power reduction. Residual error includes broadband content, linear-interpolation droop, white noise, and quantization; see [Section 7.1 of the Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#71-four-mic-fractional-alignment-and-pure-tone-vs-broadband-disambiguation-main-manifest-6-wavs-e04-07-e04-16).

**Steer delay-and-sum with the estimated direction**. Assume that the microphone coordinates are known and the source direction is unknown. Feed the four-channel WAV to the SRP-PHAT scan from §4.3 using complete $256$-sample Hann windows within `[320,16000)` with a hop of $64$ samples, scanning $-90^\circ$ to $+90^\circ$ in $1^\circ$ steps over $375$–$3000\ \mathrm{Hz}$. Substitute the peak angle into §4.2's propagation formula: for arrival delay $\hat\tau_m$ at microphone $m$ relative to Mic $1$, read $x_m[n+f_s\hat\tau_m]$ by linear interpolation and average all four channels ($\hat\tau_m<0$ means channel $m$ heard the source earlier, so pick an earlier sample from it).

Score the waveform over the $15360$ later samples in `[16320,31680)` using the clean reference only for evaluation. The scan covers $242$ frames and peaks at $+30^\circ$, with Mic $4$ arriving about $2.799$ samples ahead of Mic $1$:

| Output | Mean-square error |
|---|---:|
| Average after aligning for the estimated $+30^\circ$ | $8.13\times10^{-5}$ |
| Mic 1 alone | $4.01\times10^{-4}$ |
| Average without alignment | $4.30\times10^{-3}$ |
| Average after aligning for the reversed angle, $-30^\circ$ | $9.55\times10^{-3}$ |

Run the command below from the repository root and inspect `E04-07` → `scan_then_align`; [Chapter 5 §5.2](05_beamforming.md#sec-5-2) derives the same delay compensation and averaging in the frequency domain:

    .venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial

<a id="e04-08"></a>

#### E04-08: Independent Replication and Single-Factor Ablation of Two-Source Resolution

Compute by hand the single-mic noise variance in the $20\ \mathrm{dB}$ setting of §4.8.1 and the percentage corresponding to $99/200$; then run the [two-source resolution Monte Carlo script](../codes/chapters/ch04/doa_resolution_trials.py) with `--snapshots 400 --snr-db 20` and `--snapshots 64 --snr-db 0` to reproduce the §4.8.1 table. Perform single-factor ablations—fixing $0\ \mathrm{dB}$ while raising snapshots $64\to 400$, or fixing $64$ snapshots while raising SNR $0\to 20\ \mathrm{dB}$—to isolate what drives $8^\circ$ recovery for Capon and MUSIC.

**Reference Answer**: Two independent unit-power sources have combined power $1+1=2$, and $20\ \mathrm{dB}$ is linear ratio $100$, giving single-mic noise variance $2/100=0.02$. Scoring $99/200$ yields an observed success rate of $49.5\%$ (keeping all $101$ failures in the denominator), with two-sided $95\%$ Wilson interval $[42.6\%,56.4\%]$. Varying only snapshot count or only SNR isolates whether $8^\circ$ resolution recovery stems from reduced sample-covariance variance or a widened signal-to-noise eigen-gap.

<a id="e04-09"></a>

#### E04-09: Hand-Calculating Least-Squares ESPRIT on Two-Row Subarrays

Given the ideal single-source signal-subspace vector $\vec e=[1,\mathrm{j},-1]^\top$ on a $3$-mic half-wavelength ULA ($d=\lambda/2$), form $\vec e_1=[e_1,e_2]^\top$ and $\vec e_2=[e_2,e_3]^\top$; next perturb only the third entry to $-0.9+0.1\mathrm{j}$ to model finite-snapshot noise. Compute $\vec e_1^H\vec e_1$, $\vec e_1^H\vec e_2$, the least-squares scalar operator $\hat\Psi$ (which for a single source is its sole eigenvalue $\hat\zeta_1=\hat\Psi$), residual norm $\|\vec e_2-\vec e_1\hat\Psi\|_2$, and the inverted azimuth for both cases.

**Reference Answer**: In both cases $\vec e_1=[1,\mathrm{j}]^\top$, so $\vec e_1^H\vec e_1=2$.

- **Ideal unperturbed vector**: $\vec e_1^H\vec e_2=\mathrm{j}+(-\mathrm{j})(-1)=2\mathrm{j}$, yielding $\hat\zeta_1=\hat\Psi=+\mathrm{j}$, zero residual, and by Eq. (4-21) $\hat\theta=\arcsin((\pi/2)/\pi)=30^\circ$;
- **Perturbed third entry**: $\vec e_1^H\vec e_2=\mathrm{j}-\mathrm{j}(-0.9+0.1\mathrm{j})=0.1+1.9\mathrm{j}$, so $\hat\zeta_1=\hat\Psi=0.05+0.95\mathrm{j}$. The residual is $\vec r=\vec e_2-\vec e_1\hat\Psi=[-0.05+0.05\mathrm{j},\,0.05+0.05\mathrm{j}]^\top$ with norm $\sqrt{4\times 0.0025}=0.1$; the phase $\operatorname{atan2}(0.95,0.05)\approx 86.987^\circ$ inverts to $\arcsin(86.987^\circ/180^\circ)\approx 28.90^\circ$.

Under perturbation $|\hat\zeta_1|=|\hat\Psi|\ne 1$; swapping the subarrays to solve $\vec e_2^+\vec e_1$ changes the denominator to $\vec e_2^H\vec e_2=1.82$ (no longer the exact conjugate of $\hat\Psi$), though its argument negates cleanly so flipping the sign in Eq. (4-21) restores consistency.

<a id="e04-10"></a>

#### E04-10: Do More Microphone Pairs Yield Equally Many Independent Delays?

Three microphones observe a single point-source emission ($\tau_{ij}=t_i-t_j$), and independent pairwise peak picking yields $\vec z=[\hat\tau_{12},\hat\tau_{23},\hat\tau_{31}]^\top=[30,20,-40]^\top\ \mu\mathrm{s}$. Check loop closure and compute the least-squares closure projection; next suppose the three arrival-time errors are independent zero-mean with common standard deviation $10\ \mu\mathrm{s}$, and derive the correlation coefficient between the two Mic-1-referenced TDOA errors.

**Reference Answer**: True single-source delays around the triangle satisfy $(t_1-t_2)+(t_2-t_3)+(t_3-t_1)=0$, whereas the measurements sum to $30+20-40=+10\ \mu\mathrm{s}\ne 0$ (closure residual $10\ \mu\mathrm{s}$). Minimizing $d_1^2+d_2^2+d_3^2$ subject to $d_1+d_2+d_3=-10\ \mu\mathrm{s}$ by Cauchy–Schwarz splits the correction equally as $d_1=d_2=d_3=-10/3\ \mu\mathrm{s}$, projecting to $[26.6667,\,16.6667,\,-43.3333]^\top\ \mu\mathrm{s}$.

Differencing against common reference Mic $1$ gives $e_{21}=e_2-e_1$ and $e_{31}=e_3-e_1$, each with variance $200\ \mu\mathrm{s}^2$ and cross-covariance $\mathbb{E}[e_{21}e_{31}]=\mathbb{E}[e_1^2]=100\ \mu\mathrm{s}^2$, yielding correlation coefficient $100/200=0.5$. In general, $M$ sensors form $M(M-1)/2$ pairs yet only $M-1$ independent single-source delay DOFs ([Velasco et al., 2015, §IV](https://publications.idiap.ch/downloads/papers/2015/Velasco_IEEE_2015.pdf)).

<a id="e04-11"></a>

#### E04-11: Under Known Colored Noise, Is Whitening the Covariance Alone Enough?

On a $3$-element half-wavelength ULA ($a_m(\theta)=e^{+\mathrm{j}\pi m\sin\theta}$, $m=0,1,2$), place a $0^\circ$ target ($\vec a=[1,1,1]^\top$, power $1$) in known colored noise $\mathbf R_{nn}=\mathbf I_3+9\vec b\vec b^H$, where $\vec b=[1,\mathrm{j},-1]^\top$ is a power-$9$ interferer at $30^\circ$, giving $\mathbf R_{xx}=\vec a\vec a^H+\mathbf R_{nn}$ with $K=1$.

Write the Hermitian whitening matrix $\mathbf W$ and compare peak angles over $[-80^\circ,80^\circ]$ ($0.1^\circ$ grid) across plain MUSIC, covariance-only whitening, and joint covariance-and-steering whitening.

**Reference Answer**: $\mathbf R_{nn}$ has eigenvalue $1+9\times 3=28$ along $\vec b$, and $\mathbf R_{xx}$ has descending eigenvalues $\approx[28.369317,\,3.630683,\,1]$, so plain MUSIC is dominated by the $30^\circ$ interferer. Form the Hermitian whitening matrix $\mathbf W=\mathbf R_{nn}^{-1/2}=\mathbf I_3+(1/\sqrt{28}-1)\vec b\vec b^H/3$ (with $q=(1-1/\sqrt{28})/3\approx 0.270339$) and transform both covariance and candidate steering vectors:

$$\begin{aligned}
\mathbf W\mathbf R_{nn}\mathbf W^H&=\mathbf I_3,\\
\mathbf R'_{xx}&=\mathbf W\mathbf R_{xx}\mathbf W^H=(\mathbf W\vec a)(\mathbf W\vec a)^H+\mathbf I_3,\\
\vec a'(\theta)&=\mathbf W\vec a(\theta),\\
P'(\theta)&=\frac{1}{\|\mathbf E_n'^H\vec a'(\theta)\|_2^2}.
\end{aligned}\tag{4-32}$$

After whitening, the target direction becomes $\mathbf W\vec a=[1+\mathrm{j}q,\,1-q,\,1-\mathrm{j}q]^\top$ (squared norm $75/28$; $\mathbf R'_{xx}$ eigenvalues $[103/28\approx 3.678571,\,1,\,1]$), no longer $[1,1,1]^\top$. Comparing the three pipelines:

| Pipeline | Eigendecomposed Matrix | Test Steering Vector | Global Peak Angle | Unclipped Peak Denominator |
|---|---|---|---:|---:|
| Chain 1: Plain MUSIC (wrong white-noise assumption) | $\mathbf R_{xx}$ | $\vec a(\theta)$ | $29.1^\circ$ | $\approx 0.001054$ |
| Chain 2: Whiten covariance only, keep raw steering | $\mathbf R'_{xx}$ | $\vec a(\theta)$ | $-4.8^\circ$ | $\approx 0.070026$ |
| Chain 3: Jointly whiten covariance and steering | $\mathbf R'_{xx}$ | $\mathbf W\vec a(\theta)$ | **$0.0^\circ$** | Exact $0$ (float $<10^{-24}$) |

Whitening the covariance while testing unwhitened steering vectors $\vec a(\theta)$ introduces a $-4.8^\circ$ systematic bias; only joint left-multiplication by $\mathbf W$ recovers $0.0^\circ$ (with $\mathbf R_{nn}$ estimated from noise-only segments).

<a id="e04-12"></a>

#### E04-12: Are Direct Spatial Summation and the "Nearest Grid Point" the Same Objective?

Solve two parts: (i) for a far-field dual-mic pair with $d=0.08575\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and true source at $30^\circ$ ($\tau_{12}=125\ \mu\mathrm{s}$), hand-calculate Eq. (4-7) scores across $f_1=1000\ \mathrm{Hz}$ and $f_2=2000\ \mathrm{Hz}$ for candidates $\{-30^\circ,0^\circ,30^\circ\}$.

(ii) On Figure 14's near-field $4$-mic uniform grid, compare the highest-scoring SRP grid node against the Euclidean nearest grid node: mics sit at $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$, the true source sits at $(5.5,3.8)\ \mathrm{m}$, the $90\times 68$ grid spans $x\in[-0.5,7.0]\ \mathrm{m}$ and $y\in[-0.5,5.2]\ \mathrm{m}$, and $\sigma_\tau=1/6000\ \mathrm{s}$.

**Reference Answer**: (i) Averaging unit-modulus phase-compensated real parts across the two frequencies gives:

| Candidate Angle | Delay Error $\tau(\theta)-\tau_{12}$ | $1000\ \mathrm{Hz}$ Real Part | $2000\ \mathrm{Hz}$ Real Part | Eq. (4-7) Mean Score |
|---|---:|---:|---:|---:|
| $-30^\circ$ | $-250\ \mu\mathrm{s}$ | $\cos(-\pi/2)=0$ | $\cos(-\pi)=-1$ | $-0.5$ |
| $0^\circ$ | $-125\ \mu\mathrm{s}$ | $\cos(-\pi/4)=\sqrt2/2$ | $\cos(-\pi/2)=0$ | $\sqrt2/4\approx 0.353553$ |
| $30^\circ$ | $0\ \mu\mathrm{s}$ | $1$ | $1$ | **$1.0$** |

(ii) On Figure 14's grid, the true source lies off-grid: the **highest-scoring SRP node** sits at $(5.56741573,\,3.83880597)\ \mathrm{m}$ (score $0.981787$, Euclidean distance $0.07779\ \mathrm{m}$), whereas the **Euclidean nearest node** sits to its left at $(5.48314607,\,3.83880597)\ \mathrm{m}$ (distance only $0.04231\ \mathrm{m}$, yet score drops to $0.918963$). Because the geometric Jacobian is insensitive radially and sensitive tangentially, shifting outward along range perturbs TDOAs far less than a slight tangential offset—"best TDOA match" and "nearest Euclidean node" are distinct objectives.

<a id="e04-13"></a>

#### E04-13: Why Do ESPRIT Directions Remain Invariant Under a Change of Subspace Basis?

On a $4$-element half-wavelength ULA with dual sources at $\mp 30^\circ$ ($\mathbf D=\operatorname{diag}(-\mathrm{j},+\mathrm{j})$), form a non-orthogonal basis $\mathbf E_s=\mathbf A\mathbf T$ via invertible $\mathbf T=\begin{bmatrix}1&1\\0&1\end{bmatrix}$. Hand-calculate operator $\boldsymbol\Psi$ in Eq. (4-20) and its eigenvalues; explain why the two subarrays cannot be eigendecomposed separately; and compute the aliased principal-branch ESPRIT angle when spacing widens to $d=\lambda$ for a true source at $40^\circ$.

**Reference Answer**: With $\mathbf T^{-1}=\begin{bmatrix}1&-1\\0&1\end{bmatrix}$, similarity transformation yields the upper-triangular non-unitary operator

$$\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T=\begin{bmatrix}-\mathrm{j}&-2\mathrm{j}\\0&+\mathrm{j}\end{bmatrix}.$$

Though non-unitary, its diagonal eigenvalues remain exactly $-\mathrm{j},+\mathrm{j}$, inverting via Eq. (4-21) to $-30^\circ,+30^\circ$. Multiplying only the second subarray by an extra phase $\mathrm{j}$ (breaking shared $\mathbf T$) alters the $+30^\circ$ shift factor to $\mathrm{j}^2=-1$, jumping the angle erroneously to $\pm 90^\circ$.

At $d=\lambda$ and true $40^\circ$, inter-element phase $2\pi\sin 40^\circ>\pi$ wraps modulo $2\pi$, folding Eq. (4-21) onto the aliased angle $\theta_{\mathrm{principal}}=\arcsin(\sin 40^\circ-1)\approx -20.929098^\circ$—a geometric alias invisible to matrix condition numbers that must be prevented at array-design time.

<a id="e04-14"></a>

#### E04-14: Gauss–Newton Update on a Square 4-Mic Array and GLS for Correlated TDOAs

Four microphones form a $1\ \mathrm{m}$ square at $(0,0),(1,0),(0,1),(1,1)\ \mathrm{m}$ with Mic $1$ as reference, initialized at center $\vec p_0=(0.5,0.5)\ \mathrm{m}$:

1. **Noiseless nonlinear one-step refinement**: with true source at $(0.4,0.7)\ \mathrm{m}$, hand-calculate one undamped unweighted Gauss–Newton step via Eqs. (4-10)–(4-11) and back-substitute to check the nonlinear residual;
2. **LS vs. GLS under correlated errors**: place both true source and initial guess at $(0.5,0.5)\ \mathrm{m}$, with independent per-mic range-measurement errors of equal standard deviation $\sigma=0.01\ \mathrm{m}$, yielding reference-correlated covariance $\mathbf C=\sigma^2(\mathbf I_3+\vec 1\vec 1^\top)$. For measured residual $\vec z=[0.02,-0.01,0.03]^\top\ \mathrm{m}$, compare unweighted LS and Generalized Least Squares (GLS) one-step updates and population error covariances.

**Reference Answer**: At center $\vec p_0=(0.5,0.5)\ \mathrm{m}$, the four unit line-of-sight vectors are $[\pm 1,\pm 1]^\top/\sqrt 2$, yielding Jacobian $\mathbf J=-\sqrt 2\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}$ from Eq. (4-11) and normal matrix $\mathbf J^\top\mathbf J=\begin{bmatrix}4&2\\2&4\end{bmatrix}$.

1. **One-step Gauss–Newton**: True range differences are $\vec z\approx[0.11572867,-0.30622577,-0.13540538]^\top\ \mathrm{m}$ (initial residual norm $0.35426257\ \mathrm{m}$), yielding $\Delta\vec p=(\mathbf J^\top\mathbf J)^{-1}\mathbf J^\top\vec z\approx[-0.09481777,\,0.20354908]^\top\ \mathrm{m}$ and $\vec p_1\approx(0.40518223,0.70354908)\ \mathrm{m}$, reducing the nonlinear residual norm to $0.01392751\ \mathrm{m}$.
2. **Correlated-error GLS and Gauss–Markov optimality**: Using $\mathbf C^{-1}=\sigma^{-2}(\mathbf I_3-\tfrac{1}{4}\vec 1\vec 1^\top)$ and information matrix $\mathbf H=\mathbf J^\top\mathbf C^{-1}\mathbf J$, the closed-form GLS gain and population covariance are

$$\begin{aligned}
\mathbf G&=\mathbf H^{-1}\mathbf J^\top\mathbf C^{-1}\\
&=\frac{1}{\sqrt 2}\begin{bmatrix}-1/2&1/2&-1/2\\1/2&-1/2&-1/2\end{bmatrix},\\
\widehat{\Delta\vec p}_{\mathrm{GLS}}&=\mathbf G\vec z,\qquad
\mathbf V_{\mathrm{GLS}}=\mathbf H^{-1}=\frac{\sigma^2}{2}\mathbf I_2.
\end{aligned}\tag{4-33}$$

Comparing against the unweighted gain matrix

$$\begin{aligned}
\mathbf L&=(\mathbf J^\top\mathbf J)^{-1}\mathbf J^\top\\
&=\frac{1}{\sqrt 2}\begin{bmatrix}-2/3&1/3&-1/3\\1/3&-2/3&-1/3\end{bmatrix}
\end{aligned}$$

evaluated on $\vec z$:

| Estimator | $\Delta p_x\ (\mathrm{m})$ | $\Delta p_y\ (\mathrm{m})$ | Updated Coordinate $(\mathrm{m})$ | Single-Sample Squared Error $(\mathrm{m}^2)$ |
|---|---:|---:|---|---:|
| Unweighted LS | $-0.018856181$ | $+0.002357023$ | $(0.481143819,\,0.502357023)$ | $0.000361111$ |
| Weighted GLS | $-0.021213203$ | $0.000000000$ | $(0.478786797,\,0.500000000)$ | $0.000450000$ |

Although GLS has slightly larger squared error on this particular realization, the population covariance difference satisfies

$$\operatorname{Cov}_{\mathrm{LS}}-\operatorname{Cov}_{\mathrm{GLS}}
=\frac{\sigma^2}{18}\begin{bmatrix}1&1\\1&1\end{bmatrix}\succeq\mathbf 0,$$

proving that GLS achieves strictly smaller long-run variance—do not judge Gauss–Markov statistical optimality from a single draw.

<a id="e04-15"></a>

#### E04-15: Computing a Local Delay CRLB Once the Full Model Is Specified

A single channel observes an $8$-sample real sequence ($n=0,\ldots,7$, $f_s=8000\ \mathrm{Hz}$): known cosine $s[n;\tau]=\cos[2\pi f_0(n/f_s-\tau)]$ ($f_0=1000\ \mathrm{Hz}$) plus i.i.d. real white Gaussian noise $\epsilon[n]\sim\mathcal N(0,0.01)$. Derive the Fisher information and local standard-deviation lower bound around $\tau_0=0$, and distinguish it from global integer-period ambiguity.

**Reference Answer**: Differentiating the log-likelihood $\ell(\tau)=-\frac{1}{2\sigma^2}\sum_{n=0}^7(y[n]-s[n;\tau])^2$ and taking the squared expectation gives Fisher information and local CRLB:

$$\begin{aligned}
\mathcal I(\tau)&=\frac{1}{\sigma^2}\sum_{n=0}^7\big(s'[n;\tau]\big)^2,\\
\operatorname{var}(\hat\tau)&\ge\mathcal I(\tau)^{-1}.
\end{aligned}\tag{4-34}$$

At $\tau_0=0$, $s'[n;0]=2\pi(1000)\sin(\pi n/4)$; since $\sum_{n=0}^7\sin^2(\pi n/4)=4$, we obtain $\mathcal I(0)=4(2000\pi)^2/0.01\approx 1.579136704\times 10^{10}\ \mathrm{s}^{-2}$, local variance lower bound $\approx 6.332574\times 10^{-11}\ \mathrm{s}^2$, and local standard-deviation lower bound $\approx 7.957747\ \mu\mathrm{s}$. Distinguish local from global: a $1000\ \mathrm{Hz}$ cosine repeats identically every $1\ \mathrm{ms}$, so the CRLB characterizes only local curvature at the true peak and does not eliminate global periodic ambiguity.

<a id="e04-16"></a>

#### E04-16: Can Broadband Resolve Two Identical Pure-Tone Delay Candidates?

Two microphones spaced by $d=0.20\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$, $f_s=16\ \mathrm{kHz}$, visible region $\pm 9.329446$ samples) observe true delay $l=+2$ samples ($+125\ \mu\mathrm{s}\leftrightarrow +12.378863^\circ$) versus a second visible-region candidate $l=-6$ samples ($-40.025240^\circ$). On the unwindowed steady-state integer-period slice `8192:9216` ($1024$ samples), compare active-bin PHAT scores across the two synthetic stereo WAVs below:

- [Pure 2 kHz Dual-Channel](../codes/chapters/ch04/audio/doa_ambiguity_tone.wav) (only $k=128$ active) | [Broadband Multi-Sine Dual-Channel](../codes/chapters/ch04/audio/doa_ambiguity_broadband.wav) ($365$ active bins $k=20\ldots 384$)

**Reference Answer**: At $16\ \mathrm{kHz}$, a $2\ \mathrm{kHz}$ tone has an exact period of $8$ samples, so $l=-6$ differs from true $l=+2$ by one full cycle ($2\pi$ phase) and both candidates score $1$ on the pure tone.

On the broadband multi-sine, all $365$ bins sum coherently to $+1$ at $l=+2$, whereas at the $8$-sample-shifted candidate $l=-6$ they cancel across $\cos(2\pi k/128)$, dropping consistently to $-0.044266776$ in both float and 16-bit WAV readback and eliminating single-frequency cycle ambiguity. See [Section 7.1 of the Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#71-four-mic-fractional-alignment-and-pure-tone-vs-broadband-disambiguation-main-manifest-6-wavs-e04-07-e04-16).

<a id="e04-17"></a>

#### E04-17: If Steering Vectors Align Exactly, Does Focused Noise Stay White?

Recompute the exact $2\times 2$ example behind Figure 48 in §4.6.3: two microphones observe a broadside single source with identical steering vector $\vec a=[1,1]^\top$ and single-frequency covariance $\mathbf R_{xx}=\vec a\vec a^H+\mathbf I_2=\begin{bmatrix}2&1\\1&2\end{bmatrix}$ at two frequencies.

Taking $\mathbf T_1=\mathbf I_2$ and non-unitary $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$, verify $\mathbf T_2\vec a=\vec a$, hand-calculate Eq. (4-24)'s focused total covariance $\mathbf R_{xx,f}$, noise covariance $\mathbf R_{nn,f}$, and principal eigenvector, then construct whitening matrix $\mathbf W$ to restore the true ordering.

**Reference Answer**: Direct check confirms $\mathbf T_2\vec a=[1,1]^\top=\vec a$ (signal steering preserved identically), yet along the orthogonal direction $\vec q=[1,-1]^\top$ we get $\mathbf T_2\vec q=3\vec q$ ($9\times$ noise power gain). Substituting into Eq. (4-24) gives

$$\begin{aligned}
\mathbf R_{nn,f}&=\frac{1}{2}(\mathbf I_2+\mathbf T_2\mathbf T_2^H)=\begin{bmatrix}3&-2\\-2&3\end{bmatrix},\\
\mathbf R_{xx,f}&=\vec a\vec a^H+\mathbf R_{nn,f}=\begin{bmatrix}4&-1\\-1&4\end{bmatrix}.
\end{aligned}$$

Checking $\mathbf R_{xx,f}\vec q=5\vec q$ versus $\mathbf R_{xx,f}\vec a=3\vec a$: the largest eigenvalue $5$ comes from the pure-noise orthogonal axis amplified by non-unitary focusing, inverting the signal and noise axes in plain MUSIC.

Setting orthogonal projectors $\mathbf P_a=\vec a\vec a^H/2$, $\mathbf P_q=\vec q\vec q^H/2$, and joint whitening matrix $\mathbf W=\mathbf P_a+\frac{1}{\sqrt 5}\mathbf P_q$ verifies $\mathbf W\mathbf R_{nn,f}\mathbf W^H=\mathbf I_2$ and $\mathbf W\mathbf R_{xx,f}\mathbf W^H=\vec a\vec a^H+\mathbf I_2$, restoring descending eigenvalues $[3,1]$ along $\vec a,\vec q$ in exact match with Figure 48.

<a id="e04-18"></a>

#### E04-18: Can Cross-Frequency Averaging After Unitary Focusing Restore Rank 2 for Coherent Sources?

Recompute the $4$-mic dual-frequency model behind Figure 49 in §4.6.3: take $d=0.1715\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and $f_s=16\ \mathrm{kHz}$, with coherent sources at $\mp 30^\circ$, Source 2 strictly delayed by $4$ samples ($0.25\ \mathrm{ms}$) relative to Source 1, operating at $f_1=1\ \mathrm{kHz}$ and $f_3=3\ \mathrm{kHz}$. Hand-calculate the cross-frequency averaged phasor-covariance eigenvalues before and after unitary row-permutation focusing $\mathbf P$ (row order `[0,3,2,1]`), and cross-check float versus 16-bit WAV readback on the synthetic WAVs (window `2400:29600`).

- [Source 1 Reference](../codes/chapters/ch04/focus_audio/focus_reference.wav) | [Delayed Source 2 Copy](../codes/chapters/ch04/focus_audio/focus_delayed_source.wav) | [Raw 4-Channel Array](../codes/chapters/ch04/focus_audio/focus_array.wav) | [Known-Component Unitary Focused 4-Channel](../codes/chapters/ch04/focus_audio/focus_known_focused.wav)

**Reference Answer**: The $4$-sample delay yields complex source ratios $q_1=-\mathrm{j}$ at $1\ \mathrm{kHz}$ and $q_3=+\mathrm{j}$ at $3\ \mathrm{kHz}$. Denoting $1\ \mathrm{kHz}$ steering vectors $\vec a_-=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ and $\vec a_+=\vec a_-^*$, the two steering vectors swap at $3\ \mathrm{kHz}$, so received phasors obey $\vec v_1=\vec a_--\mathrm{j}\vec a_+$ and $\vec v_3=\vec a_++\mathrm{j}\vec a_-=+\mathrm{j}\vec v_1$.

Unfocused averaging sums identical rank-$1$ outer products, keeping descending eigenvalues $[8,0,0,0]$ (rank $1$). Applying unitary permutation $\mathbf P$ with $\mathbf P\vec a_\pm=\vec a_\mp$ gives $\vec v_3'=\mathbf P\vec v_3=\vec a_-+\mathrm{j}\vec a_+$ (orthogonal to $\vec v_1$), canceling off-diagonal coherence identically upon cross-frequency averaging:

$$\begin{aligned}
\overline{\mathbf R}_{ss}&=\tfrac12(\mathbf R_{ss,1}+\mathbf R_{ss,3})=\mathbf I_2,\\
\mathbf R_{xx,\mathrm{avg}}&=\tfrac12\big(\vec v_1\vec v_1^H+\vec v_3'(\vec v_3')^H\big)\\
&=\mathbf A_1\mathbf A_1^H,
\end{aligned}\tag{4-35}$$

restoring descending eigenvalues $[4,4,0,0]$ (rank $2$). Least-squares phasor projection on the $27200$-sample steady-state window confirms (full parameters in the [dedicated focus-audio manifest](../codes/chapters/ch04/focus_audio/MANIFEST.json)):

| Audio File and Window | Float Waveform Positive Eigenvalues | 16-Bit WAV Readback Positive Eigenvalues | Numerical Rank |
|---|---|---|---:|
| Raw 4-channel, steady-state two-frequency average | $8.000000000$ | $8.000267686$ | $1$ |
| Known-component unitary focused 4-channel, same window | $4.000000000,\ 4.000000000$ | $4.000133843,\ 4.000283980$ | $2$ |

<a id="e04-19"></a>

#### E04-19: Which Roots of the 3-Mic root-MUSIC Polynomial Represent True Directions?

Using Worked Example 4-4's $3$-element half-wavelength ULA with true source at $0^\circ$, noiseless projector $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$, and $z=e^{+\mathrm{j}\pi\sin\theta}$, write the quartic root-MUSIC polynomial $p(z)$ from Eq. (4-19), factor it analytically to find all four roots, and distinguish true source roots from spurious noise roots.

**Reference Answer**: Diagonal sums give $c_0=2$, $c_{\pm 1}=-2/3$, and $c_{\pm 2}=-1/3$; multiplying through by $z^2$ factors cleanly as

$$p(z)=\sum_{r=-2}^2 c_r z^{r+2}=-\frac{1}{3}(z-1)^2(z^2+4z+1).\tag{4-36}$$

The four roots are the unit-circle double root $z_{1,2}=1$ plus the reciprocal real pair $z_{3,4}=-2\pm\sqrt 3$ ($\approx -0.267949$ and $-3.732051$). Given $K=1$, selecting the root in $|z|\le 1$ closest to the unit circle picks $z=1\Rightarrow\hat\theta=\arcsin(0/\pi)=0^\circ$, whereas the interior real root $-2+\sqrt 3\approx -0.268$ lies far off the unit circle and is an extraneous algebraic root from the $M-K=2$ noise DOFs—do not mistake it for a second source (floating-point root finders perturb exact double roots by $\sim 10^{-8}$, so verify residuals by back-substitution).

<a id="e04-20"></a>

#### E04-20: Coherence Magnitude Equals 1—Why Does the MUSIC Peak Still Deviate from the Direct Path?

A single source arrives at a half-wavelength dual-mic array ($f=4\ \mathrm{kHz}$, $d=0.042875\ \mathrm{m}$) via equal-amplitude in-phase $0^\circ$ direct sound ($\vec a=[1,1]^\top$) and $30^\circ$ specular reflection ($\vec b=[1,\mathrm{j}]^\top$), forming composite manifold $\vec v=\vec a+\vec b=[2,1+\mathrm{j}]^\top$. Find the noiseless covariance rank, inter-channel coherence magnitude, eigenvalue ratio after adding virtual $0.1\mathbf I_2$ white noise, and single-source MUSIC false-peak angle; cross-check the synthetic WAVs (parameters in the [reflection-experiment audio manifest](../codes/chapters/ch04/reflection_audio/MANIFEST.json)):

- [Common Source Reference](../codes/chapters/ch04/reflection_audio/reflection_reference.wav) | [Direct-Only Dual-Mic](../codes/chapters/ch04/reflection_audio/reflection_direct.wav) | [Known Reflection Component](../codes/chapters/ch04/reflection_audio/reflection_component.wav) | [Direct + Reflection Mixture](../codes/chapters/ch04/reflection_audio/reflection_mixed.wav)

**Reference Answer**: The noiseless covariance $\mathbf R_{xx,0}=\vec v\vec v^H=\begin{bmatrix}4&2-2\mathrm{j}\\2+2\mathrm{j}&2\end{bmatrix}$ has strict rank $1$ (eigenvalues $[6,0]$) and unit coherence magnitude $\gamma_{12}=\sqrt 8/\sqrt 8=1$; adding virtual $0.1\mathbf I_2$ white noise gives descending eigenvalues $[6.1,\,0.1]$ with eigenvalue ratio $61$. Writing $\psi=\pi\sin\theta$, the single-source noise projector $\mathbf Q=\mathbf I_2-\vec v\vec v^H/6$ yields denominator and peak pseudospectrum:

$$\begin{aligned}
E(\psi)&=\vec a^H(\theta)\mathbf Q\vec a(\theta)=1-\tfrac{2\sqrt 2}{3}\cos(\psi-\pi/4),\\
E_{\min}&=1-\tfrac{2\sqrt 2}{3}\approx 0.057191,\qquad
P_{\max}=9+6\sqrt 2\approx 17.485281.
\end{aligned}\tag{4-37}$$

The minimum lands at $\psi=\pi/4\Rightarrow\hat\theta=\arcsin(1/4)\approx 14.477512^\circ$ (pseudospectrum $17.49$), while true $0^\circ$ and $30^\circ$ both score just $3.0$. Because two-path interference bends the channel amplitude ratio to $1/\sqrt 2\ne 1$ off the constant-modulus plane-wave manifold, the peak is finite and pulled away from the direct path—proving that single-frequency "rank $1$ and coherence $1$" does not rule out strong early reflections (also distinguish rank-$1$ single-frequency complex phasor covariance from rank-$2$ real time-domain cosine second moments).

<a id="e04-21"></a>

#### E04-21: Recovering the Leading CTF Coefficient Ratio via Cross-Relation

At a fixed STFT frequency bin, set two 2-tap frame-domain CTFs $[a_0,a_1]=[1,1/2]$ and $[b_0,b_1]=[1+\mathrm{j},1/4-\mathrm{j}/2]$, driven by unknown source frames $[1,0,0,1]$ at $p=0,1,2,3$ ($0$ elsewhere). Assemble the $3\times 3$ system Eq. (4-26) across $p=1,2,3$ to solve for leading ratio $g_0=b_0/a_0$, compare with the full-response ratio $B(\omega)/A(\omega)$ at modulation frequency $\omega=\pi/2\ \mathrm{rad/frame}$, and inspect the design-matrix rank for a constant-envelope stationary complex exponential source $s_p=e^{+\mathrm{j}\omega p}$.

**Reference Answer**: Retaining full tail frame $p=4$, the five frames are $x=[1,1/2,0,1,1/2]$ and $y=[1+\mathrm{j},1/4-\mathrm{j}/2,0,1+\mathrm{j},1/4-\mathrm{j}/2]$. Stacking $p=1,2,3$ forms a full-rank linear system ($\det\mathbf Z=-1/4-\mathrm{j}\ne 0$, condition number $\approx 3.340248$):

$$\begin{aligned}
\mathbf Z&=\begin{bmatrix}\tfrac12&1&1+\mathrm{j}\\0&\tfrac12&\tfrac14-\tfrac12\mathrm{j}\\1&0&0\end{bmatrix},\\
\vec y&=\begin{bmatrix}\tfrac14-\tfrac12\mathrm{j}\\0\\1+\mathrm{j}\end{bmatrix},\qquad
\mathbf Z\vec g=\vec y.
\end{aligned}\tag{4-38}$$

Row $3$ directly gives the direct-path ratio $g_0=1+\mathrm{j}$ (exact phase $45^\circ$), and back-substitution recovers $g_2=-1/2$ and $g_1=1/4-\mathrm{j}/2$, cleanly separating the reflection tap. By contrast, the overall two-tap ratio $B(\pi/2)/A(\pi/2)=[(1+\mathrm{j})+(1/4-\mathrm{j}/2)(-\mathrm{j})]/[1-\mathrm{j}/2]=0.1+0.8\mathrm{j}$ shifts phase to $82.875^\circ$.

If the source degenerates to a stationary constant-envelope exponential $s_p=e^{+\mathrm{j}\omega p}$, adjacent frames are proportional and the design matrix has rank $1$ regardless of frame count—showing that a stationary single exponential lacks sufficient excitation. Full column rank of the observation design, rather than mandatory amplitude-envelope variation, is the required condition.

<a id="e04-22"></a>

#### E04-22: How Circular-Array Phase-Mode Transformation Produces Vandermonde ESPRIT

Consider an open UCA of radius $r=0.04\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$) at $\kappa r=1.0$ ($f\approx 1364.75\ \mathrm{Hz}$) with noiseless population covariance for a single source at $\theta=30^\circ$ ($\varphi=60^\circ$). Compute radial equalization weights $w_0,w_{\pm 1}$ for first-order modes $n\in\{-1,0,+1\}$ from Eq. (4-23), compare closed-form phase-mode ESPRIT azimuth bias for $M=8$ versus $M=4$, and find the first two cylindrical-Bessel singular zero frequencies of this open circular array.

**Reference Answer**: Power series give $J_0(1)\approx 0.765198$ and $J_1(1)\approx 0.440051$, so $w_0=1/J_0(1)\approx 1.306852$. For $n=\pm 1$, the negative-order Bessel symmetry $J_{-1}(x)=-J_1(x)$ and $\mathrm{j}^{-1}=-\mathrm{j}$ cancel their two minus signs, giving $w_{-1}=w_{+1}=1/(\mathrm{j}J_1(1))\approx -2.272466\mathrm{j}$.

Checking leading circular wrap-around aliases $|J_7(1)|\approx 1.50\times 10^{-6}$ and $|J_3(1)|\approx 1.956\times 10^{-2}$:

| UCA Elements $M$ | Leading Coupled Order $n-M$ ($n=+1$) | Aliasing Ratio $\lvert J_{n-M}/J_1\rvert$ | Phase-Mode Output $\hat\theta$ | Absolute Bias $\lvert\hat\theta-30^\circ\rvert$ |
|---:|---:|---:|---:|---:|
| $8$ | $-7$ | $3.41\times 10^{-6}$ | $29.999830^\circ$ | $1.70\times 10^{-4}\,^\circ$ |
| $4$ | $-3$ | $4.45\times 10^{-2}$ | $32.184900^\circ$ | **$2.184900^\circ$** |

For $M=8>2\kappa r+2$, error is below $2\times 10^{-4}\,^\circ$; dropping to $M=4$ introduces $+2.18^\circ$ deterministic bias from $\ell=-3$ aliasing even on the noiseless population covariance. The first two open-circle Bessel zeros $z_{0,1}\approx 2.404826$ and $z_{1,1}\approx 3.831706$ occur at $f_{0,1}\approx 3281.99\ \mathrm{Hz}$ and $f_{1,1}\approx 5229.33\ \mathrm{Hz}$, requiring a rigid baffle or frequency avoidance (pure-NumPy core in the [circular phase-mode and CDR module](../codes/chapters/ch04/core/uca_cdr.py)).

<a id="e04-23"></a>

#### E04-23: Closed-Form Reverberation Screening via Dual-Mic Direction-Free CDR

Under §4.6.4's dual-mic blind Coherent-to-Diffuse Ratio model ([Schwarz and Kellermann, *IEEE/ACM TASLP*, 2015, Eq. (25)](https://doi.org/10.1109/TASLP.2015.2418571)): starting from $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$, set $u=1/\gamma$ and use $|\Gamma_s|^2=1$ to derive Eq. (4-27); verify with exact rationals at $\Gamma_n=1/2$, $\Gamma_s=\mathrm{j}$, true $\gamma=2$; and check the three boundaries of pure diffuse reverberation, high coherence ($\Gamma_x=0.999\mathrm{j}$), and the DC limit ($\Gamma_n=1$).

**Reference Answer**: Rearranging yields $\Gamma_s=\Gamma_x+u(\Gamma_x-\Gamma_n)$; taking squared moduli with $\Gamma_n\in\mathbb R$ yields quadratic $au^2+2bu+c_0=0$ (coefficients in Eq. (4-27)). When $\Gamma_x\ne\Gamma_n$ and $|\Gamma_x|<1$, we have $a>0$, $c_0<0$, and $b^2-ac_0>b^2$. The unique positive root is $u=(-b+\sqrt{b^2-ac_0})/a$. Taking its reciprocal and rationalizing the denominator gives Eq. (4-27).

Substituting $\Gamma_n=1/2,\Gamma_s=\mathrm{j},\gamma=2$ gives $\Gamma_x=(2\mathrm{j}+1/2)/3=\frac{1}{6}+\frac{2}{3}\mathrm{j}$, $|\Gamma_x|^2=17/36$, and $\Gamma_x-\Gamma_n=-\frac{1}{3}+\frac{2}{3}\mathrm{j}$, whence

$$\begin{aligned}
a&=\frac{20}{36},\qquad b=\frac{14}{36},\qquad c_0=-\frac{19}{36},\\
\sqrt{b^2-ac_0}&=\frac{24}{36},\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{14+24}{19}=\mathbf{2},
\end{aligned}$$

with reliability weight $w_{\mathrm{CDR}}=2/3$. Check three boundary cases.

1. Pure diffuse noise $\Gamma_x=\Gamma_n=1/2$ gives $a=b=0,c_0=-3/4$ and no finite $u$. The mixture model gives $\widehat{\mathrm{CDR}}=0,w_{\mathrm{CDR}}=0$.
2. Strong direct sound $\Gamma_x=0.999\mathrm{j}$ yields $\widehat{\mathrm{CDR}}\approx 999.125$. At $|\Gamma_x|=1$ with $|\Gamma_n|<1$, all the observed power is coherent, so CDR tends to infinity and $w_{\mathrm{CDR}}\to1$.
3. At DC, $\Gamma_n=\Gamma_s=1$ for every plane-wave direction and the mixing ratio cannot be recovered. `cdr_nodir` rejects $|\Gamma_n|\ge 1-\epsilon$.

<a id="e04-24"></a>

#### E04-24: Off-Grid Basis Mismatch in $\ell_1$ Sparse DOA and SELD Location-Dependent $F_{20^\circ}$ Coupling

Verify two modern localization boundaries from §4.7 quantitatively using `exercise_04_24` in the [Chapter 4 experiment suite](../codes/chapters/ch04/chapter04_experiments.py):

1. **Off-Grid Basis Mismatch**: Consider an $M=8$ half-wavelength ULA ($d=\lambda/2$) with a coarse $5^\circ$ angular dictionary $\mathcal G=\{-60^\circ,-55^\circ,\ldots,+60^\circ\}$ containing $N_g=25$ unit-norm steering columns $\vec\phi(\theta)=\frac{1}{\sqrt{8}}[1,e^{\mathrm{j}\pi\sin\theta},\ldots,e^{\mathrm{j}7\pi\sin\theta}]^\top$.

    For a single noiseless unit-amplitude source placed **on-grid** at $\theta_{\mathrm{on}}=10.0^\circ$ versus **off-grid** at $\theta_{\mathrm{off}}=12.5^\circ$ (midway between $10^\circ$ and $15^\circ$), solve complex LASSO $\min_{\vec s\in\mathbb C^{25}}\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1$ using deterministic complex proximal soft-thresholding (ISTA, [Appendix C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3)) with $\mu=0.02$, fixed step $\alpha=1/\|\boldsymbol\Phi\|_2^2$, and $1500$ iterations from $\vec s^{(0)}=\vec 0$.

    Compare three metrics: (a) recovered support sparsity ($|s_g|>10^{-6}$); (b) peak weight versus energy leaked across the adjacent $10^\circ$ and $15^\circ$ grid atoms; and (c) relative fitting residual $\|\vec y-\boldsymbol\Phi\vec s\|_2/\|\vec y\|_2$ and spurious sidelobe leakage.

2. **SELD Location-Dependent $F_{20^\circ}$ Coupling**: Given $N_{\mathrm{ref}}=4$ ground-truth sound events whose predicted event classes all match ground truth, with DOA errors $[5^\circ,12^\circ,19^\circ,24^\circ]$ under the standard DCASE SELD spatial threshold $T_{\mathrm{DOA}}=20^\circ$.

    Under location-dependent event detection, a class-matched prediction exceeding $20^\circ$ counts simultaneously as $1$ false negative $\mathrm{FN}_{20^\circ}$ and $1$ false positive $\mathrm{FP}_{20^\circ}$. Compute location-dependent $F_{20^\circ}=\frac{2\,\mathrm{TP}_{20^\circ}}{2\,\mathrm{TP}_{20^\circ}+\mathrm{FP}_{20^\circ}+\mathrm{FN}_{20^\circ}}$, class-dependent localization recall $LR_{\mathrm{CD}}$, and mean localization error $LE_{\mathrm{CD}}$; then compare the metric shift when the 4th event's error improves from $24^\circ$ to $18^\circ$.

**Reference Answer**:

1. **On-Grid vs. Off-Grid ISTA Comparison**: The dictionary has squared spectral norm $L=\|\boldsymbol\Phi\|_2^2\approx 4.112507$ and step size $\alpha\approx 0.243161$; after $1500$ iterations, both active and inactive KKT residuals are below $10^{-15}$, certifying the exact global convex optimum:

| True Source Angle | Support Size | Peak Angle & Weight | $10^\circ / 15^\circ$ Energy Share | Spurious Sidelobe Atoms (Angle & Weight) | $\lVert\vec s\rVert_1$ | Relative Residual $\lVert\vec y-\boldsymbol\Phi\vec s\rVert_2/\lVert\vec y\rVert_2$ |
|---|---:|---:|---:|---|---:|---:|
| On-grid $10.0^\circ$ | $1$ | $10^\circ$: $0.980000$ ($100.00\%$) | $100.00\%$ / $0.00\%$ | None ($0$, $0.00\%$) | $0.980000$ | $0.020000$ |
| Off-grid $12.5^\circ$ | $4$ | $15^\circ$: $0.515831$ ($50.90\%$) | $49.06\%$ / $50.90\%$ | $-5^\circ$ ($0.010330$), $+30^\circ$ ($0.010922$) | $1.043479$ | $0.034898$ |

On-grid, $\vec y=\vec\phi(10^\circ)$ aligns with one dictionary atom, so the analytical KKT optimum puts all weight on $s_{10^\circ}=1-\mu=0.980000$, achieves relative residual $\mu=0.020000$, and produces zero sidelobe leakage.

Off-grid at $12.5^\circ$, support expands from $1$ to $4$: the main energy splits across adjacent atoms $10^\circ$ ($|s|=0.506397$, $49.06\%$ of $\|\vec s\|_2^2$) and $15^\circ$ ($|s|=0.515831$, $50.90\%$); because $\sin\theta$ is concave, $12.5^\circ$ lies slightly closer to $15^\circ$ in spatial frequency (correlation $0.954101>0.953217$), nearly halving peak weight.

Meanwhile, $2$ spurious sidelobe atoms emerge at $-5^\circ$ and $+30^\circ$ ($2.04\%$ of $\ell_1$ weight, $0.0432\%$ of $\ell_2^2$ energy), the relative residual jumps to $0.034898$ ($1.745\times$ on-grid), and $\|\vec s\|_1$ inflates to $1.043479>1$. This quantifies directly why §4.7 introduces gridless continuous-parameter estimators (FRIDA and atomic norm).

2. **SELD Spatial-Threshold Coupling**: Before refinement, $3$ of the errors $[5^\circ,12^\circ,19^\circ,24^\circ]$ satisfy $\le 20^\circ$ while the 4th ($24^\circ>20^\circ$) incurs both $1$ false negative and $1$ false positive, giving $\mathrm{TP}_{20^\circ}=3$, $\mathrm{FP}_{20^\circ}=1$, $\mathrm{FN}_{20^\circ}=1$, and

$$\begin{aligned}
F_{20^\circ} &= \frac{2\times 3}{2\times 3+1+1}=\frac{6}{8}=75.0\%,\qquad
LR_{\mathrm{CD}}=\frac{4}{4}=100.0\%,\\
LE_{\mathrm{CD}} &= \frac{5^\circ+12^\circ+19^\circ+24^\circ}{4}=15.0^\circ.
\end{aligned}$$

Reducing only the 4th event's error by $6^\circ$ from $24^\circ$ to $18^\circ$ brings all $4$ predictions inside the gate ($\mathrm{TP}_{20^\circ}=4$, $\mathrm{FP}_{20^\circ}=0$, $\mathrm{FN}_{20^\circ}=0$).

Mean error $LE_{\mathrm{CD}}$ improves by just $1.5^\circ$ to $13.5^\circ$ and $LR_{\mathrm{CD}}$ stays $100.0\%$, yet location-dependent $F_{20^\circ}$ jumps by $+25.0$ percentage points to $100.0\%$—showing why a single event crossing the hard $20^\circ$ gate penalizes precision and recall simultaneously, and why SELD evaluations must interpret $F_{20^\circ}$ alongside $LE_{\mathrm{CD}}$ and $LR_{\mathrm{CD}}$.

---

> 📄 Page Info: 13 figures | [Back to Overview](00_overview.md)
