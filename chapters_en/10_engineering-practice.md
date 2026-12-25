🌐 [简体中文](../chapters/10_engineering-practice.md) ｜ **English**

> **Chapter 10 · Engineering Implementation, Evaluation, and Industrial Practice** | [Overview](00_overview.md) | Previous: [Chapter 9](09_source-tracking.md) | Next: [Chapter 11](11_selection-guide.md)

---

## 10. Engineering Implementation, Evaluation, and Industrial Practice

A single speech frame has less than $100\ \mathrm{ms}$ to travel from a microphone diaphragm to a speech recognizer or calling codec. Trace one $8\ \mathrm{ms}$ chunk through that real-time chain: sound enters the housing port and waterproof membrane, becomes digital samples via the MEMS sensor, preamplifier, and ADC, moves into memory via hardware DMA, then passes through linear AEC, multichannel WPE, beamforming, and single-channel NS/AGC before its frame deadline expires.

Chapters 1–9 examined each algorithm in isolation. Once assembled inside real hardware, user experience is governed by system-level coupling: causal stage ordering, playback reference tap points, independent crystal drift and driver buffering, fixed-point headroom and battery budgets, and acceptance tests that no single score can game.

> **Scope, Dual-Track Guide, and Interactive Entry**: Follow the main track for core hardware pipelines, synchronization, compute budgets, and acceptance testing; three subsections marked `[★★ Advanced]` (stateful SRC equations, distributed nodes, and `Q1.15` rounding details) can be skipped on a first pass. Pair this chapter with the interactive [Pipeline & Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en) and the Group G09 real-speech fault clinic in §10.3.2. Exercise entry points live in [§10.8](#sec-10-8), while upstream C/C++ headers, library walkthroughs, and CLI logs live in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md).

To prevent cross-chapter ambiguity, **RTF** in this chapter stands exclusively for **Real-Time Factor** (processing time divided by newly advanced source audio duration), while the beamforming term "target relative transfer function" is always written out in full. Other engineering abbreviations (AFE, SRO, SRC, etc.) are expanded where they first appear.

<a name="sec-10-1"></a>

### 10.1 Reference Pipeline and End-to-End Latency

No single pipeline fits every industrial audio front end. Figure 22 presents a modular reference architecture designed to clarify physical dependencies among signal streams, the acoustic echo loop, and statistical estimators—not to require enabling every block on every product.

Alongside the classic serial trunk "Synchronized Multichannel Capture (`X_raw`) → Linear AEC (per-mic linear residual `X0`) → Multichannel WPE (`X_wpe`) → Analytic Beamforming (MVDR/GEV) → Per-Stream Post-Processing (`RES/NLP + NS/AGC`) → KWS/ASR," spatial and separation cues flow along three parallel or alternative branches:

1. **Localization and tracking branch**: taps multichannel phase or cross-correlation features at either `X0` (post-AEC) or `X_wpe` (post-WPE), emitting capture-timestamped directional state `D` (direction, covariance, and validity horizon) without altering waveforms directly.
2. **Guided spatial statistics branch (GSS)**: uses speaker activity segments to constrain cACGMM masks, then pairs those soft TF masks with `X_wpe` multichannel spectra **retaining original magnitudes, phases, and power scale** to accumulate target and interference SCMs for analytic beamforming.
3. **Neural separation or Continuous Speech Separation (CSS) branch**: runs downstream of `X_wpe` to emit one or more separated streams, bypassing analytic beamforming. When multiple concurrent streams are emitted, downstream post-processing and ASR should run per stream (or select one target stream first) rather than remixing back to mono; if the network already handles denoising and level regulation, check via ablation whether to bypass legacy NS/AGC.

![Figure 22: Far-field voice front end with closed acoustic echo loop, linear AEC/RES split, and conditional branches](../figures_en/fig22_pipeline.png)

When reading Fig. 22(a), first trace the closed physical echo loop `A_echo` (loudspeaker → room/enclosure → microphone) and check the **playback reference tap `R_ref`**. Far-end audio can pass through prompt mixing, EQ, dynamic compression, and volume control before reaching the DAC and power amplifier. Tapping `R_ref` after those digital stages and before the DAC ensures the reference captures actual playback content and tracks changes promptly.

Fixed linear EQ and constant gain can be absorbed into the effective echo path, so an upstream tap does not inherently cause divergence; however, missing an independently mixed prompt or rapid volume steps creates mismatch that depends on filter length and adaptation speed. Notice also the purple dashed **side-channel bypass from Linear AEC to per-stream RES/NLP** along the bottom of Fig. 22(a): linear AEC performs strictly linear subtraction ahead of beamforming while forwarding residual-echo PSD and coherence metadata to post-beamformer RES/NLP, preserving inter-microphone phase coherence.

Inspecting conditional routing in Fig. 22(b), verify port symbols (`X0`, `X_wpe`, `D`, `C_ctrl`) rather than guessing by color. Keep two signal types distinct: `R_ref` is a continuous audio waveform entering convolution, whereas central gating `C_ctrl` carries near-end activity, far-end energy, and double-talk metadata. Individual modules consume `C_ctrl` differently, so a single VAD bit should not be wired blindly to every module's freeze input.

Tailor the pipeline to physical product constraints (see [Chapter 3, §3.1](03_array-geometry.md#sec-3-1), [Chapter 11, §§11.3–11.4](11_selection-guide.md#sec-11-3), and [Chapter 14, §14.2](14_spatial-wearable-arrays.md#sec-14-2) for scenario-driven geometry and architecture selection):

- Pure recorders and playback-free sensor arrays generate no self-echo and omit AEC.
- Close-talk headsets or damped cabins where late reverberation does not affect WER can skip multichannel WPE matrix inversions.
- Fixed-seat automotive or kiosk arrays with known target geometry can use calibrated steering vectors or fixed superdirective weights without real-time DOA tracking.
- VAD, far-end activity detection, and double-talk detection are side-chain estimators emitting `C_ctrl` metadata rather than inline waveform blocks.

Deciding whether linear AEC sits *before* beamforming (`AEC → BF`) or *after* it (`BF → AEC`) boils down to **Linear Time-Invariant (LTI) commutativity versus an $M\times$ compute trade-off**. Let $x[n]$ be the far-end playback reference and $h_m[n]$ be the linear echo path from the loudspeaker to microphone $m$. When beamformer weights $w_m$ are **fixed and time-invariant**, linear convolution commutes with constant weighted summation:

$$\sum_{m=1}^{M} w_m\,(h_m * x)[n] = \left(\sum_{m=1}^{M} w_m h_m\right) * x[n] = h_{\mathrm{eq}} * x[n].$$

In that fixed-beam regime, `BF → AEC` collapses $M$ echo paths into one equivalent path $h_{\mathrm{eq}}$, requiring just one linear AEC instead of $M$ parallel channels and cutting AEC compute and state RAM by $M\times$. As soon as weights $w_m(t)$ switch across talker turns, steer adaptively, or pass through nonlinear spectral subtraction or AGC, however, $h_{\mathrm{eq}}(t)$ loses time-invariance and `BF → AEC` suffers audible **reconvergence echo bursts** on every turn.

Adaptive front ends therefore pay the $M\times$ linear-AEC compute budget upfront (`AEC → BF`) so every per-mic path $h_m$ remains physically stationary, while deferring single-channel nonlinear RES/NLP until after beamforming. Ordering among WPE, beamforming, and single-channel post-filtering follows channel dimensionality: multichannel WPE exploits raw inter-mic diversity before beamforming, whereas single-channel WPE or joint neural networks sit wherever their input contracts specify.

<a name="sec-10-1-1"></a>

#### 10.1.1 Latency Cannot Be Estimated by Summing Every Module's Window or Runtime

End-to-end latency in real-time calling or voice interaction cannot be estimated by summing module window lengths or isolated runtimes. Instead, decompose critical paths along the Directed Acyclic Graph (DAG) into five physical waiting categories:

| Category | Meaning | Typical Sources |
|---|---|---|
| Lookahead / Algorithmic Wait | Future input samples required before emitting current output | Centered windows, bidirectional layers, decision confirmation windows |
| Buffering | Driver, Direct Memory Access (DMA), network, or frame-assembly waits | Audio callback period, jitter buffers, full-chunk inference |
| Compute | Execution time from input readiness to output completion | Fast Fourier Transform (FFT), matrix factorizations, neural inference |
| Scheduling | Time spent ready in queue before running | OS preemption, queue backlog, accelerator contention |
| Decoding & Interaction | Downstream critical path past the AFE | Streaming ASR decoding, network round-trip, TTS playback prep |

A common accounting mistake is stating unconditionally that **STFT / WOLA steady-state algorithmic delay equals either the window length $N$ or the hop size $H$** without specifying the reconstruction regime (see [Chapter 0, §0.2.4](00_math-foundations.md#sec-0-2-4), Eq. (0-16)). Consider causal streaming frequency-domain beamforming at $f_s=16\ \mathrm{kHz}$, analysis window $N=512$ samples ($32\ \mathrm{ms}$), hop $H=128$ samples ($8\ \mathrm{ms}$), and zero extra lookahead ($K_{\mathrm{look}}=0$):

1. **Standard symmetric WOLA ($\sqrt{\mathrm{Hann}}$ or dual-Hann COLA) incurs full-window latency $N$**: In symmetric WOLA ([Chapter 0, §0.2.4](00_math-foundations.md#sec-0-2-4), Eq. (0-16)), both analysis and synthesis windows span all $N$ samples and taper smoothly to zero at both ends. Every $H=128$ newly arrived samples ($T_{\mathrm{hop}}=8\ \mathrm{ms}$) combine with $N-H=384$ buffered past samples to run FFT/filtering/iFFT, yet those newest samples sit at the tapered right edge and require all $N/H-1=3$ subsequent frames (another $N-H=384$ samples, or $24\ \mathrm{ms}$) to complete COLA overlap-add. Steady-state structural delay is therefore

    $$T_{\mathrm{WOLA}}=\frac{H+(N-H)}{f_s}=\frac{N}{f_s}=32\ \mathrm{ms},$$

    rather than $8\ \mathrm{ms}$. Readers often ask why the first new hop $[0,128)$ cannot be played out right after Frame $0$ ($8\ \mathrm{ms}$) finishes processing it. Under a normalized periodic $\sqrt{\mathrm{Hann}/2}$ analysis/synthesis window, the per-frame squared overlap weight is $w^2[n]=\frac{1}{4}\bigl(1-\cos\frac{2\pi n}{512}\bigr)$. Tracing the hop's trailing sample $x[127]$ across all four overlapping frames shows four strictly nonzero weights and makes the $32\ \mathrm{ms}$ wait concrete:

    | Frame | Ready Time | Window Sample Span | Index & Squared Weight of $x[127]$ | Ready to Emit Block $[0,128)$? |
    |---:|---:|---|---|---|
    | Frame 0 | $8\ \mathrm{ms}$ | $[-384,128)$ | Tapered right edge (index $511$); 1st squared weight $\approx 0.00002$ | No (heavily attenuated) |
    | Frame 1 | $16\ \mathrm{ms}$ | $[-256,256)$ | Right half (index $383$); adds 2nd squared weight $\approx 0.253$ | No (cumulative $\approx 0.253$; missing 2 frames) |
    | Frame 2 | $24\ \mathrm{ms}$ | $[-128,384)$ | Window center (index $255$); adds 3rd squared weight $\approx 0.500$ | No (cumulative $\approx 0.753$; missing last frame) |
    | Frame 3 | $32\ \mathrm{ms}$ | $[0,512)$ | Left half (index $127$); adds 4th squared weight $\approx 0.247$; exact 4-frame sum $=1.000$ | **Yes (full hop reconstructed)** |

    Note that although the hop's leading sample $x[0]$ visits indices $384\to 256\to 128\to 0$ with periodic Hann squared weights $0.25,0.50,0.25,0$ (vanishing at index $0$ in Frame 3), blockwise delivery must wait until the entire hop $[0,128)$—through $x[127]$—completes its four-frame overlap sum at Frame 3 ($t=32\ \mathrm{ms}$); hence $x[0]$, arriving at $t=0$, incurs the full $32\ \mathrm{ms}$ structural delay. Under symmetric WOLA, halving $N$ from $32\ \mathrm{ms}$ to $16\ \mathrm{ms}$ at fixed $H=8\ \mathrm{ms}$ cuts steady-state delay by $16\ \mathrm{ms}$ at the expense of coarser frequency resolution and shorter reverb coverage. Any additional right context of $K_{\mathrm{look}}$ future frames adds $K_{\mathrm{look}}H/f_s$ on top.

2. **Analysis-only processing, overlap-save, and asymmetric short-synthesis windows can reduce structural delay.** For downstream tasks that consume only spectral features, such as DOA, VAD, and KWS, the analysis can run as soon as the current hop's $H$ new samples arrive. The block wait can be as short as $T_{\mathrm{hop}}=8\ \mathrm{ms}$.

    For linear FIR filtering with [overlap-save (OLS)](06_aec.md#sec-6-2-1), a filter of length $L$ requires $H\le N-L+1$ to emit the last $H$ samples of each $N$-point inverse transform free of aliasing. Unlike symmetric WOLA, which waits for subsequent tapered frames to sum back to $1$, OLS uses no synthesis window overlap-add: the $N-H\ge L-1$ buffered old samples absorb circular-convolution wrap-around so the trailing $H$ alias-free samples leave immediately after one inverse FFT. The block wait can therefore drop to one hop, with any delay intrinsic to the filter counted separately.

    Mauler and Martin's asymmetric low-latency window pairs retain a long analysis history and place synthesis over the newest $M_s\ll N$ samples, reducing structural delay to $M_s/f_s$.

    Shortening the analysis history can keep the same steady-state block delay if the filtering or reconstruction conditions still hold, at the cost of lower frequency resolution.

3. **DMA period alignment and strictly causal history**: When the driver delivers $B_{\mathrm{io}}=160$-sample ($10\ \mathrm{ms}$) callbacks while the front end steps by $H=128$ samples ($8\ \mathrm{ms}$), non-divisible block sizes cause periodic remainder waits (traced in Exercise [E10-08](#e10-08)); matching DMA period to $128$ samples removes cross-block assembly wait. Meanwhile, causal predict-then-update WPE, recursive covariance smoothing, Kalman tracking, and causal AGC read strictly past frames and add zero future lookahead.

Across a multi-module DAG, denote module $v$'s upstream readiness time by $r_v$, completion time by $c_v$, execution time by $s_v$ ($\mathrm{s}$), and direct predecessors by $\mathcal{P}(v)$. Under contention-free parallel hardware scheduling:

$$
\begin{aligned}
r_v&=\max_{u\in\mathcal P(v)}c_u,\\
c_v&=r_v+s_v,
\end{aligned}
\tag{10-1}
$$

seeded at source nodes by capture buffering. Decomposing causal path $p$ from acoustic input to target endpoint into five non-overlapping waits sets end-to-end latency via the slowest critical path:

$$
\begin{aligned}
L_p&=L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}\\
&\quad+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}\\
&\quad+L_{p,\mathrm{decode}},\\
L_{\mathrm{e2e}}&=\max_p L_p,
\end{aligned}
\tag{10-2}
$$

where the five subscripts match the waiting categories tabulated above along path $p$ (excluding non-critical side branches).

![Figure 24: Parallel DAG critical path and system end-to-end latency budget](../figures_en/fig24_latency_budget.png)

Reading both panels of Fig. 24 clarifies parallel scheduling and endpoint-specific latency ledgers:

- **Panel (a) (Parallel DAG critical path, Eq. (10-1))**: After a shared $32\ \mathrm{ms}$ framing buffer, audio enters two genuinely parallel branches—Branch A ($4\ \mathrm{ms}$) and critical Branch B ($7\ \mathrm{ms}$)—before a $3\ \mathrm{ms}$ join post-processing stage. The shared $32\ \mathrm{ms}$ buffer counts once and Branch A waits $3\ \mathrm{ms}$ at the join, finishing in $32+\max(4,7)+3=42\ \mathrm{ms}$; serializing both branches on a single core delays completion to $32+4+7+3=46\ \mathrm{ms}$ (red dotted line).
- **Panel (b) (System critical path vs. causal history)**: Capture/framing ($32\ \mathrm{ms}$), lookahead ($16\ \mathrm{ms}$), compute ($14\ \mathrm{ms}$), and scheduling ($6\ \mathrm{ms}$) sum at the green dashed line to **$68\ \mathrm{ms}$ continuous audio output latency** (uplink calling PCM); appending a $25\ \mathrm{ms}$ backend confirmation window yields **$93\ \mathrm{ms}$ keyword-decision latency** (KWS or streaming ASR first token). The dashed gray bar below reminds us that causal WPE, covariance, and Kalman histories read only past frames without blocking the critical path.

Keep **VAD hangover delay** distinct from audio playback latency as well: holding VAD active for $200\ \mathrm{ms}$ after speech stops protects trailing unvoiced consonants and delays *end-of-utterance events* only, without delaying continuous waveform samples already streamed out frame by frame.

**Reference application budgets and converter group delays.** Before dividing the five buckets above among modules, anchor the endpoints and converter waits to concrete product requirements:

- **Networked voice communication**: [ITU-T G.114 (05/2003)](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-G.114-200305-I!!PDF-E&lang=e&type=items) gives $400\ \mathrm{ms}$ as a general network-planning guideline between user-network interfaces (UNIs); mouth-to-ear delay under $150\ \mathrm{ms}$ is approximately transparent for most applications, though highly interactive tasks feel delay sooner. If a product allocates $100\text{--}130\ \mathrm{ms}$ of a $150\ \mathrm{ms}$ budget to codec, network jitter, and playback, $20\text{--}50\ \mathrm{ms}$ remains for its local AFE under matching endpoints.
- **Ear-worn monitoring and hear-through**: Open/vented hearing-aid preferences vary with insertion gain, leakage, and stimulus, making $5\text{--}10\ \mathrm{ms}$ a comparison design range ([Lelic et al., 2022](https://findresearcher.sdu.dk/ws/portalfiles/portal/211819810/Lelic_et_al_JASA2022.pdf)); [2025 21 CFR 800.30](https://www.govinfo.gov/content/pkg/CFR-2025-title21-vol8/pdf/CFR-2025-title21-vol8-sec800-30.pdf) caps acoustic input-to-output processing delay at $15\ \mathrm{ms}$ for defined OTC air-conduction hearing aids.

  For unity-gain TWS transparency, pushing the first comb notch to at least $5\ \mathrm{kHz}$ requires $\tau\le 100\ \mu\mathrm{s}$ by [Chapter 14, Eq. (14-27)](14_spatial-wearable-arrays.md#sec-14-10); a $0.5\text{--}1\ \mathrm{ms}$ compromise budget requires checking measured in-band ripple against listening targets.

- **ADC/DAC digital-filter group delay**: Check part, rate, filter mode, and applicable frequency band. Tables 26, 34, and 40 of the [TI TLV320ADC6140 datasheet](https://www.ti.com/lit/ds/symlink/tlv320adc6140.pdf) give typical delays of $17.1/f_s$, $7.7/f_s$, and $4.1/f_s$ at $48/44.1\ \mathrm{kHz}$. The respective delay characterization bands extend to $0.454f_s$, $0.365f_s$, and $0.325f_s$. Read the passband-ripple row for the magnitude passband. At $16/14.7\ \mathrm{kHz}$, Tables 23, 31, and 37 give $15.7/f_s$, $7.6/f_s$, and $4.3/f_s$. Table 8 of the [PCM510xA datasheet](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf) lists a low-latency playback filter delay of $3.5/f_s$.

**Worked end-to-end hardware plus algorithm latency ledger.** Consider a $16\ \mathrm{kHz}$ symmetric WOLA front end with $N=512$ ($32\ \mathrm{ms}$), hop $H=128$ ($T_{\mathrm{hop}}=8.00\ \mathrm{ms}$), hop-aligned input DMA Ping-Pong half-buffers ($B_{\mathrm{DMA}}=128$), compute time $T_{\mathrm{comp}}=3.50\ \mathrm{ms}<T_{\mathrm{hop}}$, and negligible scheduling jitter. The table below contrasts **asynchronous uplink delivery** (pushing straight to ASR or RTP once computed) against **synchronous Ping-Pong playback** (clocked out via a matched TX DMA double buffer to a DAC):

| Latency Stage | Async Uplink (ms) | Sync Ping-Pong (ms) | Physical Source & Accounting Rule |
|---|---:|---:|---|
| ADC / $\Sigma\Delta$ decimation group delay $L_{\mathrm{ADC}}$ | $0.98$ | $0.98$ | At $16\ \mathrm{kHz}$: linear phase $15.7/f_s$, low latency $7.6/f_s\approx 0.48\ \mathrm{ms}$ |
| Input DMA Ping-Pong capture fill $L_{\mathrm{DMA,in}}$ | $8.00$ | $8.00$ | Collects $H=128$ fresh samples before Half-Transfer IRQ |
| Symmetric WOLA overlap-add wait $L_{\mathrm{OLA}}$ | $24.00$ | $24.00$ | Waits $N/H-1=3$ hops (combined with above: $T_{\mathrm{WOLA}}=32\ \mathrm{ms}$) |
| DSP compute / TX Ping-Pong window | $+3.50$ | $+8.00$ | Async adds $T_{\mathrm{comp}}$; sync absorbs it inside $T_{\mathrm{hop}}$ |
| DAC digital-filter group delay $L_{\mathrm{DAC}}$ | — | $0.22$ | Low-latency mode $3.5/f_s$ (local playback path only) |
| **Total end-to-end latency** | **$36.48$** | **$41.20$** | An OLS or short-synthesis design that can reconstruct the corresponding output as soon as the current input hop is complete removes the $24.00\ \mathrm{ms}$ wait for subsequent hops shown here. Recalculate filter group delay and computation for the new design |

Two accounting rules keep this ledger exact. First, never double-count the first hop: filling the $H=128$-sample input DMA buffer ($8.00\ \mathrm{ms}$) is already the first hop of symmetric WOLA ($T_{\mathrm{WOLA}}=32.00\ \mathrm{ms}$), while the remaining $(N-H)/f_s=24.00\ \mathrm{ms}$ is the overlap-add synthesis wait.

Second, separate **asynchronous uplink** from **synchronous Ping-Pong buffering**. On an asynchronous uplink, enhanced frames leave as soon as compute ends, so $T_{\mathrm{comp}}=3.50\ \mathrm{ms}$ adds directly ($36.48\ \mathrm{ms}$). Under synchronous Ping-Pong playback, TX DMA likewise alternates between two Ping/Pong drawers: while the DAC clocks out the previous $8.00\ \mathrm{ms}$ drawer, the DSP has that entire $8.00\ \mathrm{ms}$ window to finish computing ($3.50\ \mathrm{ms}$) and fill the spare drawer, which only swaps to the DAC at the next $8.00\ \mathrm{ms}$ tick. As long as $T_{\mathrm{comp}}+L_{\mathrm{sched}}\le T_{\mathrm{hop}}=8.00\ \mathrm{ms}$, compute time is fully absorbed inside the $8.00\ \mathrm{ms}$ TX double-buffer window ($40.98\ \mathrm{ms}$ to TX DMA swap, $41.20\ \mathrm{ms}$ including DAC)—so avoid double-counting $3.50\ \mathrm{ms}$ and $8.00\ \mathrm{ms}$ (cf. Exercise [E10-17](#e10-17)).

Formal test reports should avoid reporting a bare "mean latency" alone. Include median ($\mathrm{p50}$) and tail quantiles ($\mathrm{p95}$, $\mathrm{p99}$), sample count, test duration, and quantile interpolation convention (nearest-rank vs. linear differences are examined in Chapter 11, Exercise [E11-04](11_selection-guide.md#e11-04)).

Tabulate cold-start initialization (file loading, graph compilation, arena allocation, first-frame warm-up) separately from steady-state streaming, and state exact physical endpoints, power governors, and concurrent background load.

<a name="sec-10-1-2"></a>

#### 10.1.2 Real-Time Callback Deadlines and Lock-Free Data Transport

Real-time audio backends—such as PortAudio, macOS/iOS Core Audio, Windows WASAPI, and embedded DMA interrupt service routines—fire callbacks on strict hardware clock ticks. The callback thread has one core obligation: finish sample transport and return before its period deadline.

Performing heap allocations (`malloc`/`new`), blocking mutex locks, file I/O, formatted logging, or variable-latency neural inference inside a callback risks priority inversion and unbounded stalls that starve hardware buffers. See the [official PortAudio callback guidelines](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html) for practical real-time coding rules.

Production audio stacks typically decouple lock-free transport from heavy DSP and neural inference across three thread tiers:

- **High-priority audio callback thread**: executes deterministic memory copies (interleaved/planar conversion), reads hardware capture/DAC timestamps and overflow flags, and pushes or pops pre-allocated Single-Producer Single-Consumer (SPSC) lock-free ring buffers. Only ultra-lightweight DSP with static allocation and worst-case runtime far below one period should run inline.
- **DSP / model-inference worker thread**: pulls hop-sized blocks from the input ring buffer, runs AEC, WPE, beamforming, and ASR/KWS, and writes enhanced audio into the output ring buffer.
- **Low-priority telemetry thread**: asynchronously aggregates deadline misses, dropped-sample counts, and queue high-water marks without blocking real-time paths.

On microcontrollers or RTOS-driven audio DSPs such as ARM Cortex-M7, Cortex-A, or Cadence HiFi, algorithm engineers often wonder how the CPU and audio peripheral can disagree on the exact same memory address. Separating three hardware roles makes the mechanism transparent:

- **DMA (Direct Memory Access)**: a dedicated **hardware mover** shuttling audio blocks between the codec peripheral and main memory without CPU involvement;
- **Ping / Pong Double Buffer**: a contiguous block twice one frame period, split into two **alternating drawers** (Ping and Pong) so the mover fills one drawer while the CPU safely processes the other;
- **Write-Back Data Cache**: the CPU's fast **desk scratchpad** that caches recent reads and delays writing new results back to main memory.

One sentence summarizes the hazard: **DMA only sees main memory and cannot see the CPU's scratchpad**. In field bring-up, enabling L1 data cache on a Cortex-M7 prototype frequently triggers rhythmic stuttering or crackles because DMA deposits fresh microphone frames into SRAM while the CPU keeps reading stale lines from its cache.

![Figure 106: Lock-free real-time audio pipeline and DMA ping-pong double buffering](../figures_en/fig106_realtime_lockfree_dma.png)

[Open Figure 106 at full size (real-time audio pipeline)](../figures_en/fig106_realtime_lockfree_dma.png)

Reading Fig. 106 from left to right aligns all three boundaries: hardware DMA Ping/Pong buffers and the ISR callback, the atomic-index SPSC ring queue, and the fixed-memory DSP worker with an async telemetry bypass. Focus on the red dashed **`Cache Coherency Boundary`** on the left and enforce three actions:

| Path & Boundary | What Happens in Hardware | Required Cache Action & Failure Symptom |
|---|---|---|
| **Capture path (RX)** | DMA writes fresh audio into main SRAM/DDR without notifying the CPU cache | Run **`Cache Invalidate`** before reading a newly filled half-buffer; omitting it causes the CPU to read stale prior frames (rhythmic stuttering or noise bursts) |
| **Playback path (TX)** | CPU-computed output waveforms remain in write-back cache while main memory holds old samples | Run **`Cache Clean`** before handing the buffer to TX DMA; omitting it makes the DAC replay stale frames |
| **Cache-line alignment** | Cache maintenance operates in full $32\ \mathrm{B}$ or $64\ \mathrm{B}$ cache lines | Align buffer base address and half-buffer byte size to cache-line multiples so `Invalidate` does not wipe neighboring control variables |

The cleanest permanent hardware fix maps DMA Ping-Pong buffers into **Non-Cacheable SRAM** through the Memory Protection Unit (MPU), or places them in cache-bypassed DTCM once DMA bus master reachability is confirmed.

Under variable-size host callbacks where `frameCount` varies per call, advance read and write pointers strictly by the actual `frameCount` while tracking global sample intervals for both captured inputs and committed outputs. Upstream PortAudio callback field layouts and pinned revisions are documented in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md) and the [upstream lock index](../codes/chapters/ch00/SOURCES.lock.json); variable-callback pairing is worked out in Exercise [E10-17](#e10-17).

When burst load fills a ring buffer, choose explicitly among dropping the oldest unread block, dropping the newest block, or bypassing heavy post-filtering to emit linear beamformer audio directly. Silent drops tear FIR history, blocking stalls capture, and unbounded queues inflate interactive latency.

Our teaching baseline [`RingBuffer`](../codes/chapters/ch10/core/engineering.py) demonstrates deterministic "drop oldest and increment `dropped`" semantics, while [`simulate_deadline_queue`](../codes/chapters/ch10/core/engineering.py) separates **per-frame deadline misses**, **queue high-water mark**, and **full-queue frame drops** on a serial worker. When completion and arrival share the same instant, completed slots release before admitting the new frame, and finishing exactly on the deadline counts as on-time (Exercise [E10-16](#e10-16)). Hardware bring-up should also track driver **playback underruns** and **capture overruns** (collectively `xrun` on Linux).

On embedded and gateway Linux devices, ALSA (Advanced Linux Sound Architecture) distinguishes interruption causes via negative error codes: `-EPIPE` marks capture overrun or playback underrun, `-ESTRPIPE` marks hardware suspend (distinct from VAD hangover), `-ENODEV` marks device disconnect, and virtual echo-reference plugins may return `-ENODATA` before linked playback starts.

Match recovery actions to the error code ([official ALSA PCM documentation](https://www.alsa-project.org/alsa-doc/alsa-lib/pcm.html)): try `snd_pcm_resume` on `-ESTRPIPE` before falling back to `snd_pcm_prepare`, while waiting for playback readiness on `-ENODATA` outside `snd_pcm_recover`.

Importantly, driver recovery does not guarantee a gapless physical timeline. Although [`snd_pcm_resume`](https://www.alsa-project.org/alsa-doc/alsa-lib/group___p_c_m.html) can preserve unread FIFO samples across suspend, independent crystal oscillators keep ticking so cross-device clock offsets can jump. Record an exact dropped-sample count only when hardware counters or monotonic timestamps verify $N$ lost samples; otherwise record the gap length as unknown (`null`) and explicitly trigger AEC, SRC, and WPE history realignment.

**Real-hardware loopback and driver-timestamp benchmark (MacBook Air).** To inspect how driver callback timestamps relate to physical acoustic loopback offsets, we opened a $48\ \mathrm{kHz}$ full-duplex Core Audio + PortAudio stream on a MacBook Air (`Mac17,3`), reading one application channel from the built-in input and submitting the same chirp to both channels on the built-in output. The logs do not identify the physical transducers serving those channels (English guide in [MacBook Air latency notes](../codes/chapters/README_EN.md#macbook-audio-latency); immutable original capture archive in `codes/chapters/ch10/examples/macbook_audio_latency/`):

- **Total acoustic round-trip offset (Playback Buffer → Speaker → Air → Mic → Capture Buffer)**: injecting a $20\ \mathrm{ms}$, $900\text{--}4500\ \mathrm{Hz}$ linear chirp at playback index $n_{\mathrm{out}}$ and locating peak normalized cross-correlation $n_{\mathrm{in}}$ on the demeaned capture (muted max correlation $0.109$, active min $0.659$). Across $20$ trials at $128$-frame callbacks, the median offset was $5103$ samples ($106.31\ \mathrm{ms}$; reopening an identical stream gave $105.60\ \mathrm{ms}$); at $480$-frame callbacks, it was $5555$ samples ($115.73\ \mathrm{ms}$).
- **Forward-relay timestamp pairing and differential offset cancellation (Capture → Software Delay Line → Playback)**: A single absolute loopback mixes acoustic flight time, hidden system buffers, and driver offset into one number. Alternating two known software delays—$60\ \mathrm{ms}$ ($2880$ samples) and $100\ \mathrm{ms}$ ($4800$ samples)—on the same $128$-frame stream isolates incremental accuracy by subtraction:

| Inserted Software Buffer | Trials | Median Double-Echo Acoustic Spacing | Median Forward ADC→DAC Timestamp Estimate | Difference (Fixed Bias) |
|---:|---:|---:|---:|---:|
| $60\ \mathrm{ms}$ | 16 | $165.60\ \mathrm{ms}$ | $73.58\ \mathrm{ms}$ | $92.02\ \mathrm{ms}$ |
| $100\ \mathrm{ms}$ | 16 | $205.60\ \mathrm{ms}$ | $113.58\ \mathrm{ms}$ | $92.02\ \mathrm{ms}$ |
| **Differential ($100 - 60$)** | — | **$+40.00\ \mathrm{ms}$** | **$+40.00\ \mathrm{ms}$** | **$0.00\ \mathrm{ms}$** |

The bottom row explains the experimental design: both settings share an almost identical $92\ \mathrm{ms}$ fixed offset between acoustic spacing and driver timestamps. Stepping the software buffer by $+40\ \mathrm{ms}$ shifts both columns by $+40.00\ \mathrm{ms}$, cancelling the $92\ \mathrm{ms}$ bias to confirm incremental accounting while showing that absolute delay still requires physical loopback calibration ($15{,}314$ callbacks with zero overflow or underflow flags; Exercise [E10-17](#e10-17)).

**Field failure: hidden Android HAL preprocessing destroying beam directivity.** Dual-mic arrays tuned in an anechoic chamber often lose their rear null immediately on Android phones when the app selects `VOICE_COMMUNICATION`. The vendor HAL inserts hidden single-mic noise suppression, AEC, or asymmetric gain. As Exercise [E10-27](#e10-27) calculates, a $20\%$ single-channel gain mismatch degrades a $1\ \mathrm{kHz}$ cardioid rear null from $-\infty\ \mathrm{dB}$ to $-6.82\ \mathrm{dB}$; relative phase survives only when identical linear filters act on every channel ([Android recording presets](https://developer.android.com/reference/android/media/MediaRecorder.AudioSource#VOICE_COMMUNICATION) and [AOSP capture configuration](https://source.android.com/docs/core/audio/implement-pre-processing)).

Although the Android Compatibility Definition Document (CDD) requires `VOICE_RECOGNITION` to disable AGC and noise suppression by default (making it a fallback on older devices), vendors may still keep mono-ASR equalization or pre-emphasis active. When capturing raw arrays via C++ Oboe or native AAudio on Android, lock down a clean path in three steps:

1. Query `AudioManager.PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED` to confirm true unprocessed firmware support;
2. Explicitly request `oboe::InputPreset::Unprocessed` together with `PerformanceMode::LowLatency` and `SharingMode::Exclusive` (re-benchmarking block periods if downgraded to `Shared`);
3. Run a startup quiet-floor and sine-sweep check verifying spectral flatness, inter-channel match, and absence of hidden high-SPL compression before feeding raw Pulse-Code Modulation (PCM) into your front end.

Combining data dependencies and real-time contracts yields the full-system integration checklist:

| Module | Enable Condition | Primary Inputs | Primary Outputs | Top Priority Checks |
|---|---|---|---|---|
| Capture & Sync | Multichannel timing preservation required | Microphones, clocks | Aligned multichannel PCM samples | Channel map, clipping, frame drops, relative delay |
| Linear AEC | On-device playback couples into mics | Mics; post-mix/EQ/volume pre-DAC/amp reference; far-end/double-talk flags | Multichannel linear AEC residuals (feeding downstream MIMO-WPE and beamforming), plus residual-echo PSD / coherence side-channel and adaptation state | Reference covers mix/EQ/volume; bulk delay, clipping, double-talk stability; keep nonlinear RES/NLP strictly downstream of beamforming (see [Chapter 6, §6.5](06_aec.md#sec-6-5) and [Chapter 7, §7.6](07_wpe-dereverberation.md#sec-7-6)) |
| WPE | Late reverberation degrades downstream task | Multichannel or mono STFT | Dereverberated STFT | Prediction delay, tap order, target speech distortion |
| Localization / Tracking | Beamformer or app requires DOA / tracks | Multichannel features, activity flags, capture time | Frame ID, capture/state/publish timestamps, state & cov, activity/existence prob., `track_id` & validity | Coordinate conventions, stale extrapolation, miss/FA, ID lifecycle (see §9.4) |
| GSS Mask Estimation | Speaker activity known for multi-speaker spatial extraction | Diarization segments; post-WPE multichannel STFT | Per-target soft TF masks, effective frame count | Diarization misalignment, mask leakage, target-silent frames |
| Target / Interference SCM | Soft masks available on matching TF grid | Unnormalized post-WPE multichannel STFT; target/non-target masks | Per-bin target & interference SCMs, $N_{\mathrm{eff}}$, condition number | Matching time/freq/channel indexing; masks are *not* SCMs |
| Analytic Beamforming | Convert spatial statistics into target stream | Same-stage multichannel STFT; SCMs or steering vectors | Per-target enhanced stream, beam weights & apply timestamp | Steering mismatch, ill-conditioned SCMs, target cancellation |
| Neural Sep / CSS / TSE | Overlapped multi-stream or enrolled target extraction | Multichannel features; optional voiceprint, visual, or DOA conditioning | Fixed/dynamic output streams or single target track | Lookahead context, first-chunk latency, cross-chunk stitching, identity leakage, domain shift |
| RES/NLP & NS/AGC | Residual echo, residual noise, or dynamic range impacts backend | Post-beamforming/separation mono enhanced stream, plus residual-echo PSD / coherence side-channel forwarded from linear AEC | Post-nonlinear residual echo suppression (RES/NLP), denoised, level-regulated audio | Speech distortion, double-talk clipping, gain pumping, inter-sample clipping; placed strictly after spatial filtering to preserve inter-mic linear phase |
| KWS / ASR | Wake-word detection or speech-to-text required | Audio waveform or features | Wake events or transcripts | Tap point, pre-roll buffer, FA/h vs. FRR, WER |

Two interface contracts deserve extra care when reading the table above. First, keep GSS's three progressive objects strictly separate: diarization intervals constrain **soft TF masks**, soft masks weight unnormalized multichannel outer products into **target/interference SCMs**, and analytic beamformers solve **spatial filter weights** from those SCMs. Even when neural nets predict masks or SCMs directly, interface specs should state explicitly which object crosses the boundary.

Second, maintain the **architectural split between linear AEC and nonlinear RES/NLP**: front-end linear AEC performs strictly linear per-channel subtraction before `MIMO-WPE → Beamforming` and forwards residual-echo PSD and coherence over a side-channel, while nonlinear RES/NLP runs *after* beamforming alongside NS/AGC (see [Chapter 6, §6.5](06_aec.md#sec-6-5) and [Chapter 7, §7.6](07_wpe-dereverberation.md#sec-7-6)) so per-channel nonlinear gains never corrupt inter-mic phase coherence.

<a name="sec-10-2"></a>

### 10.2 Acoustic Pickup, Synchronization, and Gain Staging

Hardware pickup sets the physical ceiling for every downstream array algorithm. Selecting Micro-Electro-Mechanical Systems (MEMS) microphones requires checking five electro-acoustic specs together: Equivalent Input Noise (EIN, or SNR at $94\ \mathrm{dB\ SPL}$), Acoustic Overload Point (AOP), sensitivity tolerance, frequency-response flatness (low-frequency roll-off and high-frequency port resonance), and lot-to-lot magnitude/phase matching.

Bare-component datasheet figures never replace full-enclosure acoustic tests. Port length and diameter, protective mesh damping, gasket leaks, and power-rail ripple all alter inter-element magnitude and phase once assembled.

Acoustic Overload Point (AOP) is the incident sound pressure level where microphone Total Harmonic Distortion (THD) hits a specified percentage at a rated frequency and supply voltage. Align THD limits and frequencies when comparing parts: [TDK's MMICT4078-00-908 specification](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=MMICT4078-00-908) lists $135\ \mathrm{dB\ SPL}$ at $10\%\ \mathrm{THD}$ and $130\ \mathrm{dB\ SPL}$ at $1\%\ \mathrm{THD}$ ($1\ \mathrm{kHz}$), while [Analog Devices AN-1328](https://www.analog.com/en/resources/app-notes/an-1328.html) specifies $131\ \mathrm{dB\ SPL}$ at $10\%\ \mathrm{THD}$ for the ADMP411.

Once close clapping or loud playback pushes the diaphragm or preamplifier outside its linear region, harmonic distortion enters before digitization. Using 24-bit integer or 32-bit floating-point audio formats preserves internal DSP headroom, but cannot raise physical mic AOP or undo analog clipping.

**Worked MEMS → PGA → ADC cascaded gain-tree example.** Place microphone EIN, analog PGA gain, ADC Effective Number of Bits (ENOB), and near-field AOP on one shared SPL ruler. Following [Chapter 0, §0.1.2](00_math-foundations.md#sec-0-1-2) Eq. (0-4), full-scale sine SINAD (including noise and distortion) is:

$$\mathrm{SINAD}\approx 6.02\,\mathrm{ENOB}+1.76\ \mathrm{dB}.$$

Assume matched unweighted bandwidth across stages so decibels add directly. Take an analog MEMS mic with sensitivity $-38\ \mathrm{dBV/Pa}$ ($12.59\ \mathrm{mV}_{\mathrm{rms}}$ at $94\ \mathrm{dB\ SPL}$), $\mathrm{EIN}=28\ \mathrm{dB\ SPL}$ ($-104\ \mathrm{dBV}$, $6.31\ \mu\mathrm{V}_{\mathrm{rms}}$), and $\mathrm{AOP}=126\ \mathrm{dB\ SPL}$ ($-6\ \mathrm{dBV}$, $0.501\ \mathrm{V}_{\mathrm{rms}}$). Pair it with a $1.0\ \mathrm{V}_{\mathrm{rms}}$ ($0\ \mathrm{dBV}$) full-scale ADC at $\mathrm{ENOB}=14.5$ ($\mathrm{SINAD}\approx 89.05\ \mathrm{dB}$, floor $-89.05\ \mathrm{dBFS}$). Four arithmetic steps trace the $+6\ \mathrm{dB}$ PGA case explicitly:

1. **ADC full-scale SPL**: referring $0\ \mathrm{dBV}$ full scale back to the mic gives $-G_{\mathrm{PGA}}\ \mathrm{dBV}$, which sits $38-G_{\mathrm{PGA}}\ \mathrm{dB}$ above $94\ \mathrm{dB\ SPL}$ ($-38\ \mathrm{dBV}$), yielding $\mathrm{SPL}_{\mathrm{FS}}=132-G_{\mathrm{PGA}}\ \mathrm{dB\ SPL}$—$126.0\ \mathrm{dB\ SPL}$ at $+6\ \mathrm{dB}$ and $114.0\ \mathrm{dB\ SPL}$ at $+18\ \mathrm{dB}$;
2. **Mic noise floor at the ADC**: $-104\ \mathrm{dBV}+G_{\mathrm{PGA}}$ lands at $-98.0\ \mathrm{dBFS}$ ($+6\ \mathrm{dB}$) or $-86.0\ \mathrm{dBFS}$ ($+18\ \mathrm{dB}$);
3. **Power sum of uncorrelated noise floors**: at $+6\ \mathrm{dB}$, total digital noise is $10\log_{10}\!\bigl(10^{-98/10}+10^{-89.05/10}\bigr)=10\log_{10}\!\bigl(1.585\times 10^{-10}+1.245\times 10^{-9}\bigr)\approx -88.53\ \mathrm{dBFS}$;
4. **System EIN in SPL**: $\mathrm{EIN}_{\mathrm{sys}}=126.0+(-88.53)\approx 37.5\ \mathrm{dB\ SPL}$ (similarly, $+18\ \mathrm{dB}$ gives $10\log_{10}(10^{-86/10}+10^{-89.05/10})\approx -84.25\ \mathrm{dBFS}$ and $114.0-84.25\approx 29.7\ \mathrm{dB\ SPL}$):

| PGA Gain | ADC Full-Scale SPL | Mic EIN at ADC | Combined System EIN | Engineering Trade-Off |
|---:|---:|---:|---:|---|
| **$+6\ \mathrm{dB}$** | $126.0\ \mathrm{dB\ SPL}$ | $-98.0\ \mathrm{dBFS}$ | **$37.5\ \mathrm{dB\ SPL}$** ($+9.5\ \mathrm{dB}$ worse) | Preserves $126\ \mathrm{dB\ SPL}$ headroom, but the $-89.05\ \mathrm{dBFS}$ ADC floor buries the microphone |
| **$+18\ \mathrm{dB}$** | $114.0\ \mathrm{dB\ SPL}$ | $-86.0\ \mathrm{dBFS}$ | **$29.7\ \mathrm{dB\ SPL}$** ($+1.7\ \mathrm{dB}$ worse) | Mic noise dominates the ADC, but loud shouts or playback above $114\ \mathrm{dB\ SPL}$ clip the ADC |

No single PGA setting covers the $98\ \mathrm{dB}$ span from $28$ to $126\ \mathrm{dB\ SPL}$ on a $14.5$-bit ADC; covering both ends requires an ADC with $\ge 104\ \mathrm{dB}$ dynamic range ($\mathrm{ENOB}\gtrsim 17$) or a dual-gain front end. When consulting datasheets, match A-weighting and bandwidth before subtracting EIN from ADC noise; a nominal 24-bit interface does not guarantee a low noise floor.

**Helmholtz cavity resonance, ePTFE membranes, and enclosure precursors (book's primary reference).** Once mounted inside a housing, the acoustic port and front cavity form a miniature Helmholtz resonator (referenced centrally by [Chapter 3, §3.4.2](03_array-geometry.md#sec-3-4-2) and [Chapter 11, §11.4](11_selection-guide.md#sec-11-4)). Physically it behaves just like blowing across the neck of an empty soda bottle: the air plug oscillating inside the port acts as the moving mass (longer, narrower ducts increase acoustic mass) while the enclosed cavity behind it acts as an air spring (larger volumes make a softer spring), so narrow ducts and large dead cavities pull resonance downward. With sound speed $c$, port area $S=\pi d^2/4$, effective channel length $L_{\mathrm{eff}}$, and front dead-cavity volume $V$, its first resonance frequency is

$$
f_H=\frac{c}{2\pi}\sqrt{\frac{S}{V L_{\mathrm{eff}}}}.
\tag{10-3}
$$

Applying Eq. (10-3) requires careful millimeter-to-SI conversion ($10^{-6}$ for area, $10^{-9}$ for volume). With $c=343\ \mathrm{m/s}$ ($c/(2\pi)\approx 54.59\ \mathrm{m/s}$):

- **Short straight port with compact front cavity**: $d=1.0\ \mathrm{mm}=10^{-3}\ \mathrm{m}$ ($S\approx 7.854\times 10^{-7}\ \mathrm{m}^2$), $L_{\mathrm{eff}}=1.8\times 10^{-3}\ \mathrm{m}$, and $V=1.5\ \mathrm{mm}^3=1.5\times 10^{-9}\ \mathrm{m}^3$ give $VL_{\mathrm{eff}}=2.7\times 10^{-12}\ \mathrm{m}^4$, $\sqrt{S/(VL_{\mathrm{eff}})}\approx 539.3\ \mathrm{m}^{-1}$, and $f_H\approx \mathbf{29.4\ \mathrm{kHz}}$. Typical consumer **short straight ports resonate around $8\text{--}15\ \mathrm{kHz}$** (or above $20\ \mathrm{kHz}$ when compact), safely above primary speech.
- **Long narrow duct or elastomer boot**: $d=0.8\ \mathrm{mm}$ ($S\approx 5.027\times 10^{-7}\ \mathrm{m}^2$), $L_{\mathrm{eff}}=5.0\times 10^{-3}\ \mathrm{m}$, and $V=10\ \mathrm{mm}^3=1.0\times 10^{-8}\ \mathrm{m}^3$ give $VL_{\mathrm{eff}}=5.0\times 10^{-11}\ \mathrm{m}^4$, $\sqrt{S/(VL_{\mathrm{eff}})}\approx 100.3\ \mathrm{m}^{-1}$, and $f_H\approx \mathbf{5.47\ \mathrm{kHz}}$. **Elongated narrow ducts or rubber boots pull resonance down into $3\text{--}8\ \mathrm{kHz}$**, adding in-band gain peaks and steep phase shifts that require post-assembly sweeps.

Outdoor and wearable devices often bond expanded polytetrafluoroethylene (ePTFE) waterproof breathable membranes over pickup ports. In a sub-wavelength lumped model, the membrane and micro-cavity form a series acoustic impedance $Z_a(\omega)=R_a+\mathrm{j}\omega M_a+1/(\mathrm{j}\omega C_a)$, where specific acoustic resistance spans tens to hundreds of $\mathrm{MKS\ Rayl}$ ($\mathrm{Pa\cdot s/m}$). High $R_a$ or thick adhesive rings roll off high frequencies, while lot-to-lot tension scatter introduces several to over ten degrees of inter-channel phase mismatch above $3\text{--}4\ \mathrm{kHz}$, weakening superdirective and deep-null beamformers.

**Field failure: solid-borne enclosure precursors outrunning air echo.** On high-power smart speakers, even when airborne bulk delay is aligned accurately, loud playback can inject early spikes *ahead* of the main AEC impulse peak. Solid elastic waves travel through plastics, aluminum frames, or PCBs at $c_{\mathrm{solid}}\approx 2000\text{--}5000\ \mathrm{m/s}$ ($6\text{--}15\times$ faster than air), creating early precursors and enclosure rattles.

Moreover, MEMS diaphragms exhibit mechanical acceleration sensitivity around $-100$ to $-125\ \mathrm{dBV/g}$ ($\approx 65\text{--}90\ \mathrm{dB\ SPL/g}$), coupling vibration into electrical echo even with sealed ports. Isolate arrays mechanically using flexible printed circuits (FPCs), silicone boots, and airtight sealing from the speaker rear chamber.

**Selecting a multi-microphone digital audio bus.** Between digital microphones and host processors, hardware designs mainly trade off Pulse-Density Modulation (PDM), Inter-IC Sound (I²S), Time-Division Multiplexing (TDM), MIPI SoundWire, Automotive Audio Bus (A²B), and USB Audio Class 2.0 (UAC2):

| Bus Standard | Wires & Pins | Typical Channel Capacity | Typical Distance | Clock / Frame Rate & Key Limitations |
|---|---|---|---|---|
| **PDM** | $2$ wires/pair (`CLK` + `DATA`, 2 mics multiplexed per data line) | $2$ mics per data line (rising/falling-edge latching) | On-board short run ($<15\ \mathrm{cm}$) | $1.024\text{--}3.072\ \mathrm{MHz}$ bit clock; requires host CIC decimation and introduces half-cycle edge skew |
| **I²S** | $3\text{--}4$ wires (`BCLK`, `LRCLK`, `DATA`, optional `MCLK`) | $2$ PCM channels per data line | On-board short run ($<20\ \mathrm{cm}$) | Word clock equals $f_s$ directly (no decimation); scaling to $8$ mics demands multiple parallel I²S ports and high pin count |
| **TDM** | $3\text{--}4$ wires (`BCLK`, `FSYNC`, `DATA`, optional `MCLK`) | $4/8/16$ PCM channels per line (e.g., TDM8) | On-board / short flex ($<30\ \mathrm{cm}$) | $48\ \mathrm{kHz}$ TDM8 ($32\ \mathrm{bit}$ slots) hits $12.288\ \mathrm{MHz}$ bit clock; demands crosstalk and reflection control |
| **MIPI SoundWire** | Two-wire multi-drop audio/control bus | Multiple peripherals sharing audio and register control | Board/flex interconnect subject to electrical design | Distinguish the physical SoundWire specification (v1.3) from **DisCo for SoundWire v2.0**, which describes device configuration; DisCo v2.0 is not a higher-throughput physical-bus revision |
| **A²B** | Two-wire unshielded twisted-pair daisy chain | AD242x example: up to $32$ channels per direction within the shared slot budget | AD2428W: up to $15\ \mathrm{m}$ between nodes and $40\ \mathrm{m}$ per chain | AD2428W bus transport takes under $50\ \mu\mathrm{s}$ in one clock domain. Budget converters and buffers separately. Check the [part specifications](https://www.analog.com/en/resources/analog-dialogue/articles/how-a2b-technology-and-digital-microphones-enable-superior-performance-in-automotive-applications.html) for reach and bus power. |
| **USB UAC2** | USB isochronous audio | Multichannel PCM; supported formats depend on the device | External USB link | Asynchronous IN capture conveys the device-clocked sample stream; asynchronous OUT playback uses explicit feedback or an eligible same-clock IN stream for implicit feedback. Do not require a separate feedback endpoint for every capture stream |

**PDM decimation and Hogenauer two's-complement wrap-around.** Digital PDM microphones emit a high-rate 1-bit pulse stream that host chips typically decimate first using a multiplier-free Cascaded Integrator-Comb (CIC) filter. A natural puzzle arises immediately: integrators have poles right on the unit circle at $z=1$ and overflow continuously, so why can hardware let integrators wrap around freely and still recover the exact sum at the final comb stage?

A minimal **4-step, 8-bit signed two's-complement toy example** makes the mechanism concrete. Consider a 1st-order moving sum ($N=1,\ R=4,\ M=1$) in signed 8-bit arithmetic (range $[-128,+127]$, modulus $2^8=256$). Suppose the integrator starts near the top at $w[0]=+100$ and receives four constant inputs $+20,+20,+20,+20$ (true 4-sample sum $+80 \in [-128,+127]$):

1. Step 1: $w[1]=100+20=+120$ (no wrap);
2. Step 2: $w[2]=120+20=140\equiv \mathbf{-116}\pmod{256}$ (signed 8-bit overflow wrap-around: $140-256=-116$);
3. Step 3: $w[3]=-116+20=-96$;
4. Step 4: $w[4]=-96+20=-76$.

Now decimate by $R=4$ and apply the comb difference $y=(w[4]-w[0])\bmod 256$:

$$
w[4]-w[0]=(-76)-(+100)=-176\equiv -176+256=\mathbf{+80}\pmod{256}.
$$

The integrator wraps on Step 2 and the final modular subtraction still restores $+80$. [Hogenauer (1981, *IEEE TASSP* 29(2):155–162)](https://doi.org/10.1109/TASSP.1981.1163535) explains when wrap-around is valid. With the same non-saturating $B$-bit arithmetic in all stages, reducing after each addition and subtraction gives the same residue as reducing at the end. The $N$ comb differences cancel the $N$ integrations modulo $2^B$:

$$
\left(\frac{1-z^{-RM}}{1-z^{-1}}\right)^N = \left(\sum_{k=0}^{RM-1} z^{-k}\right)^N \pmod{2^B}.
$$

Whenever the true output magnitude fits inside $B$-bit representation, the unique residue modulo $2^B$ equals the exact mathematical output. Evaluating a single section on the unit circle $z=e^{\mathrm{j}\omega}$ ($\omega=2\pi f/f_{\mathrm{PDM}}$), factoring half-angles $e^{-\mathrm{j}\omega RM/2}$ and $e^{-\mathrm{j}\omega/2}$, and applying $e^{\mathrm{j}\theta}-e^{-\mathrm{j}\theta}=2\mathrm{j}\sin\theta$ gives

$$
\begin{aligned}
H_1(e^{\mathrm{j}\omega})&=\frac{1-e^{-\mathrm{j}\omega RM}}{1-e^{-\mathrm{j}\omega}}=\frac{e^{-\mathrm{j}\omega RM/2}\bigl(e^{\mathrm{j}\omega RM/2}-e^{-\mathrm{j}\omega RM/2}\bigr)}{e^{-\mathrm{j}\omega/2}\bigl(e^{\mathrm{j}\omega/2}-e^{-\mathrm{j}\omega/2}\bigr)}=e^{-\mathrm{j}\omega(RM-1)/2}\frac{\sin(\omega RM/2)}{\sin(\omega/2)},\\
\left|\widetilde H_{\mathrm{CIC}}(f)\right|&=\left|\frac{H_1(e^{\mathrm{j}2\pi f/f_{\mathrm{PDM}}})}{RM}\right|^N=\left|\frac{\sin(\pi fRM/f_{\mathrm{PDM}})}{RM\sin(\pi f/f_{\mathrm{PDM}})}\right|^N,
\end{aligned}
$$

and the linear-phase slope of $e^{-\mathrm{j}\omega N(RM-1)/2}$ directly yields $N$-stage group delay $\tau_g=N(RM-1)/(2f_{\mathrm{PDM}})$. Summarizing: for bit clock $f_{\mathrm{PDM}}$, decimation $R$, comb delay $M$ (typically $M=1$), and cascade order $N$, the transfer function, Hogenauer register width $B_{\max}$, normalized magnitude $|\widetilde H_{\mathrm{CIC}}(f)|$, and linear-phase group delay $\tau_g$ are

$$
\begin{aligned}
H_{\mathrm{CIC}}(z)
&=\left(\frac{1-z^{-RM}}{1-z^{-1}}\right)^N,\\
B_{\max}
&=B_{\mathrm{in}}+\left\lceil N\log_2(RM)\right\rceil,\\
\left|\widetilde H_{\mathrm{CIC}}(f)\right|
&=\left|\frac{\sin(\pi fRM/f_{\mathrm{PDM}})}
  {RM\sin(\pi f/f_{\mathrm{PDM}})}\right|^N,\\
\tau_g
&=\frac{N(RM-1)}{2f_{\mathrm{PDM}}}.
\end{aligned}
\tag{10-4}
$$

**Failure boundary**: $B\ge B_{\max}$ guarantees that every full-range input has a representable output. With fewer bits, an individual result still recovers exactly if it fits. In the four-sample example, an 8-bit register restores the sum of four $+20$ inputs as $+80$. The sum of four $+40$ inputs, $+160$, wraps to $-96$. Check three practical details from Eq. (10-4):

1. **Unsigned vs. signed two's-complement input width**: Inside a PDM mic, an internal ASIC (application-specific integrated circuit) runs a high-order $\Sigma\Delta$ modulator at $f_{\mathrm{PDM}}=Rf_s$ (e.g., $3.072\ \mathrm{MHz}$ for $48\ \mathrm{kHz}, R=64$; $1.024\ \mathrm{MHz}$ for $16\ \mathrm{kHz}, R=64$), pushing quantization noise upward. With maximum DC gain $G_{\max}=(RM)^N$, register growth is $\lceil N\log_2(RM)\rceil$ bits, splitting by input coding:
    - **Unipolar unsigned $\{0,1\}$ ($B_{\mathrm{in}}=1\ \mathrm{bit}$)**: For $\mathrm{Sinc}^4$ ($N=4, M=1$), first-stage $R_1=16$ ($G_{\max}=2^{16}$) needs $1+16=\mathbf{17\ \mathrm{bit}}$ unsigned registers and single-stage $R_2=64$ ($G_{\max}=2^{24}$) needs $1+24=\mathbf{25\ \mathrm{bit}}$ unsigned registers. Hardware RTL (register-transfer-level logic) often accumulates modulo-unsigned and subtracts constant DC offset $(RM)^N/2$ afterward to save $1\ \mathrm{bit}$.
    - **Bipolar signed two's complement $\{-1,+1\}$ ($B_{\mathrm{in}}=2\ \mathrm{bit}$)**: A 1-bit signed word can represent only $\{0,-1\}$ and cannot encode $+1$, so representing both $+1$ (`01`) and $-1$ (`11`) requires $B_{\mathrm{in}}=2\ \mathrm{bit}$. Because a $k$-bit signed ceiling is only $2^{k-1}-1$ ($2^{16}-1=65{,}535<65{,}536$), full-scale $+1$ overflows $17/25$-bit signed registers; overflow-free widths are $2+16=\mathbf{18\ \mathrm{bit}}$ ($6\ \mathrm{bit}$ headroom in a 24-bit signed register) and $2+24=\mathbf{26\ \mathrm{bit}}$ ($2\ \mathrm{bit}$ past 24-bit; see Exercise [E10-27](#e10-27)).

2. **Shaped-noise aliasing and passband droop**. Far below $f_{\mathrm{PDM}}$, the ideally shaped noise PSD of an $L_{\Sigma\Delta}$-order modulator rises by about $6L_{\Sigma\Delta}\ \mathrm{dB}$ per octave ($24\ \mathrm{dB}$ for fourth order). For a single-stage CIC, start by evaluating $N\ge L_{\Sigma\Delta}+1$. Another option is to decimate to $2f_s$ or $4f_s$ with $\mathrm{Sinc}^4$, then use half-band FIR stages. Check noise power folded into the target band at each stage and the passband droop of the full chain before choosing the orders and rate changes.

    Take $f_s=16\ \mathrm{kHz}$, $R=64$, and $M=1$ ($f_{\mathrm{PDM}}=1.024\ \mathrm{MHz}$, Nyquist $8\ \mathrm{kHz}$). A $9\ \mathrm{kHz}$ out-of-band component exceeds Nyquist by $1\ \mathrm{kHz}$ and aliases back to $16-9=7\ \mathrm{kHz}$. Plugging $f=9\ \mathrm{kHz}$ into Eq. (10-4) gives single-section gain $0.5551$; even at $N=5$, it folds into $7\ \mathrm{kHz}$ at $0.5551^5\approx 0.0527$ ($-25.56\ \mathrm{dB}$). At $7\ \mathrm{kHz}$, single-section gain is $0.7136$, so $\mathrm{Sinc}^4$ droops by **$-11.72\ \mathrm{dB}$**. Multistage decimation reduces droop: at $3.072\ \mathrm{MHz}$ and $R_1=16$, $\mathrm{Sinc}^4$ droops only $-0.0757\ \mathrm{dB}$ at $7\ \mathrm{kHz}$ ($\tau_g=9.766\ \mu\mathrm{s}$).

3. **Half-clock-cycle edge skew on stereo PDM lines**: Multiplexing Left and Right mics onto one `PDM_DATA` wire latches them on rising vs. falling edges. When residual acoustic skew equals half a bit-clock period, $\Delta t_{\mathrm{PDM}}=1/(2f_{\mathrm{PDM}})$, we get $\Delta t_{\mathrm{PDM}}\approx 0.4883\ \mu\mathrm{s}$ at $1.024\ \mathrm{MHz}$ ($0.1675\ \mathrm{mm}$ path offset, $1.406^\circ$ phase skew at $8\ \mathrm{kHz}$).

    Even at $3.072\ \mathrm{MHz}$ ($\Delta t_{\mathrm{PDM}}\approx 162.76\ \mathrm{ns}$), uncompensated half-cycle skew on a $12\ \mathrm{mm}$ endfire cardioid pair shifts its $180^\circ$ rear null by over $5.5^\circ$ (Exercise [E10-27](#e10-27)); compensate this fixed group-delay offset in calibration if hardware de-skewing is disabled.

<a name="sec-10-2-1"></a>

#### 10.2.1 SRO: Separating Initial Offset from Sampling-Rate Offset

When loudspeaker playback and microphone capture run off separate crystal oscillators—such as a USB mic paired with a Bluetooth speaker or wireless multi-device nodes—the clocks suffer both a fixed startup offset and a continuously growing Sampling Rate Offset (SRO). For nominal reference rate $f_s$ and actual device rate $f_d=f_s(1+\varepsilon)$ ($\varepsilon>-1$), aligning $n=0$ gives reference timestamp $T=n/f_s$ and device capture instant $n/f_d$. Under our "reference time minus device time" convention, cumulative drift at sample $n$ is

$$
\begin{aligned}
\Delta t(T)&=\frac{n}{f_s}-\frac{n}{f_d}\\
&=\frac{\varepsilon}{1+\varepsilon}T\\
&\approx\varepsilon T\quad(|\varepsilon|\ll1).
\end{aligned}
\tag{10-5}
$$

Crystal tolerances are quoted in parts per million ($\mathrm{ppm}$, $1\ \mathrm{ppm}=10^{-6}$). A typical $\varepsilon=100\ \mathrm{ppm}$ slips by $\approx 100\ \mu\mathrm{s/s}$, reaching $\approx 60\ \mathrm{ms}$ over $10\ \mathrm{min}$ ($600\ \mathrm{s}$). A faster device ($\varepsilon>0$) captures sample $n$ earlier, giving positive $\Delta t(T)$.

**Field failure: USB mic plus HDMI speaker blowing up after 10 minutes.** Pairing a USB array microphone with an independent HDMI display or Bluetooth speaker often sounds crisp for the first minute, then suddenly erupts into echo bursts or rhythmic dulling ten minutes later. Two independent crystals differing by $100\ \mathrm{ppm}$ slip by $60\ \mathrm{ms}$ over $10\ \mathrm{min}$—even though single-frame acoustic TDOA never changed—pushing the echo peak past the AEC filter window and scrambling inter-channel phase:

- **Impulse creep and cancellation ceiling in linear AEC**: At $16\ \mathrm{kHz}$ and $100\ \mathrm{ppm}$, playback and capture drift by about $1.6$ samples per second. In a $4\ \mathrm{kHz}$ tone test with equal echo and estimate amplitudes, $0.1$ sample of timing error ($6.25\ \mu\mathrm{s}$) gives $\Delta\phi=9^\circ$ ($0.05\pi\ \mathrm{rad}$) phase error. Factoring the half-angle yields residual amplitude ratio $|1-e^{-\mathrm{j}\Delta\phi}|=2|\sin(\Delta\phi/2)|=2\sin(4.5^\circ)\approx 0.1569$, or $20\log_{10}(0.1569)\approx\mathbf{-16.09\ \mathrm{dB}}$ (about $16.1\ \mathrm{dB}$ maximum attenuation for this tone). Measure broadband ERLE from signal energy. The echo peak leaves the FIR window according to its initial margin. For example, $48$ taps of margin allow about $30\ \mathrm{s}$ at this drift rate.
- **High-frequency comb cancellation and SCM coherence decay**: Across unsynchronized mics, phase drift $\Delta\phi(f,T)=2\pi f\,\Delta t(T)$ grows in both $f$ and $T$. Equal-index averaging gives $\frac{1}{2}[\cos\varphi+\cos(\varphi-2\pi f\Delta t)]=\cos(\pi f\Delta t)\cos(\varphi-\pi f\Delta t)$, introducing envelope factor $|\cos(\pi f\Delta t)|$. At $T=1\ \mathrm{s}$ ($\Delta t\approx 99.99\ \mu\mathrm{s}$), $1\ \mathrm{kHz}$ loses just $0.44\ \mathrm{dB}$, whereas $4\ \mathrm{kHz}$ approaches $144^\circ$ total phase shift (half-angle $\approx 72^\circ$ inside the envelope, $\cos 72^\circ\approx 0.309$) and loses $10.20\ \mathrm{dB}$. Over an SCM averaging window $T_{\mathrm{avg}}$, constant phase rotation multiplies off-diagonal cross-spectra by ($\operatorname{sinc}(u)=\sin(\pi u)/(\pi u)$):

$$
\begin{aligned}
\frac{1}{T_{\mathrm{avg}}}\int_0^{T_{\mathrm{avg}}}
e^{-\mathrm{j}2\pi f\varepsilon t}\,\mathrm{d}t
&=e^{-\mathrm{j}\pi f\varepsilon T_{\mathrm{avg}}}
\operatorname{sinc}(f\varepsilon T_{\mathrm{avg}}).
\end{aligned}
$$

Picture $e^{-\mathrm{j}2\pi f\varepsilon t}$ as a clock hand spinning steadily at rate $f\varepsilon$ ($0.4\ \mathrm{rev/s}$ at $f=4\ \mathrm{kHz}$ and $\varepsilon=100\ \mathrm{ppm}$). Over a $T_{\mathrm{avg}}=1\ \mathrm{s}$ window, the hand sweeps $0.4$ turns ($144^\circ$), shrinking coherence magnitude to $|\operatorname{sinc}(0.4)|\approx 0.757$; extending to $T_{\mathrm{avg}}=1/(f\varepsilon)=2.5\ \mathrm{s}$ lets the hand complete one full $360^\circ$ revolution so vectors cancel around the circle and off-diagonal cross-correlation nulls completely—explaining why MVDR/GEV often fails sooner than delay-and-sum under SRO.

Hardware design therefore follows one simple rule: **share a physical clock whenever possible**. Drive all ADCs and loopback DACs inside an enclosure from one master clock (`MCLK`/`BCLK`) and enable hardware clock locking on networked audio links; use software "online SRO estimation → fractional-delay SRC → thermal tracking" only across genuinely clock-independent devices.

![Figure 107: Multi-microphone hardware clock-synchronization topologies and fixed-point Q-format dynamic range](../figures_en/fig107_clock_sync_fixedpoint.png)

[Open Figure 107 at full size (clock synchronization and fixed-point precision)](../figures_en/fig107_clock_sync_fixedpoint.png)

Figure 107 places two foundational hardware ceilings side by side: Panel (a) contrasts shared master-clock synchronous capture (zero SRO, $\varepsilon=0$) against independent oscillators requiring asynchronous resampling.

Panel (b) introduces **`Q1.15`**, the workhorse 16-bit signed fixed-point audio format: it uses 1 sign bit and 15 fractional bits to represent numbers in $[-1,\,1-2^{-15}]$ with least-significant step (LSB) $2^{-15}\approx 3.05\times 10^{-5}$. Likewise, 32-bit `Q1.31` uses 1 sign bit and 31 fractional bits.

The horizontal axis compares **full-scale / LSB dynamic range (dB)** across a typical $\approx 100\ \mathrm{dB}$ acoustic scene, `Q1.15` ($90.3\ \mathrm{dB}$, prone to overflow and squaring underflow), `Q1.31` ($186.6\ \mathrm{dB}$), and the `FP32` mantissa ($144.5\ \mathrm{dB}$, with exponent span $>1500\ \mathrm{dB}$). Keep this $90.3\ \mathrm{dB}$ full-scale/LSB ratio distinct from the 16-bit full-scale sine quantization SNR ($\mathrm{SQNR}\approx 98.1\ \mathrm{dB}$) in [Chapter 0, §0.1.2](00_math-foundations.md#sec-0-1-2) Eq. (0-4); full fixed-point scaling and block floating-point details follow in [§10.4.1](#sec-10-4-1).

#### Clock-Drift Waveforms and Time Axes

Figure 35 and the `clock_drift` audio group construct an $8\ \mathrm{s}$, nominal-$16\ \mathrm{kHz}$ two-device benchmark with $+100\ \mathrm{ppm}$ clock offset by evaluating the exact continuous waveform at each device's physical instants. At nominal $8\ \mathrm{s}$, the faster device samples at $8/(1+10^{-4})\ \mathrm{s}$, accumulating $0.79992\ \mathrm{ms}$ ($12.799$ reference samples; metadata in the [master manifest](../codes/chapters/ch00/audio/MANIFEST.json)).

![Figure 35: Sampling-rate offset time drift and unsynchronized two-channel averaging](../figures_en/fig35_clock_drift.png)

Reading Fig. 35 from top to bottom traces asynchronous cancellation:

- **Panel (a)** plots linear sample slip $\Delta t(T)\times 16\,\mathrm{kHz}$ rising to $\approx 12.8$ samples over $0\text{--}8\ \mathrm{s}$;
- **Panel (b)** compares analytic envelopes $|\cos(\pi f\Delta t)|$ at $500\ \mathrm{Hz}$ vs. $1500\ \mathrm{Hz}$: $1500\ \mathrm{Hz}$ reaches its first full anti-phase null at $t\approx 3.33\ \mathrm{s}$ while $500\ \mathrm{Hz}$ rolls off gently;
- **Panel (c)** plots $20\ \mathrm{ms}$ `PCM16` block power ratios relative to the shared-clock baseline (green dashed line $=1$), showing periodic power collapses. If field recordings exhibit rhythmic volume pulsing or periodic high-frequency dulling, inspect clock synchronization before attributing it to noise suppression.

Diagnosing real timelines requires separating **initial offset $b$**, **steady SRO slope $\widehat{s}$**, and **dropped-buffer step jumps**. On a delay-vs.-time scatter plot, startup offset sets intercept $b$, crystal drift sets slope $\widehat{s}$, and contiguous re-packing after `xrun` drops creates vertical step jumps. Extract windowed cross-correlation peaks, screen for step jumps against `xrun` logs, and fit linear regressions strictly within gap-free segments.

Helper [`estimate_sro_ppm`](../codes/chapters/ch10/core/engineering.py) fits $\widehat{d}(T)=b+\widehat{s}T$ against reference time $T$ ($\mathrm{s}$). Matching $\Delta t(T)=\frac{\varepsilon}{1+\varepsilon}T$ in Eq. (10-5) for $\widehat{s}<1$ yields exact and first-order SRO inversions:

$$
\begin{aligned}
\widehat\varepsilon&=\frac{\widehat s}{1-\widehat s},\\
\mathrm{ppm}_{\mathrm{exact}}&=10^6\widehat\varepsilon,\\
\mathrm{ppm}_{\mathrm{first}}&=10^6\widehat s.
\end{aligned}
\tag{10-6}
$$

At $\widehat{s}=10^{-4}$, first-order gives $100\ \mathrm{ppm}$ and exact inversion gives $100.010\ \mathrm{ppm}$ (drop-jump corruption is worked out in Exercise [E10-12](#e10-12)). Also avoid treating one device's sample count against an uncalibrated host timer as absolute offset: if true device rate is $f_d=f_0(1+\varepsilon)$ and host time reads $\widetilde{t}=(1+\eta)t$, single-sided observations identify only their ratio:

$$
\begin{aligned}
\widetilde t_n&=\frac{(1+\eta)n}{f_0(1+\varepsilon)},\\
r&=\frac{n/\widetilde t_n}{f_0}
 =\frac{1+\varepsilon}{1+\eta},\\
s&=1-\frac1r.
\end{aligned}
\tag{10-7}
$$

Reading frame increments $\Delta N_d, \Delta N_r$ from two devices over the same window cancels the common factor $1+\eta$ to reveal true relative SRO (Exercise [E10-24](#e10-24)).

Offline helper [`resample_sro_to_reference`](../codes/chapters/ch10/core/engineering.py) checks output length limits and applies linear interpolation to verify rate direction. Because linear interpolation rolls off high frequencies ([Appendix B E17-02, Fig. 36](17_appendix-guide.md#e17-02)) with weak stopband rejection, downsampling requires anti-aliasing polyphase or polynomial filtering (Exercise [E10-19](#e10-19)).

#### Special Topic: Rate Direction, Unconsumed Remainders, and Gap Propagation in Stateful SRC [★★ Advanced]

Streaming resamplers carry **sub-sample fractional phase and filter state** across chunk callbacks. Figure 158 illustrates the complete stateful Asynchronous Sample Rate Converter (ASRC): Panel (a) uses a proportional-integral (PI) loop to hold ring-buffer fill near $50\%$ so $+100\ \mathrm{ppm}$ drift never hits overflow glitches or underflow dropouts—viewing the ring buffer as a tank filling and draining concurrently, the **proportional (P)** term nudges the resampling ratio immediately to pull water level back toward $50\%$, while the **integral (I)** term accumulates past level error to lock in the steady $+100\ \mathrm{ppm}$ crystal offset with zero steady-state fill bias; Panel (b) evaluates a 4-point cubic Farrow polynomial across neighboring integer samples to track smoothly advancing fractional phases $\mu_k$ (corresponding to the fractional remainder $\eta_k\in[0,1)$ in Eqs. (10-8)–(10-9), distinct from the host-timer rate skew $\eta$ in Eq. (10-7)).

![Figure 158: Stateful ASRC with ring-buffer PI loop and 4-point Farrow fractional interpolation](../figures_en/fig158_asrc_ring_buffer_farrow.png)

For device sample $0$ at physical time $t_0$, device rate $f_d$, and reference rate $f_s$, output sample $k$ at $k/f_s$ maps to continuous index $u_k$, base index $q_k$, and fractional remainder $\eta_k\in[0,1)$:

$$
\begin{aligned}
u_k&=f_d\left(\frac{k}{f_s}-t_0\right),\\
q_k&=\lfloor u_k\rfloor,\quad \eta_k=u_k-q_k,\\
y[k]&=(1-\eta_k)x[q_k]\\
&\quad+\eta_k x[q_k+1].
\end{aligned}
\tag{10-8}
$$

Two-point linear interpolation in the last line clarifies cross-chunk and gap rules: when $0<\eta_k<1$, both $x[q_k]$ and $x[q_k+1]$ are needed; if $q_k+1$ lies in the next chunk, retain trailing samples rather than resetting fractional phase. If an input sample is lost, flag affected outputs invalid (`None`) rather than bridging across the gap. Resampling $x[n]=n/3$ from $3\ \mathrm{Hz}$ to $2\ \mathrm{Hz}$ maps $u_k=[0,1.5,3,4.5]$; losing $n=2$ yields `[0, None, 1, 1.5]` while preserving alignment on later samples.

Why do wideband arrays and AEC systems prefer **Farrow polynomial fractional-delay filters** ([Farrow 1988](https://doi.org/10.1109/ISCAS.1988.15483); review in [Laakso et al. 1996](https://doi.org/10.1109/79.482137)) over Eq. (10-8)? Sweeping $\eta_k\in[0,1)$ gives linear interpolation a triangular continuous kernel with $\operatorname{sinc}^2$ roll-off and spectral imaging (whereas a fixed half-sample 2-tap FIR $[1/2,1/2]$ has exact DTFT magnitude $\cos(\Omega_{\mathrm{d}}/2)$; see Fig. 36), while recomputing windowed-$\operatorname{sinc}$ taps per sample is too costly.

**Five-step unpacking of the Farrow structure.** The intuition is simple: factor the continuously drifting fractional phase $\eta_k$ *out* of the filter taps so every internal FIR branch uses **fixed constant coefficients** in ROM, while a tiny outer polynomial handles arbitrary $\eta_k\in[0,1)$.

Check the **$P=1$ linear fallback** first: with $M_{\mathrm{fd}}=2$ taps and base delay $D_0=1$, total causal delay is $D=1-\eta_k$. Reading $[x[q_k+1], x[q_k]]$ ($m=0,1$) with Lagrange weights $h_0(\eta_k)=\eta_k$ and $h_1(\eta_k)=1-\eta_k$ groups by powers of $\eta_k$ into constant branches $v_0[q_k]=x[q_k]$ and $v_1[q_k]=x[q_k+1]-x[q_k]$, recovering Eq. (10-8):

$$y[k]=v_0[q_k]+\eta_k v_1[q_k]=(1-\eta_k)x[q_k]+\eta_k x[q_k+1].$$

In general, let an $M_{\mathrm{fd}}=P+1$ causal FIR around nominal delay $D_0=\lfloor M_{\mathrm{fd}}/2\rfloor$ implement total delay $D=D_0-\eta_k\in(D_0-1,D_0]$, landing exactly at $(q_k+D_0)-(D_0-\eta_k)=q_k+\eta_k=u_k$.

Expanding the degree-$P$ Lagrange basis $h_m^{\mathrm{FD}}(D)=\prod_{j=0,\,j\ne m}^{P}\frac{D-j}{m-j}$ in powers of $\eta_k$, swapping sums over $m$ and $p$ inside $y[k]=\sum_{m=0}^{M_{\mathrm{fd}}-1}h_m(\eta_k)x[q_k+D_0-m]$, and factoring $\eta_k$ via Horner's rule yields the Farrow equations:

$$
\begin{aligned}
h_m(\eta_k)&=h_m^{\mathrm{FD}}(D_0-\eta_k)
  =\sum_{p=0}^{P}c_{p,m}\eta_k^p,\\
v_p[q_k]&=\sum_{m=0}^{M_{\mathrm{fd}}-1}c_{p,m}x[q_k+D_0-m],\\
y[k]&=\sum_{p=0}^{P}\eta_k^p\,v_p[q_k]\\
&=\bigl(\cdots\bigl((v_P[q_k]\eta_k+v_{P-1}[q_k])\eta_k+\cdots\bigr)\eta_k\\
&\quad +v_1[q_k]\bigr)\eta_k+v_0[q_k].
\end{aligned}
\tag{10-9}
$$

For the workhorse **$P=3$ cubic Lagrange Farrow filter** ($M_{\mathrm{fd}}=4,\ D_0=2$, operating on $[x[q_k+2],x[q_k+1],x[q_k],x[q_k-1]]^\top$), the geometry is simple: fit the unique smooth cubic passing through those four neighboring samples at coordinates $m=0,1,2,3$ and evaluate it at fractional position $D=2-\eta_k$; basis polynomial $m$ equals $1$ at $D=m$ and $0$ at the other three points. Expanding column $0$ ($m=0$) at $D=2-\eta_k$ illustrates how every column is formed:

$$
h_0(\eta_k)=\frac{(D-1)(D-2)(D-3)}{(0-1)(0-2)(0-3)}=\frac{(1-\eta_k)(-\eta_k)(-1-\eta_k)}{-6}=-\frac{1}{6}\eta_k+\frac{1}{6}\eta_k^3.
$$

Reading coefficients of $\eta_k^0,\eta_k^1,\eta_k^2,\eta_k^3$ gives column $0$ directly as $[0,-\frac{1}{6},0,\frac{1}{6}]^\top$ (columns $m=1,2,3$ follow identically). The complete $4\times 4$ constant coefficient matrix $\mathbf{C}=[c_{p,m}]$ (rows $p=0,\dots,3$, columns $m=0,\dots,3$) is precomputed once in ROM:

$$
\mathbf{C}=\begin{bmatrix}
0 & 0 & 1 & 0\\
-\frac{1}{6} & 1 & -\frac{1}{2} & -\frac{1}{3}\\
0 & \frac{1}{2} & -1 & \frac{1}{2}\\
\frac{1}{6} & -\frac{1}{2} & \frac{1}{2} & -\frac{1}{6}
\end{bmatrix}.
$$

Sanity-check the limits: at $\eta_k=0$, row $0$ selects exact $x[q_k]$; at $\eta_k=1$, the column sums give $[0,1,0,0]$ selecting exact $x[q_k+1]$; at $\eta_k=0.5$, the taps equal $[-\frac{1}{16},\frac{9}{16},\frac{9}{16},-\frac{1}{16}]$.

**Worked 4-point Farrow Horner check.** Take $[x[q_k+2],x[q_k+1],x[q_k],x[q_k-1]]^\top=[0.2,\ 0.8,\ 0.6,\ -0.2]^\top$ at midpoint $\eta_k=0.5$:

1. Constant branch outputs from $\mathbf C$: $v_0=0.6$, $v_1=-\frac{1}{6}(0.2)+0.8-\frac{1}{2}(0.6)-\frac{1}{3}(-0.2)=\frac{8}{15}\approx 0.5333$, $v_2=\frac{1}{2}(0.8)-0.6+\frac{1}{2}(-0.2)=-0.3$, and $v_3=\frac{1}{6}(0.2)-\frac{1}{2}(0.8)+\frac{1}{2}(0.6)-\frac{1}{6}(-0.2)=-\frac{1}{30}\approx -0.0333$;
2. Three nested Horner MACs: $((-0.0333\times 0.5 - 0.3)\times 0.5 + 0.5333)\times 0.5 + 0.6 = (-0.3167\times 0.5 + 0.5333)\times 0.5 + 0.6 = 0.375\times 0.5 + 0.6 = \mathbf{0.7875}$;
3. Direct half-sample kernel check: $(-0.2 + 9\times 0.8 + 9\times 0.6 + 0.2)/16 = 12.6/16 = \mathbf{0.7875}$ (exact match).

Online, Horner's rule needs just $P=3$ scalar MACs per output sample. **Failure boundary**: polynomial interpolation alone does not band-limit; downsampling ($f_s<f_d$) still requires an anti-aliasing low-pass filter below $\min(f_d,f_s)/2$ (Exercise [E10-19](#e10-19)).

When integrating open-source SRC libraries, check **ratio direction, unconsumed remainders, and EOF draining**:

- **`libsamplerate`**: defines ratio as **"output rate / input rate"** ([official API docs](https://libsndfile.github.io/libsamplerate/api_full.html)). A $+100\ \mathrm{ppm}$ fast device takes $1/1.0001\approx 0.99990001$, carrying unconsumed tail frames into the next chunk. In our [two-segment `libsamplerate` probe](../codes/chapters/ch00/research_en/03_industrial_deployment.md#executed-probe-two-stage-known-clock-drift-in-libsamplerate) ($+100\ \mathrm{ppm}$ then $+150\ \mathrm{ppm}$), online updates reduced $1\text{--}9\ \mathrm{s}$ drift from $16$ frames to $0$.
- **Closed-loop estimation and gap isolation**: Our companion [closed-loop SRO demo](../codes/chapters/ch10/sro_closed_loop_demo.py) chains timestamp regression and $257$-sample chunked resampling ($2000\ \mathrm{Hz}$ reference, $+150\ \mathrm{ppm}$ fast device, $2\ \mathrm{ms}$ startup offset, $1$-sample drop at index $12{,}000$). Regression recovers $-2\ \mathrm{ms}$ intercept and exact $150\ \mathrm{ppm}$ via Eq. (10-6), flags gap-straddling indices $12{,}002,12{,}003$ as `None`, and cuts pre-/post-gap MSE from $0.02869, 0.02131$ to $2.773\times 10^{-6}$ and $2.477\times 10^{-6}$.
- **Inverted ratio convention in `libsoxr`**: `libsoxr` defines ratio as **"input rate / output rate"**, so the same $+100\ \mathrm{ppm}$ input takes $1.0001$—inverting it doubles drift. In our `libsoxr 0.1.3` probe ($48\to 16\ \mathrm{kHz}$), online updates plus draining leave $0$ residual drift after subtracting the $2$-frame group delay, matching full-buffer output sample for sample (C API examples and probe logs in the [`libsoxr` notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md#executed-probe-fixed-ratio-variable-ratio-slewing-and-output-delay-in-libsoxr)).

#### Cross-Device Scaling to Distributed Nodes [★★ Advanced]

When pickup scales from one PCB array to wireless distributed nodes across conference tables, car seats, or ad-hoc mobile devices (full node-specific MWF, lossless compression, and broadcast budgets in [Chapter 13](13_distributed-enhancement.md)), engineering deployment must clear three additional barriers:

1. **Continuous cross-node timeline maintenance**: separate startup offset, crystal SROs, wireless packet-loss gaps, and jitter-buffer resizing—start/end cross-correlation cannot track hour-long thermal drift or mid-call reconnects.
2. **Dynamic ad-hoc geometry**: once a participant moves or rotates a pod, fixed steering vectors fail, motivating blind spatial covariance methods (mask-driven MVDR or DANSE).
3. **Bandwidth-constrained fusion level**: streaming raw wideband audio maximizes coherent array gain at high bandwidth and sync cost, whereas single-node selection or ASR lattice fusion trades coherent nulling for clock tolerance and low bitrate. Include a regression test verifying that adding a distant low-SNR node never degrades performance below a clean close-talk node alone.

<a name="sec-10-2-2"></a>

#### 10.2.2 Gain Changes and AEC Stability

Analog or digital gain jumps are the second major source of linear AEC instability. Check the schematic relative to the reference tap first: digital volume adjustments **upstream** of the reference tap scale reference and radiated sound equally, requiring no tap re-convergence; analog amp gain steps **downstream** of the tap or mic PGA steps alter the effective echo-path gain, requiring re-convergence or exact software tap rescaling.

Keep **analog clipping**, **near-end double-talk**, and **physical echo-path changes** (moving a speaker, opening a door, hand occlusion) distinct in adaptation control: clipping injects odd harmonics requiring tap freeze and limiter backoff; double-talk slows adaptation to protect near-end speech; genuine path changes require *opening* step sizes or switching shadow filters—mistaking a path change for double-talk locks stale taps and leaves long echo tails.

For spatial arrays, calibration covers relative sensitivity, channel group delays, and mounting tolerances. Under Chapter 2, §2.3's far-field plane-wave model, with element position error $\Delta\vec{r}\in\mathbb{R}^3$ ($\mathrm{m}$), sound speed $c$ ($\mathrm{m/s}$), and unit look vector $\vec{u}$ ($\|\vec{u}\|=1$), steering phase error $\Delta\phi$ ($\mathrm{rad}$) at frequency $f$ and its Cauchy–Schwarz bound are

$$
\begin{aligned}
\Delta\phi&=\frac{2\pi f}{c}\Delta\vec r^{\top}\vec u,\\
|\Delta\phi|&\le\frac{2\pi f}{c}\|\Delta\vec r\|.
\end{aligned}
\tag{10-10}
$$

Two design rules follow: first, far-field phase error depends only on the line-of-sight projection $\Delta\vec{r}^\top\vec{u}$, vanishing when $\Delta\vec{r}\perp\vec{u}$; second, worst-case error scales linearly with $f$. At $\|\Delta\vec{r}\|=0.5\ \mathrm{mm}$, $f=4\ \mathrm{kHz}$, and $c=343\ \mathrm{m/s}$, collinear displacement reaches $\approx 2.1^\circ$ (Exercise [E10-11](#e10-11)).

Sensitivity to steering-vector perturbation $\Delta\vec{d}$ is governed directly by white noise gain. Under distortionless constraint $\vec{w}^H\vec{d}=1$, we have $\mathrm{WNG}=|\vec{w}^H\vec{d}|^2/\|\vec{w}\|_2^2=1/\|\vec{w}\|_2^2$, hence $\|\vec{w}\|_2=1/\sqrt{\mathrm{WNG}}$. Substituting into Cauchy–Schwarz $|\vec{w}^H\Delta\vec{d}|\le\|\vec{w}\|_2\|\Delta\vec{d}\|_2$ bounds the target-response perturbation:

$$
\left|\vec{w}^H\Delta\vec{d}\right|
\le\|\vec{w}\|_2\|\Delta\vec{d}\|_2
=\frac{\|\Delta\vec{d}\|_2}{\sqrt{\mathrm{WNG}}}.
$$

High-$\mathrm{WNG}$ delay-and-sum tolerates a $2.1^\circ$ phase offset easily, whereas low-$\mathrm{WNG}$ superdirective arrays or unregularized MVDR carry large $\|\vec{w}\|_2$ and amplify a few degrees of high-frequency mismatch into severe target self-cancellation.

**Separating R&D calibration from End-of-Line (EOL) factory screening.** Multi-angle anechoic turntable calibration builds the full-enclosure acoustic model during prototype sign-off, but takes tens of minutes per unit and cannot run on a production line. Industrial deployment splits calibration into two loops:

1. **Four-step traceable R&D calibration**: tap each port to verify physical-to-software channel mapping and sync timestamps; sweep known turntable angles to separate sensitivity, group delay, and cavity response; verify mainlobe, sidelobes, and DOA on **held-out angles**. Any mesh, gasket, mic part, or plastic change invalidates prior tables.
2. **5–30 s factory EOL screening and Golden Unit checks**: pneumatic fixtures with compact coupler boxes screen self-noise, broadband sweep sensitivity and polarity, high-frequency roll-off (catching glue-clogged ports or missing membranes), and inter-channel tolerance (e.g., $\pm 0.5\text{--}1.0\ \mathrm{dB}$) in $5\text{--}30\ \mathrm{s}$, flashing trim tables and serial numbers into onboard storage. Re-test a calibrated **Golden Unit** every shift and periodically to keep test-box drift within $\pm 0.3\text{--}0.5\ \mathrm{dB}$.

<a name="sec-10-3"></a>

### 10.3 Noise Suppression, Control Logic, and Wake-Word Branches

<a name="sec-10-3-1"></a>

#### 10.3.1 Single-Channel NS Methods and Operating Boundaries

In modular front ends, single-channel Noise Suppression (NS) sits after mono beamforming. Running once instead of $M$ times cuts compute by $1/M$, and sitting downstream of linear AEC and spatial filtering prevents time-varying nonlinear gains from disturbing echo-path identification or inter-mic phases. End-to-end multichannel neural enhancers or DOA pre-cleaning branches sit wherever their training contracts specify. Major single-channel NS families compare as follows:

| Method | Core Mechanism | Primary Engineering Risk |
|---|---|---|
| Spectral Subtraction | Subtracts estimated noise PSD from noisy PSD | Low spectral floor creates musical-noise tonal artifacts |
| Wiener Filtering | Sets per-bin gain from estimated SNR | Lagging noise and *a priori* SNR tracking |
| Subspace Methods | Splits signal-plus-noise principal subspace from noise subspace | Rank selection sensitivity and eigendecomposition cost |
| Minimum Mean-Square Error Short-Time Spectral Amplitude (MMSE-STSA) | Minimizes MSE of linear spectral magnitudes | Statistical distribution and parameter mismatch |
| Minimum Mean-Square Error Log-Spectral Amplitude (MMSE-LSA) | Minimizes MSE of log-spectral magnitudes | Target speech distortion at very low SNR |
| Hybrid Signal Processing & Lightweight Neural Baseline (e.g., RNNoise) | Bark-band (psychoacoustic critical-band) features and pitch comb filtering paired with a lightweight GRU predicting band gains | Coarse band resolution limits suppression of strong narrowband interferers |
| Neural Complex-Spectrum / TF Masking or Mapping | Learns complex spectral gains or waveform mappings directly from corpora | Out-of-domain noise artifacts, phonetic hallucinations, compute, and lookahead latency |

Four distinctions help when reading the table above:

- **Linear vs. log-spectral criteria**: MMSE-STSA ([Ephraim & Malah, 1984](https://doi.org/10.1109/TASSP.1984.1164453)) minimizes linear magnitude MSE, whereas MMSE-LSA ([Ephraim & Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550)) minimizes log-magnitude MSE, matching logarithmic human loudness perception and yielding smoother residual noise at low SNR.
- **Subspace covariance assumptions**: Subspace methods eigendecompose sample covariances to keep the principal signal subspace and attenuate the orthogonal noise subspace. They require strong speech correlation relative to near-white noise and ample snapshots, losing separation under colored interference or short windows.
- **Lightweight hybrid baseline (RNNoise)**: [Valin (2018, IEEE MMSP)](https://web.jmvalin.ca/papers/rnnoise_mmsp2018.pdf) demonstrates the hybrid paradigm at $48\ \mathrm{kHz}$: 42 input features (22 Bark cepstral coefficients, deltas, pitch, and nonstationarity cues) feed a small GRU predicting 22 band gains alongside a pitch comb filter (later source differences are noted in the [Industrial Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md)).
- **Continuous noise tracking**: Modern noise-PSD estimators no longer freeze strictly on binary VAD flags; minimum tracking, soft speech-presence probabilities, and neural masks track ambient noise smoothly during speech.

**The discriminative SE–ASR artifact trade-off and Observation Adding (OA).** Better listening scores do not automatically yield lower ASR Word Error Rate (WER). [Iwamoto et al. (Interspeech 2022)](https://www.isca-archive.org/interspeech_2022/iwamoto22_interspeech.pdf) showed that ASR reacts differently to background noise versus nonlinear processing artifacts such as spectral holes or over-attenuated unvoiced consonants.

One retraining-free mitigation is **Observation Adding**, blending raw noisy audio $y$ back into enhanced output $\hat s_{\mathrm{SE}}$ with weight $\alpha\in[0,1]$:

$$\hat s_{\mathrm{OA}}[n]=(1-\alpha)\,\hat s_{\mathrm{SE}}[n]+\alpha\,y[n].$$

The paper writes $\hat s_{\mathrm{SE}}+\omega y$, differing by scale $1+\omega$ with $\alpha=\omega/(1+\omega)$ (its real-data $\omega=0.3\text{--}0.8$ maps to $\alpha\approx 0.231\text{--}0.444$). Tune $\alpha$ directly on the target enhancer, recognizer, and noise conditions; dual-purpose devices can split after beamforming, applying listening-oriented denoising for calls and comparing conservative beamforming versus OA for ASR/KWS.

<a name="sec-10-3-2"></a>

#### 10.3.2 Power Spectral Subtraction: Tracing One Bin from Input to Output

To trace gain shaping, phase reuse, and inherent distortion cleanly, start with classical power spectral subtraction. For mono $y[n]=s[n]+v[n]$ with short-time stationary noise $v[n]$ and known initial noise-only frames $\mathcal{N}$, take $512$-point periodic-Hann, $128$-hop STFT coefficients $Y_{f,t}$ and average $|Y_{f,\tau}|^2$ over $\tau\in\mathcal{N}$ to form noise PSD estimate $D_f$.

Why does subtracting the exact mean noise power $D_f$ from $|Y|^2$ still fail to recover clean $|S|^2$ bin by bin? Dropping indices and expanding $Y=S+V$:

$$
\begin{aligned}
Y&=S+V,\\
|Y|^2&=(S+V)(S^*+V^*)\\
&=|S|^2+|V|^2\\
&\quad+2\operatorname{Re}(SV^*).
\end{aligned}
\tag{10-11}
$$

Even when zero-mean uncorrelated $S$ and $V$ give $\mathbb{E}[SV^*]=0$, at any **individual short-time bin** the cross-term $2\operatorname{Re}(SV^*)$ fluctuates positively and negatively while $|V|^2$ fluctuates around $D_f$. Whenever $|Y|^2<\alpha D_f$, raw subtraction turns negative; clamping dips to zero while leaving random peaks creates positive bias (Exercise [E10-18](#e10-18)), and each isolated surviving bin resynthesizes through the $512$-point inverse STFT into a $32\ \mathrm{ms}$ pure-tone burst jumping randomly in frequency from frame to frame—producing the warbly water-drop blips known as **musical noise**.

Practical spectral subtraction introduces oversubtraction $\alpha\ge 0$ and relative floor $0\le\beta\le 1$. Writing $P=|Y_{f,t}|^2$ and $D=D_f$:

$$
\begin{aligned}
D_f&=\frac{1}{|\mathcal N|}\sum_{\tau\in\mathcal N}|Y_{f,\tau}|^2,\\
\widehat P&=\max(P-\alpha D,\,\beta P),\\
G&=\begin{cases}
\sqrt{\widehat P/P},&P>0,\\
0,&P=0,
\end{cases}\\
\widehat X_{f,t}&=GY_{f,t}.
\end{aligned}
\tag{10-12}
$$

Real gain $G\in[0,1]$ floors positive-energy magnitude gain at $\sqrt{\beta}$ (e.g., $\beta=0.04$ sets minimum gain $0.2\approx -14\ \mathrm{dB}$, leaving a gentle steady noise bed that masks tonal blips), reuses noisy phase in $\widehat{X}_{f,t}=GY_{f,t}$ (outputting $0$ at $P=0$), and reconstructs via squared-window WOLA. Originating in [Boll (1979)](https://doi.org/10.1109/TASSP.1979.1163209) and [Berouti et al. (1979)](https://doi.org/10.1109/ICASSP.1979.1170788), Eq. (10-12) floors relative to $\beta P$ (rather than $\beta D$) so minimum gain $\sqrt{\beta}$ is bounded directly.

Equation (10-12) operates in two regimes: above the noise estimate ($P=9, D=4, \alpha=1$), it subtracts powers and preserves phase; below $\alpha D$ ($P=1, D=4$), floor $\beta P$ holds gain at $\sqrt{\beta}=0.2$ (Exercise [E10-13](#e10-13)). Rising ambient noise leaks musical-noise bursts, whereas speech contaminating $\mathcal{N}$ inflates $D$ and pushes weak consonants onto the floor.

![Figure 159: Musical noise origin in spectral subtraction and joint oversubtraction/floor suppression](../figures_en/fig159_spectral_sub_musical_noise.png)

Figure 159 shows how musical noise forms. In Panel (a), the single-frame noisy PSD above $2.5\ \mathrm{kHz}$ fluctuates wildly around mean noise floor $\hat\lambda_d(f)$ (corresponding to the estimated noise power spectrum $D_f$ in Eq. (10-12) under the book's unified noise-PSD symbol). In Panel (b), hard half-wave rectification (red) zeroes valleys while leaving isolated narrowband spikes that resynthesize as water-drop blips.

Joint oversubtraction and flooring (green, $\alpha=2.4, \beta=0.06$) knocks down stray peaks and masks the residue with a gentle steady floor. Note the two floor conventions in contrast: Fig. 159(b) follows Berouti et al. (1979) with a flat noise-referenced floor $\beta\hat\lambda_d(f)$, whereas Eq. (10-12) floors relative to observed power $\beta P$ so minimum magnitude gain is directly constrained at $\sqrt{\beta}$.

**Real-Speech Engineering Fault Clinic (Group G09, 16 kHz, 3.6 s, shared export gain).** Auditioning ADC clipping (§10.2), $100\ \mathrm{ppm}$ SRO drift (§10.2.1), and spectral-subtraction musical noise side by side on the same real male voice permanently links each engineering failure mode to its acoustic signature (lower volume first):

| Clinic Clip | Fault & Condition | Measured Metric | Audible Fingerprint |
|---|---|---|---|
| 1. [Clean Speech Reference](../assets/real_audio_clinic/audio/g09_clean_ref.wav) | Undistorted Mandarin male speech | Reference baseline | Natural baseline for comparing the four pipeline faults below |
| 2. [Over-Subtracted Spectral Subtraction](../assets/real_audio_clinic/audio/g09_specsub_musical_noise.wav) | Noisy speech with $\alpha=2.6$ oversubtraction | SI-SDR **$4.44\ \mathrm{dB}$** | Random warbly water-drop tonal blips matching Fig. 159(b)'s isolated spikes |
| 3. [ADC Front-End Clipping](../assets/real_audio_clinic/audio/g09_adc_clipping.wav) | Excess front-end gain flattening peaks | SI-SDR **$2.02\ \mathrm{dB}$** | Harsh odd-harmonic crackle that wider digital word length cannot repair |
| 4. [100 ppm SRO Drift 2-Mic Sum](../assets/real_audio_clinic/audio/g09_sro_100ppm_drift.wav) | $100\ \mathrm{ppm}$ skew ($5.8$-sample slip in $3.6\ \mathrm{s}$) | Late HF $-2.90\ \mathrm{dB}$ | Sweeping comb notches progressively dulling high frequencies |
| 5. [SRO Estimated & Resampled Sum](../assets/real_audio_clinic/audio/g09_sro_compensated.wav) | Windowed slope estimates **$100.04\ \mathrm{ppm}$** + SRC | Late HF restored to $-1.43\ \mathrm{dB}$ | Restores steady broadband clarity from start to finish |

Run the companion [single-bin spectral subtraction script](../codes/chapters/ch10/spectral_subtraction_demo.py) for exact arithmetic and compare the $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ audio trio ($47$ noise-only intro frames; metadata in the [master manifest](../codes/chapters/ch00/audio/MANIFEST.json)). Lower playback volume before listening:

- [Noisy input](../codes/chapters/ch10/audio/spectral_noisy.wav)
- [Floored output ($\beta=0.04$)](../codes/chapters/ch10/audio/spectral_floor04.wav)
- [Zero-floor output ($\beta=0$)](../codes/chapters/ch10/audio/spectral_floor00.wav)

Float RMS over the $6400$-sample ($0.4\ \mathrm{s}$) pure-noise intro (shared export gain $1$):

| Intro Variant | Float RMS (Full Scale $=1$) |
|---|---:|
| Noisy input | 0.0697 |
| $\beta=0.04$ output | 0.0404 |
| $\beta=0$ output | 0.0381 |

Zero-floor ($\beta=0$) produces a lower RMS ($0.0381$ vs. $0.0404$) yet sounds noticeably more warbly because $\beta=0.04$'s steady noise bed masks isolated tonal spikes.

#### From Fixed Noise Templates to Minima-Controlled Recursive Updating

Fixed intro templates fail whenever car speed or HVAC noise shifts. Constant-factor smoothing $D_t=\alpha_d D_{t-1}+(1-\alpha_d)P_t$ lets loud speech inflate $D_t$ and self-cancel speech, whereas hard freezing stalls whenever background noise jumps up.

Minima-Controlled Recursive Averaging (MCRA; [Cohen & Berdugo, 2002](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/SPL_Jan2002.pdf)) uses soft-gated recursion: compare local smoothed power to its sliding-window minimum via ratio $r_t$, set $I_t=\mathbf{1}\{r_t>\delta\}$, smooth into control probability $p'_t\in[0,1]$, and adjust retention factor $\widetilde{\alpha}_{d,t}$:

$$
\begin{aligned}
I_t&=\mathbf{1}\{r_t>\delta\},\\
p'_t&=\alpha_p p'_{t-1}+(1-\alpha_p)I_t,\\
\widetilde{\alpha}_{d,t}&=\alpha_d+(1-\alpha_d)p'_t,\\
D_t&=\widetilde{\alpha}_{d,t}D_{t-1}
  +(1-\widetilde{\alpha}_{d,t})P_t.
\end{aligned}
\tag{10-13}
$$

Check the two limits of $\widetilde{\alpha}_{d,t}=\alpha_d+(1-\alpha_d)p'_t$: in pure noise ($p'_t\to 0$), $\widetilde{\alpha}_{d,t}\to\alpha_d$ tracks ambient changes smoothly; during speech ($p'_t\to 1$), $\widetilde{\alpha}_{d,t}\to 1$ slows updates to shield $D_t$ from speech leakage (hand steps in Exercise [E10-21](#e10-21) and [§10.6](#sec-10-6) Fig. 57(a)).

Two details clarify how MCRA behaves in practice. First, raw single-frame noise power $|Y_{f,t}|^2$ fluctuates so sharply that taking its sliding minimum directly would bias the floor far below true noise power; MCRA therefore smooths spectra in frequency and time first, then tracks the local minimum over a sliding window of $L_{\min}$ frames (typically $0.8\text{--}1.5\ \mathrm{s}$) so natural speech pauses anchor the noise valley. Second, this sliding minimum inevitably introduces a **step-up tracking lag** of roughly $L_{\min}$ frames ($\approx 1\ \mathrm{s}$): when an air conditioner starts or road noise jumps upward, the old pre-jump valley stays inside the window until all $L_{\min}$ frames roll past and push it out. At the downstream interface, MCRA feeds its noise PSD estimate $D_t$ ($\hat{\lambda}_d$) into a Wiener or [Chapter 5, §5.7](05_beamforming.md#sec-5-7) OM-LSA gain estimator to compute *a priori* and *a posteriori* SNRs, while $p'_t$ governs noise-template smoothing only and remains separate from OM-LSA's final speech-presence posterior (two-pass IMCRA details appear in [Spatial & Tracking Research Notes](../codes/chapters/ch00/research_en/01_spatial_and_tracking.md#mcra-postfilter)).

**Nonstationary noise-mismatch experiment (target distortion vs. stale-template lag).** To separate target leakage into the noise template from a stale template lagging a noise jump, our companion audio suite synthesizes a $2\ \mathrm{s}$ ($32{,}000$-sample), $16\ \mathrm{kHz}$ mono mixture $y[n]=s[n]+v[n]$. Target $s[n]$ sums a $0.12$-amplitude $500\ \mathrm{Hz}$ cosine and a $0.08$-amplitude $1500\ \mathrm{Hz}$ cosine (silent over $0\text{--}0.4\ \mathrm{s}$, with $320$-sample $\sin^2$ fades).

Independent white Gaussian noise steps $4\times$ at $1.2\ \mathrm{s}$ (sample $19{,}200$) from $\sigma=0.03$ to $\sigma=0.12$ ($16\times$ variance jump). Three WOLA spectral-subtraction branches share a $512$-point periodic Hann window, $128$-sample hop, and Eq. (10-12) with $\alpha=1,\ \beta=0.04$, differing only in noise PSD source:

| Branch | Noise PSD Source | Failure Mode Probed |
|---|---|---|
| Fixed Intro | Mean over pure-noise frames wholly inside `[0, 6400)` | Whether a stale template under-subtracts after noise jumps |
| Target-Polluted | Mean over target-present frames wholly inside `[8000, 12800)` | Target self-cancellation from counting target energy as noise |
| Known Variance | Exact expected noise PSD per window from the generative model | Remaining finite-sample residual floor under oracle variance |

For frame $t$ (center $c_t=128t$, window $g[\ell]$, sample variance $v_{t,\ell}=\sigma^2[c_t-256+\ell]$), expanding $V_{f,t}=\sum_{\ell=0}^{511}v[c_t-256+\ell]\,g[\ell]e^{-\mathrm{j}2\pi f\ell/512}$ inside $\mathbb{E}[|V_{f,t}|^2]$ cancels all cross-terms by sample independence, giving

$$
D_t^{\mathrm{known}}
=\mathbb{E}[|V_{f,t}|^2]
=\sum_{\ell=0}^{511}v_{t,\ell}\,g^2[\ell].
\tag{10-14}
$$

Since the $512$-point periodic Hann window satisfies $\sum_{\ell=0}^{511}g^2[\ell]=192$, steady expected noise PSD is $0.03^2\times 192=0.1728$ before the step and $0.12^2\times 192=2.7648$ afterward.

Applying each branch's gain $G_{f,t}$ separately to clean and noise spectra via inverse STFT yields $s_G[n]$ and $v_G[n]$, with target distortion $d[n]=s_G[n]-s[n]$. Over an $N=|W|$-sample scoring window $W$, float MSE decomposes into target distortion $P_d$, residual noise $P_v$, and cross-term $C_{dv}$, while 16-bit PCM samples ($u_n, z_n$, gain $1$) give quantized MSE and NMSE over full scale $32{,}768$:

$$
\begin{gathered}
P_d=\frac1N\sum_{n\in W}d^2[n],\qquad
P_v=\frac1N\sum_{n\in W}v_G^2[n],\\
C_{dv}=\frac2N\sum_{n\in W}d[n]v_G[n],\\
P_e=P_d+P_v+C_{dv}=\mathrm{MSE}_{\mathrm{float}},\\
E_{\mathrm{PCM}}=\sum_{n\in W}(z_n-u_n)^2,\qquad
U=\sum_{n\in W}u_n^2,\\
\mathrm{MSE}_{\mathrm{PCM}}=\frac{E_{\mathrm{PCM}}}{N\cdot 32768^2},\qquad
\mathrm{NMSE}_{\mathrm{PCM}}=\frac{E_{\mathrm{PCM}}}{U}.
\end{gathered}
\tag{10-15}
$$

Across the $6400$-sample pre-step `[9600, 16000)` ($0.6\text{--}1.0\ \mathrm{s}$) and post-step `[22400, 28800)` ($1.4\text{--}1.8\ \mathrm{s}$) steady windows (target power $0.0104$), the four streams break down as follows (float and actual 16-bit PCM total MSE match to four significant digits; full integer sums live in the [noise-mismatch audio manifest](../codes/chapters/ch10/noise_audio/MANIFEST.json)):

| Output Stream | Pre-Step $P_d$ / $P_v$ | Pre-Step Total MSE | Post-Step $P_d$ / $P_v$ | Post-Step Total MSE |
|---|---|---:|---|---:|
| Raw Mixture | $0$ / $9.193\times10^{-4}$ | $9.193\times10^{-4}$ | $0$ / $1.476\times10^{-2}$ | $1.476\times10^{-2}$ |
| Fixed Intro | $9.27\times10^{-9}$ / $3.427\times10^{-4}$ | $3.428\times10^{-4}$ | $1.00\times10^{-7}$ / $1.388\times10^{-2}$ | $1.388\times10^{-2}$ |
| Target-Polluted | $6.391\times10^{-3}$ / $3.072\times10^{-4}$ | $6.693\times10^{-3}$ | $5.299\times10^{-3}$ / $1.355\times10^{-2}$ | $1.876\times10^{-2}$ |
| Known Variance | $1.30\times10^{-8}$ / $3.342\times10^{-4}$ | $3.343\times10^{-4}$ | $6.61\times10^{-6}$ / $5.309\times10^{-3}$ | $5.346\times10^{-3}$ |

The table and Fig. 58 expose both failure mechanisms directly. Before the step, **Target-Polluted** cuts residual noise $P_v$ to $3.072\times 10^{-4}$ but absorbs the $500/1500\ \mathrm{Hz}$ harmonics into its template (Fig. 58(b)), spiking target distortion $P_d$ to $6.391\times 10^{-3}$—over $7\times$ worse than doing nothing.

After noise variance jumps $16\times$ at $1.2\ \mathrm{s}$, **Fixed Intro** clings to its stale template ($P_v=1.388\times 10^{-2}$), whereas only **Known Variance** tracks the jump down to $5.346\times 10^{-3}$ (straddling frame $150$ is computed in Exercise [E10-25](#e10-25)).

![Figure 58: Same-source noise-mismatch comparison across fixed-intro, target-polluted, and known-variance templates](../figures_en/fig58_noise_mismatch.png)

Verification command: `.venv/bin/python -m codes.chapters.ch10.examples.generate_noise_mismatch --check`. Lower playback volume first to audition under-subtraction vs. target cancellation:

- [Clean mathematical reference](../codes/chapters/ch10/noise_audio/noise_reference.wav)
- [Noise component](../codes/chapters/ch10/noise_audio/noise_component.wav)
- [Noisy mixture](../codes/chapters/ch10/noise_audio/noise_mixture.wav)
- [Fixed-intro template output](../codes/chapters/ch10/noise_audio/noise_fixed.wav)
- [Target-polluted template output](../codes/chapters/ch10/noise_audio/noise_polluted.wav)
- [Known-variance output](../codes/chapters/ch10/noise_audio/noise_known_variance.wav)

<a name="sec-10-3-3"></a>

#### 10.3.3 Front-End Control Logic Cannot Rely on a Single VAD Bit

Front-end state control should combine **near-end voice activity, far-end playback reference energy (including filter delay-line history), and double-talk detection** into a multi-state gating matrix:

| System State | AEC Adaptation | NS Noise Tracking | Beamforming / Spatial SCMs | WPE Adaptation | ASR / KWS |
|---|---|---|---|---|---|
| Far-end playback only | Adapt when reference active & unclipped | Update only if residual echo doesn't pollute noise | Prevent locking onto loudspeaker echo | Depends on residual echo level | KWS monitors post-AEC stream if barge-in required |
| Near-end speech only | Freeze once reference tap history drains | Soft-gated update or hold | Update target SCM; guard noise SCM | Adapt with power weighting | Stream to backend |
| Double-talk | Slow step size or robust update via DTD | Soft-gated update or hold | Separate target vs. interference stats | Do *not* freeze merely because speech is present | Preserve near-end speech |
| Idle (neither active) | Hold | Update ambient noise model | Update noise SCM | Hold or slow update per design | Backend sleeps; always-on KWS per product spec |

In row 2 ("once reference tap history drains"), account for acoustic tail memory: for echo path $h=[1,0.5]$, even when current playback hits zero ($x[n]=0$), $x[n-1]=1$ still rings at $0.5$ in the mic while the regressor vector remains active (Chapter 6, Exercise [E06-16](06_aec.md#e06-16)). Likewise, WPE relies *on active speech* to learn dereverberation weights, so freezing WPE whenever VAD fires prevents it from adapting.

Co-tune VAD hysteresis thresholds, **hangover** frames, and **pre-roll buffer** length to avoid clipping wake-word onsets. Decide whether KWS runs continuously or behind VAD using standby power vs. barge-in specs, reporting full "False Reject Rate (FRR) at fixed False Alarms per hour (FA/h)" curves.

<a name="sec-10-3-4"></a>

#### 10.3.4 Minimal Runnable Baselines for VAD and AGC

[`HysteresisVAD`](../codes/chapters/ch10/core/engineering.py) provides a minimal discrete-frame baseline illustrating three cooperating mechanisms:

- **Dual-threshold hysteresis**: setting `on_threshold > off_threshold` prevents rapid chattering near a single threshold;
- **Hangover**: resetting a counter to `hangover_frames` while energy exceeds `off_threshold`, then counting down across trailing weak consonants before closing;
- **Pre-roll buffering**: pairing with [`RingBuffer`](../codes/chapters/ch10/core/engineering.py) so that on an inactive-to-active transition, buffered pre-trigger frames flush immediately before the trigger frame to preserve quiet word onsets (Exercise [E10-15](#e10-15)).

For frame $k$ of $B$ real samples $x_k[n]$, mean-square energy $E_k$ and root-mean-square amplitude $\mathrm{RMS}_k$ are

$$
\begin{aligned}
E_k&=\frac1B\sum_{n=0}^{B-1}x_k[n]^2,\\
\mathrm{RMS}_k&=\sqrt{E_k}.
\end{aligned}
\tag{10-16}
$$

On $[-1,1]$ normalized audio, check units carefully: [`HysteresisVAD`](../codes/chapters/ch10/core/engineering.py) takes **linear mean-square energy $E_k$** rather than $\mathrm{dBFS}$ or amplitude. Constant amplitude $0.3$ gives $E_k=0.09>0.08$, triggering active state and holding two extra silent frames under `hangover_frames=2` before closing on the third.

#### Block Peak-Protect AGC: When Does the Control Gain Become Causally Available?

Automatic Gain Control (AGC) balances **slow level riding** (normalizing near and far talkers) against **fast transient peak limiting** (preventing clipping past $1.0$). [`PeakProtectAGC`](../codes/chapters/ch10/core/engineering.py) scans block $k$ for sample peak $p_k=\max_n|x_k[n]|$ and computes block gain $g_k$ from target peak $p_\star\in(0,1]$, max gain $g_{\max}>0$, and prior gain $g_{k-1}$ ($p_k>0$):

$$
\begin{aligned}
g_k^\star&=\min(g_{\max},p_\star/p_k),\\
\widetilde g_k&=(1-\alpha_k)g_{k-1}\\
&\quad+\alpha_k g_k^\star,\\
g_k&=\min(\widetilde g_k,1/p_k,g_{\max}),\\
y_k[n]&=g_kx_k[n].
\end{aligned}
\tag{10-17}
$$

Each line has a clear role: line 1 caps ideal gain $g_k^\star$ at $g_{\max}$ (taking $g_{\max}$ on zero blocks); line 2 applies a faster **attack** $\alpha_k$ when $g_k^\star<g_{k-1}$ and slower **release** $\alpha_k$ otherwise; line 3 enforces hard ceiling $1/p_k$ so no output sample exceeds full scale $1.0$.

Keep two rules in mind across block sizes. First, map physical time constant $\tau_g$ to per-step smoothing factor $\alpha_g$ at update period $\Delta t$ so error decay matches across equal physical time (Exercise [E10-10](#e10-10)):

$$
\begin{aligned}
g_{k+1}&=g_k+\alpha_g(g_\star-g_k),\\
\alpha_g&=1-e^{-\Delta t/\tau_g},\\
e_k&=g_k-g_\star=e^{-k\Delta t/\tau_g}e_0.
\end{aligned}
\tag{10-18}
$$

Watch manual conventions: $\tau_g$ in Eq. (10-18) is the $1-e^{-1}\approx 63.2\%$ exponential time constant, whereas some compressor datasheets specify $10\%\text{--}90\%$ step time $t_{10\text{--}90}=\tau_g\ln 9\approx 2.197\,\tau_g$ (or $0\text{--}99\%\approx 4.6\,\tau_g$). Convert definitions before copying constants.

Second, block AGC pays $1$ full block of causal latency, so a late burst ducks earlier quiet speech inside the same block.

Figure 40 and the `agc_blocks` group ($2\ \mathrm{s}$, $16\ \mathrm{kHz}$ piecewise-AM $500\ \mathrm{Hz}$ sine jumping $0.1\to 0.9$ at $0.525\ \mathrm{s}$ and dropping to $0.03$ at $0.8\ \mathrm{s}$; $\tau_{\mathrm{att}}=20\ \mathrm{ms},\ \tau_{\mathrm{rel}}=200\ \mathrm{ms}$) compare `PCM16` output/input RMS ratios across three windows (Exercise [E10-20](#e10-20)):

| Processing Variant | $0.50\text{--}0.52\ \mathrm{s}$ (Pre-Burst) | $0.60\text{--}0.70\ \mathrm{s}$ (Loud Burst) | $1.00\text{--}1.10\ \mathrm{s}$ (Quiet Recovery) |
|---|---:|---:|---:|
| A: $10\ \mathrm{ms}$ blocks, scaled via Eq. (10-18) | 7.4668 | 0.8899 | 5.9991 |
| B: $100\ \mathrm{ms}$ blocks, scaled via Eq. (10-18) | 0.9329 | 0.8892 | 6.4129 |
| C: $100\ \mathrm{ms}$ blocks, mistakenly reusing $10\ \mathrm{ms}$ $\alpha$ | 1.1112 | 1.0237 | 1.9500 |

![Figure 40: Block-size, gain-availability, and output envelope comparison on block peak-protect AGC](../figures_en/fig40_agc_blocks.png)

Figure 40(a) measures RMS in nonoverlapping $10\ \mathrm{ms}$ windows of the exported PCM. Each point marks the center of its input window. In (b), each step begins when the block's gain becomes available. The vertical markers in both panels show when the input amplitude changes. Branch B (green dashes) collects block 6 from $0.5$ to $0.6\ \mathrm{s}$, including the onset at $0.525\ \mathrm{s}$. At $0.6\ \mathrm{s}$ it applies $0.9329$ to the whole block, including the earlier samples.

Branch C reuses $10\ \mathrm{ms}$ coefficients on $100\ \mathrm{ms}$ blocks and recovers $10\times$ more slowly, reaching only $1.9500$ for samples from $1.00$ to $1.10\ \mathrm{s}$. Lower playback volume before comparing the four WAVs (shared export gain $0.7$; [master manifest](../codes/chapters/ch00/audio/MANIFEST.json)):

- [Synthetic input](../codes/chapters/ch10/audio/agc_blocks_input.wav)
- [10 ms blocks, scaled via time constant](../codes/chapters/ch10/audio/agc_blocks_10ms.wav)
- [100 ms blocks, scaled via time constant](../codes/chapters/ch10/audio/agc_blocks_100ms.wav)
- [100 ms blocks, unscaled short-block coefficients](../codes/chapters/ch10/audio/agc_blocks_100ms_wrong_alpha.wav)

Production stacks (WebRTC `AGC2`, conference DSPs) design **piecewise compression curves in the logarithmic $\mathrm{dB}$ domain** rather than linear Eq. (10-17). Human loudness perception is roughly logarithmic, so $\mathrm{dB}$ smoothing gives smooth geometric transitions across $20\text{--}40\ \mathrm{dB}$—by contrast, in the linear domain stepping $g$ from $10$ to $1$ versus from $1$ to $0.1$ spans the same $-20\ \mathrm{dB}$ yet differs $10\times$ in linear increment, skewing attack/release feel across levels. Pure peak riding also diverges ($p_\star/p_k\to\infty$) as $p_k\to 0$ during pauses, ramping gain straight to $g_{\max}$ and dropping sharply on speech onset to cause audible **gain pumping**.

Industrial log-domain AGCs therefore divide short-term input level $L_{\mathrm{in}}$ ($\mathrm{dBFS}$) into four regions:

1. **Noise gate / expander ($L_{\mathrm{in}}<T_{\mathrm{gate}}$, e.g., $<-55\ \mathrm{dBFS}$)**: gated by VAD probability, freezes gain or returns toward $0\ \mathrm{dB}$ during silence to stop background pumping;
2. **Linear makeup-gain region ($T_{\mathrm{gate}}\le L_{\mathrm{in}}<T_{\mathrm{knee}}$)**: applies bounded gain (e.g., $\le +18\ \mathrm{dB}$) lifting distant talkers toward target level (e.g., $-18\ \mathrm{dBFS}$);
3. **Compression region ($L_{\mathrm{in}}\ge T_{\mathrm{knee}}$)**: with $\Delta L=L_{\mathrm{in}}-T_{\mathrm{knee}}$, attenuates above threshold at ratio $R:1$ (e.g., $3:1$). To smooth the slope corner at $T_{\mathrm{knee}}$, dynamic range compressors (DRCs) apply a $C^1$ quadratic soft knee of width $W=W_{\mathrm{knee}}>0$ ($\mathrm{dB}$):

    $$
    L_{\mathrm{out}}=
    \begin{cases}
    L_{\mathrm{in}}, & 2\Delta L\le -W,\\
    L_{\mathrm{in}}+\dfrac{(1/R-1)(\Delta L+W/2)^2}{2W}, & 2|\Delta L|<W,\\
    T_{\mathrm{knee}}+\Delta L/R, & 2\Delta L\ge W,
    \end{cases}
    $$

    joining slopes $1$ and $1/R$ continuously at $T_{\mathrm{knee}}\pm W/2$—for example, with $T_{\mathrm{knee}}=-18\ \mathrm{dBFS}$, $R=3$, and $W=6\ \mathrm{dB}$, an input right at the knee ($L_{\mathrm{in}}=-18\ \mathrm{dBFS},\ \Delta L=0$) outputs $-18+\frac{(1/3-1)\times 3^2}{12}=-18.5\ \mathrm{dBFS}$, rounding the corner gently by $0.5\ \mathrm{dB}$;

4. **Lookahead limiter (near $-1\ \mathrm{dBFS}$)**: appends a $1\text{--}5\ \mathrm{ms}$ lookahead limiter at the output to catch sharp transients cleanly.

#### Sample Peak, True Peak, and Integrated Loudness

Keeping discrete samples within $[-1,1]$ ($0\ \mathrm{dBFS}$) does not guarantee the DAC-reconstructed continuous waveform stays unclipped. Standards (ITU-R BS.1770 / EBU R128; [`libebur128`](https://github.com/jiixyj/libebur128)) separate **sample peak** ($\max_n|x[n]|$), **true peak** (inter-sample envelope peak estimated via oversampling, e.g., $4\times$ at $48\ \mathrm{kHz}$), and **integrated loudness** (`LUFS`/`LKFS` via K-weighting and gated energy).

Hand-check an inter-sample overshoot example: at $48\ \mathrm{kHz}$, sample a $12\ \mathrm{kHz}$ cosine ($4$ samples/cycle) of amplitude $0.95$ and initial phase $\pi/4$, $x(t)=0.95\cos(2\pi\times 12000t+\pi/4)$. Discrete phases hit $\pi/4,3\pi/4,5\pi/4,7\pi/4,\dots$—every sample lands halfway down the slopes straddling the crest, so every digital sample has magnitude $0.95/\sqrt{2}\approx 0.67175$ ($\approx -3.46\ \mathrm{dBFS}$), neatly missing the true $0.95$ peak midway between adjacent same-sign samples.

Applying $1.4\times$ gain keeps the samples below full scale ($0.94045<1$), while ideal reconstruction peaks at $0.95\times1.4=1.33$. Clipping occurs if actual reconstruction reaches that level and the signal path has a linear ceiling of $1.0$. Hardware headroom and the filter response determine where it occurs.

For the original $10\ \mathrm{s}$ tapered burst before gain adjustment, `libebur128` reports a sample peak of $0.671751$ and a true-peak estimate of $0.946371$. The [true-peak comparison in the deployment manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md#webrtc-silero-libebur128) records the setup. Converting digital $\mathrm{dBFS}$ or $\mathrm{LUFS}$ to physical $\mathrm{dB\ SPL}$ also requires sensitivity calibration.

#### Valid Frame Sizes and Session State Lifecycles in Control APIs

Integrating open-source control modules requires matching **supported frame sizes and recurrent state lifecycles**: [legacy WebRTC C VAD](https://webrtc.googlesource.com/src/) accepts mono PCM16 strictly in $10$, $20$, or $30\ \mathrm{ms}$ frames, while recurrent [Silero VAD](https://github.com/snakers4/silero-vad) steps in $512$-sample ($16\ \mathrm{kHz}$) or $256$-sample ($8\ \mathrm{kHz}$) $32\ \mathrm{ms}$ chunks carrying hidden RNN state across chunks.

Feeding $10\ \mathrm{ms}$ ($160$-sample) callbacks into Silero VAD therefore needs an adapter buffer accumulating $512$ samples and stamping output probabilities onto that full $32\ \mathrm{ms}$ capture span. Bind recurrent hidden states 1-to-1 per audio stream—neither resetting every frame nor sharing one instance across concurrent streams (C headers and probe details in [Industrial Deployment Notes, §2](../codes/chapters/ch00/research_en/03_industrial_deployment.md#2-noise-suppression-voice-activity-detection-and-gain-control)).

<a name="sec-10-4"></a>

### 10.4 Fixed-Point Quantization, Compute, and Power Budgets

<a name="sec-10-4-1"></a>

#### 10.4.1 From Floating-Point Prototypes to Target Silicon

Porting floating-point prototypes onto MCUs, earbud DSPs, or integer NPUs crosses four hurdles: **dynamic-range scaling, wide accumulator overflow protection, piecewise lookup approximations for nonlinear functions ($\sqrt{\cdot},1/x,\ln,\exp$), and inter-stage scale alignment**.

**Fixed-point `Qm.n` notation.** Signed **`Qm.n`** represents a real number $x=X\cdot 2^{-n}$ using a $B=m+n$-bit two's-complement integer $X\in[-2^{B-1},\,2^{B-1}-1]$, where $m$ counts the sign and integer bits and $n$ counts fractional bits. Standard 16-bit audio format **`Q1.15`** ($m=1,\ n=15$) scales by $2^{15}=32{,}768$, covers $[-1,\,1-2^{-15}]$, and has minimum nonzero step $2^{-15}\approx -90.3\ \mathrm{dBFS}$.

Keep this $90.31\ \mathrm{dB}$ full-scale/LSB ratio distinct from the full-scale sine quantization SNR $\mathrm{SQNR}=20\times 16\log_{10}2+10\log_{10}(1.5)\approx 98.09\ \mathrm{dB}$ (engineering rule of thumb: $6.02\times 16+1.76=98.08\ \mathrm{dB}$) derived in [Chapter 0, §0.1.2](00_math-foundations.md#sec-0-1-2) Eq. (0-4). With full-scale peak $A_{\mathrm{FS}}=1$ and step $\Delta=2^{-15}$, three lines show why the two numbers always differ by $7.78\ \mathrm{dB}$:

$$
\begin{aligned}
\mathrm{DR}_{\mathrm{FS/LSB}}&=20\log_{10}\!\left(\frac{A_{\mathrm{FS}}}{\Delta}\right)=10\log_{10}\!\left(\frac{1}{\Delta^2}\right)=15\times 20\log_{10}2\approx 90.31\ \mathrm{dB},\\
\mathrm{SQNR}_{\mathrm{sine}}&=10\log_{10}\!\left(\frac{A_{\mathrm{FS}}^2/2}{\Delta^2/12}\right)=10\log_{10}\!\left(\frac{6}{\Delta^2}\right)=\mathrm{DR}_{\mathrm{FS/LSB}}+10\log_{10}6\approx 98.09\ \mathrm{dB},\\
\mathrm{SQNR}_{\mathrm{sine}}-\mathrm{DR}_{\mathrm{FS/LSB}}&=10\log_{10}6\approx 7.78\ \mathrm{dB}.
\end{aligned}
$$

The first compares full scale to one LSB, whereas the second compares full-scale sine power $1/2$ to uniform quantization variance $\Delta^2/12$, leaving a constant ratio $(1/2)/(1/12)=6$ ($10\log_{10}6\approx 7.78\ \mathrm{dB}$) at any word length.

Power spectra, spatial covariances $\hat{\mathbf{R}}_{xx}=\sum_t\vec{x}_t\vec{x}_t^H$, and MVDR or WPE solves are sensitive to coarse quantization after squaring (see [§10.2.1](#sec-10-2-1), Fig. 107(b)). For a bin near $-42\ \mathrm{dBFS}$, `Q1.15` code $256$ represents $2^{-7}$. Squaring and storing in the same format represents $2^{-14}$ with code $256^2/32768=2$.

Weaker speech bins or quiet noise floors underflow to zero after squaring at exact thresholds. Under round-to-nearest-even ($\operatorname{rne}$), $|X|=128$ yields $128^2/2^{15}=0.5$, rounding to even $0$ at $20\log_{10}(128/32768)\approx\mathbf{-48.2\ \mathrm{dBFS}}$ (exact $-48.16\ \mathrm{dBFS}$), leaving spatial covariances singular. Under truncation, $181^2/2^{15}=32{,}761/32{,}768\approx 0.9998<1$ zeroes every $|X|\le 181$, shifting the cutoff up to $20\log_{10}(181/32768)\approx\mathbf{-45.2\ \mathrm{dBFS}}$ ($-45.16\ \mathrm{dBFS}$).

For a $512$-point fixed-point FFT, shifting right by one at all nine butterfly stages to prevent overflow applies a total scale of $2^{-9}$. The effect of rounding on small intermediate values depends on the input and implementation. For a constant input with code $256$, the DC branch computes $(256+256)/2=256$ exactly at every stage, and the other bins are zero, matching the normalized FFT.

To keep wide dynamic range at integer throughput, production DSP libraries (XMOS `lib_xcore_math`, ADI SHARC, Cadence HiFi) use **Block Floating-Point (BFP)**. As a decimal analogy, instead of attaching an individual exponent to each tiny measurement in $[0.00012,\ 0.00035,\ -0.00028]$, write one shared table header "$\times 10^{-5}$" and store compact integers $[12,\ 35,\ -28]$ with full precision.

In binary hardware, an entire block ($N$ spectral bins or an $M$-mic vector) shares **one integer exponent $e_{\mathrm{blk}}$** with $B_m$-bit signed mantissas $\vec{m}$, representing $\vec{x}=(\vec{m}/2^{B_m-1})\,2^{e_{\mathrm{blk}}}$ (or $e_{\mathrm{int}}=e_{\mathrm{blk}}-(B_m-1)$ for integer mantissas).

Before butterflies, outer products, or additions, BFP scans block `headroom` (redundant leading sign bits excluding the sign bit), subtracts operator guard bits $s_{\mathrm{guard}}$, shifts by $s=\mathrm{headroom}-s_{\mathrm{guard}}$, and updates $e_{\mathrm{blk}}\leftarrow e_{\mathrm{blk}}-s$.

Re-checking the peak-$256$ ($-42\ \mathrm{dBFS}$) `Q1.15` block: writing signed 16-bit `256` in binary as `0_000000_1_00000000` exposes $1$ required sign bit followed by $6$ redundant copies `000000` (`headroom = 6`). For single-value wide squaring ($s_{\mathrm{guard}}=0$), shifting left by $6$ strips the redundant zeros to yield `0_1_00000000_000000` ($16384$) with $e_{\mathrm{blk}}=-6$ (adding two such positive codes would reserve $1$ guard bit and shift by $5$).

Squaring after the shift yields mantissa $16384^2/32768=8192$ and shared exponent $2e_{\mathrm{blk}}=-12$. It reconstructs the same exact $2^{-14}$. The squared-output step for this block is $2^{-27}$, or $4096$ times finer than the $2^{-15}$ step of plain `Q1.15`. Input quantization still limits the information available.

Scarce snapshots or coherent interferers can leave the spatial covariance nearly rank deficient even when the arithmetic preserves squared values. Trace-proportional diagonal loading is an option when the mean diagonal power is positive. If silence yields a zero covariance, relative loading also vanishes. Skip the update and reuse the last valid weights or fall back to a fixed beamformer.

On the neural `INT8` side ([ONNX Runtime quantization guide](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)): **Dynamic PTQ** quantizes weights offline and computes activation scales per call online; **Static PTQ** freezes activation scales offline from a calibration corpus covering loud close-talk, low SNR, and silence for pure-integer NPUs, clipping whenever calibration coverage is incomplete.

For speech enhancement and complex-spectrum separation, naive per-tensor static `INT8` often degrades SI-SDR across wide spectral ranges. Production models therefore combine ① **per-channel symmetric weight quantization**, ② **Quantization-Aware Training (QAT)**, and ③ **`W8A16` mixed precision (`INT16` activations + `INT8` weights)** on phase-sensitive STFT entry layers, complex output heads, and streaming RNN/GRU state gates.

Before deploying onto edge silicon, freeze input shapes, chunk hops, ONNX opset versions, and quantization scales prior to profiling. Quantizing weights from `FP32` to `INT8` cuts static Flash footprint by $\approx 4\times$, yet **wall-clock inference does not speed up $4\times$ automatically**: realized speedup depends on hardware `INT8` dot-product instructions (ARM DotProd / AVX-VNNI), activation dequantization cost, and operator fusion. Weigh on-device, cloud, and hybrid splits across privacy, offline availability, wireless jitter, OTA updates, and battery draw.

#### Multiplication, Wide Accumulation, and Rounding in `Q1.15` [★★ Advanced]

Even inside nominal `Q1.15` inner products, differing **accumulator widths, rounding points, or tie rules** break bit-exactness or create small-signal deadzones. [`q15_quantize`](../codes/chapters/ch10/core/engineering.py) multiplies $[-1,1)$ floats by $2^{15}=32{,}768$, applies **round-to-nearest-even ($\operatorname{rne}$)**, and saturates ($\operatorname{sat}_{16}$) onto $[-32768,32767]$—encoding $-1$ exactly as $-32768$ while clamping $+1$ at $32767/32768\approx 0.9999695$ (explicitly rejecting complex inputs).

For `Q1.15` vectors $X_i,H_i\in[-32768,32767]$, multiplying two 16-bit signed numbers gives a 32-bit integer whose fractional bits sum to $15+15=30$, leaving $32-30=2$ upper bits ($1$ sign bit plus $1$ integer bit needed to hold $(-1)\times(-1)=+1$), so each product $X_i H_i$ sits naturally in `Q2.30`. [`q15_dot`](../codes/chapters/ch10/core/engineering.py) sums losslessly in 64-bit signed integers and rounds once at the end:

$$
\begin{aligned}
A&=\sum_i X_iH_i,\\
y_{\mathrm{real}}&=A/2^{30},\\
q&=\operatorname{rne}(A/2^{15}),\\
Y&=\operatorname{sat}_{16}(q).
\end{aligned}
\tag{10-19}
$$

Two boundary examples explain why wide accumulation matters: on quiet $X=[1,1], H=[16384,16384]$, wide summing yields $A=32{,}768$ and rounds to code $1$, whereas premature per-tap $\operatorname{rne}$ zeros both terms into a deadzone. At negative full scale $[-32768,-32768]$, summing just two products reaches $A=2^{31}$ and overflows 32-bit signed integers, whereas a 64-bit accumulator safely handles up to $N\le 2^{33}-1$ worst-case taps.

Two quick checks on Eq. (10-19):

- **Two-tap $0.5$ dot product**: $[16384,16384]\cdot[16384,16384]$ sums to $A=536{,}870{,}912$ ($0.5$ in `Q2.30`), dividing cleanly by $2^{15}$ to `16384`.
- **Negative full-scale saturation**: $[-32768]\cdot[-32768]$ yields $A=2^{30}$ ($+1.0$), $q=32768$, clamped by $\operatorname{sat}_{16}$ to `32767`.

When vectorizing via ARM Cortex-M / Neon SIMD, contiguous memory layout often matters more than peak MAC throughput. Check library rounding conventions too: [ARM CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP)'s fixed-point FIR likewise uses a 64-bit accumulator but truncates on right-shift `>> 15` instead of $\operatorname{rne}$, differing legitimately by up to $1\ \mathrm{LSB}$ (source file walkthrough in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md)). Test scalar and SIMD paths on impulses, full-scale saturation, and unaligned tail blocks.

<a name="sec-10-4-2"></a>

#### 10.4.2 Never Confuse MIPS, MAC/s, and Real-Time Factor (RTF)

Keep three compute metrics separate when sizing silicon and battery life:

- **Multiply-Accumulates per Second (MAC/s, MMAC/s)**: architecture-independent arithmetic count under a stated operator rule;
- **Millions of Instructions per Second (MIPS)**: depends strongly on ISA (complex MACs, SIMD width), caches, and compiler flags—never equate MIPS across architectures;
- **Real-Time Factor (RTF)**: wall-clock service time on target silicon divided by **newly advanced source audio duration**.

When streaming call $i$ advances by $H_i$ new samples at rate $f_s$ in serial service time $s_i$, incremental duration $T_i$, step load $\rho_i$, and cumulative RTF $\rho_{\mathrm{all}}$ satisfy

$$
\begin{aligned}
T_i&=H_i/f_s,\\
\rho_i&=s_i/T_i,\\
\rho_{\mathrm{all}}&=\frac{\sum_i s_i}{\sum_i T_i}\\
&=\frac{\sum_i T_i\rho_i}{\sum_i T_i}.
\end{aligned}
\tag{10-20}
$$

Follow four denominator rules for Eq. (10-20):

1. **Use hop duration for overlapping STFTs**: a $32\ \mathrm{ms}$-window, $8\ \mathrm{ms}$-hop STFT advances $T_i=8\ \mathrm{ms}$ per call, so a $4\ \mathrm{ms}$ call has $\mathrm{RTF}=0.5$ (not $0.125$).
2. **Do not multiply duration by channel count**: $60\ \mathrm{ms}$ captured synchronously across $M$ mics has denominator $60\ \mathrm{ms}$ (not $60M\ \mathrm{ms}$).
3. **Aggregate uneven utterances by total time over total duration**: $1\ \mathrm{ms}/10\ \mathrm{ms}$ plus $90\ \mathrm{ms}/100\ \mathrm{ms}$ yields $91/110\approx 0.8273$ (not the unweighted mean $0.5$).
4. **Exclude wrapper zero-padding**: zero samples appended to round up chunks and trimmed at output do not enter the denominator.

**Worked sizing budget: 4-mic, 16 kHz real-time front end (MMAC/s and SRAM).** To anchor these counting rules in numbers you can verify on scratch paper, consider a classical 4-mic front end at $f_s=16\ \mathrm{kHz}$, $N=512$ ($F=257$ bins), hop $H=128$ ($125\ \mathrm{frames/s}$), in `float32`/`complex64`. Using unified rules—$1$ complex MAC $=4$ real MACs, one $N$-point radix-2 real FFT $=1.25\,N\log_2 N$ real MACs, and $1\ \mathrm{KiB}=1024\ \mathrm{B}$—the per-stage budget is:

| Module | Configuration & Scratch-Paper Formula | Compute (MMAC/s) | SRAM (KiB) |
|---|---|---:|---:|
| STFT / iSTFT | $4$ analysis $+1$ synthesis ($5$ real $512$-pt FFTs + window): $5\times(5760+512)\times 125$; 4 input rings, 1 OLA ring, tables, scratch & 4-ch spectra | $3.92$ | $24.0$ |
| Linear Partitioned-Block Frequency-Domain Adaptive Filter (PBFDAF) AEC | $M=4$, $128\ \mathrm{ms}$ tail ($B=16$, $N_{\mathrm{aec}}=256$, $F_{\mathrm{aec}}=129$): $1$ ref FFT ($2560$) $+4$ mics $\times$ (filter/update + 2 error FFTs $=21{,}632$) $\times 125$; ref FDL $16.1$ + weights $64.5$ + bufs $5.5\ \mathrm{KiB}$ | $11.14$ | $86.1$ |
| MVDR / GEV Beamformer | $M=4, F=257$, per-frame apply ($4$) + 2 upper-tri Hermitian SCM updates ($40$) + $4\times 4$ solve ($60$) $=104$ cMAC/bin: $(104\times 257\times 4)\times 125$; 2 compact Hermitian SCMs ($2\times 64\times 257\ \mathrm{B}=32.1\ \mathrm{KiB}$) + weights & steering $16.1\ \mathrm{KiB}$ | $13.36$ | $48.2$ |
| Single-Ch Post-Filter | RES/NLP + MCRA/LSA ($24$ rMAC/bin $\times 257$) + time-domain AGC ($4\times 128$), total $6680\times 125$; 8 float spectral states $8.0$ + $4\ \mathrm{ms}$ lookahead $0.25\ \mathrm{KiB}$ | $0.84$ | $8.3$ |
| **Frontend Total** | Classical 4-mic pipeline (updating beamformer solves every $4$ frames drops total to $\approx 23.5\ \mathrm{MMAC/s}$) | **$29.26$** | **$166.6$** |

Two structural takeaways stand out from the item-by-item tally:

1. **Per-stage compute breakdown**: Each 512-point real FFT costs $1.25\times 512\times 9=5760$ real MACs plus $512$ window multiplies, giving $3.92\ \mathrm{MMAC/s}$ across 5 paths at $125\ \mathrm{frames/s}$. In linear PBFDAF AEC, each 256-point real FFT costs $1.25\times 256\times 8=2560$ real MACs, and each mic performs $16$-partition filtering ($16\times 129\times 4=8256$) plus $16$-partition weight update ($8256$) plus $2$ error/constraint FFTs ($5120$) for $21{,}632$ real MACs, giving $(2560+4\times 21{,}632)\times 125\approx 11.14\ \mathrm{MMAC/s}$. Linear AEC ($11.14\ \mathrm{MMAC/s}$, $86.1\ \mathrm{KiB}$) and per-frame MVDR/GEV ($13.36\ \mathrm{MMAC/s}$, $48.2\ \mathrm{KiB}$) take over $80\%$ of compute and RAM while the single-channel post-filter stays under $3\%$ ($0.84\ \mathrm{MMAC/s}$), totaling **$29.26\ \mathrm{MMAC/s}$** and **$166.6\ \mathrm{KiB}$**.
2. **Hermitian packing and neural add-ons**: Compact Hermitian storage ($4$ real diagonals $+6$ complex off-diagonals $=64\ \mathrm{B}$ per $4\times 4$ matrix) halves SCM RAM from $64.3$ to $32.1\ \mathrm{KiB}$. Swapping the classical post-filter for a lightweight neural model (e.g., a 64-unit 2-layer GRU) adds $5\text{--}15\ \mathrm{MMAC/s}$ and $40\text{--}120\ \mathrm{KiB}$ of tensor arena. Under locked clocks on hardware, add measured **worst-case frame time, cumulative RTF, stack/arena peak RAM, and mean/peak power**.

To test the $4\times$ window-length RTF trap and stage-by-stage latency waterfalls interactively, open the [Pipeline & Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en), switch the window length $N$ and hop $H$ dropdown selectors, and drag the per-frame compute-time slider to observe deadline warnings live.

On battery-powered devices (TWS earbuds, smart glasses, doorbells), compute maps into Watt-hours. For nominal voltage $V$ ($\mathrm{V}$), capacity $C_{\mathrm{Ah}}$ ($\mathrm{Ah}$), and nominal energy $E=VC_{\mathrm{Ah}}$ ($\mathrm{Wh}$), runtime $t$ ($\mathrm{h}$) is

$$
t\approx\frac{E\,\eta}{P_{\text{avg}}}.
\tag{10-21}
$$

Keep measurement taps consistent: if $P_{\text{avg}}$ is measured at the load rails after Power Management IC (PMIC) / DC-DC regulators, $\eta\in(0,1)$ combines usable capacity, regulator efficiency, and derating; if measured across battery terminals, regulator loss is already inside $P_{\text{avg}}$ and should not be counted twice. Always pair $\mathrm{mAh}$ with voltage $V$.

This energy ledger explains why battery far-field devices rely on a **Two-Stage Cascaded Wake-Up Architecture**. Suppose 4-mic capture, AEC, beamforming, and ASR on the main AP draw $P_{\mathrm{active}}=180\ \mathrm{mW}$; on a $0.2\ \mathrm{Wh}$ ($3.7\ \mathrm{V}, 54\ \mathrm{mAh}$) wearable battery ($\eta=0.85$, $170\ \mathrm{mWh}$ usable), keeping the full pipeline active drains the battery in under $1\ \mathrm{h}$ ($0.94\ \mathrm{h}$). Two-stage wake-up splits hardware into two domains:

1. **Stage-1 Always-On Island**: Powers down the AP and three mics, running lightweight VAD + tiny Stage-1 KWS plus a $500\text{--}800\ \mathrm{ms}$ SRAM pre-roll buffer on a microwatt DSP/MCU at $P_{\mathrm{aon}}=1.5\ \mathrm{mW}$;
2. **Stage-2 On-Demand Verification & Interaction Domain**: Only when Stage 1 detects a candidate wake phrase does an interrupt wake the AP and all mics, flushing the SRAM pre-roll into Stage-2 KWS for verification before handing off to beamforming and ASR.

At a $d=2\%$ daily active duty cycle ($\approx 28.8\ \mathrm{min/day}$, with $P_{\mathrm{active}}$ as incremental active draw), average power drops to

$$
\begin{aligned}
P_{\mathrm{avg}}&=P_{\mathrm{aon}}+d\cdot P_{\mathrm{active}}\\
&=1.5+0.02\times 180=5.1\ \mathrm{mW},
\end{aligned}
\tag{10-22}
$$

over $35\times$ lower than running always on. Yet Stage-1 false triggers govern battery life directly: pushing duty cycle to $d=10\%$ raises average power to $19.5\ \mathrm{mW}$, cutting standby runtime by nearly three quarters; during loud self-playback, an active AEC wake path is also required for barge-in.

<a name="sec-10-4-3"></a>

#### 10.4.3 Unifying Throughput, Queuing Latency, Peak RAM, and Battery Runtime in One Ledger

Average $\mathrm{RTF}<1$ often hides deadline misses caused by compute spikes. Our six-frame serial queue example (Exercise [E10-14](#e10-14)) unifies throughput, tail latency, RAM, and battery life: 4-channel $16\ \mathrm{kHz}$ `float32` delivers $160$-sample ($10\ \mathrm{ms}$) blocks every $10\ \mathrm{ms}$ to a non-preemptive worker with service times $[4,4,25,4,4,4]\ \mathrm{ms}$ (Frame 2 simulates a matrix-solve or cache-miss spike), total capacity $3$ frames (including executing frame), and a $10\ \mathrm{ms}$ relative deadline:

| Frame Index | Arrival (ms) | Start (ms) | Finish (ms) | Response (ms) | Misses 10 ms Deadline? |
|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 4 | 4 | No |
| 1 | 10 | 10 | 14 | 4 | No |
| 2 | 20 | 20 | 45 | 25 | Yes |
| 3 | 30 | 45 | 49 | 19 | Yes |
| 4 | 40 | 49 | 53 | 13 | Yes |
| 5 | 50 | 53 | 57 | 7 | No |

For admitted frame $i$ with arrival $a_i$, start $b_i$, completion $c_i$, and service time $s_i$, non-preemptive FIFO recursion gives

$$
\begin{aligned}
b_i&=\max(a_i,c_{i-1}),\\
c_i&=b_i+s_i,\\
w_i&=b_i-a_i,\\
\ell_i&=c_i-a_i.
\end{aligned}
\tag{10-23}
$$

with queue wait $w_i$ and response time $\ell_i$. Frame 2 runs until $45\ \mathrm{ms}$, stalling Frames 3 ($\ell_3=19\ \mathrm{ms}$) and 4 ($\ell_4=13\ \mathrm{ms}$) before Frame 5 drains the backlog ($\ell_5=7\ \mathrm{ms}$). Three system lessons stand out:

1. **Throughput passes while deadlines fail**: Total service $45\ \mathrm{ms}$ over $60\ \mathrm{ms}$ source audio gives $\mathrm{RTF}=0.75<1$, yet **3 of 6 frames miss the $10\ \mathrm{ms}$ deadline** (peak $25\ \mathrm{ms}$). At $t=40\ \mathrm{ms}$, in-flight frames hit capacity $3$; a deeper queue avoids drops without fixing missed deadlines. Likewise, under non-preemptive fixed-priority scheduling at $U=0.35$, a $15\ \mathrm{ms}$ low-priority job stalls a $10\ \mathrm{ms}$ audio frame to $16\ \mathrm{ms}$ (worst-case supremum $17\ \mathrm{ms}$; Fig. 160(b) and Exercise [E10-23](#e10-23)).
2. **Concurrent live-buffer peak RAM**: With static states $400$, $200$, and $60\ \mathrm{KiB}$ for AEC, WPE, and beamforming plus $2.5\ \mathrm{KiB}$ per block ($4\times 160\times 4\ \mathrm{B}$), $3$ in-flight blocks add $7.5\ \mathrm{KiB}$ for $667.5\ \mathrm{KiB}$ peak. Generally, for static RAM $M_0$ and live dynamic buffers $\mathcal{A}(t)$ at instant $t$:

    $$
    \begin{aligned}
    m(t)&=\sum_{j\in\mathcal A(t)}m_j,\\
    M_{\mathrm{peak}}&=M_0+\max_t m(t).
    \end{aligned}
    \tag{10-24}
    $$

    Serial stages reusing a scratchpad take $\max$, while concurrent stages sum: with $512\ \mathrm{KiB}$ static state, $7.5\ \mathrm{KiB}$ in-flight blocks, and $128/96\ \mathrm{KiB}$ scratchpads, serial reuse peaks at $647.5\ \mathrm{KiB}$ versus $743.5\ \mathrm{KiB}$ concurrently.

3. **Passing battery life never excuses clicks**: At $75\%$ busy ($1.2\ \mathrm{W}$) and $25\%$ idle ($0.2\ \mathrm{W}$), $P_{\mathrm{avg}}=0.95\ \mathrm{W}$; on a $3.7\ \mathrm{V}, 2\ \mathrm{Ah}$ ($7.4\ \mathrm{Wh}$) battery at $\eta=0.8$, Eq. (10-21) yields $\approx 6.23\ \mathrm{h}$, yet the three deadline misses still cause audible glitches if the DAC expects $10\ \mathrm{ms}$ delivery.

![Figure 160: Real-time frame-hop deadlines, RTF miscalculation trap, and thread-scheduling Gantt chart](../figures_en/fig160_realtime_frame_rtf_gantt.png)

Figure 160 puts both real-time pitfalls side by side. In Panel (a), a $75\%$-overlap STFT with $10\ \mathrm{ms}$ hop shows true RTF of $0.80$ (light $8\ \mathrm{ms}$ frame) and $1.20$ (heavy $12\ \mathrm{ms}$ frame exceeding $1.0$); dividing by the $40\ \mathrm{ms}$ window length understates the heavy frame as $0.30$ and hides dropouts.

Panel (b) contrasts preemptive real-time threads (delivering A1 and A2 inside the $10\ \mathrm{ms}$ deadline) against non-preemptive scheduling where a $15\ \mathrm{ms}$ background job B stalls audio frame A1 to $16\ \mathrm{ms}$ and triggers an audio XRUN.

**Three runtime checks for edge neural inference engines.** When neural models run inside this budget, profile three runtime behaviors explicitly:

1. **Separate cold start from post-warm-up steady state**: First calls include deserialization, graph fusion, weight packing, and JIT allocation. Run several warm-up passes on fixed shapes before timing steady-state quantiles, and keep same-silicon rollback baselines across OTA updates.
2. **Bound multi-session thread contention and spin-wait draw**: Per the [ONNX Runtime threading guide](https://onnxruntime.ai/docs/performance/tune-performance/threading.html), `intra_op_num_threads` and `inter_op_num_threads` act independently; busy-spinning lowers single-model wake latency but starves real-time audio callbacks and spikes battery drain when VAD, separation, and ASR share few cores.
3. **Distinguish `.tflite` Flash size from runtime SRAM**: As documented in [TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro) memory management docs, static `tensor arena` SRAM must simultaneously hold persistent RNN states, live layer activations, and `im2col`/FFT scratchpads alongside stacks and audio ring buffers in Eq. (10-24).

<a name="sec-10-5"></a>

### 10.5 Evaluation Framework

No single score can represent an entire audio front end. Production acceptance suites should span task recognition accuracy, conversational listening quality, spatial continuity, real-time resource bounds, and long soak tests:

| Subsystem | Standard Metrics | What It Cannot Prove Alone |
|---|---|---|
| AEC | Echo Return Loss Enhancement (ERLE), double-talk recovery, subjective residual echo | High ERLE never proves near-end speech is undistorted |
| Localization | Angular error, miss rate, false-alarm rate, Root Mean Square Error (RMSE) | Single-source RMSE never proves multi-speaker tracking stability |
| Beamforming / Separation | Scale-Invariant Signal-to-Distortion Ratio ([SI-SDR](08_speech-separation.md#sec-8-5); Le Roux et al., 2019), leakage; multi-stream cpWER, ORC-WER, or sa-WER | Single objective scores miss perceptual artifacts or phonetic swaps (see Chapter 11 overlap table) |
| Speaker Diarization | Diarization Error Rate (DER), Jaccard Error Rate (JER) | Must lock boundary collar duration, overlap scoring flag, evaluation regions, and scorer version (overlap bound in [§15.4](15_target-extraction-diarization.md#sec-15-4)); accurate timestamps never prove clean audio |
| Speech Enhancement | Short-Time Objective Intelligibility (STOI; Taal et al., 2011), Extended STOI (ESTOI; Jensen & Taal, 2016), legacy Perceptual Evaluation of Speech Quality (PESQ), Perceptual Objective Listening Quality Analysis (POLQA), subjective listening | Objective predictors can mis-score novel neural artifacts |
| Source Tracking | Optimal Subpattern Assignment (OSPA), track completeness, track fragmentations, ID switches | Accurate set positions never guarantee identity continuity (OSPA $p,c$ in [§9.3.3](09_source-tracking.md#sec-9-3-3) Eq. (9-37)) |
| System Level | End-to-end latency, RTF, power draw, crashes / frame drops | Averages mask tail latency spikes and worst-case states |

In multi-speaker overlapped ASR, cpWER, ORC-WER, and sa-WER enforce distinct permutation and identity penalties (see [Chapter 11, §11.2](11_selection-guide.md#sec-11-2)) and should not be conflated as generic "multi-stream WER." Likewise, because classical OSPA matches unlabeled frame sets without tracking IDs across frames, pair it with track fragmentations and ID switches.

Watch two practical pitfalls whenever scoring beamformers or separators with **SI-SDR** ([Chapter 8, §8.5](08_speech-separation.md#sec-8-5), Eq. (8-25)). First, scale-invariant projection $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$ absorbs any nonzero gain or sign inversion, masking **loudness jumps and polarity flips** (for example, $-2\vec s$ still scores arbitrarily high). Second, single-scalar projection is highly sensitive to tiny $1\text{--}2$ sample propagation shifts or benign linear equalization; for multichannel reverberant front ends, use convolutive-invariant **CI-SDR** ([Chapter 8, §8.5](08_speech-separation.md#sec-8-5), Eq. (8-26)) or align bulk delays explicitly first.

For laboratory certification of full-duplex hands-free and denoising terminals, the ITU-T protocol suite closes single-metric loopholes:

1. **ITU-T P.340 (Hands-free duplex classification)**: Aggressive half-duplex RES/NLP that mutes the mic whenever far-end audio plays achieves $>50\ \mathrm{dB}$ single-talk ERLE while clipping user barge-in.

    The teaching example uses the historical tiers in [P.340 (05/2000), §8.1 Table 4 and §8.2](https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-P.340-200005-S!!PDF-E&type=items). The §7.1 reference method tracks output level through a speech-path switch with a $5\ \mathrm{ms}$ time constant. It compares the maximum at full activation with the minimum just after the switch.

    For hand calculation, Eq. (10-25) estimates attenuation using whole-segment RMS values. Use $(u_{\mathrm{S,st}},u_{\mathrm{R,st}})$ for single talk and $(u_{\mathrm{S,dt}},u_{\mathrm{R,dt}})$ for double talk. Averaging over a full segment can hide brief muting. For product acceptance, check the [applicable edition](https://www.itu.int/rec/T-REC-P.340/en) for test signals, measurement points, and analysis.

    $$
    \begin{aligned}
    A_{\mathrm{H,S,dt}}&=20\log_{10}(u_{\mathrm{S,st}}/u_{\mathrm{S,dt}}),\\
    A_{\mathrm{H,R,dt}}&=20\log_{10}(u_{\mathrm{R,st}}/u_{\mathrm{R,dt}}).
    \end{aligned}
    \tag{10-25}
    $$

    The exercise applies the historical Table 4 tiers to Eq. (10-25). The send limits for Types 1, 2a, 2b, and 2c are respectively $3$, $6$, $9$, and $12\ \mathrm{dB}$. The receive limits are $3$, $5$, $8$, and $10\ \mathrm{dB}$. A direction above its highest limit falls in Type 3. Exercise [E10-28](#e10-28) summarizes the two directions with the worse tier.

    Historical §8.2 separately categorizes double-talk Talker Echo Loudness Rating ($\mathrm{TELR}_{\mathrm{dt}}$), with lower boundaries of $37$, $33$, $27$, and $21\ \mathrm{dB}$ for Types 1, 2a, 2b, and 2c. Measure this echo performance separately. Single-talk ERLE or attenuation alone does not establish duplex performance. The exercise records insufficient evidence when this measurement is missing.

2. **ITU-T P.501 (Composite Source Signal, CSS)**: Natural speech varies frame by frame while white noise gets clamped by smart VADs. P.501's $350\ \mathrm{ms}$ **CSS** (distinct from Continuous Speech Separation in §10.1) cycle joins a $48.62\ \mathrm{ms}$ voiced harmonic segment (activating speech paths), a $200\ \mathrm{ms}$ deterministic-spectrum PN segment (for variance-free transfer-function measurement), and a $101.38\ \mathrm{ms}$ pause, alternating $180^\circ$ polarity to remove DC bias.

3. **ITU-T P.58 and P.57 (Standardized fixtures)**: **P.58** defines the Head and Torso Simulator (HATS) mouth directivity and pinna geometry; **P.57** defines artificial-ear couplers (Types 1–4.4) for in-ear, supra-aural, and circumaural devices, keeping lab measurements comparable.

4. **ITU-T P.835 and P.808 (3-D subjective listening and crowdsourcing)**: [ITU-T P.835 (07/2026)](https://www.itu.int/rec/T-REC-P.835-202607-I/en) has listeners score Speech (`SIG`), Background (`BAK`), and Overall (`OVRL`) across three passes to separate noise removal from speech damage. **ITU-T P.808** governs crowdsourced panels using **gold clips** (known lab scores) and spoken-instruction **trapping clips** (Exercise [E10-28](#e10-28)). Non-intrusive predictor standard [ITU-T P.566 (07/2026)](https://www.itu.int/rec/T-REC-P.566/en) serves only as an automated R&D screen and does not replace human P.835/P.808 release testing.

5. **Withdrawal of ITU-T P.862 (PESQ) and transition to P.863 (POLQA)**: ITU-T withdrew [P.862 (PESQ)](https://www.itu.int/rec/T-REC-P.862/en) on January 5, 2024, leaving [P.863 (POLQA)](https://www.itu.int/rec/T-REC-P.863/en) as the active full-reference speech-quality standard. Reserve PESQ strictly for reproducing legacy baselines, and report POLQA version and bandwidth mode for modern compliance.

#### Valid Inputs and Tap Points for Objective Quality Scorers

Daily regression relies on open-source intrusive and non-intrusive scorers; enterprise room certifications (Microsoft Teams Rooms, Zoom Rooms) additionally mandate Weighted Terminal Coupling Loss (`TCLw`), **ETSI TS 103 224** multi-speaker sound fields, and **ETSI TS 103 106 (`3QUEST`)** 3-D noisy speech quality (see [Chapter 11, §11.5.1](11_selection-guide.md#sec-11-5-1)). The table below summarizes mainstream objective scorers and their acceptance blind spots:

| Objective Scorer | Reference & Mechanism | Bandwidth Modes | Full-Device Acceptance Blind Spots & Required Pairings |
|---|---|---|---|
| POLQA (P.863) | Intrusive full-reference with time alignment; record version and mode | NB to FB | Quality score does not measure transport latency; pair with hardware timing |
| [ViSQOL v3](https://github.com/google/visqol) | Intrusive full-reference, neurogram patch similarity | $16$ or $48\ \mathrm{kHz}$ | Mono downmix misses binaural cues, latency, and block continuity |
| [`pystoi`](https://github.com/mpariente/pystoi) (STOI / ESTOI) | Intrusive short-time intelligibility correlation | $10\ \mathrm{kHz}$ internal | Fewer than $30$ active frames returns sentinel `1e-5`; all-zero inputs throw `AxisError` or return silent `0`/dither |
| [`DNSMOS`](https://github.com/microsoft/DNS-Challenge) (P.835) | Non-intrusive neural network (`SIG`/`BAK`/`OVRL`) | $16\ \mathrm{kHz}$ speech | Can reward generative phonetic hallucinations; pair with ASR WER |
| [`AECMOS`](https://github.com/microsoft/AEC-Challenge) | Non-intrusive echo and double-talk predictor | $16\ \mathrm{kHz}$ echo | Hardcoded challenge convergence skip and scenario slices; recalibrate windows on custom recordings |
| NISQA | Non-intrusive neural network, 4-D dimensions | WB communication | Sensitive to unseen codecs and far-field reverb; does not replace P.808 |
| UTMOS | Non-intrusive SSL speech-representation MOS predictor | $16\ \mathrm{kHz}$ general | Emphasizes naturalness rather than lexical accuracy; pair with ASR WER |
| SCOREQ (NeurIPS 2024) | No-reference & non-matching-reference triplet learning | $16\ \mathrm{kHz}$ cross-domain | Strong cross-corpus ranking, yet still needs echo/double-talk & P.808 checks |
| [Microsoft SigMOS (ICASSP 2024 release)](https://github.com/microsoft/SIG-Challenge/tree/main/ICASSP2024/sigmos) | Predicts seven score dimensions from labels related to the [ITU-T P.804 subjective method](https://www.itu.int/rec/T-REC-P.804/en) | $48\ \mathrm{kHz}$ communication speech | Screens for coloration, discontinuities and reverberation; validate predictions on unfamiliar conditions against listening tests |

Beyond script-level traps like `AECMOS` slice assumptions and `pystoi` silence sentinels, guard against **four universal blind spots**:

- **Internal alignment cannot replace timing checks**: POLQA and ViSQOL alignment can mask shifts depending on mode and search range. Measure a $300\ \mathrm{ms}$ queue delay directly via timestamps or loopback rather than inferring latency from MOS-LQO.
- **Mono downmixing erases spatial cues**: Tools such as ViSQOL downmix multichannel files to mono, missing beam pointing errors, track jumps, and binaural ITD/ILD distortion.
- **Blindness to generative phonetic hallucinations**: GAN, diffusion, or neural-codec enhancers at low SNR can score high `DNSMOS` while swapping consonants, worsening downstream ASR WER.
- **Per-file peak normalization destroys attenuation ratios**: Lower volume when auditioning and apply **one shared fixed linear gain** across reference, noisy, and enhanced clips; normalizing each file individually restores a $-20\ \mathrm{dB}$ suppressed echo back to full scale ([Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a name="sec-10-6"></a>

### 10.6 Datasets, Simulation, and Reproducibility

Public multichannel corpora are great for early benchmarking, but never replace recordings made through the target enclosure in real deployment rooms. Verify sample rate, 3-D coordinates, $T_{60}$ range, talker count, overlap ratio, reference acquisition, and licensing, and keep **physical rooms and speaker identities strictly disjoint** across train, validation, and test splits.

Products handling real user speech or voiceprints also need privacy governance from day one:

- Disclose collection purpose clearly with verifiable user consent and revocation;
- Segregate raw WAVs, ASR transcripts, enrolled **speaker embeddings** for TSE, and audio-free telemetry (voiceprint embeddings remain biometric identifiers even after WAVs are deleted);
- Enforce encryption in transit and at rest, least-privilege access, automated retention expiry, and PII scrubbing before exporting field failure clips.

#### Verifying Acoustic Energy Decay on Simulated Rooms

Always verify simulated acoustic parameters directly rather than trusting nominal inputs. Consider this [`pyroomacoustics 0.10.0`](https://pypi.org/project/pyroomacoustics/0.10.0/) Image Source Method (ISM) snippet:

~~~python
import pyroomacoustics as pra

room_dim = [6.0, 5.0, 3.0]
target_rt60 = 0.45
absorption, max_order = pra.inverse_sabine(target_rt60, room_dim)
room = pra.ShoeBox(
    room_dim,
    fs=16000,
    materials=pra.Material(absorption),
    max_order=max_order,
)
~~~

Passing `target_rt60 = 0.45` does not guarantee the resulting RIR has exact $0.45\ \mathrm{s}$ $T_{60}$: Sabine's equation is approximate and smaller `max_order` cuts off late reflections early. After generating discrete RIR $h[n]$ (length $L$, rate $f_s$), measure actual $\widehat{T}_{60}$ via [Schroeder's (1965) backward integration](https://labrosa.ee.columbia.edu/~dpwe/papers/Schro65-reverb.pdf):

$$
\begin{aligned}
E[n]&=\sum_{k=n}^{L-1}|h[k]|^2,\\
D[n]&=10\log_{10}\frac{E[n]}{E[0]},\\
D[n]&\approx a+b\frac{n}{f_s},\\
\widehat T_{60}&=-\frac{60}{b}\quad(b<0).
\end{aligned}
\tag{10-26}
$$

Here $E[n]$ sums remaining energy from $n$ to $L-1$, $D[n]$ is decibel decay relative to $E[0]$, least-squares regression along the linear decay region yields slope $b$ ($\mathrm{dB/s}$), and $-60/b$ extrapolates $\widehat{T}_{60}$ (dropping from $-5\ \mathrm{dB}$ at $0.1\ \mathrm{s}$ to $-25\ \mathrm{dB}$ at $0.3\ \mathrm{s}$ gives $b=-100\ \mathrm{dB/s}$ and $\widehat{T}_{60}=0.6\ \mathrm{s}$).

Avoid two classic traps in Eq. (10-26). First, truncating $L$ subtracts missing tail energy from every backward sum including $E[0]$, bending $D[n]$ sharply down near the end: keeping only $4$ points of $h[n]=2^{-n/2}$ underestimates $T_{60}$ by over $23\%$ (Exercise [E10-22](#e10-22)), and zero-padding afterward recovers nothing. Second, fit strictly after the direct-path step and before the noise floor or truncation cliff (e.g., $-5$ to $-25\ \mathrm{dB}$), logging target $T_{60}$, measured $\widehat{T}_{60}$, coordinates, seeds, and library version.

Placing §10.3.2's MCRA soft recursion and finite-tail RIR truncation side by side (Fig. 57) shows one shared statistical mechanism—**once a recursive gate or truncation edge leaves steady-state assumptions, local errors compound**:

![Figure 57: Acoustic statistical boundaries—noise-tracking gating and finite-tail truncation error](../figures_en/fig57_engineering_limits.png)

Reading both panels of Fig. 57 connects Exercises [E10-21](#e10-21)–[E10-22](#e10-22) (non-preemptive blocking now appears in §10.4.3 Fig. 160(b)): Panel (a) contrasts ungated constant-$\alpha_d$ drift ($4.904$), MCRA soft gating ($3.015$), and hard freeze; Panel (b) contrasts the infinite-tail straight line against the 4-point truncated dive.

<a name="sec-10-6-1"></a>

#### 10.6.1 Using Open-Source Production Codebases as Engineering References

Mature open-source projects provide concrete edge-case references across the stack: prototyping and real-time audio layers span WebRTC AEC3, PortAudio, `pyroomacoustics`, `nara-wpe`, and ONNX Runtime, while system and embedded layers cover Linux ALSA/PipeWire, `libsndfile`, streaming resamplers (`libsamplerate`, `libsoxr`, SpeexDSP), VAD/NS, DSP firmware (XMOS `lib_voice`, SOF), and MCU inference (CMSIS-NN, TFLite Micro). Each project covers only a specific slice of the pipeline—passing simulation or unit checks never substitutes for full-device benchmarking on target hardware.

When reusing upstream code, verify two recurring boundaries: silicon-tied or non-code licenses (for example, commercial use of [XMOS `lib_voice`](https://github.com/xmos/lib_voice) is restricted to XMOS chips, and permissive code licenses do not cover model weights or corpora) and low-level I/O counting plus EOF draining (in [`libsndfile`](https://libsndfile.github.io/libsndfile/api.html), `sf_readf_*` counts multichannel frames while `sf_read_*` counts flattened scalar items). The full eight-layer source map, pinned revisions, and per-interface reproduction audits live in the [Industrial Deployment Research Notes](../codes/chapters/ch00/research_en/03_industrial_deployment.md), [Source Reproduction Manual](../codes/chapters/ch00/research_en/04_source_reproduction.md), and the [upstream lock index](../codes/chapters/ch00/SOURCES.lock.json).

<a name="sec-10-7"></a>

### 10.7 Staged Integration and Production Acceptance

Avoid turning on every module at once and tuning blindly; bring up and sign off stage by stage along causal dependencies:

| Bring-Up Stage | Verification Checkpoints | How Acceptance Thresholds Are Set |
|---|---|---|
| Capture | Channel map, timestamps, clipping, drops, EIN floor, SRO | Component specs, max session duration, downstream phase budget |
| AEC | Reference alignment, tail span, single-talk ERLE, double-talk duplex, path-change recovery | Separate ERLE, near-end distortion (P.340), and re-convergence time across playback modes |
| WPE | Late-reverb decay reduction, direct-path preservation, long-run numerical stability | A/B comparison vs. WPE-bypassed at target room $T_{60}$ and distances |
| Localization / Tracking | Angular quantiles, miss/FA, cardinality, ID switches, track fragmentations | Angular coverage zones, crossing walks, visual/speaker occlusions |
| Beamforming / Separation | Target distortionless response, interference nulling, calibration mismatch robustness, crosstalk | Task WER + P.835 `SIG`/`BAK`/`OVRL`, never SI-SDR alone |
| NS / AGC | Residual noise, speech muffling, gain pumping, true-peak clipping | Sweep noise types and $-55\text{ to }-5\ \mathrm{dBFS}$ input levels + P.835 listening |
| KWS / ASR | FRR at fixed FA/h, WER/CER, onset/offset clipping | Target languages, distances, SNR/SIR, and playback barge-in |
| Full System | Critical-path latency quantiles, RTF, peak RAM, mean/peak power, 72-h soak stability | Target production silicon, release build, worst-case concurrent load |

Bind every PRD requirement to **acoustic condition, statistical quantile, and sample size**. Writing "DOA error $<5^\circ$" alone is underspecified; write *"At $T_{60}=0.5\ \mathrm{s}$, $3\ \mathrm{m}$ range, $12$ uniform azimuths, and $10\ \mathrm{dB}$ fan-noise SNR across $500$ utterances, active-frame absolute azimuth error satisfies $\mathrm{p90}<5^\circ$."*

In deployed fleets where privacy and bandwidth forbid uploading user audio, structured telemetry is essential for field triage. The companion [telemetry schema definition](../codes/chapters/ch10/engineering/telemetry_schema.json) specifies a zero-PII, audio-free diagnostic field set:

| Field Group | Units and Counting Semantics |
|---|---|
| `timestamp_ns`, `frame_index` | Monotonic capture clock domain; timestamp marks first sample of frame, *not* wall-clock time |
| `sample_rate_hz`, `vad_active` | Nominal sample rate ($\mathrm{Hz}$) and post-hysteresis/hangover VAD state; log measured rate and decision-ready time separately |
| `queue_depth` | Waiting frames in queue at publish instant, **excluding** any frame currently executing |
| `xrun_count`, `dropped_samples` | Cumulative since stream start; `dropped_samples` counts multichannel *time samples* (not flattened items), and **must be `null` (never `0`)** whenever exact lost count is unknown |
| `known_dropped_samples` | Optional nonnegative integer of confirmed lost samples; neither implies unknown portion is $0$ nor replaces `xrun_count` |
| `clipping_fraction` | Fraction of clipped scalar samples across all channels in this frame |
| `sro_ppm` | Estimated SRO over configured window relative to designated reference clock |
| `rtf` | Cumulative service time / cumulative newly advanced source audio over reporting window; overlapping window samples never double-counted |
| `frame_service_rtf` | Optional single-frame service time / newly advanced hop duration; named distinctly from cumulative `rtf` |
| `deadline_miss` | Boolean flag indicating whether this frame missed its real-time period deadline |
| `agc_gain`, `model_version` | Applied linear amplitude gain; immutable version string of ordered model pipeline |

Keep three telemetry rules tight: `queue_depth` excludes the executing frame ($3$ in-flight with $1$ executing gives `queue_depth = 2`); confirmed block drops count multichannel time samples ($10\ \mathrm{ms}$ at $16\ \mathrm{kHz}$ across 4 mics is `160`, not `640`), reporting `null` when unknown; windowed `rtf` sums service time and newly advanced duration separately per Eq. (10-20), separate from instantaneous `frame_service_rtf`.

Run systematic **fault injection** prior to release, logging injection point, duration, state transitions, and recovery time:

- Step playback reference delay to test AEC realignment and shadow-filter recovery;
- Attenuate or invert one mic to test white-noise-gain limits and bad-mic handling;
- Alternate integer drops with continuous SRO to verify `xrun` vs. drift separation;
- Inject CPU preemption bursts to verify queue alerts, tail bounds, and compute bypass;
- Inject `NaN`/`Inf` into neural outputs to verify safety guards reset filter state cleanly.

When debugging elusive multi-module regressions offline, **anchor AEC residuals, DOA states, and beamformer outputs onto one sample-index timeline**. For instance, construct a $16\ \mathrm{kHz}$ 3-mic recording stepping through far-end-only, near-end-only, and double-talk with a mid-double-talk playback gain step (cf. Chapter 6, [E06-26](06_aec.md#e06-26)), logging both capture sample index and publish-ready sample index.

At $16\ \mathrm{kHz}$, a DOA state captured at sample $3200$ ($200\ \mathrm{ms}$) and published at $3840$ ($240\ \mathrm{ms}$) is already $40\ \mathrm{ms}$ old; consumed at $4000$ ($250\ \mathrm{ms}$), its true age is $50\ \mathrm{ms}$, triggering wide-beam fallback if the validity limit is $45\ \mathrm{ms}$ (Chapter 9, Exercise [E09-08](09_source-tracking.md#e09-08)). Comparing oracle, causal-valid, and stale-expired DOA isolates tap mismatch, residual echo pull, and thread lag quickly.

Symptom-driven field triage guide:

| Observed Symptom | Check First | Check Second |
|---|---|---|
| Sudden residual echo spike during playback | Reference tap point, bulk delay jump, analog clipping, PGA step | FIR tap length and double-talk freeze logic |
| Muffled speech or missing consonants | NS over-suppression, WPE prediction delay too short, AGC pumping | Beam pointing error, mic port blockage, PDM droop |
| DOA slowly drifting over minutes | Independent clock domains, uncompensated SRO, silent sample drops | Thermal drift and enclosure mounting warp |
| Poor wake rate despite healthy ASR WER | KWS tap point, pre-roll buffer truncation, domain mismatch, threshold | Over-aggressive VAD clipping wake-word onset |
| Mean $\mathrm{RTF}<1$ with occasional clicks | Per-frame time spikes, scheduling jitter or non-preemptive stalls, and driver `xrun` flags such as capture overrun or playback underrun | Mean RTF under the same load, memory bandwidth contention, and thread spin-waits |

#### Known Faulty Microphones: Synchronously Subsetting Observations, Target Vectors, and Covariances

Dust, oil, moisture, finger occlusion, or ESD-damaged PDM lines are routine field realities. Before beamforming math, a live device must blindly diagnose *which* mic failed without an anechoic test source. Audio daemons cross-check four lightweight online monitors:

1. **Long-window log-RMS outlier detector**: Track multi-second $L_m(t)=10\log_{10}(\widehat{P}_m(t))$ against array median. All-zero streams require checking excitation and mute state before flagging digital faults; sustained $15\text{--}25\ \mathrm{dB}$ deficit above $3\ \mathrm{kHz}$ points to port blockage; a channel $>20\ \mathrm{dB}$ above median in quiet intervals points to preamp breakdown or wind rub.
2. **Clipping fraction and DC-offset monitor**: Track per-channel clipping rate and sliding mean $\widehat{\mu}_m$ to spot diaphragm pull-in or op-amp saturation after shock.
3. **Low-frequency inter-channel Magnitude-Squared Coherence (MSC) check**: On compact arrays, at low frequencies where $\kappa d=2\pi fd/c\ll 1$, estimate sample cross- and auto-PSDs across $K_{\mathrm{snap}}$ non-overlapping snapshots

    $$
    \widehat S_{mk}(f)=\frac{1}{K_{\mathrm{snap}}}\sum_{\ell=1}^{K_{\mathrm{snap}}}X_m(f,\ell)\,X_k^*(f,\ell),\qquad
    \widehat S_{mm}(f)=\frac{1}{K_{\mathrm{snap}}}\sum_{\ell=1}^{K_{\mathrm{snap}}}|X_m(f,\ell)|^2,
    $$

    and monitor neighboring-mic sample MSC:

    $$
    \gamma_{mk}^2(f)
    =\frac{\left|\widehat S_{mk}(f)\right|^2}
      {\widehat S_{mm}(f)\,\widehat S_{kk}(f)}.
    \tag{10-27}
    $$

    **Single-frame $K_{\mathrm{snap}}=1$ trap and high-dimensional geometry**: Eq. (10-27) requires averaging over multiple snapshots ($K_{\mathrm{snap}}\ge 2$, typically $16\text{--}32$ frames). On a single frame ($K_{\mathrm{snap}}=1$), $|X_m X_k^*|^2=|X_m|^2|X_k|^2$ cancels the denominator identically so $\gamma_{mk}^2(f)\equiv 1$ even for completely uncorrelated noise from a dead mic. Treating the $K_{\mathrm{snap}}$ complex bins of channels $m$ and $k$ as two vectors $\vec{x}_m,\vec{x}_k\in\mathbb{C}^{K_{\mathrm{snap}}}$, Eq. (10-27) is literally their squared cosine similarity $\cos^2\angle(\vec{x}_m,\vec{x}_k)$: low-frequency wavelengths vastly exceed mic spacing so healthy neighbors stay nearly collinear ($\gamma_{mk}^2\approx 1$; $\operatorname{sinc}^2(2fd/c)\approx 0.975$ in a 3-D diffuse field at $300\ \mathrm{Hz}, d=5\ \mathrm{cm}, c=343\ \mathrm{m/s}$), whereas uncorrelated fault noise is nearly orthogonal to its neighbor in high dimensions ($\cos^2\to 0$), with chance alignment shrinking exponentially as $K_{\mathrm{snap}}$ grows.

    **Null-hypothesis fault threshold**: Conversely, if a dead channel outputs uncorrelated noise ($H_0:\gamma^2=0$), estimating Eq. (10-27) from $K_{\mathrm{snap}}\ge 2$ non-overlapping iid zero-mean proper complex Gaussian (equal-variance uncorrelated real/imag) snapshots (uncentered) yields $\hat\gamma^2\sim\mathrm{Beta}(1,K_{\mathrm{snap}}-1)$ (Goodman, 1957; Carter, 1987), with upper tail

    $$
    \Pr(\hat\gamma^2>\tau\mid H_0)=(1-\tau)^{K_{\mathrm{snap}}-1}.
    $$

    When flagging faults at $\hat\gamma^2\le\tau$, this tail equals the **missed-fault probability** of an uncorrelated faulty channel slipping past threshold: $0.7^{19}\approx 1.1\times 10^{-3}$ for $K_{\mathrm{snap}}=20,\ \tau=0.3$. **Validity boundary**: this exact Beta law applies to complex interior bins with non-overlapping snapshots (not overlapped frames or real DC/Nyquist bins), healthy-channel false alarms require their nonzero coherence baseline, and low MSC should be corroborated with energy, clock, and active self-tests.

4. **Built-in loudspeaker playback self-test**: Speaker-equipped devices compare per-mic cross-correlation peaks and AEC main-tap energies during chimes or playback against factory baselines to spot transfer-path drift across channels.

Once a faulty mic is confirmed, avoid merely zeroing its input samples or zeroing its entry inside the old beamformer weight vector $\vec{w}$. Because $\vec{w}$ achieves $\vec{w}^H\vec{d}=1$ through balanced cross-channel cancellation, dropping one channel while leaving the remaining entries with their old opposing signs (such as $-1/2$ and $+1/2$ in the three-mic counterexample below) causes the surviving healthy channels to cancel each other out and erase target speech completely.

Instead, contract the beamformer synchronously onto the ordered healthy subset $\mathcal{I}$ ($K=|\mathcal{I}|\ge 1$). Build real selection matrix $\mathbf{S}\in\mathbb{R}^{K\times M}$ placing $1$ in the column of each healthy channel and $0$ elsewhere.

Under $\vec{x}=\vec{d}S+\vec{n}$ and $\mathbf{R}_{nn}=\mathbb{E}[\vec{n}\vec{n}^H]$, extract observations, target vector, and $K\times K$ Hermitian principal submatrix in identical order (principal submatrix positive-definiteness in [Chapter 0, §0.3](00_math-foundations.md#sec-0-3); subarray model in [Zhang et al., 2017](https://arxiv.org/pdf/1705.08255)):

$$
\begin{aligned}
\vec x_{\mathcal I}&=\mathbf S\vec x,\\
\vec d_{\mathcal I}&=\mathbf S\vec d,\\
\mathbf R_{nn,\mathcal I}&=\mathbf S\mathbf R_{nn}\mathbf S^\top.
\end{aligned}
\tag{10-28}
$$

Whenever $\mathbf{R}_{nn,\mathcal{I}}$ is positive-definite (or diagonally loaded) and $\vec{d}_{\mathcal{I}}\ne\vec{0}$, re-solve $K$-channel MVDR weights $\vec{w}_{\mathcal{I}}$:

$$
\begin{aligned}
\mathbf R_{nn,\mathcal I}\vec q_{\mathcal I}
 &=\vec d_{\mathcal I},\\
\vec w_{\mathcal I}
 &=\frac{\vec q_{\mathcal I}}{
 \vec d_{\mathcal I}^H\vec q_{\mathcal I}},\\
Y_{\mathcal I}&=\vec w_{\mathcal I}^H\vec x_{\mathcal I}.
\end{aligned}
\tag{10-29}
$$

Positive-definite $\mathbf{R}_{nn,\mathcal{I}}$ guarantees $\vec{d}_{\mathcal{I}}^H\vec{q}_{\mathcal{I}}>0$, restoring exact distortionless target response $\vec{w}_{\mathcal{I}}^H\vec{d}_{\mathcal{I}}=1$.

**Three-mic zero-target counterexample: hand solution and waveform proof.** Take target vector $\vec{d}=[1,1,1]^\top$ and normalized noise covariance $\mathbf{R}_{nn}=\mathbf{B}\mathbf{B}^\top$, where

$$
\mathbf{B}=\begin{bmatrix}1&0&0\\1&1&0\\0&1&1\end{bmatrix},\qquad
\mathbf{R}_{nn}=\mathbf{B}\mathbf{B}^\top=\begin{bmatrix}1&1&0\\1&2&1\\0&1&2\end{bmatrix}.
$$

Solve all three cases explicitly in four steps:

1. **Healthy 3-mic MVDR**: Solve $\mathbf{R}_{nn}\vec{q}=\vec{d}$ ($q_0+q_1=1$, $q_0+2q_1+q_2=1$, $q_1+2q_2=1$) to obtain $\vec{q}=[2,-1,1]^\top$ and $\vec{d}^\top\vec{q}=2$, giving optimal weights $\vec{w}=[1,\,-1/2,\,1/2]^\top$ (target gain $1$, normalized noise power $\vec{w}^\top\mathbf{R}_{nn}\vec{w}=0.5$).
2. **Channel 0 zeroed with stale weights**: Remaining effective weights on $\mathcal{I}=(1,2)$ are $\vec{w}_{\mathrm{old},\mathcal{I}}=[-1/2,\,1/2]^\top$; acting on $\vec{d}_{\mathcal{I}}=[1,1]^\top$, target gain plunges to $-1/2+1/2=\mathbf{0}$ (complete target self-cancellation!) while normalized noise power stays $0.5$.
3. **Recomputed 2-mic subarray MVDR via Eqs. (10-28)–(10-29)**: Extracting $\mathbf{R}_{nn,\mathcal{I}}=\begin{bmatrix}2&1\\1&2\end{bmatrix}$ and $\vec{d}_{\mathcal{I}}=[1,1]^\top$ yields $\vec{q}_{\mathcal{I}}=[1/3,\,1/3]^\top$ and $\vec{w}_{\mathcal{I}}=[1/2,\,1/2]^\top$, restoring unit target gain $\mathbf{1}$ with normalized noise power $1.5$.
4. **Total-error blind spot**: Our standalone audio suite ($16\ \mathrm{kHz}$, $32{,}000$ samples, gain $1$) synthesizes $\vec{x}[n]=\vec{d}s[n]+\mathbf{B}\vec{u}[n]$ from a $0.1$-amplitude $500\ \mathrm{Hz}$ target ($P_s=0.005$) and three equal-power orthogonal high-frequency noise tones, giving exact noise covariance $0.005\mathbf{R}_{nn}$ on `[2400, 29600)`. With target gain $g=\vec{w}^H\vec{d}$ and residual noise $n_y$, total error $e=y-s$ splits into

$$
\begin{aligned}
e&=(g-1)s+n_y,\\
P_e&=|g-1|^2P_s+P_{n_y}+C,\qquad
C=2\operatorname{Re}\mathbb{E}\bigl[(g-1)s\,n_y^*\bigr].
\end{aligned}
\tag{10-30}
$$

Inside the orthogonal window $C=0$, yielding the complete effective-weight and 16-bit PCM ledger below (exact integer sums in the [bad-mic audio manifest](../codes/chapters/ch10/channel_audio/MANIFEST.json); diagonal-loading extension in Exercise [E10-26](#e10-26)):

| Branch | Effective Weights $(w_0,w_1,w_2)$ | Target Gain $g$ | Target Distortion | Residual Noise | Actual PCM MSE / NMSE |
|---|---|---:|---:|---:|---:|
| Healthy Full Array | $(+1.0,\,-0.5,\,+0.5)$ | $1$ | $0$ | $0.0025$ | $0.002500$ / $0.5000$ |
| Faulty + Stale Weights | $(0,\,-0.5,\,+0.5)$ | $0$ | $0.0050$ | $0.0025$ | $0.007499$ / $1.4998$ |
| Faulty + Recomputed Subarray | $(0,\,+0.5,\,+0.5)$ | $1$ | $0$ | $0.0075$ | $0.007500$ / $1.5001$ |

The bottom two rows expose a sharp evaluation trap: stale weights ($0.0050$ target loss + $0.0025$ noise) and subarray recomputation ($0$ target loss + $0.0075$ noise) produce **nearly identical total MSE ($\approx 0.0075$) and NMSE ($\approx 1.50$)**. Overall waveform MSE alone cannot tell "noisy but clear speech" from "speech completely canceled."

**Practical extension: adding diagonal loading on the surviving subarray.** Surviving microphones are rarely symmetric in real housings. For symmetric $\vec d_{\mathcal I}=[1,1]^\top$, diagonal loading $\varepsilon=0.5$ leaves weights invariant at $[1/2,1/2]^\top$; once steering becomes asymmetric ($\vec d_{\mathcal I}=[1,0.5]^\top$), unloaded MVDR drops the weaker mic to $[1,0]^\top$ ($\mathrm{WNG}=1.00$), whereas $\varepsilon=0.5$ smoothly restores $[16/17,2/17]^\top$, raising $\mathrm{WNG}$ to $1.112$ ($+0.46\ \mathrm{dB}$) at only $+1.0\%$ extra output noise (worked steps in [E10-26](#e10-26)).

![Figure 73: Effective weights, target preservation, and waveforms after Channel 0 failure](../figures_en/fig73_channel_failure.png)

In Figure 73(a), after Channel 0 is zeroed, the original weights on Channels 1 and 2 remain $-0.5$ and $+0.5$. Recomputing the weights for the surviving subarray gives $+0.5$ on both channels. Panel (b) shows why NMSE alone cannot distinguish these outcomes: it is $1.50$ in both cases, while target preservation changes from $0.00$ to $1.00$. Panel (c) shows two cycles of the $500\ \mathrm{Hz}$ target over $4\ \mathrm{ms}$ using PCM samples from the synthetic WAV files. The target vanishes with the original weights (red dashed) and reappears in phase with the recomputed weights (green dash-dot).

Lower playback volume and audition the six companion WAVs:

- [Common target reference](../codes/chapters/ch10/channel_audio/channel_reference.wav)
- [Healthy 3-mic array input](../codes/chapters/ch10/channel_audio/channel_healthy_array.wav)
- [Channel-0-zeroed array input](../codes/chapters/ch10/channel_audio/channel_faulty_array.wav)
- [Healthy array output](../codes/chapters/ch10/channel_audio/channel_healthy_output.wav)
- [Faulty + stale weights output](../codes/chapters/ch10/channel_audio/channel_stale_output.wav)
- [Faulty + recomputed subarray output](../codes/chapters/ch10/channel_audio/channel_recomputed_output.wav)

Two software safeguards complete live subarray reconfiguration: first, bundle healthy index set $\mathcal{I}$, weights $\vec{w}_{\mathcal{I}}$, and WPE/GSS buffer shapes into **one versioned atomic snapshot** swapped cleanly at frame boundaries so audio threads never mix contracted inputs with stale weights.

Second, if target relative transfer functions were normalized to a reference mic that failed, distinguish keeping $\vec{d}_{\mathcal{I}}=\mathbf{S}\vec{d}$ (unchanged output target scale) from re-normalizing to a new healthy reference mic (shifted scale/phase). If all mics fail ($K=0$), raise a fault and enter safe mute or bypass.

<a name="sec-10-8"></a>

### 10.8 Exercises

This chapter provides $28$ reproducible engineering exercises (`E10-01`–`E10-28`) with all canonical IDs preserved in place. Work out intermediate quantities and physical units on paper first, then choose exercises by tier and verify via the matching scripts:

| Difficulty Tier | Exercise IDs | Core Engineering Skills | Verification Modules |
|---|---|---|---|
| **Tier 1: Core Foundations (15)** | `E10-01`–`E10-13`, `E10-15`, `E10-16` | Startup offset vs. SRO, VAD hysteresis/pre-roll, ring buffers, queue deadlines, `Q1.15` rounding, peak-protect AGC, frame bytes & mismatched hops, polarity inversion, time-constant scaling, mic position error, `xrun` jump bias, single-bin spectral subtraction | Cross-chapter engineering, single-bin spectral subtraction, tracking/time, and engineering-boundary suites |
| **Tier 2: Advanced & System Integration (13)** | `E10-14`, `E10-17`–`E10-28` | Coupled peak SRAM & battery runtime, full-duplex timestamps & variable callbacks, spectral-subtraction bias, downsampling aliasing, block AGC ducking, MCRA soft updates, RIR truncation, non-preemptive blocking, clock unidentifiability, 3-term noise mismatch, subarray MVDR & diagonal loading, PDM bit width & skew, P.340/P.808 screening | Cross-chapter engineering, engineering-boundary, and Chapter 10 experiment suites |

Run the verification entry points from the repository root:

- **E10-01–E10-12 and E10-14**: run the [cross-chapter engineering exercise suite](../codes/chapters/ch00/cross_chapter/exercises_engineering.py):

        .venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering

- **E10-13, E10-15, and E10-16–E10-17**: E10-13 runs the [single-bin spectral subtraction demo](../codes/chapters/ch10/spectral_subtraction_demo.py); E10-15 runs the [tracking and timing exercise suite](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py); E10-16–E10-17 run the [engineering-boundary exercise suite](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py).

- **E10-18–E10-28**: run the [Chapter 10 experiment suite](../codes/chapters/ch10/chapter10_experiments.py):

        .venv/bin/python -m codes.chapters.ch10.chapter10_experiments

<a id="e10-01"></a>

#### E10-01: Separating Startup Offset from SRO

At reference times $[0,10,20]\ \mathrm{s}$, measured relative delays are $[2,3,4]\ \mathrm{ms}$. Under §10.2.1 Eq. (10-5)'s first-order linear model, find initial intercept, relative SRO in $\mathrm{ppm}$, $600\ \mathrm{s}$ cumulative drift, and the `output / input` resampling ratio aligning the device to the reference clock.

**Solution**: Delay slope is $(4-2)\ \mathrm{ms}/20\ \mathrm{s}=10^{-4}\ \mathrm{s/s}$ ($100\ \mathrm{ppm}$ first-order SRO) with fixed startup intercept $2\ \mathrm{ms}$.

Pure rate drift over $600\ \mathrm{s}$ accumulates $10^{-4}\times 600=0.06\ \mathrm{s}=60\ \mathrm{ms}$ (excluding the $2\ \mathrm{ms}$ startup offset). Aligning the fast device requires `output / input` ratio $1/(1+10^{-4})=1/1.0001\approx 0.99990001$. On real recordings with jitter and `xrun` jumps, use multi-window regression with step-residual screening.

<a id="e10-02"></a>

#### E10-02: VAD Hysteresis and Two-Frame Hangover

At $160$-sample frames ($16\ \mathrm{kHz}$), onset/offset energy thresholds $0.08/0.03$ (mean-square energy per Eq. (10-16)), `hangover_frames = 2`, starting inactive, six consecutive frame mean-square energies are $[0,0.09,0.04,0,0,0]$. List the six active flags and hangover duration in $\mathrm{ms}$.

**Solution**: Output flags are `[False, True, True, True, True, False]`. Frame 1 ($0$) stays inactive; Frame 2 ($0.09>0.08$) triggers active and loads hangover $=2$; Frame 3 ($0.04>0.03$) stays above the continue threshold, keeping hangover at $2$.

Frames 4–5 ($0$) burn the two hangover counts while keeping `True`, and Frame 6 closes to `False`. At $160/16000=10\ \mathrm{ms/frame}$, $2$ hangover frames span $20\ \mathrm{ms}$; word onsets still require a separate pre-roll buffer.

<a id="e10-03"></a>

#### E10-03: What Remains When a Ring Buffer Overflows?

A $4$-sample ring buffer writes $[1,2,3]$ then $[4,5]$ without intervening reads under "drop oldest unread" semantics. Find the read-out sequence, dropped count, and required downstream FIR handling.

**Solution**: Writing $5$ samples into capacity $4$ overwrites oldest sample $1$, reading out $[2,3,4,5]$ with `dropped = 1`. Because dropped samples create a physical time gap relative to older samples inside FIR delay lines, adaptive weights should not continue updating as if the stream were contiguous; propagate the drop event and resync timestamp to AEC/WPE to realign taps, zero-fill, or reset state.

<a id="e10-04"></a>

#### E10-04: Mean Load Is Under 1.0—Why Are Frames Still Dropped?

Six non-overlapping $10\ \mathrm{ms}$ blocks arrive every $10\ \mathrm{ms}$ ($60\ \mathrm{ms}$ source audio) with service times $[2,18,18,2,2,2]\ \mathrm{ms}$ on a non-preemptive worker of total capacity $2$ frames (including executing frame), dropping arrivals when full ($10\ \mathrm{ms}$ relative deadline). Trace admission, completion, misses, and drops.

**Solution**:

| Frame Index (0-based) | Arrival (ms) | Start (ms) | Finish (ms) | Outcome |
|---|---:|---:|---:|---|
| 0 | 0 | 0 | 2 | On time |
| 1 | 10 | 10 | 28 | Deadline miss |
| 2 | 20 | 28 | 46 | Deadline miss |
| 3 | 30 | 46 | 48 | Deadline miss |
| 4 | 40 | — | — | Queue full, dropped |
| 5 | 50 | 50 | 52 | On time |

Planned workload ratio is $44/60\approx 0.733<1$, yet back-to-back $18\ \mathrm{ms}$ spikes on Frames 1–2 cause **3 deadline misses** (Frames 1–3; peak wait $16\ \mathrm{ms}$). At $t=40\ \mathrm{ms}$, Frame 2 is running while Frame 3 waits (hitting capacity $2$), dropping Frame 4. Report offered load ($44/60$) alongside drops rather than reporting executed $42/60$.

<a id="e10-05"></a>

#### E10-05: Rounding Halfway Quantization Levels in `Q1.15`

Encode $[-1,-0.5/32768,0.5/32768,1.5/32768,1]$ into signed `Q1.15` under round-to-nearest-even and 16-bit signed saturation.

**Solution**: Scaling by $32768$ gives $[-32768,-0.5,0.5,1.5,32768]$. Round-to-nearest-even maps ties $\pm 0.5\to 0$ and $1.5\to 2$.

Applying $[-32768,32767]$ signed saturation clamps $+32768\to 32767$, yielding `[-32768, 0, 0, 2, 32767]`. Floor truncation differs by $1\ \mathrm{LSB}$ on halfway ties.

<a id="e10-06"></a>

#### E10-06: Peak Protection Versus Target Level Riding

With `PeakProtectAGC` initial gain $1$, target peak $p_\star=0.8$, max gain $g_{\max}=4$, and attack/release $\alpha=0.5$, feed $[-0.2,0.2]$ followed by $[-2,2]$ through Eq. (10-17).

**Solution**: Block 1 ($p_1=0.2$) has $g_1^\star=\min(4,0.8/0.2)=4$ and $\widetilde{g}_1=0.5(1)+0.5(4)=2.5<1/0.2=5$, applying $g_1=2.5$ for output peak $0.5$.

Block 2 ($p_2=2$) has $g_2^\star=\min(4,0.8/2)=0.4$ and $\widetilde{g}_2=0.5(2.5)+0.5(0.4)=1.45$. Here the safety cap $1/p_2=0.5$ steps in immediately to clamp $g_2=\min(1.45,0.5,4)=0.5$ and cap output peak at exact $1.0$; transient limiting guards the ceiling while slow smoothing approaches target $0.8$.

<a id="e10-07"></a>

#### E10-07: How Many Bytes Are in One Audio Callback Block?

A $16\ \mathrm{kHz}$, $4$-channel interleaved `PCM16` stream delivers $160$ time frames per callback. Excluding headers, find scalar item count, byte size, physical duration, and $1\ \mathrm{s}$ byte throughput.

**Solution**: Each multichannel frame holds $4$ mic samples, giving $160\times 4=640$ scalar items and $640\times 2=1280\ \mathrm{B}$ per block.

Physical duration divides *time frames* by sample rate: $160/16000=10\ \mathrm{ms}$ (not $640/16000=40\ \mathrm{ms}$), and $1\ \mathrm{s}$ totals $16000\times 4\times 2=128{,}000\ \mathrm{B}$. Keep "time frames" distinct from "scalar items" when wiring PortAudio `frameCount` or `libsndfile`.

<a id="e10-08"></a>

#### E10-08: Do Mismatched Block Sizes Have to Wait for Their Least Common Multiple?

Starting at $t=0$, $160$ samples arrive every $10\ \mathrm{ms}$. Two independent parallel consumers require $240$-sample and $512$-sample blocks respectively, firing immediately whenever enough samples accumulate (zero compute time). Find first-fire times, total calls over $480\ \mathrm{ms}$, and ending remainders.

**Solution**: Tracking half-open sample intervals, the $240$-sample consumer has $160$ at $10\ \mathrm{ms}$, reaches $320$ at $20\ \mathrm{ms}$ to fire first on `[0, 240)` (remainder $80$), and reaches $240$ at $30\ \mathrm{ms}$ to fire `[240, 480)` (remainder $0$).

The $512$-sample consumer reaches $480$ at $30\ \mathrm{ms}$ and $640$ at $40\ \mathrm{ms}$ to fire first on `[0, 512)` (remainder $128$). Over $480\ \mathrm{ms}$ ($48\times 160=7680$ samples), they complete $7680/240=32$ and $7680/512=15$ calls with zero ending remainders. The LCM sets when remainders re-align to zero, while startup wait depends only on filling the first block ($20\ \mathrm{ms}$ and $40\ \mathrm{ms}$).

<a id="e10-09"></a>

#### E10-09: Can Averaging Fix an Inverted Microphone Polarity?

Two delay-aligned noiseless mics receive $s$ and $0.9s$ from broadside. Compare normal in-phase averaging against inverted polarity on mic 2.

**Solution**: In-phase average is $(s+0.9s)/2=0.95s$; inverted polarity drops output to $(s-0.9s)/2=0.05s$—a $20\log_{10}(0.05/0.95)\approx -25.575\ \mathrm{dB}$ target loss (or complete zero cancellation if gains match). Factory polarity checks should evaluate fixed-gain target band power without per-file peak normalization (listening demo in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a id="e10-10"></a>

#### E10-10: Why Can't Dimensionless Smoothing Factors Be Copied Across Different Hop Sizes?

For constant target $g_\star$ without limiting and physical time constant $\tau_g=100\ \mathrm{ms}$ under Eq. (10-18), find one-step $\alpha_g$ at update periods $\Delta t=10\ \mathrm{ms}$ and $\Delta t=32\ \mathrm{ms}$, verifying identical remaining error fraction at $320\ \mathrm{ms}$.

**Solution**: Under Eq. (10-18), each step multiplies residual error by $1-\alpha_g=e^{-\Delta t/\tau_g}$, so $k$ steps leave $e^{-k\Delta t/\tau_g}$. At $\tau_g=100\ \mathrm{ms}$, $\Delta t=10\ \mathrm{ms}$ gives $\alpha_g=1-e^{-0.1}\approx 0.095163$ and $\Delta t=32\ \mathrm{ms}$ gives $\alpha_g=1-e^{-0.32}\approx 0.273851$.

At $320\ \mathrm{ms}$ ($32$ steps vs. $10$ steps), both leave exact $e^{-3.2}\approx 0.040762$ ($\approx 4.08\%$) residual error. Copying $0.095163$ blindly onto a $32\ \mathrm{ms}$ hop stretches effective $\tau_g$ to $320\ \mathrm{ms}$.

<a id="e10-11"></a>

#### E10-11: Why Do Equal-Magnitude Mic Position Errors Produce Different Phase Errors?

At $f=4\ \mathrm{kHz}$, $c=343\ \mathrm{m/s}$, and far-field source along $\vec{u}=[1,0,0]^\top$, evaluate Eq. (10-10) for $0.5\ \mathrm{mm}$ displacements $\Delta\vec{r}_1=[0.0005,0,0]^\top\ \mathrm{m}$ and $\Delta\vec{r}_2=[0,0.0005,0]^\top\ \mathrm{m}$.

**Solution**: Collinear $\Delta\vec{r}_1^\top\vec{u}=0.0005\ \mathrm{m}$ ($f\Delta r_1=2\ \mathrm{m/s}$) gives $360^\circ\times 2/343\approx 2.099^\circ$; orthogonal $\Delta\vec{r}_2^\top\vec{u}=0$ gives exact $0^\circ$ far-field phase error. Mechanical tolerance radius sets the omnidirectional worst-case envelope, modulated by direction cosine.

<a id="e10-12"></a>

#### E10-12: What Happens When a Single Buffer-Drop Jump Is Fitted as Linear SRO?

At $T=[0,1,2,3,4,5]\ \mathrm{s}$, delays read $[0,0.1,0.2,1.3,1.4,1.5]\ \mathrm{ms}$: true SRO is $100\ \mathrm{ppm}$ ($0.1\ \mathrm{ms/s}$), plus a $+1\ \mathrm{ms}$ `xrun` jump just before $t=3\ \mathrm{s}$. Compare naive 6-point OLS against jump-compensated regression under §10.2.1 Eq. (10-6).

**Solution**: Naive 6-point OLS ($\bar{T}=2.5\ \mathrm{s}, \bar{d}=0.75\ \mathrm{ms}, \sum(T_i-\bar{T})^2=17.5\ \mathrm{s}^2$, cross-sum $6.25\ \mathrm{ms\cdot s}$) reports biased slope $6.25/17.5\approx 0.357143\ \mathrm{ms/s}$ (**$357.14\ \mathrm{ppm}$**) and distorted intercept $-0.1429\ \mathrm{ms}$.

Detecting and subtracting the $1\ \mathrm{ms}$ step at $3\ \mathrm{s}$ restores $[0,0.1,0.2,0.3,0.4,0.5]\ \mathrm{ms}$, recovering exact $100\ \mathrm{ppm}$ and $0\ \mathrm{ms}$ intercept.

<a id="e10-13"></a>

#### E10-13: Power Spectral Subtraction and Spectral Floor

Noise-only bin value $2$, subsequent noisy bins $3$ and $1$, $\alpha=1, \beta=0.04$ in Eq. (10-12): find $D$, output powers/magnitudes, $\beta=0$ behavior on frame 2, $Y=0$ rule, and contrast with MMSE-STSA.

**Solution**: $D=|2|^2=4$; noisy powers $9, 1$ subtract to $5, -3$, floored against $0.36, 0.04$ to $\widehat{P}=5, 0.04$ and magnitudes $\sqrt{5}\approx 2.2361, 0.2$ (the companion script also prints pure-noise intro RMS values).

Under $\beta=0$, frame 2 clips to $0$; when $Y=0$, phase is undefined so output is $0$ regardless of $\beta$. Unlike algebraic subtraction/clipping, MMSE-STSA takes conditional expectation of $|S|$ under complex Gaussian priors via modified Bessel functions to minimize spectral-amplitude MSE.

<a id="e10-14"></a>

#### E10-14: Average RTF Is 0.75—Why Do 3 of 6 Frames Still Miss Their Deadlines?

Building on [E10-04](#e10-04), this exercise evaluates coupled peak SRAM, power, and battery runtime: reusing §10.4.3's 6-frame queue ($10\ \mathrm{ms}$ period, service $[4,4,25,4,4,4]\ \mathrm{ms}$, capacity $3$, plus that section's RAM/power specs), apply Eqs. (10-20), (10-21), (10-23), and (10-24) to find start/finish times, mean RTF, max response, misses, high-water mark, peak RAM, and runtime; if capacity shrinks to $2$ (dropping new arrivals when full), which metrics must be recomputed?

**Solution**: Eq. (10-23) gives starts $[0,10,20,45,49,53]\ \mathrm{ms}$ and finishes $[4,14,45,49,53,57]\ \mathrm{ms}$, yielding mean $\mathrm{RTF}=45/60=0.75$, max response $25\ \mathrm{ms}$, $3$ misses (Frames 2–4), high-water $3$ at $t=40\ \mathrm{ms}$, peak RAM $667.5\ \mathrm{KiB}$, and runtime $\approx 6.23\ \mathrm{h}$. Shrinking capacity to $2$ drops Frame 4 at $t=40\ \mathrm{ms}$, altering Frame 5 wait, executed work, duty cycle, and drop count—requiring full queue re-simulation.

<a id="e10-15"></a>

#### E10-15: Stitching Pre-Roll, Trigger Frame, and Hangover into One Utterance Segment

At $16\ \mathrm{kHz}$, $160$-sample ($10\ \mathrm{ms}$) frames, thresholds $0.08/0.03$, hangover $2$, and pre-roll $2$, ten frames $0\text{--}9$ have energies $[0,0.01,0.04,0.09,0.04,0,0,0,0,0]$ (constructed from constant-amplitude frames). Find VAD flags, stitched half-open sample span, speech-start ready time, and speech-end ready time.

**Solution**: Frame 2 ($0.04<0.08$) stays `False`; Frame 3 ($0.09$) triggers `True`, Frame 4 ($0.04$) sustains, Frames 5–6 burn hangover, and Frame 7 closes, giving `[False, False, False, True, True, True, True, False, False, False]`.

At Frame 3 trigger, flush pre-roll frames `1, 2` plus trigger `3` (without duplicating `3`), followed by `4, 5, 6`, emitting `[1, 2, 3, 4, 5, 6]` = samples $[160,1120)$ ($960$ samples $=60\ \mathrm{ms}$, ending at $70\ \mathrm{ms}$). Speech-start fires at $40\ \mathrm{ms}$ when Frame 3 finishes (historical pre-roll adds zero future wait), whereas speech-end fires at $80\ \mathrm{ms}$ when Frame 7 confirms closure (verified in the [tracking and timing suite](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)).

<a id="e10-16"></a>

#### E10-16: Does Finishing Right on the Next Arrival Tick Count as a Drop?

Across $30$ frames arriving every $0.1\ \mathrm{ms}$ on a capacity-$1$ non-preemptive worker ($0.1\ \mathrm{ms}$ deadline, drop when full), compare service times $0.10\ \mathrm{ms}$ vs. $0.11\ \mathrm{ms}$.

**Solution**: Use $0.01\ \mathrm{ms}$ integer ticks to eliminate floating-point rounding. At $10$ ticks service, frame $i$ runs $[10i,10(i+1)]$; releasing finished slots before admitting simultaneous arrivals admits all $30$ frames with $0$ drops and $0$ misses.

At $11$ ticks service, Frame 0 finishes at tick $11$, dropping Frame 1 at tick $10$; Frame 2 runs $[20,31]$ (deadline miss) and drops Frame 3 at tick $30$. Alternating parity causes all $15$ even frames to miss deadlines and all $15$ odd frames to drop. Report "completed late" separately from "dropped unexecuted" (verified in the [engineering-boundary suite](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py)).

<a id="e10-17"></a>

#### E10-17: Why Three Callback Timestamps Do Not Equal Three Additive Compute Delays

(1) On a $16\ \mathrm{kHz}$ full-duplex callback copying $160$ input samples straight to output with zero algorithmic buffering, input sample 0 ADC capture time is $5.000\ \mathrm{s}$, callback wake time is $5.015\ \mathrm{s}$, output sample 0 DAC playback time is $5.045\ \mathrm{s}$, and callback CPU copy takes $3\ \mathrm{ms}$ before deadline. Find input age at entry, output buffer lead time, and true ADC-to-DAC latency.

(2) Next, trace the five variable-length callbacks below ($0.0625\ \mathrm{ms/sample}$, reading results published at or before callback start) to find the fate and latency of Probes A (input index $120$, published $122\ \mathrm{ms}$ to output index $180$), B (input index $200$, published $133\ \mathrm{ms}$), and C (input index $480$, published $150\ \mathrm{ms}$, with Callback 4 flagging `paInputOverflow`). For real-hardware loopback comparison see §10.1.2.

| Callback | Frames | Input Span | Output Span | ADC Start (ms) | Callback Start (ms) | DAC Start (ms) |
|---:|---:|---|---|---:|---:|---:|
| 0 | 160 | `[0,160)` | `[0,160)` | 100 | 116 | 130 |
| 1 | 80 | `[160,240)` | `[160,240)` | 110 | 124 | 140 |
| 2 | 160 | `[240,400)` | `[240,400)` | 115 | 132 | 145 |
| 3 | 160 | `[400,560)` | `[400,560)` | 125 | 144 | 155 |
| 4 | 80 | Contiguous index unknown | `[560,640)` | 137 | 154 | 165 |

**Solution**:

1. **Single-callback three-timestamp accounting**: Input capture age is $(5.015-5.000)\times 1000=15\ \mathrm{ms}$; DAC buffer lead time is $(5.045-5.015)\times 1000=30\ \mathrm{ms}$; exact ADC→DAC end-to-end latency is $(5.045-5.000)\times 1000=\mathbf{45\ \mathrm{ms}}$. The $3\ \mathrm{ms}$ callback CPU work executes *inside* $[5.015,5.045]\ \mathrm{s}$ and should not be double-counted as $48\ \mathrm{ms}$; deferring worker output to the *next* callback ($+10\ \mathrm{ms}$) raises latency to $55\ \mathrm{ms}$ (see [PortAudio `PaStreamCallbackTimeInfo` docs](https://files.portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html)).
2. **Variable-length callback pairing and overflow invalidation**:

    - **Probe A (index $120$)**: ADC time $100+120/16=107.5\ \mathrm{ms}$; published $122\ \mathrm{ms}$ ahead of Callback 1 ($124\ \mathrm{ms}$, offset $20$), DAC time $140+20/16=141.25\ \mathrm{ms}$, latency $\mathbf{33.75\ \mathrm{ms}}$.
    - **Probe B (index $200$)**: ADC time $110+40/16=112.5\ \mathrm{ms}$; published $133\ \mathrm{ms}$—missing Callback 2 ($132\ \mathrm{ms}$) by $1\ \mathrm{ms}$—landing at Callback 3 start (DAC $155\ \mathrm{ms}$), stretching latency to $\mathbf{42.5\ \mathrm{ms}}$.
    - **Probe C (index $480$)**: Callback 4 flags `paInputOverflow` (unknown-length drop); recovery flushes pending queues to silence, invalidating Probe C and logging *"3 planned, 2 succeeded, 1 aborted by input overflow with unknown drop count"* (hardware loopback guide in [Android Audio Latency Measurement](https://source.android.com/docs/core/audio/latency/measure#technique)).

<a id="e10-18"></a>

#### E10-18: Does an Unbiased Power Difference Stay Unbiased After Nonnegative Clipping?

At one real bin with clean $S=1$ and zero-mean noise $V=\pm 1$ equiprobably ($D=\mathbb{E}[V^2]=1$), evaluate Eqs. (10-11)–(10-12) at $\alpha=1, \beta=0$ across both noise realizations and compare expectations before and after $\max(\cdot,0)$ clipping.

**Solution**: Both equiprobable realizations evaluate as:

| Noise $V$ | Observation $Y=S+V$ | Cross-Term $2SV$ | $\lvert Y\rvert^2-D$ | Post-Clip Power |
|---:|---:|---:|---:|---:|
| $1$ | $2$ | $2$ | $3$ | $3$ |
| $-1$ | $0$ | $-2$ | $-1$ | $0$ |

Because $\mathbb{E}[V]=0$, the cross-term averages to $0$ and unclipped $|Y|^2-D$ has expectation $(3+(-1))/2=1=|S|^2$ (unbiased). However, half-wave clipping $\max(|Y|^2-D,0)$ lifts $-1\to 0$ while keeping $+3$ intact, biasing expected output power upward to $(3+0)/2=\mathbf{1.5}>|S|^2$ (magnitudes $\sqrt{3}$ and $0$), showing how half-wave rectifying cross-term fluctuations creates positive bias and musical-noise fluctuations.

<a id="e10-19"></a>

#### E10-19: Why Exact Interpolation Still Aliases Without Low-Pass Filtering

Decimate the $8\ \mathrm{kHz}$, $17$-sample cosine $x[n]=\cos(2\pi\times 3000n/8000)$ ($n=0,\dots,16$) directly to $4\ \mathrm{kHz}$ by keeping even indices $0,2,\dots,16$ with no anti-aliasing low-pass filter. Find output length and apparent aliased frequency, and explain why high-order fractional interpolation cannot help.

**Solution**: Keeping even indices yields $9$ output samples ($k=0,\dots,8$):

$$
y[k]=x[2k]=\cos(3\pi k/2)=\cos(\pi k/2),\qquad k=0,\ldots,8.
$$

At the $4\ \mathrm{kHz}$ output rate, digital angular frequency $\pi/2\ \mathrm{rad/sample}$ maps to **$1\ \mathrm{kHz}$** (exact sequence $[1,0,-1,0,1,0,-1,0,1]$), folding the $3\ \mathrm{kHz}$ component above the $2\ \mathrm{kHz}$ Nyquist limit onto a spurious $1\ \mathrm{kHz}$ tone. Because $2k$ already lands on exact integer grid points, every grid-preserving interpolating polynomial outputs the same aliased sequence; downsampling requires a low-pass pre-filter below $\min(f_d,f_s)/2$.

<a id="e10-20"></a>

#### E10-20: Why Identical Physical Time Constants Still Produce Different Block AGC Outputs

Reusing §10.3.4 Fig. 40's $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ piecewise-AM $500\ \mathrm{Hz}$ sine (envelope $0.1, 0.9, 0.03, 0.25$ on $[0,0.525)$, $[0.525,0.8)$, $[0.8,1.2)$, $[1.2,2)\ \mathrm{s}$), configure `PeakProtectAGC` with $p_\star=0.8$, $g_{\max}=8$, $g_0=1$, $\tau_{\mathrm{att}}=20\ \mathrm{ms}$, and $\tau_{\mathrm{rel}}=200\ \mathrm{ms}$.

Compare Branch A ($10\ \mathrm{ms}$ blocks, scaled $\alpha$), Branch B ($100\ \mathrm{ms}$ blocks, scaled $\alpha$), and Branch C ($100\ \mathrm{ms}$ blocks, mistakenly reusing $10\ \mathrm{ms}$ $\alpha$) under Eqs. (10-17)–(10-18): find per-step coefficients, first-block ready times, and Branch B's premature pre-burst ducking gain on Block 6 $[0.5,0.6)\ \mathrm{s}$.

**Solution**:

1. **Block-scaled coefficients and ready times**: From Eq. (10-18), Branch A ($\Delta t=10\ \mathrm{ms}$) has attack/release $1-e^{-0.5}\approx 0.3935$ and $1-e^{-0.05}\approx 0.0488$ (Block 1 ready at $10\ \mathrm{ms}$); Branch B ($\Delta t=100\ \mathrm{ms}$) scales up to $1-e^{-5}\approx 0.9933$ and $1-e^{-0.5}\approx 0.3935$ (Block 1 waits until $100\ \mathrm{ms}$); Branch C stretches physical time constants $10\times$ slower by reusing short-block $\alpha$ at $100\ \mathrm{ms}$.
2. **Premature pre-burst ducking inside Block 6**: Branch B's 6th block $[0.5,0.6)\ \mathrm{s}$ already spans the $0.9$ burst at $0.525\ \mathrm{s}$, setting block peak $p=0.9$ and $g^\star=8/9$. Stepping from previous gain $7.4254$ at $100\ \mathrm{ms}$ attack yields $\widetilde{g}=e^{-5}\times 7.4254+(1-e^{-5})\times(8/9)\approx 0.9329<1/0.9$, ducking $[0.50,0.52)\ \mathrm{s}$ to $0.9329$ while Branch A maintains $\approx 7.4668$ (3-window `PCM16` RMS ratios in §10.3.4 table and Fig. 40).

<a id="e10-21"></a>

#### E10-21: How MCRA Soft Control Slows Contamination of Recursive Noise Tracking

Evaluate the single-bin MCRA noise update in Eq. (10-13) across three frames with constant observed power $P_t=9$, local-to-minimum ratios $r_t=[9,9,1]$, threshold $\delta=2$, probability retention $\alpha_p=1/2$, base noise retention $\alpha_d=4/5$, and $p'_0=0, D_0=1$. Work out exact fractions step by step and contrast against ungated constant-$\alpha_d=4/5$ recursion (corresponding to §10.6 Fig. 57(a)).

**Solution**: Exact rational substitution into Eq. (10-13):

- **Step 1**: $r_1=9>2\implies I_1=1$, $p'_1=1/2$, $\widetilde{\alpha}_{d,1}=4/5+(1/5)(1/2)=9/10$, $D_1=(9/10)\cdot 1+(1/10)\cdot 9=9/5=1.8$;
- **Step 2**: $r_2=9>2\implies I_2=1$, $p'_2=3/4$, $\widetilde{\alpha}_{d,2}=19/20$, $D_2=(19/20)(9/5)+(1/20)\cdot 9=54/25=2.16$;
- **Step 3**: $r_3=1\le 2\implies I_3=0$, $p'_3=3/8$, $\widetilde{\alpha}_{d,3}=7/8$, $D_3=(7/8)(54/25)+(1/8)\cdot 9=603/200=3.015$.

| Call | $I_t$ | $p'_t$ | $\widetilde\alpha_{d,t}$ | Soft-Gated $D_t$ | Ungated Constant-$\alpha_d$ $D_t$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1/2 | 9/10 | 1.8 | 2.6 |
| 2 | 1 | 3/4 | 19/20 | 2.16 | 3.88 |
| 3 | 0 | 3/8 | 7/8 | 3.015 | 4.904 |

Soft gating slows high-power speech leakage into the noise floor from $4.904$ down to $3.015$ while avoiding the permanent deadlock of hard binary freezing ($[1,1,2.6]$) when real ambient noise steps up (for OM-LSA log-spectral gains see [Chapter 5, §5.7.2 Eq. (5-23)](05_beamforming.md#sec-5-7-2)).

<a id="e10-22"></a>

#### E10-22: How Finite RIR Tail Truncation Biases Schroeder Decay Extrapolation

Given analytic exponential RIR $h[n]=2^{-n/2}$ ($n\ge 0$, halving energy $3.01\ \mathrm{dB/step}$, toy rate $f_s=10\ \mathrm{Hz}$), find the infinite-tail Schroeder curve and true $T_{60,\infty}$, then truncate to $4$ samples ($n=0,1,2,3$) and extrapolate $\widehat{T}_{60,4}$ via Eq. (10-26) across endpoints $t=0$ and $t=0.3\ \mathrm{s}$ (corresponding to §10.6 Fig. 57(b)).

**Solution**: Pointwise energies are $|h[n]|^2=2^{-n}$.

1. **Infinite complete tail**: $E_\infty[n]=\sum_{k=n}^{\infty}2^{-k}=2^{1-n}$, $E_\infty[0]=2$, yielding an exact straight line $D_\infty[n]=-10n\log_{10}2$, slope $b_\infty=-100\log_{10}2\approx -30.1030\ \mathrm{dB/s}$, and true $T_{60,\infty}=0.6/\log_{10}2\approx\mathbf{1.9932\ \mathrm{s}}$.
2. **4-point truncated backward sum**: Keeping $[1,1/2,1/4,1/8]$ and summing backward gives:

| Index $n$ | Time (s) | Truncated $E_4[n]$ | $E_4[n]/E_4[0]$ | Truncated $D_4[n]$ (dB) |
|---:|---:|---:|---:|---:|
| 0 | 0 | $15/8$ | $1$ | $0$ |
| 1 | 0.1 | $7/8$ | $7/15$ | $-3.3099$ |
| 2 | 0.2 | $3/8$ | $1/5$ | $-6.9897$ |
| 3 | 0.3 | $1/8$ | $1/15$ | $-11.7609$ |

Dropping tail energy $1/8$ ($n\ge 4$) subtracts $1/8$ from every numerator and denominator alike, bending the end sharply downward; endpoint slope $b_4=-10\log_{10}(15)/0.3$ extrapolates $\widehat{T}_{60,4}=1.8/\log_{10}(15)\approx\mathbf{1.5305\ \mathrm{s}}$, underestimating true $T_{60}$ by **over $23\%$** (theory in [Schroeder 1965](https://labrosa.ee.columbia.edu/~dpwe/papers/Schro65-reverb.pdf)).

<a id="e10-23"></a>

#### E10-23: Why Low Average CPU Load Still Gets Blocked by Non-Preemptive Tasks

One worker thread runs non-preemptive fixed-priority scheduling for high-priority audio Task A (period and deadline $10\ \mathrm{ms}$, service $2\ \mathrm{ms}$) and low-priority background Task B (period $100\ \mathrm{ms}$, service $15\ \mathrm{ms}$). If B starts at $t=-1\ \mathrm{ms}$ and A releases at $t=0$, find long-run CPU utilization, A's actual response time, and the worst-case response supremum over all release phases (corresponding to §10.4.3 Fig. 160(b)).

**Solution**: Long-run CPU utilization is just $U=2/10+15/100=\mathbf{0.35}$. When B starts at $t=-1\ \mathrm{ms}$, B holds the core non-preemptively until $t=14\ \mathrm{ms}$, forcing A to run on $[14,16)\ \mathrm{ms}$ for actual response **$16\ \mathrm{ms}$** ($6\ \mathrm{ms}$ past its $10\ \mathrm{ms}$ deadline).

Starting B at $-\delta\to 0^-$ leaves $15-\delta\ \mathrm{ms}$ blocking plus $2\ \mathrm{ms}$ service, making **$17\ \mathrm{ms}$** the least upper bound across phases. Preemptive scheduling finishes A on $[0,2)\ \mathrm{ms}$, confirming long low-priority tasks should not share non-preemptive critical sections with hard-real-time audio frames.

<a id="e10-24"></a>

#### E10-24: Which Clock Offset Is Identifiable from Single-Device Counts Against an External Timer?

Given device true rate $f_d=f_0(1+\varepsilon)$ and uncalibrated host timer $\widetilde{t}=(1+\eta)t$ (zeroed at $t=0$), apply §10.2.1 Eq. (10-7) to compare Setup A ($\varepsilon_{\mathrm{A}}=100\ \mathrm{ppm},\ \eta_{\mathrm{A}}=0$) and Setup B ($\varepsilon_{\mathrm{B}}=200.01\ \mathrm{ppm},\ \eta_{\mathrm{B}}=100\ \mathrm{ppm}$) on single-sided $(n,\widetilde{t}_n)$ observations, and explain how to break the non-identifiability.

**Solution**: Substituting into Eq. (10-7) for apparent normalized rate ratio $r=(1+\varepsilon)/(1+\eta)$:

$$
r_{\mathrm{A}}=\frac{10001}{10000},\qquad
r_{\mathrm{B}}=\frac{100020001/100000000}{10001/10000}=\frac{10001}{10000}.
$$

Two completely different physical clock offsets generate sample-for-sample identical $(n,\widetilde{t}_n)$ pairs (residual slope $s=1/10001\approx 99.990\ \mathrm{ppm}$, apparent offset $100\ \mathrm{ppm}$), proving a single device against an uncalibrated host clock cannot separate $\varepsilon$ from $\eta$. Reading frame increments $\Delta N_d$ and $\Delta N_r$ from *two* hardware devices simultaneously over the *same* host-timer window cancels the common factor $1+\eta$ in $\Delta N_d/\Delta N_r$, exposing exact relative SRO.

<a id="e10-25"></a>

#### E10-25: Expected Noise PSD and Three-Component Error Decomposition Under Nonstationary Noise Mismatch

Reusing §10.3.2 Fig. 58's setup ($512$-point periodic Hann, $128$-hop centered STFT, noise stepping from $\sigma=0.03$ to $\sigma=0.12$ at sample $19{,}200$): (1) derive via Eq. (10-14) the expected noise PSD pre-step, post-step, and at straddling frame $t=150$ ($c_{150}=19{,}200$); (2) use Eq. (10-15)'s three-component breakdown to diagnose the dominant error term for Target-Polluted pre-step versus Fixed-Intro post-step.

**Solution**:

1. **Expected noise PSD accounting**: The $512$-point periodic Hann window has squared sum $\sum_{\ell=0}^{511}g^2[\ell]=192$. Eq. (10-14) gives pre-step steady expectation $0.03^2\times 192=\mathbf{0.1728}$ and post-step $0.12^2\times 192=\mathbf{2.7648}$; straddling frame $t=150$ spans $[18{,}944,\ 19{,}456)$, weighting its left and right halves by $0.03^2$ and $0.12^2$ to yield exact **$1.47555$**.
2. **Three-component mismatch diagnosis**: Applying Eq. (10-15) (target power $0.0104$): pre-step, **Target-Polluted** cuts residual noise to $3.072\times 10^{-4}$ yet leaks $500/1500\ \mathrm{Hz}$ target tones into its noise template, raising target distortion to $6.391\times 10^{-3}$ (with cross-term $-5.810\times 10^{-6}$, total MSE reaches $6.693\times 10^{-3}$, over $7\times$ worse than raw mixture $9.193\times 10^{-4}$).

    Post-step, **Fixed-Intro** clings to stale $0.1728$ leaving $1.388\times 10^{-2}$ residual noise ($\mathrm{NMSE}\approx 1.335$), whereas **Known-Variance** tracks $2.7648$ to hold total MSE to $5.346\times 10^{-3}$ (target distortion just $6.608\times 10^{-6}$). Exact integer sums appear in the [noise-mismatch audio manifest](../codes/chapters/ch10/noise_audio/MANIFEST.json).

<a id="e10-26"></a>

#### E10-26: After Zeroing a Dead Microphone, Why Must Subarray MVDR Be Recomputed (with Diagonal-Loading Extension)?

Continuing §10.7 Fig. 73's 3-mic example ($\vec{d}=[1,1,1]^\top$, normalized $\mathbf{R}_{nn}=\mathbf{B}\mathbf{B}^\top$, Channel $0$ zeroed):

Complete the following two checks:

1. Verify the healthy 3-mic weights $\vec{w}$, stale-weight target cancellation, and recomputed subarray weights $\vec{w}_{\mathcal{I}}$ on $\mathcal{I}=(1,2)$ from §10.7, using Eq. (10-30) to explain why both faulty branches share $\mathrm{NMSE}=1.5$;
2. Extend to diagonally loaded subarray covariance $\mathbf{R}_{nn,\mathcal{I}}+\varepsilon\mathbf{I}$ ($\varepsilon=0.5$), comparing weights, normalized noise power, and white-noise gain $\mathrm{WNG}=1/\|\vec{w}_{\mathcal{I}}\|_2^2$ under symmetric $\vec{d}_{\mathcal{I}}=[1,1]^\top$ versus asymmetric $\vec{d}_{\mathcal{I}}=[1,0.5]^\top$.

**Solution**:

1. **Three-branch verification (linking §10.7)**: Solving $\mathbf{R}_{nn}\vec{q}=\vec{d}$ yields healthy $\vec{w}=[1,-1/2,1/2]^\top$ (target gain $1$, normalized noise $0.5$). Zeroing Channel $0$ leaves stale effective weights $[-1/2,1/2]^\top$ (target gain $0$, noise $0.5$); Eqs. (10-28)–(10-29) on $\mathcal{I}=(1,2)$ restore $\vec{w}_{\mathcal{I}}=[1/2,1/2]^\top$ (target gain $1$, noise $1.5$).

    Under Eq. (10-30) ($P_s=0.005, C=0$), stale weights yield "$0.005$ target loss $+0.0025$ noise" $=0.0075$ while recomputed subarray yields "$0$ target loss $+0.0075$ noise" $=0.0075$—identical $\mathrm{NMSE}=1.5$ with opposite target fidelity (code in the [subarray-selection core](../codes/chapters/ch10/core/channel_selection.py); ledger in the [bad-mic audio manifest](../codes/chapters/ch10/channel_audio/MANIFEST.json)).

2. **Diagonal-loading extension ($\varepsilon=0.5$), step by step**:
    - **Symmetric steering $\vec{d}_{\mathcal{I}}=[1,1]^\top$**: $\mathbf{R}_{nn,\mathcal{I}}+\varepsilon\mathbf{I}=\begin{bmatrix}2+\varepsilon&1\\1&2+\varepsilon\end{bmatrix}$ has equal row sums $3+\varepsilon$, so $\vec{q}_{\mathcal{I}}=[1/(3+\varepsilon),\,1/(3+\varepsilon)]^\top$ and $\vec{d}_{\mathcal{I}}^\top\vec{q}_{\mathcal{I}}=2/(3+\varepsilon)$. Normalizing cancels $\varepsilon$ completely, leaving $\vec{w}_{\mathcal{I}}=[1/2,\,1/2]^\top$ invariant ($\mathrm{WNG}=1/(1/4+1/4)=2.0$, or $3.01\ \mathrm{dB}$).
    - **Asymmetric steering $\vec{d}_{\mathcal{I}}=[1,0.5]^\top$, unloaded ($\varepsilon=0$)**: $\mathbf{R}_{nn,\mathcal{I}}=\begin{bmatrix}2&1\\1&2\end{bmatrix}$ has $\det=3$ and inverse $\frac{1}{3}\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$, yielding $\vec{q}_{\mathcal{I}}=\frac{1}{3}[2-0.5,\,-1+1]^\top=[1/2,\,0]^\top$ and $\vec{d}_{\mathcal{I}}^\top\vec{q}_{\mathcal{I}}=1/2$. Normalizing collapses to a single mic $\vec{w}_{\mathcal{I}}=[1,\,0]^\top$ ($\mathrm{WNG}=1.00$, normalized noise power $\vec{w}_{\mathcal{I}}^\top\mathbf{R}_{nn,\mathcal{I}}\vec{w}_{\mathcal{I}}=2.000$).
    - **Asymmetric steering $\vec{d}_{\mathcal{I}}=[1,0.5]^\top$, loaded ($\varepsilon=0.5$)**: $\mathbf{R}_{nn,\mathcal{I}}+0.5\mathbf{I}=\begin{bmatrix}5/2&1\\1&5/2\end{bmatrix}$ has $\det=\frac{25}{4}-1=\frac{21}{4}$ and inverse $\frac{4}{21}\begin{bmatrix}5/2&-1\\-1&5/2\end{bmatrix}$. Substituting explicitly gives

    $$
    \begin{aligned}
    \vec{q}_{\mathcal{I}}&=\frac{4}{21}\begin{bmatrix}5/2-1/2\\-1+5/4\end{bmatrix}=\begin{bmatrix}8/21\\1/21\end{bmatrix},\\
    \vec{d}_{\mathcal{I}}^\top\vec{q}_{\mathcal{I}}&=\frac{8}{21}+\frac{1}{42}=\frac{17}{42},\\
    \vec{w}_{\mathcal{I}}&=\frac{\vec{q}_{\mathcal{I}}}{17/42}=\begin{bmatrix}16/17\\2/17\end{bmatrix}\approx\begin{bmatrix}0.941\\0.118\end{bmatrix}.
    \end{aligned}
    $$

    Checking both metrics: $\|\vec{w}_{\mathcal{I}}\|_2^2=(16^2+2^2)/17^2=260/289$, lifting $\mathrm{WNG}$ to $289/260\approx\mathbf{1.112}$ ($+0.46\ \mathrm{dB}$); evaluated on the *unloaded* physical noise covariance $\mathbf{R}_{nn,\mathcal{I}}$, true output noise power is $\vec{w}_{\mathcal{I}}^\top\mathbf{R}_{nn,\mathcal{I}}\vec{w}_{\mathcal{I}}=(2\cdot 16^2+2\cdot 16\cdot 2+2\cdot 2^2)/17^2=584/289\approx\mathbf{2.021}$—just a $+1.0\%$ noise-power trade-off for noticeably stronger mismatch robustness.

<a id="e10-27"></a>

#### E10-27: PDM CIC Signed vs. Unsigned Bit Width, Passband Droop, and Stereo Edge Skew

Two digital MEMS mics share `PDM_CLK` ($f_{\mathrm{PDM}}=3.072\ \mathrm{MHz}$, target $f_s=48\ \mathrm{kHz}$, total decimation $64$) with 4th-order CIC ($N=4,M=1$), $c=343\ \mathrm{m/s}$, forming a $d=12\ \mathrm{mm}$ first-order endfire cardioid pair (Mic 1 rising-edge latch, Mic 2 falling-edge latch).

Verify the following four items via Eq. (10-4):

1. Minimum overflow-free register widths and 24-bit signed headroom for Stage-1 $R_1=16$ vs. single-stage $R_2=64$ under **unipolar unsigned $\{0,1\}$ ($B_{\mathrm{in}}=1$)** and **bipolar signed two's-complement $\{-1,+1\}$ ($B_{\mathrm{in}}=2$)**;
2. 4th-order droop and group delay at $f=7\ \mathrm{kHz}$ (contrasted against $f_{\mathrm{PDM}}=1.024\ \mathrm{MHz}, R=64$);
3. Endfire null skew from half-cycle edge offset;
4. $180^\circ$ vs. $0^\circ$ residual response at $1\ \mathrm{kHz}$ when hidden HAL `VOICE_COMMUNICATION` induces gain mismatch $(1.0, 0.8)$.

**Solution**: Step-by-step verification via §10.2 Eq. (10-4) and the [PDM and evaluation core](../codes/chapters/ch10/core/pdm_and_eval.py):

1. **Hogenauer unsigned vs. signed two's-complement register widths**: DC gains are $16^4=65{,}536=2^{16}$ ($16$-bit growth) and $64^4=16{,}777{,}216=2^{24}$ ($24$-bit growth). Unipolar unsigned $\{0,1\}$ ($B_{\mathrm{in}}=1$) needs **$17\ \mathrm{bit}$** and **$25\ \mathrm{bit}$ unsigned** registers. Once mapped to bipolar signed $\{-1,+1\}$ ($B_{\mathrm{in}}=2$), a $k$-bit signed register peaks at $+2^{k-1}-1$ ($65{,}535<65{,}536$ and $16{,}777{,}215<16{,}777{,}216$), so all-$+1$ DC overflows $17/25$-bit signed widths; overflow-free bipolar signed widths are **$18\ \mathrm{bit}$** ($6\ \mathrm{bit}$ headroom inside 24-bit signed) and **$26\ \mathrm{bit}$** ($2\ \mathrm{bit}$ beyond 24-bit signed).
2. **$7\ \mathrm{kHz}$ passband droop and linear-phase group delay**: Substituting into lines 3–4 of Eq. (10-4):

| CIC Configuration | Unsigned $\{0,1\}$ Width | Signed $\{-1,+1\}$ Width | $7\ \mathrm{kHz}$ $\mathrm{Sinc}^4$ Gain | $7\ \mathrm{kHz}$ Droop | Group Delay $\tau_g$ |
|---|---:|---:|---:|---:|---:|
| $3.072\ \mathrm{MHz},\ R_1=16$ | $17\ \mathrm{bit}$ | $18\ \mathrm{bit}$ ($6\ \mathrm{bit}$ left in 24-bit) | $0.9913$ | $-0.0757\ \mathrm{dB}$ | $9.766\ \mu\mathrm{s}$ |
| $3.072\ \mathrm{MHz},\ R_2=64$ | $25\ \mathrm{bit}$ | $26\ \mathrm{bit}$ ($+2\ \mathrm{bit}$ over 24-bit) | $0.8686$ | $-1.2238\ \mathrm{dB}$ | $41.016\ \mu\mathrm{s}$ |
| $1.024\ \mathrm{MHz},\ R=64$ | $25\ \mathrm{bit}$ | $26\ \mathrm{bit}$ ($+2\ \mathrm{bit}$ over 24-bit) | $0.2594$ | $-11.7216\ \mathrm{dB}$ | $123.047\ \mu\mathrm{s}$ |

At $20\ \mathrm{kHz}$, single-stage $3.072\ \mathrm{MHz},\ R_2=64$ droops even deeper to $-10.557\ \mathrm{dB}$.

3. **Endfire null skew from half-cycle edge offset**: $\Delta t_{\mathrm{skew}}=1/(2f_{\mathrm{PDM}})\approx 162.76\ \mathrm{ns}$, equivalent to path offset $\Delta d=c\Delta t_{\mathrm{skew}}\approx 0.05583\ \mathrm{mm}$ ($0.4102^\circ$ phase at $7\ \mathrm{kHz}$). Setting cardioid cancellation lag $(d\cos\theta)/c+d/c-\Delta t_{\mathrm{skew}}=0$ yields $\cos\theta_{\mathrm{null}}=-(1-c\Delta t_{\mathrm{skew}}/d)\approx -0.99535$, or $\theta_{\mathrm{null}}\approx\mathbf{174.47^\circ}$—pulling the $180^\circ$ rear null off by **$5.53^\circ$**.
4. **Hidden HAL gain mismatch degrading directivity**: At $f=1\ \mathrm{kHz}$ ($\omega\tau_0=24\pi/343\approx 0.2198\ \mathrm{rad}$), channel gains $(1.0,0.8)$ leave $180^\circ$ residual $|1-0.8|=0.2$ vs. $0^\circ$ forward magnitude $|1-0.8e^{-\mathrm{j}2\omega\tau_0}|\approx 0.4384$, degrading rear rejection from $-\infty\ \mathrm{dB}$ to just **$-6.82\ \mathrm{dB}$**.

<a id="e10-28"></a>

#### E10-28: ITU-T P.340 Double-Talk Duplex Classification and ITU-T P.808 Crowdsourced Rater Screening

In this teaching example, whole-segment single-talk RMS is $u_{\mathrm{S,st}}=u_{\mathrm{R,st}}=0.20$. Candidates A, B, and C have single-talk ERLEs of $48$, $35$, and $32\ \mathrm{dB}$ and double-talk whole-segment RMS values $(u_{\mathrm{S,dt}},u_{\mathrm{R,dt}})$ of A $(0.04,0.20)$, B $(0.08,0.10)$, and C $(0.16,0.18)$.

Use the following synthetic ballots to examine P.808 screening. Each worker gives one integer vote from $1$ to $5$ for each of candidate C’s four clips, a trapping clip requesting a $1$, and two gold clips. Prior listeners gave the gold clips mean scores of $4.8$ and $1.4$. This exercise accepts both gold answers if their absolute deviations are at most $1.0$ and $r_{\mathrm{clean}}>r_{\mathrm{deg}}$. Classify the P.340 attenuation and compare the means before and after screening. See the [five-category scale in P.808 Annex A](https://www.itu.int/rec/T-REC-P.808-202106-I/en).

| Rater | Trapping Score | Gold Pair (Clean, Deg) | Candidate C Four-Clip Scores |
|---|---:|---|---:|
| w1 | 1 | (5, 1) | 4, 5, 4, 5 |
| w2 | 1 | (4, 2) | 4, 4, 5, 4 |
| w3 | 1 | (5, 2) | 5, 4, 4, 4 |
| w4 | 1 | (5, 1) | 4, 4, 4, 5 |
| w5 | 3 | (3, 3) | 3, 3, 3, 3 |
| w6 | 1 | (2, 4) | 1, 2, 1, 2 |

**Solution**: Three-step evaluation via §10.5 Eq. (10-25) and the [PDM and evaluation core](../codes/chapters/ch10/core/pdm_and_eval.py):

1. **Teaching estimates grouped by historical limits**: Apply Eq. (10-25) and take the worse direction. The exercise provides neither short-time levels measured under historical §7.1 nor double-talk TELR, so evidence is insufficient for a joint classification:

    - **Candidate A ($48\ \mathrm{dB}$ ERLE)**: send attenuation $20\log_{10}5\approx 13.98\ \mathrm{dB}>12\ \mathrm{dB}$ (`Type 3`), receive $0\ \mathrm{dB}$ (`Type 1`) $\implies$ **`Type 3` attenuation category**, failing the attenuation limits of the first four tiers;
    - **Candidate B ($35\ \mathrm{dB}$ ERLE)**: send $7.96\ \mathrm{dB}$ (`Type 2b`), receive $6.02\ \mathrm{dB}$ (`Type 2b`) $\implies$ **`Type 2b` attenuation category**;
    - **Candidate C ($32\ \mathrm{dB}$ ERLE)**: send $1.94\ \mathrm{dB}\le 3\ \mathrm{dB}$ (`Type 1`), receive $0.92\ \mathrm{dB}\le 3\ \mathrm{dB}$ (`Type 1`) $\implies$ **`Type 1` attenuation category**, with the joint class still requiring double-talk TELR and measurement evidence.

2. **ITU-T P.808 quality screening and exact means**: `w1`–`w4` pass completely ($16$ votes totaling $69$); `w5` clicks $3$ mechanically (`trap_and_gold`) and is discarded; `w6` passes the trap yet flips the gold ranking (`gold_mismatch`) and is discarded. Exact raw vs. screened MOS:

$$
\mathrm{MOS}_{\mathrm{raw}}=\frac{87}{24}=\mathbf{3.625},\qquad
\mathrm{MOS}_{\mathrm{P808}}=\frac{69}{16}=\mathbf{4.3125},\qquad
\Delta\mathrm{MOS}=+\frac{11}{16}=\mathbf{+0.6875}.
$$

3. **Orthogonal objective blind-spot checks**: With an extra $250\ \mathrm{ms}$ send buffer, full-reference `POLQA`/`ViSQOL v3` quality scores do not establish acceptable latency. Alignment can reduce the score impact of a fixed shift without guaranteeing a high score on every input; measure latency separately using hardware loopback; neural post-filter phonetic hallucinations can still earn high non-intrusive `DNSMOS`/`NISQA` scores—requiring downstream ASR WER verification.

<a name="sec-10-9"></a>

### 10.9 Chapter Summary

1. **Reference topology, lock-free pipeline, and raw capture passthrough**: Figure 22 expresses linearity and statistical dependencies rather than a rigid template; a post-mix/dynamic-processing/volume, pre-DAC AEC tap tracks playback changes, while fixed linear EQ and constant gain merge into the effective echo path. Embedded DMA ping-pong buffering and SPSC lock-free ring queues (Fig. 106) require write-back cache `Invalidate`/`Clean` or non-cacheable SRAM; Android multichannel capture selects `InputPreset::Unprocessed` to bypass the default CDD preprocessing of `VOICE_COMMUNICATION` and `VOICE_RECOGNITION`.
2. **Acoustic cavities, PDM bit widths, and cross-crystal synchronization**: Acoustic ports and front cavities must push Helmholtz resonance outside the speech band alongside EIN–ADC–AOP dynamic-range staging, low-resistance ePTFE membranes, and mechanical vibration isolation. PDM CIC decimation separates unipolar unsigned $\{0,1\}$ ($17/25\ \mathrm{bit}$) from bipolar two's-complement $\{-1,+1\}$ ($18/26\ \mathrm{bit}$) accumulator widths and half-cycle edge skew; asynchronous cross-crystal systems (Fig. 107(a)) separate startup intercept, `xrun` jumps, and steady SRO slope using Farrow/polyphase filters, while mass production closes the loop with $5\text{--}30\ \mathrm{s}$ EOL acoustic boxes and Golden Units.
3. **Critical-path latency, fixed-point quantization, and device deployment**: Standard symmetric WOLA incurs steady-state structural latency equal to the full window length $N=H+(N-H)$, dropping to $M_s$ (down to $H$) only under analysis-only, overlap-save, or asymmetric short-synthesis windows (plus explicit lookahead), with parallel paths accounted along the DAG critical path (Fig. 24). Figure 107(b) contrasts acoustic dynamic range against `Q1.15`, `Q1.31`, and `FP32`, while classical covariances use Block Floating-Point (BFP) to defeat 16-bit squaring underflow and deep networks combine per-channel quantization, QAT, and `W8A16` mixed precision; edge deployment couples `tensor arena` peak SRAM, post-warmup tail latency, and two-stage wake battery runtime.
4. **Multi-state gating, hybrid denoising, and $\mathrm{dB}$-domain AGC**: Front-end control fuses near-end activity, far-end tap-history energy, and double-talk state; noise-PSD tracking uses MCRA soft control to curb target leakage and step lag; production AGCs combine noise gates, soft-knee compression, and lookahead limiters in $\mathrm{dB}$ to prevent gain pumping.
5. **Standardized certification, open-source baselines, and bad-mic self-healing**: Release sign-off unites ITU-T P.340 double-talk classes (jointly verifying double-talk TELR), P.501 CSS signals, P.58/P.57 acoustic fixtures, P.835/P.808 human listening (P.566 auxiliary only), and task recognition rates, anchored against §10.6.1's layered open-source references. Field-failed microphones are blindly detected via log-RMS outliers, clipping/DC drift, low-frequency MSC, and playback BIST, followed by synchronous subarray contraction of observations, steering vectors, and noise covariances.

---

> 📄 Page Info: 12 figures | [Back to Overview](00_overview.md)
