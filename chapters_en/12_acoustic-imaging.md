🌐 [简体中文](../chapters/12_acoustic-imaging.md) ｜ **English**

> **Chapter 12 · Extended Topic I (Acoustic Imaging)** | [Overview](00_overview.md) | Previous: [Chapter 11](11_selection-guide.md) | Next: [Chapter 13](13_distributed-enhancement.md) | Reference: [Appendix A](16_appendix-symbols-math.md) · [Appendix C](18_appendix-advanced-math.md)

---

## Chapter 12: Acoustic Imaging and Noise Source Diagnostics

> **Dual-Track Reading Guide**: Unmarked subsections form the core track—walking from propagation models and the CSM through conventional scanning, DAMAS/CMF/CLEAN-SC deconvolution, and field calibration. Subsections marked `[★★ Advanced]` or `[★★★ Specialized]` house Parseval proofs, Sarradj 3D bounds, matrix-splitting recursions, trace-cyclic equivalence, DR inner loops, Fresnel integrals, and the 14-method taxonomy; skip them on a first pass and return on demand.

<a name="sec-12-1"></a>

### 12.1 From "Where Is the Sound?" to "How Much Sound Did Each Region Contribute?"

#### What a Noise Map Answers

Roll a test car into an aeroacoustic wind tunnel at $120\,\mathrm{km/h}$ and a sharp whistle cuts into the cabin. A single exterior microphone spectrum reveals elevated energy across $2\text{–}4\,\mathrm{kHz}$, yet cannot tell whether the culprit is the side-mirror housing, the A-pillar seam, or the door weatherstrip.

Operating machinery similarly radiates bearing friction, cooling-fan noise, and housing vibration at once. With a synchronous microphone array, unequal path lengths from each spatial point to each sensor preserve position-specific amplitude ratios and phase differences across channels.

Acoustic imaging uses those spatial differences to estimate source contributions across a grid of candidate points and render them as a spatial energy map. Engineers use such noise maps to prioritize quiet-design treatments, measure radiation drops after redesigns, or detect weak sources hidden beneath strong sidelobes.

Always read an acoustic map alongside its propagation model. A bright spot may be a real radiator, or it may be a wall reflection, off-grid energy split across neighboring nodes, a depth-projection shift, or a sidelobe from channel mismatch. Spot sharpness alone never certifies accuracy.

#### Distinctions from Localization, Enhancement, and Semantic Imaging

Direction-of-Arrival (DOA) estimation in [Chapter 4](04_doa-estimation.md) finds angles or coordinates, while beamforming in [Chapter 5](05_beamforming.md) reconstructs an audible target waveform. If speech enhancement in Chapter 5 is like aiming a telephoto shotgun mic for live recording, acoustic imaging is like taking a long-exposure shot with an acoustic thermal camera.

Forming $\hat{\mathbf R}$ averages out instantaneous waveforms and absolute phases across frames, retaining only channel powers and relative phase statistics; each pixel represents the equivalent "bulb wattage" of that region rather than a playable audio stream. Acoustic imaging applies similar spatial weights to second-order statistics to estimate spatial source-power distributions:

| Task | Primary Output | What Validation Requires |
|---|---|---|
| DOA / Source localization | Direction angles or 3D spatial coordinates | Ground-truth geometric coordinates and angular/range error statistics |
| Beamforming speech enhancement | Time-domain waveform or short-time complex spectrum | Clean reference signal, target distortion metric, and residual-noise protocol |
| Noise-source imaging (this chapter) | Spatial source-strength map and regionally integrated quantities | Wave-propagation model, physical units, statistical coherence assumptions, and integration-zone boundaries |
| Semantic acoustic imaging | Sound event classes paired with spatial regions | Ground-truth class labels, spatial region annotations, and detection/segmentation scoring protocols |

Physical acoustic imaging inverts source strengths strictly from wave equations, with no semantic labels such as "fan" or "bearing." Overlaying a heatmap onto an optical photo aligns acoustic and pixel coordinates only; component diagnosis still needs shaft-order spectra, mechanical priors, or dedicated classifiers.

#### Method Names and Learning Progression

This chapter covers Cross-Spectral Matrix estimation, conventional scanning, Diagonal Removal, and three core deconvolution or matrix-fitting methods:

| Abbreviation | Full Term | Role in This Chapter |
|---|---|---|
| CSM | Cross-Spectral Matrix | Second-order statistical matrix collecting auto- and cross-power spectra across all microphone channels at a single frequency |
| PSF | Point Spread Function | Spatial scan response across the entire candidate grid induced by a single unit-strength point source |
| DR | Diagonal Removal | Zeroes the CSM main diagonal to strip uncorrelated channel self-noise, paired with consistent scan and PSF compensation |
| DAMAS | Deconvolution Approach for the Mapping of Acoustic Sources | Formulates the PSF linear system linking scan maps to source distributions and recovers source powers via coordinate-wise iteration with non-negativity projection |
| CMF | Covariance Matrix Fitting | Bypasses beamformed scan maps to fit individual entries of the observed CSM directly using a dictionary of non-negative source powers |
| CLEAN-SC | CLEAN based on Spatial Source Coherence | Extracts the rank-one component spatially coherent with the current scan peak directly from the observed CSM and strips it out iteratively |
| NNLS | Non-Negative Least Squares | Convex optimization framework minimizing squared residuals in either scan domain or matrix domain under non-negative source constraints |

We follow the physical signal chain step by step: build spherical-wave steering vectors for each grid node, form the Cross-Spectral Matrix (CSM), compute conventional scan maps to see how the Point Spread Function (PSF) creates mainlobes and sidelobes, and then examine DAMAS/NNLS, Diagonal Removal (DR), CMF, and CLEAN-SC. Figure 109 illustrates both the measurement geometry and the end-to-end processing chain.

![Figure 109: Acoustic camera scan-plane geometry and deconvolution imaging pipeline](../figures_en/fig109_acoustic_camera_pipeline.png)

Two visual takeaways anchor Figure 109 (the diagram writes $\mathbf C$ for the CSM and $\vec r_j$ for a scan grid node, corresponding to $\mathbf R$ and $\vec p_j$ in the equations below):

- **Panel (a) Scan-plane geometry**: A spiral microphone array lies on $z = 0$, facing a discretized focal scan grid at working distance $z_0$. Unequal path lengths from each grid node to the array sensors supply the amplitude–phase cues used for focusing.
- **Panel (b) Deconvolution imaging pipeline**: Multi-channel recordings form the CSM (with optional DR), and conventional delay-and-sum (DAS) scans a blurred dirty map $\vec b = \mathbf P\vec q$ with wide mainlobes and sidelobes. Deconvolution then splits into two distinct routes: **DAMAS** combines the dirty map with the theoretical PSF matrix $\mathbf P$ built from steering vectors, whereas **CLEAN-SC** bypasses theoretical $\mathbf P$ and strips spatially coherent components directly from the observed CSM around each dirty-map peak, recovering a clean spatial power map $\vec q$—a spatial energy distribution rather than an enhanced time-domain audio waveform.

#### Prerequisites and Notation in This Chapter

Review multi-channel phase conventions in [Chapter 2, §2.3](02_basics-signal-model.md#sec-2-3), aperture and calibration in [Chapter 3](03_array-geometry.md), and matched weights in [Chapter 5, §5.1](05_beamforming.md#sec-5-1). Vectorization, NNLS optimality, and Bessel/spherical harmonics live in [Appendix C](18_appendix-advanced-math.md) and [Appendix A, §16.3](16_appendix-symbols-math.md#sec-16-3).

Book-wide notation applies throughout: column vectors carry arrows ($\vec x$), matrices are bold upright ($\mathbf R$), transpose is $^\top$, and conjugate transpose is $^H$. We denote sensor count by $M$, grid nodes by $J$, snapshots by $L$, samples by $n$, frequency bins by $k$, and snapshots by $\ell$. Acoustic wavenumber is written $\kappa = 2\pi f / c$ ($\mathrm{rad/m}$) to avoid collision with bin index $k$.

Matrix symbols denote the propagation dictionary $\mathbf A \in \mathbb{C}^{M \times J}$, the PSF matrix $\mathbf P \in \mathbb{R}^{J \times J}$, and the observed CSM $\mathbf R \in \mathbb{C}^{M \times M}$. Note that $\mathbf P$ here represents the PSF matrix rather than the Kalman state-error covariance of [Chapter 9](09_source-tracking.md).

<a name="sec-12-2"></a>

### 12.2 Assigning Every Candidate Source a Propagation Model First

#### Multi-Source Observation at a Single Frequency

Fix one frequency bin $f_k$ and stack the $M$ microphone Fourier coefficients at snapshot $\ell$ into $\vec x_\ell \in \mathbb{C}^{M \times 1}$. Across $J$ candidate grid nodes, let $s_{j,\ell}$ be the complex source coefficient at node $j$ and $\vec a_j \in \mathbb{C}^{M \times 1}$ its propagation vector. By superposition with additive channel noise $\vec n_\ell$:

$$\begin{aligned}
\vec x_\ell&=\sum_{j=1}^{J}\vec a_j s_{j,\ell}+\vec n_\ell\\
&=\mathbf A\vec s_\ell+\vec n_\ell,\\
\mathbf A&=[\vec a_1,\ldots,\vec a_J].
\end{aligned}\tag{12-1}$$

Here $\vec s_\ell = [s_{1,\ell},\ldots,s_{J,\ell}]^\top \in \mathbb{C}^{J \times 1}$ collects all node coefficients, with $s_{j,\ell} = 0$ on silent nodes. Representing continuous surfaces by $J$ grid points is a discretization choice; off-grid mismatch when a real source falls between nodes is analyzed in §12.9.

Single-frequency sections below omit explicit argument $f_k$ for clarity: $\vec a_j$, $\vec w_i$, $\mathbf R$, and $q_j$ share one frequency bin unless noted otherwise. Section 12.10 explains how narrowband maps combine into octave or broadband levels.

#### Distance Attenuation and Sign Conventions of Phase

Machines under test often lie in the array near field, so waves experience noticeable spherical-spreading amplitude ratios as well as phase shifts. We assume a quiescent homogeneous free field, no occlusion, and isotropic monopole sources—picture a tiny pulsing balloon inflating and deflating uniformly to radiate equal spherical waves in every direction.

Denote microphone $m$ by $\vec r_m$, grid node $j$ by $\vec p_j$, and a common reference point by $\vec r_0$ (often the array center). With distances $r_{mj} = \|\vec p_j - \vec r_m\|$, $r_{0j} = \|\vec p_j - \vec r_0\|$, and path difference $\Delta r_{mj} = r_{mj} - r_{0j}$ (in $\mathrm{m}$), the $m$-th dimensionless steering entry is:

$$\begin{gathered}
\Delta r_{mj}=r_{mj}-r_{0j},\\
a_{mj}(f)=\frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa\Delta r_{mj}},\\
\kappa=\frac{2\pi f}{c}.
\end{gathered}\tag{12-2}$$

Why does reference distance $r_{0j}$ appear in the numerator while sensor distance $r_{mj}$ is in the denominator? Spherical spreading attenuates pressure as $1/r$: with source proportionality constant $C_j$, the complex pressures at $\vec r_0$ and at microphone $m$ are:

$$\begin{aligned}
s_j &= \frac{C_j}{r_{0j}}e^{-\mathrm{j}\kappa r_{0j}},\\
x_{mj} &= \frac{C_j}{r_{mj}}e^{-\mathrm{j}\kappa r_{mj}},\\
\frac{x_{mj}}{s_j} &= \frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa(r_{mj}-r_{0j})} = a_{mj}(f).
\end{aligned}$$

