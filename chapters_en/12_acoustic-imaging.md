🌐 [简体中文](../chapters/12_acoustic-imaging.md) ｜ **English**

> **Chapter 12 · Extended Topic I (Acoustic Imaging)** | [Overview](00_overview.md) | Previous: [Chapter 11](11_selection-guide.md) | Next: [Chapter 13](13_distributed-enhancement.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m07)

---

## 12. Acoustic Imaging and Noise Source Diagnostics

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to acoustic cameras** should read the wind-tunnel hook and Figure 109 below, then follow Track 1 from `§12.1` to `§12.11` (skip `[★★ Advanced]` proofs on a first pass). **Array or DSP engineers** can jump straight to [§12.6](#sec-12-6) (exact near-field diagonal-removal compensation), [§12.7](#sec-12-7) (DAMAS–CMF equivalence), [§12.8](#sec-12-8) (CLEAN-SC and DR fixed-point loops), and [§12.11](#sec-12-11) (NAH and the method comparison table).
> - **Three Time Tiers**: **Skim 20 min** (study Figures 109, 163, and 217 plus the §12.11 selection table) | **Deep Read 60 min** (work the 2-mic, 2-node hand calculations and deconvolution chain) | **Hands-On 100 min** (run `chapter12_exercises` for all 18 items and audition the test WAVs).
> - **Cross-Chapter Baton**: Building on spatial spectra in [Chapter 4](04_doa-estimation.md) and scan weights in [Chapter 5](05_beamforming.md), this chapter turns microphone arrays from speech extractors into physical acoustic thermal cameras. It develops CSM construction, diagonal removal, DAMAS/CMF/CLEAN-SC deconvolution, and Nearfield Acoustic Holography. Next, [Chapter 13](13_distributed-enhancement.md) extends spatial covariance processing across bandwidth-limited wireless microphone networks.

Roll a test car into a wind tunnel at $120\,\mathrm{km/h}$ and a sharp whistle cuts into the cabin. A single microphone spectrum shows excess energy across $2\text{--}4\,\mathrm{kHz}$, yet it cannot separate the side mirror from the A-pillar seam or the door seal. This chapter shifts the microphone array from a speech-enhancement "shotgun mic" to an industrial **acoustic thermal camera**. Using inter-channel amplitude and phase differences, we map invisible sound onto physical **source-power distributions**, strip wide mainlobes and self-noise, and capture sub-wavelength detail in the near field.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~60 min)** | `§12.1` → `§12.2` → `§12.3` → `§12.4` → `§12.5` → `§12.6` → `§12.7` (matrix dictionary) → `§12.8` → `§12.9` → `§12.10` → `§12.11` (calibration, wind tunnels, NAH, and selection table) | Master the full chain: CSM → dirty map and PSF → diagonal removal (DR) → DAMAS / CMF / CLEAN-SC deconvolution → Nearfield Acoustic Holography (NAH), plus units and field troubleshooting |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§12.3` (Welch window energy and one-sided PSD), `§12.4` (Sarradj 3D steering formulations), `§12.5` (matrix splitting and NNLS), `§12.7` (DAMAS–CMF equivalence and $\ell_1$ budgets), `§12.8` (PSD proof and DR CLEAN-SC fixed point), `§12.9` (axial depth of field), `§12.11` (Functional Beamforming and 14 advanced methods) | Dive into mathematical equivalence, 3D depth bias, DR inner fixed-point iterations, and real-time acceleration limits |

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

#### Welch One-Sided Spectra and the Incoherent-Source Model `[★★ Advanced]`

For broadband signals, window each $N$-sample frame by a real window $v[n]$ with energy $U=\sum_{n=0}^{N-1}v[n]^2$, and compute the unnormalized FFT $\vec X[k,\ell]$. Over one-sided bins $0\le k\le \lfloor N/2\rfloor$, the one-sided cross-PSD $\mathbf S[k]$ ($\mathrm{Pa}^2/\mathrm{Hz}$) and per-bin mean-square CSM $\mathbf R_{\mathrm{bin}}[k]$ ($\mathrm{Pa}^2$) are:

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X[k,\ell]\vec X[k,\ell]^H,\\
\mathbf S[k]&=\frac{\varepsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

The one-sided folding factor $\varepsilon_k$ equals $2$ for interior positive bins ($1\le k < N/2$) to fold symmetric negative-frequency energy, and equals $1$ at DC ($k=0$) and Nyquist ($k=N/2$ for even $N$; see [E12-11](#e12-11)). By Parseval's theorem, summing the diagonal across all one-sided bins recovers the exact window-squared weighted time-domain mean-square power. Using $50\%\text{--}75\%$ overlap prevents transient bursts from vanishing at window edges.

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

Do not assume DAMAS fixed points equal scan-domain NNLS solutions. For $\vec b=[1,0]^\top$, DAMAS stops at $[1,0]^\top$ (scan residual $1/16$), whereas scan-domain NNLS lowers $q_1$ slightly to $[16/17,0]^\top$ (scan residual $1/17$). Section 12.7 reveals the exact convex objective that DAMAS minimizes. Figure 165 first pairs DAMAS convergence with the negative sidelobes caused by diagonal removal in §12.6.

![Figure 165: DAMAS non-negative deconvolution convergence and the physical origin of negative sidelobes under diagonal removal](../figures_en/fig165_damas_convergence_dr_lobes.png)

Figure 165 compares both mechanisms side by side:

- **Panel (a) DAMAS convergence**: The gray dashed **DAS dirty map** shows wide mainlobes and sidelobes. After **10 DAMAS iterations** (orange dash-dot), the main peaks narrow sharply. By **200 iterations** (green solid), sidelobes vanish and both peaks match the true blue-dot source powers.
- **Panel (b) Negative sidelobes from diagonal removal (DR)**: The blue dashed full-CSM scan stays non-negative everywhere with a raised self-noise floor. Zeroing the diagonal (red solid) destroys positive semidefiniteness, sharpening mainlobe contrast while letting sidelobe quadratic forms dip below zero (light-red shaded zones).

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

In the equal-amplitude far field, Eq. (12-16) reduces to $M/(M-1)$. Under unequal near-field amplitudes—such as $\vec a=[1,2]^\top$ (see [E12-06](#e12-06) and Fig. 64(b))—the diagonal carries $(1^4+2^4)/(1^2+2^2)^2 = 17/25 = 68\%$ of total power. Uncompensated DR drops the scan to $0.32$, and the naive far-field factor $2$ reaches only $0.64$ ($-36\%$ bias). Applying the exact factor $\gamma = 25/(25-17) = 25/8$ restores $1.00$ exactly. Remember that DR cannot cancel spatially correlated background noise (such as large-scale turbulence or reverberation), and DR scan maps must always pair with the DR PSF.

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

**10-Line Core NumPy Micro-Code (CSM → Optional DR → DAS Dirty Map → CLEAN-SC Peeling).** This self-contained routine packs the core pipeline of §§12.3–12.8 into ten readable lines (on Eq. (12-10), it returns dirty map `[1.0625, 0.5000]` and two-pass stripped powers):

```python
import numpy as np

