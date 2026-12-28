# Industrial Audio Deployment and Evaluation Research Manual

🌐 [简体中文](../research/03_industrial_deployment.md) ｜ **English**

This manual connects [Chapter 10](../../../../chapters_en/10_engineering-practice.md), [Chapter 11](../../../../chapters_en/11_selection-guide.md), [Chapter 13](../../../../chapters_en/13_distributed-enhancement.md), and [Appendix B](../../../../chapters_en/17_appendix-guide.md) to production deployment. It dissects the six engineering layers required once array algorithms move from offline simulation into continuous real-time audio systems: device I/O and resampling, online noise suppression and gain control, embedded fixed-point and neural runtimes, objective scoring and hardware latency, distributed network synchronization, and pre-release acceptance checks.

> **Scope and Reproducibility Note**: This guide uses the four uniform evidence-tier badges defined in the [Manual Home](README.md) (`[Verified Run]`, `[Static Source Audit]`, `[Paper Index]`, `[External Dataset]`), keeping static source checks, bounded native interface probes, and full target-hardware acoustic acceptance strictly distinct. Complete pinned upstream commit hashes, sparse-checkout scopes, and license terms live in [`SOURCES.lock.json`](../SOURCES.lock.json), [`SOURCE_STATUS.json`](../SOURCE_STATUS.json), and [`THIRD_PARTY_EN.md`](../THIRD_PARTY_EN.md); shared read-only verification rules and general commands appear in [Reproducing Upstream Code After Fetching](04_source_reproduction.md).

| Upstream Reference | Pinned Version & License | Evidence Badge | Core Interfaces & Primary Boundaries Audited |
|---|---|---|---|
| PortAudio / ALSA / `libsndfile` | 19.7.0 / 1.2.2 · MIT / LGPL-2.1 | `[Static Source Audit]` / `[Verified Run]` | `frameCount` and hardware timestamps, ALSA XRUN error codes, `sf_readf_*` frame vs. item counting |
| PipeWire / WebRTC APM | 1.6.9 · MIT / BSD-3 | `[Static Source Audit]` | Four-stream AEC routing, `int16` rate limits, `GetLinearAecOutput` 16 kHz tap |
| `libsamplerate` / `libsoxr` / STK | 0.2.2 / 0.1.3 / pinned | `[Verified Run]` | Reciprocal resampling ratios, EOF draining, `SOXR_VR` slewing, STK `DelayL` cross-block state |
| SpeexDSP / WebRTC VAD & AGC2 / Silero | pinned · BSD-3 / MIT | `[Verified Run]` / `[Static Source Audit]` | `mdf.c` default 8 kHz & multichannel async bug, VAD frame gating, Silero 32 ms state isolation |
| `libebur128` / RNNoise / DeepFilterNet | 1.2.6 / pinned · MIT / BSD-3 | `[Verified Run]` / `[Static Source Audit]` | Inter-sample true peaks, unnormalized RNNoise floats, DeepFilterNet axis bug & callback counting |
| CMSIS-DSP & NN / TFLM / ORT / XMOS / SOF / ESP-SR | pinned · Apache-2 / MIT / vendor | `[Verified Run]` / `[Static Source Audit]` | Q15 truncation & `pState` sizing, I/O Binding, `faster-enhancer.c`, XMOS ALT hold counter |
| `pystoi` / ViSQOL / DNSMOS / AECMOS / MeetEval | pinned · MIT / Apache-2 | `[Verified Run]` / `[Static Source Audit]` | `pystoi` sentinels & all-zero degeneracy, AECMOS 20 s cap, native `levenshtein.h` strict overlap |
| `WOLA_DANSE1.m` / `paderwasn` / RTP / Dante | pinned · protocol specs | `[Static Source Audit]` / `[Paper Index]` | Two-frame broadcast lag, DWACD activity slicing, RFC 7273 dual clocks & payload budgets |

---

## 1. Audio I/O, Callback Buffering, and Resampling (PortAudio / PipeWire / libsoxr / SRO Loop)

The first failure boundary in a continuous audio system lies at the driver, file I/O, and sample-rate-conversion layer. Any unlogged sample drop, misaligned playback reference, or inverted resampling ratio breaks spatial phase coherence before samples ever reach the array core.

### 1.1 PortAudio Callbacks, Hardware Timestamps, ALSA PCM, and libsndfile Protocols