Dividing eliminates $C_j$ and gives $x_{mj} = a_{mj}(f)s_j$. Defining $s_j$ as the pressure that source $j$ alone would produce at $\vec r_0$, any sensor farther than $\vec r_0$ ($r_{mj} > r_{0j}$) receives weaker pressure ($r_{0j}/r_{mj} < 1$), any closer sensor receives stronger pressure, and at $\vec r_0$ the ratio equals $1$ ([Sarradj 2012, §2 Eqs. (1)–(4)](https://doi.org/10.1155/2012/292695)). Equation (12-2) requires $r_{mj} > 0$ and neglects occlusion, reflections, directivity, and mean flow.

Plug in two near-field microphones to ground Eq. (12-2) in numbers: at $c = 343\,\mathrm{m/s}$ and $f = 857.5\,\mathrm{Hz}$ ($\lambda = 0.40\,\mathrm{m}, \kappa = 5\pi\,\mathrm{rad/m}$), place reference distance $r_{0j} = 0.50\,\mathrm{m}$, closer Mic 1 at $r_{1j} = 0.40\,\mathrm{m}$ ($\Delta r_{1j} = -0.10\,\mathrm{m}$), and farther Mic 2 at $r_{2j} = 0.60\,\mathrm{m}$ ($\Delta r_{2j} = +0.10\,\mathrm{m}$):

$$\begin{aligned}
a_{1j}&=\frac{0.50}{0.40}e^{-\mathrm{j}5\pi(-0.10)}=1.25\,e^{+\mathrm{j}\pi/2}=+1.25\,\mathrm{j},\\
a_{2j}&=\frac{0.50}{0.60}e^{-\mathrm{j}5\pi(+0.10)}=\frac{5}{6}e^{-\mathrm{j}\pi/2}\approx -0.833\,\mathrm{j}.
\end{aligned}$$

In plain physical terms, Mic 1 sits $1/4$ wavelength closer than $\vec r_0$, so the wave arrives a quarter-cycle **early** ($+90^\circ$ lead, factor $+\mathrm{j}$) with $1.25\times$ stronger pressure; Mic 2 sits $1/4$ wavelength farther, so the wave arrives a quarter-cycle **late** ($-90^\circ$ lag, factor $-\mathrm{j}$) with pressure attenuated to $5/6 \approx 0.833\times$.

Check the exponential sign too: this book uses forward Fourier kernel $e^{-\mathrm{j}2\pi f t}$, so a delayed arrival ($\tau = \Delta r_{mj}/c > 0$) picks up negative phase $e^{-\mathrm{j}\kappa\Delta r_{mj}}$. Positive exponents in [Chapter 5](05_beamforming.md)'s far-field formula arise because upstream elements receive the wavefront earlier, giving $\Delta r_{mj} = -d\sin\theta < 0$ so two negatives cancel into $e^{-\mathrm{j}\kappa(-d\sin\theta)} = e^{+\mathrm{j}\kappa d\sin\theta}$, unifying near- and far-field conventions.

In our chapter-wide two-mic, two-node benchmark, Source 2 reaches Mic 2 **later** than Mic 1, carrying phase $e^{-\mathrm{j}2\pi/3}$. Conjugating $\vec a_j$ by mistake leaves magnitude-squared PSF entries unchanged on paper, yet flips all off-diagonal imaginary parts of the CSM and mirrors left and right on real Fast Fourier Transform (FFT) data. Keep propagation vectors, synthetic delays, and CSM conjugation locked to one convention.

#### The Reference Point Sets the Physical Scale of Source Quantities

Reference point $\vec r_0$ need not sit on a physical microphone. Choosing the array center compares contributions fairly from the array's vantage point, though edge nodes have larger $r_{0j}$ than center nodes. Because $\vec a_j$ absorbs the dimensionless distance ratio, inverted $s_j$ inherits the acoustic pressure dimension at $\vec r_0$, and mean-square power $q_j$ carries units $\mathrm{Pa}^2$ at $\vec r_0$.

Moving the reference from $\vec r_0$ to $\vec r_1$ cannot change the physical pressures $\vec a_j s_j$ arriving at the microphones. Whenever $\vec a'_j$ rescales with the new reference distance, true source coefficient $s'_j$ scales inversely so $\vec a'_j s'_j = \vec a_j s_j$ remains invariant. Exercise [E12-12](#e12-12) checks this scaling on 3D coordinates.

Other conventions are also common—such as surface volume velocity, unit-norm columns ($\|\tilde{\vec a}_j\|_2 = 1$), or free-field pressure normalized to $1\,\mathrm{m}$ from each source. All are mathematically valid, so confirm column scaling and convert explicitly before comparing "source power" across papers or tools.

<a name="sec-12-3"></a>

### 12.3 Forming the Cross-Spectral Matrix from Synchronous Recordings

#### What a Single Outer Product Contains

Instead of inverting source positions from one instantaneous frame, acoustic imaging accumulates frequency-domain second-order statistics in the Cross-Spectral Matrix (CSM). Following imaging notation, we write population second-moment matrix $\mathbf R$ (the spatial covariance $\mathbf R_{xx}$ of earlier chapters) and its $L$-snapshot sample average $\hat{\mathbf R}$:

$$\begin{aligned}
\mathbf R&=\mathbb{E}[\vec x\vec x^H],\\
\hat{\mathbf R}&=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{12-3}$$

Expanding the two-channel ($M = 2$) single-snapshot outer product $\vec x_\ell\vec x_\ell^H$ shows what it stores:

$$\vec x_\ell\vec x_\ell^H=
\begin{pmatrix}
|x_{1,\ell}|^2 & x_{1,\ell}x_{2,\ell}^*\\
x_{2,\ell}x_{1,\ell}^* & |x_{2,\ell}|^2
\end{pmatrix}.$$

Diagonal entries $|x_{1,\ell}|^2, |x_{2,\ell}|^2 \ge 0$ record channel auto-powers without absolute phase. Off-diagonal entries $x_{1,\ell}x_{2,\ell}^*$ and $x_{2,\ell}x_{1,\ell}^*$ are complex conjugates whose phase preserves inter-channel phase difference $\angle x_{1,\ell} - \angle x_{2,\ell}$. Think of the $M \times M$ CSM as a "microphone relationship table": diagonal cells log each mic's own loudness, while off-diagonal cells log pairwise loudness products and relative timing (phase lag). Using plain transpose $^\top$ instead of $^H$ turns phase differences into phase sums and destroys localization.

For any vector $\vec v \in \mathbb{C}^{M \times 1}$, factoring the quadratic form checks positive semidefiniteness:

$$\begin{aligned}
\vec v^H\vec x_\ell\vec x_\ell^H\vec v&=|\vec v^H\vec x_\ell|^2,\\
\vec v^H\hat{\mathbf R}\vec v
&=\frac{1}{L}\sum_{\ell=1}^{L}|\vec v^H\vec x_\ell|^2\ge 0.
\end{aligned}$$

Because every term is a squared modulus, keeping full diagonal and off-diagonal entries guarantees $\hat{\mathbf R}$ is Hermitian (conjugate-symmetric) positive semidefinite ($\hat{\mathbf R} \succeq 0$). Physically, positive semidefiniteness means pointing the beamformer in any direction with any weights $\vec v$ always produces non-negative power $\ge 0$. This holds purely by outer-product structure regardless of sample mean; centered covariance subtracts $\bar{\vec x}\bar{\vec x}^H$ (see [Appendix A, E16-02](16_appendix-symbols-math.md#e16-02)).

#### Peak Complex Amplitude Versus RMS Complex Coefficient

In sinusoidal test cases, a frequent bug is dropping the factor of $2$ between peak amplitude and root-mean-square (RMS) power. Consider an interior real sinusoid $x[n] = \operatorname{Re}\{z e^{\mathrm{j}\Omega_{\mathrm{d}} n}\}$ with digital angular frequency $\Omega_{\mathrm{d}} = 2\pi f / f_s \in (0,\pi)$ and peak complex phasor $z$.

Since cosine-squared averages to $1/2$ over integer cycles, the time-domain mean-square power is $|z|^2 / 2$. Defining RMS complex coefficient $\vec s_\ell = \vec z_\ell / \sqrt{2}$ (or dividing outer products by $2$) aligns CSM diagonals with time-domain mean-square power:

$$\begin{aligned}
\mathbf R_{\mathrm{tone}}
&=\frac{1}{2L}\sum_{\ell=1}^{L}\vec z_\ell\vec z_\ell^H\\
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec s_\ell\vec s_\ell^H.
\end{aligned}\tag{12-4}$$

Division by $2$ applies strictly to interior tones $f \in (0, f_s/2)$. For DC ($x[n] = A$) and even-length Nyquist ($x[n] = A(-1)^n$), every sample squared equals $A^2$, so mean-square power is $A^2$ directly. In our companion synthetic WAVs, peak amplitudes $0.2$ and $0.1$ correspond to mean-square powers $0.02$ and $0.005$.

#### FFT Windows, Frequency Spacing, and One-Sided Spectra [★★ Advanced]

For wideband recordings, multiply each $N$-sample frame by real window $v[n]$ ($n = 0,\ldots,N-1$) with energy $U = \sum_{n=0}^{N-1} v[n]^2$, then compute an unnormalized $N$-point FFT $\vec X_\ell[k]$. Figure 163 summarizes both Welch outer-product averaging and the diagonal anatomy of the resulting CSM.

![Figure 163: CSM Welch outer-product averaging pipeline and 8x8 diagonal self-noise versus off-diagonal phase anatomy](../figures_en/fig163_csm_welch_diagonal_anatomy.png)

Two visual takeaways anchor Figure 163:

- **Panel (a) Welch outer-product averaging**: $M$-channel waveforms are windowed into $50\%$-overlapped FFT frames whose rank-one outer products $\vec x_k\vec x_k^H$ average across $K$ snapshots, suppressing random cross-terms while splitting diagonal self-noise from inter-sensor phase differences.
- **Panel (b) $8 \times 8$ CSM anatomy**: Uncorrelated channel self-noise accumulates strictly along the red main diagonal ($m = n$, zeroed by DR in §12.6), while all spatial phase cues live intact in the blue off-diagonal blocks ($m \ne n$).

Over one-sided bins $0 \le k \le \lfloor N/2 \rfloor$, define one-sided Cross-Power Spectral Density (CPSD) $\mathbf S[k]$ and per-bin mean-square power $\mathbf R_{\mathrm{bin}}[k]$:

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X_\ell[k]\vec X_\ell[k]^H,\\
\mathbf S[k]&=\frac{\epsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

Reading Eq. (12-5) term by term clarifies why spectral units stay exact:

- **Raw bin average $\hat{\mathbf R}_X[k]$**: Averages outer products of $L$ unnormalized $N$-point FFT frames $\vec X_\ell[k]$, still carrying window and frame-length gains.
- **Density scaling $\dfrac{\epsilon_k}{f_s U}$**: Dividing by window energy $U$ removes window gain, $1/f_s$ converts frame energy to Power Spectral Density (PSD) per hertz, and one-sided factor $\epsilon_k = 2$ folds conjugate negative-frequency power for interior bins ($1 \le k < N/2$) while $\epsilon_k = 1$ at DC ($k = 0$) and even-$N$ Nyquist ($k = N/2$).
- **Per-bin power $\mathbf R_{\mathrm{bin}}[k] = \mathbf S[k]\Delta f$**: Multiplying by bin spacing $\Delta f = f_s / N$ cancels $f_s$ directly, giving $\mathbf R_{\mathrm{bin}}[k] = \frac{\epsilon_k}{NU}\hat{\mathbf R}_X[k]$. For pressure-calibrated data ($\mathrm{Pa}$), $\mathbf S[k]$ carries units $\mathrm{Pa}^2/\mathrm{Hz}$ and $\mathbf R_{\mathrm{bin}}[k]$ carries $\mathrm{Pa}^2$.

For a real sinusoid at an interior positive bin $k_0$, let $V[k]$ be the FFT of the real window $v[n]$ and let $S_1=V[0]$ be the window sum. Windowing $x[n]=A\cos(2\pi k_0n/N+\phi)$ gives $X[k_0]=\frac{A}{2}(e^{\mathrm{j}\phi}S_1+e^{-\mathrm{j}\phi}V[2k_0])$ at that bin.

If $S_1\ne0$ and $V[2k_0]=0$, $2|X[k_0]|/|S_1|$ gives $A$ exactly. If $|V[2k_0]|\ll |S_1|$, the negative-frequency contribution is small and the formula is approximate. At DC and the even-length Nyquist bin, the positive and negative frequency components coincide. Here $|X[k_0]|/|S_1|$ gives the sampled amplitude $|A\cos\phi|$. For example, a Nyquist-frequency cosine with phase $\phi=\pi/2$ produces all-zero samples, so its amplitude $A$ cannot be recovered. See [E02-16](02_basics-signal-model.md#e02-16).

For the density and per-bin power in Eq. (12-5), divide by the squared-window sum $U$. A tapered window spreads a tone over several bins. Summing all the bins recovers the window-weighted mean square exactly, as the Parseval relation below shows. [E12-11](#e12-11) works through a tone for which this sum also equals the unweighted mean square.

Summing diagonals across one-sided bins for channel $m$ verifies discrete Parseval consistency:

$$\begin{aligned}
\sum_{k=0}^{\lfloor N/2\rfloor}[\mathbf R_{\mathrm{bin}}[k]]_{mm}
&=\frac{1}{LU}\sum_{\ell=1}^{L}E_{m,\ell},\\
E_{m,\ell}&=\sum_{n=0}^{N-1}v[n]^2|x_{m,\ell}[n]|^2.
\end{aligned}$$

The right-hand side is the **window-squared-weighted mean-square value**. Under a rectangular window ($v[n] = 1, U = N$), it equals ordinary frame mean-square power, whereas tapered windows weight non-stationary transients unevenly.

A 4-point periodic Hann window $v = [0, 1/2, 1, 1/2]$ ($U = 3/2$) illustrates this directly: unit impulses at $n = 0$ and $n = 2$ both have unweighted frame power $1/4$, yet one-sided sums via Eq. (12-5) give $0$ and $1/(3/2) = 2/3$. The first impulse fell on a zero window edge, which is why $50\%$–$75\%$ overlap is standard for non-stationary signals.

For distinct channels $m \ne m'$, one-sided cross-spectra keep positive-frequency phases with generally nonzero imaginary parts. Taking the real part of the full-band one-sided sum recovers zero-lag real cross-correlation because conjugate negative-frequency imaginary parts cancel.

#### Where the Incoherent-Source Assumption Enters

Substituting $\vec x = \mathbf A\vec s + \vec n$ from Eq. (12-1) into $\mathbf R = \mathbb{E}[\vec x\vec x^H]$ introduces source–noise cross-terms $\mathbf A\mathbb{E}[\vec s\vec n^H]$ and $\mathbb{E}[\vec n\vec s^H]\mathbf A^H$. Under second-order orthogonality $\mathbb{E}[\vec s\vec n^H] = \mathbf 0$ (such as zero-mean uncorrelated signals), those cross-terms vanish:

$$\mathbf R - \mathbf R_{nn} = \mathbf A\mathbf R_{ss}\mathbf A^H,$$

where $\mathbf R_{ss} = \mathbb{E}[\vec s\vec s^H] \in \mathbb{C}^{J \times J}$ is the source CSM and $\mathbf R_{nn} = \mathbb{E}[\vec n\vec n^H]$ is the noise covariance. If both means are nonzero, zero centered covariance alone does not make uncentered cross-terms vanish.

Standard DAMAS and the covariance matrix fitting (CMF) model used here treat source powers as additive. This model assumes distinct sources are mutually **incoherent**, so $R_{ss,jh} = \mathbb{E}[s_j s_h^*] = 0$ for all $j \ne h$. Then $\mathbf R_{ss} = \operatorname{diag}(q_1,\ldots,q_J)$ is a real nonnegative diagonal matrix, and $\mathbf R$ is the sum of nonnegative rank-one terms and the noise term.

$$\begin{aligned}
\mathbf R&=\sum_{j=1}^{J}q_j\vec a_j\vec a_j^H+\mathbf R_{nn},\\
q_j&=\mathbb{E}[|s_j|^2]\ge 0.
\end{aligned}\tag{12-6}$$

When two radiators share a shaft excitation, or direct waves reflect off a rigid wall, expanding $\mathbf A\mathbf R_{ss}\mathbf A^H$ explicitly for two sources ($J = 2$) exposes the extra pair of complex interference matrices:

$$\mathbf A\mathbf R_{ss}\mathbf A^H = q_1\vec a_1\vec a_1^H + q_2\vec a_2\vec a_2^H + \underbrace{R_{ss,12}\vec a_1\vec a_2^H + R_{ss,12}^*\vec a_2\vec a_1^H}_{\text{inter-source interference (nonzero when coherent)}}.$$

Summing nonnegative independent point powers generally cannot capture these constructive and destructive cross-terms; conventional scan quadratic forms still evaluate beam power with them included (see [§12.9](#sec-12-9)).

Watch one subtle trap here: **time-domain orthogonality does not imply spectral incoherence**. Equal-frequency $\cos(\Omega_{\mathrm{d}} n)$ and $\sin(\Omega_{\mathrm{d}} n)$ have zero real inner product over full cycles, yet their complex phasors ($s_1 = 1, s_2 = -\mathrm{j}/2$) yield pure imaginary cross-spectrum $s_1 s_2^* = +\mathrm{j}/2 \ne 0$ ($100\%$ coherent), driving naive incoherent inversion to negative power $q_2 \approx -0.0964$ (full steps in [E12-03](#e12-03)).

Distinguish population incoherence from exact zero sample cross-spectra over finite snapshots as well. Truly independent random sources still show finite-sample cross-spectral fluctuations, and heavily overlapped Short-Time Fourier Transform (STFT) frames are not independent snapshots. Conversely, alternating inter-block phases in synthetic WAVs to zero the $20$-block average is a deterministic orthogonal code for isolating algebra, not proof of stochastic independence ([E12-03](#e12-03)).

<a name="sec-12-4"></a>

### 12.4 Why Scan Maps Exhibit Mainlobes and Sidelobes

#### From Complex Beam Output to the Scan Quadratic Form

Given observed CSM $\mathbf R$, we sweep across grid nodes $i = 1,\ldots,J$ like a searchlight. Applying spatial weight $\vec w_i \in \mathbb{C}^{M \times 1}$ gives complex output $y_i = \vec w_i^H\vec x$, with mean-square power $b_i$:

$$\begin{aligned}
b_i&=\mathbb{E}[|y_i|^2]\\
&=\mathbb{E}[(\vec w_i^H\vec x)(\vec x^H\vec w_i)]\\
&=\vec w_i^H\mathbb{E}[\vec x\vec x^H]\vec w_i\\
&=\vec w_i^H\mathbf R\vec w_i.
\end{aligned}\tag{12-7}$$

The product $(1 \times M)(M \times M)(M \times 1)$ gives a scalar. For a Hermitian cross-spectral matrix $\mathbf R$, the quadratic form $b_i$ equals its conjugate and is real. If its imaginary part exceeds roundoff at the scale of the matrix and weights, check conjugate symmetry and the conjugation of the weights. A full CSM is also positive semidefinite, acting as a built-in non-negativity safeguard so $b_i\ge 0$ in every direction; diagonal removal (§12.6) keeps Hermitian symmetry but strips positive diagonals and breaks that safeguard, letting scan values drop below zero.

To align scan output with reference-point source strength, this chapter defaults to **unit-matched-response weights**, ensuring unit noiseless readout for a unit source at node $i$:

$$\begin{aligned}
\vec w_i&=\frac{\vec a_i}{\vec a_i^H\vec a_i},\\
\vec w_i^H\vec a_i&=\frac{\vec a_i^H\vec a_i}{\vec a_i^H\vec a_i}=1.
\end{aligned}\tag{12-8}$$

Under Eq. (12-8), a single noiseless source of power $q_i$ at node $i$ ($\mathbf R = q_i\vec a_i\vec a_i^H$) reads $b_i = q_i|\vec w_i^H\vec a_i|^2 = q_i$ directly. In the equal-amplitude far field ($|a_{mi}| = 1$), $\vec a_i^H\vec a_i = M$ reduces Eq. (12-8) to Chapter 5's delay-and-sum weight $\vec a_i / M$.

Under spatially white sensor noise $\mathbf R_{nn} = \sigma^2\mathbf I$, the additive scan-floor bias at node $i$ equals $\sigma^2\|\vec w_i\|_2^2 = \sigma^2 / (\vec a_i^H\vec a_i)$—for instance, $\sigma^2 / 2$ on an equal-amplitude two-mic array.

#### The Full Map of One Unit Source Is the PSF

Why do two point sources create broad blobs and spurious sidelobes on a conventional map? Substituting incoherent CSM Eq. (12-6) into quadratic form Eq. (12-7) shows the exact linear mixing:

$$\begin{aligned}
b_i&=\vec w_i^H\mathbf R\vec w_i\\
&=\sum_{j=1}^J q_j(\vec w_i^H\vec a_j)(\vec a_j^H\vec w_i)+b_{n,i}\\
&=\sum_{j=1}^J q_j|\vec w_i^H\vec a_j|^2+b_{n,i},\\
P_{ij}&=|\vec w_i^H\vec a_j|^2,\qquad
b_{n,i}=\vec w_i^H\mathbf R_{nn}\vec w_i,\\
\vec b&=\mathbf P\vec q+\vec b_n.
\end{aligned}\tag{12-9}$$

Notice the two indices of $P_{ij} = |\vec w_i^H\vec a_j|^2$: column index $j$ is the **true source node**, and row index $i$ is the **observed scan node**. Placing a single unit noiseless source at node $j$ ($q_j = 1$) produces **Column $j$** of $\mathbf P$ across the entire grid—the Point Spread Function (PSF) of node $j$.

Reading across **Row $i$**, $b_i = \sum_{j=1}^J P_{ij} q_j + b_{n,i}$ shows how scan reading $i$ accumulates leaked energy from every active source on the grid.

Under Eq. (12-8) and full CSM, $P_{ii} = 1$ and $P_{ij} \ge 0$ everywhere. Finite aperture prevents steering vectors from being mutually orthogonal, generating a finite **mainlobe** and distant **sidelobes**. In the near field or at wide angles, PSF shape changes with source position $j$, so Eq. (12-9) is a general dense linear system rather than a shift-invariant 2D FFT convolution.

#### Complete Hand Calculation for Two Grid Points

To ground every symbol in exact arithmetic, we set up a two-node benchmark carried through the chapter: **inputs** use $M = 2$ microphones, $J = 2$ grid nodes, dimensionless steering vectors, matched weights, and incoherent true mean-square powers:

$$\begin{aligned}
\vec a_1&=\begin{pmatrix}1\\1\end{pmatrix},\qquad
\vec a_2=\begin{pmatrix}1\\e^{-\mathrm{j}2\pi/3}\end{pmatrix},\\
\vec w_i&=\frac{\vec a_i}{2}\quad(i=1,2),\qquad
\vec q=\begin{pmatrix}1\\1/4\end{pmatrix}.
\end{aligned}\tag{12-10}$$

**Intermediate steps**: Form complex spatial response matrix $\mathbf W^H\mathbf A$ with $\mathbf W = \mathbf A / 2$. Since $e^{-\mathrm{j}2\pi/3} = -1/2 - \mathrm{j}\sqrt{3}/2$, conjugate inner products give $\vec w_1^H\vec a_2 = \frac{1}{2}(1 + e^{-\mathrm{j}2\pi/3}) = \frac{1}{4} - \mathrm{j}\frac{\sqrt{3}}{4}$ and $\vec w_2^H\vec a_1 = (\vec w_1^H\vec a_2)^* = \frac{1}{4} + \mathrm{j}\frac{\sqrt{3}}{4}$:

$$\mathbf W^H\mathbf A =
\begin{pmatrix}
1 & 1/4 - \mathrm{j}\sqrt{3}/4 \\
1/4 + \mathrm{j}\sqrt{3}/4 & 1
\end{pmatrix}.$$

Taking the **entry-wise squared modulus** (Hadamard squared magnitude, not matrix multiplication $(\mathbf W^H\mathbf A)^2$) gives $P_{12} = P_{21} = (1/4)^2 + (\sqrt{3}/4)^2 = 1/16 + 3/16 = 1/4$. With zero sensor noise ($\vec b_n = \vec 0$), the **exact result** is:

$$\begin{aligned}
\mathbf P&=\begin{pmatrix}1&1/4\\1/4&1\end{pmatrix},\\
\vec b&=\mathbf P\vec q
=\begin{pmatrix}1\times 1 + \frac{1}{4}\times\frac{1}{4}\\
\frac{1}{4}\times 1 + 1\times\frac{1}{4}\end{pmatrix}
=\begin{pmatrix}17/16\\1/2\end{pmatrix}.
\end{aligned}\tag{12-11}$$

**Takeaway**: Comparing true $\vec q = [1, 0.25]^\top$ against scan $\vec b = [17/16, 1/2]^\top = [1.0625, 0.5]^\top$, Node 1 inflates by $1/16$ from Source 2's leakage, while Node 2 doubles because strong Source 1 leaks $\frac{1}{4}\times 1 = 0.25$ right on top of Node 2's own $0.25$.

Summing raw scan pixels gives $25/16 = 1.5625$, overestimating true total power $1.25$ by $25\%$ purely from double-counting overlapping beams.

**Validity boundary**: This two-mic, two-node benchmark isolates incoherent deconvolution algebra assuming mutually incoherent, on-grid sources and exact steering vectors.

![Figure 62: Point spread functions and 2D conventional beamforming scan](../figures_en/fig62_imaging_psf.png)

Figure 62 pairs our two-node hand calculation with a 2D near-field benchmark to clarify how true sources, single-source PSFs, and conventional scans relate (normalized to common reference strength):

- **Panel (a) Array and source-plane geometry**: Blue dots mark an $8$-mic circular ring of radius $0.2\,\mathrm{m}$ on $z = 0$ with reference origin at the black cross; the dashed box outlines the $21 \times 21 = 441$-node scan grid at $z = 0.6\,\mathrm{m}$ (step $0.03\,\mathrm{m}$), with red stars at strong left source $(-0.15, 0, 0.6)\,\mathrm{m}$ ($1.0$) and weak right source $(0.15, 0, 0.6)\,\mathrm{m}$ ($0.25$).
- **Panel (b) Two-node PSF coupling matrix**: Heatmap of Eq. (12-11) (column $j$ = source node, row $i$ = scan node), showing unit diagonals $1.00$ and cross-sidelobe leakage $0.25$.
- **Panel (c) 2D strong-source PSF**: Normalized $441$-node response at $4\,\mathrm{kHz}$ ($c = 343\,\mathrm{m/s}$) with only the left source active. Response equals $1$ at the left cross, while curved sidelobe arcs lift the right cross (weak-source site) to $\approx 0.255$.
- **Panel (d) Two-source conventional scan**: Activating both incoherent sources adds Source 1's sloped sidelobe skirt to Source 2's mainlobe, pushing the weak local peak (yellow $\times$) outward by one grid step ($30\,\mathrm{mm}$, to $x = 0.18\,\mathrm{m}$)—showing scan peaks can drift even for on-grid sources ([E12-05](#e12-05)).

How do propagation errors or source coherence degrade both conventional scanning and non-negative deconvolution? Figure 164 isolates those mismatch mechanisms side by side.

![Figure 164: Propagation and sensor-position mismatch effects on conventional scan mainlobes and two-node non-negative inversion](../figures_en/fig164_imaging_model_mismatch.png)

Inspecting Figure 164 highlights two practical failure signatures:

- **Panel (a) Propagation and sensor mismatch on conventional scanning**: Along a horizontal slice at $z = 35\,\mathrm{cm}$, matched near-field spherical weights (solid blue) lock onto the true peaks, whereas far-field plane-wave mismatch (dashed red) or $\pm 12\,\mathrm{mm}$ sensor position errors (dash-dot orange) depress mainlobe peaks and shift apparent source locations.
- **Panel (b) Two-node non-negative inversion bias**: Against ground truth $[1.00, 0.25]$, exact matching recovers $[1.00, 0.25]$ cleanly; $22^\circ$ phase mismatch biases the estimates to $[0.88, 0.45]$, and fully coherent sources inflate them to $[1.20, 0.45]$ (§12.9 and [E12-04](#e12-04)).

#### Unit Matched Response Does Not Guarantee Unbiased 3D Depth Peaks [★★ Advanced]

On Figure 62's fixed 2D scan plane, Eq. (12-8) aligns phases and delivers unit gain at true location $\vec p_j$. Extending scanning to an unknown-depth 3D grid raises a subtler question: does the 3D maximum still peak at $\vec p_j$? Under near-field spherical spreading, the answer is no.

Under reference-normalized Eq. (12-2) with $\vec r_0$ at the array center, changing scan depth $z$ alters both phase and amplitude ratio $r_{0i}/r_{mi}$. For a planar array on $z = 0$ with sensor radii $\rho_m = \|\vec r_m - \vec r_0\|_2$ scanning on-axis point $(0, 0, z)$, $|a_{mi}|^2 = z^2 / (z^2 + \rho_m^2)$, so squared steering norm grows monotonically with depth:

$$\frac{\mathrm{d}}{\mathrm{d}z}\|\vec a_i\|_2^2
=\sum_{m=1}^{M}\frac{2z\rho_m^2}{(z^2+\rho_m^2)^2}>0.$$

As $z$ increases, $\|\vec a_i\|_2$ approaches $\sqrt{M}$; scanning shallower ($z \downarrow$) shrinks $\|\vec a_i\|_2$ toward $0$. Picture turning up an "amplifier knob" as the scan sweeps closer: weight norm $\|\vec w_i^{\mathrm{III}}\|_2 = 1/\|\vec a_i\|_2$ (and $r_{mi}/r_{0i}$ in Formulation II) grows at shallow depths, lifting shallow readings into a false peak and pulling 3D peaks **closer to the array**. By contrast, Formulation IV locks weight norm to the constant $1/\sqrt{M}$ (fixing the knob everywhere) so phase alignment alone picks the unbiased peak, trading away direct level calibration. Conversely, an unnormalized Green's function $1/r_{mi}$ shrinks with depth and pulls peaks deeper.

Sarradj compared four standard steering formulations for 3D mapping ([Sarradj 2012, §§2.1–2.5 & Table 1](https://doi.org/10.1155/2012/292695); matching Acoular's `steer_type` names), trading off Signal-to-Noise Ratio (SNR), White Noise Gain (WNG), peak position, and level accuracy:

| Formulation & Acoular Name | Exact Steering-Weight Expression | Noiseless Single-Source 3D Peak | Source-Strength Reading at True Location | Far-Field Equal-Amplitude Limit ($\lvert a_{mi}\rvert=1$) |
|---|---|---|---|---|
| Formulation I (`classic`) | $w_{mi}^{\mathrm{I}} = \dfrac{1}{M}\dfrac{a_{mi}}{\lvert a_{mi}\rvert}$<br>$= \dfrac{1}{M}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | **Unbiased** (equal-weight, lower SNR than IV) | Biased (equals $\frac{q_j}{M^2}(\sum_m \frac{r_{0j}}{r_{mj}})^2$) | $\vec a_i / M$ |
| Formulation II (`inverse`) | $w_{mi}^{\mathrm{II}} = \dfrac{1}{M}\dfrac{1}{a_{mi}^*}$<br>$= \dfrac{1}{M}\dfrac{r_{mi}}{r_{0i}}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | Biased | Unbiased ($\vec w_i^H\vec a_i=1$) | $\vec a_i / M$ |
| Formulation III (`true level`, Eq. (12-8)) | $\vec w_i^{\mathrm{III}} = \dfrac{\vec a_i}{\|\vec a_i\|_2^2}$ | Biased | Unbiased (and WNG-optimal) | $\vec a_i / M$ |
| Formulation IV (`true location`) | $\vec w_i^{\mathrm{IV}} = \dfrac{\vec a_i}{\sqrt{M}\|\vec a_i\|_2}$ | **Unbiased** ($1/r$-matched, higher SNR than I) | Biased (equals $\frac{\|\vec a_j\|_2^2}{M}q_j$) | $\vec a_i / M$ |

For noiseless single source $\mathbf R = q_j\vec a_j\vec a_j^H$, both Formulation I and Formulation IV achieve their upper bounds at the true location (steering-equivalent ambiguous points can share the maximum). For Formulation I, the triangle inequality gives:

$$\begin{aligned}
b_i^{\mathrm{I}}
&=\frac{q_j}{M^2}\left|\sum_{m=1}^{M}\frac{r_{0j}}{r_{mj}}
e^{\mathrm{j}\kappa(\Delta r_{mi}-\Delta r_{mj})}\right|^2\\
&\le\frac{q_j}{M^2}\left(\sum_{m=1}^{M}\frac{r_{0j}}{r_{mj}}\right)^2.
\end{aligned}$$

Because $r_{0j}/r_{mj} > 0$ does not depend on scan node $i$, equality holds whenever all phases align (and likewise under diagonal removal). Compared with IV, Formulation I omits $1/r$ amplitude weighting, giving lower white-noise SNR and WNG rather than noiseless localization bias.

In Formulation IV, the $\sqrt{M}$ denominator fixes weight norm to $\|\vec w_i^{\mathrm{IV}}\|_2 = 1/\sqrt{M}$. By Cauchy–Schwarz:

$$b_i^{\mathrm{IV}} = \frac{q_j}{M}\frac{|\vec a_i^H\vec a_j|^2}{\|\vec a_i\|_2^2} \le \frac{\|\vec a_j\|_2^2}{M}q_j,$$

with equality when $\vec a_i$ is collinear with $\vec a_j$. In the far field ($|a_{mi}|=1, \|\vec a_i\|_2=\sqrt{M}$), factor $1/\sqrt{M}$ returns $\vec w_i^{\mathrm{IV}}$ to $\vec a_i/M$ and restores $q_j$; dropping $1/\sqrt{M}$ would inflate far-field power $M$-fold. No fixed conventional formulation simultaneously guarantees unbiased 3D peak depth and unbiased source strength.

For quasi-planar machinery, engineers lock a 2D scan grid onto the known radiating surface via laser rangefinding or Computer-Aided Design (CAD) geometry, letting Eq. (12-8) preserve both lateral localization and source scale. Unknown-depth 3D scans require explicit evaluation of depth bias.

<a name="sec-12-5"></a>

### 12.5 Learning DAMAS and NNLS from the PSF System

#### Why Non-Negative Deconvolution Is Needed

With PSF matrix $\mathbf P$ and scan map $\vec b$ in hand, our goal is inverting for true source powers $\vec q$. Splitting row $i$ of noiseless $\mathbf P\vec q = \vec b$ into self-response and cross-node leakage gives:

$$\begin{aligned}
P_{ii}q_i+\sum_{j\ne i}P_{ij}q_j&=b_i,\\
q_i&=\frac{b_i-\sum_{j\ne i}P_{ij}q_j}{P_{ii}}.
\end{aligned}$$

On well-conditioned $2 \times 2$ benchmark Eq. (12-11), $\mathbf P^{-1}\vec b = [1, 1/4]^\top$ directly. On real grids, unconstrained inversion hits two obstacles immediately.

First, candidate counts $J$ reach hundreds or thousands (e.g., $J = 441$ in Fig. 62), while an $M$-mic CSM holds at most $M^2$ real linearly independent degrees of freedom; when $J \gg M^2$, $\mathbf P$ is severely rank-deficient.

Second, closely spaced grid columns are nearly collinear, making $\mathbf P$ ill-conditioned. Tiny statistical fluctuations explode into alternating positive–negative oscillations, assigning physically impossible **negative source powers** to fit $\vec b$.

By Eq. (12-6), independent mean-square source power $q_j = \mathbb{E}[|s_j|^2]$ is non-negative physically. Brooks and Humphreys's DAMAS algorithm pairs the row rearrangement above with **non-negativity projection**, suppressing oscillations and stripping sidelobes ([Brooks & Humphreys 2004, Eqs. (18), (23), (24)](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf)).

#### One Original DAMAS Iteration Comprises Two Sweep Directions

Starting from $\vec q^{(0)} = \vec 0$, DAMAS updates coordinates sequentially. In one forward sweep $i = 1 \to J$, updating coordinate $i$ uses the freshest available estimates $\tilde q_j$: updated values for $j < i$ and previous-sweep values for $j > i$:

$$\tilde q_j=
\begin{cases}
q_j^{\mathrm{new}},&j<i,\\
q_j^{\mathrm{old}},&j>i.
\end{cases}$$

Subtracting cross-node leakage from $b_i$ gives net residual $t_i$, which is divided by $P_{ii}$ and clamped at zero:

$$\begin{aligned}
t_i&=b_i-\sum_{j\ne i}P_{ij}\tilde q_j,\\
q_i&\leftarrow\max\left\{0,\frac{t_i}{P_{ii}}\right\}.
\end{aligned}\tag{12-12}$$

This immediate in-place update is projected Gauss–Seidel (GS) iteration.

Watch sweep conventions in open-source code: to avoid directional bias from grid ordering, Brooks and Humphreys define **one full DAMAS iteration as a forward sweep ($1 \to J$) followed immediately by a reverse sweep ($J \to 1$)**. A single $1 \to J$ pass should be labeled a "forward sweep" rather than conflated with a bidirectional iteration; our numerical kernel logs both.

#### Intermediate Numbers Across Three Forward Sweeps

Substituting Eq. (12-11) ($P_{11} = P_{22} = 1$, $P_{12} = P_{21} = 1/4$, $\vec b = [17/16, 1/2]^\top$) into Eq. (12-12) across three forward sweeps illustrates sidelobe removal step by step:

- **Forward Sweep 1**: From $q_1^{(0)} = q_2^{(0)} = 0$, Node 1 updates to $q_1^{(1)} = 17/16$; plugging that into Node 2 yields $t_2 = 1/2 - \frac{1}{4}\times\frac{17}{16} = 15/64 > 0$, so $q_2^{(1)} = 15/64$.
- **Forward Sweep 2**: Using $q_2^{(1)} = 15/64$ refines Node 1 to $q_1^{(2)} = 17/16 - \frac{15}{256} = 257/256$; using $q_1^{(2)}$ refines Node 2 to $q_2^{(2)} = 1/2 - \frac{257}{1024} = 255/1024$.
- **Forward Sweep 3**: Likewise $q_1^{(3)} = 17/16 - \frac{255}{4096} = 4097/4096$, and $q_2^{(3)} = 1/2 - \frac{4097}{16384} = 4095/16384$.

| Forward Sweep Count | $q_1$ | $q_2$ |
|---|---:|---:|
| 1 | $17/16 = 1.0625$ | $15/64 = 0.234375$ |
| 2 | $257/256 = 1.00390625$ | $255/1024 = 0.2490234375$ |
| 3 | $4097/4096 \approx 1.00024414$ | $4095/16384 \approx 0.24993896$ |

Within three sweeps, estimates approach $[1, 0.25]^\top$ to within $3 \times 10^{-4}$. Why does this two-node model converge rapidly whereas closely spaced grids stall DAMAS?

**[★★ Advanced] Two-Node Error Recursion and Matrix-Splitting Convergence**: A two-node splitting derivation makes the contraction factor transparent. Recall the matched weights $\vec w_i = \vec a_i / \|\vec a_i\|_2^2$ (Eq. (12-8)) and PSF entries $P_{ij} = |\vec w_i^H\vec a_j|^2$ (Eq. (12-9)), and define the normalized steering-vector power correlation $\rho_{12} = \frac{|\vec a_1^H\vec a_2|^2}{\|\vec a_1\|_2^2\|\vec a_2\|_2^2} \in [0, 1]$, which measures the squared cosine between $\vec a_1$ and $\vec a_2$ in $\mathbb{C}^M$.

Physically, Gauss–Seidel strips neighbor leakage one node at a time: updating Node 1 subtracts Node 2's residual error weighted by $P_{12}$ and flips its sign, and updating Node 2 immediately bounces that error back through $P_{21}$. As the two mainlobes overlap more tightly ($\rho_{12} \to 1$), nearly all of each sweep's error rebounds, slowing convergence sharply.

To derive the exact error recursion, let the true positive powers satisfy $P_{11}q_1^\star + P_{12}q_2^\star = b_1$ and $P_{21}q_1^\star + P_{22}q_2^\star = b_2$, with iterates remaining strictly positive (no zero-clamping). Writing sweep-$t$ errors $\epsilon_i^{(t)} = q_i^{(t)} - q_i^\star$ ($i = 1, 2$) and subtracting the true equations from Eq. (12-12) yields a two-line recursion:

$$\begin{aligned}
\epsilon_1^{(t+1)} &= -\frac{P_{12}}{P_{11}}\,\epsilon_2^{(t)},\\
\epsilon_2^{(t+1)} &= -\frac{P_{21}}{P_{22}}\,\epsilon_1^{(t+1)}
= \frac{P_{12}P_{21}}{P_{11}P_{22}}\,\epsilon_2^{(t)}.
\end{aligned}$$

In Gauss–Seidel splitting $\mathbf P = \mathbf L + \mathbf U$, writing lower-triangular $\mathbf L = \begin{pmatrix}P_{11} & 0\\ P_{21} & P_{22}\end{pmatrix}$ and strictly upper $\mathbf U = \begin{pmatrix}0 & P_{12}\\ 0 & 0\end{pmatrix}$ gives the unconstrained $2 \times 2$ iteration matrix and its sole nonzero eigenvalue (contraction factor $\rho_{\mathrm{GS}}$):

$$-\mathbf L^{-1}\mathbf U=
\begin{pmatrix}
0 & -P_{12}/P_{11}\\
0 & P_{12}P_{21}/(P_{11}P_{22})
\end{pmatrix},\qquad
\rho_{\mathrm{GS}} = \frac{P_{12}P_{21}}{P_{11}P_{22}}.$$

Substitute matched weights $P_{11} = P_{22} = 1$, $P_{12} = |\vec a_1^H\vec a_2|^2 / \|\vec a_1\|_2^4$, and $P_{21} = |\vec a_1^H\vec a_2|^2 / \|\vec a_2\|_2^4$. Even when near-field column norms differ ($\|\vec a_1\|_2 \ne \|\vec a_2\|_2$, making $\mathbf P$ asymmetric with $P_{12} \ne P_{21}$), unequal norm ratios cancel identically in the product $P_{12}P_{21}$:

$$\rho_{\mathrm{GS}}
= \frac{|\vec a_1^H\vec a_2|^4}{\|\vec a_1\|_2^4\|\vec a_2\|_2^4}
= \left(\frac{|\vec a_1^H\vec a_2|^2}{\|\vec a_1\|_2^2\|\vec a_2\|_2^2}\right)^2
= \rho_{12}^2.$$

Intuitively, error passing from Node 2 to Node 1 scales once by $P_{12}/P_{11}$ and rebounding back to Node 2 scales a second time by $P_{21}/P_{22}$—a round trip multiplying twice to produce the squared contraction factor $\rho_{12}^2$. In terms of the rank-one templates $\vec h_i = \operatorname{vec}(\vec a_i\vec a_i^H)$ in §12.7, this reads $\rho_{\mathrm{GS}} = |\vec h_1^H\vec h_2|^2 / (\|\vec h_1\|_2^2\|\vec h_2\|_2^2)$, simplifying to $P_{12}^2$ only when $\|\vec a_1\|_2 = \|\vec a_2\|_2$.

Checking this formula on equal-norm benchmark Eq. (12-11), $\rho_{12} = 1/4$ gives $\rho_{\mathrm{GS}} = (1/4)^2 = 1/16$, shrinking $\epsilon_2^{(0)} = -1/4$ to $-1/64$, $-1/1024$, and $-1/16384$ exactly as tabulated above.

Check unequal near-field scaling by doubling $\vec a_2$ ([E12-15](#e12-15)): $P_{12} = 1$ and $P_{21} = 1/16$, yet exact $\rho_{\mathrm{GS}} = 1 \times (1/16) = 1/16$ still converges cleanly rather than stalling. Conversely, raising steering overlap to $\rho_{12} = 0.99$ pushes $\rho_{\mathrm{GS}}$ to $0.99^2 = 0.9801$ and slows convergence sharply ([E12-02](#e12-02)).

This linear recursion holds for unconstrained interior iterates on $J = 2$. On general rank-deficient grids ($J > M^2$) with non-negativity clamping, Chardon et al.'s (2021) equivalence proved in §12.7 guarantees that positive $G_{ii} = \|\vec a_i\|_2^4 > 0$ keep each unrelaxed step decreasing the convex full-CSM objective $F(\vec q)$. Track iteration count, step norm, and residual norm jointly.

#### Scan-Domain NNLS Minimizes a Different Objective [★★ Advanced]

When noise or mismatch prevents exact $\mathbf P\vec q = \vec b$, a direct convex formulation is **scan-domain Non-Negative Least Squares (NNLS)**, minimizing squared scan residual explicitly:

$$\min_{\vec q\ge 0}\;\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2.
\tag{12-13}$$

Write objective gradient $\vec u = \mathbf P^\top(\mathbf P\vec q - \vec b)$. Visualizing an upward 1D parabola against left wall $q_i \ge 0$ clarifies its Karush–Kuhn–Tucker (KKT) optimality conditions ([Appendix C, §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)):

- **Case 1 (Interior minimum, $q_i > 0$)**: Perturbations left and right are both feasible, so slope must vanish: $u_i = 0$.
- **Case 2 (Boundary lock, $q_i = 0$)**: Only rightward steps ($q_i > 0$) are feasible; cost cannot drop moving right, so slope must satisfy $u_i \ge 0$.

Combining both cases gives primal non-negativity, dual gradient non-negativity, and complementary slackness:

$$\begin{gathered}
\vec q\ge 0,\qquad \vec u\ge 0,\\
q_i u_i=0\quad\text{for each }i=1,\ldots,J.
\end{gathered}\tag{12-14}$$

Projected GS in DAMAS does *not* solve scan-domain NNLS Eq. (12-13). Keep $\mathbf P$ from Eq. (12-11) and set $\vec b = [1, 0]^\top$: starting at zero, Eq. (12-12) yields $q_1 = 1, q_2 = \max(0, -1/4) = 0$ and stays parked at $[1, 0]^\top$ with scan residual $1/16 \approx 0.0625$.

By contrast, scan-domain NNLS under Eq. (12-14) trims $q_1$ slightly to reduce leakage at Node 2, attaining its minimum at $[16/17, 0]^\top$ with smaller scan residual $1/17 \approx 0.0588$. Section 12.7 derives the exact full-CSM convex objective minimized by DAMAS fixed points and compares both contours visually.

Figure 165 visualizes both DAMAS iterative focusing and the negative-sidelobe mechanism of Diagonal Removal introduced next.

![Figure 165: DAMAS Gauss-Seidel non-negative convergence and Diagonal Removal negative sidelobes](../figures_en/fig165_damas_convergence_dr_lobes.png)

Two core mechanisms stand out in Figure 165:

- **Panel (a) DAMAS iterative convergence**: Iteration $0$ (dashed gray) shows the wide PSF-blurred scan; $10$ Gauss–Seidel passes (dash-dot orange) tighten both peaks; by $200$ passes (solid green), sidelobes vanish and both sharp spikes match the true powers (blue dots).
- **Panel (b) Why DR produces negative sidelobes**: The full CSM scan (dashed blue) stays strictly non-negative above a self-noise floor, whereas removing positive diagonal entries makes the matrix indefinite and pushes the DR sidelobe skirt below zero (solid red, shaded pink).

<a name="sec-12-6"></a>

### 12.6 Diagonal Removal: One Contamination Less, Part of the Target Less Too

#### Diagonal Entries Carry Both Target Auto-Power and Channel Self-Noise

In wind tunnels or high-speed flows, turbulent boundary layers over microphone windscreens induce strong local self-noise. When sensor spacing exceeds turbulence correlation length, windscreen self-noise and preamplifier thermal noise are approximately uncorrelated across channels.

In the infinite-snapshot limit, uncorrelated noise covariance $\mathbf R_{nn} = \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ lies strictly on the CSM main diagonal while off-diagonal cross-spectra stay clean. **Diagonal Removal (DR)** zeroes the main diagonal of $\mathbf R$ directly:

$$\begin{gathered}
\mathbf D_R=\operatorname{diag}(R_{11},\ldots,R_{MM}),\\
\mathbf R_{\mathrm{trim}}=\mathbf R-\mathbf D_R.
\end{gathered}\tag{12-15}$$

Here $\operatorname{diag}(\cdot)$ on a square matrix extracts its diagonal, distinct from $\operatorname{diag}(\vec q)$ building a diagonal matrix from a vector.

This comes with a clear trade-off: diagonal entry $R_{mm} = \sum_{j=1}^J q_j|a_{mj}|^2 + \sigma_m^2$ also carries **target auto-power**, so zeroing it discards $M$ auto-power equations. Moreover, finite-snapshot cross-spectra of uncorrelated noise never vanish identically, and large-scale correlated flow turbulence still leaks into off-diagonal entries.

Once diagonal removal is applied to $\mathbf R$, scan compensation and the deconvolution PSF matrix must both switch to the matching diagonal-removed operator rather than pairing a DR scan with a full-CSM PSF ([Brooks & Humphreys 2004, Eqs. (17), (20), (21)](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf), where DR PSF off-diagonals can turn negative).

#### Why Negative Scan Values Appear

Enabling DR often yields negative numbers in the scan array. A minimal $2 \times 2$ toy example shows why: apply anti-phase weight $\vec w = [1/2, -1/2]^\top$ to zero-diagonal matrix $\mathbf R_{\mathrm{trim}}$ with off-diagonals $1/2$:

$$\begin{aligned}
\mathbf R_{\mathrm{trim}}&=
\begin{pmatrix}0&1/2\\1/2&0\end{pmatrix},\\
\mathbf R_{\mathrm{trim}}\vec w&=
\begin{pmatrix}-1/4\\1/4\end{pmatrix},\\
b&=\vec w^H\mathbf R_{\mathrm{trim}}\vec w=-\frac{1}{4}<0.
\end{aligned}$$

Since $\operatorname{tr}(\mathbf R_{\mathrm{trim}}) = 0$, its eigenvalues are $+1/2$ and $-1/2$: **removing positive diagonal auto-powers makes $\mathbf R_{\mathrm{trim}}$ indefinite**. Its quadratic form sums cross-channel correlations alone, turning negative under anti-phase interference rather than implying negative acoustic energy.

While dB plotting routines clamp non-positive values to a floor, signed un-clamped scan values should be retained before feeding DR deconvolution or checking residuals (§12.7 and [E12-15](#e12-15)).

#### Microphone-Count Compensation Factors Carry Preconditions

Combining conventional scanning $b_i = \vec w_i^H\mathbf R\vec w_i$ and PSF $P_{ij} = |\vec w_i^H\vec a_j|^2$ (Eqs. (12-7)–(12-9)) with the diagonal-zeroed matrix $\mathbf R_{\mathrm{trim}} = \mathbf R - \operatorname{diag}(\mathbf R)$ (Eq. (12-15)) highlights a sharp trade-off.

Zeroing the diagonal eliminates uncorrelated self-noise $\mathbf R_{nn} = \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ identically because $\mathbf R_{nn} - \operatorname{diag}(\mathbf R_{nn}) = \mathbf 0$. At the same time, it deletes each sensor's target auto-power $|a_{mj}|^2 q_j$, shrinking the on-source response and shifting the PSF downward so weak cross-grid couplings turn negative.

To account for both effects, write the uncompensated and compensated **Diagonal Removal (DR) scanning power**:

$$\begin{aligned}
b_{\mathrm{DR,raw},i}
&= \vec w_i^H\bigl(\mathbf R - \operatorname{diag}(\mathbf R)\bigr)\vec w_i\\
&= \vec w_i^H\mathbf R_{\mathrm{trim}}\vec w_i,\\
b_{\mathrm{DR},i} &= \gamma_i\,b_{\mathrm{DR,raw},i},
\end{aligned}$$

with position-dependent compensation factor $\gamma_i > 0$. Substituting incoherent model $\mathbf R = \sum_{j=1}^J q_j\vec a_j\vec a_j^H + \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ zeroes diagonal noise identically, while expanding the diagonal quadratic form $\vec w_i^H\mathbf D_{a,j}\vec w_i = \sum_{m=1}^M w_{mi}^*|a_{mj}|^2 w_{mi} = \sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$ removes each unit template's diagonal $\mathbf D_{a,j} = \operatorname{diag}(|a_{1j}|^2,\ldots,|a_{Mj}|^2)$:

$$\begin{aligned}
\vec w_i^H\bigl(\vec a_j\vec a_j^H - \mathbf D_{a,j}\bigr)\vec w_i
&= |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^{M}|w_{mi}|^2|a_{mj}|^2.
\end{aligned}$$

A simple grid-counting picture anchors the far-field scaling immediately: **2 mics have 4 CSM entries, and DR zeroes 2 of them**. On an equal-amplitude $2 \times 2$ CSM ($2$ diagonal auto-powers + $2$ off-diagonal cross-powers), dropping the diagonal keeps half of the $4$ cells, giving compensation factor $4 / 2 = 2$; for $M$ equal-amplitude mics, total entries $M^2$ divided by surviving off-diagonal entries $M(M - 1)$ gives $M / (M - 1)$.

This yields the matching **modified DR Point Spread Function (DR PSF)**:

$$\begin{aligned}
P_{\mathrm{DR,raw},ij}
&= |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^{M}|w_{mi}|^2|a_{mj}|^2,\\
P_{\mathrm{DR},ij} &= \gamma_i\,P_{\mathrm{DR,raw},ij},
\end{aligned}$$

preserving linear relation $b_{\mathrm{DR},i} = \sum_{j=1}^J P_{\mathrm{DR},ij} q_j$. Negative sidelobes now have an exact algebraic trigger: whenever cross-grid alignment $|\vec w_i^H\vec a_j|^2$ drops below subtracted self-power $\sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$, $P_{\mathrm{DR},ij}$ becomes strictly negative.

Setting $j = i$ under matched weights $\vec w_i = \vec a_i / (\vec a_i^H\vec a_i)$ from Eq. (12-8) reduces uncompensated on-source response to:

$$\begin{aligned}
P_{\mathrm{DR,raw},ii}
&=\frac{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}{(\vec a_i^H\vec a_i)^2}\\
&=1-\frac{\sum_{m=1}^{M}|a_{mi}|^4}{(\vec a_i^H\vec a_i)^2}.
\end{aligned}$$

Enforcing $P_{\mathrm{DR},ii} = \gamma_i P_{\mathrm{DR,raw},ii} = 1$ yields the exact position-dependent compensation factor $\gamma_i$:

$$\gamma_i=
\frac{(\vec a_i^H\vec a_i)^2}
{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}.
\tag{12-16}$$

Read Eq. (12-16) term by term:

- **Numerator $(\vec a_i^H\vec a_i)^2 = \bigl(\sum_{m=1}^M |a_{mi}|^2\bigr)^2$**: Full-CSM matched-filter squared energy across all $M$ diagonal and $M(M-1)$ cross-channel pairs.
- **Subtracted term $\sum_{m=1}^M |a_{mi}|^4$**: Squared auto-power energy lost when the $M$ diagonal entries are zeroed.
- **Denominator $(\vec a_i^H\vec a_i)^2 - \sum_{m=1}^M |a_{mi}|^4 = \sum_{m\ne n} |a_{mi}|^2|a_{ni}|^2$**: Surviving target energy carried strictly by cross-channel pairs.
- **Ratio $\gamma_i$**: Total-to-surviving energy ratio ($\gamma_i > 1$ whenever at least two sensors have nonzero gain), restoring unit on-source gain.

Two quick limits verify Eq. (12-16). If only one sensor receives nonzero energy, the denominator vanishes and DR destroys all signal. In the equal-amplitude far field ($|a_{mi}| = c_0 > 0, M > 1$), $(\vec a_i^H\vec a_i)^2 = M^2 c_0^4$ and $\sum_m |a_{mi}|^4 = M c_0^4$, reducing Eq. (12-16) to the familiar constant $\frac{M^2}{M^2 - M} = \frac{M}{M - 1}$.

On two-node benchmark Eq. (12-10) ($|w_{mi}| = 1/2, |a_{mj}| = 1, \gamma_i = 2$), $\sum_m |w_{m1}|^2|a_{m2}|^2 = 1/2$. Because $P_{12} = 1/4 < 1/2$, modified DR PSF gives $P_{\mathrm{DR},12} = 2(1/4 - 1/2) = -1/2 < 0$ ([E12-06](#e12-06)).

For unequal near-field vector $\vec a = [1, 2]^\top$ ($\vec w = [1/5, 2/5]^\top$), full-CSM output is $1$, whereas DR drops output to $8/25 = 0.32$. Far-field factor $2$ reaches only $0.64$, while exact Eq. (12-16) gives $\gamma = 25 / (25 - 17) = 25/8$ and restores $1$ (Fig. 64(b)).

Validity boundary: DR cannot cancel spatially correlated noise (large-scale turbulence or reflections), retains finite-snapshot off-diagonal variance, and must pair $b_{\mathrm{DR},i}$ with matching $P_{\mathrm{DR},ij}$ rather than full-CSM $P_{ij}$.

<a name="sec-12-7"></a>

### 12.7 Retaining the Cross-Spectral Matrix: Fitting the Source Statistical Model Directly

#### Constructing the Dictionary from Matrix Entries

Both conventional scanning and DAMAS compress the $M \times M$ complex CSM into $J$ real scan values $b_i = \vec w_i^H\hat{\mathbf R}\vec w_i$. Because Eq. (12-6) already relates $\mathbf R \approx \sum_{j=1}^J q_j\vec a_j\vec a_j^H$ linearly to $\vec q$, **Covariance Matrix Fitting (CMF)** bypasses scan projection and fits every entry of $\hat{\mathbf R}$ directly with rank-one templates.

Let $\operatorname{vec}(\cdot)$ stack an $M \times M$ matrix column-major into an $M^2 \times 1$ vector. By the column-wise Khatri–Rao identity $\operatorname{vec}(\mathbf A\operatorname{diag}(\vec q)\mathbf A^H) = (\mathbf A^*\diamond\mathbf A)\vec q$ ([Appendix C, §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)), stacking unit-source templates $\mathbf T_j = \vec a_j\vec a_j^H$ yields matrix-domain NNLS:

$$\begin{aligned}
\vec c&=\operatorname{vec}(\hat{\mathbf R}),\\
\vec h_j&=\operatorname{vec}(\vec a_j\vec a_j^H)=\vec a_j^*\otimes\vec a_j,\\
\mathbf H&=[\vec h_1,\ldots,\vec h_J]=\mathbf A^*\diamond\mathbf A,\\
\min_{\vec q\ge 0}\;&\|\mathbf H\vec q-\vec c\|_2^2.
\end{aligned}\tag{12-17}$$

Unpacking a concrete $2 \times 2$ array makes $\operatorname{vec}$, $\otimes$, and $\diamond$ completely concrete. With $\hat{\mathbf R} = \begin{pmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{pmatrix}$ and $\vec a_j = [a_{1j}, a_{2j}]^\top$, the template matrix is $\vec a_j\vec a_j^H = \begin{pmatrix}|a_{1j}|^2 & a_{1j}a_{2j}^*\\ a_{2j}a_{1j}^* & |a_{2j}|^2\end{pmatrix}$:

- **`vec(·)` simply stacks columns vertically**: copy Column 1 then Column 2 into $4 \times 1$ vector $\vec c = [R_{11}, R_{21}, R_{12}, R_{22}]^\top$;
- **Kronecker product $\vec a_j^*\otimes\vec a_j$ is just the stacked template**: reading $\vec a_j\vec a_j^H$ down each column yields $\vec h_j = [|a_{1j}|^2,\, a_{2j}a_{1j}^*,\, a_{1j}a_{2j}^*,\, |a_{2j}|^2]^\top = [a_{1j}^*\vec a_j^\top,\, a_{2j}^*\vec a_j^\top]^\top$;
- **Khatri–Rao product $\mathbf A^*\diamond\mathbf A$ places those vectors side by side**: stacking all $J$ columns $\vec h_1,\ldots,\vec h_J$ builds the $4 \times J$ dictionary $\mathbf H$;
- **Squared Frobenius norm $\|\mathbf E\|_F^2$ sums all four entry-wise squared errors**: summing the four squared moduli of $\mathbf E = \sum_j q_j\vec a_j\vec a_j^H - \hat{\mathbf R}$ equals the ordinary Euclidean norm $\|\mathbf H\vec q - \vec c\|_2^2$ entry for entry.

Each dictionary column $\vec h_j \in \mathbb{C}^{M^2}$ differs in dimension from $M$-dimensional coherent vector $\vec h$ in §12.8. This baseline model omits noise columns, $\ell_1$ budgets, and correlated cross-terms.

#### Why Real Vectorization Requires $\sqrt{2}$ on Off-Diagonal Parts

Standard NNLS solvers (such as Lawson–Hanson) expect real inputs. Because $\vec q \in \mathbb{R}_+^J$ is real, residual $\mathbf E$ stays Hermitian: diagonals $E_{mm}$ are real, while lower-triangle entries conjugate upper-triangle entries so $|E_{nm}|^2 = |E_{mn}|^2 = (\operatorname{Re} E_{mn})^2 + (\operatorname{Im} E_{mn})^2$.

Grouping diagonal and symmetric off-diagonal terms gives:

$$\begin{aligned}
\|\mathbf E\|_F^2&=\sum_{m=1}^{M}E_{mm}^2
+2\sum_{1\le m<n\le M}(\operatorname{Re} E_{mn})^2\\
&\quad+2\sum_{1\le m<n\le M}(\operatorname{Im} E_{mn})^2.
\end{aligned}\tag{12-18}$$

Equation (12-18) specifies exact real packing: collect the $M$ real diagonals, the $\frac{M(M-1)}{2}$ upper-triangle real parts **scaled by $\sqrt{2}$**, and the $\frac{M(M-1)}{2}$ upper-triangle imaginary parts **also scaled by $\sqrt{2}$** into a real vector of length $M^2$.

Checking a concrete $2 \times 2$ Hermitian matrix $\mathbf E = \begin{pmatrix}E_{11} & a + \mathrm{j}b \\ a - \mathrm{j}b & E_{22}\end{pmatrix}$ confirms the scaling in one line: summing all four squared moduli gives $\|\mathbf E\|_F^2 = E_{11}^2 + E_{22}^2 + (a^2 + b^2) + (a^2 + b^2) = E_{11}^2 + E_{22}^2 + 2a^2 + 2b^2$, which equals the squared Euclidean norm of packed real vector $\vec e_{\mathbb{R}} = [E_{11},\; E_{22},\; \sqrt{2}a,\; \sqrt{2}b]^\top$ term for term.

Watch out for two bugs: omitting $\sqrt{2}$ halves all off-diagonal phase weights ([E12-10](#e12-10)), and calling `np.real()` discards odd-symmetric imaginary cross-spectra, creating mirror ghosts.

#### When DAMAS Fixed Points Coincide with Full-CSM Fitting [★★★ Specialized]

Section 12.5 noted that projected GS in DAMAS does not minimize scan residual $S(\vec q) = \|\mathbf P\vec q - \vec b\|_2^2$. Chardon et al. (2021) proved that under a **full CSM** and **matched weights Eq. (12-8)**, unrelaxed DAMAS is cyclic coordinate descent on the full-CSM Frobenius objective $F(\vec q) = \|\mathbf E\|_F^2$.

The geometric reason is straightforward: scan-domain NNLS compares $J$ compressed beam outputs (Hessian $\mathbf P^\top\mathbf P$), whereas full-CSM fitting compares all $M^2$ matrix entries directly (template Gram Hessian $\mathbf G$). Because matched weights merely rescale each row of $\mathbf G$ and linear vector $\vec\beta$ by the positive scalar $\Lambda_{a,ii} = \|\vec a_i\|_2^4$, that factor cancels in coordinate minimization, making unrelaxed DAMAS identical to coordinate descent on $F(\vec q)$.

Using cyclic trace invariance $\operatorname{tr}(\mathbf X\mathbf Y) = \operatorname{tr}(\mathbf Y\mathbf X)$, the Frobenius inner product $\langle\mathbf X, \mathbf Y\rangle_F = \operatorname{tr}(\mathbf X^H\mathbf Y)$, and non-negative convex KKT optimality ([Appendix C, §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)), we can make this equivalence explicit. With rank-one template $\mathbf T_j = \vec a_j\vec a_j^H$, expanding $F(\vec q)$ yields Gram entries $G_{ij} = \langle\mathbf T_i, \mathbf T_j\rangle_F = \operatorname{tr}(\mathbf T_i^H\mathbf T_j)$. Cycling the trace contracts vectors to scalars:

$$\begin{aligned}
G_{ij}&=\operatorname{tr}(\vec a_i\vec a_i^H\vec a_j\vec a_j^H)
=\operatorname{tr}(\vec a_j^H\vec a_i\vec a_i^H\vec a_j)\\
&=(\vec a_j^H\vec a_i)(\vec a_i^H\vec a_j)
=|\vec a_i^H\vec a_j|^2.
\end{aligned}$$

Denote the linear-term vector by $\vec\beta \in \mathbb{R}^J$ (distinct from $M^2$-dimensional dictionary columns $\vec h_j$ in Eq. (12-17) and $M$-dimensional coherent vector $\vec h$ in §12.8), with entries $\beta_i = \langle\mathbf T_i, \hat{\mathbf R}\rangle_F = \operatorname{tr}(\vec a_i\vec a_i^H\hat{\mathbf R}) = \vec a_i^H\hat{\mathbf R}\vec a_i$.

Comparing with matched weights $\vec w_i = \vec a_i / (\vec a_i^H\vec a_i)$ in Eqs. (12-8)–(12-9) via positive diagonal matrix $\boldsymbol\Lambda_a \in \mathbb{R}^{J\times J}$ ($\Lambda_{a,ii} = (\vec a_i^H\vec a_i)^2 > 0$) gives exact row-scaling identities:

$$\begin{aligned}
G_{ij}&=|\vec a_i^H\vec a_j|^2,\qquad
\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i,\\
\Lambda_{a,ii}&=(\vec a_i^H\vec a_i)^2>0,\\
\mathbf G&=\boldsymbol\Lambda_a\mathbf P,\qquad
\vec\beta=\boldsymbol\Lambda_a\vec b.
\end{aligned}\tag{12-19}$$

Expanding full-CSM squared residual $F(\vec q) = \|\sum_j q_j\mathbf T_j - \hat{\mathbf R}\|_F^2$ produces a convex quadratic function of $\vec q$:

$$\begin{aligned}
F(\vec q)&=\|\mathbf E_q\|_F^2\\
&=\vec q^\top\mathbf G\vec q-2\vec\beta^\top\vec q
+\|\hat{\mathbf R}\|_F^2.
\end{aligned}\tag{12-20}$$

Minimizing $F(\vec q)$ over $q_i \ge 0$ with $q_{j\ne i}$ held fixed—writing net residuals $r_i^G = \beta_i - \sum_{j\ne i} G_{ij} q_j$ and $r_i^P = b_i - \sum_{j\ne i} P_{ij} q_j$—cancels positive $\Lambda_{a,ii}$ from numerator and denominator:

$$\begin{aligned}
q_i&\leftarrow\max(0,r_i^G/G_{ii})
=\max\bigl(0,(\Lambda_{a,ii}r_i^P)/(\Lambda_{a,ii}P_{ii})\bigr)\\
&=\max(0,r_i^P/P_{ii}).
\end{aligned}\tag{12-21}$$

Equation (12-21) reproduces unrelaxed DAMAS Eq. (12-12) identically. Because $\mathbf G \succeq 0$ makes $F(\vec q)$ convex, any fixed point satisfying $\vec q \ge 0$, $\mathbf G\vec q - \vec\beta \ge 0$, and $q_i(\mathbf G\vec q - \vec\beta)_i = 0$ globally minimizes Eq. (12-20) ([Chardon et al. 2021, §§3.1–3.3 Theorems 1–3](https://gilleschardon.fr/papers/damascmf.pdf)).

By contrast, scan-domain NNLS $S(\vec q) = \|\mathbf P\vec q - \vec b\|_2^2$ uses Hessian $\mathbf P^\top\mathbf P \ne \mathbf G$, making it a distinct optimization problem.

A two-node off-grid example separates the two objectives concretely: keep the dictionary and $\mathbf P$ from Eqs. (12-10)–(12-11) and form a legal rank-one PSD observation $\mathbf R = \vec v\vec v^H$ from the off-grid snapshot $\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$.

With $\|\vec a_i\|_2^2 = 2$, $\boldsymbol\Lambda_a = 4\mathbf I_2$, $|\vec a_1^H\vec a_2|^2 = 1$, and $\|\mathbf R\|_F^2 = (\vec v^H\vec v)^2 = 64/9$, direct evaluation gives $\vec w_2^H\vec v = 0$ ($b_2 = 0$) and $b_1 = \frac{1}{3}|1 + e^{\mathrm{j}\pi/3}|^2 = 1$, confirming $\vec b = [1, 0]^\top$ comes from a legal PSD CSM:

$$\begin{gathered}
\mathbf G=\begin{pmatrix}4&1\\1&4\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\0\end{pmatrix},\\
\vec\beta=\boldsymbol\Lambda_a\vec b=[4,\;0]^\top,\qquad
\|\mathbf R\|_F^2=\frac{64}{9}.
\end{gathered}\tag{12-22}$$

Over the non-negative quadrant $(q_1, q_2) \ge 0$, the two objectives are explicitly:

$$\begin{aligned}
F(q_1,q_2)&=4q_1^2+2q_1q_2+4q_2^2-8q_1+\frac{64}{9},\\
S(q_1,q_2)&=\left(q_1+\frac{q_2}{4}-1\right)^2+\left(\frac{q_1}{4}+q_2\right)^2.
\end{aligned}\tag{12-23}$$

Unconstrained inverse $\mathbf P^{-1}\vec b = [16/15, -4/15]^\top$ is infeasible. Along boundary $q_2 = 0$, $F(q_1, 0) = 4(q_1 - 1)^2 + 28/9$ achieves its global minimum $28/9$ at $[1, 0]^\top$ (matching DAMAS, with $S = 1/16$), whereas $S(q_1, 0) = (q_1 - 1)^2 + q_1^2/16$ achieves its global minimum $1/17$ at $[16/17, 0]^\top$ (with $F = 8128/2601$).

| Solver Formulation | Optimal $\vec q \ge 0$ | Squared Scan Residual $S(\vec q)$ | Full-CSM Residual $F(\vec q)$ |
|---|---|---:|---:|
| DAMAS fixed point / Full-CSM CMF | $[1, 0]^\top$ | $1/16 \approx 0.06250$ | $28/9 \approx 3.11111$ |
| Scan-domain NNLS | $[16/17, 0]^\top$ | $1/17 \approx 0.05882$ | $8128/2601 \approx 3.12495$ |

Under consistent diagonal-zeroed projection from §12.6 (zeroing diagonals of both templates and $\mathbf R$, scaling by two-mic factor $2$, and retaining signed $-4/3$ unclamped; full algebra in [E12-15](#e12-15)), the two formulations again reach distinct boundary minimizers:

| Diagonal-Zeroed Formulation | Optimal $\vec q \ge 0$ | Compensated Scan Residual | DR-CSM Residual |
|---|---|---:|---:|
| DR-CSM non-negative fitting | $[2/3, 0]^\top$ | $1$ | $8/3 \approx 2.66667$ |
| DR scan-domain NNLS | $[16/15, 0]^\top$ | $4/5 = 0.8$ | $224/75 \approx 2.98667$ |

Each solver wins strictly on its own metric ($28/9 < 8128/2601$ vs. $1/17 < 1/16$), so raw values across incompatible rulers cannot be compared directly; moreover, because the generating source sits off-grid, neither boundary solution equals physical true power. This equivalence requires full diagonals, no pre-clamping of negative scans, and no noise columns, $\ell_1$ budgets, or intercepts (column norms need not be equal). Figure 75 plots the contours of Eq. (12-23) side by side.

![Figure 75: Non-negative iso-cost contours and distinct boundary minimizers of scan-domain NNLS versus full-CSM CMF](../figures_en/fig75_imaging_objectives.png)

Inspecting Figure 75 ($q_1 \in [0.8, 1.1],\; q_2 \in [0, 0.2]$) reveals the geometric reason for two distinct minimizers:

- **Panel (a) Scan residual $S(q_1, q_2) = \|\mathbf P\vec q - \vec b\|_2^2$**: Blue elliptical contours have their unconstrained trough in the negative half-plane at $[16/15, -4/15]^\top$ and graze boundary $q_2 = 0$ at blue dot $(16/17, 0) \approx (0.9412, 0)$ ($S = 1/17 \approx 0.05882 < 1/16$ at green square $(1, 0)$).
- **Panel (b) Full-CSM residual $F(q_1, q_2)$**: Switching Hessian from $\mathbf P^\top\mathbf P$ to Gram matrix $\mathbf G$ rotates the green ellipses so tangency along $q_2 = 0$ shifts to green square $(1, 0)$—the exact DAMAS fixed point ($F = 28/9 \approx 3.11111 < 8128/2601$ at the blue dot).

#### How Noise Variance and Sparsity Budgets Reshape the Objective [★★ Advanced]

Real CSMs contain unknown spatially white noise $\sigma^2\mathbf I$ with $J \gg M^2$, motivating sparsity priors. Why can two microphones separate source power from white noise while one cannot? For $\vec a = [1, 2]^\top$, the packed source column $[1, 4, 2\sqrt{2}, 0]^\top$ has nonzero off-diagonal cross-power whereas white-noise column $[1, 1, 0, 0]^\top$ has none—yielding exact $(q = 2, \sigma^2 = 0.5)$ from diagonals $2.5, 8.5$ and off-diagonals $4$, whereas $M = 1$ collapses into $q + \sigma^2 = 2.5$ with infinite solutions ([E12-14](#e12-14)).

Yardibi et al. combine unit-norm columns $\tilde{\mathbf A}$, diagonal noise variance $\sigma^2$, and an $\ell_1$ sum budget on source powers $\vec d$ (distinct from reference-point $\vec q$):

$$\begin{aligned}
\mathbf M_d
&=\tilde{\mathbf A}\operatorname{diag}(\vec d)\tilde{\mathbf A}^H
+\sigma^2\mathbf I,\\
\min_{\vec d,\sigma^2}\;&\|\hat{\mathbf R}-\mathbf M_d\|_F^2,\\
\text{s.t.}\;&d_j\ge 0,\;\sigma^2\ge 0,\;\sum_{j=1}^J d_j\le\Lambda.
\end{aligned}\tag{12-24}$$

Ceiling $\Lambda \ge 0$ bounds total allocated power in units of unit-norm columns $\tilde{\vec a}_j = \vec a_j / \|\vec a_j\|_2$; converting back to reference-point $\mathrm{Pa}^2$ divides node $j$ by $\|\vec a_j\|_2^2$ ([Yardibi et al. 2008](https://doi.org/10.1121/1.2896754)). Keep baseline Eq. (12-17) distinct from budgeted Eq. (12-24).

Exercise [E12-14](#e12-14) isolates the minimal "one source + unknown white noise $\sigma^2\mathbf I$" model to illustrate real dictionary construction and single-mic non-identifiability.

#### Two Residuals That Must Be Interpreted Separately

We now have two distinct residual rulers: $J$-dimensional **scan-domain residual** $\mathbf P\vec q - \vec b$ and $M \times M$ **CSM Frobenius residual** $\sum_{j=1}^J q_j\vec a_j\vec a_j^H - \hat{\mathbf R}$. Because their dimensions, weighting, and phase content differ, their raw numbers are not directly comparable.

As §12.9 demonstrates, coherent sources can drive the incoherent scan residual to exact zero while leaving a large CSM Frobenius residual; conversely, even a tiny CSM residual can hide column dependence, wrong scan depth, or scarce snapshots.

<a name="sec-12-8"></a>

### 12.8 How CLEAN-SC Strips Spatially Coherent Components Iteratively

#### Scan Peaks and Their Spatially Coherent Channel Structure

DAMAS and scan-domain NNLS treat the ideal free-field PSF matrix $\mathbf P$ as exact. Classical **PSF-CLEAN** (adapted from Högbom's radio-astronomy CLEAN) likewise acts on the scalar dirty map $\vec b$: each pass locates peak $B$ at node $p$ and subtracts a scaled theoretical PSF column $\phi B\mathbf P_{:,p}$ from $\vec b$.

Weak reflections, sensor gain or phase errors, and refraction by flow can shift the measured sidelobes away from the free-field prediction $\mathbf P_{:,p}$. PSF-CLEAN may then leave sidelobes that later iterations identify as extra sources.

**CLEAN-SC** estimates the channel vector $\vec h$ that is spatially coherent with peak $p$ from the measured CSM $\mathbf D$ and subtracts its rank-one contribution. This can suppress the measured sidelobes under modest propagation mismatch. A coherent reflection or a neighboring source with an overlapping response can also be removed. Large geometry errors still affect peak selection through the scan weights $\vec w_i$. [Sijtsma 2007, §§2.4, 4.6](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content).

Begin with the **full CSM** (diagonal retained). Let $\mathbf D$ denote the current residual CSM (initialized at $\mathbf D^{(0)} = \hat{\mathbf R}$), find the maximum grid index $p$ with peak $B = \vec w_p^H\mathbf D\vec w_p > 0$, choose loop gain $0 < \phi \le 1$, and denote the rank-one coherent matrix by $\mathbf G_{\mathrm{sc}}$ (distinct from the $J \times J$ Gram matrix $\mathbf G$ in §12.7). One pass takes four lines:

$$\begin{aligned}
B&=\vec w_p^H\mathbf D\vec w_p,\\
\vec h&=\frac{\mathbf D\vec w_p}{B},\\
\mathbf G_{\mathrm{sc}}&=B\vec h\vec h^H,\\
\mathbf D_{\mathrm{next}}&=\mathbf D-\phi\mathbf G_{\mathrm{sc}}.
\end{aligned}\tag{12-25}$$

Why does $\vec h = \mathbf D\vec w_p / B$ recover the dominant source's true channel vector? Write $\mathbf D = q_p\vec g_p\vec g_p^H + \mathbf D_{\mathrm{other}}$, where $\vec g_p$ captures the source's true perturbed propagation signature (normalized to $\vec w_p^H\vec g_p = 1$) and $\mathbf D_{\mathrm{other}}$ collects incoherent weaker sources.

Right-multiplying $\mathbf D$ by $\vec w_p$ forms cross-correlation vector $\mathbb{E}[\vec x y_p^*] = \mathbf D\vec w_p$ between sensor signals $\vec x$ and peak beam output $y_p = \vec w_p^H\vec x$. When off-peak sources are suppressed ($\mathbf D_{\mathrm{other}}\vec w_p \approx \vec 0$):

$$\begin{aligned}
\mathbf D\vec w_p&\approx q_p\vec g_p(\vec g_p^H\vec w_p)=q_p\vec g_p,\\
B&=\vec w_p^H\mathbf D\vec w_p\approx q_p|\vec w_p^H\vec g_p|^2=q_p.
\end{aligned}$$

Dividing yields $\vec h = \mathbf D\vec w_p / B \approx \vec g_p$, isolating the dominant source's actual complex amplitude–phase vector. Subtracting $\phi\mathbf G_{\mathrm{sc}} = \phi B\vec h\vec h^H$ strips the main peak together with every empirical sidelobe coherent with it. Practical loops often use conservative $\phi = 0.5$ or $0.6$ and accumulate only the stripped fraction $\phi B$ onto node $p$ of the clean map.

Stop immediately when peak residual scan $B \le 0$ (or upon reaching a relative stopping threshold or `max_iter`) to avoid dividing by zero.

#### Why Full-CSM Stripping Preserves Positive Semidefiniteness [★★ Advanced]

Full-CSM CLEAN-SC enjoys a clean algebraic guarantee: whenever $\mathbf D \succeq 0$ is Hermitian positive semidefinite, subtracting Eq. (12-25) keeps $\mathbf D_{\mathrm{next}} \succeq 0$ regardless of inter-source crosstalk, never producing negative eigenvalues.

Let us verify this step by step. First, $\vec w_p^H\vec h = (\vec w_p^H\mathbf D\vec w_p)/B = 1$. Since $\mathbf D \succeq 0$ has unique Hermitian PSD square root $\mathbf D^{1/2}$, set $\vec u = \mathbf D^{1/2}\vec w_p / \sqrt{B}$, which has unit norm $\vec u^H\vec u = (\vec w_p^H\mathbf D\vec w_p)/B = 1$. Rewriting $\mathbf G_{\mathrm{sc}}$ gives:

$$\begin{aligned}
\mathbf G_{\mathrm{sc}}&=\frac{(\mathbf D\vec w_p)(\vec w_p^H\mathbf D)}{B}
=\mathbf D^{1/2}\vec u\vec u^H\mathbf D^{1/2},\\
\mathbf D-\mathbf G_{\mathrm{sc}}
&=\mathbf D^{1/2}(\mathbf I-\vec u\vec u^H)\mathbf D^{1/2}\succeq 0.
\end{aligned}\tag{12-26}$$

Orthogonal projector $\mathbf I - \vec u\vec u^H$ has eigenvalue $0$ along $\vec u$ and $1$ on the $M - 1$ orthogonal directions, so sandwiching with $\mathbf D^{1/2}$ preserves PSD structure; for $0 < \phi < 1$, $\mathbf I - \phi\vec u\vec u^H$ retains eigenvalue $1 - \phi > 0$ along $\vec u$ as well. However, PSD preservation alone does not prevent overlapping mainlobes from biasing $\vec h$ when two sources sit close together.

#### Complete First-Pass Two-Source Hand Calculation and Clean Map

Let us run one pass of full-CSM CLEAN-SC at $\phi = 1$ on benchmark Eq. (12-10). **Inputs**: From $\mathbf R = \vec a_1\vec a_1^H + 0.25\vec a_2\vec a_2^H$ and $e^{+\mathrm{j}2\pi/3} = -1/2 + \mathrm{j}\sqrt{3}/2$, conjugating Channel 2 in $R_{12} = x_1 x_2^*$ gives $R_{12} = 1 + \frac{1}{4}e^{+\mathrm{j}2\pi/3} = 7/8 + \mathrm{j}\sqrt{3}/8$:

$$\mathbf R=
\begin{pmatrix}
5/4 & 7/8+\mathrm{j}\sqrt{3}/8\\
7/8-\mathrm{j}\sqrt{3}/8 & 5/4
\end{pmatrix}.$$

**Step-by-step substitution**: From Eq. (12-11), $\vec b = [17/16, 1/2]^\top$ peaks at $p = 1$ with $B = 17/16$ and $\vec w_1 = [1/2, 1/2]^\top$. Cross-correlating gives:

$$\mathbf R\vec w_1=\frac{1}{2}
\begin{pmatrix}
5/4 + 7/8 + \mathrm{j}\sqrt{3}/8\\
7/8 - \mathrm{j}\sqrt{3}/8 + 5/4
\end{pmatrix}
=\frac{1}{16}
\begin{pmatrix}
17+\mathrm{j}\sqrt{3}\\
17-\mathrm{j}\sqrt{3}
\end{pmatrix}.$$

Dividing by $B = 17/16$ isolates coherent vector $\vec h$:

$$\vec h=\frac{\mathbf R\vec w_1}{17/16}=\begin{pmatrix}
1+\mathrm{j}\sqrt{3}/17\\
1-\mathrm{j}\sqrt{3}/17
\end{pmatrix}.$$

**Result and boundary**: Forming $\mathbf G_{\mathrm{sc}} = \frac{17}{16}\vec h\vec h^H$ (diagonals $73/68$, upper-right $\frac{143}{136} + \mathrm{j}\frac{\sqrt{3}}{8}$) and subtracting at $\phi = 1$ leaves:

$$\begin{aligned}
\mathbf D_{\mathrm{next}}&=\mathbf R-\mathbf G_{\mathrm{sc}}\\
&=\frac{3}{17}\begin{pmatrix}1&-1\\-1&1\end{pmatrix},
\end{aligned}$$

with eigenvalues $0$ and $6/17 \ge 0$, confirming Eq. (12-26). Notice that Source 1's true vector is $[1, 1]^\top$, whereas extracted $\vec h$ acquired imaginary bias $\pm\mathrm{j}\sqrt{3}/17$ because $1/16$ of Source 2's power leaked through Beam 1 (Pass 2 continues in [E12-09](#e12-09)).

After termination, packages plot clean points $\phi B$ directly or convolve them with a user-selected narrow Gaussian display beam, optionally adding back the residual map. Display-beam width is purely cosmetic and never improves array resolution; regional sums should note whether residual energy is included.

#### Full-CSM and Diagonal-Removed CLEAN-SC Formulas Are Not Interchangeable [★★★ Specialized]

In noisy wind-tunnel flows, engineers routinely apply Diagonal Removal (§12.6) before CLEAN-SC. Crucially, **diagonal-zeroed $\mathbf D_{\mathrm{trim}}$ cannot be plugged straight into full-CSM Eq. (12-25)**; below we derive the complete DR fixed-point equation and matrix-stripping update.

To see why, recall the diagonal-zeroed matrix $\mathbf D_{\mathrm{trim}} = \mathbf D - \operatorname{diag}(\mathbf D)$ (Eq. (12-15)) and exact DR compensation factor $\gamma_p$ (Eq. (12-16)). Once the main diagonal is zeroed, $\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}$ omits the dominant source's own auto-powers, biasing the extracted vector $\vec h$. Recovering the true coherent signature requires restoring missing auto-powers $\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$ self-consistently, and then stripping only a **zero-diagonal** coherent matrix so the residual remains diagonal-free at every pass.

Formally, define the DR-compensated peak weight $\vec w_{\mathrm{DR},p} = \sqrt{\gamma_p}\,\vec w_p = \sqrt{\gamma_p}\,\vec a_p / \|\vec a_p\|_2^2$ (distinct from full-CSM weight $\vec w_p$), the DR peak $B = \vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p} > 0$, and the diagonal auto-power matrix $\mathbf D_{\vec h} = \operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$ (distinct from CMF dictionary $\mathbf H$ in §12.7).

Modeling $\mathbf D_{\mathrm{trim}} \approx B\bigl(\vec h\vec h^H - \mathbf D_{\vec h}\bigr)$, three explicit steps yield the coupled fixed-point equation:

1. **Inner-product conjugation and rearrangement**: Divide by $B$ and right-multiply by $\vec w_{\mathrm{DR},p}$ to expand the right-hand side as $\vec h(\vec h^H\vec w_{\mathrm{DR},p}) - \mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$; substituting $\vec h^H\vec w_{\mathrm{DR},p} = (\vec w_{\mathrm{DR},p}^H\vec h)^*$ and rearranging gives Line 1 below.
2. **Left-multiplication to squared modulus**: Left-multiply Line 1 by $\vec w_{\mathrm{DR},p}^H$; the first term reduces to $\vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B = 1$ and the right-hand side becomes $(\vec w_{\mathrm{DR},p}^H\vec h)^*(\vec w_{\mathrm{DR},p}^H\vec h) = |\vec w_{\mathrm{DR},p}^H\vec h|^2$, giving Line 2.
3. **Real-positive gauge from outer-product invariance**: Because stripping matrix $B(\vec h\vec h^H - \mathbf D_{\vec h})$ depends only on outer product $\vec h\vec h^H$, rotating $\vec h \mapsto e^{\mathrm{j}\theta}\vec h$ leaves $(e^{\mathrm{j}\theta}\vec h)(e^{\mathrm{j}\theta}\vec h)^H = \vec h\vec h^H$ unchanged; we may therefore fix global phase so $\vec w_{\mathrm{DR},p}^H\vec h$ is real and positive.

$$\begin{aligned}
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}}{B}+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}
&=(\vec w_{\mathrm{DR},p}^H\vec h)^*\vec h,\\
1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}
&=|\vec w_{\mathrm{DR},p}^H\vec h|^2.
\end{aligned}$$

Substituting the positive real gauge $\vec w_{\mathrm{DR},p}^H\vec h = \sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}$ back into Line 1 yields Sijtsma's coupled fixed-point equation ([Sijtsma 2007, Eqs. (24)–(27)](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)):

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

Once the inner fixed-point loop converges to $\vec h$, form the zero-diagonal coherent component $\mathbf G_{\mathrm{sc,DR}}$ and apply the **DR CLEAN-SC matrix-stripping update** while accumulating $\phi B$ onto clean-map node $p$:

$$\begin{aligned}
\mathbf G_{\mathrm{sc,DR}}&=B\bigl(\vec h\vec h^H-\mathbf D_{\vec h}\bigr),\\
\mathbf D_{\mathrm{trim,next}}&=\mathbf D_{\mathrm{trim}}-\phi\mathbf G_{\mathrm{sc,DR}}.
\end{aligned}$$

Check every term: $\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$ restores the deleted auto-powers in the numerator, the square root locks peak scale to $B$, and subtracting $\mathbf D_{\vec h}$ inside $\mathbf G_{\mathrm{sc,DR}}$ keeps $\operatorname{diag}(\mathbf D_{\mathrm{trim,next}}) = \mathbf 0$ instead of driving the main diagonal negative.

A single two-mic source $\vec a_1 = [1, 1]^\top$ with $q_1 = 2$ checks this fixed point directly. Equation (12-16) gives $\gamma_1 = 2$ and $\vec w_{\mathrm{DR},1} = [1/\sqrt{2}, 1/\sqrt{2}]^\top$; $\mathbf D_{\mathrm{trim}} = \begin{pmatrix}0&2\\2&0\end{pmatrix}$ yields $B = 2$.

Plugging $\vec h = [1, 1]^\top$ ($\mathbf D_{\vec h} = \mathbf I_2$) into Eq. (12-27) produces numerator $[\sqrt{2}, \sqrt{2}]^\top$ and denominator $\sqrt{2}$, recovering $[1, 1]^\top$ identically. Stripping $\mathbf G_{\mathrm{sc,DR}} = \begin{pmatrix}0&2\\2&0\end{pmatrix}$ gives $\mathbf D_{\mathrm{trim,next}} = (1 - \phi)\mathbf D_{\mathrm{trim}}$ with exact zero diagonal.

In practice, starting Eq. (12-27) from $\vec h^{(0)} = [0, 0]^\top$ shows how inner iterations rebuild the missing diagonal power step by step:

- **Inner pass 1**: With $\mathbf D_{\vec h^{(0)}} = \mathbf 0$, numerator $\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},1}/B = \frac{1}{\sqrt{2}}[1, 1]^\top$ and denominator $1$ yield $\vec h^{(1)} = \frac{1}{\sqrt{2}}[1, 1]^\top \approx [0.707, 0.707]^\top$ ($50\%$ auto-power restored).
- **Inner pass 2**: With $\mathbf D_{\vec h^{(1)}} = \frac{1}{2}\mathbf I_2$, adding $\frac{1}{2\sqrt{2}}[1, 1]^\top$ gives numerator $\frac{3}{2\sqrt{2}}[1, 1]^\top$ and denominator $\sqrt{3/2}$, yielding $\vec h^{(2)} = \frac{\sqrt{3}}{2}[1, 1]^\top \approx [0.866, 0.866]^\top$ ($75\%$ restored); pass $k$ reaches squared modulus $1 - 2^{-k} \to 1$.

Validity boundary: because $\mathbf D_{\mathrm{trim}}$ is indefinite, DR CLEAN-SC lacks the PSD guarantee Eq. (12-26) of full-CSM stripping. Stop immediately if peak $B \le 0$, and verify whether external libraries run full-CSM Eq. (12-25) or DR branch Eq. (12-27) ([E12-09](#e12-09) works through full-CSM Eq. (12-25)).

<a name="visual-comparison-damas-joint-inversion-versus-clean-sc-coherent-stripping"></a>

#### Scan-Domain NNLS and CLEAN-SC Coherent Stripping

Figure 110 uses the same point-spread matrix as the DAMAS equation and solves a scan-domain nonnegative least-squares problem (§12.5). The CLEAN-SC panel starts from the same synthetic scene. Both panels use a $12$-mic line array at $4\,\mathrm{kHz}$ with a scan line $1.2\,\mathrm{m}$ away and two sources at $0\,\mathrm{dB}$ and $-11\,\mathrm{dB}$. The weak-source peak in the original delay-and-sum map sits at $0.275\,\mathrm{m}$, one grid step to the right of the true position $0.250\,\mathrm{m}$.

![Figure 110: Scan-domain NNLS and CLEAN-SC applied to the same two-source scene](../figures_en/fig110_damas_vs_cleansc.png)

[View full-size figure](../figures_en/fig110_damas_vs_cleansc.png)

Two complementary mechanisms stand out in Figure 110:

- **Panel (a) Scan-domain NNLS**: The red stems come from minimizing $\|\mathbf P\vec q-\vec b\|_2^2$ over nonnegative source powers. In this noiseless, on-grid scene, the recovered stems land at the two true source positions and read $0\,\mathrm{dB}$ and $-11\,\mathrm{dB}$. Compare the red stems against the shifted peak and the other sidelobes in the blue delay-and-sum map.
- **Panel (b) CLEAN-SC coherent stripping**: Round 1 removes the component coherent with the dominant peak from the CSM. The orange residual shows the weak peak more clearly once most competing sidelobes have fallen. The green stems show the result after the second peak is also selected. Using the measured coherence can help when the model deviates slightly from the array response. Closely spaced sources can still contaminate the first removal.

<a name="sec-12-9"></a>

### 12.9 When Pretty Maps Mislead: Violated Physical Conditions

#### Coherent Sources: Zero Scan Residual Can Still Yield Wrong Powers

A common misconception is that any non-negative $\vec q$ achieving zero scan residual $\mathbf P\vec q = \vec b$ must recover true source powers. A fully coherent two-source counterexample shows why that fails.

**Inputs**: Keep steering vectors $\vec a_1 = [1, 1]^\top$ and $\vec a_2 = [1, e^{-\mathrm{j}2\pi/3}]^\top$ from Eq. (12-10), but drive both coherently via $\vec s = \alpha[1, 1/2]^\top$ with $\mathbb{E}[|\alpha|^2] = 1$. Marginal powers remain $q_1 = 1$ and $q_2 = 1/4$, yet cross-spectrum $\mathbb{E}[s_1 s_2^*] = 1/2 \ne 0$ breaks Eq. (12-6).

**Step-by-step numbers**: At $\alpha = 1$, observation $\vec x = \vec a_1 + \frac{1}{2}\vec a_2 = [3/2,\; 3/4 - \mathrm{j}\sqrt{3}/4]^\top$ gives coherent CSM $\mathbf R_{\mathrm{coh}} = \mathbb{E}[\vec x\vec x^H]$ and scan $\vec b$ (writing $\zeta = 9 + \mathrm{j}3\sqrt{3}$):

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

Off-diagonals stay conjugate-symmetric while spatial interference splits channel auto-powers into $9/4$ and $3/4$.

**Failure diagnosis**: Solving incoherent $\mathbf P\vec q = \vec b$ blindly gives strictly positive $\vec q_{\mathrm{wrong}} = [6/5, 9/20]^\top = [1.20, 0.45]^\top$ with **exact zero scan residual**. Yet both estimates miss $[1, 0.25]^\top$, and substituting $\vec q_{\mathrm{wrong}}$ into Eq. (12-6) predicts equal diagonals $1.65$ against observed $2.25$ and $0.75$, leaving squared CSM residual $27/20 = 1.35$ ([E12-04](#e12-04)).

Reproducing a scan map with non-negative powers never certifies true independent strengths. Likewise, under strong wall reflections, CLEAN-SC merges direct and reflected waves into one composite vector $\vec h$ rather than separating independent sources.

#### Duplicate Dictionary Columns and Finite Aperture

When two grid nodes share identical steering columns (grating-lobe aliasing or planar front–back mirrors), shifting power freely among $[1, 0]^\top$, $[1/2, 1/2]^\top$, and $[0, 1]^\top$ leaves the CSM unchanged, and non-negativity cannot resolve the tie.

Even without exact duplicates, spacing grids far finer than the Rayleigh limit makes adjacent columns nearly collinear and explodes condition numbers. Finer pixel grids refine coordinates without adding aperture information; choose spacing jointly with aperture, wavelength, and regional-sum stability.

#### Pairwise-Distinct Columns Can Still Be Jointly Unidentifiable

Checking that no two columns are parallel is still insufficient. Because powers weight rank-one templates $\mathbf T_j = \vec a_j\vec a_j^H$, pairwise-distinct templates can remain **jointly linearly dependent**.

Consider a two-mic "cross" of four unit-circle phases $\vec a_j = [1, z_j]^\top$ with $z_j \in \{1, \mathrm{j}, -1, -\mathrm{j}\}$. Activating the horizontal pair $\{1, -1\}$ cancels off-diagonals to $2\mathbf I_2$, and activating the disjoint vertical pair $\{\mathrm{j}, -\mathrm{j}\}$ yields the exact same $2\mathbf I_2$—with identical total power $2$, so not even $\ell_1$ sparsity can distinguish them (full rank and solution segment in [E12-16](#e12-16)).

Adding unknown white noise $\sigma^2\mathbf I$ admits another exact explanation ($\vec q = \vec 0, \sigma^2 = 2$), illustrating how richer noise models can introduce source–noise ambiguity.

Dimensionally, $M \times M$ Hermitian matrices span at most $M^2$ real dimensions, so $J \le M^2$ is necessary but not sufficient. For a **far-field Uniform Linear Array (ULA)**, template entry $(m, n)$ is $e^{\mathrm{j}(m - n)\psi_j}$, depending only on lag $m - n$.

Lag $0$ is fixed at $1$, each positive lag $1,\ldots,M-1$ adds at most one real and one imaginary coordinate, and negative lags are conjugates, capping real dimension at $2M - 1$ ($2M - 2$ with DR)—only $15$ or $14$ for an $8$-mic ULA versus $8^2 = 64$ ([Chapter 3](03_array-geometry.md)). Near-field curvature and 2D irregular spirals break shift redundancy to expand independent lags.

#### Off-Grid Sources, Out-of-Grid Interferers, and Wrong Scan Depth

Off-grid sources split power across neighboring nodes, while strong interferers outside the scan grid pile phantom spots along the grid boundary ([Brooks & Humphreys 2004, pp. 10–13](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf)).

2D grids assume all sources share one known depth plane; out-of-plane sources mismatch range, amplitude, and phase simultaneously. Even on 3D volumetric grids, single-sided planar arrays resolve axial depth far more weakly than lateral angle.

**[★★★ Specialized] Lateral Resolution and Axial Depth-of-Field Scaling in 3D Imaging (Fresnel Integral)**: For a continuous uniformly filled circular disk of diameter $D = 2a$, why does lateral resolution grow linearly with $z/D$ while axial depth of field widens quadratically as $(z/D)^2$?

The difference comes down to wavefront geometry: a lateral shift $\Delta x$ tilts the wavefront **linearly** across the aperture (path difference $\propto D\Delta x/z$), dephasing sensors rapidly and giving linear Rayleigh scaling $\propto z/D$. By contrast, an axial shift $\delta z$ only bends spherical curvature **quadratically** (rim sag $\propto D^2\delta z/(8z^2)$), so phase changes far more slowly and much larger axial offsets are needed to halve output power.

Using the paraxial binomial expansion $\sqrt{z^2+\rho^2} \approx z + \rho^2/(2z)$ ([Chapter 0, §0.2.1](00_math-foundations.md#sec-0-2-1)) together with the transverse Airy pattern $2J_1(u)/u$ and normalized $\operatorname{sinc}(x) = \sin(\pi x)/(\pi x)$ ([Chapter 0, §0.5.4](00_math-foundations.md#sec-0-5-4) and [Appendix C, §18.6](18_appendix-advanced-math.md#sec-18-6)), place a point source on-axis at $(0, 0, z_0)$ and focus on-axis at $(0, 0, z)$. Under the paraxial approximation, the residual quadratic phase at radius $\rho \in [0, a]$ is $\Delta\phi(\rho) = \frac{\pi\rho^2}{\lambda}\left(\frac{1}{z} - \frac{1}{z_0}\right)$, peaking at the aperture rim $\rho = D/2$:

$$\Delta\phi_{\max}=\frac{\pi D^2}{4\lambda}\left|\frac{1}{z}-\frac{1}{z_0}\right|.$$

Averaging $e^{\mathrm{j}\Delta\phi(\rho)}$ over disk area $2\pi\rho\,\mathrm{d}\rho$ with substitution $u = (\rho/a)^2 \in [0, 1]$ ($\mathrm{d}u = 2\rho\,\mathrm{d}\rho / a^2$) converts the quadratic phase into a linear integral:

$$\begin{aligned}
p_{\mathrm{norm}}(z)&=\frac{1}{\pi a^2}\int_0^a
e^{\mathrm{j}\Delta\phi_{\max}(\rho/a)^2}\,2\pi\rho\,\mathrm{d}\rho\\
&=\int_0^1 e^{\mathrm{j}\Delta\phi_{\max}u}\,\mathrm{d}u
=e^{\mathrm{j}\Delta\phi_{\max}/2}\frac{\sin(\Delta\phi_{\max}/2)}{\Delta\phi_{\max}/2}.
\end{aligned}$$

Taking the squared modulus yields the **axial Fresnel $\operatorname{sinc}^2$ intensity profile**:

$$I_{\mathrm{axial}}(z)=\left(\frac{\sin(\Delta\phi_{\max}/2)}{\Delta\phi_{\max}/2}\right)^2
=\operatorname{sinc}^2\!\left(\frac{\Delta\phi_{\max}}{2\pi}\right).$$

Half-power ($I_{\mathrm{axial}} = 1/2$) solves $\sin\xi/\xi = 1/\sqrt{2}$ at $\xi = \Delta\phi_{\max}/2 \approx 1.3916\,\mathrm{rad}$, i.e., $\Delta\phi_{\max} \approx 2.7831\,\mathrm{rad}$ (first axial null at $\Delta\phi_{\max} = 2\pi$). Under small defocus $|1/z - 1/z_0| \approx |\delta z|/z^2$, two-sided $-3\,\mathrm{dB}$ depth of field $\Delta z = 2|\delta z| \approx \frac{16\times 1.3916}{\pi}\lambda(z/D)^2 \approx 7.09\lambda(z/D)^2$ contrasts sharply with transverse Rayleigh resolution from the first zero ($u \approx 3.8317$) of $2J_1(u)/u$:

$$\Delta x \approx 1.22\,\frac{\lambda z}{D},\qquad \Delta z \approx 7.1\,\lambda\left(\frac{z}{D}\right)^2.$$

Keep their distinct origins clear: constant $1.22$ stems from the **transverse circular-aperture Airy disk** $2J_1(u)/u$ (a continuous ring follows zeroth-order $J_0$ laterally), whereas constant $7.1$ stems from the **axial Fresnel $\operatorname{sinc}^2$ profile**, not the Airy disk. Sparse discrete arrays add extra sidelobes, so treat both as filled-disk order-of-magnitude guides.

Consequently, the ratio $\Delta z / \Delta x \approx 5.8\,(z/D)$ grows linearly with distance. Checking Figure 62's scale ($D = 0.4\,\mathrm{m}, f = 4\,\mathrm{kHz}, \lambda \approx 8.58\,\mathrm{cm}$) at $z = 0.6\,\mathrm{m}$ yields $\Delta x \approx 15.7\,\mathrm{cm}$ and local $\Delta z \approx 1.37\,\mathrm{m}$, scaling to $31.4\,\mathrm{cm}$ and $5.48\,\mathrm{m}$ at $z = 1.2\,\mathrm{m}$.

Because $\Delta z$ already exceeds standoff $z$, the small-defocus assumption $|\delta z| \ll z$ is past its valid range; practical depth resolution should be read directly from the axial PSF (where the far half-power crossing may not exist). The physical lesson is clear: single-sided planar arrays are insensitive to depth, so accurate 3D mapping uses wide-baseline multi-view or enclosing 3D arrays.

An **on-axis circular-ring counterexample** echoes that radial-phase mechanism directly: every sensor on a single ring shares radius $\rho = D/2$, leaving zero radial phase diversity on-axis. For the $8$-mic ring of radius $0.2\,\mathrm{m}$ on $z = 0$ referenced to $(0, 0, 0)$, on-axis depths $z = 0.6\,\mathrm{m}$ and $z = 0.2\,\mathrm{m}$ give uniform squared gains $0.6^2 / (0.6^2 + 0.2^2) = 0.9$ and $0.2^2 / (0.2^2 + 0.2^2) = 0.5$.

Power $q$ at $z = 0.6\,\mathrm{m}$ ($0.9q\,\vec 1\vec 1^\top$) and power $1.8q$ at $z = 0.2\,\mathrm{m}$ ($0.5 \times 1.8q\,\vec 1\vec 1^\top$) produce identical CSMs regardless of how many sensors sit on the ring. Adding one center sensor fixes center gain at $1$ while ring gain varies with $z$, breaking this two-point axial degeneracy.

#### Finite Snapshots, Dead Channels, and Over-Interpretation

More independent snapshots cut variance, whereas non-stationary RPM ramps or moving sources smear distinct states together; tuning solver parameters on one frozen CSM never replaces fresh snapshots.

When a sensor fails, drop that channel consistently from recordings, dictionary $\mathbf A$, weights $\mathbf W$, and $\hat{\mathbf R}$, re-normalizing over surviving sensors instead of zeroing a waveform under an $M$-sensor denominator.

![Figure 63: Acoustic imaging model checks: sweep directions, source coherence, CSM residuals, and full-CSM CLEAN-SC stripping](../figures_en/fig63_imaging_model_checks.png)

Figure 63 checks sweep ordering, coherence mismatch, and CLEAN-SC stripping across four panels ([E12-02](#e12-02), [E12-04](#e12-04), and [E12-09](#e12-09)):

- **Panel (a) DAMAS sweep direction and convergence**: On $J = 2$, the reverse sweep re-updates boundary $q_2$ idempotently before updating $q_1$, and the next forward sweep re-updates $q_1$ idempotently as well. Both curves therefore fall strictly in parallel (contraction $1/16$ per iteration), with bidirectional orange keeping a constant $4\times$ lead from Pass 1's extra $q_1$ step; for $J \ge 3$, bidirectional passes perform $2J - 2$ updates so speed comparisons should match update counts.
- **Panel (b) Inversion bias across coherence**: Sweeping real coherence $\gamma \in [-1, 1]$ with marginal truths $1.0$ (blue dotted) and $0.25$ (red dotted), incoherent estimates cross truth only at $\gamma = 0$, overestimating for $\gamma > 0$ and underestimating for $\gamma < 0$.
- **Panel (c) Zero scan residual under coherence**: At $\gamma = 1$, incoherent solution $[1.20, 0.45]$ (red) misses $[1.00, 0.25]$ (green); scan residual is $0$, while relative CSM residual hits $0.3873$ and flags mismatch immediately.
- **Panel (d) Full-CSM single-source CLEAN-SC**: For true source $2$ (green dotted) at $\phi = 0.6$, residual peak $2 \times 0.4^\ell$ (orange dashed) decays exponentially while clean sum $2(1 - 0.4^\ell)$ (blue solid) approaches $2$ by Pass 20. Each panel checks a distinct mechanism on its own vertical scale.

<a name="sec-12-10"></a>

### 12.10 Regional Map Summation, Frequency-Band Integration, and Physical Units

#### Discrete Point-Source Powers Versus Areal Source Density

Under Eqs. (12-1) and (12-6), $q_j$ is the discrete point-source mean-square pressure at node $j$ ($\mathrm{Pa}^2$ or squared digital units), so total contribution over region $\mathcal G$ sums linearly:

$$Q_{\mathcal G}=\sum_{j\in\mathcal G}q_j.
\tag{12-29}$$

Do not multiply Eq. (12-29) by cell area $\Delta A_j$, or refining the grid artificially shrinks a point source's sum. Area-weighted summation $\sum_{j\in\mathcal G}\rho_{q,j}\Delta A_j$ applies only when maps represent areal power density $\rho_q(\vec p)$ ($\mathrm{Pa}^2/\mathrm{m}^2$), with synchronized conversion under refinement ([E12-13](#e12-13)). Linear regional addition also assumes incoherent sources and a shared reference point $\vec r_0$.

Distinguish **"shared reference-point pressure" from "pressure at $1\,\mathrm{m}$ from each source"**: two incoherent monopoles at $1\,\mathrm{m}$ and $2\,\mathrm{m}$ from the array center each producing $0.25\,\mathrm{Pa}^2$ at the array center yield an actual total of $0.50\,\mathrm{Pa}^2$ there.

Standardizing each source to $1\,\mathrm{m}$ via inverse-square scaling leaves Source 1 at $0.25\,\mathrm{Pa}^2$ and scales Source 2 to $0.25 \times (2/1)^2 = 1.00\,\mathrm{Pa}^2$. Their sum $1.25\,\mathrm{Pa}^2$ is a $1\,\mathrm{m}$ ranking index rather than physical pressure at one point, and its unit remains $\mathrm{Pa}^2$, not watts ($\mathrm{W}$).

#### Converting Linear Regional Sums into Sound Pressure Level

With pressure-calibrated data ($\mathrm{Pa}$) and linear mean-square pressure $Q > 0$, Sound Pressure Level (SPL) is:

$$\begin{aligned}
L_p&=10\log_{10}\frac{Q}{p_{\mathrm{ref}}^2},\\
p_{\mathrm{ref}}&=20\,\mu\mathrm{Pa}.
\end{aligned}\tag{12-30}$$

Always sum linear powers first and take logarithms last: adding $1.00\,\mathrm{Pa}^2$ ($\approx 93.98\,\mathrm{dB\ SPL}$) and incoherent $0.25\,\mathrm{Pa}^2$ ($\approx 87.96\,\mathrm{dB\ SPL}$) gives $1.25\,\mathrm{Pa}^2$ ($\approx 94.95\,\mathrm{dB\ SPL}$), rather than adding or averaging dB numbers. Uncalibrated recordings should report squared digital units or labeled relative dB, without treating colormap display floors as measured background levels.

#### Frequency-Band Integration and Spectral Weighting

Over frequency band $\mathcal B$, sum **per-bin powers** $q_j[k]$ directly, whereas **power spectral densities** $S_{q,j}[k]$ multiply bin width $\Delta f_k$ first:

$$\begin{aligned}
Q_{\mathcal G,\mathcal B}
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}q_j[k]\\
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}S_{q,j}[k]\Delta f_k.
\end{aligned}\tag{12-31}$$

Changing FFT length $N$ scales bin power and PSD differently via $\Delta f_k = f_s / N$; keeping the units distinct keeps band totals invariant to $N$. Amplitude weightings $W(f)$ (such as A-weighting) multiply linear bin powers by $|W(f_k)|^2$ before summation and should be labeled separately from unweighted levels.

#### Converting $\mathrm{Pa}^2$ to Watts Requires Extra Physical Assumptions

Acoustic power ($\mathrm{W}$) integrates normal active intensity over a closed surface, which reference-point $\mathrm{Pa}^2$ does not measure directly. Only under **ideal free-field omnidirectional outward radiation** at known distance $r$, density $\rho$, and sound speed $c$ can radial intensity $q / (\rho c)$ multiply sphere area $4\pi r^2$:

$$W=4\pi r^2\frac{q}{\rho c}.
\tag{12-32}$$

Reflections, occlusion, directivity, near-field reactive energy, and mean flow violate Eq. (12-32), and $r$ varies across grid nodes; this chapter therefore retains explicit reference mean-square pressure dimensions.

<a name="sec-12-11"></a>

### 12.11 Industrial Measurement Practice and Advanced Method Selection

Bringing acoustic imaging onto real test stands divides cleanly into two parts: **Part A** covers channel calibration, wind-tunnel convection, rotating blades, spiral camera registration, and ultrasonic physics; **Part B** turns to non-iterative Functional Beamforming, specialized deconvolution solvers, and open-source interface checks.

#### Part A: Field Measurement Physics, Calibration, and Acoustic Camera Hardware

Before tuning deconvolution solvers, verify pressure calibration, flow convection, blade rotation, optical registration, and ultrasonic absorption.

#### How Channel Calibration Enters the CSM

Array microphones, preamplifiers, and ADCs carry individual sensitivity and phase tolerances. Writing uncalibrated digital vector $\vec d$ (digital CSM $\mathbf R_{dd}=\mathbb{E}[\vec d\vec d^H]$) and complex calibration matrix $\mathbf K(f)$ (digital-to-$\mathrm{Pa}$ gain and phase equalization), calibrated pressures and CSM transform as:

$$\begin{aligned}
\vec x&=\mathbf K\vec d,\\
\mathbf R_{xx}&=\mathbf K\mathbf R_{dd}\mathbf K^H.
\end{aligned}\tag{12-33}$$

Scaling all channels accidentally by $2$ inflates squared powers $4\times$ ($+6.02\,\mathrm{dB}$ error) while leaving hotspot positions intact; inverting one channel's wiring polarity ($180^\circ$ shift) cancels constructive summation and cannot be repaired by any scalar dB offset. Amplitude–phase calibration, sensor surveying, clock sync, and dead-channel checks are distinct audits ([Chapter 3](03_array-geometry.md)).

Sandwiching $\mathbf K\mathbf R_{dd}\mathbf K^H$ once after snapshot averaging requires $\mathbf K$ to remain constant throughout the window. Mid-run gain switches or polarity flips require per-snapshot restoration before averaging or segmented accumulation.

A two-mic, two-snapshot example shows why: let Snapshot 1 be $[1, 1]^\top$ and Snapshot 2 have a known right-channel flip $[1, -1]^\top$. Averaging outer products before correction cancels off-diagonal $+1$ and $-1$ to $0$, leaving $\mathbf I_2$ and cutting equal-weight beam output to $1/2$ permanently.

Restoring Snapshot 2's right channel by $-1$ back to $[1, 1]^\top$ *before* averaging preserves the all-ones CSM and exact beam power $1$. Field recorders should retain raw snapshot streams or accumulate per calibration state.

![Figure 64: Channel gain calibration, near-field diagonal-removal compensation, CSM fitting objectives, and regional dB aggregation](../figures_en/fig64_imaging_calibration.png)

Figure 64 brings together gain calibration, near-field DR compensation, CMF objective variants, and regional dB summation ([E12-07](#e12-07), [E12-06](#e12-06), [E12-10](#e12-10), and [E12-08](#e12-08)):

- **Panel (a) Channel gain vs. absolute reading**: Sweeping Mic 2 gain $g \in [0.4, 2.2]$ with Mic 1 fixed at $1$, uncalibrated scan power (solid red) drifts as $((1+g)/2)^2$ across $0.49$–$2.56$, whereas Eq. (12-33) calibration (green dashed) restores $1.0$ across the range.
- **Panel (b) Near-field unequal-amplitude DR compensation**: For $\vec a = [1, 2]^\top$, full-CSM output is $1$ (green), dropping to $0.32$ under DR (blue); far-field factor $2$ reaches only $0.64$ (red), while exact Eq. (12-16) factor $25/8$ restores $1.0$ (orange).
- **Panel (c) CSM regression objectives**: On $\mathbf R = \operatorname{diag}(1, 10)$ and $\vec a = [1, 2]^\top$, exact Frobenius CMF yields $1.64$ (green), omitting $\sqrt{2}$ biases to $41/21 \approx 1.952$ (blue), and enabling an intercept jumps to $87/35 \approx 2.486$ with $-1.6$ unphysical intercept (red).
- **Panel (d) Summation vs. dB order**: On benchmark $[1, 0.25]$, linear summation before $10\log_{10}$ gives $+0.9691\,\mathrm{dB\ re}\ 1$ (green); summing raw scan pixels inflates to $+1.9382\,\mathrm{dB\ re}\ 1$ (blue); averaging individual dB values drops to $-3.0103\,\mathrm{dB\ re}\ 1$ (red).

#### Field Calibration and Measurement Provenance Logs

NASA field-array procedures distinguish pre/post-campaign bench absolute calibration from in-situ reference-source drift checks: loudspeaker directivity, atmospheric absorption, weather shifts, and driver drift mean in-situ checks supplement rather than replace full-channel bench calibration ([Humphreys et al. 2017, §§II–III](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)).

Good measurement logs archive wiring order, 3D sensor coordinates, scan-plane pose, sampling rate, FFT window/hop, sound speed, integration band, CSM units, calibration version, DR compensation, grid spacing, stopping rules, and integration polygons. In flows or rotating rigs, verify propagation physics before increasing deconvolution iterations.

#### Wind-Tunnel Convective Propagation, Shear-Layer Refraction, and Rotating-Source De-Dopplerization

Aeroacoustic testing of airfoils, landing gear, and automotive side mirrors requires extending quiescent Eq. (12-2) to flowing media and moving sources:

1. **Convective Green's function in uniform subsonic flow**: Let background flow move along $+x$ with Mach vector $\vec M_a = (M_a, 0, 0)^\top$ ($0 \le M_a < 1$, where Prandtl–Glauert factor $\beta = \sqrt{1 - M_a^2}$ measures flow compressibility and shrinks below $1$ at higher speeds), and write source-to-mic displacement $\Delta\vec r_{mj} = \vec r_m - \vec p_j = (\Delta x, \Delta y, \Delta z)^\top$. Because the wavefront expands at $c$ while convecting at $c\vec M_a$, travel time $\tau_{mj}$ satisfies $\|\Delta\vec r_{mj} - c\tau_{mj}\vec M_a\|_2^2 = c^2\tau_{mj}^2$. Setting $r_c = c\tau_{mj}$ gives:

    $$\begin{aligned}
    (\Delta x - M_a r_c)^2 + \Delta y^2 + \Delta z^2 &= r_c^2, \\
    \beta^2 r_c^2 + 2 M_a \Delta x\,r_c - \|\Delta\vec r_{mj}\|_2^2 &= 0.
    \end{aligned}$$

    For $\beta^2 > 0$, the positive causal root gives effective convective distance and travel time:

    $$\begin{aligned}
    r_{c,mj} &= \frac{1}{\beta^2}\!\left(
      -M_a\Delta x + \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}
    \right), \\
    \tau_{mj} &= \frac{r_{c,mj}}{c}.
    \end{aligned}\tag{12-34}$$

    Check limits: downstream ($\Delta x = L > 0$) gives $L/(1+M_a)$, upstream ($\Delta x = -L < 0$) gives $L/(1-M_a)$, and $M_a = 0$ recovers $\|\Delta\vec r_{mj}\|_2$.

    A quick automotive side-mirror check makes the asymmetry tangible: at $M_a = 0.2$ and $L = 1.0\,\mathrm{m}$, waves convected downstream at $1.2c$ shrink to effective range $1/1.2 \approx 0.833\,\mathrm{m}$, whereas upstream waves fighting $0.8c$ stretch to $1/0.8 = 1.250\,\mathrm{m}$—taking $50\%$ longer.

    At $M_a = 0.2$ and $\Delta z = 1.0\,\mathrm{m}$, geometrically equidistant ($1.1180\,\mathrm{m}$) upstream ($-0.5\,\mathrm{m}$) and downstream ($+0.5\,\mathrm{m}$) sensors see effective ranges $1.2500\,\mathrm{m}$ and $1.0417\,\mathrm{m}$, shifting an uncorrected broadside side-mirror spot downstream by $\approx +0.21\,\mathrm{m}$. For amplitude calibration, free-field convective amplitude scales as $1/R^*_{mj}$ with $R^*_{mj} = \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}$, rather than $1/r_{c,mj}$.

2. **Amiet shear-layer refraction in open-jet wind tunnels**: When arrays stand in a quiet plenum outside an open jet, waves convect inside the jet and refract across the shear layer. **Amiet (1978)** models a thin shear layer as a planar vortex sheet and finds refraction point $\vec p_{\mathrm{sl}}$ via Fermat's least-time principle (just as light bends entering water, sound crossing a flow boundary follows the shortest-time bent path) minimizing $\tau_{mj} = \min_{\vec p_{\mathrm{sl}}}[\tau_{\mathrm{in}}(\vec p_j \to \vec p_{\mathrm{sl}}) + \|\vec r_m - \vec p_{\mathrm{sl}}\|_2 / c]$ alongside amplitude transmission corrections.

3. **ROSI de-Dopplerization for rotating sources**: Point a static acoustic camera at a spinning wind turbine or industrial fan and each sharp blade-tip trailing-edge source smears into a blurry luminous ring across the rotor disk, hiding which blade carries a defect. **ROSI (Rotating Source Identifier, Sijtsma et al. 2001)** grids the blade-fixed rotating frame and solves reception time $t_r$:

    $$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.
    \tag{12-35}$$

    Non-uniformly resampling raw waveforms at $t_r(t_e)$ with spreading and Doppler compensation maps signals into the blade-stationary frame prior to imaging (replacing Euclidean range by convective Eq. (12-34) in strong flows).

#### Spiral Acoustic Camera Array Design and Optical Overlay Registration

Commercial acoustic cameras and wind-tunnel arrays overwhelmingly adopt **Underbrink multi-arm logarithmic spirals** (Underbrink 2002) or Vogel spirals rather than regular grids. Regular grids repeat inter-sensor difference vectors and excite full-height **grating lobes** once wavelength drops below twice the spacing; multi-arm spirals spread 2D coarray lags non-redundantly, dispersing grating energy into a low floor and lowering **Maximum Sidelobe Level (MSL)** across octaves.

For a continuous uniformly filled circular disk of diameter $D$ at standoff $z$ under paraxial conditions, the lateral Rayleigh scale of conventional matched scanning is:

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D}.
\tag{12-36}$$

Substituting Fig. 62's $D = 0.4\,\mathrm{m}$, $z = 0.6\,\mathrm{m}$, and $f = 4\,\mathrm{kHz}$ yields $\Delta x \approx 15.7\,\mathrm{cm}$ as a filled-disk reference scale. Actual sparse arrays require evaluating their true PSF; refining grid spacing samples the same response more densely without narrowing mainlobes.

Overlaying acoustic maps onto optical photos maps homogeneous 3D scan coordinates $\tilde{\vec p}_j = [x_j, y_j, z_j, 1]^\top$ to pixel coordinates $\tilde{\vec u}_{\mathrm{px}} = [u_j, v_j, 1]^\top$ via the pinhole camera model:

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j,
\tag{12-37}$$

where $\mathbf K_{\mathrm{cam}} \in \mathbb{R}^{3\times 3}$ holds camera intrinsics (focal lengths and image-center pixels) and $[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}] \in \mathbb{R}^{3\times 4}$ is the array-to-camera rigid transform (relative 3D rotation and translation, reducing to a 2D homography on flat grids).

A subtle field hazard is **parallax shift from camera baseline offset combined with depth error**. Place the array center at $(0, 0, 0)$, the camera at $(b_{\mathrm{cam}}, 0, 0)$, and a real source at $(0, 0, z)$ while setting scan depth to $\hat z$. Tracing the camera ray through $(0, 0, \hat z)$ back to true plane $\zeta = z$ at $x_{\mathrm{proj}}$, similar right triangles give:

$$\frac{x_{\mathrm{proj}} - 0}{\hat z - z} = \frac{b_{\mathrm{cam}} - 0}{\hat z - 0}
\implies \Delta x_{\mathrm{par}} = |x_{\mathrm{proj}}| = b_{\mathrm{cam}}\left|1 - \frac{z}{\hat z}\right|.$$

On the assumed scan plane $\zeta = \hat z$, the offset is $b_{\mathrm{cam}}\lvert\hat z/z - 1\rvert$. With $b_{\mathrm{cam}} = 0.15\,\mathrm{m}$, $z = 1.0\,\mathrm{m}$, and $\hat z = 1.2\,\mathrm{m}$, the spot shifts $2.5\,\mathrm{cm}$ off the faulty part ($3.0\,\mathrm{cm}$ on the scan plane). Field setups therefore prefer a centered coaxial camera with laser rangefinding, or 3D CAD / Light Detection and Ranging (LiDAR) surface meshes.

#### Ultrasonic Industrial Leak and Partial-Discharge Acoustic Cameras

Inside an $85\,\mathrm{dBA}$ compressor hall, a $1\,\mathrm{mm}$ pinhole leak on a compressed-air line is completely drowned out by audible machinery rumble. Switching to a $20\text{–}100\,\mathrm{kHz}$ handheld ultrasonic camera makes that high-pressure turbulent jet—and high-voltage switchgear partial-discharge pulses—stand out cleanly above quiet ultrasonic background levels. Handheld cameras pair wideband Micro-Electro-Mechanical Systems (MEMS) microphones ($192\text{–}256\,\mathrm{kHz}$ sampling) with compact apertures $D \approx 15\text{–}20\,\mathrm{cm}$ to achieve sharp millimeter-wavelength resolution.

At $f = 40\,\mathrm{kHz}$ ($\lambda \approx 8.6\,\mathrm{mm}$) with $D = 0.18\,\mathrm{m}$, filled-disk Eq. (12-36) gives $\approx 5.8\,\mathrm{cm}$ at $z = 1.0\,\mathrm{m}$ (versus $\approx 58\,\mathrm{cm}$ at $4\,\mathrm{kHz}$). At very close standoffs (e.g., $z = 0.15\,\mathrm{m}$) paraxial assumptions break down, so actual resolution should be evaluated directly from the spherical-wave PSF.

Ultrasonic imaging adds two high-frequency physical constraints:

- **Atmospheric absorption $\alpha_{\mathrm{air}}(f)$**: Viscothermal loss and $\mathrm{O}_2/\mathrm{N}_2$ relaxation (ISO 9613-1) reach roughly $1\text{–}3\,\mathrm{dB/m}$ or higher across $40\text{–}100\,\mathrm{kHz}$ at room humidity. Quantitative multi-meter level estimates multiply Eq. (12-2) by $10^{-\alpha_{\mathrm{air}}(f) r_{mj}/20}$ (with $\alpha_{\mathrm{air}}$ in $\mathrm{dB/m}$).
- **Sub-centimeter spatial aliasing**: Half-wavelengths ($1.7\text{–}4.3\,\mathrm{mm}$) are smaller than MEMS packages, so regular grids trigger grating lobes. Handheld cameras therefore combine $64\text{–}128$-element irregular spirals with multi-frequency averaging where true peaks stay fixed while sidelobes shift with frequency.

Figure 166 brings spiral array layout, wind-tunnel shear-layer refraction, optical parallax, and Functional Beamforming sidelobe suppression together in one panorama.

![Figure 166: Industrial acoustic imaging panorama: 64-mic spiral array, shear-layer refraction, optical parallax, and Functional Beamforming](../figures_en/fig166_spiral_shear_parallax_funcbf.png)

Four field diagnostics align across Figure 166:

- **Panel (a) $64$-mic golden-angle spiral**: Spacing arms by $137.5^\circ$ breaks periodic symmetry and disperses high-frequency grating lobes.
- **Panel (b) Wind-tunnel shear-layer refraction**: Mainstream flow $U_0$ convects and refracts waves; without Amiet correction, straight-line projection shifts hotspots downstream.
- **Panel (c) Optical-to-array parallax**: For a fixed lens baseline $b$, near plane $z_1$ suffers a much wider parallax angle than far plane $z_2$, making measured depth $z$ vital for overlay accuracy.
- **Panel (d) Functional Beamforming $\mathbf R^{1/\nu}$**: Raising exponent $\nu$ from $1$ (dashed blue) to $4$ and $16$ (solid green) plunges single-source sidelobes below $-50\,\mathrm{dB}$.

#### Part B: Fast Sidelobe Suppression, Advanced Solvers, and Open-Source Interface Checks

Once propagation physics are verified, select specialized solvers for speed, coherence, or directivity and audit library conventions.

#### Functional Beamforming: Suppressing Sidelobes via Fractional CSM Powers [★★ Advanced]

Field work often demands real-time map refresh rates without hundreds of iterations alongside strong sidelobe suppression. Dougherty's **Functional Beamforming (FB)** achieves this via a spectral-decomposition operator ([Dougherty 2014](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)).

Write orthonormal eigendecomposition $\mathbf R = \sum_{m=1}^M \lambda_m \vec u_m \vec u_m^H$ of full PSD $\mathbf R \succeq 0$ ($\lambda_m \ge 0$, $\vec u_m^H\vec u_{m'} = \delta_{mm'}$).

For exponent $\nu \ge 1$ (`gamma` in Acoular), form $\mathbf R^{1/\nu}$, evaluate compressed quadratic forms with unit steering vectors $\tilde{\vec a}_i = \vec a_i / \|\vec a_i\|_2$, raise to power $\nu$, and divide by $\|\vec a_i\|_2^2$ to restore reference scale Eq. (12-8):

$$\begin{aligned}
\mathbf R^{1/\nu}
&=\sum_{m=1}^{M}\lambda_m^{1/\nu}\vec u_m\vec u_m^H,\\
\tilde{\vec a}_i&=\frac{\vec a_i}{\|\vec a_i\|_2},\qquad
b_{\mathrm{FB},i}(\nu)=\frac{1}{\|\vec a_i\|_2^2}
\bigl(\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i\bigr)^\nu.
\end{aligned}\tag{12-38}$$

Walk through the four steps of Eq. (12-38):

- **Fractional power $\mathbf R^{1/\nu}$**: This takes the **eigenvalue root**—keeping every orthonormal eigenvector $\vec u_m$ unchanged while compressing eigenvalues to $\lambda_m^{1/\nu}$, **not** taking entry-wise $\nu$-th roots of matrix elements—narrowing dynamic spread across modes.
- **Unit-vector scan $\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i$**: Expands to $\sum_{m=1}^M \lambda_m^{1/\nu}|\tilde{\vec a}_i^H\vec u_m|^2$, weighting each mode by directional projection $|\tilde{\vec a}_i^H\vec u_m|^2 \in [0, 1]$.
- **Outer power $(\cdots)^\nu$**: In the single-source example below, this step restores the on-source eigenvalue $(\lambda_1^{1/\nu})^\nu = \lambda_1$. At a grid point with a different steering direction, it raises the directional projection factor to the power $\nu$. If two grid points have proportional steering vectors, both unit-vector projection factors equal $1$ and this step cannot distinguish the points.
- **Scale factor $1/\|\vec a_i\|_2^2$**: Restores reference-point mean-square pressure units matching Eq. (12-8) (e.g., $\lambda_1 / \|\vec a_1\|_2^2 = q_1$ on-source).

Check two immediate cases: at $\nu = 1$, $\mathbf R^{1} = \mathbf R$ and $\tilde{\vec a}_i / \|\vec a_i\|_2 = \vec w_i$ recover conventional beamforming $b_{\mathrm{FB},i}(1) = b_i$.

For a single noiseless point source $\mathbf R = q_1\vec a_1\vec a_1^H$, the sole nonzero eigenvalue is $\lambda_1 = q_1\|\vec a_1\|_2^2$ ($\vec u_1 = \tilde{\vec a}_1$).

At node $i = 1$, $|\tilde{\vec a}_1^H\tilde{\vec a}_1| = 1$ preserves exact peak $b_{\mathrm{FB},1}(\nu) = q_1$, while equal-norm sidelobes $|\tilde{\vec a}_i^H\tilde{\vec a}_1|^2 < 1$ drop to power $\nu$—turning $-6\,\mathrm{dB}$ into $-12\,\mathrm{dB}$ at $\nu = 2$ and $-24\,\mathrm{dB}$ at $\nu = 4$ ([E12-17](#e12-17)).

Keep three physical boundaries in mind when using Functional Beamforming:

1. **Incompatible with Diagonal Removal**: Real fractional powers require non-negative eigenvalues ($\lambda_m \ge 0$). Zeroing the diagonal (§12.6) introduces negative eigenvalues where real roots break down, so Acoular's `BeamformerFunctional` locks `r_diag = False`.
2. **Multi-source integrated power is not conserved**: For $\nu > 1$, $(\mathbf R_1 + \mathbf R_2)^{1/2} \ne \mathbf R_1^{1/2} + \mathbf R_2^{1/2}$. Multi-source FB outputs neither sum single-source maps linearly nor recover total power via PSF column sums ([E12-18](#e12-18)).
3. **Off-grid weak sources suffer exponential attenuation**: In general, $b_{\mathrm{FB},i} = \bigl(\sum_m\lambda_m^{1/\nu}|\vec u_m^H\tilde{\vec a}_i|^2\bigr)^\nu / \|\vec a_i\|_2^2$. Suppose a weak source of true power $q_2$ defines one eigenmode $\lambda_2$, while discrete scan unit vector $\vec v_{\mathrm{s}}$ has off-grid energy capture ratio $\eta = |\vec v_{\mathrm{s}}^H\vec v_{\mathrm{t}}|^2 \in [0, 1]$ against true unit vector $\vec v_{\mathrm{t}}$. When $\vec v_{\mathrm{s}}$ is orthogonal to other signal modes and the remaining $1 - \eta$ spills into the nullspace, the compressed scan captures $\eta\lambda_2^{1/\nu}$; raising to power $\nu$ gives $(\eta\lambda_2^{1/\nu})^\nu = \eta^\nu\lambda_2$, which under equal column norms ($\lambda_2=q_2\|\vec a_i\|_2^2$) divides by $\|\vec a_i\|_2^2$ to yield $\eta^\nu q_2$. General non-orthogonal scenes must sum all modal projections explicitly.

The table below pairs the sidelobe gain of [E12-17](#e12-17) ($P_{21} = 1/4$) against the off-grid weak-source penalty of [E12-18](#e12-18) ($\eta = 0.8$) across exponent $\nu$:

| Exponent $\nu$ | Single-Source Sidelobe ($P_{21} = 1/4$) | Off-Grid Weak-Source Factor $\eta^\nu$ ($\eta = 0.8$) | Off-Grid Underestimation ($\mathrm{dB}$) |
|---|---:|---:|---:|
| $1$ (conventional) | $-6.02\,\mathrm{dB}$ | $0.800$ | $-0.97\,\mathrm{dB}$ |
| $2$ (square root) | $-12.04\,\mathrm{dB}$ | $0.640$ | $-1.94\,\mathrm{dB}$ |
| $4$ (fourth root) | $-24.08\,\mathrm{dB}$ | $0.410$ | $-3.88\,\mathrm{dB}$ |
| $8$ (high sharpening) | $-48.16\,\mathrm{dB}$ | $0.168$ | $-7.75\,\mathrm{dB}$ |

**Core Mathematical Comparison Across the Six Backbone Imaging Algorithms.** Having derived all six backbone algorithms, the table below compares their mathematical objectives, reliance on theoretical PSFs, Diagonal Removal (DR) compatibility, and regional power conservation side by side:

| Backbone Algorithm | Objective & Operating Domain | Relies on Theoretical PSF? | Supports DR? | Regional Power Conservation | Core Trade-Offs & Best Use |
|---|---|---|---|---|---|
| Conventional DAS (§12.4) | Per-node quadratic form $b_i = \vec w_i^H\hat{\mathbf R}\vec w_i$ (scan domain) | No (steering weights only) | Yes (with Eq. (12-16) scaling) | No (overlapping lobes double-count power) | Fastest baseline for previews; limited by Rayleigh width and high sidelobes |
| DAMAS (§12.5) | Projected Gauss–Seidel (matches full-CSM $\|\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$) | Yes (strongly relies on $\mathbf P$) | Yes (requires matching DR PSF) | Conserved for incoherent, on-grid matched sources | Clean sidelobe removal and clear units; slow on dense grids and sensitive to mismatch |
| Scan-Domain NNLS (§12.5) | Minimizes scan residual $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$ (scan domain) | Yes (strongly relies on $\mathbf P$) | Yes (keep signed negative scans) | Conserved under matched model | Optimal scan-map fit; compresses CSM phase structure and differs from DAMAS optimum |
| CMF (§12.7) | Minimizes matrix residual $\|\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$ (extensible with $\sigma^2, \ell_1$) | No (uses steering outer-product dictionary) | Yes (zero diagonals consistently) | Conserved without $\ell_1$ cap; bounded under $\ell_1$ | Retains full CSM phase info and adds noise/sparsity priors easily; heavier on large grids |
| CLEAN-SC (§12.8) | Iteratively strips empirical rank-one components coherent with scan peaks | No (extracts empirical coherent vector) | Yes (needs Eq. (12-27) inner loop) | Conserved for isolated incoherent sources; close sources share pass-1 leakage | Much faster than DAMAS and robust to mild mismatch; merges coherent reflections into one strip |
| Functional Beamforming (§12.11) | Scans eigenvalue power $\hat{\mathbf R}^{1/\nu}$ ($\hat{\mathbf R}\succeq 0$) then raises output to $\nu$ | No (one eigendecomposition + scan) | No (negative eigenvalues break real roots) | No (nonlinear matrix roots break multi-source additivity) | Non-iterative exponential sidelobe suppression for real-time views; attenuates off-grid weak sources by $\eta^\nu$ |

#### Which Link Each Advanced Imaging Method Modifies [★★★ Specialized]

When field conditions move beyond "stationary, incoherent, isotropic monopole, quiescent free field" or dense grids bottleneck compute, the 14 advanced methods group cleanly across four physical dimensions:

**Dimension 1: Speed and Non-Iterative Sharpening (Large Grids & Real-Time Refresh)**

| Method | Model or Algorithmic Link Modified | Target Regime and Engineering Boundaries |
|---|---|---|
| DAMAS2 / FFT-NNLS / FFT-RL (FFT-accelerated Richardson–Lucy) | Approximates PSF as shift-invariant over moderate view angles, replacing dense products with 2D FFT convolution | Accelerates DAMAS by $10^2\text{–}10^3\times$ (Dougherty 2005; Ehrenfried & Koop 2007); shift invariance breaks down at wide near-field angles or strong 3D depth variation |
| Orthogonal Beamforming (OBF) | Eigendecomposes full CSM, scans each orthogonal mode separately, and assigns eigenvalue power to its peak node | Recovers absolute source levels quickly without deconvolution loops (Sarradj 2010); requires distinct strengths and incoherent sources |
| Functional Beamforming (FB) | Raises full PSD CSM eigenvalues to power $1/\nu$ via Eq. (12-38), scans, and restores power $\nu$ | Non-iterative $\nu$-th-power sidelobe suppression; breaks multi-source linearity and integrated power conservation, underestimating off-grid weak sources |
| Neural Acoustic Imaging | Trains Convolutional Neural Network (CNN), U-Net, or unrolled-deconvolution networks mapping dirty maps or CSMs directly to sharp maps | Millisecond single-pass real-time mapping (Ma & Liu 2019; Castellini et al. 2021); weak cross-array generalization and no automatic power conservation |

**Dimension 2: Source Coherence and Close-Neighbor Coupling (Reflections & Broadband Jets)**

| Method | Model or Algorithmic Link Modified | Target Regime and Engineering Boundaries |
|---|---|---|
| DAMAS-C / CMF-C (Correlated-source extensions) | Expands diagonal source powers to a full source covariance matrix with inter-source cross-spectra | Specular reflections or shaft-coherent sources (Yardibi et al. 2008); exploding unknowns require PSD and sparsity constraints |
| High-Resolution CLEAN-SC (HR-CLEAN-SC) | Picks mainlobe source markers less polluted by neighbor sidelobes to extract $\vec h$, then re-scans to update peak location | Reduces first-pass crosstalk and peak shift for close sources (Sijtsma & Snellen 2016); destabilizes if markers sit where target response is weak |
| TIDY (time-domain counterpart of CLEAN-SC) | Executes CLEAN-SC-style coherent stripping in the time domain using Cross-Correlation Matrices (CCM) | Targets high-speed jets, shocks, and non-stationary broadband transients (Dougherty & Podboy 2009); cost grows with delay window |

**Dimension 3: Beyond Static Free-Field Monopoles (Flow, Rotation, Directivity & Holography)**

| Method | Model or Algorithmic Link Modified | Target Regime and Engineering Boundaries |
|---|---|---|
| SODIX (Source Directivity Modeling in the CSM) | Fits non-negative directional radiation amplitudes for every source–microphone pair on a fixed grid | Directive sources violating monopole isotropy (Funke et al. 2014); $J \times M$ parameters; spatial/directional smoothing is optional, and zero-regularization formulations exist |
| ROSI rotating/moving source imaging | Resamples waveforms at retarded emission times Eq. (12-35) to de-Dopplerize into a co-moving frame | Fans, propellers, turbine blades, and pass-by noise (Sijtsma et al. 2001); static time-averaged CSM invalid |
| Flow-field & shear-layer imaging | Recomputes steering vectors with convective distance Eq. (12-34) and Amiet (1978) shear-layer refraction | Out-of-flow phased arrays in wind tunnels; uncorrected refraction shifts apparent sources downstream |
| Nearfield Acoustic Holography (NAH) | Captures evanescent waves (non-propagating near-field waves decaying exponentially off the surface) at $z \ll \lambda$ and back-propagates surface pressure and velocity | Breaks half-wavelength diffraction limit (Maynard et al. 1985; Williams 1999); requires dense sub-wavelength sampling and wavenumber regularization |
| Spherical Harmonic Conventional Beamforming (SH-CBF) | Projects rigid spherical-array pressures onto Spherical Harmonics (SH), equalizes radial scattering, and scans $4\pi$ space | Cabin Buzz, Squeak, and Rattle (BSR) and panoramic aircraft acoustic cameras; bounded by aliasing $N \approx \kappa r$ and low-frequency radial-inverse noise gain ([Appendix C, §18.6](18_appendix-advanced-math.md#sec-18-6), [Chapter 5, §5.8](05_beamforming.md#sec-5-8), [Chapter 14, §14.2](14_spatial-wearable-arrays.md#sec-14-2)) |

**Dimension 4: Gridless Localization and Automatic Sparsity Tuning**

| Method | Model or Algorithmic Link Modified | Target Regime and Engineering Boundaries |
|---|---|---|
| Gridless Atomic Norm Minimization (ANM) | Drops fixed grids to jointly optimize continuous source locations and powers via Semidefinite Programming (SDP) or continuous refinement | Eliminates §12.9 off-grid splitting and basis mismatch (Xenaki & Gerstoft 2015; Chardon 2021); Toeplitz SDP scales tightly with sensor count and shift structure |
| Sparse Bayesian Learning (SBL) | Assigns each grid node prior variance $\gamma_j$ and maximizes marginal likelihood to infer sparse powers and noise variance | Reduces manual tuning vs. fixed $\ell_1$ budget Eq. (12-24) (Gerstoft et al. 2016); repeated matrix inversions run slower than CLEAN-SC |

Match each field pathology to the right extension (for comparative benchmarks on datasets B1–B12, see [Merino-Martínez et al. 2019](https://doi.org/10.1007/s13272-019-00383-4)):

- **Strong coherent reflections or shaft-locked excitation**: Scalar incoherent Eq. (12-17) fails ([E12-04](#e12-04)); switch to DAMAS-C or CMF-C modeling inter-source cross-spectra explicitly.
- **Closely spaced sources causing first-pass shift**: Use HR-CLEAN-SC to extract $\vec h$ at cleaner mainlobe markers before re-scanning peak coordinates.
- **Directive sources or ultra-close vibrating surfaces**: Consider SODIX for non-monopole directivity; when standoff satisfies $z \ll \lambda$ with full surface coverage, use Nearfield Acoustic Holography (NAH) rather than phased-array deconvolution.
- **Real-time refresh on large dense grids**: Favor CLEAN-SC, OBF, Functional Beamforming, or shift-invariant DAMAS2 / FFT-NNLS, noting any trade-off in regional power conservation.

#### Audit Open-Source Library Interfaces Item by Item

When calling open-source libraries such as [Acoular](https://github.com/acoular/acoular) or the authors' [DAMAS / CMF reference code](https://github.com/gilleschardon/DAMAS), matching class names do not guarantee identical normalizations. Verify three checks on small analytical inputs first (full audits live in the [Spatial & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md)):

1. **Conjugation, spectral units, DR, and flow flags**: Check whether the CSM uses $\vec x\vec x^H$ or transpose, whether $\epsilon_k$ and $\Delta f$ are already applied, whether `r_diag` defaults to on, and whether scan maps, PSFs, Sarradj weights, flow switches, band widths, and complex phase calibration match.
2. **CLEAN-SC branch scaling and CMF $\sqrt{2}$ / intercept**: Confirm single-source full-CSM CLEAN-SC converges to true power without DR scaling; for generic regression CMF solvers, verify $\sqrt{2}$ on upper-triangular real/imaginary parts and `fit_intercept=False`.
3. **Active-set uniqueness flags**: `unique=True` from an active-set NNLS solver typically certifies positive definiteness only on the active support, not global uniqueness over the full dictionary ([E12-16](#e12-16)).

<a name="sec-12-12"></a>

### 12.12 Using This Chapter's Code and Audio Assets

> **Companion Code, Synthetic Audio, and Reproducibility**: Pure-NumPy kernels live in [the acoustic imaging core module](../codes/chapters/ch12/core/imaging.py) and [the Functional Beamforming core module](../codes/chapters/ch12/core/functional_beamforming.py); run `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` from the repository root to verify all 18 exercises (`E12-01`–`E12-18`) read-only.
>
> Deterministic $24\,\mathrm{kHz}$ sinusoidal comparison audio (for verifying phase-coded incoherence versus coherent mismatch, not real wind-tunnel recordings; auditable via `generate_imaging_audio --check`): [Source 1](../codes/chapters/ch12/imaging_audio/source_1.wav) | [Source 2: Phase-Coded](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) | [Source 2: Coherent](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) | [2-Ch Array: Phase-Coded](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) | [2-Ch Array: Coherent](../codes/chapters/ch12/imaging_audio/array_coherent.wav) | [Standalone Audio Manifest](../codes/chapters/ch12/imaging_audio/MANIFEST.json).
>
> Full synthesis parameters, three-tier (analytical / float / PCM) scoring conventions, and open-source library interface audits are archived in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and the [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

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

**Solution.** Writing $x[n] = \operatorname{Re}\{0.2 e^{\mathrm{j}2\pi n / 12}\}$ gives peak phasor $z = 0.2$. Since $\cos^2$ averages to $1/2$ over full periods, mean-square power is $0.2^2 / 2 = 0.02$ (RMS amplitude $0.2 / \sqrt{2} \approx 0.14142136$).

Outer product $z z^* = 0.04$ overestimates power by **$2\times$**; dividing by $2$ via Eq. (12-4) (or using $s = z / \sqrt{2}$) restores $0.02$.

Doubling all channels multiplies both sides of $\vec x\vec x^H$ by $2$, scaling the CSM by **$4\times$** ($+6.0206\,\mathrm{dB}$). Division by $2$ applies strictly to interior tones; see [E12-11](#e12-11) for DC/Nyquist and §12.11 for $\mathrm{Pa}$ calibration.

<a id="e12-02"></a>

#### E12-02: Is One Bidirectional DAMAS Iteration Identical to One Forward Sweep?

**Problem.** From $\vec 0$ on Eq. (12-11), compare the first two passes of forward sweeps vs. bidirectional DAMAS, and explain why Fig. 63(a)'s log-error curves run parallel for $J = 2$. What happens if $\mathbf P, \vec b$ double while $P_{ii}$ division is omitted? Finally, set off-diagonal coupling to $0.99$ and explain slow convergence.

**Solution.** Forward sweeps give $[17/16, 15/64]^\top$ and $[257/256, 255/1024]^\top$ (§12.5). Under bidirectional DAMAS, Iteration 1 runs forward to $[17/16, 15/64]^\top$ and reverses: Node 2 re-evaluates to $15/64$ (boundary idempotent), then Node 1 updates to $17/16 - \frac{1}{4}\times\frac{15}{64} = 257/256$, ending at $[257/256, 15/64]^\top$.

Iteration 2's forward half re-evaluates Node 1 unchanged and updates Node 2 to $255/1024$; its reverse half keeps Node 2 unchanged and advances Node 1 to $4097/4096$, ending at $[4097/4096, 255/1024]^\top$.

Thus on $J = 2$, aside from Iteration 1's extra $q_1$ step giving a constant $4\times$ lead (error $1/64$ vs. $1/16$), every iteration performs two alternating updates contracting error by $1/16$, making Fig. 63(a)'s log curves parallel. For $J \ge 3$, bidirectional iterations run $2J - 2$ effective updates, nearly twice the work of a forward sweep.

Scaling $\mathbf P$ and $\vec b$ by $2$ ($P_{ii} = 2$) cancels in Eq. (12-12); hardcoding $P_{ii} \equiv 1$ breaks source scaling.

At coupling $0.99$, eigenvalues become $1.99$ and $0.01$ (condition number $199$) with contraction $0.99^2 = 0.9801$: after $100$ forward sweeps, estimates sit at $[1.03383325, 0.21650508]^\top$, still short of $[1, 0.25]^\top$.

<a id="e12-03"></a>

#### E12-03: Does Time-Domain Orthogonality Guarantee Spectral Incoherence?

**Problem.** Equal-frequency $\cos(\Omega_{\mathrm{d}} n)$ and $\sin(\Omega_{\mathrm{d}} n)$ have zero real inner product over full periods—does their single-bin complex cross-spectrum vanish? Contrast cross-block phase coding against single-block coherence on our $20$-block WAVs.

**Solution.** **No.** With RMS phasors $s_1 = 1$ and $s_2 = -\mathrm{j}/2$, cross-spectrum $s_1 s_2^* = +\mathrm{j}/2 \ne 0$ has coherence $1$ ($100\%$ coherent). Time-domain orthogonality zeroes only the **real part**, leaving pure imaginary $+\mathrm{j}/2$ to interfere spatially:

$$\begin{aligned}
b_1&=\frac{17}{16}-\frac{\sqrt{3}}{4}\approx 0.62948730,\\
b_2&=\frac{1}{2}-\frac{\sqrt{3}}{4}\approx 0.06698730.
\end{aligned}$$

Inverting with incoherent $\mathbf P$ even yields negative power:

$$\vec q_{\mathrm{wrong}}=\begin{pmatrix}
1-\sqrt{3}/5\\
1/4-\sqrt{3}/5
\end{pmatrix}\approx\begin{pmatrix}
0.65358984\\
-0.09641016
\end{pmatrix}.$$

Clamping negative values merely inflates residuals without fixing omitted quadrature cross-spectra.

In our phase-coded WAVs, each individual block remains fully coherent; Eq. (12-6) holds over the $20$-block average solely because Source 2 alternates polarity across blocks (with tiny 16-bit quantization residuals preserved in read-back checks).

<a id="e12-04"></a>

#### E12-04: Does Zero Scan Residual Prove Accurate Source Powers?

**Problem.** Solve incoherent $\mathbf P\vec q = \vec b$ on coherent observation Eq. (12-28), contrasting scan residual against full-CSM Frobenius residual; what metadata should accompany coherence sweeps?

**Solution.** Solving $q_1 + q_2 / 4 = 21/16$ and $q_1 / 4 + q_2 = 3/4$ gives $q_1 = 6/5 = 1.20$ and $q_2 = 9/20 = 0.45$ with **exact zero scan residual**.

Reconstructing incoherent CSM Eq. (12-6) yields equal diagonals $33/20$ and upper-right entry $39/40 + \mathrm{j}9\sqrt{3}/40$. Subtracting true $\mathbf R_{\mathrm{coh}}$ in Eq. (12-28) leaves diagonal errors $-3/5, +9/10$ and off-diagonal error $-3/20 - \mathrm{j}3\sqrt{3}/20$, totaling via Eq. (12-18):

$$\begin{aligned}
\|\mathbf E\|_F^2&=(-0.6)^2+0.9^2+2(9/400+27/400)\\
&=\frac{9}{25}+\frac{81}{100}+\frac{72}{400}=\frac{27}{20}=1.35.
\end{aligned}$$

This large CSM residual exposes coherence mismatch immediately (true marginal powers stay $1$ and $0.25$). Always archive ground-truth source covariances and $\gamma$ when sweeping coherence (Fig. 63(b)) to distinguish deterministic sweeps from random Monte Carlo draws.

<a id="e12-05"></a>

#### E12-05: Duplicate Columns, Off-Grid Splitting, and the 2D 441-Node Benchmark

**Problem.** (1) List three non-negative exact solutions for $\mathbf P = \vec 1\vec 1^\top$ and $\vec b = [1.25, 1.25]^\top$; (2) invert unit off-grid source $[1, e^{-\mathrm{j}\pi/3}]^\top$ on our two-node dictionary; (3) verify Fig. 62's peak shift and 441-pixel sum.

**Solution.** Auditing all three discretization effects:

1. **Duplicate-column non-uniqueness**: Any $q_1 + q_2 = 1.25$ with $q_1, q_2 \ge 0$ solves $\mathbf P\vec q = \vec b$, such as $[1, 0.25]^\top$, $[0.75, 0.5]^\top$, and forward-DAMAS output $[1.25, 0]^\top$.
2. **Off-grid single-source splitting**: Unit source $\vec a_{\mathrm{true}} = [1, e^{-\mathrm{j}\pi/3}]^\top$ gives $b_1 = b_2 = 3/4$. Inverting Eq. (12-11) yields $\vec q = [3/5, 3/5]^\top$: scan residual is zero, yet total power inflates $20\%$ to $1.2$, and CSM squared residual is $0.4$ (relative error $\sqrt{0.1} \approx 0.31622777$). Do not mistake single-source splitting for twin sources.
3. **2D $441$-node benchmark**: $8$-mic ring ($r = 0.2\,\mathrm{m}, z = 0$, $c = 343\,\mathrm{m/s}, f = 4\,\mathrm{kHz}$) scanning $21 \times 21$ nodes on $z = 0.6\,\mathrm{m}$ (step $0.03\,\mathrm{m}$) with incoherent sources at $(\mp 0.15, 0, 0.6)\,\mathrm{m}$ ($1.0, 0.25$). Cross-PSF is $\approx 0.25508837$, scan readings are $1.06377209$ and $0.50508837$, the weak peak shifts $0.03\,\mathrm{m}$ to $(0.18, 0, 0.6)\,\mathrm{m}$, and all $441$ raw pixels sum to $72.17393775 \gg 1.25$.

<a id="e12-06"></a>

#### E12-06: Can the Original PSF Still Be Used After Diagonal Removal?

**Problem.** Zero the diagonal of §12.8's incoherent two-source CSM and multiply by two-mic factor $2$: find $\vec b_{\mathrm{DR}}$, consistent $\mathbf P_{\mathrm{DR}}$, and eigenvalues of $\mathbf R_{\mathrm{trim}}$; then test factor $2$ on near-field $[1, 2]^\top$.

**Solution.** With $\|\vec w_i\|_2^2 = 1/2$ and diagonal $5/4$ in Eq. (12-10) and §12.8, zeroing the diagonal subtracts $5/8$ to give $[7/16, -1/8]^\top$; scaling by $2$ gives $\vec b_{\mathrm{DR}} = [7/8, -1/4]^\top$.

Applying the same DR operator to each unit template yields negative-off-diagonal DR PSF:

$$\mathbf P_{\mathrm{DR}}=2\mathbf P-\vec 1\vec 1^\top
=\begin{pmatrix}1 & -1/2\\-1/2 & 1\end{pmatrix}.$$

Checking $\mathbf P_{\mathrm{DR}}[1, 1/4]^\top = [7/8, -1/4]^\top = \vec b_{\mathrm{DR}}$ confirms exact consistency; full-CSM $\mathbf P$ fails outright. Off-diagonal modulus is $\sqrt{13}/4$, giving indefinite eigenvalues $\pm\sqrt{13}/4 \approx \pm 0.90138782$; keep signed $-1/4$ unclamped before inversion.

On unequal near-field $\vec a = [1, 2]^\top$ ($\vec w = [1/5, 2/5]^\top$), DR scan drops to $8/25 = 0.32$; exact Eq. (12-16) requires $\gamma = 25 / (25 - 17) = 25/8$ instead of constant $2$.

<a id="e12-07"></a>

#### E12-07: How Channel Gain Calibration Restores Absolute Scan Scale

**Problem.** A source arrives as $[1, 1]^\top$ while Mic 2 has uncalibrated gain $g \in \{0.5, 1, 2\}$. Evaluate equal-weight scan $[1/2, 1/2]^\top$ before and after applying $\mathbf K = \operatorname{diag}(1, 1/g)$ via Eq. (12-33).

**Solution.** Uncalibrated $\vec d = [1, g]^\top$ gives beam amplitude $(1 + g)/2$ and scan power $(1 + g)^2 / 4 \in \{0.5625, 1, 2.25\}$.

Applying $\mathbf R_{xx} = \mathbf K\mathbf R_{dd}\mathbf K^H$ restores $\vec 1\vec 1^\top$ and unit scan power $1$ for all $g$ (omitting right-hand $\mathbf K^H$ breaks Hermitian symmetry). Note that post-amplifier noise variance scales by $1/g^2$ alongside acoustic pressure.

<a id="e12-08"></a>

#### E12-08: Regional Power Sums, dB Conversion, and Actual PCM Read-Back

**Problem.** Referenced to digital power $1$, compare $\mathrm{dB\ re}\ 1$ of true power sum vs. raw scan sum on our two-node benchmark, check averaging individual dB values, and cross-check WAV read-back.

**Solution.** True sum $1.25$ gives $+0.96910013\,\mathrm{dB\ re}\ 1$, whereas raw scan sum $1.5625$ inflates to $+1.93820026\,\mathrm{dB\ re}\ 1$ ($+0.97\,\mathrm{dB}$ overlap bias).

Averaging per-source levels ($0$ and $-6.02059991\,\mathrm{dB\ re}\ 1$) yields $-3.01029996\,\mathrm{dB\ re}\ 1$—the geometric mean $0.5$, not total power.

In companion WAVs, peak amplitudes $0.2, 0.1$ give analytical powers $0.02, 0.005$ (true sum $0.025$, scan sum $0.03125$), matched up to 16-bit quantization in the audio manifest's `pcm_measurements` record.

<a id="e12-09"></a>

#### E12-09: Step-by-Step Full-CSM CLEAN-SC Stripping

**Problem.** (1) On $\mathbf R = 2\,\vec 1\vec 1^\top$ ($\vec w = \vec 1 / 2, \phi = 0.6$), compute Passes 1–3 and Pass 20; (2) run two $\phi = 1$ passes on §12.8's incoherent two-source CSM to check if driving $\mathbf D_2 = \mathbf 0$ recovers $[1, 1/4]^\top$.

**Solution.** Evaluating Eq. (12-25):

1. **Single-source decay**: Pass 1 logs $\phi B_1 = 1.2$ ($B_1 = 2, \vec h_1 = \vec 1$) and scales residual by $0.4$; Pass 2 logs $0.48$ (total $1.68$); Pass 3 logs $0.192$ (total $1.872$). At Pass 20, total clean power reaches $2(1 - 0.4^{20}) \approx 1.9999999780$ with residual peak $2.1990 \times 10^{-8}$.
2. **Two-source exact zeroing at $\phi = 1$**: Pass 1 (§12.8) logs $B_1 = 17/16$, leaving $\mathbf D_1 = \frac{3}{17}[1,-1]^\top[1,-1]$. Pass 2 scans $0$ at Node 1 and $B_2 = \frac{3}{68}|1 - e^{-\mathrm{j}2\pi/3}|^2 = 9/68$ at Node 2, driving $\mathbf D_2 = \mathbf 0$ identically. Yet clean-map values $[17/16, 9/68]^\top \approx [1.0625, 0.13235]^\top$ miss $[1, 0.25]^\top$ (even channel-averaged traces $\operatorname{tr}(\mathbf G_{\mathrm{sc},1})/2 = 73/68$ and $\operatorname{tr}(\mathbf G_{\mathrm{sc},2})/2 = 12/68$, while summing to $1.25$, redistribute power via Pass 1 crosstalk).

<a id="e12-10"></a>

#### E12-10: Exact Frobenius Norm, Unweighted Half-Triangle, and Unphysical Intercepts

**Problem.** Fit $q\vec a\vec a^H$ ($\vec a = [1, 2]^\top$) to $\mathbf R = \operatorname{diag}(1, 10)$ under Eq. (12-18) vs. omitting $\sqrt{2}$ on upper-triangle entries; does adding an all-ones intercept column model physical white noise?

**Solution.** Template $\vec a\vec a^H$ has diagonals $1, 4$ and off-diagonals $2$. Exact Frobenius cost Eq. (12-18) is:

$$\begin{aligned}
F(q)&=(q-1)^2+(4q-10)^2+2(2q-0)^2\\
&=25q^2-82q+101,
\end{aligned}$$

minimized at $50q - 82 = 0 \Rightarrow q^\star = 41/25 = 1.64$ (minimum $33.76$).

Dropping $\sqrt{2}$ changes cost to $21q^2 - 82q + 101$, biasing $q$ to $41/21 \approx 1.95238095$.

Adding an all-ones intercept $[1, 1, 1, 1]^\top$ alongside unweighted $[1, 4, 2, 0]^\top$ against $[1, 10, 0, 0]^\top$ gives $q = 87/35 \approx 2.48571429$ and intercept $-1.6$, injecting $-1.6$ into off-diagonal cross-spectra rather than physical white noise $[1, 1, 0, 0]^\top$ ([E12-14](#e12-14)).

<a id="e12-11"></a>

#### E12-11: Window Energy, PSD Normalization, and Endpoint Folding Factors

**Problem.** At $f_s = 24000\,\mathrm{Hz}$ and $N = 24$, evaluate one-sided bin powers via Eq. (12-5) for $x[n] = 0.2\cos(2\pi \cdot 2n / 24)$ under rectangular vs. periodic Hann windows; then verify $\epsilon_k$ at DC ($0.2$) and Nyquist ($0.2(-1)^n$).

**Solution.** Bin spacing is $\Delta f = 1000\,\mathrm{Hz}$. Under a rectangular window ($v[n] = 1, U = 24$), bin $k = 2$ ($2000\,\mathrm{Hz}$) has FFT magnitude $2.4$; with $\epsilon_2 = 2$, Eq. (12-5) gives bin power $\frac{2 \times 2.4^2}{576} = 0.02$ and PSD $2 \times 10^{-5}\ \mathrm{Hz}^{-1}$, zero elsewhere.

Under periodic Hann $v[n] = \frac{1}{2}(1 - \cos(2\pi n / 24))$ ($U = 9$), product-to-sum splits $x_v[n] = v[n]x[n]$ into three tones:

$$x_v[n]=0.1\cos\!\left(\frac{2\pi\cdot 2n}{24}\right)
-0.05\cos\!\left(\frac{2\pi n}{24}\right)
-0.05\cos\!\left(\frac{2\pi\cdot 3n}{24}\right).$$

FFT magnitudes at $k = 1, 2, 3$ are $0.6, 1.2, 0.6$, giving bin powers $\frac{1}{300}, \frac{1}{75}, \frac{1}{300}$ via Eq. (12-5) ($NU = 216$). Summing all three bins restores $\frac{1 + 4 + 1}{300} = 0.02$ identically.

At endpoints under the rectangular window, DC ($k = 0$) and Nyquist ($k = 12$) both have FFT magnitude $4.8$; with $\epsilon_0 = \epsilon_{12} = 1$, Eq. (12-5) yields $\frac{1 \times 4.8^2}{576} = 0.04 = 0.2^2$ directly.

<a id="e12-12"></a>

#### E12-12: Why Shifting the Reference Point Leaves the Physical CSM Invariant

**Problem.** In [E12-05](#e12-05)'s 2D setup with sources at $(\mp 0.15, 0, 0.6)\,\mathrm{m}$, move the reference from $(0, 0, 0)$ to $(0, 0, 0.2)\,\mathrm{m}$: compute rescaled $\vec q'$ and prove $\mathbf R$ stays unchanged.

**Solution.** Squared reference distances shift from $r_0^2 = 0.3825\,\mathrm{m}^2$ to $r_1^2 = 0.1825\,\mathrm{m}^2$, scaling mean-square reference pressure by $r_0^2 / r_1^2 = 153 / 73$:

$$\vec q'=\frac{153}{73}\begin{pmatrix}1\\1/4\end{pmatrix}
=\begin{pmatrix}153/73\\153/292\end{pmatrix}
\approx\begin{pmatrix}2.09589041\\0.52397260\end{pmatrix}.$$

With $\delta_r = r_1 - r_0$ and $\eta_0 = (r_1/r_0)e^{\mathrm{j}\kappa\delta_r}$ in Eq. (12-2), $\vec a'_j = \eta_0\vec a_j$ and $s'_j = \eta_0^{-1} s_j$ cancel identically in $\vec a'_j s'_j = \vec a_j s_j$ and $q'_j\vec a'_j(\vec a'_j)^H = q_j\vec a_j\vec a_j^H$.

<a id="e12-13"></a>

#### E12-13: Which Quantities Multiply Bandwidth and Cell Area?

**Problem.** (1) Integrate two bins with PSDs $0.01, 0.02\ \mathrm{Hz}^{-1}$ over widths $100, 200\,\mathrm{Hz}$; (2) on two $0.04\,\mathrm{m}^2$ cells reading $1$ and $0.25$, compute regional totals for discrete point-source vs. areal-density conventions plus $2 \times 2$ refinement rules.

**Solution.** Matching integration units:

1. **Frequency integration**: Multiply PSDs by bandwidths first: $0.01 \times 100 + 0.02 \times 200 = 5$ (summing $0.03$ directly keeps density units).
2. **Spatial summation and refinement**: Under discrete Eq. (12-29), sum directly to $1.25$; under areal density ($\mathrm{m}^{-2}$), multiply by area to get $(1 + 0.25) \times 0.04 = 0.05$. Splitting a $0.04\,\mathrm{m}^2$ cell of density $1$ (total $0.04$) into four $0.01\,\mathrm{m}^2$ subcells holds density at $1$ while scaling per-subcell discrete power to $0.01$ (summing back to $0.04$).

<a id="e12-14"></a>

#### E12-14: Separating Source Power from Spatially White Noise

**Problem.** Fit $q\vec a\vec a^H + \sigma^2\mathbf I$ ($\vec a = [1, 2]^\top$) to CSM with diagonals $2.5, 8.5$ and off-diagonals $4$: find dictionary columns, Gram matrix, and solution; can a single sensor ($a = 1, R = 2.5$) separate both?

**Solution.** Packing $(1,1), (2,2), \sqrt{2}\operatorname{Re}(1,2), \sqrt{2}\operatorname{Im}(1,2)$ via Eq. (12-18) gives $\vec h_1 = [1, 4, 2\sqrt{2}, 0]^\top$, $\vec h_2 = [1, 1, 0, 0]^\top$, and $\vec c = [2.5, 8.5, 4\sqrt{2}, 0]^\top$:

$$\begin{aligned}
\mathbf H^\top\mathbf H
&=\begin{pmatrix}1+16+8&1+4\\1+4&1+1\end{pmatrix}
=\begin{pmatrix}25&5\\5&2\end{pmatrix},\\
\mathbf H^\top\vec c
&=\begin{pmatrix}2.5+34+16\\2.5+8.5\end{pmatrix}
=\begin{pmatrix}52.5\\11\end{pmatrix}.
\end{aligned}$$

Solving $25q + 5\sigma^2 = 52.5$ and $5q + 2\sigma^2 = 11$ yields $\sigma^2 = 0.5$ and $q = 2$ (reproducing the CSM identically).

At $M = 1$ ($a = 1$), dictionary $[1, 1]$ has rank $1$ and single equation $q + \sigma^2 = 2.5$ leaves an unidentifiable segment $q, \sigma^2 \ge 0$ (pseudoinverse $[1.25, 1.25]^\top$ is a numerical convention, not $0\,\mathrm{dB}$ SNR).

<a id="e12-15"></a>

#### E12-15: One Scan Map, Two Distinct Minimization Objectives

**Problem.** Using Eqs. (12-10)–(12-11) against $\mathbf R = \vec v\vec v^H$ ($\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$), verify the KKT conditions of unconstrained inversion, DAMAS / full-CSM CMF, and scan-domain NNLS alongside §12.7 Eqs. (12-19)–(12-23) and Fig. 75, and derive the consistent DR and unequal-norm extensions.

**Solution.** Full-CSM objective $F(q_1, q_2)$, scan objective $S(q_1, q_2)$, comparison tables, and contour geometry appear in §12.7 Eqs. (12-19)–(12-23) and Fig. 75. Below we verify KKT optimality and work through both extensions:

1. **Full-CSM and scan-domain KKT checks**: Unconstrained $\mathbf P^{-1}\vec b = [16/15, -4/15]^\top$ violates $\vec q \ge 0$. For $F$, DAMAS reaches $[1, 0]^\top$ immediately with half-gradient $\mathbf G\vec q - \vec\beta = [0, 1]^\top \ge 0$ and positive eigenvalues $3, 5 > 0$, certifying unique global optimality ($S = 1/16$).

    For $S$ along $q_2 = 0$, $2(q_1 - 1) + q_1 / 8 = 0$ gives $[16/17, 0]^\top$ with residual $[-1/17, 4/17]^\top$ ($S = 1/17$), half-gradient $\mathbf P^\top(\mathbf P\vec q - \vec b) = [0, 15/68]^\top \ge 0$ satisfying Eq. (12-14), and $F(16/17, 0) = 8128/2601$.

2. **Extension 1 (Consistent diagonal-zeroed projection)**: Applying zero-diagonal operator $\mathcal O(\cdot)$ gives $\mathbf T'_i = \mathcal O(\mathbf T_i)$, $\mathbf R' = \mathcal O(\mathbf R)$, and Frobenius inner products $G'_{ij} = \langle\mathbf T'_i, \mathbf T'_j\rangle_F$ and $\beta'_i = \langle\mathbf T'_i, \mathbf R'\rangle_F$:

    $$\begin{gathered}
    \mathbf G'=\begin{pmatrix}2 & -1\\-1 & 2\end{pmatrix},\qquad
    \vec\beta'=\begin{pmatrix}4/3\\-8/3\end{pmatrix}.
    \end{gathered}$$

    Scaling by two-mic factor $2$ (§12.6) gives DR PSF $\mathbf G'/2$ and signed DR scan $\vec\beta'/2 = [2/3, -4/3]^\top$ (retaining $-4/3$ unclamped). Along $q_2 = 0$, DR-CSM fitting solves $2q_1 - 4/3 = 0 \Rightarrow [2/3, 0]^\top$ (second half-gradient $2 > 0$, DR-CSM cost $8/3$), while DR scan-domain NNLS minimizes $(q_1 - 2/3)^2 + (-q_1/2 + 4/3)^2 \Rightarrow [16/15, 0]^\top$ (second half-gradient $3/5 > 0$, scan cost $4/5$), matching §12.7's DR table exactly.

3. **Extension 2 (Unequal column norms)**: Scaling Column 2 by $2$ ($\|\vec a_2\|_2^2 = 8, \boldsymbol\Lambda_a = \operatorname{diag}(4, 64)$) makes $\mathbf P$ asymmetric (rows $[1, 1]$ and $[1/16, 1]$), yet $\mathbf G = \boldsymbol\Lambda_a\mathbf P$ (rows $[4, 4]$ and $[4, 64]$) remains symmetric, confirming Eq. (12-19) without equal-norm assumptions.

<a id="e12-16"></a>

#### E12-16: Why Four Pairwise-Distinct Steering Columns Remain Unidentifiable

**Problem.** With zero noise on $M = 2$ mics and four distinct columns $\vec a_j = [1, z_j]^\top$ ($z_j \in \{1, \mathrm{j}, -1, -\mathrm{j}\}$), prove $[1, 0, 1, 0]^\top$ and $[0, 1, 0, 1]^\top$ generate the same full CSM; find $\vec b$, dictionary rank, solution segment, and the effect of adding $\sigma^2\mathbf I_2$.

**Solution.** Anti-podal templates $\mathbf T_j = \vec a_j\vec a_j^H$ cancel off-diagonals in pairs:

$$\begin{aligned}
\mathbf T_1+\mathbf T_3
&=\begin{pmatrix}1&1\\1&1\end{pmatrix}
+\begin{pmatrix}1&-1\\-1&1\end{pmatrix}=2\mathbf I_2,\\
\mathbf T_2+\mathbf T_4
&=\begin{pmatrix}1&-\mathrm{j}\\\mathrm{j}&1\end{pmatrix}
+\mathbf T_2^\top=2\mathbf I_2.
\end{aligned}\tag{12-39}$$

Both $[1, 0, 1, 0]^\top$ and $[0, 1, 0, 1]^\top$ therefore produce identical full CSM $2\mathbf I_2$.

With $\vec w_i = \vec a_i / 2$, adjacent coupling $1/2$ and opposite coupling $0$ yield:

$$\mathbf P=\frac{1}{2}\begin{pmatrix}
2 & 1 & 0 & 1\\
1 & 2 & 1 & 0\\
0 & 1 & 2 & 1\\
1 & 0 & 1 & 2
\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\1\\1\\1\end{pmatrix}.
\tag{12-40}$$

Packing $\mathbf H$ via Eq. (12-18) gives columns $[1, 1, \sqrt{2}, 0]^\top$, $[1, 1, 0, -\sqrt{2}]^\top$, $[1, 1, -\sqrt{2}, 0]^\top$, $[1, 1, 0, \sqrt{2}]^\top$: identical rows $1, 2$ cap $\operatorname{rank}(\mathbf H) = \operatorname{rank}(\mathbf P) = 3$ (eigenvalues $0, 1, 1, 2$).

Shared nullspace $\vec n = [1, -1, 1, -1]^\top$ yields the non-negative solution segment:

$$\begin{gathered}
\vec q(t)=\frac{1}{2}\begin{pmatrix}1\\1\\1\\1\end{pmatrix}
+t\begin{pmatrix}1\\-1\\1\\-1\end{pmatrix},\\
-\frac{1}{2}\le t\le\frac{1}{2}.
\end{gathered}\tag{12-41}$$

Endpoints $t = \mp 1/2$ give $[0, 1, 0, 1]^\top$ and $[1, 0, 1, 0]^\top$ with constant $\ell_1$ sum $2$, so even $\ell_1$ sparsity cannot break the tie. Adding $\sigma^2\mathbf I_2$ introduces pure-noise explanation $\vec q = \vec 0, \sigma^2 = 2$.

<a id="e12-17"></a>

#### E12-17: Why Functional Beamforming Preserves Single-Source Peaks and Exponentiates Sidelobes

**Problem.** Using §12.11 Eq. (12-38) for $\mathbf R \succeq 0$ and $\nu \ge 1$: (1) prove $b_{\mathrm{FB},1}(\nu) = q_1$ on single source $\mathbf R = q_1\vec a_1\vec a_1^H$ ($q_1 > 0$) regardless of column norms, reducing to $q_1 P_{i1}^\nu$ under equal norms; (2) evaluate $\nu = 1, 2, 4$ on $q_1 = 1, q_2 = 0, P_{21} = 1/4$, and explain why DR fails.

**Solution.** Rewriting $\mathbf R = \lambda_1\tilde{\vec a}_1\tilde{\vec a}_1^H$ gives sole nonzero eigenvalue $\lambda_1 = q_1\|\vec a_1\|_2^2$ ($\vec u_1 = \tilde{\vec a}_1$), so $\mathbf R^{1/\nu} = \lambda_1^{1/\nu}\tilde{\vec a}_1\tilde{\vec a}_1^H$. Substituting into §12.11 Eq. (12-38):

$$\begin{aligned}
\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i
&=(q_1\|\vec a_1\|_2^2)^{1/\nu}
\bigl|\tilde{\vec a}_i^H\tilde{\vec a}_1\bigr|^2,\\
b_{\mathrm{FB},i}(\nu)&=q_1\frac{\|\vec a_1\|_2^2}{\|\vec a_i\|_2^2}
\bigl|\tilde{\vec a}_i^H\tilde{\vec a}_1\bigr|^{2\nu}.
\end{aligned}\tag{12-42}$$

At $i = 1$, $b_{\mathrm{FB},1}(\nu) = q_1$ identically for all $\nu \ge 1$; under equal norms $\|\vec a_i\|_2 = \|\vec a_1\|_2$, $P_{i1} = |\tilde{\vec a}_i^H\tilde{\vec a}_1|^2$ reduces Eq. (12-42) to $q_1 P_{i1}^\nu$:

- $\nu = 1$ (conventional scan): $[1, 1/4]^\top$ ($-6.0206\,\mathrm{dB}$ sidelobe);
- $\nu = 2$ (square root): $[1, 1/16]^\top$ ($-12.0412\,\mathrm{dB}$ sidelobe);
- $\nu = 4$ (fourth root): $[1, 1/256]^\top$ ($\approx [1, 0.003906]^\top$, $-24.0824\,\mathrm{dB}$ sidelobe).

Zeroing the diagonal produces eigenvalues $+1$ and $-1 < 0$, where real $(-1)^{1/\nu}$ is undefined and the numerical kernel raises an error.

<a id="e12-18"></a>

#### E12-18: $2 \times 2$ Matrix Square Root, Non-Conservation of Power, and Weak-Source Underestimation

**Problem.** (1) On incoherent $\vec q = [1, 1/4]^\top$, compute $\mathbf R^{1/2}$ via $2 \times 2$ Cayley–Hamilton and exact $\vec b_{\mathrm{FB}}(2)$; (2) test whether summing $\vec b_{\mathrm{FB}}(2)$ or dividing by single-source PSF sum recovers $1.25$; (3) on 3 mics ($q_1 = 1$ on-grid, orthogonal $q_2 = 1/4$ with off-grid overlap $\eta = 4/5$), evaluate $\nu = 1, 2, 8$.

**Solution.** Step by step:

**Step 1: $2 \times 2$ PSD square root and exact FB.** From §12.8, $\mathbf R$ has diagonals $5/4$, $R_{12} = (7 + \mathrm{j}\sqrt{3})/8$, trace $T_R = 5/2$, and $\det(\mathbf R) = 3/4 > 0$ (eigenvalues $(5 \pm \sqrt{13})/4 > 0$). By $2 \times 2$ Cayley–Hamilton ($\mathbf R^2 = T_R\mathbf R - (\det\mathbf R)\mathbf I_2$, so squaring $\mathbf R + D_R\mathbf I_2$ directly yields $\tau_R\mathbf R$, where $D_R = \sqrt{\det\mathbf R}$ and $\tau_R = T_R + 2D_R$):

$$\begin{aligned}
\mathbf R^{1/2}&=\frac{\mathbf R+\sqrt{\det\mathbf R}\,\mathbf I_2}
{\sqrt{\tau_R}},\\
\sqrt{\det\mathbf R}&=\frac{\sqrt{3}}{2},\qquad
\tau_R=\frac{5+2\sqrt{3}}{2}.
\end{aligned}\tag{12-43}$$

Since $\|\vec a_i\|_2^2 = 2$, $\tilde{\vec a}_i^H\mathbf R\tilde{\vec a}_i = 2b_i$, and $\tilde{\vec a}_i^H\mathbf I_2\tilde{\vec a}_i = 1$, substituting Eq. (12-43) into §12.11 Eq. (12-38) at $\nu = 2$ yields:

$$\begin{aligned}
\tilde{\vec a}_i^H\mathbf R^{1/2}\tilde{\vec a}_i
&=\frac{2b_i+\sqrt{3}/2}{\sqrt{(5+2\sqrt{3})/2}},\\
b_{\mathrm{FB},i}(2)&=\frac{(4b_i+\sqrt{3})^2}{4(5+2\sqrt{3})}.
\end{aligned}\tag{12-44}$$

Plugging $4b_1 = 17/4$ and $4b_2 = 2$ and rationalizing with $(5 + 2\sqrt{3})(5 - 2\sqrt{3}) = 13$:

- Node 1: $b_{\mathrm{FB},1}(2) = (869 + 6\sqrt{3})/832 \approx 1.05696190$ (scan $1.0625$, truth $1.00$);
- Node 2: $b_{\mathrm{FB},2}(2) = (11 + 6\sqrt{3})/52 \approx 0.41139048$ (scan $0.5000$, truth $0.25$).

**Step 2: Non-conservation of integrated power.** At $\nu = 1$, $(25/16) / (5/4) = 1.25$. At $\nu = 2$, non-additivity of matrix roots gives sum $(1045 + 102\sqrt{3})/832 \approx 1.46835238$ ($\ne 1.25$ and $\ne 85/64$).

Dividing by single-source $\nu = 2$ PSF sum $17/16$ still yields $(1045 + 102\sqrt{3})/884 \approx 1.38197871 \ne 1.25$. By the Loewner–Heinz operator monotonicity theorem (for PSD matrices $\mathbf A \succeq \mathbf B \succeq 0$ and $0 \le r \le 1$, $\mathbf A^r \succeq \mathbf B^r$ holds), $\mathbf R \succeq q_j\vec a_j\vec a_j^H$ implies $b_{\mathrm{FB},j}(\nu) \ge q_j$, so exact on-grid incoherent sources are never underestimated.

**Step 3: Multi-sensor off-grid weak-source underestimation.** For $M = 3$ ($\vec a_1 = [1, 1, 1]^\top, q_1 = 1$; orthogonal $\vec a_{\mathrm{true},2} = [1, z, z^2]^\top, z = e^{-\mathrm{j}2\pi/3}, q_2 = 1/4$), eigenvalues are $\lambda_1 = 3, \lambda_2 = 3/4$, and **nullspace $\lambda_3 = 0$**.

When Scan Node 2's unit vector $\vec v_{\mathrm{s}} \perp \vec a_1$ has off-grid capture ratio $\eta = |\vec v_{\mathrm{s}}^H\vec v_{\mathrm{t}}|^2 = 4/5 = 0.8$ and spills $1 - \eta = 1/5$ into $\lambda_3 = 0$, Eq. (12-38) yields $b_{\mathrm{FB},\mathrm{scan},2}(\nu) = \eta^\nu q_2$:

- $\nu = 1$: $0.8 \times 0.25 = 0.2000$ ($-0.9691\,\mathrm{dB}$);
- $\nu = 2$: $0.8^2 \times 0.25 = 0.1600$ ($-1.9382\,\mathrm{dB}$);
- $\nu = 8$: $0.8^8 \times 0.25 = 0.04194304$ ($-7.7528\,\mathrm{dB}$ attenuation).

Destructive coherence (e.g., $\vec x = \vec a_1 - 0.5\,e^{\mathrm{j}\pi/3}\vec a_2$ with $\vec a_2^H\vec x = 0$) can likewise drive even an on-grid source to $0 < 0.25$.

<a name="sec-12-14"></a>

### 12.14 Primary References and Further Reading

The following references underpin the wave-propagation models, deconvolution derivations, and industrial measurement standards of this chapter:

- Brooks, T. F. & Humphreys, W. M., *A Deconvolution Approach for the Mapping of Acoustic Sources (DAMAS) Determined from Phased Microphone Arrays*, AIAA 2004-2954: Eqs. (18)–(24) formulate standard and diagonal-removed DAMAS iterations; pp. 10–13 analyze off-grid splitting, scan boundaries, and specular reflections ([18-page NASA conference PDF](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf); journal version in *Journal of Sound and Vibration* 294, 2006, [DOI](https://doi.org/10.1016/j.jsv.2005.12.046)).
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
- Open-source implementations and interface checks: [Acoular official repository](https://github.com/acoular/acoular) and the [Spatial & Tracking Research Manual](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md).

---

> 📄 Page Info: 10 figures | [Back to Overview](00_overview.md)
