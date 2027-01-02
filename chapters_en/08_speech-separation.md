🌐 [简体中文](../chapters/08_speech-separation.md) ｜ **English**

> **Chapter 8 · Speech Separation** | [Overview](00_overview.md) | Previous: [Chapter 7](07_wpe-dereverberation.md) | Next: [Chapter 9](09_source-tracking.md)

---

## 8. Speech Separation

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to Group G07's zero-Oracle multi-mic clinic below, open the Blind Source Separation Interactive Lab to squeeze the Gaussian bell back into a speech spire, then follow Track 1 through `§8.1→§8.3` core, `§8.4`, `§8.5`, and `§8.6` (skip `[★★ Advanced]` ISS/FastMNMF2/OverIVA and consistency projections on a first pass). **Engineers already familiar with ICA or neural separation** can jump straight to [§8.3](#sec-8-3) (AuxIVA-IP/ISS, ILRMA, FastMNMF2, and OverIVA full loops), [§8.4](#sec-8-4) (CGMM→cACGMM, safe log-sum-exp E-step, and activity-guided GSS), [§8.5](#sec-8-5) (SI-SDR orthogonal projection traps and modern meeting benchmarks), and [§8.6](#sec-8-6) (uPIT silent loss, TF-GridNet/TF-Locoformer/TIGER, ArrayDPS generative refinement, and Conformer-CSS/Graph-PIT).
> - **Three time budgets**: Skim **60 min** (listen to real G07 + interactive lab + Figures 209/210/211 selection map) | Deep read **3.5 h** (work classical BSS/GSS derivations, modern neural tensor flows, and all numerical examples) | Hands-on **6 h** (run `toy09`/`toy16`/`toy18`, the pure-NumPy GSS loop, and all 27 exercises).
> - **Cross-chapter handoff**: Building on [Chapter 7](07_wpe-dereverberation.md)'s MIMO-WPE trimming late reverberation back within one STFT frame so the narrowband mixture model holds, this chapter separates simultaneous overlapping talkers via non-Gaussianity, spherical clustering, discriminative and generative neural architectures, and long-meeting CSS. Static separation still assumes talkers stay put; [Chapter 9](09_source-tracking.md) next introduces Kalman and particle filtering to track moving, pausing talkers continuously over time.

When Male Speaker A on the left ($-38^\circ$) and Female Speaker B on the right ($+42^\circ$) talk at once in a living room, every microphone captures both voices overlapped together—the classic **cocktail party problem**. Running MIMO-WPE from [Chapter 7](07_wpe-dereverberation.md) first trims long late reverberation back inside a single STFT frame so the narrowband linear mixture model holds. This chapter then splits overlapping talkers into clean, independent voice streams.

By the end of this chapter, you will hear real zero-Oracle multi-microphone separation alongside diffusion posterior sampling directly. You will master the **"peaky spire to wide bell + four permutation locks"** principle of blind separation, and trace the full engineering arc from statistical BSS (FD-ICA / AuxIVA-IP & ISS / ILRMA / FastMNMF2 / OverIVA / TRINICON) and spatial clustering (CGMM → cACGMM / GSS) to modern discriminative architectures (Conv-TasNet / DPRNN / SepFormer / MossFormer2 / TF-GridNet / TF-Locoformer / SPMamba / TIGER), physics-guided generative separation (DiffSep / FlowSep / FLOSS / ArrayDPS / Uni-ArrayDPS), and Continuous Speech Separation (CSS / Graph-PIT).

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (Read Straight Through)** | `§8.1` → `§8.2` → `§8.3` core (ICA → AuxIVA → ILRMA → projection back) → `§8.4.1` & `§8.4.3`–`§8.4.5` → `§8.5` → `§8.6` core (masks, uPIT, Conv-TasNet / TF-GridNet / TIGER, ArrayDPS, CSS / Graph-PIT) → `§8.7` | Hear real two-talker overlap and all three permutation failures; master the four permutation locks, CGMM-to-cACGMM ladder, neural tensor flows, and CSS stitching |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§8.3` (ISS proof, MNMF / FastMNMF2, OverIVA, TRINICON), `§8.4.2` (safe activity-constrained cACGMM EM), `§8.6` (mixture & STFT consistency) | Study inversion-free rank-one updates, full-band shared joint diagonalization, overdetermined orthogonal complements, safe spherical EM, and consistency projection order |

> **Listen first, then experiment hands-on**: Start with the zero-Oracle real multi-microphone clinic in §8.1 (Group G07). Then launch the zero-install browser lab—**[Blind Source Separation Interactive Lab](../assets/readme/lab/separation-lab.html?lang=en)**—to drag the unmixing angle, squeeze the Gaussian bell back into a speech spire, and toggle cross-frequency permutation locking. Run [Micro-Toy toy09 (ICA Kurtosis and Permutation Alignment)](../micro_toys/toy09_ica_kurtosis_perm.py), [Micro-Toy toy16 (uPIT and Dual-Mode Silence-Aware Loss)](../micro_toys/toy16_upit_graph_pit.py), and [Micro-Toy toy18 (Conditional Flow Matching and Euler ODE)](../micro_toys/toy18_flow_matching_ode.py) for fault injection. Pure-NumPy code lives in [`codes/chapters/ch08/`](../codes/chapters/ch08/), open-source audits live in the [Separation Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md), and extended matrix proofs live in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#2-advanced-separation-overiva-fastmnmf-trinicon-and-cacgmm-perturbation) (notation note: Section 2 of the handbook writes this chapter's speaker count $K$ and frame count $T$ as $N$—or target count $N_{\mathrm{tar}}$, source index $n$—and $L$, while keeping STFT index $[k,\ell]$ identical).

<a name="sec-8-1"></a>

### 8.1 Multi-Speaker Speech Separation: The Cocktail Party Problem

#### Real-Voice Clinic and Interactive Lab

Dereverberation strips delayed reflections coming from the **same source** across time. Speech separation disentangles **different sources** overlapping at the same time and frequency. Real-room overlap is far harder than dry synthetic sums because wall reflections smear inter-microphone phase differences and real deployments have no Oracle access to clean reference masks.

Before reading any equations, put on headphones, lower your volume, and audition **Real-Audio Clinic v3 · Group G07 Zero-Oracle Multi-Mic Separation** ($16\ \mathrm{kHz}$, shared clipping-free export gain `1.78`, Tier-A physical recordings and official paper outputs with zero synthetic mixing and zero Oracle masks; full measured metrics live in the [measured metrics index](../assets/real_audio_clinic_v3/MANIFEST.json) and provenance/licenses live in the [Real-Audio Clinic v3 Data Notice](../assets/real_audio_clinic_v3/NOTICE.txt)). The first three clips come from [LOCATA Challenge](https://doi.org/10.5281/zenodo.3630471) Task 2 physical DICIT-array dual-talker room recordings (channels `[0, 3]`, `4.50 s`), while the last two come from the [ArrayDPS Official Demo Page](https://arraydps.github.io/ArrayDPSDemo/) 3-mic SMS-WSJ meeting mixture and unsupervised diffusion posterior output (`4.50 s`):

| Group G07 Zero-Oracle Clip ($16\ \mathrm{kHz},\ 4.50\ \mathrm{s}$) | Source & Blind Processing | Measured SRMR / RMS | Listening & Physical Diagnosis |
|---|---|---|---|
| 1. [Real Dual-Speaker Overlap Mix `g07_real_overlap_mix.wav`](../assets/real_audio_clinic_v3/audio/g07_real_overlap_mix.wav) | LOCATA Task 2 physical two-talker ref mic (ch `[0, 3]`) | RMS `-18.88 dBFS` / Peak `-1.00 dBFS` | Genuine reverberant room capture with two simultaneous talkers |
| 2. [Blind AuxIVA-IP Stream 1 `g07_blind_auxiva_s1.wav`](../assets/real_audio_clinic_v3/audio/g07_blind_auxiva_s1.wav) | 25-iter blind spherical-Laplace AuxIVA-IP + MDP | SRMR **`12.58 dB`** / `|corr|` **`0.0767`** | Unsupervised separation of stream 1 showing real-room BSS ceiling |
| 3. [Blind AuxIVA-IP Stream 2 `g07_blind_auxiva_s2.wav`](../assets/real_audio_clinic_v3/audio/g07_blind_auxiva_s2.wav) | Paired stream 2 from same 25-iter blind AuxIVA-IP | SRMR **`14.02 dB`** / `|corr|` **`0.0767`** | Inter-stream correlation drops to `0.0767` with realistic residual crosstalk |
| 4. [ArrayDPS Official Mixture `g07_arraydps_demo_in.wav`](../assets/real_audio_clinic_v3/audio/g07_arraydps_demo_in.wav) | ArrayDPS official 3-mic SMS-WSJ meeting ref mic | SRMR **`15.96 dB`** / RMS `-18.56 dBFS` | Reverberant multi-mic overlapping mixture with dense masking |
| 5. [ArrayDPS Diffusion Output `g07_arraydps_demo_out.wav`](../assets/real_audio_clinic_v3/audio/g07_arraydps_demo_out.wav) | Unsupervised speech diffusion prior + array likelihood | SRMR **`16.20 dB`** / RMS `-22.07 dBFS` | Natural vocal timbre guided by array physics without metallic artifacts |

Inspect the five paired waveform and spectrogram plots below to see time-frequency sparsification and harmonic preservation across both methods:

![G07 Real Dual-Speaker Overlapping Mixture (LOCATA Task 2 Ref Mic) Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g07_real_overlap_mix.webp)

![G07 Blind AuxIVA-IP Separated Stream 1 (SRMR 12.58 dB, inter-stream corr 0.0767) Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g07_blind_auxiva_s1.webp)

![G07 Blind AuxIVA-IP Separated Stream 2 (SRMR 14.02 dB, inter-stream corr 0.0767) Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g07_blind_auxiva_s2.webp)

![G07 ArrayDPS Official 3-Mic Overlapping Mixture (SRMR 15.96 dB) Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g07_arraydps_demo_in.webp)

![G07 ArrayDPS Official Unsupervised Diffusion Posterior Output (SRMR 16.20 dB) Waveform and Spectrogram](../assets/real_audio_clinic_v3/plots/g07_arraydps_demo_out.webp)

> **Honest Scope Note on Legacy Fault-Contrast Clips**: The five Mandarin male-plus-female clips below remain bundled as a **controlled pedagogical contrast**. Note candidly that this legacy set is an anechoic two-microphone ideal-mask self-mix rather than a real four-mic room capture—Clips 4 and 5 deliberately inject a 1.2 kHz band swap and 0.6 s sign flips. Treat it strictly as an ear-training aid for band permutation and CSS polarity clicks, while anchoring real-world claims in the zero-Oracle Group G07 above (SI-SDR is defined in §8.5):

| Controlled Fault-Contrast Clip (2-Mic Anechoic Contrast: Male A $-38^\circ$ + Female B $+42^\circ$) | Construction Mechanism | Measured SI-SDR (vs. Target) | Pedagogical Fault Diagnosis |
|---|---|---:|---|
| 1. [Male + Female Mix (Contrast)](../assets/real_audio_clinic/audio/g07_overlap_mix.wav) | 2-mic anechoic equal-loudness mix | Male $-0.02\ \mathrm{dB}$ / Female $-0.02\ \mathrm{dB}$ | Equal-loudness overlap baseline for fault audition |
| 2. [Ideal-Mask Output: Male A (Contrast)](../assets/real_audio_clinic/audio/g07_sep_male_a.wav) | Controlled ideal-mask Male A extraction | **$+13.21\ \mathrm{dB}$** ($+13.23\ \mathrm{dB}$ gain) | Clean left-side male reference without faults |
| 3. [Ideal-Mask Output: Female B (Contrast)](../assets/real_audio_clinic/audio/g07_sep_female_b.wav) | Controlled ideal-mask Female B extraction | **$+17.27\ \mathrm{dB}$** ($+17.29\ \mathrm{dB}$ gain) | Clean right-side female reference without faults |
| 4. [Band Permutation Swap (1.2 kHz Split)](../assets/real_audio_clinic/audio/g07_perm_inversion.wav) | $<1.2\ \mathrm{kHz}$ Male A + $\ge 1.2\ \mathrm{kHz}$ Female B | Male drops to **$+5.58\ \mathrm{dB}$** | Male pitch fundamentals stitch awkwardly to female sibilants |
| 5. [CSS Boundary Polarity Flip (0.6 s Blocks)](../assets/real_audio_clinic/audio/g07_css_polarity_click.wav) | Adjacent $0.6\ \mathrm{s}$ chunks stitched without sign alignment | **$5$ polarity clicks** across clip | Sharp audible clicks strike at $0.6, 1.2, 1.8, 2.4,$ and $3.0\ \mathrm{s}$ |

Right after auditioning both sets, launch the **[Blind Source Separation Interactive Lab](../assets/readme/lab/separation-lab.html?lang=en)**. Rotate the unmixing angle to watch the histogram and excess-kurtosis curve sharpen from a wide Gaussian bell back into tall speech spires, then toggle the cross-frequency permutation lock to see band misalignment disappear.

#### Minimal Terminology and `N1–N10` Unified Notation

Under the bookwide `N1–N10` symbol charter, STFT indices use **`[k,\ell]`** (bin $k$ first, frame $\ell$ second). **Speaker count is unified as $K$** (source index $c=1,\dots,K$, reserving $N$ strictly for FFT length), NMF spectral rank is $R$, and absolute loading or floor constants use $\varepsilon$.

| Symbol or Term | Unified Meaning in This Chapter |
|---|---|
| $M,\ K,\ R$ | Microphone count ($m=1,\dots,M$), speaker count ($c=1,\dots,K$), and NMF basis rank ($r=1,\dots,R$) |
| $k,\ \ell,\ T$ | Discrete STFT bin index, frame index, and total frame count ($N$ denotes FFT size) |
| $\vec X[k,\ell],\ \vec S[k,\ell]$ | Multichannel mixture vector ($M\times 1$) and dry source vector ($K\times 1$) at bin $k$, frame $\ell$ |
| $\mathbf A[k],\ \mathbf W[k]$ | $M\times K$ mixing matrix and $M\times M$ unmixing matrix at bin $k$ (row $c$ is $\vec w_c^H[k]$) |
| Dry source / source image / raw unmixed | Dry speech $s_c[n]$ at the lips, single-source waveform at reference mic $r_0$, and unscaled BSS output |
| BSS / GSS / PIT / CSS | Blind Source Separation / Guided Source Separation / Permutation Invariant Training / Continuous Speech Separation |

#### Convolutive Mixtures and Three Algebraic Regimes

At discrete sample $n$, microphone $m$ records the convolution of $K$ dry sources with room impulse responses plus sensor noise $v_m[n]$:

$$x_m[n]=\sum_{c=1}^{K}\sum_{\tau=0}^{L_h-1}
h_{mc}[\tau]\,s_c[n-\tau]+v_m[n].\tag{8-1}$$

Comparing speaker count $K$ with microphone count $M$ in our living-room scene defines three mixing regimes:

- **Determined ($K=M$)**: Two mics capturing two talkers. The square mixing matrix is invertible when steering columns are linearly independent; AuxIVA and ILRMA target this regime.
- **Overdetermined ($K<M$)**: Four or eight mics capturing two talkers. Extra channels suppress diffuse noise (OverIVA or mask-MVDR). Avoid blind PCA truncation, which can discard a quieter speaker in heavy noise.
- **Underdetermined ($K>M$)**: One phone mic ($M=1$) capturing two talkers, or two mics capturing three. No square inverse exists; separation requires full-rank spatial covariances (MNMF / FastMNMF2), sparse masks, or deep neural networks.

#### Narrowband Model, Spatial Statistics, and Mask Roles

Transforming Eq. (8-1) to the STFT domain—assuming the window covers the dominant RIR energy after Chapter 7 MIMO-WPE—turns convolution into a per-bin linear mixture:

$$\vec X[k,\ell]\approx\mathbf A[k]\,\vec S[k,\ell]+\vec V[k,\ell].\tag{8-2}$$

In an ideal free-field far-field plane wave, a uniform linear array of spacing $d$ (mic $1$ at the origin, positive angles clockwise toward $+x$) reduces each column to a pure-phase steering vector:

$$\begin{aligned}
a_m(f,\theta)&=e^{\mathrm{j}(m-1)\phi},\qquad
\phi=2\pi f d\sin\theta/c,\\
\vec a&=[a_1,\dots,a_M]^\top.
\end{aligned}\tag{8-3}$$

Recall spatial aliasing: for $d=4\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, and $\theta=30^\circ$, adjacent phase shifts reach $42^\circ$ at $2\ \mathrm{kHz}$ and $84^\circ$ at $4\ \mathrm{kHz}$. At $8\ \mathrm{kHz}$ ($d>\lambda/2$), $\sin 30^\circ-\lambda/d=-0.571875$ maps to $\theta'\approx -34.88^\circ$, yielding the exact same steering vector.

Real rooms distort $\mathbf A[k]$ with reflections and sensor mismatches, motivating adaptive **Spatial Covariance Matrix (SCM)** estimation (for zero-mean sources uncorrelated with noise):

$$\mathbf R_{xx}[k]=\mathbb{E}\bigl[\vec X[k,\ell]\vec X^H[k,\ell]\bigr]
\approx\mathbf A[k]\mathbf R_{ss}[k]\mathbf A^H[k]+\mathbf R_{vv}[k].\tag{8-4}$$

Whenever you read "time-frequency mask," check which of three distinct roles it plays: (1) **direct single-channel masking**, multiplying $M_c[k,\ell]X_{r_0}[k,\ell]$ before iSTFT; (2) **multichannel covariance weighting**, using nonnegative real $\gamma_c[k,\ell]$ to accumulate SCMs for linear MVDR without altering phase; or (3) **post-beamformer masking**. The table below summarizes all four paradigms in this chapter (mask formulas appear in §8.6):

| Separation Paradigm | Representative Methods | Core Mechanism | Assumptions & Operating Boundaries |
|---|---|---|---|
| Classical BSS (§8.3) | FD-ICA, AuxIVA, ILRMA, FastMNMF2, OverIVA | Statistical independence plus envelope coupling, low-rank bases, or joint diagonalization | Training-free; square methods need $K=M$ and multi-second static windows |
| Activity-guided clustering (§8.4) | CGMM → cACGMM + Souden-MVDR (GSS) | Activity timestamps lock permutations; spherical clustering estimates masks | Training-free separator, strong in heavy reverb; needs activity logs |
| Discriminative deep & CSS (§8.6) | Conv-TasNet, MossFormer2, TF-GridNet, TF-Locoformer, TIGER, Graph-PIT | End-to-end mapping to spectra/masks/waveforms plus sliding-window stitching | Handles mono underdetermined overlap, low latency, and long meetings; domain-bound |
| Physics-guided generative (§8.6) | DiffSep, FlowSep, FLOSS, ArrayDPS, Uni-ArrayDPS | Diffusion/flow speech prior guided by multichannel physical mixture likelihood | High perceptual naturalness, zero-shot array generalization; high multi-step latency |

#### The Three Permutation Ambiguities at a Glance

A living-room mixture never tags Left Male A as "Slot 1" and Right Female B as "Slot 2." This single root cause—**permutation ambiguity**—resurfaces in three distinct forms across the chapter:

| Permutation Type | Where It Happens | Effect on "Male A + Female B" | Solution & Section |
|---|---|---|---|
| **1. Frequency-band permutation** | Per-bin blind separation (FD-ICA) | Low bands keep Male A while high bands swap to Female B (Contrast Clip 4, $+5.58\ \mathrm{dB}$) | AuxIVA envelope rope, ILRMA timbre zipper, FastMNMF2 shared spatial weights (§8.3), GSS schedule pins (§8.4) |
| **2. Training-slot permutation** | Supervised neural training | Network separates cleanly into swapped heads; fixed-index loss punishes it | Permutation Invariant Training PIT / utterance-level uPIT / Graph-PIT (§8.6) |
| **3. Cross-chunk permutation** | Long-meeting sliding windows (CSS) | Chunk 1 puts A in Slot 1, Chunk 2 flips Slot 1 to B or flips sign (Contrast Clip 5) | Overlap correlation matching + polarity/gain calibration + cross-fading (§8.6) |

Keep this three-way map handy. Every algorithm below unlocks one specific row.

<a name="sec-8-2"></a>

### 8.2 Ordering of Processing Modules

Full-duplex multi-microphone front-ends follow [Chapter 10 §10.1 Fig. 22](10_engineering-practice.md#sec-10-1): **Capture → Linear AEC → MIMO-WPE (port `X_wpe`) → Spatial Separation or Beamforming → Per-Stream Post-Processing (RES/NLP + NS/AGC) → ASR**. All routes in this chapter tap **`X_wpe`** under two core rules:

1. **Dereverberate before spatial separation**: Trimming late tails with WPE restores narrowband Eq. (8-2) and tightens directional clusters. Modern end-to-end multichannel neural models (such as Multi-Channel TF-GridNet and SpatialNet) can perform joint dereverberation directly on raw multichannel STFTs in moderate rooms, yet preceding WPE remains valuable in heavy reverberation ($T_{60}>0.7\ \mathrm{s}$) and in all classical BSS/GSS pipelines.
2. **Keep linear spatial separation ahead of per-stream nonlinearities**: Independent per-mic nonlinear gains corrupt inter-channel amplitude and phase ratios, breaking spatial nulls. Place RES, NS, and AGC after separation on single streams.

| Separation Route | Position in Fig. 22 | System Role & Interface Contract |
|---|---|---|
| Classical BSS (§8.3) | Multi-stream trunk after `X_wpe` | Unmixes multichannel spectra; requires projection back or MWF before post-processing |
| Guided Separation (§8.4) | Mask + beamformer branch after `X_wpe` | Uses activity logs to estimate soft masks, then builds SCMs on unnormalized `X_wpe` |
| Deep, Generative & CSS (§8.6) | Bypass after `X_wpe` (or raw multi-mic) | Predicts multi-stream masks/spectra/waveforms; needs chunk stitching and single-talker bypass |

<a name="sec-8-3"></a>

### 8.3 Classical Blind Source Separation: Spires, Bells, and Four Permutation Locks

Blind source separation receives neither clean references nor speaker angles—only the mixed multichannel recording. Figure 102 places classical statistical BSS and modern neural separation onto one two-dimensional map of spatial modeling versus spectral priors.

![Figure 102: Two-dimensional taxonomy of speech separation algorithms across spatial modeling and source spectral priors](../figures_en/fig102_bss_hierarchy.png)

Read Figure 102 diagonally: the lower-left quadrant (FD-ICA → AuxIVA → ILRMA → MNMF/FastMNMF2) spans **training-free statistical separation** that progressively adds cross-frequency envelopes, low-rank NMF timbre, and full-rank jointly diagonalized spatial covariances. The upper-right quadrant (cACGMM/GSS → neural masks/TF-GridNet → end-to-end waveforms and diffusion priors) brings fine time-frequency priors and data-driven learning to underdetermined and heavy-overlap scenes.

#### Core Threshold 8: Why Squeezing a Mixture Back into a Spire Separates Voices

Beginners always ask the same sharp question about ICA: **without knowing the room or speaker locations, how can an algorithm tell a clean single voice apart from a mixture?** The answer comes from the **Central Limit Theorem**. Adding independent random variables always pushes their histogram toward a smooth Gaussian bell curve.

**Two-dice mental check**:

- Roll **one fair die**: outcomes $1$ through $6$ each have probability $1/6$, giving a flat rectangle with excess kurtosis $\kappa=-1.27$.
- Add **two independent dice** (sums $2$ through $12$): extremes $2$ ($1+1$) and $12$ ($6+6$) drop to $1/36$, while the middle sum $7$ climbs to $6/36=1/6$. Adding just two numbers arches the flat box into a **center-heavy Gaussian hill**, pulling excess kurtosis to $-0.63$!

Human speech is far more extreme than dice. A single speaker spends most samples near silence before spiking sharply on voiced bursts, forming a **tall, needle-sharp spire** ($\kappa>0$). Mix Male A and Female B together, and that spire collapses into a round, wide **Gaussian bell** ($\kappa\to 0$). Blind separation is therefore geometrically simple: **rotate the unmixing axes until the output histogram looks most like a sharp spire (maximum kurtosis) and least like a Gaussian bell!**

![Figure 209: Peaky speech spire flattening into a Gaussian bell and the four permutation locks of blind source separation](../figures_en/fig209_ica_spire_bell_and_four_locks.png)

Figure 209 unifies both pillars of blind separation across three panels:

- **Figure 209(a) (Spire flattens to bell)**: Clean speech (solid blue) forms a tall peak ($\kappa>0$); summing two voices (dashed red) flattens it into a Gaussian bell ($\kappa\to 0$).
- **Figure 209(b) (Rotation kurtosis scan)**: Sweeping unmixing angle $\theta$ produces two sharp kurtosis peaks at $35^\circ$ and $125^\circ$ (recovering both clean spires) and a deep Gaussian valley at $80^\circ$.
- **Figure 209(c) (Four permutation locks)**: Independent per-bin FD-ICA scrambles speaker colors across bands. Four locks stitch them cleanly: **(1) Envelope rope (AuxIVA)** ties co-modulated bands, **(2) Timbre zipper (ILRMA)** links harmonics via low-rank NMF bases, **(3) Schedule pins (GSS)** anchor bins via speaker activity logs, and **(4) Spatial signposts (DOA)** align bands by direction of arrival.

#### 10-Line Rotation-Kurtosis Snippet and `toy09` Fault Injection

Mix two sparse speech-like impulses at $36.87^\circ$ (a $3$-$4$-$5$ right triangle) in 10 lines of pure NumPy and watch maximum kurtosis recover the exact mixing angle:

```python
import numpy as np

