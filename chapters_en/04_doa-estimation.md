🌐 [简体中文](../chapters/04_doa-estimation.md) ｜ **English**

> Chapter 4 · [Overview](00_overview.md) | Previous: [Chapter 3](03_array-geometry.md) | Next: [Chapter 5](05_beamforming.md) · Math Prep: [Chapter 0 Gate 2A](00_math-foundations.md#sec-0-3)

---

## 4. Sound Source Localization (Direction of Arrival, DOA)

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should scan the Figure 192 algorithm roadmap and clock-hand intuition below, then follow **Track 1 Core Backbone** (`§4.1` → `§4.2` → `§4.3` → `§4.4` → `§4.5` → `§4.6.1` → `§4.6.5` → `§4.8`). **Speech or DSP engineers** can jump directly to [§4.2 GCC-PHAT deadbands and DRR](#sec-4-2), [§4.6.1 spatial smoothing for coherent multipath](#sec-4-6-1), and [§4.8 resolution thresholds and CRLB](#sec-4-8).
> - **Three Time Tiers**: **Skim 25 min** (study Figure 192 and grasp GCC/SRP-PHAT, Capon, and MUSIC trade-offs) | **Deep Read 85 min** (work the two-bin PHAT, two-face spatial smoothing, and AIC/MDL examples by hand) | **Hands-On 120 min** (run Toys 04/05 and solve core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 3](03_array-geometry.md) array coordinates and manifolds. This chapter develops all four localization families—pairwise TDOA, multi-pair SRP, adaptive scanning, and subspace super-resolution—together with CRLB precision floors. [Chapter 5](05_beamforming.md) next feeds these DOAs into beamformers for speech extraction, while [Chapter 9](09_source-tracking.md) links single-frame bearings into continuous tracks.

### Chapter Navigation: Takeaways, Prerequisites, and a 30-Second Intuition Hook

**1. Chapter Goals and Dual-Track Reading Pace.** Sound source localization starts by separating two distinct tasks: finding a direction and estimating full 3D coordinates. **Direction of Arrival (DOA)** requires only angles, which a far-field plane-wave model can support. Full 3D localization also estimates range, which typically requires near-field wavefront curvature or triangulation across distributed baselines.

By the end of this chapter, you will write a wrap-safe dual-mic GCC-PHAT estimator, use multi-mic SRP-PHAT to survive early room reflections, and understand Capon scanning and MUSIC subspace orthogonality. You will also break coherent multipath collapse with two lines of spatial smoothing and benchmark localization limits via AIC, MDL, and the CRLB.

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§4.1` → `§4.2` (GCC-PHAT sharpening & subsample) → `§4.3` → `§4.4` → `§4.5` → `§4.6.1` (MUSIC & spatial smoothing) → `§4.6.5` (AIC/MDL) → `§4.8` | Master delay signs and PHAT sharpening, multi-mic SRP voting, geometric solvers and GDOP, Capon/MUSIC, source counting, and resolution limits |
| **Track 2 · `[★★ Advanced]` (Read on Demand)** | `§4.2` (WDO/DUET), `§4.6.2` (ESPRIT/UCA), `§4.6.3` (wideband focusing), `§4.6.4` (DPD/DP-RTF/CDR), `§4.7` (sparse & neural SELD) | Explore grid-free shift invariance, wideband unitary focusing, reverberant direct-path screening, off-grid recovery, and neural SELD (full proofs in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-2-1)) |

**2. Core Notation and Acronym Quick Reference (Book-Wide `N1–N10` Convention).** Column vectors use arrows ($\vec a,\vec w,\vec x$), and the array manifold matrix is $\mathbf A\in\mathbb C^{M\times K}$. Spatial covariances are written $\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$, with finite-snapshot estimates marked by a hat ($\hat{\mathbf R}_{xx}$) to distinguish them from scalar cross-correlations $R_{x_1x_2}(\tau)$ and integer-lag sequences $R[l]$.

Microphone count is $M$ (default 1-based, $m=1,\dots,M$), source count is $K$, and STFT indices follow $[k,\ell]$ (frequency bin $k$ first, frame $\ell$ second). Eigenvalues are ordered descending ($\lambda_1\ge\cdots\ge\lambda_M$), and absolute/relative diagonal loading use $\varepsilon$ and $\alpha_{\mathrm{dl}}$.

| Acronym | Full Term and Role in This Chapter | Acronym | Full Term and Role in This Chapter |
|---|---|---|---|
| **TDOA** | Time Difference of Arrival: arrival-time offset of one source across two mics | **MUSIC** | Multiple Signal Classification: builds needle peaks via noise-subspace orthogonality |
| **GCC-PHAT** | Generalized Cross-Correlation with Phase Transform: whitens cross-spectrum magnitudes before IFFT | **ESPRIT** | Estimation of Signal Parameters via Rotational Invariance: closed-form multi-source DOA without grid search |
| **SRP-PHAT** | Steered Response Power: projects pairwise GCC-PHAT scores onto a spatial grid to vote jointly | **DRR / RIR** | Direct-to-Reverberant Ratio and Room Impulse Response: quantify room reflection impact |

**3. 30-Second Intuition Hook: Why Ordinary Cross-Correlation Smears Out While GCC-PHAT Strikes Like a Needle.** Imagine saying "turn on the lamp" to a smart speaker in your living room. Speech energy clusters heavily in low-frequency vowel formants. Plain time-domain cross-correlation lets those slow waves swell the peak into a broad, flat mound spanning over a dozen samples.

Add one early reflection off a glass wall, and that mound skews or sprouts false peaks everywhere. **GCC-PHAT** inserts a single lightweight step: it normalizes every frequency bin of the cross-spectrum to unit magnitude $1$, leaving only phase to vote. Instantly, the wide mound collapses into a one-sample needle aimed straight at the true delay.

Before reading the equations, scan the five-algorithm selection roadmap in Figure 192. You can also open the [DOA Estimation & Spatial Spectrum Sandbox](../assets/readme/lab/doa-lab.html?lang=en) to drag source angles live, or run [Micro-Toy 04 (GCC-PHAT Needle vs. Noisy Deadband)](../micro_toys/toy04_gcc_phat_vs_cc.py) to compare plain cross-correlation against PHAT directly.

![Figure 192: One-glance decision tree for selecting a DOA localization algorithm](../figures_en/fig192_doa_algorithm_decision_tree.png)

> **How to read Figure 192**: Follow two branches—microphone count, then primary bottleneck—to lock in a baseline. With only two mics and tight compute, take the leftmost **GCC-PHAT** path. With $M\ge 4$ mics in reverberant wideband speech, start with **SRP-PHAT**. Choose **Capon** for real-time sidelobe suppression against strong interferers, and deploy **MUSIC** (arbitrary geometry; add spatial smoothing for coherent multipath) or **ESPRIT** (shift-invariant subarrays, grid-free) for high-SNR close-source super-resolution.

> **Scope and Reproduction Note**: Companion synthetic WAVs verify delay signs, subsample alignment, and covariance rank behavior. General listening conventions live in the [15-Minute Quick-Start](00a_quickstart.md), and full CLI commands appear in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-4-1"></a>

### 4.1 Overview: Four Algorithmic Families

Localization methods fall into four families based on how they fuse multichannel observations:

```
Sound Source Localization Algorithms
├── Two-stage methods: estimate pairwise TDOAs first, then solve geometry (§4.2, §4.4)
│     └── Examples: GCC-PHAT + hyperbolic geometry / Chan / LM iteration and near-field inverse-range
├── Spatial scanning: sweep candidate angles or grid points and pick peak response (§4.3, §4.5)
│     └── Examples: SRP-PHAT, Bartlett, Capon
├── Subspace methods: split observation space into signal and noise subspaces (§4.6)
│     └── Examples: MUSIC, root-MUSIC, ESPRIT, wideband focusing, direct-path screening, AIC/MDL
└── Sparse & learned methods: leverage directional sparsity or reverberant training data (§4.7)
      └── Examples: LASSO/SBL, gridless FRIDA/ANM, neural SELD
```

Before deriving equations, Figure 11 compares Bartlett, Capon, and MUSIC spatial spectra on one narrowband two-source scene. Two true sources sit at $-20^\circ$ and $+30^\circ$ ($50^\circ$ apart) before an $M=8$ half-wavelength Uniform Linear Array (ULA), with $20\ \mathrm{dB}$ input SNR and $400$ independent snapshots. Capon uses tiny relative diagonal loading for numerical stability, and MUSIC receives the true count $K=2$.

![Figure 11: Comparison of DOA spatial spectrum estimators](../figures_en/fig11_doa_spectrum.png)

When reading Figure 11, distinguish the physical units on the two vertical axes first:

- **Figure 11(a) Beam-scanning spatial spectra (physical output power, dB)**: The solid blue Bartlett curve measures conventional delay-and-sum output power across azimuth. Its mainlobes are broad, leaving $-12$ to $-18\ \mathrm{dB}$ sidelobes. The dashed red Capon curve adaptively suppresses off-axis leakage at every look angle, sharpening both peaks and pushing the background floor down to roughly $-26\ \mathrm{dB}$.
- **Figure 11(b) MUSIC pseudospectrum (inverse orthogonality residual, dB)**: The solid green curve forms needle-sharp peaks at $-20^\circ$ and $+30^\circ$. Peak height measures only **orthogonality fit** to the noise subspace, not physical source power, so never compare absolute dB heights across panels.

In practice, never estimate the number of sources merely by counting spectral peaks. Sidelobes, coherent reflections, and finite-snapshot noise easily create false peaks or merge nearby peaks. MUSIC and ESPRIT require estimating $K<M$ beforehand (see [§4.6.5](#sec-4-6-5)), whereas dual-mic cross-correlation needs no prior source count. We start with two microphones.

<a name="sec-4-2"></a>

### 4.2 GCC-PHAT: Aligning Two Recordings to Find the Best-Matching Shift

#### Delay Sign Convention and Time- vs. Frequency-Domain Computation

We retain the book-wide coordinates of [Chapter 2 §§2.1–2.3](02_basics-signal-model.md#sec-2-1). Two microphones lie along the $x$-axis with Mic 1 at $x=0$ and Mic 2 at $x=d>0$. Broadside $+y$ defines $0^\circ$, and clockwise rotation toward Mic 2 ($+x$) gives positive azimuth $\theta>0$. Letting $\vec u$ point from the array toward the source, the plane wave travels along $-\vec u$, and arrival-time difference is $\tau_{ij}=t_i-t_j$.

Under the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, the relative delay referenced to Mic 1 and the $m$-th entry of the narrowband steering vector are

$$\tau_{m1}=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\qquad
a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}.$$

For a right-hand source ($\theta>0$), sound reaches Mic 2 first and Mic 1 later, so $t_1>t_2$ and $\tau_{12}=t_1-t_2>0$. Remember one physical rule of thumb: **$\tau_{12}>0$ means sound arrives at Mic 1 later than Mic 2**, so ideal waveforms satisfy $x_1(t)=x_2(t-\tau_{12})$.

To recover this offset in discrete time, slide $x_2[n]$ by integer lag $l$, multiply pointwise by $x_1[n]$, and sum to find the tightest alignment (conjugate the second factor $x_2^*[n-l]$ for complex baseband signals):

$$\begin{aligned}
R[l]&=\sum_n x_1[n]x_2[n-l],\\
\hat\tau_{12}&=\frac{\arg\max_l R[l]}{f_s}.
\end{aligned}\tag{4-1}$$

Shifting the earlier signal $x_2$ rightward by $l>0$ samples aligns $x_2[n-l]$ with the later $x_1[n]$, placing the peak at positive lag in agreement with $\tau_{12}>0$. Direct time-domain sliding costs $O(N^2)$ operations. By the Fourier cross-correlation theorem, multiplying the cross-spectrum $X_1(f)X_2^*(f)$ by a real even weight $\Phi(f)$ and taking an inverse transform yields the $O(N_{\mathrm{fft}}\log N_{\mathrm{fft}})$ **Generalized Cross-Correlation (GCC)** framework:

$$\begin{aligned}
G_\Phi(f)&=\Phi(f)X_1(f)X_2^*(f),\\
R_{x_1x_2}(\tau)&=\int_{-\infty}^{\infty}G_\Phi(f)
e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f,\\
\hat\tau_{12}&=\arg\max_\tau R_{x_1x_2}(\tau).
\end{aligned}\tag{4-2}$$

Be sure to conjugate the reference channel $X_2$ rather than $X_1$; reversing the conjugation flips every estimated angle left to right. Two practical rules govern discrete FFT linear cross-correlation. First, zero-pad sequences of lengths $N_1$ and $N_2$ to $N_{\mathrm{fft}}\ge N_1+N_2-1$ to avoid circular wrap-around. Second, reorder negative lags from the array tail to the left of lag zero, then crop the peak search to the physical visible region $|\tau|\le d/c$. Figure 28 verifies time-domain sliding against zero-padded FFT inversion for unweighted correlation ($\Phi(f)=1$).

![Figure 28: Equivalence of time-domain sliding correlation and zero-padded conjugate cross-spectrum IFFT](../figures_en/fig28_gcc_two_ways.png)

> **How to read Figure 28**: (a) In two $128$-sample waveforms, $x_1$ lags $x_2$ by exactly $4$ samples ($+0.25\ \mathrm{ms}$ at $16\ \mathrm{kHz}$). (b) Direct time-domain summation via Eq. (4-1) peaks at $+0.25\ \mathrm{ms}$ with value $1.0$. (c) Zero-padding to $N_{\mathrm{fft}}=256$ yields the cross-spectrum magnitude. (d) Inverting and unwrapping negative lags hits `+4` samples with double-precision agreement.

#### Core Intuition: Why GCC-PHAT Sharpens a Broad Lobe into a Needle

An ideal pure delay $x_1(t)=x_2(t-\tau_0)$ produces cross-spectrum $X_1(f)X_2^*(f)=|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}$, encoding the delay entirely in the linear phase slope $-2\pi\tau_0$. Ordinary cross-correlation ($\Phi(f)=1$) retains the source power envelope $|X_2(f)|^2$, inverting to the shifted autocorrelation $R_{x_2x_2}(\tau-\tau_0)$. **PHAT (Phase Transform)** sets $\Phi(f)=1/|X_1(f)X_2^*(f)|$, flattening every bin across bandwidth $[-B,B]$ to unit modulus $e^{-\mathrm{j}2\pi f\tau_0}$ so the inverse transform sharpens to $2B\operatorname{sinc}(2B(\tau-\tau_0))$.

**The "clock-hand" picture.** Think of $10$ frequency bins in the cross-spectrum as $10$ clock hands, where hand length is bin energy and hand angle is phase. In speech, the two low-frequency vowel hands are huge while the eight high-frequency hands are tiny. Even when the trial lag $\tau$ misses $\tau_0$ by $0.2\ \mathrm{ms}$, those two huge low-frequency hands barely rotate, leaving a **61%** complex resultant magnitude (and a **35.9%** real-part projection driving the real correlation curve) that smears the peak into a fat mound (Figure 193(a)).

PHAT does one simple thing: it stretches all $10$ hands to **equal unit length $1$**. At the true delay $\tau=\tau_0$, the kernel $e^{+\mathrm{j}2\pi f\tau_0}$ aligns all $10$ hands at 3 o'clock for full constructive addition. Shift away by just $0.2\ \mathrm{ms}$, and the high-frequency hands spin far faster than the low ones, fanning the $10$ equal hands into a balanced wheel whose complex magnitude and real projection both cancel to **0%** (Figure 193(b)). Only a needle peak survives at $\tau_0$.

**Two-Bin Mental Math Example (30 Seconds to See 55% vs. Zero-Crossing).** Just two frequency bins prove the effect by hand. Let a source contain $f_1=1\ \mathrm{kHz}$ (low-frequency vowel, cross-spectrum weight $10$) and $f_2=4\ \mathrm{kHz}$ (high-frequency consonant, weight $1$), with true delay $\tau_0=0$. Evaluate the normalized correlation at a small offset $\Delta\tau=125\ \mu\mathrm{s}$ ($0.125\ \mathrm{ms}$):

1. **Find each hand's rotation angle**:
    - The $1\ \mathrm{kHz}$ hand turns only $1/8$ cycle: $2\pi\times 1\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi/4$ ($45^\circ$), projecting $\cos(\pi/4)=\frac{\sqrt 2}{2}\approx 0.707$.
    - The $4\ \mathrm{kHz}$ hand turns a full half-cycle: $2\pi\times 4\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi$ ($180^\circ$), projecting $\cos(\pi)=-1$.
2. **Ordinary cross-correlation CC ($10:1$ energy weighting)**:

$$R_{\mathrm{CC}}(125\ \mu\mathrm{s})=\frac{10\times 0.707+1\times(-1)}{10+1}=\frac{6.07}{11}\approx \mathbf{0.552}\quad(\text{still a }55\%\text{ broad lobe!}).$$

3. **GCC-PHAT whitening ($1:1$ equal weighting)**:

$$R_{\mathrm{PHAT}}(125\ \mu\mathrm{s})=\frac{1\times 0.707+1\times(-1)}{1+1}=\frac{-0.293}{2}\approx \mathbf{-0.146}\quad(\text{already below zero!}).$$

At an offset of just $125\ \mu\mathrm{s}$ ($2$ samples at $16\ \mathrm{kHz}$), the low-frequency giant holds ordinary CC up at $55\%$, while PHAT has already plunged past zero. Yet PHAT has a sharp **failure mode**: if a frequency band contains zero speech and pure background noise (a noisy deadband), dividing blindly by $|G|$ inflates random noise phases into full unit-length hands that swamp the speech peak. Practical systems therefore pair PHAT with a speech-band mask or denominator floor.

![Figure 193: Clock-hand phasor mechanism of GCC-PHAT whitening and two-bin vs. ten-bin comparison](../figures_en/fig193_gcc_phat_clock_phasors.png)

> **How to read Figure 193**: Top dials freeze $10$ frequency phasors at $\Delta\tau=0.2\ \mathrm{ms}$. In (a), two oversized red low-frequency arrows hijack ordinary CC, leaving a 61% complex resultant magnitude (corresponding to a 35.9% real-part projection on the real correlation curve in panel (d)). In (b), PHAT equalizes all $10$ blue arrows so both complex magnitude and real projection cancel to 0%. Bottom plots trace the lag curves: (c) matches the two-bin mental math example ($1\ \mathrm{kHz}$ weight $10$, $4\ \mathrm{kHz}$ weight $1$) against the $0.5$ half-height line; (d) shows the ten-bin broadband needle cutting cleanly through the broad red mound.

**10-Line Core Micro-Code and Interactive Micro-Toy.** These $10$ lines of pure NumPy implement zero-padding, conjugate cross-spectrum, PHAT whitening, optional bandpass masking, and signed lag extraction (run the full experiment in [Micro-Toy 04](../micro_toys/toy04_gcc_phat_vs_cc.py)):

```python
import numpy as np

def gcc_tdoa(x1, x2, fs=16000, max_lag=25, use_phat=True, band_hz=None):
    nfft = 2 * len(x1)
    G = np.fft.rfft(x1, n=nfft) * np.fft.rfft(x2, n=nfft).conj()
    if use_phat:
        G = G / np.maximum(np.abs(G), 1e-12)
    if band_hz is not None:
        f = np.fft.rfftfreq(nfft, 1.0 / fs)
        G = G * ((f >= band_hz[0]) & (f <= band_hz[1]))
    cc = np.fft.irfft(G, n=nfft)
    lags = np.arange(-max_lag, max_lag + 1)
    return lags, np.array([cc[k % nfft] for k in lags])
```

```bash
# Run the baseline comparison, then trigger two classic failures: removing PHAT or adding a noisy deadband
python micro_toys/toy04_gcc_phat_vs_cc.py --en
python micro_toys/toy04_gcc_phat_vs_cc.py --break no_phat --en
python micro_toys/toy04_gcc_phat_vs_cc.py --break noisy_deadband --en
python micro_toys/toy04_gcc_phat_vs_cc.py --student --en
```

#### Spectral Weighting, Weak-Bin Guards, and Channel Polarity

Varying $\Phi(f)$ in Eq. (4-2) generates five classic delay estimators (see [Knapp and Carter, *IEEE TASSP*, 1976](https://doi.org/10.1109/TASSP.1976.1162830)). Let $G_{ii}=\mathbb E[|X_i|^2]$ be auto-spectra and $G_{12}=\mathbb E[X_1X_2^*]$ be the cross-spectrum. The **magnitude-squared coherence** $|\gamma_{12}(f)|^2=|G_{12}|^2/(G_{11}G_{22})\in[0,1]$ measures linear correlation strength across channels:

| Weighting | Kernel $\Phi(f)$ | Motivation and Validity Boundary |
|---|---|---|
| Plain CC | $1$ | Robust for flat spectra; colored speech formants smear the main peak |
| Roth / SCOT | $1/(\hat G_{11}+\varepsilon)$ or $1/\sqrt{\hat G_{11}\hat G_{22}}$ | Whitens using smoothed auto-spectra; single-frame SCOT reduces to PHAT |
| **PHAT** | $1/(\lvert X_1X_2^*\rvert+\varepsilon)$ | Flattens spectral tilt; resilient to formants and moderate reverberation; guard weak bins |
| **Maximum Likelihood (ML)** | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | PHAT times per-bin SNR confidence; asymptotically achieves CRLB in stationary Gaussian noise, breaks under coherent multipath |

ML weighting has an intuitive voting rule. It casts $9$ votes for a clean bin ($|\gamma_{12}|^2=0.9$) and only $0.11$ votes for a noisy bin ($|\gamma_{12}|^2=0.1$), muting pure-noise deadbands automatically. See the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-4-2) for the full complex-Gaussian Whittle likelihood derivation.

Multi-frame PHAT requires two implementation safeguards. First, **per-frame normalization and cross-frame averaging do not commute**: normalizing first gives quiet frames equal vote with loud frames, whereas averaging cross-spectra first weights by speech energy. Second, given $g_{\max}=\max|G|$ and relative threshold $\delta=\varepsilon g_{\max}$, three denominator guards behave differently:

$$\begin{aligned}
\tilde G_{\mathrm{PHAT,add}}&=\frac{G}{|G|+\delta},&
\tilde G_{\mathrm{PHAT,floor}}&=\frac{G}{\max(|G|,\delta)},\\
\tilde G_{\mathrm{PHAT,gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&|G|\le\delta.
\end{cases}
\end{aligned}\tag{4-3}$$

At $|G|=\delta$, additive damping halves the modulus to $0.5$, flooring keeps unit modulus $1$, and hard gating zeros the bin. When debugging hardware, check **channel polarity** first: positive channel gain leaves the peak unchanged, but inverting polarity by $-1$ turns a signed correlation peak into a deep valley. Intercept all-zero silent inputs explicitly instead of outputting a spurious $0^\circ$.

#### From Delay Peak to Angle: Subsample Interpolation and Figure 12 Verification

In the far-field front half-plane ($\theta\in[-90^\circ,90^\circ]$), inverting the path difference $c\tau_{12}=d\sin\theta$ yields azimuth:

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

Before calling $\arcsin$, verify the **physical visible region** $|\tau_{12}|\le d/c$. Peaks outside this interval violate the direct-path model—typically due to reflections, outliers, or clock drift—so restrict the search window to $|\tau|\le d/c$ or flag an exception rather than clamping silently to endfire $\pm 90^\circ$. Recall that a single baseline retains front–back mirror and 3D cone ambiguities; breaking them requires non-collinear baselines ([§3.1](03_array-geometry.md#sec-3-1)).

At $f_s=16\ \mathrm{kHz}$ and $d=4\ \mathrm{cm}$, one sample period $T_s=62.5\ \mu\mathrm{s}$ jumps by $32.4^\circ$, making **subsample refinement** essential. Two closed-form options are standard. First, **three-point parabolic interpolation** refines integer peak $l^*$ using its immediate neighbors (skipping refinement if curvature $D_R=0$). Second, **$U_{\mathrm{zp}}$-fold frequency zero-padding** evaluates trigonometric interpolation on even-$N$ one-sided spectrum $H_k$ (halve the original Nyquist bin $H_{N/2}\leftarrow\tfrac{1}{2}H_{N/2}$ and scale by $U_{\mathrm{zp}}$ when $U_{\mathrm{zp}}>1$ to preserve exact integer-grid values):

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

![Figure 12: GCC-PHAT delay estimation and subsample angle inversion](../figures_en/fig12_gcc_phat.png)

Trace the complete numerical chain in Figure 12 ($d=4\ \mathrm{cm}$, true source $\theta=30^\circ$, $f_s=16\ \mathrm{kHz}$):

- **(a) Two-channel waveforms**: Mic 2 (blue) arrives first; Mic 1 (red) trails by $\tau_0=d\sin 30^\circ/c\approx 58.3\ \mu\mathrm{s}$ ($0.933$ samples).
- **(b) $16\times$ refined GCC-PHAT**: Integer spacing is $62.5\ \mu\mathrm{s}$, which would misreport $32.4^\circ$ at lag $1$. Sixteen-fold interpolation refines the grid to $3.91\ \mu\mathrm{s}$ and locks onto fine bin $15$ at $\hat\tau_{12}=58.6\ \mu\mathrm{s}$, hugging the $58.3\ \mu\mathrm{s}$ truth line inside the $\pm 116.6\ \mu\mathrm{s}$ visible-region bounds.
- **(c) Angle inversion**: Eq. (4-4) gives $\hat\theta\approx 30.16^\circ$, an error of only $0.16^\circ$.

Extending fractional delays to a $4$-mic ULA ($x=0,4,8,12\ \mathrm{cm}$, $\theta=30^\circ$) yields relative arrival times $0,\,-58.3,\,-116.6,\,-174.9\ \mu\mathrm{s}$, requiring causal alignment delays of $0,\,0.933,\,1.866,\,2.799$ samples to match Mic 1. Summing without subsample alignment severely attenuates high harmonics; see [Exercise E04-07](#e04-07) for exact phasor losses and four companion WAVs.

#### Reverberation Experiment: Joint Effect of $T_{60}$ and DRR

In real rooms, reporting reverberation time $T_{60}$ without Direct-to-Reverberant Ratio (DRR) cannot predict localization accuracy. Figure 13 crosses $\mathrm{DRR}\in\{+6,\,0,\,-6\}\ \mathrm{dB}$ independently with $T_{60}\in\{0.1,\,0.4,\,0.8\}\ \mathrm{s}$ at $16\ \mathrm{kHz}$, true lag $-9$ samples ($-0.56\ \mathrm{ms}$), and a $64\ \mathrm{ms}$ window ($150$ trials per cell; hit within $-9\pm 1$ samples):

| Target DRR | $T_{60}=0.1\ \mathrm{s}$ | $T_{60}=0.4\ \mathrm{s}$ | $T_{60}=0.8\ \mathrm{s}$ |
|---|---:|---:|---:|
| $+6\ \mathrm{dB}$ | $150/150$ | $150/150$ | $150/150$ |
| $0\ \mathrm{dB}$ | $149/150$ | $148/150$ | $150/150$ |
| $-6\ \mathrm{dB}$ | $50/150$ | $57/150$ | $68/150$ |

![Figure 13: Joint effect of T60 and DRR on GCC-PHAT localization](../figures_en/fig13_gcc_reverb.png)

Check all three panels of Figure 13:

- **Figure 13(a) Single-frame curves at fixed $T_{60}=0.4\ \mathrm{s}$**: The dashed black line marks true direct lag $-0.56\ \mathrm{ms}$. High DRR ($+6\ \mathrm{dB}$, solid green) produces a sharp peak over a flat floor. Moderate DRR ($0\ \mathrm{dB}$, dashed blue) raises secondary lobes. Low DRR ($-6\ \mathrm{dB}$, dotted red) lifts a competing multipath peak near $0.6$ between $0$ and $0.2\ \mathrm{ms}$.
- **Figure 13(b) Hit rate over 150 trials (95% Wilson intervals)**: Hit rates stay near $100\%$ at $\mathrm{DRR}=+6$ and $0\ \mathrm{dB}$, but drop to $33\%$–$45\%$ at $-6\ \mathrm{dB}$. At fixed low DRR, $T_{60}=0.8\ \mathrm{s}$ slightly edges out $0.1\ \mathrm{s}$ because spreading fixed reflection energy across a longer tail pushes more energy outside the $64\ \mathrm{ms}$ window. In one physical room, however, increasing distance drops DRR sharply, so **always report $T_{60}$ and DRR together**.
- **Figure 13(c) Median peak contrast and interquartile bands**: Peak contrast $\max g/\operatorname{median}|g|$ separates cleanly into three tiers for $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$. Practical mitigation relies on syllable onsets, temporal tracking (Chapter 9), and direct-path screening in §4.6.4.

**Extension Glance `[★★ Advanced]`: Dual-Mic Time–Frequency Sparse Localization (WDO / DUET).** Picking one global GCC-PHAT peak per frame struggles with simultaneous talkers. When speakers rarely overlap in the same time–frequency bin (W-Disjoint Orthogonality, WDO), **DUET** ([Yılmaz and Rickard, *IEEE TSP*, 2004](https://doi.org/10.1109/TSP.2004.828896)) extracts instantaneous attenuation and delay from $X_2[k,\ell]/X_1[k,\ell]$ at active bins and clusters multiple peaks in a 2D histogram. Heavy reverberation blurs those clusters by reducing single-source bin dominance.

> A single microphone pair is easily fooled by one strong wall reflection at low DRR. Section 4.3 introduces multi-pair SRP-PHAT voting to raise robustness dramatically.

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT: Accumulating Spatial Response Across Microphone Pairs

**Steered Response Power (SRP)** avoids hard per-pair peak picking. For every candidate position $\vec r$ on a spatial grid, it computes the geometric predicted delay $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$ for each pair $(i,j)$ and sums all pairwise GCC-PHAT scores at those predicted delays:

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

Why is a sum of pairwise cross-correlations called steered response **power**? Time-aligning whitened spectra with phase advances $e^{+\mathrm{j}2\pi f t_m(\vec r)}$, summing, and taking squared magnitude gives $|a+b|^2=(|a|^2+|b|^2)+2\operatorname{Re}\{ab^*\}$. The diagonal auto-power sum $\sum_m|\tilde X_m|^2$ is constant with respect to $\vec r$. Dropping that constant leaves cross-terms whose frequency integral equals exactly twice the sum of pairwise GCC-PHAT scores ([DiBiase, 2000](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf)).

**Six-pair living-room voting intuition.** A $4$-mic rectangular array forms $B=6$ pairs, with a talker at $0^\circ$ and a strong glass reflection at $+45^\circ$. Even if pair $(1,2)$ gets fooled (scoring $0.70$ at $0^\circ$ vs. $0.85$ at $+45^\circ$), the other five differently oriented pairs scatter the reflection (averaging $0.25$ at $+45^\circ$) while voting consistently at $0^\circ$ ($0.75$ each). Total six-pair score: **$4.45$** at the true $0^\circ$ versus **$2.10$** at $+45^\circ$.

#### Discrete Implementation, Acceleration Family, and Worked Example 4-1

For far-field azimuth scanning with $\tau_{ij}(\theta)=-(\vec r_i-\vec r_j)^\top\vec u(\theta)/c$, let $B=M(M-1)/2$ be the pair count and $G_{ij}[k,\ell]=X_i[k,\ell]X_j^*[k,\ell]$ the single-frame cross-spectrum. The discrete SRP-PHAT score is

$$\begin{aligned}
g_{ij}&=\max_{k,\ell}|G_{ij}[k,\ell]|,\qquad
\tilde G_{\mathrm{PHAT},ij}[k,\ell]=
\begin{cases}
G_{ij}/|G_{ij}|,&|G_{ij}|>\varepsilon g_{ij},\\
0,&\text{otherwise},
\end{cases}\\
\overline G_{\mathrm{PHAT},ij}[k]&=\frac1L\sum_{\ell=1}^L \tilde G_{\mathrm{PHAT},ij}[k,\ell],\qquad
v_{ij}[k,\theta]=e^{+\mathrm{j}2\pi f_k\tau_{ij}(\theta)},\\
S(\theta)&=\frac{1}{BF}\sum_{i<j}\sum_{k=1}^F
\operatorname{Re}\!\big\{\overline G_{\mathrm{PHAT},ij}[k]\,v_{ij}[k,\theta]\big\}.
\end{aligned}\tag{4-7}$$

Exhaustive grid scanning costs $O(N_{\mathrm{grid}}B)$, which grows expensive in 3D volumes. Three classic accelerators cut that cost:

- **H-SRP**: hierarchical branch-and-bound pruning using coarse-to-fine voxel delay bounds.
- **SVD-PHAT** ([Grondin and Glass, *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683253)): projects scores onto a truncated offline SVD of the steering lookup table.
- **SMP-PHAT** ([Grondin et al., 2022](https://arxiv.org/html/2203.14409v1)): sums cross-spectra of parallel equal-baseline pairs before table lookup.

#### Worked Example 4-1: Six-Pair SRP-PHAT Accumulation and Aperture Bounds

**Setup**: A $4\ \mathrm{cm}\times 3\ \mathrm{cm}$ rectangular $4$-mic array observes a true source at $\vec p=(2.0,1.5)\ \mathrm{m}$ with $f_s=16\ \mathrm{kHz}$ and $c=343\ \mathrm{m/s}$ ($2.14\ \mathrm{cm}$ per sample), using an ideal $\operatorname{sinc}(\Delta\delta)$ pairwise peak model. Compare three candidate points:

- **True source A $(2.0,1.5)\ \mathrm{m}$**: Zero delay mismatch across all six pairs gives a perfect score of **$6.00$**.
- **Near-range same-bearing point B $(0.5,0.5)\ \mathrm{m}$**: Nearly $2\ \mathrm{m}$ away in range, yet its bearing matches closely. With only a $5\ \mathrm{cm}$ diagonal aperture, pairwise mismatches stay within $0.03$–$0.34$ samples, leaving a high score of **$5.64$** ($94\%$ of peak).
- **Wrong-quadrant point C $(-1.0,1.5)\ \mathrm{m}$**: Severe azimuth mismatch drops the score to **$2.08$**.

Centimeter-scale arrays are **sharp in azimuth but nearly blind in range**. Pinning down 2D or 3D range requires expanding physical aperture.

![Figure 14: Near-field SRP-PHAT grid accumulation on a room-scale array](../figures_en/fig14_srp_grid.png)

> **How to read Figure 14**: Expanding the four mics to a $4\ \mathrm{m}\times 3\ \mathrm{m}$ room-scale array places true source $(5.5,3.8)\ \mathrm{m}$ in panel (a). In panel (b), summing six Gaussian ridges over a $90\times 68$ grid creates a single peak at $(5.57,3.84)\ \mathrm{m}$, just $0.08\ \mathrm{m}$ from truth. Ideal grid quantization error stays within $\Delta/2$ (see [E04-12](#e04-12) for peak-score vs. nearest-node differences).

**Real-Recording Verification and Handoff to Chapter 5.** On the public **LOCATA development corpus** (Task 2, Recording 1, $15$-mic DICIT array), we scan Eq. (4-7) at $1^\circ$ steps across $375$–$3000\ \mathrm{Hz}$. During Talker A's solo window $[2.59,2.82)\ \mathrm{s}$, SRP-PHAT estimates **$+34^\circ$**, only $0.36^\circ$ from motion-capture truth **$+33.64^\circ$**. Passing this estimated $+34^\circ$ directly into downstream beamformers is evaluated in [Chapter 5 §5.3](05_beamforming.md#locata-estimated-steering).

> When pairwise direct-path TDOAs are clean and belong to one source, we can skip grid search and solve the geometry equations directly in Section 4.4.

<a name="sec-4-4"></a>

### 4.4 Geometric Solvers for Two-Stage Localization

A range difference $c\tau_{i1}$ measured by one microphone pair traces a hyperbola in 2D or a hyperboloid in 3D. Referencing all sensors to Mic 1 forms $M-1$ nonlinear geometric equations:

$$d_i(\vec p)=\|\vec p-\vec r_i\|,\qquad
d_i(\vec p)-d_1(\vec p)=c\tau_{i1}\quad(i=2,\ldots,M).\tag{4-8}$$

Among all $M(M-1)/2$ pairs, only $M-1$ delays are linearly independent (see [E04-10](#e04-10)). Near-field 2D localization needs at least $3$ non-collinear mics, and 3D localization needs at least $4$ mics (coplanar sensors leave upper/lower mirror ambiguity).

#### Worked Example 4-2: Inverting 3D Direction from an L-Shaped 3-Mic Array

**Inputs**: Three mics in the $z=0$ plane sit at $\vec r_1=(0,0,0)$, $\vec r_2=(4,0,0)\ \mathrm{cm}$, and $\vec r_3=(0,4,0)\ \mathrm{cm}$, with $c=343\ \mathrm{m/s}$, $\tau_{21}=+58.3\ \mu\mathrm{s}$, and $\tau_{31}=+82.5\ \mu\mathrm{s}$.

1. **Path differences and direction cosines**: $c\tau_{21}\approx 2.00\ \mathrm{cm}$ and $c\tau_{31}\approx 2.83\ \mathrm{cm}$. From far-field projection $c\tau_{i1}=-(\vec r_i-\vec r_1)^\top\vec u$, we get $u_x\approx -0.500$ and $u_y\approx -0.707$. Treat these as 3D direction cosines rather than feeding each into a 1D $\arcsin$.
2. **Visible-region check and vertical component**: Confirm $u_x^2+u_y^2\approx 0.750\le 1$ lies inside the unit disk, giving $u_z=\pm\sqrt{1-0.750}\approx\pm 0.500$. The sign ambiguity is planar mirror symmetry; a tabletop array selects $+0.500$.
3. **Azimuth and elevation**: $\theta=\operatorname{atan2}(u_x,u_y)\approx -144.7^\circ$ and $\phi_{\mathrm{el}}=\arcsin(u_z)\approx 30.0^\circ$. Checking spherical range differences at $2\ \mathrm{m}$ shows under $1.5\%$ deviation from the far-field model, confirming far-field validity for centimeter-scale arrays at room distances.

#### Chan Closed-Form WLS and Gauss–Newton / LM Iteration `[★★ Advanced]`

Two standard solvers tackle the nonlinear system in Eq. (4-8):

1. **Chan two-stage closed-form WLS** ([Chan and Ho, *IEEE TSP*, 1994](https://doi.org/10.1109/78.301830)): Stage 1 treats reference range $R_1=\|\vec p-\vec r_1\|$ as an extra linear unknown (requiring $M\ge 4$ in 2D or $M\ge 5$ in 3D). Squaring Eq. (4-8) eliminates $\|\vec p\|^2$ to form weighted linear system $\mathbf G\vec\xi_1=\vec h$. Stage 2 enforces $R_1^2=\|\vec p-\vec r_1\|^2$ via a second linear refinement:

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\qquad
h_i=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)\quad(b_i=c\tau_{i1}),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\vec h,\qquad
\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\qquad
\mathbf W'_{\mathrm{Chan}}=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

Here $\mathbf B=\operatorname{diag}(d_2,\dots,d_M)$ and $\mathbf Q$ is the TDOA error covariance. Watch two failure edges: $\mathbf B'$ becomes nearly singular if the source hugs a coordinate axis, and strong noise can make Stage 2 yield negative squared coordinates. In either case, fall back to Stage 1 and refine iteratively below.

2. **Gauss–Newton / Levenberg–Marquardt (LM) iteration**: Stack measured range differences $\vec z=[c\tau_{21},\dots,c\tau_{M1}]^\top$, predictions $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$, and residual $\vec e_{\mathrm{res}}=\vec z-\vec h(\vec p)$. First-order linearization with damping $\mu\ge 0$ prevents overshoot from coarse initial guesses:

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\vec e_{\mathrm{res}},\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p,
\end{aligned}\tag{4-10}$$

where each Jacobian row equals the difference of two unit line-of-sight vectors:

$$\vec v_i(\vec p)=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\qquad
\mathbf J_{i-1,:}=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).\tag{4-11}$$

Because every range difference shares reference time $t_1$, measurement errors are inherently correlated. Substituting Generalized Least Squares (GLS) when error covariance is known cuts estimation variance further (see hand calculation in [E04-14](#e04-14)).

#### Geometric Dilution of Precision (GDOP) and Near-Field Inverse-Range Parameterization

An identical $10\ \mu\mathrm{s}$ delay jitter causes very different angular errors at broadside versus endfire. Differentiating $\tau=(d/c)\sin\theta$ yields first-order **Geometric Dilution of Precision (GDOP)** error propagation:

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

Eq. (4-12) reveals two levers: **aperture $1/d$** (doubling spacing halves standard deviation) and **cosine foreshortening $1/|\cos\theta|$** (error doubles at $60^\circ$ and diverges toward endfire $\pm 90^\circ$). Likewise, a horizontal planar array suffers severe **Vertical Dilution of Precision (VDOP)** near the horizon ($\phi_{\mathrm{el}}\to 0^\circ$); accurate elevation tracking requires vertical sensor height separation.

![Figure 94: Hyperbolic TDOA intersection and far-field Geometric Dilution of Precision (GDOP)](../figures_en/fig94_tdoa_hyperbolas_gdop.png)

> **How to read Figure 94**: (a) Near-field hyperbolas intersect at wide angles, locking down both bearing and range. (b) Under the same delay tolerance, the near-field green uncertainty patch stays compact, while in the far field nearly parallel hyperbolas stretch the red uncertainty patch dramatically along range.

When a talker leans within tens of centimeters of a tabletop array, a far-field plane-wave model suffers noticeable phase mismatch. For a $3$-mic array at $(-5,0,+5)\ \mathrm{cm}$ with a source at $r=20\ \mathrm{cm}$ and $30^\circ$, spherical path differences diverge from far-field values by $4$–$5\ \mathrm{mm}$ ($16^\circ$ RMS phase error at $4\ \mathrm{kHz}$). One can search polar grids using $3$-mic RMS TDOA mismatch:

$$e_m=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J_{\mathrm{nf}}=\sqrt{\frac13\sum_{m=1}^3e_m^2}.\tag{4-13}$$

Because delay sensitivity to range decays as $O(1/r^2)$, optimizing $r\in[r_{\min},\infty)$ hits unbounded cutoffs and vanishing gradients in the far field. Engineers instead parameterize by **wavefront curvature (inverse range)** $\rho=1/r\ge 0$ (in $\mathrm{m}^{-1}$): far-field plane waves sit neatly at boundary $\rho=0$, while a $20\ \mathrm{cm}$ source sits at $\rho=5\ \mathrm{m}^{-1}$. Rationalizing the path difference yields $\Delta r_m(\theta,\rho)=-\vec r_m^\top\vec u+\frac{\rho}{2}r_{m,\perp}^2+O(\rho^2)$, where $r_{m,\perp}$ is transverse distance to the line of sight, seamlessly unifying far and near fields over compact box $[-\pi/2,\pi/2]\times[0,\rho_{\max}]$ (connecting [Chapter 12 §12.2](12_acoustic-imaging.md#sec-12-2) and [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3)).

> Two-stage geometry struggles to associate pairwise TDOA peaks across simultaneous speakers. Section 4.5 moves to the frequency-domain spatial covariance matrix to locate multiple sources on one angular spectrum.

<a name="sec-4-5"></a>

### 4.5 Beam-Scanning Methods: Bartlett and Capon

> **Inline Micro-Card: Why Build the Spatial Covariance $\hat{\mathbf R}_{xx}$ Here?**
>
> A single STFT snapshot $\vec x[k,\ell]\in\mathbb C^M$ fluctuates wildly with random noise. Averaging $L$ outer products forms the $M\times M$ Hermitian matrix $\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^{L}\vec x[k,\ell]\vec x^H[k,\ell]$, packing every channel's power and pairwise phase relationship into one ledger:
>
> - Diagonal entries record sensor powers, while off-diagonals capture persistent inter-channel phase offsets.
> - Eigendecomposing $\hat{\mathbf R}_{xx}$ separates the $K$ high-energy orthogonal axes spanning the **signal floor** from the remaining $M-K$ low-energy axes forming the **noise plumb line** perpendicular to that floor.
> - Bartlett and Capon (§4.5) scan beam power directly on $\hat{\mathbf R}_{xx}$, whereas MUSIC and ESPRIT (§4.6) exploit the signal floor and noise plumb line directly for super-resolution (see [Chapter 0 §0.3](00_math-foundations.md#sec-0-3)).

**Conventional Beam Scanning (Bartlett Spatial Spectrum).** Sweep delay-and-sum weights $\vec w=\vec a(\theta)$ across every candidate angle $\theta$ and record the $L$-frame average output power (suppressing fixed bin $k$):

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

Because Bartlett aligns the look angle without attending to loud interferers elsewhere, strong sidelobes spill across its broad mainlobe and bury weaker neighbors.

**Adaptive Minimum-Variance Scanning (Capon Spatial Spectrum).** [Capon (1969)](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) introduced a sharp upgrade: **mute interferers while scanning**. At every candidate angle $\theta$, it solves a constrained minimum-total-power beamformer—holding unit gain at $\theta$ while using remaining degrees of freedom to crush power from all other directions—and plots that minimum output power:

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

Eq. (4-15) rests on the minimum-variance distortionless weight under total covariance, $\vec w_o(\theta)=\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)/(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta))$. Its full Wirtinger gradient derivation, completing-the-square optimality proof, and noise-whitening geometry appear once and for all in [Chapter 5 §5.3](05_beamforming.md#sec-5-3); here we focus on its scanning behavior.

![Figure 194: Bartlett vs. Capon spatial spectrum and instantaneous nulling while scanning](../figures_en/fig194_capon_scan_and_mute.png)

> **How to read Figure 194**: An $8$-mic half-wavelength ULA observes a weak target at $-10^\circ$ ($0\ \mathrm{dB}$) alongside a strong interferer at $+15^\circ$ ($+15\ \mathrm{dB}$). In (a), dashed gray Bartlett sidelobes from $+15^\circ$ completely swallow the weak $-10^\circ$ target, while solid blue Capon lifts a clean peak at $-10^\circ$. In (b), peering under the hood at the instant Capon scans $-10^\circ$ shows it carving a **$-73.5\ \mathrm{dB}$** null right onto $+15^\circ$ before measuring power at $-10^\circ$.

When snapshot count $L<M$, $\hat{\mathbf R}_{xx}$ is singular and uninvertible. Practical code applies diagonal loading—either power-scaled **absolute loading** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$ or scale-invariant **relative loading** $\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$—and solves a linear system rather than inverting explicitly. Note that the loaded score $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon+\varepsilon\|\vec w_\varepsilon\|_2^2$ includes a regularization penalty, so always state your loading convention when reporting numbers.

#### Worked Example 4-3: Bartlett vs. Capon—Two Ways to Read the Same $\hat{\mathbf R}_{xx}$

**Setup**: An $M=2$ half-wavelength ULA observes one unit-power source at $0^\circ$ in white noise $\sigma^2=0.25$. The covariance is $\hat{\mathbf R}_{xx}=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$ with determinant $0.5625$ and inverse $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$. Compare $0^\circ$ ($\vec a_0=[1,1]^\top$) against $30^\circ$ ($\vec a_{30}=[1,+\mathrm{j}]^\top$):

- **Bartlett (Eq. 4-14)**: $P_B(0^\circ)=4.5$ and $P_B(30^\circ)=2.5$, giving a peak-to-valley ratio of only **$1.8$** ($2.55\ \mathrm{dB}$).
- **Capon (Eq. 4-15)**: $q(0^\circ)=8/9\Rightarrow P_C(0^\circ)=1.125$, while $q(30^\circ)=40/9\Rightarrow P_C(30^\circ)=0.225$, raising the peak-to-valley ratio to **$5.0$** ($6.99\ \mathrm{dB}$). While looking at $30^\circ$, Capon suppresses leakage from the true $0^\circ$ source down to $2\%$ of its power, flattening the non-source floor.

> Capon still depends on SNR and matrix-inverse dynamic range. When the source count $K<M$ is known or estimable, Section 4.6 splits signal and noise subspaces cleanly for super-resolution.

<a name="sec-4-6"></a>

### 4.6 Subspace Methods: MUSIC, ESPRIT, Wideband Focusing, and Source Counting

Subspace methods split the $M$-dimensional observation space into an orthogonal $K$-dimensional signal subspace and an $(M-K)$-dimensional noise subspace. On a first pass, focus on **§4.6.1 (MUSIC and spatial smoothing)** and **§4.6.5 (AIC/MDL source counting)**; read the `[★★ Advanced]` subsections on demand.

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC and Forward–Backward Spatial Smoothing (FBSS)

**3D room geometry intuition.** Picture $M=3$ microphones observing $K=2$ uncorrelated sources. The two true steering vectors span a flat 2D plane—the **signal subspace** $\mathbf E_s$ (the floor). The single vertical axis pointing straight toward the ceiling is the 1D **noise subspace** $\mathbf E_n$ (the plumb line). Scanning a candidate angle $\theta$ is like sweeping a fixed-length stick $\vec a(\theta)$ around the room and measuring its shadow $\|\mathbf E_n^H\vec a(\theta)\|_2$ on the plumb line. Whenever the stick lies flat on the floor (hitting a true source), its vertical shadow shrinks to $0$, and taking the squared reciprocal launches a needle spike ([Schmidt, *IEEE TAP*, 1986](https://doi.org/10.1109/TAP.1986.1143830)):

$$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**Three-step orthogonality proof.** Under the narrowband model $\vec x=\mathbf A\vec s+\vec v$ with uncorrelated white noise $\mathbf R_{vv}=\sigma^2\mathbf I_M$, population covariance expands as

$$\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.\tag{4-17}$$

When $K<M$, manifold $\mathbf A$ has full column rank, and **source covariance is strictly positive definite ($\mathbf R_{ss}\succ\mathbf 0$, no perfectly coherent sources)**, $\mathbf A\mathbf R_{ss}\mathbf A^H$ has rank $K$. Adding $\sigma^2\mathbf I_M$ shifts every eigenvalue upward by $\sigma^2$ without altering eigenvectors: the top $K$ eigenvalues ($\lambda_i>\sigma^2$) span $\mathbf E_s$, and the bottom $M-K$ eigenvalues (equal to $\sigma^2$) span $\mathbf E_n$.

For any noise eigenvector $\vec e$, substituting $\mathbf R_{xx}\vec e=\sigma^2\vec e$ cancels the white-noise term, and left-multiplying by $\vec e^H$ gives $(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)=0$. Since $\mathbf R_{ss}\succ\mathbf 0$, we must have $\mathbf A^H\vec e=\vec 0$: every true steering vector is strictly orthogonal to $\mathbf E_n$ (Figure 95, left). Under colored noise $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$, pre-whiten both covariance and candidate steering vectors by $\mathbf R_{nn}^{-1/2}$ (see [E04-11](#e04-11)).

![Figure 95: MUSIC subspace orthogonality and spatial smoothing for coherent multipath](../figures_en/fig95_music_subspace_smoothing.png)

**Worked Example 4-4 (Minimal 3-Mic Check).** Take an $M=3$ half-wavelength ULA with one noiseless source at $0^\circ$ ($\vec a_0=[1,1,1]^\top$). Then $\mathbf R_{xx}=\vec 1\vec 1^\top$ has eigenvalues $(3,0,0)$ and orthonormal noise basis $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$, $\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$. At true angle $0^\circ$, both projections vanish and $P_{\mathrm{MU}}\to\infty$; at $30^\circ$ ($\vec a_{30}=[1,+\mathrm{j},-1]^\top$), squared projections sum to $1+5/3=8/3$, dropping the pseudospectrum to $0.375$.

#### Core Intuition: Coherent Multipath Collapse and 2-Line Spatial Smoothing Rescue

Look back at the proof's last step. If a wall reflection is a phase-locked coherent copy of the direct sound ($S_2=q S_1$), the rank of $\mathbf R_{ss}$ collapses from $2$ to $1$. Two independent sources that once spanned a 2D signal floor fuse into one **"merged monster"** (a single combined vector). The 2D floor collapses into a 1D stick, the noise subspace expands into the lost dimension, and standard MUSIC fails completely.

**"Two Faces Unmask the Merged Monster" — 4-Mic Mental Math Example.** Take an $M=4$ half-wavelength ULA receiving equal-amplitude, in-phase coherent waves from $-30^\circ$ and $+30^\circ$. Under the book-wide positive-exponent steering convention, their steering vectors are $\vec a(-30^\circ)=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ and $\vec a(+30^\circ)=[1,+\mathrm{j},-1,-\mathrm{j}]^\top$.

1. **The full 4-mic array sees only a rank-1 stick**: Locked in phase, the two waves always sum to one rigid vector:

$$\vec v=\vec a(-30^\circ)+\vec a(+30^\circ)=[2,\,0,\,-2,\,0]^\top.$$

No matter how many snapshots you collect, the noiseless covariance $\vec v\vec v^H$ has only one nonzero eigenvalue (rank $1$). Standard MUSIC can never resolve $-30^\circ$ and $+30^\circ$.

2. **Spatial smoothing slices the 4 mics into two overlapping 3-mic subarrays ($P=3, L=2$)**:
    - **First 3-mic subarray (Mics 1–3) sees "Face 1"**: $\vec u_1=[2,\,0,\,-2]^\top$.
    - **Second 3-mic subarray (Mics 2–4) sees "Face 2"**: $\vec u_2=[0,\,-2,\,0]^\top$.
3. **Check their inner product mentally—the two faces are $90^\circ$ orthogonal!**

$$\vec u_1^\top\vec u_2 = 2\times 0 + 0\times(-2) + (-2)\times 0 = \mathbf{0}!$$

Why did shifting over by one microphone expose the disguise? As the waves step across adjacent sensors, the $-30^\circ$ and $+30^\circ$ phasors spin in opposite directions ($+90^\circ$ vs. $-90^\circ$), breaking their locked alignment across subarrays. Averaging the two $3\times 3$ subarray covariances $\mathbf R_{\mathrm f}=\frac{1}{2}(\mathbf R_{1:3}+\mathbf R_{2:4})$ immediately restores a 2D signal floor (eigenvalues recover from $[8,0,0,0]$ to $[4,2,0]$), reviving both $\pm 30^\circ$ MUSIC peaks!

![Figure 195: Spatial smoothing "two faces unmask the merged monster" and MUSIC dual-peak recovery](../figures_en/fig195_music_spatial_smoothing_monster.png)

> **How to read Figure 195**: (a) The full $4$-mic array locks onto rank-1 vector $[2,0,-2,0]^\top$, while blue and green boxes extract overlapping $3$-mic subarrays. (b) Those two subarray vectors are $90^\circ$ orthogonal ($\vec u_1^\top\vec u_2=0$), lifting rank back from $1$ to $2$. (c) Computed MUSIC pseudospectra: dashed red unsmoothed MUSIC collapses on $\pm 30^\circ$, whereas solid green two-line forward smoothing restores both needle peaks cleanly.

**Forward–Backward Spatial Smoothing (FBSS) and Sensor Capacity.** Splitting a ULA into $L$ overlapping $P$-element subarrays ($M=P+L-1$) requires $L\ge K$ and $P>K$, needing $M\ge 2K$ sensors for forward smoothing alone (capacity $\lfloor M/2\rfloor$). Exploiting ULA centrosymmetry with anti-diagonal exchange matrix $\mathbf J$, **Forward–Backward Spatial Smoothing (FBSS)** averages $\mathbf R_{\mathrm f}$ with its conjugate-reversed copy ([Pillai and Kwon, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17496)):

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J\mathbf R_{\mathrm f}^*\mathbf J\big).\tag{4-18}$$

Under generic phases, FBSS lowers the minimum sensor count to $M\ge\lceil 3K/2\rceil$ (capacity $\lfloor 2M/3\rfloor$) at the cost of reduced subarray aperture, though degenerate special phases can still lose rank (see [E04-04](#e04-04)).

**12-Line Self-Contained MUSIC + 2-Line Spatial Smoothing Micro-Code (Watch the `eigh` Ascending Trap!).** Note that `np.linalg.eigh` returns eigenvalues in **ascending order**, so the noise subspace occupies the **leading columns** `evecs[:, :P - K]`. Slicing `evecs[:, K:]` by mistake treats signal eigenvectors as noise and carves deep notches at the true directions! Run the full interactive demo in [Micro-Toy 05](../micro_toys/toy05_music_spatial_smooth.py):

```python
import numpy as np

def music_fss_db(R, K=2, smooth=True, grid_deg=np.linspace(-90, 90, 361)):
    # 1. Two-line forward spatial smoothing: average two 3-mic subarrays to restore rank 2
    Rm = 0.5 * (R[:3, :3] + R[1:4, 1:4]) if smooth else R
    P = Rm.shape[0]
    # 2. eigh returns ascending order: first P-K columns are the noise subspace!
    _, evecs = np.linalg.eigh(Rm)
    En = evecs[:, : P - K]
    # 3. Project all candidate angles onto the noise subspace and invert
    A = np.exp(+1j * np.pi * np.arange(P)[:, None] * np.sin(np.deg2rad(grid_deg)))
    denom = np.real(np.sum(A.conj() * ((En @ En.conj().T) @ A), axis=0))
    spec = 1.0 / np.maximum(denom, 1e-12)
    return 10.0 * np.log10(spec / spec.max())
```

```bash
# Watch 2-line smoothing revive (-20°, +25°), then trigger coherent collapse and reversed eigh slicing
python micro_toys/toy05_music_spatial_smooth.py --en
python micro_toys/toy05_music_spatial_smooth.py --break coherent_sources --en
python micro_toys/toy05_music_spatial_smooth.py --break wrong_order --en
python micro_toys/toy05_music_spatial_smooth.py --student --en
```

#### root-MUSIC: Polynomial Root-Finding for ULAs

On a ULA, **root-MUSIC** replaces angular grid scanning with polynomial root-finding. Under our positive-exponent convention, set $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$, $\vec a(z)=[1,z,\dots,z^{M-1}]^\top$, and noise projector $\mathbf Q=\mathbf E_n\mathbf E_n^H$. Since $z^*=z^{-1}$ on the unit circle $|z|=1$, extending $\vec a^H(z)\mathbf Q\vec a(z)=0$ and multiplying by $z^{M-1}$ yields a degree-$2(M-1)$ polynomial whose coefficients sum along diagonals of $\mathbf Q$:

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

Hermitian symmetry of $\mathbf Q$ enforces $c_{-r}=c_r^*$, pairing every off-circle root as a **conjugate-reciprocal pair** $(z_0,1/z_0^*)$ straddling $|z|=1$. Noiseless sources are double roots on $|z|=1$ that split into tight mirror pairs under noise. Picking the $K$ inside-circle roots closest to $|z|=1$ yields grid-free angles $\hat\theta_k=\arcsin\bigl(\frac{\lambda}{2\pi d}\arg z_k\bigr)$ (exact $3$-mic factoring $p(z)=-\frac{1}{3}(z-1)^2(z^2+4z+1)$ appears in [E04-19](#e04-19)).

> For broadband speech, the lightest incoherent extension sums noise-projection denominators across frequencies, $P_{\mathrm{incoh}}(\theta)=[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2]^{-1}$, avoiding inflated weight on noisy bins. On a first pass, jump straight to [§4.6.5 Source-Count Estimation](#sec-4-6-5); read §§4.6.2–4.6.4 on demand.

<a name="sec-4-6-2"></a>

#### 4.6.2 Rotational Invariance Subspace Methods (LS/TLS-ESPRIT and UCA-ESPRIT) `[★★ Advanced]`

When an array contains two identical subarrays translated by $\Delta d$ (such as the first $P$ and last $P$ sensors of a ULA), **ESPRIT** ([Roy and Kailath, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.32276)) turns physical translation into complex phase rotation $\zeta_k=e^{+\mathrm{j}2\pi\Delta d\sin\theta_k/\lambda}$. One eigendecomposition then yields all source angles without grid scanning.

A $3$-mic toy example shows the mechanism instantly. For a $30^\circ$ source on a half-wavelength ULA, $\vec a=[1,\mathrm{j},-1]^\top$: the first two rows $\vec e_1=[1,\mathrm{j}]^\top$ and last two rows $\vec e_2=[\mathrm{j},-1]^\top=\mathrm{j}\vec e_1$ differ by rotation $\Psi=\mathrm{j}$, whose phase $+\pi/2$ inverts straight back to $30^\circ$. For multiple sources, extract the joint signal subspace $\mathbf E_s=\mathbf A\mathbf T$ from the **full-array covariance** before slicing with selection matrices $\mathbf J_1,\mathbf J_2$ (eigendecomposing subarrays separately breaks similarity; see [E04-13](#e04-13)):

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$u_k=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).\tag{4-21}$$

Because similarity transform $\mathbf T^{-1}\mathbf D\mathbf T$ preserves eigenvalues exactly, the $K$ eigenvalues of $\boldsymbol\Psi$ equal $\zeta_1,\dots,\zeta_K$. Under finite snapshots, Least Squares (LS) and Total Least Squares (TLS, via right singular blocks $\mathbf V$ of $[\mathbf E_{s1},\mathbf E_{s2}]$) give

$$\widehat{\boldsymbol\Psi}_{\mathrm{LS}}=\mathbf E_{s1}^{+}\mathbf E_{s2},\qquad
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}=-\mathbf V_{12}\mathbf V_{22}^{-1}.\tag{4-22}$$

![Figure 141: root-MUSIC unit-circle roots and ESPRIT translational subarray invariance](../figures_en/fig141_root_music_esprit_geometry.png)

> **How to read Figure 141**: Left shows $8$-mic root-MUSIC roots in the complex plane—two green signal stars hug $|z|=1$ (upper half-plane at $+34.0^\circ$, lower half-plane at $-26.0^\circ$) with exterior reciprocal partners, while spurious red circles stay well off the unit circle. Right shows a $6$-mic ULA split into shifted subarrays $1$–$5$ and $2$–$6$, solving $\mathbf U_{S2}=\mathbf U_{S1}\boldsymbol\Psi$ under the book-wide positive-exponent convention $\phi_k=e^{+\mathrm{j}\kappa\Delta\sin\theta_k}$ of Eqs. (4-19)–(4-20).

**Uniform Circular Array Phase-Mode ESPRIT (UCA-ESPRIT).** An open UCA (radius $r$, mounting angles $\gamma_m=2\pi m/M$, $0$-based indexing, polar angle $\varphi=\pi/2-\theta$) lacks element-domain shift invariance. Taking a spatial DFT around the ring and applying cylindrical-Bessel radial equalization $w_n=1/[\mathrm{j}^n J_n(\kappa r)]$ (matrix $\mathbf B_{\mathrm{pm}}$) converts the manifold into a Vandermonde phase-mode vector, restoring rotational invariance ([Mathews and Zoltowski, *IEEE TSP*, 1994](https://doi.org/10.1109/78.317861)):

$$\begin{aligned}
b_n(\varphi)&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)
=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\varepsilon_n(\varphi),\\
\tilde{\vec a}(\varphi)&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)
\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

Because radial equalization is non-unitary, whiten by mode noise covariance $\mathbf W_n=\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$ before eigendecomposition and unwhiten afterward. Open circular arrays also exhibit singular zero frequencies wherever $J_n(\kappa r)=0$ (see [E04-22](#e04-22) for $M=8$ vs. $M=4$ aliasing).

<a name="sec-4-6-3"></a>

#### 4.6.3 Wideband Coherent Subspace Focusing (CSSM / RSS / WAVES / TOPS) `[★★ Advanced]`

Because one direction maps to different steering manifolds across frequency, directly averaging narrowband covariances blurs spatial peaks. The **Coherent Signal-Subspace Method (CSSM)** ([Wang and Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667)) maps every frequency bin onto a reference frequency $f_0$ via focusing matrices $\mathbf T_j$ before averaging, pooling snapshots and decorrelating coherent multipath. **RSS** ([Hung and Kaveh, 1988](https://doi.org/10.1109/29.1655)) enforces unitary focusing $\mathbf T_j\mathbf T_j^H=\mathbf I_M$ via SVD ($\mathbf T_j=\mathbf V\mathbf U^H$) so white noise is not colored (Figures 48–49).

Alternatively, **TOPS** ([Yoon et al., 2006](https://doi.org/10.1109/TSP.2006.872581)) avoids preliminary focusing angles by shifting the reference signal subspace across frequencies with diagonal phase matrices $\boldsymbol\Phi(\Delta f_j,\theta)$ and testing rank deficiency (full Procrustes, WAVES, and TOPS proofs live in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-2-1)):

$$\begin{aligned}
\mathbf R_{xx,f}&=\frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H
=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H
+\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H.
\end{aligned}\tag{4-24}$$

$$\begin{aligned}
\mathbf D(\theta)&=\Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\,\ldots,\,\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
\end{aligned}\tag{4-25}$$

![Figure 48: Signal and noise eigenvalues after non-unitary focusing](../figures_en/fig48_focus_noise.png)

![Figure 49: Dual-frequency steering vectors and unitary focusing for coherent sources](../figures_en/fig49_coherent_frequency_rank.png)

> **How to read Figures 48 and 49**: Figure 48 shows the hazard of non-unitary focusing. Without whitening, an orthogonal pure-noise axis inflates to power $5$, overtaking the true signal axis at $3$ until whitened or made unitary ([E04-17](#e04-17)). Figure 49 shows dual-frequency decorrelation. Individual $1\ \mathrm{kHz}$ and $3\ \mathrm{kHz}$ covariances in (a) and unfocused averaging in (b) stay rank $1$ ($\lambda_1=8.0$). In (c), unitary focusing aligns the $3\ \mathrm{kHz}$ elements so orthogonal source ratios ($-\mathrm{j}$ vs. $+\mathrm{j}$) restore full rank $2$ ($\lambda_1=\lambda_2=4$, [E04-18](#e04-18)).

<a name="sec-4-6-4"></a>

#### 4.6.4 Direct-Path Screening in Heavy Reverberation (DPD / DP-RTF / CDR) `[★★ Advanced]`

In heavy reverberation, another strategy screens for clean direct-path time–frequency bins before estimating DOA. Keep one caveat in mind: rank-$1$ covariance or unit coherence at a single bin does not guarantee direct sound alone, because a direct wave plus one coherent reflection is still rank $1$ (counterexample in [E04-20](#e04-20)). Full derivations of these three screeners live in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-2-3):

1. **Direct-Path Dominance (DPD)** ([Nadiri and Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)): Smooths locally over time and adjacent frequencies in the spherical-harmonic domain and retains onset bins whose top singular-value ratio $\sigma_1/\sigma_2$ exceeds a threshold (Figure 142(a)).
2. **Direct-Path Relative Transfer Function (DP-RTF)** ([Li et al., 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)): Uses the cross-relation of frame-domain Convolutive Transfer Functions (CTFs) to eliminate the unknown source sequence. For $Q=2$ taps, linear regression recovers the leading direct ratio $b_0/a_0$ ([E04-21](#e04-21)):

$$\vec z_p=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\qquad
\vec g=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\qquad
y_p=\vec z_p^\top\vec g.\tag{4-26}$$

3. **Dual-Mic Blind Coherent-to-Diffuse Ratio ($\mathrm{CDR}_{\mathrm{nodir}}$)** ([Schwarz and Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)): Exploits known diffuse coherence $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$ and unit-modulus direct coherence $|\Gamma_s|=1$ to eliminate the unknown DOA and yield closed-form DRR weights $w_{\mathrm{CDR}}=\hat\gamma/(\hat\gamma+1)$ (unidentifiable near DC where $|\Gamma_n|\ge 1-\varepsilon_{\mathrm{cdr}}$; see [E04-23](#e04-23)):

$$\begin{aligned}
a&=|\Gamma_x-\Gamma_n|^2,\qquad
b=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad
c_0=|\Gamma_x|^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
\end{aligned}\tag{4-27}$$

<a name="sec-4-6-5"></a>

#### 4.6.5 Source-Count Estimation (AIC and MDL Information Criteria)

MUSIC, ESPRIT, and TOPS all require knowing the independent source count $K<M$ up front. Manual eigenvalue-gap thresholds wobble badly at low SNR. Under $N\ge M$ independent complex-Gaussian snapshots and white noise, [Wax and Kailath (*IEEE TASSP*, 1985)](https://doi.org/10.1109/TASSP.1985.1164557) derived threshold-free **AIC** and **MDL** criteria.

**Core intuition: measure tail flatness via arithmetic vs. geometric mean.** For each candidate count $k\in\{0,\dots,M-1\}$, treat the trailing $M-k$ eigenvalues as the white-noise tail and compute their arithmetic mean $a_k$ and geometric mean $g_k$:

$$a_k=\frac{1}{M-k}\sum_{i=k+1}^{M}\hat\lambda_i,\qquad
g_k=\left(\prod_{i=k+1}^{M}\hat\lambda_i\right)^{1/(M-k)}.\tag{4-28}$$

Ideal white noise spreads equal power across all noise axes, producing a flat row of bars. By the AM–GM inequality, $a_k/g_k\ge 1$ always, with equality ($a_k/g_k=1$, $\ln(a_k/g_k)=0$) **if and only if every tail eigenvalue is identical**. Quick mental check: a flat tail $[1,1]$ gives $a/g=1$, while leaking one signal into the tail $[9,1]$ gives arithmetic mean $5$ and geometric mean $3$, raising $a/g=5/3\approx 1.67$ as an immediate alarm!

Adding the real-valued parameter count $\nu_k=k(2M-k)+1$ (dropping constant $+1$) for a $k$-dimensional complex subspace gives the complex-Gaussian AIC and MDL scores:

$$\begin{aligned}
F_k&=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right),\\
\mathrm{AIC}(k)&=2F_k+2k(2M-k),\qquad
\mathrm{MDL}(k)=F_k+\frac{k(2M-k)}{2}\ln N,\\
\hat K&=\underset{0\le k<M}{\arg\min}\;\mathrm{Score}(k).
\end{aligned}\tag{4-29}$$

Doubling MDL onto AIC's twice-negative-log-likelihood scale ($2F_k+k(2M-k)\ln N$) reveals their division of labor. Whenever $N\ge 8$, $\ln N>2$, so **MDL penalizes complexity more heavily and is asymptotically consistent** (selecting true $K$ with probability approaching $100\%$). **AIC uses a lighter penalty**, missing fewer weak sources at small $N$ but retaining a nonzero overestimation probability even as $N\to\infty$.

**Worked Example 4-5 (MDL vs. AIC Divergence).** Let $M=4$ and $N=100$. On eigenvalues $[9,4,1.1,0.9]$, MDL scores across $k=0,1,2,3$ are $171.4,\,86.4,\,\mathbf{28.6},\,34.5$, bottoming cleanly at $k=2$. Widening the noise floor slightly to $[9,4,1.2,0.8]$ reduces $F_2$ by $4.08$: MDL (penalty jump $6.91$) holds firm at $\hat K_{\mathrm{MDL}}=2$ ($31.71<34.54$), whereas AIC (fit drop $8.16$ exceeding penalty jump $6$) overestimates $\hat K_{\mathrm{AIC}}=3$ ($30.0<32.16$). Remember their factor-of-2 scale difference and never compare raw AIC and MDL numbers directly; colored noise, coherence, and overlapping frames are tested in [E04-05](#e04-05) and [E04-06](#e04-06).

![Figure 142: Direct-path dominance (DPD) screening and AIC/MDL source-count elbow](../figures_en/fig142_dpd_reverb_aic_mdl.png)

> **How to read Figure 142**: (a) DPD screening across reverberant time–frequency bins. Green boxes keep direct-dominated onset bins ($\sigma_1/\sigma_2\ge 4.5$) for DOA, while pale bins discard reverberant tails. (b) Top plots descending $8$-mic eigenvalues split by a dashed red line into $2$ signal bars and $6$ flat noise bars. Bottom compares `AIC(k)/2` (dashed orange) and `MDL(k)` (solid blue) on one scale, both bottoming out at true $\hat K=2$.

<a name="sec-4-7"></a>

### 4.7 Sparse Recovery and Learning-Based Localization

When snapshots are scarce—even a single frame—**spatial sparsity priors** fill the gap. When heavy reverberation defies analytical propagation models, **data-driven deep networks** take over. The table below maps the three generations of localization methods:

| Generation | Representative Methods | Bottleneck Solved | Key Mathematical / Structural Shift | Core Dependency |
|---|---|---|---|---|
| **Gen 1: Classical Analytical (§§4.2–4.6)** | GCC/SRP-PHAT, Capon, MUSIC, ESPRIT | Fast single- or multi-source DOA under analytical wave models | Phase whitening, multi-pair voting, adaptive nulling, or subspace orthogonality | Calibrated geometry; subspace methods need sufficient snapshots, $K$, and white noise |
| **Gen 2: Sparse & Gridless (§4.7 early)** | LASSO, L1-SVD, OMP, SBL, FRIDA, ANM | Scarce/single snapshots and grid-quantization splitting | $\ell_1/\ell_{2,1}$ convex relaxation, automatic relevance pruning, or Toeplitz SDP | Spatial sparsity; discrete grids suffer off-grid mismatch; ANM has high SDP cost |
| **Gen 3: Neural SELD (§4.7 late)** | SELDnet, SALSA-Lite, CST-former, Neural-SRP, ACCDOA, SAID | Joint localization, event classification, and ranging in heavy reverberation | Physically aligned spectro-spatial features (FOA intensity / normalized IPD) + deep backbones | Training data must cover target array geometry and acoustics; verify cross-room generalization |

#### Sparse and Gridless Localization Essentials `[★★ Advanced]`

Over a dense angular dictionary $\boldsymbol\Phi\in\mathbb C^{M\times N_g}$ ($N_g\gg M$), complex **LASSO** uses the $\ell_1$ diamond geometry to zero out non-source grid points via ISTA soft-thresholding. **L1-SVD** ([Malioutov et al., 2005](https://doi.org/10.1109/TSP.2005.850882)) compresses multiple snapshots by SVD before applying row-joint $\ell_{2,1}$ sparsity. **OMP** selects atoms greedily at low cost but cannot backtrack, whereas **Sparse Bayesian Learning (SBL)** ([Gerstoft et al., 2016](https://doi.org/10.1109/LSP.2016.2598550)) assigns per-grid prior variances to prune atoms automatically without tuning one global regularization parameter.

All discrete dictionaries suffer **off-grid basis mismatch**. On an $8$-element ULA with a $5^\circ$ grid, an on-grid $10.0^\circ$ source snaps to one clean atom. Shifting to off-grid $12.5^\circ$ splits energy across $10^\circ$ ($49.1\%$) and $15^\circ$ ($50.9\%$), leaks spurious sidelobes, and raises the residual $1.75\times$ ([E04-24](#e04-24)).

**Gridless methods** recover continuous angles directly. **FRIDA** ([Pan et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952744)) handles arbitrary planar arrays via Bessel mapping and annihilating filters. **Atomic Norm Minimization (ANM)** ([Tang et al., 2013](https://doi.org/10.1109/TIT.2013.2277451)) casts continuous recovery as a Toeplitz semidefinite program (SDP) via Carathéodory–Vandermonde decomposition, though runtime scales steeply with $M$. Full SBL, ANM SDP, and Candès separation proofs live in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-3-1).

#### Learning-Based Localization and Neural SELD Evolution

Neural Sound Event Localization and Detection (SELD) progressed along two axes. First, **physically aligned front-end features** evolved from raw complex spectra to FOA pseudo-intensity vectors and **SALSA / SALSA-Lite** bin-aligned IPDs, paired with **CST-former** tri-axis attention or **Neural-SRP / IPDnet**. Second, **unified output representations** introduced single-track **ACCDOA** (encoding DOA in direction and activity in length) and multi-track **mACCDOA + ADPIT** for overlapping same-class events. Remember that ACCDOA vector length is neither physical distance nor a calibrated probability.

Before reusing open-source baselines, check the **DCASE Task 3 output contract** by edition. DCASE 2023 (STARSS23) evaluated direction only, and the 2024 edition added source distance. The 2025 edition then shifted to regular-video stereo with metric distance as its third component.

In 2026, the task advanced to [Semantic Acoustic Imaging](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes), predicting dense spatial energy masks from $4$-channel inputs. A representative system is **SAID** ([arXiv:2609.31492v1](https://arxiv.org/html/2609.31492v1), accepted at the DCASE 2026 Workshop; see the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#said-semantic-imaging)). A detailed model comparison table lives in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-3-3).

![Figure 143: Discrete off-grid leakage vs. gridless recovery and neural SELD ACCDOA vectors](../figures_en/fig143_sparse_gridless_seld_accdoa.png)

> **How to read Figure 143**: Left compares off-grid energy splitting and sidelobe leakage in a discrete dictionary against exact continuous gridless recovery. Right depicts the unified ACCDOA output vector, whose orientation reports azimuth and whose norm triggers event detection above threshold.

#### Four Deployment Checkpoints

Before shipping a localization pipeline or wrapping open-source libraries such as `pyroomacoustics`, `doatools`, or ODAS (catalogued in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)), pass four checks:

- **Axis and angle conventions**: Verify `(channel, dim)` coordinates, `(channel, freq, frame)` STFT layouts, and clockwise-from-$+y$ azimuth.
- **Ill-conditioning guards**: Raise relative loading or fall back smoothly to SRP-PHAT when Capon faces scarce snapshots so outputs never emit `NaN`.
- **Physical constants**: Log sample rate, channel wiring order, speed of sound, and active speech band together.
- **Cross-array validation**: Confirm that neural SELD beats analytical baselines on unseen rooms and arrays under matched metrics.

<a name="sec-4-8"></a>

### 4.8 Master Comparison and Resolution Boundaries

The table below compares all eight localization families across inputs, source-count priors, assumptions, and failure modes:

| Method | Input → Output | Needs Prior $K$ | Core Assumptions | Typical Failure Modes | Dominant Cost |
|---|---|---|---|---|---|
| GCC-PHAT | 2 channels → 1 main TDOA | No | Single dominant source, wideband, sync | Multi-source pairing, low-DRR false peaks, deadband noise boost | $O(N\log N)$ |
| SRP-PHAT | Multi-pair → spatial map | Rules for multi-peak | Accurate geometry & sound speed | Grid quantization, strong specular false peaks | $O(N_{\mathrm{grid}}M^2)$ (accelerable) |
| Bartlett | Covariance → conventional spectrum | No | Accurate steering manifold | Wide mainlobe, sidelobes bury weak sources | $O(TM^2+N_{\mathrm{grid}}M^2)$ |
| Capon | Covariance → adaptive spectrum | No | Invertible loaded SCM, accurate manifold | Scarce-snapshot instability, coherent multipath, mismatch | $O(M^3+N_{\mathrm{grid}}M^2)$ |
| MUSIC / root-MUSIC | Noise subspace → pseudospectrum / roots | **Yes** | $K<M$, full-rank sources, white noise | Wrong $K$, coherent collapse, calibration error | $O(M^3)$ (+ scan) |
| ESPRIT | Shifted / mode subarrays → parameters | **Yes** | Translational subarrays or mode eq. | Geometry mismatch, coherence, aliasing, Bessel nulls | $O(M^3)$ |
| Sparse / Gridless | Dictionary or SDP → sparse DOAs | Via regularizer | Spatial sparsity, minimum separation | Off-grid mismatch, SDP compute | Solver-dependent |
| Neural SELD | Spectro-spatial features → DOA / event / mask | Head-dependent | Training matches geometry & acoustics | Domain shift, uncalibrated confidence | Backbone-dependent |

When feeding DOA estimates downstream to Chapter 9 trackers or Chapter 5 beamformers, always attach **peak-to-background prominence**, **circular frame-to-frame consistency**, and a **VAD silence freeze gate**. Even a $3^\circ$ pointing error can trigger more than $20\ \mathrm{dB}$ of target self-cancellation inside a target-contaminated adaptive beamformer. Below we establish empirical resolution limits and theoretical CRLB floors before tackling beamforming and mismatch protection in [Chapter 5](05_beamforming.md).

<a name="sec-4-8-1"></a>

#### 4.8.1 Two-Source Resolution: Define Success First, Then Run Repeated Trials

To quantify close-source separation, place two uncorrelated narrowband sources at $\pm\Delta\theta/2$ before an $M=8$ half-wavelength ULA in free field. Run $200$ paired Monte Carlo trials per regime, counting success only when both peaks are detected with absolute error $\le 3^\circ$ each (reproduce via [E04-08](#e04-08)):

| Regime | Algorithm | $\Delta\theta=50^\circ$ | $\Delta\theta=15^\circ$ | $\Delta\theta=8^\circ$ (inside $14^\circ$ mainlobe) |
|---|---|---:|---:|---:|
| $20\ \mathrm{dB}$, $400$ snapshots | Bartlett | $200/200$ | $200/200$ | $0/200$ |
| $20\ \mathrm{dB}$, $400$ snapshots | Capon ($\alpha_{\mathrm{dl}}=10^{-6}$) | $200/200$ | $200/200$ | **$200/200$** |
| $20\ \mathrm{dB}$, $400$ snapshots | MUSIC ($K=2$) | $200/200$ | $200/200$ | **$200/200$** |
| $0\ \mathrm{dB}$, $64$ snapshots | Bartlett | $200/200$ | $197/200$ | $0/200$ |
| $0\ \mathrm{dB}$, $64$ snapshots | Capon ($\alpha_{\mathrm{dl}}=10^{-6}$) | $200/200$ | $200/200$ | $0/200$ |
| $0\ \mathrm{dB}$, $64$ snapshots | MUSIC ($K=2$) | $200/200$ | $200/200$ | **$99/200$** |

At high SNR with abundant snapshots, both Capon and MUSIC beat the Rayleigh mainlobe limit at $8^\circ$. Drop to $0\ \mathrm{dB}$ and $64$ snapshots, however, and Capon fails completely while MUSIC with exact $K=2$ falls to $49.5\%$. Claims of "super-resolution" mean little without stating SNR, snapshot count, and source-count priors.

<a name="sec-4-8-2"></a>

#### 4.8.2 Theoretical Precision Floor: Narrowband ULA and Wideband Knapp–Carter CRLB

The **Cramér–Rao Lower Bound (CRLB)** sets the variance floor that no locally unbiased estimator can beat for a given geometry, SNR, and observation length. Below are the closed-form bounds for a deterministic single source on a narrowband $M$-element ULA ([Stoica and Nehorai, 1989](https://doi.org/10.1109/29.17564)) and a stationary Gaussian wideband source on two channels (Knapp–Carter). Full block Schur-complement and Whittle second-derivative proofs appear in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-4-1):

$$\begin{aligned}
\eta(\theta)&=\frac{2\pi d}{\lambda}\cos\theta,\qquad
G_\theta=M(M^2-1)\eta^2(\theta),\\
\mathrm{CRLB}(\theta)&=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}\quad(\mathrm{rad}^2).
\end{aligned}\tag{4-30}$$

$$\sigma_\tau^2\ge\left[8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\right]^{-1}\quad(\mathrm{s}^2).\tag{4-31}$$

Remember four physical laws built into Eqs. (4-30)–(4-31):

1. **Endfire degradation**: As $\theta\to\pm 90^\circ$, $\cos\theta\to 0$ and the angular standard-deviation floor grows as $(\cos\theta)^{-1}$.
2. **Fixed spacing $1/M^3$ vs. fixed aperture $1/M$**: Adding sensors at fixed spacing $d$ expands aperture and slashes variance as $1/M^3$. Packing more sensors inside a fixed housing $D=(M-1)d$ improves variance only as $1/M$.
3. **Random-source low-SNR penalty**: A stochastic Gaussian source multiplies Eq. (4-30) by $(1+\frac{1}{M\cdot\mathrm{SNR}})$, degrading as $1/\mathrm{SNR}^2$ at very low SNR.
4. **Local curvature blind spot**: The CRLB measures curvature near truth only and does not flag global grating-lobe aliasing when $d>\lambda/2$ (see [E04-15](#e04-15) for single-channel local Fisher information).

**Worked Example 4-6 (6-Mic Tabletop Array CRLB).** Take $M=6$, $d=1.4\ \mathrm{cm}$, $f=1\ \mathrm{kHz}$, and $c=343\ \mathrm{m/s}$. At baseline $L_{\mathrm{snap}}=100$, $\mathrm{SNR}=10\ \mathrm{dB}$, and $\theta=0^\circ$, the denominator product equals $100\times 10\times 210\times 0.0658\times 1\approx 1.38\times 10^4$, giving variance floor $4.34\times 10^{-4}\ \mathrm{rad}^2$ and angular standard deviation **$1.19^\circ$**. Scaling is instant: dropping SNR by $10\ \mathrm{dB}$ raises the floor to $3.78^\circ$, gaining $10\ \mathrm{dB}$ or $10\times$ snapshots shrinks it to $0.38^\circ$, and steering to $60^\circ$ ($\cos 60^\circ=0.5$) doubles it to $2.39^\circ$.

![Figure 144: Two-source resolution threshold curves and narrowband ULA vs. wideband CRLB](../figures_en/fig144_resolution_threshold_crlb.png)

> **How to read Figure 144**: (a) Minimum resolvable separation vs. SNR. Horizontal dashed lines mark Rayleigh limits for $M=4$ ($30.0^\circ$) and $M=8$ ($14.5^\circ$). Solid $L=100$ MUSIC curves break well below Rayleigh at high SNR before climbing steeply at low SNR. (b) CRLB standard deviation vs. azimuth for $M=8, d=4\ \mathrm{cm}$. Narrowband $1.5\ \mathrm{kHz}$ at `0 dB` (dashed red) and `10 dB` (solid blue) versus $8$-bin wideband $1$–$4\ \mathrm{kHz}$ at `10 dB` (dash-dot green) confirms both $(\cos\theta)^{-1}$ endfire blow-up and wideband Fisher gains.

> **Chapter Summary and Cross-Chapter Handoff**: This chapter traced the full localization ladder—from dual-mic GCC-PHAT and multi-pair SRP-PHAT voting through Bartlett/Capon scanning, MUSIC/ESPRIT subspaces, and AIC/MDL counting to sparse recovery and neural SELD—anchored by empirical resolution trials and CRLB precision floors. Carrying these estimated bearings (and their unavoidable few-degree jitter) forward, [Chapter 5 (Beamforming)](05_beamforming.md) extracts target speech while guarding against mismatch self-cancellation, and [Chapter 9 (Source Tracking)](09_source-tracking.md) links single-frame DOAs into smooth dynamic tracks.

<a name="sec-4-9"></a>

### 4.9 Chapter Exercises

This section collects all 24 reproducible exercises for Chapter 4 in their original `E04-01`–`E04-24` order. To support a progressive self-study path without changing any exercise ID or anchor, the table below groups them in place into two tiers:

| Tier | Recommended Exercises | Core Topics Covered |
|---|---|---|
| **Foundational & Core** | `E04-01`–`E04-12`, `E04-14`–`E04-16`, `E04-19`–`E04-21` | GCC-PHAT sign & subsample alignment, SRP grids & geometric/GLS solvers, MUSIC/root-MUSIC/ESPRIT mechanics, AIC/MDL, two-source resolution, local CRLB, and DP-RTF |
| **★ Advanced & Research Extensions** | `E04-13`, `E04-17`, `E04-18`, `E04-22`, `E04-23`, `E04-24` | ESPRIT basis invariance, wideband unitary/non-unitary focusing, UCA phase modes & Bessel zeros ([Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)), blind CDR screening, $\ell_1$ off-grid mismatch, and SELD $F_{20^\circ}$ coupling |

<a id="e04-01"></a>

#### E04-01: Swapping Two Recordings—How Should the Delay Change?

At $f_s=16\ \mathrm{kHz}$, construct two signals so that Microphone $1$ arrives $3$ samples later than Microphone $2$ using leading zero-padding rather than circular shift. Run `gcc_phat` on both a single impulse and a fixed-seed broadband random sequence, then swap the channels and recompute. Also test how an all-zero silent input behaves and check the physical visible region for $d=4\ \mathrm{cm}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-01">
<summary>Hint and Full Solution (Vol. 3 · E04-01)</summary>

- **Starting hint**: Use the cross-spectrum conjugation convention $X_1(f)X_2^*(f)$ to check how swapping channels flips the phase slope and peak lag sign, then inspect the denominator guard on all-zero input and the physical delay ceiling for $d=4\ \mathrm{cm}$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-01](../solutions_en/exercises/ch04.md#e04-01)
</details>

<a id="e04-02"></a>

#### E04-02: Why Can Two Sources Produce Only One Large Eigenvalue?

Take a $4$-element half-wavelength ULA ($d=\lambda/2$) with two unit-power sources at $-30^\circ$ and $+30^\circ$ and zero sensor noise. Write out the $4\times 4$ population covariance $\mathbf R_{xx}$ and compute its descending eigenvalues for (i) uncorrelated sources ($\mathbf R_{ss}=\mathbf I_2$) and (ii) completely in-phase coherent sources ($\mathbf R_{ss}=\vec 1\vec 1^\top$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-02">
<summary>Hint and Full Solution (Vol. 3 · E04-02)</summary>

- **Starting hint**: Write the manifold matrix $\mathbf A$ from the $\pm 30^\circ$ steering vectors, then substitute both $\mathbf R_{ss}=\mathbf I_2$ and $\mathbf R_{ss}=\vec 1\vec 1^\top$ into $\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H$ to compare full-rank summation with rank-$1$ outer-product collapse $\vec v\vec v^H$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-02](../solutions_en/exercises/ch04.md#e04-02)
</details>

<a id="e04-03"></a>

#### E04-03: Can MUSIC Eliminate Ambiguity Caused by Sensor Spacing?

Widen the $4$-element ULA spacing to a full wavelength $d=\lambda$, and compare the steering vectors at $-30^\circ$ and $+30^\circ$. Add white noise $0.1\mathbf I_4$ to the rank-$1$ population covariance of a single true source, then compute the MUSIC pseudospectrum at both candidate directions.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-03">
<summary>Hint and Full Solution (Vol. 3 · E04-03)</summary>

- **Starting hint**: Evaluate the inter-element phase step $2\pi(d/\lambda)\sin\theta$ at $-30^\circ$ and $+30^\circ$ for $d=\lambda$ to see why the two steering vectors coincide under spatial aliasing, then test whether noise-subspace projection can separate them.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-03](../solutions_en/exercises/ch04.md#e04-03)
</details>

<a id="e04-04"></a>

#### E04-04: How Does Spatial Smoothing Restore a Two-Dimensional Signal Subspace?

Continuing E04-02's noiseless in-phase coherent two-source reception, extract two overlapping $3$-element subarrays $\{1,2,3\}$ and $\{2,3,4\}$ ($L=2,P=3$). Compute the forward spatially smoothed covariance $\mathbf R_{\mathrm{sm}}$, its eigenvalues, and its aperture cost. Then test whether Eq. (4-18)'s **Forward–Backward Spatial Smoothing (FBSS)** restores rank $2$ without subarray splitting ($L=1,P=4$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-04">
<summary>Hint and Full Solution (Vol. 3 · E04-04)</summary>

- **Starting hint**: Slice the 4-mic merged vector $\vec v$ into leading and trailing 3-mic subvectors to check their orthogonality and averaged outer product, then test whether $\mathbf J\vec v^*$ is linearly independent of $\vec v$ when $L=1$ in FBSS.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-04](../solutions_en/exercises/ch04.md#e04-04)
</details>

<a id="e04-05"></a>

#### E04-05: Recomputing MDL and Testing Invalid Inputs

Recompute all four MDL scores in Worked Example 4-5 of §4.6.5 ($M=4,N=100$, eigenvalues $[9,4,1.1,0.9]$), and mentally evaluate $\hat K$ for flat eigenvalues $[1,1,1,1]$. If all eigenvalues are scaled by a small positive constant $c>0$ (such as $c=10^{-6}$), does $\hat K$ change? If the smallest eigenvalue equals $0$, may one silently add a tiny constant and treat the output as standard MDL?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-05">
<summary>Hint and Full Solution (Vol. 3 · E04-05)</summary>

- **Starting hint**: Evaluate Eq. (4-29) for each candidate source count via the geometric-to-arithmetic mean ratio of trailing eigenvalues, then check how positive scaling $c>0$ cancels in the ratio while a zero eigenvalue breaks the logarithm.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-05](../solutions_en/exercises/ch04.md#e04-05)
</details>

<a id="e04-06"></a>

#### E04-06: How Does MDL Behave When Snapshots Truly Decrease?

Take a $4$-mic half-wavelength ULA with $f=1000\ \mathrm{Hz}$, $c=343\ \mathrm{m/s}$, and $d=0.1715\ \mathrm{m}$, observing two narrowband sources at $-30^\circ$ and $+30^\circ$. Compare seven statistical regimes: white-noise regimes fix per-channel variance at $1$ with independent source powers $p\in\{1,0.1\}$; the coherent regime shares one unit-power sequence across both sources; and the sourceless colored-noise regime sets covariance $\operatorname{diag}(9,4,1,1)$.

Form $\hat{\mathbf R}_{xx}=\frac{1}{N}\mathbf X\mathbf X^H$ from zero-mean circular complex Gaussian snapshots and pass it to `mdl_source_count` over $200$ trials each (see the [MDL repeated-trial script](../codes/chapters/ch04/examples/mdl_repeated_trials.py)). Verify population eigenvalues and explain all four failure mechanisms.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-06">
<summary>Hint and Full Solution (Vol. 3 · E04-06)</summary>

- **Starting hint**: Write down the population eigenvalues of all seven regimes first, then check how snapshot count $N$ scales the fit term $F_k$ versus the penalty $\frac{1}{2}k(2M-k)\ln N$ in Eq. (4-29) to isolate scarce-snapshot, weak-source, coherent, and colored-noise failures.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-06](../solutions_en/exercises/ch04.md#e04-06)
</details>

<a id="e04-07"></a>

#### E04-07: Computing 4-Mic Subsample Delays and Separating Ideal Phasors from Actual WAVs

Using the §4.2 $4$-mic ULA at $x=0,0.04,0.08,0.12\ \mathrm{m}$ with $\theta=30^\circ$, $c=343\ \mathrm{m/s}$, and $f_s=16\ \mathrm{kHz}$ (inter-element delay $58.309\ \mu\mathrm{s}=0.932945$ samples), examine a noiseless sixth harmonic at $f=6\times 383=2298\ \mathrm{Hz}$. By how many decibels does equal-weight averaging without alignment attenuate its amplitude?

Next read the four synthetic WAVs below and compute per-sample MSE relative to the noiseless reference on steady-state window $20$–$1980\ \mathrm{ms}$ (slice `320:31680`) for unaligned versus fractionally aligned averaging.

- [Noiseless Mic 1 Reference](../codes/chapters/ch04/audio/fractional_reference.wav) | [4-Channel Raw Array Input](../codes/chapters/ch04/audio/fractional_array.wav) | [Unaligned 4-Mic Average](../codes/chapters/ch04/audio/fractional_unaligned.wav) | [Geometrically Aligned 4-Mic Average](../codes/chapters/ch04/audio/fractional_aligned.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-07">
<summary>Hint and Full Solution (Vol. 3 · E04-07)</summary>

- **Starting hint**: Convert the inter-element delay into a per-sensor phase step $\Delta\phi=2\pi f\Delta\tau$ at $f=2298\ \mathrm{Hz}$ and evaluate the 4-mic equal-weight phasor sum; on the WAVs, slice the steady-state window first and distinguish unaligned cancellation from finite-order fractional-delay error.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-07](../solutions_en/exercises/ch04.md#e04-07)
</details>

<a id="e04-08"></a>

#### E04-08: Independent Replication and Single-Factor Ablation of Two-Source Resolution

Compute by hand the single-mic noise variance in the $20\ \mathrm{dB}$ setting of §4.8.1 and the percentage corresponding to $99/200$. Run the [two-source resolution Monte Carlo script](../codes/chapters/ch04/doa_resolution_trials.py) with `--snapshots 400 --snr-db 20` and `--snapshots 64 --snr-db 0` to reproduce the §4.8.1 table. Then perform single-factor ablations—fixing $0\ \mathrm{dB}$ while raising snapshots $64\to 400$, or fixing $64$ snapshots while raising SNR $0\to 20\ \mathrm{dB}$—to isolate what drives $8^\circ$ recovery.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-08">
<summary>Hint and Full Solution (Vol. 3 · E04-08)</summary>

- **Starting hint**: Convert the target SNR into single-mic white-noise variance $\sigma_n^2=10^{-\mathrm{SNR}/10}$, then vary snapshot count $N$ and SNR independently to compare finite-sample covariance jitter against noise power in restoring $8^\circ$ dual-peak resolution.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-08](../solutions_en/exercises/ch04.md#e04-08)
</details>

<a id="e04-09"></a>

#### E04-09: Hand-Calculating Least-Squares ESPRIT on Two-Row Subarrays

Given ideal single-source signal-subspace vector $\vec e=[1,\mathrm{j},-1]^\top$ on a $3$-mic half-wavelength ULA ($d=\lambda/2$), form $\vec e_1=[e_1,e_2]^\top$ and $\vec e_2=[e_2,e_3]^\top$. Next perturb only the third entry to $-0.9+0.1\mathrm{j}$ to model finite-snapshot noise. Compute $\vec e_1^H\vec e_1$, $\vec e_1^H\vec e_2$, the least-squares scalar operator $\hat\Psi$ (sole eigenvalue $\hat\zeta_1=\hat\Psi$), residual norm $\|\vec e_2-\vec e_1\hat\Psi\|_2$, and inverted azimuth for both cases.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-09">
<summary>Hint and Full Solution (Vol. 3 · E04-09)</summary>

- **Starting hint**: Compute the scalar least-squares operator $\hat\Psi=(\vec e_1^H\vec e_1)^{-1}(\vec e_1^H\vec e_2)$ from overlapping slices $\vec e_1,\vec e_2$, compare residual norms with and without perturbation, and invert azimuth from $\arg(\hat\Psi)=\pi\sin\hat\theta$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-09](../solutions_en/exercises/ch04.md#e04-09)
</details>

<a id="e04-10"></a>

#### E04-10: Do More Microphone Pairs Yield Equally Many Independent Delays?

Three microphones observe one point-source emission ($\tau_{ij}=t_i-t_j$), and independent pairwise peak picking gives $\vec z=[\hat\tau_{12},\hat\tau_{23},\hat\tau_{31}]^\top=[30,20,-40]^\top\ \mu\mathrm{s}$. Check loop closure and compute the least-squares closure projection. Next assume independent zero-mean arrival-time errors with common standard deviation $10\ \mu\mathrm{s}$, and derive the correlation coefficient between the two Mic-1-referenced TDOA errors.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-10">
<summary>Hint and Full Solution (Vol. 3 · E04-10)</summary>

- **Starting hint**: Test the loop-closure identity $\tau_{12}+\tau_{23}+\tau_{31}=0$ and distribute the closure residual uniformly across all three pairs via Lagrange multipliers; for correlation, express both referenced TDOA errors in terms of the shared error $e_1$ and independent terms $e_2,e_3$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-10](../solutions_en/exercises/ch04.md#e04-10)
</details>

<a id="e04-11"></a>

#### E04-11: Under Known Colored Noise, Is Whitening the Covariance Alone Enough?

On a $3$-element half-wavelength ULA ($a_m(\theta)=e^{+\mathrm{j}\pi m\sin\theta}$, $m=0,1,2$), place a unit-power $0^\circ$ target ($\vec a=[1,1,1]^\top$) in known colored noise $\mathbf R_{nn}=\mathbf I_3+9\vec b\vec b^H$. Here $\vec b=[1,\mathrm{j},-1]^\top$ is a power-$9$ interferer at $30^\circ$, giving $\mathbf R_{xx}=\vec a\vec a^H+\mathbf R_{nn}$ with $K=1$.

Write the Hermitian whitening matrix $\mathbf W$, and compare peak angles over $[-80^\circ,80^\circ]$ ($0.1^\circ$ grid) across plain MUSIC, covariance-only whitening, and joint covariance-and-steering whitening.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-11">
<summary>Hint and Full Solution (Vol. 3 · E04-11)</summary>

- **Starting hint**: Build the Hermitian whitening matrix $\mathbf W=\mathbf R_{nn}^{-1/2}$ from the eigendecomposition of $\mathbf R_{nn}$ so $\mathbf W\mathbf R_{nn}\mathbf W^H=\mathbf I_3$, then verify why transforming $\mathbf R_{xx}$ without also transforming candidate steering vectors $\vec a(\theta)$ breaks noise-subspace orthogonality.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-11](../solutions_en/exercises/ch04.md#e04-11)
</details>

<a id="e04-12"></a>

#### E04-12: Are Direct Spatial Summation and the "Nearest Grid Point" the Same Objective?

Solve two parts: (i) for a far-field dual-mic pair with $d=0.08575\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and true source at $30^\circ$ ($\tau_{12}=125\ \mu\mathrm{s}$), hand-calculate Eq. (4-7) scores across $f_1=1000\ \mathrm{Hz}$ and $f_2=2000\ \mathrm{Hz}$ for candidates $\{-30^\circ,0^\circ,30^\circ\}$.

(ii) On Figure 14's near-field $4$-mic uniform grid, compare the highest-scoring SRP grid node against the Euclidean nearest grid node. Microphones sit at $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$, the true source sits at $(5.5,3.8)\ \mathrm{m}$, the $90\times 68$ grid covers $x\in[-0.5,7.0]\ \mathrm{m}$ and $y\in[-0.5,5.2]\ \mathrm{m}$, and $\sigma_\tau=1/6000\ \mathrm{s}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-12">
<summary>Hint and Full Solution (Vol. 3 · E04-12)</summary>

- **Starting hint**: For part (i), map each candidate angle to its predicted delay $\tau_{12}(\theta)$ and average phase alignment across both bins via Eq. (4-7); for part (ii), compare Euclidean distance against minimizing total six-pair hyperbolic delay mismatch under anisotropic GDOP.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-12](../solutions_en/exercises/ch04.md#e04-12)
</details>

<a id="e04-13"></a>

#### E04-13: Why Do ESPRIT Directions Remain Invariant Under a Change of Subspace Basis?

On a $4$-element half-wavelength ULA with dual sources at $\mp 30^\circ$ ($\mathbf D=\operatorname{diag}(-\mathrm{j},+\mathrm{j})$), form a non-orthogonal basis $\mathbf E_s=\mathbf A\mathbf T$ via invertible $\mathbf T=\begin{bmatrix}1&1\\0&1\end{bmatrix}$. Hand-calculate operator $\boldsymbol\Psi$ in Eq. (4-20) and its eigenvalues, and explain why the two subarrays cannot be eigendecomposed separately. Then compute the aliased principal-branch ESPRIT angle when spacing widens to $d=\lambda$ for a true source at $40^\circ$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-13">
<summary>Hint and Full Solution (Vol. 3 · E04-13)</summary>

- **Starting hint**: Substitute $\mathbf E_{s2}=\mathbf A_1\mathbf D\mathbf T=\mathbf E_{s1}(\mathbf T^{-1}\mathbf D\mathbf T)$ into Eq. (4-20) to see why similarity preserves eigenvalues while separate subarray decompositions lose shared $\mathbf T$, then wrap the phase into $(-\pi,\pi]$ for $d=\lambda$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-13](../solutions_en/exercises/ch04.md#e04-13)
</details>

<a id="e04-14"></a>

#### E04-14: Gauss–Newton Update on a Square 4-Mic Array and GLS for Correlated TDOAs

Four microphones form a $1\ \mathrm{m}$ square at $(0,0),(1,0),(0,1),(1,1)\ \mathrm{m}$ with Mic $1$ as reference, initialized at center $\vec p_0=(0.5,0.5)\ \mathrm{m}$:

1. **Noiseless nonlinear one-step refinement**: With true source at $(0.4,0.7)\ \mathrm{m}$, hand-calculate one undamped unweighted Gauss–Newton step via Eqs. (4-10)–(4-11) and back-substitute to check the nonlinear residual.
2. **LS vs. GLS under correlated errors**: Place both true source and initial guess at $(0.5,0.5)\ \mathrm{m}$ with independent per-mic range-measurement standard deviation $\sigma=0.01\ \mathrm{m}$, giving reference-correlated covariance $\mathbf C=\sigma^2(\mathbf I_3+\vec 1\vec 1^\top)$. For measured residual $\vec z=[0.02,-0.01,0.03]^\top\ \mathrm{m}$, compare unweighted LS and GLS one-step updates and error covariances.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-14">
<summary>Hint and Full Solution (Vol. 3 · E04-14)</summary>

- **Starting hint**: For part 1, compute the four unit line-of-sight vectors $\vec v_i$ at $(0.5,0.5)\ \mathrm{m}$ to assemble Jacobian $\mathbf J$ and solve Eq. (4-10); for part 2, insert inverse covariance $\mathbf C^{-1}$ via Sherman–Morrison into the normal equations and compare LS vs. GLS covariance.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-14](../solutions_en/exercises/ch04.md#e04-14)
</details>

<a id="e04-15"></a>

#### E04-15: Computing a Local Delay CRLB Once the Full Model Is Specified

A single channel observes an $8$-sample real sequence ($n=0,\ldots,7$, $f_s=8000\ \mathrm{Hz}$): known cosine $s[n;\tau]=\cos[2\pi f_0(n/f_s-\tau)]$ ($f_0=1000\ \mathrm{Hz}$) plus i.i.d. real white Gaussian noise $\varepsilon[n]\sim\mathcal N(0,0.01)$. Derive the Fisher information and local standard-deviation lower bound around $\tau_0=0$, and distinguish it from global integer-period ambiguity.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-15">
<summary>Hint and Full Solution (Vol. 3 · E04-15)</summary>

- **Starting hint**: Differentiate $s[n;\tau]$ with respect to $\tau$ at $\tau_0=0$ to form the white-Gaussian Fisher information $I(\tau)=\sigma^{-2}\sum_n(\partial s[n;\tau]/\partial\tau)^2$, then explain why integer-period shifts $1/f_0$ create global ambiguities invisible to local curvature.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-15](../solutions_en/exercises/ch04.md#e04-15)
</details>

<a id="e04-16"></a>

#### E04-16: Can Broadband Resolve Two Identical Pure-Tone Delay Candidates?

Two microphones spaced by $d=0.20\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$, $f_s=16\ \mathrm{kHz}$, visible region $\pm 9.329446$ samples) observe true delay $l=+2$ samples ($+125\ \mu\mathrm{s}\leftrightarrow +12.378863^\circ$) versus a second visible candidate $l=-6$ samples ($-40.025240^\circ$). On unwindowed steady-state integer-period slice `8192:9216` ($1024$ samples), compare active-bin PHAT scores across the two synthetic stereo WAVs below:

- [Pure 2 kHz Dual-Channel](../codes/chapters/ch04/audio/doa_ambiguity_tone.wav) (only $k=128$ active) | [Broadband Multi-Sine Dual-Channel](../codes/chapters/ch04/audio/doa_ambiguity_broadband.wav) ($365$ active bins $k=20\ldots 384$)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-16">
<summary>Hint and Full Solution (Vol. 3 · E04-16)</summary>

- **Starting hint**: Verify that the lag gap $\Delta l=8$ samples equals an exact integer cycle ($2\pi$ phase) at $2\ \mathrm{kHz}$, then examine why summing PHAT phase alignment across $365$ broadband bins reinforces only the true delay while canceling the false lag.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-16](../solutions_en/exercises/ch04.md#e04-16)
</details>

<a id="e04-17"></a>

#### E04-17: If Steering Vectors Align Exactly, Does Focused Noise Stay White?

Recompute the exact $2\times 2$ example behind Figure 48 in §4.6.3: two microphones observe a broadside source with steering vector $\vec a=[1,1]^\top$ and single-frequency covariance $\mathbf R_{xx}=\vec a\vec a^H+\mathbf I_2=\begin{bmatrix}2&1\\1&2\end{bmatrix}$ at two frequencies.

Set $\mathbf T_1=\mathbf I_2$ and non-unitary $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$, and verify $\mathbf T_2\vec a=\vec a$. Hand-calculate Eq. (4-24)'s focused total covariance $\mathbf R_{xx,f}$, noise covariance $\mathbf R_{nn,f}$, and principal eigenvector, then build whitening matrix $\mathbf W$ to restore the true ordering.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-17">
<summary>Hint and Full Solution (Vol. 3 · E04-17)</summary>

- **Starting hint**: Substitute directly into Eq. (4-24) to separate focused signal covariance $\mathbf R_{ss,f}$ from focused noise $\mathbf R_{nn,f}=\frac{1}{2}(\mathbf I_2+\mathbf T_2\mathbf T_2^H)$, inspect how non-unitary focusing inflates the orthogonal noise axis, and jointly whiten by $\mathbf R_{nn,f}^{-1/2}$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-17](../solutions_en/exercises/ch04.md#e04-17)
</details>

<a id="e04-18"></a>

#### E04-18: Can Cross-Frequency Averaging After Unitary Focusing Restore Rank 2 for Coherent Sources?

Recompute the $4$-mic dual-frequency model behind Figure 49 in §4.6.3: set $d=0.1715\ \mathrm{m}$, $c=343\ \mathrm{m/s}$, and $f_s=16\ \mathrm{kHz}$, with coherent sources at $\mp 30^\circ$, Source 2 delayed by $4$ samples ($0.25\ \mathrm{ms}$) relative to Source 1, at $f_1=1\ \mathrm{kHz}$ and $f_3=3\ \mathrm{kHz}$. Hand-calculate averaged phasor-covariance eigenvalues before and after unitary row-permutation focusing $\mathbf P$ (row order `[0,3,2,1]`), and compare float versus 16-bit WAV readback on window `2400:29600`:

- [Source 1 Reference](../codes/chapters/ch04/focus_audio/focus_reference.wav) | [Delayed Source 2 Copy](../codes/chapters/ch04/focus_audio/focus_delayed_source.wav) | [Raw 4-Channel Array](../codes/chapters/ch04/focus_audio/focus_array.wav) | [Known-Component Unitary Focused 4-Channel](../codes/chapters/ch04/focus_audio/focus_known_focused.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch04/focus_audio/MANIFEST.json).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-18">
<summary>Hint and Full Solution (Vol. 3 · E04-18)</summary>

- **Starting hint**: Compute the distinct inter-source phase shifts induced by the $4$-sample delay at $1\ \mathrm{kHz}$ versus $3\ \mathrm{kHz}$, then check why aligning $f_3$ to $f_1$ with unitary permutation $\mathbf P$ lifts the frequency-averaged source covariance from rank $1$ to rank $2$.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-18](../solutions_en/exercises/ch04.md#e04-18)
</details>

<a id="e04-19"></a>

#### E04-19: Which Roots of the 3-Mic root-MUSIC Polynomial Represent True Directions?

Using Worked Example 4-4's $3$-element half-wavelength ULA with true source at $0^\circ$, noiseless projector $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$, and $z=e^{+\mathrm{j}\pi\sin\theta}$, write the quartic root-MUSIC polynomial $p(z)$ from Eq. (4-19). Factor it analytically to find all four roots, and separate true source roots from spurious noise roots.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-19">
<summary>Hint and Full Solution (Vol. 3 · E04-19)</summary>

- **Starting hint**: Sum the entries along each diagonal of $\mathbf Q$ to build the conjugate-symmetric polynomial, multiply by $z^2$ into a quartic, and factor out the repeated unit-circle root versus reciprocal-conjugate spurious roots.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-19](../solutions_en/exercises/ch04.md#e04-19)
</details>

<a id="e04-20"></a>

#### E04-20: Coherence Magnitude Equals 1—Why Does the MUSIC Peak Still Deviate from the Direct Path?

A single source hits a half-wavelength dual-mic array ($f=4\ \mathrm{kHz}$, $d=0.042875\ \mathrm{m}$) via equal-amplitude in-phase $0^\circ$ direct sound ($\vec a=[1,1]^\top$) and $30^\circ$ specular reflection ($\vec b=[1,\mathrm{j}]^\top$), forming $\vec v=\vec a+\vec b=[2,1+\mathrm{j}]^\top$. Find the noiseless rank, coherence magnitude, eigenvalue ratio after adding $0.1\mathbf I_2$ white noise, and single-source MUSIC false-peak angle. Cross-check the synthetic WAVs (see [reflection-experiment audio manifest](../codes/chapters/ch04/reflection_audio/MANIFEST.json)):

- [Common Source Reference](../codes/chapters/ch04/reflection_audio/reflection_reference.wav) | [Direct-Only Dual-Mic](../codes/chapters/ch04/reflection_audio/reflection_direct.wav) | [Known Reflection Component](../codes/chapters/ch04/reflection_audio/reflection_component.wav) | [Direct + Reflection Mixture](../codes/chapters/ch04/reflection_audio/reflection_mixed.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-20">
<summary>Hint and Full Solution (Vol. 3 · E04-20)</summary>

- **Starting hint**: Compute the noiseless rank and coherence magnitude from the composite vector $\vec v=[2,1+\mathrm{j}]^\top$, find the unique noise eigenvector orthogonal to $\vec v$, and match candidate steering phase to $\arg(v_2/v_1)$ to locate the biased MUSIC peak.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-20](../solutions_en/exercises/ch04.md#e04-20)
</details>

<a id="e04-21"></a>

#### E04-21: Recovering the Leading CTF Coefficient Ratio via Cross-Relation

At a fixed STFT frequency bin, set two 2-tap frame-domain CTFs $[a_0,a_1]=[1,1/2]$ and $[b_0,b_1]=[1+\mathrm{j},1/4-\mathrm{j}/2]$, driven by unknown source frames $[1,0,0,1]$ at $p=0,1,2,3$ ($0$ elsewhere). Assemble the $3\times 3$ system Eq. (4-26) over $p=1,2,3$ to solve for leading ratio $g_0=b_0/a_0$. Compare against full-response ratio $B(\omega)/A(\omega)$ at modulation frequency $\omega=\pi/2\ \mathrm{rad/frame}$, and inspect the design-matrix rank for a stationary exponential source $s_p=e^{+\mathrm{j}\omega p}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-21">
<summary>Hint and Full Solution (Vol. 3 · E04-21)</summary>

- **Starting hint**: Convolve the given 2-tap filters with the source sequence to obtain $x_p,y_p$ for $p=0,1,2,3$, assemble Eq. (4-26) over $p=1,2,3$ to solve for $\vec g$, and check why a single-frequency exponential source makes $x_{p-1}$ proportional to $x_p$ and drops regressor rank.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-21](../solutions_en/exercises/ch04.md#e04-21)
</details>

<a id="e04-22"></a>

#### E04-22: How Circular-Array Phase-Mode Transformation Produces Vandermonde ESPRIT

Consider an open UCA of radius $r=0.04\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$) at $\kappa r=1.0$ ($f\approx 1364.75\ \mathrm{Hz}$) with noiseless population covariance for a single source at $\theta=30^\circ$ ($\varphi=60^\circ$). Compute radial equalization weights $w_0,w_{\pm 1}$ for modes $n\in\{-1,0,+1\}$ from Eq. (4-23). Compare closed-form phase-mode ESPRIT azimuth bias for $M=8$ versus $M=4$, and find the first two cylindrical-Bessel singular zero frequencies of this open ring.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-22">
<summary>Hint and Full Solution (Vol. 3 · E04-22)</summary>

- **Starting hint**: Evaluate the radial equalization weights $w_n=1/(\mathrm j^n J_n(\kappa r))$ from Eq. (4-23), compare higher-order modal aliasing at $M=8$ versus $M=4$, and invert the first positive zeros of $J_0(\kappa r)$ and $J_1(\kappa r)$ into singular frequencies.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-22](../solutions_en/exercises/ch04.md#e04-22)
</details>

<a id="e04-23"></a>

#### E04-23: Closed-Form Reverberation Screening via Dual-Mic Direction-Free CDR

Under §4.6.4's dual-mic blind Coherent-to-Diffuse Ratio model ([Schwarz and Kellermann, *IEEE/ACM TASLP*, 2015, Eq. (25)](https://doi.org/10.1109/TASLP.2015.2418571)), start from $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$, set $u=1/\gamma$, and use $|\Gamma_s|^2=1$ to derive Eq. (4-27). Verify with exact rationals at $\Gamma_n=1/2$, $\Gamma_s=\mathrm{j}$, and true $\gamma=2$. Check the three boundaries of pure diffuse noise, high coherence ($\Gamma_x=0.999\mathrm{j}$), and the DC limit ($\Gamma_n=1$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-23">
<summary>Hint and Full Solution (Vol. 3 · E04-23)</summary>

- **Starting hint**: Solve $\Gamma_s=(1+u)\Gamma_x-u\Gamma_n$ and impose $|\Gamma_s|^2=1$ to eliminate the unknown DOA into a quadratic in $u=1/\gamma$, select the physical positive root, and test the pure-diffuse, high-coherence, and $\Gamma_n=1$ limits.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-23](../solutions_en/exercises/ch04.md#e04-23)
</details>

<a id="e04-24"></a>

#### E04-24: Off-Grid Basis Mismatch in $\ell_1$ Sparse DOA and SELD Location-Dependent $F_{20^\circ}$ Coupling

Verify two modern localization boundaries from §4.7 quantitatively using `exercise_04_24` in the [Chapter 4 experiment suite](../codes/chapters/ch04/chapter04_experiments.py):

1. **Off-Grid Basis Mismatch**: Consider an $M=8$ half-wavelength ULA ($d=\lambda/2$) with a coarse $5^\circ$ dictionary $\mathcal G=\{-60^\circ,-55^\circ,\ldots,+60^\circ\}$ of $N_g=25$ unit-norm columns $\vec\phi(\theta)=\frac{1}{\sqrt{8}}[1,e^{\mathrm{j}\pi\sin\theta},\ldots,e^{\mathrm{j}7\pi\sin\theta}]^\top$.

    Place a noiseless unit source **on-grid** at $\theta_{\mathrm{on}}=10.0^\circ$ versus **off-grid** at $\theta_{\mathrm{off}}=12.5^\circ$ (midway between $10^\circ$ and $15^\circ$). Solve complex LASSO $\min_{\vec s\in\mathbb C^{25}}\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1$ via deterministic complex ISTA ([Appendix C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3)) with $\mu=0.02$, step $\alpha=1/\|\boldsymbol\Phi\|_2^2$, and $1500$ iterations from $\vec s^{(0)}=\vec 0$.

    Compare three metrics: (a) recovered support sparsity ($|s_g|>10^{-6}$); (b) peak weight versus energy split across the adjacent $10^\circ$ and $15^\circ$ atoms; and (c) relative fitting residual $\|\vec y-\boldsymbol\Phi\vec s\|_2/\|\vec y\|_2$ and spurious sidelobe leakage.

2. **SELD Location-Dependent $F_{20^\circ}$ Coupling**: Given $N_{\mathrm{ref}}=4$ ground-truth sound events whose predicted classes all match truth, let DOA errors be $[5^\circ,12^\circ,19^\circ,24^\circ]$ under standard DCASE SELD threshold $T_{\mathrm{DOA}}=20^\circ$.

    Under location-dependent detection, a class-matched prediction exceeding $20^\circ$ counts simultaneously as $1$ false negative $\mathrm{FN}_{20^\circ}$ and $1$ false positive $\mathrm{FP}_{20^\circ}$. Compute location-dependent $F_{20^\circ}=\frac{2\,\mathrm{TP}_{20^\circ}}{2\,\mathrm{TP}_{20^\circ}+\mathrm{FP}_{20^\circ}+\mathrm{FN}_{20^\circ}}$, class-dependent recall $LR_{\mathrm{CD}}$, and mean error $LE_{\mathrm{CD}}$, then inspect the jump when the 4th error improves from $24^\circ$ to $18^\circ$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch04.md#e04-24">
<summary>Hint and Full Solution (Vol. 3 · E04-24)</summary>

- **Starting hint**: In part 1, inspect how complex ISTA splits energy across the neighboring $10^\circ/15^\circ$ atoms and leaks sidelobes when $\vec\phi(12.5^\circ)$ falls off-grid; in part 2, count predictions exceeding $20^\circ$ as both $\mathrm{FP}_{20^\circ}$ and $\mathrm{FN}_{20^\circ}$ to track the metric jump.
- **Full derivation and check**: See [solutions_en/exercises/ch04.md#e04-24](../solutions_en/exercises/ch04.md#e04-24)
</details>

---

> 📄 Page Info: 17 figures | [Back to Overview](00_overview.md)