`[Static Source Audit]` **PortAudio callback boundaries and hardware timestamps**. Pinned `19.7.0` [`include/portaudio.h`](https://github.com/PortAudio/portaudio/blob/3f7bee79a65327d2e0965e8a74299723ed6f072d/include/portaudio.h) (MIT) and the [official callback guidelines](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html) prohibit unbounded operations—heap allocation, mutex contention, disk writes, blocking Python inference, or synchronous logging—inside the audio callback. Hardware logs should capture host API, device ID, sample rate, sample format, channel count, negotiated latency, and callback block size together.

Verify four interface contracts when integrating PortAudio:

- **`frameCount` and RTF denominator**: `frameCount` counts time samples *per channel* rather than total scalar items. Under `paFramesPerBufferUnspecified`, block size varies per call; normalize processing time by newly arrived audio duration `frameCount / sampleRate`, and normalize overlapped STFT pipelines by hop duration rather than analysis window length.
- **Overflow flags and drop counts**: `paInputOverflow` reports only that drops occurred—possibly mid-buffer under fixed blocks or before sample `0` under variable blocks. Without independent hardware frame counters, record `"discontinuity_detected, dropped_samples=unknown"` rather than substituting `0` and assuming AEC or resampler phase continuity.
- **Three timestamp tap points**: [`PaStreamCallbackTimeInfo`](https://files.portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html) exposes `inputBufferAdcTime`, `currentTime`, and `outputBufferDacTime` on the stream clock. Subtracting DAC minus ADC yields end-to-end latency only within one clock domain and for matched sample indices; if a worker thread queues one extra block, shift the index pairing accordingly (hand calculation in [Chapter 10 E10-17](../../../../chapters_en/10_engineering-practice.md#e10-17)).
- **Hot-unplugging**: After reconnecting a USB array, re-verify physical channel mapping rather than blindly reopening a numeric device index.

`[Static Source Audit]` **ALSA PCM state machine and recovery**. On Linux, inspect `alsa-lib` via `src/pcm/pcm.c` and [`test/pcm.c`](https://github.com/alsa-project/alsa-lib/blob/f84cd4ced7b36fddb8e4ee24404cf7c091d27020/test/pcm.c) (LGPL-2.1). The [official ALSA PCM documentation](https://www.alsa-project.org/alsa-doc/alsa-lib/pcm.html) distinguishes error codes by root cause: `-EPIPE` denotes playback underrun or capture overrun (XRUN), `-ESTRPIPE` indicates suspend, `-ENODEV` marks physical removal, and hardware echo-reference subdevices can return `-ENODATA` before far-end playback starts.

Pin `period_size`, `buffer_size`, `avail_min`, `start_threshold`, interleaved layout, and monotonic timestamps in deployment specs. Avoid running one blind recovery path for all negative return codes: `snd_pcm_prepare()` restarts DMA without restoring lost acoustic history, so downstream AEC, resamplers, and trackers must be notified to reset or re-align.

`[Verified Run]` **`libsndfile` frame counts, normalization, and short reads**. Pinned `libsndfile` `1.2.2` (LGPL-2.1-or-later, [`src/sndfile.c`](https://github.com/libsndfile/libsndfile/blob/b9103bd48b6c8fb517ae737fe3baee0c718b804c/src/sndfile.c)) follows the [official API](https://libsndfile.github.io/libsndfile/api.html) split between time-frame functions (`sf_readf_*`) and flattened scalar item functions (`sf_read_*`). Reading `160` stereo frames via `sf_readf_float(..., 160)` requires a `320`-float buffer, corresponding to `sf_read_float(..., 320)`. When a trailing short read occurs at EOF, slice strictly to the returned count so zero-padded tail slots never enter covariance updates.

Using our [isolated native build harness](../../ch10/examples/run_industrial_interfaces.py) and [`industrial_interfaces.c`](../../ch10/examples/industrial_interfaces.c) (static macOS arm64 build without external compressed codecs), we executed a 16 kHz, 7-frame, 2-channel PCM16 endpoint test writing signed full-scale extremes and alternating signs (left channel first per row):

```text
-32768      0
     0  32767
 16384 -16384
     1     -1
 12345 -23456
     0   1000
 32767 -32768
```

Reopening the WAV file, 3-frame `sf_readf_short` calls return `3, 3, 1, 0` (7 frames total) and 6-item `sf_read_short` calls return `6, 6, 2, 0` (14 items total), matching all 14 code words identically. Normalized `sf_readf_double` equals exact integer division by `32768`, mapping `+32767` to `0.999969482421875` rather than `1.0`. Independent readback via Python's standard-library `wave` module confirms every code word; summaries are archived in [`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json).

### 1.2 PipeWire Four-Stream AEC Graph and Direct WebRTC APM Integration

`[Static Source Audit]` **PipeWire four-stream routing**. [PipeWire 1.6.9 `module-echo-cancel` documentation](https://docs.pipewire.org/page_module_echo_cancel.html) and pinned [`src/modules/module-echo-cancel.c`](https://github.com/PipeWire/pipewire/blob/62316ae8cf659ca8e5f1ee866ae743d2438d47a4/src/modules/module-echo-cancel.c) (MIT) separate four graph streams: physical mic `capture`, virtual processed `source` for applications, virtual `sink` receiving application audio, and physical speaker `playback`. All system audio to be cancelled (VoIP, chimes, media) must traverse the reference sink, and graph bindings plus `monitor.mode` must be re-verified after default-speaker switches.

Auditing pinned `meson.build` and [`spa/plugins/aec/aec-webrtc.cpp`](https://github.com/PipeWire/pipewire/blob/62316ae8cf659ca8e5f1ee866ae743d2438d47a4/spa/plugins/aec/aec-webrtc.cpp) highlights two frequent confounders: first, PipeWire links whichever distro `webrtc-audio-processing-2`, `-1`, or legacy package is installed rather than this book's pinned WebRTC commit; second, this backend enables high-pass filtering and noise suppression by default, disables AGC, and passes nominal `(num_blocks - 1) * 10` ms as stream delay rather than reading hardware timestamps. Enabling an in-app AEC behind PipeWire's virtual mic stacks two nonlinear stages and compounds near-end distortion, so single-AEC and cascaded-AEC controls should be compared explicitly.

`[Static Source Audit]` **Direct WebRTC APM integration contracts**. Embedding pinned WebRTC APM (BSD-3-Clause, [`api/audio/audio_processing.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/audio_processing.h)) drives `10` ms PCM frames in fixed sequence: feed loudspeaker render frames into `ProcessReverseStream()`, update hardware buffer delay via `set_stream_delay_ms()`, and then invoke `ProcessStream()`.

- **Rate and layout rules**: The interleaved `int16_t` overload accepts strictly `8, 16, 32, 48` kHz (`NativeRate`) with identical rates across capture I/O and reverse streams; `44.1` kHz integer PCM must be resampled first or routed through the deinterleaved `float` API.
- **Delay clamping and linear tap**: [`audio_processing_impl.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/audio_processing_impl.cc) clamps `set_stream_delay_ms()` outside `0–500` ms with a warning, so log requested value, status code, and read-back delay. Enabling `export_linear_aec_output = true` exports `GetLinearAecOutput()` strictly at `16` kHz (`160` samples per `10` ms), which must not be spliced naively at `48` kHz.
- **Playout-volume notifications**: `CreatePlayoutVolumeChange()` posts an unnormalized integer that sets a capture-side `gain_change` flag; [`refined_filter_update_gain.cc` line 52](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/refined_filter_update_gain.cc#52) leaves that branch as a `TODO` alongside ERLE resets rather than automatically rescaling filter taps. Full AEC3 internals and reference tap rules appear in the [AEC Source Manual](02_aec_wpe_separation.md#aec) and [Chapter 6 §6.8](../../../../chapters_en/06_aec.md#sec-6-8).

### 1.3 Stateful Resampling (libsamplerate / libsoxr) and SRO Closed Loop

When comparing `libsamplerate` and `libsoxr`, check **ratio direction** first: `libsamplerate` defines `src_ratio = output_rate / input_rate`, whereas `libsoxr`'s `soxr_set_io_ratio` defines `input_rate / output_rate`—the exact reciprocal. Under this book's SRO sign convention, compensating a `+100` ppm fast capture clock onto nominal rate passes `1 / 1.0001 ≈ 0.99990001` to `libsamplerate` and `1.0001` to `libsoxr`; inverting the direction doubles drift.

#### Executed Probe: Two-Stage Known Clock Drift in libsamplerate

`[Verified Run]` Pinned `libsamplerate` `0.2.2` (BSD-2-Clause, [`src/samplerate.c`](https://github.com/libsndfile/libsamplerate/blob/0844c208f683527c08ea8a80acc13b398aa9c8bf/src/samplerate.c)) follows the [Full API](https://libsndfile.github.io/libsamplerate/api_full.html): preserve one `SRC_STATE` across chunks, retain unconsumed input tails, set `end_of_input = 1` on the last chunk, and keep draining until `output_frames_gen == 0`. Updating `SRC_DATA.src_ratio` linearly slews across the block, whereas `src_set_ratio()` applies an immediate step.

Our [`run_libsamplerate_sro.py`](../../ch10/examples/run_libsamplerate_sro.py) harness compiles the pinned C static library in a temporary directory and runs a `10` s mono synthetic impulse train: relative to a `16` kHz reference, the capture clock runs `+100` ppm fast (`16001.6` Hz) over `0–5` s and `+150` ppm fast (`16002.4` Hz) over `5–10` s (`160020` frames total), with impulses at reference instants `1, 3, 4, 6, 8, 9` s. Running `SRC_SINC_MEDIUM_QUALITY` with `257`-frame input chunks, `64`-frame output buffers, and oracle piecewise ratios yields:

| Condition | Total Output Frames | Peak Sample-Index Offsets of the 6 Impulses vs. Reference Clock (frames) | Drift Increment Over `1–9` s (frames) | Partial-Consumption Calls | Tail Frames Drained After Input Exhausted |
|---|---:|---|---:|---:|---:|
| Uncompensated (`ratio = 1`) | 160 020 | `2, 5, 6, 10, 15, 18` | 16 | 1 875 | 84 |
| Oracle Clock-Ratio Compensation | 159 999 | `0, 0, 0, 0, 0, 0` | 0 | 1 874 | 127 |

Both runs consume exactly `160020` input frames. Notice that the compensated stream outputs `159999` frames (`1` frame below `160000`) and tests oracle-ratio impulse alignment only—it does not replace blind SRO estimation or stopband anti-aliasing measurements.

The companion pure-NumPy closed loop [`sro_closed_loop_demo.py`](../../ch10/sro_closed_loop_demo.py) calls the [canonical `estimate_sro_ppm` kernel](../../ch10/core/engineering.py) on `12` s of analytical waveforms with noiseless timestamps (`2000` Hz reference, `2000.3` Hz `+150` ppm device, `+2` ms initial offset, and one dropped sample at physical index `12000`). Restoring physical indices across the gap and fitting pre-drop anchors recovers exact `150` ppm and `2` ms while marking gap-adjacent reference indices `12002` and `12003` invalid:

| Reference Sample Interval | Valid Compensated Samples | Uncompensated MSE | Compensated MSE |
|---|---:|---:|---:|
| `5 000–10 999` (pre-drop) | 6 000 | 0.02869 | 0.000002773 |
| `13 000–21 999` (post-drop) | 9 000 | 0.02131 | 0.000002477 |

Keep two hardware-clocking boundaries clear: first, read-only CoreAudio enumeration on macOS confirms that built-in MacBook Air mic and speakers share a single non-zero `kAudioDevicePropertyClockDomain`—hardware-synchronized per [Apple's `clockDomain` docs](https://developer.apple.com/documentation/coreaudio/audiohardwareclock/clockdomain)—so they cannot serve as two asynchronous crystal clocks; second, WebRTC AEC3's [`render_delay_controller.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/render_delay_controller.cc) exposes `HasClockdrift()`, yet detecting buffer-delay drift or resetting echo paths is not equivalent to closed-loop asynchronous resampling.

#### Executed Probe: Fixed-Ratio, Variable-Ratio Slewing, and Output Delay in libsoxr

`[Verified Run]` Pinned `libsoxr` `0.1.3` uses the LGPL-2.1-or-later license, with main entry points in [`src/soxr.h`](https://github.com/chirlu/soxr/blob/945b592b70470e29f917f4de89b4281fbbd540c0/src/soxr.h) and [`examples/5-variable-rate.c`](https://github.com/chirlu/soxr/blob/945b592b70470e29f917f4de89b4281fbbd540c0/examples/5-variable-rate.c). Watch three API contracts: `soxr_create` defaults to `SOXR_HQ` whereas `soxr_oneshot` defaults to `SOXR_LQ` (equalize quality and dither explicitly); EOF draining requires `in = NULL` (passing `ilen = 0` with a non-`NULL` pointer does not drain); and under `SOXR_VR`, both `slew_len` and `soxr_delay()` are denominated in **output samples** rather than milliseconds.

We compiled and executed two native C probes on macOS arm64, archived in [`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json). The first verifies `48 → 16` kHz chunk parity on a `1` s stereo `float64` input (left: `0.5` impulse at frame `12000`; right: `1` kHz sine; `113`-frame output buffer):

| Input Feeding Mode | Output Frames Before EOF Drain | Frames Emitted During `in=NULL` Drain | Total Output Frames | Max Absolute Diff vs. Whole-Buffer |
|---|---:|---:|---:|---:|
| Whole buffer | 15 471 | 529 | 16 000 | 0 |
| 127-frame chunks | 15 659 | 341 | 16 000 | 0 |
| 509-frame chunks | 15 622 | 378 | 16 000 | 0 |

Post-drain `soxr_delay()` reads `0` across all three runs, the left impulse lands at exact output frame `4000`, and right-channel interior `[320, 15680)` matches the analytical sine within `6.84e-8`. Conversely, calling `soxr_clear()` at input frame `24000` without draining loses `434` frames (`15566` total, unaligned diff `0.07669`).

The second probe tests `SOXR_HQ | SOXR_VR` on two-stage synthetic drift (`48004.8` Hz `+100` ppm over `0–5` s, then `48007.2` Hz `+150` ppm over `5–10` s; `480060` input frames targeting `16` kHz), initialized at max ratio `3.00045` and updating `soxr_set_io_ratio` at exact output frame `80000`:

| Ratio-Update Mode at Output Frame 80000 | Total Drained Output Frames | `1` s Impulse | `5` s Impulse | `9` s Impulse | Relative Drift vs. `1` s |
|---|---:|---:|---:|---:|---:|
| Hold stale `3.0003` | 160 004 | 16 002 | 80 002 | 144 005 | +3 frames |
| Immediate step (`slew_len = 0`) | 160 000 | 16 002 | 80 002 | 144 002 | 0 frames |
| `160`-frame slew (`10` ms) | 160 000 | 16 002 | 80 002 | 144 002 | 0 frames |
| `320`-frame slew (`20` ms) | 160 000 | 16 002 | 80 002 | 144 002 | 0 frames |

Whole-buffer and `127`-frame chunks under `160`-frame slewing match to `0` difference, while `160`- and `320`-frame slews differ from immediate stepping by at most `0.000624623` and `0.001245994` (consistent with analytical cumulative phase offsets `0.012` and `0.024` input frames). Notably, after the final `in = NULL` drain yields `0` frames under `SOXR_VR`, `soxr_delay()` still reports `100` output samples—log drain completion and `soxr_delay()` read-back separately.

Re-run both resampling and closed-loop checks offline via:

```bash
.venv/bin/python codes/chapters/ch10/examples/run_libsamplerate_sro.py
.venv/bin/python codes/chapters/ch10/sro_closed_loop_demo.py
```

<a id="i29stkdelayl"></a>

### 1.4 STK DelayL Fractional Delay, Magnitude Attenuation, and Cross-Block State

`[Verified Run]` From the C++ Synthesis ToolKit (MIT-STK, [`DelayL`](https://github.com/thestk/stk/tree/6aacd357d76250bb7da2b1ddf675651828784bbc)), `DelayL` implements a linear-interpolating fractional delay line. Audit pointer order and state lifetime before embedding:

| Inspected Method | State Variable / Step Verified | Independent Mathematical Criterion |
|---|---|---|
| `DelayL.h::setDelay` | Read pointer trails write pointer in sample units | Delays `0`, `0.5`, `1.0` yield current sample, 2-point average, and 1-sample lag |
| `DelayL.h::tick/nextOut` | Write-before-read ordering, interpolation weights, wraparound | Matches standalone causal 2-tap FIR sample-for-sample |
| `Filter.h::clear` | Zeros delay-line history (not a chunk-boundary operation) | State-preserving `37`-sample chunks match whole buffer; per-chunk `clear` is a failure control |

Our [`stk_delay_probe.cpp`](../../ch10/examples/stk_delay_probe.cpp) and [`run_stk_delay_probe.py`](../../ch10/examples/run_stk_delay_probe.py) compile unmodified `Stk.cpp` and `DelayL.cpp` in a temporary directory on a `512`-sample, `16` kHz two-tone stimulus (`500 / 6000` Hz, amplitude `0.18` each). On Darwin arm64 (`C++17 -O2`, default `double`), delays `0 / 0.5 / 1` and state-preserving `37`-sample chunks match an independent 2-tap FIR with `0` error, whereas calling `clear()` before each chunk yields `0.1519102855` max absolute error (archived in [`stk_delay.json`](../../ch10/reports/stk_delay.json) and [`stk_delay_current.json`](../../ch10/reports/stk_delay_current.json)).

Always pair phase delay with magnitude droop: at `6000` Hz (`16` kHz rate), one `0.5`-sample linear interpolation attenuates amplitude to `≈ 0.382683`, and cascading two stages drops amplitude to `≈ 0.146447` despite summing to `1` sample of phase delay (full derivation and Fig. 36 in [Appendix B E17-02](../../../../chapters_en/17_appendix-guide.md#e17-02)).

---

## 2. Noise Suppression, Voice Activity Detection, and Gain Control

Chapter 10's [power spectral subtraction derivation (§10.3.2)](../../../../chapters_en/10_engineering-practice.md#sec-10-3-2) and [`noise_suppression.py`](../../ch10/core/noise_suppression.py) establish a stationary baseline. In live telephony and far-field front ends, online noise tracking, VAD, neural denoisers, and gain stages must share explicit amplitude scaling, chunk framing, and session state boundaries.

### 2.1 Online Noise Tracking (MCRA) and SpeexDSP Preprocessor / Echo Ring Buffers

`[Paper Index]` / `[Verified Run]` **MCRA soft recursion vs. SpeexDSP hard flags**. Minima Controlled Recursive Averaging (MCRA; [Cohen & Berdugo, IEEE SPL 2002 §§II–III](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)) regulates the noise-estimator update speed via speech-presence probability $p_t \in [0, 1]$: $\widetilde{\alpha}_t = \alpha_d + (1 - \alpha_d)p_t$. With $\alpha_d = 0.8$, prior noise power `2`, and observed power `10`, $p_t = 0$ updates to `3.6`, whereas $p_t = 0.9$ slows adaptation to `2.16` (multi-frame steps in [E10-21](../../../../chapters_en/10_engineering-practice.md#e10-21); full two-pass IMCRA in [Spatial Processing](01_spatial_and_tracking.md#mcra-postfilter)).

Production C codebases often implement simpler heuristics. Pinned SpeexDSP (`preprocess.c`) sets a binary per-bin flag when $0.4 S > S_{\min}$, and `preproc_noise_update` updates whenever the flag is clear **or current power falls below the stored noise estimate**. Our bounded native C audit in §6 confirms downward tracking while flagged without mislabeling SpeexDSP as full Cohen MCRA/IMCRA.

`[Static Source Audit]` **SpeexDSP resampler, MDF AEC, and preprocessor binding**. SpeexDSP uses the BSD-3-Clause license, with core AEC interfaces in [`include/speex/speex_echo.h`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/include/speex/speex_echo.h) and [`libspeexdsp/mdf.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c). Because `SpeexResamplerState` and `SpeexEchoState` are completely separate structs, enabling Speex AEC does not compensate capture/playback clock drift automatically. Guard against four integration pitfalls:

1. **Silent `8000` Hz default**: `speex_echo_state_init()` initializes `sampling_rate = 8000` Hz; `16` kHz pipelines must explicitly call `SPEEX_ECHO_SET_SAMPLING_RATE` and verify via `GET`.
2. **Synchronous vs. asynchronous buffering**: `speex_echo_cancellation()` expects caller-aligned render/capture frames, whereas `speex_echo_playback()` / `speex_echo_capture()` insert a two-frame internal buffer, may drop render frames arriving before the first capture call, and pass raw mic audio straight through with a warning on reference underflow.
3. **Multichannel asynchronous bug**: Static inspection of pinned [`mdf.c` lines 687–733](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c#L687-733) confirms that synchronous `speex_echo_cancellation()` indexes interleaved channels via `i*K + speak` and `i*C + chan`, whereas asynchronous `speex_echo_playback()` and capture underflow fallback copy only `frame_size` scalar samples without multiplying by channel count (and `SPEEX_ECHO_GET_IMPULSE_RESPONSE` is unimplemented for multichannel). Multichannel callers should maintain their own full-frame interleaved reference queue, invoke the synchronous API, and verify channel order with impulses at distinct sample indices per channel.
4. **Residual suppression wiring**: AUMDF regulates step size continuously without a binary DTD; nonlinear residual suppression requires binding `SpeexEchoState` via `SPEEX_PREPROCESS_SET_ECHO_STATE` so `preprocess.c` queries `speex_echo_get_residual()`. Always log both linear MDF and post-preprocessor taps (single-channel real-pair results appear in the [AEC Source Manual](02_aec_wpe_separation.md#aec)).

<a id="webrtc-silero-libebur128"></a>

### 2.2 WebRTC Legacy VAD, AGC2, Silero VAD, and libebur128 Loudness / True Peak

`[Static Source Audit]` **WebRTC legacy GMM VAD and AGC2**. Pinned [`webrtc_vad.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/common_audio/vad/include/webrtc_vad.h) implements a 6-band GMM classifier (distinct from newer neural probability heads inside APM). It accepts mono signed `int16` strictly at rates and lengths validated by `WebRtcVad_ValidRateAndFrameLength` (`8, 16, 32, 48` kHz × `10, 20, 30` ms); normalized `[-1, 1]` floats must be scaled, rounded, and saturated before conversion, and logs must state whether VAD taps raw mic `0` or beamformer output.

[`gain_controller2.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/gain_controller2.h) and `agc2/` combine fixed digital gain, adaptive speech-level estimation, and lookahead limiting. Keep digital gain separate from pre-ADC analog PGA volume changes (which alter the acoustic echo path seen by AEC) and compare background noise floors at matched output speech loudness.

`[Static Source Audit]` **Silero VAD chunk sizes and recurrent state**. In pinned [`snakers4/silero-vad`](https://github.com/snakers4/silero-vad/blob/60b7ffa243625ebdc1070275a29f18c87843786a/src/silero_vad/utils_vad.py) (MIT code; verify checkpoints separately), `OnnxWrapper` requires exact `32` ms chunks: `512` samples at `16` kHz or `256` samples at `8` kHz. Bind its recurrent LSTM state 1-to-1 per stream—never resetting per chunk or sharing across concurrent streams. Bandlimit and resample `48` kHz streams properly rather than relying on strided decimation, and accumulate `10` ms driver callbacks into `512`-sample chunks with explicit timestamp attribution.

`[Verified Run]` **`libebur128` integrated loudness and inter-sample true peaks**. Pinned `libebur128` `1.2.6` (MIT, [`ebur128/ebur128.h`](https://github.com/jiixyj/libebur128/blob/67b33abe1558160ed76ada1322329b0e9e058b02/ebur128/ebur128.h)) implements [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I). Broadcast delivery targets in [EBU R 128-2023](https://tech.ebu.ch/docs/r/r128.pdf) (`-23` LUFS, `-1` dBTP) should not be copied blindly as telephony or ASR AGC setpoints. Note that `ebur128_add_frames_*` counts frames *per channel*, and raw 4-mic array signals must not use default surround speaker maps—configure single enhanced outputs explicitly as `CENTER`.

Our native C probe ([`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json)) verifies three edge cases:

1. **Amplitude scaling and state parity**: A `48` kHz, `10` s, `1` kHz mono sine at amplitudes `0.1` and `0.05` measures `-23.00360` and `-29.02420` LUFS—differing by `-6.020599913` LU (exact $20\log_{10} 0.5$) with `0` LU discrepancy between whole-buffer and `127`-frame streaming. Digital silence returns `-inf`, which must be logged as `null` with reason `negative_infinity_no_gated_energy` rather than clamped to `0` LUFS.
2. **Inter-sample true-peak construction**: A `48` kHz, `10` s, `12` kHz mono sine at phase $\pi/4$ and amplitude `0.95` (with `100` ms raised-cosine tapers at both ends) has constant interior sample magnitude $0.95/\sqrt{2} = 0.6717514421$ (`-3.45583` dBFS) versus continuous crest `0.95` (`-0.44553` dBFS). `libebur128`'s 49-tap, 4× polyphase interpolator ([`ebur128.c` lines 119–174](https://github.com/jiixyj/libebur128/blob/67b33abe1558160ed76ada1322329b0e9e058b02/ebur128/ebur128.c#L119-L174)) returns sample peak `0.671751442206` and true-peak estimate `0.946371197701` (`-0.47877` dBTP, `+2.97706` dB above sample peak), matching bit-for-bit across `127`-frame chunks.
3. **Untapered onset overshoot**: Removing the `100` ms fade-in drives the same 49-tap FIR to an initial transient of `≈ 0.96139`, exceeding the steady analytical crest `0.95`.

<a id="rnnoise-stream-contract"></a>

### 2.3 Lightweight Streaming Denoisers: RNNoise, DeepFilterNet, and FastEnhancer

`[Static Source Audit]` / `[Verified Run]` Three widely deployed lightweight denoisers illustrate recurring streaming interface pitfalls:

- **RNNoise (unnormalized float amplitude and framing)**: Pinned `xiph/rnnoise` (BSD-3-Clause, [`src/denoise.h`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/src/denoise.h)) steps by `480` samples (`10` ms at `48` kHz, `960`-sample window; query `rnnoise_get_frame_size()`). Crucially, [`examples/rnnoise_demo.c`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/examples/rnnoise_demo.c) casts raw signed `short` samples straight to `float` **without dividing by `32768`**, so `[-1, 1]` PortAudio pipelines must multiply by `32768.0f` on entry and rescale/clamp on exit. The demo also primes frame `0` without writing output and drops trailing partial frames (`1440` samples emit `960`), and [`include/rnnoise.h`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/include/rnnoise.h) requires any custom `RNNModel` and backing buffer to outlive every referencing `DenoiseState`.
- **DeepFilterNet (LADSPA blocking waits, axis bug, and callback counting)**: Pinned [`Rikorose/DeepFilterNet`](https://github.com/Rikorose/DeepFilterNet/tree/d375b2d8309e0935d165700c91da9de862a99c31/ladspa) (Apache-2.0 / MIT, `48` kHz) still incurs a `20` ms minimum STFT delay at zero lookahead. Auditing [`ladspa/src/lib.rs`](https://github.com/Rikorose/DeepFilterNet/blob/d375b2d8309e0935d165700c91da9de862a99c31/ladspa/src/lib.rs#L213-L224) uncovers three runtime boundaries: (1) `run()` locks shared queues and calls `thread::sleep` when outputs lag—violating hard real-time callback rules—and triggers `panic!` if `proc_delay` reaches `1` s of samples; (2) lines `461–479` run `o_q.iter_mut().take(self.frame_size)` over per-channel queues, popping only **1 sample per channel** while subtracting a full `frame_size` from `proc_delay` (an independent 2-channel Python queue trace confirms `959` samples remain per channel while `proc_delay` drops from `960` to `480`); and (3) lines `461–488` test `t_proc_change > 10 * sr / frame_size` (`1000` at `48` kHz / `480` hop) while incrementing **once per host callback** rather than accumulating `sample_count`, making elapsed audio through callback `1002` vary sharply with host quantum:

| Fixed Host Callback Block (`sample_count`) | Audio Advanced Over 1000 Callbacks (s) | Audio Advanced from `0` Through Callback 1002 (s) |
|---:|---:|---:|
| 128 | 2.666667 | 2.672000 |
| 480 | 10.000000 | 10.020000 |
| 1024 | 21.333333 | 21.376000 |

- **FastEnhancer (explicit streaming caches and RTF padding bias)**: Pinned [`aask1357/fastenhancer`](https://github.com/aask1357/fastenhancer/blob/f85223bd546b27f39dc0744e0310dcd246f750a4/scripts/test_onnx.py) (MIT, [ICASSP 2026 `PaperNum=3646`](https://www.cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=3646&bare=1)) threads `wav_in`, STFT/iSTFT caches, and `cache_in_*` explicitly across chunks. Default inference uses `16` kHz, `n_fft = 512`, and `hop_size = 256`; verify causal vs. `noncausal` configs before porting. In [`test_onnx.py` lines 42–51](https://github.com/aask1357/fastenhancer/blob/f85223bd546b27f39dc0744e0310dcd246f750a4/scripts/test_onnx.py#L42-L51), the printed RTF denominator includes zero-padded tail flush hops: a `1000`-sample clip runs `5` hops (`1280`-sample denominator), reporting `0.125` on `10` ms mocked time versus true source-duration RTF $0.01 / (1000 / 16000) = 0.16$ (see [Chapter 10 §10.4](../../../../chapters_en/10_engineering-practice.md#sec-10-4)). FastEnhancer has no playback reference and is neither an AEC nor a WPE module.

---

## 3. Embedded Fixed-Point, Edge Inference, and Dedicated Array DSP (CMSIS-DSP / TFLite Micro / ONNX Runtime / XMOS / ESP-SR)

Moving onto microcontrollers, dedicated audio DSPs, or edge accelerators brings rounding modes, buffer alignment, static arena budgets, and silicon-tied licenses to the foreground.

### 3.1 Fixed-Point and Block Floating-Point Kernels: CMSIS-DSP `Q15` FIR and `lib_xcore_math`

`[Verified Run]` **ARM CMSIS-DSP `Q15` FIR**. Pinned [`arm_fir_q15.c`](https://github.com/ARM-software/CMSIS-DSP/blob/83a2d7bc98c81b4bbe4a6f48b1f2ecf179868a0b/Source/FilteringFunctions/arm_fir_q15.c) and [`arm_fir_init_q15.c`](https://github.com/ARM-software/CMSIS-DSP/blob/83a2d7bc98c81b4bbe4a6f48b1f2ecf179868a0b/Source/FilteringFunctions/arm_fir_init_q15.c) (Apache-2.0) accumulate `1.15` products into a 64-bit `q63_t` register, right-shift arithmetically by `15` (floor truncation), and saturate to `[-32768, 32767]`. Because our teaching `q15_dot` uses round-to-nearest-even, specifying `"Q15"` alone never pins bit-exact behavior:

- **Tap and state-buffer rules**: `arm_fir_init_q15` requires an even `numTaps >= 4` with coefficients stored in **time-reversed order**. Required `pState` size is `numTaps + blockSize - 1` under scalar C, `numTaps + blockSize` when `ARM_MATH_LOOPUNROLL` is enabled, and `8`-tap zero-padded multiples under Helium MVE.
- **Executed scalar C11 check**: Compiling both unmodified C translation units (summarized in §6) on causal response `[0.5, 0.5, 0, 0]` and input `[1, 0, -1, 0, 1]` yields `[0, 0, -1, -1, 0]` (`+0.5` LSB truncates to `0`, `-0.5` LSB floors to `-1`), while confirming `-32768 × -32768` saturation to `32767` and exact parity between whole-buffer and `2+1+4` chunking.

`[Static Source Audit]` **`lib_xcore_math` block floating-point (BFP)**. Pinned `lib_voice`'s [`lib_build_info.cmake`](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/lib_build_info.cmake) binds `lib_xcore_math` `v3.0.0` (XMOS Public Licence v1, XTC Tools `15.3.1`). BFP pairs an integer mantissa vector with a shared exponent—for example, `[-16384, 8192]` with exponent `-15` equals `[-0.5, 0.25]`—while bit headroom tracks available left shifts before overflow against right-shift precision loss. Audits must separate portable `src/arch/ref/` C from XS3 assembly paths, FFT twiddle-table options, and real xCORE cycle profiling.

### 3.2 Dedicated Array DSP and Firmware Frameworks: XMOS `lib_voice`, SOF, and ESP-SR

`[Static Source Audit]` **XMOS `lib_voice` firmware pipeline**. `xmos/fwk_voice` migrated to [`xmos/lib_voice`](https://github.com/xmos/lib_voice) `v1.1.0` (XMOS Public Licence v1, restricting commercial deployment to XMOS silicon), organizing modules under `aec/`, `adec/`, `ic/`, `vnr/`, `ns/`, `agc/`, and `stage1/`:

- **Post-silence hold applies strictly to the `ALT` branch**: Pinned [`stage1.h`](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/api/stage1/stage1.h) defaults to `ALT_ARCH_MODE = 0`. Only when `ALT` mode is enabled does [`stage1.c` line 49](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/src/stage1/stage1.c#L49) compare against $16000 \times 3 / 240 = 200$ frames using strict `count > limit` before incrementing—keeping AEC active across **201** consecutive inactive reference frames and bypassing only on frame **202**.
- **Hop vs. window and inter-stage metadata**: `ic_defines.h` sets `IC_FRAME_ADVANCE = 240` (`15` ms hop) and `IC_FRAME_LENGTH = 512` (`32` ms window). VNR, AEC residual, and gain states travel alongside PCM across stages, so extracting NS or AGC standalone requires reconstructing upstream metadata contracts.

`[Static Source Audit]` **Sound Open Firmware (SOF) TDFB and SRC**. Predominantly BSD-3-Clause with per-file notices in `LICENCE`, SOF implements fixed offline-designed time-domain filter-and-sum beamforming in [`src/audio/tdfb/tdfb_generic.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_generic.c)—distinct from online covariance-adaptive MVDR. Meanwhile, [`src/audio/src/`](https://github.com/thesofproject/sof/tree/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/src) implements firmware Sample Rate Conversion widgets whose inclusion alters group delay and band edges.

Chapter 5's [`audit_sof_tdfb_design.py`](../../ch05/examples/audit_sof_tdfb_design.py) and [`sof_tdfb_design_current.json`](../../ch05/reports/sof_tdfb_design_current.json) document three static discrepancies in offline design script `sof_bf_design.m`: normalized `sinc` argument convention, WNG denominator variable mismatch, and an azimuth-sweep loop that re-initializes `nmi` on every iteration. Deploying from ideal weights to S16/S24/S32 DSP output requires separate verification of quantization, saturation, and output bitmasks (see [Spatial Processing §5.1](01_spatial_and_tracking.md#sec-5-1)).

`[Static Source Audit]` **Espressif ESP-SR embedded array interface**. Pinned [ESP-SR](https://github.com/espressif/esp-sr/tree/76581015af7075681814627a5bb03d2f3f328f8a) `v2.5.5` targets 2–8 mic arrays on ESP32-P4/S31; public headers carry Apache-2.0 while the prebuilt static library `libesp_audio_processor.a` follows Espressif's root license.

Verify three interface rules when wiring ESP-SR: each `128`-sample (`8` ms at `16` kHz) block requires channel-contiguous **planar** layout rather than interleaved PCM; azimuth runs counterclockwise $0\text{--}350^\circ$ from $+x$ in $10^\circ$ steps ($\theta = 90^\circ - \varphi$ relative to this book's broadside angle); and `VAD = 0` freezes covariance updates while returning the stale previous angle (`-1` on error), requiring gating before downstream trackers (details in [Spatial Processing](01_spatial_and_tracking.md#dp-rtf-espsr)).

<a id="faster-enhancer-runtime"></a>

### 3.3 Edge Inference Runtimes: CMSIS-NN, TFLite Micro, ONNX Runtime, and faster-enhancer.c

`[Static Source Audit]` **MCU neural kernels (CMSIS-NN and TFLite Micro)**. `ARM-software/CMSIS-NN` (Apache-2.0) provides Cortex-M `int8`/`int16` kernels aligned with TensorFlow Lite Micro (TFLM) reference quantization; deployments must pin STFT, mel, and log front-end fixed-point scaling alongside scratch RAM bytes.

[`tensorflow/tflite-micro`](https://github.com/tensorflow/tflite-micro/blob/9f638f18154dff868e7053572f089be845b2fbdf/tensorflow/lite/micro/docs/memory_management.md) (Apache-2.0) operates inside a caller-allocated `tensor_arena` partitioned into reusable `head` buffers, temporary scratch space, and persistent `tail` state. Flatbuffer `.tflite` file size never bounds runtime arena SRAM, and DMA audio rings or RTOS stacks usually sit outside the arena—profile high-water marks via `RecordingMicroInterpreter` and test explicit failure on undersized arenas.

`[Static Source Audit]` **ONNX Runtime threading and I/O Binding**. Pinned [`microsoft/onnxruntime`](https://github.com/microsoft/onnxruntime/blob/48795e0281bcaa6b3b63b28af5e078b4c41e995f/include/onnxruntime/core/session/onnxruntime_c_api.h) (MIT) separates operator-level `intra_op_num_threads` from inter-op parallelism in its [threading guide](https://onnxruntime.ai/docs/performance/tune-performance/threading.html); multi-session pipelines must measure thread contention and spin-wait power. On GPU/NPU execution providers, [I/O Binding](https://onnxruntime.ai/docs/performance/tune-performance/iobinding.html) keeps recurrent streaming caches device-resident across frames under five key C API contracts:

| C API Entry Point | Bound Objects to Verify | Mandatory Preconditions |
|---|---|---|
| `CreateIoBinding`, `BindInput` | Input tensor name, `OrtValue`, `OrtMemoryInfo` | Exact `dtype`, shape, and device match; caller buffer must outlive `RunWithBinding` |
| `BindOutput` | Pre-allocated fixed-shape output `OrtValue` | Output shape must fit pre-allocated capacity; never mistake stale buffer contents for fresh output |
| `BindOutputToDevice` | `OrtMemoryInfo` for dynamic-shape outputs | Delegates device allocation to ORT; does not guarantee zero per-frame allocation |
| `RunWithBinding` | Bound inputs/outputs and `OrtRunOptions` | Log active EP, silent CPU-fallback nodes, and cross-frame state rollover |
| `SynchronizeBoundInputs`, `SynchronizeBoundOutputs` | Stream/queue synchronization barriers | Header notes backend-dependent behavior (no-op on some EPs); never treat as universal GPU timers |

`[Static Source Audit]` **Custom quantized C runtime: `faster-enhancer.c`**. Kim's [2026-07-28 preprint](https://arxiv.org/html/2607.25350v1) and independent MIT port [`kdrkdrkdr/faster-enhancer.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/tree/7d78dab11bca854fb200426c621a96d7b37a2983) target the `48` kHz `FastEnhancer-Medium` configuration without affiliation to FastEnhancer's original authors (our sparse checkout excludes weights and audio). It replaces generic graph engines with fixed-shape C11/SIMD kernels:

- **Overflow-safe `int8` bounds and single-instance scope**: Clamping activations to symmetric `[-127, 127]` guarantees $2 \times 127^2 = 32258 < 32767$ (`INT16_MAX`) for pairwise multiply-adds while keeping cross-stage state in `fp16`. Step size is `320` samples (`6.67` ms at `48` kHz) with `704`-sample (`14.67` ms) STFT OLA delay, implemented on one single-threaded global instance with no scalar C fallback.
- **Object lifetime and deadline-paced timing**: Auditing [`include/fe.h`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/include/fe.h#L45-L67), [`src/fe_pipeline.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/src/fe_pipeline.c#L71-L108), and [`tests/fe_run_file.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/tests/fe_run_file.c#L271-L309) confirms: (1) float weights/biases alias pointers directly into the caller's raw weight blob, which must outlive `fe_free()`, while calling `fe_run()` before `fe_init()` leaves stale output bytes untouched and swapping models requires `fe_free()` first; (2) `fe_init()` runs `128` silent warmup frames before zeroing streaming state, and resident RAM must include the live raw blob; and (3) paced-mode `elapsed / audio_s` includes inter-frame sleep waits (`≈ 1.0` even when compute is fast) and must be kept separate from per-frame service times `ft[t]` and their tail quantiles.

---

## 4. Objective Evaluation, Latency Budgets, and Local Hardware Archive (PESQ/ViSQOL/STOI/DNSMOS/AECMOS & MacBook Air)

Every objective audio metric embeds strict sample-rate, mono-downmix, silence-gating, and time-alignment assumptions. Treating perceptual scores as proxies for hardware latency or downstream word accuracy is a recurring source of regression blind spots.

### 4.1 Speech Quality and Intelligibility Interfaces: PESQ/POLQA, ViSQOL, pystoi, DNSMOS, and AECMOS

The table below compares input contracts and blind spots across five mainstream evaluation suites (standards context in [Chapter 10 §10.5](../../../../chapters_en/10_engineering-practice.md#sec-10-5)):

| Scoring Tool | Reference Mode & Badge | Sample Rate & Channel Contract | Key Interface Boundaries & Common Pitfalls |
|---|---|---|---|
| PESQ (P.862) / POLQA (P.863) | Intrusive · `[Paper Index]` | Narrowband to fullband, mono | ITU-T formally withdrew P.862 on 2024-01-05; new compliance reports should use P.863. Built-in time alignment masks fixed buffering shifts and cannot replace loopback latency tests |
| [ViSQOL v3](https://github.com/google/visqol/blob/38d0b0163e441047d4429bf07ad09e5b9031d02c/README.md) | Intrusive · `[Static Source Audit]` | `audio` 48 kHz / `speech` 16 kHz, downmixed to mono | `model/` includes `.tflite` and `.txt` LIBSVM weights; Bazel pulls TensorFlow 2.11. [QoMEX 2020](https://arxiv.org/pdf/2004.09584) recommends `3–10` s clips and applies patch realignment; corroborate with WER and listening tests |
| [`pystoi`](https://github.com/mpariente/pystoi/blob/74872b000753a7a42ff51aa0868af8c82c7f9053/pystoi/stoi.py) `0.4.1` | Intrusive · `[Verified Run]` | Equal-length 1D, internally resampled to `10` kHz | Report `STOI` and `ESTOI` separately; `< 30` active frames return failure sentinel `1e-5`; long all-zero clips return finite values silently (table below) |
| [DNSMOS](https://github.com/microsoft/DNS-Challenge/tree/591184a9fcb2cbdec02520fed81a32bbbf9d73ff/DNSMOS) | Non-intrusive · `[Static Source Audit]` | `16` kHz mono ONNX | Separate P.808, P.835 (`SIG/BAK/OVRL`), and personalized `pDNSMOS`; retain failed files in corpus denominators |
| [AECMOS](https://github.com/microsoft/AEC-Challenge/blob/6c633d0a9d2a143a0e364899b91b06f127315b18/AECMOS/AECMOS_local/aecmos.py#L60-L81) | 3-stream · `[Static Source Audit]` | `librosa.load` silently downmixes to mono and resamples | Truncates streams to common min length and **scores only the first `20` s**; Interspeech 2021 / ICASSP 2022 sets require synchronized pre-slicing on the original timeline |

`[Verified Run]` **`pystoi` exceptions, sentinels, and all-zero degeneracy**. Executing 12 calls to unmodified `pystoi.stoi` in an isolated SciPy environment (`10` kHz `float64` equal-length self-comparisons, logged in [`industrial_upstream_interfaces.json`](../../ch10/reports/industrial_upstream_interfaces.json)) exposes three distinct all-zero regimes:

| All-Zero Input Length | Standard `STOI` Output | `ESTOI` Output | Required Harness Handling |
|---|---|---|---|
| `256` samples | `AxisError` exception | `AxisError` exception | Retain failure in corpus denominator; never drop silently |
| `1024` samples | `RuntimeWarning` + `1e-5` sentinel | `RuntimeWarning` + `1e-5` sentinel | Trap sentinel explicitly; never average as low intelligibility |
| `10000` samples | Finite `0.0` (no warning) | Seed-dependent finite float (no warning) | Flag `finite_zero_energy_invalid`; exclude from valid means |

Because `ESTOI`'s `row_col_normalize` injects machine-epsilon random jitter, `10000`-sample all-zero self-comparisons return `0.00856519` and `-0.000209994` under different global RNG seeds, whereas non-degenerate Gaussian noise returns exact `1.0` in both modes.

<a id="meeting-scoring-audit"></a>

### 4.2 Multi-Talker Meeting Scoring and Native C++ Word-Edit Kernels (CHiME-8 / MeetEval)

`[Verified Run]` / `[Static Source Audit]` Pinned [`chimechallenge/chime-utils`](https://github.com/chimechallenge/chime-utils/blob/152882404f572d40769ef02bf91c5a9a9cfc9c78/README.md#scoring) (MIT) and [`fgnt/meeteval`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/wer/di_cp.py) (MIT) standardize `SegLST` manifests (`session_id`, `speaker`, `start_time`, `end_time`, `words`). Both the [MeetEval v3 paper](https://arxiv.org/pdf/2307.11394) and its [2025 follow-up](https://arxiv.org/html/2508.02112v1) draw sharp metric boundaries:

- **Metric selection and CSS slot traps**: Canonical book definitions for multi-talker WER live in [Chapter 10 §10.5 Eq. (10-21)](../../../../chapters_en/10_engineering-practice.md#sec-10-5). `cpWER` searches for one global bijection between reference speakers and hypothesis streams; `ORC-WER` assigns intact reference utterances to output streams (splitting reference utterances post-hoc alters the task, see [Chapter 11 E11-16](../../../../chapters_en/11_selection-guide.md#e11-16)); `MIMO-WER` generalizes across multiple input/output streams; and `DI-cpWER` serves as a diagnostic rather than a leaderboard ranking metric. When a 2-slot CSS front end cleanly emits `"a c"` and `"b"` for three talkers, `ORC-WER = 0`, whereas passing those two slots directly to `cpWER` yields `2/3` error.
- **CHiME wrapper control flow**: [`chime_utils/scoring/meeteval.py`](https://github.com/chimechallenge/chime-utils/blob/152882404f572d40769ef02bf91c5a9a9cfc9c78/chime_utils/scoring/meeteval.py) macro-averages scenario WERs rather than pooling word counts micro-wise; under `ignore_missing = False`, a missing file in scenario 0 raises `UnboundLocalError`, whereas a missing file in scenario 1 silently reuses scenario 0's dict; and its normalization loop checks `if words == words`, exiting after one pass. Our [`audit_meeting_scoring_interfaces.py`](../../ch11/examples/audit_meeting_scoring_interfaces.py) preserves these findings plus the missing `cy_levenshtein` Cython extension error verbatim in [`meeting_scoring_interfaces_current.json`](../../ch11/reports/meeting_scoring_interfaces_current.json).

**Missing-session guardrails**. Calling pinned [`apply_multi_file`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/io/seglst.py#L565) directly confirms five session-set boundaries—silent predictions on hard sessions must emit explicit empty hypotheses rather than deleting files to shrink the denominator:

| Session-Set Boundary Condition | Pinned `apply_multi_file` Behavior |
|---|---|
| 10 reference sessions, 1 hypothesis missing (`10%`) | Evaluates all 10 sessions, substituting an empty `SegLST` with a warning |
| 2 reference sessions, 1 hypothesis missing (`50% > 0.1`) | Exceeds default `0.1` missing threshold and raises `ValueError` |
| Hypothesis contains extra session absent from reference | Raises exception by default |
| Same extra hypothesis session with explicit `partial=True` | Evaluates reference intersection and logs a warning listing dropped IDs |
| Empty reference session set | Raises exception |

<a id="meeting-kernel-contracts"></a>

#### 13-Case Deterministic Contract for Native C++ levenshtein.h

`[Verified Run]` Pinned [`levenshtein.h::overlaps`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/matching/levenshtein.h#L94) evaluates two strict inequalities (`a_begin < b_end && b_begin < a_end`): abutting positive intervals (`[0, 1]` vs. `[1, 2]`) do not overlap, whereas an interior zero-duration point hypothesis (`[1.5, 1.5]` inside `[0, 3]`) does. Meanwhile, [`time_constrained.py`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/wer/time_constrained.py#L75-L102) allocates reference intervals proportionally to character counts and collapses hypothesis words to midpoints (for `"abc b"` over `0–4` s: refs `[0, 3]`, `[3, 4]` and point hyps `1.5`, `3.5`) so hypotheses cannot inflate spans to game matches (complementing [Chapter 11 E11-17](../../../../chapters_en/11_selection-guide.md#e11-17)).

[`audit_meeting_kernel_contracts.py`](../../ch11/examples/audit_meeting_kernel_contracts.py) `#include`s unmodified `levenshtein.h` and executes 13 deterministic unit-cost cases in a temporary build directory, archived in [`meeting_kernel_contracts_current.json`](../../ch11/reports/meeting_kernel_contracts_current.json):

| Pre-Tokenized Input & Interval Relationship | Standard Errors | Time-Constrained Errors |
|---|---:|---:|
| Identical word, disjoint intervals | 0 | 2 |
| Identical word, abutting endpoints (`[0, 1]` vs. `[1, 2]`) | 0 | 2 |
| Identical word, strictly positive overlap | 0 | 0 |
| Distinct words, strictly positive overlap | 1 | 1 |
| Distinct words, disjoint intervals | 1 | 2 |
| Empty reference, 2-word hypothesis | 2 | 2 |
| 2-word reference, empty hypothesis | 2 | 2 |
| Both empty | 0 | 0 |
| Identical 2 words, both intervals disjoint | 0 | 4 |
| Identical word, ref `[0, 3]`, interior point hyp `1.5` | 0 | 0 |
| Identical word, ref `[0, 3]`, left-endpoint point hyp `0` | 0 | 2 |
| Identical word, ref `[0, 3]`, right-endpoint point hyp `3` | 0 | 2 |
| Identical 2 words, ref `[0, 3]`, `[3, 4]`, midpoint hyps `1.5`, `3.5` | 0 | 0 |

Re-run offline (printing JSON to `stdout` by default, or writing the current report under `--report`):

```bash
.venv/bin/python -B -m codes.chapters.ch11.examples.audit_meeting_kernel_contracts \
  --report codes/chapters/ch11/reports/meeting_kernel_contracts_current.json
```

### 4.3 Block-Size Decoupling, Latency Budgets, and MacBook Air Hardware Latency Archive

**Heterogeneous block decoupling and budget exercises**. Mismatched stage hops never require waiting for their least common multiple: at `16` kHz, a `10` ms capture block (`160`), `15` ms DSP hop (`240`), and `32` ms VAD block (`512`) have LCM `7680` samples (`480` ms). Streaming ring queues invoke each consumer immediately upon accumulating its required hop while tagging half-open sample intervals cleanly (byte, queueing, VAD pre-roll, and binomial risk exercises live in [Chapter 10 §10.4.3](../../../../chapters_en/10_engineering-practice.md#sec-10-4-3), [§10.8](../../../../chapters_en/10_engineering-practice.md#sec-10-8), and [Exercises and Audio Experiments](05_exercises_and_audio.md)).

`[External Dataset]` **MacBook Air built-in audio latency hardware archive**. Grounding software latency budgets on physical silicon, [`ch10/examples/macbook_audio_latency/`](../../README_EN.md#macbook-audio-latency) archives verbatim C probe source, callback logs, and SHA-256 digests recorded on 2026-11-12 on a MacBook Air (`Mac17,3`, macOS `26.6.1`, Core Audio / PortAudio `19.7.0-devel`, `48` kHz duplex with 1 built-in mic and 2 built-in speaker channels). Using a `20` ms `900–4500` Hz sweep and normalized cross-correlation (NCC; null-output max `0.109`, active min `0.659`):

| Measurement Mode & Condition | Valid Trials | Acoustic Loopback Median (Within-Stream Range) | Callback Timestamp Median | Key Engineering Observation |
|---|---:|---:|---:|---|
| `128`-sample duplex acoustic loopback | 20 | `106.31` ms (`106.31–106.31` ms) | — | Stable within stream; a separate `128`-sample open measured `105.60` ms |
| `480`-sample duplex acoustic loopback | 20 | `115.73` ms (`115.73–115.73` ms) | — | Increasing block size from `2.67` to `10` ms raised total median by `9.42` ms |
| Same-stream relay: `+60` ms buffer | 16 | `165.60` ms (between two captures) | `73.58` ms (ADC→DAC) | Includes one extra speaker-to-mic acoustic pass plus host buffering |
| Same-stream relay: `+100` ms buffer | 16 | `205.60` ms (between two captures) | `113.58` ms (ADC→DAC) | Paired delta `40.00–40.02` ms (`40.00` ms by timestamp); `0` flags across `15,314` callbacks |

These measurements cover only short-duration single-mic load on one machine and do not extrapolate to multi-mic sync or production stress tail latency. Full methodology, read-only digest checks (`shasum -a 256 -c sha256.txt && python3 verify_timestamps.py`), and re-run instructions are documented in the [MacBook Air Audio Latency Study](../../README_EN.md#macbook-audio-latency).

---

<a id="distributed-network-deployment"></a>

## 5. Distributed Wireless Arrays and Clock-Synchronization Deployment

Wireless Acoustic Sensor Networks (WASNs) add three deployment constraints atop single-device arrays: what compressed signals nodes exchange, when local versus broadcast filters update, and how asynchronous crystal clocks map onto a shared sample timeline. See [Chapter 13](../../../../chapters_en/13_distributed-enhancement.md) for derivations, [Frontier Topics](06_frontier_and_verification.md#ch13-distributed) for algorithmic source audits, and [Source Reproduction §5.2](04_source_reproduction.md#distributed-reproduction) for helper verification.

### 5.1 DANSE and `WOLA_DANSE1.m` Cooperation Contracts and Topology / Low-Rank Extensions

`[Static Source Audit]` / `[Paper Index]` Align notation first when reading Bertrand & Moonen's 2010 two-part IEEE TSP papers ([Part I: Sequential Updating](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf) and [Part II: Simultaneous & Asynchronous Updating](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)):

| Physical Quantity | DANSE Part I / II Notation | This Book (Chapter 13) |
|---|---|---|
| Number of sensor nodes | $J$ | $U$ |
| Compressed broadcast dimension per node | $K$ | $Q$ |
| Shared latent target source dimension | $Q$ | $S$ |

Sequential convergence requires exact nonsingular second-order statistics and full-rank target transforms $\mathbf B_u$, broadcasting linear combinations of raw local observations only (never re-broadcasting fused remote signals). Simultaneous $rS\text{-DANSE}^+$ requires diminishing step sizes $\alpha_i \to 0$ with $\sum \alpha_i = \infty$, so constant `0.5 / 0.7` mixing is an empirical relaxation; parameter-asynchronous updating still requires underlying sample clock synchronization.

Auditing pinned [`WOLA_DANSE1.m` v1.4](https://github.com/AlexanderBertrandLab/Old_Code/blob/a24b73fcd2dc028659535d07bb08068b06108616/WOLA_DANSE1.m) and [`upstream_distributed_contracts_current.json`](../../ch13/reports/upstream_distributed_contracts_current.json) yields four control-flow contracts:

- **Default vs. paper config**: `fs` has no default; defaults set `L = 512 * fs / 16000`, `mu = 1`, `alpha = 0.7`, and simultaneous mode enabled—differing from the [IWAENC 2010 paper](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf) (`32` kHz, `mu = 5`, `alpha = 0.5`).
- **Two-frame broadcast lag**: Each frame broadcasts current `Wext`, smooths toward the old target, and only then computes the new target, so new targets affect transmitted streams two broadcast frames later.
- **Token scope and framing**: Sequential token mode gates only external broadcast target updates while `Wint` updates every frame; symmetric `hann` omits point-wise COLA normalization and tail draining.
- **Inversion and EVD**: Unloaded `inv()` and standard `eig()` are used rather than noise-whitened GEVD.

Six major extensions address scalability, low-rank statistics, and clock drift under explicit preconditions:

| Extension & Primary Reference | Core Modification | Validity Preconditions & Deployment Boundaries |
|---|---|---|
| [TI-DANSE](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf) (TSIPN 2017) | Sums gauge-normalized $\mathbf P_u = \mathbf W_{uu}\mathbf G_u^{-1}$ along a tree and subtracts self-contribution (local dim $M_u + Q$) | Requires connected tree, invertible $\mathbf G_u$, and same-sample exact summation; separate output optimality from parameter convergence |
| [GEVD-DANSE](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf) (TSP 2016) | Applies noise-metric GEVD on $(\mathbf R_{yy}, \mathbf R_{nn})$ with rank truncation and gain $1 - 1/\lambda$ | Retaining rank $< S$ converges to centralized low-rank GEVD-MWF rather than full-rank LMMSE |
| [TI-GEVD-DANSE](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf) (EUSIPCO 2024) | Combines local GEVD inside tree fusion with shared coordinate gauge normalization | Identical gauge must transform covariances and filters together; our whitening uses the 2016 $\lambda - 1$ formula |
| [TI-DANSE+](https://arxiv.org/html/2506.02797v2) (2025/2026 preprint) | Updating root retains per-neighbor branch partial sums and resets SCMs across broadcast epochs | Invertible compressor gauge changes transform old SCMs per [Chapter 13 E13-18](../../../../chapters_en/13_distributed-enhancement.md#e13-18); otherwise reset history |
| [SRO-DANSE](https://arxiv.org/html/2211.02489v2) (OJSP 2023) | Estimates SRO via coherence drift, tracks fractional phase + integer slips, and uses convolutive WOLA | Assumes stationary nodes/sources and constant SRO; convolutive WOLA still incurs analysis framing delay |
| [DWACD](https://ris.uni-paderborn.de/download/33807/48990/gburrek_icassp22.pdf) (ICASSP 2022) | Tracks crystal SRO under moving talkers across locally stationary active windows | Separates acoustic ToF / startup offset (STO) from steady crystal rate offset (SRO) |

### 5.2 Network Clocking Protocols (RTP / RFC 7273 / PTP / Dante) and Payload Budgets

`[Paper Index]` **Network timestamp layers and hardware sync boundaries**. Coherent multi-node pipelines must separate NIC arrival time, first-sample ADC timestamp, and scheduled playout time:

- **RTP and RTCP ([RFC 3550 §§5.1, 6.4.1](https://www.rfc-editor.org/rfc/rfc3550.html#section-5.1))**: RTP sequence numbers increment per packet while media timestamps start at a random offset—never subtract raw RTP timestamps across nodes without RTCP Sender Report `(NTP, RTP)` mappings. Interarrival jitter measures network queueing jitter rather than ADC ppm, and sequence gaps need payload/timestamp inspection to recover exact lost samples.
- **Dual-clock separation ([RFC 7273 §§4–6](https://www.rfc-editor.org/rfc/rfc7273.html))**: Protocols distinguish reference clock `ts-refclk` from media sample clock `mediaclk`. Disciplining an OS wall clock via PTP/IEEE 1588 never proves an asynchronous USB/I2S ADC crystal is hardware-locked to that grandmaster.
- **Dante / AES67 boundaries**: Audinate's [Clock Sync](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/clock_synchronization.htm) and [Latency](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/latency.htm) docs describe PTPv1 (plus PTPv2 when AES67/RTP is enabled), hardware PLLs/word clock, and deterministic `max(tx, rx)` receive latency on dedicated silicon—guarantees that do not transfer to Dante Virtual Soundcard host clocks or commodity Wi-Fi UDP links.

**SRO drift timescales, packet replays, and payload budgets**. At `16` kHz and `100` ppm drift, clocks slip by `1.6` samples/s—accumulating `1` full sample every **`0.625` s**, whereas `1` full `512`-sample hop takes `320` s (never treat `320` s as a negligible-drift window). Three-phone LibriWASN recordings and DUST inter-site UDP deadline replays are archived in [`dwacd_libriwasn.json`](../../ch13/reports/dwacd_libriwasn.json) and [`dust_and_local_udp.json`](../../ch13/reports/dust_and_local_udp.json).

Budget pure payloads first before adding framing headers (baseline: $U = 4$ nodes, $M_u = 3$ mics/node, $Q = 1$ compressed channel, `16` kHz PCM16; derivations in [E13-09](../../../../chapters_en/13_distributed-enhancement.md#e13-09) and [E13-16](../../../../chapters_en/13_distributed-enhancement.md#e13-16)):

| Transport Format & Topology | Active Streams / Edges | Theoretical Rate | Key Engineering Overhead & Constraints |
|---|---:|---:|---|
| Single node raw 3-mic vs. compressed 1-ch PCM16 | 3 / 1 | `768` / `256` kbit/s | Switching to `float32` doubles payload bitrate |
| 4-node pairwise unicast (PCM16) | $U(U-1) = 12$ | `3.072` Mbit/s | Scales quadratically ($U^2$), saturating shared wireless channels |
| 4-node true broadcast/multicast (PCM16) | $U = 4$ | `1.024` Mbit/s | Requires link-layer single-transmit multi-receive support |
| 4-node tree fusion directed edges (TI-DANSE) | $2(U-1) = 6$ | `1.536` Mbit/s | Plus $8 Q^2$ B per `complex64` $Q \times Q$ matrix update |
| Single-channel STFT `complex64` (`512` FFT / `256` hop) | 1 | `1.028` Mbit/s | $257 \times 8 \times 62.5 = 128500$ B/s (`4×` raw PCM16 rate) |
| Single-channel `10` ms PCM16 + RTP/UDP/IPv4 | 1 (`100` pkt/s) | `288` kbit/s | `320` B payload + `12` B RTP + `8` B UDP + `20` B IPv4 = `360` B (`+12.5%`), excluding L2/retries |

---

## 6. Industrial Deployment Acceptance Checklist and Cross-Chapter Interface Boundaries

Advancing an open-source prototype to shipping firmware requires separating static source reading, bounded native contract execution, and full-device acoustic and real-time certification.

<a id="industrial-upstream-audit"></a>
<a id="industrial-controlled-contracts"></a>

### 6.1 Summary of Five Pinned Source Contracts and Bounded Native Audits

`[Verified Run]` Using [`audit_industrial_contracts.py`](../../ch10/examples/audit_industrial_contracts.py) and [`audit_industrial_upstream_interfaces.py`](../../ch10/examples/audit_industrial_upstream_interfaces.py), this repository executes bounded C compilation and AST contract checks on pinned upstream checkouts inside isolated temporary directories. Every run verifies `origin`, exact `HEAD`, clean worktree status, and license digests before and after execution, emitting finite JSON into [`industrial_contracts_current.json`](../../ch10/reports/industrial_contracts_current.json) and [`industrial_upstream_interfaces_current.json`](../../ch10/reports/industrial_upstream_interfaces_current.json) while preserving historical initial reports untouched:

| Pinned Upstream Target | Executed Code & Stimuli | Independent Verification Result | Explicit Test Doubles & Unexecuted Scope |
|---|---|---|---|
| CMSIS-DSP `Q15` FIR | 2 unmodified C translation units, 4 taps; half-LSB, `-32768` saturation, asymmetric whole vs. `2+1+4` chunks | Half-LSB yields `[0, 0, -1, -1, 0]`, saturates at `32767`; matches reversed-tap integer convolution | Minimal typedef header & scalar `__SSAT`; zero Cortex-M SIMD/MVE or board cycle counts |
| SpeexDSP Noise Helpers | 4 original C helper bodies + original float `arch.h` macros; 2 bins, rising/falling power & minima rollover | Hard flags `[0, 1]`; noise `[2, 2]→[3, 2]→[2.5, 1.75]`; dual running-minima states verified | Custom C driver; excludes full `preprocess.c`, FFT, and Cohen soft-MCRA/IMCRA |
| WebRTC Legacy VAD Entry | Original rate/frame validator + `Process` router bodies; 4 rates × `10/20/30` ms + 6 invalid inputs | All 12 valid pairs pass; `44.1` kHz, `15` ms, `NULL` handle/audio, uninit, and `0` length return `-1`; 3 calls per rate | 4 `CalcVad*` stubs count calls only; zero GMM classification or speech ROC benchmarks |
| RNNoise Demo Loop | Complete unmodified `rnnoise_demo.c` `main`; `1440, 1457, 479, 0`-sample raw PCM16 | Writes `960, 960, 0, 0` samples (drops first `480` & trailing `17`); passes raw `1000.0f` instead of `1000/32768` | Identity copy stubs for `create/process/destroy`; zero GRU weights or denoising |
| FastEnhancer CLI Wrapper | Unmodified `test_onnx.py::main` AST; `1000, 16000, 256, 1, 0` samples with in-memory sink | `256`-sample hops, continuous cache threading, strips `256` then slices `:length`; `1000`-sample denominator is `1280` | Mocked loader, ORT session, deterministic `0/0.01` s clock, and RAM sink; `0`-length true RTF logged as `null` |

In the Speex check (`beta = 0.25`, `beta_1 = 0.75`), exact equality $0.4 \times 10 = 4$ against minimum `4` leaves flag `0`, whereas minimum `3.99` sets flag `1`; power `1 < 2` then pulls bin 1 down to `1.75` despite the active flag, and running minima advance from `[5, 7]` / tmp `[6, 4]` + `[3, 8]` to `[3, 7]` / `[3, 4]` and rollover `[9, 2]` to `[3, 2]` / `[9, 2]`. In the FastEnhancer wrapper check, `0`-sample input still runs one zero-padded hop printing `0.625`, whereas true source-duration RTF is recorded as `null`.

Re-run offline using `.venv` and portable `$PRA_VENV` (pointing to an isolated SciPy environment for `pystoi`; see [Source Reproduction §1](04_source_reproduction.md) for the companion offline unit-test suite):

```bash
.venv/bin/python -B -m codes.chapters.ch10.examples.audit_industrial_contracts \
  --report codes/chapters/ch10/reports/industrial_contracts_current.json
PYTHONDONTWRITEBYTECODE=1 "$PRA_VENV/bin/python" \
  codes/chapters/ch10/examples/audit_industrial_upstream_interfaces.py \
  --report codes/chapters/ch10/reports/industrial_upstream_interfaces_current.json
```

<a id="industrial-current-interface-contracts"></a>

### 6.2 Current Re-Verification Boundaries, RTF Definitions, and Pre-Release Acceptance Checklist

**Separating pre-checked candidate files from actual compiler inputs**. The four current re-verification reports—[`industrial_contracts_current.json`](../../ch10/reports/industrial_contracts_current.json), [`industrial_upstream_interfaces_current.json`](../../ch10/reports/industrial_upstream_interfaces_current.json), [`industrial_interfaces_current.json`](../../ch10/reports/industrial_interfaces_current.json), and [`stk_delay_current.json`](../../ch10/reports/stk_delay_current.json)—tabulate *pre-checked candidate source files* separately from *actual compiler `.d` inputs*: the three-library C probe pre-checks `137 / 19 / 362` regular files while emitting `104` `.d` dependency files, `149` upstream inputs, `2` generated config headers, and `190` system headers; STK pre-checks `212` members while compiling strictly `2` upstream `.cpp` sources.

Uncompiled symlinks in `libsoxr` and CRLF-differing Win32 `.def` export files in `libsamplerate` are itemized explicitly with exclusion reasons, failing immediately if any `.d` file ever touches an unverified member. Partial sparse-checkout mismatches (such as WebRTC `selection_mismatch`) are likewise logged honestly rather than masked by local helper passes.

**Dual RTF definitions**. Cumulative `rtf` divides total pure processing time across a declared window by total newly arrived source audio duration, reported separately from per-frame `frame_service_rtf` and tail quantiles (P99 / P99.9 / max). Whenever deadline-pacing sleeps enter the numerator, label them explicitly rather than mixing them with compute service ratios.

**Six-point pre-release industrial acceptance checklist** (see [Chapter 10 §10.7](../../../../chapters_en/10_engineering-practice.md#sec-10-7) and [Chapter 11 §11.5](../../../../chapters_en/11_selection-guide.md#sec-11-5) for statistical gates and product selection):

1. **Capture and clock domains**: Pin host API, block size, physical channel map, and hardware clock domains; test cold start, hot-unplugging, XRUN recovery, and multi-hour cross-crystal drift rather than substituting empty sandbox queries or shared-domain built-in codecs.
2. **Reference tap and AEC closed loop**: Verify every system sound traverses the reference tap, prevent unlogged pre-ADC analog PGA jumps after reference tap-off, avoid double OS + in-app AEC stacking, and log linear residual separately from nonlinear post-suppression.
3. **Amplitude scaling and cross-block state**: Reconcile `[-1, 1]` float versus `int16` scaling (RNNoise, WebRTC VAD), verify whole-buffer vs. non-divisor chunk parity, enforce per-session recurrent state isolation, include per-chunk reset failure controls, and drain EOF tails cleanly.
4. **Fixed-point precision and memory high-water marks**: Audit Q15/BFP truncation and saturation under target compiler flags, profile TFLM `tensor_arena` high-water marks, catch silent ONNX Runtime CPU fallbacks, and include live weight blobs in peak resident RAM.
5. **Hardware loopback latency and paced stress**: Verify end-to-end latency with physical acoustic/electrical loopback impulses, run real-time deadline-paced load tests logging missed deadlines, DVFS thermal throttling, and power rather than relying on unpaced average RTF.
6. **Objective scoring and denominator integrity**: Pin model digests, challenge crop rules, text-normalizer idempotence, and `STOI`/`MeetEval` failure sentinels so silent or failed sessions remain in corpus denominators alongside downstream ASR and listening panels.
