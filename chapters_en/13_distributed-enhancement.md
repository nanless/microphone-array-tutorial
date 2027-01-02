🌐 [简体中文](../chapters/13_distributed-enhancement.md) ｜ **English**

> **Chapter 13 · Extended Topic II (Distributed Cooperative Enhancement)** | [Overview](00_overview.md) | Previous: [Chapter 12](12_acoustic-imaging.md) | Next: [Chapter 14](14_spatial-wearable-arrays.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m02)

---

## 13. Distributed Microphone Collaborative Enhancement

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **First-time readers of wireless acoustic networks** should listen to Audio Clinic G10 in §13.1 first, then follow Track 1 across `§13.1–§13.9`, `§13.11`, and `§13.13–§13.15` (skip `[★★ Advanced]` proofs on a first pass). **Engineers familiar with MWF and clock sync** can jump straight to [§13.6](#sec-13-6) (DANSE lossless subspace condition), [§13.11](#sec-13-11) (TI-DANSE tree aggregation), [§13.13](#sec-13-13) (three clocks and broadcast transforms), and [§13.15](#sec-13-15) (blind DWACD SRO tracking and dropout fallback).
> - **Three Time Tiers**: **Skim 20 min** (listen to Clinic G10 and study Figures 111, 167, and 112 plus the lossless theorem) | **Deep Read 60 min** (work the white/correlated compression examples and blind SRO derivation) | **Hands-On 105 min** (run `chapter13_exercises` for all 21 items and inspect all 17 verification WAVs).
> - **Cross-Chapter Baton**: Building on multichannel Wiener filtering in [Chapter 5, §5.5.1](05_beamforming.md#sec-5-5-1) and crystal drift basics in [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2), this chapter shows how wireless nodes broadcast a single compressed stream without losing centralized optimality, while closing the loop on tree aggregation, blind SRO tracking, and packet-loss fallback. Next, [Chapter 14](14_spatial-wearable-arrays.md) applies ultra-narrowband cross-device cooperation to ear-worn and head-mounted spatial arrays.

Picture three wireless audio devices—phones, smart speakers, or portable mics—resting along a conference table. The talker sits at one end while a loud projector and air vent hum beside Node 1. Node 1's two local mics leave noticeable rumble behind.

Streaming every raw channel to a central hub quickly saturates wireless bandwidth. Independent crystal oscillators also introduce **sampling rate offsets (SRO)** that scramble cross-device phase within seconds. This chapter answers two central questions. First, how can each node broadcast only one compressed stream yet still achieve centralized noise reduction (**the DANSE lossless theorem**)? Second, without wired clock lock, how do we blindly track SRO (**DWACD**) and run active node selection and topology pruning?

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~60 min)** | `§13.1` (listen to Clinic G10 first) → `§13.2` → `§13.3–§13.6` (DANSE lossless theorem) → `§13.7–§13.9` (minimal worked examples and micro-code) → `§13.11` (topologies and TI-DANSE) → `§13.13–§13.15` (three clocks, node selection, blind SRO, and packet drops) | Hear cross-device gain first, then master single-stream lossless subspaces, DANSE updates, tree aggregation, active pruning, and blind SRO loops |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§13.10` (sequential proof, basis-aligned $rS$-DANSE$^+$, and sparse async counterexample), `§13.12` (whitened GEVD-MWF and TI-dMWF), `§13.14` (unified DASF constraints) | Dive into block coordinate descent, basis alignment against cancellation, low-rank whitened reconstruction, and unified LCMV/PCA/CCA templates |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| WASN / DANSE | Wireless Acoustic Sensor Network / Distributed Adaptive Node-Specific Signal Estimation | Each node fuses local mics with peer compressed streams for its own reference image |
| MWF / GEVD | Multichannel Wiener Filter / Generalized Eigenvalue Decomposition | Centralized LMMSE benchmark and noise-whitened low-rank target estimator |
| TI-DANSE / DASF | Topology-Independent Tree DANSE / Distributed Adaptive Signal Fusion | Breaks full-mesh scaling via tree sums; unifies MWF, LCMV, PCA, and CCA |
| SRO / DWACD | Sampling Rate Offset ($\rho_{\mathrm{sro}} = (f_d - f_s)/f_s$) / Dynamic Weighted Average Coherence Drift | Quantifies crystal drift and estimates SRO blindly from cross-PSD phase slope |
| $\vec x_u[k,\ell],\vec v,\mathbf R_{nn},\mathbf T_u$ | Node-$u$ observation; global additive noise and noise covariance; block-sparse compressor | Follows `N2`/`N5`/`N7`; $M_u$ local mics, $U$ nodes, $Q$ broadcast streams, $S$ sources |

> **Scope and Reproducibility**: This chapter opens with real Mandarin female speech under strong fan noise in **3-node distributed Audio Clinic G10**. Pure-NumPy kernels live in the [distributed core](../codes/chapters/ch13/core/distributed.py) and [DASF and sync module](../codes/chapters/ch13/core/dasf_and_ptp.py). Run `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises` to verify all 21 exercises. Three-phone LibriWASN recordings, upstream DWACD tests, and UDP dropout replays are documented in the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md), while orthogonal projection and GEVD proofs live in [Math Toolbox Card M-02](../deep-dives_en/math-toolbox.md#card-m02).

<a name="sec-13-1"></a>

### 13.1 Listen First (30 Seconds): Why Nodes Exchange Sound

#### Front-Page Listening Hook: Real Distributed Audio Clinic (G10)

Before touching a single matrix, put on headphones and audition a **3-node wireless cooperative denoising comparison (Clinic G10, 16 kHz / 3.6 s, exported with shared group gain)**. A Mandarin female talker speaks across the room while Node 1 sits right next to a noisy fan. Remote Nodes 2 and 3 sit elsewhere in the room and **each broadcasts only $1$ compressed stream**:

| Audio Clip (Click to Play) | Processing Mode | Measured Output SNR | Listening Impression and Physical Diagnosis |
|---|---|---:|---|
| 1. [Node 1 Single-Mic Raw](../assets/real_audio_clinic/audio/g10_node1_raw.wav) | Direct single-mic pickup at Node 1 | **$-5.76\,\mathrm{dB}$** | Fan rumble near Node 1 nearly buries the voice |
| 2. [Local 2-Mic Standalone MWF](../assets/real_audio_clinic/audio/g10_local_node_only.wav) | Node 1 local 2-mic MWF only | **$+19.98\,\mathrm{dB}$** | Gains $25.74\,\mathrm{dB}$ over single mic, yet narrow aperture leaves audible hum |
| 3. [3-Node DANSE Cooperative Output](../assets/real_audio_clinic/audio/g10_danse_coop.wav) | Remote peers broadcast **$1$ stream** each | **$+29.25\,\mathrm{dB}$** | Adds another **$+9.27\,\mathrm{dB}$** over local 2-mic MWF ($+35.01\,\mathrm{dB}$ over raw); correlated hum vanishes |

That extra $+9.27\,\mathrm{dB}$ gain illustrates the two pillars of cross-device cooperation: remote nodes sit closer either to the talker (supplying clean speech) or to the noise source (supplying a correlated noise reference). Linking wireless devices into one wide virtual array, however, runs straight into two physical walls:

1. **Air-interface bandwidth wall**: Streaming every raw microphone to a hub scales airtime linearly with total channels $\sum_u M_u$.
2. **Asynchronous crystal wall (SRO)**: Without a wired clock line, even a $100\,\mathrm{ppm}$ crystal offset rotates a $2.4\,\mathrm{kHz}$ wave by $180^\circ$ in two seconds. Constructive beamforming then turns into self-cancellation. Hardware clock and SRC fundamentals live in [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2).

Figure 111 contrasts centralized raw backhaul against DANSE local linear compression and broadcast.

![Figure 111: Wireless Acoustic Sensor Network (WASN) centralized hub versus DANSE compressed-broadcast topology](../figures_en/fig111_wasn_danse_topology.png)

In Figure 111(a), a centralized hub pulls all $M_u$ raw streams from every node, scaling traffic with $\sum_u M_u$. In Figure 111(b), **DANSE compressed broadcast** condenses each node's $M_u$ local channels into $Q$ streams ($\vec z_u = \mathbf F_u^H\vec x_u$) before transmission, slashing audio airtime by $Q/M_u$. Whenever §13.6's lossless condition holds, each node fuses its local mics with peer broadcasts to recover its own centralized-optimal reference image (such as preserving ear-specific binaural cues in hearing aids).

| Cooperation Tier | Exchanged Data | Output Form and Key Boundary |
|---|---|---|
| Centralized full-channel fusion | All raw waveforms or global CSMs | Hub solves jointly; high backhaul cost and strict sample sync |
| Best-device selection | Quality score and one winning stream | Discards cross-device spatial interference cancellation |
| **Waveform-level distributed (this chapter)** | $Q$ locally linearly compressed streams | Each node recovers its own optimal image; needs lossless subspace and SRO sync |
| Post-ASR text fusion | Tokens, confidences, and timestamps | Merges transcripts only; yields no enhanced audio waveform |

<a name="sec-13-2"></a>

### 13.2 Writing Local Observations and Node-Specific References

Consider a network of $U$ nodes, where node $u$ owns $M_u$ local microphones and total sensor count is $M = \sum_{u=1}^U M_u$. At frequency bin $k$ and frame $\ell$ (indices suppressed below), stack local vectors $\vec x_u[k,\ell]\in\mathbb{C}^{M_u\times 1}$ into the global observation $\vec x\in\mathbb{C}^{M\times 1}$. For a single scalar target $s$ and global additive noise $\vec v\in\mathbb{C}^{M\times 1}$:

$$\begin{gathered}
\vec x=[\vec x_1^\top,\ldots,\vec x_U^\top]^\top,\\
\vec x=\vec a s+\vec v,\qquad d_u=c_u s.
\end{gathered}\tag{13-1}$$

Here $\vec a\in\mathbb{C}^{M\times 1}$ is the acoustic transfer vector across all sensors, and $d_u = c_u s$ is **node $u$'s desired reference image** (typically the clean speech at a local reference mic $r_u$, so $c_u = a_{r_u}$). Assuming zero-mean signals and uncorrelated speech and noise ($\mathbb{E}[s\vec v^H]=\vec 0^H$), source power $\phi_s$, noise covariance $\mathbf R_{nn}$, and global observation covariance $\mathbf R_{xx}$ satisfy:

$$\begin{aligned}
\phi_s&=\mathbb{E}[|s|^2],\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H],\\
\mathbf R_{xx}&=\mathbb{E}[\vec x\vec x^H]
=\phi_s\vec a\vec a^H+\mathbf R_{nn}.
\end{aligned}\tag{13-2}$$

<a name="sec-13-3"></a>

### 13.3 Centralized MWF Benchmark and Reference Cross-Correlation

[Chapter 5, §5.5.1](05_beamforming.md#sec-5-5-1) derived the centralized Multichannel Wiener Filter (MWF) in full (Wirtinger calculus details live in [Math Toolbox Card M-08](../deep-dives_en/math-toolbox.md#card-m08)). Here we adopt its MSE cost and normal equations as our global benchmark. With reference power $\phi_{d_u}=\mathbb{E}[|d_u|^2]$ and cross-correlation $\vec r_{xd_u}=\mathbb{E}[\vec x d_u^*]$, the exact MSE of **any** weight vector $\vec w\in\mathbb{C}^{M\times 1}$ (including mid-iteration or stale weights) is:

$$\begin{aligned}
J_u(\vec w)&=\mathbb{E}\big[|d_u-\vec w^H\vec x|^2\big]\\
&=\phi_{d_u}-2\operatorname{Re}(\vec w^H\vec r_{xd_u})
+\vec w^H\mathbf R_{xx}\vec w.
\end{aligned}\tag{13-3}$$

When $\mathbf R_{xx}\succ 0$, the Wiener–Hopf normal equation from [Chapter 5, §5.5.1](05_beamforming.md#sec-5-5-1) gives the unique centralized optimal weight $\vec w_u^\star$ and minimum MSE lower bound $J_u^\star$:

$$\begin{aligned}
\mathbf R_{xx}\vec w_u^\star&=\vec r_{xd_u},\qquad
\vec w_u^\star=\mathbf R_{xx}^{-1}\vec r_{xd_u},\\
J_u^\star&=\phi_{d_u}
-\vec r_{xd_u}^H\mathbf R_{xx}^{-1}\vec r_{xd_u}.
\end{aligned}\tag{13-4}$$

One rule is essential in practice: **do not substitute noisy reference mic $x_{r_u}$ for clean $d_u$**. Otherwise Eq. (13-4) collapses to $\mathbf R_{xx}\vec w=\mathbf R_{xx}\vec e_{r_u}$, returning the trivial selector $\vec e_{r_u}$ with zero noise reduction. Real systems use VAD or neural masks to estimate speech-plus-noise $\hat{\mathbf R}_{xx}$ and noise-only $\hat{\mathbf R}_{nn}$, form target covariance $\hat{\mathbf R}_{ss}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ (or §13.12's whitened GEVD rank-$S$ reconstruction), and extract column $r_u$ via $\vec r_{xd_u}=\hat{\mathbf R}_{ss}\vec e_{r_u}$.

<a name="sec-13-4"></a>

### 13.4 Rank-One Model: Why One Shared Direction Suffices Globally

Substituting the single-source reference $d_u=c_u s$ into the second-order statistics yields:

$$\begin{aligned}
\vec r_{xd_u}&=\mathbb{E}[(\vec a s+\vec v)c_u^* s^*]
=\phi_s c_u^*\vec a,\\
\phi_{d_u}&=\mathbb{E}[|c_u s|^2]=|c_u|^2\phi_s.
\end{aligned}\tag{13-5}$$

Define the global maximum output-SNR factor $q=\vec a^H\mathbf R_{nn}^{-1}\vec a > 0$. Checking $\mathbf R_{xx}(\mathbf R_{nn}^{-1}\vec a)=(\mathbf R_{nn}+\phi_s\vec a\vec a^H)\mathbf R_{nn}^{-1}\vec a=(1+\phi_s q)\vec a$ produces the centralized optimal weight, absolute MSE, and Normalized MSE (NMSE) for node $u$:

$$\begin{aligned}
\vec w_u^\star&=\frac{\phi_s c_u^*}{1+\phi_s q}
\mathbf R_{nn}^{-1}\vec a,\\
J_u^\star&=\frac{|c_u|^2\phi_s}{1+\phi_s q},\qquad
\operatorname{NMSE}_u^\star=\frac{J_u^\star}{\phi_{d_u}}
=\frac{1}{1+\phi_s q}.
\end{aligned}\tag{13-6}$$

Factoring Eq. (13-6) into three cascaded stages exposes the geometric secret behind distributed compression:

$$\vec w_u^\star = \underbrace{\left(\frac{1}{q}\mathbf R_{nn}^{-1}\vec a\right)}_{\vec w_{\mathrm{MVDR}}\text{ (shared spatial beamformer)}} \cdot \underbrace{c_u^*}_{\text{node image scale}} \cdot \underbrace{\frac{\phi_s q}{1+\phi_s q}}_{\text{single-channel Wiener gain}}.$$

**Every node's optimal weight $\vec w_u^\star$ is a complex scalar multiple of the exact same global vector $\mathbf R_{nn}^{-1}\vec a$.** Imagine a shared pot of soup where each diner seasons their own bowl ($c_u$). Rather than shipping raw ingredients, each remote node pre-blends its local channels along its slice of $\vec w_{\mathrm{MVDR}}$ and passes one concentrated stream $z_v=\vec f_v^H\vec x_v$. When ranking nodes, always compare **normalized error $\operatorname{NMSE}_u$** rather than absolute $J_u$; otherwise a closer mic with twice the reference amplitude looks $4\times$ worse because $J_u^\star\propto |c_u|^2$ (see [E13-01](#e13-01)).

<a name="sec-13-5"></a>

### 13.5 Compressed Covariances and Effective Global Weights

Under wireless constraints, each remote node $v$ compresses its $M_v$ local mics via $\mathbf F_v\in\mathbb{C}^{M_v\times Q}$ into $Q$ broadcast streams $\vec z_v=\mathbf F_v^H\vec x_v$. Node $u$ stacks its $M_u$ local mics and the $(U-1)Q$ incoming streams into a local vector $\tilde{\vec x}_u$ of dimension $L_u = M_u + (U-1)Q$. This mapping writes compactly through a block-sparse projection matrix $\mathbf T_u\in\mathbb{C}^{M\times L_u}$ (holding $\mathbf I_{M_u}$ on node $u$'s block and $\mathbf F_v$ on each peer block):

$$\begin{gathered}
\tilde{\vec x}_u=[\vec x_u^\top,\vec z_{-u}^\top]^\top,\qquad
L_u=M_u+(U-1)Q,\\
\tilde{\vec x}_u=\mathbf T_u^H\vec x,\qquad
\mathbf T_u\in\mathbb{C}^{M\times L_u}.
\end{gathered}\tag{13-7}$$

![Figure 167: Three-node DANSE local compression broadcast topology, effective global weights, and wireless bandwidth savings](../figures_en/fig167_danse_compression_broadcast.png)

Figure 167 highlights the bandwidth payoff. In Panel (a), Nodes 2 and 3 each compress their local arrays into a single scalar $z_2,z_3$ (dashed arrows), and Node 1's local solve $\vec h_1$ acts as the effective global weight $\vec w_{1,\mathrm{eff}}=\mathbf T_1\vec h_1$. In Panel (b), centralized backhaul grows linearly as $UM_u$, whereas single-stream DANSE stays locked at $U=3$ streams—cutting wireless airtime by **$87.5\%$** when $M_u=8$.

For fixed $\mathbf T_u$, node $u$ solves an $L_u$-dimensional local Wiener normal equation using purely local statistics (whenever $\mathbf R_{xx}\succ 0$ and $\mathbf T_u$ has full column rank, $\tilde{\mathbf R}_u$ is strictly positive definite; see [E13-07](#e13-07) for zero-broadcast fallback):

$$\begin{aligned}
\tilde{\mathbf R}_u&=\mathbb{E}[\tilde{\vec x}_u\tilde{\vec x}_u^H]
=\mathbf T_u^H\mathbf R_{xx}\mathbf T_u,\\
\tilde{\vec r}_u&=\mathbb{E}[\tilde{\vec x}_u d_u^*]
=\mathbf T_u^H\vec r_{xd_u},\\
\tilde{\mathbf R}_u\vec h_u^\star&=\tilde{\vec r}_u.
\end{aligned}\tag{13-8}$$

Mapping the local filter $\vec h_u$ back onto all $M$ physical microphones defines the **effective global weight**:

$$\begin{aligned}
\hat d_u&=\vec h_u^H(\mathbf T_u^H\vec x)
=(\mathbf T_u\vec h_u)^H\vec x,\\
\vec w_{u,\mathrm{eff}}&=\mathbf T_u\vec h_u,
\qquad\vec w_{u,\mathrm{eff}}\in\mathbb{C}^{M\times 1}.
\end{aligned}\tag{13-9}$$

Watch the conjugation order in code: applying local gain $g_{uv}$ to broadcast $z_v=\vec f_v^H\vec x_v$ outputs $g_{uv}^*(\vec f_v^H\vec x_v)=(\vec f_v g_{uv})^H\vec x_v$, so the remote effective block is $\vec f_v g_{uv}$ without conjugating $g_{uv}$. Any nonzero scalar rescaling of $\vec f_v$ cancels automatically inside $\vec w_{u,\mathrm{eff}}$ (see [E13-02](#e13-02)).

<a name="sec-13-6"></a>

### 13.6 The DANSE Lossless Compression Theorem

How much MSE does compressing $M$ channels down to $L_u<M$ cost? Define the weight error $\vec e = \mathbf T_u\vec h - \vec w_u^\star$. Substituting into Eq. (13-3) and applying the centralized normal equation $\mathbf R_{xx}\vec w_u^\star=\vec r_{xd_u}$ cancels all linear cross-terms, leaving an exact orthogonal decomposition of excess MSE:

$$\begin{aligned}
J_u(\vec w_u^\star+\vec e)-J_u(\vec w_u^\star)
=\vec e^H\mathbf R_{xx}\vec e\ge 0.
\end{aligned}\tag{13-10}$$

When $\mathbf R_{xx}\succ 0$, excess MSE vanishes if and only if $\vec e=\vec 0$. That gives the **DANSE lossless compression theorem** (subspace inclusion condition):

$$\vec w_u^\star\in\operatorname{range}(\mathbf T_u).\tag{13-11}$$

**Geometric takeaway**: Linear compression confines feasible filters to the subspace $\operatorname{range}(\mathbf T_u)$. Whenever every remote slice of the centralized optimum $\vec w_u^\star$ lies inside the column space of that peer's broadcast matrix $\mathbf F_v$, compression incurs **zero LMMSE penalty**. Once $\vec w_u^\star$ leaves that subspace, even an exact local solve pays a hard penalty $\vec e^H\mathbf R_{xx}\vec e > 0$. Note that "lossless" applies strictly to this LMMSE target estimate—one scalar broadcast never lets a receiver reconstruct all raw remote waveforms.

<a name="sec-13-7"></a>

### 13.7 White-Noise Anchor: Merging Two Remote Mics into One Stream

Set up our 2-node, 4-mic anchor example (Node 1 owns Mics 1–2; Node 2 owns Mics 3–4): let $\vec a=[1,\,0.5,\,2,\,-0.5]^\top$, $\phi_s=1$, and $\mathbf R_{nn}=\mathbf I_4$, with Node 1 estimating $d_1=s$ ($c_1=1$).

- **Local 2-mic MWF**: Local SNR is $q_{\mathrm{loc}}=1+0.25=1.25$, leaving a high MSE of $J_{\mathrm{loc}}=1/(1+1.25)=4/9\approx 0.44$.
- **Centralized 4-mic MWF**: Global SNR rises to $q=1+0.25+4+0.25=5.5$. Equation (13-6) gives $\vec w_1^\star=\frac{1}{13}[2,\,1,\,4,\,-1]^\top$ and cuts MSE to $J_1^\star=2/13\approx 0.15$ (nearly a $3\times$ drop).
- **Lossless 1-stream compression**: Instead of shipping two raw channels, Node 2 broadcasts one matched sum $z_2 = 2x_3 - 0.5x_4$ ($\vec f_2=[2,-0.5]^\top$). Because the remote centralized slice $\frac{1}{13}[4,-1]^\top$ is parallel to $\vec f_2$, Eq. (13-11) holds. Node 1 solves its 3D local equation on $[x_1,x_2,z_2]^\top$ to get $\vec h_1^\star=\frac{1}{13}[2,1,2]^\top$, reproducing $\vec w_1^\star$ and $J_1^\star = 2/13 \approx 0.15$ exactly.

<a name="sec-13-8"></a>

### 13.8 Correlated-Noise Counterexample: A "Deaf" Noise Probe Saves the Day

Keep the exact same source geometry, but correlate remote noise with Node 1's first mic (like HVAC duct vibration reaching both devices):

$$\mathbf R_{nn}=
\begin{bmatrix}
1 & 0 & 0.2 & 0.8\\
0 & 1 & 0 & 0\\
0.2 & 0 & 1 & 0\\
0.8 & 0 & 0 & 1
\end{bmatrix}.$$

Using cross-node noise correlation, centralized 4-mic MWF improves to $\vec w_1^\star=\frac{1}{69}[25,\,4,\,11,\,-24]^\top$ and lowers MSE to $8/69\approx 0.116$. If Node 2 keeps broadcasting the old white-noise speech beam $z_2=2x_3-0.5x_4$, its correlation with local noise $v_1$ cancels to $2(0.2)-0.5(0.8)=0$, trapping Node 1 at MSE $0.154$ and wasting the entire cross-node cancellation gain.

Decomposing the optimal remote slice $[11,-24]^\top$ into a speech-matched direction and an orthogonal blocking direction explains why:

$$\begin{bmatrix}11\\-24\end{bmatrix}
=8\begin{bmatrix}2\\-0.5\end{bmatrix}
-10\begin{bmatrix}0.5\\2\end{bmatrix}.$$

The second component $p_2=0.5x_3+2x_4$ nulls the target talker completely (you hear zero speech in it), yet correlates strongly with local noise $v_1$ (cross-correlation $1.7$). It acts as a **distributed noise-reference probe**, mirroring the blocking matrix of [Chapter 5's GSC](05_beamforming.md). Once Node 2 broadcasts the adapted linear combination $z'_2=11x_3-24x_4$, a single stream ($Q=1$) again attains the centralized bound $8/69\approx 0.116$.

Figure 168 maps the broadcast-dimension boundary between adaptive DANSE and fixed non-adaptive subspaces.

![Figure 168: Distributed compression dimension boundary under white noise and strongly correlated interferers](../figures_en/fig168_distributed_dim_boundary.png)

Figure 168 draws two bright lines. In Panel (a), under white noise, $Q=1$ (green circles) matches centralized 8-mic MWF (blue line) with a $0.00\,\mathrm{dB}$ gap. In Panel (b), with $K_{\mathrm{int}}=2$ correlated interferers, a fixed non-adaptive compressor needs $Q=1+K_{\mathrm{int}}=3$ streams to reach the $10.9\,\mathrm{dB}$ ceiling. Adaptive DANSE reaches that exact same ceiling with only $Q=1$ stream.

<a name="sec-13-9"></a>

### 13.9 Sequential DANSE: Minimal Worked Example and 12-Line Core Micro-Code

How does Node 2 discover $[11,-24]^\top$ without ever seeing the global noise covariance? **Sequential DANSE** ([Bertrand and Moonen 2010](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)) passes an update token round-robin across nodes. Partition node $u$'s local weights into local block $\vec f_u\in\mathbb{C}^{M_u\times 1}$ and peer-receiving block $\vec g_u\in\mathbb{C}^{(U-1)\times 1}$, keeping the outbound broadcast $z_u$ strictly separate from the enhanced output $\hat d_u$:

$$\begin{aligned}
z_u&=\vec f_u^H\vec x_u,\\
\hat d_u&=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}.
\end{aligned}\tag{13-12}$$

**Why never broadcast the full enhanced output $\hat d_u$?** Re-transmitting $\hat d_u$ feeds neighbors' own signals back into the network, creating an acoustic feedback loop like two speakerphones placed side by side. Broadcasting only the pure local projection $z_u=\vec f_u^H\vec x_u$ preserves an acyclic subspace structure.

#### Worked Example (30-Second 2-Node, 4-Mic Sequential DANSE Trace)

Return to §13.7's white-noise 2-node, 4-mic system ($\vec a=[1,\,0.5,\,2,\,-0.5]^\top$, $d_1=s$, $d_2=2s$). Both nodes start by broadcasting Mic 1: $\vec f_1^{(0)}=\vec f_2^{(0)}=[1,0]^\top$. Stepping through the round-robin sequence $1\to 2\to 1$ to two decimals exposes every live weight and NMSE:

| Step | Active Node and Action | New Broadcast $\vec f_u$ | Node 1 Live Effective Weight $\vec w_{1,\mathrm{eff}}$ | Node 1 NMSE | Node 2 NMSE |
|---|---|---|---|---:|---:|
| Init | Local 2-mic standalone | $\vec f_1=[1,0]^\top,\;\vec f_2=[1,0]^\top$ | $[0.44,\,0.22,\,0,\,0]^\top$ | $0.44$ | $0.19$ |
| Step 1 | Update Node 1 (gets $z_2=x_3$) | $\vec f_1^{(1)}=[0.16,\,0.08]^\top$ | $[0.16,\,0.08,\,0.32,\,0]^\top$ | **$0.16$** | $0.19$ |
| Step 2 | Update Node 2 (gets new $z_1$) | $\vec f_2^{(2)}=[0.62,\,-0.15]^\top$ | Node 1 still multiplies stale $g_1=0.32$ by new $z_2$:<br>$[0.16,\,0.08,\,0.20,\,-0.05]^\top$ | **$0.22$ (transient spike)** | **$0.15$ (optimal)** |
| Step 3 | Update Node 1 (refreshes $g_1=0.50$) | $\vec f_1^{(3)}=[0.15,\,0.08]^\top$ | $[0.15,\,0.08,\,0.31,\,-0.08]^\top$ | **$0.15$ (optimal)** | **$0.15$ (optimal)** |

Watch Step 2 carefully to avoid a classic real-time bug: **between Node 2 switching its broadcast and Node 1 refreshing $g_1$, Node 1's live NMSE rebounds temporarily from $0.16$ to $0.22$**. Step 3 updates $g_1$ to $0.50$, locking both nodes onto the centralized optimum $2/13\approx 0.15$.

**12-Line Core NumPy Micro-Code (DANSE Compressed Broadcast on Correlated Noise).** Run sequential token passing on §13.8's correlated-noise system and watch both nodes learn the optimal noise-probe blend autonomously (MSE drops $0.1538 \to 0.1251 \to 0.1159 = 8/69$):

```python
import numpy as np

a = np.array([1.0, 0.5, 2.0, -0.5])                                # Global transfer vector (2 nodes x 2 mics)
R_nn = np.array([[1,0,.2,.8], [0,1,0,0], [.2,0,1,0], [.8,0,0,1]])  # Cross-node correlated noise covariance
R_xx = np.outer(a, a) + R_nn                                       # Global observation covariance
f = [np.array([1.0, 0.5]), np.array([2.0, -0.5])]                  # Initial broadcasts: local matched beams
for step in range(8):
    u, v = step % 2, 1 - (step % 2)                                # Round-robin token: Node 1 <-> Node 2
    T = np.zeros((4, 3)); T[2*u:2*u+2, :2] = np.eye(2); T[2*v:2*v+2, 2] = f[v]
    h = np.linalg.solve(T.T @ R_xx @ T, T.T @ a)                   # Local 3x3 Wiener solve, Eq. (13-8)
    f[u] = h[:2]                                                   # Update local outbound compressor
    w_eff = T @ h                                                  # Map to global weight, Eq. (13-9)
    mse = 1.0 - 2.0 * (w_eff @ a) + w_eff @ R_xx @ w_eff           # Check Eq. (13-3): hits 0.1159 (=8/69)
```

![Figure 65: Error decomposition across centralized, local, and compressed broadcast directions](../figures_en/fig65_distributed_compression.png)

Figure 65 breaks NMSE into target distortion (orange) and residual noise (hatched blue), cross-checked by 16-bit steady-window WAVs (white diamonds). Under white noise (a), the right single stream ties centralized MWF at $0.154$. Under correlated noise (b), keeping the stale speech direction stalls at $0.154$, whereas the adapted probe stream reaches the centralized bound $0.116$.

<a name="sec-13-10"></a>

### 13.10 Convergence Boundaries of Sequential, Simultaneous, Relaxed, and Async Protocols

Why does round-robin sequential updating converge reliably while simultaneous switching can oscillate and diverge?

1. **Sequential convergence proof sketch `[★★ Advanced]`**: Rescaling every node's target by $1/c_u$ shows that all nodes minimize the **exact same** strictly convex quadratic bowl $J_s(\tilde{\vec w})=\mathbb{E}[|s-\tilde{\vec w}^H\vec x|^2]$. Because the prior iterate always sits inside the active node's subspace $\operatorname{range}(\mathbf T_u^{(i)})$, the shared proxy cost decreases monotonically. At any fixed point, stacking all local optimality equations reconstructs the global normal equation $\mathbf R_{xx}\tilde{\vec w}^\circ=\vec r_{xs}$ (assuming $\mathbf R_{xx}\succ 0$, $Q=S$, and non-zero broadcasts).
2. **Simultaneous (Jacobi) updates and simplified relaxation**: When all nodes update concurrently from stale peer broadcasts, they behave like two pedestrians sidestepping into each other in a hallway. Under strong coupling, unrelaxed updates ($\alpha=1$) oscillate and diverge along negative eigenvalues (see [E13-14](#e13-14)). Practical code often damps the step with $0<\alpha_i\le 1$:

$$\begin{aligned}
\vec f_u^{i+1}
&=(1-\alpha_i)\vec f_u^i+\alpha_i\vec f_{u,\mathrm{new}}.
\end{aligned}\tag{13-13}$$

3. **Provably convergent basis-aligned $rS$-DANSE$^+$ `[★★ Advanced]`**: If an old broadcast happens to have opposite sign to the new solution ($-s$ vs. $+s$), naive half-step averaging cancels it to zero! [Bertrand and Moonen (2010, Part II)](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf) first solve a broadcast-only auxiliary equation $\hat{\mathbf G}_u^{i+1}=\mathbf R_{zz,i}^{-1}\mathbf R_{zd_u,i}$ to extract self-alignment block $\mathbf G_{uu}^{i+1}$, rotating and scaling the old broadcast into the new coordinate basis before blending:

$$\begin{aligned}
\mathbf F_u^{i+1}
&=(1-\alpha_i)\mathbf F_u^i\mathbf G_{uu}^{i+1}
+\alpha_i\mathcal F_u(\{\mathbf F_v^i\}).
\end{aligned}\tag{13-14}$$

Under exact statistics, $Q=S$, and full-rank auxiliary blocks, convergence is guaranteed for diminishing step sizes satisfying three Robbins–Monro conditions ([E13-15](#e13-15)):

$$\begin{gathered}
\alpha_i\in(0,1],\\
\lim_{i\to\infty}\alpha_i=0,\\
\sum_{i=0}^{\infty}\alpha_i=\infty.
\end{gathered}\tag{13-15}$$

Figure 169 compares all four update protocols. Sequential round-robin (blue solid) descends monotonically, while unrelaxed simultaneous updates (red dashed) blow up under strong coupling. Basis-aligned $rS$-DANSE$^+$ (green dash-dot) and asynchronous $rA$-DANSE$^+$ (orange dotted) both converge smoothly. Remember: **asynchronous parameter updates ($rA$-DANSE$^+$) still require sample-synchronous audio clocks**. Starving any node so its effective step sum becomes finite also stalls convergence.

![Figure 169: Excess MSE convergence trajectories and stability conditions across four DANSE update protocols](../figures_en/fig169_danse_update_convergence.png)

<a name="sec-13-11"></a>

### 13.11 Multi-Target Broadcasts, Network Topologies, and Tree-Based TI-DANSE

#### In-Network Tree Summation and Transmitter Coordinate Normalization (TI-DANSE)

In a full mesh, node $u$'s local dimension $L_u=M_u+(U-1)Q$ grows linearly with node count $U$, pushing per-node solver cost to $O(U^3)$. Over an acyclic **spanning tree**, **TI-DANSE** ([Szurley et al. 2017](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)) accumulates partial sums $\sum_v\vec z_v$ up from leaves to root and broadcasts totals back down—needing only $2(U-1)$ directed messages per frame (see [E13-16](#e13-16)). Every peer contribution collapses into one $Q$-dimensional sum $\vec z_{-u,\mathrm{sum}}=\sum_{v\ne u}\vec z_v$, locking every node's local dimension permanently at **$M_u + Q$**.

Each node, however, holds its own receiving scale $\mathbf G_u\in\mathbb{C}^{Q\times Q}$. How can peers add signals on a tree without mixing currencies? Each transmitter converts its local filter into a shared "common currency" by right-multiplying by $\mathbf G_u^{-1}$ to form the normalized transmit matrix $\mathbf P_u=\mathbf F_u\mathbf G_u^{-1}$:

$$\begin{aligned}
\hat{\vec d}_u
&=\mathbf F_u^H\vec x_u
  +\mathbf G_u^H\sum_{v\ne u}\vec z_v
 =\mathbf G_u^H\!\left(
  \mathbf G_u^{-H}\mathbf F_u^H\vec x_u
  +\sum_{v\ne u}\vec z_v\right),\\
\vec z_u
&=\mathbf P_u^H\vec x_u,\qquad
\mathbf P_u=\mathbf F_u\mathbf G_u^{-1}.
\end{aligned}\tag{13-16}$$

Figure 170 compares link load, hop latency, and local solver dimension across three WASN topologies.

![Figure 170: Link count, hop latency, and local solver dimension across full-mesh, star, and tree TI-DANSE topologies](../figures_en/fig170_wasn_topology_comm_latency.png)

Figure 170 makes topology trade-offs immediate:
- **Panel (a) Full mesh**: Delivers 1-hop latency, yet link count scales as $O(U^2)$ and local dimension grows as $M_u+(U-1)Q$.
- **Panel (b) Star hub**: Trims links to $U-1$ at 2 hops, yet concentrates all $(U-1)$ forwarding streams at one bottleneck hub.
- **Panel (c) Tree TI-DANSE**: Combines solid upward sums $\sum z_v$ and dashed downward broadcasts in $2(U-1)$ messages. Local dimension stays fixed at $M_u+Q$ via Eq. (13-16)'s $\mathbf P_u=\mathbf F_u\mathbf G_u^{-1}$.

#### Multi-Target Rank Floor: $S$ Independent Sources Require $Q\ge S$ Streams

When $S$ independent targets are active ($\vec x=\mathbf A\vec s+\vec v$) and node $u$ estimates a $Q$-dimensional reference $\vec d_u=\mathbf B_u\vec s$, the lossless criterion extends to column-space inclusion $\operatorname{range}(\mathbf W_u^\star)\subseteq\operatorname{range}(\mathbf T_u)$. Verify this on a 4-mic, 2-source orthogonal transfer matrix (see [E13-06](#e13-06)):

$$\mathbf A=\begin{bmatrix}
1 & 0\\
0 & 1\\
1 & 1\\
1 & -1
\end{bmatrix}.\tag{13-17}$$

Centralized 4-mic MWF reaches MSE $0.25$ on both $s_1$ and $s_2$ (local 2-mic MWF gives $0.50$). If Node 2 broadcasts only the scalar sum $x_3+x_4=2s_1+v_3+v_4$, source $s_2$ cancels completely and remains stuck at $0.50$. Increasing to $Q=2$ streams—sending both sum and difference $x_3-x_4$—restores $0.25$ on both targets.

<a name="sec-13-12"></a>

### 13.12 Low-Rank GEVD Reconstruction and Frontier DANSE Extensions

#### Noise-Whitened GEVD-MWF: Eliminating Negative Covariance Eigenvalues `[★★ Advanced]`

Direct covariance subtraction ($\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$) on finite frames often produces negative eigenvalues, and full-rank estimation noise swamps low-rank speech. **Generalized Eigenvalue Decomposition (GEVD)** first whitens the noise ellipsoid via $\mathbf W_n=\mathbf R_{nn}^{-1/2}$ into an isotropic unit sphere. The whitened total covariance $\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n$ has eigenvalues $\lambda_1\ge\cdots\ge\lambda_M\ge 1$ (clamping finite-sample values below $1$ back to $1$). Keeping only the top $S$ whitened eigenvectors $\mathbf V_S=[\vec v_1,\ldots,\vec v_S]$ yields the closed-form low-rank **GEVD-MWF** operator ([Serizel et al. 2014; Hassani et al. 2016](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)):

$$\begin{aligned}
\mathbf W_n&=\mathbf R_{nn}^{-1/2},\qquad
\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n,\qquad
\mathbf C\vec v_j=\lambda_j\vec v_j,\\
\mathbf W_{\mathrm{GEVD}}^H
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(1-\frac{1}{\lambda_1},\ldots,1-\frac{1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}.
\end{aligned}\tag{13-18}$$

Read Eq. (13-18) from right to left: whiten the input, project onto the $S$-dimensional target subspace, apply per-mode Wiener shrinkage $1-1/\lambda_j$, and unwhiten back to microphone coordinates (column $r_u$ gives node $u$'s filter). Implementations typically replace the matrix square root with Cholesky whitening $\mathbf R_{nn}=\mathbf L\mathbf L^H$, which shares identical generalized eigenvalues (see [Math Toolbox Card M-06](../deep-dives_en/math-toolbox.md#card-m06)). On the $2\times 2$ correlated-noise benchmark ($\vec a=[1,2]^\top$, $\phi_s=1$; see [E13-17](#e13-17)):

$$\mathbf R_{nn}=\begin{bmatrix}1 & 1/2\\1/2 & 1\end{bmatrix},\tag{13-19}$$

Cholesky whitening gives $\lambda_1=5$ and $\lambda_2=1$, matching direct MWF with optimal weight $[0,\,2/5]^\top$ and MSE $0.20$ because Mic 2 is already a sufficient statistic.

#### Frontier DANSE Family Selection Table

| Extension | Core Modification | Best Fit and Operating Limit |
|---|---|---|
| **GEVD-DANSE** (Hassani et al. 2016) | Applies Eq. (13-18) low-rank reconstruction inside each local subspace | Robust under short windows and heavy noise; under-selecting rank $S$ clips speech |
| **SRO-Aware DANSE** (Didier et al. 2023) | Embeds blind SRO tracking, whole-sample slips, and per-bin phase correction | Essential for unlocked wireless networks; needs gating on drops and jumps |
| **TI-GEVD-DANSE / TI-DANSE$^+$** (Didier et al. 2024–2026) | Adds shared tree GEVD scaling, or root partial-sum fusion with versioned stats | Faster multi-hop convergence; topology changes must isolate old and new stats |

> **Frontier Pointer**: Emerging preprint extensions such as non-iterative two-pass tree solvers under global/strictly-local source splits (e.g., TI-dMWF, `TI-DANSE+`, and `F-DASF`) are tracked and audited quarterly in the [Living Ecosystem Yearbook (WASN Frontiers)](../ecosystem/frontiers_EN.md#sec-wasn-frontiers) rather than expanded inside the stable textbook core.

Beyond unconstrained MWF, KU Leuven's **DASF framework** (see §13.14 Eq. (13-21) and [E13-20](#e13-20)) extends compressed signal broadcasting to LCMV, PCA, and CCA. Always separate this **signal-broadcast paradigm** (DANSE/DASF for waveform enhancement) from **parameter-diffusion schemes** (such as Diffusion LMS, which share scalar weights or DOAs without forming cross-node acoustic inner products).

<a name="sec-13-13"></a>

### 13.13 Finite WOLA: Three Clocks and Broadcast Coordinate Transforms

Streaming implementations run frame by frame via Weighted Overlap-Add (WOLA; COLA rules live in [Chapter 0, §0.2.4](00_math-foundations.md#sec-0-2-4)). Inside a live node, **local frame cadence**, **broadcast update activation**, and **remote SRO/packet drops** march on three separate timelines, illustrated in Figure 112.

![Figure 112: Distributed three-clock cadence, SRO phase drift, and packet-dropout fallback timeline](../figures_en/fig112_distributed_three_clocks.png)

Track all three rails in Figure 112:
- **Clock 1 (local WOLA cadence)**: Enforces hard analysis–synthesis deadlines.
- **Clock 2 (broadcast update and activation)**: Computes new weights at $t_{\mathrm{upd}}$ and stages activation to the next frame boundary $t_{\mathrm{apply}}$. This prevents mid-frame clicks while keeping live receiving weights $\vec h_u$ cached.
- **Clock 3 (remote SRO and drops)**: Drifts linearly as $\Delta t=\rho_{\mathrm{sro}} t$. During dropouts, the node switches immediately to local MWF, then re-locks via SRC once packets resume.

**Transform old statistics before blending after a broadcast version switch.** Even in a stationary room, if a peer doubles its broadcast gain, old and new covariances live in different coordinate systems. Exponentially averaging them directly stays positive definite and raises no exceptions, yet silently degrades physical MSE (see [E13-18](#e13-18)). Whenever old and new inputs obey a known invertible map $\vec y'=\mathbf C\vec y$ with unchanged target $d'=d$, transform the stored statistics and weights together before resuming adaptation:

$$\begin{aligned}
\vec y'&=\mathbf C\vec y,\qquad d'=d,\\
\mathbf R'&=\mathbf C\mathbf R\mathbf C^H,\qquad
\vec p'=\mathbf C\vec p,\qquad
\vec h'=\mathbf C^{-H}\vec h.
\end{aligned}\tag{13-20}$$

If the peer rotates into a brand-new orthogonal subspace, old statistics cannot recover the missing cross-terms and must be re-estimated. During intermittent dropouts, never assemble a covariance from pairwise-complete channel subsets over mismatched windows—even positive pairwise entries can create negative matrix eigenvalues and crash Cholesky solvers. Accumulate statistics only on complete snapshots sharing the same broadcast version.

<a name="sec-13-14"></a>

### 13.14 Active Node Selection, Topology Pruning, Budgets, and Unified DASF

#### 1. Active Node Selection and Topology Pruning

In a real conference room or open office with $10\text{--}20$ wireless devices, blindly joining every node wastes battery and airtime. Worse, distant low-SNR, lossy, or highly reverberant peers inject estimation variance that hurts the primary node. Practical networks run **active node selection and dynamic topology pruning**:

- **Utility-driven admission and pruning**: Node $u$ tracks the marginal output-SNR gain $\Delta\mathrm{SNR}_{u\leftarrow v}$ or generalized eigenvalue lift $\Delta\lambda_1$ contributed by peer $v$. If a peer adds less than a preset floor (for example, $<1.0\,\mathrm{dB}$) or violates packet-loss/SRO limits, prune that wireless link to save airtime without hurting speech quality.
- **Full-mesh drop pruning and "zero-weight observer seat" warm join**: When peer $q$ drops or is pruned, do not reset network statistics. Simply slice out the $Q$ rows and columns of $\vec z_q$ from $\tilde{\mathbf R}_{xx,u}$ and $\tilde{\mathbf R}_{nn,u}$ to obtain positive-definite principal submatrices, then re-solve $\vec h_u^{\mathrm{red}}=(\tilde{\mathbf R}_{xx,u}^{\mathrm{red}})^{-1}\tilde{\mathbf R}_{ss,u}^{\mathrm{red}}\vec e_{r_u^{\mathrm{loc}}}$ (two-node links fall back seamlessly to local MWF). When a new peer joins, append an independent diagonal block $\sigma_0^2\mathbf I_Q$ to both total and noise covariances with zero cross-blocks. Its initial target covariance block and receiving weight are identically zero—giving it a **"zero-weight observer seat"** that avoids any audio glitch until cross-covariances warm up. (In tree TI-DANSE, link drops first trigger a spanning-tree rebuild.)

#### 2. Unified DASF Compressed-Subspace Template `[★★★ Specialized]`

Beyond unconstrained MWF, **DASF** ([Musluoglu et al. 2023](https://doi.org/10.1109/TSP.2023.3277738)) establishes a unified template. Suppose a centralized cost $\varphi$ and constraints $\eta_j$ depend on global matrix $\mathbf W\in\mathbb{C}^{M\times R}$ only through filtered outputs $\mathbf W^H\vec x$ and deterministic projections $\mathbf W^H\mathbf B_k$. Substituting $\mathbf W=\mathbf T_u\mathbf H_u$ yields an **isomorphic compressed subproblem** at every node. This covers MWF, MVDR/LCMV, PCA, GEVD, and CCA (shown alongside the $R=1$, $P$-constraint LCMV case $\mathbf C_{\mathrm c}^H\vec w=\vec g_{\mathrm c}$):

$$\begin{aligned}
\min_{\mathbf H_u\in\mathbb{C}^{L_u\times R}}\;&
\varphi\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{0,u}\big),\qquad
\text{s.t.}\;\eta_j\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{j,u}\big)\le 0,\\
\text{LCMV special case:}\quad
\min_{\vec h_u}\;&\vec h_u^H(\mathbf T_u^H\mathbf R_{nn}\mathbf T_u)\vec h_u,\qquad
\text{s.t.}\;(\mathbf T_u^H\mathbf C_{\mathrm c})^H\vec h_u=\vec g_{\mathrm c}.
\end{aligned}\tag{13-21}$$

Constrained DASF obeys a hard **degrees-of-freedom rule**: local dimension must strictly exceed constraint count ($L_u > P$). If $L_u = P$, the square constraint locks $\vec h_u$ rigidly and stalls iteration 1. Unlocking requires increasing broadcast streams $R$ and padding an orthonormal Gram–Schmidt column pool (verified in [E13-20](#e13-20)).

#### 3. Bitrate, RAM, and Global Relative Residual Budgets

Track three concrete budgets (worked out in [E13-09](#e13-09) and [E13-10](#e13-10)):

1. **$16\,\mathrm{kHz}$ mono payload**: Time-domain PCM16 takes $256\,\mathrm{kbit/s}$ and `float32` takes $512\,\mathrm{kbit/s}$. Raw `complex64` one-sided STFT frames ($N=512, H=256$) cost $\frac{f_s}{H}(\lfloor N/2\rfloor+1)Q\times 64 = 1.028\,\mathrm{Mbit/s}$—over $4\times$ PCM16. Wireless nodes therefore often invert WOLA back to time domain before encoding, trading one frame of latency and mild aliasing for airtime.
2. **Per-node RAM vs. network RAM**: For $U=4, M_u=2$, each $5\times 5$ `complex128` covariance takes $400\,\mathrm{B}$ (below an 8-mic hub's $1024\,\mathrm{B}$). Across all four nodes, however, total RAM rises to $1600\,\mathrm{B}$.
3. **Solver counts and global residuals**: Fair convergence plots align cumulative node solves. Offline validation checks the **global relative residual $\eta_u$** against centralized normal equations rather than zero local residuals:

$$\begin{aligned}
\vec\rho_u&=\mathbf R_{xx}\vec w_{u,\mathrm{eff}}-\vec r_{xd_u},\\
\eta_u&=\frac{\|\vec\rho_u\|_2}{\|\vec r_{xd_u}\|_2}.
\end{aligned}\tag{13-22}$$

![Figure 66: Cumulative node-solve budgets and live update states across sequential, simultaneous, and relaxed DANSE](../figures_en/fig66_distributed_updates.png)

Aligning cumulative node solves on the 4-mic correlated-noise benchmark, Figure 66(a) captures the stale-weight spike ($0.438$) at solve 4. Sequential round-robin ($16$ solves) beats full-step simultaneous ($28$ solves) and half-step relaxation ($78$ solves). Panel (b) tracks $\max_u\eta_u$ dropping to $10^{-8}$.

<a name="sec-13-15"></a>

### 13.15 Blind Wireless SRO Estimation (DWACD), Packet-Drop Fallback, and Physical Layers

Crystal drift $\rho_{\mathrm{sro}}=(f_d-f_s)/f_s$ and asynchronous SRC basics are covered in [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2) (at $2.4\,\mathrm{kHz}$, a $100\,\mathrm{ppm}$ offset hits a $180^\circ$ null in $t_{\mathrm{null}}=1/(2f\rho_{\mathrm{sro}})\approx 2.08\,\mathrm{s}$; see [E13-19](#e13-19)). Consumer wireless gear lacks AES67/PTPv2 hardware clock lock, so nodes must run **blind reference-free SRO estimation and closed-loop compensation** directly from noisy audio.

#### 1. Blind SRO Estimation Core: Cross-Frame Coherence Drift (DWACD)

When a remote crystal runs fast ($\rho_{\mathrm{sro}}>0$), like a fast watch, it samples at earlier physical times $(1-\rho_{\mathrm{sro}})n/f_s$. Each hop $H$ adds a negative phase lag $-\mathrm{j}2\pi f_k\rho_{\mathrm{sro}} H/f_s$ to the remote spectrum. Under this book's cross-PSD convention $\hat G_{12}[k,\ell]=\hat{\mathbb{E}}[X_1[k,\ell]X_2^*[k,\ell]]$, conjugating flips the sign to positive. Multiplying two cross-PSDs separated by $L$ frames cancels the unknown static propagation delay $\tau_0$, leaving a clean phase ramp proportional to frequency $f_k$:

$$\begin{aligned}
\hat G_{12}[k,\ell]
&=\hat{\mathbb{E}}\big[X_1[k,\ell]\,X_2^*[k,\ell]\big],\\
\Delta\phi_k
&=+2\pi f_k\frac{\rho_{\mathrm{sro}} H}{f_s},\\
P_k[\ell]
&=\hat G_{12}[k,\ell+L]\,\hat G_{12}^*[k,\ell]
\propto\exp\!\left(+\mathrm{j}2\pi f_k\frac{\rho_{\mathrm{sro}} L H}{f_s}\right).
\end{aligned}\tag{13-23}$$

**DWACD** (Gburrek et al., ICASSP 2022) extracts $\hat\rho_{\mathrm{sro}}$ via coherence-weighted slope fitting or peak search on $P_k[\ell]$ with VAD-gated reference updates. Highly reverberant rooms can also use **DXCP-PhaT** (Chinaev et al. 2021). Two engineering guardrails keep estimation accurate:

- **Joint activity gating**: Asymmetric silence across the two windows biases the speech centroid, pushing $+100\,\mathrm{ppm}$ up by $+20\%$ to $+120.1\,\mathrm{ppm}$. Enabling joint VAD gating keeps error within $0.35\,\mathrm{ppm}$ ([E13-21](#e13-21)).
- **Double-plus WOLA-SRO compensation**: Split cumulative drift $\delta(\ell)=\rho_{\mathrm{sro}}\ell H$ into integer slip $m_\ell=\operatorname{round}(\delta(\ell))$ and fractional part $\Delta_\ell=\delta(\ell)-m_\ell\in[-0.5,0.5]$. Advance the read pointer by **$+m_\ell$** samples, and multiply each bin by **$\exp(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell)$** (valid when $|\rho_{\mathrm{sro}}|N\ll 1$; switch to sample-level SRC if intra-frame drift grows larger).

<a id="clock-recovery-recordings"></a>

#### 2. Three-Phone Validation (LibriWASN) and Dropout/Quantization Scoring

We tested three consumer smartphones (Pixel 7, Pixel 6a, and Xiaomi) on real room recordings ($T_{60}\approx 200\,\mathrm{ms}$) from [LibriWASN 1.0.0](https://doi.org/10.5281/zenodo.7960972). Both segmented GCC-PHAT slope tracking (with 3-block dropout re-lock gating) and upstream `paderwasn` `DynamicWACD` pulled real drift into single-digit ppm:

| Input and Reference Clock | Segmented GCC-PHAT (ppm) | DWACD Estimate (ppm) | Pre-Comp Delay Slope (ppm) | Post-DWACD Slope (ppm) |
|---|---:|---:|---:|---:|
| Synthetic control ($+100\,\mathrm{ppm}$) | $+99.73$ | $+100.50$ | $+100.11$ | **$-0.51$** |
| Synthetic control ($-75\,\mathrm{ppm}$) | $-74.86$ | $-75.10$ | $-74.85$ | **$+0.09$** |
| Real phones: Pixel 6a vs. Pixel 7 | $+2.76$ | $+3.21$ | $+4.00$ | **$+0.08$** |
| Real phones: Xiaomi vs. Pixel 7 | $-16.38$ | $-15.16$ | $-15.51$ | **$-1.68$** |

Figure 67 compares $+100\,\mathrm{ppm}$ SRO compensation against 5-packet ($50\,\mathrm{ms}$) wireless dropout strategies (matching [E13-11](#e13-11) and [E13-12](#e13-12)).

![Figure 67: Finite-record comparison of clock-drift compensation and packet-dropout fallback strategies](../figures_en/fig67_distributed_transport.png)

Figure 67 reveals two counterintuitive facts:
- **Panel (a) Clock-drift SRC**: Uncompensated $+100\,\mathrm{ppm}$ drift degrades NMSE from $0.154$ to $0.351$. Linear-interpolation SRC drops it to $0.136$—below the synchronous baseline only because two-point linear interpolation acts as a mild low-pass filter that trims high-frequency noise and alters input statistics.
- **Panel (b) 5-packet dropout**: Full-utterance averages look nearly tied ($0.169$ vs. $0.162$). **In-gap scoring exposes a huge split**: zero-filling spikes to $0.682$, whereas explicit fallback to local 2-mic MWF holds $0.444$.

Single-channel VoIP time-scaling buffers (like NetEQ) and neural PLC alter phase. Always run waveform-level cooperation directly atop synchronous SRC and explicit dropout masks.

#### 3. Wireless Physical Layers and 16-Bit Link Quantization Bounds

| Physical Transport | Payload and Jitter | Sync and Waveform Cooperation Fit |
|---|---|---|
| **BLE LE Audio (LC3/BIS)** | $16\text{--}320\,\mathrm{kbit/s}$, $10\text{--}30\,\mathrm{ms}$ isochronous frames | Ultra-low power for wearables; lossy LC3 alters linear phase, limiting coherent fusion |
| **Wi-Fi (802.11)** | Tens to hundreds of $\mathrm{Mbit/s}$, $5\text{--}100\,\mathrm{ms}$ random jitter | Strong fit for uncompressed tabletop audio; needs software blind SRO (DWACD) and local fallback |
| **UWB (802.15.4z)** | Sub-millisecond low-jitter impulse radio | Nanosecond timestamps and centimeter ranging make an ideal sync and geometry side channel |
| **Wired AES67 / PTPv2** | $1.152\,\mathrm{Mbit/s}$ for $48\,\mathrm{kHz}$ PCM24 | Verify that ADCs truly hardware-lock to the grandmaster rather than just stamping PTP packets |

Over a clip-free 16-bit integer link (step $\Delta = 2^{-15}$), the quantization error bound for per-mic quantized transport and the disk-decoded steady-window NMSE are given by Eqs. (13-24)–(13-25). Pre-combining the scalar broadcast locally before single quantization tightens the white-noise peak error bound from $5\Delta/26$ down to $\Delta/13$ (see [E13-13](#e13-13)):

$$\begin{aligned}
|e_{\mathrm{link}}[n]|&\le\frac{\Delta}{2}\sum_{m}|w_{r,m}|,\qquad
\frac{1}{|\mathcal I|}\sum_{n\in\mathcal I}|e_{\mathrm{link}}[n]|^2
\le\left(\frac{\Delta}{2}\sum_{m}|w_{r,m}|\right)^2,
\end{aligned}\tag{13-24}$$

$$\begin{aligned}
E_{\mathrm{PCM}}&=\sum_{n\in\mathcal I}(Y[n]-D[n])^2,\qquad
P_{\mathrm{ref}}=\sum_{n\in\mathcal I}D[n]^2,\qquad
\mathrm{NMSE}_{\mathrm{PCM}}=E_{\mathrm{PCM}}/P_{\mathrm{ref}}.
\end{aligned}\tag{13-25}$$

> **Companion Code and Synthetic Verification WAVs**: Pure-NumPy solvers live in the [distributed core](../codes/chapters/ch13/core/distributed.py), [DASF and sync module](../codes/chapters/ch13/core/dasf_and_ptp.py), and [distributed audio module](../codes/chapters/ch13/core/distributed_audio.py). Run `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises` to verify all 21 exercises. The complete $16\,\mathrm{kHz}$ deterministic multi-tone suite (all 17 WAVs plus the [audio checksum manifest](../codes/chapters/ch13/distributed_audio/MANIFEST.json) covering clean references, 4-ch observations, compressed fusion, PCM16 transport, SRO compensation, and dropout fallback) is linked below.
>
> [Node 1 Reference](../codes/chapters/ch13/distributed_audio/reference_node1.wav) | [Node 2 Reference](../codes/chapters/ch13/distributed_audio/reference_node2.wav) | [4-Ch Array White](../codes/chapters/ch13/distributed_audio/array_white.wav) | [4-Ch Array Correlated](../codes/chapters/ch13/distributed_audio/array_correlated.wav) | [Local White](../codes/chapters/ch13/distributed_audio/local_node1.wav) | [Remote Scalar Broadcast](../codes/chapters/ch13/distributed_audio/remote_scalar_white.wav) | [Central White](../codes/chapters/ch13/distributed_audio/central_white.wav) | [Compressed White](../codes/chapters/ch13/distributed_audio/compressed_white.wav) | [Central Correlated](../codes/chapters/ch13/distributed_audio/central_correlated.wav) | [Adapted Correlated](../codes/chapters/ch13/distributed_audio/compressed_correlated.wav) | [Stale Correlated](../codes/chapters/ch13/distributed_audio/stale_correlated.wav) | [Node 2 Central Correlated](../codes/chapters/ch13/distributed_audio/central_node2_correlated.wav) | [PCM16 Transport White](../codes/chapters/ch13/distributed_audio/transport_pcm16_white.wav) | [Clock Misaligned](../codes/chapters/ch13/distributed_audio/clock_misaligned_white.wav) | [Linear SRC](../codes/chapters/ch13/distributed_audio/clock_linear_corrected_white.wav) | [Drop Zero-Fill](../codes/chapters/ch13/distributed_audio/packet_zerofill_white.wav) | [Drop Local Fallback](../codes/chapters/ch13/distributed_audio/packet_local_fallback_white.wav). Full scripts and phone-recording recipes live in the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md) and [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-13-16"></a>

### 13.16 Twenty-One Exercises: From Compression Directions to End-to-End System Verification

The twenty-one exercises below are organized in place into two tiers (unless noted otherwise, $d = s$ and $\phi_s = 1$, every effective weight is verified through Eq. (13-3), and `chapter13_exercises.run_experiments()` reproduces all 21 IDs):

| Tier | Exercise Range | Core Skills & Topics |
|---|---|---|
| **Core & Foundations** | [E13-01](#e13-01)–[E13-12](#e13-12) | Complex conjugation, broadcast scaling, sequential/simultaneous updates, multi-target rank, rank deficiency & loading, bitrate/RAM budgets, linear SRC, and packet-drop fallback |
| **★ Advanced & System Extensions** | [E13-13](#e13-13)–[E13-21](#e13-21) | PCM16 link bounds & 3-tier scoring, Jacobi divergence & $rS$-DANSE$^+$ step sizes, tree summation, GEVD whitening, broadcast coordinate transforms, PTPv2 budgets, DASF-LCMV, and DWACD two-window gating |

<a id="e13-01"></a>
#### E13-01: Complex Reference Conjugation Cannot Be Omitted

**Problem.** Under §13.7's spatially white 4-mic model ($\vec a = [1, 1/2, 2, -1/2]^\top$, $\mathbf R_{nn} = \mathbf I_4$), set $d = (1 + \mathrm{j})s$. Find $\vec r_{xd}$, $\vec w^\star$, absolute MSE, and NMSE, and explain why raw MSEs cannot rank nodes with different reference scales.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-01">
<summary>Hint and Full Solution (Vol. 3 · E13-01)</summary>

- **Starting hint**: Substitute $d = c_u s$ into $\vec r_{xd} = \mathbb E[\vec x d^*]$ while keeping the conjugate $c_u^*$, then inspect how $|c_u|^2$ scales absolute MSE versus NMSE.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-01](../solutions_en/exercises/ch13.md#e13-01)
</details>

<a id="e13-02"></a>
#### E13-02: Broadcast Rescaling Invariance of Effective Global Weights

**Problem.** Scale §13.7's remote broadcast filter $\vec f_2 = [2, -1/2]^\top$ by $\vec f'_2 = \gamma\vec f_2$ ($\gamma = 2\mathrm{j}$). Write the transformed broadcast and receiving coefficient, and state when norm normalization should not be applied blindly.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-02">
<summary>Hint and Full Solution (Vol. 3 · E13-02)</summary>

- **Starting hint**: Express the transformed broadcast $z'_2 = (\gamma\vec f_2)^H\vec x_2$ with conjugate $\gamma^*$, then solve for the matching receiving scalar $g'_1$ that keeps $\vec w_{\mathrm{eff}}$ unchanged.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-02](../solutions_en/exercises/ch13.md#e13-02)
</details>

<a id="e13-03"></a>
#### E13-03: True Round-Robin Updates and Stale Receiving Snapshots

**Problem.** Trace $1 \to 2 \to 1$ from $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$ on §13.9's white-noise model, listing broadcasts, local weights, and live effective global weights, and explain why Step 2 does not guarantee monotonic improvement everywhere.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-03">
<summary>Hint and Full Solution (Vol. 3 · E13-03)</summary>

- **Starting hint**: Update only the active node's local filter at each step while keeping the peer's receiving scalar frozen, then evaluate Eq. (13-3) on the live effective global weight $\mathbf T_u\vec h_u$.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-03](../solutions_en/exercises/ch13.md#e13-03)
</details>

<a id="e13-04"></a>
#### E13-04: Finite Update Budgets Require Reporting Live Directions and Global Residuals

**Problem.** Under a budget of 1–3 sequential updates, how should distance to the centralized optimum be measured, and why is the active node's local residual insufficient?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-04">
<summary>Hint and Full Solution (Vol. 3 · E13-04)</summary>

- **Starting hint**: Distinguish the current node's local normal-equation residual from the network-wide centralized MSE gap across all nodes' live effective weights.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-04](../solutions_en/exercises/ch13.md#e13-04)
</details>

<a id="e13-05"></a>
#### E13-05: Simultaneous Versus Fixed Half-Step Relaxed Updates

**Problem.** On §13.8's correlated-noise model (same initialization as [E13-04](#e13-04)), compare full-step Simultaneous ($\alpha = 1$) and fixed half-step simplified Relaxed ($\alpha = 1/2$) updates, and explain whether $rS$-DANSE$^+$ theorems apply directly.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-05">
<summary>Hint and Full Solution (Vol. 3 · E13-05)</summary>

- **Starting hint**: Run synchronous updates on §13.8's correlated-noise model at $\alpha = 1$ vs. fixed simplified half-step $\alpha = 1/2$, tally effective weights, NMSE, and cumulative solves, and check whether omitting $\mathbf G_{uu}^{i+1}$ or using constant $\alpha$ violates $rS$-DANSE$^+$ theorem assumptions.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-05](../solutions_en/exercises/ch13.md#e13-05)
</details>

<a id="e13-06"></a>
#### E13-06: Rank-Deficient Broadcast Under Two Simultaneous Targets

**Problem.** On Eq. (13-17), Node 1 targets both $s_1$ and $s_2$, yet Node 2 broadcasts only scalar sum $x_3 + x_4$. Find centralized vs. compressed MSEs and the minimal lossless fix.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-06">
<summary>Hint and Full Solution (Vol. 3 · E13-06)</summary>

- **Starting hint**: Compare the target subspace dimension ($S = 2$) against the broadcast dimension ($Q = 1$) in the DANSE lossless rank condition, then check both sources' MSEs under scalar compression.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-06](../solutions_en/exercises/ch13.md#e13-06)
</details>

<a id="e13-07"></a>
#### E13-07: Zero Broadcast and Safe Local Fallback

**Problem.** When a remote node sends an all-zero broadcast ($\vec f_2 = \vec 0$), what happens to $\tilde{\mathbf R}_1$, how should solvers fall back, and why does a zero broadcast not mean remote noise was removed?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-07">
<summary>Hint and Full Solution (Vol. 3 · E13-07)</summary>

- **Starting hint**: Plug $\vec f_2 = \vec 0$ into $\tilde{\mathbf R}_1$ to spot the resulting zero row and column singularity, fall back cleanly to local-only MWF without the remote channel, and distinguish a silent broadcast from removed remote noise.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-07](../solutions_en/exercises/ch13.md#e13-07)
</details>

<a id="e13-08"></a>
#### E13-08: Indefinite Matrices, Ill-Conditioning, and Diagonal Loading

**Problem.** Can a $2 \times 2$ symmetric matrix with diagonal $1$ and off-diagonal $2$ be a valid noise covariance? How does it differ from $\operatorname{diag}(1, 10^{-12})$? Is diagonal loading $\varepsilon\mathbf I$ ($\varepsilon > 0$, following Rule N6) merely a numerical trick?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-08">
<summary>Hint and Full Solution (Vol. 3 · E13-08)</summary>

- **Starting hint**: Check the eigenvalues of both matrices to separate indefiniteness from ill-conditioning, then interpret $\varepsilon\mathbf I$ physically as adding isotropic sensor white noise.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-08](../solutions_en/exercises/ch13.md#e13-08)
</details>

<a id="e13-09"></a>
#### E13-09: Payload Bitrates Across PCM16, Float32, Complex64 Spectra, and Cast Modes

**Problem.** Compute $16\,\mathrm{kHz}$ mono payload bitrates for PCM16, `float32`, and one-sided `complex64` spectra ($N = 512, H = 256$), plus per-cycle packet counts on a 4-node full mesh under broadcast vs. unicast.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-09">
<summary>Hint and Full Solution (Vol. 3 · E13-09)</summary>

- **Starting hint**: Multiply sample or frame rate by bits per sample (or $(N/2+1)$ complex bins per hop $H$), then count directed transmissions per cycle on a $U$-node full mesh under broadcast versus unicast.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-09](../solutions_en/exercises/ch13.md#e13-09)
</details>

<a id="e13-10"></a>
#### E13-10: Per-Node RAM, Network-Wide RAM, and Cumulative Matrix Solves

**Problem.** Four 2-mic nodes each broadcast one stream, storing one single-bin `complex128` ($16$-byte) covariance. Compare per-node and total bytes against an 8-mic hub, and explain why outer round counts misrepresent solver cost.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-10">
<summary>Hint and Full Solution (Vol. 3 · E13-10)</summary>

- **Starting hint**: Compare local covariance dimension $L_u = M_u + (U-1)Q$ against centralized $M = \sum_u M_u$ in bytes ($16\,L_u^2$ per node vs. $16\,M^2$), and count total per-node solves rather than outer rounds.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-10](../solutions_en/exercises/ch13.md#e13-10)
</details>

<a id="e13-11"></a>
#### E13-11: Known SRO and Linear-Interpolation SRC Comparison

**Problem.** Compare synchronous remote broadcast, $+100\,\mathrm{ppm}$ drift, and known-rate linear-interpolation SRC. State the interpolation coordinate direction and why post-SRC NMSE can drop below synchronous $2/13$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-11">
<summary>Hint and Full Solution (Vol. 3 · E13-11)</summary>

- **Starting hint**: Map reference sample times onto the drifted remote clock $f_2 = f_s(1 + \rho_{\mathrm{sro}})$ to get the interpolation coordinate direction, then analyze how linear interpolation's mild low-pass smoothing can push post-SRC steady NMSE slightly below the synchronous $2/13$ baseline.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-11](../solutions_en/exercises/ch13.md#e13-11)
</details>

<a id="e13-12"></a>
#### E13-12: Matching Denominators Across Packet-Drop Gap Strategies

**Problem.** Over a $5$-packet ($800$-sample) dropout inside the steady window, hand-calculate in-gap and full $28800$-sample average MSE for zero-fill (fixed weights) vs. local 2-mic MWF fallback, and explain why both metrics are needed.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-12">
<summary>Hint and Full Solution (Vol. 3 · E13-12)</summary>

- **Starting hint**: Evaluate the exact MSE inside the $800$-sample dropout gap first, then combine the $800$ gap samples with the $28000$ normal steady samples under a single $28800$-sample denominator.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-12](../solutions_en/exercises/ch13.md#e13-12)
</details>

<a id="e13-13"></a>
#### E13-13: PCM16 Remote Transport Error Bounds and Three-Tier Steady-Window Reconciliation

**Problem.** (1) Encode scalar broadcast $z_2 = 2x_3 - x_4 / 2$ to 16-bit WAV ($\Delta = 1/32768$), reload it, and fuse via receiving weight $2/13$. Compare its peak link-error bound and measured value against quantizing both remote mics individually. (2) Explain why Fig. 65's analytical, float, and disk PCM ratios $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$ (Eq. (13-25)) agree closely without being bit-identical.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-13">
<summary>Hint and Full Solution (Vol. 3 · E13-13)</summary>

- **Starting hint**: Multiply the half-LSB bound $\Delta/2$ by $|g_1| = 2/13$ for scalar-broadcast quantization and compare against summing two individually quantized mic bounds, then trace finite-window variance and integer rounding across Fig. 65's three tiers.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-13](../solutions_en/exercises/ch13.md#e13-13)
</details>

<a id="e13-14"></a>
#### E13-14: Divergence Counterexample Under Unrelaxed Jacobi Coupling

**Problem.** On $3 \times 3$ SPD $\mathbf R = 0.1\mathbf I_3 + 0.9\,\vec 1\vec 1^\top$ with $\vec r = [1, 1, 1]^\top$, compare $\vec w^{i+1} = \vec w^i + \alpha\vec\rho^i$ ($\vec\rho^i = \vec r - \mathbf R\vec w^i$) from $\vec 0$ at $\alpha = 1$ vs. $\alpha = 1/2$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-14">
<summary>Hint and Full Solution (Vol. 3 · E13-14)</summary>

- **Starting hint**: Compute the eigenvalues of iteration matrix $\mathbf M(\alpha) = \mathbf I_3 - \alpha\mathbf R$ for $\mathbf R = 0.1\mathbf I_3 + 0.9\,\vec 1\vec 1^\top$, and check whether the spectral radius stays below $1$ at $\alpha = 1$ versus $\alpha = 1/2$.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-14](../solutions_en/exercises/ch13.md#e13-14)
</details>

<a id="e13-15"></a>
#### E13-15: Auditing the Three Step-Size Conditions of $rS$-DANSE$^+$

**Problem.** Test $1/(i + 1)$, $1/2$, $2^{-i-1}$, and $1/(i + 1)^2$ ($i = 0, 1, 2, \ldots$) against Eq. (13-15), and note whether Eq. (13-15) suffices without $\mathbf G_{uu}^{i+1}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-15">
<summary>Hint and Full Solution (Vol. 3 · E13-15)</summary>

- **Starting hint**: Check each sequence against all three Eq. (13-15) rules (boundedness, $\sum \alpha_i = \infty$, and $\sum \alpha_i^2 < \infty$), then explain why the convergence theorem still depends on the $\mathbf G_{uu}^{i+1}$ update structure.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-15](../solutions_en/exercises/ch13.md#e13-15)
</details>

<a id="e13-16"></a>
#### E13-16: Directed Message Trace for Tree Same-Sample In-Network Summation

**Problem.** On chain $1 \leftrightarrow 2 \leftrightarrow 3$ rooted at Node $1$ with same-sample scalars $z_1 = 1, z_2 = 2, z_3 = 3$, list all directed up-cast and down-cast messages, compute each peer sum, and note the effect of link drops or stale frames.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-16">
<summary>Hint and Full Solution (Vol. 3 · E13-16)</summary>

- **Starting hint**: On chain $1 \leftrightarrow 2 \leftrightarrow 3$ rooted at Node 1, aggregate subtree partial sums upward from leaves to root, then broadcast exclusive complement sums downward so every node recovers its peers' sum, and note link-drop or stale-frame effects.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-16](../solutions_en/exercises/ch13.md#e13-16)
</details>

<a id="e13-17"></a>
#### E13-17: Cross-Checking GEVD Whitening Against Direct MWF

**Problem.** On Eq. (13-19) ($\mathbf R_{nn}$ diagonals $1$, off-diagonals $1/2$) and $\vec a = [1, 2]^\top$, find both whitened eigenvalues, verify GEVD reconstruction against direct MWF, and explain why pruning $\lambda_2 = 1$ is lossless.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-17">
<summary>Hint and Full Solution (Vol. 3 · E13-17)</summary>

- **Starting hint**: Factor $\mathbf R_{nn} = \mathbf L\mathbf L^H$ to form the whitened covariance $\mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}$, compute its two eigenvalues, and verify that keeping only $\lambda_1 > 1$ reproduces $\vec w_{\mathrm{MWF}}$.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-17](../solutions_en/exercises/ch13.md#e13-17)
</details>

<a id="e13-18"></a>
#### E13-18: Transforming Statistics into Consistent Coordinates After a Broadcast Version Switch

**Problem.** Two single-mic nodes observe $x_1 = s + v_1, x_2 = s + v_2$ ($d = s$; zero-mean uncorrelated unit-variance $s, v_1, v_2$). Old input is $\vec y = [x_1, x_2]^\top$; after Node 2 doubles broadcast gain, new input becomes $\vec y' = [x_1, 2x_2]^\top$. Hand-calculate: (1) old and new covariances, cross-correlations, and optimal weights; (2) mixed weight and true MSE when averaging old and new statistics $50/50$ untransformed; (3) lossless reuse via §13.13 Eq. (13-20) vs. an irreversible subspace switch.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-18">
<summary>Hint and Full Solution (Vol. 3 · E13-18)</summary>

- **Starting hint**: Write $\mathbf C = \operatorname{diag}(1, 2)$ so $\vec y' = \mathbf C\vec y$, compare the untransformed $50/50$ average against Eq. (13-20)'s transformed statistics $\mathbf C\mathbf R\mathbf C^H$, and evaluate true MSE via Eq. (13-3).
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-18](../solutions_en/exercises/ch13.md#e13-18)
</details>

<a id="e13-19"></a>
#### E13-19: AES67/PTPv2 Sub-Microsecond Sync Budget Versus Software SRO-DANSE

**Problem.** Consider a two-node system with $f_s = 48\,\mathrm{kHz}$ at an analysis frequency of $f = 2.4\,\mathrm{kHz}$.

(1) In the wired AES67 / IEEE 1588 PTPv2 system, assume the ADC sample clocks at both nodes are locked to the same master clock ($\rho_{\mathrm{sro}} = 0$). Each node has a fixed offset bounded by $|\tau_u| \le \tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s}$. Compute the sampling period $T_s$, the worst-case opposing phase offset $\phi_{\max}$, and the power loss and normalized complex waveform error power of the equal-weight sum $\hat s = \frac{1}{2}(1 + e^{-\mathrm{j}\phi_{\max}})s$ relative to node 1.

(2) The wireless nodes have free-running clocks with relative SRO $\rho_{\mathrm{sro}} = 100\,\mathrm{ppm}$. Assume equal target amplitudes and phases at the start. Compute the slip rate, $1$-sample slip period, phase rate, first $180^\circ$ null time $t_{\mathrm{null}}$ of the equal-weight sum, and per-hop steps at $N = 1024, H = 512$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-19">
<summary>Hint and Full Solution (Vol. 3 · E13-19)</summary>

- **Starting hint**: In Part (1), compute $T_s = 1/f_s$, worst-case $2\tau_{\mathrm{PTP}}$ phase offset $\phi_{\max}$ at $2.4\ \mathrm{kHz}$, and equal-weight sum attenuation; in Part (2), compute slip rate, null time $t_{\mathrm{null}} = 1/(2f\rho_{\mathrm{sro}})$, and per-hop phase steps for $H = 512$ at $\rho_{\mathrm{sro}} = 100\ \mathrm{ppm}$.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-19](../solutions_en/exercises/ch13.md#e13-19)
</details>

<a id="e13-20"></a>
#### E13-20: Unified DASF Subspaces: When Distributed MWF, MVDR, GEVD, and LCMV Align Versus Diverge

**Problem.** On §13.8's 4-mic correlated-noise model ($\vec a = [1, 1/2, 2, -1/2]^\top, \phi_s = 1, \mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8, q = 61/8$), verify via §13.14's DASF framework:

(1) Prove that centralized MWF, MVDR ($\vec a^\top\vec w = 1$), and unit-noise-norm principal GEVD are collinear and simultaneously lossless under $z_2 = 11x_3 - 24x_4$. (2) With null $\vec b = [0, 1, 1, 0]^\top$ ($\mathbf C = [\vec a, \vec b], \vec f = [1, 0]^\top, P = 2$), find centralized $P_{n,\mathrm{LCMV}}^\star$ vs. stale-broadcast $P_{n,\mathrm{stale}}$. (3) With $\vec c_3 = [0, 0, 0, 1]^\top$ ($P = 3$), explain $R = 1$ ($L_u = 3$) lockup vs. $R = 2$ unlocking.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-20">
<summary>Hint and Full Solution (Vol. 3 · E13-20)</summary>

- **Starting hint**: Check whether all three rank-one solutions are scalar multiples of $\mathbf R_{nn}^{-1}\vec a$, then count remaining local degrees of freedom $L_u - P$ as extra linear constraints are added.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-20](../solutions_en/exercises/ch13.md#e13-20)
</details>

<a id="e13-21"></a>
#### E13-21: DWACD-Inspired Two-Window Cross-Spectrum Slope Estimation and Activity Gating

This synthetic exercise isolates the drift phase slope and known activity gating of two-window cross-spectrum estimation (omitting DWACD's coherence normalization and recursive state; for post-estimation resampling and packet-gap reacquisition, see the [three phone recordings in §13.15](#clock-recovery-recordings)).

**Problem.** Following §13.15 Eq. (13-23) ($\hat G_{12}[k,\ell] = \hat{\mathbb{E}}[X_1[k,\ell]\,X_2^*[k,\ell]]$), set $f_s = 16\,\mathrm{kHz}, N = 512, H = 256$ ($16\,\mathrm{ms}$), $\rho_{\mathrm{sro}} = +100\,\mathrm{ppm} = 10^{-4}$, and static TDOA $\tau_0 = 1.75$ samples. Using two segments of length $L_w = 100$ frames separated by $B = 200$ frames ($3.2\,\mathrm{s}$) across $k \in [16, 128]$ ($500\text{--}4000\,\mathrm{Hz}$), form $P[k] = \bar G_{12}^{(2)}[k]\big(\bar G_{12}^{(1)}[k]\big)^*$:

(1) Compute cumulative drift $\Delta n_{\mathrm{true}}$, slope $\alpha_{\mathrm{true}}$, endpoint phases, and intra-frame drift $|\rho_{\mathrm{sro}}| N$. Explain why coherent peak search avoids $2\pi$ wrapping at $k = 128$. (2) Use coherent active speech ($P_s = 100, P_n = 1$) plus uncorrelated silence or local bursts (seed `13021`, $20$ trials). Compare **jointly active gated two-window estimation** against **ungated averaging** across symmetric silence, asymmetric silence, and local bursts.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch13.md#e13-21">
<summary>Hint and Full Solution (Vol. 3 · E13-21)</summary>

- **Starting hint**: Compute cumulative drift $\Delta n_{\mathrm{true}}$, phase slope, and endpoint phase at $k = 128$ across the $B = 200$-frame ($3.2\ \mathrm{s}$) separation first to see why coherent peak search avoids $2\pi$ wrapping, then compare jointly active gated estimation against ungated averaging under silence and local bursts.
- **Full derivation and check**: See [solutions_en/exercises/ch13.md#e13-21](../solutions_en/exercises/ch13.md#e13-21)
</details>

<a name="sec-13-17"></a>

### 13.17 Primary References and Further Reading

The following references and technical specifications underpin this chapter's distributed compressed-subspace theory, topology-independent extensions, sampling rate offset compensation, and streaming implementation boundaries:

- Bertrand, A. & Moonen, M., *Distributed Adaptive Node-Specific Signal Estimation in Fully Connected Sensor Networks — Part I: Sequential Node Updating* (*IEEE Transactions on Signal Processing* 58(10), 5277–5291, 2010; [Technical Report 09-65](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)) and *Part II: Simultaneous and Asynchronous Node Updating* (*IEEE Transactions on Signal Processing* 58(10), 5292–5306, 2010; [Technical Report 09-178](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)). Part I derives sequential updates; Part II presents basis-aligned simultaneous $rS$-DANSE$^+$ and asynchronous $rA$-DANSE$^+$. [§13.10](#sec-13-10) details per-iteration solvability and the sparse-update counterexample.
- Bertrand, A. et al., IWAENC 2010 ([author PDF](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)): §§II-C and III detail online WOLA framing ($\sqrt{\text{Hann}}$ overlap), exponential covariance updates, and frequency-domain SDW-MWF implementation details.
- Szurley, J., Bertrand, A., & Moonen, M., *Topology-Independent Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*, *IEEE Transactions on Signal and Information Processing over Networks* 3(1), 130–144, 2017 ([Technical Report 15-87](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)): introduces TI-DANSE via tree-based in-network summation and transmitter inverse-transform coordinate normalization $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$ with convergence proofs.
- Serizel, R., Moonen, M., Van Dijk, B., & Wouters, J. (2014) and Hassani, A., Bertrand, A., & Moonen, M., *GEVD-Based Low-Rank Approximation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*, 2016 ([author manuscript](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)): derive noise-whitened GEVD low-rank target covariance reconstruction and sequential GEVD-DANSE convergence analysis.
- Didier, P., van Waterschoot, T., Doclo, S., & Moonen, M., *Sampling Rate Offset Estimation and Compensation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Acoustic Sensor Networks*, *IEEE Open Journal of Signal Processing* 4, 71–79, 2023 ([arXiv:2211.02489v2](https://arxiv.org/html/2211.02489v2)): integrates cross-frame coherence-drift SRO tracking, per-bin phase compensation, and whole-sample slips into online DANSE.
- Didier, P. et al., TI-GEVD-DANSE (EUSIPCO 2024, [author manuscript](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf)) and TI-DANSE$^+$ ([2025 conference paper](https://arxiv.org/html/2506.20001v1); [2026 extended preprint](https://arxiv.org/html/2506.02797v2)): develop shared coordinate normalization for tree-based GEVD and root partial-sum fusion with broadcast-versioned statistics isolation; ongoing 2024–2027 distributed preprints (including TI-dMWF) are tracked in the [Living Ecosystem Yearbook (WASN Frontiers)](../ecosystem/frontiers_EN.md#sec-wasn-frontiers).
- Musluoglu, C. & Bertrand, A. (*Part I*) and Musluoglu, C., Hovine, C., & Bertrand, A. (*Part II*), *A Unified Algorithmic Framework for Distributed Adaptive Signal Fusion*, *IEEE Transactions on Signal Processing* 71, 1863–1878 & 1879–1894, 2023; together with Markovich-Golan, S., Gannot, S., & Cohen, I., *IEEE Transactions on Audio, Speech, and Language Processing* 21(2), 343–356, 2013 (EUSIPCO 2012): unify distributed MWF, MVDR, GEVD, and constrained LCMV under the DASF projected-subspace framework and formulate distributed multi-constraint GSC/LCMV.
- Cattivelli, F. S. & Sayed, A. H., *IEEE Transactions on Signal Processing* 58(3), 1035–1048, 2010; and Sayed, A. H., *Adaptation, Learning, and Optimization over Networks*, *Foundations and Trends in Machine Learning* 7(4–5), 311–801, 2014 ([DOI: 10.1561/2200000051](https://doi.org/10.1561/2200000051)): establish the Diffusion LMS parameter-fusion paradigm contrasted against signal-broadcast acoustic cooperation.
- Blind SRO research and far-field meeting benchmarks: Gburrek, T., Schmalenstroeer, J., & Haeb-Umbach, R., ICASSP 2022 (WACD/DWACD); Chinaev, A., Thüne, P., & Enzner, G., *IEEE/ACM TASLP* 29, 1881–1896, 2021 (DXCP-PhaT); and the CHiME-5/6/7/8 (Barker et al. 2018; Watanabe et al. 2020; Cornell et al. 2023/2024) and NOTSOFAR-1 (Vinnikov et al., Interspeech 2024) far-field meeting benchmarks; NOTSOFAR-1 is originally a single-device task rather than an asynchronous multi-device evaluation.
- Streaming transport standards, missing-data covariance, and companion manuals: RTP/RTCP timing and jitter specifications ([RFC 3550 §§5.1, 6.4.1](https://www.rfc-editor.org/rfc/rfc3550)); pairwise-complete non-PSD covariance caveats ([R `cor` documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)); and this repository's [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md) and [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

> **Cross-Chapter Baton**: Now that wireless nodes can exchange compressed single streams and track crystal drift, [Chapter 14: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md) moves to head-worn and ear-worn devices operating under tight cross-head RF and microsecond latency constraints.

---

> 📄 Page Info: 9 figures | [Back to Overview](00_overview.md)
