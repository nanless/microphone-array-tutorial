🌐 [简体中文](../chapters/12_acoustic-imaging.md) ｜ **English**

> **Chapter 12 · Extended Topic I (Acoustic Imaging)** | [Overview](00_overview.md) | Previous: [Chapter 11](11_selection-guide.md) | Next: [Chapter 13](13_distributed-enhancement.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m07)

---

## 12. Acoustic Imaging and Noise Source Diagnostics

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to acoustic cameras** should audition the real physical clinic (G13) below, read the wind-tunnel hook and Figure 109, and follow Track 1 from `§12.1` to `§12.11` (skip `[★★ Advanced]` proofs on a first pass). **Array or DSP engineers** can jump straight to [§12.5](#sec-12-5) (DAMAS and 2D-FFT fast deconvolution), [§12.6](#sec-12-6) (exact near-field diagonal-removal compensation), [§12.8](#sec-12-8) (DR CLEAN-SC fixed-point loops and HR-CLEAN-SC), and [§12.11](#sec-12-11) (ROSI rotating de-Dopplerization, Hilbert-SSB ultrasonic listening, NAH/SONAH/ESM, and 2024–2026 neural semantic imaging).
> - **Three Time Tiers**: **Skim 25 min** (audition G13 and review Figures 109, 163, and 217 plus the §12.11 selection table) | **Deep Read 75 min** (work the 2-mic, 2-node hand calculations, deconvolution chain, and industrial physics) | **Hands-On 120 min** (run `toy13` and `chapter12_exercises` for all 18 items).
> - **Cross-Chapter Baton**: Building on spatial spectra in [Chapter 4](04_doa-estimation.md) and scan weights in [Chapter 5](05_beamforming.md), this chapter turns microphone arrays from speech extractors into physical acoustic thermal cameras. It develops CSM construction, diagonal removal, DAMAS/DAMAS2/CMF/CLEAN-SC/HR-CLEAN-SC deconvolution, ROSI de-Dopplerization, Hilbert-SSB ultrasonic heterodyning, NAH/SONAH/ESM, and neural semantic imaging. Next, [Chapter 13](13_distributed-enhancement.md) extends spatial covariance processing across bandwidth-limited wireless microphone networks.

Roll a test car into a wind tunnel at $120\,\mathrm{km/h}$ and a sharp whistle cuts into the cabin. A single microphone spectrum shows excess energy across $2\text{--}4\,\mathrm{kHz}$, yet it cannot separate the side mirror from the A-pillar seam or the door seal. This chapter shifts the microphone array from a speech-enhancement "shotgun mic" to an industrial **acoustic thermal camera**. Using inter-channel amplitude and phase differences, we map invisible sound onto physical **source-power distributions**, strip wide mainlobes and self-noise, and capture sub-wavelength detail in the near field.

**Real Physical Acoustic Imaging and Ultrasound Heterodyne Clinic (G13 · Zero-Synthetic, Zero-Oracle)**

Before deriving matrix equations, lower your headphone volume and audition real physical imaging group **G13** (zero synthetic audio, zero oracle priors). All three `16 kHz`, `3.19 s` clips come from the [Pyramic 48-Channel MEMS Acoustic Array Corpus](https://doi.org/10.5281/zenodo.1209563) (`fq_sample1_spkr1_angle14`, CC-BY-4.0, EPFL LCAV) exported with shared gain `12.38`; full provenance and checksums live in the [clinic v3 metric manifest](../assets/real_audio_clinic_v3/MANIFEST.json) and [attribution notice](../assets/real_audio_clinic_v3/NOTICE.txt):

| Real Recording (Click to Audition) | Measured Metrics and Parameters | Listening and Physical Contrast |
|---|---|---|
| 1. [Reference Single Mic (Unfocused 48-Mic)](../assets/real_audio_clinic_v3/audio/g13_imaging_single_mic_raw.wav) | RMS `-36.35 dBFS`; peak `-15.87 dBFS`; `48` total channels | Omnidirectional single-channel capture where room reflections and background floor blur high-frequency target cues |
| 2. [16-Ch Diagonal-Removed CSM Blind Spatial Focus](../assets/real_audio_clinic_v3/audio/g13_imaging_blind_focus.wav) | `1–6.5 kHz` gain vs. single mic **`+11.22 dB`**; RMS `-25.83 dBFS` | Extracts the dominant spatial mode on the frequency-domain DR CSM, focusing the main source while suppressing uncorrelated self-noise |
| 3. [Focused High-Band Hilbert-SSB Heterodyne (`-2800 Hz`)](../assets/real_audio_clinic_v3/audio/g13_imaging_hilbert_ssb.wav) | Downshift `-2800 Hz` (`3.2–7.2 kHz` to `0.4–4.4 kHz`); RMS `-27.77 dBFS` | Single-sideband analytic downshifting moves high-band acoustic signatures cleanly into the ear's most sensitive band without mirror aliasing |

![G13-1 Acoustic camera reference single-mic recording waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g13_imaging_single_mic_raw.webp)

![G13-2 16-channel diagonal-removed CSM blind spatial focus waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g13_imaging_blind_focus.webp)

![G13-3 Focused high-band Hilbert-SSB single-sideband heterodyne downshift waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g13_imaging_hilbert_ssb.webp)

A companion pure-NumPy micro-toy loads a real 8-channel Pyramic slice to benchmark the 64-mic Vogel golden-angle spiral, diagonal removal (DR), and CLEAN-SC peeling (append `--break no_dr` or `--break wrong_golden_angle` to inspect fault modes):

```bash
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav --en
```

Default verification returns array PSF peak-to-sidelobe ratio (PSLR) `+21.32 dB`, DR weak-source contrast `+108.21 dB`, CLEAN-SC weak-source power `0.0810` (ground truth `0.08`), and dynamic range `+90.07 dB`.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~75 min)** | `§12.1` → `§12.2` → `§12.3` → `§12.4` → `§12.5` → `§12.6` → `§12.7` (matrix dictionary) → `§12.8` → `§12.9` → `§12.10` → `§12.11` (calibration, spiral arrays, ROSI, Hilbert-SSB, NAH, and selection table) | Master the full chain: CSM → dirty map and PSF → diagonal removal (DR) → DAMAS / DAMAS2 / CMF / CLEAN-SC / HR-CLEAN-SC deconvolution → ROSI rotating sources and ultrasonic heterodyning → NAH / SONAH / ESM |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§12.4` (Sarradj 3D steering formulations), `§12.5` (scan-domain NNLS and KKT), `§12.7` (DAMAS–CMF equivalence and $\ell_1$ budgets), `§12.8` (PSD proof and DR CLEAN-SC fixed point), `§12.9` (axial depth of field), `§12.11` (Functional Beamforming, SBL, neural acoustic imaging, and DCASE 2026 SAID) | Dive into mathematical equivalence, 3D depth bias, DR inner fixed-point iterations, curved-surface holography regularization, and 2024–2026 neural semantic imaging |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| CSM ($\mathbf R,\hat{\mathbf R}$) | Cross-Spectral Matrix ($\mathbb{C}^{M\times M}$) | Second-order matrix holding auto- and cross-power spectra at one frequency |
| PSF ($\mathbf P$) | Point Spread Function ($\mathbb{R}^{J\times J}$) | Spatial scan response across all $J$ grid nodes from one unit point source |
| DR ($\mathbf R_{\mathrm{trim}}$) | Diagonal removal | Zeroes the CSM main diagonal to strip independent self-noise with matched compensation |
| DAMAS / NNLS | Projected Gauss–Seidel deconvolution / Non-Negative Least Squares | Solves $\vec b = \mathbf P\vec q$ ($\vec q\ge \vec 0$) to strip wide mainlobes and sidelobes |
| CMF / CLEAN-SC | Covariance Matrix Fitting / CLEAN based on Spatial Source Coherence | Fits observed CSM entries directly, or peels coherent rank-one components iteratively |
| NAH | Nearfield Acoustic Holography | Captures evanescent waves at $z < \lambda/2$ to beat the half-wavelength Rayleigh limit |
| $\vec x[k,\ell],\vec v_\ell,\mathbf R_{vv},\mathbf R_{nn},\kappa$ | Bin-$k$, frame-$\ell$ data; additive self-noise and noise covariances; wavenumber $\kappa = 2\pi f/c$ | Strictly follows `N2`/`N5`/`N7`, avoiding clashes with bin index $k$ |

> **Scope and Reproducibility**: Pure-NumPy solvers live in the [acoustic imaging core](../codes/chapters/ch12/core/imaging.py) and [functional beamforming core](../codes/chapters/ch12/core/functional_beamforming.py). Run `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` from the repository root to verify all 18 exercises. Companion $24\,\mathrm{kHz}$ dual-tone WAVs test phase coding and coherence mismatch rather than wind-tunnel recordings. Open-source interface details live in the [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md), and matrix vectorization proofs live in [Math Toolbox Card M-07](../deep-dives_en/math-toolbox.md#card-m07).

<a name="sec-12-1"></a>

### 12.1 From "Where Is the Sound?" to "How Much Did Each Region Contribute?"

#### Acoustic Imaging Versus Speech Enhancement in 30 Seconds

Direction-of-Arrival (DOA) estimation in [Chapter 4](04_doa-estimation.md) locates angles, and beamforming in [Chapter 5](05_beamforming.md) acts like a telephoto shotgun mic that recovers a clean audio waveform. Acoustic imaging instead acts like a long-exposure **acoustic thermal camera**. Averaging outer products to form $\hat{\mathbf R}$ discards instantaneous waveforms and absolute phases, keeping only channel powers and relative phase statistics. Each pixel measures a region's **mean-square acoustic pressure power**—like rating the wattage of glowing bulbs—rather than a playable speech stream.

| Task | Primary Output | What Validation Requires |
|---|---|---|
| DOA / Localization (Ch. 4) | Direction angles or 3D coordinates | Ground-truth geometry and angular/range error statistics |
| Speech enhancement beamforming (Ch. 5) | Time-domain waveform or STFT spectrum | Clean reference speech, distortion metrics, and residual-noise protocol |
| Noise-source imaging (this chapter) | Spatial source-power map and regional integrals | Wave-propagation model, physical units, coherence assumptions, and zone bounds |
| Semantic acoustic imaging | Sound event classes paired with spatial regions | Ground-truth class labels, region boxes, and detection scoring rules |

Physical acoustic imaging assigns no semantic labels such as "bearing" or "fan." Overlaying a heatmap onto a camera photo aligns coordinates only. Figure 109 maps the complete chain from spiral-array capture and the CSM to conventional scanning and DAMAS/CLEAN-SC deconvolution.

![Figure 109: Acoustic camera scan-plane geometry and deconvolution imaging pipeline](../figures_en/fig109_acoustic_camera_pipeline.png)

Figure 109 highlights two core stages (the diagram denotes the CSM by $\mathbf C$ and scan nodes by $\vec r_j$, matching $\mathbf R$ and $\vec p_j$ below):

- **Panel (a) Scan-plane geometry**: A spiral array on $z=0$ faces a discretized focal grid at distance $z_0$. Unequal propagation paths from each grid node supply the amplitude and phase cues for focusing.
- **Panel (b) Deconvolution pipeline**: Synchronous recordings form the CSM (with optional diagonal removal). Delay-and-sum (DAS) scanning produces a blurred "dirty map" $\vec b = \mathbf P\vec q$ with wide mainlobes and sidelobes. Deconvolution then branches: **DAMAS** inverts the theoretical PSF matrix $\mathbf P$ under non-negativity, whereas **CLEAN-SC** skips theoretical $\mathbf P$ and strips spatially coherent rank-one components straight from the measured CSM to recover a clean power map $\vec q$.

<a name="sec-12-2"></a>

### 12.2 Assigning Every Candidate Source a Propagation Model

#### Single-Frequency Multi-Source Linear Superposition

Fix a frequency bin $f_k$ and stack the $M$ microphone STFT coefficients at snapshot $\ell$ into $\vec x[k,\ell]\in\mathbb{C}^{M\times 1}$ (written $\vec x_\ell$ below). Partition the target region into $J$ candidate grid nodes. Let $s_{j,\ell}$ denote the complex source coefficient at node $j$, $\vec a_j\in\mathbb{C}^{M\times 1}$ its dimensionless propagation vector, and $\vec v_\ell\in\mathbb{C}^{M\times 1}$ additive sensor self-noise. Linear superposition gives:

$$\begin{aligned}
\vec x_\ell&=\sum_{j=1}^{J}\vec a_j s_{j,\ell}+\vec v_\ell\\
&=\mathbf A\vec s_\ell+\vec v_\ell,\\
\mathbf A&=[\vec a_1,\ldots,\vec a_J].
\end{aligned}\tag{12-1}$$

Silent grid nodes satisfy $s_{j,\ell}=0$. Industrial machines often lie in the array near field, so spherical spreading creates noticeable $1/r$ amplitude differences alongside travel-time phase shifts. Assume a quiescent, homogeneous free field, no occlusion, and isotropic monopole sources—picture a tiny pulsing balloon radiating equal spherical waves in every direction. Denote mic $m$ by $\vec r_m$, node $j$ by $\vec p_j$, and a common reference point by $\vec r_0$ (typically the array center). With distances $r_{mj}=\|\vec p_j-\vec r_m\|_2$, $r_{0j}=\|\vec p_j-\vec r_0\|_2$, and wavenumber $\kappa=2\pi f/c$, the steering entry is:

$$\begin{gathered}
\Delta r_{mj}=r_{mj}-r_{0j},\\
a_{mj}(f)=\frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa\Delta r_{mj}},\\
\kappa=\frac{2\pi f}{c}.
\end{gathered}\tag{12-2}$$

Why does the reference distance $r_{0j}$ sit in the numerator while sensor distance $r_{mj}$ sits in the denominator? Because spherical spreading scales complex pressure as $s_j = \frac{C_j}{r_{0j}}e^{-\mathrm{j}\kappa r_{0j}}$ at $\vec r_0$ and $x_{mj} = \frac{C_j}{r_{mj}}e^{-\mathrm{j}\kappa r_{mj}}$ at mic $m$. Dividing cancels the unknown source constant $C_j$ and leaves $x_{mj}/s_j = \frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa(r_{mj}-r_{0j})}$. This convention defines $s_j$ as **the complex pressure that source $j$ alone would produce at reference point $\vec r_0$**. Hence each recovered power $q_j=\mathbb{E}[|s_j|^2]$ carries direct physical units of mean-square pressure ($\mathrm{Pa}^2$) at $\vec r_0$ ([Sarradj 2012](https://doi.org/10.1155/2012/292695)).

**Worked Example (30-Second Near-Field Amplitude and Phase Check).** Set $c=343\,\mathrm{m/s}$, $f=857.5\,\mathrm{Hz}$ ($\lambda=0.40\,\mathrm{m}$, $\kappa=5\pi\,\mathrm{rad/m}$), and $r_{0j}=0.50\,\mathrm{m}$. Place closer Mic 1 at $r_{1j}=0.40\,\mathrm{m}$ ($\Delta r_{1j}=-0.10\,\mathrm{m}$) and farther Mic 2 at $r_{2j}=0.60\,\mathrm{m}$ ($\Delta r_{2j}=+0.10\,\mathrm{m}$). Substituting into Eq. (12-2) yields:

$$a_{1j}=\frac{0.50}{0.40}e^{+\mathrm{j}\pi/2}=+1.25\,\mathrm{j},\qquad a_{2j}=\frac{0.50}{0.60}e^{-\mathrm{j}\pi/2}\approx -0.833\,\mathrm{j}.$$

Mic 1 sits a quarter wavelength closer than $\vec r_0$, so the wave arrives $90^\circ$ early ($+\mathrm{j}$) with $1.25\times$ higher amplitude. Mic 2 sits a quarter wavelength farther, arriving $90^\circ$ late ($-\mathrm{j}$) with $0.833\times$ amplitude. Under this book's Fourier kernel $e^{-\mathrm{j}2\pi ft}$, late arrivals pick up negative phase. In [Chapter 5](05_beamforming.md)'s far-field formula, upstream sensors receive the wave early ($\Delta r_{mj}=-d\sin\theta<0$), turning two negatives into a positive exponent and unifying near- and far-field conventions. Shifting $\vec r_0 \to \vec r_1$ leaves the physical recording $\vec a_j s_j$ unchanged while inversely rescaling $\vec a_j$ and $q_j$ (see [E12-12](#e12-12)).

<a name="sec-12-3"></a>

### 12.3 Forming the Cross-Spectral Matrix from Synchronous Recordings

#### What an Outer Product Preserves

Acoustic imaging solves for spatial power using second-order statistics accumulated across $L$ snapshots—the **Cross-Spectral Matrix (CSM)**:

$$\begin{aligned}
\mathbf R&=\mathbb{E}[\vec x\vec x^H],\\
\hat{\mathbf R}&=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{12-3}$$

Expanding a two-mic single-snapshot outer product gives $\begin{pmatrix}|x_{1,\ell}|^2 & x_{1,\ell}x_{2,\ell}^*\\ x_{2,\ell}x_{1,\ell}^* & |x_{2,\ell}|^2\end{pmatrix}$. Think of the CSM as a pairwise ledger across microphones. Diagonal entries hold each sensor's auto-power. Off-diagonal conjugate pairs store amplitude products and inter-channel phase differences $\angle x_{1,\ell}-\angle x_{2,\ell}$. For any complex weight vector $\vec v$, the quadratic form $\vec v^H\hat{\mathbf R}\vec v = \frac{1}{L}\sum_\ell |\vec v^H\vec x_\ell|^2 \ge 0$ is always non-negative. Every full CSM is therefore **Hermitian positive semidefinite ($\hat{\mathbf R}\succeq 0$)**, ensuring no scan direction produces negative power.

When building single-tone verification benchmarks, distinguish **peak complex amplitude $\vec z_\ell$** from **RMS complex amplitude $\vec s_\ell=\vec z_\ell/\sqrt{2}$**. For a real sinusoid strictly inside $(0, f_s/2)$, the period-averaged squared cosine equals $1/2$. Dividing the peak outer product by $2$ matches time-domain mean-square power, while DC ($f=0$) and Nyquist ($f=f_s/2$) are not halved (see [E12-01](#e12-01)):

$$\begin{aligned}
\mathbf R_{\mathrm{tone}}
&=\frac{1}{2L}\sum_{\ell=1}^{L}\vec z_\ell\vec z_\ell^H\\
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec s_\ell\vec s_\ell^H.
\end{aligned}\tag{12-4}$$

![Figure 163: Welch segmented outer-product averaging and diagonal self-noise versus off-diagonal phase anatomy of an 8x8 CSM](../figures_en/fig163_csm_welch_diagonal_anatomy.png)

Figure 163 unpacks Welch averaging and the anatomy of an $8\times 8$ CSM:

- **Panel (a) Welch outer-product averaging**: The $M$ waveforms are framed with $50\%$ overlap, windowed, and transformed by FFT. Averaging $\vec x[k,\ell]\vec x[k,\ell]^H$ across $L$ snapshots suppresses random cross-terms and separates signal energy $\sum_s q_s\vec a_s\vec a_s^H$ from independent self-noise $\sigma_v^2\mathbf I$.
- **Panel (b) Hermitian CSM anatomy**: Uncorrelated electronic and turbulent self-noise concentrates entirely on the **red main diagonal ($m=n$)**, which §12.6 removes via diagonal removal. The blue off-diagonal triangles obey conjugate symmetry $|\hat R_{mn}|=|\hat R_{nm}|$ (for example, entries $(3,6)$ and $(6,3)$ both equal $1.3$, and $(5,8)$ and $(8,5)$ both equal $1.1$) and preserve all spatial phase cues.

#### Welch One-Sided Spectra and the Incoherent-Source Model

For broadband signals, window each $N$-sample frame by a real window $v[n]$ with energy $U=\sum_{n=0}^{N-1}v[n]^2$, and compute the unnormalized FFT $\vec X[k,\ell]$. Over one-sided bins $0\le k\le \lfloor N/2\rfloor$, the one-sided cross-PSD $\mathbf S[k]$ ($\mathrm{Pa}^2/\mathrm{Hz}$) and per-bin mean-square CSM $\mathbf R_{\mathrm{bin}}[k]$ ($\mathrm{Pa}^2$) are:

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X[k,\ell]\vec X[k,\ell]^H,\\
\mathbf S[k]&=\frac{\varepsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

The one-sided folding factor $\varepsilon_k$ equals $2$ for interior positive bins ($1\le k < N/2$) to fold symmetric negative-frequency energy, and equals $1$ at DC ($k=0$) and Nyquist ($k=N/2$ for even $N$; see [E12-11](#e12-11)). By Parseval's theorem, summing the diagonal across all one-sided bins recovers the exact window-squared weighted time-domain mean-square power. Using $50\%\text{--}75\%$ overlap prevents transient bursts from vanishing at window edges.

##### Exact Parseval Energy Scaling and Dual-Unit Accounting for One-Sided CSMs

Quantitative SPL reporting must separate **per-bin mean-square CSM** from **cross-power spectral density (PSD)**:

- **Mean-square CSM ($\mathrm{Pa}^2$)**: Substituting $\Delta f=f_s/N$ into Eq. (12-5) gives scaling $\frac{\varepsilon_k}{L N U}$. Summing $\mathbf R_{\mathrm{bin},mm}[k]$ over all one-sided bins $0\le k\le \lfloor N/2\rfloor$ equals the time-domain mean-square pressure $\hat P_{\mathrm{rms},m}^2$. Accidentally multiplying DC or Nyquist by $2$ doubles endpoint energy and inflates broadband totals.
- **Cross-PSD ($\mathrm{Pa}^2/\mathrm{Hz}$)**: Scaling is $\frac{\varepsilon_k}{L f_s U}$, so band integration must multiply by $\Delta f$ to recover $\mathrm{Pa}^2$.
- **Verified Parseval closure**: With $50\%$-overlapped periodic Hann windows and exact endpoint weights $\varepsilon_k$, summing the one-sided CSM diagonal matches time-domain mean-square power within roughly $0.0019\,\mathrm{dB}$ (residual comes only from finite edge truncation and 16-bit PCM read-back rounding; see [E12-08](#e12-08) and [E12-11](#e12-11)).

Substituting Eq. (12-1) into $\mathbf R=\mathbb{E}[\vec x\vec x^H]$ with uncorrelated source and noise ($\mathbb{E}[\vec s\vec v^H]=\mathbf 0$) gives $\mathbf R = \mathbf A\mathbf R_{ss}\mathbf A^H + \mathbf R_{nn}$. Standard DAMAS and basic CMF add the **incoherent-source assumption**: distinct grid sources are uncorrelated ($\mathbb{E}[s_j s_h^*]=0$ for $j\ne h$). Then $\mathbf R_{ss}=\operatorname{diag}(q_1,\ldots,q_J)$, and the CSM decomposes into a non-negative sum of rank-one templates:

$$\begin{aligned}
\mathbf R&=\sum_{j=1}^{J}q_j\vec a_j\vec a_j^H+\mathbf R_{nn},\\
q_j&=\mathbb{E}[|s_j|^2]\ge 0.
\end{aligned}\tag{12-6}$$

Watch out for a subtle trap: **time-domain orthogonality does not imply spectral incoherence**. A cosine and a sine at the same frequency have zero real inner product over full periods, yet their single-bin complex cross-spectrum is purely imaginary and $100\%$ coherent. Feeding coherent tones into an incoherent solver yields negative or inflated source estimates (see [E12-03](#e12-03)).

<a name="sec-12-4"></a>

### 12.4 Why Conventional Scan Maps Show Mainlobes and Sidelobes

#### Scanning Quadratic Forms and the Point Spread Function (PSF)

Scan every candidate node $i=1,\ldots,J$ like sweeping a spotlight. Applying spatial weight $\vec w_i$ yields output $y_i=\vec w_i^H\vec x$, whose mean-square power defines the conventional scan map:

$$\begin{aligned}
b_i&=\mathbb{E}[|y_i|^2]
=\vec w_i^H\mathbb{E}[\vec x\vec x^H]\vec w_i
=\vec w_i^H\mathbf R\vec w_i.
\end{aligned}\tag{12-7}$$

To align scan readings directly with reference-point mean-square pressure, this chapter defaults to **unit-gain matched weights** (which reduce to $\vec a_i/M$ in the equal-amplitude far field):

$$\begin{aligned}
\vec w_i&=\frac{\vec a_i}{\vec a_i^H\vec a_i},\\
\vec w_i^H\vec a_i&=1.
\end{aligned}\tag{12-8}$$

Substituting the incoherent model Eq. (12-6) into Eq. (12-7) links the observed scan vector $\vec b$ linearly to the true source powers $\vec q$:

$$\begin{aligned}
b_i&=\sum_{j=1}^J q_j|\vec w_i^H\vec a_j|^2+b_{n,i},\\
P_{ij}&=|\vec w_i^H\vec a_j|^2,\qquad
b_{n,i}=\vec w_i^H\mathbf R_{nn}\vec w_i,\\
\vec b&=\mathbf P\vec q+\vec b_n.
\end{aligned}\tag{12-9}$$

Track the two indices carefully: in $P_{ij}=|\vec w_i^H\vec a_j|^2$, column $j$ indexes the **true source location**, and row $i$ indexes the **scanned observation node**. Placing one unit source at node $j$ produces a blurred spatial footprint equal to column $j$ of $\mathbf P$—the **Point Spread Function (PSF)**. Because finite-aperture steering vectors are not mutually orthogonal, every point source leaks into a finite-width **mainlobe** and distant **sidelobes**. In the near field, the PSF varies with source position, making Eq. (12-9) a dense space-variant linear system rather than a shift-invariant 2D FFT convolution.

#### Anchor Worked Example: Two Microphones and Two Grid Nodes

Define a two-mic ($M=2$), two-node ($J=2$) anchor benchmark used throughout this chapter:

$$\begin{aligned}
\vec a_1&=\begin{pmatrix}1\\1\end{pmatrix},\qquad
\vec a_2=\begin{pmatrix}1\\e^{-\mathrm{j}2\pi/3}\end{pmatrix},\\
\vec w_i&=\frac{\vec a_i}{2}\quad(i=1,2),\qquad
\vec q=\begin{pmatrix}1\\1/4\end{pmatrix}.
\end{aligned}\tag{12-10}$$

Using $e^{-\mathrm{j}2\pi/3}=-1/2-\mathrm{j}\sqrt{3}/2$, the cross-inner product is $\vec w_1^H\vec a_2=\frac{1}{4}-\mathrm{j}\frac{\sqrt{3}}{4}$. Squaring its magnitude yields sidelobe crosstalk $P_{12}=P_{21}=(1/4)^2+(\sqrt{3}/4)^2=1/4$. Without noise:

$$\begin{aligned}
\mathbf P&=\begin{pmatrix}1&1/4\\1/4&1\end{pmatrix},\\
\vec b&=\mathbf P\vec q
=\begin{pmatrix}1 + \frac{1}{4}\times\frac{1}{4}\\
\frac{1}{4}\times 1 + \frac{1}{4}\end{pmatrix}
=\begin{pmatrix}17/16\\1/2\end{pmatrix}.
\end{aligned}\tag{12-11}$$

This small check shows why a dirty map misleads. True source powers are $[1, 0.25]^\top$, yet the scan map reads $[1.0625, 0.50]^\top$—sidelobe leakage doubles the weak source! Summing the two scan pixels gives $1.5625$, overcounting the true total power $1.25$ by $25\%$. Figure 62 pairs this two-node calculation with a 2D $441$-node near-field circular-array scan.

![Figure 62: Point spread function and 2D conventional beamforming scan map](../figures_en/fig62_imaging_psf.png)

Figure 62 walks through four panels:
- **Panel (a)**: An $8$-mic circular array of radius $0.2\,\mathrm{m}$ faces a $21\times 21$ grid at $z=0.6\,\mathrm{m}$. Red stars mark the strong source ($1.0$) and weak source ($0.25$).
- **Panel (b)**: The $2\times 2$ PSF matrix of Eq. (12-11).
- **Panel (c)**: Lighting only the left strong source at $4\,\mathrm{kHz}$ casts an arc sidelobe of $\approx 0.255$ onto the right source's location.
- **Panel (d)**: With both sources active, the sidelobe slope shifts the weak source's local peak (yellow cross) outward by one grid step ($30\,\mathrm{mm}$; see [E12-05](#e12-05)).

Figure 164 shows how propagation and position mismatches further distort scan maps and inversions.

![Figure 164: Effects of propagation and sensor-position mismatch on scan mainlobes and non-negative source inversion](../figures_en/fig164_imaging_model_mismatch.png)

In Figure 164(a), slicing across $z=35\,\mathrm{cm}$ reveals that assuming a far-field plane wave (red dashed) or adding $\pm 12\,\mathrm{mm}$ sensor-position errors (orange dash-dot) drops and shifts the mainlobe. In Figure 164(b), a $22^\circ$ phase mismatch skews two-node inversion to $[0.88, 0.45]$, while full source coherence inflates both estimates to $[1.20, 0.45]$ (analyzed in §12.9).

#### 3D Scanning at Unknown Depth: Sarradj's Four Steering Formulations `[★★ Advanced]`

When scanning a 3D volume with unknown depth $z$, spherical spreading shrinks $\|\vec a_i\|_2$ at shallow depths. Consequently, the weight norm $\|\vec w_i\|_2=1/\|\vec a_i\|_2$ in Eq. (12-8) grows toward the array and pulls peaks artificially closer. [Sarradj (2012)](https://doi.org/10.1155/2012/292695) compared four steering formulations (with Acoular `steer_type` names):

| Formulation and Acoular Name | Weight Expression | Noiseless 3D Peak Location | On-Source Level Estimate | Far-Field Limit ($\lvert a_{mi}\rvert=1$) |
|---|---|---|---|---|
| Formulation I (`classic`) | $w_{mi}^{\mathrm{I}} = \frac{1}{M}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | **Unbiased** (equal weight; lower WNG than IV) | Biased | $\vec a_i/M$ |
| Formulation II (`inverse`) | $w_{mi}^{\mathrm{II}} = \frac{1}{M}\frac{r_{mi}}{r_{0i}}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | Biased | Unbiased ($\vec w_i^H\vec a_i=1$) | $\vec a_i/M$ |
| Formulation III (`true level`, Eq. (12-8)) | $\vec w_i^{\mathrm{III}} = \vec a_i/\|\vec a_i\|_2^2$ | Biased | **Unbiased and max WNG** | $\vec a_i/M$ |
| Formulation IV (`true location`) | $\vec w_i^{\mathrm{IV}} = \vec a_i/(\sqrt{M}\|\vec a_i\|_2)$ | **Unbiased** (fixed norm $1/\sqrt{M}$) | Biased ($\frac{\|\vec a_j\|_2^2}{M}q_j$) | $\vec a_i/M$ |

No fixed conventional weight yields both unbiased 3D peak depth and unbiased source strength simultaneously. In practice, engineers lock the 2D target plane with laser ranging or CAD geometry, then apply Eq. (12-8) for both location and level.

<a name="sec-12-5"></a>

### 12.5 Learning DAMAS and NNLS from the PSF Equation

#### Why Direct Inversion $\mathbf P^{-1}\vec b$ Fails

Real grids contain hundreds or thousands of nodes $J$, whereas an $M$-mic CSM supplies at most $M^2$ real degrees of freedom. Thus $\mathbf P$ is rank-deficient and severely ill-conditioned. Unconstrained inversion amplifies statistical fluctuations and creates unphysical **negative source powers** that cancel one another to fit the dirty map. Because independent source powers satisfy $q_j\ge 0$, [Brooks and Humphreys (2004)](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf) introduced **DAMAS**. Starting from $\vec q^{(0)}=\vec 0$, each node subtracts sidelobe leakage from all other nodes, divides by $P_{ii}$, and clamps negative values to zero:

$$\begin{aligned}
t_i&=b_i-\sum_{j\ne i}P_{ij}\tilde q_j,\\
q_i&\leftarrow\max\left\{0,\frac{t_i}{P_{ii}}\right\}.
\end{aligned}\tag{12-12}$$

Here $\tilde q_j$ always uses the newest updated values in place (projected Gauss–Seidel iteration). To remove grid-ordering bias, the original paper defines **one complete DAMAS iteration as one forward sweep ($1\to J$) followed by one backward sweep ($J\to 1$)**.

Running three forward sweeps of Eq. (12-12) on our Eq. (12-11) benchmark ($P_{11}=P_{22}=1$, $P_{12}=P_{21}=1/4$, $\vec b=[17/16,\,1/2]^\top$) shows how rapidly sidelobes vanish:

| Forward Sweep | $q_1$ (True $1.00$) | $q_2$ (True $0.25$) |
|---|---:|---:|
| 1 | $17/16 = 1.0625$ | $15/64 = 0.2344$ |
| 2 | $257/256 = 1.0039$ | $255/1024 = 0.2490$ |
| 3 | $4097/4096 \approx 1.0002$ | $4095/16384 \approx 0.2499$ |

Three sweeps reach within $0.03\%$ of the truth. Why does DAMAS slow down on dense grids? Define the error $e_i^{(t)} = q_i^{(t)} - q_i^\star$. Inside the positive orthant without clipping, error at node 2 passes to node 1 via $P_{12}/P_{11}$ and bounces back via $P_{21}/P_{22}$, obeying $e_2^{(t+1)} = \rho_{\mathrm{GS}}\,e_2^{(t)}$. The contraction factor equals the squared normalized column correlation $\rho_{12}=|\vec a_1^H\vec a_2|^2/(\|\vec a_1\|_2^2\|\vec a_2\|_2^2)$:

$$\rho_{\mathrm{GS}} = \frac{P_{12}P_{21}}{P_{11}P_{22}} = \rho_{12}^2.$$

In our benchmark, $\rho_{12}=1/4$ shrinks error by $1/16$ per sweep. On a tightly spaced grid with $\rho_{12}=0.99$, each sweep shrinks error by only $0.9801$, requiring hundreds of iterations (see [E12-02](#e12-02)).

#### Scan-Domain NNLS and KKT Conditions `[★★ Advanced]`

When noise or off-grid sources prevent an exact non-negative solution to $\mathbf P\vec q=\vec b$, **scan-domain Non-Negative Least Squares (NNLS)** minimizes the squared scan residual directly:

$$\min_{\vec q\ge 0}\;\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2.\tag{12-13}$$

Let $\vec u = \mathbf P^\top(\mathbf P\vec q - \vec b)$ denote the gradient. Picture an upward-opening parabola hitting the wall $q_i\ge 0$: an interior optimum ($q_i>0$) has zero slope ($u_i=0$), while a boundary-clamped node ($q_i=0$) has non-negative slope into the feasible region ($u_i\ge 0$). Together these form the KKT optimality conditions (proved in [Math Toolbox Card M-15](../deep-dives_en/math-toolbox.md#card-m15)):

$$\begin{gathered}
\vec q\ge 0,\qquad \vec u\ge 0,\\
q_i u_i=0\quad\text{for every }i=1,\ldots,J.
\end{gathered}\tag{12-14}$$

Do not assume DAMAS fixed points equal scan-domain NNLS solutions. For $\vec b=[1,0]^\top$, DAMAS stops at $[1,0]^\top$ (scan residual $1/16$), whereas scan-domain NNLS lowers $q_1$ slightly to $[16/17,0]^\top$ (scan residual $1/17$). Section 12.7 reveals the exact convex objective that DAMAS minimizes. Figure 165 pairs DAMAS convergence with the negative sidelobes from diagonal removal analyzed next in §12.6.

![Figure 165: DAMAS non-negative deconvolution convergence and the physical origin of negative sidelobes under diagonal removal](../figures_en/fig165_damas_convergence_dr_lobes.png)

Figure 165 compares both mechanisms side by side:

- **Panel (a) DAMAS convergence**: The gray dashed **DAS dirty map** shows wide mainlobes and sidelobes. After **10 DAMAS iterations** (orange dash-dot), the main peaks narrow sharply. By **200 iterations** (green solid), sidelobes vanish and both peaks match the true blue-dot source powers.
- **Panel (b) Negative sidelobes from diagonal removal (derived in §12.6)**: The blue dashed full-CSM scan stays non-negative everywhere with a raised self-noise floor. Zeroing the CSM diagonal (red solid) destroys positive semidefiniteness, sharpening mainlobe contrast while letting sidelobe quadratic forms dip below zero (light-red shaded zones).

##### Fast Shift-Invariant Deconvolution: DAMAS2 and FFT-NNLS ($O(J\log J)$ Acceleration)

- **Physical intuition and compute bottleneck**: On a $64\times 64$ grid ($J=4096$), the dense matrix $\mathbf P\in\mathbb R^{J\times J}$ stores $1.68\times 10^7$ entries ($134\,\mathrm{MB}$ in FP64), costing $O(J^2)$ operations per DAMAS sweep and tens of seconds over 500 passes. When the scan plane lies far from the array ($z\gg D$) within a modest field of view, the PSF becomes approximately **shift-invariant**: $P(\vec p_i,\vec p_j)\approx \tilde P(\vec p_i-\vec p_j)$. Computing only one center reference kernel $\tilde{\mathbf P}$ turns $\mathbf P\vec q$ into a 2D linear convolution, evaluated via $(2N_y)\times(2N_x)$ zero-padded 2D-FFT in $O(J\log J)$ time.
- **Step-by-step update formulas**: **DAMAS2** (Dougherty 2005) iterates on the 2D power map $\mathbf Q^{(t)}\in\mathbb R_+^{N_y\times N_x}$ using damping sum $\alpha = \sum_{u,v}\tilde P(u,v)$ for spectral contraction stability:

$$\mathbf Q^{(t+1)}=\max\!\left(\mathbf 0,\;\mathbf Q^{(t)}+\frac{1}{\alpha}\Big(\mathbf B-\mathcal F_{2\mathrm D}^{-1}\big\{\mathcal F_{2\mathrm D}\{\tilde{\mathbf P}\}\odot\mathcal F_{2\mathrm D}\{\mathbf Q^{(t)}\}\big\}\Big)\right),\qquad \alpha=\sum_{u,v}\tilde P(u,v).$$

**FFT-NNLS** (Ehrenfried & Koop 2007) likewise uses 2D-FFTs to evaluate the exact scan-residual gradient $\nabla\mathcal J(\mathbf Q)=\tilde{\mathbf P}_{\mathrm{flip}}*(\tilde{\mathbf P}*\mathbf Q-\mathbf B)$ (with spatially reversed kernel $\tilde{\mathbf P}_{\mathrm{flip}}$), then applies projected conjugate gradients or exact line search to $\min_{\mathbf Q\ge 0}\|\tilde{\mathbf P}*\mathbf Q-\mathbf B\|_F^2$, running $3\text{--}10\times$ faster than DAMAS2.
- **Quick hand check and pure-NumPy routine**: Take a $3\times 3$ PSF with center $1.0$ and four neighbors $0.25$ ($\alpha=2.0$), plus dirty center value $1.0$. Starting from $\mathbf Q^{(0)}=\mathbf 0$, step 1 gives $Q^{(1)}=0 + (1.0-0)/2.0 = 0.50$; damping by $\alpha$ prevents overshoot oscillations across adjacent pixels:

```python
def damas2_fft(B_map, psf_center, n_iter=200):
    Ny, Nx = B_map.shape
    Py, Px = 2 * Ny, 2 * Nx
    psf_pad = np.zeros((Py, Px), dtype=np.float64)
    psf_pad[:Ny, :Nx] = psf_center
    psf_pad = np.roll(np.roll(psf_pad, -(Ny // 2), axis=0), -(Nx // 2), axis=1)
    H_psf = np.fft.rfft2(psf_pad)
    alpha = max(float(np.sum(psf_center)), 1e-12)
    Q = np.zeros((Ny, Nx), dtype=np.float64)
    for _ in range(n_iter):
        Q_pad = np.zeros((Py, Px), dtype=np.float64)
        Q_pad[:Ny, :Nx] = Q
        conv = np.fft.irfft2(H_psf * np.fft.rfft2(Q_pad), s=(Py, Px))[:Ny, :Nx]
        Q = np.maximum(0.0, Q + (B_map - conv) / alpha)
    return Q
```

- **Failure boundary**: Once off-axis angles exceed $25^\circ\text{--}30^\circ$ or standoff falls to $z/D < 1.5$, the true PSF broadens and tilts toward map edges. Shift invariance breaks down, biasing peripheral positions and levels; switch back to full DAMAS, tiled PSFs, or CLEAN-SC.

<a name="sec-12-6"></a>

### 12.6 Diagonal Removal: Stripping Self-Noise and Compensating Lost Target Energy

#### Why Diagonal Removal Clears Wind-Tunnel Self-Noise

High-speed wind-tunnel airflow over microphone grilles generates intense local turbulent self-noise. Whenever sensor spacing exceeds the turbulent correlation length, self-noise is uncorrelated across channels. Its covariance $\mathbf R_{vv}=\operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ lands purely on the CSM main diagonal, leaving off-diagonal cross-spectra clean. Field imaging therefore applies **diagonal removal (DR)** by zeroing the CSM diagonal:

$$\begin{gathered}
\mathbf D_R=\operatorname{diag}(R_{11},\ldots,R_{MM}),\\
\mathbf R_{\mathrm{trim}}=\mathbf R-\mathbf D_R.
\end{gathered}\tag{12-15}$$

**Worked Example (30-Second $3\times 3$ CSM Diagonal Removal).** Consider $M=3$ equal-amplitude mics aimed at a broadside unit source $\vec a=[1,1,1]^\top$ ($q=1$) with strong independent self-noise $\sigma_v^2=2$ per channel.

1. **Full CSM (all 9 entries)**: $\mathbf R = \vec a\vec a^H + 2\mathbf I_3 = \begin{pmatrix}3&1&1\\1&3&1\\1&1&3\end{pmatrix}$. Scanning with equal weights $\vec w=[1/3,\,1/3,\,1/3]^\top$ sums all 9 entries and divides by 9:
   $$b_{\mathrm{full}} = \frac{3\times 3 + 6\times 1}{9} = \frac{15}{9} = 1.67.$$
   Self-noise inflates the reading by $+0.67$ ($+67\%$).
2. **Zeroing the diagonal (6 of 9 entries remain)**: Clearing the 3 diagonal entries gives $\mathbf R_{\mathrm{trim}} = \begin{pmatrix}0&1&1\\1&0&1\\1&1&0\end{pmatrix}$. Self-noise vanishes completely, yet the target's own 3 diagonal auto-powers also disappear, shrinking the raw scan to $b_{\mathrm{DR,raw}} = 6/9 = 2/3$.
3. **Exact rescaling**: Since 6 of 9 equal entries survive, multiplying by $\gamma = 9/6 = 3/2 = M/(M-1)$ restores $b_{\mathrm{DR}} = \frac{3}{2}\times\frac{2}{3} = 1.00 = q$ exactly.

#### Why Negative Scan Values Appear and Exact Unequal-Amplitude Compensation

Removing positive diagonal energy makes $\operatorname{tr}(\mathbf R_{\mathrm{trim}})=0$, so $\mathbf R_{\mathrm{trim}}$ always has negative eigenvalues and loses positive semidefiniteness. Check $\mathbf R_{\mathrm{trim}}=\begin{pmatrix}0&1/2\\1/2&0\end{pmatrix}$ with anti-phase weights $\vec w=[1/2,-1/2]^\top$: the scan evaluates to $b = \vec w^H\mathbf R_{\mathrm{trim}}\vec w = -1/4 < 0$. Negative readings indicate out-of-phase cross-correlation rather than "negative sound energy." Clip them only when plotting a dB color scale, and keep the signed raw values when feeding DR deconvolution.

The PSF must also strip the channel auto-power terms: $P_{\mathrm{DR,raw},ij} = |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$, which goes negative whenever cross-node coupling falls below the subtracted diagonal term. Enforcing unit on-source response $P_{\mathrm{DR},ii} = \gamma_i P_{\mathrm{DR,raw},ii} = 1$ yields the exact node-dependent compensation factor for near-field arrays with unequal channel amplitudes:

$$\gamma_i=
\frac{(\vec a_i^H\vec a_i)^2}
{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}.
\tag{12-16}$$

In the equal-amplitude far field, Eq. (12-16) reduces to $M/(M-1)$. Under unequal near-field amplitudes—such as $\vec a=[1,2]^\top$ (see [E12-06](#e12-06) and Fig. 64(b))—the diagonal carries $(1^4+2^4)/(1^2+2^2)^2 = 17/25 = 68\%$ of total power. Uncompensated DR drops the scan to $0.32$, and the naive far-field factor $2$ reaches only $0.64$ ($-36\%$ bias). Applying the exact factor $\gamma = 25/(25-17) = 25/8$ restores $1.00$ exactly. Paired with §12.3 one-sided Parseval scaling, Eq. (12-16) keeps reference-point monopole levels unbiased. Remember that DR cannot cancel spatially correlated background noise (such as large-scale turbulence or reverberation), and DR scan maps must always pair with the DR PSF (or consistent diagonal-removed CMF in §12.7 and DR CLEAN-SC in §12.8).

<a name="sec-12-7"></a>

### 12.7 Retaining the Full CSM: Direct Covariance Matrix Fitting (CMF)

#### Matrix Dictionaries and the $\sqrt{2}$ Real-Vectorization Rule

Conventional scanning compresses an $M\times M$ complex CSM into $J$ real scalars. **Covariance Matrix Fitting (CMF)** bypasses scanning and fits every entry of $\hat{\mathbf R}$ directly using rank-one templates $\mathbf T_j = \vec a_j\vec a_j^H$. Writing column-major vectorization as $\operatorname{vec}(\cdot)$ and the column-wise Khatri–Rao product as $\diamond$ (see [Math Toolbox Card M-07](../deep-dives_en/math-toolbox.md#card-m07)), matrix-domain NNLS reads:

$$\begin{aligned}
\vec c&=\operatorname{vec}(\hat{\mathbf R}),\\
\vec h_j&=\operatorname{vec}(\vec a_j\vec a_j^H)=\vec a_j^*\otimes\vec a_j,\\
\mathbf H&=[\vec h_1,\ldots,\vec h_J]=\mathbf A^*\diamond\mathbf A,\\
\min_{\vec q\ge 0}\;&\|\mathbf H\vec q-\vec c\|_2^2.
\end{aligned}\tag{12-17}$$

In plain terms, `vec` stacks a matrix column by column into one tall vector; $\vec a_j^*\otimes\vec a_j$ is the vectorized template $\vec a_j\vec a_j^H$; $\mathbf H$ places all $J$ template columns side by side; and $\|\mathbf H\vec q-\vec c\|_2^2$ equals the squared Frobenius norm $\|\mathbf E\|_F^2$ of the residual matrix $\mathbf E=\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}$.

To pass this problem to a real-valued NNLS solver, exploit Hermitian symmetry ($|E_{nm}|^2=|E_{mn}|^2$) to combine conjugate pairs:

$$\begin{aligned}
\|\mathbf E\|_F^2&=\sum_{m=1}^{M}E_{mm}^2
+2\sum_{1\le m<n\le M}(\operatorname{Re} E_{mn})^2\\
&\quad+2\sum_{1\le m<n\le M}(\operatorname{Im} E_{mn})^2.
\end{aligned}\tag{12-18}$$

The real data vector therefore stacks the $M$ real diagonals together with the $\frac{M(M-1)}{2}$ upper-triangle real parts and imaginary parts, **each multiplied by $\sqrt{2}$** ($M^2$ real entries total). Omitting $\sqrt{2}$ halves the weight of cross-channel phase entries, and generic regression tools must disable any constant intercept column (see [E12-10](#e12-10) and Fig. 64(c)).

#### Equivalence Between DAMAS Fixed Points and Full-CSM CMF `[★★★ Specialized]`

[Chardon et al. (2021)](https://gilleschardon.fr/papers/damascmf.pdf) proved that under the **full CSM** and **Eq. (12-8) matched weights**, each unrelaxed DAMAS update performs exact single-coordinate descent on the full-CSM objective $F(\vec q)=\|\mathbf E_q\|_F^2$. Define the template Gram matrix $G_{ij}=\operatorname{tr}(\mathbf T_i^H\mathbf T_j)=|\vec a_i^H\vec a_j|^2$, linear term $\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i$, and positive diagonal scaling $\Lambda_{a,ii}=(\vec a_i^H\vec a_i)^2>0$. Cyclic invariance of the trace gives:

$$\begin{aligned}
G_{ij}&=|\vec a_i^H\vec a_j|^2,\qquad
\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i,\\
\Lambda_{a,ii}&=(\vec a_i^H\vec a_i)^2>0,\\
\mathbf G&=\boldsymbol\Lambda_a\mathbf P,\qquad
\vec\beta=\boldsymbol\Lambda_a\vec b.
\end{aligned}\tag{12-19}$$

The full-CSM residual expands as a convex quadratic function:

$$\begin{aligned}
F(\vec q)&=\|\mathbf E_q\|_F^2\\
&=\vec q^\top\mathbf G\vec q-2\vec\beta^\top\vec q
+\|\hat{\mathbf R}\|_F^2.
\end{aligned}\tag{12-20}$$

Minimizing $F(\vec q)$ along coordinate $i$ cancels the positive factor $\Lambda_{a,ii}$ from numerator and denominator:

$$\begin{aligned}
q_i&\leftarrow\max(0,r_i^G/G_{ii})
=\max\bigl(0,(\Lambda_{a,ii}r_i^P)/(\Lambda_{a,ii}P_{ii})\bigr)\\
&=\max(0,r_i^P/P_{ii}).
\end{aligned}\tag{12-21}$$

This update matches DAMAS Eq. (12-12) term for term. By contrast, scan-domain NNLS has Hessian $\mathbf P^\top\mathbf P\ne\mathbf G$, so the two objectives differ whenever $\vec b$ is not exactly realizable. Reuse Eq. (12-10) with off-grid observation $\mathbf R=\vec v\vec v^H$ where $\vec v=\sqrt{4/3}[1,e^{\mathrm{j}\pi/3}]^\top$:

$$\begin{gathered}
\mathbf G=\begin{pmatrix}4&1\\1&4\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\0\end{pmatrix},\\
\vec\beta=\boldsymbol\Lambda_a\vec b=[4,\;0]^\top,\qquad
\|\mathbf R\|_F^2=\frac{64}{9}.
\end{gathered}\tag{12-22}$$

Both convex objectives write explicitly on the non-negative orthant as:

$$\begin{aligned}
F(q_1,q_2)&=4q_1^2+2q_1q_2+4q_2^2-8q_1+\frac{64}{9},\\
S(q_1,q_2)&=\left(q_1+\frac{q_2}{4}-1\right)^2+\left(\frac{q_1}{4}+q_2\right)^2.
\end{aligned}\tag{12-23}$$

Along the boundary $q_2=0$, $F$ achieves its minimum $28/9\approx 3.111$ at $[1,0]^\top$ (the DAMAS fixed point), whereas $S$ reaches $1/17\approx 0.0588$ at $[16/17,0]^\top$ (see [E12-15](#e12-15) for the consistent DR branch). Figure 75 plots both families of rotated ellipses and their distinct tangency points along $q_2=0$.

![Figure 75: Non-negative contours and distinct minimizers of full-CSM CMF versus scan-domain NNLS](../figures_en/fig75_imaging_objectives.png)

In practice, [Yardibi et al. (2008)](https://doi.org/10.1121/1.2896754) extend CMF with unit-norm columns $\tilde{\mathbf A}$, an unknown white-noise variance $\sigma^2\mathbf I$, and an $\ell_1$ total-power budget $\Lambda$ to curb spurious peaks when $J\gg M^2$ (identifiability limits appear in [E12-14](#e12-14)):

$$\begin{aligned}
\mathbf M_d
&=\tilde{\mathbf A}\operatorname{diag}(\vec d)\tilde{\mathbf A}^H
+\sigma^2\mathbf I,\\
\min_{\vec d,\sigma^2}\;&\|\hat{\mathbf R}-\mathbf M_d\|_F^2,\\
\text{s.t.}\;&d_j\ge 0,\;\sigma^2\ge 0,\;\sum_{j=1}^J d_j\le\Lambda.
\end{aligned}\tag{12-24}$$

<a name="sec-12-8"></a>

### 12.8 How CLEAN-SC Strips Spatially Coherent Components

#### "Peeling the Onion" and Four-Line Full-CSM Stripping

DAMAS and scan-domain NNLS rely heavily on the theoretical free-field PSF $\mathbf P$. Even mild refraction or gain-phase mismatch shifts measured sidelobes away from $\mathbf P$, causing leftover ripples to appear as fake sources. **CLEAN-SC** ([Sijtsma 2007](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)) adopts a clever **"peeling the onion"** strategy (visualized in §12.11, Fig. 217(b)). Rather than guessing sidelobes from theoretical $\mathbf P$, it extracts the **actual spatially coherent channel vector $\vec h$** aligned with the brightest peak $p$ straight from the residual CSM $\mathbf D$ (initialized at $\mathbf D^{(0)}=\hat{\mathbf R}$), removing the dominant source along with its entire measured sidelobe pattern.

One full-CSM CLEAN-SC iteration takes four equations (with loop gain $0<\phi\le 1$, typically $0.5\text{--}0.6$, adding $\phi B$ to the clean map at node $p$):

$$\begin{aligned}
B&=\vec w_p^H\mathbf D\vec w_p,\\
\vec h&=\frac{\mathbf D\vec w_p}{B},\\
\mathbf G_{\mathrm{sc}}&=B\vec h\vec h^H,\\
\mathbf D_{\mathrm{next}}&=\mathbf D-\phi\mathbf G_{\mathrm{sc}}.
\end{aligned}\tag{12-25}$$

Why does $\vec h=\mathbf D\vec w_p/B$ recover the dominant source's true channel vector? Because $\mathbf D\vec w_p = \mathbb{E}[\vec x y_p^*]$ is the cross-correlation between all array mics and the beamformed peak output $y_p=\vec w_p^H\vec x$. When other directions are attenuated, $\mathbf D\vec w_p\approx q_p\vec g_p$ and $B\approx q_p$, so their ratio captures the true perturbed propagation vector $\vec g_p$.

**Complete Pure-NumPy Core Routine (CSM → Optional DR → DAS Dirty Map → Full / DR CLEAN-SC).** The routine below implements both closed-form full-CSM peeling and the damped inner fixed-point loop for diagonal-removed CLEAN-SC with Frobenius residual stopping (defaulting to Eq. (12-10)):

```python
import numpy as np

def imaging_core(X, A, n_iter=10, phi=0.8, use_dr=False):
    # X: (M, L) single-bin STFT snapshots; A: (M, J) steering dictionary
    R = (X @ X.conj().T) / X.shape[1]                          # 1. Welch CSM
    a2 = np.abs(A) ** 2
    norm2 = np.sum(a2, axis=0)
    W = A / norm2[None, :]                                     # 2. Unit-gain weights w_i = a_i / ||a_i||^2
    if use_dr:                                                 # 3. DR + exact Eq. (12-16) scaling
        D = R - np.diag(np.diag(R))
        gamma = (norm2 ** 2) / np.maximum(norm2 ** 2 - np.sum(a2 ** 2, axis=0), 1e-18)
    else:
        D = R.copy()
        gamma = np.ones(A.shape[1], dtype=np.float64)
    dirty = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W)) * gamma
    clean = np.zeros(A.shape[1], dtype=np.float64)
    prev_fro = float(np.linalg.norm(D, "fro"))
    for _ in range(n_iter):                                    # 4. CLEAN-SC iterative coherent peeling
        b = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W)) * gamma
        p = int(np.argmax(b)); B = float(b[p])
        if B <= 1e-12:
            break
        w_p = W[:, p]
        if not use_dr:
            h = (D @ w_p) / B                                  # Full-CSM closed form, Eq. (12-25)
            strip = phi * B * np.outer(h, h.conj())
        else:
            w_dr = np.sqrt(gamma[p]) * w_p
            Dw = (D @ w_dr) / B
            h = A[:, p] / np.sqrt(norm2[p])
            for _inner in range(30):                           # DR inner fixed-point loop, Eq. (12-27)
                h_d = np.abs(h) ** 2
                den = np.sqrt(max(1.0 + float(np.real(np.sum((np.abs(w_dr) ** 2) * h_d))), 1e-18))
                h_new = (Dw + h_d * w_dr) / den
                if np.linalg.norm(h_new - h) < 1e-6 * max(np.linalg.norm(h), 1e-12):
                    h = h_new; break
                h = 0.5 * h + 0.5 * h_new
            strip = phi * B * (np.outer(h, h.conj()) - np.diag(np.abs(h) ** 2))
        D_next = D - strip
        cur_fro = float(np.linalg.norm(D_next, "fro"))
        if cur_fro >= prev_fro:
            break
        D, prev_fro = D_next, cur_fro
        clean[p] += phi * B
    return dirty, clean
