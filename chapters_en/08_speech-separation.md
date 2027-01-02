🌐 [简体中文](../chapters/08_speech-separation.md) ｜ **English**

> **Chapter 8 · Speech Separation** | [Overview](00_overview.md) | Previous: [Chapter 7](07_wpe-dereverberation.md) | Next: [Chapter 9](09_source-tracking.md)

---

## 8. Speech Separation

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to Group G07 below, open the Blind Source Separation Interactive Lab to squeeze the Gaussian bell back into a speech spire, then follow Track 1 through `§8.1→§8.3` core, `§8.4`, `§8.5`, and `§8.6` (skip `[★★ Advanced]` ISS/FastMNMF/OverIVA and consistency projections on a first pass). **Engineers already familiar with ICA or neural separation** can jump straight to [§8.3](#sec-8-3) (four permutation locks and projection back), [§8.4](#sec-8-4) (CGMM→cACGMM and activity-guided GSS), [§8.5](#sec-8-5) (SI-SDR orthogonal projection traps), and [§8.6](#sec-8-6) (TF-GridNet and CSS polarity/gain stitching).
> - **Three time budgets**: Skim **45 min** (listen to G07 + interactive lab + Figures 209/210/211 selection map) | Deep read **2.5 h** (work ICA/AuxIVA/cACGMM derivations and numerical examples) | Hands-on **5 h** (run `toy09`, the pure-NumPy GSS loop, and all 27 exercises).
> - **Cross-chapter handoff**: Building on [Chapter 7](07_wpe-dereverberation.md)'s MIMO-WPE trimming late reverberation back within one STFT frame so the narrowband mixture model holds, this chapter separates simultaneous overlapping talkers via non-Gaussianity, spherical clustering, and deep architectures. Static separation still assumes talkers stay put; [Chapter 9](09_source-tracking.md) next introduces Kalman and particle filtering to track moving, pausing talkers continuously over time.

When Male Speaker A on the left ($-38^\circ$) and Female Speaker B on the right ($+42^\circ$) talk at once in a living room, every microphone captures both voices overlapped together—the classic **cocktail party problem**. Running MIMO-WPE from [Chapter 7](07_wpe-dereverberation.md) first trims long late reverberation back inside a single STFT frame so the narrowband linear mixture model holds. This chapter then splits overlapping talkers into clean, independent voice streams.

By the end of this chapter, you will hear real two-talker separation and band-permutation artifacts directly. You will master the **"peaky spire to wide bell + four permutation locks"** principle of blind separation, and trace the full engineering arc from statistical BSS (ICA / AuxIVA / ILRMA) and spatial clustering (CGMM → cACGMM / GSS) to modern deep architectures (Conv-TasNet / TF-GridNet) and Continuous Speech Separation (CSS).

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (Read Straight Through)** | `§8.1` → `§8.2` → `§8.3` core (ICA → AuxIVA → ILRMA → projection back) → `§8.4.1` & `§8.4.3`–`§8.4.5` → `§8.5` → `§8.6` core (masks, PIT, Conv-TasNet / TF-GridNet, CSS) → `§8.7` | Hear real two-talker overlap and all three permutation failures; master the four permutation locks, CGMM-to-cACGMM ladder, neural architectures, and CSS stitching |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§8.3` (ISS, MNMF / FastMNMF, OverIVA, TRINICON), `§8.4.2` (activity-constrained cACGMM EM), `§8.6` (mixture & STFT consistency) | Study inversion-free rank-one updates, joint diagonalization, overdetermined orthogonal complements, spherical EM, and consistency projection order |

> **Listen first, then rotate the mixture yourself**: Start with the real two-talker clinic in §8.1 (Group G07). Then launch the zero-install browser lab—**[Blind Source Separation Interactive Lab](../assets/readme/lab/separation-lab.html?lang=en)**—to drag the unmixing angle, squeeze the Gaussian bell back into a speech spire, and toggle cross-frequency permutation locking. Run [Micro-Toy toy09 (ICA Kurtosis and Permutation Alignment)](../micro_toys/toy09_ica_kurtosis_perm.py) for fault injection. Pure-NumPy code lives in [`codes/chapters/ch08/`](../codes/chapters/ch08/), open-source audits live in the [Separation Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md), and extended matrix proofs live in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#2-advanced-separation-overiva-fastmnmf-trinicon-and-cacgmm-perturbation) (notation note: Section 2 of the handbook follows source-paper symbols, writing this chapter's speaker count $K$ and frame count $T$ as $N$—or target count $N_{\mathrm{tar}}$, source index $n$—and $L$, while keeping STFT index $[k,\ell]$ identical).

<a name="sec-8-1"></a>

### 8.1 Multi-Speaker Speech Separation: The Cocktail Party Problem

#### Real-Voice Clinic and Interactive Lab

Dereverberation strips delayed reflections coming from the **same source** across time. Speech separation disentangles **different sources** overlapping at the same time and frequency. Imagine a four-microphone array on a living-room table with Male Speaker A at $-38^\circ$ and Female Speaker B at $+42^\circ$ talking together.

Before reading any equations, audition **Real-Speech Overlap Clinic Group G07** (real Mandarin voices plus real room noise, $16\ \mathrm{kHz}$, shared clipping-free gain; lower your volume first). Higher SI-SDR indicates cleaner separation (defined in §8.5):

| Group G07 Clip (Left Male A $-38^\circ$ + Right Female B $+42^\circ$) | Processing Mechanism | Measured SI-SDR (vs. Target) | Listening & Physical Diagnosis |
|---|---|---:|---|
| 1. [Male + Female Overlapping Mix](../assets/real_audio_clinic/audio/g07_overlap_mix.wav) | Raw 4-mic reference channel mixture | Male $-0.02\ \mathrm{dB}$ / Female $-0.02\ \mathrm{dB}$ | Both talkers overlap at equal loudness and mask each other |
| 2. [Mask-MVDR Output: Male A](../assets/real_audio_clinic/audio/g07_sep_male_a.wav) | Spatial covariance locks Male A and nulls Female B | **$+13.21\ \mathrm{dB}$** ($+13.23\ \mathrm{dB}$ gain) | Left male voice stands out cleanly while female voice drops sharply |
| 3. [Mask-MVDR Output: Female B](../assets/real_audio_clinic/audio/g07_sep_female_b.wav) | Target and interference masks swapped | **$+17.27\ \mathrm{dB}$** ($+17.29\ \mathrm{dB}$ gain) | Right female voice emerges clearly with deep male suppression |
| 4. [Band Permutation Swap (1.2 kHz Split)](../assets/real_audio_clinic/audio/g07_perm_inversion.wav) | $<1.2\ \mathrm{kHz}$ Male A + $\ge 1.2\ \mathrm{kHz}$ Female B | Male drops to **$+5.58\ \mathrm{dB}$** | Male pitch fundamentals stitch awkwardly to female sibilants |
| 5. [CSS Boundary Polarity Flip (0.6 s Blocks)](../assets/real_audio_clinic/audio/g07_css_polarity_click.wav) | Adjacent $0.6\ \mathrm{s}$ chunks stitched without sign alignment | **$5$ polarity clicks** across clip | Sharp audible clicks strike at $0.6, 1.2, 1.8, 2.4,$ and $3.0\ \mathrm{s}$ |

Right after hearing Clip 4's band-swapped spectrum, launch the **[Blind Source Separation Interactive Lab](../assets/readme/lab/separation-lab.html?lang=en)**. Rotate the unmixing angle to watch the histogram and excess-kurtosis curve sharpen from a wide Gaussian bell back into tall speech spires, then toggle the cross-frequency permutation lock to see band misalignment disappear.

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
- **Underdetermined ($K>M$)**: One phone mic ($M=1$) capturing two talkers, or two mics capturing three. No square inverse exists; separation requires full-rank spatial covariances (MNMF), sparse masks, or deep neural networks.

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

Whenever you read "time-frequency mask," check which of three distinct roles it plays: (1) **direct single-channel masking**, multiplying $M_c[k,\ell]X_{r_0}[k,\ell]$ before iSTFT; (2) **multichannel covariance weighting**, using nonnegative real $\gamma_c[k,\ell]$ to accumulate SCMs for linear MVDR without altering phase; or (3) **post-beamformer masking**. The table below summarizes all three paradigms in this chapter (mask formulas appear in §8.6):

| Separation Paradigm | Representative Methods | Core Mechanism | Assumptions & Operating Boundaries |
|---|---|---|---|
| Classical BSS (§8.3) | ICA, AuxIVA, ILRMA, MNMF | Statistical independence plus envelope coupling or low-rank spectral bases | Training-free; square methods need $K=M$ and multi-second statistics |
| Activity-guided clustering (§8.4) | CGMM → cACGMM + MVDR (GSS) | Activity timestamps lock permutations; spherical clustering estimates masks | Training-free separator, strong in heavy reverb; needs activity logs |
| Deep separation & CSS (§8.6) | Conv-TasNet, TF-GridNet, CSS | Supervised neural mapping to masks, complex spectra, or waveforms | Handles mono underdetermined overlap and low latency; domain-bound |

#### The Three Permutation Ambiguities at a Glance

A living-room mixture never tags Left Male A as "Slot 1" and Right Female B as "Slot 2." This single root cause—**permutation ambiguity**—resurfaces in three distinct forms across the chapter:

| Permutation Type | Where It Happens | Effect on "Male A + Female B" | Solution & Section |
|---|---|---|---|
| **1. Frequency-band permutation** | Per-bin blind separation (FD-ICA) | Low bands keep Male A while high bands swap to Female B (G07 Clip 4, $+5.58\ \mathrm{dB}$) | AuxIVA envelope rope, ILRMA timbre zipper (§8.3), GSS schedule pins (§8.4) |
| **2. Training-slot permutation** | Supervised neural training | Network separates cleanly into swapped heads; fixed-index loss punishes it | Permutation Invariant Training PIT / utterance-level uPIT (§8.6) |
| **3. Cross-chunk permutation** | Long-meeting sliding windows (CSS) | Chunk 1 puts A in Slot 1, Chunk 2 flips Slot 1 to B or flips sign (G07 Clip 5) | Overlap correlation matching + polarity/gain calibration + cross-fading (§8.6) |

Keep this three-way map handy. Every algorithm below unlocks one specific row.

<a name="sec-8-2"></a>

### 8.2 Ordering of Processing Modules

Full-duplex multi-microphone front-ends follow [Chapter 10 §10.1 Fig. 22](10_engineering-practice.md#sec-10-1): **Capture → Linear AEC → MIMO-WPE (port `X_wpe`) → Spatial Separation or Beamforming → Per-Stream Post-Processing (RES/NLP + NS/AGC) → ASR**. All three routes in this chapter tap **`X_wpe`** under two core rules:

1. **Dereverberate before spatial separation**: Trimming late tails with WPE restores narrowband Eq. (8-2) and tightens directional clusters.
2. **Keep linear spatial separation ahead of per-stream nonlinearities**: Independent per-mic nonlinear gains corrupt inter-channel amplitude and phase ratios, breaking spatial nulls. Place RES, NS, and AGC after separation on single streams.

| Separation Route | Position in Fig. 22 | System Role & Interface Contract |
|---|---|---|
| Classical BSS (§8.3) | Multi-stream trunk after `X_wpe` | Unmixes multichannel spectra; requires projection back before post-processing |
| Guided Separation (§8.4) | Mask + beamformer branch after `X_wpe` | Uses activity logs to estimate soft masks, then builds SCMs on unnormalized `X_wpe` |
| Deep Separation & CSS (§8.6) | Multi-stream bypass after `X_wpe` | Predicts multi-stream masks/spectra/waveforms; needs chunk stitching and single-talker bypass |

<a name="sec-8-3"></a>

### 8.3 Classical Blind Source Separation: Spires, Bells, and Four Permutation Locks

Blind source separation receives neither clean references nor speaker angles—only the mixed multichannel recording. Figure 102 places classical statistical BSS and modern neural separation onto one two-dimensional map of spatial modeling versus spectral priors.

![Figure 102: Two-dimensional taxonomy of speech separation algorithms across spatial modeling and source spectral priors](../figures_en/fig102_bss_hierarchy.png)

Read Figure 102 diagonally: the lower-left quadrant (FD-ICA → AuxIVA → ILRMA → MNMF/FastMNMF) spans **training-free statistical separation** that progressively adds cross-frequency envelopes, low-rank NMF timbre, and full-rank spatial covariances. The upper-right quadrant (cACGMM/GSS → neural masks/TF-GridNet → end-to-end waveforms) brings fine time-frequency priors and data-driven learning to underdetermined and heavy-overlap scenes.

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

Run [Micro-Toy toy09 (ICA Kurtosis and Permutation Alignment)](../micro_toys/toy09_ica_kurtosis_perm.py) in your terminal to inject Gaussian unidentifiability and broken permutation alignment:

```bash
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --en --verify                # Baseline: 36.9 deg + aligned bands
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

Replacing $H(y_c)$ with a heavy-tailed negative log-prior $-\ln p(y_c)$ turns minimum mutual information into maximum likelihood. The prior squeezes each channel into a speech spire while the volume barrier $-2\ln|\det\mathbf W|$ prevents rows from collapsing onto one speaker. Classical FD-ICA aligns bins afterward using DOA phases and envelope correlation ([Sawada et al., 2004](https://doi.org/10.1109/TSA.2004.832994)).

#### AuxIVA: The Envelope Rope and the Sum-Swap Decoupling Step

**AuxIVA (Auxiliary-function-based Independent Vector Analysis, [Ono, WASPAA 2011](https://doi.org/10.1109/ASPAA.2011.6082320))** upgrades scalar $y_c[k,\ell]$ to a broadband vector $\bar{\vec y}_c[\ell]=[y_c[0,\ell],\dots,y_c[F-1,\ell]]^\top$ with spherical complex Laplace prior $\exp(-2r_c[\ell])$. Broadband norm $r_c[\ell]=\|\bar{\vec y}_c[\ell]\|_2$ acts as an envelope rope tying all bins inside one square root, giving the average negative log-likelihood:

$$\begin{aligned}
r_c[\ell]&=\sqrt{\sum_{k=0}^{F-1}|y_c[k,\ell]|^2},\\
J_{\mathrm{IVA}}&=\frac{2}{T}\sum_{c=1}^{M}\sum_{\ell=1}^{T}r_c[\ell]
-2\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.
\end{aligned}\tag{8-6}$$

**Two-bin alignment hand check**: Suppose bin $k_1$ carries two-frame envelopes $[2,0.5]$ and $[0.5,2]$, and bin $k_2$ carries the exact same pair. Swapping rows leaves $|\det\mathbf W|$ unchanged, so alignment minimizes total broadband norm. Aligned co-modulation gives $2\sqrt{2}+1/\sqrt{2}=5/\sqrt{2}$ per frame, totaling $5\sqrt{2}\approx\mathbf{7.071}$. Swapping $k_2$'s slots turns all four norms into $\sqrt{2^2+0.5^2}=\sqrt{4.25}$, raising cost to $4\sqrt{4.25}\approx\mathbf{8.246}>7.071$. The unsupervised objective picks the aligned pairing automatically!

**Key derivation: tangent majorization and the sum-swap magic step.** The coupled square root $\sqrt{\sum_k |y_c[k,\ell]|^2}$ binds every frequency bin together. Two clean moves decouple it into step-size-free closed-form updates:

1. **Cap the square root with a tangent line**: Using $2\sqrt{u}\le u/\sqrt{u_0}+\sqrt{u_0}$ (equality iff $u=u_0$) at previous envelope $\sqrt{u_0}=r_c^{\mathrm{old}}[\ell]>0$:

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

Forming $\mathbf V_c[k]$ and inverting $M$ matrices in IP costs $O(TM^3+M^4)$ per bin per sweep. **ISS ([Scheibler & Ono, ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9053556))** treats output channel $p$ as a pivot and applies weighted Gram–Schmidt rank-one updates to all $M$ rows at once—cutting cost to $O(TM^2+M^3)$ with zero matrix inversion (see [E08-27](#e08-27)):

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

#### Underdetermined and Overdetermined Extensions: MNMF, FastMNMF, OverIVA, and TRINICON [★★ Advanced]

For **underdetermined mixtures ($K>M$)** or diffuse reverberant sources, square demixing breaks down. **Full-rank MNMF ([Sawada et al., 2013](https://doi.org/10.1109/TASL.2013.2239990))** models each source image as $\vec c_c[k,\ell]\sim\mathcal{CN}(\vec 0,\lambda_c[k,\ell]\mathbf G_c[k])$ with total covariance $\mathbf R[k,\ell]=\sum_{c=1}^K\lambda_c[k,\ell]\mathbf G_c[k]$, then reconstructs each source via Multichannel Wiener Filtering (MWF; single-bin limits in [E08-14](#e08-14)):

$$\begin{aligned}
J_{\mathrm{MNMF}}&=\sum_{k,\ell}\Bigl(\ln\det\mathbf R[k,\ell]
+\vec x^H[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell]\Bigr),
\end{aligned}\tag{8-12}$$

$$\hat{\vec c}_c[k,\ell]=\mathbf R_c[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell].\tag{8-13}$$

Full-rank MNMF requires an $O(M^3)$ inversion at every time-frequency bin. **FastMNMF ([Sekiguchi et al., 2020](https://doi.org/10.1109/TASLP.2020.3019181))** constrains all $\mathbf G_c[k]$ at bin $k$ to be jointly diagonalized by one shared invertible matrix $\mathbf Q[k]$, turning matrix inversions into scalar divisions and cutting 16-mic cost by $54\times$ (Figure 152; three-matrix limit in [E08-18](#e08-18), Jacobian check in [E08-19](#e08-19)):

$$\begin{aligned}
\mathbf Q[k]\mathbf G_c[k]\mathbf Q^H[k]&=\operatorname{diag}(\vec g_c[k]),\qquad
\tilde{\vec x}[k,\ell]=\mathbf Q[k]\vec x[k,\ell],\\
d_m[k,\ell]&=\sum_{c=1}^{K}\lambda_c[k,\ell]\,g_{c,m}[k],
\end{aligned}\tag{8-14}$$

$$J_{\mathrm{FastMNMF}}=\sum_{k,\ell,m}\left(\frac{|\tilde x_m[k,\ell]|^2}{d_m[k,\ell]}+\ln d_m[k,\ell]\right)
-2T\sum_{k=0}^{F-1}\ln\lvert\det\mathbf Q[k]\rvert.\tag{8-15}$$

![Figure 152: FastMNMF shared joint congruence diagonalization and compute scaling versus array size](../figures_en/fig152_fastmnmf_joint_diag.png)

Panel (a) of Figure 152 shows shared $\mathbf Q[k]$ compressing dense spatial matrices into diagonal vectors $\vec g_c[k]$. Panel (b) compares 3-source compute across array sizes, delivering a $25\times$ speedup at $8$ mics and $54\times$ at $16$ mics.

For **overdetermined mixtures ($M>K$)**, truncating channels with PCA can discard a quiet target in loud noise ([E08-23](#e08-23)). **OverIVA ([Scheibler & Ono, 2019](https://arxiv.org/html/1905.07880v2))** retains all $M$ channels by splitting $\mathbf W$ into $K\times M$ target rows $\mathbf W_{\mathrm{tar}}$ and an $M_{\mathrm{bg}}\times M$ stationary Gaussian background block $\mathbf U=[\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$ ($M_{\mathrm{bg}}=M-K$).

With empirical covariance $\mathbf C=\frac{1}{T}\sum_\ell\vec x_\ell\vec x_\ell^H$ and row partition $\mathbf C\mathbf W_{\mathrm{tar}}^H=[\mathbf C_1^\top,\mathbf C_2^\top]^\top$, Schur-complement elimination forces second-order orthogonality between targets and background:

$$\mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H=\mathbf 0
\;\Longleftrightarrow\;
\mathbf J\mathbf C_1=\mathbf C_2.\tag{8-16}$$

Another branch, **TRINICON**, skips the STFT narrowband approximation and optimizes long time-domain FIR unmixing filters directly—avoiding band permutation at the price of heavier tracking on moving talkers. Extended derivations for MNMF, FastMNMF, OverIVA, and TRINICON live in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#2-advanced-separation-overiva-fastmnmf-trinicon-and-cacgmm-perturbation) (cross-layer notation map: this chapter's source count $K$ and frame count $T$ correspond to $N$—or target count $N_{\mathrm{tar}}$, source index $n$—and $L$ in Section 2 of the handbook, while STFT indices remain $[k,\ell]$).

#### Projection Back and Scale Restoration

Per-bin blind separation leaves arbitrary complex frequency scaling on every output stream, producing severe metallic distortion if inverted directly. For determined mixtures, **projection back ([Murata et al., 2001](https://doi.org/10.1016/S0925-2312(00)00345-3))** sets $\hat{\mathbf A}[k]=\mathbf W^{-1}[k]$ and restores the physical source-image scale at reference mic $r_0$ ([E08-04](#e08-04), [E08-11](#e08-11)):

$$\tilde Y_c[k,\ell]=\hat A_{r_0,c}[k]\,Y_c[k,\ell].\tag{8-17}$$

Remember that $\sum_c\tilde Y_c=X_{r_0}$ is an algebraic identity of matrix inversion, not proof of clean separation. If mic $r_0$ sits in a deep acoustic null for speaker $c$, choose a cleaner reference channel for that speaker.

**Classical BSS cheat sheet**: Pick **AuxIVA (IP/ISS)** for determined training-free mixes, **OverIVA** when $M>K$, **ILRMA** for synchronized or harmonic talkers, and **FastMNMF** for underdetermined or heavily reverberant scenes. On $3\ \mathrm{s}$ of $8\ \mathrm{kHz}$ audio ($F=129,T=372$), two-mic AuxIVA needs only $516$ complex parameters and finishes in a few hundred milliseconds on CPU.

<a name="sec-8-4"></a>

### 8.4 GSS: Spatial Clustering from CGMM to cACGMM and Activity-Guided Separation

In reverberant dinner parties (such as CHiME-5/6) with rapid interruptions and kitchen noise, purely blind methods still suffer band swaps. **Guided Source Separation (GSS, [Boeddeker et al., CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf))** deploys Figure 209's third lock—**external speaker activity logs (schedule pins)**—to anchor cluster indices across all bins, then estimates soft masks via directional clustering for MVDR beamforming.

Start with the three-lane architecture in Figure 37, noting the vital split: **Lane 2 finds directions; Lane 3 preserves raw amplitude.**

![Figure 37: Three-lane data flow of Guided Source Separation covering activity guidance, spherical clustering, and raw-power preservation](../figures_en/fig37_gss_flow.png)

Read Figure 37 from top to bottom across its three lanes:

- **Lane 1 · External activity guidance (who speaks when)**: Diarization timestamps mark each speaker's active intervals, paired with an always-active background noise class so silent frames never corrupt speaker clusters.
- **Lane 2 · Spherical directional clustering (target and interference masks)**: Multichannel spectra (optionally WPE-dereverberated) are unit-normalized to strip loudness and retain inter-mic phase differences, then clustered by activity-gated cACGMM into soft posterior masks.
- **Lane 3 · Raw-magnitude preservation and beamforming**: Keep an **unnormalized** copy of the multichannel spectra, weight it with Lane 2's masks to build true-power SCMs, and apply loaded MVDR weights to the raw spectra for clean target extraction.

<a name="sec-8-4-1"></a>

#### 8.4.1 From CGMM to cACGMM: The Unit-Sphere Normalization Step

Why does GSS normalize every multichannel vector to unit length before clustering instead of running a Gaussian mixture directly on raw spectra? Walking up the **CGMM → cACGMM ladder** makes the reason crystal clear:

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

Now add binary speaker activity gates $a_j[\ell]\in\{0,1\}$ plus constant background gate $a_0[\ell]\equiv 1$. Whenever Male A speaks solo for even one second ($a_2[\ell]=0$), the gate pins every frequency bin to "Male A's cluster," wiping out cross-frequency permutation. Lane 3 then completes **MIMO-WPE → activity-gated cACGMM → raw-power SCM → MVDR**.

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

<a name="sec-8-4-3"></a>

#### 8.4.3 Activity-Gating Hand Check and Label-Error Counterexample

![Figure 153: Unit-sphere directional clustering in cACGMM and GSS bleeding caused by missed diarization labels](../figures_en/fig153_cacgmm_sphere_gss_error.png)

Figure 153 reveals how diarization errors propagate. Panel (a) displays real spherical clusters. Panel (b) shows that if Female B is missed from $3.0$ to $4.2\ \mathrm{s}$ ($a_B=0$), hard multiplicative gating forces her voice into Male A's slot and chops her onset. Production pipelines pad active regions by $\pm 1$–$2\ \mathrm{s}$ or add a soft prior floor.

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

Audition the five shared-gain WAV clips (lower volume first; index in the [GSS audio manifest](../codes/chapters/ch08/gss_audio/MANIFEST.json)): [Source 1](../codes/chapters/ch08/gss_audio/source_1.wav) | [Source 2](../codes/chapters/ch08/gss_audio/source_2.wav) | [2-Mic Mix](../codes/chapters/ch08/gss_audio/mixture.wav) | [Correct-Label Output](../codes/chapters/ch08/gss_audio/enhanced_correct.wav) | [Missed-Label Output](../codes/chapters/ch08/gss_audio/enhanced_missed.wav). For GPU-accelerated meeting batches, see [GPU-GSS](https://github.com/desh2608/gss).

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

Never compare decibel scores across different corpora; each benchmark isolates a distinct regime:

| Dataset | Primary Task | Construction & Key Protocol |
|---|---|---|
| **WSJ0-2mix / 3mix** | Clean, anechoic overlap sandbox | $8\ \mathrm{kHz}$ dry read speech summed directly ([Hershey et al., 2016](https://www.merl.com/publications/TR2016-003)) |
| **WHAMR!** | Noisy reverberant two-talker separation | WSJ0-2mix with real noise and three reverb tiers up to $1.0\ \mathrm{s}$ ([WHAMR! paper](https://doi.org/10.1109/ICASSP40776.2020.9053327)) |
| **LibriMix** | Scalable dry/noisy open benchmark | Built from LibriSpeech + WHAM! at $8/16\ \mathrm{kHz}$ ([LibriMix](https://arxiv.org/abs/2005.11262)) |
| **REVERB** | Far-field single-talker dereverb & ASR | Three simulated $T_{60}$ tiers plus real $1/2/8$-mic meeting rooms |
| **CHiME-5 / 6** | Real multi-mic dinner-party ASR | Six $4$-mic arrays in homes; CHiME-6 aligns clocks and drops ([official site](https://www.chimechallenge.org/challenges/chime5/overview)) |
| **LibriCSS** | Continuous meeting separation & ASR | $7$-mic circular array, $10\ \mathrm{h}$ playback across `0S/0L/10%–40%` overlap ([paper](https://doi.org/10.1109/ICASSP40776.2020.9053426)) |

<a name="sec-8-6"></a>

### 8.6 Deep Speech Separation, PIT, and Continuous Speech Separation (CSS)

Single-microphone ($M=1$) and dense-overlap scenes exceed the degrees of freedom of linear spatial filters and require deep neural priors. This section covers time-frequency mask ceilings, **PIT / uPIT** for supervised slot ambiguity, the two modern industrial workhorses (**Conv-TasNet** and **TF-GridNet**), and **Continuous Speech Separation (CSS)** with dual consistency projections.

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

#### Two Industrial Neural Workhorses: Time-Domain Conv-TasNet vs. Multichannel TF-GridNet

Rather than memorizing dozens of acronyms, master the **two flagship architectures** that define modern speech separation: time-domain **Conv-TasNet** and multichannel time-frequency **TF-GridNet**.

![Figure 211: Modern neural speech separation workhorses contrasting time-domain Conv-TasNet against multichannel time-frequency TF-GridNet](../figures_en/fig211_neural_separation_architectures.png)

Walk through both architectures side by side using Figure 211:

**1. Time-Domain Workhorse · Conv-TasNet (Figure 211(a), [Luo & Mesgarani, 2019](https://doi.org/10.1109/TASLP.2019.2915167))**

Conv-TasNet replaces fixed long STFT windows with a learned short 1-D latent encoder-decoder:

$$\vec h=E_\theta(\vec x),\qquad
\hat{\vec s}_c=D_\theta(\vec m_c\odot\vec h).\tag{8-29}$$

- **1-D Encoder ($2\ \mathrm{ms}$ window)**: A $16$–$32$-sample 1-D convolution maps waveforms straight into a nonnegative latent basis, sidestepping STFT phase limits and cutting algorithmic latency to $2\ \mathrm{ms}$.
- **Dilated 1-D TCN Separator**: Stacks depthwise-separable convolutions with exponentially growing dilations ($1,2,4,8,\dots$) to achieve multi-second receptive fields at low parameter count, outputting $K$ masks $\vec m_c$.
- **Elementwise Masking + 1-D Transposed-Conv Decoder**: Reconstructs waveforms directly and trains end-to-end with uPIT and negative SI-SDR.
- **Strengths and limits**: Fast and ultra-low-latency on clean close-talk mixtures (use causal layer norm `cLN` for streaming). Lacking an explicit frequency axis, it degrades faster in heavy far-field reverberation and multichannel phase fusion (later extended by DPRNN, SepFormer, and MossFormer2).

**2. Multichannel Reverberant Workhorse · TF-GridNet (Figure 211(b), [Wang et al., 2023](https://doi.org/10.1109/TASLP.2023.3304482))**

In far-field meeting rooms, the STFT grid is a huge asset: harmonics line up cleanly, reverberation decays per subband, and inter-mic phase sits directly in complex spectra. TF-GridNet stacks $B$ **three-stage alternating blocks** over the STFT grid:

- **Input**: Concatenates real and imaginary STFT components from all $M$ mics into $2M$ channels, ingesting full spatial phase without hand-picking mic pairs.
- **Stage 1 (Intra-frame full-band BiLSTM)**: Scans across frequency on every frame, linking fundamentals, harmonics, and spatial phase to prevent band permutation.
- **Stage 2 (Subband temporal BiLSTM)**: Scans across time at each bin, tracking long speech trajectories and suppressing subband reverberation tails.
- **Stage 3 (Cross-frame self-attention)**: Compresses global frame summaries for cross-frame attention, anchoring speaker identity across an utterance via solo segments.
- **Output**: Predicts $K$ complex target spectra at the reference mic for iSTFT, or feeds analytic MVDR in MISO-BF-MISO pipelines. Streaming deployments make time scans and attention causal (see TF-Locoformer and Online SpatialNet).

| Selection Criterion | Time-Domain (Conv-TasNet Family) | Multichannel TF Grid (TF-GridNet Family) |
|---|---|---|
| Algorithmic latency | Ultra-low ($2$–$4\ \mathrm{ms}$ short window) | Bounded by STFT window/hop ($16$–$32\ \mathrm{ms}$ window, $4$–$16\ \mathrm{ms}$ hop) |
| Far-field reverb & array phase | No explicit frequency axis; drops in heavy reverb | Matches harmonics, reverb decay, and array phase; far-field leader |
| Compute scaling | Short stride creates long sequences (eased by dual-path/SSM) | Scales linearly with bins $F$; edge models use Mel subband compression |

Estimate streaming narrowband/cross-band backbone compute via Eq. (8-30), with frame rate $R=f_s/H$, $B$ blocks, $F$ bands, and $K_{\mathrm{proj}}$ projections of size $D\times D$ per block ([E08-26](#e08-26); Mel-subband benchmarks in [Yang et al., Interspeech 2025](https://www.isca-archive.org/interspeech_2025/yang25k_interspeech.pdf)):

$$\mathrm{MAC/s}=R\cdot B\cdot F\cdot K_{\mathrm{proj}}D^2,\qquad R=\frac{f_s}{H}.\tag{8-30}$$

Recursive peeling (OR-PIT, RSAN) handles variable talker counts but accumulates latency and residual error sequentially. Production meeting front-ends instead prefer fixed-slot **Continuous Speech Separation (CSS)** below.

#### Continuous Speech Separation (CSS): Sliding Windows and Polarity/Gain Calibration

Real meetings run for hours with $0$, $1$, or $2$ active talkers at any moment. **Continuous Speech Separation (CSS, [LibriCSS paper §2](https://arxiv.org/abs/2001.11482))** converts a short-clip separator into a streaming front-end, routing long audio into $2$ (or $3$) overlap-free tracks with at most one active speaker per track at a time (Figure 103).

![Figure 103: Sliding-window processing and overlap slot stitching in Continuous Speech Separation (CSS)](../figures_en/fig103_css_window_stitching.png)

Figure 103 summarizes four CSS deployment rules. First, split each window into left history, center output, and right lookahead, keeping only the clean center. Second, run **overlap correlation matching** to prevent A/B slot flips across chunks. Third, calibrate polarity and gain before **complementary cross-fading**. Fourth, add a **single-talker bypass gate** so quiet word-final `/s/` fricatives do not leak into the secondary slot ([E08-26](#e08-26)).

Given zero-mean overlap vectors $\vec u_i$ (previous chunk slot $i$) and $\vec v_j$ (current chunk slot $j$), pick the permutation $\hat\pi$ maximizing absolute normalized correlation:

$$\begin{aligned}
C_{ij}&=\frac{|\vec u_i^\top\vec v_j|}{\|\vec u_i\|_2\|\vec v_j\|_2},\\
\hat\pi&=\arg\max_{\pi\in\mathcal S_K}\frac{1}{K}\sum_{i=1}^{K}C_{i,\pi(i)}.
\end{aligned}\tag{8-31}$$

**Always calibrate polarity and gain right after matching slots!** Because SI-SDR ignores sign flips, matched chunks can still arrive with opposite polarity and trigger G07 Clip 5's audible clicks or zero-crossing dropouts during cross-fading. Remove DC first, fit scalar $g_c$ between previous overlap $\vec p_c$ and matched current overlap $\vec c_{\hat\pi(c)}$, then apply normalized overlap-add ([E08-16](#e08-16), [E08-24](#e08-24)):

$$g_c=\frac{\vec c_{\hat\pi(c)}^\top\vec p_c}{\|\vec c_{\hat\pi(c)}\|_2^2},\qquad
\vec c_c^{\mathrm{cal}}=g_c\,\vec c_{\hat\pi(c)},\tag{8-32}$$

$$\hat s_c[n]=\frac{\sum_b w_b[n]\,y_{bc}[n]}{\sum_b w_b[n]}\qquad\Bigl(\sum_b w_b[n]>0\Bigr).\tag{8-33}$$

![Figure 38: Overlap correlation matching recovering continuous envelopes across swapped CSS chunks](../figures_en/fig38_css_overlap.png)

![Figure 71: Polarity and gain jump correction and relative error comparison after CSS slot alignment](../figures_en/fig71_css_polarity_gain.png)

Figures 38 and 71 verify both failure modes directly. Naive stitching drops SI-SDR from $+20.00\ \mathrm{dB}$ to $-3.34\ \mathrm{dB}$ in Figure 38, whereas overlap matching restores it cleanly. In Figure 71, a $-2\times$ sign jump drives uncalibrated envelope $1-3r$ straight through zero at $r=1/3$; scalar calibration Eq. (8-32) drives error in both windows to zero.

When feeding CSS tracks into multi-stream ASR, score anonymous streams with **`ORC-WER`**, diarized tracks with **`cpWER` / `tcpWER`**, and enrolled speaker identities with **`sa-WER`** (definitions in [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5); meeting pipelines in [Chapter 15 §15.7](15_target-extraction-diarization.md#sec-15-7)).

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

Our [speech separation teaching core](../codes/chapters/ch08/core/separation.py) and [streaming metrics module](../codes/chapters/ch08/core/separation_metrics_streaming.py) implement SI-SDR, CI-SDR, PIT, masked SCM, two-mic MVDR fallback, activity gating, and single-talker bypass in pure NumPy. Four deployment rules prevent subtle bugs: (1) apply projection back to raw BSS outputs; (2) build GSS SCMs on unnormalized `X_wpe`; (3) calibrate polarity and gain with single-talker bypass in CSS; and (4) place nonlinear enhancement after spatial filtering.

The [AuxIVA reference script](../codes/chapters/ch08/examples/reproduce_auxiva_reference.py) runs `ssspy` (30 IP passes + projection back) on two contrasting two-mic instantaneous mixtures, verifying §8.3's identifiability boundary directly:

| Two-Mic Instantaneous Mixture | Input SI-SDR ($\mathrm{dB}$) | Output SI-SDR ($\mathrm{dB}$) | Mean SI-SDRi | Projection-Back RMS Ratio |
|---|---:|---:|---:|---|
| Independent Gaussian carriers + distinct envelopes ($8\ \mathrm{kHz}$) | $0.90,\ -0.94$ | $37.70,\ 36.80$ | **`+37.27 dB`** | $0.999,\ 0.999$ (exact scale restored) |
| Deterministic stationary dual harmonics ($16\ \mathrm{kHz}$) | $6.02,\ -6.02$ | $2.38,\ -2.10$ | `+0.14 dB` | $0.536,\ 1.674$ (synchronous envelopes fail) |

Reproduce chapter experiments with `.venv/bin/python -m codes.chapters.ch08.chapter08_experiments`. Library API audits and licenses live in the [Separation Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#bss) and the [upstream source lockfile](../codes/chapters/ch00/SOURCES.lock.json).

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

> **End-of-Chapter Handoff**: This chapter disentangled simultaneous overlapping talkers through non-Gaussian spires, four cross-frequency permutation locks, spherical cACGMM clustering, and neural separation with CSS stitching. Those models mostly assume talkers remain stationary over an analysis window; in real rooms, people pace, pause, and trigger false wall reflections. [Chapter 9: Source Tracking](09_source-tracking.md) next builds the book's canonical Kalman and particle filtering foundation to turn jittery single-frame snapshots into continuous multi-target tracks.

---

> 📄 Chapter Info: 14 figures (plus cross-reference to Fig. 22) | [Home](00_overview.md)
