🌐 [简体中文](../chapters/06_aec.md) ｜ **English**

> Chapter 6 · [Overview](00_overview.md) | Previous: [Chapter 5](05_beamforming.md) | Next: [Chapter 7](07_wpe-dereverberation.md)

---

## 6. Acoustic Echo Cancellation (AEC)

Chapters 4, 5, and 9 examine sound-source directions, spatial beams, and trajectories. This chapter turns to the acoustic echo generated when a device's own loudspeaker playback returns to its microphones; late reverberation tails and multi-speaker mixtures are treated in Chapters 7 and 8, respectively.

Because this chapter spans foundational linear adaptive filtering through production full-duplex closed loops, it uses a **single-file dual-track roadmap** so you can study in two focused passes:

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (Read Straight Through)** | `§6.1` → `§6.2` → `§6.3` (nonlinear floor & Smart PA tap-off) → `§6.4` → `§6.5.1–6.5.2` → `§6.7.1` → `§6.8` → `§6.9` | Master linear echo, NLMS, and PBFDAF cleanly, then cover amplifier clipping floors and Smart PA tap-offs, bulk-delay alignment, double-talk control, RES/CNG and hybrid AEC, AEC→BF cascade order, T1–T5 reference tap-offs, industrial loops, and full-duplex evaluation/triage |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§6.3` (explicit nonlinear modeling), `§6.5.3`, `§6.6` (`§6.6.1–6.6.5`), `§6.7.2` | Dive into Volterra/Legendre/spline nonlinearities, personalized pAEC privacy compliance, Haar subband cross-terms, IPNLMS sparse acceleration, Affine Projection (APA), RLS, Partitioned-Block Frequency-Domain Kalman Filtering (PBFDKF), and stereo MC-FDAF / TV-APF decorrelation |

> **Reading and Reproducibility Guide**: This chapter embeds real double-talk clinic recordings (Group G05) and a zero-install interactive browser lab ([Open AEC Lab](../assets/readme/lab/aec-lab.html); English website links append `?lang=en` automatically, or switch language at top-right when opening locally) so you can hear each failure mode while tuning parameters. Hand derivations and unit tests use fixed-seed deterministic sequences to isolate single mechanisms, with all pure-NumPy instructional code under the [Chapter 6 code directory](../codes/chapters/ch06/). File-by-file C/C++ walkthroughs (WebRTC AEC3, SpeexDSP, and neural repos), exact API notes, and reproduction commands live in the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec) and the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

Before starting, distinguish three signal quantities: the **true echo** is the physical component produced at the microphone by the playback reference after traversing the acoustic and electro-acoustic chain; the **estimated echo** is the digital replica synthesized from the reference by an adaptive filter; and the **residual** is the microphone observation minus the estimated echo, which still carries any near-end speech to preserve plus the ambient noise floor. The table below summarizes introductory terms; frequency-domain and learning-based concepts are introduced in their respective sections.

| Term | Meaning in This Chapter |
|---|---|
| Reference | The playback digital signal known to the device; its tap-off location, bulk delay, and sampling clock must all be verified against the actual playback chain |
| Tap | One coefficient of a Finite Impulse Response (FIR) filter; $L$ taps span discrete lags $0$ through $L-1$ |
| A priori residual | The causal actual output obtained by predicting and subtracting the echo using the old weights prior to the current coefficient update |
| A posteriori residual | The fitting discrepancy recomputed on the same observation using the newly updated weights; used solely for algebraic inspection and never as a substitute for the already emitted a priori residual |
| Freeze | Suspending filter-weight updates under a specified interface contract; whether the reference history buffer and prediction covariance continue to advance must be specified separately for each algorithm |
| Double-Talk Detection (DTD) | Deciding whether far-end playback and near-end speech are simultaneously active, in order to protect path estimates from being corrupted by near-end speech |
| Residual Echo Suppression (RES / NLP) | Residual Echo Suppression / Nonlinear Processing; a frequency-domain residual-echo suppression stage cascaded after linear cancellation, not equivalent to identifying physical loudspeaker nonlinearities |

<a name="sec-6-1"></a>

### 6.1 Echo Model and Fundamental Adaptive Filtering

Hands-free calls often start with an everyday paradox: **the speakerphone is running on my desk—why is the person on the other end the one complaining about hearing an echo?**

Trace the round-trip call loop once and the puzzle resolves immediately. The far-end caller speaks, their voice arrives at our speaker, radiates into our room, bounces off our desk and walls into our microphone, and travels back over the network tens to hundreds of milliseconds later into their own ear. Locally, everything sounds synchronous; on the far end, hearing one's own voice return half a word late breaks natural conversation.

Across that loop, nearly every irritating hands-free flaw falls into three audible failure modes:

1. **Echo leakage**: Far-end talkers hear a delayed copy of their own voice, and smart speakers falsely wake on their own playback;
2. **Double-talk chopping (walkie-talkie effect)**: When both sides speak together, the canceller either suppresses the local voice or corrupts its own weights, reducing full-duplex conversation to taking turns;
3. **Aggressive post-gating and noise-floor pumping**: A heavy-handed suppressor slams room ambience to dead silence between words, then snaps background noise back up whenever the local user speaks.

Before diving into equations, spend one minute listening to the **Full-Duplex Real Double-Talk Clinic (Group G05, 16 kHz real speech + real small-room RIR, Mandarin female double-talk at 1.45–3.15 s, shared export gain)** to anchor every symptom by ear:

- [Microphone Raw Mixture: Far-End Echo + Mid Double-Talk (pre/post-DT ERLE 0.00 / 0.00 dB)](../assets/real_audio_clinic/audio/g05_mic_mixed.wav)
- [Double-Talk Frozen NLMS Clean Output (pre/post-DT ERLE 9.23 / 10.66 dB)](../assets/real_audio_clinic/audio/g05_aec_dt_frozen.wav)
- [Unfrozen Double-Talk: Divergence & Echo Resurgence (pre/post-DT ERLE 8.22 / −14.43 dB)](../assets/real_audio_clinic/audio/g05_aec_unfrozen_diverge.wav)
- [Amplifier Clipping: Nonlinear Harmonic Residual (pre/post-DT ERLE 4.58 / 7.89 dB)](../assets/real_audio_clinic/audio/g05_aec_amp_clipping.wav)
- [Hard-Gate RES (No CNG): Abrupt Dead-Air Pumping (pre/post-DT ERLE 21.06 / 25.80 dB)](../assets/real_audio_clinic/audio/g05_aec_res_hard_gate.wav)
- [Smooth RES + Comfort Noise CNG: Natural Ambience (pre/post-DT ERLE 17.19 / 18.93 dB)](../assets/real_audio_clinic/audio/g05_aec_res_cng_smooth.wav)

After comparing all six clips, open the zero-install interactive [Acoustic Echo Cancellation Lab](../assets/readme/lab/aec-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally). Try the three failure presets—*DTD Off: Weight Divergence*, *Amp Clipping: ERLE Ceiling*, and *Delay Offset: Non-Causal Cut*—or drag double-talk freezing, clipping threshold, and bulk delay manually to watch residuals and ERLE respond in real time.

Unlike unknown ambient noise, AEC holds one decisive advantage: the device already owns the digital reference signal $x[n]$ about to be played. Why can it not simply compute $d[n]-x[n]$? Three physical realities block direct subtraction: **bulk delay** (playback/capture buffers plus acoustic flight time shift the echo by tens of milliseconds), **transducer and room coloration** (amplifier, micro-speaker, and microphone alter amplitude and phase across frequency), and **multipath reverberation tails** (hundreds of delayed wall reflections smear every syllable).

Worse still, this acoustic path keeps moving: nudging the phone volume, setting a water glass in front of the speaker, or someone walking past the desk shifts reflection amplitudes and arrival times immediately. What the canceller must learn online is the time-varying transformation turning known $x[n]$ into the microphone's true echo.

This section establishes the linear discrete-time convolution model and baseline adaptive update. Subsequent sections develop partitioned-block frequency-domain adaptation (§6.2), loudspeaker nonlinearities and protection (§6.3), delay alignment and double-talk control (§6.4), residual suppression and learning-based hybrids (§6.5), advanced linear adaptive routes (§6.6), arrays and multiple references (§6.7), reference tap-offs and industrial closed loops (§6.8), and full-duplex evaluation and fault diagnosis (§6.9).

<a name="sec-6-1-1"></a>

#### 6.1.1 Where Echo Comes From: System Model and Four Scenarios

First approximate the playback and acoustic propagation chain downstream of the reference tap-off point as a causal, finite-length, linear time-invariant (LTI) system. Denoting the discrete-time sample index by $n$ and writing signal delays with a minus sign, the discrete sequence $d[n]$ captured at the microphone at sample $n$ can be written as the sum of three terms:

$$\begin{aligned}
d[n]&=s[n]+y[n]+v[n],\\
y[n]&=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell].
\end{aligned}\tag{6-1}$$

In Eq. (6-1), $y[n]=(x*h)[n]$ is the true echo component, where $*$ denotes discrete linear convolution; $s[n]$ is the near-end talker's speech to be preserved without distortion; $x[n]$ is the far-end playback reference sequence stored on the device; $h[\ell]$ is the linear echo-path impulse response of length $L$, with $\ell=0,\ldots,L-1$ indexing discrete tap lags; and $v[n]$ represents ambient background noise and the circuit noise floor.

Picture Eq. (6-1) causally: the echo arriving right now at sample $n$ sums the fresh direct sound plus delayed reflections of samples played $1,2,\ldots,L-1$ steps earlier—sound cannot travel backward in time, so only past samples $x[n-\ell]$ enter. For a quick two-tap example, take $h=[0.6,0.3]$ and playback $x=[1,2]$ (zero before $n=0$); at $n=1$, the echo equals $y[1]=0.6\times 2+0.3\times 1=1.5$.

Here $h[\ell]$ represents the **linear equivalent path** from the digital reference tap-off node to the microphone output. It encompasses the digital-to-analog converter, small-signal linear responses of the amplifier and loudspeaker, room acoustic propagation (see §2.4), and microphone frequency response, so it is not simply a pure air-acoustic room impulse response.

The temporal span covered by the filter follows the device's measured echo decay: at $16\ \mathrm{kHz}$, $1\ \mathrm{ms}$ equals $16$ taps and $64\ \mathrm{ms}$ equals $1024$ taps. Late reverberation tails extending beyond $L$ taps stay in the residual and are handled by a downstream residual-echo suppressor.

In physical hardware, large-excursion clipping in micro-speakers, dynamic range compression in amplifiers, Smart PA protection limiting, and nonlinear enclosure resonances fall outside a single linear convolution. Meanwhile, people walking by, device repositioning, and room-temperature fluctuations cause the path to change over time (written explicitly as $h_n[\ell]$). Engineering systems therefore treat $h[\ell]$ as a short-time locally valid linear approximation, rely on online adaptation to track slow drift, and coordinate with the modules in §6.3 and §6.5 for nonlinearities and fast-varying residuals.

Before quoting any AEC performance metric, specify which call-activity regime the system occupies—decibel attenuation numbers reported in isolation from the acoustic scenario carry no physical meaning:

1. **Single-Talk Far-End (STFE)**: Only the loudspeaker plays out the far-end signal and $s[n]=0$; microphone energy is dominated by echo, making this regime suitable for driving filter convergence and measuring echo attenuation;
2. **Single-Talk Near-End (STNE)**: Only the local user speaks while the far-end reference is silent; an ideal AEC passes the near-end speech intact;
3. **Double-Talk (DT)**: Far-end playback and local speech occur simultaneously. Because the residual $e[n]$ contains strong near-end speech $s[n]$, continuing large updates pulls the coefficients off course toward $s[n]$, while a downstream suppressor also risks clipping near-end word onsets; control strategies are treated in §6.4;
4. **Mutual Silence (Idle)**: Neither far-end nor near-end activity is present. The filter should not undergo random-walk drift under weak noise-floor excitation, nor should the post-suppressor and comfort-noise stage produce abrupt silence switching (see §6.5 and §6.9).

Hands-free full-duplex communication requires suppressing residual echo during STFE while limiting near-end speech distortion during DT. Before quantifying echo strength and cancellation depth, define two standard power-ratio metrics (full window definitions and double-talk caveats appear in §6.9.1, Eq. (6-35)):

- **Echo Return Loss (ERL)**: Measures physical acoustic isolation between loudspeaker and microphone, defined over an active window by $\mathrm{ERL}=10\log_{10}(P_x/P_y)$ (in $\mathrm{dB}$). Larger positive values indicate weaker coupling; when a compact speaker sits close to a high-gain mic so $P_y>P_x$, ERL turns negative (e.g., $-3\ \mathrm{dB}$). Under zero-mean white-noise reference excitation, expanding $\mathbb{E}[y^2[n]]=\sum_{\ell,k}h[\ell]h[k]\mathbb{E}[x[n-\ell]x[n-k]]$ drops all uncorrelated cross-terms ($\ell\neq k$), leaving $P_y=\|\vec h\|_2^2 P_x$ and $\mathrm{ERL}=-10\log_{10}\|\vec h\|_2^2$;
- **Echo Return Loss Enhancement (ERLE)**: Measures the additional echo attenuation contributed by the AEC algorithm itself, defined by the ratio of pre-AEC true echo power $P_y$ to output residual echo power $P_{e_{\mathrm{echo}}}$: $\mathrm{ERLE}=10\log_{10}(P_y/P_{e_{\mathrm{echo}}})$ (in $\mathrm{dB}$). During far-end single-talk when ambient noise lies well below the echo, the ratio of total microphone input power to total output power is commonly used as an engineering approximation.

Around this model, [Breining et al. (*IEEE Signal Processing Magazine*, 1999)](https://doi.org/10.1109/79.774933) summarized the engineering challenges of acoustic echo cancellation into four points:

1. **Long impulse responses**: Conference-room reverberation tails can span hundreds of milliseconds, requiring thousands of time-domain FIR taps—not only does the multiply-accumulate (MAC) load grow with $L$, but convergence under colored speech excitation also slows down markedly (§6.2 introduces partitioned frequency-domain architectures to break this compute bottleneck);
2. **Transducer nonlinearities**: Small-enclosure loudspeakers and amplifiers generate harmonic and intermodulation distortion at high playback volumes, falling outside the span of a linear FIR filter (see §6.3);
3. **Double-talk interference**: Near-end speech $s[n]$ enters the error signal directly, both inflating instantaneous gradient fluctuations during online updates and shifting the population optimum whenever any correlation exists with the reference (see §6.4 and the rigorous distinction in Exercise [E06-11](#e06-11));
4. **Time-varying acoustic paths**: Walking talkers, opening doors, and room-temperature shifts continually alter the equivalent path $h_n[\ell]$, demanding agile tracking while safeguarding double-talk stability.

**How room-temperature drift quietly shifts echo taps.** The speed of sound in dry air varies with Celsius temperature $T$ approximately as $c\approx 331+0.61\,T\ (\mathrm{m/s})$. Each $1\ ^\circ\mathrm{C}$ rise increases sound speed by roughly $0.18\%$; a $10\ ^\circ\mathrm{C}$ rise—such as air conditioning switching on or chassis heating—alters sound speed by roughly $1.8\%$. Over a fixed $1\ \mathrm{m}$ path, flight time shortens from $2.914\ \mathrm{ms}$ at $20\ ^\circ\mathrm{C}$ to $2.863\ \mathrm{ms}$ at $30\ ^\circ\mathrm{C}$, arriving $50.9\ \mu\mathrm{s}$ earlier ($0.81$ samples at $16\ \mathrm{kHz}$).

Worse still, the direct sound and higher-order wall reflections travel distinct geometric distances: longer paths suffer larger absolute delay shifts, so the entire impulse response stretches or compresses along time rather than shifting rigidly. Measurements in both [Elko, Diethorn & Gänsler (IWAENC 2003)](https://www.iwaenc.org/proceedings/2003/data/0025.pdf) and [*Frontiers in Signal Processing* (2024)](https://www.frontiersin.org/journals/signal-processing/articles/10.3389/frsip.2024.1426082/full) confirm that such thermal drift renders a static factory filter ineffective, proving why online adaptation is indispensable.

Before entering the derivations, two pairs of easily conflated physical concepts should be clarified:

The first pair is the **fundamental divide between digital waveform subtraction (AEC) and physical acoustic wave superposition in air (ANC / in-cabin ICC / hear-through)**. AEC subtracts the estimated replica $\hat y[n]$ from microphone samples $d[n]$ inside a digital processor so local loudspeaker playback does not return to the far-end caller, while room listeners still hear the loudspeaker normally; whenever replica phase error exceeds $60^\circ$, complex subtraction can even push residual energy above the original echo (see Exercise [E06-04](#e06-04)).

Three systems combine waves in air before they reach the ear. Transmit-side AEC cannot undo what the listener has already heard. Active noise control (ANC) must radiate anti-phase sound within the sub-millisecond acoustic travel-time budget in §6.8.1 and [E06-30, Part 2](#e06-30).

In automotive in-car communication (ICC), **ITU-T P.1150** sets a first-arrival difference cap of $\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$ ([Chapter 11 §11.4](11_selection-guide.md#sec-11-4), [E11-22](11_selection-guide.md#e11-22)). In an earbud operating in hear-through mode, passive and reproduced sound combine at the ear to create a comb response ([Chapter 14 §14.10](14_spatial-wearable-arrays.md#sec-14-10)).

The second pair is the **division of labor between waveform subtraction and spectral-magnitude multiplication**. Because linear AEC holds the reference waveform $x[n]$, it estimates both the amplitude and phase of the echo and performs direct waveform subtraction, stripping away echo while preserving near-end speech even when both overlap in the same frequency bin.

When an exact waveform reference is unavailable (for example, when suppressing unmodeled nonlinear residuals or unknown background noise), classical post-filtering (such as the Wiener post-filter in §5.7 and frequency-domain RES in §6.5.1) falls back on power-spectrum estimation and multiplies the mixed time–frequency coefficient by a real scalar gain in $[0,1]$—which attenuates echo and near-end speech within the same time–frequency tile in equal proportion. Multichannel complex filtering, complex masking, and deep filtering (§6.5.2) introduce additional cross-channel or cross-frame complex degrees of freedom and should be distinguished precisely by their respective mathematical operators.

![Figure 18: Acoustic echo formation, linear cancellation structure, and double-talk freezing](../figures_en/fig18_aec.png)

Inspecting the four panels of Figure 18 links the physical formation mechanism of Eq. (6-1), the single-channel linear AEC signal flow, and double-talk freeze protection:

- **Figure 18(a)**: Lays out the basic linear AEC architecture in single-sample causal order—one branch of the time-aligned reference $x[n]$ traverses the loudspeaker and room physical path to form the echo component of microphone observation $d[n]$, while the parallel branch drives the pre-update weights $\hat{\vec w}[n]$ to synthesize the echo replica $\hat y[n]$; the summer forms the a priori residual $e[n]=d[n]-\hat y[n]$ as output, and the Double-Talk Detection (DTD) or adaptation-control switch decides whether $e[n]$ is permitted to drive weight updates;
- **Figure 18(b)**: Plots lag time (in $\mathrm{ms}$, covering $256$ taps / $16\ \mathrm{ms}$ at $16\ \mathrm{kHz}$) on the horizontal axis against normalized path tap amplitude ($\|h\|_2=0.70$, corresponding to $\mathrm{ERL}\approx +3.1\ \mathrm{dB}$) on the vertical axis, displaying in sequence the direct-coupling main peak, three early-reflection peaks, and an exponentially decaying reverberation tail;
- **Figure 18(c)**: Unfolds in separate swimlanes over a short $50\ \mathrm{ms}$ window the far-end reference $x[n]$, the true echo $y[n]$ stretched out by convolution with the path, the synthetic near-end test signal $s[n]$ to be protected, and the microphone pickup $d[n]=y+s$, visually illustrating the physical objective of AEC: stripping away $y[n]$ using known $x[n]$ while preserving $s[n]$ intact;
- **Figure 18(d)**: Plots time (in $\mathrm{s}$) on the horizontal axis against blockwise $\mathrm{ERLE}$ (in $\mathrm{dB}$) over far-end single-talk intervals on the vertical axis, contrasting "frozen updates during double-talk" against "continued updates during double-talk."

    During the shaded interval the simulator adds a near-end signal $s[n]$. The residual $e[n]$ should preserve $s[n]$, so the plot leaves $\mathrm{ERLE}$ blank during double-talk. Once double-talk ends, the filter with frozen weights resumes deep cancellation. The other filter leaks echo while its weights recover from adapting to $s[n]$. [E06-18](#e06-18) distinguishes a mean of blockwise decibel values from a whole-window energy ratio.

<a name="sec-6-1-2"></a>

#### 6.1.2 Linear Adaptive Filtering: NLMS Review

To track the unknown $h[\ell]$ online, we maintain a real adaptive weight column vector $\hat{\vec w}[n]\in\mathbb{R}^L$ of length $L$ with entries $\hat w_0[n],\ldots,\hat w_{L-1}[n]$. Stack the current sample and past $L-1$ reference samples in **most-recent-sample-first** order as $\vec x[n]=[x[n],x[n-1],\ldots,x[n-L+1]]^\top$, so tap $0$ multiplies the newest sample $x[n]$ and aligns with Eq. (6-1). At each incoming sample $n$, compute the echo prediction and a priori residual using the **pre-update** old weights:

$$\begin{aligned}
\hat y[n]&=\hat{\vec w}^{\top}[n]\vec x[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-2}$$

Under far-end single-talk ($s[n]=0$), weak background noise, and persistently exciting reference spectra, $e[n]$ directly reflects the path mismatch $(\vec h-\hat{\vec w}[n])^\top\vec x[n]$, so driving down residual power pushes $\hat{\vec w}[n]$ toward the true path $\vec h$. Conversely, observing a small $e[n]$ at a single isolated sample or under a single-tone reference does not prove that all $L$ taps have converged to their true values.

Regarding notation, later derivations of partition weights $\vec w_p$, affine projection, and RLS weights $\vec w_n$ follow literature convention and drop the hat as $\vec w$. In Eqs. (6-2)–(6-3) and system block diagrams, hats ($\hat{\vec w}[n]$, $\hat y[n]$) distinguish online estimates from the true echo path $\vec h$ and true echo $y[n]$ of Eq. (6-1).

#### Wiener–Hopf Normal Equations: The Statistical Target of Online Tracking

Before deriving online iterative rules, ask where the population mean-square-error optimal weight vector $\vec w^\star$ sits if all second-order signal statistics were known. This uses only multivariate calculus extremum conditions (setting the gradient to zero) and the vector quadratic-form derivative identities $\nabla_{\vec w}(\vec w^\top\mathbf R\vec w)=2\mathbf R\vec w$ and $\nabla_{\vec w}(\vec w^\top\vec r)=\vec r$ (see [Chapter 0 §0.4](00_math-foundations.md#sec-0-4)).

Geometrically, for any fixed weight vector $\vec w\in\mathbb{R}^L$, the population mean-square error $J_{\mathrm{MSE}}(\vec w)=\mathbb{E}[e^2[n]]$ forms an upward-opening high-dimensional parabolic bowl. Setting the bowl's slope to zero locates its unique bottom $\vec w^\star$, the target that online algorithms gradually descend toward.

Expand the square of $e[n]=d[n]-\vec w^\top\vec x[n]$, pull the deterministic vector $\vec w$ outside the expectation, take the gradient with respect to $\vec w$, and set it to zero:

$$\begin{aligned}
J_{\mathrm{MSE}}(\vec w)
&=\mathbb{E}\bigl[(d[n]-\vec w^\top\vec x[n])^2\bigr]\\
&=\mathbb{E}[d^2[n]]-2\vec w^\top\vec r_{xd}
  +\vec w^\top\mathbf R_{xx}\vec w,\\
\nabla_{\vec w}J_{\mathrm{MSE}}(\vec w)
&=-2\vec r_{xd}+2\mathbf R_{xx}\vec w=\vec 0\\
&\Longrightarrow\quad
  \mathbf R_{xx}\vec w^\star=\vec r_{xd}.
\end{aligned}$$

Read each term, dimension, and unit: $\mathbf R_{xx}\triangleq\mathbb{E}[\vec x[n]\vec x^\top[n]]\in\mathbb{R}^{L\times L}$ is the symmetric positive semidefinite reference autocorrelation matrix (squared signal amplitude); $\vec r_{xd}\triangleq\mathbb{E}[\vec x[n]d[n]]\in\mathbb{R}^L$ is the cross-correlation column vector between reference and microphone observation (squared signal amplitude); and $\vec w^\star\in\mathbb{R}^L$ is the dimensionless Wiener-optimal weight vector.

When $\mathbf R_{xx}$ is positive definite and invertible, $\vec w^\star=\mathbf R_{xx}^{-1}\vec r_{xd}$ is unique. During STFE with $d[n]=\vec x^\top[n]\vec h+v[n]$ and noise orthogonal to the reference ($\mathbb{E}[\vec x[n]v[n]]=\vec 0$), we obtain $\vec r_{xd}=\mathbf R_{xx}\vec h$, so the optimal solution equals the true path $\vec w^\star=\vec h$ exactly.

Completing the square then expresses the cost as $J_{\mathrm{MSE}}(\vec w)=J_{\min}+(\vec w-\vec w^\star)^\top\mathbf R_{xx}(\vec w-\vec w^\star)$, whose level sets are ellipsoids centered at $\vec w^\star$.

A two-tap hand check confirms the solution: set $L=2$, $\mathbf R_{xx}=\begin{bmatrix}1&0.5\\0.5&1\end{bmatrix}$, and true path $\vec h=[1,0.4]^\top$, giving $\vec r_{xd}=\mathbf R_{xx}\vec h=[1.2,0.9]^\top$. With $\det\mathbf R_{xx}=3/4$, the inverse is $\mathbf R_{xx}^{-1}=\frac{4}{3}\begin{bmatrix}1&-0.5\\-0.5&1\end{bmatrix}$, yielding $\vec w^\star=\frac{4}{3}[0.75,0.3]^\top=[1,0.4]^\top=\vec h$.

The failure boundary is practical: live calls never provide exact population expectations $\mathbf R_{xx}$ and $\vec r_{xd}$, direct inversion costs $O(L^3)$ per sample, and narrowband references make $\mathbf R_{xx}$ singular with infinitely many solutions. Practical systems therefore turn to sample-by-sample stochastic gradient descent.

#### LMS Gradient Descent and the Condition-Number Valley

Least Mean Squares (LMS) replaces the unknown population gradient with the current sample's instantaneous squared-error gradient and steps downhill. Analyzing its convergence relies on two linear-algebra facts: every real symmetric positive definite matrix orthogonally diagonalizes as $\mathbf R_{xx}=\mathbf Q\boldsymbol\Lambda\mathbf Q^\top$ ($\mathbf Q^\top\mathbf Q=\mathbf I_L$, eigenvalues $\lambda_i>0$), and a first-order scalar recursion $\eta[n+1]=r\eta[n]$ converges to zero if and only if $|r|<1$.

Geometrically, rotating the error vector onto the principal axes of $\mathbf R_{xx}$ decouples the $L$-dimensional recursion into $L$ independent one-dimensional decay slides whose speeds are set directly by the eigenvalues.

Take the instantaneous cost $J[n]=e^2[n]=(d[n]-\hat{\vec w}^\top[n]\vec x[n])^2$, differentiate with respect to $\hat{\vec w}[n]$ to obtain $\nabla_{\hat{\vec w}}J[n]=-2e[n]\vec x[n]$, and absorb the factor $2$ into a positive step size $\mu'$ to write the LMS update $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu'e[n]\vec x[n]$.

Define the weight error $\tilde{\vec w}[n]=\vec h-\hat{\vec w}[n]$. Under far-end single-talk $d[n]=\vec x^\top[n]\vec h+v[n]$, the a priori residual becomes $e[n]=\vec x^\top[n]\tilde{\vec w}[n]+v[n]$.

Subtract both sides of the LMS update from $\vec h$, apply $\vec x[n](\vec x^\top[n]\tilde{\vec w}[n])=(\vec x[n]\vec x^\top[n])\tilde{\vec w}[n]$, and take expectations under the classical independence assumption with zero-mean uncorrelated noise. This assumption treats current $\vec x[n]$ as statistically independent of prior weight error $\tilde{\vec w}[n]$ so the expectation factors cleanly into $\mathbf R_{xx}\mathbb{E}[\tilde{\vec w}[n]]$ (accurate for small step sizes). Left-multiplying by $\mathbf Q^\top$ then defines the rotated error $\vec\eta[n]\triangleq\mathbf Q^\top\mathbb{E}[\tilde{\vec w}[n]]$ (distinct from noise $v[n]$):

$$\begin{aligned}
\tilde{\vec w}[n+1]
&=\bigl(\mathbf I_L-\mu'\vec x[n]\vec x^\top[n]\bigr)\tilde{\vec w}[n]
  -\mu'v[n]\vec x[n],\\
\mathbb{E}[\tilde{\vec w}[n+1]]
&=(\mathbf I_L-\mu'\mathbf R_{xx})\,\mathbb{E}[\tilde{\vec w}[n]],\\
\vec\eta[n+1]
&=\mathbf Q^\top(\mathbf I_L-\mu'\mathbf Q\boldsymbol\Lambda\mathbf Q^\top)
  \mathbb{E}[\tilde{\vec w}[n]]
 =(\mathbf I_L-\mu'\boldsymbol\Lambda)\vec\eta[n],\\
\eta_i[n+1]&=(1-\mu'\lambda_i)\,\eta_i[n],\qquad i=1,\ldots,L.
\end{aligned}$$

Read each term: $\mu'$ has dimension of inverse squared signal amplitude; $\lambda_i>0$ is input energy along principal axis $i$ (squared amplitude); and the dimensionless factor $1-\mu'\lambda_i$ sets the decay rate of mode $i$. Mean convergence holds for all modes if and only if $|1-\mu'\lambda_i|<1$, establishing the **mean stability interval $0<\mu'<2/\lambda_{\max}(\mathbf R_{xx})$**. Because $\lambda_{\max}(\mathbf R_{xx})$ is rarely known online whereas $\lambda_{\max}(\mathbf R_{xx})\le\sum_{i=1}^L\lambda_i=\operatorname{tr}(\mathbf R_{xx})=L\sigma_x^2$, engineers often use the safer computable sufficient bound $0<\mu'<2/\operatorname{tr}(\mathbf R_{xx})$.

Let $r_i=|1-\mu'\lambda_i|$. For $0<r_i<1$, the error envelope falls by a factor of $\mathrm e$ in $\tau_i=-1/\ln r_i$ iterations. When $\mu'\lambda_i\ll1$ for every mode, $\tau_i\approx1/(\mu'\lambda_i)$ and the ratio of the longest to the shortest time constant approaches the condition number.

Consider a concrete strongly colored $2\times 2$ autocorrelation matrix $\mathbf R_{xx}=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix}$. Its eigenvalues are $\lambda_{\max}=1.9$ (sum mode $[1,1]^\top/\sqrt{2}$) and $\lambda_{\min}=0.1$ (difference mode $[1,-1]^\top/\sqrt{2}$), giving condition number $\kappa_2=1.9/0.1=19$ and stability ceiling $2/1.9\approx 1.053$.

With a steady step size $\mu'=0.5$, the fast mode contracts by $1-0.5\times 1.9=0.05$ ($95\%$ reduction in one step), while the slow mode contracts by $1-0.5\times 0.1=0.95$ (needing $\ln(0.01)/\ln(0.95)\approx 90$ steps to reach $1\%$). Raising $\mu'=1.0$ to speed up the slow mode turns the fast-mode ratio to $1-1.9=-0.9$, causing sign-flipping oscillations across the steep walls of the narrow 2-D MSE elliptical valley (plotted in optional §6.7.2, Fig. 124(a)). At $\mu'=0.5$, the envelope time constants differ by a factor of $\ln(0.05)/\ln(0.95)\approx 58.4$.

Raw LMS is also highly sensitive to playback volume: increasing volume by $10\times$ multiplies $\lambda_{\max}(\mathbf R_{xx})$ by $100\times$ and triggers divergence, whereas turning volume down stalls adaptation.

#### NLMS Hyperplane Projection and Single-Step Contraction

Scaling the step size by the current sliding-window energy, $\mu'=\mu/(\|\vec x[n]\|^2+\varepsilon)$, cancels this quadratic input-scale dependence and produces the standard industrial time-domain baseline—**Normalized Least Mean Squares (NLMS)**:

$$\begin{aligned}
\Delta\vec w[n]
&=\mu\frac{e[n]\vec x[n]}
          {\|\vec x[n]\|^2+\varepsilon},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n].
\end{aligned}\tag{6-3}$$

In Eq. (6-3), $\|\vec x[n]\|^2=\vec x^\top[n]\vec x[n]=\sum_{\ell=0}^{L-1}x^2[n-\ell]$ is the instantaneous energy of the reference sliding window, $\mu$ is the dimensionless step size, and $\varepsilon>0$ is a positive regularization floor preventing division by zero during reference silence (same dimension as $\|\vec x[n]\|^2$, squared amplitude). When a hand example sets $\varepsilon=0$ for simplicity, updates must be skipped whenever $\|\vec x[n]\|^2=0$.

Beyond canceling volume-scaling sensitivity, NLMS also has a clean geometric interpretation: the current observation $d[n]=\vec w^\top\vec x[n]$ defines a hyperplane with normal vector $\vec x[n]$ in $L$-dimensional weight space. In analytic geometry, the foot of the perpendicular from a point to a hyperplane gives the shortest displacement onto it, which can be derived by Lagrange multipliers ([Chapter 0 §0.4](00_math-foundations.md#sec-0-4)).

At $\mu=1,\varepsilon=0$, NLMS drops $\hat{\vec w}[n]$ perpendicularly onto that hyperplane to cancel the current sample's error with minimum Euclidean weight change, while $\mu\in(0,2)$ scales the fraction of that perpendicular step taken.

Assuming $\|\vec x[n]\|_2^2>0$, seek the minimum-norm increment $\Delta\vec w=\hat{\vec w}[n+1]-\hat{\vec w}[n]$ achieving zero a posteriori error $\hat{\vec w}^\top[n+1]\vec x[n]=d[n]$ (equivalently $\vec x^\top[n]\Delta\vec w=e[n]$). Form the Lagrangian $\mathcal L(\Delta\vec w,\alpha)$ and find its stationary point step by step:

$$\begin{aligned}
\mathcal L(\Delta\vec w,\alpha)
&=\frac{1}{2}\|\Delta\vec w\|_2^2
  -\alpha\bigl(\vec x^\top[n]\Delta\vec w-e[n]\bigr),\\
\nabla_{\Delta\vec w}\mathcal L
&=\Delta\vec w-\alpha\vec x[n]=\vec 0
  \Longrightarrow\Delta\vec w=\alpha\vec x[n],\\
\vec x^\top[n](\alpha\vec x[n])
&=\alpha\|\vec x[n]\|_2^2=e[n]
  \Longrightarrow\alpha=\frac{e[n]}{\|\vec x[n]\|_2^2},\\
\Delta\vec w_{\mathrm{proj}}
&=\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2}.
\end{aligned}$$

Read each term: the scalar multiplier $\alpha$ equals the a priori residual divided by window energy, and the minimum-disturbance increment $\Delta\vec w_{\mathrm{proj}}$ points strictly along the hyperplane normal $\vec x[n]$ with length $|e[n]|/\|\vec x[n]\|_2$, matching the perpendicular distance from $\hat{\vec w}[n]$ to the hyperplane. Later multi-constraint affine projection simply generalizes this single-hyperplane drop to multiple recent observations.

Restoring regularization $\varepsilon$ and step size $\mu$, substitute the updated weights $\hat{\vec w}[n+1]$ of Eq. (6-3) back into the **same-instant** observation to evaluate the a posteriori residual $e'[n]$:

$$\begin{aligned}
e'[n]&=d[n]-\bigl(\hat{\vec w}[n]+\Delta\vec w[n]\bigr)^\top\vec x[n]\\
&=e[n]-\mu\,e[n]
  \frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon}\\
&=e[n]\left(1-\mu
  \frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon}\right).
\end{aligned}$$

When $\|\vec x[n]\|_2^2\gg\varepsilon$, we have $e'[n]\approx(1-\mu)e[n]$: thus $0<\mu<2$ guarantees strict single-step contraction ($|1-\mu|<1$); $\mu=1$ lands on the perpendicular foot and zeroes the a posteriori error in one step; $\mu=1.8$ crosses the hyperplane, flips sign, and retains $80\%$ magnitude; and $\mu=2$ marks the non-decaying boundary.

Worked Example 6-1 below verifies this halving law with concrete three-tap numbers. Its limitation is equally clear: NLMS corrects only along the one-dimensional normal $\vec x[n]$ at each sample, so strongly colored speech still causes zigzagging between nearly parallel hyperplanes; moreover, setting $\mu=1$ under noise or double-talk writes interference directly into the taps, so real speech systems typically tune $\mu$ within $0.1$–$0.6$ alongside double-talk control.

#### Worked Example 6-1: One-Step Hand Calculation of NLMS

**Inputs and conventions**: Consider an $L=3$ tap filter with current reference regression vector $\vec x[n]=[1,\ 0.5,\ -0.5]^\top$, all-zero initial weights $\hat{\vec w}[n]=[0,\ 0,\ 0]^\top$, current microphone sample $d[n]=0.8$, step size $\mu=0.5$, and negligible regularization on this nonzero-energy window ($\varepsilon=0$). Step through Eqs. (6-2)–(6-3):

1. **A priori prediction and a priori residual**: With zero initial weights, the echo replica $\hat y[n]=\hat{\vec w}^\top[n]\vec x[n]$ expands to $0\times 1+0\times 0.5+0\times(-0.5)=0$, so the causal output a priori residual is $e[n]=d[n]-\hat y[n]=0.8$.
2. **Window-energy denominator**: $\|\vec x[n]\|^2=1^2+0.5^2+(-0.5)^2=1+0.25+0.25=1.5$.
3. **Weight increment and coefficient update**: Substituting into Eq. (6-3), the update direction is strictly parallel to the current input vector $\vec x[n]$:

    $$\begin{aligned}
    \Delta\vec w[n]
    &=\frac{0.5\times 0.8}{1.5}\begin{bmatrix}1\\0.5\\-0.5\end{bmatrix}
    =\frac{4}{15}\begin{bmatrix}1\\0.5\\-0.5\end{bmatrix}
    \approx\begin{bmatrix}0.267\\0.133\\-0.133\end{bmatrix},\\
    \hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n]
    =\begin{bmatrix}4/15\\2/15\\-2/15\end{bmatrix}
    \approx\begin{bmatrix}0.267\\0.133\\-0.133\end{bmatrix}.
    \end{aligned}$$

4. **Inspect the a posteriori residual on the same observation**: Using the exact fractions to evaluate the a posteriori prediction gives

    $$\begin{aligned}
    \hat y'[n]&=\hat{\vec w}^\top[n+1]\vec x[n]\\
    &=\frac{4}{15}\times 1+\frac{2}{15}\times 0.5
      +\left(-\frac{2}{15}\right)\times(-0.5)\\
    &=\frac{4+1+1}{15}=\frac{6}{15}=0.4,
    \end{aligned}$$

    so the a posteriori residual is $e'[n]=0.8-0.4=0.4=(1-0.5)\,e[n]$, halved exactly.

**Re-verifying the halving law on a second input**: Replace the input with $\vec x[n]=[0.8,-0.4,0.4]^\top$, $d[n]=0.6$, $\hat{\vec w}[n]=\vec 0$, and $\mu=0.5$. Now the window energy is $\|\vec x[n]\|^2=0.64+0.16+0.16=0.96$, and the weight increment is $(0.5\times 0.6/0.96)\,\vec x[n]=0.3125\,\vec x[n]$, yielding $[0.25,-0.125,0.125]^\top$. Substituting back into the same input gives

$$\begin{aligned}
\hat y'[n]&=0.25\times 0.8+(-0.125)\times(-0.4)+0.125\times 0.4\\
&=0.2+0.05+0.05=0.3,
\end{aligned}$$

and the a posteriori residual $e'[n]=0.6-0.3=0.3$ again equals $(1-\mu)\,e[n]$ exactly. This confirms that the single-step a posteriori scaling factor $1-\mu$ is dictated by the orthogonal-projection geometry rather than specific numerical values. Yet one must also note that a single update eliminates only the error component along the one-dimensional direction $\vec x[n]$, leaving the remaining $L-1$ orthogonal subspace directions untouched—subsequent input vectors spanning diverse directions are required to supply gradients that identify the complete path.

![Figure 25: NLMS adaptation process](../figures_en/fig25_aec_nlms.png)

Reading Figure 18(d) together with Figure 25 clarifies how NLMS approximates the coefficients, how mismatch relates to energy attenuation under weighting, and how step size governs convergence. Inspecting Figure 25 (a noiseless, interference-free pure linear path-matching experiment):

- **Figure 25(a)**: Plots tap index $\ell$ on the horizontal axis against dimensionless filter coefficients on the vertical axis, capturing early progressive snapshots ($0$, $300$, $1200$, and $6000$ steps) that visually trace how $\hat{\vec w}[n]$ rises from all zeros to lock onto the main peak, fill in reflection taps, and converge onto the gray true response $h[\ell]$;
- **Figure 25(b)**: Uses dual vertical axes to co-plot the **normalized coefficient mismatch in dB**, $10\log_{10}(\lVert\hat{\vec w}[n]-\vec h\rVert_2^2 / \lVert\vec h\rVert_2^2)$ (left axis, red solid curve), alongside $\mathrm{ERLE}$ (right axis, blue dashed curve, in $\mathrm{dB}$). Although the two curves trend in opposite directions, they are not strict mirror images: with tap-error vector $\tilde{\vec w}[n]=\vec h-\hat{\vec w}[n]$, colored-input residual echo power equals $\tilde{\vec w}^\top[n]\mathbf R_{xx}\tilde{\vec w}[n]$, weighted by input autocorrelation $\mathbf R_{xx}$.

    A minimal two-tap example makes this transparent: suppose a zero-mean regression vector has covariance $\mathbf R_{xx}=\operatorname{diag}(100,1)$, and compare two path-error vectors $[0.1,0]^\top$ and $[0,0.1]^\top$. Both have Euclidean norm $0.1$ (identical relative mismatch in dB), yet the former aligns with the high-energy direction to yield residual echo power $100\times 0.1^2=1$, whereas the latter aligns with the weak direction to yield only $1\times 0.1^2=0.01$—a full $20\ \mathrm{dB}$ gap;

- **Figure 25(c)**: Compares convergence trajectories across step sizes $\mu$ over a finite observation window: without observation noise, values of $\mu$ closer to $1$ descend more steeply; in real noisy systems, however, an overly large $\mu$ continuously folds the noise floor into the weights, inflating **steady-state misadjustment**—the dimensionless ratio of extra residual echo power caused by random weight jitter around $\vec w^\star$ to the theoretical minimum noise floor.

#### Step Size, Regularization, and Persistent Excitation

In practical tuning, $\mu$, $\varepsilon$, and the spectral span of the reference signal jointly determine whether NLMS converges reliably to the true physical path.

The step size $\mu$ governs the trade-off between **convergence speed** and **noise robustness**: increasing $\mu$ accelerates cold-start adaptation and reconvergence after abrupt path changes, whereas under noisy observations or unfrozen double-talk misses, a large step size writes substantially more interference into the taps.

The regularization term $\varepsilon$ must match the physical dimension of the window energy $\|\vec x[n]\|^2$ in the denominator (squared signal amplitude), whether chosen as an absolute floor or scaled proportionally with smoothed reference power $P_x$ via $\varepsilon=\eta P_x$ (where only $\eta$ is dimensionless).

Note that switching signal representation from floating-point $[-1,1)$ to signed 16-bit integers $[-32768,32767]$ scales energy by $32768^2\approx 1.07\times 10^9$, so an unscaled absolute constant $\varepsilon$ should not be copied verbatim across representations. Calibration should sweep across digital silence, low-level noise-floor playback, and nominal playback levels to verify both zero-division stability during silence and an unthrottled effective step size during quiet playback.

**Why does a narrowband reference leave a multi-tap filter unable to learn the full path?** Start with the waveform intuition: a slowly varying narrowband wave barely changes from one sample to the next, so adjacent values $x[n],x[n-1],x[n-2]$ are nearly identical. Feeding nearly collinear regression columns lets the filter learn the sum of taps, but not how much weight belongs to each lag individually.

Algebraically, Step 3 of Worked Example 6-1 shows that NLMS adjusts weights only along $\vec x[n]$ at each sample; uniquely determining all $L$ taps in the long-term average sense requires the normal equation $\mathbf R_{xx}\vec w=\vec r_{xd}$ (with $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$) to be full-rank and well-conditioned—the condition known as **persistent excitation**.

If the far end plays only a steady real sinusoid $x[n]=A\cos(\Omega_0 n+\varphi)$ at $\Omega_0\notin\{0,\pi\}$, all lagged sequences at arbitrary instants are spanned linearly by $\cos(\Omega_0 n)$ and $\sin(\Omega_0 n)$ alone, so $\operatorname{rank}(\mathbf R_{xx})=2$. As soon as $L\ge 3$, the autocorrelation matrix is strictly singular, infinitely many distinct tap vectors cancel this single tone to zero, and echo leaks through as soon as far-end audio switches to wideband speech (see Worked Example 6-5).

Even if the reference is not a discrete pure tone, but rather a bandlimited stationary random process with flat power spectral density over a narrow continuous digital angular-frequency band $[-b,b]\subset[-\pi,\pi]$ ($b>0$) and strictly zero out-of-band power, the autocorrelation matrix—though mathematically full-rank—becomes severely ill-conditioned as bandwidth narrows. We can derive this classical Fourier duality relation explicitly:

Normalize the variance of the zero-mean stationary real process $x[n]$ to $r[0]=\mathbb{E}[x^2[n]]=1$. For the Inverse Discrete-Time Fourier Transform (IDTFT) to integrate to $1$ at zero lag, its constant power spectral density over $\Omega_{\mathrm{d}}\in[-b,b]$ must be $S_{xx}(\Omega_{\mathrm{d}})=\pi/b$ (with $S_{xx}(\Omega_{\mathrm{d}})=0$ for $b<|\Omega_{\mathrm{d}}|\le\pi$). Evaluating the autocorrelation sequence $r[k]=\mathbb{E}[x[n]x[n-k]]$ at integer lag $k$ via the Wiener–Khinchin theorem gives

$$\begin{aligned}
r[k]&=\frac{1}{2\pi}\int_{-\pi}^{\pi}
      S_{xx}(\Omega_{\mathrm{d}})\,
      e^{\mathrm{j}\Omega_{\mathrm{d}} k}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&=\frac{1}{2\pi}\int_{-b}^{b}\frac{\pi}{b}
  e^{\mathrm{j}\Omega_{\mathrm{d}} k}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&=\frac{e^{\mathrm{j}kb}-e^{-\mathrm{j}kb}}{\mathrm{j}2kb}
=\frac{\sin(kb)}{kb}
=\operatorname{sinc}\!\left(\frac{kb}{\pi}\right),\quad k\neq 0,
\end{aligned}$$

with the continuous limit giving $r[0]=1$. Consequently, the $3\times 3$ real symmetric Toeplitz autocorrelation matrix (whose $(i,j)$ entry is $r[i-j]$) of an $L=3$ tap regression vector $\vec x[n]=[x[n],x[n-1],x[n-2]]^\top$ takes the explicit form

$$\mathbf R_{xx}=\begin{bmatrix}
1 & \dfrac{\sin b}{b} & \dfrac{\sin(2b)}{2b} \\
\dfrac{\sin b}{b} & 1 & \dfrac{\sin b}{b} \\
\dfrac{\sin(2b)}{2b} & \dfrac{\sin b}{b} & 1
\end{bmatrix}.$$

This $3\times 3$ matrix makes the origin of narrowband ill-conditioning transparent: as the passband half-width $b$ shrinks, $\sin(kb)/(kb)\approx 1-(kb)^2/6$ approaches $1$, causing all three columns to collapse toward the identical vector $[1,1,1]^\top$ so that adjacent samples become nearly collinear. Evaluating eigenvalues across three representative bandwidths confirms this quantitatively:

- Wideband half-band excitation $b=\pi/2$: $r[1]=2/\pi\approx 0.6366$, $r[2]=0$, minimum eigenvalue $\lambda_{\min}\approx 0.0997$, and two-norm condition number $\kappa_2(\mathbf R_{xx})=\lambda_{\max}/\lambda_{\min}\approx 19$, allowing smooth convergence along all three eigen-directions;
- Narrowband excitation $b=\pi/8$: $r[1]\approx 0.9745$, $r[2]\approx 0.9003$, $\lambda_{\min}$ drops precipitously to $\approx 3.57\times 10^{-4}$, and the condition number climbs to roughly $8134$;
- Very narrowband excitation $b=\pi/32$: $r[1]\approx 0.9984$, $r[2]\approx 0.9936$, $\lambda_{\min}$ shrinks to just $\approx 1.38\times 10^{-6}$, and the condition number reaches approximately $2.17\times 10^6$.

Although all three matrices have strictly positive determinants (and are theoretically invertible), a million-fold condition number gives an approximately million-fold spread in time constants when all modes are in the small-step regime and drastically amplifies minor observation noise along high-frequency differential modes on finite speech segments. This is precisely why engineering bring-up verifies hardware paths and maximum achievable ERLE with white noise or broadband sweeps first before measuring convergence speed on real program material (see Exercises [E06-23](#e06-23) and [E06-24](#e06-24)).

**Does a single unit impulse $x=[1,0,0,\ldots]$ constitute persistent excitation?** As the impulse shifts through the $L$ tap slots, the regressor visits each standard basis direction once. Its sample outer products sum to $\mathbf I_L$ over that sweep. Thereafter every regressor is zero. For $0<\mu<1$, one online sweep leaves a nonzero fraction of the initial mismatch, as the three-sample calculation in [E06-01](#e06-01) shows.

<a name="sec-6-2"></a>

### 6.2 Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF)

When room reverberation is long or the sampling rate rises to $48\ \mathrm{kHz}$, running sample-by-sample time-domain NLMS directly encounters two bottlenecks: excessive multiply-accumulate cost and slow convergence under colored speech.

This section focuses on the core real-time linear workhorse of industrial AEC—**Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF)**: §6.2.1 builds blockwise overlap-save convolution and updating, and §6.2.2 unpacks frequency-domain multi-tap NLMS and time-domain projection constraints in matrix form. Five advanced adaptive routes (subband, IPNLMS, APA, RLS, and frequency-domain Kalman filtering) are consolidated in §6.6 so beginners can move straight through the core AEC pipeline first.

First tally the multiplication budget of the time-domain baseline. For length-$L$ time-domain NLMS, each sample requires $L$ multiplications for the convolution prediction $\hat{\vec w}^\top[n]\vec x[n]$ and $L$ multiplications for the weight update $\Delta\vec w[n]$; naively recomputing $\|\vec x[n]\|^2$ adds another $L$ multiplications, totaling roughly $3L$ multiplications per sample.

Using the sliding-window shift recursion $p_n=p_{n-1}+x^2[n]-x^2[n-L]$ reduces the denominator energy update to $O(1)$ operations (long-running floating-point code should initialize from zero and periodically refresh the exact sum of squares to prevent rounding drift), yet filtering and weight updates still rigidly consume $2L$ multiplications. For instance, with $L=3$ and input sequence $1,2,3,4$, shifting in $4$ while shifting out $1$ updates $14$ to $14+4^2-1^2=29$, matching $2^2+3^2+4^2=29$ exactly—yet the $2L$ prediction-and-update MACs remain unchanged.

Translating to concrete hardware specs: at narrowband $8\ \mathrm{kHz}$ with $L=1024$ (covering $128\ \mathrm{ms}$), the naive count reaches $3072\times 8000\approx 24.58\text{ million}$ multiplications/s, and even the recursive-energy core still requires roughly $16.38\text{ million}$ multiplications/s; at the $48\ \mathrm{kHz}$, $L=4096$ configuration common in HD conferencing terminals (covering about $85.3\ \mathrm{ms}$), single-channel time-domain core MACs rise to nearly $4\times 10^8$ per second, becoming prohibitive once multiplied across microphone arrays. This directly motivates industry's move toward partitioned frequency-domain and subband architectures.

<a name="sec-6-2-1"></a>

#### 6.2.1 PBFDAF: From Long Echo Paths to Blockwise Updates

Transforming a $4096$-tap echo path to the frequency domain in one monolithic single-block Frequency-Domain Adaptive Filter (FDAF) would force the system to accumulate $4096$ new samples before executing a single block convolution—incurring $256\ \mathrm{ms}$ of pure framing wait at $16\ \mathrm{kHz}$, which is unacceptable for real-time communication.

**Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF)** adopts the divide-and-conquer principle of the Multidelay Block Frequency-Domain (MDF; [Soo & Pang, 1990](https://doi.org/10.1109/29.103078)) filter: split the length-$L$ time-domain impulse response into $P=\lceil L/N\rceil$ short partitions of length $N$, wait only for $N$ new samples (e.g., $N=64$ or $128$, just $4$ or $8\ \mathrm{ms}$), and execute overlap-save linear convolution via length-$2N$ Fast Fourier Transforms (FFTs). When $L$ is not an integer multiple of $N$, the trailing slots of the final partition beyond $L$ are fixed to zero rather than acting as extra learnable taps.

Keep three physical actions in mind before the notation starts. First, **partitioning cuts latency**: splitting a $32\ \mathrm{ms}$ path into four $8\ \mathrm{ms}$ blocks lets each block run every $8\ \mathrm{ms}$ while handling its historical reflections. Second, **double-length buffering absorbs wrap-around**: FFTs perform circular "snake-through-the-wall" convolution, so prepending $N$ older samples to length $2N$ catches wrap-around aliasing. Third, **zero-padding stays aligned**: new samples and valid errors sit in the trailing half (left-pad errors as $[0_N,e_m]$), whereas taps sit in the leading half (right-pad weights as $[h_p,0_N]$ and zero the trailing $N$ slots).

First pin down the block, partition, and bin indices. Assuming zero samples for negative time, let $b_m=[x[mN],\ldots,x[mN+N-1]]$ denote the $m$-th newly arrived block of $N$ reference samples. Concatenate the previous block's $N$ historical samples ahead of $b_m$ to form the length-$2N$ overlapping input window $u_m=[b_{m-1},b_m]$, and take its $2N$-point forward transform $X(k,m)=\operatorname{FFT}_{2N}(u_m)$ for bins $k=0,\ldots,2N-1$.

In parallel, zero-pad the $p$-th time-domain path segment $h_p=[h[pN],\ldots,h[pN+N-1]]$ ($p=0,\ldots,P-1$) with $N$ trailing zeros into $[h_p,0_N]$, and denote its frequency-domain adaptive weight spectrum by $W_p(k,m)$. The pairing between path partitions and buffered reference spectra is summarized below:

| Time-Domain Path Segment | Paired Reference Spectrum | Physical Role in Current Block Output |
|---|---|---|
| $p=0$, taps $0,\ldots,N-1$ | $X(k,m)$ | Direct and early-reflection echo from current and immediately preceding reference samples |
| $p=1$, taps $N,\ldots,2N-1$ | $X(k,m-1)$ | Echo produced by reference history delayed by $1$ partition |
| $p=P-1$, final $N$ slots | $X(k,m-P+1)$ | Long reverberation tail; trailing slots beyond $L$ in the last partition remain fixed at zero |

This table reveals the core acceleration mechanism of partitioning: the "$p$-th frequency-domain partition" matches the $p$-th segment of time-domain taps, and multiplies the buffered reference spectrum $X(k,m-p)$ computed $p$ blocks earlier. Each incoming block needs only **one** forward FFT on $u_m$, while older spectra shift one slot down the delay line for direct reuse.

This structure also imposes an essential state discipline: **even when weight updates freeze during double-talk, shifting the reference-spectrum delay line cannot pause**, or the next block's echo prediction will drift out of sync with physical playback.

**Predict the valid half-block first, then form the a priori residual.** When block $m$ arrives, accumulate the product across all $P$ partitions at every bin using the pre-update weights, $Q_m(k)=\sum_{p=0}^{P-1}W_p(k,m)X(k,m-p)$, and take a $2N$-point Inverse Fast Fourier Transform (IFFT) to obtain the length-$2N$ circular-convolution sequence $q_m$.

By the overlap-save principle, with each partition's time-domain taps confined to its first $N$ positions, up to $N-1$ tail samples wrap around to the start of $q_m$, while sample $N-1$ still belongs to the end of the previous block; discarding the first $N$ samples leaves the exact linear convolution output $\hat y_m$ for the current block. Writing the block-local index as $r=0,\ldots,N-1$ (omitting shared bin $k$ via $W_{p,m}=W_p(k,m)$ and $X_{m-p}=X(k,m-p)$), the causal prediction flow is

$$\begin{aligned}
Q_m&=\sum_{p=0}^{P-1}W_{p,m}X_{m-p},\\
q_m&=\operatorname{IFFT}_{2N}(Q_m),\\
\hat y_m[r]&=q_m[N+r],\\
e_m[r]&=d_m[r]-\hat y_m[r].
\end{aligned}\tag{6-4}$$

Provided each partition's frequency-domain weights $W_p(k,m)$ genuinely arise from transforming a time-domain vector whose valid taps occupy the first $N$ positions (only the first $L-(P-1)N$ positions in a short final partition) with trailing zeros in the second half, the trailing half-block $\hat y_m$ extracted by Eq. (6-4) is algebraically identical to direct length-$L$ time-domain FIR convolution.

**The error spectrum must likewise zero-pad its first half-block.** Once the length-$N$ valid a priori residual $e_m$ is obtained, it must be explicitly prepended with $N$ zeros as $[0_N,e_m]$ before transforming into $E(k,m)=\operatorname{FFT}_{2N}([0_N,e_m])$. Taking a shortcut by subtracting the full circular-convolution spectrum $Q_m$ directly from the observation spectrum allows the discarded first half-block to leak into the frequency-domain error and corrupt the gradient (proved in matrix form in §6.2.2; [Shynk, *IEEE Signal Processing Magazine*, 1992, §IV](https://course.ece.cmu.edu/~ece792/handouts/Shynk92.pdf) systematically compares overlap-save valid-region selection and gradient-constraint variants).

Asymptotically, every block's prediction and correlation sweeps across all $P=\lceil L/N\rceil$ partitions: without time-domain gradient constraints, the core cost per new sample scales as roughly $O(\log N + L/N)$; enforcing full time-domain projection ("IFFT back to time domain, zero the trailing $N$ invalid slots, FFT back to frequency domain") on all $P$ partitions every block adds roughly $O((L/N)\log N)$ transform overhead. Exact constant factors further depend on exploiting real-signal conjugate symmetry across half-spectra, power-smoothing schemes, and constraint cadence (see [KU Leuven DSP-CIS Lecture Notes, Chapter 13](https://homes.esat.kuleuven.be/~dspuser/DSP-CIS/2018-2019/material/chapter13.pdf)).

#### Worked Example 6-2: Multiplication Counts of Selected Core PBFDAF Operators

**Inputs and conventions**: Set total filter length $L=1024$, block size $N=128$, and sampling rate $8\ \mathrm{kHz}$, and compare sample-by-sample time-domain NLMS against PBFDAF with $P=L/N=8$ partitions and FFT size $2N=256$ in terms of real multiplications for **selected core operators** (illustrating the order-of-magnitude reduction from block partitioning rather than benchmarking optimized real-FFT libraries or end-to-end runtime).

**Time-domain NLMS baseline**: Each sample takes $L$ multiplications for filtering and $L$ for weight update; naive window-energy recomputation adds $L$, giving $3L=3072$ real multiplications/sample, while recursive sliding energy reduces core operations to $2L=2048$ real multiplications/sample.

**Blockwise PBFDAF breakdown**: Every time $N=128$ new reference samples arrive, one block executes:

1. $1$ forward $256$-point transform on the concatenated input block $u_m$, while the previous $7$ historical partition spectra are reused directly via delay-line shifting;
2. $8$ partitionwise length-$256$ complex bin-by-bin multiplications and accumulation, followed by $1$ $256$-point IFFT to extract the trailing valid prediction $\hat y_m$;
3. $1$ $256$-point FFT on the zero-padded valid error $[0_{128},e_m]$, followed by $8$ length-$256$ complex multiplications with conjugated reference spectra to form frequency-domain update directions;
4. If strict per-partition time-domain gradient constraints are enabled, each partition performs $1$ IFFT to zero out its trailing $128$ invalid slots and $1$ FFT back to the frequency domain (adding $2P=16$ transforms); unconstrained PBFDAF omits this step, while round-robin intermittent constraint amortizes it by the fraction of constrained partitions.

For transparent hand-verifiable arithmetic without halving for real conjugate symmetry (industrial real FFTs store only $N+1=129$ unique bins and roughly halve multiplications), count each full $2N=256$-point complex transform as $4N\log_2(2N)=4\times 128\times 8=4096$ real multiplications and each $256$-point complex vector multiplication as $256\times 4=1024$ real multiplications:

- **Unconstrained core count**: $3$ transforms plus $2\times 8$ complex spectrum multiplications per block yield $3\times 4096 + 16\times 1024 = 12288+16384=28672$ multiplications/block, or $28672/128 = 224$ per sample;
- **Fully constrained per-block core count**: Adding $16$ constraint transforms ($16\times 4096=65536$ multiplications/block) totals $94208$ multiplications/block, or $94208/128 = 736$ per sample.

If, as in this book's instructional code, the magnitude squared $|X|^2=(\operatorname{Re} X)^2+(\operatorname{Im} X)^2$ is explicitly recomputed across all $8$ partitions every block, that adds $2\times 256\times 8=4096$ real multiplications/block ($32$ per sample), raising the two totals to $256$ and $768$ multiplications/sample (still excluding additions, divisions, and step-size scaling).

Compare real multiplications using the same scope on each side. For the filtering and update alone, PBFDAF uses $224$ or $736$ multiplications per sample, about $1/9.1$ or $1/2.8$ of the $2048$ core count for time-domain NLMS with recursive energy. Counting full energy recomputation on both sides gives $256$ or $768$ against $3072$, exactly $1/12$ or $1/4$.

The baseline is **sample-by-sample time-domain NLMS**. A frequency-domain multi-tap NLMS with the same block length, partition count, and constraint schedule executes the same operator. [MathWorks Frequency-Domain Adaptive Filter Documentation](https://www.mathworks.com/help/dsp/ref/dsp.frequencydomainadaptivefilter-system-object.html)

**Trade-off between block length and framing latency.** At $N=128$ and $8\ \mathrm{kHz}$, gathering one new block takes $128/8000=16\ \mathrm{ms}$; crucially, the leading half of the $2N=256$-point FFT comes from the already buffered previous block and **does not incur an additional $16\ \mathrm{ms}$ look-ahead wait**. End-to-end system latency adds sound-card playback/capture buffering and OS scheduling jitter on top. Fixing total path length at $L=4096$ and $16\ \mathrm{kHz}$ (total span $256\ \mathrm{ms}$), adjusting $N$ trades off single-block framing wait against the number of partitions traversed per block:

| New Block $N$ (samples) | Partitions $P$ | FFT Size $2N$ | New-Data Framing Time | State / Latency Interpretation |
|---:|---:|---:|---:|---|
| 64 | 64 | 128 | 4 ms | Short framing wait, but 64 partitions to traverse and buffer |
| 128 | 32 | 256 | 8 ms | Common latency-vs.-compute sweet spot in real-time voice communications |
| 256 | 16 | 512 | 16 ms | Halves partition count, but lengthens framing wait to 16 ms |

Practical selection must evaluate framing delay inside the device's full acoustic loop latency budget—a larger $N$ does not automatically minimize total runtime.

#### Worked Example 6-3: Two Samples per Block—Why Discard the First Half-Block?

**Inputs and conventions**: Take the minimal partitioned size $N=2$, $P=2$ ($L=4$), fixed impulse response $h=[1,2\mid 3,4]$ (vertical bar marking the partition boundary), input reference $x=[1,2,3,4]$, and zero samples for negative time. First evaluate direct time-domain linear convolution via Eq. (6-1) as ground truth:

- $y[0]=1\times 1=1$;
- $y[1]=1\times 2+2\times 1=4$;
- $y[2]=1\times 3+2\times 2+3\times 1=10$;
- $y[3]=1\times 4+2\times 3+3\times 2+4\times 1=20$, giving the true output $[1,4,10,20]$.

Now reproduce it block by block using overlap-save partitioned convolution:

1. **Block $m=0$ (output instants $n=0,1$)**: Concatenate two leading history zeros with the new block $[1,2]$ to form $u_0=[0,0,1,2]$, and circularly convolve it over length $4$ with the zero-padded first partition $[1,2,0,0]$ to obtain $[4,0,1,4]$ (the trailing $2\times 2=4$ wraps around to index $0$); the previous block spectrum $X_{-1}$ is zero. Discarding the first two samples $[4,0]$ leaves the valid trailing half $\hat y_0=[1,4]$, matching ground truth exactly.
2. **Block $m=1$ (output instants $n=2,3$)**: Concatenate the previous block $[1,2]$ with the new block $[3,4]$ to form $u_1=[1,2,3,4]$.

    - First-partition branch ($p=0$): Full five-point linear convolution of $u_1=[1,2,3,4]$ with unpadded $[1,2]$ produces $[1,4,7,10,8]$; under length-$4$ circular convolution, the trailing 5th sample $8$ wraps around onto index $0$ ($1+8=9$), yielding $[9,4,7,10]$. Index $0$ is corrupted by circular wrap-around and index $1$, though unaliased, belongs to the previous block; discarding both leading samples $[9,4]$ leaves the clean trailing pair $[7,10]$.
    - Second-partition branch ($p=1$): Read the **previous** block input $u_0=[0,0,1,2]$ and circularly convolve over length $4$ with the zero-padded second partition $[3,4,0,0]$ to obtain $[8,0,3,10]$ (the trailing $2\times 4=8$ wraps around to index $0$). Again discard the leading pair $[8,0]$ to extract the valid trailing pair $[3,10]$.
    - Summing the valid half-blocks across branches gives $[7,10]+[3,10]=[10,20]$, matching direct time-domain convolution exactly. Reading the current block $u_1$ in the second partition or keeping the first two circular-convolution entries would break equivalence.

**Frequency-domain update equation of PBFDAF.** Let $E_m=E(k,m)$ be the a priori error spectrum obtained by transforming the zero-padded valid residual $[0_N,e_m]$ at block $m$ and bin $k$, let $\mu$ be the block step size, and let $\delta>0$ be a power floor preventing division by zero during silence. Normalizing at fixed bin $k$ by the total reference power summed across all $P$ active partitions gives the **pre-projection candidate weight** update:

$$\begin{aligned}
R_m&=\delta+\sum_{q=0}^{P-1}|X_{m-q}|^2,\\
\Delta W_{p,m}&=\mu\frac{E_mX_{m-p}^*}{R_m},\\
\widetilde W_{p,m+1}&=W_{p,m}+\Delta W_{p,m}.
\end{aligned}\tag{6-5}$$

In Eq. (6-5), the prediction spectrum is $\sum_p W_{p,m}X_{m-p}$, so partition $p$'s sensitivity direction follows the complex conjugate $X_{m-p}^*$ of its paired input. The denominator $R_m$ pools the energy of all $P$ historical blocks participating in the current bin's prediction, and industrial code often adds cross-block exponential smoothing to damp abrupt jumps on speech onsets. Section 6.2.2 compares this block’s residual before and after the frequency-domain update and examines the effect of tap projection.

Given the candidate spectrum $\widetilde W_{p,m+1}$ from Eq. (6-5), unconstrained PBFDAF sets $W_{p,m+1}=\widetilde W_{p,m+1}$ directly, whereas strictly constrained PBFDAF performs a cross-bin projection independently on each partition: take the $2N$-point IFFT of $\widetilde W_{p,m+1}(k)$ back to the time domain, force the trailing $N$ circular-correlation invalid slots (and any trailing zero-padded slots in a short last partition) to zero, and take the FFT to obtain the committed next-block weights $W_{p,m+1}(k)$. In engineering debug order, one complete closed-loop block comprises six steps:

1. Concatenate the previous reference block with the incoming block to form $u_m$, compute $X_m$, and push it onto the $P$-stage reference-spectrum delay line;
2. Multiply and accumulate the **pre-update** weights $W_{p,m}$ with $X_m,\ldots,X_{m-P+1}$ per bin, then take the IFFT and extract the trailing half-block as echo prediction $\hat y_m$;
3. Form the valid a priori residual $e_m=d_m-\hat y_m$ as the block's audio output;
4. Zero-pad the leading half to build $[0_N,e_m]$, take the FFT to get $E_m$, and compute each partition's candidate spectrum $\widetilde W_{p,m+1}$ via Eq. (6-5);
5. Apply the chosen time-domain valid-tap zeroing projection (every block or round-robin) and commit $W_{p,m+1}$;
6. Cache the current time-domain reference block $b_m$ for concatenating the next block (under a double-talk freeze, skip only Steps 4 and 5 while keeping Steps 1–3 and 6 running normally).

![Figure 34: PBFDAF prediction, valid error, and partitioned update workflow](../figures_en/fig34_aec_pbfdaf_flow.png)

Comparing the two panels of Figure 34 separates the exact roles and locations of the two truncation/zero-padding operations:

- **Figure 34(a)**: The upper path depicts the physical acoustic echo plus near-end speech and noise, while the lower path depicts the digital PBFDAF prediction chain: buffered reference spectra $X_m,\ldots,X_{m-P+1}$ shift right block by block, multiply the old weights $W_p(m)$, sum, and undergo an IFFT, after which the forward branch applies the first crop—**discarding the leading $N$ samples from the previous block** and subtracting only the trailing $N$ samples from $d_m$;
- **Figure 34(b)**: Shows error backpropagation and weight updates: the valid residual $e_m$ is first zero-padded in its leading half ($0_N$) before the FFT generates candidate increments; along the gradient-constrained branch, the second crop executes in the time domain—**zeroing the trailing $N$ invalid taps of the candidate weights** before transforming back to the frequency domain. The purple dashed line denotes double-talk freeze control, which gates only weight commits without halting reference shifting or a priori prediction in panel (a).

<a name="sec-6-2-2"></a>

#### 6.2.2 Frequency-Domain Multi-Tap NLMS: What Are the Taps and When Does It Equal PBFDAF?

Papers and open-source discussions frequently refer to certain algorithms as "frequency-domain multi-tap NLMS." Whenever that term appears, the first question to ask is: **along which dimension are the multiple taps indexed?** A one-line mnemonic summarizes both overlap-save projections: **drop the leading $N$ forward samples to strip circular wrap-around, and zero the trailing $N$ gradient taps to prevent partition overlap**. Below we separate the two most common mathematical structures and derive the exact overlap-save block gradient in matrix form.

**First structure: stacking $P$ reference block lags at a fixed bin.** Fixing bin $k$, stack the current and past $P-1$ reference block spectra into the $P\times 1$ complex column vector $\vec X_m(k)=[X(k,m),X(k,m-1),\ldots,X(k,m-P+1)]^\top$ and the $P$ partition weights into $\vec W_m(k)=[W_0(k,m),\ldots,W_{P-1}(k,m)]^\top$ (using plain transpose $^\top$ rather than conjugate transpose $^H$ so that the prediction dot product writes directly as $\vec W_m^\top(k)\vec X_m(k)$). Equation (6-5) then collapses at each bin into vector form:

$$\begin{aligned}
\Delta\vec W_m(k)
&=\mu\frac{\vec X_m^*(k)E(k,m)}
          {\|\vec X_m(k)\|_2^2+\delta},\\
\widetilde{\vec W}_{m+1}(k)
&=\vec W_m(k)+\Delta\vec W_m(k),
\end{aligned}$$

where superscript $*$ denotes elementwise complex conjugation. For example, at a bin with $P=2$, $\vec X=[1,2]^\top$, $E=0.3$, $\mu=0.5$, and $\delta=1$, the denominator is $1^2+2^2+1=6$, giving candidate increments $0.5\times 0.3\times[1,2]^\top/6=[0.025,0.05]^\top$ across the two partitions.

At first glance, this looks like "$2N$ independent $P$-tap complex NLMS filters, one per bin." Why does it genuinely optimize the time-domain valid residual, and why can neither leading error zero-padding nor time-domain weight projection be dropped? Using only the conjugate-transpose reversal law $(\mathbf A\mathbf B)^H=\mathbf B^H\mathbf A^H$, the DFT circular-convolution property, and DFT matrix orthogonality $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$ ([Chapter 0 §0.2](00_math-foundations.md#sec-0-2)), we can express overlap-save cleanly as explicit matrix operators.

Overlap-save rests on two strictly complementary time-domain masks: valid filter weights must occupy the leading half of a $2N$-point array (**right zero-padded weights**), while valid outputs and errors must occupy the trailing half (**left zero-padded residuals**). To avoid colliding with the innovation covariance $\mathbf S_m$ and cross-spectral matrix $\mathbf S_{XX}$ later in this chapter, we denote the trailing-half selector by $\mathbf J_{\mathrm{os}}$ (subscript $\mathrm{os}$ for overlap-save):

| Operator & Transpose | Matrix Definition & Size | Physical Role (Zero-Padding / Cropping) | Corresponding Frequency Projector |
|---|---|---|---|
| **Weight mask** $\mathbf U,\ \mathbf U^\top$ | $\mathbf U=[\mathbf I_N\ \mathbf 0_{N\times N}]^\top\in\mathbb{R}^{2N\times N}$ | $\mathbf U$ **right zero-pads** valid taps; $\mathbf U^\top$ extracts the leading $N$ valid taps | $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$ (zeros trailing $N$ slots) |
| **Residual mask** $\mathbf J_{\mathrm{os}},\ \mathbf J_{\mathrm{os}}^\top$ | $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]\in\mathbb{R}^{N\times 2N}$ | $\mathbf J_{\mathrm{os}}$ extracts the trailing $N$ valid predictions; $\mathbf J_{\mathrm{os}}^\top$ **left zero-pads** residuals | $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ (zeros leading $N$ slots) |
| **Complementary orthogonality** | $\mathbf U\mathbf U^\top+\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\mathbf I_{2N}$ | Disjoint complementary halves, $\mathbf U^\top\mathbf U=\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$ | $\mathbf G+\mathbf C=\mathbf I_{2N}$, with $\mathbf G\mathbf C=\mathbf 0$ |

Writing both matrices out for the minimal case $N=2$ ($2N=4$) shows they are simple zero-one routing switches:

$$\mathbf U=\begin{bmatrix}1&0\\0&1\\0&0\\0&0\end{bmatrix},\qquad
\mathbf J_{\mathrm{os}}=\begin{bmatrix}0&0&1&0\\0&0&0&1\end{bmatrix}.$$

Multiplying $\mathbf U[w_0,w_1]^\top$ right-pads the two valid taps into $[w_0,w_1,0,0]^\top$; multiplying $\mathbf J_{\mathrm{os}}[q_0,q_1,q_2,q_3]^\top$ drops the first two samples to keep $[q_2,q_3]^\top$; and multiplying $\mathbf J_{\mathrm{os}}^\top[e_0,e_1]^\top$ left-pads the valid residual into $[0,0,e_0,e_1]^\top$.

Let $\mathbf F\in\mathbb{C}^{2N\times 2N}$ be the forward DFT matrix with $(k,r)$ entry $e^{-\mathrm{j}2\pi kr/(2N)}$. From $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$, its inverse and conjugate-transpose identities are

$$\begin{aligned}
\mathbf F^{-1}&=\frac{1}{2N}\mathbf F^H,\\
\mathbf F^H&=2N\,\mathbf F^{-1},\qquad
(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F.
\end{aligned}$$

Throughout this cross-bin derivation, denote full-block $2N\times 1$ frequency-domain column vectors stacked across all $2N$ bins without a bin argument $(k)$ as $\vec W_{p,m},\vec X_{m-p},\vec Q_m,\vec D_m,\vec E_m\in\mathbb{C}^{2N}$, distinguishing them from the single-bin $P$-dimensional vector $\vec X_m(k)$ above.

Let the total frequency-domain prediction be $\vec Q_m=\sum_{p=0}^{P-1}\vec W_{p,m}\odot\vec X_{m-p}$ ($\odot$ denotes elementwise Hadamard product). Transforming back via $\mathbf F^{-1}$ and extracting the trailing half via $\mathbf J_{\mathrm{os}}$ gives the valid prediction $\hat{\vec y}_m=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m$. Left zero-padding the valid residual $\vec e_m=\vec d_m-\hat{\vec y}_m\in\mathbb{R}^N$ via $\mathbf J_{\mathrm{os}}^\top$ and transforming gives the error spectrum vector:

$$\begin{aligned}
\vec D_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec d_m,\\
\mathbf C&=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1},\\
\vec E_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top(\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m)\\
&=\vec D_m-\mathbf C\vec Q_m.
\end{aligned}\tag{6-6}$$

Read Eq. (6-6) term by term: $\vec D_m\in\mathbb{C}^{2N}$ is the left zero-padded microphone spectrum, and $\mathbf C\in\mathbb{C}^{2N\times 2N}$ is the frequency-domain valid-region projector. Because $\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\operatorname{diag}(\mathbf 0_N,\mathbf I_N)\neq\mathbf I_{2N}$, $\mathbf C$ is a non-diagonal circulant matrix coupling all bins, so $\vec E_m$ does not generally equal $\vec D_m-\vec Q_m$.

Next, right zero-pad the valid time-domain taps $\vec w_p\in\mathbb{R}^N$ via $\mathbf U$ into the frequency domain as $\vec W_{p,m}=\mathbf F\mathbf U\vec w_p$, multiply pointwise by $\vec X_{m-p}$ via $\operatorname{diag}(\vec X_{m-p})$, and map back to the trailing valid half via $\mathbf J_{\mathrm{os}}\mathbf F^{-1}$. This forms the $N\times N$ linear convolution operator of partition $p$:

$$\mathbf A_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}
\operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U.$$

Define the current-block squared valid-residual cost $J_m=\frac{1}{2}\|\vec e_m\|_2^2$ and take its negative gradient with respect to real $\vec w_p\in\mathbb{R}^N$:

$$\begin{aligned}
\vec e_m&=\vec d_m-\sum_{p=0}^{P-1}\mathbf A_{p,m}\vec w_p,\\
J_m&=\frac{1}{2}\|\vec e_m\|_2^2,\\
-\nabla_{\vec w_p}J_m&=\mathbf A_{p,m}^H\vec e_m.
\end{aligned}\tag{6-7}$$

Why write $\mathbf A_{p,m}^H$ instead of plain transpose $\mathbf A_{p,m}^\top$ when $\mathbf A_{p,m}$ represents real time-domain convolution? Because $\mathbf A_{p,m}$ is real, both are identical ($\mathbf A_{p,m}^\top=\mathbf A_{p,m}^H$); using $^H$ lets us apply $(\mathbf A\mathbf B)^H=\mathbf B^H\mathbf A^H$ directly across the complex DFT factors $\mathbf F$, $\mathbf F^{-1}$, and $\operatorname{diag}(\vec X_{m-p})$ inside it, exposing the complex conjugate $\vec X_{m-p}^*$ automatically.

Expand the adjoint operator $\mathbf A_{p,m}^H\vec e_m$ step by step using $(\mathbf A\mathbf B)^H=\mathbf B^H\mathbf A^H$, real transposes for $\mathbf J_{\mathrm{os}}$ and $\mathbf U$, and $\mathbf F^H=2N\,\mathbf F^{-1}$, $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$:

$$\begin{aligned}
\mathbf A_{p,m}^H\vec e_m
&=\bigl(\mathbf J_{\mathrm{os}}\mathbf F^{-1}
  \operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U\bigr)^H\vec e_m\\
&=\mathbf U^\top\mathbf F^H
  \operatorname{diag}(\vec X_{m-p}^*)\,
  (\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\bigl(2N\,\mathbf F^{-1}\bigr)
  \operatorname{diag}(\vec X_{m-p}^*)
  \left(\frac{1}{2N}\mathbf F\right)\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\mathbf F^{-1}
  \bigl(\vec X_{m-p}^*\odot(\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m)\bigr)\\
&=\mathbf U^\top\operatorname{IFFT}_{2N}(\vec X_{m-p}^*\odot\vec E_m).
\end{aligned}$$

Walk through each operator in this product: the scaling factors $2N$ and $\frac{1}{2N}$ cancel identically; the rightmost factor $\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m$ forms the left zero-padded error spectrum $\vec E_m$; the middle product $\vec X_{m-p}^*\odot\vec E_m$ computes frequency-domain cross-correlation; and the leftmost $\mathbf U^\top\operatorname{IFFT}_{2N}(\cdot)$ returns to the time domain and keeps only the leading $N$ valid taps (with zero imaginary part for real inputs and errors). Left-multiplying again by $\mathbf F\mathbf U$ to return to the frequency domain is equivalent to applying the projector $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$.

**Re-evaluating the current block after an update.** Using $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$, verify that $\mathbf C$ leaves the left zero-padded error spectrum $\vec E_m=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m$ unchanged:

$$\begin{aligned}
\mathbf C\vec E_m
&=\bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}\bigr)
  \bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m\bigr)\\
&=\mathbf F\mathbf J_{\mathrm{os}}^\top
  (\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top)\vec e_m
 =\vec E_m.
\end{aligned}$$

Without time-domain gradient projection and when $\delta\ll\sum_{q=0}^{P-1}|X_{m-q}|^2$, substituting $\Delta W_{p,m}$ from Eq. (6-5) back into the prediction spectrum yields $\Delta Q_m=\sum_{p=0}^{P-1}\Delta W_{p,m}X_{m-p}\approx\mu E_m$. Combining Eq. (6-6) with $\mathbf C\vec E_m=\vec E_m$ shrinks the a posteriori valid error spectrum to

$$\begin{aligned}
\vec E_m^+
&=\vec D_m-\mathbf C(\vec Q_m+\Delta\vec Q_m)\\
&=\vec E_m-\mathbf C\Delta\vec Q_m
\approx \vec E_m-\mu\mathbf C\vec E_m=(1-\mu)\vec E_m,
\end{aligned}$$

Under this unconstrained approximation, the current block's error magnitude shrinks when $|1-\mu|<1$, or $0<\mu<2$. Adding the valid-tap projector $\mathbf G$ preserves half the update energy on average only when candidate energy spreads evenly across all $2N$ time slots with no directional bias (statistically isotropic). An increment lying wholly in the leading $N$ valid slots survives $100\%$, whereas one lying wholly in the trailing $N$ invalid slots is zeroed out.

Consequently, adding projection $\mathbf G$ can even cause a single block's a posteriori residual to slightly overshoot its a priori residual. Verify this step by step for $P=1$, $N=1$ ($2N=2$), and $\mu=\delta=1$, after freezing block 0 with reference $2$ and zero weight, then receiving $x[1]=1, d[1]=1$:

1. The overlapping input window $u=[2,1]$ has two-point DFT $X=(2+1,\,2-1)=(3,1)$; zero old weight gives a priori residual $e=1$, which left-pads to $[0,1]$ with DFT $E=(0+1,\,0-1)=(1,-1)$.
2. Per-bin denominators $|X(k)|^2+\delta$ are $3^2+1=10$ and $1^2+1=2$, giving candidate update $\Delta\widetilde W=(3\times 1/10,\,1\times(-1)/2)=(3/10,\,-1/2)$.
3. Taking the two-point IFFT yields valid tap increment $\Delta w_0=\frac{1}{2}(3/10-1/2)=-0.1$, while the trailing invalid slot $\frac{1}{2}(3/10+1/2)=+0.4$ is cleared by $\mathbf G$.
4. Re-evaluating the same block with $w^+=-0.1$ yields a posteriori residual $e^+=1-(-0.1)\times 1=1.1$, slightly above the prior residual $1$.

Reassuringly, this one-step overshoot does not imply instability—it simply means projection $\mathbf G$ removes the guarantee of monotonic single-block shrinkage, while moderate step sizes and persistent multi-block excitation still drive reliable convergence in statistical average.

The four-point numbers of Worked Example 6-3 directly verify why projector $\mathbf C$ in Eq. (6-6) cannot be omitted: let a single-partition true path be $[1,2]$ with the weights already converged, giving circular convolution $q=[9,4,7,10]$ for $u_1=[1,2,3,4]$ and valid microphone block $\vec d=[7,10]^\top$. By Eq. (6-6), $\vec e=[0,0]^\top$ and $\vec E_m=\vec 0$, leaving the converged taps untouched; dropping the left zero-padding projector $\mathbf C$ mistakenly computes

$$\vec D_m-\vec Q_m=\mathbf F[0,0,7,10]^\top-\mathbf F[9,4,7,10]^\top
=\mathbf F[-9,-4,0,0]^\top\neq\vec 0,$$

allowing the discarded leading half $[-9,-4]$ to inject a false gradient even at exact convergence. The failure boundary is that per-bin preconditioning $\operatorname{diag}(\vec R_m)^{-1}$ in Eq. (6-5) does not generally commute with the cross-bin projector $\mathbf G$, so constrained PBFDAF is not $2N$ decoupled complex NLMS filters (omitting per-bin division while keeping $\mathbf U^\top$ recovers the exact time-domain block LMS gradient).

The table below clarifies five frequently conflated names and their equivalence conditions:

| Name or Implementation | "Taps" and Update Timing | Relationship to PBFDAF in This Book |
|---|---|---|
| Sample-by-sample time-domain NLMS | $L$ sample-level lags; updates immediately after each sample's a priori error | Fits the same time-domain FIR, but changes weights mid-block, following a different trajectory |
| Time-domain block LMS / shared-scalar normalized variant | $L$ sample-level lags; whole block error computed from one old weight vector, updated at block end | FFT implementation without per-bin preconditioning and with time-domain projection computes the exact same block gradient |
| Single-partition FDAF | $P=1$; single long FFT spans the entire path | Special case $P=1$ of partitioning; incurs long framing wait on long paths |
| Partitioned overlap-save frequency-domain multi-tap NLMS | $P$ reference **block** lags per bin; generates candidates via Eq. (6-5) and projects | Strictly block-by-block equivalent when block size, FFT scaling, valid-region zero-padding, denominator, and projection all match |
| Conventional windowed STFT same-bin cross-frame filtering | Multiple analysis **frame** lags per bin; separate analysis/synthesis windows and hop | Similar-looking update form, but omitting cross-band terms does not generally equal exact time-domain linear convolution |

**Continuing Worked Example 6-3: how two adaptive blocks remove invalid taps.** Set $N=P=2$ ($L=4$), $\mu=0.5$, $\delta=1$, zero initial weights and negative-time reference, and test sequences $x=[1,0,0,0]$, $d=[1,0,2,0]$ (see the [partitioned frequency-domain demo](../codes/chapters/ch06/aec_partitioned_demo.py)):

1. **Block $m=0$**: Overlapping input $u_0=[0,0,1,0]$ has four-point FFT $X_0=[1,-1,1,-1]$. With zero old weights, valid error $e_0=[1,0]$ zero-pads and transforms to $E_0=[1,-1,1,-1]=X_0$, with bin denominator $|X_0|^2+\delta=1+1=2$. By Eq. (6-5), the first partition receives frequency increment $\Delta W_{0,0}=0.5\times X_0^*\odot E_0/2=[0.25,0.25,0.25,0.25]$, whose IFFT is $[0.25,0,0,0]$ (trailing pair already zero); partition $1$ stays all zero since $X_{-1}=\vec 0$.
2. **Block $m=1$**: Incoming samples are zero, yet the concatenated window is $u_1=[1,0,0,0]$, giving $X_1=[1,1,1,1]$ while $X_0=[1,-1,1,-1]$ remains buffered. A priori prediction is zero, valid error $e_1=[2,0]$ transforms to $E_1=[2,-2,2,-2]$, and the pooled denominator is $|X_1|^2+|X_0|^2+\delta=1+1+1=3$.

    - First partition ($p=0$): $X_1^*\odot E_1=[2,-2,2,-2]$ scaled by $\mu/3=1/6$ yields $[1/3,-1/3,1/3,-1/3]$, whose four-point IFFT is $[0,0,1/3,0]$; adding the previous $[0.25,0,0,0]$ produces candidate time-domain vector $[0.25,0,1/3,0]$;
    - Second partition ($p=1$): $X_0^*\odot E_1=[2,2,2,2]$ scaled by $1/6$ has four-point IFFT $[1/3,0,0,0]$.

3. **Why zero the trailing half?** Look at slot $2$ (zero-indexed, i.e., the third entry $1/3$) of the first partition's candidate $[0.25,0,1/3,0]$: it represents lag $2$ inside partition $0$, which is the exact same physical lag $2$ already represented by the leading valid tap of partition $1$, $[1/3,0,0,0]$. Without time-domain gradient projection zeroing the trailing two slots of partition $0$, the same physical lag would be double-counted across partitions and the nonzero invalid entry in slot $2$ would break overlap-save assumptions on the next circular convolution. Zeroing the trailing $N$ entries per partition yields concatenated valid taps $[0.25,0\mid 1/3,0]$, restoring unique four-tap FIR semantics.

#### Worked Example 6-4: Why Per-Bin Normalization Differs from Time-Domain NLMS

**Inputs and conventions**: Take single partition $N=2$, $P=1$, zero initial weights, $\mu=\delta=1$, overlap-save input $u=[0,0,1,2]$, and valid microphone block $d=[1,0]$ (so valid a priori error $e=[1,0]$ zero-pads to $[0,0,1,0]$). Using standard forward DFT convention $e^{-\mathrm{j}2\pi kr/4}$ and $1/4$ IFFT scaling, compute $X(k)$, $E(k)$, denominator $|X(k)|^2+1$, and candidate increment $\Delta W(k)=X^*(k)E(k)/(|X(k)|^2+1)$ bin by bin:

| $k$ | $X(k)$ | $E(k)$ | $\lvert X(k)\rvert^2+1$ | Candidate Increment $\Delta W(k)$ |
|---:|---:|---:|---:|---:|
| 0 | $3$ | $1$ | $10$ | $3/10$ |
| 1 | $-1+2\mathrm{j}$ | $-1$ | $6$ | $(1+2\mathrm{j})/6$ |
| 2 | $-1$ | $1$ | $2$ | $-1/2$ |
| 3 | $-1-2\mathrm{j}$ | $-1$ | $6$ | $(1-2\mathrm{j})/6$ |

Verify conjugation sign on row $k=1$: $X(1)=0+0+1e^{-\mathrm{j}\pi}+2e^{-\mathrm{j}3\pi/2}=-1+2\mathrm{j}$, whose conjugate is $X^*(1)=-1-2\mathrm{j}$; multiplying by $E(1)=e^{-\mathrm{j}\pi}=-1$ gives $1+2\mathrm{j}$, and dividing by $|{-1+2\mathrm{j}}|^2+1=5+1=6$ yields $(1+2\mathrm{j})/6$.

Taking the four-point IFFT of the last column: index $0$ equals $\frac{1}{4}[3/10 + 1/6 - 1/2 + 1/6]=1/30$; at index $1$, multiplying by phase factors $[1,\mathrm{j},-1,-\mathrm{j}]$ cancels the imaginary parts of $(-2\pm\mathrm{j})/6$ and sums the real parts to $\frac{1}{4}(3/10-2/6+1/2-2/6)=1/30$. The full four-point candidate is $[1/30,1/30,-2/15,11/30]$, and zeroing the trailing invalid half yields the valid two-tap update $[1/30,\ 1/30]^\top$.

**Contrast with the time-domain block gradient**: Without per-bin division, $\operatorname{IFFT}(X^*\odot E)$ equals $[1,0,0,2]$, whose leading two valid taps are $[1,0]^\top$—regardless of which shared scalar energy divides this vector externally, the second tap's increment stays identically $0$. Per-bin power preconditioning attenuates the strong bin $k=0$ (dividing by $10$) while boosting the weak bin $k=2$ (dividing only by $2$), rotating the parameter-space update direction after time-domain projection and activating tap $1$. That algebraic rotation is both why frequency-domain preconditioning accelerates colored-signal convergence and why its trajectory differs from time-domain NLMS.

#### Worked Example 6-5: A Tiny Prediction Residual Does Not Prove Path Identification

In the [partitioned frequency-domain demo](../codes/chapters/ch06/aec_partitioned_demo.py) using a fixed deterministic random seed (see the companion script), define a true nine-tap sparse path $h=[0,0,0.7,-0.2,0.08,0,0,0,0.05]$ and generate noiseless microphone observations via direct linear convolution; configure instructional PBFDAF with $N=16$, $L=9$, $\mu=0.3$, $\delta=0.05$. Train separately for $4096$ samples using either "standard normal wideband white noise" or a "period-$8$ pure sinusoid," then freeze the weights and evaluate both on the **same** $1024$-sample independent wideband white-noise holdout:

| Training Reference | Final-1024 A Priori Residual MSE | Post-Training Relative Path Error $\lVert\hat h-h\rVert_2/\lVert h\rVert_2$ | Frozen Wideband Holdout Residual MSE |
|---|---:|---:|---:|
| Wideband white noise | $4.03\times10^{-27}$ | $3.27\times10^{-16}$ | $7.52\times10^{-32}$ |
| Period-8 pure tone | $1.11\times10^{-8}$ | $0.868$ | $0.382$ |

Look at row 2: by the end of pure-tone training, the a priori residual mean square has dropped to $1.11\times 10^{-8}$ (over $70\ \mathrm{dB}$ training attenuation), appearing thoroughly converged; yet relative coefficient error remains $86.8\%$, and the moment weights are frozen and tested on wideband audio, holdout residual MSE rises to $0.382$. The cause mirrors §6.1.2: a period-$8$ sinusoid excites only a two-dimensional frequency subspace, leaving every orthogonal tap degree of freedom unconstrained. Adaptive-filter acceptance must therefore include wideband excitation or cross-program holdout tests rather than judging convergence solely from training residual decay on narrowband clips.

**Second frequently conflated structure: conventional windowed STFT same-bin cross-frame filtering (CTF).** Speech enhancement and neural front-ends often operate in standard windowed overlapping Short-Time Fourier Transform (STFT) coordinates. Linearly combining only past frames of the *same* STFT bin (the Convolutive Transfer Function, CTF, approximation) resembles Eq. (6-5), yet analysis/synthesis windows and frame-hop decimation generally require **cross-band coupling terms** from neighboring bins to represent an arbitrary time-domain FIR exactly (complete derivation in [Avargel & Cohen, *IEEE TASLP*, 2007, §II, Eqs. (7)–(11)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)).

A minimal two-point non-overlapping rectangular-window DFT suffices to compute this cross-band term: let the true echo path be a unit delay $y[n]=x[n-1]$, and define frame $m$'s two DFT bins (from samples $2m$ and $2m+1$) as $X_{0,m}=x[2m]+x[2m+1]$ and $X_{1,m}=x[2m]-x[2m+1]$. Inverting gives $x[2m-1]=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})$ and $x[2m]=\frac{1}{2}(X_{0,m}+X_{1,m})$, so the zero-frequency output bin $Y_{0,m}=x[2m-1]+x[2m]$ of the true output frame $[x[2m-1],x[2m]]$ is exactly

$$\begin{aligned}
Y_{0,m}&=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})
         +\frac{1}{2}(X_{0,m}+X_{1,m}).
\end{aligned}$$

Half of the DC output bin $Y_{0,m}$ comes from the DC input $X_0$, and half comes from the Nyquist input $X_1$; any same-bin filter using only $X_{0,m},X_{0,m-1}$ omits $X_1$'s contribution entirely (unless the time-domain path is nonzero strictly at integer frame multiples $2q$).

Two practical techniques in industrial open-source engines merit note. First, [SpeexDSP](https://gitlab.xiph.org/xiph/speexdsp) implements Alternating Unconstrained MDF (AUMDF), updating all $P$ partitions in the frequency domain each block. For $P>1$, it always projects the energetic, fast-changing first partition ($p=0$) and rotates through one weaker tail partition per block—preventing invalid-tail buildup while cutting constraint transform pairs to $2/P$ of full projection ($P=1$ projects the sole partition).

Second, [WebRTC AEC3](https://webrtc.googlesource.com/src/+/refs/heads/main/modules/audio_processing/aec3/) layers dynamic per-bin step-size gains driven by error spectra, excitation thresholds, and amplifier saturation flags atop partitioned filtering. For pinned upstream revisions and C/C++ file-by-file source walkthroughs, consult the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec).

With both time-domain and partitioned frequency-domain linear cancellation in place, §6.3–§6.5 turn directly to loudspeaker nonlinearities, bulk-delay alignment and double-talk control, and residual suppression; readers seeking subband, proportionate, affine-projection, RLS, and frequency-domain Kalman filters will find all five gathered in §6.6.

<a name="sec-6-3"></a>

### 6.3 Nonlinear Echo and Loudspeaker Protection

**Where nonlinearity originates.** Under large-excursion drive, micro-speaker surrounds and magnetic circuits depart from Hooke's law and uniform magnetic-flux assumptions (suspension stiffness hardens sharply with displacement while the voice coil partially exits the magnetic gap so the force factor drops); power amplifiers or digital playback chains exhibit soft saturation or hard clipping at high volumes; and thin plastic housings or mechanical buttons vibrate nonlinearly and re-radiate under high sound pressure. Birkett & Goubran (WASPAA 1995) measured nonlinear echo behavior in hands-free terminals, and Klippel (JAES 2006) formulated comprehensive large-signal electromechanical models of moving-coil loudspeakers.

**Where the residual floor comes from.** The linear transversal filter of Eq. (6-2) can synthesize only linear combinations of past playback samples $x[n],\ldots,x[n-L+1]$. Once amplifier or loudspeaker distortion generates harmonics and intermodulation products outside that linear span, even a linear filter converged to the global MMSE optimum leaves every distortion component orthogonal to the reference subspace intact in $e[n]$, pinning the $\mathrm{ERLE}$ curve at a flat "residual floor" (Exercise [E06-06](#e06-06) and Figure 31 give an exact analytical and discrete-spectrum derivation for a single sinusoid through a cubic nonlinearity).

Whether a nonlinearity creates uncancelled residual also depends on the excitation's value set: for a bipolar binary sequence $x[n]\in\{-1,+1\}$, $x^3[n]\equiv x[n]$ collapses a cubic polynomial back into an identity linear map that a linear tap still cancels; under continuous-amplitude speech and music, however, higher harmonics and intermodulation terms emerge in full.

**Minimal hand check of the `tanh` soft-saturation curve.** Figure 27 models symmetric odd-order amplifier/loudspeaker soft saturation via the normalized hyperbolic tangent $y=\tanh(1.1x)/\tanh(1.1)$, where the denominator anchors $y=1$ at $x=1$. Evaluating two amplitudes: at $x=0.3$, $y=\tanh(0.33)/\tanh(1.1)\approx 0.398$, rising $+0.098$ above the secant $y=x$; at overdrive $x=1.5$, $y=\tanh(1.65)/\tanh(1.1)\approx 1.160$, compressed $-0.340$ below the reference line.

Differentiating at the origin gives a small-signal tangent slope of $1.1/\tanh(1.1)\approx 1.374$, confirming that the dashed line $y=x$ is the secant connecting $(0,0)$ and $(1,1)$ rather than the origin tangent. Under continuous speech, a linear filter settles on the best straight-line slope, yet any nonzero curvature converts into nonlinear residual that increasing filter length $L$ cannot remove.

![Figure 27: Nonlinear residual floor](../figures_en/fig27_aec_nonlinear.png)

Figure 27(a) uses $3\ \mathrm{s}$ of excitation, $256$ taps, $\mu=0.3$, and drive factor $1.1$. With a linear path the $\mathrm{ERLE}$ keeps rising. Cascading the same path with normalized $\tanh$ saturation introduces harmonics outside the linear model, and the $\mathrm{ERLE}$ levels off.

Figure 27(b) relates this limit to the static transfer curve. Compared with the secant $y=x$, the normalized output amplitude $y$ expands small inputs $x$ and compresses large ones.

To see what physically remains inside this residual floor in the frequency domain, Figure 31 presents a minimal cubic-nonlinearity counterexample (exact triple-angle derivation and theoretical $23.82\ \mathrm{dB}$ ceiling in Exercise [E06-06](#e06-06)):

![Figure 31: Residual after linear projection of a single-tone cubic nonlinearity](../figures_en/fig31_nonlinear_echo.png)

- **Figure 31(a)**: Driving a memoryless cubic map $d[n]=x[n]+2x^3[n]$ with a $500\ \mathrm{Hz}$ pure sinusoid, the local time window overlays distorted echo $d[n]$, best scalar linear fit $\hat d[n]$, and residual $e[n]$—once linear gain strips out the $500\ \mathrm{Hz}$ fundamental, a clean $1500\ \mathrm{Hz}$ triple-frequency wave survives untouched in the residual;
- **Figure 31(b)**: The full-record DFT magnitude spectrum highlights the isolated $1500\ \mathrm{Hz}$ third-harmonic spike standing alone after the $500\ \mathrm{Hz}$ fundamental vanishes, visually illustrating why linear time-invariant filters cannot cancel nonlinear harmonics across frequency.

#### Explicit Nonlinear Modeling [★★ Advanced]

When linear combinations fall short, the first technical route expands the known playback reference onto nonlinear basis functions inside the adaptive predictor. The most general non-recursive truncated expansion is the **second-order Volterra filter**—essentially a second-order multivariate Taylor expansion over lagged samples that adds squares ($x^2[n-\ell]$) and all pairwise cross-lag products ($x[n-i]x[n-j]$) to linear convolution. For real inputs, exploiting product symmetry $x[n-i]x[n-j]=x[n-j]x[n-i]$ to retain only upper-triangular indices $0\le i\le j<L$ and abbreviating $t_i=x[n-i]$ at fixed instant $n$, the predicted echo is

$$\begin{aligned}
\hat y[n]&=\sum_{i=0}^{L-1}w_i t_i\\
&\quad+\sum_{0\le i\le j<L}q_{ij} t_i t_j.
\end{aligned}\tag{6-8}$$

**Minimal $L=2$ expansion and symmetry-factor check.** Take the smallest memory length $L=2$ ($t_0=x[n],\,t_1=x[n-1]$) and expand Eq. (6-8) explicitly into linear terms, diagonal quadratic terms, and cross-lag products:

$$\begin{aligned}
\hat y[n]
&=\underbrace{w_0 x[n]+w_1 x[n-1]}_{\text{linear terms (2 params)}}\\
&\quad+\underbrace{q_{00}x^2[n]+q_{11}x^2[n-1]}_{\text{diagonal quadratic (2 params)}}\\
&\quad+\underbrace{q_{01}x[n]x[n-1]}_{\text{cross-lag term (1 param)}}.
\end{aligned}$$

If the quadratic kernel is originally written as a symmetric matrix $\mathbf H=\begin{bmatrix}H_{00}&H_{01}\\H_{10}&H_{11}\end{bmatrix}$ ($H_{01}=H_{10}$), expanding the quadratic form $[t_0,t_1]\mathbf H[t_0,t_1]^\top=H_{00}t_0^2+(H_{01}+H_{10})t_0 t_1+H_{11}t_1^2$ shows that upper-triangular folding requires $q_{01}=2H_{01}$—dropping the lower triangle without this factor of $2$ alters the model. Substituting $x[n]=1,x[n-1]=2$, $w=[1,0.5]$, and $q_{00}=0.2,q_{11}=0.1,q_{01}=-0.3$ gives contributions $2$, $0.6$, and $-0.6$, summing to $2.0$.

Although Eq. (6-8) remains linear in its unknown parameters $\{w_i,q_{ij}\}$, its parameter count grows quadratically: $L$ linear taps plus $L(L+1)/2$ upper-triangular quadratic coefficients. For $L=256$, the quadratic kernel alone requires $256\times 257/2=32896$ adaptive weights, sharply raising compute cost and double-talk overfitting risk; moreover, a quadratic kernel excited by a single sinusoid produces only DC and second harmonics, remaining powerless against the third harmonics dominating symmetric clipping (such as odd-symmetric $\tanh$ saturation above and Fig. 31; see [Stenger & Rabenstein, NSIP 1999](https://www.eurasip.org/Proceedings/Ext/NSIP99/Nsip99/papers/146.pdf)).

To sidestep the curse of dimensionality from cross-lag products, engineers mirror physical transducer ordering via **structured cascade models**. A memoryless nonlinearity followed by a linear path ($N\to L$) forms a **Hammerstein model** ("clip first at the amplifier/speaker, then reverberate in the room"). Conversely, linear dynamics followed by a memoryless nonlinearity ($L\to N$) forms a **Wiener model** ("reverberate first in the room, then saturate the microphone preamp"). Combining amplifier pre-filtering, nonlinear limiting, and room acoustics ($L\to N\to L$) forms a **Wiener–Hammerstein model**.

In the generalized Hammerstein (power-filter) model widely used in compact hands-free devices, $Q$ known memoryless nonlinear basis functions $\{\psi_q(\cdot)\}_{q=1}^{Q}$ first transform the playback reference $x[n]$, and each branch passes through its own $L$-tap causal linear path $h_q[\ell]$:

$$\begin{aligned}
\hat y[n]&=\sum_{q=1}^{Q}\sum_{\ell=0}^{L-1}
           h_q[\ell]\,\psi_q(x[n-\ell]).
\end{aligned}$$

When memoryless amplifier distortion $g(x)=\sum_{q=1}^{Q}c_q\psi_q(x)$ occurs entirely upstream of a single room impulse response $h[\ell]$, the equation collapses to the rank-$1$ special case $h_q[\ell]=c_q h[\ell]$ sharing one spatial profile; retaining independent $h_q[\ell]$ turns the task into a $Q$-channel multi-reference linear adaptive filtering problem with only $QL$ total parameters (e.g., $Q=3$ odd branches at $L=256$ require only $768$ taps versus $32896$ for second-order Volterra) that directly reuses the partitioned frequency-domain machinery of §6.2.

**Why choose orthogonal Legendre bases instead of raw monomial powers $\{x,x^2,x^3,\ldots\}$?** The bottleneck is **severe collinearity and ill-conditioning** across nonlinear branches. Assuming normalized amplitude $x\sim\mathcal U(-1,1)$, compare the two most common odd monomials $\psi_1(x)=x$ and $\psi_3(x)=x^3$ by hand: because $x$ and $x^3$ share identical sign everywhere on $[-1,1]$ and grow together near $\pm 1$, even moments $\mathbb{E}[x^{2k}]=1/(2k+1)$ (from $\frac{1}{2}\int_{-1}^{1}x^{2k}\,\mathrm{d}x$) give $\mathbb{E}[x^2]=1/3$, $\mathbb{E}[x^6]=1/7$, and cross-correlation $\mathbb{E}[x\cdot x^3]=\mathbb{E}[x^4]=1/5$. Their normalized correlation coefficient reaches

$$\begin{aligned}
\rho_{1,3}
&=\frac{\mathbb{E}[x^4]}
       {\sqrt{\mathbb{E}[x^2]\,\mathbb{E}[x^6]}}
 =\frac{1/5}{\sqrt{(1/3)(1/7)}}
 =\frac{\sqrt{21}}{5}\approx 0.9165.
\end{aligned}$$

Even after normalizing both branches to unit variance, their $2\times 2$ correlation matrix has condition number $(1+\rho_{1,3})/(1-\rho_{1,3})=(5+\sqrt{21})/(5-\sqrt{21})\approx 22.96$ (without variance scaling, entries $1/3,1/7$ and $1/5$ yield condition number $\approx 27.73$).

More generally, for odd powers $p,q\in\{1,3,5,\ldots\}$, the raw power-basis second-moment matrix $\mathbf R_{\mathrm{pow}}$ has entries $\mathbb{E}[x^{p+q}]=\frac{1}{p+q+1}$—an **odd-indexed Cauchy/Hilbert-type ill-conditioned submatrix**. Adding a fifth-order branch $x^5$ to form $\{x,x^3,x^5\}$ sends the unscaled condition number rising sharply from $27.73$ to **$849.58$**, and even unit-variance normalization leaves it at **$567.45$**, causing adaptive gradients to compete across harmonic branches and converge slowly (exact characteristic polynomials and coordinate decoupling are worked out in Exercise [E06-29](#e06-29)).

Switching to **orthogonal Legendre polynomials** on $[-1,1]$ (taking $P_1,P_3,P_5,\ldots$ for odd distortion and adding $P_2,P_4,\ldots$ for even distortion) strips away each higher power's built-in "linear shadow"—for instance, $P_3(x)=\frac{1}{2}(5x^3-3x)$ explicitly subtracts the linear projection embedded inside $x^3$, leaving pure cubic bending orthogonal to $x$:

$$\begin{aligned}
P_1(x)&=x,\qquad
P_2(x)=\frac{1}{2}(3x^2-1),\\
P_3(x)&=\frac{1}{2}(5x^3-3x),\qquad
P_5(x)=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}$$

They obey strict orthogonality $\int_{-1}^{1}P_p P_q\,\mathrm{d}x=\frac{2}{2q+1}\delta_{pq}$ on $[-1,1]$. Under $x\sim\mathcal U(-1,1)$, $\mathbb{E}[P_1(x)P_3(x)]=(5/2)(1/5)-(3/2)(1/3)=0$, diagonalizing the three-branch unscaled Gram matrix to $\operatorname{diag}(1/3,1/7,1/11)$ (condition number $3.67$), and scaling by $\sqrt{2q+1}$ turns it into the identity matrix.

Real speech has super-Gaussian amplitudes and temporal correlation, so Legendre bases are not strictly zero-correlated on live speech, yet they still slash multi-branch condition numbers (Kuech & Kellermann, *Signal Processing*, 2006). Implementations must enforce a strict **$|x|\le 1$ domain guard**: Legendre polynomials diverge rapidly outside $[-1,1]$ (e.g., $P_5(1.5)\approx 33.08$), requiring amplitude normalization or clamping before expansion.

For hardware with non-negligible pre-amplifier filtering, [Nollett & Jones (NSIP 1997)](https://www.iwaenc.org/proceedings/1997/nsip97/pdf/author/ns970521.pdf) evaluated an $L\to N\to L$ Wiener–Hammerstein cascade on a hard-clipping PC speaker with synthetic vowels: relative to a $230$-tap linear NLMS filter, a $30+200$-tap cascade raised steady-state $\mathrm{ERLE}$ from $11.1\ \mathrm{dB}$ to $19.5\ \mathrm{dB}$. Because that benchmark used synthetic vowels without reporting sampling rate, hardware selection must re-verify on target loudspeakers and live double-talk.

To avoid high-order polynomial overflow at the root, engineers also deploy **Spline Adaptive Filters (SAF)**—Wiener $L\to N$ in [Scarpiniti et al. (*Signal Processing*, 2013)](https://doi.org/10.1016/j.sigpro.2012.09.021) and Hammerstein $N\to L$ in their [2014 extension](https://www.sciencedirect.com/science/article/pii/S0165168414000371). To avoid colliding with near-end speech $s[n]$, projector $\mathbf C$, and Hammerstein branch count $Q$, we write the linear branch output as $z_{\mathrm{lin}}[n]$, the spline basis matrix as $\mathbf B_{\mathrm{sp}}$, and the total knot count as $N_q$.

The idea behind SAF is straightforward: cascade an $L$-tap linear FIR filter with a piecewise-cubic spline lookup table defined by $N_q$ control points $\vec q\in\mathbb{R}^{N_q}$. Picture the nonlinear curve as a flexible wire held by $N_q$ movable pins: each incoming sample falls into one local span and nudges only its $4$ nearest pins, smoothly fitting sharp clipping knees without disturbing distant regions or risking polynomial divergence. Gradients follow directly from the chain rule $\nabla_{\vec w}J=\frac{\partial J}{\partial\hat y}\frac{\partial\hat y}{\partial z_{\mathrm{lin}}}\nabla_{\vec w}z_{\mathrm{lin}}$.

In the Wiener $L\to N$ structure, the reference first passes through the linear FIR to produce $z_{\mathrm{lin}}[n]=\vec w^\top[n]\vec x[n]$. With uniform knot spacing $\Delta x>0$, $z_{\mathrm{lin}}[n]$ selects span index $i$ and normalized local coordinate $u\in[0,1)$ (satisfying $\partial u/\partial z_{\mathrm{lin}}=1/\Delta x$).

Write the cubic basis vector $\vec u=[u^3,u^2,u,1]^\top$, its derivative $\dot{\vec u}=[3u^2,2u,1,0]^\top$, and the $4$ active control points $\vec q_{i:i+3}=[q_i,q_{i+1},q_{i+2},q_{i+3}]^\top$. Taking instantaneous error $e[n]=d[n]-\hat y[n]$ and cost $J[n]=\frac{1}{2}e^2[n]$, apply the chain rule to derive both knot and linear-tap gradients:

$$\begin{aligned}
\hat y[n]&=\vec u^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3},\\
\frac{\partial\hat y[n]}{\partial\vec q_{i:i+3}}
&=\mathbf B_{\mathrm{sp}}^\top\vec u,\\
\frac{\partial\hat y[n]}{\partial z_{\mathrm{lin}}[n]}
&=\frac{1}{\Delta x}\,\dot{\vec u}^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3},\\
\nabla_{\vec q_{i:i+3}}J[n]
&=-e[n]\,\mathbf B_{\mathrm{sp}}^\top\vec u,\\
\nabla_{\vec w}J[n]
&=-e[n]\,\frac{\partial\hat y[n]}{\partial z_{\mathrm{lin}}[n]}\,\vec x[n]\\
&=-\frac{e[n]}{\Delta x}\bigl(\dot{\vec u}^\top
  \mathbf B_{\mathrm{sp}}\vec q_{i:i+3}\bigr)\vec x[n].
\end{aligned}$$

Read each symbol: $\mathbf B_{\mathrm{sp}}\in\mathbb{R}^{4\times 4}$ is the fixed dimensionless Catmull–Rom or uniform B-spline basis matrix, and $1/\Delta x$ converts the derivative with respect to local coordinate $u$ back into physical slope with respect to signal amplitude.

Stepping along both negative gradients yields the $O(L+4)$ dual-branch update: $\vec q_{i:i+3}[n+1]=\vec q_{i:i+3}[n]+\mu_q e[n]\mathbf B_{\mathrm{sp}}^\top\vec u$ and $\vec w[n+1]=\vec w[n]+\mu_w e[n]\frac{\dot{\vec u}^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3}}{\Delta x}\vec x[n]$.

Checking the identity-line initialization verifies this gradient structure: take the Catmull–Rom basis matrix with control points $\vec q_{i:i+3}=[-1,0,1,2]^\top\Delta x$:

$$\mathbf B_{\mathrm{sp}}\vec q_{i:i+3}
=\frac{1}{2}\begin{bmatrix}
-1&3&-3&1\\
2&-5&4&-1\\
-1&0&1&0\\
0&2&0&0
\end{bmatrix}
\begin{bmatrix}-1\\0\\1\\2\end{bmatrix}\Delta x
=\begin{bmatrix}0\\0\\\Delta x\\0\end{bmatrix}.$$

Thus for every $u\in[0,1)$, $\hat y=\Delta x\cdot u$ and the slope is $\frac{\partial\hat y}{\partial z_{\mathrm{lin}}}=\frac{1}{\Delta x}(1\cdot\Delta x)=1$, collapsing the chain-rule gradient identically to standard linear LMS.

Two failure boundaries apply: in the Hammerstein ($N\to L$) topology, a trailing FIR follows the spline, so the control-point gradient must sum FIR-weighted historical spline contributions; moreover, the linear FIR and spline LUT share an overall scale ambiguity (scaling $\vec w$ by $c$ and knots by $1/c$ leaves output unchanged), so implementations typically fix $w_0=1$ or constrain $\|\vec w\|_2$.

The table below compares five explicit nonlinear AEC families across structure, per-sample compute, and engineering boundaries:

| Nonlinear Model | Expansion Structure & Key Reference | Per-Sample Parameter / Compute Scale | Core Strengths & Operating Boundaries |
|---|---|---|---|
| Second-order Volterra | Linear convolution plus all upper-triangular cross-lag products (Stenger & Rabenstein, 1999) | $\approx O(L^2)$ | Captures cross-lag memory nonlinearity, but parameter count explodes and odd-symmetric third harmonics are missed |
| Orthogonal Legendre Hammerstein | Memoryless $\{P_1,P_3,P_5\}$ expansion feeding per-branch FIRs (Kuech & Kellermann, 2006) | $O(QL)$ | Slashes Hilbert condition numbers and reuses PBFDAF directly; input must be clamped within $[-1,1]$ |
| Trigonometric Functional Link (FLAF / FLANN) | Bounded $\{\sin(\pi k x),\cos(\pi k x)\}$ expansion (Comminiello et al., 2013/2015) | $O(QL)$ | Basis functions are intrinsically bounded without overflow; suited to wide dynamic-range swings |
| Spline Adaptive Filter (SAF) | Linear FIR cascaded with piecewise-cubic spline LUT (Scarpiniti et al., 2013/2014) | $O(L+4)$ | Updates only 4 local knots per sample to fit sharp clipping knees smoothly; single block lacks cross-lag memory |
| Wiener–Hammerstein | Three-stage $L\to N\to L$ cascade (Nollett & Jones, 1997) | $O(L_1+L_2)$ | Models both pre-amp filtering and room propagation, but joint gradients face stronger local-minimum risk |

In practice, when loudspeaker distortion is smooth symmetric soft saturation with bounded input levels, orthogonal Legendre Hammerstein integrates cleanly with PBFDAF; when sharp hard clipping dominates under tight compute budgets, SAF's $O(L+4)$ local update excels; more complex electromechanical nonlinearities are typically addressed jointly with the hybrid neural post-filters of §6.5.2.

#### Smart PA Loudspeaker Protection and Shifting the Reference Tap-Off Downstream

Beyond mechanical transducer distortion, modern smartphones, smart speakers, and portable conference terminals almost universally embed **Smart Power Amplifier (Smart PA) protection algorithms**, forming another major hidden trigger for linear AEC divergence at high volume:

- **Excursion and thermal protection limiters**: A Smart PA continuously monitors output terminal voltage and current (IV-sense) to estimate instantaneous diaphragm excursion and voice-coil temperature in real time. Whenever heavy bass transients or sustained loud playback approach maximum mechanical excursion ($X_{\max}$) or thermal limits, the protection loop dynamically engages **time-varying high-pass cutoff shifts**, **multiband dynamic compression**, and **soft/hard peak limiting**.

    If the AEC reference is tapped *upstream* of the Smart PA protection DSP (such as at the host mixer output), all of these level- and temperature-dependent time-varying filters and limiters land on the unknown echo-path side, depressing linear $\mathrm{ERLE}$ and repeatedly shocking the adaptive weights into divergence on loud transients;

- **Moving the reference tap-off downstream of protection or using IV-sense electrical loopback**: Two direct hardware/firmware remedies tackle this at the source. First, relocate the digital reference loopback to the latest synchronous digital node *downstream* of Smart PA excursion/thermal limiting (the T4/T5 late-reference rule in §6.8.1), absorbing time-varying gain and clipping waveforms straight into the known reference.

    Second, feed back the Smart PA's existing **IV-sense ADC channel** capturing speaker-terminal voltage or voice-coil current as the AEC reference (see [Shah et al., *IEEE/ACM TASLP*, 2015](https://doi.org/10.1109/TASLP.2015.2425955)), absorbing both digital limiting and analog amplifier clipping into the known reference (mechanical surround nonlinearity and enclosure resonances downstream of electromechanical transduction still remain on the acoustic side);

- **Mechanical vibration reference**: Mounting an accelerometer on the speaker basket or enclosure captures structural vibration directly, at the cost of an extra sensor, synchronized capture, and sensor noise floor.

In hardware–software co-design, post-protection late reference tap-offs, orthogonal-basis explicit nonlinear cancellation, and the frequency-domain/learning-based residual suppression of §6.5 are layered according to BOM and compute budgets; acceptance testing must always log the linear canceller output and post-suppressor output separately.

![Figure 147: Amplifier static clipping curve, odd-harmonic linear AEC wall, and pre- vs. post-PA IV-sense reference tap ERLE comparison](../figures_en/fig147_amp_clipping_smartpa_tap.png)

Figure 147 pulls together the nonlinear mechanism and hardware tap-off boundary across three visual views:

- **Static clipping curve**: The top-left panel contrasts ideal linearity, soft clipping ($\tanh$), and hard clipping ($\pm 0.8$), highlighting the saturation knee where high drive levels flatten waveform peaks;
- **Odd-harmonic spectral wall**: The top-right panel compares the linear fundamental against the hard-clipped spectrum; odd harmonics spawned by saturation lie outside any linear FIR span and form a hard linear-AEC floor. In clip 4 of the §6.1 real double-talk clinic (amplifier clipping), the same linear NLMS drops from $9.23\ \mathrm{dB}$ down to $4.58\ \mathrm{dB}$ pre-double-talk ERLE, leaking gritty harmonic echo through pauses;
- **Pre-PA vs. post-PA IV-sense tap-off and ERLE ceiling**: The lower half contrasts Tap A (pre-PA digital reference) with Tap B (post-PA IV-sense reference) alongside measured linear ERLE ceilings across PA drive levels—moving the reference downstream of the amplifier absorbs digital limiting and PA clipping into the known input, lifting the high-volume linear ERLE ceiling sharply.

When hardware layout or BOM constraints prevent moving the reference tap-off downstream of the amplifier, pair the linear filter with the explicit orthogonal-basis Hammerstein branches introduced above to compensate dominant odd-order distortion.

<a name="sec-6-4"></a>

### 6.4 Delay Alignment, Double-Talk Detection, and Adaptation Control

Before tackling double-talk protection, an even earlier prerequisite must hold: **are the playback reference $x[n]$ and the microphone's true echo $y[n]$ aligned within the causal filter's tap window?** Operating-system playback buffers, sound-card capture buffers, and acoustic time-of-flight combine to create a bulk pure delay $D$.

**Hard geometric coverage requirement.** Suppose the pure fixed delay from reference to microphone is $D$ samples, followed by a nonzero reverberation tail spanning relative lags $0$ through $R$. Without pre-alignment, a length-$L$ causal FIR filter requires $L\ge D+R+1$ to span every nonzero tap; pre-delaying the reference by $D$ samples into $x_a[n]=x[n-D]$ reduces the requirement to $L\ge R+1$, dedicating all taps to modeling reverberation.

Conversely, a causal filter can only copy past playback and cannot predict the future. If scheduling errors or over-compensation make the reference reach the AEC *later* than the true echo (residual lag $r<0$, in the non-causal region), extending the causal FIR to ten thousand taps still cannot read future samples not yet delivered. The sole fix is reducing delay in the reference buffer or capture pipeline (see Exercise [E06-14](#e06-14)).

During long-call diagnostics, also distinguish three distinct delay anomalies: fixed pipeline offset shifts the correlation peak by a constant amount; Sample Rate Offset (SRO) between independent oscillators makes delay ramp linearly over time (phase breakdown quantified in Exercise [E06-15](#e06-15) and §6.9.3); and Bluetooth reconnects, sound-card underruns, or route switches produce abrupt step jumps in delay. These three respectively demand initial buffer alignment, asynchronous Sample Rate Conversion (SRC) tracking, and jump re-search.

**Practical delay estimation: decimated matched filtering and lag-histogram aggregation.** The crudest delay estimator searches for the maximum signed cross-correlation between reference and microphone, yet colored speech's wide autocorrelation lobe and signed multipath reflections easily push the highest positive peak away from the impulse-response onset (and fail outright on polarity-inverted paths; see Exercise [E06-07](#e06-07)).

Even whitened Generalized Cross-Correlation (GCC-PHAT) suffers frame-to-frame false-peak jumps during heavy double-talk or periodic music. Industrial engines—exemplified by [WebRTC AEC3](https://webrtc.googlesource.com/src/+/refs/heads/main/modules/audio_processing/aec3/) (file-level C++ walkthrough in the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec))—therefore deploy a three-stage interference-resistant pipeline:

1. **Decimation for dimensionality reduction**: Low-pass filter and decimate both far-end reference and microphone signals by a factor $M_{\mathrm{dec}}$ (e.g., from $16\ \mathrm{kHz}$ down to $2\ \mathrm{kHz}$ or $4\ \mathrm{kHz}$, $M_{\mathrm{dec}}=8$ or $4$), shortening a several-hundred-millisecond search span by $M_{\mathrm{dec}}\times$ and compressing MAC load by roughly $M_{\mathrm{dec}}^2\times$;
2. **Parallel multi-window short NLMS matched filters**: At the decimated rate, tile multiple short time-domain NLMS matched filters across contiguous lag windows spanning the search range (e.g., $0$–$500\ \mathrm{ms}$). Update each short filter only when far-end energy exceeds an activity threshold, and score each lag window's confidence by its normalized prediction-error energy ratio $\eta_j=E_{e,j}/E_d$—because adaptive short FIRs fit local acoustic impulses, they handle inverted polarity and multipath reflections naturally;
3. **Lag-histogram aggregator and gated commit**: Each frame casts a vote into a sliding temporal histogram only if the winning lag window's error drop beats a confidence threshold; only when the histogram mode accumulates sufficient consecutive support and departs from the active offset beyond a hysteresis margin does the engine update the circular reference buffer's read offset while preserving causal headroom (preventing the leading peak from clipping into negative lag). This effectively filters out transient double-talk and room knocks.

Once macroscopic delay alignment is locked in, whenever the local talker speaks simultaneously with far-end playback (double-talk), the a priori residual $e[n]=d[n]-\hat y[n]$ mixes path-mismatch echo with strong near-end speech $s[n]$. The adaptive filter is "color-blind" to talker identity: it sees only one residual number and cannot tell whether a sudden spike comes from a moved coffee cup or from local speech.

Left unguarded, it mistakes local speech for an abrupt room-path change and twists its weights toward $s[n]$, wrecking the converged path. **Double-Talk Detection (DTD)** monitors for double-talk in real time to shrink step size or freeze updates: an overly sensitive threshold mistakes echo-path changes for double-talk and locks the filter; a sluggish one misses double-talk onsets, corrupting coefficients and clipping near-end speech.

Theoretically, distinguish **"instantaneous drift during a single online update"** from **"statistical unbiasedness of the population MMSE solution."** Under the noiseless linear model $d[n]=\vec x^\top[n]\vec h+s[n]$, provided the reference second-moment matrix $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$ is invertible and near-end speech is orthogonal to the entire reference regression vector ($\mathbb{E}[\vec x[n]s[n]]=\vec 0$), the unique minimizer of the population MSE $\min_{\vec w}\mathbb{E}[(d[n]-\vec x^\top[n]\vec w)^2]$ still equals the true path $\vec h$ exactly (for zero-mean signals, uncorrelatedness suffices; with nonzero DC means, zero covariance alone does not).

Yet online algorithms observe only finite-sample instantaneous gradients $e[n]\vec x[n]$, where strong near-end speech $s[n]$ inflates gradient variance by tens to hundreds of times and causes violent weight excursions at finite step sizes. Conversely, if any correlation exists between near-end and reference ($\mathbb{E}[\vec x[n]s[n]]\neq\vec 0$), even the population normal equation becomes biased and absorbs correlated near-end energy into the taps (foundation in [Benesty & Gänsler, IWAENC 2001](https://www.iwaenc.org/proceedings/2001/main/data/benesty.pdf); batch orthogonality vs. online drift in [E06-11](#e06-11); normalization bias in [E06-19](#e06-19)).

**Common DTD families** (NCC = normalized cross-correlation):

1. **Geigel amplitude comparison**: Let $x_a[n]$ be the bulk-delay-aligned reference entering the length-$L$ adaptive filter. First verify that the sliding-window peak $M[n]=\max_{0\le\ell<L}|x_a[n-\ell]|$ exceeds a reference-activity threshold $T_x>0$; only when $M[n]>T_x$ evaluate the ratio $\xi[n]=|d[n]|/M[n]$ and flag double-talk if $\xi[n]>T$. When $M[n]=0$, division must be skipped, and silent frames cannot serve as double-talk evidence. Abbreviating $M$ and $\xi$ at active instant $n$:

    $$\begin{aligned}
    M&=\max_{0\le\ell<L}|x_a[n-\ell]|,\\
    \xi&=\frac{|d[n]|}{M}.
    \end{aligned}\tag{6-9}$$

    The textbook threshold $T=0.5$ originated in telephone-network line echo cancellers assuming that a 2-to-4-wire hybrid guarantees at least $6\ \mathrm{dB}$ of echo return loss ($20\log_{10}(1/0.5)\approx 6.02\ \mathrm{dB}$)—not a universal acoustic constant.

    In reverberant hands-free rooms, constructive summation of multiple reflections easily pushes single-talk echo peaks past $0.5\times$ or even $1\times$ the reference peak—for example, $h=[0.4,0.4]$ with reference window $[1,1]$ and $s[n]=0$ yields pure echo $d[n]=0.8$, $M=1$, and $\xi=0.8>0.5$, triggering false double-talk freezes; conversely, strong acoustic isolation hides soft near-end barge-in. Hence Geigel's detector ([Duttweiler, *IEEE TCOM*, 1978](https://doi.org/10.1109/TCOM.1978.1094133)) suits only coarse screening rather than standalone acoustic gating;

2. **Vector Benesty NCC and its practical recursive form** ([Benesty, Morgan & Cho, *IEEE TSAP*, 2000](https://doi.org/10.1109/89.824701); [Benesty & Gänsler, IWAENC 2001](https://www.iwaenc.org/proceedings/2001/main/data/benesty.pdf)): Rather than correlating $\vec x[n]$ with residual $e[n]$—which fails as a double-talk detector once converged because $\mathbb{E}[\vec x[n]e[n]]\approx\vec 0$ during both STFE and uncorrelated double-talk (rising only on path mismatch)—this method constructs a second-order normalized statistic between the reference vector $\vec x[n]$ and the **microphone observation $d[n]$**.

    The design motivation unfolds in three steps: target the pure-echo share $\sigma_y^2/\sigma_d^2$, use the Wiener equation $\vec r_{xd}=\mathbf R_{xx}\vec h$ to recover unobserved $\sigma_y^2$, and borrow the already-maintained filter $\hat{\vec w}[n]$ to avoid matrix inversion. Under zero-mean $d[n]=\vec h^\top\vec x[n]+s[n]$ ($\vec h\neq\vec 0$, $s[n]\perp\vec x[n]$), let $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$, $\vec r_{xd}=\mathbf R_{xx}\vec h$, and $\sigma_d^2=\sigma_y^2+\sigma_s^2$ with $\sigma_y^2=\vec h^\top\mathbf R_{xx}\vec h$.

    Forming the whitened quadratic form $\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}=(\mathbf R_{xx}\vec h)^\top\mathbf R_{xx}^{-1}(\mathbf R_{xx}\vec h)=\sigma_y^2$ recovers unknown echo power exactly; dividing by $\sigma_d^2$ and taking the square root yields the ideal vector Benesty NCC:

    $$\begin{aligned}
    \nu&=\sqrt{\frac{\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}}
                    {\sigma_d^2}}
        =\sqrt{\frac{\sigma_y^2}{\sigma_y^2+\sigma_s^2}}.
    \end{aligned}$$

    Regardless of path length, tap delays, or gain, noiseless STFE ($\sigma_s^2=0$) gives $\nu=1$ identically, while active near-end speech ($\sigma_s^2>0$) pulls $\nu$ strictly into $(0,1)$ (for $L=1$, this reduces to $|\rho_{xd}|=|h|\sigma_x/\sqrt{h^2\sigma_x^2+\sigma_s^2}$, e.g., $\nu\approx 0.707$ for $h=0.5,\sigma_x^2=1,\sigma_s^2=0.25$).

    Because inverting $\mathbf R_{xx}$ online costs $O(L^3)$, Benesty et al. cleverly borrow the converged adaptive weights $\hat{\vec w}[n]\approx\mathbf R_{xx}^{-1}\vec r_{xd}$ already maintained by AEC—reducing matrix inversion to one $O(L)$ dot product at zero inversion cost—and apply smoothing $\lambda_{\mathrm{dtd}}\in(0,1)$ with clipping protection:

    $$\begin{aligned}
    \hat{\vec r}_{xd}[n]&=\lambda_{\mathrm{dtd}}\hat{\vec r}_{xd}[n-1]
                         +(1-\lambda_{\mathrm{dtd}})\,\vec x[n]d[n],\\
    \hat\sigma_d^2[n]&=\lambda_{\mathrm{dtd}}\hat\sigma_d^2[n-1]
                       +(1-\lambda_{\mathrm{dtd}})\,d^2[n],\\
    \hat\nu^2[n]&=\frac{\hat{\vec r}_{xd}^\top[n]\,\hat{\vec w}[n]}
                       {\hat\sigma_d^2[n]+\varepsilon_d},\\
    \tilde\nu[n]&=\sqrt{\operatorname{clip}\bigl(\hat\nu^2[n],\,0,\,1\bigr)}.
    \end{aligned}\tag{6-10}$$

    Observe why the `clip` guard in line 4 of Eq. (6-10) is essential: $\hat{\vec r}_{xd}^\top\hat{\vec w}$ approximates the nonnegative quadratic form $\sigma_y^2\in[0,\sigma_d^2]$ only once $\hat{\vec w}[n]$ is close to the Wiener solution $\mathbf R_{xx}^{-1}\vec r_{xd}$. During cold start, short smoothing windows, or a polarity flip, $\hat\nu^2[n]$ can exceed $1$ or turn negative.

    A one-tap ($L=1$) counterexample makes this concrete: under unit-variance $x[n]\in\{\pm 1\}$, suppose the path flips from $h_{\mathrm{old}}=+0.8$ (converged $\hat w=+0.8$) to $h_{\mathrm{new}}=-0.8$ and the correlator tracks first to $\hat r_{xd}=-0.8$, $\hat\sigma_d^2=0.64$. Then $\hat r_{xd}\hat w=-0.64<0$, yielding $\hat\nu^2\approx -1.0$: without `clip(0, 1)`, the square root produces `NaN`. Pair clamping with energy gating, cold-start grace windows, and hangover counters to prevent lockups;

3. **Frequency-domain NCC** (Gänsler & Benesty, *Signal Processing*, 2001): Moves vector cross-correlation into per-bin or subband smoothed estimates, directly reusing existing PBFDAF reference and microphone spectra without large time-domain matrices;
4. **Coherence methods**: Estimate the short-time Magnitude-Squared Coherence (MSC) between microphone observation $d$ and reference $x$ at each bin $(k,m)$, $\gamma_{xd}^2(k,m)=\frac{|\hat\Phi_{xd}(k,m)|^2}{\hat\Phi_{xx}(k,m)\hat\Phi_{dd}(k,m)}\in[0,1]$ (where $\hat\Phi_{xd}$ is the recursively smoothed cross-PSD and $\hat\Phi_{xx},\hat\Phi_{dd}$ are the corresponding auto-PSDs), and aggregate across speech bands—physically akin to frequency-domain NCC, approaching $1$ on linear single-talk echo and dropping sharply during double-talk or strong noise;
5. **Dual-filter (foreground/shadow filter) architecture**: A foreground main filter adapts conservatively to emit stable residuals, while a background shadow filter adapts aggressively with a larger step size to track new paths. One teaching policy copies shadow weights to the foreground after sustained lower single-talk residual and sufficient reference coherence. [E06-30](#e06-30), Part 3, works through three windows of this policy. §6.8.2 describes residual selection and filter reset in WebRTC AEC3.

**From binary hard freezing to continuous soft step sizes.** Binary freezing acts as an all-or-nothing $0/1$ switch where slight detection lag causes abrupt transients. Starting from minimizing posterior coefficient mismatch, Mäder, Puder & Schmidt (*Signal Processing*, 2000) derived an optimal continuous step-size factor $\alpha(k,m)\in[0,1]$ scaled smoothly by each band's ratio of residual mismatch echo power to near-end-plus-noise power—the same soft-gating principle developed later in advanced frequency-domain Kalman filtering.

![Figure 26: Delay alignment and double-talk freezing](../figures_en/fig26_aec_delay_dtd.png)

Unpack each panel of the alignment and double-talk simulation in Figure 26:

- **Figure 26(a)**: Plots lag index (samples) against the **normalized signed sample cross-correlation** over the first $4000$ samples of reference and microphone signals. The true simulated pure propagation delay is $300$ samples (vertical dashed marker), accompanied by a dominant negative peak of $-1.00$ near lag $306$, whereas the highest *positive* correlation peak is pushed out to roughly lag $331$ by the colored reference's broad autocorrelation lobe and signed multipath reflections—searching only for the largest positive peak introduces clear delay error (see the polarity-inverted impulse counterexample in Exercise [E06-07](#e06-07));
- **Figure 26(b)**: Compares far-end single-talk $\mathrm{ERLE}$ of a $128$-tap NLMS filter with true $300$-sample delay compensation versus no compensation: because the $300$-sample bulk delay far exceeds the $128$-tap span, the unaligned branch barely cancels anything ($\approx 2\ \mathrm{dB}$), whereas pre-alignment lets all $128$ taps fit the multipath impulse response, lifting $\mathrm{ERLE}$ to roughly $28\ \mathrm{dB}$;
- **Figure 26(c)**: Injects a white Gaussian synthetic near-end burst after convergence and contrasts "freezing weights during double-talk" against "continuing adaptation during double-talk": the unfrozen branch absorbs near-end energy into its taps, leaving pronounced residual echo rebound and slow reconvergence once far-end single-talk resumes.

<a name="sec-6-4-1"></a>

#### 6.4.1 Four-State Experiment for Automatic Double-Talk Detection

Figure 26(c) used an oracle ground-truth mask for freezing; evaluating a genuine automatic DTD requires feeding the detector **only** aligned reference $x[n]$ and microphone observation $d[n]$ while isolating true source-activity labels strictly on the scoring side. This book's [double-talk activity module](../codes/chapters/ch06/core/double_talk.py) partitions $x[n]$ and $d[n]$ into non-overlapping $B=160$-sample frames ($10\ \mathrm{ms}$ at $16\ \mathrm{kHz}$), checks mean-removed RMS activity on each stream, and emits four operational labels via the decision table below:

| Reference Active | Microphone Active | Correlation Condition | Baseline Decision |
|---|---|---|---|
| No | No | Ratio not evaluated | Silence |
| No | Yes | Double-talk ratio not evaluated | Single-talk near-end |
| Yes | No | Correlation not required | Single-talk far-end |
| Yes | Yes | Absolute NCC $\ge$ threshold | Single-talk far-end |
| Yes | Yes | Absolute NCC $<$ threshold | Double-talk |

Pay special attention to the boundary semantics of rows 2 and 3. Row 3 ("reference active, microphone below threshold") captures very low playback volume or strong physical isolation, classifying it as "single-talk far-end" rather than global silence.

Row 2 ("current-frame reference inactive, microphone active") reflects only the instantaneous amplitude comparison within the **current $10\ \mathrm{ms}$ window**. Right after far-end playback stops, earlier sound still arrives via delayed room taps as a "pure echo tail": on a $100\ \mathrm{ms}$ tail, all ten $10\ \mathrm{ms}$ frames trigger "Near-end only" despite zero local speech. Flushing the FIR history buffer or bypassing linear subtraction when the current reference hits zero leaks that entire tail straight back to the far end ([E06-27](#e06-27) and [E06-28](#e06-28)).

On frames where both reference and microphone are active, write mean-removed samples as $\tilde x_b=x_b-\bar x$ and $\tilde d_b=d_b-\bar d$ ($b=0,\ldots,B-1$); the instructional baseline evaluates zero-lag scalar absolute normalized cross-correlation $c_{xd}$:

$$\begin{aligned}
P_x&=\sum_{b=0}^{B-1}\tilde x_b^2,\\
P_d&=\sum_{b=0}^{B-1}\tilde d_b^2,\\
c_{xd}&=\frac{\left|\sum_{b=0}^{B-1}\tilde x_b\tilde d_b\right|}
             {\sqrt{P_x P_d}}.
\end{aligned}\tag{6-11}$$

Equation (6-11) is evaluated only when $P_x P_d>0$, and taking the absolute value ensures an inverted single-tap echo $d_b=-h_0 x_b$ still yields $c_{xd}=1$. Comparing Eq. (6-11) with the **full vector Benesty NCC** above exposes this scalar baseline's limitation: Eq. (6-11) accumulates only the zero-lag inner product $\sum_b\tilde x_b\tilde d_b$ without pooling echo energy across delayed taps $\ell\ge 1$, so whenever the dominant echo tap sits at a nonzero lag, scalar $c_{xd}$ collapses.

The runnable [double-talk detection demo](../codes/chapters/ch06/aec_dtd_demo.py) verifies both sides: at $16\ \mathrm{kHz}$ using a fixed deterministic random seed (see the companion script) to generate independent Gaussian sequences and a zero-lag-dominant two-tap path $h=[0.6,0.25]$, concatenating five $20$-frame stages—silence, STFE, STNE, double-talk, and far-end recovery ($100$ frames total; reference and near-end amplitude scales $0.3$ and $0.22$; mean-removed RMS threshold $0.02$; $c_{xd}$ threshold $0.85$)—yields the confusion matrix:

| Ground-Truth State | Pred. Silence | Pred. STFE | Pred. STNE | Pred. Double-Talk |
|---|---:|---:|---:|---:|
| Silence | 20 | 0 | 0 | 0 |
| STFE (incl. recovery) | 0 | 40 | 0 | 0 |
| STNE | 0 | 0 | 20 | 0 |
| Double-talk | 0 | 0 | 0 | 20 |

On this zero-lag-dominant path, all $100$ frames fall on the diagonal; expanding each frame decision into a $160$-sample freeze control (requiring full $10\ \mathrm{ms}$ frame buffering, i.e., non-zero-look-ahead causality) lowers known-echo-component residual RMS during double-talk from $0.1492$ (unfrozen) to $0.0812$.

Conversely, keeping pure STFE (near-end strictly zero) while shifting dominance to the delayed tap via $h=[0.1,0.75]$ causes the exact same zero-lag detector to misclassify $100\%$ of $20$ pure-echo frames as double-talk, with mean frame $c_{xd}$ plunging to $\approx 0.1105$ (theoretical value $0.1/\sqrt{0.1^2+0.75^2}\approx 0.132$)—demonstrating why industrial double-talk control must pool across taps (vector/frequency-domain NCC) and bands while integrating path-change monitoring.

**Learning-based step-size control.** Beyond analytical statistics, lightweight neural networks can predict frame-and-bin step sizes directly from reference, microphone, and innovation spectra. For example, Deep Variable Step-Size (DVSS; [Ivry et al., ICASSP 2022](https://israelcohen.com/wp-content/uploads/2022/04/Deep_Adaptation_Control_for_Acoustic_Echo_Cancellation.pdf)) was evaluated under its §4.1–§4.3 and Table 4 protocol: $16\ \mathrm{kHz}$ audio, $150\ \mathrm{ms}$ paths, $100\ \mathrm{h}$ of synthetic and real recordings split $80/10/10\ \mathrm{h}$, random echo-path jumps every $4.5$–$5.5\ \mathrm{s}$, and $8\ \mathrm{ms}$ step-size updates, defining reconvergence success as normalized path mismatch dropping below $-10\ \mathrm{dB}$ and holding until the next change.

Under that protocol, DVSS shortened mean reconvergence time after path jumps from $7.9\ \mathrm{s}$ for a tiny fixed-step NLMS baseline ($\mu=3\times 10^{-5}$, without classical DTD) to $3.4\ \mathrm{s}$, raising reconvergence success rate from $58\%$ to $95\%$. When citing such studies, distinguish "path-change reconvergence rate" from "double-talk classification recall," and benchmark engineering candidates fairly against "linear filtering + dual-filter or Kalman gating" on target hardware.

<a name="sec-6-5"></a>

### 6.5 Residual Echo Suppression (RES/CNG) and Learning-Based Hybrid AEC

Even an optimally tuned linear adaptive filter leaves audible residual echo due to loudspeaker nonlinear harmonics (§6.3), late reverberation tails extending beyond $L$ taps, and path-change transients. Modern full-duplex AEC therefore routinely cascades **Residual Echo Suppression (RES; also termed Nonlinear Processing, NLP, in industry)**, **Comfort Noise Generation (CNG)**, or a **learning-based hybrid network** downstream of the linear subtractor.

<a name="sec-6-5-1"></a>

#### 6.5.1 Frequency-Domain Residual Echo Suppression (RES) and Comfort Noise Generation (CNG)

At frequency-domain block or STFT time–frequency tile $(k,m)$, decompose the linear AEC's a priori residual spectrum into near-end speech, residual echo, and ambient noise: $E(k,m)=S(k,m)+E_{\mathrm{res}}(k,m)+V(k,m)$. Following §5.7 and [Appendix A](16_appendix-symbols-math.md), denote nonnegative real power spectral densities (PSDs) by $\hat\Phi$, so short-time uncorrelated components obey $\hat\Phi_{ee}(k,m)=\hat\Phi_{ss}(k,m)+\hat\Phi_{e_{\mathrm{res}}}(k,m)+\hat\Phi_{vv}(k,m)$.

Along the core Track-1 pipeline, the residual-echo PSD $\hat\Phi_{e_{\mathrm{res}}}(k,m)$ is estimated online from magnitude-squared coherence $\gamma_{\hat y e}^2$ between the linear replica $\hat Y$ and residual $E$, or by scaling replica power with online $\widehat{\mathrm{ERLE}}_{\mathrm{lin}}(k,m)$:

$$\begin{aligned}
\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{coh/ERLE}}(k,m)
&=\gamma_{\hat y e}^2(k,m)\,\hat\Phi_{ee}(k,m)
 \quad\text{or}\quad
 \frac{|\hat Y(k,m)|^2}{\widehat{\mathrm{ERLE}}(k,m)}.
\end{aligned}$$

Production engines such as WebRTC AEC3 layer an exponential late-reverberation tail model and saturation headroom atop this estimate (§6.8.2). Readers who later study state-space frequency-domain Kalman filtering in §6.6.5 ([Enzner & Vary, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013)) can also plug in its prior path-error variance $P_{p,m}^-(k)$ directly via $\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{FDKF}}(k,m)=\frac{N}{2N}\sum_{p=0}^{P-1}|X_{m-p}(k)|^2 P_{p,m}^-(k)$ (skip this formula on a Track-1 first pass and revisit after §6.6.5).

When applying the ratio $|\hat Y(k,m)|^2/\widehat{\mathrm{ERLE}}(k,m)$, watch the dimensional boundary: the denominator must be the **linear power ratio** $\widehat{\mathrm{ERLE}}_{\mathrm{lin}}=10^{\widehat{\mathrm{ERLE}}_{\mathrm{dB}}/10}\ge 1$, not the decibel value itself. Plugging $20\ \mathrm{dB}$ directly into the denominator instead of $100$ overestimates residual echo power by $5\times$ ($+7\ \mathrm{dB}$) and over-suppresses near-end speech; also enforce a positive lower floor (such as $\ge 1$) to prevent near-zero division during startup.

Following the classical frequency-domain Wiener post-filtering framework (Gustafsson, Martin & Vary, *IEEE TSAP*, 1998; [Enzner & Vary, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013); Hänsler & Schmidt, 2004), form the real residual-suppression gain $G_{\mathrm{RES}}(k,m)$ with oversubtraction factor $\alpha\ge 1$ and minimum gain floor $G_{\min}\in(0,1)$, and replenish attenuated room ambience during deep far-end single-talk suppression via **Comfort Noise Generation (CNG)**:

$$\begin{aligned}
G_{\mathrm{RES}}(k,m)
&=\max\!\left(G_{\min},\;
  1-\alpha\frac{\hat\Phi_{e_{\mathrm{res}}}(k,m)}
               {\hat\Phi_{ee}(k,m)}\right),\\
\hat S_{\mathrm{out}}(k,m)
&=G_{\mathrm{RES}}(k,m)\,E(k,m)\\
&\quad+\sqrt{\max\!\bigl(0,\,1-G_{\mathrm{RES}}^2(k,m)\bigr)\,
             \hat\Phi_{vv}(k,m)}\,U(k,m).
\end{aligned}\tag{6-12}$$

In Eq. (6-12), $\hat\Phi_{vv}(k,m)$ is the smoothed ambient-noise PSD from silence frames, and $U(k,m)$ is a zero-mean, unit-power, conjugate-symmetric random-phase spectrum used to synthesize shaped comfort noise. The power ratio requires $\hat\Phi_{ee}>0$; at zero total power, bypass the tile and freeze related statistics rather than dividing by an artificial floor.

Unpack the three physical layers of Eq. (6-12):

- **Equivalence to a priori SER Wiener gain**: When ambient noise is negligible ($\hat\Phi_{vv}=0$) and oversubtraction is unity ($\alpha=1$), with an inactive gain floor and positive total-power denominator, defining the local a priori signal-to-residual-echo ratio $\xi_{\mathrm{RES}}(k,m)=\hat\Phi_{ss}(k,m)/\hat\Phi_{e_{\mathrm{res}}}(k,m)$ reduces line 1 identically to the classical Wiener gain $G_{\mathrm{Wiener}}(k,m)=\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}}=\frac{\xi_{\mathrm{RES}}}{1+\xi_{\mathrm{RES}}}$. Raising $\alpha>1$ (e.g., $1.2$–$2.0$) strengthens suppression when $\hat\Phi_{e_{\mathrm{res}}}$ is conservative, while enforcing a floor $G_{\min}$ (e.g., $-15$ to $-25\ \mathrm{dB}$) prevents gain drops to zero that cause harsh musical noise;
- **Echo-only RES vs. joint echo-plus-noise Wiener gain**: With nonzero ambient noise $\hat\Phi_{vv}>0$ and $\alpha=1$, the unclamped gain of Eq. (6-12) equals $1-\frac{\hat\Phi_{e_{\mathrm{res}}}}{\hat\Phi_{ee}}=\frac{\hat\Phi_{ss}+\hat\Phi_{vv}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}}$, targeting residual echo alone while passing both near-end speech and ambient noise. If ambient noise is also subtracted (replacing the numerator by $\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}$), the formula becomes the **joint echo-and-noise Wiener gain** $\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}}$ (see Exercise [E06-32](#e06-32) for joint Wiener suppression and CNG level matching);
- **Conditional CNG power balance**: In line 2 of Eq. (6-12), $\hat\Phi_{vv}(k,m)$ is the ambient-noise PSD estimate recursively smoothed during speech- and echo-free silence frames. Generate a fresh zero-mean, unit-power random-phase spectrum $U(k,m)$, independent of the current noise, gain, and noise-PSD estimate, with conjugate symmetry across frequency bins so the inverse transform is real.

    During far-end single-talk, condition on the tile's gain $G=G_{\mathrm{RES}}$ and noise statistics. If $\mathbb{E}[|V|^2\mid G,\hat\Phi_{vv}]=\hat\Phi_{vv}$, conditional output noise power equals $G^2\hat\Phi_{vv}+(1-G^2)\hat\Phi_{vv}=\hat\Phi_{vv}$. Why $\sqrt{1-G^2}$ instead of $1-G$? Independent noise streams add in **power (squares)**, not amplitude: plug in $G=0.6$—surviving ambience keeps $0.6^2=0.36$ of power, so CNG must supply $0.64$ of power, meaning amplitude factor $\sqrt{0.64}=0.8$ ($0.6^2+0.8^2=1$); naively using $1-0.6=0.4$ leaves only $0.36+0.16=0.52$ (nearly a $-3\ \mathrm{dB}$ dip).

    Compare clips 5 and 6 of the §6.1 clinic to hear this directly: hard-gated RES without CNG scores $21.06/25.80\ \mathrm{dB}$ ERLE yet pumps harshly, whereas smooth RES plus CNG ($17.19/18.93\ \mathrm{dB}$) keeps room ambience seamless. Because live gains still fluctuate with the residual, tune CNG spectrum and level on real device noise.

**Single-bin hand verification.** Set oversubtraction $\alpha=1.2$ and minimum gain floor $G_{\min}=0.1$ ($-20.0\ \mathrm{dB}$), inspecting two representative tiles (with $\hat\Phi_{ee}=1.0$ and negligible noise):

1. **Residual-echo-dominated tile**: Set $\hat\Phi_{e_{\mathrm{res}}}=0.8, \hat\Phi_{ss}=0.2$ ($\xi_{\mathrm{RES}}=0.25$, or $-6.02\ \mathrm{dB}$). Pure Wiener gain gives $0.25/1.25=0.20$ ($-13.98\ \mathrm{dB}$); Eq. (6-12) yields $1-1.2\times 0.8/1.0=0.04<G_{\min}$, clamped at the floor $G_{\mathrm{RES}}=0.10$ ($-20.00\ \mathrm{dB}$), while the CNG branch injects shaped background noise with amplitude factor $\sqrt{1-0.1^2}\approx 0.995$;
2. **Near-end-dominated tile**: Set $\hat\Phi_{ss}=0.9, \hat\Phi_{e_{\mathrm{res}}}=0.1$ ($\xi_{\mathrm{RES}}=9$, or $+9.54\ \mathrm{dB}$). Pure Wiener gain gives $9/10=0.90$ ($-0.92\ \mathrm{dB}$), and Eq. (6-12) gives $G_{\mathrm{RES}}=1-1.2\times 0.1=0.88$ ($-1.11\ \mathrm{dB}$), passing near-end speech virtually unscathed.

Calibrating RES/NLP operating points requires balancing residual-echo leakage, double-talk near-end fidelity, and background continuity across four coordinated axes rather than picking a single fixed attenuation knob:

| Tuning Axis | Quantities Controlled | Monitored Simultaneously | Rollback Trigger |
|---|---|---|---|
| Near-end protection priority | Raise gain floor $G_{\min}$; slow or cap double-talk suppression | Near-end spectrum, downstream ASR, double-talk listening | If echo remains, tighten suppression gradually rather than jumping to a fixed aggressive preset |
| Echo suppression priority | Increase $\alpha$ or lower $G_{\min}$ in high-confidence STFE bands | Residual echo, musical noise, background continuity | Audible near-end dropouts, pumping, or abrupt ambience shifts |
| State-adaptive gating | Drive gains continuously from far-end activity, double-talk confidence, and residual estimates | State-transition transients and recovery times | Low state confidence or audible switching artifacts |
| Comfort noise coordination | Track true ambient spectrum $\hat\Phi_{vv}$ and level for CNG | Silence continuity and noise coloration | CNG becomes separately identifiable or masks quiet near-end speech |

During bench calibration, always bypass RES first to confirm the linear canceller reaches its optimum baseline, then lower the gain floor step by step to pick the target operating point on the Pareto frontier.

<a name="sec-6-5-2"></a>

#### 6.5.2 Learning-Based Hybrid AEC and Neural Kalman Filtering

**Benchmarking and paradigm evolution from the Microsoft AEC Challenges.** Legacy telecommunication benchmarks focused heavily on far-end single-talk $\mathrm{ERLE}$, yet real full-duplex user experience frequently fails when echo is muted at the cost of severely clipped near-end speech. Starting in 2021, Microsoft's public AEC Challenges introduced large-scale paired recordings from diverse consumer hardware together with crowdsourced blind subjective listening (rules and latency caps vary across editions; check original papers before replicating):

| Report | Verifiable Protocol | Caveats When Reading |
|---|---|---|
| [ICASSP 2021 Challenge Report (Sridhar et al.)](https://arxiv.org/pdf/2009.04972.pdf) | Released paired loopback and microphone recordings across diverse consumer devices, introducing ITU-T P.808 crowdsourced subjective evaluation | Dataset sizes, rankings, and sub-scores must be read per the original tables under that edition's protocol |
| [2023 Challenge Report (Cutler et al., *IEEE OJSP* 2024)](https://doi.org/10.1109/OJSP.2024.3376289) | Established both general AEC and personalized pAEC tracks, jointly scoring subjective speech quality and downstream ASR Word Error Rate | Enrollment length, frame-latency budget, and composite ranking formulas apply specifically to that edition |

Both editions crystallized a clear engineering consensus: energy attenuation $\mathrm{ERLE}$ alone falls far short of measuring double-talk naturalness or ASR usability, while architecturally, hybrid pipelines ("analytical linear filter + lightweight neural residual suppressor") coexist alongside pure end-to-end deep networks. The table below maps all four technical families covered in this chapter across representation space, signal target, and diagnostic transparency:

| Method Family | Representative Schemes | Model Assumptions & Target | Inspectable Internals & Typical Deployment |
|---|---|---|---|
| Time-domain linear adaptation | NLMS, IPNLMS, APA, RLS | Sample-level linear FIR waveform subtraction | Transparent tap weights and a priori residuals; short paths, teaching, or low-order modules |
| Partitioned frequency-domain & state-space | PBFDAF/MDF, oversampled subband, FDKF/PBFDKF | Long-path block linear convolution and per-bin second-order variance gating | Inspectable delay offsets, partition taps, and variance traces; linear backbone of real-time voice engines |
| Explicit nonlinear modeling | Volterra, Legendre Hammerstein, Wiener–Hammerstein | Deterministic polynomial or cascade nonlinear map of known reference | Inspectable per-order branch weights; strong high-volume loudspeaker distortion under tight compute budgets |
| Residual suppression & learning-based AEC | Wiener RES/CNG, hybrid (linear + DNN), Neural Kalman, end-to-end networks | Time–frequency spectral gain / complex masking or learned state gains | Hybrid and Neural Kalman keep explicit linear residual probes; pure end-to-end requires extra scrutiny on low-SER generalization and debugging |

**Physical foundation of hybrid pipelines: why subtract linearly before applying spectral gain?** Consider a double-talk time–frequency tile at a harsh Signal-to-Echo Ratio of $\mathrm{SER}=-20\ \mathrm{dB}$—echo power is $100\times$ near-end speech power ($10\times$ in amplitude). If a front-end linear AEC is phase-aligned with even a $10\%$ amplitude underestimate (true echo $Y$, linear replica $\hat Y=0.9Y$), complex waveform subtraction leaves $0.1Y$, slashing echo energy to $|0.1|^2=1\%$.

The linear stage thus delivers $20\ \mathrm{dB}$ of attenuation up front, lifting local $\mathrm{SER}$ entering the post-filter from $-20\ \mathrm{dB}$ to $0\ \mathrm{dB}$. When the replica carries both phase error $\phi$ and amplitude ratio $\alpha$, the residual energy ratio is $|1-\alpha e^{\mathrm{j}\phi}|^2=1+\alpha^2-2\alpha\cos\phi$.

A quick numerical check reveals how sensitive waveform subtraction is to phase error: even with exact amplitude ($\alpha=1$), a phase error of $\phi=10^\circ$ gives residual ratio $2(1-\cos 10^\circ)\approx 0.0304$ ($\mathrm{ERLE}\approx 15.2\ \mathrm{dB}$), while $\phi=30^\circ$ jumps to $2-\sqrt{3}\approx 0.2679$ (only $5.7\ \mathrm{dB}$).

At $\phi=60^\circ$, the ratio hits $1$ ($0\ \mathrm{dB}$, and beyond $60^\circ$ subtraction amplifies the echo; see Exercise [E06-04](#e06-04)). Combining $\phi=30^\circ$ with $\alpha=0.9$ degrades the residual ratio from $0.01$ ($20\ \mathrm{dB}$) to $0.251$ ($6.0\ \mathrm{dB}$), erasing $14\ \mathrm{dB}$ of cancellation depth in one stroke.

Without linear subtraction, multiplying the mixture $S+Y$ by a real scalar gain $g\in[0,1]$ scales near-end $gS$ and echo $gY$ identically, leaving the tile's internal signal-to-echo ratio $|gS|^2/|gY|^2=|S|^2/|Y|^2$ completely unchanged—suppressing echo by $40\ \mathrm{dB}$ suppresses near-end speech in that bin by $40\ \mathrm{dB}$ as well, rendering it unintelligible.

![Figure 19: AEC system processing pipeline](../figures_en/fig19_aec_pipeline.png)

Figure 19's two panels demarcate engineering pipeline stages and hybrid module boundaries:

- **Figure 19(a)**: Diagrams the standard industrial full-duplex linear front-end—the upper solid box encapsulates the equivalent linear physical path $h$ through amplifier, loudspeaker, room reverberation, and microphone, while the digital lower path delay-aligns the reference into $x_a[n]$ before the adaptive filter $\hat{\vec w}$ and double-talk controller synthesize and subtract the echo replica to emit the linear residual $e[n]$;
- **Figure 19(b)**: Cascades the pale-beige learning-based residual suppressor (or analytical RES + CNG from §6.5.1) downstream of the linear stage, taking linear residual $e[n]$ together with an optional reference routed via the dotted arrow from raw $x$ (or aligned $x_a$ depending on model design) to attenuate nonlinear harmonics, late tails, and ambient noise. Engineering acceptance must instrument both tap-off points—**linear residual $e[n]$** and **final enhanced output**—independently.

Three representative open hybrid and joint architectures illustrate distinct design trade-offs:

- **PercepNet hybrid post-suppressor** ([Valin et al., ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9414140)): Following linear cancellation, a lightweight recurrent-convolutional network predicts envelope gains and pitch comb-filtering strengths across $32$ Equivalent Rectangular Bandwidth (ERB) triangular bands to suppress residual echo and background noise jointly ($2$-frame look-ahead, $40\ \mathrm{ms}$ total algorithmic latency);
- **MDF + GRU residual suppression** ([Ma et al., arXiv:2005.09237](https://arxiv.org/abs/2005.09237)): Runs Multidelay Block Frequency-Domain (MDF) filtering up front to strip linear echo, then feeds linear residual and reference features into a Gated Recurrent Unit (GRU) estimating a residual mask—exemplifying decoupled two-stage design for low-compute embedded targets;
- **Align-CRUSE and DeepVQE joint enhancement**: [Align-CRUSE (Indenbom et al., arXiv:2208.11308)](https://arxiv.org/abs/2208.11308) pioneered built-in cross-attention between reference frame sequences and microphone frames inside a convolutional-recurrent AEC model for end-to-end soft delay alignment, softening sensitivity to front-end hard delay jumps; its successor **DeepVQE** ([Ristea et al., Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-1028)) extends this cross-attention alignment to joint echo cancellation, noise suppression, and dereverberation in one network.

In contrast, **pure end-to-end neural AEC** ingests raw microphone and playback waveforms/spectra directly to predict complex time–frequency masks or cross-frame Deep Filtering coefficients. A canonical ultra-lightweight baseline is **DTLN-aec** ([Westhausen & Meyer, ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9413510)), which pairs dual-signal transformations—an STFT-magnitude LSTM stage cascaded with a learned 1-D convolutional time-domain encoder/decoder LSTM stage—to run real-time echo suppression and phase reconstruction on edge devices (source guide in §6.9.4).

While eliminating explicit linear filters and DTD switches, pure end-to-end designs face harder challenges at extreme negative $\mathrm{SER}$, on unseen transducer nonlinearities, and during field debugging (lacking inspectable taps or convergence probes). Training pipelines typically pre-train on image-source room impulse responses (§2.4) spanning diverse $T_{60}$ values cascaded with randomized Wiener–Hammerstein nonlinear curves, then fine-tune on real playback recordings from target hardware and validate generalization on held-out same-model units.

**Neural Kalman filtering: learning the unknown pieces of state recursion.** As the optional state-space section §6.6.5 explains, classical Frequency-Domain Kalman Filtering (FDKF) is bottlenecked by estimating path-drift variance $\Phi_m$ and double-talk observation variance $\Psi_m$ analytically on nonstationary speech. **Neural Kalman** designs keep the same state-space recursion skeleton while training lightweight networks to infer those unknown statistics or the Kalman gain online—always check which piece a paper replaces:

- **Directly learning the frequency-domain Kalman gain (NKF)** ([Yang et al., ICASSP 2023](https://arxiv.org/pdf/2207.11388), preprint `arXiv:2207.11388`): Retains linear overlap-save echo-state updates while a compact recurrent network reads innovation and reference history to predict the complex Kalman gain directly, bypassing explicit noise-variance smoothing rules;
- **Jointly learning nonlinear reference mapping and state evolution (NeuralKalman)**: Proposed by [Zhang et al., IEEE ASRU 2023](https://doi.org/10.1109/ASRU57964.2023.10389780), with full details in preprint [arXiv:2301.12363](https://arxiv.org/pdf/2301.12363) §2.2 and Fig. 1b. This architecture applies a neural nonlinear feature transform to the playback reference to absorb loudspeaker distortion while simultaneously predicting state-transition factors and noise statistics;
- **Differentiable adaptive filtering layers (Deep Adaptive AEC)** ([Zhang et al., ICASSP 2022](https://doi.org/10.1109/ICASSP43922.2022.9746039)): Expresses frequency-domain adaptive updates as an end-to-end differentiable computation graph, supervising time-varying step sizes and nonlinear reference encoders directly from clean near-end speech reconstruction loss (for a broad survey of hybrid and deep adaptive architectures, see [Seidel et al., *IEEE SPM*, 2024](https://doi.org/10.1109/MSP.2024.3449557)).

The table below compares the three learning-based paradigms across inspectable diagnostics, failure risks, and resource accounting:

| Paradigm | Representative Architecture | Inspectable Internal Quantities | Primary Risks | Resource Verification |
|---|---|---|---|---|
| Hybrid | Linear AEC plus learning-based residual suppressor | Linear path weights, linear residual, and linear ERLE | Post-filter may distort near-end speech | Profile per band count, model version, and target hardware |
| End-to-end | Direct near-end estimation from microphone and playback reference | Typically lacks explicit path estimates | Out-of-domain hardware, low SER, and root-cause isolation | Measure by model, context length, and target hardware |
| Neural Kalman | Retains state recursion while learning gains or statistics | Recursive gains, state estimates, and innovations | Mismatched statistics estimates and neural compute overhead | Report both state-recursion and neural-network compute separately |

**Multichannel scaling, wake-word barge-in, and device selection.** Scaling to microphone arrays can use fixed-array end-to-end models, parameter-shared encoders with cross-channel attention for permutation equivariance, or—most commonly on embedded products—"per-mic linear AEC $\to$ classical beamforming $\to$ single-channel lightweight neural post-filter" to conserve compute and transfer across form factors.

In smart-speaker and automotive wake-word barge-in chains, front-end linear AEC typically attenuates device playback by $15$–$25\ \mathrm{dB}$ before feeding the wake-word/ASR engine directly, avoiding aggressive nonlinear post-filters that clip consonant onsets and hurt recall. By platform tier: earbuds and watches compare ultra-light on-device models against classic frequency-domain filters; smart speakers and conferencing bars evaluate PBFDAF/FDKF plus neural post-filtering or Neural Kalman; and personalized AEC is added only when single-enrolled-speaker isolation is required.

<a name="sec-6-5-3"></a>

#### 6.5.3 Personalized AEC (pAEC) and Privacy Compliance [★★ Advanced]

During hands-free calls in open offices or living rooms, general AEC preserves *every* non-echo local voice as "near-end target," whereas **personalized AEC (pAEC; see [Cutler et al., *IEEE OJSP*, 2024](https://doi.org/10.1109/OJSP.2024.3376289))** must cancel loudspeaker echo while keeping *only* the enrolled primary talker and suppressing nearby interfering speakers.

Its architecture closely parallels Target Speaker Extraction (TSE; see [§8.6](08_speech-separation.md#sec-8-6), [Chapter 15 §15.1–§15.2](15_target-extraction-diarization.md#sec-15-1), and [Appendix B §17.3](17_appendix-guide.md#sec-17-3), e.g., [GTCNN, Interspeech 2022](https://www.isca-archive.org/interspeech_2022/zhang22t_interspeech.pdf)): a fixed-dimensional speaker embedding $\vec e_{\mathrm{enroll}}$ extracted from a few seconds of enrollment audio conditions the residual-suppression network via Feature-wise Linear Modulation (FiLM) or cross-attention layers.

**pAEC voiceprint thresholding and three-zone fallback.** Given a nonzero real enrolled speaker embedding $\vec e_{\mathrm{enroll}}$ and a nonzero local frame embedding $\vec e_t$, voiceprint similarity is quantified by normalized cosine similarity:

$$\begin{aligned}
c&=\frac{\vec e_t^\top\vec e_{\mathrm{enroll}}}
        {\|\vec e_t\|_2\,\|\vec e_{\mathrm{enroll}}\|_2}.
\end{aligned}\tag{6-13}$$

Whenever silence or heavy noise drives either embedding norm toward zero, Eq. (6-13) is undefined and the pipeline falls back to unconditional general AEC. During overlapping double-talk, local embeddings $\vec e_t$ are easily contaminated by echo residuals or bystander speech; products therefore calibrate high, ambiguous, and low confidence zones on target hardware—passing the target speaker in the high zone, suppressing interferers in the low zone, and actively backing off or bypassing the **identity-conditioned suppression branch** (while maintaining regular linear echo cancellation) in the ambiguous middle zone so occasional background chatter is preferred over falsely muting the primary talker.

Because speaker embeddings constitute biometric data capable of identifying natural persons, shipping pAEC must coordinate with the data-collection, retention, and compliance governance workflow in [Chapter 10 §10.6](10_engineering-practice.md#sec-10-6) and verify all eight privacy and fail-safe gates below (P1–P8) alongside acoustic latency and double-talk metrics:

| # | Check Item | Required Design Specification | Consequence of Omission |
|---|---|---|---|
| P1 | Enrollment volume & quality | Plot enrollment duration vs. error curves across target distances, noise, and vocal variations | Unreliable embeddings causing false target suppression during double-talk |
| P2 | Notice & consent | Disclose purpose, processing location, retention period, and deletion paths per applicable law and policy | Users cannot understand how biometric data is used |
| P3 | Embedding storage | Define on-device vs. cloud location, access controls, encryption, and backup boundaries | Unauthorized access or unintended data proliferation |
| P4 | First-frame availability | Prepare the embedding before the first processed frame if opening speech must be protected; count setup latency on the critical path | Opening words lack personalized conditioning protection |
| P5 | Deletion & opt-out | Specify deletion entry point, propagation scope, completion SLA, and post-exit standard AEC fallback | Users cannot revoke personalized processing |
| P6 | Low-confidence fallback | Define bypass, fallback, or user-prompt rules for unenrolled, low-confidence, and multi-talker ambiguity | False suppression of target user or unintended pass-through |
| P7 | Shared devices | Define multi-user profiles, permissions, switching, and consent flows for minors | Profile mix-ups or accidental suppression of household members |
| P8 | Extended acceptance testing | Augment standard double-talk suites with target-user, non-target-user, and multi-talker double-talk combinations | Standard double-talk tests miss identity-conditioning failures |

<a name="sec-6-6"></a>

### 6.6 Advanced Adaptive Filtering Routes (Subband, Proportionate, Affine Projection, RLS, and Frequency-Domain Kalman) [★★ Advanced]

Sections 6.1–6.5 cover the core single-channel pipeline: linear modeling and NLMS (§6.1), PBFDAF (§6.2), nonlinear floors and Smart PA protection (§6.3), delay alignment and double-talk control (§6.4), and RES/CNG plus hybrid AEC (§6.5). On a first pass, jump directly to §6.7.

Before stepping into the detailed derivations, use this four-column roadmap to see how `NLMS → IPNLMS → APA → RLS → PBFDAF → PBFDKF` evolve step by step:

| Evolution Step | Before (Pain Point) | Mathematical Change | After (Result) | Intuitive Meaning |
|---|---|---|---|---|
| **NLMS → IPNLMS** | Sparse peaky paths split step budget evenly across dead taps | Insert magnitude-weighted diagonal matrix $\mathbf G$ | Faster startup and peak tracking on sparse paths | Spend adaptation budget on the big taps that already stand out |
| **NLMS → APA** | Colored speech makes adjacent frames nearly parallel, causing zigzagging | Couple last $K$ equations via $(\mathbf G_n+\delta\mathbf I)^{-1}$ | Flattens short-term spectral tilt for faster convergence | Subtract what repeats from yesterday and step along the fresh direction |
| **APA → RLS** | Short $K$-sample window still leaves long-range correlation | Maintain full exponentially weighted inverse $\mathbf P_n$ via Woodbury | Completely whitens input spectrum in a few steps | Keep a running ledger of every past direction, at $O(L^2)$ compute/RAM |
| **NLMS → PBFDAF** | Long $L$-tap room tails blow up $2L$ time-domain MACs | Split into $P$ length-$N$ blocks with $2N$ overlap-save normalization | Roughly $10\times$ lower compute plus per-bin pre-whitening | Break one long tape measure into short blocks scaled bin by bin |
| **PBFDAF → PBFDKF** | Fixed step size and 0/1 hard freezes clash on path jumps vs. double-talk | Track path-error variance $P_{p,m}^-$ and observation variance $\Psi_m^{\mathrm{DFT}}$ | Automatic per-bin soft gating: fast on jumps, gentle on double-talk | Two dials per bin: distrust old weights to speed up, distrust mic to brake |

The five subsections below examine subband cross-band coupling (§6.6.1), IPNLMS (§6.6.2), affine projection (§6.6.3), RLS (§6.6.4), and partitioned frequency-domain Kalman filtering (§6.6.5), closing with a seven-algorithm selection grid.

<a name="sec-6-6-1"></a>

#### 6.6.1 Subband AEC: Band Splitting, Cross-Terms, and Identifiability [★★ Advanced]

Besides overlap-save FFTs, another classical route to lowering long-path compute and improving colored-speech conditioning is **Subband Adaptive Filtering (Subband AEC)**: an analysis filterbank splits fullband $x[n]$ and $d[n]$ into narrow passbands with decimation, runs short filters at the reduced subband rate, and recombines subband residuals via a synthesis filterbank (total resource accounting must include the analysis/synthesis filterbanks' MACs and group delay).

A common beginner misconception is that "as long as the analysis–synthesis filterbank satisfies Perfect Reconstruction (PR), placing one independent adaptive filter in each subband cancels fullband echo losslessly." Below we prove with a hand-verifiable two-point orthogonal Haar filterbank that **under critical sampling (decimation factor equal to the number of subbands), even a single-sample odd delay introduces cross-band aliasing coupling.**

Let $m$ index two-sample blocks containing even sample $x[2m]$ and odd sample $x[2m+1]$ (equivalent at the subband rate to the $2\times$-decimated polyphase components $x_0[m]=x[2m]$ and $x_1[m]=x[2m+1]$). Define the two-point orthogonal Haar analysis transform:

$$\begin{aligned}
u_0[m]&=\frac{x[2m]+x[2m+1]}{\sqrt{2}},\\
u_1[m]&=\frac{x[2m]-x[2m+1]}{\sqrt{2}}.
\end{aligned}\tag{6-14}$$

In Eq. (6-14), $u_0[m]$ is the local two-point low-pass sum and $u_1[m]$ is the local high-pass difference; the $2\times 2$ Haar matrix $\mathbf H$ (rows $[1,1]/\sqrt{2}$ and $[1,-1]/\sqrt{2}$) is orthogonal and symmetric ($\mathbf H^\top=\mathbf H$, $\mathbf H^2=\mathbf I_2$). Thus, with no intermediate modification, synthesis $[x[2m],x[2m+1]]^\top=\mathbf H[u_0[m],u_1[m]]^\top$ reconstructs the original signal block-by-block without loss.

**Seeing where cross-band coupling comes from via polyphase decomposition.** Picture what happens physically first: the two-point Haar transform bundles adjacent even–odd samples into fixed pairs $(x[0],x[1]),\,(x[2],x[3])$ before taking sums and differences. Delaying the stream by just $1$ sample shifts every sample across the block boundary, splitting original pairs apart and regrouping them with neighbors as $(x[-1],x[0]),\,(x[1],x[2])$—that boundary reshuffle is what leaks low-band energy into the high band.

To verify algebraically, consider a causal fullband length-$L$ FIR path $d[n]=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell]$. Splitting the index into even lags $\ell=2r$ and odd lags $\ell=2r+1$ gives the polyphase decomposition for even and odd microphone samples $d[2m]$ and $d[2m+1]$:

$$\begin{aligned}
d[2m]&=\sum_{r\ge 0}h[2r]\,x[2(m-r)]\\
     &\quad+\sum_{r\ge 0}h[2r+1]\,x[2(m-r-1)+1],\\
d[2m+1]&=\sum_{r\ge 0}h[2r]\,x[2(m-r)+1]\\
       &\quad+\sum_{r\ge 0}h[2r+1]\,x[2(m-r)].
\end{aligned}$$

Inspecting these two polyphase equations reveals:

- Every **even tap** $h[2r]$ maps even inputs $x[2(m-r)]$ to even outputs $d[2m]$ and odd inputs to odd outputs—acting as the scalar multiple $h[2r]\mathbf I_2$ on two-sample blocks—so orthogonal conjugation $\mathbf H(h[2r]\mathbf I_2)\mathbf H^\top=h[2r]\mathbf I_2$ creates zero cross-band leakage;
- Every **odd tap** $h[2r+1]$ flips even/odd parity, and moreover the term $x[2(m-r-1)+1]$ in the first line crosses the two-sample block boundary (reading the odd sample from block $m-r-1$). Taking the simplest unit-delay path $d[n]=x[n-1]$ (only $h[1]=1$), the polyphase relations become $d[2m]=x[2m-1]$ and $d[2m+1]=x[2m]$, or in block-matrix form:

$$\begin{aligned}
\begin{bmatrix}d[2m]\\d[2m+1]\end{bmatrix}
&=\underbrace{\begin{bmatrix}0&0\\1&0\end{bmatrix}}_{\mathbf P_0}
  \begin{bmatrix}x[2m]\\x[2m+1]\end{bmatrix}
 +\underbrace{\begin{bmatrix}0&1\\0&0\end{bmatrix}}_{\mathbf P_1}
  \begin{bmatrix}x[2m-2]\\x[2m-1]\end{bmatrix},
\end{aligned}$$

where $[x[2m-2],x[2m-1]]^\top$ is the preceding input block $m-1$ (from which $\mathbf P_1$ selects its odd sample $x[2m-1]$). To avoid colliding with the noise symbol $v[n]$, denote the subband output vector by $\vec d_{\mathrm{sb},m}=\mathbf H[d[2m],d[2m+1]]^\top=[d_{\mathrm{sb},0}[m],d_{\mathrm{sb},1}[m]]^\top$. Left-multiplying both sides by $\mathbf H$ and inserting $\mathbf H^\top\mathbf H=\mathbf I_2$ to introduce $\vec u_m=\mathbf H[x[2m],x[2m+1]]^\top$ produces the current-block and one-block-delayed subband transfer matrices:

$$\mathbf G_0=\mathbf H\mathbf P_0\mathbf H^\top
=\frac{1}{2}\begin{bmatrix}1&1\\-1&-1\end{bmatrix},\qquad
\mathbf G_1=\mathbf H\mathbf P_1\mathbf H^\top
=\frac{1}{2}\begin{bmatrix}1&-1\\1&-1\end{bmatrix}.$$

Expanding componentwise yields the time-domain two-band full cross-band transfer equations:

$$\begin{aligned}
d_{\mathrm{sb},0}[m]&=\frac{u_0[m-1]-u_1[m-1]}{2}
+\frac{u_0[m]+u_1[m]}{2},\\
d_{\mathrm{sb},1}[m]&=\frac{u_0[m-1]-u_1[m-1]}{2}
-\frac{u_0[m]+u_1[m]}{2}.
\end{aligned}\tag{6-15}$$

To match the $z$-domain block diagram in Figure 32(a) directly, take the block $z$-transform of $\vec d_{\mathrm{sb},m}=\mathbf G_0\vec u_m+\mathbf G_1\vec u_{m-1}$ at the decimated subband rate—denoting a one-block (two-sample) subband delay by $z_b^{-1}=z_{\mathrm{full}}^{-2}$, distinct from the fullband unit-sample delay $z_{\mathrm{full}}^{-1}$—and sum $\mathbf G_0$ with $z_b^{-1}\mathbf G_1$:

$$\begin{aligned}
\mathbf G(z_b)
&=\mathbf G_0+z_b^{-1}\mathbf G_1
 =\frac{1}{2}\begin{bmatrix}1&1\\-1&-1\end{bmatrix}
 +\frac{z_b^{-1}}{2}\begin{bmatrix}1&-1\\1&-1\end{bmatrix}\\
&=\frac{1}{2}\begin{bmatrix}
  1+z_b^{-1} & 1-z_b^{-1}\\
  z_b^{-1}-1 & -(1+z_b^{-1})
 \end{bmatrix}.
\end{aligned}$$

Reading off the off-diagonal entries exposes the two cross-band transfer functions $G_{01}(z_b)=(1-z_b^{-1})/2$ and $G_{10}(z_b)=(z_b^{-1}-1)/2$, neither of which vanishes identically. Forcing a **diagonal subband model** (letting $d_{\mathrm{sb},0}$ read only $u_0$ and $d_{\mathrm{sb},1}$ read only $u_1$) zeros out the off-diagonal terms and renders even a one-sample delay unrepresentable. [Gilloire & Vetterli (*IEEE Transactions on Signal Processing*, 1992)](https://doi.org/10.1109/78.149989) established this fundamental phenomenon in critically sampled subband adaptive filtering: decimation aliasing cancels during unmodified pass-through, but modifying subbands with unequal filters or dropping cross-band paths breaks the aliasing-cancellation condition.

**Four-point hand verification of cross-band coupling.** Consider the piecewise-constant input $x=[1,1\mid 0,0]$: block $0$ has equal samples, so $u_0[0]=\sqrt{2}$ and $u_1[0]=0$; block $1$ is all zero, so $u_0[1]=u_1[1]=0$. After a one-sample delay, the microphone receives $d=[0,1\mid 1,0]$, giving high-band outputs $d_{\mathrm{sb},1}[0]=-1/\sqrt{2}$ and $d_{\mathrm{sb},1}[1]=+1/\sqrt{2}$ by Eq. (6-14).

Here the high-band input $u_1[m]$ is identically zero at every instant. Faced with an all-zero input, a diagonal high-band filter can output nothing but zero, missing both blocks of high-band echo; by contrast, the full cross-band model in Eq. (6-15) routes energy through the $u_0\to d_{\mathrm{sb},1}$ branch, producing $\frac{1}{2}(0-\sqrt{2})=-1/\sqrt{2}$ and $\frac{1}{2}(\sqrt{2}-0)=+1/\sqrt{2}$ to reconstruct the high-band echo exactly.

**Two-band full cross-band adaptive update for unknown paths.** More generally, any length-$L$ causal time-domain FIR maps via polyphase conjugation by $\mathbf H$ and $\mathbf H^\top$ to $K=\lfloor L/2\rfloor+1$ subband $2\times 2$ convolution matrices $\vec d_{\mathrm{sb},m}=\sum_{k=0}^{K-1}\mathbf G_k\vec u_{m-k}$ (implemented in the [two-band subband kernel](../codes/chapters/ch06/core/aec_subband.py)).

When the path is unknown, define the learnable $2\times 2\times K$ real weight tensor $W_{i,j,k}$ ($i\in\{0,1\}$ output band, $j\in\{0,1\}$ input band, $k=0,\ldots,K-1$ block lag) and abbreviate $U_{j,k}=u_j[m-k]$ and $d_{\mathrm{sb},i}=d_{\mathrm{sb},i}[m]$. Each block evaluates both output predictions and a priori errors using pre-update weights, then updates all four branches jointly via a **shared energy denominator $D$ pooling all $K$ lags across both input bands** ($0\le\mu<2$, $\varepsilon>0$):

$$\begin{aligned}
\hat d_{\mathrm{sb},i}&=\sum_{j=0}^{1}\sum_{k=0}^{K-1}W_{i,j,k}U_{j,k},\\
e_i&=d_{\mathrm{sb},i}-\hat d_{\mathrm{sb},i},\\
D&=\varepsilon+\sum_{j=0}^{1}\sum_{k=0}^{K-1}U_{j,k}^2,\\
\Delta W_{i,j,k}&=\mu\frac{e_iU_{j,k}}{D},\\
W_{i,j,k}^{+}&=W_{i,j,k}+\Delta W_{i,j,k}.
\end{aligned}\tag{6-16}$$

Continuing with $x=[1,1\mid 0,0]$, $d=[0,1\mid 1,0]$, $K=2$, zero initial weights, $\mu=1$, and $\varepsilon=1$: at block $0$, the sole nonzero input is $U_{0,0}=\sqrt{2}$, shared denominator $D=1+(\sqrt{2})^2=3$, and a priori error $\vec e=[1/\sqrt{2},-1/\sqrt{2}]^\top$, yielding same-band weight $W_{0,0,0}=1/3$ and **cross-band weight** $W_{1,0,0}=-1/3$. At block $1$, the historical entry $U_{0,1}=\sqrt{2}$ is nonzero with denominator still $3$, giving $W_{0,0,1}=W_{1,0,1}=1/3$ and confirming that the high output band learns cross-band coupling online from the low input band (see the [cross-band coupling demo](../codes/chapters/ch06/aec_crossband_demo.py)).

In that script's deterministic holdout benchmark, exciting unit delay $h=[0,1]$ with a two-sample-repeated piecewise-constant Gaussian sequence for $1500$ training blocks and $500$ frozen test blocks gives true echo mean square $\approx 0.989$: the full cross-band model drives floating-point residual MSE to $0$, whereas pruning off-diagonal terms stalls the diagonal model at $\approx 0.490$ (missing half the energy in the high band).

![Figure 32: Cross-band terms in the two-band subband model](../figures_en/fig32_aec_subband.png)

Figure 32 crystallizes subband representation power and its engineering trade-off:

- **Figure 32(a)**: Traces the five-block horizontal flow "playback reference $x[n]$ $\to$ 2-band Haar analysis + $\downarrow 2$ $\to$ subband map $\mathbf G(z_b)$ of the fullband unit-sample delay $z_{\mathrm{full}}^{-1}$ $\to$ 2-band Haar synthesis + $\uparrow 2$ $\to$ echo $y[n]$." Note that the diagram follows the traditional shorthand labeling subband outputs $d_{\mathrm{sb},0},d_{\mathrm{sb},1}$ as $v_0,v_1$; the marked cross-terms $G_{01}=(1-z_b^{-1})/2$ and $G_{10}=(z_b^{-1}-1)/2$ come directly from the block $z$-transform above, confirming that inserting a unit-sample delay forbids keeping only diagonal entries $G_{00},G_{11}$;
- **Figure 32(b)**: Plots output sample index $n$ against dimensionless amplitude for unit-impulse input $x=[1,0,0,0]$ through the unit-delay path: retaining the full four-branch subband matrix synthesizes $[0,1,0,0]$ exactly, whereas deleting the cross-band terms leaves only diagonal branches and synthesizes the distorted sequence $[0,0.5,0,0.5]$ (listening clips in [Two-Band Haar Cross-Term Synthetic WAVs](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#91-linear-aec-freezing-cubic-nonlinearity-and-four-algorithm-short-path-comparison-main-manifest-20-wavs)).

In practice, unconstrained full cross-band matrices introduce extra degrees of freedom ($4K$ real parameters—more than the original $L$ time-domain taps; see [E06-10](#e06-10)) and cross-band ill-conditioning. Modern industrial subband AEC therefore follows two main paths:

Either design **oversampled filterbanks** with high stopband attenuation (decimation factor smaller than subband count, suppressing adjacent-band aliasing below the noise floor so diagonal per-band updates remain safe), or use the Normalized Subband Adaptive Filter (NSAF; [Lee & Gan, *IEEE SPL*, 2004](https://doi.org/10.1109/LSP.2004.833445) and [EUSIPCO 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1587.pdf)), which uses subband-whitened error signals to update a single **fullband time-domain tap vector** directly, sidestepping synthesis aliasing and parameter inflation altogether.

<a name="sec-6-6-2"></a>

#### 6.6.2 IPNLMS: Mixing Uniform and Proportionate Updates [★★ Advanced]

When an echo path is dominated by a few prominent nonzero taps (such as the direct path and one or two strong desk reflections, with near-zero coefficients elsewhere), a "favor-the-strong" strategy—investing step-size budget into taps that already stand out rather than spreading it thinly over hundreds of dead taps—often converges faster than uniform NLMS. From all zeros, however, the filter does not yet know where the active peaks sit and must retain a uniform exploration floor.

Proportionate Normalized Least-Mean-Square (PNLMS; [Duttweiler, *IEEE TSAP*, 2000](https://doi.org/10.1109/89.861368)) and Improved Proportionate Normalized Least-Mean-Square (IPNLMS; [Benesty & Gay, ICASSP 2002](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/)) realize this idea by multiplying the update direction by a diagonal matrix dependent on current tap magnitudes. This speedup relies on path sparsity; when room reverberation is dense and flat, proportionate allocation need not outperform uniform NLMS.

This chapter adopts the linear-mixture parameterization of [Benesty et al. (EUSIPCO 2004, Table 1)](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1026.pdf): $\kappa\in[-1,1]$ controls the blend between uniform and magnitude-proportionate updates (often written $\alpha$; renamed $\kappa$ here to avoid §6.5.1's oversubtraction factor), $\delta>0$ guards the weighted-energy denominator against zero, and $\varepsilon_g>0$ guards the proportionate denominator when all weights start at zero:

$$\begin{aligned}
g_l&=\frac{1-\kappa}{2L}
    +\frac{(1+\kappa)|\hat w_l|}
           {2\|\hat{\vec w}\|_1+\varepsilon_g},\\
\hat{\vec w}^{+}
   &=\hat{\vec w}
     +\mu\frac{e\mathbf G\vec x}
                {\vec x^{\top}\mathbf G\vec x+\delta}.
\end{aligned}\tag{6-17}$$

Here $g_l$ ($l=0,\ldots,L-1$) is the nonnegative proportionate weight for tap $l$, $\mathbf G=\operatorname{diag}(g_0,\ldots,g_{L-1})$ is this subsection's local diagonal weighting matrix, and sample index $[n]$ is suppressed. The factor $2$ in both denominators of Eq. (6-17) is a convex-combination mapping: setting $\beta=(1+\kappa)/2\in[0,1]$ (so $1-\beta=(1-\kappa)/2$) turns Eq. (6-17) as $\varepsilon_g\to 0$ into $g_l=(1-\beta)\frac{1}{L}+\beta\frac{|\hat w_l|}{\|\hat{\vec w}\|_1}$, keeping $\sum_l g_l=1$ while leaving Eq. (6-2) unchanged.

From a constrained-optimization perspective, whenever $g_l>0$ and neglecting $\delta$ at $\mu=1$, Eq. (6-17) is the unique Lagrangian minimizer of the weighted minimum-disturbance problem $\min_{\Delta\vec w}\frac{1}{2}\Delta\vec w^\top\mathbf G^{-1}\Delta\vec w$ subject to $\vec x^\top\Delta\vec w=e$—larger-magnitude taps carry smaller penalty weights $g_l^{-1}$ and thus take larger steps. Substituting $\hat{\vec w}^+$ back into the same observation yields the single-step a posteriori contraction $e^+=\bigl(1-\mu\frac{\vec x^\top\mathbf G\vec x}{\vec x^\top\mathbf G\vec x+\delta}\bigr)e$, confirming the same stability range $0<\mu<2$ as time-domain NLMS.

The sample-by-sample execution order must not be reversed: first compute the a priori echo and a priori residual $e[n]$ using the **pre-update** weights $\hat{\vec w}[n]$ and current regression vector $\vec x[n]$; next compute all $g_l$ from the old weights' $\ell_1$ norm $\|\hat{\vec w}[n]\|_1=\sum_{l=0}^{L-1}|\hat w_l[n]|$; then compute the weighted energy denominator $\vec x^\top[n]\mathbf G\vec x[n]+\delta$; finally update all $L$ taps simultaneously. Whenever double-talk control freezes updates at sample $n$, shift the latest reference sample into the history buffer and emit the a priori residual without writing Eq. (6-17).

At $\kappa=-1$, the proportionate term vanishes and every tap receives $g_l=1/L$; multiplying numerator and denominator of Eq. (6-17) by $L$ turns the denominator floor into $L\delta$, so IPNLMS is strictly sample-for-sample identical to time-domain NLMS in Eq. (6-3) whenever $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$. At $\kappa=1$, only the proportionate term survives, locking all taps permanently at zero from an all-zero initialization $\hat{\vec w}=\vec 0$ because $|\hat w_l|=0$ in the numerator (see Exercise [E06-08](#e06-08)). Practical designs typically choose $\kappa\in[-0.5,0]$ to balance cold-start exploration and sparse tracking.

**Two-tap hand calculation.** Set $\hat{\vec w}=[0.8,0.2]^\top$, $\vec x=[1,1]^\top$, $d=1.2$, and $\mu=1$, giving a priori residual $e=1.2-(0.8+0.2)=0.2$. First inspect the ideal allocation with negligible regularization ($\varepsilon_g\to 0,\delta\to 0$): at the balanced blend $\kappa=0$, $g_0=\frac{1}{4}+\frac{0.8}{2\times 1.0}=0.65$, $g_1=\frac{1}{4}+\frac{0.2}{2.0}=0.35$, weighted denominator $\vec x^\top\mathbf G\vec x=0.65+0.35=1$, so the strong and weak taps receive increments $[0.13,0.07]^\top$; under uniform mode $\kappa=-1$, $g=[0.5,0.5]$ splits the increment evenly into $[0.10,0.10]^\top$.

**Exact check retaining nonzero regularization.** Keeping the same $\hat{\vec w},\vec x,d,\mu$ and setting $\varepsilon_g=2$, $\delta=0.25$:

- At $\kappa=0$, the uniform term is $1/4=0.25$ and the proportionate denominator is $2\times(0.8+0.2)+2=4$, giving $g_0=0.25+0.8/4=0.45$ and $g_1=0.25+0.2/4=0.30$. Note that $g_0+g_1=0.75\neq 1$ (Eq. (6-17) does not renormalize $g_l$ to sum to $1$); the update denominator is $0.45+0.30+0.25=1.0$, yielding increment $0.2\times[0.45,0.30]^\top=[0.09,0.06]^\top$;
- At $\kappa=-1$, $g=[0.5,0.5]$ gives denominator $0.5+0.5+0.25=1.25$ and increment $0.2\times[0.5,0.5]^\top/1.25=[0.08,0.08]^\top$, matching standard NLMS with $\varepsilon=L\delta=2\times 0.25=0.5$ ($0.2\times[1,1]^\top/(2+0.5)=[0.08,0.08]^\top$) identically.

The companion [proportionate-update kernel](../codes/chapters/ch06/core/aec_ipnlms.py) provides full streaming state management, and Figure 33 in §6.6.5 compares parameter control across IPNLMS, RLS, and Kalman filtering side by side.

<a name="sec-6-6-3"></a>

#### 6.6.3 Affine Projection (APA): Changing Update Direction Using Recent Observations [★★ Advanced]

Having examined single-direction NLMS, consider the geometric bottleneck behind its slow convergence under colored speech: when adjacent samples are strongly correlated, successive regression vectors $\vec x[n],\vec x[n-1],\ldots$ subtend small angles, forcing single-step NLMS to zigzag back and forth between nearly parallel hyperplanes while making sluggish progress orthogonal to the dominant eigendirection.

The **Affine Projection Algorithm (APA; [Ozeki & Umeda, 1984](https://doi.org/10.1002/ecja.4400670503); regularized form in [Rey et al., EUSIPCO 2004, §2](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1033.pdf))** couples the most recent $K_n$ observation equations simultaneously at every update ($K_n\le K$, using only the true samples arrived so far during startup) and solves directly for the minimum-norm weight increment compatible with all $K_n$ local directions.

Picture three geometric actions: each observation equation slices a flat **affine hyperplane** through weight space (a line in 2-D, not necessarily passing through the origin). When adjacent speech frames yield nearly parallel lines, single-equation NLMS bounces back and forth like a ping-pong ball between narrow walls while inching forward. APA pulls the last $K$ lines together and steps straight onto their shared intersection, bypassing the zigzag detour.

Retaining the most-recent-sample-first convention, let $\vec x_i=[x[i],x[i-1],\ldots,x[i-L+1]]^\top\in\mathbb{R}^L$ be the regression column at instant $i$, and denote the earliest observation index in the window by $i_{\mathrm{min}}=n-K_n+1$. Stack the current and past $K_n$ regression columns into the $L\times K_n$ data matrix $\mathbf U_n$, stack the corresponding microphone samples into the $K_n\times 1$ column vector $\vec d_n$, and evaluate both the window error vector $\vec e_n^-$ (using the **same pre-update weight vector** $\vec w_{n-1}$) and the $K_n\times K_n$ Gram inner-product matrix $\mathbf G_n$:

$$\begin{gathered}
\mathbf U_n=[\vec x_n,\ldots,\vec x_{i_{\mathrm{min}}}],\\
\vec d_n=[d[n],d[n-1],\ldots,d[i_{\mathrm{min}}]]^\top,\\
\vec e_n^-=\vec d_n-\mathbf U_n^\top\vec w_{n-1},\\
\mathbf G_n=\mathbf U_n^\top\mathbf U_n.
\end{gathered}\tag{6-18}$$

One implementation bug occurs frequently here: only the leading entry $d[n]-\vec x_n^\top\vec w_{n-1}$ of $\vec e_n^-$ in line 3 of Eq. (6-18) is the current causal a priori residual; all remaining $K_n-1$ historical entries must be recomputed against the **current pre-update weights** $\vec w_{n-1}$, never spliced together by pasting previously emitted residuals from earlier steps (Exercise [E06-22](#e06-22) contrasts exact recomputation against this splicing error by hand).

**First derive unregularized exact projection (minimum-norm constrained solution).** When $K_n\le L$ and $\mathbf U_n$ has full column rank, increments $\Delta\vec w$ satisfying all $K_n$ window equations form an affine set of dimension $L-K_n$: infinitely many when $K_n<L$, but a unique solution when $K_n=L$. The equations are $\mathbf U_n^\top(\vec w_{n-1}+\Delta\vec w)=\vec d_n$ (i.e., $\mathbf U_n^\top\Delta\vec w=\vec e_n^-$). APA selects the one with minimal Euclidean perturbation to the old weights:

$$\begin{aligned}
\min_{\Delta\vec w}\quad&\frac{1}{2}\|\Delta\vec w\|_2^2,\\
\text{subject to}\quad&\mathbf U_n^\top\Delta\vec w=\vec e_n^-.
\end{aligned}\tag{6-19}$$

Introducing the Lagrange multiplier vector $\vec\alpha\in\mathbb{R}^{K_n}$, form the Lagrangian

$$\mathcal L(\Delta\vec w,\vec\alpha)
=\frac{1}{2}\|\Delta\vec w\|_2^2
-\vec\alpha^\top(\mathbf U_n^\top\Delta\vec w-\vec e_n^-).$$

Setting the gradient with respect to $\Delta\vec w$ to zero ($\Delta\vec w-\mathbf U_n\vec\alpha=\vec 0$) yields $\Delta\vec w=\mathbf U_n\vec\alpha$. Geometrically, the minimum-norm increment must lie within the subspace spanned by the $K_n$ regression columns. Substituting back into $\mathbf U_n^\top(\mathbf U_n\vec\alpha)=\vec e_n^-$, full column rank guarantees that $\mathbf G_n=\mathbf U_n^\top\mathbf U_n$ is positive definite and invertible, giving $\vec\alpha=\mathbf G_n^{-1}\vec e_n^-$ and the exact projection increment $\Delta\vec w=\mathbf U_n\mathbf G_n^{-1}\vec e_n^-$.

**Next derive diagonal-loading regularization and dimension reduction via the push-through identity.** Because adjacent regression columns in colored speech are nearly collinear, $\mathbf G_n$ is nearly singular and direct inversion strongly amplifies noise or near-end interference inside the window. Introducing a regularization constant $\delta>0$ carrying the same dimension as $\mathbf G_n$ (squared signal amplitude) and a dimensionless step size $\mu$, relax the hard constraint into an unconstrained ridge-regression objective:

$$\begin{gathered}
\begin{aligned}
J_\delta(\Delta\vec w)
&=\|\mathbf U_n^\top\Delta\vec w-\vec e_n^-\|_2^2\\
&\quad+\delta\|\Delta\vec w\|_2^2,
\end{aligned}\\
\Delta\vec w_\delta
=\arg\min_{\Delta\vec w}J_\delta(\Delta\vec w),\\
(\mathbf G_n+\delta\mathbf I_{K_n})\vec\alpha_{\delta,n}
=\vec e_n^-,\\
\vec w_n=\vec w_{n-1}+\mu\mathbf U_n\vec\alpha_{\delta,n}.
\end{gathered}\tag{6-20}$$

Differentiating the first-line objective $J_\delta(\Delta\vec w)$ and setting the gradient to zero initially produces

$$\begin{aligned}
\nabla_{\Delta\vec w}J_\delta
&=2\mathbf U_n(\mathbf U_n^\top\Delta\vec w_\delta-\vec e_n^-)
  +2\delta\Delta\vec w_\delta=\vec 0,\\
(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)
  \Delta\vec w_\delta&=\mathbf U_n\vec e_n^-.
\end{aligned}$$

The left-hand side contains a large $L\times L$ matrix (e.g., $1024\times 1024$). Geometrically, this system shrinks to $K_n\times K_n$ because the optimal increment $\Delta\vec w_\delta$ lies inside the $K_n$-dimensional subspace spanned by the $K_n$ recent input columns, so only $K_n$ coordinates need to be found. Applying matrix associativity yields the **push-through identity**:

$$\begin{aligned}
(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)\mathbf U_n
&=\mathbf U_n(\mathbf U_n^\top\mathbf U_n)+\delta\mathbf U_n\\
&=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n}).
\end{aligned}$$

Because $\delta>0$ added to any symmetric positive semidefinite matrix is strictly positive definite, both the $L\times L$ matrix $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)$ and the $K_n\times K_n$ matrix $(\mathbf G_n+\delta\mathbf I_{K_n})$ are invertible. Left-multiplying by $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}$ and right-multiplying by $(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}$ yields

$$(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}\mathbf U_n
=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}.$$

Right-multiplying both sides by $\vec e_n^-$ identifies the left-hand side with $\Delta\vec w_\delta$ and the right-hand side with $\mathbf U_n\vec\alpha_{\delta,n}$. Per-sample complexity drops from $O(L^3)$ to $O(LK_n^2+K_n^3)$. Checking the degenerate limit $K_n=1$: $\mathbf G_n=\|\vec x_n\|_2^2$ becomes a scalar and Eq. (6-20) reduces identically to time-domain NLMS with $\varepsilon=\delta$.

Substituting the updated weights $\vec w_n$ back into the same window gives the a posteriori error vector $\vec e_n^+=\vec d_n-\mathbf U_n^\top\vec w_n$:

$$\begin{aligned}
\vec e_n^+&=\vec e_n^--\mu\mathbf G_n\vec\alpha_{\delta,n}\\
&=\bigl[\mathbf I_{K_n}-\mu\mathbf G_n
  (\mathbf G_n+\delta\mathbf I_{K_n})^{-1}\bigr]\vec e_n^-.
\end{aligned}\tag{6-21}$$

Letting $\lambda_i\ge 0$ denote the eigenvalues of symmetric positive semidefinite $\mathbf G_n$, the window error along the $i$-th eigenvector scales by $1-\mu\lambda_i/(\lambda_i+\delta)$: whenever $\lambda_i>0$, $\delta>0$, and $0<\mu<2$, this factor has magnitude strictly less than $1$; whenever linearly dependent regression columns produce $\lambda_i=0$ ($\mathbf U_n\vec v=\vec 0$), the factor remains $1$—confirming that regularization $\delta>0$ ensures numerical solvability without inventing new identifiability information for rank-deficient data (see Exercise [E06-23](#e06-23)).

For engineering state management, higher-order APA ($K>1$) introduces a double-talk window-memory effect: even if weight updates are frozen during double-talk, letting microphone samples $d[n]$ contaminated by near-end speech continue entering the length-$K$ projection observation buffer causes residual double-talk observations to pull weights off course through $\vec e_n^-$ the instant updates resume. Upon exiting double-talk, clear the projection observation buffer (keeping weights and FIR reference history) or gate observation pairs sample by sample.

![Figure 52: Observation constraints and regularized update in affine projection](../figures_en/fig52_affine_projection_geometry.png)

Inspecting Figure 52 (corresponding to the two-tap noiseless non-collinear geometry of Exercise [E06-21](#e06-21)) makes the trajectories of three updates clear in the $(w_0,w_1)$ weight plane:

- The two constraint lines are the current observation hyperplane $2w_0+w_1=5/4$ and the previous observation hyperplane $w_0=1/2$, whose unique intersection is the true path $\vec h^\star=(0.50,0.25)$;
- Starting from the non-collinear point $\vec w^{(0)}=(0.00,0.45)$, $1$-step unregularized NLMS ($K=1,\delta=0,\mu=1$) projects orthogonally onto the current line alone (marked by the right-angle square), landing at $(0.32,0.61)$ with residual Euclidean distance $\sqrt{0.18^2+0.36^2}=\frac{9\sqrt{5}}{50}\approx 0.4025$ to truth;
- $1$-step unregularized APA ($K=2,\delta=0,\mu=1$) solves both lines simultaneously to reach $\vec h^\star=(0.50,0.25)$ in one step; adding diagonal loading ($K=2,\delta=1,\mu=1$) damps the jump to $(0.325,0.525)$ (rounded to $(0.33,0.53)$ in the legend) with residual distance $\sqrt{0.175^2+0.275^2}=\frac{\sqrt{170}}{40}\approx 0.3260$, trading a smaller noiseless step for stronger noise immunity.

**Why does $K=2$ APA pre-whiten colored speech, and why does it amplify noise by $1/(1-\rho^2)$?**

Adjacent colored-speech vectors $\vec x_n$ and $\vec x_{n-1}$ subtend a tiny angle, concentrating nearly all energy along the old direction. By Gram–Schmidt orthogonalization, subtracting the projection of $\vec x_n$ onto $\vec x_{n-1}$ leaves an innovation vector $\vec\phi_n$ strictly orthogonal to $\vec x_{n-1}$.

Consider a first-order autoregressive AR(1) process $x[n]=\rho x[n-1]+u_{\mathrm{in}}[n]$ with $|\rho|<1$ and white innovation variance $\sigma_{\mathrm{in}}^2=(1-\rho^2)\sigma_x^2$. Under this model, $K=2$ APA strips out the redundant component parallel to $\vec x_{n-1}$ and steps along $\vec\phi_n$. While this flattens the colored spectral tilt, it shrinks the denominator energy by $1-\rho^2$, magnifying observation noise in the same ratio.

Consider the unregularized two-column window $\mathbf U_n=[\vec x_n,\vec x_{n-1}]$. Define the empirical projection coefficient $\hat\rho_n\triangleq(\vec x_n^\top\vec x_{n-1})/\|\vec x_{n-1}\|_2^2$ and the orthogonalized innovation vector $\vec\phi_n\triangleq\vec x_n-\hat\rho_n\vec x_{n-1}$ (which satisfies $\vec\phi_n^\top\vec x_{n-1}=0$).

Factor the two-column matrix as $\mathbf U_n=[\vec\phi_n,\vec x_{n-1}]\mathbf T_n$, where the lower-triangular factor is $\mathbf T_n=\begin{bmatrix}1&0\\\hat\rho_n&1\end{bmatrix}$ with inverse $\mathbf T_n^{-1}=\begin{bmatrix}1&0\\-\hat\rho_n&1\end{bmatrix}$.

Because $\vec\phi_n\perp\vec x_{n-1}$, the Gram matrix diagonalizes as $\mathbf G_n=\mathbf T_n^\top\operatorname{diag}(\|\vec\phi_n\|_2^2,\|\vec x_{n-1}\|_2^2)\mathbf T_n$, whose inverse expands to

$$\begin{aligned}
\mathbf G_n^{-1}
&=\mathbf T_n^{-1}\operatorname{diag}\!\bigl(\|\vec\phi_n\|_2^{-2},\,\|\vec x_{n-1}\|_2^{-2}\bigr)(\mathbf T_n^\top)^{-1},\\
(\mathbf T_n^\top)^{-1}
&=(\mathbf T_n^{-1})^\top=\begin{bmatrix}1&-\hat\rho_n\\0&1\end{bmatrix}.
\end{aligned}$$

Substituting into $\Delta\vec w_n=\mu\mathbf U_n\mathbf G_n^{-1}\vec e_n^-$ (writing $\vec e_n^-=[e_0^-,e_1^-]^\top$), canceling $\mathbf T_n\mathbf T_n^{-1}=\mathbf I_2$, and evaluating $(\mathbf T_n^\top)^{-1}\vec e_n^-=[e_0^--\hat\rho_n e_1^-,\;e_1^-]^\top$ gives

$$\begin{aligned}
\Delta\vec w_n
&=\mu[\vec\phi_n,\vec x_{n-1}]
  \begin{bmatrix}
  \|\vec\phi_n\|_2^{-2}&0\\
  0&\|\vec x_{n-1}\|_2^{-2}
  \end{bmatrix}
  (\mathbf T_n^\top)^{-1}\vec e_n^-\\
&=\mu\frac{e_0^--\hat\rho_n e_1^-}{\|\vec\phi_n\|_2^2}\,\vec\phi_n
  +\mu\frac{e_1^-}{\|\vec x_{n-1}\|_2^2}\,\vec x_{n-1}.
\end{aligned}$$

Read each piece: for a long filter ($L\gg 1$) driven by an AR(1) source, $\hat\rho_n\approx\rho$, so the orthogonal direction $\vec\phi_n\approx\vec x_n-\rho\vec x_{n-1}=\vec u_{\mathrm{in},n}$ acts as a first-order pre-whitening filter $(1-\rho z^{-1})$, flattening colored speech into near-white noise and speeding up convergence. Simultaneously, its energy collapses to $\|\vec\phi_n\|_2^2=\|\vec x_n\|_2^2-\hat\rho_n^2\|\vec x_{n-1}\|_2^2\approx(1-\rho^2)L\sigma_x^2$.

Now inspect the single-step mean-square weight perturbation near convergence ($\vec w_{n-1}\approx\vec h$) driven by independent white observation noise $v[n]$ of variance $\sigma_v^2$. Compare single-column NLMS ($K=1$) against two-column APA ($K=2$):

$$\begin{aligned}
\mathbb{E}\!\left[\|\Delta\vec w_n^{(1)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\frac{\mu^2\sigma_v^2}{\|\vec x_n\|_2^2}
  \approx\frac{\mu^2\sigma_v^2}{L\sigma_x^2},\\
\mathbb{E}\!\left[\|\Delta\vec w_{\perp}^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\frac{\mu^2\sigma_v^2}{\|\vec\phi_n\|_2^2}
  \approx\frac{1}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2},\\
\mathbb{E}\!\left[\|\Delta\vec w_n^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\mu^2\sigma_v^2\operatorname{tr}(\mathbf G_n^{-1})
  \approx\frac{2}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2}.
\end{aligned}$$

Line 2 gives the single-sample noise injection along the orthogonal innovation direction $\vec\phi_n$ when the previous residual has already been zeroed ($e_1^-=0$), magnifying variance by $\frac{1}{1-\rho^2}$ over NLMS. Line 3 accounts for two independent noise samples $\vec e_n^-=[v[n],v[n-1]]^\top$, where $\operatorname{tr}(\mathbf G_n^{-1})=\frac{\|\vec x_n\|_2^2+\|\vec x_{n-1}\|_2^2}{\|\vec x_n\|_2^2\|\vec x_{n-1}\|_2^2-(\vec x_n^\top\vec x_{n-1})^2}$ produces the companion factor $\frac{2}{1-\rho^2}$.

Substituting the strongly colored coefficient $\rho=0.98$ from Figure 53 and Exercise [E06-25](#e06-25) shows how steep this penalty becomes: $1-\rho^2=1-0.9604=0.0396$, so noise variance along the orthogonal innovation direction alone amplifies by $1/0.0396\approx 25.25\times$ (about $+14.0\ \mathrm{dB}$), and total two-sample injection reaches roughly $50.5\times$. The failure boundary is clear: raising $K$ from $1$ to $2$ or $4$ on noisy or double-talk devices without also shrinking $\mu$ or increasing $\delta$ pushes the steady-state misadjustment floor above NLMS.

Figure 53 directly verifies both sides of this trade-off via colored-reference learning curves and frozen holdout cost across $K=1,2,4$ (full parameters and audio clips in Exercise [E06-25](#e06-25)):

![Figure 53: Same-source affine projection learning and noisy holdout cost](../figures_en/fig53_affine_projection_learning.png)

- **Figure 53(a)**: Without observation noise, $K=2,4$ APA exploit local decorrelation on a strongly colored AR(1) reference to drop down to machine precision far faster than single-column NLMS ($K=1$);
- **Figure 53(b)**: Once independent observation noise ($\sigma=0.003$) is added under identical $(\mu=0.2,\delta=0.001)$, higher-order APA descends rapidly at first, but inverting ill-conditioned $(\mathbf G_n+\delta\mathbf I)^{-1}$ amplifies noise along differential modes and lifts the steady-state misadjustment floor above $K=1$;
- **Figure 53(c)**: Over the $8000$-sample frozen holdout window after $1.5\ \mathrm{s}$, both clean-echo prediction error and total a priori residual grow with $K$. Practical higher-order APA deployments therefore reduce steady-state step size or increase diagonal loading $\delta$ rather than reusing aggressive $K=1$ tuning.

<a name="sec-6-6-4"></a>

#### 6.6.4 RLS: Changing Update Direction via the Reference Autocorrelation Matrix [★★ Advanced]

Whereas NLMS looks at only $1$ sample and APA looks at a short $K$-sample window, **Recursive Least Squares (RLS)** exponentially weights all historical observations from $i=0$ through the current instant $n$ with forgetting factor $0<\lambda\le 1$, solving exactly for the least-squares minimizer of the entire weighted history at every sample—effectively whitening the gradient by the inverse sample autocorrelation matrix to break free from input spectral ill-conditioning.

Restricting to a real, time-aligned, single-reference causal FIR model of length $L$, we add an explicit quadratic penalty around the initial prior weights $\vec w_{-1}$ ($\delta>0$, matching the initial inverse-covariance convention of [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html)) so that the normal equations remain strictly positive definite even during startup (before $L$ samples arrive or excitation reaches full rank):

$$\begin{aligned}
J_n(\vec w)={}&\sum_{i=0}^{n}\lambda^{n-i}
  (d[i]-\vec w^\top\vec x_i)^2\\
&+\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2.
\end{aligned}\tag{6-22}$$

Why does the prior penalty carry exponent $\lambda^{n+1}$? Think of initial guess $\vec w_{-1}$ as a virtual observation injected one step before startup ($i=-1$); by sample $n$, it has aged $n-(-1)=n+1$ steps, so weighting it by $\lambda^{n+1}$ keeps it on the exact same exponential decay schedule as real observations ($\lambda^{n-i}$).

Setting $\nabla_{\vec w}J_n(\vec w_n)=\vec 0$ yields the normal equations $\mathbf R_n\vec w_n=\vec p_n$. Splitting each exponentially weighted sum into $\lambda$ times the previous sum plus the new sample-$n$ term gives rank-1 recursions for the sample autocorrelation matrix $\mathbf R_n\in\mathbb{R}^{L\times L}$ and cross-correlation vector $\vec p_n\in\mathbb{R}^L$:

$$\begin{aligned}
\mathbf R_{-1}&=\delta\mathbf I_L,\\
\vec p_{-1}&=\delta\vec w_{-1},\\
\mathbf R_n&=\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top,\\
\vec p_n&=\lambda\vec p_{n-1}+\vec x_n d[n],\\
\mathbf P_n&=\mathbf R_n^{-1},\\
\vec w_n&=\mathbf P_n\vec p_n.
\end{aligned}\tag{6-23}$$

Directly inverting $\mathbf R_n$ at every sample would cost $O(L^3)$. Because line 3 of Eq. (6-23) adds a rank-1 outer product $\vec x_n\vec x_n^\top$ to the already invertible matrix $\mathbf A=\lambda\mathbf R_{n-1}$ (whose inverse is $\mathbf A^{-1}=\lambda^{-1}\mathbf P_{n-1}$), we directly apply the **Woodbury (Sherman–Morrison) matrix inversion lemma** from [Chapter 0 §0.3](00_math-foundations.md#sec-0-3) and [Appendix A](16_appendix-symbols-math.md):

$$(\mathbf A+\vec u\vec v^\top)^{-1}
=\mathbf A^{-1}
-\frac{\mathbf A^{-1}\vec u\vec v^\top\mathbf A^{-1}}
      {1+\vec v^\top\mathbf A^{-1}\vec u}.$$

Setting $\vec u=\vec v=\vec x_n$ and defining the intermediate vector $\vec q_n=\mathbf P_{n-1}\vec x_n$ (symmetry of $\mathbf P_{n-1}$ implies $\vec x_n^\top\mathbf P_{n-1}=\vec q_n^\top$), simplify $\mathbf P_n=\mathbf R_n^{-1}$ step by step:

$$\begin{aligned}
\mathbf P_n
&=(\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top)^{-1}\\
&=\lambda^{-1}\mathbf P_{n-1}
  -\frac{\lambda^{-2}\vec q_n\vec q_n^\top}
        {1+\lambda^{-1}\vec x_n^\top\vec q_n}\\
&=\lambda^{-1}\left(\mathbf P_{n-1}
  -\frac{\vec q_n\vec q_n^\top}
        {\lambda+\vec x_n^\top\vec q_n}\right)\\
&=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top),
\end{aligned}$$

where line 3 multiplies numerator and denominator of the fraction by $\lambda$ to clear compound fractions, and line 4 defines the $L\times 1$ gain vector $\vec K_n=\vec q_n/(\lambda+\vec x_n^\top\vec q_n)$. Right-multiplying by $\vec x_n$ and putting both terms over a common denominator verifies $\mathbf P_n\vec x_n=\vec K_n$:

$$\begin{aligned}
\mathbf P_n\vec x_n
&=\lambda^{-1}\left[\vec q_n
  -\vec q_n\frac{\vec x_n^\top\vec q_n}
                {\lambda+\vec x_n^\top\vec q_n}\right]
 =\lambda^{-1}\vec q_n\frac{(\lambda+\vec x_n^\top\vec q_n)-\vec x_n^\top\vec q_n}
                           {\lambda+\vec x_n^\top\vec q_n}\\
&=\lambda^{-1}\vec q_n\frac{\lambda}{\lambda+\vec x_n^\top\vec q_n}
 =\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n}
 =\vec K_n.
\end{aligned}$$

Substituting $\mathbf P_n\vec x_n=\vec K_n$ and $\vec p_n=\lambda\vec p_{n-1}+\vec x_n d[n]$ into $\vec w_n=\mathbf P_n\vec p_n$ expands step by step into the weight recursion:

$$\begin{aligned}
\vec w_n
&=\mathbf P_n(\lambda\vec p_{n-1}+\vec x_n d[n])\\
&=(\mathbf P_{n-1}-\vec K_n\vec q_n^\top)\vec p_{n-1}
  +\vec K_n d[n]\\
&=\vec w_{n-1}
  -\vec K_n\vec x_n^\top(\mathbf P_{n-1}\vec p_{n-1})
  +\vec K_n d[n]\\
&=\vec w_{n-1}+\vec K_n(d[n]-\vec w_{n-1}^\top\vec x_n).
\end{aligned}$$

Collecting the full causal execution order yields the standard RLS recursion requiring $O(L^2)$ compute and $O(L^2)$ memory per sample (instructional implementation in the [standard RLS kernel](../codes/chapters/ch06/core/aec_rls.py); complex frequency-domain extensions must first fix conjugate inner-product conventions):

$$\begin{aligned}
\vec q_n&=\mathbf P_{n-1}\vec x_n,\\
\vec K_n&=\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n},\\
\hat y_n^-&=\vec w_{n-1}^\top\vec x_n,\\
e_n^-&=d[n]-\hat y_n^-,\\
\vec w_n&=\vec w_{n-1}+\vec K_n e_n^-,\\
\mathbf P_n&=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top).
\end{aligned}\tag{6-24}$$

**Two-tap anchor hand calculation (cross-checking recursion against batch normal equations).** Take $L=2$, forgetting factor $\lambda=1/2$, initial regularization $\delta=1$, and zero initial prior $\vec w_{-1}=\vec 0$ (hence $\mathbf P_{-1}=\mathbf I_2$). Feed two observations: at $n=0$, $\vec x_0=[1,0]^\top, d[0]=1$; at $n=1$, $\vec x_1=[1,1]^\top, d[1]=2$ (corresponding to reference sequence $x[-1]=0,x[0]=1,x[1]=1$):

1. **Step $n=0$ recursion**: $\vec q_0=\mathbf I_2[1,0]^\top=[1,0]^\top$, denominator $1/2+1=3/2$, gain $\vec K_0=[2/3,0]^\top$; a priori prediction $\hat y_0^-=0$ and residual $e_0^-=1$, so $\vec w_0=[2/3,0]^\top$ and the inverse correlation matrix updates from $2\operatorname{diag}(1-2/3,1)$ to $\mathbf P_0=\operatorname{diag}(2/3,2)$. The second diagonal entry inflated from $1$ to $2$ because tap $1$ received zero excitation at $n=0$ while the prior penalty was halved by $\lambda=1/2$, doubling its uncertainty.
2. **Step $n=1$ recursion**: $\vec q_1=\mathbf P_0[1,1]^\top=[2/3,2]^\top$, denominator $1/2+(2/3+2)=19/6$, gain $\vec K_1=[2/3,2]^\top/(19/6)=[4/19,12/19]^\top$, and outer product $\vec K_1\vec q_1^\top=\frac{1}{57}\begin{bmatrix}8&24\\24&72\end{bmatrix}$. With a priori prediction $\hat y_1^-=2/3$ and residual $e_1^-=2-2/3=4/3$, weights and inverse correlation update to

    $$\begin{aligned}
    \vec w_1
    &=\begin{bmatrix}2/3\\0\end{bmatrix}
      +\frac{4}{3}\begin{bmatrix}4/19\\12/19\end{bmatrix}
    =\begin{bmatrix}18/19\\16/19\end{bmatrix},\\
    \mathbf P_1
    &=2\left(\operatorname{diag}(2/3,2)
      -\frac{1}{57}\begin{bmatrix}8&24\\24&72\end{bmatrix}\right)
    =\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}.
    \end{aligned}$$

3. **Independent batch normal-equation cross-check**: Returning to Eq. (6-23) to accumulate both samples and the prior directly gives $\vec p_1=\frac{1}{2}[1,0]^\top+[2,2]^\top=[5/2,2]^\top$ and

    $$\begin{aligned}
    \mathbf R_1
    &=\frac{1}{4}\mathbf I_2
      +\frac{1}{2}\begin{bmatrix}1&0\\0&0\end{bmatrix}
      +\begin{bmatrix}1&1\\1&1\end{bmatrix}
    =\begin{bmatrix}7/4&1\\1&5/4\end{bmatrix},\\
    \mathbf R_1^{-1}
    &=\frac{16}{19}\begin{bmatrix}5/4&-1\\-1&7/4\end{bmatrix}
    =\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}
    =\mathbf P_1,
    \end{aligned}$$

    with determinant $\det\mathbf R_1=\frac{35}{16}-1=\frac{19}{16}$, yielding $\mathbf R_1^{-1}\vec p_1=[18/19,16/19]^\top=\vec w_1$. Both routes agree identically (see the [two-tap RLS verification demo](../codes/chapters/ch06/aec_rls_demo.py)).

#### Forgetting, Double-Talk, and Engineering Boundaries of RLS [★★ Advanced]

To quantify the time span of the forgetting factor $\lambda$, consider the most recent $J$ accepted updates, where the $j$-th sample from newest to oldest receives weight $a_j=\lambda^j$ ($j=0,\ldots,J-1$). Define the total weight $A_J$ and the squared-concentration effective sample count $N_{\mathrm{eff},J}$ (compare the timescale definitions in [MathWorks Online Recursive Estimation Documentation](https://www.mathworks.com/help/ident/ref/recursiveleastsquaresestimator.html)):

$$\begin{aligned}
A_J&=\sum_{j=0}^{J-1}a_j,\\
N_{\mathrm{eff},J}&=\frac{A_J^2}{\sum_{j=0}^{J-1}a_j^2},\\
A_\infty&=\frac{1}{1-\lambda},\\
N_{\mathrm{eff},\infty}&=\frac{1+\lambda}{1-\lambda}.
\end{aligned}\tag{6-25}$$

For $0<\lambda<1$ under continuous updates, geometric-series summation yields the closed-form asymptotic limits in the last two lines: e.g., at $\lambda=0.99$, $A_\infty=100$ and $N_{\mathrm{eff},\infty}=199$; converting to physical seconds requires multiplying by the actual update period (see Exercise [E06-09](#e06-09)). A quick equal-weight check confirms why $N_{\mathrm{eff},J}=A_J^2/\sum a_j^2$ measures effective sample count: if $M$ samples share identical weight $a_j=c>0$, then $A_M=Mc$ and $\sum a_j^2=Mc^2$, giving $(Mc)^2/(Mc^2)=M$ regardless of scale $c$ (matching $A_J=N_{\mathrm{eff},J}=J$ at $\lambda=1$).

Deploying standard full-matrix RLS directly in real acoustic echo cancellation confronts four hard barriers:

- **Double-talk fragility**: Near-end speech $s[n]$ entering $e_n^-$ is fitted efficiently into the path weights via $\vec K_n$, demanding airtight double-talk freezing;
- **Covariance windup during silence**: When the far end is silent ($\vec x_n=\vec 0$), $\vec K_n=\vec 0$ leaves weights untouched, yet $\mathbf P_n=\lambda^{-1}\mathbf P_{n-1}$ divides by $\lambda<1$ every step and grows exponentially, triggering violent overshoot once playback resumes; forgetting must therefore pause during silence or $\mathbf P_n$ must be upper-bounded;
- **Loss of positive definiteness in finite precision**: The final line of Eq. (6-24) subtracts two positive semidefinite matrices, so accumulated floating-point rounding can break symmetry or introduce negative eigenvalues (robust variants instead propagate square-root QR / Householder factors);
- **Quadratic memory and compute wall**: At $L=4096$, a single double-precision $\mathbf P_n$ occupies $4096^2\times 8=128\ \mathrm{MiB}$ of RAM and demands tens of millions of MACs per sample; full-matrix RLS is thus confined to very low-order modules or offline benchmarks, while long-path second-order tracking moves to the frequency-domain Kalman filter next.

<a name="sec-6-6-5"></a>

#### 6.6.5 Kalman Filtering and PBFDKF: Modeling Path Drift and Observation Uncertainty Simultaneously [★★ Advanced]

NLMS, APA, and RLS all lack an intrinsic knob separating "the acoustic path itself changed" from "the near-end talker started speaking": cranking up their step size or forgetting factor to track path jumps lets double-talk corrupt the weights, whereas turning it down to protect double-talk slows path tracking. **Kalman path estimation and the Frequency-Domain Kalman Filter (FDKF; [Enzner & Vary, *Signal Processing*, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013) and the [author's State-Space FDAF overview page](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html))** explicitly model the unknown echo taps as a stochastic state process, decoupling "path-drift uncertainty" from "microphone observation-interference uncertainty" via two separate second-order statistics.

Picture FDKF as fitting every frequency bin with **two suspicion meters**: the first gauge, path uncertainty $P_m^-$, climbs when old weights look untrustworthy after a room change; the second gauge, observation-interference variance $\Psi_m$, spikes when the microphone signal looks contaminated by local speech. The Kalman gain works like an automatic throttle driven by their ratio: double-talk spikes $\Psi_m$ and smoothly brakes updates into a soft freeze, whereas a path jump raises $P_m^-$ and opens the throttle for rapid reconvergence.

To expose the physical division of labor between these two noise sources, write the time-domain state-space equations for an aligned, real, length-$L$ echo path: let $\vec h_n\in\mathbb{R}^L$ denote the true path at sample $n$, $a$ a state-transition damping factor (typically $a\lesssim 1$ or $a=1$), $\Delta\vec h_n$ a zero-mean process perturbation vector, and $s[n],v[n]$ the near-end speech and background noise:

$$\begin{aligned}
\vec h_n&=a\vec h_{n-1}+\Delta\vec h_n,\\
d[n]&=\vec x_n^\top\vec h_n+s[n]+v[n].
\end{aligned}\tag{6-26}$$

Line 1 models path drift or sudden changes; line 2 explains why the microphone observation differs from the echo replica. Process covariance $\mathbf Q=\operatorname{Cov}(\Delta\vec h_n)$ and observation-interference variance $\Psi=\operatorname{Var}(s[n]+v[n])$ govern two completely distinct physical phenomena—never confuse $\Psi$ with the reference autocorrelation matrix $\mathbf R_n$ of RLS.

Increasing $\mathbf Q$ expresses reduced trust in the old path estimate (e.g., when device movement or door motion occurs, opening up step size for rapid reconvergence); increasing $\Psi$ expresses reduced trust in the current microphone observation (e.g., when the near-end talker speaks during double-talk, smoothly tightening step size to safeguard existing weights). Of course, real speech exhibits strong short-time correlation and human motion is not stationary white Gaussian noise; Eq. (6-26) serves as an engineering working model for assigning second-order weights (real short-FIR instructional code in the [matrix Kalman kernel](../codes/chapters/ch06/core/aec_kalman_matrix.py)).

The equations below give a hand-verifiable per-bin **scalar diagonal-approximation** recursion. Omitting bin index $k$, at block $m$ let $W_m$ be the complex path estimate, $P_m\ge 0$ its error variance, $\Phi_m\ge 0$ the process variance, and $\Psi_m>0$ the observation-interference variance.

Assuming aligned reference spectrum $X_m$ is known and process/observation perturbations are zero-mean and mutually uncorrelated as well as uncorrelated with prior error, the gain $K_m$ below is the strictly linear MMSE complex gain using only the current complex innovation $E_m$ without augmenting its conjugate $E_m^*$. If all variables are jointly proper complex Gaussian, it is simultaneously globally conditional-MMSE optimal (for augmented widely linear bounds on improper complex distributions, see [Dini & Mandic, SSPD 2010](https://www.commsp.ee.ic.ac.uk/~mandic/research/WL_Complex_Stuff/Dini_Mandic_Augmented_Kalman_Filter_Analysis_SSPD_2010.pdf)):

$$\begin{aligned}
\hat W_m^-&=aW_{m-1},\\
P_m^-&=|a|^2P_{m-1}+\Phi_m,\\
E_m&=D_m-X_m\hat W_m^-,\\
K_m&=\frac{P_m^-X_m^*}{|X_m|^2P_m^-+\Psi_m},\\
W_m&=\hat W_m^-+K_mE_m,\\
P_m&=(1-K_mX_m)P_m^-.
\end{aligned}\tag{6-27}$$

Trace the physical feedback loop in Eq. (6-27) line by line: lines 1–2 form the **time-prediction step**, scaling prior variance by $|a|^2$ and adding process variance $\Phi_m$ to yield prior uncertainty $P_m^-$; line 3 computes the complex innovation $E_m$, whose total innovation variance is $S_m=|X_m|^2P_m^-+\Psi_m$.

The Kalman gain $K_m$ in line 4 follows step by step from complex Wirtinger differentiation ([Chapter 0 §0.4](00_math-foundations.md#sec-0-4)). Write the prior path error as $\widetilde W_m^-=W_{\mathrm{true}}-\hat W_m^-$ and the total zero-mean uncorrelated observation interference as $U_m=S_m^{\mathrm{near}}+V_m$. Substituting $E_m=X_m\widetilde W_m^-+U_m$ into the posterior error $\widetilde W_m=(1-K_mX_m)\widetilde W_m^--K_mU_m$ and taking the expected squared magnitude gives the posterior mean-square error:

$$P_m(K_m)=|1-K_mX_m|^2P_m^-+|K_m|^2\Psi_m.$$

Holding $K_m$ fixed, differentiate with respect to the conjugate variable $K_m^*$ and set the partial derivative to zero:

$$\begin{aligned}
\frac{\partial P_m}{\partial K_m^*}
&=-(1-K_mX_m)X_m^*P_m^-+K_m\Psi_m=0\\
\Longrightarrow\quad
K_m\bigl(|X_m|^2P_m^-+\Psi_m\bigr)&=P_m^-X_m^*.
\end{aligned}$$

Dividing both sides by the positive real innovation variance $S_m=|X_m|^2P_m^-+\Psi_m$ yields line 4 of Eq. (6-27), $K_m=P_m^-X_m^*/S_m$ (so $K_m S_m=P_m^-X_m^*$). Expanding $P_m(K_m)$ term by term and substituting this relation gives:

$$\begin{aligned}
P_m(K_m)
&=P_m^--K_m X_m P_m^--K_m^* X_m^* P_m^-+|K_m|^2 S_m\\
&=P_m^--K_m X_m P_m^--K_m^*\bigl(X_m^* P_m^--K_m S_m\bigr)\\
&=(1-K_m X_m)P_m^-.
\end{aligned}$$

Here $|K_m|^2 S_m=K_m^*(K_m S_m)$ cancels the **conjugate** cross term $-K_m^* X_m^* P_m^-$ identically, leaving $P_m^--K_m X_m P_m^-$ and establishing line 6. Multiplying numerator and denominator of $K_m$ by $X_m$ shows $K_m X_m=|X_m|^2P_m^-/S_m\in[0,1)$, equal to the real share of path-mismatch variance within the total innovation variance.

Under low-noise far-end single-talk ($\Psi_m\ll |X_m|^2P_m^-$), $K_m\approx X_m^*/|X_m|^2=1/X_m$, behaving like frequency-domain normalized updates with $\mu\to 1$; during double-talk when observation-interference variance rises so $\Psi_m\gg |X_m|^2P_m^-$, $K_m\to 0$, softly gating updates closed, while the final line shrinks posterior error variance by $(1-K_m X_m)$.

Conversely, during an abrupt echo-path change, although the a priori residual jumps sharply, $K_m$ in Eq. (6-27) does not contain $E_m$ explicitly—so process variance $\Phi_m$ must be boosted or covariance reset to raise the gain and recapture the path rapidly. For practical tuning under a first-order Markov transition $W_m=aW_{m-1}+\Delta W_m$ ($|a|<1$), equating stationary variances $\mathbb{E}[|W_m|^2]=|a|^2\mathbb{E}[|W_{m-1}|^2]+\Phi_m$ gives the classical [Enzner & Vary (2006)](https://doi.org/10.1016/j.sigpro.2005.09.013) process-noise rule:

$$\hat\Phi_m(k)=(1-|a|^2)\,\mathbb{E}[|W_m(k)|^2]
\approx(1-|a|^2)\,|W_m(k)|^2,$$

with damping factor $a\in[0.99,0.9999]$ typically balancing slow path-drift tracking speed against steady-state variance.

**Why can't we plug the raw current-frame residual power $|E_m|^2$ straight in as $\Psi_m$?** Writing the prior path error as $\widetilde W_m^-=W_{\mathrm{true}}-\hat W_m^-$, the total variance of innovation $E_m=X_m\widetilde W_m^-+S_m^{\mathrm{near}}+V_m$ is $S_m=|X_m|^2P_m^-+\Psi_m$, mixing "unconverged path mismatch $|X_m|^2P_m^-$" together with "near-end speech plus noise $\Psi_m$."

Even under the single-frame circular complex Gaussian log-likelihood $\ln S_m+|E_m|^2/S_m$ with known $P_m^-$ and $X_m$, constrained maximum likelihood over $\Psi_m\ge 0$ gives $\hat\Psi_m=\max(0,|E_m|^2-|X_m|^2P_m^-)$—one must first subtract the prediction-error floor explained by path uncertainty, and combine cross-frame smoothing, double-talk coherence, and path-change detectors to estimate $\Phi_m$ and $\Psi_m$ reliably.

This resolves an apparent puzzle in Exercise [E06-31](#e06-31), where substituting raw $|e|^2$ still protects double-talk well: once the filter has converged ($|X_m|^2P_m^-$ is tiny) and strong double-talk hits, $|E_m|^2$ and $|E_m|^2-|X_m|^2P_m^-$ barely differ. Plugging in raw $|E_m|^2$ fails during cold start or single-talk path jumps, where large path-mismatch residuals get misread as double-talk and falsely lock adaptation. Two minimal numerical cases illustrate this:

- Fixing $X=1, P^-=1$: under far-end single-talk with $\Psi=0.01$, $K=1/1.01\approx 0.990$, absorbing innovation nearly at full speed; under double-talk with $\Psi=10$, $K=1/11\approx 0.091$, automatically throttling gain down to roughly $9.2\%$ of its single-talk level;
- Fixing $X=1, P^-=1, \Psi=1$: whether innovation $E$ equals $0$ or jumps to $10$, Eq. (6-27) keeps $K\equiv 1/2$; only when an external detector flags a path change and raises prior variance to $P^-=4$ does the gain climb to $K=4/5=0.8$.

**Full scalar round-trip and complex-conjugate check.** Set real parameters $W_{m-1}=0.2$, $P_{m-1}=0.5$, $a=1$, $\Phi_m=0.1$, $X_m=2$, $D_m=1.4$, and $\Psi_m=0.4$ (cross-check with the [scalar Kalman demo](../codes/chapters/ch06/aec_kalman_scalar_demo.py)):

1. **Prediction and innovation**: $\hat W_m^-=0.2$, $P_m^-=0.5+0.1=0.6=3/5$; innovation $E_m=1.4-2\times 0.2=1.0$, innovation variance $S_m=2^2\times 0.6+0.4=2.8=14/5$;
2. **Gain and posterior state**:

    $$\begin{aligned}
    K_m&=\frac{0.6\times 2}{2.8}
       =\frac{3}{7}\approx 0.4286,\\
    W_m&=0.2+\frac{3}{7}\times 1.0
       =\frac{22}{35}\approx 0.6286,\\
    P_m&=\left(1-\frac{6}{7}\right)\frac{3}{5}
       =\frac{3}{35}\approx 0.0857.
    \end{aligned}$$

    Without premature rounding, these exact fractions reduce the a posteriori residual on the same observation to $1.4-2\times(22/35)=1/7\approx 0.1429$. Under a double-talk hypothesis raising $\Psi_m$ from $0.4$ to $4$, the gain shrinks from $3/7$ to $3/16$ and the posterior weight moves only slightly to $31/80$.

    Note two critical edge cases: mistakenly initializing $P_0^-=0$ with $\Phi_m=0$ forces $K_m\equiv 0$ for any $\Psi_m>0$, permanently freezing an erroneous initial weight; and at a complex bin with pure-imaginary reference $X=\mathrm{j}$ and $P^-=\Psi=1$, the conjugate $X^*=-\mathrm{j}$ in Eq. (6-27) yields $K=(-\mathrm{j})/(1+1)=-\mathrm{j}/2$ (ensuring $KX=(-\mathrm{j}/2)\mathrm{j}=+1/2>0$), whereas omitting conjugation produces $+\mathrm{j}/2$ and triggers divergence.

![Figure 33: State and update control across IPNLMS, RLS, and Kalman filtering](../figures_en/fig33_aec_four_methods.png)

Inspecting the three panels of Figure 33 compares side by side how IPNLMS, RLS, and Kalman filtering reshape adaptive updates:

- **Figure 33(a)**: Displays the two-tap IPNLMS hand calculation from §6.6.2 with negligible regularization ($\hat{\vec w}=[0.8,0.2]^\top$), tracing each tap's share $g_l$ as $\kappa$ moves from $-1$ (uniform $[0.5,0.5]$) through $0$ (balanced $[0.65,0.35]$) to $+1$ (purely proportionate $[0.8,0.2]$);
- **Figure 33(b)**: Displays the two-tap RLS hand calculation from §6.6.4, showing the inverse correlation matrix evolving from diagonal $\mathbf P_0=\operatorname{diag}(2/3,2)$ to coupled matrix $\mathbf P_1$ with negative off-diagonal entry $-16/19$;
- **Figure 33(c)**: Fixes scalar reference $X=1$ (dimensionless) and uses three bars to compare the Kalman gain $K=P^-/(P^-+\Psi)$ across three statistical regimes (Bayesian state-space recursion background in [Chapter 0 §0.5](00_math-foundations.md#sec-0-5)): "baseline" ($P^-=1,\Psi=1$) yields $K=0.500$, "assumed double-talk" ($P^-=1,\Psi=10$) contracts to $K\approx 0.091$, and "assumed path jump" ($P^-=4,\Psi=1$) expands to $K=0.800$.

**From scalar to full matrix state: what does diagonal approximation lose, and why use Joseph covariance updates?** In the full time-domain matrix model with state-transition matrix $\mathbf A\in\mathbb{R}^{L\times L}$, process covariance $\mathbf Q$, and scalar observation-interference variance $\Psi$, define the path estimation error $\vec\delta_n=\vec h_n-\hat{\vec h}_n$ and its error covariance matrix $\mathbf P_n=\mathbb{E}[\vec\delta_n\vec\delta_n^\top]$ (distinct in meaning from the inverse sample correlation matrix $\mathbf P_n=\mathbf R_n^{-1}$ of Eqs. (6-23)–(6-24) and distinct in dimension from the scalar variance $P_m$ of Eq. (6-27)). The complete real Kalman recursion reads:

$$\begin{aligned}
\hat{\vec h}_n^-&=\mathbf A\hat{\vec h}_{n-1},\\
\mathbf P_n^-&=\mathbf A\mathbf P_{n-1}\mathbf A^\top+\mathbf Q,\\
S_n&=\vec x_n^\top\mathbf P_n^-\vec x_n+\Psi,\\
\vec K_n&=\mathbf P_n^-\vec x_n/S_n,\\
e_n^-&=d[n]-\vec x_n^\top\hat{\vec h}_n^-,\\
\hat{\vec h}_n&=\hat{\vec h}_n^-+\vec K_n e_n^-,\\
\mathbf B_n&=\mathbf I_L-\vec K_n\vec x_n^\top,\\
\mathbf P_n&=\mathbf B_n\mathbf P_n^-\mathbf B_n^\top\\
           &\quad+\vec K_n\Psi\vec K_n^\top.
\end{aligned}\tag{6-28}$$

Look closely at the **Joseph stabilized covariance form** in the final two lines of Eq. (6-28), which offers both transparent physical accounting and vital numerical stability: writing prior error $\vec\delta_n^-=\vec h_n-\hat{\vec h}_n^-$, posterior error $\vec\delta_n=\vec h_n-\hat{\vec h}_n$, and total observation interference $u_n=s[n]+v[n]$, substituting $e_n^-=\vec x_n^\top\vec\delta_n^-+u_n$ into $\vec\delta_n=\vec\delta_n^--\vec K_n e_n^-$ gives $\vec\delta_n=\mathbf B_n\vec\delta_n^--\vec K_n u_n$.

If $\vec K_n$ is fixed conditional on the same pre-update information, and prior error and current interference are conditionally zero-mean and uncorrelated with covariances $\mathbf P_n^-$ and $\Psi$, the posterior error covariance equals the sum of these two positive semidefinite forms. The gain may be suboptimal, yet arbitrary dependence on the current innovation does not permit substituting unconditional second moments unchanged: $\mathbf B_n\mathbf P_n^-\mathbf B_n^\top$ is the residual path uncertainty compressed by the current observation, and $\vec K_n\Psi\vec K_n^\top$ is the observation-interference variance newly injected into the weights along $\vec K_n$.

When double-talk gating or variance estimation uses the current residual, $\vec K_n$ can depend on the current error and interference and cannot be pulled outside their expectation as a constant. The Joseph expression still defines a nominal positive semidefinite covariance recursion, while agreement with true error covariance requires separate validation.

When $\vec K_n$ equals the theoretical optimum $\mathbf P_n^-\vec x_n/S_n$, exact arithmetic permits cancellation of the expanded quadratic terms to give the shorthand $(\mathbf I_L-\vec K_n\vec x_n^\top)\mathbf P_n^-$. In finite precision, matrix subtraction in the shorthand can lose symmetry or generate negative eigenvalues. The Joseph expression is a sum of two positive semidefinite congruence forms in exact arithmetic, preserving real symmetry and positive semidefiniteness and reducing the numerical risk of that subtraction; this does not guarantee positive semidefiniteness under arbitrary floating-point operations.

A two-tap hand check (see the [two-tap matrix Kalman demo](../codes/chapters/ch06/aec_kalman_matrix_demo.py)) shows what off-diagonal cross-tap covariances capture: set $\mathbf A=\mathbf I_2, \mathbf Q=\mathbf 0, \Psi=1$, prior $\hat{\vec h}^-=\vec 0$ and $\mathbf P^-=\operatorname{diag}(1,4)$, and first observation $\vec x=[1,1]^\top, d=3$. Equation (6-28) yields innovation variance $S=6$, gain $\vec K=[1/6,2/3]^\top$, posterior path $\hat{\vec h}=[1/2,2]^\top$, and Joseph posterior covariance $\mathbf P$ with diagonal entries $5/6, 4/3$ and off-diagonal entry $-2/3$. Observing $h_0+h_1\approx 3$ ties the sum of the two taps together, creating a negative off-diagonal correlation $-2/3$ even from a diagonal prior.

If the next sample arrives along the differential mode $\vec x_{\mathrm{next}}=[-1,1]^\top$, the full matrix yields innovation variance $[-1,1]\mathbf P[-1,1]^\top+1=9/2=4.5$ (reflecting high residual uncertainty along the unobserved differential direction); dropping off-diagonal entries under a diagonal approximation yields only $(5/6+4/3)+1=19/6\approx 3.167$, underestimating uncertainty along the differential mode.

Note also the **exact algebraic bridge between RLS and time-domain matrix Kalman filtering**: setting static transition $\mathbf A=\mathbf I_L$, normalized unit observation variance $\Psi=1$, and prior covariance inflation $\mathbf P_n^-=\lambda^{-1}\mathbf P_{n-1}$ (equivalently choosing adaptive process noise $\mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$, with $\mathbf Q_n=\mathbf 0$ when $\lambda=1$) turns the Kalman gain in Eq. (6-28) into

$$\begin{aligned}
\vec K_n
&=\frac{\lambda^{-1}\mathbf P_{n-1}\vec x_n}
       {1+\lambda^{-1}\vec x_n^\top\mathbf P_{n-1}\vec x_n}
=\frac{\mathbf P_{n-1}\vec x_n}
      {\lambda+\vec x_n^\top\mathbf P_{n-1}\vec x_n},
\end{aligned}$$

matching the RLS gain of Eq. (6-24) identically after multiplying numerator and denominator by $\lambda$.

**Partitioned-Block Frequency-Domain Kalman Filtering (PBFDKF): full unpacking from dense master equations to practical recursion.**

Applying full time-domain matrix Kalman filtering to long reverberant paths requires an $O(L^2)$ covariance matrix, which is prohibitive in real time. Splitting the path into $P$ frequency-domain partitions ([Kuech, Mabande & Enzner, ICASSP 2014](https://doi.org/10.1109/ICASSP.2014.6853806)), picture the exact $2NP\times 2NP$ prior covariance $\mathbf P_m^-$ as a $P\times P$ checkerboard whose tiles are each $2N\times 2N$ bin-correlation matrices.

Inverting that entire checkerboard costs $O((2NP)^2)$; PBFDKF breaks the bottleneck by retaining only the main diagonal strip—one scalar variance $P_{p,m}^-(k)$ per partition and frequency bin—and accounting for overlap-save windowing through the single factor $\frac{N}{2N}=\frac{1}{2}$, collapsing dense matrix inversion into scalar per-bin arithmetic.

The derivation below reuses the overlap-save selector $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]$ from §6.2.2, DFT orthogonality $\mathbf F^H=2N\,\mathbf F^{-1}$, the valid-region projector $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$, and Parseval's energy relation ([Chapter 0 §0.2](00_math-foundations.md#sec-0-2)).

First stack all partition frequency weights into $\vec w_m=[\vec W_{0,m}^\top,\ldots,\vec W_{P-1,m}^\top]^\top\in\mathbb{C}^{2NP}$.

Define the $p$-th block observation operator $\mathbf H_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\in\mathbb{C}^{N\times 2N}$, and stack $\mathbf H_m=[\mathbf H_{0,m},\ldots,\mathbf H_{P-1,m}]\in\mathbb{C}^{N\times 2NP}$ mapping frequency-domain weights to the valid time-domain block $\vec d_m\in\mathbb{R}^N$. With valid time-domain interference covariance $\mathbf\Psi_m\succ\mathbf 0$, the dense master equations (including posterior covariance update) read:

$$\begin{aligned}
\hat{\vec w}_m^-&=\mathbf A\hat{\vec w}_{m-1},\\
\mathbf P_m^-&=\mathbf A\mathbf P_{m-1}\mathbf A^H+\mathbf Q,\\
\vec e_m^-&=\vec d_m-\mathbf H_m\hat{\vec w}_m^-,\\
\mathbf S_m&=\mathbf H_m\mathbf P_m^-\mathbf H_m^H+\mathbf\Psi_m,\\
\mathbf K_m&=\mathbf P_m^-\mathbf H_m^H\mathbf S_m^{-1},\\
\hat{\vec w}_m&=\hat{\vec w}_m^-+\mathbf K_m\vec e_m^-,\\
\mathbf P_m&=(\mathbf I_{2NP}-\mathbf K_m\mathbf H_m)\mathbf P_m^-.
\end{aligned}\tag{6-29}$$

Read the dimensions and properties of Eq. (6-29): $\mathbf A$, $\mathbf P_m^-$, and $\mathbf P_m$ are $2NP\times 2NP$; the time-domain innovation covariance $\mathbf S_m$ is $N\times N$ real symmetric positive definite; and the Kalman gain $\mathbf K_m$ is $2NP\times N$. In finite precision, line 7 can also be written in Hermitian Joseph form $\mathbf P_m=(\mathbf I-\mathbf K_m\mathbf H_m)\mathbf P_m^-(\mathbf I-\mathbf K_m\mathbf H_m)^H+\mathbf K_m\mathbf\Psi_m\mathbf K_m^H$.

Following [Enzner & Vary (2006)](https://doi.org/10.1016/j.sigpro.2005.09.013) and [Kuech et al. (2014)](https://doi.org/10.1109/ICASSP.2014.6853806), approximate the prior covariance as block-diagonal—retaining only the scalar prior variance $P_{p,m}^-(k)=|a|^2 P_{p,m-1}(k)+\Phi_{p,m}(k)$ at partition $p$, bin $k$—and transform the left zero-padded residual into $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$. Complete the reduction in four explicit steps:

1. **Idempotence of projector $\mathbf C$ and adjoint observation operator**: Reusing $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$, $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$, and $\mathbf F^H=2N\,\mathbf F^{-1}$, verify that $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ is idempotent and Hermitian with constant diagonal $C_{kk}=\frac{1}{2N}\sum_{r=N}^{2N-1}1=\frac{N}{2N}$ (more generally $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$ for hop $R_{\mathrm{hop}}$ and DFT size $M_{\mathrm{DFT}}$):

    $$\begin{aligned}
    \mathbf C^2&=\mathbf F\mathbf J_{\mathrm{os}}^\top
      (\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top)
      \mathbf J_{\mathrm{os}}\mathbf F^{-1}=\mathbf C=\mathbf C^H,\\
    \mathbf H_{p,m}^H&=\operatorname{diag}(\vec X_{m-p}^*)\,
      (\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\\
      &=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top,\\
    \mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf H_{p,m}
      &=\mathbf C\operatorname{diag}(\vec X_{m-p}),\\
    \mathbf H_{p,m}^H\mathbf J_{\mathrm{os}}\mathbf F^H
      &=\operatorname{diag}(\vec X_{m-p}^*)\mathbf C.
    \end{aligned}$$

2. **Prove $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C^2$ and map the innovation covariance**: Define the left zero-padded DFT-domain innovation covariance $\mathbf S_m^{\mathrm{DFT}}\triangleq\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m\mathbf J_{\mathrm{os}}\mathbf F^H$ and diagonal power matrix $\mathbf D\triangleq\operatorname{diag}(d_0,\ldots,d_{2N-1})$ with $d_k=\sum_{q=0}^{P-1}|X_{m-q}(k)|^2 P_{q,m}^-(k)$. Under the block-diagonal prior, $\mathbf H_m\mathbf P_m^-\mathbf H_m^H=\sum_{q=0}^{P-1}\mathbf H_{q,m}\operatorname{diag}(\vec P_{q,m}^-)\mathbf H_{q,m}^H$; sandwiching with $\mathbf F\mathbf J_{\mathrm{os}}^\top$ and $\mathbf J_{\mathrm{os}}\mathbf F^H$ and inserting Step 1's last two identities turns each term into $\mathbf C\operatorname{diag}(|\vec X_{m-q}|^2\odot\vec P_{q,m}^-)\mathbf C$, whose sum over $q$ collapses into $\mathbf C\mathbf D\mathbf C$, yielding:

    $$\mathbf S_m^{\mathrm{DFT}}
    =\mathbf C\mathbf D\mathbf C
      +\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf\Psi_m\mathbf J_{\mathrm{os}}\mathbf F^H.$$

    Because $\mathbf C=\mathbf C^H$ is a circulant kernel concentrated near its main diagonal, assuming a smooth spectrum $d_j\approx d_k$ across the main lobe approximates commutation as $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C^2=\mathbf D\mathbf C$. Checking the $(k,k)$ diagonal entry explicitly:

    $$\begin{aligned}
    (\mathbf C\mathbf D\mathbf C)_{kk}
    &=\sum_{j=0}^{2N-1}C_{kj}\,d_j\,C_{jk}
     =\sum_{j=0}^{2N-1}|C_{kj}|^2\,d_j\\
    &\approx d_k\sum_{j=0}^{2N-1}|C_{kj}|^2
     =d_k\,(\mathbf C^2)_{kk}
     =d_k\,C_{kk}
     =\frac{N}{2N}\,d_k.
    \end{aligned}$$

    This explains why the overlap ratio enters once as $\frac{N}{2N}$ rather than $(\frac{N}{2N})^2$: idempotence $\mathbf C^2=\mathbf C$ merges the two projectors into a single $\frac{N}{2N}$. Thus the diagonal entry is $S_m^{\mathrm{DFT}}(k)\approx\frac{N}{2N}d_k+\Psi_m^{\mathrm{DFT}}(k)$.

3. **Prove the DFT Parseval scaling factor $N$ and per-partition Kalman gain**: Why does a factor $N$ appear when approximating $\mathbf S_m^{-1}$ in the DFT domain? Test the white-noise case $\mathbf S_m=\sigma_S^2\mathbf I_N$: using $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^H=2N\,\mathbf C$ gives $S_m^{\mathrm{DFT}}(k)=2N\sigma_S^2 C_{kk}=N\sigma_S^2$ (by Parseval's sum for the unnormalized DFT, summing $N$ independent samples with unit-modulus twiddle factors multiplies bin variance by $N$).

    Therefore, inverting $\mathbf S_m^{-1}=\sigma_S^{-2}\mathbf I_N$ requires multiplying back by $N$ to cancel the $N$ inside $S_m^{\mathrm{DFT}}(k)=N\sigma_S^2$, giving $\mathbf F\mathbf J_{\mathrm{os}}^\top(\sigma_S^{-2}\mathbf I_N)\vec e_m^-=\frac{N}{N\sigma_S^2}\vec E_m^-=N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$.

    For a stationary smoothly varying spectrum, $S_m^{\mathrm{DFT}}(k)\approx N S_e(k)$ likewise yields the diagonal inversion approximation $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\approx N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$. Taking partition $p$ of Eq. (6-29) line 5, $\mathbf K_{p,m}=\operatorname{diag}(\vec P_{p,m}^-)\mathbf H_{p,m}^H\mathbf S_m^{-1}$, and inserting Step 1's $\mathbf H_{p,m}^H=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top$ merges $\frac{1}{2N}$ and $N$ into $\frac{N}{2N}$:

    $$\begin{aligned}
    \mathbf K_{p,m}\vec e_m^-
    &=\frac{1}{2N}\operatorname{diag}\!\bigl(\vec P_{p,m}^-\odot\vec X_{m-p}^*\bigr)
      \bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\bigr)\\
    &\approx\operatorname{diag}\!\left(
      \frac{\frac{N}{2N}\,\vec P_{p,m}^-\odot\vec X_{m-p}^*}
           {\vec S_m^{\mathrm{DFT}}}\right)\vec E_m^-\\
    &=\operatorname{diag}(\vec K_{p,m})\vec E_m^-.
    \end{aligned}$$

4. **Posterior variance contraction and practical closed-loop recursion**: From the above, $\mathbf K_{p,m}\approx\operatorname{diag}(\vec K_{p,m})\mathbf F\mathbf J_{\mathrm{os}}^\top$. Extracting the $p$-th diagonal block $(\mathbf I_{2N}-\mathbf K_{p,m}\mathbf H_{p,m})\mathbf P_{p,m}^-$ of Eq. (6-29) line 7 and taking the main-diagonal approximation $C_{kk}=\frac{N}{2N}$ yields:

    $$\begin{aligned}
    \mathbf K_{p,m}\mathbf H_{p,m}
    &\approx\operatorname{diag}(\vec K_{p,m})\,
      \mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}
      \operatorname{diag}(\vec X_{m-p})\\
    &=\operatorname{diag}(\vec K_{p,m})\,\mathbf C\,\operatorname{diag}(\vec X_{m-p})\\
    &\approx\frac{N}{2N}\operatorname{diag}\!\bigl(\vec K_{p,m}\odot\vec X_{m-p}\bigr).
    \end{aligned}$$

    Notice that $\frac{N}{2N}$ is intentionally left unreduced rather than simplified to $\frac{1}{2}$: for general overlap-save with hop $R_{\mathrm{hop}}$ and FFT length $M_{\mathrm{DFT}}$, this factor is $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$, so writing $\frac{N}{2N}$ preserves its physical meaning as the valid-sample fraction and generalizes immediately to non-$50\%$ overlap.

Combining all four steps produces the practical per-partition, per-bin PBFDKF core update (omitting fixed bin index $k$):

$$\begin{aligned}
S_m^{\mathrm{DFT}}&=\frac{N}{2N}\sum_{q=0}^{P-1}|X_{m-q}|^2 P_{q,m}^- + \Psi_m^{\mathrm{DFT}},\\
K_{p,m}&=\frac{\frac{N}{2N}\,P_{p,m}^- X_{m-p}^*}{S_m^{\mathrm{DFT}}},\\
\widetilde W_{p,m}&=\hat W_{p,m}^-+K_{p,m}E_m^-,\\
P_{p,m}&=\left(1-\frac{N}{2N}\,K_{p,m}X_{m-p}\right)P_{p,m}^-.
\end{aligned}\tag{6-30}$$

Placed inside the full blockwise loop, block $m$ advances through six steps in order:

- **① Time prediction**: $\hat W_{p,m}^-=aW_{p,m-1}$ and $P_{p,m}^-=|a|^2P_{p,m-1}+\Phi_{p,m}$;
- **② Overlap-save a priori residual**: compute $\hat{\vec y}_m^-=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\sum_p\hat{\vec W}_{p,m}^-\odot\vec X_{m-p}$, residual $\vec e_m^-=\vec d_m-\hat{\vec y}_m^-$, and left zero-padded error spectrum $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$;
- **③ Statistics estimation**: update observation-interference variance $\Psi_m^{\mathrm{DFT}}$ and process variance $\Phi_{p,m}$;
- **④ State update**: compute candidate weights $\widetilde W_{p,m}$ and posterior variance $P_{p,m}$ via Eq. (6-30);
- **⑤ Valid-tap projection**: apply time-domain trailing-half zeroing $\vec W_{p,m}=\mathbf G\widetilde{\vec W}_{p,m}$ to commit the posterior weights;
- **⑥ Buffer shift**: advance the reference-spectrum delay line to block $m+1$.

Check the noiseless single-partition limit ($P=1,\Psi_m^{\mathrm{DFT}}\to 0$): the factors $\frac{N}{2N}$ in numerator and denominator of Eq. (6-30) cancel identically to give $K_{0,m}\to X_m^*/|X_m|^2=1/X_m$ (normalized frequency-domain update at $\mu=1$), while posterior variance contracts by $1-\frac{N}{2N}=\frac{1}{2}$—faithfully reflecting that $N$ valid time-domain samples constrain exactly half of the $2N$ unprojected spectral degrees of freedom.

Walk through the full loop on a minimal example with block length $N=2$ and single partition $P=1$ ($2N=4$, $\frac{N}{2N}=\frac{1}{2}$): true path $h=[1,0]$, $a=1$, $\Phi_m=0$, and initial state $W_{0,-1}(k)=0, P_{0,-1}(k)=2$. Step through two consecutive blocks (first single-talk, second double-talk):

1. **Block $m=0$ (far-end single-talk, $\Psi_0^{\mathrm{DFT}}=1/2$)**: Input window $u_0=[0,0,1,0]$ gives $\vec X_0=[1,-1,1,-1]^\top$ ($|X_0(k)|^2=1$ everywhere). With $\vec d_0=[1,0]^\top$, $\vec e_0^-=[1,0]^\top$ and $\vec E_0^-=\vec X_0$. Eq. (6-30) yields $S_0^{\mathrm{DFT}}=\frac{1}{2}\cdot 1\cdot 2+\frac{1}{2}=\frac{3}{2}$, $K_{0,0}=\frac{2}{3}X_0^*$, and $\widetilde W_{0,0}=\frac{2}{3}$. Its IFFT $[2/3,0,0,0]$ already lies in the valid leading pair, so projector $\mathbf G$ keeps $\vec w_{0,0}=[2/3,0]^\top$, and posterior variance contracts to $P_{0,0}=(1-\frac{1}{2}\cdot\frac{2}{3})\cdot 2=\frac{4}{3}$;
2. **Block $m=1$ (double-talk burst, near-end $\vec s_1=[2,0]^\top$)**: New block $b_1=[1,0]$ concatenates into $u_1=[1,0,1,0]$, giving $\vec X_1=[2,0,2,0]^\top$. Pre-update prediction is $\hat{\vec y}_1^-=[2/3,0]^\top$ and $\vec d_1=[3,0]^\top$, so $\vec e_1^-=[7/3,0]^\top$ and $\vec E_1^-=[7/3,-7/3,7/3,-7/3]^\top$. Zero-energy bins $k\in\{1,3\}$ have zero gain ($P_{0,1}=4/3$ unchanged). At active bins $k\in\{0,2\}$, $\frac{1}{2}|X_1|^2 P_{0,1}^-=\frac{8}{3}$:

    - If double-talk is missed ($\Psi_1^{\mathrm{DFT}}=1/2$): $S_1^{\mathrm{DFT}}=19/6$, $K_{0,1}=8/19$, candidate increment $\Delta\widetilde{\vec W}=[56/57,0,56/57,0]^\top$, IFFT $[28/57,0,28/57,0]^\top$, and after $\mathbf G$ zeros the trailing pair, tap $0$ overshoots truth $1$ to $22/19\approx 1.158$ ($P_{0,1}=44/57$);
    - If observation variance rises ($\Psi_1^{\mathrm{DFT}}=10$): $S_1^{\mathrm{DFT}}=38/3$, $K_{0,1}=2/19$, and after projection $\mathbf G$, tap $0$ shifts gently to $15/19\approx 0.789$ ($P_{0,1}=68/57\approx 1.193$), absorbing the near-end burst via soft gating.

The failure boundary of Eq. (6-30) is that it drops cross-bin and cross-partition correlations; under strongly correlated stereo playback, the diagonal approximation misses inter-channel coupling and must be extended with $2\times 2$ cross-channel covariance blocks per partition (such as SD-PBFDKF in [Zhu et al., Interspeech 2021](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf); source details in the [Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec)).

We conclude with a single-tap double-talk hand check illustrating the consequence of mismatched statistics: start from $w^-=0,P^-=1,x=1,\Psi=0.1$; the first single-talk sample $d[0]=1$ gives $K_0=1/1.1=10/11$, moving to $w_0=10/11\approx 0.909$ and $P_0=1/11$. At the second sample, the true path remains $1$ but near-end speech of amplitude $2$ enters so $d[1]=3$ (innovation $e_1^-=3-10/11=23/11$):

- If the observation-variance estimator misses double-talk and stays at $\Psi=0.1$, the gain stays high at $K_1=(1/11)/(1/11+1/10)=10/21$, pulling the weight in a single step to $10/11+(10/21)(23/11)=40/21\approx 1.905$;
- If double-talk energy is captured and $\Psi$ rises to $10$, the gain drops to $1/111$, keeping the posterior weight stable at $10/11+(1/111)(23/11)=103/111\approx 0.928$ (ideal hard freeze holds $10/11\approx 0.909$). In the [RLS vs. Kalman comparison script](../codes/chapters/ch06/aec_rls_kalman_comparison.py), keeping $\Psi$ low during double-talk degrades a priori echo-estimate MSE to $0.1341$, whereas raising $\Psi$ during double-talk and ideal hard freezing suppress MSE to $1.57\times 10^{-5}$ and $9.83\times 10^{-6}$, respectively (listening comparisons of four-method short-path residuals in [Synthetic Audio Notes](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#91-linear-aec-freezing-cubic-nonlinearity-and-four-algorithm-short-path-comparison-main-manifest-20-wavs)).

![Figure 148: Frequency-domain Kalman (PBFDKF) dual-uncertainty step-size control and reconvergence](../figures_en/fig148_pbfdkf_step_reconvergence.png)

Figure 148 illustrates how the two uncertainty dials—path variance $P_m^-$ and observation-interference variance $\Psi_m$—govern adaptation automatically (the figure uses $\Psi_m$—originally abbreviated $\Psi_s$, and $\Psi_e$ in [E06-31](#e06-31)—for double-talk observation-interference variance, and $\mu_{\mathrm{eff}}(t)$ for the effective step size mapped from the Kalman gain):

- **Soft double-talk braking without brittle switches**: Inside the $7.5$–$9.5\ \mathrm{s}$ double-talk window, strong near-end speech immediately inflates $\hat\Psi_m$ (denoted $\hat\Psi_e$ in E06-31) and contracts effective step size $\mu_{\mathrm{eff}}(t)$ nearly $100\times$ into a smooth soft freeze, contrasting sharply with large-step NLMS divergence without relying on brittle $0/1$ switches. In the worked check of [E06-31](#e06-31), setting $\hat\Psi_e=|e|^2=4.84$ shrinks gain from $0.80$ to $0.0082$, turning an unguarded $+17.84\ \mathrm{dB}$ blow-up into a gentle $-0.82\ \mathrm{dB}$ contraction;
- **Path-jump reconvergence vs. forgetting-factor floor**: When an obstacle or moving talker alters the path, process variance $\Phi_m$ (or state forgetting factor $A$) raises $P_m^-$ to reopen gain for fast reconvergence. Relaxing $A$ from $0.999$ to $0.99$ shortens memory from $\approx 1000$ to $\approx 100$ blocks and doubles steady-state gain at a $+3.10\ \mathrm{dB}$ excess-error cost (full Riccati analysis in [E06-31](#e06-31)).

The table below places all seven linear adaptive architectures from §6.1–§6.2 and §6.6 on a single engineering selection grid:

| Algorithm | Primary Per-Sample Compute | What Governs Convergence | Double-Talk Update Control | Best-Fit Regimes |
|---|---|---|---|---|
| Time-domain NLMS | $O(L)$; naive $\approx 3L$, recursive-energy core $\approx 2L$ | Input spectral condition number, step size, path drift | External freeze or continuous step-size control required | Very short paths, teaching, or minimal-footprint verification |
| Proportionate updates | IPNLMS: $O(L)$ plus proportionate weight calculation | Faster initially on sparse paths; limited gain on dense tails | External double-talk control still required | Impulse responses dominated by sparse strong peaks |
| Affine Projection (APA) | Direct form $\approx O(LK^2+K^3)$; small-order window solve | Projection order $K$, column correlation, regularization $\delta$, noise | Double-talk history lingers in buffer after freeze; pair with flush logic | Low orders ($K=2$–$4$) to accelerate colored-speech convergence |
| Partitioned frequency-domain | PBFDAF: unconstrained $\approx O(\log N+L/N)$; per-partition constrained adds $O((L/N)\log N)$ | Per-bin power normalization, block size $N$, constraint cadence | External binary freeze or continuous step-size scaling | Medium-to-long reverberant paths on real-time devices tolerating block framing |
| Subband adaptive | Filterbank analysis/synthesis plus low-rate short filters | Within-band spectral flatness, oversampling ratio, or cross-band coupling | Double-talk control still required | Front-ends already running an oversampled analysis–synthesis filterbank |
| RLS | Standard full-matrix $O(L^2)$ compute and $O(L^2)$ memory | Forgetting factor $\lambda$, initial regularization, silence protection | Highly sensitive to double-talk and silence; strict gating mandatory | Very low-order adaptive modules or offline least-squares benchmarks |
| Frequency-domain Kalman (FDKF / PBFDKF) | Partitioned frequency-domain filtering plus error/noise variance tracking | Accuracy of process variance $\mathbf Q$ and observation variance $\mathbf \Psi$ | Naturally supports per-bin soft gating by raising $\mathbf \Psi$ | Terminals with frequent path changes needing fine double-talk vs. reconvergence balance |

Two unifying axes emerge from this summary: along the **computational-architecture axis**, real-time long-path products almost universally deploy either partitioned-block frequency-domain filtering (MDF / PBFDAF) or oversampled subband filterbanks; along the **parameter-update axis**, designs progress from fixed-step per-bin normalization to frequency-domain Kalman soft gating (FDKF / PBFDKF) jointly driven by process and double-talk observation variances. With the full single-channel linear adaptive family in place, §6.7 scales AEC from one microphone and loudspeaker to microphone arrays and stereo multi-reference systems.

<a name="sec-6-7"></a>

### 6.7 Arrays, Multiple References, and Stereo AEC

Scaling from a single microphone and loudspeaker to multi-microphone arrays and multi-loudspeaker setups (stereo TVs, stereo laptops, or four-zone automotive cabins) confronts two architectural problems simultaneously: **spatial beamforming cascade order** on the capture side and **inter-channel reference correlation** on the playback side.

<a name="sec-6-7-1"></a>

#### 6.7.1 Three Cascade Orders for Microphone Arrays and AEC

When a multi-microphone terminal combines a spatial beamformer (Chapter 5) with an echo canceller, three classical cascade orders exist for answering "AEC first or beamformer first?":

1. **AEC $\to$ BF (per-channel independent AEC)**: Run one linear AEC on each of the $M$ raw microphone channels, stripping echo before passing clean residuals to DOA estimation and beamforming. Its decisive advantage is that each channel's physical echo path $h_m[\ell]$ depends solely on the loudspeaker and room acoustics, completely decoupled from abrupt adaptive beam-weight updates; the cost is linear AEC compute and history memory scaling with $M$ (mitigated by shared reference FFTs below). Whenever DSP compute and memory permit and the back-end uses time-varying adaptive beams (MVDR, GSC, or steered tracking beams), AEC $\to$ BF is the preferred robust industrial architecture.

    Critically, when integrating monolithic AEC engines (such as WebRTC AEC3 or SpeexDSP) upstream of multichannel WPE or beamforming, feed forward the linear residual output—not the post-RES/NLP output—and side-chain the residual-echo PSD to post-beamformer RES/NLP to avoid temporal prediction mismatch from varying gains. Channel-dependent processing may also alter spatial RTFs. At a single time–frequency bin, a common nonzero complex gain cancels in each defined channel ratio and preserves relative phase. Gains that vary across frames can still affect WPE prediction. See [Chapter 7, §7.6](07_wpe-dereverberation.md#sec-7-6).

2. **BF $\to$ AEC (single post-beamformer AEC)**: Combine the $M$ microphones into one beamformed output first, then run a single-channel linear AEC. Under the narrowband same-bin approximation (ignoring cross-band coupling), denoting microphone $m$'s echo transfer function at bin $k$, frame $\ell$ by $H_m(k,\ell)$ and its frequency-domain beam weight by $w_m(k,\ell)$ (forming $\sum_m w_m^* D_m$ per Chapter 5's conjugate inner product), the equivalent echo transfer function $H_{\mathrm{eff}}(k,\ell)$ seen by the post-beamformer AEC is (omitting shared bin/frame arguments):

    $$H_{\mathrm{eff}}\approx\sum_{m=1}^{M}w_m^*H_m.\tag{6-31}$$

    Strictly speaking, windowed overlapping STFTs introduce cross-band coupling terms (see [Avargel & Cohen, *IEEE TASLP*, 2007](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf), §II), and only fixed time-domain FIR beamformers obey exact LTI linear-convolution summation. Equation (6-31) pinpoints the vulnerability: even if every physical room path $H_m$ stays completely motionless, any change in beam weights $w_m(k,\ell)$ triggered by talker movement or noise-covariance updates causes $H_{\mathrm{eff}}$ to jump instantaneously, forcing the downstream AEC to reconverge and leaking echo throughout the transient;

3. **Joint optimization (GEIC, Generalized Echo and Interference Canceller)**: Herbordt and Kellermann unified multichannel echo cancellation with the blocking matrix and adaptive interference canceller of a Generalized Sidelobe Canceller (GSC) inside one constrained optimization objective (see Kellermann, ICASSP 1997; Brandstein & Ward, eds., *Microphone Arrays*, 2001, Ch. 13). While theoretically capable of jointly exploiting spatial nulls and reference correlation against strong nonlinear/reverberant echo, maintaining high-dimensional spatiotemporal covariances and double-talk gating incurs the highest complexity.

**Hand check of beam-switching residual.** [Schwartz et al. (Interspeech 2024)](https://www.isca-archive.org/interspeech_2024/schwartz24_interspeech.pdf) further compared steady-state and transient behavior across cascade orders under a Multichannel Wiener Filter (MCWF) framework. In products pairing "fixed multi-beam selection + single post-beam AEC," switching beams induces convolution-memory mismatch: take shared reference $x=[1,2,3,0]$ (zero for negative time), mic 1 true path $h_1=[1,0]$ (echo $y_1=[1,2,3,0]$), and mic 2 true path $h_2=[0,1/2]$ (echo $y_2=[0,1/2,1,3/2]$).

If the beam selector picks mic 1 for $n=0,1$ and hard-switches to mic 2 starting at $n=2$, the beam output echo becomes $[1,2,1,3/2]$; if the post-beam AEC still holds $\hat h=h_1=[1,0]$ (predicting $[1,2,3,0]$), samples $n=2,3$ erupt with residual $[0,0,-2,3/2]$. Running **AEC $\to$ BF** to cancel each mic before switching—or maintaining a dedicated echo-weight bank per fixed beam in BF $\to$ AEC and switching weights synchronously—keeps residuals identically zero across all four samples.

Distinguish the two time-varying locations carefully: beam switching alters spatial combination coefficients at the **output synthesis instant**, whereas playback volume changes analyzed in §6.8.1 and Exercise [E06-26](#e06-26) alter excitation amplitudes at the **loudspeaker input instant**.

**Why do `AEC→BF` and `BF→AEC` commute for fixed beams, yet fail to commute for adaptive beams?**

When a beamformer behaves like a fixed static spatial lens whose weights stay constant over time, associativity and distributivity of discrete LTI convolution—$(b*h)*x=b*(h*x)$ and $\sum_m b_m*(h_m*x)=\bigl(\sum_m b_m*h_m\bigr)*x$—make canceling echo per channel before spatial combination identical to combining first and canceling one equivalent echo. Once beam weights adapt over time to moving talkers or changing noise, time-varying multiplication no longer commutes with convolution.

Let the $M$ microphones experience linear echoes $h_m*x$, and let a static time-domain FIR beamformer apply fixed weights $b_m[\ell]$ (corresponding in frequency to fixed $w_m^*(k)$ in Eq. (6-31)). Expand the echo residual of each cascade order:

$$\begin{aligned}
e_{\mathrm{AEC\to BF}}[n]
&=\sum_{m=1}^{M}b_m*\bigl(h_m*x-\hat h_m*x\bigr)[n]\\
&=\left[\left(\sum_{m=1}^{M}b_m*h_m
  -\sum_{m=1}^{M}b_m*\hat h_m\right)*x\right]\![n],\\
e_{\mathrm{BF\to AEC}}[n]
&=\left[\left(\sum_{m=1}^{M}b_m*h_m
  -\hat h_{\mathrm{eff}}\right)*x\right]\![n].
\end{aligned}$$

Read each term: $h_m$ and $\hat h_m$ are the true and estimated echo paths for channel $m$, $b_m$ is the static beamformer filter, and $\hat h_{\mathrm{eff}}$ is the single post-beam equivalent path estimate. When every $b_m$ is strictly LTI, choosing $\hat h_{\mathrm{eff}}=\sum_{m=1}^M b_m*\hat h_m$ makes both cascades identical. Once the beamformer becomes time-varying with $b_m[n,\ell]$, the `BF→AEC` equivalent echo $\sum_m (b_m[n,\cdot]*(h_m*x))[n]$ breaks LTI invariance whenever weights jump, forcing repeated reconvergence; `AEC→BF` keeps each filter locked onto static physical path $h_m$, so once $\hat h_m\to h_m$, any downstream time-varying beam acting on zero residual stays zero.

The four-sample beam-switching check above serves as the concrete counterexample (`BF→AEC` bursts with residual $[-2,3/2]$, while `AEC→BF` stays zero throughout). The failure boundary is that only linear subtraction belongs upstream of the beamformer: running independent per-mic nonlinear RES gains—say $0.8$ on Mic 1 and $0.4$ on Mic 2 at the same bin—doubles their amplitude ratio artificially and destroys the inter-channel relative transfer functions (RTFs) that beamforming relies on, so single-channel RES still sits after beamforming.

**Compute ledger for $M$-mic AEC $\to$ BF and reference FFT sharing.** Use the core-operator count from Worked Example 6-2 at $16\ \mathrm{kHz}$ with $L=2048$ ($128\ \mathrm{ms}$), PBFDAF block size $N=128$, and $P=16$ partitions. Each $2N=256$-point transform costs $4096$ real multiplications, and a $256$-point complex vector multiply costs $1024$.

Per channel, naive time-domain NLMS uses $L$ real multiplications for echo prediction and $L$ for the coefficient update, so the core costs $2L=4096$ per sample. The unconstrained PBFDAF core costs $(3\times 4096+32\times 1024)/128=352$ per sample. Applying every partition constraint each block adds $2\times 16\times 4096/128=1024$ per sample for a total of $1376$. The first three rows multiply the per-sample count by $16000$ samples/s and treat the $M$ channels as independent. Recomputing reference energy adds $L$ per sample for full-window NLMS ($6144$ total) or $64$ per sample for PBFDAF across $16$ partitions ($416$ or $1440$ total).

| Algorithm | Single-Channel Core (million real multiplications/s) | $M$ Independent Channels (million real multiplications/s) | Additional Resources Requiring Profiling |
|---|---:|---:|---|
| Time-domain NLMS | $65.536$ | $65.536M$ | Power estimation, instruction count, memory bandwidth, tap & history buffers |
| PBFDAF, no per-partition gradient constraint | $5.632$ | $5.632M$ | FFT implementation, power estimation, constraint cadence, buffers |
| PBFDAF, full per-block gradient constraint | $22.016$ | $22.016M$ | FFT implementation, power estimation, constraint scheduling, and buffers. The core count includes the per-partition constraint transforms |
| FDKF or neural post-filtering | No single fixed multiplier | Governed by state dimension or network architecture | Target-platform operators, threading, RAM, and real-time factor |

On a single DSP, all $M$ microphones hear the **same loudspeaker playback reference $x[n]$**. Under shared pre-delay alignment and common block boundaries, the forward $2N$-point FFT of $u_m$ ($4N\log_2(2N)/N=4\log_2(2N)$ real mults/sample) and reference power spectra need only be computed **once per block** and broadcast across the array.

Suppose each channel applies one valid-tap constraint transform pair to $c\in\{0,1,\ldots,P\}$ partitions per block ($c=0$ unconstrained, $c=1$ a teaching schedule that projects one rotating partition, $c=P$ fully constrained), alongside $1$ prediction IFFT, $1$ error FFT, and $2P$ complex spectrum multiplies per channel ($8\log_2(2N)+16P$ real mults/sample). The $M$-channel shared-reference core count in real multiplications per sample is

$$\begin{aligned}
C_{\mathrm{shared}}(M,P,N,c)
&=\underbrace{4\log_2(2N)}_{\text{shared reference FFT}}\\
&\quad+M\bigl[8(1+c)\log_2(2N)+16P\bigr].
\end{aligned}$$

Verifying on $N=128$, $2N=256$, $P=16$ (shared reference FFT $=4\times 8=32$ mults/sample): unconstrained core ($c=0$) drops from $352M$ to $32+320M$ ($2112\to 1952$ mults/sample on $6$ mics); full constraint ($c=16$) drops from $1376M$ to $32+1344M$ ($8256\to 8096$ on $6$ mics); and projecting one rotating partition ($c=1$) costs $32+384M$ ($2336$ on six microphones). Substituting the two-partition SpeexDSP schedule ($c=2$) into this model gives $32+448M$, or $2720$ real multiplications per sample for six microphones. Hardware loopback clock synchronization and system integration appear in §10.1 and Figure 22.

<a name="sec-6-7-2"></a>

#### 6.7.2 Multi-Reference and Stereo AEC Decorrelation [★★ Advanced]

Moving from one loudspeaker to stereo TVs, stereo laptops, or four-zone vehicle cabins turns AEC into a **multi-reference (multichannel playback) problem**. Engineering implementations organize multi-reference AEC in three main ways (the first two represent different update operators under the same physical multichannel sound field):

| Model | Structure | Identifiability | Resource Scaling | Best-Fit Regimes |
|---|---|---|---|---|
| Per-reference branches, shared total residual | Sum branch predictions first, then update via shared $e=d-\sum_r\hat y_r$; joint normalization required for stability | Ignoring cross-reference statistics leaves strongly correlated inputs ill-conditioned | Filtering and state scale roughly with number of references | Single microphone hearing multiple playback streams, verifying shared residual and joint control |
| Joint MISO (Multiple-Input Single-Output) | Stack multi-reference regression vectors and jointly estimate all paths from total prediction and shared residual | Still bounded by condition number of stacked reference autocorrelation matrix | Maintains multiple path vectors; frequency/matrix methods also track cross-spectra | Scenarios requiring explicit cross-reference correlation handling |
| Joint MIMO array | Jointly estimate across multiple references and multiple microphones (e.g., GEIC, extended MWF / MWFext) | Exploits cross-channel statistics, but still requires full-rank excitation | Scales with references, microphones, and state dimensions | Joint echo and spatial interference suppression |

First eliminate two common multi-reference implementation bugs. **First, never run two independent mono AECs in parallel and add them**: if left and right speakers play identical $x_1[n]=x_2[n]=x[n]$ producing total echo $d[n]=x[n]$, two isolated filters targeting full $d[n]$ each converge to tap $1$, predict $2x[n]$ in total, and leave $-x[n]$ after subtraction. The proper architecture must sum all $R$ branch predictions into **one shared total residual** driving all branches together ([Gilloire, IWAENC 1997](https://www.iwaenc.org/proceedings/1997/iwaenc97/pdf/scan/ae970002.pdf)):

$$\begin{aligned}
\hat y[n]&=\sum_{r=1}^{R}\hat{\vec h}_r^\top\vec x_r[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-32}$$

**Second, sharing the total residual also requires sharing the normalization denominator**: in Eq. (6-32), if $R$ branches simultaneously chase the same $e[n]$ while each divides only by its local channel energy $\|\vec x_r[n]\|^2$, total prediction change inflates by $R\times$, causing a mono-stable step size $\mu=1.5$ to diverge geometrically with ratio $-2$ in stereo (proved by hand in Exercise [E06-12](#e06-12)).

#### Stereo Echo Non-Uniqueness and Nullspace Proof [★★ Advanced]

Start with a one-tap ($L=1$) geometric picture: suppose left and right loudspeakers have true gains $(h_1,h_2)=(0.8,0.2)$ to the microphone, and both play identical mono audio $x_1[n]=x_2[n]=x[n]$. The microphone hears $(0.8+0.2)x[n]=1.0\,x[n]$, so *every* fake pair along the line $h_1+h_2=1.0$ in the $(h_1,h_2)$ plane—such as $(1.3,-0.3)$ or $(0.5,0.5)$—achieves zero training residual, yet fails immediately once the far-end talker moves or stereo channels diverge (see [E06-13](#e06-13)).

Now generalize that $L=1$ line to multi-tap room paths: even with Eq. (6-32) and joint normalization implemented cleanly, whenever stereo playback originates from a **single far-end talker** captured via two fixed length-$M_g$ room paths $\vec g_1,\vec g_2\in\mathbb{R}^{M_g}$, a fixed convolution identity locks the two reference streams together.

By associativity, commutativity, and shift invariance of discrete convolution (an identity shifted right by $d$ samples still holds), the longer the near-end filter $L\ge M_g$, the more shifted slots can host that identity inside the window. Those linearly independent shifted vectors span an $(L-M_g+1)$-dimensional nullspace (see [Chapter 0 §0.3](00_math-foundations.md#sec-0-3)) of spurious paths that all produce zero training residual.

Assume the two causal far-end FIR paths have length $M_g$ with non-degenerate leading taps ($[g_1[0],g_2[0]]\neq[0,0]$), generating $x_1=g_1*s_{\mathrm{far}}$ and $x_2=g_2*s_{\mathrm{far}}$. By associativity and commutativity of linear convolution, for every sample $n$ and every integer shift $d\in\{0,1,\ldots,L-M_g\}$,

$$\begin{aligned}
(g_2*x_1)[n-d]-(g_1*x_2)[n-d]
&=\bigl(g_2*(g_1*s_{\mathrm{far}})\bigr)[n-d]\\
&\quad-\bigl(g_1*(g_2*s_{\mathrm{far}})\bigr)[n-d]\equiv 0.
\end{aligned}$$

You will meet this exact algebraic identity again in [Chapter 7 §7.6 on cross-relation blind channel identification](07_wpe-dereverberation.md#sec-7-6): multichannel blind identification leverages it to recover room responses, whereas in stereo AEC it manufactures an unidentifiable nullspace. Stack the two-channel near-end regression vector as $\vec x[n]=[\vec x_1^\top[n],\vec x_2^\top[n]]^\top\in\mathbb{R}^{2L}$. To avoid colliding with sample index $n$, define for each shift $d\in\{0,1,\ldots,L-M_g\}$ ($L-M_g+1$ shifts in total) the nonzero $2L$-dimensional nullspace basis vector $\vec\zeta^{(d)}\in\mathbb{R}^{2L}$:

$$\begin{aligned}
\vec\zeta^{(d)}
=\bigl[&\vec 0_d^\top,\;\vec g_2^\top,\;\vec 0_{L-M_g-d}^\top,\\
       &\vec 0_d^\top,\;-\vec g_1^\top,\;\vec 0_{L-M_g-d}^\top\bigr]^\top.
\end{aligned}$$

Taking the inner product with $\vec x[n]$ recovers the $d$-shifted cross-relation identity term by term:

$$\begin{aligned}
\vec x^\top[n]\,\vec\zeta^{(d)}
&=\sum_{k=0}^{M_g-1}g_2[k]\,x_1[n-d-k]\\
&\quad-\sum_{k=0}^{M_g-1}g_1[k]\,x_2[n-d-k]\\
&=(g_2*x_1)[n-d]-(g_1*x_2)[n-d]\equiv 0.
\end{aligned}$$

Left-multiplying by $\vec x[n]$ and taking expectations yields $\mathbf R_{xx}\vec\zeta^{(d)}=\vec 0$. Read the rank structure: since $[g_1[0],g_2[0]]\neq[0,0]$, stacking these $L-M_g+1$ vectors as columns places the first nonzero entry of column $d$ strictly at row $d$ in the upper half (or lower half), forming an echelon structure that proves $\vec\zeta^{(0)},\ldots,\vec\zeta^{(L-M_g)}$ are linearly independent.

Hence $\dim\ker(\mathbf R_{xx})\ge L-M_g+1$ (with equality when $G_1(z),G_2(z)$ are coprime and $s_{\mathrm{far}}$ is persistently exciting). Any shifted path $\vec h+\sum_{d=0}^{L-M_g}\alpha_d\vec\zeta^{(d)}$ yields identically zero training residual.

Check the nullspace dimension on direct mono feeds $M_g=1$ ($g_1=[1],g_2=[1]$, so $x_1=x_2$): for $L=2$, the nullspace dimension is $2-1+1=2$ with basis $\vec\zeta^{(0)}=[1,0,-1,0]^\top$ and $\vec\zeta^{(1)}=[0,1,0,-1]^\top$. At $L=1$, dimension is $1$, reducing to the constant-sum line $h_1+h_2=\text{const}$ in the $(h_1,h_2)$ plane—true path $(0.8,0.2)$ and spurious path $(1.3,-0.3)$ produce identical echo $x$ until the far-end talker moves (see Exercise [E06-13](#e06-13)).

Now check a non-trivial "sliding-block" hand example with $M_g=2$ ($\vec g_1=[1,0.5]^\top$, $\vec g_2=[1,-0.5]^\top$) and near-end length $L=3$. Sliding a length-$2$ block inside a length-$3$ slot allows $L-M_g+1=2$ placements ($d=0$ flush left, $d=1$ flush right), giving two $6$-D nullspace basis vectors:

$$\begin{aligned}
\vec\zeta^{(0)}&=[1,\,-0.5,\,0,\;-1,\,-0.5,\,0]^\top,\\
\vec\zeta^{(1)}&=[0,\,1,\,-0.5,\;0,\,-1,\,-0.5]^\top.
\end{aligned}$$

For far-end source $s_{\mathrm{far}}=[1,2,0]$ (zero for $n<0$), we get $x_1=g_1*s_{\mathrm{far}}=[1,2.5,1]$ and $x_2=g_2*s_{\mathrm{far}}=[1,1.5,-1]$. At $n=2$, $\vec x[2]=[1,2.5,1,\;-1,1.5,1]^\top$ gives $\vec x^\top[2]\vec\zeta^{(0)}=1(1)-0.5(2.5)+0-1(-1)-0.5(1.5)+0=0$; at $n=3$ ($\vec x[3]=[0,1,2.5,\;0,-1,1.5]^\top$), $\vec x^\top[3]\vec\zeta^{(1)}=0$ identically. Both cross-terms cancel to zero, so adding any multiple of $\vec\zeta^{(0)}$ or $\vec\zeta^{(1)}$ leaves the training residual untouched.

Quantitatively, for two unit-variance channels with $2\times 2$ Hermitian correlation matrix $\mathbf R=\begin{bmatrix}1&\rho\\\rho^*&1\end{bmatrix}$ ($|\rho|<1$), eigenvalues are $1\pm|\rho|$ and condition number is $\kappa_2(\mathbf R)=\frac{1+|\rho|}{1-|\rho|}$: $|\rho|=0.99$ gives $\kappa_2=199$; $|\rho|=0.95$ gives $\kappa_2=39$; only after decorrelating to $|\rho|=0.6$ does $\kappa_2$ drop to $4$.

The failure boundary extends even to $L<M_g$ (where no exact algebraic null vector $\vec\zeta^{(d)}$ exists): the truncated far-end reverberation tail beyond $L$ carries very little energy, leaving $\mathbf R_{xx}$ severely ill-conditioned (Sondhi, Morgan & Hall, *IEEE SPL*, 1995).

![Figure 124: 2-D MSE condition-number valley under colored excitation, array cascade order, and stereo non-uniqueness line](../figures_en/fig124_aec_mse_cascade_stereo.png)

Reading both panels of Figure 124 unifies the geometric view of ill-conditioned convergence and multichannel architectures across §6.1.2 and §6.7:

- **Figure 124(a)**: Projects the eigendecomposition of §6.1.2 onto the 2-D weight plane $(w_0,w_1)$, where each MSE ellipse has axis ratio $\sqrt{\kappa_2(\mathbf R_{xx})}$. When $\kappa_2(\mathbf R_{xx})\gg 1$, the contours stretch into a narrow elliptical valley where the perpendicular negative gradient points almost across the steep walls rather than toward the bottom, causing plain LMS to zigzag slowly along the weak axis; inverse-covariance pre-whitening (such as RLS or MC-FDAF) rounds the ellipses into circles so updates steer directly to the valley optimum $\vec w^\star$;
- **Figure 124(b)**: Contrasts array cascading (§6.7.1) with stereo ill-conditioning (§6.7.2) side by side—on the capture side, placing an adaptive beamformer ahead of AEC (`BF→AEC`) couples weight jumps into the post-beam equivalent path $H_{\mathrm{eff}}$, whereas per-mic `AEC→BF` decouples physical echo paths from spatial filtering; on the playback side, fully correlated single-source stereo ($|\rho|\to 1$) collapses the MSE ellipses into an infinite parallel trough along which every spurious path $\vec h+\alpha\vec\zeta$ (such as the line $h_1+h_2=\text{const}$ above) yields zero training residual, motivating MC-FDAF and time-varying decorrelation below.

#### Multichannel Frequency-Domain Adaptive Filtering (MC-FDAF) and Decorrelation [★★ Advanced]

Inside the adaptive solver itself, the core algorithm for tackling cross-channel correlation is **Multichannel Frequency-Domain Adaptive Filtering (MC-FDAF; Benesty, Gänsler & Morgan, 2001; Buchner, Benesty & Kellermann, *IEEE TSAP*, 2005)**.

At each bin $k$ (written in single-partition notation; multi-partition stacks $PR$ entries), stack the $R$ playback reference spectra into $\vec X_m(k)\in\mathbb{C}^R$ and maintain the smoothed $R\times R$ cross-spectral matrix $\mathbf S_{XX}(k,m)=\lambda_s\mathbf S_{XX}(k,m-1)+(1-\lambda_s)\vec X_m^*(k)\vec X_m^\top(k)$. Why $\vec X^*\vec X^\top$ instead of Chapter 5's $\vec x\vec x^H$? Setting the Wirtinger gradient of $\mathbb{E}[|D-\vec X^\top\vec W|^2]$ with respect to $\vec W^*$ to zero yields the normal equation $\mathbb{E}[\vec X^*\vec X^\top]\vec W^\star=\mathbb{E}[\vec X^* D]$, which is the transpose of $\vec x\vec x^H$. A diagonally loaded inverse then whitens the multichannel gradient:

$$\Delta\vec W_m(k)=\mu\bigl(\mathbf S_{XX}(k,m)+\delta\mathbf I_R\bigr)^{-1}\vec X_m^*(k)E(k,m).$$

MC-FDAF leaves loudspeaker playback unchanged. Under moderately high cross-channel correlation (e.g., $|\rho|\approx 0.7$–$0.95$, full-rank yet ill-conditioned), cross-spectral matrix inversion can speed up multi-reference convergence. At $|\rho|=1$, one mode of the normalized two-channel cross-spectrum lacks excitation. Diagonal loading $\delta\mathbf I_R$ keeps the solve defined, while path identification still lacks information. Playback-side decorrelation can provide additional excitation.

**Playback-side decorrelation preprocessing and Time-Varying All-Pass Filtering (TV-APF).** To break cross-channel linear dependence prior to loudspeaker radiation while preserving natural sound quality, four preprocessing routes have been developed:

| Method | Mechanism | Potential Side Effects | Verification Method |
|---|---|---|---|
| Half-wave rectification | Apply distinct mild nonlinearities per channel ([Benesty et al., ICASSP 1997](https://www2.spsc.tugraz.at/people/franklyn/ICASSP97/pdf/scan/ic970303.pdf)) | Even-order harmonic distortion, harshness on music, stereo-image shift | Measure reference condition number, STFE residual, and subjective audio quality together |
| Time-varying all-pass phase modulation (TV-APF) | Apply independent slowly varying all-pass phase per channel | Audible vibrato on sustained musical tones or image wander if over-modulated | Blind listening on speech and music plus cross-program holdout residual checks |
| Independent tiny frequency shifts | Apply small distinct frequency offsets in sign or magnitude per channel | Musical chord beating or pitch perturbation | Sweep shift amount comparing identifiability against audible artifacts |
| Psychoacoustic masking / low-level noise injection | Inject independent shaped micro-noise or perceptual phase perturbations below auditory masking thresholds | Elevated noise floor during quiet passages if excessive | Measure condition number, noise floor, and blind transparency at target playback levels |

In modern hi-fi smart speakers and automotive cabins, **Time-Varying All-Pass Filtering (TV-APF; Ali, ICASSP 1998)** and psychoacoustic-masking-guided perceptual decorrelation (**Herre, Buchner & Kellermann, IEEE ICASSP 2007**) are especially prominent. Picture an all-pass filter as an "invisible phase dial": it keeps every frequency's volume strictly flat ($|A(e^{\mathrm{j}\Omega_{\mathrm{d}}})|\equiv 1$) and turns only the phase; drifting the left and right dials slowly out of step breaks the rigid stereo lock without noticeably coloring audio timbre. Whenever $G_2(z)X_1(z)-G_1(z)X_2(z)=0$, inserting fixed LTI all-pass filters $A_1(z),A_2(z)$ gives references $\tilde X_r=A_r X_r$ that still obey $(G_2 A_2)\tilde X_1-(G_1 A_1)\tilde X_2=0$. The regression matrix remains rank-deficient if the AEC taps can represent that relation.

For a counterexample, start with the same unit impulse in both channels. Apply the fixed all-pass delay $z^{-2}$ to the right channel and give the AEC two taps per channel. Over $n=0,1,2,3$, the columns $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$ form $\mathbf I_4$. The fixed relation $x_2[n]=x_1[n-2]$ holds at a lag beyond the two-tap model. Check identifiability using the actual tap length and regression matrix.

Modulate each channel's first-order real all-pass coefficient slowly as $a_r[n]=a_{r,0}+\delta_r\sin(\Omega_{\mathrm{mod},r}n+\phi_r)\in(-1,1)$, where $\phi_r$ is the initial modulation phase. The channels can use different modulation frequencies or the same frequency with a phase difference of $\pi$. Freezing the coefficient at sample $n$ gives a pole at $z=-a_r[n]$ and frequency response

$$\begin{aligned}
A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)
&=\frac{a_r[n]+e^{-\mathrm{j}\Omega_{\mathrm{d}}}}
       {1+a_r[n]e^{-\mathrm{j}\Omega_{\mathrm{d}}}},\\
\left|A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)\right|
&\equiv 1.
\end{aligned}$$

Setting the unit-delay operator $u=z^{-1}=e^{-\mathrm{j}\Omega_{\mathrm{d}}}$ ($|u|=1$, $u^*=e^{+\mathrm{j}\Omega_{\mathrm{d}}}$), real $a_r[n]$ satisfies $|a_r+u|=|u(a_r u^*+1)|=|1+a_r u^*|=|1+a_r u|$, giving unity magnitude for frozen coefficients. With genuinely time-varying coefficients, the system has no single LTI frequency response and can introduce modulation sidebands, coloration, or image movement; modulation depth and rate require control and listening checks. Slow phase slippage can break a fixed LTI collinearity relation, while **linear time-varying (LTV) full-rank excitation** must be checked on the actual regression matrix (five-sample full-rank proof worked out in Exercise [E06-30](#e06-30), Part 1).

Deployment must obey one essential rule: **decorrelation must sit physically in the loudspeaker playback path, and the AEC reference must be tapped *downstream* of decorrelation.** A four-sample orthogonal counterexample proves why: take $\vec x=[1,1,-1,-1]^\top$ and orthogonal perturbation $\vec a=[1,-1,1,-1]^\top$ with true path $(0.8,0.2)$.

If the loudspeakers physically radiate $\vec x$ and $\vec x+\vec a$, physical echo is $\vec x+0.2\vec a$ and full-rank normal equations uniquely recover $(0.8,0.2)$. Conversely, if both speakers still play raw $\vec x$ while $\vec a$ is secretly added only inside the AEC reference buffer, physical echo remains $\vec x$: the same full-rank matrix achieves zero training residual by learning the *false* path $(1,0)$, leaking the entire right channel the moment stereo content separates.

<a name="sec-6-8"></a>

### 6.8 Playback-Chain Reference Tap-Off and Industrial Engine Closed Loops (WebRTC AEC3 / SpeexDSP)

The first seven sections built the algorithmic core given an idealized aligned reference; on real consumer hardware, however, most field failures stem not from filter equations themselves but from tapping the reference at the wrong pipeline node, inverting time-varying gain and convolution order, or suffering asynchronous queue underruns. This section ties together digital playback-chain tap-off rules and the closed-loop orchestration of industrial engines (WebRTC AEC3 and SpeexDSP).

<a name="sec-6-8-1"></a>

#### 6.8.1 Playback-Chain Reference Tap-Off (T1–T5) and Time-Varying Gain Order

Inside modern device operating systems, digital audio traverses a lengthy rendering pipeline from application generation to loudspeaker diaphragm motion:

$$\begin{aligned}
&\text{App source}\longrightarrow\text{System mixer}
 \longrightarrow\text{Equalizer (EQ)}\\
&\quad\longrightarrow\text{Dynamic compression (DRC/AGC)}\\
&\quad\longrightarrow\text{Smart PA excursion/thermal protection }\&\text{ limiter}\\
&\quad\longrightarrow\text{Resampling/Codec}\longrightarrow\text{DAC}
 \longrightarrow\text{Amp }\&\text{ Loudspeaker}.
\end{aligned}$$

The reference tap determines which playback changes the filter must model. A short, fixed, causal linear time-invariant (LTI) filter downstream of the tap can be included in $h[\ell]$ in Eq. (6-1) if playback and capture share a clock. Strong bass boost or treble roll-off can still worsen the conditioning of the reference.

Downstream chime mixing introduces an unobserved input. Time-varying DRC/AGC, Smart PA excursion or thermal limiting (§6.3), clipping, asynchronous Bluetooth resampling and lossy coding can also introduce mismatch for a fixed linear FIR. The table orders five tap-off nodes (T1–T5) from earliest to latest.

| Tap-Off Node | Location | Downstream Transformations | Primary Risks | Verification Check |
|---|---|---|---|---|
| T1 App raw stream | Application output | Mixing, system volume, and all post-processing | Reference misses other apps' sounds and time-varying DSP | Switch apps, notification tones, and volume; check if reference tracks synchronously |
| T2 Post-mixer, pre-effects | Mixer output | EQ, AGC/DRC, Smart PA protection limiting, and downstream stages | Time-varying gains, protection filters, or limiting cause mismatch | Bypass each post-processing block in turn; compare residuals and path estimates |
| T3 Post-EQ, pre-AGC | Equalizer output | AGC/DRC gain envelopes, Smart PA protection, and limiting | Gain rides, excursion limiting, and clipping bypass reference | Sweep playback levels and log residuals, clipping, and recovery |
| T4 Post-limiter, pre-codec | Smart PA protection & limiter output | Resampling, codecs, and wireless transport | Delay jitter, packet drops, or codec artifacts | Inject known test signals and record end-to-end delay distributions and residuals |
| T5 Latest digital reference | Accessible node immediately pre-DAC | DAC, power amp, loudspeaker, and acoustics | Analog and acoustic nonlinearities remain outside reference | Baseline candidate; benchmark against IV-sense voltage/current reference and earlier taps |

This yields a clear architectural priority rule: **given synchronous clocks and trustworthy timestamps, prefer T5 immediately upstream of the DAC (e.g., an I2S/TDM hardware loopback channel) as the AEC reference**, capturing mixing, system volume, EQ, DRC/AGC, and Smart PA protection limiting inside the known reference; when analog amplifier clipping is severe, pair it with IV-sense terminal voltage/current loopback (§6.3).

Figure 98 puts both system-level choices—"early vs. late reference tap-off" and "bulk-delay pre-alignment saving tap budget"—into one unified schematic:

![Figure 98: Anatomy of bulk echo delay, room impulse tail length, and reference tap-off location](../figures_en/fig98_aec_delay_tail_tap.png)

Reading both panels of Figure 98 builds end-to-end pipeline intuition:

- **Figure 98(a)**: Contrasts two tap-off points along the playback–acoustic–capture chain—T2 / Tap A sits upstream of `EQ / DRC / Smart PA`, pushing nonlinearities and time-varying gain onto the adaptive filter and degrading convergence; T5 / Tap B (recommended digital loopback) sits **after `EQ / DRC / Smart PA` and before `DAC + PA`**, capturing digital post-processing and protection limiting inside the known reference before passing through bulk-delay alignment into the adaptive AEC filter;
- **Figure 98(b)**: Splits the equivalent echo-path impulse response into two regions—an initial $\approx 80\ \mathrm{ms}$ pure-zero dead zone (bulk delay $\tau_{\mathrm{bulk}}$) followed by $\approx 130\ \mathrm{ms}$ of active room reverberation tail ($L_{\mathrm{tail}}$). Without bulk alignment, the filter wastes its first $80\ \mathrm{ms}$ of taps covering $210\ \mathrm{ms}$ total; after bulk-delay compensation, $130\ \mathrm{ms}$ of taps devote 100% of compute to the actual reverberation tail.

**Where should a known time-varying gain enter the prediction?** Suppose software reads an early reference $x[n]$ at T2/T3 and knows the volume or DRC gain $g[n]$. One possible shortcut is to filter $x[n]$ into $\hat y_x[n]$ and then multiply by the current gain.

Picture shouting into a mountain valley: you shout softly first, then shout loudly one second later. The echo returning from the cliff right now is still your earlier soft shout, not the loud one you are making today; multiplying after filtering wrongly amplifies yesterday's soft echo by today's gain. The convolution below shows why a late reference must include the gain applied to each sample before it enters the acoustic path.

Let $x[n]$ be the early reference upstream of the gain block, $g[n]$ the time-varying multiplicative gain, $r[n]=g[n]x[n]$ the true signal driving the loudspeaker (corresponding to T5 late reference), and $h[\ell]$ ($\ell=0,\ldots,L-1$) a fixed causal FIR acoustic path on the same clock. The true microphone echo $y[n]$ sums past samples weighted by the **historical gains $g[n-\ell]$ active when each sample was radiated**, whereas the erroneous post-multiplication branch $\hat y_{\mathrm{after}}[n]$ scales the entire filtered early reference by the single current gain $g[n]$:

$$\begin{gathered}
r[n]=g[n]x[n],\\
y[n]=\sum_{\ell=0}^{L-1}h[\ell]r[n-\ell],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_x[n],\\
\hat y_x[n]=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell].
\end{gathered}\tag{6-33}$$

Subtracting line 3 from line 2 term by term gives the exact ordering residual $e_{\mathrm{a}}[n]=y[n]-\hat y_{\mathrm{after}}[n]$:

$$\begin{aligned}
e_{\mathrm{a}}[n]
&=\sum_{\ell=0}^{L-1}h[\ell]\Delta g_{n,\ell}\,x[n-\ell],\\
\Delta g_{n,\ell}&=g[n-\ell]-g[n].
\end{aligned}\tag{6-34}$$

The gain-difference factor $\Delta g_{n,\ell}=g[n-\ell]-g[n]$ exposes the exact mechanism: the zero-lag direct term ($\ell=0$) satisfies $\Delta g_{n,0}=0$ and cancels cleanly, but every delayed reflection ($\ell\ge 1$) propagating in air was emitted $\ell$ samples ago under the **old gain $g[n-\ell]$**, yet post-multiplication scales it uniformly by the **new gain $g[n]$**.

Whenever the volume slider moves, DRC rides gain, or Smart PA limits a transient, Eq. (6-34) leaks nonzero residual across the entire $L-1$-sample reverberation memory span (vanishing only for constant gain or memoryless $L=1$).

For instance, doubling playback volume across a $100\ \mathrm{ms}$ echo tail makes post-multiplication leak throughout that full $100\ \mathrm{ms}$ window, and once playback stops, the $100\ \mathrm{ms}$ pure echo tail triggers ten consecutive false "Near-end only" frames if short-window activity clears the history buffer prematurely. Lossless compensation reconstructs $r[n]=g[n]x[n]$ *before* entering the filter buffer and preserves history across playback stoppages (hand check in [E06-26](#e06-26); $16\ \mathrm{kHz}$ PCM verification in [E06-28](#e06-28)).

To verify both the gain-ordering error of Eq. (6-34) and the post-playback pure-echo-tail behavior of §6.4.1 on full waveforms, Figure 69 sets up a $16\ \mathrm{kHz}$ frozen-path controlled experiment (full analytical mean squares and PCM checks in Exercise [E06-28](#e06-28)).

The source is a $500\ \mathrm{Hz}$ and $730\ \mathrm{Hz}$ two-tone signal lasting $2.0\ \mathrm{s}$ ($32000$ samples) padded with a $100\ \mathrm{ms}$ ($1600$-sample) silent tail; the sparse path $h[0]=0.7, h[1600]=0.35$ stays frozen at ground truth throughout; and the digital gain $g[n]$ steps from $1$ to $2$ at $1.0\ \mathrm{s}$ (sample $16000$).

![Figure 69: Order of operations for known playback gain and pure echo tail after playback stops](../figures_en/fig69_reference_timing.png)

Figure 69(a) plots the current gain $g[n]$ and the delayed gain $g[n-1600]$. Their $100\ \mathrm{ms}$ timing difference is visible over $1.0$–$1.1\ \mathrm{s}$.

Figures 69(b)–(c) compare residual waveforms and mean-square power over the $100\ \mathrm{ms}$ transition and the $600\ \mathrm{ms}$ steady window. The T5 late reference cancels exactly in both. The early reference misses the $2\times$ gain step. Applying gain after filtering leaks echo only during the $100\ \mathrm{ms}$ path memory, as Eq. (6-34) predicts.

Across the $2.0$–$2.1\ \mathrm{s}$ post-stoppage tail window, Figure 69(d) plots ten $10\ \mathrm{ms}$ frame centers at $5$–$95\ \mathrm{ms}$ (frame ends $32160$–$33600$): although zero current reference causes the short-window activity detector to misclassify all ten frames as "Near-end only" (the frame-level operational label of §6.4.1), the late-reference filter with an intact history buffer cancels the pure echo tail identically to zero.

Finally, clarify two system-level latency boundaries:

- **Remote full-duplex calls (on-device AEC vs. cloud AES)**: AEC subtracts waveforms digitally inside the uplink capture chain. Whenever an external wireless speaker, HDMI TV, or cloud server lacks a T5 reference clock-locked to the local microphone, cloud engines cannot run high-precision linear adaptive cancellation; linear AEC should run locally close to the hardware loopback, leaving the cloud to apply supplemental Acoustic Echo Suppression (AES);
- **Sub-millisecond and short-latency physical superposition boundaries (ANC, ICC, and hear-through)**: Active Noise Control (ANC) cancels acoustic waves in air and is bounded by $\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}$ (typically sub-millisecond; quantitative comparison against $8\ \mathrm{ms}$ block PBFDAF in Exercise [E06-30](#e06-30), Part 2). Automotive In-Car Communication (ICC) ITU-T P.1150 arrival-difference limits and comb notching are analyzed in [Chapter 11 §11.4](11_selection-guide.md#sec-11-4), and open-ear hear-through acoustic coupling is treated in [Chapter 14 §14.10](14_spatial-wearable-arrays.md#sec-14-10).

<a name="sec-6-8-2"></a>

#### 6.8.2 Industrial Engine Closed Loops (WebRTC AEC3 / SpeexDSP)

Returning to Figure 19(a)–(b) in §6.5.2, production full-duplex AEC wraps four system-level stages around the core linear subtractor: macroscopic pure-delay alignment (§6.4), double-talk and path-change adaptation control (§6.4), and frequency-domain RES/NLP plus CNG (§6.5.1). Hardware tuning must also preserve capture headroom: if a microphone preamp or ADC clips hard under loud sound pressure, near-end speech peaks riding atop the echo are permanently destroyed and no downstream RES can recover them—software must monitor clipping flags to freeze updates and pull back front-end gain.

**WebRTC AEC3 architecture and foreground/shadow dual-filter closed loop.** In open-source WebRTC AEC3, the host supplies $10\ \mathrm{ms}$ frames and the engine regroups continuous samples into $64$-sample blocks—choosing $64=2^6$ rather than the $160$ samples of a $10\ \mathrm{ms}$ frame so its $2N=128$-point radix-2 FFT runs fast with clean memory alignment ($4\ \mathrm{ms}$ per block on the $16\ \mathrm{kHz}$ lowest subband, so two frames supply five blocks). Four coordinated stages run in closed loop:

- **Circular reference buffer and two-stage delay tracking**: Far-end playback feeds a circular buffer. An external delay estimator runs the decimated matched filters and lag-histogram aggregator from §6.4 to adjust buffer read offsets, while an internal filter analyzer tracks the peak of each capture channel's high-pass-filtered main impulse response, flooring its lag to a $64$-sample block index to guide reference alignment and residual modeling.
- **Foreground and shadow dual-filter selection and reset**: Two partitioned frequency-domain filters share the aligned reference on each capture channel's $0$–$8\ \mathrm{kHz}$ lowest subband and cooperate through three rules:

    1. **Conservative vs. agile gain split**: The foreground filter uses conservative error-spectrum-regulated gains that clamp tightly during double-talk to protect near-end speech; the shadow filter uses aggressive NLMS-like steps to probe path jumps quickly;
    2. **Power-based output selection**: When shadow output is enabled, the engine selects between foreground and shadow residuals from residual, capture, and estimated echo powers, applying a short crossfade on transitions;
    3. **Shadow reset**: After five consecutive blocks with higher shadow residual power, the engine copies foreground coefficients back into the shadow filter to recover from double-talk divergence (a separate coherence-gated two-way teaching controller is analyzed in [E06-30](#e06-30), Part 3).

- **Residual-echo coupling and dual-probe debugging**: Downstream of linear subtraction, online subband and fullband ERLE estimators feed a residual-echo power-spectrum estimator combining linear scaling $|\hat Y|^2/\widehat{\mathrm{ERLE}}$, an exponential late-reverberation tail model, and playback saturation headroom before driving spectral suppression and CNG.

    At integration time, render and capture streams arrive on their respective callbacks, and the host reports combined render-plus-capture buffering delay before capture processing (clamped to $0$–$500\ \mathrm{ms}$ with a warning if out of range). By default the engine aligns its reference using the internal estimator and uses the external delay only when explicitly configured.

    Always instrument both the pre-RES linear residual and the final post-processed output during tuning rather than judging from post-NLP output alone; when placed upstream of multichannel beamforming or WPE, follow the linear-residual feed and side-chained residual-PSD rule of §6.7.1 and [Chapter 7 §7.6](07_wpe-dereverberation.md#sec-7-6).

**SpeexDSP learning rate and asynchronous underruns.** [SpeexDSP](https://gitlab.xiph.org/xiph/speexdsp) runs Alternating Unconstrained MDF (AUMDF), regressing changes in output and estimated-echo power spectra to estimate echo leakage and continuously scale learning rate via the residual-to-total error power ratio, while an optional preprocessor handles residual suppression ([Valin, 2007, §III-A](https://jmvalin.ca/papers/valin_tasl2007.pdf)).

Integrating its asynchronous playback/capture wrapper frequently triggers a subtle false failure: if capture callbacks start ahead of playback callbacks or thread jitter causes queue underruns, the wrapper silently bypasses raw uncancelled microphone frames (and queues single-channel frame lengths without interleaved multichannel support). Verify callback order, underrun counters, and channel mapping with staggered single impulses during bring-up. For exact C/C++ file paths, internal class/function names, pinned commit hashes, and CLI reproduction steps for both WebRTC AEC3 and SpeexDSP, consult the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec).

<a name="sec-6-9"></a>

### 6.9 Full-Duplex Evaluation Standards, Acceptance Matrices, and Fault Diagnosis

Isolated claims of "how many dB an algorithm cancels" divorced from call regime, standard formulas, and dual-probe isolation cannot guide product decisions. This section standardizes ITU-T communication metrics, black-box dual-run probing, production acceptance matrices, and systematic fault diagnosis.

<a name="sec-6-9-1"></a>

#### 6.9.1 Objective Metrics, ITU-T Full-Duplex Standards, and Dual-Run Probing

**Three core power-ratio metrics: ERL, ERLE, and SER.** Over the same valid scoring window $\mathcal W$, using playback reference $x[n]$, pre-AEC true echo component $y[n]$, near-end target speech $s[n]$, and post-AEC residual echo component $e_{\mathrm{echo}}[n]$, define three fundamental physical ratios:

$$\begin{aligned}
\mathrm{ERL}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|x[n]|^2}
                            {\sum_{n\in\mathcal W}|y[n]|^2},\\
\mathrm{ERLE}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|y[n]|^2}
                             {\sum_{n\in\mathcal W}|e_{\mathrm{echo}}[n]|^2},\\
\mathrm{SER}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|s[n]|^2}
                            {\sum_{n\in\mathcal W}|y[n]|^2}.
\end{aligned}\tag{6-35}$$

Read each definition's physical role and boundary carefully:

- **ERL (Echo Return Loss)**: Measures **physical acoustic isolation** from loudspeaker to microphone prior to any algorithm. Higher ERL means weaker acoustic coupling; compact smart speakers or speakerphones at high volume can experience ERL as low as $0$–$6\ \mathrm{dB}$ or even negative values, placing extreme demands on downstream AEC;
- **ERLE (Echo Return Loss Enhancement)**: Measures echo attenuation contributed by the AEC algorithm itself (requiring $E_y>0$; never pad silent windows with tiny floors to manufacture scores). Quick mental anchors: residual energy at $0.0063$ corresponds to $\mathrm{ERLE}\approx 22.0\ \mathrm{dB}$, and $10^{-4}$ ($1\%$ amplitude) corresponds to $40\ \mathrm{dB}$.

    In real STFE recordings, ambient noise $E_v$ floors the output denominator, capping measured total power ratios (e.g., a $20\ \mathrm{dB}$ acoustic SNR caps observed total power ratio at $\approx 20.04\ \mathrm{dB}$; see [E06-05](#e06-05)). Always specify whole-window summed energy vs. arithmetic averages of per-block dB scores (which can diverge by over $10\ \mathrm{dB}$; see [E06-18](#e06-18)); during double-talk (DT), output preserves near-end speech $s[n]$, so mixed-input-to-total-output power ratio is never $\mathrm{ERLE}$;

- **SER (Signal-to-Echo Ratio)**: Measures near-end speech power relative to true pre-AEC echo during double-talk; lower values (e.g., $-10$ to $-20\ \mathrm{dB}$) mean near-end speech is heavily buried under echo.

**Echo loss and double-talk performance in hands-free terminals.** For far-end single talk, measure how much playback echo the terminal returns. During double talk, also measure speech attenuation in the sending and receiving paths and the echo heard by the far-end listener. See [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5) for the engineering evaluation workflow.

**Weighted terminal coupling loss (TCLw)** applies the ITU-T G.122 frequency weights to echo loss from the receive network interface to the send network interface. With consistent tap points, scoring windows and gains, $\mathrm{ERL}+\mathrm{ERLE}_{\mathrm{total}}$ approximates the total loss when frequency weighting is ignored. The single-talk limit depends on the terminal, bandwidth and test conditions. For example, P.1110 (03/2017) clause 11.11.1.1 specifies $46\ \mathrm{dB}$ for unweighted TCL at nominal volume. [P.340 (05/2000) clause 10.3.2.1](https://www.itu.int/rec/T-REC-P.340-200005-S) · [P.1110 (03/2017)](https://www.itu.int/rec/T-REC-P.1110-201703-S)

**Scope of G.167 and G.168.** The withdrawn G.167 covered acoustic echo controllers. P.340 (2000) took over clauses 1–5 and G.161 (2002) took over section 6. G.168 covers digital network echo cancellers, including echo from impedance mismatch in telecom hybrids. P.1100 and P.1110 address hands-free terminals in vehicles. [ITU-T G.167 withdrawal notice](https://www.itu.int/rec/T-REC-G.167) · [ITU-T G.168](https://www.itu.int/rec/T-REC-G.168)

The table shows the separate categories from P.340 (05/2000), Table 4 in clause 8.1 and clause 8.2. In plain terms: $A_{H,S,\mathrm{dt}}$ (sending attenuation) measures how much your own voice gets dimmed when you interrupt (smaller means less chopping); $A_{H,R,\mathrm{dt}}$ (receiving attenuation) measures how much the far-end voice on your speaker gets ducked during double-talk (smaller means less muffling); and $\mathrm{TELR}_{\mathrm{dt}}$ (double-talk talker echo loudness rating) increases as the echo heard by the far-end talker grows quieter.

| Double-talk behavior | Sending range (dB) | Receiving range (dB) | $\mathrm{TELR}_{\mathrm{dt}}$ (dB) |
|---|---:|---:|---:|
| 1 (full duplex) | $\le 3$ | $\le 3$ | $\ge 37$ |
| 2a (partial duplex) | Above $3$ through $6$ | Above $3$ through $5$ | From $33$ to below $37$ |
| 2b (partial duplex) | Above $6$ through $9$ | Above $5$ through $8$ | From $27$ to below $33$ |
| 2c (partial duplex) | Above $9$ through $12$ | Above $8$ through $10$ | From $21$ to below $27$ |
| 3 (no duplex capability) | $>12$ | $>10$ | $<21$ |

For example, bypassing AEC may leave the sending and receiving levels almost unchanged while the far-end listener still hears a strong echo. For product acceptance, record all three results and test conditions, then apply the chosen terminal specification. ITU lists P.340 (07/2026) as the current prepublished edition. Consult the edition applicable to the product. [P.340 (05/2000) clause 8](https://www.itu.int/rec/T-REC-P.340-200005-S) · [P.340 (07/2026) status](https://www.itu.int/rec/T-REC-P.340-202607-P)

**Subjective listening, POLQA, and AECMOS.** Power ratios do not capture musical noise or clipped syllables. P.800 and P.808 provide general and crowdsourced listening methods respectively. P.831 covers network echo cancellers and describes conversation, talking-and-listening, and third-party listening. P.832 covers subjective assessment of hands-free terminals. Follow the conditions in the specification for the terminal being tested. [ITU-T P.831](https://www.itu.int/rec/T-REC-P.831/en) · [ITU-T P.832](https://www.itu.int/rec/T-REC-P.832/en) · [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5)

**ITU-T withdrew the P.862 series (PESQ) on January 5, 2024** and directed users to **P.863 (POLQA)**. POLQA requires a time-aligned clean reference speech track. [P.862 status](https://www.itu.int/rec/T-REC-P.862) · [P.863](https://www.itu.int/rec/T-REC-P.863-201803-I) · [P.863.1](https://www.itu.int/rec/T-REC-P.863.1-201906-I)

[AECMOS (Purin et al., ICASSP 2022, Features)](https://arxiv.org/html/2110.03010v3#S4.SS1) can score recordings without a clean near-end reference. It takes the far-end playback reference, the near-end microphone mixture, and the enhanced output, and predicts $1$–$5$ **Echo DMOS** and **Other Degradation DMOS** scores separately; release sign-off still requires blind human listening and downstream ASR Word Error Rate (WER).

**A two-run probe for near-end fidelity during double-talk.** To test a black-box processor $A$ without accessing its taps, apply a classic controlled-variable experiment: feed identical playback $x[n]$, echo-plus-noise baseline $d_0[n]$, and fresh initial state in both runs, changing only whether near-end speech $s[n]$ is added, then subtract the two outputs to cancel the unchanged baseline. The first run gives $y_0=A(x,d_0)$.

In the second run add a known, unclipped near-end waveform $s[n]$ with $\sum_{n\in W}s^2[n]>0$ over the scoring window $W$. The resulting $y_1=A(x,d_0+s)$ and the baseline $y_0$ are processor outputs. Equation (6-1) uses $y[n]$ for the true echo. The [two-run test script](../codes/chapters/ch06/aec_controlled_doubletalk.py) implements this comparison.

First calibrate and compensate $A$'s **intrinsic block pipeline latency** using a separate zero-reference single-sample impulse—for instance, WebRTC AEC3's linear output carries $64$-sample intrinsic latency and its final output carries $128$ samples, so uncompensated delay yields near-zero false projection gains even on lossless pass-through. After alignment, compute the output increment $\Delta[n]$, projection gain $g_\Delta$, and relative squared error $E_\Delta$:

$$\begin{aligned}
\Delta[n]&=y_1[n]-y_0[n],\\
g_{\Delta}
&=\frac{\sum_{n\in W}\Delta[n]s[n]}
       {\sum_{n\in W}s^2[n]},\\
E_{\Delta}
&=\frac{\sum_{n\in W}(\Delta[n]-s[n])^2}
       {\sum_{n\in W}s^2[n]}.
\end{aligned}\tag{6-36}$$

If $A$ passes near-end speech transparently inside $W$ without state perturbation, $\Delta[n]\equiv s[n]$, yielding $g_\Delta=1, E_\Delta=0$; generally, the Pythagorean orthogonal bound $E_\Delta\ge(g_\Delta-1)^2$ holds (derived in Exercise [E06-20](#e06-20)), so always inspect $(g_\Delta,E_\Delta)$ as a pair, accompanied by a zero-reference blank control to isolate fixed built-in high-pass or pre-emphasis filtering.

<a name="sec-6-9-2"></a>

#### 6.9.2 Test Coverage and Production Regression Matrix

A rigorous product-grade AEC sign-off delivers three scorecards together: **STFE dual-probe separation** (logging both linear output and final output so aggressive gating cannot hide linear mismatch), **path-change reconvergence dynamics** (defining physical perturbations and tracking recovery time and pass rates), and **multi-SER double-talk two-way balance** (jointly evaluating echo leakage, near-end preservation, and $A_{H,S,\mathrm{dt}}$). The matrix below spans full product acceptance (C1–C13):

| # | Test Item | Conditions | Recorded Outputs | Threshold Source |
|---|---|---|---|---|
| C1 | Converged linear-stage STFE ERLE | Far-end single-talk excluding cold start | Mean or quantiles, scoring window, input & linear tap points | Target-device linear baseline |
| C2 | STFE final output & TCLw | Same recording as C1 | Final residual, TCLw, AECMOS Echo DMOS, listening scores | Applicable terminal specification, edition and test clause, or project target |
| C3 | Cold-start convergence | Specified initial state and playback material | Time distribution from playback onset to reach baseline | Interactive latency & task spec |
| C4 | Path-change reconvergence | Defined movement, occlusion, or route-switch action | Recovery time, success ratio, peak transient residual | Maximum tolerable interruption for target use case |
| C5 | Double-talk speech quality and send/receive attenuation | Defined SER grid, talkers and DT schedules | Near-end quality, send/receive attenuation, $\mathrm{TELR}_{\mathrm{dt}}$, and intelligibility | Applicable test clause or listening baseline |
| C6 | Double-talk echo leakage | Same corpus as C5 | AECMOS Echo DMOS and human blind listening | Fixed model version & listening protocol |
| C7 | STNE near-end degradation | Near-end single-talk, AEC on vs. bypassed | Spectral delta, objective quality, downstream task, listening | Bypass baseline & allowed degradation |
| C8 | Idle/silence stability | Longest project idle duration plus path change while idle | Coefficient drift and recovery upon playback resumption | Max session duration & operating states |
| C9 | Nonlinear & Smart PA playback | High playback levels, heavy bass excursion, and active limiting (incl. DT) | Linear residual, final residual, near-end distortion | Acoustic overload & sound-quality spec |
| C10 | Sample Rate Offset (SRO) | Real playback/capture clock domains over max call duration | Delay drift curve, SRC state, residual trend | Clock tolerance & max session length |
| C11 | Output switching & packet drops | Supported route switches and fault injection | Delay re-search time, recovery time, audio continuity | Conversational continuity requirements |
| C12 | Industry certification clauses | Generated per selected standard and profile | Mandated metrics and statistical aggregation | Specific standard edition and clause |
| C13 | Downstream tasks | Identical inputs with AEC bypassed vs. enabled | Wake-word, ASR, or conferencing KPI delta | Task baseline & allowed regression |

For daily firmware builds and factory QA, distill seven fast smoke regressions from C1–C13 (A1–A7):

| # | Regression Item | Fast Method (Maps to C1–C13) | Pass Criterion |
|---|---|---|---|
| A1 | Reference tap check | Toggle sources/volume/DRC/Smart PA on signal graph (C9) | Locked at late T5 node tracking all playback changes |
| A2 | Delay & switch coverage | Check delay logs under jitter & route switches (C10–C11) | Search span and taps retain causal margin |
| A3 | STFE dual probes | Log linear and final outputs on fixed STFE clips (C1–C2) | Both nodes meet baseline and TCLw targets |
| A4 | Bidirectional DT regression | Score near-end and echo on versioned DT suite (C5–C6) | Attenuation category, leakage, and stability pass |
| A5 | Path-jump recovery | Run repeatable movement or occlusion action (C4) | Recovers within deadline; report failure ratio |
| A6 | Blind human listening | Pre-specified sample count and randomized protocol (C12) | Protocol statistical criterion governs sign-off |
| A7 | Automated trend check | Pinned models, binaries, and corpora (C13) | Regression tracking only; thresholds anchored by human review |

<a name="sec-6-9-3"></a>

#### 6.9.3 Fault Diagnosis and Common Engineering Pitfalls

When field testing reports lingering echo or clipped double-talk, follow a **four-step triage order**. First, confirm the reference tap sits downstream of mixing, EQ, DRC, and Smart PA protection (T5 rule). Second, inject a delay step to verify bulk delay lies inside causal taps $[0,L-1]$ without long-call SRO ramp. Third, inspect ADC/amplifier clipping and double-talk linear tap stability. Only after ruling out these system defects should you compare algorithms on identical locked recordings using dual-probe logs. The table below catalogs eight classic faults (D1–D8):

| # | Symptom | Quantity Measured | Tool / Signal | Diagnostic Criterion |
|---|---|---|---|---|
| D1 | ERLE below project baseline | Agreement between reference and actual playback | Compare reference vs. physical playback; inspect T1–T5 tap | Reference must track source switches, volume, DRC, and Smart PA protection synchronously |
| D2 | ERLE stops climbing | Delay mismatch or non-causality | Cross-correlation peak, Fig. 26(a), delay-estimator logs | Verify search span and reference buffer first, then confirm aligned nonzero path lies inside $[0,L-1]$ |
| D3 | Slow post-double-talk recovery | Adaptation control and gating | DTD decisions, step size, foreground/shadow switches, mismatch logs | Recovery matches single-talk baseline on same unit without stalling or lockup |
| D4 | ERLE plateaus with rising volume | Nonlinear distortion share | Multi-level ERLE sweep vs. harmonic distortion | Lowering playback level reduces nonlinear residual proportionally (Fig. 27 mechanism) |
| D5 | Choppy/muffled voice or dead background | Over-aggressive RES/NLP | Bypass RES; score P.863 if clean ref exists, else AECMOS Other DMOS, blind listening, and task KPIs | Bypass improves near-end $\to$ raise gain floor $G_{\min}$ or reduce oversubtraction $\alpha$ |
| D6 | Abrupt silence background jumps | CNG spectrum and level | Compare silence-segment spectrum against real ambient noise | Check $\hat\Phi_{vv}$ tracking speed and band coloration per Eq. (6-12) alongside blind listening |
| D7 | Gradual degradation over long calls | Cumulative Sample Rate Offset (SRO) drift | Delay-estimate trace across maximum target call length | Residual clock skew must be eliminated via SRC tracking to preserve coherence and KPIs |
| D8 | Failure after song/device switch | Delay jump or async underrun | Event-aligned ERLE, delay trace, and queue underrun counters | Delay re-search completes within deadline with zero async bypass underruns |

**Cumulative ledger of Sample Rate Offset (SRO).** When an external USB speaker and built-in microphone run on separate crystals differing by $10\ \mathrm{ppm}$ ($10^{-5}$), at $16\ \mathrm{kHz}$ they drift apart by $0.16$ samples every second—accumulating $576$ samples ($36\ \mathrm{ms}$) of slippage over a $1$-hour call. Discrete integer delay jumps cannot cure the continuously rotating intra-frame phase ramp (see Exercise [E06-15](#e06-15)); long cross-clock calls require online SRO estimation driving fractional-delay asynchronous resampling (SRC), whereas sharing one master clock (MCLK/BCLK) between DAC and ADC eliminates SRO at the hardware root.

For faults D1–D8, start with the playback path. A tap upstream of processing or Smart PA protection can miss part of the emitted signal (§6.8.1, D1). A rapidly switching beamformer changes the path seen by a downstream AEC (§6.7.1), and extending a linear FIR cannot remove a clipping floor (§6.3, D4).

Check the adaptation and its measurements separately. Gate adaptation or exponential forgetting during far-end silence (§6.6.4, C8), and keep double-talk total-power ratios separate from $\mathrm{ERLE}$ (§6.9.1). At release, inspect the A3/A4 two-run logs and A6 blind listening results alongside the averaged automated scores.

<a name="sec-6-9-4"></a>

#### 6.9.4 Code and Open-Source Implementation Guide

Pure-NumPy instructional implementations matching every derivation in this chapter reside under the [Chapter 6 code directory](../codes/chapters/ch06/). Core linear modules cover the [time-domain NLMS and ERLE kernel](../codes/chapters/ch06/core/aec.py), [partitioned frequency-domain PBFDAF kernel](../codes/chapters/ch06/core/aec_partitioned.py), [two-band Haar subband kernel](../codes/chapters/ch06/core/aec_subband.py), [IPNLMS kernel](../codes/chapters/ch06/core/aec_ipnlms.py), and [Affine Projection APA kernel](../codes/chapters/ch06/core/aec_affine_projection.py).

State-space, gating, timing, and nonlinear modules cover the [full-matrix RLS kernel](../codes/chapters/ch06/core/aec_rls.py), [Joseph-form matrix Kalman kernel](../codes/chapters/ch06/core/aec_kalman_matrix.py), [four-state NCC detector](../codes/chapters/ch06/core/double_talk.py), [reference gain and echo-tail module](../codes/chapters/ch06/core/reference_timing.py), and [Legendre nonlinearity and TV-APF module](../codes/chapters/ch06/core/nonlinear_and_stereo.py).

Any streaming blockwise AEC must enforce one fundamental state discipline: **continuing across block boundaries requires carrying over not just the filter weights, but also the trailing $L-1$ reference history samples of the preceding block.**

Take the frozen two-tap check in the [streaming block-continuity demo](../codes/chapters/ch06/aec_streaming_demo.py) ($h=[0.5,0.25]$, $x=[1,2,3,4]$, $\mu=0$): at sample $n=2$, the true echo is $y[2]=0.5\times 3+0.25\times 2=2.0$; if a block boundary preserves weights while zeroing the reference history buffer, block 2 predicts $\hat y[2]=1.5$, omitting $h[1]x[1]=0.5$ and creating a spurious $0.5$ residual. Preserving the full reference history buffer guarantees bit-identical equivalence between arbitrary chunking and whole-stream execution.

For third-party industrial open-source codebases—including SpeexDSP, WebRTC AEC3 paired-recording comparisons, and frontier repositories such as DTLN-aec, NKF, Meta-AF, and end-to-end neural adaptation control with file-by-file navigation, API caveats, and reproduction commands—consult the [AEC Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#aec) and [Industrial Deployment Research Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md).

For bench qualification of any candidate AEC module, lock one paired test corpus and sweep **normal alignment, fixed delay injection, brief reference dropout, and abrupt path change**, logging four synchronized streams: linear echo replica, linear residual, final post-suppressed output, and gating telemetry.

**Chapter summary and figure index.** This chapter first builds the core backbone across linear echo modeling, NLMS/PBFDAF, loudspeaker nonlinearities and Smart PA tap-offs, delay alignment and double-talk control, and RES/CNG plus learning-based hybrid AEC (§6.1–§6.5), then deepens into advanced linear adaptive routes, array/stereo decorrelation, playback-chain tap-offs, industrial closed loops, and full-duplex evaluation and triage (§6.6–§6.9). For a consolidated index of all 16 chapter figures and companion audio assets, see the [Overview Figure Map](00_overview.md) and the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-6-10"></a>

### 6.10 Conceptual Self-Check and Selected Exercises

**Conceptual Self-Check Questions**: These 14 questions focus on physical mechanisms and engineering architecture; try answering closed-book first before consulting the reference explanations below, then proceed to `E06-01`–`E06-32` for quantitative verification.

1. Write down the three-term microphone observation model Eq. (6-1) from memory, define each symbol physically, state the core goal of AEC, and explain the fundamental distinction between digital waveform subtraction (AEC) and physical acoustic wave superposition in air (ANC / in-cabin ICC).

2. Summarize the three-step physical progression from instantaneous squared error (LMS) to energy-normalized NLMS Eq. (6-3), and distinguish the causal "a priori residual" from the algebraic check "a posteriori residual."

3. Explain the convergence-speed vs. steady-state-misadjustment trade-off of step size $\mu$ and the physical meaning of persistent excitation: why can a steady single-tone reference never uniquely identify a multi-tap echo path?

4. Explain how total path length $L$, new-block length $N$, partition count $P=L/N$, and FFT length $2N$ fit together in Partitioned-Block Frequency-Domain Adaptive Filtering (PBFDAF): why does the leading half-block from history add zero framing wait, and why must one distinguish "discarding the leading half-block from the previous block on prediction" from "zeroing the trailing invalid half-block of candidate weights on gradient projection"?

5. Explain why a one-sample odd delay introduces cross-band coupling in a critically sampled subband filterbank (or non-overlapping short-window DFT), and how modern subband AEC avoids this bottleneck via oversampled filterbanks or NSAF.

6. Referring to Figure 27(a)–(b), explain from subspace orthogonality where the loudspeaker nonlinear residual floor arises, why generalized Hammerstein models prefer orthogonal Legendre polynomial bases over raw monomial powers $\{x, x^3, x^5\}$, and why Smart PA excursion and thermal protection limiters require moving the reference tap-off downstream.

7. Write down the sliding-window peak definition Eq. (6-9) for the Geigel double-talk detector, explain why the telephone-line assumption $T=0.5$ fails on hands-free room terminals, and explain why the practical recursive form Eq. (6-10) of vector Benesty NCC requires `[0, 1]` clipping protection.

8. Compare the pros and cons of "binary hard freezing," "continuous soft step-size scaling (e.g., frequency-domain Kalman gating)," and "foreground/shadow dual-filter coordination" during double-talk.

9. On a double-talk time–frequency tile at harsh $\mathrm{SER}=-20\ \mathrm{dB}$, contrast the physical effect on local signal-to-echo ratio of "front-end linear echo waveform subtraction" versus "multiplying the mixture by a real scalar spectral gain."

10. Summarize one core selection rule for each of the three microphone-array/AEC cascade orders (AEC $\to$ BF, BF $\to$ AEC, GEIC), and explain how frequency-domain regularization (MC-FDAF) and Time-Varying All-Pass Filtering (TV-APF) complement each other in stereo multi-reference AEC.

11. Mark reference tap-off points T1–T5 along the digital playback chain, explain why T5 immediately upstream of the DAC is preferred, and explain from convolution memory why "filtering an early reference first and multiplying the output by current volume gain $g[n]$ afterward" leaks residual across volume transitions.

12. Write down the frequency-domain Wiener RES gain and Comfort Noise Generation (CNG) synthesis equations Eq. (6-12), explain the roles of oversubtraction $\alpha$, minimum gain floor $G_{\min}$, and the CNG power-continuity term, and outline how they cooperate with the circular reference buffer, matched-filter delay estimation, and foreground/shadow dual filters in an industrial AEC engine.

13. Distinguish what objective $\mathrm{ERLE}$, human subjective MOS, and automated AECMOS measure, explaining why ambient noise caps measured single-talk readings and why double-talk total input/output power ratio is never $\mathrm{ERLE}$.

14. Explain what $\mathrm{ERL}$, $\mathrm{TCLw}$ and $\mathrm{SER}$ measure. What double-talk failure can attenuation measurements alone miss, and what evidence does $\mathrm{TELR}_{\mathrm{dt}}$ add? Explain the scope of G.167 and G.168 and what regressions A3 (linear and final taps) and A4 (both directions) test.

**Reference Explanations for the 14 Conceptual Self-Check Questions**:

1. Equation (6-1) reads $d[n]=s[n]+(x*h)[n]+v[n]$, where $d[n]$ is the microphone mixture, $s[n]$ is near-end speech to preserve intact, $x[n]$ is the known playback reference, $h[\ell]$ is the equivalent linear echo path, and $v[n]$ is ambient and circuit noise. AEC subtracts digital replica $\hat y[n]$ inside the uplink chain to stop echo returning to the far end without canceling room sound in air; ANC uses acoustic wave superposition in air to suppress noise, whereas automotive ICC reinforces speech. The former is constrained by the primary-minus-secondary acoustic travel time; the latter must control the reinforced-minus-direct first-arrival difference at the listening position (less than $15\ \mathrm{ms}$ under ITU-T P.1150; see §6.1.1).

2. Take the negative gradient of instantaneous squared error $J[n]=e^2[n]$ with respect to weights to obtain the LMS direction $e[n]\vec x[n]$; scale by a step size; and divide by sliding window energy $\|\vec x[n]\|^2+\varepsilon$ to remove quadratic sensitivity to input amplitude, yielding Eq. (6-3). The a priori residual uses pre-update weights and is the real-time causal output forwarded downstream; the a posteriori residual re-evaluates the same sample using post-update weights solely to verify single-step 1-D orthogonal projection contraction (see §6.1.2).

3. Raising $\mu$ speeds up cold start and post-jump reconvergence, but injects more noise and missed double-talk into taps, raising steady-state misadjustment. Each sample corrects only the 1-D projection along $\vec x[n]$; any lagged copies of a steady real sinusoid span only a 2-D subspace ($\operatorname{rank}(\mathbf R_{xx})=2$), making normal equations underdetermined and singular for $L\ge 3$ so hidden nullspace tap errors erupt into echo leakage once wideband speech arrives (see §6.1.2 and Worked Example 6-5).

4. Splitting length-$L$ path into $P=L/N$ partitions of length $N$ pairs each incoming $N$-sample block with the already buffered previous $N$ samples for a $2N$-point FFT, so framing wait depends only on $N/f_s$. Forward prediction discards the leading $N$ samples from the previous block, some of which can contain wrap-around terms. The valid error is prepended with $N$ zeros before its FFT; during constrained updates, candidate weights are IFFTed back to time domain to zero the trailing $N$ invalid lag slots so adjacent partitions never double-count the same physical delay (see §6.2.1–§6.2.2).

5. Critical decimation breaks shift invariance: an odd sample delay swaps even/odd polyphase alignment across block boundaries, forcing output subbands to depend on both same-band and cross-band inputs; dropping off-diagonal terms prevents aliasing cancellation. Modern subband AEC either uses high-stopband-attenuation oversampled filterbanks to suppress aliasing below the noise floor, or adopts NSAF to update one fullband time-domain filter from subband-whitened errors (see §6.6.1).

6. Because the $\tanh$ saturation curve in Fig. 27(b) has nonzero curvature relative to a straight secant, continuous speech produces higher harmonics and intermodulation terms orthogonal to the linear span of lagged reference samples, pinning even optimal linear taps at the horizontal floor in Fig. 27(a). In generalized Hammerstein models, raw odd powers $\{x,x^3,x^5\}$ form a Hilbert-type ill-conditioned matrix on $[-1,1]$, whereas orthogonal Legendre polynomials remove lower-order collinearity and slash condition numbers. Smart PA excursion/thermal protection introduces real-time time-varying high-pass shifts and limiting, requiring the reference tap-off to move downstream of protection (or use IV-sense voltage/current loopback; see §6.3).

7. The sliding peak is $M[n]=\max_{0\le\ell<L}|x_a[n-\ell]|$. Telephone hybrids typically guarantee $\ge 6\ \mathrm{dB}$ echo loss, whereas constructive room reflections easily drive single-talk $|d|/M>0.5$ into false freezes while strong isolation causes soft near-end speech to be missed. Vector Benesty NCC pools true multi-tap echo energy via a whitened quadratic form; its practical recursion Eq. (6-10) replaces $\mathbf R_{xx}^{-1}\vec r_{xd}$ with $\hat{\vec w}[n]$, so $\hat{\vec r}_{xd}^\top\hat{\vec w}$ can exceed $\hat\sigma_d^2$ or go negative during cold start or polarity jumps, necessitating `[0, 1]` clamping and energy gating (see §6.4).

8. Binary freezing cleanly halts gradient corruption once double-talk is flagged, but locks the filter when path jumps are misclassified as double-talk; continuous soft step sizes (such as Kalman gain contraction when $\Psi_m$ rises) transition smoothly but hinge on variance-estimator accuracy; industrial systems combine conservative foreground and agile shadow filters to balance double-talk stability with fast path recapture (see §6.4 and §6.8.2).

9. At $\mathrm{SER}=-20\ \mathrm{dB}$, echo power is $100\times$ near-end power. Phase-aligned linear waveform subtraction (e.g., $\hat Y=0.9Y$ leaving $0.1Y$) strips most echo without touching $S$, lifting local $\mathrm{SER}$ by $20\ \mathrm{dB}$ to $0\ \mathrm{dB}$; multiplying the mixture by a real scalar gain $g(S+Y)$ attenuates speech and echo in equal proportion, leaving local $\mathrm{SER}$ inside that tile unchanged (see §6.5.2).

10. **AEC $\to$ BF** decouples each microphone's physical echo path from adaptive beam changes and shares one reference FFT across the array, making it the default when compute permits. **BF $\to$ AEC** runs one canceller, with equivalent-path jumps $H_{\mathrm{eff}}$ when beam weights change. **GEIC** optimizes jointly at the highest state complexity. In stereo AEC, MC-FDAF regularizes ill-conditioned cross-spectral matrices. If the regression is rank-deficient, try playback-side decorrelation such as TV-APF and check rank at the actual tap length (see §6.7).

11. T1 sits at the app source, T2 post-mixer/pre-EQ, T3 post-EQ/pre-DRC, T4 post-Smart-PA-limiter/pre-codec, and T5 at the latest synchronous digital loopback right before the DAC. Choosing T5 brings mixing, volume, DRC, and Smart PA protection inside the known reference; multiplying an early-reference prediction afterward by $g[n]$ mistakenly scales delayed reflections ($\ell\ge 1$) emitted under old gain $g[n-\ell]$ by current gain $g[n]$, leaking Eq. (6-34)'s transition error across the full reverberation tail (see §6.8.1).

12. Equation (6-12) gives $G_{\mathrm{RES}}(k,m)=\max\bigl(G_{\min},\,1-\alpha\hat\Phi_{e_{\mathrm{res}}}/\hat\Phi_{ee}\bigr)$ and $\hat S_{\mathrm{out}}=G_{\mathrm{RES}}E+\sqrt{\max(0,1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}}\,U$: $\alpha\ge 1$ strengthens conservative suppression, $G_{\min}$ prevents over-attenuation and musical noise, and the $1-G_{\mathrm{RES}}^2$ CNG term restores stationary background power continuity. In WebRTC AEC3's loop, the circular reference buffer and decimated matched filtering handle bulk delay, foreground/shadow dual filters emit linear residuals, and online ERLE plus late-reverberation residual estimation drive spectral suppression and CNG for smooth full-duplex output (see §6.5.1 and §6.8.2).

13. $\mathrm{ERLE}$ quantifies objective single-talk echo attenuation; human MOS captures blind conversational naturalness; AECMOS predicts Echo and Other degradation scores from far-end playback, the microphone mixture, and the enhanced output. Ambient noise $E_v$ floors single-talk output power to cap measured readings, while double-talk total output preserves near-end speech so mixed input/output power ratio is never $\mathrm{ERLE}$ (see §6.9.1).

14. Equation (6-35) gives $\mathrm{ERL}$ for path isolation, $\mathrm{ERLE}$ for cancellation improvement, and $\mathrm{SER}$ for near-end speech relative to echo. $\mathrm{TCLw}$ is frequency-weighted terminal coupling loss. The single-talk limit depends on the terminal. Double-talk tests should record send/receive attenuation and $\mathrm{TELR}_{\mathrm{dt}}$. G.167 covered acoustic echo controllers, with clauses taken over by P.340 and G.161. G.168 covers digital network echo cancellers. A3 checks linear and final far-end single-talk taps. A4 checks attenuation, echo leakage and weight stability during double talk. See [§6.9.1](#sec-6-9-1) and [§6.9.2](#sec-6-9-2).

The chapter has **32 runnable or hand-calculation exercises** (E06-01–E06-32). On a first pass, start with E06-01–E06-05 to check path length, adaptation freezing and echo measurement. Try the remaining Track 1 exercises after reading the corresponding sections.

| Exercise Tier | Exercise IDs | Core Topics Covered |
|---|---|---|
| **Track 1 exercises** | `E06-01`–`E06-07`, `E06-11`, `E06-14`–`E06-18` | Taps and excitation, double-talk freezing, phase and nonlinear limits, delay, reference dropout and energy scoring |
| **Track 2 and integration exercises** | `E06-08`–`E06-10`, `E06-12`–`E06-13`, `E06-19`–`E06-32` | Proportionate updates, RLS, subbands and multiple references build on [§6.6](#sec-6-6) or [§6.7.2](#sec-6-7-2). Later exercises cover APA, near-end fidelity, nonlinear bases, soft Kalman gating and comfort noise |

Companion verification scripts live in cross-chapter runners for [enhancement fundamentals](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py) (`E06-01`–`E06-06`) and [single-step updates](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py) (`E06-11`), plus chapter runners for [algorithm mini-cases](../codes/chapters/ch06/aec_algorithm_minicases.py) (`E06-07`) and [advanced adaptive exercises](../codes/chapters/ch06/aec_advanced_exercises.py) (`E06-08`–`E06-10`).

Additional runners live in the [Chapter 6 experiment suite](../codes/chapters/ch06/chapter06_experiments.py) (`E06-12`–`E06-20`, `E06-26`–`E06-27`, `E06-29`–`E06-32`), [affine-projection demo](../codes/chapters/ch06/aec_affine_projection_demo.py) (`E06-21`–`E06-24`), and standalone audio scripts (`E06-25`, `E06-28`); full audio catalog in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a id="e06-01"></a>

#### E06-01: Can a Single Impulse Make All Taps Converge?

Take reference $x=[1,0,0]$ and noiseless microphone echo $d=[0.8,-0.2,0.1]$, with $L=3$ taps, all-zero initial weights, step size $\mu=0.5$, and $\varepsilon=0$ (skipping updates whenever the sliding window is all zero). Write out the regression vectors, a priori residuals, and final taps sample by sample.

**Reference Solution**: Across the three samples, the regression vector sweeps sequentially through the three orthonormal basis vectors $[1,0,0]^\top$, $[0,1,0]^\top$, and $[0,0,1]^\top$. Because each update adjusts only the single tap just traversed without affecting the remaining zero-initialized taps, the three a priori residuals stay $0.8, -0.2, 0.1$, and the final weights stop at $[0.4,-0.1,0.05]^\top$—exactly half the true path. Note that at $n=1,2$ the current sample $x[n]$ is zero, yet the history window stays nonzero so updates proceed until the full vector zeroes at $n=3$. Convergence thus requires not only spanning every tap direction, but exciting each direction persistently over time.

<a id="e06-02"></a>

#### E06-02: Can a Two-Sample Delay Be Represented by Two Taps?

Take unit-impulse reference $x=[1,0,0,0]$ and pure two-sample-delayed echo $d=[0,0,1,0]$, with zero initial weights and $\mu=1$ ($\varepsilon=0$ on nonzero-energy windows; skip zero-energy windows). Compare final weights after four samples for $L=2$ versus $L=3$ taps (both using most-recent-sample-first regression vectors).

**Reference Solution**: An $L=2$ filter spans only lags $0$ and $1$; when the true echo $d[2]=1$ finally arrives at $n=2$, the two-tap window $[x[2],x[1]]^\top=[0,0]^\top$ has already shifted empty, yielding zero updates and leaking $[0,0,1,0]$ untouched.

With $L=3$ taps, the regression vector $[0,0,1]^\top$ at $n=2$ catches the delayed impulse and learns the true path $[0,0,1]^\top$ in one step. Because causal filtering emits the a priori residual *before* updating, the first arrival still produces a priori residual $1$, and subsequent impulses cancel completely (see related troubleshooting in the [Speex Official Manual](https://www.speex.org/docs/manual/speex-manual/node7.html)).

<a id="e06-03"></a>

#### E06-03: What Does Double-Talk Freezing Protect?

Let $x=[1,1,1,1]$ and $d=[1,1,2,2]$ (true single-tap path $h=1$, with near-end signal of amplitude $1$ added on the last two samples), initial weight $\hat w_0=0.9$, $\mu=0.5$, and $\varepsilon=0$. Compare weight trajectories over the final two samples when updates are frozen versus continued, and compute $\mathrm{ERLE}$ over the first two far-end single-talk samples.

**Reference Solution**: During the first two single-talk samples, weights move from $0.9$ to $0.95$ and $0.975$ (a priori residuals $0.1$ and $0.05$). Freezing updates on the final two samples holds the weight at $0.975$ and emits residuals $[1.025,1.025]$, preserving the unit-amplitude near-end signal intact; continuing updates pulls the weight off to $1.4875$ and $1.74375$, severely corrupting the true path $1$. Evaluating energy strictly over the first two single-talk samples gives echo mean square $1$ and a priori residual mean square $(0.1^2+0.05^2)/2=0.00625$, hence $\mathrm{ERLE}=10\log_{10}(1/0.00625)\approx 22.04\ \mathrm{dB}$.

<a id="e06-04"></a>

#### E06-04: Why Can Subtraction Make the Signal Louder?

At a single frequency bin, let the true echo be a nonzero complex number $Y$, and let the estimated replica have exact magnitude but phase error $\phi$, i.e., $\hat Y=e^{\mathrm{j}\phi}Y$. Evaluate the residual-to-original echo power ratio and ideal $\mathrm{ERLE}$ for $\phi=0^\circ, 60^\circ, 180^\circ$.

**Reference Solution**: Expanding the complex squared magnitude yields $|Y-\hat Y|^2/|Y|^2=|1-e^{\mathrm{j}\phi}|^2=(1-\cos\phi)^2+\sin^2\phi=2-2\cos\phi$. Substituting the three angles: at $\phi=0^\circ$, ratio is $0$ (ideal complete cancellation, corresponding to $+\infty\ \mathrm{dB}$, represented as `null` in companion scripts); at $\phi=60^\circ$, $\cos 60^\circ=0.5$ gives ratio $1$ ($\mathrm{ERLE}=0\ \mathrm{dB}$, the exact geometric threshold requiring $|\phi|<60^\circ$ for any attenuation); at $\phi=180^\circ$, the anti-phase replica $-Y$ turns subtraction into constructive addition $Y-(-Y)=2Y$, quadrupling residual power to $\mathrm{ERLE}=10\log_{10}(1/4)\approx -6.02\ \mathrm{dB}$.

<a id="e06-05"></a>

#### E06-05: Can the Noise Floor Mask Further Echo-Cancellation Gains?

Take true echo $\vec y=[1,1,-1,-1]^\top/2$ and orthogonal background noise $\vec v=[1,-1,1,-1]^\top/20$, giving microphone mixture $\vec d=\vec y+\vec v$. Suppose linear AEC cancels $100\%$ of the echo perfectly (leaving pure noise $\vec e=\vec v$). Compute the decibel ratio of total microphone input energy to total output energy.

**Reference Solution**: Because $\vec y^\top\vec v=0$, total input energy is $\|\vec y\|^2+\|\vec v\|^2=1+0.01=1.01$ and perfectly cancelled output energy is $\|\vec v\|^2=0.01$, giving $10\log_{10}(1.01/0.01)=10\log_{10}(101)\approx 20.04\ \mathrm{dB}$. Even though echo residual is strictly zero (true component $\mathrm{ERLE}=\infty$), a $20\ \mathrm{dB}$ ambient SNR caps external total-power meters at roughly $20.04\ \mathrm{dB}$—never mistake a noisy room's SNR ceiling for an algorithmic cancellation limit.

<a id="e06-06"></a>

#### E06-06: What Remains After Best Linear Projection of a Cubic Nonlinearity on a Pure Tone?

At $16\ \mathrm{kHz}$, take a $32000$-sample ($2\ \mathrm{s}$), $500\ \mathrm{Hz}$ pure sinusoid of amplitude $0.4$: $x[n]=0.4\sin\theta_n$ with $\theta_n=2\pi\cdot 500n/16000$. Suppose a memoryless cubic loudspeaker nonlinearity generates pure echo $d[n]=x[n]+2x^3[n]$ (no near-end speech or noise). Find the whole-record least-squares optimal linear gain $g=\langle x,d\rangle/\langle x,x\rangle$, linear replica $\hat d[n]=gx[n]$, residual waveform, and theoretical $\mathrm{ERLE}$ ceiling.

**Reference Solution**: Applying the triple-angle identity $\sin^3\theta=\frac{3\sin\theta-\sin(3\theta)}{4}$ separates $x^3[n]=0.064\sin^3\theta_n$ into fundamental distortion and a third harmonic:

$$\begin{aligned}
d[n]&=0.4\sin\theta_n
      +2\times 0.064\times\frac{3\sin\theta_n-\sin(3\theta_n)}{4}\\
&=0.496\sin\theta_n-0.032\sin(3\theta_n).
\end{aligned}$$

Because $2\ \mathrm{s}$ spans an exact integer ($1000$) number of $500\ \mathrm{Hz}$ cycles, $\sin\theta_n$ and the $1500\ \mathrm{Hz}$ third harmonic $\sin(3\theta_n)$ are strictly orthogonal over the window. Least-squares projection absorbs the fundamental completely ($g=0.496/0.4=1.24$, $\hat d[n]=0.496\sin\theta_n$), leaving the third harmonic untouched in the residual: $e[n]=-0.032\sin(3\theta_n)$. Mean powers are $P_d=(0.496^2+0.032^2)/2=0.12352$ and $P_e=0.032^2/2=0.000512$, establishing the theoretical ceiling for *any* LTI filter under this excitation:

$$\begin{aligned}
\mathrm{ERLE}&=10\log_{10}\frac{P_d}{P_e}
=10\log_{10}(241.25)
\approx 23.8247\ \mathrm{dB}.
\end{aligned}$$

See Figure 31 in §6.3 for the local time-domain residual waveform and the isolated $1500\ \mathrm{Hz}$ third-harmonic DFT magnitude peak, visually illustrating why LTI systems cannot cancel nonlinear harmonics across frequency.

<a id="e06-07"></a>

#### E06-07: How Does an Inverted-Polarity Echo Fool Maximum Positive Peak Picking?

Let unit-impulse reference $x=[1,0,0,0]$ pass through an inverted-polarity speaker or amplifier producing a pure two-sample delayed inverted echo $d=[0,0,-1,0]$. Define nonnegative-lag cross-correlation $r_{xd}[k]=\sum_n x[n]d[n+k]$ ($k=0,1,2,3$) and compare delay selection via "maximum signed value" versus "maximum absolute value" (polarity check in the [algorithm mini-cases script](../codes/chapters/ch06/aec_algorithm_minicases.py)).

**Reference Solution**: The four-point cross-correlation is $[0,0,-1,0]$. Coding `argmax(r_xd)` turns the true delay peak $-1$ at $k=2$ into the global minimum, falsely selecting the first tied zero at $k=0$ (off by $2$ samples); switching to `argmax(abs(r_xd))` correctly identifies the true bulk delay $k=2$.

<a id="e06-08"></a>

#### E06-08: Why Can't Pure Proportionate Adaptation Start from All-Zero Weights?

Set $L=2$, all-zero initialization $\hat{\vec w}=[0,0]^\top$, pure proportionate mode $\kappa=1$, $\varepsilon_g>0$, and $\delta>0$, for any nonzero $\vec x$ and nonzero residual $e$. Compute the update direction from Eq. (6-17).

**Reference Solution**: Setting $\kappa=1$ zeroes the uniform term $(1-\kappa)/(2L)=0$, while all-zero weights force every proportionate numerator $(1+\kappa)|\hat w_l|=0$ ($\varepsilon_g>0$ prevents division by zero in the denominator, but cannot rescue a zero numerator). Consequently $\mathbf G=\mathbf 0$ and $\mathbf G\vec x=\vec 0$, trapping both taps at zero forever. Practical proportionate rules must keep $\kappa<1$ (or impose a positive floor on $|\hat w_l|$ as in original PNLMS).

<a id="e06-09"></a>

#### E06-09: How Many Seconds Is RLS's "Memory Length"?

Under uninterrupted updates with forgetting factor $\lambda=0.99$, compute the exponential weight decay of a historical sample after $100$ updates, then convert $100$ steps to physical seconds for both "$16\ \mathrm{kHz}$ sample-by-sample updates" and "every $10\ \mathrm{ms}$ frame updates."

**Reference Solution**: After $100$ updates, relative weight decays to $0.99^{100}\approx 0.3660$ (close to $e^{-1}\approx 0.3679$). At one update per $16\ \mathrm{kHz}$ sample, $100$ steps span only $100/16000=0.00625\ \mathrm{s}$ ($6.25\ \mathrm{ms}$); at one update per $10\ \mathrm{ms}$ frame, $100$ steps span a full $1.0\ \mathrm{s}$. Quoting "$\lambda=0.99$ memory" without stating the update cadence carries no physical meaning.

<a id="e06-10"></a>

#### E06-10: Does a Two-Band Model Always Save Taps and Latency?

Given a fullband physical echo path of $L=4$ nonzero time-domain taps, find the minimum subband block order $K$, the total number of independent real weights in an unconstrained two-point Haar full cross-band representation, and the minimum additional samples one must wait after receiving the leading block sample before outputting the two-sample block.

**Reference Solution**: Expand the $L=4$ fullband FIR at the even sample $2m$ and odd sample $2m+1$ of block $m$, then group by two-sample input blocks $\vec x_{\mathrm{blk}}[m]=[x[2m],x[2m+1]]^\top$:

$$\begin{aligned}
d[2m]&=h[0]x[2m]+h[1]x[2m-1]\\
     &\quad+h[2]x[2m-2]+h[3]x[2m-3],\\
d[2m+1]&=h[0]x[2m+1]+h[1]x[2m]\\
       &\quad+h[2]x[2m-1]+h[3]x[2m-2],\\
\begin{bmatrix}d[2m]\\d[2m+1]\end{bmatrix}
&=\underbrace{\begin{bmatrix}h[0]&0\\h[1]&h[0]\end{bmatrix}}_{\mathbf P_0}\vec x_{\mathrm{blk}}[m]\\
&\quad+\underbrace{\begin{bmatrix}h[2]&h[1]\\h[3]&h[2]\end{bmatrix}}_{\mathbf P_1}\vec x_{\mathrm{blk}}[m-1]\\
&\quad+\underbrace{\begin{bmatrix}0&h[3]\\0&0\end{bmatrix}}_{\mathbf P_2}\vec x_{\mathrm{blk}}[m-2].
\end{aligned}$$

Because the odd-lag tap $h[3]$ reads the odd sample $x[2m-3]$ from two blocks earlier ($m-2$), $\mathbf P_2\neq\mathbf 0$, forcing minimum subband block order $K=\lfloor 4/2\rfloor+1=3$. Left-multiplying by $\mathbf H$ and inserting $\mathbf H^\top\mathbf H=\mathbf I_2$ gives three $2\times 2$ subband matrices $\mathbf G_k=\mathbf H\mathbf P_k\mathbf H^\top$ ($k=0,1,2$), tripling unconstrained real parameters to $4K=12$ ($3\times$ the original four time-domain taps).

Furthermore, after receiving even sample $x[2m]$, the system must wait $1$ sample for odd sample $x[2m+1]$ before applying Eq. (6-14). This confirms §6.6.1's takeaway: critically sampled full cross-band models illuminate aliasing physics, while practical compute reduction relies on oversampled diagonal subbands or NSAF.

<a id="e06-11"></a>

#### E06-11: If Reference and Near-End Are Orthogonal, Why Do Online Weights Still Move?

Take single-tap true path $h=0.8$, four-point zero-mean reference $\vec x=[1,1,-1,-1]^\top$, and four-point orthogonal near-end $\vec s=[0.5,-0.5,0.5,-0.5]^\top$, forming $d[n]=hx[n]+s[n]$. Find the four-point batch least-squares solution, then start online NLMS Eq. (6-3) right at the true path $w_{-1}=0.8$ with $\mu=0.5,\varepsilon=0$ ($x^2[n]\equiv 1$) and trace why the online weight moves (runnable via the [single-step update runner](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)).

**Reference Solution**:

1. **Population normal equations**: For a fixed path with invertible $\mathbf R_{xx}=\mathbb{E}[\vec x\vec x^\top]$, substituting $d=\vec x^\top\vec h+s$ into the MMSE normal equation gives

    $$\begin{aligned}
    \mathbf R_{xx}\vec w_\star&=\mathbb{E}[\vec x d]\\
    &=\mathbf R_{xx}\vec h+\mathbb{E}[\vec x s],\\
    \vec w_\star&=\vec h+\mathbf R_{xx}^{-1}\mathbb{E}[\vec x s].
    \end{aligned}\tag{6-37}$$

    For zero-mean uncorrelated signals, $\mathbb{E}[\vec x s]=\vec 0$ so the population optimum is unbiased ($\vec w_\star=\vec h$);

2. **Four-point finite batch solution**: $\vec x^\top\vec s=0.5-0.5-0.5+0.5=0$, $\vec x^\top\vec x=4$, and $\vec d=[1.3,0.3,-0.3,-1.3]^\top$, giving batch least-squares estimate $w_{\mathrm{batch}}=\vec x^\top\vec d/4=3.2/4=0.8=h$ (switching to collinear $\vec s=0.25\vec x$ biases the batch estimate to $1.05$);
3. **Sample-by-sample online recursion**: At each step compute $e[n]=d[n]-w_{n-1}x[n]$ and $w_n=w_{n-1}+0.5x[n]e[n]$:

| Sample $n$ | A Priori Error $e[n]$ | Weight Change | Updated $w_n$ |
|---|---:|---:|---:|
| 0 | 0.50000 | 0.25000 | 1.05000 |
| 1 | −0.75000 | −0.37500 | 0.67500 |
| 2 | 0.37500 | −0.18750 | 0.48750 |
| 3 | −0.81250 | 0.40625 | 0.89375 |

Whole-window orthogonality $\sum_n x[n]s[n]=0$ does not make instantaneous products $x[n]s[n]$ vanish. Sample $n=0$ knocks the weight off $0.8$ via $x[0]s[0]=+0.5$, coupling into subsequent steps to finish at $0.89375\neq 0.8$—showing why online weights jitter strongly during double-talk unless step size is tightened, even when near-end and far-end are statistically independent.

<a id="e06-12"></a>

#### E06-12: Why Does a Shared Residual Also Need Shared Normalization?

In a two-channel single-tap model with identical references $x_1=x_2=1$, observation $d=1$, zero initial weights, and mono-stable step size $\mu=1.5$ ($\varepsilon=0$ on nonzero denominators), compute the shared residual $e=1-w_1-w_2$ per Eq. (6-32) and update both branches simultaneously, comparing "dividing by joint energy $x_1^2+x_2^2=2$" against "dividing each branch by its local energy $x_r^2=1$."

**Reference Solution**: With the joint denominator, each branch receives increment $\mu e/2$, so total prediction shifts by $\mu e$; with local denominators, each branch takes a full $\mu e$, doubling the total prediction shift to $2\mu e$. Re-evaluating the a posteriori residual on the same observation gives

$$\begin{aligned}
e^+_{\mathrm{joint}}&=(1-\mu)e=-\tfrac{1}{2}e,\\
e^+_{\mathrm{local}}&=(1-2\mu)e=-2e.
\end{aligned}$$

Over three consecutive identical observations, joint normalization converges geometrically with ratio $-1/2$ as $[1,-0.5,0.25]$ (first step $w_1=w_2=0.75$), whereas local normalization explodes with ratio $-2$ as $[1,-2,4]$ (first step $w_1=w_2=1.5$). Multi-reference systems must pool total excitation energy across all jointly updated branches.

<a id="e06-13"></a>

#### E06-13: Why Does Perfect Training Cancellation Fail When the Program Changes?

Let true stereo single-tap paths be $\vec h=[1,2]^\top$ while mono-program training stops at candidate weights $\hat{\vec h}=[1.5,1.5]^\top$. During training, left and right channels are identical: $x_1=x_2=[1,-1]$; weights are then frozen and evaluated on an anti-phase holdout sample $[x_1,x_2]=[1,-1]$.

**Reference Solution**: During training, both weight vectors share tap sum $1+2=1.5+1.5=3$, yielding identical true and predicted echoes $[3,-3]$ and zero training residual (the two-channel reference matrix has rank $1$, placing the differential mode $[1,-1]^\top$ in its nullspace). On the anti-phase holdout $[1,-1]$, true physical echo becomes $1\times 1+2\times(-1)=-1$ while the spurious weights predict $1.5\times 1+1.5\times(-1)=0$, instantly leaking residual $-1$—illustrating §6.7.2's stereo decorrelation and cross-program holdout mandate.

<a id="e06-14"></a>

#### E06-14: How Much Causal Delay Remains After Reference Alignment?

Suppose true echo is a pure delay of $D=3$ samples, and buffer offset $\delta$ produces aligned reference $x_a[n]=x[n-\delta]$ (here $\delta$ denotes integer sample delay compensation, not a frequency power floor). A causal FIR filter of length $L=3$ spans nonnegative relative lags $\{0,1,2\}$. Test whether this three-tap filter can represent the true echo exactly for $\delta=1, 3, 4$.

**Reference Solution**: Writing $x[n-D]=x_a[n-r]=x[n-\delta-r]$ gives remaining relative lag $r=D-\delta$, which must satisfy $0\le r\le L-1=2$:

| Offset $\delta$ | Remaining Lag $r$ | Three-Tap Representation |
|---:|---:|---|
| 1 | 2 | Representable, taps $[0,0,1]$ |
| 3 | 0 | Representable, taps $[1,0,0]$ |
| 4 | −1 | Not representable by this causal FIR |

Over-delaying the reference to $\delta=4$ yields $r=-1$, meaning current microphone echo corresponds to a "future" reference sample $x_a[n+1]$ not yet delivered—extending causal length $L$ reaches only further into the past, so only decreasing reference buffer delay restores causality.

<a id="e06-15"></a>

#### E06-15: Why Does Slow Clock Drift Destroy Waveform Subtraction?

At nominal rate $f_s=16\ \mathrm{kHz}$, suppose playback and capture crystals differ by $\rho=250\times 10^{-6}$ ($250\ \mathrm{ppm}$), causing residual lag between echo replica and true echo to drift linearly as $\Delta n(t)=\rho f_s t$. For a steady $1\ \mathrm{kHz}$ tone with exact replica amplitude, compute phase drift magnitude and residual echo power ratio at $t=1\ \mathrm{s}$ and $t=2\ \mathrm{s}$.

**Reference Solution**: Accumulated slippage reaches $\Delta n(1)=250\times 10^{-6}\times 16000=4$ samples at $t=1\ \mathrm{s}$ and $\Delta n(2)=8$ samples at $t=2\ \mathrm{s}$. Converting to $1\ \mathrm{kHz}$ phase error and normalized residual power ratio:

$$\begin{aligned}
|\phi(t)|&=2\pi\frac{1000}{16000}\Delta n(t),\\
R(t)&=\left|1-e^{-\mathrm{j}\phi(t)}\right|^2
=2-2\cos\phi(t).
\end{aligned}$$

At $t=1\ \mathrm{s}$ and $2\ \mathrm{s}$, phase errors reach $\pi/2$ ($90^\circ$) and $\pi$ ($180^\circ$ anti-phase), driving residual power ratio up to $R(1)=2$ ($+3.01\ \mathrm{dB}$ louder than uncancelled echo) and $R(2)=4$ ($+6.02\ \mathrm{dB}$). Even tiny crystal tolerances destroy high-frequency phase alignment within seconds, proving why cross-clock hardware requires asynchronous resampling tracking (SRC).

<a id="e06-16"></a>

#### E06-16: Why Does a Short Residual Persist After the Reference Recovers?

Let the continuous physical loudspeaker playback be $x=[1,2,3,4,5,6]$ (zero for negative time), with true two-tap path and converged frozen weights both equal to $h=[1,0.5]$. Suppose a brief pipeline packet drop zeroes the reference entering AEC at zero-based indices $n=2,3$, giving $x_a=[1,2,0,0,5,6]$ (no near-end or noise). Compute true echo $\vec y$, prediction $\hat{\vec y}$, and residual $\vec e$ sample by sample.

**Reference Solution**: Each sample satisfies "current sample $+ 0.5\times$ previous sample":

$$\begin{aligned}
\vec y&=[1,\ 2.5,\ 4,\ 5.5,\ 7,\ 8.5]^\top,\\
\hat{\vec y}&=[1,\ 2.5,\ 1,\ 0,\ 5,\ 8.5]^\top,\\
\vec e&=\vec y-\hat{\vec y}=[0,\ 0,\ 3,\ 5.5,\ 2,\ 0]^\top.
\end{aligned}$$

Although the reference has already recovered at $n=4$ ($x_a[4]=x[4]=5$), residual $2$ still erupts because the FIR history buffer's lag-$1$ slot still holds the dropout's fake zero (missing $0.5\times x[3]=2$); residual zeroes only at $n=5$ once every nonzero tap slot flushes with valid samples. Generally, dropout residual obeys $h*(x-x_a)$, lasting for "dropout duration $+$ nonzero path tail length."

This repository provides [four $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ synthetic audio clips](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#apa-reference-dropout) demonstrating this dropout flush tail (fixed $256$-tap sparse path taking $[0.7,-0.3,0.15]$ at lags $0,80,240$; algorithm reference zeroed on $[12000,16000)$, requiring $240$ samples until index $16240$ to flush completely):

- [Near-end target: scoring reference](../codes/chapters/ch06/audio/aec_dropout_target.wav)
- [Microphone mixture: near-end plus true echo](../codes/chapters/ch06/audio/aec_dropout_microphone.wav)
- [Complete-reference residual: cancelled with frozen true path](../codes/chapters/ch06/audio/aec_dropout_complete_reference_residual.wav)
- [Dropped-reference residual: same path with algorithm reference zeroed](../codes/chapters/ch06/audio/aec_dropout_missing_reference_residual.wav)

Sample-by-sample relative squared error of 16-bit PCM against the near-end target reads $0$ across dropout `[12000, 16000)`, flush tail `[16000, 16240)`, and recovered region `[16240, 30000)` for the complete-reference track, versus $\approx 0.7740$, $0.06483$, and $0$ for the dropout track—verifying the $240$-sample flush tail both numerically and aurally.

<a id="e06-17"></a>

#### E06-17: What Fake Improvement Does Scoring with A Posteriori Residuals Produce?

Take scalar Kalman prior $w^-=0, P^-=1$, observation variance $\Psi=1$, current reference $x=1$, and microphone sample $d=2$. Compare the true causal a priori residual $e^-$ against the a posteriori residual $e^+$ recomputed on the same sample after updating the weight.

**Reference Solution**: Kalman gain is $K=1/(1+1)=1/2$; causal a priori residual is $e^-=2-0=2$, updating weight to $w^+=0+(1/2)\times 2=1$. Illegitimately re-evaluating the same sample with $w^+$ yields $e^+=2-1\times 1=1$, fabricating an artificial gain of

$$10\log_{10}\frac{(e^-)^2}{(e^+)^2}
=10\log_{10}4\approx 6.02\ \mathrm{dB}.$$

This full $6.02\ \mathrm{dB}$ "improvement" comes purely from data leakage (scoring a sample using a weight just fitted to that sample); real-time causal systems cannot know $w^+$ before receiving $d[n]$, so evaluations must strictly log pre-update a priori residuals $e^-$.

<a id="e06-18"></a>

#### E06-18: Does the Mean of Blockwise dB ERLE Equal Whole-Window ERLE?

Consider two consecutive active STFE blocks with true echo energies $[1,100]$ and post-AEC residual echo energies $[0.01,100]$ (no noise or near-end speech). Compare "averaging blockwise dB values arithmetically" against "summing total energy across the window first per Eq. (6-35)."

**Reference Solution**: Blockwise scores give $10\log_{10}(1/0.01)=20\ \mathrm{dB}$ on quiet Block 1 and $10\log_{10}(100/100)=0\ \mathrm{dB}$ on loud mismatched Block 2, averaging arithmetically to **$10\ \mathrm{dB}$**. Summing window energies first per Eq. (6-35) gives

$$\begin{aligned}
\mathrm{ERLE}_{\mathrm{all}}
&=10\log_{10}\frac{1+100}{0.01+100}
=10\log_{10}\frac{101}{100.01}
\approx 0.04278\ \mathrm{dB},
\end{aligned}$$

essentially **$0\ \mathrm{dB}$**. Averaging dB values computes a geometric mean of energy ratios that grants tiny trailing blocks the same vote as loud vowels, whereas summed energy faithfully reflects that $99\%$ of echo energy escaped uncancelled. Always confirm aggregation conventions before comparing benchmarks.

<a id="e06-19"></a>

#### E06-19: If Reference and Near-End Are Uncorrelated, Why Can NLMS's Expected Direction Still Bias?

Let true single-tap path be $h=0.8$ with $d=hx+s$. Suppose each sample draws independently and equiprobably ($1/4$ each) from the four nonzero states below, with $\varepsilon=0$ and fixed $0<\mu<2$. Compare the population ordinary least-squares optimum against the **conditional expectation of one NLMS update given current weight $w$**.

| State | $x$ | $s$ | $xs$ | $s/x$ |
|---|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | −1 | −1 | 1 | 1 |
| 3 | 2 | −0.5 | −1 | −0.25 |
| 4 | −2 | 0.5 | −1 | −0.25 |

**Reference Solution**: Across the four equiprobable states, $\mathbb{E}[x]=\mathbb{E}[s]=0$, $\mathbb{E}[xs]=(1+1-1-1)/4=0$, and $\mathbb{E}[x^2]=(1+1+4+4)/4=5/2$, so Eq. (6-37) gives unbiased OLS optimum $w_{\mathrm{LS}}=h=0.8$. In single-tap floorless NLMS, however, dividing by $x^2$ reweights each gradient by $s/x$:

$$\begin{aligned}
w^+&=w+\mu\frac{(h x+s-w x)x}{x^2}
    =(1-\mu)w+\mu\left(h+\frac{s}{x}\right),\\
\mathbb{E}\!\left[\frac{s}{x}\right]
   &=\frac{1+1-0.25-0.25}{4}
    =\frac{3}{8}=0.375\neq 0.
\end{aligned}$$

Hence $\mathbb{E}[w^+\mid w]=(1-\mu)w+\mu(0.8+0.375)$: starting right at true $w=0.8$ (with $\mu=0.5$), the next step drifts in expectation to $0.9875$, converging in mean to the biased fixed point $47/40=1.175$. Even though $x$ and $s$ are **linearly uncorrelated** ($\mathbb{E}[xs]=0$), they are **not statistically independent** (same sign at $|x|=1$, opposite sign at $|x|=2$, so $\mathbb{E}[s\mid x]\neq 0$); dividing by $x^2$ upweights small-amplitude same-sign samples and breaks orthogonality.

In real calls, strictly independent talkers will not form such contrived pairs, yet whenever near-end loudness correlates with playback level—such as speaking louder over loud playback or interjecting during quiet pauses—NLMS's $1/\|\vec x\|^2$ normalization amplifies disturbances during quiet reference windows, underscoring why reference-activity gating and double-talk freezing remain essential.

<a id="e06-20"></a>

#### E06-20: Inside the Injected Increment Error, How Much Is Gain Scaling vs. Other Distortion?

In the dual-run near-end probe of §6.9.1, let known near-end reference be $\vec s=[1,-1,1,-1]^\top$, orthogonal distortion component $\vec r=0.3[1,1,-1,-1]^\top$, and observed output increment $\vec\Delta=0.8\vec s+\vec r=[1.1,-0.5,0.5,-1.1]^\top$. Evaluate the orthogonal decomposition of projection gain $g_\Delta$ and relative squared error $E_\Delta$ per Eq. (6-36).

**Reference Solution**: Since $\vec s^\top\vec r=0$ and $\|\vec s\|^2=4$, projection gain is $g_\Delta=\vec s^\top\vec\Delta/\|\vec s\|^2=0.8$. Rewriting $\vec\Delta-\vec s=(g_\Delta-1)\vec s+\vec r$ separates the two orthogonal squared errors directly:

$$\begin{aligned}
E_\Delta
&=(g_\Delta-1)^2+\frac{\|\vec r\|^2}{\|\vec s\|^2}
=(-0.2)^2+0.3^2=0.04+0.09=0.13.
\end{aligned}$$

This yields the lower bound $E_\Delta\ge(g_\Delta-1)^2$: $g_\Delta=0.8$ captures only the $20\%$ uniform attenuation (error share $0.04$), while the excess $0.09$ exposes orthogonal waveform distortion from nonlinear artifacts or adaptive state divergence.

<a id="e06-21"></a>

#### E06-21: How Does Two-Column Affine Projection Compute Step by Step?

Let true two-tap path be $\vec h^\star=[1/2,1/4]^\top=(0.50,0.25)$ with noiseless reference samples $x[-1]=0, x[0]=1, x[1]=2$, defining two constraint lines: $w_0=1/2$ at $n=0$ ($d[0]=1/2$, freezing weights while pushing the observation into the buffer) and $2w_0+w_1=5/4$ at $n=1$ ($d[1]=5/4$).

To align directly with the non-collinear geometry of Figure 52 (§6.6.3), start from $\vec w^{(0)}=[0.00,0.45]^\top=[0,9/20]^\top$ with step size $\mu=1$, and compute at $n=1$ the updated weight and Euclidean distance to $\vec h^\star$ for $1$-step unregularized NLMS ($K=1,\delta=0$), $1$-step regularized APA ($K=2,\delta=1$), and $1$-step unregularized APA ($K=2,\delta=0$), while also cross-checking the zero-initialization ($\vec w^{(0)}=\vec 0$) benchmark in the [affine-projection demo](../codes/chapters/ch06/aec_affine_projection_demo.py).

**Reference Solution**:

1. **Assemble data matrix and same-weight error vector**: Regression columns at $n=1$ and $n=0$ are $[2,1]^\top$ and $[1,0]^\top$. Evaluating both constraints at the shared prior weight $\vec w^{(0)}=[0,9/20]^\top$ gives

    $$\mathbf U=\begin{bmatrix}2&1\\1&0\end{bmatrix},\qquad
    \vec e^-=\vec d-\mathbf U^\top\vec w^{(0)}
    =\begin{bmatrix}5/4-9/20\\1/2-0\end{bmatrix}
    =\begin{bmatrix}4/5\\1/2\end{bmatrix}.$$

2. **Compute the $2\times 2$ Gram matrix and loaded inverse**:

    $$\begin{aligned}
    \mathbf G&=\mathbf U^\top\mathbf U
              =\begin{bmatrix}5&2\\2&1\end{bmatrix},\qquad
    \mathbf G^{-1}=\begin{bmatrix}1&-2\\-2&5\end{bmatrix},\\
    \mathbf G+\mathbf I
             &=\begin{bmatrix}6&2\\2&2\end{bmatrix},\qquad
    (\mathbf G+\mathbf I)^{-1}
             =\frac{1}{8}\begin{bmatrix}2&-2\\-2&6\end{bmatrix}.
    \end{aligned}$$

3. **Compare the three trajectories (matching Figure 52)**:

    - **$1$-step unregularized NLMS ($K=1,\delta=0$)**: Orthogonally projects onto the current line alone along $[2,1]^\top$, with $\Delta\vec w=\frac{4/5}{5}[2,1]^\top=[0.32,0.16]^\top$, landing at $(0.32,0.61)$ at Euclidean residual distance $\sqrt{(-0.18)^2+0.36^2}=\frac{9\sqrt{5}}{50}\approx 0.4025$ from $\vec h^\star=(0.50,0.25)$;
    - **$1$-step regularized APA ($K=2,\delta=1$)**: Substituting into Eq. (6-20) gives $\vec\alpha=(\mathbf G+\mathbf I)^{-1}\vec e^-=[3/40,7/40]^\top=[0.075,0.175]^\top$ and $\Delta\vec w=\mathbf U\vec\alpha=[13/40,3/40]^\top=[0.325,0.075]^\top$, landing at $(0.325,0.525)$ (rounded to $(0.33,0.53)$ in Fig. 52's legend) with residual distance $\sqrt{(-0.175)^2+0.275^2}=\frac{\sqrt{170}}{40}\approx 0.3260$;
    - **$1$-step unregularized APA ($K=2,\delta=0$)**: Computing $\vec\alpha=\mathbf G^{-1}\vec e^-=[-1/5,9/10]^\top$ gives $\Delta\vec w=[0.50,-0.20]^\top$, hitting the exact intersection $\vec w_1=(0.50,0.25)=\vec h^\star$ in one step (zero residual).

4. **Zero-initialization control check**: Starting instead from $\vec w^{(0)}=\vec 0$ (default in the companion script) gives $\vec e^-=[5/4,1/2]^\top$; applying the same inverses lands regularized APA ($\delta=1$) at $[7/16,3/16]^\top$ (a posteriori window error $[3/16,1/16]^\top$), unregularized APA ($\delta=0$) directly at $[1/2,1/4]^\top$, and regularized single-column NLMS ($K=1,\delta=1$) at $[5/12,5/24]^\top$.

<a id="e06-22"></a>

#### E06-22: Why Can't Previously Emitted Residuals Be Spliced Into the New Window?

Keep the reference, true path, zero initialization, and $\mu=1,\delta=1$ from E06-21's control check, but **do not freeze** at $n=0$. Compare at $n=1$ the correct Eq. (6-18) procedure (recomputing the entire window error with current old weights $\vec w_0$) against the common bug of splicing the previously emitted residual from $n=0$ directly into the window.

**Reference Solution**: At $n=0$, the single column $[1,0]^\top$ and a priori residual $1/2$ update weights to $\vec w_0=(1/2)/(1+1)[1,0]^\top=[1/4,0]^\top$. At $n=1$, both window observations must be evaluated under the same $\vec w_0=[1/4,0]^\top$: current error is $5/4-2(1/4)=3/4$, while the older observation's discrepancy under $\vec w_0$ has already shrunk to $1/2-1(1/4)=1/4$.

Multiplying the true same-weight vector $\vec e^-=[3/4,1/4]^\top$ by $(\mathbf G+\mathbf I)^{-1}$ gives $\vec\alpha=[1/8,0]^\top$, $\Delta\vec w=[1/4,1/8]^\top$, and updated weights $\vec w_1=[1/2,1/8]^\top$ (a posteriori error $[1/8,0]^\top$). Wrongly splicing the stale $n=0$ residual $1/2$ to form $[3/4,1/2]^\top$ yields $\vec\alpha=[1/16,3/16]^\top$ and biased weights $[9/16,1/16]^\top$—double-counting an error half-eliminated one step earlier.

<a id="e06-23"></a>

#### E06-23: Can Regularization Make a Rank-Deficient Window Identifiable?

Take two taps, zero initial weights, $\mu=1$, and $x[-1]=1$. Receive $(x[0]=1,d[0]=1)$ and freeze; receive identical $(x[1]=1,d[1]=1)$ and update, producing rank-$1$ all-ones matrix $\mathbf U=\mathbf 1\mathbf 1^\top$ and $\vec e^-=[1,1]^\top$. Compare $\delta=0$ vs. $\delta=1$; then scale both reference and microphone amplitudes by $10\times$ to test how a fixed constant $\delta$ alters the update.

**Reference Solution**:

1. **Singularity guard vs. ridge selection**: Both columns of $\mathbf U$ coincide (rank $1$), making $\mathbf G=2\mathbf 1\mathbf 1^\top$ singular. At $\delta=0$, no inverse exists and the interface rejects the update; at $\delta=1$, $\mathbf G+\mathbf I$ (diagonal $3$, off-diagonal $2$) is positive definite with inverse entries $3/5$ and $-2/5$, giving $\vec\alpha=[1/5,1/5]^\top$ and $\vec w=[2/5,2/5]^\top$ (a posteriori errors $1/5$). Physical identifiability is *not* restored: for any $t$, $[t,1-t]^\top$ generates identical observations (differential mode $[1,-1]^\top$ stays in $\ker(\mathbf U^\top)$, and regularization merely selects the minimum-norm damped direction);
2. **Amplitude-scaling dimensional check**: Multiplying $x$ and $d$ by $10$ multiplies $\mathbf U$ by $10$, $\mathbf G$ by $100$, and $\vec e^-$ by $10$. Only scaling energy-dimensioned $\delta$ by $100\times$ (from $1$ to $100$) cancels scale factors identically to preserve $\vec w=[2/5,2/5]^\top$; leaving $\delta=1$ fixed slashes effective damping $100\times$ and shifts weights to $[200/401,200/401]^\top\approx[0.49875,0.49875]^\top$, confirming §6.1.2's dimensional scaling rule.

<a id="e06-24"></a>

#### E06-24: How Do Path Priors Select Solutions, and Why Is Independent Holdout Still Needed?

Let true two-tap path be $\vec h=[1,2]^\top$. Training reference stays constant at $1$ (both true echoes equal $3$; same rank-$1$ all-ones $\mathbf U$ as E06-23; $\mu=1,\delta=1$, freeze at $n=0$, update at $n=1$). Compare starting from "correct factory prior $[1,2]^\top$," "wrong prior $[2,1]^\top$," and "zero prior $[0,0]^\top$," then freeze and test on one differential holdout sample $[1,-1]^\top$.

**Reference Solution**: During training, both $[1,2]^\top$ and $[2,1]^\top$ share tap sum $3$, giving identically zero training error and zero APA increment—making them indistinguishable from training residuals alone—while zero initialization updates once to $[6/5,6/5]^\top$. Testing on differential holdout $[1,-1]^\top$ (true echo $1-2=-1$) exposes the gap directly:

| Training Initial / Prior | Post-Training Weights | Holdout Prediction | Holdout A Priori Error |
|---|---|---:|---:|
| Correct prior | $[1,2]^\top$ | −1 | 0 |
| Wrong prior | $[2,1]^\top$ | 1 | −2 |
| Zero prior, one update | $[6/5,6/5]^\top$ | 0 | −1 |

Factory priors or neural initializations can fill narrowband nullspaces, yet mismatched priors produce deceptive zero training error until wideband multi-direction holdout tests expose nullspace errors.

<a id="e06-25"></a>

#### E06-25: Why Can Higher Projection Order Pay a Noise Penalty Under Colored References?

Generate a $16\ \mathrm{kHz}$, $32000$-sample strongly colored AR(1) reference $x[n]=0.98x[n-1]+\eta[n]$ ($\eta[n]$ std $0.015$) using a fixed deterministic random seed (see the companion script); convolve with a $16$-tap sparse true path taking $[0.6,-0.2,0.1,0.05]$ at lags $0,3,7,13$ (keeping the $13$-sample tail for $32013$ total samples), and add independent Gaussian noise $v[n]$ of std $0.003$.

Run `NLMSState` ($K=1$) and `APAState` ($K=2,4$) from all zeros with $\mu=0.2, \varepsilon=\delta=0.001$, training over `[0, 24000)` before freezing and scoring relative coefficient error and holdout power decomposition over the $N_{\mathcal I}=8000$-sample window $\mathcal I=[24000,32000)$:

$$\begin{aligned}
\rho_h&=\frac{\|\vec w_{\mathrm{tr}}-\vec h\|}
             {\|\vec h\|},\\
\epsilon_{y,n}&=y[n]-\hat y^-[n],\qquad
e^-[n]=\epsilon_{y,n}+v[n],\\
P_{\mathrm{clean}}
&=\frac{1}{N_{\mathcal I}}
  \sum_{n\in\mathcal I}\epsilon_{y,n}^2,\qquad
P_v=\frac{1}{N_{\mathcal I}}
     \sum_{n\in\mathcal I}v^2[n],\\
C_{\epsilon v}
&=\frac{1}{N_{\mathcal I}}
  \sum_{n\in\mathcal I}\epsilon_{y,n}v[n],\\
P_{\mathrm{total}}
&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}(e^-[n])^2
 =P_{\mathrm{clean}}+P_v+2C_{\epsilon v}.
\end{aligned}\tag{6-38}$$

Compare noiseless versus noisy holdout error trends across $K=1,2,4$.

**Reference Solution**: In the noiseless ($v[n]\equiv 0$) in-memory control, post-training relative path error still sits at $\rho_h\approx 8.14\times 10^{-7}$ for $K=1$ NLMS, whereas $K=2,4$ APA exploit local decorrelation to reach double-precision machine epsilon. Under std-$0.003$ observation noise ($P_v\approx 8.85524\times 10^{-6}$), keeping the same $(\mu=0.2,\delta=0.001)$ reverses the ranking:

| Method | Post-Training $\rho_h$ | Float Clean-Echo Prediction MSE | Float Total Residual MSE | PCM16 Total Residual MSE |
|---|---:|---:|---:|---:|
| NLMS, $K=1$ | 0.059331 | $1.84160\times 10^{-6}$ | $1.07079\times 10^{-5}$ | $1.07073\times 10^{-5}$ |
| APA, $K=2$ | 0.130719 | $2.94649\times 10^{-6}$ | $1.16993\times 10^{-5}$ | $1.16991\times 10^{-5}$ |
| APA, $K=4$ | 0.210347 | $6.13290\times 10^{-6}$ | $1.48440\times 10^{-5}$ | $1.48440\times 10^{-5}$ |

See Figure 53 in §6.6.3 for the noiseless/noisy learning trajectories and frozen holdout bars across $K=1,2,4$ (PCM16 microphone-to-residual power ratios are roughly $22.05$, $21.66$, and $20.63\ \mathrm{dB}$). Deploying higher-order APA therefore requires reducing steady-state step size or increasing diagonal loading rather than reusing aggressive $K=1$ tuning. Full PCM16 integer ledgers and read-only verification appear in the [APA audio generator](../codes/chapters/ch06/examples/generate_apa_audio.py) and its [standalone manifest](../codes/chapters/ch06/apa_audio/MANIFEST.json), with six listening files:

- [Same-source colored reference](../codes/chapters/ch06/apa_audio/apa_reference.wav)
- [Known clean echo](../codes/chapters/ch06/apa_audio/apa_true_echo.wav)
- [Noisy microphone observation](../codes/chapters/ch06/apa_audio/apa_microphone.wav)
- [NLMS a priori residual](../codes/chapters/ch06/apa_audio/apa_nlms_residual.wav)
- [APA2 a priori residual](../codes/chapters/ch06/apa_audio/apa_apa2_residual.wav)
- [APA4 a priori residual](../codes/chapters/ch06/apa_audio/apa_apa4_residual.wav)

<a id="e06-26"></a>

#### E06-26: Given Current Playback Gain, Why Does Post-Multiplying Echo Prediction Still Fail?

Let early reference upstream of volume control be $x=[1,1,1,1]$ (padded with $x[4]=0$ to keep the full convolution tail; zero for negative time) and fixed frozen two-tap path be $h=[1,1/2]$. Suppose digital gain steps from $1$ to $2$ at $n=2$, giving tail-inclusive gain $g=[1,1,2,2,2]$. Compute sample by sample the true echo, early-reference fixed prediction, post-multiplied prediction $g[n]\hat y_x[n]$, and late-reference prediction from $r[n]=g[n]x[n]$.

**Reference Solution**: Tail-inclusive early and late references are $[1,1,1,1,0]$ and $[1,1,2,2,0]$. Evaluating $y[n]=r[n]+\frac{1}{2}r[n-1]$, $\hat y_x[n]=x[n]+\frac{1}{2}x[n-1]$, and $g[n]\hat y_x[n]$:

| Sample $n$ | True Echo | Early-Ref Prediction | Wrong Post-Mult Prediction | Late-Ref Prediction |
|---|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 1 |
| 1 | $3/2$ | $3/2$ | $3/2$ | $3/2$ |
| 2 | $5/2$ | $3/2$ | 3 | $5/2$ |
| 3 | 3 | $3/2$ | 3 | 3 |
| 4, full tail | 1 | $1/2$ | 1 | 1 |

Signed residuals relative to true echo are $[0,0,1,3/2,1/2]$ (early), $[0,0,-1/2,0,0]$ (wrong post-mult), and $[0,0,0,0,0]$ (late). At $n=2$, delayed reflection $\frac{1}{2}r[1]=\frac{1}{2}$ left the speaker at $n=1$ under old gain $g[1]=1$, yet post-multiplication scales it by new gain $g[2]=2$ to $1$, creating exactly Eq. (6-34)'s transition error $\frac{1}{2}(g[1]-g[2])x[1]=-1/2$ (implemented in the [reference timing module](../codes/chapters/ch06/core/reference_timing.py)).

<a id="e06-27"></a>

#### E06-27: When the Current Reference Is Silent, Why Can the Microphone Still Hold Pure Echo?

Partition a $12$-sample sequence into three $4$-sample frames: Frame 0 plays $[1,-1,1,-1]$, then physical playback stops completely at zero across Frames 1–2 ($8$ samples). Suppose the acoustic path has a single delayed tap $h[4]=1/2$, with $s[n]\equiv 0$ and zero noise. Feed reference and microphone into §6.4.1's current-frame activity detector (mean-removed RMS threshold $0.1$, absolute NCC threshold $0.8$) and compare output labels against true physical content frame by frame.

**Reference Solution**: Because $y[n]=\frac{1}{2}x[n-4]$, Frame 0's playback reaches the microphone during Frame 1 $[4,8)$:

| Frame, Sample Range | Current Ref RMS | Mic RMS | Baseline Label | True Physical Content |
|---|---:|---:|---|---|
| 0, $[0,4)$ | 1 | 0 | Far-end only | Playback active; echo not yet arrived |
| 1, $[4,8)$ | 0 | $1/2$ | Near-end only | Pure delayed echo tail from past playback |
| 2, $[8,12)$ | 0 | 0 | Silence | No echo, near-end, or noise |

Every frame has at least one zero-energy stream (Eq. (6-11) denominator vanishes), routing through the amplitude branch: Frame 1 emits the operational label "Near-end only" even with zero local speech. Passing the same sequence through a fully frozen NLMS filter loaded with true $h$ and advancing reference history zeroes all $12$ a priori residuals identically (see the [reference timing module](../codes/chapters/ch06/core/reference_timing.py)), warning engineers never to flush FIR reference history or bypass linear subtraction the moment current reference drops silent.

<a id="e06-28"></a>

#### E06-28: Verifying Gain Transitions and Pure Echo Tails on Actual 16-Bit PCM

Combine E06-26's gain step and E06-27's pure echo tail into a $16\ \mathrm{kHz}$ test asset (Figure 69 in §6.8.1): a $32000$-sample ($2.0\ \mathrm{s}$) two-tone source $0.08\cos(2\pi\cdot 500n/16000)+0.06\sin(2\pi\cdot 730n/16000)$ ($320$-sample sine-squared fade-in/out, trailing $1600$ zeros retaining a $100\ \mathrm{ms}$ tail for $33600$ total samples). Digital gain doubles from $1$ to $2$ at sample $16000$ ($1.0\ \mathrm{s}$, staying $2$ in the tail); sparse path takes $h[0]=0.7, h[1600]=0.35$, evaluated via fully frozen $1601$-tap `NLMSState` loaded with ground truth:

$$\begin{gathered}
y[n]=0.7r[n]+0.35r[n-1600],\\
\hat y_{\mathrm{early}}[n]=0.7x[n]+0.35x[n-1600],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_{\mathrm{early}}[n].
\end{gathered}\tag{6-39}$$

Verify analytical mean squares and PCM16 measurements across transition window $[16000,17600)$, doubled steady window $[19200,28800)$, and post-stoppage tail window $[32000,33600)$.

**Reference Solution**: Frequencies $500\ \mathrm{Hz}$ and $730\ \mathrm{Hz}$ complete exact integer cycles ($50$ and $73$) over $1600$ samples ($0.1\ \mathrm{s}$) outside the fades, so $x[n-1600]=x[n]$ throughout both steady windows and Parseval's theorem yields

$$\begin{aligned}
P_x&=\frac{0.08^2+0.06^2}{2}=0.005,\\
P_{c x}&=c^2 P_x.
\end{aligned}\tag{6-40}$$

In the transition window, equivalent coefficients $c$ are $0.7\times 2+0.35\times 1=1.75$ (true echo), $0.7$ (early residual), and $1.75-2\times 1.05=-0.35$ (wrong post-mult residual); in the doubled steady window they are $2.1$, $1.05$, and $0$. Substituting into Eq. (6-40) gives:

| Signal Component | Transition-Window Analytical Mean Square | Steady-Window Analytical Mean Square |
|---|---:|---:|
| True echo | 0.0153125 | 0.02205 |
| Early-reference fixed residual | 0.00245 | 0.0055125 |
| Wrong post-multiplied residual | 0.0006125 | 0 |
| Late-reference fixed residual | 0 | 0 |

In the post-stoppage tail $[32000,33600)$ reading the trailing $320$-sample fade-out, floating-point mean squares of true echo and early residual are roughly $0.002163$ and $0.000541$ (both post-multiplied and late residuals equal $0$). After 16-bit PCM export at shared gain $1$, transition-window wrong-post-mult PCM mean square reads $\approx 0.00061252$, matching analytical $0.0006125$ within 16-bit quantization precision.

Decoding the $1600$-sample tail into §6.4.1's activity baseline ($160$-sample frames, RMS threshold $0.001$, absolute NCC threshold $0.85$) mislabels all ten $10\ \mathrm{ms}$ frames as "Near-end only", matching Fig. 69(d) centers $5$–$95\ \mathrm{ms}$ and frame ends $32160$–$33600$. This confirms that operational tail labels should not be equated with near-end speech ground truth.

Full integer PCM energy ledgers and read-only checks live in the [reference audio generator](../codes/chapters/ch06/examples/generate_reference_audio.py) and its [standalone manifest](../codes/chapters/ch06/reference_audio/MANIFEST.json), with six audio files:

- [Pre-gain early reference](../codes/chapters/ch06/reference_audio/reference_early.wav)
- [Post-gain late reference](../codes/chapters/ch06/reference_audio/reference_late.wav)
- [True echo with complete tail](../codes/chapters/ch06/reference_audio/reference_echo.wav)
- [Early-reference fixed-prediction residual](../codes/chapters/ch06/reference_audio/reference_early_residual.wav)
- [Wrong post-multiplied gain residual](../codes/chapters/ch06/reference_audio/reference_wrong_gain_residual.wav)
- [Late-reference fixed-prediction residual](../codes/chapters/ch06/reference_audio/reference_late_residual.wav)

<a id="e06-29"></a>

#### E06-29: Hammerstein Condition Numbers and Coordinate Decoupling for Odd Power vs. Orthogonal Legendre Bases

Let normalized reference amplitude follow $x\sim\mathcal U(-1,1)$ (even moments $\mathbb{E}[x^{2k}]=1/(2k+1)$, odd moments $0$). Compare three odd monomials $\vec\psi_{\mathrm{pow}}(x)=[x,x^3,x^5]^\top$ against three odd Legendre polynomials $\vec\psi_{\mathrm{leg}}(x)=[P_1(x),P_3(x),P_5(x)]^\top$:

$$\begin{aligned}
P_1(x)&=x,\qquad
P_3(x)=\frac{1}{2}(5x^3-3x),\\
P_5(x)&=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}\tag{6-41}$$

Given true memoryless odd distortion $y(x)=x-0.5x^3+0.63x^5$ (power-basis weights $\vec c_{\mathrm{pow}}=[1,-0.5,0.63]^\top$), compute both Gram-matrix condition numbers, the Legendre weights, and the optimal single-branch linear truncation gain (code in the [nonlinear and stereo module](../codes/chapters/ch06/core/nonlinear_and_stereo.py)).

**Reference Solution**:

1. **Condition numbers of raw and unit-variance odd power bases**: For $p,q\in\{1,3,5\}$, raw Gram entries are $1/(p+q+1)$:

    $$\mathbf R_{\mathrm{pow}}=\begin{bmatrix}
    1/3&1/5&1/7\\
    1/5&1/7&1/9\\
    1/7&1/9&1/11
    \end{bmatrix},\qquad
    \det\mathbf R_{\mathrm{pow}}=\frac{256}{22\,920\,975}.$$

    Its characteristic polynomial $\mu^3-\frac{131}{231}\mu^2+\frac{19\,816}{1\,091\,475}\mu-\frac{256}{22\,920\,975}=0$ gives eigenvalues $\approx 0.5330817, 0.0333904, 6.27468\times 10^{-4}$ and condition number $\kappa_2(\mathbf R_{\mathrm{pow}})\approx 849.58$.

    For comparison, the two-branch $\{x,x^3\}$ submatrix has trace $T=\frac{1}{3}+\frac{1}{7}=\frac{10}{21}$ and determinant $D=\frac{1}{21}-\frac{1}{25}=\frac{4}{525}$; solving the quadratic gives $\lambda_\pm=\frac{25\pm\sqrt{541}}{105}$ and condition number $\frac{25+\sqrt{541}}{25-\sqrt{541}}\approx 27.73$.

    Pre- and post-multiplying by $\mathbf D_s=\operatorname{diag}(\sqrt{3},\sqrt{7},\sqrt{11})$ yields unit-variance correlation matrix $\widetilde{\mathbf R}_{\mathrm{pow}}=\mathbf D_s\mathbf R_{\mathrm{pow}}\mathbf D_s$, with off-diagonal entries $\rho_{13}=\frac{\sqrt{21}}{5}\approx 0.9165$, $\rho_{15}=\frac{\sqrt{33}}{7}\approx 0.8207$, and $\rho_{35}=\frac{\sqrt{77}}{9}\approx 0.9750$.

    Its characteristic equation $\lambda^3-3\lambda^2+\frac{53\,176}{99\,225}\lambda-\frac{256}{99\,225}=0$ gives eigenvalues $\approx 2.8095820, 0.1854668, 0.0049512$ and $\kappa_2(\widetilde{\mathbf R}_{\mathrm{pow}})\approx 567.45$ (two branches give $(1+\rho_{13})/(1-\rho_{13})\approx 22.96$);

2. **Orthogonal Legendre basis and coordinate decoupling**: Under $\mathcal U(-1,1)$, the unscaled Legendre Gram matrix diagonalizes strictly to $\operatorname{diag}(1/3,1/7,1/11)$ ($\kappa_2=11/3\approx 3.6667$), and scaling by $[\sqrt{3},\sqrt{7},\sqrt{11}]$ brings $\kappa_2$ identically to $1$. Invert Eq. (6-41) order by order to express monomials in the Legendre basis:

    $$\begin{aligned}
    x&=P_1,\qquad
    2P_3=5x^3-3x\Longrightarrow x^3=\frac{3}{5}P_1+\frac{2}{5}P_3,\\
    8P_5&=63x^5-70\left(\frac{3}{5}P_1+\frac{2}{5}P_3\right)+15P_1
         =63x^5-27P_1-28P_3\\
    &\Longrightarrow x^5=\frac{27}{63}P_1+\frac{28}{63}P_3+\frac{8}{63}P_5
                        =\frac{3}{7}P_1+\frac{4}{9}P_3+\frac{8}{63}P_5.
    \end{aligned}$$

    Left-multiplying $\vec c_{\mathrm{pow}}$ by this upper-triangular change-of-basis matrix gives exact Legendre weights:

    $$\begin{aligned}
    \vec w_{\mathrm{leg}}
    &=\begin{bmatrix}
      1&3/5&3/7\\
      0&2/5&4/9\\
      0&0&8/63
      \end{bmatrix}
      \begin{bmatrix}1\\-0.5\\0.63\end{bmatrix}
     =\begin{bmatrix}97/100\\2/25\\2/25\end{bmatrix}
     =\begin{bmatrix}0.97\\0.08\\0.08\end{bmatrix}.
    \end{aligned}$$

    Because orders decouple orthogonally ($\mathbb{E}[P_p P_q]=\frac{1}{2q+1}\delta_{pq}$), truncating to a pure linear single branch yields MMSE-optimal linear gain $\mathbb{E}[x y(x)]/\mathbb{E}[x^2]=3(\frac{1}{3}-\frac{0.5}{5}+\frac{0.63}{7})=0.97$, matching $w_{\mathrm{leg},1}$ directly without revising the linear branch when higher orders are added or removed. The total second moment splits cleanly into orthogonal squares without cross-terms:

    $$\begin{aligned}
    \mathbb{E}[y^2(x)]
    &=\frac{w_{\mathrm{leg},1}^2}{3}
      +\frac{w_{\mathrm{leg},3}^2}{7}
      +\frac{w_{\mathrm{leg},5}^2}{11}\\
    &=\frac{9409}{30000}+\frac{4}{4375}+\frac{4}{6875}\\
    &=\frac{9409}{30000}+\frac{72}{48125}
     =\frac{727\,949}{2\,310\,000}\approx 0.315129,
    \end{aligned}$$

    comprising linearly explained variance $\approx 0.313633$ plus cubic-and-quintic residual variance $\approx 0.0014961$.

<a id="e06-30"></a>

#### E06-30: Stereo TV-APF Decorrelation, Physical ANC Causality Deadlines, and Dual-Filter Switching

Perform exact arithmetic checks on three engineering boundaries from §6.1, §6.4, and §6.7–§6.8 (code in the [nonlinear and stereo module](../codes/chapters/ch06/core/nonlinear_and_stereo.py)):

1. **TV-APF full-rank check**: Given single far-end source $s=[1,0,0,1,0]$ (zero for negative time), left channel $x_1[n]=s[n]$, right channel filtered by causal first-order all-pass $x_2[n]=-a_n x_2[n-1]+a_n s[n]+s[n-1]$, and two taps per channel (rows $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$). On snapshots $n\in\{0,1,3,4\}$, prove constant $a_n\equiv 0.5$ is rank-deficient, then verify full-rank recovery with the step change in $a=[0,0,0,0.5,0.5]$.

2. **Sub-millisecond causality deadline of physical ANC**: With sound speed $c=343\ \mathrm{m/s}$ and sampling rate $f_s=16\ \mathrm{kHz}$, Active Noise Control (ANC) requires the secondary anti-phase wave to reach the target zone before the primary acoustic wave arrives, imposing the acoustic-causality inequality

    $$\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}.\tag{6-42}$$

    For primary path $d_{\mathrm{p}}=0.12\ \mathrm{m}$ and secondary path $d_{\mathrm{s}}=0.02\ \mathrm{m}$, compute the maximum allowable electronic delay $\tau_{\mathrm{elec,max}}$ (in $\mathrm{ms}$ and samples), and compare it against an $N=128$ ($8\ \mathrm{ms}$) block PBFDAF and open-loop digital AEC. For automotive In-Car Communication (ICC) ITU-T P.1150 arrival-difference limits and comb notching, see [Chapter 11 §11.4](11_selection-guide.md#sec-11-4) and Exercise [E11-22](11_selection-guide.md#e11-22);

3. **Foreground/shadow dual-filter three-state gating**: Given foreground/shadow window residual energies $E_{\mathrm{fg}}>0, E_{\mathrm{sh}}\ge 0$, coherence $c_{xd}\in[0,1]$, and thresholds $\eta_{\mathrm{copy}}=0.25, \eta_{\mathrm{reset}}=2.0, \tau_c=0.8$:

    $$\begin{aligned}
    \text{Copy }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
    &\iff (E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}})
          \land(c_{xd}\ge\tau_c),\\
    \text{Reset }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
    &\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
    \end{aligned}\tag{6-43}$$

    Determine the control actions for windows A ($E_{\mathrm{fg}}=1.28, E_{\mathrm{sh}}=0.08, c_{xd}=0.95$), B ($1.00, 2.50, 0.25$), and C ($1.00, 0.20, 0.30$).

**Reference Solution**:

1. **LTI rank deficiency vs. TV-APF full rank**: Constant $a_n\equiv a$ enforces $(x_2[n]+ax_2[n-1])-(ax_1[n]+x_1[n-1])=0$, placing nonzero vector $[-a,-1,1,a]^\top$ in the nullspace; at $a\equiv 0.5$, $x_2=[1/2,3/4,-3/8,11/16,21/32]$ gives $\det\mathbf U_{\mathrm{lti}}=0$ (rank $3<4$). The step change in $a=[0,0,0,0.5,0.5]$ yields $x_2=[0,1,0,0.5,0.75]$ and

    $$\mathbf U_{\mathrm{tv}}=\begin{bmatrix}
    1&0&0&0\\
    0&1&1&0\\
    1&0&0.5&0\\
    0&1&0.75&0.5
    \end{bmatrix},\qquad
    \det\mathbf U_{\mathrm{tv}}=0.25\neq 0.$$

    For true stereo path $\vec h_{\mathrm{true}}=[0.8,0.2,0.4,0.1]^\top$ (four-snapshot echoes $[0.8,0.6,1.0,0.55]^\top$), $\mathbf U_{\mathrm{tv}}^{-1}\vec y$ uniquely recovers $\vec h_{\mathrm{true}}$;

2. **Sub-millisecond ANC causality deadline**: The primary-minus-secondary acoustic travel time caps allowable electronic processing delay at just $\tau_{\mathrm{elec,max}}=(0.12-0.02)/343\ \mathrm{s}\approx 0.2915\ \mathrm{ms}$ ($\approx 4.66$ samples). An $N=128$ ($8\ \mathrm{ms}$) block PBFDAF exceeds this budget by roughly $27.44\times$ on framing wait alone and cannot serve broadband causal physical ANC, whereas open-loop digital AEC performs waveform subtraction on buffered uplink audio and handles $50\ \mathrm{ms}$ or longer loop delays cleanly via memory alignment;

3. **Dual-filter three-state decisions**: Window A (single-talk path jump: $E_{\mathrm{sh}}/E_{\mathrm{fg}}=0.0625<0.25$ and $c_{xd}=0.95\ge 0.8$) triggers forward promotion `copy_shadow_to_foreground`; Window B (double-talk shadow divergence: ratio $2.5>2.0$) triggers reverse recovery `reset_shadow_from_foreground`; Window C (double-talk shadow overfitting suppressing near-end so ratio $0.20<0.25$, yet low coherence $c_{xd}=0.30<0.8$) is blocked by the coherence gate, emitting `hold` to protect the foreground weights.

<a id="e06-31"></a>

#### E06-31: PBFDKF Double-Talk Variance Inflation $\Psi_e$ and Steady-State Forgetting Factor $A$

Building on the single-bin state-space frequency-domain Kalman AEC model of §6.6.5 (verified in the [Chapter 6 experiment suite](../codes/chapters/ch06/chapter06_experiments.py)): to avoid colliding with frequency-bin index $k$ used throughout this chapter, we keep block index $m$ and write $W_{m+1}=A W_m+\Delta W_m$. Here $(A,\Psi_\Delta,\Psi_e)$ map one-to-one onto $(a,\Phi_m,\Psi_m)$ in Eq. (6-27), with process noise variance $\Psi_\Delta=(1-A^2)\sigma_W^2$.

Take true echo path $W=1.0$, block-$0$ prior estimate $\hat W_0^-=0.8$ (initial error $\widetilde W_0=W-\hat W_0^-=0.2$, normalized misalignment $20\log_{10}(|\widetilde W_0|/|W|)=-13.98\ \mathrm{dB}$), prior error variance $P_0^-=0.04$, regressor $X=1.0$, and ambient noise $v=0$.

1. Compare three update regimes under a strong near-end double-talk burst ($s=2.0$, prior residual $e=\widetilde W_0 X+s=2.2$), computing Kalman gain $K=P_0^-X^*/(P_0^-|X|^2+\Psi_e)$, posterior weight $\hat W_1$, posterior error $\widetilde W_1=W-\hat W_1$, and error change relative to $|\widetilde W_0|$, $20\log_{10}(|\widetilde W_1|/|\widetilde W_0|)$:

    - (a) **Clean far-end single-talk** ($s=0, e=0.2$, $\Psi_e=0.01$);
    - (b) **Unguarded double-talk** ($s=2.0, e=2.2$, naively keeping $\Psi_e=0.01$);
    - (c) **Measurement-variance-adapted PBFDKF**: set $s=2.0, e=2.2$, use instantaneous residual power $\hat\Psi_e=|e|^2=4.84$, and cross-check the path-variance-subtracted ML estimate $\hat\Psi_e^{\mathrm{ML}}=\max(0,|e|^2-|X|^2P_0^-)=4.80$ as well as an opposite-polarity burst $s=-2.0$.

2. Under stationary single-talk ($\sigma_W^2=1.0, |X|=1.0, \Psi_e=0.01$), solve the scalar algebraic Riccati fixed point $P_\infty^-=A^2 P_\infty+\Psi_\Delta$, $P_\infty=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$, contrasting state forgetting factors $A=0.999$ and $A=0.99$ in terms of effective memory time constant, steady-state tracking gain $K_\infty$, and excess-error floor $P_\infty$.

**Reference Solution**:

1. **Exact Comparison Across the Three Update Regimes**:

| Update Regime | Residual $e$ | Variance $\Psi_e$ | Kalman Gain $K$ | Posterior Weight $\hat W_1$ | Posterior Error $\widetilde W_1$ | Error Change vs. $\lvert\widetilde W_0\rvert$ (dB) | Normalized Misalignment (dB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) Clean far-end single-talk | $0.20$ | $0.01$ | $0.800000$ | $0.960000$ | $+0.040000$ | $-13.98$ | $-27.96$ |
| (b) Unguarded double-talk | $2.20$ | $0.01$ | $0.800000$ | $2.560000$ | $-1.560000$ | $+17.84$ | $+3.86$ |
| (c) Adapted PBFDKF ($\hat\Psi_e=\lvert e\rvert^2$) | $2.20$ | $4.84$ | $0.008197$ | $0.818033$ | $+0.181967$ | $-0.82$ | $-14.80$ |

Analytical verification: (a) In single-talk, $K=0.04/0.05=4/5=0.80$, advancing the weight to $\hat W_1=0.96$ and cutting error from $0.20$ to $0.04$ ($-13.98\ \mathrm{dB}$ error reduction, posterior variance $P_1=0.008$). (b) Failing to inflate $\Psi_e$ during double-talk keeps $K=0.80$, driving $\hat W_1=0.80+0.80\times 2.20=2.56$ and blowing up weight error from $0.20$ to $-1.56$ ($+17.84\ \mathrm{dB}$ divergence).

(c) Inflating $\hat\Psi_e=4.84$ cuts gain nearly $100\times$ to $K=0.04/4.88=1/122\approx 0.008197$, restricting weight drift to $+11/610\approx +0.018033$ ($|\widetilde W_1|=111/610\approx 0.181967<0.20$, $P_1\approx 0.039672$). Using the path-subtracted ML estimate $\hat\Psi_e^{\mathrm{ML}}=4.80$ yields nearly identical protection ($K=1/121\approx 0.008264$, $\widetilde W_1=2/11\approx 0.181818$); even under an adversarial opposite-polarity burst $s=-2.0$ ($e=-1.8$, $\hat\Psi_e=3.24$), $K=1/82\approx 0.012195$ limits weight drift to $-0.021951$ ($+0.90\ \mathrm{dB}$ vs. $+17.84\ \mathrm{dB}$)—showing quantitatively how continuous online $\hat\Psi_e$ estimation replaces brittle binary double-talk detectors.

Echoing §6.6.5's boundary rule: raw $|e|^2=4.84$ and path-subtracted $\hat\Psi_e^{\mathrm{ML}}=4.80$ perform nearly identically here only because the filter is already near convergence ($|X|^2P_0^-=0.04$ is tiny) when strong double-talk hits. During cold start or single-talk path jumps, substituting raw $|e|^2$ directly would mistake path mismatch for double-talk and falsely stall adaptation, so subtracting $|X|^2P_m^-$ and tracking path jumps remains necessary.

2. **Steady-State Trade-Off ($A=0.999$ vs. $A=0.99$)**: At $|X|=1$, $K_\infty=P_\infty^-/(P_\infty^-+\Psi_e)$ and $P_\infty=(1-K_\infty)P_\infty^-=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$ verify the fixed-point identity $P_\infty=K_\infty\Psi_e$. Substituting $P_\infty$ into $P_\infty^-=A^2 P_\infty+\Psi_\Delta$ and multiplying through by $P_\infty^-+\Psi_e>0$ yields a quadratic equation:

    $$\begin{aligned}
    P_\infty^-(P_\infty^-+\Psi_e)
    &=A^2\Psi_e P_\infty^-+\Psi_\Delta(P_\infty^-+\Psi_e),\\
    (P_\infty^-)^2+b\,P_\infty^--\Psi_\Delta\Psi_e&=0,
    \qquad b\triangleq\Psi_e(1-A^2)-\Psi_\Delta,\\
    P_\infty^-&=\frac{-b+\sqrt{b^2+4\Psi_\Delta\Psi_e}}{2}.
    \end{aligned}$$

    Since the constant term $-\Psi_\Delta\Psi_e<0$, the quadratic formula produces a unique positive fixed point. Taking the natural logarithm of the $e^{-1}$ decay condition $A^\tau=e^{-1}$ gives the effective memory time constant $\tau=-1/\ln A$. Evaluating both forgetting factors:

    - **$A=0.999$**: process noise $\Psi_\Delta=1-0.999^2=0.001999$, $b=0.01\times 0.001999-0.001999\approx -0.00197901$, memory constant $\tau=-1/\ln(0.999)\approx 999.50$ blocks, giving $P_\infty^-\approx 0.005569$, steady-state gain $K_\infty\approx 0.357686$, and posterior variance floor $P_\infty=K_\infty\Psi_e\approx 0.003577$ ($-24.46\ \mathrm{dB}$);
    - **$A=0.99$**: process noise rises nearly $10\times$ to $\Psi_\Delta=1-0.99^2=0.019900$, $b=-0.019701$, memory constant shortens $10\times$ to $\tau\approx 99.50$ blocks, lifting steady-state tracking gain $2.04\times$ to $K_\infty\approx 0.730139$ ($P_\infty^-\approx 0.027056$), at the cost of a $+3.10\ \mathrm{dB}$ higher excess-error floor $P_\infty\approx 0.007301$ ($-21.37\ \mathrm{dB}$).

<a id="e06-32"></a>

#### E06-32: Residual Echo Suppression Wiener Gain Floor $G_{\min}$ and Comfort Noise Level Matching

Building on the frequency-domain RES and CNG model of §6.5.1 (verified in the [Chapter 6 experiment suite](../codes/chapters/ch06/chapter06_experiments.py)): at a single frequency bin of the linear AEC residual, let near-end speech PSD be $\hat\Phi_{ss}$, residual echo PSD be $\hat\Phi_{bb}$ (matching $\hat\Phi_{e_{\mathrm{res}}}$ in §6.5.1), and stationary background noise PSD be $\hat\Phi_{vv}=0.01$ ($-20.00\ \mathrm{dB}$). Apply the floored Wiener RES gain with $G_{\min}=0.1$ ($-20.00\ \mathrm{dB}$):

$$G_{\mathrm{RES}} = \max\!\left(G_{\min},\;\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{bb}+\hat\Phi_{vv}}\right).$$

For the two speech frames below, compute the unclamped gain, clamped gain $G_{\mathrm{RES}}$, residual echo suppression (dB), speech attenuation (dB), and output background noise floor without CNG; then compute the uncorrelated comfort noise PSD $\Phi_{\mathrm{CNG}}=\max\bigl(0,(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}\bigr)$ required to maintain a constant perceived background floor $\Phi_{\mathrm{target}}=\hat\Phi_{vv}=0.01$:

- (a) **Far-end single-talk frame**: $\hat\Phi_{ss}=0$, $\hat\Phi_{bb}=0.25$, $\hat\Phi_{vv}=0.01$;
- (b) **Double-talk frame**: $\hat\Phi_{ss}=1.0$, $\hat\Phi_{bb}=0.25$, $\hat\Phi_{vv}=0.01$.

**Reference Solution**:

| Frame Type | Unclamped Gain | Applied $G_{\mathrm{RES}}$ | Echo Suppression / Speech Loss | Noise Floor w/o CNG (Dip) | Injected $\Phi_{\mathrm{CNG}}$ (Amp. Scale) | Noise Floor w/ CNG (Ripple) |
|---|---:|---:|---:|---:|---:|---:|
| (a) Far-end single-talk | $0.000000$ | $0.100000$ (clamped) | $20.00\ \mathrm{dB}$ / $-20.00\ \mathrm{dB}$ | $1.00\times 10^{-4}$ ($-40.00\ \mathrm{dB}$, dip $-20.00\ \mathrm{dB}$) | $0.009900$ ($0.994987$) | $0.010000$ ($0.00\ \mathrm{dB}$) |
| (b) Double-talk | $0.793651$ | $0.793651$ (unclamped) | $2.01\ \mathrm{dB}$ / $-2.01\ \mathrm{dB}$ | $0.006299$ ($-22.01\ \mathrm{dB}$, dip $-2.01\ \mathrm{dB}$) | $0.003701$ ($0.608374$) | $0.010000$ ($0.00\ \mathrm{dB}$) |

Step-by-step check: (a) During far-end single-talk, the unclamped Wiener gain drops to $0$, so the floor clamps $G_{\mathrm{RES}}=G_{\min}=0.1$ ($-20.00\ \mathrm{dB}$), suppressing residual echo by $20.00\ \mathrm{dB}$ from $0.25$ to $0.0025$; without CNG, however, stationary background noise is simultaneously dragged down $20.00\ \mathrm{dB}$ from $0.01$ ($-20.00\ \mathrm{dB}$) to $0.1^2\times 0.01=10^{-4}$ ($-40.00\ \mathrm{dB}$), creating audible "dead-air pumping."

(b) During double-talk, $G_{\mathrm{RES}}=1.0/(1.0+0.25+0.01)=50/63\approx 0.793651>G_{\min}$, imposing only $20\log_{10}(50/63)\approx -2.01\ \mathrm{dB}$ speech attenuation (and matching $2.01\ \mathrm{dB}$ residual echo attenuation, $0.25\to 0.157470$), while lowering background noise without CNG to $(50/63)^2\times 0.01=25/3969\approx 0.006299$ ($-22.01\ \mathrm{dB}$).

(c) Injecting uncorrelated comfort noise adds $\Phi_{\mathrm{CNG}}=0.99\times 0.01=0.009900$ (amplitude factor $\sqrt{0.99}\approx 0.994987$) in frame (a) and $\Phi_{\mathrm{CNG}}=(1-(50/63)^2)\times 0.01=1469/396900\approx 0.003701$ (amplitude factor $\approx 0.608374$) in frame (b), restoring exact background noise continuity $G_{\mathrm{RES}}^2\hat\Phi_{vv}+\Phi_{\mathrm{CNG}}=0.010000$ ($-20.00\ \mathrm{dB}$, $0.00\ \mathrm{dB}$ pumping) across both frames.

Note that this exercise uses the **joint echo-and-noise Wiener gain** from §6.5.1 (suppressing both residual echo $\hat\Phi_{bb}$ and ambient noise $\hat\Phi_{vv}$), which drives the unclamped gain to zero in speech-free frame (a) and highlights why CNG is indispensable in joint-suppression pipelines.

<a name="sec-6-11"></a>

### 6.11 Further Reading

Across recent academic and industrial developments, acoustic echo cancellation advances primarily along four threads: using lightweight deep networks to estimate adaptive step sizes or Kalman state-space noise covariances online, jointly optimizing echo cancellation and spatial interference suppression in multi-microphone/multi-loudspeaker arrays, fusing low-latency speaker conditioning for personalized full-duplex capture, and constructing non-intrusive differentiable quality metrics aligned with human double-talk perception.

When reading new papers, cultivating the habit of checking four prerequisites first—"strictly causal or not, total frame latency in milliseconds, playback-chain reference tap-off location, and double-talk SER distribution"—reveals an algorithm's real engineering boundaries.

1. **Hänsler & Schmidt, *Acoustic Echo and Noise Control: A Practical Approach* (Wiley, 2004)** — Comprehensive coverage of adaptive filtering theory, subband/frequency-domain implementations, double-talk control, residual suppression, and hands-free system engineering ([Wiley Online Monograph](https://onlinelibrary.wiley.com/doi/book/10.1002/0471678406)).
2. **Benesty et al., *Advances in Network and Acoustic Echo Cancellation* (Springer, 2001)** — In-depth exposition of frequency-domain partitioning, proportionate adaptation (PNLMS/IPNLMS), and stereo non-uniqueness theory.
3. **Enzner et al., *Acoustic Echo Control* (in *Academic Press Library in Signal Processing*, vol. 4, ch. 30, pp. 807–877, Elsevier, 2014)** — Unifies linear cancellation, residual post-filtering, nonlinear modeling, and multichannel extensions through state-space Frequency-Domain Kalman Filtering (FDKF) ([Publisher Chapter Page](https://www.sciencedirect.com/science/article/pii/B9780123965011000303)).
4. **Breining et al., "Acoustic Echo Control: An Application of Very-High-Order Adaptive Filters," *IEEE Signal Processing Magazine*, 1999** — Classic synthesis of long impulse responses, nonlinearities, double-talk, and time-varying paths (linked in §6.1.1).
5. **Chinese Engineering Reference**: *Practical Speech Recognition Services* (*Yuyin Shibie Fuwu Shizhan*), Section 3.4, covering system integration essentials for far-field voice interaction front-ends.

---

> 📄 Page Info: 16 figures (also references Ch. 10 Fig. 22) | [Back to Overview](00_overview.md)
