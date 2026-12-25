🌐 [简体中文](../chapters/15_target-extraction-diarization.md) ｜ **English**

> **Chapter 15 · Extended Topic IV (Target Extraction & Diarization)** | [Overview](00_overview.md) | Previous: [Chapter 14](14_spatial-wearable-arrays.md) | Next: [Appendix A](16_appendix-symbols-math.md) | Reference: [Appendix A](16_appendix-symbols-math.md) · [Appendix C](18_appendix-advanced-math.md)

---

## Chapter 15: Conditional Target Extraction, Multi-Channel Diarization, and Far-Field Multimodal Front-Ends

> **Dual-Track Reading Guide**: Unmarked subsections form the core track—walking from clue-conditioned TSE and dual-state losses through near-field distance bubbles, DER and spatial–spectral TS-VAD, audio–visual alignment and occlusion fallback, to deployment triage. Subsections marked `[★★ Advanced]` or `[★★★ Specialized]` house speaker-embedding backbones and AF conditioning, miniature-aperture WNG collapse, two-tap causal FIR verification, the single-label overlap lower bound, TS-VAD to GSS/MVDR covariance gating, and cascaded vs. joint meeting architectures; skip them on a first pass and return on demand.

<a name="sec-15-1"></a>

### 15.1 From Blind Separation to Clue-Driven Extraction: What Do We Actually Know About the Target?

#### Slot Ambiguity in Blind Separation and the Paradigm Shift to Conditional Extraction

