🌐 [简体中文](../chapters/13_distributed-enhancement.md) ｜ **English**

> **Chapter 13 · Extended Topic II (Distributed Enhancement)** | [Overview](00_overview.md) | Previous: [Chapter 12](12_acoustic-imaging.md) | Next: [Chapter 14](14_spatial-wearable-arrays.md) | Reference: [Appendix A](16_appendix-symbols-math.md) · [Appendix C](18_appendix-advanced-math.md)

---

## Chapter 13: Distributed Microphone Collaborative Enhancement

> **Dual-Track Reading Guide**: Unmarked subsections form the core track—walking from centralized MWF and lossless compression through white/correlated benchmarks, sequential DANSE, and clock/packet-loss deployment. Subsections marked `[★★ Advanced]` or `[★★★ Specialized]` house the sequential block-matrix proof, basis alignment and sparse-asynchronous counterexample, whitened GEVD, the unified DASF framework, and TI-dMWF; skip them on a first pass and return on demand.

<a name="sec-13-1"></a>

### 13.1 Why Multiple Nodes Exchange Sound

#### Define the Collaborative Output Objective First

Picture two smart pickup devices on a long conference table, each carrying two microphones: Device 1 sits beside the presenter, while Device 2 sits near an air-conditioning diffuser or projector fan. From a signal-processing viewpoint, a remote device provides two distinct forms of collaborative value.

It may sit closer to the talker and offer a high-SNR speech view, or sit next to an interferer and furnish a clean noise reference for local cancellation. Picking only the loudest device discards the spatial noise-cancellation aperture of every other node, while merging independent ASR transcripts discards cross-device waveform phase coherence altogether.

This chapter focuses on **waveform-level distributed collaborative enhancement**. Each node in a Wireless Acoustic Sensor Network (WASN) keeps all of its own local microphones while receiving a few linearly compressed streams broadcast by peers, fusing both locally into its own enhanced output.

![Figure 111: Centralized full-channel backhaul versus DANSE compressed-broadcast WASN topology](../figures_en/fig111_wasn_danse_topology.png)

Figure 111 contrasts centralized backhaul against distributed compressed broadcasting:

- **Panel (a) Centralized raw backhaul.** Every node sends all $M_u$ raw channels to a fusion center (FC). With the same sample rate and bit depth across channels, the audio data rate scales with the total channel count $\sum_u M_u$.
- **Panel (b) DANSE compressed broadcast.** Each node linearly condenses its $M_u$ local microphone signals into just $Q$ compressed streams (written $\vec z_u = \mathbf F_u^H\vec x_u$ in §13.5) and broadcasts them to its peers. It estimates its own target from its raw channels and the compressed streams it receives. At the same sample rate and bit depth as the raw streams, node $u$ sends $Q/M_u$ of its original audio payload rate. Actual airtime also depends on the broadcast scheme, protocol overhead, and retransmissions. Sequential DANSE can reach each node's centralized multichannel Wiener filter (MWF) solution under the conditions in [§13.10](#sec-13-10), including a shared low-dimensional target subspace.

Distinct nodes typically recover the target acoustic image as heard at their own location—left and right binaural hearing-aid nodes, for example, must preserve their own head-related cues—so optimal outputs need not be identical across nodes. Modeling this cleanly requires tracking discarded dimensions, node-specific target references, and when clocks and broadcast filters change.

