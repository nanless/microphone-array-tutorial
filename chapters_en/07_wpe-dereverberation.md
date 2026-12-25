🌐 [简体中文](../chapters/07_wpe-dereverberation.md) ｜ **English**

> Chapter 7 · [Overview](00_overview.md) | Previous: [Chapter 6](06_aec.md) | Next: [Chapter 8](08_speech-separation.md)

---

## 7. Dereverberation (WPE)

Chapter 6 examined acoustic echo caused by loudspeaker playback coupling back into the microphones. This chapter addresses a second distortion driven by room acoustics: the late reverberation tail formed as sound waves reflect repeatedly off walls, ceilings, and furniture. We derive the Weighted Prediction Error (WPE) algorithm widely deployed in far-field speech front-ends, and establish in [§7.6](#sec-7-6) why the canonical cascade runs Linear AEC $\to$ WPE $\to$ Beamforming $\to$ Residual Nonlinear Suppression. Multi-speaker speech separation, time–frequency mask estimation, and multi-stream integration follow in [Chapter 8](08_speech-separation.md).

To keep your first read focused before entering advanced matrix derivations, this chapter uses a **single-file dual-track roadmap**:

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (Read Straight Through)** | `§7.1` → `§7.2` → `§7.3` → `§7.4` (block-online, a priori output & 3-frame hand check) → `§7.5` → `§7.6` (cascade order, mismatch bounds & late variance units) → `§7.7` → `§7.8` → `§7.9` | Hear real reverberation vs. WPE outputs, master delayed linear prediction, mono/MIMO offline WPE, causal a priori timing, `nara_wpe` pitfalls, front-end cascade order, and millisecond parameter conversion |
| **Track 2 · `[★★ Advanced]` & `[★★★ Specialized]` (Skip on First Pass)** | `§7.4` (complex RLS-WPE Woodbury recursion & silence gating `[★★]`), `§7.6` (MINT/CR/cepstrum `[★★★]`, distributed source-time alignment `[★★]`, joint convolutional beamformer WPD `[★★]`) | Dive into $O(D^2)$ recursions and anti-windup protection, exact-inverse noise blowup, wide-aperture delay alignment, and WPD Schur-complement equivalence |

> **Reading and Reproducibility Guide**: This chapter opens with five real conference-room clinic clips (Group G06) and a zero-install interactive browser lab ([Open WPE Lab](../assets/readme/lab/wpe-lab.html); English website links append `?lang=en` automatically, or switch language at top-right when opening locally) so you can hear reverberation tails and tune $\Delta$ and $K$ before reading the derivations. Deterministic synthetic examples isolate single physical mechanisms, with pure-NumPy instructional code under the [Chapter 7 code directory](../codes/chapters/ch07/); open-source walkthroughs, full manifests, and reproduction scripts live in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe) and the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#101-offline-wpe-on-sparse-echoes-and-predictable-target-counterexample-main-manifest-7-wavs-e07-01e07-03-e07-13).

<a name="sec-7-1"></a>

### 7.1 Problem Formulation, Model, and Intuition Examples

Take a call in a tiled bathroom or bare conference room and voices sound muffled under a wet blanket, with every word trailing a hollow tail—**reverberant smearing**. Step into a foam-lined anechoic chamber and speech turns crisp yet unnaturally flat—**anechoic dryness**. The perceptual boundary sits roughly $30$–$50\ \mathrm{ms}$ after the direct sound arrives: sparse early reflections within that window fuse with the direct arrival to lift loudness and clarity, whereas dense late reflections past $50\ \mathrm{ms}$ spill into the next syllable and blur consonant onsets.

Acoustic Echo Cancellation (AEC) exploits a known loudspeaker playback reference for adaptive subtraction. Far-field dereverberation has no access to clean dry speech at the talker's lips, so it must mine cross-frame statistical structure directly from the microphone observations. Compared with single-frame beamforming in [Chapter 5](05_beamforming.md), typical room reverberation times $T_{60}$ span hundreds of milliseconds—far longer than a $32\ \mathrm{ms}$ STFT window. Single-frame spatial filtering suppresses diffuse off-axis reflections, yet cannot strip delayed reflections arriving along the look direction across past frames, so front-ends pair temporal tail removal ahead of spatial steering.

Weighted Prediction Error (WPE) acts directly on that observation: in the Short-Time Fourier Transform (STFT) domain, linearly predict the current frame's late reverberation tail from past frames and subtract it, leaving a **guard delay $\Delta$** between the current frame and the predictor history so the talker's own direct vowels are not canceled along with the tail.