```

On the Eq. (12-10) incoherent two-source benchmark, $\mathbf R=\begin{pmatrix}5/4 & 7/8+\mathrm{j}\sqrt{3}/8\\ 7/8-\mathrm{j}\sqrt{3}/8 & 5/4\end{pmatrix}$. Pass 1 picks node 1 with $B=17/16$ and extracts $\vec h=[1+\mathrm{j}\sqrt{3}/17,\; 1-\mathrm{j}\sqrt{3}/17]^\top$. Stripping with $\phi=1$ leaves $\mathbf D_{\mathrm{next}}=\frac{3}{17}\begin{pmatrix}1&-1\\-1&1\end{pmatrix}$ with eigenvalues $0$ and $6/17\ge 0$. The small imaginary part $\pm\mathrm{j}\sqrt{3}/17$ reflects the $1/16$ power leaking from source 2 into beam 1 (see [E12-09](#e12-09) for Pass 2).

#### Positive Semidefiniteness and the Diagonal-Removed CLEAN-SC Branch `[★★ Advanced]`

Whenever $\mathbf D\succeq 0$, defining the unit vector $\vec u=\mathbf D^{1/2}\vec w_p/\sqrt{B}$ turns full-CSM stripping into an orthogonal projection that keeps every residual positive semidefinite:

$$\begin{aligned}
\mathbf G_{\mathrm{sc}}&=\mathbf D^{1/2}\vec u\vec u^H\mathbf D^{1/2},\\
\mathbf D-\mathbf G_{\mathrm{sc}}
&=\mathbf D^{1/2}(\mathbf I-\vec u\vec u^H)\mathbf D^{1/2}\succeq 0.
\end{aligned}\tag{12-26}$$

If diagonal removal is applied first, **do not feed $\mathbf D_{\mathrm{trim}}$ straight into Eq. (12-25)**. Zeroing the diagonal removes the dominant source's auto-power entries, so the hollow coherent matrix to subtract is $\mathbf G_{\mathrm{sc,DR}}=B(\vec h\vec h^H-\mathbf D_{\vec h})$ with $\mathbf D_{\vec h}=\operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$. Let $\vec w_{\mathrm{DR},p}=\sqrt{\gamma_p}\,\vec w_p$ absorb the Eq. (12-16) scaling factor, and match column responses:

$$B(\vec h\vec h^H - \mathbf D_{\vec h})\vec w_{\mathrm{DR},p} = \mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}.$$

Define scalar $\mu_p = \vec h^H\vec w_{\mathrm{DR},p}$ and rearrange to $\mu_p\vec h = \mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B + \mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$. Left-multiplying by $\vec w_{\mathrm{DR},p}^H$ and using $\vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p} = B$ gives $|\mu_p|^2 = 1 + \vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$. Taking the positive real root fixes phase and yields Sijtsma's inner fixed-point update:

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

In practice $5\text{--}20$ damped inner iterations reach convergence. Because $\mathbf D_{\mathrm{trim}}$ is indefinite, DR CLEAN-SC loses the Eq. (12-26) PSD guarantee; monitor the residual Frobenius norm and stop as soon as $B\le 0$ or residual energy rises.

##### Sub-Rayleigh Relocation: HR-CLEAN-SC Beyond the Diffraction Limit

- **Physical bottleneck**: When two incoherent sources sit closer than the Rayleigh width ($\Delta x < 1.22\lambda z/D$), their dirty mainlobes merge into one broad peak centered between them. Standard CLEAN-SC anchors stripping at the midpoint and blends both emitters.
- **Off-center mainlobe search**: **HR-CLEAN-SC** ([Sijtsma & Snellen 2016](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf); [Luesutthiviboon et al. 2019](https://doi.org/10.1177/1475472X19852938)) replaces the blind peak $p$ by scanning a mainlobe candidate set $\mathcal M_k=\{j : b_j^{(k)}\ge \beta_{\mathrm{hr}} b_p^{(k)}\}$ (typically $-3\,\mathrm{dB}$, $\beta_{\mathrm{hr}}=0.5$). For each trial node $j\in\mathcal M_k$, it builds the corresponding coherent stripping component $\hat p_j\vec h_j\vec h_j^H$ (off-diagonal part under DR) and selects the relocated node minimizing residual Frobenius norm:

$$j^* = \arg\min_{j\in\mathcal M_k}\;\left\|\mathbf D^{(k-1)} - \hat p_j\big[\vec h_j\vec h_j^H\big]_{\mathrm{eff}}\right\|_F^2.$$

On two sources spaced at $0.6\times$ the Rayleigh width (such as MIRACLE 64-mic spiral scenes), Pass 1 locks onto one true off-center source and peels its real sidelobes, letting the second emitter appear cleanly in Pass 2.
- **Failure boundary**: HR-CLEAN-SC requires a low-sidelobe array and $\mathrm{SNR}\ge 10\,\mathrm{dB}$; noisy mainlobes misguide off-center selection, and fully coherent source pairs are still merged together.

##### Overview of the Four Deconvolution and High-Resolution Engines

```text
Measured CSM R_hat (One-Sided Parseval Scaling + Optional DR)
  |--► [DAMAS / CMF]      Theoretical PSF sweeps (equals unpenalized CMF)
  |--► [DAMAS2 / FFT]     Paraxial shift-invariant 2D-FFT, O(J log J)
  |--► [CLEAN-SC]         Measured CSM coherent peeling (DR fixed-point)
  |      `--► [HR-CLEAN]  Mainlobe -3 dB off-center search (< Rayleigh)
  `--► [FB / OBF]         Single EVD: R^{1/nu} sidelobe / eigenmode map