rng = np.random.default_rng(808)
s = rng.standard_normal((2, 4000)) * (rng.random((2, 4000)) < 0.12)
s = (s - s.mean(1, keepdims=True)) / s.std(1, keepdims=True)
mix = np.array([[0.8, -0.6], [0.6, 0.8]]) @ s       # True mixing angle arctan(3/4) = 36.87 deg
kurt = lambda z: np.mean(((z - z.mean()) / z.std()) ** 4) - 3.0
degs = np.linspace(0, 89.9, 900)
scores = [abs(kurt(np.cos(np.radians(d))*mix[0] + np.sin(np.radians(d))*mix[1]))
        + abs(kurt(-np.sin(np.radians(d))*mix[0] + np.cos(np.radians(d))*mix[1])) for d in degs]
print(f"Max-kurtosis angle: {degs[int(np.argmax(scores))]:.2f} deg (true 36.87 deg)")
```

Run [Micro-Toy toy09 (ICA Kurtosis and Permutation Alignment)](../micro_toys/toy09_ica_kurtosis_perm.py) in your terminal to test synthetic baselines, real two-talker recordings, and both failure modes:

```bash
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --verify                # Baseline: 36.9 deg + aligned bands
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --mode real             # Real speech: kurtosis & band corr
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --break gaussian_source # Fault 1: Gaussian sources stay flat
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --break perm_swap       # Fault 2: cross-band lock off -> swap
```

#### ICA Identifiability and the Minimum Mutual Information Bridge

In noiseless determined mixtures ($K=M$), per-bin unmixing matrix $\mathbf W[k]\in\mathbb{C}^{M\times M}$ stores $\vec w_c^H[k]$ in row $c$:

$$\vec y[k,\ell]=\mathbf W[k]\,\vec x[k,\ell],\qquad
y_c[k,\ell]=\vec w_c^H[k]\,\vec x[k,\ell].\tag{8-5}$$

Why is whitening (decorrelation) alone not enough? Independent standard Gaussian sources have circular density contours that stay identical under any unitary rotation, leaving rotation angles unidentifiable (four-point proof in [E08-17](#e08-17); [Hyvärinen et al. ICA book §7.4](https://www.cs.helsinki.fi/u/ahyvarin/papers/bookfinal_ICA.pdf)). Non-Gaussian heavy tails, time-varying envelopes, or temporal correlation break that rotational symmetry.

Information theory quantifies independence via **mutual information**. A complex linear map $\vec y=\mathbf W\vec x$ scales $2M$-dimensional real volume in $\mathbb R^{2M}$ by $|\det\mathbf W|^2$ (just as $y=wx$ scales 2-D area by $|w|^2$), shifting differential entropy by $2\ln|\det\mathbf W|$:

$$I(y_1,\dots,y_M)=\sum_{c=1}^{M}H(y_c)-H(\vec x)-2\ln|\det\mathbf W|.$$

Replacing $H(y_c)$ with a heavy-tailed negative log-prior $-\ln p(y_c)$ turns minimum mutual information into maximum likelihood. The prior squeezes each channel into a speech spire while the volume barrier $-2\ln|\det\mathbf W|$ prevents rows from collapsing onto one speaker.

##### FD-ICA Frequency-Bin Permutation Ambiguity and Two-Stage Post-Alignment

Early **FD-ICA (Frequency-Domain ICA)** optimizes $\mathbf W[k]$ independently at each bin $k$. Even if every bin separates perfectly, slot $1$ at $500\ \mathrm{Hz}$ and slot $1$ at $2500\ \mathrm{Hz}$ need not belong to the same talker. Classical repair applies two-stage alignment ([Sawada et al., 2004](https://doi.org/10.1109/TSA.2004.832994)):

1. **Stage 1: DOA spatial clustering**: Extract relative inter-mic phase ratios from columns of $\hat{\mathbf A}[k]=\mathbf W^{-1}[k]$, estimate each column's arrival angle $\hat\theta_c[k]$, and cluster directions across bins. This works well below spatial aliasing ($d < \lambda/2$) but becomes ambiguous at high frequencies.
2. **Stage 2: Cross-frequency envelope correlation**: Measure Pearson correlation between amplitude envelopes $e_c[k,\ell]=|y_c[k,\ell]|$ across neighboring and harmonic bins, propagating high-confidence low-band labels upward into aliased high bands.

**FD-ICA failure boundary**: When speakers stand close together or heavy reverberation distorts high-frequency $\hat{\mathbf A}[k]$, post-hoc alignment still leaks swapped high bands. That motivates building permutation locks directly into the joint objective in AuxIVA and ILRMA.

#### AuxIVA: The Envelope Rope and the Sum-Swap Decoupling Step

**AuxIVA (Auxiliary-function-based Independent Vector Analysis, [Ono, WASPAA 2011](https://doi.org/10.1109/ASPAA.2011.6082320))** upgrades scalar $y_c[k,\ell]$ to a broadband vector $\bar{\vec y}_c[\ell]=[y_c[0,\ell],\dots,y_c[F-1,\ell]]^\top$ with spherical complex Laplace prior $\exp(-2r_c[\ell])$. Broadband norm $r_c[\ell]=\|\bar{\vec y}_c[\ell]\|_2$ acts as an envelope rope tying all bins inside one square root, giving the average negative log-likelihood:

$$\begin{aligned}
r_c[\ell]&=\sqrt{\sum_{k=0}^{F-1}|y_c[k,\ell]|^2},\\
J_{\mathrm{IVA}}&=\frac{2}{T}\sum_{c=1}^{M}\sum_{\ell=1}^{T}r_c[\ell]
-2\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.
\end{aligned}\tag{8-6}$$

**Two-bin alignment hand check**: Suppose bin $k_1$ carries two-frame envelopes $[2,0.5]$ and $[0.5,2]$, and bin $k_2$ carries the exact same pair. Swapping rows leaves $|\det\mathbf W|$ unchanged, so alignment minimizes total broadband norm. Aligned co-modulation gives $2\sqrt{2}+1/\sqrt{2}=5/\sqrt{2}$ per frame, totaling $5\sqrt{2}\approx\mathbf{7.071}$. Swapping $k_2$'s slots turns all four norms into $\sqrt{2^2+0.5^2}=\sqrt{4.25}$, raising cost to $4\sqrt{4.25}\approx\mathbf{8.246}>7.071$. The unsupervised objective picks the aligned pairing automatically!

**Key derivation: tangent majorization and the sum-swap magic step.** The coupled square root $\sqrt{\sum_k |y_c[k,\ell]|^2}$ binds every frequency bin together. Three clean steps yield step-size-free closed-form Majorization-Minimization updates:

1. **Cap the square root with a tangent line**: Using $2\sqrt{u}\le u/\sqrt{u_0}+\sqrt{u_0}$ (equality iff $u=u_0$) at previous envelope $\sqrt{u_0}=\max(r_c^{\mathrm{old}}[\ell],\varepsilon_r)>0$:

    $$\frac{2}{T}\sum_{\ell=1}^{T}\sqrt{\sum_{k=0}^{F-1}\bigl|\vec w_c^H[k]\vec x[k,\ell]\bigr|^2}
    \le\frac{1}{T}\sum_{\ell=1}^{T}\frac{1}{r_c^{\mathrm{old}}[\ell]}
    \sum_{k=0}^{F-1}\bigl|\vec w_c^H[k]\vec x[k,\ell]\bigr|^2+\mathrm{const}.$$

2. **Swap summation order to decouple every frequency bin**: Once the square root disappears, exchange $\sum_\ell$ and $\sum_k$. The tangled broadband sum splits instantly into $F$ independent single-bin quadratics:

    $$\frac{1}{T}\sum_{\ell=1}^{T}\frac{1}{r_c^{\mathrm{old}}[\ell]}
    \sum_{k=0}^{F-1}\vec w_c^H[k]\vec x[k,\ell]\vec x^H[k,\ell]\vec w_c[k]
    =\sum_{k=0}^{F-1}\vec w_c^H[k]\underbrace{\left(\frac{1}{T}\sum_{\ell=1}^{T}
    \frac{\vec x[k,\ell]\vec x^H[k,\ell]}{r_c^{\mathrm{old}}[\ell]}\right)}_{\mathbf V_c[k]}\vec w_c[k].$$

3. **Cofactor expansion yields step-size-free Iterative Projection (IP)**: Holding other rows fixed, expand $\det\mathbf W[k]=\vec w_c^H[k]\vec c_c$ along row $c$. Setting the Wirtinger derivative w.r.t. $\vec w_c^*[k]$ to zero gives $\mathbf V_c[k]\vec w_c[k]=\vec c_c/(\vec w_c^H[k]\vec c_c)$, implying $\vec w_c^H[k]\mathbf V_c[k]\vec w_c[k]=1$. Using adjugate identity $\mathbf W^{\mathrm{old}}[k]\vec c_c=(\det\mathbf W^{\mathrm{old}}[k])\vec e_c$ avoids computing cofactors explicitly. Write each updated conjugate row back into $\mathbf W[k]$ immediately before updating the next row ([E08-07](#e08-07), [E08-10](#e08-10)):

$$\begin{aligned}
r_c[\ell]&=\sqrt{\sum_{k=0}^{F-1}|y_c[k,\ell]|^2},\qquad
\mathbf V_c[k]=\frac{1}{T}\sum_{\ell=1}^{T}
\frac{\vec x[k,\ell]\vec x^H[k,\ell]}{r_c[\ell]},\\
\vec u&=\bigl(\mathbf W[k]\mathbf V_c[k]\bigr)^{-1}\vec e_c,\qquad
\vec w_c[k]=\frac{\vec u}{\sqrt{\vec u^H\mathbf V_c[k]\vec u}}.
\end{aligned}\tag{8-7}$$

**Mini $2\times 2$ check**: Take $\mathbf W=\mathbf I_2$ and $\mathbf V=[2,1;\ 1,2]$. Solving $\mathbf W\mathbf V\vec u=\vec e_1$ gives $\vec u=[2/3,-1/3]^\top$ and normalized $\vec w_1=[\sqrt{2/3},-1/\sqrt{6}]^\top$. Writing row 1 back and solving row 2 gives $\vec w_2=[0,1/\sqrt{2}]^\top$. Checking $\vec w_1^\top\mathbf V\vec w_2=0$ confirms strict $\mathbf V$-orthogonality and zero crosstalk.

![Figure 151: Comparison of AuxIVA cross-frequency envelope coupling, ILRMA low-rank spectral bases, and OverIVA background subspace](../figures_en/fig151_auxiva_ilrma_overiva_models.png)

Compare all three panels of Figure 151 (where source count $N$ and activation $\mathbf V_n$ correspond to $K$ and $\mathbf H_c$ in text). Panel (a) shows AuxIVA tying bands with broadband envelope $r_c[\ell]$. Panel (b) shows ILRMA handling synchronized speech via low-rank spectral bases $\mathbf T_c$, and panel (c) shows OverIVA absorbing extra noise via a closed-form background block.

#### Iterative Source Steering (ISS) [★★ Advanced]

Forming $\mathbf V_c[k]$ and inverting $M$ matrices in IP costs $O(TM^3+M^4)$ per bin per sweep. **ISS ([Scheibler & Ono, ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9053556))** treats output channel $p$ as a pivot and applies a rank-one update across all $M$ rows at once: $\mathbf W[k]\leftarrow\mathbf W[k]-\vec v_p\vec w_p^H[k]$. Applying the matrix determinant lemma $\det(\mathbf W-\vec v_p\vec w_p^H)=(1-v_{pp})\det\mathbf W$ and setting each Wirtinger derivative w.r.t. $v_{cp}^*$ to zero yields both off-diagonal and diagonal closed-form branches—cutting cost to $O(TM^2+M^3)$ with zero matrix inversion (see [E08-27](#e08-27)):

$$\begin{aligned}
v_{cp}&=\begin{cases}
\dfrac{\sum_{\ell=1}^{T} r_c[\ell]^{-1}\,y_c[k,\ell]\,y_p^*[k,\ell]}
  {\sum_{\ell=1}^{T} r_c[\ell]^{-1}\,|y_p[k,\ell]|^2},& c\ne p,\\
1-\left(\dfrac{1}{T}\sum_{\ell=1}^{T}
  \dfrac{|y_p[k,\ell]|^2}{r_p[\ell]}\right)^{-1/2},& c=p,
\end{cases}\\
\mathbf W[k]&\leftarrow\mathbf W[k]-\vec v_p\vec w_p^H[k],\qquad
\vec y[k,\ell]\leftarrow\vec y[k,\ell]-\vec v_p\,y_p[k,\ell].
\end{aligned}\tag{8-8}$$

While per-sweep descent matches IP closely at $M=2$, ISS avoids ill-conditioned matrix solves at $M\ge 4$, runs dramatically faster, and extends seamlessly to overdetermined arrays.

#### ILRMA: The Timbre Zipper and the Square-Root Intuition

When Male A and Female B start and stop on the exact same timestamps, AuxIVA's envelope rope loses leverage. **ILRMA ([Kitamura et al., 2016](https://doi.org/10.1109/TASLP.2016.2577880))** applies the second lock—a **low-rank NMF timbre zipper**—modeling speaker $c$'s power spectrogram via $R$ nonnegative spectral bases $\mathbf T_c\in\mathbb R_+^{F\times R}$ and temporal activations $\mathbf H_c\in\mathbb R_+^{R\times T}$ ([E08-08](#e08-08)):

$$\lambda_c[k,\ell]=\sum_{r=1}^{R} T_{c,kr}H_{c,r\ell}.\tag{8-9}$$

Because all bins $k$ share activation $H_{c,r\ell}$, each speaker's pitch fundamental and upper harmonics zip together cleanly. Modeling $y_c[k,\ell]\sim\mathcal{CN}(0,\lambda_c[k,\ell])$ yields the global ILRMA objective:

$$J_{\mathrm{ILRMA}}=\sum_{c,k,\ell}\Bigl(
\frac{|y_c[k,\ell]|^2}{\lambda_c[k,\ell]}+\ln\lambda_c[k,\ell]\Bigr)
-2T\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.\tag{8-10}$$

At fixed $\lambda_c[k,\ell]$, IP or ISS updates $\mathbf W[k]$ directly (replacing $1/r_c[\ell]$ with $1/\lambda_c[k,\ell]$). At fixed $\mathbf W[k]$, updating $\mathbf T_c,\mathbf H_c$ minimizes the **scale-invariant Itakura–Saito (IS) divergence**, giving quiet high-frequency consonants equal weight alongside loud low-frequency vowels. Letting $\mathbf P_c$ be output power and $\mathbf\Lambda_c=\mathbf T_c\mathbf H_c$, update $\mathbf T_c$, refresh $\mathbf\Lambda_c$, then update $\mathbf H_c$ ([E08-13](#e08-13)):

$$\begin{aligned}
\mathbf U_c&=\mathbf P_c\oslash\mathbf\Lambda_c^2,\qquad
\mathbf D_c=\mathbf 1\oslash\mathbf\Lambda_c,\\
\mathbf T_c&\leftarrow\mathbf T_c\odot
\sqrt{(\mathbf U_c\mathbf H_c^\top)\oslash(\mathbf D_c\mathbf H_c^\top)},\\
\mathbf H_c&\leftarrow\mathbf H_c\odot
\sqrt{(\mathbf T_c^\top\mathbf U_c)\oslash(\mathbf T_c^\top\mathbf D_c)}.
\end{aligned}\tag{8-11}$$

**Why does a square root $\sqrt{\cdot}$ wrap the multiplicative update?** The IS divergence balances convex $P/\lambda$ against concave $\ln\lambda$. Applying Jensen's inequality to $1/\sum_r T_{kr}H_{r\ell}$ and a tangent bound to $\ln\lambda$ reduces the auxiliary cost for a single entry $x=T_{kr}>0$ to the elementary AM-GM form

$$g(x)=\frac{c_1}{x}+c_2 x,\qquad c_1=(T_{kr}^{\mathrm{old}})^2[\mathbf U\mathbf H^\top]_{kr},\quad c_2=[\mathbf D\mathbf H^\top]_{kr}.$$

By AM-GM, $\frac{c_1}{x}+c_2 x\ge 2\sqrt{c_1 c_2}$, with equality at $\frac{c_1}{x}=c_2 x$—giving the unique minimizer **$x^\star=\sqrt{c_1/c_2}=T_{kr}^{\mathrm{old}}\sqrt{[\mathbf U\mathbf H^\top]_{kr}/[\mathbf D\mathbf H^\top]_{kr}}$**! That exact balance produces the square root (initialize strictly positive with a small floor to prevent zero lock-in).

##### Nonstationary-Speech Limits of ILRMA and Unified Alternating Pseudocode

Why does ILRMA easily outperform AuxIVA on structured music and clear two-talker dialogue yet hit a ceiling on highly nonstationary speech and long reverberation? First, human pitch and formants glide rapidly across syllables: setting NMF rank $R$ too low ($R=1$) underfits vocal diversity, while setting $R$ too high ($R\ge 20$) decouples frequency bins and weakens the permutation zipper (speech typically uses $R=2$). Second, omitting per-iteration power rescaling across the full `(F, T)` axes causes floating-point underflow or overflow between $\mathbf W[k]$ and $\mathbf T_c$.

The diagram below unifies the alternating tensor flow across AuxIVA, ILRMA, OverIVA, and FastMNMF2:

```text
Multi-mic STFT X: [F, M, T]
  |
  v
