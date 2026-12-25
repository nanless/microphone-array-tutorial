# Spatial Processing and Source Tracking: Algorithms, Implementations, and Engineering Contracts

🌐 [简体中文](../research/01_spatial_and_tracking.md) ｜ **English**

Organized strictly in textbook chapter order, this manual documents open-source implementations, interface contracts, executed numerical verifications, and static defect boundaries for **Chapters 1–5 and Chapter 9**. Chapter 0 cross-library numerical traps together with Chapter 12 acoustic imaging (`Acoular` and Chardon's `damas.py`), Chapter 13 distributed arrays, Chapter 14 spatial and wearable arrays, and Chapter 15 conditional target extraction and diarization now live in the dedicated [Numerical Verification Traps and Frontier Topics Manual](06_frontier_and_verification.md).

> **Scope and Reproduction Note**: Before reading external repositories, run our pure-NumPy baselines [`ch02_05_baselines.py`](../cross_chapter/ch02_05_baselines.py) and [`ch06_09_baselines.py`](../cross_chapter/ch06_09_baselines.py) to confirm time-delay signs, steering-vector conjugation, and azimuth zero conventions. Throughout this manual, multichannel complex spectra use axis order `M × F × T` (channels × frequency bins × frames) and sensor coordinates use `M × D`. `pyroomacoustics` stores coordinates as `D × M`, so adapters must transpose only the coordinate axes without reordering channels. Exact pinned commit hashes, verification dates, and full license terms are maintained in [SOURCES.lock.json](../SOURCES.lock.json), [SOURCE_STATUS.json](../SOURCE_STATUS.json), and [THIRD_PARTY_EN.md](../THIRD_PARTY_EN.md).

## Core Reference Libraries and Evidence Tiers

The table below summarizes the upstream repositories referenced most heavily in this guide alongside their verification depth (badge definitions appear in the [Manual Home](README.md)):

| Upstream Project | Pinned Version & License | Evidence Tier | Core Audited Interfaces and Key Boundaries |
|---|---|---|---|
| `libmysofa` | v1.3.5 · BSD-3-Clause | `[Verified Run]` | `loudness.c` common scaling and all-zero degeneracy; `interpolate.c` shared-delay midpoint halving bug |
| `pyroomacoustics` | v0.10.0 · MIT | `[Verified Run]` | `ModeVector`, `rt60_eyring`, `SRP` near-field disconnect, `CSSM/WAVES/TOPS` bin-indexing bugs, `rake` slice failure |
| `pyfar` | v0.8.1 · MIT | `[Verified Run]` | `exponential_sweep_time` fade-out length and `deconvolve` default full-band regularization |
| `doatools` | Pinned commit · MIT | `[Verified Run]` | `NestedArray`/`CoPrimeArray`, DA/SS, `crb_det`, `aic/mdl`, `RootMUSIC1D`, `Esprit1D` aliased-view weighting bias |
| `smpphat` | Pinned commit · GPL-3.0 | `[Verified Run]` | Duplicate-baseline merging and unsigned `roundf` undefined behavior (verified with isolated patch) |
| `SBL` / `RobustSBL` | Pinned commit · GPL-3.0 / MIT | `[Verified Run]` / `[Static Source Audit]` | `SBL` five-condition run and `M × G × F` axes; `RobustSBL` robust losses and `Ilocs` return signature |
| `pb_bss` / `ESPnet` | Pinned commit · MIT / Apache-2.0 | `[Verified Run]` / `[Static Source Audit]` | 13-function GEV/BAN/RTF/Souden/LCMV/MWF runs, `phase_correction` 3D batch-axis bug, MERL column-0 bug |
| `SOF` / `BTK2.0` / `openMHA` | Pinned commit · BSD-3 / MIT / AGPL-3 | `[Static Source Audit]` | SOF `sinc` and WNG denominator bugs; BTK subband GSC and `0/0` postfilter; openMHA binaural lookup table |
| `SAF` / `sfa` / `Politis` | Pinned commit · ISC+GPLv2 / MIT / BSD-3 | `[Verified Run]` / `[Static Source Audit]` | HRIR `estimateITDs`, SH radial compensation and NumPy 2 API drift, `tracker3d_step` empty-frame and low-ESS branches |
| `FilterPy` / `Stone Soup` | Pinned commit · MIT | `[Verified Run]` | IMM stale-weight fusion and `update(None)`, EKF `predict_update` pre-predict Jacobian, GM-PHD weight redistribution and clipping |
| `ODAS` / `LOCATA` / `ESP-SR` | Pinned commit · MIT / ODC-BY+BSD / Espressif | `[Verified Run]` / `[Static Source Audit]` | ODAS `kalman2kalman` sphere projection; LOCATA coordinates and `measures.m` indexing; ESP-SR VAD freeze and planar layout |

---

<a id="part-1-binaural"></a>

## Part I · Chapter 1: Binaural Cues, HRTF, and SOFA Interfaces

Corresponding to [Chapter 1](../../../../chapters_en/01_problem-definition.md). This part distinguishes three distinct kinds of quantities: theoretical interaural delays from rigid-head geometry, psychoacoustic discrimination thresholds from human listening tests, and numerical estimates extracted by software libraries from impulse responses or recordings.

### 1.1 Interaural Time Difference (ITD), Level Difference (ILD), and Spectral Cues

Under the textbook right-minus-left convention, whenever both ear response magnitudes are nonzero at a given frequency, the interaural level difference is $\mathrm{ILD} = 20\log_{10}(\lvert H_R\rvert/\lvert H_L\rvert)$ in dB. Left and right magnitudes of $1$ and $0.5$ yield an ILD of roughly $-6.02\ \mathrm{dB}$, swapping ears flips the sign to $+6.02\ \mathrm{dB}$, and multiplying both ears by a common nonzero gain leaves the ratio unchanged.

A Head-Related Transfer Function (HRTF) and its time-domain counterpart, the Head-Related Impulse Response (HRIR), encode left/right magnitude, phase, and pinna spectral notches jointly. ITD and ILD are summary features extracted from the same pair of responses rather than an independent third sensor. Directional spectral cues cannot be read unconditionally from an unknown recording because the ear-canal spectrum mixes the source spectrum with directional acoustic filtering.

Chapter 1's rigid-sphere Woodworth example uses head radius $0.0875\ \mathrm{m}$ and sound speed $343\ \mathrm{m/s}$. The model gives an ITD of $8.9045\ \mu\mathrm{s}$ at $1^\circ$ off frontal incidence and $655.8154\ \mu\mathrm{s}$ at the lateral ear axis; on a $16\ \mathrm{kHz}$ sampling grid ($62.5\ \mu\mathrm{s}$ per sample), these equal $0.1425$ and $10.4930$ samples.

Removing the diffracting head for two free-field sensors at the same spacing reduces the maximum straight-line delay to $0.175/343 \approx 510.2041\ \mu\mathrm{s}$. See [Aaronson & Hartmann (JASA 2014)](https://doi.org/10.1121/1.4861243) for how rigid-sphere assumptions depart from measured human ITD.

Psychoacoustic limits also depend on task definition. [Brughera, Dunai, and Hartmann (2013)](https://riunet.upv.es/server/api/core/bitstreams/f65b9337-1b1e-4013-9020-8338ac77ad6b/content) (§II.A–C, Fig. 1) measured two-interval $\Delta\mathrm{ITD}$ thresholds using equal-level headphone pure tones with synchronized envelopes: the two most sensitive listeners still converged at $1400\ \mathrm{Hz}$ but failed to converge at $1450\ \mathrm{Hz}$. This two-interval differential metric should not be equated directly with single-source free-field azimuth error or high-frequency envelope localization.

In system design, fix the required downstream output first before choosing modules:

| Product Problem | Required Inputs and Outputs | First Condition to Verify |
|---|---|---|
| Conference camera tracking active talker | Synchronized multichannel audio $\to$ direction candidates, activity, continuous tracks | Whether strong reflections spawn false tracks; how silence holds or retires tracks |
| Far-field speech fed into ASR | Multichannel audio + target statistics $\to$ enhanced speech | Target self-cancellation; evaluate both WER and speech distortion |
| Smart speaker playing while listening | Mic capture + playback reference $\to$ echo-cancelled capture | Whether playback reference is accessible and clock-locked |
| Overlapping multi-talker capture | Mixture audio $\to$ multiple streams + per-stream activity | Cross-time speaker identity consistency; single-beam output is not full separation |
| Headphone virtual direction rendering | Dry audio, direction, left/right HRIRs $\to$ binaural output | Coordinate axes, L/R channel order, individualization, head-tracking latency |

In the broader ecosystem, the SOFA [Software and APIs](https://www.sofacoustics.org/mediawiki/index.php/Software_and_APIs) directory lists the C reader `libmysofa`, the spatial mixing suite [IRCAM Panoramix](https://forum.ircam.fr/media/uploads/forumnet-legacy/2016/12/Panoramix-QuickStart2.pdf), and the headphone renderer [3D Tune-In](https://github.com/3DTune-In/3dti_AudioToolkit); the latter two are tracked here as `[Paper Index]`. Teaching exercises E01-01–E01-03 demonstrate by direct calculation that the ideal $+6.02\ \mathrm{dB}$ four-mic average gain requires uncorrelated noise across channels, and that lower total output power alone never proves an SNR improvement without component references.

### 1.2 SAF HRIR/HRTF Interface Conventions

`[Static Source Audit]` The [Spatial Audio Framework (SAF)](https://github.com/leomccormack/Spatial_Audio_Framework/blob/18fd5aba46e20787b51f28f7197a68506c965c07/framework/modules/saf_hrir/saf_hrir.h) core is ISC-licensed, while optional modules such as `saf_tracker` carry GPLv2 terms. Its `saf_hrir` module illustrates the clean separation between full HRIR representations and extracted summary cues:

| Source Entry Point | Actual Operation | Relationship to Chapter 1 & Limits |
|---|---|---|
| `framework/modules/saf_hrir/saf_hrir.c::estimateITDs` | Applies a 750 Hz 2nd-order low-pass filter to L/R HRIRs, finds the full cross-correlation peak, converts to seconds, and clamps | Bandwidth- and peak-rule-specific estimator, not a Woodworth geometric formula or auditory nerve model |
| Same file `HRIRs2HRTFs` | Computes real FFT per direction and ear; zero-pads when FFT length $\ge$ HRIR length, otherwise truncates | Inspects frequency responses from HRIRs; zero-padding adds no measured information and short FFTs drop tails |
| Same file `interpHRTFs` | Directly interpolates complex HRTFs, or switches to a magnitude-plus-ITD branch when ITDs are supplied | Interpolation rules alter magnitude and phase; test both measured and intermediate directions separately |
| `framework/modules/saf_hrir/saf_hrir.h` | Declares direction, ear, filter-length, and output memory layouts | Verify memory stride before wrapping rather than guessing left/right channel order from 2D shapes |

Two subtle numerical details appear in [`saf_hrir.c`](https://github.com/leomccormack/Spatial_Audio_Framework/blob/18fd5aba46e20787b51f28f7197a68506c965c07/framework/modules/saf_hrir/saf_hrir.c). First, `estimateITDs` locates the global maximum across **all** correlation lags first and only afterwards clamps the estimate to roughly $\pm 707.1\ \mu\mathrm{s}$; under strong early reflections, this behaves differently from searching strictly inside the physically feasible ITD interval. Second, the peak index is integer-valued with no sub-sample interpolation, giving a $20.83\ \mu\mathrm{s}$ grid step at $48\ \mathrm{kHz}$—too coarse to test $9\ \mu\mathrm{s}$ micro-delays directly.

**Minimal verification steps**: feed identical left/right impulses, ear-swapped integer-delayed impulses, near-clamp delays, and all-zero inputs to verify sign convention, grid step, and degenerate outputs before loading measured HRIR datasets.

### 1.3 `libmysofa` Normalization and Shared-Delay Interpolation Audits

`[Verified Run]` The Spatially Oriented Format for Acoustics ([SOFA](https://www.sofacoustics.org/mediawiki/index.php/Main_Page)) standardizes HRTF and spatial room impulse response exchange, and [libmysofa v1.3.5](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/README.md) (BSD-3-Clause) is its widely used C reader and interpolator.

**Coordinate and normalization conventions**. `libmysofa` uses $+X$ forward, $+Y$ left, $+Z$ up with counter-clockwise azimuth, mirroring our textbook frame ($+y$ forward, clockwise toward $+x$). In the horizontal plane with aligned listener orientation, textbook $+30^\circ$ right corresponds to SOFA $-30^\circ$ or $330^\circ$; always inspect `ListenerView`, `ListenerUp`, and receiver order per file. At the API layer, `mysofa_open` normalizes automatically whereas `mysofa_open_no_norm` preserves raw gains. Inside [`loudness.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/loudness.c) (lines 30–55), the reference direction minimizes `c[0] + c[1]` in spherical coordinates rather than true great-circle distance, and then multiplies the entire `DataIR` array by one shared scalar factor so interaural level ratios remain intact.

Our verification runners compile unmodified `loudness.c`, `interpolate.c`, and `tools.c` directly (see the [loudness report](../../ch01/reports/libmysofa_loudness.json)):

```bash
.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_loudness
.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation
```

Testing a minimal synthetic one-direction struct ($M=1, C=3, R=2, N=1$) confirms both common scaling and the zero-energy degeneracy:

| Synthetic Input `[Left, Right]` | Independent Mathematical Expectation | Actual Upstream Result | Supported Conclusion |
|---|---|---|---|
| `[1, 0.5]` | Combined energy $1^2+0.5^2=1.25$; common factor $\sqrt{2/1.25}\approx 1.264911$ | Factor $\approx 1.264911$; output $\approx [1.264911, 0.632456]$, total energy $\approx 2$, ratio $\approx 2$ | Common scaling preserves right-minus-left ILD of $\approx -6.02\ \mathrm{dB}$ |
| `[0, 0]` | Zero reference energy triggers division by zero and $\infty \times 0$ | Factor $+\infty$; both ear outputs become `NaN` | Confirms all-zero degeneracy rather than valid normalization |

**Shared-delay midpoint halving bug and unit contradiction**. The SOFA [GeneralFIR specification](https://www.sofaconventions.org/mediawiki/index.php/GeneralFIR) defines `Data.Delay` in samples and permits either a shared delay pair (`I, R`) or per-measurement delays (`M, R`). Static inspection of [`easy.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/easy.c) and [`resample.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/resample.c) reveals a documentation contradiction: the README labels float-API delays as seconds, yet the C implementation returns raw sample counts from `Data.Delay`, rescales by sample-rate ratio during resampling, and multiplies by sample rate in the short-integer API.

Compiling unmodified [`interpolate.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/interpolate.c) (full log in the [interpolation report](../../ch01/reports/libmysofa_interpolation.json)) with two positions $(-1,0,0)$ and $(1,0,0)$ carrying IRs `[2,4]` and `[4,6]` exposes an invariant failure at the equidistant midpoint:

| Delay Storage Layout & Query | Independent Expectation: L/R IR / Delay | Actual Upstream Output | Interpretation |
|---|---|---|---|
| Shared `[8,16]`, exact hit on point 1 | `[2,4]` / `[8,16]` | `[2,4]` / `[8,16]` | Zero distance returns directly |
| Shared `[8,16]`, equidistant midpoint | `[3,5]` / `[8,16]` | `[3,5]` / `[4,8]` | Shared-delay preservation invariant fails |
| Shared `[0,0]`, equidistant midpoint | `[3,5]` / `[0,0]` | `[3,5]` / `[0,0]` | Zero delays mask the bug completely |
| Per-direction `[8,16]`, midpoint | `[3,5]` / `[8,16]` | `[3,5]` / `[8,16]` | Switching to per-direction layout preserves delay |
| Per-direction `[8,16]`/`[12,20]`, midpoint | `[3,5]` / `[10,18]` | `[3,5]` / `[10,18]` | Per-direction branch accumulates neighbors properly |

The root cause lies in `interpolate.c`: the shared-delay branch multiplies the nearest-point delay by its inverse-distance weight, skips accumulating neighbor delays because the layout is shared, and still divides by the total sum of weights at the end—halving `[8,16]` to `[4,8]` at the midpoint where both weights equal $1$. Whenever a SOFA file carries nonzero shared `Data.Delay`, expand it to per-direction storage or handle delay compensation externally.

---

<a id="part-2-signal-model"></a>

## Part II · Chapter 2: Signal Model, Room Simulation, Deconvolution, and STFT

Corresponding to [Chapter 2](../../../../chapters_en/02_basics-signal-model.md). This part audits steering vectors, sound speed and room impulse response simulation, sweep deconvolution, STFT consistency, and covariance/CRB parameter definitions. Re-run the Chapter 2 upstream audits read-only via the command below (results in the [current contract report](../../ch02/reports/upstream_model_contracts.json)):

```bash
.venv/bin/python -m codes.chapters.ch02.examples.audit_upstream_models
```

### 2.1 Far-Field/Near-Field Steering Vectors and Calibration Interfaces

`[Verified Run]` Under our negative-exponential forward Fourier convention, the free-field point-source response relative to microphone 1 is $(r_1/r_m)\,e^{-\mathrm j 2\pi f (r_m - r_1)/c}$. Two widely used libraries define distinct objects that should never be subtracted elementwise from our steering vector without conversion:

- **`pyroomacoustics` 0.10.0 `ModeVector`**: Inside [`doa/doa.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/doa.py), the `near` branch computes Euclidean distances but returns `exp(+j*omega*dist/c)`, reversing the phase sign and omitting $1/r$ spherical spreading. On three mics at $[-0.1, 0, 0.1]\ \mathrm{m}$ and a near-field source at $[0.2, 0, 0]\ \mathrm{m}$ (distances $[0.3, 0.2, 0.1]\ \mathrm{m}$, $1\ \mathrm{kHz}$), upstream `near` yields relative phases $[+104.96^\circ, 0^\circ, -104.96^\circ]$ with unit magnitudes, whereas our physical model has opposite phases and amplitude ratios $[2/3, 1, 2]$.
- **`Acoular` `transfer` vs. `steer_vector`**: [`fbeamform.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/fbeamform.py) computes the transfer vector $\vec a$ (with $1/r$ ratio and negative-exponential phase, cast to `float32` phase in [`fastFuncs.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/fastFuncs.py)), and `steer_vector(f)` transforms $\vec a$ into beamformer weights $\vec w$ according to `steer_type`.

Executing all four `steer_type` branches on the same three-mic setup (reference distance $0.2\ \mathrm{m}$) verifies their distinct target responses $\vec w^H\vec a$ and white-noise output powers $\|\vec w\|_2^2$:

| `steer_type` | Target Response $\vec w^H\vec a$ | Squared Weight Norm $\|\vec w\|_2^2$ | Physical Normalization Meaning |
|---|---:|---:|---|
| `classic` | $11/9 \approx 1.2222$ | $1/3$ | Phase alignment only, equal-magnitude weights |
| `inverse` | $1$ | $7/18 \approx 0.3889$ | Per-channel inverse spreading (unit gain, boosts distant-mic noise) |
| `true level` | $1$ | $9/49 \approx 0.1837$ | Matched-filter normalization (distortionless pressure, minimum white noise) |
| `true location` | $7/(3\sqrt{3}) \approx 1.3472$ | $1/3$ | Unit-norm steering to prevent distance bias in peak location |

For hardware calibration, Acoular's [`calib.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/calib.py) expects frequency-domain factors flattened into a 1D vector of length `M*F` broadcast row-wise, and XML calibration files load real magnitude scalars (Pa/unit) rather than full directional complex responses. Similarly, HARKTOOL5 3.5.0's `harktoolcli-validtf.c` calls `withoutLoadingMatrix`, checking only container headers rather than validating complex phase spectra.

Real device measurements should archive at least five provenance categories:

| Measurement Layer | Required Metadata | What It Governs |
|---|---|---|
| Geometry & channels | Metric coordinates, channel order, missing-mic flags | Path-length differences and azimuth sign |
| Magnitude calibration | Per-channel sensitivity, units, calibration band | Whether digital power maps to physical $\mathrm{Pa}^2$ |
| Complex response calibration | Frequency grid, directions, phase reference, measurement protocol | Manifold mismatch, mainlobe width, null depth |
| Sampling synchronization | Shared master clock or drift/offset logs, timestamp origin | Stationary TDOA vs. time-varying drift |
| Acoustic environment | Sound speed, temperature, humidity, pressure, flow model | Propagation delay scale and homogeneous-medium model |

<a id="speed-of-sound"></a>

### 2.2 Sound Speed Models and Room Impulse Response Simulation

`[Verified Run]` Textbook derivations adopt $c = 343\ \mathrm{m/s}$ near room temperature; reproducible simulations must record the exact sound-speed formula and RIR filtering boundaries.

**Empirical sound speed and ignored pressure**. `pyroomacoustics` 0.10.0 [`parameters.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/parameters.py) implements `calculate_speed_of_sound(t, h, p)` as `331.4 + 0.6*t + 0.0124*h` ($t$ in $^\circ\mathrm{C}$, relative humidity $h \in [0, 100]$), ignoring `p` completely. Executing `(20°C, 0%, 101.325 kPa)` gives $343.4\ \mathrm{m/s}$; changing humidity to `50%` gives $344.02\ \mathrm{m/s}$; changing pressure to `80 kPa` still yields $344.02\ \mathrm{m/s}$.

When thermodynamic precision and uncertainty budgets matter, consult [Gavioso et al. (JPCRD 2025)](https://doi.org/10.1063/5.0294663) ([INRiM manuscript](https://iris.inrim.it/retrieve/3fb286b8-b616-4d85-9c76-d08d22e41af2/Gavioso_et.pdf)), experimentally validated over $284\text{–}301\ \mathrm{K}$, $99.5\text{–}100\ \mathrm{kPa}$, $30\%\text{–}60\%$ RH, and $400\text{–}700\ \mathrm{ppm}\ \mathrm{CO}_2$ (author LabVIEW VIs are `[Static Source Audit]`, GPL-3.0). The textbook $\lambda/16$ path-difference criterion traces to [ETSI ETR 273-1-1 (§7.2.3.1)](https://www.etsi.org/deliver/etsi_etr/200_299/2730101/01_60/etr_2730101e01p.pdf).

**Image-source absorption and RIR high-pass boundaries**. [Allen & Berkley (1979)](https://users.umiacs.umd.edu/~ramanid/cmsc828d_audio/AllenBerkley79.pdf) and `pyroomacoustics` [`acoustics.py::inverse_sabine`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/acoustics.py) distinguish **energy absorption** $\alpha$ from **amplitude reflection** $\sqrt{1-\alpha}$: $\alpha=0.36$ gives an amplitude factor of $0.8$ per bounce and $0.64^2 = 0.4096$ energy after two bounces.

Because `pyroomacoustics` 0.10.0 applies a $10\ \mathrm{Hz}$ zero-phase high-pass filter to each RIR by default, separating direct and reverberant components requires matched RIR lengths and filter boundaries. Appendix B's six-position study ([`room_srp_exercise.py`](../../appendix_b/examples/room_srp_exercise.py)) matches lengths with a fully absorbing reference room, yielding $T_{20}$-extrapolated $T_{60}$ of $0.546\text{–}0.563\ \mathrm{s}$ against the $0.6\ \mathrm{s}$ design target.

**`measure_rt60` zero returns and `rt60_eyring` air-absorption sign bug**. [`experimental/rt60.py::measure_rt60`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/experimental/rt60.py) defaults to `decay_db=60` (pass `decay_db=20` explicitly for $T_{20}$; Schroeder theory in [Schroeder, 1965](https://doi.org/10.1121/1.1909343) and [Broch & Jensen, 1966](https://www.bksv.com/media/doc/TechnicalReview1966-4.pdf)). Running the function returns $0.6000\ \mathrm{s}$ on an exact exponential decay, yet silently returns finite `0.0 s` (with warnings) on all-zero inputs or `[0, 0, 1]`—always separate degenerate zero returns from valid decay fits.

More seriously, [`acoustics.py::rt60_eyring`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/acoustics.py) evaluates denominator $S\ln(1-a) + 4mV$. Because $S\ln(1-a) < 0$ for $0 < a < 1$, increasing positive air absorption $m$ first *increases* predicted $T_{60}$ and then flips it negative; furthermore, `room.py::rt60_theory` sums inverse wall terms that each repeat the same volume air-absorption term. Executing on $S=100\ \mathrm{m}^2, V=56\ \mathrm{m}^3, a=0.2, c=343\ \mathrm{m/s}$ confirms:

| Air Absorption $m$ ($\mathrm{m}^{-1}$) | Upstream `rt60_eyring` (s) | Independent Positive-Absorption Ref (s) | Diagnostic Mechanism |
|---:|---:|---:|---|
| $0$ | $0.404330$ | $0.404330$ | Exact match with zero air absorption |
| $0.001$ | $0.408430$ | $0.400312$ | Upstream value increases anomalously with absorption |
| $0.01$ | $0.449448$ | $0.367445$ | Denominator moves closer to zero |
| $0.1$ | $-105.346349$ | $0.201778$ | Denominator flips sign, yielding unphysical negative time |

### 2.3 STFT, WOLA Reconstruction, and Cross-Frame Consistency

`[Static Source Audit]` Our [`spectral.py`](../../ch02/core/spectral.py) fixes one-sided spectral arrays to `M × F × L`. For real signals, one-sided bins $0\le k\le \lfloor N/2\rfloor$ map to $f_k = k f_s / N$, whereas the upper half $k > N/2$ of a full DFT represents negative frequencies $(k-N)f_s/N$. Implementations must separate three distinct properties:

1. **Perfect reconstruction (NOLA/COLA) $\neq$ multiplicative transfer function (MTF)**: [Avargel & Cohen (2007)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf) show that an LTI system in finite-window STFT involves cross-frame convolution and cross-band coupling. An impulse delayed beyond one window length produces output in a frame with zero input, which per-bin multiplication cannot represent. Always evaluate MTF error against the STFT of a true time-domain linear convolution.
2. **Periodic window sums $\neq$ finite-signal boundary coverage**: `pyroomacoustics` [`compute_synthesis_window`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/transform/stft.py) normalizes by periodic shifted window squares, yet E02-03 shows a zero-endpoint Hann window still drops an unpadded leading sample. SciPy recommends `ShortTimeFFT` over legacy [`stft`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.stft.html) (align `boundary`, `padded`, scaling, and time origin when migrating), and [`periodogram`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html) defaults to `detrend='constant'`, removing DC while doubling interior one-sided bins (DC and even-$N$ Nyquist counted once).
3. **Cross-frame consistency projection**: Even when NOLA holds and DC/Nyquist imaginary parts are zero, modified spectra can assign conflicting values to shared overlap samples ([Griffin & Lim, 1984](https://dub.ucsd.edu/CATbox/Reader/GriffinLimMSTFT.pdf); [Wisdom et al., 2018](https://arxiv.org/pdf/1811.08521)). [E02-18](../../../../chapters_en/02_basics-signal-model.md#e02-18) and [`stft_consistency.py`](../../ch02/core/stft_consistency.py) confirm that one-sided rFFT distances match full-DFT consistency errors only with interior doubling weights `[1, 2, 1]` for a 4-point even window.

**Minimal verification steps**: pass a unit impulse, a nonzero constant, and a random sequence whose length is not divisible by the hop size through STFT/iSTFT to check endpoints, startup delay, DC preservation, and energy conservation—never rely solely on steady sinusoids.

<a id="pyfar-deconvolution"></a>

### 2.4 ESS Sweep Generation and Band-Limited Deconvolution: `pyfar`

`[Verified Run]` Exponential Sine Sweep (ESS) measurement separates linear impulse responses from harmonic distortion in time via matched inverse filtering ([Farina, AES 108th, 2000](https://angelofarina.it/Public/Papers/134-AES00.PDF)). [pyfar v0.8.1](https://github.com/pyfar/pyfar/tree/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a) (MIT) provides general sweep generation and regularized spectral inversion:

- **`exponential_sweep_time`**: [`signals/deterministic.py`](https://github.com/pyfar/pyfar/blob/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a/pyfar/signals/deterministic.py) uses a default fade-out of $90$ samples—$5.625\ \mathrm{ms}$ at $16\ \mathrm{kHz}$ rather than the $\approx 2\ \mathrm{ms}$ docstring example for $44.1/48\ \mathrm{kHz}$—and supplying `sweep_rate` overrides `n_samples`.
- **`regularized_spectrum_inversion` and `deconvolve`**: [`dsp/dsp.py`](https://github.com/pyfar/pyfar/blob/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a/pyfar/dsp/dsp.py) computes $X^*/(\lvert X\rvert^2 + \epsilon)$. Although the docstring describes `frequency_range=None` as bypassing regularization, the pinned source actually substitutes `[0, f_s/2]` and applies the default `regu_inside = 1e-10` scaled by maximum spectral power.

Executing all six pinned helper bodies on single-channel inputs verifies two exact numerical checks:

1. **Four-point analytical check**: For excitation $[1, 1/2]$, path $[1, 0, 1/2]$, full convolution output $[1, 1/2, 1/2, 1/4]$, and absolute $\epsilon = 1/4$, upstream recovers exact one-sided spectrum $[27/20, 5/12, 3/4]$ and four-tap IR $[11/15, 3/20, 19/60, 3/20]$. This matches the per-bin objective of [E02-17](../../../../chapters_en/02_basics-signal-model.md#e02-17); it imposes no 3-tap finite-support constraint, so truncating the fourth tap does not produce a support-constrained solution.
2. **Default regularization bias on a sweep**: On an $8\ \mathrm{kHz}$, $1024$-sample, $100\text{–}3000\ \mathrm{Hz}$ sweep through $[0.8, 0, 0, 0.25]$ ($2048$-point FFT), explicit zero regularization gives maximum IR error $\approx 1.04\times 10^{-14}$, whereas default `frequency_range=None` injects $\epsilon \approx 2.2031\times 10^{-8}$ and raises maximum error to $\approx 9.01\times 10^{-5}$. [E02-17](../../../../chapters_en/02_basics-signal-model.md#e02-17) further uses our pure-NumPy kernel [`deconvolution.py`](../../ch02/core/deconvolution.py) and four synthetic WAVs to separate full $65536$-sample out-of-support energy from the true $161$-sample support.

### 2.5 Spatial Covariance Estimation and Theoretical CRB Bounds

`[Verified Run]` Our [`covariance.py`](../../ch03/core/covariance.py) computes uncentered spatial second moments; before cross-library comparison, check whether sample means are subtracted and whether the denominator is $L$ or $L-1$. Mask-weighted moments normalize by total weight after dividing by the maximum weight to prevent underflow, explicitly rejecting all-zero masks (E02-06 verifies scale invariance across $10^{-4}, 1, 10^{4}$). Recursive smoothers must track accumulated weight to eliminate zero-initialization bias (E02-05, E02-07), and shrinkage $(1-\rho)\hat{\mathbf R}+\rho\mu\mathbf I$ ($\mu=\operatorname{tr}(\hat{\mathbf R})/M$) lifts zero eigenvalues only when $\hat{\mathbf R}\succeq\mathbf 0$ and $\mu>0$.

For narrowband localization lower bounds, [doatools `performance/crb.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/performance/crb.py) separates deterministic (`crb_det_farfield_1d`), stochastic (`crb_sto_farfield_1d`), and uncorrelated stochastic (`crb_stouc_farfield_1d`) models. Three conventions matter at call time: `sigma` is noise **variance** (not standard deviation), `P` must be a 2D $K\times K$ matrix (1D `[10]` is rejected), and output units follow the angle input (`rad²` or `deg²`).

Executing `crb_det_farfield_1d` for $M=6$, spacing $0.014\ \mathrm{m}$, wavelength $0.343\ \mathrm{m}$, $P=10$, $\sigma=1$, and $100$ independent snapshots matches Chapter 4 Eq. (4-30) within $10^{-12}$ relative tolerance:

| Angle (Off Broadside) | Upstream Std Dev Converted to Degrees | Independent Closed-Form Check |
|---|---:|---|
| $0^\circ$ | $1.19419384^\circ$ | $\mathrm{rad}^2$ variance $\times (180/\pi)^2$ agrees with $\mathrm{deg}^2$ call |
| $60^\circ$ | $2.38838768^\circ$ | $\cos 60^\circ = 1/2$ quadruples variance and doubles std dev |

---

<a id="part-3-geometry"></a>
<a id="coarray"></a>

## Part III · Chapter 3: Array Geometry, Difference Coarrays, and Calibration

Corresponding to [Chapter 3](../../../../chapters_en/03_array-geometry.md). This part consolidates sparse array construction, virtual covariance reconstruction, geometric rank, and self-calibration contracts. Re-run the Chapter 3 `doatools` audits and anchored self-calibration checks via (results in the [coarray contract report](../../ch03/reports/upstream_coarray_contracts.json)):

```bash
.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray
.venv/bin/python -m codes.chapters.ch03.examples.self_calibration_demo
```

### 3.1 Nested/Coprime Coordinates and Contiguous Difference Lags

`[Verified Run]` Pinned [doatools `model/arrays.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/arrays.py) and [`model/coarray.py::WeightFunction1D`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/coarray.py) generate sparse coordinates and signed difference-lag multiplicities. Keep the grid spacing `d0` fixed to physical hardware rather than silently scaling it to half-wavelength per frequency. Running three standard designs with $d_0 = 0.02\ \mathrm{m}$ highlights critical defaults:

| Call & Parameters | Sensor Indices (in `d0`) | Distinct Lags / Central ULA / Virtual Dim $M_v$ | Integration Checkpoints |
|---|---|---|---|
| `NestedArray(3, 3, d0)` | `{0, 1, 2, 3, 7, 11}` | $23$ / $23$ / $12$ | Physical aperture $11d_0$, hole-free; matches 6-mic textbook example |
| `CoPrimeArray(3, 4, d0, mode='m')` | `{0, 3, 6, 9, 4, 8}` | $17$ / $13$ / $7$ | Fig. 10 6-mic basic coprime array; **unsorted** indices require preserving channel order |
| `CoPrimeArray(3, 4, d0)` | `{0, 3, 6, 9, 4, 8, 12, 16, 20}` | $35$ / $29$ / $15$ | Default `mode='2m'` yields a **9-mic** extended array; do not compare against 6-mic plots |

Two details warrant attention in `WeightFunction1D`. First, `get_central_ula_size()` scans outward from lag zero and returns the full two-sided contiguous span $2L+1$ (one-sided virtual dimension $M_v = L+1$) without interpolating holes; trust the `while` loop over an off-by-one phrasing in an older docstring. Second, the $36$ ordered pairs of a 6-mic nested array share only $6$ physical sensors—do not interpret $23$ distinct lags as $23$ independent microphone channels or $23$ guaranteed resolvable sources.

### 3.2 Direct Augmentation (DA) vs. Coarray Spatial Smoothing (SS)

`[Verified Run]` In [doatools `estimation/coarray.py::CoarrayACMBuilder1D`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/coarray.py), covariance entries sharing a signed lag are averaged into $\vec z = [r[-L], \ldots, r[L]]^\top$ and mapped to an $M_v \times M_v$ virtual matrix ([Pal & Vaidyanathan, 2010](https://authors.library.caltech.edu/records/e8ge0-xc746)):

- **Direct augmentation (`method='da'`)**: Packs contiguous subvectors into Toeplitz matrix $\mathbf T$ ($T_{ij} = r[i-j]$). Under finite snapshots, $\mathbf T$ can acquire negative eigenvalues even when the physical covariance is positive semidefinite.
- **Spatial smoothing (default `method='ss'`)**: Averages subvector outer products $\mathbf R_{\mathrm{ss}} = M_v^{-1}\sum_q \vec z_q \vec z_q^H = \mathbf T\mathbf T^H / M_v$. This guarantees PSD output, squaring and dividing the eigenvalues of Hermitian $\mathbf T$ by $M_v$—which flips negative eigenvalues positive and can reorder them.

The two outputs carry different physical units. If spectra are in $\mathrm{V}$, $\mathbf T$ has units $\mathrm{V}^2$ while $\mathbf R_{\mathrm{ss}}$ has units $\mathrm{V}^4$; doubling signal amplitude scales DA by $4$ and SS by $16$, so $\mathbf R_{\mathrm{ss}}$ cannot be compared elementwise as physical sensor power.

Executing the pinned source (with local compatibility aliases for NumPy 2's removed `np.float_`/`np.complex_`) on [E03-07](../../../../chapters_en/03_array-geometry.md#e03-07) (positions `{0, 1, 3}`, sources $0^\circ/30^\circ$, white noise $0.1$) and single-snapshot $\vec x = [1, 0, 1]^\top$ gives zero elementwise error: ideal DA eigenvalues $[0.1, 0.1, 4.1, 4.1]$ map to SS $[0.0025, 0.0025, 4.2025, 4.2025]$, while single-snapshot DA exhibits a negative eigenvalue $[-1/3, 2/3, 2/3, 5/3]$ that SS squares into $[1/36, 1/9, 1/9, 25/36]$ without recovering the missing second source rank.

### 3.3 Geometric Rank, Alias-Free Domains, and Forward Perturbation Models

`[Verified Run]` Distinguish **delay-model geometric rank** from **single-frequency phase uniqueness**: collinear sensors resolve one projection, planar arrays retain broadside-normal mirror symmetry, and 3D arrays still require checking wrapped phase ambiguities. [Tucker, Zhao, Ahmad, and Potter (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9757818/) prove that planar unilateral alias-free operation requires the shortest nonzero ambiguity lattice vector to have norm strictly greater than $2$; a regular hexagon touches ambiguity at $d = \lambda/\sqrt{3}$ (yielding the textbook $5.28\ \mathrm{kHz}$ cutoff for a $7.5\ \mathrm{cm}$ ring; author MATLAB scripts [Alias-free-Arrays](https://github.com/Zhao-Shen/Alias-free-Arrays/tree/4c80e169518d44f8333aac7f13c935286538f670) lack a license and remain `[Paper Index]`). [E03-14](../../../../chapters_en/03_array-geometry.md#e03-14) and [E03-15](../../../../chapters_en/03_array-geometry.md#e03-15) quantify near-coplanar ill-conditioning and multi-frequency disambiguation.

Forward mismatch injection is not inverse calibration. [doatools `model/perturbations.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/perturbations.py) injects specified errors (`GainErrors` multiplies by $1+g_m$, `PhaseErrors` by $e^{\mathrm j\phi_m}$, `MutualCoupling` left-multiplies by $\mathbf C$). Running the pinned source uncovers five input-validation bugs:

| Upstream Method & Input | Observed Pinned Behavior | Wrapper Requirement |
|---|---|---|
| `GainErrors([0.1, 0.2])`, `PhaseErrors([0.1, 0.2])` | List-to-array branch assigns a misspelled local variable, then reads `.ndim` on the raw list (`AttributeError`) | Always pass properly shaped NumPy arrays |
| `MutualCoupling` with $2\times 3$ array | Square check uses `and` instead of `or`, silently accepting non-square matrices | Explicitly assert $M\times M$ shape before calling |
| `MutualCoupling` with 1D array | Indexes second dimension length (`IndexError`) | Validate `ndim == 2` at the boundary |
| `CoarrayACMBuilder1D` with $3\times 4$ matrix | [`ensure_covariance_size`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/core.py#L14) checks row count twice; extra column is silently ignored | Verify both dimensions and Hermitian PSD explicitly |
| `CoarrayACMBuilder1D` with $3\times 2$ matrix | Passes size check, crashes later with `IndexError` | Do not rely on late indexing exceptions for input checking |

On the estimation side, [E03-13](../../../../chapters_en/03_array-geometry.md#e03-13) shows OLS attenuation bias under a noisy reference (true gain $2$ estimates as $1.6$ with smaller residual $3.2$ vs. $4$). Deeper unidentifiability appears in [`self_calibration_demo.py`](../../ch03/examples/self_calibration_demo.py) (cf. [Tashev, 2004](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf); [Weiss & Friedlander, 1990](https://doi.org/10.1007/BF01201215)).

For a ULA, shifting every direction cosine by $\delta$ while multiplying sensor phases by $e^{-\mathrm j\kappa m d \delta}$ leaves all complex predictions unchanged. Providing an external phase anchor mis-specified by $+5^\circ$ still fits noiseless data to $10^{-28}$ residual while biasing broadside DOA by $-6.84^\circ$. When inverting mutual coupling $\mathbf C^{-1}$, always distinguish post-mixing noise (amplified by ill-conditioned $\mathbf C^{-1}$) from pre-mixing noise.

<a id="sec-39-10"></a>

### 3.4 Synchronous TDOA Self-Calibration, Measured Manifolds, and Asynchronous Calibration

`[Static Source Audit]` When both microphone and source coordinates are unknown, TDOA self-calibration introduces unknown emission-time offsets $o_j$ ([Kuang et al., ICASSP 2013](https://www.lunduniversity.lu.se/lup/publication/e90f122e-669e-44c8-8da8-41fae8645aae); [Zhayida et al., 2016](https://arxiv.org/html/1610.02392)). Auditing [StructureFromSound](https://github.com/kalleastrom/StructureFromSound/tree/9b7db79a489d347bed9a38bd38224e65c273660a) (GPL-3.0, [`calcresandjac.m`](https://github.com/kalleastrom/StructureFromSound/blob/9b7db79a489d347bed9a38bd38224e65c273660a/matlab/tdoa/calcresandjac.m)) shows residual $e_{ij} = \|\vec x_i - \vec y_j\| + o_j - D_{ij}$ in meters, giving ideal offset $o_j = -\|\vec x_1 - \vec y_j\|$ (opposite to some comments in the same repository).

Static review also logs six practical reproduction obstacles: `main.m` hardcodes author-machine paths; `sfs_system_v1` overwrites sound speed to $340\ \mathrm{m/s}$ rather than the paper's $343\ \mathrm{m/s}$; `tdoa_offset_ransac` requires 7 mics and 6 complete columns; `tdoa_offset` depends on `multipol` and contains interactive `keyboard` breakpoints; `bundletdoa.m` damps all variables without resolving global rigid-body/mirror gauge freedom; and alternate `sfs_system_v2` retains merge-conflict markers.

For measured manifolds, [HARKTOOL5 3.5.0](https://www.hark.jp/document/tf/generating_transfer_functions/Generating_a_Transfer_Function_Using_HARKTOOL5.html) (HARK License v2.0, research/academic scope) separates TSP recording (`calctfrec.c`) from geometric free-field synthesis (`calctfgeo.c`); note that `calctfgeo.c::writeNormalizeInfo` ignores requests to disable normalization and always outputs normalized responses. Firmware configuration patterns appear in [Infineon AN240916](https://documentation.infineon.com/psocedge/docs/fqo1761931960980) (`cy_afe_configurator_settings.{c,h}` carry Apache-2.0 headers, whereas the core binary library remains under Infineon EULA).

With known directions and unknown baseline plus fixed channel delay, [E03-16](../../../../chapters_en/03_array-geometry.md#e03-16) shows that four azimuths at equal elevation keep the direction matrix rank-3 yet make height and constant delay collinear; [`baseline_calibration.py`](../../ch03/core/baseline_calibration.py) rejects rank-deficient designs. Asynchronous multi-array calibration adds clock offset and drift across three representative lines of work:

| Original Route | Inputs and Additional Assumptions | Target Unknowns and Key Change | Current Evidence in This Book |
|---|---|---|---|
| [Gburrek et al. 2021, §§1–2](https://link.springer.com/article/10.1186/s13636-021-00210-x) | Known intra-node geometry and sync; coarse sync linking same utterance, DOA and acoustic distance (2D) | Jointly recovers node geometry with distance providing scale; avoids cross-node exact TDOA | `[Paper Index]` Primary text read; system not executed |
| [Wang et al. 2024 Preprint v1, §§II–III](https://arxiv.org/html/2405.19813v1) | Known intra-node geometry and sync, cross-array TDOA/DOA, source odometry | Jointly estimates node poses, clock offsets, drift rates, and source track; Jacobian rank tests local identifiability | `[Paper Index]` Model and rank condition audited |
| [Zhang et al. 2025 Preprint v1, §§II–III](https://arxiv.org/html/2502.06195v1) | Temporal TDOA-S, spatial TDOA-M, DOA, odometry, known event intervals | Exploits distinct drift/offset couplings for initialization followed by weighted Gauss–Newton | `[Static Source Audit]` Author repo audited; no license, index only |

Static inspection of the 2025 repository [Hybrid-TDOA-Multi-Calib](https://github.com/AISLAB-sustech/Hybrid-TDOA-Multi-Calib/tree/4cc21cb06b9f82f83cc90d65a418f2b100748254) (no explicit license, index only) notes that `SRP-PHAT-DOA.py` forces the upper hemisphere via `abs(z)` and flips `y`; Jacobian local DOAs point along wave travel rather than toward the source; the simulation script contains a `clc7` typo and mixes $346\ \mathrm{m/s}$ (SRP) with $340\ \mathrm{m/s}$ (real solver); and `compute_error.m` measures a single rotated vector angle rather than full $\mathrm{SO}(3)$ geodesic error.

---

<a id="part-4-doa"></a>

## Part IV · Chapter 4: Sound Source Localization (DOA) and SELD

Corresponding to [Chapter 4](../../../../chapters_en/04_doa-estimation.md). This part covers cross-correlation and SRP acceleration, near-field geometric least squares, subspace methods and wideband focusing, direct-path cues, sparse Bayesian localization, and SELD / semantic acoustic imaging interfaces.

Pure-NumPy audits run directly from the main `.venv`; re-running `audit_upstream_doa.py` requires an isolated environment with matching `pyroomacoustics 0.10.0` and `SciPy`:

```bash
.venv/bin/python -m codes.chapters.ch04.examples.audit_said_compression
.venv/bin/python -m codes.chapters.ch04.examples.mdl_repeated_trials
```

### 4.1 GCC-PHAT, SRP-PHAT, Hierarchical Search, and SMP-PHAT

`[Verified Run]` Implementations of TDOA and steered-response power diverge primarily in spectral weighting, near-field wiring, score normalization, and low-level integer casts:

- **GCC weighting family**: CC, Roth, SCOT, and PHAT ([Knapp & Carter, 1976](https://doi.org/10.1109/TASSP.1976.1162830)) reweight the same cross-spectrum. On unsmoothed single-frame periodograms $\sqrt{S_{11}S_{22}} = \lvert S_{12}\rvert$, causing SCOT and PHAT to coincide identically; fix spectral smoothing and denominator floors before comparing. Because PHAT alters spectral magnitude, zero-padding to $2L-1$ no longer guarantees exact finite-support linear correlation equivalence.
- **PRA `SRP` near-field disconnect and score scale**: Static and runtime checks of `pyroomacoustics` 0.10.0 [`doa/doa.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/doa.py) and [`doa/srp.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/srp.py) show that `DOA.__init__` never forwards `mode` to `ModeVector` (always defaulting to `'far'`) and `GridCircle/GridSphere` never build a distance axis from `r`. Passing two radii `[0.2, 0.5]` raises `ValueError`; single radius `[0.2]` constructs unit-norm grid points whose phase table is identical to `'far'`. Furthermore, `SRP._process` normalizes per-channel spectra, adds an angle-independent constant `T*M*F`, and divides by `T*F*P`—equaling twice our `srp_phat` score plus $M/P$ when all bins exceed floors, so absolute peak heights and peak-to-background ratios are not directly comparable.
- **Hierarchical search and matrix reduction**: [ODAS `mod_ssl.c`](https://github.com/introlab/odas/blob/bcb845434495e293df3d48f1203b7a86e1852449/src/module/mod_ssl.c) (`[Static Source Audit]`, [Grondin & Michaud, 2019](https://arxiv.org/abs/1812.00115)) performs coarse-to-fine spherical scanning and masks out neighborhood correlations after each peak; its `pots` scores are scaled by `interpRate` and are neither metric coordinates nor probabilities. SVD-PHAT ([single](https://arxiv.org/abs/1811.11785), [multi-source](https://sls.csail.mit.edu/publications/2019/Grondin_Interspeech-2019.PDF)) projects PHAT observations via truncated SVD, and [X-SRP](https://arxiv.org/html/2405.02991v2) modularizes SRP components (both `[Paper Index]`).
- **SMP-PHAT pair merging and undefined-behavior bug**: [SMP-PHAT](https://github.com/FrancoisGrondin/smpphat/blob/6fd33e6eb3251078a4cd9793dde909e2500265cc/src/system.c) (GPL-3.0, [Grondin et al., 2022](https://arxiv.org/abs/2203.14409v1)) sums PHAT cross-spectra across identical far-field baseline vectors (conjugating antiparallel pairs) before sharing one inverse FFT. Note that `CMakeLists.txt` hardcodes `-msse3` and `-ffast-math`, `wav_construct` accepts only standard 16-bit PCM headers, and the source merge tolerance is `1e-5` versus `1e-4` in the paper.

Compiling unmodified `system.c` on ARM64 (single-precision FFTW 3.3.10) on a 4-mic diamond ($r=0.032\ \mathrm{m}$, true angle $45^\circ$, $4\times$ interpolation) exposed a serious portability bug: `system.c` casts potentially negative `roundf` outputs **to `unsigned int` first** before adding the center offset—C undefined behavior that clamps all negative shifts to `0` on ARM64. That corrupted $66$ lookup indices and produced a $76.56$ max SRP-vs-SMP discrepancy even though both argmax peaks coincidentally landed at $45^\circ$ (see [original report](../../ch04/reports/smpphat_reference.json)).

Casting `roundf` to a signed integer in an isolated scratch overlay ([overlay runner](../../ch04/examples/reproduce_smpphat_portable_overlay.py), [report](../../ch04/reports/smpphat_portable_overlay.json)) reduced max absolute error against an independent direct DFT below $1.8\times 10^{-5}$ on both the regular and $0.5\ \mathrm{mm}$-perturbed arrays.

### 4.2 Near-Field TDOA Nonlinear Least Squares and Observability

`[Paper Index]` Corresponding to [Chapter 4 §4.4](../../../../chapters_en/04_doa-estimation.md#sec-4-4). Two-stage near-field localization fits measured range differences to candidate 3D positions weighted by the TDOA error covariance. [Chan & Ho (1994)](https://doi.org/10.1109/78.301830) formulate a two-stage weighted algebraic estimator, whereas [Foy (1976)](https://doi.org/10.1109/TAES.1976.308294) linearizes iteratively around the current estimate via Taylor expansion; do not conflate either with a generic unweighted optimizer.

Three minimal engineering checks are essential: first, a shared reference mic creates off-diagonal TDOA error correlations; second, verify the range-difference Jacobian by finite differences and sweep source range outward to observe radial ill-conditioning (convergence to a finite range does not prove range observability); third, initialize from multiple seeds or a coarse grid to detect mirror solutions and boundary clamps.

### 4.3 Classical Spatial Spectra and Subspace Methods: Bartlett, Capon, MUSIC, `root-MUSIC`, and ESPRIT

`[Verified Run]` Classical scanning spectra and parametric subspace estimators require careful attention to units, compatibility, and memory aliasing:

- **Bartlett/Capon power vs. MUSIC pseudo-spectrum**: [Capon (1969)](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) (Eq. 18) and Bartlett output power-like quantities whereas MUSIC outputs a subspace-orthogonality pseudo-spectrum; their peak heights are not comparable in the same units. `pyroomacoustics` [`doa/music.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/music.py) `NormMUSIC` divides each bin by its peak before broadband combination—neither pre-whitening colored noise nor down-weighting noise-only bins. Industrial [HARK `LocalizeMUSIC`](https://www.hark.jp/document/hark-document-en/subsec-LocalizeMUSIC.html) (`[Static Source Audit]`) defaults to non-causal `WINDOW_TYPE=FUTURE` (select `PAST` for causality), defines $0^\circ$ straight ahead increasing left, and treats noise covariance differently across SEVD vs. GEVD/GSVD modes.
- **`doatools` `RootMUSIC1D` NumPy 2 break**: Pinned [`estimation/music.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/music.py) calls `np.complex_`, removed in NumPy 2, raising `AttributeError` directly. Supplying a local `complex_ -> complex128` alias recovers $29.9999997^\circ$ on a 6-mic half-wavelength ULA with a true $30^\circ$ source.
- **`doatools` `Esprit1D` aliased-view weighting bug**: [Roy & Kailath (1989)](https://alumni.media.mit.edu/~aggelos/papers/roykailath89.pdf) rely on strictly shift-invariant subarrays. Pinned [`estimation/esprit.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/esprit.py) defaults to `formulation='ls'` despite a docstring claiming TLS, and slices overlapping memory views `Es1 = Es[:-displacement, :]` and `Es2 = Es[displacement:, :]` (lines 120–125) before scaling both in-place—double-scaling overlapping rows and breaking shift invariance.

Running the unmodified upstream package on an 8-mic half-wavelength ULA with population covariance $\mathbf R = \mathbf A\mathbf A^H + 0.1\mathbf I$ and true angles $-5^\circ, 10^\circ$ ([script](../../ch04/examples/reproduce_doatools_esprit.py), [report](../../ch04/reports/doatools_esprit_reference.json)):

| Formulation | Upstream `row_weights='default'` (°) | Upstream `row_weights='none'` (°) | Safe Copy + Same Weights (°) |
|---|---|---|---|
| LS | $-6.5085,\ 11.5278$ (bias $\approx 1.53^\circ$) | $-5.0000,\ 10.0000$ | $-5.0000,\ 10.0000$ |
| TLS | $-6.4780,\ 11.4969$ (bias $\approx 1.50^\circ$) | $-5.0000,\ 10.0000$ | $-5.0000,\ 10.0000$ |

All four calls returned `resolved=True` despite the $\approx 1.5^\circ$ bias under default weights. Passing `row_weights='none'` or copying subarrays prior to weighting eliminates the bias cleanly.

### 4.4 Source Counting and Wideband Focusing: AIC/MDL, Spatial Smoothing, CSSM, WAVES, and TOPS

`[Verified Run]` Subspace estimators depend critically on source count detection, decorrelation preprocessing, and cross-frequency bin alignment:

- **AIC/MDL constants and underflow**: [doatools `source_number.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/source_number.py) ([Wax & Kailath, 1984](https://doi.org/10.1109/ICASSP.1984.1172389); [1985](https://doi.org/10.1109/TASSP.1985.1164557)) expects **ascending** eigenvalues; `aic` is half our constant-stripped score and `mdl` retains $\frac{1}{2}\ln N$ (same argmin). Critically, upstream `ld_stat` multiplies raw eigenvalues directly and underflows to $+\infty$ at tiny scales, whereas our `doa.py::mdl_source_count` computes shifted log-sums ([E04-05](../../../../chapters_en/04_doa-estimation.md#e04-05); [Chapter 0 log-domain protection](06_frontier_and_verification.md#ch00-verification)).
- **Repeated-trial MDL benchmark (E04-06)**: Running [`mdl_repeated_trials.py`](../../ch04/examples/mdl_repeated_trials.py) (4-mic half-wavelength ULA, $\pm 30^\circ$, $200$ independent complex Gaussian trials per setting, fixed seed) selects $2$ in $200/200$ trials at $100$ snapshots and $163/200$ at $16$ snapshots; coherent dual sources select $1$ in $199/200$ trials (reflecting signal rank $1$); and colored source-free noise $\operatorname{diag}(9,4,1,1)$ falsely reports $2$ in $200/200$ trials.
- **Forward-backward spatial smoothing**: In [doatools `preprocessing.py::spatial_smooth(R, l, fb)`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/preprocessing.py) ([Shan, Wax & Kailath, 1985](https://doi.org/10.1109/TASSP.1985.1164649)), `l` is the **number of subarrays** (output dimension `M - l + 1`), not subarray length. Float inputs match hand math, while integer covariance inputs fail on in-place float division.
- **PRA `CSSM`, `WAVES`, and `TOPS` indexing bugs**: Executing `pyroomacoustics` 0.10.0 wideband subspace methods ([Wang & Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667); [Di Claudio & Parisi, 2001](https://doi.org/10.1109/78.950774); [Yoon, Kaplan & McClellan, 2006](https://doi.org/10.1109/TSP.2006.872581)) exposed bin-index mismatches in all three:

    - `cssm.py` (lines 108, 156) and `waves.py` (lines 104, 148) drop invalid `freq_bins` without filtering `C_hat[j]`. Dropping the first bin of `[10, 20, 30]` yields $\operatorname{diag}(13, 2, 2)$ instead of $\operatorname{diag}(25, 2, 2)$ in CSSM, and $[3/\sqrt{5}, 8/\sqrt{10}]$ instead of $[8/\sqrt{10}, 15/\sqrt{17}]$ in WAVES. Non-unitary focusing also colors white noise into $\sigma^2 \mathbf T\mathbf T^H$ ([E04-17](../../../../chapters_en/04_doa-estimation.md#e04-17), [E04-18](../../../../chapters_en/04_doa-estimation.md#e04-18)).
    - `tops.py` (lines 117, 136) forms true FFT bin differences yet indexes `Phi[k]` by list position `k`. On a 3-mic non-collinear array with bins `[10, 20, 30]`, reference bin `20`, and true source at $30^\circ$, full `TOPS` peaks at **$49^\circ$**, whereas an independent cross-frequency projection yields residual $<10^{-12}$ at $30^\circ$.

<a id="dp-rtf-espsr"></a>

### 4.5 Direct-Path Screening and Industrial Capon Interfaces: DPD, DP-RTF, and ESP-SR

`[Static Source Audit]` Under reverberation, single-bin coherence or rank-1 covariance cannot rule out coherent reflections ([E04-20](../../../../chapters_en/04_doa-estimation.md#e04-20)). Direct-Path Dominance testing (DPD: [Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846); [Rafaely & Alhaiany, 2018](https://arxiv.org/html/2310.03688v1)) and Direct-Path Relative Transfer Function estimation (DP-RTF: [Li et al., 2016](https://doi.org/10.1109/TASLP.2016.2598319)) differ in observables and assumptions:

| Route | Target Quantity | Additional Modeling Conditions | Actual Scope in This Book |
|---|---|---|---|
| Smoothed singular-value-ratio DPD | Local spatial statistics in SH domain | Spherical encoding, radial compensation, common coordinates, sufficient local samples | Primary papers & author notes; full DPD not implemented |
| Sound-field directivity DPD | Scanned SH sound field | SH order, field model, directivity metric, threshold | 2018 author alternative avoiding frequency smoothing and EVD |
| DP-RTF | First CTF coefficient ratio across two mics | Convolutive transfer function across frames, early-tap assumption, PSD differencing, stationary noise | E04-21 verifies synthetic-frame CTF cross-relation and conditioning |
| Plain single-bin coherence / rank | Total microphone field | Single-frequency second-order statistics | E04-20 proves single-bin rank-1 cannot guarantee direct path |

Auditing [Audio-WestlakeU/DP_RTF_SSL](https://github.com/Audio-WestlakeU/DP_RTF_SSL/tree/b83e6e672f8248a11feb326d44aef6a333cbc709) (no license, static audit only): `stft.m` uses a $256$-sample ($16\ \mathrm{ms}$) Hamming window with $64$-sample ($4\ \mathrm{ms}$) hop at $16\ \mathrm{kHz}$; `DP_RTF.m` spans $D=30$ frames $= 120\ \mathrm{ms}$ (a comment misprints `120 s`); default $T_{60}=400\ \mathrm{ms}$ sets $Q=20$ (cap $50$) and requires at least $2Q-1=39$ valid speech PSD frames per bin, silently zeroing bins that fall short—never mistake a zero output for $0^\circ$.

For embedded industrial deployment, [ESP-SR DOA](https://github.com/espressif/esp-sr/tree/76581015af7075681814627a5bb03d2f3f328f8a) (v2.5.5, [official docs](https://docs.espressif.com/projects/esp-sr/en/latest/esp32/direction_of_arrival/README.html)) publishes Apache-2.0 headers while linking the proprietary static core `libesp_audio_processor.a` under Espressif's root license. Two contract boundaries stand out:

- **Layout, frequency grid, and coordinates**: Targets ESP32-P4/S31 (2–8 mics) with $128$-sample ($8\ \mathrm{ms}$ at $16\ \mathrm{kHz}$) **planar** per-channel buffers (not interleaved WAV). Default $256$-point FFT spacing is $62.5\ \mathrm{Hz}$, whereas configured scan frequencies step $1500\text{–}4500\ \mathrm{Hz}$ by $100\ \mathrm{Hz}$ (internal mapping resides in the closed binary). Azimuth runs $0\text{–}350^\circ$ counter-clockwise from $+x$ (step $10^\circ$), converting to textbook broadside angle via $\theta = 90^\circ - \varphi$.
- **VAD freeze and accuracy test scope**: When `VAD = 0`, covariance updates freeze and the API returns the **previous angle** (`-1` on error). Downstream Chapter 9 trackers must gate on validity flags so stale held values are not double-counted as fresh observations. In `test_doa_accuracy.cpp`, `VAD=1` is forced over $12 \times 64$ blocks ($648$ scored after $10$ warm-up blocks), yet the only assertion checks that none of the $768$ calls return `-1`—exact-match counts are printed without assertions.

### 4.6 Sparse Reconstruction and Bayesian Localization: FRIDA, Group Sparsity, SBL, and RobustSBL

`[Verified Run]` Sparse and gridless estimators depend tightly on dimension, noise assumptions, and stopping criteria:

- **FRIDA** (`[Static Source Audit]`): `pyroomacoustics` [`doa/frida.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/frida.py) ([Pan et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952744)) targets 2D planar arrays with uncorrelated far-field sources and raises an error on `dim==3`; `visibility` and `raw` branches consume different statistics, and `__init__` defaults `n_rot=1` while the docstring states `10`.
- **Group sparsity, L1-SVD, and atomic norm** (`[Static Source Audit]`): [doatools `estimation/sparse.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/sparse.py) still requires source count `k` at peak picking, and regularization parameter `l` changes meaning across its three formulations; [`l1_svd(Y, k)`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/preprocessing.py) returns only $M\times k$ compressed snapshots. Atomic norm ([Tang et al., 2013](https://people.eecs.berkeley.edu/~brecht/papers/12.Tang.EtAl.ctscs.pdf); [Yang & Xie, 2015](https://doi.org/10.1109/TSP.2015.2420541)) maps ULA phases onto $\sin\theta$ and remains bounded by minimum separation conditions.
- **Multi-snapshot, multi-frequency SBL run**: Author Python core [gerstoft/SBL `sbl.py`](https://github.com/gerstoft/SBL/blob/d4bba35e9b60907d3024473ba5a41046450baae0/SBL_MF_Python/sbl.py) (GPL-3.0, [Gerstoft et al., 2016](https://doi.org/10.1109/LSP.2016.2598550)) takes dictionary `M × G × F` and snapshots `M × L × F` (swapping our last two axes), with noise denominator `M - Nsource` requiring known source count and spatially white noise.

Running [`reproduce_sbl_reference.py`](../../ch04/examples/reproduce_sbl_reference.py) on a 4-mic half-wavelength ULA ($1\ \mathrm{kHz}$, $-80^\circ\text{–}80^\circ$ at $1^\circ$ step, $200$ snapshots, $1000$-iteration cap; [SBL report](../../ch04/reports/sbl_reference.json)):

| Test Condition | True Angles (°) | SBL Peaks (°) | Updates | Termination Reason |
|---|---|---|---|---|
| On-grid, 20 dB white noise | $-30,\ 30$ | $-30,\ 30$ | $309$ | Converged below threshold |
| Off-grid ($+0.5^\circ$ shift) | $-29.5,\ 30.5$ | $-30,\ 31$ | $168$ | Converged; retains $0.5^\circ$ grid quantization |
| $-10\ \mathrm{dB}$ low-SNR white noise | $-30,\ 30$ | $-21,\ 31$ | $1000$ | Hit iteration cap (unconverged) |
| 20 dB spatially colored noise $[0.9^{\lvert i-j\rvert}]$ | $-30,\ 30$ | $-30,\ 30$ | $259$ | Converged below threshold |
| Misspecified `Nsource = 1` | $-30,\ 30$ | $30$ | $1000$ | Hit iteration cap (one source missed) |

- **RobustSBL** (`[Static Source Audit]`): [NoiseLabUCSD/RobustSBL `SBL_v5p12.m`](https://github.com/NoiseLabUCSD/RobustSBL/blob/d746266a1336d4467f60b6f7b7e8b4695a01d26d/_common/SBL_v5p12.m) (MIT, [Mecklenbräuker et al., 2024](https://doi.org/10.1016/j.sigpro.2024.109461)) adds Gauss, t, Huber, and Tyler outlier-reweighted losses. Its first return argument is peak indices `Ilocs` (a stale header claims power vector), and `SingleMC_SNR_fixedDOA.m` currently runs only `isnr=6` rather than a full SNR curve.

<a id="said-semantic-imaging"></a>

### 4.7 Learning-Based Localization, SELD, and Semantic Acoustic Imaging

`[Verified Run]` / `[Static Source Audit]` Neural localization and SELD systems must be separated cleanly by input features, output geometry, and challenge edition:

| Architecture / Repository | License & Evidence Tier | Input Features & Array Scope | Output Representation & Key Caveats |
|---|---|---|---|
| GCC / PHAT-map / STFT-phase CNNs | `[Paper Index]` | [Xiao 2015](https://doi.org/10.1109/ICASSP.2015.7178484) GCC vector; [Zhao 2021](https://www.apsipa.org/proceedings/2021/pdfs/0000974.pdf) coprime PHAT map; [Chakrabarty 2019](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Chakrabarty2019.pdf) phase map | Distinct feature layouts and multi-label capacities; not interchangeable |
| [icoDOA / Cross3D](https://github.com/DavidDiazGuerra/icoDOA) | AGPL-3.0 · `[Static Source Audit]` | Icosahedral or azimuth-elevation SRP maps | `CausConv1d/2d/3d` holds no cross-call state; kernel size $1$ yields empty `:-pad` slice |
| [FN-SSL / IPDnet](https://github.com/Audio-WestlakeU/FN-SSL/tree/76fcb281be92caf068c712dfb015e354f437260f/IPDnet) | License unclear · `[Static Source Audit]` | Multichannel STFT spectra ([Wang et al., 2024](https://doi.org/10.1109/TASLP.2024.3507560)) | Predicts direct-path IPD then decodes via geometry dictionary; filename spelled `FixedAarryIPDnet.py` |
| ACCDOA / [DCASE2022 Baseline](https://github.com/sharathadavanne/seld-dcase2022) | No license · `[Static Source Audit]` | 4-ch FOA or MIC (SALSA-lite; not interchangeable) | [Multi-ACCDOA](https://arxiv.org/abs/2110.07124) + ADPIT handles same-class overlap without persistent speaker IDs; defaults to `quick_test=True` |
| [DCASE2025 Stereo SELD](https://github.com/partha2409/DCASE2025_seld_baseline) | No license · `[Static Source Audit]` | Stereo regular video audio (non-causal BiGRU) | Outputs $(x, y, \text{distance})$ + on/off-screen flag; 3rd entry is distance, not $z$ |
| [DCASE2026 Task 3](https://github.com/iranroman/DCASE2026_Task3_SAISELD_baseline) / [SAID](https://github.com/IN03X/SAID) | None / MIT+Apache (NC weights) · `[Verified Run]` | Eigenmike 4 mics (`[6,10,26,22]`, 48 kHz, 2 s clips) | Predicts $180\times 360$ instance intensity maps + 13 classes; 16 query slots $\neq$ guaranteed 16 concurrent sources |

We executed the standalone post-processing file `said/utils/compression.py` from [SAID](https://arxiv.org/html/2609.31492v1) using pure NumPy ([SAID compression report](../../ch04/reports/said_compression.json); neural weights not run):

| Synthetic Input & Constraint | Actual Upstream Result | Engineering Boundary |
|---|---|---|
| High-confidence detection `[1, 0.5, 0.09, 0]` | Retains `[1, 0.5]` plus metadata | Relative peak floor is $0.1$; detection itself is preserved |
| Low-confidence single point `(359, 0, 1)` | Adds 8 boundary support points at energy $0.12$ (wrapped azimuth) | Support points are post-processing artifacts, not extra measurements |
| Two-detection tiny JSON directory | Expands from 285 B to 353 B | Boundary support can enlarge very small payloads |
| All-zero / non-finite energies | Raises `ValueError` | Rejects invalid maps cleanly |
| Artificial 1-byte budget cap | Escalates fallback then raises `RuntimeError` with no temp leftovers | Confirms clean failure cleanup for the default 20 MB cap |

---

<a id="part-5-beamforming"></a>

## Part V · Chapter 5: Beamforming, Spherical Harmonics, and Post-Filtering

Corresponding to [Chapter 5](../../../../chapters_en/05_beamforming.md). This part unifies fixed/adaptive beamforming, SOF offline design diagnostics, `pb_bss`/`ESPnet` mask-guided beamforming audits, `openMHA` binaural tables (moved cleanly into Chapter 5), spherical harmonic beamforming, and post-filtering.

<a name="sec-5-1"></a>

### 5.1 Fixed Beamforming, Loaded MVDR, and SOF Offline Design Diagnostics

`[Verified Run]` / `[Static Source Audit]` Evaluating fixed or diagonally loaded beamformers requires reporting target response, white-noise gain (WNG), and output SINR under the *unloaded* noise covariance jointly:

- **Teaching kernels and classic baselines**: [E05-02](../../../../chapters_en/05_beamforming.md#e05-02) shows that under finite interference-to-noise ratio ($\mathrm{INR}=1, 10, 100$), two-mic MVDR nulls shift off $30^\circ$ to $44.82^\circ, 32.03^\circ, 30.21^\circ$ rather than forming an exact hard null. [`beamformer_common_input_demo.py`](../../ch05/beamformer_common_input_demo.py) benchmarks DSB, MVDR, relatively loaded MVDR, and LCMV on identical covariance under $10^\circ$ steering mismatch. [Dolph (1946)](https://doi.org/10.1109/JRPROC.1946.225956) targets equal-ripple sidelobes on symmetric uniform broadside arrays, and SciPy's [`chebwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.chebwin.html) normalizes its peak to $1$ rather than its sum to $1$. [Kumatani et al. (IEEE SPM 2012)](https://doi.org/10.1109/MSP.2012.2205285) compare a 32-mic sphere against a 64-mic line array; different geometries do not rank algorithms on equal footing.
- **SOF TDFB offline design script bugs**: [SOF](https://github.com/thesofproject/sof/tree/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb) (BSD-3-Clause) runs pre-designed FIR filter sets with TDOA direction estimation and IPC switching across [`tdfb.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb.c#L511), [`tdfb_direction.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_direction.c#L539), and [`tdfb_ipc4.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_ipc4.c#L124) (no online matrix inversion).

Static audit of its MATLAB designer `src/audio/tdfb/tune/sof_bf_design.m` ([audit script](../../ch05/examples/audit_sof_tdfb_design.py), [report](../../ch05/reports/sof_tdfb_design_current.json)) exposes three defects: first, MATLAB `sinc(x) = sin(pi*x)/(pi*x)` requires `2*f*d/c` for 3D diffuse coherence, yet line 123 passes `2*pi*f*d/c` (an extra factor of $\pi$); second, the WNG loop computes `denom = w^H w` on line 271 but divides by stale `denom2` from the final bin of the preceding DI loop on line 272; third, the optional simulation loop resets `nmi` per azimuth, discarding all prior angles. Moreover, online docs state 512 bins and Kaiser windows while the pinned script actually uses 1024-point FFT and Hann windows.

### 5.2 LCMV, Frost, GSC, Robust Beamforming, and Acoustic Rake

`[Verified Run]` Constrained and time-domain adaptive beamformers require explicit feasibility, leakage, and type checks:

- **LCMV silent least-squares fallback**: Executing `pb_bss` `get_lcmv_vector` with two identical constraint columns `[1, 1]` demanding conflicting responses `[1, 0]` triggers `stable_solve`'s least-squares fallback, silently returning finite weights `[0.25, 0.25]` with actual response `[0.5, 0.5]` (residual $1/\sqrt{2}$). Meanwhile, `get_lcmv_vector_souden` immediately raises `NotImplementedError`. Always verify $\|\mathbf C^H\vec w - \vec f\|_2$ explicitly after solving.
- **Frost vs. BTK2.0 subband GSC** (`[Static Source Audit]`): [Frost (1972)](https://doi.org/10.1109/PROC.1972.8817) projects broadband time-domain taps to suppress drift; our `gsc.py::ScalarGSCNLMS` illustrates single-reference blocking with explicit activity freezing. [BTK2.0](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/lib/pybeamformer.py) (MIT, legacy Python 2.7 / SWIG 3 / GSL) implements `SubbandGSCLMSBeamformer` and `SubbandGSCRLSBeamformer` using sound speed `343740.0` (millimeter coordinates!), outputting the fixed branch for the first $128$ frames while updating weights internally and decaying step size every $4096$ frames—distinct from time-domain Frost.
- **Robust SOCP and covariance reconstruction** (`[Paper Index]`): [Vorobyov et al. (2003)](https://users.aalto.fi/~vorobys1/RobBeamformer.pdf) bound worst-case magnitude response via SOCP without directly controlling broadband phase (infeasible if the uncertainty ball includes zero); [Gu & Leshem (2012)](https://doi.org/10.1109/TSP.2012.2194289) integrate interference spectra over non-target angular sectors using an accurate manifold.
- **PRA `Acoustic Rake` runtime slice crash**: `pyroomacoustics` 0.10.0 `beamforming.py` implements [Dokmanić et al. (2015)](https://arxiv.org/abs/1407.5514) (note that the separate original repository `TimeDomainAcousticRakeReceiver` uses CC BY-NC-SA 4.0, distinct from PRA's MIT license). `rake_perceptual_filters` defaults to `d_relax=0.035` s (docstring says 30 ms) and mutates caller-supplied `R_n` in place when interferers are present. Calling unmodified `rake_distortionless_filters` ([audit script](../../ch05/examples/audit_beamformer_reference.py), [report](../../ch05/reports/beamformer_reference_current.json)) crashes with `TypeError` on line 1375 because line 1373 uses float division `/2` to compute slice index `L`.

<a id="beamformer-upstream-audit"></a>
<a id="per-channel-mask-evidence"></a>

### 5.3 Mask-Guided Statistical Beamforming: GEV, BAN, PAN, RTF, and SDW-MWF

`[Verified Run]` Executing [audit_upstream_beamformers.py](../../ch05/examples/audit_upstream_beamformers.py) (in an isolated SciPy environment; [current report](../../ch05/reports/upstream_beamformers_current.json)) across **13 unmodified functions and 33 deterministic cases** from [pb_bss `beamformer.py`](https://github.com/fgnt/pb_bss/blob/10acc347fc9ea21e3d312806a0bd751d0d0af183/pb_bss/extraction/beamformer.py) and `solve.py`, compared against [ESPnet `beamformer.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/beamformer.py) (`[Static Source Audit]`), reveals six essential engineering contracts:

1. **GEV and BAN scale mismatch**: GEV eigenvectors have arbitrary complex scaling; [Warsitz & Haeb-Umbach (2007)](https://groups.uni-paderborn.de/nt/pubs/2006/WaHa06-2.pdf) BAN normalizes magnitude without restoring target phase (for $\mathbf R_n = \mathbf I, \vec w = [1, 1]^\top$, scaling by $-1$ or $\mathrm j$ leaves the sign or $\mathrm j$ phase intact). Moreover, `pb_bss` returns the scaled vector whereas `ESPnet` returns a scalar gain whose denominator includes $C^2$ ($1$ vs. $1/4$ for a 2-mic unit vector).
2. **`phase_correction` 3D batch-axis bug**: `pb_bss` lines 517–560 accumulate adjacent-bin phase along `axis=0`. On three-bin signs `(+,-,+)`, 2D `F × C` correctly produces `(+,+,+)`, whereas 3D `B × F × C` accumulates across batch and outputs `(+,+,-)`—inverting the last bin with identical weight norm. To anchor absolute target phase, [Pfeifenberger et al. (Interspeech 2017)](https://www.isca-archive.org/interspeech_2017/pfeifenberger17_interspeech.pdf) Phase-Aware Normalization (PAN) multiplies exact GEV weights $\vec w \propto \mathbf R_n^{-1}\vec a$ by $C_{\mathrm{PAN}} = (\vec w^H \mathbf R_n \vec a)/(\vec w^H \mathbf R_n \vec w)$ (note its 250 ms centered window incurs half-window lookahead).
3. **Mask covariance dtype and floor pitfalls**: Running `get_power_spectral_density_matrix` shows integer masks crash on in-place float division, boolean masks raise `AttributeError` in NumPy 2 (`np.asfarray` removed), negative masks `[2, -1]` are silently accepted yielding invalid indefinite $\operatorname{diag}(2, -1)$, and tiny masks well below the $10^{-10}$ denominator floor are severely damped below the true normalized mean.
4. **Souden conjugation check and MERL column-0 bug**: For [E05-11](../../../../chapters_en/05_beamforming.md#e05-11) ($\vec b = [2, 1+\mathrm j]^\top, \mathbf R_s = 3\vec b\vec b^H, \mathbf R_n = \operatorname{diag}(2, 1)$), `get_mvdr_vector_souden` returns `[0.5, 0.5+0.5j]` for ref 0 ($\vec w^H\vec b = 2$) and `[0.25-0.25j, 0.5]` for ref 1 ($\vec w^H\vec b = 1+\mathrm j$, verifying conjugation), and auto-ref picks channel 1 on $\operatorname{diag}(1, 4)$. In contrast, `get_mvdr_vector_merl` sums candidate output powers into a single scalar before `argmax`, **always selecting column 0**—returning `(0.2, 0)` instead of optimal `(0, 0.8)` on $\operatorname{diag}(1, 4)$.
5. **MWF, SDW-MWF, and rank-1 simplification**: General SDW-MWF solves $(\mathbf R_s + \mu \mathbf R_n)\vec w = \mathbf R_s \vec e_{\mathrm{ref}}$ (in `ESPnet` `get_mwf_vector`, the parameter named `psd_n` actually expects the **mixture observation** covariance). `pb_bss` `get_wmwf_vector` implements the rank-1 trace shortcut $\boldsymbol\Phi / (\mu + \operatorname{tr}\boldsymbol\Phi)$, returning `[0.5, 0]` vs. exact `[2/3, 0]` on full-rank $\mathbf R_s = \operatorname{diag}(2, 1), \mathbf R_n = \mathbf I, \mu = 1$ (agreeing only on rank-1 $\operatorname{diag}(2, 0)$).
6. **`stable_solve` right-hand shape**: Expects a 2D column matrix RHS; passing a 1D NumPy vector raises `IndexError`.

Representative 2024–2026 extensions to mask-guided beamforming (`[Paper Index]` / `[Static Source Audit]`):

| Recent Direction & Source | Pain Point Addressed | Key Constraints & Assumptions |
|---|---|---|
| [ASA Attention SCM Aggregation (Interspeech 2024)](https://www.isca-archive.org/interspeech_2024/tammen24_interspeech.pdf) | Moving-speaker lag in recursive averaging + variable channel count via TAC | Full-utterance attention is non-causal; trains with oracle masks and evaluates with predicted masks |
| [iDeepPE (IEEE SPL 2025)](https://doi.org/10.1109/LSP.2025.3599455) | Feeds beamformer speech probability & PSDs into joint LSA postfilter | Uses non-causal BMC-MCRA; no explicit code license, index only |
| [Jointly Learned WNG-Constrained MVDR (Interspeech 2026)](https://doi.org/10.21437/Interspeech.2026-2212) | Differentiable per-bin WNG floor replacing fixed loading | Complex masks estimate noise image prior to outer product; still assumes known far-field geometry |
| [Per-Channel Square-Root-Mask Online SCM (2026 Preprint)](https://arxiv.org/html/2607.26623v1) | Pre-scales each channel by $\sqrt{m_{c,t}}$ over last $P$ frames (see E05-12) | Remains PSD but breaks original RTF and rank-1 structure; includes frame analysis delay |

### 5.4 Binaural Beamforming and `openMHA` Engineering Configuration

`[Static Source Audit]` Binaural beamformers must suppress noise while preserving interaural time, level, and coherence cues. [E05-18–E05-20](../../../../chapters_en/05_beamforming.md#e05-18) reuse our MVDR/LCMV kernels to inspect target image preservation, interferer complex ratio retention ([Hadad et al., 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)), and residual background coherence (perceptual trade-offs in [Gößling et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7225838/)).

An industrial reference configuration is [openMHA v4.18.1](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/examples/06-binaural-beamformer/beamformer.cfg) (AGPL-3.0). Its binaural beamformer accepts four channels `[front-left, front-right, rear-left, rear-right]` at $16\ \mathrm{kHz}$ with $160$-sample blocks, $320$-sample analysis window, and $512$-point FFT ($257$ one-sided bins).

Weight routing and filtering split across two plugins: [`acSteer.cpp`](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/mha/plugins/acSteer/acSteer.cpp) dispatches left/right weights from a precomputed table covering $2$ ears $\times 73$ azimuths ($-180^\circ\text{–}+180^\circ$ in $5^\circ$ steps) $\times 4$ channels $\times 257$ bins ($150088$ complex coefficients), and [`steerbf.cpp`](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/mha/plugins/steerbf/steerbf.cpp) applies conjugated weights per ear without online matrix inversion. Hearing-aid speech enhancement benchmarks can be tracked via [CHiME-9 ECHI](https://www.chimechallenge.org/challenges/chime9/task2/index) (`[External Dataset]`).

### 5.5 Spherical Harmonic Beamforming and Spatial Power Maps

`[Static Source Audit]` Spherical-array libraries (corresponding to §5.8) frequently differ in three conventions: whether modal strengths already include $4\pi \mathrm j^n$, which spherical Hankel kind matches the time-harmonic sign, and colatitude versus elevation.

- **`sound-field-analysis` (`sfa`, MIT)**: [`process.py::spatFT`](https://appliedacousticschalmers.github.io/sound_field_analysis-py/reference.html) and `gen.py::radial_filter` provide SH encoding and arctangent soft-limited radial compensation (default $40\ \mathrm{dB}$). Note that `array_extrapolation(..., normalize=True)` includes `4*pi*i**n` whereas `bn_open_omni` returns bare spherical Bessel functions; `bn_rigid_omni` uses 2nd-kind spherical Hankel functions; and `sph_harm` takes colatitude. The pinned commit still references `np.NAN/PINF/NINF` and `scipy.special.sph_harm`, removed in NumPy 2 / SciPy 1.18.
- **Politis `Spherical-Array-Processing` (BSD-3-Clause, MATLAB)**: [`arraySHTfiltersTheory_softLim.m`](https://github.com/polarch/Spherical-Array-Processing) and measured regularized LS depend on [`getSH.m`](https://github.com/polarch/Spherical-Harmonic-Transform/blob/30ec1454ab654a0432eafd168da7bee72ecca3fc/getSH.m) (radians `[azi, inclination]`) and [`sphModalCoeffs.m`](https://github.com/polarch/Array-Response-Simulator/blob/1ebfb28296736c52691c63e1aa336a7bd0d6216b/sphModalCoeffs.m) (note its `directional` header comment swaps omnidirectional `1` and dipole `0`). `beamWeightsDolphChebyshev2Spherical` expects a **linear** sidelobe ratio (not dB); `sphMVDR`/`sphLCMV` consume $(N+1)^2$ modal covariances and must propagate radial-filter noise coloration $\mathbf B^{-1}\mathbf R_n\mathbf B^{-H}$ explicitly.
- **SAF C/C++ implementation**: Read [`saf_sh.h`](https://github.com/leomccormack/Spatial_Audio_Framework) through `array2sh.c` (encoding), `beamformer.c`, and `powermap.c` (directional power maps). `beamformer.c` converts FuMa/SN3D into internal ACN/N3D, renders fixed cardioid, hypercardioid, or max-$\vec r_E$ virtual mics with linear cross-fading on steering changes, and requires exact `BEAMFORMER_FRAME_SIZE` blocks (not adaptive MVDR). Dedicated FOA/Ambisonics and wearable libraries (`spharpy`, `sofar`, `spaudiopy`) are detailed in [Chapter 14 Source Contracts](06_frontier_and_verification.md#ch14-wearable).

<a id="mcra-postfilter"></a>

### 5.6 Single- and Multi-Channel Post-Filtering and Noise Estimation

`[Static Source Audit]` / `[Paper Index]` Corresponding to [Chapter 5 §5.7](../../../../chapters_en/05_beamforming.md#sec-5-7) and [Chapter 10](../../../../chapters_en/10_engineering-practice.md). Always audit **noise PSD tracking** separately from **spectral gain application**:

- **BTK multichannel Zelinski / McCowan postfilters**: In [`postfilter.h/.cc`](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/postfilter/postfilter.h) ([McCowan & Bourlard, IEEE TSAP 2003](https://doi.org/10.1109/TSA.2003.818212)), `ZelinskiPostFilter` offers cross-spectral real-part (`REAL`) and complex-average magnitude (`ABS`) branches, while `McCowanPostFilter` corrects for diffuse noise coherence (default cap $0.99$). Model mismatch can yield negative cross-spectral target PSD estimates; when auto- and cross-spectra are both zero, `0/0` produces `NaN` that plain `[1e-4, 1]` comparisons fail to clamp, requiring an explicit zero-denominator guard.
- **MCRA, IMCRA, and OM-LSA**: [MCRA (Cohen & Berdugo, 2002)](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf) estimates speech presence probability from the ratio of smoothed power to local minima to gate noise updates; [IMCRA (Cohen, 2003)](https://israelcohen.com/wp-content/uploads/2018/05/SAP_Sep2003.pdf) uses two-stage smoothing and bias compensation to curb speech leakage. [OM-LSA](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) combines the speech-present LSA gain $G_{H_1}$ and floor $G_{\min}$ **geometrically** via $G = G_{H_1}^p G_{\min}^{1-p}$ (e.g., $G_{H_1}=0.8, G_{\min}=0.1, p=0.5$ gives $\sqrt{0.08}\approx 0.283$, not arithmetic $0.45$). Note that [Habets & Cohen (2006)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) extend $G_{\min}$ to nonstationary interference and non-causal a priori SNR—keep it distinct from standard OM-LSA.
- **WebRTC industrial noise suppressor**: [WebRTC `modules/audio_processing/ns/`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/ns/) tracks quantiles (`QuantileNoiseEstimator`) coupled with `NoiseEstimator` and `SpeechProbabilityEstimator`. It provides a production-grade state machine rather than a formula-for-formula MCRA/OM-LSA clone.

**Minimal verification steps**: synthesize a noise floor stepping from $1$ to $4$ with overlaid persistent narrowband speech, measuring tracking convergence delay, speech-leakage bias, transient recovery time, and all-zero divide-by-zero safety.

---

<a id="part-6-tracking"></a>
<a id="tracking-upstream-audit"></a>
<a id="tracking-contract-audit"></a>
<a id="tracking-model-lifecycle-sphere"></a>

## Part VI · Chapter 9: Source Tracking, Data Association, and Evaluation

Corresponding to [Chapter 9](../../../../chapters_en/09_source-tracking.md). This part audits single-target filters, random finite sets and multi-target association, ODAS and SAF lifecycles, and LOCATA evaluation scripts. Chapter 9 runtime audits run via `codes/chapters/ch09/examples/audit_tracking_upstream_interfaces.py` and `audit_upstream_tracking_contracts.py` (in an isolated SciPy environment), logged in the [interface report](../../ch09/reports/tracking_upstream_interfaces_current.json) and [contract report](../../ch09/reports/upstream_tracking_contracts_current.json).

### 6.1 Single-Target Filtering and FilterPy Runtime Diagnostics

`[Verified Run]` Our horizontal azimuth measures clockwise from $+y$ toward $+x$ via `atan2(x - x0, y - y0)` (so $(1, 2)$ maps to $26.565^\circ$), requiring explicit conversion when calling `atan2(y, x)` libraries. Time contracts must distinguish state validity time, publish time, and beamformer consumption time ([E09-08](../../../../chapters_en/09_source-tracking.md#sec-9-6), [E09-15](../../../../chapters_en/09_source-tracking.md#e09-15)), and correlated measurements must never be double-counted as independent updates ([E09-17](../../../../chapters_en/09_source-tracking.md#e09-17)).

Executing pinned [FilterPy](https://github.com/rlabbe/filterpy/blob/3b51149ebcff0401ff1e10bf08ffca7b6bbc4a33/filterpy/kalman/IMM.py) (MIT) in an isolated environment isolated four high-impact traps:

1. **Two process-noise helpers carry different units**: `Q_discrete_white_noise(dim=2, dt=0.5, var=2)` treats its parameter as piecewise-constant acceleration variance, yielding $\begin{bmatrix}0.03125 & 0.125 \\ 0.125 & 0.5\end{bmatrix}$, whereas `Q_continuous_white_noise(dim=2, dt=0.5, spectral_density=2)` integrates continuous white acceleration spectral density to yield $\begin{bmatrix}1/12 & 0.25 \\ 0.25 & 1\end{bmatrix}$ ([E09-04](../../../../chapters_en/09_source-tracking.md#e09-04)). Fixed-gain `GHKFilter` updates acceleration with `2*k/dt**2`; align $\gamma$ definitions carefully.
2. **`ExtendedKalmanFilter.predict_update()` $\neq$ `predict(); update()`**: `predict_update()` evaluates the Jacobian at the *pre-prediction* state while evaluating $h(x)$ at the *predicted* state, and lacks a custom angular `residual` hook. On mean $1$, variance $1$, transition $2$, $h(x)=x^2, z=4$: `predict(); update()` yields exact gain $16/65 \approx 0.2462$ and posterior variance $4/65 \approx 0.0615$, whereas `predict_update()` produces erroneous gain $0.4706$ and variance $0.2353$ (masked by zero innovation if you inspect only the mean!). Worse, passing `z=None` raises `TypeError` *after* mutating internal gain and innovation variance—failing non-atomically. Use step-by-step `update(residual=...)` for wrapped angles ($179^\circ$ vs. $-179^\circ$).
3. **`IMMEstimator` stale fusion weights and `update(None)` drift**: [Blom & Bar-Shalom (1988)](https://doi.org/10.1109/9.1299) fuse overall moments using propagated mode priors $\bar{\vec c} = \vec\mu \mathbf M$. On two zero-process-noise scalar filters (means $0, 10$; mode probabilities $0.75, 0.25$), upstream `predict()` fuses with stale `mu`, distorting invariant overall mean $2.5$ / variance $20.5$ to $2.3354$ / $19.6007$. Calling `update(None)` zeroes sub-filter innovations while reusing the previous innovation variance to compute likelihoods, drifting mode weights from $(0.8495, 0.1505)$ to $(0.9040, 0.0960)$ with zero new data. See [`imm_teaching.py`](../../ch09/core/imm_teaching.py) and [E09-18](../../../../chapters_en/09_source-tracking.md#e09-18) for properly normalized $1/\sqrt{2\pi S_j}$ densities and pure-Markov dropout propagation.
4. **UKF weights and spherical vMF updates**: [MerweScaledSigmaPoints](https://doi.org/10.1109/JPROC.2003.823141) allows negative `Wm`/`Wc` weights (not probabilities), regenerates sigma points after `predict()` adds `Q`, and reproduces exact mean $1$ and variance $2$ under $x^2$ for standard normal input. For 3D spherical tracking ([Traa & Smaragdis, 2014](https://www.mit.edu/~paris/pubs/traa-mlsp2014.pdf); [`spherical_tracking.py`](../../ch09/core/spherical_tracking.py), E09-20), a right-handed $+90^\circ$ rotation about $+z$ maps textbook $+30^\circ$ to $-60^\circ$; vMF natural parameters add directly (prior $\kappa=3$ along $+y$ plus observation $\kappa=4$ along $+x$ gives posterior $\kappa=5$ along $[0.8, 0.6, 0]^\top$), while poles have undefined azimuth and surface integrals carry $\cos\phi_{\mathrm{el}}$.

### 6.2 Particle Filtering, Data Association, and Random Finite Sets: SIR, JPDA, GM-PHD, MHT, and Vo Archive

`[Verified Run]` / `[Static Source Audit]` Multi-target pipelines must verify state filtering, observation association, and cardinality management independently:

- **SIR particle filter and log-domain safety**: Without resampling, prior weights must multiply into new likelihoods ([E09-07](../../../../chapters_en/09_source-tracking.md#sec-9-6)), and log-sum-exp normalization is required to separate floating-point display underflow from zero probability ([E09-12](../../../../chapters_en/09_source-tracking.md#e09-12)). Single circular means fall between peaks of symmetric bimodal posteriors. Auxiliary particle filters (APF, Pitt & Shephard 1999) shape proposal weights rather than automatically rejecting clutter.
- **GNN crossing swap and `Stone Soup` JPDA**: [`tracking_crossing_dropout_demo.py`](../../ch09/tracking_crossing_dropout_demo.py) constructs two tracks crossing at $40^\circ$ where both 1-to-1 assignments have identical squared residual $2\ \mathrm{deg}^2$ and zero set OSPA, yet hard assignment swaps both identities (raising error to $1.68^\circ$ vs. $0.32^\circ$ with oracle labels). In [Stone Soup](https://github.com/dstl/Stone-Soup/blob/8d1edeb07ef8505ed065cbef435cfb5e517d9bdc/docs/tutorials/08_JPDATutorial.py) (MIT; theory in [Fortmann et al., 1983](https://doi.org/10.1109/JOE.1983.1145560)), `PDAHypothesiser` defaults to $p_d=0.85, p_g=0.95$ with missed-detection baseline $1 - p_d p_g$ and requires clutter density per radian/degree. Running extracted `JPDA.isvalid` across all 16 two-track/three-measurement combinations rejects the 3 duplicate-observation events and keeps all 13 valid events (actual gating resides in the hypothesiser rather than the enumerator comment).
- **`Stone Soup` GM-PHD reducer weight redistribution and clipping**: In [Vo & Ma (2006)](https://www.ee.cuhk.edu.hk/~wkma/publications/gmphd_2col.pdf), total PHD weight represents expected cardinality (which may exceed $1$). Running pinned `GaussianMixtureReducer` uncovers non-obvious mass rules:

| Reduction Call & Input Weights | Actual Output Weights | Engineering Consequence |
|---|---|---|
| Prune at $0.2$: `[0.1, 0.4, 0.5]` | `[0.45, 0.55]` | **Redistributes** pruned weight $0.1$ equally across survivors |
| Prune at $0.2$: `[0.1, 0.1]` | Empty list `[]` | Returns empty when all components fall below threshold |
| Truncate to 1: `[0.4, 0.6]` | `[1.0]` | Redistributes dropped mass onto retained component |
| Merge `[0.8, 0.7]` (means $0, 1$) | `[1.0]` (mean $7/15$, var $1.2489$) | Moment-matches by raw weights then **hard-clips total mass to $1$** (losing $0.5$ expected targets) |

- **MHT and Ba-Tuong Vo RFS archive (CPHD / LMB / GLMB)**: Stone Soup includes an OR-Tools sliding-window multi-frame assignment MHT demo ([`mht_example.py`](https://github.com/dstl/Stone-Soup/blob/8d1edeb07ef8505ed065cbef435cfb5e517d9bdc/docs/examples/dataassociation/mht_example.py), default window 3, fixed target count). For CPHD and labeled LMB/GLMB, inspect [Ba-Tuong Vo's MATLAB toolbox](https://ba-tuong.vo-au.com/codes.html) (academic/research only; digest in [ARCHIVE_SOURCES.lock.json](../ARCHIVE_SOURCES.lock.json)), whose `_common/gaus_prune.m` drops low-weight mass outright and `_common/gaus_cap.m` rescales proportionally—differing from Stone Soup's equal redistribution.

### 6.3 Production Trackers, Lifecycle Clocks, and LOCATA Static Audit

`[Verified Run]` / `[Static Source Audit]` When trackers enter continuous audio pipelines, clock advancement, low-ESS collapse, and evaluation script conventions dominate real-world behavior:

- **ODAS `kalman2kalman` sphere projection run**: [ODAS (Frontiers 2022)](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2022.854444/full) `respeaker.cfg` configures $16\ \mathrm{kHz}$, $128$-sample hop ($8\ \mathrm{ms}$), and `sst.mode="kalman"`, with retirement count `N_inactive[nTracks-1]` scaling by active track count ($(150, 200, 250, 250)$ frames $= 1.2\text{–}2.0\ \mathrm{s}$, not a fixed $2\ \mathrm{s}$). Compiling unmodified `kalman2kalman.c` confirms that `Q` places `sigmaQ^2` strictly on the three velocity diagonals (no `dt` continuous integral) and projects predicted mean onto the unit sphere and tangent velocity plane **without transforming covariance**: for input `[1,0,0,1,0,0]`, `I6`, `dt=0.5`, `sigmaQ=0.2`, mean normalizes to `[1,0,0,0,0,0]` while `Pxx=1.25, Pxv=0.5, Pvv=1.04` remain linear.
- **SAF `tracker3d_step` dropout and low-ESS run**: [SAF `saf_tracker`](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf) (GPL-2.0-or-later) implements RBMCDA. Compiling the intact `tracker3d_step` body reveals two hidden contracts: first, empty observation frames (`nObs=0`) **skip prediction**, only incrementing `incrementTime` and returning stale state until the next non-empty detection triggers accumulated catch-up predictions (two empty frames followed by one detection fires 3 predictions); second, when `Neff < Np/4`, stochastic `resampstr` is commented out and all particles **clone the single highest-weight particle** (weights `[0.1,0.1,0.1,0.7]` clone label 404 across all 4 particles), and outputs report the MAP particle rather than mixture moments. Weight-smoothing cap is `0.99` in code vs. `0.999` in header comments.
- **Integer lifecycle clocks and OSPA / GOSPA**: [`lifecycle.py`](../../ch09/core/lifecycle.py) and [E09-19](../../../../chapters_en/09_source-tracking.md#e09-19) use a $1/32000\ \mathrm{s}$ integer clock to separate data-availability age from state age (3 consecutive confirmations, $200\ \mathrm{ms}$ expiry, no ID reuse). For set metrics, [GOSPA (Rahmathullah et al., 2017)](https://arxiv.org/pdf/1601.05585v7) at $\alpha=2$ decomposes cleanly into localization, missed, and false terms: for truth $\{32^\circ\}$, estimate $\{30^\circ, 70^\circ\}$, cutoff $10^\circ$, order $1$, GOSPA $= 2 + 5 = 7^\circ$ vs. OSPA $= 6^\circ$. Stone Soup's `GOSPAMetric` defaults to Euclidean distance (supply wrapped angular distance), leaves component costs unrooted, and sets `switching_penalty=0`. Recent neural candidates [Neural-SRP (IEEE OJSP 2024)](https://doi.org/10.1109/OJSP.2023.3340057) (no code license) and sliding-window PIT [sPIT (EUSIPCO 2023)](https://eurasip.org/Proceedings/Eusipco/Eusipco2023/pdfs/0000251.pdf) remain `[Paper Index]`.
- **LOCATA official toolkit static audit**: Plain-text per-file licensed selections of the [LOCATA](https://arxiv.org/pdf/1909.01008) I/O and evaluation toolkits were audited without running MATLAB or challenge recordings:

| Pinned Original Source | Actual Selection | File Licenses and Boundaries |
|---|---|---|
| [sap_locata_io](https://github.com/cevers/sap_locata_io/tree/632468f49b13ca5a9f2f51c064d91183c06622fa) | 15 `.m` files covering main entry, MUSIC, STFT, CSV, truth, and coordinate helpers | Per-file headers declare ODC-BY 1.0; does not generalize to full-repo code or audio datasets |
| [sap_locata_eval](https://github.com/cevers/sap_locata_eval/tree/2787cdabf21bc96453c0d4f3c66db9c9c9f40434) | 16 text files: 14 author `.m` files plus `utils/munkres/` source & license | Author headers declare ODC-BY 1.0; two `munkres` files carry BSD-2-Clause terms separately |

Line-by-line static reading flags six code discrepancies to account for when bridging LOCATA:

| Source Entry Point | Pinned Statement and Required Contract Check |
|---|---|
| [`mycart2sph.m` (L56–59)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/mycart2sph.m#L56-L59) | `el = acos(z/r)` is **polar colatitude** from $+z$; `az = atan2(y, x) - pi/2` increases from $+y$ toward $-x$ (opposite our azimuth) |
| [`MUSIC.m` (L103–119)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/MUSIC.m#L103-L119) / [`stft.m` (L92–104)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/stft.m#L92-L104) | Window $0.03 f_s$ with fixed $1024$ FFT: at $48\ \mathrm{kHz}$ ($1440 > 1024$), `fft(y, 1024, 1)` truncates the window while timestamps add `NFFT/2` |
| [`MUSIC.m` (L130–136, L226–249)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/MUSIC.m#L130-L136) | Block timestamp averages first/last frames and offline interpolation can look ahead; `main.m` times only the MUSIC call, not end-to-end latency |
| [`measures.m` (L152–194)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L152-L194) | Association loops over `all_src_idx` rather than active sources only, and writes polar cache `error_el_ss` into azimuth cost |
| [`measures.m` (L198–203)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L198-L203) | Flattens the OSPA distance matrix via `(:)` before calling external Hungarian assignment |
| [`measures.m` (L284–307)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L284-L307) | Timeliness uses `find(this_miss, 1, 'first')` with global truth indices, returning $0$ instead of $2$ for leading misses `[1, 1, 0]` |

### 6.4 Cross-Chapter Deterministic Checks, Acceptance Matrix, and Pinned Upstream Defect Index

`[Verified Run]` Four pure-NumPy cross-chapter deterministic checks run via `.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises`, turning common library traps into reproducible benchmarks:

| Exercise ID & Chapter | Verified Model Conditions | Independent Benchmark Result | Required Integration Invariant |
|---|---|---|---|
| [E02-08](../../../../chapters_en/02_basics-signal-model.md#e02-08) | Real unscaled FFT, unwindowed, no detrending | DC, Nyquist, interior bins, odd lengths, zero-padding match time-domain mean square | Weight even/odd endpoints properly; preserve original length under zero-padding |
| [E04-11](../../../../chapters_en/04_doa-estimation.md#e04-11) | Known colored noise covariance, 3-mic half-wavelength array | Unwhitened / covariance-only / fully whitened MUSIC peaks at $29.1^\circ, -4.8^\circ, 0.0^\circ$ | Whiten both covariance and steering dictionary; row layouts use `dictionary @ whitener.T` without extra conjugation |
| [E05-04](../../../../chapters_en/05_beamforming.md#e05-04) | 2-ch distortionless constraint, linear WNG $\ge 1.6$ | Minimum absolute loading $\varepsilon = 9$, relative loading $\alpha_{\mathrm{dl}} = 9/11$ | Track loading units; score output noise with the unloaded covariance |
| [E16-05](../../../../chapters_en/16_appendix-symbols-math.md#e16-05) | Singular $\mathbf R = \operatorname{diag}(0, 1)$, $\vec a = [1, 1]^\top$ | Pseudoinverse gives feasible but suboptimal $[0, 1]^\top$; exact limit is $[1, 0]^\top$ | Check steering projection onto $\ker(\mathbf R)$ instead of substituting pseudoinverse blindly |

When building an independent validation bench, vary one factor at a time while logging random seeds, pinned versions, and explicit failure counts:

| Validation Suite | Suggested Fixed Input | Single Swept Factor | Mandatory Logged Outputs |
|---|---|---|---|
| Dual-source subspace | 8-mic ULA, fixed sound speed, exact population covariance | Uncorrelated vs. coherent, $16/256$ snapshots, source count off by 1 | DOA error, eigenvalue spectrum, peak count, failure flags |
| Wideband bin indexing | Non-contiguous bins `[10, 20, 30]`, fixed FFT length | Permute bins, move reference bin, drop first bin | Bin-to-covariance pairing consistency, cross-bin peak |
| Beamformer mismatch | Fixed target/interferer/noise covariances, frozen ground truth | Phase error, diagonal loading, steering angle offset | True target response, WNG, unloaded noise power, SINR |
| Spherical encoding | Known plane wave on fixed spherical grid | Order $N$, low frequency, radial cap, held-out directions | SH reconstruction error, WNG, rotational equivariance |
| Association & birth | Crossing tracks + reflection peak + silence gap | Gate size, clutter density, birth intensity, pruning threshold | Cardinality, ID switches, OSPA/GOSPA, dropped PHD mass |

The table below consolidates the five key pinned upstream defects verified in this guide for quick lookup during patching or library selection (all upstream files remain unmodified; implementation bugs do not invalidate the original papers):

| Defect ID | Pinned Location & Symptom | Runtime / Static Verdict |
|---|---|---|
| `SP-CSSM-01` | `pyroomacoustics/doa/cssm.py:108, 156` drops invalid `freq_bins` without filtering `C_hat[j]` | `[Verified Run]` Helper returns $\operatorname{diag}(13,2,2)$ vs. true $\operatorname{diag}(25,2,2)$ |
| `SP-WAVES-01` | `pyroomacoustics/doa/waves.py:104, 148` drops bins without filtering `C_hat[j]` | `[Verified Run]` First row returns $[3/\sqrt{5}, 8/\sqrt{10}]$, misaligned with kept bins |
| `SP-TOPS-01` | `pyroomacoustics/doa/tops.py:117, 136` indexes `Phi[k]` by list index `k` instead of FFT bin difference | `[Verified Run]` Full TOPS peaks at $49^\circ$ for a true $30^\circ$ source |
| `SP-FRIDA-01` | `pyroomacoustics/doa/frida.py` docstring states `n_rot=10` while `__init__` defaults to `1` | `[Static Source Audit]` Always pass and log `n_rot` explicitly |
| `SP-ESPRIT-01` | `doatools/estimation/esprit.py:120–125` scales overlapping subarray views in-place | `[Verified Run]` Default weights add $\approx 1.5^\circ$ bias; set `row_weights='none'` or copy views |

## Inclusion Boundaries

This manual covers core implementations for Chapters 1–5 and Chapter 9 without claiming to exhaust every variant in the field. Unlisted atomic-norm SDP solvers, full worst-case robust beamformers, and recent neural localizers require per-paper verification of official code, checkpoint licenses, and dataset terms prior to adoption.

<a id="imaging-contract-audit"></a>
<a id="spatial-wearable-arrays"></a>

> **Extended-Topic Relocation Guide**: **Chapter 12 Acoustic Imaging** (`Acoular` 21-item contract audit and Chardon's `damas.py`) and **Chapter 14 Spatial Sound Fields & Wearable Arrays** (`spharpy`, `sofar`, `spaudiopy`, `sc-wind-noise-generator`, `gtcrn`) have been expanded and moved into their dedicated manual:
>
> - Acoustic imaging primary methods & `Acoular` / `damas.py` audits $\to$ [Frontier Topics Manual · Part II (Chapter 12 Acoustic Imaging)](06_frontier_and_verification.md#ch12-imaging)
> - Spherical harmonics, SOFA, and wearable streaming cache contracts $\to$ [Frontier Topics Manual · Part IV (Chapter 14 Spatial & Wearable Arrays)](06_frontier_and_verification.md#ch14-wearable)
> - Deep enhancement, WPE dereverberation, and speech separation $\to$ [AEC, WPE, and Separation Manual](02_aec_wpe_separation.md)