```

<a name="visual-comparison-damas-joint-inversion-versus-clean-sc-coherent-stripping"></a>

#### Visual Comparison: DAMAS Joint Inversion vs. CLEAN-SC Coherent Stripping

Figure 110 compares scan-domain NNLS against CLEAN-SC on a $12$-mic line array ($4\,\mathrm{kHz}$, $z=1.2\,\mathrm{m}$, strong $0\,\mathrm{dB}$ source and weak $-11\,\mathrm{dB}$ source). In conventional DAS (blue), the strong sidelobe drags the weak peak one node outward. Panel (a) shows scan-domain NNLS (red stems) recovering $0\,\mathrm{dB}$ and $-11\,\mathrm{dB}$ cleanly, while Panel (b) shows CLEAN-SC collapsing the sidelobes after Pass 1 so the weak source emerges clearly in the orange residual.

![Figure 110: Side-by-side comparison of scan-domain NNLS and CLEAN-SC coherent stripping on a two-source scene](../figures_en/fig110_damas_vs_cleansc.png)

<a name="sec-12-9"></a>

### 12.9 When Sharp Maps Mislead: Four Field Failure Modes

A crisp, spotless acoustic map never guarantees physical truth. Four failure modes dominate real deployments: **source coherence, global unidentifiability, off-grid splitting with axial depth blur, and dead channels or finite snapshots**.

1. **Coherent sources (zero scan residual, wrong powers)**: Keep the Eq. (12-10) geometry, but drive both nodes with fully coherent signals $\vec s=\alpha[1,1/2]^\top$ ($\mathbb{E}[|\alpha|^2]=1$). Marginal powers remain $[1,\,0.25]^\top$, yet cross-interference breaks Eq. (12-6) (with $\zeta=9+\mathrm{j}3\sqrt{3}$):

$$\begin{gathered}
\zeta=9+\mathrm{j}3\sqrt{3},\qquad
\mathbf R_{\mathrm{coh}}=\frac{1}{8}
\begin{pmatrix}
18 & \zeta\\
\zeta^* & 6
\end{pmatrix},\\
b_i=\vec w_i^H\mathbf R_{\mathrm{coh}}\vec w_i,\qquad
\vec b=\begin{pmatrix}21/16\\3/4\end{pmatrix}.
\end{gathered}\tag{12-28}$$

Solving incoherent $\mathbf P\vec q=\vec b$ returns positive powers $\vec q_{\mathrm{wrong}}=[1.20, 0.45]^\top$ with **exact zero scan residual**, inflating both sources. Auditing the full-CSM relative residual exposes a $0.387$ ($\approx 0.39$) mismatch right away (see [E12-04](#e12-04)). Similarly, strong specular wall reflections are coherent with the direct sound, so CLEAN-SC strips both together in one pass.

2. **Distinct steering columns can still be globally unidentifiable**: With two mics and four distinct unit-circle columns $\vec a_j=[1,z_j]^\top$ ($z_j\in\{1,\mathrm{j},-1,-\mathrm{j}\}$), lighting $\{1,-1\}$ or $\{\mathrm{j},-\mathrm{j}\}$ yields the exact same CSM $2\mathbf I_2$; even $\ell_1$ sparsity cannot tell them apart (see [E12-16](#e12-16)). An equal-amplitude $M$-mic far-field ULA spans at most $2M-1$ real CSM dimensions ($2M-2$ after DR), far below $M^2$. That is why industrial acoustic cameras favor irregular 2D spiral arrays.

3. **Off-grid splitting and 3D axial depth of field `[★★ Advanced]`**: A real source between grid nodes splits its power across neighbors, and strong sources outside the scan window pile up as fake hotspots along the map edges. For a filled circular aperture of diameter $D$, lateral shifts induce a linear phase ramp, whereas axial defocus induces only weak quadratic wavefront curvature (a Fresnel $\operatorname{sinc}^2$ profile). Lateral Rayleigh resolution and axial $-3\,\mathrm{dB}$ depth of field therefore scale differently:

$$\Delta x \approx 1.22\,\frac{\lambda z}{D},\qquad \Delta z \approx 7.1\,\lambda\left(\frac{z}{D}\right)^2.$$

Their ratio $\Delta z/\Delta x\approx 5.8(z/D)$ degrades linearly with distance. A single-radius circular ring has identical radial distances to every axial point and is completely degenerate in depth; add a center mic or multi-view arrays to resolve range.

4. **Dead channels and finite snapshots**: Exclude faulty microphones synchronously from the recordings, steering dictionary, weights, and CSM, then renormalize by the active sensor count. Zeroing a dead channel's waveform while keeping the original denominator $M$ biases every level downward.

![Figure 63: Acoustic imaging model checks covering sweep direction, source coherence, residuals, and full-CSM stripping](../figures_en/fig63_imaging_model_checks.png)

Figure 63 verifies each diagnostic above (matching [E12-02](#e12-02), [E12-04](#e12-04), and [E12-09](#e12-09)):

- **Panel (a) Forward vs. bidirectional DAMAS convergence**: Tracking max error on a log scale shows that bidirectional iterations (orange dashed, one forward plus one backward sweep) converge roughly **twice as fast** per iteration as forward sweeps (blue solid). For $J=2$, both shrink by $1/16$ per pass, and the extra initial $q_1$ update keeps bidirectional sweeps shifted downward; for $J\ge 3$, fair benchmarks align total coordinate updates.
- **Panel (b) Systematic bias under source coherence**: Sweeping real inter-source coherence $\gamma_{\mathrm{coh}}\in[-1,1]$ (distinct from the Eq. (12-16) DR factor $\gamma_i$) crosses the true $[1.00,\,0.25]$ only at $\gamma_{\mathrm{coh}}=0$, overestimating for $\gamma_{\mathrm{coh}}>0$ and underestimating for $\gamma_{\mathrm{coh}}<0$.
- **Panel (c) Full coherence ($\gamma_{\mathrm{coh}}=1$)**: Scan residual vanishes while estimates inflate to $[1.20,\,0.45]$, yet the $0.39$ full-CSM residual flags the failure immediately.
- **Panel (d) CLEAN-SC energy conservation**: For a single source of strength $2.00$ ($\phi=0.6$), residual scan power decays exponentially while accumulated clean power converges smoothly to $2.00$.

<a name="sec-12-10"></a>

### 12.10 Regional Integration, Band Summation, and Physical Units

After single-bin inversion, quantitative reporting must respect four unit rules (practiced in [E12-08](#e12-08) and [E12-13](#e12-13)):

1. **Sum point-source powers directly without multiplying by cell area**: Each $q_j$ represents a node's mean-square pressure ($\mathrm{Pa}^2$) at $\vec r_0$. Total incoherent power across zone $\mathcal G$ sums linearly (multiply by cell area $\Delta A_j$ only when reporting areal source density in $\mathrm{Pa}^2/\mathrm{m}^2$):

$$Q_{\mathcal G}=\sum_{j\in\mathcal G}q_j.\tag{12-29}$$

2. **Sum linearly first, convert to dB SPL last**: After calibrating to $\mathrm{Pa}$, Sound Pressure Level (SPL) is:

$$\begin{aligned}
L_p&=10\log_{10}\frac{Q}{p_{\mathrm{ref}}^2},\\
p_{\mathrm{ref}}&=20\,\mu\mathrm{Pa}.
\end{aligned}\tag{12-30}$$

Combining incoherent $1.00\,\mathrm{Pa}^2$ ($93.98\,\mathrm{dB\ SPL}$) and $0.25\,\mathrm{Pa}^2$ ($87.96\,\mathrm{dB\ SPL}$) gives $1.25\,\mathrm{Pa}^2$ ($94.95\,\mathrm{dB\ SPL}$). Never add or average dB values directly.

3. **Separate per-bin power from PSD during band integration**: Over band $\mathcal B$, sum bin powers $q_j[k]$ directly, or multiply PSDs $S_{q,j}[k]$ by bin width $\Delta f_k$ (apply A-weighting $|W(f_k)|^2$ linearly before summing):

$$\begin{aligned}
Q_{\mathcal G,\mathcal B}
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}q_j[k]\\
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}S_{q,j}[k]\Delta f_k.
\end{aligned}\tag{12-31}$$

4. **Converting $\mathrm{Pa}^2$ to sound power ($\mathrm{W}$) requires a free-field monopole model**: Only under ideal free-field omnidirectional radiation at distance $r$ and impedance $\rho c$ does the estimate hold:

$$W=4\pi r^2\frac{q}{\rho c}.\tag{12-32}$$

Reflections, occlusion, directivity, and mean flow break Eq. (12-32), so industrial reports default to reference-point mean-square pressure or calibrated SPL.

<a name="sec-12-11"></a>

### 12.11 Industrial Measurements, Nearfield Acoustic Holography (NAH), and Method Selection

#### Part A: Calibration, Wind-Tunnel Flow, Rotating Sources, and Optical Registration

##### Channel Calibration and Wind-Tunnel Convected Green's Function

1. **Channel gain–phase calibration $\mathbf K(f)$**: A complex calibration matrix $\mathbf K$ maps raw digital counts $\vec d$ to physical pressures $\vec x$. When $\mathbf K$ stays constant over the averaging window, apply it directly to the CSM (if polarity or gain range switches mid-recording, correct snapshots before averaging):

$$\begin{aligned}
\vec x&=\mathbf K\vec d,\\
\mathbf R_{xx}&=\mathbf K\mathbf R_{dd}\mathbf K^H.
\end{aligned}\tag{12-33}$$

![Figure 64: Channel gain calibration, diagonal-removal compensation, CSM vectorization, and regional aggregation checks](../figures_en/fig64_imaging_calibration.png)

Figure 64 clears four quantitative pitfalls (matching [E12-07](#e12-07), [E12-06](#e12-06), [E12-10](#e12-10), and [E12-08](#e12-08)):

- **Panel (a)**: Uncalibrated Mic-2 gain $g$ warps scan power as $((1+g)/2)^2$. Applying Eq. (12-33) holds it flat at $1.00$.
- **Panel (b)**: On unequal amplitudes $\vec a=[1,2]^\top$, raw DR drops to $0.32$ ($-68\%$), and far-field factor $2$ stops at $0.64$ ($-36\%$). Exact Eq. (12-16) scaling $25/8$ restores $1.00$.
- **Panel (c)**: Exact Frobenius fitting gives baseline $1.64$. Omitting $\sqrt{2}$ inflates $+19\%$ to $1.95$, and adding an unphysical intercept jumps $+52\%$ to $2.49$.
- **Panel (d)**: Linear-then-dB aggregation equals $+0.97\,\mathrm{dB}$. Summing the dirty map inflates to $+1.94\,\mathrm{dB}$, whereas averaging dB values collapses to $-3.01\,\mathrm{dB}$.

2. **Wind-tunnel convected Green's function and shear-layer refraction**: In uniform $+x$ airflow at Mach number $M_a<1$ ($\beta=\sqrt{1-M_a^2}$), a displacement $\Delta\vec r_{mj}=(\Delta x,\Delta y,\Delta z)^\top$ from source to mic $m$ experiences effective convected distance and travel time:

$$\begin{aligned}
r_{c,mj} &= \frac{1}{\beta^2}\!\left(
  -M_a\Delta x + \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}
\right), \\
\tau_{mj} &= \frac{r_{c,mj}}{c}.
\end{aligned}\tag{12-34}$$

At $M_a=0.2$, downwind distance shrinks to $L/1.2$ while upwind stretches to $L/0.8$ ($50\%$ longer transit). Ignoring convection shifts side-mirror noise $\approx 0.2\,\mathrm{m}$ downstream. Open-jet tunnels further apply **Amiet's (1978)** thin shear-layer refraction via Fermat's principle.

##### Rotating Source De-Dopplerization (ROSI) and Virtual Rotating Arrays (VRA)

- **Physical intuition and Doppler smearing**: Spinning fan or propeller blades continuously vary their propagation range $r_m(t)$ to stationary microphones, stretching and compressing acoustic waves into **Doppler shifts**. Static CSM averaging smears a single noisy blade tip into a blurred circular halo.
- **ROSI retarded-time resampling derivation**: [Sijtsma, Oerlemans, and Holthusen (2001)](https://doi.org/10.2514/6.2001-2167) track each candidate grid point $\vec p_s(t_e)$ in the co-rotating blade frame using tachometer shaft angles $\theta(t_e)$. In quiescent air, sound emitted at $t_e$ reaches mic $m$ at retarded receive time:

$$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.\tag{12-35}$$

Under weak uniform flow ($\vec M_0=\vec U/c$, $\|\vec M_0\|_2\ll 1$), define $\vec d_m(t_e)=\vec r_m-\vec p_s(t_e)$, effective convected range $R_m(t_e)=\sqrt{(\vec M_0\cdot\vec d_m)^2+(1-\|\vec M_0\|_2^2)\|\vec d_m\|_2^2}$, and radial Mach number $M_{r,m}(t_e)=\frac{\dot{\vec p}_s(t_e)\cdot\vec d_m(t_e)}{c\,\|\vec d_m(t_e)\|_2}$. Interpolating each measured waveform $p_m(t)$ at non-uniform times $t_r^{(m)}(t_e)$ (via cubic spline or windowed sinc) warps the time axis to cancel Doppler shift. Applying spherical-spreading and moving-monopole amplitude compensation yields the time-domain diagonal-removed ROSI power:

$$\hat s_m(\vec p_s, t_e) = 4\pi R_m(t_e)\bigl(1 - M_{r,m}(t_e)\bigr)^2\, p_m\!\bigl(t_r^{(m)}(t_e)\bigr),$$

$$b_{\mathrm{ROSI}}(\vec p_s) = \frac{1}{T}\int_0^T\!\left[\left|\frac{1}{M}\sum_{m=1}^{M} w_m\hat s_m(\vec p_s,t_e)\right|^2 - \frac{1}{M^2}\sum_{m=1}^{M}|w_m\hat s_m(\vec p_s,t_e)|^2\right]\mathrm dt_e.$$

- **Virtual Rotating Array (VRA) complement**: ROSI resamples every grid node separately and cannot feed frequency-domain DAMAS or CLEAN-SC directly. With an azimuthally symmetric ring array, [Herold and Sarradj (2015)](https://doi.org/10.3397/1/376348) interpolate measured ring channels around the circle by angle $\theta(t_n)$ at each sample $t_n$:

$$\tilde p_m(t_n) = \sum_{l=1}^{M} K_{\mathrm{circ}}\!\bigl(\phi_m + \theta(t_n) - \phi_l\bigr)\,p_l(t_n).$$

Blades become stationary in the virtual rotating frame, producing a standard CSM ready for CLEAN-SC or HR-CLEAN-SC (matching the [FAN-01 Axial Fan Benchmark](https://doi.org/10.5281/zenodo.15113105) and [Array Benchmark `b11`](https://doi.org/10.14279/depositonce-8460)).
- **Worked check and ROSI pure-NumPy kernel**: Consider an axial fan spinning at $1800\,\mathrm{rpm}$ ($\Omega=60\pi\,\mathrm{rad/s}$) with blade-tip radius $0.35\,\mathrm{m}$. Tip speed is $v_t=\Omega R\approx 66.0\,\mathrm{m/s}$, giving peak radial Mach number $M_r\approx 0.192$. Approaching and receding Doppler frequency ratios $1/(1\mp M_r)$ swing by $+23.8\%$ and $-16.1\%$, while amplitude weights $(1\mp M_r)^{-2}$ differ by $2.18\times$; without resampling, narrowband imaging blurs across frequencies:

```python
def rosi_grid_power(p_mics, fs, r_mics, p_rot_fn, t_e, c=343.0):
    # p_mics: (M, N_t) static array; p_rot_fn(t_e): (N_e, 3) rotating track
    M, N_t = p_mics.shape
    t_grid = np.arange(N_t) / fs
    p_s = p_rot_fn(t_e)                                        # (N_e, 3)
    v_s = np.gradient(p_s, t_e, axis=0)                        # Instantaneous velocity
    s_rec = np.zeros((M, len(t_e)), dtype=np.float64)
    for m in range(M):
        d_vec = r_mics[m][None, :] - p_s                       # (N_e, 3)
        dist = np.linalg.norm(d_vec, axis=1)
        m_r = np.sum(v_s * d_vec, axis=1) / np.maximum(c * dist, 1e-12)
        t_r = t_e + dist / c
        p_interp = np.interp(t_r, t_grid, p_mics[m], left=0.0, right=0.0)
        s_rec[m] = 4.0 * np.pi * dist * ((1.0 - m_r) ** 2) * p_interp
    sum_sq = np.mean(s_rec, axis=0) ** 2
    diag_sq = np.mean(s_rec ** 2, axis=0) / M
    return float(np.mean(sum_sq - diag_sq))
