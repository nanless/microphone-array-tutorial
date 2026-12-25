🌐 [简体中文](../chapters/01_problem-definition.md) ｜ **English**

> Chapter 1 · [Overview](00_overview.md) | Previous: [Chapter 0](00_math-foundations.md) | Next: [Chapter 2](02_basics-signal-model.md) · Math prerequisite: [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1)

---

## 1. Starting from an Everyday Scenario: Problem Definition

Starting from far-field voice interaction in a living room, this chapter first clarifies what enters and leaves sound source localization, beamforming, and source tracking, then builds clear intuition for power, decibels, Signal-to-Noise Ratio (SNR), and microphone physics. Next, we calculate by hand why aligning and averaging multiple microphones reduces independent sensor noise—and why misaligned delays, correlated noise, or opposing weights can weaken target speech or amplify self-noise instead. Finally, we examine human binaural timing, level, and outer-ear spectral cues to see how far machine arrays follow the same physics and where their engineering boundaries diverge.

After completing this chapter, you will be able to tell apart volume scaling, average signal power, and Signal-to-Noise Ratio (SNR) using plain arithmetic, and compare omnidirectional silicon mics against directional mics while reading digital levels (dBFS) and overload ceilings (AOP) off one sound-pressure ruler. You will also be able to derive why averaging four mics cuts independent noise by $6\ \mathrm{dB}$, compare three array-gain yardsticks, see why A-weighted ($\mathrm{dB(A)}$) datasheet ratings hide low-frequency circuit noise, and separate geometric ear-delay formulas from human hearing limits.

<a name="sec-1-1"></a>

### 1.1 Task Definitions and Ideal Array Gains

<a name="sec-1-1-1"></a>

#### 1.1.1 The Distant-Speech Problem in a Living Room

Imagine sitting on your living-room sofa and asking a smart speaker 3 meters away, *"What's the weather like today?"* On a handheld phone call, your lips sit just centimeters from the microphone, so direct speech dominates ambient noise. At 3 meters, direct speech drops substantially en route, forcing the smart speaker to handle five distinct acoustic challenges at once:

1. **Ambient background noise**: Air-conditioner airflow, street traffic outside the window, or refrigerator hum entering continuously from all directions.
2. **Room reverberation**: Each syllable bounces off walls, floors, tabletops, and ceilings, arriving in staggered echoes whose late tail smears across the next syllable and blurs clarity.
3. **Off-axis competing talkers**: Family members talking nearby or a news anchor on television. Because these signals share the harmonic and formant structure of human speech, simply detecting "voice activity" cannot tell who addressed the device.
4. **Microphone self-noise**: Thermal diaphragm agitation and preamplifier circuit noise built into every sensor. Even inside an anechoic chamber, self-noise remains—and large opposing positive/negative array weights can amplify it sharply.
5. **Loudspeaker acoustic echo**: When the speaker is playing music, sound from its own driver couples directly and via room reflections back into its microphones—often 10 to 30 dB stronger than speech from 3 meters away. Unlike an external television, however, the device already possesses the exact digital playback stream as a known internal reference.

Figure 90 maps these five living-room disturbances directly onto the core front-end modules developed across this book (on narrow screens, click [open Figure 90 full resolution](../figures_en/fig90_cocktail_party_tasks.png)):

![Figure 90: Living-room far-field voice interaction scenario and five core front-end tasks](../figures_en/fig90_cocktail_party_tasks.png)

Tracing the numbered boxes in Figure 90 connects each disturbance directly to its dedicated chapter. Locating the direct-path talker and following motion correspond to Box ① **localization and tracking (Chapters 4 and 9)**; steering toward the target while suppressing ambient noise and off-axis speech correspond to Box ② **beamforming (Chapter 5)** and Box ④ **speech separation (Chapter 8)**. Trimming late wall-reflection tails corresponds to Box ③ **WPE dereverberation (Chapter 7)**, and canceling local loudspeaker leakage corresponds to Box ⑤ **Acoustic Echo Cancellation (Chapter 6)**. Sensor self-noise and hardware synchronization span array geometry (Chapter 3), real-time implementation (Chapter 10), and system selection (Chapter 11).

