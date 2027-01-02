🌐 [简体中文](../chapters/01_problem-definition.md) ｜ **English**

> Chapter 1 · [Overview](00_overview.md) | Previous: [Chapter 0](00_math-foundations.md) | Next: [Chapter 2](02_basics-signal-model.md) · Math prerequisite: [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1)

---

## 1. Starting from an Everyday Scenario: Problem Definition

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the 30-second G01 clips below, then read §1.1–§1.2 in order (you may skip §1.1.5 tagged `[★★ Advanced]` on a first pass). **Speech or DSP engineers** can jump straight to [§1.1.5](#sec-1-1-5) (MEMS `dB(A)` low-frequency blind spot), [§1.1.6](#sec-1-1-6) (four-mic +6 dB ledger and Toy 01), and [§1.2.2](#sec-1-2-2) (phase-wrapping ambiguity).
> - **Three Time Tiers**: **Skim 15 min** (listen to G01/G02 and study core figures) | **Deep Read 45 min** (work every equation and example by hand) | **Hands-On 75 min** (run Toy 01 and solve core exercises `E01-01`–`E01-09`).
> - **Cross-Chapter Handoff**: Builds on the two-mic intuition in the [Quick-Start](00a_quickstart.md) and the decibel/variance tools in [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1). This chapter settles the multichannel noise ledger, sensor scales, and binaural cues. [Chapter 2](02_basics-signal-model.md) next turns staggered arrival times into frequency-domain steering vectors and the STFT signal model.

### Opening 30-Second Real-Audio Check: Hear Why Alignment Matters

Before reading a single equation, lower your headphone volume and play these three 16 kHz 4-mic noisy real-speech test clips in order (**Real-Audio Clinic G01**: real Mandarin male speech propagated with geometric array delays and mixed with real ambient and room noise; shared export gain; attribution and licenses in the [clinic notice](../assets/real_audio_clinic/NOTICE.txt)):

| Audio Clip (G01 · Shared Export Gain) | Measured SNR | 2–6 kHz Target HF Change | Audible Result & Physical Contrast |
|---|---:|---:|---|
| 1. [Single-Mic Raw Mixture (+2.5 dB)](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB` (ref.) | Speech mixed with steady room ambience and broadband hiss; background noise is clearly audible |
| 2. [Unaligned 4-Mic Sum (Muffled Highs)](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | Summing without fixing $48^\circ$ arrival delays lowers hiss slightly, yet cancels 2–6 kHz sibilants |
| 3. [Time-Aligned 4-Mic Sum (Clear Denoising)](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB` (flat) | Compensating geometric delays first keeps crisp highs intact while raising net SNR by `+4.82 dB` |

Toggle back and forth between clips 2 and 3. Summing microphones without aligning delays first muffles high-frequency consonants by $12.58\ \mathrm{dB}$. Aligning delays before averaging cuts background hiss while preserving crisp articulation. The rest of this chapter unpacks the power ledger, sensor ruler, and binaural physics behind those 30 seconds.

<a name="sec-1-1"></a>

### 1.1 Task Definitions and Ideal Array Gains

<a name="sec-1-1-1"></a>

#### 1.1.1 The Distant-Speech Problem in a Living Room

Picture yourself on a living-room sofa asking a smart speaker 3 meters away, *"What's the weather like today?"* On a phone call, your mouth sits centimeters from the mic, so direct speech dominates ambient noise. At 3 meters, direct speech weakens sharply and the speaker faces five distinct disturbances at once:

1. **Ambient background noise**: Air-conditioner airflow, traffic outside, or refrigerator hum entering continuously from all directions.
2. **Room reverberation**: Syllables bounce off walls, floors, and ceilings, arriving as staggered echoes whose tail smears across later words.
3. **Off-axis competing talkers**: Family conversation or television news. Because these share speech harmonics and formants, voice detection alone cannot tell who spoke to the device.
4. **Microphone self-noise**: Thermal diaphragm motion and preamplifier circuit noise. It remains even in an anechoic chamber, and large opposing array weights can amplify it strongly.
5. **Loudspeaker acoustic echo**: Music from the speaker's own driver leaks into its mics, often 10 to 30 dB louder than distant speech. Unlike a television, the device already holds its exact digital playback stream as an internal reference.

Figure 90 maps all five living-room disturbances onto the front-end modules covered across this book (click [open Figure 90 full resolution](../figures_en/fig90_cocktail_party_tasks.png)):

![Figure 90: Living-room far-field voice interaction scenario and five core front-end tasks](../figures_en/fig90_cocktail_party_tasks.png)

Follow the numbered boxes in Figure 90 to trace the book's road map. Finding the direct talker's bearing and motion corresponds to Box (1) **localization and tracking (Chapters 4 and 9)**. Focusing on the target while suppressing off-axis speech maps to Box (2) **beamforming (Chapter 5)** and Box (4) **speech separation (Chapter 8)**.

Trimming late wall-reflection tails corresponds to Box (3) **WPE dereverberation (Chapter 7)**, and canceling local playback leakage maps to Box (5) **Acoustic Echo Cancellation (Chapter 6)**. Sensor self-noise and hardware synchronization span Chapters 3, 10, and 11.

A single microphone records scalar pressure at one point, collapsing every direction into one waveform. Inspired by human ears, machines deploy **a synchronously sampled microphone array** across distinct spatial positions. Arrival times, attenuation, and scattering then vary systematically with direction (plane-wave validity at 3 m is checked in [Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2)).

We stress **synchronous sampling** because spatial delays are tiny. At room temperature ($c\approx 343\ \mathrm{m/s}$), sound covers $2.14\ \mathrm{cm}$ in $62.5\ \mu\mathrm{s}$—exactly one sample at $16\ \mathrm{kHz}$. Only a shared sampling clock ensures sample offsets reflect true path differences. Uncalibrated clock skew biases bearings and cancels high-frequency speech upon summation (see [E01-05](#e01-05)).

<a name="sec-1-1-2"></a>

#### 1.1.2 Three Spatial Processing Tasks

Given synchronized multichannel recordings, three distinct tasks operate on spatial direction:

| Task | Everyday Analogy | Input → Output | Primary Evaluation Focus |
|---|---|---|---|
| **Sound Source Localization** | Closing your eyes to hear who called and from where | Multichannel audio → candidate bearing (or 3D coordinates) | Angular error; spatial spectrum peak height measures phase agreement, not true probability |
| **Beamforming** | Focusing auditory attention on the target talker | Multichannel audio + target angle → mono (or binaural) enhanced audio | Target speech fidelity and off-axis noise suppression |
| **Source Tracking** | Turning your head smoothly to follow a walking talker | Frame-by-frame bearing observations → smooth trajectory and velocity | Missed tracks, path smoothness, and multi-talker identity switches |

In real pipelines, localization and tracking supply real-time steering angles to a beamformer. Even so, evaluate all three modules separately: a louder beamformer output does not prove a more accurate bearing estimate.

Directional filtering alone also hits clear physical limits. If the target talker and a television sit along the same line of sight, their arrival delays match and far-field bearing cannot separate them. Every finite array also has a nonzero mainlobe width ([Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6)), letting nearby off-axis noise leak in. Playback echo, late reverberation, and co-directional talkers therefore move to Chapters 6–8.

<a name="sec-1-1-3"></a>

#### 1.1.3 Distinguishing Loudness, Power, and SNR First

Before claiming an array cut noise by a given number of decibels, we need crisp definitions for power, variance, and SNR. Throughout this book, discrete time-domain average power is the **mean square** of a length-$N$ real sequence $u[0],\dots,u[N-1]$:

$$
P_u = \frac{1}{N}\sum_{n=0}^{N-1}u[n]^2. \tag{1-1}
$$

Sound waves swing symmetrically around zero, so a plain average nearly cancels out. Squaring makes every term non-negative and proportional to acoustic energy. Let $\bar u = \frac{1}{N}\sum_{n=0}^{N-1}u[n]$ be the sample mean and $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]-\bar u)^2$ be the centered sample variance. Expanding the square gives:

$$
V_N = \frac{1}{N}\sum_{n=0}^{N-1}\bigl(u[n]^2 - 2\bar u\,u[n] + \bar u^2\bigr) = P_u - \bar u^2.
$$

The identity $P_u = V_N + \bar u^2$ teaches two practical lessons. First, steady DC offset never vibrates the eardrum and is inaudible. Remove the mean or apply a DC-blocking high-pass filter before measuring a noise floor, or $\bar u^2$ inflates the reading. Second, even zero-mean random noise rarely has exact $\bar u = 0$ on a short finite window ([E01-04](#e01-04)).

> **Inline Micro-Card: Decibels and Independent Variance (10-Second Mental Math)**
> - **Two decibel scales**: Acoustic power scales with squared amplitude ($P \propto |A|^2$). Use $10\log_{10}(P_2/P_1)$ for **power, energy, or variance**, and $20\log_{10}(|A_2|/|A_1|)$ for **pressure, voltage, or amplitude**.
> - **Four anchors to memorize**: Power $\times 2 \approx +3.01\ \mathrm{dB}$; power $\times 4 \approx +6.02\ \mathrm{dB}$; amplitude $\times 2 \Rightarrow$ power $\times 4 \approx +6.02\ \mathrm{dB}$; power $\times 10 = +10\ \mathrm{dB}$.
> - **Independent variance addition**: Summing two zero-mean uncorrelated noises $v_1,v_2$ cancels their cross-term in expectation, so **variances add**: $\operatorname{Var}(v_1+v_2)=\sigma_1^2+\sigma_2^2$. Scaling amplitude by $c$ scales variance by $c^2$.
> - **10-second check**: Four independent unit-variance noises sum to variance $1+1+1+1=4$ ($+6.02\ \mathrm{dB}$). Dividing by $4$ multiplies each weight by $1/4$ and variance by $1/16$, shrinking total variance to $4/16 = 0.25$ ($-6.02\ \mathrm{dB}$).

In controlled simulations, clean target $s[n]$ and additive noise $v[n]$ are recorded separately. Computing $P_s$ and $P_v$ over the same window via Eq. (1-1) defines power **Signal-to-Noise Ratio (SNR)** and processing SNR gain $G$:

$$
\begin{aligned}
\mathrm{SNR} &= \frac{P_s}{P_v}, &
\mathrm{SNR}_{\mathrm{dB}} &= 10\log_{10}\frac{P_s}{P_v}, \\
G &= \frac{\mathrm{SNR}_{\mathrm{out}}}{\mathrm{SNR}_{\mathrm{in}}}, &
G_{\mathrm{dB}} &= 10\log_{10}G.
\end{aligned} \tag{1-2}
$$

Check for positive denominators before applying Eq. (1-2). Pure silence ($P_{s,\mathrm{in}}=0$) cannot sit in the denominator of $G$. Complete anti-phase target cancellation ($P_{s,\mathrm{out}}=0, P_{v,\mathrm{out}}>0$) yields $-\infty\ \mathrm{dB}$. In noiseless alignment checks ($P_v=0$), report target amplitude or power retention directly instead ([E01-05](#e01-05)).

Turning a volume knob down by half multiplies both target and noise amplitudes by $0.5$. Both powers drop to one-quarter ($-6.02\ \mathrm{dB}$), yet their ratio $\mathrm{SNR}$ stays identical. On a real mixture $x[n]=s[n]+v[n]$, total power $P_x$ alone cannot uniquely separate $P_s$ and $P_v$ ([E01-07](#e01-07)).

<a name="sec-1-1-4"></a>

#### 1.1.4 Physical Characteristics of Microphones and the Human Speech Band

**1. Pressure (omnidirectional) vs. pressure-gradient (directional) microphones**

Most consumer MEMS silicon microphones are **pressure microphones**. The back of the diaphragm faces a sealed cavity with a tiny barometric vent, so the front senses scalar pressure at one point. Whenever the package is much smaller than the wavelength, sensitivity is uniform in all directions—**omnidirectional**. Products therefore combine multiple capsules into an array to create directionality computationally.

A **pressure-gradient microphone** exposes both faces of its diaphragm to the air, so driving force tracks the front-to-back pressure difference. Like a tiny float on ocean waves, a long low-frequency wave looks nearly flat across a millimeter diaphragm, while a short high-frequency wave creates a steep slope.

Let a cosine wave of wavelength $\lambda=c/f$ strike at angle $\theta$ from the diaphragm normal. The extra path is $\Delta s=\Delta x\cos\theta$, giving phase shift $\Delta\phi=2\pi(\Delta x/\lambda)\cos\theta$. For $\Delta x\ll\lambda$, applying the sum-to-product identity and $\sin(\Delta\phi/2)\approx\Delta\phi/2$ gives:

$$
\begin{aligned}
\Delta p(t) &= p_0\cos(\omega t) - p_0\cos(\omega t - \Delta\phi) \\
&= -2p_0\sin\!\left(\frac{\Delta\phi}{2}\right)\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right) \\
&\approx -p_0\,\frac{2\pi\Delta x}{\lambda}\cos\theta\;\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right).
\end{aligned}
$$

Pressure difference scales as $\Delta p \propto (\Delta x/\lambda)\cos\theta \propto f\cos\theta$. This yields a natural $\cos\theta$ figure-of-eight pattern along with low-frequency roll-off. Adding omnidirectional pressure ($1$) and equalized gradient ($\cos\theta$) in equal weight produces a **cardioid** pattern $1+\cos\theta$: $2$ straight ahead ($0^\circ$), $1$ to the sides ($90^\circ$), and $0$ behind ($180^\circ$). Because dual-port mics suffer from wind noise and proximity bass boost, compact arrays rely mostly on omnidirectional MEMS capsules.

**2. Sound-pressure ruler arithmetic: sensitivity, dBFS, and AOP**

Acoustics pins $0\ \mathrm{dB\ SPL}$ to the hearing threshold $p_0=20\ \mu\mathrm{Pa}$. A quiet bedroom sits near $30\ \mathrm{dB\ SPL}$, normal conversation near $60\ \mathrm{dB\ SPL}$, and $1\ \mathrm{Pa}$ RMS near **$94\ \mathrm{dB\ SPL}$** (the universal calibration tick). At $120\ \mathrm{dB\ SPL}$, sound nears the human pain threshold. Digital audio sets **$0\ \mathrm{dBFS}$** as its clipping ceiling, so normal digital levels are negative.

You can read any MEMS datasheet in three quick steps on one ruler. Take a standard digital mic rated at $-26\ \mathrm{dBFS}\ @\ 94\ \mathrm{dB\ SPL}$ with $65\ \mathrm{dB(A)}$ SNR:

1. **Pin the reference**: Outside $94\ \mathrm{dB\ SPL}$ maps to digital $-26\ \mathrm{dBFS}$.
2. **Find the ceiling**: Adding $26\ \mathrm{dB}$ of digital headroom places $0\ \mathrm{dBFS}$ at $94 + 26 = 120\ \mathrm{dB\ SPL}$.
3. **Find the noise floor**: Subtracting $65\ \mathrm{dB(A)}$ gives Equivalent Input Noise $\mathrm{EIN} = 94 - 65 = 29\ \mathrm{dB(A)\ SPL}$.

In general, $L_{\mathrm{dBFS}} = L_{\mathrm{SPL}} - 94 + S_{\mathrm{dBFS}}$ and $L_{\mathrm{SPL,FS}} = 94 - S_{\mathrm{dBFS}}$. Hardware selection also checks the **Acoustic Overload Point (AOP)**—the SPL where clipping pushes Total Harmonic Distortion (THD) to $10\%$, typically $120\text{--}135\ \mathrm{dB\ SPL}$. During loud speaker playback, approaching AOP creates nonlinear distortion that breaks Chapter 6's linear echo cancellation.

**3. Human speech band and sampling-rate baselines**

Adult voiced pitch $F_0$ spans roughly $85\text{--}255\ \mathrm{Hz}$. Vocal-tract formants carrying vowels and main intelligibility sit in $0.3\text{--}3.4\ \mathrm{kHz}$, while unvoiced consonants ("s/sh/f") extend to $4\text{--}8\ \mathrm{kHz}$. By Nyquist's theorem, sampling rate $f_s$ captures frequencies up to $f_s/2$. Telephony uses $8\ \mathrm{kHz}$ (to $4\ \mathrm{kHz}$), speech recognition and most examples here use **$16\ \mathrm{kHz}$** (to $8\ \mathrm{kHz}$), and conferencing or spatial audio often uses $48\ \mathrm{kHz}$.

<a name="sec-1-1-5"></a>

#### 1.1.5 Datasheet dBA SNR Ratings and the Low-Frequency Self-Noise Trap [★★ Advanced]

> **Reading Guide**: On a first pass, skip ahead to [§1.1.6](#sec-1-1-6) for the four-mic $+6\ \mathrm{dB}$ mechanism. Return here when choosing MEMS capsules or budgeting low-frequency self-noise on compact differential arrays.

MEMS datasheets usually quote a single number such as $\mathrm{SNR}=65\ \mathrm{dB(A)}$. Its denominator multiplies the self-noise power spectral density by the IEC 61672-1 **A-weighting** curve before integrating across $20\ \mathrm{Hz}\text{--}20\ \mathrm{kHz}$. Referenced to $0\ \mathrm{dB}$ at $1\ \mathrm{kHz}$, A-weighting mirrors quiet human hearing and cuts low frequencies heavily:

| Frequency $f$ | Relative A-Weighting $A(f)$ | Linear Power Weight $g_{\mathrm{A}}^2(f)$ | Share of Self-Noise Power Counted |
|---|---|---|---|
| $50\ \mathrm{Hz}$ | $-30.27\ \mathrm{dB}$ | $0.000939$ | $\approx 0.094\%$ |
| $100\ \mathrm{Hz}$ | $-19.14\ \mathrm{dB}$ | $0.012182$ | $\approx 1.22\%$ |
| $200\ \mathrm{Hz}$ | $-10.85\ \mathrm{dB}$ | $0.082298$ | $\approx 8.23\%$ |
| $500\ \mathrm{Hz}$ | $-3.25\ \mathrm{dB}$ | $0.473405$ | $\approx 47.3\%$ |
| $1000\ \mathrm{Hz}$ | $0.00\ \mathrm{dB}$ | $1.000000$ | $100\%$ (reference) |
| $2500\ \mathrm{Hz}$ | $+1.27\ \mathrm{dB}$ | $1.339883$ | $\approx 134\%$ |

Figure 134 plots the Long-Term Average Speech Spectrum (LTASS), MEMS self-noise spectra, and A-weighting together to expose this blind spot (click [open Figure 134 full resolution](../figures_en/fig134_speech_band_mems_aweight.png)):

![Figure 134: Human speech band, MEMS self-noise spectrum, and A-weighting low-frequency blind spot](../figures_en/fig134_speech_band_mems_aweight.png)

Compare both panels of Figure 134. In panel `(a)`, the blue LTASS curve rolls off naturally below $80\ \mathrm{Hz}$, marking pitch $F_0$, vowel formants, and fricatives. The red unweighted MEMS noise rises at low frequencies from $1/f$ flicker and back-cavity thermal noise ([Kim and Hall, 2014](https://doi.org/10.1121/1.4871181)), yet green dashed A-weighting hides it. Panel `(b)` shows the exact attenuation: $-19.1\ \mathrm{dB}$ at $100\ \mathrm{Hz}$ ($1.2\%$ power) and $-30.3\ \mathrm{dB}$ at $50\ \mathrm{Hz}$.

For single-mic playback, A-weighting roughly tracks perceived hiss. Inside a compact differential array, however, equalization boosts low frequencies sharply and amplifies hidden $1/f$ noise. In [E01-11](#e01-11), `Mic B` beats `Mic A` by $+1.91\ \mathrm{dB(A)}$ on the datasheet, yet runs $+5.02\ \mathrm{dB}$ noisier across $100\text{--}4000\ \mathrm{Hz}$ on a $1\ \mathrm{cm}$ endfire differential array—nearly a $7\ \mathrm{dB}$ reversal. Always request unweighted self-noise PSD curves from vendors.

<a name="sec-1-1-6"></a>

#### 1.1.6 From Summation to Averaging: How Four Microphones Deliver 6 dB

Let us now compute the ledger behind Clinic G01: why does aligning and averaging four mics add $+6\ \mathrm{dB}$ under independent noise? Two everyday pictures capture the physics. First, **four choir singers** singing in unison stack their melody fourfold while stray breaths stay uncoordinated. Second, **smartphone night-mode photography** aligns multiple frames so static buildings stay sharp while random pixel grain averages down.

Figure 184 locks in this contrast between $4\times$ coherent speech amplitude and $2\times$ independent noise RMS (click [open Figure 184 full resolution](../figures_en/fig184_four_mic_snr_intuition.png)):

![Figure 184: Why 4-mic summation gains +6 dB: 4x coherent speech amplitude vs. 2x independent noise RMS](../figures_en/fig184_four_mic_snr_intuition.png)

Read Figure 184 top to bottom. On the left, four aligned speech waves in `(a)` stack in lockstep to $4\times$ amplitude ($16\times$ power) in `(c)`. On the right, four independent noise traces in `(b)` partially cancel, growing only to $\approx 2\times$ RMS ($4\times$ power) in `(d)`. Dividing $16\times$ signal power by $4\times$ noise power leaves a $4\times$ SNR gain, or $10\log_{10}4 \approx +6.02\ \mathrm{dB}$.

Before writing the general $M$-channel sum, check two 4-sample noises by hand: let $v_1=[1,1,-1,-1]$ and $v_2=[1,-1,1,-1]$, each with mean-square power $1$. Their sum $v_1+v_2=[2,0,0,-2]$ has mean-square power $(4+0+0+4)/4=2=1+1$. The pairwise products $v_1[n]v_2[n]=[1,-1,-1,1]$ sum to exact zero.

Now express the general $M$-channel rule using expectation $\mathbb{E}[\cdot]$. Suppose a far-field target reaches $M$ matched, delay-aligned microphones: $x_m[n] = s[n] + v_m[n]$ ($m=1,\dots,M$). Target power is $P_s=\mathbb{E}[s[n]^2]>0$. Noises are zero-mean, equal-power ($P_v>0$), and uncorrelated across channels ($\mathbb{E}[v_m[n]v_\ell[n]]=0$ for $m\ne\ell$). Single-mic input SNR is $\mathrm{SNR}_{\mathrm{in}}=P_s/P_v$.

**Step 1: Raw sum $z[n]$ and equal-weight average $y[n]$.**

$$
\begin{aligned}
z[n] &= \sum_{m=1}^{M}x_m[n] = M s[n] + \sum_{m=1}^{M}v_m[n], \\
y[n] &= \frac{z[n]}{M} = s[n] + \frac{1}{M}\sum_{m=1}^{M}v_m[n].
\end{aligned} \tag{1-3}
$$

Compute powers in raw sum $z[n]$. Target $Ms[n]$ scales power to $M^2 P_s$. Expanding the squared noise sum yields $M$ diagonal squares and $M(M-1)$ cross-terms; every cross-term vanishes in expectation:

$$
\mathbb{E}\!\left[\left(\sum_{m=1}^{M}v_m[n]\right)^2\right]
= \sum_{m=1}^{M}\mathbb{E}\bigl[v_m[n]^2\bigr]
+ \sum_{m=1}^{M}\sum_{\substack{\ell=1\\\ell\ne m}}^{M}\mathbb{E}\bigl[v_m[n]v_\ell[n]\bigr]
= M P_v + 0 = M P_v.
$$

**Step 2: Divide by $M$ for equal-weight averaging.** Dividing $z[n]$ by $M$ divides both powers by $M^2$. Target power returns to $P_s$, while noise power shrinks to $P_v/M$. Plugging into Eq. (1-2) gives:

$$
\begin{aligned}
\mathrm{SNR}_{\mathrm{out}} &= \frac{P_s}{P_v/M} = M\,\mathrm{SNR}_{\mathrm{in}}, &
G_{\mathrm{dB}} &= 10\log_{10}M.
\end{aligned} \tag{1-4}
$$

Check the limit: at $M=1$, $G=1$ ($0\ \mathrm{dB}$), recovering a single mic. Four mics yield $+6.02\ \mathrm{dB}$, and eight mics yield $+9.03\ \mathrm{dB}$. **Doubling the microphone count adds a fixed $\approx 3.01\ \mathrm{dB}$ under ideal independent noise.** Figure 135 pairs the four-channel waveforms with the power ledger for single-mic, raw-sum, and equal-average outputs (click [open Figure 135 full resolution](../figures_en/fig135_four_mic_coherent_6db.png)):

![Figure 135: Four-mic aligned waveform summation, independent noise cancellation, and +6.02 dB power ledger](../figures_en/fig135_four_mic_coherent_6db.png)

In Figure 135(a), aligned speech crests overlap while independent noise halves in RMS amplitude (one-quarter power). In Figure 135(b), raw summation ($16\times / 4\times$) and equal averaging ($1\times / 0.25\times$) yield the **exact same output SNR ($4$, or $+6.02\ \mathrm{dB}$)**. Systems always choose equal averaging ($1/M$) to preserve nominal speech loudness and prevent fixed-point overflow.

**Step 3: Why equal averaging is already optimal under independent noise.** For any real weights preserving target level ($\sum_{m=1}^M w_m=1$), unit-variance independent noise yields output power $\sum_{m=1}^M w_m^2$. Expanding squared deviations from $1/M$ gives:

$$
0 \le \sum_{m=1}^{M}\left(w_m-\frac{1}{M}\right)^2
= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\sum_{m=1}^{M}w_m + \frac{1}{M}
= \sum_{m=1}^{M}w_m^2 - \frac{1}{M}.
$$

Rearranging proves $\sum_{m=1}^M w_m^2 \ge 1/M$, with equality only when every weight equals $1/M$.

**Hands-On Check (1-Minute Micro-Toy)**: Run [Toy 01 (Two-Mic Alignment)](../micro_toys/toy01_two_mic_align.py) to observe baseline $+3.01\ \mathrm{dB}$ gain, target cancellation from a flipped shift sign, and collapse under correlated low-frequency hum (add `--student` to fill in the 2-line core yourself):

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode baseline --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify --en
```

**Failure boundary**: The $10\log_{10}M$ gain requires exact delay alignment, equal-variance uncorrelated noise, and non-opposing weights simultaneously. Breaking any one—a 1-sample offset ([E01-05](#e01-05)), correlated noise ([E01-01](#e01-01)), or weights $(2,-1)$ ([E01-09](#e01-09))—shrinks the gain or turns it negative.

<a name="sec-1-1-7"></a>

#### 1.1.7 Why Four Microphones Sometimes Miss +6 dB: Correlation and Road Map

You may have noticed a subtle clue in Clinic G01: four-mic alignment gained $+4.82\ \mathrm{dB}$ in that noisy real-speech test, not the ideal $+6.02\ \mathrm{dB}$. In Toy 01, swapping white noise for a 150 Hz air-conditioner hum dropped the gain to zero.

One physical idea explains both: **four-mic averaging earns $+6\ \mathrm{dB}$ only when each mic's noise fluctuates independently and cancels out.** When all four mics hear the same correlated sound field—such as directional low-frequency hum or long-wavelength room reverberation—noise adds in phase too, and averaging stops helping.

Quantitatively, if four equal-power noises share pairwise correlation $\rho$, equal-average noise power becomes $(1+3\rho)/4$. Ideal $+6.02\ \mathrm{dB}$ at $\rho=0$ drops to $+2.04\ \mathrm{dB}$ at $\rho=0.5$ and collapses to $0.00\ \mathrm{dB}$ at $\rho=1$. Notice also that four-channel uniform correlation obeys $\rho\ge -1/3$: four people cannot all disagree pairwise beyond $-1/3$ (proved in [E01-01](#e01-01)).

Engineers therefore split array gain into separate yardsticks for different noise fields. **White Noise Gain (WNG)** tracks independent circuit self-noise amplification, while **Directivity Index (DI)** measures suppression of isotropic room reverberation (labeled at the bottom of Figure 135). We defer their full matrix formulas to [Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6) and explore the WNG–DI trade-off for compact superdirective and adaptive arrays in [Chapter 5 §5.3–§5.4](05_beamforming.md#sec-5-3).

<a name="sec-1-2"></a>

### 1.2 Three Binaural Localization Cues in Human Hearing

Before designing machine arrays, look at nature's evolved two-channel receiver: human ears. Acoustically, our ears are two sensors on opposite sides of a $\approx 17\ \mathrm{cm}$ rigid spherical head behind asymmetric outer-ear waveguides (the pinnae). Figure 185 captures how low and high frequencies share the workload (click [open Figure 185 full resolution](../figures_en/fig185_binaural_itd_ild_head.png)):

![Figure 185: Human 17 cm binaural division of labor: low-frequency ITD vs. high-frequency head-shadow ILD](../figures_en/fig185_binaural_itd_ild_head.png)

Compare both panels of Figure 185. In `(a)`, sound from $+45^\circ$ front-right hits the right ear first. Low-frequency waves are far longer than the $17\ \mathrm{cm}$ head, wrapping smoothly around the forehead to create a $\approx 0.37\ \mathrm{ms}$ **Interaural Time Difference (ITD)**. Short high-frequency waves cast an acoustic shadow over the left ear, creating an **Interaural Level Difference (ILD)**. Panel `(b)` maps this crossover around $1.5\ \mathrm{kHz}$—Lord Rayleigh's classic 1907 **Duplex Theory**.

Figure 1 now lays out the geometric diffraction path, quantitative ITD curves, and outer-ear spectral bands in full (click [open Figure 1 full resolution](../figures_en/fig01_binaural.png)):

![Figure 1 Localization cues in human binaural hearing](../figures_en/fig01_binaural.png)

Read Figure 1 from `(a) → (b) → (c)`. Panel `(a)` splits the extra path for $+30^\circ$ incidence into straight orange segment $a\sin\theta$ and purple creeping arc $a\theta$. Panel `(b)` compares rigid-sphere diffraction ($a=8.75\ \mathrm{cm}$, solid blue, peaking at $\approx 656\ \mu\mathrm{s}$ at $90^\circ$) against free-field points (dashed orange, $\approx 510\ \mu\mathrm{s}$); near $0^\circ$, each $1^\circ$ shifts ITD by $\approx 9\ \mu\mathrm{s}$. Panel `(c)` marks fine-structure ITD, head-shadow ILD, envelope ITD, and $5\text{--}12\ \mathrm{kHz}$ pinna notches across $100\ \mathrm{Hz}\text{--}16\ \mathrm{kHz}$.

<a name="sec-1-2-1"></a>

#### 1.2.1 Interaural Time Difference: Getting the Geometric Model Right

Following Figure 1(a), define straight ahead ($+y$) as $\theta=0^\circ$ with clockwise rightward angles positive. Define **ITD** as left-minus-right arrival time $\tau = t_L - t_R$. Right-side sources ($\theta>0^\circ$) strike the right ear first and yield $\tau>0$; left-side sources yield $\tau<0$.

Why does the extra around-head path equal $a\sin\theta + a\theta$? Trace the **Woodworth rigid-sphere high-frequency ray model** (Woodworth, 1938) on Figure 1(a). Right ear $R=(a,0)$ faces source direction $\vec u=(\sin\theta,\cos\theta)$. The wavefront through center $O$ hits grazing tangent point $T$ on the left side. After passing $R$, the ray travels straight distance $\overrightarrow{OR}\cdot\vec u = a\sin\theta$ to $T$, then creeps around central angle $\angle TOL=\theta$ along arc $a\theta$ to left ear $L$. Dividing by sound speed $c$ yields Woodworth's formula ($-\pi/2\le\theta\le\pi/2$):

$$
\tau_{\mathrm{sphere}}(\theta)
= \frac{a}{c}\bigl(\theta+\sin\theta\bigr). \tag{1-5}
$$

For rear sources, front–back symmetry folds any angle onto the front hemisphere via $\theta_{\mathrm f}=\arcsin(\sin\theta)$ before using Eq. (1-5). Watch units when calculating by hand: with $a$ in meters and $c$ in $\mathrm{m/s}$, standalone $\theta$ **must be in radians**. Using $a=8.75\ \mathrm{cm}$ ($0.0875\ \mathrm{m}$) and $c=343\ \mathrm{m/s}$ checks two landmarks:

- **Due right ($\theta=90^\circ=\pi/2\ \mathrm{rad}$)**: $\tau_{\mathrm{sphere}}(90^\circ)=\frac{0.0875}{343}\bigl(\frac{\pi}{2}+1\bigr)\approx 656\ \mu\mathrm{s}$.
- **One degree off midline ($\theta=\pi/180\approx 0.0175\ \mathrm{rad}$)**: Eq. (1-5) gives $\approx 8.90\ \mu\mathrm{s}$ (labeled $\approx 9\ \mu\mathrm{s}$ in Figure 1(b)).

Removing the head leaves two unobstructed free-field mics separated by $d=2a=17.5\ \mathrm{cm}$. Creeping arc $a\theta$ flattens back into straight projection $a\sin\theta$, giving the free-field two-point formula:

$$
\tau_{\mathrm{free}}(\theta) = \frac{2a}{c}\sin\theta. \tag{1-6}
$$

Free-field delay peaks at $\approx 510\ \mu\mathrm{s}$ at $90^\circ$, about $146\ \mu\mathrm{s}$ less than around a sphere. Near $0^\circ$, $\sin\theta\approx\theta$ brings both curves together. At low frequencies where head circumference $2\pi a\approx 55\ \mathrm{cm}$ is much smaller than wavelength ($f\lesssim 500\ \mathrm{Hz}$), waves bend around the skull like stream water around a boulder. Kuhn (1977) proved that low-frequency ITD converges to $\tau_{\mathrm{LF}}(\theta)\approx\frac{3a}{c}\sin\theta$—reaching $\approx 765\ \mu\mathrm{s}$ at $90^\circ$ (computed in [Chapter 3 E03-17](03_array-geometry.md#e03-17)).

<a name="sec-1-2-2"></a>

#### 1.2.2 Level Differences, Fine Structure, and Envelopes

**Interaural Level Difference (ILD)** measures the sound-pressure-level gap between the ears, driven in the far field mainly by mid-to-high-frequency head shadowing. Throughout this book we define **right minus left** ($\mathrm{ILD}=L_R-L_L$). A right-side source ($\theta>0^\circ$) then gives positive $\mathrm{ITD}$, positive $\mathrm{ILD}$, and positive right-minus-left phase $\mathrm{IPD}(f)=2\pi f\,\mathrm{ITD}$. Crossing into [Chapter 2 §2.1.1](02_basics-signal-model.md#sec-2-1-1), referencing the left mic (Mic 1) gives right-mic delay $\tau_{21}=t_2-t_1=-\mathrm{ITD}<0$ (Mic 2 arrives earlier).

Applying Duplex Theory requires separating two time scales. **Fine structure** is the rapid cycle-by-cycle vibration of a guitar string, whereas **envelope** is the slower strumming rhythm. Controlled listening tests ([Brughera et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3663869/); [Bernstein and Trahiotis, 2003](https://doi.org/10.1121/1.1570431)) confirm that human pure-tone fine-structure ITD stops near $1.4\ \mathrm{kHz}$ (auditory nerves lose cycle phase-locking above $1.45\ \mathrm{kHz}$), yet slow envelope delays remain audible on $4\ \mathrm{kHz}$ carriers. Close-range sources also produce noticeable low-frequency ILDs.

**Binaural Real-Audio Clinic (G02 · Headphones Required, Verify L/R)**

Convolving real female speech with measured KU100 dummy-head Head-Related Impulse Responses (HRIRs) at $60^\circ$ right and splitting timing from level lets you hear both cues interact (shared export gain; see the [clinic notice](../assets/real_audio_clinic/NOTICE.txt)):

| Binaural Stereo Clip (G02 · Headphones) | Measured ITD (Right Leads) | Measured ILD (R − L) | Audible Spatial Phenomenon |
|---|---:|---:|---|
| 1. [ITD Only](../assets/real_audio_clinic/audio/g02_itd_only.wav) | `+0.526 ms` | `0.00 dB` | Equal ear loudness; half-millisecond right lead shifts the voice right |
| 2. [ILD Only](../assets/real_audio_clinic/audio/g02_ild_only.wav) | `0.000 ms` | `+5.40 dB` | Zero time lag; head-shadow level drop pulls bright consonants right |
| 3. [Full Real HRIR (ITD + ILD Synergy)](../assets/real_audio_clinic/audio/g02_synergy_right.wav) | `+0.526 ms` | `+5.44 dB` | Matching timing and level externalize the voice cleanly at $60^\circ$ right |
| 4. [Cue Conflict (ITD Right, ILD Left)](../assets/real_audio_clinic/audio/g02_conflict.wav) | `+0.526 ms` | `-5.40 dB` | Low-frequency timing pulls right while high-frequency loudness pulls left, splitting the image |

**Machine arrays have no $1.4\ \mathrm{kHz}$ neural cutoff, yet hit periodic phase wrapping (spatial aliasing) at high frequencies.** Consider a steady $f=2\ \mathrm{kHz}$ tone with period $T=500\ \mu\mathrm{s}$ on a $17.5\ \mathrm{cm}$ free-field pair (physical delay range $[-510,+510]\ \mu\mathrm{s}$). Compare **$\tau_1=+450\ \mu\mathrm{s}$ (far right) against $\tau_2=-50\ \mu\mathrm{s}$ (slight left)**. Both lie inside the legal range yet differ by one full $500\ \mu\mathrm{s}$ period, giving phases $+324^\circ$ and $-36^\circ$—identical modulo $360^\circ$. Single-frequency phase cannot tell left from right. Adding a $1\ \mathrm{kHz}$ component ($+162^\circ$ vs. $-18^\circ$), tightening spacing, or using non-uniform placement resolves the ambiguity ([Chapter 3 §3.2](03_array-geometry.md#sec-3-2)).

<a name="sec-1-2-3"></a>

#### 1.2.3 Direction-Dependent Spectra and Head-Related Transfer Functions

Left–right ITD and ILD alone leave a **cone of confusion** at every lateral angle. Every bearing around a cone coaxial with the interaural axis yields the exact same ITD and nearly identical ILD, blurring front, overhead, and rear directions.

Humans resolve front–back and elevation ambiguity using pinna folds and shoulder reflections. Whenever a reflection travels half a wavelength farther than direct sound ($\Delta l=\lambda/2$), destructive interference carves a sharp **spectral notch** at $f_{\mathrm{notch}} = c/(2\Delta l)$. An extra path $\Delta l=2.1\ \mathrm{cm}$ places a notch near $8.17\ \mathrm{kHz}$, and raising the source to $\Delta l=1.7\ \mathrm{cm}$ shifts it up to $10.1\ \mathrm{kHz}$ (Figure 91; click [open full resolution](../figures_en/fig91_cone_of_confusion_pinna.png)):

![Figure 91: Binaural cone of confusion and pinna spectral elevation cues](../figures_en/fig91_cone_of_confusion_pinna.png)

In Figure 91(a), points `A (front)`, `B (above)`, and `C (back)` lie on one iso-ITD cone and need head motion or spectral cues to separate. In Figure 91(b), raising elevation from $-30^\circ$ to $+30^\circ$ pushes the pinna notch upward from $\approx 6.2\ \mathrm{kHz}$ to $10.2\ \mathrm{kHz}$.

Acoustics packages all these effects into the **Head-Related Transfer Function (HRTF)**: the complex ear-canal response divided by the free-field head-center response with the listener absent. Dividing out the reference cancels loudspeaker coloration and common distance loss, isolating the directional fingerprint of head, torso, and pinnae. ITD, ILD, and pinna notches are simply three views of one transfer-function pair (coordinate conversions appear in [Chapter 3 §3.1.1](03_array-geometry.md#sec-3-1-1); review in [Middlebrooks and Green, 1991](https://doi.org/10.1146/annurev.ps.42.020191.001031)). A single pure tone hides notch shape, so spectral cues require broadband content or bin-wise complex ratios to cancel unknown source spectra ([E01-10](#e01-10)).

<a name="sec-1-2-4"></a>

#### 1.2.4 Mapping Binaural Cues onto Machine Microphone Arrays

Indoors, wall echoes follow direct sound within milliseconds, yet listeners still localize the voice at the talker's mouth—the **precedence effect** ([Wallach et al., 1949](https://doi.org/10.2307/1418275); [Brown et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310855/)). Mapping five binaural phenomena onto machine arrays outlines the rest of this book:

| Binaural Phenomenon | Machine Microphone Array Counterpart | Chapters |
|---|---|---|
| Interaural Time Difference (ITD) | Pairwise TDOA estimation and direction inversion | [§4.2](04_doa-estimation.md#sec-4-2) |
| Head and pinna diffraction/shadowing | Cylindrical housings, bezels, and tabletops altering magnitude/phase | [§3.2](03_array-geometry.md#sec-3-2) |
| Head-Related Transfer Function (HRTF) | Unified coordinates and measured or modeled array manifolds | [§3.1.1](03_array-geometry.md#sec-3-1-1), [§14.5](14_spatial-wearable-arrays.md#sec-14-5) |
| Precedence effect on early reflections | Separating direct/early paths from late tails via guard delay $\Delta$ | [§2.4](02_basics-signal-model.md#sec-2-4), [§7.1](07_wpe-dereverberation.md#sec-7-1) |
| Cocktail party effect | Combining adaptive beamforming with time-frequency separation | Ch. 5, [§8.1](08_speech-separation.md#sec-8-1), Ch. 15 |

Finally, confirm whether output feeds a recognizer or human ears. Speech recognizers normally take one mono channel. Hearing aids and smart glasses must output left and right binaural streams, or feeding one mono beam to both ears collapses all interaural cues to zero (cue-preserving binaural beamforming appears in [Chapter 5 §5.5](05_beamforming.md#sec-5-5) and [Chapter 14 §14.5](14_spatial-wearable-arrays.md#sec-14-5)). Next, Chapter 2 converts propagation delays into our book-wide mathematical signal model.

<a name="sec-1-3"></a>

### 1.3 Chapter Exercises

Exercises `E01-01`–`E01-03` run via the [cross-chapter spatial exercise script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), and `E01-04`–`E01-11` run via the [Chapter 1 companion experiment script](../codes/chapters/ch01/chapter01_experiments.py). Both run offline from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

> **Scope & Reproduction Note**: Companion synthetic WAVs (shared gain $1$) isolate delay misalignment and binaural cues. See the [15-Minute Quick-Start](00a_quickstart.md) for listening conventions and the [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) for full parameters.

All 11 exercises split into two tiers below. Complete the core tier first, then revisit the advanced problems at their linked chapters:

| Exercise Tier | IDs | Prerequisite & Role |
|---|---|---|
| **Core & Foundations** | `E01-01`–`E01-09` | Needs only [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1); ready for hand calculation and code check right after Chapter 1 |
| **★★ Advanced & Cross-Chapter** | `E01-10`, `E01-11` | `E01-10` (two-tap FIR spectral cues) uses [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2-2) complex phasors; `E01-11` (MEMS dBA trap and $1/f^3$ differential budget) is best revisited after [Chapter 3 Worked Example 3-3](03_array-geometry.md#sec-3-2-2) and [Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1) |

<a id="e01-01"></a>

#### E01-01: Four Microphones Do Not Automatically Yield 6 dB

Target speech is equal-amplitude aligned across four channels. Four zero-mean noises each have unit variance $\mathbb{E}[v_m^2]=1$ and uniform pairwise correlation $\rho$ across distinct channels ($\mathbb{E}[v_m v_\ell]=\rho$ for $m\ne\ell$). Under four-channel equal averaging, compute output noise power and SNR gain over one mic at $\rho=0$, $0.5$, and $1$, and explain why identical noise across all four channels cannot be averaged away.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-01">
<summary>Hint and Full Solution (Vol. 3 · E01-01)</summary>

- **Starting hint**: Expand the equal-average noise variance into $4$ diagonal variance terms and $12$ pairwise covariance terms to obtain $(1+3\rho)/4$, then evaluate noise power and SNR gain at $\rho=0, 0.5, 1$.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-01](../solutions_en/exercises/ch01.md#e01-01)
</details>

<a id="e01-02"></a>

#### E01-02: Is a Quieter Sound Necessarily Cleaner?

Multiply length-4 sequence $[0,1,0,-1]$ uniformly by scale factor $0.5$. Compute the mean-square power ratio and level change (dB). If both target speech and noise inside a noisy recording are multiplied by $0.5$, does SNR improve?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-02">
<summary>Hint and Full Solution (Vol. 3 · E01-02)</summary>

- **Starting hint**: Compute mean-square powers before and after scaling via Eq. (1-1) and convert the ratio with $10\log_{10}$, then check how the common factor $0.5^2$ cancels in the SNR ratio.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-02](../solutions_en/exercises/ch01.md#e01-02)
</details>

<a id="e01-03"></a>

#### E01-03: How Much Weight Should a Noisier Microphone Receive?

Two channels carry equal-amplitude aligned target speech plus zero-mean uncorrelated noises of powers $P_{v_1}=1$ and $P_{v_2}=4$. Form linear combination $y = w_1 x_1 + w_2 x_2$ subject to distortionless constraint $w_1 + w_2 = 1$. Evaluate output noise power under equal averaging ($w_1=w_2=0.5$) first, then find the weights minimizing output noise power.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-03">
<summary>Hint and Full Solution (Vol. 3 · E01-03)</summary>

- **Starting hint**: Substitute $w_2=1-w_1$ to turn $w_1^2 P_{v_1}+w_2^2 P_{v_2}$ into a quadratic in $w_1$, then differentiate (or complete the square) to find the inverse-variance optimal weights.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-03](../solutions_en/exercises/ch01.md#e01-03)
</details>

<a id="e01-04"></a>

#### E01-04: Why Cross-Terms Cannot Be Dropped in Short Windows

Given deterministic length-4 sequences $v_1=[1,1,-1,-1]$ and $v_2=[1,-1,1,-1]$, evaluate uncentered Eq. (1-1) channel mean squares $P_1, P_2$, sample product mean $C_{12}$, and equal-average output mean square over all 4 samples first, then over just the leading 3 samples.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-04">
<summary>Hint and Full Solution (Vol. 3 · E01-04)</summary>

- **Starting hint**: Evaluate $P_{(v_1+v_2)/2}=\frac{1}{4}(P_1+P_2+2C_{12})$ over all $4$ samples and over the first $3$ samples to see why the finite-window cross-product $C_{12}$ stops vanishing after truncation.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-04](../solutions_en/exercises/ch01.md#e01-04)
</details>

<a id="e01-05"></a>

#### E01-05: Why a One-Sample Misalignment Hurts High Frequencies Much More

At sampling rate $f_s = 16000\ \mathrm{Hz}$, two noiseless equal-amplitude sinusoidal target channels carry $s[n]$ and 1-sample-delayed $s[n-1]$ (residual offset $1/f_s = 62.5\ \mu\mathrm{s}$). Averaging both channels directly without delay compensation, compute target amplitude and mean-square power retention at $f = 1\ \mathrm{kHz}$ vs. $f = 4\ \mathrm{kHz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-05">
<summary>Hint and Full Solution (Vol. 3 · E01-05)</summary>

- **Starting hint**: Compute the phase shift $2\pi f\Delta t$ of a one-sample offset across frequency, then evaluate how constructive summation rolls off at high frequency.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-05](../solutions_en/exercises/ch01.md#e01-05)
</details>

<a id="e01-06"></a>

#### E01-06: With a Head vs. Without a Head—How Much Does ITD Change?

Using spherical-head Eq. (1-5) and free-field two-point Eq. (1-6) with $a=0.0875\ \mathrm{m}$ ($2a=0.175\ \mathrm{m}$) and $c=343\ \mathrm{m/s}$, compute theoretical ITDs at $0^\circ$, $1^\circ$, $30^\circ$, and $90^\circ$. State the sign rule for negative left-side angles, and convert the $90^\circ$ spherical-head maximum delay into sample periods at $16\ \mathrm{kHz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-06">
<summary>Hint and Full Solution (Vol. 3 · E01-06)</summary>

- **Starting hint**: Convert each azimuth to radians before comparing spherical-head Eq. (1-5) with free-field Eq. (1-6), then multiply the $90^\circ$ lag by $16\ \mathrm{kHz}$ to obtain sample intervals.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-06](../solutions_en/exercises/ch01.md#e01-06)
</details>

<a id="e01-07"></a>

#### E01-07: How Much About SNR Can Total Mixture Power Actually Tell Us?

Fix length-4 target $s=[1,-1,1,-1]$ and add three known interferers: $v=[1,1,-1,-1]$, $v=s$, and $v=-s$. For each case, compute $P_s$, $P_v$, sample product mean $C_{sv}$, and mixture mean-square power $P_x$ of $x=s+v$. When all three share component $\mathrm{SNR} = 0\ \mathrm{dB}$, must total power $P_x$ match?

Conversely, given *only* observed mixture $x=[2,0,-2,0]$, Proposal A claims $s=x/2, v=x/2$ while Proposal B claims $s=3x/4, v=x/4$. Do both reconstruct the same $x$, and do they report the same SNR?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-07">
<summary>Hint and Full Solution (Vol. 3 · E01-07)</summary>

- **Starting hint**: Expand mixture power $P_x=P_s+P_v+2C_{sv}$ across all three interferers to track the cross-term, then verify that infinitely many $(s,v)$ pairs reconstruct the same observed waveform $x$.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-07](../solutions_en/exercises/ch01.md#e01-07)
</details>

<a id="e01-08"></a>

#### E01-08: Half the Amplitude on the Left—What Is the ILD?

Under our right-minus-left convention over a shared window and scale, right RMS amplitude is $A_R = 0.4$ and left RMS amplitude is $A_L = 0.2$. Compute ILD from both amplitude and power ratios. Re-evaluate ILD after scaling both channels by $0.5$ vs. scaling only the right channel by $0.5$. Finally, check five synthetic stereo WAVs to test whether earlier right-ear arrival and louder right-ear level must co-occur.

Companion listening (bundled synthetic PCM; listen in this order):

- [Reference: diotic in-phase, equal level](../codes/chapters/ch01/binaural_audio/reference.wav)
- [Pure ITD shift](../codes/chapters/ch01/binaural_audio/itd_only.wav)
- [Pure ILD shift](../codes/chapters/ch01/binaural_audio/ild_only.wav)
- [Congruent cues (both right)](../codes/chapters/ch01/binaural_audio/consistent.wav)
- [Conflicting cues (time right, level left)](../codes/chapters/ch01/binaural_audio/conflicting.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch01/binaural_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-08">
<summary>Hint and Full Solution (Vol. 3 · E01-08)</summary>

- **Starting hint**: Compute right-minus-left ILD from both $20\log_{10}(A_R/A_L)$ and $10\log_{10}(A_R^2/A_L^2)$, compare scaling both channels vs. only the right channel, and listen to the five stereo clips to verify ITD–ILD independence.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-08](../solutions_en/exercises/ch01.md#e01-08)
</details>

<a id="e01-09"></a>

#### E01-09: Preserving the Target Unchanged—Why Does Self-Noise Still Blow Up?

Given aligned two-mic inputs $x_1 = s + v_1$ and $x_2 = s + v_2$ ($P_s > 0$) with zero-mean uncorrelated unit-power self-noises ($\mathbb{E}[v_1 v_2]=0$, $\mathbb{E}[v_1^2]=\mathbb{E}[v_2^2]=1$), evaluate target gain, output noise power, linear WNG, and $\mathrm{WNG}_{\mathrm{dB}}$ for $(w_1, w_2) = (0.5, 0.5)$ vs. $(w_1, w_2) = (2, -1)$. Explain why a negative weight fails to cancel independent noise power.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-09">
<summary>Hint and Full Solution (Vol. 3 · E01-09)</summary>

- **Starting hint**: Evaluate target response $w_1+w_2$ and uncorrelated noise power $w_1^2+w_2^2$ for each weight pair, noting that squaring a negative weight still adds positive power in $\mathrm{WNG}=|w_1+w_2|^2/(w_1^2+w_2^2)$.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-09](../solutions_en/exercises/ch01.md#e01-09)
</details>

<a id="e01-10"></a>

#### E01-10: When Source Timbre Changes, How Does Binaural ILD Change?

> **[★★ Advanced]**: Uses complex phasors and frequency responses; pair with [Chapter 0 §0.2.2 (Gate 1B)](00_math-foundations.md#sec-0-2-2).

Unlike E01-08's flat gains, fix two-tap Finite Impulse Response (FIR) filters $h_L=[1, 0.5]$ and $h_R=[1, -0.5]$ at $f_s = 16000\ \mathrm{Hz}$, giving $y_L[n]=s[n]+0.5s[n-1]$ and $y_R[n]=s[n]-0.5s[n-1]$. Feed two $1\ \mathrm{kHz} + 7\ \mathrm{kHz}$ dual-tone sources:

- **Flat source `flat`**: peak amplitudes $(0.1, 0.1)$ at $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$;
- **Tilted source `tilted`**: peak amplitudes $(0.12, 0.04)$ (stronger low frequency, weaker high frequency).

Complete three tasks: (1) derive $H_L(f), H_R(f)$ and compute per-bin right-minus-left $\mathrm{ILD}(f)$ and $\mathrm{IPD}(f)$ at $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$; (2) compute broadband mean-square powers and total $\mathrm{ILD}$ for `flat` vs. `tilted`, explaining why per-bin cues stay fixed while broadband $\mathrm{ILD}$ shifts; (3) identify the two zero-locus failure boundaries when dividing out the source spectrum.

Companion listening (bundled synthetic PCM; listen in this order):

- [Flat-spectrum mono source](../codes/chapters/ch01/spectral_audio/flat_source.wav)
- [Flat-spectrum stereo output](../codes/chapters/ch01/spectral_audio/flat_stereo.wav)
- [Tilted-spectrum mono source](../codes/chapters/ch01/spectral_audio/tilted_source.wav)
- [Tilted-spectrum stereo output](../codes/chapters/ch01/spectral_audio/tilted_stereo.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch01/spectral_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-10">
<summary>Hint and Full Solution (Vol. 3 · E01-10)</summary>

- **Starting hint**: Write two-tap responses $H_{L,R}(f)=1\pm 0.5e^{-\mathrm{j}2\pi f/f_s}$ to obtain per-bin ILD and IPD at $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$, weight both tones by source power for broadband ILD, and check zero-division boundaries at $S(f)=0$ or $H_L(f)=0$.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-10](../solutions_en/exercises/ch01.md#e01-10)
</details>

<a id="e01-11"></a>

#### E01-11: Silicon MEMS dBA SNR Trap and Differential Low-Frequency Self-Noise Budget

> **[★★ Advanced]**: Connects the A-weighting table of [§1.1.5](#sec-1-1-5) to compact differential equalization. Revisit after [Chapter 3 Worked Example 3-3](03_array-geometry.md#sec-3-2-2) and [Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1).

Hardware selection often hits a reversal where a MEMS capsule with higher datasheet $\mathrm{dB(A)}$ SNR runs noisier on a compact array. Reference code lives in `iec61672_a_weighting` and `differential_1f_noise_budget` inside the [spatial-coherence and A-weighting core module](../codes/chapters/ch01/core/spatial_coherence_and_dba.py).

Suppose `Mic A` has flat unweighted self-noise PSD $S_A(f) = S_0$. `Mic B` halves high-frequency thermal noise but adds $1/f$ flicker noise with corner $f_{\mathrm{c}} = 1000\ \mathrm{Hz}$, giving $S_B(f) = 0.5\,S_0(1 + 1000/f)$. Complete three tasks:

1. Evaluate the unweighted self-noise ratio at $100\ \mathrm{Hz}$.
2. Compute the A-weighted total self-noise ratio over the $[50, 8000]\ \mathrm{Hz}$ wideband grid ($10\ \mathrm{Hz}$ step, $796$ bins) and compare against the full IEC 61672-1 band $[20, 20000]\ \mathrm{Hz}$.
3. Mount two identical sensors into a $d = 1\ \mathrm{cm}$ endfire first-order differential array ($c = 343\ \mathrm{m/s}$). Derive the distortionless-equalized output self-noise PSD, and compare `Mic B` vs. `Mic A` across $[100, 4000]\ \mathrm{Hz}$ under continuous asymptotic integration vs. $10\ \mathrm{Hz}$ discrete summation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-11">
<summary>Hint and Full Solution (Vol. 3 · E01-11)</summary>

- **Starting hint**: Integrate both self-noise PSDs with IEC 61672-1 A-weighting first, then multiply by the first-order differential equalizer's $1/f^2$ low-frequency power boost (turning $1/f$ flicker into $1/f^3$) to compare speech-band noise totals.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-11](../solutions_en/exercises/ch01.md#e01-11)
</details>

---

> 📄 Page Info: 7 figures | [Back to Overview](00_overview.md)