[Chapter 10, §10.2](10_engineering-practice.md#sec-10-2) reviewed cross-device clock skew, sample synchronization, and buffering from a systems perspective. Here we address four algorithmic questions: when compressed streams match a centralized array without loss, how nodes adapt broadcasts without global statistics, how multiple targets and sparse topologies constrain broadcast dimension, and how finite frames, 16-bit quantization, sampling-rate offset, and packet drops reshape statistics and scoring.

| Collaboration Tier | Primary Inter-Node Exchange | Output Form and Fundamental Limits |
|---|---|---|
| Centralized full-channel enhancement | All raw multi-channel waveforms, or equivalent global cross-spectral statistics | Solved at a single fusion center; demands high backhaul bandwidth and strict sample-level synchronization |
| Best-channel / device selection | Speech quality scores plus the selected node's audio stream | Outputs audio from one winning device; forfeits spatial interference cancellation across unselected nodes |
| Waveform-level distributed enhancement | A few locally compressed waveforms / short-time complex spectra plus control state | Each node solves independently for its own node-specific target image; requires compression-subspace and sample-sync conditions |
| Post-ASR transcript fusion | Word-token lattices, confidence scores, and speaker timestamps | Outputs merged text transcripts only; produces no cross-device noise-suppressed audible waveform |

#### Terminology and Prerequisites for This Chapter

Core abbreviations and their roles in this chapter are summarized below for quick reference:

| Abbreviation | Full Term | Role in This Chapter |
|---|---|---|
| WASN | Wireless Acoustic Sensor Network | Collaborative network of pickup nodes, each carrying local microphones, compute, and wireless links |
| LMMSE | Linear Minimum Mean-Squared Error | Statistical criterion minimizing mean-square estimation error of a target acoustic image over linear combinations of available observations |
| MWF | Multichannel Wiener Filter | Estimates the target acoustic image at a designated reference channel under the LMMSE criterion from second-order mixture statistics |
| DANSE | Distributed Adaptive Node-specific Signal Estimation | Classical distributed algorithm updating local estimation weights and outbound broadcast compression filters sequentially or simultaneously |
| TI | Topology Independent | Extensions relaxing full-mesh broadcast assumptions via multi-hop in-network aggregation over trees or general connected graphs |
| GEVD | Generalized Eigenvalue Decomposition | Extracts low-rank target speech subspaces under a noise-whitened metric to suppress finite-snapshot covariance errors |
| WOLA | Weighted Overlap-Add | Time–frequency framework windowing time streams into frequency bins for filtering before inverse transform, synthesis windowing, and overlap-add |
| SRO | Sampling Rate Offset | Relative sampling-clock frequency skew between independent crystal oscillators across nodes (typically in parts per million, $\mathrm{ppm}$) |

Before continuing, review [Chapter 5, §5.5.1 on Multichannel Wiener Filtering (MWF)](05_beamforming.md#sec-5-5-1), along with complex inner products, Hermitian positive-definite matrices, and generalized eigenvalues in [Chapter 0, §0.2.5](00_math-foundations.md#sec-0-2-5), [§0.3](00_math-foundations.md#sec-0-3), and [Appendix A, §16.3](16_appendix-symbols-math.md#sec-16-3).

To establish geometric intuition for why a single broadcast channel can incur zero estimation loss, §§13.2–13.11 begin at a single frequency bin under synchronous sampling and exact population second-order statistics. Sections 13.12–13.15 then introduce low-rank subspace estimation, WOLA three-clock timing, bitrate and memory budgets, and SRO or packet-loss recovery.

<a name="sec-13-2"></a>

### 13.2 Writing Local Observations and Node-Specific References Separately

#### Partitioning the Global Observation Vector by Node

Consider a network of $U$ collaborative nodes where node $u$ carries $M_u$ local microphones ($u = 1, \ldots, U$), giving $M = \sum_{u=1}^U M_u$ sensors in total. At fixed frequency bin $k$ and frame $\ell$, stack node $u$'s local frequency-domain observations into $\vec x_u[k, \ell] \in \mathbb{C}^{M_u \times 1}$.

Stacking all $U$ nodes vertically produces the $M$-dimensional global observation vector $\vec x \in \mathbb{C}^{M \times 1}$. Starting with a single latent scalar target source $s$ and omitting fixed $[k, \ell]$ indices:

$$\begin{gathered}
\vec x=[\vec x_1^\top,\ldots,\vec x_U^\top]^\top,\\
\vec x=\vec a s+\vec n,\qquad d_u=c_u s.
\end{gathered}\tag{13-1}$$

Here $s \in \mathbb{C}$ is the dry source phasor at this bin, $\vec a \in \mathbb{C}^{M \times 1}$ is the global acoustic transfer vector to all $M$ microphones, and $\vec n \in \mathbb{C}^{M \times 1}$ is the global additive noise vector.

The right-hand relation $d_u = c_u s$ defines **node $u$'s specific target reference signal**, where $c_u \in \mathbb{C}$ is its chosen reference transfer factor. In practice, node $u$ usually designates one local microphone (global index $r_u$) so $c_u = a_{r_u}$, preserving the true amplitude and phase arriving at sensor $r_u$ while suppressing $n_{r_u}$.

Throughout this chapter we use forward Fourier kernel $e^{-\mathrm{j}2\pi f t}$ and conjugate inner-product output $y = \vec w^H\vec x$. Index conventions are bin $k$, frame $\ell$, time sample $n$, node indices $u, v$, iteration $i$, latent target dimension $S$, per-node broadcast dimension $Q$, and acoustic wavenumber $\kappa = 2\pi f / c$.

Transfer vector $\vec a$ in Eq. (13-1) may represent free-field direct propagation or early room reflections; finite frame lengths and causal hop latency in the time domain are analyzed in §13.13.

#### Power Units and Zero-Mean Orthogonality Conditions

Assume $s$ and $\vec n$ are zero-mean random variables with finite second moments and source–noise orthogonality $\mathbb{E}[s\vec n^H] = \vec 0^H$. Dry source power $\phi_s$, global noise covariance $\mathbf R_{nn}$, and global observation covariance $\mathbf R_{xx}$ follow directly:

$$\begin{aligned}
\phi_s&=\mathbb{E}[|s|^2],\qquad
\mathbf R_{nn}=\mathbb{E}[\vec n\vec n^H],\\
\mathbf R_{xx}&=\mathbb{E}[\vec x\vec x^H]
=\phi_s\vec a\vec a^H+\mathbf R_{nn}.
\end{aligned}\tag{13-2}$$

Here $\phi_s \ge 0$ is real, and $\mathbf R_{nn}, \mathbf R_{xx} \in \mathbb{C}^{M \times M}$ are Hermitian positive semidefinite. Uncalibrated digital audio uses dimensionless squared units, becoming $\mathrm{Pa}^2$ once pressure-calibrated (with $\vec a$ and $\vec w$ dimensionless). Changing FFT scaling requires rescaling $\mathbf R_{xx}$, cross-correlation vectors, and $\phi_{d_u}$ identically.

Keep one finite-sample nuance in mind: outer-product average $\frac{1}{L}\sum_{\ell=1}^L \vec x_\ell\vec x_\ell^H$ is an uncentered sample second moment that differs slightly from a centered sample covariance whenever the finite sample mean is nonzero ([Appendix A, E16-02](16_appendix-symbols-math.md#e16-02)). Sections 13.3–13.11 use exact population moments, while §13.15 specifies integer-period steady-window averages on synthetic waveforms.

<a name="sec-13-3"></a>

### 13.3 What Centralized MWF Actually Minimizes

#### Write the Complete Cost Function for Arbitrary Weights First

Before adding bandwidth limits, we establish the centralized benchmark: if node $u$ had access to all $M$ microphones and formed $\hat d_u = \vec w^H\vec x$, which weight vector $\vec w$ is optimal? Multichannel Wiener Filtering (MWF) minimizes the Mean-Squared Error (MSE) between reference $d_u$ and estimate $\hat d_u$.

Write reference power $\phi_{d_u} = \mathbb{E}[|d_u|^2]$ and $M \times 1$ cross-correlation vector $\vec r_{xd_u} = \mathbb{E}[\vec x d_u^*]$. Expanding the MSE cost $J_u(\vec w)$ for **any arbitrary** weight vector $\vec w \in \mathbb{C}^{M \times 1}$ gives:

$$\begin{aligned}
J_u(\vec w)&=\mathbb{E}\big[|d_u-\vec w^H\vec x|^2\big]\\
&=\mathbb{E}\big[(d_u-\vec w^H\vec x)(d_u^*-\vec x^H\vec w)\big]\\
&=\phi_{d_u}-\vec w^H\vec r_{xd_u}-\vec r_{xd_u}^H\vec w
+\vec w^H\mathbf R_{xx}\vec w\\
&=\phi_{d_u}-2\operatorname{Re}(\vec w^H\vec r_{xd_u})
+\vec w^H\mathbf R_{xx}\vec w.
\end{aligned}\tag{13-3}$$

The conjugate scalars $\vec w^H\vec r_{xd_u}$ and $\vec r_{xd_u}^H\vec w$ sum to $2\operatorname{Re}(\vec w^H\vec r_{xd_u})$. Whether $\vec w$ is globally optimal, partially converged, or transiently stale after a peer updates its broadcast, substituting the actually applied global weight into Eq. (13-3) always gives exact true MSE.

Start with a 1D real scalar parabola: for a single channel $x$ with variance $R > 0$ and cross-correlation $r$, $J(w) = \phi_d - 2rw + Rw^2$ opens upward with derivative $J'(w) = 2Rw - 2r = 0$, giving vertex $w^\star = r / R$ and floor $J^\star = \phi_d - r^2 / R$.

Lifting to complex $M$ dimensions when $\mathbf R_{xx} \succ 0$ is strictly positive definite, taking the Wirtinger gradient with respect to $\vec w^*$ ([Chapter 0, §0.4.1](00_math-foundations.md#sec-0-4-1); [Appendix A, §16.3](16_appendix-symbols-math.md#sec-16-3)) yields $\nabla_{\vec w^*} J_u(\vec w) = \mathbf R_{xx}\vec w - \vec r_{xd_u}$. Setting it to zero produces the unique centralized Wiener–Hopf normal equations, optimal weight $\vec w_u^\star$, and centralized MMSE floor $J_u^\star$:

$$\begin{aligned}
\mathbf R_{xx}\vec w_u^\star&=\vec r_{xd_u},\qquad
\vec w_u^\star=\mathbf R_{xx}^{-1}\vec r_{xd_u},\\
J_u^\star&=\phi_{d_u}
-\vec r_{xd_u}^H\mathbf R_{xx}^{-1}\vec r_{xd_u}.
\end{aligned}\tag{13-4}$$

In numerical code, solve $\mathbf R_{xx}\vec w_u^\star = \vec r_{xd_u}$ with a Hermitian positive-definite Cholesky solver rather than forming $\mathbf R_{xx}^{-1}$ explicitly.

Notice the domain of the bottom line of Eq. (13-4): simplifying to $\phi_{d_u} - \vec r_{xd_u}^H\vec w_u^\star$ cancels $-\vec r_{xd_u}^H\vec w_u^\star + (\vec w_u^\star)^H\mathbf R_{xx}\vec w_u^\star$ using the normal equations. Suboptimal or stale weights must be evaluated through all three terms of Eq. (13-3) ([Bertrand & Moonen 2010, Part I §II-A Eqs. (1), (2)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)).

#### Target References Cannot Be Read Straight Off Noisy Recordings

A common beginner question is whether raw recording $x_{r_u}$ at reference microphone $r_u$ can stand in for $d_u$ inside $\mathbb{E}[\vec x x_{r_u}^*]$. It cannot.

Define the $M$-dimensional global channel-selection vector $\vec e_{r_u} \in \{0, 1\}^{M \times 1}$ with $1$ in entry $r_u$ and $0$ elsewhere, so $x_{r_u} = \vec e_{r_u}^H\vec x$ and $\mathbb{E}[\vec x x_{r_u}^*] = \mathbf R_{xx}\vec e_{r_u}$. Because $x_{r_u} = c_u s + n_{r_u}$ carries sensor noise $n_{r_u}$, substituting $x_{r_u}$ turns the normal equations into $\mathbf R_{xx}\vec w = \mathbf R_{xx}\vec e_{r_u}$, collapsing the solution to $\vec w = \vec e_{r_u}$ with zero noise reduction.

Instead, write the clean target component across all $M$ microphones as $\vec x_s = \vec x - \vec n$ (in rank-one Eq. (13-1), $\vec x_s = \vec a s$) and define the $M \times M$ **target signal covariance matrix** $\mathbf R_{ss} = \mathbb{E}[\vec x_s\vec x_s^H]$ ($\mathbf R_{ss} = \phi_s\vec a\vec a^H$ for one source). By source–noise orthogonality $\mathbb{E}[\vec x_s\vec n^H] = \mathbf 0$, $\mathbf R_{xx} = \mathbf R_{ss} + \mathbf R_{nn}$, and for clean reference $d_u = \vec e_{r_u}^H\vec x_s$ the cross-correlation equals column $r_u$ of $\mathbf R_{ss}$: $\vec r_{xd_u} = \mathbb{E}[(\vec x_s + \vec n)\vec x_s^H\vec e_{r_u}] = \mathbf R_{ss}\vec e_{r_u}$.

In practical deployments where clean $d_u$ is unobserved, Voice Activity Detection (VAD) or time–frequency masks separate noise-only covariance $\hat{\mathbf R}_{nn}$ from speech-active covariance $\hat{\mathbf R}_{xx}$. Subtracting gives $\hat{\mathbf R}_{ss} = \hat{\mathbf R}_{xx} - \hat{\mathbf R}_{nn}$ (or the robust low-rank GEVD estimate in §13.12), whose $r_u$-th column supplies $\vec r_{xd_u} = \hat{\mathbf R}_{ss}\vec e_{r_u}$.

This subtraction rests on **short-term noise stationarity**: background noise statistics must stay consistent between silence and adjacent speech frames. If a sudden door slam or transient impact strikes during speech, the silence-estimated $\hat{\mathbf R}_{nn}$ misses it and subtraction leaks the new interference into $\hat{\mathbf R}_{ss}$.

Equation (13-3) also matches unweighted MWF, i.e., the Speech-Distortion-Weighted MWF (SDW-MWF) of [Chapter 5](05_beamforming.md) at trade-off factor $\mu_u = 1$. Under source–noise orthogonality, SDW-MWF explicitly balances speech distortion against residual noise via:

$$J_{\mathrm{SDW},u}(\vec w)=\mathbb{E}\big[|d_u-\vec w^H\vec x_s|^2\big]+\mu_u\,\mathbb{E}\big[|\vec w^H\vec n|^2\big].$$

Choosing $\mu_u > 1$ suppresses noise more aggressively at higher distortion, whereas $\mu_u < 1$ favors speech fidelity. When $\mathbf R_{nn} \succ 0$ and the target is rank one ($\mathbf R_{ss} = \phi_s\vec a\vec a^H$), distinct node penalties $\mu_u > 0$ keep every centralized optimal weight collinear with $\mathbf R_{nn}^{-1}\vec a$, altering only the scalar Wiener gain.

For multi-source or higher-rank targets ($\operatorname{rank}(\mathbf R_{ss}) \ge 2$), optimal weights stay inside the shared noise-weighted target subspace but need not stay collinear, so distinct $\mu_u$ can rotate directions inside that subspace. Because the sequential convergence theorem in §13.10 requires $Q = S$ and maps all node costs onto a common reference target, sharing a subspace alone does not guarantee convergence when nodes use different $\mu_u$.

<a name="sec-13-4"></a>

### 13.4 Reference Scale and Conjugation in the Rank-One Model

#### One Shared Source, Distinct Node-Specific Targets

Under the rank-one single-source model in Eq. (13-1), the centralized optimal weights in Eq. (13-4) admit an illuminating closed form. Substituting $d_u = c_u s$ and using $\mathbb{E}[s\vec n^H] = \vec 0^H$ gives:

$$\begin{aligned}
\vec r_{xd_u}&=\mathbb{E}[(\vec a s+\vec n)c_u^* s^*]
=\phi_s c_u^*\vec a,\\
\phi_{d_u}&=\mathbb{E}[|c_u s|^2]=|c_u|^2\phi_s.
\end{aligned}\tag{13-5}$$

Assume $\phi_s > 0$, $\vec a \ne \vec 0$, and $\mathbf R_{nn} \succ 0$, and define positive scalar $q = \vec a^H\mathbf R_{nn}^{-1}\vec a > 0$. When $\mathbf R_{nn}$ is calibrated in $\mathrm{Pa}^2$ and $\vec a$ is dimensionless, $q$ carries units $\mathrm{Pa}^{-2}$ while $\phi_s q$ is dimensionless and equals the **global maximum output SNR** after full-array matched filtering (digital-amplitude scaling uses its own consistent convention).

Without memorizing the Sherman–Morrison identity, left-multiply $\mathbf R_{nn}^{-1}\vec a$ directly by $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$:

$$\begin{aligned}
\mathbf R_{xx}(\mathbf R_{nn}^{-1}\vec a)
&=(\mathbf R_{nn}+\phi_s\vec a\vec a^H)\mathbf R_{nn}^{-1}\vec a\\
&=\vec a+\phi_s\vec a(\vec a^H\mathbf R_{nn}^{-1}\vec a)
=(1+\phi_s q)\vec a.
\end{aligned}$$

Left-multiplying both sides by $\mathbf R_{xx}^{-1}$ and dividing by $(1 + \phi_s q)$ yields $\mathbf R_{xx}^{-1}\vec a = \mathbf R_{nn}^{-1}\vec a / (1 + \phi_s q)$. Substituting this result and Eq. (13-5) into Eq. (13-4) gives node $u$'s centralized rank-one weight, MMSE, and Normalized MSE (NMSE):

$$\begin{aligned}
\vec w_u^\star&=\frac{\phi_s c_u^*}{1+\phi_s q}
\mathbf R_{nn}^{-1}\vec a,\\
J_u^\star&=\phi_{d_u}-\frac{\phi_s^2|c_u|^2 q}{1+\phi_s q}
=\frac{|c_u|^2\phi_s}{1+\phi_s q},\\
\operatorname{NMSE}_u^\star&=\frac{J_u^\star}{\phi_{d_u}}
=\frac{1}{1+\phi_s q}.
\end{aligned}\tag{13-6}$$

Two limiting checks confirm physical consistency: as $\phi_s q \to \infty$, $\operatorname{NMSE}_u^\star \to 0$; as $\phi_s q \to 0$, $\vec w_u^\star \to \vec 0$ and $\operatorname{NMSE}_u^\star \to 1$ (evaluating $\operatorname{NMSE}_u^\star$ requires $\phi_{d_u} > 0$, i.e., $\phi_s > 0$ and $c_u \ne 0$).

Multiplying numerator and denominator of $\vec w_u^\star$ by $q = \vec a^H\mathbf R_{nn}^{-1}\vec a$ and writing the centralized MVDR beamformer as $\vec w_{\mathrm{MVDR}} = (\mathbf R_{nn}^{-1}\vec a)/q$ factors $\vec w_u^\star$ into **three cascaded operators**:

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}
&=\frac{1}{q}\mathbf R_{nn}^{-1}\vec a,\\
\vec w_u^\star&=\vec w_{\mathrm{MVDR}}\cdot c_u^*
\cdot\frac{\phi_s q}{1+\phi_s q}.
\end{aligned}$$

With scalar Wiener gain $g_{\mathrm{W}} = \frac{\phi_s q}{1 + \phi_s q}$, the conjugate inner-product output $\hat d_u = (\vec w_u^\star)^H\vec x = g_{\mathrm{W}} c_u(\vec w_{\mathrm{MVDR}}^H\vec x)$ separates cleanly into three stages:

1. **Common network-wide MVDR spatial filter**: Every node first extracts dry source $s$ distortionlessly via the exact same global MVDR beamformer $\vec w_{\mathrm{MVDR}}$ while minimizing output noise, giving output power $\phi_s + 1/q$ and output SNR $\rho = \phi_s q$;
2. **Node-specific acoustic image projection**: Multiply by node $u$'s reference transfer factor $c_u$ to project dry $s$ onto $c_u s$; writing conjugate $c_u^*$ inside $\vec w_u^\star$ ensures $(\vec w_u^\star)^H\vec x$ restores $c_u$;
3. **Single-channel real Wiener shrinkage**: Multiply by $g_{\mathrm{W}} = \frac{\rho}{1 + \rho} \in (0, 1)$, trading mild amplitude shrinkage for steeper noise suppression to achieve $\operatorname{NMSE}_u^\star = 1/(1 + \rho)$.

This factorization reveals the core geometric insight of distributed compression: **because centralized optimal weights $\vec w_u^\star$ across all nodes $u = 1, \ldots, U$ are scalar multiples of the same global vector $\mathbf R_{nn}^{-1}\vec a$, each node only needs to share a one-dimensional spatial direction with the network.**

Partitioning the shared vector $\vec w_{\mathrm{MVDR}}$ by node as $[\vec v_1^\top, \ldots, \vec v_U^\top]^\top$ splits the network-wide spatial inner product into a sum of per-node scalars:

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}^H\vec x
&=\sum_{v=1}^{U}\vec v_v^H\vec x_v
 =\sum_{v=1}^{U} z_v,\\
\hat d_u
&=g_{\mathrm{W}}c_u\!\left(\vec v_u^H\vec x_u+\sum_{v\ne u} z_v\right).
\end{aligned}$$

Picture everyone at a table sharing one pot of master broth while each diner simply adjusts their own seasoning strength $c_u$: instead of sending every raw ingredient over the air, each remote node simmers its local sensors into one concentrated spoonful $z_v = \vec v_v^H\vec x_v$, and the local node blends its own portion with those condensed streams.

#### Why Averaging Unnormalized MSE Across Nodes Distorts Rankings

Equation (13-6) highlights a common evaluation pitfall. Suppose Node 1 sits farther from the talker with $d_1 = s$, while Node 2 sits closer where acoustic pressure doubles to $d_2 = 2s$.

By Eq. (13-6), Node 2's optimal weight doubles and its absolute MSE $J_2^\star = 4 J_1^\star$ quadruples. Yet its quality is not worse: reference power $\phi_{d_2} = 4\phi_{d_1}$ quadruples as well, leaving $\operatorname{NMSE}_1^\star = \operatorname{NMSE}_2^\star = 1/(1 + \phi_s q)$ identical.

Averaging unnormalized MSEs across nodes lets the loudest node dominate the score and distort rankings. In code, also verify complex $c_u$ conjugation: for $c_u = 1 + \mathrm{j}$, $\vec w_u^\star$ carries $c_u^* = 1 - \mathrm{j}$ so $(\vec w_u^\star)^H\vec x$ restores phase $1 + \mathrm{j}$ ([E13-01](#e13-01); [Chapter 5, E05-11](05_beamforming.md#e05-11)).

<a name="sec-13-5"></a>

### 13.5 Compressed Covariance and Effective Global Weights

#### Broadcast Streams Are Linear Combinations of Local Sensors

Now introduce bandwidth constraints: node $v$ owns $M_v$ microphones, but its wireless link carries only $Q$ compressed streams ($Q \ll M_v$, often $Q = 1$ for one source). Fixing local compression matrix $\mathbf F_v \in \mathbb{C}^{M_v \times Q}$, node $v$ broadcasts the $Q \times 1$ compressed vector $\vec z_v = \mathbf F_v^H\vec x_v$.

Receiving node $u$ stacks all $M_u$ raw local channels $\vec x_u$ atop the $(U - 1)Q$ compressed streams $\vec z_{-u}$ from peers $v \ne u$ (in ascending index order). The resulting $L_u = M_u + (U - 1)Q$-dimensional local observation $\tilde{\vec x}_u$ is a block-sparse linear projection $\mathbf T_u \in \mathbb{C}^{M \times L_u}$ of global $\vec x$:

$$\begin{gathered}
\tilde{\vec x}_u=[\vec x_u^\top,\vec z_{-u}^\top]^\top,\qquad
L_u=M_u+(U-1)Q,\\
\tilde{\vec x}_u=\mathbf T_u^H\vec x,\qquad
\mathbf T_u\in\mathbb{C}^{M\times L_u}.
\end{gathered}\tag{13-7}$$

Matrix $\mathbf T_u$ places identity $\mathbf I_{M_u}$ in node $u$'s row block across its first $M_u$ columns, places each remote node $v$'s matrix $\mathbf F_v$ in row block $v$ across the remaining $(U - 1)Q$ columns, and sets all other blocks to zero. On a two-node network, Node 1's projection is the compact $2 \times 2$ block template:

$$\mathbf T_1 =
\begin{bmatrix}
\mathbf I_{M_1} & \mathbf 0 \\
\mathbf 0 & \mathbf F_2
\end{bmatrix}
\in\mathbb{C}^{(M_1+M_2)\times(M_1+Q)},
\qquad
\mathbf T_1^H\vec x =
\begin{bmatrix}
\vec x_1 \\
\mathbf F_2^H\vec x_2
\end{bmatrix}
=\begin{bmatrix}
\vec x_1 \\
\vec z_2
\end{bmatrix}.$$

Note that $\mathbf T_u^H\vec x$ reduces $M$ global channels to $L_u$ local inputs rather than reconstructing individual remote waveforms. Figure 167 illustrates both the 3-node compression broadcast and its wireless bandwidth savings.

![Figure 167: Three-node DANSE compressed broadcast topology, effective global weights, and wireless bandwidth savings](../figures_en/fig167_danse_compression_broadcast.png)

Figure 167 clarifies both signal flow and communication savings:

- **Panel (a) 3-node compressed broadcast and effective global weight**: Nodes 2 and 3 compress their local microphones to scalars $z_2 = \vec f_2^H\vec x_2$ and $z_3 = \vec f_3^H\vec x_3$; Node 1 fuses $\tilde{\vec x}_1 = [\vec x_1^\top, z_2, z_3]^\top$ with local weights $\vec h_1$, acting globally as $\vec w_{1,\mathrm{eff}} = \mathbf T_1\vec h_1$.
- **Panel (b) Wireless broadcast load**: Centralized raw backhaul $UM_u$ climbs linearly with sensors per node, whereas 1-stream DANSE stays flat at $U = 3$ streams—cutting airtime payload by $87.5\%$ at $M_u = 8$.

Holding broadcast matrices fixed at one bin and window, substituting $\tilde{\vec x}_u = \mathbf T_u^H\vec x$ yields local covariance $\tilde{\mathbf R}_u \in \mathbb{C}^{L_u \times L_u}$, local cross-correlation $\tilde{\vec r}_u \in \mathbb{C}^{L_u \times 1}$, and $L_u$-dimensional local Wiener–Hopf equations:

$$\begin{aligned}
\tilde{\mathbf R}_u&=\mathbb{E}[\tilde{\vec x}_u\tilde{\vec x}_u^H]
=\mathbf T_u^H\mathbf R_{xx}\mathbf T_u,\\
\tilde{\vec r}_u&=\mathbb{E}[\tilde{\vec x}_u d_u^*]
=\mathbf T_u^H\vec r_{xd_u},\\
\tilde{\mathbf R}_u\vec h_u^\star&=\tilde{\vec r}_u.
\end{aligned}\tag{13-8}$$

When is $\tilde{\mathbf R}_u \succ 0$ guaranteed nonsingular? Under $\mathbf R_{xx} \succ 0$, for any nonzero $\vec b \in \mathbb{C}^{L_u}$ with $\vec v = \mathbf T_u\vec b$, $\vec b^H\tilde{\mathbf R}_u\vec b = \vec v^H\mathbf R_{xx}\vec v > 0$ holds if and only if $\mathbf T_u\vec b \ne \vec 0$—that is, **$\mathbf T_u$ must have full column rank**.

Zero broadcasts ($\mathbf F_v = \mathbf 0$), linearly dependent broadcast columns, or choosing $Q > M_v$ make $\mathbf T_u$ rank-deficient and $\tilde{\mathbf R}_u$ singular. Safe detection and fallback are examined in [E13-07](#e13-07).

#### Local Filter Coefficients Versus Effective Global Weights

After solving for $L_u$-dimensional local weight $\vec h_u$, node $u$ outputs $\hat d_u = \vec h_u^H\tilde{\vec x}_u$. Comparing directly with centralized $M$-dimensional $\vec w_u^\star$ substitutes $\tilde{\vec x}_u = \mathbf T_u^H\vec x$:

$$\begin{aligned}
\hat d_u&=\vec h_u^H(\mathbf T_u^H\vec x)
=(\mathbf T_u\vec h_u)^H\vec x,\\
\vec w_{u,\mathrm{eff}}&=\mathbf T_u\vec h_u,
\qquad\vec w_{u,\mathrm{eff}}\in\mathbb{C}^{M\times 1}.
\end{aligned}\tag{13-9}$$

We call $\vec w_{u,\mathrm{eff}} = \mathbf T_u\vec h_u$ node $u$'s **effective global weight** across all $M$ raw microphones.

Watch the conjugation order closely: if remote node $v$ transmits scalar $z_v = \vec f_v^H\vec x_v$ and local node $u$ applies scalar weight $g_{uv}$, that branch contributes $g_{uv}^* z_v = g_{uv}^*(\vec f_v^H\vec x_v) = (\vec f_v g_{uv})^H\vec x_v$. Its effective weight on $\vec x_v$ is therefore the unconjugated product $\vec f_v g_{uv}$, not $\vec f_v g_{uv}^*$.

Normalizing compressed columns internally for conditioning ($\mathbf T'_u = \mathbf T_u\mathbf D$) rescales local coefficients to $\vec h'_u = \mathbf D^{-1}\vec h_u$ while leaving effective global weight $\mathbf T'_u\vec h'_u = \mathbf T_u\vec h_u$ and physical output completely invariant ([E13-02](#e13-02)).

<a name="sec-13-6"></a>

### 13.6 Proving Task-Specific Losslessness of Fixed Compression

#### Squared Error Yields a Directly Verifiable Subspace Criterion

By how much does MSE grow when compressing $M$ channels to $L_u < M$, and when is the excess error **identically zero**? Expanding the squared error around $\vec w_u^\star$ gives a direct criterion.

Write weight discrepancy $\vec e = \mathbf T_u\vec h - \vec w_u^\star$ and substitute $\vec w = \vec w_u^\star + \vec e$ into Eq. (13-3). Expanding every quadratic and linear term and applying centralized optimality $\mathbf R_{xx}\vec w_u^\star = \vec r_{xd_u}$ cancels all linear cross-terms:

$$\begin{aligned}
&J_u(\vec w_u^\star+\vec e)-J_u(\vec w_u^\star)\\
&\quad=\big[\phi_{d_u}-2\operatorname{Re}\big((\vec w_u^\star+\vec e)^H\vec r_{xd_u}\big)\\
&\qquad+(\vec w_u^\star+\vec e)^H\mathbf R_{xx}(\vec w_u^\star+\vec e)\big]\\
&\quad-\big[\phi_{d_u}-2\operatorname{Re}\big((\vec w_u^\star)^H\vec r_{xd_u}\big)\\
&\qquad+(\vec w_u^\star)^H\mathbf R_{xx}\vec w_u^\star\big]\\
&\quad=2\operatorname{Re}\big(\vec e^H\mathbf R_{xx}\vec w_u^\star\big)
-2\operatorname{Re}\big(\vec e^H\vec r_{xd_u}\big)\\
&\qquad+\vec e^H\mathbf R_{xx}\vec e\\
&\quad=\vec e^H\mathbf R_{xx}\vec e\ge 0.
\end{aligned}\tag{13-10}$$

Under $\mathbf R_{xx} \succ 0$, excess MSE $\vec e^H\mathbf R_{xx}\vec e$ vanishes if and only if $\vec e = \vec 0$. Fixed compression $\mathbf T_u$ therefore attains centralized MMSE $J_u^\star$ if and only if some $\vec h \in \mathbb{C}^{L_u \times 1}$ satisfies $\mathbf T_u\vec h = \vec w_u^\star$:

$$\vec w_u^\star\in\operatorname{range}(\mathbf T_u).
\tag{13-11}$$

Geometrically, broadcast compression restricts node $u$ to the $L_u$-dimensional feasible subspace $\operatorname{range}(\mathbf T_u) \subset \mathbb{C}^M$. Whenever each remote block $v$ of $\vec w_u^\star$ lies inside $\operatorname{range}(\mathbf F_v)$, compression incurs zero LMMSE loss.

Conversely, if $\vec w_u^\star \notin \operatorname{range}(\mathbf T_u)$, even an exact nonsingular local solve incurs excess MSE $\vec e^H\mathbf R_{xx}\vec e > 0$. Estimating multiple targets $\mathbf W^\star$ losslessly requires every column of $\mathbf W^\star$ to lie inside $\operatorname{range}(\mathbf T_u)$, setting the minimum broadcast dimension $Q$.

#### Qualify "Lossless" by the Exact Estimation Task

Whenever the literature refers to "lossless compression," keep its exact scope in view: Eq. (13-11) guarantees **zero LMMSE loss for target $d_u$ under fixed second-order statistics**.

It neither reconstructs individual remote raw waveforms from a scalar stream nor stays lossless if a non-collinear talker enters or noise statistics shift. Under non-Gaussian noise or nonlinear neural enhancers, linear projection need not retain higher-order statistics either (under joint Gaussianity, LMMSE coincides with general MMSE). We therefore write "lossless for the specified LMMSE task."

<a name="sec-13-7"></a>

### 13.7 Spatially White Noise Benchmark: Combining Two Remote Microphones into One Stream

#### Centralized Array Versus Local-Only Processing

Let us build a four-microphone rational benchmark carried through the rest of the chapter to verify Eqs. (13-6)–(13-11) by hand. Here "spatially white noise" means $\mathbf R_{nn} = \mathbf I_4$ at the analyzed frequency bin (mutually uncorrelated unit-variance channel noises, without restricting temporal spectra).

**Inputs**: $U = 2$ nodes with $2$ microphones each (Node 1 owns Channels $1, 2$; Node 2 owns Channels $3, 4$; $M = 4$):

$$\vec a=\big[1,\;\tfrac{1}{2},\;2,\;-\tfrac{1}{2}\big]^\top,\qquad
\phi_s=1,\qquad
\mathbf R_{nn}=\mathbf I_4,\qquad
d_1=s\;\;(c_1=1).$$

**Centralized vs. local-only benchmarks**: Global SNR factor is $q = \vec a^\top\mathbf I_4^{-1}\vec a = 1 + 1/4 + 4 + 1/4 = 11/2$, so $1 + \phi_s q = 13/2$. Equation (13-6) yields Node 1's **centralized 4-mic optimum**:

$$\begin{aligned}
\vec w_1^\star&=\frac{2}{13}[1,\;0.5,\;2,\;-0.5]^\top\\
&=\frac{1}{13}[2,\;1,\;4,\;-1]^\top,\\
J_1^\star&=\frac{1}{1+11/2}=\frac{2}{13}\approx 0.154.
\end{aligned}$$

Decomposing $2/13$ physically: target response $(\vec w_1^\star)^\top\vec a = (2 + 1/2 + 8 + 1/2)/13 = 11/13$ produces **target distortion power** $(11/13 - 1)^2 = 4/169$. Passing unit white noise through $\vec w_1^\star$ leaves **residual noise power** $\|\vec w_1^\star\|_2^2 = (4 + 1 + 16 + 1)/169 = 22/169$, summing to $\frac{4+22}{169} = \frac{2}{13}$.

This confirms how MWF intentionally shrinks target amplitude to $11/13$ to suppress noise more strongly than distortionless MVDR.

Using Node 1's local channels $[1, 1/2]^\top$ alone drops SNR to $q_{\mathrm{local}} = 1 + 1/4 = 5/4$, yielding local weight $[4, 2]^\top / 9$ and MSE $J_{\mathrm{local}} = 4/9 \approx 0.444$—nearly $3\times$ worse than centralized $2/13 \approx 0.154$, because remote Mic 3 enjoys target gain $2$.

#### Term-by-Term Verification of the Compressed Local System

Now let Node 2 transmit just **one** linear combination $z_2 = 2x_3 - \frac{1}{2}x_4$ ($\vec f_2 = [2, -1/2]^\top$) instead of raw $x_3, x_4$. Let us verify whether Node 1's 3D input $\tilde{\vec x}_1 = [x_1, x_2, z_2]^\top$ recovers 4-mic centralized performance losslessly.

Write the $4 \times 3$ projection matrix $\mathbf T_1$ from Eq. (13-7):

$$\mathbf T_1=
\begin{bmatrix}
1 & 0 & 0\\
0 & 1 & 0\\
0 & 0 & 2\\
0 & 0 & -\tfrac{1}{2}
\end{bmatrix}.$$

In 3D compressed space, $\tilde{\vec r}_1 = \mathbf T_1^\top\vec a = [1, 1/2, 17/4]^\top$ (since $2\times 2 + (-1/2)^2 = 17/4$).

Compressed noise covariance is $\tilde{\mathbf R}_{nn,1} = \mathbf T_1^\top\mathbf I_4\mathbf T_1 = \operatorname{diag}(1, 1, 17/4)$—note that the broadcast channel's noise variance is $17/4$, not $1$. Adding $\tilde{\vec r}_1\tilde{\vec r}_1^\top$ forms the $3 \times 3$ local covariance $\tilde{\mathbf R}_1$:

$$\begin{aligned}
\tilde{\mathbf R}_1
&=\tilde{\vec r}_1\tilde{\vec r}_1^\top
+\operatorname{diag}\!\big(1,\;1,\;\tfrac{17}{4}\big)\\
&=\begin{bmatrix}
2 & \tfrac{1}{2} & \tfrac{17}{4}\\
\tfrac{1}{2} & \tfrac{5}{4} & \tfrac{17}{8}\\
\tfrac{17}{4} & \tfrac{17}{8} & \tfrac{357}{16}
\end{bmatrix}.
\end{aligned}$$

Solving $\tilde{\mathbf R}_1\vec h_1^\star = [1, 1/2, 17/4]^\top$ yields $\vec h_1^\star = \frac{1}{13}[2, 1, 2]^\top$ (Row 1 check: $\frac{4 + 1/2 + 17/2}{13} = 1$). Lifting back via Eq. (13-9) gives:

$$\begin{aligned}
\vec w_{1,\mathrm{eff}}&=\mathbf T_1\vec h_1^\star
=\frac{1}{13}[2,\;1,\;2\times 2,\;-1]^\top\\
&=\frac{1}{13}[2,\;1,\;4,\;-1]^\top=\vec w_1^\star.
\end{aligned}$$

The centralized 4-mic weight and MSE $2/13$ are recovered exactly. Per Eq. (13-11), Node 2's centralized block $[4, -1]^\top / 13 = \frac{2}{13}[2, -1/2]^\top$ is parallel to $\vec f_2$, and stays parallel when Node 2 targets $d_2 = 2s$ (absolute MSE $8/13$, NMSE $2/13$).

<a name="sec-13-8"></a>

### 13.8 Correlated-Noise Counterexample: Useful Observations Outside the Target Direction

#### Change Only the Noise Covariance, and the Old Broadcast Fails

Section 13.7 easily tempts an intuitive shortcut: "A remote node just beamforms locally toward the talker ($\vec f_2 = \vec a_2 = [2, -1/2]^\top$) and broadcasts that." Keep the talker, power, and node layout identical, and add **cross-node noise correlation** between remote sensors and local Mic 1 (such as HVAC duct noise or table vibration):

$$\mathbf R_{nn}=
\begin{bmatrix}
1 & 0 & \tfrac{1}{5} & \tfrac{4}{5}\\
0 & 1 & 0 & 0\\
\tfrac{1}{5} & 0 & 1 & 0\\
\tfrac{4}{5} & 0 & 0 & 1
\end{bmatrix}.$$

First verify validity: eigenvalues are $1, 1, 1 \pm \sqrt{17}/5$ with $\lambda_{\min} \approx 0.175 > 0$, strictly positive definite. Solving $\mathbf R_{nn}\vec u = \vec a$ gives $\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$ and $q = 61/8$ ($1 + q = 69/8$), yielding the **centralized correlated-noise optimum**:

$$\vec w_1^\star=\frac{1}{69}[25,\;4,\;11,\;-24]^\top,\qquad
J_1^\star=\frac{8}{69}\approx 0.116.$$

Correlated noise actually *lowers* centralized MSE from $2/13 \approx 0.154$ down to $8/69 \approx 0.116$ because the full array uses remote channels to cancel correlated interference inside Mic 1.

What if Node 2 keeps sending the white-noise matched broadcast $z_2 = 2x_3 - \frac{1}{2}x_4$? Cross-correlating its noise with $n_1$ gives $\mathbb{E}[n_1(2n_3 - n_4/2)] = 2\times(1/5) - (1/2)\times(4/5) = 0$.

Node 1 therefore sees the exact same $3 \times 3$ covariance as under white noise, stalls at $[2, 1, 2]^\top / 13$ with MSE $2/13 \approx 0.154$, and loses $2/13 - 8/69 = 34/897 \approx 0.038$ of noise reduction because remote block $[11, -24]^\top / 69$ leaves $\operatorname{span}([2, -1/2]^\top)$, violating Eq. (13-11).

#### Why a Zero-Target Remote Combination Aids Speech Enhancement

What did the old broadcast discard? Inspect the orthogonal remote combination $p_2 = \frac{1}{2}x_3 + 2x_4$ (weight $[1/2, 2]^\top$):

- Its target response is $\frac{1}{2}\times 2 + 2\times(-\frac{1}{2}) = 0$—**target speech cancels completely; listening to $p_2$ reveals pure noise.**
- Yet its cross-correlation with local noise $n_1$ is $(1/2)(1/5) + 2(4/5) = 1.7$—**strongly correlated with the interference corrupting Node 1.**

Back on the conference table, the physics are immediate: Node 1 sits next to the talker while Node 2's Mics 3 and 4 sit right beside the air-conditioning vent. Combination $p_2$ nulls the talker so Mics 3 and 4 act as a dedicated **AC noise probe**, sending Node 1 a clean interference reference to subtract from $x_1$—serving as a **distributed Generalized Sidelobe Canceller (GSC) blocking-matrix reference** ([Chapter 5](05_beamforming.md)). Decomposing optimal remote block $[11, -24]^\top$ onto target-matched and blocking directions makes both roles explicit:

$$\begin{bmatrix}11\\-24\end{bmatrix}
=8\begin{bmatrix}2\\-\tfrac{1}{2}\end{bmatrix}
-10\begin{bmatrix}\tfrac{1}{2}\\2\end{bmatrix}.$$

Sending only the first term severs distributed noise cancellation, so never dismiss a remote node during debugging merely because its broadcast stream sounds speech-free.

Node 2 still needs only **one** stream: sending adapted combination $z'_2 = 11x_3 - 24x_4$ turns Node 1's local cross-correlation into $[1, 1/2, 34]^\top$ and local covariance into:

$$\tilde{\mathbf R}_1=
\begin{bmatrix}
2 & 1/2 & 17\\
1/2 & 5/4 & 17\\
17 & 17 & 1853
\end{bmatrix}.$$

Solving gives $\vec h_1^\star = [25, 4, 1]^\top / 69$, lifting back to centralized $[25, 4, 11, -24]^\top / 69$ and MSE $8/69$ (pre-scaling the broadcast by $1/69$ scales the third receiving coefficient up by $69$, leaving $\vec w_{1,\mathrm{eff}}$ unchanged).

Figure 168 contrasts two distinct broadcast strategies: online adaptive DANSE above uses cross-node noise statistics and therefore needs only $Q = 1$ adapted stream for a single target regardless of how many correlated interferers are present, whereas Figure 168 shows a **fixed subspace projection basis without cross-node noise adaptation**, where broadcast dimension $Q$ must span both target and interferer directions. Real Audio Clinic Group G10 below lets you hear that cooperative gain directly.

![Figure 168: Distributed compression dimension boundary under spatially white noise versus correlated interferers](../figures_en/fig168_distributed_dim_boundary.png)

Two dimension thresholds stand out for fixed projection bases in Figure 168:

- **Panel (a) Uncorrelated white noise**: Single-stream compression ($Q = 1$, green circles) overlays centralized 8-mic MWF (solid blue) identically ($0.00\,\mathrm{dB}$ gap), staying $\approx 3\,\mathrm{dB}$ above local 4-mic MWF.
- **Panel (b) Strong correlated interferers (fixed subspace projection)**: With $K_{\mathrm{int}} = 2$ correlated interferers and no cross-node noise adaptation, broadcasting $Q = 1$ or $Q = 2$ streams plateaus at $5.0\,\mathrm{dB}$; expanding to $Q = 1 + K_{\mathrm{int}} = 3$ spans the target plus both interferer subspaces and restores centralized optimality at $10.9\,\mathrm{dB}$, matching $Q = 4$ raw backhaul. Under online adaptive DANSE, $Q = 1$ stream still suffices to reach the same optimum.

**Real Distributed Enhancement Audio Clinic (Group G10, 16 kHz / 3.6 s, shared export gain)**: Real Mandarin female speech buried under real mechanical/fan noise and 8-channel room noise across 3 nodes—compare raw Node 1 against local 2-mic MWF and 3-node DANSE single-stream cooperation:

| Clinic Clip (Click to Listen) | Processing Mode | Measured Output SNR | What to Listen For |
|---|---|---:|---|
| 1. [Node-1 Single-Mic Raw](../assets/real_audio_clinic/audio/g10_node1_raw.wav) | Raw Node-1 single microphone | **$-5.76\,\mathrm{dB}$** | Node 1 sits beside a strong mechanical/fan noise source, burying the female speaker |
| 2. [Local 2-Mic Node Only (MWF)](../assets/real_audio_clinic/audio/g10_local_node_only.wav) | Local 2-mic MWF only | **$+19.98\,\mathrm{dB}$** | $+25.74\,\mathrm{dB}$ over raw mic, yet limited local DOFs leave clear mechanical rumble |
| 3. [3-Node DANSE Cooperative MWF](../assets/real_audio_clinic/audio/g10_danse_coop.wav) | 1 compressed stream per remote node | **$+29.25\,\mathrm{dB}$** | **$+9.27\,\mathrm{dB}$** above local 2-mic ($+35.01\,\mathrm{dB}$ over raw), canceling correlated fan noise cleanly |

How Node 2 discovers $[11, -24]^\top$ automatically leads directly to DANSE.

<a name="sec-13-9"></a>

### 13.9 Sequential DANSE: Updating Local Estimation and Outbound Broadcast Together

#### Single-Stream Broadcast State and One Sequential Update

How can nodes seeing only local sensors and peer broadcasts iteratively steer onto the optimal subspace? Bertrand and Moonen's Sequential DANSE provides a clean round-robin scheme.

For a single target and scalar broadcast ($Q = 1$), partition node $u$'s $L_u = M_u + (U - 1)$ local weight into local sensor block $\vec f_u \in \mathbb{C}^{M_u \times 1}$ and peer-broadcast receiving block $\vec g_u \in \mathbb{C}^{(U-1) \times 1}$. Distinguish outbound broadcast $z_u$ strictly from local enhanced output $\hat d_u$:

$$\begin{aligned}
z_u&=\vec f_u^H\vec x_u,\\
\hat d_u&=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}.
\end{aligned}\tag{13-12}$$

Two questions immediately arise at Eq. (13-12): **Why does reusing local block $\vec f_u$ as node $u$'s outbound broadcast help peers? And why not broadcast the cleaner full output $\hat d_u$ instead?**

Section 13.4's rank-one factorization answers the first: all centralized optimal weights share global direction $\mathbf R_{nn}^{-1}\vec a$ up to scalar factors. When active node $u$ solves Eq. (13-8) given fixed $\vec z_{-u}$, $\vec f_u^H\vec x_u$ extracts **the best current combination of node $u$'s raw sensors $\vec x_u$**—precisely the local slice peers lack, since they already receive everyone else's broadcasts directly.

Broadcasting full $\hat d_u$ (which includes $\vec g_u^H\vec z_{-u}$) works like placing two speakerphones face to face: audio coming out of one speaker feeds straight back into the other mic in a runaway echo loop. Recirculating peer components creates closed-loop coupling that breaks DANSE's loop-free projection geometry ([Bertrand & Moonen 2010, Part I §III-A Eqs. (6)–(14)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)).

Round-robin updating activates one token-holding node $u$ per step ($1 \to 2 \to \cdots \to U \to 1 \to \cdots$): holding peer broadcasts fixed, node $u$ solves Eq. (13-8) for $[\vec f_u^\top, \vec g_u^\top]^\top$, updates its outbound broadcast to $\vec f_u$, and passes the token.

Keep offline population analysis distinct from streaming hardware: offline analysis recomputes $\mathbf T_u^H\mathbf R_{xx}\mathbf T_u$ instantaneously, whereas streaming nodes cannot recall past transmitted frames and must accumulate new frames or transform statistics (§13.13).

#### Exact Hand Calculation of Three Round-Robin Updates

On §13.7's 4-mic white-noise model ($\vec a = [1, 1/2, 2, -1/2]^\top, \phi_s = 1, \mathbf R_{nn} = \mathbf I_4$) with $d_1 = s$ and $d_2 = 2s$, trace three $3 \times 3$ updates ($1 \to 2 \to 1$):

**Initialization**: Both nodes broadcast their first microphone: $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$ ($z_1 = x_1, z_2 = x_3$).

1. **Update 1 (Node 1 active)**: Input $\tilde{\vec x}_1 = [x_1, x_2, x_3]^\top$ has target vector $\tilde{\vec a}_1 = [1, 1/2, 2]^\top$, noise covariance $\tilde{\mathbf R}_{nn,1} = \mathbf I_3$, and $q_1 = 1 + 1/4 + 4 = 21/4$ ($1 + q_1 = 25/4$). Equation (13-6) gives $\vec h_1^{(1)} = [\vec f_1^\top, g_1]^\top = [4, 2, 8]^\top / 25$. Node 1 sets $\vec f_1^{(1)} = [4, 2]^\top / 25$, giving effective global weight $[4, 2, 8, 0]^\top / 25$ and dropping MSE from $4/9 \approx 0.444$ to $4/25 = 0.160$.

2. **Update 2 (Node 2 active)**: Input $\tilde{\vec x}_2 = [x_3, x_4, z_1]^\top$ ($z_1 = \frac{4}{25}x_1 + \frac{2}{25}x_2$) targets $d_2 = 2s$ ($c_2 = 2$). Write Node 2's $4 \times 3$ projection matrix $\mathbf T_2^{(1)}$ explicitly, passing local sensors $x_3, x_4$ in Columns 1–2 and Node 1's broadcast $\vec f_1^{(1)}$ in Column 3:

    $$\mathbf T_2^{(1)}=
    \begin{bmatrix}
    0 & 0 & 4/25\\
    0 & 0 & 2/25\\
    1 & 0 & 0\\
    0 & 1 & 0
    \end{bmatrix}.$$

    Evaluating the compressed target response, noise covariance, and local SNR factor step by step gives:

    $$\begin{aligned}
    \tilde{\vec a}_2&=(\mathbf T_2^{(1)})^\top\vec a
    =\big[2,\;-\tfrac{1}{2},\;\tfrac{1}{5}\big]^\top,\\
    \tilde{\mathbf R}_{nn,2}&=(\mathbf T_2^{(1)})^\top\mathbf I_4\mathbf T_2^{(1)}
    =\operatorname{diag}\!\big(1,\;1,\;\tfrac{4}{125}\big),\\
    \tilde{\mathbf R}_{nn,2}^{-1}\tilde{\vec a}_2
    &=\big[2,\;-\tfrac{1}{2},\;\tfrac{25}{4}\big]^\top,\\
    q_2&=\tilde{\vec a}_2^\top\tilde{\mathbf R}_{nn,2}^{-1}\tilde{\vec a}_2
    =4+\tfrac{1}{4}+\tfrac{5}{4}=\tfrac{11}{2}.
    \end{aligned}$$

    With $1 + q_2 = 13/2$ and $c_2^* = 2$, Eq. (13-6) yields $\vec h_2^{(2)} = \frac{2}{13/2}[2, -1/2, 25/4]^\top = [8, -2, 25]^\top / 13$. Lifting via $\mathbf T_2^{(1)}$ produces $[4, 2, 8, -2]^\top / 13$—**at Step 2, Node 2 reaches exact 4-mic centralized optimality** (MSE $8/13$, NMSE $2/13$) and sets $\vec f_2^{(2)} = [8, -2]^\top / 13$.

3. **Update 3 (Node 1 active)**: Receiving $z_2 = \frac{8}{13}x_3 - \frac{2}{13}x_4$, Node 1's projection $\mathbf T_1^{(2)}$ carries local $\mathbf I_2$ in Columns 1–2 and $[8/13, -2/13]^\top$ in Rows 3–4 of Column 3. The exact intermediates are $\tilde{\vec a}_1 = [1, 1/2, 17/13]^\top$, $\tilde{\mathbf R}_{nn,1} = \operatorname{diag}(1, 1, 68/169)$, $\tilde{\mathbf R}_{nn,1}^{-1}\tilde{\vec a}_1 = [1, 1/2, 13/4]^\top$, and $q_1 = 5/4 + 17/4 = 11/2$. Applying Eq. (13-6) ($c_1 = 1, 1 + q_1 = 13/2$) gives $\vec h_1^{(3)} = [2/13, 1/13, 1/2]^\top$, lifting remote $\frac{1}{2}[8, -2]^\top / 13 = [4, -1]^\top / 13$ to $[2, 1, 4, -1]^\top / 13$—**Node 1 also locks onto centralized optimality with MSE $2/13 \approx 0.154$.**

#### Stale Receiving Weights Temporarily Inflate Error

A subtle real-time effect hides inside those three steps: **right after Step 2 switches Node 2 to $\vec f_2^{(2)} = [8, -2]^\top / 13$ and before Step 3 re-solves Node 1, what happens to Node 1's live output?**

During that interval, Node 1 still multiplies the new stream $\frac{8x_3 - 2x_4}{13}$ by Step 1's old scalar $g_1^{(1)} = 8/25$, forming transient effective global weight:

$$\begin{aligned}
\vec w_{1,\mathrm{stale}}
&=\big[\tfrac{4}{25},\;\tfrac{2}{25},\;
\tfrac{8}{25}\cdot\tfrac{8}{13},\;
-\tfrac{8}{25}\cdot\tfrac{2}{13}\big]^\top\\
&=\frac{1}{325}[52,\;26,\;64,\;-16]^\top.
\end{aligned}$$

Substituting into Eq. (13-3): target gain drops to $\frac{201}{325}$ (distortion $(1 - 201/325)^2 = \frac{15376}{105625}$) plus residual noise $\frac{7732}{105625}$. Live MSE rebounds to $\frac{23108}{105625} \approx 0.219 > 0.160$ until Step 3 updates $g_1$ to $1/2$.

Monotonic descent in DANSE proofs applies to a **shared surrogate objective** at consistent states, not necessarily to every non-updating peer's live audio immediately after a broadcast switch. Honest evaluation recombines each node's cached receiving weights against the currently active peer broadcasts at every step.

![Figure 65: Distortion-plus-noise MSE decomposition across centralized, local-only, and compressed broadcast directions](../figures_en/fig65_distributed_compression.png)

Figure 65 compares six fixed weight schemes under §13.7 white noise and §13.8 correlated noise. Stacked orange and hatched blue bars show analytical target distortion and residual noise, while white diamonds mark actual 16-bit PCM WAV integer error ratios over $28800$ steady samples (labeled to three significant digits):

- **Panel (a) Spatially uncorrelated noise**: Local 2-mic processing incurs high distortion ($16/81 \approx 0.198$) and noise ($20/81 \approx 0.247$) for NMSE $4/9 \approx 0.444$; 4-mic centralized processing drops NMSE to $2/13 \approx 0.154$ ($4/169$ distortion + $22/169$ noise), matched identically by scalar broadcast $2x_3 - \frac{1}{2}x_4$ per Eq. (13-11).
- **Panel (b) Correlated noise**: Centralized processing exploits inter-node correlation down to $8/69 \approx 0.116$; keeping the stale white-noise broadcast forfeits the blocking reference and stalls at $2/13 \approx 0.154$, while adapted broadcast $11x_3 - 24x_4$ restores $8/69 \approx 0.116$ losslessly, with white PCM diamonds matching analytical bar tops throughout.

<a name="sec-13-10"></a>

### 13.10 Convergence Guarantees Across Sequential, Simultaneous, Relaxed, and Asynchronous Updates

#### Sequential Convergence Under Exact Stationary Statistics [★★★ Specialized]

While §13.9 converged in three steps under white noise, cross-node noise correlation in §13.8 requires alternating rounds. Bertrand and Moonen proved global convergence of sequential updates ([Bertrand & Moonen 2010, Part I §III-B Theorem III.1 & §IV-B Theorem IV.1](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)); let us trace the complete block-matrix proof in the single-source scalar-broadcast setting ($Q = S = 1$).

Why can nodes optimizing independently inside low-dimensional compressed subspaces converge together to the centralized full-array optimum? After factoring out each node's scalar scale $c_u$, every node takes turns minimizing the **same** strictly convex quadratic bowl $J_s(\tilde{\vec w})$. Because the previous global iterate already sits inside the active node's subspace $\operatorname{range}(\mathbf T_u^{(i)})$ while local block $\mathbf I_{M_u}$ leaves all local degrees of freedom untouched, round-robin updates behave like relay block-coordinate descent straight to the unique global minimum.

Working under exact stationary statistics with $\mathbf R_{xx} \succ 0$ (without requiring full-rank source steering), node targets $d_u = c_u s$ ($c_u \ne 0$), §13.3's strictly convex quadratic cost Eq. (13-3), and §13.5's block-sparse projection $\mathbf T_u$ and effective weight Eq. (13-9), define the dry-source cross-correlation $\vec r_{xs} = \mathbb{E}[\vec x s^*] = \phi_s\vec a$ and common centralized surrogate cost $J_s(\tilde{\vec w}) = \mathbb{E}[|s - \tilde{\vec w}^H\vec x|^2]$. The block-matrix fixed-point proof unfolds in three steps:

1. **Step 1: Common global surrogate $J_s$.** For any local weight $\vec h_u = [\vec f_u^\top, \vec g_u^\top]^\top$ at node $u$, factor out $c_u \ne 0$ and define rescaled local weight $\tilde{\vec h}_u = \vec h_u / c_u^*$, so $(\mathbf T_u\tilde{\vec h}_u)^H = \frac{1}{c_u}(\mathbf T_u\vec h_u)^H$:

    $$\begin{aligned}
    J_u(\mathbf T_u\vec h_u)
    &=\mathbb{E}\big[|c_u s-(\mathbf T_u\vec h_u)^H\vec x|^2\big]\\
    &=|c_u|^2\,\mathbb{E}\big[|s-(\mathbf T_u\tilde{\vec h}_u)^H\vec x|^2\big]\\
    &=|c_u|^2\,J_s(\mathbf T_u\tilde{\vec h}_u).
    \end{aligned}$$

    Because $|c_u|^2 > 0$ does not depend on $\vec h_u$, solving node $u$'s local normal equations Eq. (13-8) minimizes the exact same centralized cost $J_s(\tilde{\vec w})$ restricted to $\operatorname{range}(\mathbf T_u^{(i)})$ (spanned by $[\vec x_u^\top, (\vec z_{-u}^{(i)})^\top]^\top$).

2. **Step 2: Subspace inclusion and monotonicity.** Let $\tilde{\vec w}^{(i)}$ be the rescaled global iterate produced by the previously active node $p$, after node $p$ publishes its new local block $\vec f_p^{(i)} = c_p^*\tilde{\vec w}_p^{(i)}$ as its live broadcast. Then every node block $v = 1, \ldots, U$ of $\tilde{\vec w}^{(i)}$ is a scalar multiple $\tilde{\vec w}_v^{(i)} = \beta_v^{(i)}\vec f_v^{(i)}$: for $v = p$, $\beta_p^{(i)} = 1 / c_p^*$; for each peer $v \ne p$, node $p$'s previous solve scaled $\vec f_v^{(i)}$ by its receiving weight, so $\beta_v^{(i)} = g_{pv}^{(i)} / c_p^*$.

    Now pass the token to node $u$, whose projection $\mathbf T_u^{(i)}$ holds $\mathbf I_{M_u}$ in block $u$ and $\vec f_v^{(i)}$ in each peer block $v \ne u$. Forming candidate local weight $\bar{\vec h}_u$ with local block $\tilde{\vec w}_u^{(i)}$ and broadcast combiners $\{\beta_v^{(i)}\}_{v\ne u}$ yields:

    $$\begin{aligned}
    \big[\mathbf T_u^{(i)}\bar{\vec h}_u\big]_u
    &=\mathbf I_{M_u}\tilde{\vec w}_u^{(i)}=\tilde{\vec w}_u^{(i)},\\
    \big[\mathbf T_u^{(i)}\bar{\vec h}_u\big]_v
    &=\beta_v^{(i)}\vec f_v^{(i)}=\tilde{\vec w}_v^{(i)}
      \quad(v\ne u),\\
    \Longrightarrow\quad
    \tilde{\vec w}^{(i)}
    &=\mathbf T_u^{(i)}\bar{\vec h}_u
      \in\operatorname{range}\big(\mathbf T_u^{(i)}\big).
    \end{aligned}$$

    Because $\tilde{\vec w}^{(i)}$ already lies inside node $u$'s feasible span, minimizing $J_s$ over $\operatorname{range}(\mathbf T_u^{(i)})$ guarantees $J_s(\tilde{\vec w}^{(i+1)}) \le J_s(\tilde{\vec w}^{(i)})$, and publishing $\vec f_u^{(i+1)} = c_u^*\tilde{\vec w}_u^{(i+1)}$ preserves the invariant for the next node. Geometrically, $U$ hikers stand on a smooth convex bowl and take turns sliding straight to the lowest point along the coordinate slice they control, handing off their position so the relay glides to the unique bottom.

    Because $\tilde{\vec w}^{(i+1)}$ minimizes quadratic $J_s$ over a subspace containing $\tilde{\vec w}^{(i)}$, the step $\Delta\tilde{\vec w}^{(i)} = \tilde{\vec w}^{(i+1)} - \tilde{\vec w}^{(i)}$ is orthogonal to the first-order optimality gradient. By the same quadratic expansion as Eq. (13-10) and strong convexity under $\mathbf R_{xx} \succ 0$:

    $$J_s(\tilde{\vec w}^{(i)})-J_s(\tilde{\vec w}^{(i+1)})
    =(\Delta\tilde{\vec w}^{(i)})^H\mathbf R_{xx}\Delta\tilde{\vec w}^{(i)}
    \ge\lambda_{\min}(\mathbf R_{xx})\,\|\Delta\tilde{\vec w}^{(i)}\|_2^2.$$

    Since $\{J_s(\tilde{\vec w}^{(i)})\}$ decreases monotonically and stays bounded below by $J_s^\star \ge 0$, the left-hand gap tends to zero; with $\lambda_{\min}(\mathbf R_{xx}) > 0$, this forces consecutive steps $\|\tilde{\vec w}^{(i+1)} - \tilde{\vec w}^{(i)}\|_2 \to 0$.

3. **Step 3: Fixed-point optimality via block stacking.** At a stationary fixed point $\tilde{\vec w}^\circ$ with nonzero broadcasts $\{\vec f_v^\circ\}$, activating any node $u$ satisfies $(\mathbf T_u^\circ)^H\mathbf R_{xx}\tilde{\vec w}^\circ = (\mathbf T_u^\circ)^H\vec r_{xs}$. Write the global residual as $\vec\rho^\circ = \mathbf R_{xx}\tilde{\vec w}^\circ - \vec r_{xs} = [(\vec\rho_1^\circ)^\top, \ldots, (\vec\rho_U^\circ)^\top]^\top$.

    Because the first $M_u$ rows of $(\mathbf T_u^\circ)^H$ place $\mathbf I_{M_u}$ in block $u$ and zero elsewhere, extracting those first $M_u$ rows from $(\mathbf T_u^\circ)^H\vec\rho^\circ = \vec 0$ directly isolates block $u$ of the global residual:

    $$\begin{aligned}
    (\mathbf T_u^\circ)^H\vec\rho^\circ
    &=\begin{bmatrix}
      \mathbf I_{M_u}\vec\rho_u^\circ\\
      \big\{(\vec f_v^\circ)^H\vec\rho_v^\circ\big\}_{v\ne u}
    \end{bmatrix}
    =\vec 0\\
    \Longrightarrow\quad
    \vec\rho_u^\circ
    &=\big[\mathbf R_{xx}\tilde{\vec w}^\circ-\vec r_{xs}\big]_u
    =\vec 0,\qquad u=1,\ldots,U.
    \end{aligned}$$

    Stacking $\vec\rho_u^\circ = \vec 0$ over $u = 1, \ldots, U$ directly forms the full $M$-dimensional centralized normal equation $\mathbf R_{xx}\tilde{\vec w}^\circ = \vec r_{xs}$, uniquely fixing $\vec w_u^\star = c_u^*\tilde{\vec w}^\circ = \mathbf R_{xx}^{-1}\vec r_{xd_u}$.

Section 13.9's white-noise trace checks all three steps numerically: local-only $J_s = 4/9 \approx 0.444$; Step 1 yields $\tilde{\vec w}^{(1)} = [4, 2, 8, 0]^\top / 25$ ($J_s = 4/25 = 0.160$) with $\mathbf T_2^{(1)}[8/25, 0, 1]^\top = \tilde{\vec w}^{(1)}$. Step 2 yields $\tilde{\vec w}^{(2)} = [2, 1, 4, -1]^\top / 13$ ($J_s = 2/13 \approx 0.154$) with $\mathbf T_1^{(2)}[2/13, 1/13, 1/2]^\top = \tilde{\vec w}^{(2)}$ and $\mathbf R_{xx}\tilde{\vec w}^{(2)} - \vec r_{xs} = \vec 0$.

For $S > 1$ simultaneous sources (§13.11), the same three matrix steps hold whenever every node target is an invertible linear transform of the $S$-dimensional source vector and $Q = S$. Failure boundaries are clear: a collapsed zero broadcast (or singular combiner $\mathbf G_{uv}$) makes $\tilde{\mathbf R}_u$ rank-deficient and risks a measure-zero saddle point; setting $Q < S$ starves the subspace; and the theorem assumes exact stationary statistics rather than fixed beams.

#### Simultaneous Updates Change Peer Inputs Underneath Each Solve

Because round-robin activates one node at a time, can all $U$ nodes solve local normal equations in parallel from iteration $i$'s broadcasts and switch together (**Simultaneous DANSE**)?

Watch the coupling hazard: Node 1 solves assuming Node 2 keeps sending $\vec f_2^i$, while Node 2 simultaneously solves assuming Node 1 keeps sending $\vec f_1^i$. The instant both switch together, the peer streams assumed by both solves disappear—like two pedestrians stepping toward the same side of a hallway at once.

Block-wise local optimality therefore does not automatically guarantee descent of a simultaneous step. On a $3 \times 3$ SPD coupled matrix (diagonal $1$, off-diagonals $0.9$), unrelaxed Jacobi simultaneous replacement ($\alpha = 1$) amplifies error by $-1.8$ per step and diverges wildly ($1 \to -0.8 \to 2.44 \to -3.392 \to \cdots$), whereas damping to $\alpha = 1/2 < 5/7$ converges smoothly ([E13-14](#e13-14)).

To damp simultaneous oscillations, implementations often blend old and newly solved local broadcasts using step size $0 < \alpha_i \le 1$ (simplified relaxation):

$$\begin{aligned}
\vec f_u^{i+1}
&=(1-\alpha_i)\vec f_u^i+\alpha_i\vec f_{u,\mathrm{new}}.
\end{aligned}\tag{13-13}$$

Any interface using Eq. (13-13) must state whether receiving weights $\vec g_u$ are relaxed in lockstep and which weights synthesize live audio. Although $\alpha_i = 1$ and $\alpha_i = 0.5$ both converge on our well-conditioned 4-mic benchmark, constant $\alpha_i < 1$ alone does not guarantee global convergence on arbitrary ill-conditioned matrices.

Figure 169 contrasts convergence behavior and stability rules across Sequential, Simultaneous, basis-aligned Relaxed ($rS$-DANSE$^+$), and Asynchronous ($rA$-DANSE$^+$) protocols.

![Figure 169: Excess MSE convergence trajectories and stability rules across four DANSE update protocols](../figures_en/fig169_danse_update_convergence.png)

Two visual takeaways anchor Figure 169:

- **Panel (a) Convergence trajectories**: Sequential round-robin (solid blue) descends monotonically to the centralized optimum; unrelaxed Simultaneous updates (dashed red, $\alpha = 1$) overshoot and diverge under strong coupling; basis-aligned $rS$-DANSE$^+$ (dash-dot green) and $rA$-DANSE$^+$ (dotted orange) converge reliably.
- **Panel (b) Protocol summary cards**: Each card lists concurrency, oscillation risk, basis-alignment steps, and sample-clock assumptions to guide protocol selection.

#### Provably Convergent Relaxed DANSE Adds a Basis-Alignment Subproblem [★★ Advanced]

Why does naive averaging in Eq. (13-13) lack a general convergence proof? A one-line scalar check reveals the flaw: suppose an old broadcast carries a flipped sign $z^{\mathrm{old}} = -s$ while the new solution gives $z^{\mathrm{new}} = +s$. Both span the exact same 1D subspace, yet $50/50$ averaging yields $\frac{1}{2}(-s + s) = 0$, erasing the signal; applying alignment scalar $G_{uu} = -1$ flips the old sign back to $+s$ before blending.

> **Multi-Source Matrix Notation Preview ($Q$-Stream Broadcast, Bridging to §13.11)**
> - **Local filter and compressor matrices**: Full-mesh DANSE uses bold $\mathbf F_u \in \mathbb{C}^{M_u \times Q}$ uniformly across §§13.5–13.10 for node $u$'s local compressor (reducing to $\vec f_u$ for $Q = 1$; often written $\mathbf W_{uu}$); §13.11 reserves $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1} \in \mathbb{C}^{M_u \times Q}$ exclusively for tree-normalized TI-DANSE transmission.
> - **$Q$-stream compressed broadcast**: Full-mesh node $u$ maps local sensors $\vec x_u$ (denoted $\vec y_u$ in some papers) to $\vec z_u = \mathbf F_u^H\vec x_u \in \mathbb{C}^{Q \times 1}$, stacked network-wide at iteration $i$ as $\vec z^i = [(\vec z_1^i)^\top, \ldots, (\vec z_U^i)^\top]^\top \in \mathbb{C}^{UQ \times 1}$.
> - **Multi-channel target and combiners**: Node $u$ recovers $Q$-dimensional target $\vec d_u \in \mathbb{C}^{Q \times 1}$ (associated with target matrix $\mathbf D$ or §13.11's $\mathbf B_u$, reducing to scalar $d_u$ for $Q = 1$), and downstream node $v$ combines $\vec z_u$ via $\mathbf G_{v,u} \in \mathbb{C}^{Q \times Q}$.

Next we establish $Q$-stream basis invariance and see how Bertrand and Moonen's basis-aligned **$rS$-DANSE$^+$** ([Part II §IV-B Eqs. (22)–(28) & Theorem IV.1](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)) eliminates destructive cancellation during relaxation.

Geometrically, what a $Q$-channel linear broadcast shares with the network is not a fixed coordinate tuple, but the $Q$-dimensional **subspace** spanned by its columns. Any invertible remixing of those $Q$ streams at the transmitter can be undone effortlessly at every receiver—which is why blending old and new compressors without first aligning their coordinate gauge risks cancellation.

Under §13.5's effective global weight rule—where node $u$ broadcasts $\vec z_u = \mathbf F_u^H\vec x_u$ and downstream node $v$ forms $\mathbf G_{v,u}^H\vec z_u = (\mathbf F_u\mathbf G_{v,u})^H\vec x_u$—we can verify **broadcast basis invariance** directly. Multiply node $u$'s compressor $\mathbf F_u \in \mathbb{C}^{M_u \times Q}$ on the right by any invertible $\mathbf Q_u \in \mathbb{C}^{Q \times Q}$ to form $\tilde{\mathbf F}_u = \mathbf F_u\mathbf Q_u$, and set downstream combiner $\tilde{\mathbf G}_{v,u} = \mathbf Q_u^{-1}\mathbf G_{v,u}$ so its linear operator $\tilde{\mathbf G}_{v,u}^H = \mathbf G_{v,u}^H\mathbf Q_u^{-H}$ absorbs $\mathbf Q_u^{-H}$ on the right:

$$\begin{aligned}
\tilde{\vec z}_u
&=\tilde{\mathbf F}_u^H\vec x_u
 =(\mathbf F_u\mathbf Q_u)^H\vec x_u
 =\mathbf Q_u^H\vec z_u,\\
\tilde{\mathbf G}_{v,u}^H\tilde{\vec z}_u
&=\big(\mathbf G_{v,u}^H\mathbf Q_u^{-H}\big)\big(\mathbf Q_u^H\vec z_u\big)
 =\mathbf G_{v,u}^H\vec z_u.
\end{aligned}$$

Hence $\operatorname{range}(\tilde{\mathbf F}_u) = \operatorname{range}(\mathbf F_u)$ is strictly unchanged: absorbing $\mathbf Q_u^{-H}$ into $\mathbf G_{v,u}^H$ preserves both effective global block $\tilde{\mathbf F}_u\tilde{\mathbf G}_{v,u} = \mathbf F_u\mathbf G_{v,u}$ and every peer's enhanced output identically.

To align the old compressor $\mathbf F_u^i$ with the target coordinates of the new local solution $\mathcal F_u(\{\mathbf F_v^i\})$ before relaxed mixing, $rS$-DANSE$^+$ has node $u$ solve a $UQ$-dimensional auxiliary LMMSE problem using only broadcast streams. If $\mathbf R_{xx}\succ 0$ and every $\mathbf F_v^i$ has full column rank in this round, the broadcast covariance $\mathbf R_{zz,i}$ is invertible.

$$\begin{aligned}
\hat{\mathbf G}_u^{i+1}
&=\arg\min_{\mathbf G\in\mathbb{C}^{UQ\times Q}}
\mathbb{E}\bigl[\|\vec d_u-\mathbf G^H\vec z^i\|_2^2\bigr]\\
&=\mathbf R_{zz,i}^{-1}\mathbf R_{z d_u,i}.
\end{aligned}$$

The rank condition follows from the same argument as the local covariance condition in [§13.5](#sec-13-5). Here the auxiliary problem uses compressed inputs from every node, including its own. If one node uses the same nonzero weights in two compressor columns, the two broadcasts are identical and $\mathbf R_{zz,i}$ is singular even when the raw observation covariance is the identity. See [E13-07](#e13-07) for rank-deficiency checks.

Node $u$ extracts the $Q \times Q$ self-block $\mathbf G_{uu}^{i+1}$ acting on its own old stream $\vec z_u^i$. Intuitively, $\mathbf G_{uu}^{i+1}$ is the optimal rotation and scaling node $u$ would apply to its own old broadcast if reconstructing $\vec d_u$ solely from network broadcasts $\vec z^i$. Right-multiplying $\mathbf F_u^i$ by $\mathbf G_{uu}^{i+1}$ aligns the old compressor to the exact target gauge of the new solution $\mathcal F_u(\{\mathbf F_v^i\})$, preventing sign or rotation cancellation when blending with step size $\alpha_i$:

$$\begin{aligned}
\mathbf F_u^{i+1}
&=(1-\alpha_i)\mathbf F_u^i\mathbf G_{uu}^{i+1}
+\alpha_i\mathcal F_u(\{\mathbf F_v^i\}).
\end{aligned}\tag{13-14}$$

Theorem IV.1 of Bertrand and Moonen gives a convergence result for the simultaneous, basis-aligned $rS$-DANSE$^+$ update. It assumes $\mathbf R_{xx}\succ 0$, exact statistics, and $Q=S$. Each node's target is an invertible transform $\vec d_u = \mathbf B_u\vec s$ of the same $S$-dimensional latent source vector (see [§13.11](#sec-13-11)), and the deterministic step sizes satisfy the three conditions below. This chapter writes the updates using matrix inverses, so applying the result also requires that the auxiliary and local solves stay defined at every iteration.

$$\begin{gathered}
\alpha_i\in(0,1],\\
\lim_{i\to\infty}\alpha_i=0,\\
\sum_{i=0}^{\infty}\alpha_i=\infty,
\end{gathered}\tag{13-15}$$

The step sizes shrink so that late simultaneous updates perturb one another less. Their sum diverges, so the sequence has no fixed total step budget. The deterministic result uses the above conditions without a square-summability requirement. The simplified update without the extra basis-alignment solve has simulation evidence in the original paper (§IV-C).

A minimal counterexample on §13.7's white-noise model ($Q = 1, d_1 = s$) shows why alignment matters: suppose Node 1 holds sign-flipped broadcast $\vec f_1^i = -[2, 1]^\top / 13$ ($\mathbf Q_1 = -1$), Node 2 holds $\vec f_2^i = [4, -1]^\top / 13$, and Node 1's new solve is $\mathcal F_1 = +[2, 1]^\top / 13$. Naive Eq. (13-13) at $\alpha_i = 0.5$ averages $\frac{1}{2}(-[2, 1]^\top/13) + \frac{1}{2}([2, 1]^\top/13) = \vec 0$, collapsing the broadcast to zero.

Under $rS$-DANSE$^+$, solving $\mathbf R_{zz,i}\hat{\mathbf G}_1^{i+1} = \vec r_{zd_1,i}$ yields $\hat{\mathbf G}_1^{i+1} = [-1, 1]^\top$, so self-block $G_{11}^{i+1} = -1$ restores $\vec f_1^i G_{11}^{i+1} = +[2, 1]^\top / 13$ and Eq. (13-14) preserves $+[2, 1]^\top / 13$ with zero cancellation.

The constant step $0.5$ and the geometric step $2^{-i-1}$ violate the vanishing-step and cumulative-step conditions in Eq. (13-15), respectively (see [E13-15](#e13-15)). Even with valid step sizes, check the broadcast rank after each update.

Let two nodes observe $(x_{11},x_{12})$ and $x_2$, respectively, with zero-mean, mutually uncorrelated, unit-variance observations. Both estimate $s=x_{11}+\eta$, where $\eta$ is independent zero-mean, unit-variance noise. The initial broadcasts are $x_{11}$ and $x_2$, so $\mathbf R_{zz,0}=\mathbf I_2$. Node 2's alignment coefficient and new local weight are both zero, while node 1 keeps broadcasting $x_{11}$. Thus $\mathbf R_{zz,1}=\operatorname{diag}(1,0)$ and the next auxiliary inverse does not exist.

If an alignment sub-block is singular, check the rank of the broadcast after blending with the new local solution. See [E13-07](#e13-07) for dropping a zero broadcast and falling back safely.

To match the original papers' symbols, their $J, K, Q$ correspond to our $U, Q, S$, so their $K = Q$ is our $Q = S$.

#### Asynchronous Parameter Updates Still Require Synchronous Sample Clocks [★★★ Specialized]

The $rA$-DANSE$^+$ algorithm allows nodes to update their filter parameters at different instants. [Theorem IV.2 in the original paper](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf) uses the same covariance and global step-size conditions. Eq. (33) requires infinitely many updates at each node, and footnote 8 requires the audio samples to remain synchronized. The following example shows a gap in the convergence claim when Eq. (35) uses global step sizes and the updates can be arbitrarily sparse.

Let node 1 observe $x_{11},x_{12}$ and node 2 observe $x_2$. The three observations are zero-mean and uncorrelated with unit variance. Both nodes estimate $s=x_{11}+x_2+\eta$, where $\eta$ is independent, zero-mean, unit-variance noise. Each node broadcasts one stream. Node 2 updates every iteration and always broadcasts $x_2$. Node 1 starts with weights $[1,1]^\top$ and updates only at $i=2^m$ for $m=0,1,\ldots$. The global step size $\alpha_i=1/(i+1)$ satisfies Eq. (13-15), but node 1's actual steps sum to a finite value because $1/(2^m+1)<2^{-m}$.

Node 1's new solution assigns $[1,0]^\top$ to its local observations. Writing the old broadcast weight as $[1,r]^\top$ ($r>0$), its stream $z_1 = x_{11} + r x_{12}$ has variance $1+r^2$, cross-correlation $1$ with $s$, and zero correlation with Node 2's $z_2 = x_2$. The auxiliary solve therefore gives self-alignment scalar $G_{11} = 1/(1+r^2)$, aligning the old weight to $[1,r]^\top/(1+r^2)$ before blending with $[1,0]^\top$ via Eq. (13-14):

$$\begin{aligned}
\vec f_1^{\mathrm{next}}
&=(1-\alpha_i)\frac{1}{1+r^2}\begin{bmatrix}1\\r\end{bmatrix}
  +\alpha_i\begin{bmatrix}1\\0\end{bmatrix}
 =\frac{1}{1+r^2}\begin{bmatrix}1+\alpha_i r^2\\ (1-\alpha_i)r\end{bmatrix},\\
r_{\mathrm{next}}
&=\frac{(1-\alpha_i)r}{1+\alpha_i r^2}.
\end{aligned}$$

Since $r$ decreases from $1$, we have $1+\alpha_i r^2 \le 1+\alpha_i$, so each update retains at least $(1-\alpha_i)/(1+\alpha_i)$ times the previous slope. Substituting $\alpha_i = 1/(2^m+1)$ at $i = 2^m$ simplifies this factor to $\frac{2^m}{2^m+2} = \frac{1}{1+2^{1-m}}$. Since $1+x\le e^x$ and $\sum_{m=0}^{\infty}2^{1-m}=4$, the product of these factors is at least $e^{-4}>0$. Node 1's broadcast therefore retains a component along $x_{12}$. The recurrence gives a limiting slope of about $0.13283$ and node 2's mean-square error $1+r^2/(1+r^2)$ is about $1.01734$, compared with a centralized minimum of $1$.

Indexing a harmonic schedule by each node's own update count removes this finite total step-size obstruction. A schedule with node-local step sizes is a separate iteration rule, whose convergence conditions require a separate check.

Do not confuse asynchronous parameter updates with unsynchronized ADC sample clocks. Under crystal SRO, cross-node phase at bin $k$ rotates continuously, breaking the stationary covariance model Eq. (13-2) itself.

On real devices, finite-snapshot variance, talker motion, broadcast-switch coordinate jumps, VAD errors, diagonal loading, transport jitter, and quantization all compound on top of these trajectories and are examined in §§13.13–13.15.

<a name="sec-13-11"></a>

### 13.11 Multiple Targets and Network Topologies: Broadcast Dimension Governs Retained Directions

#### Two Targets Cannot Be Verified Through a Single Weight Vector

With $S$ simultaneous target sources (or an $S$-dimensional target subspace), Eq. (13-1) generalizes to $\vec x = \mathbf A\vec s + \vec n$, where $\mathbf A \in \mathbb{C}^{M \times S}$ is the multi-source transfer matrix and $\vec s \in \mathbb{C}^{S \times 1}$ is the latent source vector.

When node $u$ recovers $Q$-dimensional target image $\vec d_u = \mathbf B_u\vec s$ ($\mathbf B_u \in \mathbb{C}^{Q \times S}$) via centralized weight matrix $\mathbf W_u^\star \in \mathbb{C}^{M \times Q}$, lossless compression across all $Q$ outputs generalizes Eq. (13-11) to column-space inclusion:

$$\begin{aligned}
\mathbf R_{xx}\mathbf W_u^\star&=\mathbf R_{xd_u},\\
\operatorname{range}(\mathbf W_u^\star)
&\subseteq\operatorname{range}(\mathbf T_u).
\end{aligned}\tag{13-16}$$

Here $\mathbf R_{xd_u} = \mathbb{E}[\vec x\vec d_u^H] \in \mathbb{C}^{M \times Q}$. Always check per-target MSE alongside total trace MSE so a lossless channel never hides a degraded one. When $Q = S$ and every $\mathbf B_u$ is invertible, all nodes share the $Q$-dimensional column space $\operatorname{range}(\mathbf R_{xx}^{-1}\mathbf R_{xs})$, and §13.10's sequential and $rS$-DANSE$^+$ theorems apply directly.

An orthogonal 4-mic, 2-source example shows why two independent sources require $Q = 2$ broadcasts. Take uncorrelated unit-variance $s_1, s_2$ under $\mathbf R_{nn} = \mathbf I_4$ (Node 1: Mics $1, 2$; Node 2: Mics $3, 4$) with transfer matrix:

$$\mathbf A=\begin{bmatrix}
1 & 0\\
0 & 1\\
1 & 1\\
1 & -1
\end{bmatrix}.
\tag{13-17}$$

The two columns of $\mathbf A$ are orthogonal ($0 + 0 + 1 - 1 = 0$) with squared norm $3$ each, decoupling centralized 4-mic estimation at MMSE $1/(1 + 3) = 1/4 = 0.25$ per source.

Using only Node 1's local channels ($x_1 = s_1 + n_1, x_2 = s_2 + n_2$) gives MSE $1/(1 + 1) = 1/2 = 0.50$ per source. If Node 2 transmits only scalar sum $z_2 = x_3 + x_4 = 2s_1 + (n_3 + n_4)$, $s_2$ cancels to zero: Node 1 reaches centralized $1/4$ on $s_1$ while stalling at local $1/2$ on $s_2$.

Expanding to $Q = 2$ streams ($x_3 + x_4$ and $x_3 - x_4 = 2s_2 + (n_3 - n_4)$) satisfies Eq. (13-16) and restores $1/4$ on both sources simultaneously ([E13-06](#e13-06)).

#### Full Meshes, Trees, and In-Network Sums Are Distinct Implementations

Classical DANSE assumes a **fully connected** graph where every node hears all $U - 1$ peers directly ($L_u = M_u + (U - 1)Q$). In large halls, vehicle buses, or multi-hop IoT networks, nodes often communicate only with immediate neighbors over chains, stars, trees, or general connected graphs.

Over cycle-free **tree topologies**, the basic primitive is **multi-hop same-sample in-network summation**: leaves aggregate $Q$-dimensional $\vec z_u$ upward to a root (up-cast) to form $\vec z_{\mathrm{sum}} = \sum_{v=1}^U \vec z_v$, which disseminates back down (down-cast); subtracting own $\vec z_u$ yields peer sum $\vec z_{-u,\mathrm{sum}} = \vec z_{\mathrm{sum}} - \vec z_u$.

On chain $1 \leftrightarrow 2 \leftrightarrow 3$ rooted at Node $1$ with scalars $z_1 = 1, z_2 = 2, z_3 = 3$, up-cast sends $3$ ($3 \to 2$) and $2 + 3 = 5$ ($2 \to 1$) so the root forms $1 + 5 = 6$; down-cast forwards $6$ back down, and subtracting own $z_u$ yields exact peer sums $5, 4, 3$ in just $2(U - 1) = 4$ directed messages, provided timestamps match ([E13-16](#e13-16)).

Figure 170 compares link load, hop latency, and local filter dimension across full-mesh, star-hub, and tree TI-DANSE topologies.

![Figure 170: Wireless acoustic sensor network topologies: full mesh, star hub, and tree TI-DANSE comparison](../figures_en/fig170_wasn_topology_comm_latency.png)

Note that **in-network summation alone is not yet Topology-Independent DANSE (TI-DANSE)**. In a full mesh, node $u$ tracks $U - 1$ separate peer channels, so local dimension $L_u = M_u + (U - 1)Q$ grows with $U$ and local solver cost scales as $O(U^3)$. In tree TI-DANSE, every link carries a constant $Q$ streams and all peers merge into one $Q$-dimensional sum $\vec z_{-u,\mathrm{sum}}$, locking local dimension permanently at $M_u + Q$ regardless of network size.

Factoring out scalar $g_u^*$ in the 1D case ($Q = 1$) shows why normalization is needed: $\hat d_u = \vec f_u^H\vec x_u + g_u^*\sum_{v\ne u} z_v = g_u^*\bigl((\vec f_u / g_u)^H\vec x_u + \sum_{v\ne u} z_v\bigr)$, so dividing the local weight by $g_u$ puts every node's broadcast on the exact same scale before summation.

Generalizing to $Q \ge 1$, Szurley, Bertrand, and Moonen introduced **transmitter-side inverse-transform normalization** in TI-DANSE (*IEEE TSIPN* 3(1), 2017 / [Tech. Report 15-87 §§III–IV](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)): multiplying local block $\mathbf F_u$ (denoted $\mathbf W_{uu}$ originally) by the inverse of invertible $Q \times Q$ receiving matrix $\mathbf G_u$ forms transmit compressor $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$.

Think of tree summation as pooling deposits in a shared currency: every node receives the network pool in that common currency and converts it via its own exchange matrix $\mathbf G_u^H$ into local target units. Before depositing local block $\mathbf F_u$ back into the pool, node $u$ must right-multiply by $\mathbf G_u^{-1}$ to strip away its private receiving scale so all nodes add in the exact same coordinates. Factoring out $\mathbf G_u^H$ verifies the alignment:

$$\begin{aligned}
\hat{\vec d}_u
&=\mathbf F_u^H\vec x_u
  +\mathbf G_u^H\sum_{v\ne u}\vec z_v\\
&=\mathbf G_u^H\!\left(
  \mathbf G_u^{-H}\mathbf F_u^H\vec x_u
  +\sum_{v\ne u}\vec z_v\right),\\
\vec z_u
&=\mathbf P_u^H\vec x_u
 =(\mathbf F_u\mathbf G_u^{-1})^H\vec x_u
 =\mathbf G_u^{-H}\mathbf F_u^H\vec x_u.
\end{aligned}$$

Step 2 of §13.9's two-node benchmark verifies this directly: targeting $d_2 = 2s$, Node 2 solved local block $\vec f_2 = [8, -2]^\top / 13$ and receiving scalar $g_2 = 25 / 13$. Dividing before transmission yields $\vec p_2 = \vec f_2 / g_2 = [8, -2]^\top / 25$. The pooled sum $z_1 + z_2 = \frac{1}{25}(4x_1 + 2x_2 + 8x_3 - 2x_4)$ now shares one global scale: Node 2 multiplies by $g_2 = 25 / 13$ to recover $d_2$, while Node 1 multiplies $z_2$ by $g_1 = 25 / 26$ to recover $d_1$.

Setting $\vec z_u = \mathbf P_u^H\vec x_u$ aligns node $u$'s local contribution with the peer sum $\sum_{v\ne u}\vec z_v$ in a shared $Q$-dimensional coordinate frame. Exercise [E13-16](#e13-16) checks tree routing and link drops; live deployments also need spanning-tree recovery and smooth covariance transitions.

**Node Dropout Pruning and Warm-Start Rejoin (Full-Mesh Dynamic Covariance Resizing).** The row/column pruning and block-diagonal expansion below **apply to fully connected $U$-node meshes** (on tree TI-DANSE, a broken link disconnects a subtree and requires spanning-tree rebuilding first). In a full mesh, node $u$ maintains $L_u \times L_u$ local total and noise covariances $\tilde{\mathbf R}_{xx, u}$ and $\tilde{\mathbf R}_{nn, u}$ over $\tilde{\vec x}_u = [\vec x_u^\top, \vec z_{-u}^\top]^\top$. When remote node $q$ ($q \ne u$) drops out, surviving nodes delete the $Q$ rows and columns of $\vec z_q$ to extract positive-definite $(L_u - Q)$-order principal submatrices $\tilde{\mathbf R}_{xx, u}^{\mathrm{red}}$ and $\tilde{\mathbf R}_{nn, u}^{\mathrm{red}}$ and form reduced target covariance $\tilde{\mathbf R}_{ss, u}^{\mathrm{red}} = \tilde{\mathbf R}_{xx, u}^{\mathrm{red}} - \tilde{\mathbf R}_{nn, u}^{\mathrm{red}}$ (or a local GEVD estimate).

Because node $u$'s local sensors $\vec x_u$ always occupy the leading $M_u$ entries of $\tilde{\vec x}_u$, its reference channel keeps the **local index** $r_u^{\mathrm{loc}} \in \{1, \ldots, M_u\}$ across dimension changes—never the global channel index $r_u$, whose dimension $M$ no longer matches $L_u - Q$. Solving with the $(L_u - Q)$-dimensional local selector $\vec e_{r_u^{\mathrm{loc}}}$ yields:

$$\vec h_u^{\mathrm{red}} = \big(\tilde{\mathbf R}_{xx, u}^{\mathrm{red}}\big)^{-1}\tilde{\mathbf R}_{ss, u}^{\mathrm{red}}\vec e_{r_u^{\mathrm{loc}}}.$$

This preserves converged statistics across surviving nodes and achieves the optimum inside the remaining fixed compressed space (falling back cleanly to local $M_u$-mic MWF in a two-node network), avoiding §13.15's zero-fill gain collapse and rank deficiency. Approaching the centralized optimum over all remaining raw channels still requires surviving broadcasts to keep adapting.

When node $q$ rejoins or a new node enters, surviving nodes seat it in a **zero-weight observer chair**—listening silently without disturbing live audio until genuine correlation builds—by expanding covariances to $(L_u + Q) \times (L_u + Q)$ via block-diagonal warm start:

$$\begin{aligned}
\tilde{\mathbf R}_{xx, u}^{\mathrm{new}}
&=\begin{bmatrix}
  \tilde{\mathbf R}_{xx, u}^{\mathrm{old}} & \mathbf 0 \\
  \mathbf 0 & \sigma_0^2\mathbf I_Q
\end{bmatrix},\\
\tilde{\mathbf R}_{nn, u}^{\mathrm{new}}
&=\begin{bmatrix}
  \tilde{\mathbf R}_{nn, u}^{\mathrm{old}} & \mathbf 0 \\
  \mathbf 0 & \sigma_0^2\mathbf I_Q
\end{bmatrix}.
\end{aligned}$$

This block-diagonal initialization guarantees invertibility for $\sigma_0^2 > 0$ while matching the new diagonal blocks and zeroing cross-covariances so that $\tilde{\mathbf R}_{ss, u}^{\mathrm{new}} = \tilde{\mathbf R}_{xx, u}^{\mathrm{new}} - \tilde{\mathbf R}_{nn, u}^{\mathrm{new}}$ vanishes in the new block, forcing the new branch's receiving weights to exact zero at rejoin time with zero glitch on live outputs. Briefly raising the forgetting rate under Cholesky checks then lets genuine cross-node correlations accumulate smoothly so the rejoining node merges seamlessly into collaboration.

<a name="sec-13-12"></a>

### 13.12 GEVD and Recent Extensions: Which Step Each Method Modifies

#### Noise Whitening Turns the Noise Metric into a Euclidean Metric [★★ Advanced]

Solving $\mathbf R_{xx}\vec w_u = \vec r_{xd_u}$ in §13.3 relies on estimating target covariance $\mathbf R_{ss}$ ($\vec r_{xd_u} = \mathbf R_{ss}\vec e_{r_u}$). Simply subtracting $\hat{\mathbf R}_{xx} - \hat{\mathbf R}_{nn}$ suffers finite-snapshot negative eigenvalues and inflates a rank-$S$ target into a noisy full-rank matrix.

**Generalized Eigenvalue Decomposition (GEVD)** resolves both issues by mapping observations into a **noise-whitened frame**, turning an anisotropic noise ellipsoid into the unit sphere before truncating to $S$ orthogonal directions. For $\mathbf R_{nn} \succ 0$ with Hermitian square root $\mathbf R_{nn}^{1/2}$ and inverse $\mathbf W_n = \mathbf R_{nn}^{-1/2}$, left-multiplying by $\mathbf W_n$ whitens noise covariance to $\mathbf I$, so standard eigendecomposition of $\mathbf C$ solves the generalized eigenvalue problem:

$$\begin{aligned}
\mathbf W_n&=\mathbf R_{nn}^{-1/2},\qquad
\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n,\\
\mathbf C\vec v_j&=\lambda_j\vec v_j,\qquad
\vec v_i^H\vec v_j=\delta_{ij},\\
\vec q_j&=\mathbf W_n\vec v_j,\\
\mathbf R_{xx}\vec q_j&=\lambda_j\mathbf R_{nn}\vec q_j.
\end{aligned}\tag{13-18}$$

Why whiten via $\mathbf W_n$ rather than running Principal Component Analysis (PCA) on $\mathbf R_{xx}$ directly? Under directional interference, leading eigenvectors of $\mathbf R_{xx}$ align with loud interferers, whereas whitened $\mathbf C = \mathbf I + \mathbf W_n\mathbf R_{ss}\mathbf W_n$ equalizes background noise to $1$ in every direction.

Under $\mathbf R_{ss} \succeq 0$, eigenvalues obey $\lambda_1 \ge \cdots \ge \lambda_M \ge 1$: directions with $\lambda_j > 1$ carry target speech at SNR $\lambda_j - 1$, while $\lambda_j = 1$ is pure noise. Clamping finite-sample $\hat\lambda_j < 1$ to $1$ eliminates negative target power.

Stack the top $S$ whitened eigenvectors into semi-unitary $\mathbf V_S = [\vec v_1, \ldots, \vec v_S]$ ($\mathbf V_S^H\mathbf V_S = \mathbf I_S$). With whitened target powers $\boldsymbol\Sigma_S = \operatorname{diag}(\lambda_1 - 1, \ldots, \lambda_S - 1)$, de-whitening via $\mathbf R_{nn}^{1/2}$ yields the guaranteed-PSD **rank-$S$ target covariance estimate**:

$$\hat{\mathbf R}_{ss}
=\mathbf R_{nn}^{1/2}\mathbf V_S\boldsymbol\Sigma_S\mathbf V_S^H\mathbf R_{nn}^{1/2}.$$

From Eq. (13-18), $\mathbf R_{xx}^{-1} = \mathbf R_{nn}^{-1/2}\bigl(\sum_{j=1}^M \lambda_j^{-1}\vec v_j\vec v_j^H\bigr)\mathbf R_{nn}^{-1/2}$. Multiplying $\hat{\mathbf R}_{ss}\mathbf R_{xx}^{-1}$ step by step and using $\mathbf R_{nn}^{1/2}\mathbf R_{nn}^{-1/2} = \mathbf I$ and $\mathbf V_S^H\vec v_j = \vec e_j$ ($j \le S$; zero for $j > S$):

$$\begin{aligned}
\mathbf W_{\mathrm{GEVD}}^H
&=\hat{\mathbf R}_{ss}\mathbf R_{xx}^{-1}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S\boldsymbol\Sigma_S\mathbf V_S^H
  \left(\sum_{j=1}^M\lambda_j^{-1}\vec v_j\vec v_j^H\right)\mathbf R_{nn}^{-1/2}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(\frac{\lambda_1-1}{\lambda_1},\ldots,\frac{\lambda_S-1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(1-\frac{1}{\lambda_1},\ldots,1-\frac{1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}.
\end{aligned}$$

Reading right to left on $\vec x$: whiten via $\mathbf R_{nn}^{-1/2}$, project onto $S$ target modes via $\mathbf V_S^H$, apply scalar Wiener gains $1 - 1/\lambda_j$, lift back via $\mathbf V_S$, and de-whiten to microphone coordinates via $\mathbf R_{nn}^{1/2}$.

Extracting row $r_u$ ($\vec w_u = \mathbf W_{\mathrm{GEVD}}\vec e_{r_u}$) gives reference sensor $r_u$'s GEVD-MWF weight ([Serizel et al. 2014; Hassani et al. 2016 §III Eqs. (9)–(17)](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)). Setting $S$ below the true target rank discards the omitted speech modes.

Also distinguish estimating sensor image $c_u s$ from estimating unscaled dry source $s$. A 1D scalar check verifies the GEVD gain directly: for $x = 2s + n$ ($\phi_s = 1, \sigma_n^2 = 1$), $R_{nn} = 1$, $R_{ss} = 4$, and $R_{xx} = 5$ give $\lambda_1 = 5$, so recovering $d = 2s$ multiplies $x$ by $1 - 1/\lambda_1 = 4/5$ (matching direct Wiener gain $R_{ss}/R_{xx} = 4/5$), whereas estimating dry $s$ ($\mathbb{E}[x s^*] = 2$) multiplies by $2/5$. Generalized eigenvalues quantify SNR without setting reference scale.

#### A Two-Channel Hand-Calculable GEVD Example

Let us cross-check GEVD whitening against direct MWF on $\vec a = [1, 2]^\top$, $\phi_s = 1$, and correlated two-channel noise:

$$\mathbf R_{nn}=\begin{bmatrix}1 & 1/2\\1/2 & 1\end{bmatrix}.
\tag{13-19}$$

**Route 1 (direct Eq. (13-6))**: $\mathbf R_{nn}^{-1}$ has diagonals $4/3$ and off-diagonals $-2/3$, giving $\mathbf R_{nn}^{-1}\vec a = [0, 2]^\top$ and $q = 4$. Thus $\lambda_1 = 1 + q = 5$, $\lambda_2 = 1$, dry-source weight is $[0, 2/5]^\top$, and MMSE is $1/5 = 0.2$.

**Route 2 (Cholesky triangular whitening)**: Numerical code typically factors $\mathbf R_{nn} = \mathbf L\mathbf L^H$ and forms $\tilde{\mathbf C} = \mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}$—substituting $\mathbf R_{xx} = \mathbf L\mathbf L^H + \phi_s\vec a\vec a^H$ cancels the noise term cleanly to $\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H} = \mathbf I_2$. Because $\mathbf U = \mathbf L^{-1}\mathbf R_{nn}^{1/2}$ satisfies $\mathbf U\mathbf U^H = \mathbf L^{-1}\mathbf R_{nn}\mathbf L^{-H} = \mathbf I$, $\tilde{\mathbf C} = \mathbf U\mathbf C\mathbf U^H$ is unitarily similar to symmetric whitening Eq. (13-18) and shares identical eigenvalues. Since lower-triangular $\mathbf L$ is not Hermitian, the right factor and coordinate lift must use conjugate-transpose inverse $\mathbf L^{-H} = (\mathbf L^H)^{-1}$:

$$\begin{aligned}
\mathbf L&=\begin{bmatrix}
1 & 0\\
1/2 & \sqrt{3}/2
\end{bmatrix},\\
\mathbf L^{-1}&=\begin{bmatrix}
1 & 0\\
-1/\sqrt{3} & 2/\sqrt{3}
\end{bmatrix},\\
\mathbf L^{-1}\vec a&=[1,\;\sqrt{3}]^\top,\\
\tilde{\mathbf C}&=\mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}
=\mathbf I_2+\begin{bmatrix}1\\\sqrt{3}\end{bmatrix}[1,\sqrt{3}]\\
&=\begin{bmatrix}2 & \sqrt{3}\\\sqrt{3} & 4\end{bmatrix}.
\end{aligned}$$

Whitened target $[1, \sqrt{3}]^\top$ has squared norm $1 + 3 = 4$, giving $\lambda_1 = 5$ along $[1, \sqrt{3}]^\top$ and $\lambda_2 = 1$ along $[-\sqrt{3}, 1]^\top$. Mic 1 receives zero weight in $[0, 2/5]^\top$ because its target gain is half of Mic 2's while noise coupling from Mic 2 is also $1/2$, making Mic 2 a sufficient statistic ([E13-17](#e13-17)).

#### Preconditions and Engineering Boundaries of Recent Extensions

Recent work extends DANSE across low-rank subspace estimation, clock-drift compensation, and sparse topologies. The table below contrasts four major extensions by modified step, proof scope, and practical limits:

| Extension | Algorithmic Link Modified | Proof Scope and Practical Boundaries |
|---|---|---|
| **GEVD-DANSE** (Hassani et al., 2016) | Performs local whitened GEVD low-rank $\hat{\tilde{\mathbf R}}_{ss}$ reconstruction before updating weights | Sequential updates have strict proofs; simultaneous updates are shown empirically; under-estimating rank alters the target |
| **SRO-aware DANSE** (Didier et al., 2023) | Estimates rate offsets from inter-frame coherence drift and compensates them with whole-sample slips and per-bin phase shifts | Assumes quasi-static geometry and constant SRO over the window; packet drops and clock steps require gating (§13.15) |
| **TI-GEVD-DANSE** (Didier et al., 2024) | Embeds local GEVD inside tree summation with shared cross-node coordinate normalization to stabilize scale | Normalization must transform filters and covariances together; low-rank truncation differs from full-rank proofs |
| **TI-DANSE$^+$** (Didier et al., 2025/2026) | Retains per-branch subtree partial sums at the root for faster convergence and isolates batch statistics per broadcast version | Root dimension grows with node degree; topology or root changes require batch-isolated covariance tracking |

Choose by topology and clocking first, then add low-rank estimation: wired full-mesh arrays start with DANSE or GEVD-DANSE, ad-hoc wireless networks require SRO tracking, and tree networks trade root compute between TI-GEVD-DANSE and TI-DANSE$^+$. Unifying these methods, KU Leuven's **Distributed Adaptive Signal Fusion (DASF)** casts DANSE, distributed MVDR, Linearly Constrained Minimum Variance (LCMV), distributed PCA, distributed GEVD, and distributed Canonical Correlation Analysis (CCA) into one compressed-subspace optimization framework.

#### The Unified DASF Framework: When Compressed Subspaces Are Lossless for Constrained Beamformers [★★★ Specialized]

Beyond unconstrained MSE $J_u(\vec w)$, speech enhancement and multi-sensor fusion also solve MVDR, max-SNR GEVD, PCA, CCA, and multi-null LCMV beamformers. Musluoglu et al.'s **DASF** framework (*IEEE TSP* vol. 71, 2023) unifies all of them into one iterative matrix-filtering template.

Retaining §13.5's block-sparse projection $\mathbf T_u \in \mathbb{C}^{M \times L_u}$ when each peer broadcasts $R$ streams ($R = Q = 1$ for single-source MWF), local observation dimension is $L_u = M_u + (U - 1)R$. To avoid colliding with §13.12's whitened covariance $\mathbf C$, broadcast vector $\vec f_u$, total sensor count $M$, and source count $S$, we denote the LCMV constraint matrix by $\mathbf C_{\mathrm c} \in \mathbb{C}^{M \times P}$, constraint response by $\vec g_{\mathrm c} \in \mathbb{C}^{P \times 1}$, and constraint Gram matrix by $\mathbf\Psi_{\mathrm c} = \mathbf C_{\mathrm c}^H\mathbf R_{nn}^{-1}\mathbf C_{\mathrm c}$ (Exercise [E13-20](#e13-20) uses shorthand $\mathbf C, \vec f$).

The unifying geometric insight is remarkably simple: whether minimizing MSE, suppressing noise under spatial nulls, or maximizing SNR or canonical correlation, whenever objectives and constraints depend on data purely through filtered outputs $\mathbf W^H\vec x$, restricting $\mathbf W = \mathbf T_u\mathbf H_u$ forces node $u$ to solve a compressed subproblem **strictly isomorphic** to the centralized original.

Formally, let $\mathbf W \in \mathbb{C}^{M \times R}$ be the global spatial filter matrix, and suppose objective $\varphi$ and constraints $\eta_j$ depend on $\mathbf W$ solely through filtered outputs $\mathbf W^H\vec x$ and deterministic linear projections $\mathbf W^H\mathbf B_k$—where $\mathbf B_0$ holds known deterministic objective matrices (omitted if absent) and $\mathbf B_j$ holds deterministic constraint matrices such as the LCMV steering and null matrix $\mathbf C_{\mathrm c}$:

$$\begin{aligned}
\min_{\mathbf W\in\mathbb{C}^{M\times R}}\;&
\varphi\big(\mathbf W^H\vec x,\;\mathbf W^H\mathbf B_0\big)\\
\text{s.t.}\;&
\eta_j\big(\mathbf W^H\vec x,\;\mathbf W^H\mathbf B_j\big)\le 0,
\quad j=1,\ldots,J.
\end{aligned}$$

Substituting $\mathbf W = \mathbf T_u\mathbf H_u$ ($\mathbf H_u \in \mathbb{C}^{L_u \times R}$) maps $\mathbf W^H\vec x = \mathbf H_u^H(\mathbf T_u^H\vec x) = \mathbf H_u^H\tilde{\vec x}_u$ and $\mathbf W^H\mathbf B_j = \mathbf H_u^H(\mathbf T_u^H\mathbf B_j) = \mathbf H_u^H\tilde{\mathbf B}_{j,u}$. Node $u$ therefore solves the identical problem template in $L_u$-dimensional compressed coordinates:

$$\begin{aligned}
\min_{\mathbf H_u\in\mathbb{C}^{L_u\times R}}\;&
\varphi\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{0,u}\big)\\
\text{s.t.}\;&
\eta_j\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{j,u}\big)\le 0,
\quad j=1,\ldots,J.
\end{aligned}$$

After solving $\mathbf H_u = [\mathbf F_{u,\mathrm{new}}^\top, \mathbf G_u^\top]^\top$, node $u$ updates its compressor $\mathbf F_u \leftarrow \mathbf F_{u,\mathrm{new}}$ (leading $M_u \times R$ block) and passes the token. Specializing to $R = 1$ with $P$ linear constraints yields DASF-LCMV:

$$\begin{aligned}
\tilde{\mathbf R}_{nn,u}&=\mathbf T_u^H\mathbf R_{nn}\mathbf T_u,\qquad
\tilde{\mathbf C}_{\mathrm c,u}=\mathbf T_u^H\mathbf C_{\mathrm c},\\
\min_{\vec h_u}\;&\vec h_u^H\tilde{\mathbf R}_{nn,u}\vec h_u,\qquad
\text{s.t.}\;\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u=\vec g_{\mathrm c}.
\end{aligned}$$

The table below maps five core array and multi-view optimization problems directly onto this DASF template:

| Problem Class | Centralized Objective | Constraints | Node $u$ Local Compressed Problem |
|---|---|---|---|
| **MWF (DANSE)** | $\min_{\mathbf W}\mathbb{E}[\|\vec d - \mathbf W^H\vec x\|_2^2]$ | Unconstrained ($\mathbf R_{xx} \succ 0$) | Solve $\tilde{\mathbf R}_{xx,u}\mathbf H_u = \tilde{\mathbf R}_{xd,u}$ ($R = Q$) |
| **LCMV (incl. MVDR)** | $\min_{\vec w}\vec w^H\mathbf R_{nn}\vec w$ | $\mathbf C_{\mathrm c}^H\vec w = \vec g_{\mathrm c}$ ($P$ constraints, $L_u > P$) | $\min_{\vec h_u}\vec h_u^H\tilde{\mathbf R}_{nn,u}\vec h_u$ s.t. $\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u = \vec g_{\mathrm c}$ |
| **PCA** | $\max_{\mathbf W}\operatorname{tr}(\mathbf W^H\mathbf R_{xx}\mathbf W)$ | $\mathbf W^H\mathbf W = \mathbf I_R$ (orthonormal columns) | Solve $\tilde{\mathbf R}_{xx,u}\mathbf H_u = (\mathbf T_u^H\mathbf T_u)\mathbf H_u\mathbf\Lambda$ (standard PCA when $\mathbf F_v^H\mathbf F_v = \mathbf I_R$) |
| **GEVD** | $\max_{\mathbf W}\operatorname{tr}(\mathbf W^H\mathbf R_{xx}\mathbf W)$ | $\mathbf W^H\mathbf R_{nn}\mathbf W = \mathbf I_R$ (noise-whitened) | Solve local GEVD $\tilde{\mathbf R}_{xx,u}\mathbf H_u = \tilde{\mathbf R}_{nn,u}\mathbf H_u\mathbf\Lambda$ |
| **CCA** | $\max_{\mathbf W_x,\mathbf W_y}\operatorname{Re}\operatorname{tr}(\mathbf W_x^H\mathbf R_{xy}\mathbf W_y)$ | $\mathbf W_x^H\mathbf R_{xx}\mathbf W_x = \mathbf I_R,\;\mathbf W_y^H\mathbf R_{yy}\mathbf W_y = \mathbf I_R$ | Maximize $\operatorname{Re}\operatorname{tr}(\mathbf H_{x,u}^H\tilde{\mathbf R}_{xy,u}\mathbf H_{y,u})$ under local unit-variance constraints |

Whenever node $u$'s solved local block has fewer than $R$ columns or becomes rank-deficient—for example, when single-filter LCMV broadcasts $R = 2$ streams to satisfy $L_u > P$ from a 1D local vector—never pad with zero columns; instead stack that primary block ahead of the previous compressor and identity basis $\mathbf I_{M_u}$ as a candidate pool. Running modified Gram–Schmidt orthonormalization while discarding dependent columns below tolerance builds an $M_u \times R$ orthonormal basis $\mathbf F_u$ ($\mathbf F_u^H\mathbf F_u = \mathbf I_R$) that retains the optimal local direction in $\operatorname{range}(\mathbf F_u)$ while keeping every peer's $\tilde{\mathbf R}_{nn,v} \succ 0$ and $\mathbf T_v^H\mathbf T_v = \mathbf I_{L_v}$ well-conditioned.

Section 13.8's rank-one correlated-noise benchmark illustrates this unification directly: centralized MWF, single-constraint MVDR ($\vec a^H\vec w = 1$), and principal GEVD all align with $\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$, so Node 2's single adapted stream $z_2 = 11x_3 - 24x_4$ makes all three **lossless simultaneously**.

Adding null $\vec b = [0, 1, 1, 0]^\top$ ($P = 2$, $\mathbf C_{\mathrm c} = [\vec a, \vec b]$, $\vec g_{\mathrm c} = [1, 0]^\top$) with $\vec\mu = \mathbf\Psi_{\mathrm c}^{-1}\vec g_{\mathrm c}$ tilts centralized $\vec w_{\mathrm{LCMV}}^\star = \mathbf R_{nn}^{-1}\mathbf C_{\mathrm c}\vec\mu = [125, -13, 13, -117]^\top / 203$ (noise $34/203 \approx 0.167$) away from $[11, -24]^\top$. Stale $z_2$ satisfies the nulls but raises noise to $2116/10397 \approx 0.204$; because $L_u = 3 > P = 2$ preserves $1$ free DOF, sequential DASF-LCMV converges back to $34/203$.

Constrained DASF obeys a **strict local DOF boundary**: $L_u > P$. Adding a third constraint ($P = 3 = L_u$) leaves $L_u - P = 0$ free dimensions so $\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u = \vec g_{\mathrm c}$ locks $\vec h_u$ on Step 1; increasing to $R = 2$ (using Gram–Schmidt completion for the second orthonormal column so $L_u = 4 > 3$) unlocks convergence ([E13-20](#e13-20)).

Historically, distributed multi-constraint GSC/LCMV (Markovich-Golan, Gannot, & Cohen, *IEEE TASLP* 2013) separated fixed-beam and blocking-matrix branches locally and exchanged projections, bridging [Chapter 5's GSC](05_beamforming.md) to DASF-LCMV.

Also distinguish two distributed array paradigms: DANSE, DASF, and distributed GSC are **signal-broadcast** methods, whereas **Diffusion LMS** (Cattivelli & Sayed, 2010; Sayed, 2014) and average consensus are **parameter-fusion** methods. Parameter fusion assumes each node observes full regressors for a shared vector $\vec\theta$ (suited to noise-PSD averaging or DOA consensus), whereas waveform enhancement nodes hold disjoint spatial slices $\vec x_u$ and must exchange compressed audio or spectra to form $\vec w^H\vec x$.

#### TI-dMWF: Finite-Pass Discovery and Estimation Require a Structured Source Model [★★★ Specialized]

Can centralized MWF be solved in **finite non-iterative tree passes**? **TI-dMWF** ([2026 preprint §§2–3](https://arxiv.org/html/2607.05561v1)) achieves exact two-pass synthesis, but requires a **global versus strictly-local source dichotomy**.

Every latent target or interferer must be observed either by all nodes network-wide (global) or by one node exclusively (strictly local), with uncorrelated sources, full-column-rank global mixing, and at least as many root microphones as total global sources (including global interferers). A down-cast discovery pass and an up-cast local LMMSE compression pass then recover centralized MWF at the root without iterating.

Watch the physical limit: non-iterative computation still requires sample covariance accumulation and multi-hop latency, and any local interferer heard by two or three neighbors—not all nodes—breaks the dichotomy.

<a name="sec-13-13"></a>

### 13.13 Finite WOLA: Covariance Update, Broadcast Update, and Waveform Activation Span Three Distinct Instants

#### From Single-Bin Models to Bounded Time-Domain Waveforms

Sections 13.2–13.12 suppressed bin $k$ and frame $\ell$ to focus on spatial subspaces. Real continuous audio runs inside a Weighted Overlap-Add (WOLA) framework (STFT windowing and COLA perfect reconstruction are derived in [Chapter 0, §0.2.4](00_math-foundations.md#sec-0-2-4)): window frames, take $N$-point FFTs, filter per bin, invert, window, and overlap-add at hop $H$.

Finite framing introduces window normalization, causal hop latency, cross-frame weight smoothing, and boundary transients, so single-bin algebraic losslessness does not guarantee zero sample-wise error at frame boundaries.

Even more importantly, in streaming recursive-covariance engines, sample arrival, parameter solving, and network-wide activation under clock drift or packet drops operate on **three distinct clock timelines** that must not be collapsed into one iteration index.

![Figure 112: Three-clock timeline of local WOLA framing, broadcast update activation, SRO drift, and packet-loss fallback](../figures_en/fig112_distributed_three_clocks.png)

Figure 112 and the table below trace how the three timelines interact:

- **Clock 1 (Local WOLA frame grid)**: Advances fixed analysis–synthesis frames ($\ell$ through $\ell+7$), with vertical dashed lines marking every hard FFT and overlap-add deadline.
- **Clock 2 (Broadcast update & activation)**: A coefficient update arriving at $t_{\mathrm{upd}}$ waits until the next frame boundary $t_{\mathrm{apply}} / \ell_{\mathrm{eff}}$ before activating to prevent intra-frame glitches; the active span starting at $t_{\mathrm{apply}} / \ell_{\mathrm{eff}}$ anchors the "Cached recv weights $\vec h_u$" box that drives subsequent collaborative synthesis.
- **Clock 3 (Remote SRO & packet loss)**: Remote clock drift accumulates $\Delta t = \varepsilon t$ across frames $0$–$3$, shifting remote boundaries relative to the local grid; when wireless dropouts open a gap, the node triggers non-blocking local-MWF fallback, and once connectivity returns, recovery frames $6$ and $7$ are re-aligned cleanly onto local frames $\ell+6$ and $\ell+7$ via Sample Rate Conversion (SRC) before resuming coherent fusion.

| Frame Timeline Stage | Remote Broadcast Channel & Clock 3 State | Local Covariance Accumulation & Solve | Clock 2 Cached Weights & Local Synthesis |
|---|---|---|---|
| **Instant 1: Sample acquisition & buffering** ($\ell < \ell_{\mathrm{upd}}$) | Continues receiving peer streams from old filters $\mathbf F_v^{\mathrm{old}}$ (while Clock 3 drifts by $\Delta t = \varepsilon t$) | Recursively accumulates $\hat{\tilde{\mathbf R}}_u^{\mathrm{old}}$ in the consistent old broadcast basis | Transmits via $\mathbf F_u^{\mathrm{old}}$ and synthesizes audio via old receiving weights |
| **Instant 2: Parameter solve & update arrival** ($\ell = \ell_{\mathrm{upd}} / t_{\mathrm{upd}}$) | Arriving frame packets were still generated by pre-update broadcast filters | Solves local normal equations for $\mathbf F_u^{\mathrm{new}}$ and new $\vec h_u$, holding them until the frame boundary | Avoids intra-frame jumps; never alters the in-flight frame or already-transmitted frames |
| **Instant 3: Boundary activation & remote recovery** ($\ell \ge \ell_{\mathrm{eff}} / t_{\mathrm{apply}}$) | New broadcast takes effect; Clock 3 dropouts trigger local-MWF fallback, and recovery frames $6/7$ snap back via SRC re-alignment | Peer old statistics now mismatch new input coordinates; require coordinate transform or fresh batching | Clock 2 activates the anchored "Cached recv weights $\vec h_u$" span to drive ongoing fusion |

Whereas offline population simulations recompute $\mathbf T_u^H\mathbf R_{xx}\mathbf T_u$ instantaneously, streaming WOLA engines must coordinate all three timeline stages alongside active-frame accumulation.

#### Transform Old Statistics into New Coordinates Whenever Broadcast Versions Switch

Instant 3 exposes a pervasive online pitfall: even under completely stationary talkers and noise, doubling a remote broadcast gain quadruples that stream's variance and doubles its cross-spectra with local microphones.

Old and new covariances are both valid positive-definite matrices in their own bases, yet blending them directly via an exponential forgetting factor feeds the solver mixed-coordinate statistics—producing finite weights with zero warnings while inflating physical error. On a two-channel unit-variance model, doubling remote gain and averaging old and new statistics $50/50$ leaves the mixed covariance strictly positive definite yet quietly pushes physical MSE from $1/3$ up to $329/961$ ($+26/2883 \approx +0.00902$, [E13-18](#e13-18)).

Whenever old and new local inputs $\vec y$ and $\vec y'$ are related by a **known invertible linear transformation** $\vec y' = \mathbf C\vec y$ (such as gain rescaling or full-rank basis rotation) while reference target $d' = d$ stays fixed, let $\mathbf R = \mathbb{E}[\vec y\vec y^H]$, $\vec p = \mathbb{E}[\vec y d^*]$, and local receiving weight be $\vec h$. By linearity of expectation, statistics and weights transform into the new coordinate frame via:

$$\begin{aligned}
\vec y'&=\mathbf C\vec y,\qquad d'=d,\\
\mathbf R'&=\mathbf C\mathbf R\mathbf C^H,\\
\vec p'&=\mathbf C\vec p,\\
\vec h'&=\mathbf C^{-H}\vec h.
\end{aligned}\tag{13-20}$$

Here $\mathbf C^{-H} = (\mathbf C^H)^{-1}$. Output invariance checks in two steps: $(\vec h')^H\vec y' = (\mathbf C^{-H}\vec h)^H(\mathbf C\vec y) = \vec h^H\mathbf C^{-1}\mathbf C\vec y = \vec h^H\vec y$. Transforming old statistics via Eq. (13-20) before recursive averaging preserves historical data losslessly (see [E13-18](#e13-18) for the full 2-channel numerical verification).

Coordinate transformation has a clear limit: it cannot recover orthogonal directions already discarded by the old compressor. Whenever DANSE rotates a broadcast into a genuinely new microphone subspace, low-dimensional old statistics carry no information along that new direction, requiring fresh frame accumulation or recomputation from a raw-frame ring buffer ([TI-DANSE$^+$ extended preprint §III-G1](https://arxiv.org/html/2506.02797v2#S3.SS7.SSS1)).

Intermittent packet drops can trigger a second covariance failure: **every channel pair looks positive definite individually, yet the assembled matrix predicts negative power.** Suppose staggered drops across three channels yield pairwise correlations $r_{12} = 0.9$, $r_{13} = 0.9$, and $r_{23} = -0.9$; every $2 \times 2$ submatrix has positive eigenvalues $0.1$ and $1.9$.

Assembling all three into one $3 \times 3$ unit-diagonal matrix $\mathbf R$ and multiplying $\vec v = [-1, 1, 1]^\top$ gives $\mathbf R\vec v = -0.8\vec v$—an unphysical negative eigenvalue that crashes Cholesky solvers ([R's `cor` documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)). Online estimators should accumulate outer products only over complete frames where all channels are valid under the same broadcast version.

#### Smoothing Lag, Window Normalization, and Gating Alignment in Online Streaming Implementations

Translating matrix equations into streaming WOLA code requires attention to four details (third-party source audits appear in the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md)):

1. **Dual-filter smoothing and activation lag**: Streaming engines split each node into outbound broadcast and local output branches, smoothing transmit weights across frames to avoid glitches. Applying pre-update smoothed weights to the current frame before advancing the smoother introduces a deterministic frame lag that belongs in step-response budgets.
2. **Whitened GEVD over direct-subtraction eigendecomposition**: Ordinary eigendecomposition on $\hat{\mathbf R}_{xx} - \hat{\mathbf R}_{nn}$ ignores anisotropic noise and becomes ambiguous under finite-sample negative eigenvalues. Prefer whitened GEVD Eq. (13-18) with explicit clamping of generalized eigenvalues below $1$.
3. **WOLA COLA normalization and boundary frames**: With $\sqrt{\text{Hann}}$ analysis and synthesis windows at $50\%$ hop, only the **periodic** (DFT-even) Hann window satisfies unit COLA sum ([Chapter 0, §0.2.4](00_math-foundations.md#sec-0-2-4)); symmetric windows without overlap division introduce steady ripple. Check loop bounds so the last full frame is kept, and configure diagonal loading for ill-conditioned channels ([Bertrand et al. IWAENC 2010](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)).
4. **Aligned correlation and VAD gating slices**: In cross-frame clock-drift trackers such as Dynamic Weighted Average Coherence Drift (DWACD, §13.15), correlation slices and VAD gating windows must cover the exact same sample interval so trailing speech never lets a noise-only slice pass the gate.

<a name="sec-13-14"></a>

### 13.14 Budgeting Communication Bitrate, Matrix Memory, and Solver Compute

#### Declare the Transmitted Signal Representation First

Before quoting bandwidth savings, state exact payload bitrates. At $f_s = 16\,\mathrm{kHz}$ mono, 16-bit integer PCM (PCM16) carries $16000 \times 16 = 256000\,\mathrm{bit/s}$ ($32\,\mathrm{kB/s}$), while `float32` doubles to $512000\,\mathrm{bit/s}$ ($64\,\mathrm{kB/s}$), before adding packet headers, checksums, encryption, or retransmissions.

What if a node transmits WOLA **one-sided complex spectra** instead of reconstructing time-domain audio? An $N$-point real FFT has $\lfloor N/2 \rfloor + 1$ non-negative bins (DC $k = 0$ through Nyquist $k = N/2$ for even $N$). At hop $H$ ($f_s / H$ frames/s), $Q$ streams, and `complex64` ($64$ bits total per complex bin), net spectral bitrate is:

$$\begin{aligned}
B_{\mathrm{spec}}
&=\frac{f_s}{H}(\lfloor N/2\rfloor+1)Q\times 64
\quad\text{bit/s}.
\end{aligned}\tag{13-21}$$

At $50\%$ overlap ($f_s = 16000\,\mathrm{Hz}, N = 512, H = 256, Q = 1$), $62.5$ frames/s $\times 257$ bins $\times 64$ bits $= 1028000\,\mathrm{bit/s}$—over $4\times$ higher than time-domain PCM16 due to $2\times$ frame overlap and $64$-bit floats.

Practical systems therefore synthesize a time-domain broadcast via inverse WOLA before encoding unless subband quantization or active-bin pruning is used ([E13-09](#e13-09)). Synthesizing back to time domain and re-analyzing at the receiver carries two trade-offs: an extra pair of synthesis/analysis framing latencies, and mild cross-band aliasing when time-varying frequency weights are inverted and re-windowed. System architects therefore balance airtime bitrate against latency and spectral fidelity. Link-layer transport also multiplies airtime: physical-layer broadcast sends $U$ packets/frame, full-mesh unicast sends $U(U - 1)$, and tree up-cast plus down-cast uses $2(U - 1)$ directed link messages plus multi-hop delay.

#### Smaller Per-Node Matrices Do Not Imply Smaller Network-Wide Memory

Now check memory and compute. In full-mesh DANSE at $Q = 1$, node $u$ tracks $L_u = M_u + U - 1$ channels. One dense `complex128` ($16$-byte) covariance per bin takes $16 L_u^2$ bytes—doubled when storing both total and noise covariances and multiplied by $F$ bins.

For $U = 4, M_u = 2$ ($M = 8$), a centralized $8 \times 8$ matrix occupies $64 \times 16 = 1024$ bytes/bin. Each distributed node ($L_u = 5$) holds only $25 \times 16 = 400$ bytes/bin (cutting per-device RAM and $O(L_u^3)$ Cholesky cost), whereas total memory across all four nodes rises to $1600$ bytes/bin because peer broadcasts are replicated.

When comparing convergence schedules, do not plot outer update rounds alone: one sequential event executes $1$ node solve, whereas one simultaneous event executes $U$ solves. Align horizontal axes by **cumulative node matrix solves** ([E13-10](#e13-10); Fig. 66).

#### Global Residuals Must Audit Currently Active Effective Weights

Checking an active node's local residual $\tilde{\mathbf R}_u\vec h_u - \tilde{\vec r}_u$ right after solving always returns zero, even when the remote broadcast points in the wrong direction (§13.8). Proper offline diagnostics substitute live effective weight $\vec w_{u,\mathrm{eff}} = \mathbf T_u\vec h_u$ into the centralized normal equations to measure **global relative residual** $\epsilon_u$:

$$\begin{aligned}
\vec\rho_u&=\mathbf R_{xx}\vec w_{u,\mathrm{eff}}-\vec r_{xd_u},\\
\epsilon_u&=\frac{\|\vec\rho_u\|_2}{\|\vec r_{xd_u}\|_2}.
\end{aligned}\tag{13-22}$$

For $\vec r_{xd_u} \ne \vec 0$, $\epsilon_u$ is scale-invariant (evaluated with max-entry scaling against underflow, falling back to covariance-normalized absolute residual if $\vec r_{xd_u} = \vec 0$). After any broadcast switch, recombine non-updating peers' cached receiving coefficients against the **newest broadcasts** before evaluating Eq. (13-22).

![Figure 66: Cumulative node matrix-solve budget and live update trajectories](../figures_en/fig66_distributed_updates.png)

Figure 66 tracks Sequential, Simultaneous ($\alpha = 1$), and half-step Relaxed ($\alpha = 0.5$) DANSE on §13.8's correlated-noise benchmark ($d_1 = s, d_2 = 2s$; initialized at $[1, 1/2]^\top, [2, -1/2]^\top$) versus **cumulative node matrix solves** (including the $2$ initial local solves):

- **Panel (a) Worst-node live NMSE**: Solid blue (Sequential) starts at $0.190$ at Solve 3 and spikes to $\approx 0.438$ at Solve 4 (matched by red dashed Simultaneous after Round 1), illustrating §13.9's stale-receiving-weight mismatch before Sequential reaches the centralized floor $8/69 \approx 0.116$ in $16$ solves versus $28$ for Simultaneous and $78$ for $\alpha = 0.5$ Relaxed.
- **Panel (b) Global relative residual (log scale)**: Tracks $\max_u \epsilon_u$ from Eq. (13-22) down to $10^{-8}$. This is an offline oracle diagnostic using known $\mathbf R_{xx}$ (online devices track step or output deltas instead, and relative speed varies with initialization and noise).

<a name="sec-13-15"></a>

### 13.15 Audio, Sampling Rate Offset, and Packet Loss: Honest Scoring on Finite Recordings

#### SRO Compensation Alters Observation Statistics Rather Than Labels Alone

Deploying cross-device waveform collaboration starts with hardware clock skew and wireless packet drops (definitions and buffering architectures appear in [Chapter 10, §10.2.1](10_engineering-practice.md#sec-10-2-1)). Following Eq. (10-5)'s sign convention, let reference rate be $f_s$ and remote rate be $f_d = f_s(1 + \varepsilon)$, where relative Sampling Rate Offset (SRO) $\varepsilon = (f_d - f_s)/f_s$ is typically stated in $\mathrm{ppm}$.

Over wired boardroom or broadcast LANs, **AES67 / IEEE 1588 Precision Time Protocol version 2 (PTP / PTPv2)** interfaces suppress long-term SRO only when a hardware sample-clock servo locks each ADC to the Grandmaster; PTP timestamps alone do not prove sampling lock. At $48\,\mathrm{kHz}$, $\pm 1\,\mu\mathrm{s}$ worst-case opposing skew produces a static $1.728^\circ$ offset at $2.4\,\mathrm{kHz}$ ($< 0.001\,\mathrm{dB}$ coherent-sum loss).

In ad-hoc wireless networks of phones, earbuds, or smart speakers, independent crystals accumulate phase drift steadily. A $100\,\mathrm{ppm}$ offset rotates relative phase at $2.4\,\mathrm{kHz}$ by $360^\circ f\varepsilon = 86.4^\circ/\mathrm{s}$; the cross-node cross-spectrum spins like electric fan blades, averaging out across snapshots and collapsing inter-node coherence. Starting in phase, equal-amplitude sums hit a complete $180^\circ$ null in

$$t_{\mathrm{null}}=\frac{1}{2f\varepsilon}
=\frac{1}{2\times 2400\times 10^{-4}}\approx 2.083\,\mathrm{s}$$

(full budget in [E13-19](#e13-19)).

On our $16\,\mathrm{kHz}$ 4-mic synthetic benchmark, let remote Node 2 run $+100\,\mathrm{ppm}$ fast at $f_d = 16001.6\,\mathrm{Hz}$ with zero initial offset. Reconstructing local instant $n / 16000\,\mathrm{s}$ via asynchronous sample-rate conversion (SRC) interpolates at remote coordinate $m_n = n \times 1.0001$.

The final output index $n = 31999$ requires $m_n = 32002.1999$ (remote indices $32002$ and $32003$), so the remote recording needs $32004$ samples starting at index $0$, and streaming waits for the right-hand neighbor.

Over the $28800$-sample steady window, uncompensated $+100\,\mathrm{ppm}$ drift raises fused NMSE from synchronous $2/13 \approx 0.154$ to $0.351$. Known-rate linear interpolation (bit-identical across full-buffer and stateful $257$-sample chunks) lowers NMSE to $0.136$—below synchronous $0.154$.

This does not beat the Wiener floor; two-point linear interpolation acts as a low-pass filter that alters noise statistics. Writing $m_n = \lfloor m_n \rfloor + \mu_n$ ($\mu_n \in [0, 1)$), for a remote complex tone at discrete digital angular frequency $\Omega_{\mathrm{d}} = 2\pi f / f_d$ ($\mathrm{rad/sample}$), the squared interpolation gain expands as:

$$\begin{aligned}
\big|(1-\mu_n)+\mu_n e^{\mathrm{j}\Omega_{\mathrm{d}}}\big|^2
&=(1-\mu_n)^2+\mu_n^2+2\mu_n(1-\mu_n)\cos\Omega_{\mathrm{d}}\\
&=1-2\mu_n(1-\mu_n)(1-\cos\Omega_{\mathrm{d}})\\
&=1-4\mu_n(1-\mu_n)\sin^2(\Omega_{\mathrm{d}}/2).
\end{aligned}$$

Because $\mu_n$ varies with $n$, attenuation varies over both frequency and time. Here the $2900/3500\,\mathrm{Hz}$ noise carriers are attenuated more strongly than the $700/1300\,\mathrm{Hz}$ target, altering post-SRC $\mathbf R_{nn}$, so $0.136$ and $0.154$ belong to different input statistics.

Contiguous packet-drop gaps likewise require deterministic fallback policies such as zero-filling under unchanged weights versus switching explicitly to local 2-mic MWF. Dropping $5 \times 10\,\mathrm{ms}$ packets ($800$ samples over $[16000, 16800)$) drives in-gap zero-fill NMSE to $461/676 \approx 0.682$, whereas explicit local-MWF fallback holds $4/9 \approx 0.444$; full-window averages ($0.169$ vs. $0.162$) dilute this $50\,\mathrm{ms}$ collapse across $1.8\,\mathrm{s}$ of clean audio.

At the protocol layer ([RFC 3550 §§5.1, 6.4.1](https://www.rfc-editor.org/rfc/rfc3550)), separate sender media timestamps, arrival times, and fusion hard deadlines so late packets never rewrite already-committed DMA audio. Similarly, single-channel VoIP time-warping (such as WebRTC NetEQ) and Bluetooth LC3 or neural Packet-Loss Concealment (PLC) alter phase trajectories and destroy cross-node coherence, so coherent beamformers should run on clock-aligned streams with explicit missing-packet masks.

![Figure 67: Finite-recording clock compensation and packet-drop recovery benchmarks](../figures_en/fig67_distributed_transport.png)

Figure 67 summarizes SRO compensation and $5$-packet ($800$-sample) dropout recovery on the $16\,\mathrm{kHz}$ synthetic benchmark ([E13-11](#e13-11); [E13-12](#e13-12)):

- **Panel (a) SRO ($100\,\mathrm{ppm}$) and known-rate linear SRC**: Synchronous compressed NMSE is $0.154$; uncompensated $+100\,\mathrm{ppm}$ drift swells target distortion (orange) to $0.351$; known-rate linear SRC restores alignment and attenuates high-frequency noise (hatched blue) to $0.136$ under the post-SRC noise covariance. Under uncompensated $+100\,\mathrm{ppm}$ drift, non-integer carrier cycles also introduce a normalized signed target–noise cross-term below $3 \times 10^{-5}$ (roughly $-2.3 \times 10^{-5}$ relative to reference power $P$).
- **Panel (b) 5-packet ($800$-sample) dropout gap**: Full-window $28800$-sample averages (blue, $0.169$ vs. $0.162$) appear deceptively close, whereas $800$-sample in-gap bars (hatched orange) expose zero-fill's $0.682$ collapse versus local-MWF fallback's $0.444$.

#### Blind SRO Estimation, Node Geometry Self-Localization, and Wireless Physical-Layer Selection

When hardware lock is absent, consumer wireless networks must **estimate $\varepsilon$ blindly** from asynchronous audio. Let initial offset be $\tau_0$ and constant offset be $\varepsilon = (f_{s,2} - f_{s,1}) / f_{s,1}$ ($f_s = f_{s,1}$, so $\varepsilon > 0$ means Node 2 samples faster).

For pure tone $s(t) = e^{\mathrm{j}2\pi f_k t}$, Node 1 captures $x_1[n] = e^{\mathrm{j}2\pi f_k n / f_s}$. Why does a faster clock ($\varepsilon > 0$) introduce a minus sign $1 - \varepsilon$? Picture a watch running fast: when its hand reaches tick $n$, true physical time has not yet reached $n / f_s$, so Node 2's $n$-th sample actually captures an **earlier physical instant** $\frac{n}{f_s(1 + \varepsilon)} \approx (1 - \varepsilon)\frac{n}{f_s}$ (using $\frac{1}{1+\varepsilon} \approx 1 - \varepsilon$ for $|\varepsilon| \ll 1$), giving $x_2[n] = s\!\left(\frac{n}{f_s(1 + \varepsilon)} - \tau_0\right) \approx e^{\mathrm{j}2\pi f_k[(1 - \varepsilon)n / f_s - \tau_0]}$.

Splitting the sample index into frame start plus within-frame offset $n = \ell H + r$ ($r = 0, \ldots, N - 1$) turns the exponent into $(1 - \varepsilon)\frac{\ell H + r}{f_s} = \frac{\ell H + r}{f_s} - \frac{\varepsilon\ell H}{f_s} - \frac{\varepsilon r}{f_s}$. After coarse alignment and neglecting intra-frame drift $-\varepsilon r / f_s$, factoring out the frame-start lag yields $X_2[k, \ell] \approx X_1[k, \ell]\exp\!\big(-\mathrm{j}2\pi f_k(\tau_0 + \varepsilon\ell H / f_s)\big)$.

To avoid colliding with the diffuse-field spatial coherence $\Gamma_{uv}(f)$ below, we denote the cross-PSD by $\hat G_{12}[k, \ell] = \hat{\mathbb{E}}\big[X_1[k, \ell]\,X_2^*[k, \ell]\big]$ (consistent with Eq. (13-2)), whose phase advances by $+2\pi f_k \varepsilon H / f_s$ per frame. Forming the $L$-frame conjugate product $P_k[\ell] = \hat G_{12}[k, \ell + L]\,\hat G_{12}^*[k, \ell]$ cancels static acoustic phase and $\tau_0$, isolating a linear phase ramp in $f_k$:

$$\begin{aligned}
\hat G_{12}[k,\ell]
&=\hat{\mathbb{E}}\big[X_1[k,\ell]\,X_2^*[k,\ell]\big],\\
\Delta\phi_k
&=+2\pi f_k\frac{\varepsilon H}{f_s},\\
P_k[\ell]
&=\hat G_{12}[k,\ell+L]\,\hat G_{12}^*[k,\ell]
\propto\exp\!\left(+\mathrm{j}2\pi f_k\frac{\varepsilon L H}{f_s}\right).
\end{aligned}\tag{13-23}$$

Implementing Eq. (13-23) requires two checks. First, **conjugation sign**: under $\hat G_{12} = \hat{\mathbb{E}}[X_1 X_2^*]$, $\varepsilon > 0$ gives positive slope (at $f_s = 16\,\mathrm{kHz}, \varepsilon = +100\,\mathrm{ppm}, f_k = 2\,\mathrm{kHz}, H = 128, L = 10$, $\arg P_k \approx +0.1005\,\mathrm{rad}$); reversing conjugation without negating $\hat\varepsilon$ doubles drift when fed to an SRC.

Second, **no-wrap limits and silence-centroid bias**: keeping $L$-frame phase steps inside $(-\pi, \pi)$ up to $f_{\max}$ requires $|\varepsilon| L H f_{\max} / f_s < 1/2$ (e.g., $L H < 10^4$ samples at $|\varepsilon| = 100\,\mathrm{ppm}$). Coherent peak search tolerates individual-bin wraps, yet still requires activity gating—if asymmetric silence shifts window speech centroids from nominal $B = 200$ to $240$ frames (e.g., frames $29.5$ vs. $269.5$), ungated averaging inflates $+100\,\mathrm{ppm}$ to $+120.1\,\mathrm{ppm}$ ($+20\%$ bias), whereas jointly active gating keeps error below $0.35\,\mathrm{ppm}$ ([E13-21](#e13-21)).

Major blind SRO families and meeting benchmarks built around Eq. (13-23) compare as follows:

| Method / Benchmark | Core Mechanism or Task Scope | Best Fit and Evaluation Boundary |
|---|---|---|
| **WACD / DWACD** (Gburrek et al., ICASSP 2022) | Weighted Average Coherence Drift (WACD) and Dynamic WACD (DWACD): cross-frequency phase-slope regression or coherent peak search on $P_k[\ell]$ with VAD-gated refreshes | Tracks thermal drift and talker switches; requires exact alignment of signal and VAD slices |
| **DXCP-PhaT** (Chinaev et al., *IEEE TASLP* 2021) | Double-Cross-Correlation Processor with Phase Transform (DXCP-PhaT): phase-whitened second-order STFT cross-correlation estimating SRO and residual time offset jointly | Robust under heavy reverberation and wide node spacing; pairs cleanly with §13.12 SRO-aware DANSE |
| **Meeting benchmarks** (CHiME-5–8; NOTSOFAR-1, 2024) | CHiME varies multi-device sync/separation protocols by edition; NOTSOFAR-1 targets single-device far-field ASR | Verify per-track sync setup before attributing gains; NOTSOFAR-1 is not an asynchronous multi-device SRO task |

Start with DWACD for gradual crystal drift or DXCP-PhaT under heavy reverberation, and never cite a meeting-challenge name alone as proof of closed-loop multi-device blind SRO performance.

**Whole-sample slips and fractional phase compensation in WOLA.** Let the remote sampling rate be $f_{s,q}=f_s(1+\varepsilon)$ and suppose the two devices start together. At the start of local frame $\ell$, time $t_\ell=\ell H/f_s$, the remote sample count differs by $\delta(\ell)=\varepsilon\ell H$. Move the buffer read pointer by the nearest whole-sample shift $m_\ell$, then compensate the signed remainder $\Delta_\ell$ in the frequency domain.

Under §13.2's forward Fourier kernel $e^{-\mathrm{j}2\pi k r / N}$, advancing a length-$N$ frame in time (reading later index $r + \Delta$) multiplies bin $k$ by **positive** phase $e^{+\mathrm{j}\frac{2\pi k}{N}\Delta}$, whereas Eq. (13-23) showed that a faster remote clock ($\varepsilon > 0$) leaves an uncompensated negative phase lag $X_q[k,\ell] \approx X_1[k,\ell]\exp(-\mathrm{j}\frac{2\pi k}{N}\varepsilon\ell H)$. Accordingly, split frame $\ell$'s cumulative drift $\delta(\ell) = \varepsilon\ell H$ into integer slip $m_\ell$ and fractional residual $\Delta_\ell$:

$$\begin{aligned}
\delta(\ell)
&=\varepsilon\ell H = m_\ell + \Delta_\ell,\\
m_\ell
&=\operatorname{round}\!\big(\delta(\ell)\big)\in\mathbb{Z},
\qquad |\Delta_\ell|\le 0.5.
\end{aligned}$$

At sample $r$ within the frame, $r=0,\ldots,N-1$, the exact remote index is $(\ell H+r)(1+\varepsilon)=\ell H+r+m_\ell+\Delta_\ell+\varepsilon r$. The term $\varepsilon r$ is the additional drift since the frame began.

If drift within one window is small, hold the offset at its frame-start value $\delta(\ell)$ and approximate the remote index by $\ell H+r+m_\ell+\Delta_\ell$. Shift the read pointer by $+m_\ell$ samples to extract $x_q^{(\mathrm{slip})}[r]=x_q[\ell H+m_\ell+r]$, then approximate the remaining fractional shift $+\Delta_\ell$ on that frame. At $r=0$ the frame-start index agrees with the exact mapping.

Step 2 applies the DFT time-advance property to bin $k$ ($f_k = k f_s / N$) for $r \mapsto r + \Delta_\ell$:

$$\begin{aligned}
x_q^{(\mathrm{slip})}[r+\Delta_\ell]
&\approx e^{+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell}\,
  x_q^{(\mathrm{slip})}[r],\\
\tilde X_q[k,\ell]
&=X_q^{(\mathrm{slip})}[k,\ell]\,
  \exp\!\left(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell\right),
\end{aligned}$$

for $k = 0, 1, \ldots, N/2$ (conjugate-symmetric negative bins and real Nyquist bin). Reading both **plus signs** term by term:

- **First plus sign (read-pointer shift $+m_\ell$)**: Skips $1$ excess sample whenever $m_\ell$ increments for $\varepsilon > 0$ (or steps back for $\varepsilon < 0$), removing coarse integer sample drift at the ring buffer.
- **Second plus sign (phase factor $+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell$)**: When $\Delta_\ell = \delta(\ell) - m_\ell > 0$, the integer slip stopped short by $\Delta_\ell$ samples so positive phase advances it further; when rounding overshoots ($m_\ell > \delta(\ell)$), $\Delta_\ell < 0$ flips the exponent negative automatically, pulling the phase smoothly back to cancel $e^{-\mathrm{j}\frac{2\pi k}{N}\Delta_\ell}$.

Use this four-row double-plus-sign checklist when coding SRO estimation and WOLA compensation so sign flips never double the drift:

| Stage | Formula | Sign Convention When $\varepsilon > 0$ (Faster Remote Clock) |
|---|---|---|
| 1. Relative SRO definition | $\varepsilon = (f_{s,q} - f_s)/f_s$ | **Plus**: remote accumulates $+\varepsilon H$ extra samples per local hop |
| 2. Cross-PSD phase slope | $\hat G_{12} = \hat{\mathbb{E}}[X_1 X_2^*],\; \Delta\phi_k = +2\pi f_k\varepsilon H/f_s$ | **Plus**: WACD coherent search uses negative-exponent kernel $e^{-\mathrm{j}\frac{2\pi k}{N}\tau}$ |
| 3. Buffer whole-sample slip | $m_\ell = \operatorname{round}(\varepsilon\ell H)$, read pointer $+m_\ell$ | **Plus**: skips excess remote samples to strip integer drift |
| 4. Frequency fractional shift | $\tilde X_q[k,\ell] = X_q^{(\mathrm{slip})}[k,\ell]\exp(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell)$ | **Plus**: signed remainder $\Delta_\ell = \varepsilon\ell H - m_\ell \in [-0.5, 0.5]$ fine-tunes phase |

Plugging in $f_s = 16\,\mathrm{kHz}$, $N = 512$, $H = 256$, $\varepsilon = +100\,\mathrm{ppm} = 10^{-4}$, and bin $k = 64$ ($f_k = 2\,\mathrm{kHz}$) makes the hand-off concrete: at frame $\ell = 10$, $\delta(10) = 0.256$ gives $m_{10} = 0$ and $\Delta_{10} = +0.256$, applying phase $+\frac{2\pi\cdot 64}{512}(+0.256) = +0.064\pi \approx +0.201\,\mathrm{rad}$ ($+11.52^\circ$).

At frame $\ell = 20$, $\delta(20) = 0.512$ triggers $m_{20} = +1$ (skipping $1$ sample forward) and flips the residual to $\Delta_{20} = -0.488$, turning the phase factor to $-0.122\pi \approx -0.383\,\mathrm{rad}$ ($-21.96^\circ$) to pull the overshoot smoothly back.

The frame-start approximation requires $|\varepsilon|N\ll1$. At $N=512$ and $\varepsilon=100\,\mathrm{ppm}$, the omitted drift at the last sample ($r=511$) is $0.0511$ samples. Use samplewise resampling when the within-frame drift exceeds the phase-error budget. The signal must also be bandlimited below Nyquist. For $x[n]=(-1)^n$, taking the real part of the rotated Nyquist coefficient scales its amplitude by $\cos(\pi\Delta_\ell)$. At $|\Delta_\ell|=0.5$ it disappears because $\cos(\pi/2)=0$.

Why can blind DANSE collaborate without knowing device coordinates? Because DANSE estimates cross-channel covariances straight from synchronized recordings, absorbing node spacing and room reflections implicitly into second-order statistics. When a system also needs talker DOA or directional DASF-LCMV nulls, however, it must first run **node geometry self-localization**—via multi-source TDOA Multidimensional Scaling (MDS), or by finding the first zero crossing $f_0 = c / (2 d_{uv})$ of isotropic diffuse coherence $\operatorname{Re}\{\Gamma_{uv}(f)\} \approx \operatorname{sinc}(2f d_{uv}/c)$ to invert spacing $d_{uv} = c / (2 f_0)$. Wireless physical layers differ sharply in jitter, sync, and loss:

| Transport PHY / Protocol | Typical Payload & Coding | Latency & Jitter Profile | Clock Synchronization Capability | Loss Pattern & Waveform-Level Collaboration Fit |
|---|---|---|---|---|
| **BLE LE Audio** (LC3 / ISO / Auracast) | $\approx 16$–$320\,\mathrm{kbit/s}$ lossy LC3 frames; supports Broadcast Isochronous Streams (BIS) | $10$–$30\,\mathrm{ms}$ fixed isochronous intervals, low jitter | Isochronous sync anchors ($\sim$few to tens of $\mu\mathrm{s}$); cross-chip residual SRO often persists | Frame-level drops; suited to ultra-low-power wearable single-stream broadcasts, but lossy coding alters linear spectral phase so coherent post-decode fusion needs care |
| **Wi-Fi** (IEEE 802.11 CSMA/CA) | Tens to hundreds of $\mathrm{Mbit/s}$; carries uncompressed PCM16 / float streams | Channel contention induces $5$–$100\,\mathrm{ms}$ heavy random jitter and retransmission bursts | Relies on application-layer RTCP or TSF hardware timestamps; typically needs software SRO tracking | Bursty contiguous packet drops (tens of ms sample gaps); suited to high-bandwidth conference-table multi-device arrays with hard-deadline fallback policies |
| **UWB** (IEEE 802.15.4z) | Several to tens of $\mathrm{Mbit/s}$ (short-range impulse radio) | Sub-millisecond short frames, low jitter | Nanosecond-grade hardware timestamps and centimeter-grade Two-Way Ranging (TWR) | Combines accurate node self-ranging with tight clock anchoring; ideal auxiliary link for multi-node geometric calibration and synchronization |
| **Wired Ethernet AES67 / PTPv2** | A $48\,\mathrm{kHz}$ PCM24 channel uses $1.152\,\mathrm{Mbit/s}$ of audio payload before protocol overhead | Forwarding and receiver buffering depend on the switches and network load | PTPv2 supplies the time reference. Test the actual ADC sampling-clock lock and residual time offset | Measure late packets and drops against the playout deadline |

<a id="clock-recovery-recordings"></a>

#### Estimating and Reacquiring Clock Alignment in Three Phone Recordings

In ad-hoc recordings from independent phones, software observes only waveforms captured on each device's own clock. While a source stays stationary, repeated relative-delay measurements $d_i$ versus reference block center $n_i$ reveal the relative clock offset $\varepsilon = (f_d - f_s)/f_s$ as the linear slope.

**Reconciling cross-spectrum conjugation with inverse-DFT peak sign.** Equation (13-23) uses $\hat G_{12}[k] = \hat{\mathbb{E}}[X_1[k]X_2^*[k]] \propto e^{+\mathrm{j}\frac{2\pi k}{N} D}$ ($D = \tau_0 f_s + \varepsilon n > 0$ when the remote clock runs faster and needs a later read index), so WACD searches with a **negative-exponent** kernel $\sum_k \hat G_{12}[k] e^{-\mathrm{j}\frac{2\pi k}{N} d}$ to peak at $d = +D > 0$.

By contrast, inverse DFT (`irfft`) in standard GCC-PHAT uses a **positive-exponent** kernel $e^{+\mathrm{j}\frac{2\pi k}{N} d}$. To place the `irfft` peak at the exact same **positive** lag $d = +D > 0$ (matching Ch. 10's $\varepsilon = (f_d - f_s)/f_s > 0$), GCC-PHAT feeds the conjugate cross-spectrum $\hat G_{21}[k] = X_2[k]X_1^*[k] = \hat G_{12}^*[k] \propto e^{-\mathrm{j}\frac{2\pi k}{N} D}$. Flipping both the cross-spectrum conjugation and kernel exponent leaves the positive lag $d = +D$ strictly consistent.

On three-phone [LibriWASN 1.0.0](https://doi.org/10.5281/zenodo.7960972) recordings, the tracker splits channels into $8192$-sample blocks ($0.512\,\mathrm{s}$), finds $300$–$4000\,\mathrm{Hz}$ GCC-PHAT peaks within $\pm 128$ samples, and fits $d_i \approx b + \varepsilon n_i$ across up to $12$ recent valid peaks:

$$\hat{\varepsilon}=\operatorname{median}_{i<j}\frac{d_j-d_i}{n_j-n_i},
\qquad
\hat b=\operatorname{median}_i(d_i-\hat{\varepsilon}n_i).$$

Intercept $\hat b$ absorbs startup and propagation offsets, and linear interpolation samples the remote buffer at $m(n) = n + \hat b + \hat{\varepsilon}n$. Missing blocks, weak peaks, or residuals above $2$ samples drop the old fit and mute the remote branch until $4$ valid blocks arrive within $\pm 500\,\mathrm{ppm}$ (plus a $130$-sample read buffer).

Marking blocks $12$–$14$ missing forces re-estimation across blocks $15$–$18$. The first aligned output follows block $19$ plus the read buffer, $2.568\,\mathrm{s}$ after the gap. The table compares fixed-delay and block-updated residuals for synthetic data and a single-speaker LibriWASN200 excerpt spanning $25$ blocks of $8192$ samples. The room reverberation time was $T_{60}\approx200\,\mathrm{ms}$ ([dataset paper, §2](https://ris.uni-paderborn.de/download/48270/48483/SchTgbHaeb2023Final.pdf#page=1)).

| Input and reference clock | Median applied rate estimate (ppm) | Fixed-delay center residual RMS (samples) | Updated-delay center residual RMS (samples) |
|---|---:|---:|---:|
| Synthetic, remote set to $+100\,\mathrm{ppm}$ | $+99.73$ | $10.4637$ | $0.0336$ |
| Synthetic, remote set to $-75\,\mathrm{ppm}$ | $-74.86$ | $7.8231$ | $0.0287$ |
| LibriWASN, Pixel 6a relative to Pixel 7 | $+2.76$ | $0.3248$ | $0.0249$ |
| LibriWASN, Xiaomi relative to Pixel 7 | $-16.38$ | $1.4631$ | $0.1073$ |

On the synthetic pairs, waveform NMSE against clean truth drops from $1.883$ to $0.0105$ ($+100\,\mathrm{ppm}$) and from $1.824$ to $0.0108$ ($-75\,\mathrm{ppm}$). Because a moving talker also induces a gradual lag slope, two audio channels alone cannot separate motion from crystal drift.

On the same three-phone excerpt, open-source `paderwasn` `DynamicWACD` plus `compensate_sro` (estimating over the first $16$ blocks $\approx 8.19\,\mathrm{s}$ after the default $40$-pair $\approx 6.02\,\mathrm{s}$ warmup, and measuring post-SRC slope over blocks $16$–$23$) shows consistent drift removal:

| Input and reference clock | DWACD estimate (ppm) | Lag slope before compensation (ppm) | Lag slope after compensation (ppm) |
|---|---:|---:|---:|
| Synthetic, remote set to $+100\,\mathrm{ppm}$ | $+100.50$ | $+100.11$ | $-0.51$ |
| Synthetic, remote set to $-75\,\mathrm{ppm}$ | $-75.10$ | $-74.85$ | $+0.09$ |
| LibriWASN, Pixel 6a relative to Pixel 7 | $+3.21$ | $+4.00$ | $+0.08$ |
| LibriWASN, Xiaomi relative to Pixel 7 | $-15.16$ | $-15.51$ | $-1.68$ |

Both trackers bring all phone pairs within a few $\mathrm{ppm}$ of zero drift. In live playback buffers, packets can also arrive after the read head has passed them: public inter-site traces ([DUST](https://doi.org/10.5281/zenodo.12726671)) and local UDP deadline replays confirm that a small buffer (e.g., one packet length) cuts late-sample drops drastically while hard deadlines must discard late arrivals (recording timestamps, DUST trace tables, UDP replay logs, and DWACD activity-slice checks are archived in the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md)).

#### Quantization Error Bounds for PCM16 Remote Transport

Quantizing floating-point broadcasts to 16-bit PCM ($\Delta = 1/32768$) over wireless links obeys deterministic bounds across two architectures.

**Architecture 1 (per-microphone quantization)**: Quantizing each raw remote channel ($|e_m[n]| \le \Delta / 2$) before multiplying locally by remote block $\vec w_r$ obeys the triangle-inequality peak and mean-square bounds:

$$\begin{aligned}
|e_{\mathrm{link}}[n]|&\le\frac{\Delta}{2}\sum_{m}|w_{r,m}|,\\
\frac{1}{|\mathcal I|}\sum_{n\in\mathcal I}|e_{\mathrm{link}}[n]|^2
&\le\left(\frac{\Delta}{2}\sum_{m}|w_{r,m}|\right)^2.
\end{aligned}\tag{13-24}$$

For §13.7's remote block $\vec w_r = [4, -1]^\top / 13$, per-mic quantization gives peak bound $(\Delta / 2)(5/13) = 5\Delta / 26$.

**Architecture 2 (local scalar broadcast then quantization)**: Computing $z_2 = 2x_3 - \frac{1}{2}x_4$ in double precision first, quantizing once, and multiplying locally by $g_{12} = 2/13$ tightens the fused peak error bound to $(2/13)(\Delta / 2) = \Delta / 13 \approx 2.348 \times 10^{-6}$; reading back `remote_scalar_white.wav` measures $2.347 \times 10^{-6}$, strictly inside the bound ([E13-13](#e13-13)).

When auditing transport and alignment from 16-bit integer WAVs reloaded from disk (scaled by $32768$), reference $D[n]$ and fused output $Y[n]$ undergo independent rounding, so we evaluate measured normalized mean-square error over the exact integer-cycle interior window $\mathcal I = [1600, 30400)$ ($28800$ samples, $1.8\,\mathrm{s}$) without post-hoc gain or delay fitting:

$$\begin{aligned}
E_{\mathrm{PCM}}&=\sum_{n\in\mathcal I}(Y[n]-D[n])^2,\\
P_{\mathrm{ref}}&=\sum_{n\in\mathcal I}D[n]^2,\\
\mathrm{NMSE}_{\mathrm{PCM}}&=E_{\mathrm{PCM}}/P_{\mathrm{ref}}.
\end{aligned}\tag{13-25}$$

> **Companion Code, Synthetic Listening Audio, and Reproducibility**: Pure-NumPy kernels reside in [the distributed core solver](../codes/chapters/ch13/core/distributed.py), [the DASF and sync module](../codes/chapters/ch13/core/dasf_and_ptp.py), and [the distributed audio kernel](../codes/chapters/ch13/core/distributed_audio.py) (note that code passes row-arranged $\mathbf B = \mathbf T^H$). Run `.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check` to verify all $17$ deterministic $16\,\mathrm{kHz}$ multi-tone WAVs (isolating compression directions, PCM16 transport, clock SRC, and packet-drop fallback; for real-speech collaborative listening see Group G10 in §13.8) and [the standalone audio manifest](../codes/chapters/ch13/distributed_audio/MANIFEST.json) read-only.
>
> Clean references & mixtures: [Node 1 Ref](../codes/chapters/ch13/distributed_audio/reference_node1.wav) | [Node 2 Ref](../codes/chapters/ch13/distributed_audio/reference_node2.wav) | [4-Ch White Mix](../codes/chapters/ch13/distributed_audio/array_white.wav) | [4-Ch Correlated Mix](../codes/chapters/ch13/distributed_audio/array_correlated.wav).
>
> Collaborative compression & node outputs: [White Local Only](../codes/chapters/ch13/distributed_audio/local_node1.wav) | [White Centralized](../codes/chapters/ch13/distributed_audio/central_white.wav) | [White Lossless Compressed](../codes/chapters/ch13/distributed_audio/compressed_white.wav) | [Correlated Centralized](../codes/chapters/ch13/distributed_audio/central_correlated.wav) | [Correlated Adapted](../codes/chapters/ch13/distributed_audio/compressed_correlated.wav) | [Correlated Stale](../codes/chapters/ch13/distributed_audio/stale_correlated.wav) | [Correlated Centralized Node 2](../codes/chapters/ch13/distributed_audio/central_node2_correlated.wav).
>
> Transport quantization, clock drift & packet drops: [Remote Scalar](../codes/chapters/ch13/distributed_audio/remote_scalar_white.wav) | [PCM16-Link Fused](../codes/chapters/ch13/distributed_audio/transport_pcm16_white.wav) | [Clock Misaligned](../codes/chapters/ch13/distributed_audio/clock_misaligned_white.wav) | [Linear SRC Corrected](../codes/chapters/ch13/distributed_audio/clock_linear_corrected_white.wav) | [Packet Zero-Fill](../codes/chapters/ch13/distributed_audio/packet_zerofill_white.wav) | [Packet Local Fallback](../codes/chapters/ch13/distributed_audio/packet_local_fallback_white.wav).
>
> Full synthesis recipes, three-tier error breakdowns, three-phone LibriWASN recordings, upstream DWACD slices, DUST packet traces, and UDP replay commands are archived in the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md), [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md), and [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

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

**Solution.** By Eq. (13-5), $\vec r_{xd} = \mathbb{E}[\vec x d^*] = (1 - \mathrm{j})\vec a$, yielding $\vec w^\star = (1 - \mathrm{j})[2, 1, 4, -1]^\top / 13$, so $(\vec w^\star)^H\vec x$ conjugates $(1 - \mathrm{j})^*$ back to $(1 + \mathrm{j})$.

Reference power doubles to $|1 + \mathrm{j}|^2 = 2$, doubling absolute MSE to $4/13$ while keeping NMSE at $2/13$. Omitting conjugation rotates output phase by $90^\circ$; similarly, Node 2 targeting $d_2 = 2s$ has $4\times$ Node 1's absolute MSE yet identical NMSE. Companion code also verifies $[1, \mathrm{j}/2, 2, -1/2]^\top$ with $d = (\mathrm{j}/2)s$ (absolute MSE $1/26$, NMSE $2/13$).

<a id="e13-02"></a>
#### E13-02: Broadcast Rescaling Invariance of Effective Global Weights

**Problem.** Scale §13.7's remote broadcast filter $\vec f_2 = [2, -1/2]^\top$ by $\vec f'_2 = \gamma\vec f_2$ ($\gamma = 2\mathrm{j}$). Write the transformed broadcast and receiving coefficient, and state when norm normalization should not be applied blindly.

**Solution.** The new broadcast is $z'_2 = (\vec f'_2)^H\vec x_2 = \gamma^* z_2 = -2\mathrm{j}z_2$. Preserving $(g'_{12})^* z'_2 = g_{12}^* z_2$ requires $g'_{12} = g_{12} / \gamma$ together with recomputed local covariance in the new coordinates.

In exact arithmetic, conjugate TX scaling and reciprocal RX compensation cancel for any $\gamma \in \mathbb{C}\setminus\{0\}$, leaving $\vec w_{1,\mathrm{eff}}$ invariant. In finite precision, avoid dividing by zero on a silent broadcast and apply an energy floor rather than amplifying rounding noise.

<a id="e13-03"></a>
#### E13-03: True Round-Robin Updates and Stale Receiving Snapshots

**Problem.** Trace $1 \to 2 \to 1$ from $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$ on §13.9's white-noise model, listing broadcasts, local weights, and live effective global weights, and explain why Step 2 does not guarantee monotonic improvement everywhere.

**Solution.** The three active local solutions are $[4, 2, 8]^\top / 25$, $[8, -2, 25]^\top / 13$ (for $[x_3, x_4, z_1]^\top$), and $[2/13, 1/13, 1/2]^\top$.

Right after Step 2 switches Node 2 to $[8, -2]^\top / 13$, Node 1 still applies $g_1 = 8/25$, forming live effective weight $[52, 26, 64, -16]^\top / 325$ with MSE $23108/105625 \approx 0.219 > 0.160$ until Step 3 resolves Node 1 down to $2/13$. Companion code logs six snapshots on §13.8's correlated-noise model showing the same transient mismatch.

<a id="e13-04"></a>
#### E13-04: Finite Update Budgets Require Reporting Live Directions and Global Residuals

**Problem.** Under a budget of 1–3 sequential updates, how should distance to the centralized optimum be measured, and why is the active node's local residual insufficient?

**Solution.** The active node solves Eq. (13-8) exactly inside its compressed subspace, so its local residual is identically zero—hiding subspace mismatch and peers' stale receiving weights. Always recombine every node's cached weights with the **latest broadcasts** into $\vec w_{u,\mathrm{eff}}$, then evaluate true MSE via Eq. (13-3) and global residual $\epsilon_u$ via Eq. (13-22).

On §13.8's correlated-noise trajectory, sequential round-robin reaches $\max_u \epsilon_u < 10^{-8}$ in $14$ update rounds ($16$ cumulative solves including the $2$ initial local solves).

<a id="e13-05"></a>
#### E13-05: Simultaneous Versus Fixed Half-Step Relaxed Updates

**Problem.** On §13.8's correlated-noise model (same initialization as [E13-04](#e13-04)), compare full-step Simultaneous ($\alpha = 1$) and fixed half-step simplified Relaxed ($\alpha = 1/2$) updates, and explain whether $rS$-DANSE$^+$ theorems apply directly.

**Solution.** Both nodes solve against the same old broadcast snapshot each round and publish new broadcasts simultaneously (half-step relaxation blends old and new outbound filters $50/50$ while scoring cached receiving weights against the live broadcasts).

Driving $\max_u \epsilon_u < 10^{-8}$ takes $13$ rounds ($28$ cumulative solves) for $\alpha = 1$ and $38$ rounds ($78$ solves) for $\alpha = 1/2$, both converging to $8/69$. Because constant $\alpha = 1/2$ violates $\alpha_i \to 0$ in Eq. (13-15) and omits basis alignment $\mathbf G_{uu}^{i+1}$ in Eq. (13-14), $rS$-DANSE$^+$ convergence proofs do not certify this simplified variant universally.

<a id="e13-06"></a>
#### E13-06: Rank-Deficient Broadcast Under Two Simultaneous Targets

**Problem.** On Eq. (13-17), Node 1 targets both $s_1$ and $s_2$, yet Node 2 broadcasts only scalar sum $x_3 + x_4$. Find centralized vs. compressed MSEs and the minimal lossless fix.

**Solution.** Centralized 4-mic MMSE is $1/(1 + 3) = 1/4$ per source. Scalar $x_3 + x_4 = 2s_1 + n_3 + n_4$ cancels $s_2$ completely, achieving $1/4$ on $s_1$ while leaving $s_2$ at local $1/2$.

Adding difference stream $x_3 - x_4$ ($Q = 2$) satisfies column-space inclusion Eq. (13-16) so both columns of $\mathbf W_1^\star$ lie in $\operatorname{range}(\mathbf T_1)$, confirming that subspace inclusion matters more than raw rank.

<a id="e13-07"></a>
#### E13-07: Zero Broadcast and Safe Local Fallback

**Problem.** When a remote node sends an all-zero broadcast ($\vec f_2 = \vec 0$), what happens to $\tilde{\mathbf R}_1$, how should solvers fall back, and why does a zero broadcast not mean remote noise was removed?

**Solution.** All-zero $\vec f_2$ puts an all-zero column in $\mathbf T_1$, giving $\tilde{\mathbf R}_1 = \mathbf T_1^H\mathbf R_{xx}\mathbf T_1$ a zero row and column so it loses positive definiteness and turns singular.

Solvers detecting a zero broadcast should prune that channel and fall back cleanly to local MWF (returning $4/9$ on the white-noise benchmark). Zeroing a stream merely drops the link—removing remote speech and noise alike rather than enhancing speech.

<a id="e13-08"></a>
#### E13-08: Indefinite Matrices, Ill-Conditioning, and Diagonal Loading

**Problem.** Can a $2 \times 2$ symmetric matrix with diagonal $1$ and off-diagonal $2$ be a valid noise covariance? How does it differ from $\operatorname{diag}(1, 10^{-12})$? Is diagonal loading $\delta\mathbf I$ ($\delta > 0$, where $\delta$ locally denotes the Rule N6 loading $\varepsilon$ to avoid collision with the §13.15 sampling-rate offset $\varepsilon$) merely a numerical trick?

**Solution.** Matrix $\begin{bmatrix}1 & 2 \\ 2 & 1\end{bmatrix}$ has eigenvalues $3$ and $-1 < 0$ (indefinite, predicting negative power along $[1, -1]^\top$) and must be rejected as an upstream statistical error (such as §13.13's pairwise packet-drop bug). In contrast, $\operatorname{diag}(1, 10^{-12})$ is strictly positive definite yet ill-conditioned ($\kappa = 10^{12}$), amplifying estimation noise.

Solving $(\mathbf R_{xx} + \delta\mathbf I)\vec w = \vec r_{xd_u}$ minimizes regularized cost $J_u(\vec w) + \delta\|\vec w\|_2^2$ (physically injecting virtual white noise of variance $\delta$). Loading alters the objective, so reports must state units of $\delta$ and score loaded weights on unloaded Eq. (13-3) (illustrated in code for $\mathbf R_{nn} = \operatorname{diag}(1, 10^{-14}), \delta = 10^{-3}$).

<a id="e13-09"></a>
#### E13-09: Payload Bitrates Across PCM16, Float32, Complex64 Spectra, and Cast Modes

**Problem.** Compute $16\,\mathrm{kHz}$ mono payload bitrates for PCM16, `float32`, and one-sided `complex64` spectra ($N = 512, H = 256$), plus per-cycle packet counts on a 4-node full mesh under broadcast vs. unicast.

**Solution.** Using Eq. (13-21), single-stream payloads are $256000$, $512000$, and $1028000\,\mathrm{bit/s}$ (`complex64` totals $64$ bits for real + imaginary). Four nodes send $4$ packets/cycle via physical-layer broadcast versus $4 \times 3 = 12$ via unicast (excluding protocol headers).

Companion `resource_control` tests $H = 128$ (doubling frame rate to $2056000\,\mathrm{bit/s}$ per node). At $H = 256$ and odd $N = 511$, $256$ non-negative bins yield $1024000\,\mathrm{bit/s}$, and top bin $\frac{255}{511}f_s < f_s/2$ retains a nonzero imaginary part.

<a id="e13-10"></a>
#### E13-10: Per-Node RAM, Network-Wide RAM, and Cumulative Matrix Solves

**Problem.** Four 2-mic nodes each broadcast one stream, storing one single-bin `complex128` ($16$-byte) covariance. Compare per-node and total bytes against an 8-mic hub, and explain why outer round counts misrepresent solver cost.

**Solution.** Each node has $L_u = 2 + 3 = 5$, occupying $5^2 \times 16 = 400$ bytes/node and $1600$ bytes network-wide, versus $8^2 \times 16 = 1024$ bytes for one centralized $8 \times 8$ matrix (multiply by $2$ for both covariances and by $F$ bins). Per-device memory drops while aggregate memory rises due to replicated broadcasts.

For compute, one simultaneous round triggers $U$ solves while one sequential event triggers $1$ solve (plus initial local solves), so always compare cumulative linear-system solves.

<a id="e13-11"></a>
#### E13-11: Known SRO and Linear-Interpolation SRC Comparison

**Problem.** Compare synchronous remote broadcast, $+100\,\mathrm{ppm}$ drift, and known-rate linear-interpolation SRC. State the interpolation coordinate direction and why post-SRC NMSE can drop below synchronous $2/13$.

**Solution.** At remote rate $f_d = 16001.6\,\mathrm{Hz}$, remote sample $m$ sits at $m / f_d$; reconstructing local instant $n / 16000$ interpolates at $m = 1.0001 n$, requiring $32004$ remote samples for $32000$ outputs (matching stateful $257$-sample chunking sample for sample).

Steady float NMSE drops from $0.351$ (misaligned) to $0.136$ after linear SRC—below synchronous $2/13 \approx 0.154$. Two-point linear interpolation has squared gain $1 - 4\mu_n(1 - \mu_n)\sin^2(\Omega_{\mathrm{d}}/2)$, attenuating $2900/3500\,\mathrm{Hz}$ noise more than the target and altering post-SRC $\mathbf R_{nn}$ rather than violating Wiener optimality.

<a id="e13-12"></a>
#### E13-12: Matching Denominators Across Packet-Drop Gap Strategies

**Problem.** Over a $5$-packet ($800$-sample) dropout inside the steady window, hand-calculate in-gap and full $28800$-sample average MSE for zero-fill (fixed weights) vs. local 2-mic MWF fallback, and explain why both metrics are needed.

**Solution.** First compute analytical error inside the $800$-sample gap:

1. **Zero-fill under unchanged weights**: Effective weight truncates to $[2, 1, 0, 0]^\top / 13$, dropping target gain to $5/26$. Distortion jumps to $(1 - 5/26)^2 = 441/676$ plus local noise $5/169 = 20/676$, giving in-gap MSE $461/676 \approx 0.682$ (PCM $0.682$).
2. **Explicit fallback to local 2-mic MWF**: Switching to $[4, 2, 0, 0]^\top / 9$ holds in-gap MSE at $4/9 \approx 0.444$ (PCM $0.444$), clearly outperforming zero-fill.

With gap fraction $\eta = 800 / 28800 = 1/36$, full-window float average $(1 - \eta)(2/13) + \eta J_{\mathrm{gap}}$ gives $0.169$ versus $0.162$. Long averages dilute short dropouts, so report full-window and in-gap metrics side by side on the same denominator.

<a id="e13-13"></a>
#### E13-13: PCM16 Remote Transport Error Bounds and Three-Tier Steady-Window Reconciliation

**Problem.** (1) Encode scalar broadcast $z_2 = 2x_3 - x_4 / 2$ to 16-bit WAV ($\Delta = 1/32768$), reload it, and fuse via receiving weight $2/13$: compare its peak link-error bound and measured value against quantizing both remote mics individually; (2) explain why Fig. 65's analytical, float, and disk PCM ratios $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$ (Eq. (13-25)) agree closely without being bit-identical.

**Solution.** (1) Forming $z_2$ first and rounding once bounds broadcast error by $\Delta / 2$; multiplying by $2/13$ tightens the peak fused error bound to $(2/13)(\Delta / 2) = \Delta / 13 \approx 2.348 \times 10^{-6}$ (measured: $2.347 \times 10^{-6}$). Quantizing each remote mic separately before applying $[4, -1]^\top / 13$ widens Eq. (13-24)'s peak bound to $(5/13)(\Delta / 2) = 5\Delta / 26$.

(2) The three tiers serve distinct purposes: analytical fractions reflect exact covariances ($2/13 \approx 0.153846$, $8/69 \approx 0.115942$); `float64` matches to over ten digits because $28800$ samples span exact integer cycles of every carrier; disk PCM read-back ($0.153852$, $0.115945$, $0.153858$) captures independent 16-bit rounding of $D[n]$ and $Y[n]$ and keeps link quantization separate from final WAV quantization.

<a id="e13-14"></a>
#### E13-14: Divergence Counterexample Under Unrelaxed Jacobi Coupling

**Problem.** On $3 \times 3$ SPD $\mathbf R = 0.1\mathbf I_3 + 0.9\,\vec 1\vec 1^\top$ with $\vec r = [1, 1, 1]^\top$, compare $\vec w^{i+1} = \vec w^i + \alpha\vec\rho^i$ ($\vec\rho^i = \vec r - \mathbf R\vec w^i$) from $\vec 0$ at $\alpha = 1$ vs. $\alpha = 1/2$.

**Solution.** Eigenvalues $2.8, 0.1, 0.1 > 0$ confirm SPD with exact solution $\vec w^\star = \frac{5}{14}[1, 1, 1]^\top$. Error $\vec e^i = \vec w^i - \vec w^\star$ obeys $\vec e^{i+1} = (\mathbf I_3 - \alpha\mathbf R)\vec e^i$, converging iff $\max_\lambda |1 - \alpha\lambda| < 1$, i.e., $0 < \alpha < 2/2.8 = 5/7$.

At unrelaxed Jacobi $\alpha = 1$, mode $2.8$ scales error by $1 - 2.8 = -1.8$, oscillating wildly ($1, -0.8, 2.44, -3.392, \ldots$). At $\alpha = 1/2 < 5/7$, factor $-0.4$ converges smoothly to $5/14$, illustrating why simultaneous blockwise minimization can diverge (nonlinear subspace updates in DANSE obey Eq. (13-15)).

<a id="e13-15"></a>
#### E13-15: Auditing the Three Step-Size Conditions of $rS$-DANSE$^+$

**Problem.** Test $1/(i + 1)$, $1/2$, $2^{-i-1}$, and $1/(i + 1)^2$ ($i = 0, 1, 2, \ldots$) against Eq. (13-15), and note whether Eq. (13-15) suffices without $\mathbf G_{uu}^{i+1}$.

**Solution.** Checking $\alpha_i \in (0, 1]$, $\lim_{i\to\infty}\alpha_i = 0$, and $\sum_{i=0}^\infty \alpha_i = \infty$:

1. **Harmonic $1/(i + 1)$**: **passes all three** (dyadic blocks $[2^j, 2^{j+1}-1]$ each sum $\ge 1/2$, so the series diverges);
2. **Constant $1/2$**: fails $\alpha_i \to 0$;
3. **Geometric $2^{-i-1}$**: sums to $1 < \infty$, stalling from distant initializations;
4. **Inverse-square $1/(i + 1)^2$**: sums to $\pi^2 / 6 < \infty$, failing divergence.

Equation (13-15) must pair with basis alignment $\mathbf G_{uu}^{i+1}$ in Eq. (13-14), $\mathbf R_{xx} \succ 0$, and $Q = S$; harmonic steps alone do not certify simplified Eq. (13-13).

<a id="e13-16"></a>
#### E13-16: Directed Message Trace for Tree Same-Sample In-Network Summation

**Problem.** On chain $1 \leftrightarrow 2 \leftrightarrow 3$ rooted at Node $1$ with same-sample scalars $z_1 = 1, z_2 = 2, z_3 = 3$, list all directed up-cast and down-cast messages, compute each peer sum, and note the effect of link drops or stale frames.

**Solution.** $2(U - 1) = 4$ directed link messages complete network-wide summation:

- **Up-cast to root**: leaf $3 \to 2$ sends $3$; Node $2$ adds its own $2$ and sends $5$ along $2 \to 1$; Root $1$ adds its own $1$ to form $z_{\mathrm{sum}} = 6$.
- **Down-cast from root**: Root $1$ sends $6$ along $1 \to 2$; Node $2$ forwards $6$ along $2 \to 3$.

Subtracting own $z_u$ yields exact peer sums $5, 4, 3$. A broken link drops an entire subtree, and mixing unaligned frames breaks the synchronous linear model (full TI-DANSE adds §13.11's transmitter normalization).

<a id="e13-17"></a>
#### E13-17: Cross-Checking GEVD Whitening Against Direct MWF

**Problem.** On Eq. (13-19) ($\mathbf R_{nn}$ diagonals $1$, off-diagonals $1/2$) and $\vec a = [1, 2]^\top$, find both whitened eigenvalues, verify GEVD reconstruction against direct MWF, and explain why pruning $\lambda_2 = 1$ is lossless.

**Solution.** From $\mathbf R_{nn}^{-1}\vec a = [0, 2]^\top$ ($q = 4$), whitened $\vec b = \mathbf R_{nn}^{-1/2}\vec a$ has $\|\vec b\|_2^2 = 4$, giving principal eigenvalue $\lambda_1 = 5$ along $\vec b$ and pure-noise eigenvalue $\lambda_2 = 1$ along the orthogonal mode.

Because the true target is rank $1$, pruning $\lambda_2 = 1$ is lossless. Direct dry-source MWF yields $\vec w^\star = [0, 2/5]^\top$ (distortion $(4/5 - 1)^2 = 1/25$ plus noise $4/25$, totaling $1/5$).

In code, form symmetric $\mathbf G_n = \mathbf R_{nn}^{1/2}$ from eigenvalues $(3/2, 1/2)$, map $\vec q_j = \mathbf G_n^{-1}\vec v_j$, and verify $\vec q_i^H\mathbf R_{nn}\vec q_j = \delta_{ij}$, $\mathbf R_{xx}\vec q_j = \lambda_j\mathbf R_{nn}\vec q_j$, and:

$$\hat{\mathbf R}_{ss}=(\lambda_1-1)\mathbf G_n\vec v_1\vec v_1^H\mathbf G_n=\vec a\vec a^\top.$$

<a id="e13-18"></a>
#### E13-18: Transforming Statistics into Consistent Coordinates After a Broadcast Version Switch

**Problem.** Two single-mic nodes observe $x_1 = s + n_1, x_2 = s + n_2$ ($d = s$; zero-mean uncorrelated unit-variance $s, n_1, n_2$). Old input is $\vec y = [x_1, x_2]^\top$; after Node 2 doubles broadcast gain, new input becomes $\vec y' = [x_1, 2x_2]^\top$. Hand-calculate: (1) old and new covariances, cross-correlations, and optimal weights; (2) mixed weight and true MSE when averaging old and new statistics $50/50$ untransformed; (3) lossless reuse via §13.13 Eq. (13-20) vs. an irreversible subspace switch.

**Solution.** Applying §13.13 Eq. (13-20) ($\vec y' = \mathbf C\vec y, \mathbf R' = \mathbf C\mathbf R\mathbf C^H, \vec p' = \mathbf C\vec p, \vec h' = \mathbf C^{-H}\vec h$) with $\mathbf C = \operatorname{diag}(1, 2)$ in four steps:

**Step 1: Exact benchmarks in old and new coordinates.**

$$\begin{aligned}
\mathbf R_0&=\begin{bmatrix}2 & 1\\1 & 2\end{bmatrix},\qquad
\vec p_0=[1,\;1]^\top,\\
\mathbf R_1&=\mathbf C\mathbf R_0\mathbf C^H
=\begin{bmatrix}2 & 2\\2 & 8\end{bmatrix},\\
\vec p_1&=\mathbf C\vec p_0=[1,\;2]^\top.
\end{aligned}\tag{13-26}$$

Old optimum is $\vec h_{\mathrm{old}}^\star = [1/3, 1/3]^\top$; new optimum solves $2h'_1 + 2h'_2 = 1, 2h'_1 + 8h'_2 = 2$ to give $\vec h_{\mathrm{new}}^\star = [1/3, 1/6]^\top = \mathbf C^{-H}\vec h_{\mathrm{old}}^\star$, mapping back to identical physical weight $[1/3, 1/3]^\top$ on $[x_1, x_2]^\top$.

**Step 2: Unconverted $50/50$ statistical mixing.** Averaging $(\mathbf R_0, \vec p_0)$ and $(\mathbf R_1, \vec p_1)$ directly gives $\vec h_{\mathrm{mix}} = [u, v]^\top$:

$$\begin{aligned}
\mathbf R_{\mathrm{mix}}&=\frac{\mathbf R_0+\mathbf R_1}{2}
=\begin{bmatrix}2 & 3/2\\3/2 & 5\end{bmatrix},\\
\vec p_{\mathrm{mix}}&=\frac{\vec p_0+\vec p_1}{2}
=[1,\;3/2]^\top,\\
2u+\tfrac{3}{2}v&=1,\qquad
\tfrac{3}{2}u+5v=\tfrac{3}{2}.
\end{aligned}\tag{13-27}$$

Eliminating $u$ yields $(31/8)v = 3/4 \Rightarrow v = 6/31, u = 11/31$. Although $\mathbf R_{\mathrm{mix}} \succ 0$ ($\det = 31/4 > 0$) triggers no solver warning, applying $[11/31, 6/31]^\top$ to $[x_1, 2x_2]^\top$ skews the physical weight to $[11/31, 12/31]^\top$.

**Step 3: Exact physical MSE penalty.** On $[x_1, x_2]^\top$ ($H = w_1 + w_2$):

$$\begin{aligned}
J_{\mathrm{correct}}&=\left(\frac{2}{3}-1\right)^2+\frac{2}{9}
=\frac{1}{9}+\frac{2}{9}=\frac{1}{3},\\
H_{\mathrm{mix}}&=\frac{11+12}{31}=\frac{23}{31},\\
J_{\mathrm{mix}}&=(H_{\mathrm{mix}}-1)^2+\frac{11^2+12^2}{31^2}\\
&=\frac{64+265}{961}=\frac{329}{961},\\
\Delta J&=J_{\mathrm{mix}}-J_{\mathrm{correct}}
=\frac{329}{961}-\frac{1}{3}=\frac{26}{2883}>0.
\end{aligned}\tag{13-28}$$

Unconverted averaging inflates MSE by $\Delta J = \frac{26}{2883} \approx 0.00902$.

**Step 4: Coordinate transform vs. irreversible subspace switch.** Applying Eq. (13-20) first maps $\mathbf C\mathbf R_0\mathbf C^H = \mathbf R_1$ and $\mathbf C\vec p_0 = \vec p_1$, so averaging recovers $(\mathbf R_1, \vec p_1)$ and $J_{\mathrm{correct}} = 1/3$ losslessly.

By contrast, switching from $\vec y = [x_1, x_2]^\top$ to $\vec y' = [x_1, x_3]^\top$ maps $[0, 0, 1]^\top$ from $\vec y = \vec 0$ to $\vec y' = [0, 1]^\top \ne \vec 0$, which no $2 \times 2$ matrix $\mathbf C$ can represent; fresh frames are required (verify via `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-18`).

<a id="e13-19"></a>
#### E13-19: AES67/PTPv2 Sub-Microsecond Sync Budget Versus Software SRO-DANSE

**Problem.** Consider a two-node system with $f_s = 48\,\mathrm{kHz}$ at an analysis frequency of $f = 2.4\,\mathrm{kHz}$.

(1) In the wired AES67 / IEEE 1588 PTPv2 system, assume the ADC sample clocks at both nodes are locked to the same master clock ($\varepsilon = 0$). Each node has a fixed offset bounded by $|\tau_u| \le \tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s}$. Compute the sampling period $T_s$, the worst-case opposing phase offset $\phi_{\max}$, and the power loss and normalized complex waveform error power of the equal-weight sum $\hat s = \frac{1}{2}(1 + e^{-\mathrm{j}\phi_{\max}})s$ relative to node 1.

(2) The wireless nodes have free-running clocks with relative SRO $\varepsilon = 100\,\mathrm{ppm}$. Assume equal target amplitudes and phases at the start. Compute the slip rate, $1$-sample slip period, phase rate, first $180^\circ$ null time $t_{\mathrm{null}}$ of the equal-weight sum, and per-hop steps at $N = 1024, H = 512$.

**Solution.** Two-step budget calculation:

**Step 1: AES67 / PTPv2 static hardware-locked budget.** $T_s = 1 / 48000\,\mathrm{s} = 125 / 6\,\mu\mathrm{s} \approx 20.833\,\mu\mathrm{s}$. Single-node $\tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s} = 0.048\,T_s$ shifts $2.4\,\mathrm{kHz}$ by $0.864^\circ$ ($0.0048\pi\,\mathrm{rad}$).

Worst-case opposing skew $|\Delta\tau_{12}| = 2\,\mu\mathrm{s} = 0.096\,T_s$ with $H = (1 + e^{-\mathrm{j}\phi_{\max}})/2$ gives:

$$\begin{aligned}
\phi_{\max}&=4\pi f\tau_{\mathrm{PTP}}
=0.0096\pi\,\mathrm{rad}\approx 1.728^\circ,\\
|H|^2&=\cos^2(\phi_{\max}/2)\approx 0.99977262,\\
|H-1|^2&=\sin^2(\phi_{\max}/2)\approx 2.2738\times 10^{-4}.
\end{aligned}\tag{13-29}$$

Power attenuation is $-10\log_{10}|H|^2 \approx 0.000988\,\mathrm{dB}$. The normalized complex waveform error power relative to node 1 is $|H-1|^2$, or $10\log_{10}|H-1|^2\approx -36.43\,\mathrm{dB}$. Both values are constant under the assumed equal clock rates and fixed offsets.

**Step 2: Free-running $100\,\mathrm{ppm}$ drift.** At $\varepsilon = 10^{-4}$, slip rate is $f_s\varepsilon = 4.8\,\text{samples/s}$ ($1$ sample every $t_{\mathrm{slip}} = 5/24\,\mathrm{s} \approx 0.208\,\mathrm{s}$), rotating $2.4\,\mathrm{kHz}$ phase at $86.4^\circ/\mathrm{s}$. Under WOLA ($N = 1024, H = 512$):

$$\begin{aligned}
t_{\mathrm{null}}&=\frac{1}{2f\varepsilon}
=\frac{25}{12}\,\mathrm{s}\approx 2.083333\,\mathrm{s},\\
\Delta m_{\mathrm{hop}}&=H\varepsilon=0.0512,\\
\Delta\phi_{\mathrm{hop}}&=360^\circ f(H/f_s)\varepsilon\\
&=0.9216^\circ.
\end{aligned}\tag{13-30}$$

Uncompensated $100\,\mathrm{ppm}$ nulls $2.4\,\mathrm{kHz}$ in $2.08\,\mathrm{s}$. With the integer-slip and fractional compensation scheme in §13.15, the uncompensated phase advances by $0.9216^\circ$ per hop. The read pointer slips by one sample every $19.53$ frames on average, and the per-bin phase compensates the remaining fractional offset (verify via `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-19`).

<a id="e13-20"></a>
#### E13-20: Unified DASF Subspaces: When Distributed MWF, MVDR, GEVD, and LCMV Align Versus Diverge

**Problem.** On §13.8's 4-mic correlated-noise model ($\vec a = [1, 1/2, 2, -1/2]^\top, \phi_s = 1, \mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8, q = 61/8$), verify via §13.12's DASF framework:

(1) Centralized MWF, MVDR ($\vec a^\top\vec w = 1$), and unit-noise-norm principal GEVD are collinear and simultaneously lossless under $z_2 = 11x_3 - 24x_4$; (2) with null $\vec b = [0, 1, 1, 0]^\top$ ($\mathbf C = [\vec a, \vec b], \vec f = [1, 0]^\top, P = 2$), find centralized $P_{n,\mathrm{LCMV}}^\star$ vs. stale-broadcast $P_{n,\mathrm{stale}}$; (3) with $\vec c_3 = [0, 0, 0, 1]^\top$ ($P = 3$), explain $R = 1$ ($L_u = 3$) lockup vs. $R = 2$ unlocking.

**Solution.** Three-stage hand calculation:

**Stage 1: Shared 1D broadcast under rank-one single source.** Let $\vec v_0 = [25, 4, 11, -24]^\top = 8\mathbf R_{nn}^{-1}\vec a$: centralized MWF is $\vec v_0 / 69$ (MSE $8/69$), MVDR is $\vec v_0 / 61$ (noise $8/61 \approx 0.131$), and principal GEVD is $\vec v_0 / (2\sqrt{122})$ ($\lambda_{\max} = 69/8$). Under $z_2 = 11x_3 - 24x_4$ ($\tilde{\vec a}_1 = [1, 1/2, 34]^\top$), local MWF $[25, 4, 1]^\top/69$, MVDR $[25, 4, 1]^\top/61$, and GEVD all lift via $\mathbf T_1$ with zero error.

**Stage 2: Dual-constraint LCMV subspace shift.** Solving $\mathbf R_{nn}\vec u_b = \vec b$ gives $\mathbf R_{nn}^{-1}\vec b = [-5, 8, 9, 4]^\top / 8$. Gram matrix $\mathbf M = \mathbf C^\top\mathbf R_{nn}^{-1}\mathbf C$ has $M_{11} = 61/8, M_{12} = 15/8, M_{22} = 17/8$ ($\det(8\mathbf M) = 812 = 4\times 203$), giving $\vec\mu = \mathbf M^{-1}\vec f = \frac{2}{203}[17, -15]^\top$ and centralized optimum:

$$\begin{aligned}
\vec w_{\mathrm{LCMV}}^\star
&=\frac{1}{203}[125,\;-13,\;13,\;-117]^\top,\\
P_{n,\mathrm{LCMV}}^\star
&=\frac{34}{203}\approx 0.167488.
\end{aligned}\tag{13-31}$$

Checking $\vec a^\top\vec w_{\mathrm{LCMV}}^\star = 1$ and $\vec b^\top\vec w_{\mathrm{LCMV}}^\star = 0$ shows remote block $\frac{13}{203}[1, -9]^\top \nparallel [11, -24]^\top$.

Under stale $z_2 = 11x_3 - 24x_4$, $\tilde{\mathbf C}_1$ has columns $[1, 1/2, 34]^\top$ and $[0, 1, 11]^\top$ with $\tilde{\mathbf R}_{nn,1}$ entries $R_{11} = R_{22} = 1, R_{13} = -17, R_{33} = 697$. Eliminating $h_2 = -11h_3$ and $h_1 = 1 - \frac{57}{2}h_3$ reduces noise to $1 - 91h_3 + \frac{10397}{4}h_3^2$, minimized at $h_3^\star = 182/10397$ ($\vec h_{\mathrm{stale}} = [5210, -2002, 182]^\top / 10397$):

$$\begin{aligned}
P_{n,\mathrm{stale}}
&=1-\frac{91^2}{10397}
=\frac{2116}{10397}\approx 0.203520,\\
P_{n,\mathrm{stale}}-P_{n,\mathrm{LCMV}}^\star
&=\frac{76050}{2110591}>0.
\end{aligned}\tag{13-32}$$

Because $L_u = 3 > P = 2$ leaves $1$ optimization DOF, sequential DASF-LCMV descends monotonically back to $34/203$.

**Stage 3: $P = 3 = L_u$ lockup vs. $R = 2$ unlocking.** Adding $\vec c_3 = [0, 0, 0, 1]^\top$ ($\vec f_3 = [1, 0, 0]^\top$) gives centralized $[34, -26, 26, 0]^\top / 73$ (noise $196/365 \approx 0.537$). At $R = 1$ ($L_u = 3 = P$, zero free DOFs), from $[1, 0]^\top$ and $[11, -24]^\top$, constraints lock weights permanently at $[1, 0, 0, 0]^\top$ (noise $1.0$); setting $R = 2$ ($L_u = 4 > 3$) unlocks $196/365$ on Pass 1 (verify via `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-20`).

<a id="e13-21"></a>
#### E13-21: DWACD-Inspired Two-Window Cross-Spectrum Slope Estimation and Activity Gating

This synthetic exercise isolates the drift phase slope and known activity gating of two-window cross-spectrum estimation (omitting DWACD's coherence normalization and recursive state; for post-estimation resampling and packet-gap reacquisition, see the [three phone recordings in §13.15](#clock-recovery-recordings)).

**Problem.** Following §13.15 Eq. (13-23) ($\hat G_{12}[k,\ell] = \hat{\mathbb{E}}[X_1[k,\ell]\,X_2^*[k,\ell]]$), set $f_s = 16\,\mathrm{kHz}, N = 512, H = 256$ ($16\,\mathrm{ms}$), $\varepsilon = +100\,\mathrm{ppm} = 10^{-4}$, and static TDOA $\tau_0 = 1.75$ samples. Using two segments of length $L_w = 100$ frames separated by $B = 200$ frames ($3.2\,\mathrm{s}$) across $k \in [16, 128]$ ($500$–$4000\,\mathrm{Hz}$), form $P[k] = \bar G_{12}^{(2)}[k]\big(\bar G_{12}^{(1)}[k]\big)^*$:

(1) Compute cumulative drift $\Delta n_{\mathrm{true}}$, slope $\alpha_{\mathrm{true}}$, endpoint phases, and intra-frame drift $|\varepsilon| N$, explaining why coherent peak search avoids $2\pi$ wrapping at $k = 128$; (2) with coherent active speech ($P_s = 100, P_n = 1$) and uncorrelated silence or local bursts (seed `13021`, $20$ trials), compare **jointly active gated two-window estimation** against **ungated averaging** across symmetric/asymmetric silence and local bursts.

**Solution.** Verify in three steps:

**Step 1: Closed-form drift, phase slope, and search range.** Over $B = 200$ frames ($B H = 51200$ samples $= 3.2\,\mathrm{s}$):

$$\begin{aligned}
\Delta n_{\mathrm{true}} &= \varepsilon B H = 10^{-4}\times 200\times 256 = 5.12\ \text{samples},\\
\alpha_{\mathrm{true}} &= \frac{2\pi}{N}\Delta n_{\mathrm{true}} = \frac{2\pi}{512}\times 5.12 = 0.02\pi \approx 0.062832\ \mathrm{rad/bin}.
\end{aligned}$$

Endpoint phases $\phi(16) = 0.32\pi \approx 1.005\,\mathrm{rad}$ and $\phi(128) = 2.56\pi \approx 8.042\,\mathrm{rad}$ cross $\pi$, while adjacent bins step by $0.02\pi \ll \pi$. Because Eq. (13-23) cancels static $\tau_0$ in $P[k]$, coherent peak search maximizes:

$$\widehat{\Delta n} = \arg\max_{\tau}\operatorname{Re}\!\left\{\sum_{k=16}^{128} P[k]\,e^{-\mathrm{j}\frac{2\pi k}{N}\tau}\right\}, \qquad \hat\varepsilon = \frac{\widehat{\Delta n}}{B H}.$$

The integer frequency bins make the objective repeat every $N=512$ samples. With adjacent bins and the ideal phase ramp above, $[-256,256)$ selects one period. The code scans $[-15,15]$ samples and refines the peak with golden-section search. The useful range also depends on within-window coherence and which bins retain signal.

For a window of $L_w$ equally weighted coherent frames, averaging retains the fraction $|A_k|$ of the cross-spectrum magnitude, where $A_k=L_w^{-1}\sum_{j=0}^{L_w-1}e^{\mathrm{j}2\pi k\varepsilon Hj/N}$. The first nonzero-drift cancellation occurs at $L_w H|\varepsilon|=N/k$. At $4\ \mathrm{kHz}$, the first null occurs at $|\Delta n|=8$ samples between the two windows ($156.25\ \mathrm{ppm}$). Other bins can still contribute. At $100\ \mathrm{ppm}$ the bin retains about $45\%$ of its magnitude in each window.

Check drift within a single STFT frame separately. At $100\ \mathrm{ppm}$, $|\varepsilon|N=0.0512$ samples, which can be checked against the phase-error budget in §13.15. At $256$ samples of drift between windows, it reaches $2.56$ samples per frame and invalidates the WOLA approximation that holds the shift fixed within each frame.

**Step 2: Symmetric vs. asymmetric silence and centroid bias.** Under symmetric $60\%$ speech + $40\%$ quiet silence (first $60$ frames active in both segments), jointly active gated two-window estimation recovers $+100.062\,\mathrm{ppm}$ ($20$-trial RMSE $0.265\,\mathrm{ppm}$); flipping conjugation to $\hat{\mathbb{E}}[X_1^* X_2]$ negates the estimate to $-100.062\,\mathrm{ppm}$.

When silence breaks symmetry—Segment 1 active on frames $0$–$59$ (centroid $29.5$) and Segment 2 on $240$–$299$ (centroid $269.5$)—true speech separation stretches to $240$ frames instead of $B = 200$. Jointly active gated estimation pairs the $20$ frames exactly $B = 200$ apart to stay at $+99.905\,\mathrm{ppm}$ ($20$-trial RMSE $0.129\,\mathrm{ppm}$), whereas ungated averaging divides the drift over $240$ frames by the nominal $B=200$, producing about $+20\%$ bias in this case ($+120.077\,\mathrm{ppm}$, RMSE $19.955\,\mathrm{ppm}$).

When gating each window independently, compute the weighted active-frame centroids on the reference sampling timeline and use their separation to convert drift to SRO. For contiguous, equally weighted active frames, the phase in this model follows the centroid below the averaging kernel's first null. With asymmetric weights, the centroid is an approximation when the phase changes little across the window.

**Step 3: Cross-PSD SNR collapse under uncorrelated local bursts.** High-variance local noise during pauses swamps ungated averaging and collapses mean Magnitude-Squared Coherence (MSC) across all four regimes:

| Regime ($\varepsilon = +100\,\mathrm{ppm}$) | Strategy | Analytic Cross-PSD SNR (dB) | Single-Trial $\hat\varepsilon$ (ppm) | Mean MSC | Phase RMSE (rad) | 20-Trial RMSE (ppm) |
|---|---|---|---|---|---|---|
| Symmetric $60\%$ speech + $40\%$ silence | Jointly gated | $+16.913$ | $+100.062$ | $0.8198$ | $0.0784$ | $0.265$ |
| Asymmetric $60\%$ speech + $40\%$ silence | Gated / Ungated | $+12.835$ / $+16.913$ | $+99.905$ / $+120.077$ | $0.9618$ / $0.8118$ | $0.0560$ / $0.9982$ | $0.129$ / $19.955$ |
| $60\%$ speech + $40\%$ local bursts ($25 P_s$) | Gated / Ungated | $+16.913$ / $-9.209$ | $+99.654$ / $+105.751$ | $0.8239$ / $0.0270$ | $0.0977$ / $1.7628$ | $0.141$ / $223.156$ |
| $20\%$ speech + $80\%$ local bursts ($10 P_s$) | Gated / Ungated | $+12.835$ / $-13.110$ | $+99.894$ / $-86.643$ | $0.9623$ / $0.0121$ | $0.0582$ / $1.7657$ | $0.135$ / $207.738$ |

Under both burst regimes, ungated cross-PSD SNR plunges by $\approx 26\,\mathrm{dB}$, mean MSC collapses to $0.012$–$0.027$, and $20$-trial RMSE jumps to $207.7$–$223.2\,\mathrm{ppm}$. Jointly active gated two-window estimation keeps single-trial error under $0.35\,\mathrm{ppm}$ and $20$-trial RMSE within $0.13$–$0.27\,\mathrm{ppm}$ across all four regimes (verify via `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-21`).

<a name="sec-13-17"></a>

### 13.17 Primary References and Further Reading

The following references and technical specifications underpin this chapter's distributed compressed-subspace theory, topology-independent extensions, sampling-rate-offset compensation, and streaming implementation boundaries:

- Bertrand, A. & Moonen, M., *Distributed Adaptive Node-Specific Signal Estimation in Fully Connected Sensor Networks — Part I: Sequential Node Updating* (*IEEE Transactions on Signal Processing* 58(10), 5277–5291, 2010; [Technical Report 09-65](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)) and *Part II: Simultaneous and Asynchronous Node Updating* (*IEEE Transactions on Signal Processing* 58(10), 5292–5306, 2010; [Technical Report 09-178](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)). Part I derives sequential updates. Part II presents simultaneous $rS$-DANSE$^+$ and asynchronous $rA$-DANSE$^+$ with basis alignment. [§13.10](#sec-13-10) explains the per-iteration solvability required for the former and gives a sparse-update counterexample for the latter with global step sizes.
- Bertrand, A. et al., IWAENC 2010 ([author PDF](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)): §§II-C and III detail online WOLA framing ($\sqrt{\text{Hann}}$ overlap), exponential covariance updates, and frequency-domain SDW-MWF implementation details.
- Szurley, J., Bertrand, A., & Moonen, M., *Topology-Independent Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*, *IEEE Transactions on Signal and Information Processing over Networks* 3(1), 130–144, 2017 ([Technical Report 15-87](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)): introduces TI-DANSE via tree-based in-network summation and transmitter inverse-transform coordinate normalization $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$ with convergence proofs.
- Serizel, R., Moonen, M., Van Dijk, B., & Wouters, J. (2014) and Hassani, A., Bertrand, A., & Moonen, M., *GEVD-Based Low-Rank Approximation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*, 2016 ([author manuscript](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)): derive noise-whitened GEVD low-rank target covariance reconstruction and sequential GEVD-DANSE convergence analysis.
- Didier, P., van Waterschoot, T., Doclo, S., & Moonen, M., *Sampling Rate Offset Estimation and Compensation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Acoustic Sensor Networks*, *IEEE Open Journal of Signal Processing* 4, 71–79, 2023 ([arXiv:2211.02489v2](https://arxiv.org/html/2211.02489v2)): integrates cross-frame coherence-drift SRO tracking, per-bin phase compensation, and whole-sample slips into online DANSE.
- Didier, P. et al., TI-GEVD-DANSE (EUSIPCO 2024, [author manuscript](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf)) and TI-DANSE$^+$ ([2025 conference paper](https://arxiv.org/html/2506.20001v1); [2026 extended preprint](https://arxiv.org/html/2506.02797v2)): develop shared coordinate normalization for tree-based GEVD and root partial-sum fusion with broadcast-versioned statistics isolation.
- TI-dMWF ([2026 preprint](https://arxiv.org/html/2607.05561v1)): derives a non-iterative two-pass tree-based distributed MWF under a global versus strictly-local uncorrelated source dichotomy.
- Musluoglu, C. & Bertrand, A. (*Part I*) and Musluoglu, C., Hovine, C., & Bertrand, A. (*Part II*), *A Unified Algorithmic Framework for Distributed Adaptive Signal Fusion*, *IEEE Transactions on Signal Processing* 71, 1863–1878 & 1879–1894, 2023; together with Markovich-Golan, S., Gannot, S., & Cohen, I., *IEEE Transactions on Audio, Speech, and Language Processing* 21(2), 343–356, 2013 (EUSIPCO 2012): unify distributed MWF, MVDR, GEVD, and constrained LCMV under the DASF projected-subspace framework and formulate distributed multi-constraint GSC/LCMV.
- Cattivelli, F. S. & Sayed, A. H., *IEEE Transactions on Signal Processing* 58(3), 1035–1048, 2010; and Sayed, A. H., *Adaptation, Learning, and Optimization over Networks*, *Foundations and Trends in Machine Learning* 7(4–5), 311–801, 2014 ([DOI: 10.1561/2200000051](https://doi.org/10.1561/2200000051)): establish the Diffusion LMS parameter-fusion paradigm contrasted against signal-broadcast acoustic cooperation.
- Blind SRO research and far-field meeting benchmarks: Gburrek, T., Schmalenstroeer, J., & Haeb-Umbach, R., ICASSP 2022 (WACD/DWACD); Chinaev, A., Thüne, P., & Enzner, G., *IEEE/ACM TASLP* 29, 1881–1896, 2021 (DXCP-PhaT); and the CHiME-5/6/7/8 (Barker et al. 2018; Watanabe et al. 2020; Cornell et al. 2023/2024) and NOTSOFAR-1 (Vinnikov et al., Interspeech 2024) far-field meeting benchmarks; NOTSOFAR-1 is originally a single-device task rather than an asynchronous multi-device evaluation.
- Streaming transport standards, missing-data covariance, and companion manuals: RTP/RTCP timing and jitter specifications ([RFC 3550 §§5.1, 6.4.1](https://www.rfc-editor.org/rfc/rfc3550)); pairwise-complete non-PSD covariance caveats ([R `cor` documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)); and this repository's [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md) and [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

---

> 📄 Page Info: 9 figures | [Back to Overview](00_overview.md)
