🌐 [简体中文](../chapters/06_aec.md) ｜ **English**

> Chapter 6 · [Overview](00_overview.md) | Previous: [Chapter 5](05_beamforming.md) | Next: [Chapter 7](07_wpe-dereverberation.md)

---

## 6. Acoustic Echo Cancellation (AEC)

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to the v3 real-hardware full-duplex clinic (Group G05) below, then read §§6.1–6.5 straight through for both classical DSP and modern neural AEC backbones. **Engineers already comfortable with beamforming or adaptive filters** can jump straight to [§6.2.2](#sec-6-2-2) (PBFDAF/AUMDF overlap-save and per-bin whitening), [§6.5.2](#sec-6-5-2) (NKF, DeepVQE, Align-ULCNet, EchoFree, VS-TF NLMS, and full-duplex LLM barge-in G15), [§6.6](#sec-6-6) (IPNLMS/APA/QR-RLS/PBFDKF derivations), and [§6.8.2](#sec-6-8-2) (WebRTC AEC3 state machine and SpeexDSP Valin variable step size).
> - **Three time budgets**: Skim **50 min** (listen to G05 + G15 and scan core pipelines and selection tables) | Deep read **3 h** (work through classical and neural derivations, tensor flows, and all three worked examples) | Hands-on **6 h** (run `aec-lab`, `toy07 --mode real`, the advanced manual, and all 32 exercises).
> - **Cross-chapter handoff**: [Chapter 5](05_beamforming.md) suppressed external interference with spatial beams. This chapter cancels the device's **own playback** leaking back into its microphone using a known digital reference. Residual room reverberation passes to [Chapter 7](07_wpe-dereverberation.md), and clock drift between independent crystals is covered in [Chapter 10](10_engineering-practice.md#sec-10-2).

---

### 30-Second Intuition Hook: Why Can't We Just Subtract the Playback Reference?

During a hands-free call, the device already owns the exact digital reference $x[n]$ sent to its loudspeaker. Why can't we simply compute `e = d - x` and call it a day?

Physics hides a counterintuitive trap right here. **Once the echo replica misses the true echo phase by more than $60^\circ$, direct subtraction amplifies the residual instead of canceling it.** Take speed of sound $c=343\ \mathrm{m/s}$ at speech high frequency $4\ \mathrm{kHz}$. The wavelength is just $8.6\ \mathrm{cm}$, so a **$60^\circ$ phase mismatch equals only $1.4\ \mathrm{cm}$ of air travel**—less than the width of a thumb.

Push that mismatch to $90^\circ$ ($2.1\ \mathrm{cm}$), and direct subtraction doubles echo power ($+3.0\ \mathrm{dB}$). At $180^\circ$ ($4.3\ \mathrm{cm}$), the signals add in phase and residual power quadruples ($+6.0\ \mathrm{dB}$). Factor in playback and capture buffering delays, micro-speaker coloration, and hundreds of milliseconds of wall reflections. The device must learn a time-varying filter online to synthesize a phase- and amplitude-matched echo replica.

Before diving into equations, spend one minute with this **Real-Hardware Full-Duplex Primary Clinic (Group G05, zero Oracle, zero synthetic speech)**. Every track comes directly from real Microsoft AEC-Challenge ICASSP 2022 consumer recordings and official NKF-AEC demos under a shared export gain; full provenance is recorded in the [v3 clinic metadata manifest](../assets/real_audio_clinic_v3/MANIFEST.json). Hear blind filter divergence, blind double-talk protection, and neural Kalman cancellation side by side:

| Listening Track (16 kHz Real Hardware) | Waveform & Spectrogram | Blind Measured Metrics & Diagnostic Takeaways |
|---|---|---|
| [G05-1 Real Device Mic Double-Talk Raw](../assets/real_audio_clinic_v3/audio/g05_real_mic_doubletalk.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g05_real_mic_doubletalk.webp) | 6.0 s consumer device capture (RMS `-21.89 dBFS`) with long room echo and amplifier nonlinearity |
| [G05-2 160 ms PBFDAF (Blind DTD Off)](../assets/real_audio_clinic_v3/audio/g05_blind_pbfdaf_no_dtd.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g05_blind_pbfdaf_no_dtd.webp) | Blind bulk lag `213.4 ms` (`3415` samples); unprotected same-param divergence caps blind ERLE at **`+4.88 dB`** |
| [G05-3 160 ms Blind VSS/DTD PBFDAF + Blind RES](../assets/real_audio_clinic_v3/audio/g05_blind_pbfdaf_vss_res.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g05_blind_pbfdaf_vss_res.webp) | Blind lag `213.4 ms` (`3415` samples) + blind NCC throttling (`9.2%` frames) + blind RES lifts ERLE to **`+14.44 dB`** |
| [G05-4 NKF-AEC Official Demo Input](../assets/real_audio_clinic_v3/audio/g05_neural_aec_demo_in.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g05_neural_aec_demo_in.webp) | Real AEC-Challenge double-talk with device movement (5.0 s, SRMR clarity **`19.85 dB`**) |
| [G05-5 NKF-AEC (5.3K) Official Output](../assets/real_audio_clinic_v3/audio/g05_neural_aec_demo_out.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g05_neural_aec_demo_out.webp) | Paired 5.3K complex-GRU neural Kalman output balancing path-change tracking and fidelity (SRMR **`19.89 dB`**) |

> **Single-Factor Historical Control Clips (Legacy Compatibility Set)**: To isolate amplifier clipping or dead-air CNG pumping separately, you can also compare the earlier single-factor control clips (Mandarin female double-talk at 1.45–3.15 s, shared export gain): [Raw mic mix (ERLE 0.00 / 0.00 dB)](../assets/real_audio_clinic/audio/g05_mic_mixed.wav), [Double-talk frozen NLMS (9.23 / 10.66 dB)](../assets/real_audio_clinic/audio/g05_aec_dt_frozen.wav), [Unfrozen divergence (8.22 / −14.43 dB)](../assets/real_audio_clinic/audio/g05_aec_unfrozen_diverge.wav), [Amplifier clipping nonlinearity (4.58 / 7.89 dB)](../assets/real_audio_clinic/audio/g05_aec_amp_clipping.wav), [Hard-gate RES without CNG (21.06 / 25.80 dB)](../assets/real_audio_clinic/audio/g05_aec_res_hard_gate.wav), and [Smooth RES + CNG (17.19 / 18.93 dB)](../assets/real_audio_clinic/audio/g05_aec_res_cng_smooth.wav). All zero-Oracle blind benchmarks anchor to the v3 hardware clinic table above.

> **Listen and experiment**: Open the [Acoustic Echo Cancellation Lab (`aec-lab.html?lang=en`)](../assets/readme/lab/aec-lab.html?lang=en) to toggle double-talk divergence, amplifier clipping, bulk-delay mismatch, and the **PBFDAF circular-aliasing fault switch**. In your terminal, run `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real --en` via [`micro_toys/toy07_aec_pbfdaf_doubletalk.py`](../micro_toys/toy07_aec_pbfdaf_doubletalk.py) to test blind delay alignment, PBFDAF, and double-talk protection directly on real full-duplex audio.

Start by locking down five core terms used throughout this chapter:

| Term | Meaning in This Chapter |
|---|---|
| Playback reference | Known digital playback signal $x[n]$; tap-off point, delay, and clock must match the real playback chain |
| Tap | One coefficient of an FIR filter; $L$ taps span discrete lags $0$ through $L-1$ |
| A priori / a posteriori residual | A priori uses old pre-update weights for real output; a posteriori re-evaluates the same step with new weights for algebra checks only |
| Double-talk detection (DTD) | Decides whether far-end playback and near-end speech overlap, protecting filter weights from bias |
| Residual echo suppression (RES / NLP) | Frequency-domain post-filter after linear subtraction to suppress nonlinearities and late tails, not physical path modeling |

> **Chapter Notation**: STFT and block-frequency indices are unified as $[k,\ell]$. Index $m$ is reserved strictly for microphone channels, $j$ denotes time-domain FIR lags, $\varepsilon_{\mathrm{nlms}}$ is the NLMS regularization floor, and $\mathcal{J}$ denotes optimization cost functions. To prevent cross-reference clashes, the **PBFDAF partition count** is written $P=\lceil L/N\rceil$ (denoted $B_{\mathrm{part}}$ in some texts; distinct from Kalman prior variance $P^-$, signal power $P_x$, and Legendre polynomials $P_1,P_3,P_5$), while the **APA projection order** is unified as $K$ (written $P$ or $P_{\mathrm{apa}}$ in some external texts and source notes, and distinguished by context from Kalman gain $K$ and subband order $K$).

<a name="sec-6-1"></a>

### 6.1 Echo Model and Fundamental Adaptive Filtering

Hands-free calls often start with an everyday puzzle. **The loudspeaker sits on my desk—so why does the remote caller complain about hearing an echo?**

Trace the round-trip acoustic loop once and the answer clicks. The far-end caller speaks, and their voice plays from our loudspeaker into our room. After bouncing off desks and walls into our microphone, that sound travels back over the network to their ear. Locally, playback and room sound feel synchronous. On the far end, hearing one's own voice return half a word late ruins conversation flow.

This loop explains the three most irritating hands-free defects. **Echo leakage** sends delayed copies back to the remote caller and falsely triggers local wake-word engines. **Double-talk chopping** turns full-duplex speech into a walkie-talkie when near-end talk gets suppressed or corrupts filter weights. **Noise-floor pumping** slams room ambience to dead silence between words, then snaps background hiss back up whenever someone speaks.

![Figure 201: Cross-end acoustic echo loop, 60-degree phase amplification trap, and four-state control rules](../figures_en/fig201_aec_room_loop_four_states.png)

Figure 201 locks these core intuitions into three panels. Panel (a) maps the full round-trip echo loop and local digital subtraction node. Panel (b) plots direct-subtraction residual power versus phase error, crossing into the red amplification zone past $60^\circ$ ($1.4\ \mathrm{cm}$ at $4\ \mathrm{kHz}$) and peaking at $+6\ \mathrm{dB}$ at $180^\circ$. Panel (c) summarizes the chapter's four-state rule: hold weights in silence, adapt safely during far-end single-talk, pass speech untouched during near-end single-talk, and **freeze during double-talk**.

<a name="sec-6-1-1"></a>

#### 6.1.1 Where Echo Comes From: System Model and Four Scenarios

Model the playback and acoustic chain downstream of the reference tap-off as a causal, finite-length, linear time-invariant (LTI) system. Using discrete time index $n$, write the microphone observation $d[n]$ as three summed terms:

$$\begin{aligned}
d[n]&=s[n]+y[n]+v[n],\\
y[n]&=\sum_{j=0}^{L-1}h[j]x[n-j].
\end{aligned}\tag{6-1}$$

In Eq. (6-1), $y[n]=(x*h)[n]$ is the true linear echo, and $s[n]$ is the near-end speech to preserve intact. Signal $x[n]$ is the device's known far-end playback reference, $h[j]$ ($j=0,\ldots,L-1$) is the $L$-tap equivalent linear echo-path impulse response, and $v[n]$ is ambient and circuit noise.

Read Eq. (6-1) as causal superposition. The echo entering the microphone at step $n$ sums the fresh direct wave plus delayed reflections from $1, 2, \ldots, L-1$ samples ago. For example, take $h=[0.6,0.3]$ and $x=[1,2]$ (zero for $n<0$). At $n=1$, the echo equals $y[1]=0.6\times 2+0.3\times 1=1.5$.

Here $h[j]$ is the **linear equivalent path** from digital reference tap-off to microphone output. It combines the DAC, small-signal amplifier and speaker responses, room propagation (see [§2.4](02_basics-signal-model.md#sec-2-4)), and microphone response. At $16\ \mathrm{kHz}$, $1\ \mathrm{ms}$ spans $16$ taps and $64\ \mathrm{ms}$ spans $1024$ taps. Late reverberation beyond $L$ taps stays in the residual for downstream post-filtering.

Worse still, acoustic paths never stay still. Even in an empty room, an air conditioner raising temperature by $10\ ^\circ\mathrm{C}$ boosts sound speed $c\approx 331+0.61\,T\ (\mathrm{m/s})$ by $1.8\%$. Over a $1\ \mathrm{m}$ path, flight time shrinks by $50.9\ \mu\mathrm{s}$ ($0.81$ samples at $16\ \mathrm{kHz}$), stretching or compressing every reflection proportionally. Factory calibration fails immediately; online adaptation is physically unavoidable.

Before reporting any AEC metric, always state which of Figure 201(c)'s four operating states applies:

1. **Far-end single-talk (STFE)**: Only the speaker plays ($s[n]=0$). Ideal for driving convergence and measuring echo attenuation.
2. **Near-end single-talk (STNE)**: Only the local user speaks with silent reference. The canceller should pass near-end speech cleanly.
3. **Double-talk (DT)**: Far-end playback and local speech overlap. Adaptation must freeze or throttle down (§6.4).
4. **Idle (mutual silence)**: Both ends are quiet. Guard against faint noise causing random weight drift.

Remember two core power ratios (full windowed forms appear in Eq. (6-15)). **ERL** measures physical coupling loss $10\log_{10}(P_x/P_y)$, while **ERLE** measures algorithmic cancellation $10\log_{10}(P_y/P_{e_{\mathrm{echo}}})$. Keep two boundaries sharp as well. **Digital waveform subtraction (AEC)** differs from airborne acoustic cancellation (ANC faces sub-millisecond causality limits; see [E06-30](#e06-30), and ICC/transparency in [§11.4](11_selection-guide.md#sec-11-4) and [§14.10](14_spatial-wearable-arrays.md#sec-14-10)). **Waveform subtraction** also differs from **spectral magnitude gating**: owning exact phase lets AEC strip echo out while preserving overlapping speech.

![Figure 18: Acoustic echo formation, linear cancellation structure, and double-talk freezing](../figures_en/fig18_aec.png)

Figure 18 links the model directly to time-domain waveforms. Panel (a) shows the single-step causal linear AEC loop, and panel (b) plots a $256$-tap room path at $16\ \mathrm{kHz}$. Panel (c) compares $x[n]$, $y[n]$, $s[n]$, and mixture $d[n]$ inside a $50\ \mathrm{ms}$ window. Panel (d) shows that freezing weights during double-talk restores high ERLE immediately afterward, whereas unfrozen updates leak echo and force reconvergence.

<a name="sec-6-1-2"></a>

#### 6.1.2 Linear Adaptive Filtering: NLMS Derivation and Four-Step Hand Calculation

To track the unknown path $h[j]$ online, maintain an $L$-tap real weight vector $\hat{\vec w}[n]\in\mathbb{R}^L$. Stack the current and past $L-1$ reference samples—newest sample first—into $\vec x[n]=[x[n],x[n-1],\ldots,x[n-L+1]]^\top$. Each step first uses the **old pre-update weights** to form the echo replica and a priori residual:

$$\begin{aligned}
\hat y[n]&=\hat{\vec w}^{\top}[n]\vec x[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-2}$$

**From the Wiener bowl to the LMS condition-number valley.** Given true second-order statistics, minimizing mean-square error $\mathcal{J}_{\mathrm{MSE}}(\vec w)=\mathbb{E}[(d[n]-\vec w^\top\vec x[n])^2]$ via [§0.4](00_math-foundations.md#sec-0-4) yields the Wiener–Hopf normal equation $\mathbf R_{xx}\vec w^\star=\vec r_{xd}$. Here $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$ and $\vec r_{xd}=\mathbb{E}[\vec x[n]d[n]]$. Under single-talk with noise uncorrelated with the reference, $\vec w^\star=\vec h$.

Real-time systems lack ensemble expectations and cannot invert $L\times L$ matrices at $O(L^3)$ cost per sample. Stochastic gradient descent replaces $\mathcal{J}_{\mathrm{MSE}}$ with instantaneous cost $\mathcal{J}[n]=e^2[n]$, stepping along negative gradient $-2e[n]\vec x[n]$ to yield LMS: $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu'e[n]\vec x[n]$. Diagonalizing $\mathbf R_{xx}=\mathbf Q\boldsymbol\Lambda\mathbf Q^\top$ gives per-mode mean decay ratios $1-\mu'\lambda_i$, requiring $0<\mu'<2/\lambda_{\max}(\mathbf R_{xx})$.

Plain LMS suffers two crippling flaws. First, it is **volume-sensitive**: raising playback amplitude $10\times$ scales $\lambda_{\max}$ by $100\times$ and triggers instant divergence. Second, colored speech creates a steep **condition-number valley**. Eigenvalue spreads reach decades, forcing LMS to zigzag across narrow contour walls while crawling along the valley floor (see §6.7.2 Figure 124(a)).

**NLMS hyperplane projection and one-step contraction.** Scaling the step size by instantaneous window energy $\mu'=\mu/(\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}})$ gives the workhorse time-domain baseline, **Normalized Least Mean Squares (NLMS)**:

$$\begin{aligned}
\Delta\vec w[n]&=\mu\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n].
\end{aligned}\tag{6-3}$$

In Eq. (6-3), $\|\vec x[n]\|_2^2=\sum_{j=0}^{L-1}x^2[n-j]$ is the reference window energy, $\mu\in(0,2)$ is the dimensionless step size, and $\varepsilon_{\mathrm{nlms}}>0$ is a regularization floor preventing divide-by-zero in silence (same units as window energy).

Equation (6-3) has a clean geometric meaning. Observation $d[n]=\vec w^\top\vec x[n]$ defines a hyperplane in weight space with normal vector $\vec x[n]$. Minimizing weight change $\mathcal{J}_{\mathrm{proj}}(\Delta\vec w)=\frac{1}{2}\|\Delta\vec w\|_2^2$ subject to $\vec x^\top[n]\Delta\vec w=e[n]$ forms the Lagrangian $\mathcal{L}(\Delta\vec w,\alpha)=\frac{1}{2}\|\Delta\vec w\|_2^2-\alpha(\vec x^\top[n]\Delta\vec w-e[n])$. Setting its gradient to zero yields:

$$\begin{aligned}
\nabla_{\Delta\vec w}\mathcal{L}&=\Delta\vec w-\alpha\vec x[n]=\vec 0
  \;\Longrightarrow\;\Delta\vec w=\alpha\vec x[n],\\
\vec x^\top[n](\alpha\vec x[n])&=e[n]
  \;\Longrightarrow\;\alpha=\frac{e[n]}{\|\vec x[n]\|_2^2},\\
\Delta\vec w_{\mathrm{proj}}&=\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2}.
\end{aligned}$$

Substitute the updated weights $\hat{\vec w}[n+1]$ back into the **same** time step to verify the a posteriori residual $e'[n]=d[n]-\hat{\vec w}^\top[n+1]\vec x[n]$:

$$e'[n]=e[n]\left(1-\mu\frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}}\right)\approx(1-\mu)e[n].$$

Thus $0<\mu<2$ guarantees strict single-step contraction of the a posteriori error magnitude. Setting $\mu=1$ drops orthogonally onto the hyperplane in one step, whereas $\mu>2$ overshoots and diverges. Noisy full-duplex systems typically choose $\mu\in[0.1,0.6]$ to keep steady-state misadjustment low.

#### Worked Example 6-1: Four-Step Hand Convergence of Two-Tap NLMS

Let the true two-tap echo path be $\vec h=[1.0,\ 0.5]^\top$ with zero initial weights $\hat{\vec w}[0]=[0,\ 0]^\top$. Set $\mu=1$ and $\varepsilon_{\mathrm{nlms}}=0$ on nonzero windows. Feed four reference samples $x=[1,\ 1,\ -1,\ 1]$ (with $x[-1]=0$), generating noiseless echo $d=[1.0,\ 1.5,\ -0.5,\ 0.5]$. Apply Eqs. (6-2)–(6-3) step by step:

| Step $n$ | Regressor $\vec x[n]$ | True echo $d[n]$ | A priori $\hat y[n]$ | Residual $e[n]$ | Energy $\|\vec x\|^2$ | Updated $\hat{\vec w}[n+1]$ | Physical progress |
|---:|---|---:|---:|---:|---:|---|---|
| $0$ | $[1,\ 0]^\top$ | $1.0$ | $0.0$ | $+1.0$ | $1$ | $[1.00,\ 0.00]^\top$ | First tap locks immediately; second tap unexcited |
| $1$ | $[1,\ 1]^\top$ | $1.5$ | $1.0$ | $+0.5$ | $2$ | $[1.25,\ 0.25]^\top$ | Steps along $[1,1]^\top$, lifting $w_1$ |
| $2$ | $[-1,\ 1]^\top$ | $-0.5$ | $-1.0$ | $+0.5$ | $2$ | $[1.00,\ 0.50]^\top$ | Orthogonal projection **hits exact $\vec h$** |
| $3$ | $[1,\ -1]^\top$ | $0.5$ | $0.5$ | $0.0$ | $2$ | $[1.00,\ 0.50]^\top$ | Zero a priori residual confirms lock |

Two insights jump off this table. First, regressors $[1,1]^\top$ at $n=1$ and $[-1,1]^\top$ at $n=2$ are orthogonal, spanning 2-D weight space so NLMS reaches exact $\vec h$ in just three updates. Second, lowering the step size to $\mu=0.5$ halves the a posteriori error each step ($e'[n]=0.5e[n]$), trading slower startup for far smaller steady-state jitter under noise.

![Figure 25: NLMS adaptation process](../figures_en/fig25_aec_nlms.png)

Figure 25 extends this intuition to a multi-tap filter. Panel (a) tracks the first 36 taps converging onto true $h$, and panel (b) shows tap misalignment falling in lockstep as ERLE climbs. Panel (c) compares four step sizes: noiseless $\mu=1.0$ beats $\mu=0.2$, noisy $\mu=1.0$ hits a higher misadjustment floor, and out-of-bounds $\mu=2.01$ plunges into red divergence ($\mathrm{ERLE}<0$).

**Persistent excitation and narrowband ill-conditioning.** Each NLMS step corrects weights along a single 1-D line $\vec x[n]$. Identifying all $L$ taps uniquely demands a full-rank, well-conditioned $\mathbf R_{xx}$. A pure sinusoid spans only a 2-D subspace for any lag count. Once $L\ge 3$, infinitely many wrong weight vectors cancel that single tone completely, then leak heavy echo the instant broadband speech arrives.

Even a continuous bandlimited process of half-bandwidth $b$ has autocorrelation $r[q]=\sin(qb)/(qb)$. For just $L=3$ taps, narrowing $b$ from $\pi/2$ to $\pi/8$ and $\pi/32$ drives the condition number of $\mathbf R_{xx}$ from $19$ to $8134$ and $2.17\times 10^6$. Bench diagnostics therefore check white noise or sweeps first to verify the hardware ceiling, then test convergence speed on real speech. See [Exercise E06-01](#e06-01) for single-impulse excitation limits.

Watch amplitude scaling when tuning $\varepsilon_{\mathrm{nlms}}$. Moving from floating-point $[-1,1)$ to 16-bit integer $[-32768,32767]$ multiplies denominator energy by $32768^2\approx 1.07\times 10^9$. Scale $\varepsilon_{\mathrm{nlms}}$ relative to smoothed reference power rather than hard-coding one constant across formats.

##### Steady-State Misadjustment, Time Constant, and Leaky NLMS

Under white far-end excitation and additive noise $v[n]$, NLMS remains stable for $0<\mu<2$. Its steady-state excess MSE ratio (misadjustment) and tap convergence time constant satisfy:

$$\mathcal{M}_{\mathrm{NLMS}}\approx\frac{\mu}{2-\mu},\qquad \tau_{\mathrm{NLMS}}\approx\frac{L}{2\mu}\ \text{samples}.$$

Plugging in two values exposes the speed-versus-precision trade-off. Setting $\mu=1$ maximizes speed but raises misadjustment to $100\%$, adding $+3\ \mathrm{dB}$ of excess disturbance. A production step $\mu=0.25$ trims misadjustment to $14.3\%$ ($+0.58\ \mathrm{dB}$), requiring $\tau_{\mathrm{NLMS}}\approx 2048$ samples ($128\ \mathrm{ms}$ at $16\ \mathrm{kHz}$) for $L=1024$ under white noise and several times longer on colored speech. To stop weight drift in weakly excited bands, **Leaky NLMS** adds mild shrinkage $\gamma_{\mathrm{leak}}\in[0,10^{-4}]$:

$$\hat{\vec w}[n+1]=(1-\gamma_{\mathrm{leak}})\,\hat{\vec w}[n]+\mu\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}},$$

trading tiny bias for nullspace drift control and fixed-point overflow protection.

<a name="sec-6-2"></a>

### 6.2 Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF)

Long room tails quickly break sample-by-sample time-domain NLMS. Even with sliding-window energy recursion, prediction and update still cost at least $2L$ real multiplications per sample. At $48\ \mathrm{kHz}$ conferencing quality with $L=4096$ ($\approx 85\ \mathrm{ms}$), one channel burns nearly $400\ \mathrm{MMAC/s}$. Real-time industrial AEC engines almost universally solve both compute and latency limits with **Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF, also called MDF)**.

<a name="sec-6-2-1"></a>

#### 6.2.1 Overlap-Save, the Wrap-Around Snake, and the Block-by-Block Loop

Dumping all $4096$ taps into one giant FFT would wait $256\ \mathrm{ms}$ at $16\ \mathrm{kHz}$ just to fill one block—far too slow for interactive calls. PBFDAF ([Soo & Pang, 1990](https://doi.org/10.1109/29.103078)) splits the $L$-tap path into $P=\lceil L/N\rceil$ short partitions of length $N$ (typically $64$ or $128$, adding only $4$–$8\ \mathrm{ms}$ buffering latency; here $P$ exclusively denotes the partition count, distinct from APA order $K$ in §6.6.3). Each partition performs linear convolution via $2N$-point **Overlap-Save (OLS)** FFTs.

Why must the FFT be $2N$ points long, and why do we discard the first half after every IFFT? Remember one image: **an FFT performs circular convolution, like a wrap-around snake.** Multiplying a length-$2N$ input by a length-$N$ impulse pushes the convolution tail past index $2N-1$. That tail wraps right back to index $0$ and smashes the first half of the output block.

![Figure 202: Four-slot circular wrap-around snake showing why overlap-save discards the first half](../figures_en/fig202_pbfdaf_circular_snake.png)

#### Worked Example 6-2: 4-Point FFT Overlap-Save by Hand and 10-Line Micro-Code

Follow Figure 202 with minimal partition size $N=2$ and FFT length $2N=4$. Build input window $u=[1,\ 2,\ 3,\ 4]$ from previous block $[1,2]$ and new block $[3,4]$. Zero-pad the first partition $h_0=[1,\ 2]$ on the right to $[1,\ 2,\ 0,\ 0]$.

1. **True linear convolution overflows the wall**: Applying Eq. (6-1) gives $5$ samples: $[1,\ 4,\ 7,\ 10\mid 8]$. The final sample $2\times 4=8$ crosses the $4$-point boundary.
2. **Wrap-around smashes index 0**: A 4-point FFT multiply and IFFT wraps $+8$ back onto slot $0$, turning $1$ into $1+8=9$. The IFFT outputs $[9,\ 4,\ 7,\ 10]$.
3. **Overlap-save rule: discard first half, keep second half**: Slot $0$ ($9$) suffers circular aliasing, and slot $1$ ($4$) belongs to the previous block. Dropping $[9,\ 4]$ leaves $[7,\ 10]$—an exact match to linear convolution for the new block.
4. **Multi-partition summation**: Suppose a second partition $h_1=[3,\ 4]$ completes $h=[1,2\mid 3,4]$. Multiply the **previous** input window $u_0=[0,0,1,2]$ by $[3,4,0,0]$ via 4-point FFT to get $[8,0,3,10]$, then keep its second half $[3,10]$. Summing both tails gives $[7,10]+[3,10]=[10,20]$, matching direct time-domain convolution $y[2]=1\cdot 3+2\cdot 2+3\cdot 1=10$ and $y[3]=1\cdot 4+2\cdot 3+3\cdot 2+4\cdot 1=20$.

Run these 10 lines of NumPy to see the wrap-around snake in one second:

```python
import numpy as np

x_buf = np.array([1.0, 2.0, 3.0, 4.0])          # Old block [1,2] + new block [3,4]
h_pad = np.array([1.0, 2.0, 0.0, 0.0])          # Valid taps right-padded to 2N=4
y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)
print("4-pt circular conv:", np.round(y_circ, 2))   # [9. 4. 7. 10.] -> tail 8 hits slot 0
print("Keep second half  :", np.round(y_circ[2:], 2)) # [7. 10.] -> exact linear conv
print("Wrong first half  :", np.round(y_circ[:2], 2)) # [9.  4.] -> circular aliasing
```

> **Break it right now**: Run `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --en --break keep_first_half` to trigger the circular-aliasing `RMSE` spike. Or open the [AEC Lab](../assets/readme/lab/aec-lab.html?lang=en) and flip the **PBFDAF circular-aliasing fault switch** to hear metallic block-boundary artifacts and watch ERLE collapse.

**Formal PBFDAF prediction and update equations.** Let block $\ell$ bring $N$ new reference samples $b_\ell=[x[\ell N],\ldots,x[\ell N+N-1]]$. Concatenate the previous and current blocks into $u_\ell=[b_{\ell-1},b_\ell]$ and transform to $X[k,\ell]=\operatorname{FFT}_{2N}(u_\ell)$.

Partition weight $W_p[k,\ell]$ stores the $2N$-point FFT of taps $h[pN\ldots(p+1)N-1]$ right-padded with $N$ zeros, multiplying the $p$-block-delayed spectrum $X[k,\ell-p]$. For in-block index $r=0,\ldots,N-1$, a priori prediction and residual are:

$$\begin{aligned}
Q[k,\ell]&=\sum_{p=0}^{P-1}W_p[k,\ell]\,X[k,\ell-p],\\
q_\ell&=\operatorname{IFFT}_{2N}\bigl(Q[\cdot,\ell]\bigr),\\
\hat y_\ell[r]&=q_\ell[N+r],\qquad
e_\ell[r]=d_\ell[r]-\hat y_\ell[r].
\end{aligned}\tag{6-4}$$

Next, **left-pad** the valid residual $e_\ell$ with $N$ zeros to form $[0_N,e_\ell]$ and compute $E[k,\ell]=\operatorname{FFT}_{2N}([0_N,e_\ell])$. Normalize each bin $k$ by total reference power across all $P$ partitions (with floor $\delta>0$) to form the candidate update:

$$\begin{aligned}
R[k,\ell]&=\delta+\sum_{q=0}^{P-1}\bigl|X[k,\ell-q]\bigr|^2,\\
\Delta W_p[k,\ell]&=\mu\frac{E[k,\ell]\,X^*[k,\ell-p]}{R[k,\ell]},\\
\widetilde W_p[k,\ell+1]&=W_p[k,\ell]+\Delta W_p[k,\ell].
\end{aligned}\tag{6-5}$$

Finally, apply **time-domain gradient constraint projection**. Inverse-FFT $\widetilde W_p[\cdot,\ell+1]$, **zero out the last $N$ invalid taps**, and forward-FFT back to commit $W_p[k,\ell+1]$. Remember one rule for the whole loop: **drop the first $N$ samples forward to strip wrap-around; zero the last $N$ taps backward to keep partitions disjoint.** During double-talk freezes, pause weight writes but keep shifting the reference-spectrum delay line.

![Figure 34: PBFDAF prediction, valid error, and partitioned update workflow](../figures_en/fig34_aec_pbfdaf_flow.png)

Check both trimming steps in Figure 34. Panel (a) drops the **first $N$ samples** after the forward IFFT so only valid linear output meets $d_\ell$. Panel (b) **left-pads $e_\ell$ with $0_N$** before the error FFT, then applies **last-$N$-zero projection** to candidate partition weights in the constrained branch.

**An order-of-magnitude compute savings.** Take $L=1024$ and $N=128$ ($P=8$, $2N=256$). Count full complex $2N$-point transforms at $4N\log_2(2N)=4096$ real multiplies and each $2N$-point complex product at $1024$ real multiplies (ignoring real half-spectrum savings). Time-domain NLMS requires $2L=2048$ multiplies/sample. Unconstrained PBFDAF needs $3$ transforms plus $16$ products per block, or **$224$ multiplies/sample ($9.1\times$ cheaper)**. Full per-block constraint projection adds $2P=16$ transforms, totaling **$736$ multiplies/sample ($2.8\times$ cheaper)**.

Choosing block size $N$ balances latency against partition overhead. For fixed $L=4096$ ($256\ \mathrm{ms}$ at $16\ \mathrm{kHz}$), setting $N=64, 128, 256$ yields $4, 8, 16\ \mathrm{ms}$ buffering delay and $64, 32, 16$ partitions. Because the first half $b_{\ell-1}$ is already buffered, overlap adds zero extra wait time.

<a name="sec-6-2-2"></a>

#### 6.2.2 Frequency-Domain Multi-Tap NLMS: Per-Bin Whitening and Projection Guards

At fixed bin $k$, Eq. (6-5) runs an independent $P$-tap complex NLMS filter. Its key advantage over time-domain NLMS is **per-bin power normalization $1/R[k,\ell]$**. Speech energy is orders of magnitude higher at low frequencies than at high frequencies. Time-domain NLMS divides by broadband energy and stalls in a condition-number valley, whereas PBFDAF scales down strong bins and boosts weak bins for automatic spectral whitening.

Keep two strict safeguards in mind. First, **never skip error left-padding or weight right-zeroing**, or wrap-around artifacts inject false gradients that bias converged weights. Second, **near-zero training error on a single tone does not prove path identification**. Training a $9$-tap sparse path on a periodic tone drives training MSE down to $1.1\times 10^{-8}$, yet leaves $86.8\%$ relative tap error and $0.382$ broadband holdout MSE. Full adjoint projection proofs, single-block overshoot counterexamples, and STFT cross-band coupling proofs live in the Layer 2 manual [Advanced Acoustic Echo Cancellation (§2)](../deep-dives_en/aec-advanced-filters.md#2-overlap-save-adjoint-projection-proof-in-the-frequency-domain).

##### Smoothed Power Denominator, AUMDF Rotating Projection, and Streaming Pseudocode

On real speech, instantaneous power $\sum_q|X[k,\ell-q]|^2$ in quiet bins can drop near zero and trigger gradient spikes. Production engines smooth total partition power exponentially across blocks with $\gamma_{\mathrm{psd}}\in[0.85,0.95]$:

$$R_{\mathrm{psd}}[k,\ell]=\gamma_{\mathrm{psd}}R_{\mathrm{psd}}[k,\ell-1]+(1-\gamma_{\mathrm{psd}})\sum_{q=0}^{P-1}\bigl|X[k,\ell-q]\bigr|^2.$$

To avoid paying $2P$ extra transforms per block for full-partition projection, **Alternating Unconstrained Multidelay Filtering (AUMDF)**—used inside SpeexDSP—constrains partition $p=0$ every block and rotates through one tail partition $p_{\mathrm{rot}}=1+((\ell-1)\bmod(P-1))$ per block. Unselected partitions take unconstrained frequency updates, cutting inverse-FFT overhead by roughly $P/2$ while keeping convergence stable. The complete 50% overlap-save streaming loop flows as follows:

```text
New x_l (N,) + Prev x_{l-1} (N,) --> Concat 2N u_l --> rfft --> X[k,l] (F,)
                                                                    |
  +---- Push into P-stage ring buffer X_buf: [P, F] <---------------+
  v
Freq MAC: Q[k,l] = sum_{p=0}^{P-1} W_p[k,l] * X_buf[p,k]   (F = N + 1)
  |
  v  irfft(2N) --> drop first N (strip wrap), keep last N --> y_hat_l
Residual e_l = d_l - y_hat_l --> left-pad [0_N, e_l] --> rfft --> E[k,l]
  |
  v  Smoothed power R_psd[k,l] = gamma*R_psd + (1-gamma)*sum|X_buf|^2
Gradient: dW_p = mu * conj(X_buf[p]) * E / (R_psd + delta)
  |
  v  Constraint projection (C-PBFDAF all / AUMDF p=0 & p_rot):
     irfft(2N) --> zero last N taps --> rfft(2N) --> commit W_p[k,l+1]
```

The reference implementation below supports both full constraint (`constrained=True`) and AUMDF rotating projection. Remember one hard failure boundary: if external system latency exceeds total tail span $PN$, the true impulse response falls outside all $P$ partitions and ERLE stays at $0\ \mathrm{dB}$, making upstream bulk-delay alignment (§6.4 and §6.8.2) mandatory:

```python
import numpy as np

class AUMDFEchoCanceller:
    """50% overlap-save PBFDAF / AUMDF (N=64, 2N=128, F=65, 4 ms/block @ 16 kHz)."""
    def __init__(self, N=64, P=16, mu=0.5, gamma=0.9, delta=1e-6, constrained=False):
        self.N, self.N_fft, self.F, self.P = N, 2 * N, N + 1, P
        self.mu, self.gamma, self.delta, self.constrained = mu, gamma, delta, constrained
        self.x_prev = np.zeros(N, dtype=np.float64)
        self.X_buf = np.zeros((P, self.F), dtype=np.complex128)
        self.W = np.zeros((P, self.F), dtype=np.complex128)
        self.R_psd = np.full(self.F, 1e-4, dtype=np.float64)
        self.blk_idx = 0

    def process_block(self, x_blk, d_blk, step_scale=1.0):
        N, N_fft, P = self.N, self.N_fft, self.P
        u = np.concatenate([self.x_prev, x_blk])          # (2N,) overlap window
        self.x_prev = x_blk.copy()
        self.X_buf[1:] = self.X_buf[:-1]
        self.X_buf[0] = np.fft.rfft(u, n=N_fft)           # (F,)
        y_hat = np.fft.irfft(np.sum(self.W * self.X_buf, axis=0), n=N_fft)[N:]
        e_blk = d_blk - y_hat                             # drop first N samples
        E_f = np.fft.rfft(np.concatenate([np.zeros(N), e_blk]), n=N_fft)
        inst_pow = np.sum(np.abs(self.X_buf) ** 2, axis=0)
        self.R_psd = self.gamma * self.R_psd + (1.0 - self.gamma) * inst_pow
        inv_den = (self.mu * step_scale) / (self.R_psd + self.delta)
        p_rot = 1 + (self.blk_idx % max(P - 1, 1)) if P > 1 else 0
        for p in range(P):
            grad = np.conj(self.X_buf[p]) * E_f * inv_den
            if self.constrained or p == 0 or p == p_rot:
                g_t = np.fft.irfft(grad, n=N_fft)
                g_t[N:] = 0.0                             # zero last N invalid taps
                self.W[p] += np.fft.rfft(g_t, n=N_fft)
            else:
                self.W[p] += grad
        self.blk_idx += 1
        return e_blk, y_hat
```

**Compute check.** At $16\ \mathrm{kHz}$ with $L=1024$ ($64\ \mathrm{ms}$ tail), $N=64$, and $P=16$, time-domain NLMS uses $1024$ MACs/sample while AUMDF averages roughly $45$ operations/sample (over $20\times$ reduction), and per-bin whitening speeds convergence on speech by $3$–$5\times$. Tracks G05-2 and G05-3 in the opening clinic run this exact 20-partition ($160\ \mathrm{ms}$) PBFDAF structure with blind bulk-lag alignment.

<a name="sec-6-3"></a>

### 6.3 Nonlinear Echo and Loudspeaker Protection

Even a spotless linear filter hits a flat **residual floor** at high playback volumes. Physical hardware nonlinearities cause this ceiling. Micro-speaker suspensions stiffen at high excursion, voice coils leave the magnetic gap, amplifiers and limiters clip signal peaks, and plastic enclosures rattle.

Equation (6-2) can only synthesize linear combinations of past reference samples. Hardware distortion injects higher harmonics and intermodulation products outside that linear subspace. Even at the exact MMSE linear optimum, those orthogonal nonlinear components stay untouched inside $e[n]$ no matter how long $L$ grows.

![Figure 27: Nonlinear residual floor](../figures_en/fig27_aec_nonlinear.png)

![Figure 31: Residual after linear projection of a single-tone cubic nonlinearity](../figures_en/fig31_nonlinear_echo.png)

Read Figures 27 and 31 together. Figure 27(b) models odd-symmetric soft saturation via $y=\tanh(1.1x)/\tanh(1.1)$, which compresses an overdrive input $x=1.5$ down to $1.160$; this curvature pins linear ERLE to the flat ceiling in Figure 27(a). Figure 31 feeds a $500\ \mathrm{Hz}$ sine wave through cubic distortion $d[n]=x[n]+2x^3[n]$. Optimal linear gain wipes out the entire $500\ \mathrm{Hz}$ fundamental, leaving a lone $1500\ \mathrm{Hz}$ third harmonic (analytical ceiling $23.82\ \mathrm{dB}$; see [Exercise E06-06](#e06-06)).

**Explicit nonlinear modeling overview.** When subtracting distortion explicitly before post-filtering, engineers avoid $O(L^2)$ second-order Volterra filters and pick cascade models matching hardware order. Static nonlinearity before room reverberation forms a **Hammerstein ($N\to L$)** chain; the reverse is **Wiener ($L\to N$)**; three stages form **Wiener–Hammerstein ($L\to N\to L$)**.

A generalized Hammerstein filter maps the reference through $Q$ memoryless basis functions $\{\psi_q(x)\}$ into $Q$ parallel PBFDAF branches, using only $QL$ weights. Watch out for one numerical trap: **avoid raw monomial powers $\{x,x^3,x^5\}$**. On $[-1,1]$, $x$ and $x^3$ correlate at $0.9165$, pushing the 3-branch Gram matrix condition number to **$849.6$**.

Switching to orthogonal **Legendre polynomials**—$P_1(x)=x$, $P_3(x)=\frac{1}{2}(5x^3-3x)$, and $P_5(x)=\frac{1}{8}(63x^5-70x^3+15x)$—strips out linear correlation and drops the condition number to **$3.67$**. Always clamp $|x|\le 1$ before evaluation to prevent polynomial blow-up (see [Exercise E06-29](#e06-29)).

| Nonlinear Model | Structure | Complexity | Strengths & Limits |
|---|---|---|---|
| 2nd-order Volterra | Linear + quadratic cross-products | $O(L^2)$ | Models memory nonlinearity; parameter explosion, misses odd harmonics |
| Legendre Hammerstein | $\{P_1,P_3,P_5\}$ into PBFDAF | $O(QL)$ | Low condition number, fits PBFDAF cleanly; requires $\|x\|\le 1$ |
| Trigonometric (FLAF) | $\{\sin(\pi kx),\cos(\pi kx)\}$ | $O(QL)$ | Naturally bounded without overflow; suits wide dynamic swings |
| Spline adaptive (SAF) | FIR + piecewise cubic spline LUT | $O(L+4)$ | Updates only 4 control points/step; tracks sharp clipping well |
| Wiener–Hammerstein | $L\to N\to L$ three-stage cascade | $O(L_1+L_2)$ | Captures pre-filtering + room tail; prone to local minima |

**Smart PA protection and late reference tap-off (hardware root fix).** Modern smartphones and smart speakers use a **Smart PA** that monitors speaker terminal voltage and current (**IV-sense**) to estimate excursion and coil temperature. Near physical limits, Smart PA engages time-varying high-pass filters, dynamic compression, and peak limiters.

If the AEC taps its reference upstream of Smart PA DSP, all that time-varying limiting lands on the unknown echo side and crashes high-volume ERLE. Two hardware fixes cure the root cause. First, move the digital loopback tap downstream of protection limiting (criteria T4/T5 in §6.8.1). Second, tap **IV-sense terminal voltage or current** directly as the reference ([Shah et al., 2015](https://doi.org/10.1109/TASLP.2015.2425955)), absorbing both digital limiting and analog amplifier clipping into the known input.

![Figure 147: Amplifier static clipping curve, odd-harmonic linear AEC wall, and pre- vs. post-PA IV-sense reference tap ERLE comparison](../figures_en/fig147_amp_clipping_smartpa_tap.png)

Figure 147 connects nonlinear spectra to reference placement. The left panels show hard clipping ($\pm 0.8$) and soft clipping ($\tanh$) generating $3f_0,5f_0,7f_0$ harmonics beyond any linear FIR. Replay clip 4 of the G05 single-factor legacy contrast above: amplifier clipping cuts measured pre-double-talk ERLE from $9.23\ \mathrm{dB}$ down to $4.58\ \mathrm{dB}$. The right panels plot **simulated control curves** comparing pre-PA (tap A) against post-PA IV-sense (tap B), where moving the tap downstream lifts the full-drive linear ERLE ceiling by $+23.4\ \mathrm{dB}$.

<a name="sec-6-4"></a>

### 6.4 Bulk-Delay Alignment, Double-Talk Detection, and Foreground/Shadow Dual Filters

Before worrying about double-talk, verify an earlier prerequisite: **do the reference $x[n]$ and true echo $y[n]$ actually line up inside the causal filter window?**

Suppose buffering and acoustic flight create a bulk delay of $D$ samples, followed by $R+1$ samples of active room reverberation. Without alignment, a causal FIR needs $L\ge D+R+1$ taps, wasting the first $D$ taps on dead zeros. Delaying the reference by $D$ samples to $x_a[n]=x[n-D]$ devotes all $L\ge R+1$ taps to true reverberation. Never over-compensate: causal filters cannot predict the future. If the reference arrives **after** the acoustic echo, even ten thousand taps cancel zero decibels (see [Exercise E06-14](#e06-14)).

Production delay estimators such as WebRTC AEC3 avoid fragile positive-peak cross-correlation, which polarity inversion and multipath easily fool. Instead they run a three-stage pipeline. First, **downsample** ($16\ \mathrm{kHz}\to 2$ or $4\ \mathrm{kHz}$) to shrink search cost. Second, run **multi-window short matched NLMS filters** that handle inverted polarity and multipath, scoring candidates by error reduction. Third, apply **lag-histogram mode voting with hysteresis** to reject transient double-talk jumps.

![Figure 26: Delay alignment and double-talk freezing](../figures_en/fig26_aec_delay_dtd.png)

Figure 26 highlights both field pitfalls. In panel (a), true bulk delay is $300$ samples and the inverted negative peak lands near $306$ ($-1.00$), whereas the maximum positive peak shifts to $331$—always search **magnitude $|r|$** rather than signed positive peaks (see [Exercise E06-07](#e06-07)). Panel (b) tests a $128$-tap filter under $300$-sample delay: unaligned ERLE stalls near $2\ \mathrm{dB}$, while aligned ERLE jumps to $28\ \mathrm{dB}$. Panel (c) shows how adapting through synthetic double-talk corrupts weights and leaks echo afterward.

#### One-Step Double-Talk Kickoff: Why Must Weights Freeze?

An adaptive filter is blind to speech identity. It sees only residual magnitude $e[n]=d[n]-\hat y[n]$, unable to tell whether a spike came from a moving coffee mug or a local speaker interrupting. Leave adaptation unfrozen during double-talk, and **one single step** of loud near-end speech kicks a perfectly converged filter off the rails.

#### Worked Example 6-3: Kicking Converged Weight $w=0.5$ to $5.5$ in One Step

Let single-tap true path $h=0.5$ be perfectly matched by $w=0.5$, with $\mu=1.0$ and $\varepsilon_{\mathrm{nlms}}=0$. At step $n=10$, far-end plays $x=1.0$ while the near-end user interrupts loudly with $s=5.0$:

1. **Microphone mixture and a priori residual**: True echo is $y=0.5\times 1.0=0.5$, so $d=0.5+5.0=5.5$. The filter predicts $\hat y=0.5$, leaving $e=5.5-0.5=5.0$—pure, clean near-end speech.
2. **No DTD freeze—instant 1-step disaster**: Letting NLMS update launches the weight $11\times$ higher in one step:

   $$w_{\mathrm{new}}=0.5+1.0\times\frac{5.0\times 1.0}{1.0^2}=5.5.$$

3. **Next step—echo explodes $10\times$ louder**: At $n=11$, the local user stops ($s=0$) while far-end still plays $x=1.0$. True echo is $0.5$, yet the corrupted filter subtracts $\hat y=5.5$, blasting residual $e=0.5-5.5=-5.0$. **Next-step ERLE crashes to $20\log_{10}(0.5/5.0)=-20.0\ \mathrm{dB}$** ($10\times$ louder echo). With DTD freezing enabled, $w$ stays locked at $0.5$ and next-step residual hits zero.

![Figure 203: Double-talk kickoff effect kicking converged weight w=0.5 to 5.5 in a single step](../figures_en/fig203_aec_doubletalk_kickoff.png)

Reproduce Figure 203's one-step blow-up with these 10 lines of Python:

```python
import numpy as np

h_true, w, x, s_near, mu = 0.5, 0.5, 1.0, 5.0, 1.0
d = h_true * x + s_near                         # Microphone mix: 5.5
e = d - w * x                                   # A priori residual: 5.0 (clean near-end)
w_bad = w + mu * e * x / (x ** 2)               # No DTD: kicked to 5.5 in 1 step!
e_next = h_true * 1.0 - w_bad * 1.0             # Next step (s=0): explodes to -5.0
erle_bad = 20 * np.log10(abs(h_true) / abs(e_next))
print(f"Weight: {w} -> {w_bad} | Next residual: {e_next} | ERLE: {erle_bad:.1f} dB")
```

> **Verify both faults in one command**: Run `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --en --break no_dtd` to observe `w: 0.50 -> 5.50 | ERLE=-20.0 dB`. Run without `--break` to verify clean DTD freezing locking `w=0.50`.

Watch out for a subtle conceptual distinction. Under uncorrelated near-end speech ($\mathbb{E}[\vec x[n]s[n]]=\vec 0$), the **ensemble** MMSE optimum remains unbiased at $\vec h$. Online adaptation, however, follows the noisy instantaneous gradient $e[n]\vec x[n]$. Loud near-end speech inflates gradient variance by orders of magnitude, blowing weights apart at any finite step size (see [Exercise E06-11](#e06-11)).

**Classic double-talk detection (DTD) statistics.** Engineering has evolved three classic analytical detectors:

1. **Geigel amplitude ratio** ([Duttweiler, 1978](https://doi.org/10.1109/TCOM.1978.1094133)): When sliding reference peak $M[n]>T_x$ is active, compare microphone magnitude against the recent reference peak:

   $$M[n]=\max_{0\le j<L}\bigl|x_a[n-j]\bigr|,\qquad \xi[n]=\frac{|d[n]|}{M[n]}.\tag{6-6}$$

   Legacy telephone hybrids assumed at least $6\ \mathrm{dB}$ echo loss, motivating threshold $T=0.5$. In rooms, constructive multipath easily pushes pure echo past $0.5M$ and causes false triggers. Use Geigel only as a cheap coarse guard.

2. **Vector Benesty NCC recursion** ([Benesty et al., 2000](https://doi.org/10.1109/89.824701)): Normalized cross-correlation $\nu=\sqrt{\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}/\sigma_d^2}=\sqrt{\sigma_y^2/(\sigma_y^2+\sigma_s^2)}$ measures pure echo's share of microphone power. It equals $1$ in noiseless far-end single-talk and drops into $(0,1)$ during double-talk. Substituting current converged weights $\hat{\vec w}[n]\approx\mathbf R_{xx}^{-1}\vec r_{xd}$ avoids $O(L^3)$ inversion, reducing cost to one $O(L)$ inner product with $[0,1]$ clipping for cold starts and polarity flips:

   $$\begin{aligned}
   \hat{\vec r}_{xd}[n]&=\lambda_{\mathrm{dtd}}\hat{\vec r}_{xd}[n-1]+(1-\lambda_{\mathrm{dtd}})\,\vec x[n]d[n],\\
   \hat\sigma_d^2[n]&=\lambda_{\mathrm{dtd}}\hat\sigma_d^2[n-1]+(1-\lambda_{\mathrm{dtd}})\,d^2[n],\\
   \hat\nu^2[n]&=\frac{\hat{\vec r}_{xd}^\top[n]\,\hat{\vec w}[n]}{\hat\sigma_d^2[n]+\varepsilon_d},\qquad
   \tilde\nu[n]=\sqrt{\operatorname{clip}\bigl(\hat\nu^2[n],\,0,\,1\bigr)}.
   \end{aligned}\tag{6-7}$$

3. **Magnitude-squared coherence (MSC) and soft step sizes**: Per-bin coherence $\gamma_{xd}^2[k,\ell]=|\hat\Phi_{xd}[k,\ell]|^2/(\hat\Phi_{xx}[k,\ell]\hat\Phi_{dd}[k,\ell])\in[0,1]$ or residual-to-interference ratios continuously scale step sizes across $[0,1]$—converging in spirit with frequency-domain Kalman gating (§6.6.5) and SpeexDSP continuous learning rates (§6.8.2).

**Four failure modes of hard double-talk detectors.** First, **low-ERL smart-speaker deadlock**: when microphones sit centimeters from the speaker, physical coupling drops to $-12$ to $-15\ \mathrm{dB}$ ($|d|>4|x|$), so Geigel's $\mathrm{ERL}\ge 6\ \mathrm{dB}$ assumption permanently flags double-talk and freezes adaptation. Second, **path-change false lock**: waving a hand alters the room path, causing Benesty NCC and MSC to drop just like double-talk and stalling reconvergence. Third, **unaligned bulk delay or heavy noise** pushes correlation peaks out of window. Fourth, **boundary chatter**: smoothed detectors lag right after double-talk ends, requiring $100$–$250\ \mathrm{ms}$ hangover timers and dual-threshold hysteresis.

#### Industrial Flagship: WebRTC Foreground / Shadow Dual-Filter Architecture

Hard-threshold DTD always faces a painful dilemma. Set thresholds tight, and moving a coffee mug triggers a false double-talk freeze that locks the filter permanently. Set them loose, and real double-talk kicks weights off target. Modern engines led by **WebRTC AEC3**—whose upstream code evolved the older `Main / Shadow` names into `RefinedFilter / CoarseFilter`—solve this elegantly with a **Foreground / Shadow Dual Filter**.

One sentence captures the entire design. **Let an aggressive background shadow filter take risks and chase path shifts, while the foreground filter protects call audio—copying shadow weights to foreground only after multi-frame verification proves the shadow is genuinely better.**

![Figure 204: WebRTC Foreground/Shadow dual-filter decision workflow](../figures_en/fig204_webrtc_dual_filter_flow.png)

Figure 204 maps directly onto a crisp three-state decision rule. Let evaluation-window residual energies of the foreground and shadow filters be $E_{\mathrm{fg}}>0$ and $E_{\mathrm{sh}}\ge 0$, with reference-to-mic coherence $c_{xd}\in[0,1]$. Set copy gain threshold $\eta_{\mathrm{copy}}<1$ (e.g., $0.25$), divergence reset threshold $\eta_{\mathrm{reset}}>1$ (e.g., $2.0$), and single-talk coherence threshold $\tau_c$ (e.g., $0.8$):

$$\begin{aligned}
\text{Safe Copy }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
&\iff \bigl(E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}}\bigr)
      \land\bigl(c_{xd}\ge\tau_c\bigr),\\
\text{Recovery Reset }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
&\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
\end{aligned}\tag{6-8}$$

Test Eq. (6-8) across three field scenarios (numerical check in [Exercise E06-30](#e06-30), part 3):

- **Path change (object moved during STFE)**: Foreground residual spikes ($E_{\mathrm{fg}}=1.28$). The fast shadow filter tracks the new path within blocks ($E_{\mathrm{sh}}=0.08$) while single-talk coherence stays high ($c_{xd}=0.95\ge 0.8$). **Copy** triggers, safely updating foreground weights.
- **Sudden double-talk (shadow diverges)**: Aggressive step size lets near-end speech kick the shadow off track ($E_{\mathrm{sh}}=2.50>2.0\,E_{\mathrm{fg}}$), while foreground stays untouched and clean. The arbiter rejects copy and triggers **Reset**, restoring foreground weights into shadow (WebRTC AEC3 resets after $5$ consecutive worse blocks).
- **Accidental low residual during double-talk**: Even if a double-talk frame briefly hits $E_{\mathrm{sh}}<0.25\,E_{\mathrm{fg}}$, low coherence ($c_{xd}=0.30<0.8$) vetoes the copy. Both filters **hold steady**, blocking poisoned weights from reaching the foreground path.

<a name="sec-6-4-1"></a>

#### 6.4.1 Four-State Automatic DTD Experiment and the Echo-Tail Trap

The chapter's [double-talk state core](../codes/chapters/ch06/core/double_talk.py) slices aligned $x[n]$ and $d[n]$ into $10\ \mathrm{ms}$ ($B=160$) frames. After checking mean-removed RMS activity on both streams, it computes zero-lag absolute cross-correlation when both are active:

$$c_{xd}=\frac{\left|\sum_{b=0}^{B-1}\tilde x_b\tilde d_b\right|}{\sqrt{\sum_{b=0}^{B-1}\tilde x_b^2\sum_{b=0}^{B-1}\tilde d_b^2}}.\tag{6-9}$$

This yields five branches across four states: both quiet (silence), mic-only active (STNE), ref-only active (STFE), both active with high $c_{xd}$ (STFE), and both active with low $c_{xd}$ (double-talk). On a zero-lag-dominant path $h=[0.6,0.25]$, the [DTD demo script](../codes/chapters/ch06/aec_dtd_demo.py) classifies all 100 frames across five phases with zero errors, cutting double-talk echo residual RMS from $0.1492$ down to $0.0812$.

Heed two failure traps. First, shifting to a delayed-dominant path $h=[0.1,0.75]$ drops zero-lag scalar $c_{xd}$ to roughly $0.11$, misclassifying pure far-end echo as double-talk. Production detectors therefore span multiple taps or frequency bins. Second, beware the **pure echo-tail trap**: right after far-end playback stops, current reference is zero while $100\ \mathrm{ms}$ of room reflections still ring at the mic. Short-frame detectors falsely flag $10$ frames of "near-end single-talk"—never flush FIR history buffers or bypass linear subtraction during playback endings (see [Exercise E06-27](#e06-27)).

<a name="sec-6-5"></a>

### 6.5 Residual Echo Suppression (RES/CNG) and Learning-Based Hybrid AEC

Loudspeaker harmonics, late room tails beyond $L$ taps, and path-change transients prevent linear subtraction alone from making echo inaudible. Production full-duplex pipelines therefore cascade **Residual Echo Suppression (RES / NLP)** and **Comfort Noise Generation (CNG)**—or lightweight neural post-filters—behind the linear canceller.

![Figure 205: Hybrid AEC cascade overview combining linear PBFDAF, beamforming, neural RES, and comfort noise generation](../figures_en/fig205_aec_hybrid_cascade_res.png)

Figure 205 lays out the four-stage industrial backbone. Panel (a) shows the golden cascade: **01 Multi-channel linear PBFDAF (strips 20–30 dB linear echo while preserving inter-mic phase) → 02 Spatial beamforming → 03 Neural RES (clears nonlinear distortion and late tails) → 04 Comfort noise CNG**. Panel (b) reveals why stage 4 matters: RES alone carves $-80\ \mathrm{dBFS}$ dead-air holes between utterances, causing audible pumping. Adding CNG restores a smooth $-55\ \mathrm{dBFS}$ ambient floor for natural speech transitions.

<a name="sec-6-5-1"></a>

#### 6.5.1 Frequency-Domain Residual Echo Suppression (RES) and Comfort Noise (CNG)

At STFT or block-frequency bin $[k,\ell]$, the linear residual spectrum decomposes as $E[k,\ell]=S[k,\ell]+E_{\mathrm{res}}[k,\ell]+V[k,\ell]$. Denoting nonnegative power spectral densities (PSDs) by $\hat\Phi$, short-time independence gives $\hat\Phi_{ee}[k,\ell]=\hat\Phi_{ss}[k,\ell]+\hat\Phi_{e_{\mathrm{res}}}[k,\ell]+\hat\Phi_{vv}[k,\ell]$.

Estimate residual echo PSD $\hat\Phi_{e_{\mathrm{res}}}[k,\ell]$ from replica-residual coherence $\gamma_{\hat ye}^2[k,\ell]\hat\Phi_{ee}[k,\ell]$, or via linear power ratio $|\hat Y[k,\ell]|^2/\widehat{\mathrm{ERLE}}_{\mathrm{lin}}[k,\ell]$ plus late exponential tails and clipping margin. Always divide by linear power ratio $10^{\mathrm{dB}/10}\ge 1$, never by the dB figure itself.

Apply frequency-domain Wiener gain $G_{\mathrm{RES}}[k,\ell]$ with over-subtraction factor $\alpha\ge 1$ and minimum floor $G_{\min}\in(0,1)$. Where suppression digs deep, inject zero-mean, unit-power, conjugate-symmetric random phase spectrum $U[k,\ell]$ as comfort noise:

$$\begin{aligned}
G_{\mathrm{RES}}[k,\ell]
&=\max\!\left(G_{\min},\;
  1-\alpha\frac{\hat\Phi_{e_{\mathrm{res}}}[k,\ell]}{\hat\Phi_{ee}[k,\ell]}\right),\\
\hat S_{\mathrm{out}}[k,\ell]
&=G_{\mathrm{RES}}[k,\ell]\,E[k,\ell]
  +\sqrt{\max\!\bigl(0,\,1-G_{\mathrm{RES}}^2[k,\ell]\bigr)\,\hat\Phi_{vv}[k,\ell]}\,U[k,\ell].
\end{aligned}\tag{6-10}$$

Two core physics rules sit inside Eq. (6-10):

- **Wiener shrinkage and floor guard**: When $\hat\Phi_{vv}=0$, $\alpha=1$, and $G_{\mathrm{RES}}>G_{\min}$, Eq. (6-10) reduces to the a priori SER Wiener gain $\xi_{\mathrm{RES}}/(1+\xi_{\mathrm{RES}})$. Subtracting $\hat\Phi_{vv}$ in the numerator as well gives joint echo-and-noise Wiener suppression (see [Exercise E06-32](#e06-32)). Raising $\alpha$ ($1.2$–$2.0$) tightens suppression; setting $G_{\min}$ (e.g., $0.1$, or $-20\ \mathrm{dB}$) curbs musical noise.
- **Why CNG uses $\sqrt{1-G^2}$ instead of $1-G$**: Uncorrelated noise adds in **power (amplitude squared)**, not amplitude. Plug in $G=0.6$: residual noise retains $0.6^2=0.36$ of original power, leaving a $1-0.36=0.64$ power gap whose amplitude weight is $\sqrt{0.64}=0.8$ ($0.6^2+0.8^2=1$). Using $1-0.6=0.4$ drops total noise power by nearly $3\ \mathrm{dB}$ and creates audible breathing (compare clips 5 and 6 in the G05 clinic).

**One-bin hand check.** Set $\alpha=1.2$, $G_{\min}=0.1$, $\hat\Phi_{ee}=1.0$, and ignore noise. In an echo-dominated bin ($\hat\Phi_{e_{\mathrm{res}}}=0.8$), raw gain $1-1.2\times 0.8=0.04$ clamps at $G_{\mathrm{RES}}=0.10$ ($-20\ \mathrm{dB}$), and CNG fills $\sqrt{1-0.1^2}\approx 0.995$ of ambient noise. In a speech-dominated bin ($\hat\Phi_{e_{\mathrm{res}}}=0.1$), gain reaches $G_{\mathrm{RES}}=0.88$ ($-1.1\ \mathrm{dB}$), passing near-end speech nearly intact.

When tuning, always bypass RES first to maximize linear AEC performance. Only then adjust $\alpha$ and $G_{\min}$ to balance leakage, double-talk fidelity, and ambient smoothness.

<a name="sec-6-5-2"></a>

#### 6.5.2 Learning-Based Hybrid AEC and Neural Kalman Filters

Why does industry favor a **"linear AEC + lightweight neural RES" hybrid** over feeding raw mic and reference straight into a black-box neural network? One $-20\ \mathrm{dB}$ SER calculation settles the debate.

At $-20\ \mathrm{dB}$ SER, echo power is $100\times$ higher than near-end speech. If a phase-aligned linear canceller achieves even $90\%$ amplitude accuracy ($\hat Y=0.9Y$), waveform subtraction leaves $0.1Y$—dropping echo power by $99\%$ and lifting local SER from $-20\ \mathrm{dB}$ to $0\ \mathrm{dB}$. A small neural RES cleans up the rest effortlessly. By contrast, a real spectral gain $g\in[0,1]$ without waveform subtraction scales $gS$ and $gY$ identically, leaving local SER frozen: cutting echo by $40\ \mathrm{dB}$ destroys $40\ \mathrm{dB}$ of near-end speech too.

![Figure 19: AEC system processing pipeline](../figures_en/fig19_aec_pipeline.png)

Figure 19 separates these two engineering boundaries. Panel (a) shows the transparent linear front end (delay alignment, linear adaptive filter, and double-talk control). Panel (b) cascades a learned post-filter (or analytical RES + CNG) onto linear residual $e[n]$. Production sign-off should always log both the linear tap $e[n]$ and the final enhanced output separately.

Microsoft AEC Challenge benchmarks confirm a clear industry consensus: **ERLE alone misses double-talk naturalness and downstream ASR impact.** Between 2021 and 2026, neural and hybrid AEC evolved along three main tracks. First, **hybrid physics-plus-neural** designs keep linear filtering intact and replace hand-tuned step sizes or Kalman gains with tiny networks (NKF, Meta-AF, PercepNet, EchoFree, VS-TF NLMS). Second, **end-to-end self-aligning** models fold delay alignment and nonlinear cancellation into one network (DTLN-aec, Align-CRUSE, DeepVQE, Align-ULCNet, Mamba-Masking). Third, **full-duplex speech LLM front ends** target millisecond barge-in with observation addition (OA) guards. Broader multi-year tracker tables stay synchronized in the Layer 4 [Living Ecosystem Yearbook (§1.3)](../ecosystem/frontiers_EN.md#sec-aec-frontiers).

| Architecture | Representative Paradigm | Inspectable Internals | Trade-Offs & Typical Use |
|---|---|---|---|
| **Hybrid physics-neural** | PBFDAF/Kalman + neural gain or light RES (NKF / PercepNet / EchoFree / VS-TF NLMS) | Taps, delay, linear ERLE all visible | Over-aggressive RES clips word onsets; top choice for conferencing, speakers, and edge DSP |
| **End-to-end self-align** | Dual encoders + cross-attention align + complex mask/CCM (DTLN-aec / DeepVQE / Align-ULCNet) | Soft alignment map visible; no explicit FIR taps | Fails beyond max lag window $d_{\max}$; strong on PC clients and high-nonlinearity devices |
| **Full-duplex LLM front end** | Linear AEC + anti-self-barge-in gate/PWF + OA floor (feeding Speech LLMs) | Linear residual, active ratio, and OA floor visible | Too-low floor hurts neural codec tokens; too-high floor leaks self-interruption echo |

##### Hybrid Physics-Neural Track: NKF-AEC (5.3K Complex-GRU Kalman) and Meta-AF

Classical frequency-domain Kalman filters (§6.6.5) struggle because state covariance $\mathbf P$, process noise $\mathbf Q$, and double-talk disturbance variance $\Psi_e$ are hard to estimate accurately in live rooms. **Neural Kalman Filtering (NKF-AEC)**—by Yang, Jiang et al. ([`arXiv:2207.11388`](https://arxiv.org/abs/2207.11388)), surveyed alongside state-space AEC in Seidel et al. ([`arXiv:2501.16367`](https://arxiv.org/abs/2501.16367))—preserves the linear frequency-domain loop and uses one tiny bin-shared complex GRU (`KGNet`) to track covariance dynamics and predict the complex Kalman gain $\vec k[k,\ell]\in\mathbb C^L$:

```text
16 kHz STFT (FFT=1024, Hop=256 -> F=513 bins, L=4 taps)
  Linear forward: E[k,l] = D[k,l] - x^T[k,l] * h_hat[k,l-1]
    |
    v Stack 9-dim complex features [x(4), dh_hat(4), E(1)] -> [B*513, 1, 9]
  ComplexFC(9 -> 18) + PReLU
    |
    v 2x ComplexGRU(hidden = L^2 + 2 = 18)  (shared across bins)
  ComplexFC(18 -> 18) + PReLU -> ComplexFC(18 -> 4) -> Kalman gain k[k,l]
    |
    v Closed-loop update: h_hat[k,l] = h_hat[k,l-1] + k[k,l]*E[k,l] -> iSTFT
```

Choosing hidden size $L^2+2=18$ has an exact statistical reason: an $L\times L$ error covariance matrix plus scalar observation disturbance variance and state transition coefficient spans $L^2+2$ minimal degrees of freedom. Training runs truncated backpropagation through time (TBPTT) across the recursive weight updates so residual $E[k,\ell]$ matches clean near-end spectrum $S[k,\ell]$.

On edge budgets, NKF-AEC sets a compact benchmark. Algorithmic latency is **`64 ms`** ($1024$-point window, $256$-point hop) with only **`5.3K` real parameters** (`20.7 KiB` FP32; ~`5.3 KB` INT8) and single-core CPU **`RTF = 0.09`**. Explicit streaming state totals just **`176.3 KiB`** (`h_hat: [513, 4]` `16.0 KiB`, `x_buf: [513, 4]` `16.0 KiB`, and 2-layer complex GRU state `gru_h: [2, 513, 18]` `144.3 KiB`), fitting directly in DSP SRAM. On real moving double-talk blind clips from [`arXiv:2207.11388`](https://arxiv.org/abs/2207.11388), [official demos](https://fjiang9.github.io/NKF-AEC/), and [`fjiang9/NKF-AEC`](https://github.com/fjiang9/NKF-AEC), NKF beats classical TFDKF (baseline FST ERLE `24.50 dB`, path-change FST-EPC `18.62 dB`) in both reconvergence and PESQ using under `1%` of typical neural parameter budgets. In tracks **G05-4 and G05-5** above, NKF-AEC maintains and lifts SRMR clarity from `19.85 dB` to `19.89 dB`.

A closely related paradigm is **Meta-AF** by Casebeer et al. ([`arXiv:2204.11942`](https://arxiv.org/abs/2204.11942); code at [`adobe-research/MetaAF`](https://github.com/adobe-research/MetaAF)). Meta-AF keeps exact PBFDAF overlap-save convolution underneath for zero speech artifacts, feeding normalized physical gradients $\nabla[k,\ell]=-X^*[k,\ell]E[k,\ell]$ into a bin-shared `fGRU` meta-optimizer that predicts $\Delta W_p[k,\ell]$ before overlap-save projection. Trained via TBPTT, it supports both supervised AEC and label-free self-supervised adaptation across five adaptive-filtering tasks. **Shared failure boundary**: both NKF and Meta-AF update linear taps only, so severe amplifier clipping still calls for a lightweight downstream RES stage.

![Figure 273: Architecture comparison of NKF-AEC neural Kalman filtering and Meta-AF learned step-size updates](../figures_en/fig273_nkf_aec_and_metaaf_arch.png)

Figure 273 is independently redrawn from Yang et al. (2022, `arXiv:2207.11388`) and Casebeer et al. (2023, `arXiv:2204.11942`) to compare two physics-neural hybrid filters. The top panel shows NKF-AEC predicting Kalman gains via a bin-shared `5.3K` complex GRU, while the bottom panel shows Meta-AF updating PBFDAF weights with a shared `fGRU` meta-optimizer under overlap-save projection.

##### Classical Neural Baselines: PercepNet-AEC, DTLN-aec, and DeepVQE / DeepVQE-S

Removing amplifier clipping, cabinet rattle, and ultra-long reverb tails together requires neural post-filtering or end-to-end complex modeling. Three milestone architectures anchor industrial design:

1. **PercepNet-AEC** (Valin et al., [`arXiv:2102.05245`](https://arxiv.org/abs/2102.05245), ICASSP 2021 AEC Challenge winner): Cascades a lightweight linear frequency-domain AEC with an ERB-band causal Conv/GRU post-filter and pitch comb filter. Operating at $10\ \mathrm{ms}$ hop ($\le 40\ \mathrm{ms}$ total latency), it trains on a first-plus-second-order perceptual band gain loss $\mathcal L_g=\sum_b\mathcal D(g_b,\hat g_b)+\lambda_4\sum_b[\mathcal D(g_b,\hat g_b)]^2$. Compressing frequencies to ERB bands eliminates musical noise while comb filtering cleans valleys between pitch harmonics at **`~5.2%`** (`4%`–`5.5%`) of one x86 CPU core.
2. **DTLN-aec** (Westhausen & Meyer, [`arXiv:2010.14337`](https://arxiv.org/abs/2010.14337); MIT code [`breizhn/DTLN-aec`](https://github.com/breizhn/DTLN-aec)): Pioneering pure-neural end-to-end baseline. Stage 1 concatenates $16\ \mathrm{kHz}$ STFT magnitudes `|D|` and `|X|` ($512$-point window, $128$-point hop, **`32 ms`** latency) through two causal LSTMs to predict a magnitude mask. Stage 2 encodes reconstructed frames and far-end frames via `Conv1D(512->256)` into two more causal LSTMs for implicit phase and nonlinearity repair. Shipped in `1.8M / 3.9M / 10.4M` TFLite tiers ($U=128/256/512$), the 512-unit tier runs at **`0.97 ms/frame` (`RTF ≈ 0.12`)** on Intel i5-6600K with ~`16 KiB` LSTM state, but lacks explicit delay alignment and leaks under large or shifting sound-card lags.
3. **Align-CRUSE** ([`arXiv:2208.11308`](https://arxiv.org/abs/2208.11308); [official demo](https://ristea.github.io/aec-align-cruse/)) and **DeepVQE / DeepVQE-S** (Indenbom et al., [`arXiv:2306.03177`](https://arxiv.org/abs/2306.03177), Interspeech 2023): To replace fragile external cross-correlation delay estimators under low SER and multipath, Microsoft embedded a cross-attention **`AlignBlock`** between dual U-Net encoders and finished with a **`3x3` causal Complex Convolving Mask (CCM)** unifying AEC, noise suppression, and dereverberation:

```text
Mic d[n] -> STFT [B,2,257,T] -> Enc1..2 [B,128,F2,T] --+
Ref x[n] -> STFT [B,2,257,T] -> FarEnc  [B,128,F2,T] --+-> AlignBlock
                                                       | (lag 0..d_max)
  score(t,d) = <Q(t), K(t-d)> / sqrt(d_k) -> softmax_d -> Aligned far feat
    |
    v Concat [X_mic_enc2, X_far_aligned] -> Enc3..5 -> Causal GRU -> Dec1..5
  Predict 3x3 causal CCM: M_ccm(f,t,df,dt), df in [-1,1], dt in [0,2]
    |
    v S_hat[k,l] = sum_{df,dt} M_ccm * X_mic[k+df, l-dt] -> iSTFT -> Output
```

Trained with power-compressed complex spectrum loss ($c=0.3$) plus echo penalty, DeepVQE locks algorithmic latency at **`20 ms`** ($10\ \mathrm{ms}$ hop). Streaming state holds the far-end key/value ring buffer `far_kv_buf: [1, C', F2, d_max]` covering up to **`1.0 s`** of unknown lag or delay jumps, causal GRU state, and two past complex frames. On Intel i7-11370H, full DeepVQE (`~7.5M`) takes `3.66 ms/frame`, whereas production **DeepVQE-S** shrinks to **`0.59M`** parameters and **`0.14 ms/frame` (`RTF ≈ 0.014`)**, scoring **`0.821`** on ICASSP 2023 AEC Challenge blind tests and shipping inside **Microsoft Teams**. Loopback delays exceeding $d_{\max}$ still require external buffering.

![Figure 274: DeepVQE AlignBlock cross-frame alignment and 3x3 causal Complex Convolving Mask architecture](../figures_en/fig274_deepvqe_alignblock_ccm_arch.png)

Figure 274 is independently redrawn from Indenbom et al. (2023, `arXiv:2306.03177`) to unpack DeepVQE under a `20 ms` causal budget. Panels (a)–(c) detail the dual-encoder streaming buffers, the cross-attention `AlignBlock` covering up to `1.0 s` of unknown delay, and the `3x3` causal CCM equation alongside Full and S-tier footprints.

##### End-to-End Self-Alignment and Ultra-Light Breakthroughs: Align-ULCNet, EchoFree, and VS-TF NLMS (2024–2026)

From 2024 through 2026, research focused on fitting 1-second soft alignment, severe nonlinearity handling, and joint recursive training into sub-million embedded budgets:

1. **Align-ULCNet** (Shetu, Habets et al., [`arXiv:2410.13620`](https://arxiv.org/abs/2410.13620); [official demo](https://fhgainr.github.io/alignulcnet-aenr/)): Feeds linear/Kalman residuals into an ultra-light dual-branch encoder using **Channel-wise Subsampled Feature Rearrangement (C-SamFR)** for narrowband robustness and latent-space cross-attention **Time Alignment (TA)** to survive delay jumps even when the linear front end loses lock:

```text
Mic d[n] + Ref x[n] -> [Linear / Kalman Front End] -> Residual e[n]
  | Low-latency STFT (<=20 ms) + power compression (c=0.3)
  +-- Near+Res [B,4,F,T] -> C-SamFR + causal sep Conv -> Z_near [B,C,F',T]
  +-- Far Ref  [B,2,F,T] -> Light causal Conv encoder -> Z_far  [B,C,F',T]
        |
        v Latent Time Alignment TA (Cross-Attention over d in [0, d_max-1])
  Concat [Z_near, Z_far_aligned] -> ULCNet freq/time causal GRU -> Decoder
        |
        v Predict CRM -> inverse power compression + iSTFT -> Clean s_hat[n]
```

Training minimizes a power-compressed magnitude and complex spectrum loss ($c=0.3$):

$$\mathcal{L}_{\mathrm{comp}}=(1-\alpha)\,\bigl\||S|^c-|\hat S|^c\bigr\|_2^2+\alpha\,\bigl\||S|^c e^{\mathrm{j}\theta_S}-|\hat S|^c e^{\mathrm{j}\theta_{\hat S}}\bigr\|_2^2.$$

Using just **`0.69M` parameters and `100 MMACs/s`** under $\le 20\ \mathrm{ms}$ causal latency, hybrid Align-ULCNet reaches **EMOS Echo `≈ 4.60`** and **EMOS Noise `≈ 4.77`**. On the `39.0 s` real AEC-Challenge nonlinear large-delay double-talk demo clip (`3b096944-fb83-4580-9eda-c903895c3c81_doubletalk`) hosted on the [Align-ULCNet official page](https://fhgainr.github.io/alignulcnet-aenr/), the linear error signal `err` (RMS `0.01507`) still leaks substantial unaligned playback and `ULCNet-AENR` leaves low-frequency residue, whereas latent-aligned **Align-ULCNet** strips out the unsynchronized nonlinear echo while preserving near-end speech envelope.

![Figure 299: Official Align-ULCNet diagram for lightweight delay alignment and joint noise/echo suppression](../figures_en/fig299_paper_align_ulcnet.png)

Figure 299 reproduces the official paper diagram (Shetu et al., `arXiv:2410.13620`, Fig. 1, CC BY 4.0) showing the two-stage low-complexity Align-ULCNet architecture. Stage 1 extracts dual-stream C-SamFR features and absorbs lag jumps via latent Time Alignment before Stage 2 refines the complex near-end spectrum.

2. **EchoFree** (X. Li et al., [`arXiv:2508.06271`](https://arxiv.org/abs/2508.06271)): Maps linear adaptive residuals onto **Bark perceptual bands** processed by a **`278K`-parameter / `30 MMACs/s`** causal Bark-band U-Net. Two-stage **self-supervised learning (SSL) distillation** uses a frozen speech foundation teacher during training—with zero teacher cost at inference—to approach DeepVQE-S AECMOS at under half the parameter count.
3. **Constrained Recursive VS-TF NLMS** (H. Zhang, M. Yu, D. Yu et al., [`arXiv:2610.09655`](https://arxiv.org/abs/2610.09655), IWAENC 2026): Uses one **`~253K`-parameter** multi-output causal network to jointly predict variable step sizes $\mu[k,\ell]$, state-transition factors $\alpha[k,\ell]$, and residual suppression masks $M_{\mathrm{res}}[k,\ell]$:

$$W_l[k,\ell]=\alpha[k,\ell]W_l[k,\ell-1]+\mu[k,\ell]\frac{X[k,\ell-l]\,E^*[k,\ell]}{\|\vec X[k,\ell]\|_2^2+\varepsilon_{\mathrm{nlms}}},\qquad \hat S[k,\ell]=M_{\mathrm{res}}[k,\ell]\,E[k,\ell].$$

Unconstrained joint backpropagation through recursive filters often lets gradients take shortcuts and diverge filter taps. Adding an explicit **linear-output upper-bound penalty** stabilizes end-to-end training:

$$\mathcal{L}_{\mathrm{total}}=\mathcal{L}_{\mathrm{enh}}(\hat S,S)+\lambda_{\mathrm{con}}\max\!\Bigl(0,\;\mathcal{L}_{\mathrm{lin}}(E,S_{\mathrm{lin}})-\tau_{\mathrm{ub}}\Bigr).$$

Alongside this hybrid branch, **Mamba-Masking** (Mishaly et al., [`arXiv:2502.01185`](https://arxiv.org/abs/2502.01185)) replaces recurrent blocks with $O(T)$ causal selective state-space blocks to capture long-horizon reference-to-mic phase dynamics.

![Figure 275: EchoFree ultra-light Bark-band AEC and variable-step VS-TF NLMS constrained recursive architecture](../figures_en/fig275_echofree_and_vstfnlms_arch.png)

Figure 275 is independently redrawn from Li et al. (2025, `arXiv:2508.06271`) and Zhang et al. (2026, `arXiv:2610.09655`) to contrast two ultra-light hybrid designs. The top panel shows EchoFree compressing its Bark-band U-Net to `278K` parameters via training-only SSL distillation, while the bottom panel shows VS-TF NLMS predicting step sizes, forgetting factors, and residual masks under an upper-bound linear loss.

##### Millisecond Barge-In for Full-Duplex Speech LLMs and G15 Real-Hardware Clinic

When the remote end becomes a native full-duplex speech LLM—such as dual-stream **Moshi** ([`arXiv:2410.00037`](https://arxiv.org/abs/2410.00037)) or frozen-backbone **Freeze-Omni** ([`arXiv:2411.00774`](https://arxiv.org/abs/2411.00774), ICML 2025) evaluated on **Full-Duplex-Bench** (Lin et al., [`arXiv:2503.04721`](https://arxiv.org/abs/2503.04721), ASRU 2025)—hands-free AEC faces two opposing traps:

- **Trap 1: Self-interruption loops.** Under loudspeaker playback, leaking even $-20\ \mathrm{dB}$ of AI voice for $100\ \mathrm{ms}$ fools streaming VAD or the LLM listening stream into thinking the human interrupted, halting playback in a loop. **Mobile full-duplex AEC + Post-Wiener Filtering (PWF)** (Jiang & Tian, [`arXiv:2508.07561`](https://arxiv.org/abs/2508.07561), ICASSP 2025) pairs a progressive-learning small-footprint backbone with $G_{\mathrm{PWF}}[k,\ell]=\max\!\bigl(\hat\psi_s/(\hat\psi_s+\beta\hat\psi_{\mathrm{echo}}+\varepsilon_{\mathrm{reg}}),\,G_{\min}\bigr)$ to cut VAD false alarms without hurting ASR word accuracy.
- **Trap 2: Over-aggressive gating destroys neural codec tokens.** Neural audio codecs such as Mimi rely on unvoiced onsets, breaths, and laughter cues. Slamming the post-filter floor down to `0.02` ($-34\ \mathrm{dB}$) silences echo but clips human barge-in word onsets and corrupts discrete tokens. Enforcing an **Observation Addition (OA) fidelity floor $\gamma_{\mathrm{oa}}$** protects paralinguistic cues:

$$\hat S_{\mathrm{oa}}[k,\ell]=\max\!\bigl(G_{\mathrm{gate}}[k,\ell],\,\gamma_{\mathrm{oa}}\bigr)\,E[k,\ell],$$

or blending $\hat S_{\mathrm{oa}}=(1-\gamma_{\mathrm{oa}})\hat S_{\mathrm{enh}}+\gamma_{\mathrm{oa}}E$ preserves clean onset envelopes for downstream speech tokenizers.

Listen directly to the **Real Full-Duplex High-Overlap Barge-In Clinic (Group G15, 3 WAV + 3 WebP, zero Oracle)** built from real AEC-Challenge overlapping double-talk under a shared export gain (see the [v3 clinic metadata manifest](../assets/real_audio_clinic_v3/MANIFEST.json)), comparing OA floor `0.16` against an over-aggressive `0.02` hard gate:

| G15 Real Full-Duplex Barge-In Track | Waveform & Spectrogram | Measured Settings & Diagnostic Takeaway |
|---|---|---|
| [G15-1 Raw Mic Without AEC](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g15_fullduplex_raw_mic.webp) | 6.0 s real overlapping capture (RMS `-19.76 dBFS`); uncancelled playback triggers false self-barge-in |
| [G15-2 Blind AEC + SFM Gate + OA Fidelity](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g15_aec_plus_oa_bargein_gate.webp) | Blind 160 ms AEC + energy/flatness gate + **OA floor `0.16`** (10-frame hangover) preserves **`56.3%`** active speech |
| [G15-3 Over-Aggressive Hard Gate Failure](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g15_over_aggressive_gate_hurt.webp) | High threshold + **`0.02` floor** (2-frame hangover) drops retention to **`37.4%`**, clipping onsets and breaths |

##### Neural AEC Training Simulation Chain and 2021–2026 Selection Matrix

Deploying neural or hybrid AEC across diverse consumer hardware demands realistic training synthesis. Pipelines mix **Microsoft AEC-Challenge real recordings** with synthetic rooms ($T_{60}\in[0.1,1.0]\ \mathrm{s}$), inject **loudspeaker distortion chains** (hard clipping, $\tanh$/sigmoid saturation, polynomial harmonics, and micro-speaker high-pass roll-off), randomize **$0$–$1000\ \mathrm{ms}$ bulk lags, mid-utterance delay jumps, and mild clock drift**, and train with **power-compressed complex spectrum loss ($c=0.3$) plus echo penalties** (or constrained recursive losses). Model selection must score STFE, STNE, multi-SER double-talk, and movement jointly via AECMOS and ASR WER.

![Figure 234: Hybrid neural AEC physical training pipeline, composite loss, and causal streaming inference flow](../figures_en/fig234_neural_aec_train_infer_flow.png)

Figure 234 links the offline physical training simulator to the online causal inference loop for neural and self-aligning AEC. The upper path synthesizes loudspeaker clipping, dynamic RIRs, random buffer offsets, and multi-term composite losses, while the lower path contrasts phase-preserving hybrid neural Kalman filtering against self-aligning backbones.

The table below consolidates classical production engines and 2021–2026 neural/hybrid flagships:

| Engine / Model | Architecture Paradigm | Causal Latency | Size & Measured Compute / State | Reported Benchmark Result | Primary Target Deployment |
|---|---|---:|---|---|---|
| **WebRTC AEC3** | Matched lag + dual PBFDAF + RES/CNG | $4$–$10\ \mathrm{ms}$ | Pure DSP, `< 2%` single-core CPU | Global RTC & browser baseline | Desktop/mobile conferencing & LLM base |
| **SpeexDSP AUMDF** | Rotating MDF + Valin variable step | $8$–$16\ \mathrm{ms}$ | Tiny RAM/CPU, fixed-point friendly | Lock-free low-ERL hands-free | Ultra-low-cost MCU & embedded audio |
| **DTLN-aec** (`2010.14337`) | STFT + Conv1D dual causal LSTM | $32\ \mathrm{ms}$ | `1.8M–10.4M`; 512: `0.97 ms/f` (`RTF 0.12`) | Ready-to-run TFLite neural baseline | Compact prototypes with fixed low lag |
| **PercepNet-AEC** (`2102.05245`) | Linear AEC + ERB Conv/GRU + comb | $\le 40\ \mathrm{ms}$ | `~5.2%` of one x86 CPU core | **ICASSP 2021 AEC Challenge winner** | Natural-sounding CPU conferencing |
| **NKF-AEC** (`2207.11388`) | Linear freq + `5.3K` complex GRU | $64\ \mathrm{ms}$ | **`5.3K`** (`20.7 KiB`); `RTF 0.09`; `176.3 KiB` state | Beats TFDKF on path shifts & DT | SRAM-tight DSP tracking (pair with RES) |
| **DeepVQE-S** (`2306.03177`) | Dual enc + 1 s `AlignBlock` + 3x3 CCM | $20\ \mathrm{ms}$ | **`0.59M`**; i7 **`0.14 ms/f`** (`RTF 0.014`) | ICASSP 2023 blind **`0.821`**; Teams | High-nonlinearity jittery PC/mobile clients |
| **Align-ULCNet** (`2410.13620`) | Linear + C-SamFR + latent TA | $\le 20\ \mathrm{ms}$ | **`0.69M` / `100 MMACs/s`** | **EMOS Echo `4.60` / Noise `4.77`** | Embedded edge & band-limited telephony |
| **EchoFree** (`2508.06271`) | Linear + Bark U-Net + SSL distill | $\le 20\ \mathrm{ms}$ | **`278K` / `30 MMACs/s`** | Approaches DeepVQE-S at half size | Ultra-low-power IoT & edge CPU hybrid |
| **VS-TF NLMS** (`2610.09655`) | Multi-head net + constrained recursive | $\le 20\ \mathrm{ms}$ | **`~253K`** params; tens of KiB state | IWAENC 2026; beats unconstrained | Tiny end-to-end differentiable physics loop |
| **AEC3 + PWF/OA** (`2508.07561`) | Linear AEC + fidelity Wiener/OA gate | $\le 20\ \mathrm{ms}$ | Light post-filter (`< 3 KiB` PWF state) | G15 OA 0.16 retains `56.3%` active | Full-duplex Speech LLM millisecond barge-in |

<a name="sec-6-5-3"></a>

#### 6.5.3 Personalized AEC (pAEC) and Privacy Compliance Boundaries

In open offices or living rooms, **Personalized AEC (pAEC)** uses an enrolled target speaker embedding $\vec e_{\mathrm{enroll}}$ to suppress nearby interfering talkers alongside loudspeaker echo (sharing roots with target speaker extraction in [§8.6](08_speech-separation.md#sec-8-6) and [§15.1–§15.2](15_target-extraction-diarization.md#sec-15-1)). Match quality between frame embedding $\vec e_t$ and enrolled voiceprint uses normalized cosine similarity:

$$c=\frac{\vec e_t^\top\vec e_{\mathrm{enroll}}}{\|\vec e_t\|_2\,\|\vec e_{\mathrm{enroll}}\|_2}.\tag{6-11}$$

In modern real-time pipelines, **Joint PSE-AEC (E3Net)** by Eskimez, Yoshioka et al. ([`arXiv:2211.02773`](https://arxiv.org/abs/2211.02773), ICASSP 2023) merges speaker conditioning and echo cancellation into one end-to-end model, avoiding the doubled framing latency and error accumulation of cascading separate AEC and PSE blocks:

```text
Mic (20ms/320, hop 10ms) -> F_mic filterbank (2048-d) --+
Ref (same framing)       -> F_far encoder (256-d)     --+-> 4x Causal LSTM
Enroll (15-25s, offline) -> Frozen emb (128->768-d)   --+ (FiLM modulation)
                                                            |
     Target enrolled voice only (echo + noise + bystander stripped) <---+
```

Keeping algorithmic latency at $\le 20\ \mathrm{ms}$ with zero online enrollment cost, joint modeling proved decisive in ICASSP 2023 AEC Challenge Track 2 (15–25 s enrollment; overview in [`arXiv:2309.12553`](https://arxiv.org/abs/2309.12553)), where **ByteAudio-18** won both tracks and **TEA-PSE 3.0** ([`arXiv:2303.07704`](https://arxiv.org/abs/2303.07704)) confirmed gains across AECMOS, DNSMOS P.835, and ASR word accuracy.

Production systems gate suppression into three confidence zones. High scores pass the target speaker, low scores attenuate bystanders, and uncertain, hoarse-voice, or silent regions **bypass speaker suppression** while keeping linear echo cancellation active. Leaking slight bystander speech is far safer than cutting off the main talker. Because voiceprints are sensitive biometric data, products require informed local consent, encrypted storage, full revocation, and multi-user isolation (see governance checklists in [§10.6](10_engineering-practice.md#sec-10-6) and the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions)).

<a name="sec-6-6"></a>

### 6.6 Advanced Linear Adaptive Filtering Panorama (Six Generations & Deep-Dive Map)

Sections 6.1–6.5 cover the entire single-channel AEC engineering backbone. For long sparse rooms, strongly colored speech, or frequent path changes, linear adaptive filtering extends beyond NLMS and PBFDAF into five specialized families: **Subband SAF, Proportionate IPNLMS, Affine Projection (APA), Recursive Least Squares (RLS), and Partitioned-Block Frequency-Domain Kalman Filtering (PBFDKF)**.

To keep the main text lean and avoid jumping ahead of [Chapter 9](09_source-tracking.md)'s Kalman foundation, this section builds a fast selection map from physical intuition. Full matrix derivations, Woodbury updates, and six-step PBFDKF proofs live in the Layer 2 manual [Advanced Acoustic Echo Cancellation](../deep-dives_en/aec-advanced-filters.md#1-six-generations-of-linear-adaptive-filters).

| Evolution Step | Bottleneck | Mathematical Move | Gain & Double-Talk Guard |
|---|---|---|---|
| **NLMS → SAF** | High fullband long-FIR cost | Split bands, decimate, whiten per band | Critical sampling causes cross-band aliasing; use **oversampling** or **NSAF** |
| **NLMS → IPNLMS** | Uniform steps waste budget on sparse zeros | Blend uniform + magnitude gains via $\kappa\in[-1,1]$ | Fast sparse startup; $\kappa=+1$ stalls at zero init |
| **NLMS → APA** | Successive colored frames are nearly collinear | Joint orthogonal projection onto $K$ recent steps | Faster colored convergence; amplifies noise $1/(1-\rho^2)\times$, flush window after freeze |
| **APA → RLS** | Short window leaves long-range correlation | Track full exponentially weighted inverse covariance | Reaches valley floor in few steps; $O(L^2)$ cost, fragile under DT & silence windup |
| **PBFDAF → PBFDKF** | Hard freeze clashes on path shift vs. DT | Gate gain via path & disturbance variances | Fast path reconvergence + smooth DT brake; builds on Ch. 9 Kalman |

<a name="sec-6-6-1"></a>

#### 6.6.1 Subband AEC (SAF): Cross-Band Aliasing and Oversampled Remedies

Beginners often assume a perfect-reconstruction filter bank with diagonal subband filters cancels echo losslessly. Figure 32 disproves this using a 2-band orthogonal Haar bank. Critical decimation breaks shift invariance: even a 1-sample odd delay swaps parity across block boundaries, leaking energy from lowband input into a zero-input highband. Industrial subband AEC therefore relies on high-stopband **oversampled filter banks**, or uses **NSAF** to whiten subband errors while updating a single fullband FIR filter (see polyphase proofs in [Advanced AEC §3](../deep-dives_en/aec-advanced-filters.md#3-subband-adaptive-filtering-saf-cross-band-aliasing-and-oversampling)).

![Figure 32: Cross-band terms in the two-band subband model](../figures_en/fig32_aec_subband.png)

<a name="sec-6-6-2"></a>

#### 6.6.2 IPNLMS: Proportionate Step Allocation for Sparse Paths

Room impulse responses typically pack strong direct sound and early reflections into a few active taps while most taps stay near zero. **Improved Proportionate NLMS (IPNLMS)** (Benesty & Gay, 2002) introduces a diagonal step-gain matrix $\mathbf G[n]=\operatorname{diag}(g_0[n],\ldots,g_{L-1}[n])$ governed by $\kappa\in[-1,1]$, blending uniform exploration with tap-magnitude weighting:

$$\begin{aligned}
g_j[n]&=\frac{1-\kappa}{2L}+(1+\kappa)\frac{\bigl|\hat w_j[n]\bigr|}{2\|\hat{\vec w}[n]\|_1+\varepsilon_g},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\mu\frac{e[n]\,\mathbf G[n]\,\vec x[n]}{\vec x^\top[n]\mathbf G[n]\vec x[n]+\varepsilon_{\mathrm{ip}}}.
\end{aligned}$$

Both endpoints reveal the mechanism. Setting $\kappa=-1$ forces $g_j=1/L$ and recovers standard NLMS exactly. Setting $\kappa=+1$ from all-zero weights $\hat{\vec w}[0]=\vec 0$ zeroes every $g_j[0]$ and stalls adaptation on the very first step. Production filters pick $\kappa\in[-0.5,0]$: at $\kappa=-0.5$, sparse early peaks converge roughly $2\times$ faster than NLMS while preserving a $25\%$ uniform floor so newly arriving reflections are not missed (see [Exercise E06-08](#e06-08) and [Advanced AEC §4](../deep-dives_en/aec-advanced-filters.md#41-ipnlms-weighted-minimum-disturbance-adaptation)).

<a name="sec-6-6-3"></a>

#### 6.6.3 Affine Projection (APA): Multi-Step Orthogonalization and Noise Amplification

**Affine Projection (APA)** (Ozeki & Umeda, 1984) stacks the $K$ most recent regressors and microphone samples into $\mathbf X[n]=[\vec x[n],\vec x[n-1],\ldots,\vec x[n-K+1]]\in\mathbb R^{L\times K}$ and $\vec d[n]=[d[n],\ldots,d[n-K+1]]^\top\in\mathbb R^K$ (keeping $K$ distinct from the PBFDAF partition count $P$ in §6.2). Evaluating window error $\vec e[n]=\vec d[n]-\mathbf X^\top[n]\hat{\vec w}[n]$ with pre-update weights and minimizing weight change $\frac{1}{2}\|\Delta\vec w\|_2^2$ yields:

$$\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\,\mathbf X[n]\bigl(\mathbf X^\top[n]\mathbf X[n]+\delta\,\mathbf I_K\bigr)^{-1}\vec e[n].$$

Here $(\mathbf X^\top\mathbf X+\delta\mathbf I_K)^{-1}$ acts as a **local pre-whitener** for correlated speech, stripping repeated directions so each update moves along fresh innovation ($K=1$ reduces to NLMS). In Figure 52, unregularized $K=2$ lands directly on the intersection of both constraint lines in one step, while regularization $\delta$ trades stride length for stability; Fast Affine Projection (FAP) cuts compute from $O(K^2 L)$ down to $O(L+K^2)$.

![Figure 52: Observation constraints and regularized update in affine projection](../figures_en/fig52_affine_projection_geometry.png)

Higher projection order $K$ carries a steep price. Figure 53 tests strongly colored speech ($\rho=0.98$): noiseless $K=4$ converges fastest, yet adding mild background noise amplifies noise injection by $1/(1-\rho^2)\approx 25\times$, pushing high-order APA's noisy holdout floor worse than NLMS. Production systems keep $K=2$–$4$ with smaller step sizes or higher $\delta$, and flush stale double-talk frames from the projection window before resuming (see [Advanced AEC §4](../deep-dives_en/aec-advanced-filters.md#42-affine-projection-apa-push-through-reduction-and-ar1-noise-amplification) and [Exercises E06-21](#e06-21)–[E06-25](#e06-25)).

![Figure 53: Same-source affine projection learning and noisy holdout cost](../figures_en/fig53_affine_projection_learning.png)

**Same-Source Colored-Signal APA Listening Comparison** (paired with Figure 53 and [Exercise E06-25](#e06-25), shared export gain; PCM16 microphone-to-residual power ratios are roughly $22.05$, $21.66$, and $20.63\ \mathrm{dB}$; see [Standalone audio manifest](../codes/chapters/ch06/apa_audio/MANIFEST.json)):

- [Same-source colored reference](../codes/chapters/ch06/apa_audio/apa_reference.wav)
- [Known clean echo](../codes/chapters/ch06/apa_audio/apa_true_echo.wav)
- [Noisy microphone observation](../codes/chapters/ch06/apa_audio/apa_microphone.wav)
- [NLMS a priori residual](../codes/chapters/ch06/apa_audio/apa_nlms_residual.wav)
- [APA2 a priori residual](../codes/chapters/ch06/apa_audio/apa_apa2_residual.wav)
- [APA4 a priori residual](../codes/chapters/ch06/apa_audio/apa_apa4_residual.wav)

<a name="sec-6-6-4"></a>

#### 6.6.4 RLS: Full-History Whitening, QR-RLS Stabilization, and Four Barriers

**Recursive Least Squares (RLS)** minimizes exponentially weighted cumulative squared error $\sum_{i=0}^{n}\lambda^{n-i}(d[i]-\vec w^\top\vec x[i])^2$ ($\lambda\in[0.99,0.9999]$, effective memory $N_{\mathrm{eff},\infty}=(1+\lambda)/(1-\lambda)$ steps; convert to seconds in [Exercise E06-09](#e06-09)). Applying the Sherman–Morrison–Woodbury identity to $\mathbf R[n]=\lambda\mathbf R[n-1]+\vec x[n]\vec x^\top[n]$ with $\mathbf P[n]=\mathbf R^{-1}[n]$ gives:

$$\begin{aligned}
\vec k[n]&=\frac{\mathbf P[n-1]\vec x[n]}{\lambda+\vec x^\top[n]\mathbf P[n-1]\vec x[n]},\\
\mathbf P[n]&=\frac{1}{\lambda}\bigl(\mathbf P[n-1]-\vec k[n]\vec x^\top[n]\mathbf P[n-1]\bigr),\qquad
\hat{\vec w}[n+1]=\hat{\vec w}[n]+\vec k[n]\,e[n].
\end{aligned}$$

On a colored AR(1) process ($\rho=0.95, L=64$), NLMS needs roughly $1500$ samples to hit $20\ \mathrm{dB}$ ERLE, APA ($K=4$) drops to $420$, and RLS needs just $180$. Four barriers still limit full-matrix RLS: double-talk fragility, $\lambda^{-1}$ covariance windup during silence, $O(L^2)$ compute and memory ($128\ \mathrm{MiB}$ for $L=4096$), and **finite-precision loss of positive definiteness** when subtracting two large matrices in $\mathbf P-\vec k\vec x^\top\mathbf P$. **QR-RLS** fixes stability at the root by maintaining the upper-triangular Cholesky factor $\mathbf R^{1/2}[n]$ via Givens rotations—halving condition numbers in log scale and guaranteeing positive definiteness (full proof in [Advanced AEC §5](../deep-dives_en/aec-advanced-filters.md#5-recursive-least-squares-rls-full-history-whitening-and-four-hard-limits)):

```python
import numpy as np
from scipy.linalg import solve_triangular

def qr_rls_givens_step(x_vec, d_val, R_tri, u_vec, lam=0.995):
    """Square-root QR-RLS Givens step maintaining upper-triangular R_tri (L, L)."""
    L, sq_lam = len(x_vec), np.sqrt(lam)
    M_aug = np.zeros((L + 1, L + 1), dtype=np.float64)
    M_aug[:L, :L], M_aug[:L, L] = sq_lam * R_tri, sq_lam * u_vec
    M_aug[L, :L], M_aug[L, L] = x_vec, d_val
    gamma = 1.0
    for j in range(L):
        a, b = M_aug[j, j], M_aug[L, j]
        r = np.hypot(a, b)
        if r < 1e-15:
            continue
        c_g, s_g = a / r, b / r
        row_j, row_L = M_aug[j, j:].copy(), M_aug[L, j:].copy()
        M_aug[j, j:] = c_g * row_j + s_g * row_L
        M_aug[L, j:] = -s_g * row_j + c_g * row_L
        gamma *= c_g
    R_new, u_new = M_aug[:L, :L], M_aug[:L, L]
    e_pri = M_aug[L, L] / max(gamma, 1e-12)
    w_new = solve_triangular(R_new, u_new, lower=False)
    return w_new, R_new, u_new, e_pri
```

<a name="sec-6-6-5"></a>

#### 6.6.5 Partitioned-Block Frequency-Domain Kalman Filtering (PBFDKF): State-Space Equations and Soft Gating

> **Cross-Chapter Prerequisite**: PBFDKF builds directly on the linear Kalman state-space framework in [Chapter 9 §9.2](09_source-tracking.md#sec-9-2). Below we derive the diagonalized per-bin state transition, process noise, observation noise, and adaptive Kalman gain equations directly; full block-matrix adjoint proofs and Joseph stabilization appear in [Advanced AEC §6](../deep-dives_en/aec-advanced-filters.md#6-partitioned-block-frequency-domain-kalman-filter-pbfdkf).

**Partitioned-Block Frequency-Domain Kalman Filtering (PBFDKF)** (Enzner & Vary, 2006) models each partition weight $W_p[k,\ell]$ as a first-order Markov state coupled with 50% overlap-save observations in four steps:

1. **State transition and prior variance prediction**: With state forgetting factor $A\in(0.99,0.9999]$ and process noise variance $Q_p[k,\ell]=(1-A^2)|W_p[k,\ell-1]|^2+Q_{\min}$:

   $$\hat W_p^-[k,\ell]=A\,\hat W_p[k,\ell-1],\qquad P_p^-[k,\ell]=A^2 P_p[k,\ell-1]+Q_p[k,\ell].$$

2. **A priori residual and observation disturbance variance**: Compute overlap-save residual $e_\ell=d_\ell-\hat y_\ell$ via Eq. (6-4) and zero-pad to obtain $E[k,\ell]$. Estimate near-end-plus-noise disturbance variance $R[k,\ell]$ (written $\Psi_e$ in [Exercise E06-31](#e06-31)) via smoothed residual power $\hat R[k,\ell]=\lambda_R\hat R[k,\ell-1]+(1-\lambda_R)|E[k,\ell]|^2$ or maximum-likelihood subtraction $\max(0,|E|^2-\sum_q P_q^-|X_q|^2)$.
3. **Adaptive Kalman gain (automatic continuous double-talk protection)**: With 50% overlap-save scaling $2N/N=2$, the diagonalized optimal Kalman gain is:

   $$K_p[k,\ell]=\frac{P_p^-[k,\ell]\,X^*[k,\ell-p]}{\sum_{q=0}^{P-1}P_q^-[k,\ell]\bigl|X[k,\ell-q]\bigr|^2+2\,\hat R[k,\ell]+\varepsilon_{\mathrm{kf}}}.$$

4. **Posterior state/variance update and state-space residual echo PSD (SS-RES)**:

   $$\begin{aligned}
   \hat W_p[k,\ell]&=\hat W_p^-[k,\ell]+\mathcal P_{\mathrm{zero}}\!\bigl\{K_p[k,\ell]\,E[k,\ell]\bigr\},\\
   P_p[k,\ell]&=\Bigl(1-\tfrac{1}{2}K_p[k,\ell]X[k,\ell-p]\Bigr)\,P_p^-[k,\ell].
   \end{aligned}$$

**Continuous double-talk braking and the SS-RES bonus.** Inspecting the denominator of $K_p[k,\ell]$ explains why fragile 0/1 freezes disappear. During a **far-end path shift**, $P_p^-$ is large while $\hat R$ stays modest, driving $K_p$ toward $1$ for fast tracking. During **sudden double-talk**, $|E[k,\ell]|^2$ and $\hat R[k,\ell]$ jump by two orders of magnitude, smoothly throttling $K_p$ toward $0$. Better yet, posterior variance $P_p[k,\ell]$ physically quantifies remaining path misalignment and directly provides the **State-Space Residual Echo PSD (SS-RES)** for downstream Wiener post-filtering:

$$\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{SS}}[k,\ell]=\frac{1}{2}\sum_{p=0}^{P-1}\bigl|X[k,\ell-p]\bigr|^2\,P_p[k,\ell].$$

**Path-change deadlock guard.** If $\hat R$ relies solely on smoothed $|E|^2$, a sudden physical echo-path shift also spikes $|E|^2$, risking a false double-talk lockup where $K_p\to 0$. Production implementations pair PBFDKF with a fast shadow filter or residual-to-mic energy ratio monitor to boost $Q_p$ and reset $P_p$ during confirmed single-talk path shifts.

![Figure 232: Complete data flow comparing overlap-save PBFDAF against partitioned-block state-space PBFDKF](../figures_en/fig232_pbfdaf_pbfdkf_aec_flow.png)

Figure 232 compares the blockwise closed loops of classical PBFDAF and state-space PBFDKF side by side. The upper loop moves long convolutions into the frequency domain via 50% overlap-save and gradient constraints while relying on external double-talk freezes, whereas the lower loop derives continuous per-bin Kalman gains from path and observation uncertainties for automatic soft braking.

Figure 33 places IPNLMS, RLS, and Kalman control side by side. Panel (a) shows IPNLMS reallocating per-tap step shares via $\kappa$, and panel (b) shows RLS jumping straight to the ellipse floor instead of zigzagging like NLMS. Panel (c) distills Kalman soft gating: each bin tracks **path uncertainty $P^-$** and **observation disturbance variance $\Psi$**, setting gain $K=P^-/(P^-+\Psi)$. A path shift inflates $P^-$, pushing gain up to $0.800$ for fast tracking; sudden double-talk inflates $\Psi$, automatically throttling gain down to $0.091$ for a smooth brake.

![Figure 33: State and update control across IPNLMS, RLS, and Kalman filtering](../figures_en/fig33_aec_four_methods.png)

Figure 148 tracks this mechanism over time. When the room path shifts at $4\ \mathrm{s}$, PBFDKF lifts its effective step size $\mu_{\mathrm{eff}}$ and reconverges in milliseconds, outpacing small-step NLMS. During the $7.5$–$9.5\ \mathrm{s}$ double-talk burst, PBFDKF drives $\mu_{\mathrm{eff}}$ near zero without fragile 0/1 hard switches, holding $>20\ \mathrm{dB}$ convergence while large-step NLMS collapses (numerical check in [Exercise E06-31](#e06-31)).

![Figure 148: Frequency-domain Kalman (PBFDKF) dual-uncertainty step-size control and reconvergence](../figures_en/fig148_pbfdkf_step_reconvergence.png)

<a name="sec-6-7"></a>

### 6.7 Microphone Arrays, Multi-Reference, and Stereo AEC

Scaling from one mic and one speaker to multi-mic arrays and stereo playback raises two architectural questions. On the receive side, **should AEC run before or after beamforming?** On the playback side, **why do correlated stereo channels prevent unique path identification?**

<a name="sec-6-7-1"></a>

#### 6.7.1 Three Cascade Orders for Microphone Arrays and AEC

Multi-microphone devices arrange AEC and beamforming (Chapter 5) in three ways:

1. **`AEC → BF` (per-channel linear AEC first, industrial default)**: Strip linear echo independently on all $M$ microphones before feeding DOA and beamforming. Each filter tracks a stationary physical path $h_m$, completely decoupled from adaptive beam switches. **One iron rule**: run **linear subtraction only** before beamforming—never apply independent time-varying RES gains per channel, or you warp inter-channel relative transfer functions (RTFs) and break steering. Place one shared RES/CNG stage after beamforming (also compatible with multi-channel WPE in [§7.6](07_wpe-dereverberation.md#sec-7-6)).
2. **`BF → AEC` (single AEC after beamforming)**: Running one canceller saves compute, but under narrowband approximation the downstream filter sees an equivalent path:

   $$H_{\mathrm{eff}}[k,\ell]\approx\sum_{m=1}^{M}w_m^*[k,\ell]\,H_m[k,\ell].\tag{6-12}$$

   For fixed static beams, LTI convolution commutes and both orders match. Once an adaptive beamformer updates $w_m[k,\ell]$ to track talkers, Eq. (6-12) jumps even in a still room and leaks echo. A 4-step hand check proves it: take $x=[1,2,3,0]$, $h_1=[1,0]$, and $h_2=[0,1/2]$. Switching hard from Mic 1 to Mic 2 at $n=2$ causes a downstream AEC stuck on $h_1$ to leak $[0,0,-2,3/2]$, whereas `AEC → BF` stays strictly zero.
3. **Joint optimization (GEIC)**: Couples echo cancellation with a Generalized Sidelobe Canceller (GSC). Theoretically optimal, but burdened by high-dimensional covariance and gating complexity.

**Shared reference FFT compute budget.** All $M$ microphones hear the same playback reference $x[n]$. Compute the forward FFT and reference power spectrum **once per block and broadcast across all $M$ channels**.

Using Worked Example 6-2's counting basis ($16\ \mathrm{kHz}$, $L=2048$, $N=128$, $P=16$), constraining $c\in\{0,\ldots,P\}$ partitions per channel per block costs $4\log_2(2N)+M[8(1+c)\log_2(2N)+16P]$ real multiplies/sample. For a 6-mic array, unconstrained ($c=0$) takes just $1952$ multiplies/sample ($31.2\ \mathrm{MMAC/s}$), and round-robin single-partition projection ($c=1$) takes $2336$—over an order of magnitude cheaper than $M$ time-domain NLMS filters.

<a name="sec-6-7-2"></a>

#### 6.7.2 Multi-Reference and Stereo AEC Decorrelation

Stereo TVs, laptops, and multi-zone automotive cabins pose a multi-reference (MISO) problem with two immediate traps. First, never run separate single-channel AECs and add their outputs. Sum all $R$ echo predictions into **one shared total residual** that drives every branch jointly:

$$\hat y[n]=\sum_{r=1}^{R}\hat{\vec h}_r^\top\vec x_r[n],\qquad e[n]=d[n]-\hat y[n].\tag{6-13}$$

Second, normalize updates by the **shared joint energy** $\sum_{r=1}^{R}\|\vec x_r[n]\|_2^2$. Dividing each branch by its own channel energy scales the effective step size by $R$, turning a stable mono step $\mu=1.5$ unstable (see [Exercise E06-12](#e06-12)).

**Stereo non-uniqueness nullspace proof (Benesty, Morgan & Sondhi, 1998).** Even under joint Eq. (6-13), a single far-end talker $s_{\mathrm{far}}[n]$ captured through fixed remote paths $\vec g_1,\vec g_2$ (length $M_g$) yields $x_1=g_1*s_{\mathrm{far}}$ and $x_2=g_2*s_{\mathrm{far}}$, obeying $(g_2*x_1)[n]-(g_1*x_2)[n]\equiv 0$. Writing near-end misalignment as $\Delta\vec h_r=\vec h_r-\hat{\vec h}_r$, any real scalar $\alpha$ satisfying:

$$\Delta\vec h_1=+\alpha\,\vec g_2,\qquad \Delta\vec h_2=-\alpha\,\vec g_1,$$

produces zero echo residual $e[n]=\Delta h_1*x_1+\Delta h_2*x_2=\alpha(g_2*g_1-g_1*g_2)*s_{\mathrm{far}}\equiv 0$. This carves an $(L-M_g+1)$-dimensional **nullspace** into the joint correlation matrix. For $L=1$ mono playback ($x_1=x_2$), true path $(0.8,0.2)$ and any false weight on $h_1+h_2=1.0$ such as $(1.3,-0.3)$ yield zero training error; the instant the far-end talker moves and changes $\vec g_1,\vec g_2$, false weights blast echo (see [Exercise E06-13](#e06-13)).

![Figure 124: 2-D MSE condition-number valley under colored excitation, array cascade order, and stereo non-uniqueness line](../figures_en/fig124_aec_mse_cascade_stereo.png)

Figure 124 links all three geometric pathologies in one view. Panel (a) contrasts LMS zigzagging inside a stretched colored-excitation valley against whitened direct descent. Panel (b) pairs `AEC → BF` decoupling on the receive side with the parallel zero-error valley of stereo non-uniqueness on the playback side.

**Three complementary remedies:**

1. **Multi-Channel FDAF (MC-FDAF)**: Maintain an online $R\times R$ cross-spectral matrix $\mathbf S_{XX}[k,\ell]$ at each bin $k$, updating with regularized inverse $\mu(\mathbf S_{XX}[k,\ell]+\delta\mathbf I_R)^{-1}\vec X^*[k,\ell]E[k,\ell]$ to whiten cross-channel correlation. It preserves playback audio untouched for moderate-to-high coherence ($|\rho|\approx 0.7$–$0.95$); for stereo, explicit $2\times 2$ adjugate inversion avoids matrix loops, while $8$–$16$ automotive speakers are typically zone-merged into $2$–$4$ references.
2. **Benesty half-wave rectification decorrelation**: Apply subtle opposite-polarity half-wave perturbations ($\alpha_{\mathrm{hr}}\in[0.2,0.5]$, typically $0.35$) to left and right channels, breaking exact linear dependence with minimal speech coloration so the cross-spectral matrix regains full rank:

   $$x_1'[n]=x_1[n]+\alpha_{\mathrm{hr}}\frac{x_1[n]+|x_1[n]|}{2},\qquad x_2'[n]=x_2[n]+\alpha_{\mathrm{hr}}\frac{x_2[n]-|x_2[n]|}{2}.$$

3. **Time-Varying All-Pass Filtering (TV-APF)**: For hi-fi music where harmonic distortion is unwanted, insert first-order unit-magnitude all-pass filters $A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)=(a_r[n]+e^{-\mathrm{j}\Omega_{\mathrm{d}}})/(1+a_r[n]e^{-\mathrm{j}\Omega_{\mathrm{d}}})$ with slowly modulated poles into the playback channels (full-rank 5-step proof in [Exercise E06-30](#e06-30), part 1). **Deployment rule**: place both half-wave decorrelation and TV-APF in the physical speaker playback path and tap the AEC reference *downstream* of them—never perturb only the internal reference copy.

```python
import numpy as np

def stereo_halfwave_and_mcfdaf_2x2(x1, x2, X1, X2, E, S11, S22, S12,
                                   alpha_hr=0.35, mu=0.3, delta=1e-4):
    """Benesty half-wave decorrelation + explicit 2x2 stereo MC-FDAF update."""
    x1_play = x1 + alpha_hr * 0.5 * (x1 + np.abs(x1))
    x2_play = x2 + alpha_hr * 0.5 * (x2 - np.abs(x2))
    a, d, b = S11 + delta, S22 + delta, S12
    det = np.maximum(np.real(a * d - np.abs(b) ** 2), delta ** 2)
    g1, g2 = np.conj(X1) * E, np.conj(X2) * E
    dW1 = mu * (d * g1 - b * g2) / det
    dW2 = mu * (-np.conj(b) * g1 + a * g2) / det
    return (x1_play, x2_play), (dW1, dW2)
```

<a name="sec-6-8"></a>

### 6.8 Playback Reference Tap-Off and Industrial Loops (WebRTC AEC3 / SpeexDSP)

Most field echo disasters stem not from broken filter math, but from **bad reference tap-off placement**, **reversed time-varying gain order**, or **asynchronous buffer underrun bypasses**.

<a name="sec-6-8-1"></a>

#### 6.8.1 Playback Chain Tap-Offs (T1–T5) and Time-Varying Gain Order

Digital playback flows from app to speaker cone through: **App source → OS mixer → EQ → DRC/AGC → Smart PA excursion/thermal limiter → Resampler/codec → DAC → Amplifier & speaker**. Every nonlinear or time-varying block sitting **downstream** of the reference tap-off turns into unmodeled mismatch for linear AEC:

| Tap-Off | Location | Excluded Downstream Blocks | Primary Risk & Check |
|---|---|---|---|
| T1 App source | App output | Mixer, volume, all post-FX | Misses system chimes & volume; switch apps to check |
| T2 Post-mixer | Mixer output | EQ, DRC, Smart PA limiter | Time-varying gains & clipping sit unknown; bypass one by one |
| T3 Post-EQ | After EQ | DRC envelope & Smart PA | Sweep playback level to check clipping & recovery |
| T4 Post-limiter | Smart PA out | Resampler, codec, transport | Delay jitter & frame drops; inject known probe |
| **T5 Latest digital loopback** | **Just before DAC** | **Only DAC, PA, acoustics** | **Preferred baseline**; compare IV-sense under heavy analog clipping |

The architectural rule is simple. **Whenever clocks are synchronized and timestamps stay trustworthy, lock onto a T5 hardware loopback (such as I2S/TDM loopback) right before the DAC.** That single tap pulls mixing, volume, EQ, DRC, and Smart PA limiting onto the known side.

![Figure 98: Anatomy of bulk echo delay, room impulse tail length, and reference tap-off location](../figures_en/fig98_aec_delay_tail_tap.png)

Figure 98 maps the full playback-to-subtraction chain. Panel (a) shows how T5 loopback pulls `EQ / DRC / Smart PA` onto the known side before bulk-delay alignment feeds the subtraction node $\Sigma$ (unlike weak early tap T2). Panel (b) budgets the impulse response: roughly $80\ \mathrm{ms}$ of pure dead delay precedes $130\ \mathrm{ms}$ of active room tail, so pre-alignment spends every tap on real reverberation.

**Canyon-shout intuition: why can't we filter first and multiply by current volume gain afterward?** Whisper into a canyon, then shout one second later. The echo returning right now still belongs to the earlier whisper—multiplying filter output by today's shout gain $g[n]$ wrongly amplifies yesterday's whisper. Let early reference be $x[n]$, time-varying gain $g[n]$, and actual played late reference $r[n]=g[n]x[n]$. Comparing true echo $y[n]$ with post-multiplied prediction $\hat y_{\mathrm{after}}[n]=g[n]\sum_j h[j]x[n-j]$ gives the exact ordering error:

$$\begin{aligned}
r[n]&=g[n]x[n],\qquad
y[n]=\sum_{j=0}^{L-1}h[j]\,r[n-j],\\
e_{\mathrm{a}}[n]&=y[n]-\hat y_{\mathrm{after}}[n]
  =\sum_{j=0}^{L-1}h[j]\bigl(g[n-j]-g[n]\bigr)x[n-j].
\end{aligned}\tag{6-14}$$

Whenever the path has delayed taps ($j\ge 1$), every volume or DRC change leaks echo for a full $L-1$ samples of filter memory. The exact software fix forms $r[n]=g[n]x[n]$ sample by sample **before** writing into the filter's history buffer (see [Exercises E06-26](#e06-26) and [E06-28](#e06-28)).

![Figure 69: Order of operations for known playback gain and pure echo tail after playback stops](../figures_en/fig69_reference_timing.png)

Figure 69 verifies both effects at $16\ \mathrm{kHz}$ on a frozen dual-tone path ($h[0]=0.7, h[1600]=0.35$, gain doubles at $1.0\ \mathrm{s}$). Panels (a)–(c) show T5 late reference keeping zero residual throughout, whereas post-multiplication leaks echo across the entire $100\ \mathrm{ms}$ transition window ($1.0$–$1.1\ \mathrm{s}$). Panel (d) confirms that retaining history buffers after playback stops at $2.0\ \mathrm{s}$ still zeroes the entire $100\ \mathrm{ms}$ pure echo tail.

<a name="sec-6-8-2"></a>

#### 6.8.2 Industrial Closed Loops (WebRTC AEC3 / SpeexDSP)

Two open-source engines illustrate how these pieces lock into production loops. File-by-file walkthroughs appear in [Advanced AEC §7](../deep-dives_en/aec-advanced-filters.md#7-algorithm-selection-matrix-and-industrial-engine-comparison) and the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec). Below we unpack both internal state machines, key equations, and block-level pseudocode.

##### WebRTC AEC3 Full-Module Industrial State Machine

Chromium `echo_canceller3` ingests $10\ \mathrm{ms}$ external frames ($160$ samples at $16\ \mathrm{kHz}$; $32/48\ \mathrm{kHz}$ audio splits via QMF banks into 2–3 $16\ \mathrm{kHz}$ subbands, running full AEC3 on the low band and envelope extension above). Internally, `FrameBlocker` and `BlockFramer` reblock into `kBlockSize = 64` ($4\ \mathrm{ms}$) and `kFftLength = 128` (`kFftLengthBy2Plus1 = 65` single-sided bins) across nine tightly coupled modules:

```text
Render  10ms (160) -> FrameBlocker (64/4ms) -> MatchedFilter (4x down, 4kHz)
Capture 10ms (160) -> FrameBlocker (64/4ms) -> + LagAggregator mode hist
                                                     | delay_blocks
                                                     v
              +---------------------------- RenderDelayBuffer (FIFO ring)
              v
  Subtractor (12-13 blks = 48-52ms dual PBFDAF: Refined + Coarse filters)
       |
       v  SubtractorOutputAnalyzer (verified copy / 5-block DT reset)
  AecState 4-state (Initial / UsableLinear / SaturatedEcho / Transparent)
       |
       +--> Erl + Erle + ReverbModel -> ResidualEchoEstimator (lin/nonlin)
       +--> DominantNearendDetector  -> SuppressionGain (smooth G[k])
                                               |
                                               v
            ComfortNoiseGenerator (CNG) -> 128-IFFT OLS -> BlockFramer
```

- **Coarse lag lock and ring buffering**: `MatchedFilter` downsamples by `down_sampling_factor = 4` to $4\ \mathrm{kHz}$ ($16$ samples/block) and runs multi-window short matched NLMS filters. `MatchedFilterLagAggregator` votes on the lag histogram mode and shifts `RenderDelayBuffer` by `delay_blocks`, devoting all $12$–$13$ partitions ($48$–$52\ \mathrm{ms}$) to room reverberation (host-reported delays outside $0$–$500\ \mathrm{ms}$ clamp with warnings).
- **Refined/Coarse dual-filter switching**: `Subtractor` runs aggressive `CoarseFilter` (formerly Shadow) alongside quasi-Kalman `RefinedFilter` (formerly Main, gated by `RefinedFilterUpdateGain`). `SubtractorOutputAnalyzer` copies `CoarseFilter` to `RefinedFilter` after consistent wins during path shifts, and resets `CoarseFilter` back to `RefinedFilter` when double-talk causes divergence.
- **Dual-mode residual echo model and transparent mode**: `ErlEstimator`, `ErleEstimator`, and exponential `ReverbModel` feed `ResidualEchoEstimator`. Under clean linear lock, it predicts $|\hat Y|^2/\widehat{\mathrm{ERLE}}+\text{ReverbTail}$; under clipping (`SaturatedEcho`), it switches to a conservative ERL-scaled nonlinear envelope. `AecState` also enters `TransparentMode` when echo disappears, relaxing `SuppressionGain` to prevent near-end pumping, while `ComfortNoiseGenerator` refills ambient noise.

![Figure 233: WebRTC AEC3 nine-module industrial pipeline and dual-filter four-state machine](../figures_en/fig233_webrtc_aec3_state_machine_flow.png)

Figure 233 maps the nine Chromium `echo_canceller3` modules across three source-level tiers. Tier 1 reblocks frames to `4 ms`, locks coarse lag at `4 kHz`, and aligns the render ring buffer; Tiers 2 and 3 connect Refined/Coarse dual-filter switching, the four-state `AecState` machine, dual-mode residual suppression, and CNG synthesis.

```python
import numpy as np

def webrtc_aec3_block_step(x_aligned_64, d_64, st):
    """WebRTC AEC3 64-sample Subtractor + dual-mode RES + gain + CNG core."""
    e_ref, y_ref = st.refined.filter_only(x_aligned_64, d_64)
    e_crs, _ = st.coarse.process_block(x_aligned_64, d_64)
    E_ref2, E_crs2, D2 = np.sum(e_ref**2), np.sum(e_crs**2), np.sum(d_64**2) + 1e-10
    if E_crs2 < 0.7 * E_ref2 and E_crs2 < 0.5 * D2:
        st.crs_win += 1
        if st.crs_win >= 5:
            st.refined.W = st.coarse.W.copy()             # fast path-shift takeover
            st.crs_win = 0
    else:
        st.crs_win = 0
        if E_crs2 > 1.5 * E_ref2:
            st.coarse.W = st.refined.W.copy()             # reset diverged shadow
    st.refined.update_quasi_kalman(x_aligned_64, e_ref, st.erle_est)
    X2 = np.abs(np.fft.rfft(x_aligned_64, n=128)) ** 2
    Y2 = np.abs(np.fft.rfft(y_ref, n=128)) ** 2
    E_spec = np.fft.rfft(e_ref, n=128)
    E2 = np.abs(E_spec) ** 2
    st.reverb_pow = st.reverb_decay * st.reverb_pow + (1.0 - st.reverb_decay) * Y2
    R2 = (2.0 * X2 * st.erl_est) if st.saturated else (Y2 / np.maximum(st.erle_est, 1.0) + st.reverb_pow)
    if st.transparent_mode:
        G = np.ones_like(E2)
    else:
        G_raw = np.clip((E2 - st.over_sub * R2) / (E2 + 1e-10), st.g_min, 1.0)
        G = 0.7 * st.G_prev + 0.3 * G_raw                 # temporal smoothing
    st.G_prev = G
    phase = np.exp(1j * st.rng.uniform(-np.pi, np.pi, len(G)))
    S_out = G * E_spec + np.sqrt(np.maximum(1.0 - G**2, 0.0) * st.noise_psd) * phase
    return np.fft.irfft(S_out, n=128)[:64]
```

On laptops with $100\ \mathrm{ms}$ system delay and sudden lid motion, AEC3 locks delay within $<0.5\ \mathrm{s}$ and copies shadow weights within $<150\ \mathrm{ms}$ at under `2%` single-core CPU. Its boundary shows up on tiny speakers with severe clipping ($\mathrm{THD}>15\%$) during low-SER double-talk, where saturated suppression dulls speech and motivates the hybrid neural RES engines of §6.5.2.

##### SpeexDSP Valin Continuous Variable Step Size and Linear-Plus-Residual Equations

**SpeexDSP** pairs §6.2.2's **AUMDF** rotating projection with **Valin (2007) continuous optimal step sizing**, eliminating binary DTD switches. Writing bin error as residual echo plus near-end-and-noise, $\mathbb E[|E|^2]=\mathbb E[|R|^2]+\mathbb E[|V|^2]$, minimizing next-block misalignment yields the optimal per-bin step size:

$$\mu_{\mathrm{opt}}[k,\ell]=\frac{\mathbb E\!\left[|R[k,\ell]|^2\right]}{\mathbb E\!\left[|E[k,\ell]|^2\right]}\in[0,1].$$

Because true residual echo $|R|^2$ is unobserved, Valin models $|R[k,\ell]|^2\approx\eta\,|\hat Y[k,\ell]|^2$ and estimates the scalar **leak factor $\hat\eta[\ell]$** by recursive cross-band power regression, simultaneously driving adaptation and post-filter residual PSD estimation:

$$\begin{aligned}
R_{ey}[\ell]&=(1-\beta_a)R_{ey}[\ell-1]+\beta_a\sum_k |E[k,\ell]|^2|\hat Y[k,\ell]|^2,\\
R_{yy}[\ell]&=(1-\beta_a)R_{yy}[\ell-1]+\beta_a\sum_k |\hat Y[k,\ell]|^4,\\
\hat\eta[\ell]&=\operatorname{clip}_{[0.005,\,1.0]}\!\left(\frac{R_{ey}[\ell]}{R_{yy}[\ell]+\varepsilon_{\mathrm{reg}}}\right),\qquad
\mu[k,\ell]=\min\!\left(\frac{\hat\eta[\ell]\,|\hat Y[k,\ell]|^2}{|E[k,\ell]|^2+\varepsilon_{\mathrm{reg}}},\,1.0\right),\\
\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{Speex}}[k,\ell]&=\hat\eta[\ell]\,|\hat Y[k,\ell]|^2.
\end{aligned}$$

Because this rule never depends on a fixed ERL threshold, even smart speakers at $\mathrm{ERL}=-12\ \mathrm{dB}$ (where Geigel deadlocks) adapt swiftly at $\mu\to 0.8$ in single-talk and throttle down to $\mu[k,\ell]\to 0.02$ specifically on near-end formant bins during double-talk. When integrating asynchronous wrappers, guard against **reference underrun passthrough**, note that SpeexDSP lacks a built-in bulk-delay searcher, and expect slower convergence under heavy stationary noise.

```python
import numpy as np

def speex_valin_step_and_res(E_f, Y_f, st, beta_a=0.05, eps=1e-10):
    """SpeexDSP Valin per-bin continuous learning rate and residual echo PSD."""
    Pe, Py = np.abs(E_f) ** 2, np.abs(Y_f) ** 2
    if np.sum(Py) > 1e-6:
        st["Sey"] = (1.0 - beta_a) * st["Sey"] + beta_a * float(np.dot(Pe, Py))
        st["Syy"] = (1.0 - beta_a) * st["Syy"] + beta_a * float(np.dot(Py, Py))
    leak = float(np.clip(st["Sey"] / (st["Syy"] + eps), 0.005, 1.0))
    mu_k = np.minimum((leak * Py) / (Pe + eps), 1.0)
    res_echo_psd = leak * Py
    return mu_k, res_echo_psd, leak
```

Guard capture headroom on the hardware side too. Analog mic preamp or ADC hard clipping permanently destroys near-end peaks; wire a clipping flag to freeze weight updates and step down analog gain.

<a name="sec-6-9"></a>

### 6.9 Full-Duplex Evaluation Standards, Acceptance Matrix, and Fault Diagnosis

A bare claim like "our algorithm reaches 30 dB ERLE" means nothing without scenario context, standard clauses, and dual-tap separation.

<a name="sec-6-9-1"></a>

#### 6.9.1 Objective Metrics, ITU-T Full-Duplex Standards, and the Dual-Run Probe

Over one active measurement window $\mathcal W$, define three power ratios from reference $x[n]$, true echo $y[n]$, near-end speech $s[n]$, and residual echo $e_{\mathrm{echo}}[n]$:

$$\begin{aligned}
\mathrm{ERL}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|x[n]|^2}{\sum_{n\in\mathcal W}|y[n]|^2},\\
\mathrm{ERLE}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|y[n]|^2}{\sum_{n\in\mathcal W}|e_{\mathrm{echo}}[n]|^2},\\
\mathrm{SER}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|s[n]|^2}{\sum_{n\in\mathcal W}|y[n]|^2}.
\end{aligned}\tag{6-15}$$

Respect three measurement red lines. (1) Ambient room noise raises the denominator in live STFE tests, capping external total-power meters at roughly $20.04\ \mathrm{dB}$ under $20\ \mathrm{dB}$ SNR (see [Exercise E06-05](#e06-05)). (2) Whole-window energy ratios and averages of blockwise dB values can diverge by over $10\ \mathrm{dB}$; always declare the aggregation formula (see [Exercise E06-18](#e06-18)). (3) Double-talk outputs preserve $s[n]$, so never report mixed total-power ratio during double-talk as ERLE.

**ITU-T full-duplex standards and Microsoft AEC-Challenge / AECMOS benchmarks.** Overall single-talk terminal echo attenuation is measured by weighted Terminal Coupling Loss (**TCLw**), approximating $\mathrm{ERL}+\mathrm{ERLE}_{\mathrm{total}}$ without frequency weighting. Keep standard scopes distinct. **G.167** (acoustic echo control) is withdrawn and superseded by **P.340** and **G.161**; **G.168** governs telecom network hybrid echo cancellers; automotive hands-free follows **P.1100/P.1110** (see 2026 edition tracking in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions)).

In the neural and hybrid AEC era, the [Microsoft AEC-Challenge repository](https://github.com/microsoft/AEC-Challenge) established large-scale blind consumer benchmarks. **ICASSP 2021** (Sridhar et al., [`arXiv:2009.04972`](https://arxiv.org/abs/2009.04972), $>2500$ real $16\ \mathrm{kHz}$ devices) proved ERLE and PESQ correlate poorly with human P.808 MOS. **ICASSP 2022** (Cutler et al., [`arXiv:2202.13290`](https://arxiv.org/abs/2202.13290), $48\ \mathrm{kHz}$, $>10000$ devices) added mobile nonlinearity and **ASR word accuracy (WAcc)**. **ICASSP 2023** (Cutler et al., [`arXiv:2309.12553`](https://arxiv.org/abs/2309.12553)) tightened total latency to $\le 20\ \mathrm{ms}$ and split general and personalized tracks.

To automate regression scoring, **AECMOS** (Purin et al., [`arXiv:2110.03010`](https://arxiv.org/abs/2110.03010), ICASSP 2022) feeds three streams `(lpb, mic, enh)` into a reference-free Conv+GRU model outputting **Echo MOS** (echo suppression) and **Other/Deg MOS** (near-end fidelity). Never rely on noise-only scorers such as DNSMOS alone, as they cannot tell whether clean speech is leaked far-end echo; sign off jointly on **AECMOS, P.340 send/receive attenuation, and ASR WER**.

![Figure 300: Official ICASSP 2023 AEC Challenge evaluation pipeline, RT60 distributions, and P.808 MOS statistics](../figures_en/fig300_paper_aec2023_challenge.png)

Figure 300 reproduces the official challenge diagrams (Cutler et al., `arXiv:2309.12553`, Figs. 1, 2, 5, CC BY 4.0) summarizing blind-test protocols and room acoustics. Panel (a) defines the ITU-T P.831 transmission-delay and echo-path loop, while panels (b) and (c) report measured desktop/mobile $T_{60}$ histograms and sorted P.808 MOS confidence intervals across 5,000 near-end single-talk clips.

The table below lists ITU-T P.340 double-talk performance categories. Lower send attenuation $A_{H,S,\mathrm{dt}}$ means less local word clipping, lower receive attenuation $A_{H,R,\mathrm{dt}}$ means cleaner playback, and higher double-talk Talker Echo Loudness Rating $\mathrm{TELR}_{\mathrm{dt}}$ means quieter echo returning to the far end:

| Double-Talk Category | Send Attenuation $A_{H,S,\mathrm{dt}}$ (dB) | Receive Attenuation $A_{H,R,\mathrm{dt}}$ (dB) | $\mathrm{TELR}_{\mathrm{dt}}$ (dB) |
|---|---:|---:|---:|
| **1 (Full duplex)** | $\le 3$ | $\le 3$ | $\ge 37$ |
| **2a (Partial duplex)** | $(3,6]$ | $(3,5]$ | $[33,37)$ |
| **2b (Partial duplex)** | $(6,9]$ | $(5,8]$ | $[27,33)$ |
| **2c (Partial duplex)** | $(9,12]$ | $(8,11]$ | $[21,27)$ |
| **3 (Half duplex)** | $>12$ | $>11$ | $<21$ |

**Black-box double-talk fidelity probe (dual-run difference method).** To quantify near-end distortion on a black-box commercial or open-source processor $A$, run two identical-state passes. Pass 1 feeds echo-only baseline $d_0$ to get $y_0=A(x,d_0)$. Pass 2 adds a known non-clipping near-end probe $s[n]$ inside window $W$ to get $y_1=A(x,d_0+s)$. Measure and compensate fixed pipeline delay using a silent-reference impulse (e.g., $64$ samples linear, $128$ samples final in AEC3), then compute output increment $\Delta[n]$, projection gain $g_\Delta$, and relative squared error $E_\Delta$ (see [dual-run probe script](../codes/chapters/ch06/aec_controlled_doubletalk.py)):

$$\begin{aligned}
\Delta[n]&=y_1[n]-y_0[n],\\
g_{\Delta}&=\frac{\sum_{n\in W}\Delta[n]s[n]}{\sum_{n\in W}s^2[n]},\qquad
E_{\Delta}=\frac{\sum_{n\in W}(\Delta[n]-s[n])^2}{\sum_{n\in W}s^2[n]}.
\end{aligned}\tag{6-16}$$

Transparent passthrough gives $g_\Delta=1$ and $E_\Delta=0$. Any gain error imposes the orthogonal lower bound $E_\Delta\ge(g_\Delta-1)^2$ (see [Exercise E06-20](#e06-20)).

<a name="sec-6-9-2"></a>

#### 6.9.2 Test Coverage and Release Regression Matrix

Every release sign-off needs three scorecards: **STFE dual-tap separation (linear + final)**, **path-change reconvergence**, and **multi-SER double-talk balance**:

| # | Test Item | Core Conditions & Logs | Threshold Source |
|---|---|---|---|
| C1–C2 | STFE dual-tap & TCLw | Same recording scored at linear tap, final output, TCLw, listening | Linear baseline & standard clause |
| C3–C4 | Cold start & path shift | Fixed startup/occlusion moves; convergence time spread & fail rate | Interaction latency & outage cap |
| C5–C6 | DT fidelity & echo leak | Multi-SER send/recv attenuation, $\mathrm{TELR}_{\mathrm{dt}}$, AECMOS | P.340 tier & listening protocol |
| C7–C8 | STNE & idle stability | On/off STNE check; post-idle playback check for weight drift | Bypass baseline & session spec |
| C9–C11 | Nonlinear, SRO, reroute | High-drive Smart PA, crystal drift slope, frame-drop re-search | Overload, clock, continuity spec |
| C12–C13 | Certification & ASR/KWS | Sign off target profile; run same audio through wake-word & ASR | Certification & task baseline |

Daily firmware CI distills this into **seven smoke tests (A1–A7)**: verify T5 tap-off (A1), delay window and reroute headroom (A2), dual-tap STFE scoring (A3), bidirectional double-talk regression (A4), path-shift recovery (A5), blind listening spot-checks (A6), and pinned-version automated scoring monitors (A7).

<a name="sec-6-9-3"></a>

#### 6.9.3 Fault Diagnosis and Engineering Triage Order

When echo leaks or double-talk chops in the field, follow a **four-step triage order**. First, confirm the reference tap sits downstream of EQ, DRC, and Smart PA (T5). Second, check that bulk delay falls inside causal window $[0,L-1]$ without clock drift. Third, check ADC/PA clipping and double-talk weight stability. Only after clearing system bugs should you benchmark algorithms head-to-head on dual-tap recordings.

| # | Symptom | First Measurement & Tool | Diagnosis & Action |
|---|---|---|---|
| D1 | Low ERLE | Inspect T1–T5 tap; toggle volume/DRC | Reference must reflect all DSP and limiters |
| D2 | Flat ERLE | Magnitude cross-correlation Fig. 26(a) & delay log | Aligned non-zero path must fit inside $[0,L-1]$ |
| D3 | Slow post-DT recovery | DTD, Foreground/Shadow switch & mismatch logs | Check stuck freeze thresholds or missed shadow resets |
| D4 | High-volume ceiling | Multi-level ERLE & harmonic spectra | Improves at lower level; check clipping & IV-sense |
| D5 | Choppy speech | Bypass RES; compare near-end & blind listen | If bypass helps, raise $G_{\min}$ or reduce $\alpha$ |
| D6 | Dead-air pumping | Compare silent spectrum vs. room noise floor | Check Eq. (6-10) $\hat\Phi_{vv}$ & CNG refill |
| D7 | Degrades over long call | Long-session delay-estimate slope | Separate crystals need SRC tracking or shared clock |
| D8 | Leak after device switch | Switch-period delay trace & underrun count | Check bounded re-search & async underrun alerts |

> **Sampling Rate Offset (SRO) Cross-Chapter Callback**: When an external USB speaker and built-in mic run on separate crystals, even a $10\ \mathrm{ppm}$ sampling rate offset accumulates $36\ \mathrm{ms}$ of drift per hour, creating a rotating phase slope that integer delay jumps cannot fix. Full hardware shared-clock (MCLK/BCLK) and software SRO estimation plus asynchronous sample-rate conversion (SRC) designs appear in [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2) (hand phase-drift check in [Exercise E06-15](#e06-15)).

<a name="sec-6-9-4"></a>

#### 6.9.4 Code, Micro-Toys, and Open-Source References

All pure-NumPy instructional solvers live in the [Chapter 6 code directory](../codes/chapters/ch06/), covering [NLMS](../codes/chapters/ch06/core/aec.py), [PBFDAF](../codes/chapters/ch06/core/aec_partitioned.py), [subband](../codes/chapters/ch06/core/aec_subband.py), [IPNLMS](../codes/chapters/ch06/core/aec_ipnlms.py), [APA](../codes/chapters/ch06/core/aec_affine_projection.py), [RLS](../codes/chapters/ch06/core/aec_rls.py), [matrix Kalman](../codes/chapters/ch06/core/aec_kalman_matrix.py), [four-state DTD](../codes/chapters/ch06/core/double_talk.py), [reference timing](../codes/chapters/ch06/core/reference_timing.py), and [nonlinear/stereo](../codes/chapters/ch06/core/nonlinear_and_stereo.py). Streaming block AEC implementations must carry both weights and the last $L-1$ reference samples across block boundaries (see [streaming demo](../codes/chapters/ch06/aec_streaming_demo.py)).

> **Hands-On Practice Entry Points**
>
> - **Micro-toy CLI**: Run `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real --en` to inspect real full-duplex blind delay alignment and PBFDAF (or try `--break keep_first_half`, `--break no_dtd`, or `--student`).
> - **Interactive lab & source manual**: Open the [Acoustic Echo Cancellation Lab (`aec-lab.html?lang=en`)](../assets/readme/lab/aec-lab.html?lang=en). For C/C++ production walkthroughs, read the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec).

<a name="sec-6-10"></a>

### 6.10 Concept Self-Check and Selected Exercises

**Concept self-check questions** target physical mechanisms and system architecture. Answer with the text closed before opening the checklist; quantitative drills follow in `E06-01`–`E06-32`:

1. Write Eq. (6-1) from memory. Explain why phase error past $60^\circ$ amplifies direct subtraction, and distinguish digital AEC from airborne ANC/ICC.
2. Explain the hyperplane projection step from LMS to NLMS in Eq. (6-3), and distinguish a priori from a posteriori residuals.
3. Describe the speed-versus-misadjustment trade-off in $\mu$, and explain why a steady single tone cannot uniquely identify a multi-tap path.
4. Use the wrap-around snake picture to explain why PBFDAF discards the first $N$ samples forward, zeros the last $N$ taps backward, and adds no latency for prior-block overlap.
5. Explain why an odd delay causes cross-band coupling in critically sampled subbands, and how oversampling or NSAF solves it.
6. Using Figures 27 and 147, explain the nonlinear floor, why orthogonal Legendre bases beat raw powers, and why Smart PA demands a late reference.
7. Compare Geigel Eq. (6-6) with Benesty NCC Eq. (6-7), and explain why $[0,1]$ clipping is required.
8. Compare hard freezing, Foreground/Shadow dual filters Eq. (6-8), and frequency-domain Kalman soft gating.
9. At $\mathrm{SER}=-20\ \mathrm{dB}$ in a double-talk bin, compare linear waveform subtraction against a real scalar spectral gain on local SER.
10. Summarize selection rules for `AEC → BF`, `BF → AEC`, and `GEIC`, plus how MC-FDAF and TV-APF complement each other in stereo AEC.
11. Locate playback tap-offs T1–T5, and use Eq. (6-14) to explain why post-multiplying filter output by current volume gain fails.
12. Write RES/CNG Eq. (6-10), and explain why comfort noise scales by $\sqrt{1-G^2}$ instead of $1-G$.
13. Distinguish ERLE, MOS, and AECMOS. Explain the noise-floor ceiling and why mixed double-talk power ratio is not ERLE.
14. Define ERL, TCLw, SER, and $\mathrm{TELR}_{\mathrm{dt}}$, separate G.167 from G.168, and outline the dual-run probe Eq. (6-16).

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Checkpoints for the 14 Concept Self-Check Questions</summary>

1. Equation (6-1) is $d[n]=s[n]+(x*h)[n]+v[n]$. When replica phase error $\phi>60^\circ$ ($1.4\ \mathrm{cm}$ at $4\ \mathrm{kHz}$), $2(1-\cos\phi)>1$ amplifies residual power. AEC subtracts digitally in the send path; ANC/ICC cancels airborne waves (§6.1.1).
2. Dividing the LMS gradient by $\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}$ removes volume sensitivity and yields hyperplane projection Eq. (6-3). A priori residuals use pre-update weights; a posteriori residuals re-evaluate the same sample with updated weights (§6.1.2).
3. Larger $\mu$ speeds startup but raises noisy misadjustment; $\mu>2$ diverges. A pure tone spans only 2 dimensions, leaving $L\ge 3$ underdetermined so broadband speech leaks (§6.1.2).
4. Buffering $N$ new samples plus $N$ already-stored samples for a $2N$-point FFT waits only $N/f_s$. Dropping the first $N$ samples strips wrap-around; zeroing the last $N$ taps prevents partition overlap (§6.2.1).
5. Critical decimation breaks shift invariance, so odd delays couple across bands. Oversampled filter banks or fullband-updating NSAF avoid this bottleneck (§6.6.1).
6. Saturation curvature injects odd harmonics outside the linear FIR subspace. Orthogonal Legendre bases cut Gram condition numbers; Smart PA protection is time-varying and nonlinear, requiring late loopback or IV-sense (§6.3).
7. Room multipath easily causes false triggers in Geigel Eq. (6-6). Benesty NCC Eq. (6-7) reuses converged weights for $O(L)$ matrix-free computation, requiring $[0,1]$ clipping during cold starts or polarity flips (§6.4).
8. Hard freezes lock up on path changes. Dual-filter Eq. (6-8) combines fast shadow probing with verified copy/reset; Kalman filters gate continuously via variance ratios (§6.4, §6.6.5).
9. Linear waveform subtraction removes echo without touching near-end speech, lifting $-20\ \mathrm{dB}$ SER to $0\ \mathrm{dB}$ even at $\hat Y=0.9Y$. A real scalar gain attenuates both equally, leaving local SER unchanged (§6.5.2).
10. `AEC → BF` decouples from beam switching and shares one reference FFT (default). `BF → AEC` breaks on beam switches; `GEIC` adds highest complexity. Stereo AEC pairs MC-FDAF whitening with TV-APF nullspace breaking (§6.7).
11. T1–T5 span app source to pre-DAC loopback; prefer T5. By Eq. (6-14), post-multiplying current gain $g[n]$ mis-scales delayed echoes across the entire filter memory (§6.8.1).
12. Uncorrelated noises add in power, so retaining $G^2$ requires amplitude factor $\sqrt{1-G^2}$ to keep ambient power flat. AEC3 drives RES/CNG from linear residuals and online ERLE (§6.5.1, §6.8.2).
13. ERLE measures pure echo attenuation, MOS measures perceptual listening quality, and AECMOS predicts scores automatically. Room noise caps single-talk meters, and double-talk total-power ratio is not ERLE (§6.9.1).
14. Equation (6-15) defines ERL, ERLE, and SER; TCLw is frequency-weighted terminal loss; $\mathrm{TELR}_{\mathrm{dt}}$ rates far-end echo loudness during double-talk. P.340/G.161 replaced G.167 while G.168 covers network hybrids; dual-run Eq. (6-16) probes black-box near-end fidelity (§6.9.1).
</details>

This chapter provides **32 runnable or hand-calculable exercises** (`E06-01`–`E06-32`). Start with `E06-01`–`E06-05`, then work through core and advanced tracks:

| Exercise Track | Problem Range | Core Training Focus |
|---|---|---|
| **Track 1 (Core)** | `E06-01`–`E06-07`, `E06-11`, `E06-14`–`E06-18` | Taps & excitation, DT freezing, phase & nonlinearity, delay alignment, reference dropouts, energy scoring |
| **Track 2 & Synthesis** | `E06-08`–`E06-10`, `E06-12`–`E06-13`, `E06-19`–`E06-32` | Proportionate steps, RLS, subbands, APA, multi-reference, near-end probe, nonlinear bases, Kalman gating, CNG |

Verification scripts live across [basic enhancement exercises](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py) (`E06-01`–`E06-06`), [single-step & orthogonality exercises](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py) (`E06-11`), [algorithm mini-cases](../codes/chapters/ch06/aec_algorithm_minicases.py) (`E06-07`), [advanced exercises](../codes/chapters/ch06/aec_advanced_exercises.py) (`E06-08`–`E06-10`), [Chapter 6 comprehensive experiments](../codes/chapters/ch06/chapter06_experiments.py) (`E06-12`–`E06-20`, `E06-26`–`E06-27`, `E06-29`–`E06-32`), and [affine projection demos](../codes/chapters/ch06/aec_affine_projection_demo.py) (`E06-21`–`E06-24`). Full audio listings appear in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a id="e06-01"></a>

#### E06-01: Can a Single Impulse Make All Taps Converge?

Take reference $x=[1,0,0]$ and noiseless microphone echo $d=[0.8,-0.2,0.1]$. Set $L=3$ taps, zero initial weights, $\mu=0.5$, and $\varepsilon_{\mathrm{nlms}}=0$ (skip updates on all-zero windows). Write out each step's regressor, a priori residual, and final weights.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-01">
<summary>Hint and Full Solution (Vol. 3 · E06-01)</summary>

- **Starting hint**: Write the per-step regressor $\vec x[n]$ and energy-normalized update first, then check excitation rank, step size, and residual contraction.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-01](../solutions_en/exercises/ch06.md#e06-01)
</details>

<a id="e06-02"></a>

#### E06-02: Can a Two-Sample Delay Be Represented by Two Taps?

Take single-impulse reference $x=[1,0,0,0]$ and pure two-sample delayed echo $d=[0,0,1,0]$. Use zero initial weights, $\mu=1$, and $\varepsilon_{\mathrm{nlms}}=0$ on nonzero windows (skip zero windows). Compare final weights after four steps for $L=2$ versus $L=3$ taps (newest sample first).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-02">
<summary>Hint and Full Solution (Vol. 3 · E06-02)</summary>

- **Starting hint**: List the causal regressor $\vec x[n]$ at each step $n=0,\ldots,3$ and check whether the two-sample delay lies inside the tap window of $L=2$ versus $L=3$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-02](../solutions_en/exercises/ch06.md#e06-02)
</details>

<a id="e06-03"></a>

#### E06-03: What Does Double-Talk Freezing Protect?

Let reference $x=[1,1,1,1]$ and microphone input $d=[1,1,2,2]$, where the true single-tap path is $1$ and unit near-end speech enters on the final two samples. Start from $\hat w_0=0.9$ with $\mu=0.5$ and $\varepsilon_{\mathrm{nlms}}=0$. Compare freezing versus continuing updates on the last two steps, and compute $\mathrm{ERLE}$ over the first two single-talk steps.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-03">
<summary>Hint and Full Solution (Vol. 3 · E06-03)</summary>

- **Starting hint**: Track $\hat w[n]$ and a priori residuals step by step, then evaluate ERLE strictly on the far-end single-talk window.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-03](../solutions_en/exercises/ch06.md#e06-03)
</details>

<a id="e06-04"></a>

#### E06-04: Why Can Subtraction Make the Signal Louder?

At one frequency bin, let true echo be nonzero complex scalar $Y$, and let the estimated replica have exact amplitude with phase error $\phi$: $\hat Y=e^{\mathrm{j}\phi}Y$. Compute the residual-to-echo power ratio and ideal $\mathrm{ERLE}$ at $\phi=0^\circ$, $60^\circ$, and $180^\circ$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-04">
<summary>Hint and Full Solution (Vol. 3 · E06-04)</summary>

- **Starting hint**: Expand $|Y-\hat Y|^2/|Y|^2=|1-e^{\mathrm{j}\phi}|^2$ in terms of $\cos\phi$ and check where the ratio crosses $1$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-04](../solutions_en/exercises/ch06.md#e06-04)
</details>

<a id="e06-05"></a>

#### E06-05: Can the Noise Floor Mask Further Echo-Cancellation Gains?

Take true echo $\vec y=[1,1,-1,-1]^\top/2$ and orthogonal background noise $\vec v=[1,-1,1,-1]^\top/20$, forming microphone input $\vec d=\vec y+\vec v$. Assume linear AEC cancels $100\%$ of the echo so output is pure noise $\vec e=\vec v$. Find the measured input-to-output total power ratio in dB.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-05">
<summary>Hint and Full Solution (Vol. 3 · E06-05)</summary>

- **Starting hint**: Use orthogonality $\vec y^\top\vec v=0$ to compute total input and output energies, then convert their ratio to dB.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-05](../solutions_en/exercises/ch06.md#e06-05)
</details>

<a id="e06-06"></a>

#### E06-06: What Remains After Best Linear Projection of a Cubic Nonlinearity on a Pure Tone?

At $16\ \mathrm{kHz}$, generate a $32000$-sample ($2\ \mathrm{s}$) $500\ \mathrm{Hz}$ sine wave $x[n]=0.4\sin\theta_n$ with $\theta_n=2\pi\times 500n/16000$. Pass it through memoryless cubic distortion $d[n]=x[n]+2x^3[n]$ with no speech or noise. Find the optimal linear gain $g=\langle x,d\rangle/\langle x,x\rangle$, linear replica $\hat d[n]=g x[n]$, residual waveform, and theoretical $\mathrm{ERLE}$ ceiling.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-06">
<summary>Hint and Full Solution (Vol. 3 · E06-06)</summary>

- **Starting hint**: Expand $\sin^3\theta$ using the triple-angle identity to separate the fundamental component from the orthogonal third harmonic.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-06](../solutions_en/exercises/ch06.md#e06-06)
</details>

<a id="e06-07"></a>

#### E06-07: How Does an Inverted-Polarity Echo Fool Maximum Positive Peak Picking?

Let reference $x=[1,0,0,0]$ pass through an inverted-polarity speaker to yield delayed negative echo $d=[0,0,-1,0]$. Define nonnegative-lag cross-correlation $r_{xd}[k]=\sum_n x[n]d[n+k]$ for $k=0,1,2,3$. Compare the delay chosen by maximum signed value against maximum absolute value (see [algorithm mini-cases](../codes/chapters/ch06/aec_algorithm_minicases.py)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-07">
<summary>Hint and Full Solution (Vol. 3 · E06-07)</summary>

- **Starting hint**: Evaluate $r_{xd}[k]$ for all four lags $k=0,1,2,3$ and compare $\arg\max r_{xd}[k]$ with $\arg\max |r_{xd}[k]|$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-07](../solutions_en/exercises/ch06.md#e06-07)
</details>

<a id="e06-08"></a>

#### E06-08: Why Can't Pure Proportionate Adaptation Start from All-Zero Weights?

Take $L=2$, zero initial weights $\hat{\vec w}=[0,0]^\top$, pure proportionate mode $\kappa=1$, $\varepsilon_g>0$, and $\delta>0$, with arbitrary nonzero $\vec x$ and $e$. Compute the update direction from IPNLMS proportionate weighting Eq. (A-6) in [Advanced AEC](../deep-dives_en/aec-advanced-filters.md#41-ipnlms-weighted-minimum-disturbance-adaptation).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-08">
<summary>Hint and Full Solution (Vol. 3 · E06-08)</summary>

- **Starting hint**: Substitute $\kappa=1$ and $\|\hat{\vec w}\|_1=0$ into the diagonal gain entries $g_j$ and inspect the resulting step vector.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-08](../solutions_en/exercises/ch06.md#e06-08)
</details>

<a id="e06-09"></a>

#### E06-09: How Many Seconds Is RLS's "Memory Length"?

Under continuous unfrozen updates with forgetting factor $\lambda=0.99$, compute the exponential weight decay after $100$ updates. Then convert this horizon into physical seconds for both $16\ \mathrm{kHz}$ sample-by-sample updates and $10\ \mathrm{ms}$ frame-by-frame updates.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-09">
<summary>Hint and Full Solution (Vol. 3 · E06-09)</summary>

- **Starting hint**: Evaluate $\lambda^{100}$ and $N_{\mathrm{eff},\infty}=(1+\lambda)/(1-\lambda)$, then multiply by the update period in each regime.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-09](../solutions_en/exercises/ch06.md#e06-09)
</details>

<a id="e06-10"></a>

#### E06-10: Does a Two-Band Model Always Save Taps and Latency?

Suppose a fullband echo path has $L=4$ nonzero time-domain taps. To represent it exactly using an unconstrained 2-point Haar full cross-band state model, find the minimum subband order $K$, total independent real weights, and how many extra samples one must wait after a block's first sample arrives.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-10">
<summary>Hint and Full Solution (Vol. 3 · E06-10)</summary>

- **Starting hint**: Check $K=\lfloor L/2\rfloor+1$ for the $2\times 2$ cross-band matrix and count buffering delay for a 2-sample analysis block.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-10](../solutions_en/exercises/ch06.md#e06-10)
</details>

<a id="e06-11"></a>

#### E06-11: If Reference and Near-End Are Orthogonal, Why Do Online Weights Still Move?

Take true single-tap path $h=0.8$, zero-mean reference $\vec x=[1,1,-1,-1]^\top$, and orthogonal near-end speech $\vec s=[0.5,-0.5,0.5,-0.5]^\top$, forming $d[n]=h x[n]+s[n]$. Find the 4-sample batch least-squares solution first. Then start online NLMS Eq. (6-3) from exact truth $w_{-1}=0.8$ with $\mu=0.5$ and $\varepsilon_{\mathrm{nlms}}=0$ ($x^2[n]=1$ everywhere) and observe why weights drift (see [single-step & orthogonality exercises](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-11">
<summary>Hint and Full Solution (Vol. 3 · E06-11)</summary>

- **Starting hint**: Separate the global batch normal equation from each instantaneous per-step gradient $e[n]x[n]$ when $s[n]\neq 0$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-11](../solutions_en/exercises/ch06.md#e06-11)
</details>

<a id="e06-12"></a>

#### E06-12: Why Does a Shared Residual Also Need Shared Normalization?

In a two-channel single-tap model, set $x_1=x_2=1$, $d=1$, zero initial weights, and $\mu=1.5$ ($\varepsilon_{\mathrm{nlms}}=0$ on nonzero denominators). Compute shared residual $e=1-w_1-w_2$ per Eq. (6-13) and update both branches simultaneously. Compare stability when normalizing by joint energy $x_1^2+x_2^2=2$ versus per-channel energy $x_r^2=1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-12">
<summary>Hint and Full Solution (Vol. 3 · E06-12)</summary>

- **Starting hint**: Compute the exact a posteriori residual contraction factor for both normalizations and check whether its magnitude stays below $1$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-12](../solutions_en/exercises/ch06.md#e06-12)
</details>

<a id="e06-13"></a>

#### E06-13: Why Does Perfect Training Cancellation Fail When the Program Changes?

Let true single-tap stereo echo paths be $\vec h=[1,2]^\top$, while mono-program training stops at $\hat{\vec h}=[1.5,1.5]^\top$. During training, left and right channels match identically: $x_1=x_2=[1,-1]$. Freeze the weights and test holdout performance on an anti-phase stereo sample $[x_1,x_2]=[1,-1]$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-13">
<summary>Hint and Full Solution (Vol. 3 · E06-13)</summary>

- **Starting hint**: Compute true echo and predicted echo on both training and anti-phase holdout vectors to see the nullspace component emerge.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-13](../solutions_en/exercises/ch06.md#e06-13)
</details>

<a id="e06-14"></a>

#### E06-14: How Much Causal Delay Remains After Reference Alignment?

Suppose true echo is a pure delay of $D=3$ samples. Shift the reference by buffer offset $\delta$ to form $x_a[n]=x[n-\delta]$ (here $\delta$ denotes integer sample delay compensation, not the frequency-domain floor). An $L=3$ causal FIR spans relative lags $\{0,1,2\}$. Test whether this 3-tap filter can represent the echo exactly for $\delta=1$, $3$, and $4$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-14">
<summary>Hint and Full Solution (Vol. 3 · E06-14)</summary>

- **Starting hint**: Compute the remaining relative lag $D-\delta$ for each case and check whether it lies in $\{0,1,2\}$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-14](../solutions_en/exercises/ch06.md#e06-14)
</details>

<a id="e06-15"></a>

#### E06-15: Why Does Slow Clock Drift Destroy Waveform Subtraction?

Take nominal sampling rate $f_s=16\ \mathrm{kHz}$ and a crystal sampling rate offset $\rho=250\times 10^{-6}$ ($250\ \mathrm{ppm}$) between playback and capture. Residual sample lag grows linearly as $\Delta n(t)=\rho f_s t$. For a steady $1\ \mathrm{kHz}$ tone with exact replica amplitude, compute the phase drift and residual-to-echo power ratio at $t=1\ \mathrm{s}$ and $t=2\ \mathrm{s}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-15">
<summary>Hint and Full Solution (Vol. 3 · E06-15)</summary>

- **Starting hint**: Convert accumulated time slip $\rho t$ into phase shift $\phi(t)=2\pi f\rho t$, then substitute into $2(1-\cos\phi)$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-15](../solutions_en/exercises/ch06.md#e06-15)
</details>

<a id="e06-16"></a>

#### E06-16: Why Does a Short Residual Persist After the Reference Recovers?

The speaker plays continuous sequence $x=[1,2,3,4,5,6]$ (zero for $n<0$) through a true two-tap path matched by frozen weights $h=[1,0.5]$. A brief software dropout zeroes reference indices $n=2,3$, feeding $x_a=[1,2,0,0,5,6]$ to the AEC (no speech or noise). Compute true echo $\vec y$, prediction $\hat{\vec y}$, and residual $\vec e$ sample by sample.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-16">
<summary>Hint and Full Solution (Vol. 3 · E06-16)</summary>

- **Starting hint**: Evaluate $\hat y[n]=x_a[n]+0.5x_a[n-1]$ at $n=4$ to see how the zeroed past sample lingers inside the tap history.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-16](../solutions_en/exercises/ch06.md#e06-16)
</details>

<a id="e06-17"></a>

#### E06-17: What Fake Improvement Does Scoring with A Posteriori Residuals Produce?

Take scalar Kalman prior $w^-=0$, $P^-=1$, disturbance variance $\Psi=1$, reference $x=1$, and observation $d=2$. Compare the true causal a priori residual $e^-$ against the a posteriori residual $e^+$ recomputed on the same sample after updating $w$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-17">
<summary>Hint and Full Solution (Vol. 3 · E06-17)</summary>

- **Starting hint**: Compute Kalman gain $K=P^-x/(P^-x^2+\Psi)$ and $w^+=w^-+Ke^-$, then compare $|e^-|^2$ with $|e^+|^2$ in dB.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-17](../solutions_en/exercises/ch06.md#e06-17)
</details>

<a id="e06-18"></a>

#### E06-18: Does the Mean of Blockwise dB ERLE Equal Whole-Window ERLE?

Two consecutive far-end single-talk blocks have true echo energies $[1,100]$ and residual echo energies $[0.01,100]$ (zero noise and speech). Compare averaging the per-block dB ERLE values against summing energies across both blocks first per Eq. (6-15).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-18">
<summary>Hint and Full Solution (Vol. 3 · E06-18)</summary>

- **Starting hint**: Compute $10\log_{10}(1/0.01)$ and $10\log_{10}(100/100)$ separately, then compare their arithmetic mean to $10\log_{10}(101/100.01)$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-18](../solutions_en/exercises/ch06.md#e06-18)
</details>

<a id="e06-19"></a>

#### E06-19: If Reference and Near-End Are Uncorrelated, Why Can NLMS's Expected Direction Still Bias?

Let single-tap true path be $h=0.8$ with $d=hx+s$. Each step draws one of the four nonzero states below independently with probability $1/4$. Take $\varepsilon_{\mathrm{nlms}}=0$ and fixed $0<\mu<2$. Compare the ensemble ordinary least-squares optimum against the **conditional expectation of one NLMS step given weight $w$**.

| State | $x$ | $s$ | $xs$ | $s/x$ |
|---|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | −1 | −1 | 1 | 1 |
| 3 | 2 | −0.5 | −1 | −0.25 |
| 4 | −2 | 0.5 | −1 | −0.25 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-19">
<summary>Hint and Full Solution (Vol. 3 · E06-19)</summary>

- **Starting hint**: Compare $\mathbb{E}[xs]$ against $\mathbb{E}[s/x]$ across the four states to find the stationary point where $\mathbb{E}[\Delta w]=0$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-19](../solutions_en/exercises/ch06.md#e06-19)
</details>

<a id="e06-20"></a>

#### E06-20: Inside the Injected Increment Error, How Much Is Gain Scaling vs. Other Distortion?

In the §6.9.1 dual-run near-end probe, let known near-end reference be $\vec s=[1,-1,1,-1]^\top$ and orthogonal distortion be $\vec r=0.3[1,1,-1,-1]^\top$, producing output increment $\vec\Delta=0.8\vec s+\vec r=[1.1,-0.5,0.5,-1.1]^\top$. Use Eq. (6-16) to compute projection gain $g_\Delta$ and the orthogonal decomposition of $E_\Delta$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-20">
<summary>Hint and Full Solution (Vol. 3 · E06-20)</summary>

- **Starting hint**: Verify $\vec s^\top\vec r=0$, then split $\|\vec\Delta-\vec s\|_2^2/\|\vec s\|_2^2$ into $(g_\Delta-1)^2$ plus orthogonal distortion power.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-20](../solutions_en/exercises/ch06.md#e06-20)
</details>

<a id="e06-21"></a>

#### E06-21: How Does Two-Column Affine Projection Compute Step by Step?

Take two-tap true path $\vec h^\star=[1/2,1/4]^\top=(0.50,0.25)$ and noiseless reference $x[-1]=0, x[0]=1, x[1]=2$. This defines two constraint lines: step $0$ gives $w_0=1/2$ ($d[0]=1/2$, frozen to populate the window) and step $1$ gives $2w_0+w_1=5/4$ ($d[1]=5/4$).

To match Figure 52's non-collinear geometry, start from $\vec w^{(0)}=[0.00,0.45]^\top=[0,9/20]^\top$ with $\mu=1$. At step $1$, compute one step of unregularized NLMS ($K=1,\delta=0$), regularized APA ($K=2,\delta=1$), and unregularized APA ($K=2,\delta=0$), along with distances to $\vec h^\star$. Also verify the zero-initialized control $\vec w^{(0)}=\vec 0$ in the [affine projection demo](../codes/chapters/ch06/aec_affine_projection_demo.py).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-21">
<summary>Hint and Full Solution (Vol. 3 · E06-21)</summary>

- **Starting hint**: Form the $2\times 2$ regressor matrix $\mathbf U$ and Gram matrix $\mathbf U^\top\mathbf U+\delta\mathbf I$, then apply the APA step from $\vec w^{(0)}$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-21](../solutions_en/exercises/ch06.md#e06-21)
</details>

<a id="e06-22"></a>

#### E06-22: Why Can't Previously Emitted Residuals Be Spliced Into the New Window?

Keep the zero-initialized E06-21 reference, true path, and $\mu=1,\delta=1$, but allow normal adaptation at step $0$ (unfrozen). At step $1$, compare recomputing the full window error with current weights $\vec w_0$ per Eq. (A-7) in [Advanced AEC](../deep-dives_en/aec-advanced-filters.md#42-affine-projection-apa-push-through-reduction-and-ar1-noise-amplification) against the common bug of splicing step $0$'s stale emitted residual into the window.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-22">
<summary>Hint and Full Solution (Vol. 3 · E06-22)</summary>

- **Starting hint**: Compute $\vec w_0$ after the unfrozen step-$0$ update, then contrast the recomputed window error $\vec d-\mathbf U^\top\vec w_0$ with the stale-residual vector.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-22](../solutions_en/exercises/ch06.md#e06-22)
</details>

<a id="e06-23"></a>

#### E06-23: Can Regularization Make a Rank-Deficient Window Identifiable?

Take two taps, zero initial weights, $\mu=1$, and $x[-1]=1$. Step $0$ receives $(x[0]=1,d[0]=1)$ (frozen) and step $1$ receives identical $(x[1]=1,d[1]=1)$ (updated), producing rank-$1$ matrix $\mathbf U=\mathbf 1\mathbf 1^\top$ and $\vec e^-=[1,1]^\top$. Compare $\delta=0$ versus $\delta=1$, then scale both reference and mic by $10\times$ to see how fixed $\delta$ alters the update.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-23">
<summary>Hint and Full Solution (Vol. 3 · E06-23)</summary>

- **Starting hint**: Check which subspace $\mathbf U(\mathbf U^\top\mathbf U+\delta\mathbf I)^{-1}\vec e^-$ spans and how scaling $\mathbf U$ by $10$ shifts the ratio of signal energy to $\delta$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-23](../solutions_en/exercises/ch06.md#e06-23)
</details>

<a id="e06-24"></a>

#### E06-24: How Do Path Priors Select Solutions, and Why Is Independent Holdout Still Needed?

Let true two-tap path be $\vec h=[1,2]^\top$. During training, reference stays constant at $1$ and echo stays $3$, yielding the same rank-$1$ matrix $\mathbf U=\mathbf 1\mathbf 1^\top$ as E06-23. Set $\mu=1,\delta=1$ with step $0$ frozen and step $1$ updated. Compare starting from true prior $[1,2]^\top$, wrong prior $[2,1]^\top$, and zero $[0,0]^\top$, then test frozen holdout error on difference regressor $[1,-1]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-24">
<summary>Hint and Full Solution (Vol. 3 · E06-24)</summary>

- **Starting hint**: Note that updates lie strictly along $[1,1]^\top$, leaving the orthogonal $[1,-1]^\top$ component untouched from the initial prior.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-24](../solutions_en/exercises/ch06.md#e06-24)
</details>

<a id="e06-25"></a>

#### E06-25: Why Can Higher Projection Order Pay a Noise Penalty Under Colored References?

Using the fixed seed in the companion script, generate $32000$ samples at $16\ \mathrm{kHz}$ of colored AR(1) reference $x[n]=0.98x[n-1]+\eta[n]$ ($\sigma_\eta=0.015$). Convolve with a $16$-tap sparse path having $[0.6,-0.2,0.1,0.05]$ at lags $0,3,7,13$ (keeping $13$ tail samples, $32013$ total), plus independent Gaussian noise $v[n]$ ($\sigma_v=0.003$).

Train time-domain NLMS ($K=1$) and APA ($K=2,4$) from zero weights with $\mu=0.2$ and $\varepsilon_{\mathrm{nlms}}=\delta=0.001$ over `[0, 24000)`, then freeze. On the $N_{\mathcal I}=8000$-sample holdout window $\mathcal I=$ `[24000, 32000)`, evaluate relative tap error and holdout power decomposition:

$$\begin{aligned}
\rho_h&=\frac{\|\vec w_{\mathrm{tr}}-\vec h\|}{\|\vec h\|},\\
\varepsilon_{y,n}&=y[n]-\hat y^-[n],\qquad
e^-[n]=\varepsilon_{y,n}+v[n],\\
P_{\mathrm{clean}}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}\varepsilon_{y,n}^2,\qquad
P_v=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}v^2[n],\\
C_{\varepsilon v}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}\varepsilon_{y,n}v[n],\\
P_{\mathrm{total}}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}(e^-[n])^2
 =P_{\mathrm{clean}}+P_v+2C_{\varepsilon v}.
\end{aligned}\tag{6-17}$$

Compare holdout trends across $K=1,2,4$ for both noiseless control and noisy observation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-25">
<summary>Hint and Full Solution (Vol. 3 · E06-25)</summary>

- **Starting hint**: Compare how fast $P_{\mathrm{clean}}$ drops without noise versus how observation noise $v[n]$ amplifies tap variance under high $\rho=0.98$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-25](../solutions_en/exercises/ch06.md#e06-25)
</details>

<a id="e06-26"></a>

#### E06-26: Given Current Playback Gain, Why Does Post-Multiplying Echo Prediction Still Fail?

Take early pre-volume reference $x=[1,1,1,1]$ (append $x[4]=0$ for the full convolution tail; zero for $n<0$) and frozen true two-tap path $h=[1,1/2]$. Digital gain doubles at $n=2$, giving gain sequence $g=[1,1,2,2,2]$. Compute sample by sample: true echo, fixed early-reference prediction, post-multiplied prediction $g[n]\hat y_{\mathrm{early}}[n]$, and late-reference prediction from $r[n]=g[n]x[n]$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-26">
<summary>Hint and Full Solution (Vol. 3 · E06-26)</summary>

- **Starting hint**: Evaluate Eq. (6-14) at the gain transition $n=2$ where $g[n-1]=1$ still differs from $g[n]=2$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-26](../solutions_en/exercises/ch06.md#e06-26)
</details>

<a id="e06-27"></a>

#### E06-27: When the Current Reference Is Silent, Why Can the Microphone Still Hold Pure Echo?

Split a sequence into three $4$-sample frames: frame $0$ plays $[1,-1,1,-1]$, and the next two frames ($8$ samples) stay strictly zero. Let the acoustic path have one delayed reflection $h[4]=1/2$, with $s[n]\equiv 0$ and zero noise. Feed reference and mic into the §6.4.1 detector (mean-removed RMS threshold $0.1$, absolute NCC threshold $0.8$), comparing output labels against physical content frame by frame.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-27">
<summary>Hint and Full Solution (Vol. 3 · E06-27)</summary>

- **Starting hint**: Compute microphone signal $d[n]=0.5x[n-4]$ across all three frames and check which frame looks like "mic-only activity."
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-27](../solutions_en/exercises/ch06.md#e06-27)
</details>

<a id="e06-28"></a>

#### E06-28: Verifying Gain Transitions and Pure Echo Tails on Actual 16-Bit PCM

Combine E06-26's gain step and E06-27's pure echo tail into a $16\ \mathrm{kHz}$ asset (matching Figure 69). Start with a $32000$-sample ($2.0\ \mathrm{s}$) dual-tone source $0.08\cos(2\pi\cdot 500n/16000)+0.06\sin(2\pi\cdot 730n/16000)$, apply $320$-sample raised-sine fade-in/out, and append $1600$ zeros for a $100\ \mathrm{ms}$ tail ($33600$ samples total).

Double digital gain from $1$ to $2$ at sample $16000$ ($1.0\ \mathrm{s}$, holding $g[n]=2$ in the tail). Use frozen true $1601$-tap sparse path $h[0]=0.7, h[1600]=0.35$:

$$\begin{gathered}
y[n]=0.7r[n]+0.35r[n-1600],\\
\hat y_{\mathrm{early}}[n]=0.7x[n]+0.35x[n-1600],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_{\mathrm{early}}[n].
\end{gathered}\tag{6-18}$$

Compute analytical mean-square errors and 16-bit PCM verification numbers on the transition window $[16000,17600)$, steady doubled window $[19200,28800)$, and post-playback tail $[32000,33600)$.

Companion listening (bundled synthetic PCM; listen in this order):

- [Pre-gain early reference](../codes/chapters/ch06/reference_audio/reference_early.wav)
- [Post-gain late reference](../codes/chapters/ch06/reference_audio/reference_late.wav)
- [True echo with complete tail](../codes/chapters/ch06/reference_audio/reference_echo.wav)
- [Early-reference fixed-prediction residual](../codes/chapters/ch06/reference_audio/reference_early_residual.wav)
- [Wrong post-multiplied gain residual](../codes/chapters/ch06/reference_audio/reference_wrong_gain_residual.wav)
- [Late-reference fixed-prediction residual](../codes/chapters/ch06/reference_audio/reference_late_residual.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch06/reference_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-28">
<summary>Hint and Full Solution (Vol. 3 · E06-28)</summary>

- **Starting hint**: Compute mean-square signal power $P_x=(0.08^2+0.06^2)/2$ first, then apply Eq. (6-14) over each of the three windows.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-28](../solutions_en/exercises/ch06.md#e06-28)
</details>

<a id="e06-29"></a>

#### E06-29: Hammerstein Condition Numbers and Coordinate Decoupling for Odd Power vs. Orthogonal Legendre Bases

Let normalized reference follow $x\sim\mathcal U(-1,1)$, with even moments $\mathbb{E}[x^{2k}]=1/(2k+1)$ and zero odd moments. Compare odd power basis $\vec\psi_{\mathrm{pow}}(x)=[x,x^3,x^5]^\top$ against orthogonal Legendre basis $\vec\psi_{\mathrm{leg}}(x)=[P_1(x),P_3(x),P_5(x)]^\top$:

$$\begin{aligned}
P_1(x)&=x,\qquad
P_3(x)=\frac{1}{2}(5x^3-3x),\\
P_5(x)&=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}\tag{6-19}$$

Given true memoryless odd distortion $y(x)=x-0.5x^3+0.63x^5$ ($\vec c_{\mathrm{pow}}=[1,-0.5,0.63]^\top$), find both Gram matrix condition numbers, the Legendre weights, and the optimal single-branch linear truncation gain (see [nonlinear & stereo core](../codes/chapters/ch06/core/nonlinear_and_stereo.py)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-29">
<summary>Hint and Full Solution (Vol. 3 · E06-29)</summary>

- **Starting hint**: Build the $3\times 3$ Gram matrices from $\mathbb{E}[x^{2k}]=1/(2k+1)$ and use Legendre orthogonality $\mathbb{E}[P_m(x)P_n(x)]=\delta_{mn}/(2n+1)$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-29](../solutions_en/exercises/ch06.md#e06-29)
</details>

<a id="e06-30"></a>

#### E06-30: Stereo TV-APF Decorrelation, Physical ANC Causality Deadlines, and Dual-Filter Switching

Perform exact arithmetic checks on three engineering boundaries from §§6.1, 6.4, and 6.7–6.8 (see [nonlinear & stereo core](../codes/chapters/ch06/core/nonlinear_and_stereo.py)):

1. **TV-APF full-rank recovery**: Let remote mono source $s=[1,0,0,1,0]$ (zero for $n<0$), left channel $x_1[n]=s[n]$, and right channel pass through first-order all-pass $x_2[n]=-a_n x_2[n-1]+a_n s[n]+s[n-1]$. Each channel uses two taps (row $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$). Using snapshots $n\in\{0,1,3,4\}$, prove fixed $a_n\equiv 0.5$ is rank-deficient, then verify full rank for stepped $a=[0,0,0,0.5,0.5]$.

2. **Physical ANC sub-millisecond causality deadline**: Set $c=343\ \mathrm{m/s}$ and $f_s=16\ \mathrm{kHz}$. Active Noise Control (ANC) requires the secondary anti-noise wave to arrive before primary noise reaches the error point:

    $$\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}.\tag{6-20}$$

    For primary path $d_{\mathrm{p}}=0.12\ \mathrm{m}$ and secondary path $d_{\mathrm{s}}=0.02\ \mathrm{m}$, find maximum allowed electronic latency $\tau_{\mathrm{elec,max}}$ (in $\mathrm{ms}$ and samples). Compare with $N=128$ ($8\ \mathrm{ms}$) PBFDAF and open-loop digital AEC. For automotive In-Car Communication (ICC) ITU-T P.1150 comb-filtering limits, see [Chapter 11 §11.4](11_selection-guide.md#sec-11-4) and [Exercise E11-22](11_selection-guide.md#e11-22).

3. **Foreground/Shadow dual-filter gating**: Given window residual energies $E_{\mathrm{fg}}>0, E_{\mathrm{sh}}\ge 0$, coherence $c_{xd}\in[0,1]$, and thresholds $\eta_{\mathrm{copy}}=0.25, \eta_{\mathrm{reset}}=2.0, \tau_c=0.8$:

    $$\begin{aligned}
    \text{Copy }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
    &\iff (E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}})
          \land(c_{xd}\ge\tau_c),\\
    \text{Reset }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
    &\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
    \end{aligned}\tag{6-21}$$

    Determine the decision for three windows: A ($E_{\mathrm{fg}}=1.28, E_{\mathrm{sh}}=0.08, c_{xd}=0.95$), B ($1.00, 2.50, 0.25$), and C ($1.00, 0.20, 0.30$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-30">
<summary>Hint and Full Solution (Vol. 3 · E06-30)</summary>

- **Starting hint**: Check the $4\times 4$ determinant in part 1, convert path difference $(d_{\mathrm{p}}-d_{\mathrm{s}})/c$ to samples in part 2, and evaluate both logical predicates in part 3.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-30](../solutions_en/exercises/ch06.md#e06-30)
</details>

<a id="e06-31"></a>

#### E06-31: PBFDKF Double-Talk Variance Inflation $\Psi_e$ and Steady-State Forgetting Factor $A$

Building on §6.6.5 and [Advanced AEC §6](../deep-dives_en/aec-advanced-filters.md#6-partitioned-block-frequency-domain-kalman-filter-pbfdkf), consider the single-bin state-space PBFDKF model (see [Chapter 6 comprehensive experiments](../codes/chapters/ch06/chapter06_experiments.py)). State transition is $W_{\ell+1}=A W_\ell+\Delta W_\ell$, where $(A,\Psi_\Delta,\Psi_e)$ correspond to $(a,\Phi,\Psi)$ in Eq. (A-11) of the deep-dive manual, with process noise variance $\Psi_\Delta=(1-A^2)\sigma_W^2$.

Take true path $W=1.0$, block-$0$ prior $\hat W_0^-=0.8$, prior error variance $P_0^-=0.04$, reference $X=1.0$, and noise $v=0$. Initial error is $\widetilde W_0=W-\hat W_0^-=0.2$, giving $-13.98\ \mathrm{dB}$ normalized misalignment.

1. Compare three update regimes under loud double-talk ($s=2.0$, a priori residual $e=\widetilde W_0 X+s=2.2$). Find Kalman gain $K=P_0^-X^*/(P_0^-|X|^2+\Psi_e)$, posterior weight $\hat W_1$, error $\widetilde W_1=W-\hat W_1$, and misalignment change $20\log_{10}(|\widetilde W_1|/|\widetilde W_0|)$:

    - (a) **Clean far-end single-talk**: $s=0$, $e=0.2$, $\Psi_e=0.01$.
    - (b) **Unprotected double-talk**: $s=2.0$, $e=2.2$, fixed $\Psi_e=0.01$.
    - (c) **Adaptive-variance PBFDKF**: $s=2.0$, $e=2.2$, instantaneous $\hat\Psi_e=|e|^2=4.84$. Also check ML estimate $\hat\Psi_e^{\mathrm{ML}}=\max(0,|e|^2-|X|^2P_0^-)=4.80$ and inverted burst $s=-2.0$.

2. Under stationary single-talk ($\sigma_W^2=1.0, |X|=1.0, \Psi_e=0.01$), solve the scalar Riccati fixed point $P_\infty^-=A^2 P_\infty+\Psi_\Delta$, $P_\infty=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$. Compare $A=0.999$ against $A=0.99$ on effective memory, steady-state gain $K_\infty$, and excess error floor $P_\infty$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-31">
<summary>Hint and Full Solution (Vol. 3 · E06-31)</summary>

- **Starting hint**: Substitute each $\Psi_e$ into the scalar Kalman gain for part 1, then reduce the Riccati fixed point to a quadratic in $P_\infty^-$ for part 2.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-31](../solutions_en/exercises/ch06.md#e06-31)
</details>

<a id="e06-32"></a>

#### E06-32: Residual Echo Suppression Wiener Gain Floor $G_{\min}$ and Comfort Noise Level Matching

Building on §6.5.1 (see [Chapter 6 comprehensive experiments](../codes/chapters/ch06/chapter06_experiments.py)), let single-bin near-end speech PSD be $\hat\Phi_{ss}$, residual echo PSD be $\hat\Phi_{bb}$ (corresponding to $\hat\Phi_{e_{\mathrm{res}}}$ in §6.5.1), and stationary noise PSD be $\hat\Phi_{vv}=0.01$ ($-20.00\ \mathrm{dB}$). Apply floored Wiener RES gain with $G_{\min}=0.1$ ($-20.00\ \mathrm{dB}$):

$$G_{\mathrm{RES}} = \max\!\left(G_{\min},\;\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{bb}+\hat\Phi_{vv}}\right).$$

For the two frames below, find the unclamped gain, actual $G_{\mathrm{RES}}$, residual echo suppression (dB), near-end attenuation (dB), and noise floor without CNG. Then compute required comfort noise power $\Phi_{\mathrm{CNG}}=\max\bigl(0,(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}\bigr)$ to hold constant floor $\Phi_{\mathrm{target}}=\hat\Phi_{vv}=0.01$:

- (a) **Far-end single-talk frame**: $\hat\Phi_{ss}=0$, $\hat\Phi_{bb}=0.25$, $\hat\Phi_{vv}=0.01$.
- (b) **Double-talk frame**: $\hat\Phi_{ss}=1.0$, $\hat\Phi_{bb}=0.25$, $\hat\Phi_{vv}=0.01$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch06.md#e06-32">
<summary>Hint and Full Solution (Vol. 3 · E06-32)</summary>

- **Starting hint**: Evaluate the Wiener fraction, apply the $0.1$ floor, convert $20\log_{10} G_{\mathrm{RES}}$ to dB, and solve for power deficit $(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}$.
- **Full derivation and check**: See [solutions_en/exercises/ch06.md#e06-32](../solutions_en/exercises/ch06.md#e06-32)
</details>

<a name="sec-6-11"></a>

### 6.11 Further Reading

1. **Hänsler & Schmidt, *Acoustic Echo and Noise Control: A Practical Approach* (Wiley, 2004)** — Comprehensive treatment of adaptive filtering, subband/frequency-domain architectures, double-talk control, residual suppression, and hands-free terminal engineering ([Wiley monograph page](https://onlinelibrary.wiley.com/doi/book/10.1002/0471678406)).
2. **Benesty et al., *Advances in Network and Acoustic Echo Cancellation* (Springer, 2001)** — Deep coverage of partitioned frequency-domain filters, proportionate adaptation (PNLMS/IPNLMS), and stereo non-uniqueness theory.
3. **Enzner et al., *Acoustic Echo Control* (Elsevier, 2014)** — Unifies linear cancellation, residual suppression, nonlinear modeling, and multi-channel extensions through state-space frequency-domain Kalman filtering ([Publisher chapter page](https://www.sciencedirect.com/science/article/pii/B9780123965011000303)).
4. **Breining et al., "Acoustic Echo Control: An Application of Very-High-Order Adaptive Filters," *IEEE Signal Processing Magazine*, 1999** — Classic survey of long impulse responses, nonlinearities, double-talk, and path time-variation.
5. **Primary Neural and Hybrid AEC Literature (2021–2026)**: [AECMOS (`arXiv:2110.03010`)](https://arxiv.org/abs/2110.03010), [ICASSP 2023 AEC Challenge (`arXiv:2309.12553`)](https://arxiv.org/abs/2309.12553), [NKF-AEC (`arXiv:2207.11388`)](https://arxiv.org/abs/2207.11388), [State-Space & Neural AEC Survey (`arXiv:2501.16367`)](https://arxiv.org/abs/2501.16367), [DeepVQE (`arXiv:2306.03177`)](https://arxiv.org/abs/2306.03177), [Align-ULCNet (`arXiv:2410.13620`)](https://arxiv.org/abs/2410.13620), [EchoFree (`arXiv:2508.06271`)](https://arxiv.org/abs/2508.06271), and [VS-TF NLMS (`arXiv:2610.09655`)](https://arxiv.org/abs/2610.09655).
6. **Companion entry points**: See the Layer 2 manual [Advanced Acoustic Echo Cancellation](../deep-dives_en/aec-advanced-filters.md#1-six-generations-of-linear-adaptive-filters) for matrix proofs and PBFDKF derivations, and the Layer 4 [Living Ecosystem Yearbook (§1.3)](../ecosystem/frontiers_EN.md#sec-aec-frontiers) for verified 2021–2026 AEC and full-duplex frontiers, AEC Challenge calendars, and AECMOS (plus [Section 3](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions) for current ITU-T editions).

> **End-of-Chapter Handoff**: This chapter canceled the device's own loudspeaker echo using a known digital reference, grounding the split between linear subtraction and residual suppression in T5 loopback tap-off and Foreground/Shadow dual filters. Once echo is gone, distant speech still carries long room-reverberation tails with no external reference available to subtract directly. [Chapter 7: Dereverberation (WPE)](07_wpe-dereverberation.md) next uses the arrival-time gap between direct speech and late reflections to predict and strip late reverberation blindly.

---

> 📄 Page Info: 21 figures (including 7 native bilingual intuition figures) | [Back to Overview](00_overview.md)