[Init] W[k] or Q[k] = I_M; NMF T:(K,F,R), H:(K,R,T), g:(K,M)
  |
  +---------------------------------------------------------------+
  v                                                               |
[Source Spectral Model Update]                                    |
  - AuxIVA:    Broadband norm r_c[l] = sqrt(sum_k |Y_c[k,l]|^2)   |
  - ILRMA / FastMNMF2: IS-NMF update T_c -> refresh Lambda -> H_c |
  |                                                               |
  v                                                               |
[Spatial Demixing / Diagonalizer Update]                          |
  - AuxIVA / ILRMA: IP or inversion-free ISS on W[k] and Y[k,l]   |
  - OverIVA:        Update top K rows W_tar + refresh ortho J[k]  |
  - FastMNMF2:      Update full-band shared g_c + IP on Q[k]      |
  |                                                               |
  v                                                               |
[Full-(F,T) Scale Renormalization] -> Rescale W/Q, Y, T, g        |
  |                                                               |
  +--- Until iter or convergence ---------------------------------+
  | Converged
  v
[Scale Restoration] AuxIVA/ILRMA: Reg. MDP | FastMNMF2: Diag MWF
```

Below is runnable pure-NumPy pseudocode for **ILRMA with inversion-free ISS, full-axis `(F, T)` rescaling, and regularized MDP projection back**:

```python
def ilrma_iss_separate(X, n_basis=2, n_iter=40, ref_mic=0, eps=1e-10, seed=2026):
    """Determined mix (M=K): X complex128 (F, M, T) -> ref-mic source images (F, M, T)."""
    rng = np.random.default_rng(seed)
    F, M, T = X.shape
    Y = X.copy()                                         # Initial W = I_M => Y = X
    W = np.broadcast_to(np.eye(M, dtype=np.complex128), (F, M, M)).copy()
    T_nmf = rng.uniform(0.1, 1.0, size=(M, F, n_basis))
    H_nmf = rng.uniform(0.1, 1.0, size=(M, n_basis, T))
    Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)

    for _ in range(n_iter):
        P_y = np.maximum(np.abs(Y.transpose(1, 0, 2)) ** 2, eps)
        # 1) IS-NMF multiplicative update: T -> refresh Lambda -> H
        inv_L = 1.0 / Lambda
        T_nmf *= np.sqrt(np.einsum("mft,mrt->mfr", P_y * inv_L * inv_L, H_nmf) /
                         np.maximum(np.einsum("mft,mrt->mfr", inv_L, H_nmf), eps))
        Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)
        inv_L = 1.0 / Lambda
        H_nmf *= np.sqrt(np.einsum("mft,mfr->mrt", P_y * inv_L * inv_L, T_nmf) /
                         np.maximum(np.einsum("mft,mfr->mrt", inv_L, T_nmf), eps))
        Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)

        # 2) Inversion-free ISS spatial update (pivot p = 0..M-1)
        w_aux = 1.0 / Lambda
        for p in range(M):
            Yp = Y[:, p, :]
            denom = np.maximum(np.einsum("mft,ft->mf", w_aux, np.abs(Yp) ** 2), eps)
            numer = np.einsum("mft,fmt,ft->mf", w_aux, Y, np.conj(Yp))
            v = numer / denom
            v[p, :] = 1.0 - 1.0 / np.sqrt(np.maximum(denom[p, :] / T, eps))
            Y -= v.T[:, :, None] * Yp[:, None, :]
            W -= v.T[:, :, None] * W[:, p : p + 1, :]

        # 3) Full-(F, T) scale renormalization to prevent overflow/underflow
        scales = np.sqrt(np.maximum(np.mean(np.abs(Y) ** 2, axis=(0, 2)), eps))
        Y /= scales[None, :, None]
        W /= scales[None, :, None]
        T_nmf /= (scales ** 2)[:, None, None]
        Lambda /= (scales ** 2)[:, None, None]

    # 4) Regularized MDP projection back to reference mic
    Y_out = np.zeros_like(Y)
    for k in range(F):
        W_inv = np.linalg.solve(W[k] + 1e-10 * np.eye(M), np.eye(M))
        Y_out[k] = W_inv[ref_mic, :][:, None] * Y[k]
    return Y_out
```

#### Underdetermined and Overdetermined Extensions: MNMF, FastMNMF2, OverIVA, and TRINICON [★★ Advanced]

For **underdetermined mixtures ($K>M$)** or diffuse reverberant sources, square demixing breaks down. **Full-rank MNMF ([Sawada et al., 2013](https://doi.org/10.1109/TASL.2013.2239990))** models each source image as $\vec c_c[k,\ell]\sim\mathcal{CN}(\vec 0,\lambda_c[k,\ell]\mathbf G_c[k])$ with total covariance $\mathbf R[k,\ell]=\sum_{c=1}^K\lambda_c[k,\ell]\mathbf G_c[k]$, then reconstructs each source via Multichannel Wiener Filtering (MWF; single-bin limits in [E08-14](#e08-14)):

$$\begin{aligned}
J_{\mathrm{MNMF}}&=\sum_{k,\ell}\Bigl(\ln\det\mathbf R[k,\ell]
+\vec x^H[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell]\Bigr),
\end{aligned}\tag{8-12}$$

$$\hat{\vec c}_c[k,\ell]=\mathbf R_c[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell].\tag{8-13}$$

Full-rank MNMF requires an $O(M^3)$ inversion at every time-frequency bin. **FastMNMF / FastMNMF2 ([Sekiguchi et al., 2020](https://doi.org/10.1109/TASLP.2020.3019181))** constrains all $\mathbf G_c[k]$ at bin $k$ to be jointly diagonalized by one shared invertible matrix $\mathbf Q[k]$, turning matrix inversions into scalar divisions at $O(M^2)$ cost and cutting 16-mic compute by $54\times$ (Figure 152; three-matrix limit in [E08-18](#e08-18), Jacobian check in [E08-19](#e08-19)):

$$\begin{aligned}
\mathbf Q[k]\mathbf G_c[k]\mathbf Q^H[k]&=\operatorname{diag}(\vec g_c[k]),\qquad
\tilde{\vec x}[k,\ell]=\mathbf Q[k]\vec x[k,\ell],\\
d_m[k,\ell]&=\sum_{c=1}^{K}\lambda_c[k,\ell]\,g_{c,m}[k],
\end{aligned}\tag{8-14}$$

$$J_{\mathrm{FastMNMF}}=\sum_{k,\ell,m}\left(\frac{|\tilde x_m[k,\ell]|^2}{d_m[k,\ell]}+\ln d_m[k,\ell]\right)
-2T\sum_{k=0}^{F-1}\ln\lvert\det\mathbf Q[k]\rvert.\tag{8-15}$$

![Figure 152: FastMNMF shared joint congruence diagonalization and compute scaling versus array size](../figures_en/fig152_fastmnmf_joint_diag.png)

Panel (a) of Figure 152 shows shared $\mathbf Q[k]$ compressing dense spatial matrices into diagonal vectors $\vec g_c[k]$. Panel (b) compares 3-source compute across array sizes, delivering a $25\times$ speedup at $8$ mics and $54\times$ at $16$ mics.

##### FastMNMF2 Full-Band Shared Spatial Weights and Underdetermined MWF

First-generation FastMNMF allowed per-bin diagonal weights $\vec g_c[k]$, leaving cross-frequency alignment weakly coupled through NMF activations. **FastMNMF2** ties the spatial weights into a **frequency-independent nonnegative vector** $\tilde{\vec g}_c\in\mathbb R_+^M$ (with $d_m[k,\ell]=\sum_{c=1}^K \lambda_c[k,\ell]\tilde g_{c,m}$), locking every speaker's bins together while solving underdetermined ($K>M$) and reverberant full-rank mixtures directly:

$$\tilde g_{c,m}\leftarrow \tilde g_{c,m}\sqrt{\frac{\sum_{k,\ell}\lambda_c[k,\ell]\,|\tilde x_m[k,\ell]|^2\,d_m^{-2}[k,\ell]}{\sum_{k,\ell}\lambda_c[k,\ell]\,d_m^{-1}[k,\ell]}},$$

$$\hat{\vec s}_c[k,\ell]=\mathbf Q^{-1}[k]\operatorname{diag}\!\left(\frac{\lambda_c[k,\ell]\,\tilde{\vec g}_c}{\vec d[k,\ell]}\right)\mathbf Q[k]\vec x[k,\ell].$$

Each sweep alternates IS-NMF updates of $\tilde{\vec g}_c$, $\mathbf T_c$, $\mathbf H_c$ with IP updates of $\mathbf Q[k]$ using weighted covariance $\mathbf V_m[k]=\frac{1}{T}\sum_\ell \vec x[k,\ell]\vec x^H[k,\ell]/d_m[k,\ell]$, enforcing $\operatorname{tr}(\mathbf Q[k]\mathbf Q^H[k])=M$ and $\sum_m \tilde g_{c,m}=1$ (absorbing scale factors into $\mathbf T_c$).

For **overdetermined mixtures ($M>K$)**, truncating channels with PCA can discard a quiet target in loud noise ([E08-23](#e08-23)). **OverIVA ([Scheibler & Ono, 2019](https://arxiv.org/html/1905.07880v2))** retains all $M$ channels by splitting $\mathbf W$ into $K\times M$ target rows $\mathbf W_{\mathrm{tar}}$ and an $M_{\mathrm{bg}}\times M$ stationary Gaussian background block $\mathbf U=[\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$ ($M_{\mathrm{bg}}=M-K$).

With empirical covariance $\mathbf C=\frac{1}{T}\sum_\ell\vec x[k,\ell]\vec x^H[k,\ell]$ and row partition $\mathbf C\mathbf W_{\mathrm{tar}}^H=[\mathbf C_1^\top,\mathbf C_2^\top]^\top$ (equivalently $\mathbf W_{\mathrm{tar}}\mathbf C=[\mathbf E_1,\mathbf E_2]$ with $\mathbf E_1\in\mathbb C^{K\times K}$), Schur-complement elimination forces second-order orthogonality between targets and background:

$$\mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H=\mathbf 0
\;\Longleftrightarrow\;
\mathbf J\mathbf C_1=\mathbf C_2.\tag{8-16}$$

This yields the closed-form background block $\mathbf J[k]=\mathbf C_2\mathbf C_1^{-1}=\mathbf E_2^H(\mathbf E_1^H)^{-1}$ (using column pivoting or tiny diagonal loading on $\mathbf E_1$ when ill-conditioned). Each sweep assembles $[\mathbf W_{\mathrm{tar}};\ \mathbf U]$, runs IP on only the $K$ target rows, and refreshes $\mathbf J[k]$—leveraging all $M$ microphones for noise cancellation without wasting work on background rows.

Another branch, **TRINICON (Triple-N ICA for Convolutive Mixtures)**, bypasses the STFT narrowband approximation by unifying non-Gaussianity, nonstationarity, and nonwhiteness in a broadband time-domain FIR demixing objective. It avoids bin permutation naturally, yet requires many FIR taps in long reverb and tracks moving speakers slowly. Extended derivations for MNMF, FastMNMF2, OverIVA, and TRINICON live in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#2-advanced-separation-overiva-fastmnmf-trinicon-and-cacgmm-perturbation).

#### Projection Back and Scale Restoration

Per-bin blind separation leaves arbitrary complex frequency scaling on every output stream, producing severe metallic distortion if inverted directly. For determined mixtures, **Minimum Distortion Principle projection back (MDP, [Murata et al., 2001](https://doi.org/10.1016/S0925-2312(00)00345-3))** sets $\hat{\mathbf A}[k]=(\mathbf W[k]+\varepsilon\mathbf I_M)^{-1}$ (adding tiny Tikhonov regularization against near-singular bin spikes) and restores the physical source-image scale at reference mic $r_0$ ([E08-04](#e08-04), [E08-11](#e08-11)):

$$\tilde Y_c[k,\ell]=\hat A_{r_0,c}[k]\,Y_c[k,\ell].\tag{8-17}$$

Remember that $\sum_c\tilde Y_c=X_{r_0}$ is an algebraic identity of matrix inversion, not proof of clean separation. If mic $r_0$ sits in a deep acoustic null for speaker $c$, choose a cleaner reference channel for that speaker.

![Figure 237: Iterative blind source separation pipelines of AuxIVA, ILRMA, and joint-diagonalization FastMNMF2](../figures_en/fig237_auxiva_ilrma_fastmnmf2_flow.png)

Figure 237 compares the iterative loops of three classical statistical separators side by side. AuxIVA and ILRMA lock permutations via broadband envelopes and low-rank NMF before MDP projection back, while FastMNMF2 uses shared joint diagonalization $\mathbf Q[k]$ and underdetermined MWF to handle $K>M$ and reverberant mixtures.

**Classical BSS Family Selection Guide**:

| Classical Method | Regime | Permutation Lock | Per-Bin Strength | Primary Failure Boundary |
|---|---|---|---|---|
| **FD-ICA** | $K=M$ | Post-hoc DOA + envelope alignment | Simple per-bin decoupling | High-frequency aliasing and reverb cause swapped bins |
| **AuxIVA-IP / ISS** | $K=M$ | Broadband envelope rope $r_c[\ell]$ | Fast, training-free; ISS $O(TM^2)$ | Fails on synchronized start/stop; static-source assumption |
| **ILRMA** | $K=M$ | Low-rank NMF timbre zipper ($R\approx 2$) | Faster convergence, cleaner timbre | Large $R$ breaks lock; degrades in long reverb |
| **OverIVA** | $M>K$ | Target IVA + orthogonal noise block | Uses all $M$ mics without PCA loss | Needs target count $K$; weaker on nonstationary noise |
| **FastMNMF2** | Any (incl. $K>M$) | Shared $\mathbf Q[k]$ + full-band $\tilde{\vec g}_c$ | Full-rank SCM in reverb, underdetermined | Approximate joint diagonalization mismatch for $K\ge 3$ |
| **TRINICON** | Broadband FIR | Time-domain FIR avoids bin swaps | Unifies non-Gaussian/nonstationary/nonwhite | Large FIR tap count; slow adaptation to moving talkers |

On $3\ \mathrm{s}$ of $8\ \mathrm{kHz}$ audio ($F=129,T=372$), two-mic AuxIVA needs only $516$ complex parameters and finishes in a few hundred milliseconds on CPU.

<a name="sec-8-4"></a>

### 8.4 GSS: Spatial Clustering from CGMM to cACGMM and Activity-Guided Separation

In reverberant dinner parties (CHiME-5/6) and high-overlap meetings (AliMeeting / NOTSOFAR-1) with rapid interruptions and ambient noise, purely blind methods still suffer band swaps. **Guided Source Separation (GSS, [Boeddeker et al., CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf))** deploys Figure 209's third lock—**external speaker activity logs (schedule pins)**—to anchor cluster indices across all bins, then estimates soft masks via directional clustering for MVDR beamforming.

Start with the three-lane architecture in Figure 37, noting the vital split: **Lane 2 finds directions; Lane 3 preserves raw amplitude.**

![Figure 37: Three-lane data flow of Guided Source Separation covering activity guidance, spherical clustering, and raw-power preservation](../figures_en/fig37_gss_flow.png)

Read Figure 37 from top to bottom across its three lanes:

- **Lane 1 · External activity guidance (who speaks when)**: Diarization timestamps mark each speaker's active intervals, paired with an always-active background noise class so silent frames never corrupt speaker clusters.
- **Lane 2 · Spherical directional clustering (target and interference masks)**: Multichannel spectra (after WPE dereverberation) are unit-normalized to strip loudness and retain inter-mic phase differences, then clustered by activity-gated cACGMM into soft posterior masks.
- **Lane 3 · Raw-magnitude preservation and beamforming**: Keep an **unnormalized** copy of the multichannel spectra, weight it with Lane 2's masks to build true-power SCMs, and apply Souden-MVDR weights to the raw spectra for clean target extraction.

<a name="sec-8-4-1"></a>

#### 8.4.1 From CGMM to cACGMM: The Unit-Sphere Normalization Step

Why does GSS normalize every multichannel vector to unit length before clustering instead of running a Gaussian mixture directly on raw spectra? Walking up the **CGMM → cACGMM ladder** makes the reason straightforward:

1. **Step 1: CGMM (Complex Gaussian Mixture Model)**. Modeling raw vectors as power-scaled Gaussians $\vec Y[k,\ell]\mid j\sim\mathcal{CN}(\vec 0,\ \phi_j[k,\ell]\mathbf R_j[k])$ runs into massive speech dynamic range—stressed vowels sit tens of decibels above soft fricatives. One speaker's points stretch out from the origin into a **long radial ray**, forcing EM to estimate per-bin scalar powers $\phi_j[k,\ell]$ alongside every covariance $\mathbf R_j[k]$.
2. **Bridge step: Unit-sphere normalization**. Divide every non-silent vector ($\|\vec Y[k,\ell]\|_2>\varepsilon_E$) by its own norm onto the complex unit sphere: $\vec z[k,\ell]=\vec Y[k,\ell]/\|\vec Y[k,\ell]\|_2$.
3. **Step 2: cACGMM (Complex Angular Central Gaussian Mixture Model, [Ito et al., EUSIPCO 2016](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf))**. Stripping magnitude turns a single-source vector $\vec Y=s\vec a$ into $\vec z=e^{\mathrm{j}\angle s}\frac{\vec a}{\|\vec a\|_2}$. Volatile loudness $|s|$ vanishes while the **inter-microphone relative phase fingerprint** stays $100\%$ intact! Long rays collapse into tight directional caps on the unit sphere, completely immune to volume swings.

![Figure 210: Transition from CGMM radial rays to tight cACGMM directional caps via unit-sphere normalization](../figures_en/fig210_cgmm_vs_cacgmm_sphere.png)

Figure 210 illustrates that geometric leap: (a) loudness swings stretch two talkers into long radial rays under CGMM, (b) dividing by norm $\vec z[k,\ell]=\vec Y[k,\ell]/\|\vec Y[k,\ell]\|_2$ projects all rays onto the unit shell, and (c) cACGMM clusters two compact directional arcs immune to loudness variations.

Integrating out radial magnitude $r=\|\vec Y\|_2$ over $2M$-dimensional spherical shell volume $r^{2M-1}\,\mathrm{d}r$ via $\int_0^\infty r^{2M-1}e^{-r^2 q}\,\mathrm{d}r=\frac{(M-1)!}{2}q^{-M}$ yields the **cACG directional density**:

$$\begin{aligned}
q_j[k,\ell]&=\vec z^H[k,\ell]\mathbf B_j^{-1}[k]\vec z[k,\ell],\\
p\bigl(\vec z[k,\ell]\mid\mathbf B_j[k]\bigr)
&\propto\frac{\bigl(q_j[k,\ell]\bigr)^{-M}}{\det\mathbf B_j[k]},\qquad
\|\vec z[k,\ell]\|_2=1.
\end{aligned}\tag{8-18}$$

Here $\mathbf B_j[k]\succ\mathbf 0$ is class $j$'s scale-invariant shape matrix (normalized to $\operatorname{tr}(\mathbf B_j)=M$ solely to remove arbitrary scaling, not acoustic power).

Now add binary speaker activity gates $a_j[\ell]\in\{0,1\}$ plus constant background gate $a_0[\ell]\equiv 1$. Whenever Male A speaks solo for even one second ($a_2[\ell]=0$), the gate pins every frequency bin to "Male A's cluster," wiping out cross-frequency permutation. Lane 3 then completes **MIMO-WPE → activity-gated cACGMM → raw-power SCM → Souden-MVDR**.

<a name="sec-8-4-2"></a>

#### 8.4.2 Activity-Constrained EM Iterations [★★ Advanced]

EM alternates between assigning frame masks $\gamma_j$ and refining cluster shapes $\mathbf B_j$ on the unit sphere:

- **E-step (activity-gated responsibilities)**: On active points, weight densities by active-class priors (constant noise class $j=0$ keeps the denominator nonzero during silence):

$$\begin{aligned}
\pi_{j,\ell}^{\mathrm{act}}
&=\frac{a_j[\ell]\pi_j}{\sum_{j'} a_{j'}[\ell]\pi_{j'}},\\
\gamma_j[k,\ell]&=\frac{a_j[\ell]\pi_j\,p_j(\vec z[k,\ell])}
{\sum_{j'} a_{j'}[\ell]\pi_{j'}\,p_{j'}(\vec z[k,\ell])}.
\end{aligned}\tag{8-19}$$

- **M-step (shape-matrix fixed-point update)**: Geometrically, a directional talker stretches $\mathbf B_j$ into a narrow ellipsoid along its steering vector, whereas diffuse noise stays nearly spherical ($\approx\mathbf I_M$). Minimizing $J_{\mathrm{cACG}}(\mathbf B)=\sum_\ell\gamma_\ell[\ln\det\mathbf B+M\ln(\vec z_\ell^H\mathbf B^{-1}\vec z_\ell)]$ via matrix perturbation and MM tangent bounds yields the fixed-point update (proof in the [Advanced Handbook](../deep-dives_en/separation-tracking-advanced.md#23-cacgmm-matrix-perturbation-mm-monotonicity-and-activity-gating-pitfall); hand check in [E08-09](#e08-09)):

$$\begin{aligned}
q_\ell^{(r)}&=\vec z_\ell^H\bigl(\mathbf B^{(r)}\bigr)^{-1}\vec z_\ell,\\
\widetilde{\mathbf B}^{(r+1)}
&=\frac{M}{\sum_\ell\gamma_\ell}
\sum_\ell\frac{\gamma_\ell}{q_\ell^{(r)}}\vec z_\ell\vec z_\ell^H,\qquad
\mathbf B^{(r+1)}=M\frac{\widetilde{\mathbf B}^{(r+1)}}{\operatorname{tr}\widetilde{\mathbf B}^{(r+1)}}.
\end{aligned}\tag{8-20}$$

Add tiny shrinkage toward $\mathbf I_M$ to prevent rank-one collapse. Watch one subtle pitfall: the activity-conditioned marginal log-likelihood is

$$\ell(\vec\pi,\mathbf B)
=\sum_\ell\ln\!\left(\sum_j a_j[\ell]\pi_j p_j(\vec z_\ell)\right)
-\sum_\ell\ln\!\left(\sum_j a_j[\ell]\pi_j\right).\tag{8-21}$$

Because the second term also depends on $\pi_j$, naive mean updates $\pi_j\leftarrow\frac{1}{T}\sum_\ell\gamma_{j,\ell}$ do not always increase Eq. (8-21) monotonically (three-frame counterexample in [E08-12](#e08-12)).

##### Production GSS Context Expansion, Safe log-sum-exp E-Step, and Pseudocode

In real meetings (CHiME-6/8 and NOTSOFAR-1), a short $1.5\ \mathrm{s}$ utterance lacks enough solo frames to estimate $\mathbf B_j[k]$ reliably. Production GSS pads each target segment $[t_s,t_e]$ with $15\ \mathrm{s}$ of left and right context:

```text
Long Multi-Mic Meeting + RTTM -> Slice [t_s - 15s, t_e + 15s] context
  |
  +-> [Lane 1: MIMO-WPE] Dereverberated X_wpe: [F, M, T_ext]
  |        |                                      |
  |        v                                      | (Keep unnormalized!)
  |   [Unit-Sphere Norm] Z = X_wpe / ||X_wpe||_2  |
  |        |                                      |
  |        v                                      |
  +-> [Lane 2: Activity-Gated cACGMM EM (20 it)]  |
  |     * Safe E-step: Set inactive log_s = -inf  |
  |       BEFORE log-sum-exp over active classes! |
  |     * Safe M-step: Update B_j -> Hermitianize |
  |       -> trace=M + shrink to I_M (if <M, I_M) |
  |        |                                      |
  |        v Soft mask gamma_{j*}: [F, T_ext]     |
  +-> [Lane 3: Build R_tar, R_int on raw X_wpe] <-+
           |
           v
      [Max Posterior-SNR Ref Mic r* + Souden-MVDR] -> Crop [t_s, t_e]
