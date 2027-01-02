🌐 [简体中文](../chapters/07_wpe-dereverberation.md) ｜ **English**

> Chapter 7 · [Overview](00_overview.md) | Previous: [Chapter 6](06_aec.md) | Next: [Chapter 8](08_speech-separation.md)

---

## 7. Dereverberation (WPE)

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should spend one minute listening to Group G06 below, then read `§7.1→§7.5` straight through and work the 2-frame tug-of-war by hand (skip `[★★ Advanced]` RLS-WPE, MINT/CR, and WPD on a first pass). **Engineers comfortable with STFTs and adaptive filters** can jump straight to [§7.2](#sec-7-2) (inverse-variance weighting and IRLS), [§7.4](#sec-7-4) (causal online RLS-WPE and silence anti-windup), [§7.5](#sec-7-5) (`nara_wpe` axis layout and lag probes), and [§7.6](#sec-7-6) (cascade ordering and DNN-WPE).
> - **Three time budgets**: Skim **40 min** (listen to G06 + core $\Delta$, $1/\sigma^2$, and Figure 208 trade-offs) | Deep read **2 h** (complete offline/online derivations and worked examples) | Hands-on **4 h** (run `wpe-lab`, `toy08`, `nara_wpe`, and all 21 exercises).
> - **Cross-chapter handoff**: Picking up the echo-cleared far-field capture from [Chapter 6](06_aec.md), this chapter strips late room reverberation blindly using delayed linear prediction without any dry reference. Once single-talker tails are cleaned, [Chapter 8](08_speech-separation.md) tackles overlapping multi-talker speech separation in the cocktail-party problem.

Take a call in a tiled bathroom or an empty conference room. Every word trails a hollow, muffled tail as sound bounces off the walls—**late reverberation**. Unlike acoustic echo cancellation (AEC) in [Chapter 6](06_aec.md), far-field dereverberation has no dry loudspeaker reference. It must infer the room tail from past microphone frames alone while protecting direct speech.

By the end of this chapter, you will hear the real difference between reverberant smearing and over-dereverberated hollowness. You will master WPE's two core ideas—**prediction delay $\Delta$** and **inverse-variance weighting $1/\sigma^2_{k,\ell}$**—and verify by hand why ordinary least squares misfires by $10\times$ on a two-frame tug-of-war. You will also build mono/multichannel offline WPE, causal online recursion, `nara_wpe` pipelines, and neural dereverberation trade-offs.

| Reading Track | Sections | Learning Goal for This Pass |
|---|---|---|
| **Track 1 · Core Backbone (Read Straight Through)** | `§7.1` → `§7.2` → `§7.3` → `§7.4` (block-online & 3-frame hand check) → `§7.5` → `§7.6` (cascade order, neural dereverberation paradigms & mismatch bounds) → `§7.7` → `§7.8` → `§7.9` | Build intuition for prediction delay and inverse-variance weights, run mono/MIMO WPE and `nara_wpe`, and master neural dereverberation trade-offs and parameter conversion |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§7.4` (complex RLS-WPE & silence protection), `§7.6` (MINT/CR routes, distributed emission alignment, joint convolutional beamformer WPD) | Study silence pop prevention, exact-inverse noise blowup, wide-aperture delay alignment, and WPD Schur-complement equivalence |

> **Listen first, then break it yourself**: Start with the five real conference-room clinic clips in §7.1 (Group G06). Next, open the zero-install [Blind Dereverberation (WPE) Interactive Lab](../assets/readme/lab/wpe-lab.html?lang=en) to drag $\Delta$ and $K$, then run [Micro-Toy toy08 (WPE IRLS and Prediction Delay)](../micro_toys/toy08_wpe_irls_guard.py) to trigger classic faults. Derivations need only complex inner products and Wirtinger calculus from [Chapter 0](00_math-foundations.md). Pure-NumPy code lives in the [Chapter 7 code directory](../codes/chapters/ch07/), open-source walkthroughs live in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe), and extended matrix proofs live in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#1-advanced-dereverberation-mint-cross-relation-and-online-rls-wpe).

<a name="sec-7-1"></a>

### 7.1 Problem Formulation, Model, and Intuition Examples

#### Hear Reverberation and the Cost of a Small Prediction Delay

In a bare meeting room, dense reflections arriving more than $50\ \mathrm{ms}$ after direct sound spill into the next syllable and blur consonants. Inside an anechoic chamber, speech sounds unnaturally flat because beneficial **early reflections** within $30$–$50\ \mathrm{ms}$ are missing. Typical room reverberation times $T_{60}$ span hundreds of milliseconds—far longer than one STFT frame. Single-frame beamforming in [Chapter 5](05_beamforming.md) cannot cancel delayed echoes arriving from the talker's own direction, so front-ends strip temporal tails before spatial steering.

Before reading any equations, listen to the **Real Conference-Room Reverberation Clinic (Group G06)**. These five clips convolve real female speech with a real REVERB 2014 (OpenSLR SLR28) large-room 8-mic RIR ($T_{60}=0.746\ \mathrm{s}$, $16\ \mathrm{kHz}$, $3.6\ \mathrm{s}$, shared clipping-free gain). Higher Scale-Invariant Signal-to-Distortion Ratio (SI-SDR, defined in [Chapter 8 §8.5](08_speech-separation.md#sec-8-5)) indicates less tail and distortion:

- [Dry Speech Reference: Anechoic Original (Crisp Articulation)](../assets/real_audio_clinic/audio/g06_dry_ref.wav)
- [Real Large-Room 1-Mic Reverb: $T_{60}=0.746\ \mathrm{s}$, measured SI-SDR `−17.14 dB`](../assets/real_audio_clinic/audio/g06_reverb_1mic.wav)
- [Single-Mic Offline WPE: $\Delta=3$ frames / $24\ \mathrm{ms}$, measured SI-SDR `−16.00 dB`, `+1.14 dB` gain](../assets/real_audio_clinic/audio/g06_wpe_1mic.wav)
- [4-Mic MIMO-WPE: $\Delta=3$ frames / $24\ \mathrm{ms}$, measured SI-SDR `−12.67 dB`, `+4.47 dB` gain](../assets/real_audio_clinic/audio/g06_wpe_4mic_mimo.wav)
- [Too-Small Delay Counterexample: $\Delta=1$ frame / $8\ \mathrm{ms}$, measured SI-SDR `−18.62 dB`, hollow vowels](../assets/real_audio_clinic/audio/g06_wpe_delta1_damage.wav)

> **Why are both reverberant and dereverberated SI-SDR values negative?** A real room RIR adds dense early reflections and phase coloration. Under single-scalar alignment against dry speech, out-of-phase early reflections count as error. Focus on matched relative gains (`+1.14 dB` mono, `+4.47 dB` 4-mic) and cleaner pauses. Shrinking $\Delta$ to $1$ frame drops SI-SDR to `-18.62 dB` and immediately hollows out the vowels.

After listening, open the [Blind Dereverberation (WPE) Interactive Lab](../assets/readme/lab/wpe-lab.html?lang=en). Toggle between *Recommended*, *Δ=0 Eats Direct Vowels*, and *Oversized Δ Misses Early Tail* to feel the parameter boundaries interactively.

<a id="fig-149"></a>![Figure 149: Three-zone RIR split mapped to WPE prediction delay and tap layout](../figures_en/fig149_rir_wpe_delay_taps.png)

Figure 149 anchors that listening contrast on the time axis. Panel (a) separates direct sound (dark green), the early-reflection prediction-delay window $\Delta$ (amber), and dense late reverberation targeted by WPE (blue, $T_{60}=0.65\ \mathrm{s}$). Panel (b) follows a **past-on-left, present-on-right** causal STFT timeline: current frame $\ell$ sits at the far right, $\Delta-1=3$ frames in the middle form the guard gap, and $K=20$ predictor taps start leftward at first tap $\ell-4$. The red box warns that shrinking $\Delta$ to $1$ frame pushes taps into the vowel autocorrelation zone and cancels direct speech.

#### Minimal Terminology and Unified Notation

Following the bookwide `N1–N10` symbol charter, STFT complex spectra use **`[k,\ell]`** (discrete bin $k\in\{0,\dots,F-1\}$ first, frame index $\ell$ second). Prediction frame lags use **$\tau$**. Early-speech time-varying spectral variance follows Rule N4 as **$\sigma^2_{k,\ell}$** (shortened to $\sigma_\ell^2$ at a fixed bin), freeing $\lambda$ for wavelength. Note that `nara_wpe`, the advanced deep-dive handbook, and parts of the early WPE literature and figures (Figures 23, 99, and 100) write this same time-varying spectral variance as $\lambda_{k,\ell}$ (shortened to $\lambda_\ell$ or $\lambda$); the two notations are completely equivalent.

| Symbol or Term | Meaning in This Chapter |
|---|---|
| $X[k,\ell],E[k,\ell]$ | Observed reverberant spectrum and residual spectrum (early-speech estimate) |
| $k,\ell,\tau$ | Discrete STFT frequency bin, frame index, and prediction lag ($\tau=\Delta,\dots,\Delta+K-1$) |
| $\Delta,K$ | Prediction delay (also called guard delay, in frames) and prediction order (tap count) |
| $\sigma^2_{k,\ell},\sigma^2_{\min}$ | Time-varying early-speech power variance (Rule N4; single-bin shorthand $\sigma_\ell^2$, equivalent to $\lambda_{k,\ell}$ in `nara_wpe` and early literature) and power floor |
| $G[k,\tau],\vec g,\mathbf G$ | Linear prediction filter weights ($K\times 1$ mono, $MK\times M$ multichannel) |
| $\mathbf R,\vec r,\mathbf P,\vec q_\ell$ | Inverse-variance-weighted correlation statistics and $D=MK$-dimensional lag-major history vector |
| $\alpha,\mathbf\Psi_\ell,\varepsilon,\alpha_{\mathrm{dl}}$ | Online forgetting factor, RLS inverse correlation matrix, absolute loading, and relative loading (Rule N6) |

Coming from Chapter 6 (AEC), keep three shifts in mind: $X[k,\ell]$ is a blind reverberant mic spectrum, time-varying variance is $\sigma^2_{k,\ell}$, and the RLS inverse matrix is $\mathbf\Psi_\ell$. `nara_wpe`, the advanced handbook, and Figures 23, 99, and 100 keep literature frame index $t$ and variance $\lambda_{k,\ell}$ ($\lambda_\ell$ or $\lambda$), mapping one-to-one onto $\ell$ and $\sigma^2_{k,\ell}$.

#### Four Dereverberation Routes and Selection Map

| Route | Representative Methods | Core Mechanism & Engineering Role | Main Failure Boundaries |
|---|---|---|---|
| Delayed linear prediction | Offline / online WPE | Coherent cross-frame STFT tail subtraction; top far-field ASR front-end | Short wake words, heavy additive noise, or oversized $K$ |
| Spatial beamforming | MVDR, GEV ([Chapter 5](05_beamforming.md)) | Spatial selectivity cuts diffuse reflections; cascaded after WPE | Heavy reverb blurs direct cues; small channel counts |
| Neural dereverberation | DNN-WPE, TF-GridNet, diffusion/flow | Learned variance priors or direct spectral/waveform mapping (see §7.6) | Per-channel nonlinearities break phase; generative models risk hallucination |
| Exact inverse & cepstrum | MINT, CR, cepstral liftering | Multichannel coprime polynomial inverse or log-spectrum separation (see §7.6) | Head motion mismatch; near-common-zero noise blowup |

The REVERB 2014 Challenge ([Kinoshita et al., 2016](https://doi.org/10.1186/s13634-016-0306-6)) confirmed that multichannel dereverberation followed by spatial beamforming is the workhorse architecture for lowering far-field WER. Always align channel counts, lookahead latency, and ASR backends before comparing published numbers.

#### Intuition for Prediction Delay $\Delta$ and the Delayed Prediction Model

Start with WPE's first core gate—**prediction delay $\Delta$**—in plain terms. When you hold a steady vowel like "ahhh," your vocal folds repeat nearly the same vibration every few milliseconds, so two frames $8\ \mathrm{ms}$ apart look almost identical. If you set $\Delta=1$, the predictor subtracts the previous frame's "ahhh" from the current frame and wipes out your own direct voice! Skipping $\Delta-1$ adjacent frames (typically $24$–$32\ \mathrm{ms}$) clears short-time vowel correlation, preserves early reflections, and targets only late tails.

Fixing a single bin $k$ and dropping index $k$, the single-channel delayed linear prediction model reads:

$$\begin{aligned}
X[\ell]&=E[\ell]+\hat r[\ell],\\
\hat r[\ell]&=\sum_{\tau=\Delta}^{\Delta+K-1}
G^*[\tau]\,X[\ell-\tau].
\end{aligned}\tag{7-1}$$

In Eq. (7-1), $X[\ell]$ is the reverberant spectrum, $E[\ell]=X[\ell]-\hat r[\ell]$ is the early-speech residual, and $G[\tau]$ is the complex tap at lag $\tau$. Conjugating $G^*[\tau]$ yields the inner product $\vec g^H\vec x_\ell$, matching beamforming notation $\vec w^H\vec x$ from Chapter 5.

Beginners often ask: **past frames $X[\ell-\tau]$ already contain reverberation, so does subtracting them double-count echoes?** Check an ideal exponential echo with decay $|a|<1$: $X[\ell]=s[\ell]+aX[\ell-1]$. Unrolling $\Delta$ steps gives

$$X[\ell]=s[\ell]+a s[\ell-1]+\dots+a^{\Delta-1}s[\ell-\Delta+1]+a^\Delta X[\ell-\Delta].$$

The entire infinite tail beyond lag $\Delta$ sits neatly inside the single historical frame $X[\ell-\Delta]$. Subtracting $a^\Delta X[\ell-\Delta]$ strips all late tails in one shot while leaving direct sound and the first $\Delta-1$ early reflections untouched.

Keep one causality rule straight as well. Although Eq. (7-1) reads only past frames $X[\ell-\tau]$, **offline batch WPE is non-causal** because it pools statistics across the full utterance (including future frames) to estimate $\vec g$ and $\sigma^2$. True causality requires recursive frame-by-frame updates (§7.4).

Why do room acoustics and ASR draw the early-to-late boundary near $50\ \mathrm{ms}$? First, the **Haas precedence effect** fuses early reflections within $30$–$50\ \mathrm{ms}$ into the direct arrival to boost loudness. Second, clarity index $C_{50}$ and Schroeder's diffuse-field **Modulation Transfer Function (MTF)** quantify envelope smearing. For typical speech modulation $f_{\mathrm{mod}}\approx 4\ \mathrm{Hz}$ and decay rate $\gamma=6\ln 10/T_{60}\approx 13.82/T_{60}$, the noiseless MTF is ([delayed-prediction overview §3](https://ntt-review.jp/archive/ntttechnical.php?contents=ntr201107ra3.html)):

$$\begin{aligned}
C_{50}&=10\log_{10}\frac{\int_0^{0.05}h^2(t)\,\mathrm{d}t}
  {\int_{0.05}^{\infty}h^2(t)\,\mathrm{d}t}\quad(\mathrm{dB}),\\
m(f_{\mathrm{mod}})
&=\left[1+\left(\frac{2\pi f_{\mathrm{mod}}T_{60}}
  {6\ln 10}\right)^2\right]^{-1/2}.
\end{aligned}\tag{7-2}$$

Plugging in $f_{\mathrm{mod}}=4\ \mathrm{Hz}$ makes the blur vivid. In a $T_{60}=0.6\ \mathrm{s}$ conference room, $m(4\ \mathrm{Hz})\approx 0.68$. In a $T_{60}=1.5\ \mathrm{s}$ hall, it collapses to $\approx 0.34$, flattening more than half the syllabic modulation depth.

#### Worked Example 7-1: Single-Step Delayed Prediction and Conjugation ($K=2,\ \Delta=2$)

Take $K=2$ and $\Delta=2$ (reading $\ell-2,\ell-3$ and skipping $\ell-1$). Given history $X[\ell-2]=0.8+0.1\mathrm{j}$ and $X[\ell-3]=0.5-0.2\mathrm{j}$, taps $G[2]=0.5+0.1\mathrm{j}$ and $G[3]=0.3-0.05\mathrm{j}$, and current frame $X[\ell]=0.9+0.4\mathrm{j}$, conjugate the taps to $G^*[2]=0.5-0.1\mathrm{j}$ and $G^*[3]=0.3+0.05\mathrm{j}$ and substitute into Eq. (7-1):

$$\begin{aligned}
\hat r[\ell]&=(0.5-0.1\mathrm{j})(0.8+0.1\mathrm{j})+(0.3+0.05\mathrm{j})(0.5-0.2\mathrm{j})\\
&=(0.41-0.03\mathrm{j})+(0.16-0.035\mathrm{j})=0.57-0.065\mathrm{j},\\
E[\ell]&=X[\ell]-\hat r[\ell]=0.33+0.465\mathrm{j}.
\end{aligned}$$

Single-frame magnitude drops from $0.985$ to $0.570$ (a $4.75\ \mathrm{dB}$ reduction). Raising $\Delta$ to $3$ keeps the parameter count unchanged and simply shifts the history window back to $\ell-3,\ell-4$. Omitting conjugation flips the imaginary sign and corrupts the residual (see [E07-02](#e07-02)).

![Figure 23: Frame indexing and analysis-window support in WPE](../figures_en/fig23_wpe_frames.png)

Figure 23 (where axis $t$ matches text index $\ell$) compares discrete frame indices with physical window support. Panel (a) shows $\Delta=3,K=5$ skipping two frames and reading $\ell-3$ through $\ell-7$. Panel (b) highlights a crucial detail: with a $32\ \mathrm{ms}$ window and $8\ \mathrm{ms}$ hop, $\Delta=3$ still leaves $8\ \mathrm{ms}$ of time-domain sample overlap.

<a name="sec-7-2"></a>

### 7.2 Offline WPE: Inverse-Variance Weighting and Alternating Optimization

#### Crossing the Second Gate: Why Multiply by $1/\sigma^2_{k,\ell}$?

After prediction delay $\Delta$, we reach WPE's second—and sharpest—core insight: **why not fit the reverberation filter with plain ordinary least squares (OLS) instead of weighting every frame by $1/\sigma^2_{k,\ell}$?**

Before writing a likelihood, run a dramatic **two-frame tug-of-war (Worked Example 7-2)**. Suppose the true room decay tap is $g_{\mathrm{true}}=0.5$, and both frames feed the exact same historical regressor $u_1=u_2=1.0$ into the predictor (true tail $g_{\mathrm{true}}u=0.5$):

- **Frame 1 (clean pause tail)**: The talker pauses, so direct speech is $s_1=0.0$ and the microphone hears pure reverberation $X_1=0.5$. Its speech variance is tiny: $\sigma_1^2=0.01$.
- **Frame 2 (loud stressed vowel)**: The talker shouts a strong vowel $s_2=9.5$ atop the $0.5$ tail, pushing the observation to $X_2=10.0$. Its speech variance is huge: $\sigma_2^2=100$.

Now let **unweighted OLS** and **inverse-variance WPE** estimate $\hat g$ side by side:

1. **Unweighted OLS (equal weights $w_1=w_2=1$)**: The giant vowel overwhelms the seesaw—

    $$\hat g_{\mathrm{OLS}}
    =\frac{u_1 X_1 + u_2 X_2}{u_1^2 + u_2^2}
    =\frac{1\times 0.5 + 1\times 10.0}{1^2 + 1^2}
    =\frac{10.5}{2}=\mathbf{5.25}.$$

    The true tap is $0.5$, yet OLS explodes by **$10.5\times$** to $5.25$! Subtracting it slashes frame 2's $9.5$ vowel in half to $10.0 - 5.25 = 4.75$ and injects a massive $-4.75$ phantom echo into frame 1's pause!

2. **Inverse-variance WPE (weights $w_\ell=1/\sigma_\ell^2$)**: The pause tail gets weight $w_1=1/0.01=100$, while the loud vowel shrinks to $w_2=1/100=0.01$—a **$10\,000\times$ weight flip**:

    $$\hat g_{\mathrm{WPE}}
    =\frac{w_1 u_1 X_1 + w_2 u_2 X_2}{w_1 u_1^2 + w_2 u_2^2}
    =\frac{100\times 0.5 + 0.01\times 10.0}{100 + 0.01}
    =\frac{50.10}{100.01}\approx\mathbf{0.5009}.$$

    In one step, WPE locks onto **`0.5009`** (just **$0.19\%$** off the true $0.5000$). Frame 2's vowel survives virtually intact ($9.4991$), while frame 1's tail drops cleanly to $-0.0009$.

![Figure 206: Two-frame tug-of-war contrasting unweighted OLS hijacked by a vowel against WPE inverse-variance weighting](../figures_en/fig206_wpe_ols_vs_irls_seesaw.png)

Figure 206 visualizes this mechanism across three panels. In panel (a), equal-weight OLS tips under the loud vowel to $\hat g=5.25$. In panel (b), dividing by $\sigma^2_{k,\ell}$ hands control back to the quiet tail frame. Panel (c) captures the $10\,000\times$ weight flip in bar form. In short, **$1/\sigma^2_{k,\ell}$ acts as an automatic stethoscope: it tunes out loud vowels to protect direct speech, then listens closely during pauses to lock onto the room decay.**

#### From Probabilistic Model to Weighted Normal Equations

Now fix one frequency bin $k$ (dropping subscript $k$) and turn this "static room filter + time-varying speech variance" principle into a maximum-likelihood derivation ([Nakatani et al., 2010](https://doi.org/10.1109/TASL.2010.2052251); [Kinoshita et al., 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)).

Stack the $K$ lagged spectra preceding frame $\ell$ into column vector $\vec x_\ell\in\mathbb{C}^{K\times 1}$, and stack the filter taps in matching order into $\vec g\in\mathbb{C}^{K\times 1}$:

$$\begin{aligned}
\vec x_\ell&=\begin{bmatrix}
  X[\ell-\Delta]\\
  \vdots\\
  X[\ell-\Delta-K+1]
  \end{bmatrix},\qquad
\vec g=\begin{bmatrix}
  G[\Delta]\\
  \vdots\\
  G[\Delta+K-1]
  \end{bmatrix},\\
\hat r[\ell]&=\vec g^H\vec x_\ell,\qquad
E[\ell]=X[\ell]-\hat r[\ell].
\end{aligned}\tag{7-3}$$

Model the early-speech residual $E[\ell]=a+\mathrm{j}b$ with independent parts $a,b\sim\mathcal N(0,\sigma_\ell^2/2)$. Then $\mathbb{E}[|E[\ell]|^2]=\sigma_\ell^2$ and pseudo-variance $\mathbb{E}[E[\ell]^2]=0$, yielding a phase-invariant **circularly symmetric complex Gaussian** ([Chapter 0 §0.5](00_math-foundations.md#sec-0-5)). Multiplying the two real Gaussian densities cancels the square roots and factors of $2$ cleanly:

$$p(E[\ell]\mid\sigma_\ell^2)=\frac{1}{\pi\sigma_\ell^2}
\exp\!\left(-\frac{|E[\ell]|^2}{\sigma_\ell^2}\right).
\tag{7-4}$$

DC and even-$N$ Nyquist bins are purely real. Their negative log-likelihood is exactly half of Eq. (7-4), leaving all stationary points unchanged, so code applies the same update to every one-sided bin.

Let $\mathcal V$ be the set of valid frames with all $K$ historical taps available. Multiplying conditional innovation densities via the probability chain rule yields the conditional likelihood:

$$L=\prod_{\ell\in\mathcal V}
\frac{\exp[-|E[\ell]|^2/\sigma_\ell^2]}{\pi\sigma_\ell^2}.
\tag{7-5}$$

One algebraic check prevents trivial collapse: **why does the Jacobian determinant from $X$ to $E$ equal $1$?** Test three frames with $K=1,\Delta=1$: $E[1]=X[1]$, $E[2]=X[2]-g^*X[1]$, and $E[3]=X[3]-g^*X[2]$. Whenever $\Delta\ge 1$ and the current-frame coefficient stays pinned at $1$, the linear map $\mathbf J$ is unit lower-triangular, so $\det\mathbf J=1$ and $|\det\mathbf J|^2=1$. Setting $\Delta=0$ without a Jacobian barrier lets $g_0^*=1$ erase direct speech completely.

Taking $-\ln L$ of Eq. (7-5) and dropping the constant $|\mathcal V|\ln\pi$ gives the offline WPE joint objective:

$$\mathcal J(\vec g,\sigma^2)
=\sum_{\ell\in\mathcal V}\frac{|E[\ell]|^2}{\sigma_\ell^2}
+\sum_{\ell\in\mathcal V}\ln\sigma_\ell^2.
\tag{7-6}$$

Because $\vec g$ and $\sigma_\ell^2$ couple through division in Eq. (7-6), WPE solves the objective by **alternating coordinate minimization (IRLS)** in two closed-form steps.

**Step 1: Fix positive variances $\sigma_\ell^2>0$ and solve weighted least squares for $\vec g$.** Holding $\sigma_\ell^2$ constant turns $\sum\ln\sigma_\ell^2$ into a constant:

$$\begin{aligned}
J(\vec g)&=\sum_{\ell\in\mathcal V}
\frac{|X[\ell]-\vec g^H\vec x_\ell|^2}{\sigma_\ell^2},\\
\hat{\vec g}&=\arg\min_{\vec g}J(\vec g).
\end{aligned}\tag{7-7}$$

Expand $|X[\ell]-\vec g^H\vec x_\ell|^2=|X[\ell]|^2-X[\ell]\vec x_\ell^H\vec g-X^*[\ell]\vec g^H\vec x_\ell+\vec g^H\vec x_\ell\vec x_\ell^H\vec g$, divide by $\sigma_\ell^2$, and sum over $\ell\in\mathcal V$. This organizes the cost into the Hermitian quadratic form $J(\vec g)=c-\vec r^H\vec g-\vec g^H\vec r+\vec g^H\mathbf R\vec g$.

Apply Wirtinger differentiation from [Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1), holding $\vec g$ fixed while differentiating with respect to $\vec g^*$. The factor $\frac{1}{2}$ in $\frac{\partial}{\partial g^*}=\frac{1}{2}(\frac{\partial}{\partial u}+\mathrm{j}\frac{\partial}{\partial v})$ cancels the real derivative factor of $2$, giving stationarity

$$\frac{\partial J}{\partial\vec g^*}=-\vec r+\mathbf R\vec g=\vec 0.$$

This yields the $K\times K$ complex weighted normal equations and statistics:

$$\begin{aligned}
\mathbf R\vec g&=\vec r,\\
\mathbf R&=\sum_{\ell\in\mathcal V}
  \frac{\vec x_\ell\vec x_\ell^H}{\sigma_\ell^2},\qquad
\vec r=\sum_{\ell\in\mathcal V}
  \frac{\vec x_\ell X^*[\ell]}{\sigma_\ell^2}.
\end{aligned}\tag{7-8}$$

Matrix $\mathbf R$ is Hermitian positive semidefinite. To stabilize rank-deficient silence or collinear inputs, add relative diagonal loading $\alpha_{\mathrm{dl}}\ge 0$ per Rule N6. This minimizes $J(\vec g)+\varepsilon\|\vec g\|_2^2$ (see [E07-03](#e07-03), [E07-08](#e07-08)):

$$\begin{aligned}
(\mathbf R+\varepsilon\mathbf I)\vec g&=\vec r,\\
\varepsilon&=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/K.
\end{aligned}\tag{7-9}$$

All-zero bins satisfy $\operatorname{tr}(\mathbf R)=0$ and bypass directly to zero. Positive-definite systems are solved via Cholesky factorization.

**Step 2: Fix filter $\vec g$ and update each frame variance $\sigma_\ell^2$.** Letting $a_\ell=|E[\ell]|^2\ge 0$, every frame decouples into minimizing $f(\sigma^2)=a_\ell/\sigma^2+\ln\sigma^2$. Setting $f'(\sigma^2)=(\sigma^2-a_\ell)/(\sigma^2)^2=0$ yields $\hat\sigma_\ell^2=a_\ell$. To prevent $\ln\sigma^2\to-\infty$ and division by zero when $a_\ell=0$, clamp with a positive floor $\sigma_{\min}^2>0$:

$$\begin{aligned}
\hat\sigma_\ell^2&=a_\ell\quad(a_\ell>0),\\
\hat\sigma_{\mathrm{floor}}^2[\ell]
&=\max\{a_\ell,\ \sigma_{\min}^2\}.
\end{aligned}\tag{7-10}$$

From a broader sparse-prior view ([Jukić et al., *IEEE/ACM TASLP*, 2015](https://doi.org/10.1109/TASLP.2015.2438549)), minimizing $\sum_\ell |E[\ell]|^p$ uses IRLS weights $(|E[\ell]|^2+\sigma_{\min}^2)^{p/2-1}$. Setting $p=2$ recovers unweighted OLS, while letting $p\to 0$ converges smoothly to $\ln|E|^2$ with weight exponent $-1$—exact WPE weighting $1/\sigma_\ell^2$. Without loading or temporal smoothing, alternating updates never increase Eq. (7-6); adding either modifies the effective objective (see [E07-09](#e07-09)).

#### 10-Line Runnable IRLS Snippet and Micro-Toy Fault Injection

Run the two-frame tug-of-war from Worked Example 7-2 in 10 lines of pure NumPy to watch IRLS crush the OLS bias:

```python
import numpy as np

u = np.array([1.0, 1.0])              # Identical lagged regressor on both frames
y = np.array([0.5, 10.0])             # Frame 1: pure tail 0.5; Frame 2: vowel 9.5 + tail 0.5
g_ols = (u @ y) / (u @ u)             # Equal-weight OLS -> 5.25 (10.5x bias!)
sigma2 = y**2                         # Initialize variance from observed power [0.25, 100.0]
for _ in range(5):
    w = 1.0 / np.maximum(sigma2, 1e-6)
    g_wpe = np.sum(w * u * y) / np.sum(w * u * u)
    sigma2 = (y - g_wpe * u) ** 2     # 5 IRLS passes lock onto 0.5000; vowel 9.5 stays intact!
print(f"OLS={g_ols:.4f} | WPE(IRLS)={g_wpe:.4f}")
```

To inject **"disable inverse-variance weighting"** and **"shrink prediction delay to $\Delta=1$"** in your terminal, run [Micro-Toy toy08 (WPE IRLS and Prediction Delay)](../micro_toys/toy08_wpe_irls_guard.py):

```bash
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --en --verify            # Baseline: IRLS hits 0.50, Delta=4 saves vowel
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --en --break no_weighting # Fault 1: OLS explodes to 5.25, ruins vowel
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --en --break delta1       # Fault 2: Delta=1 collapses steady vowel
```

#### Figure 20: Single-Channel Offline WPE Spectrogram and Dual-Metric Check

<a id="fig-20"></a>![Figure 20: Spectrogram comparison of single-channel offline WPE dereverberation](../figures_en/fig20_wpe.png)

Figure 20 tests single-channel offline WPE on $1.4\ \mathrm{s}$, $16\ \mathrm{kHz}$ synthetic harmonic syllables under $T_{60}=0.6\ \mathrm{s}$ and $\mathrm{DRR}=6\ \mathrm{dB}$ ($512$-point window, $128$-point hop, $\Delta=6$, $K=10$, $3$ passes, $5$-frame centered variance smoothing). Compare the red dashed boxes: reverberant input (b) smears horizontal haze across pauses and trailing edges, whereas WPE output (c) restores dark gaps and trims sentence tails.

Always evaluate **pause tail suppression** and **active speech fidelity** separately. Partition frames via clean reference energy into active set $\mathcal A$ ($\ge 10\%$ of peak) and quiet set $\mathcal Q$ ($\le 1\%$ of peak), defining quiet-region energy ratio $L_Q(Y)$:

$$\begin{aligned}
Q(Y)&=\sum_{k,\ell\in\mathcal Q}|Y[k,\ell]|^2,\qquad
T(Y)=\sum_{k,\ell}|Y[k,\ell]|^2,\\
L_Q(Y)&=10\log_{10}\frac{Q(Y)}{T(Y)}.
\end{aligned}\tag{7-11}$$

Flatten active-frame spectra over $\mathcal A$ into vectors $\vec y,\vec s$, align with one global complex scalar $a$, and compute normalized mean-square error (NMSE):

$$\begin{aligned}
a&=\frac{\vec y^H\vec s}{\vec y^H\vec y},\qquad
\mathrm{NMSE}=\frac{\|a\vec y-\vec s\|_2^2}{\|\vec s\|_2^2},\\
L_{\mathrm{NMSE}}&=10\log_{10}\mathrm{NMSE}.
\end{aligned}\tag{7-12}$$

In Figure 20, $L_Q$ improves from $-17.56\ \mathrm{dB}$ to $-20.13\ \mathrm{dB}$ (absolute quiet energy drops $4.60\ \mathrm{dB}$). On strictly periodic synthetic harmonics, active-frame $L_{\mathrm{NMSE}}$ edges slightly from $-8.67\ \mathrm{dB}$ to $-7.70\ \mathrm{dB}$, exposing the single-channel ceiling. Recall Group G06 in §7.1: adding four microphones lifted real-room SI-SDR gain from `+1.14 dB` to **`+4.47 dB`**. We derive multichannel MIMO-WPE next.

<a name="sec-7-3"></a>

### 7.3 Multichannel WPE (MIMO-WPE)

#### Space-Time Tap Stacking and Matrix Normal Equations

A single microphone loses historical cues at room standing-wave nulls. Multiple microphones sample the sound field at different positions and fill in one another's blind spots. **Multiple-Input Multiple-Output WPE (MIMO-WPE / MCLP, [Yoshioka & Nakatani, 2012](https://doi.org/10.1109/TASL.2012.2210879))** predicts each channel's current frame by combining past $K$ frames across **all $M$ microphones**.

![Figure 207: MCLP multichannel delayed linear prediction showing space-time tap stacking and prediction delay blocks](../figures_en/fig207_wpe_mclp_stacking.png)

Figure 207 turns high-dimensional matrix algebra into simple building blocks (note that panel (a) labels tap length $L$, matching $K$ in the text):

- **Figure 207(a) (Space-time tap layout)**: At bin $k$, the left block holds $K$ past frames across all $M$ mics, the middle leaves prediction delay $\Delta$, and the right holds the current $M$-mic frame $\ell$.
- **Figure 207(b) (Stacking and linear subtraction)**: Flatten the left block lag-by-lag into a length-$D=MK$ vector, multiply by $M\times MK$ matrix $\mathbf G_k^H$ to predict late tails, and subtract from the current frame. **Every step stays linear and complex, preserving inter-microphone phase for downstream beamforming.**

Fix bin $k$ and drop subscript $k$. Let $G_{m',m}[\tau]$ map historical input channel $m'$ to output channel $m$ at lag $\tau$:

$$\begin{aligned}
b_{m,\tau}[\ell]&=\sum_{m'=1}^M G^*_{m',m}[\tau]\,X_{m'}[\ell-\tau],\\
\hat r_m[\ell]&=\sum_{\tau=\Delta}^{\Delta+K-1} b_{m,\tau}[\ell],\qquad
X_m[\ell]=E_m[\ell]+\hat r_m[\ell].
\end{aligned}\tag{7-13}$$

This book stacks historical vectors $\vec X_{\ell-\tau}\in\mathbb{C}^{M\times 1}$ in **lag-major order** into a $D=MK$-dimensional vector $\vec q_\ell$, solving all $M$ output columns $\mathbf G\in\mathbb{C}^{D\times M}$ together:

$$\begin{aligned}
\vec q_\ell&=\begin{bmatrix}
  \vec X_{\ell-\Delta}\\
  \vdots\\
  \vec X_{\ell-\Delta-K+1}
  \end{bmatrix},\qquad
\mathbf R=\sum_{\ell\in\mathcal V}\frac{\vec q_\ell\vec q_\ell^H}{\sigma_\ell^2},\\
\mathbf P&=\sum_{\ell\in\mathcal V}\frac{\vec q_\ell\vec X_\ell^H}{\sigma_\ell^2},\qquad
\mathbf R\mathbf G=\mathbf P,\qquad
\vec E_\ell=\vec X_\ell-\mathbf G^H\vec q_\ell.
\end{aligned}\tag{7-14}$$

Expanding the minimal two-mic, single-tap case ($M=2,K=1$) reveals cross-channel coupling at a glance:

$$\mathbf G^H\vec q_\ell
=\begin{bmatrix}G_{11}^*&G_{21}^*\\G_{12}^*&G_{22}^*\end{bmatrix}
\begin{bmatrix}X_1[\ell-\Delta]\\X_2[\ell-\Delta]\end{bmatrix}
=\begin{bmatrix}
G_{11}^*X_1[\ell-\Delta]+G_{21}^*X_2[\ell-\Delta]\\
G_{12}^*X_1[\ell-\Delta]+G_{22}^*X_2[\ell-\Delta]
\end{bmatrix}.$$

All $M$ output channels share the exact same left-hand matrix $\mathbf R\in\mathbb{C}^{MK\times MK}$. Each bin needs only **one** Cholesky factorization to solve all $M$ columns simultaneously (see [E07-08](#e07-08) and permutation check [E07-10](#e07-10)).

#### Direct Design-Matrix Solving to Avoid Squaring the Condition Number

Forming normal matrix $\mathbf R=\mathbf A^H\mathbf A$ squares the condition number: $\kappa_2(\mathbf A^H\mathbf A)=\kappa_2(\mathbf A)^2$ ([Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3) and [Card M-03](../deep-dives_en/math-toolbox.md#card-m03)). When collinear multichannel histories push $\kappa_2(\mathbf A)$ to $10^9$, squaring hits $10^{18}$ and wipes out double-precision accuracy.

Take conjugate transposes to write row residual $\vec E_\ell^H=\vec X_\ell^H-\vec q_\ell^H\mathbf G$. With weights $w_\ell=1/\sigma_\ell^2$, stack rows $\sqrt{w_\ell}\vec q_\ell^H$ into design matrix $\mathbf A\in\mathbb{C}^{T_v\times D}$ and rows $\sqrt{w_\ell}\vec X_\ell^H$ into target matrix $\mathbf B\in\mathbb{C}^{T_v\times M}$. Appending diagonal loading forms a direct least-squares problem solved by QR or SVD without squaring $\kappa_2$ (exact match to loaded Eq. (7-14); see [E07-15](#e07-15)):

$$\begin{aligned}
\mathbf A_\varepsilon&=\begin{bmatrix}
  \mathbf A\\
  \sqrt\varepsilon\,\mathbf I_D
  \end{bmatrix},\qquad
\mathbf B_\varepsilon=\begin{bmatrix}
  \mathbf B\\
  \mathbf 0
  \end{bmatrix},\qquad
\varepsilon=\alpha_{\mathrm{dl}}\|\mathbf A\|_F^2/D,\\
\hat{\mathbf G}&=\arg\min_{\mathbf G}\|\mathbf A_\varepsilon\mathbf G-\mathbf B_\varepsilon\|_F^2.
\end{aligned}\tag{7-15}$$

Watch tensor axis order when reading code. Equations write $X_m[k,\ell]$, whereas our codebase and `nara_wpe` store multichannel spectra as `(F, M, T)` to batch across frequency bins.

#### Shared Variance Model and Spatial Covariance Cancellation

Why can all $M$ channels share one scalar variance $\sigma_\ell^2$? On a compact array, one talker's envelope rises and falls together across microphones. Modeling residuals as spherical complex Gaussian $\vec E_\ell\sim\mathcal{CN}(\vec 0,\sigma_\ell^2\mathbf I_M)$ gives $\det(\sigma_\ell^2\mathbf I_M)=(\sigma_\ell^2)^M$ and $A_\ell=\|\vec E_\ell\|_2^2$, yielding the per-frame negative log-likelihood and closed-form update ([E07-06](#e07-06)):

$$\begin{aligned}
\ell_\ell(\sigma^2)&=M\ln\sigma^2+A_\ell/\sigma^2,\qquad
\ell_\ell'(\sigma^2)=M/\sigma^2-A_\ell/(\sigma^2)^2,\\
\hat\sigma_\ell^2&=A_\ell/M=\frac{1}{M}\sum_{m=1}^M|E_m[\ell]|^2\quad(A_\ell>0).
\end{aligned}\tag{7-16}$$

<a id="fig-99"></a>![Figure 99: Offline WPE alternating IRLS loop and time-varying inverse-variance weighting](../figures_en/fig99_wpe_irls_variance.png)

Figure 99 summarizes the two-step loop (using $t,f,\lambda$ for $\ell,k,\sigma^2$). Step 1 solves weighted least squares for $\mathbf G$ at fixed variance. Step 2 refreshes $\sigma_\ell^2$ via Eq. (7-16) and clamps at floor $\sigma_{\min}^2$. Panel (b) highlights the inverse-variance seesaw: loud peaks lower weights to protect direct speech, while decay tails raise weights to sharpen estimation.

Now relax the spherical model to an arbitrary static positive-definite spatial covariance $\mathbf C$, so $\vec E_\ell\sim\mathcal{CN}(\vec 0,\sigma_\ell^2\mathbf C)$. Using trace cycling and Wirtinger calculus ([Appendix C Eq. (18-8)](18_appendix-advanced-math.md#sec-18-4-1)) gives ([Drude et al., 2018, §4](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)):

$$\begin{aligned}
\mathbf 0&=(\mathbf R\mathbf G-\mathbf P)\mathbf C^{-1}
\;\Longrightarrow\; \mathbf R\mathbf G=\mathbf P,\\
\hat\sigma_\ell^2&=\frac{\vec E_\ell^H\mathbf C^{-1}\vec E_\ell}{M}.
\end{aligned}\tag{7-17}$$

**At fixed $\sigma_\ell^2$, $\mathbf C^{-1}$ cancels from the right** and leaves that pass's filter $\mathbf G$ unchanged. However, $\mathbf C$ whitens the energy entering the next variance update. Always calibrate hardware mic gains first so one overly hot channel does not dominate the spherical average.

#### Valid Frame Count, Complexity, and System Integration

Let $T_v=\max(0,T-\Delta-K+1)$ be the valid frame count and $D=MK$ the stacked dimension. Per bin and pass, forming $\mathbf R$ costs $O(T_v D^2)$ (dominant on long clips), forming $\mathbf P$ costs $O(T_v DM)$, Cholesky factorization costs $O(D^3)$ (scaling cubically in $MK$), and triangular solves cost $O(D^2 M)$.

For $M=8$, $K=10$ ($D=80$), $F=257$ bins, and `complex128`, storing $\mathbf R$ across all bins takes $25.10\ \mathrm{MiB}$. Doubling to $M=16$ multiplies memory by $4\times$ and $O(D^3)$ compute by $8\times$ (see subband budgets in §7.8). In real pipelines, cascading MIMO-WPE into masked MVDR or GEV cuts far-field WER sharply ([Drude et al., 2018](https://www.isca-archive.org/interspeech_2018/drude18_interspeech.html)).

<a name="sec-7-4"></a>

### 7.4 Causal Updates for Online WPE

#### Block-Online Versus Frame-by-Frame Causality

Batch WPE waits for an entire utterance before iterating. Live calls and streaming ASR require **block-online** or **frame-by-frame recursive** updates ([Caroselli et al., 2017](https://doi.org/10.21437/Interspeech.2017-1791); [Kinoshita et al., 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.html)). Always inspect whether an "online" paper hides block lookahead or future context frames. When audio packets drop in streaming deployments, preserve physical frame indices, bypass missing gaps, freeze statistic updates, and resume once the ring buffer refills.

#### Recursive Statistics, A Priori Output, and Three-Frame Hand Check

Introduce an exponential forgetting factor $\alpha\in(0,1)$ with effective memory $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ frames. At an $8\ \mathrm{ms}$ hop, $\alpha=0.99$ remembers roughly $0.8\ \mathrm{s}$, while $\alpha=0.995$ remembers $1.6\ \mathrm{s}$. Per-bin causal statistics update recursively (batch equivalence in [E07-11](#e07-11)):

$$\begin{aligned}
\mathbf R_\ell&=\alpha\mathbf R_{\ell-1}
  +\frac{\vec q_\ell\vec q_\ell^H}{\sigma_\ell^2},\qquad
\vec r_\ell=\alpha\vec r_{\ell-1}
  +\frac{\vec q_\ell X_\ell^*}{\sigma_\ell^2},\\
(\mathbf R_\ell+\varepsilon\mathbf I)\vec g_\ell&=\vec r_\ell.
\end{aligned}\tag{7-18}$$

To avoid leaking current-frame data into its own subtraction, causal streaming strictly emits an **a priori output using previous weights before absorbing the current frame**:

$$E_\ell^{\mathrm{prior}}=X_\ell-\vec g_{\ell-1}^H\vec q_\ell.
\tag{7-19}$$

For multiple channels, $\vec E_\ell^{\mathrm{prior}}=\vec X_\ell-\mathbf G_{\ell-1}^H\vec q_\ell$, and causal variance sets $\sigma_\ell^2=\max\{\frac{1}{M}\|\vec E_\ell^{\mathrm{prior}}\|_2^2,\ \sigma_{\min}^2\}$ (optionally smoothed causally before clamping).

**Three-frame causal hand check**: Take single-bin $K=1,\Delta=3$ and six real frames $X_{0:5}=[1,2,1,0.8,1.6,1.0]$. Valid pairs $(q_\ell,X_\ell)$ at $\ell=3,4,5$ are $(1,0.8)$, $(2,1.6)$, and $(1,1.0)$. Set $\alpha=0.5,\sigma_\ell^2=1,\varepsilon=0$, and zero startup $R_2=r_2=0$:

1. $\ell=3$: No prior tap exists, so bypass $E_3^{\mathrm{prior}}=0.8$. Update $R_3=1$ and $r_3=0.8$, giving $g_3=0.8$.
2. $\ell=4$: Emit $E_4^{\mathrm{prior}}=1.6-0.8\times 2=0$ using $g_3$. Update $R_4=4.5$ and $r_4=3.6$, giving $g_4=0.8$.
3. $\ell=5$: Emit $E_5^{\mathrm{prior}}=1.0-0.8\times 1=0.2$ using $g_4$. Update $R_5=3.25$ and $r_5=2.8$, giving $g_5\approx 0.8615$.

Frame $5$'s causal output is $0.2$ (from $g_4=0.8$), never the a posteriori value $0.1385$ recomputed with $g_5=0.8615$.

#### Complex Weighted RLS-WPE and Silence Anti-Windup [★★ Advanced]

Solving a $D\times D$ system every frame costs $O(D^3)$. With zero continuous loading ($\varepsilon=0$) and a decaying positive-definite initial $\mathbf R_0$, applying the Woodbury rank-one identity to $\mathbf\Psi_\ell=\mathbf R_\ell^{-1}$ drops per-frame cost to $O(D^2)$ (full four-step matrix proof in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#13-complex-weighted-online-rls-wpe-and-silence-windup-protection); original paper in [Drude et al., 2018](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)):

$$\begin{aligned}
\vec k_\ell&=\frac{\mathbf\Psi_{\ell-1}\vec q_\ell}
  {\alpha\sigma_\ell^2+\vec q_\ell^H\mathbf\Psi_{\ell-1}\vec q_\ell},\\
\mathbf\Psi_\ell&=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{\ell-1}
  -\vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1}\Bigr),\\
\vec g_\ell&=\vec g_{\ell-1}
  +\vec k_\ell\bigl(E_\ell^{\mathrm{prior}}\bigr)^*.
\end{aligned}\tag{7-20}$$

Read Eq. (7-20) physically: **Kalman gain $\vec k_\ell$ is an automatic speech-aware step size**. When a loud vowel strikes, large $\sigma_\ell^2$ swells the denominator and shrinks $\vec k_\ell$ to protect the filter. During quiet decay tails, tiny $\sigma_\ell^2$ widens the step to track the room quickly. For multichannel MIMO, replace $(E_\ell^{\mathrm{prior}})^*$ with row vector $(\vec E_\ell^{\mathrm{prior}})^H$ to update $\mathbf G_\ell$ at once.

![Figure 100: Causal online RLS-WPE predict-before-update loop and forgetting-factor trade-off](../figures_en/fig100_online_causal_wpe.png)

Figure 100 captures two streaming design rules (axes label frame $t$ and variance $\lambda$, matching $\ell,\sigma^2$). Panel (a) locks the zero-lookahead order: emit output from old weights, compute gain, then update weights and inverse covariance. Panel (b) charts the classic $\alpha$ trade-off—values closer to $1$ lower steady-state error but track moving talkers more slowly.

**Silence anti-windup protection**: Equation (7-20) hides two traps during long silence. First, $\vec q_\ell\approx\vec 0$ makes $\mathbf\Psi_\ell\approx\alpha^{-1}\mathbf\Psi_{\ell-1}$ blow up exponentially. At $\alpha=0.99$, just $8\ \mathrm{s}$ of silence inflates $\mathbf\Psi_\ell$ by $2.32\times 10^4$, spiking Kalman gain to $70.06$ and triggering a **`+36.80 dB` first-syllable pop** ([E07-20](#e07-20)). Second, $\sigma_\ell^2\to 0$ removes denominator damping and destabilizes taps.

Production code pairs a **causal variance floor $\sigma_{\min}^2$** with **energy-gated convex diagonal pullback**. Whenever frame energy $e_\ell=|X_\ell|^2+\|\vec q_\ell\|_2^2$ falls below threshold $\tau_e$ (typically $6$–$10\ \mathrm{dB}$ above the noise floor), freeze taps and pull $\mathbf\Psi_\ell$ smoothly toward $\delta^{-1}\mathbf I_D$:

$$\begin{aligned}
\vec g_\ell&=\vec g_{\ell-1}\quad(e_\ell<\tau_e),\\
\mathbf\Psi_\ell&=(1-\beta)\mathbf\Psi_{\ell-1}
  +\beta\delta^{-1}\mathbf I_D\quad(0\le\beta\le 1,\;e_\ell<\tau_e).
\end{aligned}\tag{7-21}$$

Enabling Eq. (7-21) caps the post-silence gain at $0.0101$ and eliminates opening-syllable pops. In chunked streaming, always persist both STFT overlap buffers and WPE history buffers across chunks to avoid repeated cold starts.

<a name="sec-7-5"></a>

### 7.5 Interfaces and Time Indexing in `nara_wpe`

#### 10-Line End-to-End Example

Paderborn University's **`nara_wpe`** is the de facto open-source reference for WPE. Its complex STFT input `Y` uses trailing axes `(..., D, T)`—watch out, because its docs use `D` for **microphone count $M$** (not $MK$), with frequency bins `F` first and frames `T` last. The 10-line script below runs offline multichannel dereverberation end to end:

```python
import numpy as np
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft

# x_mc has shape (M, N_samples), e.g., 4-mic 16 kHz reverberant audio
Y = stft(x_mc, size=512, shift=128)              # (M, T, F)
Y_ft = Y.transpose(2, 0, 1)                      # Rearrange to nara_wpe convention (F, M, T)
Z_ft = wpe(Y_ft, taps=10, delay=3, iterations=3) # Offline MIMO-WPE (uses full-utterance stats)
z_mc = istft(Z_ft.transpose(1, 2, 0), size=512, shift=128)  # Reconstruct (M, N_samples) audio
```

#### Stateful Streaming Objects and Index Probes

Offline `wpe()` still aggregates full-utterance statistics even with `iterations=1`, so it is never causal. For real-time streaming, instantiate `OnlineWPE` once at session start and call `step_frame()` on each `(F, M)` frame. Recreating the object per audio chunk traps the filter in permanent cold start.

Open-source WPE implementations—even offline and online APIs inside one library—often differ by $1$–$2$ frames in `delay` offset or channel flattening order (lag-major vs. channel-major). Never copy offline weights straight into an online state object. Before porting code, inject an integer probe $[10,20,30,40]$ with a unit single tap to verify the exact lag read (line-by-line API audits live in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe)).

<a name="sec-7-6"></a>

### 7.6 System Integration, Neural Dereverberation, and Failure Boundaries

This section places WPE inside a full multi-microphone front-end. We cover cascade ordering rules, **four neural dereverberation paradigms**, mismatch and inverse-filtering limits, distributed emission alignment, and joint convolutional beamforming (WPD).

#### Front-End Cascade Rule: AEC → WPE → BF → RES/NLP

Full-duplex smart speakers and conference devices follow the canonical trunk in [Chapter 10 §10.1 Fig. 22](10_engineering-practice.md#sec-10-1): **Capture → Linear AEC → MIMO-WPE → Beamforming → Single-Channel Nonlinear Suppression (RES/NLP) + NS/AGC**. Two straightforward algebraic rules lock this order:

1. **Linear AEC before MIMO-WPE**: Far-end echo often sits $10$–$30\ \mathrm{dB}$ above far-field speech. Placing WPE first lets loud echo hijack WPE's variances and taps, while time-varying WPE weights destabilize the downstream echo path.
2. **Keep linear residuals ahead of WPE**: Inserting a frame-varying nonlinear RES/NLP gain $\gamma_\ell$ before WPE turns $\vec Z_\ell=\vec E_\ell+\sum_\tau\mathbf G_\tau^H\vec Z_{\ell-\tau}$ into

$$\widetilde{\vec Z}_\ell=\gamma_\ell\vec E_\ell
+\sum_{\tau=\Delta}^{\Delta+K-1}\frac{\gamma_\ell}{\gamma_{\ell-\tau}}\,
\mathbf G_\tau^H\widetilde{\vec Z}_{\ell-\tau}.$$

The cross-frame gain ratio $\gamma_\ell/\gamma_{\ell-\tau}$ jumps across double-talk and suppression gates, breaking WPE's time-invariant linear prediction model. On a six-frame exact benchmark (true taps $[1/2,1/4]^\top$, worked out in [E07-21](#e07-21)), the three orderings separate decisively:

| Cascade Order | Estimated WPE Taps $\hat{\vec g}$ | Tail Residual SSE | Engineering Impact |
|---|---|---:|---|
| **Linear AEC → WPE (Canonical)** | $[1/2,\ 1/4]^\top$ (unbiased) | $0.0000$ | Linear echo cleared first; WPE strips tails cleanly |
| Linear AEC → Pre-WPE NLP ($\gamma_2=0$) → WPE | $[8/17,\ 53/136]^\top$ | $0.0460$ | One gated frame breaks cross-frame linearity and leaks tails |
| WPE → Linear AEC (Reversed) | $[47/246,\ 119/492]^\top$ | $1.9756$ | Strong echo hijacks regression; tail error jumps over $40\times$ |

#### Four Neural Dereverberation Paradigms and Selection Guide

Statistical WPE estimates variance from one utterance alone, hitting a ceiling on tiny wake words, heavy noise, or extreme reverberation ($T_{60}>1.0\ \mathrm{s}$). Over the past decade, **neural dereverberation** evolved into four main paradigms balancing audio quality, ASR fidelity, latency, and control.

![Figure 208: Taxonomy and engineering trade-offs across four neural dereverberation paradigms](../figures_en/fig208_neural_dereverb_taxonomy.png)

Use Figure 208(a) and (b) to compare how each paradigm works and where it shines:

1. **Paradigm 1 · Mask-based enhancement (IRM / CRM)**: Lightweight RNNs or TCNs predict time-frequency masks applied to the mixture spectrum. Compute is tiny and latency hits $10$–$20\ \mathrm{ms}$. Real masks cannot repair reverberant phase, however, leaving a hollow sound in long $T_{60}$, and per-channel masking breaks array phase—so place it on single-channel post-beamformer streams.
2. **Paradigm 2 · Direct complex spectral mapping (e.g., TF-GridNet)**: Multichannel real and imaginary STFT parts stack as input to alternating cross-frequency, cross-time, and full-band attention blocks that directly predict clean complex spectra (architecture detailed in [Chapter 8 §8.6](08_speech-separation.md#sec-8-6)). Objective scores are high and denoising runs jointly, though unseen rooms can trigger slight consonant oversmoothing and higher compute.
3. **Paradigm 3 · Neural-assisted WPE (DNN-WPE)**: Combines neural priors with linear physics cleanly. A neural network predicts only a channel-shared real mask $m_{\mathrm{DNN}}[k,\ell]\in[0,1]$ or variance, while **linear filtering stays inside closed-form Eq. (7-14)** ([Kinoshita et al., Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)):

    $$\hat\sigma^2_{k,\ell}=\max\!\left\{\frac{1}{M}\sum_{m=1}^{M}
    \bigl|m_{\mathrm{DNN}}[k,\ell]\,X_m[k,\ell]\bigr|^2,\;
    \sigma_{\min}^2\right\}.\tag{7-22}$$

    Trained on large corpora, the network separates vowels from tails instantly, often needing just **one closed-form solve** with zero neural hallucination and $100\%$ preserved array phase. As Figure 208(b) shows, **DNN-WPE remains the most reliable industrial backbone for far-field ASR**.

4. **Paradigm 4 · Generative diffusion and flow matching (e.g., SGMSE+ and streaming conditional flow matching)**: Treats dereverberation as conditional generation, redrawing clean speech through iterative score diffusion or flow matching. Listening quality excels in extreme halls ($T_{60}>1.2\ \mathrm{s}$), but multi-step sampling adds compute and latency, and very low SNR risks phonetic hallucinations—use caution before ASR or speaker verification (see recent lineages in [Living Ecosystem Yearbook §1.2](../ecosystem/frontiers_EN.md#12-nine-active-research-frontiers-20242027)).

**One-line selection guide**: Pick **Paradigm 3 (DNN-WPE)** for robust multichannel far-field ASR, **Paradigm 1** for ultra-low-latency single-channel edge devices, **Paradigm 2 (TF-GridNet)** for offline joint denoising and dereverberation, and **Paradigm 4** when perceptual restoration in extreme halls outweighs hallucination risk.

#### Model Mismatch Boundaries and Classical Inverse Routes (MINT / CR / Cepstrum)

| Mismatch Scenario | Physical Consequence | Engineering Mitigation |
|---|---|---|
| Valid frames close to $MK$ | Rank-deficient or overfitted normal matrix $\mathbf R$ | Reduce $K$, raise $\alpha_{\mathrm{dl}}$, or use direct design-matrix solving |
| Weak reverb or close-talk high SNR | Harmonic self-cancellation outweighs tiny tail gains | Add reverb detection to bypass WPE ([E07-13](#e07-13)) |
| Strong additive background noise | Standard WPE lacks a noise term, corrupting $\mathbf G$ and $\sigma^2$ | Cascade beamforming or use DNN-WPE variance masking |
| Wide-aperture distributed arrays | Far-mic direct speech falls into near-mic history, erasing target | Use channel-specific delays $\Delta_m$ aligned to emission time (below) |

**Classical inverse routes (MINT / CR / cepstrum and Figure 54)**: Why do engineers rarely invert room impulse responses directly? Single-channel RIRs contain non-minimum-phase zeros outside the unit circle (such as $1-2z^{-1}$), making causal inverses diverge as $2^n$. **MINT ([Miyoshi & Kaneda, 1988](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf))** solves $\sum_m H_m(z)U_m(z)=z^{-d_0}$ across coprime channels, **Cross-Relation (CR)** identifies paths blindly from $x_i*h_j-x_j*h_i=0$, and real cepstral liftering drops phase and cannot invert complex channels ([E07-14](#e07-14)). Sylvester rank proofs and CR nullspaces appear in the [Advanced Dereverberation and Separation Handbook](../deep-dives_en/separation-tracking-advanced.md#11-multichannel-inverse-theorem-mint-and-sylvester-rank-boundaries).

In real rooms, MINT hits two walls. First, a $4\ \mathrm{kHz}$ wavelength is only $8.6\ \mathrm{cm}$, so a $2\ \mathrm{cm}$ head shift breaks pre-measured RIRs. Second, **near-common zeros trigger severe noise amplification**. For two sparse paths $h_1[n]=\delta[n]+a\delta[n-L]$ and $h_2[n]=\delta[n]+b\delta[n-L]$ ($u_1+u_2=1$), paths differing by just $0.01$ ($a=0.5,b=0.49$) push exact weights to $u_1=-49,u_2=50$, magnifying sensor noise variance by $4901\times$ ($+36.9\ \mathrm{dB}$).

As Figure 54 shows, adding regularization $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ leaves mild reflection ($|r|=0.33$) while cutting noise gain to $545\times$ and trimming total MSE by two-thirds (hand math and WAVs in [E07-16](#e07-16), [E07-17](#e07-17)).

![Figure 54: Inverse-filtering noise trade-off on two known sparse paths](../figures_en/fig54_mint_noise_tradeoff.png)

Panel (a) shows exact inversion (blue) blowing up as $|a-b|^{-2}$ near common zeros while regularized inversion (orange dashed) caps cleanly. Panel (b) reveals the reflection-versus-noise trade-off, and panel (c) verifies the two-thirds total error cut on 16-bit PCM audio. WPE wins in practice because it never demands an exact RIR inverse—it only strips late tails gently past $\Delta$.

#### Distributed Arrays: Align Source Emission Time Before Choosing Delays [★★ Advanced]

In tabletop daisy-chained or room-wide distributed arrays, propagation offsets between microphones reach tens of milliseconds. **Synchronized capture clocks do not mean aligned source emission instants** (see clock drift in [Chapter 13 §13.15](13_distributed-enhancement.md#sec-13-15)). Let $d_m\ge 0$ be the integer-frame propagation delay from talker to mic $m$, with reference channel $\mathrm{ref}$. At capture frame $\ell$, the reference emission instant and mic-$m$ history instant at delay $\Delta_m$ are:

$$\begin{aligned}
X_m[\ell]&=s[\ell-d_m],\\
i_{\mathrm{ref}}(\ell)&=\ell-d_{\mathrm{ref}},\qquad
i_m^{\mathrm{hist}}(\ell)=\ell-\Delta_m-d_m.
\end{aligned}\tag{7-23}$$

To guarantee every channel's history lags the reference direct arrival by at least $\Delta_0$ source frames, enforce $b_m=i_{\mathrm{ref}}(\ell)-i_m^{\mathrm{hist}}(\ell)=\Delta_0$. This yields channel-specific prediction delays and valid frame count ([Lohmann et al., ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10096992)):

$$\begin{aligned}
b_m&=\Delta_m+d_m-d_{\mathrm{ref}},\\
\Delta_m&=\Delta_0+d_{\mathrm{ref}}-d_m.
\end{aligned}\tag{7-24}$$

$$\begin{aligned}
\ell_{\min}&=\max_m(\Delta_m+K-1),\\
T_v&=\max(0,\ T-\ell_{\min}).
\end{aligned}\tag{7-25}$$

Suppose far reference mic $d_{\mathrm{ref}}=3$ frames, near auxiliary mic $d_m=0$ frames, and desired source gap $\Delta_0=3$ frames. Applying a uniform $\Delta_m=3$ collapses the true source gap to $b_m=0$: near-mic history carries the exact direct speech arriving at the far mic and erases the target $100\%$. Setting $\Delta_m=6$ via Eq. (7-24) restores safe separation (Figure 70 and [E07-19](#e07-19)). If any far mic yields $\Delta_m<0$, causality fails—raise $\Delta_0$ or pick a closer reference mic.

![Figure 70: Source emission alignment and target-cancellation verification under distributed delays](../figures_en/fig70_prediction_delays.png)

In Figure 70 (axis $t$ marks capture frames), panel (a) shows uniform delays colliding with the reference source instant while $\Delta_m=6$ restores a 3-step gap. Panel (b) aligns both streams on capture time, showing uniform history overlapping the reference pulse. Panel (c) confirms $g=1,\mathrm{NMSE}=1.00$ (total cancellation) under uniform delays versus $g=0,\mathrm{NMSE}=0.00$ after alignment.

#### Units of Late Spectral Variance: Power Decays Twice as Fast as Amplitude

Unlike WPE's early-speech variance $\sigma^2_{k,\ell}$, spectral-variance suppressors estimate **diffuse late reverberation power** $\sigma_r^2[k,\ell]$. Polack's room model (1988) writes the late RIR as exponentially damped white noise $h(t)=b(t)e^{-\gamma_{\mathrm d} t}\mathbf 1_{t\ge 0}$, where amplitude damping is $\gamma_{\mathrm d}=3\ln(10)/T_{60}\ (\mathrm{s}^{-1})$.

Over $T_{60}$ ($60\ \mathrm{dB}$ drop), amplitude shrinks by $10^{-3}$ while power shrinks by $10^{-6}$, so **power decay rate $2\gamma_{\mathrm d}$ is always double the amplitude decay rate** ([Habets et al., *IEEE SPL*, 2009](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf)):

$$\begin{aligned}
\frac{A_r(\tau,f)}{A_r(0,f)}
&=e^{-\gamma_{\mathrm d}(f)\tau}=10^{-3\tau/T_{60}(f)},\\
\frac{\sigma_r^2(\tau,f)}{\sigma_r^2(0,f)}
&=e^{-2\gamma_{\mathrm d}(f)\tau}=10^{-6\tau/T_{60}(f)}.
\end{aligned}\tag{7-26}$$

On an STFT grid with hop $H$ seconds, the per-frame power decay factor $\rho[k]$, dry-speech-driven late recursion (starting at frame $N_e=\lceil T_e/H\rceil$), and Wiener gain read (hand check in [E07-18](#e07-18)):

$$\begin{aligned}
\rho[k]&=e^{-2\gamma_{\mathrm d}[k]H}=10^{-6H/T_{60}[k]},\\
\sigma_r^2[k,\ell+1]&=\rho[k]\,\sigma_r^2[k,\ell],\qquad
10\log_{10}\rho[k]=-60H/T_{60}[k].
\end{aligned}\tag{7-27}$$

$$\begin{aligned}
\sigma_r^2[k,\ell]&=\rho[k]\,\sigma_r^2[k,\ell-1]
+\bigl(1-\rho[k]\bigr)\,\rho[k]^{N_e}\,\sigma_s^2[k,\ell-N_e],\\
G_{\mathrm{Wiener}}[k,\ell]&=\max\!\left\{
  1-\frac{\hat\sigma_r^2[k,\ell]}{|X[k,\ell]|^2},\;
  G_{\min}\right\}.
\end{aligned}\tag{7-28}$$

#### Joint Convolutional Beamforming: WPD [★★ Advanced]

Since MIMO-WPE and beamforming work side by side, **Weighted Power minimization Distortionless response (WPD, [Nakatani & Kinoshita, 2019](https://doi.org/10.1109/LSP.2019.2911179))** merges current-frame spatial nulling and historical dereverberation into one distortionless optimization.

<a id="fig-150"></a>![Figure 150: Joint dereverberation and beamforming comparing cascaded WPE→MVDR against single-step WPD](../figures_en/fig150_wpe_mvdr_vs_wpd.png)

Figure 150 compares both structures. Panel (a) contrasts two-stage blind WPE followed by spatial beamforming against single-step WPD on an $M(K+1)$-dimensional stacked vector. In panel (b)'s 4-mic noisy reverberant simulation, standalone WPE mainly removes reverberation ($\Delta\mathrm{SRR}=+20.4\ \mathrm{dB}$, $\Delta\mathrm{SNR}=-0.1\ \mathrm{dB}$, $\Delta\mathrm{SINRR}=+3.8\ \mathrm{dB}$), while MVDR alone achieves $+10.3/+12.1/+11.0\ \mathrm{dB}$. Cascaded WPE→MVDR rises to $+21.9/+12.5/+15.8\ \mathrm{dB}$, and joint WPD reaches $+22.9/+12.6/+16.0\ \mathrm{dB}$, ranking strictly WPD > WPE→MVDR > MVDR on all three metrics.

At bin $k$, stack current vector $\vec x_\ell$ and history $\vec q_\ell$ into $\bar{\vec x}_\ell=[\vec x_\ell^\top,\vec q_\ell^\top]^\top$, zero-pad the steering vector to $\bar{\vec v}=[\vec v^\top,\vec 0^\top]^\top$, and form weighted covariance $\bar{\mathbf R}=\sum_\ell\bar{\vec x}_\ell\bar{\vec x}_\ell^H/\sigma_\ell^2$:

$$\begin{aligned}
&\min_{\bar{\vec w}}\ \bar{\vec w}^H\bar{\mathbf R}\bar{\vec w},\qquad
\text{s.t.}\quad\bar{\vec w}^H\bar{\vec v}=1,
\end{aligned}\tag{7-29}$$

$$\bar{\vec w}_{\mathrm{WPD}}
=\frac{\bar{\mathbf R}^{-1}\bar{\vec v}}
  {\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}}.
\tag{7-30}$$

Partition $\bar{\mathbf R}=\begin{bmatrix}\mathbf A&\mathbf B\\\mathbf B^H&\mathbf C\end{bmatrix}$ and $\bar{\vec w}=[\vec w^\top,\vec h^\top]^\top$, where $\mathbf C$ locally denotes historical autocorrelation $\mathbf R$ and $\mathbf B^H=\mathbf P$.

Define Schur complement $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$, MIMO-WPE matrix $\mathbf G=\mathbf C^{-1}\mathbf B^H$, and residual $\vec u=\vec h+\mathbf G\vec w$. Completing the square eliminates $\vec h$ cleanly ([Boeddeker et al., 2020](https://doi.org/10.1109/ICASSP40776.2020.9054393); hand math in [E07-05](#e07-05), [E07-07](#e07-07)):

$$\begin{aligned}
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0
  \implies \vec h=-\mathbf G\vec w,\\
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf S\vec w+\vec u^H\mathbf C\vec u,\\
\vec w_\star&=\frac{\mathbf S^{-1}\vec v}{\vec v^H\mathbf S^{-1}\vec v},\qquad
y_\ell=\vec w_\star^H(\vec x_\ell-\mathbf G^H\vec q_\ell).
\end{aligned}\tag{7-31}$$

Remember three boundaries of Eq. (7-31). First, **on one pass without mismatched loading**, $\mathbf S$ equals the MIMO-WPE residual covariance exactly, so WPD matches "MIMO-WPE $\to$ weighted MPDR." Second, **across multiple iterations they diverge**: WPD updates $\sigma_\ell^2$ from the clean beamformed output $|y_\ell|^2$, rejecting directional noise better than blind multi-mic averaging. Third, applying independent diagonal loading to each stage omits $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$ from the joint Schur complement ([E07-12](#e07-12)). For moving sources, see state-space ISCLP-KF ([Dietzen et al., 2020](https://doi.org/10.1109/TASLP.2020.2966869)).

<a name="sec-7-7"></a>

### 7.7 Executable Teaching Baseline and Reproducible Experiments

The [Chapter 7 offline WPE core module](../codes/chapters/ch07/core/dereverberation.py) provides pure-NumPy `offline_wpe()` for `(F, T)` and `(F, M, T)` spectra with both `normal` and `design_lstsq` solvers. Beyond Group G06, you can audition a $2.25\ \mathrm{s}$, $16\ \mathrm{kHz}$ synthetic sparse-echo trio (shared gain; lower volume first): [Dry Reference](../codes/chapters/ch07/audio/wpe_dry.wav) | [Reverberant Input](../codes/chapters/ch07/audio/wpe_reverberant.wav) | [Offline WPE Output](../codes/chapters/ch07/audio/wpe_output.wav).

Run all chapter experiments and read-only audio checks:

```bash
.venv/bin/python -m codes.chapters.ch07.chapter07_experiments
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check
```

**Low residual energy does not prove target preservation.** Running unloaded $K=2,\Delta=1$ WPE on six constant frames $1+0\mathrm{j}$ yields $\vec g=[1/2,1/2]^\top$ and crushes the last four frames to $10^{-16}$, erasing a dry target completely. Always inspect pause suppression and active fidelity together before deployment (open-source audits live in the [WPE Source Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#wpe)).

<a name="sec-7-8"></a>

### 7.8 Parameter Conversion for Prediction Delay and Tap Count

With STFT hop $H\ \mathrm{ms}$, the newest predictor frame starts $\Delta H$ earlier and the oldest tap reaches $(\Delta+K-1)H$. At $32\ \mathrm{ms}$ window, $8\ \mathrm{ms}$ hop, $\Delta=6$, and $K=10$, predictor onsets span $48$–$120\ \mathrm{ms}$. Avoid two common confusions: **onset spacing is not an overlap-free gap** ($\Delta=3$ still leaves $8\ \mathrm{ms}$ of sample overlap), and **historical span is not algorithmic lookahead latency**—buffering past frames adds zero waiting time, unlike STFT framing or future context.

Tune parameters in order: **sweep $\Delta$ first to protect close-talk quality, then set $K$ for utterance length and compute**. Because high frequencies decay faster in real rooms, per-bin WPE often assigns **subband-dependent tap orders $K[k]$** to slash RAM and $O(D^3)$ cost ([E07-21](#e07-21)):

| Tap Allocation ($M=8,\ F=257$, `complex128`) | Subband Configuration | Total $\mathbf R$ RAM | $\sum_k D[k]^3$ Proxy |
|---|---|---:|---:|
| Uniform high order | All $257$ bins at $K=12$ ($D=96$) | $36.14\ \mathrm{MiB}$ | $227\,377\,152$ |
| Three-subband stepped $K[k]$ | Low $65$ bins $12$, mid $64$ bins $8$, high $128$ bins $4$ | $15.14\ \mathrm{MiB}$ ($58.11\%$ saved) | $78\,479\,360$ ($65.48\%$ saved) |

<a name="sec-7-9"></a>

### 7.9 Research Directions

| Frontier Thread | Representative Work | Core Mechanism & Selection Boundary |
|---|---|---|
| Learned step sizes | MetaAF-WPE ([repository](https://github.com/adobe-research/MetaAF)) | Meta-learned RNN replaces fixed $\alpha$; speeds up path tracking (check unconjugated conventions) |
| Single-mic virtual mic | VACE-WPE ([Yang & Chang, 2022](https://doi.org/10.1109/TASLP.2022.3205752)) | Neural net synthesizes a virtual second channel for 2-mic WPE; compute variance from physical mics only |
| Generative flow matching & joint diffusion beamforming | Streaming conditional flow matching, diffusion-assisted convolutional beamforming | Strong perceptual restoration in extreme reverb; balance latency and source-count assumptions and score listening and WER separately (see 2024–2027 tracker in [Living Ecosystem Yearbook §1.2](../ecosystem/frontiers_EN.md#12-nine-active-research-frontiers-20242027)) |

Bypass WPE on clean close-talk captures. When two or more talkers speak at once in the same room, move on to [Chapter 8 · Speech Separation](08_speech-separation.md).

<a name="sec-7-10"></a>

### 7.10 Common Pitfalls and Exercises

#### Five Common Pitfalls

1. **Setting prediction delay $\Delta=0$**: Feeds the current frame into its own predictor, allowing $G[0]=1$ to cancel direct speech completely.
2. **Oversizing $K$ regardless of utterance length**: Pushing $MK$ near the valid frame count on short wake words causes severe overfitting.
3. **Trying to cancel early reflections**: Shrinking $\Delta$ to $1$ frame slices into vowel formants and makes speech sound hollow.
4. **Treating WPE as an additive denoiser**: Standard WPE models no ambient noise term, so heavy noise corrupts $\mathbf R$ and $\sigma^2$.
5. **Forcing WPE on dry close-talk audio**: With no late tail present, linear prediction only introduces harmonic self-cancellation.

#### Exercise 7-1 (Five Self-Check Questions)

**1.** Write the single-channel WPE model and explain the physical roles of prediction delay $\Delta$ and prediction order $K$.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: In Eq. (7-1), the observed spectrum splits into desired early speech $E[\ell]$ and predicted late tail $\hat r[\ell]$. Prediction delay $\Delta$ skips $\Delta-1$ adjacent frames to safeguard direct speech and $30$–$50\ \mathrm{ms}$ early reflections, while $K$ sets the number of historical regression frames covering the late decay span.
</details>

**2.** At $\Delta=2$, $K=2$, and current frame $\ell=10$, which frames does the predictor read, and which frames does it skip?

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: The predictor reads frames $8$ and $7$ as historical regressors, skips frame $9$ inside the prediction delay, and excludes current frame $10$ from the input vector.
</details>

**3.** State the two alternating maximum-likelihood steps, plus the normal equations and diagonal loading rule at fixed $\sigma^2$.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Step 1 fixes positive variances $\sigma^2$, builds $\mathbf R$ and $\vec r$ via Eq. (7-8), and solves $\mathbf R\vec g=\vec r$ (typically with relative loading Eq. (7-9) or direct design-matrix solving Eq. (7-15)). Step 2 freezes taps to compute $E[\ell]$ and updates variances with $\max\{|E[\ell]|^2,\sigma_{\min}^2\}$ via Eq. (7-10).
</details>

**4.** What two statistical and numerical risks confront online recursive WPE, and how do you guard against them?

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Small $\alpha$ inflates estimation variance, whereas large $\alpha$ lags behind moving talkers. Also, RLS inverse matrix Eq. (7-20) inflates as $\alpha^{-\ell}$ during long silence, risking huge Kalman gains and opening-syllable pops on resume. Combine a causal variance floor $\sigma_{\min}^2$ with Eq. (7-21) energy-gated freezing and convex diagonal pullback.
</details>

**5.** Can a neural network sit before, after, or inside WPE? Explain why.

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>Check key points</summary>

**Key points**: Per-channel networks modifying complex spectra or waveforms distort inter-microphone phase and belong after MIMO-WPE and beamforming. Networks predicting only a channel-shared variance $\sigma^2$ or mask (Eq. (7-22) DNN-WPE) preserve linear filtering and embed safely inside WPE, subject to lookahead checks.
</details>

**Tiered Exercise Roadmap (All 21 Canonical IDs `E07-01`–`E07-21` Preserved In Place)**

| Tier | Exercise IDs | Core Skills & Matching Text |
|---|---|---|
| **Core Foundations & Derivations** | `E07-01`–`E07-11` | Frame indexing and dimensions, conjugation, loading, batch non-causality, WPD and Schur check, shared variance, complex normal equations, power floor/smoothing, lag permutation, RLS batch equivalence (§7.1–§7.6) |
| **★ Advanced Diagnostics & Extensions** | `E07-12`–`E07-21` | Joint vs. stage loading gap, pure-tone self-cancellation, real cepstrum phase ambiguity, QR/SVD conditioning, MINT noise trade-off and audio (§7.6 Fig. 54), $T_{60}$ decay, distributed timing (§7.6 Fig. 70), silence pop, AEC/NLP/WPE cascade and $K[k]$ budget |

Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` for E07-01–E07-05 ([cross-chapter enhancement exercises](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)). E07-06 lives in the [step-exercise module](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py), E07-07 in the [structure-exercise module](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py), and E07-08–E07-21 run via `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments`.

<a id="e07-01"></a>

#### E07-01: Valid Frame Count and Matrix Dimensions

For $2$ channels, $12$ zero-indexed frames, $\Delta=3$, $K=2$, and an $8\ \mathrm{ms}$ hop, find the first valid frame index, valid frame count, and stacked regressor dimension.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-01">
<summary>Hint and Full Solution (Vol. 3 · E07-01)</summary>

- **Starting hint**: Find the smallest index $\ell_{\min}=\Delta+K-1$ whose past frames $\ell-\Delta$ through $\ell-\Delta-K+1$ are all nonnegative, then count the valid frames $T-\ell_{\min}$ and stacked regressor dimension $MK$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-01](../solutions_en/exercises/ch07.md#e07-01)
</details>

<a id="e07-02"></a>

#### E07-02: What Happens When Complex Conjugation Is Flipped?

Let $G=0.5+0.25\mathrm{j}$, $X_0=1$, and $X_\ell=G^*X_{\ell-1}$ over $12$ frames. Solve $1$-iteration unloaded offline WPE at $K=1,\Delta=1$ and check the valid residuals.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-02">
<summary>Hint and Full Solution (Vol. 3 · E07-02)</summary>

- **Starting hint**: Check the conjugation placement in $\hat X_\ell=g^* X_{\ell-1}$ and the cross-correlation $r=\sum w_\ell q_\ell X_\ell^*$, then verify why flipping either conjugate prevents the valid-frame residual from vanishing.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-02](../solutions_en/exercises/ch07.md#e07-02)
</details>

<a id="e07-03"></a>

#### E07-03: What Does Diagonal Loading Repair?

Given singular $\mathbf R=\begin{bmatrix}1&1\\1&1\end{bmatrix}$ and $\vec r=[1,1]^\top$, apply Eq. (7-9) relative loading $\alpha_{\mathrm{dl}}=0.1$, namely $\mathbf R+0.1\operatorname{tr}(\mathbf R)\mathbf I_2/2$. Find the eigenvalues, condition number, and closed-form $\vec g$ before and after loading.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-03">
<summary>Hint and Full Solution (Vol. 3 · E07-03)</summary>

- **Starting hint**: Adding $\varepsilon\mathbf I_2$ to a symmetric matrix $\mathbf R$ shifts every eigenvalue upward by $\varepsilon$ without changing its eigenvectors; compute the eigenvalues and condition number before and after loading, then solve $(\mathbf R+\varepsilon\mathbf I_2)\vec g=\vec r$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-03](../solutions_en/exercises/ch07.md#e07-03)
</details>

<a id="e07-04"></a>

#### E07-04: If Prediction Reads Only Past Frames, Why Does Offline WPE Still Depend on the Future?

Compare four-frame single-bin inputs $A=[1,1,1,1]$ and $B=[1,1,1,2]$ under $K=1,\Delta=1$, one unloaded offline iteration, and initial variances $|X_\ell|^2$. Inspect the residual output at zero-based frame $1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-04">
<summary>Hint and Full Solution (Vol. 3 · E07-04)</summary>

- **Starting hint**: Although prediction multiplies only past frame $X_{\ell-1}$, batch offline WPE sums $R$ and $r$ across all valid frames; compute the global tap $g$ for sequences A and B and evaluate frame $1$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-04](../solutions_en/exercises/ch07.md#e07-04)
</details>

<a id="e07-05"></a>

#### E07-05: When Are Historical Weights Nonzero in WPD?

In Eqs. (7-29)–(7-30), stack two current mics plus one delayed historical block into four dimensions with $\bar{\vec v}=[1,1,0,0]^\top$. Given positive-definite $\bar{\mathbf R}$ (eigenvalues $1,1,1,3$):

$$\bar{\mathbf R}=\begin{bmatrix}
2&0&1&0\\
0&1&0&0\\
1&0&2&0\\
0&0&0&1
\end{bmatrix},$$

find the minimum-power vector $\bar{\vec w}$ satisfying $\bar{\vec w}^\top\bar{\vec v}=1$ and compare its output power with purely spatial MPDR ($\vec h=\vec 0$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-05">
<summary>Hint and Full Solution (Vol. 3 · E07-05)</summary>

- **Starting hint**: Invert the block matrix $\bar{\mathbf R}$ and substitute it into the linearly constrained solution $\bar{\vec w}=\bar{\mathbf R}^{-1}\bar{\vec v}/(\bar{\vec v}^\top\bar{\mathbf R}^{-1}\bar{\vec v})$ to see how current-to-past cross-correlation activates historical taps and lowers output power.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-05](../solutions_en/exercises/ch07.md#e07-05)
</details>

<a id="e07-06"></a>

#### E07-06: Why Does Shared WPE Power Divide by Microphone Count?

At one bin and frame without temporal smoothing, let two-channel residuals be $E_1=1+\mathrm{j}$ and $E_2=2$. Compute shared variance $\hat\sigma^2$ under spherical $\vec E\sim\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$, then compare scaling channel $2$ alone by $2\times$ versus scaling the entire array by $2\times$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-06">
<summary>Hint and Full Solution (Vol. 3 · E07-06)</summary>

- **Starting hint**: Differentiate the $M$-channel spherical complex Gaussian negative log-likelihood $\frac{1}{\sigma^2}\|\vec E\|_2^2+M\ln\sigma^2$ with respect to $\sigma^2$ to obtain the $1/M$ factor, then test single-channel versus uniform array scaling.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-06](../solutions_en/exercises/ch07.md#e07-06)
</details>

<a id="e07-07"></a>

#### E07-07: Why Does Factoring WPD into MIMO-WPE Plus Weighted MPDR Give the Same Answer?

Reuse [E07-05](#e07-05)'s $4\times 4$ matrix at fixed $\sigma_\ell^2>0$ and zero loading. Verify the Schur-complement covariance identity from [§7.6 Eq. (7-31)](#sec-7-6) and confirm the two-stage factorization numerically on a snapshot.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-07">
<summary>Hint and Full Solution (Vol. 3 · E07-07)</summary>

- **Starting hint**: Partition $\bar{\mathbf R}$ into $2\times 2$ blocks $[\mathbf A,\mathbf B;\mathbf B^H,\mathbf C]$, evaluate the prediction matrix $\mathbf G=\mathbf C^{-1}\mathbf B^H$ and Schur complement $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$, and verify that two-stage weighted MPDR matches joint WPD identically.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-07](../solutions_en/exercises/ch07.md#e07-07)
</details>

<a id="e07-08"></a>

#### E07-08: Complex Weighted Solving and Orthogonality Under Diagonal Loading

Exercises E07-08 through E07-21 run via `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` (see the [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)).

Take two mics, $K=1$, $\Delta=3$, and six frames ($\ell=0,\dots,5$). Leading frames $0,1,2$ are $[1,0]^\top$, $[0,1]^\top$, and $[1,\mathrm{j}]^\top$. Valid frames $3,4,5$ have mic-$1$ observations $0,-\mathrm{j}/2,3$ (mic $2$ all zero) with weights $w=[1,2,1]$. Solve for two-dimensional $\vec g$ predicting mic $1$, and compare residuals and orthogonality with and without absolute loading $\varepsilon=1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-08">
<summary>Hint and Full Solution (Vol. 3 · E07-08)</summary>

- **Starting hint**: Accumulate the weighted normal matrix $\mathbf R=\sum w_\ell\vec q_\ell\vec q_\ell^H$ and $\vec r=\sum w_\ell\vec q_\ell X_{1,\ell}^*$ over valid frames $\ell=3,4,5$, then test whether the weighted residual correlation $\sum w_\ell\vec q_\ell e_\ell^*$ vanishes with and without $\varepsilon\mathbf I_2$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-08](../solutions_en/exercises/ch07.md#e07-08)
</details>

<a id="e07-09"></a>

#### E07-09: Do Power Flooring and Temporal Smoothing Still Minimize the Original Objective?

Fix two residual energies $a=[1,9]$. Evaluate the variance sub-objective $\mathcal J(\sigma^2)=\sum_{\ell=1}^2(a_\ell/\sigma_\ell^2+\ln\sigma_\ell^2)$ from Eq. (7-6) under unconstrained updates, power floor $\sigma_{\min}^2=2$, and cross-frame mean smoothing. Also check divergence at $a_1=0$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-09">
<summary>Hint and Full Solution (Vol. 3 · E07-09)</summary>

- **Starting hint**: Set $\partial\mathcal J/\partial\sigma_\ell^2=0$ to locate the unconstrained minimum $\sigma_\ell^2=a_\ell$, evaluate the objective penalty introduced by flooring and mean smoothing, and check how $\ln\sigma_1^2$ diverges as $\sigma_1^2\to 0^+$ when $a_1=0$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-09](../solutions_en/exercises/ch07.md#e07-09)
</details>

<a id="e07-10"></a>

#### E07-10: When History Ordering Changes, Why Do Valid Matrix Shapes Still Yield Wrong Predictions?

With zero-indexed channels $m=0,1$ and tagged spectra $X_m[\ell]=10m+\ell$ at $\ell=5,\Delta=2,K=3$, take lag-major taps $\vec g=[1,\ \mathrm{j},\ 2,\ -\mathrm{j},\ 0,\ 1]^\top$. Compare predictions under lag-major stacking, synchronized channel-major reordering of history and taps, and reordering history alone while reusing old taps.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-10">
<summary>Hint and Full Solution (Vol. 3 · E07-10)</summary>

- **Starting hint**: Write out both the lag-major and channel-major $6$-element history vectors $\vec q$, verify that permuting $\vec q$ and $\vec g$ together preserves $\vec g^H\vec q$, and see how reordering $\vec q$ alone pairs taps with wrong channels and lags.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-10](../solutions_en/exercises/ch07.md#e07-10)
</details>

<a id="e07-11"></a>

#### E07-11: Which Batch Problem Does Recursive WPE Actually Solve?

Reuse §7.4's sequence $q=[1,2,1]$, $X=[0.8,1.6,1]$, $\sigma_\ell^2=1$, $\alpha=1/2$, and $\varepsilon=0$, starting from nonzero prior $R_0=2,r_0=1$ ($g_0=1/2$). Find the equivalent batch statistics at step $3$, the three a priori outputs, and the effect of continued forgetting versus freezing across two zero-history frames.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-11">
<summary>Hint and Full Solution (Vol. 3 · E07-11)</summary>

- **Starting hint**: Unroll three steps of $R_\ell=\alpha R_{\ell-1}+|q_\ell|^2/\sigma_\ell^2$ and $r_\ell=\alpha r_{\ell-1}+q_\ell X_\ell^*/\sigma_\ell^2$ to read off the exponential weights on prior and data, then check how decaying across zero-history frames preserves $g=r/R$ while shrinking $R$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-11](../solutions_en/exercises/ch07.md#e07-11)
</details>

<a id="e07-12"></a>

#### E07-12: Under Joint Block Loading, Which Term Is Missing from Downstream Residual Covariance?

Reuse [E07-07](#e07-07)'s $\mathbf A=\mathbf C=\operatorname{diag}(2,1)$, $\mathbf B=\operatorname{diag}(1,0)$, and $\vec v=[1,1]^\top$, and apply joint loading $\bar{\mathbf R}+\varepsilon\mathbf I_4$ ($\varepsilon=1$). Derive the exact difference between loaded Schur complement $\mathbf S_\varepsilon$ and empirical residual covariance $\mathbf R_z$, then compare beamformer weights.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-12">
<summary>Hint and Full Solution (Vol. 3 · E07-12)</summary>

- **Starting hint**: Substitute the loaded predictor $\mathbf G_\varepsilon=(\mathbf C+\varepsilon\mathbf I)^{-1}\mathbf B^H$ into the empirical residual covariance $\mathbf R_z$, then subtract $\mathbf R_z$ from the loaded Schur complement $\mathbf S_\varepsilon=\mathbf A+\varepsilon\mathbf I-\mathbf B(\mathbf C+\varepsilon\mathbf I)^{-1}\mathbf B^H$ to isolate the missing positive terms.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-12](../solutions_en/exercises/ch07.md#e07-12)
</details>

<a id="e07-13"></a>

#### E07-13: When the Tail Shrinks, Is a Sustained Target Tone Still Preserved?

Build a $2\ \mathrm{s}$, $16\ \mathrm{kHz}$ mono signal whose target $s[n]$ is an amplitude-$0.12$, $1\ \mathrm{kHz}$ pure tone on $[0.25,1.0)\ \mathrm{s}$ ($20\ \mathrm{ms}$ squared-sine fades). Pass it through a $512$-sample ($32\ \mathrm{ms}$) feedback comb filter:

$$\begin{aligned}
d[n]&=0.65x[n-512],\\
x[n]&=s[n]+d[n],\\
s_{\mathrm{oracle}}[n]&=x[n]-d[n].
\end{aligned}\tag{7-32}$$

Run offline WPE with a periodic $512$-sample Hann window, $128$-sample hop, `center=True` ($251$ frames), $K=1$, $\Delta=4$, $3$ passes, relative loading $10^{-6}$, floor $10^{-5}$, and no smoothing. Score both tail decay and steady-state fidelity.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-13">
<summary>Hint and Full Solution (Vol. 3 · E07-13)</summary>

- **Starting hint**: Compare the autocorrelation length of a steady $1\ \mathrm{kHz}$ pure tone with the $32\ \mathrm{ms}$ guard delay ($\Delta=4$ frames) to see why past frames stay coherent with the target tone and cause WPE to cancel sustained speech along with the tail.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-13](../solutions_en/exercises/ch07.md#e07-13)
</details>

<a id="e07-14"></a>

#### E07-14: If Two Paths Share Identical Real Cepstra, Why Can Phase Still Not Be Recovered?

Compare causal minimum-phase $h_1=[1,\ 1/2]$ against maximum-phase $h_2=[1/2,\ 1]$, each zero-padded to $8$ points for DFT. Prove their $8$-point log-power real cepstra match identically, and check their complex frequency responses at $\Omega_{\mathrm{d}}=0,\pi/2,\pi$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-14">
<summary>Hint and Full Solution (Vol. 3 · E07-14)</summary>

- **Starting hint**: Verify that $h_2$ is the time reversal of $h_1$ ($H_2(\Omega_{\mathrm d})=e^{-\mathrm j\Omega_{\mathrm d}}H_1^*(\Omega_{\mathrm d})$), which forces identical squared magnitudes $|H(\Omega_{\mathrm d})|^2$ and real log-power cepstra while leaving their phase responses distinct.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-14](../solutions_en/exercises/ch07.md#e07-14)
</details>

<a id="e07-15"></a>

#### E07-15: When the Original Design Matrix Has Full Rank, Why Can Normal-Equation Fallbacks Fail?

Take unit-weighted ($w_\ell=1$) real design matrix and target with $\eta=10^{-9}$ and zero loading (matching rows $\sqrt{w_\ell}\vec q_\ell^H$ and targets $\sqrt{w_\ell}X_\ell^*$ in §7.3):

$$\mathbf A=\begin{bmatrix}1&1\\0&\eta\end{bmatrix},\qquad
\vec b=\begin{bmatrix}0\\-\eta\end{bmatrix}.$$

In IEEE 754 double precision, compare solver path `normal` against direct design-matrix least squares `design_lstsq`.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-15">
<summary>Hint and Full Solution (Vol. 3 · E07-15)</summary>

- **Starting hint**: Compare the condition number of $\mathbf A$ with the entry $1+\eta^2$ in $\mathbf A^\top\mathbf A$ against IEEE 754 double-precision machine epsilon ($\approx 2.22\times 10^{-16}$) to see how squaring $\eta=10^{-9}$ erases the second dimension before solving.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-15](../solutions_en/exercises/ch07.md#e07-15)
</details>

<a id="e07-16"></a>

#### E07-16: MINT Near-Common-Zero Noise Amplification and Constrained Regularized Inversion

A source reaches two mics via known sparse paths $h_1[n]=\delta[n]+a\delta[n-L]$ and $h_2[n]=\delta[n]+b\delta[n-L]$ ($L>0$), followed by independent sensor noises of variance $\sigma^2$. Restrict zero-order real weights to unity direct gain $u_1+u_2=1$:

1. For exact unregularized inversion ($au_1+bu_2=0$), compare noise gain $\|\vec u\|_2^2$ and perturbation sensitivity at well-separated zeros ($a=0.5,b=-0.5$), near-common zeros ($a=0.5,b=0.49$), and exact common zeros ($a=b=0.5$).
2. At $a=0.5,b=0.49$, add regularization $\varepsilon_{\mathrm{MINT}}\ge 0$ to minimize the reflection-noise objective, solve in closed form, and prove exact equivalence to population MSE at $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-16">
<summary>Hint and Full Solution (Vol. 3 · E07-16)</summary>

- **Starting hint**: Solve $u_1+u_2=1$ and $au_1+bu_2=0$ to see how $\|\vec u\|_2^2$ blows up as $|a-b|\to 0$; for part 2, substitute $u_2=1-u_1$ into the quadratic reflection-plus-noise objective and match its minimizer to population MSE.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-16](../solutions_en/exercises/ch07.md#e07-16)
</details>

<a id="e07-17"></a>

#### E07-17: Six Playable PCM Files Comparing Exact MINT and Regularized Inversion

Realize [E07-16](#e07-16) as $16\ \mathrm{kHz}$ audio. Clean $32000$-sample ($2.0\ \mathrm{s}$) source $s[n]$ sums four zero-phase cosines ($200,500,900,1200\ \mathrm{Hz}$, amplitude $0.05$ each) with $320$-sample squared-sine fades plus $512$ trailing zeros ($32512$ samples total). Reflections sit at lag $512$ ($a=0.5$; $b=-0.5$ vs. $0.49$), followed by independent bipolar Rademacher noise $\pm\sqrt{5\times 10^{-7}}$:

$$\begin{aligned}
x_1[n]&=s[n]+0.5s[n-512]+\nu_1[n],\\
x_2[n]&=s[n]+b s[n-512]+\nu_2[n],\\
y[n]&=u_1x_1[n]+u_2x_2[n],\\
u_1+u_2&=1.
\end{aligned}\tag{7-33}$$

Compare population analytical MSE, finite-sample float MSE, and decoded 16-bit PCM MSE over steady window $[2400,29600)$ ($27200$ samples, no gain or lag fitting).

Companion listening (bundled synthetic PCM; listen in this order):

- [Clean source reference](../codes/chapters/ch07/mint_audio/mint_reference.wav)
- [Stereo array observation, $|a-b|=1$](../codes/chapters/ch07/mint_audio/mint_well_array.wav)
- [Stereo array observation, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_array.wav)
- [Exact MINT output, $|a-b|=1$](../codes/chapters/ch07/mint_audio/mint_well_exact.wav)
- [Exact MINT output, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_exact.wav)
- [Constrained regularized output, $|a-b|=0.01$](../codes/chapters/ch07/mint_audio/mint_near_regularized.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch07/mint_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-17">
<summary>Hint and Full Solution (Vol. 3 · E07-17)</summary>

- **Starting hint**: Compute the clean four-cosine signal power $P_s=\sum A_i^2/2$, plug E07-16's exact and regularized weights $(u_1,u_2)$ into the reflection-plus-noise MSE formula, and compare against steady-window float and 16-bit PCM errors.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-17](../solutions_en/exercises/ch07.md#e07-17)
</details>

<a id="e07-18"></a>

#### E07-18: How Does a 0.6 s T60 Convert into an 8 ms Per-Frame Power Decay Factor?

Fix $T_{60}=0.6\ \mathrm{s}$, $f_s=16000\ \mathrm{Hz}$, $128$-sample hop, and unit initial late variance $1$. Compute per-frame and $10$-, $25$-, and $75$-frame free exponential power and amplitude decays after source cutoff.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-18">
<summary>Hint and Full Solution (Vol. 3 · E07-18)</summary>

- **Starting hint**: Convert the $128$-sample hop into $\Delta t=8\ \mathrm{ms}$, derive the per-frame power decay factor $10^{-6\Delta t/T_{60}}$ from a $-60\ \mathrm{dB}$ drop over $T_{60}$, and take square roots for amplitude decay across $10,25,75$ frames.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-18](../solutions_en/exercises/ch07.md#e07-18)
</details>

<a id="e07-19"></a>

#### E07-19: Source Emission Alignment Under Distributed Offsets and Six PCM Benchmarks

Dissect why "synchronized capture clocks $\ne$ aligned source emission instants" in two parts:

1. **Discrete frame-index hand check**: In §7.6 Eq. (7-23), let pulse source $s[\ell]$ equal $1$ only at $s[0]=s[4]=1$, with far reference mic $d_{\mathrm{ref}}=3$, near auxiliary mic $d_m=0$, and desired source gap $\Delta_0=3$. Over valid frames $\ell=6,7,8,9$, compare single-tap residuals for uniform $\Delta_m=3$ versus aligned $\Delta_m=6$.
2. **Continuous pulse-train PCM audit**: Build a $16\ \mathrm{kHz}$ pulse train of period $1536$ samples ($96\ \mathrm{ms}$) placing $500\ \mathrm{Hz}$ squared-sine pulses on $[0,128)$ and $[512,640)$ across $21$ periods, with far reference delayed $384$ samples ($24\ \mathrm{ms}$). Contrast uniform history $q_{\mathrm c}[n]=x_m[n-384]$ against aligned history $q_{\mathrm a}[n]=x_m[n-768]$.

Companion listening (bundled synthetic PCM; listen in this order):

- [Reference target on capture timeline](../codes/chapters/ch07/delay_audio/delay_reference.wav)
- [Two-channel array: reference first, auxiliary second](../codes/chapters/ch07/delay_audio/delay_array.wav)
- [Uniform-delay auxiliary history](../codes/chapters/ch07/delay_audio/delay_common_history.wav)
- [Propagation-aligned auxiliary history](../codes/chapters/ch07/delay_audio/delay_aligned_history.wav)
- [Single-tap residual under uniform delay](../codes/chapters/ch07/delay_audio/delay_common_residual.wav)
- [Single-tap residual under aligned delay](../codes/chapters/ch07/delay_audio/delay_aligned_residual.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch07/delay_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-19">
<summary>Hint and Full Solution (Vol. 3 · E07-19)</summary>

- **Starting hint**: Map both the far reference mic and near auxiliary mic back to source emission time $\ell-d_m$ to see why uniform $\Delta_m=3$ aligns the auxiliary mic's direct pulse onto the reference target, whereas $\Delta_m=\Delta_0+d_{\mathrm{ref}}-d_m=6$ restores the true guard gap.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-19](../solutions_en/exercises/ch07.md#e07-19)
</details>

<a id="e07-20"></a>

#### E07-20: Silence Windup, Opening-Syllable Pop, and Convex Pullback in Online RLS-WPE

Using $\mathbf\Psi_\ell=\mathbf R_\ell^{-1}$ from §7.4 Eqs. (7-20)–(7-21), initialize $\mathbf\Psi_0=\mathbf I_2$, $\vec g_0=[0.5,0]^\top$, and $\alpha=0.99$ (`E07-20` in the [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)).

This exercise injects explicit regressors to test recovery sensitivity. On a single waveform emerging from pure silence with positive prediction delay, the first returning history would be zero; here we inject a tiny nonzero perturbation instead.

After $1000$ silent frames ($8\ \mathrm{s}$ at $8\ \mathrm{ms}$ hop), speech resumes on frame $1001$ with $X_{1001}=1,\;\sigma_{1001}^2=1,\;\vec q_{1001}=[0.01,0]^\top$. Frame $1002$ receives $X_{1002}=1,\;\vec q_{1002}=[1,0]^\top$. Compare opening-syllable residuals with and without Eq. (7-21) pullback, and verify two-step contraction from $\mathbf\Psi_0=\operatorname{diag}(4,2)$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-20">
<summary>Hint and Full Solution (Vol. 3 · E07-20)</summary>

- **Starting hint**: Compute the windup factor $\alpha^{-1000}$ inflating $\mathbf\Psi_{1000}$ across $1000$ silent frames, substitute the tiny regressor $\vec q_{1001}$ into Eq. (7-20) to see how the gain explodes on speech onset, and compare against Eq. (7-21)'s convex pullback bound.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-20](../solutions_en/exercises/ch07.md#e07-20)
</details>

<a id="e07-21"></a>

#### E07-21: Linear AEC + WPE Cascade Order, Pre-WPE NLP Failure, and Subband K[k] Budgets

This exercise has two parts (`E07-21` in the [Chapter 7 experiment runner](../codes/chapters/ch07/chapter07_experiments.py)):

1. **Six-frame cascade comparison**: Take single-bin mono $\Delta=2,K=2$, $\sigma_\ell^2\equiv 1$, zero loading, and $\mathcal V=\{3,4,5\}$. Near-end speech $S_{0:5}=[1,1,0,0,0,0]$ and true taps $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$ generate $Z_{0:5}=[1,1,1/2,3/4,1/2,1/2]$. Far-end playback $U_{0:5}=[0,0,2,0,0,0]$ through $h_{\mathrm{aec}}=[1,1/2]$ produces echo $Y_{0:5}=[0,0,2,1,0,0]$ and mic mixture $D_{0:5}=[1,1,5/2,7/4,1/2,1/2]$. Compare "Linear AEC $\to$ WPE", "Linear AEC $\to$ NLP ($\gamma_2=0$) $\to$ WPE", and "WPE $\to$ Linear AEC".
2. **Subband $K[k]$ budget**: For $M=8$, $F=257$, and `complex128` ($B_c=16\ \mathrm{B}$), compare uniform $K=12$ against three-subband stepped orders ($65$ low bins $12$, $64$ mid bins $8$, $128$ high bins $4$) in RAM and $O(D^3)$ savings.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch07.md#e07-21">
<summary>Hint and Full Solution (Vol. 3 · E07-21)</summary>

- **Starting hint**: In part 1, assemble the $2\times 2$ WPE normal equations over $\mathcal V=\{3,4,5\}$ for all three cascade orders to see how pre-WPE NLP zeroing or uncancelled echo breaks identifiability; in part 2, sum $D_k^2$ (memory) and $D_k^3$ (inversion cost) across subbands with $D_k=MK[k]$.
- **Full derivation and check**: See [solutions_en/exercises/ch07.md#e07-21](../solutions_en/exercises/ch07.md#e07-21)
</details>

> **End-of-Chapter Handoff**: This chapter stripped late room reverberation blindly using prediction delay $\Delta$ and inverse-variance weighting $1/\sigma^2_{k,\ell}$, establishing the `AEC → WPE → BF → RES/NLP` cascade order and the DNN-WPE backbone. Once late tails are cleared, a single beamformer or dereverberator still cannot untangle multiple people speaking simultaneously. [Chapter 8: Speech Separation](08_speech-separation.md) next introduces non-Gaussian independent component analysis, spatial clustering, and neural separation to isolate overlapping talkers into distinct tracks.

---

> 📄 Page Info: 11 figures | [Back to Overview](00_overview.md)