```

- **Failure boundary**: As radial Mach number approaches unity ($M_{r,m}\to 1$), the Doppler factor becomes singular. Tachometer jitter breaks rotating-frame phase lock, and VRA suffers circumferential spatial aliasing if too few ring microphones sample high-order spinning modes.

![Figure 254: Four acoustic imaging deconvolution engines and the ROSI rotating-source de-Dopplerization pipeline](../figures_en/fig254_imaging_deconv_and_rosi_flow.png)

Figure 254 contrasts the static frequency-domain deconvolution and functional beamforming track against the time-domain ROSI resampling track for rotating machinery. Separating stationary CSM inversion from co-rotating retarded-time reconstruction prevents high-speed blade tips from smearing into circular halos.

##### Vogel Golden-Angle Spirals and Optical Parallax

At $40\,\mathrm{kHz}$ ultrasound, air wavelength shrinks to $\lambda=8.58\,\mathrm{mm}$. A regular $8\times 8$ grid spanning $20\,\mathrm{cm}$ has spacing $d\approx 28\,\mathrm{mm}>3\lambda$, filling the map with full-height grating lobes. Industrial cameras break co-array periodicity with **Underbrink multi-arm log spirals** (equal-area ring radii $r_n=\sqrt{r_0^2+\frac{2n-1}{2N_m}(r_{\max}^2-r_0^2)}$ and angles $\theta_{a,n}=\frac{2\pi(a-1)}{N_a}+\frac{\ln(r_n/r_0)}{\tan\nu}$) or **Vogel golden-angle sunflower spirals** (used in Acoular and MIRACLE):

$$r_m = R_{\max}\left(\frac{m}{M}\right)^{H/2},\qquad \theta_m = \pi m(3 - \sqrt{5}) \approx m\cdot 137.508^\circ,\qquad m=1,\ldots,M.$$

Here $H=1$ yields uniform areal density, $H>1$ clusters inner sensors to curb high-frequency sidelobes, and $H<1$ shifts elements outward to narrow low-frequency mainlobes. On a 64-mic $R_{\max}=0.25\,\mathrm{m}$ array (matching `toy13` above), replacing the golden angle with 4 periodic spokes drops PSLR by more than $4\,\mathrm{dB}$. Lateral Rayleigh resolution for a filled disk and pinhole-camera homogeneous projection follow:

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D},\tag{12-36}$$

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j.\tag{12-37}$$

If the optical lens sits offset from the array center by baseline $b_{\mathrm{cam}}$ and scan depth $\hat z$ is misset, the overlay shifts by parallax $\Delta x_{\mathrm{par}} = b_{\mathrm{cam}}|1 - z/\hat z|$. Field units therefore favor coaxial center lenses paired with laser rangefinders. Figure 166 summarizes spiral layout, shear-layer refraction, parallax, and Functional Beamforming.

![Figure 166: Industrial acoustic imaging physics covering golden-angle spirals, shear-layer refraction, optical parallax, and Functional Beamforming](../figures_en/fig166_spiral_shear_parallax_funcbf.png)

##### 40 kHz Ultrasonic Leak Detection and Hilbert-SSB Heterodyne Listening

- **Physical intuition and the DSB folding trap**: Compressed-air micro-leaks peak across $35\text{--}45\,\mathrm{kHz}$, and high-voltage partial discharges emit $30\text{--}80\,\mathrm{kHz}$ bursts modulated at $100/120\,\mathrm{Hz}$. In this band, add atmospheric absorption $10^{-\alpha_{\mathrm{air}}(f)r_{mj}/20}$ ($1\text{--}3\,\mathrm{dB/m}$ over $40\text{--}100\,\mathrm{kHz}$) into Eq. (12-2). After beamforming the hotspot into a single high-rate stream $y_{\mathrm{bf}}[n]$ ($f_s\ge 192\,\mathrm{kHz}$) and bandpassing $[f_L,f_H]$ to $y_{\mathrm{bp}}[n]$, multiplying by a real cosine $2\cos(2\pi f_{\mathrm{lo}}t)$ (**DSB mixing**) splits the spectrum into two shifted copies:

$$Y_{\mathrm{dsb}}(f) = Y_{\mathrm{bp}}(f - f_{\mathrm{lo}}) + Y_{\mathrm{bp}}(f + f_{\mathrm{lo}}).$$

Placing $f_{\mathrm{lo}}=40\,\mathrm{kHz}$ inside the passband folds upper sideband $+42\,\mathrm{kHz}$ directly onto conjugate lower sideband $Y_{\mathrm{bp}}^*(+38\,\mathrm{kHz})$ at audible $2\,\mathrm{kHz}$, scrambling leak hiss texture and partial-discharge rhythm.
- **Hilbert-SSB analytic signal derivation**: Construct the **analytic signal** $z(t)$ via Hilbert transform $\mathcal H\{\cdot\}$ to strip all negative frequencies, choose $f_{\mathrm{lo}} < f_L$, mix by $e^{-\mathrm j 2\pi f_{\mathrm{lo}}t}$, and take the real part:

$$z(t) = y_{\mathrm{bp}}(t) + \mathrm{j}\mathcal H\{y_{\mathrm{bp}}(t)\},\qquad y_{\mathrm{ssb}}(t) = \operatorname{Re}\!\left\{z(t)\,e^{-\mathrm{j}2\pi f_{\mathrm{lo}}t}\right\}.$$

Because $Z(f)=0$ for $f<0$, the passband $[f_L,f_H]$ shifts cleanly without mirror folding onto $[f_L-f_{\mathrm{lo}},\,f_H-f_{\mathrm{lo}}]$.
- **Industrial 40 kHz check and G13 callback**: Take a narrowband air-leak stream over $[38.5,\,42.5]\,\mathrm{kHz}$ centered at $40.0\,\mathrm{kHz}$ and set $f_{\mathrm{lo}}=38.0\,\mathrm{kHz}$. The $40.0\,\mathrm{kHz}$ center maps cleanly to **$2.0\,\mathrm{kHz}$** inside $[0.5,\,4.5]\,\mathrm{kHz}$, ready for $5\,\mathrm{kHz}$ low-pass decimation to $24\,\mathrm{kHz}$ headphones (matching [Wang et al. 2025](https://doi.org/10.3390/s25103190), detecting $24\,\mathrm{mL/min}$ leaks at $1\,\mathrm{m}$ with $0.68\,\mathrm{cm}$ error). The same mechanism powers clip **G13-3** at the top of this chapter, shifting focused Pyramic cues from $3.2\text{--}7.2\,\mathrm{kHz}$ down by $2.8\,\mathrm{kHz}$ to $0.4\text{--}4.4\,\mathrm{kHz}$.
- **Block pure-NumPy kernel and industrial camera pipeline**:

```python
def ultrasonic_hilbert_ssb(y_bf, fs=192000.0, f_low=38500.0, f_high=42500.0,
                           f_lo=38000.0, fs_out=24000.0):
    N = len(y_bf)
    Y = np.fft.fft(y_bf)
    freqs = np.fft.fftfreq(N, d=1.0 / fs)
    Z = np.zeros_like(Y)
    mask = (freqs >= f_low) & (freqs <= f_high)
    Z[mask] = 2.0 * Y[mask]                                    # Positive-only passband = bandpass + Hilbert
    z_t = np.fft.ifft(Z)
    t = np.arange(N, dtype=np.float64) / fs
    y_ssb = np.real(z_t * np.exp(-1j * 2.0 * np.pi * f_lo * t))
    return y_ssb[::int(round(fs / fs_out))]                    # Streaming uses overlap-save + anti-alias LPF
