🌐 [简体中文](../chapters/01_problem-definition.md) ｜ **English**

> Chapter 1 · [Overview](00_overview.md) | Previous: [Chapter 0](00_math-foundations.md) | Next: [Chapter 2](02_basics-signal-model.md) · Math prerequisite: [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1)

---

## 1. Starting from an Everyday Scenario: Problem Definition

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the 30-second real physical G01 clips below, then read §1.1–§1.2 in order (you may skip §1.1.7 tagged `[★★ Advanced]` on a first pass). **Speech or DSP engineers** can jump straight to [§1.1.4](#sec-1-1-4) (multi-mic gain boundaries and real-audio Toy 01), [§1.1.6](#sec-1-1-6) (MEMS acoustic-electric-digital chain and level budget), and [§1.2.1](#sec-1-2-1) (Kuhn rigid-sphere diffraction and HRTF decomposition).
> - **Three Time Tiers**: **Skim 20 min** (listen to G01/G02 real-audio clinics and study core plots and scenario routing) | **Deep Read 55 min** (work every example and Eqs. (1-1)–(1-14) by hand) | **Hands-On 85 min** (run Toy 01 in real-audio mode and solve `E01-01`–`E01-09`).
> - **Cross-Chapter Handoff**: Building on the two-mic intuition in the [Quick-Start](00a_quickstart.md) and the decibel/variance refresher in [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1), this chapter progresses monotonically from real far-field recordings to multi-mic gain boundaries, the MEMS hardware chain, human binaural physics, and industrial scenario budgets. [Chapter 2](02_basics-signal-model.md) next turns propagation delays into steering vectors and the STFT signal model.

### Opening 30-Second Real-Audio Check: Hear Why Alignment Matters on Real Room Captures

Before reading any equation, lower your headphone volume and play these three 16 kHz **genuine physical multi-microphone recordings** in order (**Real-Audio Clinic v3 · G01**, Tier-A physical capture). All three clips come directly from four physical channels of the DICIT array in [LOCATA Challenge](https://doi.org/10.5281/zenodo.3630471) Task 1 (single static talker in a real reverberant room, duration `3.23 s`, shared export gain `22.39`, license `ODC-By-1.0`; see the [Real-Audio Clinic v3 notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

| Real Physical Recording (G01 · Tier-A Capture · Shared Gain) | 2–6 kHz vs. Mic 1 | SRMR Clarity | RMS Level | Audible Result & Physical Contrast |
|---|---:|---:|---:|---|
| 1. [Single-Mic Raw Physical Capture (DICIT Ref.)](../assets/real_audio_clinic_v3/audio/g01_single_mic.wav) | `0.00 dB` (ref.) | `13.85 dB` | `-15.77 dBFS` | Raw room recording from one physical channel with genuine reverberation and ambient noise |
| 2. [Unaligned 4-Mic Direct Sum (HF Comb Roll-off)](../assets/real_audio_clinic_v3/audio/g01_unaligned_4mic.wav) | **`-3.69 dB`** | `13.95 dB` | `-17.87 dBFS` | Averaging four channels without delay alignment causes destructive 2–6 kHz comb attenuation |
| 3. [Blind GCC-PHAT Aligned 4-Mic Sum (Real Room Gain)](../assets/real_audio_clinic_v3/audio/g01_aligned_4mic.wav) | **`-1.20 dB`** | `13.80 dB` | `-17.56 dBFS` | Blind delay estimates `[0.00, 13.19, 26.86, 32.92]` samples with 31-tap sinc alignment recover **`+2.49 dB`** of HF energy over unaligned summation |

Inspect the synchronized waveform and spectrogram plots below generated directly from these three physical captures to see the 2–6 kHz consonant band drop and recover:

![G01 Single-Mic Raw Physical Capture Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g01_single_mic.webp)

![G01 Unaligned 4-Mic Direct Sum Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g01_unaligned_4mic.webp)

![G01 Blind GCC-PHAT Aligned 4-Mic Sum Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g01_aligned_4mic.webp)

Pay close attention to two real-world facts in clip 3 rather than expecting the free-field white-noise $+6\ \mathrm{dB}$ textbook myth. First, oblique arrival offsets the four physical channels by `13.19`, `26.86`, and `32.92` samples, so naive summation acts as a comb filter that trims 2–6 kHz speech energy by `-3.69 dB`. Second, blind GCC-PHAT alignment with a 31-tap windowed sinc filter restores the 2–6 kHz band to `-1.20 dB` (a `+2.49 dB` recovery over unaligned summing). The remaining `-1.20 dB` difference relative to Mic 1 occurs because real wall reflections arrive from angles off the direct path and partially average down while direct speech adds coherently. That contrast marks the fundamental gap between anechoic simulations and physical room captures.

> **Controlled Numerical Reference (Legacy Simulated G01)**: To contrast the physical capture above against a controlled geometric-delay baseline, compare the legacy single-mic shifted-and-mixed set—[single-mic control](../assets/real_audio_clinic/audio/g01_single_mic.wav), [unaligned control](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav), and [aligned control](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) (details in the [legacy notice](../assets/real_audio_clinic/NOTICE.txt)). This reference isolates pure geometric delay mismatch rather than representing physical multi-mic room capture.

<a name="sec-1-1"></a>

### 1.1 Task Definition and Ideal Array Gain

<a name="sec-1-1-1"></a>

#### 1.1.1 The Distant-Speech Problem in a Living Room and Book Road Map

Picture yourself on a living-room sofa asking a smart speaker 3 meters away, *"What's the weather like today?"* On a phone call, your mouth sits centimeters from the mic, so direct speech dominates ambient noise. At 3 meters, direct speech weakens sharply and the speaker faces five distinct disturbances at once:

1. **Ambient background noise**: Air-conditioner airflow, traffic outside, or refrigerator hum entering continuously from all directions.
2. **Room reverberation**: Syllables bounce off walls, floors, and ceilings, arriving as staggered echoes whose tail smears across later words.
3. **Off-axis competing talkers**: Family conversation or television news. Because these share speech harmonics and formants, voice detection alone cannot tell who spoke to the device.
4. **Microphone self-noise**: Thermal diaphragm motion and preamplifier circuit noise. It remains even in an anechoic chamber, and large opposing array weights can amplify it strongly.
5. **Loudspeaker acoustic echo**: Music from the speaker's own driver leaks into its mics, often 10 to 30 dB louder than distant speech. Unlike a television, the device already holds its exact digital playback stream as an internal reference.

Figure 90 maps all five living-room disturbances onto the front-end modules covered across this book (click [open Figure 90 full resolution](../figures_en/fig90_cocktail_party_tasks.png)):

![Figure 90: Living-room far-field voice interaction scenario and five core front-end tasks](../figures_en/fig90_cocktail_party_tasks.png)

Follow the numbered boxes in Figure 90 to trace the book's road map. Finding the direct talker's bearing and motion corresponds to Box (1) **localization and tracking (Chapters 4 and 9)**. Focusing on the target while suppressing off-axis speech maps to Box (2) **beamforming (Chapter 5)** and Box (4) **speech separation (Chapter 8)**. Trimming late wall-reflection tails corresponds to Box (3) **WPE dereverberation (Chapter 7)**, and cancelling local playback leakage maps to Box (5) **Acoustic Echo Cancellation (Chapter 6)**. Sensor self-noise, factory calibration, and synchronization span Chapters 3, 10, and 11.

A single microphone records scalar pressure at one point, collapsing every direction into one waveform. Inspired by human ears, machines deploy **a synchronously sampled microphone array** across distinct spatial positions. Arrival times, attenuation, and scattering then vary systematically with direction (plane-wave validity at 3 m is checked in [Chapter 2 §2.2](02_basics-signal-model.md#sec-2-2)).

We stress **synchronous sampling** because spatial delays are tiny. At room temperature ($c\approx 343\ \mathrm{m/s}$), sound covers $2.14\ \mathrm{cm}$ in $62.5\ \mu\mathrm{s}$—exactly one sample at $16\ \mathrm{kHz}$. Only a shared sampling clock ensures sample offsets reflect true path differences. Uncalibrated clock skew biases bearings and cancels high-frequency speech upon summation (see [E01-05](#e01-05)).

<a name="sec-1-1-2"></a>

#### 1.1.2 Three Spatial Processing Tasks and Physical Limits

Given synchronized multichannel recordings, three distinct tasks operate on spatial direction:

| Task | Everyday Analogy | Input → Output | Primary Evaluation Focus |
|---|---|---|---|
| **Sound Source Localization** | Closing your eyes to hear who called and from where | Multichannel audio → candidate bearing (or 3D coordinates) | Angular error; spatial spectrum peak height measures phase agreement, not true probability |
| **Beamforming** | Focusing auditory attention on the target talker | Multichannel audio + target angle → mono (or binaural) enhanced audio | Target speech fidelity and off-axis noise suppression |
| **Source Tracking** | Turning your head smoothly to follow a walking talker | Frame-by-frame bearing observations → smooth trajectory and velocity | Missed tracks, path smoothness, and multi-talker identity switches |

In real pipelines, localization and tracking supply real-time steering angles to a beamformer. Even so, evaluate all three modules separately: a louder beamformer output does not prove a more accurate bearing estimate.

Directional filtering alone also hits clear physical limits. If the target talker and a television sit along the same line of sight, their arrival delays match and far-field bearing cannot separate them. Every finite array also has a nonzero mainlobe width ([Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6)), letting nearby off-axis noise leak in. Playback echo, late reverberation, and co-directional talkers therefore move to Chapters 6–8.

<a name="sec-1-1-3"></a>

#### 1.1.3 Distinguishing Loudness, Power, SNR, and the Independent Noise Ledger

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
> - **10-second check**: Four independent unit-variance noises sum to variance $4$ ($+6.02\ \mathrm{dB}$). Dividing by $4$ multiplies each weight by $1/4$ and variance by $1/16$, shrinking total variance to $4/16 = 0.25$ ($-6.02\ \mathrm{dB}$).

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

#### 1.1.4 From Summation to Averaging: The 10 log10 M Gain Derivation and Real-Audio Micro-Toy

With power and variance defined, we can now derive the ideal ceiling of delay-aligned averaging: why do $M$ microphones yield $10\log_{10}M$ ($+6.02\ \mathrm{dB}$ for four mics) under independent noise? Two everyday pictures capture the physics. First, **four choir singers** singing in unison stack their melody fourfold while stray breaths stay uncoordinated. Second, **smartphone night-mode photography** aligns multiple frames so static buildings stay sharp while random pixel grain averages down.

Figure 184 locks in this contrast between $4\times$ coherent speech amplitude and $2\times$ independent noise RMS (click [open Figure 184 full resolution](../figures_en/fig184_four_mic_snr_intuition.png)):

![Figure 184: Why 4-mic summation gains +6 dB: 4x coherent speech amplitude vs. 2x independent noise RMS](../figures_en/fig184_four_mic_snr_intuition.png)

Read Figure 184 top to bottom. On the left, four aligned speech waves in `(a)` stack in lockstep to $4\times$ amplitude ($16\times$ power) in `(c)`. On the right, four independent noise traces in `(b)` partially cancel, growing only to $\approx 2\times$ RMS ($4\times$ power) in `(d)`. Dividing $16\times$ signal power by $4\times$ noise power leaves a $4\times$ SNR gain, or $10\log_{10}4 \approx +6.02\ \mathrm{dB}$.

Before writing the general $M$-channel sum, check two 4-sample noises by hand: let $v_1=[1,1,-1,-1]$ and $v_2=[1,-1,1,-1]$, each with mean-square power $1$. Their sum $v_1+v_2=[2,0,0,-2]$ has mean-square power $(4+0+0+4)/4=2=1+1$. The pairwise products $v_1[n]v_2[n]=[1,-1,-1,1]$ sum to exact zero.

Now express the general $M$-channel rule using expectation $\mathbb{E}[\cdot]$ with 1-based sensor indexing $m=1,\dots,M$. Suppose a far-field target reaches $M$ matched, delay-aligned microphones: $x_m[n] = s[n] + v_m[n]$. Target power is $P_s=\mathbb{E}[s[n]^2]>0$. Noises are zero-mean, equal-power ($P_v>0$), and uncorrelated across channels ($\mathbb{E}[v_m[n]v_\ell[n]]=0$ for $m\ne\ell$). Single-mic input SNR is $\mathrm{SNR}_{\mathrm{in}}=P_s/P_v$.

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

In Figure 135(a), aligned speech crests overlap while independent noise halves in RMS amplitude (one-quarter power). In Figure 135(b), raw summation ($16\times / 4\times$) and equal averaging ($1\times / 0.25\times$) yield the **exact same output SNR ($4$, or $+6.02\ \mathrm{dB}$)**. Systems choose equal averaging ($1/M$) to preserve nominal speech loudness and prevent fixed-point overflow.

**Step 3: Why equal averaging is already optimal under independent noise.** For any real weights preserving target level ($\sum_{m=1}^M w_m=1$), unit-variance independent noise yields output power $\sum_{m=1}^M w_m^2$. Expanding squared deviations from $1/M$ gives:

$$
0 \le \sum_{m=1}^{M}\left(w_m-\frac{1}{M}\right)^2
= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\sum_{m=1}^{M}w_m + \frac{1}{M}
= \sum_{m=1}^{M}w_m^2 - \frac{1}{M}.
$$

Rearranging proves $\sum_{m=1}^M w_m^2 \ge 1/M$, with equality only when every weight equals $1/M$.

**Hands-On Check (Real-Audio Micro-Toy + Interactive Lab)**: Run [Toy 01 (Two-Mic Alignment)](../micro_toys/toy01_two_mic_align.py) with `--mode real` to verify alignment on a real bundled speech recording, then inspect both failure modes and run the built-in self-test:

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify --en
```

In `--mode real`, Toy 01 loads a 1.00 s 16 kHz real speech clip; proper delay alignment preserves target power at `1.0012` while cutting independent noise to `0.4972` (**`+3.04 dB`** net gain), whereas flipping the shift sign (`sign=+1`) slashes target power to `0.5973` and collapses net gain to `+0.77 dB`. To drag source angles live and observe mainlobe width, low-frequency leakage, and grating lobes, open the interactive [Four-Mic Beamforming Lab](../assets/readme/lab/array-lab.html).

**Failure boundary**: The $10\log_{10}M$ gain in Eq. (1-4) requires exact delay alignment, equal-variance uncorrelated noise, and non-opposing weights simultaneously. Breaking any one—a 1-sample offset ([E01-05](#e01-05)), correlated noise ([E01-01](#e01-01)), or weights $(2,-1)$ ([E01-09](#e01-09))—shrinks the gain or turns it negative.

<a name="sec-1-1-5"></a>

#### 1.1.5 Why Real Rooms Miss +6 dB: Noise Correlation and WNG/DI Boundaries

Return to our opening LOCATA G01 capture: if four microphones promise $+6.02\ \mathrm{dB}$ in theory, why do real rooms typically deliver only $+2.5\text{--}+4.0\ \mathrm{dB}$, and why did swapping white noise for 150 Hz hum in Toy 01 erase the gain completely?

One physical mechanism explains both: **multi-mic averaging suppresses noise only when channel fluctuations are uncorrelated and cross-terms average out.** Whenever all capsules hear the same correlated sound field—such as directional low-frequency hum or long-wavelength room reverberation—noise adds in phase too, and averaging stops helping.

Quantitatively, consider $M$ equal-power zero-mean noises sharing uniform pairwise correlation $\rho$ ($\mathbb{E}[v_m v_\ell] = \rho P_v$ for $m\ne\ell$). Expanding the equal-average noise power yields $M$ diagonal terms and $M(M-1)$ off-diagonal cross-terms:

$$
P_{v,\mathrm{out}}
= \frac{1}{M^2}\Bigl(M P_v + M(M-1)\rho P_v\Bigr)
= \frac{1 + (M-1)\rho}{M}\,P_v,
\qquad
\rho \ge -\frac{1}{M-1}. \tag{1-5}
$$

Equation (1-5) reveals two boundaries. First, for $M=4$, output noise power scales as $(1+3\rho)/4$: ideal $+6.02\ \mathrm{dB}$ at $\rho=0$ drops to $+2.04\ \mathrm{dB}$ at $\rho=0.5$ and collapses to $0.00\ \mathrm{dB}$ at $\rho=1$. Second, because $P_{v,\mathrm{out}}$ must remain non-negative, uniform correlation obeys $\rho \ge -\frac{1}{M-1}$ ($\rho \ge -1/3$ for four mics): four channels cannot all oppose one another completely (proved in [E01-01](#e01-01)).

Engineers therefore split array gain into two separate yardsticks for different noise fields. **White Noise Gain (WNG)** tracks independent circuit self-noise amplification, while **Directivity Index (DI)** measures suppression of isotropic room reverberation (labeled at the bottom of Figure 135). We formalize both matrix metrics in [Chapter 2 §2.6](02_basics-signal-model.md#sec-2-6) and explore the WNG–DI trade-off for compact superdirective and adaptive arrays in [Chapter 5 §5.3–§5.4](05_beamforming.md#sec-5-3).

<a name="sec-1-1-6"></a>

#### 1.1.6 The MEMS Acoustic-Electric-Digital Chain, Proximity Effect, and Level Budget

Now that we understand how arrays process digital samples $x_m[n]$, let us trace the physical front end that produces them: how does micro-pascal air pressure enter a millimeter-scale silicon MEMS microphone and become a 24-bit digital stream? This hardware chain sets the noise floor and clipping ceiling of the entire system.

The signal-flow diagram below maps the complete digital PDM / I2S MEMS capture path used in modern consumer arrays:

```text
Pressure p(t) [Pa]     MEMS Diaphragm & Cavity      ASIC Analog Front End
(29 dB EIN ~ 120 AOP)  dC(t) + Cavity Resonance     Charge Amp (Therm+1/f)
        |                       |                             |
        +---------------------->+---------------------------->+
                                                              |
    24-bit I2S/TDM PCM   Droop Comp FIR + HPF       N-Stage CIC (div R)
    float32 [-1, +1]     (f_hp = 50..80 Hz)         1-bit PDM @ 3.072 MHz
             ^                      ^                         |
             +<---------------------+<------------------------+
```

**1. Omnidirectional pressure, pressure-gradient, and proximity-effect derivation**

Most consumer MEMS silicon capsules are **omnidirectional pressure microphones**. A sealed back cavity with a tiny barometric vent lets the diaphragm sense scalar pressure at one point. Whenever the package is much smaller than the acoustic wavelength, sensitivity is uniform in all directions, so products combine multiple capsules into an array to achieve directionality computationally.

A **pressure-gradient microphone** exposes both faces of its diaphragm to air, so driving force tracks the pressure difference across thickness $\Delta x$. For a plane cosine wave of wavelength $\lambda=c/f$ arriving at angle $\theta$ from the diaphragm normal, the path difference $\Delta s=\Delta x\cos\theta$ produces phase shift $\Delta\phi=2\pi(\Delta x/\lambda)\cos\theta$. For $\Delta x\ll\lambda$, applying the sum-to-product identity and $\sin(\Delta\phi/2)\approx\Delta\phi/2$ gives:

$$
\begin{aligned}
\Delta p(t) &= p_0\cos(\omega t) - p_0\cos(\omega t - \Delta\phi) \\
&= -2p_0\sin\!\left(\frac{\Delta\phi}{2}\right)\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right) \\
&\approx -p_0\,\frac{2\pi\Delta x}{\lambda}\cos\theta\;\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right).
\end{aligned}
$$

Because $\Delta p \propto f\cos\theta$, a gradient capsule creates a figure-of-eight pattern; adding omnidirectional pressure ($1$) and equalized gradient ($\cos\theta$) yields a **cardioid** pattern $1+\cos\theta$. However, gradient microphones exhibit strong low-frequency boost at short distances—the **proximity effect**. For a spherical point source $p(r,t) = \frac{A}{r}e^{\mathrm{j}(\omega t - \kappa r)}$ with wavenumber $\kappa = 2\pi f/c$, differentiating with respect to distance $r$ gives:

$$
\frac{\partial p}{\partial r}
= \frac{\partial}{\partial r}\!\left(\frac{A e^{-\mathrm{j}\kappa r}}{r}\right)e^{\mathrm{j}\omega t}
= -\frac{A e^{\mathrm{j}(\omega t - \kappa r)}}{r}\left(\mathrm{j}\kappa + \frac{1}{r}\right)
= -\mathrm{j}\kappa\,p(r,t)\left(1 + \frac{1}{\mathrm{j}\kappa r}\right). \tag{1-6}
$$

Compared with a far-field plane wave ($-\mathrm{j}\kappa p$), Eq. (1-6) adds an amplitude factor $\sqrt{1 + 1/(\kappa r)^2}$. At close speech distance $r = 3\ \mathrm{cm}$ and pitch $f = 150\ \mathrm{Hz}$, $\kappa = 2\pi\times 150/343 \approx 2.75\ \mathrm{rad/m}$ and $\kappa r \approx 0.0824$, boosting low frequencies by $20\log_{10}\sqrt{1 + 1/0.0824^2} \approx +21.7\ \mathrm{dB}$. Digital differential arrays (DMAs) built from two omnidirectional MEMS capsules inherit this exact spherical-wave bass boost, whereas single pressure capsules track $|p|\propto 1/r$ flatly and resist wind noise better.

**2. Acoustic-electric-digital level budget (Pa → dB SPL → dBV / dBFS)**

Acoustics pins $0\ \mathrm{dB\ SPL}$ to the hearing threshold $p_0 = 20\ \mu\mathrm{Pa}$, so $p_{\mathrm{rms}} = 1\ \mathrm{Pa}$ sits at the universal **$94\ \mathrm{dB\ SPL}$** calibration tick ($93.98\ \mathrm{dB\ SPL}$ exact). A quiet bedroom is roughly $30\ \mathrm{dB\ SPL}$, conversation is $60\ \mathrm{dB\ SPL}$, and $120\ \mathrm{dB\ SPL}$ nears pain. Digital PCM pins **$0\ \mathrm{dBFS}$** as its clipping ceiling, leaving normal digital levels negative.

Given a digital MEMS capsule's sensitivity $S_{\mathrm{dig}}$ ($\mathrm{dBFS\ @\ 94\ dB\ SPL}$), $\mathrm{SNR}_{\mathrm{mic}}$, and **Acoustic Overload Point (AOP, the SPL at 10% THD)**, or an analog MEMS capsule's sensitivity $S_{\mathrm{ana}}$ ($\mathrm{dBV/Pa}$) feeding programmable gain $G_{\mathrm{PGA}}$ ($\mathrm{dB}$) and an ADC with full-scale RMS voltage $V_{\mathrm{FS,rms}}$, the full level mapping is:

$$
\begin{aligned}
L_p &= 20\log_{10}\frac{p_{\mathrm{rms}}}{p_0}, &
\mathrm{EIN} &= 94 - \mathrm{SNR}_{\mathrm{mic}}, &
L_{\mathrm{SPL,FS}} &= 94 - S_{\mathrm{dig}}, \\
L_{\mathrm{dBFS}}^{\mathrm{dig}} &= (L_p - 94) + S_{\mathrm{dig}}, &
\mathrm{NoiseFloor}_{\mathrm{dBFS}} &= S_{\mathrm{dig}} - \mathrm{SNR}_{\mathrm{mic}}, \\
L_{\mathrm{dBFS}}^{\mathrm{ana}} &= (L_p - 94) + S_{\mathrm{ana}} + G_{\mathrm{PGA}} - 20\log_{10}V_{\mathrm{FS,rms}}.
\end{aligned} \tag{1-7}
$$

**3. PDM $\Sigma\Delta$ modulation, CIC decimation, and 24-bit I2S quantization range**

Digital PDM capsules run a 4th-order $\Sigma\Delta$ modulator at $f_{\mathrm{PDM}} = R_{\mathrm{OSR}} f_s$ (for example $R_{\mathrm{OSR}}=64, f_s=48\ \mathrm{kHz} \Rightarrow f_{\mathrm{PDM}}=3.072\ \mathrm{MHz}$), outputting a 1-bit stream that pushes quantization noise into ultrasonic bands. Two mics share one `DATA` wire by latching on rising (L) and falling (R) clock edges, adding a half-clock skew $\Delta t_{\mathrm{LR}} = 1/(2 f_{\mathrm{PDM}}) \approx 0.163\ \mu\mathrm{s}$ (negligible at $16\ \mathrm{kHz}$, though reversed edge polarity in firmware causes $180^\circ$ inversion).

Inside the DSP, a multiplier-free $N_{\mathrm{cic}}$-stage **Cascaded Integrator–Comb (CIC)** filter with differential delay 1 and decimation factor $R$ downsamples the stream ([Hogenauer, 1981](https://doi.org/10.1109/TASSP.1981.1163535)), followed by a half-band filter, passband droop-compensation FIR, and a $50\text{--}80\ \mathrm{Hz}$ DC high-pass filter yielding $B$-bit I2S/TDM PCM. The CIC response and ideal full-scale sinusoidal quantization dynamic range (SQNR) are:

$$
\begin{aligned}
H_{\mathrm{CIC}}(z) &= \left(\frac{1 - z^{-R}}{1 - z^{-1}}\right)^{N_{\mathrm{cic}}}, &
\left|H_{\mathrm{CIC}}\bigl(e^{\mathrm{j}\omega}\bigr)\right| &= \left|\frac{\sin(\omega R/2)}{\sin(\omega/2)}\right|^{N_{\mathrm{cic}}}, \\
\mathrm{SQNR}_{\max}(B) &\approx 6.02\,B + 1.76\ \mathrm{dB}.
\end{aligned} \tag{1-8}
$$

CIC integrators require two's-complement fixed-point arithmetic with at least $B_{\mathrm{in}} + N_{\mathrm{cic}}\lceil\log_2 R\rceil$ bits (24 extra bits for $R=64, N_{\mathrm{cic}}=4$) so modular wrap-around cancels exactly at the comb stage; accumulating in single-precision float loses low-order bits and causes severe drift. Equation (1-8) gives `98.1 dB` ideal range for 16-bit PCM and `146.2 dB` for 24-bit PCM. Because analog MEMS dynamic range (`AOP - EIN`) spans roughly `91--105 dB`, 24-bit I2S mainly provides safe headroom for multichannel sums and digital gain rather than lowering physical sensor noise.

**4. Anchor Hand Example: 94 dB SPL Calibration and 120 dB SPL Clipping Budget**

Evaluate a typical digital MEMS capsule ($S_{\mathrm{dig}} = -26\ \mathrm{dBFS\ @\ 94\ dB\ SPL}$, $\mathrm{SNR}_{\mathrm{mic}} = 65\ \mathrm{dB(A)}$, $\mathrm{AOP} = 120\ \mathrm{dB\ SPL}$) across four smart-speaker operating points using Eq. (1-7):

1. **94 dB SPL calibration and noise floor**: $1\ \mathrm{Pa}$ maps to `-26.0 dBFS`; Equivalent Input Noise is $\mathrm{EIN} = 94 - 65 = 29\ \mathrm{dB(A)\ SPL}$, giving digital floor $\mathrm{NoiseFloor}_{\mathrm{dBFS}} = -26 - 65 = -91\ \mathrm{dBFS}$.
2. **Distant speech at 3 m (60 dB SPL)**: Eq. (1-7) places speech at $(60 - 94) - 26 = -60\ \mathrm{dBFS}$, still `31 dB` above the `-91 dBFS` sensor floor and far above the 24-bit quantization floor (`-146 dBFS`).
3. **Loud music playback (108 dB SPL at mic)**: Local playback lands at $(108 - 94) - 26 = -12\ \mathrm{dBFS}$, leaving `12 dB` of linear headroom below both `0 dBFS` and `120 dB SPL` so Chapter 6's linear AEC operates cleanly.
4. **120 dB SPL clipping boundary**: Pushing playback to `120 dB SPL` (or overdriving an analog PGA) hits both digital full scale $L_{\mathrm{SPL,FS}} = 94 - (-26) = 120\ \mathrm{dB\ SPL}$ (`0 dBFS` hard clipping) and `10% THD` mechanical overload. The resulting odd harmonics collapse linear AEC echo return loss enhancement (ERLE) from above $20\ \mathrm{dB}$ down below $6\ \mathrm{dB}$.

![Figure 221: MEMS microphone SPL-to-dBFS level budget and pre-chain clipping gate flow](../figures_en/fig221_mems_level_budget_flow.png)

Figure 221 combines the six-stage MEMS capture chain with the level-budget ruler calculated above. Stages `01–06` trace acoustic pressure through $\Sigma\Delta$ modulation and CIC decimation into 24-bit PCM, while the lower bar marks the linear operating window from `29 dB EIN` (`-91 dBFS`) to the `120 dB AOP` (`0 dBFS`) clipping gate.

<a name="sec-1-1-7"></a>

#### 1.1.7 Datasheet dB(A) SNR Ratings, 1/f³ Differential Self-Noise, and the Speech Band [★★ Advanced]

> **Reading Guide**: On a first pass, skip ahead to [§1.2](#sec-1-2) for human binaural physics. Return here when choosing MEMS capsules or budgeting low-frequency self-noise on compact differential arrays.

MEMS datasheets usually quote a single number such as $\mathrm{SNR}=65\ \mathrm{dB(A)}$. Its denominator multiplies the self-noise power spectral density by the IEC 61672-1 **A-weighting** curve before integrating across $20\ \mathrm{Hz}\text{--}20\ \mathrm{kHz}$. Referenced to $0\ \mathrm{dB}$ at $1\ \mathrm{kHz}$, A-weighting mirrors quiet human hearing and cuts low frequencies heavily:

| Frequency $f$ | Relative A-Weighting $A(f)$ | Linear Power Weight $g_{\mathrm{A}}^2(f)$ | Share of Self-Noise Power Counted |
|---|---|---|---|
| $50\ \mathrm{Hz}$ | $-30.27\ \mathrm{dB}$ | $0.000939$ | $\approx 0.094\%$ |
| $100\ \mathrm{Hz}$ | $-19.14\ \mathrm{dB}$ | $0.012182$ | $\approx 1.22\%$ |
| $200\ \mathrm{Hz}$ | $-10.85\ \mathrm{dB}$ | $0.082298$ | $\approx 8.23\%$ |
| $500\ \mathrm{Hz}$ | $-3.25\ \mathrm{dB}$ | $0.473405$ | $\approx 47.3\%$ |
| $1000\ \mathrm{Hz}$ | $0.00\ \mathrm{dB}$ | $1.000000$ | $100\%$ (reference) |
| $2500\ \mathrm{Hz}$ | $+1.27\ \mathrm{dB}$ | $1.339883$ | $\approx 134\%$ |

The continuous IEC 61672-1 A-weighting function $R_A(f)$ and the output noise integral of a MEMS capsule with $1/f$ flicker noise ($S_v(f) = S_0(1+f_c/f)$, corner $f_c \approx 100\text{--}300\ \mathrm{Hz}$) after first-order differential equalization ($|H_{\mathrm{eq}}(f)|^2 \approx C_0/f^2$) are:

$$
\begin{aligned}
R_A(f) &= \frac{12194^2 f^4}{(f^2 + 20.6^2)\sqrt{(f^2 + 107.7^2)(f^2 + 737.9^2)}(f^2 + 12194^2)}, &
A(f) &= 20\log_{10}\frac{R_A(f)}{R_A(1000)}, \\
P_{n,\mathrm{out}} &= \int_{f_{\min}}^{f_{\max}} S_0\left(1 + \frac{f_c}{f}\right)\frac{C_0}{f^2}\,\mathrm{d}f
= S_0 C_0\left[\frac{1}{f_{\min}} - \frac{1}{f_{\max}} + \frac{f_c}{2}\left(\frac{1}{f_{\min}^2} - \frac{1}{f_{\max}^2}\right)\right].
\end{aligned} \tag{1-9}
$$

Because the integrand contains $f_c/f^3$, halving the lower cutoff $f_{\min}$ quadruples ($+6\ \mathrm{dB}$) the integrated flicker noise power. Figure 134 plots the Long-Term Average Speech Spectrum (LTASS), MEMS self-noise spectra, and A-weighting together to expose this blind spot (click [open Figure 134 full resolution](../figures_en/fig134_speech_band_mems_aweight.png)):

![Figure 134: Human speech band, MEMS self-noise spectrum, and A-weighting low-frequency blind spot](../figures_en/fig134_speech_band_mems_aweight.png)

Compare both panels of Figure 134. In panel `(a)`, the blue LTASS curve marks voiced pitch $F_0$ ($85\text{--}255\ \mathrm{Hz}$), vowel formants ($0.3\text{--}3.4\ \mathrm{kHz}$), and unvoiced fricatives ($4\text{--}8\ \mathrm{kHz}$) while rolling off below $80\ \mathrm{Hz}$. The red unweighted MEMS noise rises at low frequencies from $1/f$ flicker and back-cavity thermal noise ([Kim and Hall, 2014](https://doi.org/10.1121/1.4871181)), yet green dashed A-weighting hides it. Panel `(b)` shows the exact attenuation: $-19.1\ \mathrm{dB}$ at $100\ \mathrm{Hz}$ ($1.2\%$ power) and $-30.3\ \mathrm{dB}$ at $50\ \mathrm{Hz}$.

For single-mic playback, A-weighting roughly tracks perceived hiss. Inside a compact differential array, however, Eq. (1-9) boosts low frequencies sharply and amplifies hidden $1/f$ noise. In [E01-11](#e01-11), `Mic B` beats `Mic A` by $+1.91\ \mathrm{dB(A)}$ on the datasheet, yet runs $+5.02\ \mathrm{dB}$ noisier across $100\text{--}4000\ \mathrm{Hz}$ on a $1\ \mathrm{cm}$ endfire differential array—nearly a $7\ \mathrm{dB}$ reversal. Always request unweighted self-noise PSD curves from vendors, and match sampling rate to task bandwidth: $8\ \mathrm{kHz}$ for narrowband telephony (to $4\ \mathrm{kHz}$), **$16\ \mathrm{kHz}$** for speech recognition and most examples here (to $8\ \mathrm{kHz}$), and $48\ \mathrm{kHz}$ for conferencing and spatial audio.

<a name="sec-1-2"></a>

### 1.2 Human Binaural Acoustic Physics and Multi-Scenario Engineering Routing

Before designing machine arrays, look at nature's evolved two-channel receiver: human ears. Acoustically, our ears are two sensors on opposite sides of a $\approx 17.5\ \mathrm{cm}$ rigid spherical head behind asymmetric outer-ear waveguides (the pinnae). Figure 185 captures how low and high frequencies share the workload (click [open Figure 185 full resolution](../figures_en/fig185_binaural_itd_ild_head.png)):

![Figure 185: Human 17 cm binaural division of labor: low-frequency ITD vs. high-frequency head-shadow ILD](../figures_en/fig185_binaural_itd_ild_head.png)

Compare both panels of Figure 185. In `(a)`, sound from $+45^\circ$ front-right hits the right ear first. Low-frequency waves are far longer than the $17.5\ \mathrm{cm}$ head, wrapping smoothly around the forehead to create a $\approx 0.37\ \mathrm{ms}$ **Interaural Time Difference (ITD)**. Short high-frequency waves cast an acoustic shadow over the left ear, creating an **Interaural Level Difference (ILD)**. Panel `(b)` maps this crossover around $1.5\ \mathrm{kHz}$—Lord Rayleigh's classic 1907 **Duplex Theory**.

Figure 1 now lays out the geometric diffraction path, quantitative ITD curves, and outer-ear spectral bands in full (click [open Figure 1 full resolution](../figures_en/fig01_binaural.png)):

![Figure 1 Localization cues in human binaural hearing](../figures_en/fig01_binaural.png)

Read Figure 1 from `(a) → (b) → (c)`. Panel `(a)` splits the extra path for $+30^\circ$ incidence into straight orange segment $a\sin\theta$ and purple creeping arc $a\theta$. Panel `(b)` compares rigid-sphere diffraction ($a=8.75\ \mathrm{cm}$, solid blue, peaking at $\approx 656\ \mu\mathrm{s}$ at $90^\circ$) against free-field points (dashed orange, $\approx 510\ \mu\mathrm{s}$); near $0^\circ$, each $1^\circ$ shifts ITD by $\approx 9\ \mu\mathrm{s}$. Panel `(c)` marks fine-structure ITD, head-shadow ILD, envelope ITD, and $5\text{--}12\ \mathrm{kHz}$ pinna notches across $100\ \mathrm{Hz}\text{--}16\ \mathrm{kHz}$.

<a name="sec-1-2-1"></a>

#### 1.2.1 Interaural Time Difference and the Kuhn Rigid-Sphere Diffraction Derivation

Following Figure 1(a), define straight ahead ($+y$) as $\theta=0^\circ$ with clockwise rightward angles positive. Define **ITD** as left-minus-right arrival time $\tau = t_L - t_R$. Right-side sources ($\theta>0^\circ$) strike the right ear first and yield $\tau>0$; left-side sources yield $\tau<0$.

**1. Kuhn low-frequency rigid-sphere diffraction derivation ($\kappa a \ll 1$)**

Below $\approx 500\ \mathrm{Hz}$, head circumference $2\pi a \approx 55\ \mathrm{cm}$ is much smaller than the wavelength, so geometric rays break down and wave diffraction governs the field. Place a rigid sphere of radius $a$ in a unit plane wave $p_{\mathrm{inc}} = e^{\mathrm{j}\kappa r\cos\psi}$, where $\psi$ is the angle between the ear radius vector and arrival direction $\vec u$ (horizontal ears give $\cos\psi_R = +\sin\theta$ and $\cos\psi_L = -\sin\theta$). Expanding incident and scattered waves in spherical harmonics, enforcing zero normal velocity $\left.\frac{\partial(p_{\mathrm{inc}}+p_{\mathrm{scat}})}{\partial r}\right|_{r=a}=0$, and applying the spherical Bessel–Hankel Wronskian $j_l(x)h_l^{(2)\prime}(x) - j_l'(x)h_l^{(2)}(x) = -\mathrm{j}/x^2$ gives the total surface pressure:

$$
p(a,\psi) = \frac{1}{(\kappa a)^2}\sum_{l=0}^{\infty}\frac{\mathrm{j}^{l-1}(2l+1)P_l(\cos\psi)}{h_l^{(2)\prime}(\kappa a)}.
$$

In the low-frequency limit $\kappa a \ll 1$, retain only the monopole ($l=0$) and dipole ($l=1$) terms. From $h_0^{(2)}(x) = \frac{\mathrm{j}}{x}e^{-\mathrm{j}x}$ we get $h_0^{(2)\prime}(x)\approx -\frac{\mathrm{j}}{x^2}$, so the $l=0$ term equals $+1$. From $h_1^{(2)}(x) = -\bigl(\frac{1}{x}-\frac{\mathrm{j}}{x^2}\bigr)e^{-\mathrm{j}x}$ we get $h_1^{(2)\prime}(x)\approx -\frac{2\mathrm{j}}{x^3}$, so the $l=1$ term equals $\frac{3\cos\psi}{x^2(-2\mathrm{j}/x^3)} = +\mathrm{j}\frac{3}{2}\kappa a\cos\psi$. Hence $p(a,\psi) \approx 1 + \mathrm{j}\frac{3}{2}\kappa a\cos\psi \approx \exp\!\left(\mathrm{j}\frac{3}{2}\kappa a\cos\psi\right)$. The right-minus-left phase lead is $\Delta\phi_{\mathrm{LF}} = 3\kappa a\sin\theta$, and dividing by $2\pi f = \kappa c$ yields **Kuhn's low-frequency ITD formula** (Kuhn, 1977):

$$
\tau_{\mathrm{ITD,LF}}(\theta) = \frac{\Delta\phi_{\mathrm{LF}}}{2\pi f} = \frac{3a}{c}\sin\theta. \tag{1-10}
$$

Relative to two free-field points ($\frac{2a}{c}\sin\theta$), dipole scattering around the rigid head magnifies the effective acoustic head diameter by **$1.5\times$**.

**2. Woodworth high-frequency ray model and free-field limit ($\kappa a \gg 1$)**

At high frequencies ($f > 2\ \mathrm{kHz}$), wave propagation converges to rays creeping around the sphere (Woodworth, 1938). On Figure 1(a), after striking right ear $R=(a,0)$, the wavefront travels straight distance $\overrightarrow{OR}\cdot\vec u = a\sin\theta$ to grazing point $T$, then hugs arc $a\theta$ around central angle $\angle TOL=\theta$ to left ear $L$. Dividing by sound speed $c$ yields **Woodworth's high-frequency ITD formula** ($-\pi/2\le\theta\le\pi/2$):

$$
\tau_{\mathrm{sphere}}(\theta) = \frac{a}{c}\bigl(\theta+\sin\theta\bigr). \tag{1-11}
$$

For rear sources, front–back symmetry folds any angle onto the front hemisphere via $\theta_{\mathrm f}=\arcsin(\sin\theta)$ before evaluating Eq. (1-11); keep $a$ in meters, $c$ in $\mathrm{m/s}$, and standalone $\theta$ in radians. Removing the head leaves two unobstructed free-field mics separated by $d=2a=17.5\ \mathrm{cm}$, flattening arc $a\theta$ back into straight projection $a\sin\theta$:

$$
\tau_{\mathrm{free}}(\theta) = \frac{2a}{c}\sin\theta. \tag{1-12}
$$

**3. Transition-band ($\kappa a \approx 1$) numerical check and failure boundaries**

With adult head radius $a = 8.75\ \mathrm{cm}$ ($0.0875\ \mathrm{m}$) and $c = 343\ \mathrm{m/s}$, setting $\kappa a = 1$ gives the crossover frequency $f_0 = \frac{c}{2\pi a} \approx 624\ \mathrm{Hz}$, right in the heart of the $500\ \mathrm{Hz}\text{--}2\ \mathrm{kHz}$ dispersion zone. Comparing all three models across azimuth shows the magnitude of head diffraction:

| Source Azimuth $\theta$ | Kuhn Low-Freq Eq. (1-10) | Woodworth High-Freq Eq. (1-11) | Free-Field Eq. (1-12) | Physical Interpretation |
|---|---:|---:|---:|---|
| $1^\circ$ (near midline) | `13.36 μs` | `8.90 μs` | `8.90 μs` | High-frequency and free-field merge ($\approx 9\ \mu\mathrm{s}$ in Fig. 1(b)); low frequency stays $1.5\times$ larger |
| $60^\circ$ (front-right) | `662.8 μs` | `488.1 μs` | `441.9 μs` | `175 μs` ($\approx 26\%$) dispersion drop from low to high frequency; compare measured KU100 `505 μs` below |
| $90^\circ$ (due right) | `765.3 μs` | `655.8 μs` | `510.2 μs` | Rigid-head diffraction adds `146--255 μs` over free space (see [Ch. 3 E03-17](03_array-geometry.md#e03-17)) |

![Figure 263: Kuhn 1977 rigid-sphere ITD frequency dispersion vs. Woodworth classical model](../figures_en/fig263_kuhn_woodworth_itd_dispersion.png)

Figure 263 is independently redrawn after Kuhn (1977) using the exact rigid-sphere spherical-harmonic scattering series. Panel `(a)` tracks normalized phase-delay ITD dropping from the low-frequency `3.0` limit toward `2.0` across the $\kappa a \approx 1$ ($624\ \mathrm{Hz}$) crossover, while `(b)` compares full azimuth curves and highlights the `663 → 488 μs` dispersion drop at $60^\circ$.

**Failure boundaries**: Eqs. (1-10) and (1-11) assume far-field plane waves and a smooth sphere. Inside near-field range ($r < 0.5\ \mathrm{m}$), spherical wavefront curvature alters ITD and creates substantial low-frequency ILD via path-length ratio $(r_L/r_R)$; torso reflections and pinna geometry also perturb phase above $1\ \mathrm{kHz}$.

<a name="sec-1-2-2"></a>

#### 1.2.2 Level Differences, Fine Structure, Phase Wrapping, and Real Binaural Clinic

**Interaural Level Difference (ILD)** measures the sound-pressure-level gap between the ears, driven in the far field mainly by mid-to-high-frequency head shadowing. Throughout this book we define **right minus left** ($\mathrm{ILD}=L_R-L_L$). A right-side source ($\theta>0^\circ$) then gives positive $\mathrm{ITD}$, positive $\mathrm{ILD}$, and positive right-minus-left phase $\mathrm{IPD}(f)=2\pi f\,\mathrm{ITD}$. Crossing into [Chapter 2 §2.1.1](02_basics-signal-model.md#sec-2-1-1), referencing the left mic (Mic 1) gives right-mic delay $\tau_{21}=t_2-t_1=-\mathrm{ITD}<0$ (Mic 2 arrives earlier).

Applying Duplex Theory requires separating two time scales. **Fine structure** is the rapid cycle-by-cycle vibration of a guitar string, whereas **envelope** is the slower strumming rhythm. Controlled listening tests ([Brughera et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3663869/); [Bernstein and Trahiotis, 2003](https://doi.org/10.1121/1.1570431)) confirm that human pure-tone fine-structure ITD stops near $1.4\ \mathrm{kHz}$ (auditory nerves lose cycle phase-locking above $1.45\ \mathrm{kHz}$), yet slow envelope delays remain audible on $4\ \mathrm{kHz}$ carriers. Close-range sources also produce noticeable low-frequency ILDs.

**Real Binaural Clinic (v3 · G02 · Measured HRIR Render · Tier-B Physical Response · Headphones Required)**

The four 16 kHz stereo clips below are **Tier-B measured HRIR renders**: dry English male speech from LibriSpeech `test-clean` (`CC-BY-4.0`) convolved with anechoic measured Neumann KU100 dummy-head HRIRs from [SADIE II](https://doi.org/10.5281/zenodo.12542676) (Subject D2, azimuth $60^\circ$, elevation $0^\circ$, `Apache-2.0`), then split into timing and level cues. All four clips run `4.00 s` at shared export gain `6.33` (attribution in the [Real-Audio Clinic v3 notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

| Binaural Stereo Clip (G02 · Measured HRIR Render · Headphones) | Measured ITD (Right Leads) | Measured ILD (R − L) | Audible Spatial Phenomenon & Physical Contrast |
|---|---:|---:|---|
| 1. [ITD Only (Right Ear Leads)](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav) | **`+0.505 ms`** | `0.00 dB` | Equal loudness at both ears; half-millisecond measured lead shifts the voice right |
| 2. [ILD Only (Measured Head Shadow)](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav) | `0.000 ms` | **`+4.43 dB`** | Zero time lag; measured KU100 shadowing makes right-ear consonants louder |
| 3. [ITD + ILD Synergy (Full 60° HRIR)](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav) | **`+0.505 ms`** | **`+4.42 dB`** | Full measured HRIR aligns time and level cues, externalizing the voice cleanly at $60^\circ$ right |
| 4. [Cue Conflict (Right ITD vs. Left ILD)](../assets/real_audio_clinic_v3/audio/g02_conflict.wav) | **`+0.505 ms`** | **`-4.43 dB`** | Low-frequency timing pulls right while high-frequency head shadow pulls left, splitting the intracranial image |

Inspect the four waveform and spectrogram plots below and compare with our §1.2.1 calculation: the measured KU100 broadband ITD of **`0.505 ms`** (`8.08` samples at 16 kHz) falls squarely between Woodworth's high-frequency limit (`0.488 ms`) and Kuhn's low-frequency limit (`0.663 ms`), confirming frequency-dependent diffraction around the rigid head.

![G02 ITD Only Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g02_itd_only.webp)

![G02 ILD Only Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g02_ild_only.webp)

![G02 ITD + ILD Synergy Full KU100 HRIR Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g02_synergy_right.webp)

![G02 ITD vs ILD Cue Conflict Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g02_conflict.webp)

> **Controlled Numerical Reference (Legacy Female G02)**: To hear the same $60^\circ$ KU100 cue isolation on a female voice, compare the legacy set—[ITD only](../assets/real_audio_clinic/audio/g02_itd_only.wav), [ILD only](../assets/real_audio_clinic/audio/g02_ild_only.wav), [synergy](../assets/real_audio_clinic/audio/g02_synergy_right.wav), and [conflict](../assets/real_audio_clinic/audio/g02_conflict.wav) (see the [legacy notice](../assets/real_audio_clinic/NOTICE.txt)).

**Machine arrays have no $1.4\ \mathrm{kHz}$ neural cutoff, yet hit periodic phase wrapping (spatial aliasing) at high frequencies.** Consider a steady $f=2\ \mathrm{kHz}$ tone with period $T=500\ \mu\mathrm{s}$ on a $17.5\ \mathrm{cm}$ free-field pair (physical delay range $[-510,+510]\ \mu\mathrm{s}$). Compare **$\tau_1=+450\ \mu\mathrm{s}$ (far right) against $\tau_2=-50\ \mu\mathrm{s}$ (slight left)**. Both lie inside the legal range yet differ by one full $500\ \mu\mathrm{s}$ period, giving phases $+324^\circ$ and $-36^\circ$—identical modulo $360^\circ$. Single-frequency phase cannot tell left from right. Adding a $1\ \mathrm{kHz}$ component ($+162^\circ$ vs. $-18^\circ$), tightening spacing, or using non-uniform placement resolves the ambiguity ([Chapter 3 §3.2](03_array-geometry.md#sec-3-2)).

<a name="sec-1-2-3"></a>

#### 1.2.3 Spectral Notches and HRTF Decomposition (CTF, DTF, and Minimum Phase)

Left–right ITD and ILD alone leave a **cone of confusion** at every lateral angle. Every bearing around a cone coaxial with the interaural axis yields the exact same ITD and nearly identical ILD, blurring front, overhead, and rear directions.

Humans resolve front–back and elevation ambiguity using pinna folds and shoulder reflections. Whenever a reflection travels half a wavelength farther than direct sound ($\Delta l=\lambda/2$), destructive interference carves a sharp **spectral notch** across $6\text{--}10\ \mathrm{kHz}$ whose center frequency shifts systematically with elevation (Figure 91; click [open full resolution](../figures_en/fig91_cone_of_confusion_pinna.png)):

![Figure 91: Binaural cone of confusion and pinna spectral elevation cues](../figures_en/fig91_cone_of_confusion_pinna.png)

In Figure 91(a), points `A (front)`, `B (above)`, and `C (back)` lie on one iso-ITD cone and need head motion or spectral cues to separate. In Figure 91(b), raising elevation from $-30^\circ$ to $+30^\circ$ pushes the pinna notch upward from $\approx 6.2\ \mathrm{kHz}$ to $10.2\ \mathrm{kHz}$.

**1. HRTF free-field normalization and CTF/DTF decomposition**

Acoustics packages head, torso, and pinna diffraction into the **Head-Related Transfer Function (HRTF)**: the ear-canal response $P_{L/R}(f,\theta,\phi)$ divided by the free-field head-center response $P_{\mathrm{ref}}(f)$ with the listener absent. Even after removing loudspeaker coloration, every direction still shares direction-independent ear-canal resonance and probe coloration. Averaging log magnitudes across all $Q$ measured directions isolates the **Common Transfer Function (CTF)** and leaves the pure **Directional Transfer Function (DTF)** (review in [Middlebrooks and Green, 1991](https://doi.org/10.1146/annurev.ps.42.020191.001031)):

$$
\begin{aligned}
H_{L/R}(f,\theta,\phi) &= \frac{P_{L/R}(f,\theta,\phi)}{P_{\mathrm{ref}}(f)}, \\
\ln\left|H_{\mathrm{CTF},L/R}(f)\right| &= \frac{1}{Q}\sum_{q=1}^{Q}\ln\left|H_{L/R}(f,\theta_q,\phi_q)\right|, \\
H_{\mathrm{DTF},L/R}(f,\theta,\phi) &= \frac{H_{L/R}(f,\theta,\phi)}{H_{\mathrm{CTF},L/R}(f)}.
\end{aligned} \tag{1-13}
$$

Factoring out $H_{\mathrm{CTF}}$ prevents double ear-canal coloration when rendering spatial audio over headphones.

**2. Minimum-phase plus pure-delay decomposition and pinna comb notches**

Every causal stable HRIR splits into a **minimum-phase component** (carrying full magnitude, ILD, and pinna notches) and an **all-pass pure delay** (carrying broadband ITD). The minimum-phase angle is uniquely determined by the **Hilbert transform** $\mathcal{H}\{\cdot\}$ of the log magnitude (computed via causal real-cepstrum windowing). Modeling a primary pinna bounce of amplitude $\alpha \in (-1,1)$ and extra path $\Delta l$ as $H_{\mathrm{pinna}}(f) = 1 + \alpha e^{-\mathrm{j}2\pi f\Delta l/c}$ yields notch depth $20\log_{10}(1-\alpha)$ for $\alpha>0$ at odd half-wavelengths:

$$
\begin{aligned}
H_{L/R}(f,\theta,\phi) &\approx H_{\min,L/R}(f,\theta,\phi)\,e^{-\mathrm{j}2\pi f\,\tau_{L/R}(\theta,\phi)}, \\
\angle H_{\min,L/R}(f) &= -\mathcal{H}\!\left\{\ln\left|H_{L/R}(f)\right|\right\}, \qquad
\mathrm{ITD}(\theta,\phi) = \tau_L(\theta,\phi) - \tau_R(\theta,\phi), \\
f_m &= \frac{(2m+1)c}{2\Delta l}\quad(m = 0,1,2,\dots).
\end{aligned} \tag{1-14}
$$

For extra path $\Delta l = 2.1\ \mathrm{cm}$ straight ahead, the primary notch ($m=0$) falls at $f_0 = 343/(2\times 0.021)\approx 8.17\ \mathrm{kHz}$; raising the source to $\Delta l = 1.7\ \mathrm{cm}$ shifts it to $10.09\ \mathrm{kHz}$, matching Figure 91(b). The signal-flow diagram below shows how Clinic G02 isolates minimum-phase magnitude from excess group delay:

```text
Measured HRIR_L/R --> Zero-Pad FFT --> ln max(|H|,eps) --> Causal Cepstrum
(SADIE II, 48 kHz)     H_L, H_R       (clamp log0)         w[0]=1, w=2..0
                                                                 |
  Binaural Render <-- Min-Phase H_min_L/R (ILD & pinna) <--------+
  (ITD/ILD/Split) <-- Excess H/H_min 16x XCorr (extract tau_L, tau_R)
```

![Figure 222: HRTF decomposition into CTF, DTF, and minimum-phase plus pure delay flow](../figures_en/fig222_hrtf_ctf_dtf_minphase_flow.png)

Figure 222 summarizes the two-stage HRTF decomposition and binaural synthesis workflow. Stage 1 factors out the direction-independent CTF to isolate directional DTF cues, and Stage 2 separates minimum-phase magnitude via log-magnitude Hilbert transform from pure fractional delay via excess-phase cross-correlation.

**Failure boundaries**: A single pure tone hides notch shape, so spectral cues require broadband content or bin-wise complex ratios to cancel unknown source spectra ([E01-10](#e01-10)). Near very deep pinna notches ($>20\ \mathrm{dB}$), real HRIRs can carry non-minimum-phase zeros outside the unit circle, making excess phase deviate slightly from a pure constant delay (coordinate conversions appear in [Chapter 3 §3.1.1](03_array-geometry.md#sec-3-1-1)).

<a name="sec-1-2-4"></a>

#### 1.2.4 Mapping Binaural Cues onto Machine Arrays and Five Real-World Scenarios

Indoors, wall echoes follow direct sound within milliseconds, yet listeners still localize the voice at the talker's mouth—the **precedence effect (Haas effect)** ([Wallach et al., 1949](https://doi.org/10.2307/1418275); [Brown et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310855/)). Psychoacoustics splits echo lag into three windows: **summing localization** below $1\ \mathrm{ms}$ (fused shifted image), **echo suppression** across $1\text{--}35\ \mathrm{ms}$ (bearing locks onto the earliest wavefront while reflections add spaciousness), and **distinct echo** above $50\ \mathrm{ms}$. Mapping five binaural phenomena onto machine arrays outlines the rest of this book:

| Binaural Phenomenon | Machine Microphone Array Counterpart | Chapters |
|---|---|---|
| Interaural Time Difference (ITD) | Pairwise TDOA estimation and direction inversion | [§4.2](04_doa-estimation.md#sec-4-2) |
| Head and pinna diffraction/shadowing | Cylindrical housings, bezels, and tabletops altering magnitude/phase | [§3.2](03_array-geometry.md#sec-3-2) |
| Head-Related Transfer Function (HRTF) | Unified coordinates and measured or modeled array manifolds | [§3.1.1](03_array-geometry.md#sec-3-1-1), [§14.5](14_spatial-wearable-arrays.md#sec-14-5) |
| Precedence effect on early reflections | Separating direct/early paths from late tails via guard delay $\Delta$ | [§2.4](02_basics-signal-model.md#sec-2-4), [§7.1](07_wpe-dereverberation.md#sec-7-1) |
| Cocktail party effect | Combining adaptive beamforming with time-frequency separation | Ch. 5, [§8.1](08_speech-separation.md#sec-8-1), Ch. 15 |

Real products impose sharply different SNR, reverberation, geometry, and latency budgets. The scenario routing table below summarizes five representative industrial targets so you can navigate subsequent chapters with clear engineering constraints:

| Real-World Scenario | Typical Input SNR | Typical $T_{60}$ | Common Array & Channels | Algorithmic Latency Budget | Primary Physical & Engineering Bottlenecks | Key Downstream Chapters |
|---|---|---|---|---|---|---|
| **Smart Speaker Wake-Word** | `-5 to +15 dB` (plus strong playback) | `0.3--0.8 s` | 4–6 mic circular (`6--9 cm` dia.) | `30--100 ms` | Strong local loudspeaker echo (SER down to `-20 dB`), $360^\circ$ coverage, barge-in | Ch. 4, 5, 6, 7, 10 |
| **Conference-Room Table** | `0 to +15 dB` | `0.4--1.2 s` | 6–16 mic linear/circular or distributed nodes | `50--200 ms` (relaxed offline) | Long reverberation, natural overlapping talkers, inter-device clock drift | Ch. 5, 7, 8, 13, 15 |
| **In-Cabin Automotive** | `-10 to +10 dB` | `0.05--0.15 s` | 2–8 mic headliner/zone array | `15--40 ms` | Correlated low-frequency road/wind noise, multi-zone crosstalk, vibration, echo | Ch. 3, 5, 6, 10, 11 |
| **AR Glasses & TWS Wearables** | `-5 to +15 dB` | `0.2--0.7 s` | 2–5 compact mics + bone/in-ear mic | **`4--12 ms`** (hearing/transparency limit) | $1/f^3$ low-frequency self-noise, wind, open-canal comb delay, binaural cue collapse | Ch. 3, 5, 10, 14 |
| **Embodied Humanoid Robots** | **`-25 to 0 dB`** | `0.3--1.0 s` | 4–12 mic head/torso conformal array | `20--50 ms` | Nonstationary motor/fan ego-noise at close range, head rotation, chassis diffraction | Ch. 3, 4, 5, 9, 10, 11 |

Finally, confirm whether output feeds a recognizer or human ears. Speech recognizers normally take one mono channel. Hearing aids and smart glasses must output left and right binaural streams, or feeding one mono beam to both ears collapses all interaural cues to zero (cue-preserving binaural beamforming appears in [Chapter 5 §5.5](05_beamforming.md#sec-5-5) and [Chapter 14 §14.5](14_spatial-wearable-arrays.md#sec-14-5)). Next, Chapter 2 converts propagation delays into our book-wide mathematical signal model.

<a name="sec-1-3"></a>

### 1.3 Chapter Exercises

Exercises `E01-01`–`E01-03` run via the [cross-chapter spatial exercise script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), and `E01-04`–`E01-11` run via the [Chapter 1 companion experiment script](../codes/chapters/ch01/chapter01_experiments.py). Both run offline from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

> **Scope & Reproduction Note**: Companion synthetic WAVs below (shared gain `1`) serve strictly as **controlled numerical verification references** to isolate single-variable delay, pure digital ILD/ITD scaling, and two-tap FIR spectral tilt. Use opening Clinic G01 and §1.2.2 Clinic G02 for real physical listening; full parameters live in the [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

All 11 exercises split into two tiers below. Complete the core tier first, then revisit the advanced problems at their linked chapters:

| Exercise Tier | IDs | Prerequisite & Role |
|---|---|---|
| **Core & Foundations** | `E01-01`–`E01-09` | Needs only [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1); ready for hand calculation and code check right after Chapter 1 |
| **★★ Advanced & Cross-Chapter** | `E01-10`, `E01-11` | `E01-10` (two-tap FIR spectral cues) uses [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2-2) complex phasors; `E01-11` (MEMS dBA trap and $1/f^3$ differential budget) is best revisited after [Chapter 3 Example 3-3](03_array-geometry.md#sec-3-2-2) and [Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1) |

<a id="e01-01"></a>

#### E01-01: Four Microphones Do Not Automatically Yield 6 dB

Target speech is equal-amplitude aligned across four channels. Four zero-mean noises each have unit variance $\mathbb{E}[v_m^2]=1$ and uniform pairwise correlation $\rho$ across distinct channels ($\mathbb{E}[v_m v_\ell]=\rho$ for $m\ne\ell$). Under four-channel equal averaging, compute output noise power and SNR gain over one mic at $\rho=0$, $0.5$, and $1$, and explain why identical noise across all four channels cannot be averaged away.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-01">
<summary>Hint and Full Solution (Vol. 3 · E01-01)</summary>

- **Starting hint**: Expand the equal-average noise variance via Eq. (1-5) into $4$ diagonal variance terms and $12$ pairwise covariance terms to obtain $(1+3\rho)/4$, then evaluate noise power and SNR gain at $\rho=0, 0.5, 1$.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-01](../solutions_en/exercises/ch01.md#e01-01)
</details>

<a id="e01-02"></a>

#### E01-02: Is a Quieter Sound Necessarily Cleaner?

Multiply length-4 sequence $[0,1,0,-1]$ uniformly by scale factor $0.5$. Compute the mean-square power ratio and level change (dB). If both target speech and noise inside a noisy recording are multiplied by $0.5$, does SNR improve?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-02">
<summary>Hint and Full Solution (Vol. 3 · E01-02)</summary>

- **Starting hint**: Compute mean-square powers before and after scaling via Eq. (1-1) and convert the ratio with $10\log_{10}$, then check how the common factor $0.5^2$ cancels in Eq. (1-2).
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

- **Starting hint**: Compute the phase shift $2\pi f\Delta t$ of a one-sample offset across frequency, then evaluate how the constructive factor $\cos(\pi f\Delta t)$ rolls off at high frequency.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-05](../solutions_en/exercises/ch01.md#e01-05)
</details>

<a id="e01-06"></a>

#### E01-06: With a Head vs. Without a Head—How Much Does ITD Change?

Using Woodworth spherical-head Eq. (1-11) and free-field two-point Eq. (1-12) (and contrasting with Kuhn low-frequency Eq. (1-10)) with $a=0.0875\ \mathrm{m}$ ($2a=0.175\ \mathrm{m}$) and $c=343\ \mathrm{m/s}$, compute theoretical ITDs at $0^\circ$, $1^\circ$, $30^\circ$, and $90^\circ$. State the sign rule for negative left-side angles, and convert the $90^\circ$ spherical-head maximum delay into sample periods at $16\ \mathrm{kHz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-06">
<summary>Hint and Full Solution (Vol. 3 · E01-06)</summary>

- **Starting hint**: Convert each azimuth to radians before comparing Woodworth spherical-head Eq. (1-11) with free-field Eq. (1-12) and Kuhn Eq. (1-10), then multiply the $90^\circ$ lag by $16\ \mathrm{kHz}$ to obtain sample intervals.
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

Under our right-minus-left convention over a shared window and scale, right RMS amplitude is $A_R = 0.4$ and left RMS amplitude is $A_L = 0.2$. Compute ILD from both amplitude and power ratios. Re-evaluate ILD after scaling both channels by $0.5$ vs. scaling only the right channel by $0.5$. Finally, check five controlled numerical reference stereo WAVs below to test whether earlier right-ear arrival and louder right-ear level must co-occur.

Controlled numerical verification reference (bundled synthetic PCM; listen in this order):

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

Controlled numerical verification reference (bundled synthetic PCM; listen in this order):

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

> **[★★ Advanced]**: Connects the A-weighting table of [§1.1.7](#sec-1-1-7) to compact differential equalization. Revisit after [Chapter 3 Example 3-3](03_array-geometry.md#sec-3-2-2) and [Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1).

Hardware selection often hits a reversal where a MEMS capsule with higher datasheet $\mathrm{dB(A)}$ SNR runs noisier on a compact array. Reference code lives in `iec61672_a_weighting` and `differential_1f_noise_budget` inside the [spatial-coherence and A-weighting core module](../codes/chapters/ch01/core/spatial_coherence_and_dba.py).

Suppose `Mic A` has flat unweighted self-noise PSD $S_A(f) = S_0$. `Mic B` halves high-frequency thermal noise but adds $1/f$ flicker noise with corner $f_{\mathrm{c}} = 1000\ \mathrm{Hz}$, giving $S_B(f) = 0.5\,S_0(1 + 1000/f)$. Complete three tasks:

1. Evaluate the unweighted self-noise ratio at $100\ \mathrm{Hz}$.
2. Compute the A-weighted total self-noise ratio over the $[50, 8000]\ \mathrm{Hz}$ wideband grid ($10\ \mathrm{Hz}$ step, $796$ bins) and compare against the full IEC 61672-1 band $[20, 20000]\ \mathrm{Hz}$.
3. Mount two identical sensors into a $d = 1\ \mathrm{cm}$ endfire first-order differential array ($c = 343\ \mathrm{m/s}$). Derive the distortionless-equalized output self-noise PSD, and compare `Mic B` vs. `Mic A` across $[100, 4000]\ \mathrm{Hz}$ under continuous asymptotic integration vs. $10\ \mathrm{Hz}$ discrete summation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch01.md#e01-11">
<summary>Hint and Full Solution (Vol. 3 · E01-11)</summary>

- **Starting hint**: Integrate both self-noise PSDs with IEC 61672-1 A-weighting from Eq. (1-9) first, then multiply by the first-order differential equalizer's $1/f^2$ low-frequency power boost (turning $1/f$ flicker into $1/f^3$) to compare speech-band noise totals.
- **Full derivation and check**: See [solutions_en/exercises/ch01.md#e01-11](../solutions_en/exercises/ch01.md#e01-11)
</details>

---

> 📄 Page Info: 7 numbered figures + 7 clinic waveform/spectrogram plots | [Back to Overview](00_overview.md)
