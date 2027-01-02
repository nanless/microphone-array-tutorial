🌐 [简体中文](../chapters/10_engineering-practice.md) ｜ **English**

> **Chapter 10 · Engineering Implementation, Evaluation, and Industrial Practice** | [Overview](00_overview.md) | Previous: [Chapter 9](09_source-tracking.md) | Next: [Chapter 11](11_selection-guide.md)

---

## 10. Engineering Implementation, Evaluation, and Industrial Practice

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to the G09 Clinic below (real URGENT 2025 degradation and blind bad-mic healing plus classic SRO/clipping references), open the Pipeline Lab to trigger the "False Green Light" preset, and follow Track 1 straight through `§10.1→§10.7` (skip `[★★ Advanced]` stateful Farrow resampling and `Q1.15` wide-accumulator details on a first pass). **Embedded DSP engineers** can jump straight to [§10.1.1](#sec-10-1-1) (WOLA latency, bus jitter, and lock-free SPSC), [§10.2.1](#sec-10-2-1) (SRO $1.25\ \mathrm s$ countdown and cubic Farrow), [§10.4](#sec-10-4) (edge neural models, W8A16/W8A8 quantization, pure-real ONNX export, and $\mathrm{RTF}_{\mathrm{cpu}}$ deadlines), [§10.5](#sec-10-5) (industrial certification limits, modern metrics, and CI statistical gates), and [§10.7](#sec-10-7) (four-cue dead-mic healing and G14 drone ego-noise).
> - **Three time budgets**: Skim **45 min** (listen to G09/G14 + three real-time killers, edge model budgets, and certification tables) | Deep read **3 h** (work gain tree, CIC widths, Farrow matrix, pure-real state cache, and queue deadlines) | Hands-on **5.5 h** (run `pipeline-lab`, `toy11`, `toy17`, and all 28 exercises).
> - **Cross-chapter handoff**: Picking up the AEC, WPE, separation, and tracking core from [Chapters 6–9](09_source-tracking.md), this chapter moves offline algorithms onto real silicon—closing the three real-time killers, digital audio buses and clock sync, edge neural quantization and deployment, industrial acoustic certification, bookwide evaluation standards, and dead-mic plus ego-noise recovery. [Chapter 11](11_selection-guide.md) next synthesizes every algorithm and engineering constraint into an end-to-end system selection and acceptance guide.

> **Chapter in One Sentence**: Array algorithms that score brilliantly offline often break immediately on real chips under the **three real-time killers (full-window WOLA latency, SRO crystal drift, and wrong stage ordering)**, quantization drift, dead mics, and ego-noise. This chapter unifies hard real-time hardware pipelines, **SRO synchronization (canonical reference)**, edge neural quantization and deployment, **industrial certification and evaluation metrics (canonical reference)**, and live dead-microphone plus ego-noise recovery.

**What You Will Master:**

1. Defuse the three real-time killers. See why symmetric WOLA latency equals full window $N$ via four stacked Hann² ribbons. Compute the $100\ \mathrm{ppm}$ SRO **`1.25 s`** phase-null countdown at $4\ \mathrm{kHz}$ via $t_{\mathrm{null}}=1/(2f\rho_{\mathrm{sro}})$, and hand-calculate the `BF → AEC` beam-switch residual burst.
2. Design full-duplex digital audio buses (PDM/I²S/TDM/A²B/UAC2), lock-free SPSC ring buffers (Acquire/Release with 64-byte alignment), DMA ping-pong double buffering with cache coherency, electro-acoustic gain trees, PDM decimation bit widths, and stateful cubic Farrow resampling.
3. Master edge real-time neural speech enhancement (RNNoise → PercepNet → DeepFilterNet3 → GTCRN → FastEnhancer / `faster-enhancer.c`), W8A16 vs. dynamic W8A8 quantization safeguards, pure-real ONNX explicit-state export, embedded memory/power budgets, and per-frame $\mathrm{RTF}_{\mathrm{cpu}}$ deadline audits.
4. Establish one unified certification and evaluation standard—covering Teams/Zoom, 3GPP TS 26.131/132, ITU-T P.1100–P.1150, ETSI TS 103 224, URGENT 2025, MeetEval (`cpWER / tcpWER / ORC-WER / sa-WER`), and statistical CI gates—plus four-cue dead-mic self-healing and onboard time-varying covariance tracking.

<a id="clinic-g09"></a>

**Listen First, Equations Second (Real Engineering Faults & Bad-Mic Healing Clinic G09)**: Start with four $16\ \mathrm{kHz}$ real recordings in Group `G09` sharing one fixed export gain (`1.5186`). They pair the [URGENT 2025 official multi-distortion demo](https://kohei0209.github.io/urgent25-demo/) (`fileid_8`: `6.1 dB` SNR additive noise, clipping, bandwidth limitation, and MP3 codec) with a RealMAN + DEMAND 4-mic open-circuit microphone failure and blind self-healing test (lower volume first):

| Primary Clinic G09 Real Recording | Real Condition and Processing | Measured Metric | Waveform & Spectrogram |
|---|---|---|---|
| 1. [URGENT 2025 Multi-Distortion Input](../assets/real_audio_clinic_v3/audio/g09_urgent25_degraded_in.wav) | Noise + clipping + bandwidth loss + MP3 degraded capture (`3.98 s`) | SRMR `13.91 dB`, RMS `-15.00 dBFS` | ![G09 URGENT 2025 degraded input spectrogram](../assets/real_audio_clinic_v3/plots/g09_urgent25_degraded_in.webp) |
| 2. [URGENT 2025 Hybrid Enhanced Output](../assets/real_audio_clinic_v3/audio/g09_urgent25_enhanced_out.wav) | Official `T2` discriminative-generative hybrid output (`3.98 s`) | SRMR **`18.88 dB`** (`+4.97 dB`) | ![G09 URGENT 2025 hybrid enhanced spectrogram](../assets/real_audio_clinic_v3/plots/g09_urgent25_enhanced_out.webp) |
| 3. [4-Mic Dead Ch0 Under Stale MVDR](../assets/real_audio_clinic_v3/audio/g09_bad_mic_stale_mvdr.wav) | RealMAN 4-mic + DEMAND noise; Mic 1 (index `0`) zeroed, stale weights | SRMR `10.89 dB`; broken unity gain | ![G09 stale MVDR dead mic spectrogram](../assets/real_audio_clinic_v3/plots/g09_bad_mic_stale_mvdr.webp) |
| 4. [Blind MSC Rejection → Subarray Heal](../assets/real_audio_clinic_v3/audio/g09_bad_mic_msc_healed.wav) | Blind mean MSC `[0.0, 0.175, 0.208, 0.179]` selects healthy `[1,2,3]` (Mics 2–4) | SRMR **`11.20 dB`**; clear speech restored | ![G09 blind MSC self-healed spectrogram](../assets/real_audio_clinic_v3/plots/g09_bad_mic_msc_healed.webp) |

Complement the real-failure bench above with five controlled $16\ \mathrm{kHz}$, $3.6\ \mathrm s$ real male-voice clips sharing one export gain to isolate musical noise, ADC clipping, and **`100 ppm` crystal drift sweeping into high-frequency nulls**. Onboard quadrotor ego-noise clinic **G14 (DREGON 8-mic drone hover, 3 real tracks and spectrograms)** appears in [§10.7](#clinic-g14):

| Controlled Fault Reference (Classic G09) | Engineering Fault and Condition | Measured Metric | Audible Signature |
|---|---|---|---|
| 1. [Clean Real-Voice Reference](../assets/real_audio_clinic/audio/g09_clean_ref.wav) | Uncorrupted reference speech | Baseline reference | Clear and natural; benchmark for all four clips below |
| 2. [Over-Subtracted Spectral Subtraction](../assets/real_audio_clinic/audio/g09_specsub_musical_noise.wav) | Noisy speech processed with $\alpha=2.6$ | SI-SDR `4.44 dB` | Sparkling short "water-drop" pure-tone chirps in the background |
| 3. [Front-End ADC Overload Clipping](../assets/real_audio_clinic/audio/g09_adc_clipping.wav) | Excess analog PGA gain flattening peaks | SI-SDR `2.02 dB` | Harsh odd-harmonic crunch that downstream 32-bit float cannot undo |
| 4. [100 ppm SRO Two-Mic Sum](../assets/real_audio_clinic/audio/g09_sro_100ppm_drift.wav) | $100\ \mathrm{ppm}$ clock drift ($5.8$-sample slip over $3.6\ \mathrm s$) | Late high-band `−2.90 dB` | Periodic muffled high-frequency phasing dips as playback progresses |
| 5. [SRO-Estimated & Resampled Recovery](../assets/real_audio_clinic/audio/g09_sro_compensated.wav) | Sliding-window slope `100.04 ppm` + resampling | Late high-band `−1.43 dB` | Eliminates progressive dulling; highs stay bright and steady |

**Zero-Install Interactive Sandbox & Dual Micro-Toys**:

- **Interactive Lab**: Open the [Pipeline & Real-Time Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en) ([open online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en)). Drag the **SRO slider** and window/hop waterfall, and flip the **"False Green Light" preset** to watch an average $\mathrm{RTF}_{\mathrm{cpu}}<1$ still drop frames and glitch.
- **Three-Killers Micro-Toy**: Run [`micro_toys/toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) with `--mode real --en` on real speech to measure WOLA reconstruction error (`-204.0 dB`), `100 ppm` high-band loss (`-12.87 dB`), and stage-order residual jump (`-139.7 dB` vs. `+5.41 dB`).
- **Causal Streaming Cache Micro-Toy**: Run [`micro_toys/toy17_causal_streaming_cache.py`](../micro_toys/toy17_causal_streaming_cache.py) with `--verify --en` to prove **`0.00e+00`** ($<10^{-12}$) stream-vs.-batch parity for dilated causal Conv1D + GRU shift caches, and inject cache-reset clicks or non-causal future leakage. Part numbers, standard editions, and BOM budgets live in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#2-reference-hardware-part-numbers-buses-and-usd-bom-budgets), and source audits live in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md).

| Reading Track | Recommended Scope | Learning Goal |
|---|---|---|
| **Track 1 · Core Backbone (First Pass)** | `§10.1` → `§10.2` (gain tree, resonance, canonical SRO & micro-toy) → `§10.3` core → `§10.4` (`Q1.15/FP32`, $\mathrm{RTF}_{\mathrm{cpu}}$ & queues) → `§10.5` (canonical evaluation suite) → `§10.6`–`§10.7` | Master the three real-time killers, sync and deadline budgets, unified evaluation metrics, and bad-mic self-healing |
| **Track 2 · `[★★ Advanced]`** | `§10.2.1` stateful Farrow resampling & distributed nodes, `§10.4.1` `Q1.15` wide-accumulator details | Read on demand when implementing embedded fixed-point kernels or multi-device ASRC loops |

> **Book Notation Charter (N1–N10)**: This chapter establishes two unique book-wide symbols. **Relative sampling rate offset is always written $\rho_{\mathrm{sro}}$** (distinct from diagonal loading $\varepsilon$), and **real-time factor is always written $\mathrm{RTF}_{\mathrm{cpu}}$** (distinct from relative transfer function $\vec h_{\mathrm{rtf}}$). Noise PSD estimates use $\hat\lambda_d$, and STFT bin–frame indices use $[k,\ell]$.

<a name="sec-10-1"></a>

### 10.1 Reference Pipeline, Three Real-Time Killers, and End-to-End Latency

No single audio front end fits every product. Figure 22 presents a modular reference architecture showing core signal flow, the closed acoustic echo loop, three optional branches, and two high-frequency failure boxes:

![Figure 22: Far-field voice front end with closed acoustic echo loop, linear AEC/RES split, and conditional branches](../figures_en/fig22_pipeline.png)

Trace Fig. 22 from top to bottom to see every causal dependency:

- **Core Real-Time Trunk**: `Synchronized Multichannel Capture → Linear AEC (per-mic) → WPE Dereverberation → Analytic Beamforming (MVDR / GEV) → Single-Channel Post-Processing (RES + NS + AGC) → KWS / ASR`. Tap the playback reference after mixing, dynamic EQ, and volume control, yet before the DAC and power amp. Keep linear AEC strictly linear before beamforming, forwarding residual-echo PSD and coherence along the bottom purple dashed bypass to post-beamformer nonlinear suppression so inter-mic phase stays intact.
- **Two Red-Box Failure Points**: Failure point (1) flags crystal drift (SRO) or speaker clipping that breaks linear AEC; failure point (2) flags steering mismatch or bad masks that make adaptive beamformers cancel target speech.
- **Three Optional Branches and Unified Gating**: Moving single talkers tap post-AEC or post-WPE channels for DOA localization and tracking to steer the beam. Meeting transcription uses speaker activity and guided source separation (GSS) to compute spatial covariances. Heavy overlap can replace analytic beamforming with neural separation or CSS feeding parallel per-stream ASR. Bottom double-talk and VAD gating coordinates AEC freezing, WPE updates, and spatial statistics. Omit AEC without loudspeakers, skip WPE in close-talk cabins, and skip real-time tracking in fixed-seat arrays.

#### Killer 1: Wrong Stage Ordering (Why `AEC → BF`, Not `BF → AEC`?)

Beginners often try beamforming $M$ mics down to $1$ channel first (`BF → AEC`) to cut AEC compute by $M\times$. Linear convolution commutes with summation $\sum_m w_m(h_m*x)=(\sum_m w_m h_m)*x$ **only when weights $w_m$ never change**. The instant an adaptive beam steers to follow a moving talker, the combined echo path jumps and the single downstream AEC loses lock.

**2-Tap Mental Check (Beam-Switch Residual Burst)**: Give two mics true room echo paths $h_1=[1.0,\ 0.5]$ and $h_2=[-1.0,\ 2.0]$. Suppose the beam initially picks Mic 1 (weights $[1,0]$) and suddenly switches to Mic 2 (weights $[0,1]$):

- **Correct order `AEC → BF`**: Each mic cancels its own converged linear path $h_1, h_2$ beforehand. At the switch instant, the combined residual is $0\cdot(h_1-h_1)+1\cdot(h_2-h_2)=\mathbf{[0.0,\ 0.0]}$—zero glitch.
- **Wrong order `BF → AEC`**: The single post-beamformer AEC still holds old path $\hat h=h_1=[1.0,0.5]$. Switching beams flips the true echo to $h_2=[-1.0,2.0]$, unleashing a huge residual burst $h_2-h_1=\mathbf{[-2.0,\ 1.5]}$ that takes hundreds of milliseconds to reconverge.

Adaptive arrays therefore pay $M\times$ linear AEC compute upfront to enforce the **`AEC → WPE → BF → Nonlinear RES/NS/AGC`** ordering rule (verified in `toy11` below).

<a name="sec-10-1-1"></a>

#### 10.1.1 Killer 2 (WOLA Four-Layer Ribbon Stack) and DAG Critical-Path Latency

Never estimate end-to-end latency by summing every block's window length or runtime. Break latency into five physical waits—lookahead, buffering, compute, scheduling, and decoding—along the critical path. The top accounting mistake involves **STFT / WOLA structural delay**: at $f_s=16\ \mathrm{kHz}$, window $N=512$ ($32\ \mathrm{ms}$), and hop $H=128$ ($8\ \mathrm{ms}$, $75\%$ overlap), many engineers assume latency is $8\ \mathrm{ms}$ because a frame runs every $8\ \mathrm{ms}$. That assumption is off by $4\times$!

![Figure 215: WOLA four-layer translucent Hann² ribbon stack showing why 32 ms = N is required before output release](../figures_en/fig215_wola_four_layer_hann.png)

Figure 215 explains why standard symmetric WOLA using $\sqrt{\mathrm{Hann}/2}$ analysis and synthesis windows (product $0.5\operatorname{Hann}[n]$) must wait a full window **$N=512$ samples ($32\ \mathrm{ms}$)** before releasing an output block:

- **Figure 215(a)**: Four translucent ribbons staggered by $8\ \mathrm{ms}$ (Frames $0$–$3$) stack over the steady-state output hop (`24–32 ms`). All four layers are needed to reach the flat dashed sum `1.000`.
- **Figure 215(b)**: Tracking the hop's **trailing edge (latest-converging sample)** shows cumulative weight after Frame 1 ($8\ \mathrm{ms}$) is just `0.000019`—virtually silent. Frame 2 ($16\ \mathrm{ms}$) reaches `0.2531`, Frame 3 ($24\ \mathrm{ms}$) reaches `0.7531`, and only Frame 4 ($32\ \mathrm{ms}=N/f_s$) hits **`1.0000`** for distortion-free release.

Steady-state symmetric WOLA delay is therefore $T_{\mathrm{WOLA}}=H/f_s+(N-H)/f_s=N/f_s$, plus any extra lookahead $K_{\mathrm{look}}H/f_s$. Cutting block wait down toward one hop $H$ requires one of three non-symmetric designs. Use analysis-only features (DOA / VAD / KWS, no iSTFT), or [overlap-save (OLS)](06_aec.md#sec-6-2-1) linear FIR filtering ($H\le N-L+1$, emitting the trailing $H$ alias-free points directly). Alternatively, adopt asymmetric short-synthesis windows ($M_s\ll N$), cutting delay to $M_s/f_s$. Non-divisible DMA periods and hops (e.g., $160$ vs. $128$ samples) add periodic remainder buffering (worked in [E10-08](#e10-08)).

Across a multi-branch Directed Acyclic Graph (DAG) with predecessor set $\mathcal P(v)$, ready time $r_v$, finish time $c_v$, and execution time $s_v$, the slowest critical path sets total end-to-end latency:

$$\begin{aligned}
r_v&=\max_{u\in\mathcal P(v)}c_u,\qquad c_v=r_v+s_v,
\end{aligned}\tag{10-1}$$

$$\begin{aligned}
L_p&=L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}},\\
L_{\mathrm{e2e}}&=\max_p L_p.
\end{aligned}\tag{10-2}$$

![Figure 24: Parallel DAG critical path and system end-to-end latency budget](../figures_en/fig24_latency_budget.png)

Both panels of Fig. 24 make latency accounting straightforward:

- **Panel (a)**: Count shared buffers once and take the maximum across parallel branches. After a $32\ \mathrm{ms}$ framing buffer, Branch A ($4\ \mathrm{ms}$) and critical Branch B ($7\ \mathrm{ms}$) execute in parallel before a $3\ \mathrm{ms}$ join, finishing in $32+\max(4,7)+3=\mathbf{42\ \mathrm{ms}}$ (serializing on one core delays output to $46\ \mathrm{ms}$).
- **Panel (b)**: Separate output endpoints. Capture ($32\ \mathrm{ms}$) + lookahead ($16\ \mathrm{ms}$) + compute ($14\ \mathrm{ms}$) + scheduling ($6\ \mathrm{ms}$) = **$\mathbf{68\ \mathrm{ms}}$ continuous audio latency**; appending a $25\ \mathrm{ms}$ confirmation window yields **$\mathbf{93\ \mathrm{ms}}$ keyword-decision latency**. As the gray bar reminds us, causal WPE, covariance smoothing, and Kalman histories read past frames only and add zero critical-path lag. Likewise, VAD hangover delays end-of-utterance events without delaying live audio.

The table below budgets hardware plus algorithm delay at $16\ \mathrm{kHz}$, $N=512$, $H=128$ ($8.00\ \mathrm{ms}$), and $3.50\ \mathrm{ms}$ compute. Mouth-to-ear calling typically targets $<150\ \mathrm{ms}$ ([ITU-T G.114](https://www.itu.int/rec/T-REC-G.114/en)), while hearing-aid hear-through targets $5\text{--}10\ \mathrm{ms}$; converter group delays and regulatory caps appear in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#2-reference-hardware-part-numbers-buses-and-usd-bom-budgets):

| Latency Stage | Async Uplink (ms) | Sync Ping-Pong (ms) | Physical Source and Accounting Rule |
|---|---:|---:|---|
| ADC decimation group delay | $0.98$ | $0.98$ | Typical linear phase $\approx 15.7/f_s$ (low-latency mode $\approx 0.48\ \mathrm{ms}$) |
| Input DMA fill + OLA wait | $8.00 + 24.00$ | $8.00 + 24.00$ | Sums to symmetric WOLA $T_{\mathrm{WOLA}}=32.00\ \mathrm{ms}$; never double-count first hop |
| DSP compute / TX ping-pong | $+3.50$ | $+8.00$ | Async adds compute; sync absorbs compute inside $8.00\ \mathrm{ms}$ TX window |
| DAC digital-filter delay | — | $0.22$ | Typical low-latency filter $\approx 3.5/f_s$ |
| **Total end-to-end latency** | **$36.48$** | **$41.20$** | Formal sign-off reports cold-start and steady-state $\mathrm{p50/p95/p99}$ |

<a name="sec-10-1-2"></a>

#### 10.1.2 Real-Time Callbacks, Lock-Free Pipelines, and Full-Duplex DMA Ping-Pong

Hardware clock interrupts fire real-time audio callbacks on rigid deadlines. Inside a callback, avoid `malloc`, blocking mutexes, file I/O, or jittery neural inference ([PortAudio callback guidelines](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html)). Production stacks split work into four tiers: high-priority ISR/callback copy, atomic SPSC lock-free ring buffers, a real-time DSP worker thread, and low-priority async telemetry.

On embedded DSPs or MCUs with L1 write-back caches, the sneakiest source of rhythmic stuttering is cache incoherency: **DMA hardware only sees main SRAM and cannot see the CPU's private cache scratchpad**.

![Figure 106: Lock-free real-time audio pipeline and full-duplex DMA ping-pong double buffering](../figures_en/fig106_realtime_lockfree_dma.png)

Trace both symmetric paths across Fig. 106 (DMA ISR domain → atomic SPSC ring queues → DSP worker and async telemetry):

- **Capture Path (RX Ping/Pong → RX SPSC)**: While DMA fills RX Ping, the CPU must run **`RX: Cache Invalidate`** before reading RX Pong. Otherwise it keeps reading stale cached lines from the previous frame.
- **Playback Path (TX SPSC → TX Ping/Pong)**: After writing enhanced audio to TX Ping/Pong, the CPU must run **`TX: Cache Clean`** before DMA transmits it. Otherwise the DAC replays stale audio from SRAM.
- **Alignment and Permanent Fix**: Align buffer starts and half-buffer lengths to $32/64\ \mathrm B$ cache lines, or place DMA buffers in MPU-configured **Non-Cacheable SRAM** (or tightly coupled DTCM).

Handle variable-length callbacks, ring-buffer overflow policies ([`RingBuffer`](../codes/chapters/ch10/core/engineering.py), [E10-03](#e10-03), [E10-16](#e10-16)), and ALSA errors (`-EPIPE` xrun, `-ESTRPIPE` suspend, `-ENODEV` disconnect) under one rule: **driver recovery does not guarantee a gapless timeline**. If lost sample count is unknown, mark it `null` and trigger AEC/ASRC/WPE realignment. On real hardware, alternating two known software delays (e.g., $60\ \mathrm{ms}$ vs. $100\ \mathrm{ms}$) and taking their difference cancels fixed acoustic/driver bias to audit incremental timestamp accuracy (worked in [E10-17](#e10-17)).

**Android Unprocessed Capture Pitfall**: Selecting `VOICE_COMMUNICATION` lets vendor HALs insert hidden single-mic NS and AGC; a $20\%$ channel gain mismatch ruins a cardioid rear null ([E10-27](#e10-27)). Query `PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED`, open Oboe/AAudio with `InputPreset::Unprocessed` in low-latency exclusive mode, and run a startup quiet-floor and sine-sweep check before feeding PCM downstream.

##### Digital Audio Bus Wiring, DMA Jitter Control, and Lock-Free SPSC Implementation

The first reliability gate between microphone diaphragms and DSP SRAM is the **digital audio bus topology and interrupt jitter budget**. The table below compares five industrial audio buses across wiring, clock locking, and board-level constraints:

| Audio Bus | Physical Lines | Channels & Rate | Clock Sync Behavior | Typical Products & Jitter Guardrails |
|---|---|---|---|---|
| **PDM** | `CLK` + `DATA` (2 wires / 2 mics) | 2 mics/line, 1.024–3.072 MHz | Shared bit clock; half-cycle edge skew | Smart speakers, earbuds, watches; keep traces short to prevent crosstalk |
| **I²S** | `MCLK` + `BCLK` + `LRCLK` + `SD` | 2 PCM ch/line, 16–96 kHz | Full-duplex hard master-slave lock, zero SRO | Stereo consumer devices and codecs; pin count grows linearly with mics |
| **TDM** | `MCLK` + `BCLK` + `FSYNC` + `SD` | 4/8/16 time-multiplexed ch | Single frame pulse locks all slots | Conference bars and 4–8 mic speakers; verify slot width and pulse polarity |
| **ADI A²B** | Single unshielded twisted pair (UTP) | 32 up + 32 down, 50 Mbps | Deterministic daisy-chain `~50–62 µs`/hop | Automotive cabins and remote arrays; phantom power, up to 30 m/hop |
| **USB UAC2** | USB differential pair + isoch EP | 2–16+ PCM channels | Async feedback endpoint or host SOF | Conference peripherals and PC audio; separate crystals require ASRC buffering |

On the software side, prevent inter-core false sharing and priority inversion by bridging the DMA interrupt service routine (ISR) and the real-time worker (`SCHED_FIFO` on Linux or an RTOS real-time task) with a **64-byte cache-line-aligned Acquire/Release lock-free SPSC ring buffer**. Keep heap allocation, shared mutexes, and disk logging out of the real-time loop:

```text
[MEMS + Amp Ref] -(Shared Clock)-> [ADC / PDM CIC (0.8-1.5 ms)]
                                        |  DMA Ping-Pong (B_dma pts)
                                  [Ping / Pong ISR]
                                        |  atomic_store(release)
                                        v
                     [SPSC RingBuffer (2^k slots, 64B aligned)]
                                        |  atomic_load(acquire)
                                        v
                 +--- Real-Time Audio Thread (SCHED_FIFO) ---+
                 | 1. Gather H samples -> rFFT -> AEC -> BF  |
                 | 2. Edge NN -> irFFT -> OLA -> push H pts  |
                 +---------------------+---------------------+
                                       v
                         [TX DMA Ping-Pong -> DAC (0.5-1.0 ms)]
```

The C11 sketch below enforces the lock-free SPSC memory-order contract. Placing write and read indices on separate 64-byte cache lines stops inter-core bouncing, `release` guarantees sample writes settle before publishing `write_idx`, and `acquire` guarantees coherent reads; overflows increment `xrun` counters immediately without spinning.

```c
typedef struct {
    alignas(64) _Atomic uint32_t write_idx;  // Written only by DMA ISR
    alignas(64) _Atomic uint32_t read_idx;   // Written only by audio worker
    uint32_t capacity_mask;                  // capacity = 2^k, mask = capacity - 1
    float *buffer;                           // Static startup allocation, zero malloc
} SpscRingBuffer;

bool spsc_push_isr(SpscRingBuffer *rb, const float *src, uint32_t n) {
    uint32_t w = atomic_load_explicit(&rb->write_idx, memory_order_relaxed);
    uint32_t r = atomic_load_explicit(&rb->read_idx,  memory_order_acquire);
    if ((w - r) + n > rb->capacity_mask + 1) return false; // Log XRUN, never block
    for (uint32_t i = 0; i < n; ++i)
        rb->buffer[(w + i) & rb->capacity_mask] = src[i];
    atomic_store_explicit(&rb->write_idx, w + n, memory_order_release);
    return true;
}
```

Linux and RTOS targets also require **priority-inversion protection**. If a low-priority telemetry thread holds a shared lock and gets preempted by medium-priority work, the real-time audio thread stalls indefinitely. Isolate data through lock-free SPSC queues, pass control updates via double-buffered atomic pointer swaps or priority-inheriting locks (`PTHREAD_PRIO_INHERIT`), and disable CPU frequency scaling and conflicting IRQ affinity on the dedicated audio core.

![Figure 243: Embedded real-time capture flow across audio buses, lock-free SPSC ring buffer, and 3rd-order Farrow SRO](../figures_en/fig243_hw_bus_spsc_farrow_sro_flow.png)

Figure 243 unifies digital audio buses (PDM, I2S, TDM, A2B, and USB UAC2), DMA ping-pong interrupts, and 64-byte-aligned lock-free SPSC ring buffers into one real-time loop. It also connects directly to the third-order Farrow SRO resampler and WOLA hop scheduler covered in the next section, highlighting clock-domain isolation and jitter boundaries.

<a name="sec-10-2"></a>

### 10.2 Acoustic Pickup, SRO Synchronization (Canonical Reference), and Calibration

Hardware pickup sets the physical ceiling for every array algorithm. Place microphone equivalent input noise (EIN), analog PGA gain, ADC effective bits (ENOB), and acoustic overload point (AOP) on one shared SPL scale using full-scale sine $\mathrm{SINAD}\approx 6.02\,\mathrm{ENOB}+1.76\ \mathrm{dB}$.

Take a MEMS mic with sensitivity $-38\ \mathrm{dBV/Pa}$, $\mathrm{EIN}=28\ \mathrm{dB\ SPL}$, and $\mathrm{AOP}=126\ \mathrm{dB\ SPL}$, feeding a $0\ \mathrm{dBV}$ full-scale ADC at $\mathrm{ENOB}=14.5$ (noise floor $-89.05\ \mathrm{dBFS}$):

- Setting PGA to $+6\ \mathrm{dB}$ protects $126\ \mathrm{dB\ SPL}$ headroom, yet buries the $-98\ \mathrm{dBFS}$ mic floor under ADC noise, degrading system EIN by $9.5\ \mathrm{dB}$ to **$37.5\ \mathrm{dB\ SPL}$**.
- Raising PGA to $+18\ \mathrm{dB}$ pulls system EIN down to **$29.7\ \mathrm{dB\ SPL}$**, yet drops clipping headroom to $114\ \mathrm{dB\ SPL}$ so close shouts clip irreversibly. Covering both extremes requires a $\ge 104\ \mathrm{dB}$ ADC or dual-gain front end (reference parts in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#21-reference-electroacoustic-parts-buses-and-dsp-runtimes)).

**Helmholtz Cavity Resonance (Book Main Reference) and Enclosure Precursors.** An enclosure port (area $S=\pi d^2/4$, effective length $L_{\mathrm{eff}}$) plus front dead cavity (volume $V$) acts like blowing across an empty bottle neck:

$$f_H=\frac{c}{2\pi}\sqrt{\frac{S}{V L_{\mathrm{eff}}}}.\tag{10-3}$$

A short wide port ($d=1\ \mathrm{mm}, L_{\mathrm{eff}}=1.8\ \mathrm{mm}, V=1.5\ \mathrm{mm}^3$) resonates safely at $29.4\ \mathrm{kHz}$ (typical short ports sit above $8\text{--}15\ \mathrm{kHz}$). Switching to a narrow duct or rubber boot ($d=0.8\ \mathrm{mm}, L_{\mathrm{eff}}=5\ \mathrm{mm}, V=10\ \mathrm{mm}^3$) drags resonance down to **$5.47\ \mathrm{kHz}$**, injecting in-band gain peaks and steep phase shifts.

Watch two structural hazards too. First, lot-to-lot tension scatter in waterproof ePTFE membranes hurts high-frequency coherence. Second, solid enclosure waves travel $6\text{--}15\times$ faster than air ($2000\text{--}5000\ \mathrm{m/s}$). Without FPC and silicone isolation, mechanical "precursor echoes" reach the mic ahead of airborne sound.

**Digital Buses and PDM CIC Decimation Widths.** Select board interconnects across PDM (2 mics/wire), I²S (2 ch/wire), TDM (4/8/16 ch/wire), MIPI SoundWire, automotive two-wire A²B, or USB UAC2. Full bus specifications live in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#21-reference-electroacoustic-parts-buses-and-dsp-runtimes).

Digital PDM mics decimate with multiplier-free $N$-stage **CIC filters** (bit clock $f_{\mathrm{PDM}}$, decimation $R$, comb delay $M$), relying on modulo-$2^B$ two's-complement wrap-around to stay exact ([Hogenauer, 1981](https://doi.org/10.1109/TASSP.1981.1163535)). In 8-bit signed arithmetic $[-128,127]$, adding four $+20$ steps to $+100$ wraps to $-76$, yet final differencing $(-76)-(+100)=-176\equiv +80\pmod{256}$ recovers the exact sum:

$$\begin{aligned}
H_{\mathrm{CIC}}(z)&=\left(\frac{1-z^{-RM}}{1-z^{-1}}\right)^N,\qquad
B_{\max}=B_{\mathrm{in}}+\left\lceil N\log_2(RM)\right\rceil,\\
\left|\widetilde H_{\mathrm{CIC}}(f)\right|&=\left|\frac{\sin(\pi fRM/f_{\mathrm{PDM}})}{RM\sin(\pi f/f_{\mathrm{PDM}})}\right|^N,\qquad
\tau_g=\frac{N(RM-1)}{2f_{\mathrm{PDM}}}.
\end{aligned}\tag{10-4}$$

Check three PDM traps (worked in [E10-27](#e10-27)):

1. Unipolar unsigned $\{0,1\}$ ($B_{\mathrm{in}}=1$) and bipolar two's-complement $\{-1,+1\}$ ($B_{\mathrm{in}}=2$) differ by $1\ \mathrm{bit}$ of required register width ($25\ \mathrm{bit}$ vs. $26\ \mathrm{bit}$ for $N=4, R=64$).
2. High single-stage decimation droops the passband sharply ($-11.72\ \mathrm{dB}$ at $7\ \mathrm{kHz}$ for $1.024\ \mathrm{MHz}, R=64$), requiring multi-stage decimation plus a compensating FIR.
3. Left/right mics sharing one data line latch on opposite clock edges, introducing half-cycle skew $\Delta t_{\mathrm{PDM}}=1/(2f_{\mathrm{PDM}})$ that shifts a compact endfire cardioid null by over $5.5^\circ$ unless compensated.

<a name="sec-10-2-1"></a>

#### 10.2.1 Killer 3: SRO Crystal Drift Countdown and Compensation (Canonical Reference)

> **Canonical Reference Notice**: This section defines relative sampling rate offset $\rho_{\mathrm{sro}}$, cumulative time drift, the phase-null countdown, and stateful ASRC compensation for the entire book. Chapter 6 (AEC) and Chapter 13 (distributed arrays) link directly here.

When two microphones—or a USB mic and a Bluetooth/HDMI speaker—run on separate quartz crystals, actual sample rates differ slightly as $f_d=f_s(1+\rho_{\mathrm{sro}})$. Aligned at $n=0$, cumulative drift $\Delta t(T)$ at reference time $T=n/f_s$ and the **phase-null countdown $t_{\mathrm{null}}$** where two summed signals drift $180^\circ$ out of phase at frequency $f$ are:

$$\begin{aligned}
\Delta t(T)&=\frac{n}{f_s}-\frac{n}{f_d}=\frac{\rho_{\mathrm{sro}}}{1+\rho_{\mathrm{sro}}}\,T\approx\rho_{\mathrm{sro}}T\qquad(|\rho_{\mathrm{sro}}|\ll 1),\\
t_{\mathrm{null}}&=\frac{1}{2f\,|\rho_{\mathrm{sro}}|}.
\end{aligned}\tag{10-5}$$

A typical consumer crystal offset of $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}=10^{-4}$ sounds tiny, yet wrecks wideband arrays and AEC within seconds:

- **Two-Mic Phase-Null Countdown**: Plug $f=4\ \mathrm{kHz}$ and $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}$ into Eq. (10-5):
  $$t_{\mathrm{null}}=\frac{1}{2\times 4000\times 10^{-4}}=\mathbf{1.25\ \mathrm s}.$$
  Two perfectly in-phase signals drift a full half-cycle apart and **cancel to zero** in just $1.25\ \mathrm s$—and in **`0.625 s`** at $8\ \mathrm{kHz}$! That is the exact culprit behind Group G09 Clip 4's periodic high-frequency dips.
- **Linear AEC and SCM Collapse**: At $16\ \mathrm{kHz}$, $100\ \mathrm{ppm}$ slips $1.6$ samples every second ($60\ \mathrm{ms}$ in $10\ \mathrm{min}$, pushing echo outside the filter). Worse, averaging cross-mic covariances over window $T_{\mathrm{avg}}$ multiplies off-diagonal entries by $\operatorname{sinc}(f\rho_{\mathrm{sro}}T_{\mathrm{avg}})$, zeroing $4\ \mathrm{kHz}$ spatial coherence in just $2.5\ \mathrm s$ so MVDR/GEV fails even faster than delay-and-sum.

![Figure 216: Sampling rate offset (100 ppm SRO) phase slip and phase-null countdown](../figures_en/fig216_sro_100ppm_countdown.png)

Figure 216 visualizes the disaster cleanly. Panel (a) shows two-mic $4\ \mathrm{kHz}$ gain plunging into a deep null at **$t=1.25\ \mathrm s$**. Panel (b)'s log countdown curves prove that **higher frequencies die faster**, comparing a red $100\ \mathrm{ppm}$ crystal against a dashed blue $10\ \mathrm{ppm}$ crystal.

#### 12-Line Three-Killers Micro-Code & `toy11` Fault Injection

Verify all three real-time killers—WOLA full-window delay, the $1.25\ \mathrm s$ SRO phase null, and the `BF → AEC` beam-switch residual burst—in 12 lines of pure NumPy:

```python
import numpy as np
# 1) WOLA 4-layer Hann^2 stack (trailing edge of 24-32 ms steady-state hop): [0.000019, 0.2531, 0.7531, 1.0000]
N, H = 512, 128; w2 = 0.25 * (1 - np.cos(2 * np.pi * np.arange(N) / N))
cum = np.cumsum([w2[N - 1 - k * H] for k in range(4)])
# 2) SRO 100 ppm @ 4 kHz hits 180-deg phase null at t_null = 1/(2*f*rho) = 1.25 s
f, rho = 4000.0, 100e-6; t = np.linspace(1.245, 1.255, 400)
sro_amp = np.sqrt(2 * np.mean((np.cos(2*np.pi*f*t) + np.cos(2*np.pi*f*(1+rho)*t))**2))
# 3) Stage order: switch [1,0]->[0,1]; AEC->BF gives [0,0], BF->AEC bursts [-2.0, 1.5]
h1, h2 = np.array([1.0, 0.5]), np.array([-1.0, 2.0])
res_bad = h2 - h1
print(f"WOLA={np.round(cum, 6)} | SRO@1.25s amp={sro_amp:.3f} | BF->AEC={res_bad}")
```

Then run [`micro_toys/toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) with `--mode real --en` and fault flags to verify both real speech and injected disasters. On real double-talk speech, symmetric WOLA ($N=512$, $32.0\ \mathrm{ms}$) achieves `-204.0 dB` reconstruction NMSE, `100 ppm` SRO causes `-12.87 dB` loss above `2.5 kHz`, and `AEC → BF` vs. `BF → AEC` residuals differ by over `145 dB` (`-139.7 dB` vs. `+5.41 dB`):

```bash
.venv/bin/python micro_toys/toy11_realtime_three_killers.py --mode real --en
.venv/bin/python micro_toys/toy11_realtime_three_killers.py --break sro_100ppm --en
.venv/bin/python micro_toys/toy11_realtime_three_killers.py --break bf_before_aec --en
```

**Shared Hardware Clocks and Cross-Crystal Slope Estimation.** Lock every ADC and DAC inside an enclosure to one master clock (`MCLK/BCLK`) whenever possible so $\rho_{\mathrm{sro}}=0$. Figure 107(a) shows this top path (note its legacy label $\varepsilon$ matches $\rho_{\mathrm{sro}}$). Separate USB, Bluetooth, or wireless devices require online SRO estimation and ASRC (Fig. 107(a), bottom). Panel (b) previews §10.4.1's fixed-point and floating-point dynamic ranges:

![Figure 107: Multichannel hardware clock synchronization topologies and fixed-/floating-point dynamic ranges](../figures_en/fig107_clock_sync_fixedpoint.png)

Figure 35 plots $100\ \mathrm{ppm}$ drift at $16\ \mathrm{kHz}$ ($12.8$-sample slip over $8\ \mathrm s$), where $1500\ \mathrm{Hz}$ hits its cancellation dip at $3.33\ \mathrm s$ well before $500\ \mathrm{Hz}$. On a delay-vs.-time log, separate three features: **initial offset (intercept $b$)**, **steady clock drift (slope $\widehat s$)**, and **driver drop jumps (vertical steps)**. Stripping step jumps and fitting $\widehat d(T)=b+\widehat s T$ recovers exact SRO. Equation (10-7) proves a single device timed against an uncalibrated host clock (offset $\eta$) cannot separate $\rho_{\mathrm{sro}}$ from $\eta$. Always time two streams on the same host to cancel $\eta$ (worked in [E10-01](#e10-01), [E10-12](#e10-12), [E10-24](#e10-24)):

$$\widehat\rho_{\mathrm{sro}}=\frac{\widehat s}{1-\widehat s},\qquad
\mathrm{ppm}_{\mathrm{exact}}=10^6\widehat\rho_{\mathrm{sro}},\qquad
\mathrm{ppm}_{\mathrm{first}}=10^6\widehat s,\tag{10-6}$$

$$\widetilde t_n=\frac{(1+\eta)n}{f_0(1+\rho_{\mathrm{sro}})},\qquad
r=\frac{n/\widetilde t_n}{f_0}=\frac{1+\rho_{\mathrm{sro}}}{1+\eta},\qquad
s=1-\frac{1}{r}.\tag{10-7}$$

![Figure 35: Sampling rate offset time drift and unsynchronized two-channel averaging](../figures_en/fig35_clock_drift.png)

#### Stateful ASRC, Farrow Fractional Interpolation, and Distributed Arrays `[★★ Advanced]`

Streaming resampling must carry sub-sample phase seamlessly across chunk boundaries. Figure 158 aligns directly with our notation ($q_k,\ \eta_k,\ v_p[q_k]$). Left panel (a) uses a proportional–integral (PI) loop to hold ring-buffer fill near $50\%$: proportional feedback corrects instant error, while integral feedback zeroes steady $100\ \mathrm{ppm}$ offset. Right panel (b) runs a 4-point cubic Farrow interpolator over integer grid $[q_k-1,q_k,q_k+1,q_k+2]$ at advancing fractional phase $\eta_k\in[0,1)$.

![Figure 158: Stateful asynchronous sample rate conversion (ASRC): ring-buffer PI loop and Farrow fractional interpolation](../figures_en/fig158_asrc_ring_buffer_farrow.png)

Given start time $t_0$, input rate $f_d$, and target rate $f_s$, output index $k$ maps to continuous input index $u_k=f_d(k/f_s-t_0)$, integer base $q_k=\lfloor u_k\rfloor$, and fraction $\eta_k=u_k-q_k$.

Two-point linear interpolation and a $P$-th-order **Farrow structure** ([Farrow, 1988](https://doi.org/10.1109/ISCAS.1988.15483)) factor variable fractional delay $\eta_k\in[0,1)$ outside fixed polyphase FIR branches $v_p[q_k]$ with constant coefficients $c_{p,m}$. Evaluating via $P$ nested Horner multiply-adds tracks smooth thermal drift $\hat\rho_{\mathrm{sro}}(t)$ with zero table lookups. For cubic Lagrange ($P=3$) over $[x[q_k-1],x[q_k],x[q_k+1],x[q_k+2]]^\top$ (midpoint $\eta_k=0.5$ gives $[-1/16,9/16,9/16,-1/16]$), the complete Horner recursion and fixed branch matrix are:

$$y_{\mathrm{lin}}[k]=(1-\eta_k)x[q_k]+\eta_k x[q_k+1],\tag{10-8}$$

$$\begin{aligned}
y[k]&=\sum_{p=0}^{3}v_p[q_k]\,\eta_k^p=\Big(\big(v_3[q_k]\,\eta_k+v_2[q_k]\big)\eta_k+v_1[q_k]\Big)\eta_k+v_0[q_k],\\
\begin{bmatrix} v_0[q_k] \\ v_1[q_k] \\ v_2[q_k] \\ v_3[q_k] \end{bmatrix}
&=
\begin{bmatrix}
0 & 1 & 0 & 0 \\
-\frac{1}{3} & -\frac{1}{2} & 1 & -\frac{1}{6} \\
\frac{1}{2} & -1 & \frac{1}{2} & 0 \\
-\frac{1}{6} & \frac{1}{2} & -\frac{1}{2} & \frac{1}{6}
\end{bmatrix}
\begin{bmatrix} x[q_k-1] \\ x[q_k] \\ x[q_k+1] \\ x[q_k+2] \end{bmatrix}.
\end{aligned}\tag{10-9}$$

**Boundary Checks and Measured SNR Limits**: Setting $\eta_k=0$ yields $y[k]=v_0[q_k]=x[q_k]$, and setting $\eta_k=1$ yields $y[k]=\sum_{p=0}^3 v_p[q_k]=x[q_k+1]$, ensuring $C^0$ continuity across integer indices. At $f_s=16\ \mathrm{kHz}$ and $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}$, 4-tap cubic Farrow achieves `92.03 dB` SNR at $500\ \mathrm{Hz}$ and about **`68.0 dB`** at $1\ \mathrm{kHz}$ (`67.8–68.3 dB` across $1\text{--}2\ \mathrm s$, around `68.06 dB` near $1.5\ \mathrm s$), dropping to `44.29 dB` at $2\ \mathrm{kHz}$ and `21.55 dB` at $4\ \mathrm{kHz}$ ($0.25 f_s$). Full-band $48\ \mathrm{kHz}$ audio therefore uses $2\times$ half-band oversampling ahead of cubic Farrow or switches to 6–8 tap optimized Farrow filters.

**Drop-Jump Gating and Stateful Block Processing**: Real crystal drift moves slowly (`0.0256` samples/frame at $100\ \mathrm{ppm}$ and $16\ \mathrm{ms}$ hop), whereas USB or Bluetooth `xrun` drops jump tens or hundreds of samples in one frame. Gate slope regression with a step threshold such as $|\Delta\tau[\ell]|>0.5$ samples: freeze SRO estimation and reset integer buffer pointers instead of feeding step jumps into least squares. Across chunks, preserve the trailing 3 input samples and continuous coordinate `pos` to prevent boundary clicks:

```python
class StatefulFarrowResampler:
    def __init__(self):
        self.hist = np.zeros(3, dtype=np.float64)  # Trailing [x[-3], x[-2], x[-1]]
        self.pos = 1.0                             # Continuous read index (pos-1..pos+2)

    def process_block(self, x_block: np.ndarray, step_ratio: float) -> np.ndarray:
        buf = np.concatenate([self.hist, x_block])
        pos, out, n_buf = self.pos, [], len(buf)
        while int(pos) + 2 < n_buf:
            m = int(pos); mu = pos - m
            xm1, x0, xp1, xp2 = buf[m - 1], buf[m], buf[m + 1], buf[m + 2]
            v0 = x0
            v1 = (-1.0 / 3.0) * xm1 - 0.5 * x0 + xp1 - (1.0 / 6.0) * xp2
            v2 = 0.5 * xm1 - x0 + 0.5 * xp1
            v3 = (-1.0 / 6.0) * xm1 + 0.5 * x0 - 0.5 * xp1 + (1.0 / 6.0) * xp2
            out.append(((v3 * mu + v2) * mu + v1) * mu + v0)
            pos += step_ratio
        self.pos = pos - len(x_block)
        self.hist = buf[n_buf - 3 :].copy()
        return np.asarray(out, dtype=np.float32)
```

Always low-pass filter before downsampling to avoid aliasing (see [E10-19](#e10-19)). Check ratio conventions carefully across open-source libraries: `libsamplerate` uses `output_rate / input_rate`, whereas `libsoxr` uses `input_rate / output_rate` (details in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md)). Wireless distributed multi-node extensions such as DANSE appear in [Chapter 13](13_distributed-enhancement.md).

<a name="sec-10-2-2"></a>

#### 10.2.2 Gain Changes, Mic Tolerances, and Production Calibration

Volume changes upstream of the playback reference tap do not disturb linear AEC, whereas downstream analog amp or PGA steps change the effective echo path. Separate three controls cleanly: clipping (freeze and reduce limiter drive), double-talk (slow step size to protect near-end speech), and genuine echo-path jumps (open step size or switch to a shadow filter).

For microphone placement error $\Delta\vec r\in\mathbb R^3$ at frequency $f$ and far-field unit look direction $\vec u$, the resulting steering phase error and WNG sensitivity bound are (worked in [E10-11](#e10-11)):

$$\Delta\phi=\frac{2\pi f}{c}\Delta\vec r^\top\vec u,\qquad
|\Delta\phi|\le\frac{2\pi f}{c}\|\Delta\vec r\|,\qquad
|\vec w^H\Delta\vec d|\le\frac{\|\Delta\vec d\|_2}{\sqrt{\mathrm{WNG}}}.\tag{10-10}$$

A $0.5\ \mathrm{mm}$ assembly tolerance causes $2.1^\circ$ phase error at $4\ \mathrm{kHz}$ along the arrival axis—harmless to wide delay-and-sum beams, yet heavily amplified by low-WNG superdirective arrays. Production teams run two-stage calibration. In R&D, engineers map port geometry and multi-angle sweeps in an anechoic chamber with held-out validation angles. On the factory floor, end-of-line (EOL) tests spend $5\text{--}30\ \mathrm s$ per unit in an acoustic coupler checking noise floor, polarity, roll-off, and channel tolerances against a shift-audited **Golden Unit**.

<a name="sec-10-3"></a>

### 10.3 Single-Channel Post-Processing, Multi-State Gating, and Wake Branches

> This section focuses on **placement boundaries, musical noise intuition, and multi-module control** for single-channel noise suppression (NS), VAD, and AGC. Detailed algorithm derivations and library audits live in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md).

<a name="sec-10-3-1"></a>

#### 10.3.1 Single-Channel NS Placement and ASR Observation Adding

Place single-channel NS **after beamforming** on the mono stream. This cuts compute by $1/M$ and prevents per-mic nonlinear gains from corrupting spatial phase ahead of beamforming. Designs span classic **spectral subtraction, Wiener, MMSE-STSA, and MMSE-LSA** (log-spectral distortion aligns closer to human loudness perception, [Ephraim & Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550)), Bark-band hybrid **RNNoise** ([Valin, 2018](https://web.jmvalin.ca/papers/rnnoise_mmsp2018.pdf)), and deep complex mapping networks.

Watch for the **"ASR artifact paradox"** ([Iwamoto et al., 2022](https://www.isca-archive.org/interspeech_2022/iwamoto22_interspeech.pdf)): aggressive neural denoising raises listening MOS while eroding weak unvoiced consonants and hurting WER. One practical retraining-free fix is **Observation Adding (OA)**—blending a tuned fraction $\alpha\in[0,1]$ of noisy input back via $\hat s_{\mathrm{OA}}[n]=(1-\alpha)\hat s_{\mathrm{SE}}[n]+\alpha y[n]$—or tuning separate post-beamformer branches for calling and ASR.

<a name="sec-10-3-2"></a>

#### 10.3.2 Spectral Subtraction Musical Noise and MCRA Soft Noise Tracking

Write noisy mono STFT as $Y[k,\ell]=S[k,\ell]+V[k,\ell]$ and estimated noise PSD as $\hat\lambda_d[k,\ell]$ (abbreviated $D_k=\hat\lambda_d[k]$ for stationary intro estimates). Even with an exact average noise spectrum, single-frame power

$$|Y[k,\ell]|^2=|S[k,\ell]|^2+|V[k,\ell]|^2+2\operatorname{Re}\!\bigl(S[k,\ell]V^*[k,\ell]\bigr)\tag{10-11}$$

fluctuates sharply via instantaneous $|V|^2$ and cross-terms. Hard half-wave clipping $\max(|Y|^2-\hat\lambda_d,0)$ wipes valleys to zero while leaving isolated random spikes standing alone. Inverse STFT turns those isolated narrowband peaks into flickering short sinusoids—**"water-drop" musical noise** (and creates positive bias after clipping, proved in [E10-18](#e10-18)).

Adding oversubtraction $\alpha\ge 1$ and spectral floor $0\le\beta\le 1$ with shorthand $P=|Y[k,\ell]|^2$ and $D=\hat\lambda_d[k]$ controls musical noise ([E10-13](#e10-13)). Listen and compare: [noisy input](../codes/chapters/ch10/audio/spectral_noisy.wav) | [$\beta=0.04$ floor](../codes/chapters/ch10/audio/spectral_floor04.wav) | [$\beta=0$ zero floor](../codes/chapters/ch10/audio/spectral_floor00.wav).

$$\widehat P=\max(P-\alpha D,\ \beta P),\qquad
G=\begin{cases}\sqrt{\widehat P/P},&P>0,\\0,&P=0,\end{cases}\qquad
\widehat X[k,\ell]=G\,Y[k,\ell].\tag{10-12}$$

![Figure 159: Origin of musical noise in power spectral subtraction and joint oversubtraction/floor suppression](../figures_en/fig159_spectral_sub_musical_noise.png)

Figure 159 uses the book's noise-PSD symbol $D_f=\hat\lambda_d(f)$. Panel (a) shows instantaneous noise power repeatedly punching above mean $\hat\lambda_d(f)$. Panel (b) contrasts hard half-wave spikes (red) against smooth [Berouti et al. (1979)](https://doi.org/10.1109/ICASSP.1979.1170788) oversubtraction plus spectral floor ($\alpha=2.4, \beta=0.06$, floor $0.06\hat\lambda_d(f)$, green), which shrinks spikes and masks residual chirps. Two floor conventions coexist in practice: Eq. (10-12) floors at observed-power fraction $\beta P$ (enforcing minimum gain $\sqrt{\beta}$), whereas Berouti's formulation (Fig. 159(b)) floors at noise-PSD fraction $\beta\hat\lambda_d$ (holding a flatter noise-only floor); both suppress musical noise by the same mechanism.

Under nonstationary noise, frozen intro templates miss noise jumps while ungated tracking absorbs speech. **Minima Controlled Recursive Averaging (MCRA)** ([Cohen & Berdugo, 2002](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/SPL_Jan2002.pdf)) tracks the local valley over a $\sim 1\ \mathrm s$ sliding window. It converts the power-to-minimum ratio $r_\ell$ into soft speech-presence probability $p'_\ell$ to adapt retention $\widetilde\alpha_{d,\ell}$ (three-step check in [E10-21](#e10-21)):

$$\begin{aligned}
I_\ell&=\mathbf 1\{r_\ell>\delta\},\qquad
p'_\ell=\alpha_p p'_{\ell-1}+(1-\alpha_p)I_\ell,\\
\widetilde\alpha_{d,\ell}&=\alpha_d+(1-\alpha_d)p'_\ell,\qquad
\hat\lambda_d[k,\ell]=\widetilde\alpha_{d,\ell}\hat\lambda_d[k,\ell-1]+(1-\widetilde\alpha_{d,\ell})P[k,\ell].
\end{aligned}\tag{10-13}$$

In noise-only frames $p'_\ell\to 0$ tracks changes smoothly; during speech $p'_\ell\to 1$ locks the template (at the cost of roughly one window lag after abrupt noise jumps). When noise variance jumps $16\times$ at $1.2\ \mathrm s$ (Fig. 58), speech-polluted templates worsen total error more than $7\times$ over raw input, while frozen intro templates fail after the step.

Frame-$\ell$ theoretical expected noise power under window $g[m]$ appears in Eq. (10-14), and three-term error decomposition into speech distortion $P_d$, residual noise $P_v$, and cross-term $C_{dv}$ appears in Eq. (10-15) (checked in [E10-25](#e10-25)). Listen: [noisy mixture](../codes/chapters/ch10/noise_audio/noise_mixture.wav) | [fixed intro](../codes/chapters/ch10/noise_audio/noise_fixed.wav) | [target-polluted](../codes/chapters/ch10/noise_audio/noise_polluted.wav) | [known variance](../codes/chapters/ch10/noise_audio/noise_known_variance.wav).

- [Clean mathematical reference](../codes/chapters/ch10/noise_audio/noise_reference.wav)
- [Noise component](../codes/chapters/ch10/noise_audio/noise_component.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch10/noise_audio/MANIFEST.json).

$$D_\ell^{\mathrm{known}}=\mathbb E\bigl[|V[k,\ell]|^2\bigr]=\sum_{m=0}^{N-1}\sigma_\ell^2[m]\,g^2[m],\tag{10-14}$$

$$P_e=P_d+P_v+C_{dv}=\frac{1}{N_W}\sum_{n\in W}\bigl(d[n]+v_G[n]\bigr)^2.\tag{10-15}$$

![Figure 58: Same-source nonstationary noise mismatch across fixed, target-polluted, and known-variance statistics](../figures_en/fig58_noise_mismatch.png)

<a name="sec-10-3-3"></a>

#### 10.3.3 Multi-State Coordination: Never Wire One VAD Bit to Everything

Never let a single near-end VAD bit control every module. Combine **near-end speech, far-end tap-history energy, and double-talk status** into a four-state matrix (even after live playback stops, echo tails persist until the full AEC tap history empties):

| Call State | Linear AEC Update | NS Noise PSD | Beam / Spatial Stats | WPE Update | KWS / ASR |
|---|---|---|---|---|---|
| Far-End Only | Update if ref valid and unclipped | Update if residual echo clean | Mask echo sector | Depends on residual echo | Listen post-AEC for barge-in |
| Near-End Only | Hold once ref history zeroes | Soft-gate slow or hold | Update target; guard noise | Normal power-weighted update | Stream to ASR |
| Double-Talk | DTD slows or freezes step | Soft-gate slow or hold | Separate target vs. noise | Avoid naive speech freeze | Protect near-end speech |
| Mutual Silence | Hold to prevent random walk | Update background noise | Update noise SCM | Gate freeze against ill-conditioning | Sleep / low-power KWS |

<a name="sec-10-3-4"></a>

#### 10.3.4 Hysteresis VAD and Decibel-Domain AGC Essentials

**Hysteresis VAD** ([`HysteresisVAD`](../codes/chapters/ch10/core/engineering.py), [E10-02](#e10-02), [E10-15](#e10-15)) computes frame mean-square energy $E_\ell=\frac{1}{B}\sum_{n=0}^{B-1}x_\ell[n]^2$ and $\mathrm{RMS}_\ell=\sqrt{E_\ell}$. It pairs three safeguards: **dual-threshold hysteresis** (onset $>$ continuation stops chatter), **hangover** (keeps soft trailing consonants), and a **pre-roll buffer** (recovers word onsets ahead of trigger). For RNN-based VADs, match their fixed frame size and isolate hidden states per session.

**Peak-Protecting and dB-Domain AGC** ([`PeakProtectAGC`](../codes/chapters/ch10/core/engineering.py), [E10-06](#e10-06), [E10-10](#e10-10), [E10-20](#e10-20)): Blockwise peak protection measures block peak $p_\ell=\max_n|x_\ell[n]|$, smooths with asymmetric attack/release factors, and clamps by $1/p_\ell$ to prevent digital clipping. When changing update period $\Delta t$, rescale smoothing from physical time constant $\tau_g$:

$$\begin{aligned}
E_\ell&=\frac{1}{B}\sum_{n=0}^{B-1}x_\ell[n]^2,\qquad \mathrm{RMS}_\ell=\sqrt{E_\ell},\\
g_\ell^\star&=\min(g_{\max},p_\star/p_\ell),\qquad
g_\ell=\min\bigl((1-\alpha_\ell)g_{\ell-1}+\alpha_\ell g_\ell^\star,\ 1/p_\ell,\ g_{\max}\bigr),\qquad
\alpha_g=1-e^{-\Delta t/\tau_g}.
\end{aligned}\tag{10-16}$$

As Fig. 40 shows, long blocks duck speech ahead of a late burst, while copying a $10\ \mathrm{ms}$ smoothing factor onto $100\ \mathrm{ms}$ blocks slows recovery $10\times$. Listen: [input](../codes/chapters/ch10/audio/agc_blocks_input.wav) | [10 ms blocks](../codes/chapters/ch10/audio/agc_blocks_10ms.wav) | [100 ms blocks](../codes/chapters/ch10/audio/agc_blocks_100ms.wav) | [wrong alpha](../codes/chapters/ch10/audio/agc_blocks_100ms_wrong_alpha.wav).

Production calling stacks operate in the **logarithmic dB domain** across four zones—noise-floor freeze (preventing pause "breathing"), linear makeup gain, soft-knee compression, and a $1\text{--}5\ \mathrm{ms}$ lookahead limiter—while tracking oversampled **True Peak** and **LUFS loudness**. At $48\ \mathrm{kHz}$, a $12\ \mathrm{kHz}$ sine sampled off its peaks shows discrete peak $0.672$ even though the continuous DAC waveform hits $0.95$, clipping analog stages if boosted blindly.

![Figure 40: Blockwise peak-protecting AGC comparison across block sizes and smoothing factors](../figures_en/fig40_agc_blocks.png)

<a name="sec-10-4"></a>

### 10.4 Fixed-Point Arithmetic, Compute, and Power Budgets

<a name="sec-10-4-1"></a>

#### 10.4.1 From Float Prototype to Silicon: True Dynamic Range and Quantization

Porting prototypes to MCUs, earbud DSPs, or NPUs requires passing four checks: dynamic-range scaling, wide accumulators, nonlinear lookup tables, and neural quantization. Align with **Fig. 107(b)'s broken-axis dynamic-range ruler** from §10.2.1:

| Numeric Format | Full-Scale / LSB Dynamic Range | Precision Structure and Audio Impact |
|---|---:|---|
| Typical Acoustic Scene | $\sim 100\ \mathrm{dB}$ | Spans quiet room floor to loud close speech |
| **`Q1.15` (16-bit fixed)** | **$90.3\ \mathrm{dB}$** | 1 sign + 15 fractional bits, step $2^{-15}$; full-scale sine $\mathrm{SQNR}=98.1\ \mathrm{dB}$ ($+7.78\ \mathrm{dB}$ higher); prone to overflow and square underflow |
| **`Q1.31` (32-bit fixed)** | **$186.6\ \mathrm{dB}$** | 1 sign + 31 fractional bits; ample headroom for covariances and filter states |
| **`FP32` (32-bit float)** | **$\sim 1528\ \mathrm{dB}$** (right axis) | **24-bit mantissa** gives $144.5\ \mathrm{dB}$ local precision; **8-bit exponent** spans $\sim 1528\ \mathrm{dB}$ virtually scaling-free |

Raw `Q1.15` squaring suffers a severe underflow cliff for PSDs and SCMs. Under round-to-nearest-even ($\operatorname{rne}$), codes $|X|\le 128$ square to $128^2/2^{15}=0.5\to 0$, zeroing every bin below **$-48.2\ \mathrm{dBFS}$** ($-45.2\ \mathrm{dBFS}$ under truncation) and turning covariances rank-deficient! Integer DSPs therefore use **Block Floating-Point (BFP)**: an entire $N$-bin frame shares one integer exponent $e_{\mathrm{blk}}$, left-shifting out redundant sign bits (keeping guard bits) so weak $-42\ \mathrm{dBFS}$ blocks gain $4096\times$ finer squaring resolution.

For edge neural models, $4\times$ smaller `INT8` static quantization can hurt SI-SDR across wide spectral dynamic ranges and only speeds up execution if hardware provides native `INT8` dot-product instructions. Audio front ends usually pair **per-channel symmetric weight quantization, quantization-aware training (QAT), and `W8A16` mixed precision** on input/output spectral layers and recurrent gates ([ONNX Runtime quantization guide](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)).

**`Q1.15` wide-accumulator multiply-add and saturation rules** `[★★ Advanced]` (worked in [E10-05](#e10-05)): taking an inner product of `Q1.15` codes $X_i,H_i\in[-32768,32767]$ produces `Q2.30` products $X_iH_i$, which must accumulate losslessly in a 64-bit register and shift right by 15 bits once at the end with round-to-nearest-even and 16-bit saturation:

$$A=\sum_i X_i H_i,\qquad y_{\mathrm{real}}=A/2^{30},\qquad Y=\operatorname{sat}_{16}\!\bigl(\operatorname{rne}(A/2^{15})\bigr).\tag{10-17}$$

Rounding every term early crushes small signals to zero, while a 32-bit accumulator wraps sign on just two $(-32768)^2=2^{30}$ terms. Truncating libraries like CMSIS-DSP differ from round-to-even by at most $1\ \mathrm{LSB}$.

##### Edge Real-Time Neural Speech Enhancement Evolution and Explicit Cache Budgets

Post-beamformer single-channel enhancement evolved through four generations between 2018 and 2026, moving from psychoacoustic band gains to ultralight complex spectral mapping co-designed with hardware wall-clock speed. The table below summarizes flagship edge architectures and verified benchmarks:

| Flagship Edge Model | Core Mechanism and Innovation | Rate / Latency | Params / Compute | Verified Deployment Highlights and Limits |
|---|---|---|---|---|
| **RNNoise** ([Valin, 2018](https://arxiv.org/abs/1709.08243)) | 22 Bark real gains + 3-layer GRU + pitch comb filter | 48 kHz / 10–20 ms | `~85K` / `~40 MMAC/s` | Zero-`malloc` C89 pioneer; coarse bands, no phase restoration |
| **PercepNet-AEC** ([Valin et al., 2021](https://arxiv.org/abs/2102.05245)) | Linear AEC + ERB perceptual gains + pitch comb post-filter | 16/48 kHz / $\le 40\ \mathrm{ms}$ | Light Conv+GRU | ICASSP 2021 winner, `~5.2%` of one x86 core; limited phase recovery |
| **DeepFilterNet2 / 3** ([Schröter et al., 2022](https://arxiv.org/abs/2205.05474); [2023](https://arxiv.org/abs/2305.08227)) | Stage 1: 32-band ERB gains; Stage 2: low-band 96-bin 5-frame complex Deep Filtering | 48 kHz / 20–40 ms | `2.13M` / `~350 MMAC/s` | Rust/PipeWire 48 kHz desktop standard, CPU RTF `~0.04`; heavy for MCUs |
| **GTCRN** ([Rong et al., 2024](https://arxiv.org/abs/2308.15165)) | ERB compression (257→129) + SFE + GT-Conv (TRA) + DPGRNN | 16 kHz / 32 ms | **`48.2K`** (`23.7K` slim) / **`33.0 MMAC/s`** | **3 explicit caches total `70.5 KiB`**; Cortex-M55 W8A16 RTF `<0.35` |
| **ULCNet / Fast-ULCNet** ([Shetu et al., 2023](https://arxiv.org/abs/2312.08132); [Larraza et al., 2026](https://arxiv.org/abs/2601.14925)) | Feature reorientation + causal conv; Fast variant adopts Comfi-FastGRNN | 16 kHz / 32 ms | `685K` → `338K` / `97 MMAC/s` | Cortex-A53 RTF `~0.127`; Fast-ULCNet cuts RTF another `33%–35%` |
| **FSPEN** (Samsung, ICASSP 2024) | Parallel full-band envelope + subband harmonic encoders + grouped bottleneck | 16 kHz / short causal | `~79K` / `~89 MMAC/s` | VB-DEMAND PESQ `2.97`; tailored for sub-100K wearables |
| **FastEnhancer** ([Ahn et al., 2026](https://arxiv.org/abs/2509.21867)) | Regular causal encoder/decoder + RNNFormer (time GRU + freq MHSA) | 16/48 kHz / 32 ms | `22K` (T) to `1.1M` (L) | Avoids fragmented grouped ops; Tiny 22K hits M5 RTF **`0.0058`**, PESQ `3.06` |
| **`faster-enhancer.c`** ([Kim, 2026](https://arxiv.org/abs/2607.25350)) | Dependency-free C11 + 6 SIMD W8A8 kernels for 48 kHz FastEnhancer-M | 48 kHz / causal | Weights `565,108 B` / ctx `432,384 B` | Zero `malloc` + 128-frame warmup; M2 RTF **`0.069`** (**`3.3×`** vs. ORT), S23+ `0.096` |
| **CleanUMamba / RT-SEMamba** ([2024](https://arxiv.org/abs/2410.11062); [2026](https://arxiv.org/abs/2608.12099)) | Pruned causal time-domain Mamba (442K); 8→1 distilled causal TF-Mamba | 16 kHz / 25 ms | `442K`; `1.05M` (student) | $O(1)$ constant state memory; RT-SEMamba edge CPU RTF `0.11` |

Keep **FastEnhancer (SNU, ICASSP 2026)** and **`faster-enhancer.c` (Hanyang Univ., 2026)** distinct. The former introduces five 16 kHz scales (Tiny 22K to Large 1,105K, VB-DEMAND PESQ `3.06`–`3.16`), proving that low paper MACs do not guarantee fast CPU wall-clock execution. The latter is an independent pure-C11 runtime for the 48 kHz Medium model (macOS arm64 static library `~162 KiB`) using per-frame dynamic W8A8 and fused NEON/AVX2 kernels for a `3.3×` speedup over FP32 ONNX Runtime. Never mix their 16 kHz and 48 kHz RTF figures.

Take MCU/DSP benchmark **GTCRN** at $16\ \mathrm{kHz}$, $N=512$ ($F=257$), and $H=256$ ($16\ \mathrm{ms}$). Its strictly causal streaming tensor flow and on-chip state cache account down to the exact byte:

```text
mix [1, 257, 1, 2] (Pure-Real Re/Im, 2,056 B)
  |-> ERB Compress (257->129) -> SFE (3-bin unfold)
  |-> Causal Enc + GT-Conv (TRA) <-> conv_cache [2,1,16,16,33] (67,584 B)
  |                              <-> tra_cache  [2,3,1,1,16]   (384 B)
  |-> 2x DPGRNN (Bi-Freq + Time) <-> inter_cache [2,1,33,16]   (4,224 B)
  +-> Causal Dec + ERB Restore -> CRM [1, 257, 1, 2] -> Host Real Mul
```

All three explicit state tensors total **`72,192 B` (`70.5 KiB` FP32)**, fitting completely inside Cortex-M55 or HiFi 5 tightly coupled SRAM with zero external DDR jitter. Run [`micro_toys/toy17_causal_streaming_cache.py`](../micro_toys/toy17_causal_streaming_cache.py) (`--verify --en`) to verify pure-NumPy dilated causal Conv1D + GRU shift caches. Frame-by-frame streaming matches full-utterance inference to **`0.00e+00`** ($<10^{-12}$) with `0.0` future leakage, whereas resetting caches every 8 frames spikes error to `0.489` and symmetric padding leaks `0.508` from future frames.

![Figure 283: GTCRN 48.2K streaming architecture with 70.5 KiB state cache breakdown and faster-enhancer.c single-core RTF](../figures_en/fig283_gtcrn_and_fastenhancer_arch.png)

Figure 283 is an independent redraw based on Rong et al. (2024, `arXiv:2308.15165`), Ahn et al. (2026, `arXiv:2509.21867`), and Kim (2026, `arXiv:2607.25350`). The upper panel breaks down GTCRN's three explicit on-chip streaming caches totaling `70.5 KiB`, while the lower panels compare the pure-C11 dynamic W8A8 `faster-enhancer.c` runtime against FP32 ONNX Runtime single-core CPU RTF.

##### Edge Quantization Safeguards, Pure-Real ONNX Export Contract, and Platform Budgets

Image pixels occupy a narrow $[0,255]$ range, whereas speech STFT magnitudes span $80\text{--}100\ \mathrm{dB}$. **Naive full-network static PTQ W8A8 frequently collapses on speech front ends.** A static step $\Delta_a=A_{\max}/127$ crushes $-40\ \mathrm{dBFS}$ weak consonants onto integer levels `0` and `±1`. Worse, in a GRU update $\vec h_\ell=(1-\vec z_\ell)\odot\vec h_{\ell-1}+\vec z_\ell\odot\tilde{\vec h}_\ell$, silence drives $z_{\ell,i}\to 0$ so coarse 8-bit rounding bias integrates indefinitely and saturates hidden states over long calls. Production deployment therefore splits into two hardware-matched paths:

1. **W8A16 Static Fixed-Point (Cortex-M55 Helium / Cadence HiFi 5 DSP / Ampere `sm_80` Compatibility)**: Per-output-channel symmetric `int8` weights ($s_{w,c}=\max_j|W_{c,j}|/127$) pair with symmetric `int16` activations ($z_a\equiv 0$, $\sim 96\ \mathrm{dB}$ dynamic range). HiFi 5 executes 32 `8×16` MACs per cycle. CMSIS-NN and TFLM rescale outputs purely in integer math using $M_c=s_a s_{w,c}/s_y\approx M_{0,c}\cdot 2^{-(31+n_c)}$:
   $$\mathrm{acc}_c=b_c^{(q)}+\sum_{j=1}^{K}W_{c,j}^{(q)}a_j^{(q)}\in\mathrm{int64},\qquad y_c^{(q)}=\operatorname{clip}\!\Big(\operatorname{RShiftRound}\!\big(\operatorname{SDHM}(\mathrm{acc}_c,M_{0,c}),\,n_c\big),\,-32768,\,32767\Big).$$
   Switch to 64-bit accumulators when layer width $K>512$ to avoid `int32` overflow. Cloud GPUs also split by architecture: Ampere A800 (`sm_80`) uses BF16 or W8A16/W4A16 rather than native FP8.
2. **W8A8 Per-Frame Dynamic Activation Quantization + FP16 States (`faster-enhancer.c` Paradigm)**: On mobile or desktop CPUs with NEON `SDOT`/`I8MM` or AVX2 `VPMADDUBSW`, compute activation scale live per frame via $s_a[\ell]=\max(\|\vec a[\ell]\|_\infty,\varepsilon_q)/127$ ($\varepsilon_q=10^{-8}$ guards silent frames against `NaN`) with zero calibration set. Restricting weights and activations to $[-127,127]$ guarantees $2\times(-127)^2=32258<32767$, preventing `int16` pairwise overflow. Fusing dequantization with GRU gates and storing recurrent plus convolution states in `FP16` eliminates long-stream drift.

**INT8 Sensitivity Whitelist and Layerwise Audit**: Under both PTQ and QAT, fold BatchNorm into preceding convolutions ($\tilde W=\gamma W/\sqrt{\sigma^2+\varepsilon}$) first, then keep four sensitive operator groups on an **FP32 / FP16 whitelist** (rolling back any layer whose quantization drops SI-SDR by over `0.5 dB`):
- STFT / iSTFT windows and FFT kernels (executed natively on the host hardware FFT);
- First-layer complex spectral compression inputs and final-layer complex mask or phase reconstruction;
- `LayerNorm`, `GroupNorm`, and small-variance channel statistics;
- Cross-frame recurrent hidden states (GRU/LSTM/Mamba SSM states) and energy-gating scalars.

**Pure-Real ONNX Export Contract**: Embedded NPU and DSP compilers (CMSIS-NN, HiFi 5 NNLib, TFLM, and many edge delegates) reject `Complex64` tensors and dynamic `torch.stft/istft`. Production streaming exports obey three rules: (1) move windowing and rFFT/irFFT to the host DSP or decompose them into real/imaginary `Conv1d`/`MatMul` branches so only real `[1, F, 1, 2]` tensors flow inside the graph, expanding complex masking $(X_r+\mathrm{j}X_i)(M_r+\mathrm{j}M_i)$ into four real multiplies and two adds:
$$Y_r=X_r M_r-X_i M_i,\qquad Y_i=X_r M_i+X_i M_r;$$
(2) expose every causal convolution buffer, GRU hidden state, and sliding KV-cache as explicit graph I/O $(\mathbf Y_\ell,\mathcal S_\ell)=f_{\mathrm{ONNX}}(\mathbf X_\ell,\mathcal S_{\ell-1})$ for lock-free multi-session reuse; and (3) verify offline-vs.-streaming parity to $\max|\mathbf Y_{\mathrm{off}}-\mathbf Y_{\mathrm{stream}}|<10^{-5}$.

On general-purpose CPUs, naive `session.run()` copies state tensors every frame and spawns thread synchronization jitter on tiny matrices. Pin single-thread execution and use **ONNX Runtime `I/O Binding` ping-pong zero-copy buffers**:

```python
class StreamingOnnxRunner:
    def __init__(self, onnx_path: str, state_specs: dict[str, tuple[int, ...]]):
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1  # Avoid thread-pool spin jitter on tiny frames
        opts.inter_op_num_threads = 1
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.sess = ort.InferenceSession(onnx_path, opts, providers=["CPUExecutionProvider"])
        self.ping = {k: np.zeros(s, dtype=np.float32) for k, s in state_specs.items()}
        self.pong = {k: np.zeros(s, dtype=np.float32) for k, s in state_specs.items()}
        self.out_spec = np.zeros((1, 257, 1, 2), dtype=np.float32)
        self.toggle = 0

    def step(self, frame_re_im: np.ndarray) -> np.ndarray:
        in_s, out_s = (self.ping, self.pong) if self.toggle == 0 else (self.pong, self.ping)
        io = self.sess.io_binding()
        io.bind_cpu_input("mix", frame_re_im)
        for k in in_s:
            io.bind_cpu_input(f"{k}_in", in_s[k])
            io.bind_cpu_output(f"{k}_out", out_s[k])
        io.bind_cpu_output("enh", self.out_spec)
        self.sess.run_with_iobinding(io)
        self.toggle ^= 1  # O(1) ping-pong swap with zero memory copy
        return self.out_spec
```

![Figure 244: Pure-real ONNX operator rewrite, mixed quantization whitelist, and zero-copy real-time deployment pipeline](../figures_en/fig244_real_onnx_w8a16_ort_deploy_flow.png)

Figure 244 traces the end-to-end edge deployment workflow from PyTorch export to silicon execution, covering real/imaginary spectral rewriting, explicit state I/O, precision-sensitive operator whitelists, and W8A16 versus dynamic W8A8 branching. It also highlights single-thread affinity and `I/O Binding` ping-pong execution for zero-copy streaming.

The budget table below maps four common edge platforms to their on-chip memory, quantization sweet spots, and power envelopes:

| Embedded Runtime Platform | On-Chip Memory (SRAM / TCM) | Primary Quantization & Op Limits | Typical Power | Target Models & Hardware Reference |
|---|---|---|---|---|
| **XMOS XU316** (16 deterministic cores) | `512 KiB` SRAM (hard cap without DDR) | `Q1.31` / `Q1.15` vector math; no heavy NN core | `~80–180 mW` | PDM decimation + linear AEC + MVDR + light KWS/VAD co-processor |
| **TFLM + Cortex-M55 / Ethos-U55** | `256 KiB–2 MiB` SRAM | CMSIS-NN **W8A16** / W8A8; no `Complex64` | `~15–80 mW` | Wearables and IoT; GTCRN (48.2K, `70.5 KiB` state) M55 RTF `<0.35` |
| **Cadence HiFi 5 DSP** (audio island) | `512 KiB–4 MiB` TCM | Native 32×(`8×16`) MAC/cycle, ideal for **W8A16** | `~20–120 mW` | Phones, bars, TWS: AEC + BF + Align-ULCNet / GTCRN |
| **Mobile / Desktop CPU (ORT / C11)** | Shared DRAM (watch L1/L2 hits) | FP32 or dynamic **W8A8** (NEON `SDOT`/AVX2) | `~150 mW–2 W` | DeepFilterNet3, FastEnhancer; [MacBook Air latency archive](../codes/chapters/ch10/examples/macbook_audio_latency/README.md) verifies `39.9999 ms` differential step |

<a name="sec-10-4-2"></a>

#### 10.4.2 Compute Metrics, $\mathrm{RTF}_{\mathrm{cpu}}$ Rules, and Two-Stage Wake Power

Keep three workload metrics distinct: algorithm math (**MMAC/s**), ISA-dependent instructions (**MIPS**, not comparable across chips), and measured time ratio—**real-time factor $\mathrm{RTF}_{\mathrm{cpu}}$**. When streaming call $i$ advances $H_i$ fresh samples ($T_i=H_i/f_s$) in service time $s_i$:

$$T_i=\frac{H_i}{f_s},\qquad
\mathrm{RTF}_{\mathrm{cpu},i}=\frac{s_i}{T_i},\qquad
\mathrm{RTF}_{\mathrm{cpu,all}}=\frac{\sum_i s_i}{\sum_i T_i}.\tag{10-18}$$

Enforce four denominator rules for $\mathrm{RTF}_{\mathrm{cpu}}$. First, **divide by hop $H$, never window $N$**: a $32\ \mathrm{ms}$ window stepping every $8\ \mathrm{ms}$ in $4\ \mathrm{ms}$ runs at $\mathrm{RTF}_{\mathrm{cpu}}=4/8=0.50$, not $4/32=0.125$. Second, **never multiply duration by channel count $M$**. Third, **aggregate variable utterances by total compute over total duration**. Fourth, **exclude zero-padding**.

The budget below covers a classic $4$-mic, $16\ \mathrm{kHz}$, $N=512$, $H=128$ ($125\ \mathrm{frames/s}$) `FP32` front end (1 complex MAC $=4$ real MACs, RFFT $=1.25N\log_2 N$ real MACs):

| Front-End Module | Configuration Notes | Compute (MMAC/s) | SRAM (KiB) |
|---|---|---:|---:|
| STFT / iSTFT | 4 analysis + 1 synthesis (512-pt RFFT + window) | $3.92$ | $24.0$ |
| Linear PBFDAF AEC | $M=4$, $128\ \mathrm{ms}$ tail (16 blocks, 256-pt) | $11.14$ | $86.1$ |
| MVDR / GEV Beamformer | $M=4$, packed Hermitian dual SCMs + per-frame $4\times 4$ solve | $13.36$ | $48.2$ |
| Mono Post-Processing | RES/NLP + MCRA + time-domain AGC | $0.84$ | $8.3$ |
| **Front-End Total** | Solving weights every 4 frames lowers total to $\approx 23.5\ \mathrm{MMAC/s}$ | **$29.26$** | **$166.6$** |

Linear AEC and beamforming consume over $80\%$ of compute and SRAM. Adding a lightweight 2-layer GRU post-filter typically adds $5\text{--}15\ \mathrm{MMAC/s}$ and $40\text{--}120\ \mathrm{KiB}$ of tensor arena.

For battery-powered wearables (energy $E=VC_{\mathrm{Ah}}$, usable efficiency $\eta$), runtime scales as $t\approx E\eta/P_{\mathrm{avg}}$. Products therefore use **two-stage wake**. An always-on microwatt domain runs one mic, lightweight VAD/Stage-1 KWS, and a $500\text{--}800\ \mathrm{ms}$ pre-roll buffer ($P_{\mathrm{aon}}=1.5\ \mathrm{mW}$). Triggers wake the full array ($P_{\mathrm{active}}=180\ \mathrm{mW}$, duty cycle $d=2\%$), cutting average power over $35\times$:

$$t\approx\frac{E\,\eta}{P_{\mathrm{avg}}},\qquad
P_{\mathrm{avg}}=P_{\mathrm{aon}}+d\cdot P_{\mathrm{active}}.\tag{10-19}$$

<a name="sec-10-4-3"></a>

#### 10.4.3 The "False Green Light" Trap: Coupling Throughput, Queues, RAM, and Battery

An average $\mathrm{RTF}_{\mathrm{cpu}}<1$ is a classic **false green light**. Trace six frames on a serial worker: $4$-mic $16\ \mathrm{kHz}$ `float32` arrives every $10\ \mathrm{ms}$ ($2.5\ \mathrm{KiB}$/frame) with a $10\ \mathrm{ms}$ deadline and capacity $3$. Frame 2 spikes to $25\ \mathrm{ms}$ on a cache miss or matrix solve, while all other frames take $4\ \mathrm{ms}$ ([E10-04](#e10-04), [E10-14](#e10-14), [E10-23](#e10-23)):

$$\begin{aligned}
b_i&=\max(a_i,c_{i-1}),\qquad c_i=b_i+s_i,\qquad \ell_i=c_i-a_i,\\
M_{\mathrm{peak}}&=M_0+\max_t\sum_{j\in\mathcal A(t)}m_j.
\end{aligned}\tag{10-20}$$

| Frame | Arrival (ms) | Start (ms) | Finish (ms) | Response $\ell_i$ (ms) | Miss ($>10\ \mathrm{ms}$)? |
|---:|---:|---:|---:|---:|---|
| 0 / 1 | 0 / 10 | 0 / 10 | 4 / 14 | 4 / 4 | No / No |
| **2** | **20** | **20** | **45** | **25** | **Yes (spike source)** |
| **3 / 4** | 30 / 40 | 45 / 49 | 49 / 53 | **19 / 13** | **Yes / Yes (backlog)** |
| 5 | 50 | 53 | 57 | 7 | No (backlog cleared) |

Mean $\mathrm{RTF}_{\mathrm{cpu}}=45/60=0.75<1$, peak SRAM is $667.5\ \mathrm{KiB}$, and battery runtime is $6.23\ \mathrm h$—every summary metric looks green, yet three straight frames miss their $10\ \mathrm{ms}$ deadline and glitch! Figure 160 exposes both real-time traps side by side: dividing by window $N$ to hide overload, and non-preemptive background tasks blocking high-priority audio frames:

![Figure 160: Real-time frame hop deadlines, RTF denominator trap, and thread scheduling Gantt chart](../figures_en/fig160_realtime_frame_rtf_gantt.png)

When benchmarking edge neural models on real boards, verify five items. First, warm up first (such as `faster-enhancer.c`'s 128-frame silent warmup) to separate cold-start from steady-state $\mathrm{p50/p95/p99}$ latency, and cap `intra_op`/`inter_op` thread-pool spinning so inference does not starve audio cores. Second, budget real SRAM `tensor arena` peak (persistent states, activations, and scratch buffers) rather than weight file size alone. Third, exclude trailing zero-padding flush frames from the $\mathrm{RTF}_{\mathrm{cpu}}$ denominator, and in paced benchmarks log per-frame pure service time instead of wall-clock time containing inter-frame sleep. Production audio threads typically enforce steady-state $\mathrm{RTF}_{\mathrm{mean}}\le 0.35$ and $\mathrm{RTF}_{\mathrm{p99}}\le 0.70$, keeping $30\%$ headroom for thermal throttling and nested interrupts.

<a name="sec-10-5"></a>

### 10.5 Book-Wide Evaluation Metrics Suite (Canonical Reference)

> **Canonical Reference Notice**: This section unifies objective and subjective speech quality standards, **multi-speaker overlap WER metrics (`cpWER / tcpWER / ORC-WER / sa-WER`)**, and automated scorer blind spots across the entire book. Chapters 8, 11, and 15 link directly here. Latest 2026 standard editions and challenge calendars live in the [Living Ecosystem Yearbook §3](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions).

No single metric defines front-end success. Release sign-off requires a four-axis matrix covering task accuracy, calling quality, spatial continuity, and real-time budgets:

| Evaluation Target | Core Metrics | What a Single Score Misses |
|---|---|---|
| AEC | `ERLE`, double-talk attenuation & $\mathrm{TELR}_{\mathrm{dt}}$, recovery time | High single-talk ERLE hides double-talk voice chopping |
| Localization / Tracking | Angular RMSE, `OSPA / GOSPA`, `MOTA / IDSW` | Unlabeled OSPA misses cross-frame ID swaps (see §9.3.3) |
| Beamforming / Separation | [SI-SDR / CI-SDR](08_speech-separation.md#sec-8-5), `cpWER / tcpWER / ORC-WER / sa-WER` | SI-SDR breaks on $1\text{--}2$ sample shifts and ignores sign flips |
| Diarization | `DER`, `JER` (lock collar and overlap rules) | Accurate speaker timestamps do not guarantee clean transcription |
| Enhancement / Calling | `STOI / ESTOI`, **POLQA (P.863)**, P.835 / P.808 human listening | Withdrawn `PESQ (P.862)` is legacy-only; MOS predictors never replace human sign-off |
| Real-Time System | Critical-path $\mathrm{p50/p99}$, $\mathrm{RTF}_{\mathrm{cpu}}$, frame drops, power | Mean $\mathrm{RTF}_{\mathrm{cpu}}<1$ does not guarantee glitch-free streaming |

#### Multi-Speaker Overlap WER: One 4-Word "Four Seasons" Mental Check

In overlapping meetings, "WER" is never unique. One **4-word mental check** separates all four meeting WER metrics instantly:

> Speaker A says **"Spring, Autumn"** while Speaker B simultaneously says **"Summer, Winter"**—4 words in total (2 separate short utterances per speaker, giving $U=4$ reference utterances). The system transcribes all four words accurately, yet swaps their output channels halfway through:
>
> - **Slot 1 outputs**: "Spring, **Winter**" | **Slot 2 outputs**: "Summer, **Autumn**."
>
> Those exact same four recognized words yield four completely different scores:
>
> 1. **`ORC-WER` (Optimal Reference Combination WER) = $0\%$**: Assigns each of the $U=4$ reference utterances freely to any output slot, checking only whether words were recognized and ignoring mid-session swaps (note: merging each speaker's two words into $U=2$ longer reference utterances prevents mid-utterance splitting and raises `ORC-WER` to $50\%$).
> 2. **`cpWER` (Concatenated Minimum-Permutation WER) = $50\%$**: Concatenates each speaker's whole session into one reference and allows **only one** global slot permutation, penalizing mid-session swaps ($2$ of $4$ words wrong).
> 3. **`tcpWER` (Time-Constrained `cpWER`)**: Adds a timestamp collar (e.g., $5\ \mathrm s$) onto `cpWER` so a word spoken five minutes earlier cannot falsely align now (CHiME-8 and NOTSOFAR-1 primary metric; standardized in open-source **MeetEval**, [von Neumann et al., 2023](https://arxiv.org/abs/2307.11394); [2025](https://arxiv.org/abs/2508.02112)).
> 4. **`sa-WER` (Speaker-Attributed WER) = $50\%$ (or $100\%$ if enrolled speaker IDs are swapped!)**: Scores strictly against fixed speaker identities with zero cross-speaker permutation.

For $S$ true speakers with references $\{R_s\}_{s=1}^S$, total words $N_{\mathrm{ref}}=\sum_{s=1}^S|R_s|>0$, and $K$ anonymous output streams $\{H_k\}_{k=1}^K$ (padded to $M=\max(S,K)$, permutation set $\mathcal P_M$) or named streams $\{\hat H_s\}$ over label union $\mathcal S_{\mathrm{all}}$, with word edit distance $\mathcal D(\cdot,\cdot)$:

$$\begin{aligned}
\mathrm{cpWER}&=\frac{1}{N_{\mathrm{ref}}}\min_{\pi\in\mathcal P_M}\sum_{s=1}^M\mathcal D\!\bigl(R_s,\,H_{\pi(s)}\bigr),\\
\mathrm{ORC\text{-}WER}&=\frac{1}{N_{\mathrm{ref}}}\min_{\vec z\in\{1,\dots,K\}^U}\sum_{k=1}^K\mathcal D\!\bigl(R_k^{\mathrm{orc}}(\vec z),\,H_k\bigr),\\
\mathrm{sa\text{-}WER}&=\frac{1}{N_{\mathrm{ref}}}\sum_{s\in\mathcal S_{\mathrm{all}}}\mathcal D\!\bigl(R_s,\,\hat H_s\bigr).
\end{aligned}\tag{10-21}$$

#### Calling Certification Matrix and Four Automated-Scorer Blind Spots

Hands-free calling certification combines ITU-T standards to close single-metric loopholes (edition tracking in the [Living Ecosystem Yearbook §3](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions)):

- **ITU-T P.340 (Double-Talk Duplex Classification)**: Jointly checks send/receive double-talk attenuation and double-talk echo loss $\mathrm{TELR}_{\mathrm{dt}}$ ([E10-28](#e10-28)). Whole-segment teaching approximations appear in Eq. (10-22), with historical Type 1/2a/2b/2c send limits $3/6/9/12\ \mathrm{dB}$ and receive limits $3/5/8/10\ \mathrm{dB}$:

$$A_{\mathrm{H,S,dt}}=20\log_{10}\!\left(\frac{u_{\mathrm{S,st}}}{u_{\mathrm{S,dt}}}\right),\qquad
A_{\mathrm{H,R,dt}}=20\log_{10}\!\left(\frac{u_{\mathrm{R,st}}}{u_{\mathrm{R,dt}}}\right).\tag{10-22}$$

- **ITU-T P.501 / P.57 / P.58**: P.501 Composite Source Signals ($350\ \mathrm{ms}$ periods of voiced-like speech, pseudo-noise, and silence—distinct from Continuous Speech Separation CSS) excite AEC and AGC reproducibly. P.58 HATS and P.57 artificial ears standardize acoustic test fixtures.
- **ITU-T P.835 / P.808 / P.863**: P.835 rates `SIG / BAK / OVRL` in three separate passes; P.808 screens crowdsourced raters using gold and trapping clips ([E10-28](#e10-28)); **P.863 (POLQA)** supersedes withdrawn P.862 (PESQ).

When wiring automated scorers (`POLQA`, `ViSQOL v3`, `STOI/ESTOI`, `DNSMOS`, `AECMOS`, `NISQA`, `UTMOS`, `SCOREQ`, `SigMOS`) into CI, guard against **input rules and four inherent blind spots**:

1. **Valid Input Bounds**: All-zero silence or ultra-short active spans crash intelligibility tools or return sentinel floors; challenge scripts like `AECMOS` skip fixed convergence prefixes, so custom recordings need explicit active windows.
2. **Hidden Latency via Time Alignment**: POLQA and ViSQOL align waveforms internally and cannot detect $300\ \mathrm{ms}$ queue lag; always measure latency directly via timestamps or loopback.
3. **Mono Downmix Erases Spatial Cues**: Most objective scorers downmix to mono, missing off-axis steering errors and binaural ITD/ILD distortion.
4. **Generative "Phoneme Hallucination" and Per-Clip Peak Normalization**: Diffusion enhancers at very low SNR can invent fluent-sounding wrong words with high `DNSMOS` (always pair with ASR WER). Listening comparisons must share **one fixed linear export gain**—per-clip peak normalization boosts $-20\ \mathrm{dB}$ residual echo right back to full volume.

![Figure 301: ICASSP 2023 DNS5 Challenge 48 kHz personalized enhancement blind-test results](../figures_en/fig301_paper_dns5_challenge.png)

Figure 301 reproduces the official ICASSP 2023 DNS5 Challenge blind-test leaderboards for Track 1 (headset) and Track 2 (speakerphone), pairing subjective ITU-T P.835 `SIG / BAK / OVRL` ratings with downstream word accuracy `WAcc` to show why single perceptual scores are insufficient (Source: Dubey et al., `arXiv:2303.11510`, Fig. 1, CC BY 4.0).

##### Acoustic Lab Fixtures and Industrial Certification Thresholds

Before mass production, phones, conference bars, headsets, and vehicles pass repeatable tests inside standardized acoustic labs. Standard test rigs combine three elements: a **full or hemi-anechoic chamber** (noise floor typically $\le 15\text{--}20\ \mathrm{dB(A)}$), an **ITU-T P.58 HATS** artificial head and torso calibrated at the mouth and ear reference points (MRP/ERP) to reproduce human head diffraction, and a **spatial background-noise playback array**. That noise rig evolved from 4-speaker **ETSI ES 202 396-1** to 8-speaker spatially equalized **ETSI TS 103 224**, which reproduces realistic pub, road, cafeteria, and office fields and drives `3QUEST` scores (`S-MOS`, `N-MOS`, `G-MOS`).

The matrix below summarizes test fixtures, hard pass thresholds, and frequent certification failure modes across four major standards:

| Certification Program | Target Devices & Fixtures | Core Quantitative Thresholds | Frequent Production Failure Modes |
|---|---|---|---|
| **Microsoft Teams Rooms (v5.0+) / Zoom Rooms** | Video bars, ceiling arrays, speakerphones; HEAD acoustics / TÜV labs | Maps **ITU-T P.340** (Cat 1 double-talk $A_{\mathrm{H,S,dt}}\le 3\ \mathrm{dB}$), WB/SWB `TCLw ≥ 46 dB`, POLQA, $3\text{--}5\ \mathrm m$ $0^\circ\text{--}360^\circ$ pickup uniformity; bidirectional hardware mute sync | Glass-wall early reflections make DOA/camera jump between talker and reflection; missing UAC2 AEC flag triggers double AEC chopping; Zoom certifies mic + DSP + speaker as one locked bundle |
| **3GPP TS 26.131 / TS 26.132 (Rel-18 / 19)** | 5G VoNR / VoLTE handsets; P.58 HATS handheld (HFRP) and hands-free (HHF) | Send/receive loudness ratings `SLR / RLR`, sidetone `STMR`, idle channel noise, `TCLw`, double-talk attenuation, and Rel-18/19 IMS/MTSI jitter and clock accuracy | SmartPA thermal dynamic compression shifts echo gain and breaks AEC; palm partially covering secondary mic ruins dual-mic phase and level balance |
| **ITU-T P.1100 / P.1110 / P.1140** | Automotive NB (P.1100) and WB (P.1110) hands-free plus eCall emergency (P.1140) | Parked and $60/100/120\ \mathrm{km/h}$ cabin road noise with seated HATS: single-talk `TCLw ≥ 46–50 dB`, double-talk transparency, background suppression, and P.1140 emergency intelligibility | Open-window low-frequency wind buffeting trips voice gating; navigation or chime audio routed outside the final amplifier AEC reference mix |
| **ITU-T P.1150** | In-car communication (ICC) amplifying front-row speech to rear seats | Hard acoustic mouth-to-ear latency cap **$\Delta_{Rx} < 15\ \mathrm{ms}$**, listening effort $\mathrm{MOS_{LE}}\ge 1.75$, and closed-loop howling margin $\mathrm{MSG}\ge 6\ \mathrm{dB}$ | Sharing buffers with 20–40 ms ASR pipelines pushes delay past 20 ms and causes hollow comb ringing; requires an isolated ultra-short-hop bypass |

##### Modern No-Reference Metrics, URGENT 2025 Benchmark, and Statistical CI Gates

Alongside full-reference scores (`SI-SDR`, `STOI`, `POLQA`, and legacy `PESQ` comparisons), 2022–2026 industrial workflows rely on no-reference perceptual models and multi-distortion benchmarks:

- **No-Reference Speech and Echo Scorers**: **DNSMOS P.835** ([Reddy et al., 2022](https://arxiv.org/abs/2110.01763)) predicts `SIG / BAK / OVRL`; **AECMOS** ([Purin et al., 2022](https://arxiv.org/abs/2110.03010)) ingests mic, far-end reference, and output jointly to rate Echo removal and Degradation separately, catching clear leaked echo missed by DNSMOS; **NISQA** diagnoses noisiness, coloration, discontinuity, and loudness across calling impairments.
- **URGENT 2025 Multi-Distortion Universal Benchmark** ([Saijo et al., 2025](https://arxiv.org/abs/2505.23212); [2025 lessons](https://arxiv.org/abs/2506.01611)): Spans $8\text{--}48\ \mathrm{kHz}$ sampling rates and **seven combined distortions** (additive noise, reverberation, clipping, bandwidth limitation, codec artifacts, packet loss, and wind), jointly ranking fidelity, MOS predictors, speaker similarity, and ASR WER. As heard in [Primary Clinic G09](#clinic-g09) `fileid_8` (`6.1 dB` noise + clipping + BWE + MP3), discriminative front ends preserve WER but sound dull at extreme SNR, pure generative models risk phoneme hallucination, and **hybrid discriminative-generative systems (`T2`, raising SRMR from `13.91 dB` to `18.88 dB`)** achieve the strongest overall balance.
- **Multi-Speaker Meeting Evaluation**: Standardize on **MeetEval** ([von Neumann et al., 2023](https://arxiv.org/abs/2307.11394); [2025](https://arxiv.org/abs/2508.02112)) to compute `cpWER`, `tcpWER`, and `ORC-WER` with uniform normalization and alignment rules.

![Figure 302: URGENT 2024 universal cross-sampling-rate SE task and multi-metric benchmark radar](../figures_en/fig302_paper_urgent24_benchmark.png)

Figure 302 shows the official URGENT 2024 universal speech enhancement task across 8–48 kHz sampling rates and seven degradations alongside its multi-metric baseline radar spanning perceptual MOS, waveform fidelity, speaker similarity, and ASR word accuracy (Source: Zhang et al., `arXiv:2406.04660`, Figs. 1 & 3, CC BY 4.0).

![Figure 284: URGENT 2025 discriminative, generative, and hybrid Pareto frontier across four metric families](../figures_en/fig284_urgent25_disc_vs_gen_pareto.png)

Figure 284 is an independent redraw based on URGENT 2025 empirical results (Saijo et al., 2025, `arXiv:2505.23212`), contrasting discriminative, purely generative, and hybrid architectures across four metric families. It highlights the phoneme-hallucination risk zone where purely generative models score high on no-reference MOS yet lose recognition fidelity, whereas hybrid systems reach the balanced frontier.

**Statistical Significance and Automated CI Regression Gates**: Comparing candidate pipelines solely by test-set means is fragile under heavy-tailed errors. Before shipping, run two statistical checks: (1) a paired nonparametric **Wilcoxon signed-rank test** (requiring no Gaussian assumption on WER or MOS deltas, reporting two-sided $p$-value and effect size); and (2) **cluster-stratified Bootstrap resampling ($B=2000$)** grouped by speaker or room to obtain $95\%$ confidence intervals $[\Delta_{\mathrm{low}},\Delta_{\mathrm{high}}]$ without pseudo-replication. Wire all four axes into one automated CI release gate:

```yaml
# Automated Front-End CI Regression Gate (all four axes must pass)
release_gate:
  dataset: "real_heldout_rooms_v3 (disjoint speakers & rooms, N >= 200)"
  signal_and_perceptual:
    dnsmos_ovrl_delta_ci95_low: ">= +0.02"    # Bootstrap 95% CI lower bound > 0
    aecmos_dt_deg_delta:        ">= -0.05"    # Protect double-talk fidelity
    wilcoxon_p_value:           "< 0.05"
  downstream_task:
    asr_wer_rel_change:         "<= +1.0%"    # Catch hallucinations & consonant loss
    meeteval_tcpwer_collar_5s:  "<= baseline"
  realtime_budget:
    rtf_cpu_mean:               "<= 0.35"
    rtf_cpu_p99:                "<= 0.70"
    frame_deadline_miss_rate:   "== 0.0"
    peak_sram_kib:              "<= target_tcm_budget"
```

<a name="sec-10-6"></a>

### 10.6 Data Governance, Simulation, and Reproducibility

Split train, validation, and test sets strictly by **disjoint physical rooms and speaker identities** to block leakage. Real user audio and speaker embeddings are biometric personal data requiring encrypted isolation and revocation support.

When simulating room impulse responses $h[n]$ via image-source tools like `pyroomacoustics`, nominal target $T_{60}$ differs from realized decay. Measure actual $\widehat T_{60}$ via [Schroeder (1965)](https://labrosa.ee.columbia.edu/~dpwe/papers/Schro65-reverb.pdf) backward integration over a linear decay range (e.g., $-5\text{--}-25\ \mathrm{dB}$):

$$E[n]=\sum_{k=n}^{L-1}|h[k]|^2,\qquad
D[n]=10\log_{10}\frac{E[n]}{E[0]}\approx a+b\frac{n}{f_s},\qquad
\widehat T_{60}=-\frac{60}{b}\quad(b<0).\tag{10-23}$$

Figure 57 illustrates two parallel statistical limits ([E10-21](#e10-21), [E10-22](#e10-22)). Truncating an RIR tail drops $E[0]$ and bends backward integration sharply downward to underestimate $T_{60}$, and zero-padding cannot restore missing reflection energy. In the same way, ungated noise recursion rapidly absorbs speech energy.

![Figure 57: Acoustic statistical limits: gated noise recursion and finite RIR tail truncation error](../figures_en/fig57_engineering_limits.png)

<a name="sec-10-6-1"></a>

#### 10.6.1 Using Open-Source Implementations as Engineering Baselines

Mature libraries—WebRTC AEC3, PortAudio, `pyroomacoustics`, `nara_wpe`, ONNX Runtime, ALSA/PipeWire, `libsamplerate`/`libsoxr`, XMOS `lib_voice`, and TFLite Micro—make strong layer-by-layer baselines, though offline simulation never replaces on-board verification. Audit code licenses separately from pretrained weights or hardware-tied terms, and check API unit conventions (e.g., `libsndfile` distinguishes multi-channel frames from scalar items). Full toolchain tables live in the [Living Ecosystem Yearbook §4](../ecosystem/frontiers_EN.md#4-open-source-toolchain-and-upstream-129-repo-governance) and the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md).

<a name="sec-10-7"></a>

### 10.7 Integration, Telemetry, and Live Dead-Microphone Self-Healing

Bring up systems stage by stage along the causal chain—capture, linear AEC, WPE, localization/tracking, beamforming/separation, post-filtering, KWS/ASR, and full real-time stress—tying every gate to operating conditions, quantiles, and sample counts. In production, preserve privacy by uploading structured four-axis telemetry instead of raw audio:

| Telemetry Axis | Key Diagnostics and Counting Rules |
|---|---|
| Timing & Queues | Monotonic capture timestamp of first sample, frame sequence ID, waiting queue depth (excluding active frame) |
| Dropouts & `xrun` | Driver `xrun` count, verified lost samples (in time samples, never multiplied by channels; log `null` if unknown) |
| Distortion & Sync | Clipped-sample ratio, sliding-window SRO estimate vs. reference clock (ppm), AGC gain |
| Real-Time & Versions | Interval cumulative $\mathrm{RTF}_{\mathrm{cpu}}$ (sum compute / sum audio) plus per-frame miss flags, ordered model chain IDs |

Quick field triage narrows faults fast. Sudden echo spikes point to reference taps, bulk delay, clipping, or PGA steps. Muffled speech points to NS/WPE prediction delay or AGC breathing. Slow DOA drift points to clock domains and SRO, while glitches under mean $\mathrm{RTF}_{\mathrm{cpu}}<1$ point to single-frame spikes, non-preemptive blocking, or `xrun`. Pre-release stress tests should inject reference jumps, inverted polarity, mixed drops + SRO, CPU preemption, and `NaN`s to verify recovery.

#### Blind Dead-Microphone Diagnosis and Healthy Subarray Recomputation

Dust clogging, moisture, or ESD damage can leave a fielded mic dead or noisy. Without a reference source, a lightweight daemon cross-checks four blind cues. It flags long-term level outliers ($15\text{--}25\ \mathrm{dB}$ high-band drop signals clogging; $+20\ \mathrm{dB}$ floor jump signals breakdown), clipping rate and DC drift, and playback prompt echo-peak consistency. It also tracks **low-frequency inter-channel magnitude-squared coherence (MSC)** across $K_{\mathrm{snap}}\ge 2$ (typically $16\text{--}32$) non-overlapping frames:

$$\gamma_{mk}^2[k]=\frac{\bigl|\widehat S_{mk}[k]\bigr|^2}{\widehat S_{mm}[k]\,\widehat S_{kk}[k]}.\tag{10-24}$$

Multi-frame averaging is essential—a single frame ($K_{\mathrm{snap}}=1$) cancels numerator and denominator identically to $\gamma^2\equiv 1$, hiding independent dead-mic noise! On compact arrays, healthy neighbors show high low-frequency coherence ($\gamma^2\to 1$), whereas an independent failed channel stays near-orthogonal ($\gamma^2\to 0$). Under zero-coherence complex Gaussians, $\gamma^2\sim\mathrm{Beta}(1,K_{\mathrm{snap}}-1)$ with miss rate $(1-\tau)^{K_{\mathrm{snap}}-1}$ (just $1.1\times 10^{-3}$ at $K_{\mathrm{snap}}=20, \tau=0.3$).

**Critical Warning: Never Just Zero a Dead Channel and Keep Old Weights.** Full $M$-mic weights balance positive and negative taps to satisfy $\vec w^H\vec d=1$. Dropping one mic lets the remaining opposing weights cancel target speech completely. Instead, use real selector matrix $\mathbf S\in\mathbb R^{K\times M}$ to contract observations, steering vector, and noise SCM onto healthy subset $\mathcal I$ synchronously, recomputing subarray MVDR and swapping atomically at frame boundaries ([E10-26](#e10-26)):

$$\begin{aligned}
\vec x_{\mathcal I}&=\mathbf S\vec x,\qquad
\vec d_{\mathcal I}=\mathbf S\vec d,\qquad
\mathbf R_{nn,\mathcal I}=\mathbf S\mathbf R_{nn}\mathbf S^\top,\\
\mathbf R_{nn,\mathcal I}\vec q_{\mathcal I}&=\vec d_{\mathcal I},\qquad
\vec w_{\mathcal I}=\frac{\vec q_{\mathcal I}}{\vec d_{\mathcal I}^H\vec q_{\mathcal I}},\qquad
Y_{\mathcal I}=\vec w_{\mathcal I}^H\vec x_{\mathcal I}.
\end{aligned}\tag{10-25}$$

**3-Mic Zero-Target Counterexample (Matching Fig. 73)**: Set target power $P_s=0.005$, steering vector $\vec d=[1,1,1]^\top$, and physical noise covariance $\mathbf R_{nn}=\sigma_n^2\mathbf B\mathbf B^\top$ (with $\sigma_n^2=0.005$, $\mathbf B=\begin{bmatrix}1&0&0\\1&1&0\\0&1&1\end{bmatrix}$, and structure matrix $\mathbf B\mathbf B^\top=\begin{bmatrix}1&1&0\\1&2&1\\0&1&2\end{bmatrix}$). Healthy 3-mic MVDR weights are $(+1.0,-0.5,+0.5)$ (target gain $1$, residual noise $\vec w^H\mathbf R_{nn}\vec w=0.0025$). When Channel 0 fails and zeroes out:

- **Stale weights** $(0,-0.5,+0.5)$ acting on healthy $[1,1]^\top$ collapse target gain to $-0.5+0.5=\mathbf 0$ (target speech erased!), giving distortion $0.0050$ + noise $0.0025$, total NMSE $= \mathbf{1.50}$.
- **Recomputed 2-mic subarray** $(0,+0.5,+0.5)$ restores unity target gain $\mathbf 1$ (zero target distortion!) with noise $0.0075$, also totaling NMSE $= \mathbf{1.50}$!

Decomposing error into orthogonal target and noise pieces

$$e=(g-1)s+n_y,\qquad
P_e=|g-1|^2P_s+P_{n_y}+2\operatorname{Re}\mathbb E\bigl[(g-1)s\,n_y^*\bigr]\tag{10-26}$$

exposes why aggregate NMSE hides catastrophic failure: both faulty branches score $1.50$, yet one preserves clear speech while the other wipes it out! Listen: [target reference](../codes/chapters/ch10/channel_audio/channel_reference.wav) | [healthy output](../codes/chapters/ch10/channel_audio/channel_healthy_output.wav) | [stale weights (target gone)](../codes/chapters/ch10/channel_audio/channel_stale_output.wav) | [recomputed subarray (target restored)](../codes/chapters/ch10/channel_audio/channel_recomputed_output.wav).

- [Healthy 3-mic array input](../codes/chapters/ch10/channel_audio/channel_healthy_array.wav)
- [Channel-0-zeroed array input](../codes/chapters/ch10/channel_audio/channel_faulty_array.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch10/channel_audio/MANIFEST.json).

![Figure 73: After Channel 0 failure: stale-weight target cancellation vs. recomputed healthy subarray](../figures_en/fig73_channel_failure.png)

##### Online Four-Cue Dead-Mic, Water, and Mesh-Clog Detection with Dynamic Reweighting

Upgrade §10.7's single coherence cue into a production **four-cue blind monitor combining energy ratio, DC offset, clipping rate, and speech-band coherence**. Over a sliding window of $L_w$ samples (e.g., $100\ \mathrm{ms}$), compute per-channel relative energy deviation $\Delta E_m[\ell]$, recursive DC offset $\bar x_m[\ell]$, full-scale clipping ratio $r_{\mathrm{clip},m}[\ell]$, and mean speech-band ($\mathcal K_s\approx[300,3000]\ \mathrm{Hz}$) coherence $\overline{\mathrm{MSC}}_m[\ell]$:

$$\begin{aligned}
E_m[\ell]&=\frac{1}{L_w}\sum_{n}\bigl(x_m[n]-\bar x_m[\ell]\bigr)^2,\qquad
\Delta E_m[\ell]=10\log_{10}\frac{E_m[\ell]+\varepsilon}{\operatorname{median}_j E_j[\ell]+\varepsilon},\\
r_{\mathrm{clip},m}[\ell]&=\frac{1}{L_w}\sum_{n=1}^{L_w}\mathbf 1\!\bigl(|x_m[n]|\ge 0.995\,\mathrm{FS}\bigr),
\end{aligned}\tag{10-27}$$

$$\overline{\mathrm{MSC}}_m[\ell]=\frac{1}{(M-1)|\mathcal K_s|}\sum_{j\neq m}\sum_{k\in\mathcal K_s}\gamma_{mj}^2[k,\ell].\tag{10-28}$$

Typical joint fault thresholds flag $\Delta E_m<-15\ \mathrm{dB}$ (open circuit or clogged dust mesh, after subtracting calibrated gain offsets on asymmetric phones), $\Delta E_m>+12\ \mathrm{dB}$ (short-circuit burst noise), $|\bar x_m|>0.05\,\mathrm{FS}$, $r_{\mathrm{clip},m}>1\%\text{--}2\%$, or active-speech $\overline{\mathrm{MSC}}_m<0.10$ (water-film phase shift, clock unlock, or independent thermal noise). In [Primary Clinic G09](#clinic-g09), zeroing Ch0 produces blind mean MSC `[0.0, 0.175, 0.208, 0.179]`, automatically isolating healthy subarray `[1,2,3]` and lifting SRMR from `10.89 dB` to `11.20 dB`. Wrap detection in a four-state hysteresis FSM with smooth weight cross-fading:

```text
              Any four-cue limit exceeded (fault_flag == 1)
  +--------------+ -------------------------------> +--------------+
  |   HEALTHY    |                                  |   SUSPECT    |
  | (in array)   | <------------------------------- | (count c++)  |
  +--------------+     Anomaly clears (c = 0)       +------+-------+
         ^                                                 | c >= T_confirm
         | Stable ok r >= T_recover                        | (e.g. 300 ms)
         | + 5-10 ms weight fade-in                        v
  +--------------+                                  +--------------+
  |  RECOVERING  | <------------------------------- |    FAULTY    |
  |(offline MSC) |      All four cues pass (r++)    |(drop+recalc) |
  +--------------+                                  +--------------+
```

```python
def update_beamformer_with_health(R_nn, d_vec, health_mask, prev_w, fade_alpha=0.2):
    H_idx = np.flatnonzero(health_mask)
    M = len(d_vec)
    if len(H_idx) == 0:
        return np.zeros(M, dtype=np.complex128), "ALL_MUTE_ALERT"
    if len(H_idx) == 1:  # Graceful fallback to mono passthrough + light neural NS
        w_new = np.zeros(M, dtype=np.complex128); w_new[H_idx[0]] = 1.0
        return (1.0 - fade_alpha) * prev_w + fade_alpha * w_new, "SINGLE_MIC"
    R_sub = R_nn[np.ix_(H_idx, H_idx)]
    load = 1e-3 * float(np.trace(R_sub).real) / len(H_idx)
    R_sub = R_sub + load * np.eye(len(H_idx))
    d_sub = d_vec[H_idx]
    q_sub = np.linalg.solve(R_sub, d_sub)
    w_sub = q_sub / max(float(np.real(d_sub.conj() @ q_sub)), 1e-12)
    w_new = np.zeros(M, dtype=np.complex128); w_new[H_idx] = w_sub
    return (1.0 - fade_alpha) * prev_w + fade_alpha * w_new, f"SUBARRAY_{len(H_idx)}CH"
```

![Figure 245: Online four-cue bad-mic detection, hysteresis state machine, and healthy subarray self-healing flow](../figures_en/fig245_bad_mic_hysteresis_selfheal_flow.png)

Figure 245 illustrates the production self-healing loop for failed, wet, or clogged microphones. On the left, four blind cues monitor energy deviation, DC offset, clipping rate, and speech-band coherence; on the right, a four-state hysteresis FSM triggers healthy subarray recomputation, cross-faded weight updates, and graceful single-mic fallback.

**Two Key Failure Boundaries**: (1) Under strong outdoor wind, turbulent eddies have millimeter coherence lengths so every channel's $\overline{\mathrm{MSC}}_m$ drops below $0.1$ together. Reject channels only when a minority deviates from the group; global coherence collapse should switch to wind-noise or bone-conduction mode instead. (2) On a 2-mic array ($M=2$), low $\gamma_{12}^2$ cannot identify which mic failed, so single-channel $\Delta E_m$, DC offset, and clipping cues must break the tie.

<a id="clinic-g14"></a>

##### Onboard Drone Ego-Noise Clinic (G14: DREGON 8-Mic) and Proprioceptive Covariance Updates

On robots and drones, microphones sit inches from spinning rotors, harmonic-drive joint motors, and cooling fans. Onboard ego-noise reaches $-15\text{--}-25\ \mathrm{dB}$ SNR while rotor harmonics drift continuously with RPM. Listen to the three $16\ \mathrm{kHz}$, $4.5\ \mathrm s$ tracks in Group `G14` (shared export gain `8.1446`) from the [DREGON 8-mic free-flight quadrotor dataset](https://dregon.inria.fr/datasets/dregon/):

| Ego-Noise Clinic G14 (DREGON 8-Mic) | Processing Strategy and Condition | Measured Metric | Waveform & Spectrogram |
|---|---|---|---|
| 1. [DREGON 8-Mic Hover Raw Reference](../assets/real_audio_clinic_v3/audio/g14_dregon_8ch_raw.wav) | Genuine onboard 8-mic hover capture dominated by drifting rotor harmonics | RMS `-19.83 dBFS`, SRMR `15.81 dB` | ![G14 DREGON raw reference spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_8ch_raw.webp) |
| 2. [Static Noise-Covariance MVDR](../assets/real_audio_clinic_v3/audio/g14_dregon_static_mvdr.wav) | $\hat{\mathbf R}_{nn}$ frozen on initial `0.5 s`; drifting RPM leaks through stale nulls | RMS change vs. raw **`-0.05 dB`** (near-ineffective) | ![G14 static MVDR spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_static_mvdr.webp) |
| 3. [Blind Time-Varying Covariance MVDR](../assets/real_audio_clinic_v3/audio/g14_dregon_timevarying_mvdr.wav) | Blind SPP recursive 8-mic noise tracking ($\alpha=0.92$, diag load `0.03`) | Continuous suppression to **`-0.95 dB`** | ![G14 time-varying MVDR spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_timevarying_mvdr.webp) |

When onboard telemetry exposes joint velocities $\dot{\vec q}_\ell$, torques $\vec\tau_\ell$, fan speed $\omega_{\mathrm{fan},\ell}$, and head IMU angular velocity $\vec\omega_{\mathrm{head}}(\ell)$, fuse factory-calibrated ego-noise basis covariances $\mathbf B_g^{\mathrm{ego}}[k]$ with blind online tracking and shrink the spatial covariance forgetting factor during fast head turns (see moving-array DOA and robot-head modeling studies, [2024a](https://arxiv.org/abs/2401.02386); [Tourbabin & Rafaely, 2024](https://arxiv.org/abs/2401.03286)):

$$\begin{aligned}
\hat{\mathbf R}_{vv}^{\mathrm{ego}}[k,\ell]&=\mathbf R_{vv,\mathrm{base}}[k]+\sum_{g=1}^{G}\alpha_g(\dot{\vec q}_\ell,\vec\tau_\ell,\omega_{\mathrm{fan},\ell})\,\mathbf B_g^{\mathrm{ego}}[k],\\
\hat{\mathbf R}_{nn}[k,\ell]&=(1-\eta_{\mathrm{ego}})\hat{\mathbf R}_{nn}^{\mathrm{blind}}[k,\ell]+\eta_{\mathrm{ego}}\hat{\mathbf R}_{vv}^{\mathrm{ego}}[k,\ell],
\end{aligned}\tag{10-29}$$

$$\lambda_{\mathrm{scm}}(\ell)=\lambda_{\max}\exp\!\left(-\frac{\|\vec\omega_{\mathrm{head}}(\ell)\|_2}{\omega_0}\right).\tag{10-30}$$

The millisecond a motor current spikes or an arm accelerates, Eq. (10-29) steers spatial nulls proactively before acoustic covariance estimators lag behind. During rapid head rotation, Eq. (10-30) lowers $\lambda_{\mathrm{scm}}$ to flush stale spatial manifolds, setting up Chapter 11's full-system selection playbook for embodied robots and full-duplex voice models.

<a name="sec-10-8"></a>

### 10.8 Exercises

This chapter provides $28$ reproducible engineering exercises (`E10-01`–`E10-28`) with all canonical IDs preserved. Work out intermediate quantities and units on paper first, then choose exercises by tier and verify via the matching scripts:

| Difficulty Tier | Exercise IDs | Core Engineering Skills | Verification Modules |
|---|---|---|---|
| **Tier 1: Core Foundations (15)** | `E10-01`–`E10-13`, `E10-15`, `E10-16` | Startup offset vs. SRO, VAD hysteresis/pre-roll, ring buffers, queue deadlines, `Q1.15` rounding, peak-protect AGC, frame bytes & mismatched hops, polarity inversion, time-constant scaling, mic position error, `xrun` jump bias, single-bin spectral subtraction | Cross-chapter engineering, single-bin spectral subtraction, tracking/time, and engineering-boundary suites |
| **Tier 2: Advanced & System Integration (13)** | `E10-14`, `E10-17`–`E10-28` | Coupled peak SRAM & battery runtime, full-duplex timestamps & variable callbacks, spectral-subtraction bias, downsampling aliasing, block AGC ducking, MCRA soft updates, RIR truncation, non-preemptive blocking, clock unidentifiability, 3-term noise mismatch, subarray MVDR & diagonal loading, PDM bit width & skew, P.340/P.808 screening | Cross-chapter engineering, engineering-boundary, and Chapter 10 experiment suites |

Run verification scripts from the repository root:

- **E10-01–E10-12 and E10-14**: run the [cross-chapter engineering exercise suite](../codes/chapters/ch00/cross_chapter/exercises_engineering.py):

        .venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering

- **E10-13, E10-15, and E10-16–E10-17**: E10-13 runs the [single-bin spectral subtraction demo](../codes/chapters/ch10/spectral_subtraction_demo.py); E10-15 runs the [tracking and timing exercise suite](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py); E10-16–E10-17 run the [engineering-boundary exercise suite](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py).

- **E10-18–E10-28**: run the [Chapter 10 experiment suite](../codes/chapters/ch10/chapter10_experiments.py):

        .venv/bin/python -m codes.chapters.ch10.chapter10_experiments

<a id="e10-01"></a>

#### E10-01: Separating Startup Offset from SRO

At reference times $[0,10,20]\ \mathrm{s}$, measured relative delays are $[2,3,4]\ \mathrm{ms}$. Under §10.2.1 Eq. (10-5)'s first-order linear model, find initial intercept, relative SRO in $\mathrm{ppm}$, $600\ \mathrm{s}$ cumulative drift, and the `output / input` resampling ratio aligning the device to the reference clock.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-01">
<summary>Hint and Full Solution (Vol. 3 · E10-01)</summary>

- **Starting hint**: Separate the constant $t=0$ intercept from the linear drift slope first, then verify the direction of the resampling ratio.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-01](../solutions_en/exercises/ch10.md#e10-01)
</details>

<a id="e10-02"></a>

#### E10-02: VAD Hysteresis and Two-Frame Hangover

At $160$-sample frames ($16\ \mathrm{kHz}$), onset/offset energy thresholds $0.08/0.03$ (mean-square energy per Eq. (10-16)), `hangover_frames = 2`, starting inactive, six consecutive frame mean-square energies are $[0,0.09,0.04,0,0,0]$. List the six active flags and hangover duration in $\mathrm{ms}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-02">
<summary>Hint and Full Solution (Vol. 3 · E10-02)</summary>

- **Starting hint**: Track state transitions frame by frame using the onset threshold, continuation threshold, and hangover countdown counter.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-02](../solutions_en/exercises/ch10.md#e10-02)
</details>

<a id="e10-03"></a>

#### E10-03: What Remains When a Ring Buffer Overflows?

A $4$-sample ring buffer writes $[1,2,3]$ then $[4,5]$ without intervening reads under "drop oldest unread" semantics. Find the read-out sequence, dropped count, and required downstream FIR handling.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-03">
<summary>Hint and Full Solution (Vol. 3 · E10-03)</summary>

- **Starting hint**: Trace the circular write pointer across both writes, count overwritten unread entries, and check FIR timeline continuity.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-03](../solutions_en/exercises/ch10.md#e10-03)
</details>

<a id="e10-04"></a>

#### E10-04: Mean Load Is Under 1.0—Why Are Frames Still Dropped?

Six non-overlapping $10\ \mathrm{ms}$ blocks arrive every $10\ \mathrm{ms}$ ($60\ \mathrm{ms}$ source audio) with service times $[2,18,18,2,2,2]\ \mathrm{ms}$ on a non-preemptive worker of total capacity $2$ frames (including executing frame), dropping arrivals when full ($10\ \mathrm{ms}$ relative deadline). Trace admission, completion, misses, and drops.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-04">
<summary>Hint and Full Solution (Vol. 3 · E10-04)</summary>

- **Starting hint**: Record arrival, start, completion, and in-system frame count step by step at each $10\ \mathrm{ms}$ tick.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-04](../solutions_en/exercises/ch10.md#e10-04)
</details>

<a id="e10-05"></a>

#### E10-05: Rounding Halfway Quantization Levels in `Q1.15`

Encode $[-1,-0.5/32768,0.5/32768,1.5/32768,1]$ into signed `Q1.15` under round-to-nearest-even and 16-bit signed saturation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-05">
<summary>Hint and Full Solution (Vol. 3 · E10-05)</summary>

- **Starting hint**: Scale each real input by $2^{15}=32768$, apply round-to-nearest-even on half-integers, then clamp to $[-32768,32767]$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-05](../solutions_en/exercises/ch10.md#e10-05)
</details>

<a id="e10-06"></a>

#### E10-06: Peak Protection Versus Target Level Riding

With `PeakProtectAGC` initial gain $1$, target peak $p_\star=0.8$, max gain $g_{\max}=4$, and attack/release $\alpha=0.5$, feed $[-0.2,0.2]$ followed by $[-2,2]$ through Eq. (10-16). Find smoothed gains, anti-clipping ceilings, and output peaks.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-06">
<summary>Hint and Full Solution (Vol. 3 · E10-06)</summary>

- **Starting hint**: Compute desired gain $g_\ell^\star$, exponential smoothing, and the hard safety cap $1/p_\ell$ separately for each block.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-06](../solutions_en/exercises/ch10.md#e10-06)
</details>

<a id="e10-07"></a>

#### E10-07: How Many Bytes Are in One Audio Callback Block?

A $16\ \mathrm{kHz}$, $4$-channel interleaved `PCM16` stream delivers $160$ time frames per callback. Excluding headers, find scalar item count, byte size, physical duration, and $1\ \mathrm{s}$ byte throughput.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-07">
<summary>Hint and Full Solution (Vol. 3 · E10-07)</summary>

- **Starting hint**: Multiply time frames by channels and $2\ \mathrm{bytes/sample}$, while dividing only time frames by $f_s$ for duration.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-07](../solutions_en/exercises/ch10.md#e10-07)
</details>

<a id="e10-08"></a>

#### E10-08: Do Mismatched Block Sizes Have to Wait for Their Least Common Multiple?

Starting at $t=0$, $160$ samples arrive every $10\ \mathrm{ms}$. Two independent parallel consumers require $240$-sample and $512$-sample blocks respectively, firing immediately whenever enough samples accumulate (zero compute time). Find first-fire times, total calls over $480\ \mathrm{ms}$, and ending remainders.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-08">
<summary>Hint and Full Solution (Vol. 3 · E10-08)</summary>

- **Starting hint**: Track cumulative arriving samples at each $10\ \mathrm{ms}$ tick and divide total samples at $480\ \mathrm{ms}$ by each consumer block size.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-08](../solutions_en/exercises/ch10.md#e10-08)
</details>

<a id="e10-09"></a>

#### E10-09: Can Averaging Fix an Inverted Microphone Polarity?

Two delay-aligned noiseless mics receive $s$ and $0.9s$ from broadside. Compare normal in-phase averaging against inverted polarity on Mic 2, computing both amplitude gains and their decibel difference.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-09">
<summary>Hint and Full Solution (Vol. 3 · E10-09)</summary>

- **Starting hint**: Compute $(1+0.9)/2$ versus $(1-0.9)/2$ and convert the amplitude ratio via $20\log_{10}(\cdot)$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-09](../solutions_en/exercises/ch10.md#e10-09)
</details>

<a id="e10-10"></a>

#### E10-10: Why Can't Dimensionless Smoothing Factors Be Copied Across Different Hop Sizes?

For constant target $g_\star$ without limiting and physical time constant $\tau_g=100\ \mathrm{ms}$ under Eq. (10-16), find one-step $\alpha_g$ at update periods $\Delta t=10\ \mathrm{ms}$ and $\Delta t=32\ \mathrm{ms}$, verifying identical remaining error fraction at $320\ \mathrm{ms}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-10">
<summary>Hint and Full Solution (Vol. 3 · E10-10)</summary>

- **Starting hint**: Evaluate $\alpha_g=1-e^{-\Delta t/\tau_g}$ for both hops and check $(1-\alpha_g)^K=e^{-K\Delta t/\tau_g}$ at $320\ \mathrm{ms}$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-10](../solutions_en/exercises/ch10.md#e10-10)
</details>

<a id="e10-11"></a>

#### E10-11: Why Do Equal-Magnitude Mic Position Errors Produce Different Phase Errors?

At $f=4\ \mathrm{kHz}$, $c=343\ \mathrm{m/s}$, and far-field source along $\vec{u}=[1,0,0]^\top$, evaluate Eq. (10-10) for $0.5\ \mathrm{mm}$ displacements $\Delta\vec{r}_1=[0.0005,0,0]^\top\ \mathrm{m}$ and $\Delta\vec{r}_2=[0,0.0005,0]^\top\ \mathrm{m}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-11">
<summary>Hint and Full Solution (Vol. 3 · E10-11)</summary>

- **Starting hint**: Take the inner product $\Delta\vec r^\top\vec u$ first to see why transverse error vanishes in first-order far-field phase.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-11](../solutions_en/exercises/ch10.md#e10-11)
</details>

<a id="e10-12"></a>

#### E10-12: What Happens When a Single Buffer-Drop Jump Is Fitted as Linear SRO?

At $T=[0,1,2,3,4,5]\ \mathrm{s}$, delays read $[0,0.1,0.2,1.3,1.4,1.5]\ \mathrm{ms}$: true SRO is $100\ \mathrm{ppm}$ ($0.1\ \mathrm{ms/s}$), plus a $+1\ \mathrm{ms}$ `xrun` jump just before $t=3\ \mathrm{s}$. Compare naive 6-point OLS against jump-compensated regression under §10.2.1 Eq. (10-6).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-12">
<summary>Hint and Full Solution (Vol. 3 · E10-12)</summary>

- **Starting hint**: Compute ordinary least-squares slope over all six points first, then subtract the $1\ \mathrm{ms}$ step for $t\ge 3\ \mathrm{s}$ and refit.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-12](../solutions_en/exercises/ch10.md#e10-12)
</details>

<a id="e10-13"></a>

#### E10-13: Power Spectral Subtraction and Spectral Floor

A noise-only bin measures complex value $2$, and two subsequent noisy frames read $3$ and $1$. Using $\alpha=1, \beta=0.04$ in Eq. (10-12), find $D$, output powers and magnitudes, $\beta=0$ behavior on Frame 2, the $Y=0$ rule, and the contrast with MMSE-STSA.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-13">
<summary>Hint and Full Solution (Vol. 3 · E10-13)</summary>

- **Starting hint**: Compute $D=|2|^2=4$, evaluate $\max(P-\alpha D,\beta P)$ for both frames, and compare against $\beta=0$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-13](../solutions_en/exercises/ch10.md#e10-13)
</details>

<a id="e10-14"></a>

#### E10-14: Average $\mathrm{RTF}_{\mathrm{cpu}}$ Is 0.75—Why Do 3 of 6 Frames Still Miss Their Deadlines?

Building on [E10-04](#e10-04), reuse §10.4.3's 6-frame queue ($10\ \mathrm{ms}$ period, service $[4,4,25,4,4,4]\ \mathrm{ms}$, capacity $3$, plus that section's SRAM and power specs). Apply Eqs. (10-18)–(10-20) to find start/finish times, mean $\mathrm{RTF}_{\mathrm{cpu}}$, misses, peak SRAM, and runtime; if capacity shrinks to $2$ (dropping new arrivals when full), which metrics must be recomputed?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-14">
<summary>Hint and Full Solution (Vol. 3 · E10-14)</summary>

- **Starting hint**: Trace queue arrival, start, finish, and concurrent frame count across all six frames, then repeat with capacity capped at $2$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-14](../solutions_en/exercises/ch10.md#e10-14)
</details>

<a id="e10-15"></a>

#### E10-15: Stitching Pre-Roll, Trigger Frame, and Hangover into One Utterance Segment

At $16\ \mathrm{kHz}$, $160$-sample ($10\ \mathrm{ms}$) frames, thresholds $0.08/0.03$, hangover $2$, and pre-roll $2$, ten frames $0\text{--}9$ have energies $[0,0.01,0.04,0.09,0.04,0,0,0,0,0]$ (constructed from constant-amplitude frames). Find VAD flags, stitched half-open sample span, speech-start ready time, and speech-end ready time.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-15">
<summary>Hint and Full Solution (Vol. 3 · E10-15)</summary>

- **Starting hint**: Find the trigger frame first, prepend $2$ pre-roll frames for segment start, and note when the final hangover frame finishes.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-15](../solutions_en/exercises/ch10.md#e10-15)
</details>

<a id="e10-16"></a>

#### E10-16: Does Finishing Right on the Next Arrival Tick Count as a Drop?

Across $30$ frames arriving every $0.1\ \mathrm{ms}$ on a capacity-$1$ non-preemptive worker ($0.1\ \mathrm{ms}$ deadline, drop when full), compare service times $0.10\ \mathrm{ms}$ vs. $0.11\ \mathrm{ms}$ for admitted frames, drops, and misses.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-16">
<summary>Hint and Full Solution (Vol. 3 · E10-16)</summary>

- **Starting hint**: Apply the tie-breaking rule that a frame completing right on an arrival tick frees its slot before admission is checked.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-16](../solutions_en/exercises/ch10.md#e10-16)
</details>

<a id="e10-17"></a>

#### E10-17: Why Three Callback Timestamps Do Not Equal Three Additive Compute Delays

(1) On a $16\ \mathrm{kHz}$ full-duplex callback copying $160$ input samples straight to output with zero algorithmic buffering, input sample 0 ADC time is $5.000\ \mathrm{s}$, callback wake time is $5.015\ \mathrm{s}$, and output sample 0 DAC time is $5.045\ \mathrm{s}$. CPU copy takes $3\ \mathrm{ms}$. Find input age at entry, output lead time, and true ADC-to-DAC latency.

(2) Trace the five variable-length callbacks below ($0.0625\ \mathrm{ms/sample}$, reading results published at or before callback start). Find the fate and latency of Probes A (input $120$, published $122\ \mathrm{ms}$ to output $180$), B (input $200$, published $133\ \mathrm{ms}$), and C (input $480$, published $150\ \mathrm{ms}$; Callback 4 flags `paInputOverflow`).

| Callback | Frames | Input Span | Output Span | ADC Start (ms) | Callback Start (ms) | DAC Start (ms) |
|---:|---:|---|---|---:|---:|---:|
| 0 | 160 | `[0,160)` | `[0,160)` | 100 | 116 | 130 |
| 1 | 80 | `[160,240)` | `[160,240)` | 110 | 124 | 140 |
| 2 | 160 | `[240,400)` | `[240,400)` | 115 | 132 | 145 |
| 3 | 160 | `[400,560)` | `[400,560)` | 125 | 144 | 155 |
| 4 | 80 | Contiguous index unknown | `[560,640)` | 137 | 154 | 165 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-17">
<summary>Hint and Full Solution (Vol. 3 · E10-17)</summary>

- **Starting hint**: Compute input capture and output playback times linearly from each callback's start timestamp and $0.0625\ \mathrm{ms/sample}$, watching overflow flags.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-17](../solutions_en/exercises/ch10.md#e10-17)
</details>

<a id="e10-18"></a>

#### E10-18: Does an Unbiased Power Difference Stay Unbiased After Nonnegative Clipping?

At one real bin with clean $S=1$ and zero-mean noise $V=\pm 1$ equiprobably ($D=\mathbb{E}[V^2]=1$), evaluate Eqs. (10-11)–(10-12) at $\alpha=1, \beta=0$ across both noise realizations and compare expectations before and after $\max(\cdot,0)$ clipping.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-18">
<summary>Hint and Full Solution (Vol. 3 · E10-18)</summary>

- **Starting hint**: Enumerate $V=+1$ and $V=-1$ explicitly, average $|Y|^2-D$ before clipping, then average $\max(|Y|^2-D,0)$ after clipping.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-18](../solutions_en/exercises/ch10.md#e10-18)
</details>

<a id="e10-19"></a>

#### E10-19: Why Exact Interpolation Still Aliases Without Low-Pass Filtering

Decimate the $8\ \mathrm{kHz}$, $17$-sample cosine $x[n]=\cos(2\pi\times 3000n/8000)$ ($n=0,\dots,16$) directly to $4\ \mathrm{kHz}$ by keeping even indices $0,2,\dots,16$ with no anti-aliasing low-pass filter. Find output length and apparent aliased frequency, and explain why high-order fractional interpolation cannot help.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-19">
<summary>Hint and Full Solution (Vol. 3 · E10-19)</summary>

- **Starting hint**: Substitute $n=2m$ directly into the cosine phase and fold the frequency back inside the $2\ \mathrm{kHz}$ Nyquist band.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-19](../solutions_en/exercises/ch10.md#e10-19)
</details>

<a id="e10-20"></a>

#### E10-20: Why Identical Physical Time Constants Still Produce Different Block AGC Outputs

Reusing §10.3.4 Fig. 40's $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ piecewise-AM $500\ \mathrm{Hz}$ sine (envelope $0.1, 0.9, 0.03, 0.25$ on $[0,0.525)$, $[0.525,0.8)$, $[0.8,1.2)$, $[1.2,2)\ \mathrm{s}$), configure `PeakProtectAGC` with $p_\star=0.8$, $g_{\max}=8$, $g_0=1$, $\tau_{\mathrm{att}}=20\ \mathrm{ms}$, and $\tau_{\mathrm{rel}}=200\ \mathrm{ms}$.

Compare Branch A ($10\ \mathrm{ms}$ blocks, scaled $\alpha$), Branch B ($100\ \mathrm{ms}$ blocks, scaled $\alpha$), and Branch C ($100\ \mathrm{ms}$ blocks, mistakenly reusing $10\ \mathrm{ms}$ $\alpha$) under Eq. (10-16). Find per-step coefficients, first-block ready times, and Branch B's premature pre-burst ducking gain on Block 6 $[0.5,0.6)\ \mathrm{s}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-20">
<summary>Hint and Full Solution (Vol. 3 · E10-20)</summary>

- **Starting hint**: Compute $\alpha_{\mathrm{att}}$ and $\alpha_{\mathrm{rel}}$ for both block sizes first, then notice that Block 6 $[0.5,0.6)\ \mathrm{s}$ already sees the $0.9$ burst peak.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-20](../solutions_en/exercises/ch10.md#e10-20)
</details>

<a id="e10-21"></a>

#### E10-21: How MCRA Soft Control Slows Contamination of Recursive Noise Tracking

Evaluate the single-bin MCRA noise update in Eq. (10-13) across three frames with constant observed power $P_\ell=9$, local-to-minimum ratios $r_\ell=[9,9,1]$, threshold $\delta=2$, probability retention $\alpha_p=1/2$, base noise retention $\alpha_d=4/5$, and $p'_0=0, D_0=1$. Work out exact fractions step by step and contrast against ungated constant-$\alpha_d=4/5$ recursion (matching §10.6 Fig. 57(a)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-21">
<summary>Hint and Full Solution (Vol. 3 · E10-21)</summary>

- **Starting hint**: Update indicator $I_\ell$, soft probability $p'_\ell$, adaptive retention $\widetilde\alpha_{d,\ell}$, and $\hat\lambda_d$ sequentially across all three frames.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-21](../solutions_en/exercises/ch10.md#e10-21)
</details>

<a id="e10-22"></a>

#### E10-22: How Finite RIR Tail Truncation Biases Schroeder Decay Extrapolation

Given analytic exponential RIR $h[n]=2^{-n/2}$ ($n\ge 0$, halving energy $3.01\ \mathrm{dB/step}$, toy rate $f_s=10\ \mathrm{Hz}$), find the infinite-tail Schroeder curve and true $T_{60,\infty}$. Then truncate to $4$ samples ($n=0,1,2,3$) and extrapolate $\widehat{T}_{60,4}$ via Eq. (10-23) across endpoints $t=0$ and $t=0.3\ \mathrm{s}$ (matching §10.6 Fig. 57(b)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-22">
<summary>Hint and Full Solution (Vol. 3 · E10-22)</summary>

- **Starting hint**: Sum the infinite geometric series for $E[n]$ first, then recompute the 4-sample backward sum and endpoint slope.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-22](../solutions_en/exercises/ch10.md#e10-22)
</details>

<a id="e10-23"></a>

#### E10-23: Why Low Average CPU Load Still Gets Blocked by Non-Preemptive Tasks

One worker thread runs non-preemptive fixed-priority scheduling for high-priority audio Task A (period and deadline $10\ \mathrm{ms}$, service $2\ \mathrm{ms}$) and low-priority background Task B (period $100\ \mathrm{ms}$, service $15\ \mathrm{ms}$). If B starts at $t=-1\ \mathrm{ms}$ and A releases at $t=0$, find long-run utilization, A's actual response time, and the worst-case response supremum over all release phases (matching §10.4.3 Fig. 160(b)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-23">
<summary>Hint and Full Solution (Vol. 3 · E10-23)</summary>

- **Starting hint**: Sum task utilizations $s/T$ first, then add Task B's remaining non-preemptive execution time onto Task A's $2\ \mathrm{ms}$ service time.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-23](../solutions_en/exercises/ch10.md#e10-23)
</details>

<a id="e10-24"></a>

#### E10-24: Which Clock Offset Is Identifiable from Single-Device Counts Against an External Timer?

Given device true rate $f_d=f_0(1+\rho_{\mathrm{sro}})$ and uncalibrated host timer $\widetilde{t}=(1+\eta)t$ (zeroed at $t=0$), apply §10.2.1 Eq. (10-7) to compare Setup A ($\rho_{\mathrm{sro,A}}=100\ \mathrm{ppm},\ \eta_{\mathrm{A}}=0$) and Setup B ($\rho_{\mathrm{sro,B}}=200.01\ \mathrm{ppm},\ \eta_{\mathrm{B}}=100\ \mathrm{ppm}$) on single-sided $(n,\widetilde{t}_n)$ observations, and explain how to break non-identifiability.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-24">
<summary>Hint and Full Solution (Vol. 3 · E10-24)</summary>

- **Starting hint**: Evaluate the ratio $(1+\rho_{\mathrm{sro}})/(1+\eta)$ for both setups to verify identical $(n,\widetilde t_n)$ streams.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-24](../solutions_en/exercises/ch10.md#e10-24)
</details>

<a id="e10-25"></a>

#### E10-25: Expected Noise PSD and Three-Component Error Decomposition Under Nonstationary Noise Mismatch

Reusing §10.3.2 Fig. 58's setup ($512$-point periodic Hann, $128$-hop centered STFT, noise stepping from $\sigma=0.03$ to $\sigma=0.12$ at sample $19{,}200$), complete two checks. First, derive via Eq. (10-14) the expected noise PSD pre-step, post-step, and at straddling frame $\ell=150$ ($c_{150}=19{,}200$). Second, use Eq. (10-15)'s three-component breakdown to diagnose the dominant error term for Target-Polluted pre-step vs. Fixed-Intro post-step.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-25">
<summary>Hint and Full Solution (Vol. 3 · E10-25)</summary>

- **Starting hint**: Sum squared Hann window weights on each side of sample $19{,}200$ for Part 1, then separate target distortion $P_d$ from residual noise $P_v$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-25](../solutions_en/exercises/ch10.md#e10-25)
</details>

<a id="e10-26"></a>

#### E10-26: After Zeroing a Dead Microphone, Why Must Subarray MVDR Be Recomputed (with Diagonal-Loading Extension)?

Continuing §10.7 Fig. 73's 3-mic example ($\vec{d}=[1,1,1]^\top$, normalized $\mathbf{R}_{nn}=\mathbf{B}\mathbf{B}^\top$, Channel $0$ zeroed):

Complete two checks:

1. Verify the healthy 3-mic weights $\vec{w}$, stale-weight target cancellation, and recomputed subarray weights $\vec{w}_{\mathcal{I}}$ on $\mathcal{I}=(1,2)$ from §10.7, using Eq. (10-26) to explain why both faulty branches share $\mathrm{NMSE}=1.5$.
2. Extend to diagonally loaded subarray covariance $\mathbf{R}_{nn,\mathcal{I}}+\varepsilon\mathbf{I}$ ($\varepsilon=0.5$), comparing weights, normalized noise power, and white-noise gain $\mathrm{WNG}=1/\|\vec{w}_{\mathcal{I}}\|_2^2$ under symmetric $\vec{d}_{\mathcal{I}}=[1,1]^\top$ vs. asymmetric $\vec{d}_{\mathcal{I}}=[1,0.5]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-26">
<summary>Hint and Full Solution (Vol. 3 · E10-26)</summary>

- **Starting hint**: Solve the $2\times 2$ subarray linear system $\mathbf R_{nn,\mathcal I}\vec q_{\mathcal I}=\vec d_{\mathcal I}$ directly with and without $+\varepsilon\mathbf I$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-26](../solutions_en/exercises/ch10.md#e10-26)
</details>

<a id="e10-27"></a>

#### E10-27: PDM CIC Signed vs. Unsigned Bit Width, Passband Droop, and Stereo Edge Skew

Two digital MEMS mics share `PDM_CLK` ($f_{\mathrm{PDM}}=3.072\ \mathrm{MHz}$, target $f_s=48\ \mathrm{kHz}$, total decimation $64$) with 4th-order CIC ($N=4,M=1$), $c=343\ \mathrm{m/s}$, forming a $d=12\ \mathrm{mm}$ first-order endfire cardioid pair (Mic 1 rising-edge latch, Mic 2 falling-edge latch).

Verify four items via Eq. (10-4):

1. Minimum overflow-free register widths and 24-bit signed headroom for Stage-1 $R_1=16$ vs. single-stage $R_2=64$ under **unipolar unsigned $\{0,1\}$ ($B_{\mathrm{in}}=1$)** and **bipolar signed two's-complement $\{-1,+1\}$ ($B_{\mathrm{in}}=2$)**.
2. 4th-order droop and group delay at $f=7\ \mathrm{kHz}$ (contrasted against $f_{\mathrm{PDM}}=1.024\ \mathrm{MHz}, R=64$).
3. Endfire null skew from half-cycle edge offset.
4. $180^\circ$ vs. $0^\circ$ residual response at $1\ \mathrm{kHz}$ when hidden HAL `VOICE_COMMUNICATION` induces gain mismatch $(1.0, 0.8)$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-27">
<summary>Hint and Full Solution (Vol. 3 · E10-27)</summary>

- **Starting hint**: Plug $B_{\mathrm{in}}=1$ vs. $2$ into Eq. (10-4), then compare half-cycle edge skew $\Delta t_{\mathrm{PDM}}$ against inter-mic delay $d/c$.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-27](../solutions_en/exercises/ch10.md#e10-27)
</details>

<a id="e10-28"></a>

#### E10-28: ITU-T P.340 Double-Talk Duplex Classification and ITU-T P.808 Crowdsourced Rater Screening

In this teaching example, whole-segment single-talk RMS is $u_{\mathrm{S,st}}=u_{\mathrm{R,st}}=0.20$. Candidates A, B, and C have single-talk ERLEs of $48$, $35$, and $32\ \mathrm{dB}$ and double-talk whole-segment RMS values $(u_{\mathrm{S,dt}},u_{\mathrm{R,dt}})$ of A $(0.04,0.20)$, B $(0.08,0.10)$, and C $(0.16,0.18)$.

Use the synthetic ballots below to test P.808 screening. Each worker casts one integer vote from $1$ to $5$ on Candidate C's four clips, a trapping clip requesting $1$, and two gold clips (prior means $4.8$ and $1.4$). Accept a worker if both gold errors are at most $1.0$ and $r_{\mathrm{clean}}>r_{\mathrm{deg}}$. Classify P.340 attenuation and compare means before and after screening (see [P.808 Annex A five-category scale](https://www.itu.int/rec/T-REC-P.808-202106-I/en)).

| Rater | Trapping Score | Gold Pair (Clean, Deg) | Candidate C Four-Clip Scores |
|---|---:|---|---:|
| w1 | 1 | (5, 1) | 4, 5, 4, 5 |
| w2 | 1 | (4, 2) | 4, 4, 5, 4 |
| w3 | 1 | (5, 2) | 5, 4, 4, 4 |
| w4 | 1 | (5, 1) | 4, 4, 4, 5 |
| w5 | 3 | (3, 3) | 3, 3, 3, 3 |
| w6 | 1 | (2, 4) | 1, 2, 1, 2 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch10.md#e10-28">
<summary>Hint and Full Solution (Vol. 3 · E10-28)</summary>

- **Starting hint**: Evaluate send and receive attenuation via Eq. (10-22) first, then filter out raters who fail the trapping or gold-clip criteria.
- **Full derivation and check**: See [solutions_en/exercises/ch10.md#e10-28](../solutions_en/exercises/ch10.md#e10-28)
</details>

<a name="sec-10-9"></a>

### 10.9 Chapter Summary

1. **Reference Pipeline, Digital Buses, and Three Real-Time Killers**: Adaptive front ends enforce `AEC → WPE → BF → Nonlinear Post-Filtering`. Symmetric WOLA incurs full-window structural latency $N$, buses span PDM/I²S/TDM/A²B/UAC2, and full-duplex DMA ping-pong buffering pairs `RX Cache Invalidate` and `TX Cache Clean` with 64-byte-aligned Acquire/Release lock-free SPSC queues.
2. **Pickup, SRO Sync (Canonical Reference), and Cubic Farrow**: Balance EIN–PGA–ADC–AOP gain trees, Helmholtz port resonance, and PDM CIC register widths. Separate crystals at $100\ \mathrm{ppm}$ hit a $4\ \mathrm{kHz}$ phase null in $1.25\ \mathrm s$, requiring jump-gated slope estimation and stateful cubic Horner Farrow resampling (`~68.0 dB` SNR at $1\ \mathrm{kHz}$, or $2\times$ oversampled for full-band fidelity).
3. **Edge Neural Enhancement, Quantization, and Real-Time Budgets**: Master the evolution from RNNoise, PercepNet, and DeepFilterNet3 to GTCRN (`48.2K` params, `70.5 KiB` explicit state) and FastEnhancer / `faster-enhancer.c`. Apply W8A16 or dynamic W8A8 + FP16-state quantization, sensitive-layer whitelists, pure-real ONNX export with zero-copy `I/O Binding`, and per-frame P99 deadline checks to expose the "mean $\mathrm{RTF}_{\mathrm{cpu}}<1$" false green light.
4. **Certification, Evaluation Suite (Canonical Reference), and Self-Healing**: Align with Teams/Zoom, 3GPP TS 26.131/132, ITU-T P.1100–P.1150, and ETSI TS 103 224 limits; combine `POLQA / DNSMOS / AECMOS / URGENT 2025 / MeetEval` with Wilcoxon + Bootstrap CI gates; and deploy four-cue dead-mic self-healing (G09) plus time-varying/proprioceptive covariance suppression for onboard ego-noise (G14).

> **End-of-Chapter Handoff**: This chapter carried array algorithms from offline simulation onto real embedded pipelines—closing the three real-time killers, digital buses and clock sync, edge neural quantization, industrial certification, bookwide evaluation standards, and dead-mic plus ego-noise recovery. Yet smart speakers, conference bars, phones, wearables, vehicles, and embodied robots operate under vastly different apertures, power envelopes, and noise fields. [Chapter 11: End-to-End Array System Selection and Acceptance Guide](11_selection-guide.md) next integrates all ten chapters into an actionable selection, statistical gating, and OTA sign-off playbook.

---

> 📄 Page Info: 14 numbered figures (including 2 native bilingual intuition figures) + 7 real-audio clinic spectrograms | [Back to Overview](00_overview.md)