def imaging_core(X, A, n_iter=2, phi=1.0, use_dr=False):
    # X: (M, L) single-bin STFT snapshots; A: (M, J) steering dictionary
    R = (X @ X.conj().T) / X.shape[1]                          # 1. Welch CSM
    W = A / np.sum(np.abs(A) ** 2, axis=0, keepdims=True)      # 2. Unit-gain weights w_i = a_i / ||a_i||^2
    if use_dr:                                                 # 3. Optional DR + exact Eq. (12-16) scaling
        R = R - np.diag(np.diag(R))
        norm2 = np.sum(np.abs(A) ** 2, axis=0)
        gamma = (norm2 ** 2) / (norm2 ** 2 - np.sum(np.abs(A) ** 4, axis=0))
        return np.real(np.einsum("mi,mn,ni->i", W.conj(), R, W)) * gamma, None
    dirty = np.real(np.einsum("mi,mn,ni->i", W.conj(), R, W))  # 4. DAS dirty map b_i = w_i^H R w_i
    D, clean = R.copy(), np.zeros(A.shape[1])                  # 5. Full-CSM CLEAN-SC iterative peeling
    for _ in range(n_iter):
        b = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W))
        p = int(np.argmax(b)); B = b[p]
        if B <= 0: break
        h = (D @ W[:, p]) / B
        D -= phi * B * np.outer(h, h.conj()); clean[p] += phi * B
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