```

One classic **numerical underflow bug** occurs in the E-step: if you subtract the global maximum log-score across all classes before multiplying by activity mask $a_j[\ell]$, an **inactive class** with a huge log-likelihood can shift every active class so far negative that `exp` underflows to `0.0`, producing `0/0` `NaN` posteriors. Always **set inactive class log-scores to $-\infty$ first, then apply `log-sum-exp` strictly over active support**:

$$L_j[k,\ell]=\begin{cases}
\ln\pi_j[k]-\ln\det\mathbf B_j[k]-M\ln\!\bigl(\vec z^H[k,\ell]\mathbf B_j^{-1}[k]\vec z[k,\ell]\bigr),& a_j[\ell]=1,\\
-\infty,& a_j[\ell]=0,
\end{cases}$$

$$\gamma_j[k,\ell]=\frac{\exp\!\bigl(L_j[k,\ell]-\max_i L_i[k,\ell]\bigr)}{\sum_i\exp\!\bigl(L_i[k,\ell]-\max_m L_m[k,\ell]\bigr)}.$$

Below is runnable pure-NumPy pseudocode for the safe cACGMM EM core (including non-silent bin filtering, low-sample fallback to $\mathbf I_M$, and shrinkage regularization):

```python
def gss_cacgmm_em_safe(X_wpe, activity, n_iter=20, shrink=1e-3, eps=1e-10):
    """X_wpe: complex128 (F, M, T); activity: bool (K_all, T), last row = noise."""
    F, M, T = X_wpe.shape
    K_all = activity.shape[0]
    norms = np.maximum(np.sqrt(np.sum(np.abs(X_wpe) ** 2, axis=1, keepdims=True)), eps)
    Z = X_wpe / norms
    valid_tf = norms[:, 0, :] > 1e-6

    I_M = np.eye(M, dtype=np.complex128)
    B = np.broadcast_to(I_M, (F, K_all, M, M)).copy()
    pi_w = np.ones((F, K_all), dtype=np.float64) / K_all

    for _ in range(n_iter):
        # 1) Safe E-step: mask inactive log-scores to -inf BEFORE log-sum-exp
        log_s = np.full((F, K_all, T), -np.inf, dtype=np.float64)
        for k in range(F):
            Zk = Z[k]
            for j in range(K_all):
                idx = np.where(activity[j])[0]
                if len(idx) == 0:
                    continue
                _, logdet = np.linalg.slogdet(B[k, j])
                BiZ = np.linalg.solve(B[k, j], Zk[:, idx])
                quad = np.maximum(np.real(np.sum(np.conj(Zk[:, idx]) * BiZ, axis=0)), eps)
                log_s[k, j, idx] = np.log(max(pi_w[k, j], eps)) - np.real(logdet) - M * np.log(quad)

        max_ls = np.max(log_s, axis=1, keepdims=True)
        max_ls = np.where(np.isfinite(max_ls), max_ls, 0.0)
        exp_ls = np.exp(log_s - max_ls)
        gamma = exp_ls / np.maximum(np.sum(exp_ls, axis=1, keepdims=True), eps)

        # 2) Safe M-step: fixed-point update + Hermitianize + trace norm + fallback
        for k in range(F):
            Zk = Z[k]
            for j in range(K_all):
                gw = gamma[k, j] * valid_tf[k]
                w_sum = float(np.sum(gw))
                pi_w[k, j] = max(w_sum / max(int(np.sum(valid_tf[k])), 1), 1e-4)
                if w_sum < M:
                    B[k, j] = I_M.copy()
                    continue
                BiZ = np.linalg.solve(B[k, j], Zk)
                quad = np.maximum(np.real(np.sum(np.conj(Zk) * BiZ, axis=0)), eps)
                wt = gw / quad
                B_new = (M / w_sum) * ((Zk * wt[None, :]) @ Zk.conj().T)
                B_new = 0.5 * (B_new + B_new.conj().T)
                B_new = (M / max(float(np.real(np.trace(B_new))), eps)) * B_new
                B[k, j] = (1.0 - shrink) * B_new + shrink * I_M
    return gamma
