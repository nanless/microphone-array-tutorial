🌐 [简体中文](../chapters/04_doa-estimation.md) ｜ **English**

> Chapter 4 · [Overview](00_overview.md) | Previous: [Chapter 3](03_array-geometry.md) | Next: [Chapter 5](05_beamforming.md) · Math Prep: [Chapter 0 Gate 2A](00_math-foundations.md#sec-0-3)

---

## 4. Sound Source Localization (Direction of Arrival, DOA) and 3D Neural SELD

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the **G04-DOA Real-Audio Clinic** below, scan Figure 192, and follow **Track 1 Core Backbone** (`§4.1` → `§4.2` → `§4.3` → `§4.4` → `§4.5` → `§4.6.1` → `§4.6.5` → `§4.7` core neural SELD → `§4.8`). **Speech or ML engineers** can jump straight to [§4.2 streaming GCC-PHAT and ML guards](#sec-4-2), [§4.3 fast SRP-PHAT](#sec-4-3), [§4.6.1 FBSS spatial smoothing](#sec-4-6-1), [§4.7 modern neural DOA / 3D SELD / SAID](#sec-4-7), and [§4.8 resolution floors and selection matrix](#sec-4-8).
> - **Three Time Tiers**: **Skim 30 min** (audition G04-DOA, study Figure 192, and compare classical vs. neural paradigms) | **Deep Read 110 min** (work the two-bin PHAT, Chan–Ho WLS, FBSS rank proof, ADPIT, and AIC/MDL examples by hand) | **Hands-On 150 min** (run Toys 04/05 in `--mode real --en`, explore the DOA sandbox, and solve core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 3](03_array-geometry.md) array coordinates and manifolds. This chapter develops both classical physical localization and modern neural DOA / 3D SELD / semantic imaging through 2026. [Chapter 5](05_beamforming.md) feeds these angles into beamformers, [Chapter 9](09_source-tracking.md) links single-frame bearings into continuous tracks, and [Chapter 12](12_acoustic-imaging.md) extends dense radiation maps to industrial acoustic cameras.

### Chapter Navigation: Takeaways, Real-Audio Clinic (G04-DOA), and 30-Second Intuition Hook

**1. Chapter Goals and Balanced Classical–Neural Architecture.** Sound source localization separates two distinct physical tasks: finding a bearing and estimating full 3D coordinates. **Direction of Arrival (DOA)** estimates azimuth and elevation under a far-field plane-wave model. Full 3D localization also recovers range, which requires near-field wavefront curvature, distributed baselines, or reverberation-aware neural ranging.

Modern acoustic front ends combine two complementary pillars. The first pillar (~55% of this chapter) builds physical transparency through GCC-PHAT/ML, accelerated SRP-PHAT, two-stage geometry, Bartlett/Capon scanning, MUSIC/ESPRIT subspaces, direct-path screening, and sparse/gridless recovery. The second pillar (~45%) unpacks deep neural DOA, 3D Sound Event Localization and Detection (SELD), geometry-agnostic IPD networks, and 2026 Semantic Acoustic Imaging (SAID) with full tensor flows, training recipes, and streaming state budgets.

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§4.1` → `§4.2` → `§4.3` → `§4.4` → `§4.5` → `§4.6.1` → `§4.6.5` → `§4.7` (core neural SELD) → `§4.8` | Master delay signs, PHAT sharpening, SRP voting, Chan/GDOP geometry, Capon/MUSIC, AIC/MDL, SALSA-Lite + Multi-ACCDOA, and CRLB limits |
| **Track 2 · `[★★ Advanced & Frontier]`** | `§4.3` accelerators, `§4.6.2`–`§4.6.4`, `§4.7` (sparse/gridless & frontier backbones) | Master H-SRP/SVD/SMP-PHAT, TLS/UCA-ESPRIT, RSS/WAVES/TOPS, DPD/DP-RTF/CDR, L1-SVD/SBL/FRIDA/ANM, EINV2, CST-former, IPDnet2, SELD-Mamba, Stereo-SELD, and SAID |

**2. Core Notation and Acronym Quick Reference (Book-Wide `N1–N10` Convention).** Column vectors use arrows ($\vec a,\vec w,\vec x$), and the array manifold matrix is $\mathbf A\in\mathbb C^{M\times K}$. Spatial covariances use $\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$, with finite-snapshot estimates marked $\hat{\mathbf R}_{xx}$ to separate them from scalar cross-correlations $R_{x_1x_2}(\tau)$ and integer-lag sequences $R[l]$.

Microphone count is $M$ (default 1-based, $m=1,\dots,M$), source count is $K$, and STFT indices follow $[k,\ell]$ (frequency bin $k$ first, time frame $\ell$ second). Neural network tensors follow `[B, C, T, F]` where $B$ is batch size, $C$ is channel count, $T$ is frame count, and $F$ is one-sided frequency bins. Eigenvalues are ordered descending ($\lambda_1\ge\cdots\ge\lambda_M$), and absolute/relative diagonal loading use $\varepsilon_{\mathrm{dl}}$ (shortened to $\varepsilon$ when unambiguous) and $\alpha_{\mathrm{dl}}$.

| Acronym | Full Term and Role in This Chapter | Acronym | Full Term and Role in This Chapter |
|---|---|---|---|
| **TDOA / GCC-PHAT** | Time Difference of Arrival and Phase-Transform cross-correlation | **MUSIC / ESPRIT** | Subspace orthogonality and shift-invariance super-resolution estimators |
| **SRP-PHAT** | Steered Response Power fusing pairwise GCC-PHAT onto a spatial grid | **SELD / ACCDOA** | Sound Event Localization and Detection with activity-coupled Cartesian vectors |
| **DPD / DP-RTF** | Direct-Path Dominance and Direct-Path Relative Transfer Function screening | **FOA / SAID** | First-Order Ambisonics and Semantic Acoustic Imaging Detector (2026) |

**3. Opening Real-Audio Clinic (`G04-DOA`): Four Genuine Multichannel Room Captures (Zero Synthetic, Zero Oracle).** Before reading equations, lower your headphone volume and audition four real physical recordings in the v3 Real-Audio Clinic. Every clip below is drawn from public multichannel corpora—LOCATA, STARSS23, and RealMAN—and every angle estimate is computed strictly blindly without ground-truth masks or Oracle covariances. Full attributions and licenses appear in the [real-audio clinic notice](../assets/real_audio_clinic_v3/NOTICE.txt).

| Real-Audio Clinic Clip (`G04-DOA`, 16 kHz) | Source Corpus & Array | Blind Measured Estimates | Acoustic Challenge & Diagnostic Focus |
|---|---|---|---|
| 1. [LOCATA Task 1 Single Static Source](../assets/real_audio_clinic_v3/audio/g04doa_locata_t1_single.wav) | LOCATA Task 1 (DICIT 4-ch, 3.23 s, `-21.98 dBFS`) | **SRP-PHAT = `50.0°`** · **FBSS-MUSIC = `45.0°`** | Genuine conference room reverb causes a `5.0°` spread between wideband SRP and subspace MUSIC |
| 2. [LOCATA Task 2 Dual Simultaneous Talkers](../assets/real_audio_clinic_v3/audio/g04doa_locata_t2_dual.wav) | LOCATA Task 2 (DICIT 4-ch, 4.20 s, `-18.74 dBFS`) | **FBSS-MUSIC = `[-17.0°, -26.0°]`** | Two overlapping speakers `9.0°` apart resolved blindly under $K=2$ spatial smoothing |
| 3. [STARSS23 4-Ch FOA 3D Soundscape](../assets/real_audio_clinic_v3/audio/g04doa_starss23_foa_3d.wav) | STARSS23 4-ch FOA (virtual stereo, 4.20 s, `-38.66 dBFS`) | **Active IV: az = `-159.37°`, el = `+78.33°`** | Overlapping 3D acoustic events localized in azimuth and elevation via ACN/SN3D intensity |
| 4. [RealMAN Reverberant Indoor Array](../assets/real_audio_clinic_v3/audio/g04doa_realman_indoor.wav) | RealMAN OfficeRoom3 (4-ch moving, 3.45 s, `-26.15 dBFS`) | **SRP-PHAT = `2.0°`** · **FBSS-MUSIC = `2.0°`** | Reverberant Mandarin indoor capture where SRP-PHAT and FBSS-MUSIC agree to `0.0°` |

Inspect all four companion waveform-and-spectrogram clinic plots below. Notice how single-source harmonic bands in Task 1 and RealMAN differ sharply from the dense multi-speaker overlap in Task 2 and the broadband spatial events in STARSS23.

![G04-DOA Plot 1: LOCATA Task 1 real single-source waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g04doa_locata_t1_single.webp)

![G04-DOA Plot 2: LOCATA Task 2 dual simultaneous talkers waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g04doa_locata_t2_dual.webp)

![G04-DOA Plot 3: STARSS23 4-channel FOA 3D soundscape waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g04doa_starss23_foa_3d.webp)

![G04-DOA Plot 4: RealMAN reverberant indoor moving-talker waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g04doa_realman_indoor.webp)

Pair these real recordings with interactive experiments right away. Open the [DOA Estimation & Spatial Spectrum Sandbox](../assets/readme/lab/doa-lab.html?lang=en) to drag sources and observe Bartlett, Capon, MUSIC, and SRP-PHAT curves live, or run both chapter micro-toys directly on real clinic audio:

```bash
# Run Micro-Toy 04 (GCC-PHAT) and Micro-Toy 05 (FBSS-MUSIC) directly on real room recordings
python micro_toys/toy04_gcc_phat_vs_cc.py --mode real --en
python micro_toys/toy04_gcc_phat_vs_cc.py --real-wav assets/real_audio_clinic_v3/audio/g04doa_locata_t1_single.wav --en
python micro_toys/toy05_music_spatial_smooth.py --mode real --en
python micro_toys/toy05_music_spatial_smooth.py --real-wav assets/real_audio_clinic_v3/audio/g04doa_locata_t2_dual.wav --en
```

**4. 30-Second Intuition Hook: Why Ordinary Cross-Correlation Smears Out While GCC-PHAT Strikes Like a Needle.** Imagine saying "turn on the lamp" to a smart speaker in your living room. Speech energy clusters heavily in low-frequency vowel formants. Plain time-domain cross-correlation lets those slow waves swell the peak into a broad mound spanning over a dozen samples.

Add one early reflection off a glass wall, and that mound skews or sprouts false peaks everywhere. **GCC-PHAT** inserts one lightweight step: it normalizes every frequency bin of the cross-spectrum to unit magnitude $1$, leaving only phase to vote. Immediately, the wide mound collapses into a sharp needle aimed straight at the true delay.

Scan the five-algorithm classical roadmap in Figure 192 before diving into derivations. When heavy reverberation, overlapping same-class events, or joint event classification overwhelm analytical priors, jump ahead to the modern neural SELD and SAID architectures in [§4.7](#sec-4-7).

![Figure 192: One-glance decision tree for selecting a DOA localization algorithm](../figures_en/fig192_doa_algorithm_decision_tree.png)

> **How to read Figure 192**: Follow two branches—microphone count, then primary bottleneck—to lock in a classical baseline. With two mics and tight compute, take **GCC-PHAT**. With $M\ge 4$ mics in reverberant wideband speech, start with **SRP-PHAT**. Choose **Capon** for sidelobe suppression against strong interferers, and deploy **MUSIC** (add spatial smoothing for coherent multipath) or **ESPRIT** (shift-invariant subarrays, grid-free) for high-SNR close-source super-resolution.

> **Scope and Reproduction Note**: Opening `G04-DOA` clips use genuine public multichannel recordings processed blindly, while controlled exercises in §4.9 retain deterministic synthetic WAVs to isolate delay signs, phase aliasing, and rank algebra. General listening conventions live in the [15-Minute Quick-Start](00a_quickstart.md), and full CLI commands appear in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-4-1"></a>

### 4.1 Overview: Classical Physical and Modern Neural Families

Sound localization methods divide into four structural families according to how they fuse multichannel observations and prior acoustic knowledge:

```text
Sound Source Localization & 3D Semantic Spatial Perception
├── 1. Two-Stage TDOA + Geometry (§4.2, §4.4)
│     ├── Pairwise delay: CC / Roth / SCOT / PHAT / smoothed ML
│     └── Solvers: SX, Chan-Ho 2-stage WLS, LM iteration, GDOP, 1/r
├── 2. Spatial Scanning (§4.3, §4.5)
│     ├── Wideband pair voting: SRP-PHAT, H-SRP, SVD-PHAT, SMP-PHAT
│     └── Covariance beam scanning: Bartlett, Capon (MVDR scan)
├── 3. Subspace, Wideband Focusing & Direct-Path Screening (§4.6)
│     ├── Narrowband: MUSIC, FBSS, root-MUSIC, LS/TLS/UCA-ESPRIT
│     ├── Wideband & reverb: ISM, RSS-CSSM, WAVES, TOPS, DPD/DP-RTF/CDR
│     └── Source counting: AIC and MDL information criteria
└── 4. Sparse, Gridless & Modern Neural DOA / 3D SELD / SAID (§4.7)
      ├── Sparse/gridless: LASSO, L1-SVD, SBL (+sigma^2), FRIDA, ANM SDP
      ├── Features & heads: FOA IV, SALSA-Lite, Multi-ACCDOA + ADPIT
      └── Flagships (to 2026): EINV2, CST-former, IPDnet2, Neural-SRP,
          SELD-Mamba, Stereo-SELD (2025), and SAID imaging (2026)
```

Before deriving equations, Figure 11 compares Bartlett, Capon, and MUSIC spatial spectra on one narrowband two-source scene. Two uncorrelated sources sit at $-20^\circ$ and $+30^\circ$ ($50^\circ$ apart) before an $M=8$ half-wavelength Uniform Linear Array (ULA), with $20\ \mathrm{dB}$ input SNR and $400$ independent snapshots. Capon uses tiny relative diagonal loading for stability, and MUSIC receives the true count $K=2$.

![Figure 11: Comparison of DOA spatial spectrum estimators](../figures_en/fig11_doa_spectrum.png)

When reading Figure 11, separate the physical units on the two vertical axes first:

- **Figure 11(a) Beam-scanning spatial spectra (physical output power, dB)**: The solid blue Bartlett curve measures conventional delay-and-sum output power across azimuth. Its mainlobes are broad, leaving $-12$ to $-18\ \mathrm{dB}$ sidelobes. The dashed red Capon curve adaptively suppresses off-axis leakage at every look angle, sharpening both peaks and pushing the floor down near $-26\ \mathrm{dB}$.
- **Figure 11(b) MUSIC pseudospectrum (inverse orthogonality residual, dB)**: The solid green curve forms needle-sharp peaks at $-20^\circ$ and $+30^\circ$. Peak height measures only **orthogonality fit** to the noise subspace, not physical source power, so avoid comparing absolute dB heights across panels.

Never estimate the number of sources merely by counting spectral peaks. Sidelobes, coherent reflections, and finite-snapshot noise easily create false peaks or merge nearby peaks. MUSIC and ESPRIT require estimating $K<M$ beforehand ([§4.6.5](#sec-4-6-5)), whereas dual-mic cross-correlation needs no prior source count.

<a name="sec-4-2"></a>

### 4.2 GCC-PHAT: Pairwise Delay Estimation, Multi-Frame ML, and Subsample Refinement

#### Delay Sign Convention and Time- vs. Frequency-Domain Computation

We retain the book-wide coordinates of [Chapter 2 §§2.1–2.3](02_basics-signal-model.md#sec-2-1). Two microphones lie along the $x$-axis with Mic 1 at $x=0$ and Mic 2 at $x=d>0$. Broadside $+y$ defines $0^\circ$, and clockwise rotation toward Mic 2 ($+x$) gives positive azimuth $\theta>0$. Letting $\vec u$ point from the array toward the source, the plane wave travels along $-\vec u$, and arrival-time difference is $\tau_{ij}=t_i-t_j$.

Under the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, the relative delay referenced to Mic 1 and the $m$-th entry of the narrowband steering vector are

$$\tau_{m1}=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\qquad
a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}.$$

For a right-hand source ($\theta>0$), sound reaches Mic 2 first and Mic 1 later, so $t_1>t_2$ and $\tau_{12}=t_1-t_2>0$. Remember one physical rule of thumb: **$\tau_{12}>0$ means sound arrives at Mic 1 later than Mic 2**, so ideal waveforms satisfy $x_1(t)=x_2(t-\tau_{12})$.

To recover this offset in discrete time, slide $x_2[n]$ by integer lag $l$, multiply pointwise by $x_1[n]$, and sum to find the tightest alignment (conjugate $x_2^*[n-l]$ for complex baseband signals):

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

Be sure to conjugate the reference channel $X_2$ rather than $X_1$; reversing the conjugation flips every estimated angle left to right. Two rules govern discrete FFT linear cross-correlation. First, zero-pad sequences of lengths $N_1$ and $N_2$ to $N_{\mathrm{fft}}\ge N_1+N_2-1$ to avoid circular wrap-around. Second, reorder negative lags from the array tail to the left of lag zero, then crop the peak search to the physical visible region $|\tau|\le d/c$. Figure 28 verifies time-domain sliding against zero-padded FFT inversion for unweighted correlation ($\Phi(f)=1$).

![Figure 28: Equivalence of time-domain sliding correlation and zero-padded conjugate cross-spectrum IFFT](../figures_en/fig28_gcc_two_ways.png)

> **How to read Figure 28**: (a) In two $128$-sample waveforms, $x_1$ lags $x_2$ by exactly $4$ samples ($+0.25\ \mathrm{ms}$ at $16\ \mathrm{kHz}$). (b) Direct time-domain summation via Eq. (4-1) peaks at $+0.25\ \mathrm{ms}$ with value $1.0$. (c) Zero-padding to $N_{\mathrm{fft}}=256$ yields the cross-spectrum magnitude. (d) Inverting and unwrapping negative lags hits `+4` samples with double-precision agreement.

#### Core Intuition: Why GCC-PHAT Sharpens a Broad Lobe into a Needle

An ideal pure delay $x_1(t)=x_2(t-\tau_0)$ produces cross-spectrum $X_1(f)X_2^*(f)=|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}$, encoding the delay entirely in the linear phase slope $-2\pi\tau_0$. Ordinary cross-correlation ($\Phi(f)=1$) retains the source power envelope $|X_2(f)|^2$, inverting to the shifted autocorrelation $R_{x_2x_2}(\tau-\tau_0)$. **PHAT (Phase Transform)** sets $\Phi(f)=1/|X_1(f)X_2^*(f)|$, flattening every bin across bandwidth $[-B,B]$ to unit modulus $e^{-\mathrm{j}2\pi f\tau_0}$ so the inverse transform sharpens to $2B\operatorname{sinc}(2B(\tau-\tau_0))$.

**The "clock-hand" picture.** Think of $10$ frequency bins in the cross-spectrum as $10$ clock hands, where hand length is bin energy and hand angle is phase. In speech, the two low-frequency vowel hands are huge while the eight high-frequency hands are tiny. Even when the trial lag $\tau$ misses $\tau_0$ by $0.2\ \mathrm{ms}$, those two huge low-frequency hands barely rotate, leaving a **61%** complex resultant magnitude (and a **35.9%** real-part projection) that smears the peak into a broad mound (Figure 193(a)).

PHAT stretches all $10$ hands to **equal unit length $1$**. At the true delay $\tau=\tau_0$, the kernel $e^{+\mathrm{j}2\pi f\tau_0}$ aligns all $10$ hands at 3 o'clock for full constructive addition. Shift away by just $0.2\ \mathrm{ms}$, and the high-frequency hands spin far faster than the low ones, fanning the $10$ equal hands into a balanced wheel whose complex magnitude and real projection both cancel to **0%** (Figure 193(b)). Only a needle peak survives at $\tau_0$.

**Two-Bin Mental Math Example (55% Mound vs. Zero-Crossing).** Just two frequency bins prove the effect by hand. Let a source contain $f_1=1\ \mathrm{kHz}$ (low-frequency vowel, weight $10$) and $f_2=4\ \mathrm{kHz}$ (high-frequency consonant, weight $1$), with true delay $\tau_0=0$. Evaluate the normalized correlation at a small offset $\Delta\tau=125\ \mu\mathrm{s}$:

1. **Find each hand's rotation angle**:
    - The $1\ \mathrm{kHz}$ hand turns $1/8$ cycle: $2\pi\times 1\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi/4$ ($45^\circ$), projecting $\cos(\pi/4)=\frac{\sqrt 2}{2}\approx 0.707$.
    - The $4\ \mathrm{kHz}$ hand turns a half-cycle: $2\pi\times 4\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi$ ($180^\circ$), projecting $\cos(\pi)=-1$.
2. **Ordinary cross-correlation CC ($10:1$ energy weighting)**:

$$R_{\mathrm{CC}}(125\ \mu\mathrm{s})=\frac{10\times 0.707+1\times(-1)}{10+1}=\frac{6.07}{11}\approx \mathbf{0.552}\quad(\text{still a }55\%\text{ broad lobe}).$$

3. **GCC-PHAT whitening ($1:1$ equal weighting)**:

$$R_{\mathrm{PHAT}}(125\ \mu\mathrm{s})=\frac{1\times 0.707+1\times(-1)}{1+1}=\frac{-0.293}{2}\approx \mathbf{-0.146}\quad(\text{already below zero}).$$

At an offset of just $125\ \mu\mathrm{s}$ ($2$ samples at $16\ \mathrm{kHz}$), the low-frequency vowel holds ordinary CC up at $55\%$, while PHAT plunges past zero. Yet PHAT has a sharp **failure mode**: if a frequency band contains zero speech and pure noise (a noisy deadband), dividing blindly by $|G|$ inflates random noise phases into full unit-length hands that swamp the speech peak. Practical systems therefore combine PHAT with a speech-band mask and an adaptive denominator floor.

![Figure 193: Clock-hand phasor mechanism of GCC-PHAT whitening and two-bin vs. ten-bin comparison](../figures_en/fig193_gcc_phat_clock_phasors.png)

> **How to read Figure 193**: Top dials freeze $10$ frequency phasors at $\Delta\tau=0.2\ \mathrm{ms}$. In (a), two oversized red low-frequency arrows hijack ordinary CC, leaving a 61% complex resultant magnitude (35.9% real projection in panel (d)). In (b), PHAT equalizes all $10$ blue arrows so both complex magnitude and real projection cancel to 0%. Bottom plots trace the lag curves: (c) matches the two-bin mental example against the $0.5$ half-height line; (d) shows the ten-bin broadband needle cutting cleanly through the broad red mound.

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
# Baseline, real-audio mode, and two classic failures: removing PHAT or adding a noisy deadband
python micro_toys/toy04_gcc_phat_vs_cc.py --en
python micro_toys/toy04_gcc_phat_vs_cc.py --mode real --en
python micro_toys/toy04_gcc_phat_vs_cc.py --break no_phat --en
python micro_toys/toy04_gcc_phat_vs_cc.py --break noisy_deadband --en
python micro_toys/toy04_gcc_phat_vs_cc.py --student --en
```

#### Spectral Weighting, Multi-Frame Recursion, and Single-Frame ML Explosion Guard

Varying $\Phi(f)$ in Eq. (4-2) generates five classic delay estimators ([Knapp and Carter, *IEEE TASSP*, 1976](https://doi.org/10.1109/TASSP.1976.1162830)). Let $G_{ii}=\mathbb E[|X_i|^2]$ be auto-spectra and $G_{12}=\mathbb E[X_1X_2^*]$ be the cross-spectrum. The **magnitude-squared coherence** $|\gamma_{12}(f)|^2=|G_{12}|^2/(G_{11}G_{22})\in[0,1]$ measures linear correlation strength across channels:

| Weighting | Kernel $\Phi(f)$ | Motivation and Validity Boundary |
|---|---|---|
| Plain CC | $1$ | Robust for flat spectra; colored speech formants smear the main peak |
| Roth / SCOT | $1/(\hat G_{11}+\varepsilon)$ or $1/\sqrt{\hat G_{11}\hat G_{22}}$ | Whitens using smoothed auto-spectra; single-frame SCOT reduces to PHAT |
| **PHAT** | $1/(\lvert X_1X_2^*\rvert+\varepsilon)$ | Flattens spectral tilt; resilient to formants and moderate reverb; guard weak bins |
| **Maximum Likelihood (ML)** | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | PHAT times per-bin SNR confidence; asymptotically hits CRLB in Gaussian noise, breaks under multipath |

ML weighting follows an intuitive voting rule. It casts $9$ votes for a clean bin ($|\gamma_{12}|^2=0.9$) and only $0.11$ votes for a noisy bin ($|\gamma_{12}|^2=0.1$), muting pure-noise deadbands automatically. See the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-4-2) for the full Whittle likelihood proof.

**Streaming Multi-Frame Smoothing and VAD Freeze Rule.** Single-frame cross-spectra suffer high variance at low SNR. Production pipelines (such as ODAS and embedded speech front ends) maintain exponentially smoothed cross- and auto-spectra gated by voice activity probability $g_{\mathrm{vad}}[\ell]\in[0,1]$ and forgetting factor $\alpha\in[0.7,0.95]$:

$$\begin{aligned}
\hat G_{12}[k,\ell]&=\alpha\,\hat G_{12}[k,\ell-1]+(1-\alpha)\,g_{\mathrm{vad}}[\ell]\,X_1[k,\ell]X_2^*[k,\ell],\\
\hat G_{ii}[k,\ell]&=\alpha\,\hat G_{ii}[k,\ell-1]+(1-\alpha)\,g_{\mathrm{vad}}[\ell]\,|X_i[k,\ell]|^2,\qquad i\in\{1,2\}.
\end{aligned}$$

When $g_{\mathrm{vad}}[\ell]=0$, freeze the recursive accumulators and withhold detections. Feeding random silence-frame cross-correlation peaks into a downstream tracker collapses its covariance estimate.

**Why Single-Frame ML Explodes to `Inf`/`NaN`.** If you compute coherence on a single unsmoothed frame, then $|\hat G_{12}|^2 = |X_1 X_2^*|^2 \equiv |X_1|^2|X_2|^2 = \hat G_{11}\hat G_{22}$, forcing $|\hat\gamma_{12}|^2 \equiv 1$ at every bin. The ML denominator $1 - |\hat\gamma_{12}|^2$ vanishes identically and emits `Inf` or `NaN`. Always smooth $\hat G_{12},\hat G_{11},\hat G_{22}$ over at least $L\ge 5\text{--}15$ frames and clamp $|\hat\gamma_{12}|^2\in[0,\gamma_{\max}^2]$ with $\gamma_{\max}^2=0.99$.

Multi-frame PHAT also requires two safeguards. First, **per-frame normalization and cross-frame averaging do not commute**: normalizing first gives quiet frames equal vote with loud frames, whereas averaging cross-spectra first weights by speech energy. Second, given $g_{\max}=\max|G|$ and relative threshold $\delta=\varepsilon g_{\max}$, three denominator guards behave differently:

$$\begin{aligned}
\tilde G_{\mathrm{PHAT,add}}&=\frac{G}{|G|+\delta},&
\tilde G_{\mathrm{PHAT,floor}}&=\frac{G}{\max(|G|,\delta)},\\
\tilde G_{\mathrm{PHAT,gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&|G|\le\delta.
\end{cases}
\end{aligned}\tag{4-3}$$

At $|G|=\delta$, additive damping halves the modulus to $0.5$, flooring keeps unit modulus $1$, and hard gating zeros the bin. When debugging hardware, check **channel polarity** first: positive gain leaves the peak unchanged, but inverting polarity by $-1$ turns a signed correlation peak into a deep valley.

#### Exact Zero-Padded FFT Assembly, Subsample Interpolation, and Streaming Pseudocode

In the far-field front half-plane ($\theta\in[-90^\circ,90^\circ]$), inverting the path difference $c\tau_{12}=d\sin\theta$ yields azimuth:

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

Before calling $\arcsin$, verify the **physical visible region** $|\tau_{12}|\le d/c$. Peaks outside this interval violate direct-path geometry—typically due to reflections or clock drift—so restrict the search window to $|\tau|\le d/c$ rather than clamping silently to endfire $\pm 90^\circ$. Recall that one baseline retains front–back and 3D cone ambiguities ([§3.1](03_array-geometry.md#sec-3-1)).

At $f_s=16\ \mathrm{kHz}$ and $d=4\ \mathrm{cm}$, one sample period $T_s=62.5\ \mu\mathrm{s}$ jumps by $32.4^\circ$, making **subsample refinement** essential. Two closed-form options are standard: three-point parabolic interpolation around integer peak $l^*$ (skipping if curvature $D_R=0$), and **$U_{\mathrm{zp}}$-fold frequency zero-padding** on an even-$N$ one-sided spectrum $H_k$:

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

**Nyquist-Bin Halving Rule for $U_{\mathrm{zp}}$-Fold Zero-Padding.** To evaluate Eq. (4-5) with an $N_u=U_{\mathrm{zp}}N$ real inverse FFT, build a one-sided buffer `Z` of length $N_u/2+1$. Copy bins `0 : N//2` verbatim, set the original Nyquist bin to **half its real part** `Z[N//2] = 0.5 * real(G_w[N//2])`, and zero-fill `N//2 + 1 : N_u//2 + 1`. Halving the Nyquist bin splits its conjugate-symmetric weight evenly across positive and negative frequencies so `irfft(Z, n=N_u) * U_zp` matches the integer-lag samples to machine precision.

```text
X1, X2 [F] ──► VAD gate g_vad ──► Recursive EMA (G12, G11, G22, alpha=0.85)
                                        │
              ┌─────────────────────────┴──────────────────────────┐
              ▼                                                    ▼
   [PHAT: G12 / (|G12| + beta*P_floor)]     [ML: clamp |gamma|^2 <= 0.99]
              └─────────────────────────┬──────────────────────────┘
                                        ▼
   Bandpass mask (300-3500 Hz) + Zero-pad xU (halve Nyquist bin Z[N/2])
                                        │
                                        ▼
   irfft(Z, n=U*N)*U ──► Crop [-tau_max, +tau_max] ──► Peak tau_hat -> theta
```

```python
import numpy as np

def gcc_stream_step(X1, X2, state, mode="phat", alpha=0.85, upsample=16,
                    fs=16000, d_mic=0.06, c=343.0, vad_prob=1.0,
                    beta_floor=1e-3, gamma2_max=0.99, band_hz=(300.0, 3500.0)):
    """Streaming multi-frame GCC-PHAT/ML step with Nyquist-safe zero-padding."""
    F = len(X1)
    N = (F - 1) * 2
    w_upd = (1.0 - alpha) * float(vad_prob)
    state["G12"] = (1.0 - w_upd) * state["G12"] + w_upd * (X1 * np.conj(X2))
    state["G11"] = (1.0 - w_upd) * state["G11"] + w_upd * (np.abs(X1) ** 2)
    state["G22"] = (1.0 - w_upd) * state["G22"] + w_upd * (np.abs(X2) ** 2)

    G12, G11, G22 = state["G12"], state["G11"], state["G22"]
    mag = np.abs(G12)
    p_floor = beta_floor * float(np.mean(mag)) + 1e-12
    if mode == "phat":
        G_w = G12 / (mag + p_floor)
    elif mode == "ml":
        gamma2 = np.clip((mag ** 2) / (G11 * G22 + 1e-12), 0.0, gamma2_max)
        G_w = G12 * (gamma2 / ((mag + p_floor) * (1.0 - gamma2)))
    else:
        G_w = G12.copy()

    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    G_w = G_w * ((freqs >= band_hz[0]) & (freqs <= band_hz[1]))

    N_u = N * upsample
    Z = np.zeros(N_u // 2 + 1, dtype=np.complex128)
    Z[: N // 2] = G_w[: N // 2]
    Z[N // 2] = 0.5 * np.real(G_w[N // 2])
    cc = np.fft.irfft(Z, n=N_u) * upsample

    max_shift = int(np.ceil((d_mic / c) * fs * upsample))
    cc_win = np.concatenate([cc[-max_shift:], cc[: max_shift + 1]])
    peak_idx = int(np.argmax(cc_win)) - max_shift
    tau_sec = peak_idx / (fs * upsample)
    sin_th = float(np.clip(tau_sec * c / d_mic, -1.0, 1.0))
    return tau_sec, float(np.rad2deg(np.arcsin(sin_th))), cc_win
```

![Figure 12: GCC-PHAT delay estimation and subsample angle inversion](../figures_en/fig12_gcc_phat.png)

Trace the complete numerical chain in Figure 12 ($d=4\ \mathrm{cm}$, true source $\theta=30^\circ$, $f_s=16\ \mathrm{kHz}$):

- **(a) Two-channel waveforms**: Mic 2 (blue) arrives first; Mic 1 (red) trails by $\tau_0=d\sin 30^\circ/c\approx 58.3\ \mu\mathrm{s}$ ($0.933$ samples).
- **(b) $16\times$ refined GCC-PHAT**: Integer spacing is $62.5\ \mu\mathrm{s}$, which would misreport $32.4^\circ$ at lag $1$. Sixteen-fold interpolation refines the grid to $3.91\ \mu\mathrm{s}$ and locks onto fine bin $15$ at $\hat\tau_{12}=58.6\ \mu\mathrm{s}$, hugging the $58.3\ \mu\mathrm{s}$ truth line inside $\pm 116.6\ \mu\mathrm{s}$.
- **(c) Angle inversion**: Eq. (4-4) gives $\hat\theta\approx 30.16^\circ$, an error of only $0.16^\circ$.

Extending fractional delays to a $4$-mic ULA ($x=0,4,8,12\ \mathrm{cm}$, $\theta=30^\circ$) yields relative arrival times $0,\,-58.3,\,-116.6,\,-174.9\ \mu\mathrm{s}$, requiring causal alignment delays of $0,\,0.933,\,1.866,\,2.799$ samples to match Mic 1. Summing without subsample alignment severely attenuates high harmonics; see [Exercise E04-07](#e04-07) for exact phasor losses and companion WAVs.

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
- **Figure 13(b) Hit rate over 150 trials (95% Wilson intervals)**: Hit rates stay near $100\%$ at $\mathrm{DRR}=+6$ and $0\ \mathrm{dB}$, but drop to $33\%$–$45\%$ at $-6\ \mathrm{dB}$. At fixed low DRR, $T_{60}=0.8\ \mathrm{s}$ slightly edges out $0.1\ \mathrm{s}$ because spreading fixed reflection energy across a longer tail pushes energy outside the $64\ \mathrm{ms}$ window. In one physical room, increasing distance drops DRR sharply, so **always report $T_{60}$ and DRR together**.
- **Figure 13(c) Median peak contrast and interquartile bands**: Peak contrast $\max g/\operatorname{median}|g|$ separates cleanly into three tiers for $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$. Practical mitigation relies on syllable onsets, temporal tracking (Chapter 9), and direct-path screening in §4.6.4.

**Extension Glance `[★★ Advanced]`: Dual-Mic Time–Frequency Sparse Localization (WDO / DUET).** Picking one global GCC-PHAT peak per frame struggles with simultaneous talkers. When speakers rarely overlap in the same time–frequency bin (W-Disjoint Orthogonality, WDO), **DUET** ([Yılmaz and Rickard, *IEEE TSP*, 2004](https://doi.org/10.1109/TSP.2004.828896)) extracts instantaneous attenuation and delay from $X_2[k,\ell]/X_1[k,\ell]$ at active bins and clusters multiple peaks in a 2D histogram. Heavy reverberation blurs those clusters by eroding single-source dominance.

> A single microphone pair is easily fooled by one strong wall reflection at low DRR. Section 4.3 introduces multi-pair SRP-PHAT voting and its fast industrial accelerators.

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT: Multi-Pair Spatial Voting and Fast Acceleration Family

**Steered Response Power (SRP)** avoids hard per-pair peak picking. For every candidate position $\vec r$ on a spatial grid, it computes the geometric predicted delay $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$ for each pair $(i,j)$ and sums all pairwise GCC-PHAT scores at those predicted delays:

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

Why is a sum of pairwise cross-correlations called steered response **power**? Time-aligning whitened spectra with phase advances $e^{+\mathrm{j}2\pi f t_m(\vec r)}$, summing, and taking squared magnitude gives $|a+b|^2=(|a|^2+|b|^2)+2\operatorname{Re}\{ab^*\}$. The diagonal auto-power sum $\sum_m|\tilde X_m|^2$ is constant with respect to $\vec r$. Dropping that constant leaves cross-terms whose frequency integral equals twice the sum of pairwise GCC-PHAT scores ([DiBiase, 2000](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf)).

**Six-pair living-room voting intuition.** A $4$-mic rectangular array forms $B=6$ pairs, with a talker at $0^\circ$ and a strong glass reflection at $+45^\circ$. Even if pair $(1,2)$ gets fooled (scoring $0.70$ at $0^\circ$ vs. $0.85$ at $+45^\circ$), the other five differently oriented pairs scatter the reflection (averaging $0.25$ at $+45^\circ$) while voting consistently at $0^\circ$ ($0.75$ each). Total six-pair score: **$4.45$** at the true $0^\circ$ versus **$2.10$** at $+45^\circ$.

#### Discrete GEMV Formulation and Fast Accelerators (SRC, H-SRP, SVD-PHAT, SMP-PHAT)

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

Stacking all $B$ pairs and $F$ active bins into a vector $\bar{\vec g}\in\mathbb C^{BF}$ and precomputing steering matrix $\mathbf W\in\mathbb C^{N_{\mathrm{grid}}\times BF}$ with entries $W_{g,(p,k)}=e^{+\mathrm{j}2\pi f_k\tau_p(\vec q_g)}$ turns Eq. (4-7) into one complex matrix-vector multiply (GEMV), $\vec P_{\mathrm{SRP}}=2\operatorname{Re}\{\mathbf W\bar{\vec g}\}$. Naive GEMV costs $O(N_{\mathrm{grid}}BF)$, which becomes costly for large arrays or 3D volumes. Four complementary accelerators cut that cost by one to two orders of magnitude:

```text
Smoothed PHAT cross-spectra g_bar [B*F]
  ├──► Naive GEMV: Re(W @ g_bar)                   O(N_grid * B * F)
  ├──► SRC:        Random sample J0 -> keep top N0 Shrink bounding box
  │                iterate until box < eps_res     (fast, stochastic)
  ├──► H-SRP:      B pairwise IFFTs -> octree B&B  Exact global max
  │                max-heap bound U(V)>=max P(q)   (10x-50x speedup)
  ├──► SVD-PHAT:   Offline W ≈ U_r Sigma_r V_r^H   O(r*(B*F + N_grid))
  │                Online z = (S_r V_r^H) g_bar    (15x-100x speedup)
  └──► SMP-PHAT:   Merge identical/antiparallel    O(N_grid * B_uniq)
                   baselines b_ij -> B_uniq << B   (far-field only)
```

1. **SRC (Stochastic Region Contraction, Do et al., 2007)**: Draw $J_0$ random points (typically $J_0=1000\text{--}3000$) uniformly inside the 3D search box, evaluate SRP-PHAT, retain the top $N_0$ highest-scoring points (typically $N_0=100$), and shrink the bounding box around those $N_0$ survivors. Repeating $5\text{--}8$ contractions cuts grid evaluations by $10\times\text{--}30\times$ with tiny memory footprint, though sparse initial sampling can miss narrow peaks in heavy clutter.

2. **H-SRP (Hierarchical Branch-and-Bound Octree Search)**: Partition the 3D search volume into voxels $V$. For each pair $p=(i,j)$, every point $\vec q\in V$ has a delay bounded inside $[\tau_p^{\min}(V),\tau_p^{\max}(V)]$ (evaluated across the 8 voxel corners plus a $1$-sample convexity guard). Summing per-pair peak correlations inside each interval yields a **rigorous mathematical upper bound**:

$$U(V)=\sum_{p=1}^{B}\max_{\tau\in[\tau_p^{\min}(V),\,\tau_p^{\max}(V)]}
R_p^{\mathrm{PHAT}}(\tau)\ge\max_{\vec q\in V}P_{\mathrm{SRP}}(\vec q).$$

Popping the highest-$U(V)$ voxel from a max-heap and subdividing it into 8 children until voxel width drops below target resolution guarantees the **exact global optimum** (unlike greedy coarse-to-fine heuristics). Speedup reaches $10\times\text{--}50\times$, though pruning weakens in noisy multi-peak low-frequency fields.

3. **SVD-PHAT** ([Grondin and Glass, *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683253)): Because finite physical aperture limits spatial bandwidth, $\mathbf W\in\mathbb C^{N_{\mathrm{grid}}\times BF}$ is strongly low-rank. Offline truncated SVD retaining $99\%$ energy ($\mathbf W\approx\mathbf U_r\boldsymbol\Sigma_r\mathbf V_r^H$, with rank $r\approx 30\text{--}100\ll BF$) splits online inference into two tiny GEMVs:

$$\vec z=(\boldsymbol\Sigma_r\mathbf V_r^H)\bar{\vec g}\in\mathbb C^r,\qquad
\vec P_{\mathrm{SVD}}=2\operatorname{Re}\{\mathbf U_r\vec z\}\in\mathbb R^{N_{\mathrm{grid}}}.$$

On a $15$-mic DICIT array ($B=105$ pairs, $N_{\mathrm{grid}}=2562$, $F=256$), naive GEMV requires $6.88\times 10^7$ complex multiplies per frame. SVD-PHAT at $r=60$ requires only $1.77\times 10^6$ multiplies (**$39\times$ speedup**) with angular deviation under $0.2^\circ$.

4. **SMP-PHAT** ([Grondin et al., 2022](https://arxiv.org/html/2203.14409v1)): Regular planar, circular, or cubic arrays contain many pairs sharing identical or opposite baseline vectors $\vec b_{ij}=\vec r_i-\vec r_j$. A $4\times 4$ planar array has $B=120$ pairs but only $B_{\mathrm{uniq}}=24$ unique baselines. Summing PHAT cross-spectra across shared baselines (conjugating antiparallel pairs $-\vec b_{ij}$) cuts IFFT and table-lookup cost by $B/B_{\mathrm{uniq}}=5\times$.

**ARM64 Signed-Index Trap in C/C++ SRP Implementations.** When mapping signed fractional lag offsets to integer array indices, cast rounded delays to signed `int32` before adding the center offset and clipping. Casting negative floating-point numbers directly to unsigned integers invokes ARM64 `fcvtzu` saturation to `0` (whereas x86 wraps around), silently corrupting spatial lookups across architectures. Note also that SMP-PHAT relies on far-field plane-wave shift invariance and breaks in the near field.

```python
import heapq
import numpy as np

def svd_phat_build(W_mat, energy_ratio=0.99):
    """Offline low-rank compression of SRP steering matrix W (N_grid, B*F)."""
    U, s, Vh = np.linalg.svd(W_mat, full_matrices=False)
    r = int(np.searchsorted(np.cumsum(s ** 2) / np.sum(s ** 2), energy_ratio) + 1)
    return U[:, :r], (s[:r, None] * Vh[:r, :])

def smp_phat_srp(X_stft, mic_pos, grid_dirs, fs, n_fft, c=343.0, eps=1e-10):
    """Far-field SMP-PHAT merging shared/antiparallel baselines with int32 guard."""
    F, M = X_stft.shape
    groups = {}
    for i in range(M):
        for j in range(i + 1, M):
            b = mic_pos[i] - mic_pos[j]
            k_pos, k_neg = tuple(np.round(b, 4)), tuple(np.round(-b, 4))
            if k_pos in groups:
                groups[k_pos].append((i, j, +1))
            elif k_neg in groups:
                groups[k_neg].append((i, j, -1))
            else:
                groups[k_pos] = [(i, j, +1)]

    center = n_fft // 2
    P_srp = np.zeros(len(grid_dirs), dtype=np.float64)
    for b_key, pair_list in groups.items():
        G_sum = np.zeros(F, dtype=np.complex128)
        for i, j, sgn in pair_list:
            G_ij = X_stft[:, i] * np.conj(X_stft[:, j])
            G_phat = G_ij / np.maximum(np.abs(G_ij), eps)
            G_sum += G_phat if sgn > 0 else np.conj(G_phat)
        cc = np.roll(np.fft.irfft(G_sum, n=n_fft), center)
        taus = -(grid_dirs @ np.array(b_key, dtype=np.float64)) * (fs / c)
        # Signed int32 cast before offset prevents ARM64 unsigned saturation
        lag_i32 = np.rint(taus).astype(np.int32)
        idx = np.clip(lag_i32 + np.int32(center), np.int32(0), np.int32(n_fft - 1))
        P_srp += cc[idx]
    return P_srp
```

#### Worked Example 4-1: Six-Pair SRP-PHAT Accumulation and Aperture Bounds

**Setup**: A $4\ \mathrm{cm}\times 3\ \mathrm{cm}$ rectangular $4$-mic array observes a true source at $\vec p=(2.0,1.5)\ \mathrm{m}$ with $f_s=16\ \mathrm{kHz}$ and $c=343\ \mathrm{m/s}$ ($2.14\ \mathrm{cm}$ per sample), using an ideal $\operatorname{sinc}(\Delta\delta)$ pairwise peak model. Compare three candidate points:

- **True source A $(2.0,1.5)\ \mathrm{m}$**: Zero delay mismatch across all six pairs gives a perfect score of **$6.00$**.
- **Near-range same-bearing point B $(0.5,0.5)\ \mathrm{m}$**: Nearly $2\ \mathrm{m}$ away in range, yet its bearing matches closely. With a $5\ \mathrm{cm}$ diagonal aperture, pairwise mismatches stay within $0.03$–$0.34$ samples, leaving a high score of **$5.64$** ($94\%$ of peak).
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

Among all $M(M-1)/2$ pairs, only $M-1$ delays are linearly independent ([E04-10](#e04-10)). Near-field 2D localization needs at least $3$ non-collinear mics, and 3D localization needs at least $4$ mics (coplanar sensors leave upper/lower mirror ambiguity).

#### Worked Example 4-2: Inverting 3D Direction from an L-Shaped 3-Mic Array

**Inputs**: Three mics in the $z=0$ plane sit at $\vec r_1=(0,0,0)$, $\vec r_2=(4,0,0)\ \mathrm{cm}$, and $\vec r_3=(0,4,0)\ \mathrm{cm}$, with $c=343\ \mathrm{m/s}$, $\tau_{21}=+58.3\ \mu\mathrm{s}$, and $\tau_{31}=+82.5\ \mu\mathrm{s}$.

1. **Path differences and direction cosines**: $c\tau_{21}\approx 2.00\ \mathrm{cm}$ and $c\tau_{31}\approx 2.83\ \mathrm{cm}$. From far-field projection $c\tau_{i1}=-(\vec r_i-\vec r_1)^\top\vec u$, we get $u_x\approx -0.500$ and $u_y\approx -0.707$. Treat these as 3D direction cosines rather than feeding each into a 1D $\arcsin$.
2. **Visible-region check and vertical component**: Confirm $u_x^2+u_y^2\approx 0.750\le 1$ lies inside the unit disk, giving $u_z=\pm\sqrt{1-0.750}\approx\pm 0.500$. The sign ambiguity is planar mirror symmetry; a tabletop array selects $+0.500$.
3. **Azimuth and elevation**: $\theta=\operatorname{atan2}(u_x,u_y)\approx -144.7^\circ$ and $\phi_{\mathrm{el}}=\arcsin(u_z)\approx 30.0^\circ$. Checking spherical range differences at $2\ \mathrm{m}$ shows under $1.5\%$ deviation from the far-field model, confirming far-field validity for centimeter-scale arrays at room distances.

#### Spherical Intersection (SX), Chan–Ho Two-Stage WLS, and LM Damped Refinement `[★★ Advanced]`

Three geometric solvers address Eq. (4-8) with progressively tighter statistical efficiency:

1. **Spherical Intersection (SX)**: Set Mic 1 at the origin so $\|\vec p\|=R_1$. Squaring $\|\vec p-\vec r_i\|=R_1+r_{i,1}$ yields the linear system $\mathbf S\vec p=\vec\delta - R_1\vec r$, where row $i-1$ of $\mathbf S$ is $\vec r_i^\top$ and $\delta_i=\tfrac{1}{2}(\|\vec r_i\|^2-r_{i,1}^2)$. Expressing $\vec p(R_1)=\mathbf S^+(\vec\delta-R_1\vec r)$ and substituting into $\|\vec p(R_1)\|^2=R_1^2$ reduces 3D localization to one scalar quadratic equation in $R_1$, though SX ignores the reference-shared TDOA error covariance $\mathbf Q$.

2. **Chan–Ho two-stage closed-form WLS** ([Chan and Ho, *IEEE TSP*, 1994](https://doi.org/10.1109/78.301830)): For $M\ge 4$ sensors in 2D ($M\ge 5$ in 3D), define $K_i=\|\vec r_i\|^2$, $x_{i,1}=x_i-x_1$, $y_{i,1}=y_i-y_1$, and $b_i=c\tau_{i1}$. Treating $R_1=\|\vec p-\vec r_1\|$ as an auxiliary unknown gives $\mathbf G_1\vec\xi_1\approx\vec h_1$ for $\vec\xi_1=[x,y,R_1]^\top$. Because all range differences share reference time $t_1$, the covariance $\mathbf Q\in\mathbb R^{(M-1)\times(M-1)}$ has diagonal $\sigma_r^2$ and off-diagonal $0.5\sigma_r^2$. Stage 1 solves twice: first with $\mathbf B=\mathbf I_{M-1}$ to obtain rough distances $\hat R_i$, then with $\mathbf B=\operatorname{diag}(\hat R_2,\dots,\hat R_M)$ and $\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B$ (using delay covariance $\mathbf Q$, or $\mathbf B\mathbf Q\mathbf B$ when $\mathbf Q$ is already in meters squared). Stage 2 enforces $R_1^2=(x-x_1)^2+(y-y_1)^2$ via $\mathbf G_2=\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}$ and recovers the quadrant sign from Stage 1:

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\qquad
h_i=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)\quad(b_i=c\tau_{i1}),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\vec h,\qquad
\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\qquad
\mathbf W'_{\mathrm{Chan}}=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

Here $\mathbf B'=\operatorname{diag}(\hat x-x_1,\hat y-y_1,\hat R_1)$. Before taking square roots in Stage 2, clamp negative noisy entries via $\max(\hat\xi_{2,q},0)$ and restore signs with $\operatorname{sign}(\hat x-x_1)$ and $\operatorname{sign}(\hat y-y_1)$. Watch two failure edges: $\mathbf B'$ becomes nearly singular if the source hugs a coordinate axis ($\hat x\approx x_1$), and high noise can push $\hat\xi_2<0$. In either case, pass Stage 1 directly to iterative refinement.

3. **Gauss–Newton / Levenberg–Marquardt (LM) iteration with Nielsen gain-ratio damping**: Stack measured range differences $\vec z=[c\tau_{21},\dots,c\tau_{M1}]^\top$, predictions $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$, and residual $\vec e_{\mathrm{res}}=\vec z-\vec h(\vec p)$. Minimizing the weighted objective $F(\vec p)=\frac{1}{2}\vec e_{\mathrm{res}}^\top\mathbf Q^{-1}\vec e_{\mathrm{res}}$ with damping $\mu\ge 0$ yields the normal equations (shown unweighted for $\mathbf Q=\mathbf I$ below; insert $\mathbf Q^{-1}$ for GLS):

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\vec e_{\mathrm{res}},\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p,
\end{aligned}\tag{4-10}$$

where each Jacobian row equals the difference of two unit line-of-sight vectors:

$$\vec v_i(\vec p)=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\qquad
\mathbf J_{i-1,:}=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).\tag{4-11}$$

To guarantee descent without hand-tuning step sizes, compute the **actual-to-predicted gain ratio**:

$$\rho_{\mathrm{LM}}=\frac{F(\vec p)-F(\vec p+\Delta\vec p)}
{\tfrac{1}{2}\Delta\vec p^\top\big(\mu\Delta\vec p+\mathbf J^\top\mathbf Q^{-1}\vec e_{\mathrm{res}}\big)}.$$

If $\rho_{\mathrm{LM}}>0$, accept $\vec p\leftarrow\vec p+\Delta\vec p$ and shrink $\mu\leftarrow\mu\max(1/3,\,1-(2\rho_{\mathrm{LM}}-1)^3)$; otherwise reject the step and double damping $\mu\leftarrow\mu\nu,\ \nu\leftarrow 2\nu$. On a $1\ \mathrm{m}\times 1\ \mathrm{m}$ tabletop array locating a $2.5\ \mathrm{m}$ source with $\sigma_r=1\ \mathrm{cm}$, Chan–Ho lands within $3.2\ \mathrm{cm}$ in closed form, and $4$ damped GLS-LM iterations tighten error to the $2.8\ \mathrm{cm}$ CRLB (hand GLS check in [E04-14](#e04-14)).

```text
Range diffs r_diff [M-1], Q [M-1,M-1]
  ──► Stage 1a (B=I) -> rough p^(0) -> distances R_hat
  ──► Stage 1b (B=diag(R_hat), Psi1=B Q B) -> xi1_hat, Cov(xi1)
  ──► Stage 2  (G2, B'=diag(dx,dy,R1), Psi2=4 B' Cov B') -> xi2_hat
  ──► Quadrant recovery: r1 + sign(dx,dy)*sqrt(max(xi2, 0)) -> p_Chan
  ──► GLS-LM loop: solve (J^T Q^-1 J + mu I) dp = J^T Q^-1 e_res
                   accept/reject via gain ratio rho_LM -> p_hat
```

```python
import numpy as np

def chan_wls_and_lm(mic_xy, r_diff, Q, run_lm=True, max_lm_iter=30):
    """Two-stage Chan-Ho WLS followed by Nielsen-damped GLS-LM refinement."""
    M = mic_xy.shape[0]
    x1, y1 = mic_xy[0]
    K = np.sum(mic_xy ** 2, axis=1)
    G1 = -np.column_stack([mic_xy[1:, 0] - x1, mic_xy[1:, 1] - y1, r_diff])
    h1 = 0.5 * (r_diff ** 2 - K[1:] + K[0])

    Q_inv = np.linalg.inv(Q + 1e-12 * np.eye(M - 1))
    xi1_0 = np.linalg.solve(G1.T @ Q_inv @ G1 + 1e-10 * np.eye(3), G1.T @ Q_inv @ h1)
    R_hat = np.maximum(np.linalg.norm(mic_xy[1:] - xi1_0[:2], axis=1), 1e-3)

    B1 = np.diag(R_hat)
    Psi1_inv = np.linalg.inv(B1 @ Q @ B1 + 1e-12 * np.eye(M - 1))
    Cov_xi1 = np.linalg.inv(G1.T @ Psi1_inv @ G1 + 1e-10 * np.eye(3))
    xi1 = Cov_xi1 @ (G1.T @ Psi1_inv @ h1)

    G2 = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    dx1, dy1, r1_est = xi1[0] - x1, xi1[1] - y1, xi1[2]
    h2 = np.array([dx1 ** 2, dy1 ** 2, r1_est ** 2])
    B2 = np.diag([dx1, dy1, r1_est])
    Psi2_inv = np.linalg.inv(4.0 * (B2 @ Cov_xi1 @ B2) + 1e-10 * np.eye(3))
    xi2 = np.linalg.solve(G2.T @ Psi2_inv @ G2 + 1e-10 * np.eye(2), G2.T @ Psi2_inv @ h2)

    p = np.array([
        x1 + (1.0 if dx1 >= 0.0 else -1.0) * np.sqrt(max(float(xi2[0]), 0.0)),
        y1 + (1.0 if dy1 >= 0.0 else -1.0) * np.sqrt(max(float(xi2[1]), 0.0)),
    ], dtype=np.float64)
    if not run_lm:
        return p

    def res_and_jac(pos):
        d_all = np.maximum(np.linalg.norm(pos - mic_xy, axis=1), 1e-6)
        e_res = r_diff - (d_all[1:] - d_all[0])
        u = (pos - mic_xy) / d_all[:, None]
        return e_res, u[1:] - u[0]

    e_res, J = res_and_jac(p)
    F_cur = 0.5 * float(e_res @ Q_inv @ e_res)
    H, rhs = J.T @ Q_inv @ J, J.T @ Q_inv @ e_res
    mu, nu = 1e-3 * float(np.max(np.diag(H))) + 1e-8, 2.0
    for _ in range(max_lm_iter):
        if np.linalg.norm(rhs, ord=np.inf) < 1e-9:
            break
        dp = np.linalg.solve(H + mu * np.eye(2), rhs)
        if np.linalg.norm(dp) < 1e-8 * (np.linalg.norm(p) + 1e-8):
            break
        p_try = p + dp
        e_try, J_try = res_and_jac(p_try)
        F_try = 0.5 * float(e_try @ Q_inv @ e_try)
        pred_red = 0.5 * float(dp @ (mu * dp + rhs))
        rho = (F_cur - F_try) / max(pred_red, 1e-15)
        if rho > 0.0:
            p, e_res, J, F_cur = p_try, e_try, J_try, F_try
            H, rhs = J.T @ Q_inv @ J, J.T @ Q_inv @ e_res
            mu *= max(1.0 / 3.0, 1.0 - (2.0 * rho - 1.0) ** 3)
            nu = 2.0
        else:
            mu, nu = mu * nu, nu * 2.0
    return p
```

![Figure 227: Two-stage localization pipeline from GCC-PHAT parabolic interpolation to WLS and Nielsen GLS-LM](../figures_en/fig227_gcc_two_stage_wls_lm_flow.png)

> **How to read Figure 227**: Starting from VAD-gated GCC-PHAT and subsample delay interpolation, closed-form SX or two-step Chan–Ho WLS initializes the 3D position without iteration, and the Nielsen gain-ratio GLS-LM loop tightens error to the CRLB in about four steps. The footer flags endfire GDOP, planar VDOP, and multi-talker TDOA pairing limits.

#### Geometric Dilution of Precision (GDOP) and Near-Field Inverse-Range Parameterization

An identical $10\ \mu\mathrm{s}$ delay jitter causes very different angular errors at broadside versus endfire. Differentiating $\tau=(d/c)\sin\theta$ yields first-order **Geometric Dilution of Precision (GDOP)** error propagation:

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

Eq. (4-12) exposes two levers: **aperture $1/d$** (doubling spacing halves standard deviation) and **cosine foreshortening $1/|\cos\theta|$** (error doubles at $60^\circ$ and diverges toward endfire $\pm 90^\circ$). Likewise, a horizontal planar array suffers severe **Vertical Dilution of Precision (VDOP)** near the horizon ($\phi_{\mathrm{el}}\to 0^\circ$); accurate elevation tracking requires vertical sensor separation.

![Figure 94: Hyperbolic TDOA intersection and far-field Geometric Dilution of Precision (GDOP)](../figures_en/fig94_tdoa_hyperbolas_gdop.png)

> **How to read Figure 94**: (a) Near-field hyperbolas intersect at wide angles, locking down both bearing and range. (b) Under the same delay tolerance, the near-field green uncertainty patch stays compact, while in the far field nearly parallel hyperbolas stretch the red uncertainty patch dramatically along range.

When a talker leans within tens of centimeters of a tabletop array, a far-field plane-wave model suffers noticeable phase mismatch. For a $3$-mic array at $(-5,0,+5)\ \mathrm{cm}$ with a source at $r=20\ \mathrm{cm}$ and $30^\circ$, spherical path differences diverge from far-field values by $4$–$5\ \mathrm{mm}$ ($16^\circ$ RMS phase error at $4\ \mathrm{kHz}$). One can search polar grids using $3$-mic RMS TDOA mismatch:

$$e_m=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J_{\mathrm{nf}}=\sqrt{\frac13\sum_{m=1}^3e_m^2}.\tag{4-13}$$

Because delay sensitivity to range decays as $O(1/r^2)$, optimizing $r\in[r_{\min},\infty)$ hits unbounded cutoffs and vanishing gradients in the far field. Engineers instead parameterize by **wavefront curvature (inverse range)** $\rho=1/r\ge 0$ (in $\mathrm{m}^{-1}$): far-field plane waves sit neatly at $\rho=0$, while a $20\ \mathrm{cm}$ source sits at $\rho=5\ \mathrm{m}^{-1}$. Rationalizing the path difference yields $\Delta r_m(\theta,\rho)=-\vec r_m^\top\vec u+\frac{\rho}{2}r_{m,\perp}^2+O(\rho^2)$, where $r_{m,\perp}$ is transverse distance to the line of sight, seamlessly unifying far and near fields over compact box $[-\pi/2,\pi/2]\times[0,\rho_{\max}]$ (connecting [Chapter 12 §12.2](12_acoustic-imaging.md#sec-12-2) and [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3)).

> Two-stage geometry struggles to associate pairwise TDOA peaks across simultaneous speakers. Section 4.5 moves to the frequency-domain spatial covariance matrix to locate multiple sources on one angular spectrum.

<a name="sec-4-5"></a>

### 4.5 Beam-Scanning Methods: Bartlett and Capon

> **Inline Micro-Card: Why Build the Spatial Covariance $\hat{\mathbf R}_{xx}$ Here?**
>
> A single STFT snapshot $\vec x[k,\ell]\in\mathbb C^M$ fluctuates wildly with random noise. Averaging $L$ outer products forms the $M\times M$ Hermitian matrix $\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^{L}\vec x[k,\ell]\vec x^H[k,\ell]$, packing every channel's power and pairwise phase relationship into one ledger:
>
> - Diagonal entries record sensor powers, while off-diagonals capture persistent inter-channel phase offsets.
> - Eigendecomposing $\hat{\mathbf R}_{xx}$ separates the $K$ high-energy orthogonal axes spanning the **signal floor** from the remaining $M-K$ low-energy axes forming the **noise plumb line** perpendicular to that floor.
> - Bartlett and Capon (§4.5) scan beam power directly on $\hat{\mathbf R}_{xx}$, whereas MUSIC and ESPRIT (§4.6) exploit the signal floor and noise plumb line directly for super-resolution ([Chapter 0 §0.3](00_math-foundations.md#sec-0-3)).

**Conventional Beam Scanning (Bartlett Spatial Spectrum).** Sweep delay-and-sum weights $\vec w=\vec a(\theta)$ across every candidate angle $\theta$ and record the $L$-frame average output power (suppressing fixed bin $k$):

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

Because Bartlett aligns the look angle without attending to loud interferers elsewhere, strong sidelobes spill across its broad mainlobe and bury weaker neighbors.

**Adaptive Minimum-Variance Scanning (Capon Spatial Spectrum).** [Capon (1969)](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) introduced a sharp upgrade: **mute interferers while scanning**. At every candidate angle $\theta$, it solves a constrained minimum-total-power beamformer—holding unit gain at $\theta$ while using remaining degrees of freedom to crush power from all other directions—and plots that minimum output power:

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

Eq. (4-15) rests on the minimum-variance distortionless weight under total covariance, $\vec w_o(\theta)=\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)/(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta))$. Its full Wirtinger gradient derivation, completing-the-square optimality proof, and noise-whitening geometry appear once and for all in [Chapter 5 §5.3](05_beamforming.md#sec-5-3); here we focus on its scanning behavior.

![Figure 194: Bartlett vs. Capon spatial spectrum and instantaneous nulling while scanning](../figures_en/fig194_capon_scan_and_mute.png)

> **How to read Figure 194**: An $8$-mic half-wavelength ULA observes a weak target at $-10^\circ$ ($0\ \mathrm{dB}$) alongside a strong interferer at $+15^\circ$ ($+15\ \mathrm{dB}$). In (a), dashed gray Bartlett sidelobes from $+15^\circ$ completely swallow the weak $-10^\circ$ target, while solid blue Capon lifts a clean peak at $-10^\circ$. In (b), peering under the hood at the instant Capon scans $-10^\circ$ shows it carving a **$-73.5\ \mathrm{dB}$** null right onto $+15^\circ$ before measuring power at $-10^\circ$.

When snapshot count $L<M$, $\hat{\mathbf R}_{xx}$ is singular and uninvertible (by the Reed–Mallett–Brennan rule, $L\ge 2M$ independent snapshots keep inverse-covariance loss within $3\ \mathrm{dB}$). Practical code enforces Hermitian symmetry, applies diagonal loading—either **absolute loading** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$ or scale-invariant **relative loading** $\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$—and solves a batched linear system instead of explicit inversion. Note that the loaded score $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon+\varepsilon\|\vec w_\varepsilon\|_2^2$ includes a regularization penalty, and coherent multipath or steering mismatch can cause Capon to cancel the true peak.

```python
import numpy as np

def bartlett_and_capon_scan(R_hat, A_grid, alpha_dl=1e-3):
    """Batched Bartlett and scale-invariant loaded Capon spectra (A_grid: M x N_g)."""
    M = R_hat.shape[0]
    R_h = 0.5 * (R_hat + R_hat.conj().T)
    P_bartlett = np.real(np.sum(A_grid.conj() * (R_h @ A_grid), axis=0))
    dl = alpha_dl * max(float(np.real(np.trace(R_h))) / M, 1e-12)
    R_dl = R_h + dl * np.eye(M, dtype=np.complex128)
    # Solve R_dl @ Z = A_grid instead of explicit matrix inversion
    Z = np.linalg.solve(R_dl, A_grid)
    denom = np.maximum(np.real(np.sum(A_grid.conj() * Z, axis=0)), 1e-12)
    return P_bartlett, 1.0 / denom
```

#### Worked Example 4-3: Bartlett vs. Capon—Two Ways to Read the Same $\hat{\mathbf R}_{xx}$

**Setup**: An $M=2$ half-wavelength ULA observes one unit-power source at $0^\circ$ in white noise $\sigma^2=0.25$. The covariance is $\hat{\mathbf R}_{xx}=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$ with determinant $0.5625$ and inverse $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$. Compare $0^\circ$ ($\vec a_0=[1,1]^\top$) against $30^\circ$ ($\vec a_{30}=[1,+\mathrm{j}]^\top$):

- **Bartlett (Eq. 4-14)**: $P_B(0^\circ)=4.5$ and $P_B(30^\circ)=2.5$, giving a peak-to-valley ratio of only **$1.8$** ($2.55\ \mathrm{dB}$).
- **Capon (Eq. 4-15)**: $q(0^\circ)=8/9\Rightarrow P_C(0^\circ)=1.125$, while $q(30^\circ)=40/9\Rightarrow P_C(30^\circ)=0.225$, raising the peak-to-valley ratio to **$5.0$** ($6.99\ \mathrm{dB}$). While looking at $30^\circ$, Capon suppresses leakage from the true $0^\circ$ source down to $2\%$ of its power, flattening the non-source floor.

> Capon still depends on SNR and matrix-inverse dynamic range. When the source count $K<M$ is known or estimable, Section 4.6 splits signal and noise subspaces cleanly for super-resolution.

<a name="sec-4-6"></a>

### 4.6 Subspace Methods: MUSIC, ESPRIT, Wideband Focusing, Direct-Path Screening, and Source Counting

Subspace methods split the $M$-dimensional observation space into an orthogonal $K$-dimensional signal subspace and an $(M-K)$-dimensional noise subspace. On a first pass, focus on **§4.6.1 (MUSIC, root-MUSIC, and spatial smoothing)** and **§4.6.5 (AIC/MDL source counting)**; read the `[★★ Advanced]` subsections on demand.

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC, Forward–Backward Spatial Smoothing (FBSS), and root-MUSIC

**3D room geometry intuition.** Picture $M=3$ microphones observing $K=2$ uncorrelated sources. The two true steering vectors span a flat 2D plane—the **signal subspace** $\mathbf E_s$ (the floor). The single vertical axis pointing straight toward the ceiling is the 1D **noise subspace** $\mathbf E_n$ (the plumb line). Scanning a candidate angle $\theta$ sweeps a fixed-length stick $\vec a(\theta)$ around the room and measures its shadow $\|\mathbf E_n^H\vec a(\theta)\|_2$ on the plumb line. Whenever the stick lies flat on the floor (hitting a true source), its vertical shadow shrinks to $0$, and taking the squared reciprocal launches a needle spike ([Schmidt, *IEEE TAP*, 1986](https://doi.org/10.1109/TAP.1986.1143830)):

$$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**Three-step orthogonality proof.** Under the narrowband model $\vec x=\mathbf A\vec s+\vec v$ with uncorrelated white noise $\mathbf R_{vv}=\sigma^2\mathbf I_M$, population covariance expands as

$$\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.\tag{4-17}$$

When $K<M$, manifold $\mathbf A$ has full column rank, and **source covariance is strictly positive definite ($\mathbf R_{ss}\succ\mathbf 0$, no perfectly coherent sources)**, $\mathbf A\mathbf R_{ss}\mathbf A^H$ has rank $K$. Adding $\sigma^2\mathbf I_M$ shifts every eigenvalue upward by $\sigma^2$ without altering eigenvectors: the top $K$ eigenvalues ($\lambda_i>\sigma^2$) span $\mathbf E_s$, and the bottom $M-K$ eigenvalues (equal to $\sigma^2$) span $\mathbf E_n$.

For any noise eigenvector $\vec e$, substituting $\mathbf R_{xx}\vec e=\sigma^2\vec e$ cancels the white-noise term, and left-multiplying by $\vec e^H$ gives $(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)=0$. Since $\mathbf R_{ss}\succ\mathbf 0$, we must have $\mathbf A^H\vec e=\vec 0$: every true steering vector is strictly orthogonal to $\mathbf E_n$ (Figure 95, left). Under colored noise $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$, pre-whiten both covariance and candidate steering vectors by $\mathbf R_{nn}^{-1/2}$ ([E04-11](#e04-11)).

![Figure 95: MUSIC subspace orthogonality and spatial smoothing for coherent multipath](../figures_en/fig95_music_subspace_smoothing.png)

**Worked Example 4-4 (Minimal 3-Mic Check).** Take an $M=3$ half-wavelength ULA with one noiseless source at $0^\circ$ ($\vec a_0=[1,1,1]^\top$). Then $\mathbf R_{xx}=\vec 1\vec 1^\top$ has eigenvalues $(3,0,0)$ and orthonormal noise basis $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$, $\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$. At true angle $0^\circ$, both projections vanish and $P_{\mathrm{MU}}\to\infty$; at $30^\circ$ ($\vec a_{30}=[1,+\mathrm{j},-1]^\top$), squared projections sum to $1+5/3=8/3$, dropping the pseudospectrum to $0.375$.

#### Core Intuition: Coherent Multipath Collapse and FBSS Rank-Restoration Proof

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

Shifting over by one microphone exposes the disguise because the $-30^\circ$ and $+30^\circ$ phasors spin in opposite directions ($+90^\circ$ vs. $-90^\circ$) across adjacent sensors. Averaging the two $3\times 3$ subarray covariances $\mathbf R_{\mathrm f}=\frac{1}{2}(\mathbf R_{1:3}+\mathbf R_{2:4})$ restores a 2D signal floor (eigenvalues recover from $[8,0,0,0]$ to $[4,2,0]$), reviving both $\pm 30^\circ$ MUSIC peaks!

![Figure 195: Spatial smoothing "two faces unmask the merged monster" and MUSIC dual-peak recovery](../figures_en/fig195_music_spatial_smoothing_monster.png)

> **How to read Figure 195**: (a) The full $4$-mic array locks onto rank-1 vector $[2,0,-2,0]^\top$, while blue and green boxes extract overlapping $3$-mic subarrays. (b) Those two subarray vectors are $90^\circ$ orthogonal ($\vec u_1^\top\vec u_2=0$), lifting rank back from $1$ to $2$. (c) Computed MUSIC pseudospectra: dashed red unsmoothed MUSIC collapses on $\pm 30^\circ$, whereas solid green two-line forward smoothing restores both needle peaks cleanly.

**Forward–Backward Spatial Smoothing (FBSS) Algebraic Capacity Proof.** Split an $M$-element ULA into $L=M-P+1$ overlapping $P$-element subarrays. Exploiting ULA centrosymmetry with anti-diagonal exchange matrix $\mathbf J_P$, **Forward–Backward Spatial Smoothing (FBSS)** averages forward subarray mean $\mathbf R_{\mathrm f}$ with its conjugate-reversed copy ([Pillai and Kwon, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17496)):

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J\mathbf R_{\mathrm f}^*\mathbf J\big).\tag{4-18}$$

Write $\mathbf R_{\mathrm{fb}}=\mathbf A_P\tilde{\mathbf S}_{\mathrm{fb}}\mathbf A_P^H+\sigma^2\mathbf I_P$. For $K$ fully coherent sources with phase-shift diagonal $\mathbf D=\operatorname{diag}(e^{\mathrm{j}\phi_1},\dots,e^{\mathrm{j}\phi_K})$, the effective smoothed source covariance factors as $\tilde{\mathbf S}_{\mathrm{fb}}=\frac{1}{2L}\mathbf H_{\mathrm{fb}}\mathbf H_{\mathrm{fb}}^H$, where

$$\mathbf H_{\mathrm{fb}}=\bigl[\,\vec s,\ \mathbf D\vec s,\ \dots,\ \mathbf D^{L-1}\vec s,\ \mathbf D^{-(M-1)}\vec s^*,\ \dots,\ \mathbf D^{-(P-1)}\vec s^*\,\bigr]\in\mathbb C^{K\times 2L}.$$

Compare the two smoothing bounds under generic source phases:
- **Forward-only smoothing (FSS)**: Uses only the first $L$ columns of $\mathbf H_{\mathrm{fb}}$, requiring $L\ge K$ for full rank and $P\ge K+1$ to preserve at least one noise eigenvector. Combining $M=P+L-1\ge 2K$ caps capacity at $K_{\max}^{\mathrm{FSS}}=\lfloor M/2\rfloor$.
- **Forward–backward smoothing (FBSS)**: Provides $2L$ Vandermonde columns, so full row rank needs only $2L\ge K$ (i.e., $L\ge\lceil K/2\rceil$). Combining with $P\ge K+1$ lowers the sensor budget to $M\ge\lceil 3K/2\rceil$ and raises capacity to $K_{\max}^{\mathrm{FBSS}}=\lfloor 2M/3\rfloor$.

To maximize subarray aperture while guaranteeing decorrelation, choose $P=M-\lceil K/2\rceil+1$ (or $P\approx\lceil 2M/3\rceil$ when $K$ is unknown). For example, a $6$-mic half-wavelength ULA can resolve up to $4$ coherent sources using $P=5,L=2$, whereas FSS stalls at $3$ (degenerate phase exceptions are tested in [E04-04](#e04-04)).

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
# Baseline, real-audio clinic mode, coherent collapse, and reversed eigh slicing bug
python micro_toys/toy05_music_spatial_smooth.py --en
python micro_toys/toy05_music_spatial_smooth.py --mode real --en
python micro_toys/toy05_music_spatial_smooth.py --break coherent_sources --en
python micro_toys/toy05_music_spatial_smooth.py --break wrong_order --en
python micro_toys/toy05_music_spatial_smooth.py --student --en
```

#### root-MUSIC: Companion-Matrix Polynomial Root-Finding for ULAs

On a ULA, **root-MUSIC** replaces angular grid scanning with polynomial root-finding. Under our positive-exponent convention, set $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$, $\vec a(z)=[1,z,\dots,z^{M-1}]^\top$, and noise projector $\mathbf Q=\mathbf E_n\mathbf E_n^H$. Since $z^*=z^{-1}$ on the unit circle $|z|=1$, extending $\vec a^H(z)\mathbf Q\vec a(z)=0$ and multiplying by $z^{M-1}$ yields a degree-$2(M-1)$ polynomial whose coefficients sum along diagonals of $\mathbf Q$:

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

Hermitian symmetry of $\mathbf Q$ enforces $c_{-r}=c_r^*$, pairing every off-circle root as a **conjugate-reciprocal pair** $(z_0,1/z_0^*)$ straddling $|z|=1$. Noiseless sources are double roots on $|z|=1$ that split into tight mirror pairs under noise. Forming the $(2P-2)\times(2P-2)$ companion matrix (via `np.roots` after trimming near-zero leading coefficients), filtering strictly inside $|z|<1$, and selecting the $K$ roots closest to $|z|=1$ yields grid-free angles $\hat\theta_k=\arcsin\bigl(\frac{\lambda}{2\pi d}\arg z_k\bigr)$ (exact $3$-mic factoring appears in [E04-19](#e04-19)). Note that both FBSS and root-MUSIC require strict uniform linear spacing and degrade under element position errors or mutual coupling.

```text
R_hat [M,M] ──► L=M-P+1 subarrays [P,P] ──► FBSS R_fb = 0.5*(R_f + J R_f* J)
  ──► eigh -> E_n [P, P-K] -> Q = E_n E_n^H ──► diagonal sums c_r [2P-1]
  ──► companion-matrix roots -> filter |z|<1 -> top-K near |z|=1 -> DOAs
```

```python
import numpy as np

def fbss_root_music(R_hat, K, d, f_hz, P=None, c=343.0):
    """FBSS decorrelation + grid-free companion-matrix root-MUSIC on a ULA."""
    M = R_hat.shape[0]
    if P is None:
        P = M - int(np.ceil(K / 2.0)) + 1
    L = M - P + 1
    assert P > K and 2 * L >= K, "Subarray dimensions violate FBSS rank condition"

    R_f = sum(R_hat[l : l + P, l : l + P] for l in range(L)) / float(L)
    J_P = np.fliplr(np.eye(P))
    R_fb = 0.5 * (R_f + J_P @ np.conj(R_f) @ J_P)
    R_fb = 0.5 * (R_fb + R_fb.conj().T)

    _, evecs = np.linalg.eigh(R_fb)
    E_n = evecs[:, : P - K]
    Q = E_n @ E_n.conj().T

    # Descending powers of z for numpy.roots; strip near-zero leading terms
    coeffs = np.array([np.sum(np.diag(Q, k=ell)) for ell in range(P - 1, -P, -1)])
    nz = np.where(np.abs(coeffs) > 1e-14 * float(np.max(np.abs(coeffs))))[0]
    all_roots = np.roots(coeffs[nz[0] : nz[-1] + 1])

    inside = all_roots[np.abs(all_roots) < 1.0 - 1e-12]
    z_sel = inside[np.argsort(np.abs(1.0 - np.abs(inside)))[:K]]
    sin_th = np.clip(np.angle(z_sel) * c / (2.0 * np.pi * f_hz * d), -1.0, 1.0)
    return np.sort(np.rad2deg(np.arcsin(sin_th)))
```

> For broadband speech, the lightest incoherent extension sums noise-projection denominators across frequencies, $P_{\mathrm{incoh}}(\theta)=[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2]^{-1}$, avoiding inflated weight on noisy bins. On a first pass, jump straight to [§4.6.5 Source-Count Estimation](#sec-4-6-5); read §§4.6.2–4.6.4 on demand.

<a name="sec-4-6-2"></a>

#### 4.6.2 Rotational Invariance Subspace Methods (LS/TLS-ESPRIT and UCA-ESPRIT) `[★★ Advanced]`

When an array contains two identical subarrays translated by $\Delta d$ (such as the first $P$ and last $P$ sensors of a ULA), **ESPRIT** ([Roy and Kailath, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.32276)) turns physical translation into complex phase rotation $\zeta_k=e^{+\mathrm{j}2\pi\Delta d\sin\theta_k/\lambda}$. One eigendecomposition then yields all source angles without grid scanning.

A $3$-mic toy example shows the mechanism immediately. For a $30^\circ$ source on a half-wavelength ULA, $\vec a=[1,\mathrm{j},-1]^\top$: the first two rows $\vec e_1=[1,\mathrm{j}]^\top$ and last two rows $\vec e_2=[\mathrm{j},-1]^\top=\mathrm{j}\vec e_1$ differ by rotation $\Psi=\mathrm{j}$, whose phase $+\pi/2$ inverts back to $30^\circ$. For multiple sources, extract the joint signal subspace $\mathbf E_s=\mathbf A\mathbf T$ from the **full-array covariance** before slicing with selection matrices $\mathbf J_1,\mathbf J_2$ (eigendecomposing subarrays separately breaks similarity; see [E04-13](#e04-13)):

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$u_k=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).\tag{4-21}$$

Because similarity transform $\mathbf T^{-1}\mathbf D\mathbf T$ preserves eigenvalues, the $K$ eigenvalues of $\boldsymbol\Psi$ equal $\zeta_1,\dots,\zeta_K$. Under finite snapshots, Least Squares (LS) assumes only $\mathbf E_{s2}$ carries noise, introducing inward shrinkage bias at low SNR. **Total Least Squares (TLS-ESPRIT)** minimizes symmetric perturbation $\|\Delta\mathbf E_{s1}\|_F^2+\|\Delta\mathbf E_{s2}\|_F^2$ by taking the SVD of augmented matrix $\mathbf C=[\mathbf E_{s1},\mathbf E_{s2}]\in\mathbb C^{P\times 2K}$ and partitioning right singular matrix $\mathbf V\in\mathbb C^{2K\times 2K}$ into four $K\times K$ blocks $\begin{bmatrix}\mathbf V_{11}&\mathbf V_{12}\\\mathbf V_{21}&\mathbf V_{22}\end{bmatrix}$. Since the trailing $K$ columns span the approximate nullspace, $\mathbf E_{s1}\mathbf V_{12}+\mathbf E_{s2}\mathbf V_{22}\approx\mathbf 0$, giving:

$$\widehat{\boldsymbol\Psi}_{\mathrm{LS}}=\mathbf E_{s1}^{+}\mathbf E_{s2},\qquad
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}=-\mathbf V_{12}\mathbf V_{22}^{-1}.\tag{4-22}$$

On an $8$-mic half-wavelength ULA with dual sources at $0^\circ$ and $8^\circ$ ($0\ \mathrm{dB}$ SNR, $T=100$ frames), TLS-ESPRIT cuts RMSE from $1.42^\circ$ (LS-ESPRIT) to $0.91^\circ$ while running roughly $30\times$ faster than $0.1^\circ$ grid MUSIC. Always copy sliced subarrays before row weighting (avoiding shared-view mutation bugs) and fall back to LS-ESPRIT if $\operatorname{cond}(\mathbf V_{22})>10^8$.

```text
E_s [M,K] -> Slice E_s1=E_s[:-1], E_s2=E_s[1:] [P,K] -> C=[E_s1,E_s2] [P,2K]
  ──► SVD(C) -> V [2K,2K] split into four KxK blocks (V11, V12, V21, V22)
  ──► Psi_TLS = -V12 @ inv(V22) [K,K] (LS fallback if cond(V22) > 1e8)
  ──► eigvals(Psi_TLS) -> phase arg(zeta_k) -> sin(theta_k) -> DOAs
```

```python
import numpy as np

def tls_esprit_ula(R_hat, K, d, f_hz, c=343.0):
    """TLS-ESPRIT on a ULA with condition-number fallback to LS-ESPRIT."""
    M = R_hat.shape[0]
    _, evecs = np.linalg.eigh(0.5 * (R_hat + R_hat.conj().T))
    E_s = evecs[:, M - K :]
    E1, E2 = E_s[:-1, :].copy(), E_s[1:, :].copy()
    _, _, Vh = np.linalg.svd(np.hstack([E1, E2]), full_matrices=False)
    V = Vh.conj().T
    V12, V22 = V[:K, K:], V[K:, K:]
    if np.linalg.cond(V22) > 1e8:
        Psi = np.linalg.lstsq(E1, E2, rcond=None)[0]
    else:
        Psi = -V12 @ np.linalg.inv(V22)
    z_eigs = np.linalg.eigvals(Psi)
    sin_th = np.clip(np.angle(z_eigs) * c / (2.0 * np.pi * f_hz * d), -1.0, 1.0)
    return np.sort(np.rad2deg(np.arcsin(sin_th)))
```

![Figure 141: root-MUSIC unit-circle roots and ESPRIT translational subarray invariance](../figures_en/fig141_root_music_esprit_geometry.png)

> **How to read Figure 141**: Left shows $8$-mic root-MUSIC roots in the complex plane—two green signal stars hug $|z|=1$ (upper half-plane at $+34.0^\circ$, lower half-plane at $-26.0^\circ$) with exterior reciprocal partners, while spurious red circles stay off the unit circle. Right shows a $6$-mic ULA split into shifted subarrays $1$–$5$ and $2$–$6$, solving $\mathbf U_{S2}=\mathbf U_{S1}\boldsymbol\Psi$ under the book-wide positive-exponent convention $\phi_k=e^{+\mathrm{j}\kappa\Delta\sin\theta_k}$ of Eqs. (4-19)–(4-20).

**Uniform Circular Array Phase-Mode ESPRIT (UCA-ESPRIT).** An open UCA (radius $r$, mounting angles $\gamma_m=2\pi m/M$, $0$-based indexing, polar angle $\varphi=\pi/2-\theta$) lacks element-domain shift invariance. Taking a spatial DFT around the ring up to $N_m\le\min(\lfloor\kappa r\rfloor,\lfloor(M-1)/2\rfloor)$ and applying Tikhonov-regularized cylindrical-Bessel radial equalization $w_n=c_n^*/(|c_n|^2+\varepsilon_{\mathrm{rad}})$ with $c_n=\mathrm{j}^n J_n(\kappa r)$ (matrix $\mathbf B_{\mathrm{pm}}$) converts the manifold into a Vandermonde phase-mode vector, restoring rotational invariance ([Mathews and Zoltowski, *IEEE TSP*, 1994](https://doi.org/10.1109/78.317861)):

$$\begin{aligned}
b_n(\varphi)&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)
=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\varepsilon_n(\varphi),\\
\tilde{\vec a}(\varphi)&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)
\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

Because radial equalization is non-unitary, it colors white noise into $\mathbf W_n=\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$. Whiten the mode covariance by $\mathbf W_n^{-1/2}$ before eigendecomposition, extract $\tilde{\mathbf E}_s$, and unwhiten via $\mathbf E_{\mathrm{pm}}=\mathbf W_n^{1/2}\tilde{\mathbf E}_s$ before applying TLS-ESPRIT (multiplying by a unitary centro-Hermitian matrix $\mathbf Q_{\mathrm{ch}}$ converts the SVD to pure real arithmetic for a $4\times$ speedup). Open circular arrays exhibit singular zero frequencies wherever $J_n(\kappa r)=0$ ([E04-22](#e04-22)).

<a name="sec-4-6-3"></a>

#### 4.6.3 Wideband Coherent Subspace Focusing (ISM / CSSM / RSS / WAVES / TOPS) `[★★ Advanced]`

Because one direction maps to different steering manifolds across frequency, directly averaging narrowband covariances blurs spatial peaks. Four wideband strategies bridge frequency bins $f_1,\dots,f_J$:

1. **ISM (Incoherent Signal-Subspace Method)**: Run narrowband MUSIC independently at each bin and combine reciprocals harmonically, $P_{\mathrm{ISM}}(\theta)=[\sum_j\|\mathbf E_n^H(f_j)\vec a(f_j,\theta)\|_2^2]^{-1}$. ISM requires no initial angles but fails when two wideband sources are coherent at every bin.
2. **CSSM and Unitary RSS Focusing** ([Wang and Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667); [Hung and Kaveh, 1988](https://doi.org/10.1109/29.1655)): Given coarse initial angles $\hat\Theta^{(0)}$ and reference frequency $f_0$, map each bin covariance onto $f_0$ via focusing matrices $\mathbf T_j$ before averaging:

$$\begin{aligned}
\mathbf R_{xx,f}&=\frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H
=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H
+\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H.
\end{aligned}\tag{4-24}$$

Non-unitary $\mathbf T_j$ colors white noise (Figure 48). **RSS (Rotational Signal-Subspace)** solves the unitary Procrustes problem $\min_{\mathbf T_j^H\mathbf T_j=\mathbf I}\|\mathbf A(f_0,\hat\Theta^{(0)})-\mathbf T_j\mathbf A(f_j,\hat\Theta^{(0)})\|_F^2$ in closed form via SVD:

$$\mathbf A(f_j,\hat\Theta^{(0)})\mathbf A^H(f_0,\hat\Theta^{(0)})=\mathbf U_j\boldsymbol\Sigma_j\mathbf V_j^H
\implies\mathbf T_j^{\mathrm{RSS}}=\mathbf V_j\mathbf U_j^H.$$

Because $\mathbf T_j^{\mathrm{RSS}}$ is unitary, white noise stays isotropic while cross-frequency phase rotation decorrelates coherent multipath (Figure 49). Two focus–estimate iterations remove initial angle bias.

3. **WAVES (Weighted Average of Signal Subspaces, Di Claudio & Parisi, 2001)**: Instead of summing full covariances, WAVES extracts each bin's $K$-dimensional signal subspace $\mathbf E_s(f_j)$, weights each column by SNR factor $\mathbf P_j=\operatorname{diag}((\lambda_{j,k}-\hat\sigma_j^2)/\sqrt{\lambda_{j,k}\hat\sigma_j^2})$, focuses via $\mathbf T_j^{\mathrm{RSS}}$, and horizontally concatenates all bins:

$$\mathbf Z=\bigl[\,\mathbf T_1\mathbf E_s(f_1)\mathbf P_1,\ \dots,\ \mathbf T_J\mathbf E_s(f_J)\mathbf P_J\,\bigr]\in\mathbb C^{M\times JK}.$$

One SVD of $\mathbf Z$ yields a noise-power-robust wideband noise subspace from the trailing $M-K$ left singular vectors, outperforming CSSM when subband noise floors vary sharply.

4. **TOPS (Test of Orthogonality of Projected Subspaces, [Yoon et al., 2006](https://doi.org/10.1109/TSP.2006.872581))**: TOPS eliminates preliminary focusing angles. Take the signal subspace $\mathbf F_0=\mathbf E_s(f_0)\in\mathbb C^{M\times K}$ at a high-energy reference bin $f_0$, shift it to bin $f_j$ via diagonal frequency-difference matrix $\boldsymbol\Phi(\Delta f_j,\theta)=\operatorname{diag}(\vec a(f_j-f_0,\theta))$ to form $\mathbf U_j(\theta)=\boldsymbol\Phi(\Delta f_j,\theta)\mathbf F_0$, and apply the **critical debiasing projector** $\mathbf P_j(\theta)=\mathbf I_M-\frac{1}{M}\vec a(f_j,\theta)\vec a^H(f_j,\theta)$ to yield $\mathbf U_j'(\theta)=\mathbf P_j(\theta)\mathbf U_j(\theta)$. Omitting $\mathbf P_j(\theta)$ leaves non-target columns leaking energy across frequencies, flooding the noisy spectrum with false peaks. Testing rank deficiency against the other bins' noise subspaces gives:

$$\begin{aligned}
\mathbf D(\theta)&=\Bigl[\mathbf U_1'^H(\theta)\mathbf E_n(f_1),\,\ldots,\,\mathbf U_{J-1}'^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
\end{aligned}\tag{4-25}$$

Always compute $\Delta f_j=f_j-f_0$ from exact physical frequencies in Hz rather than sliced subband indices (index drift creates severe systematic bearing bias). Because TOPS requires per-bin noise subspaces, it degrades below $0\ \mathrm{dB}$ SNR or under full-band coherent sources; use RSS-CSSM or WAVES when multipath is fully coherent. Full Procrustes, WAVES, and TOPS proofs live in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-2-1).

```text
R(f_j) [J,M,M] ──► EVD per bin: F0=E_s(f0) [M,K], W_j=E_n(f_j) [M,M-K]
  ──► For each angle theta:
        U_j = diag(a(f_j - f0, theta)) @ F0          [M, K]
        P_j = I_M - a(f_j, theta) a^H(f_j, theta)/M  (debiasing projector)
        U_j' = P_j @ U_j                             [M, K]
        D(theta) = [U_1'^H W_1, ..., U_{J-1}'^H W_{J-1}]  [K, (J-1)(M-K)]
  ──► P_TOPS(theta) = 1 / max(sigma_min(D(theta)), 1e-12)
```

```python
import numpy as np

def tops_wideband_doa(R_list, freqs_hz, steer_fn, K, theta_grid, ref_idx=None):
    """TOPS wideband DOA with mandatory debiasing projector P_j(theta)."""
    J, M, _ = R_list.shape
    if ref_idx is None:
        ref_idx = int(np.argmax([np.real(np.trace(R_list[j])) for j in range(J)]))
    f0 = float(freqs_hz[ref_idx])

    _, v0 = np.linalg.eigh(0.5 * (R_list[ref_idx] + R_list[ref_idx].conj().T))
    F0 = v0[:, M - K :]
    others = [j for j in range(J) if j != ref_idx]
    W_list = [np.linalg.eigh(0.5 * (R_list[j] + R_list[j].conj().T))[1][:, : M - K] for j in others]

    spec = np.zeros(len(theta_grid), dtype=np.float64)
    I_M = np.eye(M, dtype=np.complex128)
    for t_i, th in enumerate(theta_grid):
        blocks = []
        for idx_o, j in enumerate(others):
            a_df = steer_fn(float(freqs_hz[j]) - f0, th)
            a_fj = steer_fn(float(freqs_hz[j]), th)
            U_j = a_df[:, None] * F0
            P_j = I_M - np.outer(a_fj, np.conj(a_fj)) / float(M)
            blocks.append((P_j @ U_j).conj().T @ W_list[idx_o])
        s_vals = np.linalg.svd(np.hstack(blocks), compute_uv=False)
        spec[t_i] = 1.0 / max(float(s_vals[-1]), 1e-12)
    return spec
```

![Figure 48: Signal and noise eigenvalues after non-unitary focusing](../figures_en/fig48_focus_noise.png)

![Figure 49: Dual-frequency steering vectors and unitary focusing for coherent sources](../figures_en/fig49_coherent_frequency_rank.png)

> **How to read Figures 48 and 49**: Figure 48 shows the hazard of non-unitary focusing. Without whitening, an orthogonal pure-noise axis inflates to power $5$, overtaking the true signal axis at $3$ until whitened or made unitary ([E04-17](#e04-17)). Figure 49 shows dual-frequency decorrelation. Individual $1\ \mathrm{kHz}$ and $3\ \mathrm{kHz}$ covariances in (a) and unfocused averaging in (b) stay rank $1$ ($\lambda_1=8.0$). In (c), unitary focusing aligns the $3\ \mathrm{kHz}$ elements so orthogonal source ratios ($-\mathrm{j}$ vs. $+\mathrm{j}$) restore full rank $2$ ($\lambda_1=\lambda_2=4$, [E04-18](#e04-18)).

<a name="sec-4-6-4"></a>

#### 4.6.4 Direct-Path Screening in Heavy Reverberation (DPD / DP-RTF / CDR) `[★★ Advanced]`

In heavy reverberation ($T_{60}>0.5\ \mathrm{s}$), most STFT bins are flooded by late reflections; only syllable onsets contain clean direct-path waves. Keep one caveat in mind: rank-$1$ covariance or unit coherence at a single bin does not guarantee direct sound alone, because a direct wave plus one coherent specular reflection is still rank $1$ ([E04-20](#e04-20)). Full derivations of these three screeners live in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-2-3):

1. **Direct-Path Dominance (DPD)** ([Nadiri and Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)): Compute a locally smoothed covariance $\bar{\mathbf R}[k,\ell]$ over a $J_f\times J_t$ time–frequency patch (typically $3\text{ bins}\times 5\text{ frames}$) in the spherical-harmonic or array domain. Retain only onset bins whose top singular-value ratio satisfies $\sigma_1(\bar{\mathbf R}[k,\ell])/(\sigma_2(\bar{\mathbf R}[k,\ell])+\varepsilon_{\mathrm{reg}})\ge\mathrm{TH}_{\mathrm{DPD}}$ (typically $4\text{--}10$, Figure 142(a)), then vote with their principal eigenvectors $\vec v_1[k,\ell]$.
2. **Noise-Robust Cross-Segment DP-RTF** ([Li et al., 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)): In the noiseless CTF cross-relation ($Q=2$ taps), linear regression eliminates the unknown source and isolates the leading direct ratio $b_0/a_0$ ([E04-21](#e04-21)):

$$\vec z_p=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\qquad
\vec g=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\qquad
y_p=\vec z_p^\top\vec g.\tag{4-26}$$

Under additive stationary noise, direct frame-level regression is biased by noise auto-correlation. Li et al. overcome this by partitioning time into $D\ge 2Q$ short segments and regressing cross-PSD against lagged auto-PSDs plus a constant stationary noise term $\Phi_{v_m v_1}[k]$:

$$\hat\Phi_{m,1}[k,d]=\sum_{q=0}^{Q-1}A_m[k,q]\,\hat\Phi_{1,1}[k,d;q]+\Phi_{v_m v_1}[k],\qquad d=1,\dots,D.$$

The $q=0$ coefficient $A_m[k,0]$ recovers the unbiased Direct-Path RTF; skip bins whose segment matrix is ill-conditioned (such as stationary non-speech noise lacking variance modulation).

3. **Dual-Mic Blind Coherent-to-Diffuse Ratio ($\mathrm{CDR}_{\mathrm{nodir}}$)** ([Schwarz and Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)): Exploits known isotropic diffuse coherence $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$ and unit-modulus direct coherence $|\Gamma_s|=1$ to eliminate the unknown DOA and yield closed-form soft direct-path weights $w_{\mathrm{CDR}}=\hat\gamma/(\hat\gamma+1)\in[0,1]$ ([E04-23](#e04-23)):

$$\begin{aligned}
a&=|\Gamma_x-\Gamma_n|^2,\qquad
b=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad
c_0=|\Gamma_x|^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
\end{aligned}\tag{4-27}$$

**Three Mandatory NaN Guards for Production CDR.** Always enforce three numerical guards: (1) clamp recursively smoothed complex coherence magnitude $|\hat\Gamma_x|\le 0.9999$ so $1-|\hat\Gamma_x|^2\ne 0$; (2) floor the discriminant $\max(b^2-ac_0,0)$ before `sqrt`; and (3) zero out near-DC bins where $\Gamma_n(f)>0.98$ (unidentifiable limit) while clipping $\widehat{\mathrm{CDR}}\in[0,100]$. Weighting SRP-PHAT by $w_{\mathrm{CDR}}[k,\ell]$ in a $T_{60}=1.2\ \mathrm{s}$ corridor compresses late-reverb frames below $0.1$ while holding onset weights above $0.8$, cutting DOA error from $27^\circ$ to $3.1^\circ$ (note that strong specular reflections still look coherent to CDR and require DPD or onset gating).

```python
import numpy as np

def cdr_blind_weight_safe(X1, X2, freqs_hz, d_mic, alpha=0.68, c=343.0, cdr_max=100.0):
    """NaN-proof blind CDR soft weights w_cdr [F, T] in [0, 1] for SRP/GCC weighting."""
    F, T = X1.shape
    gamma_n = np.sinc(2.0 * freqs_hz * d_mic / c)
    G12 = np.zeros(F, dtype=np.complex128)
    G11 = np.zeros(F, dtype=np.float64)
    G22 = np.zeros(F, dtype=np.float64)
    w_cdr = np.zeros((F, T), dtype=np.float64)
    for l in range(T):
        G12 = alpha * G12 + (1.0 - alpha) * (X1[:, l] * np.conj(X2[:, l]))
        G11 = alpha * G11 + (1.0 - alpha) * (np.abs(X1[:, l]) ** 2)
        G22 = alpha * G22 + (1.0 - alpha) * (np.abs(X2[:, l]) ** 2)
        Gamma_x = G12 / np.sqrt(np.maximum(G11 * G22, 1e-18))
        mag = np.abs(Gamma_x)
        Gamma_x = Gamma_x * np.where(mag > 0.9999, 0.9999 / np.maximum(mag, 1e-12), 1.0)
        re_g, abs2_g = np.real(Gamma_x), np.abs(Gamma_x) ** 2
        a = np.abs(Gamma_x - gamma_n) ** 2
        b = abs2_g - gamma_n * re_g
        disc = np.maximum(b * b - a * (abs2_g - 1.0), 0.0)
        cdr = (b + np.sqrt(disc)) / np.maximum(1.0 - abs2_g, 1e-8)
        cdr = np.where(gamma_n > 0.98, 0.0, np.clip(cdr, 0.0, cdr_max))
        w_cdr[:, l] = cdr / (1.0 + cdr)
    return w_cdr
```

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

![Figure 228: Wideband localization dual engines comparing accelerated SRP-PHAT and subspace focusing](../figures_en/fig228_srp_accel_and_subspace_flow.png)

> **How to read Figure 228**: The top engine summarizes Section 4.3 SRP-PHAT voting with its four accelerators—SRC, H-SRP, SVD-PHAT, and SMP-PHAT—delivering robust reverberant DOA without a source-count prior. The bottom engine connects Section 4.6 DPD/CDR screening, FBSS decorrelation, source counting, and root-MUSIC, TLS-ESPRIT, and wideband RSS/TOPS focusing for closely spaced sources.

<a name="sec-4-7"></a>

### 4.7 Sparse Recovery, Gridless Methods, and Modern Neural DOA / 3D SELD / SAID

When snapshots are scarce—even a single frame—**spatial sparsity priors** break subspace rank barriers. When severe room reverberation, overlapping same-class sound events, or joint event classification overwhelm analytical wave models, **modern neural DOA, 3D SELD, and Semantic Acoustic Imaging** take over. The table below traces three generations of localization paradigms through 2026:

| Generation | Representative Methods | Bottleneck Solved | Key Mathematical / Structural Shift | Core Dependency |
|---|---|---|---|---|
| **Gen 1: Classical Physical (§§4.2–4.6)** | GCC/SRP-PHAT, Capon, MUSIC, ESPRIT, TOPS, DPD | Fast analytical single- and multi-source DOA | Phase whitening, multi-pair voting, adaptive nulling, subspace orthogonality | Calibrated geometry; subspace methods need snapshots, $K$, and white noise |
| **Gen 2: Sparse & Gridless (§4.7, first half)** | LASSO, L1-SVD, SBL, FRIDA, ANM SDP | Scarce/single snapshots, coherence, and grid splitting | $\ell_{2,1}$ SOCP, Bayesian variance pruning, annihilating filters, Toeplitz SDP | Spatial sparsity; discrete grids suffer off-grid mismatch; ANM has SDP cost |
| **Gen 3: Modern Neural DOA / 3D SELD / SAID (§4.7, second half)** | SELDnet, EINV2, SALSA-Lite, Multi-ACCDOA+ADPIT, CST-former, IPDnet2, Neural-SRP, SELD-Mamba, Stereo-SELD, SAID | Reverberant multi-source overlap, 3D ranging, cross-array transfer, semantic imaging | Physically aligned cues (IV / NIPD / DP-IPD) + tri-axis attention, Mamba SSM, panoramic super-resolution | Domain coverage across rooms/arrays; streaming causal caches; range priors |

#### Sparse and Gridless Localization (L1-SVD, SBL, FRIDA, and ANM) `[★★ Advanced]`

Over a dense angular dictionary $\mathbf A_{\mathcal G}\in\mathbb C^{M\times N_g}$ ($N_g\gg M$), multichannel observations follow $\mathbf Y=\mathbf A_{\mathcal G}\mathbf S+\mathbf N\in\mathbb C^{M\times T}$. Four sparse and gridless estimators address finite-snapshot and off-grid limits (full proofs in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-3-1)):

1. **L1-SVD** ([Malioutov et al., 2005](https://doi.org/10.1109/TSP.2005.850882)): Solving row-sparse optimization across all $T$ frames scales poorly with $T$. Compressing $\mathbf Y=\mathbf U\boldsymbol\Sigma\mathbf V^H$ onto its top $K$ right singular vectors via $\mathbf D_K=[\mathbf I_K,\mathbf 0]^\top$ forms $\mathbf Y_{\mathrm{SV}}=\mathbf Y\mathbf V\mathbf D_K\in\mathbb C^{M\times K}$, then solves a compact Second-Order Cone Program (SOCP) with $\lambda\approx\sigma\sqrt{2K\ln N_g}$:

$$\min_{\mathbf S_{\mathrm{SV}}\in\mathbb C^{N_g\times K}}\frac{1}{2}\left\|\mathbf Y_{\mathrm{SV}}-\mathbf A_{\mathcal G}\mathbf S_{\mathrm{SV}}\right\|_F^2
+\lambda\sum_{g=1}^{N_g}\left\|\mathbf S_{\mathrm{SV}}[g,:]\right\|_2.\tag{4-30}$$

2. **Sparse Bayesian Learning (SBL) with Simultaneous Noise-Variance Update** ([Gerstoft et al., 2016](https://doi.org/10.1109/LSP.2016.2598550)): Assign each grid column an independent zero-mean Gaussian prior $s_{g,\ell}\sim\mathcal{CN}(0,\gamma_g)$, yielding marginal covariance $\boldsymbol\Sigma_y=\sigma^2\mathbf I_M+\mathbf A_{\mathcal G}\operatorname{diag}(\vec\gamma)\mathbf A_{\mathcal G}^H\in\mathbb C^{M\times M}$. Maximizing marginal evidence produces fixed-point iterations that naturally resist coherent sources and scarce snapshots ($T=5$ frames):

$$\gamma_g^{\mathrm{new}}=\gamma_g\cdot\frac{\vec a_g^H\boldsymbol\Sigma_y^{-1}\hat{\mathbf R}_{xx}\boldsymbol\Sigma_y^{-1}\vec a_g}{\vec a_g^H\boldsymbol\Sigma_y^{-1}\vec a_g},\qquad
\sigma^{2,\mathrm{new}}=\frac{\operatorname{tr}\!\big((\mathbf I_M-\mathbf A_{\mathcal M}\mathbf A_{\mathcal M}^+)\hat{\mathbf R}_{xx}\big)}{M-K}.\tag{4-31}$$

Here $\mathbf A_{\mathcal M}\in\mathbb C^{M\times K}$ gathers the top-$K$ active grid peaks. Updating $\sigma^2$ jointly is critical: fixing a stale noise floor causes severe overfitting and spurious peaks.

```python
import numpy as np

def sbl_doa_with_noise_update(R_hat, A_dict, K, max_iter=100, tol=1e-4):
    """Vectorized SBL DOA estimator with orthogonal-complement sigma^2 update."""
    M, N_g = A_dict.shape
    R_h = 0.5 * (R_hat + R_hat.conj().T)
    gamma = np.ones(N_g, dtype=np.float64)
    tr_avg = max(float(np.real(np.trace(R_h))) / M, 1e-12)
    sigma2 = max(0.1 * tr_avg, 1e-6)
    I_M = np.eye(M, dtype=np.complex128)

    for _ in range(max_iter):
        Sigma_y = sigma2 * I_M + (A_dict * gamma[None, :]) @ A_dict.conj().T
        Sigma_inv = np.linalg.inv(0.5 * (Sigma_y + Sigma_y.conj().T) + 1e-10 * I_M)
        W = Sigma_inv @ A_dict
        num = np.real(np.sum(np.conj(W) * (R_h @ W), axis=0))
        den = np.maximum(np.real(np.sum(np.conj(A_dict) * W, axis=0)), 1e-12)
        gamma_new = np.maximum(gamma * (num / den), 1e-12)

        # Select top-K local peaks to update noise variance via orthogonal complement
        is_peak = np.r_[True, gamma_new[1:] > gamma_new[:-1]] & np.r_[gamma_new[:-1] >= gamma_new[1:], True]
        cand = np.where(is_peak)[0]
        top_idx = cand[np.argsort(gamma_new[cand])[-K:]]
        A_M = A_dict[:, top_idx]
        P_orth = I_M - A_M @ np.linalg.pinv(A_M)
        sigma2_new = float(np.real(np.trace(P_orth @ R_h))) / max(M - len(top_idx), 1)
        sigma2 = float(np.clip(sigma2_new, 1e-8 * tr_avg, tr_avg))

        if np.linalg.norm(gamma_new - gamma) / (np.linalg.norm(gamma) + 1e-12) < tol:
            gamma = gamma_new
            break
        gamma = gamma_new
    return gamma, sigma2
```

3. **Off-Grid Basis Mismatch and Gridless Recovery (FRIDA & ANM)**: Every discrete grid suffers **off-grid leakage**. On an $8$-element ULA with a $5^\circ$ grid, an on-grid $10.0^\circ$ source snaps to one clean atom. Shifting to off-grid $12.5^\circ$ splits energy across $10^\circ$ ($49.1\%$) and $15^\circ$ ($50.9\%$), leaks spurious sidelobes, and raises the residual $1.75\times$ ([E04-24](#e04-24)).

- **FRIDA** ([Pan et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952744)) achieves gridless DOA on **arbitrary planar arrays**. A linear operator $\mathbf G$ maps vectorized covariance $\operatorname{vec}(\hat{\mathbf R}_{xx})\approx\mathbf G\vec b$ to uniform angular Fourier coefficients $\vec b$, which obey an annihilating filter $\mathbf T(\vec b)\vec c=\vec 0$. Alternating Cadzow projection updates $\vec b$ and $\vec c$, and polynomial root-finding on $\sum_{k=0}^K c_k z^{-k}=0$ recovers continuous bearings (sensitive below $0\ \mathrm{dB}$ SNR).
- **Atomic Norm Minimization (ANM)** ([Tang et al., 2013](https://doi.org/10.1109/TIT.2013.2277451)) eliminates grids on ULAs by minimizing continuous atomic norm $\|\vec x\|_{\mathcal A}$ via the Carathéodory–Vandermonde Toeplitz SDP ($\mu\approx\sigma\sqrt{M\ln M}$):

$$\min_{\vec u\in\mathbb C^M,\,t\in\mathbb R,\,\vec x\in\mathbb C^M}\frac{1}{2M}\operatorname{tr}\!\big(\mathcal T(\vec u)\big)+\frac{1}{2}t+\frac{1}{2\mu}\|\vec y-\vec x\|_2^2
\quad\text{s.t.}\quad\begin{bmatrix}\mathcal T(\vec u)&\vec x\\\vec x^H&t\end{bmatrix}\succeq\mathbf 0.\tag{4-32}$$

Running root-MUSIC on optimal Toeplitz matrix $\mathcal T(\vec u^*)$ recovers continuous angles even from a **single snapshot**, though interior-point SDP scales as $O(M^{3.5})$ and requires ADMM for real-time execution.

![Figure 143: Discrete off-grid leakage vs. gridless recovery and neural SELD ACCDOA vectors](../figures_en/fig143_sparse_gridless_seld_accdoa.png)

> **How to read Figure 143**: Left contrasts discrete off-grid energy splitting and sidelobe leakage against exact continuous gridless recovery. Right depicts the unified ACCDOA vector, whose direction encodes DOA and whose norm triggers event detection above threshold.

#### Modern Neural DOA, 3D SELD, and Semantic Acoustic Imaging SAID (2019–2026)

##### Modern Neural SELD Foundations: Physical Spatial Features and Multi-ACCDOA + ADPIT

Deep localization networks perform poorly when fed raw waveforms blindly across varying rooms and microphone arrays. Breakthroughs over 2019–2026 came from pairing **physically aligned spectro-spatial front-end features** with **permutation-invariant, multi-track Cartesian output contracts** and **exact spatial data augmentations**.

**1. Physically Aligned Input Features: FOA Intensity Vector vs. SALSA / SALSA-Lite.**

- **First-Order Ambisonics (FOA) Active Intensity Vector (IV)**: A 4-channel FOA array captures omnidirectional pressure $W[k,\ell]$ and three orthogonal dipole velocities $X[k,\ell],Y[k,\ell],Z[k,\ell]$ (ACN/SN3D convention). Its normalized active intensity points opposite the wave propagation direction (powering the `G04-DOA` STARSS23 clinic estimate of `az = -159.37°`, `el = +78.33°`):

$$\vec I_{\mathrm{FOA}}[k,\ell]=-\frac{\operatorname{Re}\!\big\{W^*[k,\ell]\,[X[k,\ell],\,Y[k,\ell],\,Z[k,\ell]]^\top\big\}}
{|W[k,\ell]|^2+\tfrac{1}{3}\big(|X[k,\ell]|^2+|Y[k,\ell]|^2+|Z[k,\ell]|^2\big)+\varepsilon_{\mathrm{iv}}}.$$

Stacking 4 Log-Mel spectrograms with 3 Mel-averaged intensity maps forms the standard 7-channel FOA feature tensor `[B, 7, T, F]`.

- **SALSA and SALSA-Lite for Microphone Arrays** (Nguyen et al., *IEEE/ACM TASLP* 2022, `arXiv:2110.00275`; ICASSP 2022, `arXiv:2111.08192`): Early microphone-array SELD stacked Log-Mel spectrograms (`[T, F_mel]`) with GCC-PHAT curves (`[T, N_lag]`). Because the vertical axes represented **frequency** in one branch and **delay lag** in the other, a 2D CNN $3\times 3$ kernel could not fuse pitch harmonics with their spatial bearings at the same pixel $(t,f)$. **SALSA** solves this by extracting the principal eigenvector of the local $M\times M$ spatial covariance at every STFT bin, aligning spatial cues pixel-for-pixel with $\log|X_m[k,\ell]|$. **SALSA-Lite** accelerates extraction by roughly **$30\times$** (zero per-bin EVD, streaming-friendly) using **Frequency-Normalized Inter-channel Phase Differences (NIPD)** with an explicit spatial-aliasing mask above $f_{\mathrm{alias}}=c/(2d_{\max})$:

$$\vec\Lambda[k,\ell]=-\frac{c}{2\pi f_k}\,\arg\!\big(X_1^*[k,\ell]\,\vec X_{2:M}[k,\ell]\big)\in\mathbb R^{M-1},\qquad
\vec\Lambda[k,\ell]=\vec 0\ \text{for}\ f_k>\frac{c}{2d_{\max}}.\tag{4-33}$$

Dividing phase by $2\pi f_k$ converts wrapped phases into physical path-length differences $\Delta d_{m1}$. Every harmonic of the same speaker therefore paints the **same constant value across frequency**, letting 2D CNN kernels cluster overlapping speakers immediately. Concatenating $M$ log-magnitude spectrograms with $M-1$ NIPD maps yields `[B, 2M-1, T, F]` (`[B, 7, T, F]` for $M=4$ mics, 24 kHz, `n_fft=512`, retaining `192–200` bins). Its failure boundary is spatial aliasing: large-aperture arrays lower $f_{\mathrm{alias}}$, narrowing the usable NIPD band, and single-bin phase is noisier than SALSA's smoothed covariance under severe reverb.

```text
M-ch 24 kHz audio -> STFT (n_fft=512, hop=120..300, keep F=192..200)
  ├──► Log-magnitude: log|X_m[k,l]|                    -> [B, M, T, F]
  └──► Spatial cue (pixel-aligned at every (k,l)):
         ├─ SALSA:      phase-norm top eigenvector     -> [B, M-1, T, F]
         └─ SALSA-Lite: -c/(2*pi*f) * arg(X1* Xm)      -> [B, M-1, T, F]
                        (zero-masked for f > c/(2*d_max))
  ▼  Concatenate along channel axis
  Feature tensor: [B, 2M-1, T, F] (4-mic -> [B, 7, T, F]) -> SELD Net
```

**2. Target Contract Evolution: SELDnet → ACCDOA → Multi-ACCDOA + ADPIT.**

- **SELDnet Baseline** (Adavanne et al., *IEEE JSTSP* 2019, `arXiv:1807.00129`): The pioneer end-to-end SELD CRNN maps `[B, 2M, T, F]` through 3 Conv2D blocks (pooling only along frequency to preserve frame rate $T$) and 2 BiGRU layers (`128` hidden units/direction, ~`0.5–1.0M` parameters) into dual heads: SED probabilities `[B, T, C]` (Sigmoid + BCE) and Cartesian unit DOAs `[B, T, 3C]` (Tanh + masked MSE), trained with $\mathcal L=\mathcal L_{\mathrm{BCE}}+\beta\mathcal L_{\mathrm{MSE}}$ (`Adam`, LR `1e-3`, batch `16–32`, `50–100` epochs). Cartesian coordinates eliminated $\pm 180^\circ$ wrap-around discontinuities, yet SELDnet suffered three structural flaws: (1) **same-class overlap collapse** (one vector per class averages two simultaneous male talkers into a phantom midpoint); (2) **hard-sharing gradient conflict** (SED prefers spatial invariance while DOA demands spatial sensitivity); and (3) brittle sensitivity to loss weight $\beta$.

```text
M-ch STFT [B, 2M, T, F]
  ──► 3x Conv2D(3x3, C=64) + BN + ReLU + Freq MaxPool((1,8),(1,8),(1,2))
      Output: [B, 64, T, F']  ──► Flatten C*F' -> [B, T, 64*F']
  ──► 2-layer BiGRU (128 hidden/dir) -> [B, T, 128]
      ├──► SED Head (FC + Sigmoid) -> y_SED: [B, T, C]   (BCE loss)
      └──► DOA Head (FC + Tanh)    -> y_DOA: [B, T, 3C]  (masked MSE)
```

- **ACCDOA** (Shimada et al., ICASSP 2021, `arXiv:2010.15306`): Couples binary class activity $a_c[\ell]\in\{0,1\}$ and unit bearing $\vec u_c[\ell]\in\mathbb S^2$ into one 3D vector $\mathbf y_c[\ell]=a_c[\ell]\vec u_c[\ell]\in\mathbb R^3$, unifying detection and localization under a single MSE loss and removing $\beta$ tuning. Note that $\|\hat{\mathbf y}_c[\ell]\|_2$ is an activity score—neither physical range nor a calibrated probability.
- **Multi-ACCDOA + ADPIT** (Shimada et al., ICASSP 2022, `arXiv:2110.07124`): Expands each of $C$ classes into $N=3$ parallel tracks (`[B, T, N, C, 3]` at 10 Hz / `100 ms` frame rate; zero added inference latency or state cache). If only one source is active while two tracks sit empty, naive Permutation-Invariant Training (PIT) lets the network leak energy into empty tracks and trigger false positives. **Auxiliary Duplicating PIT (ADPIT)** duplicates the active ground-truth vector into empty auxiliary slots across all candidate track permutations $\pi\in\mathcal P$ (3 permutations for 1 source, 6 for 2 sources, 6 for 3 sources) and backpropagates the minimum MSE:

$$\mathcal L_{\mathrm{ADPIT}}=\frac{1}{TCN}\sum_{\ell=1}^{T}\sum_{c=1}^{C}\min_{\pi\in\mathcal P}\sum_{n=1}^{N}\left\|\hat{\mathbf y}_{c,n}[\ell]-\mathbf y_{c,\pi(n)}[\ell]\right\|_2^2.\tag{4-34}$$

At inference, **track unification** marks track $n$ active if $\|\hat{\mathbf y}_{c,n}[\ell]\|_2>\tau_{\mathrm{act}}$ (official baseline $\tau_{\mathrm{act}}=0.5$) and merges active same-class tracks separated by less than $15^\circ$.

**Mental Worked Example (Why ADPIT Beats Plain PIT on a Single Active Source).** Suppose class "Speech" has one true source at $\vec u_1=[1,0,0]^\top$ and $N=3$ tracks predict $\hat{\mathbf y}_1=[0.9,0,0]^\top$, $\hat{\mathbf y}_2=[0.85,0,0]^\top$, and $\hat{\mathbf y}_3=[0,0,0]^\top$. Under plain PIT (targets $[\vec u_1,\vec 0,\vec 0]$), track 2 incurs squared error $0.85^2=0.7225$ even though it points at the true talker, causing noisy gradient oscillation between tracks 1 and 2. Under ADPIT, the single-source duplicated target is $[\vec u_1,\vec u_1,\vec u_1]$, rewarding coherent redundant alignment while inference track unification merges tracks 1 and 2 ($0^\circ<15^\circ$) into one clean detection.

![Figure 266: SALSA-Lite features and backend evolution from SELDnet to Multi-ACCDOA and ADPIT](../figures_en/fig266_seldnet_multi_accdoa_salsa_arch.png)

> **How to read Figure 266**: (a) SALSA-Lite aligns aliasing-masked NIPD pixel-for-pixel with log-magnitude spectrograms without per-bin eigendecomposition. (b) Backend outputs evolve from SELDnet dual heads to 3-track Multi-ACCDOA with ADPIT, removing $\beta$ tuning and same-class overlap collapse. Independently redrawn after Adavanne et al. (2019), Nguyen et al. (2022), and Shimada et al. (2022).

**Executable Reference: SALSA-Lite Extraction, ADPIT Loss, Track Unification, and ACS Augmentation.**

```python
import numpy as np

def extract_salsa_lite(X_stft, freqs_hz, d_max, c=343.0, eps=1e-10):
    """SALSA-Lite feature tensor [2M-1, T, F] from STFT X_stft [M, T, F]."""
    M, T, F = X_stft.shape
    log_mag = np.log(np.maximum(np.abs(X_stft), eps))
    cross = np.conj(X_stft[0:1]) * X_stft[1:]             # [M-1, T, F]
    phase_diff = np.angle(cross)
    f_safe = np.maximum(freqs_hz, 1.0)[None, None, :]
    nipd = -(c / (2.0 * np.pi * f_safe)) * phase_diff
    f_alias = c / (2.0 * d_max)
    nipd[:, :, (freqs_hz <= 0.0) | (freqs_hz > f_alias)] = 0.0
    return np.concatenate([log_mag, nipd], axis=0)        # [2M-1, T, F]

def adpit_loss_3track(pred, gt_list):
    """Multi-ACCDOA ADPIT loss for N=3 tracks; pred [T, 3, C, 3], gt_list len 3."""
    # gt_list = [A0, A1, A2], each [T, C, 3] (padded by duplicating active sources)
    perms = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]
    losses = []
    for p0, p1, p2 in perms:
        tgt = np.stack([gt_list[p0], gt_list[p1], gt_list[p2]], axis=1)
        losses.append(np.mean((pred - tgt) ** 2, axis=(1, 3)))  # [T, C]
    return float(np.mean(np.min(np.stack(losses, axis=0), axis=0)))

def unify_multi_accdoa_tracks(pred_frame, act_th=0.5, merge_deg=15.0):
    """Merge active same-class tracks closer than merge_deg; pred_frame [N, C, 3]."""
    N, C, _ = pred_frame.shape
    cos_th = float(np.cos(np.deg2rad(merge_deg)))
    detections = []
    for cls_id in range(C):
        vecs = [pred_frame[n, cls_id] for n in range(N)
                if np.linalg.norm(pred_frame[n, cls_id]) > act_th]
        used = [False] * len(vecs)
        for i, v in enumerate(vecs):
            if used[i]:
                continue
            cluster = [v]
            used[i] = True
            u_i = v / np.linalg.norm(v)
            for j in range(i + 1, len(vecs)):
                if not used[j]:
                    u_j = vecs[j] / np.linalg.norm(vecs[j])
                    if float(np.dot(u_i, u_j)) >= cos_th:
                        cluster.append(vecs[j])
                        used[j] = True
            mean_v = np.mean(cluster, axis=0)
            detections.append((cls_id, mean_v / max(np.linalg.norm(mean_v), 1e-12)))
    return detections
```

**3. Exact Spatial Data Augmentation: Audio Channel Swapping (ACS).** Real annotated 3D corpora such as STARSS23 remain relatively small (a few hours). **ACS** (Wang et al., ICASSP 2021, `arXiv:2101.02919`) exploits the octahedral symmetry of 4-channel FOA or tetrahedral arrays to generate **8 physically exact spatial views** per clip without any acoustic distortion: swapping/negating FOA dipoles $(X,Y,Z)$ while applying the identical signed permutation to target DOA coordinates $(x,y,z)$—for example, $(X,Y,Z)\mapsto(-Y,X,Z)$ rotates the entire soundfield by $+90^\circ$ in azimuth, and $(X,Y,Z)\mapsto(X,-Y,Z)$ mirrors left and right. Combining ACS with SpecAugment and random frequency shifting forms the universal training recipe across EINV2, CST-former, and SELD-Mamba.

![Figure 229: End-to-end SELD Multi-ACCDOA and ADPIT training and streaming inference workflow](../figures_en/fig229_seld_multi_accdoa_train_infer_flow.png)

> **How to read Figure 229**: During training, 8-group ACS rotation expands spatial views before SALSA-Lite encoding, spectro-temporal modeling, and Multi-ACCDOA + ADPIT permutation matching. At inference, norm thresholding and $15^\circ$ track unification output 3D bearings, optional range, and event classes with zero extra state cache.

##### EINV2: Event-Independent Dual-Branch Soft Sharing (Cross-Stitch) and Frame-Level PIT

To overcome SELDnet's hard-sharing conflict, **EINV2** (Event-Independent Network v2, Cao et al., ICASSP 2021, `arXiv:2010.13092`) separates SED and DOA into parallel softly coupled streams:

```text
SED stream: Log-Mel [B, 4, T, F] ───────┐
DOA stream: Log-Mel + IV (7ch) /        ├──► [Dual 2D CNN Encoders]
            MIC GCC (10ch) [B,C_in,T,F] │    Cross-Stitch after each block:
                                        │    F_sed' = a11*F_sed + a12*F_doa
                                        │    F_doa' = a21*F_sed + a22*F_doa
  ▼  Time downsampling to 10 Hz label rate (100 ms/frame)
[Multi-Head Self-Attention (MHSA) / Conformer Track Decoder]
  ├──► Event-independent SED tracks: [B, T, N, C]  (N=2 or 3 tracks)
  └──► Event-independent DOA tracks: [B, T, N, 3]
```

- **Key mechanism**: Replaces rigid parameter sharing with learnable $2\times 2$ **Cross-Stitch** linear mixing matrices between parallel SED and DOA encoders, letting the network learn per-layer sharing ratios. Outputs $N$ class-agnostic tracks trained via frame-level PIT:

$$\mathcal L_{\mathrm{PIT}}[\ell]=\min_{\pi\in\mathcal P_N}\sum_{n=1}^{N}\Big[\mathcal L_{\mathrm{BCE}}(\hat{\mathbf y}^{\mathrm{SED}}_{\ell,n},\mathbf y^{\mathrm{SED}}_{\ell,\pi(n)})+\beta\,\mathcal L_{\mathrm{MSE}}(\hat{\mathbf y}^{\mathrm{DOA}}_{\ell,n},\mathbf y^{\mathrm{DOA}}_{\ell,\pi(n)})\Big].$$

- **Layer-by-layer tensor flow (24 kHz, 4 s clip, $N=2$ tracks, $C=13$ classes)**: Input SED `[B, 4, 200, 256]` and DOA `[B, 7, 200, 256]` → 4 dual Conv2D blocks with Cross-Stitch & `(time, freq)` pooling `[B, 512, 40, 2]` → frequency average `[B, 40, 512]` → 2-layer MHSA/Conformer track decoder → linear heads `[B, 40, 2, 13]` (SED) and `[B, 40, 2, 3]` (DOA).
- **Training & streaming ledger**: Trained at `24 kHz` on `4–5 s` clips with `Adam/AdamW`, ACS 8-group rotation, and SpecAugment. Original 2021 CNN+MHSA is compact, whereas a 2024 3-branch Conformer EINV2 scales to **`127.93M` parameters and `34.36 G MACs/s`**. Because MHSA spans full clips, streaming requires causal convolutions plus sliding-window KV-cache or unidirectional GRU/Mamba.
- **Failure boundary**: Frame-level PIT aligns permutations independently per frame, so track identities can swap across consecutive frames without a downstream tracker; dual-head weighting $\beta$ also persists.

##### CST-former: Channel-Spectro-Temporal Tri-Axis Decoupled Self-Attention

**CST-former** (Channel-Spectro-Temporal Transformer, Shul & Choi, ICASSP 2024, `arXiv:2312.12821`) captures multi-axis spectro-spatial structure across channels, frequencies, and time:

```text
24 kHz audio -> STFT (40 ms/960-pt win, 20 ms/480-pt hop)
  -> Log-Mel+IV (7ch) or SALSA-Lite (7ch)
  Input (5 s chunk): [B, C_in=7, T=250, F=64]
  ▼
[3x 2D CNN Front-End] (64 ch, time/freq pool) -> [B, 64, T'=50, F'=8]
  ▼
[2x CST Encoder Blocks] (CMT local bias + 3-axis attention + IRFFN):
  ├─ LPU:      Depthwise Conv injecting local (t,f) inductive bias
  ├─ CA + ULE: Unfolded Local Embedding packs (t,f) -> Channel Attn
  ├─ SA:       8-head Spectral MHSA along F'=8 (cross-harmonic fusion)
  ├─ TA:       8-head Temporal MHSA along T'=50 (trajectory context)
  └─ IRFFN:    Inverted Residual FFN (4x expansion + depthwise conv)
  ▼  Linear Head
  Multi-ACCDOA output: [B, T=50, N=3, C=13, 3]  (5 s @ 10 Hz labels)
```

| CST-former Stage | Operation & Kernel / Heads | Output Tensor Shape (`B=1`, 5 s @ 24 kHz) | Axis Coupling Role |
|---|---|---|---|
| Input Feature | 64-Mel + FOA IV (or SALSA-Lite) | `[1, 7, 250, 64]` | Pixel-aligned spectro-spatial cube |
| 3× 2D CNN Stem | 64-ch Conv2D + BN + ReLU + Pool | `[1, 64, 50, 8]` | Matches 10 Hz label rate (`50` frames / 5 s) |
| LPU + CA (ULE) | Depthwise Conv + Unfolded Channel MHSA | `[1, 64, 50, 8]` | Preserves local $(t,f)$ phase-intensity links |
| Spectral Attn (SA) | 8-head MHSA along $F'=8$ | `[1, 50, 8, 64]` | Clusters harmonics sharing one physical DOA |
| Temporal Attn (TA) | 8-head MHSA along $T'=50$ | `[1, 8, 50, 64]` | Tracks event onset, offset, and smooth motion |
| IRFFN + Linear Head | 4× Inverted Residual FFN → Multi-ACCDOA | `[1, 50, 3, 13, 3]` | 3 tracks × 13 classes × 3D vector (ADPIT) |

![Figure 267: CST-former channel-spectral-temporal tri-axis decoupled attention architecture](../figures_en/fig267_cst_former_triaxis_arch.png)

> **How to read Figure 267**: (a) End-to-end tensor flow maps 5 s clips at 24 kHz through the 2D CNN stem into 10 Hz 3-track Multi-ACCDOA vectors. (b) Zoomed block internals trace LPU, CA with ULE, spectral attention SA, temporal attention TA, and IRFFN. Independently redrawn after Shul & Choi (2024).

- **Key mechanism**: Standard Conformer baselines flatten channels and frequency bins together, discarding explicit cross-channel phase/intensity structure. CST-former uses **Unfolded Local Embedding (ULE)** to preserve local $(t,f)$ neighborhoods during **Channel Attention (CA)**, then separates **Spectral Attention (SA)** and **Temporal Attention (TA)**.
- **Training recipe & streaming ledger**: Trained on STARSS22/23 plus synthetic spatial pretraining with ACS, frequency shifting, and SpecAugment; Multi-ACCDOA + ADPIT loss; `Adam` with 3-stage linear warmup + cosine decay (peak LR `1e-3`, batch size `32`, `500` epochs). CA and SA operate locally per frame; streaming conversion replaces TA's 5 s bidirectional attention with causal sliding-window KV-cache and causal depthwise convolutions in LPU/IRFFN.
- **Failure boundary**: Bound to fixed 4-channel FOA or MIC geometry; cannot transfer zero-shot to arbitrary unseen microphone layouts.

##### FN-SSL, IPDnet, and IPDnet2: Full-Band/Narrow-Band Interleaving and Geometry-Agnostic DP-IPD

A core obstacle of end-to-end SELD networks is **array lock-in**: moving from a 4-mic circle to a 6-mic linear bar forces retraining from scratch. **FN-SSL → IPDnet → IPDnet2** (Audio-WestlakeU: INTERSPEECH 2023 `arXiv:2305.19610`; *IEEE/ACM TASLP* 2024 `arXiv:2405.07021`; 2025 `arXiv:2509.21900`) preserve physical geometry invariance while harnessing deep temporal modeling:

```text
Any M-mic 16 kHz audio -> STFT (512-pt/32 ms win, 256-pt/16 ms hop, F=257)
  Real/Imag normalized input: [B, 2M, F, T] (or pairwise for arbitrary M)
  ▼
  ├─ [FN-SSL / IPDnet]: Full-band BiLSTM (F) <-> Narrow-band causal LSTM
  │    High cost: ~54.4 GFLOPs/s (separate recurrent state at every bin)
  └─ [IPDnet2 (2025, >98% FLOPs cut)]:
       1. Freq-Time Pooling: compress (F, T) -> low-res (F', T')
       2. 8x oSpatialNet blocks (Cross-band <-> Narrow-band causal)
          Scales: Tiny (H=48) / Small (H=96) / Large (H=256)
       3. Inverse Frequency Recovery -> restore full bin resolution F
  ▼  Multi-track Direct-Path IPD (DP-IPD) output
  Tensor: [B, K, 2*N_pairs, F, T] (K=2..3 tracks; cos/sin, 0 if inactive)
  ▼  Classical Geometric Inner-Product Scan (Neural-Cleaned SRP)
  Match DP-IPD to theoretical steering phase of ANY calibrated array -> DOA
```

- **Key mechanism**: Rather than predicting opaque angles, the network predicts **clean Direct-Path Inter-channel Phase Differences (DP-IPD)**—stripping reverberation and diffuse noise from raw inter-microphone phases. Denoting the predicted direct-path unit phase vector for track $n$, pair $p=(i,j)$, bin $k$, and frame $\ell$ as $\hat{\vec\zeta}_{n,p}[k,\ell]=[\hat c_{n,p},\hat s_{n,p}]^\top$ and the theoretical steering phase vector for candidate bearing $\theta$ as $\vec\zeta_p^{\mathrm{theo}}[k,\theta]=[\cos(2\pi f_k\tau_p(\theta)),-\sin(2\pi f_k\tau_p(\theta))]^\top$, a classical broadband geometric inner-product scan maps those purified phases onto any calibrated array geometry at inference time, delivering **zero-shot cross-array transfer**:

$$S_{\mathrm{DP\text{-}IPD}}^{(n)}(\theta,\ell)=\frac{1}{N_{\mathrm{pairs}}F}\sum_{p=1}^{N_{\mathrm{pairs}}}\sum_{k=1}^{F}\hat{\vec\zeta}_{n,p}^\top[k,\ell]\,\vec\zeta_p^{\mathrm{theo}}[k,\theta].\tag{4-35}$$
- **Training recipe**: Dynamic simulation using LibriSpeech dry speech + `gpuRIR` random rooms + diffuse noise + **randomized microphone spacings and geometries**, trained with multi-source PIT MSE on DP-IPD vectors. Evaluated zero-shot on **LOCATA** and **RealMAN** (32-mic, 228 h genuine indoor recordings).
- **Streaming causal ledger & SOTA**: Native online causal inference with `32 ms` STFT window, `16 ms` hop, and **zero future look-ahead**; explicit state cache stores narrow-band causal states across compressed bins $F'$. While original IPDnet demanded **`54.4 GFLOPs/s`**, **IPDnet2-Small ($H=96$)** matches original IPDnet accuracy at **`< 2%` of the compute (`< 1.1 GFLOPs/s`)**, enabling real-time edge CPU deployment, while **IPDnet2-Large ($H=256$)** sets SOTA on LOCATA and RealMAN.
- **Failure boundary**: Requires known calibrated microphone coordinates for the final geometric matching stage; unmodeled rigid-body acoustic scattering (such as a robot head housing) introduces manifold bias.

```python
import numpy as np

def dpipd_geometric_scan(dp_ipd_frame, pair_baselines, grid_dirs, freqs_hz,
                         c=343.0, act_th=0.35):
    """Map predicted DP-IPD [K, 2*N_pairs, F] onto any calibrated array geometry."""
    K, _, F = dp_ipd_frame.shape
    N_pairs = len(pair_baselines)
    N_grid = len(grid_dirs)
    # Precompute unit-circle theoretical phase cos/sin for all pairs and grid angles
    # tau_{ij}(u) = -b_{ij}^T u / c; steering phase = exp(+j * 2*pi*f * (-tau))
    taus = -(grid_dirs @ pair_baselines.T) / c            # [N_grid, N_pairs]
    phi = -2.0 * np.pi * taus[:, :, None] * freqs_hz[None, None, :]
    ref_cos, ref_sin = np.cos(phi), np.sin(phi)           # [N_grid, N_pairs, F]

    doas = []
    for k in range(K):
        pred_cos = dp_ipd_frame[k, :N_pairs, :]           # [N_pairs, F]
        pred_sin = dp_ipd_frame[k, N_pairs:, :]
        # Norm encodes source activity; inactive tracks predict near-zero vectors
        energy = float(np.mean(np.sqrt(pred_cos ** 2 + pred_sin ** 2)))
        if energy < act_th:
            continue
        score = np.einsum("gpf,pf->g", ref_cos, pred_cos) + np.einsum(
            "gpf,pf->g", ref_sin, pred_sin
        )
        doas.append(int(np.argmax(score)))
    return doas
```

![Figure 268: IPDnet2 causal streaming architecture, zero-shot DP-IPD geometric scan, and compute savings](../figures_en/fig268_ipdnet_ipdnet2_streaming_arch.png)

> **How to read Figure 268**: (a) IPDnet2 runs strictly causal 16 ms frames through frequency–time pooling and oSpatialNet blocks to predict clean DP-IPD vectors, which match any calibrated array dictionary zero-shot. (b) The log-scale chart shows compute reductions exceeding 98% over original IPDnet. Independently redrawn after Wang et al. (2024/2025).

##### Cross3D, SRP-DNN, and Neural-SRP: Causal Neuralization of Classical SRP

Classical SRP-PHAT weights every bin equally and sums heuristic correlations. Three neural architectures replace or refine parts of the SRP pipeline while preserving spatial interpretability:

- **SRP-DNN** (Wang et al., ICASSP / *IEEE/ACM TASLP*): Trains a deep CRNN/TCN to predict clean direct-path phase features or soft per-bin spatial likelihood weights that directly replace raw PHAT weights inside the SRP spatial grid search. Like IPDnet, SRP-DNN decouples neural denoising from array geometry so a single trained checkpoint transfers across sensor layouts.
- **Cross3D** (Díaz-Guerra et al., *IEEE/ACM TASLP* 2021, `arXiv:2006.09006`): Feeds classical SRP-PHAT spherical power maps `[B, 1, T, N_el, N_az]` into a **fully causal 3D CNN** that jointly suppresses reverberant sidelobes and smooths source trajectories into `[B, T, 3]`. Robust on LOCATA, yet tied to fixed array geometry and single-source tracking.
- **Neural-SRP** (Grinstein et al., `arXiv:2403.09455`): Generalizes SRP to **arbitrary distributed or wireless arrays** by mirroring SRP's pairwise summation in latent space:

```text
For each pair (i, j) among N_pairs:
  Pairwise STFT phase [B, 2, T, F] -> Shared 2D CNN -> Freq Avg
    -> Causal GRU/LSTM -> Concat 3D coords phi_{i,j} (mics + grid point)
  ▼  Permutation-invariant sum over pairs (isomorphic to classical SRP)
  Mean / Sum over all N_pairs -> MLP -> Spatial heatmap [B, T, H_g, W_g]
```

Trained on `gpuRIR` multi-room distributed layouts with heatmap MSE or cross-entropy loss, Neural-SRP natively supports streaming causal inference via per-pair RNN hidden states. Compute scales linearly with active pairs $N_{\mathrm{pairs}}=M(M-1)/2$, so large wireless networks ([Chapter 13](13_distributed-enhancement.md)) restrict pairing to local neighborhoods.

##### 3D Distance-Aware SELD (2024) and Consumer Stereo-SELD (2025): USTC NERC-SLIP, SELD-Mamba, and DCASE 2025 Stereo

Between 2024 and 2025, DCASE Task 3 drove two major paradigm shifts beyond 2D/3D bearing-only SELD:

**1. Distance-Aware 3D SELD (DCASE 2024): USTC NERC-SLIP and SELD-Mamba.**
Adding continuous source distance $d\in[0.05,7.5]\ \mathrm{m}$ into single-branch Multi-ACCDDOA (`[B, T, N, C, 4]`) triggers severe gradient imbalance: unbounded distance errors outweigh unit-vector DOA/SED losses by roughly $10:1$, dragging down detection $F_{20^\circ}$. Two 2024–2025 flagships solved this bottleneck:

- **USTC NERC-SLIP** (DCASE 2024 Task 3 Track A #1; Dong et al., ICASSP 2025, `arXiv:2501.10755`): Uses a Squeeze-and-Excitation ResNet-Conformer with **three decoupled branches** (SED / DOA / SDE). Systematic ablations show distance MSE with `[1, 1]` weighting maximizes SED $F_1$, whereas Mean Squared Percentage Error (MSPE) with `[0.1, 2]` minimizes Relative Distance Error (RDE), while setting the SED weight too low stalls detection gradients. Trained with `Adam` (3-stage LR peak `1e-3`, batch `32`, `360k` steps) on STARSS23 + synthetic spatial scenes.
- **SELD-Mamba** (Mu et al., 2024, `arXiv:2408.05057`): Combines three Cross-Stitch branches with **Bidirectional Selective State-Space (BMamba)** blocks replacing quadratic Conformer attention:

```text
4-ch FOA Log-Mel+IV / SALSA [B, 7, T, F]
  ├──► SED Branch ──┐
  ├──► DOA Branch ──┼──► 3-way Cross-Stitch + Bidirectional Mamba (BMamba)
  └──► SDE Branch ──┘    Linear O(T) sequence cost (5.4x vs Conformer)
        ▼
  Track heads: SED [B,T,N,C] + DOA [B,T,N,3] + Distance SDE [B,T,N,1]
  Two-stage training: Stage 1 (lambda_3=0) -> Stage 2 (lambda_3=3)
```

On STARSS23, SELD-Mamba slashes cost by **`5.4x`** versus 3-branch Conformer-EINV2—from `127.93M` params / `34.36 G MACs/s` down to **`75.14M` params / `6.35 G MACs/s`**. Crucially, it adopts **two-stage decoupled training** under weights $(\lambda_1,\lambda_2,\lambda_3)=(25,5,1)$: Stage 1 sets $\lambda_3=0$ to lock in $F_{20^\circ}$ and DOAE first; Stage 2 activates $\lambda_3=3$ to refine distance, reaching **SELDscore `0.381`**. Replacing BMamba with unidirectional Causal Mamba yields an $O(1)$ per-layer SSM state cache without growing KV-caches.
- **Physical failure boundary**: Single-array blind ranging extracts cues mainly from DRR and spectral roll-off; moving to an unseen room with much higher $T_{60}$ or an outdoor free field causes severe RDE drift.

**2. Consumer Stereo-SELD and Multimodal Disambiguation (DCASE 2025, `arXiv:2507.12042`).**
To match mass-market smartphones and laptops, DCASE 2025 Task 3 converted 4-channel FOA + $360^\circ$ STARSS23 into **2-channel Mid/Side stereo + $100^\circ$ horizontal FOV 16:9 video**, adding onscreen/offscreen classification (`Audio-only` official baseline: $F_{20^\circ/1}=22.8\%$, $\mathrm{DOAE}=24.5^\circ$). Two-channel stereo physically suffers front–back and elevation ambiguity, folding the rear hemisphere onto the front.
- **Physical Mirror Augmentation**: **Left–Right Channel Swapping** exchanges stereo L/R audio tracks while horizontally flipping video frames and negating azimuth labels—100% physically exact.
- **BiMamba-PSELDnet** (Gao et al., `arXiv:2506.13455` / `arXiv:2507.09570`): Pairs a pretrained PSELDnet encoder with asymmetric convolutions and BiMamba decoding to beat Conformer baselines at lower compute.
- **CLAP + OWL-ViT Cross-Modal Conformer** (Berghi & Jackson, DCASE 2025 Track B #2, `arXiv:2509.06598`): Fuses pretrained CLAP audio semantics with OWL-ViT open-vocabulary visual detections and human keypoints inside a Cross-Modal Conformer, using visual presence to break stereo front–back ambiguity and onscreen/offscreen boundaries (offline clip-level due to CLAP and bidirectional context).

##### Semantic Acoustic Imaging Paradigm (2026): SAID and STAIRS26 Dense Radiation Mapping

In 2026, [Semantic Acoustic Imaging](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) broke free of point-source coordinates altogether. **SAID** (DCASE 2026 Task 3 Track A #1, [arXiv:2609.31492v1](https://arxiv.org/html/2609.31492v1); Wang, Liang, Cao, Kong, CUHK et al., 2026-09-25; see the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#said-semantic-imaging)) predicts dense $360^\circ\times 180^\circ$ panoramic semantic radiation maps at $10\ \mathrm{FPS}$ ($1^\circ/\text{pixel}$) from just **4-channel spatial audio**, supervising against 32-channel Eigenmike proximal-gradient ground truth on **STAIRS26**:

```text
Input: 4-ch spatial audio (STAIRS26 32-ch Eigenmike subset, 10 FPS)
  ▼
[Stage 1: Audio2Sph Encoder]  (Pretrained LABEL-FREE on online scenes)
  Maps 4-ch audio -> spherical panorama [B, C_sph, T_10fps, H_el, W_az]
  Supervised purely by high-res directional acoustic energy inversion
  ▼
[Stage 2: Sph2Imaging Decoder] (Fine-tuned end-to-end on STAIRS26)
  Outputs 10 FPS x 360° x 180° dense semantic acoustic radiation maps:
    (1) Event class across 13 categories
    (2) Polygonal spatial masks (handles extended non-point sources)
    (3) Per-pixel normalized acoustic radiation intensity in [0.0, 1.0]
```

SAID won **DCASE 2026 Task 3 Track A (#1)** with **Macro mAP = `0.1080`** and **Macro Pearson $r$ = `0.3962`**, directly uniting Chapter 4 SELD with [Chapter 12 Acoustic Imaging](12_acoustic-imaging.md). Its core boundary reflects physics: super-resolving 4 channels into a 32-channel radiation map is severely underdetermined when sources sit closer than the 4-mic Rayleigh limit or reflect strongly off hard walls, and dense panoramic decoding currently targets GPU servers rather than microcontrollers.

##### Modern Neural DOA / 3D SELD Comparison Ledger and Streaming Causal State Cache

**Streaming Causal Latency and Explicit State-Cache Ledger.** Before exporting any neural localizer to ONNX or C/C++ firmware, audit its total algorithmic latency $D_{\mathrm{alg}} = (L_{\mathrm{win}} + N_{\mathrm{la}} H + D_{\mathrm{buf}})/f_s$ and the exact cross-frame state tensors that must persist at batch size $B=1$:

| Streaming Architecture | Window / Hop / Look-Ahead | Algorithmic Latency $D_{\mathrm{alg}}$ | Explicit Cross-Frame State Tensors (`B=1`) | State Memory (FP32 Est.) |
|---|---|---|---|---|
| **Causal SELDnet** (1-way GRU) | `40 ms` / `20 ms` / `0` frames | `40 ms` | `h_gru: [2, 1, 128]` + 3× causal Conv2D time buffers | `~8–16 KiB` (theory est.) |
| **IPDnet2-Small** ($H=96$) | `32 ms` / `16 ms` / `0` frames | **`32 ms`** | 8× oSpatialNet narrow-band causal states across $F'$ bins | `< 2 MiB` (`<1.1 GFLOPs/s`) |
| **Neural-SRP** (causal GRU) | `32 ms` / `16 ms` / `0` frames | `32 ms` | Per-pair GRU hidden state `[N_pairs, 1, H_rnn]` | Scales $O(N_{\mathrm{pairs}})$ |
| **Causal SELD-Mamba** (1-way) | `40 ms` / `20 ms` / `0`–`4` frames | `40–120 ms` | Fixed $O(1)$ per-layer SSM state + short Conv1D cache | Constant in clip length $T$ |
| **CST-former / SAID** (offline) | `5 s` chunk / `10 FPS` dense map | `5000 ms` / server batch | Needs sliding-window TA KV-cache to stream | Server / NPU GPU class |

**Flagship Neural DOA / 3D SELD / SAID Comparison Ledger (Through 2026):**

| Model (Year) | Input Feature & Tensor | Output Contract & Loss | Streaming / Compute Profile | Verified Benchmark & Key Boundary |
|---|---|---|---|---|
| **SELDnet** (2019) | Raw spec `[B,2M,T,F]` | Dual SED+DOA (BCE+$\beta$MSE) | `~0.5–1M` params; causal via 1-way GRU | Baseline; collapses on same-class overlap |
| **EINV2** (2021/24) | Log-Mel + IV/GCC `[B,C,T,F]` | $N$-track PIT (BCE+$\beta$MSE) | Compact 2021; `127.9M / 34.4G` (2024 3-br) | Soft Cross-Stitch sharing; frame-level ID jitter |
| **SALSA-Lite + Multi-ACCDOA** (2022) | Log-Spec + NIPD `[B,2M-1,T,F]` | `[B,T,N,C,3]` + **ADPIT** | `30x` faster feat than SALSA; 0 head lag | DCASE 2022–25 staple; aliases above $c/(2d_{\max})$ |
| **CST-former** (2024) | 24 kHz Log-Mel+IV `[B,C,250,64]` | Multi-ACCDOA + ADPIT | Offline 5 s TA (causal KV-cache viable) | Beats Conformer on STARSS22/23; fixed 4-ch |
| **IPDnet2** (2025) | 16 kHz STFT `[B,2M,F,T]` | DP-IPD `[B,K,2N_p,F,T]` + PIT | **Causal 32 ms/16 ms**, `<1.1 GFLOPs/s` (S) | **Zero-shot any array**; LOCATA & RealMAN SOTA |
| **SRP-DNN / Neural-SRP** (2024) | Pairwise STFT + coords | Purified SRP / 2D-3D heatmap | **Causal** per-pair RNN; $O(N_{\mathrm{pairs}})$ | Arbitrary distributed WASNs; needs sensor coords |
| **SELD-Mamba** (2024) | 4-ch FOA / SALSA | 3-br SED+DOA+SDE (2-stage) | `75.14M / 6.35 G MACs/s` (**`5.4x`** vs Conf.) | STARSS23 **SELDscore `0.381`**; DRR range drift |
| **Stereo-SELD** (2025) | 2-ch M/S + $100^\circ$ video | Folded Stereo Multi-ACCDOA | BiMamba-PSELDnet / CLAP+OWL-ViT | DCASE 2025; audio-only front–back ambiguity |
| **SAID** (2026) | 4-ch spatial (10 FPS) | $360^\circ\times 180^\circ$ semantic map | Server GPU (`Audio2Sph + Sph2Imaging`) | **DCASE 2026 Track A #1** (`mAP 0.108`, `r 0.396`) |

A fuller architecture comparison table also lives in the [Advanced Deep-Dive Manual](../deep-dives_en/doa-bf-advanced.md#sec-3-3).

#### Multi-Angle Real-Scene Contrasts and Classical vs. Neural Engineering Decision Matrix

Real deployments rarely match one textbook assumption. Map your acoustic environment across five contrasting scenarios—anchored directly to the `G04-DOA` real clinic recordings—before committing to a classical or neural stack:

| Real Scenario (`G04-DOA` Anchor) | Primary Bottleneck | Recommended Baseline & Upgrade | Why Alternative Families Fail Here |
|---|---|---|---|
| **1. Smart speaker single talker** (`g04doa_locata_t1_single.wav`) | Moderate room reverb (`5.0°` SRP/MUSIC spread) + tight MCU budget | **SVD-PHAT / SMP-PHAT** + VAD freeze; add CDR weights if $T_{60}>0.6\ \mathrm{s}$ | Full neural SELD wastes RAM/power when event classes are unneeded |
| **2. Meeting room overlapping talkers** (`g04doa_locata_t2_dual.wav`) | Close angular overlap (`-17°` vs. `-26°`, `9°` gap) + coherent reflections | **FBSS-MUSIC** / **IPDnet2-Small** (`<1.1 GFLOPs/s`, causal `16 ms` hop) | Dual-mic GCC-PHAT merges peaks; Bartlett cannot resolve inside mainlobe |
| **3. Reverberant moving indoor speech** (`g04doa_realman_indoor.wav`) | Multipath tails + non-stationary talker motion (`2.0°` blind agreement) | **CDR/DPD-weighted SRP-PHAT** or **IPDnet2** + Ch. 9 Kalman tracker | Unweighted single-frame MUSIC/Capon jumps onto specular wall bursts |
| **4. 3D multi-event smart home / AR** (`g04doa_starss23_foa_3d.wav`) | Simultaneous 3D azimuth/elevation (`-159.4°/+78.3°`), class ID, and distance | **SALSA-Lite / FOA IV + SELD-Mamba** (3-branch) or **Stereo-SELD** (2-ch+video) | Classical DOA cannot classify 13 sound events or regress blind range |
| **5. Distributed WASNs / Dense Imaging** (Ch. 12 & Ch. 13 handoff) | Arbitrary unregularized node placement or extended non-point sources | **Neural-SRP** / **IPDnet2** (arbitrary layouts); **SAID** (dense semantic maps) | Root-MUSIC, FBSS, and fixed-4ch CST-former break on irregular geometries |

Use this compact engineering decision rubric when choosing between **Classical Physical** and **Modern Neural** localization:

- **Pick Classical Physical (GCC/SRP-PHAT, FBSS-MUSIC, TLS-ESPRIT)** when compute is sub-10 MFLOPs (MCU/DSP), zero training data exists, microphone geometry is calibrated, and strict deterministic interpretability or `1–5 ms` latency is mandatory.
- **Pick Hybrid Geometry-Aware Neural (IPDnet2, Neural-SRP)** when severe reverberation and multi-speaker overlap degrade SRP-PHAT, yet your product line spans multiple microphone geometries and needs `< 20 ms` causal streaming on an edge CPU/NPU.
- **Pick End-to-End 3D SELD / Semantic Imaging (CST-former, SELD-Mamba, Stereo-SELD, SAID)** when downstream tasks require joint sound-event classification, blind distance estimation, audio-visual onscreen binding, or dense semantic radiation maps.

**Four Deployment Checkpoints.** Before shipping a localization pipeline or wrapping open-source libraries such as `pyroomacoustics`, `doatools`, or ODAS (catalogued in the [Spatial Processing Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)), pass four checks:

- **Axis and angle conventions**: Verify `(channel, dim)` coordinates, `(channel, freq, frame)` STFT layouts, and clockwise-from-$+y$ azimuth.
- **Ill-conditioning guards**: Raise relative loading or fall back smoothly to SRP-PHAT when Capon faces scarce snapshots so outputs never emit `NaN`.
- **Physical constants**: Log sample rate, channel wiring order, speed of sound, and active speech band together.
- **Cross-array validation**: Confirm that neural SELD or IPDnet2 beats analytical baselines on unseen rooms and calibrated hardware under matched metrics.

<a name="sec-4-8"></a>

### 4.8 Master Comparison, Multi-Angle Real Scenarios, and Resolution Boundaries

The table below compares all localization families across inputs, source-count priors, assumptions, and failure modes:

| Method | Input → Output | Needs Prior $K$ | Core Assumptions | Typical Failure Modes | Dominant Cost |
|---|---|---|---|---|---|
| GCC-PHAT / ML | 2 channels → 1 main TDOA | No | Single dominant source, wideband, sync | Multi-source pairing, low-DRR false peaks, deadband/1-frame ML blow-up | $O(N\log N)$ |
| SRP-PHAT (H/SVD/SMP) | Multi-pair → spatial map | Rules for multi-peak | Accurate geometry & sound speed | Grid quantization, specular false peaks, near-field SMP mismatch | $O(N_{\mathrm{grid}}M^2)$ (accelerable $10\text{--}100\times$) |
| Bartlett | Covariance → conventional spectrum | No | Accurate steering manifold | Wide mainlobe, sidelobes bury weak sources | $O(TM^2+N_{\mathrm{grid}}M^2)$ |
| Capon | Covariance → adaptive spectrum | No | Invertible loaded SCM, accurate manifold | Scarce-snapshot instability, coherent multipath, mismatch | $O(M^3+N_{\mathrm{grid}}M^2)$ |
| MUSIC / root-MUSIC | Noise subspace → pseudospectrum / roots | **Yes** | $K<M$, full-rank sources, white noise | Wrong $K$, coherent collapse (use FBSS), calibration error | $O(M^3)$ (+ scan) |
| LS/TLS/UCA-ESPRIT | Shifted / mode subarrays → parameters | **Yes** | Translational subarrays or mode eq. | Geometry mismatch, coherence, aliasing, Bessel nulls | $O(M^3)$ |
| Sparse / Gridless | Dictionary or SDP → sparse DOAs | Via regularizer | Spatial sparsity, minimum separation | Off-grid mismatch, SDP compute $O(M^{3.5})$ | Solver-dependent |
| Neural DOA / SELD / SAID | Spectro-spatial / FOA / STFT → DOA / 3D / map | Head-dependent | Training covers acoustics; DP-IPD needs coords | Domain shift, DRR range drift, fixed-array lock-in (non-IPD) | `<1.1 GFLOPs/s` (IPDnet2-S) to GPU (SAID) |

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
\end{aligned}\tag{4-36}$$

$$\sigma_\tau^2\ge\left[8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\right]^{-1}\quad(\mathrm{s}^2).\tag{4-37}$$

Remember four physical laws built into Eqs. (4-36)–(4-37):

1. **Endfire degradation**: As $\theta\to\pm 90^\circ$, $\cos\theta\to 0$ and the angular standard-deviation floor grows as $(\cos\theta)^{-1}$.
2. **Fixed spacing $1/M^3$ vs. fixed aperture $1/M$**: Adding sensors at fixed spacing $d$ expands aperture and slashes variance as $1/M^3$. Packing more sensors inside a fixed housing $D=(M-1)d$ improves variance only as $1/M$.
3. **Random-source low-SNR penalty**: A stochastic Gaussian source multiplies Eq. (4-36) by $(1+\frac{1}{M\cdot\mathrm{SNR}})$, degrading as $1/\mathrm{SNR}^2$ at very low SNR.
4. **Local curvature blind spot**: The CRLB measures curvature near truth only and does not flag global grating-lobe aliasing when $d>\lambda/2$ (see [E04-15](#e04-15) for single-channel local Fisher information).

**Worked Example 4-6 (6-Mic Tabletop Array CRLB).** Take $M=6$, $d=1.4\ \mathrm{cm}$, $f=1\ \mathrm{kHz}$, and $c=343\ \mathrm{m/s}$. At baseline $L_{\mathrm{snap}}=100$, $\mathrm{SNR}=10\ \mathrm{dB}$, and $\theta=0^\circ$, the denominator product equals $100\times 10\times 210\times 0.0658\times 1\approx 1.38\times 10^4$, giving variance floor $4.34\times 10^{-4}\ \mathrm{rad}^2$ and angular standard deviation **$1.19^\circ$**. Scaling is instant: dropping SNR by $10\ \mathrm{dB}$ raises the floor to $3.78^\circ$, gaining $10\ \mathrm{dB}$ or $10\times$ snapshots shrinks it to $0.38^\circ$, and steering to $60^\circ$ ($\cos 60^\circ=0.5$) doubles it to $2.39^\circ$.

![Figure 144: Two-source resolution threshold curves and narrowband ULA vs. wideband CRLB](../figures_en/fig144_resolution_threshold_crlb.png)

> **How to read Figure 144**: (a) Minimum resolvable separation vs. SNR. Horizontal dashed lines mark Rayleigh limits for $M=4$ ($30.0^\circ$) and $M=8$ ($14.5^\circ$). Solid $L=100$ MUSIC curves break well below Rayleigh at high SNR before climbing steeply at low SNR. (b) CRLB standard deviation vs. azimuth for $M=8, d=4\ \mathrm{cm}$. Narrowband $1.5\ \mathrm{kHz}$ at `0 dB` (dashed red) and `10 dB` (solid blue) versus $8$-bin wideband $1$–$4\ \mathrm{kHz}$ at `10 dB` (dash-dot green) confirms both $(\cos\theta)^{-1}$ endfire blow-up and wideband Fisher gains.

> **Chapter Summary and Cross-Chapter Handoff**: This chapter spanned the full localization spectrum—from `G04-DOA` real multichannel room captures, streaming GCC-PHAT/ML, accelerated SRP-PHAT, Chan–Ho/LM geometry, Capon/MUSIC/ESPRIT subspaces, wideband focusing, and sparse/gridless recovery through modern neural DOA, 3D SELD (EINV2, CST-former, IPDnet2, Neural-SRP, SELD-Mamba, Stereo-SELD), and 2026 SAID semantic imaging—anchored by empirical resolution trials and CRLB precision floors. Carrying these estimated bearings forward, [Chapter 5 (Beamforming)](05_beamforming.md) extracts target speech while guarding against mismatch self-cancellation, [Chapter 9 (Source Tracking)](09_source-tracking.md) links single-frame bearings into smooth dynamic tracks, and [Chapter 12 (Acoustic Imaging)](12_acoustic-imaging.md) scales panoramic radiation mapping to industrial arrays.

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

> 📄 Page Info: 17 numbered figures + 4 real-audio clinic plots | [Back to Overview](00_overview.md)