If diagonal removal is applied first, **do not feed $\mathbf D_{\mathrm{trim}}$ straight into Eq. (12-25)**. Zeroing the diagonal discards the dominant source's auto-power entries. Instead, define the scaled weight $\vec w_{\mathrm{DR},p}=\sqrt{\gamma_p}\,\vec w_p$ and diagonal matrix $\mathbf D_{\vec h}=\operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$, run Sijtsma's inner fixed-point iteration to restore the missing auto-power, and subtract the hollow coherent matrix $\mathbf G_{\mathrm{sc,DR}}=B(\vec h\vec h^H-\mathbf D_{\vec h})$:

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

Because $\mathbf D_{\mathrm{trim}}$ is indefinite, DR CLEAN-SC loses the Eq. (12-26) PSD guarantee and stops as soon as the peak scan value satisfies $B\le 0$.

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

At $M_a=0.2$, downwind distance shrinks to $L/1.2$ while upwind stretches to $L/0.8$ ($50\%$ longer transit). Ignoring convection shifts side-mirror noise $\approx 0.2\,\mathrm{m}$ downstream. Open-jet tunnels further apply **Amiet's (1978)** thin shear-layer refraction via Fermat's principle. For spinning fan blades, **ROSI (Sijtsma et al. 2001)** resamples signals in the rotating frame using the retarded-time equation to remove Doppler smearing:

$$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.\tag{12-35}$$

3. **Spiral arrays, optical parallax, and ultrasonic leak detection**: Commercial cameras use **Underbrink logarithmic spirals** or golden-angle spirals to break periodic grating lobes. Lateral Rayleigh resolution for a filled disk and pinhole-camera homogeneous projection follow:

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D},\tag{12-36}$$

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j.\tag{12-37}$$

If the optical lens sits offset from the array center by baseline $b_{\mathrm{cam}}$ and scan depth $\hat z$ is misset, the overlay shifts by parallax $\Delta x_{\mathrm{par}} = b_{\mathrm{cam}}|1 - z/\hat z|$. Field units therefore favor coaxial center lenses paired with laser rangefinders. Ultrasonic leak and partial-discharge cameras ($20\text{--}100\,\mathrm{kHz}$) gain sharp spatial resolution from sub-centimeter wavelengths, yet require adding atmospheric absorption $10^{-\alpha_{\mathrm{air}}(f)r_{mj}/20}$ ($1\text{--}3\,\mathrm{dB/m}$ across $40\text{--}100\,\mathrm{kHz}$) to Eq. (12-2) along with irregular arrays and broadband averaging. Figure 166 summarizes all four field mechanisms.

![Figure 166: Industrial acoustic imaging physics covering golden-angle spirals, shear-layer refraction, optical parallax, and Functional Beamforming](../figures_en/fig166_spiral_shear_parallax_funcbf.png)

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

**3. Seven Core Methods Comparison and 14-Method Frontier Map**