Before touching equations, spend one minute with the **Real Conference-Room Reverberation Clinic (Group G06)**—real LibriSpeech female speech convolved with the real REVERB 2014 / OpenSLR SLR28 large-room 8-mic RIR ($T_{60}=0.746\ \mathrm{s}$, 16 kHz, 3.6 s, shared export gain)—to hear the single-mic ceiling, the 4-mic MIMO jump, and the damage of an overly small $\Delta$. Here, Scale-Invariant Signal-to-Distortion Ratio (SI-SDR) scales the output by a single scalar to align with the dry reference and reports the decibel ratio of aligned target energy to residual distortion energy, so higher values indicate less reverberant tail and distortion (formally defined in [Chapter 8 §8.5](08_speech-separation.md#sec-8-5)):

- [Dry Speech Reference: Anechoic Original (Crisp Articulation)](../assets/real_audio_clinic/audio/g06_dry_ref.wav)
- [Real Large-Room 1-Mic Reverb ($T_{60}=0.746\ \mathrm{s}$, measured SI-SDR `−17.14 dB`)](../assets/real_audio_clinic/audio/g06_reverb_1mic.wav)
- [Single-Mic Offline WPE ($\Delta=3$ frames / $24\ \mathrm{ms}$, measured SI-SDR `−16.00 dB`, `+1.14 dB` gain)](../assets/real_audio_clinic/audio/g06_wpe_1mic.wav)
- [4-Mic MIMO-WPE ($\Delta=3$ frames / $24\ \mathrm{ms}$, measured SI-SDR `−12.67 dB`, `+4.47 dB` gain over reverb)](../assets/real_audio_clinic/audio/g06_wpe_4mic_mimo.wav)
- [Too-Small Delay Counterexample ($\Delta=1$ frame / $8\ \mathrm{ms}$, measured SI-SDR `−18.62 dB`, hollowed vowels)](../assets/real_audio_clinic/audio/g06_wpe_delta1_damage.wav)

> **Why are both reverberant and dereverberated SI-SDR values negative here?** A real large-room RIR adds dense early reflections and phase coloration. Under single-scalar alignment against an anechoic reference, early reflections not strictly in phase with the direct arrival count as error, pulling absolute scores below zero. Read matched relative gains (`+1.14 dB` mono, `+4.47 dB` 4-mic) alongside listening clarity rather than treating negative values as failure.

Listening to these five matched clips clarifies the spectrogram trade-off you will inspect in [§7.2 Figure 20](#fig-20): a single microphone has limited degrees of freedom and trims pause tails modestly, whereas 4-mic MIMO-WPE pools cross-channel history to raise real-room SI-SDR from `-17.14 dB` to `-12.67 dB` while preserving voice fullness.

To test those limits interactively, open the zero-install [Blind Dereverberation (WPE) Lab](../assets/readme/lab/wpe-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally) and switch presets—*Recommended*, *Δ=0 Eats Direct Vowels*, and *Oversized Δ Misses Early Tail*—or drag $T_{60}$, $K$, and $\Delta$ manually.

<a id="fig-149"></a>![Figure 149: Room impulse response three-zone cut and WPE guard delay / prediction taps mapping](../figures_en/fig149_rir_wpe_delay_taps.png)

Figure 149 maps that listening intuition directly onto physical time and discrete STFT frames (using the $(k,\ell)$ bin–frame indices common in several papers, corresponding to $(f,n)$ in this chapter's unified notation):

- **Figure 149(a) (Three-zone RIR cut)**: Relative delay (ms) runs along the horizontal axis against normalized amplitude $h(t)$. The dark-green spike is direct sound, the amber window marks beneficial early reflections protected by guard delay $\Delta$, and the blue exponential tail (illustrated at $T_{60}=0.65\ \mathrm{s}$) is the late reverberation targeted by WPE linear prediction;
- **Figure 149(b) (Frame guard window and tap layout)**: At hop $H=8\ \mathrm{ms}$, the predictor skips $\Delta=4$ amber guard frames ($32\ \mathrm{ms}$) immediately left of the current frame and reads $K=20$ blue historical frames. The red warning callout highlights the key failure boundary: shrinking $\Delta$ to $1$ frame ($8\ \mathrm{ms}$) drops the leading tap inside the short-time vowel autocorrelation span, causing whitening and hollowing—exactly why clip 5 in Group G06 fell to `-18.62 dB`.

#### Minimal Terminology and Notation

Throughout this chapter, STFT spectra and time-varying early-speech variances use the unified frame–bin notation **$(n,f)$** and **$\lambda_{nf}$** (shortened to $n$ and $\lambda_n$ at a fixed bin). Where an embedded figure or external paper labels frames by $t$ or $\ell$ and bins by $k$, the surrounding text notes the exact correspondence.

| Symbol or Term | Meaning in This Chapter |
|---|---|
| $X(n,f),E(n,f)$ | Observed reverberant spectrum and post-subtraction residual spectrum at frame $n$, bin $f$; the model seeks $E$ close to early speech without guaranteeing exact equality |
| $n,f$ | Unified zero-based discrete STFT frame index and one-sided frequency-bin index; distinct from time-domain sample index $n$ in Chapter 6 |
| $\Delta,K$ | Guard delay (frame offset from current frame to the newest predictor frame) and prediction filter order (number of historical frames used), both measured in frames |
| $\lambda_{nf}$ | Time-varying spectral power variance of early speech at frame $n$, bin $f$ (shortened to $\lambda_n$ at a fixed bin), sharing units with $\lvert E\rvert^2$ |
| $G,g$ | Linear prediction filter coefficients; dimensionless under uniform STFT scaling |
| $\mathbf R,\vec r,\mathbf P$ | Inverse-power-weighted historical autocorrelation matrix, single-channel cross-correlation vector, and multichannel cross-correlation matrix ($K\times K$, $K\times 1$ for mono; $MK\times MK$, $MK\times M$ for MIMO) |
| $\vec q_n$ | Lag-major stacked $D=MK$-dimensional multichannel historical observation vector (also written $\vec x(n)$ when $M=1$) |
| $\alpha$ | Exponential forgetting factor in online recursive WPE ($0<\alpha<1$), setting effective memory window $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ frames |
| $\mathbf\Psi_n$ | Inverse correlation matrix $\mathbf R_n^{-1}$ maintained recursively in online RLS-WPE, distinct from prediction order $K$ and cross-correlation matrix $\mathbf P$ |
| Diagonal loading, power floor | Absolute loading $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/D$ stabilizes normal-matrix inversion, whereas power floor $\lambda_{\min}$ guards $1/\lambda_{nf}$ against division by zero; neither substitutes for the other |

Coming straight from Chapter 6 (AEC), several recurring letters change meaning. Scan this **Chapter 6 AEC vs. Chapter 7 WPE Symbol Collision Guard** before reading the equations:

| Symbol | Chapter 6 (AEC) Meaning | Chapter 7 (WPE) Meaning | Disambiguation Rule |
|---|---|---|---|
| $n$ | Discrete time-domain sample index | Discrete STFT frame index (unified $(n,f)$) | Time-domain sample examples declare local conventions explicitly |
| $k$ | Discrete frequency-bin index (Chapters 2 & 6) | Prediction **frame lag** | Frequency bins are denoted $f$ throughout Chapter 7 |
| $x / X$ | Known far-end loudspeaker reference | Reverberant microphone spectrum $X(n,f)$ | WPE is blind—no dry speech reference exists |
| $e / E$ | Near-end residual after echo subtraction | Early-speech estimate $E(n,f)$ after tail subtraction | Same residual form, different target interference |
| $\lambda$ | §6.6.4 RLS exponential forgetting factor | Time-varying early-speech variance $\lambda_{nf}$ | Online forgetting factor is denoted $\alpha$ in Chapter 7 |
| $\mathbf P$ | §6.6.4 RLS inverse correlation matrix | Multichannel cross-correlation matrix ($MK\times M$) | RLS inverse correlation matrix is denoted $\mathbf\Psi_n$ here |
| $D$ | No reserved global role | Stacked historical dimension $D=MK$ | In `nara_wpe` docs, `D` denotes mic count $M$ instead |
| TF indices | $(k,m)$ (bin first, block second) | Unified $(n,f)$ in prose (frame first, bin second) | Figures 23/70/99/100 use $(t,f)$, while Figures 149/150 follow $(k,\ell)$ (bin $k$, frame $\ell$), matching $(n,f)$ one-to-one |

Complex spectral magnitudes in this chapter follow the numerical scale of the analysis STFT rather than physical pressure in pascals (Pa). Variable dimensions are stated upon entering each subsection; superscript $H$ denotes conjugate transpose, while uppercase $H$ for frame hop always carries explicit units of seconds (s) or samples.

#### Four Dereverberation Routes and Selection Map

Practical and theoretical dereverberation methods follow four main routes. Use the table below to compare their input prerequisites and boundaries before stepping into WPE's equations:

| Route | Representative Methods & Mechanism | Prerequisites & Causality | Engineering Role & Main Failure Boundaries |
|---|---|---|---|
| Spatial beamforming | MVDR, GEV ([Chapter 5](05_beamforming.md)); spatial selectivity suppresses diffuse reverb & directional interferers | Synchronized multi-mic signals plus steering vector or mask; causal frame-by-frame | Limited when heavy reverb blurs look-direction cues or $M$ is small; typically placed after WPE |
| Delayed linear prediction | Batch / online WPE; coherent complex STFT subtraction of late tails using past frames | Single/multi-channel complex STFT, guard delay $\Delta$, sufficient frames; online is causal | Ill-conditioned on tiny wake words, heavy additive noise, or oversized $K$; top front-end choice for far-field ASR |
| Spectral variance & neural | Late-variance suppression, DNN dereverb; real spectral gain or learned mapping | Reliable $T_{60}$/late-power estimate or matched training data; latency depends on lookahead | Real masking risks musical noise; per-channel nonlinear mapping breaks spatial phase; best on mono post-beamformer streams |
| Exact inversion & cepstrum | MINT inversion, CR blind ID, cepstral liftering; direct RIR inversion or log separation | Exact or noiselessly identified coprime RIRs, or phase unwrapping; mostly offline theory | Fragile to RIR drift, near-common-zero noise blowup, and order mismatch (see [§7.6 Advanced Deep Dive](#sec-7-6)) |

When far-field ASR suffers from long reverberation tails, multichannel WPE is typically evaluated first. When directional interferers such as HVAC or competing TVs coexist, place multichannel WPE ahead of MVDR/GEV beamforming; if compute permits and listening cleanliness is prioritized, add a **single-channel** neural post-filter downstream of the beamformer (§7.6 and [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1)).

The 2014 REVERB Challenge offered one-, two- and eight-microphone tasks on simulated reverberation ($T_{60}$ about $0.25$–$0.7\ \mathrm{s}$) and real meeting-room recordings. The organizers observed a broad trend toward multichannel processing and dereverberation among the systems with lower word error rates (WER). Training sets and recognition back ends also differed across systems. [Kinoshita et al. (2016), §2 and Appendix A, Fig. 9](https://doi.org/10.1186/s13634-016-0306-6)

Because array geometry, ASR back-ends, and lookahead vary across studies, always cite channel count and evaluation subset together rather than stitching WER drops across corpora into one leaderboard ([REVERB Challenge spec](https://reverb2014.audiolabs-erlangen.de/index.html); [Kinoshita et al., 2016, §2, §4.1.1 & Fig. 5](https://doi.org/10.1186/s13634-016-0306-6)).

#### Delayed Linear Prediction Model and Frame Indexing

When room acoustics remain approximately time-invariant over the estimation window, a long impulse response appears in the STFT domain as a cross-frame convolutive tail. WPE splits observed complex spectrum $X(n,f)$ at frame $n$ into desired direct-plus-early speech $E(n,f)$ and late reverberation $\hat r(n,f)$ predicted linearly from past frames.

Unlike stationary autoregressive processes, human speech energy fluctuates sharply across vowels, consonants, and pauses. WPE models this nonstationarity with a frame-varying early-speech variance $\lambda_{nf}$ and skips the $\Delta-1$ frames right before frame $n$ so short-time speech correlation is not mistaken for reverberation.

Keep one causality point clear up front: even though the prediction sum reads only past frames $X(n-k)$ ($k\ge\Delta$), **classical batch WPE is not a causal streaming algorithm**. Estimating filter taps $G$ and variances $\lambda_{nf}$ pools statistics across the whole utterance (including future frames); true causal online WPE requires frame-by-frame recursive updates plus STFT frame-gathering latency.

Confirm **local frequency and lag notation** for this chapter: to align with WPE literature and open-source code, $n$ indexes frames and $f\in\{0,1,\dots,\lfloor N/2\rfloor\}$ indexes one-sided STFT bins of a real signal, mapping to physical frequency $f_{\mathrm{Hz}}=f f_s/N$ (for FFT length $N$ and sample rate $f_s$, hitting $f_s/2$ at $f=N/2$ for even $N$). Index $k$ denotes **frame lag** exclusively, distinct from bin index $k$ in Chapter 2.

Because reverberation decay varies across frequency, single-channel WPE models and solves each bin $f$ independently. Suppressing $f$ at a fixed bin where $X(n)$, $E(n)$, and $G(k)$ are complex scalars, the single-channel delayed linear prediction model reads:

$$\begin{aligned}
X(n)&=E(n)+\hat r(n),\\
\hat r(n)&=\sum_{k=\Delta}^{\Delta+K-1}
G^*(k)X(n-k).
\end{aligned}\tag{7-1}$$

Verify each symbol and convention in Eq. (7-1):

- $X(n)$ is the reverberant complex spectrum at frame $n$, and $E(n)=X(n)-\hat r(n)$ is the residual estimate of direct sound plus early reflections;
- $G(k)$ is the complex tap at lag $k$, multiplying $X(n-k)$ via its **complex conjugate $G^*(k)$** so that vector inner product $\vec g^H\vec x(n)$ matches $\vec w^H\vec x$ in Chapter 5 beamforming;
- Summing $K$ terms from $k=\Delta$ to $\Delta+K-1$ skips the $\Delta-1$ guard frames $n-1,\dots,n-\Delta+1$ and regresses on the $K$ earlier frames; $\Delta$ and $K$ must be chosen jointly with hop size, utterance duration, and distortion tolerance.

Two intuitive questions often arise at Eq. (7-1). First, **past frames $X(n-k)$ already contain reverberation, so does subtracting them double-count echoes?** An ideal exponential decay resolves this: if the per-frame complex amplitude decays by $a$ ($|a|<1$, so energy decays by $|a|^2$) and $X(n)=s(n)+aX(n-1)$, unrolling $\Delta$ steps yields $X(n)=s(n)+a s(n-1)+\dots+a^{\Delta-1}s(n-\Delta+1)+a^\Delta X(n-\Delta)$. The entire infinite tail past lag $\Delta$ sits neatly packaged inside $X(n-\Delta)$, so subtracting $a^\Delta X(n-\Delta)$ trims the whole late tail in one shot while leaving direct sound and early reflections intact.

Second, the **conjugate star $G^*(k)$** is purely a complex inner-product convention rather than extra physics. Writing $\vec g^H\vec x(n)$ matches Chapter 5 beamforming notation so complex calculus rules carry over seamlessly, as long as estimation and filtering share the same conjugation convention.

Why preserve the first $\approx 30$–$50\ \mathrm{ms}$ of early reflections while targeting late tails past $50\ \mathrm{ms}$? Three coupled mechanisms explain this boundary:

- **Haas / precedence effect**: As illustrated in the three-stage RIR anatomy of [Chapter 2 §2.4 Fig. 92](02_basics-signal-model.md#sec-2-4), sparse early reflections arriving within $\approx 30$–$50\ \mathrm{ms}$ after direct sound fuse perceptually with the direct arrival, boosting loudness and syllabic SNR; dense late reflections past $\approx 50\ \mathrm{ms}$ smear across subsequent syllable onsets and consonant boundaries.
- **Clarity index $C_{50}$ and Modulation Transfer Function (MTF / STI)**: Room acoustics and REVERB benchmarks score early-to-late energy via **clarity index $C_{50}$** (direct arrival at $t=0$), while Schroeder's diffuse-field **Modulation Transfer Function (MTF)** describes how reverberation flattens speech envelope modulations. Here $f_{\mathrm{mod}}$ is the syllabic envelope rate—conversational speech runs around $3$–$5$ syllables per second ($f_{\mathrm{mod}}\approx 4\ \mathrm{Hz}$). Setting energy decay rate $\gamma=6\ln 10/T_{60}\approx 13.82/T_{60}$ (so energy drops to $10^{-6}=e^{-6\ln 10}$ over $T_{60}$), taking the Fourier integral of normalized energy impulse response $\gamma e^{-\gamma t}$ gives $\int_0^\infty \gamma e^{-\gamma t}e^{-\mathrm{j}2\pi f_{\mathrm{mod}}t}\,\mathrm{d}t=\gamma/(\gamma+\mathrm{j}2\pi f_{\mathrm{mod}})$, whose magnitude yields the noiseless MTF:

$$\begin{aligned}
C_{50}&=10\log_{10}\frac{\int_0^{0.05}h^2(t)\,\mathrm{d}t}
  {\int_{0.05}^{\infty}h^2(t)\,\mathrm{d}t}\quad(\mathrm{dB}),\\
m(f_{\mathrm{mod}})
&=\left[1+\left(\frac{2\pi f_{\mathrm{mod}}T_{60}}
  {6\ln 10}\right)^2\right]^{-1/2}.
\end{aligned}\tag{7-2}$$

For discrete RIRs, the integrals in $C_{50}$ become squared sample sums split at $50\ \mathrm{ms}$. Plugging a typical speech syllable rate $f_{\mathrm{mod}}=4\ \mathrm{Hz}$ into Eq. (7-2) makes the attenuation concrete: a $T_{60}=0.6\ \mathrm{s}$ conference room retains $m(4\ \mathrm{Hz})\approx 0.68$ (exact $0.676$), whereas a $T_{60}=1.5\ \mathrm{s}$ hall drops to $\approx 0.34$, flattening over half the syllabic modulation depth.

This low-pass effect weakens the envelope modulation that contributes to the Speech Transmission Index (STI) and can blur features used for automatic speech recognition (ASR). The $C_{50}$ metric places the early/late boundary at $50\ \mathrm{ms}$ in the room impulse response. In WPE, $\Delta$ describes the offset between analysis frames. Its choice also depends on the window length and the target's own correlation. [Authors' delayed-prediction exposition, §3](https://ntt-review.jp/archive/ntttechnical.php?contents=ntr201107ra3.html)

- **Reducing target-speech cancellation.** With $\Delta=0$, placing the current frame $X(n)$ in its own predictor allows $G(0)=1$ and makes the output $E(n)\equiv 0$. Even with $\Delta=1$, pitch, slowly changing formants and window overlap can make adjacent frames similar, so the prediction may remove part of the target. Skipping $\Delta-1$ frames reduces this risk. A sustained tone can remain predictable across the gap (see [E07-13](#e07-13)).

Next, walk through two compact numerical examples to verify lag indexing and conjugation before mapping $\Delta=3$ onto discrete frames and window overlap in Figure 23.

#### Worked Example 7-1: One-Step Intuition Example of WPE (Single Channel, Single Bin)

Full WPE alternates between estimating taps $G$ and time-varying variances $\lambda$ over multiple frames. To verify lag indexing and complex-conjugate multiplication first, treat $G$ as known constants and compute one prediction step by hand.

**Inputs and conventions**: Single channel, single bin, $K=2$, $\Delta=2$. Summation traverses $k=2,3$, predicting frame $n$ from $n-2$ and $n-3$ while skipping $n-1$:

- Historical observed spectra: $X(n-2)=0.8+0.1\mathrm{j}$, $X(n-3)=0.5-0.2\mathrm{j}$;
- Prediction filter taps: $G(2)=0.5+0.1\mathrm{j}$, $G(3)=0.3-0.05\mathrm{j}$;
- Current observed spectrum: $X(n)=0.9+0.4\mathrm{j}$.

**Step-by-step substitution**: Using $(a+b\mathrm{j})(c+d\mathrm{j})=(ac-bd)+(ad+bc)\mathrm{j}$, conjugate the taps before substituting into Eq. (7-1): $G^*(2)=0.5-0.1\mathrm{j}$ and $G^*(3)=0.3+0.05\mathrm{j}$.

1. **Step 1 (Tail contribution at lag $k=2$)**:

    $$\begin{aligned}
    G^*(2)X(n-2)
    &=(0.5-0.1\mathrm{j})(0.8+0.1\mathrm{j}).
    \end{aligned}$$

    Real part: $0.5\times0.8-(-0.1)\times0.1=0.41$; imaginary part: $0.5\times0.1+(-0.1)\times0.8=-0.03$, giving $0.41-0.03\mathrm{j}$.

2. **Step 2 (Tail contribution at lag $k=3$)**:

    $$\begin{aligned}
    G^*(3)X(n-3)
    &=(0.3+0.05\mathrm{j})(0.5-0.2\mathrm{j}).
    \end{aligned}$$

    Real part: $0.3\times0.5-0.05\times(-0.2)=0.16$; imaginary part: $0.3\times(-0.2)+0.05\times0.5=-0.035$, giving $0.16-0.035\mathrm{j}$.

3. **Step 3 (Sum to form late-reverberation estimate $\hat r(n)$)**:

    $$\begin{aligned}
    \hat r(n)&=(0.41-0.03\mathrm{j})+(0.16-0.035\mathrm{j})\\
    &=0.57-0.065\mathrm{j}.
    \end{aligned}$$

4. **Step 4 (Subtract predicted tail from current observation)**:

    $$\begin{aligned}
    E(n)&=X(n)-\hat r(n)\\
    &=(0.9-0.57)+(0.4+0.065)\mathrm{j}\\
    &=0.33+0.465\mathrm{j}.
    \end{aligned}$$

**Result**: Input magnitude $|X(n)|=\sqrt{0.97}\approx0.985$ drops to residual magnitude $|E(n)|=\sqrt{0.325125}\approx0.570$. Single-bin power decreases from $0.97$ to $\approx 0.325$, an energy drop of $10\log_{10}(0.97/0.325125)\approx 4.75\ \mathrm{dB}$.

**Boundary notes**: First, conjugation $G^*(k)$ flips cross-term signs directly; omitting it corrupts the residual (Exercise [E07-02](#e07-02)). Second, single-frame energy reduction alone never proves clean dereverberation: an overfitted predictor canceling a vowel also drops energy while distorting speech, so multi-frame estimation and clean-reference checks remain essential.

#### Worked Example 7-2: Widening the Guard Interval by One Frame ($\Delta=3$, $K=2$)

Keep prediction order $K=2$ fixed while raising guard delay from $\Delta=2$ to $\Delta=3$ to watch how the historical regression window shifts.

**Inputs and conventions**: Single channel, single bin, $\Delta=3$, $K=2$. Lags shift to $k=3,4$, skipping $n-1$ and $n-2$ (at $n=10$, skipping frames $9,8$ and reading frames $7,6$):

- Historical observations: $X(n-3)=0.6+0.2\mathrm{j}$, $X(n-4)=0.4+0.3\mathrm{j}$;
- Prediction taps: $G(3)=0.4-0.2\mathrm{j}$, $G(4)=0.2+0.1\mathrm{j}$;
- Current observation: $X(n)=1.0+0.5\mathrm{j}$.

**Step-by-step substitution**: Conjugating $G^*(3)=0.4+0.2\mathrm{j}$ and $G^*(4)=0.2-0.1\mathrm{j}$ gives:

$$
\begin{aligned}
G^*(3)X(n-3)
&=(0.4+0.2\mathrm{j})(0.6+0.2\mathrm{j})\\
&=(0.4\times0.6-0.2\times0.2)\\
&\quad+(0.4\times0.2+0.2\times0.6)\mathrm{j}\\
&=0.20+0.20\mathrm{j},
\end{aligned}
$$

$$
\begin{aligned}
G^*(4)X(n-4)
&=(0.2-0.1\mathrm{j})(0.4+0.3\mathrm{j})\\
&=(0.2\times0.4+0.1\times0.3)\\
&\quad+(0.2\times0.3-0.1\times0.4)\mathrm{j}\\
&=0.11+0.02\mathrm{j}.
\end{aligned}
$$

Summing into $\hat r(n)$ and subtracting from $X(n)$ yields $E(n)$:

$$\begin{aligned}
\hat r(n)&=(0.20+0.20\mathrm{j})+(0.11+0.02\mathrm{j})\\
&=0.31+0.22\mathrm{j},\\
E(n)&=X(n)-\hat r(n)\\
&=(1.0-0.31)+(0.5-0.22)\mathrm{j}=0.69+0.28\mathrm{j}.
\end{aligned}$$

**Result and takeaway**: Input magnitude $|X(n)|=\sqrt{1.25}\approx1.118$ drops to $|E(n)|=\sqrt{0.5545}\approx0.745$, lowering power by $\approx 3.53\ \mathrm{dB}$ (Examples 7-1 and 7-2 use different synthetic values and are not directly comparable in dB).

The main lesson is parameter separation: at fixed $K=2$, raising $\Delta$ from $2$ to $3$ **does not change the number of unknown taps**—the normal system stays $2\times 2$—but shifts the length-$K$ history window one frame farther back to widen the buffer around early speech (§7.8).

![Figure 23: Frame indexing and analysis-window support in WPE](../figures_en/fig23_wpe_frames.png)

Figure 23 maps $\Delta=3$ onto discrete frame indices and physical time across two panels (the figure axes label the current frame $t$, matching frame index $n$ in the text):

- **Figure 23(a) (Frame index layout)**: Frame indices advance left to right, matching `build_y_tilde()` in `nara_wpe 0.0.11`. With $\Delta=3$ and $K=5$, predicting current frame $n$ skips guard frames $n-1,n-2$ and reads historical taps $n-3$ through $n-7$. Setting $q=0,\dots,K-1$ and $G_q=G(\Delta+q)$ writes prediction compactly as

$$\hat r(n)=\sum_{q=0}^{K-1}G_q^*X(n-\Delta-q),$$

whose leading tap $q=0$ corresponds to newest predictor frame $n-\Delta$.

- **Figure 23(b) (Time-domain analysis-window support)**: At $16\ \mathrm{kHz}$ with a $512$-sample ($32\ \mathrm{ms}$) uncentered window and $128$-sample ($8\ \mathrm{ms}$) hop, current frame $n$ covers $[0,32)\ \mathrm{ms}$, while newest predictor frame $n-3$ (onset $24\ \mathrm{ms}$ earlier) spans $[-24,8)\ \mathrm{ms}$. Both windows still share **$8\ \mathrm{ms}$ of waveform overlap over $[0,8)\ \mathrm{ms}$**, showing that an onset offset of $\Delta$ frames neither creates an overlap-free waveform gap nor draws a hard geometric boundary between early and late reflections.

<a name="sec-7-2"></a>

### 7.2 Offline WPE: Alternating Estimation of the Predictor and Speech Power

#### Defining the History Vector and Probabilistic Model

Suppressing bin index $f$, rewrite Eq. (7-1) as a compact vector inner product. Stack the $K$ historical frames preceding frame $n$ into $\vec x(n)\in\mathbb{C}^{K\times 1}$, and stack the filter taps in matching lag order into $\vec g\in\mathbb{C}^{K\times 1}$:

$$\begin{aligned}
\vec x(n)&=\begin{bmatrix}
  X(n-\Delta)\\
  \vdots\\
  X(n-\Delta-K+1)
  \end{bmatrix},\\
\vec g&=\begin{bmatrix}
  G(\Delta)\\
  \vdots\\
  G(\Delta+K-1)
  \end{bmatrix},\\
\hat r(n)&=\vec g^H\vec x(n),\\
E(n)&=X(n)-\hat r(n).
\end{aligned}\tag{7-3}$$

Because $H$ denotes conjugate transpose, $\vec g^H\vec x(n)$ expands to $\sum_{k=\Delta}^{\Delta+K-1}G^*(k)X(n-k)$, matching Eq. (7-1). In batch WPE, filter vector $\vec g$ stays time-invariant over the utterance (static room acoustics), whereas residual variance $\lambda(n)$ varies freely across frames $n$ (dynamic speech envelope).

This separation—"time-invariant room filter plus time-varying speech variance"—is the physical root of WPE's inverse-power weighting (original derivation in [Nakatani et al., 2010](https://doi.org/10.1109/TASL.2010.2052251); concise summary in [Kinoshita et al., 2017, §3.1 Eqs. (8)–(12)](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)).

To form a likelihood, assign a probability law to complex residual $E(n)$. Writing $E=a+\mathrm{j}b$ with independent zero-mean real Gaussian parts $a,b\sim\mathcal N(0,\lambda/2)$ gives total variance $\mathbb{E}[|E|^2]=\mathbb{E}[a^2]+\mathbb{E}[b^2]=\lambda$. Expanding $E^2=(a^2-b^2)+\mathrm{j}\,2ab$ shows why the pseudo-variance vanishes: equal variance and independence give $\mathbb{E}[E^2]=(\lambda/2-\lambda/2)+\mathrm{j}\cdot 0=0$, meaning the distribution has no elliptical tilt in the complex plane and stays invariant under phase rotation.

This phase-invariant law is the **circularly symmetric (proper) complex Gaussian distribution** (see [Chapter 0 §0.5](00_math-foundations.md#sec-0-5)), with density

$$p(E\mid\lambda)=\frac{1}{\pi\lambda}
\exp\!\left(-\frac{|E|^2}{\lambda}\right).
\tag{7-4}$$

Comparing Eq. (7-4) with a real Gaussian, readers often ask where the factor of $1/2$ and square root went. Multiplying two independent real Gaussians of variance $\lambda/2$ makes the cancellation clear:

$$\begin{aligned}
p(a)p(b)
&=\frac{1}{\sqrt{2\pi(\lambda/2)}}
  \exp\!\left(-\frac{a^2}{2(\lambda/2)}\right)\\
&\quad\cdot\frac{1}{\sqrt{2\pi(\lambda/2)}}
  \exp\!\left(-\frac{b^2}{2(\lambda/2)}\right).
\end{aligned}$$

Simplifying yields $\sqrt{\pi\lambda}\cdot\sqrt{\pi\lambda}=\pi\lambda$, while the factors of $2$ in $2(\lambda/2)$ cancel into $-|E|^2/\lambda$. Note that $\lambda$ carries units of power (squared amplitude), not amplitude.

One boundary detail applies to the real endpoints of a one-sided real-signal STFT. Equation (7-4) holds strictly at interior complex bins, whereas DC ($f=0$) and even-$N$ Nyquist ($f=N/2$) are purely real ($\operatorname{Im}E\equiv 0$) and cannot follow an equal-variance circular complex Gaussian.

Using a zero-mean real Gaussian $(2\pi\lambda)^{-1/2}\exp[-E^2/(2\lambda)]$ at those two endpoints gives parameter-dependent negative log-likelihood $\frac{1}{2}\ln\lambda+\frac{E^2}{2\lambda}$—exactly half of Eq. (7-4). Scaling a decoupled single-bin cost by $1/2$ leaves both filter and variance updates unchanged, so production code reuses identical formulas across all bins while keeping the probabilistic boundary clear ([Chapter 2 §2.5](02_basics-signal-model.md#sec-2-5)).

#### From Conditional Likelihood to Weighted Least Squares

Predicting frame $n$ reaches back to frame $n-\Delta-K+1$, so initial frames lack full history. Let $\mathcal V$ denote the set of valid frames with all $K$ historical taps. Conditioning on past observations so current innovation $E(n)$ obeys Eq. (7-4), the probability chain rule multiplies conditional densities across $n\in\mathcal V$:

$$L=\prod_{n\in\mathcal V}
\frac{\exp[-|E(n)|^2/\lambda(n)]}{\pi\lambda(n)}.
\tag{7-5}$$

Equation (7-5) does **not** assume observed frames $X(n)$ are mutually independent: past frames enter the conditional mean $\vec g^H\vec x(n)$ explicitly, so the chain rule factors the joint density into conditional innovation densities.

Now check a decisive probabilistic safeguard: **why does the change-of-variables Jacobian from observations to residuals equal $1$?** Writing out $3$ frames with a single tap ($K=1$) makes this transparent: indexing the frames locally as $1,2,3$ with startup boundary $X(0)=0$ and guard delay $\Delta=1$, we have $E(1)=X(1)$, $E(2)=X(2)-g^*X(1)$, and $E(3)=X(3)-g^*X(2)$, which form the matrix map

$$\begin{bmatrix}E(1)\\E(2)\\E(3)\end{bmatrix}
=\begin{bmatrix}1&0&0\\-g^*&1&0\\0&-g^*&1\end{bmatrix}
\begin{bmatrix}X(1)\\X(2)\\X(3)\end{bmatrix}.$$

Whenever $\Delta\ge 1$ and the current-frame weight is pinned to $1$, the map $\mathbf J$ is a **unit lower-triangular matrix** whose determinant equals $1\times 1\times 1=1$ (real-space Jacobian factor $|\det\mathbf J|^2=1$). Geometrically, it shears space without shrinking volume, so observation likelihood equals residual likelihood exactly and blocks trivial zero collapse. By contrast, setting $\Delta=0$ with free weight $g_0^*$ changes every diagonal entry to $1-g_0^*$, giving $\det\mathbf J=(1-g_0^*)^3$ and a complex-to-real change-of-variables Jacobian factor $|\det\mathbf J|^2=|1-g_0^*|^6$ in the real probability density, so observation likelihood no longer equals residual likelihood; **if one still minimizes the Jacobian-free residual costs Eqs. (7-6)/(7-7)**, choosing $g_0^*=1$ makes the map singular and erases both residual and direct speech into a trivial zero solution.

Taking $-\ln L$ turns the product in Eq. (7-5) into a sum:

$$-\ln L=\sum_{n\in\mathcal V}\left(
\frac{|E(n)|^2}{\lambda_n}+\ln\lambda_n+\ln\pi
\right).$$

Dropping the optimization-independent constant $|\mathcal V|\ln\pi$ yields the joint offline WPE objective (writing $\lambda_n=\lambda_{nf}$ at a fixed bin):

$$\begin{aligned}
\mathcal J(\vec g,\lambda)
&=\sum_{n\in\mathcal V}\frac{|E(n)|^2}{\lambda_n}
+\sum_{n\in\mathcal V}\ln\lambda_n.
\end{aligned}\tag{7-6}$$

Although $\vec g$ and $\lambda_n$ couple via division in Eq. (7-6), holding either group fixed makes optimizing the other straightforward. Fixing positive variances $\lambda_n>0$ turns $\sum_{n\in\mathcal V}\ln\lambda_n$ into a constant and reduces tap estimation to **Weighted Least Squares (WLS)**:

$$\begin{aligned}
J(\vec g)&=\sum_{n\in\mathcal V}
\frac{|X(n)-\vec g^H\vec x(n)|^2}{\lambda_n},\\
\hat{\vec g}&=\arg\min_{\vec g}J(\vec g).
\end{aligned}\tag{7-7}$$

**Why inverse-variance weighting ($1/\lambda_n$) instead of ordinary least squares (OLS)?** Under unweighted OLS (every frame weight equal to $1$), high-energy stressed vowels tower $20$–$30\ \mathrm{dB}$ above syllable tails and monopolize the sum of squares, pulling the predictor to overfit vowel formants and thin out voice quality. Dividing by $\lambda_n$ normalizes every frame by its own expected speech power: energetic vowels receive small voting weight, while low-energy pauses and decaying tails receive multiplied voting weight—steering the regression straight onto late reverberation.

#### Expanding the Complex Quadratic Form and Solving the Normal Equations

**Why is there no factor of $2$ in front of $\mathbf R\vec g$?** In real calculus, differentiating $\vec g^\top\mathbf R\vec g$ yields $2\mathbf R\vec g$. In the complex domain, $|g|^2=g g^*$ involves conjugation and violates the Cauchy–Riemann equations, so we use **Wirtinger calculus** ([Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1), [Appendix A](16_appendix-symbols-math.md)).

Verify this on a 1-D complex scalar $g=u+\mathrm{j}v$: here $|g|^2=u^2+v^2$ has real partial derivatives $2u$ and $2v$. Under the Wirtinger conjugate derivative $\frac{\partial}{\partial g^*}=\frac{1}{2}\bigl(\frac{\partial}{\partial u}+\mathrm{j}\frac{\partial}{\partial v}\bigr)$, the factor $\frac{1}{2}$ cancels the $2$ cleanly:

$$\frac{\partial |g|^2}{\partial g^*}
=\frac{1}{2}(2u+\mathrm{j}\,2v)=u+\mathrm{j}v=g.$$

Formally, treat $\vec g$ and $\vec g^*$ as independent variables: differentiating $\vec g^H\mathbf R\vec g=\sum_{i,j}g_i^*R_{ij}g_j$ with respect to $g_i^*$ while holding $g_j$ fixed leaves $\sum_j R_{ij}g_j=(\mathbf R\vec g)_i$ without any extra factor of $2$, and unconstrained stationarity of real cost $J$ is $\frac{\partial J}{\partial \vec g^*}=\vec 0$.

At fixed positive variances, $J(\vec g)$ is positive semidefinite quadratic, so any stationary point is globally optimal (and unique when the normal matrix is positive definite). Expanding $|X(n)-\vec g^H\vec x(n)|^2$ via $|z|^2=z^*z$ and scalar identity $(\vec g^H\vec x)^*=\vec x^H\vec g$:

$$\begin{aligned}
|X(n)-\vec g^H\vec x(n)|^2
&=\bigl(X^*(n)-\vec x^H(n)\vec g\bigr)
  \bigl(X(n)-\vec g^H\vec x(n)\bigr)\\
&=|X(n)|^2-X(n)\vec x^H(n)\vec g
  -X^*(n)\vec g^H\vec x(n)\\
&\quad+\vec g^H\vec x(n)\vec x^H(n)\vec g.
\end{aligned}$$

The two middle cross-terms are complex conjugates with a real sum. Dividing by $\lambda(n)>0$ and summing over $n\in\mathcal V$, define the three cross-frame statistics up front—scalar constant $c$, $K\times K$ inverse-power-weighted autocorrelation matrix $\mathbf R$, and $K\times 1$ cross-correlation vector $\vec r$:

$$\begin{aligned}
c&=\sum_{n\in\mathcal V}\frac{|X(n)|^2}{\lambda(n)},\\
\mathbf R&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)\vec x^H(n)}{\lambda(n)},\\
\vec r&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)X^*(n)}{\lambda(n)}.
\end{aligned}$$

Matching $\vec r^H=\sum_{n\in\mathcal V}X(n)\vec x^H(n)/\lambda(n)$ and $\vec g^H\vec r=\sum_{n\in\mathcal V}X^*(n)\vec g^H\vec x(n)/\lambda(n)$ puts Eq. (7-7) into standard Hermitian quadratic form:

$$J(\vec g)=c-\vec r^H\vec g-\vec g^H\vec r+\vec g^H\mathbf R\vec g.$$

Applying the Wirtinger rules above—holding $\vec g$ constant and differentiating term by term with respect to $\vec g^*$ (the conjugate transpose $\vec g^H$)—yields:

$$\begin{aligned}
\frac{\partial c}{\partial \vec g^*}&=\vec 0,\qquad
\frac{\partial (-\vec r^H\vec g)}{\partial \vec g^*}=\vec 0,\\
\frac{\partial (-\vec g^H\vec r)}{\partial \vec g^*}&=-\vec r,\qquad
\frac{\partial (\vec g^H\mathbf R\vec g)}{\partial \vec g^*}=\mathbf R\vec g.
\end{aligned}$$

Summing these four terms and setting $\frac{\partial J}{\partial \vec g^*}=\mathbf R\vec g-\vec r=\vec 0$ yields the $K\times K$ complex normal equations, summarized below alongside $\mathbf R$ and $\vec r$ for reference:

$$\begin{aligned}
\mathbf R\vec g&=\vec r,\\
\mathbf R&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)\vec x^H(n)}{\lambda(n)},\\
\vec r&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)X^*(n)}{\lambda(n)}.
\end{aligned}\tag{7-8}$$

Check dimensions and conjugation in Eq. (7-8): outer products $\vec x(n)\vec x^H(n)$ accumulate into $K\times K$ Hermitian positive semidefinite $\mathbf R$, since $\vec u^H\mathbf R\vec u=\sum_{n\in\mathcal V}|\vec u^H\vec x(n)|^2/\lambda(n)\ge 0$ for every $\vec u\in\mathbb{C}^{K\times 1}$.

Cross-correlation $\vec r\in\mathbb{C}^{K\times 1}$ conjugates $X^*(n)$, matching $\vec g^H\vec x(n)$ in Eq. (7-3). Invertibility of unloaded $\mathbf R$ demands both $|\mathcal V|\ge K$ and regressors spanning $\mathbb{C}^K$; collinear or silent data leaves $\mathbf R$ rank-deficient regardless of length (Exercise [E07-03](#e07-03)).

To keep near-singular $\mathbf R$ from causing tap blowup, implementations add relative diagonal loading; following bookwide Rule N6, absolute loading is denoted $\varepsilon$ and dimensionless relative loading $\alpha_{\mathrm{dl}}$:

$$\begin{aligned}
(\mathbf R+\varepsilon\mathbf I)\vec g&=\vec r,\\
\varepsilon&=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/K.
\end{aligned}\tag{7-9}$$

Multiplying dimensionless ratio $\alpha_{\mathrm{dl}}\ge 0$ by mean diagonal power $\operatorname{tr}(\mathbf R)/K$ matches the physical units of $\mathbf R$. At fixed $\lambda$ and $\varepsilon$, Eq. (7-9) minimizes Tikhonov-penalized cost $J(\vec g)+\varepsilon\|\vec g\|_2^2$, trading slightly higher unpenalized residual error for numerical stability (Exercise [E07-08](#e07-08)).

All-zero bins give $\operatorname{tr}(\mathbf R)=0\implies\varepsilon=0$ and bypass cleanly to zero; positive definite systems solve via Cholesky factorization rather than explicit inversion. Section 7.3 introduces direct design-matrix solving to avoid squaring the condition number in strongly collinear multichannel arrays.

#### Power Update, Floor, and Alternating IRLS Loop

Now take the second half of alternating optimization: **holding filter taps $\vec g$ fixed, update each frame's early-speech variance $\lambda(n)$**. With $a_n=|E(n)|^2\ge 0$ known, Eq. (7-6) decouples across frames into minimizing scalar $f(\lambda)=a_n/\lambda+\ln\lambda$ ($\lambda>0$):

$$f'(\lambda)=-\frac{a_n}{\lambda^2}+\frac{1}{\lambda}
=\frac{\lambda-a_n}{\lambda^2}.$$

For $a_n>0$, $f'(\lambda)<0$ below $a_n$ and $f'(\lambda)>0$ above $a_n$, so $\hat\lambda(n)=a_n$ is the unique global minimizer. When $a_n=0$, however, $f(\lambda)=\ln\lambda\to -\infty$ as $\lambda\downarrow 0^+$ and $1/\lambda(n)$ divides by zero on the next iteration. Implementations therefore impose a positive power floor $\lambda_{\min}>0$ ($\lambda(n)\ge\lambda_{\min}$):

$$\begin{aligned}
\hat\lambda(n)&=a_n\quad(a_n>0),\\
\hat\lambda_{\mathrm{floor}}(n)
&=\max\{a_n,\lambda_{\min}\}.
\end{aligned}\tag{7-10}$$

Whenever $a_n<\lambda_{\min}$, $f'(\lambda)>0$ across $[\lambda_{\min},+\infty)$, so $\lambda_{\min}$ is the exact constrained minimizer. Some implementations also smooth $|E(n)|^2$ across adjacent frames with a moving average to reflect speech-envelope continuity; because that alters the prior, the unpenalized likelihood Eq. (7-6) is no longer guaranteed to decrease at every step (Exercise [E07-09](#e07-09)).

More broadly, [Jukić, van Waterschoot, Gerkmann & Doclo (*IEEE/ACM TASLP*, 2015)](https://doi.org/10.1109/TASLP.2015.2438549) unified WPE inside $\ell_p$-norm sparse linear prediction via iteratively reweighted least squares (IRLS). Modeling the early-speech residual by a complex Generalized Gaussian Distribution (GGD), $p(E)\propto \exp(-|E|^p/\beta)$, turns maximum likelihood into minimizing $\sum_n |E(n)|^p$. Factoring $|E(n)|^p=|E(n)|^{p-2}|E(n)|^2$ and freezing previous weights $w(n)=(|E(n)|^2+\lambda_{\min})^{p/2-1}$ reduces each iteration to closed-form IRLS weighted least squares.

One parameter axis links three regimes: $p=2$ gives unweighted OLS, $0<p\le 1$ down-weights strong speech peaks via sparse $\ell_p$ penalties, and by the calculus limit $\lim_{p\to 0}\frac{|E|^p-1}{p}=\ln|E|$, letting $p\to 0$ transitions smoothly to a logarithmic penalty $\ln|E|^2$ whose weight exponent $p/2-1$ lands at $-1$—recovering standard WPE inverse-power weights $1/(|E(n)|^2+\lambda_{\min})$.

[Section 7.3](#sec-7-3) extends this alternating procedure to multiple channels. [Figure 99](#fig-99) labels frames by $t$ and frequency bins by $f$ to show how the two steps alternate and how the variance sets the weights.

One complete per-bin engineering iteration proceeds in five steps:

1. Initialize $\lambda^{(0)}$ from observed power, declaring the floor and its scaling convention.
2. Assemble complete history regressors starting at $n=\Delta+K-1$ to fix valid frame set $\mathcal V$.
3. Accumulate Eq. (7-8) under current variances and solve for taps under the declared loading/solver mode (such as Eq. (7-9)).
4. Compute residuals from updated taps and update variances using the declared floor and smoothing window.
5. Stop upon reaching maximum iterations or a diagnostic convergence threshold, logging bypasses, fallbacks, and conditioning metrics.

With a fixed valid-frame set, no loading or smoothing, and existing exact block minimizers, alternating updates perform coordinate minimization of one objective. A fixed constraint $\lambda\ge\lambda_{\min}$ still yields exact minimization via Eq. (7-10), so the objective remains nonincreasing on that feasible domain.

Loading introduces a penalty and temporal smoothing modifies the update, so neither automatically preserves monotone decrease of the raw likelihood. Nonincrease alone does not guarantee convergence to stationary points or global optimality without suitable regularity and boundedness conditions.

Standard boundary invariants: $K=0$ bypasses to input; all-zero bins skip inversion; uniform scaling of input and floor leaves relative-loaded filter taps invariant.

#### Worked Example 7-3: Hand Calculation of the Weighted Least-Squares Solver (Single Tap $K=1$, 3 Valid Frames)

**Inputs and conventions**: Single channel, single bin, single tap $K=1$, guard delay $\Delta=3$ (one real scalar unknown $g=G(3)$). Take six zero-indexed real frames $X(0{:}5)=[0.8,\ 0.5,\ 0.4,\ 1.0,\ 0.6,\ 0.2]$.

The first valid frame is $\Delta+K-1=3$, so frames $n=0,1,2$ serve solely as history. On valid set $\mathcal V=\{3,4,5\}$, current observations are $X(n)=[1.0,\ 0.6,\ 0.2]$ and lagged regressors are $x(n)=X(n-3)=[0.8,\ 0.5,\ 0.4]$. Fix weights $w(n)=1/\lambda(n)=[1,\ 4,\ 1]$ (frame $4$ has smallest variance $\lambda(4)=0.25$ and $4\times$ weight) with zero loading, and solve for $\hat g$.

**Step-by-step substitution**: Scalar Eq. (7-8) reduces to $R g=r$ with $R=\sum_{n=3}^5 w(n)x^2(n)$ and $r=\sum_{n=3}^5 w(n)x(n)X(n)$:

$$\begin{aligned}
R&=1\times0.8^2+4\times0.5^2+1\times0.4^2\\
&=0.64+1.00+0.16=1.80,\\
r&=1\times0.8\times1.0+4\times0.5\times0.6+1\times0.4\times0.2\\
&=0.80+1.20+0.08=2.08.
\end{aligned}$$

**Result and weighting effect**: Dividing yields $\hat g=2.08/1.80\approx1.156$ (synthetic regression slopes can exceed $1$ without implying passive room energy gain). Per-frame local ratios $X(n)/x(n)$ are $1.25$, $1.20$, and $0.50$.

Without weighting ($w=[1,1,1]$), $R=1.05$ and $r=1.18$ give unweighted OLS $\hat g_{\mathrm{ols}}=1.18/1.05\approx1.124$. Giving frame $4$ a $4\times$ weight pulls the solution from $1.124$ toward frame $4$'s ratio $1.20$ at $1.156$; matrix normal equations perform the same weighted pull automatically for $K>1$ and $M>1$.

#### Figure 20: Single-Channel Offline WPE Spectrogram Comparison and Dual Metrics

Before moving to multichannel MIMO-WPE, let us examine the spectrogram changes—and single-mic ceiling—of **single-channel offline WPE** on synthetic reverberant syllables.

<a id="fig-20"></a>![Figure 20: Single-channel WPE dereverberation spectrogram comparison](../figures_en/fig20_wpe.png)

**Simulation setup**: $16\ \mathrm{kHz}$, $1.4\ \mathrm{s}$ deterministic synthetic harmonic syllables; synthetic RIR with $10\ \mathrm{ms}$ ($160$-sample) direct propagation delay plus an exponentially decaying stochastic tail ($T_{60}=0.6\ \mathrm{s}$, $\mathrm{DRR}=6\ \mathrm{dB}$). STFT uses a $512$-sample ($32\ \mathrm{ms}$) Hann window and $128$-sample ($8\ \mathrm{ms}$) hop ($172$ frames); single-channel offline WPE runs with $\Delta=6$, $K=10$, and $3$ iterations.

To align all three spectrograms on the microphone arrival timeline, the clean reference is causally delayed by $160$ samples. Plots display the harmonic-rich $0$–$2.5\ \mathrm{kHz}$ band on a shared dB color scale, while objective metrics sum across all $257$ bins ($0$–$8\ \mathrm{kHz}$).

Scanning across time in panels (a)–(c), focus on the two pairs of red dashed highlight boxes:

- **Figure 20(a) (Clean reference)**: Crisp vertical syllable boundaries separated by dark, low-energy inter-syllable pauses;
- **Figure 20(b) (Reverberant input)**: Horizontal harmonic smears trail behind each syllable into the next onset; the left red box highlights pause gaps filled by reverberation tails, and the right red box marks the long sentence-end tail, with quiet-frame energy ratio $-17.6\ \mathrm{dB}$;
- **Figure 20(c) (WPE output)**: Inside the left red box the dark inter-syllable valley re-emerges, and inside the right red box the late tail recedes sharply, lowering quiet-frame energy ratio to $-20.1\ \mathrm{dB}$.

Visual darkening is only qualitative; engineering sign-off separates **pause-region tail suppression** from **active-speech fidelity**. Partitioning frames by clean reference energy: $96$ frames at $\ge 10\%$ of peak form active set $\mathcal A$, and $61$ frames at $\le 1\%$ form quiet set $\mathcal Q$ ($15$ transition frames excluded). For candidate spectrogram $Y$, define quiet-frame energy ratio $L_Q(Y)$:

$$\begin{aligned}
Q(Y)&=\sum_{n\in\mathcal Q,f}|Y(n,f)|^2,\\
T(Y)&=\sum_{n,f}|Y(n,f)|^2,\\
L_Q(Y)&=10\log_{10}\frac{Q(Y)}{T(Y)}.
\end{aligned}\tag{7-11}$$

Here $L_Q$ improves from $-17.56\ \mathrm{dB}$ (reverberant) to $-20.13\ \mathrm{dB}$ (WPE output, a $2.57\ \mathrm{dB}$ gain). Absolute quiet-region energy $Q(Y)$ drops from $11884.24$ to $4119.55$ ($4.60\ \mathrm{dB}$), differing from $L_Q$ because total energy $T(Y)$ also falls from $677482.17$ to $424136.95$.

Next score active-segment fidelity over $\mathcal A$. Vectorizing candidate and clean-reference entries over $\mathcal A$ into $\vec y$ and $\vec s$, fit one global complex scalar gain $a=\vec y^H\vec s/\|\vec y\|_2^2$ minimizing $\|a\vec y-\vec s\|_2^2$ (denominator $\vec y^H\vec y=\|\vec y\|_2^2$, removing only uniform scaling and global phase) and normalize by $\|\vec s\|_2^2$ to define Normalized Mean Squared Error (NMSE):

$$\begin{aligned}
a&=\frac{\vec y^H\vec s}{\vec y^H\vec y},\\
\mathrm{NMSE}&=\frac{\|a\vec y-\vec s\|_2^2}{\|\vec s\|_2^2},\\
L_{\mathrm{NMSE}}&=10\log_{10}\mathrm{NMSE}.
\end{aligned}\tag{7-12}$$

Guard zero-energy boundaries in code: metrics are undefined when $T(Y)=0$ or $\vec s=\vec 0$; set $\mathrm{NMSE}=1$ without dividing when $\vec s\ne\vec 0$ and $\vec y=\vec 0$; and report $-\infty\ \mathrm{dB}$ when $\mathrm{NMSE}=0$.

On Figure 20, active-segment $L_{\mathrm{NMSE}}$ moves from $-8.67\ \mathrm{dB}$ on the reverberant input to $-7.70\ \mathrm{dB}$ on single-channel WPE—a mild $0.97\ \mathrm{dB}$ degradation (centered $5$-frame power smoothing, floor $10^{-5}$, relative loading $10^{-6}$; full metrics in the [Figure 20 numerical report](../codes/chapters/ch07/reports/figure20_wpe.json)).

At first glance, readers may wonder why active-segment NMSE slipped by $0.97\ \mathrm{dB}$ and whether WPE is still worthwhile. The key is separating a **highly periodic synthetic single-mic test** from **real multichannel speech**: Figure 20's stationary harmonic syllables let a mono predictor slightly attenuate predictable voiced harmonics alongside the pause tails. Comparing back to the matched [§7.1 Real Conference-Room Clinic (G06)](#sec-7-1) resolves the doubt directly—on real large-room speech ($T_{60}=0.746\ \mathrm{s}$), 1-mic WPE raises SI-SDR from `-17.14 dB` to `-16.00 dB` (`+1.14 dB`), and 4-mic MIMO-WPE lifts it further to `-12.67 dB` (`+4.47 dB`). Section 7.3 develops MIMO-WPE to unlock those spatial degrees of freedom.

<a name="sec-7-3"></a>

### 7.3 Multichannel WPE

#### Matrix Layout of the Multi-Output Predictor

A single microphone relies solely on single-channel autocorrelation, whose predictive power fades as guard delay grows. In a real room, wall reflections create distinct standing-wave notches across space: where one microphone falls into a deep frequency null, another centimeters away sits near a peak.

Sampling the reverberant field across multiple positions lets channels fill each other's spectral nulls, unlocking richer degrees of freedom—just as MINT reveals in [§7.6](#sec-7-6). Multiple-Input Multiple-Output (MIMO) WPE (Yoshioka & Nakatani, 2012) predicts frame $n$ on mic $m$ ($m=1,\dots,M$) linearly from past frames across **all $M$ microphones** over $K$ lags.

Suppressing bin index $f$, write the cross-channel prediction contribution $b_{m,k}(n)$ from all $M$ microphones at lag $k$ toward output channel $m$. We index $G_{m',m}(k)$ with historical input channel $m'$ first and output channel $m$ second—matching entry $(m',m)$ of lag subblock $\mathbf G_k\in\mathbb{C}^{M\times M}$ in Eq. (7-14) so $(\mathbf G_k^H)_{m,m'}=G^*_{m',m}(k)$ directly:

$$b_{m,k}(n)=\sum_{m'=1}^M
G^*_{m',m}(k)X_{m'}(n-k).$$

Summing across all $K$ lags gives late-reverberation prediction $\hat r_m(n)$ and residual $E_m(n)$ for channel $m$:

$$\begin{aligned}
\hat r_m(n)&=\sum_{k=\Delta}^{\Delta+K-1}b_{m,k}(n),\\
X_m(n)&=E_m(n)+\hat r_m(n).
\end{aligned}\tag{7-13}$$

Check parameter sizes in Eq. (7-13): each lag $k$ carries an $M\times M$ complex tap matrix. Stacking $K$ lags increases the single-frame regressor length to $D=MK$, the joint filter matrix to $D\times M$, and the correlation matrix $\mathbf R$ from $K\times K$ to $MK\times MK$.

In multichannel implementations, a subtle bug is having valid matrix shapes while flattening channel and lag axes in the wrong order. Throughout this book we adopt **lag-major stacking**: stack channels $1,\dots,M$ at newest predictor lag $n-\Delta$ into $\vec X_{n-\Delta}\in\mathbb{C}^{M\times 1}$, followed by $\vec X_{n-\Delta-1}$ down to $\vec X_{n-\Delta-K+1}$, yielding $\vec q_n\in\mathbb{C}^{D\times 1}$.

Writing current $M$-channel observation $\vec X_n\in\mathbb{C}^{M\times 1}$ and placing the $D$ taps predicting channel $m$ in column $m$ of $\mathbf G\in\mathbb{C}^{D\times M}$, the multichannel normal equations and residual read:

$$\begin{aligned}
\vec q_n&=\begin{bmatrix}
  \vec X_{n-\Delta}\\
  \vdots\\
  \vec X_{n-\Delta-K+1}
  \end{bmatrix},\\
\mathbf R&=\sum_{n\in\mathcal V}\vec q_n\vec q_n^H/\lambda_n,\\
\mathbf P&=\sum_{n\in\mathcal V}\vec q_n\vec X_n^H/\lambda_n,\\
\mathbf R\mathbf G&=\mathbf P,\\
\vec E_n&=\vec X_n-\mathbf G^H\vec q_n.
\end{aligned}\tag{7-14}$$

Writing out the minimal multichannel case $M=2,K=1$ as an explicit $2\times 2$ matrix makes cross-channel coupling concrete: with $\vec q_n=\begin{bmatrix}X_1(n-\Delta)\\X_2(n-\Delta)\end{bmatrix}$ and $\mathbf G=\begin{bmatrix}G_{11}&G_{12}\\G_{21}&G_{22}\end{bmatrix}$, conjugate transposition gives

$$\mathbf G^H\vec q_n
=\begin{bmatrix}G_{11}^*&G_{21}^*\\G_{12}^*&G_{22}^*\end{bmatrix}
\begin{bmatrix}X_1(n-\Delta)\\X_2(n-\Delta)\end{bmatrix}
=\begin{bmatrix}
G_{11}^*X_1(n-\Delta)+G_{21}^*X_2(n-\Delta)\\
G_{12}^*X_1(n-\Delta)+G_{22}^*X_2(n-\Delta)
\end{bmatrix}.$$

Row 1 predicts microphone 1's tail from both microphones' histories, and row 2 predicts microphone 2's tail likewise; larger $K$ simply stacks additional lag blocks below.

Check dimensions in Eq. (7-14) through the **mono-to-MIMO dimension map** below. A single microphone looks back $K$ frames along one timeline; an $M$-microphone array captures $M$ spatial snapshots at every lag, stacking $K$ lags into a $D=MK$ spatio-temporal regressor $\vec q_n$ to predict all $M$ output channels jointly:

| Object | Single-Channel WPE ($M=1$) | Multichannel MIMO-WPE ($M$ mics, $D=MK$) | Physical & Computational Role |
|---|---|---|---|
| Current obs. / residual | Scalars $X(n),E(n)$ | $M\times 1$ vectors $\vec X_n,\vec E_n$ | Outputs all $M$ channels simultaneously with inter-mic phase intact |
| Delayed history vector | $K\times 1$ vector $\vec x(n)$ | $MK\times 1$ lag-major vector $\vec q_n$ | Pools $M$ spatial samples across the past $K$ predictor frames |
| Prediction filter taps | $K\times 1$ vector $\vec g$ | $MK\times M$ matrix $\mathbf G$ | Column $m$ predicts mic $m$'s tail from all $M$ mics' history |
| Weighted auto / cross-corr. | $K\times K$ $\mathbf R$, $K\times 1$ $\vec r$ | $MK\times MK$ $\mathbf R$, $MK\times M$ $\mathbf P$ | Shared $\mathbf R$ needs just one factorization for all $M$ columns |

Because all $M$ output channels share the same matrix $\mathbf R$, **one** Cholesky factorization per bin solves all $M$ columns of $\mathbf P$ at once (hand example in [E07-08](#e07-08); permutation invariance in [E07-10](#e07-10)). This cross-channel spatial diversity explains why 4-mic MIMO-WPE gained an extra `+3.33 dB` SI-SDR over 1-mic WPE on Group G06.

#### Direct Design-Matrix Solving: Avoiding Squared Condition Numbers

Normal equations (7-14) need numerical care in multichannel arrays because forming $\mathbf R=\mathbf A^H\mathbf A$ squares the spectral condition number: $\kappa_2(\mathbf A^H\mathbf A)=\kappa_2(\mathbf A)^2$ ([Chapter 0 §0.3.3 Eq. (0-21)](00_math-foundations.md#sec-0-3-3)). Double-precision arithmetic holds roughly $16$ decimal digits (machine epsilon $\approx 2.22\times 10^{-16}$): a weak $10^{-9}$ cross-channel difference stays well resolved in $\mathbf A$, yet squaring into $\mathbf A^H\mathbf A$ shrinks it to $10^{-18}$, where $1+10^{-18}$ rounds silently to $1$ and erases the mode.

Unifying single-channel ($D=K,M=1$) and multichannel ($D=MK$) problems in matrix least squares requires moving the unknown matrix $\mathbf G$ to the right side of the product ($\|\mathbf A\mathbf G-\mathbf B\|_F^2$). Taking the conjugate transpose of $\vec E_n=\vec X_n-\mathbf G^H\vec q_n$ gives row vector $\vec E_n^H=\vec X_n^H-\vec q_n^H\mathbf G$. With valid count $T_v=|\mathcal V|$ and $w_n=1/\lambda_n$, form weighted design matrix $\mathbf A\in\mathbb{C}^{T_v\times D}$ (row $n$ equals $\sqrt{w_n}\vec q_n^H$) and target matrix $\mathbf B\in\mathbb{C}^{T_v\times M}$ (row $n$ equals $\sqrt{w_n}\vec X_n^H$).

The weighted residual sum of squares equals $\|\mathbf A\mathbf G-\mathbf B\|_F^2$, with $\mathbf A^H\mathbf A=\mathbf R$ and $\mathbf A^H\mathbf B=\mathbf P$. Incorporating diagonal loading from Eq. (7-9) yields the augmented least-squares problem:

$$\begin{aligned}
\mathbf A_\varepsilon&=\begin{bmatrix}
  \mathbf A\\
  \sqrt\varepsilon\,\mathbf I_D
  \end{bmatrix},\\
\mathbf B_\varepsilon&=\begin{bmatrix}
  \mathbf B\\
  \mathbf 0
  \end{bmatrix},\\
J_\varepsilon(\mathbf G)
&=\|\mathbf A_\varepsilon\mathbf G-\mathbf B_\varepsilon\|_F^2,\\
\hat{\mathbf G}&=\arg\min_{\mathbf G}J_\varepsilon(\mathbf G),\\
\varepsilon&=\alpha_{\mathrm{dl}}\|\mathbf A\|_F^2/D.
\end{aligned}\tag{7-15}$$

The bottom block adds $\varepsilon\|\mathbf G\|_F^2$ with $\|\mathbf A\|_F^2=\operatorname{tr}(\mathbf R)$, making Eq. (7-15) identical to loaded normal equations (7-9)/(7-14) in exact arithmetic (drop the bottom block when $\varepsilon=0$). In floating point, applying QR or Singular Value Decomposition (SVD; [LAPACK Linear Least Squares](https://www.netlib.org/lapack/lug/node27.html)) directly to $\mathbf A_\varepsilon$ avoids squaring the condition number.

Our teaching code exposes both `solver="normal"` and `solver="design_lstsq"` (solving Eq. (7-15) directly). Exercise [E07-15](#e07-15) shows a $2\times 2$ design ($\kappa_2=2\times 10^9$) where `normal` collapses to rank $1$ while `design_lstsq` recovers the exact solution; remember that their diagnostic condition numbers differ by a square.

Note also **tensor axis ordering**: formulas write $X(n,f)$ or $X_m(n,f)$, whereas repository code and `nara_wpe` batch across bins using layout `(F, M, T)` (or `(F, T)` for mono, representing bins, channels, and frames).

#### Shared Power Variance Is a Modeling Choice

Why can all $M$ output channels in Eq. (7-14) share one scalar weight $\lambda_n$ and one shared matrix $\mathbf R$? This reflects a specific modeling choice: modeling the $M$-D early residual as a zero-mean spherical proper complex Gaussian, $\vec E_n\sim\mathcal{CN}(\vec 0,\lambda_n\mathbf I_M)$.

Across a compact array, short-time speech envelopes fluctuate synchronously across microphones, so a shared scalar $\lambda_n$ captures speech power naturally while avoiding $M$ separate factorizations of $\mathbf R^{(m)}$. If one microphone has excessive hardware gain mismatch, however, that channel dominates the average (Exercise [E07-06](#e07-06)).

Generalizing Eq. (7-4) to any Hermitian positive definite covariance $\mathbf\Sigma\in\mathbb{C}^{M\times M}$, the zero-mean multivariate circularly symmetric complex Gaussian density reads ([Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1)):

$$p(\vec E_n\mid\mathbf\Sigma)
=\frac{1}{\pi^M\det\mathbf\Sigma}
\exp\!\bigl(-\vec E_n^H\mathbf\Sigma^{-1}\vec E_n\bigr).$$

For scaled covariance $\mathbf\Sigma=\lambda_n\mathbf C$, scaling an $M\times M$ matrix scales its determinant by the $M$-th power: $\det(\lambda_n\mathbf C)=\lambda_n^M\det\mathbf C$. In the spherical case $\mathbf C=\mathbf I_M$, $\det(\lambda_n\mathbf I_M)=\lambda_n^M$ yields $M\ln\lambda_n$ in $-\ln p$, while the quadratic exponent simplifies to $A_n/\lambda_n$ with $A_n=\sum_{m=1}^M|E_m(n)|^2=\|\vec E_n\|_2^2$. Dropping $M\ln\pi$, single-frame negative log-likelihood and its derivative read:

$$\begin{aligned}
\ell_n(\lambda)&=M\ln\lambda+A_n/\lambda,\\
\ell_n'(\lambda)&=M/\lambda-A_n/\lambda^2,\\
\hat\lambda_n&=A_n/M\quad(A_n>0).
\end{aligned}\tag{7-16}$$

Setting $\ell_n'(\lambda)=0$ yields the shared variance update: the arithmetic mean of squared residual magnitudes across all $M$ channels, guarded by $\lambda_{\min}$ at $A_n=0$ (channel-wise vs. scaled-identity models in [Yoshioka & Nakatani, 2012, §V-A, §V-B](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Yoshioka2012.pdf)).

<a id="fig-99"></a>![Figure 99: Offline WPE alternating IRLS loop and time-varying inverse-variance weighting](../figures_en/fig99_wpe_irls_variance.png)

Figure 99 brings the multichannel alternating loop of Eqs. (7-14) and (7-16) together visually (the diagram uses $t,f$ frame–bin labels, matching $(n,f)$ and $\lambda_{nf}$ in the text):

- **Figure 99(a) (Two-step IRLS closed loop)**: Initialize the variance from reverberant input power as $\lambda_{t,f}^{(0)}=\max(\|\vec X_{t,f}\|_2^2/M,\lambda_{\min})$. Step 1 fixes the variance, solves weighted least squares over delayed history $\vec q_{t,f}$ for $\mathbf G_f$, and outputs residual $\vec E_{t,f}=\vec X_{t,f}-\mathbf G_f^H\vec q_{t,f}$; Step 2 updates early-speech variance via Eq. (7-16) as $\lambda_{t,f}\leftarrow\max(\|\vec E_{t,f}\|_2^2/M,\lambda_{\min})$ and feeds it back. Each round redistributes the weights using the new residual. An individual frame's residual power and weight can rise or fall across iterations.
- **Figure 99(b) (Complementary speech envelope and inverse-variance weight)**: The blue and orange curves illustrate a reverberant speech envelope and its corresponding inverse-variance weight. Lower weights near strong direct syllables ($\approx 0.2\ \mathrm{s}$ and $0.7\ \mathrm{s}$) reduce those frames' influence on the weighted fit and can reduce the risk of target cancellation. Higher weights along late decay tails ($\approx 0.4$–$0.6\ \mathrm{s}$) give weaker residuals more influence, and $\lambda_{\min}$ sets an upper bound on the inverse weight. A sustained tone can still be canceled at very low weights, as shown in [E07-13](#e07-13).

A natural question follows: early direct speech across a compact array is spatially coherent (its covariance is far from $\mathbf I_M$), so why does solving for $\mathbf G$ at fixed $\lambda_n$ need no spatial covariance estimate? Suppose $\vec E_n\sim\mathcal{CN}(\vec 0,\lambda_n\mathbf C)$ with time-invariant Hermitian positive definite shape $\mathbf C\in\mathbb{C}^{M\times M}$; substituting $\det(\lambda_n\mathbf C)=\lambda_n^M\det\mathbf C$ yields the negative log-likelihood (up to constants):

$$\begin{aligned}
\mathcal J(\mathbf G,\lambda)
&=\sum_{n\in\mathcal V}\Bigl(M\ln\lambda_n+\ln\det\mathbf C\\
&\quad+\frac{1}{\lambda_n}
  \vec E_n^H\mathbf C^{-1}\vec E_n\Bigr).
\end{aligned}$$

Holding $\lambda_n>0$ and $\mathbf C$ fixed while minimizing over $\mathbf G$, the first two terms are constant. Using $\vec E_n^H\mathbf C^{-1}\vec E_n=\operatorname{tr}(\mathbf C^{-1}\vec E_n\vec E_n^H)$ and factoring constant $\mathbf C^{-1}$ outside the frame sum:

$$\begin{aligned}
\sum_{n\in\mathcal V}\frac{1}{\lambda_n}
\vec E_n^H\mathbf C^{-1}\vec E_n
&=\sum_{n\in\mathcal V}\frac{1}{\lambda_n}
  \operatorname{tr}\!\left(
  \mathbf C^{-1}\vec E_n\vec E_n^H\right)\\
&=\operatorname{tr}\!\Biggl[\mathbf C^{-1}
  \sum_{n\in\mathcal V}\frac{1}{\lambda_n}
  (\vec X_n-\mathbf G^H\vec q_n)
  (\vec X_n-\mathbf G^H\vec q_n)^H\Biggr]\\
&=\operatorname{tr}\!\Bigl[\mathbf C^{-1}\bigl(
  \mathbf S_X-\mathbf P^H\mathbf G
  -\mathbf G^H\mathbf P\\
&\quad+\mathbf G^H\mathbf R\mathbf G\bigr)\Bigr],
\end{aligned}$$

where $\mathbf S_X=\sum_{n\in\mathcal V}\vec X_n\vec X_n^H/\lambda_n$ is independent of $\mathbf G$ and $\mathbf R,\mathbf P$ match Eq. (7-14). Cycling the trace once more isolates the $\mathbf G^*$-dependent terms:

$$\operatorname{tr}\bigl(
-\mathbf G^H\mathbf P\mathbf C^{-1}
+\mathbf G^H\mathbf R\mathbf G\mathbf C^{-1}\bigr).$$

Verify the matrix Wirtinger rule entrywise (just as in §7.2, treat $\mathbf G$ and $\mathbf G^*$ as independent variables, differentiating only w.r.t. $\mathbf G^*$ while holding $\mathbf G$ constant): since $\operatorname{tr}(\mathbf G^H\mathbf M)=\sum_{i,j}(\mathbf G^H)_{ij}M_{ji}=\sum_{i,j}G_{ji}^*M_{ji}$, differentiating w.r.t. $G_{ji}^*$ picks out $M_{ji}$, proving $\frac{\partial\operatorname{tr}(\mathbf G^H\mathbf M)}{\partial\mathbf G^*}=\mathbf M$ ([Appendix C §18.4.1 Eq. (18-8)](18_appendix-advanced-math.md#sec-18-4-1)).

Apply this rule with $\mathbf M=-\mathbf P\mathbf C^{-1}$ and $\mathbf M=\mathbf R\mathbf G\mathbf C^{-1}$ to differentiate w.r.t. $\mathbf G^*$. Writing whitened energy $q_n=\vec E_n^H\mathbf C^{-1}\vec E_n$, differentiating $M\ln\lambda_n+q_n/\lambda_n$ w.r.t. $\lambda_n$ gives $M/\lambda_n-q_n/\lambda_n^2=0$, and setting both derivatives to zero yields:

$$\begin{aligned}
\mathbf 0&=(\mathbf R\mathbf G-\mathbf P)\mathbf C^{-1},\\
\mathbf R\mathbf G&=\mathbf P,\\
\hat\lambda_n&=\frac{\vec E_n^H\mathbf C^{-1}\vec E_n}{M}.
\end{aligned}\tag{7-17}$$

Right-multiplying line 1 by invertible $\mathbf C$ cancels $\mathbf C^{-1}$ cleanly from the normal equations ([Drude et al., 2018, §4](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)). Notice line 3, however: while $\mathbf C$ leaves $\mathbf G$ unchanged **at fixed weights $\lambda_n$**, it changes the whitened variance update $\hat\lambda_n$, altering frame weights on the **next iteration**.

A $2\times 2$ check clarifies line 3: for $\mathbf C=\begin{bmatrix}1&1/2\\1/2&1\end{bmatrix}$ ($\mathbf C^{-1}=\frac{4}{3}\begin{bmatrix}1&-1/2\\-1/2&1\end{bmatrix}$), equal-energy snapshots $\vec E=[1,1]^\top$ and $[1,-1]^\top$ yield $\hat\lambda=2/3$ and $\hat\lambda=2$, respectively, whereas $\mathbf C=\mathbf I_2$ assigns $\hat\lambda=1$ to both.

Moreover, if spatial shape $\mathbf C_n$ varies across frames (such as a rapidly moving talker), $\mathbf C_n^{-1}$ cannot factor out of the sum and cancellation fails; jointly estimating $\mathbf C$ and $\lambda_n$ also requires a scale constraint like $\operatorname{tr}(\mathbf C)=M$.

#### Frame Count, Tap Order, and Computational Cost

Deploying MIMO-WPE starts with matching sample count against matrix size. For an $M=8$ array at order $K=10$, stacked dimension is $D=MK=80$ ($\mathbf R$ is $80\times 80$). Over $T$ frames, valid count is $T_v=\max(0,T-\Delta-K+1)$: unloaded $\mathbf R$ is singular whenever $T_v<80$, and even at $T_v\ge 80$, long silences or channel coherence can make $\mathbf R$ ill-conditioned, so monitor $T_v$, rank, and condition number jointly.

Per-bin, per-iteration complexity across the four core linear-algebra stages scales as:

| Stage | Asymptotic Complexity | Dominant Scaling Factor |
|---|---|---|
| Accumulate weighted correlation $\mathbf R$ | $O(T_v D^2)$ | Typically dominates runtime on long utterances ($T_v\gg D$) |
| Accumulate cross-correlation $\mathbf P$ | $O(T_v D M)$ | Smaller than $\mathbf R$ accumulation by factor $K$ |
| Cholesky factorization of $\mathbf R$ | $O(D^3)$ | Grows cubically with $D=MK$ |
| Triangular solve across $M$ outputs | $O(D^2 M)$ | Reuses the single Cholesky factor without re-inverting |

Multiplying by active bins $F$ and iterations yields total batch compute. For memory at $F=257$ bins ($512$-pt FFT at $16\ \mathrm{kHz}$) in `complex128` ($16\ \mathrm{B}$/entry), storing all $257$ matrices $\mathbf R$ ($80\times 80$) requires $257\times 80^2\times 16=26\,316\,800\ \mathrm{B}\approx 25.10\ \mathrm{MiB}$, plus $\approx 2.51\ \mathrm{MiB}$ for $\mathbf G$ ($80\times 8$).

Doubling channels to $M=16$ ($K=10,D=160$) quadruples $\mathbf R$ and $\mathbf G$ memory ($\approx 100.39\ \mathrm{MiB}$ and $10.04\ \mathrm{MiB}$) and $O(T_v D^2)$ accumulation, while octupling $O(D^3)$ factorization. Our teaching code loops bin by bin; band-dependent $K(f)$ savings appear in §7.8 and [E07-21](#e07-21), and channel-count ASR benchmarks appear in [Yoshioka & Nakatani (2012)](https://doi.org/10.1109/TASL.2012.2210879).

#### Cascading with Spatial Beamforming

In far-field meeting transcription and smart speakers, MIMO-WPE pairs naturally with mask-based MVDR or GEV beamforming. Multichannel WPE strips late reverberation that decorrelates spatial phase, restoring a near-rank-1 target spatial covariance before MVDR suppresses additive noise and competing talkers ([Drude et al., Interspeech 2018](https://www.isca-archive.org/interspeech_2018/drude18_interspeech.html)).

In training-free meeting separation (Chapter 8), "WPE $\to$ Guided Source Separation (GSS) $\to$ MVDR/GEV" serves as the standard CHiME baseline; Raj et al. (Interspeech 2023) added batched GPU acceleration (speedups depend on GPU, utterance length, and batch size). Next, §7.4 and §7.5 cover online causal updates and `nara_wpe` indexing.

<a name="sec-7-4"></a>

### 7.4 Causal Updates in Online WPE

#### Block-Online and Frame-Causal Are Distinct Regimes

Batch WPE waits for an entire utterance before iterating, ruling it out for interactive calls or low-latency streaming ASR. Practical **online WPE** follows two paths: **sliding-block online WPE**, estimating second-order statistics over a recent block; and **frame-recursive WPE**, updating correlation matrices (or their inverses) and taps frame by frame with an exponential forgetting factor ([Caroselli, Shafran, Narayanan & Rose, Interspeech 2017](https://doi.org/10.21437/Interspeech.2017-1791); [Kinoshita et al., Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.html)).

Check actual future lookahead when reading "online" evaluations. For instance, [Kinoshita et al. (2017), §5.1.2](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf) used $2\ \mathrm{s}$ non-overlapping blocks with $0.7$ inter-block forgetting, and even its unidirectional LSTM power network stacked $\pm 5$ context frames ($40\ \mathrm{ms}$ future lookahead at an $8\ \mathrm{ms}$ hop), which is not zero-lookahead streaming.

Sliding-block length faces a classic variance–tracking trade-off: overly short blocks starve regression of valid frames and make $\lambda_t$ and $\mathbf R$ noisy; overly long blocks increase wait time and memory while dragging stale room statistics after a talker moves.

Genuine streaming WPE requires more than setting offline iterations to $1$—it needs cold-start regularization, silence anti-windup gating, and dropout handling. On dropped frames, preserve physical frame indices without compaction and flag gaps explicitly: at $\Delta=3,K=2$, frame $t$ reads $t-3$ and $t-4$, so dropping frame $j$ invalidates history for frames $j+3$ and $j+4$ until continuous history resumes at $j+5$.

Compacting indices across a gap maps regressors onto wrong physical lags. Instead, bypass output and freeze statistical updates on gap-affected frames while advancing the circular history buffer in lockstep with wall-clock frames ([Chapter 10 §10.1.2](10_engineering-practice.md#sec-10-1-2)).

#### Recursive Statistics, A Priori Output, and Three-Frame Hand Example

Keeping the chapter's unified zero-based discrete frame index $n$, let $\vec q_n\in\mathbb{C}^{D\times 1}$ be the stacked history vector at a fixed bin, $X_n$ the single-channel observation (replaced by $\vec X_n^H$ for multichannel $\mathbf P_n$), and $\lambda_n>0$ a causal early-speech variance estimate:

$$\begin{aligned}
\mathbf R_n&=\alpha \mathbf R_{n-1}
  +\frac{\vec q_n\vec q_n^H}{\lambda_n},\\
\vec r_n&=\alpha \vec r_{n-1}
  +\frac{\vec q_nX_n^*}{\lambda_n},\\
(\mathbf R_n+\varepsilon\mathbf I)\vec g_n&=\vec r_n.
\end{aligned}\tag{7-18}$$

Here $\alpha\in(0,1)$ is the exponential forgetting factor and $\varepsilon\ge 0$ is dimensionally matched absolute diagonal loading. Unrolling Eq. (7-18) weights older outer products by powers of $\alpha$ and decays prior $\mathbf R_0$ by $\alpha^n$ (exact batch equivalence in Exercise [E07-11](#e07-11)).

From the geometric series $\sum_{k=0}^\infty\alpha^k=1/(1-\alpha)$, forgetting factor $\alpha$ acts like an **effective memory window** of $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ frames: at an $8\ \mathrm{ms}$ hop, $\alpha=0.99$ remembers roughly $100$ frames ($\approx 0.8\ \mathrm{s}$), whereas $\alpha=0.995$ spans roughly $200$ frames ($\approx 1.6\ \mathrm{s}$).

To prevent in-sample data leakage—using taps fitted on frame $n$ to cancel frame $n$ itself—causal streaming strictly **emits the a priori residual with previous taps $\vec g_{n-1}$ before updating statistics with frame $n$**:

$$E_n^{\mathrm{prior}}=X_n-\vec g_{n-1}^H\vec q_n.
\tag{7-19}$$

For multichannel arrays, the a priori residual is $\vec E_n^{\mathrm{prior}}=\vec X_n-\mathbf G_{n-1}^H\vec q_n$. Computing it immediately supplies a strictly causal early-speech variance estimate $\lambda_n$:

$$\lambda_n=\max\!\left\{
  \frac{1}{M}\bigl\|\vec E_n^{\mathrm{prior}}\bigr\|_2^2,\;
  \lambda_{\min}
\right\}.$$

For $M=1$, the numerator reduces to $|E_n^{\mathrm{prior}}|^2$. To damp single-frame fluctuations without future lookahead, implementations may optionally apply strictly causal exponential smoothing $\tilde\lambda_n=\eta_\lambda\tilde\lambda_{n-1}+(1-\eta_\lambda)\frac{1}{M}\|\vec E_n^{\mathrm{prior}}\|_2^2$ ($0\le\eta_\lambda<1$) prior to clamping at $\lambda_{\min}$.

Before introducing matrix-inverse recursions, trace three scalar frames of Eqs. (7-18)–(7-19) by hand to cement the "predict first, update second" timing.

**Three-frame hand example setup**: Single bin, single tap $K=1$, guard delay $\Delta=3$, six zero-indexed real frames $X_{0:5}=[1,\ 2,\ 1,\ 0.8,\ 1.6,\ 1.0]$. Starting at first valid frame $n=3$, pairs $(q_n,X_n)=(X_{n-3},X_n)$ are $(1,0.8)$, $(2,1.6)$, and $(1,1.0)$. Fix $\alpha=0.5$, $\lambda_n=1$, $\varepsilon=0$, and $R_2=r_2=0$, giving $R_n=0.5R_{n-1}+q_n^2$, $r_n=0.5r_{n-1}+q_nX_n$, and $g_n=r_n/R_n$.

1. **Frame $n=3$**: With no prior tap $g_2$, bypass output $E_3^{\mathrm{prior}}=X_3=0.8$; then absorb $(1,0.8)$ to get $R_3=1$, $r_3=0.8$, and $g_3=0.8$ for the next frame.
2. **Frame $n=4$**: Predict with old $g_3=0.8$ to emit $E_4^{\mathrm{prior}}=1.6-0.8\times 2=0$; then absorb $(2,1.6)$ to get $R_4=0.5\times 1+4=4.5$, $r_4=0.5\times 0.8+3.2=3.6$, and $g_4=3.6/4.5=0.8$.
3. **Frame $n=5$**: Predict with old $g_4=0.8$ to emit $E_5^{\mathrm{prior}}=1.0-0.8\times 1=0.2$; then absorb $(1,1.0)$ to get $R_5=0.5\times 4.5+1=3.25$, $r_5=0.5\times 3.6+1=2.8$, and $g_5=2.8/3.25\approx0.8615$.

Notice that causal output at $n=5$ is $0.2$ (from prior tap $0.8$), not $1.0-0.8615\approx0.1385$ from post-update $g_5$. Online $\lambda_n$ must rely strictly on the causal instantaneous or causal exponentially smoothed formula above, never centered future-frame smoothing such as Figure 20's.

#### Complex Weighted RLS-WPE: Woodbury Recursion and Anti-Windup Gating [★★ Advanced]

**Intuition and boundary**: Factoring a $D\times D$ ($80\times 80$) matrix in $O(D^3)$ every $8\ \mathrm{ms}$ frame is expensive on embedded DSPs. Because Eq. (7-18) scales the previous correlation matrix by $\alpha$ and adds just one rank-1 outer product $\vec q_n\vec q_n^H/\lambda_n$, we can update its inverse directly in $O(D^2)$.

State the **fixed-loading vs. decaying-prior boundary** first: holding fixed loading $\varepsilon\mathbf I$ every frame gives $\mathbf A_n=\mathbf R_n+\varepsilon\mathbf I=\alpha\mathbf A_{n-1}+\vec q_n\vec q_n^H/\lambda_n+(1-\alpha)\varepsilon\mathbf I$. Because the full-rank $(1-\alpha)\varepsilon\mathbf I$ term cannot be omitted, the pure rank-1 recursion below applies strictly when **continuous loading $\varepsilon=0$** and only an $\alpha^n$-decaying positive definite initial prior $\mathbf R_0$ is present.

Denote the inverse correlation matrix by $\mathbf\Psi_n=\mathbf R_n^{-1}$ (isomorphic to RLS inverse covariance in [Chapter 6 §6.6.4](06_aec.md#sec-6-6-4), distinct from order $K$ and cross-correlation $\mathbf P$). The complex weighted RLS-WPE update reads:

$$\begin{aligned}
\vec k_n&=\frac{\mathbf\Psi_{n-1}\vec q_n}
  {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n},\\
\mathbf\Psi_n&=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{n-1}
  -\vec k_n\vec q_n^H\mathbf\Psi_{n-1}\Bigr),\\
\vec g_n&=\vec g_{n-1}
  +\vec k_n\bigl(E_n^{\mathrm{prior}}\bigr)^*.
\end{aligned}\tag{7-20}$$

Before expanding the algebra, note the intuitive role of **Kalman gain $\vec k_n$**: it acts as an adaptive per-frame step-size vector throttled by denominator $\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n$. During loud stressed vowels, large early-speech variance $\lambda_n$ inflates the denominator and shrinks $\vec k_n$, protecting taps from vowel bias; during pauses and late decay tails, tiny $\lambda_n$ enlarges $\vec k_n$ so the filter adapts quickly to pure reverberation.

**Step-by-step derivation of Eq. (7-20)** (via Sherman–Morrison–Woodbury in [Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4)):

1. **Step 1 (Complex Hermitian rank-1 inversion)**: Apply $(\mathbf A+\vec u c^{-1}\vec u^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec u^H\mathbf A^{-1}}{c+\vec u^H\mathbf A^{-1}\vec u}$ to $\mathbf R_n=\alpha\mathbf R_{n-1}+\lambda_n^{-1}\vec q_n\vec q_n^H$ with $\mathbf A=\alpha\mathbf R_{n-1}$ ($\mathbf A^{-1}=\alpha^{-1}\mathbf\Psi_{n-1}$), $\vec u=\vec q_n$, and $c=\lambda_n$. Multiply numerator and denominator of the second term by $\alpha$, factor out $\frac{1}{\alpha}$, and group $\mathbf\Psi_{n-1}\vec q_n$ over the denominator as $\vec k_n$:

    $$\begin{aligned}
    \mathbf\Psi_n
    &=\alpha^{-1}\mathbf\Psi_{n-1}
      -\frac{\alpha^{-2}\mathbf\Psi_{n-1}\vec q_n\,\vec q_n^H\mathbf\Psi_{n-1}}
        {\lambda_n+\alpha^{-1}\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\\
    &=\frac{1}{\alpha}\mathbf\Psi_{n-1}
      -\frac{1}{\alpha}\cdot
      \frac{\mathbf\Psi_{n-1}\vec q_n\,\vec q_n^H\mathbf\Psi_{n-1}}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\\
    &=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{n-1}
      -\underbrace{\frac{\mathbf\Psi_{n-1}\vec q_n}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}}_{\vec k_n}
      \vec q_n^H\mathbf\Psi_{n-1}\Bigr).
    \end{aligned}$$

2. **Step 2 (Kalman-gain identity)**: Right-multiply $\mathbf\Psi_n$ by $\lambda_n^{-1}\vec q_n$ and place the parenthesized terms over common denominator $\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n$; the quadratic terms cancel, leaving $\alpha\lambda_n$ to cancel $(\alpha\lambda_n)^{-1}$:

    $$\begin{aligned}
    \mathbf\Psi_n\frac{\vec q_n}{\lambda_n}
    &=\frac{1}{\alpha\lambda_n}\Bigl(\mathbf\Psi_{n-1}\vec q_n
      -\frac{\mathbf\Psi_{n-1}\vec q_n(\vec q_n^H\mathbf\Psi_{n-1}\vec q_n)}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\Bigr)\\
    &=\frac{1}{\alpha\lambda_n}\cdot
      \frac{\alpha\lambda_n\,\mathbf\Psi_{n-1}\vec q_n}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}
    =\vec k_n.
    \end{aligned}$$

3. **Step 3 (Substitute recursive $\vec r_n$)**: Plug $\vec r_n=\alpha\vec r_{n-1}+\lambda_n^{-1}\vec q_n X_n^*$ from Eq. (7-18) into $\vec g_n=\mathbf\Psi_n\vec r_n$, using $\alpha\mathbf\Psi_n=\mathbf\Psi_{n-1}-\vec k_n\vec q_n^H\mathbf\Psi_{n-1}$ and $\mathbf\Psi_{n-1}\vec r_{n-1}=\vec g_{n-1}$:

    $$\begin{aligned}
    \vec g_n&=\mathbf\Psi_n\Bigl(\alpha\vec r_{n-1}+\frac{\vec q_n}{\lambda_n}X_n^*\Bigr)\\
    &=\bigl(\mathbf\Psi_{n-1}-\vec k_n\vec q_n^H\mathbf\Psi_{n-1}\bigr)\vec r_{n-1}
      +\Bigl(\mathbf\Psi_n\frac{\vec q_n}{\lambda_n}\Bigr)X_n^*\\
    &=\vec g_{n-1}-\vec k_n\vec q_n^H\vec g_{n-1}+\vec k_n X_n^*.
    \end{aligned}$$

4. **Step 4 (Factor the conjugated a priori residual)**: Combine the last two terms and apply $(X_n-\vec g_{n-1}^H\vec q_n)^*=X_n^*-\vec q_n^H\vec g_{n-1}$ to obtain line 3 of Eq. (7-20):

    $$\vec g_n=\vec g_{n-1}+\vec k_n\bigl(X_n^*-\vec q_n^H\vec g_{n-1}\bigr)
    =\vec g_{n-1}+\vec k_n\bigl(E_n^{\mathrm{prior}}\bigr)^*.$$

**Scalar & dimensional sanity check**: Re-checking frames $n=4,5$ from the hand example above ($\Psi_3=1,\;\alpha=0.5,\;\lambda_n=1$): at $n=4$ ($q_4=2,E_4^{\mathrm{prior}}=0$), $k_4=2/4.5=4/9$, $\Psi_4=2(1-8/9)=2/9=1/4.5$, and $g_4=0.8$; at $n=5$ ($q_5=1,E_5^{\mathrm{prior}}=0.2$), $k_5=\frac{2/9}{0.5+2/9}=4/13$ and $g_5=0.8+\frac{4}{13}\times 0.2=56/65\approx 0.8615$, matching direct inversion identically.

Dimensionally, $\mathbf\Psi_{n-1}\sim\lambda/X^2$ gives $\vec k_n\sim 1/X$, so $\vec k_n(E_n^{\mathrm{prior}})^*$ is dimensionless. For $M$-channel MIMO, $\vec g_n$ becomes $D\times M$ matrix $\mathbf G_n$ and $(E_n^{\mathrm{prior}})^*$ becomes $1\times M$ row vector $(\vec E_n^{\mathrm{prior}})^H$.

![Figure 100: Online causal RLS-WPE (predict-then-update) and forgetting-factor trade-off](../figures_en/fig100_online_causal_wpe.png)

Figure 100 summarizes the causal cycle and forgetting-factor trade-off visually (the horizontal axis labels frames by $t$, matching $n$ in the text):

- **Figure 100(a) (Frame-causal loop)**: Future frames $n+1,\dots$ remain strictly unseen; each frame runs ① predict $\vec e_n$ using prior $\mathbf G_{n-1}$ $\to$ ② compute gain $\vec k_n$ from $\mathbf R_{n-1}^{-1}$ and $\lambda_n$ $\to$ ③ update $\mathbf G_n$ and $\mathbf R_n^{-1}$ with forgetting factor $\alpha$.
- **Figure 100(b) (Steady-state precision vs. tracking-speed trade-off)**: **Pushing forgetting factor $\alpha$ closer to $1$ lowers the steady-state error floor, but slows recovery after a talker move or room change**. Each illustrative curve starts at floor $b=3.9(1-\alpha)/(1+\alpha)$ and adds a unit jump decaying as $\alpha^{2(n-240)}$ from frame $240$ onward (plotted as $10\log_{10}$ of the sum): asymptotes for $\alpha=0.980,0.995,0.999$ sit near $-14.05,-20.10,-27.10\ \mathrm{dB}$, yet $\alpha=0.999$ still lingers near $-13.37\ \mathrm{dB}$ at frame $1800$. Measured WPE tracking error also depends on the sound field, excitation, and power estimates.

**Long-silence failure boundary (two instability mechanisms) and opening-syllable pop protection**: During long silences or near-zero residuals, Eqs. (7-18) and (7-20) face two distinct blowup mechanisms:

1. **Exponential inverse-matrix windup and the `+36.8 dB` pop after 8 s of silence ($\vec q_n\approx\vec 0$)**: When silence drives $\vec q_n\approx\vec 0$ and $\vec k_n\approx\vec 0$, line 2 of Eq. (7-20) drops its rank-1 downdate and leaves $\mathbf\Psi_n\approx\alpha^{-1}\mathbf\Psi_{n-1}$. At $\alpha=0.95$, $13838$ silent frames ($\approx 110\ \mathrm{s}$) overflow double precision to `Inf`/`NaN` (Exercise [E07-11](#e07-11)). Even well before overflow, $8\ \mathrm{s}$ of silence ($1000$ frames at $8\ \mathrm{ms}$ hop) with $\alpha=0.99$ inflates $\mathbf\Psi$ by $0.99^{-1000}\approx 2.32\times 10^4\times$. The moment speech returns with a tiny nonzero regressor such as $[0.01,0]^\top$, the Kalman gain surges to $\approx 70.06$, jerking the filter tap to $70.21$ and triggering a **`+36.80 dB` opening-syllable pop** ($E^{\mathrm{prior}}\approx -69.21$) on the very next frame (full hand verification in [E07-20](#e07-20)).
2. **Near-zero variance blowup ($\lambda_n\to 0$)**: Without a floor $\lambda_{\min}>0$ on silence or near-zero residuals, two failures strike simultaneously: $1/\lambda_n\to\infty$ injects a massive noise-outer-product spike into $\mathbf R_n$ in Eq. (7-18), while $\alpha\lambda_n\to 0$ collapses the regularizing term in the denominator of $\vec k_n$ in Eq. (7-20), leaving $\|\vec k_n\|\approx\|\mathbf\Psi_{n-1}\vec q_n\|/(\vec q_n^H\mathbf\Psi_{n-1}\vec q_n)\propto 1/\|\vec q_n\|$ so tiny regressors trigger huge tap jumps.

[Drude et al.](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf) describe the frame-online recursion. Production implementations pair **causal variance flooring $\lambda_{\min}$** for Mechanism 2 with **energy gating and convex diagonal pullback** for Mechanism 1: when frame energy $e_n=|X_n|^2+\|\vec q_n\|_2^2$ drops below threshold $\tau_e$ (typically set $6$–$10\ \mathrm{dB}$ above the thermal noise floor), keep advancing the circular buffer, skip $1/\alpha$ inflation, hold $\vec g_n=\vec g_{n-1}$, and pull $\mathbf\Psi_n$ convexly toward target inverse $\delta^{-1}\mathbf I_D$:

$$\begin{aligned}
\vec g_n&=\vec g_{n-1}\quad(e_n<\tau_e),\\
\mathbf\Psi_n&=(1-\beta)\mathbf\Psi_{n-1}
  +\beta\delta^{-1}\mathbf I_D\quad(0\le\beta\le 1,\;e_n<\tau_e).
\end{aligned}\tag{7-21}$$

Here $\delta>0$ sets the silence pullback prior strength, distinct from continuous diagonal loading $\varepsilon$ in Eq. (7-18). Setting $\beta=0$ freezes the inverse; $0<\beta\le 1$ preserves Hermitian positive definiteness and moves the trace monotonically toward $D/\delta$. Returning to the $8\ \mathrm{s}$ silence test above, enabling Eq. (7-21) keeps the speech-return Kalman gain calm at $0.0101$ and the next-frame residual bounded at $0.49$, eliminating the pop entirely—though choosing $\delta$ too small still leaves a large inverse and must match the noise floor ([E07-20](#e07-20)).

Also count valid frames under stateless chunking: at an $8\ \mathrm{ms}$ hop and $32\ \mathrm{ms}$ unpadded window without cross-chunk carry, a chunk of length $T\ge 32\ \mathrm{ms}$ contains $1+\lfloor(T-32)/8\rfloor$ frames ($28$ frames on $0.25\ \mathrm{s}$; $247$ on $2\ \mathrm{s}$). Resetting history per chunk at $\Delta=3,K=10$ sacrifices $\Delta+K-1=12$ frames, leaving only $16$ valid frames on $0.25\ \mathrm{s}$—rank-deficient for $4$-mic $MK=40$; carry both STFT overlap and WPE history buffers seamlessly across chunks.

<a name="sec-7-5"></a>

### 7.5 Interfaces and Time Indexing in `nara_wpe`

#### Offline Axis Layout and Pinned Version

The standard open-source reference library is Paderborn University's **`nara_wpe`**. Because tensor layouts and online helpers can evolve across releases, we pin `nara-wpe==0.0.11`:

```bash
pip install nara-wpe==0.0.11
```

```python
from nara_wpe.wpe import wpe
Z = wpe(Y, taps=10, delay=3,   # taps=K (prediction order), delay=Delta (guard delay)
        iterations=3)          # offline alternating passes; even iterations=1 pools full-utterance stats
```

Complex STFT array `Y` uses trailing axes `(..., D, T)`. Note carefully that upstream docs use `D` for **microphone channel count** ($M$ here, *not* stacked dimension $MK$), `T` for frames, and leading axis `F` for bins. Calling `wpe()` pools statistics across the whole tensor as a purely offline routine.

#### Identically Named delay Parameters Do Not Guarantee Identical Timestamps

When moving prototypes to streaming, engineers often switch to `nara_wpe`'s stateful class `OnlineWPE.step_frame()`, passing single-frame `(F, M)` spectra while the object maintains inverse correlations, taps, and a ring buffer across calls. Keep one persistent instance across chunks; re-instantiating per chunk traps the filter in permanent cold start.

Watch for a subtle indexing offset when porting third-party code: in `nara-wpe 0.0.11`, offline `build_y_tilde()`, stateless `online_wpe_step()`, and stateful `OnlineWPE.step_frame()` all accept `delay` and `taps`, yet the same `delay=1` fetches historical timestamps differing by $1$–$2$ frames ($X_{n-1}$, $X_{n-2}$, and $X_{n-3}$) with different multichannel flattening orders.

Consequently, weights fitted offline cannot be copied directly into an online object. Before production integration, feed a monotone integer probe sequence (e.g., $[10,20,30,40]$) with unit single-tap weight $1$ to verify the exact lookback lag and channel ordering (slice comparisons and TensorFlow backend notes in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe)).

<a name="sec-7-6"></a>

### 7.6 Module Integration and Failure Boundaries

This section embeds WPE back into a real multi-microphone front-end and gathers five recurring failure boundaries and extensions. Because the topics span practical cascade rules through advanced joint optimization, use the quick guide below to pick your reading track:

| Subsection | Reading Track | Core Question Answered |
|---|---|---|
| Network Output Dictates Module Placement & Data/Model Mismatches | **Core Backbone (Read First)** | Why must the backbone run `AEC → WPE → BF → RES/NLP`? Where does DNN-WPE sit? When should WPE be bypassed? |
| Units of Late Spectral Variance | **Core Backbone (Read First)** | Why is power decay rate twice the amplitude decay rate in Polack's reverberation model? |
| Deep Dive on Precursor Routes (MINT / CR / Cepstrum & Fig. 54) | `[★★★ Specialized]` | What algebraic conditions govern exact room inversion, and why do near-common zeros blow up sensor noise? |
| Distributed Microphones & WPD Joint Convolutional Beamformer (Fig. 150) | `[★★ Advanced]` | How do wide-aperture arrays avoid erasing direct speech? When does WPD match cascaded WPE→MVDR? |

#### Network Output Dictates Module Placement

In full-duplex smart speakers, conferencing bars, and automotive arrays, dereverberation fits into the canonical backbone shown in [Chapter 10 §10.1 Fig. 22](10_engineering-practice.md#sec-10-1): **multi-mic capture $\to$ Linear AEC $\to$ MIMO-WPE $\to$ Beamforming $\to$ Residual Nonlinear Suppression (RES/NLP) + NS/AGC**, with Linear AEC passing residual-echo PSD and coherence side-chain metadata straight to RES/NLP. This ordering follows two linearity rules:

1. **Linear AEC precedes MIMO-WPE**: When playback echo exceeds far-field speech by $10$–$30\ \mathrm{dB}$, subtracting linear echo with the playback reference first prevents strong echo from biasing WPE's variance $\lambda_{nf}$ and predictor taps. Placing adaptive WPE first makes the effective echo path seen by downstream AEC time-varying, hurting tracking (only a fixed LTI prefilter can be absorbed into an echo path).
2. **Keep linear residuals ahead of multichannel WPE**: Frame-varying RES/NLP gains generally cause a mismatch with the original predictor taps. Channel-dependent processing can also alter spatial RTFs, so strong nonlinear suppression usually follows beamforming on the mono stream. A common nonzero complex gain $\gamma_n$ cancels in each defined channel ratio at the same time–frequency bin.

Write out the cross-frame mismatch of Rule 2 directly: let echo-free near-end reverberant speech after linear AEC obey $\vec Z_n=\vec E_n+\sum_{k=\Delta}^{\Delta+K-1}\mathbf G_k^H\vec Z_{n-k}$, where $\mathbf G_k\in\mathbb{C}^{M\times M}$ is the lag-$k$ subblock of Eq. (7-14). Applying a nonzero scalar gain to every channel of that frequency bin gives $\widetilde{\vec Z}_n=\gamma_n\vec Z_n$ and the following prediction relation:

$$\widetilde{\vec Z}_n=\gamma_n\vec E_n+
\sum_{k=\Delta}^{\Delta+K-1}\frac{\gamma_n}{\gamma_{n-k}}\,
\mathbf G_k^H\widetilde{\vec Z}_{n-k}.$$

The gain ratio at each lag generally changes with the frame, so reusing the original taps $\mathbf G_k^H$ makes the prediction inaccurate. For geometric gains $\gamma_n=a r^n$ with $a,r\ne0$, the ratio $r^k$ depends only on lag and can be absorbed into a different set of fixed taps.

When double-talk ends and $\gamma_n$ rebounds to $1$, historical slots still hold attenuated $\gamma_{n-k}\vec Z_{n-k}$, biasing $\mathbf G$ and leaking phantom tails across pauses. Testing all three cascade orders on the same six-frame exact rational benchmark—true taps $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$ with a far-end echo burst atop near-end reverberation; full derivation in [E07-21](#e07-21)—makes the ordering penalty unmistakable:

| Cascade Order | Estimated WPE Taps $\hat{\vec g}$ | Tail Residual Sum of Squares | Practical Consequence |
|---|---|---:|---|
| **Linear AEC → WPE (Canonical)** | $[1/2,\ 1/4]^\top$ (exact) | $0.0000$ | Linear echo cleared first; WPE strips reverb tails cleanly |
| Linear AEC → Pre-WPE NLP ($\gamma_2=0$) → WPE | $[8/17,\ 53/136]^\top$ | $0.0460$ | A single nonlinear gate breaks cross-frame linearity and leaks phantom tails |
| WPE → Linear AEC (Reversed) | $[47/246,\ 119/492]^\top$ | $1.9756$ | Strong echo hijacks WPE (>40× larger tail error) and distorts the echo path |

While joint ML AEC–dereverberation frameworks exist ([Togami & Kawaguchi, *IEEE/ACM TASLP*, 2014](https://doi.org/10.1109/TASLP.2014.2341918)), augmented dimension scales as $M(L_{\mathrm{aec}}+K_{\mathrm{wpe}})$, so embedded devices favor the decoupled backbone.

Neural integration follows the same linearity principle:

- Networks altering complex spectra or waveforms independently per channel risk breaking inter-mic phase and belong on the mono output after MIMO-WPE and beamforming;
- **DNN-WPE (neural-assisted power estimation)**: When a network predicts only a cross-channel shared real early-speech mask $m_{\mathrm{DNN}}(n,f)\in[0,1]$ or nonnegative power $\hat\lambda_{\mathrm{DNN}}(n,f)$ while keeping multichannel filtering in analytical Eq. (7-14), it embeds safely inside MIMO-WPE ([Kinoshita et al., Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)). Such networks are trained supervised on paired reverberant-to-early-speech spectrograms to estimate early-speech energy ratios per time–frequency bin without altering microphone phase:

    $$\hat\lambda_{nf}=\max\!\left\{\frac{1}{M}\sum_{m=1}^{M}
    \bigl|m_{\mathrm{DNN}}(n,f)\,X_m(n,f)\bigr|^2,\;
    \lambda_{\min}\right\}.\tag{7-22}$$

    Unlike classical WPE initialized from reverberant $|X_m|^2$, DNN-WPE assigns tiny variance to pause tails/noise and large variance to strong vowels in one shot—often letting a **single closed-form solve** of Eq. (7-14) replace multiple iterations while preserving exact inter-channel phase consistency;

- End-to-end multichannel complex networks can unify dereverberation and spatial filtering, provided cross-array generalization and future lookahead are verified before deployment.

#### Data and Model Mismatches: Harmonic Self-Cancellation and Inverse-Filter Noise Cost

WPE targets linearly predictable late reverberation rather than direct sound or early reflections. Four common mismatch regimes and remedies summarize as:

| Mismatch Scenario | Physical Mechanism & Consequence | Engineering Remedy |
|---|---|---|
| Valid frames $T_v$ close to $MK$ | High covariance variance; $\mathbf R$ singular or ill-conditioned | Lower $K$, raise relative loading $\alpha_{\mathrm{dl}}$, or use `design_lstsq`; raise $\alpha$ online |
| Low-$T_{60}$ room or high-DRR close-talk | Negligible late tail; harmonic self-cancellation outweighs gain | Check $T_{60}$/DRR and bypass-vs.-on ASR; bypass WPE in dry conditions |
| Heavy additive background noise | Standard WPE omits additive noise; noise biases $\mathbf G$ and $\lambda$ | Cascade with beamforming or noise-aware WPE; separate NR and WPE gains |
| Wide-aperture distributed microphones | Large time-of-flight gaps put far-mic direct speech inside near-mic history | Use channel-dependent delays aligned to source emission time ([Lohmann et al., ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10096992)) |

**Harmonic self-cancellation boundary**: WPE separates target speech from late reverberation by relying on nonstationarity and short-time decorrelation beyond guard delay $\Delta$.

Whenever a source contains long steady vowels, musical notes, or periodic tones (such as [§7.2 Fig. 20](#sec-7-2)'s harmonic syllables or Exercise [E07-13](#e07-13)'s $1\ \mathrm{kHz}$ sine wave), target coherence persists past $\Delta H$, causing blind linear prediction to attenuate the target itself. Practical defenses include widening $\Delta$, adding spatial diversity via MIMO channels, and bypassing WPE in near-field dry speech.

Beyond WPE's harmonic self-cancellation limit, what algebraic walls and noise penalties emerge if we instead revert to exact room inversion or blind channel identification? The optional deep dive below unpacks all three precursor routes and leads directly into Figure 54's noise-amplification trade-off.

#### Deep Dive on Precursor Routes: Exact MINT Inversion, CR Blind Identification, Cepstrum, and Spectral Variance [★★★ Specialized]

This specialized subsection unpacks the algebraic assumptions and failure modes of three classical precursors—MINT exact inversion, Cross-Relation blind identification, and cepstral/spectral-variance methods—concluding with Figure 54's noise-cost curves. First-time readers may skip directly to "Units of Late Spectral Variance" below and revisit this section later.

**1. Multiple-input/output INverse Theorem (MINT) and Sylvester Rank Boundaries**

The Multiple-input/output INverse Theorem (MINT) asks whether finite-length FIR filters can invert Room Impulse Responses (RIRs) *exactly* when those RIRs are known. For Z-transform and pole–zero prerequisites, see [Appendix C §18.2](18_appendix-advanced-math.md#sec-18-2) and Fig. 117(a). Writing $z^{-1}$ for a one-sample delay and $N_h$ for polynomial degree (tap length $N_h+1$, distinct from Chapter 8's $L_h$), channel $m$'s FIR transfer function is $H_m(z)=\sum_{\tau=0}^{N_h}h_m[\tau]z^{-\tau}$.

Why does single-microphone ($M=1$) direct inversion fail? Real-room $H_1(z)$ is generally non-minimum-phase with zeros outside the unit circle (Appendix C Fig. 117(a)). On a minimal two-tap path $H_1(z)=1-2z^{-1}$ (zero $z_0=2$ outside the unit circle), the time-domain room relation is $y[n]=x[n]-2x[n-1]$ (here $x[n]$ locally denotes the time-domain dry input and $y[n]$ the time-domain microphone output), with an echo twice as strong as direct sound. Attempting causal inversion $x[n]=y[n]+2x[n-1]$ doubles even a $0.001$ sensor error injected at sample $0$ at every step ($0.001\to 0.002\to 0.004\to\cdots$): it already exceeds $1000\times$ amplification in just $10$ steps ($2^{10}=1024$, pushing the error to $1.024$) and surges past $10^6\times$ after $20$ steps (absolute value exceeding $1000$); the Z-domain series shows the exact same divergence:

$$\frac{1}{H_1(z)}=\frac{1}{1-2z^{-1}}
=1+2z^{-1}+4z^{-2}+8z^{-3}+\cdots,$$

whose impulse response grows exponentially as $2^n\to\infty$, blowing up any causal single-channel inverse immediately.

MINT uses $M\ge 2$ microphones to **replace polynomial division with a linear combination of polynomials**. An integer GCD analogy makes the idea transparent: any two coprime integers (such as $3$ and $5$, with $\gcd(3,5)=1$) satisfy $3u_1+5u_2=1$ for integer weights ($u_1=2,u_2=-1$). Polynomial **Bézout's identity** works identically: whenever channels share no common zero, causal finite-length FIR filters $U_m(z)=\sum_{\tau=0}^{N_u}u_m[\tau]z^{-\tau}$ exist to recover a pure integer modeling delay $z^{-d_0}$ ($d_0\ge 0$):

$$\sum_{m=1}^M H_m(z)U_m(z)=z^{-d_0}.$$

Inspect the minimal two-tap matrix example ($M=2,N_h=1,N_u=0$): let $H_1(z)=1+a z^{-1}$, $H_2(z)=1+b z^{-1}$, and scalar weights $u_1,u_2$. Requiring $(1+a z^{-1})u_1+(1+b z^{-1})u_2=1+0\cdot z^{-1}$ equates constant and $z^{-1}$ terms into a $2\times 2$ system:

$$\begin{bmatrix}1 & 1\\ a & b\end{bmatrix}
\begin{bmatrix}u_1\\ u_2\end{bmatrix}
=\begin{bmatrix}1\\ 0\end{bmatrix},\qquad
\det\mathcal{H}=b-a.$$

Whenever $a\ne b$ (distinct zeros $z_1=-a\ne -b=z_2$), $\det\mathcal{H}=b-a\ne 0$ yields unique finite weights $u_1=-b/(a-b)$ and $u_2=a/(a-b)$—even if $|a|>1$ and $|b|>1$ (both channels non-minimum-phase!).

Plugging in concrete numbers exposes how sharply near-common zeros amplify errors. With opposite reflections ($a=0.5,b=-0.5$), weights are $u_1=u_2=0.5$ and independent sensor-noise variance drops to $0.5\sigma^2$. Shrink the gap to $0.01$ ($a=0.5,b=0.49$) and weights jump to $u_1=-0.49/0.01=-49$ and $u_2=0.50/0.01=50$: a $0.001$ tap error on path 1 is magnified $49\times$ into $-0.049$ residual reflection, while sensor-noise power explodes by $(-49)^2+50^2=4901\times$ ($\approx +36.9\ \mathrm{dB}$), burying the speech (regularized trade-off in Fig. 54 and [E07-16](#e07-16)).

To generalize to arbitrary degrees $N_h,N_u$, set delay variable $\zeta=z^{-1}$ (distinct from filter vector $\vec u$). Matching powers $\zeta^0,\dots,\zeta^{N_h+N_u}$ gives $\mathcal{H}\vec u=\vec e_{d_0}$ with generalized Sylvester matrix $\mathcal{H}\in\mathbb{R}^{(N_h+N_u+1)\times M(N_u+1)}$. Full row rank for arbitrary valid $d_0$ requires at least as many columns as rows:

$$\begin{aligned}
M(N_u+1)&\ge N_h+N_u+1\\
\iff N_u&\ge\left\lceil\frac{N_h-M+1}{M-1}\right\rceil.
\end{aligned}$$

For $M=2,N_h=2,N_u=1$ with $H_m(\zeta)=h_{m,0}+h_{m,1}\zeta+h_{m,2}\zeta^2$ and $U_m(\zeta)=u_{m,0}+u_{m,1}\zeta$, matching $\zeta^0,\dots,\zeta^3$ builds the explicit $4\times 4$ Sylvester matrix:

$$\mathcal{H}=\begin{bmatrix}
h_{1,0} & 0       & h_{2,0} & 0\\
h_{1,1} & h_{1,0} & h_{2,1} & h_{2,0}\\
h_{1,2} & h_{1,1} & h_{2,2} & h_{2,1}\\
0       & h_{1,2} & 0       & h_{2,2}
\end{bmatrix},\quad
\vec u=\begin{bmatrix}
u_{1,0}\\ u_{1,1}\\ u_{2,0}\\ u_{2,1}
\end{bmatrix}.$$

The left two columns hold shifted copies of $h_1$, and the right two hold shifted copies of $h_2$. Note that Exercises [E07-16](#e07-16)–[E07-17](#e07-17) use sparse two-tap paths $h_m[n]=\delta[n]+a_m\delta[n-L]$ ($L=512$, physical degree $N_h=512$), which in decimated variable $\zeta_L=z^{-L}$ reduce algebraically to the exact $N_h=1,N_u=0$ $2\times 2$ block above. After stripping shared leading propagation zeros $\zeta^d$, two rank regimes emerge in $\zeta=z^{-1}$:

- **Two-microphone case ($M=2,\;N_u=N_h-1$)**: By Bézout's identity, square $\mathcal{H}$ has full row rank if and only if $H_1(z)$ and $H_2(z)$ are **coprime** (no shared nonzero finite root $z_0$ where $H_1(z_0)=H_2(z_0)=0$) with leading and trailing taps not all zero;
- **Multi-microphone case ($M\ge 3$)**: The lower bound on $N_u$ is necessary and holds generically, yet coprimeness alone does **not** guarantee full row rank at that minimum order. At $M=3,N_h=2$ ($N_u=0$), paths $H_1(z)=1+z^{-1}+z^{-2}$, $H_2(z)=2+2z^{-1}+3z^{-2}$, and $H_3(z)=3+3z^{-1}+5z^{-2}$ are strictly coprime, yet $\mathcal{H}=\begin{bmatrix}1&2&3\\1&2&3\\1&3&5\end{bmatrix}$ has two identical rows (rank $2<3$). At $N_u=0$ the targets for delays zero and one have unequal first two entries and cannot be reached. Delay two has an exact solution: $\vec u=(-2,1,0)^\top$ gives $-2H_1(z)+H_2(z)=z^{-2}$. For a specified delay, check whether its unit vector belongs to the column space. Realizing every allowed delay requires full row rank ([Miyoshi and Kaneda, §§III–IV](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)).

Physically, complementary microphones rescue frequencies where one channel hits an acoustic null. Yet real rooms impose two severe limits: first, at $4\ \mathrm{kHz}$ the acoustic wavelength is only $c/f\approx 8.6\ \mathrm{cm}$, so a $2\ \mathrm{cm}$ head turn shifts path phase by nearly $90^\circ$ and invalidates pre-measured RIRs; second, **near-common zeros** inflate inverse weights as $|a-b|^{-1}$, amplifying independent sensor noise by hundreds or thousands of times (quantified immediately below in Figure 54).

**2. Cross-Relation (CR) Blind Identification and Its Twin in Stereo AEC**

Can we blindly identify the multichannel RIRs before feeding them to MINT? In a noiseless $M$-channel single-input multiple-output (SIMO) room with $x_m[n]=(h_m*s)[n]$, commutativity of linear convolution yields the pairwise **Cross-Relation (CR) identity** (Xu et al., *IEEE TSP*, 1995):

$$x_i[n]*h_j[n]-x_j[n]*h_i[n]=0\qquad(\forall\,1\le i<j\le M).$$

For $M=2$ microphones, writing linear convolution with $x_m[n]$ as Toeplitz convolution matrix $\mathbf X_m$ casts $x_2*h_1-x_1*h_2=0$ directly into a homogeneous block linear system:

$$\begin{bmatrix}\mathbf X_2 & -\mathbf X_1\end{bmatrix}
\begin{bmatrix}\vec h_1\\ \vec h_2\end{bmatrix}=\vec 0.$$

This is the exact algebraic twin of the stereo echo non-uniqueness identity $(g_2*x_1)[n]-(g_1*x_2)[n]=0$ in **[Chapter 6 §6.7.2 Multi-Reference and Stereo AEC Decorrelation](06_aec.md#sec-6-7-2)**: in stereo AEC, that nullspace prevents adaptive echo filters from converging uniquely, whereas blind SIMO identification exploits the exact same nullspace to recover room impulse responses.

Stacking all $\binom{M}{2}$ channel pairs at assumed order $L$ ($L+1$ taps per channel) yields the homogeneous block-Sylvester system $\mathbf X_{\mathrm{CR}}\vec h=\vec 0$, where $\vec h=[\vec h_1^\top,\dots,\vec h_M^\top]^\top\in\mathbb{R}^{M(L+1)}$. When $\{H_m(z)\}$ are coprime, $L=L_{\mathrm{true}}$, and $s[n]$ is persistently exciting, $\mathbf X_{\mathrm{CR}}$ has a unique 1-D right nullspace identifying all $M$ RIRs up to one global scalar.

In real rooms, "CR blind identification + MINT inversion" breaks down on three coupled fronts:

- **Additive background noise**: ambient noise lifts the zero singular value of $\mathbf X_{\mathrm{CR}}$ and rotates its trailing singular vector, rapidly inflating tap errors as SNR drops;
- **Near-common RIR zeros**: near-common roots spawn extra small singular values that destabilize CR identification first and then cause MINT to amplify sensor noise across those same roots;
- **Over-estimated channel order ($L>L_{\mathrm{true}}$)**: any shared factor $C(z)$ of degree $\le L-L_{\mathrm{true}}$ yields a valid solution $\tilde H_m(z)=C(z)H_m(z)$, inflating nullspace dimension to $L-L_{\mathrm{true}}+1$—and exponential room tails have no exact truncation order $L_{\mathrm{true}}$.

**3. Cepstral Liftering and Late Spectral-Variance Suppression**

**Cepstral liftering** maps log power spectra $\ln|X|^2$ (twice the real cepstrum of $\ln|X|$, guarded by a positive floor) via an inverse DFT onto a time-dimensioned *quefrency* axis.

Although ideal convolution $X=SH$ becomes additive $\ln|S|^2+\ln|H|^2$, short STFT windows violate binwise multiplication, pitch harmonics overlap early reflections, and taking magnitudes discards phase completely. Exact echo separation requires complex cepstra and fragile phase unwrapping; see [Oppenheim, Schafer & Stockham, 1968, §VI](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf) and Exercise [E07-14](#e07-14).

**Late spectral-variance suppression** abandons phase cancellation altogether, estimating late diffuse-reverb power $\sigma_r^2(\tau,f)$ from $T_{60}$ and DRR and applying real Wiener-like gains (Lebart, Boucher & Denbigh, 2001; [Habets, Gannot & Cohen, *IEEE SPL*, 2009, §II–V](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf); decay units below). It is lightweight, but real-only attenuation easily introduces musical noise when aggressive or leaves audible tails when conservative.

Contrasting these precursors highlights WPE's sweet spot: requiring neither exact RIR identification like MINT nor phase-blind real gains like spectral subtraction, WPE exploits speech nonstationarity in the complex STFT domain to estimate a stable delayed predictor that subtracts late reverberation coherently.

**Multichannel inverse-filter noise trade-off (Figure 54)**: Following Part 1's exact inverse-filtering (MINT) derivation, zero target distortion and complete echo cancellation remain possible in theory, yet hit another wall—**sensor-noise amplification near common zeros**.

On two sparse paths $h_1[n]=\delta[n]+a\delta[n-L]$ and $h_2[n]=\delta[n]+b\delta[n-L]$ with post-path noise variance $\sigma^2$ and direct constraint $u_1+u_2=1$, exact weights grow as $|a-b|^{-1}$ and noise gain $\|\vec u\|_2^2$ grows as $|a-b|^{-2}$. Under this direct-gain constraint, $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ minimizes total mean-square error from residual reflection and sensor noise. Other weights can improve on exact inversion: for the exercise parameters, $\varepsilon_{\mathrm{MINT}}=0,\;0.00005,\;0.0001$ gives total MSE of about $0.002451,\;0.000919,\;0.000817$, respectively (worked derivations and six WAVs in Exercises [E07-16](#e07-16)–[E07-17](#e07-17)).

![Figure 54: Inverse filtering and sensor-noise trade-off for two known sparse paths](../figures_en/fig54_mint_noise_tradeoff.png)

Figure 54 makes this reflection-versus-noise trade-off visible across three panels:

- **Figure 54(a)** plots noise variance gain $\|\vec u\|_2^2$ against $|a-b|$ on log–log axes: moving leftward toward a common zero ($|a-b|\to 0$), exact inversion ($\varepsilon_{\mathrm{MINT}}=0$, blue solid) spikes as $|a-b|^{-2}$ (reaching $4901\times$ at $|a-b|=0.01$), while constrained regularized inversion ($\varepsilon_{\mathrm{MINT}}=10^{-4}$, orange dashed) caps the gain at $545\times$;
- **Figure 54(b)** plots residual reflection $|r|=|au_1+bu_2|$: exact inversion holds $0$, while regularized inversion accepts $|r|=0.33$ at $|a-b|=0.01$ to suppress sensor noise;
- **Figure 54(c)** compares population analytical MSE against 16-bit quantized PCM MSE across the three configurations of Exercise [E07-17](#e07-17): at $|a-b|=0.01$, regularization cuts total MSE by two-thirds, illustrating why controlling ill-conditioned amplification beats chasing an exact inverse.

#### Distributed Microphones: Compare Source Emission Instants Before Selecting Prediction Delays [★★ Advanced]

Returning to row 4 of the mismatch table above: on wide-aperture distributed arrays, even after clock synchronization, sampling-rate offset (SRO), jitter, and packet loss need dedicated handling ([Chapter 13 §13.15](13_distributed-enhancement.md#sec-13-15)). Let us first derive channel-dependent prediction delays under synchronized clocks (this subsection, Figure 70, and Exercise [E07-19](#e07-19) locally label capture frames by $t$ to distinguish them from waveform sample index $n$).

Across a $5$–$10\ \mathrm{cm}$ compact array, acoustic transit takes $<0.3\ \mathrm{ms}\ll 8\ \mathrm{ms}$ hop, so every microphone sees virtually the same source instant at frame $t$. Across table-linked or room-scale distributed nodes separated by meters, propagation times differ by tens of milliseconds—**synchronized capture clocks do not imply aligned source emission instants**, and a near mic's "past frames" can hold the exact direct speech arriving now at a distant reference mic.

**Minimal integer-frame propagation model**: Omitting window overlap, reflections, and noise, denote the source frame sequence by $s[t]$ ($t<0$ zero; square brackets denote discrete frames here, distinct from waveform samples $x[n]$ in [E07-13](#e07-13)) and microphone $m$'s integer propagation delay by $d_m\ge 0$ (larger $d_m$ means farther from the talker). Fixing reference channel $\mathrm{ref}$, reference source instant $i_{\mathrm{ref}}(t)$ and channel $m$'s newest history instant $i_m^{\mathrm{hist}}(t)$ read:

$$\begin{aligned}
X_m[t]&=s[t-d_m],\\
i_{\mathrm{ref}}(t)&=t-d_{\mathrm{ref}},\\
i_m^{\mathrm{hist}}(t)&=t-\Delta_m-d_m.
\end{aligned}\tag{7-23}$$

Keep both delays distinct: $d_m$ is physical acoustic propagation delay, whereas $\Delta_m$ is the algorithmic buffer lookback on channel $m$.

**Solving for channel-specific guard delays**: Subtracting $i_m^{\mathrm{hist}}(t)$ from $i_{\mathrm{ref}}(t)$ gives true source-emission lag $b_m$. Enforcing a uniform source-time guard $b_m=\Delta_0$ across all channels yields:

$$\begin{aligned}
b_m&=\Delta_m+d_m-d_{\mathrm{ref}},\\
\Delta_m&=\Delta_0+d_{\mathrm{ref}}-d_m.
\end{aligned}\tag{7-24}$$

Plug in concrete numbers: far reference mic $d_{\mathrm{ref}}=3$, near auxiliary mic $d_m=0$, desired source guard $\Delta_0=3$. Equation (7-24) sets $\Delta_m=3+3-0=6$ on the near mic. Using compact-array $\Delta_m=3$ everywhere collapses source separation to $b_m=0$—the near mic's "$3$-frame-old history" holds $s[t-3]$, the exact direct speech arriving at the reference mic, wiping out target speech (visualized in [§7.8 Fig. 70](#sec-7-8) and verified in [E07-19](#e07-19)).

**Causality and valid-frame bounds**: If an auxiliary mic sits much farther away than the reference ($d_m>d_{\mathrm{ref}}+\Delta_0$), Eq. (7-24) produces $\Delta_m<0$, demanding non-causal future frames—fix this by increasing $\Delta_0$, choosing a farther reference mic, or dropping that node. When all $\Delta_m\ge 0$ with $K$ taps per channel, first valid frame $t_{\min}$ and valid count $T_v$ over length $T$ are:

$$\begin{aligned}
t_{\min}&=\max_m(\Delta_m+K-1),\\
T_v&=\max(0,T-t_{\min}).
\end{aligned}\tag{7-25}$$

When comparing [Lohmann et al. (2023, §2–4 Eqs. (4), (16)–(25))](https://arxiv.org/pdf/2301.07649v1), note sign conventions: their $\tau_m^{\mathrm{int}}=\tau+\delta_m^{\mathrm{frame}}$ uses $\delta_m^{\mathrm{frame}}$ matching $d_{\mathrm{ref}}-d_m$, extended to fractional delays and cross-band FIR filtering.

#### Units of Late Spectral Variance: Power Decay Is Not Amplitude Decay

Keep two distinct spectral variances and the $2\times$ dB factor between amplitude and power clear: WPE's $\lambda_{nf}$ models **early target-speech power**, whereas $\sigma_r^2(\tau,f)$ in the spectral-variance suppression route above models **late diffuse-reverberation power**.

Why does late reverberation decay along a smooth exponential envelope? **Polack's statistical RIR model (1988)** gives a direct physical picture: once direct sound and a handful of early wall bounces pass, acoustic waves scatter thousands of times across walls, ceilings, and furniture until arrival directions and phases randomize completely, behaving like **stationary white noise wrapped in a decaying exponential envelope**—$h(t)=b(t)e^{-\gamma_{\mathrm d} t}\mathbf 1_{t\ge 0}$, where $b(t)$ is white noise and $\mathbf 1_{t\ge 0}$ is the causal indicator ($1$ for $t\ge 0$, $0$ for $t<0$). Continuous amplitude damping rate is $\gamma_{\mathrm d}=3\ln(10)/T_{60}$ ($\mathrm{s}^{-1}$; per-sample $\gamma_{\mathrm d,s}=3\ln(10)/(T_{60}f_s)$), kept distinct from online RLS forgetting factor $\alpha$.

Over free-decay elapsed time $\tau$ ($\mathrm{s}$) after source cutoff, a $60\ \mathrm{dB}$ drop shrinks **amplitude $A_r$ to one thousandth ($10^{-60/20}=10^{-3}$)** and **power variance $\sigma_r^2\propto A_r^2$ to one millionth ($10^{-60/10}=10^{-6}$)**, so the power decay rate $2\gamma_{\mathrm d}$ is exactly twice the amplitude decay rate $\gamma_{\mathrm d}$:

$$\begin{aligned}
\frac{A_r(\tau,f)}{A_r(0,f)}
&=e^{-\gamma_{\mathrm d}(f)\tau}=10^{-3\tau/T_{60}(f)},\\
\frac{\sigma_r^2(\tau,f)}{\sigma_r^2(0,f)}
&=e^{-2\gamma_{\mathrm d}(f)\tau}=10^{-6\tau/T_{60}(f)}.
\end{aligned}\tag{7-26}$$

Both $\tau$ and $T_{60}(f)$ use seconds; applying $20\log_{10}$ to line 1 or $10\log_{10}$ to line 2 gives identical $-60\tau/T_{60}(f)\ \mathrm{dB}$.

Discretizing onto STFT frame hop $H$ seconds ($H=H_s/f_s$) gives per-frame power decay factor $\rho(f)$ and dB step:

$$\begin{aligned}
\rho(f)&=e^{-2\gamma_{\mathrm d}(f)H}=10^{-6H/T_{60}(f)},\\
\sigma_r^2(\tau+H,f)&=\rho(f)\sigma_r^2(\tau,f),\\
10\log_{10}\rho(f)&=-60H/T_{60}(f).
\end{aligned}\tag{7-27}$$

During continuous speech, because $0<\rho(f)<1$ satisfies the geometric series $\sum_{k=0}^{\infty}\rho(f)^k=\frac{1}{1-\rho(f)}$, the unit-energy discrete Polack model writes total reverberant power at frame $n$ as $\sigma_x^2(n,f)=(1-\rho(f))\sum_{k=0}^{\infty}\rho(f)^k\sigma_s^2(n-k,f)$, driven by **dry source PSD** $\sigma_s^2(n,f)$.

Let $T_e$ mark the start of the late component. Include discrete lags whose time satisfies $kH\ge T_e$, so the first late frame is $N_e=\lceil T_e/H\rceil$. With $T_e=50\ \mathrm{ms}$ and $H=8\ \mathrm{ms}$, lag $6$ is only $48\ \mathrm{ms}$. The late sum starts at lag $7$, or $56\ \mathrm{ms}$.

Split the leading term $k=N_e$ from the late sum $\sigma_r^2(n,f)=(1-\rho)\sum_{k=N_e}^{\infty}\rho^k\sigma_s^2(n-k,f)$, then shift the remaining index to $j=k-1$ so that $n-k=(n-1)-j$:

$$\begin{aligned}
\sigma_r^2(n,f)
&=(1-\rho)\,\rho^{N_e}\,\sigma_s^2(n-N_e,f)\\
&\quad+\rho\,(1-\rho)\sum_{j=N_e}^{\infty}
  \rho^j\sigma_s^2(n-1-j,f).
\end{aligned}$$

Recognizing the trailing sum as $\sigma_r^2(n-1,f)$ yields the **source-driven** first-order recursion and single-channel Wiener gain:

$$\begin{aligned}
\sigma_r^2(n,f)&=\rho(f)\,\sigma_r^2(n-1,f)\\
&\quad+\bigl(1-\rho(f)\bigr)\,\rho(f)^{N_e}\,
  \sigma_s^2(n-N_e,f),\\
G_{\mathrm{Wiener}}(n,f)&=\max\!\left\{
  1-\frac{\hat\sigma_r^2(n,f)}{|X(n,f)|^2},\;
  G_{\min}\right\}.
\end{aligned}\tag{7-28}$$

When the delayed dry speech input stops ($\sigma_s^2(n-N_e,f)=0$), the first line of Eq. (7-28) reduces to the free decay in Eq. (7-27). Substituting reverberant observation power $|X(n-N_e,f)|^2$ for dry speech power feeds an already-tailed signal through the same exponential pole a second time: at a fixed frequency with zero initial states, cascading the discrete Polack model and Eq. (7-28) from frame $N_e$ onward ($m=n-N_e\ge 0$) convolves two decaying exponentials via $\sum_{j=0}^{m}\rho^j\rho^{m-j}=\sum_{j=0}^{m}\rho^m=(m+1)\rho^m$, yielding unit impulse response $(1-\rho)^2\rho^{N_e}(m+1)\rho^m$ whose extra $(m+1)$ factor lengthens the tail while still tending to zero for $0<\rho<1$.

In observation-driven estimators, Lebart et al. (2001) scale delayed smoothed PSD directly as $\hat\sigma_r^2(n,f)=e^{-2\gamma_{\mathrm d}(f)T_e}\hat\sigma_x^2(n-N_e,f)$, while [Habets, Gannot & Cohen (*IEEE SPL*, 2009, §III Eqs. (10)–(15))](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf) add a DRR-dependent factor $\kappa$ separating direct and diffuse energy. Per-frame power vs. amplitude decay calculations appear in [E07-18](#e07-18) (Schroeder $T_{20}$ fitting in Appendix B [E17-12](17_appendix-guide.md#e17-12)).

#### WPD Places Historical and Spatial Constraints Inside a Single Objective [★★ Advanced]

**Intuition and joint objective**: Since MIMO-WPE and MVDR/MPDR beamforming pair tightly, can we place **current-frame spatial steering** and **historical tail cancellation** inside one constrained optimization? Weighted Power minimization Distortionless response (WPD; [Nakatani & Kinoshita, 2019](https://doi.org/10.1109/LSP.2019.2911179)) does exactly this. Recall from [Chapter 5 §5.4](05_beamforming.md#sec-5-4) that with an exact target steering vector, MPDR (using total target-present covariance) yields the exact same optimal beamformer as MVDR (using noise-only covariance), so we write weighted MPDR below to match the total-covariance formulation.

<a id="fig-150"></a>![Figure 150: Joint dereverberation and beamforming: cascaded WPE to MVDR vs. single-step joint WPD](../figures_en/fig150_wpe_mvdr_vs_wpd.png)

Inspect Figure 150 first to compare both architectures and their empirical trade-offs (the figure labels bin–frame indices as $(k,\ell)$, corresponding to $(f,n)$ in this chapter, and uses `WPE→MVDR` as shorthand for the cascaded baseline that corresponds to `WPE→weighted MPDR` under the shared target-present total covariance $\bar{\mathbf R}$ proved below):

- **Figure 150(a) (Two-stage cascade vs. single-step joint optimization)**: Option 1 estimates $\mathbf G$ via blind MIMO-WPE before handing residuals to spatial beamforming, leaving Stage 1 blind to the target steering vector and directional interference structure. Option 2 stacks the current frame with $K$ delayed frames into an $M(K+1)$-dimensional spatio-temporal vector and solves one reweighted distortionless filter for simultaneous spatial nulling and late-tail cancellation. Keep the exact equivalence boundary sharp: in a **single step without mismatched loading**, WPD built from target-present total spatio-temporal covariance $\bar{\mathbf R}$ is algebraically identical to MIMO-WPE cascaded into **weighted MPDR** (also using total covariance; proved via Schur complement immediately below); across **multiple alternating iterations**, updating the shared time-varying variance $\lambda_n$ from WPD's single-channel beamformed output reduces interference contamination in the variance estimate, explaining why WPD pulls ahead of blind cascades in multi-iteration noisy scenes;
- **Figure 150(b) (4-mic reverberant + noisy gain comparison)**: The bars compare dereverberation gain ($\Delta\mathrm{SRR}$), denoising gain ($\Delta\mathrm{SNR}$), and combined $\Delta\mathrm{SINRR}$. Standalone WPE improves $\Delta\mathrm{SRR}$ while leaving additive spatial noise largely untouched; adding spatial beamforming lifts all three metrics together. Because WPD expands the unknown vector to dimension $M(K+1)$, its net edge over cascaded WPE→MVDR on finite samples depends on sample support and diagonal-loading match—the exact algebraic boundary derived below.

Stack current $M$-channel vector $\vec x_n$ ($\vec X_n$ of Eq. (7-14), lowercase to match Chapter 5's $\vec w^H\vec x_n$) atop delayed history $\vec q_n$ into $(M+MK)\times 1$ vector $\bar{\vec x}_n=[\vec x_n^\top,\vec q_n^\top]^\top$.

Zero-pad target steering vector $\vec v\in\mathbb{C}^{M\times 1}$ into $\bar{\vec v}=[\vec v^\top,\vec 0^\top]^\top$ so unity gain applies only on the current target direction while history taps stay unconstrained. With $\bar{\mathbf R}=\sum_n\bar{\vec x}_n\bar{\vec x}_n^H/\lambda_n$, WPD solves:

$$\begin{aligned}
&\min_{\bar{\vec w}}\ \bar{\vec w}^H\bar{\mathbf R}\bar{\vec w},\\
&\text{s.t.}\quad\bar{\vec w}^H\bar{\vec v}=1.
\end{aligned}\tag{7-29}$$

Equation (7-29) shares the exact structure of MVDR ([Chapter 5 §5.4](05_beamforming.md#sec-5-4)). For Hermitian positive definite $\bar{\mathbf R}$ and $\vec v\ne\vec 0$, Lagrangian stationarity $\bar{\mathbf R}\bar{\vec w}=\eta\bar{\vec v}$ plus $\bar{\vec w}^H\bar{\vec v}=1$ ($\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}>0$) gives the closed-form WPD convolutional beamformer:

$$\begin{aligned}
\bar{\vec w}_{\mathrm{WPD}}
&=\frac{\bar{\mathbf R}^{-1}\bar{\vec v}}
  {\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}}.
\end{aligned}\tag{7-30}$$

**4-D degenerate hand check**: Take $2$ mics and $1$ history block with $\vec v=[1,1]^\top$ and $\bar{\vec v}=[1,1,0,0]^\top$. Under zero cross-frame correlation $\bar{\mathbf R}=\operatorname{diag}(2,1,4,4)$, we get $\bar{\mathbf R}^{-1}\bar{\vec v}=[0.5,1,0,0]^\top$, denominator $1.5$, and $\bar{\vec w}_{\mathrm{WPD}}=[1/3,\ 2/3,\ 0,\ 0]^\top$: history taps vanish automatically and WPD reduces to spatial **weighted MPDR**.

**Block elimination and Schur-complement equivalence**: When cross-frame correlation is nonzero, when do history taps activate, and why does single-step WPD equal "MIMO-WPE cascaded into weighted MPDR"? Partition $\bar{\mathbf R}$ and $\bar{\vec w}$ explicitly into current ($M$-D) and history ($D=MK$-D) blocks (see [Appendix C §18.3.2 Eq. (18-5)](18_appendix-advanced-math.md#sec-18-3-2) for block elimination and Schur complements):

$$\bar{\mathbf R}=\begin{bmatrix}
\mathbf A&\mathbf B\\
\mathbf B^H&\mathbf C
\end{bmatrix},\qquad
\bar{\vec w}=\begin{bmatrix}
\vec w\\
\vec h
\end{bmatrix},\qquad
y_n=\vec w^H\vec x_n+\vec h^H\vec q_n.$$

Match each block directly to Eq. (7-14) (here $\mathbf C$ is a local block shorthand for history autocorrelation $\mathbf R$, distinct from the spatial shape matrix in §7.3): $\mathbf A=\sum_n\vec x_n\vec x_n^H/\lambda_n\in\mathbb{C}^{M\times M}$ is current weighted covariance, $\mathbf C=\sum_n\vec q_n\vec q_n^H/\lambda_n=\mathbf R\in\mathbb{C}^{D\times D}$ is Eq. (7-14)'s history autocorrelation matrix, and $\mathbf B^H=\sum_n\vec q_n\vec x_n^H/\lambda_n=\mathbf P\in\mathbb{C}^{D\times M}$ is Eq. (7-14)'s cross-correlation matrix.

Because $\bar{\mathbf R}\succ\mathbf 0$, both $\mathbf C$ and the Schur complement $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$ are strictly positive definite. Writing Lagrangian stationarity $\bar{\mathbf R}\bar{\vec w}=\eta\bar{\vec v}$ ($\bar{\vec v}=[\vec v^\top,\vec 0^\top]^\top$) in two block rows yields:

$$\begin{aligned}
\mathbf A\vec w+\mathbf B\vec h&=\eta\vec v,\\
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0.
\end{aligned}$$

Because history taps carry no distortionless constraint, the lower block equals zero and solves directly to $\vec h=-\mathbf C^{-1}\mathbf B^H\vec w=-\mathbf G\vec w$, where $\mathbf G=\mathbf C^{-1}\mathbf B^H=\mathbf R^{-1}\mathbf P$ is verbatim the MIMO-WPE predictor of Eq. (7-14). The matrix square completion below mirrors elementary scalar completing the square, $aw^2+2bwh+ch^2=(a-b^2/c)w^2+c(h+\frac{b}{c}w)^2$: gather all $\vec h$ terms into one nonnegative quadratic form, leaving Schur complement $\mathbf S$ on $\vec w$. Setting $\vec u=\vec h+\mathbf G\vec w=\vec h+\mathbf C^{-1}\mathbf B^H\vec w$, subtracting and adding $\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w$ completes the square:

$$\begin{aligned}
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf A\vec w+\vec w^H\mathbf B\vec h
  +\vec h^H\mathbf B^H\vec w+\vec h^H\mathbf C\vec h\\
&=\vec w^H\bigl(\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H\bigr)\vec w\\
&\quad+\bigl(\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w
  +\vec w^H\mathbf B\vec h+\vec h^H\mathbf B^H\vec w+\vec h^H\mathbf C\vec h\bigr)\\
&=\vec w^H\bigl(\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H\bigr)\vec w\\
&\quad+\bigl(\vec h+\mathbf C^{-1}\mathbf B^H\vec w\bigr)^H
  \mathbf C\bigl(\vec h+\mathbf C^{-1}\mathbf B^H\vec w\bigr).
\end{aligned}$$

Since $\mathbf C\succ\mathbf 0$, the second term is nonnegative and vanishes uniquely at $\vec u=\vec 0\iff\vec h=-\mathbf G\vec w$, reducing constrained minimization to $\min_{\vec w^H\vec v=1}\vec w^H\mathbf S\vec w$. For the final substitution, conjugating $\vec h_\star=-\mathbf G\vec w_\star$ gives $\vec h_\star^H=-\vec w_\star^H\mathbf G^H$, so $y_n=\vec w_\star^H\vec x_n+\vec h_\star^H\vec q_n=\vec w_\star^H\vec x_n-\vec w_\star^H\mathbf G^H\vec q_n=\vec w_\star^H(\vec x_n-\mathbf G^H\vec q_n)$. Summarizing the three-step block elimination:

$$\begin{aligned}
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0
  \implies \vec h=-\mathbf C^{-1}\mathbf B^H\vec w=-\mathbf G\vec w,\\
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf S\vec w+\vec u^H\mathbf C\vec u,
  \qquad \mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H,\\
\vec w_\star&=\frac{\mathbf S^{-1}\vec v}{\vec v^H\mathbf S^{-1}\vec v},\qquad
\vec h_\star=-\mathbf G\vec w_\star,\qquad
y_n=\vec w_\star^H(\vec x_n-\mathbf G^H\vec q_n).
\end{aligned}\tag{7-31}$$

Why is the Schur complement $\mathbf S$ identically the weighted covariance of MIMO-WPE residual $\vec z_n=\vec x_n-\mathbf G^H\vec q_n$? Expanding and substituting $\mathbf C\mathbf G=\mathbf B^H$ (and $\mathbf G^H\mathbf C=\mathbf B$) proves it in two lines:

$$\begin{aligned}
\sum_n\frac{\vec z_n\vec z_n^H}{\lambda_n}
&=\mathbf A-\mathbf B\mathbf G-\mathbf G^H\mathbf B^H
  +\mathbf G^H\mathbf C\mathbf G\\
&=\mathbf A-\mathbf B\mathbf G
  =\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H=\mathbf S.
\end{aligned}$$

Read three direct consequences from Eq. (7-31) (numerical checks in [E07-05](#e07-05) and [E07-07](#e07-07); [Boeddeker et al., ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9054393); [Nakatani & Kinoshita, EUSIPCO 2019](https://doi.org/10.23919/EUSIPCO.2019.8902753)):

- **Activation condition for history taps**: Line 1 ($\vec h=-\mathbf C^{-1}\mathbf B^H\vec w$) shows that even when $\mathbf B\ne\mathbf 0$, history taps remain zero whenever $\mathbf B^H\vec w=\vec 0$. For $\mathbf A=2\mathbf I_2,\mathbf C=\mathbf I_2$, skew-symmetric $\mathbf B$ with rows $[1/2,0]$ and $[-1/2,0]$, and $\vec v=[1,1]^\top$, spatial beam $\vec w=[1/2,1/2]^\top$ cancels anti-symmetric historical interference spatially so $\vec h=\vec 0$.
- **Single-step equivalence vs. multi-iteration divergence**: Under shared positive weights $1/\lambda_n$, identical valid frames, and **zero mismatched loading**, one WPD step equals running MIMO-WPE ($\vec z_n=\vec x_n-\mathbf G^H\vec q_n$, whose weighted covariance equals $\mathbf S$) followed by weighted MPDR. Over **multiple iterations**, however, WPD updates variance from the beamformed single-channel output $\hat\lambda_n^{\mathrm{WPD}}=\max\{|y_n|^2,\lambda_{\min}\}$, where spatial nulls have already suppressed competing talkers—avoiding the interferer contamination of multichannel average $\frac{1}{M}\|\vec E_n\|_2^2$.
- **Two failure boundaries (independent loading and harmonic self-cancellation)**: First, single-step equivalence breaks under independent stage loading: loading joint $\bar{\mathbf R}+\varepsilon\mathbf I$ produces Schur complement $\mathbf R_z+\varepsilon\mathbf I+\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$, so loading WPE and MPDR separately omits $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$ and shifts the weights (Exercise [E07-12](#e07-12)). Second, Eq. (7-29) constrains only current $\vec v$, so an overly short guard delay still lets $\vec h$ cancel predictable target harmonics.

For online tracking of time-varying rooms and dynamic interferers, [Dietzen, Doclo, Moonen & van Waterschoot (*IEEE/ACM TASLP*, 2020)](https://doi.org/10.1109/TASLP.2020.2966869) introduced the **Integrated Sidelobe Cancellation and Linear Prediction Kalman Filter (ISCLP-KF)**, embedding a Generalized Sidelobe Canceler (GSC; [Chapter 5 §5.6](05_beamforming.md#sec-5-6)) and Multi-Channel Linear Prediction (MCLP) inside one augmented Kalman filter (unrelated to acoustic echo cancellation).

<a name="sec-7-7"></a>

### 7.7 Executable Teaching Baselines and Reproduction Experiments

#### Teaching Implementation and Diagnostic Probes

Our [Chapter 7 offline WPE core module](../codes/chapters/ch07/core/dereverberation.py) provides pure-NumPy mono and multichannel WPE in `offline_wpe()`. Accepting `(F, T)` or `(F, M, T)` complex STFT tensors and returning matching shapes, it implements guard delay $\Delta$, lag-major multichannel stacking, spherical shared power updates, relative loading, and conjugated prediction.

Each bin scales losslessly by peak magnitude before solving and restores scale at output, safely bypassing `taps=0`, zero iterations, insufficient frames, and silent zero bins. Parameter `power_context` sets the variance smoothing radius (`0` for instantaneous; `2` for centered $5$-frame averaging as in Figure 20), and `return_diagnostics=True` reports solver mode (`normal` vs. `design_lstsq`), numerical rank, condition number, and fallback counts.

Alongside the real speech clinic in [§7.1 (Group G06)](#sec-7-1), the sparse-echo clips below and the exercise sets in E07-17 and E07-19 are deterministic synthetic benchmarks exported at shared gain to isolate individual physical mechanisms. Reproduce or verify them read-only via `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments`, `.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check`, and `.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check`; full manifests and source walkthroughs live in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe) and [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#101-offline-wpe-on-sparse-echoes-and-predictable-target-counterexample-main-manifest-7-wavs-e07-01e07-03-e07-13).

Listen directly to three $2.25\ \mathrm{s}$, $16\ \mathrm{kHz}$ mono sparse-echo synthetic comparison clips (lower volume before playback; metadata in the [main audio manifest](../codes/chapters/ch00/audio/MANIFEST.json)):

- [Dry anechoic reference](../codes/chapters/ch07/audio/wpe_dry.wav)
- [Observation with sparse echo tail](../codes/chapters/ch07/audio/wpe_reverberant.wav)
- [Offline WPE output](../codes/chapters/ch07/audio/wpe_output.wav)

#### Small Residual Power Does Not Mean Target Speech Was Preserved

When debugging WPE, do not equate tiny residual energy with healthy dereverberation. Consider a minimal counterexample: feed six constant mono frames $1+0\mathrm{j}$ at one bin into $K=2$, $\Delta=1$, $1$ iteration, and zero loading.

All four valid frames $n=2,3,4,5$ share regressor $[1,1]^\top$, forming rank-$1$ $\mathbf R=4\begin{bmatrix}1&1\\1&1\end{bmatrix}$ and $\vec r=[4,4]^\top$. Minimum-norm $\vec g=[1/2,1/2]^\top$ predicts $1$ on all four frames and drives residuals to zero ($\approx 10^{-16}$ in double precision), leaving only the first two unpredicted frames—zero reverberation was present, yet the steady target vanished completely.

Run the Chapters 6–9 baseline suite via `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`.

Source entry points, tensor axis conventions, and pre-porting checks for production open-source implementations—including `nara-wpe` batch/online APIs, ESPnet `DNN-WPE`/WPD, and GPU-accelerated WPE—are cataloged in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe). Scripts verifying double-precision offline parity, frame-online state persistence, and zero-lookahead future-perturbation causality against pinned `nara-wpe 0.0.11` are documented in the [Source Reproduction Manual](../codes/chapters/ch00/research_en/04_source_reproduction.md) and the [upstream source lock table](../codes/chapters/ch00/SOURCES.lock.json).

<a name="sec-7-8"></a>

### 7.8 Parameter Conversion for Guard Delay and Prediction Order

#### Frame Timestamps, Window Support, and Algorithmic Latency

Tuning starts by converting dimensionless frame counts $\Delta,K$ into milliseconds (ms). With STFT hop $H\ \mathrm{ms}$, the **frame-onset offset** between newest predictor frame $n-\Delta$ and current frame $n$ is $\Delta H$; across $K$ taps from $n-\Delta$ down to $n-(\Delta+K-1)$, the oldest onset lags by $(\Delta+K-1)H$ (the $-1$ accounts for tap $1$ at $n-\Delta$).

Figure 20 uses $16\ \mathrm{kHz}$ samples, a $512$-sample ($32\ \mathrm{ms}$) window and a $128$-sample ($8\ \mathrm{ms}$) hop. With $\Delta=6$ and $K=10$, the prediction reads frames $n-6$ through $n-15$, whose windows start $48$–$120\ \mathrm{ms}$ before the current window. These are frame-onset lags. Use Figure 20's component-level measures and voiced segments to check how much of the target remains.

Keep two often-confused timing concepts separate:

1. **Frame-onset spacing is not an overlap-free waveform gap**: As §7.1 Figure 23(b) showed, a $32\ \mathrm{ms}$ window with an $8\ \mathrm{ms}$ hop still overlaps by $8\ \mathrm{ms}$ at $\Delta=3$ ($24\ \mathrm{ms}$ onset spacing) and only clears overlap at $\Delta=4$ ($32\ \mathrm{ms}$); even beyond $\Delta=4$, sustained vowels remain correlated over tens of milliseconds.
2. **Historical lookback adds zero future algorithmic latency**: Caching $120\ \mathrm{ms}$ of past frames uses a small amount of SRAM for audio that has already arrived—**requiring zero future wait**. Streaming latency is determined by STFT frame gathering, overlap-add synthesis, sliding-block lookahead, or neural future context; batch utterance wait should not be reported as $\Delta H$.

On wide-aperture distributed arrays, guard delays $\Delta_m$ must also align source emission instants using each channel's propagation delay $d_m$ (§7.6 Eq. (7-24)). Figure 70 verifies this timing boundary across three panels from discrete indices to decoded waveforms (complete derivations and audio in [E07-19](#e07-19)):

![Figure 70: Source-time alignment of guard delays and target-erasure verification](../figures_en/fig70_prediction_delays.png)

Walk through all three panels of Figure 70:

- **Figure 70(a) (Discrete source-time alignment)**: With far reference mic $d_{\mathrm{ref}}=3$ and near auxiliary mic $d_m=0$, uniform $\Delta_m=3$ aligns auxiliary history with the reference target at capture frame $t=7$ (same source instant); compensated $\Delta_m=6$ shifts history back to $s[t-6]$, restoring a clean $3$-step separation.
- **Figure 70(b) (Shared capture timeline)**: Over one $96\ \mathrm{ms}$ period, uniform history (dashed) overlaps the reference pulses (blue solid) sample for sample, whereas compensated history (green dash-dot) sits $48\ \mathrm{ms}$ behind the source ($+24\ \mathrm{ms}$ relative to the reference), separating pulse supports cleanly.
- **Figure 70(c) (Target erasure check)**: Under single-tap fitting, uniform delay yields $g=1$ and zero residual—actually $100\%$ target erasure ($\mathrm{NMSE}=1.00$); compensated delay yields $g=0$ and preserves the target intact ($\mathrm{NMSE}=0.00$).

#### Selecting Parameters by Target Distortion and Available Data

On new array hardware, tune **from safety floor to performance ceiling**: fix a moderate $K$ first and sweep $\Delta$ upward on close-talk and low-reverb clips until early-speech distortion and ASR substitutions stay within budget. Next sweep $K$ against typical utterance lengths and DSP limits while tracking condition numbers, tail decay, and WER, rather than scaling $K$ from $T_{60}$ alone.

Because real rooms exhibit **long low-frequency $T_{60}(f)$ and short high-frequency $T_{60}(f)$** (porous materials and air absorb $>4\ \mathrm{kHz}$ rapidly while $<1$–$2\ \mathrm{kHz}$ modes linger), bin-independent MIMO-WPE naturally supports **band-dependent tap orders $K(f)$**. Stepping $K(f)$ down at mid and high bands curbs overfitting while cutting RAM and $O(D(f)^3)$ compute by over half (exact verification in Exercise [E07-21](#e07-21)):

| Tap Allocation ($M=8$, $F=257$, `complex128`) | Bandwise Order Schedule | Full-Band $\mathbf R(f)$ RAM | $\sum_f D(f)^3$ Factorization Proxy |
|---|---|---:|---:|
| Uniform high order | All $257$ bins use $K=12$ ($D=96$) | $36.14\ \mathrm{MiB}$ | $227\,377\,152$ |
| Three-band stepped $K(f)$ | $65$ low bins $K=12$, $64$ mid bins $K=8$, $128$ high bins $K=4$ | $15.14\ \mathrm{MiB}$ ($-58.11\%$) | $78\,479\,360$ ($-65.48\%$) |

<a name="sec-7-9"></a>

### 7.9 Research Directions

Current WPE research addresses four principal limitations:

- Distributed arrays under sampling-rate offset (SRO) and packet loss extend §7.6's channel-dependent delay model toward cooperative dereverberation and distributed enhancement (see [Chapter 13](13_distributed-enhancement.md));
- High-channel-count arrays require reference-channel or subset selection;
- Short sliding blocks and heavy background noise require more robust variance estimators;
- System-level formulations unify dereverberation and spatial beamforming inside joint objectives.

Neural networks supply variances, masks, or learned priors to these analytical structures, provided comparisons align corpora, channel counts, causality, and latency. The table below summarizes several research approaches and their practical boundaries:

| Frontier Thread | Representative Work | Core Mechanism & Gain | Physical Boundary & Selection |
|---|---|---|---|
| Learned recursive steps | MetaAF-WPE ([MetaAF repo](https://github.com/adobe-research/MetaAF)) | Keeps delayed STFT prediction while using meta-learned GRU/FGRU to output adaptive per-frame step updates | Improves nonstationary tracking; note upstream multiplies unconjugated taps (differs by conjugation) |
| Single-mic virtual channels | VACE-WPE ([Yang & Chang, 2022](https://doi.org/10.1109/TASLP.2022.3205752)) | Synthesizes a complementary "virtual second mic" from mono spectrograms before two-channel WPE | Adds learned spectral priors rather than physical aperture; variance branch reads only the physical channel rather than Eq. (7-16) equal averaging |
| Streaming generative restoration | Stream.FM ([Welker et al., 2026](https://doi.org/10.1109/TASLPRO.2026.3696215), [author version §§IV-C, V-A](https://arxiv.org/html/2512.19442v3)) | Frame-causal conditional flow matching generates a restored signal | The main model has $32\ \mathrm{ms}$ algorithmic and $48\ \mathrm{ms}$ total latency. The low-latency speech enhancement variant has $16\ \mathrm{ms}$ algorithmic and about $24\ \mathrm{ms}$ total latency. |
| Diffusion with convolutional beamforming | DiffCBF ([Kimura et al., EUSIPCO 2025, §V](https://eusipco2025.org/wp-content/uploads/pdfs/0000945.pdf)) | Multichannel convolutional beamforming separates streams and a diffusion model refines each stream iteratively | The authors compared with DiffSep on simulated three-microphone, $8\ \mathrm{kHz}$ reverberant observations using WSJ0 speech and CHiME-3 noise. Inference assumes a supplied source count. |

These studies evaluate different tasks. A streaming call requires separate algorithmic and total latency measurements. For multiple speakers, also check whether each stream retains the intended speaker’s words.

For transcription or speaker verification, compare generative restoration with MIMO-WPE followed by beamforming on the same recordings. Report word error rate or equal error rate separately from listening scores. Implementation details are in the [WPE source notes](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe).

In summary, bound early-speech distortion on target data first when choosing $\Delta$, then select $K$ (or bandwise $K(f)$) from tail length and valid frame count; low-reverb conditions may safely bypass WPE. After completing the exercises below, multi-speaker speech separation follows in [Chapter 8](08_speech-separation.md).

<a name="sec-7-10"></a>

### 7.10 Common Mistakes and Exercises

#### Five Common Mistakes

1. **Setting guard delay $\Delta=0$**: Places current observation $X(n)$ inside its own regressor, allowing trivial $G(0)=1$ to erase $100\%$ of target speech rather than "removing a bit more reverb";
2. **Inflating $K$ blindly without checking frame count**: Pushing $MK$ near $T_v$ on short commands or large arrays causes rank-deficient overfitting;
3. **Trying to cancel early reflections**: Early reflections (first $\approx 30$–$50\ \mathrm{ms}$) reinforce perceived loudness and intelligibility; shrinking $\Delta$ to strip them hurts more than it helps;
4. **Treating WPE as an additive denoiser**: Standard WPE models no additive noise floor, so heavy background noise biases both $\mathbf R$ and $\lambda$;
5. **Forcing WPE permanently on in close-talk or dry rooms**: Without a late reverberation tail, blind linear prediction inflicts unnecessary harmonic self-cancellation.

Pre-release sign-off should jointly check current-frame leakage, active-speech fidelity, valid frame counts, condition numbers, and bypass-vs.-enabled ASR metrics rather than relying on a single $T_{60}$ number.

#### Practice 7-1 (Five Self-Test Questions)

1. Write down the single-channel WPE model and explain the physical division of labor between guard delay $\Delta$ and prediction order $K$.

    **Answer**: As in Eq. (7-1), observed spectrum $X(n)$ splits into early speech $E(n)$ plus predicted late reverberation $\hat r(n)$. Guard delay $\Delta$ skips the $\Delta-1$ adjacent frames to protect direct sound and $\approx 30$–$50\ \mathrm{ms}$ early reflections; order $K$ sets the historical tail span.

2. At $\Delta=2$, $K=2$, and current frame $n=10$, which frames are read and which are skipped?

    **Answer**: Frames $8$ and $7$ are read as historical regressors; guard frame $9$ is skipped, and current frame $10$ is not used as an input.

3. State the two alternating maximum-likelihood steps, along with the normal equations and diagonal loading strategy at fixed $\lambda$.

    **Answer**: Step 1 fixes positive variances $\lambda$, accumulates $\mathbf R$ and $\vec r$ via Eq. (7-8), and solves $\mathbf R\vec g=\vec r$ (typically with relative loading Eq. (7-9) or direct design-matrix solving Eq. (7-15)). Step 2 holds taps fixed to compute $E(n)$ and updates variances via $\max\{|E(n)|^2,\lambda_{\min}\}$ in Eq. (7-10).

4. What two statistical and numerical pitfalls confront online recursive WPE, and how should they be mitigated?

    **Answer**: Small forgetting factor $\alpha$ inflates estimation variance, whereas large $\alpha$ drags stale paths after talker motion. In addition, RLS inverse recursion Eq. (7-20) inflates as $\alpha^{-t}$ during silence. For finite taps and a still-zero history, the first returning prediction is zero. Subsequent nonzero regressors can produce large gains and tap updates. Enable Eq. (7-21) energy-gated freezing and convex pullback during pauses.

5. Can a neural network sit before, after, or inside WPE? On what basis?

    **Answer**: Per-channel networks modifying complex spectra or waveforms break inter-mic phase and belong downstream of MIMO-WPE and beamforming. Networks predicting only cross-channel shared variance $\lambda$ or masks (Eq. (7-22) DNN-WPE) preserve linear filtering and embed safely inside analytical WPE, subject to lookahead checks.

**Tiered Exercise Index (All 21 Canonical IDs `E07-01`–`E07-21` Preserved In Place)**

| Tier | Exercise IDs | Core Skills & Matching Text |
|---|---|---|
| **Core Foundations & Derivations** | `E07-01`–`E07-11` | Frame indexing, conjugation, loading, batch non-causality, WPD & Schur check, shared variance, complex normal equations, power flooring/smoothing, permutation invariance, RLS batch equivalence (§7.1–§7.6) |
| **★ Advanced Diagnostics & Extensions** | `E07-12`–`E07-21` | Joint vs. stage loading gap, pure-tone self-cancellation, real cepstrum phase ambiguity, QR/SVD conditioning, MINT noise trade-off & audio (§7.6 Fig. 54), $T_{60}$ decay, distributed timing (§7.8 Fig. 70), silence pop, AEC/NLP/WPE cascade & $K(f)$ budget |

Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` for E07-01–E07-05 ([cross-chapter enhancement exercises](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)); E07-06 lives in the [step-exercise module](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py), E07-07 in the [structure-exercise module](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py), and E07-08–E07-21 run via `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments`.

<a id="e07-01"></a>

#### E07-01: Valid Frame Count and Matrix Dimensions

For $2$ channels, $12$ zero-indexed frames, $\Delta=3$, $K=2$, and $8\ \mathrm{ms}$ hop, find the first valid frame index, valid frame count, and stacked regressor dimension.

**Solution**: First valid frame index is $\Delta+K-1=4$ (reading frames $1$ and $0$, two channels each). Valid frame count is $12-4=8$; stacked regressor dimension is $D=MK=4$ ($4\times 4$ normal matrix); newest and oldest onset lags are $24\ \mathrm{ms}$ and $32\ \mathrm{ms}$. Having $8>4$ satisfies only the count prerequisite; full rank still requires linearly independent regressors.

<a id="e07-02"></a>

#### E07-02: What Happens When Complex Conjugation Is Flipped?

Let $G=0.5+0.25\mathrm{j}$, $X_0=1$, and $X_t=G^*X_{t-1}$ over $12$ frames. Solve $1$-iteration unloaded offline WPE at $K=1,\Delta=1$ and check valid residuals.

**Solution**: $X_1=(0.5-0.25\mathrm{j})\times 1=0.5-0.25\mathrm{j}$. Normal equations recover $G=0.5+0.25\mathrm{j}$, and conjugated subtraction $G^*X_{t-1}$ zeroes frames $1$–$11$ to double precision (retaining $X_0=1$). Omitting conjugation in $X_1-G X_0$ leaves a purely imaginary error of $-0.5\mathrm{j}$.

<a id="e07-03"></a>

#### E07-03: What Does Diagonal Loading Repair?

Given singular $\mathbf R=\begin{bmatrix}1&1\\1&1\end{bmatrix}$ and $\vec r=[1,1]^\top$, apply Eq. (7-9) relative loading $\alpha_{\mathrm{dl}}=0.1$, i.e., $\mathbf R+0.1\operatorname{tr}(\mathbf R)\mathbf I_2/2$, and find eigenvalues, condition number, and closed-form $\vec g$.

**Solution**: Unloaded eigenvalues are $0$ and $2$ (singular whenever regressors are collinear). Since $\operatorname{tr}(\mathbf R)=2$, absolute loading $\varepsilon=0.1$ shifts eigenvalues to $0.1$ and $2.1$ ($\kappa_2=21$) with unique solution $\vec g=[1/2.1,1/2.1]^\top\approx[0.47619,0.47619]^\top$. Loading selects a bounded symmetric vector without restoring missing differential-mode information.

<a id="e07-04"></a>

#### E07-04: If Prediction Reads Only Past Frames, Why Does Offline WPE Still Depend on the Future?

Compare $4$-frame single-bin inputs $A=[1,1,1,1]$ and $B=[1,1,1,2]$ under $K=1,\Delta=1$, $1$ unloaded offline pass initialized at $|X_n|^2$, inspecting residual output at zero-based frame $1$.

**Solution**: Valid frames $n=1,2,3$ share regressors $[1,1,1]$. Sequence $A$ has weights $[1,1,1]$, giving $R=3,r=3,\hat g=1$ and zero residuals; doubling frame $3$ in $B$ shifts weights to $[1,1,1/4]$, giving $R=9/4,r=5/2$, and global tap $\hat g=10/9$.

Frame $1$'s output consequently shifts from $0$ to $1-10/9=-1/9$ (frame $3$ outputs $8/9$). Running `offline_wpe()` confirms that even without power smoothing, pooling utterance-wide statistics into $\hat g$ lets future frame $3$ alter past frame $1$.

<a id="e07-05"></a>

#### E07-05: When Are Historical Weights Nonzero in WPD?

In Eqs. (7-29)–(7-30), stack two current mics plus one historical block into $4$-D with $\bar{\vec v}=[1,1,0,0]^\top$ and positive definite $\bar{\mathbf R}$ (eigenvalues $1,1,1,3$):

$$\bar{\mathbf R}=\begin{bmatrix}
2&0&1&0\\
0&1&0&0\\
1&0&2&0\\
0&0&0&1
\end{bmatrix},$$

find optimal $\bar{\vec w}$ satisfying $\bar{\vec w}^\top\bar{\vec v}=1$ and compare output power against purely spatial MPDR ($\vec h=\vec 0$).

**Solution**: Solving $\bar{\mathbf R}\vec u=\bar{\vec v}$ yields $u_1=2/3,u_3=-1/3$ from rows $1,3$ and $u_2=1,u_4=0$ from rows $2,4$. Normalization $\bar{\vec v}^\top\vec u=5/3$ gives $\bar{\vec w}=[0.4,\ 0.6,\ -0.2,\ 0]^\top$ and minimum power $1/(5/3)=0.6$.

Forcing history taps to zero on $\operatorname{diag}(2,1)$ yields $[1/3,\ 2/3,\ 0,\ 0]^\top$ at higher power $2/3\approx 0.667$. Nonzero cross-correlation $1$ between mic $1$ and history component $3$ activates tap $-0.2$ to cut output power ([Nakatani & Kinoshita, 2019, §II, §IV](https://arxiv.org/pdf/1908.02710)).

<a id="e07-06"></a>

#### E07-06: Why Does Shared WPE Power Divide by Microphone Count?

At a fixed bin/frame without temporal smoothing, let two-channel residuals be $E_1=1+\mathrm{j}$ and $E_2=2$. Compute shared variance $\hat\lambda$ under spherical $\vec E\sim\mathcal{CN}(\vec 0,\lambda\mathbf I_M)$, then contrast scaling channel $2$ alone by $2\times$ versus scaling the entire array by $2\times$.

**Solution**:

1. **Likelihood derivation**: Under $M$-D spherical proper complex Gaussian $\mathcal{CN}(\vec 0,\lambda\mathbf I_M)$, negative log-likelihood $M\ln\lambda+\sum_{m=1}^M|E_m|^2/\lambda$ in Eq. (7-16) is minimized at the arithmetic mean $\hat\lambda=\frac{1}{M}\sum_{m=1}^M|E_m|^2$.
2. **Substitution**: $|1+\mathrm{j}|^2=2$ and $|2|^2=4$ give $\hat\lambda=(2+4)/2=3$ (independent channel variances would be $2$ and $4$).
3. **Single-channel mismatch vs. global scaling**: Doubling channel $2$ alone ($[1+\mathrm{j},4]$) pushes $\hat\lambda$ to $(2+16)/2=9$; scaling all channels by $c=2$ scales $\hat\lambda$ by $|c|^2=4$ to $12$, canceling identically in normal equations (7-14) to leave $\mathbf G$ invariant, whereas per-channel gain mismatch skews frame weights (see [step-exercise module](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)).

<a id="e07-07"></a>

#### E07-07: Why Does Factoring WPD into MIMO-WPE Plus Weighted MPDR Give the Exact Same Answer?

Using [E07-05](#e07-05)'s $4\times 4$ matrix at fixed $\lambda_t>0$ and zero loading, verify the Schur-complement covariance identity from [§7.6 Eq. (7-31)](#sec-7-6) and confirm the two-stage factorization numerically on a snapshot.

**Solution**:

1. **Verify quadratic completion and residual covariance**: Under the block partition in Eq. (7-31), $\mathbf G=\mathbf C^{-1}\mathbf B^H$ is verbatim MIMO-WPE Eq. (7-14). Expanding $\vec u^H\mathbf C\vec u$ with $\vec u=\vec h+\mathbf G\vec w$ cancels $+\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w$ against $\mathbf S$. For WPE residual $\vec z_t=\vec x_t-\mathbf G^H\vec q_t$, substituting $\mathbf C\mathbf G=\mathbf B^H$ gives:

    $$\sum_t\frac{\vec z_t\vec z_t^H}{\lambda_t}
    =\mathbf A-\mathbf B\mathbf G-\mathbf G^H\mathbf B^H
    +\mathbf G^H\mathbf C\mathbf G
    =\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H=\mathbf S.$$

    Since $\vec w^H\vec v=1$ leaves $\vec h$ unconstrained, $\vec u=\vec 0\iff\vec h_\star=-\mathbf G\vec w_\star$ leaves weighted MPDR on $\mathbf S$.

2. **Numerical check on E07-05**: With $\mathbf A=\operatorname{diag}(2,1)$, $\mathbf B=\operatorname{diag}(1,0)$, $\mathbf C=\operatorname{diag}(2,1)$, and $\vec v=[1,1]^\top$:

    | Two-Stage Quantity | Expression | Hand Value |
    |---|---|---|
    | Stage-1 MIMO-WPE $\mathbf G$ | Solve $\mathbf C\mathbf G=\mathbf B^\top$ | $\operatorname{diag}(1/2,\ 0)$ |
    | Residual covariance (Schur complement) $\mathbf S$ | $\mathbf A-\mathbf B\mathbf G$ | $\operatorname{diag}(3/2,\ 1)$ |
    | Unnormalized spatial beam | $\mathbf S^{-1}\vec v$ | $[2/3,\ 1]^\top$ |
    | Distortionless denominator | $\vec v^\top \mathbf S^{-1}\vec v$ | $5/3$ |
    | Optimal spatial & historical weights | $\vec w_\star,\ \vec h_\star=-\mathbf G\vec w_\star$ | $[2/5,\ 3/5]^\top,\ [-1/5,\ 0]^\top$ |

    On snapshot $\vec x=[2,1]^\top,\vec q=[2,3]^\top$, WPE residual $\vec z=[1,1]^\top$ followed by $\vec w_\star$ outputs $1$, matching joint $[0.4,0.6,-0.2,0]^\top$ output $1$ and power $0.6$ identically ([Boeddeker et al., ICASSP 2020, §4 & Appendix](https://arxiv.org/pdf/1910.13707); loading discrepancy in Exercise [E07-12](#e07-12)).

<a id="e07-08"></a>

#### E07-08: Complex Weighted Solving and Orthogonality Under Diagonal Loading

Exercises E07-08 through E07-21 run via `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` (see [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)).

Two mics, $K=1,\Delta=3$, six frames ($n=0,\dots,5$). Leading frames $0,1,2$ are $[1,0]^\top,[0,1]^\top,[1,\mathrm{j}]^\top$; valid frames $3,4,5$ have mic-$1$ targets $0,-\mathrm{j}/2,3$ (mic $2$ all zero) with weights $w=[1,2,1]$. Solve for $2$-D $\vec g$ predicting mic $1$, and compare residuals and orthogonality with and without absolute loading $\varepsilon=1$.

**Solution**:

1. **Complex normal equations**: Regressors $\vec q_{3,4,5}$ equal frames $0,1,2$. Accumulating Eq. (7-8)—conjugating $X_1^*(4)=(-\mathrm{j}/2)^*=+\mathrm{j}/2$ times weight $2$ and $[0,1]^\top$ into $[0,\mathrm{j}]^\top$—gives:

    $$\mathbf R=\begin{bmatrix}
    2&-\mathrm{j}\\
    \mathrm{j}&3
    \end{bmatrix},\qquad
    \vec r=\begin{bmatrix}
    3\\
    4\mathrm{j}
    \end{bmatrix}.$$

2. **Unloaded solution & orthogonality**: Solving $2g_1-\mathrm{j}g_2=3$ and $\mathrm{j}g_1+3g_2=4\mathrm{j}$ gives $\vec g=[1,\mathrm{j}]^\top$. Predictions $\vec g^H\vec q_n$ are $1,-\mathrm{j},2$, residuals $E_1(n)$ are $-1,\mathrm{j}/2,1$, and weighted cost is

    $$\begin{aligned}
    J(\vec g)&=1\times|-1|^2+2\times|\mathrm{j}/2|^2+1\times|1|^2\\
    &=1+2\times\frac{1}{4}+1=\frac{5}{2}=2.5.
    \end{aligned}$$

    Summing $\sum w_n\vec q_n E_1^*(n)=[-1,0]^\top+[0,-\mathrm{j}]^\top+[1,\mathrm{j}]^\top=[0,0]^\top$ confirms exact orthogonality between residual and regressor subspace.

3. **Absolute diagonal loading $\varepsilon=1$**: Solving $(\mathbf R+\mathbf I_2)\vec g_\varepsilon=\vec r$ yields

    $$\vec g_\varepsilon=\begin{bmatrix}
    8/11\\
    9\mathrm{j}/11
    \end{bmatrix},\qquad
    \vec e_\varepsilon=\begin{bmatrix}
    -8/11\\
    7\mathrm{j}/22\\
    16/11
    \end{bmatrix}.$$

    Unpenalized cost rises to $J(\vec g_\varepsilon)=689/242\approx2.8471>2.5$ with $\vec r-\mathbf R\vec g_\varepsilon=\varepsilon\vec g_\varepsilon\ne\vec 0$. Under penalized cost $J(\cdot)+\varepsilon\|\cdot\|_2^2$, $\vec g_\varepsilon$ hits minimum $89/22\approx4.0455<4.5$ ($\varepsilon=1$ is absolute loading, distinct from ratio $\alpha_{\mathrm{dl}}$ in Eq. (7-9)).

<a id="e07-09"></a>

#### E07-09: Do Power Flooring and Temporal Smoothing Still Minimize the Original Objective?

Fixing two residual energies $a=[1,9]$, evaluate the power sub-objective $\mathcal J(\lambda)=\sum_{n=1}^2(a_n/\lambda_n+\ln\lambda_n)$ from Eq. (7-6) under unconstrained updates, power floor $\lambda_{\min}=2$, and cross-frame mean smoothing, and check divergence at $a_1=0$.

**Solution**:

1. **Unconstrained**: $\lambda=[1,9]$ gives global minimum $2+\ln 9\approx4.197225$;
2. **Power floor $\lambda_{\min}=2$**: Clamps frame $1$ to $\lambda=[2,9]$, giving constrained minimum $1/2+1+\ln 18\approx4.390372$;
3. **Cross-frame mean smoothing**: $\lambda=[5,5]$ raises the free-variance objective to $1/5+9/5+2\ln 5\approx5.218876$ (optimal only under a tied-variance model).

At $a_1=0$, $\lambda_1=1,0.1,0.01$ give $0,-2.302585,-4.605170\to-\infty$ as $\lambda_1\downarrow 0^+$, showing why a positive floor $\lambda_{\min}>0$ is essential.

<a id="e07-10"></a>

#### E07-10: When History Ordering Changes, Why Do Valid Matrix Shapes Still Produce Wrong Predictions?

With zero-indexed channels $m=0,1$ and tagged spectra $X_m(t)=10m+t$ at $t=5,\Delta=2,K=3$, given lag-major taps $\vec g=[1,\ \mathrm{j},\ 2,\ -\mathrm{j},\ 0,\ 1]^\top$, compare inner products under lag-major stacking, synchronized channel-major permutation of both history and taps, and permuting history alone while reusing old taps.

**Solution**: Lag-major history $\vec q=[3,13,2,12,1,11]^\top$ predicts

$$\vec g^H\vec q=3-13\mathrm{j}+4+12\mathrm{j}+0+11=18-\mathrm{j}.$$

Switching to channel-major $\vec q'=[3,2,1,13,12,11]^\top$ (permutation $[0,2,4,1,3,5]$): permuting $\vec g$ identically via unitary $\mathbf\Pi$ to $\vec g'=[1,\ 2,\ 0,\ \mathrm{j},\ -\mathrm{j},\ 1]^\top$ preserves $(\mathbf\Pi\vec g)^H(\mathbf\Pi\vec q)=18-\mathrm{j}$. Permuting $\vec q'$ alone while keeping old $\vec g$ stays $6\times 1$ with no shape error yet miscomputes $16+11\mathrm{j}$.

<a id="e07-11"></a>

#### E07-11: Which Batch Problem Does Recursive WPE Actually Solve?

Re-run §7.4's sequence $q=[1,2,1],X=[0.8,1.6,1],\lambda_t=1,\alpha=1/2,\varepsilon=0$ from nonzero prior $R_0=2,r_0=1$ ($g_0=1/2$). Find the equivalent batch statistics at step $3$, the three a priori outputs, and the difference between continued forgetting vs. freezing across two subsequent zero-history frames.

**Solution**:

1. **Batch expansion**: Step $3$ equals decayed prior plus exponentially weighted frames ($[1/4,1/2,1]$):

    $$\begin{aligned}
    R_3&=\alpha^3R_0+\sum_{i=1}^3\alpha^{3-i}q_i^2\\
    &=\frac{2}{8}+\frac{1}{4}+\frac{4}{2}+1=\frac{7}{2},\\
    r_3&=\alpha^3r_0+\sum_{i=1}^3\alpha^{3-i}q_iX_i\\
    &=\frac{1}{8}+\frac{0.8}{4}+\frac{3.2}{2}+1
    =\frac{117}{40},
    \end{aligned}$$

    giving $g_3=117/140\approx0.835714$ (omitting $\alpha^3 R_0,\alpha^3 r_0$ breaks parity).

2. **Causal output trace**: Post-update taps are $0.65,0.77,0.835714$, whereas Eq. (7-19) reads prior taps $0.5,0.65,0.77$ to emit $0.3$, $0.3$, and $0.23$.

3. **Silence forgetting and inverse-matrix blowup**: Two zero frames decay $(R,r)$ to $(7/8,117/160)$ (frozen: $(7/2,117/40)$), whereas Eq. (7-20) RLS inverse recursion overflows double precision on zero input at step $13838$ ($\alpha=0.95$) and step $1024$ ($\alpha=0.5$; see [silence-boundary example](../codes/chapters/ch07/examples/wpe_silence_boundary.py); gating in [E07-20](#e07-20)).

<a id="e07-12"></a>

#### E07-12: Under Joint Block Loading, Which Term Is Missing from Downstream Residual Covariance?

Using [E07-07](#e07-07)'s $\mathbf A=\mathbf C=\operatorname{diag}(2,1),\mathbf B=\operatorname{diag}(1,0),\vec v=[1,1]^\top$, apply joint loading $\bar{\mathbf R}+\varepsilon\mathbf I_4$ ($\varepsilon=1$). Derive the exact difference between loaded joint Schur complement $\mathbf S_\varepsilon$ and empirical residual covariance $\mathbf R_z$, and compare beamformer weights with and without that correction term.

**Solution**:

1. **Loaded Schur complement**: $\mathbf G_\varepsilon=(\mathbf C+\varepsilon\mathbf I_2)^{-1}\mathbf B^H=\operatorname{diag}(1/3,0)$ gives exact loaded Schur complement $\mathbf S_\varepsilon=\mathbf A+\varepsilon\mathbf I_2-\mathbf B\mathbf G_\varepsilon=\operatorname{diag}(8/3,2)$.
2. **Compare empirical residual covariance $\mathbf R_z$**: Substituting $(\mathbf C+\varepsilon\mathbf I_2)\mathbf G_\varepsilon=\mathbf B^H$ into $\mathbf R_z$ reveals the exact gap:

    $$\begin{aligned}
    \mathbf R_z&=\mathbf A-\mathbf B\mathbf G_\varepsilon
      -\mathbf G_\varepsilon^H\mathbf B^H
      +\mathbf G_\varepsilon^H\mathbf C\mathbf G_\varepsilon,\\
    \mathbf S_\varepsilon&=\mathbf R_z+\varepsilon\mathbf I
      +\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon.
    \end{aligned}\tag{7-32}$$

    Here $\mathbf R_z=\operatorname{diag}(14/9,1)$, requiring loading correction $\varepsilon(\mathbf I_2+\mathbf G_\varepsilon^H\mathbf G_\varepsilon)=\operatorname{diag}(10/9,1)$ to recover $\mathbf S_\varepsilon=\operatorname{diag}(8/3,2)$.

3. **Weight discrepancy**: Exact $\mathbf S_\varepsilon$ recovers spatial weights $[3/7,4/7]^\top$ and history weights $[-1/7,0]^\top$ (matching joint $4$-D loaded WPD, cost $8/7$), whereas naively loading $\mathbf R_z+\mathbf I_2=\operatorname{diag}(23/9,2)$ omits $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$ and skews weights to $[18/41,23/41]^\top$ and $[-6/41,0]^\top$.

<a id="e07-13"></a>

#### E07-13: When the Tail Shrinks, Is a Sustained Target Tone Still Preserved?

Construct a $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ mono signal where target $s[n]$ is an amplitude-$0.12$, $1\ \mathrm{kHz}$ pure tone active on $[0.25,1.0)\ \mathrm{s}$ ($20\ \mathrm{ms}$ sine-squared fades). Reverberant $x[n]$ passes through a $512$-sample ($32\ \mathrm{ms}$) feedback comb filter:

$$\begin{aligned}
d[n]&=0.65x[n-512],\\
x[n]&=s[n]+d[n],\\
s_{\mathrm{oracle}}[n]&=x[n]-d[n].
\end{aligned}\tag{7-33}$$

Using a periodic $512$-sample Hann window, $128$-sample hop, `center=True` ($251$ frames), $K=1,\Delta=4$, $3$ offline iterations, loading $10^{-6}$, floor $10^{-5}$, and no smoothing, evaluate tail decay and steady-state target fidelity.

**Solution**: Line 3 of Eq. (7-33) gives exact oracle inverse filtering at known $0.65$ (recovering $s[n]$ to double-precision floating-point accuracy), unavailable to blind offline WPE. Compare four exported WAVs (lower volume before playback):

- [Pure-tone target](../codes/chapters/ch07/audio/wpe_predictable_target.wav)
- [Observation with feedback tail](../codes/chapters/ch07/audio/wpe_predictable_reverberant.wav)
- [Oracle inverse output](../codes/chapters/ch07/audio/wpe_predictable_oracle_inverse.wav)
- [Blind WPE output](../codes/chapters/ch07/audio/wpe_predictable_output.wav)

Over steady window $[0.4,0.9)\ \mathrm{s}$ ($[6400,14400)$), compute projection gain $g$ and **uncompensated** relative squared error $\eta$:

$$\begin{aligned}
g&=\frac{\vec s^\top\vec y}{\vec s^\top\vec s},\\
\eta&=\frac{\|\vec y-\vec s\|_2^2}{\|\vec s\|_2^2}.
\end{aligned}\tag{7-34}$$

Measured on the exported 16-bit quantized PCM files:

| Evaluated Clip | Steady-State Projection Gain $g$ | Uncompensated Relative Squared Error $\eta$ |
|---|---:|---:|
| Observation with feedback tail | 2.8046 | 3.2634 |
| Oracle inverse filter | 1.0000 | 0.0000 |
| Blind WPE output | 0.5282 | 0.2231 |

Over post-tone tail $[1.0,2.0)\ \mathrm{s}$, blind WPE cuts tail power by $\approx 11.66\ \mathrm{dB}$. Yet over the sustained tone window, blind WPE shrinks target amplitude to $0.5282\times$, erasing nearly half the target.

Because $1\ \mathrm{kHz}$ completes $32$ exact cycles across $\Delta=4$ ($32\ \mathrm{ms}$), past frames still predict the sustained tone directly (full details in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)). Always audit voiced target preservation alongside tail decay.

<a id="e07-14"></a>

#### E07-14: If Two Paths Share Identical Real Cepstra, Why Can Phase Still Not Be Recovered?

Compare causal minimum-phase $h_1=[1,\ 1/2]$ against maximum-phase $h_2=[1/2,\ 1]$, each zero-padded to $8$ points for DFT. Prove their $8$-point log-power real cepstra are identical, and verify their complex frequency responses at $\Omega_{\mathrm{d}}=0,\pi/2,\pi$.

**Solution**: At digital angular frequency $\Omega_{\mathrm{d}}$ ($\mathrm{rad}$/sample), $H_1(\Omega_{\mathrm{d}})=1+\frac{1}{2}e^{-\mathrm{j}\Omega_{\mathrm{d}}}$ and $H_2(\Omega_{\mathrm{d}})=\frac{1}{2}+e^{-\mathrm{j}\Omega_{\mathrm{d}}}$ share identical squared magnitude $|H(\Omega_{\mathrm{d}})|^2=\frac{5}{4}+\cos\Omega_{\mathrm{d}}$.

Across all $8$ DFT bins $\Omega_{\mathrm{d},k}=2\pi k/8$ ($k=0,\dots,7$), strictly positive power spectra yield identical log-powers $L_k=\ln|H(2\pi k/8)|^2$ and identical $8$-point real power cepstra:

$$c_r[q]=\frac{1}{8}\sum_{k=0}^{7}
L_k\,e^{\mathrm{j}\pi kq/4}.
\tag{7-35}$$

Here $k\in\{0,\dots,7\}$ indexes DFT bins and $q$ indexes quefrency samples. Comparing complex responses at three frequencies:

| Digital Frequency $\Omega_{\mathrm{d}}$ ($\mathrm{rad}$/sample) | $H_1(\Omega_{\mathrm{d}})$ | $H_2(\Omega_{\mathrm{d}})$ | Shared $\lvert H\rvert^2$ |
|---|---|---|---:|
| $0$ | $3/2$ | $3/2$ | $9/4$ |
| $\pi/2$ | $1-\mathrm{j}/2$ | $1/2-\mathrm{j}$ | $5/4$ |
| $\pi$ | $1/2$ | $-1/2$ | $1/4$ |

At $\Omega_{\mathrm{d}}=\pi/2$, phases differ ($-0.46365\ \mathrm{rad}$ vs. $-1.10715\ \mathrm{rad}$), and at $\Omega_{\mathrm{d}}=\pi$, polarities flip by $\pi$. Taking magnitudes erases whether the zero lies inside ($z=-1/2$) or outside ($z=-2$) the unit circle, preventing unique phase recovery without a minimum-phase prior ([Oppenheim et al., 1968](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf)).

<a id="e07-15"></a>

#### E07-15: When the Original Design Matrix Has Full Rank, Why Can Even a Normal-Equation Pseudoinverse Fallback Not Save It?

Take unit-weighted ($w_n=1$) real design matrix and target (perturbation entry $\eta=10^{-9}$, zero loading; matching rows $\sqrt{w_n}\vec q_n^H$ and targets $\sqrt{w_n}X_n^*$ in §7.3):

$$\mathbf A=\begin{bmatrix}1&1\\0&\eta\end{bmatrix},\qquad
\vec b=\begin{bmatrix}0\\-\eta\end{bmatrix}.$$

Under IEEE 754 double precision, compare solver path `normal` against direct design-matrix least squares `design_lstsq`.

**Solution**: Since $\det\mathbf A=\eta\ne 0$, $\mathbf A$ has full rank $2$ with unique exact solution $\vec g=[1,-1]^\top$, zero residual, and condition number $\kappa_2(\mathbf A)\approx 2/\eta=2\times 10^9$.

In exact arithmetic, forming normal equations produces:

$$\mathbf A^\top\mathbf A=\begin{bmatrix}
1&1\\
1&1+10^{-18}
\end{bmatrix},\qquad
\mathbf A^\top\vec b=\begin{bmatrix}
0\\
-10^{-18}
\end{bmatrix}.$$

In double precision, machine epsilon near $1.0$ is $\approx 2.22\times 10^{-16}\gg 10^{-18}$, so $1+10^{-18}$ rounds to $1.0$ and collapses $\mathbf A^\top\mathbf A$ to rank $1$. Comparing both paths in `solve_prediction_design()`:

| Solver Mode | Factorized Matrix | Double-Precision Numerical Rank | Spectral Condition Number | Computed Taps |
|---|---|---:|---:|---|
| `normal` | Rounded $\mathbf A^\top\mathbf A$ | $1$ | $\infty$ | $-2.5\times 10^{-19}\cdot[1,1]^\top$ |
| `design_lstsq` | Direct design $\mathbf A$ | $2$ | $\approx 2\times 10^9$ | $[1,\ -1]^\top$ |

Once squaring $10^{-9}\to 10^{-18}$ erases the perturbation inside $\mathbf A^\top\mathbf A$, even falling back to a pseudoinverse loses differential mode $[1,-1]^\top$. Direct QR/SVD on $\mathbf A$ in `design_lstsq` preserves $10^{-9}$ and recovers $[1,-1]^\top$ cleanly (see [Chapter 7 offline WPE core](../codes/chapters/ch07/core/dereverberation.py)).

<a id="e07-16"></a>

#### E07-16: MINT Near-Common-Zero Noise Amplification and Constrained Regularized Inversion Trade-Off

A single source reaches two microphones through known sparse FIR paths $h_1[n]=\delta[n]+a\delta[n-L]$ and $h_2[n]=\delta[n]+b\delta[n-L]$ ($L>0$ is shared reflection lag), followed by independent post-path sensor noises of variance $\sigma^2$. Constraining zero-order real weights to unity direct gain $u_1+u_2=1$:

1. For exact unregularized inversion ($au_1+bu_2=0$), compare noise variance gain $\|\vec u\|_2^2$ and perturbation sensitivity for well-separated zeros ($a=0.5,b=-0.5$), near-common zeros ($a=0.5,b=0.49$), and exact common zeros ($a=b=0.5$);
2. For $a=0.5,b=0.49$, add regularization weight $\varepsilon_{\mathrm{MINT}}\ge 0$ to minimize the reflection–noise objective, find the closed-form minimizer, and show exact equivalence to population MSE at $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$.

**Solution**:

1. **Exact inversion ($\varepsilon_{\mathrm{MINT}}=0$) and near-common-zero amplification**: Solving $u_1+u_2=1$ and $au_1+bu_2=0$ for $a\ne b$ gives $u_1=-b/(a-b),\;u_2=a/(a-b)$ with post-path noise variance $(u_1^2+u_2^2)\sigma^2$:

    - **Well-separated ($a=0.5,b=-0.5$)**: $u_1=u_2=1/2$, cutting noise variance to $0.5\sigma^2$ ($-3\ \mathrm{dB}$);
    - **Near-common ($a=0.5,b=0.49$)**: $u_1=-49,u_2=50$, exploding noise variance to $4901\sigma^2$ ($+36.9\ \mathrm{dB}$), while a $0.001$ shift in $a$ leaks $-0.049$ reflection ($49\times$ amplification); at $a=b=0.5$, the system has no solution (this amplification applies to post-path sensor noise; common-mode source noise is not amplified).

2. **Constrained regularized inversion and MSE alignment**: Parameterizing $u_1=t,u_2=1-t$ gives residual reflection $r(t)=b+dt$ ($d=a-b=0.01$) and noise gain $V(t)=t^2+(1-t)^2$. With dimensionless penalty $\varepsilon_{\mathrm{MINT}}\ge 0$ (distinct from WPE variance $\lambda$) and $d^2+2\varepsilon_{\mathrm{MINT}}>0$, minimizing convex $J(t)$ gives:

    $$\begin{aligned}
    J(t)&=(b+dt)^2+\varepsilon_{\mathrm{MINT}} V(t),\\
    \frac{J'(t)}{2}&=db+(d^2+2\varepsilon_{\mathrm{MINT}})t-\varepsilon_{\mathrm{MINT}},\\
    t_\star&=\frac{\varepsilon_{\mathrm{MINT}}-db}{d^2+2\varepsilon_{\mathrm{MINT}}}.
    \end{aligned}\tag{7-36}$$

    Evaluating $\varepsilon_{\mathrm{MINT}}=0,10^{-4},10^{-2}$ (at $\varepsilon_{\mathrm{MINT}}=10^{-4}$: $t_\star=-16$ and $r=0.33$):

    | Penalty $\varepsilon_{\mathrm{MINT}}$ | Optimal $(u_1,u_2)$ | Residual Reflection $r$ | Sensor Noise Gain $\lVert\vec u\rVert_2^2$ |
    |---|---:|---:|---:|
    | $0$ (exact MINT) | $(-49,\ 50)$ | $0$ | $4901$ |
    | $10^{-4}$ (SNR-matched) | $(-16,\ 17)$ | $0.33$ | $545$ |
    | $10^{-2}$ (heavy norm penalty) | $(17/67,\ 50/67)$ | $33/67\approx 0.4925$ | $2789/4489\approx 0.6213$ |

    For delayed source power $P_s>0$ and independent post-path noise variance $\sigma^2$, $u_1+u_2=1$ leaves error $rs[n-L]+u_1\nu_1[n]+u_2\nu_2[n]$ with population MSE $\mathcal E$:

    $$\begin{aligned}
    \mathcal E&=r^2P_s+\sigma^2\|\vec u\|_2^2,\\
    \varepsilon_{\mathrm{MINT}}&=\sigma^2/P_s,\\
    \mathcal E/P_s&=r^2+\varepsilon_{\mathrm{MINT}}\|\vec u\|_2^2.
    \end{aligned}\tag{7-37}$$

    Setting $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ minimizes exact population MSE. At $P_s=0.005,\;\sigma^2=5\times 10^{-7}$ ($\varepsilon_{\mathrm{MINT}}=10^{-4}$), exact MINT incurs $\mathcal E=0.0024505$, while matched regularization trades $0.0005445$ reflection error against $0.0002725$ noise to cut total MSE by two-thirds to $0.0008170$. See Fig. 54 in [§7.6](#sec-7-6) for the reflection–noise trade-off curves and quantized-PCM MSE comparison.

<a id="e07-17"></a>

#### E07-17: Six Playable PCM Files Comparing Exact MINT and Constrained Regularized Inversion

Realize [E07-16](#e07-16) as $16\ \mathrm{kHz}$ synthetic WAVs: clean $32000$-sample ($2.0\ \mathrm{s}$) source $s[n]$ sums four zero-phase cosines ($200,500,900,1200\ \mathrm{Hz}$, amplitude $0.05$ each) with $320$-sample sine-squared fades plus $512$ trailing zeros ($32512$ samples total). Reflections sit at lag $512$ ($a=0.5$; $b=-0.5$ vs. $b=0.49$), followed by independent bipolar Rademacher noise $\pm\sqrt{5\times 10^{-7}}$:

$$\begin{aligned}
x_1[n]&=s[n]+0.5s[n-512]+\nu_1[n],\\
x_2[n]&=s[n]+b s[n-512]+\nu_2[n],\\
y[n]&=u_1x_1[n]+u_2x_2[n],\\
u_1+u_2&=1.
\end{aligned}\tag{7-38}$$

Compare population analytical MSE, finite-sample float MSE, and decoded 16-bit quantized PCM MSE over steady window $[2400,29600)$ ($27200$ samples, zero gain/lag fitting).

**Solution**: All six WAVs export at shared gain $1$; array observations are stereo and reference/outputs are mono (lower volume before playback):

- [Clean source reference](../codes/chapters/ch07/mint_audio/mint_reference.wav)
- [Stereo array observation, $|a-b|=1$](../codes/chapters/ch07/mint_audio/mint_well_array.wav)
- [Stereo array observation, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_array.wav)
- [Exact MINT output, $|a-b|=1$](../codes/chapters/ch07/mint_audio/mint_well_exact.wav)
- [Exact MINT output, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_exact.wav)
- [Constrained regularized output, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_regularized.wav)

Reading back the published 16-bit quantized PCM samples (full records in the [audio manifest](../codes/chapters/ch07/mint_audio/MANIFEST.json)) gives:

| Known-Path Filter | Population Analytical MSE | Finite-Sample Float MSE | Decoded 16-Bit PCM MSE | Relative Squared Error (NMSE) |
|---|---:|---:|---:|---:|
| $b=-0.5$, exact $(0.5,0.5)$ | $2.5000\times10^{-7}$ | $2.4849\times10^{-7}$ | $2.4732\times10^{-7}$ | $0.000049$ |
| $b=0.49$, exact $(-49,50)$ | $0.0024505$ | $0.0024653$ | $0.0024653$ | $0.493080$ |
| $b=0.49$, regularized $\varepsilon_{\mathrm{MINT}}=10^{-4}$ | $0.0008170$ | $0.0008199$ | $0.0008199$ | $0.163986$ |

Listening confirms the trade-off immediately: at $|a-b|=0.01$, `mint_near_exact.wav` erases the echo yet buries the chord under $4901\times$-amplified hiss, while `mint_near_regularized.wav` leaves a gentle reflection and suppresses the hiss.

The tiny gap between finite float MSE ($0.0008199$) and population expectation ($0.0008170$) comes from nonzero finite-sample cross-means over $27200$ samples (implementation in the [MINT teaching module](../codes/chapters/ch07/core/mint_teaching.py); check command in §7.7).

<a id="e07-18"></a>

#### E07-18: How Does a 0.6 s T60 Convert into an 8 ms Per-Frame Power Decay Factor?

Fix $T_{60}=0.6\ \mathrm{s}$, sample rate $f_s=16000\ \mathrm{Hz}$, $128$-sample hop, and unit initial late variance $1$. Compute per-frame and $j=10,25,75$-frame free exponential power and amplitude decays after source cutoff.

**Solution**:

1. **Unify time units**: Hop $H=128/16000=0.008\ \mathrm{s}$ gives per-frame level drop $-60\times 0.008/0.6=-0.8\ \mathrm{dB}$ via Eq. (7-27);
2. **Power vs. amplitude factor**: Per-frame power factor is $\rho=10^{-0.08}\approx0.8317637711$, whereas amplitude factor is $\sqrt{\rho}=10^{-0.04}\approx0.9120108394$;
3. **Multi-frame trajectory**: After $j$ frames, power ratio is $\rho^j$, amplitude ratio is $\rho^{j/2}$, and level drop is $-0.8j\ \mathrm{dB}$:

| Elapsed Frames $j$ | Physical Time ($\mathrm{s}$) | Late Power Ratio $\rho^j$ | Amplitude Ratio $\rho^{j/2}$ | Level Drop ($\mathrm{dB}$) |
|---:|---:|---:|---:|---:|
| $10$ | $0.080$ | $0.1584893192$ | $0.3981071706$ | $-8$ |
| $25$ | $0.200$ | $0.01$ | $0.1$ | $-20$ |
| $75$ | $0.600$ | $10^{-6}$ | $10^{-3}$ | $-60$ |

At frame $75$ ($0.6\ \mathrm{s}$), power hits $10^{-6}$ and amplitude hits $10^{-3}$; mistakenly plugging amplitude factor $0.9120$ into a power recursion yields only $10^{-3}$ ($-30\ \mathrm{dB}$), halving the slope.

<a id="e07-19"></a>

#### E07-19: Source Emission Alignment Under Distributed Propagation Offsets and Six PCM Waveform Benchmarks

Dissect why "synchronized capture clocks $\ne$ aligned source emission instants" in distributed arrays in two parts:

1. **Discrete frame-index hand calculation**: In §7.6 Eq. (7-23), let pulse source $s[t]$ equal $1$ solely at $s[0]=s[4]=1$, with far reference mic $d_{\mathrm{ref}}=3$, near auxiliary mic $d_m=0$, and desired source guard $\Delta_0=3$. Over valid frames $t=6,7,8,9$, compare single-tap residuals under uniform $\Delta_m=3$ versus aligned $\Delta_m=6$;
2. **Continuous pulse-train PCM audit**: Render the offset model as a $16\ \mathrm{kHz}$ pulse train ($1536$-sample $=96\ \mathrm{ms}$ period placing $500\ \mathrm{Hz}$ sine-squared pulses on $[0,128)$ and $[512,640)$ across $21$ periods, with far reference delayed by $384$ samples $=24\ \mathrm{ms}$), contrasting $q_{\mathrm c}[n]=x_m[n-384]$ against $q_{\mathrm a}[n]=x_m[n-768]$.

**Solution**:

**Part 1 (Discrete frame indices and single-parameter fit)**: Fixing unit weights and zero loading, solve for scalar tap $g$ and residual $e_t$:

$$\begin{aligned}
R&=\sum_{t=6}^{9}q_t^2,&
r&=\sum_{t=6}^{9}q_ty_t,\\
g&=r/R\quad(R>0),&
e_t&=y_t-gq_t.
\end{aligned}\tag{7-39}$$

Tabulating reference target $y_t=s[t-3]$ and both auxiliary regressors:

| Capture Frame $t$ | Ref Source Instant $t-3$ | Ref Target $y_t$ | Uniform History $s[t-3]$ | Aligned History $s[t-6]$ |
|---:|---:|---:|---:|---:|
| $6$ | $3$ | $0$ | $0$ | $1$ |
| $7$ | $4$ | $1$ | $1$ | $0$ |
| $8$ | $5$ | $0$ | $0$ | $0$ |
| $9$ | $6$ | $0$ | $0$ | $0$ |

- **Uniform delay ($\Delta_m=3$)**: Source separation collapses to $b_m=0$, making $\vec q=[0,1,0,0]^\top$ coincide with $\vec y$. Equation (7-39) gives $R=1,r=1,g=1$ and $\vec e=\vec 0$—erasing $100\%$ of the direct arrival;
- **Aligned delay ($\Delta_m=6$)**: Restores $b_m=3$, shifting $\vec q=[1,0,0,0]^\top$ clear of $\vec y$ to give $R=1,r=0,g=0$ and intact target $[0,1,0,0]^\top$ (periodic tones matching the guard period still self-cancel as in [E07-13](#e07-13); see [distributed-delay module](../codes/chapters/ch07/core/prediction_delays.py)).

**Part 2 (Six PCM files)**: Each $128$-sample ($8\ \mathrm{ms}$, $0\le j<128$) pulse is defined by

$$\begin{aligned}
p[j]&=0.1\cos(\pi j/16)\,e[j],\\
e[j]&=\sin^2(\pi j/127).
\end{aligned}\tag{7-40}$$

All six WAVs pad the tail to $33024$ samples ($2.064\ \mathrm{s}$) at shared gain $1$ (`delay_array.wav` stereo, other five mono; lower volume before playback):

- [Reference target on capture timeline](../codes/chapters/ch07/delay_audio/delay_reference.wav)
- [Two-channel array: reference first, auxiliary second](../codes/chapters/ch07/delay_audio/delay_array.wav)
- [Uniform-delay auxiliary history](../codes/chapters/ch07/delay_audio/delay_common_history.wav)
- [Propagation-aligned auxiliary history](../codes/chapters/ch07/delay_audio/delay_aligned_history.wav)
- [Single-tap residual under uniform delay](../codes/chapters/ch07/delay_audio/delay_common_residual.wav)
- [Single-tap residual under aligned delay](../codes/chapters/ch07/delay_audio/delay_aligned_residual.wav)

Over steady window $[1536,30720)$ ($19$ full periods, $29184$ samples), single-pulse energy is $\approx 0.238123$ and $38$ pulses total $\approx 9.048674$ (decoded 16-bit PCM mean-square power $\approx 3.1004\times 10^{-4}$).

Uniform $q_{\mathrm c}\equiv x_{\mathrm{ref}}$ gives $g=1$ and zero residual, whereas aligned $q_{\mathrm a}$ has disjoint support ($g=0$) and preserves $x_{\mathrm{ref}}$ intact (full records in the [delay audio manifest](../codes/chapters/ch07/delay_audio/MANIFEST.json)):

| Decoded 16-Bit PCM Residual File | Fitted Tap $g$ | Decoded PCM Mean-Square Power | Decoded PCM Relative Squared Error (NMSE) |
|---|---:|---:|---:|
| Uniform delay (`delay_common_residual`) | $1$ | $0$ | $1$ |
| Aligned delay (`delay_aligned_residual`) | $0$ | $3.1004\times 10^{-4}$ | $0$ |

See Fig. 70 in [§7.8](#sec-7-8) for the three-panel source-time alignment, waveform, and erasure comparisons (verification command in §7.7 note box).

<a id="e07-20"></a>

#### E07-20: Exponential Inverse-Covariance Windup, First-Syllable Pop, and Convex Diagonal Pullback in Online RLS-WPE

Using $\mathbf\Psi_n=\mathbf R_n^{-1}$ from §7.4 Eqs. (7-20)–(7-21), initialize $\mathbf\Psi_0=\mathbf I_2$, $\vec g_0=[0.5,0]^\top$, and $\alpha=0.99$ (`E07-20` in the [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)).

This exercise supplies the regressors directly to probe the sensitivity of the recovering filter. For a waveform emerging from complete silence with a positive prediction delay, the first returning frame would have zero history. Here we inject a small nonzero history as a perturbation. After $1000$ zero-silence frames ($8\ \mathrm{s}$ at $8\ \mathrm{ms}$ hop), speech resumes on frame $1001$ ($X_{1001}=1,\;\lambda_{1001}=1,\;\vec q_{1001}=[0.01,0]^\top$) and frame $1002$ receives a separately specified input ($X_{1002}=1,\;\vec q_{1002}=[1,0]^\top$). Compare opening-syllable residuals with and without Eq. (7-21) pullback, and verify two-step contraction from $\mathbf\Psi_0=\operatorname{diag}(4,2)$.

**Solution**:

1. **Overshoot with ungated silence and the specified nonzero regressor**: Dividing by $\alpha=0.99$ each frame inflates $\mathbf\Psi_{1000}$ to:

    $$\mathbf\Psi_{1000}=0.99^{-1000}\mathbf I_2
    \approx 23\,163.565104\,\mathbf I_2.$$

    Frame-$1001$ residual looks benign ($E_{1001}^{\mathrm{prior}}=0.995$), yet inflated $\mathbf\Psi_{1000}$ pushes Kalman gain $k_1$ to $70.0576754$ and tap $g_1$ to $70.2073870$. With the specified regressor on frame $1002$, $E_{1002}^{\mathrm{prior}}=1-g_1\approx -69.2073870$ causes a $+36.80\ \mathrm{dB}$ transient pop.

2. **Exact rational check of Eq. (7-21) gating and convex pullback**:

    - **Anisotropic contraction**: Starting from $\mathbf\Psi_0=\operatorname{diag}(4,2)$ with $\delta=0.5$ ($2\mathbf I_2$) and $\beta=0.25$, two silent frames contract to $\mathbf\Psi_1=\operatorname{diag}(7/2,2)$ and $\mathbf\Psi_2=\operatorname{diag}(25/8,2)$, staying positive definite and converging toward $2$;
    - **$1000$-frame gated benchmark**: Returning to $\mathbf\Psi_0=\mathbf I_2$ with $\delta=1,\;\beta=0.05,\;\tau_e=10^{-4}$, fixed point $\mathbf I_2$ holds $\mathbf\Psi_{1000}=\mathbf I_2$ and $\vec g_{1000}=[0.5,0]^\top$. Resuming on frame $1001$ gives exact fractions:

        $$\begin{aligned}
        k_1&=\frac{0.01}{0.99+0.0001}
          =\frac{100}{9901}\approx 0.0101000,\\
        g_1&=\frac{1}{2}+\frac{100}{9901}\times\frac{199}{200}
          =\frac{5050}{9901}\approx 0.5100495,\\
        E_{1002}^{\mathrm{prior}}
        &=1-\frac{5050}{9901}
          =\frac{4851}{9901}\approx 0.4899505,
        \end{aligned}$$

        eliminating the pop (production systems typically place $\tau_e$ $6$–$10\ \mathrm{dB}$ above the thermal noise floor).

<a id="e07-21"></a>

#### E07-21: Linear AEC + WPE Cascade Identifiability, Pre-WPE NLP Failure Counterexample, and Band-Dependent K(f) Budgets

This exercise has two parts (`E07-21` in the [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)):

1. **Six-frame comparison of three AEC/NLP/WPE cascade orders**: Fix single bin, mono, $\Delta=2,K=2$, $\lambda_t\equiv 1$, zero loading, $\mathcal V=\{3,4,5\}$. Near-end early speech $S_{0:5}=[1,1,0,0,0,0]$ drives $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$ to produce $Z_{0:5}=[1,1,1/2,3/4,1/2,1/2]$; far-end burst $U_{0:5}=[0,0,2,0,0,0]$ through $h_{\mathrm{aec}}=[1,1/2]$ yields echo $Y_{0:5}=[0,0,2,1,0,0]$ and mic $D_{0:5}=[1,1,5/2,7/4,1/2,1/2]$. Compare "Linear AEC $\to$ WPE", "Linear AEC $\to$ NLP ($\gamma_2=0$) $\to$ WPE", and "WPE $\to$ Linear AEC";
2. **Band-dependent $K(f)$ budget**: For $M=8$, $F=257$, `complex128` ($B_c=16\ \mathrm{B}$), compare uniform $K=12$ against stepped orders ($65$ low $K=12$, $64$ mid $K=8$, $128$ high $K=4$) in RAM and $O(D^3)$ savings.

**Solution**:

**Part 1 (Exact rational comparison)**: Write pre-WPE real mask $\gamma_t\in[0,1]$ and non-commutativity defect $\Delta_{\mathrm{nlp}}[t]$ as:

$$\begin{aligned}
\widetilde Z_t&=\gamma_t(D_t-\hat Y_t),\\
\Delta_{\mathrm{nlp}}[t]
&=\gamma_t\sum_{k=\Delta}^{\Delta+K-1}G_k^*Z_{t-k}
  -\sum_{k=\Delta}^{\Delta+K-1}
   G_k^*\bigl(\gamma_{t-k}Z_{t-k}\bigr).
\end{aligned}\tag{7-41}$$

1. **Canonical order (Linear AEC $\to$ WPE)**: Ideal linear AEC recovers $Z_t$ cleanly:

    $$\mathbf R_{\mathrm{lin}}=\begin{bmatrix}
    29/16&15/8\\
    15/8&9/4
    \end{bmatrix},\qquad
    \vec r_{\mathrm{lin}}=\begin{bmatrix}
    11/8\\
    3/2
    \end{bmatrix},$$

    with $\det\mathbf R_{\mathrm{lin}}=9/16>0$, recovering exact $\hat{\vec g}_{\mathrm{lin}}=[1/2,1/4]^\top$ and zero tail residual $[0,0,0]^\top$.

2. **Misplaced pre-WPE NLP (Linear AEC $\to$ NLP $\to$ WPE)**: Mask $\gamma_{0:5}=[1,1,0,1,1,1]$ induces defects $\Delta_{\mathrm{nlp}}[4]=1/4$ and $\Delta_{\mathrm{nlp}}[5]=1/8$:

    $$\mathbf R_{\mathrm{nlp}}=\begin{bmatrix}
    25/16&1\\
    1&2
    \end{bmatrix},\qquad
    \vec r_{\mathrm{nlp}}=\begin{bmatrix}
    9/8\\
    5/4
    \end{bmatrix},$$

    biasing $\hat{\vec g}_{\mathrm{nlp}}=[8/17,53/136]^\top$ and leaking tail residual $[-15/136,15/136,20/136]^\top$ (sum of squares $25/544\approx 0.045956$).

3. **Reversed order (WPE $\to$ Linear AEC)**: Uncanceled echo $D_{0:5}$ hijacks WPE directly:

    $$\mathbf R_{\mathrm{rev}}=\begin{bmatrix}
    165/16&63/8\\
    63/8&33/4
    \end{bmatrix},\qquad
    \vec r_{\mathrm{rev}}=\begin{bmatrix}
    31/8\\
    7/2
    \end{bmatrix},$$

    skewing $\hat{\vec g}_{\mathrm{rev}}=[47/246,119/492]^\top$, inflating tail residual to $[54/41,-9/41,-18/41]^\top$ (sum of squares $81/41\approx 1.975610$), and distorting the echo path seen by AEC.

**Part 2 (Band-dependent $K(f)$ ledger)**: With $D(f)=MK(f)$, full-band RAM $M_{\mathrm{corr}}$ and $O(D^3)$ factorization proxy $C_{\mathrm{chol}}$ read:

$$\begin{aligned}
M_{\mathrm{corr}}&=B_c\sum_{f=0}^{F-1}D(f)^2,\\
C_{\mathrm{chol}}&=\sum_{f=0}^{F-1}D(f)^3.
\end{aligned}\tag{7-42}$$

- **Uniform $K=12$** ($D=96$): $M_{\mathrm{corr}}=37\,896\,192\ \mathrm{B}$ ($36.140625\ \mathrm{MiB}$) and $C_{\mathrm{chol}}=227\,377\,152$;
- **Three-band stepped $K(f)$** ($65$ low $D=96$, $64$ mid $D=64$, $128$ high $D=32$): $M_{\mathrm{corr}}=15\,876\,096\ \mathrm{B}$ ($15.140625\ \mathrm{MiB}$, saving $58.11\%$) and $C_{\mathrm{chol}}=78\,479\,360$ (saving $65.48\%$).

---

> 📄 Page Info: 8 figures | [Back to Overview](00_overview.md)
