# Echo Cancellation, Dereverberation, and Speech Separation: Algorithms, Industrial Implementations, and Source Code Research

🌐 [简体中文](../research/02_aec_wpe_separation.md) ｜ **English**

Following the textbook chapter sequence, this manual catalogs core open-source implementations, interface contracts, executed audits, and static boundaries for **Chapter 6 Acoustic Echo Cancellation (AEC), Chapter 7 Blind Dereverberation (WPE), and Chapter 8 Speech Separation (BSS, GSS, and Neural Separation)**. Chapter 15 Conditional Target Speaker Extraction (TSE) and multichannel diarization are curated in the [Numerical Verification & Frontier Topics Manual](06_frontier_and_verification.md#ch15-tse), with a concise forwarding pointer retained here.

> **Scope and Reproducibility Note**: Entries marked `[Verified Run]` report local pure-NumPy baselines or isolated upstream method runs; entries marked `[Static Source Audit]` verify pinned source code and AST contracts without importing deep-learning frameworks; entries marked `[Paper Index]` track academic methods without license-verified source code. Always check tensor axis conventions explicitly: repository defaults use `(channels, freq_bins, frames)`, teaching WPE and mask-based SCM kernels use `(freq_bins, channels, frames)`, ESPnet `DNN_WPE` uses `(batch, frames, channels, freq_bins)`, and `pyroomacoustics` BSS uses `(frames, freq_bins, channels)`. Canonical commit hashes, verification dates, and license terms are locked in [SOURCES.lock.json](../SOURCES.lock.json), [SOURCE_STATUS.json](../SOURCE_STATUS.json), and [THIRD_PARTY_EN.md](../THIRD_PARTY_EN.md).

| Task | Required Inputs | Mandatory Persistent State or Conditions | Minimal Acceptance Targets |
|---|---|---|---|
| AEC | Synchronized microphone and playback reference | Reference buffer, filter taps, bulk delay, adaptive step-size control | Far-end single-talk cancellation, double-talk near-end protection, path change |
| WPE | Phase-preserving single- or multi-channel STFT | Delayed history, prediction taps, time-varying power and weighted statistics | Late-tail decay, early-target preservation, startup and silence |
| Blind Separation (BSS) | Multichannel mixture and declared source count | Demixing matrices or source SCMs, projection-back scale, cross-bin permutation | Separation gain, scale recovery, local optima, rank-deficient inputs |
| Guided Separation (GSS) | Multichannel recording and speaker activity diarization | Activity masks, spatial clustering posteriors, SCMs, reference mic | Diarization error sensitivity, context trimming, cross-bin consistency |
| Neural Separation & TSE | Mixture audio, plus conditioning clue when required | Model weights, normalization, temporal caches, output slots | Out-of-domain mixtures, zero-silence division, target over-suppression, causality |
| Continuous Separation (CSS) | Long recording and overlapped chunk schedule | Overlapped window, cross-chunk permutation and polarity/gain stitching, stream count | Speaker turns, prolonged silence, duplicate slot leakage, long-run memory |

---

<a id="aec"></a>

## 1. Acoustic Echo Cancellation (Chapter 6 · AEC Sources and Contracts)

Corresponding to [Chapter 6](../../../../chapters_en/06_aec.md). AEC exploits a known playback reference to estimate and subtract acoustic echo; engineering acceptance must strictly separate **linear cancellation residuals** from **Residual Echo Suppression (RES/NLP) final outputs** so that aggressive post-filtering is not mistaken for linear convergence.

### 1.1 Time-Domain NLMS, PBFDAF, and Multi-Tap Frequency-Domain Adaptation (§6.1–§6.2)

`[Verified Run]` Teaching derivations and runnable code for time-domain NLMS and leaky NLMS appear in [§6.1.2](../../../../chapters_en/06_aec.md#sec-6-1-2) and `nlms()` inside [`aec.py`](../../ch06/core/aec.py). Trace implementations in dataflow order: `reference delay vector -> echo estimate -> a priori error -> energy normalization denominator -> freeze gate -> weight update`.

Executed [Exercise E06-11](../../../../chapters_en/06_aec.md#e06-11) separates *statistical expectation bias* from *finite-sample online drift*: on a four-sample sequence where reference and near-end signals are strictly orthogonal, the batch least-squares truth is $0.8$, yet four online NLMS updates initialized at $0.8$ drift to $0.89375$; setting the near-end signal to $0.25\times$ the reference shifts the batch solution itself to $1.05$. A single finite-sample trajectory endpoint cannot be diagnosed as asymptotic estimator bias.

Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF/MDF) is covered in [§6.2.1](../../../../chapters_en/06_aec.md#sec-6-2-1) and [§6.2.2](../../../../chapters_en/06_aec.md#sec-6-2-2) (Eqs. (6-4)–(6-5)). Before comparing papers or libraries, confirm which tap domain "frequency-domain multi-tap NLMS" actually denotes:

1. **Sample-wise time-domain NLMS**: $L$ taps represent sample-level delays.
2. **Partitioned overlap-save PBFDAF**: each DFT bin holds $P$ past reference blocks jointly representing an exact $L$-tap linear FIR. Component-wise equivalence to Eq. (6-5) holds only when block size, valid-region error slicing, power normalization, step size, time-domain gradient projection, and freeze scheduling all match; historical sources include [Páez Borrallo & García Otero (1992)](https://doi.org/10.1016/0165-1684%2892%2990077-A) and [Soo & Pang (1990)](https://doi.org/10.1109/29.103078).
3. **Windowed STFT per-bin cross-frame filtering**: even under perfect-reconstruction analysis and synthesis windows, sample-level FIR paths induce cross-band aliasing terms, derived originally in [Avargel & Cohen (2007, §II Eqs. (7)–(11))](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf).

Denoting the $2N$-point DFT matrix by $\mathbf F$ and the valid second-half selection matrix by $\mathbf S$, the exact overlap-save error spectrum is $\vec E = \mathbf F\mathbf S^\top(\vec d - \mathbf S\mathbf F^{-1}\vec Q)$ rather than unwindowed $\vec D - \vec Q$. [Shynk (1992, §IV Fig. 5 & Eq. (30))](https://course.ece.cmu.edu/~ece792/handouts/Shynk92.pdf) clearly separates *valid-half output slicing* from *time-domain gradient projection*.

Unconstrained gradient updating remains a legitimate variant, whereas omitting valid-half output slicing breaks linear convolution immediately. Eq. (6-5) preconditions each bin by scalar total power $\sum_p |X_p|^2 + \delta$ and then re-couples bins via projection, so it is neither exact time-domain NLMS nor full $P\times P$ block RLS ([Schneider & Kellermann 2016, §§3–4](https://doi.org/10.1186/s13634-015-0302-2)).

Teaching kernel [`aec_partitioned.py`](../../ch06/core/aec_partitioned.py) and the two-block hand-check [`aec_partitioned_demo.py`](../../ch06/aec_partitioned_demo.py) verify the $N=P=2$ boundary: block 1's unconstrained partition-0 candidate carries an illegal third time tap of $1/3$ that projection zeros out, while partition 1 keeps its valid first tap of $1/3$.

Training separately on broadband white noise versus a pure tone and then freezing weights on a shared broadband holdout proves that driving narrowband training residual near zero does not identify the broadband path. Worked Example 6-2's `224 / 736` ops/sample count covers core transforms and complex multiplies, excluding at least `+32` ops/sample for $|X|^2$ recomputation and Python diagnostic IFFTs.

### 1.2 Advanced Linear Routes: Subband, IPNLMS, APA, RLS, and FDKF/PBFDKF (§6.6)

`[Verified Run]` Corresponding to reordered [§6.6](../../../../chapters_en/06_aec.md#sec-6-6), this subsection organizes the pure-NumPy kernels and pinned upstream entry points for five classic advanced linear routes.

- **Subband AEC and IPNLMS**: corresponding to [§6.6.1](../../../../chapters_en/06_aec.md#sec-6-6-1), [§6.6.2](../../../../chapters_en/06_aec.md#sec-6-6-2), and the Layer 2 deep-dive [Advanced AEC Filters](../../../../deep-dives_en/aec-advanced-filters.md) (Eqs. (A-3)–(A-6)). [`aec_ipnlms.py`](../../ch06/core/aec_ipnlms.py) aligns step-for-step with NLMS at $\kappa=-1$ when NLMS regularization equals $L\delta$, whereas zero initialization with $\kappa=1$ yields zero proportionate shares as a reproducible stall boundary. [`aec_subband.py`](../../ch06/core/aec_subband.py) and [`aec_crossband_demo.py`](../../ch06/aec_crossband_demo.py) test exact two-band Haar cross-band matrices, diagonal in-band NLMS, and full four-path cross-band NLMS; reference contrasts include critical-sampling cross-terms in [Gilloire & Vetterli (1992)](https://doi.org/10.1109/78.149989), full-band NSAF in [Lee & Gan (2004)](https://doi.org/10.1109/LSP.2004.833445), and `pyroomacoustics` [`adaptive/subband_lms.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/adaptive/subband_lms.py). Figure 32 and its four analytical subband WAVs, together with seven short-path linear-AEC WAVs, are documented in [Exercises & Audio §9.1](05_exercises_and_audio.md#sec-9-1).

<a id="apa-original-audit"></a>

- **Affine Projection Algorithm (APA)**: corresponding to [§6.6.3](../../../../chapters_en/06_aec.md#sec-6-6-3) and [Advanced AEC Filters](../../../../deep-dives_en/aec-advanced-filters.md) (Eqs. (A-7)–(A-8)). [Ozeki & Umeda (1984)](https://doi.org/10.1002/ecja.4400670503) form a $P\times P$ Gram system from the $P$ most recent causal regressor vectors to accelerate convergence on colored speech. `pyroomacoustics` v0.10.0 includes no APA; pinned Apache-2.0 [`pyaec` `apa.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/time_domain_adaptive_filters/apa.py) hard-codes $0.01\mathbf I$ regularization and zeroes buffers on every call. Loaded in full without patching by [`audit_upstream_apa.py`](../../ch06/examples/audit_upstream_apa.py) ([current report](../../ch06/reports/upstream_apa_current.json)):

| Deterministic Input (Step Size $\mu=1$) | Actual Upstream `apa()` Prior Residual | Verified Interface Boundary |
|---|---|---|
| 6-sample zero ref, `d = [1..6]`, $N=P=2$ | $[1, 2, 3, 4]$ | Loop bound `len - N` silently truncates final 2 samples |
| $x=[1,2,3,4,5], d=2x$, $N=P=1$ | $[2, 4/101, 6/(101\times 401), 8/(101\times 401\times 901)]$ | Scalar NLMS limit with hard-coded $0.01$ loading |
| $x=[1,1,0,0,0], d=[1,3,2,0,0]$, $N=P=2$ | $[1, 203/101, 40502/1040401]$ | Two past observations share prior weights; final 2 samples truncated |
| 5-sample complex $x=\mathrm{j}, d=1$, $N=P=1$ | $[1, 1, 1, 1]$ + `ComplexWarning` | Real `np.zeros` buffers silently drop imaginary parts |

- **Time-Domain RLS**: corresponding to [§6.6.4](../../../../chapters_en/06_aec.md#sec-6-6-4) and [Advanced AEC Filters](../../../../deep-dives_en/aec-advanced-filters.md) (Eq. (A-9)). Finite initialization $\mathbf P_{-1}=\delta^{-1}\mathbf I$ must pair with the explicit regularization term $\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2$ to match batch weighted least squares on early samples; teaching code lives in [`aec_rls.py`](../../ch06/core/aec_rls.py), [`aec_rls_demo.py`](../../ch06/aec_rls_demo.py), and [`aec_rls_kalman_comparison.py`](../../ch06/aec_rls_kalman_comparison.py). While the Woodbury recursion costs $O(L^2)$ per sample, our teaching kernel runs an extra $O(L^3)$ Cholesky positive-definiteness check per accepted sample so its Python runtime never represents optimized C RLS. Structured fast-RLS families such as [Cioffi & Kailath (1984)](https://doi.org/10.1109/TASSP.1984.1164334) and [Slock & Maouche (1994)](https://doi.org/10.1016/0165-1684%2894%2990018-3) carry separate stability conditions; note [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html) documents square-root and QR variants whereas MathWorks' [AEC tutorial](https://www.mathworks.com/help/audio/ug/acoustic-echo-cancellation-aec.html) actually uses FDAF.

- **Kalman Filtering and FDKF/PBFDKF**: corresponding to [§6.6.5](../../../../chapters_en/06_aec.md#sec-6-6-5) and [Advanced AEC Filters](../../../../deep-dives_en/aec-advanced-filters.md) (Eqs. (A-10)–(A-14)). State-space AEC decouples path drift covariance $\mathbf Q$ from near-end/noise observation variance $\Psi$, coinciding algebraically with forgetting RLS only under $\mathbf A=\mathbf I, \Psi=1, \mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$. Single-bin complex demo [`aec_kalman_scalar_demo.py`](../../ch06/aec_kalman_scalar_demo.py) verifies $K=3/7$, posterior $22/35$, and variance $3/35$; raising $\Psi$ from $0.4$ to $4$ drops $K$ to $3/16$, and $X=\mathrm{j}$ gives $K=-\mathrm{j}/2$. Two-tap real Joseph-form demo [`aec_kalman_matrix_demo.py`](../../ch06/aec_kalman_matrix_demo.py) verifies $\vec K=[1/6,2/3]^\top$ and off-diagonal posterior $-2/3$ for $\mathbf P^-=\operatorname{diag}(1,4), \vec x=[1,1]^\top, \Psi=1$, whereas forcing diagonal $\mathbf P$ distorts step-2 innovation variance from $9/2$ to $19/6$.

Frequency-domain state-space approximation originates in [Enzner & Vary (2006, §§2–4)](https://doi.org/10.1016/j.sigpro.2005.09.013) ([author note](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html)), extended to partitioned blocks and multi-reference block-diagonal covariances (`VD-PBFDKF` vs. `SD-PBFDKF`) in [Kuech, Mabande & Enzner (ICASSP 2014)](https://doi.org/10.1109/ICASSP.2014.6853806) and [Zhu et al. (Interspeech 2021)](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf).

Among system-level references, [Wang et al. (AEC Challenge 2021)](https://arxiv.org/pdf/2102.08551) report a proprietary C++ cascade (`GCC-PHAT -> 5-tap wRLS -> Deep-FSMN`, `0.61 ms/frame` including `0.42 ms` post-filter and 1-frame lookahead), and [DSP Concepts `SbKalmanAEC4RefV1`](https://documentation.dspconcepts.com/awe-designer/8.D.2.7/sbkalmanaec4refv1) documents a commercial WOLA subband Kalman module (residual suppression on by default); neither publishes redistributable core source. Readable pinned sources are summarized below:

| Pinned Upstream Entry & License | Implemented Scope | Verified Gaps and Boundaries |
|---|---|---|
| [`pyroomacoustics` `adaptive/rls.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/adaptive/rls.py) (MIT) | General real `RLS` and `BlockRLS` | `BlockRLS` updates once per block end; no bulk-delay search, DTD, or RES |
| [`pyaec` `rls.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/time_domain_adaptive_filters/rls.py) (Apache-2.0) | Time-domain RLS/Kalman plus FDKF/PFDKF teaching scripts | `rls()`/`kalman()` drop final $N$ samples; `fdkf()`/`PFDKF()` crash on removed `np.complex` |
| [`MetaAF` `optimizer_rls.py`](https://github.com/adobe-research/MetaAF/blob/56c4665bdc51c2e0595a7c0cd9b1266408adceff/metaaf/optimizer_rls.py) (UIUC/NCSA + `zoo/` Adobe non-commercial research) | JAX per-bin complex matrix RLS and `zoo/aec/` baselines | JAX/Haiku not executed; `zoo/` and checkpoints restricted to non-commercial research |
| [`echocatzh/PFDKF` `pfdkf.py`](https://github.com/echocatzh/PFDKF/blob/7c8c86b5691966c330015d8e0960db0733b4844f/pfdkf.py) (MIT) | Independent third-party partitioned frequency-domain Kalman demo | Defaults to `res=True` post-filtering; second return stays non-zero at zero weights (see §5.1) |
| [`Subband_Kalman_AEC`](https://github.com/changxuding/Subband_Kalman_AEC/tree/f0c4f7030769d94dea2da3c814837448f171d422) (MIT) | MATLAB subband Kalman, square-root, and information forms | Omits audio and `.mat` assets; requires MATLAB; optional post-filter included |
| [`nay0648/bssaec2020`](https://github.com/nay0648/bssaec2020/tree/a3f52249ee61f19e2369823f65c6c31392dcf042/SimulatedExperiment) (no explicit license, `index_only`) | MATLAB Aux-ICA / weighted RLS simulation scripts | Calls direct per-sample matrix inversion rather than $O(L^2)$ Woodbury or C++ code |

### 1.3 Industrial Engine Contracts: WebRTC AEC3, SpeexDSP AUMDF, SOF, and XMOS (§6.4, §6.7–§6.8)

`[Static Source Audit]` `[Verified Run]` Double-talk protection and industrial closed loops correspond to [§6.4.1](../../../../chapters_en/06_aec.md#sec-6-4-1), [§6.7.2](../../../../chapters_en/06_aec.md#sec-6-7-2), and [§6.8.2](../../../../chapters_en/06_aec.md#sec-6-8-2).

**Double-talk detection and historical echo tails.** In our `16` kHz, `160`-sample four-state synthetic benchmark ([`double_talk.py`](../../ch06/core/double_talk.py), [`aec_dtd_demo.py`](../../ch06/aec_dtd_demo.py)), freeze gating reduces double-talk true-echo residual RMS from `0.1492` to `0.0812`; yet on a far-end-only abrupt path jump from $[0.6, 0.25]$ to $[0.1, 0.75]$, all `20/20` frames are misclassified as double-talk and stall adaptation.

Moreover, zero current-frame playback energy does not silence historical reverberant tails. Pinned WebRTC [`residual_echo_estimator.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/residual_echo_estimator.cc#307) and [`reverb_model.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/reverb_model.cc) recursively decay past render power with positive decay factors, confirming that single-frame render silence cannot declare near-end single-talk.

**WebRTC AEC3 dataflow and APM boundaries.** Read [`modules/audio_processing/aec3/`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/) along the signal path: from `echo_canceller3.cc` through `block_processor.cc`, `render_delay_buffer.cc`, and `render_delay_controller.cc` into `echo_path_delay_estimator.cc` (downsampled matched filter).

Processing then flows through `subtractor.cc` (dual `refined`/`coarse` filters sharing that aligned delay), `residual_echo_estimator.cc`, `suppression_gain.cc`, and `comfort_noise_generator.cc`.

Applications enter via [`api/audio/audio_processing.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/audio_processing.h#509) on `10` ms frames (`ProcessReverseStream()` $\to$ `set_stream_delay_ms()` $\to$ `ProcessStream()`). Four pinned contracts are essential:

1. **Sample-rate and internal-block layering**: interleaved `int16` accepts only `8, 16, 32, 48` kHz with matched capture/render rates and layouts, whereas deinterleaved `float` allows wider rates (e.g., `44.1` kHz). [`echo_canceller3_config.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/echo_canceller3_config.h) defaults both `refined` and `coarse` filters to `13` subband blocks of `64` samples (`832` samples $\approx 52$ ms at `16` kHz), a distinct layer from [`audio_processing_impl.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/audio_processing_impl.cc)'s `[0, 500]` ms clamp on `set_stream_delay_ms()`.
2. **Playout-volume notifications do not rescale reference samples**: `CreatePlayoutVolumeChange()` sets a capture-side `gain_change` boolean, yet [`refined_filter_update_gain.cc` line 52](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/refined_filter_update_gain.cc#52) leaves the handler as an empty `TODO` alongside ERLE resets in [`aec_state.cc` line 157](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/aec_state.cc#157), without rescaling reference waveforms.
3. **Public linear tap export**: setting `export_linear_aec_output = true` enables `GetLinearAecOutput()` to export the `16` kHz, `10` ms linear residual (`num_proc_channels()` channels), which must be archived and sample-aligned separately from `ProcessStream()`.
4. **Buffer faults and clock drift**: [`block_processor.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/block_processor.cc) bypasses capture before the first render arrives and resets delay state on underrun/overrun; `HasClockdrift()` only reports status and does not perform automatic PCM resampling (ASRC).

**SpeexDSP AUMDF interface contracts.** Pinned [`libspeexdsp/mdf.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c) implements Alternately Updated MDF (AUMDF): for $M>1$ partitions, each block projects the first partition plus one rotating partition ($2/M$ projection transforms, while remaining partitions still take gradient updates) with continuous leakage step-size control rather than binary DTD ([Valin 2007](https://people.xiph.org/~jm/papers/valin_taslp2006.pdf)). Initialization defaults `sampling_rate` to `8000` Hz, so `16` kHz streams require explicit `SPEEX_ECHO_SET_SAMPLING_RATE` and readback verification; requesting `4096` taps on `160`-sample frames rounds up to `26` partitions (`4160` taps); built-in DC notch and pre-/de-emphasis mean all-zero reference is never an identity bypass.

Asynchronous helpers [`speex_echo_playback/capture()`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c#L687-733) copy only mono `frame_size` scalars per call, so multichannel pipelines must queue interleaved frames externally and call synchronous `speex_echo_cancellation()`. In `speex_echo_state_init_mc()`, keep `nb_mic` and `nb_speakers` in strict order; correlated stereo playback exhibits the path non-identifiability of [§6.7.2](../../../../chapters_en/06_aec.md#sec-6-7-2) and [Exercise E06-13](../../../../chapters_en/06_aec.md#e06-13). Residual suppression requires binding `echo_state` into [`preprocess.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/preprocess.c) via `SPEEX_PREPROCESS_SET_ECHO_STATE` ([Manual §6.2](https://www.speex.org/docs/manual/speex-manual/node7.html)); also note [`xiph/rnnoise`](https://github.com/xiph/rnnoise) is single-input NS without a playback reference.

**SOF and XMOS embedded boundaries.** SOF `src/audio/google/` (BSD-3-Clause, detailed in the [Industrial Deployment Manual](03_industrial_deployment.md)) is a wrapper layer (`Kconfig` defaults: `48` kHz, `200` KB arena, `44` ms nominal delay); `google_rtc_audio_processing_mock.c` merely sums mic and reference to verify buffer plumbing, while production builds link an external library. XMOS [`lib_voice`](https://github.com/xmos/lib_voice/tree/c9f1a9bf95cd88c7950adf4bf631c217f900ad25) (XMOS proprietary license, `aec_defines.h`) defines `240`-sample frame advance, `512`-point windows (`257` real bins), and `10` main / `5` shadow partitions (not executed on XCORE hardware).

| Implementation | Input Format and Persistent State | Delay, Double-Talk, and Residual Contract |
|---|---|---|
| Textbook `NLMSState` | Equal-length 1D float arrays; retains delay line and taps; external `freeze` | Zero internal delay search, DTD, RES, or SRC; oracle-freeze arithmetic baseline |
| WebRTC AEC3 (via APM) | `10` ms render/capture frames; persistent APM, render FIFO, dual filters | Caller reports stream delay, internal matched-filter lag; optional `16` kHz linear tap export |
| SpeexDSP AUMDF | `spx_int16_t` capture/playback frames (header recommends `10–20` ms frame, `100–500` ms tail) | Sync API adds no extra playback FIFO, async helpers mono-only; continuous step control; RES needs preprocessor bind |

| Observed Symptom | First Telemetry to Inspect | Diagnostic Experiment and Layer to Fix First |
|---|---|---|
| Heavy echo from $t=0$ | Render-before-capture order, `set_stream_delay_ms` warning/readback, linear tap | Inject known broadband reference shifts; fix tap point, timestamps, or tail before tuning RES |
| Gradual drift over minutes | Windowed cross-correlation lag trajectory, hardware timestamps, FIFO XRUNs | Constant offset = tail coverage; linear slope = clock SRO needing ASRC; step jump = dropped frame or device switch |
| Quiet final output yet loud linear echo | Sample-aligned `GetLinearAecOutput()` vs. `ProcessStream()`, clipped near-end fricatives | Aggressive RES is hiding linear mismatch; debug reference linearity, delay, and freeze gating first |

### 1.4 Same-Input Comparisons, Real-Pair Experiments, and Untested Hardware Boundary (§6.9–§6.10)

`[Verified Run]` [Exercises E06-04–E06-06](../../../../chapters_en/06_aec.md#sec-6-10) ([`exercises_enhancement.py`](../cross_chapter/exercises_enhancement.py)) establish three algebraic baselines: subtracting a sign-inverted replica quadruples echo energy ($+6\ \mathrm{dB}$); stationary mic noise caps raw input/output total power ratio; and cubic loudspeaker nonlinearity on `500` Hz produces `1500` Hz unmodellable by linear FIR taps.

**Same-input synthetic ground-truth PCM comparison.** [`aec_same_input_truth.py`](../../ch06/examples/aec_same_input_truth.py) feeds a `16` kHz, `6` s noiseless stimulus (`seed=20260924`, 5-tap path $[0.70, 0, -0.25, 0, 0.12]$) with exact PCM16 near-end injection on `[3, 4)` s.

Far-end single-talk is scored on `[2, 3)` s, and double-talk injection evaluates output increment $\Delta$, projection gain $g_\Delta$, and relative error $E_\Delta$ per [§6.9.1 Eq. (6-16)](../../../../chapters_en/06_aec.md#sec-6-9-1). The table below belongs to the pinned historical binaries after aligning each tap's impulse-measured output delay (unaligned AEC3 linear $g_\Delta$ drops to `0.199`); custom builds must supply `--build-manifest` and record independent metrics:

| Output Tap | Impulse-Measured Fixed Delay (samples) | Aligned Echo-In / Total-Out Power Ratio (dB) | Injected Increment Gain $g_\Delta$ | Increment Error $E_\Delta$ |
|---|---:|---:|---:|---:|
| Textbook NLMS linear residual (oracle freeze) | 0 | 79.27 | 1.000 | $\approx 0$ |
| SpeexDSP synchronous core output | 0 | 37.12 | 0.982 | 0.027 |
| WebRTC AEC3 exported linear tap | 64 | 60.58 | 0.964 | 0.241 |
| WebRTC AEC3 final post-processed output | 128 | 30.63 | 0.193 | 0.763 |

**Offline interface measurements on real paired recordings.** Using one far-end single-talk pair and one double-talk pair from [Microsoft AEC Challenge `datasets/README.md`](https://github.com/microsoft/AEC-Challenge/blob/6c633d0a9d2a143a0e364899b91b06f127315b18/datasets/README.md) (data licenses separate from MIT code; kept in local git-ignored cache) at `16` kHz with `3` s warmup, all arms report total digital power change $10\log_{10}(\sum d[n]^2 / \sum e[n]^2)$.

Because real pairs lack clean echo and near-end ground truth, this ratio is **not clean-echo ERLE**, and mismatched output taps are never ranked head-to-head. Reproduction runners are [`aec_real_pair_experiment.py`](../../ch06/examples/aec_real_pair_experiment.py), [`aec_doubletalk_experiment.py`](../../ch06/aec_doubletalk_experiment.py), [`aec_pbfdaf_real_pair_compare.py`](../../ch06/examples/aec_pbfdaf_real_pair_compare.py), [`aec3_offline_compare.py`](../../ch06/examples/aec3_offline_compare.py), and [`aec_controlled_doubletalk.py`](../../ch06/aec_controlled_doubletalk.py):

| Implementation and Output Tap | Far-End Single-Talk `[3, 11.77)` s | Double-Talk `[3, 8)` s | Key Control Arms and Interpretation Boundary |
|---|---:|---:|---|
| SpeexDSP sync core (`160` frame, `4096` requested tail) | `+5.57` dB | `+2.234` dB | All-zero ref still changes power by `+3.95` / `+2.204` dB (DC notch + pre-/de-emphasis); `1` s-late ref drops to `-0.23` / `+2.200` dB |
| WebRTC `audioproc_f` linear tap (`rc` order) | `+7.685` dB | `+3.384` dB | Requires `--custom_call_order_file` set to `rc` to override [`wav_based_simulator.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/test/wav_based_simulator.cc) default `cr` |
| WebRTC `audioproc_f` final output (with post-processing) | `+15.731` dB | `+3.851` dB | Includes nonlinear suppression; not directly rankable against linear-only taps |
| Uncontrolled teaching PBFDAF (`26` parts, no DTD/delay) | `-6.700` dB | `-6.363` dB | Unfrozen synthetic hyperparameters diverge on real audio; `1` s-late control reaches `-18.017` dB and overflows PCM16 |

In controlled near-end injection checks ([`aec_controlled_doubletalk.py`](../../ch06/aec_controlled_doubletalk.py)), synthetic oracle-freeze NLMS gives $g_\Delta=1.000, E_\Delta=0$ while unfrozen NLMS degrades to $g_\Delta=0.936, E_\Delta=0.322$; on semi-synthetic superposition, synchronous Speex yields $g_\Delta=0.922, E_\Delta=0.140$ (matched ref) vs. $g_\Delta=0.923, E_\Delta=0.128$ (zero ref) with a `111.04`-count post-injection diff RMS on `[8, 11)` s, proving injection alters persistent filter and preprocessing state.

**Untested real-hardware boundary.** Local macOS CoreAudio device enumeration and a short built-in single-microphone capture probe confirmed neither an external loopback endpoint nor a verified acoustic echo path. Real-hardware AEC performance therefore remains untested and must not be conflated with synthetic holdout results.

### 1.5 Learned Hybrid AEC, Joint AEC/NR, and Recent Candidates (§6.3, §6.5.2)

`[Static Source Audit]` `[Paper Index]` Following the taxonomy in [Seidel et al. (*IEEE SPM* 2024)](https://doi.org/10.1109/MSP.2024.3449557) ([author v1 §III Table I](https://arxiv.org/html/2501.16367v1#S3)), organize neural AEC reading and ablations by *which stage of the adaptive loop is replaced*:

| Method and Source | Core Change Relative to Linear Baseline | Output Tap and Structural Assumptions | Source and License Status |
|---|---|---|---|
| [DTLN-aec](https://github.com/breizhn/DTLN-aec/tree/9d24e128b4f409db18227b8babb343016625921f) (ICASSP 2021) | Two-stage mask net (STFT magnitude + learned time basis), no explicit linear FIR | Final output; `16` kHz mono, `512/128` OLA, resets recurrent states per file | MIT code verified (positive-only clamp bug in §5.1); TFLite weights separate |
| [NKF-AEC](https://github.com/fjiang9/NKF-AEC/tree/8ac58fb8fb9ced48579f9aa310745c54f98d7e1f) (2022) | Complex RNN predicts multi-tap Kalman gain while retaining linear recursion | Linear subtraction residual; `16` kHz, assumes pre-aligned bulk delay | Unlicensed repo (`index_only`); distinct from ASRU 2023 `NeuralKalman` |
| [NeuralKalman](https://doi.org/10.1109/ASRU57964.2023.10389780) / [Deep Adaptive AEC](https://minjekim.com/wp-content/uploads/icassp2022_hzhang.pdf) / [DeepVQE](https://www.isca-archive.org/interspeech_2023/ristea23_interspeech.html) | Learn reference nonlinearity + state transition, feature transform + gain, or joint alignment/AEC/NR | First two output linear residuals (survey variants); DeepVQE outputs joint speech | No license-verified official releases confirmed; survey reimplementations $\neq$ author code |
| [MetaAF](https://github.com/adobe-research/MetaAF/tree/56c4665bdc51c2e0595a7c0cd9b1266408adceff) (2022) | GRU/FGRU meta-learned complex frequency-domain optimizer (`zoo/aec/`) | Linear filter trajectory; compare against matched-structure NLMS/Kalman/RLS | Core UIUC/NCSA, `zoo/` Adobe non-commercial research license; JAX unexecuted |
| [Haubner CTF-AEC](https://github.com/ThomasHaubner/e2e_dnn_ad_control_for_lin_aec/tree/7a003133d742698de7acba9510d9586d7d57a584) (TASLP 2024) | DNN outputs frequency-selective step-size and error-normalization masks for linear CTF | Linear residual; `center_stft=True` with per-batch state reset (not zero-lookahead streaming) | BSD-4-Clause source fetched without checkpoints |
| [Integrated_AEC_NR](https://github.com/Arnout-Roebben/Integrated_AEC_NR/tree/23c6b567c7863a8ee9bafd38bad0d3ff2f25e185) (TASLPRO 2025) | Compares MWF, AEC$\to$NR, and NR$\to$AEC under multi-mic/multi-speaker setups | MATLAB `process.m` computes oracle VAD directly from clean speech and clean echo | MIT code fetched (`Audio/sig.mat` licensed separately), unexecuted |

Primary-paper evidence and 2024–2026 candidates are indexed below as architectural and ablation pointers without cross-condition ranking:

| Candidate and Primary Reference | Targeted Failure and Key Modification | Scope Boundaries and Status |
|---|---|---|
| [PercepNet AEC (Valin et al. 2021)](https://arxiv.org/pdf/2102.05245) | `150` ms Speex AUMDF + `32` ERB gain/comb post-filter fed unaligned reference $f(n)$ | `2` lookahead frames (`40` ms algorithmic latency); no full open-source release |
| [DVSS (Ivry et al. 2022)](https://israelcohen.com/wp-content/uploads/2022/04/Deep_Adaptation_Control_for_Acoustic_Echo_Cancellation.pdf) | Predicts continuous NLMS step size every `8` ms (`96` ms past context) for fast reconvergence | Baseline is DTD-free constant-$\mu$ NLMS; training recipe not reproduced locally |
| Nonlinear paths ([Stenger & Rabenstein 1999](https://www.eurasip.org/Proceedings/Ext/NSIP99/Nsip99/papers/146.pdf); [Nollett & Jones 1997](https://www.iwaenc.org/proceedings/1997/nsip97/pdf/author/ns970521.pdf); [Shah et al. 2015](https://doi.org/10.1109/TASLP.2015.2425955)) | Separates memoryless clipping, symmetric 2nd-order Volterra, LNL cascades, and voltage/current sensing | [`pyaec/volterra.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/nonlinear_adaptive_filters/volterra.py) implements factored 2nd-order cascade with tail truncation; Shah 2015 indexed only |
| [Align-ULCNet (EUSIPCO 2025)](https://eusipco2025.org/wp-content/uploads/pdfs/0000406.pdf) / [LMPAN (Interspeech 2026)](https://arxiv.org/html/2607.02062v1) | Dual-encodes and soft-aligns linear residual with playback reference against delay errors | Neither has license-verified official AEC weights; LMPAN framing vs. max-lag wording needs checking |
| [E2E-AEC (ICASSP 2026)](https://arxiv.org/html/2601.16774v1) / [MSA-EchoLite (2026)](https://arxiv.org/html/2608.03650v1) | Stage-wise unidirectional GRU end-to-end model (GCC-PHAT pseudo-labels); Bark-compressed post-filter | Missing official weights/configs; low parameter count does not prove full-chain low latency |
| [Stereo Path Priors (Wang et al. Interspeech 2025)](https://www.isca-archive.org/interspeech_2025/wang25o_interspeech.pdf) / [DiffVQE (Interspeech 2026)](https://arxiv.org/pdf/2605.08189v2) | Device-calibrated speaker priors for correlated stereo reconvergence; 1-step score refinement | Former depends on fixed geometry (cf. E06-13); latter uses bidirectional GRUs and offline GCC-PHAT (non-causal) |

For standards and tooling, [ITU-T P.862 (PESQ)](https://www.itu.int/rec/T-REC-P.862/en) is officially marked superseded/deleted while [ITU-T P.863 (POLQA)](https://www.itu.int/rec/T-REC-P.863/en) remains active under commercial licensing; [`ifnspaml/EC-Evaluation-Toolbox`](https://github.com/ifnspaml/EC-Evaluation-Toolbox/tree/aec8873325ed8e4d93eadc53e5c0af84be4db4fd) lacks an explicit license file and stays `index_only`.

---

<a id="wpe"></a>

## 2. Blind Dereverberation (Chapter 7 · WPE and Multichannel Dereverberation Sources)

Corresponding to [Chapter 7](../../../../chapters_en/07_wpe-dereverberation.md). WPE uses delayed microphone STFT history to predict and subtract late reverberation while time-varying inverse-power weights protect speech onsets. With multichannel regressor dimension `channels × taps`, porting across libraries requires checking **delay indices, channel/tap flattening order, power-floor scope, and prolonged-silence divergence**.

### 2.1 Offline and Online `nara_wpe`: History Ordering, Delay Shifts, and Silence Boundaries (§7.2–§7.5)

`[Verified Run]` Offline MIMO-WPE teaching code lives in [`dereverberation.py`](../../ch07/core/dereverberation.py), benchmarked against MIT-licensed [`nara_wpe/wpe.py`](https://github.com/fgnt/nara_wpe/blob/a166779cca2088817e330481bd20af1a2c598555/nara_wpe/wpe.py). The primary paper [Yoshioka & Nakatani (2012, §§V–VI)](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Yoshioka2012.pdf) separates per-output diagonal covariance from shared spherical covariance and notes that some late impulse-response taps can rise in energy.

1. **Double-precision offline parity and non-causality**: [`compare_wpe_reference.py`](../../ch07/examples/compare_wpe_reference.py) compares `offline_wpe()` with `nara_wpe 0.0.11` `wpe_v6()` across eight `complex128` `(4, 2, 192)` setups (`2` taps, `delay=3`, `statistics_mode="valid"`, zero smoothing, zero loading): beyond the first `4` startup frames (bypassed in teaching code vs. zero-padded upstream), max absolute complex difference is `3.17e-15` and max relative $L_2$ difference is `5.76e-16`. [Exercise E07-04](../../../../chapters_en/07_wpe-dereverberation.md#e07-04) verifies batch future dependence (perturbing the final frame shifts the first valid output from `0` to `-1/9`), and [Exercise E07-06](../../../../chapters_en/07_wpe-dereverberation.md#e07-06) derives shared spherical variance as cross-channel mean squared magnitude ($[1+\mathrm{j}, 2] \to 3$, doubling channel 1 gives $9$).
2. **Power-floor scope and helper pitfalls**: default `wpe` aliases `wpe_v7`, and `_stable_solve()` falls back to `lstsq` without relative diagonal loading. `get_power_inverse()` floors power at `1e-10` times **the entire passed array's maximum**, splitting full-band `wpe_v6/v7` from per-bin `wpe_v8` on high-dynamic-range spectra: on 2-bin, 1-mic, 6-frame real input (bin 0 = $[1,2,1,4,2,1]$, bin 1 = $10^{-8}[1,3,2,1,5,2]$), `v6/v7` clamps all six bin-1 inverse powers to `6.25e8` yielding tap `13/20`, whereas `v8` yields `2940/5693`. Also note helper `get_power()` with `psd_context=1` averages across **frequency** rather than time and raises `ValueError` on `(0, 2)` (main WPE uses `get_power_inverse()` instead).
3. **Online `delay` shift and multichannel flattening order ([§7.5](../../../../chapters_en/07_wpe-dereverberation.md#sec-7-5))**: frame-recursive theory follows [Caroselli et al. (2017, §3)](https://www.isca-archive.org/interspeech_2017/caroselli17_interspeech.pdf) and [Drude et al. (ITG 2018, §4.3)](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf). In pinned `0.0.11`, feeding 1-bin, 1-mic, 1-tap `[10, 20, 30, 40]` with `delay=1` and unit tap `1` at 0-based frame `3` ($X_3=40$) reads three different lags: `build_y_tilde()` taps $X_{t-1}=30$ (residual `10`), stateless `online_wpe_step()` taps $X_{t-2}=20$ (residual `20`), and stateful `OnlineWPE.step_frame()` reads its old buffer before writing $X_t$, tapping $X_{t-3}=10$ (residual `30`). On 2-mic (`[10..60]` and `[100..600]`), 2-tap, `delay=1` at frame `5`, [`audit_upstream_wpe_contracts.py`](../../ch07/examples/audit_upstream_wpe_contracts.py) ([current report](../../ch07/reports/upstream_wpe_contracts_current.json)) verifies three distinct flattenings:

| `nara_wpe 0.0.11` Entry Point | Flattened History Vector at Frame 5 | Axis and Temporal Order |
|---|---|---|
| `build_y_tilde()` | `[50, 500, 40, 400]` | Tap-major, channels inner; newest to oldest |
| `online_wpe_step()` | `[40, 30, 400, 300]` | Channel-major, taps inner; newest to oldest |
| `OnlineWPE._get_prediction()` (2D frame) | `[20, 30, 200, 300]` | Channel-major, taps inner; **oldest to newest** |

Setting output-0 weights to `[1, 2, 3, 4]` at current observation `60` matches untouched upstream outputs exactly:

$$
\begin{aligned}
p_{\mathrm{stateless}} &= 40 + 2\times 30 + 3\times 400 + 4\times 300 = 2500 \implies e_{\mathrm{stateless}} = -2440,\\
p_{\mathrm{state}} &= 20 + 2\times 30 + 3\times 200 + 4\times 300 = 1880 \implies e_{\mathrm{state}} = -1820.
\end{aligned}
$$

4. **Streaming continuity, block-online limits, and silence overflow**: [`compare_online_wpe_reference.py`](../../ch07/examples/compare_online_wpe_reference.py) verifies `2.39e-15` parity against `OnlineWPE` with bit-identical outer chunking vs. a `2.56` jump upon mid-stream reset. [`wpe_temporal_contract.py`](../../ch07/wpe_temporal_contract.py) perturbs frame `30` by $+5+2\mathrm{j}$ and confirms exact `0` prefix diff for `OnlineWPE.step_frame` ($\sqrt{29}$ at frame `30`) vs. `0.210` backward leakage in offline `wpe_v6`. For block APIs, `OnlineWPE.step_block()` supports only `block_shift=1`; static review of [`tf_wpe.py`](https://github.com/fgnt/nara_wpe/blob/a166779cca2088817e330481bd20af1a2c598555/nara_wpe/tf_wpe.py) shows `block_wpe_step()` is non-causal inside its default `2` s block with `forgetting_factor=0.7` applying `0.3*old + 0.7*new`, and `recursive_wpe(only_use_final_filters=True)` re-filters offline. Critically, [`wpe_silence_boundary.py`](../../ch07/examples/wpe_silence_boundary.py) ([current report](../../ch07/reports/chapter07_online_wpe_silence_current.json)) proves `inv_cov /= alpha` overflows to non-finite values under prolonged silence—first at frame `1024` ($\alpha=0.5$) and frame `13838` ($\alpha=0.95$) without self-recovery—requiring silence freezing or state bounds in deployment.

### 2.2 Framework Integration: ESPnet DNN-WPE/WPD, NVIDIA NeMo, and Industrial C++ Entry Points (§7.6–§7.8)

`[Static Source Audit]` Same-named DNN-WPE layers differ sharply across frameworks in axis layout, mask exponent, and solver guards; verify each item before porting.

- **ESPnet `DNN_WPE` and `WPD`**: [Kinoshita et al. (2017, §5.1.2)](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf) use `2` s blocks, $\alpha=0.7$, `512/128` STFT, `delay=3`, and a unidirectional LSTM that still consumes `±5` frames of context (not zero lookahead). Static AST inspection of pinned [ESPnet `dnn_wpe.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/dnn_wpe.py) (mapping `(B, T, C, F)` to `(B, F, C, T)`, default bidirectional `blstmp`) uncovers three quirks: (1) constructor args `diagonal_loading`, `diag_eps`, and `use_torch_solver` are stored yet never read in `forward()`, leaving `get_filter_matrix_conj()` hard-coded to $10^{-10}\mathbf I$ plus `.inverse()`; (2) `MaskEstimator` line `82` calls out-of-place `masked_fill()` and discards the returned tensor, leaving padded mask frames unzeroed before covariance accumulation; and (3) `normalization=True` lacks a denominator `eps` floor. Joint dereverberation-beamforming WPD ([Nakatani & Kinoshita 2019](https://doi.org/10.1109/LSP.2019.2911179); Schur-complement equivalence in [Boeddeker et al. 2020](https://arxiv.org/pdf/1910.13707), verified in [E07-05](../../../../chapters_en/07_wpe-dereverberation.md#e07-05) and [E07-07](../../../../chapters_en/07_wpe-dereverberation.md#e07-07)) splits into `wpd` (`get_WPD_filter_with_rtf`) and `wpd_souden` (`get_WPD_filter_v2`) in [ESPnet `beamformer.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/beamformer.py), distinct from `beamformer_th.py`.

<a id="nemo-wpe"></a>

- **NVIDIA NeMo `WPEFilter` / `MaskBasedDereverbWPE`**: pinned Apache-2.0 `v2.4.0` files [`masking.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/modules/masking.py#L1028-L1063), [`multichannel.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/parts/submodules/multichannel.py#L754-L1034), and [`enhancement.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/models/enhancement.py#L99-L134) ingest `(B, C, F, T)` complex spectra in batch `complex128` mode without persistent state; 12 AST facts are archived in [`upstream_wpe_contracts_current.json`](../../ch07/reports/upstream_wpe_contracts_current.json):

| Contract Dimension | Pinned NeMo Behavior | Cross-Framework Porting Consequence |
|---|---|---|
| Mask-to-power formula | Iteration 1 computes $\lambda=(m\lvert X\rvert)^2$ averaged over channels ($m \in [10^{-10}, 1]$) | Squares mask ($m^2\lvert X\rvert^2$), incompatible with ESPnet linear $m\lvert X\rvert^2$ |
| Multi-iteration target | `self.filter(input=output, power=power)` re-filters the previous residual | Diverges from standard WPE (which always predicts original $X$ with updated power) |
| Startup and length masking | Left-pads zeros and zeroes weights past `input_length` before covariance sum | Differs from both NARA `"valid"` and ESPnet post-solve padding clear |
| Power and matrix loading | Inverse weight `1/(mean_power+eps)`; matrix adds `diag_reg*trace(Q)+eps` | `trace(Q)` is not divided by `channels × taps`; `diag_reg=None/0` skips loading |
| Linear solver | Direct `torch.linalg.solve` | No automatic `lstsq` fallback on singular matrices |

An exact rational check quantifies the iteration-2 divergence: on `[1, 2, 3, 4]` (`1` tap, `delay=1`, zero-padded head, unit initial power), iteration-1 residual is `[1, 4/7, 1/7, -2/7]`; using squared residual as power in iteration 2, predicting original $X$ gives tap `146/101` and output `[1, 56/101, 11/101, -34/101]`, whereas re-filtering the residual gives tap `28/103` and output `[1, 216/721, -9/721, -234/721]`.

- **Industrial C++ and multi-task entry points**: [Google Home (Li et al. 2017)](https://www.cs.cmu.edu/~chanwook/MyPapers/b_li_interspeech_2017.pdf) documents 2-mic adaptive WPE ahead of acoustic modeling (closed production code); [NTT's WPE page](https://www.rd.ntt/cs/team_project/media/signal/wpe/) offers evaluation-only MATLAB p-code (`index_only`). BTK20 C++ [`dereverberation.cc`](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/dereverberation/dereverberation.cc) uses inclusive `[lowerN, upperN]`, per-output residual power, and GSL Cholesky, buffering the entire utterance before replay (batch despite `FeatureStream` naming). GPU-GSS [`gss/core/enhancer.py`](https://github.com/desh2608/gss/blob/10fad18cae85e2e4342c77421abc70c9c5da23ed/gss/core/enhancer.py) and [`desh2608/wpe`](https://github.com/desh2608/wpe/tree/bd2857b5b8de36df4f436a93574c088bea142042) default to `15` s context, `10` taps, `delay=2`, `3` iterations, and `1024/256` STFT, where OOM frequency-chunk retries alter the global max-power floor. Joint AR-FastMNMF appears in [ICASSP 2021](https://ieeexplore.ieee.org/document/9414857) and academic-institution-only [`sekiguchi92/SoundSourceSeparation`](https://github.com/sekiguchi92/SoundSourceSeparation/tree/897fe87fea3d85a243d8a3fd36c2232bb0548ad3).

### 2.3 Precursor Routes: MINT Conditioning, Cepstral Liftering, and Late Spectral Variance (§7.1, §7.10)

`[Verified Run]` `[Paper Index]` Three classical precursors rely on distinct physical assumptions and cannot be conflated with blind WPE:

- **Known-RIR MINT**: [Miyoshi & Kaneda (1988)](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf) requires known channel FIR polynomials with no common zeros. Coprimeness guarantees algebraic existence only; near-common zeros, RIR estimation errors, or sensor noise severely degrade matrix conditioning and amplify noise. QR/SVD conditioning limits, regularized trade-offs, and quantized PCM scoring appear in [Exercises E07-15–E07-17](../../../../chapters_en/07_wpe-dereverberation.md#e07-15) and [Exercises & Audio §10.3](05_exercises_and_audio.md#sec-10-3).
- **Homomorphic cepstral liftering**: [Oppenheim, Schafer & Stockham (1968, §VI)](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf) analyze simple periodic echoes. The real power cepstrum $\operatorname{IFFT}(\log\lvert X\rvert^2) = 2\operatorname{IFFT}(\log\lvert X\rvert)$ discards phase completely ([Exercise E07-14](../../../../chapters_en/07_wpe-dereverberation.md#e07-14)), dense room RIRs do not concentrate at a single quefrency peak, and MFCC liftering is not dereverberation.
- **Late reverberant spectral variance**: [Habets, Gannot & Cohen (2009, §§II–V)](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf) depend on frequency-dependent $T_{60}(f)$ and DRR. In [Exercise E07-18](../../../../chapters_en/07_wpe-dereverberation.md#e07-18), $T_{60}=0.6\ \mathrm{s}$ and $H=8\ \mathrm{ms}$ give per-frame power factor `0.831764` (`-60` dB over `75` frames). Note that `SET_DEREVERB` in pinned SpeexDSP `preprocess.c` has its energy update commented out and is inactive.

### 2.4 Neural Dereverberation Extensions, Distributed Delay Offsets, and Recent Candidates (§7.9)

`[Static Source Audit]` `[Paper Index]` Two source-verifiable neural WPE extensions isolate distinct ablations on the *updater* and the *regressor channels*:

- **MetaAF-WPE** ([`zoo/wpe/wpe.py`](https://github.com/adobe-research/MetaAF/blob/56c4665bdc51c2e0595a7c0cd9b1266408adceff/zoo/wpe/wpe.py), [paper §VII-C Fig. 13](https://arxiv.org/pdf/2204.11942)): retains linear prediction while meta-learning GRU/FGRU updates (unconjugated `w * d_input`, root-Hann `512/256`). Figure 13 shows higher SRR can coincide with lower STOI, proving residual reduction alone cannot select models. Extracting untouched `nara_wpe_eval.py::fit_nara()` locally ([`wpe_upstream_interfaces_current.json`](../../ch07/reports/wpe_upstream_interfaces_current.json)) confirms passing 3D windows into `OnlineWPE.step_frame()` matches single-frame calls to `0` error.
- **TSO-VACE-WPE** ([Yang & Chang 2022](https://doi.org/10.1109/TASLP.2022.3205752), MIT [`dreadbird06/tso_vace_wpe`](https://github.com/dreadbird06/tso_vace_wpe/tree/10ee77dd020d58af508feb77251f9353208cb33a)): generates a virtual second channel from mono audio for batch 2-channel WPE (PSD net reads only the real mic; `1024/256` STFT, `30/15` taps); static audit of `wpe_th_utils.py`'s native-complex branch shows its per-bin `1e-10 * max` floor leaves all-zero bins unprotected.

<a id="known-arrival-control"></a>

- **Distributed arrival-delay compensation**: [Lohmann et al. (ICASSP 2023, §4)](https://arxiv.org/html/2301.07649v1) decompose inter-node TDOA into integer frames, integer samples, and fractional samples, showing that uniform prediction delay lets an early-arriving auxiliary mic copy and cancel the reference mic's direct target. [Exercise E07-19](../../../../chapters_en/07_wpe-dereverberation.md#e07-19), [Figure 70](../../../../figures_en/fig70_prediction_delays.png), [`delay_audio/MANIFEST.json`](../../ch07/delay_audio/MANIFEST.json), and [Exercises & Audio §10.4](05_exercises_and_audio.md#known-arrival-audio) verify this on 6 synthetic PCM WAVs while noting that negative relative lags can require future frames (non-causal). Two 2024 follow-ups add group-sparse mic subset selection ([arXiv:2401.08486](https://arxiv.org/pdf/2401.08486)) and scale-invariant sparsity reference selection ([arXiv:2411.03168](https://arxiv.org/pdf/2411.03168)), both `index_only`.

<a id="two-stage-dereverb"></a>
<a id="pnp-wpe-candidate"></a>
<a id="rir-encoder-candidate"></a>
<a id="usdnet-plus-candidate"></a>

The remaining four dereverberation research candidates are summarized below:

| Candidate and Primary Reference | Modification Relative to Standard WPE | Source and Reproduction Boundary |
|---|---|---|
| Two-stage tunable early targets ([Lemercier et al. 2023](https://doi.org/10.1186/s13636-023-00285-8)) | Applies loss directly on WPE output plus neural Wiener post-filter (`40` ms hearing-aid vs. `16` ms cochlear-implant early target) | [`sp-uhh/2sderev`](https://github.com/sp-uhh/2sderev) is inference-only without an explicit license; training masks startup frames |
| PnPWPE ([2023 preprint](https://arxiv.org/pdf/2312.02773)) | Combines noisy WPE with Regularization-by-Denoising (RED) priors via variable splitting | `index_only`; no license-verified official code or matched denoiser weights |
| Contrastive `rir-encoder` ([Khanagha & Gerkmann 2026](https://arxiv.org/html/2606.09557v1)) | Learns contrastive RIR embeddings to modulate restoration via FiLM (embedding $\neq$ identified RIR) | MIT [`sp-uhh/rir-encoder`](https://github.com/sp-uhh/rir-encoder/tree/8ee0ba7e083c8e38170dc13632cc9937a702d0f0) (8 encoder files only): `center=False` vs. default `center=True` mismatch, `AdaptiveAvgPool1d(1)` over padded frames, import-time side effects in `train.py` |
| USDnet++ ([Pang et al. Interspeech 2026](https://www.isca-archive.org/interspeech_2026/pang26_interspeech.pdf)) | Uses WPE/WPD outputs as weak-supervision reconstruction losses alongside FCP (optional future taps) and dual-network refinement | `index_only`; no license-verified full official code; utterance-wide filtering and dual models are non-streaming |

---

<a id="bss"></a>

## 3. Blind Source Separation and Spatial Statistical Models (Chapter 8 · BSS)

Corresponding to [Chapter 8 §8.3–§8.5](../../../../chapters_en/08_speech-separation.md#sec-8-3). Statistical BSS and guided separation share multichannel STFT geometry yet hide numerous cross-library pitfalls in **axis conventions, projection-back conjugation, in-place initialization mutation, linear-solver fallbacks, and evaluation filter scopes**.

### 3.1 FDICA, AuxIVA, OverIVA, and Projection-Back Contracts (§8.3, §8.5)

`[Verified Run]` Frequency-Domain ICA ([`ssspy/bss/fdica.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/fdica.py)) requires inter-frequency permutation alignment distinct from utterance-level PIT evaluation (teaching `pit_permutation()` enumerates $K!$ for $K\le 8$; larger $K$ uses linear assignment on additive pairwise costs).

**Executed AuxIVA parity and update branches.** AuxIVA ([Ono 2011](https://doi.org/10.1109/ASPAA.2011.6082320)) couples frequency bins through a joint broadband source prior. [`ssspy/bss/iva.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/iva.py) exposes `IP1/IP2/ISS1/ISS2/IPA`, whereas pinned `pyroomacoustics 0.10.0` `auxiva.py` implements IP linear solves only.

Executed [`reproduce_auxiva_reference.py`](../../ch08/examples/reproduce_auxiva_reference.py) runs isolated `ssspy` `AuxLaplaceIVA` on `8` kHz, `4` s modulated Gaussian sources mixed by full-rank $\mathbf M=\begin{bmatrix}1 & 0.9\\ 0.8 & 1\end{bmatrix}$ (`256/64` periodic Hann, `30` IP iterations, mic-0 projection-back), raising mean SI-SDR from `-0.02` dB to `37.25` dB (`SI-SDRi = 37.27` dB, RMS ratios `0.999, 0.999`); deterministic harmonic textbook WAVs yield only `0.14` dB, and rank-1 mixing raises `LinAlgError`.

**Three `projection_back` contracts and PRA initialization crash.** On correlated outputs `[1, 0, 1]` and `[0, 1, 1]` with reference `[1, 2, 3]` ([E08-04](../../../../chapters_en/08_speech-separation.md#e08-04), [E08-11](../../../../chapters_en/08_speech-separation.md#e08-11)), `ssspy` joint least squares and demixing-inverse row 0 both recover `[1, 2]`, whereas `pyroomacoustics` per-source scalar fitting absorbs cross-source correlation and returns `[2, 2.5]`.

On single output $[1, \mathrm j]$ and $(2+\mathrm j)\times$ reference, PRA's public helper returns conjugated `2 - j` (re-conjugated during application). Furthermore, pinned PRA `auxiva.py` expects `(frames, bins, mics)` with internal `W` shaped `(bins, sources, mics)` (swapped in its docstring), and 2-mic, 1-source `init_eig=True` crashes with `ValueError` even at `n_iter=0` when assigning `(2, 1)` into `(1, 2)`.

**OverIVA and FIVE.** For overdetermined arrays ($M > N_{\mathrm{src}}$), OverIVA ([Scheibler & Ono 2019](https://arxiv.org/html/1905.07880v2)) replaces energy-truncation PCA with an orthogonal stationary Gaussian background subspace so strong noise cannot discard weak targets. [Exercise E08-23](../../../../chapters_en/08_speech-separation.md#e08-23) builds the $\operatorname{diag}(9,4,1)$ PCA failure counterexample, and [`overiva_teaching.py`](../../ch08/core/overiva_teaching.py) verifies $J=0.8$, $\mathbf U=[0.8,-1]$, and $\det=-1.4$ for $\mathbf W=[1, 0.5]$ and $\mathbf C=\begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$.

Static review of MIT author code [`onolab-tmu/overiva`](https://github.com/onolab-tmu/overiva/tree/1cb3189112889ebfe2ccbbde0f55b1db6020fc48) highlights column-oriented `(bins, mics, targets)` filters unscaled by projection-back and unguarded `kwargs.pop('proj_back')` in `auxiva_pca.py`; note separately that [`fakufaku/piva`](https://github.com/fakufaku/piva/tree/7fa273e9aa597aba57067aef2e7b6c999dadef26) (including single-target `FIVE`) is GPL-3.0.

**Separation metric boundaries ([§8.5](../../../../chapters_en/08_speech-separation.md#sec-8-5)).** Zero-mean SI-SDR permits only a single scalar gain without time shifts and is not interchangeable with `512`-tap distortion-filter BSS Eval ([Vincent et al. 2006](https://doi.org/10.1109/TSA.2005.858005)): [`mir_eval 0.8.2`](https://github.com/mir-evaluation/mir_eval/blob/8db0b3812e2032544c1fc00d02d4256cab043f3d/mir_eval/separation.py) (v3) places filtered targets in the SDR numerator, whereas [`museval 0.4.1`](https://github.com/sigsep/sigsep-mus-eval/blob/b2a2246f343eeb3c17dd69882db3eb73b6714617/museval/metrics.py) defaults to `bsseval_sources_version=False`, placing spatial distortion `e_spat` in the denominator with whole-utterance shared filters.

For CI-SDR, pinned [`fgnt/ci_sdr` `pt/sdr.py`](https://github.com/fgnt/ci_sdr/blob/ab4f88c14f34cf4dfd9d39789154b041ec61c72e/ci_sdr/pt/sdr.py) lines `352–355` score over the full convolution support $N+L-1$ by zero-padding the estimate with $L-1$ trailing zeros; [`ci_sdr_toeplitz`](../../ch08/core/separation_metrics_streaming.py) verifies `-3.0103 dB` on full support in [Exercise E08-25](../../../../chapters_en/08_speech-separation.md#e08-25), whereas cropping to the first `4` samples yields spurious zero residual.

### 3.2 ILRMA, MNMF, FastMNMF/2, TRINICON, and mfFCA (§8.3)

`[Verified Run]` `[Static Source Audit]` Low-rank spectral and full-rank spatial models expose critical contract bugs across pinned `pyroomacoustics 0.10.0` and `ssspy`:

- **ILRMA** ([Kitamura et al. 2016](https://doi.org/10.1109/TASLP.2016.2577880), [E08-08](../../../../chapters_en/08_speech-separation.md#e08-08)): [`ssspy/bss/ilrma.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/ilrma.py) computes `T @ V` on `(sources, bins, bases) @ (sources, bases, frames)` despite swapped docstring labels. Executing `pyroomacoustics` [`bss/ilrma.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/ilrma.py) on a `(9, 3, 2)` spectrum (`2` bases, `1` iter, `proj_back=False`) exposes an axis-scaling bug: normalization scales **input mic columns `W[:, :, s]`** instead of source rows while returning pre-scaled `Y`, creating a `3.7390` max abs discrepancy between returned `Y` and `W @ X`.
- **MNMF and FastMNMF / FastMNMF2**: [Sawada et al. (2013)](https://www.kecl.ntt.co.jp/icl/signal/sawada/mypaper/IEEEtaslp2013sawada.pdf) and [`ssspy/bss/mnmf.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/mnmf.py) model full-rank SCMs where multichannel Wiener source images sum to the mixture by construction—mixture consistency alone never proves separation. FastMNMF ([Sekiguchi et al. 2019](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf), per-bin `G_NFM`) and FastMNMF2 ([TASLP 2020](https://doi.org/10.1109/TASLP.2020.3019181), shared `g_NM`) in MIT [`pyroomacoustics` `fastmnmf.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/fastmnmf.py) / [`fastmnmf2.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/fastmnmf2.py) both **mutate caller `W0` in-place** (`Q_FMM = W0`, normalizing `2I` to `I` even at `n_iter=0`), return `(mics, frames, bins, sources)` for `mic_index="all"`, and `fastmnmf2.py` lines `143–147` cache `tmp1/tmp2` from old `Y` before refreshing `lambda/Y` when `accelerate=False`. Note the authors' full `SoundSourceSeparation` repo is academic-institution-only, while [Distributed FastMNMF (2026 preprint)](https://arxiv.org/html/2605.19388v1) is a synchronous centralized block-diagonal approximation (`index_only`).
- **TRINICON time-domain block adaptation**: pinned `pyroomacoustics` [`bss/trinicon.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/trinicon.py) ([Aichner et al. 2006 Table 1](https://www.buchner-net.com/lnt2006_19.pdf), fixed 2 outputs, input `(channels, samples)`) with frozen filter `j_max=0` (`filter_length=4, block_length=8`, hop `4`, ramp `0.001*n`) returns `16` exact samples on `16`-sample input, yet **`17`-sample input returns `19` samples with valid index `16` zeroed** (`0.0` vs. exact `0.014`) because padding computes modulo along the mic axis rather than the sample axis.

<a id="mffca"></a>

- **mfFCA (Multi-Frame Full-Rank Spatial Covariance Analysis)**: [Sawada et al. (*IEEE/ACM TASLP* 2023)](https://doi.org/10.1109/TASLP.2023.3313446) ([author PDF](https://www.kecl.ntt.co.jp/icl/signal/sawada/mypaper/IEEEtaslp2023sawada.pdf)) stack shifted STFT frames into high-dimensional complex Gaussian covariances to model inter-frame reverberation jointly with full-rank spatial structure. Nine files from [`nttcslab-sp/mfFCA`](https://github.com/nttcslab-sp/mfFCA/tree/1d6b422fc56f5f9ef612fd87ae1402e1311c5c3c) are held locally under restrictive internal-evaluation `LICENCE.txt` (non-redistributable): `fca.py::mfFCA` takes `(frames, bins, mics)`, positive shifts in `_shifted_matrix()` read **future frames** (non-causal), `optimizationEM()` defaults to `param_floor=1e-4`, and `main_synthetic.ipynb` / CuPy `main_speech.py` remain unexecuted locally.

### 3.3 `pb_bss` cACGMM, Activity-Guided GSS, and `stable_solve` Numerical Boundaries (§8.4)

`[Verified Run]` `[Static Source Audit]` Complex Angular Central Gaussian Mixture Models (cACGMM, [Ito et al. 2016 Eq. (14)](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)) cluster unit-normalized directional vectors, whereas beamformer power SCMs must be estimated from **unnormalized mixture spectra** (see [§8.4](../../../../chapters_en/08_speech-separation.md#sec-8-4), [Exercise E08-09](../../../../chapters_en/08_speech-separation.md#e08-09), and [`pb_bss/distribution/cacgmm.py`](https://github.com/fgnt/pb_bss/blob/10acc347fc9ea21e3d312806a0bd751d0d0af183/pb_bss/distribution/cacgmm.py)).

**`pb_bss` `stable_solve` silent integer zero-truncation boundary.** When reusing `pb_bss` linear solvers or beamformers, guard against the singular fallback inside `pb_bss/utils/solve.py::stable_solve`: it allocates the output via `np.zeros_like(B)`, so passing an integer RHS `B` (such as an integer identity matrix) silently truncates fractional least-squares solutions into an **all-zero integer matrix** without raising an error; mixing one singular block into a complex batch with real `B` also strips imaginary parts from nonsingular blocks, and 1D RHS vectors are rejected outright. Full executed evidence and singular MVDR comparisons live in [Source Reproduction §5.3](04_source_reproduction.md#appendix-solver-contracts) and the [Spatial & Tracking Manual](01_spatial_and_tracking.md#part-5-beamforming).

**Activity-guided GSS teaching pipeline and mislabeling sensitivity.** Original GSS ([Boeddeker et al., CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)) appends an always-active background noise class to prevent zero denominators during all-speaker silence. [`gss_activity_error_demo.py`](../../ch08/gss_activity_error_demo.py) calls [`guided_activity_posterior()`](../../ch08/core/separation.py) with priors `[0.4, 0.4, 0.2]` and densities `[8, 1, 1]`, yielding `16/17` under true activity, `0` when missed, and `2/3` false target posterior during silence when erroneously marked active.

Our pure-NumPy teaching chain [`gss_teaching.py`](../../ch08/core/gss_teaching.py) ([§8.4.5](../../../../chapters_en/08_speech-separation.md#sec-8-4-5), [`gss_audio/MANIFEST.json`](../../ch08/gss_audio/MANIFEST.json), [Exercises & Audio §11.2](05_exercises_and_audio.md#sec-11-2)) lifts `[3200, 23200)` SI-SDR on a `16` kHz, `2` s anechoic 2-source mixture from `1.28` dB (reference mic) to `13.76` dB (verified on PCM readback), falling back cleanly to reference mic `0` when target activity is completely missed; verify read-only via `.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo --check` (its exported state snapshot separately stores final E-step vs. post-update parameters).

**GPU-GSS, NeMo `MaskEstimatorGSS`, and `ssspy`/`ESPnet` integration boundaries.** Isolated execution verifies `ssspy` `CACGMM` 0-iter posterior + 1-step shape update to `0` max error. [GPU-GSS (`desh2608/gss`)](https://github.com/desh2608/gss/tree/10fad18cae85e2e4342c77421abc70c9c5da23ed) ([Raj et al., Interspeech 2023](https://www.isca-archive.org/interspeech_2023/raj23_interspeech.pdf)) evaluates CHiME-6 across **six 4-mic arrays (`24` channels)**—never abbreviate this as a "6-mic array."

The table below contrasts four porting differences between GPU-GSS and NeMo [`MaskEstimatorGSS`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/modules/masking.py); posterior and power-SCM arithmetic checks extracted from `gss/cacgmm/utils.py` and `get_power_spectral_density_matrix()` are archived in [`upstream_separation_contracts_current.json`](../../ch08/reports/upstream_separation_contracts_current.json):

| Porting Dimension | Pinned GPU-GSS (`desh2608/gss`) | Pinned NeMo `MaskEstimatorGSS` |
|---|---|---|
| Scope and activity consumption | Full chain (WPE, cACGMM, Souden MVDR); default `bss_iterations_post=1` **omits the activity mask** on final `predict()` | Batch layer `(B, M, F, T) -> (B, K, F, T)` returning masks only; beamforming sits in a separate module |
| Always-active noise class | Automatically appended inside GSS entry | Caller must explicitly append noise row in `activity` |
| Normalization and power tap | Zero-norm divisor guard; `bf_block()` passes unnormalized post-WPE spectra to power SCM (weights of $10^{-12}$ hit the $10^{-10}$ denominator floor, breaking scale invariance) | $x/(\|x\|+\epsilon)$, sub-unit norm on tiny amplitudes |
| Clamping and underflow risk | Shifts by max log-pdf across **all** components before masking and clamps to $[10^{-10}, 1-10^{-10}]$ without re-normalizing; an inactive `1000` log-pdf vs. active `0` underflows active posteriors to `[0, 0, 0]` (exact: `[0, 3/8, 5/8]`) | Also shifts across all components prior to gating plus denominator $\epsilon$, sharing the same inactive-peak underflow boundary |

When integrating GSS across `torchaudio`, Asteroid, or ESPnet pipelines, keep the four-stage contract explicit (`external RTTM -> guided activity masks -> unnormalized power SCM -> Souden MVDR`) and report diarization error separately from beamformer distortion.

---

<a id="neural"></a>

## 4. Neural Multichannel Separation, Long-Form Streaming Stitching, and Target Extraction Pointer (Chapter 8 · Neural Separation)

Corresponding to [Chapter 8 §8.6](../../../../chapters_en/08_speech-separation.md#sec-8-6). Deep separation repositories diverge widely in normalization acronyms, causality claims, and long-form stitching contracts; this section documents concrete static boundaries across major backbones.

### 4.1 Discriminative Backbones: Conv-TasNet, DPRNN, SepFormer, TF-GridNet, SpatialNet, and Mamba Families (§8.6)

`[Static Source Audit]` Nine representative discriminative backbones are contrasted below from pinned source code without running pretrained inference:

| Backbone and Pinned Entry | Representation and Channel Assumption | Causality, Normalization, and Verified Static Boundaries | License and Prerequisites |
|---|---|---|---|
| **Conv-TasNet** ([Asteroid `conv_tasnet.py`](https://github.com/asteroid-team/asteroid/blob/fce87469132760fbab41c20616ea0f0e079aad38/asteroid/models/conv_tasnet.py)) | Learned short-window encoder/decoder + TCN, mono | Acronym clash: paper `cLN` means cumulative norm, whereas Asteroid `norms.py` maps `cLN=ChanLN` (instantaneous per-frame) and `cgLN=CumLN` (cumulative); default non-causal uses `gLN` | MIT; needs recipe and weights |
| **DPRNN** ([Asteroid `dprnn_tasnet.py`](https://github.com/asteroid-team/asteroid/blob/fce87469132760fbab41c20616ea0f0e079aad38/asteroid/models/dprnn_tasnet.py)) | Overlapped dual-path RNN, mono | Intra-chunk RNN in `masknn/recurrent.py` is **always bidirectional** (`bidirectional=False` toggles inter-chunk only); default `gLN` reads whole utterance; internal OLA does not track cross-chunk speakers | MIT; verify causality via future perturbation |
| **SepFormer** ([SpeechBrain `dual_path.py`](https://github.com/speechbrain/speechbrain/blob/89ead74d163463d30c62329a09cfdb4c54f5abc1/speechbrain/lobes/models/dual_path.py)) | Overlapped dual-path Transformers, mono | Full-utterance context and quadratic memory scaling; audit attention masks, global norm, and outer chunk stitching separately | Apache-2.0; strict config/checkpoint pairing |
| **TF-GridNet** ([ESPnet `tfgridnet_separator.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/separator/tfgridnet_separator.py)) | Dual-path STFT + full-band attention, fixed `n_imics` | Explicitly offline; `forward()` divides raw input by whole-utterance `torch.std(..., dim=(1,2))` **without an `eps` guard**, risking `NaN/Inf` on silence or constant input | Apache-2.0; geometry changes require retraining |
| **Online SpatialNet** ([NBSS `OnlineSpatialNet.py`](https://github.com/Audio-WestlakeU/NBSS/blob/cc42fc8ad2e6642c09b8f4169a85b4766dc22b7e/models/arch/OnlineSpatialNet.py)) | Multichannel narrow-/cross-band online enhancement ([SPL 2024](https://doi.org/10.1109/LSP.2024.3418714)) with attention, Retention, or Mamba | Ships a bottom-of-file causal prefix test, yet top-level `forward()` passes `state=None` to every sublayer without **exposing persistent streaming caches** | MIT; Mamba path needs `mamba-ssm` + CUDA |
| **FaSNet** ([Luo et al. 2019](https://arxiv.org/abs/1909.13387)) | Time-domain frame-level filter-and-sum beamforming net | Reference-mic cosine similarity allows variable mic counts, yet remains tied to training array geometries and frame-lag windows | Literature reference contrasting fixed-`n_imics` spectral nets |
| **S4M** ([`JusperLee/S4M`](https://github.com/JusperLee/S4M)) | Structured state-space backbone ([Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-696)) | Ships backbone files only, **omitting data prep, training scripts, and checkpoints**; SSM layers do not guarantee end-to-end causality | MIT backbone code |
| **SPMamba** ([`JusperLee/SPMamba`](https://github.com/JusperLee/SPMamba/tree/f939f60a10db8a66aa69ec09685684307af47412)) | Swaps bidirectional Mamba into TF-GridNet temporal blocks | Uses past and future context; linear $O(T)$ scaling does not imply zero-lookahead streaming; requires CUDA Mamba kernels | Apache-2.0 code; corpora/weights separate |
| **Mamba-TasNet / Dual-Path Mamba** ([`xi-j/Mamba-TasNet`](https://github.com/xi-j/Mamba-TasNet/tree/a35c692f27213781a11b1606c375cda1e1f0fb62)) | Time-domain dual-path Mamba | README links two distinct preprints ([*Speech Slytherin*](https://arxiv.org/abs/2407.09732) and [*Dual-Path Mamba*](https://arxiv.org/abs/2403.18257)); incompatible with SPMamba | **GPL-3.0** (distinct redistribution terms) |

Engineering reviews should verify **causal utterance graph**, **linear $O(T)$ complexity**, and **stateful chunk-by-chunk API** as three independent gates. Networks lacking top-level state I/O force outer sliding-window recomputation or overlap-add stitching with dedicated boundary checks.

<a id="tflocoformer"></a>

### 4.2 TF-Locoformer: Local Conv-SwiGLU, Global Attention, and Complex Spectral Contracts

`[Static Source Audit]` TF-Locoformer ([Saijo et al., IWAENC 2024](https://arxiv.org/pdf/2408.03440)) replaces TF-GridNet's bidirectional RNNs with local `SwiGLUConvDeconv1d` blocks and self-attention, mapping complex spectra directly to $N$ complex source spectra. Pinned Apache-2.0 MERL code [`merlresearch/tf-locoformer`](https://github.com/merlresearch/tf-locoformer/tree/7a615460d347ff7334a13dbb831d16280da72cdc) centers on four entry points:

| Source Entry Point | Actual Tensor I/O Contract | Key Audit Points |
|---|---|---|
| `standalone/tflocoformer_separator.py::TFLocoformerSeparator` | Complex `[B, T, F] -> [B, N, T, F]` | Pure spectral module (no STFT/iSTFT); `B` is batch, not mics |
| `TFLocoformerBlock` / `LocoformerBlock` | Alternating frequency-path and time-path blocks | Macaron FFN residual adds at `1.0` in code vs. `1/2` in paper Eqs. (2), (4) (kept for checkpoint parity) |
| `espnet2/enh/separator/tflocoformer_separator.py` | Complex spectrum $\to$ list of complex spectra, lengths, empty dict | Docstring mentions waveforms while actual `forward` returns complex spectra |
| `egs2/whamr/enh1/conf/tuning/train_enh_tflocoformer.yaml` | `8` kHz, `256/64` STFT, `6` layers, dim `128`, `4` heads, FFN `192`, kernel `8` | Differs from paper Table 1 dimensions; WHAMR recipe needs 2-source dereverb modifications |

Tracing shapes for $B=2, T=50, F=129$, dim `128`, $N=2$: 3D complex input stacks real/imag to `[2, 2, 50, 129]` $\to$ `3×3` encoder conv and utterance-wide `GroupNorm(1, 128)` $\to$ `tf_order="ft"` frequency attention on `[100, 129, 128]` ($BHTF^2$ score elements) and **unmasked** time attention on `[258, 50, 128]` ($BHFT^2$ score elements) $\to$ deconv back to `[2, 2, 50, 129]` complex spectra. In-block `RMSGroupNorm` normalizes hidden channel groups per TF bin (distinct from utterance-wide input `GroupNorm`); switching `pos_enc="nope"` still leaves the model strictly offline.

Executed pure-AST auditing ([`tflocoformer_source_audit.py`](../../ch08/examples/tflocoformer_source_audit.py), [current report](../../ch08/reports/tflocoformer_source_audit_current.json)) catches three concrete defects without importing PyTorch:

1. Both standalone and ESPnet constructors default to misspelled `norm_type="rmsgrouporm"` (missing `'n'`), failing `LocoformerBlock`'s assertion (official tests pass `"rmsgroupnorm"` explicitly and bypass the default).
2. The 4D input branch asserts `input.shape[1] == 1` then applies `transpose(1, 2)`: `[B, T, 1, F]` fails the assertion whenever $T\neq 1$, while `[B, 1, T, F]` becomes `[B, 2T, 1, F]` after real/imag stacking, mismatching the `2`-channel encoder conv.
3. Inference script `separate.py` executes `mix /= mix.std(axis=-1)` without zero-variance protection and hard-codes `cuda:0`.

### 4.3 Continuous Speech Separation (CSS), Cross-Chunk Stitching, and NOTSOFAR-1 (§8.6)

`[Verified Run]` `[Static Source Audit]` Continuous Speech Separation ([LibriCSS 2020](https://arxiv.org/abs/2001.11482)) slides overlapped windows across unsegmented meetings to emit fixed non-overlapping speech streams. Acceptance hinges on cross-chunk continuity and multi-stream ASR scoring rather than single-window PIT:

- **Slot permutation and polarity/gain stitching**: [Exercise E08-06](../../../../chapters_en/08_speech-separation.md#e08-06) shows two chunks each achieving `20 dB` local PIT collapse to `-3.69 dB` when stitched with swapped slots. Even under perfect permutation, cross-window scalar gain and polarity flips introduce seam distortion, quantified in [Exercises & Audio §11.4](05_exercises_and_audio.md#sec-11-4).
- **ORC-WER vs. cpWER**: per [MeetEval (CHiME-7 2023, §§3.2, 3.4)](https://www.isca-archive.org/chime_2023/neumann23_chime.pdf), on turns `A:a, B:c, A:b, B:d`, streams `H0="a d", H1="c b"` score `ORC-WER = 0/4` under optimal stream assignment yet `cpWER = 2/4` under optimal global speaker bijection.
- **NOTSOFAR-1 source boundaries**: [`microsoft/NOTSOFAR1-Challenge`](https://github.com/microsoft/NOTSOFAR1-Challenge) (MIT code / CC-BY-4.0 data) runs via `run_training_css_local.py` and [`run_inference.py`](https://github.com/microsoft/NOTSOFAR1-Challenge/blob/6f58e08b008f7530ba4141f0aeb02447c70b6fd7/run_inference.py); even single-session debug mode triggers full dev-set and checkpoint downloads up front. Legacy `css/css_with_conformer/separate.py::Separator` defines `device` while its `__main__` passes `device_id` (keyword mismatch absent from main `css/css.py`).

<a id="streamfm"></a>

### 4.4 Generative and Flow-Matching Separation: SGMSE+, StoRM, ArrayDPS, Stream.FM, and MeCo

`[Static Source Audit]` Score-based and flow-matching models replace single-pass regression with iterative sampling; static audits prioritize **active sampler dispatch, zero-peak guards, true NFE counts, and oracle stopping rules**.

- **SGMSE+ and StoRM** ([`sp-uhh/sgmse`](https://github.com/sp-uhh/sgmse), [`sp-uhh/storm`](https://github.com/sp-uhh/storm), MIT, [Source Reproduction Bridge](04_source_reproduction.md#appendix-b-reproduction)): inspecting `sgmse/model.py` (lines `426–467` vs. `720–777`) shows `ScoreModel.enhance()` reads `self.sde.sampler_type` on OUVE/SBVE paths (ignoring its same-named public argument), whereas `StochasticRegenerationModel.enhance()` honors its `sampler_type` parameter; both divide by whole-utterance peak magnitude without a zero-peak guard (`NaN` on digital silence).
- **ArrayDPS** ([`ArrayDPS/ArrayDPS`](https://github.com/ArrayDPS/ArrayDPS/tree/750ac2b7c75458f4ca5bad203dafda528f575e55), MIT, [author v3](https://arxiv.org/html/2505.05657v3)): pairs an `8` kHz single-speaker diffusion prior with FCP relative-RIR likelihood guidance initialized by `2048/256`, `100`-iter Gaussian IVA. `separate.py` line `414` calls `src/sampler_spatial_v1_reverb_iva_8kHz.py::Sampler` (not generic `src/sampler.py`), with four conflicting configuration layers:

| Configuration Layer | FCP FFT / Hop | FCP Relative Power Floor | Past / Future Tap Frames |
|---|---|---|---|
| Paper Appendix C.3 | `512 / 64` | `0.001` | Multi-frame per paper |
| `Sampler.__init__` defaults | `512 / 128` | `0.01` | `0 / 0` |
| `separate.py` CLI defaults | `512 / 128` | `0.01` | `20 / 0` |
| `README.md` separation recipe | `512 / 128` | `0.001` | `13 / 0` |

Crucially, `separate.py` line `161` computes oracle SDR (`max_snr`) against ground-truth `sources[:, 0, :]` and uses lines `180–186` to gate retry budgets. CLI defaults use `2/3/4` retries (thresholds `18/13/10` dB) and the README uses `5/5/5` (`35/14/10` dB), making the driver an oracle evaluation rule rather than §4.2's blind ML selection.

- **Stream.FM** ([*IEEE TASLPRO* 2026](https://doi.org/10.1109/TASLPRO.2026.3696215), [author v3](https://arxiv.org/html/2512.19442v3), AGPL-3.0 [`sp-uhh/streamfm`](https://github.com/sp-uhh/streamfm/tree/ab2700c1154acc5c2ce67a5344182028336413f5)): targets causal mono restoration/dereverberation while separating **audio frame time $t$** from **ODE flow time $\tau\in[0,1]$**, requiring independent conv caches per solver stage. Training couples $X_0=Y+\sigma_y Z$ and $X_1=X+\sigma_x Z$ via a shared Gaussian draw $Z$ (velocity target $X_1-X_0$); `solve_ode()` invokes the network once per Runge–Kutta stage (`steps × stages` NFE), and top-level `enhance_from_features()` runs offline. Pure-AST audit [`streamfm_source_audit.py`](../../ch08/examples/streamfm_source_audit.py) ([current report](../../ch08/reports/streamfm_source_audit_current.json)) detects two direct mismatches: (1) `CausalResnetBlockBigGANpp.init_state()` returns a 5-tuple while `forward_step()` unpacks 6 variables; (2) `CausalConv2d.forward_step()` reads undefined `self.depthwise_separable` and `self.pointwise_conv` (belonging to sibling `CausalDecoupledConv2d`), while slicing `x[0, :, :, 0]` assumes `batch=1, time=1`.

<a id="meco-candidate"></a>
<a id="sis-candidate"></a>

- **MeCo and remaining conditioned/supervised candidates**: [MeCo (2026 preprint)](https://arxiv.org/html/2606.09677v1) adds `0.487*z` complex Gaussian noise to preliminary separated estimates and executes one mean-velocity step across dimensionless flow time $1.0 \to 0.03$. Only 16 MIT core files are held locally from [`rlaehghks5/MECO`](https://github.com/rlaehghks5/MECO/tree/375ac4dee2a8e193aaa48553289499a6f43d93e6), excluding third-party Apache-2.0 helpers and NVIDIA non-commercial CUDA kernels (detailed static audit in §4.5). Remaining candidates are indexed below:

| Candidate and Source | Task and Conditioning Modality | Key Boundaries and License Status |
|---|---|---|
| **SIS** ([MERL TR2026-137](https://www.merl.com/publications/docs/TR2026-137.pdf)) | Auxiliary same-speaker utterance used during **training only** for contrastive supervision (no inference enrollment; cf. [E08-22](../../../../chapters_en/08_speech-separation.md#e08-22)) | [`merlresearch/sis_sep`](https://github.com/merlresearch/sis_sep) contains only a placeholder announcement README |
| **AudioSep** ([`audio-agi/audiosep`](https://github.com/audio-agi/audiosep/tree/944583f18b84589dc965de3ad77525c945334252), TASLP 2024) | CLAP natural-language sound-event separation | `pipeline.py` resamples and downmixes to `32` kHz mono, discarding spatial phase; MIT code separate from weights |
| **FlowSep** ([ICASSP 2025](https://doi.org/10.1109/ICASSP49660.2025.10890129)) | Text-queried rectified-flow latent sound separation (decoded via mel vocoder) | [`Audio-AGI/FlowSep`](https://github.com/Audio-AGI/FlowSep/tree/d8164db58bd461ef5bb6df8ffd372b536ee6afb4) lacks a root license file (`index_only`) |
| **SAM Audio** / **FLASeformer** (2025) | Text/visual/span flow matching; linear-attention long-sequence separation ([Interspeech 2025](https://www.isca-archive.org/interspeech_2025/wang25j_interspeech.pdf)) | [`sam-audio`](https://github.com/facebookresearch/sam-audio) uses custom SAM License with multi-repo dependencies; FLASeformer lacks verified author code |
| **SpeakerBeam** / **DiCoW v1** | Enrollment-conditioned TSE; 4-class diarization-conditioned target-speaker ASR (text output) | SpeakerBeam uses restrictive evaluation license (`td_speakerbeam.py`); DiCoW layered licensing detailed in [Frontier Topics §5](06_frontier_and_verification.md#ch15-tse) |

<a id="separation-upstream-audit"></a>

### 4.5 Consolidated Static Source Contract Audit for Separation and Generative Backends

`[Static Source Audit]` The table below consolidates verified static facts from pinned `MeCo` ([`data_module_multichannel.py`](https://github.com/rlaehghks5/MECO/blob/375ac4dee2a8e193aaa48553289499a6f43d93e6/flowmse/data_module_multichannel.py), [`evaluate.py`](https://github.com/rlaehghks5/MECO/blob/375ac4dee2a8e193aaa48553289499a6f43d93e6/evaluate.py)) and core neural separation entry points alongside invalid extrapolations to avoid:

| Audited Condition | Static Fact in Pinned Source | Invalid Inference to Avoid |
|---|---|---|
| Input channel count | MeCo multichannel backbone hard-codes `6` complex / `12` real channels (`1` state + `1` est + `4` mix); TF-GridNet fixes `n_imics` | Assuming out-of-the-box support for mono or arbitrary mic counts |
| Framing and training crop | MeCo defaults to `16` kHz, `510` FFT, `64` hop, `256` frames (`1.02` s); ArrayDPS recipe and appendix differ in hop and taps | Equating `4` ms hop to system latency or paper's `4` s training crop |
| Evaluation tap and causality | MeCo normalizes by utterance peak and pads to `64`-frame multiples; TF-Locoformer and Online SpatialNet expose no top-level streaming state | Treating `1 NFE`, `nope`, or causal sublayers as frame-streaming readiness |
| RNG determinism | MeCo `evaluate.py` declares `--seed 1234` without ever consuming it or seeding RNG | Assuming `--seed` makes `0.487*z` initialization deterministic |
| Silence and zero variance | MeCo training divides by `max(|est|)` with zero floor (eval adds `1e-12`); TF-GridNet, SGMSE+, StoRM, and TF-Locoformer `separate.py` lack guards | Treating non-silent test passes as silence-safe validation |
| Pairing and oracle stops | MeCo requires pre-computed `(clean, estimate, mixture)` triplets; ArrayDPS `separate.py` gates retries via oracle `max_snr` | Expecting automatic upstream BSS, speaker assignment, or blind stopping |
| Proxy metrics | MeCo `evaluate.py` uses `estimate - clean` as noise proxy for `SI-SIR/SAR` | Equating proxy residuals to true multi-source BSS Eval decomposition |

Offline runners [`audit_separation_upstream_interfaces.py`](../../ch08/examples/audit_separation_upstream_interfaces.py) and [`audit_upstream_separation_contracts.py`](../../ch08/examples/audit_upstream_separation_contracts.py) archive current snapshots in [`separation_upstream_interfaces_current.json`](../../ch08/reports/separation_upstream_interfaces_current.json) and [`upstream_separation_contracts_current.json`](../../ch08/reports/upstream_separation_contracts_current.json), keeping isolated package runs, NumPy-extracted helper runs, and static neural audits strictly partitioned.

<a id="target-extraction-diarization"></a>

### 4.6 Conditional Target Extraction (TSE) and Multichannel Diarization (Chapter 15 Pointer)

Corresponding to [Chapter 15 (Extended Topic IV)](../../../../chapters_en/15_target-extraction-diarization.md). To prevent cross-manual duplication, all five Chapter 15 pure-NumPy kernels and four upstream source contracts live in [Numerical Verification & Frontier Topics · Chapter 15](06_frontier_and_verification.md#ch15-tse).

Those pure-NumPy kernels cover `conditional_tse.py`, `distance_bubble.py`, `diarization_tsvad.py`, `av_alignment.py`, and `eend_enrollment_robustness.py`; upstream contracts cover `wesep` radian spatial cues and its two-speaker C++ engine, `SpeakerBeam` adaptation layers, `DiCoW v1` four-class STNO masks with multi-layer asset licensing, and `MeetEval` DER, cpWER, tcpWER, and ORC-WER rules.

Chapter 15's six synthetic distance-bubble WAVs and 15 exercises are documented in [Exercises & Audio · Chapter 15](05_exercises_and_audio.md#tse-exercises-audio); offline AMI far-field meeting comparisons and public NOTSOFAR transcript rescoring run via [`ami_meeting_comparison.py`](../../ch15/examples/ami_meeting_comparison.py), [`run_ami_sot.py`](../../ch15/examples/run_ami_sot.py), [`score_meeting_transcripts.py`](../../ch15/examples/score_meeting_transcripts.py), and [`ami_meeting_comparison.json`](../../ch15/reports/ami_meeting_comparison.json) (see also the [Source Reproduction Manual](04_source_reproduction.md)).

---

## 5. Cross-Task Upstream Source Bugs and Acceptance Boundaries

This section consolidates executed and statically confirmed upstream bugs and contract boundaries across Chapters 6–8 for rapid pre-integration screening.

### 5.1 Executed Cross-Task Upstream Bugs and Contract Boundaries

| Task Scope | Upstream Project and Entry | Confirmed Bug or Contract Boundary | Integration Guardrail |
|---|---|---|---|
| Ch 6 AEC | `pyaec` `rls.py` / `kalman.py` / `apa.py` / `fdkf.py` | Time-domain loops truncate final $N$ samples; `apa()` hard-codes $0.01\mathbf I$ and drops imaginary parts; `fdkf()`/`PFDKF()` crash on `np.complex` | Keep as reading reference; verify output length and dtype on short zero-ref probes |
| Ch 6 AEC | `echocatzh/PFDKF` `pfdkf.py` | Default `res=True` returns `d - final_output` as "echo" even with zero linear weights; helper hides `res` | Pass `res=False` explicitly for linear residuals; never treat total diff as learned echo |
| Ch 6 AEC | `DTLN-aec` `run_aec.py::process_file()` | Clamps positive peaks only (`max(out) > 1` maps `+2.0 -> 0.99`), leaving `-2.0` unscaled | Apply symmetric `max(abs(out))` scaling before PCM export and unit-test negative peaks |
| Ch 6 AEC | WebRTC AEC3 / SpeexDSP `mdf.c` | AEC3 volume handler is `TODO`, `stream_delay` clamps `[0, 500]` ms, `audioproc_f` defaults to `cr`; Speex defaults to `8` kHz and async FIFO is mono-only | Force `rc` call order, log volume step indices externally, set and read back Speex rate |
| Ch 7 WPE | `nara_wpe 0.0.11` `wpe.py` | Three `delay` APIs differ by `0–2` frames and flattening order; global max floor splits `v6/v7` from `v8`; `get_power()` averages across frequency; `OnlineWPE` overflows under silence | Run monotone integer unit-tap probes before porting; add silence freeze and state bounds online |
| Ch 7 WPE | ESPnet `DNN_WPE` / NeMo `WPEFilter` | ESPnet `forward()` ignores loading/solver args and discards `masked_fill()`; NeMo squares masks and re-filters prior residual on iter $\ge 2$ | Never share unconverted masks across frameworks; unit-test singular inputs and multi-iter outputs |
| Ch 8 BSS | `pyroomacoustics 0.10.0` `bss/*` | `AuxIVA` `init_eig=True` crashes on 2-mic 1-src; `projection_back` is scalar and conjugated; `ILRMA` scales mic axis (`3.739` diff); `FastMNMF/2` mutates `W0` in-place; `TRINICON` pads modulo `n_mics` | Pass `W0.copy()` every run; verify projection-back formula, `Y == W@X`, and non-block tails |
| Ch 8 GSS | `pb_bss` `stable_solve` / GPU-GSS `utils.py` | `stable_solve` allocates `zeros_like(B)` causing silent integer zero-truncation; GPU-GSS all-component max-log-pdf shift underflows active posteriors to zero; `bss_iterations_post=1` drops masks | Cast RHS to float/complex before `stable_solve` and check residuals; normalize log-sum-exp over active support only |
| Ch 8 Neural | `TF-GridNet` / `OnlineSpatialNet` / `SGMSE+` / `Stream.FM` / `TF-Locoformer` / `ArrayDPS` / `MeCo` | Unguarded zero-std/zero-peak division; stateless top-level `forward()`; 5-vs-6 state unpack & missing attrs; `norm_type` typo & broken 4D branch; oracle stop & unused `--seed` | Gate every deployment on four checks: digital silence, future perturbation, stateful chunking, and fixed-seed repeatability |

### 5.2 Read-Only Offline Audits and Report Re-Execution Commands

Run all read-only audit commands from the repository root via `.venv`. By default each script prints JSON to standard output without touching any file on disk; only passing `--report` or `--output` explicitly refreshes the matching `*_current.json` snapshot. All historical JSON reports remain byte-preserved, and companion offline unit tests live under `tests/` with zero network or model-weight downloads:

```bash
# Chapter 6: APA and AEC upstream original-function audits
.venv/bin/python -m codes.chapters.ch06.examples.audit_upstream_apa
.venv/bin/python -m codes.chapters.ch06.examples.audit_aec_upstream_interfaces

# Chapter 7: nara_wpe / NeMo / ESPnet contracts and prolonged-silence overflow
.venv/bin/python -m codes.chapters.ch07.examples.audit_upstream_wpe_contracts
.venv/bin/python -m codes.chapters.ch07.examples.audit_wpe_upstream_interfaces
.venv/bin/python -m codes.chapters.ch07.examples.wpe_silence_boundary --upstream

# Chapter 8: BSS/GSS upstream interfaces and Stream.FM / TF-Locoformer AST audits
.venv/bin/python -m codes.chapters.ch08.examples.audit_separation_upstream_interfaces
.venv/bin/python -m codes.chapters.ch08.examples.audit_upstream_separation_contracts
.venv/bin/python -m codes.chapters.ch08.examples.streamfm_source_audit
.venv/bin/python -m codes.chapters.ch08.examples.tflocoformer_source_audit
```

To execute isolated `pyroomacoustics 0.10.0` method checks, replace the interpreter for the first two Chapter 8 commands with a dedicated virtual environment containing `pyroomacoustics==0.10.0`; each runner validates source digests and working-tree cleanliness before execution and partitions limited execution, NumPy-extracted helper checks, and static AST findings separately.

---

## 6. Common Logging Table for Reproducible Experiments

| Logging Category | Mandatory Fields to Record | Ambiguity If Omitted |
|---|---|---|
| Input | File digest, sample rate, mic/source counts, reference mic, target definition | Whether two runs solve the same task |
| Framing & Time | STFT window/hop, padding, reference delay, lookahead, chunk stitching | Algorithmic distortion vs. time shift or truncation |
| State | Initialization, cross-chunk persistence, freeze gates, resets, fault recovery | Suitability for continuous streaming |
| Numerics | Precision, floors, diagonal loading, stopping rules, RNG seed | Ill-conditioned matrix breakdown vs. seed variance |
| Model | Source commit, config, checkpoint digest, utterance/running normalization | Exact network reproducibility |
| Metrics | Output tap point, active intervals, delay alignment, permutation rule, input baseline | Cross-table metric comparability |
| Resources | Hardware, thread count, batch size, timer scope, peak resident memory | Target-device real-time budget compliance |
| Licensing | Separate licenses for code, checkpoints, datasets, and third-party components | Usage and redistribution rights |

Scale experimental complexity in four deliberate stages: `analytical toy arrays -> synthetic regression -> pinned public recordings -> long-form target-hardware capture`. Synthetic checks prove exact adherence to mathematical equations, public recordings enable cross-lab comparison, and real device captures expose reference tap-off, crystal clock drift, driver buffering, loudspeaker nonlinearity, and human interaction—each tier covers risks the others cannot replace.