Recalling [Chapter 8 §8.1](08_speech-separation.md#sec-8-1), Blind Source Separation (BSS) and Permutation Invariant Training (PIT) decompose a mixed recording into $K$ independent single-speaker streams without specifying "who the target is." On real smart glasses, automotive cabins, open-plan desks, or meeting terminals, unconditional blind separation meets three structural limits:

1. **Output slots lack a global identity anchor**: A two-second block separator may place Speaker A in Slot 1 and Speaker B in Slot 2 in one chunk, then swap them in the next; even after separation, the device still does not know which stream belongs to the active user.
2. **The active speaker count $K$ changes dynamically**: A meeting may have one talker for five minutes and suddenly jump to three overlapping voices. Fixed-$K$ networks ($K=2$ or $K=3$) often split unvoiced consonants into empty slots during solo speech, yet drop excess talkers whenever four people speak at once.
3. **Non-target speech wastes compute and bandwidth**: A smartwatch or directional hearing aid only needs the conversation partner in front of the wearer; reconstructing five background streams from neighboring restaurant tables is pure overhead.

**Target Speaker Extraction (TSE)** shifts the task from "separating everyone" to "given a prior clue $\mathcal C$ describing the target, extracting only the matching speech stream from the multi-channel mixture." The literature also calls this Target Speech Extraction; see the overview by [Žmolíková et al. (*IEEE Signal Processing Magazine* 2023)](https://doi.org/10.1109/MSP.2023.3240008).

Under this formulation, a conditional extractor must handle two regimes cleanly. When the target is speaking, it outputs an undistorted target waveform; when the target is silent and only bystanders speak, it outputs a quiet zero signal.

#### Physical Modalities of Five Target Clues and Summary of Abbreviations

In engineering practice, the prior clue $\mathcal C$ is not limited to a pre-recorded enrollment utterance. Any physical observable that distinguishes the target talker from surrounding interferers can be encoded into a conditioning vector. The table below compares five widely used clue modalities and their failure boundaries:

| Clue Modality | Physical Observable | Typical Application Scenarios | Core Failure Conditions |
|---|---|---|---|
| **Enrolled Voiceprint Clue** | Speaker embedding vector extracted from 3–10 s of enrollment speech | Personal mobile speakerphone, personalized voice assistant | Twins or similar vocal timbres, voice change due to a cold, whispered speech |
| **Spatial Angular Cone Clue** | Target azimuth and elevation interval $(\theta_0 \pm \Delta\theta)$ | Smart TV forward pickup, automotive driver/passenger zone separation | Interferer standing directly behind the target along the exact same line of sight |
| **Near-Field Distance Bubble Clue** | Radial range $r \le r_{\mathrm{bubble}}$ bounded by spherical wavefront curvature | Open-plan desk microphone, binaural smart glasses | Array aperture too small ($r \gg 2D^2/\lambda$) or low-frequency bands |
| **Visual Lip-Motion Clue** | Lip opening/closing and viseme temporal features inside a detected face bounding box | Video conferencing terminal, smart display with camera | Cup occluding the mouth, profile head turn, camera pipeline latency |
| **Semantic / Concept Prompt Clue** | Text label or acoustic event class embedding (e.g., [Semantic Hearing, UIST 2023](https://doi.org/10.1145/3586183.3606779)) | On-demand auditory scene pickup, binaural assistive listening devices | Multiple talkers belonging to the same broad category (e.g., two adult males) |

One practical selection rule stands out immediately: no single modality covers every interference geometry. Voiceprints resist co-directional interference yet falter on similar timbres or brief replies; spatial cones work for strangers yet cannot separate near and far talkers on the same ray; distance bubbles reject co-directional far interferers yet depend on aperture and wavelength; visual lip motion ignores reverberation yet fails under occlusion or camera lag. Modern front-ends therefore combine complementary cues with confidence-gated fallback.

![Figure 115: Comparison of conditional target speaker extraction (TSE) and multi-talker meeting front-end architectures](../figures_en/fig115_tse_multitalker_architectures.png)

Figure 115 links the two system threads of this chapter—single-target extraction and multi-talker meeting transcription—on a single architectural canvas:

- **Subplot (a) Clue-conditioned target extraction (FiLM + target-activity gate)**: The acoustic encoder maps the mixture $\mathbf X$ to features $\mathbf H$. The clue encoder maps a voiceprint, direction, lip-motion sequence, or distance cue to $\vec e$. FiLM conditions the acoustic features through $\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$, and the decoder estimates $\tilde{\vec s}$. The activity gate uses current acoustic evidence together with $\vec e$ to decide whether the target is speaking. Its output $\hat{\vec s}=g_{\mathrm{act}}\tilde{\vec s}$ can suppress bystander leakage during target pauses (§15.2).
- **Subplot (b) Three multi-talker meeting front-end paradigms**: When every participant must be transcribed, three main designs emerge—a modular cascade (`TS-VAD → GSS → single-speaker Automatic Speech Recognition, ASR`), end-to-end serialized decoding with `<sc>` speaker-change tokens (`SOT`), and diarization-conditioned Whisper using Frame-Level Diarization-Dependent Transformations (`FDDT`) inside `DiCoW`. Sections §15.4–§15.5 examine diarization and GSS mechanics, and §15.7 compares all three architectures quantitatively.

The abbreviations used throughout this chapter are summarized below for quick reference:

| Abbreviation | Full Term | Role in This Chapter |
|---|---|---|
| TSE | Target Speaker Extraction (also Target Speech Extraction) | Conditional extraction task recovering solely the target speech from a mixture given a target clue $\mathcal C$ |
| FiLM | Feature-wise Linear Modulation | Channel-wise affine modulation of backbone network features using clue-generated scaling and bias vectors |
| AF | Spatial Angle Feature | Enrollment-free spatial cue measuring average cosine agreement between observed IPD and target steering phase |
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | Energy ratio metric after orthogonal projection of the estimated waveform onto the ground-truth target direction, removing overall gain sensitivity |
| PIT | Permutation Invariant Training | Searching over all speaker-slot permutations before backpropagating multi-slot loss to resolve arbitrary track order |
| DER | Diarization Error Rate | Ratio of summed missed speech, false alarm, and speaker confusion durations to positive total reference speaker duration |
| EEND | End-to-End Neural Diarization | Formulating multi-speaker diarization directly as multi-label frame classification trained with permutation-invariant loss |
| EDA | Encoder–Decoder Attractors | Sequential decoder module generating a variable number of speaker attractors to remove fixed output-head speaker caps |
| TS-VAD | Target-Speaker Voice Activity Detection | Conditioning on candidate speaker representations to output independent frame-level activity posteriors for each speaker in parallel |
| GSS | Guided Source Separation | Using speaker activity timestamps to constrain spatial mixture models and mask estimation, driving beamforming extraction |
| SOT | Serialized Output Training | Concatenating overlapping multi-speaker transcripts ordered by speech onset via special speaker-change tokens for single-decoder output |
| DiCoW | Diarization-Conditioned Whisper | Conditional transcription architecture injecting frame-level speaker activity masks directly into pretrained foundation encoder layers |

<a name="sec-15-2"></a>

### 15.2 Conditional Feature Modulation and Singular Losses When the Target Is Absent

#### Injecting Clue Vectors into the Feature Backbone: FiLM Affine Modulation and Cross-Attention

How can one shared set of backbone weights switch targets simply by changing a clue vector $\vec e$? Picture the real feature map emitted by backbone layer $\ell$, $\mathbf H \in \mathbb{R}^{C \times T}$ ($C$ channels across $T$ frames; 2D TF tensors $\mathbb{R}^{C \times F \times T}$ are conditioned identically along axis $C$), as a bank of learned acoustic filters—some tuned to low pitch harmonics, others to formants or spatial phase cues.

Think of conditioning as wiring a **mixing-console fader panel** driven by a static clue vector $\vec e = g_{\mathrm{clue}}(\mathcal C) \in \mathbb{R}^D$ or lip-motion sequence $\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{D \times T_{\mathrm{v}}}$:

- **Concat** acts like adding a fixed voltage offset to the bus—one linear layer cannot push individual channel volume faders up or down;
- **FiLM** acts like motorized per-channel faders ($\gamma_c$) plus threshold trims ($\beta_c$) that boost target-speaker harmonic channels and mute interferers;
- **Cross-Attention** acts like a live sound engineer watching the speaker's lips at every audio frame and pulling the matching channel faders in real time.

![Figure 175: Comparison of three conditional feature injection mechanisms: Concat, FiLM, and Cross-Attention](../figures_en/fig175_tse_concat_film_crossattn.png)

Figure 175 contrasts the three tensor paths before the equations: **Panel (a)** Concat only adds a constant offset $\mathbf W_e\vec e\vec 1_T^\top$ to $\mathbf W_H\mathbf H$; **Panel (b)** FiLM scales each channel directly via $\vec\gamma(\vec e)\odot\mathbf H$ like programmable faders; **Panel (c)** Cross-Attention aligns time-varying lip frames softly via $\operatorname{softmax}(\mathbf K^\top\mathbf Q/\sqrt{d_k})$, trading higher $\mathcal O(T\cdot T_{\mathrm{v}})$ cost and lag sensitivity for dynamic alignment.

Using matrix multiplication, the Hadamard element-wise product $\odot$ ([Appendix C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) and [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1), N3), and the chain rule, let us trace the forward tensor shapes and backward gradients of all three mainstream conditioning operators:

1. **Feature Concatenation (Concat + Linear)**: Used in VoiceFilter ([Wang et al., Interspeech 2019](https://arxiv.org/abs/1810.04826)). Replicating $\vec e \in \mathbb{R}^D$ across $T$ frames forms $\vec e\,\vec 1_T^\top \in \mathbb{R}^{D \times T}$, which stacks with $\mathbf H \in \mathbb{R}^{C \times T}$ into a $(C+D)\times T$ tensor before linear projection $[\mathbf W_H,\ \mathbf W_e] \in \mathbb{R}^{C \times (C+D)}$ and bias $\vec b \in \mathbb{R}^C$:

$$\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\,\vec 1_T^\top+\vec b.$$

Notice what happens mathematically: before the next nonlinearity, a linear layer after concatenation only adds a **feature-independent shift $\mathbf W_e\vec e$** to $\mathbf W_H\mathbf H$. Its Jacobian $\partial\mathbf Z_{\mathrm{cat}}/\partial\mathbf H = \mathbf W_H$ does not depend on $\vec e$, so one layer cannot directly rescale channel gains and must rely on deeper nonlinearities to suppress interferers.

2. **Feature-wise Linear Modulation (FiLM)**: Proposed by [Perez et al. (AAAI 2018)](https://arxiv.org/abs/1709.07871) and closely related to SpeakerBeam's multiplicative adaptation ([Žmolíková et al., IEEE JSTSP 2019](https://doi.org/10.1109/JSTSP.2019.2922820)). Two lightweight linear layers map $\vec e \in \mathbb{R}^D$ to channel-wise scaling $\vec\gamma \in \mathbb{R}^C$ and bias $\vec\beta \in \mathbb{R}^C$:

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\\
\vec\beta&=\mathbf W_\beta\vec e+\vec b_\beta.
\end{aligned}\tag{15-1}$$

Here $\mathbf W_\gamma, \mathbf W_\beta \in \mathbb{R}^{C \times D}$ and $\vec b_\gamma, \vec b_\beta \in \mathbb{R}^C$. Broadcasting $\vec\gamma$ and $\vec\beta$ along axis $T$ yields the modulated map $\mathbf Z \in \mathbb{R}^{C \times T}$:

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\\
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

Applying the chain rule to any training loss $\mathcal L$ reveals FiLM's paired forward and backward control:

$$\begin{aligned}
\frac{\partial Z_{c,t}}{\partial H_{c,t}}&=\gamma_c,\\
\frac{\partial\mathcal L}{\partial\gamma_c}
&=\sum_{t=0}^{T-1}\frac{\partial\mathcal L}{\partial Z_{c,t}}\,H_{c,t},\\
\frac{\partial\mathcal L}{\partial\beta_c}
&=\sum_{t=0}^{T-1}\frac{\partial\mathcal L}{\partial Z_{c,t}}.
\end{aligned}$$

In the forward pass, $\gamma_c>1$ amplifies the input feature and $\gamma_c<0$ flips its sign. At $\gamma_c=0$, the output is $Z_{c,t}=\beta_c$. For example, with $\beta_c=1$, the channel still outputs $1$ after a ReLU. A negative bias requires the scaled feature $\gamma_c H_{c,t}$ to exceed $-\beta_c$ before the ReLU activates.

In the backward pass, $\partial Z_{c,t}/\partial H_{c,t}=\gamma_c$ also scales the gradient on this path, which vanishes when $\gamma_c=0$. The gradient of $\gamma_c$ can still learn the scaling factor from the inner product between the upstream gradient and $H_{c,t}$. Initializing $\vec\gamma=\vec 1_C$ and $\vec\beta=\vec 0_C$ gives the identity $\mathbf Z=\mathbf H$, so the block can be added to a pretrained backbone without changing its initial output.

3. **Cross-Modal Cross-Attention**: When cues vary over time—such as a $T_{\mathrm{v}}$-frame lip sequence $\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{D \times T_{\mathrm{v}}}$ or frame-level enrollment—static $\vec\gamma, \vec\beta$ cannot track frame-by-frame motion. Audio queries $\mathbf Q = \mathbf W_Q\mathbf H \in \mathbb{R}^{d_k \times T}$ attend to clue keys $\mathbf K = \mathbf W_K\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{d_k \times T_{\mathrm{v}}}$ and values $\mathbf V = \mathbf W_V\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{C \times T_{\mathrm{v}}}$:

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

Readers accustomed to standard Transformer textbooks sometimes pause at the matrix order in Eq. (15-3): many papers store frames along **rows** ($\mathbf Q_{\mathrm{row}}\in\mathbb R^{T\times d_k}, \mathbf K_{\mathrm{row}}\in\mathbb R^{T_{\mathrm v}\times d_k}, \mathbf V_{\mathrm{row}}\in\mathbb R^{T_{\mathrm v}\times C}$) and write $\operatorname{softmax}_{\mathrm{row}}(\mathbf Q_{\mathrm{row}}\mathbf K_{\mathrm{row}}^\top/\sqrt{d_k})\mathbf V_{\mathrm{row}}$. Because this chapter stores frames along **columns** ($\mathbf Q=\mathbf Q_{\mathrm{row}}^\top, \mathbf K=\mathbf K_{\mathrm{row}}^\top, \mathbf V=\mathbf V_{\mathrm{row}}^\top$), taking the transpose of the row-major form produces $\mathbf V\operatorname{softmax}_{\mathrm{col}}(\mathbf K^\top\mathbf Q/\sqrt{d_k})$ identically.

The score matrix $\mathbf S=\mathbf K^\top\mathbf Q/\sqrt{d_k}$ has shape $T_{\mathrm{v}}\times T$. If all query and key components are independent with mean $0$ and variance $1$, the dot product has variance $d_k$ and the scaled score has variance $1$. This model explains how scaling can reduce softmax saturation in high dimensions. See [Vaswani et al., 2017, §3.2.1](https://papers.neurips.cc/paper/7181-attention-is-all-you-need.pdf#page=4).

Apply softmax down each column of $\mathbf S$ to obtain the weight matrix $\mathbf A$. Each audio frame assigns weights that sum to $1$ across valid cue frames. A minimal two-frame check ($C=1, d_k=1$) makes the weighting concrete: with cue keys $\mathbf K=[1, 0]$, values $\mathbf V=[10, 2]$, and audio query $q=2$, the score column is $\mathbf K^\top q/\sqrt{1}=[2, 0]^\top$; applying column-wise softmax yields weights $[e^2/(e^2+1),\,1/(e^2+1)]^\top\approx[0.881, 0.119]^\top$, so the fused value $\mathbf V\vec a\approx 10\times 0.881 + 2\times 0.119 \approx 9.05$ locks onto the matching first cue frame.

In live inference, mask cue frames that have not arrived by decision time by **setting their pre-softmax score to $-\infty$ rather than $0$**: only $e^{-\infty}=0$ zeroes out a future frame's weight, whereas setting the score to $0$ leaves $e^0=1$ competing for positive weight (in the two-frame example above, zeroing Frame 2's score still lets it claim $11.9\%$ weight, whereas $-\infty$ drives the weights cleanly to $[1, 0]^\top$). A single valid frame gets weight $1$. If none is valid, set that column's fusion residual to zero and use the audio features alone. Add $\mathbf V\mathbf A\in\mathbb R^{C\times T}$ back to $\mathbf H$. See [§15.6](#sec-15-6) for when a video frame becomes available.

The table below contrasts all three conditioning operators across tensor formulas, compute cost, modulation mechanics, and failure modes:

| Fusion Method | Core Operation & Output Shape | Parameters & Complexity | Feature/Gradient Intuition & Failure Modes |
|---|---|---|---|
| **Concat** | $\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b \in \mathbb{R}^{C\times T}$ | Params $C(C+D)+C$; cost $\mathcal O\bigl(C(C+D)T\bigr)$ | Adds a feature-independent bias with $\partial\mathbf Z/\partial\mathbf H=\mathbf W_H$; bias loses authority when input amplitude grows ([E15-15](#e15-15)) |
| **FiLM** | $\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e) \in \mathbb{R}^{C\times T}$ | Params $2C(D+1)$; cost $\mathcal O(CT+CD)$ | Rescales channels and gradients via $\gamma_c$. A large additive bias can change the channel contrast when the input is quiet. |
| **Cross-Attention** | $\mathbf H+\mathbf V\operatorname{softmax}(\mathbf K^\top\mathbf Q/\sqrt{d_k}) \in \mathbb{R}^{C\times T}$ | Params $d_k(C+D)+CD$; attention core $\mathcal O\bigl(TT_{\mathrm{v}}(d_k+C)\bigr)$, plus linear projections | Dynamically re-weights time-varying keys/values per audio frame for lip or raw enrollment alignment; high $TT_{\mathrm{v}}$ cost and lag sensitivity |

A two-channel single-frame check highlights the contrast directly: take $\vec h = [2.0, -1.0]^\top$, whose channel power ratio is $2^2/(-1)^2 = 4.0$ ($+6.02\ \mathrm{dB}$). Adding bias $\vec\beta = [0.1, 0.0]^\top$ barely shifts the ratio to $4.41$, whereas FiLM scaling $\vec\gamma = [0.2, 1.5]^\top$ flips the output to $[0.4, -1.5]^\top$ with ratio $0.071$ ($-11.48\ \mathrm{dB}$, a $17.50\ \mathrm{dB}$ reversal) that survives $10\times$ gain changes (full check in [E15-15](#e15-15)).

Each operator still faces clear scope boundaries: static FiLM breaks down on frame-varying cues or mid-chunk talker switches, whereas cross-attention stalls under tight memory budgets or severe audio–visual lag. In practice, static voiceprints and fixed angular cones favor lightweight FiLM, while frame-synchronized lip motion or unpooled enrollment calls for cross-attention or time-varying FiLM.

#### Speaker Embedding Backbones (x-vector / ECAPA-TDNN / WavLM) and Spatial Angle-Feature Conditioning [★★ Advanced]

The discriminative power of a static voiceprint $\vec e = g_{\mathrm{clue}}(\mathcal C)$ sets a practical ceiling on conditional extraction. Speaker encoders have progressed through four main generations:

1. **d-vector (deep frame-averaged embedding)**: Early neural speaker representations feed frame-level mel spectra into a deep neural network (DNN) or recurrent backbone and average the final hidden activations across time into one unit-normalized vector. While simple, uniform averaging is sensitive to silent frames and phonetic content on short clips.
2. **x-vector (TDNN with statistics pooling)**: [Snyder et al. (ICASSP 2018)](https://doi.org/10.1109/ICASSP.2018.8461375) stack Time-Delay Neural Network (TDNN) layers for multi-frame context and concatenate utterance-wide mean and standard deviation (statistics pooling), improving robustness to duration and noise.
3. **ECAPA-TDNN (channel attention and multi-scale aggregation)**: Standing for Emphasized Channel Attention, Propagation and Aggregation in TDNN, [Desplanques et al. (Interspeech 2020)](https://arxiv.org/abs/2005.07143) add multi-scale Res2Net branches, Squeeze-and-Excitation (SE) recalibration, and channel-dependent attentive statistics pooling, focusing on voiced frames carrying formant and pitch identity.
4. **Self-supervised speech backbones (e.g., WavLM)**: [Chen et al. (IEEE JSTSP 2022)](https://doi.org/10.1109/JSTSP.2022.3188113) pretrain with simulated overlap and noise mixing; weighted multi-layer WavLM features improve robustness under low-SNR or noisy enrollment.

**What matters when enrollment speech is short?** A clip with few phonemes makes pooled embeddings sensitive to spoken content; active speech duration and recording-channel match also matter. In [SpeakerBeam (2019, §VIII-C and Fig. 10)](https://doi.org/10.1109/JSTSP.2019.2922820) on WSJ0-2mix ($0.5$–$8\ \mathrm{s}$ enrollment crops), about $1\ \mathrm{s}$ approached longer enrollment and $0.5\ \mathrm{s}$ still raised average SDR over the mixture, though the authors note that this trend depends on training data. Because similar voices can still trigger wrong-speaker extraction, target–interferer confusion should be measured separately.

To narrow the representation mismatch between speaker encoder and separator, time-domain models adopt distinct designs. **Time-Domain SpeakerBeam** ([Delcroix et al., ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9054683)) relies on time-domain encoding with multiplicative speaker adaptation, whereas **SpEx+** ([Ge et al., Interspeech 2020](https://arxiv.org/abs/2005.04686)) shares multi-scale encoders across mixture and enrollment branches and adds a speaker-classification loss.

For an **unregistered stranger** at known azimuth $\theta_0$, a multi-microphone front-end can construct a **Spatial Angle Feature (AF)** directly. Under [Chapter 3, §3.1](03_array-geometry.md#sec-3-1) and Eqs. (15-10)–(15-11), let bin $k$ have frequency $f_k$ so pair $(p,q)$ has theoretical phase difference $\Delta\phi_{pq}(\theta_0, k) = +\frac{2\pi f_k}{c}(x_p - x_q)\sin\theta_0$. Following book convention N5, this chapter standardizes STFT indexing to $[k, \ell]$ (frequency bin $k$, frame $\ell$) and indexes speakers by $s$ or $c$. Writing $X_p = X_p[k, \ell]$, the angle $\angle(X_p X_q^*)$ is the observed Inter-channel Phase Difference (IPD), giving $AF[k, \ell] \in [-1, +1]$:

$$\begin{aligned}
AF[k,\ell]=\frac{1}{|\mathcal P|}\sum_{(p,q)\in\mathcal P}
\cos\Bigl(&\angle(X_p X_q^*)\\
&-\Delta\phi_{pq}(\theta_0,k)\Bigr).
\end{aligned}$$

When direct sound arrives from $\theta_0$, the observed and predicted phase differences agree and $AF[k,\ell]\to +1$. The score measures phase agreement at a frequency. Use it with spectral or voiceprint evidence, because an off-target source can have a similar or identical phase difference.

Check one $4\ \mathrm{cm}$ microphone pair at $c=343\ \mathrm{m/s}$. Put the target and interferer at $+90^\circ$ and $-90^\circ$; their sine difference is $\sin(+90^\circ)-\sin(-90^\circ)=2$, so substituting into $\Delta\phi=\frac{2\pi fd}{c}\Delta(\sin\theta)$ yields a phase mismatch of magnitude $2\times\frac{2\pi fd}{c}=4\pi f(0.04)/343$. This pair exposes the twin limits of pure phase cues—**blurred at low frequencies, aliased at high frequencies**: at $250\ \mathrm{Hz}$ the wavelength greatly exceeds the $4\ \mathrm{cm}$ spacing, leaving a phase gap of only $\approx 0.366\ \mathrm{rad}$ whose cosine is $\approx 0.934$, barely separated from $+1$; at $4287.5\ \mathrm{Hz}$ the mismatch wraps full circle to $2\pi$, so both opposite directions score $+1$, matching the spatial aliasing analyzed in [Chapter 3](03_array-geometry.md).

To organize recent conditional-extraction architectures clearly, trace a three-step **problem evolution axis** before mapping the six models onto it:

1. **Removing mandatory voiceprint enrollment**: binary angular windows (`Cone of Silence`) unlock stranger extraction, expanding to arbitrary 3D zones (`ReZero`) and text-prompted binaural filtering (`Semantic Hearing`);
2. **Exploiting reverberant multi-mic spatial geometry**: interleaved narrow-band and cross-band spatial attention (`SpatialNet`) unifies separation, denoising, and dereverberation;
3. **Fixing short-enrollment bottlenecks and edge latency**: frame-level enrollment cross-attention (`USEF-TSE`) skips pooled embeddings, while band-split recurrent networks (`pBSRNN`) shrink streaming edge compute.

| Representative Method | Clue & Input Modality | Core Mechanism | Typical Use Case & Strength |
|---|---|---|---|
| **Cone of Silence** ([NeurIPS 2020](https://arxiv.org/abs/2010.06007)) | Multi-mic angular window | Coarse-to-fine binary angular search locking onto sources | Enrollment-free spatial extraction with unknown talker count |
| **Semantic Hearing** ([ACM UIST 2023](https://doi.org/10.1145/3586183.3606779)) | Binaural audio + text/class prompt | $\sim 6.6\ \mathrm{ms}$ causal binaural model preserving ITD/ILD | On-demand wearable scene filtering with natural spatial cues |
| **ReZero** ([IEEE/ACM TASLP 2024](https://doi.org/10.1109/TASLP.2024.3393713)) | Multi-mic + custom 3D region | Encodes arbitrary 3D spatial zones into region queries | Flexible 3D pickup and exclusion zones in open spaces |
| **SpatialNet** ([IEEE/ACM TASLP 2024](https://doi.org/10.1109/TASLP.2024.3357036)) | Multi-channel complex STFT | Interleaved narrow-band and cross-band spatial attention | Joint separation, denoising, and dereverberation in reverberant rooms |
| **USEF-TSE** ([IEEE TASLP 2025](https://arxiv.org/abs/2409.02615)) | Mixture + raw enrollment speech | Frame-level cross-attention aligning mixture and enrollment | Bypasses fixed-length pooling bottlenecks for short enrollment |
| **pBSRNN** ([Yu et al., Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-1433)) | Mixture + voiceprint condition | Personalized band-split recurrent backbone | Low-complexity continuous streaming target extraction on edge devices |

Two selection rules follow directly: when calibrated array geometry is available and speakers are unregistered, spatial models such as `SpatialNet` or region-conditioned networks maximize multi-microphone degrees of freedom; when voiceprints drive an edge device with tight latency or short enrollment, weigh frame-aligned conditioning (`USEF-TSE`) against compact streaming backbones (`pBSRNN`).

#### Why Standard SI-SDR Suffers a 0/0 Singularity When the Target Is Silent

Target speaker extraction differs from blind separation in one subtle training requirement: within $2\ \mathrm{s}$–$4\ \mathrm{s}$ chunks cut from long conversations, **the target speaker may remain silent throughout**, so the reference waveform is identically zero ($\vec s_{\mathrm{ref}} = \vec 0 \in \mathbb{R}^N$) while background interferers stay active ($\vec x \ne \vec 0$). Recalling Scale-Invariant SDR (SI-SDR, [Le Roux et al., ICASSP 2019](https://arxiv.org/abs/1811.02508)) from [Chapter 8 §8.5](08_speech-separation.md#sec-8-5), write out its orthogonal projection to locate the singularity explicitly:

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}
{\|\vec s_{\mathrm{ref}}\|_2^2},\\
\vec s_{\mathrm{proj}}&=\alpha\vec s_{\mathrm{ref}},\\
\vec e_{\mathrm{noise}}&=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(
\frac{\|\vec s_{\mathrm{proj}}\|_2^2}
{\|\vec e_{\mathrm{noise}}\|_2^2}
\right).\tag{15-5}$$

Here $\hat{\vec s}, \vec s_{\mathrm{ref}} \in \mathbb{R}^N$ are the extractor output and clean target reference. Substituting $\vec s_{\mathrm{ref}} = \vec 0$ into Eqs. (15-4) and (15-5) exposes two structural failures:

1. **Vanishing projection axis ($0/0$ singularity)**: SI-SDR projects $\hat{\vec s}$ onto the reference line spanned by $\vec s_{\mathrm{ref}}$. When the target is silent ($\vec s_{\mathrm{ref}} = \vec 0$), **that coordinate axis disappears**, making both numerator and denominator zero ($\alpha = 0/0$) and injecting `NaN` gradients into training.
2. **Scale invariance vs. silence fidelity**: Even patching $\varepsilon > 0$ fails physically—overall loudness scaling is harmless during target speech, but bystander bleed during silence must be penalized against a level-adaptive **relative safety airbag** anchored to mixture energy.

#### Dual-State Energy-Floor Loss and Single-Speaker Over-Splitting Bypass Protection

To reconcile target-active waveform fidelity with target-silent suppression under one criterion, conditional extractors use a **Dual-State TSE Loss** switched by a reference-energy threshold $\varepsilon_s \ge 0$; see [Borsdorf et al. (Interspeech 2021)](https://doi.org/10.21437/Interspeech.2021-1939) and [Delcroix et al. (Interspeech 2022)](https://doi.org/10.21437/Interspeech.2022-11252) on target-absent silence constraints and false-alarm evaluation.

Let $\tau_{\mathrm{floor}} > 0$ be the silent-state relative mixture floor (typically $10^{-3}$, targeting $-30\ \mathrm{dB}$ below mixture power) and set $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$. The dual-state loss $\mathcal L_{\mathrm{dual}}$ is defined as:

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}
{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s.
\end{cases}\tag{15-6}$$

Substituting $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$ back into the silent branch ($\|\vec s_{\mathrm{ref}}\|_2^2 \le \varepsilon_s$, $\|\vec x\|_2^2 > 0$) gives:

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(
1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}
\right)\ge 0.\tag{15-7}$$

Differentiating Eq. (15-7) via the chain rule—using $\log_{10}(u) = \ln(u)/\ln 10$ and $\nabla_{\hat{\vec s}}\|\hat{\vec s}\|_2^2 = 2\hat{\vec s}$—gives the exact gradient:

$$\begin{aligned}
\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{absent}}
&=\frac{10}{\ln 10}\cdot\frac{1}{1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}}\cdot\frac{2\hat{\vec s}}{E_{\mathrm{floor}}}\\
&=\frac{20}{\ln 10}\frac{\hat{\vec s}}{E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2}.
\end{aligned}$$

Two properties follow directly from this gradient:

- **Smooth global minimum, exploding-gradient guard, and relative safety airbag**: The "$1+$" inside Eq. (15-7) is essential—dropping it to $10\log_{10}(\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}})$ would send the loss to $-\infty$ and blow up the gradient ($\propto \hat{\vec s}/\|\hat{\vec s}\|_2^2$) as $\hat{\vec s}\to\vec 0$. With "$1+$" in place, ideal silence $\hat{\vec s} = \vec 0$ reaches the global minimum $\mathcal L_{\mathrm{absent}} = 0\ \mathrm{dB}$ with zero gradient, while $E_{\mathrm{floor}} = \tau_{\mathrm{floor}}\|\vec x\|_2^2$ acts like a level-adaptive **safety airbag** keeping the dB penalty invariant to overall recording gain. Applying the AM–GM inequality $a^2+b^2\ge 2ab$ to $a=\sqrt{E_{\mathrm{floor}}}$ and $b=\|\hat{\vec s}\|_2$ bounds the gradient norm globally:

  $$\begin{aligned}
  E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2&\ge 2\sqrt{E_{\mathrm{floor}}}\,\|\hat{\vec s}\|_2,\\
  \bigl\|\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{absent}}\bigr\|_2
  &=\frac{20}{\ln 10}\frac{\|\hat{\vec s}\|_2}{E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2}
  \le\frac{10}{\ln 10\sqrt{E_{\mathrm{floor}}}},
  \end{aligned}$$

  with equality at $\|\hat{\vec s}\|_2=\sqrt{E_{\mathrm{floor}}}$, preventing gradient explosion near silence.

**Real-Voice Conditional TSE Clinic (G12 Part 1 — 1.5 s Target Silence Leakage)**: Across these three $16\ \mathrm{kHz}$, $4.0\ \mathrm{s}$, common-gain real Mandarin speech clips, only the male interferer speaks during $0$–$1.5\ \mathrm{s}$ while the target female stays completely silent until $1.5\ \mathrm{s}$:

| Real-Voice Clip | Extraction Loss | Measured 0–1.5 s Silence RMS | What to Listen For |
|---|---|---|---|
| 1. [Mixture (Target Silent 0–1.5 s)](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | Raw dual-talker input | **$-17.08\ \mathrm{dBFS}$** | Male interferer speaks alone before target female enters at $1.5\ \mathrm{s}$ |
| 2. [Silence-Floor Dual-State TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Eq. (15-6) dual-state floor loss | **$-71.06\ \mathrm{dBFS}$** | Clean silence through $0$–$1.5\ \mathrm{s}$; full female onset at $1.5\ \mathrm{s}$ |
| 3. [Pure SI-SDR Pathology](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | Scale-invariant SI-SDR alone | **$-33.45\ \mathrm{dBFS}$** | Audible male interferer leaks through the silent $0$–$1.5\ \mathrm{s}$ window |

In Fig. 115(a), the decoder passes its initial estimate $\tilde{\vec s}$ to a target-activity gate. The gate uses the cue $\vec e$ to identify the target and current acoustic evidence to detect speech. A fixed enrollment cue stays the same while the target pauses. Equations (15-6)–(15-7) supervise the final waveform. Separate target-activity labels can train the gate to stay near $1$ during target speech and near $0$ during pauses.

A frequent failure mode dual to target silence in two-slot front-ends is **unvoiced consonant Over-Splitting during solo speech**. When only one talker speaks, a two-output separator often puts voiced vowels in the primary slot $\vec y_1$ while diverting high-frequency fricatives (`/s/`, `/f/`, `/ɕ/`) into the secondary slot $\vec y_2$, leaving the primary output muffled.

Post-processing prevents this with a **zero-overlap energy-ratio bypass decision**, comparing the secondary-to-primary energy ratio $R_{21,\mathrm{dB}}$ against a threshold $\eta_{\mathrm{dB}}$ (typically $-18\ \mathrm{dB}$ to $-15\ \mathrm{dB}$):

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(
\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\\
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

When $R_{21,\mathrm{dB}} < \eta_{\mathrm{dB}}$, the energy threshold triggers a merge $\vec y_1 + \vec y_2$ or a switch to single-stream enhancement. If the secondary slot contains mis-split fricatives and the two waveforms have compatible gain, polarity, and timing, summing can restore their energy. This is a heuristic. With summation and a $-18\ \mathrm{dB}$ threshold, a genuine second speaker $20\ \mathrm{dB}$ below the primary slot would also be merged into it.

#### Worked Example 15-1: Hand Calculation of FiLM Modulation, Silent-Segment Singularity, and Dual-State Loss

Using tiny arrays amenable to mental arithmetic, we walk through Eqs. (15-2) and (15-5)–(15-8) end to end (matching `film_conditioning`, `tse_dual_state_loss`, and `zero_overlap_bypass_decision`).

**1. FiLM channel modulation.** Let a two-channel, three-frame feature map $\mathbf H$ have Row 1 $[1.0, -0.5, 2.0]$ and Row 2 $[0.5, 1.5, -1.0]$, with $\vec\gamma = [2.0, 0.5]^\top$ and $\vec\beta = [-0.5, 0.25]^\top$. By Eq. (15-2), scaling Row 1 by $2.0$ and subtracting $0.5$ gives $[1.5, -1.5, 3.5]$; scaling Row 2 by $0.5$ and adding $0.25$ gives $[0.5, 1.0, -0.25]$, forming $\mathbf Z$.

**2. Dual-state loss for target-active vs. target-silent segments.** Take four-sample orthogonal vectors: clean target $\vec s_{\mathrm{ref}} = [1, 1, -1, -1]^\top$ (energy $4$) and interferer $\vec v = [1, -1, 1, -1]^\top$ ($\vec s_{\mathrm{ref}}^\top\vec v = 0$, energy $4$), with $\tau_{\mathrm{floor}} = 10^{-3}$ and $\varepsilon_s = 10^{-8}$:

- **Case A (Target present)**: Mixture $\vec x = \vec s_{\mathrm{ref}} + \vec v = [2, 0, 0, -2]^\top$ (energy $8$); output $\hat{\vec s} = 0.5\vec s_{\mathrm{ref}} + 0.05\vec v$. Because $\|\vec s_{\mathrm{ref}}\|_2^2 = 4 > 10^{-8}$, the active branch yields $\hat{\vec s}^\top\vec s_{\mathrm{ref}} = 2.0$, $\alpha = 0.5$, $\|\vec s_{\mathrm{proj}}\|_2^2 = 1.0$, and $\|\vec e_{\mathrm{noise}}\|_2^2 = 0.01$. Equation (15-5) gives $+20.0\ \mathrm{dB}$, so $\mathcal L_{\mathrm{dual}} = -20.0\ \mathrm{dB}$ despite the halved output gain.
- **Case B (Target silent)**: Set $\vec s_{\mathrm{ref}} = [0, 0, 0, 0]^\top$ and $\vec x = \vec v$ (energy $4$). Standard SI-SDR hits $0/0$ in Eq. (15-4), whereas Eq. (15-7) uses $E_{\mathrm{floor}} = 0.004$ across three leakage levels:

    - Ideal silence $\hat{\vec s} = \vec 0$: energy $0$, $\mathcal L_{\mathrm{dual}} = 0.0\ \mathrm{dB}$;
    - Roughly one-tenth mixture leakage (specifically $9.9\%$, i.e., $\hat{\vec s} = \sqrt{0.099}\,\vec v$ with $\|\hat{\vec s}\|_2^2 = 0.396$, chosen so the ratio $0.099/0.001 = 99$ makes the log argument an exact round $1 + 99 = 100$): $\mathcal L_{\mathrm{dual}} = +20.0\ \mathrm{dB}$;
    - Full pass-through $\hat{\vec s} = \vec x$ (energy $4$): penalty climbs to $10\log_{10}(1001) \approx +30.00\ \mathrm{dB}$.

**3. Takeaway and validity boundary.** Dual-state loss eliminates silent-segment division by zero and penalizes leakage on one consistent dB scale. Its validity boundary is reference-label purity: if whispered speech is mislabeled as zero or neighbor crosstalk leaks into the close-talk reference so $\|\vec s_{\mathrm{ref}}\|_2^2 > \varepsilon_s$, the switch enters the wrong branch. Training pipelines therefore gate close-talk references across channels before labeling.

![Figure 80: Feature modulation, silent-state loss, and single-speaker bypass protection in conditional target speaker extraction](../figures_en/fig80_tse_conditioning_modes.png)

Figure 80 summarizes the quantitative behavior of all four conditional-extraction mechanisms:

- **Subplot (a) Features before and after FiLM modulation**: Frame index $t \in \{0, 1, 2\}$ versus dimensionless activation. Solid red squares (modulated Channel 1) double the span of dashed blue circles and shift down by $0.5$, while dash-dotted purple diamonds (modulated Channel 2) halve the span of dotted green triangles and shift up by $0.25$.
- **Subplot (b) Dual-state energy-floor penalty during silence**: Leakage-to-mixture energy ratio (dB) versus target-absent loss $\mathcal L_{\mathrm{absent}}$ (dB) for $\tau_{\mathrm{floor}}=10^{-4},10^{-3},10^{-2}$. With $r=\|\hat{\vec s}\|_2^2/(\tau_{\mathrm{floor}}\|\vec x\|_2^2)$, the slope of $10\log_{10}(1+r)$ against the dB axis is $r/(1+r)$: near zero at low leakage, $1/2$ at the floor ($r=1$), and approaching $1\ \mathrm{dB/dB}$ far above the floor.
- **Subplot (c) Amplitude scale invariance when target is active**: Scaling factor $\alpha \in [0.2, 2.2]$ versus loss or relative error (dB). Solid blue ($-\mathrm{SI\text{-}SDR}$) stays flat at $-20.0\ \mathrm{dB}$. For $\hat{\vec s} = \alpha(\vec s_{\mathrm{ref}} + 0.1\vec v)$ with orthogonal equal-norm vectors, the dashed orange Normalized Mean Squared Error (NMSE) is $10\log_{10}(1.01\alpha^2 - 2\alpha + 1)$: setting its continuous derivative $2.02\alpha - 2 = 0$ locates the true minimum at $\alpha = 100/101$ (NMSE $= 1/101 \approx -20.04\ \mathrm{dB}$), whereas the displayed $0.05$-step grid hits its minimum sample at $\alpha = 1.0$ ($-20.0\ \mathrm{dB}$). Moving away from unity quickly inflates NMSE, crossing $0\ \mathrm{dB}$ at $\alpha = 2/1.01 \approx 1.98$ and reaching $+1.73\ \mathrm{dB}$ at $\alpha = 2.2$.
- **Subplot (d) Zero-overlap bypass threshold**: Secondary-to-primary energy ratio $R_{21,\mathrm{dB}}$ (dB) versus secondary-slot state ($0$ merge bypass, $1$ keep separated) around the dashed red $-18\ \mathrm{dB}$ threshold. Solo fricative leakage ($-20\ \mathrm{dB}$, green circle) triggers merge recovery, while genuine two-speaker overlap ($-6.02\ \mathrm{dB}$, blue square) keeps dual-stream separation.

<a name="sec-15-3"></a>

### 15.3 When Far-Field Angles Fail: Near-Field Spherical Waves and Acoustic Distance Bubbles

#### Spherical-Wave Steering Vectors and the Fresnel Near-Field Range Criterion

Imagine an open-plan desk or noisy café where a user speaks $r_1 = 0.40\ \mathrm{m}$ in front of a desktop or smart-glasses array, while a colleague talks loudly directly behind them at $r_2 = 4.00\ \mathrm{m}$. Both share broadside azimuth $\theta = 0^\circ$. Recalling [Chapter 5 §5.1](05_beamforming.md#sec-5-1), far-field plane-wave beamformers see only arrival angle $\theta$, so both steering vectors coincide and angular beamforming cannot reject the distant co-directional talker.

Near-field **wavefront curvature** supplies a cue for distinguishing sources in the same direction. At a given frequency and aperture, a nearby source can produce measurable nonlinear path differences across the array. The three-microphone model below uses these differences to preserve a chosen near point while attenuating a distant source in the same direction. Wearable studies have tested two distinct tasks. Sound Bubbles used headset microphones and a neural network to select sounds within a programmable radius. ClearBuds used synchronized earbud microphones and a dual-channel network to enhance the wearer's own near-mouth speech. [Sound Bubbles, 2024](https://doi.org/10.1038/s41928-024-01276-z) and [ClearBuds, 2022](https://doi.org/10.1145/3498361.3538933).

In [Chapter 0 §0.2.1](00_math-foundations.md#sec-0-2-1) and [Chapter 2 §2.2.2](02_basics-signal-model.md#sec-2-2-2) (with full 3D near-field steering in [Chapter 2 §2.7](02_basics-signal-model.md#sec-2-7)), the second-order spherical path expansion tested when curvature can be ignored; here we turn that boundary around and **exploit curvature to separate ranges along the same ray**. Place an $M$-element Uniform Linear Array (ULA) symmetrically along the $x$-axis with microphone $m$ at $(x_m, 0)$, center at $(0, 0)$, and total aperture $D = \max_m x_m - \min_m x_m$. Measuring azimuth $\theta \in [-\pi/2, \pi/2]$ from broadside $+y$ toward $+x$, a point source at $(r\sin\theta, r\cos\theta)$ lies at Euclidean distance $r_m(r, \theta)$ from microphone $m$:

$$\begin{aligned}
r_m(r,\theta)&=\sqrt{(r\sin\theta-x_m)^2+(r\cos\theta)^2}\\
&=\sqrt{r^2+x_m^2-2rx_m\sin\theta}.
\end{aligned}\tag{15-9}$$

Factor $r$ outside the square root and set $u = -\frac{2x_m\sin\theta}{r} + \frac{x_m^2}{r^2}$. Under $r \gg |x_m|$, applying the second-order Taylor expansion $\sqrt{1 + u} = 1 + \frac{1}{2}u - \frac{1}{8}u^2 + \mathcal O(u^3)$ and collecting terms through order $r^{-1}$ yields:

$$\begin{aligned}
r_m(r,\theta)-r
&=r\Biggl[1+\frac{1}{2}\!\left(
-\frac{2x_m\sin\theta}{r}+\frac{x_m^2}{r^2}\right)\\
&\quad-\frac{1}{8}\!\left(-\frac{2x_m\sin\theta}{r}\right)^2
+\mathcal O\!\left(\frac{|x_m|^3}{r^3}\right)\Biggr]-r\\
&=-x_m\sin\theta+\frac{x_m^2\cos^2\theta}{2r}
+\mathcal O\!\left(\frac{|x_m|^3}{r^2}\right).
\end{aligned}\tag{15-10}$$

Read the two leading terms of Eq. (15-10) side by side: $-x_m\sin\theta$ is the range-independent plane-wave linear path difference, which vanishes at broadside $\theta = 0^\circ$. **By contrast, $+\frac{x_m^2\cos^2\theta}{2r}$ peaks at $\frac{x_m^2}{2r}$ right at $\theta = 0^\circ$**, scaling as $x_m^2/r$—the **quadratic spherical-wave curvature path difference** that separates ranges along the same ray.

Under this book's forward Fourier kernel $e^{-\mathrm{j}2\pi f t}$, write wavenumber $\kappa = 2\pi f / c = 2\pi / \lambda$. Using array-origin range $r$ as reference, distinguish two spherical-wave steering vectors—the **phase-only curvature vector** $\vec a_{\mathrm{ph}}(r, \theta)$ and the **spherical-spreading attenuated vector** $\vec a_{\mathrm{att}}(r, \theta)$:

$$\begin{aligned}
\bigl[\vec a_{\mathrm{ph}}(r,\theta)\bigr]_m
&=\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),\\
\bigl[\vec a_{\mathrm{att}}(r,\theta)\bigr]_m
&=\frac{r}{r_m(r,\theta)}\,
\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr).
\end{aligned}\tag{15-11}$$

Following [Chapter 2 §2.2.2](02_basics-signal-model.md#sec-2-2-2), set a tolerance for the plane-wave approximation at broadside. At an edge microphone ($|x_m|=D/2$), use a curvature phase error of $\pi/8$, equivalent to a path error of $\lambda/16$. Solving $\frac{(D/2)^2}{2r_F}=\frac{\lambda}{16}$ gives the **Fraunhofer far-field boundary** for that tolerance.

$$r_F=\frac{2D^2}{\lambda}=\frac{2D^2 f}{c}.\tag{15-12}$$

At the same phase-error tolerance, $r_F$ scales with aperture squared ($D^2$) and frequency $f$. Shrinking aperture by fivefold shrinks $r_F$ by twenty-five-fold. To tell whether the array can separate two ranges, also check how different their steering vectors are and how much the required weights amplify microphone noise.

#### Co-Directional Far-Field Nulling: Closed-Form Second-Order Spatial Difference Solution for a Three-Mic Distance Bubble

How can three symmetric microphones ($x_{-1}=-d, x_0=0, x_{+1}=+d$, aperture $D=2d$) pass a nearby curved wavefront while canceling a flat plane wave along the exact same line? Picture three evenly spaced rods in a calm pond: dropping a pebble nearby sends a **curved pond ripple** hitting the center rod first and both outer rods late ($\Delta r_1 > 0$), whereas a distant wave arrives like a **straight line** moving all three rods together. Applying $[1, -2, 1]$ measures curvature directly—zeroing the straight line ($1 - 2 + 1 = 0$) while passing the curved ripple.

Invoking the Linearly Constrained Minimum Variance (LCMV) closed form $\vec w = \mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f$ ([Chapter 5 §5.5](05_beamforming.md#sec-5-5)) and White Noise Gain $\mathrm{WNG} = 1/\|\vec w\|_2^2$ ([Chapter 1 §1.1.6](01_problem-definition.md#sec-1-1-6)), let us adopt the phase-only model of Eq. (15-11) at broadside $\theta = 0^\circ$ first ($r/r_m$ spreading is checked in [E15-04](#e15-04)). The center sensor sits at distance $r$ and both outer sensors sit at $\sqrt{r^2 + d^2}$, yielding extra path length and phase lag:

$$\begin{aligned}
\Delta r(r)&=\sqrt{r^2+d^2}-r,\\
\phi(r)&=-\kappa\,\Delta r(r)
=-\frac{2\pi}{\lambda}\!\left(\sqrt{r^2+d^2}-r\right)<0.
\end{aligned}\tag{15-13}$$

Write $u_1 = e^{\mathrm{j}\phi_1}$ with $\phi_1 = \phi(r_1)$. The near-field steering vector is $\vec a_1 = [u_1, 1, u_1]^\top$, while the plane-wave steering vector at infinity ($r \to \infty \Rightarrow \phi \to 0$) is $\vec a_\infty = [1, 1, 1]^\top$. Under spatially white sensor noise ($\mathbf R_{nn} = \mathbf R_{vv} = \mathbf I_3$), minimizing sensor self-noise power $\|\vec w\|_2^2$ gives the two-constraint LCMV problem:

$$\begin{gathered}
\min_{\vec w\in\mathbb{C}^3}\;\|\vec w\|_2^2\\
\text{s.t.}\quad\vec w^H\vec a_1=1,\quad\vec w^H\vec a_\infty=0.
\end{gathered}\tag{15-14}$$

With constraint matrix $\mathbf C = [\vec a_1, \vec a_\infty]$ and response vector $\vec f = [1, 0]^\top$, the minimum-norm solution is $\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$. Left–right symmetry yields $\vec w = [w_{-1}, w_0, w_{+1}]^\top$ in three explicit algebraic steps:

1. **Symmetry reduction**: Writing $\vec\alpha=(\mathbf C^H\mathbf C)^{-1}\vec f=[\alpha_1,\alpha_2]^\top$ in $\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f = \alpha_1\vec a_1 + \alpha_2\vec a_\infty$ shows $\vec w$ lies in $\operatorname{span}\{\vec a_1, \vec a_\infty\}$ (any antisymmetric component orthogonal to this span leaves both constraints unchanged while strictly increasing $\|\vec w\|_2^2$, so it must vanish at the optimum). Because both $\vec a_1$ and $\vec a_\infty$ are left–right symmetric, their linear combination forces equal outer weights: $w_{-1} = w_{+1} = w_{\mathrm{out}}$.
2. **Far-field null constraint**: Substituting into $\vec w^H [1, 1, 1]^\top = 0$ gives $w_{\mathrm{out}}^* + w_0^* + w_{\mathrm{out}}^* = 0$, so $w_0^* = -2w_{\mathrm{out}}^*$ and conjugating both sides gives $w_0 = -2w_{\mathrm{out}}$. The weights are proportional to the second-order central difference $[1, -2, 1]^\top$. A broadside plane wave has the same phase at all three microphones, so it cancels exactly. A plane wave arriving from another angle has a different phase pattern and needs a separate response calculation.
3. **Near-field distortionless constraint**: Substituting $w_0 = -2w_{\mathrm{out}}$ into $\vec w^H [u_1, 1, u_1]^\top = 1$ gives $w_{\mathrm{out}}^* u_1 - 2w_{\mathrm{out}}^* + w_{\mathrm{out}}^* u_1 = 2w_{\mathrm{out}}^*(u_1 - 1) = 1$, hence $w_{\mathrm{out}}^* = \frac{1}{2(u_1 - 1)}$. Conjugating ($u_1^* = e^{-\mathrm{j}\phi_1}$) yields the closed-form optimal weights:

$$\vec w_{\mathrm{bubble}}
=\frac{1}{2\bigl(e^{-\mathrm{j}\phi_1}-1\bigr)}
\begin{bmatrix}1\\-2\\1\end{bmatrix}.\tag{15-15}$$

![Figure 126: Near-field spherical wavefront curvature, second-order spatial differencing, and acoustic distance-bubble boundary geometry](../figures_en/fig126_nearfield_distance_bubble_geometry.png)

*Figure 126: Wavefront curvature and the distance bubble at broadside ($0^\circ$). (a) Second-difference response of $[1, -2, 1]$ to a curved spherical wave and an ideal plane wave. (b) Distance scale $r_F = 2D^2/\lambda$ for approximating a broadside wavefront as planar.*

Reading Figure 126 alongside the path-error derivation in [Chapter 2 §2.2.2](02_basics-signal-model.md#sec-2-2-2) turns the algebra above into concrete geometry:

- **Subplot (a) Wavefront curvature and $[1, -2, 1]$ cancellation**: Along the broadside $0^\circ$ axis, a near-field source emits a curved arc reaching the center mic before the outer mics by $\Delta r_1 = \sqrt{r_1^2+d^2}-r_1 > 0$, so $[1, -2, 1]$ applied to $[u_1, 1, u_1]^\top$ leaves a nonzero residual $2(u_1 - 1)$. A distant source arrives nearly flat ($\Delta r_\infty \approx 0$) as $[1, 1, 1]^\top$, which $[1, -2, 1]$ cancels identically.
- **Subplot (b) Broadside curvature scale**: Equation (15-12) and [Chapter 2 §2.2.2](02_basics-signal-model.md#sec-2-2-2) define $r_F$ using an approximate edge path difference of $\lambda/16$. Curvature weakens gradually with range. The ability to separate two co-directional sources depends on how different their steering vectors are and on the output noise. When both ranges greatly exceed $r_F$, the steering vectors tend to coincide.

Applying Eq. (15-15) to a broadside spherical wave at range $r$, $\vec a(r, 0^\circ) = [e^{\mathrm{j}\phi(r)}, 1, e^{\mathrm{j}\phi(r)}]^\top$, and expanding $|e^{\mathrm{j}\phi} - 1|^2 = (1 - \cos\phi)^2 + \sin^2\phi = 2 - 2\cos\phi = 4\sin^2(\phi / 2)$ yields the **radial power response** $|B(r, 0^\circ)|^2$ and **White Noise Gain (WNG)**:

$$\begin{aligned}
|B(r,0^\circ)|^2&=|\vec w_{\mathrm{bubble}}^H\vec a(r,0^\circ)|^2\\
&=\left|\frac{2e^{\mathrm{j}\phi(r)}-2}{2\bigl(e^{\mathrm{j}\phi_1}-1\bigr)}\right|^2
=\left|\frac{e^{\mathrm{j}\phi(r)}-1}{e^{\mathrm{j}\phi_1}-1}\right|^2
=\frac{\sin^2\!\bigl(\phi(r)/2\bigr)}{\sin^2(\phi_1/2)},
\end{aligned}\tag{15-16}$$

$$\begin{aligned}
\|\vec w_{\mathrm{bubble}}\|_2^2
&=\frac{1^2+(-2)^2+1^2}{4\,|e^{-\mathrm{j}\phi_1}-1|^2}
=\frac{6}{16\sin^2(\phi_1/2)}
=\frac{3}{8\sin^2(\phi_1/2)},\\
\mathrm{WNG}&=\frac{1}{\|\vec w_{\mathrm{bubble}}\|_2^2}
=\frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right).
\end{aligned}\tag{15-17}$$

Two quick limit checks confirm consistency: at $r = r_1$, $\phi(r_1) = \phi_1$ so $|B(r_1, 0^\circ)|^2 = 1$; as $r \to \infty$, $\phi(r) \to 0$ so the far-field response vanishes identically.

Plugging two phase regimes into Eq. (15-17) exposes the scale immediately: a wide aperture yielding $\phi_1 = -\pi/2$ gives $\sin^2(-\pi/4) = 1/2$ and $\mathrm{WNG} = 4/3$ ($+1.25\ \mathrm{dB}$), attenuating self-noise, whereas a tiny aperture with $|\phi_1| = 0.03\ \mathrm{rad}$ plunges to $\mathrm{WNG} \approx 6.0\times 10^{-4}$ ($-32.2\ \mathrm{dB}$), amplifying thermal noise over a thousandfold.

In the small-angle far roll-off ($r_1, r_2 \gg d$), $|B(r_2, 0^\circ)|^2 \approx (r_1/r_2)^2$ (roughly $20\ \mathrm{dB}$ rejection at $r_2 = 10r_1$); yet whenever $r_1 \gg r_F = 2D^2/\lambda$, linear curvature bubbles cross the noise-amplification red line examined next.

#### Aperture Shrinkage and White Noise Gain Collapse: Physical Red Lines for Miniature Wearable Arrays [★★ Advanced]

Now consider the noise penalty of Eq. (15-17). A standard three-mic Delay-and-Sum Beamformer (DSB) $\vec w_{\mathrm{DSB}} = [1/3, 1/3, 1/3]^\top$ achieves $\mathrm{WNG}_{\mathrm{DSB}} = 3$ ($+4.77\ \mathrm{dB}$), lowering microphone self-noise. Because the distance bubble uses second-order differencing $[1, -2, 1]^\top$, why does white noise gain collapse with the **fourth power** of spacing when $d$ is small or $f$ is low ($|\phi_1| \ll 1$)? Three short algebraic steps show how two squares multiply together:

1. **Wavefront curvature yields the first $d^2$**: For $d \ll r_1$, Eq. (15-10) gives the broadside outer path excess $\Delta r_1 = \sqrt{r_1^2+d^2}-r_1 \approx \frac{d^2}{2r_1}$;
2. **Multiplying by wavenumber gives phase lag**: $\phi_1 = -\frac{2\pi f}{c}\Delta r_1 \approx -\frac{\pi f d^2}{c r_1}$, still scaling as $d^2$;
3. **Small-angle sine squared squares it again**: Using $\sin(\phi_1/2)\approx \phi_1/2$ in Eq. (15-17) yields:

   $$\mathrm{WNG} = \frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right)
   \approx \frac{2}{3}\phi_1^2
   \approx \frac{2\pi^2 d^4 f^2}{3 r_1^2 c^2}\propto d^4.$$

Squaring a curvature that already scales as $d^2$ sets a steep physical cliff: shrinking spacing to $1/5$ (from $10\ \mathrm{cm}$ to $2\ \mathrm{cm}$) drops linear WNG by $5^4 = 625\times$, or $10\log_{10}625 \approx 27.96\ \mathrm{dB}$ (closely matching the exact $27.61\ \mathrm{dB}$ drop between the two arrays in Worked Example 15-2 below).

Solving Eq. (15-14) rigidly in that regime sends $e^{-\mathrm{j}\phi_1} - 1 \to 0$ and amplifies thermal noise dozens or thousands of times. Instead, damping the $2\times 2$ constraint Gram matrix with $\delta > 0$ **slightly loosens both hard constraints** so tiny ripples do not force explosive filter weights:

$$\vec w_{\mathrm{reg}}
=\mathbf C\bigl(\mathbf C^H\mathbf C+\delta\mathbf I_2\bigr)^{-1}
\vec f.\tag{15-18}$$

Why damp the **constraint Gram matrix** via $\delta\mathbf I_2$ rather than adding sensor-space diagonal loading $\varepsilon\mathbf I_3$ to $\mathbf R_{nn} = \mathbf I_3$? Replacing $\mathbf I_3$ by $(1 + \varepsilon)\mathbf I_3$ merely cancels the scalar factor $(1 + \varepsilon)$ inside $\mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f$, leaving the unregularized weights unchanged.

By contrast, starting from the distributive identity $\mathbf C(\mathbf C^H\mathbf C+\delta\mathbf I_2) = (\mathbf C\mathbf C^H+\delta\mathbf I_3)\mathbf C$, left-multiplying by $(\mathbf C\mathbf C^H+\delta\mathbf I_3)^{-1}$ and right-multiplying by $(\mathbf C^H\mathbf C+\delta\mathbf I_2)^{-1}$ gives the push-through identity $\mathbf C(\mathbf C^H\mathbf C+\delta\mathbf I_2)^{-1} = (\mathbf C\mathbf C^H+\delta\mathbf I_3)^{-1}\mathbf C$; multiplying on the right by $\vec f$ shows Eq. (15-18) solves the soft-constrained objective $\min_{\vec w}\|\mathbf C^H\vec w - \vec f\|_2^2 + \delta\|\vec w\|_2^2$. When $\vec a_1$ and $\vec a_\infty$ are nearly collinear, capping $\|\vec w\|_2$ inevitably relaxes both constraints—reducing near-field target gain $|B(r_1, 0^\circ)|^2 < 1$ and weakening the far-field null simultaneously.

#### Worked Example 15-2: Distance-Bubble Calculation Comparing a 10 cm Desktop ULA Against a 2 cm Miniature ULA

Set speed of sound $c = 343\ \mathrm{m/s}$ and frequency $f = 3430\ \mathrm{Hz}$ ($\lambda = c / f = 0.10\ \mathrm{m}$), with a broadside near-field target at $r_1 = 0.40\ \mathrm{m}$ and a co-directional interferer at $r_2 = 4.00\ \mathrm{m}$. Below we compare a desktop ULA ($d = 0.10\ \mathrm{m}$, $D = 0.20\ \mathrm{m}$) against an earbud-stem miniature ULA ($d = 0.02\ \mathrm{m}$, $D = 0.04\ \mathrm{m}$), matching `broadside_distance_bubble_weights`:

1. **Desktop ULA ($d = 0.10\ \mathrm{m}$, $D = 0.20\ \mathrm{m}$)**:

    - Fresnel boundary from Eq. (15-12): $r_F = 2 \times 0.20^2 / 0.10 = 0.80\ \mathrm{m} > r_1 = 0.40\ \mathrm{m}$, so the target lies inside the near field.
    - Curvature path difference and phase from Eq. (15-13): $\Delta r_1 = \sqrt{0.17} - 0.40 \approx 12.311\ \mathrm{mm}$, giving $\phi_1 \approx -44.32^\circ$ ($-0.7735\ \mathrm{rad}$).
    - White noise gain from Eq. (15-17): $\sin(\phi_1/2) \approx -0.37718$, so $\mathrm{WNG} = \frac{8}{3}\sin^2(\phi_1/2) \approx 0.3794$ ($-4.21\ \mathrm{dB}$)—a mild self-noise penalty.
    - Suppression at $r_2 = 4.00\ \mathrm{m}$ from Eq. (15-16): $\Delta r_2 = \sqrt{16.01} - 4.00 \approx 1.2498\ \mathrm{mm}$, $\phi_2 \approx -4.499^\circ$, $\sin^2(\phi_2/2) \approx 0.001541$, yielding power ratio $|B(r_2, 0^\circ)|^2 \approx 0.01083$—**$19.65\ \mathrm{dB}$ of purely physical suppression** at the **exact same azimuth**.

2. **Miniature ULA ($d = 0.02\ \mathrm{m}$, $D = 0.04\ \mathrm{m}$)**:

    - The Fresnel boundary shrinks 25-fold to $r_F = 0.032\ \mathrm{m}$ ($3.2\ \mathrm{cm}$), placing the $0.40\ \mathrm{m}$ talker well into the far field.
    - Path difference falls to $\Delta r_1 = \sqrt{0.1604} - 0.40 \approx 0.500\ \mathrm{mm}$, leaving $\phi_1 \approx -1.80^\circ$.
    - Equation (15-17) gives $\mathrm{WNG} \approx 6.571 \times 10^{-4}$, i.e., **$\mathrm{WNG} = -31.82\ \mathrm{dB}$** ($\|\vec w\|_2 \approx 39.01$, amplifying thermal noise power by $1522\times$).

The miniature three-microphone array has adjacent spacing $d=2\ \mathrm{cm}$ and full aperture $D=2d=4\ \mathrm{cm}$. At $3430\ \mathrm{Hz}$ and a target range of $0.40\ \mathrm{m}$, the weights needed for a unit near response and a far-field null amplify sensor noise substantially. For a glasses frame or binaural array, evaluate curvature and white-noise gain using the actual aperture, frequency band, and sensor noise before selecting the bands for distance filtering.

#### Two-Tap Causal Real FIR Realization and Synthetic Audio Verification [★★ Advanced]

The broadside bubble weight vector $\vec w_{\mathrm{bubble}} \in \mathbb{C}^3$ in Eq. (15-15) is complex-valued. How can we convert it into a causal real-valued time-domain filter on real streams $x_m[n]$—avoiding block FFT circular-convolution edge artifacts—while maintaining zero phase distortion at the target frequency $f_{\mathrm{tar}}$ and an exact broadband null on broadside plane waves?

The solution is a per-channel **2-Tap Causal Real FIR filter** (see `broadside_two_tap_real_fir`; this subsection uses zero-based channel indices $m \in \{0, 1, 2\}$ matching the left, center, and right elements $\{-1, 0, +1\}$ above). For any digital angular frequency $\Omega_{\mathrm{tar}} = 2\pi f_{\mathrm{tar}} / f_s \in (0, \pi)$ (so $\sin\Omega_{\mathrm{tar}} > 0$), the real filter $h_m[0] + h_m[1]z^{-1}$ has frequency response:

$$H_m(\Omega_{\mathrm{tar}})
=h_m[0]+h_m[1]e^{-\mathrm{j}\Omega_{\mathrm{tar}}}
=\bigl(h_m[0]+h_m[1]\cos\Omega_{\mathrm{tar}}\bigr)
-\mathrm{j}\,h_m[1]\sin\Omega_{\mathrm{tar}}.$$

Equating this response to the conjugate weight $w_m^* = \operatorname{Re}(w_m) - \mathrm{j}\operatorname{Im}(w_m)$ needed by $y = \vec w^H\vec x$—solving the imaginary part first, then substituting into the real part—uniquely determines the two real taps and time-domain output:

$$\begin{aligned}
h_m[1]&=\frac{\operatorname{Im}(w_m)}
{\sin\Omega_{\mathrm{tar}}},\\
h_m[0]&=\operatorname{Re}(w_m)
-h_m[1]\cos\Omega_{\mathrm{tar}},
\end{aligned}\tag{15-19}$$

$$y[n]=\sum_{m=0}^{M-1}\bigl(
h_m[0]\,x_m[n]+h_m[1]\,x_m[n-1]\bigr).\tag{15-20}$$

Equations (15-19)–(15-20) satisfy two exact properties simultaneously:

1. **Exact match at the target frequency**: At $f_{\mathrm{tar}}$, magnitude and phase match the complex beamformer $\vec w^H\vec x$ identically, so steady-state output can be subtracted directly from the clean array-center reference with zero post-hoc gain or delay fitting.
2. **Broadband broadside plane-wave null**: Because $\sum_{m=0}^2 w_m = 0$, both real and imaginary sums vanish. By linearity of Eq. (15-19), $\sum_{m=0}^2 h_m[1] = 0$ and $\sum_{m=0}^2 h_m[0] = 0$, so any broadside plane wave—at any frequency, including a far interferer at another pitch—cancels identically across both taps.

To verify this realization by ear and sample-by-sample, `codes/chapters/ch15/tse_audio/` provides six $16\ \mathrm{kHz}$, $2.0\ \mathrm{s}$ ($32000$-sample) controlled dual-tone WAV files (implementation details in [Exercises & Audio §18](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#tse-exercises-audio)). The audio setup uses a $f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$ ($\Omega_{\mathrm{tar}} = 2\pi/5 = 72^\circ$) near-field target at $r_1 = 0.40\ \mathrm{m}$ and a $f_{\mathrm{int}} = 2500\ \mathrm{Hz}$ co-directional $4.00\ \mathrm{m}$ spherical-wave interferer, both at peak amplitude $0.16$ (steady mean-square power $0.0128$, $0\ \mathrm{dB}$ input SIR).

The three microphones also carry orthogonal sinusoidal self-noise floors at $1100 / 1300 / 1700\ \mathrm{Hz}$ with peak amplitude $0.012$ (power $7.2 \times 10^{-5}$, $+22.5\ \mathrm{dB}$ input SNR). Moving the target frequency from $3430\ \mathrm{Hz}$ (Worked Example 15-2) to $3200\ \mathrm{Hz}$ ensures all five tones complete exact integer cycle counts ($5760, 4500, 1980, 2340, 3060$) across the $1.8\ \mathrm{s}$ steady window $\mathcal I = [1600, 30400)$ (with $800$-sample end tapers), making their discrete inner products strictly orthogonal.

Channel layouts and steady-window normalized MSEs (relative to the near-field reference power) are summarized below; lower playback volume before listening, and inspect full three-tier records in the [distance-bubble verification ledger](../codes/chapters/ch15/tse_audio/MANIFEST.json):

| Audio Sample (Listen & Download) | Channels, Signal Composition, and Steady-Window Metrics |
|---|---|
| [Near-field target reference](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) | Mono; clean $3200\ \mathrm{Hz}$ target at $r_1 = 0.40\ \mathrm{m}$, steady mean-square power $0.0128$, unified evaluation reference |
| [Co-directional far interferer reference](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav) | Mono; equal-amplitude $2500\ \mathrm{Hz}$ co-directional interferer at $r_2 = 4.00\ \mathrm{m}$, steady mean-square power $0.0128$ |
| [3-mic near-field mixture observation](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav) | 3-channel; raw pickup on the $d = 10\ \mathrm{cm}$ ULA (including self-noise), per-channel steady mean-square power $0.025672$ |
| [Conventional far-field delay-and-sum](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) | Mono; equal weights $[1/3, 1/3, 1/3]$, analytical/float64 NMSE $1.2227$, PCM16 integer NMSE $1.2226$ ($+0.87\ \mathrm{dB}$); co-directional interferer passes through virtually unattenuated |
| [Distance bubble with 10 cm spacing](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) | Mono; unregularized 2-tap real FIR output, analytical/float64 and PCM16 integer NMSE all drop to **$0.0246$ ($-16.10\ \mathrm{dB}$)**, suppressing the co-directional $4\ \mathrm{m}$ interferer by $21.72\ \mathrm{dB}$ |
| [Regularized bubble with 2 cm spacing](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav) | Mono; $d = 2\ \mathrm{cm}$ with damping $\delta = 2\times 10^{-4}$, analytical/float64 NMSE $2.2762$, PCM16 integer NMSE **$2.2760$ ($+3.57\ \mathrm{dB}$)**; target attenuated while sensor self-noise is severely amplified |

Regenerate or read-only verify all six audio files from the repository root via:

```bash
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
```

A quick three-step listening check makes the physics audible:

1. Play `tse_near_target_ref.wav` (higher $3200\ \mathrm{Hz}$ target) and `tse_far_interferer_ref.wav` (lower $2500\ \mathrm{Hz}$ interferer) to fix both pitches; inspect the 3-channel raw pickup `tse_array_3ch.wav` per channel in an audio editor or Python.
2. Toggle between `tse_farfield_dsb.wav` and `tse_bubble_d10cm.wav`: far-field DSB passes both tones at nearly equal strength, whereas the $10\ \mathrm{cm}$ bubble wipes out the $2500\ \mathrm{Hz}$ tone and leaves the $3200\ \mathrm{Hz}$ target clean.
3. Play `tse_bubble_d2cm_illcond.wav` to hear the penalty of shrinking below the Fresnel limit: the $1100 / 1300 / 1700\ \mathrm{Hz}$ self-noise chord overwhelms the weakened target.

![Figure 81: Radial suppression and small-aperture noise-floor boundary of near-field spherical-wave distance bubbles](../figures_en/fig81_nearfield_distance_bubble.png)

Figure 81 unifies all four panels onto the companion synthetic-audio parameter set ($3200\ \mathrm{Hz}$, small-aperture $\delta=2\times 10^{-4}$), placing the analytical sweeps and PCM read-back on one consistent footing (Worked Example 15-2 above chose $3430\ \mathrm{Hz}$ solely for a round $\lambda=0.10\ \mathrm{m}$ hand calculation):

- **Subplot (a) Analytical sweep ($3200\ \mathrm{Hz},\ \delta=2\times 10^{-4}$)**: Source range $r \in [0.15, 5.0]\ \mathrm{m}$ versus power gain (dB). Dashed red (far-field DSB, $10\ \mathrm{cm}$) dips only slightly to $-3.3\ \mathrm{dB}$ ($-3.32\ \mathrm{dB}$) at $r = 0.15\ \mathrm{m}$ and stays flat at $0\ \mathrm{dB}$ in the far field; solid blue ($10\ \mathrm{cm}$ bubble) crosses $0\ \mathrm{dB}$ exactly at $r_1 = 0.40\ \mathrm{m}$ and drops to $-19.68\ \mathrm{dB}$ at $r_2 = 4.00\ \mathrm{m}$; dash-dotted orange ($2\ \mathrm{cm}$ regularized bubble) drops to $-2.00\ \mathrm{dB}$ at $r_1$ while losing both target gain and far-field roll-off.
- **Subplot (b) Analytical sweep ($3200\ \mathrm{Hz}$): spacing vs. WNG collapse**: Inter-element spacing $d$ (cm) versus unregularized $\mathrm{WNG}$ (dB). The curve follows the steep $d^4$ drop against the $-10\ \mathrm{dB}$ reference line, contrasting $d = 10\ \mathrm{cm}$ ($-4.8\ \mathrm{dB}$, viable zone) against $d = 2\ \mathrm{cm}$ ($-32.4\ \mathrm{dB}$, severe noise amplification).
- **Subplot (c) Audio verification ($3200\ \mathrm{Hz},\ \delta=2\times 10^{-4}$): dual-tone output magnitudes**: Grouped bars compare steady-window peak magnitudes of the $3200\ \mathrm{Hz}$ near-field target (blue) and $2500\ \mathrm{Hz}$ far interferer (hatched red) against the dashed input amplitude $0.16$. Far-field DSB yields $0.15$ and $0.16$ (interferer unattenuated); the bubble with $d=10\ \mathrm{cm}$ spacing preserves $0.16$ while cutting the interferer to $0.01$ (exact $0.0131$, $21.72\ \mathrm{dB}$ suppression); the regularized bubble with $d=2\ \mathrm{cm}$ spacing shrinks the target to $0.13$ while leaving $0.04$ interferer leakage.
- **Subplot (d) Audio verification ($3200\ \mathrm{Hz},\ \delta=2\times 10^{-4}$): reference error ratio**: Steady-window normalized error ratio $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$ reads $1.22$ ($1.2226$) for far-field DSB, drops to $0.02$ ($0.0246$) for the $10\ \mathrm{cm}$ bubble, and climbs to $2.28$ ($2.2760$) for the $2\ \mathrm{cm}$ regularized bubble as target attenuation compounds amplified sensor noise.

<a name="sec-15-4"></a>

### 15.4 Speaker Diarization Metrics and the Overlap Blind Spot of Hard Single-Label Clustering

#### Three-Component Decomposition of Diarization Error Rate (DER) and Optimal Permutation Matching

When acoustic capture moves from a known single target to a meeting room with an unknown number of participants, the front-end must first determine "who spoke when"—**Speaker Diarization**. Partition a recording uniformly into $T$ evaluation frames of step $\Delta T$ seconds, giving physical recording duration $T_{\mathrm{rec}} = T\Delta T$.

Let $K_{\mathrm{ref}}$ be the true speaker count and $K_{\mathrm{hyp}}$ the predicted track count. Setting $K = \max(K_{\mathrm{ref}}, K_{\mathrm{hyp}})$ and zero-padding the smaller side with inactive tracks, we index speakers by $s \in \{1, \ldots, K\}$ (reserving $k$ for STFT frequency bins): write binary reference $\mathbf R \in \{0, 1\}^{K \times T}$ and hypothesis $\mathbf H \in \{0, 1\}^{K \times T}$, where $r_{s,t} = 1$ indicates that reference speaker $s$ is active at frame $t$.

Because cluster IDs carry no intrinsic ordering, international evaluation standards ([NIST RT-06 Evaluation Plan](https://www.nist.gov/itl/iad/mig/rich-transcription-evaluation)) search over all bijections $\pi \in \mathcal S_K$ for an optimal one-to-one mapping $\pi^\star$ maximizing matched duration, then tally three mutually exclusive errors per frame:

1. **Total reference speaker time denominator $T_{\mathrm{ref}}$**: Sum each ground-truth talker's active duration. Note that **$1\ \mathrm{s}$ of two-speaker overlap adds $2\ \mathrm{s}$ to reference speaker time**, so $T_{\mathrm{ref}}$ can legitimately exceed $T_{\mathrm{rec}}$:

    $$\begin{aligned}
    N_{\mathrm{ref}}(t)&=\sum_{s=1}^{K}r_{s,t},\\
    T_{\mathrm{ref}}&=\Delta T\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t).
    \end{aligned}\tag{15-21}$$

2. **Frame-level Miss, False Alarm (FA), and Speaker Confusion**: For a fixed permutation $\pi$, let $N_{\mathrm{hyp}}(t) = \sum_{s=1}^K h_{\pi(s),t}$ be the predicted active count and $N_{\mathrm{cor}}^{(\pi)}(t) = \sum_{s=1}^K r_{s,t} h_{\pi(s),t}$ be the correctly matched count. The three per-frame errors are:

    $$\begin{aligned}
    E_{\mathrm{miss}}(t)&=\max\bigl(0,\;
    N_{\mathrm{ref}}(t)-N_{\mathrm{hyp}}(t)\bigr),\\
    E_{\mathrm{FA}}(t)&=\max\bigl(0,\;
    N_{\mathrm{hyp}}(t)-N_{\mathrm{ref}}(t)\bigr),\\
    E_{\mathrm{conf}}^{(\pi)}(t)&=\min\bigl(
    N_{\mathrm{ref}}(t),N_{\mathrm{hyp}}(t)\bigr)
    -N_{\mathrm{cor}}^{(\pi)}(t).
    \end{aligned}\tag{15-22}$$

Think of the confusion term $E_{\mathrm{conf}}^{(\pi)}(t)$ in Eq. (15-22) as counting **paired speaker slots**: surplus predicted speakers already count as false alarms and missing speakers already count as misses, leaving exactly $\min\bigl(N_{\mathrm{ref}}(t), N_{\mathrm{hyp}}(t)\bigr)$ slots that can pair reference and hypothesis speakers one-to-one; subtracting the $N_{\mathrm{cor}}^{(\pi)}(t)$ correctly identified pairs leaves the mislabeled speakers. For a single-frame micro-example, suppose Speakers A and B truly speak ($N_{\mathrm{ref}}=2$) while the system predicts only Speaker C ($N_{\mathrm{hyp}}=1, N_{\mathrm{cor}}=0$): then Miss $= 2-1 = 1$, FA $= 0$, paired slots $= \min(2,1) = 1$, and Confusion $= 1-0 = 1$ (one speaker missed and the other mislabeled, without double-counting either person). Summing Eq. (15-22) provides a useful identity check: whether $a \ge b$ or $b > a$, $\max(0, a - b) + \max(0, b - a) + \min(a, b) \equiv \max(a, b)$. Thus the total error count at frame $t$ always equals $\max\bigl(N_{\mathrm{ref}}(t), N_{\mathrm{hyp}}(t)\bigr) - N_{\mathrm{cor}}^{(\pi)}(t)$.

Because $E_{\mathrm{miss}}(t)$ and $E_{\mathrm{FA}}(t)$ do not depend on $\pi$, minimizing total error reduces to **maximum-weight bipartite matching** on the $K \times K$ integer co-occurrence matrix $M_{s,j} = \sum_{t=0}^{T-1} r_{s,t} h_{j,t}$, solved exactly in $\mathcal O(K^3)$ time via the Hungarian algorithm:

$$\begin{aligned}
\pi^\star&=\arg\max_{\pi\in\mathcal S_K}
\sum_{s=1}^{K}\sum_{t=0}^{T-1}r_{s,t}\,h_{\pi(s),t},\\
\mathrm{DER}&=\frac{\sum_{t=0}^{T-1}\bigl[
E_{\mathrm{miss}}(t)+E_{\mathrm{FA}}(t)
+E_{\mathrm{conf}}^{(\pi^\star)}(t)\bigr]}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.
\end{aligned}\tag{15-23}$$

Equations (15-23) and (15-24) require positive scored reference speaker time, $T_{\mathrm{ref}}>0$. For a fully silent reference, DER is undefined. Report false-alarm speaker time separately when needed.

Two evaluation details are essential to keep straight:

1. **Why $\mathrm{DER}$ can legitimately exceed $100\%$ ($\mathrm{DER} > 1.0$)**: DER is not a bounded fraction of frames—it divides **total error speaker-seconds** by true speech seconds. Hallucinating multiple false-alarm tracks during silence stacks $E_{\mathrm{FA}}(t)$ atop misses until the numerator exceeds $T_{\mathrm{ref}}$, so scripts should not clamp via $\min(1.0, \cdot)$.
2. **Declare the forgiveness collar and overlap scoring policy**. Different boundary exclusions or overlap rules can change DER for the same reference and prediction. [DIHARD II](https://www.isca-archive.org/interspeech_2019/ryant19_interspeech.pdf) scores overlaps and uses a zero collar. [CHiME-7](https://www.isca-archive.org/chime_2023/cornell23_chime.pdf#page=2) uses the $250\ \mathrm{ms}$ DER collar from CHiME-6. The $5\ \mathrm{s}$ collar in [CHiME-8 DASR leaderboard scoring](https://www.chimechallenge.org/challenges/chime8/task1/submission) applies to the word-level metric tcpWER. Compare DER only after checking the scored interval, boundary collar, and overlap policy.

#### Proof of the Lower Error Bound for Hard Single-Label Clustering on Overlapped Speech Frames [★★ Advanced]

Classic cascaded diarization pipelines follow "Voice Activity Detection (VAD) segmentation $\to$ one speaker embedding per segment $\to$ clustering assigning **at most one** label per frame." Why does this design plateau in natural group conversations where overlap often reaches $15\%$–$30\%$?

Equation (15-22) yields a strict lower bound directly. Because a hard single-label clusterer enforces $N_{\mathrm{hyp}}(t) \le 1$ at every frame $t$, its missed count satisfies $E_{\mathrm{miss}}(t) = \max\bigl(0, N_{\mathrm{ref}}(t) - N_{\mathrm{hyp}}(t)\bigr) \ge \max\bigl(0, N_{\mathrm{ref}}(t) - 1\bigr)$. Even with an oracle VAD ($E_{\mathrm{FA}}(t) = 0$) and zero confusion ($E_{\mathrm{conf}}(t) = 0$), summing over $t$ and dividing by $\sum_t N_{\mathrm{ref}}(t)$ locks the error rate above:

$$\mathrm{DER}_{\mathrm{single}}
\ge\mathrm{DER}_{\min}^{\mathrm{single}}
=\frac{\sum_{t=0}^{T-1}\max\!\bigl(0,\;N_{\mathrm{ref}}(t)-1\bigr)}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.\tag{15-24}$$

Equation (15-24) establishes an architectural boundary: keeping the single-label-per-frame assumption makes it impossible to reduce the overlap miss floor regardless of voiceprint quality. Handling overlap requires multi-label outputs allowing multiple tracks to activate simultaneously, as in End-to-End Neural Diarization (EEND, [Fujita et al., Interspeech 2019](https://doi.org/10.21437/Interspeech.2019-2899)) and Target-Speaker VAD (TS-VAD, [Medennikov et al., Interspeech 2020](https://arxiv.org/abs/2005.07272)).

A meeting has no fixed speaker ordering. Assigning a speaker to a different output slot should give the same training score. As in [Chapter 8 §8.1](08_speech-separation.md#sec-8-1), **EEND-PIT** matches reference speakers to output slots to minimize total loss, then backpropagates through the selected match.

For an unknown speaker count, **EEND-EDA** generates one **"portrait magnet"** per speaker—an **attractor** $\vec a_s$: each frame embedding $\vec e_t$ pulls toward every active speaker's magnet via inner product $\vec e_t^\top\vec a_s$, and decoding halts automatically once existence probability $q_s$ falls below $0.5$ (Fig. 176).

![Figure 176: Overlapped-speech DER lower bound and EEND-EDA dynamic attractor multi-label decoding](../figures_en/fig176_der_overlap_eend_attractors.png)

Figure 176 links both concepts directly: **Panel (a)** maps `MS`, `FA`, and `SC` onto a $10\ \mathrm{s}$ meeting where a $2.0\ \mathrm{s}$ overlap traps any single-label system at $\mathrm{DER}_{\min}^{\mathrm{single}} = 2.0/10.4 = 19.2\%$; **Panel (b)** shows EEND-EDA emitting two active magnets ($\vec a_1, \vec a_2$), halting at $q_3 = 0.12 < 0.5$, and raising both posteriors above $0.5$ simultaneously across the overlap.

Using the logistic sigmoid $\sigma(z) = (1 + e^{-z})^{-1}$ ([Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1)) and binary cross-entropy (BCE), start with the **EEND-PIT permutation-invariant BCE loss**. Define frame-wise binary cross-entropy between ground-truth activity $y \in \{0, 1\}$ and predicted probability $\hat y \in (0, 1)$:

$$\mathrm{BCE}(y,\hat y)
=-\bigl[y\ln\hat y+(1-y)\ln(1-\hat y)\bigr].$$

Across $T$ frames and $K$ fixed output slots, the network emits independent probabilities $\hat y_{t,s} \in (0, 1)$ (not constrained to sum to $1$, allowing overlap). Minimizing over all $K!$ bijections $\pi \in \mathcal S_K$ that pair reference speaker $s$ to predicted slot $\pi(s)$ gives the **EEND-PIT** objective:

$$\mathcal L_{\mathrm{PIT}}
=\frac{1}{TK}\min_{\pi\in\mathcal S_K}
\sum_{t=1}^{T}\sum_{s=1}^{K}
\mathrm{BCE}\bigl(y_{t,s},\;\hat y_{t,\pi(s)}\bigr).$$

A $K = 2, T = 2$ check illustrates permutation selection clearly: take solo truth $(y_{1,1}, y_{1,2}) = (1, 0)$ on Frame 1 and double-talk $(1, 1)$ on Frame 2, and suppose the network swaps slots with $(\hat y_{1,1}, \hat y_{1,2}) = (0.1, 0.9)$ on Frame 1 and $(0.8, 0.9)$ on Frame 2:

- **Identity $\pi_1 = (1, 2)$**: On Frame 1, truth $(1, 0)$ paired with $(0.1, 0.9)$ evaluates the $y=1$ and $y=0$ branches to $-\ln(0.1) - \ln(1 - 0.9) = -\ln 0.1 - \ln 0.1 \approx 4.605$; Frame 2 incurs $-\ln 0.8 - \ln 0.9 \approx 0.329$, averaging $4.934 / 4 \approx 1.233$;
- **Swapped $\pi_2 = (2, 1)$**: On Frame 1, truth $(1, 0)$ paired with $(0.9, 0.1)$ evaluates to $-\ln(0.9) - \ln(1 - 0.1) = -2\ln 0.9 \approx 0.211$; Frame 2 stays $0.329$, averaging $0.539 / 4 \approx 0.135$.

The two-speaker example admits direct comparison of both permutations. Swapping the slots gives the smaller mean loss, about $0.135$. For more speakers, form the cost matrix $C_{sj}=\sum_{t=1}^T\mathrm{BCE}(y_{t,s},\hat y_{t,j})$. The minimization then reduces to $\min_\pi\sum_s C_{s,\pi(s)}$. Building the costs takes $O(TK^2)$ operations, and the Hungarian algorithm finds an exact assignment in $O(K^3)$. This reduction uses the additivity of the pairwise costs. The number of output slots still bounds how many simultaneous speakers can be represented: with three active speakers, two slots can label at most two of them. [Pairwise costs and optimal assignment](https://www.isca-archive.org/interspeech_2021/dovrat21_interspeech.pdf#page=2).

To remove this fixed speaker cap, **EEND-EDA (Encoder–Decoder Attractors)** ([Horiguchi et al., IEEE/ACM TASLP 2022](https://doi.org/10.1109/TASLP.2022.3162080)) encodes the $D$-dimensional frame embeddings $\{\vec e_t\}_{t=1}^T \subset \mathbb{R}^D$ through a Long Short-Term Memory (LSTM) encoder into $(\vec h_0, \vec c_0) = \operatorname{LSTM}_{\mathrm{enc}}(\vec e_1, \ldots, \vec e_T)$, then steps an LSTM decoder with zero inputs to emit candidate attractors $\vec a_s \in \mathbb{R}^D$ ($s = 1, 2, \ldots$):

$$\begin{aligned}
(\vec h_s,\vec c_s)
&=\operatorname{LSTM}_{\mathrm{dec}}\bigl(
\vec 0,\;\vec h_{s-1},\;\vec c_{s-1}\bigr),\\
\vec a_s&=\vec h_s\in\mathbb{R}^D.
\end{aligned}$$

A shared linear existence head $(\vec w \in \mathbb{R}^D, b \in \mathbb{R})$ predicts whether candidate $s$ represents a real speaker via **existence probability $q_s$**, while inner products between each retained attractor $\vec a_s$ and frame embedding $\vec e_t$ produce the **frame-level posterior activity $\hat y_{t,s}$** (written in matrix form as Eq. (15-33) in [E15-13](#e15-13), where $q_s$ is denoted $p_s$):

$$\begin{aligned}
q_s&=\sigma\bigl(\vec w^\top\vec a_s+b\bigr),\\
\hat y_{t,s}&=\sigma\bigl(\vec e_t^\top\vec a_s\bigr).
\end{aligned}$$

Inference stops at the first index where $q_s < \tau_{\mathrm{exist}}$ (typically $0.5$), keeping $\hat S = s - 1$ speakers. **Why are fixed output heads no longer needed?** Because frame classification uses a parameter-free inner product $\vec e_t^\top\vec a_s$ rather than a fixed $D \times K$ classifier matrix: each extra participant simply takes one additional LSTM decoding step to append another attractor $\vec a_s$.

Plugging in $\vec w = [1, 1, 1]^\top$ and $b = -1.0$ shows how the gate halts: candidates $\vec a_1 = [2, 0, 0]^\top$, $\vec a_2 = [0, 2, 0]^\top$, and dummy $\vec a_3 = [0.1, 0.1, 0]^\top$ yield $q_1 = q_2 = \sigma(1.0) \approx 0.731 \ge 0.5$ and $q_3 = \sigma(-0.8) \approx 0.310 < 0.5$, stopping cleanly at $\hat S = 2$ (full three-speaker verification in [E15-13](#e15-13)).

Note two practical limits: vanilla EEND-EDA must encode an entire recording before decoding attractors (violating streaming latency), and speaker counts far above training mixtures can trigger premature stopping.

Modern online and multi-label diarization tackles three bottlenecks along one clear **problem evolution axis**:

1. **Streaming latency & unbounded speaker counts**: `EEND-STB` preserves chunk identity via a tracing buffer, while `EEND-GLA` pairs local attractors with online global clustering;
2. **Eliminating threshold tuning & boosting noise robustness**: `Powerset` casts active subsets into mutually exclusive classes, and `DiariZen` combines WavLM features with powerset segmentation and clustering;
3. **Removing PIT permutation ambiguity**: `Sortformer / Streaming` orders speakers by arrival time using Sort Loss and an arrival-order cache.

| Representative Architecture | Core Mechanism | Streaming & Speaker Scaling | Engineering Traits & Limits |
|---|---|---|---|
| **EEND-STB** ([Xue et al., SLT 2021](https://doi.org/10.1109/SLT48900.2021.9383523)) | Speaker-Tracing Buffer prepends historical frames | Supports $1$–$2\ \mathrm{s}$ chunked streaming without permutation jumps | Sensitive to buffer-selection policy on long sessions |
| **EEND-GLA** ([Horiguchi et al., TASLP 2023](https://doi.org/10.1109/TASLP.2022.3233237)) | Local chunk attractors + online global clustering | Low-latency overlap detection with unbounded global speakers | Merge threshold needs tuning to prevent speaker splitting |
| **Powerset** ([Plaquet & Bredin, Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-205)) | Encodes the active speaker set at each frame as one exclusive class | [pyannote segmentation 3.0](https://huggingface.co/pyannote/segmentation-3.0) has up to 3 speaker slots per chunk and up to 2 simultaneous speakers per frame | 7 classes cover silence, 3 singletons, and 3 pairs, with no need for per-class binary thresholds |
| **Sortformer / Streaming** ([ICML 2025](https://arxiv.org/abs/2409.06656); [IS 2025](https://arxiv.org/abs/2507.18446)) | Arrival-order Sort Loss + Speaker Cache (AOSC) | Replaces PIT cleanly and supports online streaming | Relies on clear onset ordering; sensitive to tiny interjections |
| **DiariZen** ([Han et al., ICASSP 2025](https://arxiv.org/abs/2409.09408)) | Weighted WavLM + Conformer powerset + Agglomerative Hierarchical Clustering (AHC) | High-accuracy offline/chunked long-meeting clustering | Strong noise robustness at higher self-supervised compute cost |

Selection follows latency and compute budgets cleanly: live captioning favors cache-backed streaming architectures (`EEND-STB`, `EEND-GLA`, or `Streaming Sortformer`), whereas offline high-accuracy archiving benefits from powerset segmentation paired with self-supervised features (`pyannote` 3.0 or `DiariZen`).

<a name="sec-15-5"></a>

### 15.5 Multi-Channel Target-Speaker Voice Activity Detection (TS-VAD) and the GSS Closed Loop

#### Log-Odds Bayesian Fusion of Spatial Phase Difference and Voiceprint Similarity

In multi-microphone meeting rooms (such as CHiME-6 / CHiME-7 dinner-party recordings), single-channel voiceprint TS-VAD still hesitates on strong double-talk frames: once two voices overlap, the mixed-spectrum embedding falls midway between both speakers and both cosine similarities drop near $0.45$. Here the array's **spatial Inter-channel Phase Difference (IPD)** supplies complementary evidence, because the two talkers still expose distinct arrival phases across different frequency bins.

In this log-odds fusion example, indexing speaker by $s$ and frame by $\ell$, $z_{s,\ell}\in\{0,1\}$ indicates whether speaker $s$ is active in frame $\ell$. The output $\gamma_{s,\ell}=P(z_{s,\ell}=1\mid\mathcal O_\ell)$ is the marginal probability for this indicator given the observations. Several indicators can equal $1$ together, allowing $\gamma_{1,\ell}=0.90$ and $\gamma_{2,\ell}=0.88$ in the same frame.

Let $\pi_s \in (0, 1)$ be speaker $s$'s prior activity probability. Denote the spatial phase-alignment cosine by $c_{s,\ell}^{\mathrm{sp}} = \cos(\Delta\psi_\ell - \Delta\phi_s) \in [-1, 1]$ (comparing observed IPD $\Delta\psi_\ell$ against speaker $s$'s prior $\Delta\phi_s$) and the voiceprint cosine similarity by $c_{s,\ell}^{\mathrm{emb}} \in [-1, 1]$.

Four lines of Bayes' theorem explain why the prior and both cues add in log-odds space. Writing $\mathcal O_\ell=(c_{s,\ell}^{\mathrm{sp}}, c_{s,\ell}^{\mathrm{emb}})$ and assuming conditional independence of spatial and spectral cues given $z_{s,\ell}$, the posterior odds equal the prior odds times both likelihood ratios:

$$\begin{aligned}
\frac{\gamma_{s,\ell}}{1-\gamma_{s,\ell}}
&=\frac{P(z_{s,\ell}=1\mid\mathcal O_\ell)}{P(z_{s,\ell}=0\mid\mathcal O_\ell)}\\
&=\frac{\pi_s}{1-\pi_s}
\cdot\frac{p(c_{s,\ell}^{\mathrm{sp}}\mid z_{s,\ell}=1)}{p(c_{s,\ell}^{\mathrm{sp}}\mid z_{s,\ell}=0)}
\cdot\frac{p(c_{s,\ell}^{\mathrm{emb}}\mid z_{s,\ell}=1)}{p(c_{s,\ell}^{\mathrm{emb}}\mid z_{s,\ell}=0)}.
\end{aligned}$$

Taking natural logarithms turns the product into a sum; under exponential-family likelihoods, the two log-likelihood ratios become linear scores in $c_{s,\ell}^{\mathrm{sp}}$ and $c_{s,\ell}^{\mathrm{emb}}$. Defining posterior log-odds $\eta_{s,\ell}=\ln\bigl(\gamma_{s,\ell}/(1-\gamma_{s,\ell})\bigr)$ and solving for $\gamma_{s,\ell}$ yields Eqs. (15-25)–(15-26):

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(
c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)\\
&\quad+\kappa_{\mathrm{emb}}\bigl(
c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})
=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

Here $\kappa_{\mathrm{sp}}, \kappa_{\mathrm{emb}} \ge 0$ set discriminative sharpness and $\tau_{\mathrm{sp}}, \tau_{\mathrm{emb}}$ are neutral thresholds. Numerical code (`tsvad_spatial_spectral_posterior`) evaluates the $\eta_{s,\ell} < 0$ branch via $\frac{\exp(\eta_{s,\ell})}{1 + \exp(\eta_{s,\ell})}$ to prevent overflow of $\exp(-\eta_{s,\ell})$.

#### From TS-VAD Soft Posteriors to Guided Source Separation (GSS) and MVDR Covariance Gating [★★★ Specialized]

Once frame posteriors $\gamma_{c,\ell}$ arrive (indexing speakers by $c \in \{1, \ldots, K\}$ below to avoid clashing with $\mathbf R_{ss}$), **Guided Source Separation (GSS)** ([Boeddeker et al., CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)) turns them into a spatial filter, bridging this chapter directly to mask-guided Souden MVDR ([Chapter 5 §5.9](05_beamforming.md#sec-5-9), [E05-11](05_beamforming.md#e05-11)) and the Complex Angular Central Gaussian Mixture Model (cACGMM, [Chapter 8 §8.4](08_speech-separation.md#sec-8-4)).

Picture MVDR as an acoustic sieve passing the target direction while digging spatial nulls on interferers: its accuracy rests on two clean covariance portraits—$\hat{\mathbf R}_{ss}^{(c)}$ free of double-talk and room floor noise, and $\hat{\mathbf R}_{nn}^{(c)}$ capturing all competing speakers plus background noise. Following the book-wide N2 convention strictly, **$\hat{\mathbf R}_{vv}$ denotes quiet background diffuse noise covariance**, while **$\hat{\mathbf R}_{nn}^{(c)}$ denotes total interference-plus-background noise covariance excluding speaker $c$**.

Draw a clear line between **full TF-bin GSS** and the **pedagogical frame-level version** below. Full GSS iteratively estimates cACGMM spatial posteriors at every STFT bin $[k, \ell]$, exploiting narrowband sparsity to separate even $100\%$ continuous overlap; the closed-form frame-level teaching model below isolates two indispensable steps—target exclusivity and $\hat{\mathbf R}_{vv}$ subtraction—assuming solo target frames and quiet frames exist.

At a fixed STFT frequency bin $k$, write the frame-$\ell$ multi-channel snapshot as $\vec x_\ell \equiv \vec x[k, \ell] \in \mathbb{C}^M$. Frame-level covariance estimation must prevent two statistical biases simultaneously:

1. **Target-Exclusive Gating**. Accumulating target covariance with raw $\gamma_{c,\ell}$ puts a high weight on interference in double-talk frames, such as $\gamma_{1,\ell}=\gamma_{2,\ell}=0.9$. The product $m_{c,\ell}^{\mathrm{tar}}$ lowers the target weight on that frame from $0.9$ to $0.09$. Use it to estimate solo covariance $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}$. Use the target-absent weight $m_{c,\ell}^{\mathrm{int}}$ for interference-plus-noise covariance $\hat{\mathbf R}_{nn,0}^{(c)}$, and the all-silent weight $m_\ell^{\mathrm{sil}}$ for background covariance $\hat{\mathbf R}_{vv}$.

$$\begin{aligned}
m_{c,\ell}^{\mathrm{tar}}&=\gamma_{c,\ell}
\prod_{j\ne c}\bigl(1-\gamma_{j,\ell}\bigr),\\
m_{c,\ell}^{\mathrm{int}}&=1-\gamma_{c,\ell},\\
m_\ell^{\mathrm{sil}}&=\prod_{j=1}^{K}\bigl(1-\gamma_{j,\ell}\bigr).
\end{aligned}\tag{15-27}$$

If speaker activities are conditionally independent given the observations, the products give the joint probabilities. Otherwise the products serve as soft weights. Suppose exactly one of two talkers is speaking, with equal probability for either. Both marginals equal $0.5$. The products predict $0.25$ for a chosen solo talker and for silence, whereas the true probabilities are $0.5$ and $0$.

2. **Background noise $\hat{\mathbf R}_{vv}$ subtraction (avoiding "protecting the air conditioner")**: Solo-speech frames $\vec x_\ell = \vec a_c s_{c,\ell} + \vec v_\ell$ still contain steady HVAC hum ($\mathbf R_{ss}^{(c)} + \mathbf R_{vv}$). Skipping $\hat{\mathbf R}_{vv}$ subtraction tricks Souden MVDR into treating room air-conditioning noise as part of the target speaker, shrinking true speech by $3$–$4\ \mathrm{dB}$.

    To see the exact penalty, recall the Souden MVDR form written in Eq. (15-29) below (derived in [Chapter 5 E05-11](05_beamforming.md#e05-11)): given a target covariance estimate $\mathbf R_{\mathrm{tar}}$ and total interference-plus-noise covariance $\mathbf R_{nn}^{(c)}$, the reference-channel weights (with unit selector $\vec e_r$ picking channel $r$) are $\vec w_c = \frac{(\mathbf R_{nn}^{(c)})^{-1}\mathbf R_{\mathrm{tar}}\vec e_r}{\operatorname{tr}[(\mathbf R_{nn}^{(c)})^{-1}\mathbf R_{\mathrm{tar}}]}$, designed to enforce the distortionless target response $\vec w_c^H\vec a_c = a_{c,r}$ (i.e., normalized passband ratio $\vec w_c^H\vec a_c / a_{c,r} = 1$).

    Now take isotropic white background noise with no competing talker ($\mathbf R_{nn}^{(c)} = \mathbf R_{vv} = \sigma_v^2\mathbf I_M$), and substitute the unsubtracted solo observation covariance $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)} = \phi_s\vec a_c\vec a_c^H + \sigma_v^2\mathbf I_M$ directly for $\mathbf R_{\mathrm{tar}}$. Writing per-mic SNR $\rho = \phi_s / \sigma_v^2$, unit-modulus steering $|a_{c,m}| = 1$ ($\vec a_c^H\vec a_c = M$), and noting that $\vec a_c^H\vec e_r = a_{c,r}^*$ extracts the complex conjugate of entry $r$ of $\vec a_c$, four algebraic lines reveal the exact passband shrinkage $\vec w_c^H\vec a_c / a_{c,r}$:

    $$\begin{aligned}
    \bigl(\mathbf R_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
    &=\mathbf R_{vv}^{-1}\bigl(\phi_s\vec a_c\vec a_c^H+\sigma_v^2\mathbf I_M\bigr)
    =\rho\,\vec a_c\vec a_c^H+\mathbf I_M,\\
    \operatorname{tr}\!\bigl[\mathbf R_{vv}^{-1}
    \hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}\bigr]
    &=\rho\,\vec a_c^H\vec a_c+\operatorname{tr}(\mathbf I_M)=M\rho+M,\\
    \vec w_c
    &=\frac{(\rho\,\vec a_c\vec a_c^H+\mathbf I_M)\vec e_r}{M\rho+M}
    =\frac{\rho\,a_{c,r}^*\vec a_c+\vec e_r}{M\rho+M},\\
    \frac{\vec w_c^H\vec a_c}{a_{c,r}}
    &=\frac{\rho\,a_{c,r}(\vec a_c^H\vec a_c)+a_{c,r}}{(M\rho+M)a_{c,r}}
    =\frac{M\rho+1}{M\rho+M}<1.
    \end{aligned}$$

    At $M = 4$ and $0\ \mathrm{dB}$ noise ($\rho = 1$), target amplitude shrinks to $5/8$ ($-4.08\ \mathrm{dB}$); even when $\mathbf R_{nn}^{(c)}$ includes a strong orthogonal interferer $\phi_i\vec b\vec b^H$ ($\vec b \perp \vec a_c, \phi_i \to \infty$) reducing the trace to $M\rho + M - 1$, passband gain still shrinks to $5/7$ ($-2.92\ \mathrm{dB}$).

We therefore subtract silent-frame background noise $\hat{\mathbf R}_{vv}$ and project onto the positive semidefinite cone $(\cdot)_+$. Equivalently, robust systems extract the principal generalized eigenvector of $(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}, \hat{\mathbf R}_{vv})$ and recolor by the same $\hat{\mathbf R}_{vv}$; because solo frames lack competing talkers, interference-bearing $\hat{\mathbf R}_{nn}^{(c)}$ cannot substitute for quiet background $\hat{\mathbf R}_{vv}$ (see [Chapter 5 §5.9](05_beamforming.md#sec-5-9) and [Chapter 13 §13.12](13_distributed-enhancement.md#sec-13-12)):

$$\begin{aligned}
\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}},
\qquad
\hat{\mathbf R}_{vv}
=\frac{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}},\\
\hat{\mathbf R}_{ss}^{(c)}
&=\bigl(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}-\hat{\mathbf R}_{vv}\bigr)_+,\\
\hat{\mathbf R}_{nn,0}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}},
\qquad
\hat{\mathbf R}_{nn}^{(c)}
=\hat{\mathbf R}_{nn,0}^{(c)}
+\frac{\alpha_{\mathrm{dl}}\,\operatorname{tr}(\hat{\mathbf R}_{nn,0}^{(c)})}{M}
\mathbf I_M.
\end{aligned}\tag{15-28}$$

Here $(\mathbf M)_+ = \mathbf Q\operatorname{diag}\bigl(\max(\lambda_m, 0)\bigr)\mathbf Q^H$ clips finite-sample negative eigenvalues to zero; $\hat{\mathbf R}_{vv}$ estimates quiet ambient noise from all-silent frames, while $\hat{\mathbf R}_{nn,0}^{(c)}$ and trace-loaded $\hat{\mathbf R}_{nn}^{(c)}$ capture all non-target talkers plus ambient noise (aligned with N2 and [Chapter 5 §5.9](05_beamforming.md#sec-5-9)), with relative loading $\alpha_{\mathrm{dl}} \ge 0$. Omitting $\hat{\mathbf R}_{vv}$ subtraction is justifiable only at very high ambient SNR ($\rho \gg 1$).

Finally, solve the Souden reference-channel distortionless MVDR weights from [Chapter 5 E05-11](05_beamforming.md#e05-11) (unit reference selector $\vec e_r$):

$$\begin{aligned}
\vec w_c&=\frac{\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}
\hat{\mathbf R}_{ss}^{(c)}\vec e_r}
{\operatorname{tr}\bigl[\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}
\hat{\mathbf R}_{ss}^{(c)}\bigr]},\\
\hat s_{c,r}[k,\ell]&=\vec w_c^H\vec x_\ell,
\end{aligned}\tag{15-29}$$

and apply this spatial filter $\vec w_c$ back across every frame—including double-talk intervals—to steer nulls onto interferers through the overlap.

On a double-talk frame with $(\gamma_1, \gamma_2) = (0.85, 0.86)$, raw $\gamma_1$ admits interferer energy at weight $0.85$, whereas Eq. (15-27) cuts the overlap weight over sevenfold to $m_1^{\mathrm{tar}} = 0.85 \times (1 - 0.86) = 0.119$ (full two-mic MVDR check in [E15-10](#e15-10)). However, this closed-form frame simplification depends on solo and quiet frames being present: if two speakers overlap $100\%$ of the window ($\sum_\ell m_{c,\ell}^{\mathrm{tar}} \approx 0$) or no quiet frames exist to estimate $\hat{\mathbf R}_{vv}$, full TF-bin cACGMM GSS is required.

#### Worked Example 15-3: Six-Frame Overlapping Meeting—DER Lower Bound, Over-100% Counterexample, and Spatial–Spectral TS-VAD Recovery

Consider a six-frame ($T = 6$) two-speaker excerpt with step $\Delta T = 0.5\ \mathrm{s}$ (physical length $3.0\ \mathrm{s}$), matching `compute_der_components`, `single_label_overlap_der_bound`, and `tsvad_spatial_spectral_posterior`.

- **Ground-truth schedule**: Frames $0, 1$ ($0.0$–$1.0\ \mathrm{s}$) Speaker 1 solo; Frames $2, 3$ ($1.0$–$2.0\ \mathrm{s}$) double-talk overlap; Frame $4$ ($2.0$–$2.5\ \mathrm{s}$) Speaker 2 solo; Frame $5$ ($2.5$–$3.0\ \mathrm{s}$) silence. Binary reference $\mathbf R$ has Row 1 $[1, 1, 1, 1, 0, 0]$ and Row 2 $[0, 0, 1, 1, 1, 0]$.

1. **Reference denominator**: Speaker 1 speaks $2.0\ \mathrm{s}$ and Speaker 2 speaks $1.5\ \mathrm{s}$, so Eq. (15-21) gives $T_{\mathrm{ref}} = 3.5\ \mathrm{s}$—exceeding the $3.0\ \mathrm{s}$ recording by $0.5\ \mathrm{s}$ because of $1.0\ \mathrm{s}$ overlap.
2. **Hard single-label lower bound**: Frames $t = 2, 3$ each have $N_{\mathrm{ref}}(t) = 2$. By Eq. (15-24), any single-label clusterer misses at least $2$ frames ($1.0\ \mathrm{s}$), fixing $\mathrm{DER}_{\min}^{\mathrm{single}} = 2/7 \approx 28.57\%$. For hypothesis $\mathbf H$ with rows $[1, 1, 1, 0, 1, 0]$ and $[0, 0, 0, 1, 0, 1]$, optimal $\pi^\star = (0, 1)$ adds $0.5\ \mathrm{s}$ false alarm (Frame $5$) and $0.5\ \mathrm{s}$ confusion (Frame $4$), giving $\mathrm{DER} = 4/7 \approx 57.14\%$.
3. **Legitimate $\mathrm{DER} > 100\%$ case**: Three over-triggered tracks $\mathbf H_{\mathrm{over}}$ with rows $[0, 0, 0, 0, 1, 1]$, $[0, 0, 1, 0, 1, 1]$, and $[1, 1, 0, 0, 1, 1]$ match Ref 1 to Track 3 and Ref 2 to Track 2 ($4$ hits total). Frame-by-frame accounting yields $3$ misses ($1.5\ \mathrm{s}$ on Frames $2, 3$), $5$ false alarms ($2.5\ \mathrm{s}$ on Frames $4, 5$), and $0\ \mathrm{s}$ confusion: total error $4.0\ \mathrm{s} > 3.5\ \mathrm{s}$, giving $\mathrm{DER} = 8/7 \approx 114.29\%$.
4. **Spatial–spectral TS-VAD recovery and exclusive gating**: Set $\pi_s = 0.5$ (prior log-odds $0$), $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$, and $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$. At overlap Frame $2$, Speaker 1's voiceprint cosine drops to $c_{1,2}^{\mathrm{emb}} = 0.48$: voiceprint alone yields $\eta = 0.12$ ($\gamma \approx 0.530$), whereas fusing $c_{1,2}^{\mathrm{sp}} = 0.82$ raises $\eta_{1,2} = 1.83$ and $\gamma_{1,2} \approx 0.862$. Speaker 2 ($c_{2,2}^{\mathrm{emb}} = 0.46, c_{2,2}^{\mathrm{sp}} = 0.78$) reaches $\eta_{2,2} = 1.63$ and $\gamma_{2,2} \approx 0.836$, dropping thresholded DER to $0.00\%$. Simultaneously, Eq. (15-27) suppresses the overlap target weight to $m_{1,2}^{\mathrm{tar}} \approx 0.141$ (nonzero yet small) while retaining $m_{1,0}^{\mathrm{tar}} \approx 0.950$ on solo Frame $0$.

![Figure 82: DER decomposition, spatial-spectral TS-VAD, and GSS masks in a multi-speaker overlapping meeting](../figures_en/fig82_diarization_tsvad_gss.png)

Figure 82 traces this six-frame overlapping meeting from diarization diagnosis to beamformer gating:

- **Subplot (a) Two-lane RTTM (Rich Transcription Time Marked) ground-truth timeline (total reference $3.5\ \mathrm{s}$)**: Meeting time ($0.0$–$3.0\ \mathrm{s}$, $0.5\ \mathrm{s}$ frames) versus two horizontal speaker lanes. The blue bar marks Speaker 1 ($0.0$–$2.0\ \mathrm{s}$, $2.0\ \mathrm{s}$), the hatched orange bar marks Speaker 2 ($1.0$–$2.5\ \mathrm{s}$, $1.5\ \mathrm{s}$), and pink shading highlights the $[1.0, 2.0]\ \mathrm{s}$ double-talk interval where any single-label clusterer misses $1.0\ \mathrm{s}$.
- **Subplot (b) Three-component DER breakdown**: Stacked bars split Miss (blue), False Alarm (hatched red), and Confusion (cross-hatched orange) as percentages of $3.5\ \mathrm{s}$, comparing the single-label bound ($28.6\%$), confused two-cluster output ($57.1\%$), over-triggered case exceeding the dashed $100\%$ line ($114.3\%$), and spatial–spectral TS-VAD ($0.0\%$).
- **Subplot (c) TS-VAD posterior recovery on overlap frames**: Frame index $t \in \{0, \ldots, 5\}$ versus posterior $\gamma$. Voiceprint-only (dashed red) sags near $0.5$ on Frames $2, 3$, while joint spatial–spectral curves for Speaker 1 (solid blue) and Speaker 2 (dash-dotted green) stay above $0.83$ through the overlap.
- **Subplot (d) GSS covariance gating weights (extracting Speaker 1)**: Comparing raw $\gamma_1$ (dotted purple) against target-exclusive $m_{\mathrm{tar}}$ (solid blue) shows overlap Frames $2, 3$ strongly attenuated so solo Frames $0, 1$ dominate target estimation, while $m_{\mathrm{int}}$ (dashed red) tracks Speaker 2 solo Frame $4$ and silence Frame $5$.

<a name="sec-15-6"></a>

### 15.6 Far-Field Audio–Visual Multimodal Front-Ends: Heterogeneous Frame Rates, Pipeline Lag, and Lip Occlusion

#### Physical Timeline Mapping Between Audio STFT Frames and Video Exposure Frames

When smart displays, automotive cabins, or conferencing terminals include a camera, visual lip motion provides an auxiliary cue immune to room reverberation and acoustic crosstalk. Early milestones include [Looking to Listen (SIGGRAPH 2018)](https://arxiv.org/abs/1804.03619) and [The Conversation (Interspeech 2018)](https://arxiv.org/abs/1804.04121).

Subsequent models pair pretrained lip-reading encoders with cross-modal fusion, such as **MuSE** ([Pan et al., ICASSP 2021](https://arxiv.org/abs/2010.07775)) with ResNet18/V-TCN and audio–visual self-enrollment, and **AV-SepFormer** ([Lin et al., ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10094306)) using cross-attention. On physical hardware, engineers must first handle two forms of asynchrony:

1. **Non-integer frame-rate ratios**: Speech STFTs often run at $f_s = 16\ \mathrm{kHz}$ with $H = 256$ samples ($H_{\mathrm{a}} = 16\ \mathrm{ms}$, $62.5\ \mathrm{fps}$), whereas cameras commonly run at $f_{\mathrm{v}} = 25\ \mathrm{fps}$ ($T_{\mathrm{v}} = 40\ \mathrm{ms}$) or $30\ \mathrm{fps}$ ($33.33\ \mathrm{ms}$). With $T_{\mathrm{v}} / H_{\mathrm{a}} = 2.5$, every $2$ video frames span $5$ audio hops, alternating `[2, 3, 2, 3, ...]` reuse.
2. **Image Signal Processor (ISP) and transport pipeline lag**: Audio reaches the DSP via I2S/TDM in a few milliseconds, whereas CMOS readout, ISP processing, USB/MIPI transport, and face cropping routinely arrive **$\Delta t_{\mathrm{av}} = +60\ \mathrm{ms}$ to $+150\ \mathrm{ms}$** behind simultaneous sound.

We write both timelines explicitly (matching `map_video_to_audio_frames`). Because a camera shutter integrates light across its entire exposure window $[m T_{\mathrm{v}}, (m+1)T_{\mathrm{v}})$, the midpoint $t_{\mathrm{v}}[m] = (m + 0.5)T_{\mathrm{v}}$ represents the average physical instant of the captured lip pose; correspondingly, audio hop $\ell$ over $[\ell H_{\mathrm{a}}, (\ell+1)H_{\mathrm{a}})$ takes its midpoint $t_{\mathrm{a}}[\ell] = (\ell + 0.5)H_{\mathrm{a}}$ on the same physical clock.

Because camera lag delays host arrival of frame $m$ to $t_{\mathrm{v}}[m] + \Delta t_{\mathrm{av}} = (m + \tfrac{1}{2})T_{\mathrm{v}} + \Delta t_{\mathrm{av}}$, a streaming pipeline deciding at $t_{\mathrm{a}}[\ell]$ can read only frames that have **already arrived**, obeying one causal inequality:

$$\bigl(m+\tfrac{1}{2}\bigr)T_{\mathrm{v}}+\Delta t_{\mathrm{av}}\le t_{\mathrm{a}}[\ell]
\;\;\Longleftrightarrow\;\;
m\le\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}{T_{\mathrm{v}}}-\frac{1}{2}.$$

Taking the largest integer $m$ gives the $-\frac{1}{2}$ offset inside the floor formula of Eq. (15-30):

$$\begin{gathered}
t_{\mathrm{a}}[\ell]=\bigl(\ell+0.5\bigr)H_{\mathrm{a}},\\
m[\ell]=\left\lfloor\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}
{T_{\mathrm{v}}}-\frac{1}{2}\right\rfloor,\qquad
\mathrm{valid}[\ell]=\mathbf{1}\{m[\ell]\ge0\}.
\end{gathered}\tag{15-30}$$

In this model, audio decisions occur at the hop-center timestamp. A real STFT frame becomes available after the samples required by its window arrive. Measure camera readout and visual inference latency on the target hardware. A negative index means video is unavailable.

Both modes subtract `av_offset_s` from the audio center before selecting a video frame. The `offline_nearest_exposure` mode picks the exposure center closest to that query. When audio centers and video exposure timestamps are already on the same physical timeline, set `av_offset_s=0` to pair the recorded frames. For example, at $25\ \mathrm{fps}$, an audio center at $168\ \mathrm{ms}$ pairs with the offline exposure center at $180\ \mathrm{ms}$. If the code still subtracts $120\ \mathrm{ms}$, it queries $48\ \mathrm{ms}$ and pairs with $60\ \mathrm{ms}$.

#### Word-Initial Plosive and Fricative Clipping Induced by Positive Camera Lag

During a sustained vowel, delayed video may still show that the speaker is active. For a word-initial plosive or unvoiced fricative after a pause, a hard gate using earlier video can mistake the start of speech for silence.

Suppose speech begins at $t_{\mathrm{onset}}=\ell_0 H_{\mathrm{a}}$ with an $L_{\mathrm{cons}}$-frame consonant after closed-mouth silence. A hard gate based on lip motion can suppress an audio frame if video is unavailable or the latest available frame was exposed before $t_{\mathrm{onset}}$. The remaining consonant can pass once a post-onset frame arrives.

The fraction of those frames in this hard-gating model is $R_{\mathrm{clip}}$:

$$R_{\mathrm{clip}}=\frac{1}{L_{\mathrm{cons}}}
\sum_{\ell=\ell_0}^{\ell_0+L_{\mathrm{cons}}-1}
\mathbf{1}\!\Bigl\{m[\ell]<0\ \mathrm{or}\ \bigl(m[\ell]+0.5\bigr)T_{\mathrm{v}}
<t_{\mathrm{onset}}\Bigr\}.\tag{15-31}$$

Here $\mathbf{1}\{\cdot\}$ is the indicator function. In everyday speech, word-initial unvoiced consonants (like initial `/p/`, `/t/`, `/s/`) last roughly $100$–$160\ \mathrm{ms}$: once camera lag reaches $+120$ to $+160\ \mathrm{ms}$, the visual lip gate still reads stale closed-mouth frames across the entire consonant and slices off the start of the word ([E15-11](#e15-11)).

**Real-Voice Visual-Lag Clinic (G12 Part 2 — 160 ms Lag Onset Clipping)**: Compare zero-lag dual-state extraction against a $+160\ \mathrm{ms}$ camera-lag gate on the same female onset at $1.50\ \mathrm{s}$:

| Real-Voice Clip | Visual Gate State | Measured 1.50–1.66 s Onset Energy | What to Listen For |
|---|---|---|---|
| 1. [Zero-Lag Clean Dual-State TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Synchronized lip gate | **$0.00\ \mathrm{dB}$** (reference) | Crisp word-initial consonant and attack right at $1.50\ \mathrm{s}$ |
| 2. [160 ms Visual-Lag Gate](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | $+160\ \mathrm{ms}$ camera lag | **$-21.94\ \mathrm{dB}$** | Late gate opening chops off the $1.50$–$1.66\ \mathrm{s}$ initial consonant |

Equation (15-31) estimates clipping under the hard-gate model. In a deployed system, evaluate which visual features have arrived at each audio frame's actual decision time and whether the gate passes that frame. Buffering, analysis-window latency, and audio-only fallback can change the result.

Broadcast playback uses a separate timing definition. For the same event, subtract the sound presentation time from the picture presentation time. Positive values mean sound leads, and negative values mean sound lags. [ITU-R BT.1359-1, considering (g) and Note 1](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf#page=1) reports average detectability limits of about $-125$ and $+45\ \mathrm{ms}$ and average acceptability limits of about $-185$ and $+90\ \mathrm{ms}$. Everyday physics makes the sign asymmetry easy to remember: because light travels far faster than sound, human perception expects "lip motion before sound" (negative, sound lagging) and tolerates up to $-125\ \mathrm{ms}$ before noticing; by contrast, "sound before lip motion" (positive, sound leading) almost never occurs in nature, so listeners spot a mismatch at just $+45\ \mathrm{ms}$. A measured $100\ \mathrm{ms}$ sound lead at playback exceeds the study's average upper acceptability limit. The $\Delta t_{\mathrm{av}}$ in Eq. (15-30) measures internal time from video exposure to availability. Measure playback timing at the presentation endpoint.

Systems normally calibrate $\Delta t_{\mathrm{av}}$ with a synchronized flash-and-clap test and buffer audio by the same amount; this adds latency and still leaves baseline quantization wait at zero lag. Under tight local budgets (e.g., $15\ \mathrm{ms}$), let audio drive onset transients while visual cues update a slower spatial prior rather than hard-gating high frequencies.

#### Visual Confidence Gating and Smooth Audio-Only Fallback Under Lip Occlusion

Another common meeting-room failure is **lip occlusion**: lifting a mug, looking down, turning toward a whiteboard, or harsh backlighting. If a fusion network over-trusts vision, the audio–visual mask $M_{\mathrm{av}}[k, \ell] \in [0, 1]$ collapses toward $0$ and drops active speech.

A resilient design outputs frame-level **visual visibility confidence** $\alpha_\ell \in [0, 1]$ ($\alpha_\ell \to 1$ for clear frontal faces, intermediate on profile turns, and $\to 0$ under occlusion or dropped frames) to interpolate smoothly between audio-only $M_{\mathrm{audio}}[k, \ell]$ and joint $M_{\mathrm{av}}[k, \ell]$ (`av_confidence_gated_mask`):

$$\begin{aligned}
M_{\mathrm{fused}}[k,\ell]
&=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]\\
&\quad+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].
\end{aligned}\tag{15-32}$$

With $0\le\alpha_\ell\le1$, the fused mask remains in $[0,1]$ and reverts sample-for-sample to audio-only when $\alpha_\ell=0$. Because nonzero visual weights under partial occlusion can still attenuate target bins, validate the gating ramp on onset preservation and downstream recognition.

#### Worked Example 15-4: Heterogeneous Frame Alignment, +120 ms Lag Onset Clipping, and Occlusion Gating Check

Fix audio $f_s = 16\ \mathrm{kHz}$, hop $H_{\mathrm{a}} = 16\ \mathrm{ms}$ ($256$ samples), and video $f_{\mathrm{v}} = 25\ \mathrm{fps}$ ($T_{\mathrm{v}} = 40\ \mathrm{ms}$):

1. **Zero-lag online arrival**: Video centers arrive at $20, 60, 100, 140, 180,\ldots\ \mathrm{ms}$. The first five audio centers ($8, 24, 40, 56, 72\ \mathrm{ms}$) map to "unavailable, 0, 0, 0, 1"—never borrowing a future frame at $8\ \mathrm{ms}$—before settling into alternating 2/3-frame reuse (see `offline_nearest_exposure` for offline pairing).
2. **Online onset clipping at $+120\ \mathrm{ms}$ lag**: For an eight-frame onset starting at $160\ \mathrm{ms}$ (audio centers $168, 184, \ldots, 280\ \mathrm{ms}$), arrived video indices are $0, 1, 1, 1, 2, 2, 3, 3$, all centered $\le 140\ \mathrm{ms}$. Hard gating clips all eight frames ($128\ \mathrm{ms}$, $100\%$); Frame $4$ (centered at $180\ \mathrm{ms}$) arrives only at $300\ \mathrm{ms}$.
3. **Three-stage occlusion gating**: With steady audio-only mask $M_{\mathrm{audio}} = 0.82$, evaluating frontal view ($\alpha = 0.90, M_{\mathrm{av}} = 0.96$), profile turn ($\alpha = 0.40, M_{\mathrm{av}} = 0.65$), and full mug occlusion ($\alpha = 0.05, M_{\mathrm{av}} = 0.05$) via Eq. (15-32) gives $0.946$, $0.752$, and $0.7815$. Under full occlusion, ungated $M_{\mathrm{av}}$ drops from $0.96$ to $0.05$, while gated fusion holds $0.7815$.

![Figure 83: Heterogeneous frame rates, camera-lag clipping, and occlusion confidence fallback in far-field audio-visual front-ends](../figures_en/fig83_av_asynchrony_occlusion.png)

Figure 83 brings audio–visual alignment, onset clipping, and occlusion confidence fallback together (see Fig. 115(b) in §15.1 and §15.7 for multi-talker front-end latency and architecture comparisons):

- **Subplot (a) Latest arrived video frame at each audio decision**: Audio frame index $\ell$ versus arrived video index $m$ (gaps mark unavailable video). Solid blue ($0\ \mathrm{ms}$) and dashed red ($+120\ \mathrm{ms}$) show the 2/3-frame cadence and the nine-frame startup gap under lag.
- **Subplot (b) Word-initial consonant clipping from camera lag**: Lag $\Delta t_{\mathrm{av}}$ (ms) versus clipped percentage of the $128\ \mathrm{ms}$ onset, with the legend placed cleanly in the upper-left whitespace. Lags of $0, 40, 80, 120\ \mathrm{ms}$ clip $1, 4, 6, 8$ frames ($12.5\%, 50\%, 75\%, 100\%$); even zero lag includes cadence waiting.
- **Subplot (c) Smooth confidence-gated fallback under lip occlusion**: Shaded blocks $\ell = 6$–$9$ simulate hand occlusion. Ungated $M_{\mathrm{av}}$ (dashed red) plunges to $0.04$, while gated $M_{\mathrm{fused}}$ (solid blue) tracks $\alpha_\ell$ (dotted purple) smoothly back into the $0.74$–$0.78$ range.

<a name="sec-15-7"></a>

### 15.7 Multi-Party Meeting Transcription Architecture Selection: Cascaded Modular Pipelines vs. End-to-End Joint Modeling

#### Cascaded Pipelines (Diarization → GSS → ASR) vs. Joint Architectures (SOT / DiCoW) [★★ Advanced]

As illustrated in Fig. 115(b), far-field meeting transcription follows two main architectural paradigms. The first is a **modular cascaded pipeline** separating diarization, enhancement, and ASR—such as multi-channel TS-VAD $\to$ WPE + GSS beamforming $\to$ single-speaker ASR—widely benchmarked on CHiME-6/7/8 Distant ASR (DASR) and **NOTSOFAR-1** ([Vinnikov et al., Interspeech 2024](https://doi.org/10.21437/Interspeech.2024-1788)).

The second is **end-to-end or conditioned joint recognition**, exemplified by Serialized Output Training (SOT, [Kanda et al., Interspeech 2020](https://arxiv.org/abs/2003.12687)) and Diarization-Conditioned Whisper (DiCoW, [Polok et al., *Computer Speech & Language* 2026](https://doi.org/10.1016/j.csl.2025.101841)):

- **SOT** skips audio waveform separation entirely, inserting `<sc>` speaker-change tokens in one attention decoder to transcribe overlapping utterances in First-In, First-Out onset order.
- **DiCoW** converts frame-level multi-label diarization into four-state conditioning masks (silence, target solo, target overlap, non-target) injected into pretrained Whisper encoder layers via Frame-Level Diarization-Dependent Transformations (FDDT), decoding each speaker's text directly without waveform synthesis.

The table below contrasts all three paradigms across six engineering dimensions:

| Evaluation Dimension | Cascaded Pipeline (TS-VAD → GSS → ASR) | Serialized Joint Recognition (SOT) | Diarization-Conditioned Foundation Model (DiCoW) |
|---|---|---|---|
| **Outputs listenable isolated audio?** | **Yes** (produces estimated per-speaker waveforms for review, with leakage and distortion still requiring checks) | **No** (outputs only a `<sc>`-delimited multi-speaker token stream) | **No** (decodes target-speaker text directly from conditioned encoder representations) |
| **Physical multi-mic phase exploitation** | Uses complex spatial covariance; minimizes interference-plus-noise power subject to a steering constraint that specifies the desired target response | Depends on front-end multi-channel encoder layers; lacks explicit linear nulling guarantees | Relies on external diarization quality; encoder suppresses non-target speech in feature space |
| **End-to-end system lookahead latency** | High (global clustering and GSS statistics typically require several seconds of context buffering) | Version-dependent (original SOT 2020 uses full bidirectional encoding and FIFO output, not a stated streaming latency) | Moderate to high (bounded by front-end diarization window and Whisper chunk length) |
| **Results available for inspection** | GSS output waveforms, speaker activity, and ASR word sequences | Recognized words and `<sc>` markers; no per-speaker waveforms | Input activity masks and target-speaker transcripts |
| **Scalability to simultaneous overlap count** | Scales linearly with diarization track count (each talker beamformed independently over their active window) | No fixed structural speaker-count cap; the serialized sequence grows with total tokens (original experiments: $1$–$3$ speakers) | Executes one conditioned forward pass per detected active talker |
| **Few-shot domain hotword adaptation** | Swap back-end ASR language model or hotword list directly without retraining the front-end | Check support for hotword biasing; if fine-tuning is used, re-evaluate `<sc>` handling and WER | Original DiCoW warms up its new components before full-parameter fine-tuning |

Whenever human audio review is required (courtroom records, clinical QA, conferencing mix routing) or a calibrated $4$–$8$-mic array is available, `TS-VAD + WPE + GSS + single-speaker ASR` exposes inspectable waveforms, activity labels, and error sources separately. For text-only transcripts, compare `SOT` and `DiCoW` directly on target hardware for WER, latency, and memory.

Single-target recognition similarly contrasts **cascaded `TSE + ASR`** against **Target-Speaker ASR (`TS-ASR`)**. A cascade outputs listenable audio, swaps recognizers independently, and supports front-end SI-SDR evaluation; `TS-ASR` injects target cues straight into recognition, as in [Kanda et al. (Interspeech 2019)](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf#page=2) using i-vectors with auxiliary interference loss, or `DiCoW` conditioning Whisper on diarization.

**Multi-speaker WER definitions and a 10-word `cpWER` meeting ledger.** Unified formulations of `cpWER`, `tcpWER`, and MeetEval scoring appear in [Chapter 11 §11.2, Eq. (11-1)](11_selection-guide.md#sec-11-2) and [E11-17, Eq. (11-20)](11_selection-guide.md#e11-17) (see also [Chapter 8 §8.6](08_speech-separation.md#sec-8-6), [Chapter 10 §10.5](10_engineering-practice.md#sec-10-5), and [Chapter 11 §11.5.2](11_selection-guide.md#sec-11-5-2)).

A **10-word meeting ledger** makes both the $2M_w$ double penalty and global permutation boundary concrete: suppose **Speaker A says Utterance 1 ($3$ words) + Utterance 2 ($3$ words)** and **Speaker B says Utterance 3 ($4$ words)**—$10$ reference words total.

| Misattribution Case | Hyp Track A | Hyp Track B | Fixed Mapping Edits | Global Optimal Permutation (`cpWER`) |
|---|---|---|---:|---:|
| **Case 1: 100% accurate words, Utterance 2 sent to B** | Utt 1 ($3$ w) | Utt 2 ($3$ w) + Utt 3 ($4$ w) | $3$ del on A + $3$ ins on B $= 6$ | Identity stays optimal: **$6$ edits ($60\%$)** |
| **Case 2: All $6$ words of A dumped into B** | Empty ($0$ w) | Utt 1 + Utt 2 + Utt 3 ($10$ w) | $6$ del + $6$ ins $= 12$ ($120\%$) | Swap (Hyp B → Ref A, Hyp A → Ref B): $4$ ins + $4$ del = **$8$ edits ($80\%$)** |

In Case 1, every single word is recognized verbatim, yet mislabeling one $3$-word utterance incurs $2M_w = 6$ edits (`cpWER = 60%`). In Case 2, session-wide permutation swaps track identities, tightening $12$ fixed-map edits down to $8$ (`80%`). Always inspect diarization and ASR errors jointly. For emerging Audio-LLM and full-duplex speech-to-speech front-end requirements, see Direction 9 in [Appendix B §17.3](17_appendix-guide.md#sec-17-3).

<a id="same-meetings-transcript-scoring"></a>

**Scoring transcripts from the same meetings.** On NOTSOFAR-1 dev-set-2, BUT/JHU evaluated diarization-guided GSS cascades against FDDT-conditioned Whisper on the exact same real multi-channel meetings ([Polok et al., CHiME 2024, Table 1](https://www.isca-archive.org/chime_2024/polok24_chime.pdf#page=4), equal-weight session-mean tcpWER with a $5\ \mathrm{s}$ collar):

| Multichannel system on dev-set-2 | tcpWER |
|---|---:|
| BUT/JHU diarization + GSS + Whisper Medium | 29.6% |
| BUT/JHU FDDT + Whisper Large | 33.2% |
| BUT/JHU FDDT + Whisper Small | 36.9% |
| NOTSOFAR-1 baseline, CSS + ASR + diarization | 31.6% |

In this development-set setup, the GSS cascade beats Large FDDT by 3.6 percentage points (comparing full system configurations with different recognizers and training). The [original SOT experiments (§5.1)](https://www.isca-archive.org/interspeech_2020/kanda20b_interspeech.pdf#page=3) evaluate synthetic LibriSpeech mixtures and belong to a separate benchmark.

Separately, [Kocour et al. (ICASSP 2026, Table 4)](https://arxiv.org/html/2510.03723v2#S4.T4) compare two models on the same AMI single-distant-microphone recordings with annotated speaker activity: per-speaker DiCoW achieves 16.3% cpWER, while shared-decoder serialized SA-DiCoW achieves 18.1% cpWER.

**Comparing three paradigms on the same AMI distant excerpts.** Across three two-speaker overlapping excerpts from AMI ES2011a ($48.21\ \mathrm{s}$ total, $150$ reference words, containing $2.60, 0.22, 2.57\ \mathrm{s}$ of overlap), we compare single-mic cropping, two-mic WPE+GSS cascade, single-mic SOT, and single-mic DiCoW v3.3 under unified Whisper English normalization and per-excerpt optimal-permutation cpWER:

| Offline system | Insertions / deletions / substitutions | cpWER | Wall time (s) | RTF |
|---|---:|---:|---:|---:|
| Single mic, speaker intervals → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| Two-mic GSS, speaker intervals → Whisper Tiny | 12 / 15 / 38 | 43.3% | 32.64 | 0.68 |
| Two-mic GSS, full excerpts → Whisper Tiny | 103 / 14 / 41 | 105.3% | 24.76 | 0.51 |
| Single-mic ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| Single-mic DiCoW v3.3, annotated activity | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

Three practical findings emerge directly from these five offline runs:

1. **Multi-microphone enhancement lowers recognition errors**: Holding Whisper Tiny and speaker intervals fixed (rows 1–2), adding two-mic WPE+GSS cuts edits from 83 to 65 (a 12.0-point cpWER drop).
2. **Omitting activity cropping triggers heavy insertions and cpWER > 100%**: Decoding uncropped GSS streams (row 3) adds 91 insertions, pushing cpWER to 105.3%.
3. **Model capacity, conditioning inputs, and compute must be weighed together**: Single-mic SOT (22.7%) and annotated-activity DiCoW v3.3 (16.7%) lower WER further, yet DiCoW's per-speaker decoding raises offline real-time factor (RTF) to 3.28, and the systems differ in model size and activity supervision.

Benchmark comparisons also require one fixed aggregation rule. On 160 single-channel NOTSOFAR-1 eval-small sessions with annotated activity ($235,740$ reference words, $5\ \mathrm{s}$ collar), equal-weight session-mean tcpWER is 20.86%, whereas pooling all $51,532$ edits over total reference words gives 21.86%.

> **Scope and Reproducibility Note**: The six synthetic distance-bubble WAVs in §15.3 provide controlled verification of spherical curvature and 2-tap causal filtering; full three-tier logs and NumPy kernels are documented in [Exercises & Audio §18](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#tse-exercises-audio). Full environment dependencies, data slice boundaries, pinned model versions, and evaluation runners for the offline AMI and NOTSOFAR-1 comparisons live in the [Separation & Target Extraction Source Guide](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#target-extraction-diarization); offline wall times do not measure streaming time-to-first-word.

#### Enrolled Voiceprint Drift, Twin Timbre Collisions, and Cold-Start Engineering Countermeasures

When deploying Target Speaker Extraction (TSE), avoid mistaking clean studio enrollment scores for unconditional field reliability. Pure voiceprint clues exhibit four classic field degradations and countermeasures:

1. **Noise and changes in vocal production.** Speech recorded during quiet enrollment can yield a different speaker-match score when the same person raises their voice or their nasal resonance changes. The shift depends on the embedding model, enrollment material, and recording conditions. Calibrate thresholds on the same speakers across these conditions. Update the enrollment template on high-confidence target-only segments to limit contamination by other speakers.
2. **Same-gender close relatives or similar timbres**: Global embeddings alone can pull a similar-sounding bystander into target pauses. Anchor extraction jointly with the azimuth/range cone $(\hat\theta_0, \hat r_0)$ locked during the wake phrase.
3. **Short backchannel cold-start**: Brief replies under $300\ \mathrm{ms}$ (e.g., `"yes"`, `"hmm"`) offer thin phonetic coverage. Carry prior beam steering through tracking hold mechanisms ([Chapter 9 §9.3](09_source-tracking.md#sec-9-3)), and track missed short words separately from wrong beam switches.
4. **Enrollment crosstalk contamination and gated pooling**: Trailing pauses in hands-free enrollment often capture bystander interjections; energy-only VAD pooling blends both talkers into one dual-passband template. Gate enrollment frames with the target-exclusive mask of Eq. (15-27) prior to normalization (verified in [E15-14](#e15-14)).

<a name="sec-15-8"></a>

### 15.8 Engineering Troubleshooting Checklist and Selection Decision Tree

#### Common Field Failure Symptoms, Physical Root Causes, and Diagnostic Steps

When deploying conditional extraction, multi-speaker diarization, and audio–visual front-ends into hardware products, use this six-row diagnostic table to pinpoint root causes rapidly:

| Field Failure Symptom | High-Probability Physical or Algorithmic Root Cause | Quantitative Check and Engineering Fix |
|---|---|---|
| Bystander speech fragments or breathing frequently pop through while the target is silent | Training corpus contains only target-always-active clips, or scale-invariant SI-SDR alone imposes zero amplitude penalty on silent chunks | Audit target-silent slice ratio in training data (aim for $15\%$–$25\%$); enable the Eq. (15-6) dual-state floor loss and verify $\tau_{\mathrm{floor}}$ |
| During solo speech in a quiet room, `/s/`, `/sh/`, `/f/` unvoiced fricatives sound muffled or hollow | Two-slot separation network suffers single-speaker over-splitting, routing aperiodic high-frequency fricatives into the secondary slot | Inspect dual-slot energy-ratio histogram; deploy the Eq. (15-8) zero-overlap bypass threshold (e.g., $-18\ \mathrm{dB}$) to merge weak secondary slots back |
| Enabling near-field distance bubble quiets distant talkers but triggers loud background hiss | Array aperture too small at operating frequency ($r_1 \gg 2D^2/\lambda$); second-order spatial differencing causes $\mathrm{WNG}$ to collapse as $d^4$ | Plot full-band $\mathrm{WNG}(f)$ via Eq. (15-17); apply frequency-dependent regularization $\delta(f)$ or revert to first-order beamforming in low bands where $r_F(f) < r_1$ |
| Meeting VAD is accurate, yet $\mathrm{DER}$ plateaus stubbornly around $25\%$ during group discussion | Diarization back-end still uses single-label-per-frame spectral clustering, trapped above the Eq. (15-24) theoretical overlap miss bound | Measure ground-truth overlap duration divided by $T_{\mathrm{ref}}$; upgrade to EEND or multi-channel spatial–spectral TS-VAD multi-label outputs |
| Audio–visual front-end rejects noise well, except the first consonant after every pause gets swallowed | Camera ISP and USB transport introduce $+80$ to $+150\ \mathrm{ms}$ positive lag, feeding stale closed-mouth frames at speech onset | Record a flash-and-clap sync test clip to measure $\Delta t_{\mathrm{av}}$; insert a matched FIFO delay buffer on the audio path prior to multimodal fusion |
| Clear full sentences from one specific adjacent colleague leak through during target pauses | Colleague's interjection bled into the tail of enrollment audio; energy-only VAD pooling created a dual-passband enrollment vector | Inspect per-frame speaker posteriors across the enrollment buffer; apply [E15-14](#e15-14) target-exclusive probability gating to reject crosstalk frames or prompt re-enrollment |

#### Far-Field Target Extraction and Multi-Speaker Front-End Selection Checklist

Before locking down a front-end stack at project kickoff, consult the book's unified architecture selection decision tree in [Chapter 11 §11.2, Figure 108](11_selection-guide.md#sec-11-2) to position your hardware along the playback-AEC, reverberation-WPE, and low-power/overlap branches, then walk through four Chapter 15 questions in sequence:

1. **Is the goal "lock onto one person" or "transcribe everyone"?** Personal calls, directional hearing aid pickup, and post-wake commands favor lightweight TSE without global clustering latency; meeting minutes and group interviews require multi-label diarization.
2. **How different are the wavefront curvatures at the available aperture $D$?** Estimate the broadside curvature scale with Eq. (15-12), check unregularized white-noise gain with Eq. (15-17), and measure target attenuation and interferer leakage after regularization. For a three-microphone array with $D=16\ \mathrm{cm}$, $r_1=0.8\ \mathrm m$, and $c=343\ \mathrm{m/s}$, the $1$ and $3\ \mathrm{kHz}$ curvature scales are about $0.15$ and $0.45\ \mathrm m$. The corresponding $\mathrm{WNG}$ values are about $-24.5$ and $-15.0\ \mathrm{dB}$. Low-frequency sensor noise can be amplified considerably. Consider a larger synchronized aperture or other cues such as bone conduction or a voiceprint.
3. **Are cross-modal clocking and occlusion fallbacks in place?** Confirm that latency budgets tolerate camera pipeline buffering, and include the Eq. (15-32) confidence-gated fallback path (exact audio-only recovery at zero confidence, with partial-confidence gating verified on onset retention).
4. **Does downstream require "listenable waveforms" or "text only"?** When human review or frozen single-speaker ASR sits downstream, prefer `TS-VAD + GSS` linear beamforming (still auditing residual leakage and artifacts); for text-only output under tight compute, evaluate chunked `SOT` or `DiCoW`.

<a name="sec-15-9"></a>

### 15.9 Chapter Exercises (E15-01–E15-15)

The 15 exercises below span dual-state losses, single-speaker bypass protection, near-field distance bubbles, overlapped diarization bounds, spatial–spectral TS-VAD/GSS, audio–visual lag clipping, variable-speaker attractors, crosstalk-resilient enrollment, and FiLM modulation with occlusion fallback. Run all exercises or verify one item (e.g., `--exercise E15-02`) via:

```bash
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises --exercise E15-02
```

For staged study, the table below groups all 15 exercises in place into two tiers (all IDs and anchors remain unchanged):

| Study Tier | Exercise IDs (Jump In-Page) | Core Learning Objectives |
|---|---|---|
| **Core & Foundations** | [E15-01](#e15-01), [E15-02](#e15-02), [E15-03](#e15-03), [E15-06](#e15-06), [E15-07](#e15-07), [E15-09](#e15-09), [E15-11](#e15-11), [E15-12](#e15-12) | Dual-state loss, fricative bypass, distance-bubble closed form & 2-tap real FIR, DER breakdown & lower bound, TS-VAD fusion, camera-lag clipping |
| **★ Advanced & System Boundaries** | [E15-04](#e15-04), [E15-05](#e15-05), [E15-08](#e15-08), [E15-10](#e15-10), [E15-13](#e15-13), [E15-14](#e15-14), [E15-15](#e15-15) | Spherical-spreading mismatch, small-aperture regularization, $>100\%$ DER, exclusive GSS noise subtraction, EEND-EDA stopping, enrollment crosstalk, dynamic-range fallback |

<a id="e15-01"></a>

#### E15-01: Standard SI-SDR Singularity on Target-Silent Segments and Dual-State Floor Loss Calculation

**Problem**: Let orthogonal 4D vectors be $\vec s_{\mathrm{ref}} = [1, 1, -1, -1]^\top$ and interferer $\vec v = [1, -1, 1, -1]^\top$.

1. When the target is active with mixture $\vec x = \vec s_{\mathrm{ref}} + \vec v$ and output $\hat{\vec s} = 0.5\vec s_{\mathrm{ref}} + 0.05\vec v$, evaluate the dual-state loss Eq. (15-6);
2. When the target is silent ($\vec s_{\mathrm{ref}} = \vec 0$, $\vec x = \vec v$, $\tau_{\mathrm{floor}} = 10^{-3}$), identify where standard SI-SDR fails and evaluate the dual-state loss for $\hat{\vec s} = \vec 0$, $\sqrt{0.099}\,\vec v$, and $\vec v$.

**Solution**: Matching Worked Example 15-1:

1. With $\|\vec s_{\mathrm{ref}}\|_2^2 = 4 > 10^{-8}$, orthogonal projection gives $\alpha = 0.5$, $\|\vec s_{\mathrm{proj}}\|_2^2 = 1.0$, and $\|\vec e_{\mathrm{noise}}\|_2^2 = 0.01$, so $\mathrm{SI\text{-}SDR} = 20.0\ \mathrm{dB}$ and $\mathcal L_{\mathrm{dual}} = -20.0\ \mathrm{dB}$.
2. At $\vec s_{\mathrm{ref}} = \vec 0$, Eq. (15-4) hits a $0/0$ singularity. Switching to Eq. (15-7) with $E_{\mathrm{floor}} = 0.004$ maps the three outputs (energies $0, 0.396, 4.0$) to $0.0\ \mathrm{dB}$, $+20.0\ \mathrm{dB}$, and $10\log_{10}(1001) \approx +30.004\ \mathrm{dB}$.

<a id="e15-02"></a>

#### E15-02: Single-Speaker Zero-Overlap Bypass Threshold and Unvoiced Fricative Over-Splitting Recovery

**Problem**: Complementing [Chapter 8 E08-26](08_speech-separation.md#e08-26), isolate the two-slot TSE fricative bypass gate: primary output $\vec y_1 = [1.0, 0.0, -1.0, 0.0]^\top$, threshold $\eta_{\mathrm{dB}} = -18.0\ \mathrm{dB}$. For (a) fricative leakage $\vec y_2^{(a)} = [0.0, 0.1, 0.0, -0.1]^\top$ and (b) true overlap $\vec y_2^{(b)} = [0.0, 0.5, 0.0, -0.5]^\top$, compute $R_{21,\mathrm{dB}}$, the bypass decision, and final output energy.

**Solution**: Primary energy is $\|\vec y_1\|_2^2 = 2.0$. In Case (a), secondary energy is $0.02$, so $R_{21,\mathrm{dB}} = 10\log_{10}(0.02 / 2.0) = -20.0\ \mathrm{dB} < -18.0\ \mathrm{dB}$, triggering merge $\vec y_{\mathrm{out}} = \vec y_1 + \vec y_2^{(a)} = [1.0, 0.1, -1.0, -0.1]^\top$ with total energy $2.02$.

In Case (b), secondary energy is $0.5$, giving $R_{21,\mathrm{dB}} = 10\log_{10}(0.25) \approx -6.02\ \mathrm{dB} \ge -18.0\ \mathrm{dB}$; dual-stream separation is kept and $\vec y_{\mathrm{out}} = \vec y_1$ (energy $2.0$).

<a id="e15-03"></a>

#### E15-03: Closed-Form Weights, WNG, and Co-Directional Far-Field Suppression of a Three-Mic Broadside Distance Bubble

**Problem**: Continuing §15.3 Worked Example 15-2 ($c = 343\ \mathrm{m/s}$, $f = 3430\ \mathrm{Hz}$, $r_1 = 0.40\ \mathrm{m}$), use Eqs. (15-15)–(15-17) to compute outer phase lag $\phi_1$, $\mathrm{WNG}$ (dB), and power suppression at $r_2 = 4.00\ \mathrm{m}$ for $d = 0.10\ \mathrm{m}$ and $d = 0.02\ \mathrm{m}$.

**Solution**: Following Worked Example 15-2, $d = 0.10\ \mathrm{m}$ gives $\phi_1 \approx -44.32^\circ$, $\mathrm{WNG} \approx 0.37937$ ($-4.21\ \mathrm{dB}$), and $r_2 = 4.00\ \mathrm{m}$ ($\phi_2 \approx -4.499^\circ$) power ratio $0.01083$ ($19.65\ \mathrm{dB}$ suppression).

Shrinking to $d = 0.02\ \mathrm{m}$ yields $\phi_1 \approx -1.799^\circ$ and $\mathrm{WNG} \approx 6.571 \times 10^{-4}$ ($-31.82\ \mathrm{dB}$, $27.61\ \mathrm{dB}$ worse). Although ideal noise-free suppression reaches $19.99\ \mathrm{dB}$, amplifying thermal noise $1522\times$ makes it impractical.

<a id="e15-04"></a>

#### E15-04: Distance-Bubble Mismatch Analysis Between Phase-Only and Spherical-Spreading Attenuation Steering Models

**Problem**: At $d = 0.10\ \mathrm{m}$, $r_1 = 0.40\ \mathrm{m}$, and $f = 3430\ \mathrm{Hz}$, a free-field spherical wave adds Eq. (15-11) amplitude attenuation $\rho = r_1 / \sqrt{r_1^2 + d^2}$ at the outer sensors. (1) Compute $\rho$; (2) if the phase-only weights Eq. (15-15) receive this attenuated wave, how much does target power gain deviate from $0\ \mathrm{dB}$, and is the plane-wave null affected?

**Solution**: (1) The outer-to-center ratio is $\rho = 4 / \sqrt{17} \approx 0.97014$ (only $0.26\ \mathrm{dB}$ below center).

(2) Applying Eq. (15-15) to $[\rho u_1, 1, \rho u_1]^\top$ ($u_1 = e^{\mathrm{j}\phi_1}$) yields response $(\rho u_1 - 1)/(u_1 - 1)$ with squared magnitude $0.9717$, deviating by just $-0.125\ \mathrm{dB}$.

Because $w_{-1} + w_0 + w_{+1} = 0$ still holds, the null on $[1, 1, 1]^\top$ stays identically zero; re-solving Eq. (15-14) with attenuation gives matched $\mathrm{WNG} = -4.33\ \mathrm{dB}$ and $19.53\ \mathrm{dB}$ suppression at $4\ \mathrm{m}$.

<a id="e15-05"></a>

#### E15-05: Tikhonov Regularization Trade-Offs for an Ill-Conditioned Small-Aperture Distance Bubble

**Problem**: For $d = 0.02\ \mathrm{m}$, $r_1 = 0.40\ \mathrm{m}$, and $f = 3430\ \mathrm{Hz}$, evaluate Eq. (15-18) at $\delta \in \{0, 10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}\}$, tracking $\|\vec w\|_2$, $|B(r_1)|^2$, and $4.0\ \mathrm{m}$ residual $|B(r_2)|^2$, and summarize the governing trade-off.

**Solution**: At $\delta = 0$, $\|\vec w\|_2 \approx 39.01$, $|B(r_1)|^2 = 1.000$, and $|B(r_2)|^2 \approx 0.0100$; increasing $\delta$ through $10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}$ lowers $\|\vec w\|_2$ to $29.91, 15.47, 5.51$, while $|B(r_1)|^2$ drops to $0.780, 0.488, 0.325$ and $|B(r_2)|^2$ climbs to $0.037, 0.117, 0.197$.

With curvature lag barely $1.80^\circ$, the Hermitian angle $\theta_H = \arccos(|\vec a_\infty^H\vec a_1|/3) = \arcsin\!\bigl(\frac{2\sqrt{2}}{3}|\sin(\phi_1/2)|\bigr)$ narrows to $0.85^\circ$ (exact $0.8480^\circ$), so linear regularization can only trade noise amplification against target loss plus interferer leakage.

<a id="e15-06"></a>

#### E15-06: DER Decomposition and Label-Permutation Invariance Check on a Six-Frame Overlapping Meeting

**Problem**: For the six-frame matrix $\mathbf R$ of §15.5 (rows $[1, 1, 1, 1, 0, 0]$ and $[0, 0, 1, 1, 1, 0]$, $\Delta T = 0.5\ \mathrm{s}$) and hypothesis $\mathbf H$ (rows $[1, 1, 1, 0, 1, 0]$ and $[0, 0, 0, 1, 0, 1]$), compute $\mathbf M = \mathbf R\mathbf H^\top$, $\pi^\star$, the three error durations, and $\mathrm{DER}$; then swap rows of $\mathbf H$ to verify invariance.

**Solution**: Co-occurrence matrix $\mathbf M = \mathbf R\mathbf H^\top$ has rows $[3, 1]$ and $[2, 1]$ (entry $M_{2,1} = 2$ from frames $t = 2, 4$). Identity $\pi = (0, 1)$ matches $4$ frames versus $3$ for swap $(1, 0)$, selecting $\pi^\star = (0, 1)$.

Checking $t = 0\ldots 5$: Frames $2, 3$ miss $1$ speaker each ($1.0\ \mathrm{s}$), Frame $5$ adds $0.5\ \mathrm{s}$ FA, and Frame $4$ adds $0.5\ \mathrm{s}$ confusion. With $T_{\mathrm{ref}} = 3.5\ \mathrm{s}$, $\mathrm{DER} = 4/7 \approx 57.14\%$; swapping rows of $\mathbf H$ flips $\pi^\star$ to $(1, 0)$ with all four metrics unchanged.

<a id="e15-07"></a>

#### E15-07: Minimum DER Lower Bound of Hard Single-Label Clustering on Multi-Speaker Overlapped Speech

**Problem**: For a $10\ \mathrm{s}$ meeting with $5\ \mathrm{s}$ solo speech, $3\ \mathrm{s}$ two-speaker overlap, and $2\ \mathrm{s}$ three-speaker overlap, calculate $T_{\mathrm{ref}}$ and the minimum $\mathrm{DER}_{\min}^{\mathrm{single}}$ for any hard single-label clusterer, and verify the §15.5 six-frame bound in code.

**Solution**: Total reference time is $T_{\mathrm{ref}} = 5 + 6 + 6 = 17\ \mathrm{s}$. Outputting at most $1$ label per instant misses at least $3\ \mathrm{s}$ on double-talk and $4\ \mathrm{s}$ on triple-talk ($7\ \mathrm{s}$ total), fixing $\mathrm{DER}_{\min}^{\mathrm{single}} = 7 / 17 \approx 41.18\%$.

On the §15.5 six-frame excerpt, code confirms $2$ overlap frames, $1.0\ \mathrm{s}$ minimum miss, and lower bound $2/7 \approx 28.57\%$.

<a id="e15-08"></a>

#### E15-08: Constructive Example of Combined False Alarms and Misses Producing a Legitimate DER Above 100%

**Problem**: Against $\mathbf R$ from [E15-06](#e15-06) ($T_{\mathrm{ref}} = 3.5\ \mathrm{s}$), evaluate three-track hypothesis $\mathbf H$ with rows $[0, 0, 0, 0, 1, 1]$, $[0, 0, 1, 0, 1, 1]$, and $[1, 1, 0, 0, 1, 1]$. Compute the padded $3 \times 3$ optimal permutation, error durations, and exact $\mathrm{DER}$, explaining why scripts should not clamp $\mathrm{DER}$ at $100\%$.

**Solution**: Zero-padding $\mathbf R$ yields $3 \times 3$ co-occurrence matrix $\mathbf M_3$ with rows $[0, 1, 2]$, $[1, 2, 1]$, and $[0, 0, 0]$, selecting $\pi^\star = (2, 1, 0)$ ($4$ hits).

Comparing $N_{\mathrm{ref}}(t) = [1, 1, 2, 2, 1, 0]$ against $N_{\mathrm{hyp}}(t) = [1, 1, 1, 0, 3, 3]$ gives $3$ misses ($1.5\ \mathrm{s}$ on Frames $2, 3$), $5$ false alarms ($2.5\ \mathrm{s}$ on Frames $4, 5$), and $0\ \mathrm{s}$ confusion. Total error is $4.0\ \mathrm{s}$ and $\mathrm{DER} = 8/7 \approx 114.29\%$; clamping at $100\%$ would hide differences between one versus multiple spurious silence tracks.

<a id="e15-09"></a>

#### E15-09: TS-VAD Log-Odds Bayesian Fusion of Spatial Phase Difference and Voiceprint Similarity

**Problem**: With $\pi_s = 0.5$, $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$, and $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$, Frame $3$ measures spatial/voiceprint cosines $(0.80, 0.47)$ for Speaker 1 and $(0.81, 0.49)$ for Speaker 2. Compute voiceprint-only ($\kappa_{\mathrm{sp}} = 0$) versus joint posteriors, and explain why they can sum above $1$.

**Solution**: Prior log-odds is $0$. Voiceprint alone gives $\eta_1 = 0.08$ ($\gamma_1 \approx 0.520$) and $\eta_2 = 0.16$ ($\gamma_2 \approx 0.540$), near random guessing.

Adding IPD raises $\eta_1 = 1.73$ ($\gamma_1 \approx 0.849$) and $\eta_2 = 1.84$ ($\gamma_2 \approx 0.863$). The sum $\gamma_1 + \gamma_2 \approx 1.712 > 1$ is the expected number of active speakers given this frame's observations. With two speakers, a sum above $1$ implies that the model assigns some probability to overlap. The actual activities in the frame remain uncertain.

<a id="e15-10"></a>

#### E15-10: Constructing GSS Target-Exclusive Masks from TS-VAD Soft Posteriors to Drive MVDR Beamforming

**Problem**: Using overlap posteriors $(\gamma_1, \gamma_2) = (0.849, 0.863)$ from [E15-09](#e15-09), contrast raw $\gamma_1$ against Eq. (15-27) exclusive mask $m_1^{\mathrm{tar}} = \gamma_1(1 - \gamma_2)$ for estimating target covariance, check the interferer-direction gain difference in the companion two-mic MVDR simulation, and explain why omitting background-noise $\hat{\mathbf R}_{vv}$ subtraction is negligible at high SNR yet essential at low SNR.

**Solution**: Raw $\gamma_1 = 0.849$ injects concurrent Speaker 2 energy into $\hat{\mathbf R}_{ss}^{(1)}$ with weight $0.849$, causing MVDR to protect the interferer direction; Eq. (15-27) lowers the overlap weight to $m_1^{\mathrm{tar}} = 0.849 \times 0.137 \approx 0.116$, curbing overlap contamination.

In the 60-subframe two-mic simulation, exclusive-mask GSS-MVDR suppresses Speaker 2 to $\approx -30.5\ \mathrm{dB}$ versus $\approx -19.2\ \mathrm{dB}$ for raw masking (an extra $11.3\ \mathrm{dB}$ rejection).

Because this simulation uses noise amplitude $0.05$ ($+26\ \mathrm{dB}$ SNR, $\rho = 400$), the unsubtracted shrinkage factor $(M\rho + 1)/(M\rho + M) = 801/802 \approx 0.9988$ ($-0.01\ \mathrm{dB}$) is tiny; in a $0\ \mathrm{dB}$ room, however, Eq. (15-28) background-noise $\hat{\mathbf R}_{vv}$ subtraction and PSD projection prevent roughly $-3$ to $-4\ \mathrm{dB}$ target loss.

<a id="e15-11"></a>

#### E15-11: Quantitative Onset-Consonant Energy Clipping Under Positive Camera Pipeline Lag

**Problem**: Under §15.6 Worked Example 15-4 ($H_{\mathrm{a}} = 16\ \mathrm{ms}$, $f_{\mathrm{v}} = 25\ \mathrm{fps}$, $T_{\mathrm{v}} = 40\ \mathrm{ms}$), a talker starts an $L_{\mathrm{cons}} = 8$-frame ($128\ \mathrm{ms}$) word-initial fricative at $\ell_0 = 10$ ($t_{\mathrm{onset}} = 160\ \mathrm{ms}$). Using Eqs. (15-30)–(15-31), compute clipped frame counts and loss percentages for $\Delta t_{\mathrm{av}} \in \{0, 40, 80, 120\}\ \mathrm{ms}$.

**Solution**: The consonant spans $\ell = 10, \ldots, 17$ (centers $168, 184, 200, 216, 232, 248, 264, 280\ \mathrm{ms}$). Pre-onset video frames are $m \le 3$ (centers $\le 140\ \mathrm{ms}$) and the first open-mouth center is $180\ \mathrm{ms}$, so online arrival clips every audio frame with $t_{\mathrm{a}}[\ell] < 180\ \mathrm{ms} + \Delta t_{\mathrm{av}}$.

Enumerating arrived frames yields $1, 4, 6, 8$ clipped frames ($12.5\%, 50\%, 75\%, 100\%$) for lags $0, 40, 80, 120\ \mathrm{ms}$. Before the first arrival, `valid_video_mask=False`; index $-1$ must not read the array's last element.

<a id="e15-12"></a>

#### E15-12: Two-Tap Causal Real FIR Implementation of a Broadside Distance Bubble and Three-Tier Error Verification

**Problem**: For the §15.3 synthetic audio setup ($f_s = 16\ \mathrm{kHz}$, $f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$, $f_{\mathrm{int}} = 2500\ \mathrm{Hz}$, $r_1 = 0.40\ \mathrm{m}$, $r_2 = 4.00\ \mathrm{m}$, $m \in \{0, 1, 2\}$): (1) prove that Eq. (15-19) yields $\sum_{m=0}^2 h_m[0] = 0$ and $\sum_{m=0}^2 h_m[1] = 0$; (2) compare steady-window NMSEs across analytical, float64, and PCM16 tiers for far-field DSB, the $10\ \mathrm{cm}$ bubble, and the $2\ \mathrm{cm}$ bubble.

**Solution**: (1) Broadside plane-wave nulling $\vec w^H [1, 1, 1]^\top = 0$ gives $\sum_{m=0}^2 w_m = 0$, so both $\sum_m \operatorname{Re}(w_m) = 0$ and $\sum_m \operatorname{Im}(w_m) = 0$. Summing Eq. (15-19) gives $\sum_m h_m[1] = \frac{1}{\sin\Omega_{\mathrm{tar}}}\sum_m\operatorname{Im}(w_m) = 0$ and $\sum_m h_m[0] = \sum_m\operatorname{Re}(w_m) - \cos\Omega_{\mathrm{tar}}\sum_m h_m[1] = 0$, ensuring Eq. (15-20) outputs $y[n] \equiv 0$ for any broadside plane wave $x_m[n] = p[n]$.

(2) Steady-window NMSEs align closely across all three tiers: far-field DSB scores $1.2227$ (analytical/float64) and $1.2226$ (PCM16); the $10\ \mathrm{cm}$ bubble drops to $0.0246$ in all tiers ($21.72\ \mathrm{dB}$ suppression of the $4\ \mathrm{m}$ interferer, leaving mainly sensor noise); the $2\ \mathrm{cm}$ bubble climbs to $2.2762$ (analytical/float64) and $2.2760$ (PCM16), with the $1\text{–}2 \times 10^{-4}$ tail from 16-bit rounding.

<a id="e15-13"></a>

#### E15-13: EEND-EDA Attractor Existence Gating and Fixed-Slot Error Lower Bounds

**Problem**: Given $D = 3$ frame features $\mathbf E \in \mathbb{R}^{3 \times T}$, an attractor decoder emits $\vec a_s \in \mathbb{R}^3$ gated by $\vec w_{\mathrm{exist}} = [1, 1, 1]^\top$, $b = -1.0$, and threshold $0.5$ to retain $\hat S$ attractors in $\mathbf A = [\vec a_1, \ldots, \vec a_{\hat S}]$:

$$\begin{aligned}
p_s&=\sigma\bigl(\vec w_{\mathrm{exist}}^\top\vec a_s+b\bigr),\\
\hat{\mathbf Y}
&=\sigma\bigl(\mathbf A^\top\mathbf E\bigr)
\in(0,1)^{\hat S\times T}.
\end{aligned}\tag{15-33}$$

1. For two-speaker attractors $\vec a_1 = [2, 0, 0]^\top$, $\vec a_2 = [0, 2, 0]^\top$, $\vec a_3 = [0.1, 0.1, 0]^\top$, compute $p_1, p_2, p_3$ and $\hat S$;
2. For a three-speaker scene ($T = 4$ frames at $0.5\ \mathrm{s}$) with $\mathbf R_{\mathrm{3spk}}$ rows $[1, 1, 1, 0]$, $[0, 1, 1, 0]$, $[0, 0, 1, 1]$, $\mathbf E$ rows $[2, 2, 2, -2]$, $[-2, 2, 2, -2]$, $[-2, -2, 2, 2]$, and attractors $2\vec e_1, 2\vec e_2, 2\vec e_3$ plus $\vec a_4 = [0.1, 0.1, 0.1]^\top$, compare EEND-EDA's $\mathrm{DER}$ against the minimum $\mathrm{DER}$ of any fixed two-slot PIT model.

**Solution**: (1) Existence log-odds are $+1.0, +1.0, -0.8$, giving $p_1 = p_2 = \sigma(1.0) \approx 0.731059 \ge 0.5$ and $p_3 = \sigma(-0.8) \approx 0.310026 < 0.5$, stopping at $\hat S = 2$.

(2) Total reference frames equal $3 + 2 + 2 = 7$ ($T_{\mathrm{ref}} = 3.5\ \mathrm{s}$, triple overlap at $t = 2$). EEND-EDA stops at $\hat S = 3$ ($p_4 = \sigma(-0.7) \approx 0.331812 < 0.5$); $\mathbf A^\top\mathbf E$ equals $+4$ at active cells and $-4$ at inactive cells, achieving $\mathrm{DER}_{\mathrm{EDA}} = 0.00\%$.

By contrast, any fixed two-slot ($K_{\mathrm{fixed}} = 2$) model matches at most two speakers, incurring at least $2$ error frames ($1.0\ \mathrm{s}$, miss or confusion) and a minimum DER of $2 / 7 \approx 28.57\%$ (verified in the companion attractor and enrollment robustness kernel).

<a id="e15-14"></a>

#### E15-14: Enrollment Crosstalk Contamination and Target-Exclusive Gating in Conditional Target Extraction

**Problem**: Let unit-norm target and interferer embeddings satisfy $\|\vec e_1\|_2 = \|\vec e_2\|_2 = 1$ with cosine $\rho_{12} = \vec e_1^\top\vec e_2 \in (-1, 1)$. Blending proportion $\alpha > 0$ of interferer crosstalk and normalizing produces:

$$\begin{aligned}
\vec e_{\mathrm{cont}}
&=\frac{\vec e_1+\alpha\vec e_2}
{\|\vec e_1+\alpha\vec e_2\|_2},\\
\vec e_{\mathrm{cont}}^\top\vec e_1
&=\frac{1+\alpha\rho_{12}}
{\sqrt{1+2\alpha\rho_{12}+\alpha^2}}.
\end{aligned}\tag{15-34}$$

1. At $\alpha = 0.5$, compute target and interferer cosines for $\rho_{12} = 0$ and $\rho_{12} = 0.3$, plus the orthogonal interferer gate inflation under $g_k = \sigma(8(\vec e^\top\vec e_k - 0.40))$;
2. For a $6$-frame buffer—first $4$ frames target solo ($\vec e_1 = [1, 0, 0]^\top$, $\mathrm{SNR}_t = 20\ \mathrm{dB}$, $\gamma_{1,t} = 0.95, \gamma_{2,t} = 0.04$) and last $2$ frames interferer ($\vec e_2 = [0, 1, 0]^\top$, $\mathrm{SNR}_t = 15\ \mathrm{dB}$, $\gamma_{1,t} = 0.05, \gamma_{2,t} = 0.92$)—compare energy-only pooling ($\mathrm{SNR}_t \ge 10\ \mathrm{dB}$) against Eq. (15-27) exclusive gating ($m_{1,t}^{\mathrm{tar}} \ge 0.60$).

**Solution**: (1) With $Z = \sqrt{1 + 2\alpha\rho_{12} + \alpha^2}$, interferer cosine is $(\rho_{12} + \alpha)/Z$. At $\alpha = 0.5, \rho_{12} = 0$ ($Z = \sqrt{5}/2$), target cosine drops to $2/\sqrt{5} \approx 0.894427$ ($26.57^\circ$ drift) and interferer cosine rises to $1/\sqrt{5} \approx 0.447214$, inflating the gate from $\sigma(-3.2) \approx 0.039166$ to $0.593320$ ($15.15\times$). At $\rho_{12} = 0.3$ ($Z = \sqrt{1.55}$), target cosine is $0.923702$ while interferer cosine climbs to $0.642575$.

(2) Energy-only VAD keeps all $6$ frames and yields $[2/\sqrt{5}, 1/\sqrt{5}, 0]^\top$ (matching $\alpha = 0.5$ contamination). Applying Eq. (15-27) yields $m_{1,t}^{\mathrm{tar}} = 0.912 \ge 0.60$ on the first $4$ frames and $0.004 < 0.60$ on the last $2$ frames, recovering exact $[1, 0, 0]^\top$ (`gated_enrollment_pooling`).

<a id="e15-15"></a>

#### E15-15: FiLM Affine Modulation Conditioning and Lip-Occlusion Visual Confidence Gating Fallback

**Problem**:

1. **FiLM dynamic-range robustness (§15.2)**: Given $\vec h = [2.0, -1.0]^\top$ (raw ratio $4.0$, $+6.02\ \mathrm{dB}$), Eq. (15-1) maps targets A and B to $\vec\gamma_A = [1.5, 0.2]^\top, \vec\beta_A = [0.1, 0.0]^\top$ and $\vec\gamma_B = [0.2, 1.5]^\top, \vec\beta_B = [0.0, 0.1]^\top$. Compute Eq. (15-2) outputs and contrast swing, comparing against additive $\vec h + \vec\beta_k$ (including $10\times$ scaled input $10\vec h$).
2. **Lip-occlusion log-odds gating (§15.6)**: Parallel to Eq. (15-32), consider

$$\begin{aligned}
\ell_{\mathrm{AV}}&=\ell_A+w_v(c_v)\,\ell_V,\\
p_{\mathrm{AV}}&=\sigma(\ell_{\mathrm{AV}})
=\frac{1}{1+e^{-\ell_{\mathrm{AV}}}},\\
w_v(c_v)&=\operatorname{clip}\!\left(
\frac{c_v-c_{\min}}{c_{\max}-c_{\min}},\,0,\,1\right),
\end{aligned}$$

with $c_{\min} = 0.3, c_{\max} = 0.8$. Given $\ell_A = +2.0$ and occluded $\ell_V = -4.0$, compute $p_A, p_V$, and $(\ell_{\mathrm{AV}}, p_{\mathrm{AV}})$ for (a) ungated ($w_v = 1.0$), (b) severe occlusion ($c_v = 0.25$), and (c) partial occlusion ($c_v = 0.45$), plus the critical confidence $c_v^\star$.

**Solution**: (1) Evaluating Eq. (15-2) (`E15-15` in `chapter15_exercises`):

- **Target A**: $\vec h'_A = [3.1, -0.2]^\top$, ratio $240.25$ ($+23.81\ \mathrm{dB}$);
- **Target B**: $\vec h'_B = [0.4, -1.4]^\top$, ratio $4/49 \approx 0.081633$ ($-10.88\ \mathrm{dB}$).

Switching A to B yields a $34.69\ \mathrm{dB}$ contrast swing, whereas pure additive bias gives $+6.44\ \mathrm{dB}$ vs. $+6.94\ \mathrm{dB}$ ($-0.49\ \mathrm{dB}$ shift) without flipping dominance.

At $10\vec h$, FiLM preserves a $34.97\ \mathrm{dB}$ swing (near the scale-invariant limit $40\log_{10}(1.5/0.2) \approx 35.00\ \mathrm{dB}$), whereas additive bias shrinks to $-0.04\ \mathrm{dB}$, demonstrating why multiplicative scaling $\vec\gamma$ is essential.

(2) Single-modality posteriors are $p_A = \sigma(2.0) \approx 0.880797$ and $p_V = \sigma(-4.0) \approx 0.017986$:

| Gating Regime | Visual Confidence $c_v$ | Visual Weight $w_v$ | Fused Log-Odds $\ell_{\mathrm{AV}}$ | Fused Posterior $p_{\mathrm{AV}}$ | Decision ($p_{\mathrm{AV}} \ge 0.5$) |
|---|---:|---:|---:|---:|---|
| Ungated fixed fusion | — | $1.00$ | $-2.00$ | $0.119203$ | False silence (target dropout) |
| Severe occlusion fallback | $0.25$ | $0.00$ | $+2.00$ | $0.880797$ | Active (clean audio-only fallback) |
| Partial occlusion down-weighting | $0.45$ | $0.30$ | $+0.80$ | $0.689974$ | Active (false-negative damped) |

Setting $\ell_{\mathrm{AV}} = 2.0 - 4.0\,w_v = 0$ gives $w_v^\star = 0.50$ and $c_v^\star = 0.55$. Severe occlusion ($c_v = 0.25$) recovers exact audio-only performance ($0.880797$); partial occlusion ($c_v = 0.45$) holds $p_{\mathrm{AV}} \approx 0.689974 > 0.5$, though still below audio-only, so gating is not a universal non-degradation guarantee.

<a name="sec-15-10"></a>

### 15.10 Primary References and Further Reading

#### Core Literature on Conditional Extraction, Near-Field Bubbles, Multi-Speaker Diarization, and Audio–Visual Front-Ends

**Conditional Modulation, Speaker Backbones, and Target Speaker Extraction**

- Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018), *FiLM: Visual Reasoning with a General Conditioning Layer*, AAAI 2018 ([arXiv:1709.07871](https://arxiv.org/abs/1709.07871)).
- Snyder, D., Garcia-Romero, D., Sell, G., Povey, D., & Khudanpur, S. (2018), *X-Vectors: Robust DNN Embeddings for Speaker Recognition*, ICASSP 2018, pp. 5329–5333 ([DOI](https://doi.org/10.1109/ICASSP.2018.8461375)).
- Desplanques, B., Thienpondt, J., & Demuynck, K. (2020), *ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification*, Interspeech 2020 ([arXiv:2005.07143](https://arxiv.org/abs/2005.07143)).
- Chen, S., et al. (2022), *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing*, *IEEE JSTSP*, 16(6), 1505–1518 ([DOI](https://doi.org/10.1109/JSTSP.2022.3188113)).
- Žmolíková, K., Delcroix, M., Ochiai, T., Kinoshita, K., Černocký, J., & Yu, D. (2023), *Neural Target Speech Extraction: An Overview*, *IEEE Signal Processing Magazine*, 40(3), 8–29 ([DOI](https://doi.org/10.1109/MSP.2023.3240008)).
- Žmolíková, K., et al. (2019), *SpeakerBeam: Speaker Aware Neural Network for Target Speaker Extraction in Speech Mixtures*, *IEEE JSTSP*, 13(4), 800–814 ([DOI](https://doi.org/10.1109/JSTSP.2019.2922820)).
- Wang, Q., et al. (2019), *VoiceFilter: Targeted Voice Separation by Speaker-Conditioned Spectrogram Masking*, Interspeech 2019 ([arXiv:1810.04826](https://arxiv.org/abs/1810.04826)).
- Delcroix, M., et al. (2020), *Improving Speaker Discrimination of Target Speech Extraction With Time-Domain SpeakerBeam*, ICASSP 2020 ([DOI](https://doi.org/10.1109/ICASSP40776.2020.9054683)).
- Ge, M., Xu, C., Wang, L., Chng, E. S., Dang, J., & Li, H. (2020), *SpEx+: A Complete Time Domain Speaker Extraction Network*, Interspeech 2020 ([arXiv:2005.04686](https://arxiv.org/abs/2005.04686)).
- Jenrungrot, T., Jayaram, V., Seitz, S. M., & Kemelmacher-Shlizerman, I. (2020), *The Cone of Silence: Speech Separation by Localization*, NeurIPS 2020 ([arXiv:2010.06007](https://arxiv.org/abs/2010.06007)).
- Borsdorf, M., Xu, C., Li, H., & Schultz, T. (2021), *Universal Speaker Extraction in the Presence and Absence of Target Speakers for Speech of One and Two Talkers*, Interspeech 2021, pp. 1469–1473 ([DOI](https://doi.org/10.21437/Interspeech.2021-1939)).
- Delcroix, M., et al. (2022), *Listen only to me! How well can target speech extraction handle false alarms?*, Interspeech 2022, pp. 216–220 ([DOI](https://doi.org/10.21437/Interspeech.2022-11252)).
- Veluri, B., Itani, M., Chan, J., Yoshioka, T., & Gollakota, S. (2023), *Semantic Hearing: Programming Acoustic Scenes with Binaural Hearables*, ACM UIST 2023 ([DOI](https://doi.org/10.1145/3586183.3606779)).
- Yu, J., Chen, H., Luo, Y., Gu, R., & Weng, C. (2023), *High Fidelity Speech Enhancement with Band-split RNN*, Interspeech 2023, pp. 2483–2487 ([DOI](https://doi.org/10.21437/Interspeech.2023-1433)).
- Gu, R., & Luo, Y. (2024), *ReZero: Region-Customizable Sound Extraction*, *IEEE/ACM TASLP*, 32, 2576–2589 ([DOI](https://doi.org/10.1109/TASLP.2024.3393713)).
- Quan, C., & Li, X. (2024), *SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation*, *IEEE/ACM TASLP*, 32, 1310–1323 ([DOI](https://doi.org/10.1109/TASLP.2024.3357036)).
- Zeng, B., & Li, M. (2025), *USEF-TSE: Universal Speaker Embedding Free Target Speaker Extraction*, *IEEE TASLP*, 33, 2110–2124 ([arXiv:2409.02615](https://arxiv.org/abs/2409.02615)).

**Near-Field Acoustic Distance Bubbles and Wearable Enhancement**

- Chatterjee, I., et al. (2022), *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022 ([DOI](https://doi.org/10.1145/3498361.3538933)).
- Chen, T., et al. (2024), *Hearable devices with sound bubbles*, *Nature Electronics*, 7, 1047–1058 ([DOI](https://doi.org/10.1038/s41928-024-01276-z)).

**Multi-Label Speaker Diarization, Streaming Extensions, and GSS**

- Boeddeker, C., et al. (2018), *Front-end Processing for the CHiME-5 Dinner Party Scenario*, CHiME-5 Workshop 2018 ([ISCA Archive](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)).
- Fujita, Y., et al. (2019), *End-to-End Neural Speaker Diarization with Permutation-Free Objectives*, Interspeech 2019 ([DOI](https://doi.org/10.21437/Interspeech.2019-2899)).
- Medennikov, I., et al. (2020), *Target-Speaker Voice Activity Detection: A Novel Approach for Multi-Speaker Diarization in a Dinner Party Scenario*, Interspeech 2020 ([arXiv:2005.07272](https://arxiv.org/abs/2005.07272)).
- Xue, Y., et al. (2021), *Online End-to-End Neural Diarization with Speaker-Tracing Buffer*, IEEE SLT 2021 ([DOI](https://doi.org/10.1109/SLT48900.2021.9383523)).
- Horiguchi, S., et al. (2022), *Encoder-Decoder Based Attractors for End-to-End Neural Diarization*, *IEEE/ACM TASLP*, 30, 1493–1507 ([DOI](https://doi.org/10.1109/TASLP.2022.3162080)).
- Horiguchi, S., et al. (2023), *Online Neural Diarization of Unlimited Numbers of Speakers Using Global and Local Attractors*, *IEEE/ACM TASLP*, 31, 706–720 ([DOI](https://doi.org/10.1109/TASLP.2022.3233237)).
- Plaquet, A., & Bredin, H. (2023), *Powerset Multi-Class Cross Entropy Loss for Neural Speaker Diarization*, Interspeech 2023 ([DOI](https://doi.org/10.21437/Interspeech.2023-205)).
- Park, T. J., et al. (2025), *Sortformer: A Novel Approach for Permutation-Resolved Speaker Supervision in Speech-to-Text Systems*, ICML 2025 ([arXiv:2409.06656](https://arxiv.org/abs/2409.06656)).
- Medennikov, I., Park, T. J., et al. (2025), *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*, Interspeech 2025 ([arXiv:2507.18446](https://arxiv.org/abs/2507.18446)).
- Han, J., et al. (2025), *Leveraging Self-Supervised Learning for Speaker Diarization* (DiariZen), ICASSP 2025 ([arXiv:2409.09408](https://arxiv.org/abs/2409.09408)).

**Far-Field Audio–Visual Fusion, Meeting Benchmarks, and Joint Transcription**

- ITU-R Recommendation BT.1359-1 (1998), *Relative Timing of Sound and Vision for Broadcasting*.
- Ephrat, A., et al. (2018), *Looking to Listen at the Cocktail Party*, ACM SIGGRAPH 2018 ([arXiv:1804.03619](https://arxiv.org/abs/1804.03619)).
- Afouras, T., Chung, J. S., & Zisserman, A. (2018), *The Conversation: Deep Audio-Visual Speech Enhancement*, Interspeech 2018 ([arXiv:1804.04121](https://arxiv.org/abs/1804.04121)).
- Kanda, N., et al. (2019), *Auxiliary Interference Speaker Loss for Target-Speaker Speech Recognition*, Interspeech 2019, pp. 236–240 ([DOI](https://doi.org/10.21437/Interspeech.2019-1126); [paper PDF](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf)).
- Kanda, N., et al. (2020), *Serialized Output Training for End-to-End Overlapped Speech Recognition*, Interspeech 2020 ([arXiv:2003.12687](https://arxiv.org/abs/2003.12687)).
- Pan, Z., Tao, R., Xu, C., & Li, H. (2021), *MuSE: Multi-Modal Target Speaker Extraction with Visual Cues*, ICASSP 2021 ([arXiv:2010.07775](https://arxiv.org/abs/2010.07775)).
- Lin, J., et al. (2023), *AV-SepFormer: Cross-Attention SepFormer for Audio-Visual Target Speaker Extraction*, ICASSP 2023 ([DOI](https://doi.org/10.1109/ICASSP49357.2023.10094306)).
- von Neumann, T., Boeddeker, C., Delcroix, M., & Haeb-Umbach, R. (2023), *MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems*, CHiME-7 Workshop 2023 ([DOI](https://doi.org/10.21437/CHiME.2023-6)).
- Vinnikov, A., et al. (2024), *NOTSOFAR-1 Challenge: New Datasets, Baseline, and Tasks for Distant Meeting Transcription*, Interspeech 2024 ([DOI](https://doi.org/10.21437/Interspeech.2024-1788)).
- Polok, A., et al. (2026), *DiCoW: Diarization-Conditioned Whisper for Target Speaker Automatic Speech Recognition*, *Computer Speech & Language*, Vol. 95, 101841 ([DOI](https://doi.org/10.1016/j.csl.2025.101841)).

---

> 📄 Page Info: 8 figures (also references Chapter 11, Figure 108) | [Back to Overview](00_overview.md)