```

<a name="sec-8-4-3"></a>

#### 8.4.3 Activity-Gating Hand Check and Label-Error Counterexample

![Figure 153: Unit-sphere directional clustering in cACGMM and GSS bleeding caused by missed diarization labels](../figures_en/fig153_cacgmm_sphere_gss_error.png)

Figure 153 reveals how diarization errors propagate. Panel (a) displays real spherical clusters. Panel (b) shows that if Female B is missed from $3.0$ to $4.2\ \mathrm{s}$ ($a_B=0$), the safe E-step sets her log-score to $-\infty$, forcing target posterior $\gamma_B\equiv 0$ and interference posterior $1-\gamma_B\equiv 1$. **Her genuine speech is not only excluded from $\hat{\mathbf R}_{\mathrm{tar}}$, it is accumulated directly into $\hat{\mathbf R}_{\mathrm{int}}$ so MVDR places a deep spatial null right onto her voice and chops her words to silence!** Production pipelines mitigate this by dilating RTTM boundaries by $\pm 0.25$–$1.0\ \mathrm{s}$ and keeping a small soft prior floor near segment edges without dropping activity gating entirely.

**Three-frame miss and false-alarm check**: Order classes as (Speaker 1, Speaker 2, background) with $\vec\pi=[0.4,0.4,0.2]^\top$ and directional densities $[8,1,1]$, $[1,8,1]$, $[1,1,1]$ (truth: Speaker 1 solo, Speaker 2 solo, silence). Accurate labels give Speaker 1 posterior $3.2/3.4\approx 0.9412$ on frame 1 and $0$ on frame 3. Missing $a_1=0$ on frame 1 zeroes out the posterior despite density $8$. Falsely setting $a_1=1$ on silent frame 3 awards pure noise a $2/3$ target weight and pollutes the target SCM (code in the [activity-gating demo](../codes/chapters/ch08/gss_activity_error_demo.py); DER metrics in [Chapter 15 §15.4](15_target-extraction-diarization.md#sec-15-4)).

<a name="sec-8-4-4"></a>

#### 8.4.4 Mask-Weighted Covariances, Beamformer Weights, and Effective Sample Count

Back in Lane 3 of Figure 37, combine soft masks $\gamma[k,\ell]$ with **unnormalized** dereverberated spectra $\vec Y[k,\ell]$ to form target and interference SCMs, while monitoring Kish's effective sample count $N_{\mathrm{eff}}[k]$ to catch single-frame dominance ([E08-05](#e08-05)):

$$\mathbf R_{\mathrm{tar}}[k]
=\frac{\sum_\ell\gamma[k,\ell]\,\vec Y[k,\ell]\vec Y^H[k,\ell]}
{\sum_\ell\gamma[k,\ell]+\varepsilon},\tag{8-22}$$

$$N_{\mathrm{eff}}[k]
=\frac{\bigl(\sum_\ell\gamma[k,\ell]\bigr)^2}
{\sum_\ell\gamma^2[k,\ell]}.\tag{8-23}$$

**Two-mic masked MVDR check**: Take snapshots $\vec Y_1=[1,1]^\top$ and $\vec Y_2=[1,-1]^\top$ with target masks $\gamma=[0.9,0.1]$ and interference masks $1-\gamma=[0.1,0.9]$. Equation (8-22) yields $\mathbf R_{\mathrm{tar}}=[1,0.8;\ 0.8,1]$ and $\mathbf R_{\mathrm{int}}=[1,-0.8;\ -0.8,1]$.

Normalizing the principal eigenvector at mic $1$ gives RTF $\vec h_{\mathrm{rtf}}=[1,1]^\top$ and MVDR weights $\vec w=[0.5,0.5]^\top$. This passes the in-phase target cleanly ($\vec w^H\vec Y_1=1$) and nulls the out-of-phase interferer completely ($\vec w^H\vec Y_2=0$). Strong anisotropic interference leaking into $\gamma$ can tilt the principal eigenvector and cause target cancellation.

<a name="sec-8-4-5"></a>

#### 8.4.5 Runnable cACGMM–SCM–MVDR Teaching Pipeline

Our [GSS teaching core module](../codes/chapters/ch08/core/gss_teaching.py) and [GSS demo script](../codes/chapters/ch08/examples/gss_teaching_demo.py) run a pure-NumPy two-mic `cACGMM → masked SCM → MVDR` loop ($16\ \mathrm{kHz}$, $2\ \mathrm{s}$ synthetic two-talker mix, target active on $[0.2,1.45)\ \mathrm{s}$):

| Matched Evaluation Window | Zero-Mean SI-SDR ($\mathrm{dB}$) | Pipeline Behavior |
|---|---:|---|
| Raw reference mic 1 mixture | $1.28$ | Strong opposing interferer plus sensor noise |
| Correct-label GSS output | **$13.76$** | Spherical clustering + MVDR nulling (**`+12.48 dB`** gain) |
| Missed-target-label output | $1.28$ | Zero gate safely falls back to reference mic 1 |

Audition the five shared-gain controlled synthetic WAV clips (lower volume first; index in the [GSS audio manifest](../codes/chapters/ch08/gss_audio/MANIFEST.json)): [Source 1](../codes/chapters/ch08/gss_audio/source_1.wav) | [Source 2](../codes/chapters/ch08/gss_audio/source_2.wav) | [2-Mic Mix](../codes/chapters/ch08/gss_audio/mixture.wav) | [Correct-Label Output](../codes/chapters/ch08/gss_audio/enhanced_correct.wav) | [Missed-Label Output](../codes/chapters/ch08/gss_audio/enhanced_missed.wav). For GPU-accelerated meeting batches, see [GPU-GSS](https://github.com/desh2608/gss).

![Figure 238: Industrial three-lane Guided Source Separation (GSS) meeting pipeline with missed-diarization guard](../figures_en/fig238_gss_three_lane_meeting_flow.png)

Figure 238 traces the industrial meeting GSS loop from $\pm 15\ \mathrm{s}$ RTTM context expansion and MIMO-WPE dereverberation through the critical split between unit-sphere cACGMM clustering and unnormalized Souden-MVDR beamforming. The side guard highlights how missed diarization leaks target speech into $\mathbf R_{\mathrm{int}}$ and causes self-cancellation, along with context and boundary-padding mitigations.

<a name="sec-8-5"></a>

### 8.5 Separation Metrics and Dataset Conventions

#### SI-SDR Orthogonal Geometry and CI-SDR

Classical waveform SNR penalizes harmless volume scaling (halving amplitude drops SNR from $+\infty$ to $+6.02\ \mathrm{dB}$). **Scale-Invariant Signal-to-Distortion Ratio (SI-SDR, [Le Roux et al., ICASSP 2019](https://www.merl.com/publications/docs/TR2019-013.pdf))** projects zero-mean estimate $\hat{\vec s}$ orthogonally onto reference $\vec s$, defining target $\vec s_{\mathrm{tar}}=\alpha\vec s$ and perpendicular distortion $\hat{\vec s}-\vec s_{\mathrm{tar}}$—geometrically $10\log_{10}(\cot^2\phi)$:

$$\begin{aligned}
\alpha&=\frac{\langle\hat{\vec s},\vec s\rangle}{\|\vec s\|_2^2},\qquad
\vec s_{\mathrm{tar}}=\alpha\vec s,\\
\mathrm{SI\text{-}SDR}&=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-24}$$

![Figure 154: Orthogonal projection geometry of SI-SDR, gain invariance, and silent-segment degeneration warning](../figures_en/fig154_sisdr_orthogonal_projection.png)

Figure 154 highlights two blind spots of SI-SDR. First, **polarity blindness**: an inverted waveform $\hat{\vec s}=-\vec s$ still scores $+\infty\ \mathrm{dB}$, hiding CSS boundary clicks. Second, **shift and filtering sensitivity**: even a one-sample shift tanks the score ([E08-01](#e08-01)), and silent references are undefined. Full evaluation protocols pairing SI-SDR with PESQ, STOI, and ASR WER live in [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5); always report SI-SDR improvement (SI-SDRi) under matched scripts and reference channels.

To tolerate benign short delays and linear equalization, **Convolutive-Invariant SDR (CI-SDR, [Boeddeker et al., ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9414661))** projects onto an $L$-tap causal convolution matrix $\mathbf T_L(\vec s)\in\mathbb R^{(N_s+L-1)\times L}$ (reducing to SI-SDR at $L=1$; overfitting bounds in [E08-25](#e08-25)):

$$\begin{aligned}
\hat{\vec h}_\star&=\arg\min_{\vec h\in\mathbb R^L}
\|\hat{\vec s}_{\mathrm{pad}}-\mathbf T_L(\vec s)\vec h\|_2^2,\qquad
\vec s_{\mathrm{tar}}=\mathbf T_L(\vec s)\hat{\vec h}_\star,\\
\mathrm{CI\text{-}SDR}&=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}_{\mathrm{pad}}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-25}$$

#### Public Benchmarks Quick Reference

Avoid comparing decibel scores across different corpora or mismatched training setups—keep dynamic mixing (DM) separate from fixed-mix scores, `mix_clean` separate from noisy `mix_both`, and dry anechoic targets separate from reverberant direct targets. The table below maps ten core separation and meeting CSS benchmarks:

| Dataset | Array & Rate | Primary Task & Key Protocol |
|---|---|---|
| **WSJ0-2mix / 3mix** | Mono, $8/16\ \mathrm{kHz}$ | Clean, anechoic overlap sandbox ([Hershey et al., 2016](https://www.merl.com/publications/TR2016-003)) |
| **WHAMR!** | $1/2$-mic, $8/16\ \mathrm{kHz}$ | Real cafeteria noise plus reverb up to $1.0\ \mathrm{s}$; declare dry vs. reverberant target ([WHAMR! paper](https://doi.org/10.1109/ICASSP40776.2020.9053327)) |
| **LibriMix / SparseLibriMix** | Mono, $8/16\ \mathrm{kHz}$ | Open LibriSpeech + WHAM! corpus; Sparse covers `0%–100%` overlap ([LibriMix](https://arxiv.org/abs/2005.11262)) |
| **SMS-WSJ** | $6$-mic UCA, $8/16\ \mathrm{kHz}$ | Simulated multichannel reverberant overlap ($T_{60}\in[0.2,0.5]\ \mathrm{s}$); SI-SDR & WER |
| **EchoSet** | Mono, $16\ \mathrm{kHz}$ | 3-D occlusion and material-reflection reverberant separation (released with [TIGER](https://arxiv.org/abs/2410.01469)) |
| **REVERB** | $1/2/8$-mic, $16\ \mathrm{kHz}$ | Far-field single-talker dereverberation and ASR across simulated and real rooms |
| **CHiME-5 / 6** | $6\times 4$-mic, $16\ \mathrm{kHz}$ | Real multi-mic dinner-party ASR; CHiME-6 realigns clocks and drops ([official site](https://www.chimechallenge.org/challenges/chime5/overview)) |
| **LibriCSS** | $7$-mic UCA, $16\ \mathrm{kHz}$ | $10\ \mathrm{h}$ continuous meeting-room playback across `0S/0L/10%–40%` overlap ([paper](https://doi.org/10.1109/ICASSP40776.2020.9053426)) |
| **AMI / AliMeeting** | $8$-mic UCA, $16\ \mathrm{kHz}$ | Real workplace meetings (~100 h English / 118.75 h Mandarin, AliMeeting 40%–42% overlap) |
| **NOTSOFAR-1** | $7$-mic UCA + mono, $16\ \mathrm{kHz}$ | CHiME-8 Task 2 real office meetings (~300 sessions + 1000 h measured-ATF sim); `tcpWER` ([paper](https://arxiv.org/abs/2401.08887)) |

![Figure 303: Official NOTSOFAR-1 recording array geometries and 315-meeting multi-channel benchmark split tables](../figures_en/fig303_paper_notsofar1_pipeline.png)

Figure 303 presents the official NOTSOFAR-1 specifications for eight tabletop circular and front-of-room linear recording devices alongside the 315-meeting train, dev, and eval splits. Source: Vinnikov et al., *Interspeech* 2024, `arXiv:2401.08887`, Tables 1–2, licensed under CC BY 4.0.

<a name="sec-8-6"></a>

### 8.6 Deep Speech Separation, PIT, and Continuous Speech Separation (CSS)

Single-microphone ($M=1$) and dense-overlap scenes exceed the degrees of freedom of linear spatial filters and require deep neural priors. This section unfolds across three pillars: (1) **discriminative neural separation** (mask ceilings, uPIT and target-absent silence-aware loss, and full tensor/compute breakdowns from Conv-TasNet to TF-GridNet, TF-Locoformer, SPMamba, and TIGER); (2) **physics-guided generative separation** (DiffSep, FlowSep, FLOSS, ArrayDPS, and Uni-ArrayDPS); and (3) **long-meeting Continuous Speech Separation (CSS) with Graph-PIT**.

#### Time-Frequency Mask Ceilings and Multichannel Spatial Features

Speech roughly obeys **W-Disjoint Orthogonality (WDO)** in the STFT plane, enabling single-channel spectral masking:

$$\hat S_c[k,\ell]=M_c[k,\ell]\,X[k,\ell].\tag{8-26}$$

For mixture $X=S_c+V_{\bar c}\ne 0$, five canonical oracle masks step upward in magnitude and phase freedom:

| Mask | Oracle Formula | Range | Complex-Plane Geometry |
|---|---|---|---|
| **IBM** | $\mathbb I(|S_c|^2>\tau|V_{\bar c}|^2)$ | $\{0,1\}$ | Hard gate: keep mixture phasor if target dominates, else zero |
| **IRM** | $\bigl(|S_c|^2/(|S_c|^2+|V_{\bar c}|^2)\bigr)^{1/2}$ | $[0,1]$ | Soft radial shrinkage along the original mixture phase |
| **IAM** | $|S_c|/|X|$ | $[0,\infty)$ | Exact target magnitude while phase stays locked at $\angle X$ |
| **PSM** | $\operatorname{Re}(S_c X^*)/|X|^2$ | $(-\infty,\infty)$ | Best real multiplier: orthogonal projection onto the mixture line |
| **cIRM** | $S_c/X$ | $\mathbb C$ | Full complex freedom: scales magnitude and rotates phase jointly |

![Figure 55: Magnitude-phase ceilings and steady-state MSE comparison across real and complex oracle masks](../figures_en/fig55_mask_representation.png)

Figure 55 exposes the hard ceiling of real masks (hand math and six WAVs in [E08-21](#e08-21)). At $500\ \mathrm{Hz}$, destructive cancellation shrinks the mixture below the target, capping bounded $[0,1]$ masks. At $1250\ \mathrm{Hz}$, the mixture lies at $45^\circ$ while the target sits on the imaginary axis; every real mask stays stuck on the $45^\circ$ line, whereas only the complex mask rotates to zero error.

Multichannel networks either stack all $M$ real and imaginary STFT parts (**Stacked RI**, $2M$ channels) or feed wrap-free unit-circle **Inter-channel Phase and Level Differences** ([Wang et al., 2018](https://doi.org/10.1109/ICASSP.2018.8461639)):

$$\begin{aligned}
\cos\mathrm{IPD}_{pq}[k,\ell]
&=\operatorname{Re}\!\left(\frac{X_p[k,\ell]X_q^*[k,\ell]}
  {|X_p[k,\ell]|\,|X_q[k,\ell]|}\right),\qquad
\sin\mathrm{IPD}_{pq}[k,\ell]
=\operatorname{Im}\!\left(\frac{X_p[k,\ell]X_q^*[k,\ell]}
  {|X_p[k,\ell]|\,|X_q[k,\ell]|}\right),\\
\mathrm{ILD}_{pq}[k,\ell]
&=20\log_{10}\frac{|X_p[k,\ell]|+\varepsilon}
  {|X_q[k,\ell]|+\varepsilon}.
\end{aligned}\tag{8-27}$$

#### Permutation Invariant Training (PIT / uPIT)

Supervised neural training triggers §8.1's **second permutation ambiguity**. Suppose a two-head network separates Male A and Female B cleanly, yet places Male A in Head 2 and Female B in Head 1. Fixed-index supervision penalizes that clean output heavily, driving gradients to blur both speakers together.

![Figure 101: Frequency-domain permutation ambiguity in blind separation and Permutation Invariant Training (PIT)](../figures_en/fig101_permutation_pit.png)

**Permutation Invariant Training (PIT, [Yu et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952154); [Kolbæk et al., 2017](https://doi.org/10.1109/TASLP.2017.2726762))** resolves this cleanly (Figure 101(b)). It evaluates all $K!$ bijections $\pi\in\mathcal S_K$ between $K$ heads and $K$ references (using $O(K^3)$ Hungarian matching for larger $K$) and backpropagates through the lowest-cost pairing:

$$\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_K}
\sum_{c=1}^{K}\mathcal L\bigl(\hat s_c,\ s_{\pi(c)}\bigr).\tag{8-28}$$

**$2\times 2$ hand check**: For pairwise loss matrix $\mathbf L=[0.4,3.1;\ 2.8,0.6]$, direct pairing totals $0.4+0.6=1.0$ while swapped pairing totals $3.1+2.8=5.9$, so PIT selects direct pairing with loss $1.0$. Taking a pointwise minimum forms a downward nonconvex ridge (like $\min(x,-x)=-|x|$) lacking convex subgradients at ties, so autodiff simply routes gradients through the winning branch $(\hat s_c,s_{\pi^\star(c)})$.

Always use **utterance-level uPIT** rather than frame-level PIT. Per-frame switching flips slots rapidly during pauses and quiet consonants, whereas uPIT locks one permutation $\pi^\star$ across the whole utterance, forcing consistent speaker tracking (cross-chunk swaps fall to CSS below; see [E08-02](#e08-02), [E08-06](#e08-06)).

##### Target-Absent Silent Gradient Explosion in uPIT and Dual-Mode Silence-Aware Loss

When a $C=3$ separator processes a clip with only one or two active speakers, empty output slots pair with zero references $\vec s_c=\vec 0$. Standard negative SI-SDR loses its target projection norm $\|\vec s_{\mathrm{tar}}\|_2^2=0$, so its gradient degenerates to $\nabla_{\hat{\vec s}}\mathcal L\propto\hat{\vec s}/(\|\hat{\vec s}\|_2^2+\varepsilon)$. As residual leakage drops to $-60\ \mathrm{dB}$, the denominator approaches $\varepsilon$ and the gradient norm spikes by four orders of magnitude, destabilizing training!

The standard fix is a **dual-mode silence-aware loss**. Active slots ($\|\vec s_c\|_2^2>0$) keep clipped negative SI-SDR (typically clipped at $-30\ \mathrm{dB}$), while absent slots ($\|\vec s_c\|_2^2=0$) switch to a mixture-referenced energy floor ($\tau=10^{-3}$ corresponding to $-30\ \mathrm{dB}$):

$$\mathcal L_{\mathrm{silent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(\frac{\|\hat{\vec s}\|_2^2+\tau\|\vec x\|_2^2}{\|\vec x\|_2^2}\right),\qquad
\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{silent}}
=\frac{20}{\ln 10}\,\frac{\hat{\vec s}}{\|\hat{\vec s}\|_2^2+\tau\|\vec x\|_2^2}.$$

When leakage vanishes, $\tau\|\vec x\|_2^2$ anchors the denominator so gradients decay smoothly to zero. Run [Micro-Toy toy16 (3-Speaker uPIT and Dual-Mode Silence-Aware Loss)](../micro_toys/toy16_upit_graph_pit.py) to observe both fixed-order failure and silent gradient spikes firsthand:

```bash
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --en --verify                   # Verify uPIT + smooth silent grad
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --en --break fixed_order        # Fault 1: fixed order collapses SI-SDR
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --en --break naive_sisdr_silent # Fault 2: naive SI-SDR gradient spike
```

#### Two Industrial Neural Workhorses: Time-Domain Conv-TasNet vs. Multichannel TF-GridNet

Master the **two foundational architectures**—time-domain **Conv-TasNet** and multichannel time-frequency **TF-GridNet**—then follow their modern descendants through 2026.

![Figure 211: Modern neural speech separation workhorses contrasting time-domain Conv-TasNet against multichannel time-frequency TF-GridNet](../figures_en/fig211_neural_separation_architectures.png)

Walk through both foundations side by side using Figure 211:

**1. Time-Domain Foundation · Conv-TasNet (Figure 211(a), [Luo & Mesgarani, 2019](https://doi.org/10.1109/TASLP.2019.2915167))**

Conv-TasNet replaces fixed long STFT windows with a learned short 1-D latent encoder-decoder:

$$\vec h=E_\theta(\vec x),\qquad
\hat{\vec s}_c=D_\theta(\vec m_c\odot\vec h).\tag{8-29}$$

- **1-D Encoder ($2\ \mathrm{ms}$ window)**: A $16$–$32$-sample 1-D convolution maps waveforms straight into a nonnegative latent basis, sidestepping STFT phase limits and cutting algorithmic latency to $2\ \mathrm{ms}$.
- **Dilated 1-D TCN Separator**: Stacks depthwise-separable convolutions with exponentially growing dilations ($1,2,4,8,\dots$) to achieve multi-second receptive fields at low parameter count, outputting $K$ masks $\vec m_c$.
- **Elementwise Masking + 1-D Transposed-Conv Decoder**: Reconstructs waveforms directly and trains end-to-end with uPIT and negative SI-SDR.
- **Strengths and limits**: Fast and ultra-low-latency on clean close-talk mixtures (streaming replaces global layer norm with causal `cLN` and causal padding, though WSJ0-2mix drops from `15.3 dB` to `~10.6 dB`). Lacking an explicit frequency axis, it degrades faster in heavy far-field reverberation and multichannel phase fusion than TF-grid models.

**2. Multichannel Reverberant Foundation · TF-GridNet (Figure 211(b), [Wang et al., 2023](https://doi.org/10.1109/TASLP.2023.3304482))**

In far-field meeting rooms, the STFT grid is a huge asset: harmonics line up cleanly, reverberation decays per subband, and inter-mic phase sits directly in complex spectra. TF-GridNet performs **Complex Spectral Mapping (CSM)** directly rather than bounded masking, stacking $B=6$ three-stage alternating blocks:

- **Input**: Concatenates real and imaginary STFT components from all $M$ mics into `[B, 2M, T, F]`, ingesting full spatial phase without hand-picking mic pairs.
- **Stage 1 (Intra-frame full-band BiLSTM)**: Applies `Unfold(k=4, s=1)` and BiLSTM across frequency on every frame, linking fundamentals, harmonics, and spatial phase to eliminate band swaps.
- **Stage 2 (Subband temporal BiLSTM)**: Scans across time at each bin, tracking long speech trajectories and suppressing subband reverberation tails.
- **Stage 3 (Cross-frame self-attention)**: Compresses channels to $E=4$ via pointwise conv into `[B, T, E·F]` for multi-head attention, anchoring speaker identity across an utterance via solo segments.
- **Output**: Uses `Deconv2d` to predict $K$ clean complex target spectra `[B, 2K, T, F]` at the reference mic for iSTFT, or feeds analytic MVDR in two-stage beamforming pipelines.

##### Time-Domain Evolution and RNN-Free Hybrid Attention: DPRNN, SepFormer, MossFormer2, and SepReformer

To surpass Conv-TasNet's receptive field, time-domain separators evolved through four milestones (tensor shapes shown for $8\ \mathrm{kHz},\ 4\ \mathrm{s}$ mono input):

```text
Mono mix x: [B, 1, 32000] -> Conv1d(k=16, s=8, N=256/512) -> W: [B, N, 3999]
  |
  +-> [DPRNN (~2.6M)]       Chunk [B, 256, K, S] -> Intra/Inter BiLSTM
  |
  +-> [SepFormer (~26.0M)]  Chunk [B, 256, 250, 33] -> 2x(8 Intra + 8 Inter)
  |
  +-> [MossFormer2 (55.7M)] Chunk-free 24 hybrid blocks (parallel, no RNN):
  |     Branch A: Local quad-attn (256) + O(L) linear attn + SiLU gate
  |     Branch B: Dilated depthwise FSMN + GCU gate + DenseNet skips
  |
  +-> [SepReformer (ESSD)]  Multi-scale encoder -> early split C flows
                            -> lightweight shared decoder upsampling
  |
  v