| Core Method | Physical / Math Mechanism | Needs Theoretical PSF | Supports DR | Regional Power Conservation | Best Use and Primary Weakness |
|---|---|---|---|---|---|
| Conventional DAS (§12.4) | Per-node quadratic form $\vec w_i^H\hat{\mathbf R}\vec w_i$ | No | Yes (with Eq. (12-16)) | No (sidelobes double-count) | Fast, robust real-time screening; wide mainlobe and high sidelobes |
| DAMAS (§12.5) | Projected GS (full CSM equals CMF) | Yes | Yes (with DR PSF) | Conserved if matched and incoherent | Crisp sidelobe removal and exact units; slow on dense grids, mismatch-sensitive |
| Scan-domain NNLS (§12.5) | $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$ | Yes | Yes (keep negative scans) | Approximate if matched | Optimal scan residual; compresses CSM phase, differs from DAMAS |
| CMF (§12.7) | Matrix-domain $\|\sum q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$ | No | Yes (consistent DR) | Conserved without budget | Keeps full phase, adds noise/sparsity columns easily; heavy on large grids |
| CLEAN-SC (§12.8) | Peels peak-coherent rank-1 terms from CSM | No | Yes (Eq. (12-27) loop) | Approximate for isolated sources | Far faster than DAMAS, handles mild mismatch; merges coherent reflections |
| Functional BF (§12.11) | Scans $\mathbf R^{1/\nu}$, then raises to $\nu$ | No | **No** | No (nonlinear root) | Instant strong sidelobe suppression; underestimates off-grid weak sources as $\eta^\nu$ |
| NAH (§12.11) | Captures evanescent waves at $z<\lambda/2$, $k$-space inversion | No (holographic kernel) | Reference-dependent | Reconstructs surface pressure and velocity | Only method beating the $\lambda/2$ limit; needs dense ultra-close array and regularization |