```

```text
64-128 Mic Spiral Array (Vogel/Underbrink, Star PDM Clock Skew < 5 ns)
  |
  v  [SoC-FPGA PL: Parallel CIC/FIR fs=192-250 kHz + STFT + CSM]
  |--► [Heatmap Path]  DR -> CLEAN-SC / FB -> Camera Overlay (25-60 fps)
  `--► [Audio Path]    Hotspot Focus y_bf -> Bandpass [38.5, 42.5] kHz
         --> Analytic Signal z(t) -> Mix exp(-j2*pi*f_lo*t) (No Alias)
         --> Real Part + LPF Decimate to 24/48 kHz --> Headphone Output
```

- **Failure boundary**: Whole-record FFTs introduce block-edge clicks in live monitoring, so real-time cameras use overlap-save FFTs or odd-length linear-phase FIR Hilbert filters (matching $(L_{\mathrm{hilb}}-1)/2$-sample delay on the real path). Unshielded PDM clock traces near factory variable-frequency drives inject common-mode EMI that creates a false dead-center hotspot, and oil-fouled IP67 membranes attenuate $40\,\mathrm{kHz}$ levels by $3\text{--}8\,\mathrm{dB}$, requiring an onboard startup reference emitter check.

![Figure 255: 40 kHz ultrasonic leak detection and Hilbert-SSB single-sideband heterodyne listening flow](../figures_en/fig255_ultrasonic_hilbert_ssb_flow.png)