Confronted with this mixture, a single microphone records only scalar pressure at one spatial point, collapsing every direction irreversibly into one waveform. Humans converse comfortably at noisy gatherings largely because our two ears sit apart in space. Inspired by this, machines use **an array of synchronously sampled microphones** observing the sound field across distinct positions, so arrival times, attenuation, and scattering vary systematically with direction (whether a wavefront at 3 meters acts as a flat plane wave depends jointly on aperture and wavelength, quantified in [§2.2](02_basics-signal-model.md#sec-2-2)).

We stress **synchronous sampling** because spatial arrival-time cues are tiny. Sound travels in room-temperature air at roughly $343\ \mathrm{m/s}$, covering $2.14\ \mathrm{cm}$ in just $62.5\ \mu\mathrm{s}$—exactly 1 sample period at $16\ \mathrm{kHz}$. Only when all microphones share one sampling clock do sample offsets reflect true propagation differences; uncalibrated clock skew or buffer slips inject fake delays that bias direction estimates and can cancel high-frequency target speech upon summation (Exercise [E01-05](#e01-05) calculates how even a 1-sample offset penalizes high frequencies).

<a name="sec-1-1-2"></a>

#### 1.1.2 Three Spatial Processing Tasks

Given synchronized multichannel recordings, three connected yet distinct tasks focus on *spatial direction*:

| Task | Intuitive Analogy | Core Question Answered |
|---|---|---|
| **Sound Source Localization** | Closing your eyes and judging where someone is calling from | At what directional angle (or spatial coordinate) relative to the array is the source located? |
| **Beamforming** | Focusing auditory attention toward the target talker | How should multichannel signals be combined to preserve target-direction sound while suppressing off-axis interference? |
| **Source Tracking** | Turning your head smoothly to follow someone walking across the room | How is the target moving over time, and does our bearing estimate remain reliable across brief speech pauses or occlusions? |

Tracing a synchronized four-channel recording clarifies the exact inputs, outputs, and roles of each module:

- **Sound source localization** ingests synchronized multichannel audio, inspects inter-channel delays, phase differences, or spatial spectra, and outputs candidate angles (plus range in near-field or distributed arrays). Algorithms often attach a peak height or correlation score to rank candidates; note that this score measures phase-alignment agreement, *not* a calibrated probability that a source is present.
- **Beamforming** ingests multichannel audio, applies delay compensation and linear weights toward a designated direction (from localization/tracking or a fixed look direction), and outputs enhanced audio in which the target stands out over off-axis noise.
- **Source tracking** takes frame-by-frame bearing estimates and updates position and angular velocity through a motion model. Across brief speech pauses or single-frame reflection outliers, the tracker smooths the path, coasts short predictions, and keeps track identities straight when multiple talkers cross.

In practice, localization and tracking frequently supply real-time steering angles to a beamformer, yet their evaluation metrics should stay separate: localization is judged by angular error, beamforming by target fidelity and noise suppression, and tracking additionally by missed tracks and identity switches. A louder beamformer output does not prove a more accurate bearing estimate.

Purely directional filtering also faces clear physical limits. If the target talker and a loud television lie along the same line of sight from the array, both produce nearly identical delays and cannot be separated by far-field bearing alone. Moreover, every finite array acts like a flashlight beam with nonzero angular width (the mainlobe beamwidth of [§2.6](02_basics-signal-model.md#sec-2-6)), so interferers sitting very close to the target angle still leak partially into the output.

Removing the device's own loudspeaker echo, attenuating late room reverberation tails, and separating co-directional overlapping talkers rely on playback-referenced **Acoustic Echo Cancellation (AEC)**, cross-frame linear prediction dereverberation, and speech separation—covered in Chapters 6–8.

<a name="sec-1-1-3"></a>

#### 1.1.3 Distinguishing Loudness, Power, and Signal-to-Noise Ratio First

Before reading decibel specifications on a microphone datasheet or claiming an array "reduced noise by $X$ dB," we need clear definitions of amplitude, mean-square power, variance, decibels, and SNR. Throughout this book, discrete time-domain average power is defined by the sequence **mean square**: for a real sequence $u[0], u[1], \ldots, u[N-1]$ of length $N$, square each sample, sum, and divide by $N$:

$$
P_u = \frac{1}{N}\sum_{n=0}^{N-1}u[n]^2. \tag{1-1}
$$

In Eq. (1-1), $n$ is the zero-based sample index ($0$ to $N-1$) and $N$ is the window length. We square samples before averaging because sound waves swing symmetrically positive and negative around zero, so a plain mean cancels out, whereas squaring makes every entry non-negative and proportional to physical acoustic energy. When $u[n]$ is digital amplitude normalized to $[-1, 1]$, $P_u$ is dimensionless digital mean-square power; transducer sensitivity and acoustic calibration convert it to single-point mean-square sound pressure ($\mathrm{Pa}^2$).

Why does Eq. (1-1) not subtract the sample mean first? Let $\bar u = \frac{1}{N}\sum_{n=0}^{N-1} u[n]$ denote the sample mean and $V_N$ denote the **centered sample variance** over the same denominator $N$. Expanding the square shows their exact relationship:

$$
\begin{aligned}
V_N &= \frac{1}{N}\sum_{n=0}^{N-1}\bigl(u[n]-\bar u\bigr)^2 \\
&= \frac{1}{N}\sum_{n=0}^{N-1}
\bigl(u[n]^2 - 2\bar u\,u[n] + \bar u^2\bigr) \\
&= \frac{1}{N}\sum_{n=0}^{N-1}u[n]^2
- 2\bar u\left(\frac{1}{N}\sum_{n=0}^{N-1}u[n]\right) + \bar u^2 \\
&= P_u - 2\bar u^2 + \bar u^2 = P_u - \bar u^2.
\end{aligned}
$$

The identity $P_u = V_N + \bar u^2$ carries two practical lessons. First, audible sound consists of rapid air-pressure oscillations moving the eardrum back and forth; a steady shift in pressure never vibrates the eardrum and is completely inaudible. Real microphones and ADC front ends often carry a slight **DC offset** shifting the baseline ($\bar u \neq 0$), so applying Eq. (1-1) without mean removal or a DC-blocking high-pass filter lets inaudible DC energy $\bar u^2$ inflate noise-floor measurements.

Second, even when a theoretical noise process has zero population mean ($\mathbb{E}[u[n]]=0$, where population mean square equals variance), a finite $N$-sample slice almost never has sample mean $\bar u$ equal to exact zero (see Exercise [E01-04](#e01-04)).

Because acoustic levels span many orders of magnitude, engineers express ratios on the logarithmic **decibel (dB)** scale (full conversions appear in [Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2), Gate 1A). Since acoustic power scales with squared amplitude ($P \propto |A|^2$), pulling the exponent $2$ in front of the logarithm gives both core rules at once:

$$
\begin{aligned}
\Delta L_{\mathrm{power}} &= 10\log_{10}\frac{P_2}{P_1}, \\
\Delta L_{\mathrm{amp}} &= 10\log_{10}\frac{|A_2|^2}{|A_1|^2}
= 20\log_{10}\frac{|A_2|}{|A_1|}.
\end{aligned}
$$

Keep the two factors straight: **power, energy, or variance** ratios use $10$, so doubling power adds $+3.01\ \mathrm{dB}$; **sound-pressure, voltage, or amplitude** ratios use $20$, so doubling amplitude quadruples power and adds $+6.02\ \mathrm{dB}$.

In controlled simulations where clean target speech $s[n]$ and additive noise $v[n]$ are saved separately, applying Eq. (1-1) over $[0, N-1]$ yields target power $P_s$ and noise power $P_v$. This defines power **Signal-to-Noise Ratio (SNR)** and processing SNR gain $G$:

$$
\begin{aligned}
\mathrm{SNR} &= \frac{P_s}{P_v}, &
\mathrm{SNR}_{\mathrm{dB}} &= 10\log_{10}\frac{P_s}{P_v}, \\
G_{\mathrm{dB}} &= 10\log_{10}G, &
G &= \frac{\mathrm{SNR}_{\mathrm{out}}}
{\mathrm{SNR}_{\mathrm{in}}}.
\end{aligned} \tag{1-2}
$$

Check positivity before applying Eq. (1-2): $\mathrm{SNR}_{\mathrm{in}}$, $\mathrm{SNR}_{\mathrm{out}}$, and $G$ are finite positive numbers only when $P_{s,\mathrm{in}}$, $P_{v,\mathrm{in}}$, and $P_{v,\mathrm{out}}$ are strictly positive. Three degenerate cases need separate handling:

- **Pure-silence input segments ($P_{s,\mathrm{in}}=0$)**: Input SNR is zero and cannot serve as the denominator of $G$; Chapter 10 therefore separates active speech from silence before scoring.
- **Anti-phase target cancellation ($P_{s,\mathrm{out}}=0$ with $P_{v,\mathrm{out}}>0$)**: Target speech cancels out while noise survives, giving linear $\mathrm{SNR}_{\mathrm{out}}=0$ ($-\infty\ \mathrm{dB}$ in the limit).
- **Noiseless alignment tests ($P_v=0$)**: SNR divides by zero; report target amplitude or mean-square retention directly instead (Exercise [E01-05](#e01-05)).

A quick numerical check locks in intuition: suppose one microphone has $P_s=1$ and $P_v=1$, giving linear $\mathrm{SNR}=1$ ($0\ \mathrm{dB}$). Preserving $P_s=1$ while cutting noise power to $0.25$ raises linear $\mathrm{SNR}$ to $4$ ($\approx 6.02\ \mathrm{dB}$).

Conversely, turning the volume knob down by half multiplies both target and noise amplitudes by $0.5$, shrinking both powers to $0.25$. The audio sounds $6.02\ \mathrm{dB}$ quieter, yet $\mathrm{SNR}=0.25/0.25=1$ ($0\ \mathrm{dB}$) has not changed at all. In real recordings where only the mixture $x[n]=s[n]+v[n]$ is observed, total power $P_x$ alone cannot uniquely separate $P_s$ and $P_v$ (dissected in Exercise [E01-07](#e01-07)).

<a name="sec-1-1-4"></a>

#### 1.1.4 Physical Characteristics of Microphones and the Human Speech Band

With power and decibels in hand, we can read single-sensor physics, datasheet decibel ratings, and human speech frequency bands cleanly.

**1. Pressure (omnidirectional) vs. pressure-gradient (directional) microphones**

Most commercial Micro-Electro-Mechanical Systems (MEMS) silicon microphones are **pressure microphones**. The rear of the diaphragm faces a sealed back cavity (vented only by a tiny barometric equalization hole), so the front senses scalar pressure at one spatial point. Whenever package size is much smaller than the acoustic wavelength, sensitivity is nearly uniform in all directions—**omnidirectional**. Because each MEMS capsule is non-directional on its own, products space multiple capsules into an array and synthesize directionality computationally.

A **pressure-gradient microphone** exposes both faces of its diaphragm to the sound field so net driving force tracks the front-to-back pressure difference. Picture a tiny float riding an ocean swell: when the wavelength is very long (low frequency), the water across a 2 mm float looks nearly flat and front–back height difference is tiny; when waves grow shorter (higher frequency), the slope steepens and the height difference grows.

In real acoustics, let a single-frequency cosine wave $p_0\cos(\omega t)$ of wavelength $\lambda = c/f$ strike at angle $\theta$ from the diaphragm axis. Reaching the back face adds path $\Delta s = \Delta x\cos\theta$, delay $\Delta t = \Delta s/c$, and phase shift $\Delta\phi = 2\pi f\Delta t = 2\pi(\Delta x/\lambda)\cos\theta$. Subtracting both faces via sum-to-product and taking $\sin(\Delta\phi/2)\approx\Delta\phi/2$ for $\Delta x\ll\lambda$ yields:

$$
\begin{aligned}
\Delta p(t) &= p_0\cos(\omega t) - p_0\cos(\omega t - \Delta\phi) \\
&= -2p_0\sin\!\left(\frac{\Delta\phi}{2}\right)\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right) \\
&\approx -p_0\,\frac{2\pi\Delta x}{\lambda}\cos\theta\;\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right).
\end{aligned}
$$

Hence $\Delta p \propto (\Delta x/\lambda)\cos\theta \propto f\cos\theta$, creating both the figure-of-eight $\cos\theta$ pattern and low-frequency roll-off. After aligning the $90^\circ$ phase difference and frequency-response slope between the two paths via an internal acoustic resistance–delay network or equalization, adding the normalized omnidirectional pressure response ($1$) and pressure-gradient response ($\cos\theta$) in equal proportion forms a **cardioid** pattern $1+\cos\theta$: $1+1=2$ straight ahead ($0^\circ$), $1+0=1$ at the sides ($90^\circ$), and $1-1=0$ directly behind ($180^\circ$), tracing a heart shape on a polar plot. Sensitivity to plosives, wind, and close-talk bass boost keeps omnidirectional MEMS sensors dominant in compact consumer arrays.

**2. Sound-pressure ruler arithmetic: sensitivity, dBFS, and Acoustic Overload Point (AOP)**

Reading decibel ratings on a MEMS datasheet takes simple addition and subtraction along one **sound-pressure ruler**. Acoustics sets $0\ \mathrm{dB\ SPL}$ at the human hearing threshold $p_0 = 20\ \mu\mathrm{Pa}$; a quiet bedroom sits near $30\ \mathrm{dB\ SPL}$ and everyday conversation near $60\ \mathrm{dB\ SPL}$. By the amplitude rule, $1\ \mathrm{Pa}$ RMS equals $20\log_{10}(1 / 2\times10^{-5}) \approx 93.98\ \mathrm{dB\ SPL}$, so the industry pins **$94\ \mathrm{dB\ SPL}$** (roughly a vacuum cleaner up close) as its universal calibration tick, while $120\ \mathrm{dB\ SPL}$ nears thunder or the human pain threshold.

In digital audio, **$0\ \mathrm{dBFS}$ is the digital clipping ceiling**, so all unclipped levels are negative. Take a common digital PDM or $\mathrm{I^2S}$ MEMS sensor rated at $-26\ \mathrm{dBFS}\ @\ 94\ \mathrm{dB\ SPL}$ with $65\ \mathrm{dB(A)}$ SNR, and read three stops directly off the ruler:

1. **Pin the reference tick**: $94\ \mathrm{dB\ SPL}$ outside sits at $-26\ \mathrm{dBFS}$ on the digital scale;
2. **Count up to the digital ceiling**: $26\ \mathrm{dB}$ of headroom above $-26\ \mathrm{dBFS}$ puts $0\ \mathrm{dBFS}$ at $94 + 26 = 120\ \mathrm{dB\ SPL}$;
3. **Count down to the self-noise floor**: subtracting $65\ \mathrm{dB(A)}$ SNR from $94\ \mathrm{dB\ SPL}$ puts Equivalent Input Noise at $\mathrm{EIN} = 94 - 65 = 29\ \mathrm{dB(A)\ SPL}$.

Writing that ruler in general form for nominal sensitivity $S_{\mathrm{dBFS}}$ (e.g., $-26\ \mathrm{dBFS}$), acoustic $L_{\mathrm{SPL}}$ maps linearly to digital $L_{\mathrm{dBFS}}$ and full-scale $L_{\mathrm{SPL,FS}}$ via

$$
L_{\mathrm{dBFS}} = L_{\mathrm{SPL}} - 94 + S_{\mathrm{dBFS}}, \qquad
L_{\mathrm{SPL,FS}} = 94 - S_{\mathrm{dBFS}}.
$$

Analog microphones follow the same logic in $\mathrm{dBV/Pa}$. Hardware selection also checks the **Acoustic Overload Point (AOP)**—the SPL ceiling where flattening waveform peaks pushes **Total Harmonic Distortion (THD, the energy share of unwanted 2nd, 3rd, and higher overtones added to a pure tone)** to $10\%$, typically $120\text{--}135\ \mathrm{dB\ SPL}$ on commercial MEMS mics. During loud playback on a smart speaker, near-field coupling from the internal driver pushes nearby microphones toward AOP; once clipping starts, Chapter 6's linear echo assumption breaks and strong residual echo leaks through.

**3. Human speech frequency band and sampling-rate baselines**

Examples throughout this book center on $16\ \mathrm{kHz}$ sampling and representative frequencies like $1\ \mathrm{kHz}$, $4\ \mathrm{kHz}$, and $7\ \mathrm{kHz}$, matching human vocal acoustics. Adult voiced pitch spans roughly $85\text{--}255\ \mathrm{Hz}$; vocal-tract formants carrying vowel quality and core intelligibility concentrate in $0.3\text{--}3.4\ \mathrm{kHz}$; and crisp cues distinguishing unvoiced consonants and fricatives ("s/sh/f") extend through $4\text{--}8\ \mathrm{kHz}$.

By Nyquist's sampling theorem, capturing a wave oscillating $f$ times per second without ambiguity requires taking more than $2f$ snapshots per second, so sampling rate $f_s$ covers frequencies up to $f_s/2$. Accordingly, narrowband telephony uses $8\ \mathrm{kHz}$ (up to $4\ \mathrm{kHz}$), smart speakers and speech recognition standardize on $16\ \mathrm{kHz}$ wideband sampling (up to $8\ \mathrm{kHz}$, our primary benchmark), and conferencing, spatial audio, and hear-through wearables commonly use $48\ \mathrm{kHz}$ fullband sampling.

<a name="sec-1-1-5"></a>

#### 1.1.5 Datasheet dBA SNR Ratings and the Low-Frequency Self-Noise Trap [★★ Advanced]

> **Reading Guide**: On a first pass, you may skip ahead to [§1.1.6](#sec-1-1-6) for the core 4-mic $+6\ \mathrm{dB}$ gain mechanism and return here when selecting MEMS capsules or budgeting low-frequency self-noise on compact differential arrays.

Commercial silicon MEMS datasheets usually quote a single headline number such as $\mathrm{SNR} = 65\ \mathrm{dB(A)}$. Its numerator fixes a $1\ \mathrm{kHz}$, $94\ \mathrm{dB\ SPL}$ ($1\ \mathrm{Pa}$ RMS) reference tone, while its denominator weights the sensor's anechoic self-noise power spectral density by the IEC 61672-1 **A-weighting** curve before integrating across $20\ \mathrm{Hz}$–$20\ \mathrm{kHz}$.

Modeled on quiet-listening human equal-loudness contours referenced to $0\ \mathrm{dB}$ at $1\ \mathrm{kHz}$, A-weighting steeply attenuates low frequencies. As the table below shows, only $\approx 0.0122$ of noise power is counted at $100\ \mathrm{Hz}$ (discarding nearly $98.8\%$), and only $\approx 0.00094$ remains at $50\ \mathrm{Hz}$. MEMS readout circuits can exhibit **$1/f$ flicker noise**, and diaphragm vent resistance adds low-frequency thermal noise depending on vent and back-cavity acoustics (see [Kim and Hall, 2014](https://doi.org/10.1121/1.4871181)); A-weighting heavily conceals both:

| Frequency $f$ | Relative A-Weighting $A(f)$ | Linear Power Weight $g_{\mathrm{A}}^2(f)$ | Share of Noise Power Counted |
|---|---|---|---|
| $50\ \mathrm{Hz}$ | $-30.27\ \mathrm{dB}$ | $0.000939$ | $\approx 0.094\%$ |
| $100\ \mathrm{Hz}$ | $-19.14\ \mathrm{dB}$ | $0.012182$ | $\approx 1.22\%$ |
| $200\ \mathrm{Hz}$ | $-10.85\ \mathrm{dB}$ | $0.082298$ | $\approx 8.23\%$ |
| $500\ \mathrm{Hz}$ | $-3.25\ \mathrm{dB}$ | $0.473405$ | $\approx 47.3\%$ |
| $1000\ \mathrm{Hz}$ | $0.00\ \mathrm{dB}$ | $1.000000$ | $100\%$ (reference) |
| $2500\ \mathrm{Hz}$ | $+1.27\ \mathrm{dB}$ | $1.339883$ | $\approx 134\%$ |

Figure 134 overlays the human speech band, MEMS self-noise spectra, and the IEC 61672-1 A-weighting curve on one logarithmic frequency axis to expose this low-frequency blind spot (click [open Figure 134 full resolution](../figures_en/fig134_speech_band_mems_aweight.png)):

![Figure 134: Human speech band, MEMS self-noise PSD, and A-weighting low-frequency blind spot](../figures_en/fig134_speech_band_mems_aweight.png)

Focus on $50\text{--}500\ \mathrm{Hz}$ in Figure 134: the A-weighting curve plunges steeply below $1\ \mathrm{kHz}$, hiding the rising $1/f$ self-noise hump right inside the band where voiced speech fundamentals and differential equalization boost live.

For single-microphone human listening, A-weighting roughly tracks perceived hiss. Inside a compact differential or superdirective array, however, channel subtraction attenuates low-frequency speech sharply, requiring heavy low-frequency equalization that magnifies hidden $1/f$ self-noise.

The real-world reversal can be striking. In Exercise [E01-11](#e01-11), a capsule (`Mic B`) with half the high-frequency thermal noise plus $1/f$ flicker below $1\ \mathrm{kHz}$ scores **$+1.91\ \mathrm{dB(A)}$ higher** than flat-noise `Mic A` across $[20, 20000]\ \mathrm{Hz}$ ($+1.59\ \mathrm{dB(A)}$ on $[50, 8000]\ \mathrm{Hz}$). Yet on a $1\ \mathrm{cm}$ first-order endfire differential array, `Mic B` ends up **$+5.02\ \mathrm{dB}$ noisier** across $100\text{--}4000\ \mathrm{Hz}$—a nearly $7\ \mathrm{dB}$ swing. Always request unweighted self-noise PSD curves for compact arrays; full budgets appear in [E01-11](#e01-11), [Chapter 3 Worked Example 3-1](03_array-geometry.md#sec-3-1-2), and [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1).

<a name="sec-1-1-6"></a>

#### 1.1.6 From Summation to Averaging: How Four Microphones Deliver 6 dB

Let us now calculate the most famous benchmark in array processing by hand: why does aligning and averaging four microphones reduce independent noise by roughly $6\ \mathrm{dB}$? Two everyday pictures capture the physics right away: **four choir singers** singing one note in unison reinforce the melody fourfold while stray breaths stay uncoordinated, and **smartphone night-mode photography** aligns and averages multiple exposures so static buildings stay crisp while random sensor grain fades away.

In an array, the exact same statistics hold: aligned speech crests stack by $M$ in amplitude ($M^2$ in power), while independent sensor noises fluctuate randomly and stack only by $M$ in power, yielding a net $M$-fold SNR gain.

Before writing general $M$-channel double sums, check a tiny 4-sample two-mic sequence to see cross-term cancellation directly. Let $v_1 = [1, 1, -1, -1]$ and $v_2 = [1, -1, 1, -1]$, each with mean-square power $1$. Their sum $v_1 + v_2 = [2, 0, 0, -2]$ has mean-square power $(4+0+0+4)/4 = 2 = 1 + 1$—not $4$—because pairwise products $v_1[n]v_2[n] = [1, -1, -1, 1]$ cancel out two positives against two negatives.

That 4-sample check averaged one fixed sequence; to state the general law for random noise, we switch to expectation $\mathbb{E}[\cdot]$—representing the long-run average across infinitely many repeated recordings. Suppose a far-field target reaches $M$ matched microphones whose arrival-time offsets have been compensated exactly. The $m$-th aligned channel ($m=1,\ldots,M$) reads

$$
x_m[n] = s[n] + v_m[n],
$$

sharing identical target waveform $s[n]$ of power $P_s=\mathbb{E}[s[n]^2]>0$ (near-field sources obey the same algebra once both delay and distance attenuation are compensated). Assume additive noises $v_m[n]$ have zero mean ($\mathbb{E}[v_m[n]]=0$), equal variance ($\mathbb{E}[v_m[n]^2]=P_v>0$), and zero cross-channel correlation ($\mathbb{E}[v_m[n]v_\ell[n]]=0$ for $m\ne \ell$). Basic expectation and uncorrelated-sum rules are reviewed in [Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2) (Gate 1A); single-mic input SNR is $\mathrm{SNR}_{\mathrm{in}}=P_s/P_v$.

**Step 1: Direct summation across $M$ channels.** Denote raw sum $z[n]$ and equal-weight average $y[n]$ by

$$
\begin{aligned}
z[n] &= \sum_{m=1}^{M}x_m[n] = M s[n] + \sum_{m=1}^{M}v_m[n], \\
y[n] &= \frac{z[n]}{M} = s[n] + \frac{1}{M}\sum_{m=1}^{M}v_m[n].
\end{aligned} \tag{1-3}
$$

Compute target and noise powers in raw sum $z[n]$ separately:

- **Coherent target addition**: Summing $M$ identical copies of $s[n]$ yields $M s[n]$, scaling amplitude by $M$ and power to $\mathbb{E}\bigl[(M s[n])^2\bigr]=M^2 P_s$.
- **Incoherent noise power addition**: Write the squared sum as two identical brackets multiplied together, $\bigl(\sum_{m=1}^{M}v_m[n]\bigr)\bigl(\sum_{\ell=1}^{M}v_\ell[n]\bigr)$, where channel indices $m$ and $\ell$ each run from $1$ to $M$. Expanding yields $M$ diagonal squares ($m=\ell$) plus $M(M-1)$ cross-products ($m\ne\ell$). Taking expectation term by term gives

$$
\begin{aligned}
\mathbb{E}\!\left[\left(\sum_{m=1}^{M}v_m[n]\right)^2\right]
&= \sum_{m=1}^{M}\mathbb{E}\bigl[v_m[n]^2\bigr] \\
&\quad + \sum_{m=1}^{M}\sum_{\substack{\ell=1\\\ell\ne m}}^{M}
\mathbb{E}\bigl[v_m[n]v_\ell[n]\bigr] \\
&= M P_v + 0 = M P_v.
\end{aligned}
$$

Because noises are mutually uncorrelated across channels, every cross-term vanishes in expectation, leaving only $M$ diagonal terms: summed noise power rises to $M P_v$ while target power rises to $M^2 P_s$.

**Step 2: Dividing by $M$ for equal-weight averaging.** Dividing $z[n]$ by $M$ into $y[n]$ divides both powers by $M^2$: target power returns to single-mic level $M^2 P_s / M^2 = P_s$, while noise power drops to $M P_v / M^2 = P_v / M$. Substituting into Eq. (1-2) gives

$$
\begin{aligned}
\mathrm{SNR}_{\mathrm{out}} &= \frac{P_s}{P_v/M} \\
&= M\,\mathrm{SNR}_{\mathrm{in}}, \quad
G_{\mathrm{dB}} = 10\log_{10}M.
\end{aligned} \tag{1-4}
$$

As a quick sanity check, $M=1$ gives $G=1$ ($0\ \mathrm{dB}$), recovering a single microphone. For $M=4$ microphones with $P_s=1$ and $P_v=1$, comparing single mic, raw sum, and equal average makes every number clear:

| Processing Mode | Output Target Power | Output Noise Power | Linear Output SNR | SNR Gain vs. 1 Mic |
|---|---|---|---|---|
| Single-microphone baseline | 1 | 1 | 1 | 0.00 dB |
| Aligned 4-mic raw sum $z[n]$ | 16 | 4 | 4 | 6.02 dB |
| Aligned 4-mic equal average $y[n]$ | 1 | 0.25 | 4 | 6.02 dB |

Notice that raw summation boosts target power by $+12.04\ \mathrm{dB}$ ($16\times$) and noise power by $+6.02\ \mathrm{dB}$ ($4\times$), delivering the **exact same output SNR** as equal averaging ($4$, or $6.02\ \mathrm{dB}$). Engineering systems prefer equal averaging ($1/M$) because it keeps nominal speech loudness unchanged for fair comparisons and prevents fixed-point overflow. By Eq. (1-4), 8 mics yield $10\log_{10}8 \approx 9.03\ \mathrm{dB}$—**every doubling of microphones adds a fixed $\approx 3.01\ \mathrm{dB}$ under ideal independent noise**.

Note that Eq. (1-4) takes the ratio of population second moments ($\mathbb{E}[\cdot]$); computing per-clip finite-window SNRs and averaging afterward estimates a different statistic because finite-sample cross-terms fluctuate.

**Step 3: Why equal averaging is already optimal against independent noise.** Apply arbitrary real weights $w_1,\ldots,w_M$ to form $y[n] = \sum_{m=1}^{M}w_m x_m[n]$. Preserving target speech unscaled imposes $\sum_{m=1}^{M}w_m = 1$, under which unit-variance uncorrelated noise ($P_v=1$) has output power $\sum_{m=1}^{M}w_m^2$.

Expanding the sum of squared deviations from $1/M$ and substituting $\sum_{m=1}^{M}w_m = 1$ gives:

$$
\begin{aligned}
0 &\le \sum_{m=1}^{M}\left(w_m-\frac{1}{M}\right)^2 \\
&= \sum_{m=1}^{M}
\left(w_m^2 - \frac{2}{M}w_m + \frac{1}{M^2}\right) \\
&= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\sum_{m=1}^{M}w_m
+ M\cdot\frac{1}{M^2} \\
&= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\cdot 1 + \frac{1}{M}
= \sum_{m=1}^{M}w_m^2 - \frac{1}{M}.
\end{aligned}
$$

Moving $-\frac{1}{M}$ to the left side establishes $\sum_{m=1}^{M}w_m^2 \ge \frac{1}{M}$, with equality if and only if $w_m = \frac{1}{M}$ for every channel. Chapters 2 and 5 generalize this identical upper bound to complex frequency-domain weights via the Cauchy–Schwarz inequality.

Figure 135 visualizes the four-channel coherent $+6\ \mathrm{dB}$ mechanism alongside the three array-gain regimes introduced next (click [open Figure 135 full resolution](../figures_en/fig135_four_mic_coherent_6db.png)):

![Figure 135: Four-microphone coherent +6 dB summation mechanism and three array-gain regimes](../figures_en/fig135_four_mic_coherent_6db.png)

Read Figure 135 left to right: aligned target waveforms stack identically across all four channels while independent noise halves in RMS amplitude (one-quarter power), whereas the right panel separates independent self-noise (WNG), diffuse reverberation (DI), and directional interferers (nulls).

**Real-Audio Clinic (G01): Hearing Aligned Denoising vs. Unaligned High-Frequency Roll-Off**

Building on the G01 recording introduced in [Quick-Start Section 1](00a_quickstart.md), revisit these three clips from the mismatch boundary of Eq. (1-4) to verify both aligned denoising and unaligned high-frequency cancellation ($16\ \mathrm{kHz}$ real Mandarin male speech mixed with real room and steady ambient noise, shared export gain; lower volume before listening; data attribution and licenses in the [clinic notice](../assets/real_audio_clinic/NOTICE.txt)):

| Audio Clip (G01 · Shared Export Gain) | Measured SNR | 2–6 kHz Target HF Change | Audible Phenomenon & Physics |
|---|---:|---:|---|
| 1. [Single-Mic Raw Mixture (+2.5 dB)](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB` (ref.) | Real male speech plus steady room and broadband hiss |
| 2. [Unaligned 4-Mic Sum (Muffled Highs)](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | Direct sum without delay compensation cancels $48^\circ$ oblique speech at 2–6 kHz, sounding dull and thin |
| 3. [Time-Aligned 4-Mic Sum (Clear Denoising)](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB` (flat) | Compensating geometric delays preserves crisp highs while dropping ambient noise by $\approx 4.8\ \mathrm{dB}$ |

Comparing clips 2 and 3 makes the lesson unmistakable: unaligned summation sacrifices $12.58\ \mathrm{dB}$ of $2\text{--}6\ \mathrm{kHz}$ speech clarity even though overall SNR rises, whereas delay-aligned summation restores crisp timbre while cutting ambient hiss (real room noise is partially correlated across mics, so gain stays slightly below the ideal $6.02\ \mathrm{dB}$).

**Failure boundary**: The $10\log_{10}M$ gain relies simultaneously on exact delay alignment, equal-variance uncorrelated noise, and non-opposing weights. Breaking any one assumption—a 1-sample offset ([E01-05](#e01-05)), correlated noise ([E01-01](#e01-01)), or opposing weights like $(2,-1)$ ([E01-09](#e01-09))—reduces the gain sharply or turns it negative.

<a name="sec-1-1-7"></a>

#### 1.1.7 Three Classes of Array Gain and White Noise Gain

The $10\log_{10}M$ benchmark just derived applies to one specific noise model: mutually uncorrelated equal-variance noise across sensors. Because real acoustic fields vary widely, engineers evaluate arrays with three distinct yardsticks:

| Spatial Assumption on Input Noise / Interference | Core Metric | What This Metric Tells Us |
|---|---|---|
| Zero-mean, equal-power, mutually uncorrelated noise across channels | **White Noise Gain (WNG)** | Array SNR improvement over one mic under ideal independent self-noise; widely used to monitor sensor self-noise amplification |
| Equal-strength plane waves arriving isotropically from all directions | **Directivity Index (DI)** | Target-direction gain over background noise averaged over the full sphere (or horizontal circle), expressed in dB |
| Strong point-source interferer arriving from a specific bearing | **Interferer Response / Null Depth** | Attenuation in dB at that specific interferer bearing; characterizes only that angle, not quietness elsewhere |

The most common point of confusion in this table is the word "white" in WNG. In single-channel DSP, "temporally white noise" means a flat power spectrum across frequencies; **White Noise Gain (WNG)** instead means **spatially white** noise—after target alignment, noises across distinct microphones are mutually uncorrelated with equal variance.

These are orthogonal properties. Copying one spectrally flat white-noise clip identically into four channels makes the noise $100\%$ spatially coherent, so averaging removes zero noise. Conversely, four independent flicker-noise signals may all be colored. If all four channels have the same spectral density at each frequency, their covariance at that frequency is a scalar multiple of the identity. Equal broadband variances alone do not establish this condition.

**Practical insight: how correlation erodes the 6 dB gain.** Real airflow and room reverberation correlate across nearby sensors. With uniform pairwise correlation $\rho$ across four unit-variance channels, equal-average output noise power becomes $(1+3\rho)/4$: $+6.02\ \mathrm{dB}$ at $\rho=0$ drops to $+2.04\ \mathrm{dB}$ at $\rho=0.5$ and collapses to $0.00\ \mathrm{dB}$ at $\rho=1$.

Non-negative power also locks uniform four-channel correlation at $\rho \ge -1/3$. Think of four people trying to disagree simultaneously: two people can always say the exact opposite ($\rho=-1$), yet among four people, if Alice opposes Bob and Alice opposes Carol, then Bob and Carol must agree—so all four pairs can never oppose one another beyond $-1/3$ (proved step by step in [E01-01](#e01-01)).

With the aligned, equal-amplitude signals in [§1.1.6](#sec-1-1-6) and unit target gain, linear WNG is bounded by $M$. Equal delay-and-sum reaches that bound. Linear WNG is a nonnegative SNR ratio. If $0<\mathrm{WNG}<1$, then $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(\mathrm{WNG})$ is negative, indicating more independent self-noise than at a single microphone. [Exercise E01-09](#e01-09) calculates this effect for two weight pairs.

Indoor late reverberation is often modeled as isotropic and diffuse. DI measures the benefit of directionality in that field. [Chapter 5 §5.3](05_beamforming.md#sec-5-3) shows how large opposing weights can improve DI for a compact superdirective array while increasing independent self-noise.

Full matrix-based spatial noise coloring for simulation is developed in [Chapter 2 §2.5.2](02_basics-signal-model.md#sec-2-5-2) and [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5). For a classic survey connecting far-field microphone arrays to speech recognition, see Kumatani, McDonough, and Raj, ["Microphone Array Processing for Distant Speech Recognition" (*IEEE SPM*, 2012)](https://doi.org/10.1109/MSP.2012.2205285).

<a name="sec-1-2"></a>

### 1.2 Three Binaural Localization Cues in Human Hearing

Before formulating arbitrary microphone array geometries, studying nature's evolved two-channel receiver—human left and right ears—builds sharp physical intuition. Acoustically, our two ears act like sensors on opposite sides of a rigid spherical baffle (the head) behind asymmetric directional waveguides (the pinnae), aided by active head motion and auditory processing. Figure 1 lays out binaural timing geometry, ITD curves, and the operating frequency bands of Duplex Theory (on narrow screens, click [open Figure 1 full resolution](../figures_en/fig01_binaural.png)):

![Figure 1 Localization cues in human binaural hearing](../figures_en/fig01_binaural.png)

Read Figure 1 from `(a) → (b) → (c)` to move from geometric acoustics to frequency-dependent auditory cues:

- **Panel `(a)` Top-down geometry and Woodworth path decomposition**: The center circle views a rigid spherical head centered at $O$, with blue dots at left ear $L$ and right ear $R$. The vertical dashed line marks straight ahead ($+y$, $0^\circ$) with clockwise rightward angles positive (example source at $\theta=+30^\circ$, red arrow $\vec u$ toward the source, parallel blue incoming waves). Sound strikes right ear $R$ first, then covers the orange tangent segment $a\sin\theta$ upstream of grazing tangent point $T$ plus the purple creeping arc $a\theta$ to reach left ear $L$ ($\mathrm{ITD}=t_L-t_R>0$), while head shadowing lowers high-frequency level at $L$ ($\mathrm{ILD}$).
- **Panel `(b)` Theoretical ITD curves under two geometric models**: Plotting delay $t_L - t_R$ ($\mu\mathrm{s}$) versus azimuth $\theta \in [-90^\circ, +90^\circ]$ for head radius $a=8.75\ \mathrm{cm}$ and $c=343\ \mathrm{m/s}$, compare the rigid-sphere creeping-ray curve (solid blue) against an unobstructed $17.5\ \mathrm{cm}$ two-point free-field pair (dashed orange). Near $0^\circ$ both overlap linearly at roughly $9\ \mu\mathrm{s}$ per $1^\circ$; toward $\pm 90^\circ$ the free-field sine levels off near $510\ \mu\mathrm{s}$, whereas creeping diffraction climbs to $\approx 656\ \mu\mathrm{s}$; odd symmetry gives negative ITD for left-side sources ($\theta<0^\circ$).
- **Panel `(c)` Log-frequency Duplex Theory and pinna-cue band diagram**: Spanning $100\ \mathrm{Hz}$ to $16\ \mathrm{kHz}$ on a logarithmic frequency axis, four horizontal bars show where each cue operates: **fine-structure ITD** dominates below $1.4\ \mathrm{kHz}$, handing off across a $1.4\text{--}1.5\ \mathrm{kHz}$ transition zone to **head-shadowing ILD ($>1.5\ \mathrm{kHz}$)** (with near-field low-frequency ILDs also possible); **envelope ITD** provides high-frequency lateral cues on modulated carriers; and the bottom purple bar highlights the **$5\text{--}12\ \mathrm{kHz}$ pinna spectral-notch band** resolving front–back and elevation ambiguity (Figure 91 below).

<a name="sec-1-2-1"></a>

#### 1.2.1 Interaural Time Difference: Getting the Geometric Model Right

**Interaural Time Difference (ITD)** measures the arrival-time lag of a wavefront between the two ears. Following Figure 1(a) with $0^\circ$ straight ahead and rightward angles positive, let arrival times at the left and right ears be $t_L$ and $t_R$, and define $\tau = t_L - t_R$: right-side sources ($\theta>0^\circ$) reach the right ear first ($t_L > t_R$, so $\tau > 0$), while left-side sources yield $\tau < 0$.

Why does head diffraction yield extra path length $a\sin\theta + a\theta$? Trace the **Woodworth rigid-sphere high-frequency ray model** (Woodworth, 1938; Woodworth and Schlosberg, 1954) against Figure 1(a). Model the head as a rigid sphere of radius $a$ centered at origin $O$, with right ear $R$ at $(a, 0)$ and left ear $L$ at $(-a, 0)$. Consider a far-field plane wave from front-right azimuth $0 \le \theta \le \pi/2$, with unit source vector $\vec u = (\sin\theta, \cos\theta)$:

1. **Ipsilateral straight-line lead $a\sin\theta$**: Right ear $R$ faces the source directly. Draw two parallel wavefronts perpendicular to $\vec u$—one through $R$ and one through center $O$; taking the dot product of $\overrightarrow{OR}=(a,0)$ with $\vec u=(\sin\theta,\cos\theta)$ gives spacing $a\cdot\sin\theta+0\cdot\cos\theta=a\sin\theta$. On the left side, the grazing ray at tangent point $T$ satisfies $OT \perp \vec u$, so $T$ lies on the wavefront through $O$; after passing $R$, that ray still travels length $a\sin\theta$ along the orange segment upstream of $T$ in Figure 1(a).
2. **Contralateral creeping arc $a\theta$ from tangent point $T$**: Radius $OT \perp \vec u$ and left-ear radius $OL \perp +y$; rotating the pair $(\vec u, +y)$ counterclockwise by $90^\circ$ maps it onto $(OT, OL)$, so central angle $\angle TOL$ equals $\theta$ (in radians). Beyond $T$, the wave creeps along the purple arc of length $a\theta$ into the shadow zone to reach $L$.

Adding straight segment $a\sin\theta$ and arc $a\theta$ gives total path difference $\Delta d = a(\theta + \sin\theta)$. Dividing by sound speed $c$ and extending by odd symmetry to $-\pi/2 \le \theta \le \pi/2$ yields Woodworth's formula:

$$
\tau_{\mathrm{sphere}}(\theta)
= \frac{a}{c}\bigl(\theta+\sin\theta\bigr). \tag{1-5}
$$

The ideal sphere is front–back symmetric about the interaural line. Because the principal value of $\arcsin(\cdot)$ always lies in $[-\pi/2, +\pi/2]$ (spanning left-to-right front azimuths), setting $\theta_{\mathrm f}=\arcsin(\sin\theta)$ folds any rear angle automatically onto its front mirror before evaluating Eq. (1-5). For instance, rear-right $120^\circ$ satisfies $\sin 120^\circ=\sin 60^\circ$, folding straight to front-right $60^\circ$ at $\approx 488\ \mu\mathrm{s}$.

Watch units when computing Eq. (1-5) by hand: with $a$ in meters ($\mathrm{m}$) and $c$ in $\mathrm{m/s}$, the standalone angle $\theta$ **must be in radians ($\mathrm{rad}$)** so $a\theta$ is arc length in meters and the ratio is in seconds ($\mathrm{s}$).

Substituting typical adult head radius $a = 8.75\ \mathrm{cm} = 0.0875\ \mathrm{m}$ and $c = 343\ \mathrm{m/s}$ reproduces both landmarks on Figure 1(b):

- **Lateral extremum ($\theta = 90^\circ = \pi/2\ \mathrm{rad}$)**: With $\sin(\pi/2)=1$, one radius $a$ straight plus a quarter-circle arc $\frac{\pi}{2}a$ gives

    $$
    \begin{aligned}
    \tau_{\mathrm{sphere}}(90^\circ)
    &= \frac{0.0875}{343}\left(\frac{\pi}{2}+1\right) \\
    &\approx 0.000655815\ \mathrm{s} \approx 656\ \mu\mathrm{s}.
    \end{aligned}
    $$

- **One-degree shift off midline ($\theta = 1^\circ$)**: Converting $\theta = \pi/180 \approx 0.0174533\ \mathrm{rad}$ with $\sin 1^\circ \approx 0.0174524$ gives $\approx 8.9045\ \mu\mathrm{s}$ ($\approx 9\ \mu\mathrm{s}$ in Figure 1(b)). This is the *physical delay increment* per degree; human discrimination thresholds must be measured psychoacoustically.

If we remove the head, leaving two unobstructed free-field point microphones separated by $d = 2a = 17.5\ \mathrm{cm}$, arc $a\theta$ becomes a second straight projection $a\sin\theta$, giving the free-field two-point formula:

$$
\tau_{\mathrm{free}}(\theta) = \frac{2a}{c}\sin\theta. \tag{1-6}
$$

At $2a = 0.175\ \mathrm{m}$ and $\theta = 90^\circ$, free-field maximum delay is $0.175 / 343 \approx 510\ \mu\mathrm{s}$, about $146\ \mu\mathrm{s}$ less than around a sphere. Near $0^\circ$, the small-angle approximation $\sin\theta \approx \theta$ reduces both Eqs. (1-5) and (1-6) to $\frac{2a}{c}\theta$, explaining why the two curves overlap near straight ahead and diverge toward $\pm 90^\circ$.

Woodworth's formula is a high-frequency ray limit valid when wavelength is much smaller than head diameter (small-angle limit $\approx \frac{2a}{c}\sin\theta$). At low frequencies, write wavenumber $\kappa = 2\pi f/c = 2\pi/\lambda$; then the numerator of $\kappa a = 2\pi a / \lambda$ is simply **head circumference** ($2\pi a \approx 55\ \mathrm{cm}$ for an adult). The condition $\kappa a \ll 1$ therefore means "the $55\ \mathrm{cm}$ head circumference is far smaller than the wavelength" (e.g., $\lambda \approx 1.72\ \mathrm{m}$ at $200\ \mathrm{Hz}$, roughly $f \lesssim 500\ \mathrm{Hz}$). In this regime, Kuhn (*JASA*, 1977) proved from rigid-sphere scattering that effective ITD converges to

$$
\tau_{\mathrm{LF}}(\theta) \approx \frac{3a}{c}\sin\theta,
$$

which is $3/2$ ($1.5\times$) larger than the small-angle ray limit. Physically, air particles cannot slice straight through a rigid skull; like stream water accelerating around a smooth boulder, flow bends around the head and excites an extra scattered pressure field that steepens the surface phase gradient by exactly $3/2\times$. At $90^\circ$, low-frequency ITD reaches $\approx 765\ \mu\mathrm{s}$ versus $656\ \mu\mathrm{s}$ for Woodworth and $510\ \mu\mathrm{s}$ for free-field points (spherical-scattering computation appears in [Chapter 3 Exercise E03-17](03_array-geometry.md#e03-17); transitional frequencies and ear offsets are analyzed in [Aaronson and Hartmann, 2014](https://doi.org/10.1121/1.4861243)).

<a name="sec-1-2-2"></a>

#### 1.2.2 Level Differences, Fine Structure, and Envelopes Must Be Evaluated Separately

Beyond arrival timing, loudness also differs across the ears. **Interaural Level Difference (ILD)** measures the sound-pressure-level difference between right and left ears. At mid-to-high frequencies where wavelength is shorter than head diameter, the head casts an acoustic shadow over the far ear; at low frequencies where waves diffract effortlessly around the skull, ILD shrinks. Far-field binaural ILD therefore comes mainly from frequency-dependent head shadowing rather than tiny free-field distance spreading across $17.5\ \mathrm{cm}$.

Throughout this book we define ILD as **right-ear level minus left-ear level**: louder right ear gives $\mathrm{ILD} > 0$, louder left ear gives $\mathrm{ILD} < 0$. Under this convention, a right-side source ($\theta>0^\circ$) simultaneously yields positive $\mathrm{ITD}=t_L-t_R>0$, positive $\mathrm{ILD}=L_R-L_L>0$, and positive right-minus-left phase difference $\mathrm{IPD}>0$.

When stepping into the array model of [Chapter 2 §2.1.1](02_basics-signal-model.md#sec-2-1-1), keep one sign mapping clear: referencing the left mic (mic 1), the right mic's relative arrival delay is $\tau_{21}=t_2-t_1=-\mathrm{ITD}<0$ (mic 2 arrives earlier). Because one wave cycle of period $T=1/f$ spans $2\pi$ radians, delay $\mathrm{ITD}$ covers $\mathrm{ITD}/T = f\,\mathrm{ITD}$ cycles, giving right-minus-left phase lead $\mathrm{IPD}(f)=2\pi f\,\mathrm{ITD}$ (wrapped into $[-\pi,\pi)$). Once complex phasors enter in Gate 1B ([Chapter 0 §0.2.2](00_math-foundations.md#sec-0-2-2) and [§2.3](02_basics-signal-model.md#sec-2-3)), this shift becomes a compact complex phase factor; some papers define left minus right, so verify signs (Exercise [E01-08](#e01-08) tests ILD and gain mismatch).

In 1907, Lord Rayleigh proposed in ["On our perception of sound direction"](https://doi.org/10.1080/14786440709463595) that humans rely primarily on phase/time cues at low frequencies and intensity cues at high frequencies—known ever since as **Duplex Theory**.

Modern psychoacoustics shows that these cues do not flip like a mechanical switch at one cutoff frequency. Two temporal scales must be distinguished: **fine structure** is like the rapid vibration of a guitar string (hundreds to thousands of cycles per second, setting pitch), whereas **envelope** is like the slower rhythm of a hand strumming louder and softer (a few to tens of beats per second). Even when the string vibrates too fast for auditory nerves to track individual cycles, the brain still detects which ear hears each strum beat first. The table below summarizes Figure 1(c)'s empirical lessons:

| Experimental Stimulus | Experimentally Supported Conclusion | Overgeneralization to Avoid |
|---|---|---|
| Headphone pure-tone fine-structure ITD | Under controlled discrimination tasks, human sensitivity to cycle-by-cycle pure-tone phase ITD tops out near $\approx 1.4\ \mathrm{kHz}$ | Assuming *every* temporal cue in *every* sound vanishes abruptly above $1.4\ \mathrm{kHz}$ |
| Directional Interaural Level Difference (ILD) | Head shadowing produces large mid/high-frequency ILDs, and near-field sources also create substantial low-frequency ILDs | Assuming that physical level differences are impossible below a fixed frequency |
| High-frequency sounds with slow amplitude envelopes | Even on multi-kilohertz carriers, interaural envelope timing shifts evoke clear lateralization | Inferring from envelope ITD sensitivity that auditory nerve fibers phase-lock to multi-kHz pure-tone carriers |

In controlled headphone experiments, [Brughera, Dunai, and Hartmann (*JASA*, 2013)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3663869/) found that the two most sensitive listeners still resolved pure-tone fine-structure ITDs at $1400\ \mathrm{Hz}$, whereas every listener failed at $1450\ \mathrm{Hz}$. On high-frequency envelopes, [Bernstein and Trahiotis (*JASA*, 2003)](https://doi.org/10.1121/1.1570431) used $4\ \mathrm{kHz}$ transposed stimuli to confirm that slow envelope delays still lateralize cleanly far above the fine-structure limit.

> **[★★ Advanced] How 3-Down, 1-Up Psychoacoustic Staircases Define Threshold**: Each Two-Interval Forced-Choice (2IFC) trial presents two equal-level $500\ \mathrm{ms}$ tones (with $100\ \mathrm{ms}$ ramps) at $\pm\Delta\mathrm{ITD}/2$. Three consecutive correct answers shrink $\Delta\mathrm{ITD}$ one step while one error widens it; with equal steps, convergence occurs at $p^3 = 1 - p^3 = 0.5$, targeting $p = 0.5^{1/3} \approx 79.4\%$ accuracy.

**Binaural Real-Audio Clinic (G02 · Headphones Required, Verify L/R)**

Convolving real female speech with measured SADIE II KU100 dummy-head Head-Related Impulse Responses (HRIRs—the time-domain counterparts of the Head-Related Transfer Functions, HRTFs, covered in §1.2.3 below) at $60^\circ$ right and separating timing from level cues lets you hear ITD and ILD directly over headphones (shared export gain; lower volume first; data attribution and licenses in the [clinic notice](../assets/real_audio_clinic/NOTICE.txt)):

| Binaural Stereo Clip (G02 · Headphones) | Measured ITD (Right Leads) | Measured ILD (R − L) | Audible Spatial Cue |
|---|---:|---:|---|
| 1. [ITD Only (Right Ear Leads)](../assets/real_audio_clinic/audio/g02_itd_only.wav) | `+0.526 ms` | `0.00 dB` | Equal ear levels; half-millisecond right-ear lead shifts the image right |
| 2. [ILD Only (Head-Shadow Attenuation)](../assets/real_audio_clinic/audio/g02_ild_only.wav) | `0.000 ms` | `+5.40 dB` | Zero arrival delay; measured head shadowing pulls crisp consonants right |
| 3. [Full Real KU100 HRIR (ITD + ILD Right 60°)](../assets/real_audio_clinic/audio/g02_synergy_right.wav) | `+0.526 ms` | `+5.44 dB` | Congruent cues yield a natural, externalized image locked $60^\circ$ right |
| 4. [Cue Conflict (ITD Right vs. ILD Left)](../assets/real_audio_clinic/audio/g02_conflict.wav) | `+0.526 ms` | `-5.40 dB` | Right-leading ITD opposes left-dominant ILD, creating a split, unstable image |

**Machine microphone arrays** sample channel phase directly without human neural **phase-locking** limits—in the ear, neurons fire spikes at a fixed crest of each cycle like tapping along with a metronome, losing the beat above $\approx 1.4\ \mathrm{kHz}$ when cycles arrive too fast. Electronics track tens of kilohertz easily, yet hit periodic $2\pi$ phase wrapping at high frequencies—**spatial aliasing** (Chapters 2 and 3). Define single-frequency **Interaural Phase Difference (IPD)** as right-minus-left phase: a pure delay $\tau = t_L - t_R$ yields $2\pi f\tau$ ($\mathrm{rad}$), repeating identically every $2\pi$ ($360^\circ$).

Check the numbers on a continuous $f = 2\ \mathrm{kHz}$ tone of period $T = 1/2000 = 500\ \mu\mathrm{s}$:

- **Geometrically excluded alias**: $\tau_1 = +100\ \mu\mathrm{s}$ and $\tau_2 = +600\ \mu\mathrm{s}$ differ by one full period; $360^\circ\times(\tau/T)$ gives $72^\circ$ and $432^\circ$, wrapping identically to $72^\circ$ ($432^\circ - 360^\circ = 72^\circ$). On a $17.5\ \mathrm{cm}$ free-field pair, Eq. (1-6) limits physical delays to $\pm 510\ \mu\mathrm{s}$, immediately ruling out $+600\ \mu\mathrm{s}$.
- **Physically admissible ambiguity**: Compare **$\tau_1 = +450\ \mu\mathrm{s}$ (far front-right) vs. $\tau_2 = -50\ \mu\mathrm{s}$ (slight front-left)**. Both lie legally inside $[-510, +510]\ \mu\mathrm{s}$ while differing by exactly $500\ \mu\mathrm{s}$. At $2\ \mathrm{kHz}$, $360^\circ\times(450/500)=+324^\circ$ and $360^\circ\times(-50/500)=-36^\circ$, differing by one full $360^\circ$ turn and wrapping identically—so $2\ \mathrm{kHz}$ alone cannot tell left from right. Adding a $1\ \mathrm{kHz}$ component ($T=1000\ \mu\mathrm{s}$) maps them to $+162^\circ$ and $-18^\circ$, resolving the direction cleanly.

Machine arrays therefore counter spatial aliasing via tighter sensor spacing, wideband multi-frequency phase fusion, or non-uniform spacing ([§2.6](02_basics-signal-model.md#sec-2-6), [§3.2](03_array-geometry.md#sec-3-2), and [Exercise E04-16](04_doa-estimation.md#e04-16)). Keep in mind that enclosure scattering or sensor filtering adds extra phase shift, so observed IPD cannot simply be divided by $2\pi f$ to infer geometric delay (Exercise [E01-10](#e01-10) and [§2.3](02_basics-signal-model.md#sec-2-3)).

<a name="sec-1-2-3"></a>

#### 1.2.3 Direction-Dependent Spectra and Head-Related Transfer Functions

Relying solely on left–right ITD and ILD creates ambiguity not only on the median plane ($\theta=0^\circ$, where $\mathrm{ITD}=\mathrm{ILD}=0$), but also at any lateral angle $\theta\ne 0^\circ$ along a **cone of confusion**: every direction on a circular cone coaxial with the interaural axis yields the exact same ITD and nearly the same ILD on a symmetric head.

How do listeners distinguish front from back and up from down on the same cone? Part of the incoming wave enters the ear canal directly, while another part bounces off the back wall of the outer-ear cavity (concha). Whenever the reflected extra path $\Delta l$ equals half a wavelength ($\Delta l = \lambda/2$), crest meets trough in destructive interference and carves a sharp **spectral notch** centered at

$$
f_{\mathrm{notch}} = \frac{c}{2\Delta l}.
$$

Two quick numbers match Figure 91(b): an extra path of $\Delta l = 2.1\ \mathrm{cm}$ places a notch at $343/(2\times 0.021) \approx 8.17\ \mathrm{kHz}$ (near $0^\circ$), and raising the source shortens the path to $\Delta l = 1.7\ \mathrm{cm}$, shifting the notch up to $343/(2\times 0.017) \approx 10.1\ \mathrm{kHz}$ (near $+30^\circ$).

In the median plane, key elevation cues come from such $4\text{--}16\ \mathrm{kHz}$ pinna spectral peaks and notches (Hebrank and Wright, 1974; Blauert, 1997). Figure 91 pairs this notch shift with the three-dimensional cone of confusion; [open Figure 91 at full resolution](../figures_en/fig91_cone_of_confusion_pinna.png).

![Figure 91: Binaural cone of confusion and pinna spectral elevation cues](../figures_en/fig91_cone_of_confusion_pinna.png)

Read both panels of Figure 91 side by side: panel `(a)` draws an iso-ITD cone of confusion around the interaural axis where points `A (front)`, `B (above)`, and `C (back)` share the exact same path difference $\Delta r$, requiring head rotation or spectral cues to break symmetry; panel `(b)` plots the $5\text{--}12\ \mathrm{kHz}$ pinna spectral notches across elevations $\phi_{\mathrm{el}} = -30^\circ$, $0^\circ$, and $+30^\circ$, showing the deep notch shifting systematically upward in frequency ($\approx 6.2\ \mathrm{kHz} \to 8.1\ \mathrm{kHz} \to 10.2\ \mathrm{kHz}$) to cue vertical height.

Acoustics packages this complete spatial filter into the **Head-Related Transfer Function (HRTF)**. Specifically, measure the complex frequency response—both magnitude scaling and phase shift at every bin—from a point source to the left or right ear-canal entrance, then divide by the free-field response at the head-center reference with the listener absent.

Dividing out that free-field reference cancels both the test loudspeaker's own coloration and shared propagation distance loss, isolating purely the directional filter of the head, torso, and pinnae. Because every frequency bin stores gain and phase together, ITD, ILD, and pinna notches are simply three views of one transfer-function pair.

Spectral localization carries a natural identifiability challenge: the ear's received spectrum equals **source spectrum multiplied by directional transfer function**. If energy dips near $6\ \mathrm{kHz}$, did a pinna notch cut it or did the source emit little energy there? A single pure tone probes only one frequency line and hides spectral shape; broadband sources let the system inspect cross-frequency contours or take right-to-left complex ratios to cancel unknown shared source spectra (Exercise [E01-10](#e01-10) contrasts bin-wise complex ratios with source-dependent broadband ILD).

The 3D spherical coordinate frames, AES69 (SOFA) elevation angles, and spherical-harmonic colatitude conversions used for measured HRTF databases are consolidated in [Chapter 3 §3.1](03_array-geometry.md#sec-3-1) (for a review of human sound localization, see [Middlebrooks and Green, 1991](https://doi.org/10.1146/annurev.ps.42.020191.001031)).

<a name="sec-1-2-4"></a>

#### 1.2.4 Mapping Binaural Cues onto Machine Microphone Arrays

Indoors, wall reflections arrive milliseconds after direct sound from different bearings, yet in everyday conversation speech still appears to come from the talker's mouth. Psychoacoustics calls this the **precedence effect**: when similar sounds arrive closely spaced within a short fusion window, perceived direction is dominated by the first-arriving direct wavefront (seminal work in [Wallach et al., 1949](https://doi.org/10.2307/1418275); modern review in [Brown et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310855/)). Early reflections are not erased—they enrich loudness and spaciousness—while long late reverberation still degrades intelligibility.

Mapping five pillars of binaural audition onto machine microphone arrays outlines the rest of this book:

| Binaural Phenomenon or Observable | Machine Microphone Array Counterpart | Chapters |
|---|---|---|
| Interaural Time Difference (ITD) | Pairwise Time Difference of Arrival (TDOA) estimation coupled with array geometry | [§4.2](04_doa-estimation.md#sec-4-2) |
| Head and pinna diffraction/shadowing | Cylindrical speaker enclosures, display bezels, and tabletops reshaping directional amplitude/phase | [§3.2](03_array-geometry.md#sec-3-2) |
| Head-Related Transfer Function (HRTF) | Use a consistent coordinate system for directional complex responses, then use measurements or models to describe the array manifold | [§3.1.1 Coordinate Conventions](03_array-geometry.md#sec-3-1-1), [§14.5 Binaural Signal Matching](14_spatial-wearable-arrays.md#sec-14-5) |
| Precedence effect on early reflections | Separating beneficial direct + early reflections from late tails via WPE guard delay $\Delta$ | [§2.4](02_basics-signal-model.md#sec-2-4), [§7.1](07_wpe-dereverberation.md#sec-7-1) |
| Cocktail party effect in noisy rooms | Combining adaptive spatial beamforming with time-frequency separation and target tracking | Ch. 5, [§8.1](08_speech-separation.md#sec-8-1), Ch. 15 |

A clear principle emerges from this table: **physical array geometry and enclosure acoustics decide what spatial differences reach the sensors**, while **signal-processing and machine-learning algorithms decide how cleanly those observables become enhanced output**.

Before choosing an algorithm, also ask whether the output feeds a machine recognizer or human ears. Speech recognizers typically accept a single mono stream, whereas hearing aids and smart glasses must deliver stereo left and right signals. Sending one identical mono beamformer stream to both earbuds forces their non-zero spectral ratio to $1$ ($\mathrm{ILD}=0\ \mathrm{dB}$, $\mathrm{IPD}=0$), erasing left–right localization cues (though preserved monaural notches can still suggest median-plane elevation).

Cue-preserving binaural beamforming is developed in [Chapter 5 §5.5](05_beamforming.md#sec-5-5), while irregular-array Binaural Signal Matching (BSM), cross-modal own-voice fusion, and sub-millisecond hear-through latency limits are derived in [Chapter 14 §14.5](14_spatial-wearable-arrays.md#sec-14-5). Next, Chapter 2 translates propagation delays into the rigorous array signal model used across the entire book.

<a name="sec-1-3"></a>

### 1.3 Chapter Exercises

Exercises `E01-01`–`E01-03` run via the [cross-chapter spatial exercise script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), and `E01-04`–`E01-11` run via the [Chapter 1 companion experiment script](../codes/chapters/ch01/chapter01_experiments.py). Neither requires internet access; run both from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

> **Scope & Reproduction Note**: Companion synthetic WAVs (shared gain $1$) isolate delay misalignment and binaural cues; see the [15-Minute Quick-Start](00a_quickstart.md) for shared listening conventions and the [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) for full parameters.

All 11 exercises are grouped into two tiers below—complete the core set first and revisit the advanced cross-chapter problems as you reach their linked chapters:

| Exercise Tier | IDs | Prerequisite & Role |
|---|---|---|
| **Core & Foundations** | `E01-01`–`E01-09` | Requires only [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1); ready to solve by hand and verify in code right after reading Chapter 1 |
| **★★ Advanced & Cross-Chapter** | `E01-10`, `E01-11` | `E01-10` (two-tap FIR spectral cues) uses [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2-2) complex phasors; `E01-11` (MEMS dBA trap & $1/f^3$ differential noise budget) is best revisited after [Chapter 3 Worked Example 3-1](03_array-geometry.md#sec-3-1-2) and [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1) |

<a id="e01-01"></a>

#### E01-01: Four Microphones Do Not Automatically Yield 6 dB

Target speech is equal-amplitude aligned across four channels, while four zero-mean noises each have unit variance $\mathbb{E}[v_m^2]=1$ and uniform pairwise correlation $\rho$ across distinct channels ($\mathbb{E}[v_m v_\ell]=\rho$ for $m\ne\ell$). Under four-channel equal averaging, compute output noise power and SNR gain over a single microphone at $\rho=0$, $0.5$, and $1$, explaining why identical noise across all four channels cannot be reduced by averaging.

**Reference Solution.** Equal averaging produces output noise $v_{\mathrm{out}}=(v_1+v_2+v_3+v_4)/4$. Expanding the squared four-term sum yields $4$ diagonal squares $v_m^2$ plus $\binom{4}{2}=6$ distinct pairs each appearing twice ($v_m v_\ell$ and $v_\ell v_m$) for $12$ cross-products in total. Taking expectation with unit diagonals and pairwise correlation $\rho$ gives

$$
\begin{aligned}
P_{v,\mathrm{out}}
&= \mathbb{E}\!\Bigl[
\bigl((v_1+v_2+v_3+v_4)/4\bigr)^2\Bigr] \\
&= \frac{4\times 1 + 12\rho}{16}
= \frac{1+3\rho}{4}.
\end{aligned} \tag{1-7}
$$

Because aligned target power stays fixed at $P_s$, SNR improvement over one microphone equals $G = 1/P_{v,\mathrm{out}}$ ($10\log_{10}G$ in dB):

| Noise Correlation $\rho$ | Output Noise Power $P_{v,\mathrm{out}}$ | SNR Gain vs. 1 Mic |
|---|---|---|
| $0$ | $0.250$ | $6.02\ \mathrm{dB}$ |
| $0.5$ | $0.625$ | $2.04\ \mathrm{dB}$ |
| $1$ | $1.000$ | $0.00\ \mathrm{dB}$ |

At $\rho=1$, all four microphones record the exact same zero-mean unit-power noise waveform ($v_1=v_2=v_3=v_4$); summing four identical copies and dividing by $4$ returns that waveform untouched. Multi-microphone averaging reduces noise only to the extent that channels fluctuate independently and partly cancel—adding more microphones never suppresses strongly coherent interference on its own.

**Further Reflection: Can $\rho$ take arbitrary negative values?** Algebraically, smaller $\rho$ lowers Eq. (1-7), yet physically **the mean-square power of any real linear combination must remain non-negative**, locking $\rho$ into a strict admissible range:

1. The raw sum $(v_1+v_2+v_3+v_4)$ has mean-square expectation $4(1+3\rho)\ge 0$. Dividing by $4$ yields $1+3\rho \ge 0$, hence $\rho \ge -1/3$. Plugging $\rho=-0.4$ into Eq. (1-7) yields impossible negative power $P_{v,\mathrm{out}}=-0.05$, proving no four-channel random process can share uniform pairwise correlation $-0.4$.
2. Any pairwise difference $(v_1-v_2)$ expands to

    $$
    \begin{aligned}
    \mathbb{E}\bigl[(v_1-v_2)^2\bigr]
    &= \mathbb{E}[v_1^2] - 2\mathbb{E}[v_1 v_2] + \mathbb{E}[v_2^2] \\
    &= 1 - 2\rho + 1 = 2(1-\rho) \ge 0.
    \end{aligned}
    $$

    Dividing by $2$ gives $1-\rho \ge 0$, hence $\rho \le 1$.

3. Conversely, for arbitrary real weights $w_1,w_2,w_3,w_4$, split the squared sum into diagonal and cross terms, then add and subtract $\rho\sum_{m=1}^4 w_m^2$ to complete the square:

    $$
    \begin{aligned}
    \mathbb{E}\!\left[\left(\sum_{m=1}^{4}w_m v_m\right)^2\right]
    &= \sum_{m=1}^{4}w_m^2 + \rho\sum_{m\ne\ell}w_m w_\ell \\
    &= \sum_{m=1}^{4}w_m^2 + \rho\!\left[\left(\sum_{m=1}^{4}w_m\right)^2 - \sum_{m=1}^{4}w_m^2\right] \\
    &= (1-\rho)\sum_{m=1}^{4}w_m^2
    + \rho\left(\sum_{m=1}^{4}w_m\right)^2.
    \end{aligned}
    $$

    Let $S_w = \sum_{m=1}^{4}w_m$. For $0\le\rho\le 1$, both terms are non-negative immediately; for $-1/3\le\rho<0$, multiplying the inequality $S_w^2 \le 4\sum_{m=1}^{4}w_m^2$ from [§1.1.6](#sec-1-1-6) (by expanding $\sum(w_m - S_w/4)^2 \ge 0$, the same trick as §1.1.6) by negative $\rho$ gives $\rho S_w^2 \ge 4\rho\sum_{m=1}^{4}w_m^2$, so

    $$
    \begin{aligned}
    (1-\rho)\sum_{m=1}^{4}w_m^2 + \rho S_w^2
    &\ge (1-\rho+4\rho)\sum_{m=1}^{4}w_m^2 \\
    &= (1+3\rho)\sum_{m=1}^{4}w_m^2 \ge 0.
    \end{aligned}
    $$

    Thus every $-1/3 \le \rho \le 1$ ensures non-negative power across all weights (generalized in [Chapter 2 §2.5](02_basics-signal-model.md#sec-2-5) and [Appendix A §16.3](16_appendix-symbols-math.md#sec-16-3) as positive semidefiniteness of spatial covariance matrices).

At valid $\rho=-0.2$, Eq. (1-7) gives $P_{v,\mathrm{out}}=0.1$ ($10\ \mathrm{dB}$ gain); this does not break the $6.02\ \mathrm{dB}$ 4-mic WNG limit because negatively correlated noise is not spatially white. At boundary $\rho=-1/3$, ideal four-channel noise sums to zero, yet tiny independent self-noise or gain mismatch immediately breaks such fragile cancellation in hardware. Moreover, diffuse room correlation varies with frequency and spacing ([§2.6](02_basics-signal-model.md#sec-2-6)) rather than staying constant across broadband speech.

<a id="e01-02"></a>

#### E01-02: Is a Quieter Sound Necessarily Cleaner?

Multiply length-4 sequence $[0,1,0,-1]$ uniformly by scale factor $0.5$, computing the mean-square power ratio and level change (dB). If both target speech and noise inside a noisy recording are multiplied by $0.5$, does SNR improve?

**Reference Solution.** Applying Eq. (1-1), squared entries $[0,1,0,1]$ give original mean square $(0+1+0+1)/4 = 0.5$; scaling by $0.5$ yields $[0, 0.5, 0, -0.5]$ with squared sum $0.25 + 0.25 = 0.5$ and mean square $0.5 / 4 = 0.125$.

The power ratio is $0.125 / 0.5 = 0.25$, giving digital level change $10\log_{10}0.25 = 20\log_{10}0.5 \approx -6.02\ \mathrm{dB}$. Note that this is a digital mean-square drop, not calibrated acoustic $\mathrm{dB\ SPL}$. Scaling both target and noise by $0.5$ multiplies $P_s$ and $P_v$ alike by $0.25$, canceling out and leaving SNR unchanged. Listening tests across algorithms should therefore share one common export gain so per-file peak normalization does not disguise true attenuation or gain.

<a id="e01-03"></a>

#### E01-03: How Much Weight Should a Noisier Microphone Receive?

Two channels carry equal-amplitude aligned target speech plus zero-mean mutually uncorrelated noises of powers $P_{v_1}=1$ and $P_{v_2}=4$. Forming linear combination $y = w_1 x_1 + w_2 x_2$ subject to distortionless constraint $w_1 + w_2 = 1$, evaluate output noise power under equal averaging ($w_1=w_2=0.5$) first, then find the optimal weights minimizing output noise power.

**Reference Solution.** Constraint $w_1 + w_2 = 1$ keeps target output equal to $(w_1+w_2)s = s$. Because zero-mean noises are uncorrelated, cross-terms vanish and output noise power equals $w_1^2 P_{v_1} + w_2^2 P_{v_2}$:

- **Equal averaging** ($w_1=w_2=0.5$): Output noise power is $0.5^2\times 1 + 0.5^2\times 4 = 0.25 + 1.00 = 1.25$—worse than using clean microphone 1 alone (noise power $1$).
- **Optimal weighting**: Substituting $w_2 = 1 - w_1$ and completing the square gives

$$
\begin{aligned}
P_{v,\mathrm{out}} &= w_1^2 \cdot 1 + (1-w_1)^2 \cdot 4 \\
&= 5w_1^2 - 8w_1 + 4 \\
&= 5(w_1 - 0.8)^2 + 0.8.
\end{aligned}
$$

Since $5(w_1 - 0.8)^2 \ge 0$, output noise attains its minimum $0.8$ uniquely at $w_1 = 0.8$, $w_2 = 0.2$ (check: $0.8^2\times 1 + 0.2^2\times 4 = 0.64 + 0.16 = 0.8$).

This shows that **a noisier microphone is still useful**: weighting channels inversely to noise variance ($1:1/4 = 4:1$, assigning $0.2$ to mic 2) beats even the cleaner single microphone ($0.8 < 1.0$).

Always state the comparison baseline when citing dB gains: optimal weighting beats equal averaging by $10\log_{10}(1.25/0.8)\approx 1.94\ \mathrm{dB}$, and beats single mic 1 by $10\log_{10}(1/0.8)\approx 0.97\ \mathrm{dB}$. Minimum Variance Distortionless Response (MVDR) beamforming in Chapter 5 extends this idea to complex frequency-domain weights and general spatially correlated noise.

<a id="e01-04"></a>

#### E01-04: Why Cross-Terms Cannot Be Dropped in Short Windows

Given deterministic length-4 sequences $v_1=[1,1,-1,-1]$ and $v_2=[1,-1,1,-1]$, evaluate uncentered Eq. (1-1) channel mean squares $P_1, P_2$, sample product mean $C_{12}$, and equal-average output mean square over all 4 samples first, then over just the leading 3 samples.

**Reference Solution.** For any window length $N$, squaring and averaging $\bigl(v_1[n]+v_2[n]\bigr)/2$ yields the exact identity

$$
\begin{aligned}
P_{\mathrm{avg}} &= \frac{P_1+P_2+2C_{12}}{4}, \\
C_{12} &= \frac{1}{N}\sum_{n=0}^{N-1}v_1[n]v_2[n].
\end{aligned} \tag{1-8}
$$

Here $C_{12}$ is the uncentered sample cross-moment; over the 3-sample prefix $\bar v_1 = \bar v_2 = 1/3 \ne 0$, so $C_{12}$ differs from centered sample covariance. Plugging in both windows:

| Window Slice | Samplewise $v_1[n]v_2[n]$ | $P_1, P_2$ | Cross-Term $C_{12}$ | Equal-Average Sequence | Average Output MS |
|---|---|---|---|---|---|
| All 4 samples ($N=4$) | $[1,-1,-1,1]$ | $1, 1$ | $0$ | $[1,0,0,-1]$ | $2/4=0.5$ |
| First 3 samples ($N=3$) | $[1,-1,-1]$ | $1, 1$ | $-1/3$ | $[1,0,0]$ | $1/3$ |

Checking Eq. (1-8): over $N=4$, $(1+1+0)/4 = 0.5$ ($\approx 3.01\ \mathrm{dB}$ below mic 1); over $N=3$, $(1+1-2/3)/4 = 1/3$ ($\approx 4.77\ \mathrm{dB}$ below mic 1). On finite windows, avoid dropping $2C_{12}$ by appealing to asymptotic zero correlation—shifting slice bounds visibly changes finite-sample cross-terms. Conversely, $C_{12}=0$ over 4 samples only means empirical orthogonality, not statistical independence.

<a id="e01-05"></a>

#### E01-05: Why a One-Sample Misalignment Hurts High Frequencies Much More

At sampling rate $f_s = 16000\ \mathrm{Hz}$, two noiseless equal-amplitude sinusoidal target channels carry $s[n]$ and $1$-sample-delayed $s[n-1]$ (residual misalignment $1/f_s = 62.5\ \mu\mathrm{s}$). Averaging both channels directly without delay compensation, compute target amplitude and mean-square power retention at $f = 1\ \mathrm{kHz}$ vs. $f = 4\ \mathrm{kHz}$.

**Reference Solution.** Denote discrete angular frequency by $\Omega_{\mathrm{d}} = 2\pi f / f_s$ ($\mathrm{rad}/\text{sample}$) and set $s[n] = \cos(\Omega_{\mathrm{d}} n)$. Using the cosine sum-to-product identity with $\alpha = \Omega_{\mathrm{d}} n$ and $\beta = \Omega_{\mathrm{d}}(n-1)$—half-difference $\frac{\pi f}{f_s}$ and half-sum $\Omega_{\mathrm{d}}(n - 0.5)$—simplifies the unaligned average to

$$
\begin{aligned}
y[n] &= \frac{1}{2}\Bigl[\cos(\Omega_{\mathrm{d}} n)
+ \cos\bigl(\Omega_{\mathrm{d}}(n-1)\bigr)\Bigr] \\
&= \cos\!\left(\frac{\pi f}{f_s}\right)
\cos\!\left(\Omega_{\mathrm{d}}\left(n-\frac{1}{2}\right)\right).
\end{aligned} \tag{1-9}
$$

The second cosine shifts the waveform by half a sample relative to channel 1; the leading factor $\cos(\pi f/f_s)$ governs target amplitude retention (positive at $1$ and $4\ \mathrm{kHz}$), squaring to $\cos^2(\pi f/f_s)$ for power retention:

| Target Frequency $f$ | Half-Angle $\pi f/f_s$ | Amplitude Retention | Power Retention | Target Level Loss |
|---|---|---|---|---|
| $1\ \mathrm{kHz}$ | $\pi/16$ | $0.9808$ | $0.9619$ | $-0.17\ \mathrm{dB}$ |
| $4\ \mathrm{kHz}$ | $\pi/4$ | $0.7071$ | $0.5000$ | $-3.01\ \mathrm{dB}$ |

The same $62.5\ \mu\mathrm{s}$ (1-sample) error spans barely one-sixteenth of a cycle at $1\ \mathrm{kHz}$ ($-0.17\ \mathrm{dB}$), yet spans a full quarter-cycle ($90^\circ$) at $4\ \mathrm{kHz}$, halving target power ($-3.01\ \mathrm{dB}$), and cancels completely at the $8\ \mathrm{kHz}$ Nyquist frequency. Causal real-time pipelines cannot advance lagging channel 2; instead, buffering leading channel 1 by 1 sample into $s[n-1]$ restores full amplitude at a 1-sample shared bulk delay.

**Companion Audio Comparison.** The in-repo `alignment_error` audio group synthesizes a $2\ \mathrm{s}$ superposition of $1\ \mathrm{kHz}$ and $4\ \mathrm{kHz}$ tones (peak amplitude $0.18$ each):

- Two-channel misaligned input: [`alignment_array.wav`](../codes/chapters/ch02/audio/alignment_array.wav)
- Uncompensated direct average (muffled $4\ \mathrm{kHz}$ high tone): [`alignment_unaligned.wav`](../codes/chapters/ch02/audio/alignment_unaligned.wav)
- Delay-aligned average after 1-sample buffer on leading mic: [`alignment_aligned.wav`](../codes/chapters/ch02/audio/alignment_aligned.wav)
- Clean reference sharing the 1-sample bulk delay: [`alignment_reference.wav`](../codes/chapters/ch02/audio/alignment_reference.wav)

Comparing the second and third clips makes the weaker $4\ \mathrm{kHz}$ component clearly audible. Steady-state measurements on the exported audio over $[0.1, 1.9)\ \mathrm{s}$ give $-0.17\ \mathrm{dB}$ at $1\ \mathrm{kHz}$ and $-3.01\ \mathrm{dB}$ at $4\ \mathrm{kHz}$ (with the aligned clip matching the reference sample for sample), agreeing closely with Eq. (1-9).

<a id="e01-06"></a>

#### E01-06: With a Head vs. Without a Head—How Much Does ITD Change?

Using spherical-head Eq. (1-5) and unobstructed free-field two-point Eq. (1-6) with $a=0.0875\ \mathrm{m}$ ($2a=0.175\ \mathrm{m}$) and $c=343\ \mathrm{m/s}$, evaluate theoretical ITDs at $0^\circ$, $1^\circ$, $30^\circ$, and $90^\circ$, state the sign rule for negative left-side bearings, and express the $90^\circ$ spherical-head maximum delay in sample periods at $16\ \mathrm{kHz}$.

**Reference Solution.** Convert degrees to radians via $\pi/180$ first. At $\theta=30^\circ=\pi/6\ \mathrm{rad}$ with $\sin 30^\circ=0.5$, the spherical-head formula gives $(0.0875/343)(\pi/6 + 0.5) \approx 261.122\ \mu\mathrm{s}$, whereas the free-field pair gives $(0.175/343)\times 0.5 \approx 255.102\ \mu\mathrm{s}$. Across all four bearings:

| Source Azimuth $\theta$ | Rigid Spherical Head ITD (Eq. (1-5)) | Free-Field Two-Point ITD (Eq. (1-6)) |
|---|---|---|
| $0^\circ$ | $0.000\ \mu\mathrm{s}$ | $0.000\ \mu\mathrm{s}$ |
| $1^\circ$ | $8.905\ \mu\mathrm{s}$ | $8.904\ \mu\mathrm{s}$ |
| $30^\circ$ | $261.122\ \mu\mathrm{s}$ | $255.102\ \mu\mathrm{s}$ |
| $90^\circ$ | $655.815\ \mu\mathrm{s}$ | $510.204\ \mu\mathrm{s}$ |

Because both $\theta$ and $\sin\theta$ are odd functions, moving to $-\theta$ on the left keeps the magnitude identical and makes the ITD negative. At $f_s = 16\ \mathrm{kHz}$, $655.815\ \mu\mathrm{s}$ equals $0.000655815 \times 16000 \approx 10.493$ sample periods.

Rounding a known delay to the nearest sample introduces at most half a sample of quantization error. A real recording also introduces estimation error. [Chapter 4 §4.2](04_doa-estimation.md#sec-4-2) shows how to estimate delays between samples. [Exercise E02-20](02_basics-signal-model.md#e02-20) shows how to apply the compensation.

The $\approx 146\ \mu\mathrm{s}$ gap at $90^\circ$ also reminds us that flush-mounting microphones on a baffled enclosure versus suspending them in open air requires matching the physical array manifold.

<a id="e01-07"></a>

#### E01-07: How Much About SNR Can Total Mixture Power Actually Tell Us?

Fix length-4 target $s=[1,-1,1,-1]$ and superpose three known interferers: $v=[1,1,-1,-1]$, $v=s$, and $v=-s$. For each case, evaluate $P_s$, $P_v$, sample product mean $C_{sv}$, and mixture mean-square power $P_x$ of $x=s+v$: when all three share component $\mathrm{SNR} = 0\ \mathrm{dB}$, must total mixture power $P_x$ be the same?

Conversely, given *only* observed mixture $x=[2,0,-2,0]$, Proposal A claims $s=x/2, v=x/2$ while Proposal B claims $s=3x/4, v=x/4$: do both decompositions reconstruct the same $x$, and do they report the same SNR?

**Reference Solution.**

**Step 1: Expand squared mixture power completely.** Applying Eq. (1-1) across $N$ real samples yields the exact mixture-power identity:

$$
\begin{aligned}
P_x &= \frac{1}{N}\sum_{n=0}^{N-1}\bigl(s[n]+v[n]\bigr)^2
= P_s + P_v + 2C_{sv}, \\
C_{sv} &= \frac{1}{N}\sum_{n=0}^{N-1}s[n]v[n].
\end{aligned} \tag{1-10}
$$

Here $C_{sv}$ is the uncentered target–interference cross-moment within one channel (distinct from inter-channel noise cross-moment $C_{12}$ in E01-04). Total mixture power equals $P_s + P_v$ if and only if $C_{sv}=0$.

**Step 2: Identical component SNR, sharply different mixture power.** Across all three cases, $s^2$ and $v^2$ equal $[1,1,1,1]$, giving $P_s = P_v = 1$ and component $\mathrm{SNR} = 0\ \mathrm{dB}$, yet $C_{sv}$ varies from $+1$ to $-1$:

| Interferer $v$ | Samplewise $s[n]v[n]$ | Cross-Term $C_{sv}$ | Mixture $x=s+v$ | Mixture MS $P_x$ |
|---|---|---|---|---|
| $[1,1,-1,-1]$ | $[1,-1,-1,1]$ | $0$ | $[2,0,0,-2]$ | $1+1+0=2$ |
| $v=s$ (in-phase) | $[1,1,1,1]$ | $1$ | $[2,-2,2,-2]$ | $1+1+2=4$ |
| $v=-s$ (anti-phase) | $[-1,-1,-1,-1]$ | $-1$ | $[0,0,0,0]$ | $1+1-2=0$ |

In the bottom row, anti-phase interference reduces the mixture to complete silence ($P_x=0$)—not because noise was cleaned out, but because target and interferer canceled each other completely.

**Step 3: From one observed mixture alone, component decomposition is non-unique.** Given $x=[2,0,-2,0]$ ($P_x = (4+0+4+0)/4 = 2$):

- **Proposal A** ($s=v=[1,0,-1,0]$): $P_s = P_v = 0.5$, $C_{sv} = 0.5$, checking $0.5 + 0.5 + 2\times 0.5 = 2$, with $\mathrm{SNR} = 1$ ($0\ \mathrm{dB}$).
- **Proposal B** ($s=[1.5,0,-1.5,0]$, $v=[0.5,0,-0.5,0]$): sums sample for sample to $[2,0,-2,0]$ with $P_s = 1.125$, $P_v = 0.125$, $C_{sv} = 0.375$, and $P_x = 2$, yet reports linear $\mathrm{SNR} = 9$ ($\approx 9.54\ \mathrm{dB}$).

Thus **total mixture energy before and after processing cannot uniquely determine true SNR gain**. Simulation benchmarks evaluate separately stored components ([Chapter 10 §10.5](10_engineering-practice.md#sec-10-5)), while field evaluations pair speech/silence segmentation cautiously with listening tests.

<a id="e01-08"></a>

#### E01-08: Half the Amplitude on the Left—What Is the ILD?

Under our right-minus-left convention over a shared window and calibration scale, suppose right RMS amplitude is $A_R = 0.4$ and left RMS amplitude is $A_L = 0.2$. Compute ILD via both amplitude and power ratios; re-evaluate ILD after scaling both channels by $0.5$ vs. scaling only the right channel by $0.5$; finally, verify on five synthetic stereo WAVs whether earlier right-ear arrival and louder right-ear level must occur together.

**Reference Solution.**

**Step 1: Connecting RMS amplitude ratio and mean-square power ratio.** With mean-square powers $P_L, P_R$ and RMS amplitudes $A_L = \sqrt{P_L}$, $A_R = \sqrt{P_R}$ under a common positive reference $A_0$ ($A_L, A_R > 0$), subtracting levels cancels $A_0$:

$$
\mathrm{ILD} = L_R - L_L
= 20\log_{10}\frac{A_R}{A_L}
= 10\log_{10}\frac{P_R}{P_L}. \tag{1-11}
$$

Matched left and right microphone sensitivities are needed for digital level differences to reflect true spatial level differences.

**Step 2: Verifying $20\log_{10}$ vs. $10\log_{10}$ consistency.** Amplitude ratio $A_R/A_L = 0.4/0.2 = 2$ yields $\mathrm{ILD} = 20\log_{10}2 \approx +6.02\ \mathrm{dB}$; squaring to powers $P_R = 0.16$ and $P_L = 0.04$ gives ratio $4$ and $10\log_{10}4 \approx +6.02\ \mathrm{dB}$, matching identically. Watch out for the common slip of plugging amplitude ratio $2$ into $10\log_{10}2 \approx 3.01\ \mathrm{dB}$.

**Step 3: Common scaling vs. unilateral gain mismatch.** Scaling both channels by $0.5$ leaves the ratio at $2$ ($\mathrm{ILD} = +6.02\ \mathrm{dB}$); scaling only the right channel by $0.5$ equalizes both RMS values to $0.2$ and zeroes $\mathrm{ILD}$. In general, unlinked per-channel preamp or Automatic Gain Control (AGC) gains $g_L, g_R$ inject a bias of $20\log_{10}(g_R/g_L)$, which is why binaural devices and arrays link gains across channels rather than running independent per-channel AGCs.

**Step 4: Independent manipulation of ITD and ILD with PCM readback.** We synthesize a $2\ \mathrm{s}$ ($f_s = 16000\ \mathrm{Hz}$) four-tone source $s[n]$ combining $500$, $800$, $1300$, and $2400\ \mathrm{Hz}$ at peak $0.08$ each with $20\ \mathrm{ms}$ onset/offset ramps, then generate five stereo audio clips via integer delay plus gain:

$$
\begin{aligned}
x_L[n] &= g_L s[n-d_L], &
x_R[n] &= g_R s[n-d_R], \\
\tau &= \frac{d_L-d_R}{f_s}, &
f_s &= 16000\ \mathrm{Hz}.
\end{aligned} \tag{1-12}
$$

Fixing $d_R = 0$ and setting $d_L \in \{0, 8\}$ samples ($8/16000 = +500\ \mu\mathrm{s}$), each clip keeps $32008$ frames to preserve the delay tail. Listen at low volume over L/R-verified headphones:

| Stereo Audio Sample (Left Ch. 0, Right Ch. 1) | Left Delay $d_L$ | Gains $g_L, g_R$ | Analytical ITD | Analytical ILD |
|---|---|---|---|---|
| [Reference: diotic in-phase, equal level](../codes/chapters/ch01/binaural_audio/reference.wav) | $0$ | $1, 1$ | $0\ \mu\mathrm{s}$ | $0.00\ \mathrm{dB}$ |
| [Pure ITD shift](../codes/chapters/ch01/binaural_audio/itd_only.wav) | $8$ | $1, 1$ | $+500\ \mu\mathrm{s}$ | $0.00\ \mathrm{dB}$ |
| [Pure ILD shift](../codes/chapters/ch01/binaural_audio/ild_only.wav) | $0$ | $0.5, 1$ | $0\ \mu\mathrm{s}$ | $+6.02\ \mathrm{dB}$ |
| [Congruent cues (both right)](../codes/chapters/ch01/binaural_audio/consistent.wav) | $8$ | $0.5, 1$ | $+500\ \mu\mathrm{s}$ | $+6.02\ \mathrm{dB}$ |
| [Conflicting cues (time right, level left)](../codes/chapters/ch01/binaural_audio/conflicting.wav) | $8$ | $1, 0.5$ | $+500\ \mu\mathrm{s}$ | $-6.02\ \mathrm{dB}$ |

In `consistent.wav`, the right ear leads by $+500\ \mu\mathrm{s}$ *and* is $+6.02\ \mathrm{dB}$ louder; in `conflicting.wav`, the right ear still leads while the left ear is $6.02\ \mathrm{dB}$ louder, making time–intensity trading clearly audible over headphones.

Steady-state measurements on these five exported files (analytical mean square $0.0128$ at gain $1$ and $0.0032$ at gain $0.5$) confirm ITDs of $0\ \mu\mathrm{s}$ or $+500\ \mu\mathrm{s}$ and ILDs of $0.00\ \mathrm{dB}$ or $\pm 6.02\ \mathrm{dB}$, matching theory. See the [binaural audio parameter manifest](../codes/chapters/ch01/binaural_audio/MANIFEST.json) and [binaural-cue core implementation](../codes/chapters/ch01/core/binaural_cues.py).

<a id="e01-09"></a>

#### E01-09: Preserving the Target Unchanged—Why Does Self-Noise Still Blow Up?

Given aligned two-microphone inputs $x_1 = s + v_1$ and $x_2 = s + v_2$ ($P_s > 0$) with zero-mean uncorrelated unit-power self-noises ($\mathbb{E}[v_1 v_2]=0$, $\mathbb{E}[v_1^2]=\mathbb{E}[v_2^2]=1$), evaluate target gain, output noise power, linear WNG, and $\mathrm{WNG}_{\mathrm{dB}}$ for $(w_1, w_2) = (0.5, 0.5)$ vs. $(w_1, w_2) = (2, -1)$, explaining why a negative weight fails to subtract independent noise power.

**Reference Solution.**

**Step 1: Check distortionless target preservation.** Output $y = (w_1+w_2)s + w_1 v_1 + w_2 v_2$ satisfies $0.5 + 0.5 = 1$ and $2 + (-1) = 1$, keeping target $s$ at output power $P_s$ in both cases.

**Step 2: Expand squared output noise power.** Because $\mathbb{E}[v_1 v_2]=0$, the cross-term vanishes and output noise power equals the sum of squared weights:

$$
\begin{aligned}
P_{v,\mathrm{out}} &= \mathbb{E}\bigl[(w_1 v_1 + w_2 v_2)^2\bigr]
= w_1^2 + w_2^2, \\
\mathrm{WNG} &= \frac{P_s/(w_1^2+w_2^2)}{P_s/1}
= \frac{1}{w_1^2+w_2^2}, \\
\mathrm{WNG}_{\mathrm{dB}} &= 10\log_{10}\mathrm{WNG}.
\end{aligned} \tag{1-13}
$$

Evaluating Eq. (1-13) across both weight pairs:

| Weight Pair $(w_1, w_2)$ | Target Gain $w_1+w_2$ | Output Noise Power $w_1^2+w_2^2$ | Linear WNG | $\mathrm{WNG}_{\mathrm{dB}}$ |
|---|---|---|---|---|
| $(0.5, 0.5)$ | $0.5+0.5=1$ | $0.5^2+0.5^2=0.5$ | $1/0.5=2$ | $+3.01\ \mathrm{dB}$ |
| $(2, -1)$ | $2-1=1$ | $2^2+(-1)^2=5$ | $1/5=0.2$ | $-6.99\ \mathrm{dB}$ |

**Step 3: Why a minus sign cancels coherent signals yet adds independent noise.** Under $(2, -1)$, identical target waveforms satisfy $2s - 1s = s$; independent thermal noises $v_1$ and $v_2$, however, never oppose each other when inverted, so $(-1)^2 = +1$ adds to $2^2 = 4$, quintupling output self-noise.

Negative $\mathrm{WNG}_{\mathrm{dB}} \approx -6.99\ \mathrm{dB}$ means nearly $7\ \mathrm{dB}$ of SNR degradation relative to one microphone—the core physical price paid by compact differential and superdirective beamformers in Chapter 5 whenever large opposing weights subtract interference.

<a id="e01-10"></a>

#### E01-10: When Source Timbre Changes, How Does Binaural ILD Change?

> **[★★ Advanced]**: Uses complex phasors and frequency responses; pair with [Chapter 0 §0.2.2 (Gate 1B)](00_math-foundations.md#sec-0-2-2).

Unlike the flat gains in E01-08, fix two-tap Finite Impulse Response (FIR) filters $h_L=[1, 0.5]$ and $h_R=[1, -0.5]$ at $f_s = 16000\ \mathrm{Hz}$, giving $y_L[n]=s[n]+0.5s[n-1]$ and $y_R[n]=s[n]-0.5s[n-1]$, and feed two $1\ \mathrm{kHz} + 7\ \mathrm{kHz}$ dual-tone sources:

- **Flat source `flat`**: peak amplitudes $(0.1, 0.1)$ at $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$;
- **Tilted source `tilted`**: peak amplitudes $(0.12, 0.04)$ (stronger low frequency, weaker high frequency).

Complete three tasks: (1) derive $H_L(f), H_R(f)$ and compute per-bin right-minus-left $\mathrm{ILD}(f)$ and $\mathrm{IPD}(f)$ at $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$; (2) compute broadband mean-square powers and total $\mathrm{ILD}$ for `flat` vs. `tilted`, explaining why per-bin cues stay invariant while broadband $\mathrm{ILD}$ shifts sharply; and (3) identify the two zero-locus failure boundaries when dividing out the source spectrum.

**Reference Solution.**

**Step 1: Two-tap frequency responses via Euler's formula and time shift.** Denote discrete angular frequency by $\Omega_{\mathrm{d}} = 2\pi f / f_s$. Under forward Fourier kernel $e^{-\mathrm{j}\Omega_{\mathrm{d}} n}$, delaying $s[n-1]$ by 1 sample multiplies $S(f)$ by $e^{-\mathrm{j}\Omega_{\mathrm{d}}}$, yielding output spectra $Y_L(f), Y_R(f)$ and squared magnitude responses:

$$
\begin{aligned}
H_L(f) &= 1 + 0.5e^{-\mathrm{j}\Omega_{\mathrm{d}}}, &
H_R(f) &= 1 - 0.5e^{-\mathrm{j}\Omega_{\mathrm{d}}}, \\
Y_L(f) &= S(f)H_L(f), &
Y_R(f) &= S(f)H_R(f), \\
|H_L(f)|^2 &= 1.25 + \cos\Omega_{\mathrm{d}}, &
|H_R(f)|^2 &= 1.25 - \cos\Omega_{\mathrm{d}}.
\end{aligned} \tag{1-14}
$$

Multiplying $H_L(f)$ by its complex conjugate verifies the bottom row:

$$
\begin{aligned}
|H_L(f)|^2
&= \bigl(1+0.5e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr)
\bigl(1+0.5e^{\mathrm{j}\Omega_{\mathrm{d}}}\bigr) \\
&= 1 + 0.25 + 0.5\bigl(e^{-\mathrm{j}\Omega_{\mathrm{d}}}
+ e^{\mathrm{j}\Omega_{\mathrm{d}}}\bigr) \\
&= 1.25 + \cos\Omega_{\mathrm{d}}.
\end{aligned}
$$

Replacing $+0.5$ with $-0.5$ gives $|H_R(f)|^2 = 1.25 - \cos\Omega_{\mathrm{d}}$. Since $|\cos\Omega_{\mathrm{d}}|\le 1$, both power gains remain strictly inside $[0.25, 2.25]$.

**Step 2: Canceling unknown source spectrum at active bins.** Whenever $S(f)\ne 0$ and $H_L(f), H_R(f)\ne 0$, the binaural complex ratio $B_{RL}(f)$ cancels unknown $S(f)$ cleanly:

$$
\begin{aligned}
B_{RL}(f) &= \frac{Y_R(f)}{Y_L(f)} = \frac{H_R(f)}{H_L(f)}, \\
\mathrm{ILD}(f) &= 20\log_{10}|B_{RL}(f)|, \quad
\mathrm{IPD}(f) = \arg B_{RL}(f).
\end{aligned} \tag{1-15}
$$

Here $\mathrm{ILD}(f)$ is in $\mathrm{dB}$ and $\mathrm{IPD}(f) \in [-\pi, \pi)$ is the principal argument ($Y_R/Y_L$ and cross-spectrum $Y_R Y_L^*$ differ only by positive real $|Y_L|^2$ and share the same phase). Rationalizing $B_{RL}(f)$ by multiplying top and bottom by $(1 + 0.5e^{\mathrm{j}\Omega_{\mathrm{d}}})$ and using Euler's identity $e^{\mathrm{j}\Omega_{\mathrm{d}}}-e^{-\mathrm{j}\Omega_{\mathrm{d}}} = 2\mathrm{j}\sin\Omega_{\mathrm{d}}$ yields

$$
\begin{aligned}
B_{RL}(f)
&= \frac{\bigl(1-0.5e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr)\bigl(1+0.5e^{\mathrm{j}\Omega_{\mathrm{d}}}\bigr)}
{|1+0.5e^{-\mathrm{j}\Omega_{\mathrm{d}}}|^2} \\
&= \frac{1 - 0.25 + 0.5\bigl(e^{\mathrm{j}\Omega_{\mathrm{d}}}-e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr)}
{1.25 + \cos\Omega_{\mathrm{d}}} \\
&= \frac{0.75 + \mathrm{j}\sin\Omega_{\mathrm{d}}}
{1.25 + \cos\Omega_{\mathrm{d}}}.
\end{aligned}
$$

Because $1.25 + \cos\Omega_{\mathrm{d}} > 0$ and the real part $0.75 > 0$ (general quadrants require two-argument `atan2`), per-bin phase simplifies to $\mathrm{IPD}(f) = \arctan(\sin\Omega_{\mathrm{d}} / 0.75)$.

Evaluating at $f_1 = 1\ \mathrm{kHz}$ ($\Omega_{\mathrm{d}}=\pi/8$) and $f_2 = 7\ \mathrm{kHz}$ ($\Omega_{\mathrm{d}}=7\pi/8$): opposite cosines ($\pm 0.9239$) swap left/right gains and negate per-bin ILD, whereas identical sines ($0.3827$) produce the identical IPD $+27.03^\circ$:

| Frequency $f$ | Left Power Gain $\lvert H_L(f)\rvert^2$ | Right Power Gain $\lvert H_R(f)\rvert^2$ | Analytical Bin ILD | Analytical Bin IPD (R − L) |
|---|---|---|---|---|
| $1\ \mathrm{kHz}$ | $2.1739$ | $0.3261$ | $-8.24\ \mathrm{dB}$ | $+27.03^\circ$ |
| $7\ \mathrm{kHz}$ | $0.3261$ | $2.1739$ | $+8.24\ \mathrm{dB}$ | $+27.03^\circ$ |

Because this dispersive two-tap pair is not a pure delay, $\mathrm{IPD}(f)$ does not obey $2\pi f\tau$ and cannot be divided by $2\pi f$ to infer a single geometric delay.

**Step 3: Broadband total ILD remains weighted by source spectrum.** Over an integer-period steady-state window, $1\ \mathrm{kHz}$ and $7\ \mathrm{kHz}$ are orthogonal. With per-tone input mean square $P_{s,k} = A_{f_k}^2/2$, left broadband power is $P_L = P_{s,1}|H_L(f_1)|^2 + P_{s,2}|H_L(f_2)|^2$ (and likewise for $P_R$):

- **Flat source `flat`**: each tone has input MS $0.1^2/2 = 0.005$, giving $P_L = P_R = 0.005\times(2.1739 + 0.3261) = 0.0125$ and broadband ILD $0.00\ \mathrm{dB}$.
- **Tilted source `tilted`**: input MS shifts to $0.12^2/2 = 0.0072$ and $0.04^2/2 = 0.0008$; with $h_L, h_R$ unchanged, concentrating energy at $1\ \mathrm{kHz}$ (where left gain dominates) gives

$$
\begin{aligned}
P_L &= 0.0072\times 2.1739 + 0.0008\times 0.3261 \approx 0.01591, \\
P_R &= 0.0072\times 0.3261 + 0.0008\times 2.1739 \approx 0.00409,
\end{aligned}
$$

shifting broadband ILD to $10\log_{10}(P_R / P_L) \approx \mathbf{-5.90\ \mathrm{dB}}$. Changing source timbre leaves per-bin ratio $H_R(f)/H_L(f)$ unchanged while shifting broadband ILD substantially, and arithmetic averaging of per-bin dB values does not generally give broadband ILD.

**Companion Audio Comparison.** Comparing the second and fourth clips over headphones makes the leftward image shift clearly audible. Steady-state measurements confirm broadband ILDs of $0.00\ \mathrm{dB}$ and $-5.90\ \mathrm{dB}$, with per-bin ILD and IPD remaining at $\mp 8.24\ \mathrm{dB}$ and $+27.03^\circ$ (implementation in the [spectral-cue core module](../codes/chapters/ch01/core/spectral_cues.py)):

- Flat-spectrum mono source: [`flat_source.wav`](../codes/chapters/ch01/spectral_audio/flat_source.wav)
- Flat-spectrum stereo output (broadband ILD $\approx 0\ \mathrm{dB}$): [`flat_stereo.wav`](../codes/chapters/ch01/spectral_audio/flat_stereo.wav)
- Tilted-spectrum mono source: [`tilted_source.wav`](../codes/chapters/ch01/spectral_audio/tilted_source.wav)
- Tilted-spectrum stereo output (broadband ILD $\approx -5.90\ \mathrm{dB}$): [`tilted_stereo.wav`](../codes/chapters/ch01/spectral_audio/tilted_stereo.wav)
- Asset verification manifest: [spectral audio parameter manifest](../codes/chapters/ch01/spectral_audio/MANIFEST.json)

**Step 4: Zero-locus failure boundaries.** Eq. (1-15) breaks down at two zero loci: **source spectral nulls ($S(f)=0$)**, where both channels vanish into $0/0$ and require energy well above the noise floor; and **channel transfer zeros ($H_L(f)=0$ or $H_R(f)=0$)**—for example, $h_L=[1, 1]$ and $h_R=[1, -1]$ zero $H_L$ at Nyquist ($\mathrm{ILD}\to +\infty$) and $H_R$ at DC ($\mathrm{ILD}\to -\infty$), erasing phase references simultaneously. Even with accurate $B_{RL}(f)$, mapping back to azimuth still requires a calibrated array manifold ([§3.4](03_array-geometry.md#sec-3-4)).

<a id="e01-11"></a>

#### E01-11: Silicon MEMS dBA SNR Trap and Differential Low-Frequency Self-Noise Budget

> **[★★ Advanced]**: Connects the A-weighting table of [§1.1.5](#sec-1-1-5) to compact differential equalization; best revisited after [Chapter 3 Worked Example 3-1](03_array-geometry.md#sec-3-1-2) and [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1).

Hardware selection often encounters a reversal in which a MEMS microphone with a *higher* datasheet $\mathrm{dB(A)}$ SNR sounds *noisier* once mounted on a compact array, implemented in `iec61672_a_weighting` and `differential_1f_noise_budget` inside the [spatial-coherence and A-weighting core module](../codes/chapters/ch01/core/spatial_coherence_and_dba.py).

Suppose `Mic A` has flat unweighted self-noise PSD $S_A(f) = S_0$, while `Mic B` halves high-frequency thermal noise but adds $1/f$ flicker noise with corner frequency $f_{\mathrm{c}} = 1000\ \mathrm{Hz}$, $S_B(f) = 0.5\,S_0(1 + 1000/f)$. Work through three calculations:

1. Evaluate the unweighted self-noise ratio at $100\ \mathrm{Hz}$;
2. Compute the A-weighted total self-noise ratio over the $[50, 8000]\ \mathrm{Hz}$ wideband grid ($10\ \mathrm{Hz}$ step, $796$ bins) and compare against the full IEC 61672-1 band $[20, 20000]\ \mathrm{Hz}$;
3. Mount two identical sensors into a $d = 1\ \mathrm{cm}$ endfire first-order differential array ($c = 343\ \mathrm{m/s}$), derive the distortionless-equalized output self-noise PSD, and compare `Mic B` vs. `Mic A` across $[100, 4000]\ \mathrm{Hz}$ under continuous asymptotic integration vs. exact $10\ \mathrm{Hz}$ discrete summation.

**Reference Solution.**

**Step 1: IEC 61672-1 A-weighting and endfire first-order differential equalization.** IEC 61672-1 defines A-weighting via four pole frequencies $f_1 = 20.598997\ \mathrm{Hz}$, $f_2 = 107.65265\ \mathrm{Hz}$, $f_3 = 737.86223\ \mathrm{Hz}$, and $f_4 = 12194.217\ \mathrm{Hz}$, normalized to $0\ \mathrm{dB}$ at $1000\ \mathrm{Hz}$. At $1000\ \mathrm{Hz}$, $R_{\mathrm{A}}(1000) \approx 0.7944$, giving an offset of $\approx +2.000\ \mathrm{dB}$.

For an endfire two-mic rear-null differential pair spaced at $d$ (see [Chapter 3 Worked Example 3-1](03_array-geometry.md#sec-3-1-2) and [Chapter 5 §5.3.1](05_beamforming.md#sec-5-3-1)), place **mic 1 in front and mic 2 behind**, with one-way electrical angle $\phi_{\mathrm{d}} = 2\pi f d / c$. Referenced to mic 1 ($a_1=1$), a forward target reaches mic 2 delayed ($a_2^{\mathrm{tar}} = e^{-\mathrm{j}\phi_{\mathrm{d}}}$), whereas a $180^\circ$ rear interferer reaches mic 2 earlier ($a_2^{\mathrm{rear}} = e^{+\mathrm{j}\phi_{\mathrm{d}}}$).

Delaying mic 2 by $e^{-\mathrm{j}\phi_{\mathrm{d}}}$ and subtracting from mic 1 ($x_1 - e^{-\mathrm{j}\phi_{\mathrm{d}}}x_2$) nulls rear interference identically ($1 - e^{-\mathrm{j}\phi_{\mathrm{d}}}e^{+\mathrm{j}\phi_{\mathrm{d}}} = 0$). Factoring out the half-angle phasor gives forward gain $g_{\mathrm{tar}} = 1 - e^{-\mathrm{j}2\phi_{\mathrm{d}}} = e^{-\mathrm{j}\phi_{\mathrm{d}}}\bigl(e^{\mathrm{j}\phi_{\mathrm{d}}}-e^{-\mathrm{j}\phi_{\mathrm{d}}}\bigr) = 2\mathrm{j}e^{-\mathrm{j}\phi_{\mathrm{d}}}\sin\phi_{\mathrm{d}}$, so $|g_{\mathrm{tar}}|^2 = 4\sin^2\phi_{\mathrm{d}}$. Subtracting two uncorrelated identically distributed sensor self-noises doubles raw noise PSD to $2 S_{vv}(f)$; dividing by $g_{\mathrm{tar}}$ for distortionless forward gain divides noise PSD by $4\sin^2\phi_{\mathrm{d}}$, canceling the factor of $2$:

$$
\begin{aligned}
R_{\mathrm{A}}(f)
&= \frac{f_4^2 f^4}{(f^2+f_1^2)(f^2+f_4^2)} \\
&\quad \times \frac{1}{\sqrt{(f^2+f_2^2)(f^2+f_3^2)}}, \\
A(f) &= 20\log_{10}R_{\mathrm{A}}(f)
- 20\log_{10}R_{\mathrm{A}}(1000), \\
S_{vv,\mathrm{out}}(f)
&= \frac{S_{vv}(f)}{2\sin^2(2\pi f d/c)}.
\end{aligned} \tag{1-16}
$$

Denominator $2\sin^2(2\pi f d/c)$ is precisely the narrowband linear $\mathrm{WNG}(f)$ of the endfire first-order differential pair. At spatial-aliasing frequencies $f = k c/(2d)$ where $\sin(2\pi f d/c)=0$, the forward target coincides with the rear null and inverse equalization diverges.

**Step 2: Comparing datasheet $\mathrm{dB(A)}$ advantage against differential speech-band penalty.** Substituting $S_A(f)=S_0$ and $S_B(f)=0.5 S_0(1+1000/f)$:

- **Unweighted $100\ \mathrm{Hz}$ noise & differential boost**: At $100\ \mathrm{Hz}$, $S_B(100)/S_A(100) = 0.5\times(1+10) = 5.5$ (`Mic B` is $+7.40\ \mathrm{dB}$ noisier). Meanwhile, at $d = 0.01\ \mathrm{m}$, $100\ \mathrm{Hz}$ linear WNG is $2\sin^2(2\pi/343) \approx 0.000671$ ($-31.73\ \mathrm{dB}$, boosting self-noise $\approx 1490\times$), rising to $0.06636$ ($-11.78\ \mathrm{dB}$) at $1000\ \mathrm{Hz}$—nearly a $20\ \mathrm{dB}$ ($19.95\ \mathrm{dB}$) swing over one decade.
- **The A-weighted datasheet illusion**: On $[50, 8000]\ \mathrm{Hz}$ ($10\ \mathrm{Hz}$ step, $796$ bins), `Mic B` approaches $0.5 S_0$ across heavily weighted $1\text{--}8\ \mathrm{kHz}$ while A-weighting suppresses its low-frequency $1/f$ rise, yielding $0.6926\times$ the weighted noise of `Mic A`—a **$+1.59\ \mathrm{dB}$ higher datasheet A-weighted SNR ($\mathrm{dB(A)}$)**. Across full audio $[20, 20000]\ \mathrm{Hz}$, the wider high-frequency region drops the weighted noise ratio to $0.6434$, widening `Mic B`'s headline lead to **$+1.91\ \mathrm{dB}$** (e.g., $66.9\ \mathrm{dB(A)}$ vs. $65.0\ \mathrm{dB(A)}$).
- **Differential output noise across $[100, 4000]\ \mathrm{Hz}$**: For $2\pi f d/c \ll 1$, $\sin(2\pi f d/c) \approx 2\pi f d/c$ cancels common geometry factors in the ratio; using antiderivatives $\int f^{-2}\,\mathrm{d}f = -f^{-1}$ and $\int f^{-3}\,\mathrm{d}f = -\frac{1}{2}f^{-2}$ (giving $1000\times\frac{1}{2}=500$) yields exact rational asymptotic integrals:

$$
\begin{aligned}
I_A &= \int_{100}^{4000} f^{-2}\,\mathrm{d}f
= \frac{1}{100} - \frac{1}{4000} = \frac{39}{4000}, \\
I_B &= 0.5\int_{100}^{4000}
\bigl(f^{-2} + 1000 f^{-3}\bigr)\,\mathrm{d}f \\
&= 0.5\left[\frac{39}{4000}
+ 500\left(\frac{1}{10^4} - \frac{1}{1.6\times 10^7}\right)\right] \\
&= \frac{1911}{64000}, \\
\frac{I_B}{I_A} &= \frac{1911/64000}{39/4000}
= \frac{1911}{624} \\
&= \frac{49}{16} = 3.0625.
\end{aligned}
$$

Taking logarithms yields a continuous asymptotic penalty of $10\log_{10}(49/16) = 20\log_{10}(7/4) \approx +4.86\ \mathrm{dB}$. Summing exact $\sin^2$ Eq. (1-16) across all $391$ discrete $10\ \mathrm{Hz}$ bins in $[100, 4000]\ \mathrm{Hz}$ weights the steeper $f^{-3}$ left endpoint at $100\ \mathrm{Hz}$ slightly more heavily, yielding power ratio $3.179$ (**$+5.02\ \mathrm{dB}$ worse**).

In short, a capsule leading on the datasheet by $1.6\text{--}1.9\ \mathrm{dB(A)}$ ends up roughly $5\ \mathrm{dB}$ noisier on a $1\ \mathrm{cm}$ differential array—a net swing of nearly $7\ \mathrm{dB}$.

---

> 📄 Page Info: 5 figures | [Back to Overview](00_overview.md)
