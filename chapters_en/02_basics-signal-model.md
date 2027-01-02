🌐 [简体中文](../chapters/02_basics-signal-model.md) ｜ **English**

> Chapter 2 · [Overview](00_overview.md) | Previous: [Chapter 1](01_problem-definition.md) | Next: [Chapter 3](03_array-geometry.md) · Math prerequisite: [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2)

---

## 2. Basics: What Happens When Sound Reaches an Array

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the G03 real-hardware and resampling clinic below, then follow §2.1–§2.6 in sequence (on a first pass, skim the physical takeaways of `[★★ Advanced]` sections §2.4.4, §2.5.3, §2.5.4, and §2.7). **Speech or DSP engineers** can jump straight to [§2.3.3 Core Checkpoint 1 (why conjugate transpose is required)](#sec-2-3-3), [§2.4.4 ISM/ESS algorithms](#sec-2-4-4), [§2.5.1 STFT/WOLA/CTF canonical reference](#sec-2-5-1), [§2.5.4 OAS/EMA covariance estimation](#sec-2-5-4), and [§2.7.3 neural sound-field frontiers](#sec-2-7-3).
> - **Three Time Tiers**: **Skim 30 min** (listen to G03/R01 and master both canonical baselines plus Core Checkpoint 1) | **Deep Read 95 min** (work near/far-field, ISM/ESS, CTF, OAS, and RMB examples by hand) | **Hands-On 130 min** (run Toy 02 and Toy 03 in real-audio mode and solve core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 1](01_problem-definition.md) alignment intuition and [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2) complex phasors. This chapter fixes two book-wide baselines—the **far-field distance $r_F=2D^2/\lambda$** and **STFT/WOLA/COLA with unified `[k,\ell]` indexing**—and derives five core algorithms spanning ISM, ESS, WOLA-CTF, diffuse-field/OAS shrinkage, and neural sound fields. [Chapter 3](03_array-geometry.md) next maps these models onto 1D/2D/3D array geometries and factory calibration.

### Opening 30-Second Real-Audio Check: Can You Hear Half a Sample of Delay?

Array algorithms encode source direction inside microsecond arrival-time offsets and channel polarity. Lower your volume and compare these four physical-recording clips from **Real-Audio Clinic G03**, sourced directly from adjacent physical microphones of the [LOCATA corpus](https://doi.org/10.5281/zenodo.3630471) Task 1 DICIT array recorded at $48\ \mathrm{kHz}$ (downsampled to $16\ \mathrm{kHz}$ with shared export gain $24.22$; full provenance and licenses in the [real-audio clinic notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

| Audio Clip (G03 Physical Clinic · Shared Gain) | Measured Objective Change | Waveform & Spectrogram | Audible Effect & Physics |
|---|---:|---|---|
| 1. [Real Adjacent 2-Mic Normal Sum](../assets/real_audio_clinic_v3/audio/g03_real_2mic_normal.wav) | `0.00 dB` ref (RMS `-16.43 dBFS`) | ![G03 normal 2-mic waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g03_real_2mic_normal.webp) | Aligned via blind GCC-PHAT (`13.191` native $48\ \mathrm{kHz}$ samples) and summed in phase for full direct speech |
| 2. [Single-Channel Inverted Polarity](../assets/real_audio_clinic_v3/audio/g03_real_2mic_polarity_flip.wav) | **`-8.41 dB`** (RMS `-24.84 dBFS`) | ![G03 inverted polarity waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g03_real_2mic_polarity_flip.webp) | Inverting channel 2 cancels direct speech sharply yet leaves hollow diffuse room residue instead of ideal silence |
| 3. [Half-Sample Linear Interp (0.5 smp)](../assets/real_audio_clinic_v3/audio/g03_linear_interp_half.wav) | 4–7.5 kHz **`-6.53 dB`** | ![G03 half-sample linear interp waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g03_linear_interp_half.webp) | Two-point linear averaging imposes $\cos(\pi f/f_s)$ low-pass roll-off, dulling high-band sibilants and clarity |
| 4. [31-Tap Windowed-Sinc (0.5 smp)](../assets/real_audio_clinic_v3/audio/g03_sinc31_interp_half.wav) | 4–7.5 kHz **`-0.02 dB`** | ![G03 31-tap sinc waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g03_sinc31_interp_half.webp) | A 31-tap Hamming-windowed sinc applies exact $0.5$-sample delay with a flat passband and crisp consonants |

For an extra single-variable Mandarin female-speech check, you can also compare the companion clinic pair (shared export gain; licenses in the [companion clinic notice](../assets/real_audio_clinic/NOTICE.txt)): [Mandarin half-sample linear interp (`-6.35 dB`)](../assets/real_audio_clinic/audio/g03_half_sample_linear.wav) vs. [Mandarin windowed-sinc fractional delay (`-0.03 dB`)](../assets/real_audio_clinic/audio/g03_half_sample_sinc.wav).

Flipping one sensor's polarity cuts direct speech by more than $8\ \mathrm{dB}$, while mis-interpolating by half a sample erases over $6.5\ \mathrm{dB}$ of high-band consonant detail. Getting arrival delays, near/far-field curvature, steering conjugation, reverberation, and STFT covariance exact here keeps every downstream localization, beamforming, and dereverberation block grounded in physical reality.

<a name="sec-2-1"></a>

### 2.1 The Core Fact: Sound Reaches Each Microphone at a Different Instant

Microphone arrays localize sources and enhance speech from one physical fact: sound from a single source travels slightly different paths to reach different sensors. This chapter follows one clean chain: *path difference → near/far-field boundary → steering vector & conjugate lock → room reverberation → STFT & covariance → DSB acoustic flashlight*.

<a name="sec-2-1-1"></a>

#### 2.1.1 Fixing Coordinate Axes and Delay Signs First

Worked examples across this book use room-temperature dry-air sound speed $c\approx 343\ \mathrm{m/s}$ (temperature and humidity corrections appear in [Cramer, JASA 1993](https://doi.org/10.1121/1.405827)). Because sign errors are the top trap in array math, we lock one convention upfront:

- Place Mic 1 at origin $x=0$ and Mic 2 at $x=d>0$.
- Define **broadside** perpendicular to the baseline as $\theta=0^\circ$, with positive azimuth rotating clockwise from $+y$ toward $+x$ (toward Mic 2). **Endfire** along the baseline corresponds to $\theta=\pm 90^\circ$.
- Let unit vector $\vec u(\theta)=[\sin\theta,\cos\theta]^\top$ point from the array **toward the source** (wave travel is $-\vec u(\theta)$). Define signed **Time Difference of Arrival (TDOA)** as $\tau_{ij}=t_i-t_j$.

For a positive-angle source ($\theta>0^\circ$), Mic 2 sits closer and receives the wavefront first ($t_2<t_1$). Under a plane wave, the wavefront travels an extra straight leg $d\sin\theta$ to reach Mic 1, yielding signed delays:

$$
\tau_{12} = t_1 - t_2 = \frac{d\sin\theta}{c}, \qquad
\tau_{21} = t_2 - t_1 = -\frac{d\sin\theta}{c}.
$$

Memorize one six-word mnemonic for the whole book: **"Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)."** Whichever mic is closer hears the wave earlier (negative relative delay) and leads in frequency-domain phase (positive shift). Some papers measure angles from the array axis ($d\cos\theta/c$), so always verify angle origin across references.

![Figure 2 Geometric origin of propagation delay and azimuth sign convention](../figures_en/fig02_dsin_geometry.png)

Check all three panels of Figure 2. In `(a)`, an oblique wave hits Mic 2 first and covers red extra leg $d\sin\theta$ to Mic 1, giving $\tau_{12}>0$ and $\tau_{21}<0$. In `(b)`, broadside incidence ($\theta=0^\circ$) hits both mics together ($\tau_{12}=0$). In `(c)`, positive endfire ($\theta=90^\circ$) stretches the path difference to full spacing $d$, reaching $\tau_{12}=d/c$ ($\approx 116.6\ \mu\mathrm{s}$ for $d=4\ \mathrm{cm}$).

<a name="sec-2-1-2"></a>

#### 2.1.2 Sampling, Clock Sync, and Sound-Speed Mismatch

Digital hardware captures waveforms at discrete intervals. At $16\ \mathrm{kHz}$, adjacent samples sit $62.5\ \mu\mathrm{s}$ apart, during which sound travels $2.14\ \mathrm{cm}$. A $4\ \mathrm{cm}$ mic pair's maximum delay ($116.6\ \mu\mathrm{s}$) is under two samples. Practical localizers therefore need **subsample TDOA estimation** ([Chapter 4 §4.2](04_doa-estimation.md#sec-4-2)), while fractional time shifts need windowed-sinc filters instead of two-point linear averages (which drop $-3.01\ \mathrm{dB}$ at $4\ \mathrm{kHz}$ and degrade a $-48.66\ \mathrm{dB}$ null to $-10.67\ \mathrm{dB}$; see [E02-20](#e02-20)).

Two hardware and ambient errors also distort delays. First, **clock synchronization**: independent crystals drifting by just $50\ \mathrm{ppm}$ slip by $0.18\ \mathrm{s}$ in one hour, dwarfing microsecond TDOAs ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)). Second, **sound-speed mismatch**: in $0\ ^\circ\mathrm{C}$ dry air ($c\approx 331\ \mathrm{m/s}$), inverting a true $\theta=60^\circ$ wave with hardcoded $343\ \mathrm{m/s}$ returns $\hat\theta=\arcsin\!\bigl(\frac{343}{331}\sin 60^\circ\bigr)\approx 63.8^\circ$—a $+3.8^\circ$ bias.

<a name="sec-2-2"></a>

### 2.2 Near Field and Far Field (Book-Wide Single Source of Truth)

<a name="sec-2-2-1"></a>

#### 2.2.1 What Spherical-Wave and Plane-Wave Models Omit

A point source in free space radiates concentric spherical waves. Radiated power $W$ spreads over sphere area $4\pi r^2$, so intensity drops as $1/r^2$ and pressure amplitude falls as $1/r$ ($-6.02\ \mathrm{dB}$ per distance doubling). The outward spherical wave solution packs geometric spreading and delay together:

$$
p(r,t) = \frac{A}{r}\,s_0\!\left(t - \frac{r}{c}\right).
$$

Depending on source range versus array aperture, the book uses two modeling tiers:

- **Near-field model**: Wavefronts stay curved; sensors differ in **both arrival time and $1/r$ amplitude**.
- **Far-field model**: The local wavefront patch across the array is nearly flat; sensor amplitudes match, leaving only direction-dependent **linear delays**.

<a name="sec-2-2-2"></a>

#### 2.2.2 Single Source of Truth for the Far-Field Boundary: $r_F = 2D^2/\lambda$ and Three Checks

> **Canonical Reference (Near/Far-Field Boundary)**: Every later chapter testing far-field plane-wave validity references this section's Fraunhofer distance $r_F=2D^2/\lambda$ and three-criterion checklist without re-deriving them.

Consider a centered aperture of span $D$ (half-aperture $a=D/2$) with a broadside point source at range $r$. A spherical wave travels an extra $\Delta r = \sqrt{r^2+a^2}-r$ to the outer edge relative to the center. For $r\gg a$, applying the first-order Taylor expansion $\sqrt{1+x}\approx 1+x/2$ ([Chapter 0 §0.2.1](00_math-foundations.md#sec-0-2-1) and [Card M-12](../deep-dives_en/math-toolbox.md#card-m12)) gives:

$$
\Delta r = r\!\left(\sqrt{1+(a/r)^2}-1\right) \approx \frac{a^2}{2r}.
$$

Limiting phase curvature error to $\pi/8 = 22.5^\circ$ (path error $\Delta r \le \lambda/16$, costing just $0.17\ \mathrm{dB}$ on two-channel summation) and setting $a=D/2$ yields the **Fraunhofer far-field distance**:

$$
\frac{a^2}{2r} \le \frac{\lambda}{16}
\quad\Longrightarrow\quad
r \ge \frac{8a^2}{\lambda} = \frac{2D^2}{\lambda} \triangleq r_F.
$$

For an off-center reference, plug maximum edge radius $a$ directly into $8a^2/\lambda$. Deep adaptive nulls demand tighter phase bounds and ranges beyond $r_F$. **Before adopting a plane-wave model, verify all three checks at the highest operating frequency:**

| Check Dimension | Far-Field Criterion | Typical Breakdown Counterexample |
|---|---|---|
| **Wavefront phase curvature** | $r \ge r_F = 2D^2/\lambda$ | A $D=1.26\ \mathrm{m}$ conference bar at $1\ \mathrm{kHz}$ has $r_F\approx 9.26\ \mathrm{m}$; ordinary rooms stay in the near field |
| **Range-to-aperture & amplitude** | $r \gg D$ and $r_{\max}/r_{\min}\approx 1$ | A $D=7\ \mathrm{cm}$ puck at $1\ \mathrm{kHz}$ has $r_F\approx 2.86\ \mathrm{cm}$, yet lips at $3\ \mathrm{cm}$ see huge $1/r_m$ level contrast |
| **Reactive near field & proximity** | $\kappa r = 2\pi r/\lambda \gg 1$ (wavenumber $\kappa=2\pi/\lambda=2\pi f/c$) | At $r=3\ \mathrm{cm}$ and $150\ \mathrm{Hz}$, $\kappa r\approx 0.082$; the $1/r^2$ gradient exceeds the traveling wave by $1/(\kappa r)\approx 12.1\times$ ($+21.7\ \mathrm{dB}$), causing close-talk bass boost |

![Figure 3 Near-field spherical-wave vs. far-field plane-wave acoustic models](../figures_en/fig03_near_far_field.png)

Figure 3 contrasts both regimes. Panel `(a)` shows curved spherical arcs with nonlinear delays and $1/r_m$ amplitude differences. Panel `(b)` shows flat parallel wavefronts with equal amplitude and linear delays. To bridge near-field and far-field models directly, the worked conference-table example below quantifies both errors before full spherical steering and Fresnel curvature appear in [§2.7](#sec-2-7).

##### Near-to-Far-Field Transition: Quantitative 5-Mic Conference-Table Worked Example

Consider a 5-element tabletop ULA at $x_m\in\{-0.16,-0.08,0,+0.08,+0.16\}\ \mathrm{m}$ (aperture $D=0.32\ \mathrm{m}$, half-aperture $a=0.16\ \mathrm{m}$). At $c=343\ \mathrm{m/s}$ and speech high-band frequency $f=4\ \mathrm{kHz}$ ($\lambda=8.575\ \mathrm{cm}$), the Fraunhofer boundary sits at $r_F=2D^2/\lambda\approx 2.39\ \mathrm{m}$.

Place a talker in the **near field at $r=0.5\ \mathrm{m}$** (leaning over the table) vs. the **far field at $r=3.5\ \mathrm{m}$** ($r>r_F$), and compare broadside ($\theta=0^\circ$) and endfire ($\theta=90^\circ$) exact ranges $r_m$, peak phase mismatch against a plane wave, outer-mic $1/r_m$ amplitude ratios, and gain loss if an equal-weight plane-wave DSB is applied:

| Source Range & Bearing | Edge vs. Center Range (m) | Max Phase Error vs. Plane Wave | Outer-Mic $1/r_m$ Ratio | Plane-Wave DSB Gain |
|---|---:|---:|---:|---:|
| Near field $r=0.5\ \mathrm{m}$ · Broadside $0^\circ$ | $0.5250$ vs. $0.5000$ ($\Delta r=24.98\ \mathrm{mm}$) | **`104.86°`** (far above $22.5^\circ$) | $1.05\times$ ($0.42\ \mathrm{dB}$) | **`-2.97 dB`** (defocused) |
| Near field $r=0.5\ \mathrm{m}$ · Endfire $90^\circ$ | $0.6600$ vs. $0.3400$ (center $0.5000$) | **`0.00°`** (zero curvature) | **`1.94×` (`+5.76 dB`)** | Phase aligned, level skewed |
| Far field $r=3.5\ \mathrm{m}$ · Broadside $0^\circ$ | $3.5037$ vs. $3.5000$ ($\Delta r=3.66\ \mathrm{mm}$) | $15.35^\circ$ (under $22.5^\circ$) | $1.001\times$ ($0.01\ \mathrm{dB}$) | `-0.06 dB` (nearly lossless) |
| Far field $r=3.5\ \mathrm{m}$ · Endfire $90^\circ$ | $3.6600$ vs. $3.3400$ (center $3.5000$) | $0.00^\circ$ | $1.10\times$ ($0.79\ \mathrm{dB}$) | Plane-wave model holds |

The split is unmistakable: at broadside, near-field breakdown is driven by **quadratic wavefront phase curvature** ($104.86^\circ$ at $0.5\ \mathrm{m}$, costing nearly $3\ \mathrm{dB}$ on plane-wave DSB); at endfire, phase curvature vanishes identically while **$1/r_m$ amplitude contrast** ($5.76\ \mathrm{dB}$ across the array) dominates. Once the talker moves beyond $r_F=2.39\ \mathrm{m}$ to $3.5\ \mathrm{m}$, both mismatches shrink to negligible levels.

<a name="sec-2-3"></a>

### 2.3 Signal Model: Writing Staggered Arrival Times as Math

We follow one book-wide notation style: italics for scalars ($s,\tau,f$, and bin spectrum $X(f)$), arrows for column vectors ($\vec x,\vec a,\vec w$), bold upright capitals for matrices ($\mathbf R,\mathbf I$), upright $\mathrm{j}$ for $\sqrt{-1}$, $^\top$ for transpose, and $^H$ for conjugate transpose (full lookup in [Appendix A](16_appendix-symbols-math.md#sec-16-1)). Below we build the frequency-domain vector model in three steps and conquer our first core conceptual hurdle—**why $\vec w^H\vec a = 1$ requires conjugation**.

<a name="sec-2-3-1"></a>

#### 2.3.1 Time Domain: Relative Time Shifts per Microphone

Under a single far-field free-field source, let sensor $m$ ($m=1,\dots,M$) sit at $\vec r_m$ with Mic 1 as reference. The dot product $(\vec r_m-\vec r_1)^\top\vec u$ measures how many meters farther toward the source Mic $m$ protrudes beyond Mic 1. Protruding closer means earlier arrival, so relative delay carries a minus sign:

$$
\tau_{m1} = -\frac{(\vec r_m-\vec r_1)^\top\vec u}{c}, \qquad
x_m(t) = s(t - \tau_{m1}) + v_m(t).
$$

Here $s(t)$ is the clean direct waveform at Mic 1 (absorbing bulk delay and attenuation), $v_m(t)$ is channel-$m$ noise, and $\tau_{11}=0$. In the time domain, direction cue $\tau_{m1}$ stays locked inside the argument of unknown waveform $s(t-\tau_{m1})$. Moving to the frequency domain pulls that shift out as complex multiplication.

<a name="sec-2-3-2"></a>

#### 2.3.2 Frequency Domain: Phase Factors via Change of Variables

Our book adopts the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$ ([Chapter 0 §0.2.2 Eq. (0-5)](00_math-foundations.md#sec-0-2-2)). Substituting $u=t-\tau_m$ ($\mathrm{d}t=\mathrm{d}u$) on delayed waveform $s(t-\tau_m)$ gives:

$$
\mathcal{F}\{s(t-\tau_m)\}
= \int_{-\infty}^{\infty}s(u)\,e^{-\mathrm{j}2\pi f(u+\tau_m)}\,\mathrm{d}u
= e^{-\mathrm{j}2\pi f\tau_m}\,S(f).
$$

Verify our mnemonic **"Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)"**. Late arrival ($\tau_m>0$) rotates the unit phasor clockwise (negative phase lag), while early arrival ($\tau_m<0$) cancels the minus sign and rotates it counterclockwise (positive phase lead). Unit-modulus factor $e^{-\mathrm{j}2\pi f\tau_m}$ shifts phase without altering amplitude; a full-period lag $\tau=1/f$ spins $-2\pi$ right back to the start.

![Figure 4 How time delay becomes complex phase rotation and cross-frequency phase slope](../figures_en/fig04_delay_phase.png)

Figure 4 links three views for a $d=4\ \mathrm{cm}$ endfire delay ($\tau\approx 0.1166\ \mathrm{ms}$): `(a)` positive delay shifts a $1\ \mathrm{kHz}$ sine rightward; `(b)` in the complex plane it rotates the unit phasor clockwise by $42^\circ$; `(c)` unwrapped phase $\phi(f)=-2\pi f\tau$ forms a straight line through the origin (slope $-41.98^\circ/\mathrm{kHz}$), powering Chapter 4 GCC-PHAT.

<a name="sec-2-3-3"></a>

#### 2.3.3 Multichannel Steering Vector and Core Checkpoint 1: Why $\vec w^H\vec a = 1$

Stacking $X_m(f)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}S(f)+V_m(f)$ across all $M$ channels, suppressing $(f)$, and writing $s$ for the scalar source bin spectrum produces our central narrowband observation model:

$$\vec{x} = \vec{a}(\theta)\,s + \vec{v}.\tag{2-1}$$

Here $\vec x,\vec v\in\mathbb{C}^{M\times 1}$ are observation and noise column vectors, $s\in\mathbb{C}$ is the Mic 1 source bin spectrum, and $\vec a(\theta)\in\mathbb{C}^{M\times 1}$ is the **steering vector** with entries $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}=e^{+\mathrm{j}\kappa(\vec r_m-\vec r_1)^\top\vec u(\theta)}$ (with wavenumber $\kappa=2\pi/\lambda=2\pi f/c$, $a_1=1$, $|a_m|=1$, and $\|\vec a\|_2^2=M$).

**Quick check (3-mic ULA)**: Mics 1–3 sit at $x=0,0.04,0.08\ \mathrm{m}$ with a far-field $1\ \mathrm{kHz}$ source at $\theta=+30^\circ$. Mics 2 and 3 arrive early by $\tau_{21}=-58.31\ \mu\mathrm{s}$ and $\tau_{31}=-116.62\ \mu\mathrm{s}$, advancing phase by $+20.99^\circ$ ($+0.3664\ \mathrm{rad}$) per step: $\vec a(1\ \mathrm{kHz},30^\circ)=[1,\,e^{+\mathrm{j}0.3664},\,e^{+\mathrm{j}0.7327}]^\top$.

---

**Core Checkpoint 1: Why store same-sign $\vec w$, apply $^H$ to unlock the phases, and pin the target strictly to $1+0\mathrm{j}$?**

Nearly every newcomer pauses at $y = \vec w^H \vec x$ with two sharp questions. **First, if we want to cancel the phases of $\vec a$, why not store negated weights and take a plain dot product $\vec w^\top\vec x$ instead of storing same-sign $\vec w$ and adding $^H$? Second, why enforce strict real unity $\vec w^H\vec a = 1 + 0\mathrm{j}$ instead of merely unit magnitude $|\vec w^H\vec a|=1$?**

Settling both questions right now unlocks all the complex matrix algebra in Chapters 4, 5, and 8:

1. **Same-sign template plus $^H$ lock-and-key**: Picture the incoming phase pattern $\vec a$ as the pins inside a **lock cylinder**. Following standard complex inner-product geometry, we store our filter template $\vec w$ with the **exact same phase orientation** (for delay-and-sum, simply $\vec w = \frac{1}{M}\vec a$, aligning cleanly with covariance $\mathbf R=\mathbb{E}[\vec x\vec x^H]$). At filtering time, Hermitian inner product $\vec w^H\vec x = \sum_{m=1}^M w_m^* X_m$ conjugates every entry automatically, reversing each pin to **snap all channels back to the same $0^\circ$ starting line**.
2. **What happens if code omits `.conj()` ($\vec w^\top\vec a$)?** Instead of canceling phases, plain transpose **doubles the phase mismatch**. Wherever two channels differ by $90^\circ$, $\vec w^\top\vec a$ twists them into $180^\circ$ opposition and **wipes out the target voice completely**.
3. **Why pin pure real $1 + 0\mathrm{j}$ instead of $|\vec w^H\vec a|=1$?** Speech is a broadband waveform built from dozens of locked harmonics. Forcing $\vec w^H\vec a(f) = e^{+\mathrm{j}\pi/2} = \mathrm{j}$ keeps every bin's magnitude at $1$, yet applies a flat $+90^\circ$ phase twist across frequency. Because $90^\circ$ equals a large time shift at low frequencies and a tiny shift at high frequencies, aligned speech peaks shatter and deform.

Figure 186 puts all three outcomes side by side on three phasor dials and a broadband pulse (click [open Figure 186 full resolution](../figures_en/fig186_steering_conjugate_phasors.png)):

![Figure 186: Why steering weights require conjugation w^H a: three phasor dials and broadband waveform distortion](../figures_en/fig186_steering_conjugate_phasors.png)

**30-Second Pen-and-Paper Check ($\vec a=[1,\mathrm{j}]^\top$ self-cancellation)**: Take a 2-mic array at $d=\lambda/2$ and $\theta=+30^\circ$. Inter-mic phase is $\pi\sin 30^\circ = +\pi/2$ ($e^{+\mathrm{j}\pi/2}=\mathrm{j}$), so $\vec a=[1,\mathrm{j}]^\top$ and equal-weight template $\vec w=\tfrac{1}{2}\vec a=[0.5,\,0.5\mathrm{j}]^\top$:

- **Correct conjugate transpose ($\vec w^H\vec a$, Figure 186(a))**: Conjugating flips the imaginary part to $\vec w^H=[0.5,\,-0.5\mathrm{j}]$, aligning both arrows along $+1$:

  $$
  \vec w^H\vec a = 0.5\cdot 1 + (-0.5\mathrm{j})(\mathrm{j}) = 0.5 - 0.5\mathrm{j}^2 = 0.5 + 0.5 = \mathbf{1 + 0\mathrm{j}} \quad (0\ \mathrm{dB}\ \text{exact preservation}).
  $$

- **Dropped conjugate ($\vec w^\top\vec a$, Figure 186(b))**: The two arrows point opposite and cancel target speech to exact zero:

  $$
  \vec w^\top\vec a = 0.5\cdot 1 + (0.5\mathrm{j})(\mathrm{j}) = 0.5 + 0.5\mathrm{j}^2 = 0.5 - 0.5 = \mathbf{0} \quad (-\infty\ \mathrm{dB}\ \text{self-cancellation}).
  $$

- **Unit-modulus $+90^\circ$ phase warp (Figure 186(c))**: Magnitude stays flat at $|H(f)|\equiv 1$, yet the crisp 4-harmonic speech pulse collapses in shape.

**10-Line Copy-and-Run Python Verification**: Paste these 10 lines of pure NumPy into a terminal to reproduce all three outcomes immediately:

```python
import numpy as np
a = np.array([1.0, 1.0j])                     # 2-mic 90-deg steering vector
w = 0.5 * a                                   # Same-sign template w = a / M
print("Correct w^H a =", np.vdot(w, a))       # (1+0j) -> 0.00 dB exact pass
print("No conj w^T a =", np.dot(w, a))        # 0j     -> -inf dB self-null
t = np.linspace(0, 0.004, 600, endpoint=False)
s = sum((1/k)*np.cos(2*np.pi*500*k*t) for k in (1, 2, 3, 5))
s_warp = sum((1/k)*np.cos(2*np.pi*500*k*t + np.pi/2) for k in (1, 2, 3, 5))
nmse_db = 10*np.log10(np.mean((s_warp - s)**2) / np.mean(s**2))
print(f"+90 deg phase-warp waveform NMSE = {nmse_db:+.2f} dB")  # +3.01 dB distortion
```

**Hands-On Micro-Toy (Toy 02 · with `--mode real` speech check)**: Run [Toy 02 (Steering Vector Conjugate)](../micro_toys/toy02_steering_conjugate.py) in baseline, real-speech, and broken modes to inspect narrowband gain and broadband correlation live (add `--student` for a fill-in exercise):

```bash
.venv/bin/python micro_toys/toy02_steering_conjugate.py --mode baseline --en
.venv/bin/python micro_toys/toy02_steering_conjugate.py --mode real --en
.venv/bin/python micro_toys/toy02_steering_conjugate.py --break drop_conj --en
.venv/bin/python micro_toys/toy02_steering_conjugate.py --break phase_warp --en
.venv/bin/python micro_toys/toy02_steering_conjugate.py --verify --en
```

In `--mode real`, the script loads $1.00\ \mathrm{s}$ of real $16\ \mathrm{kHz}$ speech (`aec_dt_lpb.wav`, $\theta=+30.0^\circ$). Per-bin conjugate weighting keeps $|w^H a|=1.0000$ at $4.3\ \mathrm{kHz}$, waveform correlation `1.0000`, and NMSE **`-118.23 dB`**. Dropping conjugation ($\vec w^\top\vec a$) nulls $4.3\ \mathrm{kHz}$ to **`0.0000`**, cutting correlation to `0.8995` and raising NMSE to **`-7.19 dB`**. Locking a constant $4287.5\ \mathrm{Hz}$ phase holds unit magnitude yet degrades correlation to `0.8200` and NMSE to **`-4.85 dB`**.

> **Unit A Self-Check (§2.1–2.3)**: (1) Keep **"Closer → Earlier ($\tau<0$) → Phase Lead ($+\phi$)"** automatic; (2) test near vs. far field via $r_F=2D^2/\lambda$, $r/D$, and $1/r_m$ together; (3) always align phases with conjugate inner product $\vec w^H\vec x$ and pin target gain to pure real $1+0\mathrm{j}$.

<a name="sec-2-4"></a>

### 2.4 Room Acoustics: Where Reverberation Comes From

Indoors, microphones capture countless wall, floor, and ceiling reflections after direct sound arrives. Three quantities govern indoor acoustics: the **Room Impulse Response (RIR)** maps reflection paths, **reverberation time ($T_{60}$)** measures tail decay speed, and **Direct-to-Reverberant Ratio (DRR)** plus **critical distance ($d_c$)** tell whether direct sound or reverberation dominates.

<a name="sec-2-4-1"></a>

#### 2.4.1 Room Impulse Response and Early vs. Late Reflections

With fixed room geometry and sensor positions, acoustic propagation behaves as a **Linear Time-Invariant (LTI)** system. Its response at microphone $m$ to a unit impulse $\delta[n]$ at $n=0$ is the length-$Q$ **Room Impulse Response (RIR)** $h_m[q]$. By linearity and shift invariance, a source excitation $u[n]$ produces discrete linear convolution:

$$\begin{aligned}
x_m[n]&=\sum_{q=0}^{Q-1}h_m[q]\,u[n-q]+v_m[n].
\end{aligned}\tag{2-2}$$

Each nonzero tap $h_m[q]$ represents one acoustic path delayed by $q$ samples with gain $h_m[q]$. In an anechoic room with only one direct tap, Eq. (2-2) reduces cleanly to free-field Eq. (2-1) (hand-calculated for 6 output samples in [E02-13](#e02-13)). Ordered by arrival time, a typical RIR has three stages (Figures 92 and 5):

1. **Direct sound**: First pulse along the shortest line of sight, carrying true source direction.
2. **Early reflections**: Sparse specular bounces within $\approx 50\text{--}80\ \mathrm{ms}$ (modeled by first- and second-order mirror sources in Figure 92(a)), coherent with direct sound and prone to biasing phase slopes.
3. **Late reverberation**: A dense exponentially decaying tail. Spatially it approximates an isotropic diffuse field, while temporally it stays linearly predictable across frames—the exact leverage used by Chapter 7 WPE dereverberation.

![Figure 92: Image-Source Method (ISM) virtual-source geometry and three-stage RIR anatomy](../figures_en/fig92_ism_rir_anatomy.png)

![Figure 5 Fundamentals of room acoustics: RIR anatomy, Schroeder decay curve, and critical distance](../figures_en/fig05_room_acoustics.png)

Figure 92 pairs virtual mirror sources with the three RIR stages, while Figure 5 plots the impulse waveform `(a)`, monotonic energy decay curve `(b)`, and range-dependent DRR `(c)` on quantitative axes.

<a name="sec-2-4-2"></a>

#### 2.4.2 Reverberation Time: From Acoustic Absorption to Decay

**Reverberation time $T_{60}$** is the time needed for indoor sound energy to drop $60\ \mathrm{dB}$ (to $10^{-6}$ of its initial value) after a source stops ([ISO 3382-2:2008](https://www.iso.org/standard/36201.html)). In a weakly absorbing diffuse room of volume $V$, total surface area $S$, and equivalent absorption area $A=\sum_i \alpha_i S_i$ (mean absorption $\bar\alpha=A/S$), wall collision rate $cS/(4V)$ times $\bar\alpha$ gives decay rate $cA/(4V)$. Solving $e^{-\frac{cA}{4V}T_{60}}=10^{-6}$ at $c=343\ \mathrm{m/s}$ yields **Sabine's formula**:

$$\begin{aligned}
T_{60} &= \frac{24\ln 10}{c}\frac{V}{A} \approx 0.161\,\frac{V}{A}\ \text{(s)}.
\end{aligned}\tag{2-3}$$

For strongly absorbing rooms (large $\bar\alpha$), replacing $\bar\alpha$ with $-\ln(1-\bar\alpha)$ yields **Eyring's formula** $T_{60}\approx\frac{-0.161V}{S\ln(1-\bar\alpha)}$, which converges back to Sabine as $\bar\alpha\to 0$. When absorption is highly uneven across axes (such as acoustic ceiling tiles with bare glass walls), use the area-weighted Fitzroy correction in the [Mathematical Toolbox Card M-12](../deep-dives_en/math-toolbox.md#card-m12).

<a name="sec-2-4-3"></a>

#### 2.4.3 Direct-to-Reverberant Ratio and Critical Distance

While $T_{60}$ measures tail length, **Direct-to-Reverberant Ratio (DRR)** compares direct energy $E_d$ against reverberant energy $E_r$: $\mathrm{DRR}=10\log_{10}(E_d/E_r)$. Direct intensity falls as $1/(4\pi r^2)$ while diffuse energy stays roughly uniform at $E_r=4W/(cA)$. Equating both ($\mathrm{DRR}=0\ \mathrm{dB}$) with Eq. (2-3) defines the **critical distance** $d_c$ (for source directivity factor $Q_{\mathrm{dir}}$, with $Q_{\mathrm{dir}}=1$ omnidirectional):

$$d_c\approx 0.057\sqrt{\frac{Q_{\mathrm{dir}}\,V}{T_{60}}}\ \text{(m)}.\tag{2-4}$$

Check a $5\ \mathrm{m}\times 4\ \mathrm{m}\times 2.8\ \mathrm{m}$ living room ($V=56\ \mathrm{m^3}$, $S=90.4\ \mathrm{m^2}$, $A=18\ \mathrm{m^2}$). Sabine gives $T_{60}\approx 0.50\ \mathrm{s}$ (Eyring $0.45\ \mathrm{s}$). An omnidirectional source ($Q_{\mathrm{dir}}=1$) hits **$d_c\approx 0.60\ \mathrm{m}$**, and a directional talker ($Q_{\mathrm{dir}}=4$) reaches **$1.20\ \mathrm{m}$**. At 3 meters, reverberation outweighs direct sound severalfold. Because $T_{60}$ and DRR vary independently, stepping closer raises DRR by $6\ \mathrm{dB}$ and sounds much drier at the exact same $T_{60}$ (see the numerical DRR/$T_{60}$ comparison across three configurations in [E02-11](#e02-11)).

Diffuse-field theory also has a low-frequency floor—the **Schroeder frequency** $f_{\mathrm{Sch}}\approx 2000\sqrt{T_{60}/V}\ \mathrm{(Hz)}$ ([Schroeder, JASA 1996](https://doi.org/10.1121/1.414868)). Our $56\ \mathrm{m^3}$ room gives $f_{\mathrm{Sch}}\approx 189\ \mathrm{Hz}$ (car cabins reach $300\text{--}500\ \mathrm{Hz}$). Below $f_{\mathrm{Sch}}$, discrete room standing waves dominate.

To extract $T_{60}$ from a measured RIR, use **Schroeder backward integration** ([Schroeder, 1965](https://doi.org/10.1121/1.1909343)): integrate remaining energy $E_{\mathrm{rem}}(t)=\int_t^\infty h^2(\tau)\,\mathrm{d}\tau$ and plot $D(t)=10\log_{10}[E_{\mathrm{rem}}(t)/E_{\mathrm{rem}}(t_0)]$ (discrete checks in [E02-11](#e02-11) and [Vol. 3 Solutions](../solutions_en/exercises/ch02.md#e02-11)). Because noise floors cut off the decay before $-60\ \mathrm{dB}$, ISO 3382-2 measures the linear slope across $-5$ to $-25\ \mathrm{dB}$ and multiplies by $3$ to get **$T_{20}$** (not the time to fall $20\ \mathrm{dB}$; likewise $T_{30}$ scales $-5$ to $-35\ \mathrm{dB}$ by $2$).

![Figure 136: Schroeder backward-integration T60/T20 decay and critical distance dc comparison](../figures_en/fig136_schroeder_t60_critical_dist.png)

Compare both panels of Figure 136. Panel `(a)` avoids the trailing noise-floor knee by extrapolating the $-5$ to $-25\ \mathrm{dB}$ $T_{20}$ line to $T_{60}\approx 0.50\ \mathrm{s}$. Panel `(b)` marks where $1/r^2$ direct energy crosses the flat reverberant floor: $d_c=0.60\ \mathrm{m}$ for $Q_{\mathrm{dir}}=1$ and $d_c=1.20\ \mathrm{m}$ for $Q_{\mathrm{dir}}=4$. Beyond $d_c$, reverberation dominates ($\mathrm{DRR}<0$).

<a name="sec-2-4-4"></a>

#### 2.4.4 Simulating and Measuring Room Impulse Responses [★★ Advanced]

> **Reading Guide**: On a first pass, remember "simulate shoebox rooms with ISM, measure hardware rooms with ESS, and reconstruct sparse fields with PINN-RIR" and move to [§2.5](#sec-2-5). Read the two full algorithms below when implementing an RIR simulator or acoustic measurement rig (neural sound fields follow in [§2.7.3 Algorithm 2.5](#sec-2-7-3)).

##### Algorithm 2.1: Allen–Berkley Image-Source Method (ISM) Room Impulse Response Simulation

**Physical Intuition**: Inside a rectangular rigid-walled room, every specular wall bounce behaves identically to a synchronized virtual mirror source placed behind that wall. Tiling all six walls into a 3D lattice of image sources and summing their attenuated, delayed arrivals synthesizes the complete Room Impulse Response ([Allen and Berkley, 1979](https://doi.org/10.1121/1.382599)).

**Step-by-Step Derivation**: Let a shoebox room have dimensions $\vec L=[L_x,L_y,L_z]^\top$, source at $\vec r_s=[x_s,y_s,z_s]^\top$, and microphone at $\vec r_m=[x_m,y_m,z_m]^\top$. Each wall's energy absorption $\alpha_i\in[0,1]$ determines its pressure reflection coefficient $\beta_i=\sqrt{1-\alpha_i}$ for $i\in\{x_1,x_2,y_1,y_2,z_1,z_2\}$. Given a target $T_{60}$, Eyring's formula inverts mean absorption $\bar\alpha=1-\exp(-0.161V/(S T_{60}))$ to set $\beta=\sqrt{1-\bar\alpha}$.

Index each 3D room lattice cell by $(p,q,r)\in\mathbb{Z}^3$ and each of the $2^3=8$ mirror-parity flips by $\vec\xi=(\xi_x,\xi_y,\xi_z)\in\{0,1\}^3$. The displacement from image source $(p,q,r,\vec\xi)$ to the receiver is:

$$
\vec d_{p,q,r,\vec\xi} =
\begin{bmatrix}
2p L_x + (1 - 2\xi_x) x_s - x_m \\
2q L_y + (1 - 2\xi_y) y_s - y_m \\
2r L_z + (1 - 2\xi_z) z_s - z_m
\end{bmatrix}, \qquad
d_{p,q,r,\vec\xi} = \|\vec d_{p,q,r,\vec\xi}\|_2.
$$

Counting bounces along each axis gives $|p-\xi_x|$ hits on wall $x=0$ and $|p|$ hits on wall $x=L_x$, with symmetric counts on $y$ and $z$. Combining wall attenuation with $1/(4\pi d)$ spherical spreading yields exact path gain and fractional sample delay:

$$
A_{p,q,r,\vec\xi}
= \frac{\beta_{x1}^{|p-\xi_x|}\beta_{x2}^{|p|}\beta_{y1}^{|q-\xi_y|}\beta_{y2}^{|q|}\beta_{z1}^{|r-\xi_z|}\beta_{z2}^{|r|}}{4\pi d_{p,q,r,\vec\xi}},
\qquad
\tau_{\mathrm{smp}} = \frac{f_s\,d_{p,q,r,\vec\xi}}{c}.
$$

Because $\tau_{\mathrm{smp}}$ is almost never an integer, nearest-sample rounding injects up to half a sample of phase jitter and distorts inter-mic TDOAs. Instead, split $\tau_{\mathrm{smp}}=n_0+\delta$ with $n_0=\operatorname{round}(\tau_{\mathrm{smp}})$ and inject a $(2M_h+1)$-tap windowed-sinc pulse into $h[n]$, while adding bounded random position jitter $\vec\delta$ to non-direct images to eliminate metallic "sweeping echo" artifacts from regular grids:

$$
h[n_0 + k] \leftarrow h[n_0 + k] + A_{p,q,r,\vec\xi}\,w[k]\,\operatorname{sinc}(k - \delta),
\qquad k = -M_h,\dots,M_h.
$$

**Data-Flow Block Diagram and Pseudocode**:

```text
Inputs: room_dim L, wall reflections beta[6], r_s, r_m, fs, length T_rir
   |
   v
[1. Cutoff Grid] d_max = c * T_rir -> max lattice orders (P, Q, R)
   |
   v
[2. 8-Image Loop] Loop (p,q,r) x xi in {0,1}^3 -> vector d and gain A
   |
   v
[3. Sweeping-Echo Guard] Add bounded jitter delta_pos if order > 0
   |
   v
[4. Fractional Injection] tau = fs*d/c -> add windowed-sinc kernel to h[n]
   |
   v
[5. DC Removal & Check] 20 Hz HPF -> verify T60 via Schroeder integration
```

```python
def simulate_ism_rir(room_dim, r_src, r_mic, beta, fs=16000, c=343.0,
                     t_rir=0.5, max_order=None, jitter_m=0.06, sinc_half=16):
    Lx, Ly, Lz = room_dim
    d_max = c * t_rir
    N_rir = int(ceil(t_rir * fs)) + 2 * sinc_half + 1
    h = zeros(N_rir, dtype=float64)
    P, Q, R = int(ceil(d_max/(2*Lx)))+1, int(ceil(d_max/(2*Ly)))+1, int(ceil(d_max/(2*Lz)))+1
    if max_order is not None:
        P, Q, R = min(P, max_order), min(Q, max_order), min(R, max_order)
    k_grid = arange(-sinc_half, sinc_half + 1, dtype=float64)
    win = 0.5 * (1.0 + cos(pi * k_grid / (sinc_half + 1)))
    for p in range(-P, P + 1):
        for q in range(-Q, Q + 1):
            for r in range(-R, R + 1):
                for xi_x, xi_y, xi_z in product((0, 1), repeat=3):
                    order = abs(p-xi_x)+abs(p)+abs(q-xi_y)+abs(q)+abs(r-xi_z)+abs(r)
                    if max_order is not None and order > max_order:
                        continue
                    vec = array([2*p*Lx + (1-2*xi_x)*r_src[0] - r_mic[0],
                                 2*q*Ly + (1-2*xi_y)*r_src[1] - r_mic[1],
                                 2*r*Lz + (1-2*xi_z)*r_src[2] - r_mic[2]])
                    if order > 0 and jitter_m > 0.0:
                        vec = vec + uniform(-jitter_m, jitter_m, size=3)
                    dist = norm(vec)
                    if dist < 1e-3 or dist > d_max:
                        continue
                    amp = (beta[0]**abs(p-xi_x) * beta[1]**abs(p) *
                           beta[2]**abs(q-xi_y) * beta[3]**abs(q) *
                           beta[4]**abs(r-xi_z) * beta[5]**abs(r)) / (4*pi*dist)
                    tau = dist * fs / c
                    n0 = int(round(tau))
                    if n0 - sinc_half >= 0 and n0 + sinc_half + 1 <= N_rir:
                        h[n0-sinc_half : n0+sinc_half+1] += amp * sinc(k_grid - (tau-n0)) * win
    return apply_highpass_20hz(h, fs)
```

**Hand-Worked Toy Example**: Take a $4.0\times 3.0\times 2.5\ \mathrm{m}$ room ($V=30.0\ \mathrm{m^3}, S=59.0\ \mathrm{m^2}$) with uniform absorption $\alpha=0.36$, so $\beta=\sqrt{1-0.36}=0.80$, yielding Sabine $T_{60}\approx 0.227\ \mathrm{s}$ and Eyring $T_{60}\approx 0.183\ \mathrm{s}$. At $f_s=16\ \mathrm{kHz}$ with source $[1.0,1.2,1.5]^\top\ \mathrm{m}$ and mic $[2.6,1.2,1.5]^\top\ \mathrm{m}$:

- **Direct path** $(p,q,r)=(0,0,0),\ \vec\xi=(0,0,0)$: displacement $[-1.6,0,0]^\top$, $d_0=1.600\ \mathrm{m}$, fractional delay $\tau_0=74.636$ samples, amplitude $A_0=1/(4\pi\times 1.6)\approx 0.04974$.
- **First-order $x=0$ reflection** $(0,0,0),\ \vec\xi=(1,0,0)$: displacement $[-3.6,0,0]^\top$, $d_1=3.600\ \mathrm{m}$, delay $\tau_1=167.930$ samples (center $n_0=168$, fractional offset $\delta=-0.070$ injected via windowed sinc), amplitude $A_1=0.80/(4\pi\times 3.6)\approx 0.01768$ ($-8.98\ \mathrm{dB}$ below direct).

**Validity & Failure Boundaries**: Truncating order too early or setting $T_{\mathrm{rir}}<T_{60}$ cuts off late energy. Below the Schroeder frequency $f_{\mathrm{Sch}}$, wave standing modes invalidate geometric acoustics. Furniture diffraction, rough surface scattering, and non-rectangular rooms require hybrid ray tracing or measured RIR libraries.

##### Algorithm 2.2: Farina Exponential Sine Sweep (ESS) RIR Measurement and Harmonic Separation

**Physical Intuition**: Playing a single impulse through a loudspeaker carries low energy and drowns in room noise. Stretching energy into a $10\ \mathrm{s}$ logarithmic sweep boosts measurement SNR dramatically while pushing every $n$-th-order loudspeaker distortion harmonic backward by an exact constant time shift onto the negative time axis after deconvolution ([Farina, AES 2000](https://www.angelofarina.it/Public/papers/134-AES00.PDF)).

**Step-by-Step Derivation**: Sweep instantaneous frequency exponentially from $f_1$ to $f_2$ over duration $T_s$ with time constant $L_s=T_s/\ln(f_2/f_1)$:

$$
f(t) = f_1 e^{t/L_s}, \qquad
\phi(t) = 2\pi\int_0^t f_1 e^{u/L_s}\,\mathrm{d}u = 2\pi f_1 L_s\left(e^{t/L_s}-1\right), \qquad
s(t) = \sin\phi(t).
$$

Because the sweep spends equal time in every octave, its energy spectrum rolls off as $|S(f)|^2\propto 1/f$ ($-3\ \mathrm{dB/oct}$ pink slope). Simple time reversal $s(T_s-t)$ would leave a $1/f$ tilt in the matched output; weighting the reversed sweep by an exponential decay envelope builds the exact inverse filter:

$$
f_{\mathrm{inv}}(t) = s(T_s - t)\,e^{-t/L_s}.
$$

At time $t$, the reversed sweep's instantaneous frequency is $f_{\mathrm{rev}}(t)=f(T_s-t)=f_2 e^{-t/L_s}$, so the $-6\ \mathrm{dB/oct}$ amplitude-envelope factor $e^{-t/L_s}=f_{\mathrm{rev}}(t)/f_2$ scales amplitude linearly with frequency. Multiplying original and inverse spectra cancels the $1/f$ roll-off completely, flattening $|S(f)F_{\mathrm{inv}}(f)|$ across the passband.

Now prove harmonic separation without skipping a step. An $n$-th-order loudspeaker nonlinearity generates instantaneous frequency $f_n(t)=n f(t)$ ($n=2,3,\dots$). Rewriting $n=e^{\ln n}$ folds the factor straight into the exponent:

$$
f_n(t) = n f_1 e^{t/L_s} = f_1 e^{(t + L_s\ln n)/L_s} = f(t + L_s\ln n).
$$

Every $n$-th harmonic shares the identical frequency trajectory shifted earlier by $L_s\ln n$ seconds. Linear deconvolution aligns the linear RIR at relative time $t'=t-T_s=0$ while packing every $n$-th harmonic neatly onto the negative time axis:

$$
\Delta t_n = -L_s \ln n, \qquad n = 2, 3, 4, \dots
$$

Windowing the causal slice $t'\ge 0$ isolates the distortion-free linear RIR cleanly.

**Data-Flow Block Diagram and Pseudocode**:

```text
Choose (fs, f1, f2, T_s) -> L_s = T_s / ln(f2 / f1)
   |
   v
[1. Synthesize Sweep] s(t) = sin(2*pi*f1*L_s*(exp(t/L_s)-1)) + 20 ms taper
   |
   v
[2. Sync Capture] Play s(t) & record y(t) on shared clock (+ T60 tail pad)
   |
   v
[3. Inverse Filter] f_inv(t) = s(T_s - t) * exp(-t / L_s), loopback scaled
   |
   v
[4. Linear Deconv] Zero-pad N_fft >= len(y)+len(f_inv)-1 -> IR = irfft(Y*F)
   |
   v
[5. Separate Harmonics] Linear peak at t0=T_s; n-th harmonic at t0-L_s*ln(n)
   |
   v
[6. Causal Window] Slice [t0 - pre, t0 + T_rir] -> clean linear RIR
```

```python
def ess_deconvolve(fs=48000, f1=20.0, f2=20000.0, T_s=10.0, y_rec=None, pre_ms=2.0, rir_sec=1.5):
    N_s = int(round(T_s * fs))
    t = arange(N_s, dtype=float64) / fs
    L_s = T_s / log(f2 / f1)
    s = apply_cosine_taper(sin(2.0 * pi * f1 * L_s * (exp(t / L_s) - 1.0)), int(0.02 * fs))
    f_inv = s[::-1] * exp(-t / L_s)
    N_fft = next_pow2(N_s + (len(y_rec) if y_rec is not None else N_s) - 1)
    scale = max(abs(irfft(rfft(s, N_fft) * rfft(f_inv, N_fft), N_fft)))
    f_inv = f_inv / scale
    if y_rec is None:
        return s, f_inv
    # Zero-padded linear convolution prevents harmonic wrap-around onto t' >= 0
    ir_full = irfft(rfft(y_rec, N_fft) * rfft(f_inv, N_fft), N_fft)
    idx0 = N_s - 1
    pre = int(round(pre_ms * 1e-3 * fs))
    rir_linear = ir_full[idx0 - pre : idx0 + int(round(rir_sec * fs))]
    return rir_linear, {"dt_h2_s": -L_s * log(2.0), "dt_h3_s": -L_s * log(3.0)}
```

**Hand-Worked Toy Example**: Set $f_1=20\ \mathrm{Hz}$, $f_2=20\ \mathrm{kHz}$, and $T_s=10.0\ \mathrm{s}$. Then $L_s=10/\ln(1000)\approx 1.4476\ \mathrm{s}$, and the inverse-filter envelope drops by $e^{-T_s/L_s}=f_1/f_2=10^{-3}$ ($-60.0\ \mathrm{dB}$) from start to end. Harmonics land at $\Delta t_2=-1.4476\ln 2\approx -1.003\ \mathrm{s}$, $\Delta t_3\approx -1.590\ \mathrm{s}$, and $\Delta t_4\approx -2.007\ \mathrm{s}$. In a $T_{60}=0.7\ \mathrm{s}$ room, the second-harmonic tail decays by more than $60\ \mathrm{dB}$ before reaching $t'=0$, leaving the linear RIR uncontaminated (see [E02-17](#e02-17) for 16 kHz deconvolution checks).

**Validity & Failure Boundaries**: First, sweeps shorter than $T_{60}/\ln 2$ let the second-harmonic tail bleed into the linear impulse. Second, ambient noise outside $[f_1,f_2]$ gets boosted by naive inversion, requiring Kirkeby regularization and careful tail windowing. Third, playback-to-capture sampling-rate offset (SRO) smears high-frequency sweep phase unless both converters share a hardware clock or undergo SRO compensation.

![Figure 223: Allen-Berkley ISM simulation and Farina ESS measured RIR acquisition flow](../figures_en/fig223_ism_and_farina_ess_flow.png)

Figure 223 contrasts the two RIR acquisition tracks side by side: shoebox ISM simulation on the left and Farina ESS hardware deconvolution on the right. Both paths converge on Schroeder backward integration to verify $T_{60}$, EDT, and DRR.

<a name="sec-2-5"></a>

### 2.5 Organizing Multichannel Data: STFT, WOLA/COLA, and Spatial Covariance (Canonical Reference)

> **Canonical Reference (STFT / WOLA / COLA)**: Every chapter writes STFT indices as **`[k,\ell]`** (frequency bin $k$, frame index $\ell$). Forward analysis, COLA tiling, WOLA synthesis, and MTF/CTF limits are defined uniquely here.

<a name="sec-2-5-1"></a>

#### 2.5.1 From Waveforms to the $[k,\ell]$ Grid: STFT, COLA, and the MTF Boundary

Speech is broadband and non-stationary. The **Short-Time Fourier Transform (STFT)** unfolds each 1D waveform onto a 2D **brick wall (musical staff)**: frame index $\ell$ runs horizontally, frequency bin $k$ runs vertically, and each complex brick $X_m[k,\ell]\in\mathbb{C}$ stores loudness (magnitude) and directional arrival timing (phase).

Speech enhancement typically uses $32\ \mathrm{ms}$ windows with $8\ \mathrm{ms}$ hops ($75\%$ overlap); ASR front ends often use $25\ \mathrm{ms}$ with $10\ \mathrm{ms}$ hops. For real analysis window $g[q]$ of length $N_w$, hop $H$, and FFT size $N\ge N_w$ (unnormalized forward FFT):

$$\begin{aligned}
z_{m,\ell}[q]&=x_m[\ell H+q]\,g[q],\\
X_m[k,\ell]&=\sum_{q=0}^{N_w-1}z_{m,\ell}[q]\,
e^{-\mathrm{j}2\pi kq/N},\\
f_k&=\frac{kf_s}{N},\qquad 0\le k\le\lfloor N/2\rfloor.
\end{aligned}\tag{2-5}$$

Real audio has conjugate-symmetric negative frequencies, so we store only non-negative bins $0\le k\le\lfloor N/2\rfloor$. To stitch windowed frames back without ripples, shifted windows must satisfy **Constant Overlap-Add (COLA)**—stacking like roof tiles to a flat horizontal height across the active region. Figure 187 visualizes both COLA tiling and the `[k,\ell]` brick wall (click [open full resolution](../figures_en/fig187_stft_wola_tiles.png)):

![Figure 187: STFT window tiling (COLA constant sum) and k, l time-frequency grid intuition](../figures_en/fig187_stft_wola_tiles.png)

In Figure 187(a), a periodic Hann window at $50\%$ overlap ($H=N/2$) sums identically to `1.00`. In `(b)`, $75\%$ overlap ($H=N/4$) sums flat to `2.00`, tolerating aggressive spectral edits. Panel `(c)` shows FFT columns assembling the `[k,\ell]` grid, where each highlighted brick $X_m[k,\ell]$ holds magnitude and phase.

**Quick check (1-second 4-mic STFT size)**: At $f_s=16\ \mathrm{kHz}$ ($16000$ samples) with $N_w=N=512$ ($32\ \mathrm{ms}$) and $H=128$ ($8\ \mathrm{ms}$, $75\%$ overlap), unpadded framing produces $\lfloor(16000-512)/128\rfloor+1=122$ frames (or $126$ frames with `center=True`; see [E02-01](#e02-01)) and $257$ one-sided bins ($31.25\ \mathrm{Hz}$ spacing). One second becomes $257\times 122=31354$ cells, each holding a $4\times 1$ spatial vector. Note that endpoint padding adds time frames, whereas intra-frame zero-padding ($N>N_w$) interpolates frequency samples without narrowing window mainlobes.

**Multiplicative Transfer Function (MTF) and shutter-blur limit**: Approximating time convolution Eq. (2-2) as single-frame bin multiplication $X_m[k,\ell]\approx H_m[k]S[k,\ell]+V_m[k,\ell]$ is the **MTF approximation**. Think of a **camera shutter**: if room echoes finish well inside a $32\ \mathrm{ms}$ shutter ($N_w\gg Q$), each frame is sharp (MTF holds). When $500\ \mathrm{ms}$ reverberation outlasts the shutter, energy streaks across a dozen frames. Stretching windows to $2\ \mathrm{s}$ would blur syllables and add $2\ \mathrm{s}$ latency, so Chapters 6 and 7 switch to the cross-frame **Convolutive Transfer Function (CTF)** $X_m[k,\ell]\approx\sum_{p=0}^{P-1}H_m[k,p]S[k,\ell-p]+V_m[k,\ell]$ ([Talmon et al., IEEE TASLP 2009](https://doi.org/10.1109/TASL.2008.2009576)).

![Figure 45 Finite-window multiplication vs. full linear convolution across three cases](../figures_en/fig45_stft_convolution.png)

Figure 45 illustrates MTF errors on a 4-point toy example. Panel `(a)` gives exact linear convolution. Panel `(b)` shows 4-point DFT multiplication wrapping tail samples back to the start via circular convolution, corrupting $n=1$. Panel `(c)` zero-pads to 8 points to stop wrap-around, yet windowing does not commute with convolution and drops the tail ([E02-14](#e02-14)).

<a name="sec-2-5-2"></a>

#### 2.5.2 From Multichannel Snapshots to the Spatial Covariance Matrix

At fixed bin $k$ and frame $\ell$, stacking all $M$ channels into $\vec x_\ell=\vec x[k,\ell]\in\mathbb{C}^{M\times 1}$ forms one **snapshot**. Averaging conjugate outer products over $L$ frames yields the sample **spatial covariance matrix** (second-moment matrix):

$$\begin{aligned}
\vec x_\ell&=\vec x[k,\ell],\\
\hat{\mathbf R}_{xx}[k]
&=\frac1L\sum_{\ell=1}^{L}\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{2-6}$$

Directly mirroring Chapter 1's scalar identity $P_u=V_N+\bar u^2$, uncentered $\hat{\mathbf R}_{xx}$ and centered sample covariance $\hat{\mathbf C}_L=\frac1L\sum_{\ell=1}^L(\vec x_\ell-\bar{\vec x})(\vec x_\ell-\bar{\vec x})^H$ obey:

$$\begin{aligned}
\hat{\mathbf C}_L
&=\frac1L\sum_{\ell=1}^{L}
(\vec x_\ell-\bar{\vec x})(\vec x_\ell-\bar{\vec x})^H,\\
\hat{\mathbf R}_{xx}
&=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^{H}.
\end{aligned}\tag{2-7}$$

**Reading an $M\times M$ matrix at a glance**: Compute the outer product of $\vec x=[1,2\mathrm{j}]^\top$:

$$
\vec x\vec x^H = \begin{bmatrix}1\\2\mathrm{j}\end{bmatrix}\begin{bmatrix}1 & -2\mathrm{j}\end{bmatrix} = \begin{bmatrix}1 & -2\mathrm{j}\\ 2\mathrm{j} & 4\end{bmatrix}.
$$

Two geometric facts unlock every later chapter:

- **Main diagonal ($i=j$) = per-channel power**: Always real and non-negative ($|X_m|^2$), recording each mic's loudness.
- **Off-diagonal ($i\ne j$) = cross-mic coherence and directional phase**: Symmetric entries are complex conjugates ($\mathbf R^H=\mathbf R$, Hermitian). If two mics observe $A_\ell e^{\mathrm{j}\psi_\ell}$ and $A_\ell e^{\mathrm{j}(\psi_\ell+\phi)}$, random speech phase $\psi_\ell$ cancels out in $X_{2,\ell}X_{1,\ell}^* = A_\ell^2 e^{\mathrm{j}\phi}$, letting constant directional phase $\phi$ accumulate cleanly across frames.

![Figure 6 From multichannel waveforms to the spatial covariance matrix](../figures_en/fig06_stft_cov.png)

Trace Figure 6 from `(a) → (b) → (c)`: overlapping frames `(a)` assemble spectrogram `(b)` where the white cross slices snapshot $\vec x[k,\ell]$; `(c)` displays $|\mathbf R_{xx}|$ on an 8-mic ULA, where constant-lag diagonals form neat Toeplitz stripes and off-diagonal phases encode bearing. Panel `(d)` previewing eigenvalue separation into signal and noise subspaces unfolds in [Chapter 4](04_doa-estimation.md) and [Chapter 5](05_beamforming.md).

Watch one finite-sample pitfall: **rank deficiency from scarce snapshots**. Because Eq. (2-6) sums $L$ rank-one matrices, $\operatorname{rank}(\hat{\mathbf R}_{xx})\le \min(M,L)$. Whenever $L<M$ (or $75\%$ frame overlap cuts independent degrees of freedom), near-zero eigenvalues break inversion. **Linear shrinkage** stabilizes $\hat{\mathbf R}_{xx}$ toward scaled identity ($\bar\sigma_x^2=\operatorname{tr}\hat{\mathbf R}_{xx}/M$, $\rho\in[0,1]$):

$$\begin{aligned}
\hat{\mathbf R}_{\mathrm{shrink}}[k]
&=(1-\rho)\,\hat{\mathbf R}_{xx}[k]
+\rho\,\bar\sigma_x^2\mathbf I.
\end{aligned}\tag{2-8}$$

Whenever data are nonzero and $\rho>0$, all eigenvalues stay strictly positive for stable inversion. Remember too that ideal decomposition $\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I$ assumes uncorrelated source and spatially white noise (breakdown counterexample in [E02-15](#e02-15)).

<a name="sec-2-5-3"></a>

#### 2.5.3 STFT Synthesis: WOLA, NOLA, and Real-Spectrum Endpoints [★★ Advanced]

> **Reading Guide**: On a first pass, remember "inverse FFT, multiply by synthesis window, overlap-add, and normalize by squared window sum (WOLA)." Return here when coding an STFT engine.

After spectral processing, inverse real FFT gives frame $z_{m,\ell}[q]$. Multiplying again by tapered synthesis window $g[q]$ smooths frame edges, and dividing the overlap-add sum by $D_g[n]$ performs **Weighted Overlap-Add (WOLA)**:

$$\begin{aligned}
q_\ell&=n-\ell H,\qquad
D_g[n]=\sum_\ell g^2[q_\ell],\\
\hat x_m[n]
&=\frac{1}{D_g[n]}\sum_\ell g[q_\ell]\,z_{m,\ell}[q_\ell].
\end{aligned}\tag{2-9}$$

For unmodified spectra, $z_{m,\ell}[q_\ell]=x_m[n]g[q_\ell]$ cancels $D_g[n]$ identically. Exact reconstruction therefore holds wherever the **Nonzero Overlap-Add (NOLA)** condition $D_g[n]>0$ is met (code typically guards $D_g[n]>10^{-12}$; see [SciPy `check_NOLA` docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html)). Enabling `center=True` pads half a window on both ends so periodic Hann zeros never erase edge samples ([E02-03](#e02-03)).

Before calling inverse FFT on edited one-sided spectra, enforce **real-spectrum endpoint symmetry**: DC ($k=0$) and even-$N$ Nyquist ($k=N/2$) must be strictly real. Odd-$N$ FFTs have no Nyquist bin, so their top bin keeps its imaginary part (hand check in [E02-12](#e02-12); cross-frame conflict projection in [E02-18](#e02-18)).

##### Algorithm 2.3: WOLA-STFT Perfect Reconstruction (COLA/Dual Window) and the CTF Model

**Physical Intuition**: WOLA slices a waveform into overlapping analysis frames and stitches edited spectra back via a synthesis window; whenever overlapping squared windows stay positive, a unique canonical dual window minimizes reconstruction error. Yet when room reverberation far outlasts one STFT frame ($L_{\mathrm{RIR}}\gg N_w$), single-frame narrowband multiplication (MTF) breaks down and becomes a cross-frame, cross-band **Convolutive Transfer Function (CTF)** ([Avargel and Cohen, IEEE TASLP 2007](https://doi.org/10.1109/TASL.2006.889720); [Talmon et al., IEEE TASLP 2009](https://doi.org/10.1109/TASL.2008.2009576)).

**Step-by-Step Derivation**: Given analysis window $w_a[q]$, synthesis window $w_s[q]$ (length $N_w$), and hop $H$, unmodified reconstruction scales each sample by $\sum_\ell w_s[n-\ell H]w_a[n-\ell H]$. Perfect reconstruction (the COLA identity) therefore requires:

$$
\sum_{\ell=-\infty}^{\infty} w_s[n - \ell H]\,w_a[n - \ell H] \equiv 1.
$$

After spectral modification into $\tilde X[k,\ell]$, minimizing the squared STFT consistency error $\sum_{k,\ell}|\mathrm{STFT}\{\hat x\}[k,\ell]-\tilde X[k,\ell]|^2$ with respect to $\hat x[n]$ produces the **canonical least-squares dual synthesis window**:

$$
w_s^\star[q] = \frac{w_a[q]}{\sum_{r\in\mathbb{Z}} w_a^2[q - r H]}, \qquad
\text{NOLA guard:}\ \min_{q}\sum_{r\in\mathbb{Z}} w_a^2[q - r H] > 0.
$$

Next, derive the exact STFT-domain CTF from time-domain linear convolution $x[n]=\sum_{m=0}^{L_{\mathrm{RIR}}-1} h[m]\,s[n-m]$. Substituting the inverse STFT expansion of $s[n-m]$ into forward STFT Eq. (2-5), setting frame lag $p=\ell-\ell'$, and swapping sums yields the **exact cross-band CTF**:

$$
X[k,\ell] = \sum_{k'=0}^{N-1}\sum_{p=p_{\min}}^{p_{\max}} H[k, k', p]\,S[k', \ell - p],
\qquad
H[k, k', p] = \left.(h * \phi_{k,k'})\right|_{n=pH}.
$$

Here the analysis-synthesis cross-ambiguity kernel is:

$$
\phi_{k,k'}[n] = \frac{1}{N}\sum_{q=0}^{N_w-1} w_a[q]\,w_s[q-n]\,e^{-\mathrm{j}\frac{2\pi}{N}(k-k')q}\,e^{\mathrm{j}\frac{2\pi k'}{N}n}.
$$

Splitting $k'=k$ from $k'\ne k$ separates the main in-band convolution from inter-band leakage:

$$
X[k,\ell] = \underbrace{\sum_{p=p_{\min}}^{p_{\max}} H[k,k,p]\,S[k,\ell-p]}_{\text{in-band cross-frame CTF}}
+ \underbrace{\sum_{k'\ne k}\sum_{p=p_{\min}}^{p_{\max}} H[k,k',p]\,S[k',\ell-p]}_{\text{cross-band leakage}}.
$$

Because $\phi_{k,k'}[n]$ evaluates the window-product spectrum at offset $\Delta k=k-k'$, low-sidelobe windows (Hann or Blackman) with high overlap ($75\%$) suppress $|k'-k|\ge 2$ sharply. Dropping weak inter-band leakage and tiny noncausal overlap taps ($p<0$) gives the **causal $L_c$-tap in-band CTF** used in Chapters 6 and 7:

$$
X[k,\ell] \approx \sum_{p=0}^{L_c-1} H[k, p]\,S[k, \ell - p],
\qquad
L_c = \left\lceil \frac{L_{\mathrm{RIR}}}{H} \right\rceil.
$$

**Data-Flow Block Diagram and Pseudocode**:

```text
Multichannel audio x: (M, T_wav)    Time-domain RIR h[n]: (L_RIR,)
        |                                     |
        v                                     v
[1. Frame + w_a + rfft]             [A. Build cross-kernel phi_{k,k'}[n]]
    X[k,l]: (M, F, T)                         |
        |                                     v
        v                           [B. Convolve h*phi, decimate by hop H]
[2. CTF Filtering / Masking]  <----   In-band CTF H[k,p]: (F, L_c)
    Y[k,l]: (F, T)
        |
        v
[3. irfft + Dual Window w_s* + OLA] -> Reconstructed signal y_hat: (T_wav,)
```

```python
def compute_dual_window(w_a, H):
    N_w = len(w_a)
    denom = zeros(N_w, dtype=float64)
    for q in range(N_w):
        for r in range(int(ceil((q - N_w + 1) / H)), int(floor(q / H)) + 1):
            denom[q] += w_a[q - r * H] ** 2
    assert denom.min() > 1e-8, "NOLA condition violated"
    return w_a / denom

def rir_to_sameband_ctf(h, w_a, w_s, H, n_fft):
    N_w, F = len(w_a), n_fft // 2 + 1
    n_idx = arange(-(N_w - 1), N_w)
    phi_0 = correlate(w_a, w_s, mode="full") / float(n_fft)
    p_min = -int(ceil((N_w - 1) / H))
    p_max = int(ceil((len(h) + N_w - 1) / H))
    p_grid = arange(p_min, p_max + 1)
    H_ctf = zeros((F, len(p_grid)), dtype=complex128)
    for k in range(F):
        conv_full = convolve(h, phi_0 * exp(1j * 2*pi*k*n_idx / n_fft), mode="full")
        for idx_p, p in enumerate(p_grid):
            pos = p * H + (N_w - 1)
            if 0 <= pos < len(conv_full):
                H_ctf[k, idx_p] = conv_full[pos]
    return H_ctf, p_grid
```

**Hand-Worked Toy Example ($512$-pt / $16\ \mathrm{kHz}$ / $T_{60}=0.6\ \mathrm{s}$)**: Take $f_s=16\ \mathrm{kHz}$, $N_w=N=512$ ($32.0\ \mathrm{ms}$), $75\%$ overlap hop $H=128$ ($8.0\ \mathrm{ms}$), and periodic $\sqrt{\mathrm{Hann}}$ analysis window $w_a$. Summing shifted squares gives $\sum_r w_a^2[q-rH]\equiv 2.000$ at every index, so the canonical dual synthesis window is $w_s^\star[q]=\tfrac12 w_a[q]$ with round-trip error below $-140\ \mathrm{dB}$.

Now place this STFT in a $T_{60}=0.6\ \mathrm{s}$ room: the RIR spans $L_{\mathrm{RIR}}=0.6\times 16000=9600$ samples—**$18.75\times$ longer** than a $512$-sample window. Single-frame MTF covers only $5.33\%$ of the impulse support, leaking $94.7\%$ across later frames. In-band CTF needs $L_c=\lceil 9600/128\rceil=75$ causal taps (plus $p_0=\lceil N_w/H\rceil-1=3$ noncausal overlap taps if kept exact). In practice, switching from MTF to in-band CTF lifts approximation SDR from negative dB into $+14\text{--}+17\ \mathrm{dB}$, while adding adjacent bands $|k'-k|\le 1$ exceeds $+28\ \mathrm{dB}$.

![Figure 264: Farina ESS harmonic left-shift separation and MTF vs. CTF modeling error](../figures_en/fig264_ess_harmonics_and_ctf_error.png)

Figure 264 is independently redrawn after Farina (2000) and Talmon et al. (2009) via pure NumPy simulation at $f_s=16\ \mathrm{kHz}$. Panel `(a)` verifies the §2.4.4 ESS deconvolution packing 2nd and 3rd harmonics onto $-L_s\ln 2$ and $-L_s\ln 3$; panel `(b)` shows single-frame MTF error collapsing near $0\ \mathrm{dB}$ at $N_w=512$ whereas 3-band and identified in-band CTF remain near $-20\ \mathrm{dB}$ and $-29\ \mathrm{dB}$.

**Validity & Failure Boundaries**: Whenever $H$ is too large and $D[n]$ hits zero (violating NOLA), missing samples cannot be recovered. Low-overlap rectangular windows carry $-13\ \mathrm{dB}$ sidelobes that inflate cross-band leakage and break in-band CTF. Ultra-low-latency links can use asymmetric dual windows with a long left tail and short right rise to cut algorithmic delay at a modest modification-error trade-off.

<a name="sec-2-5-4"></a>

#### 2.5.4 Recursive Covariance: Initialization and Effective Weight [★★ Advanced]

Streaming systems replace batch averaging with a forgetting-factor **Exponential Moving Average (EMA)** using $\alpha\in(0,1)$ and non-negative frame mask $q_\ell\ge 0$, starting from $\mathbf S_0=\mathbf 0$ and $b_0=0$:

$$
\mathbf S_\ell = \alpha\,\mathbf S_{\ell-1} + (1-\alpha)\,q_\ell\,\vec x_\ell\vec x_\ell^H, \qquad
b_\ell = \alpha\,b_{\ell-1} + (1-\alpha)\,q_\ell, \qquad
\hat{\mathbf R}_\ell = \frac{\mathbf S_\ell}{b_\ell}.
$$

Dividing by cumulative weight $b_\ell$ removes zero-init startup bias immediately ([E02-05](#e02-05)). When changing hop interval $\Delta t_{\mathrm{upd}}$, recompute $\alpha$ from physical time constant $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$ ([E02-07](#e02-07)). If $b_\ell=0$, fall back to the last valid matrix rather than fabricating zeros; rescale tiny masks by their peak to prevent underflow ([E02-06](#e02-06)).

##### Algorithm 2.4: Diffuse-Field Coherence and Robust Spatial Covariance Estimation (RMB, Ledoit–Wolf/OAS, and EMA)

**Physical Intuition**: Indoor late reverberation and ambient room noise exhibit structured distance- and frequency-dependent spatial coherence rather than independent white noise. Moreover, inverting a sample covariance $\mathbf S$ built from too few frames leads to rank deficiency and blown-up weights. We therefore pair the RMB sample-size law with closed-form Ledoit–Wolf/OAS shrinkage and streaming EMA tracking.

**Step-by-Step Derivation**: First compare isotropic diffuse spatial coherence across sensor spacing $d_{ij}=\|\vec r_i-\vec r_j\|_2$ at wavenumber $\kappa=2\pi f/c$:

$$
\Gamma_{\mathrm{3D}}(f, d_{ij}) = \frac{\sin(\kappa d_{ij})}{\kappa d_{ij}} = \operatorname{sinc}\!\left(\frac{2f d_{ij}}{c}\right),
\qquad
\Gamma_{\mathrm{2D}}(f, d_{ij}) = J_0(\kappa d_{ij}) = J_0\!\left(\frac{2\pi f d_{ij}}{c}\right).
$$

3D spherical isotropy integrates over full solid angle to yield $\operatorname{sinc}$ with first zero at $f_0^{\mathrm{3D}}=c/(2d_{ij})$; 2D cylindrical isotropy integrates over the horizontal ring to yield Bessel $J_0$ with a lower first zero at $f_0^{\mathrm{2D}}\approx 2.4048\,c/(2\pi d_{ij})$. For $d_{ij}=4\ \mathrm{cm}$, these zeros fall at $4287.5\ \mathrm{Hz}$ and $3282.0\ \mathrm{Hz}$ ([E02-19](#e02-19)).

Next consider finite-snapshot inversion via the **Reed–Mallett–Brennan (RMB) theorem** ([Reed et al., IEEE TAES 1974](https://doi.org/10.1109/TAES.1974.307893)). For $L$ independent circularly symmetric complex Gaussian snapshots across $M$ sensors ($L\mathbf S\sim\mathcal{CW}_M(L,\mathbf R)$), the normalized MVDR output SINR loss factor $\rho_{\mathrm{RMB}}=\mathrm{SINR}_{\mathrm{hat}}/\mathrm{SINR}_{\mathrm{opt}}\in(0,1]$ follows $\mathrm{Beta}(L+2-M,\,M-1)$ with exact expectation:

$$
\mathbb{E}[\rho_{\mathrm{RMB}}] = \frac{L + 2 - M}{L + 1} \ge \frac{1}{2}
\quad\Longleftrightarrow\quad
L \ge 2M - 3.
$$

Keeping average SNR loss within $3\ \mathrm{dB}$ thus demands at least $2M-3$ **independent** snapshots. Under $75\%$ overlapping STFT frames, correlation shrinks effective snapshots by $c_{\mathrm{ovlp}}\approx 2.0\text{--}2.5$ ($L_{\mathrm{eff}}\approx L/c_{\mathrm{ovlp}}$), so an 8-mic array typically needs $32\text{--}40$ frames ($\approx 0.3\ \mathrm{s}$) before sample inversion stabilizes.

When fast adaptation leaves $L<2M-3$ (or $L<M$ rank-deficient), shrink $\mathbf S$ toward scaled identity $\mathbf F=\frac{\operatorname{tr}(\mathbf S)}{M}\mathbf I_M$ via $\hat{\mathbf R}_{\mathrm{shrink}}=(1-\rho)\mathbf S+\rho\mathbf F$ (Eq. (2-8)) to minimize expected Frobenius MSE $\mathbb{E}[\|\hat{\mathbf R}_{\mathrm{shrink}}-\mathbf R\|_F^2]$:

- **Distribution-free complex Ledoit–Wolf shrinkage** ([Ledoit and Wolf, JMVA 2004](https://www.sciencedirect.com/science/article/pii/S0047259X03000964)):

  $$
  \hat\rho_{\mathrm{LW}} = \operatorname{clip}_{[0,1]}\!\left(
  \frac{\frac{1}{L^2}\sum_{\ell=1}^{L}\|\vec x_\ell\|_2^4 - \frac{1}{L}\|\mathbf S\|_F^2}
  {\|\mathbf S\|_F^2 - \frac{1}{M}(\operatorname{tr}\mathbf S)^2}
  \right).
  $$

- **Complex Gaussian Oracle Approximating Shrinkage (OAS)** ([Chen et al., IEEE TSP 2010](https://doi.org/10.1109/TSP.2010.2053029)): Achieves lower variance at small $L\lesssim M$. Using circular complex Gaussian moments $\mathbb{E}[\|\mathbf S\|_F^2]=\|\mathbf R\|_F^2+\frac1L(\operatorname{tr}\mathbf R)^2$ and $\mathbb{E}[(\operatorname{tr}\mathbf S)^2]=(\operatorname{tr}\mathbf R)^2+\frac1L\|\mathbf R\|_F^2$ yields the complex fixed-point solution:

  $$
  \hat\rho_{\mathrm{OAS}}^{\mathbb{C}} = \operatorname{clip}_{[0,1]}\!\left(
  \frac{(\operatorname{tr}\mathbf S)^2 - \frac{1}{M}\|\mathbf S\|_F^2}
  {\left(L - \frac{1}{M}\right)\left(\|\mathbf S\|_F^2 - \frac{1}{M}(\operatorname{tr}\mathbf S)^2\right)}
  \right).
  $$

For real-time streaming, combine speech-presence probability $p_s[k,\ell]\in[0,1]$ with forgetting factor $\alpha\in(0,1)$, setting physical time constant $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$ and steady-state effective window $L_{\mathrm{ema}}=\frac{1+\alpha}{1-\alpha}$:

$$
\tilde{\mathbf R}_{nn}[k,\ell] = \alpha\,\tilde{\mathbf R}_{nn}[k,\ell-1] + (1-\alpha)\,(1-p_s[k,\ell])\,\vec x[k,\ell]\vec x^H[k,\ell],
\qquad
\hat{\mathbf R}_{nn}[k,\ell] = \frac{\tilde{\mathbf R}_{nn}[k,\ell]}{\max(b_n[k,\ell], \varepsilon_b)}.
$$

**Data-Flow Block Diagram and Pseudocode**:

```text
Current snapshot x[k,l]: (F, M)   Speech presence prob p_s[k,l]: (F,)
         |                                  |
         v                                  v
[1. Outer product x x^H]           [2. Noise weight w_n = 1 - p_s]
         |                                  |
         +---------------+------------------+
                         v
[3. Unbiased EMA update of R_tilde and weight b_n] (effective L_eff)
                         |
                         v
[4. Complex OAS rho* -> (1-rho*)S + rho*(tr(S)/M)*I]
                         |
                         v
[5. Enforce Hermitian (R + R^H)/2] -> Feed Ch. 4/5 DOA & MVDR solvers
```

```python
def complex_oas_shrinkage(S, L_eff, eps=1e-12):
    M = S.shape[0]
    S = 0.5 * (S + S.conj().T)
    tr_S = real(trace(S))
    tr_S2 = real(sum(abs(S) ** 2))
    denom = (max(L_eff, 1.0) - 1.0 / M) * (tr_S2 - (tr_S ** 2) / M)
    if denom <= eps:
        rho = 1.0
    else:
        rho = float(clip(((tr_S ** 2) - tr_S2 / M) / denom, 0.0, 1.0))
    R_hat = (1.0 - rho) * S + rho * (tr_S / M) * eye(M, dtype=complex128)
    return 0.5 * (R_hat + R_hat.conj().T), rho

def update_ema_noise_cov(R_tilde, b_n, x_vec, p_s, alpha=0.96, eps_b=1e-8):
    w_n = 1.0 - float(clip(p_s, 0.0, 1.0))
    R_tilde = alpha * R_tilde + (1.0 - alpha) * w_n * outer(x_vec, x_vec.conj())
    b_n = alpha * b_n + (1.0 - alpha) * w_n
    L_eff = min(b_n / max(1.0 - alpha, 1e-6), (1.0 + alpha) / (1.0 - alpha))
    R_raw = R_tilde / max(b_n, eps_b)
    R_reg, rho = complex_oas_shrinkage(R_raw, L_eff)
    return R_tilde, b_n, R_reg, rho
```

**Hand-Worked Toy Example**: First check RMB for an $M=8$ array: at $L=10$ independent frames, $\mathbb{E}[\rho_{\mathrm{RMB}}]=4/11\approx 0.364$ ($-4.39\ \mathrm{dB}$ loss); the threshold $L=2M-3=13$ hits $0.500$ ($-3.01\ \mathrm{dB}$); and $L=32$ reaches $0.788$ ($-1.04\ \mathrm{dB}$).

Next compute complex OAS by hand for $M=2$, $L=4$, and $\mathbf S=\begin{bmatrix}3 & 1+\mathrm{j}\\ 1-\mathrm{j} & 1\end{bmatrix}$. We have $\operatorname{tr}\mathbf S=4$ and $\|\mathbf S\|_F^2=9+1+2+2=14$. Plugging into $\hat\rho_{\mathrm{OAS}}^{\mathbb{C}}$ gives numerator $4^2-14/2=9$ and denominator $(4-0.5)(14-16/2)=21$, so $\hat\rho_{\mathrm{OAS}}^{\mathbb{C}}=9/21\approx 0.4286$. Shrinking toward $\mathbf F=2\mathbf I_2$ moves eigenvalues from $[0.268,3.732]$ (condition number **`13.93`**) to $[1.010,2.990]$ (condition number **`2.96`**). For streaming EMA at $H=8\ \mathrm{ms}$, $\alpha=0.96$ yields $\tau_{\mathrm{ema}}\approx 196\ \mathrm{ms}$ ($L_{\mathrm{ema}}=49$ frames, nimble tracking with higher variance), whereas $\alpha=0.99$ extends to $\tau_{\mathrm{ema}}\approx 796\ \mathrm{ms}$ ($L_{\mathrm{ema}}=199$ frames, smoother noise estimates but slower motion response).

**Validity & Failure Boundaries**: OAS assumes stationary circular complex Gaussian snapshots and an isotropic target $\mathbf F$, so sudden point-source transients slightly soften spatial nulls. Streaming EMA must guard against $b_n$ decaying to zero during long uninterrupted speech and recalibrate $\alpha$ whenever hop duration changes.

![Figure 224: WOLA analysis-synthesis, CTF convolutive transfer function, and OAS covariance regularization flow](../figures_en/fig224_wola_ctf_oas_covariance_flow.png)

Figure 224 connects the WOLA/CTF path from §2.5.3 with the covariance shrinkage loop in this section. The upper branch runs windowed analysis, cross-band CTF modeling, and canonical dual-window OLA synthesis, while the lower branch supplies full-rank covariance estimates $\hat{\mathbf R}$ via RMB checks, LW/complex OAS shrinkage, and dual-mask EMA.

<a name="sec-2-5-5"></a>

#### 2.5.5 Real Recordings: Why Cross-Terms Cannot Be Ignored

How far does real ambient noise depart from "$1/M$" white-noise scaling? Take the first $10\ \mathrm{s}$ ($16\ \mathrm{kHz}$) of `NRIVER` (16-mic rushing river, CC BY-SA 3.0) from the public [DEMAND database](https://zenodo.org/records/1227121). Splitting equal-average power into diagonal vs. cross-channel terms gives:

$$
\frac{1}{N_{\mathrm{sig}}}\sum_{n=0}^{N_{\mathrm{sig}}-1}y^2[n]
= \frac{1}{M^2}\sum_{i=1}^{M}R_{ii} + \frac{1}{M^2}\sum_{i\ne j}R_{ij}.
$$

Measured powers in dimensionless full-scale squared ($\mathrm{FS}^2$, details in the [real-audio notes](../codes/chapters/ch02/real_audio/README.md)):

| Averaged Channels | Diagonal-Only Prediction | Actual Averaged Power (with Cross-Terms) | Deviation vs. Independent Prediction (dB) |
|---|---:|---:|---:|
| Channels 1–2 ($M=2$) | $5.653\times10^{-6}$ | $6.684\times10^{-6}$ | $+0.73$ |
| Channels 1–16 ($M=16$) | $6.857\times10^{-7}$ | $1.810\times10^{-6}$ | **`+4.21`** |

Across 16 mics, $240$ ordered cross-terms leave actual residual noise **$4.21\ \mathrm{dB}$ higher** ($2.64\times$ power) than independent white-noise theory predicts. Lower your volume and compare these four archived recordings (shared gain 1; logs in [Experiment R01](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#51-r01-spatial-channel-cross-terms-in-real-16-mic-river-recordings-dedicated-manifest-4-wavs)):

- [Channel 1 single-mic river reference](../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav)
- [2-channel zero-delay average](../codes/chapters/ch02/real_audio/demand_nriver_mean02_10s.wav) (`+0.73 dB` above diagonal prediction)
- [16-channel zero-delay average](../codes/chapters/ch02/real_audio/demand_nriver_mean16_10s.wav) (`+4.21 dB` above diagonal prediction; low-frequency rumble persists)
- [16-channel synchronized raw recording (for analysis)](../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav)

Toggle between clips 1 and 3: fine high-frequency water hiss softens sharply across 16 mics (short wavelengths decorrelate quickly), whereas deep low-frequency river rumble stays strong (long wavelengths stack in phase). Your ears hear spatial coherence directly.

<a name="sec-2-5-6"></a>

#### 2.5.6 How Speech Signals Reshape Estimation Conditions

Three traits of human speech directly steer later algorithms. First, **voiced pitch harmonics** create false periodic cross-correlation peaks, motivating whitened GCC-PHAT in Chapter 4. Second, **short-time stationarity ($20\text{--}30\ \mathrm{ms}$) and long-term non-stationarity** dictate STFT frame length and EMA tracking. Third, **time-frequency sparsity (W-disjoint orthogonality)** leaves most STFT bins dominated by a single talker, enabling Chapter 8 mask-based separation.

> **Unit B Self-Check (§2.4–2.5)**: (1) RIR splits into direct, early, and late stages; $T_{60}$ measures decay rate while DRR and $d_c$ measure direct dominance; (2) STFT uses unified `[k,\ell]`, COLA/NOLA guarantees clean synthesis, and long echoes break single-frame MTF; (3) covariance diagonals store channel power, off-diagonals store bearing phase, and real-world cross-terms cannot be ignored.

<a name="sec-2-6"></a>

### 2.6 Acoustic Flashlight Primer: Uniform Delay-and-Sum (DSB) Beampatterns

Given steering vector $\vec a(f,\Omega)$ and weights $\vec w$, narrowband linear spatial filtering and complex spatial response read:

$$\begin{aligned}
y&=\vec w^H\vec x,\\
B(f,\Omega)&=\vec w^H\vec a(f,\Omega).
\end{aligned}\tag{2-10}$$

The simplest, most robust beamformer is **uniform Delay-and-Sum Beamforming (DSB)**: set $\vec w = \frac{1}{M}\vec a(f,\Omega_0)$ so §2.3.3's conjugate lock pins the look direction to $\vec w^H\vec a(f,\Omega_0)=1+0\mathrm{j}$. Plotting magnitude $|B(f,\Omega)|$ across angle yields the **beampattern**.

Picture an acoustic **flashlight** (Figure 7): the **mainlobe** is the bright central spot aimed at the talker, **sidelobes** are faint off-axis rings, and **nulls** are dark blind spots. Once spacing exceeds half a wavelength, **grating lobes** throw full-brightness ghost spots into unwanted directions.

![Figure 7 Beampattern anatomy and spatial-aliasing grating lobes](../figures_en/fig07_beampattern_anatomy.png)

In Figure 7(a), an 8-mic half-wave ($d=\lambda/2$) DSB steered to $+30^\circ$ holds a $-3\ \mathrm{dB}$ beamwidth of $\approx 14.8^\circ$ with a $-12.8\ \mathrm{dB}$ peak sidelobe. In Figure 7(b), stretching spacing to $d=\lambda$ at $+60^\circ$ narrows the mainlobe yet spawns a $0\ \mathrm{dB}$ ghost grating lobe at $-7.7^\circ$.

Four concise yardsticks characterize any DSB beampattern; superdirective and adaptive MVDR designs follow in [Chapter 5](05_beamforming.md).

<a name="sec-2-6-1"></a>

#### 2.6.1 Half-Power Beamwidth (HPBW): How Wide Is the Mainlobe?

**Half-Power Beamwidth (HPBW)** spans the two angles flanking the mainlobe peak where power drops to half ($-3.01\ \mathrm{dB}$, amplitude $1/\sqrt{2}$). To sum the geometric series cleanly on an $M$-mic ULA, temporarily use 0-based loop index $i=0,1,\dots,M-1$ (position $id$) and residual phase $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$. Equal-weight DSB yields the Dirichlet kernel $|B(\psi)|=\bigl|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\bigr|$. Away from endfire at moderate $M$, root $x_{3\mathrm{dB}}\approx 1.39156$ of $|\sin x/x|=1/\sqrt{2}$ yields the narrow-beam formula (in $\mathrm{rad}$):

$$\begin{aligned}
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md\cos\theta_0}.
\end{aligned}\tag{2-11}$$

Larger electrical aperture $Md/\lambda$ narrows the spot, while steering toward endfire ($\cos\theta_0\to 0$) widens it sharply. At low frequencies on small apertures (such as $7\ \mathrm{cm}$ at $1\ \mathrm{kHz}$), Eq. (2-11) breaks down—evaluate the exact array factor to test whether $-3\ \mathrm{dB}$ crossings even exist ([Chapter 3 §3.2.1](03_array-geometry.md#sec-3-2-1)).

<a name="sec-2-6-2"></a>

#### 2.6.2 Side Lobe Level (SLL): How Much Leaks Off-Axis?

**Side Lobe Level (SLL)** is the tallest off-axis peak in visible space relative to the mainlobe (in dB). Equal-weight DSB acts like a rectangular spatial window whose first sidelobe converges to **$-13.26\ \mathrm{dB}$** at large $M$ ($\approx -11.30\ \mathrm{dB}$ for 4 mics, $\approx -12.8\ \mathrm{dB}$ for 8 mics in Figure 7(a)). Tapering edge weights lowers sidelobes while widening the mainlobe; carving deep nulls toward specific interferers belongs to [Chapter 5 §5.3](05_beamforming.md#sec-5-3).

<a name="sec-2-6-3"></a>

#### 2.6.3 Directivity Index (DI): Directional Advantage in Diffuse Reverberation

**Directivity Index (DI)** compares target power gain against the full 3D spherical average power gain ($\mathrm{d}\Omega=\cos\phi_{\mathrm{el}}\,\mathrm{d}\theta\,\mathrm{d}\phi_{\mathrm{el}}$), measuring suppression of isotropic late reverberation:

$$\begin{aligned}
\mathrm{DI}&=10\log_{10}\frac{|B(\Omega_0)|^2}
{\frac{1}{4\pi}\int_{4\pi} |B(\Omega)|^2\,\mathrm{d}\Omega}.
\end{aligned}\tag{2-12}$$

Any single omnidirectional mic has $\mathrm{DI}=0\ \mathrm{dB}$. Higher $\mathrm{DI}$ means stronger diffuse-reverberation rejection (3D spherical vs. 2D horizontal averaging is compared in [E02-10](#e02-10); superdirective DI maximization lives in [Chapter 5 §5.4](05_beamforming.md#sec-5-4)).

<a name="sec-2-6-4"></a>

#### 2.6.4 White Noise Gain (WNG): Is Sensor Self-Noise Amplified?

Extending [Chapter 1 §1.1.6](01_problem-definition.md#sec-1-1-6) to complex weights, **White Noise Gain (WNG)** measures SNR improvement against spatially white sensor self-noise:

$$\begin{aligned}
\mathrm{WNG}&=\frac{|\vec w^H\vec a(\theta_0)|^2}{\|\vec w\|_2^2},\\
\mathrm{WNG}_{\mathrm{dB}}&=10\log_{10}\mathrm{WNG}.
\end{aligned}\tag{2-13}$$

Under distortionless constraint $\vec w^H\vec a(\theta_0)=1$, $\mathrm{WNG}=1/\|\vec w\|_2^2$. By Cauchy–Schwarz, equal-weight DSB hits the ceiling $\mathrm{WNG}=M$ ($10\log_{10}M\ \mathrm{dB}$). Large opposing weights push $\|\vec w\|_2^2>1$ and $\mathrm{WNG}_{\mathrm{dB}}<0\ \mathrm{dB}$, amplifying electronic self-noise. Balancing DI against WNG at low frequencies is the core theme of [Chapter 5 §5.4](05_beamforming.md#sec-5-4).

<a name="sec-2-6-5"></a>

#### 2.6.5 Resolution Scale and the Half-Wavelength Aliasing Limit

Conventional DSB resolution scales as $\lambda/D$ (subspace super-resolution appears in [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)). Keeping full-height grating lobes ($\sin\theta-\sin\theta_0=\pm\lambda/d$) out of $[-1,1]$ across all steering angles requires **$d<\lambda/2$**, or $f<c/(2d)$: $4.29\ \mathrm{kHz}$ at $d=4\ \mathrm{cm}$ and $8.58\ \mathrm{kHz}$ at $d=2\ \mathrm{cm}$.

You can verify broadband grating-lobe averaging immediately on real speech (`aec_dt_lpb.wav`, true angle $+30.0^\circ$) via [Toy 03 (Spatial Aliasing)](../micro_toys/toy03_spatial_aliasing.py):

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode real --en
```

At a single $4\ \mathrm{kHz}$ bin, safe $4\ \mathrm{cm}$ spacing yields `+11.30 dB` true-to-false peak margin, whereas wide $12\ \mathrm{cm}$ spacing spawns a `0.0 dB` ghost lobe at $-68.5^\circ$ (`+0.00 dB` margin). Averaging real speech energy over $2\text{--}5.5\ \mathrm{kHz}$ boosts the $4\ \mathrm{cm}$ margin to `+13.72 dB` and smears the $12\ \mathrm{cm}$ grating lobe down to `-3.7 dB` (`+3.71 dB` margin). Full wideband anti-aliasing physics follows in [Chapter 3 §3.2.1](03_array-geometry.md#sec-3-2-1).

<a name="sec-2-6-6"></a>

#### 2.6.6 Theoretical Precision Floor: Cramér–Rao Lower Bound (CRLB) Road Map

The **Cramér–Rao Lower Bound (CRLB)** sets the minimum bearing variance achievable by any unbiased estimator. Remember five physical levers: wider aperture $D$, more sensors $M$, higher frequency, higher SNR, and more independent snapshots all lower the floor. Approaching endfire ($\cos\theta\to 0$) degrades precision sharply, and CRLB checks only local curvature—it cannot flag global grating lobes. Full Schur-complement proofs and worked budgets live in [Chapter 4 §4.8.2](04_doa-estimation.md#sec-4-8-2) and the [Advanced Deep Dive](../deep-dives_en/doa-bf-advanced.md#sec-4-1).

<a name="sec-2-6-7"></a>

#### 2.6.7 Worked Example 2-1: Why DI and WNG Both Equal 6.02 dB on a Half-Wave 4-Mic DSB

Consider an $M=4$ half-wave ULA ($d=\lambda/2$) with broadside DSB weights $\vec w=[1/4,1/4,1/4,1/4]^\top$:

- **$\mathrm{WNG}_{\mathrm{dB}}$**: $\|\vec w\|_2^2=1/4$, so $\mathrm{WNG}=4$, giving **$+6.02\ \mathrm{dB}$**.
- **$\mathrm{DI}$**: In a 3D isotropic diffuse field, two omnidirectional mics separated by $r_{mn}$ share spatial coherence $\Gamma_{\mathrm{3D}}(f,r_{mn})=\operatorname{sinc}(2r_{mn}/\lambda)$ ([Chapter 0 Eq. (0-10)](00_math-foundations.md#sec-0-5-4), with normalized $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$). At $d=\lambda/2$, every distinct pair has integer $2r_{mn}/\lambda=|m-n|\in\mathbb{Z}^+$, zeroing every off-diagonal entry so $\mathbf\Gamma_{\mathrm{3D}}=\mathbf I_4$. The denominator of Eq. (2-12) matches white-noise power identically, yielding **$\mathrm{DI}=+6.02\ \mathrm{dB}$** as well.

At low frequencies ($d\ll\lambda/2$), diffuse waves stay nearly in phase ($\operatorname{sinc}(2d/\lambda)\approx 1$). DSB keeps $\mathrm{WNG}_{\mathrm{dB}}=+6.02\ \mathrm{dB}$ while $\mathrm{DI}$ collapses toward $0\ \mathrm{dB}$—explaining why 16-mic averaging in §2.5.5 cut high-frequency splash hiss while leaving low-frequency river rumble intact (2D cylindrical coherence $J_0(\kappa d)$ appears in [E02-19](#e02-19)).

> **Unit C Self-Check (§2.6)**: (1) Read a DSB beampattern like an acoustic flashlight via HPBW, SLL, DI, and WNG; (2) full-field alias protection requires $d<\lambda/2$; (3) at $d=\lambda/2$, 3D diffuse cross-coherence vanishes, making DSB's DI equal $\mathrm{WNG}_{\mathrm{dB}}$.

<a name="sec-2-7"></a>

### 2.7 Near-Field Model: Spherical Steering, Range Cues, and Model Selection [★★ Advanced]

> **Reading Guide (linking §2.2)**: You may skip this section on a first pass and move straight to [Chapter 3](03_array-geometry.md). Return here for close-talk pickup or large conference bars.

<a name="sec-2-7-1"></a>

#### 2.7.1 Reference-Normalized Spherical Steering

Place a free-field point source at 3D coordinate $\vec p$, at distance $r_m=\|\vec p-\vec r_m\|_2>0$ from Mic $m$. Absorbing Mic 1's bulk factor $\frac{1}{r_1}e^{-\mathrm{j}2\pi f r_1/c}$ into source spectrum $s$ yields the **near-field spherical steering vector**:

$$\begin{aligned}
\phi_m&=\frac{2\pi f}{c}(r_m-r_1),\\
a_m(f,\vec p)&=\frac{r_1}{r_m}e^{-\mathrm{j}\phi_m}.
\end{aligned}\tag{2-14}$$

Unlike plane-wave steering, Eq. (2-14) preserves both curved **phase differences** from $r_m-r_1$ and dimensionless **amplitude ratios $r_1/r_m$**.

<a name="sec-2-7-2"></a>

#### 2.7.2 Range Information and Broadside vs. Endfire Contrast

Center the origin at the array midpoint with source $\vec p=r\vec u$ and sensor offsets $\vec q_m$. Expanding $r_m=\sqrt{r^2-2r\vec u^\top\vec q_m+\|\vec q_m\|_2^2}$ to second order for $\|\vec q_m\|_2\ll r$ yields the **second-order Fresnel expansion**:

$$\begin{aligned}
r_m&=r-\vec u^\top\vec q_m
+\frac{\|\vec q_m\|_2^2-(\vec u^\top\vec q_m)^2}{2r}
+O\!\left(\frac{\|\vec q_m\|_2^3}{r^2}\right).
\end{aligned}\tag{2-15}$$

On an $x$-axis ULA, Eq. (2-15) simplifies to $r_m\approx r - x_m\sin\theta + \frac{x_m^2\cos^2\theta}{2r}$, highlighting a sharp broadside-versus-endfire contrast (Figure 137; click [open full resolution](../figures_en/fig137_nearfield_wavefront_mismatch.png)):

![Figure 137: Near-field spherical wavefront curvature, 1/rm decay, and broadside vs. endfire contrast](../figures_en/fig137_nearfield_wavefront_mismatch.png)

Compare both panels of Figure 137:

- **Panel `(a)` Broadside $0^\circ$ vs. endfire $90^\circ$**: At broadside ($\cos^2 0^\circ=1$), quadratic curvature peaks ($\Delta r\approx D^2/(8r)$), letting phase estimate range. At **endfire ($\cos^2 90^\circ=0$), phase curvature vanishes identically ($0^\circ$)**, yet $1/r_m$ amplitude contrast becomes large ($2\times$ at the near mic vs. $1\times$ at the far mic; see [E02-09](#e02-09)).
- **Panel `(b)` Fraunhofer far-field curves**: Broadside phase errors for $D=10,20,30\ \mathrm{cm}$ cross the $22.5^\circ$ ($\pi/8$) line at $r_F=0.23,0.93,2.10\ \mathrm{m}$. Beyond $r_F$ broadside curvature is mild, yet endfire still requires checking $1/r_m$ ratios.

<a name="sec-2-7-3"></a>

#### 2.7.3 Model Selection Must Check Both Phase and Amplitude

Choosing between far-field and near-field steering requires passing all three checks at the **highest operating frequency**: (1) $r\gg a$; (2) curvature phase within tolerance ($r\ge 2D^2/\lambda_{\min}$ for conventional beams); and (3) $r_{\max}/r_{\min}\approx 1$. Failing any check calls for spherical Eq. (2-14) (closed-form near-field distance bubbles appear in [Chapter 15 §15.3](15_target-extraction-diarization.md#sec-15-3)).

##### Algorithm 2.5: 2024–2026 Physics-Informed Neural Sound Fields and Dynamic RIR Modeling

**Physical Intuition**: Classical ISM assumes an empty rectangular box with specular walls, whereas measuring a real complex room on a dense half-wavelength 3D grid is prohibitively expensive. **Implicit neural sound fields** compress the continuous mapping from arbitrary source coordinate $\vec r_s$ and receiver coordinate $\vec r_m$ to an RIR into a differentiable network. Adding acoustic wave-equation residuals directly to the training loss yields **Physics-Informed Neural Networks (PINN-RIR)** that reconstruct physically consistent continuous sound fields from just dozens of sparse measured microphones.

Four milestone models trace this progression from implicit fitting to geometry-aware and physics-constrained fields. **NAF** ([Luo et al., NeurIPS 2022](https://arxiv.org/abs/2204.00628)) maps local spatial grid codes and emitter-listener coordinates to RIR magnitude and phase, while **INRAS** ([Su et al., NeurIPS 2022](https://openreview.net/forum?id=nZeVKeeFYf9)) decomposes propagation into scatter, surface-bounce, and listener-gather modules inspired by acoustic radiance transfer. **Mesh2IR** ([Ratnarajah et al., ACM MM 2022](https://arxiv.org/abs/2205.09248)) feeds 3D triangle meshes through graph convolutions supervised with Energy Decay Relief (EDR). **PINN-RIR** ([Karakonstantis et al., JASA 2024](https://arxiv.org/abs/2401.01206)) couples sparse room measurements with wave-equation PDE residuals to jointly recover pressure, particle velocity, and intensity.

**Step-by-Step Derivation**: Parameterize a continuous frequency-domain neural sound field as $f_\Theta(\vec r_s, \vec r_m, \omega) \mapsto \hat P(\vec r_s, \vec r_m, \omega)$ (or time-domain $\hat p_\Theta(\vec r,t)$). At source-free interior collocation points $\vec r_j\in\Omega_{\mathrm{room}}$, steady-state complex pressure obeys the homogeneous **Helmholtz wave equation** $(\nabla^2+\kappa^2)P=0$ ($\kappa=\omega/c$, equivalent to $(\nabla^2-c^{-2}\partial_t^2)p=0$ in time). Evaluating the spatial Laplacian $\nabla^2\hat P = \partial_{xx}\hat P + \partial_{yy}\hat P + \partial_{zz}\hat P$ via automatic differentiation yields a three-term physics-informed loss:

$$
\mathcal{L}_{\mathrm{total}}(\Theta)
= \underbrace{\frac{1}{N_{\mathrm{obs}}}\sum_{i=1}^{N_{\mathrm{obs}}} \left|\hat P_\Theta(\vec r_i, \omega) - P_{\mathrm{meas}}(\vec r_i, \omega)\right|^2}_{\mathcal{L}_{\mathrm{data}}\ \text{(sparse measurements)}}
+ \lambda_{\mathrm{PDE}}\underbrace{\frac{1}{N_{\mathrm{col}}}\sum_{j=1}^{N_{\mathrm{col}}} \left|\left(\nabla^2 + \kappa^2\right)\hat P_\Theta(\vec r_j, \omega)\right|^2}_{\mathcal{L}_{\mathrm{PDE}}\ \text{(Helmholtz PDE residual)}}
+ \lambda_{\mathrm{BC}}\,\mathcal{L}_{\mathrm{BC}}(\Theta).
$$

Here $\mathcal{L}_{\mathrm{BC}}$ enforces local wall-impedance boundary conditions $\frac{\partial\hat P}{\partial n}+\mathrm{j}\kappa\beta_{\mathrm{wall}}\hat P=0$ plus Energy Decay Curve (EDC) consistency, preventing unphysical energy ripples outside observed coordinates.

**Data-Flow Block Diagram and Training/Inference Pseudocode**:

```text
[Per-Room Training]
  Sparse RIR probes {(r_i, P_meas)} + Unlabeled interior points {r_j}
                  |                                    |
                  v                                    v
    [Fourier Positional Encoding + SIREN/MLP f_Theta] -> Autograd Laplacian
                  |                                    |
                  v                                    v
            Data loss L_data               Helmholtz L_PDE + Wall L_BC
                  +-----------------+------------------+
                                    v
                      AdamW joint update of parameters Theta

[Continuous Spatial Query]
  Unseen (r_s, r_m) -> Single forward pass f_Theta -> IFFT -> continuous RIR
```

```python
def pinn_rir_train_step(model, r_obs, P_obs, r_col, omega, c=343.0, lam_pde=1e-2):
    kappa2 = (omega / c) ** 2
    # 1. Sparse measured sensor fitting loss
    P_pred_obs = model(r_obs, omega)
    loss_data = mean(abs(P_pred_obs - P_obs) ** 2)
    # 2. Unlabeled collocation Helmholtz PDE residual via autograd
    r_col.requires_grad_(True)
    P_col = model(r_col, omega)
    laplacian = compute_3d_laplacian_autograd(P_col, r_col)
    loss_pde = mean(abs(laplacian + kappa2 * P_col) ** 2)
    # 3. Joint physics-informed gradient update
    loss = loss_data + lam_pde * loss_pde
    loss.backward()
    return loss
```

**Hand-Worked Toy Example**: Check how the PDE term constrains unobserved space on a 1D harmonic wave. For a true wave $\hat P(x)=A e^{-\mathrm{j}\kappa x}$, $\partial_{xx}\hat P=-\kappa^2\hat P$ makes $(\partial_{xx}+\kappa^2)\hat P\equiv 0$. If an unconstrained network drifts by $10\%$ in wavenumber ($\tilde\kappa=1.1\kappa$) between sensors, the residual jumps to $(\kappa^2-\tilde\kappa^2)\hat P=-0.21\kappa^2\hat P$, driving gradients that pull phase back onto the physical manifold.

Compare spatial sampling cost in a $5\times 4\times 3\ \mathrm{m}=60\ \mathrm{m^3}$ conference room at $1\ \mathrm{kHz}$ ($\lambda=0.343\ \mathrm{m}$): half-wavelength $\lambda/2\approx 0.172\ \mathrm{m}$ Nyquist sampling demands about **$1.19\times 10^4$** probe locations (and $\lambda/4$ conservative grids demand **$9.52\times 10^4$**), whereas PINN-RIR interpolates continuous low-to-mid-band sound pressure from dozens of sparse microphones—a two-to-three-order-of-magnitude reduction.

**Validity & Sim-to-Real Boundaries**: First, as frequency and wavenumber $\kappa$ grow, dense spatial oscillations trigger spectral bias and training instability in implicit MLPs, so wave-equation PINNs currently excel below roughly $1\text{--}2\ \mathrm{kHz}$ and pair with geometric or stochastic tails at higher bands. Second, per-room neural fields do not generalize zero-shot to unseen rooms and must adapt when doors open or listeners move. Third, training downstream multichannel neural beamformers purely on simulated or neural RIRs still faces a sharp **Sim-to-Real gap**: sub-millimeter array tolerances, enclosure scattering, and non-stationary real noise can invert rankings unless validated on genuine multichannel hardware recordings.

With our acoustic, time-frequency, statistical covariance, and neural sound-field foundations complete, Chapter 3 turns to physical 1D, differential, 2D, 3D, and sparse geometries plus hardware calibration.

<a name="sec-2-8"></a>

### 2.8 Chapter Exercises

> **Scope & Reproduction Note**: Companion synthetic WAVs isolate single-step propagation and STFT effects (conventions in the [15-Minute Quick-Start](00a_quickstart.md) and [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)). Run `E02-01`–`E02-06` via the [cross-chapter spatial exercise script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), `E02-07`–`E02-08` via the [spatial precision script](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py) and [spatial model script](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py), and `E02-09`–`E02-20` via the [Chapter 2 companion script](../codes/chapters/ch02/chapter02_experiments.py).

| Tier | Exercise IDs | Topics & Study Path |
|---|---|---|
| **Core & Foundations** | `E02-01`–`E02-17`, `E02-20` | STFT frame counts & NOLA, channel phase signs, covariance normalization & time constants, one-sided power & window factors, near-field error, DI integrals, $T_{60}$ vs. DRR, RIR & MTF convolution, source–noise correlation, ESS deconvolution, and fractional-delay interpolation |
| **★★ Advanced & Cross-Chapter** | `E02-18`, `E02-19` | `E02-18` analyzes orthogonal STFT consistency projection; parts 1–2 of `E02-19` link to §2.6.7, [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4), and [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1) diffuse zeros, while part 3 (superdirective weights) is best revisited after [Chapter 5 §5.4](05_beamforming.md#sec-5-4) |

<a id="e02-01"></a>

#### E02-01: Why Does the Same Recording Yield Two Different Frame Counts?

On a $1\ \mathrm{s}$, $8\ \mathrm{kHz}$ signal with $256$-sample window and $64$-sample hop, compare `center=False` vs. `center=True`. Then take $256$-point vs. $512$-point real FFTs on the same $256$-sample frame. Which output counts change, and what physical information stays unchanged?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-01">
<summary>Hint and Full Solution (Vol. 3 · E02-01)</summary>

- **Starting hint**: Compute frame counts without endpoint padding vs. with half-window ($N_w/2=128$) padding on both ends, then note that intra-frame zero-padding to $512$ interpolates bins without narrowing the window mainlobe.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-01](../solutions_en/exercises/ch02.md#e02-01)
</details>

<a id="e02-02"></a>

#### E02-02: Checking Channel Order Using Complex Covariance

Each of two channels has power $2$, with Mic 1 leading Mic 2 by $30^\circ$. Construct two snapshots $\vec x$ and $-\vec x$ with zero empirical mean. Compute the second-moment matrix, eigenvalues, and off-diagonal phase after swapping channels.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-02">
<summary>Hint and Full Solution (Vol. 3 · E02-02)</summary>

- **Starting hint**: Write the two-channel phasor $\vec x=\sqrt{2}[1,e^{-\mathrm{j}30^\circ}]^\top$ for Mic 1 leading Mic 2 by $30^\circ$, compute the zero-mean two-snapshot outer product and eigenvalues, and check how swapping channels conjugates the off-diagonal phase.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-02](../solutions_en/exercises/ch02.md#e02-02)
</details>

<a id="e02-03"></a>

#### E02-03: With Plenty of Overlap, Why Can the Very First Sample Still Be Unrecoverable?

Draw $1\ \mathrm{s}$ of $8\ \mathrm{kHz}$ zero-mean Gaussian samples (seed `20260922`) using a $256$-point periodic Hann window and $64$-sample hop. Compare `center=True` vs. `center=False` STFT/iSTFT round-trips.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-03">
<summary>Hint and Full Solution (Vol. 3 · E02-03)</summary>

- **Starting hint**: Check whether the periodic Hann window's zero endpoint $g[0]=0$ makes the WOLA denominator $D_g[0]$ vanish under `center=False` (violating NOLA), and see how half-window padding under `center=True` restores boundary coverage.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-03](../solutions_en/exercises/ch02.md#e02-03)
</details>

<a id="e02-04"></a>

#### E02-04: Does a Nonzero Mask Sum Guarantee an Invertible Covariance?

At a fixed bin $k$, given three two-channel snapshots $[1,0]^\top$, $[0,1]^\top$, and $[1,1]^\top$, evaluate $\sum_\ell q_\ell\vec x_\ell\vec x_\ell^H/\sum_\ell q_\ell$ (with $\vec x_\ell=\vec x[k,\ell]$ and $q_\ell=q[k,\ell]$) under masks $[1,0,1]$ vs. $[1,0,0]$. Check whether doubling the first mask to $[2,0,2]$ alters the result.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-04">
<summary>Hint and Full Solution (Vol. 3 · E02-04)</summary>

- **Starting hint**: Compute the weighted outer-product sum for each mask, count linearly independent active snapshots to determine matrix rank, and check whether scaling the mask by $2$ cancels between numerator and denominator.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-04](../solutions_en/exercises/ch02.md#e02-04)
</details>

<a id="e02-05"></a>

#### E02-05: Why Is Recursive Covariance Biased Low at Startup?

At a fixed bin $k$ with constant snapshot $\vec x=[1,2]^\top$ initialized at $\mathbf S_0=\mathbf 0$ under $\mathbf S_\ell=0.5\mathbf S_{\ell-1}+0.5\vec x\vec x^H$ (with STFT frame index $\ell$), compute unnormalized $\mathbf S_\ell$, cumulative weight $b_\ell$, and normalized $\mathbf S_\ell/b_\ell$ across frames $\ell=1,2,3$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-05">
<summary>Hint and Full Solution (Vol. 3 · E02-05)</summary>

- **Starting hint**: Iterate both $\mathbf S_\ell$ and cumulative weight $b_\ell$ from zero for $\ell=1,2,3$, then compare unnormalized $\mathbf S_\ell$ against normalized $\mathbf S_\ell/b_\ell$ relative to $\vec x\vec x^H$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-05](../solutions_en/exercises/ch02.md#e02-05)
</details>

<a id="e02-06"></a>

#### E02-06: Does a Tiny Mask Value Mean No Data Exists?

Extending [E02-04](#e02-04) at fixed bin $k$ on snapshots $[1,0]^\top, [0,1]^\top, [1,1]^\top$ to unnormalized soft masks, test frame weights $[q_1,q_2,q_3]=c\,[1,0,1]$ (writing $q_\ell=q[k,\ell]$) for $c\in\{10^{-4},1,10^4\}$ on normalized $\hat{\mathbf R}$ and distortionless MVDR weights. Explain why direct accumulation risks numerical errors when masks are uniformly tiny or huge, and how to separate uniformly tiny positive weights from all-zero empty frames.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-06">
<summary>Hint and Full Solution (Vol. 3 · E02-06)</summary>

- **Starting hint**: Substitute scale factor $c$ to verify scale invariance of normalized $\hat{\mathbf R}$ and MVDR weights, then consider peak-rescaling to guard against underflow while separating tiny positive masks from all-zero frames.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-06](../solutions_en/exercises/ch02.md#e02-06)
</details>

<a id="e02-07"></a>

#### E02-07: Under the Same Forgetting Factor, Why Does Changing Hop Size Slow Tracking Down?

At a fixed bin $k$, under frame-indexed recursion $\mathbf S_\ell=\alpha\mathbf S_{\ell-1}+(1-\alpha)\mathbf Q_\ell$ (with snapshot outer product $\mathbf Q_\ell=\vec x[k,\ell]\vec x[k,\ell]^H$) at fixed $\alpha=0.98$, compare the $1/e$ time constant $\tau_{\mathrm{ema}}$ across update intervals $\Delta t_{\mathrm{upd}}=8\ \mathrm{ms}$ vs. $16\ \mathrm{ms}$. Then compute the $\alpha$ needed in each case to hold $\tau_{\mathrm{ema}}=0.4\ \mathrm{s}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-07">
<summary>Hint and Full Solution (Vol. 3 · E02-07)</summary>

- **Starting hint**: Link discrete decay $\alpha^{\Delta\ell} = 1/e$ to physical elapsed time $\Delta\ell\,\Delta t_{\mathrm{upd}}$, then solve for $\tau_{\mathrm{ema}}$ and $\alpha$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-07](../solutions_en/exercises/ch02.md#e02-07)
</details>

<a id="e02-08"></a>

#### E02-08: Why Doesn't the Sum of Squared One-Sided Spectral Magnitudes Equal Signal Power?

On four unwindowed real samples $x=[1,0,-1,0]$, NumPy's unnormalized forward `rfft(x)` returns `[0, 2, 0]`. Compute the original four-sample mean square, then zero-pad the FFT to 8 points and check whether the mean square changes.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-08">
<summary>Hint and Full Solution (Vol. 3 · E02-08)</summary>

- **Starting hint**: Apply Parseval's $1/N^2$ scaling for unnormalized DFT and weight interior one-sided bins by $2$ (DC and Nyquist once), then check whether zero-padding to 8 points alters the 4-sample mean square.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-08](../solutions_en/exercises/ch02.md#e02-08)
</details>

<a id="e02-09"></a>

#### E02-09: When Phase Error Is Tiny, Can Amplitude Differences Be Ignored?

Three omnidirectional mics sit at $x=[-0.1,0,0.1]\ \mathrm{m}$ referenced to the center mic ($c=343\ \mathrm{m/s}$, $f=1\ \mathrm{kHz}$). Compare exact spherical steering against equal-amplitude plane-wave steering at ranges $0.2\ \mathrm{m}$ and $2\ \mathrm{m}$ across broadside $0^\circ$ and positive endfire $90^\circ$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-09">
<summary>Hint and Full Solution (Vol. 3 · E02-09)</summary>

- **Starting hint**: Compute exact source-to-mic distances $r_m$, then compare spherical amplitude ratios $r/r_m$ and phase deviations against plane-wave steering—especially at $90^\circ$ endfire where phase error vanishes while amplitude mismatch peaks.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-09](../solutions_en/exercises/ch02.md#e02-09)
</details>

<a id="e02-10"></a>

#### E02-10: Why Do Spherical Averaging and Horizontal Circular Averaging Give Different DI Values?

On a 4-element half-wavelength broadside ULA with $w_m=1/4$ and axial direction cosine $u$, normalized response $B(u)=\tfrac14\sum_{i=0}^{3}e^{\mathrm{j}\pi iu}$ satisfies $B(0)=1$. Compute the average power response and Directivity Index (DI) under a 3D spherical vs. 2D horizontal circular isotropic field, compare both with $\mathrm{WNG}_{\mathrm{dB}}$, and explain why the two DI values differ.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-10">
<summary>Hint and Full Solution (Vol. 3 · E02-10)</summary>

- **Starting hint**: Compare the uniform $\mathrm{d}u$ measure of a 3D sphere against the $\mathrm{d}\theta$ measure of a 2D circle when integrating $|B(u)|^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-10](../solutions_en/exercises/ch02.md#e02-10)
</details>

<a id="e02-11"></a>

#### E02-11: With the Same Reverberation Time, Can DRR Still Differ?

Use a shared synthetic source with explicitly separated RIR components: a direct tap at $12\ \mathrm{ms}$ plus a stochastic reflection tail starting $20\ \mathrm{ms}$ later. Build the tail from one fixed Gaussian sequence multiplied by $\exp[-3\ln(10)t/T_{60}]$ and scaled to target energy. Compare three pairs: $(T_{60},\mathrm{DRR})=(0.2\ \mathrm{s},0\ \mathrm{dB})$, $(0.6\ \mathrm{s},0\ \mathrm{dB})$, and $(0.6\ \mathrm{s},6\ \mathrm{dB})$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-11">
<summary>Hint and Full Solution (Vol. 3 · E02-11)</summary>

- **Starting hint**: Write the direct-to-reverberant energy ratio and Schroeder decay curve separately, then check which parameter shifts each curve.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-11](../solutions_en/exercises/ch02.md#e02-11)
</details>

<a id="e02-12"></a>

#### E02-12: How Does a 4-Point STFT Window, Transform, and Reconstruct?

For frame $x=[1,2,3,4]$, periodic Hann window $g=[0,1/2,1,1/2]$, and unnormalized $N=4$ FFT, compute the windowed frame and one-sided spectrum, then verify hop-$2$ overlap synthesis.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-12">
<summary>Hint and Full Solution (Vol. 3 · E02-12)</summary>

- **Starting hint**: Compute the windowed samples and 4-point DFT by hand, checking DC and Nyquist reality before overlap-add synthesis.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-12](../solutions_en/exercises/ch02.md#e02-12)
</details>

<a id="e02-13"></a>

#### E02-13: How Does a Single Reflection Alter Six Output Samples?

Convolve source $u=[1,2,0,-1]$ with discrete RIR $h=[1,0,0.5]$ (zero outside support), keeping the full 6-sample output without truncating the tail.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-13">
<summary>Hint and Full Solution (Vol. 3 · E02-13)</summary>

- **Starting hint**: Sum the direct sequence with a two-sample delayed, half-amplitude copy across indices $n=0,\dots,5$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-13](../solutions_en/exercises/ch02.md#e02-13)
</details>

<a id="e02-14"></a>

#### E02-14: After Zero-Padding the FFT, Does Per-Frame Multiplication (MTF) Equal Full Linear Convolution?

Take source $u=[1,2,3,4]$ and filter $h=[1,0,1/2]$ (full linear convolution length $6$; zero-extend $u$ to $[1,2,3,4,0,0]$ for aligned comparison).

Use 4-point periodic Hann analysis and synthesis windows $g=[0,1/2,1,1/2]$ at hop $2$ with `center=True` frame starts $-2,0,2,4$. Compare exact linear convolution, 4-point per-frame FFT circular multiplication, and 8-point zero-padded per-frame linear multiplication (keeping the first 4 samples per frame before WOLA Eq. (2-9)).

Companion listening (bundled synthetic PCM; listen in this order):

- [Unfiltered STFT round-trip](../codes/chapters/ch02/stft_audio/stft_roundtrip.wav)
- [Exact time-domain convolution](../codes/chapters/ch02/stft_audio/full_convolution.wav)
- [Per-frame multiplicative approximation](../codes/chapters/ch02/stft_audio/framewise_mtf.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch02/stft_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-14">
<summary>Hint and Full Solution (Vol. 3 · E02-14)</summary>

- **Starting hint**: Recall that bin-wise STFT multiplication corresponds to circular convolution, then compare 4-point wrap-around against 8-point truncated tails.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-14](../solutions_en/exercises/ch02.md#e02-14)
</details>

<a id="e02-15"></a>

#### E02-15: Noise Is Spatially White—Why Is No Signal Eigenvalue Visible?

In two-mic model $\vec x=\vec a s+\vec v$ with $\vec a=[1,1]^\top$, let independent variables $s,\xi_1,\xi_2$ each take $\pm 1$ with probability $1/2$ (zero mean, unit variance). Construct noise as:

$$\begin{aligned}
v_1&=-\frac{s}{2}+\frac{\xi_1}{2}+\frac{\xi_2}{\sqrt{2}},\\
v_2&=-\frac{s}{2}+\frac{\xi_1}{2}-\frac{\xi_2}{\sqrt{2}}.
\end{aligned}$$

Evaluate $\mathbf R_{vv}$, source–noise cross-covariance $\mathbf C_{sv}$, and mixture $\mathbf R_{xx}$, and compare against the result when cross-terms are omitted.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-15">
<summary>Hint and Full Solution (Vol. 3 · E02-15)</summary>

- **Starting hint**: Compute $\mathbb{E}[\vec v\vec v^H]$ and $\mathbb{E}[s\vec v^H]$ directly from independence of $s,\xi_1,\xi_2$, then expand $\mathbb{E}[\vec x\vec x^H]$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-15](../solutions_en/exercises/ch02.md#e02-15)
</details>

<a id="e02-16"></a>

#### E02-16: Why Can't Amplitude Correction and Power Correction Share the Same Factor on a Hann Window?

Using an 8-point periodic Hann window and unnormalized forward DFT, compare a unit-amplitude bin-centered cosine at $k_0=2$ against the equiprobable ensemble of all $256$ binary sequences in $\{-1,+1\}^8$. Compute coherent gain, incoherent power factor, and Equivalent Noise Bandwidth (ENBW), and verify tone amplitude vs. noise power normalizations.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-16">
<summary>Hint and Full Solution (Vol. 3 · E02-16)</summary>

- **Starting hint**: Compare $\sum g[q]$ for coherent sinusoids against $\sum g^2[q]$ for uncorrelated noise power across the 8-point window.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-16](../solutions_en/exercises/ch02.md#e02-16)
</details>

<a id="e02-17"></a>

#### E02-17: Given a Known Excitation Signal, How Do We Invert an Unknown Acoustic Path?

Reversing E02-13 and E02-14—where $h$ was known and $x$ computed—simulate room acoustic identification (contrast Chapter 7 MINT, which inverts an unknown source from known paths):

1. Given two-tap test excitation $u=[1,1/2]$ and true three-tap path $h=[1,0,1/2]$ (output $x=[1,1/2,1/2,1/4]$), compute unregularized 4-point DFT division. Then derive both 4-point circular Tikhonov deconvolution at $\varepsilon=1/4$ and time-domain regularization under a known 3-tap support, explaining why they differ.
2. Replace excitation with Nyquist-null $u=[1,1]$ (output $[1,1,1/2,1/2]$), and contrast bin-wise 4-point division against 3-tap time-domain convolution-matrix inversion.
3. On the companion $16\ \mathrm{kHz}$ Exponential Sine Sweep (ESS) audio, analyze errors from full reverb-tail retention, measurement noise, and 16-bit PCM quantization.

Companion listening (bundled synthetic PCM; listen in this order):

- [Sweep excitation](../codes/chapters/ch02/sweep_audio/sweep_source.wav)
- [Complete response](../codes/chapters/ch02/sweep_audio/sweep_complete.wav)
- [Noisy response](../codes/chapters/ch02/sweep_audio/sweep_noisy.wav)
- [Tail-cut response](../codes/chapters/ch02/sweep_audio/sweep_cut.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch02/sweep_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-17">
<summary>Hint and Full Solution (Vol. 3 · E02-17)</summary>

- **Starting hint**: Compare circular 4-point DFT division against solving the $4\times 3$ Toeplitz convolution matrix in the time domain.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-17](../solutions_en/exercises/ch02.md#e02-17)
</details>

<a id="e02-18"></a>

#### E02-18: Every Frame Inverts Cleanly—Why Is It Still an Inconsistent STFT?

E02-12 checked single-frame real DC and Nyquist constraints. Now keep every frame's endpoints valid and test **whether adjacent overlapping frames demand contradictory time-domain samples**. Use 4-point rectangular window $g=[1,1,1,1]$, hop $H=2$, and `center=True` on a 4-sample signal (frames at $-2,0,2$ give flat $D_g[n]\equiv 2$). Prescribe three one-sided spectra $Y_\ell[k]$ ($k=0,1,2$):

| Frame Start | Prescribed $[Y_\ell[0],Y_\ell[1],Y_\ell[2]]$ | Single-Frame `irfft` Sequence |
|---:|---|---|
| $-2$ | $[0,0,0]$ | $[0,0,0,0]$ |
| $0$ | $[0,2,0]$ | $[1,0,-1,0]$ |
| $2$ | $[0,0,0]$ | $[0,0,0,0]$ |

Identify which samples conflict across frames. Compute the WOLA-synthesized waveform $\widehat x$ via Eq. (2-9) and re-analyzed consistent spectrum $P(Y)$, then verify Pythagoras's theorem across original energy, consistent projection, and conflict residual.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-18">
<summary>Hint and Full Solution (Vol. 3 · E02-18)</summary>

- **Starting hint**: Align the three local frames onto global indices $0..3$, average via WOLA Eq. (2-9), and re-analyze to inspect the orthogonal projection residual.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-18](../solutions_en/exercises/ch02.md#e02-18)
</details>

<a id="e02-19"></a>

#### E02-19: By How Much Do Coherence Zeros Differ Between Spherical and Cylindrical Diffuse Fields?

> **Cross-Chapter Note**: Parts 1–2 connect directly to §2.6.7, [Chapter 0 §0.5.4](00_math-foundations.md#sec-0-5-4), and [Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1). Complete parts 1–2 first, and revisit part 3 (superdirective weights) after reading [Chapter 5 §5.4](05_beamforming.md#sec-5-4).

For two omnidirectional mics spaced at $d=4\ \mathrm{cm}=0.04\ \mathrm{m}$ ($c=343\ \mathrm{m/s}$, $\kappa=2\pi f/c$), derive 3D spherical vs. 2D horizontal cylindrical diffuse coherence functions and their first zero-crossing frequencies.

Next, place a 3D-designed endfire ($\theta_0=+90^\circ$, $\vec a(f)=[1,e^{\mathrm{j}\kappa d}]^\top$) superdirective pair inside a 2D cylindrical field. Evaluate predicted vs. actual noise power and DI in the low-frequency limit and at $500\ \mathrm{Hz}$, $3282.0\ \mathrm{Hz}$, and $4287.5\ \mathrm{Hz}$ (code in the [diffuse-field and fractional-delay core module](../codes/chapters/ch02/core/diffuse_and_fractional.py)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-19">
<summary>Hint and Full Solution (Vol. 3 · E02-19)</summary>

- **Starting hint**: Compare $\operatorname{sinc}(2d/\lambda)$ zeros against $J_0(\kappa d)$ zeros, then substitute both coherence matrices into $\vec w^H\mathbf\Gamma\vec w$.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-19](../solutions_en/exercises/ch02.md#e02-19)
</details>

<a id="e02-20"></a>

#### E02-20: Why Does Half-Sample Linear Interpolation Ruin High-Frequency Beams and Nulls?

At $f_s=16\ \mathrm{kHz}$, suppose alignment needs integer delay $M_0$ on channel 1 and $M_0+0.5$ samples on channel 2. Applying two-point linear interpolation $y[n]=\frac12 x[n]+\frac12 x[n-1]$ to channel 2:

1. Hand-calculate magnitude response at DC, $4\ \mathrm{kHz}$ ($f_s/4$), and $8\ \mathrm{kHz}$ (Nyquist) on 4-point sequences.
2. Evaluate equal-weight DSB target loss and two-mic blocking-subtraction null residual.
3. Switch to a causal DC-normalized 8-tap Hamming-windowed sinc FIR ($D=3.5$ samples; delay channel 1 by $3$ samples to align group delay). Compare $1,4,6,8\ \mathrm{kHz}$ performance and note the Type-II Nyquist boundary.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch02.md#e02-20">
<summary>Hint and Full Solution (Vol. 3 · E02-20)</summary>

- **Starting hint**: Write discrete frequency response $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$ for two-tap linear interpolation first, then evaluate gain roll-off and phase error.
- **Full derivation and check**: See [solutions_en/exercises/ch02.md#e02-20](../solutions_en/exercises/ch02.md#e02-20)
</details>

---

> 📄 Page Info: 12 numbered figures + 4 G03 real-audio plots | [Back to Overview](00_overview.md)