Figure 255 compares real double-sideband mixing against Hilbert analytic single-sideband downconversion for $40\,\mathrm{kHz}$ ultrasonic listening. Whereas real mixing folds a $36\,\mathrm{kHz}$ interferer onto the $40\,\mathrm{kHz}$ leak at $2\,\mathrm{kHz}$, Hilbert-SSB shifts only the positive analytic band and eliminates mirror aliasing.

#### Part B: Functional Beamforming, Nearfield Acoustic Holography (NAH), and Method Selection

**1. Functional Beamforming (FB, `[★★ Advanced]`):** Real-time monitors often need fast sidelobe suppression without iteration. [Dougherty (2014)](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf) raises the eigenvalues of a full PSD matrix $\mathbf R=\sum_m\lambda_m\vec u_m\vec u_m^H$ to the **$1/\nu$ power** ($\nu\ge 1$, not an entrywise root), scans with unit vectors $\tilde{\vec a}_i=\vec a_i/\|\vec a_i\|_2$, and restores scale by raising to the $\nu$-th power:

$$\begin{aligned}
\mathbf R^{1/\nu}
&=\sum_{m=1}^{M}\lambda_m^{1/\nu}\vec u_m\vec u_m^H,\\
\tilde{\vec a}_i&=\frac{\vec a_i}{\|\vec a_i\|_2},\qquad
b_{\mathrm{FB},i}(\nu)=\frac{1}{\|\vec a_i\|_2^2}
\bigl(\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i\bigr)^\nu.
\end{aligned}\tag{12-38}$$