Select frontier extensions by the dominant field challenge (benchmarked in [Merino-Martínez et al. 2019](https://doi.org/10.1007/s13272-019-00383-4)):

- **Real-time speedup**: Use DAMAS2, FFT-NNLS, or FFT-RL ($10^2\text{--}10^3\times$ faster via shift-invariant FFT), Orthogonal Beamforming (OBF), or neural imaging.
- **Coherent reflections and close sources**: Use DAMAS-C, CMF-C, HR-CLEAN-SC, or time-domain TIDY.
- **Directivity, rotation, and 3D panoramas**: Use SODIX, ROSI, Amiet shear-layer models, rigid-sphere SH-CBF (see [Chapter 14, §14.2](14_spatial-wearable-arrays.md#sec-14-2)), or NAH/SONAH.
- **Gridless or tuning-free recovery**: Use Atomic Norm Minimization (ANM) or Sparse Bayesian Learning (SBL).

**Three Mandatory Checks When Integrating Open-Source Libraries (e.g., [Acoular](https://github.com/acoular/acoular)):** First, verify CSM conjugation sign, one-sided folding $\varepsilon_k$ and $\Delta f$, diagonal removal `r_diag`, and Sarradj steering type. Second, confirm whether CLEAN-SC runs full-CSM Eq. (12-25) or DR Eq. (12-27), and verify CMF scales off-diagonals by $\sqrt{2}$ with no intercept. Third, remember that active-set NNLS reporting `unique=True` checks only the active support, not full-dictionary identifiability ([E12-16](#e12-16)).

<a name="sec-12-12"></a>

### 12.12 Companion Code and Synthetic Listening Audio

- **Pure-NumPy kernels and exercise runner**: Core code lives in the [acoustic imaging core](../codes/chapters/ch12/core/imaging.py) and [functional beamforming core](../codes/chapters/ch12/core/functional_beamforming.py). Run `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` from the repo root to verify all 18 exercises (`E12-01`–`E12-18`).
- **Deterministic dual-tone test WAVs** ($24\,\mathrm{kHz}$, verifying cross-block phase coding vs. coherence mismatch rather than wind-tunnel field audio): [Source 1](../codes/chapters/ch12/imaging_audio/source_1.wav) | [Source 2: Phase-Coded](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) | [Source 2: Coherent Control](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) | [2-Ch Array: Phase-Coded](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) | [2-Ch Array: Coherent Control](../codes/chapters/ch12/imaging_audio/array_coherent.wav). Full synthesis settings and library interface comparisons live in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch12/imaging_audio/MANIFEST.json).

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
- Sijtsma, P., Oerlemans, S., & Holthusen, H., *Location of Rotating Sources by Phased Array Measurements*, AIAA 2001-2167 (NLR-TP-2001-135), 2001: introduces retarded-time resampling de-Dopplerization for rotating-source imaging (ROSI).
- Dougherty, R. P., *Extensions of DAMAS and Benefits and Limitations of Deconvolution in Beamforming*, AIAA 2005-2961, 2005: introduces DAMAS2/DAMAS3 accelerated by shift-invariant PSF approximation and 2D FFT convolution.
- Ehrenfried, K. & Koop, L., *Comparison of Iterative Deconvolution Algorithms for the Mapping of Acoustic Sources*, *AIAA Journal* 45(7), 1584–1595, 2007: introduces and benchmarks fast shift-invariant 2D-FFT deconvolution methods including FFT-NNLS and Richardson–Lucy (FFT-RL).
- Merino-Martínez, R. et al., *A review of acoustic imaging methods using phased microphone arrays*, *CEAS Aeronautical Journal* 10(1), 197–230, 2019: comprehensive benchmark review of conventional beamforming, Sarradj I–IV, DAMAS/DAMAS2/FFT-NNLS, CLEAN-SC, HR-CLEAN-SC, CMF, Functional Beamforming, and benchmark array datasets B1–B12 ([DOI](https://doi.org/10.1007/s13272-019-00383-4)).
- Dougherty, R. P. & Podboy, G. G., *Improved Phased Array Imaging of a Model Jet*, AIAA 2009-3186, 2009: introduces time-domain cross-correlation deconvolution (TIDY) for broadband non-stationary jet noise.
- Humphreys, W. M. et al., *Evaluation of Methods for In-Situ Calibration of Field-Deployable Microphone Phased Arrays*, AIAA 2017-4176: §§II–IV distinguish bench absolute calibration from field check-source drift monitoring ([NASA report PDF](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)).
- Dougherty, R. P., *Functional Beamforming*, BeBeC-2014-01, 2014: introduces non-iterative sidelobe suppression via fractional CSM powers $\mathbf R^{1/\nu}$, analyzing single-source peak preservation and multi-source weak-source boundaries ([BeBeC paper](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)).
- Sijtsma, P. & Snellen, M., *High resolution CLEAN-SC*, BeBeC-2016-S1: §2.5 details mainlobe source-marker selection and peak re-scanning ([BeBeC paper](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf)).
- Funke, S., Dougherty, R. P., & Michel, U., *SODIX in comparison with various deconvolution methods*, BeBeC-2014-11: Eqs. (6)–(10) formulate directive source fitting with spatial/directional regularization ([DLR paper](https://elib.dlr.de/94587/1/BeBeC-2014-11_Funke_SODIX.pdf)).
- Maynard, J. D., Williams, E. G., & Lee, Y., *Nearfield acoustic holography: I. Theory of generalized holography and the development of NAH*, *J. Acoust. Soc. Am.* 78(4), 1985: §III analyzes propagating waves, evanescent-wave back-propagation, and sensor noise amplification ([DOI](https://doi.org/10.1121/1.392911)); comprehensive monograph in Williams, E. G., *Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*, Academic Press, 1999.
- Open-source implementations and interface checks: [Acoular official repository](https://github.com/acoular/acoular) and the [Frontier & Verification Manual (Chapter 12 acoustic imaging audits)](../codes/chapters/ch00/research_en/06_frontier_and_verification.md#ch12-imaging).

> **Cross-Chapter Baton**: Having turned wired phased arrays into calibrated acoustic thermal cameras, move on to [Chapter 13: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md) when sensors reside on separate wireless devices facing bandwidth caps and unsynchronized clocks.

---

> 📄 Page Info: 11 figures | [Back to Overview](00_overview.md)
