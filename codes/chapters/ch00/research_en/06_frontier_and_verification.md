# Numerical Verification Traps and Frontier Topics Source Manual (Chapters 0, 12–15)

🌐 [简体中文](../research/06_frontier_and_verification.md) ｜ **English**

This manual brings together the two ends of the book where silent cross-library discrepancies cause the most engineering pain: Part I dissects foundational numerical verification traps for **Chapter 0 and Appendix A** (Hermitian enforcement, Fourier/conjugation signs, `rfft` Parseval scaling, log-domain underflow, conditioning, and circular angle wrapping), while Parts II–V document upstream source contracts, coordinate conventions, streaming caches, and executed audits for **Chapters 12–15 (Extended Topics I–IV)**.

> **Scope and Reproduction Note**: This guide uses the four uniform evidence-tier badges defined in the [Manual Home](README.md) (`[Verified Run]`, `[Static Source Audit]`, `[Paper Index]`, `[External Dataset]`). Complete pinned upstream commit hashes and per-project license terms are maintained in [SOURCES.lock.json](../SOURCES.lock.json) and [THIRD_PARTY_EN.md](../THIRD_PARTY_EN.md); full device networking and protocol details for Chapter 13 cross-link cleanly to [Industrial Deployment §5](03_industrial_deployment.md#distributed-network-deployment).

## Manual Navigation and Chapter Map

| Part | Corresponding Chapters | Core Topics and Verification Focus |
|---|---|---|
| [Part I · Chapter 0 Numerical Traps](#ch00-verification) | Chapter 0, Appendix A | Hermitian enforcement, cross-library sign conventions, `rfft` endpoint scaling, log-domain protection, Cholesky/Woodbury conditioning, angle wrapping |
| [Part II · Chapter 12 Acoustic Imaging](#ch12-imaging) | Chapter 12 (Extended Topic I) | `Acoular` 21-item contract audit, Chardon's `damas.py` 9-item audit, wind-tunnel band mismatches, calibration interfaces |
| [Part III · Chapter 13 Distributed Arrays](#ch13-distributed) | Chapter 13 (Extended Topic II) | `WOLA_DANSE1.m` timing contracts, `TI-DANSE`/`GEVD-DANSE`/`DASF`, `paderwasn` DWACD, RTP/RFC 7273/Dante |
| [Part IV · Chapter 14 Spatial & Wearable Arrays](#ch14-wearable) | Chapter 14 (Extended Topic III) | `ACN/SN3D/FuMa` coordinate mapping, `spharpy`/`sofar`/`spaudiopy`/`sc-wind-noise-generator`, `StreamGTCRN` 3-cache contracts |
| [Part V · Chapter 15 Conditional TSE & Diarization](#ch15-tse) | Chapter 15 (Extended Topic IV) | Cue schemas, C++ streaming engine, and scoring contracts: `wesep`, `SpeakerBeam`, `DiCoW` v1, `GSS`, `MeetEval` |

---

<a id="ch00-verification"></a>

## Part I · Chapter 0: Numerical Verification and Convention Traps

Corresponding to [Chapter 0](../../../../chapters_en/00_math-foundations.md) and [Appendix A §16.3.4](../../../../chapters_en/16_appendix-symbols-math.md#sec-16-3-4). When translating array equations into code, most baffling failures—flipped azimuths, factor-of-two power discrepancies, or sudden Cholesky breakdowns—stem from silent library defaults. Run our pure-NumPy verification baselines before wrapping external code:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
```

### 1.1 Hermitian Enforcement and Eigensolver Defaults

`[Verified Run]` Spatial covariance matrices $\mathbf R$ are theoretically Hermitian ($\mathbf R = \mathbf R^H$) and positive semidefinite ($\mathbf R \succeq \mathbf 0$), yet finite-precision recursions or indexing errors readily introduce non-Hermitian drift.

- **`np.linalg.eigh` reads only one triangle**: `np.linalg.eigh(A, UPLO='L')` reads strictly the lower triangle by default and silently discards imaginary diagonal parts—returning finite eigenvalues without warning even if the upper triangle is completely corrupted. Always check relative Hermitian error $\|\hat{\mathbf R} - \hat{\mathbf R}^H\|_F / \max(\|\hat{\mathbf R}\|_F, 1)$ before calling `eigh`, then inspect the minimum eigenvalue ([E16-13](../../../../chapters_en/16_appendix-symbols-math.md#e16-13)).
- **Drift under Woodbury / RLS updates**: Repeated rank-1 inverse updates in online WPE (Chapter 7) or adaptive beamformers accumulate skew-Hermitian rounding errors that eventually break Cholesky factorization. Re-symmetrize periodically via $\mathbf P \leftarrow \frac{1}{2}(\mathbf P + \mathbf P^H)$ ([E00-08](../../../../chapters_en/00_math-foundations.md#e00-08)).
- **Uncentered second moment vs. sample covariance**: [E16-02](../../../../chapters_en/16_appendix-symbols-math.md#e16-02) shows that with common denominator $L$, uncentered second moments and centered sample covariances differ identically by the sample-mean outer product $\bar{\vec x}\bar{\vec x}^H$; they coincide only when the realized sample mean is exactly zero.

### 1.2 Complex Conjugation, Fourier Sign, and Cross-Library Convention Bridge

`[Verified Run]` Libraries differ in time-harmonic sign ($e^{+\mathrm j\omega t}$ vs. $e^{-\mathrm j\omega t}$), cross-correlation conjugation slot, and matrix flattening order. Leaving these unaligned silently mirrors DOA peaks or breaks Khatri–Rao coarray dictionaries.

| Library / Standard | Delay $\tau$ Phase Factor | Far-Field Steering Phase ($\vec u$ toward source) | Cross-Correlation & Flattening | High-Frequency Integration Traps |
|---|---|---|---|---|
| **This Book** | $e^{-\mathrm j 2\pi f\tau}$ | $e^{+\mathrm j 2\pi f(\vec r_m - \vec r_1)^\top \vec u / c}$ | $R_{12}[q] = \sum x_1[n]x_2^*[n-q]$; col-major `order='F'` | Azimuth $\theta$ clockwise from $+y$ to $+x$, `atan2(x, y)` |
| **NumPy / SciPy** | `fft` uses $e^{-\mathrm j 2\pi kn/N}$ | User-defined | `scipy.signal.correlate` conjugates 2nd input; `ravel()` defaults row-major `'C'` | Default `ravel()` transposes off-diagonal conjugates of Hermitian $\mathbf R$ |
| **MATLAB** | `fft` uses $e^{-\mathrm j 2\pi kn/N}$ | Toolbox-dependent | `xcorr` conjugates 2nd input; `A(:)` is column-major | `A'` is conjugate transpose; use `A.'` for plain transpose |
| **`doatools`** | $e^{-\mathrm j 2\pi f\tau}$ | ULA default $e^{+\mathrm j \pi m \sin\theta}$ (broadside $0^\circ$) | `utils/math.py::vec` column-major | Matches our far-field ULA sign; verify `d0` physical units |
| **`pyroomacoustics`** | `ModeVector` uses `exp(+j*omega*dist/c)` | Opposite phase sign to this book | Sensor coords stored as `D × M` | Near-field `ModeVector` omits $1/r$ spreading and flips phase |
| **`Acoular`** | $e^{-\mathrm j 2\pi f r/c}/r$ | Includes ratio $(r_{\mathrm{ref}}/r_m) e^{-\mathrm j k(r_m - r_{\mathrm{ref}})}$ | CSM is $\mathbb E[\vec x\vec x^H]$ | `transfer` is propagation; `steer_vector` embeds weight normalization |
| **`SAF` / `spharpy` / `spaudiopy`** | $e^{-\mathrm j 2\pi ft}$ STFT | SH bases use colatitude $\vartheta = 90^\circ - \phi_{\mathrm{el}}$ and CCW azimuth | Real SH defaults to ACN ordering | Rigid-sphere Hankel kind flips with time factor; elevation vs. zenith flips poles |

### 1.3 `rfft` Parseval Energy Scaling and Endpoint Weights

`[Verified Run]` One-sided real FFT (`np.fft.rfft`) retains only non-negative bins $k = 0, \ldots, \lfloor N/2\rfloor$. Computing total energy or mean-square power directly from one-sided spectra requires distinct endpoint weights:

$$
\sum_{n=0}^{N-1} \lvert x[n]\rvert^2
= \frac{1}{N}\left(
\lvert X[0]\rvert^2
+ 2\sum_{k=1}^{\lceil N/2\rceil - 1} \lvert X[k]\rvert^2
+ \mathbb{I}_{N\text{ even}}\,\lvert X[N/2]\rvert^2
\right).
$$

- **Even vs. odd FFT length**: For even $N$, DC ($k=0$) and Nyquist ($k=N/2$) appear once (weight $1$) while interior bins pair with negative conjugates (weight $2$). For odd $N$, there is no Nyquist bin and every bin above DC carries weight $2$.
- **Zero-padding and sample count**: Zero-padding a length-$L$ signal to $N > L$ keeps total energy equal to the weighted sum divided by $N$, whereas mean-square power still divides by original length $L$, not $N$ ([E02-08](../../../../chapters_en/02_basics-signal-model.md#e02-08), [E16-06](../../../../chapters_en/16_appendix-symbols-math.md#e16-06)).
- **Frequency axis labeling**: Two-sided `np.fft.fftfreq` labels even-$N$ Nyquist as $-f_s/2$, while `np.fft.rfftfreq` labels it $+f_s/2$; never plug upper-half two-sided indices into positive-frequency phase formulas.

### 1.4 Log-Domain Underflow Protection and Scale Invariance

`[Verified Run]` Theoretically scale-invariant criteria routinely overflow or underflow when coded as raw linear products:

- **Mask-weighted covariance normalization**: Before forming $\hat{\mathbf R} = \sum_\ell m_\ell \vec x_\ell \vec x_\ell^H / \sum_\ell m_\ell$, divide all weights by $m_{\max} = \max_\ell m_\ell$. In [E02-06](../../../../chapters_en/02_basics-signal-model.md#e02-06), this guarantees exact invariance across common scale shifts ($10^{-4}, 1, 10^4$) while cleanly rejecting all-zero masks.
- **MDL geometric-to-arithmetic ratio**: `doatools`'s raw `ld_stat` multiplies small eigenvalues directly and underflows to zero, returning $+\infty$. Evaluate the log of the mean minus the mean of the logs instead ([E04-05](../../../../chapters_en/04_doa-estimation.md#e04-05)).
- **Particle-filter weight updates**: Multiplying likelihoods across frames quickly underflows linear weights to `0.0`. Maintain log-weights and normalize via $\log w_i - \operatorname{logsumexp}(\log \vec w)$ so display underflow is never confused with exact zero probability ([E09-12](../../../../chapters_en/09_source-tracking.md#e09-12)).

### 1.5 Cholesky/Woodbury Conditioning, Angle Wrapping, and Hand-Check Matrix

`[Verified Run]` Four linear-algebra and angular invariants protect against silent degradation:

1. **Avoid squaring condition numbers via normal equations**: Explicitly forming $\mathbf A^H\mathbf A$ squares $\kappa_2(\mathbf A)$ to $\kappa_2(\mathbf A)^2$; once $\kappa_2(\mathbf A) \gtrsim 10^8$, double-precision weak modes deteriorate. Prefer QR or SVD (`lstsq`), and remember that `np.linalg.lstsq` returns an empty `residuals` array whenever $m \le p$ or $\mathbf A$ is rank-deficient—always recompute $\|\mathbf A\hat{\vec x} - \vec b\|_2$ explicitly ([E16-11](../../../../chapters_en/16_appendix-symbols-math.md#e16-11)).
2. **Diagonal loading units and singular pseudoinverse trap**: Absolute loading $\mathbf R + \varepsilon\mathbf I$ changes relative strength under global rescaling, whereas trace-relative loading $\mathbf R + \alpha_{\mathrm{dl}}\bar\sigma^2\mathbf I$ is scale-invariant (pair with a positive floor on silent frames; [E16-09](../../../../chapters_en/16_appendix-symbols-math.md#e16-09)). When $\mathbf R$ is singular and the steering vector has a nonzero nullspace projection, replacing $\mathbf R^{-1}$ with Moore–Penrose $\mathbf R^+$ disagrees with the true $\varepsilon \to 0^+$ MVDR limit ([E16-05](../../../../chapters_en/16_appendix-symbols-math.md#e16-05)).
3. **Apply Cholesky whitening to both design and data**: For colored noise $\mathbf C = \mathbf L\mathbf L^H$, left-multiply both the steering dictionary and observations by $\mathbf W = \mathbf L^{-1}$; whitening only the covariance shifts peaks systematically ([E04-11](../../../../chapters_en/04_doa-estimation.md#e04-11), [E16-15](../../../../chapters_en/16_appendix-symbols-math.md#e16-15)).
4. **Circular wrapping and `atan2` argument order**: Compute angular innovations across $\pm 180^\circ$ via $\operatorname{wrap}(\Delta\theta) = ((\Delta\theta + \pi)\bmod 2\pi) - \pi$, and verify `atan2` argument order (`atan2(x, y)` in our frame vs. `atan2(y, x)` in standard polar frames).

Run these five tiny hand-calculable sanity checks whenever integrating a new numerical library:

| Sanity Check | Tiny Test Input | Expected Correct Output | Typical Failure Symptom |
|---|---|---|---|
| `eigh` symmetry guard | Asymmetric $\begin{bmatrix}2 & 100 \\ 0 & 1\end{bmatrix}$ | Reject or flag non-Hermitian input | `eigh` reads lower triangle and returns `[1, 2]` |
| Complex cross-correlation | $x_1 = [0, \mathrm j, 0], x_2 = [\mathrm j, 0, 0]$ | $R_{12}[+1] = 1$ (positive real peak) | Missing conjugate yields $-1$ or reversed lag |
| One-sided `rfft` energy | 4-sample real $x = [1, 2, 3, 4]$ | Weights `[1, 2, 1]` sum / $4$ gives $30$ | Doubling endpoints inflates energy |
| Shifted-log MDL | Eigenvalues $[9, 4, 1.1, 0.9], N=100$ | Consistently picks $k=2$ at any scale | Raw product underflows to `inf` at tiny scale |
| Singular MVDR limit | $\mathbf R = \operatorname{diag}(0, 1), \vec a = [1, 1]^\top$ | True $\varepsilon \to 0^+$ weight $[1, 0]^\top$ (zero noise) | Pseudoinverse yields feasible suboptimal $[0, 1]^\top$ |

---

<a id="ch12-imaging"></a>

## Part II · Chapter 12: Acoustic Imaging Source Audits (`Acoular` and Chardon's `damas.py`)

Corresponding to [Chapter 12 (Extended Topic I)](../../../../chapters_en/12_acoustic-imaging.md) and [Exercises and Audio Experiments](05_exercises_and_audio.md). Acoustic imaging estimates mean-square source pressure ($\mathrm{Pa}^2$) and integrated regional power on a scan grid rather than time-domain enhanced speech waveforms; the two output contracts must never be conflated.

### 2.1 Primary Methods and Literature Contracts

`[Paper Index]` Align the objective functions and physical assumptions of six foundational sources before inspecting upstream imaging code:

| Primary Source | Core Model & Algorithmic Feature | Textbook Adoption & Comparison Boundary |
|---|---|---|
| [Brooks & Humphreys (AIAA 2004-2954)](https://ntrs.nasa.gov/api/citations/20080015889/downloads/20080015889.pdf) | Uncorrelated sources, dirty map & PSF, nonnegative Gauss–Seidel (forward & backward sweeps) | Retains general diagonal division and sweep directions; truncated DAMAS $\neq$ exact scan NNLS |
| [Sijtsma (NLR-TP-2007-345)](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content) | §4.6 Eqs. (32)–(34) full-CSM component peeling vs. diagonal-removed (DR) iterative branch | Derives exact full-CSM update and residual PSD condition; peeled component $\neq$ guaranteed single physical source |
| [Yardibi et al. (JASA 2008)](https://doi.org/10.1121/1.2896754) | Covariance Matrix Fitting (CMF) and coherent extension CMF-C | Small noiseless/known-noise fits compare objectives only, not full CMF-C |
| [Chardon, Picheral & Ollivier](https://gilleschardon.fr/papers/damascmf.pdf) | Connects DAMAS stationary points to CSM residual via Gram structure | Separates scan NNLS, DAMAS iterations, and full-CSM fitting cleanly |
| [Sarradj (BeBeC-2012-11)](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2012/papers/BeBeC-2012-11.pdf) / [Journal](https://doi.org/10.1155/2012/292695) | Units and peak shifts across four 3D steering normalizations | Uses spherical spreading with explicit reference; unit target gain does not prevent multi-source peak shift |
| [NASA 2017 Array Calibration Report](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf) | Channel phase/amplitude, coordinate, temperature, and shear-layer calibration | Full calibration chain must be logged; synthetic WAVs never establish absolute SPL calibration |

### 2.2 `Acoular` 21-Item Bounded Contract Results

`[Verified Run]` Core numerical routines (`fbeamform.py`, `fastFuncs.py`, `spectra.py`) of pinned [Acoular v26.08](https://github.com/acoular/acoular/tree/13d3d7df74ac1a8135c7ec71da098cbbc03d8652) (BSD-3-Clause) were audited via AST extraction—stripping only JIT decorators while leaving all mathematical logic untouched. Re-run the Chapter 12 audits and snapshot audio check via (full results in the [Acoular contract report](../../ch12/reports/upstream_imaging_contracts_current.json)):

```bash
.venv/bin/python -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts
.venv/bin/python -m codes.chapters.ch12.examples.audit_damas_author_contracts
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
```

Across 21 bounded checks, 13 match independent mathematical expectations, 8 document genuine upstream behavioral divergences, and 1 `scikit-learn`-dependent CMF estimator remains unexecuted in pure NumPy. Key observed divergences:

| Contract Item | Upstream Runtime Result vs. Independent Target | Engineering Caveat |
|---|---|---|
| Full-CSM scan & DAMAS init | Two-grid PSF $\begin{bmatrix}1 & 0.25 \\ 0.25 & 1\end{bmatrix}$; upstream `BeamformerDamas` initializes from dirty map, giving `(1, 0.2)` after 20 forward sweeps | Distinguish dirty-map vs. zero init and forward-only vs. bidirectional sweeps |
| Truncated GS vs. scan NNLS | On $\vec b=(1, 0)$, truncated GS stops at `(1, 0)` (residual $1/16$); exact scan NNLS is `(16/17, 0)` (residual $1/17$) | Different minimization objectives; nonnegative output does not make DAMAS scan NNLS |
| Upstream `r_diag=False` full CLEAN-SC | On $\mathbf C = 2\cdot\mathbf 1_{2\times 2}$, loop gain $0.6$: 2 steps yield $2.1018$ (author full formula $1.68$); 20 steps yield $4.8125$ (vs. $2.0000$) | `r_diag=False` retains the diagonal-removed inner iteration loop; symmetric `r_diag=True` agrees |
| Diagonal removal (DR) & zero-clipping | DR case outputs `(0.9, 0)`, hiding pre-clipping second-grid value `-0.3` | Clipping masks negative powers arising from loss of PSD under DR |
| CMF half-triangle missing $\sqrt{2}$ | On $\vec a=(1, 2), \mathbf R=\operatorname{diag}(1, 10)$, unweighted half-triangle optimum is $41/21$ vs. full Frobenius optimum $41/25$ | Off-diagonal real/imag entries lack $\sqrt{2}$ weighting in upstream dictionary |
| CMF default `LinearRegression` intercept | Source constructs `LinearRegression(positive=True)` without `fit_intercept=False`; math optimum with intercept is $87/35$, intercept $-8/5$ | `sklearn` not installed locally; analytical expectation derived from official API defaults |
| Spectrum complete-frame divisor | 128-pt cosine integrates to $0.5$; 200-pt record consumes 1 frame, yet divisor $1.5625$ scales integral down to $0.32$ | Score by actually consumed complete frames rather than raw length ratio |
| One-sided DC / Nyquist endpoints | 128-pt unit DC and Nyquist signals integrate to $2$ vs. true time-domain mean square $1$ | Endpoints erroneously apply interior positive-frequency doubling (cf. §1.3) |

Running the complete valid rank-1 CSM pipeline (`Base` $\to$ `PSF` $\to$ `DAMAS`, matching [E12-15](../../../../chapters_en/12_acoustic-imaging.md#e12-15)) confirms that `(1, 0)` achieves full-CSM squared residual $28/9$, whereas the scan-NNLS solution `(16/17, 0)` increases full-CSM residual to $8128/2601$—demonstrating that scan-domain and CSM-domain optima differ.

### 2.3 Chardon's Author Module `damas.py` and Industrial Wind-Tunnel Entry Points

`[Verified Run]` Gilles Chardon's [damas.py](https://github.com/gilleschardon/DAMAS/blob/61987952e2237e6b088a169ee891dd96576f2565/damas.py) (GPL-3.0) was executed intact in an isolated process across 9 checks ([report](../../ch12/reports/damas_author_contracts_current.json)): 8 match independent expectations and 1 all-zero CSM preserves an upstream `NameError`. On identical input, its four solver formulations produce four distinct nonnegative vectors:

| Author Solver Objective | Minimized Quantity | Nonnegative Solution | Key Integration Note |
|---|---|---|---|
| Full-CSM fitting (CMF) | $\|\mathbf R - \mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | `(1, 0)` | Keeps diagonal entries, matching full covariance |
| Full scan residual (Scan NNLS) | $\|\mathbf P\vec q - \vec b\|_2^2$ | `(16/17, 0)` | Optimizes dirty-map projection, not full CSM |
| Diagonal-removed CSM (DR-CMF) | Off-diagonal entries of $\mathbf R$ only | `(2/3, 0)` | Rejects self-noise, loses guaranteed PSD |
| Diagonal-removed scan (DR-NNLS) | DR dirty map vs. DR PSF | `(16/15, 0)` | Must remove matching PSF diagonal to avoid bias |

A duplicate-column check further proves that `unique=True` verifies Gram positive-definiteness only on the *active* support—alternate solution `(0, 1)` still yields identical observations. Chardon's single-source full CLEAN-SC gives $1.68$ after two steps, matching the closed-form formula.

`[Static Source Audit]` Two official Acoular wind-tunnel scripts silently use different frequency bands: [`example_airfoil_in_open_jet_freq_domain_methods.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/examples/wind_tunnel_examples/example_airfoil_in_open_jet_freq_domain_methods.py) calls `b.synthetic(cfreq, 3)` (**1/3-octave**), whereas [`example_airfoil_in_open_jet_cmf.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/examples/wind_tunnel_examples/example_airfoil_in_open_jet_cmf.py) declares `num=3` yet calls `b.synthetic(cfreq, 1)` (**full-octave**).

Keep calibration and extended models distinct as well: [`calib.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/calib.py) broadcasts 1D flattened `M*F` real scalars in frequency domain; `Environment(c=346.04)` is stationary, not `GeneralFlowEnvironment` shear-layer correction; and time-domain de-Dopplerization (`tbeamform.py`) and directional radiation (`BeamformerSODIX`) assume different observation models than static monopole grids.

**Chapter 12 minimal verification checklist**:

1. **Monopole power conservation**: Place a unit monopole on a free-field grid and compare conventional beamforming, DAMAS, CLEAN-SC, and CMF on both peak location and integrated sector power—sharp maps do not guarantee unbiased levels.
2. **DR negativity and loop-gain sensitivity**: Fix one CSM, toggle `r_diag=True/False` and CLEAN-SC loop gain, and log negative pre-clip scan powers as well as coherent dual-source merging or cancellation.
3. **Calibration and band logging**: Record XML units (Pa/unit), exact complete frame count, 1/3- vs. 1-octave setting, and sound-speed/flow environment configuration.

---

<a id="ch13-distributed"></a>

## Part III · Chapter 13: Distributed Arrays and Multi-Node Cooperative Enhancement

Corresponding to [Chapter 13 (Extended Topic II)](../../../../chapters_en/13_distributed-enhancement.md), [Source Reproduction §5.2](04_source_reproduction.md#distributed-reproduction), and [Industrial Deployment §5](03_industrial_deployment.md#distributed-network-deployment). This part distills algorithmic source contracts and synchronization/bandwidth limits; full hardware networking details continue in Industrial Deployment. Re-run the Chapter 13 contract audit and 17-WAV check via:

```bash
.venv/bin/python -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
```

### 3.1 DANSE and `WOLA_DANSE1.m` Static Control-Flow Contracts

`[Static Source Audit]` When reading Bertrand & Moonen's foundational [Part I (TSP 2010)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf) and [Part II (TSP 2010)](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf), map the symbols first:

| Physical Quantity | Bertrand & Moonen (2010) | Chapter 13 (This Book) | Full-Rank Convergence Condition |
|---|---|---|---|
| Number of wireless nodes | $J$ | $U$ | Connected network |
| Broadcast dimension per node | $K$ | $Q$ | Requires $Q \ge S$ |
| Shared latent target dimension | $Q$ | $S$ | Full-rank node target map $\mathbf B_u$ |

Sequential round-robin optimality requires exact full-rank second-order statistics and full-rank $\mathbf B_u$. Simultaneous $rS$-DANSE$^+$ convergence requires diminishing step sizes $\alpha_i \to 0$ with $\sum \alpha_i = \infty$ (fixed mixing $0.5$ or $0.7$ does not invoke that theorem), and asynchronous parameter updates still presuppose sample-clock synchronization.

Auditing [`WOLA_DANSE1.m` v1.4](https://github.com/AlexanderBertrandLab/Old_Code/blob/a24b73fcd2dc028659535d07bb08068b06108616/WOLA_DANSE1.m) surfaces five mandatory integration contracts. Its header carries three custom redistribution clauses (`LicenseRef-Bertrand-DANSE-3-Conditions`, not standard BSD-3-Clause; see the [current static contract report](../../ch13/reports/upstream_distributed_contracts_current.json)):

1. **No default `fs` and paper-config differences**: `fs` is mandatory, FFT length scales as `512*fs/16000`, and code defaults are `mu=1`, `alpha=0.7`, simultaneous mode on (whereas the [IWAENC 2010 paper](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf) ran $32\ \mathrm{kHz}$, $\mu=5$, $\alpha=0.5$). Update thresholds require $3\ \mathrm{s}$ equivalent frames per VAD class.
2. **Two-frame broadcast activation lag**: VAD samples the first sample of each frame; the current frame broadcasts using old `Wext`, smooths toward the previous target, and computes a new target last—so new targets affect broadcasts only two frames later.
3. **Scope of the sequential token**: Even in sequential token mode, every node updates local `Wint` every frame; the token gates only external broadcast target updates.
4. **Windowing and tail drain**: The symmetric Hann window applies no pointwise COLA correction and the loop does not drain the final synthesis tail.
5. **Direct `inv` and plain EVD**: Uses unloaded `inv` and plain `eig` taking `abs` of the algebraically largest eigenvalue—not noise-whitened GEVD or PSD projection.

### 3.2 Topology, Low-Rank Statistics, and Generalized Fusion: `TI-DANSE`, `GEVD-DANSE`, and `dasf-toolbox`

`[Static Source Audit]` / `[Paper Index]` Extensions address linear broadcast growth, low-rank targets, and arbitrary connected graphs:

| Algorithm / Library | Modified Computation Step | Validity Conditions, Licensing & Caveats |
|---|---|---|
| [TI-DANSE (TSIPN 2017)](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf) | Broadcasts $\mathbf P_u = \mathbf W_{uu}\mathbf G_u^{-1}$, sums across a spanning tree, and subtracts self-contribution; local dim fixed at $M_u + Q$ | Needs connected tree, invertible transforms, exact sample-aligned sums; distinguish output optimality from weight convergence |
| [GEVD-DANSE (TSP 2016)](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf) | Noise-whitened GEVD retaining target rank with $1 - 1/\lambda$ gains | Under-selected rank converges to low-rank GEVD, not full LMMSE; distinct from plain EVD in `WOLA_DANSE1.m` |
| [TI-GEVD-DANSE (EUSIPCO 2024)](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf) | Combines tree summation with local GEVD and shared coordinate normalization | Transform must apply identically to covariances and filters; note Eq. (11) vs. (12) discrepancy (we follow 2016 GEVD) |
| [TI-DANSE+ (2025/2026 Preprint)](https://arxiv.org/html/2506.02797v2) | Keeps per-neighbor partial sums at updating root for extra DOFs; resets or transforms stats across broadcast versions | Batch repo `tidanseplus-batch` has a root `LICENSE` (MIT) vs. `README` (GPL-3.0) declaration conflict |
| [`dasf-toolbox` (BSD-3-Clause)](https://github.com/AlexanderBertrandLab/DASF_toolbox) | Generalized distributed adaptive signal fusion: `DASF(problem, data_retriever, network_graph)` | Abstracts `MMSEProblem`, `GEVDProblem`, and `LCMVProblem` under `dasftoolbox/optimization_problems/` over arbitrary graphs |

Updating broadcast weights rotates or projects the received statistics' coordinate frame. For known invertible coordinate changes, transform accumulated covariances and cross-correlations jointly ([E13-18](../../../../chapters_en/13_distributed-enhancement.md#e13-18)); when the compressed subspace itself changes, reset statistics and wait for both speech and noise frames to repopulate.

### 3.3 Clock-Drift Estimation, Network Protocols, and Payload Budgets

`[Verified Run]` / `[Static Source Audit]` Across independent crystal oscillators, Sampling Rate Offset (SRO) and packet timing must be budgeted quantitatively:

- **`paderwasn` and DWACD gating audit**: [paderwasn](https://github.com/fgnt/paderwasn/tree/cd7054fcf72da637e4a5e11f035e8979691faf70/paderwasn/synchronization) (MIT; [Gburrek et al., ICASSP 2022](https://ris.uni-paderborn.de/download/33807/48990/gburrek_icassp22.pdf)) implements Double-Window Average Coherence Drift (DWACD) for moving talkers. Three standalone helper functions passed bounded runtime checks, while static review of DWACD's four-segment activity gate ($8192$ samples/segment, strict threshold $0.75\times 8192 = 6144$) confirmed that misaligned delayed-vs-current slice indices invert gate decisions when speech starts mid-window.
- **SRO sample vs. hop accumulation**: [SRO-DANSE (IEEE OJSP 2023)](https://arxiv.org/html/2211.02489v2) (`p-didier/danse` lacks a license, index only) estimates drift from cross-frame coherence phase and tracks integer sample slips. At $16\ \mathrm{kHz}$ and $100\ \mathrm{ppm}$, drift adds $1.6\ \mathrm{samples/s}$—accumulating $1$ full sample in $0.625\ \mathrm{s}$, whereas a $512$-sample hop takes $\approx 320\ \mathrm{s}$; do not mistake hop-slip time for a safe uncompensated window.
- **Network clock protocol layers**: [RFC 3550](https://www.rfc-editor.org/rfc/rfc3550.html#section-5.1) RTP timestamps start at random offsets (cross-stream alignment requires RTCP NTP/RTP pairs; inter-arrival jitter is not ADC ppm). [RFC 7273](https://www.rfc-editor.org/rfc/rfc7273.html) separates reference clock (`ts-refclk`) from media clock (`mediaclk`)—OS wall-clock PTP sync does not prove audio ADC lock. [Dante](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/clock_synchronization.htm) hardware locks via PTPv1/v2, whereas Dante Virtual Soundcard follows the host computer clock.

Payload budgets for a 4-node network ($U=4$, $Q=1$ broadcast stream/node, $16\ \mathrm{kHz}$; see [E13-09](../../../../chapters_en/13_distributed-enhancement.md#e13-09), [E13-16](../../../../chapters_en/13_distributed-enhancement.md#e13-16)):

| Transport Format & Topology | Active Streams / Edges | Payload Bitrate | Key Engineering Note |
|---|---:|---:|---|
| 4-node time-domain PCM16 unicast | $U(U-1) = 12$ | $3.072\ \mathrm{Mbit/s}$ | Scales quadratically with $U$; saturates wireless channels |
| 4-node time-domain PCM16 true broadcast | $U = 4$ | $1.024\ \mathrm{Mbit/s}$ | Requires native link-layer multicast/broadcast |
| 4-node tree fusion (TI-DANSE directed edges) | $2(U-1) = 6$ | $1.536\ \mathrm{Mbit/s}$ | Add $Q\times Q$ coordinate-matrix update overhead |
| Single STFT `complex64` stream (512 FFT / 256 hop) | 1 stream | $1.028\ \mathrm{Mbit/s}$ | $257 \times 8\ \mathrm{B} \times 62.5\ \mathrm{fps}$; $4\times$ PCM16 payload |
| Single PCM16 + RTP/UDP/IPv4 (10 ms packets) | 1 stream | $288\ \mathrm{kbit/s}$ | 40 B headers add $12.5\%$ overhead over 320 B payload |

**Chapter 13 minimal verification checklist**:

1. **Broadcast lag and coordinate consistency**: Log per-frame `Wint`, active `Wext`, and new target weights to verify exact activation delay, and transform covariances jointly via E13-18 across invertible broadcast changes.
2. **Clock drift and packet-loss fallback**: Inject known $100\ \mathrm{ppm}$ resampling drift and an $800$-sample dropout gap, logging uncompensated vs. SRC-compensated coherence and steady-window MSE separately from gap fallback windows.
3. **Clock provenance**: Archive `ts-refclk`, `mediaclk`, RTCP offset maps, and measured packet throughput on real multi-device setups.

---

<a id="ch14-wearable"></a>

## Part IV · Chapter 14: Spatial Sound Fields and Wearable Array Contracts

Corresponding to [Chapter 14 (Extended Topic III)](../../../../chapters_en/14_spatial-wearable-arrays.md) and [Exercises and Audio Experiments](05_exercises_and_audio.md#wearable-exercises-audio). Wearable earbuds and smart glasses face tiny apertures, head diffraction, ear-canal occlusion, and turbulent wind noise; keep **spatial sound-field rendering** strictly distinct from **wearer own-voice clarity enhancement**. Run `.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check` to verify all 6 synthetic audio manifests read-only.

### 4.1 Spherical Harmonic Coordinates, Channel Orderings, and Normalizations

`[Static Source Audit]` Mixing SH encoding, rotation, and binaural decoding across libraries silently flips images or skews order gains unless four conventions are aligned:

| Convention Axis | AmbiX (Modern Standard) | FuMa (Legacy B-Format) | Cross-Library Pitfall to Verify |
|---|---|---|---|
| **Channel ordering** | ACN: $\mathrm{ACN} = n^2 + n + m$ (1st order `W, Y, Z, X`) | `W, X, Y, Z`; `R, S, T, U, V`; `...` | **FuMa is defined only up to 3rd order** (ch 0–15); invalid for $N_{\mathrm{sh}} \ge 4$ |
| **Normalization** | SN3D (Schmidt semi-norm) or N3D (full norm) | `maxN` ($W$ carries an extra $1/\sqrt{2}$ factor) | `spharpy` `spherical_harmonic_basis` defaults to **`N3D`**, not `SN3D` |
| **Elevation / Zenith** | SOFA typically stores elevation $\delta \in [-90^\circ, 90^\circ]$ | SH formulas often take colatitude $\vartheta = 90^\circ - \delta \in [0, \pi]$ | `spaudiopy` `sph.sh_matrix(N_sph, azi, zen)` expects **zenith `zen`** |
| **Condon–Shortley phase** | Real SH typically cancels $(-1)^m$ | Complex SH retains $(-1)^m$ | Align `condon_shortley` before multiplying SH rotation matrices |

First-Order Ambisonics (FOA, $N_{\mathrm{sh}}=1$) channel mapping and exact scaling factors across ACN/SN3D, ACN/N3D, and FuMa/`maxN`:

| SH Degree $(n, m)$ | Physical Spatial Basis | ACN Index | FuMa Index | SN3D $\to$ N3D Scale | SN3D $\to$ FuMa (`maxN`) Scale |
|---|---|---:|---:|---:|---:|
| $(0, 0)$ | Omnidirectional $W$ | `0` | `0` (`W`) | $1$ | $1/\sqrt{2} \approx 0.7071$ |
| $(1, -1)$ | Left dipole $Y$ | `1` | `2` (`Y`) | $\sqrt{3}$ | $1$ |
| $(1, 0)$ | Up dipole $Z$ | `2` | `3` (`Z`) | $\sqrt{3}$ | $1$ |
| $(1, +1)$ | Front dipole $X$ | `3` | `1` (`X`) | $\sqrt{3}$ | $1$ |

Our four pure-NumPy Chapter 14 kernels cover `E14-01`–`E14-16` and six 16 kHz synthetic WAVs:

- [`spatial_parametric.py`](../../ch14/core/spatial_parametric.py): Tetrahedral A-format to FOA (ACN/SN3D and FuMa) encoding, open-sphere modal-null regularization, $\mathrm{SO}(3)$ rotations, and DirAC active intensity/diffuseness decomposition.
- [`binaural_matching.py`](../../ch14/core/binaural_matching.py): BSM-LS, high-frequency magnitude least squares (BSM-MagLS), and reference-mixing interaural coherence recovery.
- [`wearable_fusion.py`](../../ch14/core/wearable_fusion.py): Corcos turbulent wind-noise coherence, outer-mic plus occluded in-ear cross-modal fusion, and TWS hear-through comb-filter delay modeling.
- [`ambisonic_sofa_rendering.py`](../../ch14/core/ambisonic_sofa_rendering.py): FOA max-$\vec r_E$ loudspeaker decoding, AES69/SOFA `SimpleFreeFieldHRIR` coordinate bridges, and head-tracking motion-to-sound latency budgets.

### 4.2 Five Pinned MIT Upstream Libraries: Interface and Streaming-Cache Contracts

`[Static Source Audit]` Plain-text sparse selections of five MIT repositories were audited line by line (no binary HRIR datasets, pretrained weights, or runtime inference executed):

| Upstream Repo (MIT) | Audited Files & Entry Functions | Coordinate, Format, or Streaming Contract | Scope & Caveats |
|---|---|---|---|
| [spharpy](https://github.com/pyfar/spharpy/tree/e5202db197ddd84733e051bf4f21e45da4da2fa5) | `spherical.py` SH basis & norms, `transforms/rotations.py`, `beamforming/beamforming.py` | `acn_to_nm`/`nm_to_fuma`/`renormalize` convert across 5 normalizations and `ACN/FuMa`; `FuMa` asserts `n_max <= 3`; `spherical_harmonic_basis` defaults to `N3D`, `condon_shortley='auto'` | Depends on `pyfar` coordinates; not executed locally |
| [sofar](https://github.com/pyfar/sofar/tree/2de8a680db9219ad25aa4bb813d16f98d1a9ebac) | `sofa.py::Sofa`, `io.py`, `utils.py` | `Sofa("SimpleFreeFieldHRIR", verify='auto')` validates `(M, R, N)` dimensions, `ListenerView`/`ListenerUp`, and read-only attributes for conventions $\ge 1.0$; `upgrade_convention()` handles upgrades | Schema logic audited only; no binary SOFA downloads |
| [spaudiopy](https://github.com/chris-hld/spaudiopy/tree/a75c282a2ba3fc24b0b2aea27ac20c149ffc709a) | `sph.py` (`sh_matrix`, `sht`, `max_rE_weights`), `decoder.py` (`LoudspeakerSetup`, `allrad`/`allrad2`), `parsa.py` (`sh_beamformer_from_pattern`, `pseudo_intensity`) | Radians `(azi, zen)` (colatitude) throughout; supports `'cardioid'`, `'hypercardioid'`, `'max_re'`; `LoudspeakerSetup` builds convex hull to verify listener enclosure prior to AllRAD | Pure Python source audited; no binary HRIR assets |
| [sc-wind-noise-generator](https://github.com/audiolabs/SC-Wind-Noise-Generator/tree/ff9e74c40329c11d6437a01e1c9b164ac228c944) | `sc_wind_noise_generator.py::WindNoiseGenerator`, `generate_example.py` | Defaults `fs=48000`, `duration=5`, `gustiness=3`; modulates white noise via speed profile + GARCH short-term variance (128-pt Hann, 64-pt hop) + 2048-tap shaping filter, peak-normalized to `0.95` | **Single-channel only**—does not synthesize multichannel Corcos spatial coherence |
| [gtcrn](https://github.com/Xiaobin-Rong/gtcrn/tree/502ebfab64da7c4a9af78dcb9c6ceef1ebb01c73) | `gtcrn.py::GTCRN`, `stream/gtcrn_stream.py::StreamGTCRN`, `stream/modules/convolution.py` | 512-pt FFT, 256-pt hop (16 ms at 16 kHz), 33 ERB subbands; ONNX-ready frame-by-frame causal streaming equivalent to offline `GTCRN` using three explicit state caches | No pretrained weights; PyTorch/ONNX inference not run |

**`StreamGTCRN` edge streaming-cache tensor contract**. When porting lightweight neural enhancers to earbuds or glasses, cache slice offsets and reset logic are the #1 source of bugs. Reading `stream/gtcrn_stream.py` (lines 250–381) confirms that `StreamGTCRN.forward(spec, conv_cache, tra_cache, inter_cache)` requires callers to persist and feed back three tensors:

| Cache Tensor | Fixed Shape ($B=1$) | Internal Layer Slices & Physical Role |
|---|---|---|
| `conv_cache` | `(2, B, 16, 16, 33)` | Axis 0 is `[encoder, decoder]`; time buffer length $16 = 8(k_T - 1)$ splits into `:2`, `2:6`, `6:16` for causal dilated `StreamGTConvBlock` layers ($d_T \in \{1, 2, 5\}$) |
| `tra_cache` | `(2, 3, 1, B, 16)` | Axis 0 is `[encoder, decoder]`, axis 1 holds single-layer GRU hidden states for the 3 `StreamTRA` temporal recurrent attention blocks |
| `inter_cache` | `(2, 1, B*33, 16)` | Inter-frame GRU hidden states for the two `DPGRNN` layers (persisted in parallel across all 33 ERB frequency bands) |

### 4.3 Wearable Minimal Verification and Hear-Through Latency Budget

1. **Coordinate and rotation equivariance**: Evaluate `spharpy`/`spaudiopy` SH basis matrices along unit vectors $+x, +y, +z$ to verify ACN `[W, Y, Z, X]` signs, then confirm a $+90^\circ$ $z$-rotation matches inverse source rotation.
2. **BSM-MagLS and hear-through comb-filter budget**: Compare high-frequency BSM-LS amplitude notches against BSM-MagLS magnitude recovery and residual interaural coherence. On real TWS hardware, sum ADC, DMA, DSP, and DAC latency into total $\tau_{\mathrm{proc}}$ and check the first ear-canal comb notch $f_1 = 1/(2\tau_{\mathrm{proc}})$:

| Total Hear-Through Latency $\tau_{\mathrm{proc}}$ | First Comb-Notch Frequency $f_1 = 1/(2\tau_{\mathrm{proc}})$ | Speech-Band Perceptual Impact |
|---:|---:|---|
| $0.25\ \mathrm{ms}$ | $2000\ \mathrm{Hz}$ | Upper speech band; still evaluate with tip seal attenuation |
| $0.50\ \mathrm{ms}$ | $1000\ \mathrm{Hz}$ | Inside core vowel formant band; noticeable coloration |
| $1.00\ \mathrm{ms}$ | $500\ \mathrm{Hz}$ | Multiple dense speech-band notches; hollow metallic timbre |
| $2.00\ \mathrm{ms}$ | $250\ \mathrm{Hz}$ | Severe own-voice distortion; typically exceeds hear-through spec |

3. **Streaming equivalence check**: When deploying `StreamGTCRN`, compare offline `GTCRN` against frame-by-frame `StreamGTCRN` on identical random tensors to bound max pointwise drift, and test explicit zero-cache reset paths separately.

---

<a id="ch15-tse"></a>

## Part V · Chapter 15: Conditional Target Extraction (TSE) and Multichannel Diarization

Corresponding to [Chapter 15 (Extended Topic IV)](../../../../chapters_en/15_target-extraction-diarization.md), [Speech Separation Manual](02_aec_wpe_separation.md), and [Exercises and Audio Experiments](05_exercises_and_audio.md#tse-exercises-audio). Whereas blind separation emits anonymous slots, Target Speaker Extraction (TSE) and Target-Speaker VAD (TS-VAD) anchor identity through enrollment voiceprints, spatial angles, distance, or lip motion—shifting verification focus to **cue alignment, target-absent degeneracy, cross-modal clock sync, and multi-talker scoring protocols**. Run `.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check` to verify all 6 Chapter 15 synthetic WAVs read-only.

### 5.1 Five Local Pure-NumPy Kernels and Failure Regimes

`[Verified Run]` Five pure-NumPy Chapter 15 kernels (`E15-01`–`E15-15` plus 6 synthetic 16 kHz WAVs) isolate core failure modes:

- [`conditional_tse.py`](../../ch15/core/conditional_tse.py): Feature-wise Linear Modulation (FiLM), zero-target singularity of standard SI-SDR, target-present/absent energy-floor losses, and single-talker zero-overlap bypass thresholds.
- [`distance_bubble.py`](../../ch15/core/distance_bubble.py): Fresnel spherical-wave steering and same-angle near-target / far-interferer LCMV distance-bubble weights, quantifying $d^4$ low-frequency WNG collapse.
- [`diarization_tsvad.py`](../../ch15/core/diarization_tsvad.py): Theoretical missed-speech DER lower bound of single-label clustering under overlap, joint voiceprint-plus-spatial TS-VAD posterior updates, and exclusive soft-gated GSS beamforming.
- [`av_alignment.py`](../../ch15/core/av_alignment.py): Asynchronous audio-video frame-rate alignment ($25/30\ \mathrm{fps}$ vs. $100\ \mathrm{fps}$ audio) with shutter exposure windows and soft-gated acoustic fallback under lip occlusion.
- [`eend_enrollment_robustness.py`](../../ch15/core/eend_enrollment_robustness.py): Fixed output-slot capacity DER lower bounds, EEND-EDA attractor existence gating, and exclusive-weighted pooling to scrub crosstalk-polluted enrollments.

### 5.2 Four Upstream Architectures: Cue Formats, Streaming Engine, and Scoring Contracts

`[Static Source Audit]` Line-by-line review of pinned plain-text source selections (no pretrained checkpoints, LibriMix/AMI corpora, or PyTorch/C++ inference run) summarizes four representative ecosystems:

| Upstream Repo & License | Audited Files & Entry Points | Cue Format, Runtime Engine, or Scoring Contract | Key Traps & License Boundaries |
|---|---|---|---|
| [wesep](https://github.com/wenet-e2e/wesep/tree/c2437a64d314baa3b7a49421d0030c608adf5a32) (Apache-2.0) | `examples/spatial/mc_librimix/local/build_spatial_cues.py`, `examples/audio/librimix/local/build_audio_cues.py`, `runtime/separate/separate_engine.h` | Spatial cues saved as `{mix}__{spk}.npy` containing `float32` **radians** (`azimuth`, `elevation`) and `distance`, indexed in `spatial.json`; audio cues build `spk2utt` from `samples.jsonl` | C++ TorchScript `SeparateEngine::ForwardFunc` (16 kHz, 80-dim feats) hardcodes **two** enrollment pointers (`spk1_emb`, `spk2_emb`), not arbitrary speaker counts |
| [SpeakerBeam](https://github.com/BUTSpeechFIT/speakerbeam) (`LicenseRef-BUT-NTT-Evaluation`) | `src/models/td_speakerbeam.py` (`TimeDomainSpeakerBeam`, `TDConvNetInformed`), `src/models/adapt_layers.py` (`ConcatAdaptLayer`, `MulAddAdaptLayer`) | Built on `asteroid` `TDConvNet`; injects enrollment embeddings via `ConcatAdaptLayer` (concatenation + projection) or `MulAddAdaptLayer` (FiLM-style multiply-add) | Evaluation/research-only license (non-commercial redistribution); test target-absent output energy floors separately |
| [DiCoW v1](https://github.com/BUTSpeechFIT/DiCoW/tree/e9326bd536bf632e823357438b210102903ba620) & [TS-ASR-Whisper v1](https://github.com/BUTSpeechFIT/TS-ASR-Whisper/tree/0ea6679d44405f5ff39188030123524686c198e9) (Source Apache-2.0) | `amplifiers.py::TargetSpeakerAmplifier`, `modeling_dicow.py`, `example.py` vs. `app.py`, `src/models/whisper_ctc.py` | Conditions Whisper encoder states on 4-class framewise **STNO** masks (Silence / Target / Non-target / Overlap) via four affine/diagonal branches; `modeling_dicow.py` slices `vad_mask` per 30 s window | `example.py` loads `DiCoW_v1` whereas `app.py` in the same commit loads `DiCoW_v2`; multi-layer asset licenses must be tracked separately (see table below) |
| [GSS](https://github.com/desh2608/gss) & [MeetEval](https://github.com/fgnt/meeteval) (MIT) | `gss/core/activity.py`, `gss/cacgmm/cacgmm.py`, `gss/beamformer/souden_mvdr.py`; `meeteval/der/api.py`, `meeteval/wer/api.py` | GSS uses diarization activity masks to lock cACGMM cross-bin permutation before Souden MVDR; MeetEval standardizes DER and multi-speaker WER scoring | DER depends critically on `collar`, `regions`, and `uem`; `tcpwer` depends on time `collar` and text normalizer—never compare mismatched protocols |

**DiCoW / diarization multi-layer license separation** (open-source code never implies matching terms for weights or diarizers):

| Asset Layer | Specific Artifact | License & Access Gate |
|---|---|---|
| Training & inference source | `DiCoW` v1 and `TS-ASR-Whisper` v1 repositories | Apache-2.0 |
| DiCoW checkpoints | `BUT-FIT/DiCoW_v1`, `BUT-FIT/DiCoW_v2` model cards | CC BY 4.0 |
| Automatic diarization pipeline | `pyannote/speaker-diarization-3.1`, `segmentation-3.0` | MIT, gated behind mandatory Hugging Face terms acceptance & token |
| Newer alternate diarizer | `DiariZen` checkpoints used in newer demos | CC BY-NC 4.0 (non-commercial; not required by pinned v1 path) |

**MeetEval metric and protocol contract table** (verified from `meeteval/der/api.py` and `meeteval/wer/api.py`; canonical multi-talker WER definitions live in [Chapter 10 §10.5 Eq. (10-21)](../../../../chapters_en/10_engineering-practice.md#sec-10-5)):

| Metric | MeetEval Function | Parameters That Must Match | Diagnostic Question Answered |
|---|---|---|---|
| **DER** | `md_eval_22` / `dscore` | `collar` (`0` vs. `0.25 s`), `regions` (`all` vs. `nooverlap`), `uem` | Missed speech, false alarms, and speaker confusion duration |
| **cpWER** | `cpwer` | Speaker-concatenated utterances + unified `normalizer` (default `lower,rm(.?!,)`) | Joint transcription accuracy and session-level speaker attribution |
| **tcpWER** | `tcpwer(collar=...)` | Word/segment timestamps + temporal `collar` (CHiME-8 primary metric) | Enforces both speaker attribution and temporal overlap alignment |
| **ORC-WER** | `orcwer` / `tcorcwer` | Optimal reference stream assignment without speaker-label penalty | Isolates pure separation/ASR content loss from diarization errors |

### 5.3 Minimal Diagnostic Protocol for TSE and Multichannel Diarization

Before running large meeting corpora, step through four controlled fault checks:

1. **Target-absent and wrong-cue test**: Feed a **third silent speaker's** enrollment (or an all-zero target STNO mask) against a two-talker mixture. Verify the TSE model suppresses output rather than leaking interferers without triggering zero-target SI-SDR divergence, and check DiCoW-style ASR models for target-absent hallucinations.
2. **Identity-swap and timestamp-shift sensitivity**: On one fixed mixture, swap Target/Non-target STNO channels or shift diarization boundaries by $\pm 0.25\ \mathrm{s}$, measuring target WER vs. interferer leakage to separate diarization bottlenecks from extraction/ASR bottlenecks.
3. **Near-field distance-bubble WNG check**: Place two same-angle sources at $0.3\ \mathrm{m}$ and $2.5\ \mathrm{m}$ broadside and sweep LCMV white-noise gain across $250\text{–}1000\ \mathrm{Hz}$; whenever WNG drops below hardware self-noise budgets, add diagonal loading or multimodal cues rather than over-relying on micro-aperture curvature.
4. **Lock scoring contracts**: Report exact `meeteval` version, `collar` seconds, `regions` flag, overlap inclusion, text normalizer string, and reference channel identity side by side in every comparison table.