For an isolated noiseless source, the true node preserves $b_{\mathrm{FB},1}(\nu)=q_1$ while equal-norm sidelobes drop exponentially as $P_{i1}^\nu$ (a $-6\,\mathrm{dB}$ sidelobe falls to $-24\,\mathrm{dB}$ at $\nu=4$; see Fig. 166(d) and [E12-17](#e12-17)). Three hard boundaries govern FB: (1) **no diagonal removal** (negative eigenvalues break real fractional powers); (2) **no multi-source linearity or regional power conservation**; and (3) **exponential off-grid weak-source underestimation** scaling as $\eta^\nu$ (at $\eta=0.8$ and $\nu=8$, only $16.8\%$ or $-7.75\,\mathrm{dB}$ remains; see [E12-18](#e12-18)).

**2. Nearfield Acoustic Holography (NAH): Breaking the Half-Wavelength Diffraction Limit**

All phased-array methods above (DAS, DAMAS, CMF, CLEAN-SC) observe the radiator from several wavelengths away. Two emitters closer than half a wavelength ($\lambda/2$) radiate nearly identical far-field wavefronts and blur into one spot. Mapping centimeter-scale vibrations on a $500\,\mathrm{Hz}$ ($\lambda\approx 0.69\,\mathrm{m}$) car door or loudspeaker cone requires **Nearfield Acoustic Holography (NAH)** (Maynard et al. 1985; Williams 1999).

- **Exponential decay of evanescent waves**: Apply a 2D spatial Fourier transform to surface pressure ($z=0$) to decompose it into transverse spatial ripples $(k_x,k_y)$ with radial wavenumber $k_\parallel=\sqrt{k_x^2+k_y^2}$ (finer features carry larger $k_\parallel$). From the free-field Helmholtz relation $k_x^2+k_y^2+k_z^2=\kappa^2$, normal wavenumber $k_z$ splits into two regimes. **Propagating waves** ($k_\parallel<\kappa$, coarse shape) have real $k_z$ and travel to the far field unattenuated. **Evanescent waves** ($k_\parallel>\kappa$, sub-wavelength details) have purely imaginary $k_z=-\mathrm{j}\sqrt{k_\parallel^2-\kappa^2}$ and decay exponentially with standoff distance $z$:

$$P(k_x, k_y, z) = P(k_x, k_y, 0)\,\exp\!\left(-z\sqrt{k_x^2 + k_y^2 - \kappa^2}\right),\qquad \sqrt{k_x^2+k_y^2} > \kappa.\tag{12-39}$$

- **The $z < \lambda/2$ near-field rule**: Evaluate Eq. (12-39) at $z=\lambda/2$. An evanescent wave just outside the radiation circle ($|k_x|=1.15\kappa$) drops by **$-15.5\,\mathrm{dB}$**. A finer $0.31\lambda$ feature ($|k_x|=1.6\kappa$) plunges by **$-34.1\,\mathrm{dB}$**, and beyond $0.8\lambda$ it falls below $-55\,\mathrm{dB}$ into the noise floor (the far-field blind zone). Practical NAH therefore places the hologram array at **$z < \lambda/2$** (typically $0.05\lambda\text{--}0.25\lambda$) to capture evanescent energy before it vanishes.
- **Spatial Fourier back-propagation and regularization**: First, take a 2D spatial FFT of measured hologram pressure $p(x,y,z_h)$ to get $P(k_x,k_y,z_h)$. Second, multiply by the inverse propagator $e^{+\gamma_z z_h}$ ($\gamma_z=\sqrt{k_\parallel^2-\kappa^2}$) in $k$-space to lift attenuated evanescent modes back to the surface, and apply Euler's equation to recover normal particle velocity. Third, run a 2D inverse FFT to reconstruct sub-wavelength surface fields. Because $e^{+\gamma_z z_h}$ also magnifies sensor noise exponentially at high $k_\parallel$, a $k$-space low-pass window or Tikhonov filter is essential.
- **Three physical failure boundaries**: (1) standoff $z\ge\lambda/2$ buries evanescent modes in noise, reverting to the $\lambda/2$ limit; (2) mic spacing wider than half the finest target feature causes spatial aliasing; and (3) apertures smaller than the vibrating body create 2D FFT truncation wrap-around (solved by zero-padding, SONAH, or the Equivalent Source Method, ESM).

![Figure 217: Dual imaging cores showing NAH evanescent wave decay and CLEAN-SC iterative onion-peeling deconvolution](../figures_en/fig217_nah_evanescent_and_clean_onion.png)

Figure 217 summarizes both sharpening engines of this chapter in one view:

- **Panel (a) NAH evanescent decay**: Propagating waves ($|k_x|<\kappa$, blue solid) hold $0\,\mathrm{dB}$ across range. Evanescent waves at $1.15\,\kappa$ (orange dash-dot) and $1.6\,\kappa$ (red dotted) plunge exponentially past the red dashed line $z=\lambda/2$ into the far-field blind zone, visually anchoring the $z<\lambda/2$ capture window.
- **Panel (b) DAMAS / CLEAN-SC "peeling the onion"**: Step 1 shows the **DAS dirty map** with wide mainlobes and spurious sidelobes. Step 2 **peels the strongest source and its full PSF**, uncovering the weak $+26^\circ$ source cleanly. Step 3 shows the converged zero-sidelobe clean map matching both true bearings and powers.

##### Holographic Regularization and Curved Surfaces: Veronesi–Maynard Filter, SONAH, and ESM

- **Euler normal velocity and $k$-space low-pass regularization**: Under this book's forward Fourier kernel $e^{-\mathrm j\omega t}$ (inverse harmonic factor $e^{+\mathrm j\omega t}$), the linearized Euler equation $\mathrm j\omega\rho_0 v_z = -\partial p/\partial z$ on $+z$-propagating angular spectra $P(z)\propto e^{-\mathrm j k_z z}$ couples surface pressure and normal particle velocity. To curb exponential noise amplification $e^{+\sqrt{k_\parallel^2-\kappa^2}\Delta z}$ in the evanescent zone, apply the Veronesi–Maynard $k$-space window $W_k(k_\parallel)$ (with cutoff $k_c$ set by dynamic range $\sqrt{k_c^2-\kappa^2}\Delta z \approx \ln(\mathrm{SNR}_{\mathrm{amp}})$):

$$\begin{aligned}
\hat P(k_x,k_y,z_s) &= W_k(k_\parallel)\,e^{+\mathrm j k_z \Delta z}\,P(k_x,k_y,z_h),\qquad
\hat V_z(k_x,k_y,z_s) = \frac{k_z}{\rho_0 c\,\kappa}\,\hat P(k_x,k_y,z_s),\\
W_k(k_\parallel) &= \begin{cases}
1 - \frac{1}{2}e^{-(1 - k_\parallel/k_c)/\alpha_k}, & k_\parallel \le k_c,\\
\frac{1}{2}e^{(1 - k_\parallel/k_c)/\alpha_k}, & k_\parallel > k_c.
\end{cases}
\end{aligned}\tag{12-40}$$

- **Eliminating aperture wrap-around (SONAH) and modeling 3D curves (ESM)**: Standard 2D-FFT NAH requires an aperture at least twice the source width to avoid periodic truncation leakage. **Statistically Optimized NAH (SONAH)** works directly in space using elementary wave matrices $\mathbf A_h$ (hologram) and $\mathbf A_s$ (source surface) via Tikhonov inversion:

$$\hat{\vec p}_s = \mathbf A_s\mathbf A_h^H\!\left(\mathbf A_h\mathbf A_h^H + \varepsilon_{\mathrm{dl}}\mathbf I\right)^{-1}\vec p_h.\tag{12-41}$$

The regularization parameter $\varepsilon_{\mathrm{dl}}$ is selected automatically via Generalized Cross-Validation (GCV) or the **Morozov discrepancy principle** ($\|\mathbf A_h\hat{\vec c}-\vec p_h\|_2^2 \approx M\sigma_v^2$). For curved engine blocks or motor housings, the **Equivalent Source Method (ESM)** places $N_{\mathrm{eq}}$ virtual monopoles $\vec q_{\mathrm{eq}}$ retracted inside the physical surface by $\delta_{\mathrm{ret}}\approx(0.5\text{--}1.5)d$, solves the regularized Green's system $\mathbf G_h$, and forward-evaluates curved-surface pressure, normal velocity, and active intensity:

$$\hat{\vec q}_{\mathrm{eq}} = \left(\mathbf G_h^H\mathbf G_h + \varepsilon_{\mathrm{dl}}\mathbf I\right)^{-1}\mathbf G_h^H\vec p_h,\qquad \hat{\vec p}_s = \mathbf G_s\hat{\vec q}_{\mathrm{eq}},\qquad \vec I_n = \frac{1}{2}\operatorname{Re}\!\left(\hat{\vec p}_s\odot\hat{\vec v}_n^*\right).\tag{12-42}$$

- **Runnable pure-NumPy 2D-FFT NAH regularized back-propagation**:

```python
def nah_backprop_2d(p_holo, dx, dy, dz, f_hz, kc_ratio=1.6, alpha_k=0.2, c=343.0, rho0=1.21):
    # p_holo: (Ny, Nx) hologram pressure; dz > 0 standoff to source plane
    Ny, Nx = p_holo.shape
    kappa = 2.0 * np.pi * f_hz / c
    kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(Ny, d=dy)
    KX, KY = np.meshgrid(kx, ky)
    kr = np.hypot(KX, KY)
    kz = np.where(kr <= kappa, np.sqrt(np.maximum(kappa**2 - kr**2, 0.0)),
                  -1j * np.sqrt(np.maximum(kr**2 - kappa**2, 0.0)))
    kc = kc_ratio * kappa
    Wk = np.where(kr <= kc, 1.0 - 0.5 * np.exp(-(1.0 - kr / kc) / alpha_k),
                  0.5 * np.exp((1.0 - kr / kc) / alpha_k))
    P_h = np.fft.fft2(p_holo)
    P_s = Wk * np.exp(1j * kz * dz) * P_h
    V_s = (kz / (rho0 * c * kappa)) * P_s
    return np.fft.ifft2(P_s), np.fft.ifft2(V_s)
```

- **Failure boundary**: Setting ESM retraction $\delta_{\mathrm{ret}}$ too small makes $\mathbf G_h$ singular, while setting it too large explodes the condition number. Once standoff reaches $\Delta z\ge\lambda/2$, evanescent waves sink below noise and NAH, SONAH, and ESM all revert to the $\lambda/2$ diffraction limit.

##### 2024–2026 Frontier: Sparse Bayesian Learning (SBL), Neural Imaging, and DCASE 2026 SAID

1. **Sparse Bayesian Learning (SBL)**: Classical CMF requires manual tuning of the $\ell_1$ power cap $\Lambda$ in Eq. (12-24). **SBL** assigns independent zero-mean Gaussian priors $s_{j,\ell}\sim\mathcal{CN}(0,\gamma_j)$ with unknown grid variances $\vec\gamma=[\gamma_1,\ldots,\gamma_J]^\top\ge \vec 0$, and maximizes the $L$-snapshot log marginal likelihood (Type-II maximum likelihood) under $\boldsymbol\Sigma_x(\vec\gamma)=\mathbf A\operatorname{diag}(\vec\gamma)\mathbf A^H+\sigma_v^2\mathbf I$:

$$\max_{\vec\gamma\ge\vec 0,\;\sigma_v^2>0}\; -L\left(\ln\det\boldsymbol\Sigma_x(\vec\gamma) + \operatorname{tr}\!\bigl(\boldsymbol\Sigma_x(\vec\gamma)^{-1}\hat{\mathbf R}\bigr)\right).\tag{12-43}$$

The log-determinant acts as an automatic Occam's razor that prunes inactive grid variances to zero while quantifying posterior uncertainty, at the cost of $O(M^3)$ matrix inversions per update.

2. **Four Neural Acoustic Imaging Paradigms**: To overcome iterative latency, discrete grid splitting, and free-field rigidity, recent neural imaging systems span a spectrum of decreasing physical constraints:

| Frontier Model and Source | Core Mechanism | Primary Strength | Industrial Risk and Failure Boundary |
|---|---|---|---|
| **DAMAS-FISTA-Net** ([Liang et al. 2023](https://arxiv.org/abs/2306.10772), `arXiv:2306.10772`) | Unrolls 500–5000 deconvolution iterations into 8–15 differentiable layers retaining exact physical PSF $\mathbf P$ plus a light proximal CNN | Tiny parameter count, millisecond runtime, and zero-retrain transfer across arrays by swapping input $\mathbf P$ | Inherits DAMAS sensitivity to shear-layer refraction and PSF mismatch compared with CLEAN-SC |
| **Grid-Free Transformer** ([Kujawski & Sarradj 2022](https://doi.org/10.1121/10.0015005) / BeBeC 2024) & **PCA+Hungarian** ([Wu et al. 2025](https://doi.org/10.1121/10.0036694)) | Tokenizes CSM rows for DETR-style set prediction with Hungarian matching to output continuous $(x_k,y_k)$ and absolute $\mathrm{Pa}^2$ powers; trained online via [AcouPipe](https://doi.org/10.1007/s11042-023-16947-w) | Eliminates discrete grid splitting and reaches 25–60 fps in a single forward pass | Monopole free-field simulation suffers Sim-to-Real domain shift; fixed query slots saturate on extended line sources |
| **Conditional Diffusion** ([Jia et al. 2026](https://doi.org/10.1121/10.0042815)) & **Geometry-Agnostic MPNN/GNN** (Zaid, Kujawski & Sarradj, *Forum Acusticum* 2026) | Diffusion sharpens multi-peak maps and estimates pixel variance; MPNN encodes dimensionless wavenumber-displacement edges $\kappa(\vec r_m-\vec r_n)$ | Diffusion avoids MSE blur; MPNN generalizes across frequencies, array shapes, and 10% dead sensors without retraining | Diffusion risks hallucinated hotspots and level drift (metrology sign-off still requires physical calibration); dense graphs scale as $O(M^2)$ |
| **Semantic Acoustic Imaging SAID** ([Wang et al. 2026](https://arxiv.org/abs/2609.31492), `arXiv:2609.31492`, 1st in DCASE 2026 Task 3 Track A) | Two-stage `Audio2Sph + Sph2Imaging`: label-free spherical field pretraining on 4-ch audio, fine-tuned on [STAIRS26](https://doi.org/10.5281/zenodo.18171005) 32-ch Eigenmike proximal-gradient maps | Reconstructs 10 FPS $360^\circ\times 180^\circ$ dense semantic radiation maps (13 classes + polygon masks) from 4 mics, bridging Ch. 4 SELD and imaging | Super-resolving 4 channels to 32-ch ground truth is highly underdetermined (Macro mAP `0.1080`, Macro Pearson $r$ `0.3962`), with early headroom in strong reverb |

![Figure 285: DAMAS-FISTA-Net physics-unrolled deconvolution and DCASE 2026 winner SAID semantic imaging architecture](../figures_en/fig285_damas_fistanet_and_said_arch.png)

Figure 285 contrasts two representative neural acoustic imaging architectures, independently redrawn from Liang et al. (2023, `arXiv:2306.10772`) and Wang et al. (2026, `arXiv:2609.31492`). Panel (a) preserves the exact physical PSF inside 8–15 unrolled proximal layers, whereas Panel (b) super-resolves 4-channel audio into 10 FPS panoramic semantic radiation maps through `Audio2Sph` and `Sph2Imaging`.

The text schematic below traces the two-stage tensor flow of DCASE 2026 **SAID** ([IN03X/SAID](https://github.com/IN03X/SAID)):

```text
Input: 4-Ch Spatial Audio (10 FPS Frames, STAIRS26 Eigenmike Subset)
  |
  v  [Stage 1: Audio2Sph Spherical Field Encoder]
     Label-Free Pretraining -> Panoramic Tensor [B, C_sph, T, H_el, W_az]
  |
  v  [Stage 2: Sph2Imaging Semantic Imaging Decoder]
     Fine-Tuned on STAIRS26 32-Ch Proximal-Gradient Ground Truth (1 deg)
  |
  v  Output: 10 FPS x 360x180 Dense Semantic Maps (13 Classes + Masks)
```

![Figure 294: Official overall architecture of SAID, winner of DCASE 2026 Task 3 semantic acoustic imaging](../figures_en/fig294_paper_said_architecture.png)

Figure 294 presents the official two-stage SAID architecture: Panel (a) `Audio2Sph` maps 4-channel spectra to panoramic grids via ConvNeXt and spherical cross-attention, and Panel (b) `Sph2Imaging` combines multi-scale deformable attention, PaSST features, and a 9-layer mask decoder. Attribution: SAID Authors, `arXiv:2609.31492`, CC BY 4.0.

##### Authoritative Open Benchmarks: MIRACLE 64-Mic and BTU/DLR/NASA Array Benchmark (B1–B12)

Benchmarking imaging algorithms under real scattering, shear layers, and rotating blades calls for open physical datasets rather than noiseless point-source checks alone:

| Benchmark and Access | Array and Acoustic Regime | Primary Evaluation Tasks and Metrics |
|---|---|---|
| **MIRACLE** ([DepositOnce 20106](https://doi.org/10.14279/depositonce-20106); [paper](https://doi.org/10.1186/s13636-024-00352-8)) | 64-mic Vogel golden-angle spiral with `856,128` measured anechoic and rigid-reflector impulse responses | Sub-Rayleigh dual-source separation (HR-CLEAN-SC), mirror-ghost auditing, and neural Sim-to-Real validation |
| **Array Benchmark B1–B12** ([review](https://doi.org/10.1007/s13272-019-00383-4); [`b11` archive](https://doi.org/10.14279/depositonce-8460)) | Covers synthetic aeroacoustic benchmarks `B1` (line/planar multi-source), `B7` (incoherent sources), `B8` (open-jet shear layer), `B11` (64-mic rotating sources), plus real tunnel `DLR1`, `NASA2`, `ONERA1` | Cross-method localization error (mm), integrated zone SPL bias (dB), dynamic range, and DR sensitivity |
| **FAN-01 Axial Fan** ([Zenodo 15113105](https://doi.org/10.5281/zenodo.15113105), BSD-3-Clause) | 64-mic ring array capturing real axial-fan blades plus shaft tachometer pulses | Static Doppler halo smearing vs. ROSI / VRA-M blade-tip hotspot isolation |
| **Pyramic 48-ch** ([Zenodo 1209563](https://doi.org/10.5281/zenodo.1209563), CC-BY-4.0) | 48-mic 3D MEMS real wideband recordings (source corpus for this chapter's G13 clinic) | Real multi-mic DR CSM spatial focusing (`+11.22 dB`) and Hilbert-SSB heterodyne listening |
| **STAIRS26** ([Zenodo 18171005](https://doi.org/10.5281/zenodo.18171005)) | 32-mic Eigenmike recordings mapped via proximal-gradient inversion to $360\times 180$ semantic radiation targets | DCASE 2026 Task 3 semantic acoustic imaging (SAID) super-resolution and polygon localization |

**3. Seven Core Methods Comparison and Frontier Quick Lookup**

| Core Method | Physical / Math Mechanism | Needs Theoretical PSF | Supports DR | Regional Power Conservation | Best Use and Primary Weakness |
|---|---|---|---|---|---|
| Conventional DAS (§12.4) | Per-node quadratic form $\vec w_i^H\hat{\mathbf R}\vec w_i$ | No | Yes (with Eq. (12-16)) | No (sidelobes double-count) | Fast, robust real-time screening; wide mainlobe and high sidelobes |
| DAMAS / DAMAS2 (§12.5) | Projected GS / shift-invariant 2D-FFT | Yes | Yes (with DR PSF) | Conserved if matched and incoherent | Crisp sidelobe removal and exact units; standard is slow, DAMAS2 degrades at wide near-field angles |
| Scan-domain NNLS / FFT-NNLS (§12.5) | $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$ | Yes | Yes (keep negative scans) | Approximate if matched | Optimal scan residual; compresses CSM phase, differs from DAMAS |
| CMF / SBL (§12.7 / §12.11) | Matrix-domain Frobenius fit / Bayesian evidence | No | Yes (consistent DR) | Conserved without budget | Keeps full phase, adds noise/sparsity columns cleanly; heavy on large grids or high $M$ |
| CLEAN-SC / HR-CLEAN-SC (§12.8) | Peels peak-coherent rank-1 terms (with mainlobe relocation) | No | Yes (Eq. (12-27) loop) | Approximate for isolated sources | Far faster than DAMAS, handles mild mismatch, HR beats Rayleigh; merges coherent reflections |
| Functional BF (§12.11) | Scans $\mathbf R^{1/\nu}$, then raises to $\nu$ | No | **No** | No (nonlinear root) | Instant strong sidelobe suppression; underestimates off-grid weak sources as $\eta^\nu$ |
| NAH / SONAH / ESM (§12.11) | Evanescent waves at $z<\lambda/2$, regularized / elementary / curved kernels | No (holographic kernel) | Reference-dependent | Reconstructs surface pressure, velocity, and intensity | Only family beating the $\lambda/2$ limit; needs dense ultra-close array and careful regularization |

**Three Mandatory Checks When Integrating Open-Source Libraries (e.g., [Acoular](https://github.com/acoular/acoular)):** First, verify CSM conjugation sign, one-sided folding $\varepsilon_k$ and $\Delta f$, diagonal removal `r_diag`, and Sarradj steering type. Second, confirm whether CLEAN-SC runs full-CSM Eq. (12-25) or DR Eq. (12-27), and verify CMF scales off-diagonals by $\sqrt{2}$ with no intercept. Third, remember that active-set NNLS reporting `unique=True` checks only the active support, not full-dictionary identifiability ([E12-16](#e12-16)).

<a name="sec-12-12"></a>

### 12.12 Companion Code, Micro-Toy, and Audio Assets

- **Pure-NumPy kernels and exercise runner**: Core code lives in the [acoustic imaging core](../codes/chapters/ch12/core/imaging.py) and [functional beamforming core](../codes/chapters/ch12/core/functional_beamforming.py). Run `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` from the repo root to verify all 18 exercises (`E12-01`–`E12-18`).
- **Pure-NumPy acoustic imaging micro-toy (Toy 13)**: Run `.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav --en` on a real multi-channel Pyramic slice to test the 64-mic Vogel spiral, diagonal removal (`--break no_dr`), periodic grating-lobe failure (`--break wrong_golden_angle`), and CLEAN-SC peeling; supports `--student` exercises and `--verify`.
- **Real physical acoustic imaging clinic (G13, 3 WAVs + 3 WebPs)**: Featured at the top of this chapter from Pyramic 48-mic recordings ([Reference Single Mic](../assets/real_audio_clinic_v3/audio/g13_imaging_single_mic_raw.wav) | [16-Ch DR CSM Blind Focus](../assets/real_audio_clinic_v3/audio/g13_imaging_blind_focus.wav) | [Focused High-Band Hilbert-SSB](../assets/real_audio_clinic_v3/audio/g13_imaging_hilbert_ssb.wav)), documented in the [clinic v3 metric manifest](../assets/real_audio_clinic_v3/MANIFEST.json).
- **Deterministic dual-tone verification WAVs** ($24\,\mathrm{kHz}$, dedicated to checking cross-block phase coding, Parseval energy, and coherence mismatch rather than field acoustics): [Source 1](../codes/chapters/ch12/imaging_audio/source_1.wav) | [Source 2: Phase-Coded](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) | [Source 2: Coherent Control](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) | [2-Ch Array: Phase-Coded](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) | [2-Ch Array: Coherent Control](../codes/chapters/ch12/imaging_audio/array_coherent.wav). Full synthesis settings and library interface comparisons live in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

Generation parameters and checksums for every verification file are in the [audio parameter and checksum manifest](../codes/chapters/ch12/imaging_audio/MANIFEST.json).

<a name="sec-12-13"></a>

### 12.13 Exercises and Step-by-Step Solutions

All 18 exercises below map 1-to-1 to their stable IDs (`E12-01`–`E12-18`) in this chapter's exercise runner. Small matrices use exact rationals or radicals rounded only for display, and complex products use conjugate transpose $^H$:

| Tier | Exercise IDs | Core Topics |
|---|---|---|
| **Core Foundations & Derivations** | [E12-01](#e12-01)–[E12-13](#e12-13) | Peak vs. RMS scaling, DAMAS sweeps, coherence mismatch, off-grid & 441-node benchmark, DR compensation, gain calibration, regional/band/SPL units, CLEAN-SC stripping, $\sqrt{2}$ real vectorization, window energy & reference invariance |
| **★ Advanced & Cross-Chapter Extensions** | [E12-14](#e12-14)–[E12-18](#e12-18) | Joint source–white-noise fitting, DAMAS/CMF/NNLS dual objectives & DR extensions, four-column unidentifiability, Functional Beamforming single-source peaks, $2 \times 2$ matrix square root & off-grid weak-source attenuation |

<a id="e12-01"></a>

#### E12-01: Why Squared Peak Complex Amplitude Must Still Be Divided by 2

**Problem.** For $x[n] = 0.2\cos(2\pi n / 12)$, compute mean-square power over an integer-period window. By what factor does forming outer products from peak phasors overestimate power? How does the CSM scale when all channel amplitudes double?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-01">
<summary>Hint and Full Solution (Vol. 3 · E12-01)</summary>

- **Starting hint**: Compare the period-averaged square of a real cosine against $|z|^2$ from its peak complex phasor, then trace how doubling amplitude scales the quadratic CSM.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-01](../solutions_en/exercises/ch12.md#e12-01)
</details>

<a id="e12-02"></a>

#### E12-02: Is One Bidirectional DAMAS Iteration Identical to One Forward Sweep?

**Problem.** From $\vec 0$ on Eq. (12-11), compare the first two passes of forward sweeps vs. bidirectional DAMAS, and explain why Fig. 63(a)'s log-error curves run parallel for $J = 2$. What happens if $\mathbf P, \vec b$ double while $P_{ii}$ division is omitted? Finally, set off-diagonal coupling to $0.99$ and explain slow convergence.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-02">
<summary>Hint and Full Solution (Vol. 3 · E12-02)</summary>

- **Starting hint**: Trace the first two forward vs. bidirectional Gauss–Seidel updates on Eq. (12-11) from $\vec 0$, inspect the geometric error ratio for $J = 2$, and check how omitting $P_{ii}$ normalization or raising coupling to $0.99$ alters iteration contraction.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-02](../solutions_en/exercises/ch12.md#e12-02)
</details>

<a id="e12-03"></a>

#### E12-03: Does Time-Domain Orthogonality Guarantee Spectral Incoherence?

**Problem.** Equal-frequency $\cos(\Omega_{\mathrm{d}} n)$ and $\sin(\Omega_{\mathrm{d}} n)$ have zero real inner product over full periods—does their single-bin complex cross-spectrum vanish? Contrast cross-block phase coding against single-block coherence on our $20$-block WAVs.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-03">
<summary>Hint and Full Solution (Vol. 3 · E12-03)</summary>

- **Starting hint**: Write the single-bin complex phasors of $\cos(\Omega_{\mathrm{d}} n)$ and $\sin(\Omega_{\mathrm{d}} n)$ and form their conjugate product in one snapshot, then contrast that with cross-block phase averaging across the $20$-block WAVs.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-03](../solutions_en/exercises/ch12.md#e12-03)
</details>

<a id="e12-04"></a>

#### E12-04: Does Zero Scan Residual Prove Accurate Source Powers?

**Problem.** Solve incoherent $\mathbf P\vec q = \vec b$ on coherent observation Eq. (12-28), contrasting scan residual against full-CSM Frobenius residual; what metadata should accompany coherence sweeps?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-04">
<summary>Hint and Full Solution (Vol. 3 · E12-04)</summary>

- **Starting hint**: Solve $\mathbf P\vec q = \vec b$ directly on the coherent observation in Eq. (12-28) to obtain zero scan residual, then compare the reconstructed incoherent CSM against the measured full CSM in Frobenius norm.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-04](../solutions_en/exercises/ch12.md#e12-04)
</details>

<a id="e12-05"></a>

#### E12-05: Duplicate Columns, Off-Grid Splitting, and the 2D 441-Node Benchmark

**Problem.** (1) List three non-negative exact solutions for $\mathbf P = \vec 1\vec 1^\top$ and $\vec b = [1.25, 1.25]^\top$; (2) invert unit off-grid source $[1, e^{-\mathrm{j}\pi/3}]^\top$ on our two-node dictionary; (3) verify Fig. 62's peak shift and 441-pixel sum.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-05">
<summary>Hint and Full Solution (Vol. 3 · E12-05)</summary>

- **Starting hint**: Check the rank of $\mathbf P = \vec 1\vec 1^\top$ for non-unique solutions first, then project the off-grid steering vector onto the two-node PSF and compare regional power sums.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-05](../solutions_en/exercises/ch12.md#e12-05)
</details>

<a id="e12-06"></a>

#### E12-06: Can the Original PSF Still Be Used After Diagonal Removal?

**Problem.** Zero the diagonal of §12.8's incoherent two-source CSM and multiply by two-mic factor $2$: find $\vec b_{\mathrm{DR}}$, consistent $\mathbf P_{\mathrm{DR}}$, and eigenvalues of $\mathbf R_{\mathrm{trim}}$; then test factor $2$ on near-field $[1, 2]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-06">
<summary>Hint and Full Solution (Vol. 3 · E12-06)</summary>

- **Starting hint**: Zero the diagonal of both the measured CSM and each rank-one steering outer product to derive the consistent diagonal-removed PSF $\mathbf P_{\mathrm{DR}}$, check the eigenvalues of $\mathbf R_{\mathrm{trim}}$, and test factor $2$ on unequal-amplitude $[1, 2]^\top$.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-06](../solutions_en/exercises/ch12.md#e12-06)
</details>

<a id="e12-07"></a>

#### E12-07: How Channel Gain Calibration Restores Absolute Scan Scale

**Problem.** A source arrives as $[1, 1]^\top$ while Mic 2 has uncalibrated gain $g \in \{0.5, 1, 2\}$. Evaluate equal-weight scan $[1/2, 1/2]^\top$ before and after applying $\mathbf K = \operatorname{diag}(1, 1/g)$ via Eq. (12-33).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-07">
<summary>Hint and Full Solution (Vol. 3 · E12-07)</summary>

- **Starting hint**: Form the uncalibrated CSM from $[1, g]^\top$ under equal weights $[1/2, 1/2]^\top$ first, then apply $\mathbf K = \operatorname{diag}(1, 1/g)$ via Eq. (12-33) to verify recovery of the true scan power.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-07](../solutions_en/exercises/ch12.md#e12-07)
</details>

<a id="e12-08"></a>

#### E12-08: Regional Power Sums, dB Conversion, and Actual PCM Read-Back

**Problem.** Referenced to digital power $1$, compare $\mathrm{dB\ re}\ 1$ of true power sum vs. raw scan sum on our two-node benchmark, check averaging individual dB values, and cross-check WAV read-back.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-08">
<summary>Hint and Full Solution (Vol. 3 · E12-08)</summary>

- **Starting hint**: Sum linear powers before taking $10\log_{10}(\cdot)$ relative to reference $1$, contrast that against averaging individual dB values, and verify 16-bit PCM WAV read-back totals against analytical values.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-08](../solutions_en/exercises/ch12.md#e12-08)
</details>

<a id="e12-09"></a>

#### E12-09: Step-by-Step Full-CSM CLEAN-SC Stripping

**Problem.** (1) On $\mathbf R = 2\,\vec 1\vec 1^\top$ ($\vec w = \vec 1 / 2, \phi = 0.6$), compute Passes 1–3 and Pass 20; (2) run two $\phi = 1$ passes on §12.8's incoherent two-source CSM to check if driving $\mathbf D_2 = \mathbf 0$ recovers $[1, 1/4]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-09">
<summary>Hint and Full Solution (Vol. 3 · E12-09)</summary>

- **Starting hint**: For Part (1), track remaining peak and cumulative stripped power via geometric factor $(1 - \phi)^k$; for Part (2), subtract the first-pass coherent component from the two-source CSM and inspect whether the second pass recovers exact $[1, 1/4]^\top$.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-09](../solutions_en/exercises/ch12.md#e12-09)
</details>

<a id="e12-10"></a>

#### E12-10: Exact Frobenius Norm, Unweighted Half-Triangle, and Unphysical Intercepts

**Problem.** Fit $q\vec a\vec a^H$ ($\vec a = [1, 2]^\top$) to $\mathbf R = \operatorname{diag}(1, 10)$ under Eq. (12-18) vs. omitting $\sqrt{2}$ on upper-triangle entries; does adding an all-ones intercept column model physical white noise?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-10">
<summary>Hint and Full Solution (Vol. 3 · E12-10)</summary>

- **Starting hint**: Expand $\|\mathbf R - q\vec a\vec a^H\|_F^2$ entry by entry to see why strict upper-triangle terms need a $\sqrt{2}$ weight, then check whether an all-ones vector matches $\operatorname{vec}(\mathbf I)$.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-10](../solutions_en/exercises/ch12.md#e12-10)
</details>

<a id="e12-11"></a>

#### E12-11: Window Energy, PSD Normalization, and Endpoint Folding Factors

**Problem.** At $f_s = 24000\,\mathrm{Hz}$ and $N = 24$, evaluate one-sided bin powers via Eq. (12-5) for $x[n] = 0.2\cos(2\pi \cdot 2n / 24)$ under rectangular vs. periodic Hann windows; then verify $\varepsilon_k$ at DC ($0.2$) and Nyquist ($0.2(-1)^n$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-11">
<summary>Hint and Full Solution (Vol. 3 · E12-11)</summary>

- **Starting hint**: Compute window energy $U = \sum_n v[n]^2$ for both windows first, then apply Parseval's relation to check the one-sided folding factor $\varepsilon_k$ at interior bins versus DC and Nyquist.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-11](../solutions_en/exercises/ch12.md#e12-11)
</details>

<a id="e12-12"></a>

#### E12-12: Why Shifting the Reference Point Leaves the Physical CSM Invariant

**Problem.** In [E12-05](#e12-05)'s 2D setup with sources at $(\mp 0.15, 0, 0.6)\,\mathrm{m}$, move the reference from $(0, 0, 0)$ to $(0, 0, 0.2)\,\mathrm{m}$: compute rescaled $\vec q'$ and prove $\mathbf R$ stays unchanged.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-12">
<summary>Hint and Full Solution (Vol. 3 · E12-12)</summary>

- **Starting hint**: Express $a'_{mj} / a_{mj}$ using the ratio of reference distances $r_{0j}' / r_{0j}$, and verify how rescaling $s_j$ inversely keeps $\vec a_j s_j$ and the measured CSM invariant.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-12](../solutions_en/exercises/ch12.md#e12-12)
</details>

<a id="e12-13"></a>

#### E12-13: Which Quantities Multiply Bandwidth and Cell Area?

**Problem.** (1) Integrate two bins with PSDs $0.01, 0.02\ \mathrm{Hz}^{-1}$ over widths $100, 200\,\mathrm{Hz}$; (2) on two $0.04\,\mathrm{m}^2$ cells reading $1$ and $0.25$, compute regional totals for discrete point-source vs. areal-density conventions plus $2 \times 2$ refinement rules.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-13">
<summary>Hint and Full Solution (Vol. 3 · E12-13)</summary>

- **Starting hint**: Track physical units carefully: PSD ($\mathrm{Pa}^2/\mathrm{Hz}$) multiplies bin width $\Delta f$, whereas areal density ($\mathrm{Pa}^2/\mathrm{m}^2$) multiplies cell area $\Delta A_j$ unlike discrete point powers $q_j$.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-13](../solutions_en/exercises/ch12.md#e12-13)
</details>

<a id="e12-14"></a>

#### E12-14: Separating Source Power from Spatially White Noise

**Problem.** Fit $q\vec a\vec a^H + \sigma^2\mathbf I$ ($\vec a = [1, 2]^\top$) to CSM with diagonals $2.5, 8.5$ and off-diagonals $4$: find dictionary columns, Gram matrix, and solution; can a single sensor ($a = 1, R = 2.5$) separate both?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-14">
<summary>Hint and Full Solution (Vol. 3 · E12-14)</summary>

- **Starting hint**: Vectorize $q\vec a\vec a^H + \sigma^2\mathbf I$ with $\sqrt{2}$-weighted off-diagonals into a two-column real dictionary and solve its $2\times 2$ Gram system, then check why a single scalar equation $q + \sigma^2 = 2.5$ is underdetermined.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-14](../solutions_en/exercises/ch12.md#e12-14)
</details>

<a id="e12-15"></a>

#### E12-15: One Scan Map, Two Distinct Minimization Objectives

**Problem.** Using Eqs. (12-10)–(12-11) against $\mathbf R = \vec v\vec v^H$ ($\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$), verify the KKT conditions of unconstrained inversion, DAMAS / full-CSM CMF, and scan-domain NNLS alongside §12.7 Eqs. (12-19)–(12-23) and Fig. 75, and derive the consistent DR and unequal-norm extensions.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-15">
<summary>Hint and Full Solution (Vol. 3 · E12-15)</summary>

- **Starting hint**: Write the gradients of scan-domain $\|\mathbf P\vec q - \vec b\|_2^2$ and full-CSM $\|\mathbf R - \sum_j q_j\vec a_j\vec a_j^H\|_F^2$ on $\mathbf R = \vec v\vec v^H$, verify KKT conditions against Eqs. (12-19)–(12-23), and extend to consistent DR and unequal norms.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-15](../solutions_en/exercises/ch12.md#e12-15)
</details>

<a id="e12-16"></a>

#### E12-16: Why Four Pairwise-Distinct Steering Columns Remain Unidentifiable

**Problem.** With zero noise on $M = 2$ mics and four distinct columns $\vec a_j = [1, z_j]^\top$ ($z_j \in \{1, \mathrm{j}, -1, -\mathrm{j}\}$), prove $[1, 0, 1, 0]^\top$ and $[0, 1, 0, 1]^\top$ generate the same full CSM; find $\vec b$, dictionary rank, solution segment, and the effect of adding $\sigma^2\mathbf I_2$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-16">
<summary>Hint and Full Solution (Vol. 3 · E12-16)</summary>

- **Starting hint**: Form each rank-one outer product $\vec a_j\vec a_j^H$ explicitly, compare their $2\times 2$ entries in real 4D space, and note the maximum rank of a $2\times 2$ Hermitian matrix.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-16](../solutions_en/exercises/ch12.md#e12-16)
</details>

<a id="e12-17"></a>

#### E12-17: Why Functional Beamforming Preserves Single-Source Peaks and Exponentiates Sidelobes

**Problem.** Using §12.11 Eq. (12-38) for $\mathbf R \succeq 0$ and $\nu \ge 1$: (1) prove $b_{\mathrm{FB},1}(\nu) = q_1$ on single source $\mathbf R = q_1\vec a_1\vec a_1^H$ ($q_1 > 0$) regardless of column norms, reducing to $q_1 P_{i1}^\nu$ under equal norms; (2) evaluate $\nu = 1, 2, 4$ on $q_1 = 1, q_2 = 0, P_{21} = 1/4$, and explain why DR fails.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-17">
<summary>Hint and Full Solution (Vol. 3 · E12-17)</summary>

- **Starting hint**: Use the rank-one eigendecomposition of $\mathbf R = q_1\vec a_1\vec a_1^H$ to evaluate $\mathbf R^{1/\nu}$ inside Eq. (12-38) and simplify $b_{\mathrm{FB},i}(\nu)$, then note why negative eigenvalues break fractional matrix powers after diagonal removal.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-17](../solutions_en/exercises/ch12.md#e12-17)
</details>

<a id="e12-18"></a>

#### E12-18: $2 \times 2$ Matrix Square Root, Non-Conservation of Power, and Weak-Source Underestimation

**Problem.** (1) On incoherent $\vec q = [1, 1/4]^\top$, compute $\mathbf R^{1/2}$ via $2 \times 2$ Cayley–Hamilton and exact $\vec b_{\mathrm{FB}}(2)$; (2) test whether summing $\vec b_{\mathrm{FB}}(2)$ or dividing by single-source PSF sum recovers $1.25$; (3) on 3 mics ($q_1 = 1$ on-grid, orthogonal $q_2 = 1/4$ with off-grid overlap $\eta = 4/5$), evaluate $\nu = 1, 2, 8$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch12.md#e12-18">
<summary>Hint and Full Solution (Vol. 3 · E12-18)</summary>

- **Starting hint**: Compute $\mathbf R^{1/2}$ from trace and determinant via $2\times 2$ Cayley–Hamilton to evaluate $\vec b_{\mathrm{FB}}(2)$ and test regional power conservation; for Part (3), trace how off-grid overlap $\eta$ raises to higher powers with $\nu$ to underestimate the weak source.
- **Full derivation and check**: See [solutions_en/exercises/ch12.md#e12-18](../solutions_en/exercises/ch12.md#e12-18)
</details>

<a name="sec-12-14"></a>

### 12.14 Primary References and Further Reading

The following references underpin the wave-propagation models, deconvolution derivations, and industrial measurement standards of this chapter:

- Brooks, T. F. & Humphreys, W. M., *A Deconvolution Approach for the Mapping of Acoustic Sources (DAMAS) Determined from Phased Microphone Arrays*, AIAA 2004-2954: Eqs. (18)–(24) formulate standard and diagonal-removed DAMAS iterations; pp. 10–13 analyze off-grid splitting, scan boundaries, and specular reflections ([NASA conference PDF](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf); journal version in *Journal of Sound and Vibration* 294, 2006, [DOI](https://doi.org/10.1016/j.jsv.2005.12.046)).
- Chardon, G., Picheral, J., & Ollivier, F., *Theoretical analysis of the DAMAS algorithm and efficient implementation of the Covariance Matrix Fitting method for large-scale problems*, *Journal of Sound and Vibration* 508, 116208, 2021: §§3.1–3.5 Theorems 1–3 and Eqs. (15)–(18) establish equivalence between full/DR CSM Frobenius fitting and DAMAS fixed points while contrasting scan-domain NNLS ([DOI](https://doi.org/10.1016/j.jsv.2021.116208); [author preprint](https://gilleschardon.fr/papers/damascmf.pdf)).
- Sijtsma, P., *CLEAN Based on Spatial Source Coherence*, NLR-TP-2007-345, 2007: Eqs. (24)–(30) and §§4.3–4.6 derive spatial-coherence stripping and inner-loop diagonal-removed CLEAN-SC ([NLR technical report](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)).
- Yardibi, T. et al., *Sparsity constrained deconvolution approaches for acoustic source mapping*, *J. Acoust. Soc. Am.* 123(5), 2008: formulates CMF with diagonal noise variance and $\ell_1$ sparsity budgets alongside correlated-source CMF-C ([DOI](https://doi.org/10.1121/1.2896754)).
- Sarradj, E., *Three-Dimensional Acoustic Source Mapping with Different Beamforming Steering Vector Formulations*, *Advances in Acoustics and Vibration*, 2012: §§2–3 compare peak location and amplitude properties of four steering-vector formulations across 2D planes and 3D volumes ([DOI](https://doi.org/10.1155/2012/292695)).
- Sarradj, E., *A fast signal subspace approach for the determination of absolute levels from phased microphone array measurements*, *Journal of Sound and Vibration* 329(9), 1553–1569, 2010: introduces Orthogonal Beamforming (OBF) via CSM eigendecomposition for rapid localization and absolute source-level recovery.
- Amiet, R. K., *Refraction of sound by a shear layer*, *Journal of Sound and Vibration* 58(4), 467–482, 1978: formulates refraction angle, travel-time, and amplitude corrections across a thin vortex-sheet shear layer in open-jet wind tunnels.
- Underbrink, J. R., *Aeroacoustic Phased Array Testing in Low Speed Wind Tunnels*, in Mueller, T. J. (ed.), *Aeroacoustic Measurements*, Springer, 2002, pp. 98–217: systematically presents multi-arm logarithmic spiral acoustic camera arrays (Underbrink spirals), MSL suppression, and wind-tunnel calibration.
- Sijtsma, P., Oerlemans, S., & Holthusen, H., *Location of Rotating Sources by Phased Array Measurements*, AIAA 2001-2167 (NLR-TP-2001-135), 2001: introduces retarded-time resampling de-Dopplerization for rotating-source imaging ROSI ([DOI](https://doi.org/10.2514/6.2001-2167)).
- Herold, G. & Sarradj, E., *Microphone array method for the characterization of rotating sound sources in axial fans*, *Noise Control Engineering Journal* 63(6), 546–551, 2015: introduces Virtual Rotating Array (VRA) circumferential interpolation into stationary CSMs ([DOI](https://doi.org/10.3397/1/376348)).
- Dougherty, R. P., *Extensions of DAMAS and Benefits and Limitations of Deconvolution in Beamforming*, AIAA 2005-2961, 2005: introduces DAMAS2/DAMAS3 accelerated by shift-invariant PSF approximation and 2D FFT convolution.
- Ehrenfried, K. & Koop, L., *Comparison of Iterative Deconvolution Algorithms for the Mapping of Acoustic Sources*, *AIAA Journal* 45(7), 1584–1595, 2007: introduces and benchmarks fast shift-invariant 2D-FFT deconvolution methods including FFT-NNLS and Richardson–Lucy (FFT-RL).
- Merino-Martínez, R. et al., *A review of acoustic imaging methods using phased microphone arrays*, *CEAS Aeronautical Journal* 10(1), 197–230, 2019: comprehensive benchmark review of conventional beamforming, Sarradj I–IV, DAMAS/DAMAS2/FFT-NNLS, CLEAN-SC, HR-CLEAN-SC, CMF, Functional Beamforming, and benchmark array datasets B1–B12 ([DOI](https://doi.org/10.1007/s13272-019-00383-4); `b11` rotating benchmark archive [DOI](https://doi.org/10.14279/depositonce-8460)).
- Dougherty, R. P. & Podboy, G. G., *Improved Phased Array Imaging of a Model Jet*, AIAA 2009-3186, 2009: introduces time-domain cross-correlation deconvolution (TIDY) for broadband non-stationary jet noise.
- Humphreys, W. M. et al., *Evaluation of Methods for In-Situ Calibration of Field-Deployable Microphone Phased Arrays*, AIAA 2017-4176: §§II–IV distinguish bench absolute calibration from field check-source drift monitoring ([NASA report PDF](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)).
- Dougherty, R. P., *Functional Beamforming*, BeBeC-2014-01, 2014: introduces non-iterative sidelobe suppression via fractional CSM powers $\mathbf R^{1/\nu}$, analyzing single-source peak preservation and multi-source weak-source boundaries ([BeBeC paper](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)).
- Sijtsma, P. & Snellen, M., *High resolution CLEAN-SC*, BeBeC-2016-S1: §2.5 details mainlobe source-marker selection and peak re-scanning ([BeBeC paper](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf)); sub-Rayleigh multi-source resolution analysis in Luesutthiviboon, N. et al., *Enhanced HR-CLEAN-SC for resolving multiple closely spaced sound sources*, *Int. J. Aeroacoustics* 18(4–5), 392–413, 2019 ([DOI](https://doi.org/10.1177/1475472X19852938)).
- Funke, S., Dougherty, R. P., & Michel, U., *SODIX in comparison with various deconvolution methods*, BeBeC-2014-11: Eqs. (6)–(10) formulate directive source fitting with spatial/directional regularization ([DLR paper](https://elib.dlr.de/94587/1/BeBeC-2014-11_Funke_SODIX.pdf)).
- Maynard, J. D., Williams, E. G., & Lee, Y., *Nearfield acoustic holography: I. Theory of generalized holography and the development of NAH*, *J. Acoust. Soc. Am.* 78(4), 1985: §III analyzes propagating waves, evanescent-wave back-propagation, and sensor noise amplification ([DOI](https://doi.org/10.1121/1.392911)); comprehensive monograph in Williams, E. G., *Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*, Academic Press, 1999; SONAH and ESM foundations in Hald, J. (2009) and Koopmann, G. H. et al. (1989).
- Wang, Y. et al., ultrasonic micro-leak imaging and Hilbert-SSB heterodyne audibilization with MEMS arrays, *Sensors* 25(10), 3190, 2025 ([DOI](https://doi.org/10.3390/s25103190)).
- Liang, H. et al., *Learning an Interpretable End-to-End Network for Real-Time Acoustic Beamforming* (DAMAS-FISTA-Net), 2023 ([arXiv:2306.10772](https://arxiv.org/abs/2306.10772)).
- Kujawski, A. & Sarradj, E., *Fast grid-free strength mapping of multiple sound sources from microphone array data using a Transformer architecture*, *J. Acoust. Soc. Am.* 152(5), 2543–2556, 2022 ([DOI](https://doi.org/10.1121/10.0015005)); online simulation pipeline AcouPipe in *Multimedia Tools and Applications*, 2023 ([DOI](https://doi.org/10.1007/s11042-023-16947-w)); MIRACLE 64-mic spiral benchmark in *EURASIP J. Audio, Speech, and Music Processing*, 2024 ([paper DOI](https://doi.org/10.1186/s13636-024-00352-8); [dataset DOI](https://doi.org/10.14279/depositonce-20106)).
- Wu, Z. et al., geometry- and frequency-invariant incoherent multi-source mapping via CSM eigenvectors and Hungarian matching, *J. Acoust. Soc. Am.*, 2025 ([DOI](https://doi.org/10.1121/10.0036694)); conditional diffusion high-resolution acoustic imaging in Jia, H. et al., *J. Acoust. Soc. Am.* 159, 1917–1929, 2026 ([DOI](https://doi.org/10.1121/10.0042815)); geometry-agnostic message-passing GNN in Zaid, S., Kujawski, A., & Sarradj, E., *Forum Acusticum* 2026, pp. 865–870.
- Wang, R., Liang, Z., Cao, Y., & Kong, Q., *SAID: Semantic Acoustic Imaging Detector for Sound Event Localization and Detection*, 1st place in DCASE 2026 Task 3 Track A, 2026 ([arXiv:2609.31492](https://arxiv.org/abs/2609.31492); [official code](https://github.com/IN03X/SAID); STAIRS26 ground-truth corpus on [Zenodo 18171005](https://doi.org/10.5281/zenodo.18171005)).
- Open physical array corpora and implementations: [Pyramic 48-Mic Corpus](https://doi.org/10.5281/zenodo.1209563) (EPFL LCAV, CC-BY-4.0), [FAN-01 Axial Fan Benchmark](https://doi.org/10.5281/zenodo.15113105) (BSD-3-Clause), [Acoular official repository](https://github.com/acoular/acoular), and the [Frontier & Verification Manual (Chapter 12 acoustic imaging audits)](../codes/chapters/ch00/research_en/06_frontier_and_verification.md#ch12-imaging).

> **Cross-Chapter Baton**: Having turned wired phased arrays into calibrated acoustic thermal cameras, move on to [Chapter 13: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md) when sensors reside on separate wireless devices facing bandwidth caps and unsynchronized clocks.

---

> 📄 Page Info: 11 numbered figures + 3 real-audio clinic plots | [Back to Overview](00_overview.md)