Masking W * M_c (or decode) -> ConvTranspose1d -> s_hat: [B, C, 32000]
```

- **DPRNN ([Luo et al., ICASSP 2020](https://arxiv.org/abs/1910.06379))** and **SepFormer ([Subakan et al., ICASSP 2021](https://arxiv.org/abs/2010.13154))**: 50%-overlap chunking splits long sequences into local intra-chunk and global inter-chunk paths. Paired with **Dynamic Mixing (DM)**—randomly resampling speakers, speed perturbations, and gains each epoch—mono WSJ0-2mix climbs from `18.8 dB` to `22.3–22.4 dB` (Adam, initial `lr=1.5e-4`, gradient clip `5.0`, `200 epochs`).
- **MossFormer2 ([Zhao et al., ICASSP 2024](https://arxiv.org/abs/2312.11825))**: Eliminates chunking and serial BiLSTM bottlenecks by combining local quadratic attention, $O(L)$ global linear attention, and an RNN-free gated dilated FSMN branch. Trained on one V100 GPU, it hits **`24.1 dB`** on WSJ0-2mix, **`18.1 dB`** on WHAM!, and **`21.7 dB`** on Libri2Mix; streaming requires causal FSMN convolutions and causal prefix-sum linear attention.
- **SepReformer ([Shin et al., NeurIPS 2024](https://arxiv.org/abs/2405.11468))**: Uses an Early Split with Shared Decoder (ESSD) design that separates speaker streams early inside a multi-scale downsampling encoder and reconstructs them through a shared lightweight decoder, pushing WSJ0-2mix (+DM) to **`25.1–25.4 dB`**.

![Figure 278: Architecture comparison of Conv-TasNet and RNN-free hybrid-attention MossFormer2](../figures_en/fig278_convtasnet_mossformer2_arch.png)

Figure 278 contrasts the dilated 1-D TCN encoder-decoder of Conv-TasNet against MossFormer2's chunk-free hybrid of local quadratic attention, $O(L)$ linear global attention, and gated dilated FSMN branches. Independently redrawn after Luo & Mesgarani 2019 `arXiv:1809.07454` and Zhao et al. 2024 `arXiv:2312.11825`.

##### Multichannel TF Leaders and Efficient Compression: TF-GridNet, TF-Locoformer, SpatialNet, SPMamba, and TIGER

In reverberant multi-mic scenes, time-frequency grids dominate. **Multi-Channel TF-GridNet** follows this three-path tensor flow:

```text
M-mic STFT RI X: [B, 2M, T, F] -> Conv2d(3x3) + gLN -> Z: [B, D=48, T, F]
  |
  v Repeat B=6 three-path blocks (with residuals):
    (1) Intra (F):   Unfold(k=4,s=1) -> [B*T, F', 4D] -> BiLSTM -> Deconv1d
    (2) Subband (T): Unfold(k=4,s=1) -> [B*F, T', 4D] -> BiLSTM -> Deconv1d
    (3) Cross-frame: Pointwise Conv E=4 -> [B, T, E*F] -> 4-head MHSA
  |
  v Deconv2d(3x3, 48->2K) -> S_hat: [B, 2K, T, F] -> iSTFT -> [B, K, L]
```

TF-GridNet trains with a scale-preserving composite loss (`Wav+Mag+MC`) under uPIT ($16\ \mathrm{kHz}$ `32 ms` window / `8 ms` hop `sqrt-Hann`, Adam `lr=1e-3`, clip `1.0`), preserving absolute level while avoiding pure SI-SDR silence singularities:

$$\mathcal L_{\mathrm{GridNet}}
=\min_{\pi\in\mathcal S_K}\frac{1}{K}\sum_{c=1}^{K}
\left(\frac{\|\hat{\vec s}_{\pi(c)}-\vec s_c\|_1}{\|\vec x\|_1}
+\frac{\bigl\||\hat{\mathbf S}_{\pi(c)}|-|\mathbf S_c|\bigr\|_1}{\||\mathbf X|\|_1}
+\frac{\|\operatorname{RI}(\hat{\mathbf S}_{\pi(c)})-\operatorname{RI}(\mathbf S_c)\|_1}{\|\operatorname{RI}(\mathbf X)\|_1}\right).$$

Full-bandwidth TF-GridNet costs `14M–16M` parameters and `300–450 GMACs/s` (multichannel 4 s benchmark: `14.7M / 462 G MACs`), with $O(T^2)$ cross-frame attention memory. Three breakthroughs address this directly:

1. **TF-Locoformer ([Saijo et al., IWAENC 2024](https://arxiv.org/abs/2408.03440))**: Replaces serial BiLSTMs along both `[B·T, F, D]` and `[B·F, T, D]` with parallel **Macaron Conv-SwiGLU + RoPE self-attention** (`RMSGroupNorm` preserves inter-channel energy; S/M/L sizes `5.0M` / `15.0M` / `22.5M`). Local Conv-SwiGLU ($K=4$, widened to $K=8$ on WHAMR!) restores local bias while RoPE improves length generalization, achieving **`25.1 dB`** on WSJ0-2mix (+DM) and **`18.5 dB`** on noisy reverberant WHAMR!.
2. **SpatialNet and OnlineSpatialNet ([Quan & Li, TASLP 2024](https://arxiv.org/abs/2307.16516); [IEEE SPL 2024](https://arxiv.org/abs/2403.07675))**: Alternates per-frame cross-band blocks (naturally zero-lookahead causal, capturing inter-band phase slopes) with per-bin narrowband blocks (implicit spatial covariance clustering) on `[B, F, T, 2M]`. Offline `SpatialNet-large` (`6.5M–7.3M`) reaches **`25.1 dB` SI-SDR / `6.70%` WER** on 6-mic SMS-WSJ. Streaming **`oSpatialNet-Mamba`** (`1.4M`, `18.4 GFLOPs/s`) swaps narrowband attention for causal selective SSMs, running at zero lookahead (`32 ms` STFT window) with $O(1)$ state memory while tracking moving speakers swiftly.
3. **Selective State Spaces and Sub-Million Edge Compression (SPMamba / Mamba-TasNet & TIGER)**:
   - **SPMamba ([Li et al., 2024](https://arxiv.org/abs/2404.02063))** and **Mamba-TasNet ([Jiang et al., 2024](https://arxiv.org/abs/2403.18257))** replace BiLSTM or Transformer cores with bidirectional selective SSMs ($h_t=\bar{\mathbf A}_t h_{t-1}+\bar{\mathbf B}_t x_t$), cutting sequence complexity from $O(L^2)$ to $O(L)$. SPMamba achieves `22.5 dB` SI-SNRi on WSJ0-2mix with only `6.1M` parameters. Keep one distinction firm: bidirectional Mamba is still offline; only **unidirectional causal Mamba** unlocks constant $O(1)$ streaming state cache.
   - **TIGER ([Xu et al., ICLR 2025](https://arxiv.org/abs/2410.01469))** eliminates TF-GridNet's wasted compute across hundreds of linear high-frequency bins via psychoacoustic nonlinear frequency band-splitting, interleaved Multi-Scale Selective Attention (MSA), and lightweight Full-Frequency-Frame Attention ($F^3A$). At just **`0.76M–0.82M`** parameters and **`7.65–10.57 GMACs/s`** (`>94%` parameter and `~95.3%` MAC reduction vs. TF-GridNet), TIGER matches heavy TF-GridNet on Libri2Mix, LRS2-2Mix, and 3-D reverberant EchoSet.

![Figure 279: TF-Locoformer local-convolution dual-path Transformer and TIGER band-split lightweight architecture](../figures_en/fig279_tflocoformer_and_tiger_arch.png)

Figure 279 pairs TF-Locoformer's parallel Conv-SwiGLU plus RoPE dual-axis blocks with TIGER's psychoacoustic band-split backbone alongside their parameter and compute Pareto curves. Independently redrawn after Saijo et al. 2024 `arXiv:2408.03440` and Xu et al. 2025 `arXiv:2410.01469`.

The leaderboard below compares flagship discriminative models under their exact published protocols:

| Model | Domain / Ch | Params | Streaming & State Cache | Published Benchmark Results (SI-SDRi / SI-SDR) |
|---|---|---:|---|---|
| **Conv-TasNet** | Time / Mono | `~5.1M` | Causal `cLN` + ring buffer, `2 ms` latency | WSJ0-2mix `15.3 dB` (+DM `15.6`; causal `~10.6`) |
| **DPRNN** | Time / Mono | `~2.6M` | Chunk-bounded latency (`32–128 ms`) | WSJ0-2mix `18.8 dB` |
| **SepFormer** | Time / Mono | `~26.0M` | Offline; $O(L^2)$ inter-chunk attention | WSJ0-2mix `20.4 dB` (+DM **`22.3–22.4 dB`**) |
| **MossFormer2** | Time / Mono | `37.8M / 55.7M` | Parallel offline; causal FSMN + prefix sum | WSJ0-2mix **`24.1 dB`** / Libri2Mix `21.7` / WHAMR! `17.0` |
| **TF-GridNet** | TF / Mono & Multi | `14M–16M` | Offline; causal LSTM + windowed KV cache | WSJ0-2mix (no DM) **`23.5 dB`**; 6-mic SMS-WSJ 2-stage **`22.8 dB`** |
| **TF-Locoformer** | TF / Mono & Multi | `5.0M / 15.0M / 22.5M` | Offline; causal time conv + sliding attn | WSJ0-2mix-L (+DM) **`25.1 dB`**; WHAMR!-M **`18.5 dB`**; Libri2Mix `22.1` |
| **SpatialNet / oSpatialNet** | TF / Multi | `1.4M–7.3M` | `oSpatialNet-Mamba` 0-lookahead `32 ms`, $O(1)$ | 6-mic SMS-WSJ **`25.1 dB`** (WER `6.70%`); moving `10.7 dB` |
| **SPMamba** | TF / Mono | `~6.1M` | Offline bi-Mamba; uni-Mamba $O(1)$ state | WSJ0-2mix `22.5 dB` / WHAM! `17.4` / Libri2Mix `19.9` |
| **TIGER** | Band-TF / Mono | **`0.76M–0.82M`** | `7.65–10.57 GMACs/s` (`~95.3%` fewer MACs) | Matches or rivals TF-GridNet on Libri2Mix / LRS2-2Mix / EchoSet |

Estimate streaming narrowband/cross-band backbone compute via Eq. (8-30), with frame rate $R=f_s/H$, $B$ blocks, $F$ bands, and $K_{\mathrm{proj}}$ projections of size $D\times D$ per block ([E08-26](#e08-26); Mel-subband benchmarks in [Yang et al., Interspeech 2025](https://www.isca-archive.org/interspeech_2025/yang25k_interspeech.pdf)):

$$\mathrm{MAC/s}=R\cdot B\cdot F\cdot K_{\mathrm{proj}}D^2,\qquad R=\frac{f_s}{H}.\tag{8-30}$$

Recursive peeling (OR-PIT, RSAN) handles variable talker counts but accumulates latency and residual error sequentially. Production meeting front-ends instead prefer fixed-slot **Continuous Speech Separation (CSS)** and **Graph-PIT** below.

##### Generative and Physics-Guided Multi-Mic Separation: DiffSep, FlowSep, FLOSS, ArrayDPS, and Uni-ArrayDPS

Discriminative models regress posterior expectations under MSE or SI-SDR, often over-smoothing lost high-frequency fricatives in heavy reverb or low SNR. Generative separators sample realistic speech detail via score-based SDEs or **Conditional Flow Matching**:

- **DiffSep ([Scheibler et al., ICASSP 2023](https://arxiv.org/abs/2210.17327))**: Formulates a forward SDE drifting clean sources toward the mixture and recovers natural speech via reverse score sampling.
- **FlowSep ([Yuan et al., 2024](https://arxiv.org/abs/2409.07614))** and **FLOSS ([Scheibler et al., 2025](https://arxiv.org/abs/2505.16119))**: Learn constant velocity fields $v_\theta(\vec x_t,t,\vec y)\approx\vec x_1-\vec x_0$ along straight optimal-transport paths $\vec x_t=(1-t)\vec x_0+t\vec x_1$, collapsing dozens of stochastic steps into few-step Euler ODE integration. FLOSS augments a mono mixture $\vec x$ with $(K-1)$ auxiliary Gaussian noise channels under a permutation-equivariant velocity field, enforcing exact mixture consistency $\sum_{c=1}^K \hat{\vec s}_c\equiv\vec x$ by construction. Run [Micro-Toy toy18 (Conditional Flow Matching and Euler ODE)](../micro_toys/toy18_flow_matching_ode.py) to compare straight rectified flows against curved paths:

```bash
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --en --verify                     # Straight flow 1/5/20-NFE check
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --en --break reverse_sign         # Fault 1: sign flip diverges
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --en --break high_curvature_1step # Fault 2: curved 1-NFE drift
```

Pure single-channel generative separation still suffers one notorious flaw: **unconstrained sampling can hallucinate phonemes or swap speaker timbres during dense overlap**. **ArrayDPS ([Xu et al., ICML 2025](https://arxiv.org/abs/2505.05657))** and its training-free refiner **Uni-ArrayDPS ([Xu et al., 2026](https://arxiv.org/abs/2603.24810))** solve this by decoupling an **array-agnostic single-channel speech diffusion prior** from **test-time multichannel physical mixture likelihood**:

```text
Unknown-Array Multi-Mic Mix Y: [M, F, T] (+ optional front-end estimate)
  |  (Single pretrained prior: mono clean-speech score s_theta(X_tau, tau))
  v
Reverse diffusion steps tau = T_diff .. 1:
  (1) Tweedie denoising: predict clean spectra X_hat_0^(c) from X_tau^(c)
  (2) Online spatial M-step: estimate mixing A[k] & noise cov Phi_n[k]
      (Uni-ArrayDPS initializes Phi_n[k] from residual: training-free!)
  (3) Physical mixture likelihood gradient (blocks speaker timbre swaps!):
      grad log p(Y|X_tau) ~= -grad ||Y - sum_c A[k] X_hat_0^(c)||^2_Phi^-1
  (4) Combine prior score + likelihood step -> X_{tau-1}^(c) -> iSTFT output
```

At each reverse step $\tau$, the posterior score sums the learned vocal prior and the physical array measurement likelihood:

$$\nabla_{\vec S_\tau}\log p(\vec S_\tau\mid\vec Y)
=\underbrace{\vec s_\theta(\vec S_\tau,\tau)}_{\text{single-speaker diffusion prior}}
+\underbrace{\zeta_\tau\,\nabla_{\vec S_\tau}\log p(\vec Y\mid\vec S_\tau)}_{\text{multichannel spatial likelihood}}.$$

![Figure 280: Zero-shot multichannel diffusion posterior sampling architecture of ArrayDPS and Uni-ArrayDPS](../figures_en/fig280_arraydps_uniarraydps_arch.png)

Figure 280 illustrates how ArrayDPS and Uni-ArrayDPS decouple an array-agnostic single-channel speech diffusion prior from test-time multichannel physical mixture likelihood gradients at each reverse step. Independently redrawn after Xu et al. 2025 `arXiv:2505.05657` and 2026 `arXiv:2603.24810`.

Because the likelihood term forces every separated stream to reconstruct the observed multichannel mixture $\vec Y$ through the physical mixing matrix, sampling resists speaker swapping and generalizes zero-shot to arbitrary microphone counts and geometries. Official demo measurements confirm two complementary roles:

- **ArrayDPS unsupervised blind separation ([Official Demo](https://arraydps.github.io/ArrayDPSDemo/))**: On a 3-mic SMS-WSJ meeting clip (`7.03 s`, $8\ \mathrm{kHz}$ resampled to $16\ \mathrm{kHz}$), classical IVA leaves audible crosstalk, whereas ArrayDPS separates our G07 audition clip `g07_arraydps_demo_in.wav` (SRMR `15.96 dB`) into `g07_arraydps_demo_out.wav` (SRMR `16.20 dB`, output stream RMS `0.0146 / 0.0137` tracking clean reference `0.0148 / 0.0141`).
- **Uni-ArrayDPS training-free refinement ([Official Demo](https://xzwy.github.io/Uni-ArrayDPS/))**: Placed after a discriminative SpatialNet separator on a multichannel two-talker clip (`4.00 s`, $16\ \mathrm{kHz}$), zero-training diffusion refinement removes dull discriminative smoothing and pulls stream amplitudes closer to clean targets (RMS `0.1182 / 0.0539` vs. clean `0.1255 / 0.0566`, improving over unrefined SpatialNet's `0.1198 / 0.0617`).

**Generative engineering boundary**: Multi-step posterior sampling (dozens of NFEs with likelihood backpropagation at each step) carries high offline compute and latency, making it unsuitable for low-latency real-time calls. Its sweet spot is offline high-fidelity meeting post-processing or accelerated few-step flow matching (FlowSep / FLOSS).

#### Continuous Speech Separation (CSS): Sliding Windows and Polarity/Gain Calibration

Real meetings run for hours with $0$, $1$, or $2$ active talkers at any moment. **Continuous Speech Separation (CSS, [LibriCSS paper §2](https://arxiv.org/abs/2001.11482))** converts a short-clip separator into a streaming front-end, routing long audio into $2$ (or $3$) overlap-free tracks with at most one active speaker per track at a time (Figure 103).

![Figure 103: Sliding-window processing and overlap slot stitching in Continuous Speech Separation (CSS)](../figures_en/fig103_css_window_stitching.png)

Figure 103 summarizes four CSS deployment rules. First, split each window into left history, center output, and right lookahead, keeping only the clean center. Second, run **overlap correlation matching** to prevent A/B slot flips across chunks. Third, calibrate polarity and gain before **complementary cross-fading**. Fourth, add a **single-talker bypass gate** so quiet word-final `/s/` fricatives do not leak into the secondary slot ([E08-26](#e08-26)).

Given zero-mean overlap vectors $\vec u_i$ (previous chunk slot $i$) and $\vec v_j$ (current chunk slot $j$), pick the permutation $\hat\pi$ maximizing absolute normalized correlation:

$$\begin{aligned}
C_{ij}&=\frac{|\vec u_i^\top\vec v_j|}{\|\vec u_i\|_2\|\vec v_j\|_2},\\
\hat\pi&=\arg\max_{\pi\in\mathcal S_K}\frac{1}{K}\sum_{i=1}^{K}C_{i,\pi(i)}.
\end{aligned}\tag{8-31}$$

**Always calibrate polarity and gain right after matching slots!** Because SI-SDR ignores sign flips, matched chunks can still arrive with opposite polarity and trigger Contrast Clip 5's audible clicks or zero-crossing dropouts during cross-fading. Remove DC first, fit scalar $g_c$ between previous overlap $\vec p_c$ and matched current overlap $\vec c_{\hat\pi(c)}$, then apply normalized overlap-add ([E08-16](#e08-16), [E08-24](#e08-24)):

$$g_c=\frac{\vec c_{\hat\pi(c)}^\top\vec p_c}{\|\vec c_{\hat\pi(c)}\|_2^2},\qquad
\vec c_c^{\mathrm{cal}}=g_c\,\vec c_{\hat\pi(c)},\tag{8-32}$$

$$\hat s_c[n]=\frac{\sum_b w_b[n]\,y_{bc}[n]}{\sum_b w_b[n]}\qquad\Bigl(\sum_b w_b[n]>0\Bigr).\tag{8-33}$$

![Figure 38: Overlap correlation matching recovering continuous envelopes across swapped CSS chunks](../figures_en/fig38_css_overlap.png)

![Figure 71: Polarity and gain jump correction and relative error comparison after CSS slot alignment](../figures_en/fig71_css_polarity_gain.png)

Figures 38 and 71 verify both failure modes directly. Naive stitching drops SI-SDR from $+20.00\ \mathrm{dB}$ to $-3.34\ \mathrm{dB}$ in Figure 38, whereas overlap matching restores it cleanly. In Figure 71, a $-2\times$ sign jump drives uncalibrated envelope $1-3r$ straight through zero at $r=1/3$; scalar calibration Eq. (8-32) drives error in both windows to zero.

##### Long-Meeting Conformer-CSS, Graph-PIT Coloring, and Meeting Benchmarks

Standard uPIT requires total speakers inside a training clip to stay within fixed output heads ($K\le C$, typically 2–3). Yet an hour-long meeting hosts 6–8 speakers taking turns, even though at most 2–3 overlap at any instant. **Graph-PIT ([von Neumann et al., Interspeech 2021](https://arxiv.org/abs/2103.00560))** removes the total-speaker ceiling through graph coloring.

Represent every utterance in a long clip as a vertex $V$ and connect overlapping utterances with an edge $E$, forming an **overlap conflict graph $G=(V,E)$**. Any non-overlapping utterances can share the same output channel $c\in\{1,\dots,C\}$! Training optimizes over all valid graph $C$-colorings $\phi:V\to\{1,\dots,C\}$:

$$\mathcal L_{\mathrm{Graph\text{-}PIT}}
=\min_{\phi\in\mathcal C_{\mathrm{valid}}(G)}\sum_{c=1}^{C}
\mathcal L\!\left(\hat{\vec s}_c,\;\sum_{u:\,\phi(u)=c}\vec s_u\right).$$

Combined with **Conformer-CSS ([Chen et al., ICASSP 2021](https://arxiv.org/abs/2008.05773))** and mask-based MVDR, this anchors modern CHiME-8 NOTSOFAR-1 meeting cascades:

```text
Continuous Multi-Mic Meeting [M=7, T_total] (open speakers, dynamic turns)
  |
  v [Stage 1: Sliding Window (2.4 s = 0.8 s hist + 0.8 s out + 0.8 s look)]
    Features: Multi-mic STFT + cos/sin IPD (or TF-CorrNet PHAT-beta corr)
  |
  v [Stage 2: Conformer-CSS / TF-GridNet Backbone + Mask MVDR]
    Per-window C=2/3 speech masks + 1 noise mask -> C overlap-free tracks
  |
  v [Stage 3: Overlap Matching + Polarity/Gain Cal + Single-Talker Bypass]
    pi* = argmin_{pi in S_C} sum_c ||O_L^(n)[pi(c)] - O_R^(n-1)[c]||_1
  |
  v [Stage 4: CHiME-8 Cascade Loop]
    CSS streams -> Diarization / JDS -> Multi-mic GPU-GSS (+/-15 s context)
                -> Fine-tuned ASR (Whisper/Conformer) -> Timestamped tcpWER
```

![Figure 239: End-to-end training and inference flows of uPIT, Graph-PIT conflict coloring, and sliding-window CSS](../figures_en/fig239_upit_css_graphpit_flow.png)

Figure 239 unifies the training and long-meeting inference loops of neural separation. The top row pairs uPIT's dual-mode silence-aware loss with Graph-PIT conflict-graph coloring, while the bottom row traces 2.4 s sliding-window CSS with overlap matching and polarity/gain calibration.

- **Latency evolution**: Classic sliding Conformer-CSS incurs **`800 ms–1.6 s`** algorithmic latency due to its $0.8\ \mathrm{s}$ future lookahead. Streaming 2025 multichannel front-ends—**TF-CorrNet ([arXiv:2509.16481](https://arxiv.org/abs/2509.16481))** with $\mathrm{PHAT}\text{-}\beta$ spatial correlation features, **TFACM ([arXiv:2505.13094](https://arxiv.org/abs/2505.13094))**, and causal `oSpatialNet-Mamba`—cut real-time separation latency down to **`16–64 ms`**.
- **Real meeting benchmark summary** (score anonymous streams with `ORC-WER`, diarized tracks with `cpWER / tcpWER`, and enrolled identities with `sa-WER`; see [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5) and [Chapter 15 §15.7](15_target-extraction-diarization.md#sec-15-7)):

| Meeting Benchmark | Array & Overlap Profile | Representative Pipeline | Published Metric | Key Engineering Takeaway |
|---|---|---|---|---|
| **LibriCSS** | $7$-mic UCA, room playback `0S–OV40` | Conformer-CSS + MVDR / Graph-PIT / TF-CorrNet | Single-digit WER even at `OV40` | Single-talker `0S/0L` needs bypass gating against fricative splitting |
| **AliMeeting** | $8$-mic UCA, real Mandarin `40%–42%` overlap | GPU-GSS ($\pm 15\ \mathrm{s}$ context + WPE) + strong diarization | $>15$ percentage-point WER drop vs. mono | Diarization recall directly governs GSS word-clipping risk |
| **NOTSOFAR-1** (CHiME-8) | $7$-mic UCA vs. mono, real office 4–8 talkers | Official baseline (`dev-set-1`) | Mono `46.8%` → 7-mic **`32.4%`** tcpWER | Spatial array alone cuts `14.4` percentage points at baseline |
| **NOTSOFAR-1** (CHiME-8) | Same (`eval` split) | Dual-track winner [USTC-NERCSLIP](https://arxiv.org/abs/2409.02041) (CSS + JDS + GSS + Whisper) | Mono `22.2%` / 7-mic **`10.8%`** tcpWER | "CSS → diarization → linear GPU-GSS → strong ASR" leads offline meetings |

**End-to-End Architecture Decision Guide**:
- **Zero training data / zero domain distortion**: Pick **AuxIVA-ISS / ILRMA** for determined mixes, **OverIVA** when $M>K$, **FastMNMF2** for underdetermined or heavy reverb, and **WPE + GPU-GSS** when diarization timestamps exist.
- **Ultra-low-latency streaming ($<32\ \mathrm{ms}$)**: Pick **TIGER (`0.76M`)** or causal **Conv-TasNet** for mono edge devices, and **`oSpatialNet-Mamba` (`1.4M`, `32 ms`)** or **TF-CorrNet / TFACM** for multichannel arrays.
- **Offline meeting accuracy and high-fidelity mastering**: Pick **TF-Locoformer / SepReformer / MossFormer2** for mono, **Multi-Channel TF-GridNet / SpatialNet** for multichannel, **Conformer-CSS (Graph-PIT) + GPU-GSS** for long meetings, and **Uni-ArrayDPS** for training-free offline generative refinement.

#### Mixture Consistency and STFT Consistency [★★ Advanced]

Neural complex outputs $\widehat y_1,\dots,\widehat y_K$ may neither sum to mixture $x$ nor agree across overlapping STFT frames. Under positive uncertainty weights $v_c>0$, minimizing weighted squared edits yields the closed-form **mixture-consistency projection $\mathcal P_{\mathrm{mix}}$** ([Wisdom et al., 2019](https://arxiv.org/pdf/1811.08521); [E08-20](#e08-20)):

$$\min_{\{y_c\}}\ \frac{1}{2}\sum_{c=1}^{K}\frac{|y_c-\widehat y_c|^2}{v_c}\quad
\text{s.t.}\quad \sum_{c=1}^{K}y_c=x,\tag{8-34}$$

$$y_c=\widehat y_c+\frac{v_c}{\sum_{j=1}^K v_j}\left(x-\sum_{j=1}^K\widehat y_j\right).\tag{8-35}$$

The linear idempotent **STFT-consistency projection** synthesizes to time and re-analyzes:

$$\mathcal P_{\mathcal S}(Y)=\mathcal S\bigl(\mathcal S^{-1}(Y)\bigr),\qquad Y=\mathcal P_{\mathcal S}(Y).\tag{8-36}$$

Always apply **$\mathcal P_{\mathrm{mix}}$ before $\mathcal P_{\mathcal S}$**. Because $\mathcal P_{\mathcal S}$ is linear and the input mixture satisfies $\mathcal P_{\mathcal S}(X)=X$, running $\mathcal P_{\mathrm{mix}}$ first satisfies both constraints in one pass. Running time-varying $\mathcal P_{\mathrm{mix}}$ second breaks overlapping frame agreement again (6-sample proof in [E08-22](#e08-22)).

#### Preview of Conditional Extraction: Voiceprint and Text Queries

When a product wants only the enrolled device owner (**Target Speaker Extraction, TSE**, e.g., [SpeakerBeam](https://doi.org/10.1109/JSTSP.2019.2922820)) or a sound described in natural language (**AudioSep**, [paper](https://doi.org/10.1109/TASLP.2024.3520017) conditioned on CLAP text embeddings), identity conditioning eliminates anonymous slot ambiguity naturally. Full conditional extraction and meeting diarization cascades follow in [Chapter 15](15_target-extraction-diarization.md).

<a name="sec-8-7"></a>

### 8.7 Teaching Code and Reference Reproduction

Our [speech separation teaching core](../codes/chapters/ch08/core/separation.py) and [streaming metrics module](../codes/chapters/ch08/core/separation_metrics_streaming.py) implement SI-SDR, CI-SDR, PIT, masked SCM, two-mic MVDR fallback, activity gating, and single-talker bypass in pure NumPy. Six deployment checks prevent subtle bugs: (1) apply regularized MDP projection back to raw BSS outputs; (2) rescale ILRMA across both `(F, T)` axes every iteration; (3) mask inactive GSS log-scores to $-\infty$ before `log-sum-exp` and build SCMs on unnormalized `X_wpe`; (4) switch absent uPIT slots to dual-mode silence-aware loss; (5) calibrate CSS polarity/gain with single-talker bypass; and (6) keep nonlinear post-processing after spatial filtering.

The [AuxIVA reference script](../codes/chapters/ch08/examples/reproduce_auxiva_reference.py) runs `ssspy` (30 IP passes + projection back) on two contrasting two-mic instantaneous mixtures, verifying §8.3's identifiability boundary directly:

| Two-Mic Instantaneous Mixture | Input SI-SDR ($\mathrm{dB}$) | Output SI-SDR ($\mathrm{dB}$) | Mean SI-SDRi | Projection-Back RMS Ratio |
|---|---:|---:|---:|---|
| Independent Gaussian carriers + distinct envelopes ($8\ \mathrm{kHz}$) | $0.90,\ -0.94$ | $37.70,\ 36.80$ | **`+37.27 dB`** | $0.999,\ 0.999$ (exact scale restored) |
| Deterministic stationary dual harmonics ($16\ \mathrm{kHz}$) | $6.02,\ -6.02$ | $2.38,\ -2.10$ | `+0.14 dB` | $0.536,\ 1.674$ (synchronous envelopes fail) |

Reproduce chapter experiments and companion micro-toys with:

```bash
.venv/bin/python -m codes.chapters.ch08.chapter08_experiments
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --mode real
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --en --verify
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --en --verify
```

Library API audits and licenses live in the [Separation Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#bss) and the [upstream source lockfile](../codes/chapters/ch00/SOURCES.lock.json).

<a name="sec-8-8"></a>

### 8.8 Exercises and Reproducible Checks

This chapter provides $27$ reproducible exercises (`E08-01`–`E08-27`) plus three self-check questions. All IDs stay in canonical order; follow the tiered roadmap below across study passes:

| Study Tier | Recommended Exercises | Core Learning Goal |
|---|---|---|
| **Core Foundations (First Pass)** | Self-Check 1–3, `E08-01`–`E08-08`, `E08-16`, `E08-20`, `E08-21`, `E08-24`, `E08-26` | Master SI-SDR shift sensitivity, PIT slot matching, ill-conditioned mixing, projection back, AuxIVA IP, ILRMA factorization, mask ceilings, CSS stitching and polarity calibration, streaming MACs, and single-talker bypass |
| **★ Advanced Derivations (Second Pass)** | `E08-09`–`E08-15`, `E08-17`–`E08-19`, `E08-22`, `E08-23`, `E08-25`, `E08-27` | Verify cACG shape updates, sequential complex IP, activity-gated likelihood counterexamples, IS-NMF steps, underdetermined MNMF ambiguity, FastMNMF diagonalization and Jacobians, whitening rotation, consistency order, OverIVA, CI-SDR tails, and ISS rank-one convergence |

#### Self-Check Questions

**Exercise 8-1 (Three Self-Check Questions)**

**1.** Explain the WDO assumption and when it breaks down.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: W-Disjoint Orthogonality (WDO) assumes different talkers rarely hold strong energy in the same $[k,\ell]$ time-frequency bin simultaneously, allowing dominant-speaker masking. When harmonics, formants, or consonants collide in one bin, binary or real masks drop weak speech or leak crosstalk; denser overlap and longer reverberation widen the breakdown.
</details>

**2.** What is the three-stage order of GSS?

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: First run multichannel MIMO-WPE to trim late tails and preserve rank-one spatial structure. Next cluster unit-normalized spectra on the complex sphere using activity-gated cACGMM to estimate soft masks for each speaker and background noise. Finally weight unnormalized dereverberated spectra with those masks to form target/interference SCMs for MVDR or GEV (with BAN). Activity logs only gate class eligibility; they never replace array phase cues.
</details>

**3.** Which two matrices must you form when converting masks into spatial covariances?

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Form target covariance $\mathbf R_{\mathrm{tar}}$ and interference-plus-noise covariance $\mathbf R_{\mathrm{int}}$. Normalize $\sum_\ell\gamma_\ell\vec x_\ell\vec x_\ell^H/\sum_\ell\gamma_\ell$ with a denominator floor or skip guard. In multi-talker noisy scenes, sum all competing-speaker and background posteriors into the interference mask rather than assuming $1-\gamma$ is pure ambient noise, and keep one common signal scale and reference mic across both SCMs.
</details>

**Runnable Exercises E08-01–E08-06**

Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` to verify the next six exercises (implementation in the [cross-chapter enhancement exercises](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py); audio notes in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a id="e08-01"></a>

#### E08-01: Does Scale Invariance Imply Time-Shift Invariance?

Take zero-mean sequences $\vec s=[1,0,-1,0]^\top$, $\vec u=[0,1,0,-1]^\top$, and $\hat{\vec s}=\vec s+0.1\vec u$. Compute SI-SDR at original amplitude, after scaling both signals by $10^{-5}$, and when keeping $\vec s$ as reference while replacing the estimate with $\vec s$ circularly right-shifted by $1$ sample.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-01">
<summary>Hint and Full Solution (Vol. 3 · E08-01)</summary>

- **Starting hint**: Write the scale-invariant projection factor $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$ to see how uniform $10^{-5}$ scaling cancels out, then evaluate the inner product after a $1$-sample circular shift to see why the target projection collapses.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-01](../solutions_en/exercises/ch08.md#e08-01)
</details>

<a id="e08-02"></a>

#### E08-02: Does a High PIT Score Guarantee Speaker Identity Continuity?

Reusing $\vec s,\vec u$ above with reference order $[\vec s,\vec u]$ and separator output $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$, compare fixed-order scoring against optimal PIT permutation scoring.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-02">
<summary>Hint and Full Solution (Vol. 3 · E08-02)</summary>

- **Starting hint**: Compute the $2\times 2$ pairwise SI-SDR matrix between $[\vec s,\vec u]$ and the two outputs, then compare the diagonal (fixed-slot) average against the anti-diagonal (PIT-permuted) average to see why a high single-segment PIT score hides a slot swap.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-02](../solutions_en/exercises/ch08.md#e08-02)
</details>

<a id="e08-03"></a>

#### E08-03: Why Can Unmixing Still Be Ill-Conditioned Even When the Mixing Matrix Is Known?

Given two-source matrix ${\mathbf S}$ and noiseless two-mic instantaneous mixture ${\mathbf X}={\mathbf A}{\mathbf S}$ with ${\mathbf A}=[1,0.5;\ 0.5,1]$, solve for ${\mathbf S}$ and add perturbation $[0.01,-0.01]^\top$ to one observation column. Repeat after changing both off-diagonals of ${\mathbf A}$ to $0.99$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-03">
<summary>Hint and Full Solution (Vol. 3 · E08-03)</summary>

- **Starting hint**: Start from the linear mixing model, substitute the given parameters step by step, and compare condition numbers and perturbation amplification.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-03](../solutions_en/exercises/ch08.md#e08-03)
</details>

<a id="e08-04"></a>

#### E08-04: Does Unmixing Sources Automatically Restore Reference-Mic Amplitudes?

Reusing ${\mathbf A}=[1,0.5;\ 0.5,1]$ from E08-03 and $\vec s,\vec u$ from E08-01, take ${\mathbf W}=\operatorname{diag}(2,-3){\mathbf A}^{-1}$. Compute both raw unmixed outputs and source images projected back onto reference microphone $1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-04">
<summary>Hint and Full Solution (Vol. 3 · E08-04)</summary>

- **Starting hint**: Write the demixing update or projection-back formula first, then check cross-band alignment and restored reference-mic scale.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-04](../solutions_en/exercises/ch08.md#e08-04)
</details>

<a id="e08-05"></a>

#### E08-05: Does Multiplying All Masks by a Positive Constant Always Leave the SCM Unchanged?

Simplify a single-channel two-frame spectrum to scalars $[2,4]$ with equal mask weights $a$ and denominator floor $\varepsilon=10^{-12}$. Evaluate the mask-weighted second moment at $a=1,2,\varepsilon/2,\varepsilon/4$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-05">
<summary>Hint and Full Solution (Vol. 3 · E08-05)</summary>

- **Starting hint**: Form the mask-weighted target and interference spatial covariances first, then check normalization scale and floor behavior.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-05](../solutions_en/exercises/ch08.md#e08-05)
</details>

<a id="e08-06"></a>

#### E08-06: If Every Chunk Achieves 20 dB PIT, Why Does Naive Concatenation Still Swap Speakers?

Reusing $\vec s,\vec u$ from E08-01, let Chunk $1$ output $[\vec s+0.1\vec u,\;\vec u+0.1\vec s]$ and Chunk $2$ swap slots to $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$. Compare per-chunk PIT scores, naive fixed-slot concatenation, and aligned concatenation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-06">
<summary>Hint and Full Solution (Vol. 3 · E08-06)</summary>

- **Starting hint**: Evaluate per-chunk PIT scores first, then project the naively concatenated fixed-slot streams onto full-length $\vec s$ and $\vec u$ to see how a second-chunk speaker swap ruins whole-utterance SI-SDR compared with aligned concatenation.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-06](../solutions_en/exercises/ch08.md#e08-06)
</details>

<a id="e08-07"></a>

#### E08-07: How Does AuxIVA Update a Single Unmixing Row?

Using Eq. (8-7) in §8.3 with ${\mathbf W}={\mathbf I}_2$ and positive-definite ${\mathbf V}=[2,1;\ 1,2]$, compute one Iterative Projection (IP) step for the first unmixing row.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-07">
<summary>Hint and Full Solution (Vol. 3 · E08-07)</summary>

- **Starting hint**: Form the weighted covariance solve and quadratic normalization step from Eq. (8-7), then verify unit norm under $\mathbf V$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-07](../solutions_en/exercises/ch08.md#e08-07)
</details>

<a id="e08-08"></a>

#### E08-08: What Does Multiplying Spectral Bases and Activations in ILRMA Produce?

For a single source (bins as rows, frames as columns), take nonnegative matrices:

$${\mathbf T}=\begin{bmatrix}1&0.2\\0.5&1\end{bmatrix},\qquad
{\mathbf H}=\begin{bmatrix}2&0.5\\0.1&3\end{bmatrix}.$$

Compute the modeled source power spectrogram $\mathbf\Lambda={\mathbf T}{\mathbf H}$ via Eq. (8-9).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-08">
<summary>Hint and Full Solution (Vol. 3 · E08-08)</summary>

- **Starting hint**: Multiply each spectral template column by its corresponding temporal activation row and sum across basis rank $R$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-08](../solutions_en/exercises/ch08.md#e08-08)
</details>

<a id="e08-09"></a>

#### E08-09: Why Does the cACG Shape Update Divide by the Quadratic Form and Drop Power Scale?

At one frequency bin and one component, take unit-sphere directions ${\vec z}_1=[1,0]^\top,{\vec z}_2=[0,1]^\top$ with responsibilities $\gamma_1=3/4,\gamma_2=1/4$ and initial shape ${\mathbf B}^{(0)}={\mathbf I}_2$. Compute one fixed-point shape update via Eq. (8-20) and the updated relative density factors.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-09">
<summary>Hint and Full Solution (Vol. 3 · E08-09)</summary>

- **Starting hint**: Compute $q_\ell^{(0)}$ first, accumulate the weighted outer products, and trace-normalize $\mathbf B^{(1)}$ to $M$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-09](../solutions_en/exercises/ch08.md#e08-09)
</details>

<a id="e08-10"></a>

#### E08-10: Why Must Complex IP Write Back Conjugate Transposes and Update Row by Row?

Start from ${\mathbf W}_0={\mathbf I}_2$ and let both rows share the Hermitian positive-definite weighted covariance:

$${\mathbf V}=\begin{bmatrix}2&\mathrm{j}\\-\mathrm{j}&2\end{bmatrix}.$$

Apply Eq. (8-7) sequentially—updating row $1$, writing it back into ${\mathbf W}$, then updating row $2$—and compare with parallel updates reading stale ${\mathbf W}_0$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-10">
<summary>Hint and Full Solution (Vol. 3 · E08-10)</summary>

- **Starting hint**: Write the demixing update step by step, taking care to store $\vec w_1^H$ into row $1$ before solving row $2$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-10](../solutions_en/exercises/ch08.md#e08-10)
</details>

<a id="e08-11"></a>

#### E08-11: Why Does Joint Multi-Source Projection Back Differ from Per-Channel Scalar Regression?

Over $3$ frames, take two separated real output streams and reference-microphone observation row vector:

$${\mathbf Y}=\begin{bmatrix}1&0&1\\0&1&1\end{bmatrix},\qquad
{\vec x}_r=\begin{bmatrix}1&2&3\end{bmatrix}.$$

Holding ${\mathbf Y}$ fixed, find the joint least-squares row vector ${\vec a}$ fitting ${\vec a}{\mathbf Y}$ to ${\vec x}_r$, and compare with independent scalar regression per stream.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-11">
<summary>Hint and Full Solution (Vol. 3 · E08-11)</summary>

- **Starting hint**: Check whether the two rows of $\mathbf Y$ are orthogonal before comparing joint normal equations against separate scalar projections.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-11](../solutions_en/exercises/ch08.md#e08-11)
</details>

<a id="e08-12"></a>

#### E08-12: Does Updating Priors by Frame-Mean Posteriors Under Activity Gating Always Raise Likelihood?

Take two classes (target $j=1$ and background $j=2$) over $3$ frames with gates $a_{j,\ell}$ equal to $[1,1]$, $[0,1]$, $[0,1]$ and initial priors $\vec\pi^{(0)}=[1/2,1/2]^\top$. Holding shapes fixed, let frame $1$ have relative densities $[9,1]$ (for instance, ${\vec z}_1={\vec e}_1$, target shape $\propto\operatorname{diag}(9,1)$, background ${\mathbf I}_2$) and frames $2,3$ have background density $1$. Check whether $\vec\pi^{(1)}=\frac{1}{T}\sum_\ell\vec\gamma_\ell$ increases Eq. (8-21).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-12">
<summary>Hint and Full Solution (Vol. 3 · E08-12)</summary>

- **Starting hint**: Evaluate both terms of the conditioned log-likelihood Eq. (8-21) before and after replacing $\vec\pi^{(0)}$ with the mean posterior.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-12](../solutions_en/exercises/ch08.md#e08-12)
</details>

<a id="e08-13"></a>

#### E08-13: Holding Unmixing Fixed, How Does ILRMA Execute One Basis and Activation Update?

For a single source over two bins and two frames with power matrix ${\mathbf P}$, rank $R=1$, and initial factors:

$$\begin{aligned}
{\mathbf P}&=\begin{bmatrix}1&1\\9&9\end{bmatrix},\quad
{\mathbf T}_0=\begin{bmatrix}1\\1\end{bmatrix},\quad
{\mathbf H}_0=\begin{bmatrix}1&1\end{bmatrix}.
\end{aligned}$$

Execute one alternating step of Eq. (8-11)—updating ${\mathbf T}$, refreshing $\mathbf\Lambda$, then updating ${\mathbf H}$—and track $J=\sum_{k,\ell}(P[k,\ell]/\lambda[k,\ell]+\ln\lambda[k,\ell])$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-13">
<summary>Hint and Full Solution (Vol. 3 · E08-13)</summary>

- **Starting hint**: Compute $\mathbf U$ and $\mathbf D$ via Eq. (8-11), refresh $\mathbf\Lambda$ immediately after updating $\mathbf T$, and check IS divergence descent.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-13](../solutions_en/exercises/ch08.md#e08-13)
</details>

<a id="e08-14"></a>

#### E08-14: If Underdetermined MNMF Can Parameterize Three Sources, Can It Identify Them at One Bin?

With $M=2$ mics and $K=3$ sources at a single isolated bin (unit powers $\lambda_c=1$), compare two positive-definite source covariance parameterizations:

$$\begin{aligned}
\text{Model A: }{\mathbf R}_1&=\tfrac{1}{2}{\mathbf I}_2,\quad
{\mathbf R}_2={\mathbf R}_3=\tfrac{1}{4}{\mathbf I}_2,\\
\text{Model B: }{\mathbf R}_1&=\operatorname{diag}(0.6,0.2),\\
{\mathbf R}_2&={\mathbf R}_3=\operatorname{diag}(0.2,0.4).
\end{aligned}$$

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-14">
<summary>Hint and Full Solution (Vol. 3 · E08-14)</summary>

- **Starting hint**: Sum the three source covariances under both models and compare total observation covariance $\mathbf R$ against the MWF outputs.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-14](../solutions_en/exercises/ch08.md#e08-14)
</details>

<a id="e08-15"></a>

#### E08-15: How Are Source Images Reconstructed After Joint Congruence Diagonalization?

At one frequency bin with unit source powers, take positive-definite spatial matrices and non-unitary invertible diagonalizer:

$$\begin{aligned}
{\mathbf G}_1&=\begin{bmatrix}3&2\\2&2\end{bmatrix},\qquad
{\mathbf G}_2=\begin{bmatrix}4&1\\1&1\end{bmatrix},\qquad
{\mathbf Q}=\begin{bmatrix}1&-1\\0&1\end{bmatrix}.
\end{aligned}$$

For ${\vec x}=[2,1]^\top$, verify joint congruence diagonalization and confirm equivalence between transform-domain scalar Wiener filtering and microphone-domain matrix Wiener filtering.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-15">
<summary>Hint and Full Solution (Vol. 3 · E08-15)</summary>

- **Starting hint**: Compute $\mathbf Q\mathbf G_c\mathbf Q^H$ first, apply scalar ratios to $\mathbf Q\vec x$, and map back via $\mathbf Q^{-1}$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-15](../solutions_en/exercises/ch08.md#e08-15)
</details>

<a id="e08-16"></a>

#### E08-16: Stitching Long-Form Audio Using Overlap Waveform Correlation Alone

Synthesize two $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ ($32000$-sample) sinusoids at $250\ \mathrm{Hz}$ and $625\ \mathrm{Hz}$ with peak amplitude $0.12$ and $320$-sample squared-sine fades at both ends. Form crosstalk slots $v_1=s_1+0.1s_2$ and $v_2=s_2+0.1s_1$: Chunk $1$ covers $[0,19200)$ in order $[v_1,v_2]$, while Chunk $2$ covers $[12800,32000)$ in flipped order $[v_2,v_1]$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-16">
<summary>Hint and Full Solution (Vol. 3 · E08-16)</summary>

- **Starting hint**: Extract the $6400$-sample overlap region, evaluate the $2\times 2$ correlation matrix Eq. (8-31), and compare naive vs. aligned overlap-add.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-16](../solutions_en/exercises/ch08.md#e08-16)
</details>

<a id="e08-17"></a>

#### E08-17: Why Can Zero Correlation After Whitening Still Fail Statistical Independence?

Let independent discrete sources $s_1,s_2$ each take $-1$ or $+1$ with probability $1/2$ (zero mean, covariance ${\mathbf I}_2$), mixed via:

$${\mathbf A}=\begin{bmatrix}1&1/2\\1/2&1\end{bmatrix}$$

into ${\vec x}={\mathbf A}{\vec s}$. Whiten with ${\mathbf A}^{-1}$ and left-multiply by a $45^\circ$ orthogonal rotation to show the outputs have zero correlation yet remain statistically dependent.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-17">
<summary>Hint and Full Solution (Vol. 3 · E08-17)</summary>

- **Starting hint**: List all four rotated support points and test whether $P(y_1=0,y_2=0)$ equals $P(y_1=0)P(y_2=0)$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-17](../solutions_en/exercises/ch08.md#e08-17)
</details>

<a id="e08-18"></a>

#### E08-18: Any Two Positive-Definite Matrices Can Be Jointly Diagonalized by Congruence—Why Not Three?

At one bin with $M=2$ mics, take three strictly positive-definite spatial covariances with eigenvalues $(1,1)$, $(1,2)$, and $(1,3)$:

$$\begin{aligned}
{\mathbf G}_1&={\mathbf I}_2,\qquad
{\mathbf G}_2=\operatorname{diag}(1,2),\\
{\mathbf G}_3&=\begin{bmatrix}2&1\\1&2\end{bmatrix}.
\end{aligned}$$

Prove that no invertible ${\mathbf Q}\in\mathbb{C}^{2\times2}$ simultaneously diagonalizes all three by congruence.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-18">
<summary>Hint and Full Solution (Vol. 3 · E08-18)</summary>

- **Starting hint**: Diagonalizing $\mathbf G_1=\mathbf I_2$ forces $\mathbf Q\mathbf Q^H$ to be diagonal; check the commutativity consequence for $\mathbf G_2$ and $\mathbf G_3$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-18](../solutions_en/exercises/ch08.md#e08-18)
</details>

<a id="e08-19"></a>

#### E08-19: Why Must FastMNMF Retain the Log-Determinant Jacobian Term?

Reusing ${\mathbf Q},{\mathbf G}_1,{\mathbf G}_2,{\vec x}$ from E08-15 with ${\mathbf Q}{\mathbf G}_1{\mathbf Q}^H=\operatorname{diag}(1,2)$, ${\mathbf Q}{\mathbf G}_2{\mathbf Q}^H=\operatorname{diag}(3,1)$, unit powers, beam-space vector $\tilde{\vec x}={\mathbf Q}{\vec x}=[1,1]^\top$, $\vec d=[4,3]^\top$, and $\det {\mathbf Q}=1$:

Evaluate Eq. (8-15), then rescale $\mathbf Q'=2\mathbf Q$ alongside $\vec g_c'=4\vec g_c$ ($\vec d'=4\vec d$) to check physical covariance invariance and the effect of omitting $-2\ln|\det \mathbf Q|$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-19">
<summary>Hint and Full Solution (Vol. 3 · E08-19)</summary>

- **Starting hint**: Compute how the quadratic, log-variance, and log-determinant terms transform under the joint rescaling $\mathbf Q'=2\mathbf Q$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-19](../solutions_en/exercises/ch08.md#e08-19)
</details>

<a id="e08-20"></a>

#### E08-20: Why Should Mixture Consistency Allocate Residuals Proportionally to Uncertainty?

At one TF bin with mono mixture $x=4$, aligned initial estimates $\widehat{\vec y}=[1,1]^\top$, and uncertainty weights $\vec v=[1,3]^\top$, minimize $\frac{1}{2}(\delta_1^2/v_1+\delta_2^2/v_2)$ subject to $y_1+y_2=4$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-20">
<summary>Hint and Full Solution (Vol. 3 · E08-20)</summary>

- **Starting hint**: Apply Eq. (8-35) to split the residual discrepancy $x-(\widehat y_1+\widehat y_2)$ in proportion to $v_1$ and $v_2$.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-20](../solutions_en/exercises/ch08.md#e08-20)
</details>

<a id="e08-21"></a>

#### E08-21: Magnitude and Phase Ceilings of Bounded Real, Unbounded Real, and Complex Oracle Masks

Verify three TF mask ceilings in two steps:

1. **Unit-scale two-bin comparison**: For target $S_1=[1,\mathrm{j}]$, interferer $S_2=[-0.8,1]$, and mixture $X=[0.2,\;1+\mathrm{j}]$, find optimal bounded real $[0,1]$, unbounded real $[0,\infty)$, and complex oracle masks with residual squared errors.
2. **Synthesized time-domain audio and disk check**: Scale phasors by $0.1$ into $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ ($32000$-sample) real two-tone signals $s(t)=0.1\cos(2\pi\cdot500t)-0.1\sin(2\pi\cdot1250t)$, $v(t)=-0.08\cos(2\pi\cdot500t)+0.1\cos(2\pi\cdot1250t)$, and $x(t)=s(t)+v(t)$. Apply all three masks at $500\ \mathrm{Hz}$ and $1250\ \mathrm{Hz}$ with $320$-sample squared-sine edge tapers and compare analytic vs. disk WAV MSE over steady window $[2400,29600)$ ($27200$ samples).

Companion listening (bundled synthetic PCM; listen in this order):

- [Target](../codes/chapters/ch08/mask_audio/mask_target.wav)
- [Interferer](../codes/chapters/ch08/mask_audio/mask_other.wav)
- [Mixture](../codes/chapters/ch08/mask_audio/mask_mixture.wav)
- [Bounded Real Mask](../codes/chapters/ch08/mask_audio/mask_bounded_real.wav)
- [Unbounded Real Mask](../codes/chapters/ch08/mask_audio/mask_unbounded_real.wav)
- [Complex Oracle Mask](../codes/chapters/ch08/mask_audio/mask_complex_oracle.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch08/mask_audio/MANIFEST.json).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-21">
<summary>Hint and Full Solution (Vol. 3 · E08-21)</summary>

- **Starting hint**: Project each complex target onto the mixture ray for real masks, then compute complex ratio $S_1/X$ for cIRM.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-21](../solutions_en/exercises/ch08.md#e08-21)
</details>

<a id="e08-22"></a>

#### E08-22: How Does the Ordering of Two Consistency Projections Alter Overlapping Samples?

Using Chapter 2's [STFT module](../codes/chapters/ch02/core/spectral.py) with a length-$4$ rectangular window, hop $2$, and no center padding, constant mixture $\vec x=[1,1,1,1,1,1]^\top$ splits into two frames sharing $n=2,3$ (unnormalized DFT, $1/4$-scaled iDFT). Let stream $1$'s frame inverse DFTs be $[0,0,0,0]$ and $[1,1,1,1]$ (inconsistent on $n=2,3$) and stream $2$ be all zeros.

With per-frame weights $v_1(0)=3,v_2(0)=1$ and $v_1(1)=1,v_2(1)=3$, mixture consistency $\mathcal P_{\mathrm{mix}}$ and STFT consistency $\mathcal P_{\mathcal S}$ assign stream $1$ the residual shares:

$$\begin{aligned}
\alpha_1[\ell]&=\frac{v_1[\ell]}{v_1[\ell]+v_2[\ell]},\\
\alpha_1[0]&=3/4,\qquad\alpha_1[1]=1/4.
\end{aligned}\tag{8-37}$$

Because weights are constant across bins inside each frame, compare $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ and $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$ directly in the time domain.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-22">
<summary>Hint and Full Solution (Vol. 3 · E08-22)</summary>

- **Starting hint**: Track the overlapping samples $n=2,3$ in both orders and check whether both consistency rules hold simultaneously at the end.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-22](../solutions_en/exercises/ch08.md#e08-22)
</details>

<a id="e08-23"></a>

#### E08-23: How Does Strong Background Noise Affect PCA, and How Are OverIVA Background Rows Built?

Work two contrasting cases: first, show with $M=3$ mics how energy-based PCA eliminates a weak target under strong directional noise; second, construct OverIVA's closed-form orthogonal background row via Eq. (8-16) for $M=2$ and $K=1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-23">
<summary>Hint and Full Solution (Vol. 3 · E08-23)</summary>

- **Starting hint**: Compare leading principal eigenvectors under high noise power against the orthogonality equation $\mathbf J\mathbf C_1=\mathbf C_2$ in Eq. (8-16).
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-23](../solutions_en/exercises/ch08.md#e08-23)
</details>

<a id="e08-24"></a>

#### E08-24: Polarity and Gain Jumps After Correct Matching: Hand Math and Two-Chunk Audio

Analyze sign and scale jumps across matched chunks in two parts:

1. **Four-sample overlap hand math**: Let previous-chunk overlap outputs be ${\mathbf P}=[1,-1,0,0;\ 0,0,1,-1]$ and test current-chunk ${\mathbf C}=-{\mathbf P}$ and ${\mathbf C}=-2{\mathbf P}$ under absolute correlation matching, naive overlap averaging, and Eq. (8-32) scalar calibration, noting DC-offset sensitivity.
2. **Two-second continuous audio check**: Synthesize $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ ($32000$-sample) stereo sinusoids—Slot $1$: $0.1\sin(2\pi\cdot500t)$, Slot $2$: $0.1\sin(2\pi\cdot1500t)$—with $320$-sample squared-sine edge tapers. Chunk $1$ covers $[0,19200)$ as $s_i[n]$, Chunk $2$ covers $[12800,32000)$ as $-2s_i[n]$ ($6400$-sample overlap); compare uncorrected, polarity-only, and full scalar correction.

Companion listening (bundled synthetic PCM; listen in this order):

- [Common Reference](../codes/chapters/ch08/css_audio/css_reference.wav)
- [Aligned Permutation, Uncorrected](../codes/chapters/ch08/css_audio/css_naive.wav)
- [Polarity-Only Correction](../codes/chapters/ch08/css_audio/css_polarity.wav)
- [Full Scalar Correction](../codes/chapters/ch08/css_audio/css_corrected.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch08/css_audio/MANIFEST.json).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-24">
<summary>Hint and Full Solution (Vol. 3 · E08-24)</summary>

- **Starting hint**: Compute the scalar regression factor $g_c$ via Eq. (8-32) on the overlap and inspect the envelope across the linear cross-fade.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-24](../solutions_en/exercises/ch08.md#e08-24)
</details>

<a id="e08-25"></a>

#### E08-25: Convolutive-Invariant CI-SDR and Filter Overfitting Boundaries

On length $N_s=4$, take reference $\vec s_0=[1,0,-1,0]^\top$, shifted copy $\vec s_1=[0,1,0,-1]^\top$, and weak interference $\vec w=0.1[1,-1,1,-1]^\top$. Retain the full $N_s+L-1$ convolution tail per Eq. (8-25), padding estimates by $L-1$ zeros (floor $10^{-12}$, caps $\pm 120\ \mathrm{dB}$). Evaluate:

1. $\hat{\vec s}=\vec s_1$ for $L=1$ vs. $L=2$;
2. $\hat{\vec s}=\vec s_0+\vec s_1+\vec w$ for $L=1$ vs. $L=2$;
3. $\hat{\vec s}=[1,-1,1,-1]^\top$ for $L=4$, comparing full-tail scoring vs. 4-sample cropped scoring.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-25">
<summary>Hint and Full Solution (Vol. 3 · E08-25)</summary>

- **Starting hint**: Build the Toeplitz convolution matrix $\mathbf T_L(\vec s_0)$ first, then solve the least-squares projection in Eq. (8-25).
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-25](../solutions_en/exercises/ch08.md#e08-25)
</details>

<a id="e08-26"></a>

#### E08-26: Narrowband/Cross-Band Streaming Compute Budget and Single-Speaker Bypass Gate

Work two parts:

1. **Streaming MAC budget**: Using §8.6 Eq. (8-30) with $f_s=16\ \mathrm{kHz}$, $H=128$ ($R=125\ \mathrm{frames/s}$), $B=4$, $D=64$, $K_{\mathrm{proj}}=4$, compare full linear bins $F=256$ against Mel-compressed subbands $F_{\mathrm{mel}}=64$.
2. **Single-speaker fricative split and bypass gate**: A four-word single-speaker utterance has total energy $100$. Its voiced vowel $\vec{s}_{\mathrm{v}}$ (energy $99$) and word-final fricative `/s/` $\vec{s}_{\mathrm{f}}$ (energy $1$) are zero-mean and orthogonal, so $\vec{s}_{\mathrm{v}}^\top\vec{s}_{\mathrm{f}}=0$. The separator splits them into $\hat{\vec{s}}_1=\vec{s}_{\mathrm{v}}$ and $\hat{\vec{s}}_2=\vec{s}_{\mathrm{f}}$. Define the two-slot bypass gate:

$$\begin{aligned}
p&=\arg\max_{i\in\{1,2\}}E_i,\qquad
\eta_{\mathrm{dB}}=10\log_{10}\frac{E_{3-p}}{E_p},\\
(\hat{\vec{s}}_{\mathrm{out},1},\hat{\vec{s}}_{\mathrm{out},2})
&=\begin{cases}
(\hat{\vec{s}}_1+\hat{\vec{s}}_2,\ \vec{0}),&
\eta_{\mathrm{dB}}\le\tau_{\mathrm{gate}},\ p=1,\\
(\vec{0},\ \hat{\vec{s}}_1+\hat{\vec{s}}_2),&
\eta_{\mathrm{dB}}\le\tau_{\mathrm{gate}},\ p=2,\\
(\hat{\vec{s}}_1,\ \hat{\vec{s}}_2),&
\eta_{\mathrm{dB}}>\tau_{\mathrm{gate}}.
\end{cases}
\end{aligned}\tag{8-38}$$

Equation (8-38) requires the primary slot to exceed the silence threshold. When both slots are silent, the ratio is $0/0$ and stays undecided; the teaching function raises an error below its floor so apps check silence first.

Set $\tau_{\mathrm{gate}}=-18.0\ \mathrm{dB}$. Assuming the dropped fricative causes one word error while other words stay right, compare SI-SDR and WER before and after merging. Then test two talkers with slot energies $(99,9.9)$ and $(99,1)$ to see when the gate preserves separate outputs.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-26">
<summary>Hint and Full Solution (Vol. 3 · E08-26)</summary>

- **Starting hint**: Compute $\eta_{\mathrm{dB}}=10\log_{10}(E_{\mathrm{sec}}/E_{\mathrm{pri}})$ and compare against $\tau_{\mathrm{gate}}=-18.0\ \mathrm{dB}$ for each energy pair.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-26](../solutions_en/exercises/ch08.md#e08-26)
</details>

<a id="e08-27"></a>

#### E08-27: Inversion-Free Rank-1 ISS vs. IP Convergence on Complex Two-Channel AuxIVA

Consider a single complex bin of two-channel AuxIVA with Hermitian positive-definite weighted covariances and initial unmixing matrix (row $c$ stores $\vec w_c^H$):

$$\mathbf V_1=\begin{bmatrix}4&4\mathrm j\\-4\mathrm j&20\end{bmatrix},\qquad
\mathbf V_2=\begin{bmatrix}20&4\mathrm j\\-4\mathrm j&4\end{bmatrix},\qquad
\mathbf W^{(0)}=\mathbf I_2.$$

With fixed-covariance auxiliary cost:

$$\mathcal Q_{\mathrm{IVA}}(\mathbf W)=\sum_{c=1}^2 \vec w_c^H\mathbf V_c\vec w_c-2\ln\lvert\det\mathbf W\rvert,$$

compute: (1) initial $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})$; (2) one full sweep of **IP (Eq. (8-7))** and one full sweep of **ISS (Eq. (8-8) rank-one update)**, verifying $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})>\mathcal Q_{\mathrm{IVA}}(\mathbf W_{\mathrm{ISS}}^{(1)})$; (3) $5$ sweeps of both solvers, checking monotonic descent, gap to the global minimum, off-diagonal congruence residuals, and complexity.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch08.md#e08-27">
<summary>Hint and Full Solution (Vol. 3 · E08-27)</summary>

- **Starting hint**: Run one sweep of Eqs. (8-7) and (8-8) on the $2\times 2$ complex matrices and track $\mathcal Q_{\mathrm{IVA}}(\mathbf W)$ across five sweeps.
- **Full derivation and check**: See [solutions_en/exercises/ch08.md#e08-27](../solutions_en/exercises/ch08.md#e08-27)
</details>

> **End-of-Chapter Handoff**: This chapter disentangled simultaneous overlapping talkers through non-Gaussian spires, four cross-frequency permutation locks, spherical cACGMM clustering, discriminative and generative neural separation, and long-meeting CSS/Graph-PIT stitching. Those models mostly assume talkers remain stationary over an analysis window; in real rooms, people pace, pause, and trigger false wall reflections. [Chapter 9: Source Tracking](09_source-tracking.md) next builds the book's canonical Kalman and particle filtering foundation to turn jittery single-frame snapshots into continuous multi-target tracks.

---

> 📄 Chapter Info: 14 numbered figures + 5 real-audio clinic plots (plus cross-reference to Fig. 22) | [Home](00_overview.md)
