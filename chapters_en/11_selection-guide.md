🌐 [简体中文](../chapters/11_selection-guide.md) ｜ **English**

> **Chapter 11 · Summary and Selection Guide** | [Overview](00_overview.md) | Previous: [Chapter 10](10_engineering-practice.md) | Next: [Chapter 12](12_acoustic-imaging.md)

---

## 11. Summary and Selection Guide

The preceding ten chapters unpacked the physical propagation models of microphone arrays, array geometry, direction-of-arrival estimation, beamforming, acoustic echo cancellation, dereverberation, speech separation, source tracking, and device-level integration. At the engineering scoping stage, however, the most common mistake is reversing cause and effect: packing popular modules into a block diagram before clarifying what signal the system must deliver and what hard boundaries constrain it.

Mounting the exact same four-microphone array inside a desktop speakerphone, a large conference room terminal, or a mobile service robot produces completely different acoustic boundaries and real-time budgets, and the right front-end chain changes accordingly. Following the sequence "clarify task constraints $\rightarrow$ select geometry and algorithmic modules from physical conditions $\rightarrow$ establish multi-metric statistical acceptance specifications," this chapter consolidates the book into a reproducible, falsifiable selection workflow.

> **Dual-Track Reading Path & Prerequisites**: To keep initial architecture selection brisk without getting bogged down in statistical proofs, this chapter is split into two tracks:
> - **Track 1 · Hardware & Product Selection Mainline (Read Straight Through)**: `§11.1` → `§11.2` → `§11.3` → `§11.4` → `§11.5.1–§11.5.2` → `§11.5.7–§11.5.9`, delivering the scoping card, module decision tree, six-category hardware envelope, BOM cost breakdown, and tiered acceptance checklists (beginners arriving from [Chapter 0, Gate 1A](00_math-foundations.md#sec-0-1-1) can start with `§11.1–§11.2`).
> - **Track 2 · `[★★ Advanced]` (Skippable on First Pass)**: `§11.5.3–§11.5.6`, presenting exact binomial/Wilson confidence bounds, Pareto/Chebyshev multi-objective trade-offs, and worst-case composition risk proofs for drafting formal statistical release gates.

Common abbreviations used in this chapter are summarized below (remaining localization, beamforming, and hardware abbreviations are expanded on first use):

| Abbreviation | Full Term and Role in This Chapter |
|---|---|
| DOA | Direction of Arrival: spatial angle of arrival of a sound source relative to the array |
| AEC / RES | Acoustic Echo Cancellation / Residual Echo Suppression: removes linear and nonlinear echo coupled from local loudspeaker playback back into the microphones |
| WPE | Weighted Prediction Error dereverberation: linearly predicts and subtracts late room reverberation tails from past frames |
| NS / VAD | Noise Suppression / Voice Activity Detection: attenuates background noise and detects whether speech is active in each frame |
| RTF | In this chapter, Real-Time Factor (ratio of cumulative compute time to newly acquired audio duration); in beamforming chapters such as Chapter 5, Relative Transfer Function |
| SRO | Sampling Rate Offset: relative clock-rate drift between asynchronous crystal domains, usually measured in ppm |
| CSS | Continuous Speech Separation: block-wise separation of continuous long recordings into a small number of output slots with cross-block permutation stitching |
| TSE | Target Speaker Extraction: extracting a designated speaker's speech conditioned on enrolled voiceprint, visual lip motion, or spatial direction |
| ASR / WER | Automatic Speech Recognition / Word Error Rate: speech-to-text transcription and its core word-level error metric |
| KWS | Keyword Spotting: online detection of wake-up words or fixed command phrases |
| NMSE | Normalized Mean-Square Error: ratio of error energy to reference target energy |
| SNR | Signal-to-Noise Ratio: ratio of target speech power to noise power, usually expressed in dB |
| ICC | In-Car Communication: capturing speech from passengers in one seating row and reinforcing it to loudspeakers in other rows with low real-time latency |

<a name="sec-11-1"></a>

### 11.1 Answer Six Questions First

Before choosing any algorithm, write down quantitative answers to the following six questions item by item; each clear answer eliminates an entire class of mismatched array form factors and processing modules:

1. **What final output must the system deliver?** Does the downstream consumer expect a single direction angle, a continuously updated trajectory, a single-channel enhanced audio stream, independent multi-speaker audio streams, an extracted stream for a designated target, or recognized text with timestamps and speaker labels? Whenever multi-speaker output is involved, specify upfront whether total participant count is fixed or dynamic, whether processing runs offline over full utterances or online in streaming mode, and whether consistent real-name or anonymous speaker identities are required across the session. Fixed-podium capture needs no online DOA search, and a directional light-emitting diode (LED) ring needs neither beamforming nor noise suppression.

2. **What are the pickup coverage region and source distance?** When targets lie within a known plane or half-space sector, a uniform linear array (ULA) can form directivity directly from axial projected time differences. In three-dimensional space, however, all directions on the same cone around the array axis share identical axial delays, so horizontal $360^\circ$ coverage generally favors evaluating a circular array first.

    Planar arrays constrain both azimuth and elevation, yet under free-field plane-wave assumptions cannot separate mirror sources above and below the plane from phase alone—symmetry must be broken via a desktop baffle, housing occlusion, or non-coplanar sensors. Spherical and other 3D geometries are likewise limited by sensor layout and amplitude–phase calibration accuracy, so spatial coverage should not be inferred from microphone count alone.

3. **What angular resolution and maximum operating frequency are required?** Total array aperture governs mainlobe width and low-frequency angular resolution, whereas adjacent inter-element spacing sets the highest frequency free of spatial aliasing. Enlarging the aperture sharpens low-frequency resolution, while shrinking spacing raises the high-frequency alias-free ceiling. When total element count is fixed, trade these off by adding elements, partitioning frequency-band subarrays, or using non-uniform geometries rather than reporting a single uniform spacing across the entire speech band.

4. **Which physical interferences actually exist in the field?** Enable AEC only when the device's own loudspeaker couples into the microphones; cascade WPE only when late room reverberation demonstrably degrades recognition accuracy or intelligibility enough to justify its added latency and compute; introduce multi-stream speech separation only when multiple talkers overlap and the task requires retaining everyone's speech. Stationary fan or heating, ventilation, and air-conditioning (HVAC) noise can often be suppressed with analytical Wiener or Minimum Mean-Square Error (MMSE) spectral filtering, whereas non-stationary transient noise calls for targeted testing of neural noise suppression generalization and speech fidelity outside its training domain.

5. **Do target sources move, and does the number of active speakers change?** A single slowly moving talker can usually be tracked for beam steering starting from first-order smoothing or a linear Kalman filter. Once multiple people cross paths with brief pauses and occlusions, explicit track confirmation, retirement, and observation-to-track data association are needed (see Chapter 9). Random Finite Set (RFS) trackers such as Probability Hypothesis Density (PHD) and Labeled Multi-Bernoulli (LMB) filters do not automatically win simply because there are many participants; weigh them jointly against single-frame DOA missed-detection/false-alarm rates, identity continuity requirements, and embedded compute budgets.

6. **Where lie the hard boundaries on hardware resources, mass-production cost, and privacy compliance?** Specifications must list sampling rate, channel count, clock topology, measured compute load on the exact target processor, peak memory, total device power, end-to-end critical-path latency, and certification standards. Mass-production budgets should track Bill of Materials (BOM) procurement costs at target volume: acoustic sealing foams, bus transceivers, and port parts already inside the BOM are not double-counted elsewhere, while per-unit production acoustic calibration, test fixture depreciation, and maintenance are itemized in separate columns alongside compute, power, and latency.

    Whenever voiceprint enrollment or cloud audio retention is involved, document informed consent, access control, retention period, and deletion mechanisms (see [Chapter 10, §10.6](10_engineering-practice.md#sec-10-6)). Processor load cannot be discussed in abstract Millions of Instructions per Second (MIPS) detached from concrete microarchitecture, and battery runtime is computed as usable watt-hours (Wh) divided by average device power (see [Chapter 10, §10.4](10_engineering-practice.md#sec-10-4)).

**Sample Filled Six-Question Scoping Card (Mid-Size Conference Video Bar).** To see what falsifiable answers look like in practice, examine this completed scoping card:

| Question | Concrete Quantitative Entry | Options Eliminated Immediately |
|---|---|---|
| 1. Output | Single $48\ \mathrm{kHz}$ uplink speech stream + active-talker azimuth for camera framing; no multi-track transcription | Drops multi-stream CSS compute and cross-block permutation stitching |
| 2. Coverage & range | Mounted beneath TV, forward $180^\circ$ half-space over $1\text{--}5\ \mathrm{m}$ | Wall-backed half-space favors horizontal ULA over 3D sphere |
| 3. Resolution & band | $500\ \mathrm{Hz}\text{--}7\ \mathrm{kHz}$ wideband speech, lateral resolution $\le 25^\circ$ at $1\ \mathrm{kHz}$ | Drives long aperture + tight spacing or nested dual-band subarray |
| 4. Interferences | Strong stereo speakers + glass wall $T_{60}\approx 0.7\ \mathrm{s}$ + steady projector fan | Requires multichannel linear AEC + WPE ablation + Wiener/light NS |
| 5. Motion & count | 2–8 alternating talkers, occasional whiteboard walks, brief barge-in | Single/dual-target Kalman smoothing suffices; skips heavy RFS trackers |
| 6. Hardware & compliance | $15\ \mathrm{W}$ wall power, uplink DSP $\le 35\ \mathrm{ms}$, Microsoft Teams Rooms, BOM cap | Rules out long-lookahead non-causal separators and unsynced USB hubs |

<a name="sec-11-2"></a>

### 11.2 Selecting Modules by Operating Conditions

#### Algorithm Families and Enabling Conditions

After answering the six questions above, choose a starting geometry, power budget, and mounting position. Then use the three independent checks in Figure 108 to decide which modules to test. The four product examples show hardware starting points, and every check applies to each example.

![Figure 108: Independent checks for playback echo, late reverberation, and overlapping speakers, with four hardware starting points](../figures_en/fig108_architecture_decision_tree.png)

[Open the full-size diagram](../figures_en/fig108_architecture_decision_tree.png)

*Figure 108: Check for local playback leakage, late reverberation that hurts the task, and overlap that requires separate speech streams. Each lane leads to a testable module choice. The four examples below show array and hardware options.*

Read the lanes independently. A conferencing device can meet all three conditions, while another device may need only one of these checks:

- **Local playback leaks into the microphones**: For simultaneous capture and playback, start with linear Acoustic Echo Cancellation (AEC) using a synchronized playback reference. If residual echo still exceeds the requirement, evaluate Residual Echo Suppression (RES) and check near-end speech during double talk.
- **Late reverberation harms the task**: Compare bypass and Weighted Prediction Error (WPE) dereverberation on identical input. Measure speech damage and added latency along with the task score.
- **Speech overlaps and the application needs separate streams**: Evaluate Continuous Speech Separation (CSS). When reliable speaker activity annotations are available, evaluate Guided Source Separation (GSS). Beam selection provides a baseline if the application only needs the main talker.

Ear-worn devices, smart speakers, conference bars, and automotive arrays have different coverage and energy budgets. Start with the smallest chain that serves the task and use the table below to design matched-input comparisons.

- **Time-delay and beam-scanning localization**: Generalized Cross-Correlation with Phase Transform (GCC-PHAT) extracts two-microphone relative time difference of arrival by whitening cross-power spectral magnitudes; Steered Response Power with Phase Transform (SRP-PHAT) accumulates phase-transformed cross-correlation energy across multiple microphone pairs over a spatial grid, serving as a robust baseline for single or sparse dominant sources.
- **Subspace high-resolution localization**: Multiple Signal Classification (MUSIC) forms spatial spectral peaks from noise-subspace orthogonality; Estimation of Signal Parameters via Rotational Invariance Techniques (ESPRIT) solves angles in closed form via shift-invariant subarrays. Both depend on accurate active source counts, sufficient snapshots, and low-coherence reverberation.
- **Data-dependent adaptive beamforming**: Minimum Variance Distortionless Response (MVDR) minimizes total output power under a distortionless target constraint; Linearly Constrained Minimum Variance (LCMV) simultaneously locks multiple target or null responses. Both depend strongly on noise covariance quality and accurate target steering vectors.

For eight common front-end decision targets, the table below lists the recommended starting baseline, upgrade triggers, and accompanying engineering risks:

| Decision Target | Recommended Starting Baseline | When to Upgrade | Concurrent Risks to Check |
|---|---|---|---|
| Single-source DOA | GCC-PHAT or SRP-PHAT baseline | Evaluate MUSIC or ESPRIT when finer angular resolution is required and snapshot count / SNR satisfy subspace decomposition conditions; evaluate learning-based localization under heavy reverberation | Array geometric mirror ambiguity, reverberation spurious peaks, wideband frequency fusion, false alarms during silence |
| Fixed-direction enhancement | Delay-and-sum (DS) or fixed superdirective beamformer | Evaluate MVDR or LCMV beamforming when interferer directions vary over time and noise covariance can be estimated robustly online | Low-frequency white noise gain degradation, target angle mismatch, inter-sensor amplitude–phase mismatch |
| Adaptive beamforming | Diagonally loaded robust MVDR or LCMV | Evaluate time–frequency mask-assisted beamforming or joint neural front ends when target relative transfer functions or geometric steering vectors cannot be obtained reliably | Rank-deficient covariance matrices, excessive loading degenerating toward DS, target speech leaking into noise covariance causing target self-cancellation |
| Late reverberation | Keep a WPE-disabled pass-through baseline first | When measured long reverberation tails degrade task metrics, add a matched-input WPE-enabled comparison: check WER for transcription, and intelligibility, perceptual quality, and added latency for communication listening | Overly short prediction delay damaging direct sound, filter tap order and matrix inversion runtime |
| Device acoustic echo | For simultaneous capture and playback with appreciable leakage, test linear AEC with a synchronized playback reference | Test nonlinear residual suppression if residual echo exceeds the requirement. Check identifiability and decorrelation separately when reference channels are strongly correlated | Missing sounds in the reference, bulk-delay jitter, near-end damage during double talk |
| Multi-speaker overlap | Try multi-beam selection or mask beamforming first when downstream consumes a single stream | Evaluate separation / CSS when full spoken content of all overlapping parties must be preserved; evaluate TSE when locking onto a single designated target with reliable prior cues (see [Extended Topic IV](15_target-extraction-diarization.md)) | Maximum concurrent talkers, fixed vs. variable total participants, full-utterance vs. streaming stitching, cross-block slot permutations, content hallucination/alteration, and peak compute |
| Trajectory smoothing | $\alpha$-$\beta$ filter or single-target Kalman filter | Upgrade to multi-target tracking with gating and track lifecycle management when frequent speaker crossings, brief inter-phrase missed detections, and reflective false alarms coexist | Angular wrap-around jumps (e.g., $\pm 180^\circ$), asynchronous sensor timestamps, track identity swaps, and broken tracks |
| Residual noise | Wiener filtering or MMSE spectral gain baseline | Evaluate lightweight neural NS when analytical noise tracking lags noticeably behind strongly non-stationary noise such as keyboard typing or clattering tableware | Over-suppression of weak consonants, out-of-domain noise generalization collapse, improved perceptual pleasantness accompanied by degraded downstream ASR WER |

Two selection habits organize this table. First, probe boundaries with transparent, training-free analytical baselines (Columns 1–2) and upgrade complexity only when failures land on the physical bottleneck in Column 3.

Second, naming an algorithm fixes only its structure, not its operating parameters (Column 4). WPE prediction delay and tap order, MVDR diagonal loading, AEC filter length, and VAD hangover duration must be calibrated on target hardware and field recordings rather than copied from another product.

The bottom row warns that quieter output can still damage target speech. Figure 42 makes this mechanism concrete using a reproducible Finite Impulse Response (FIR) low-pass comparison: a dual-tone target ($500\ \mathrm{Hz}$ fundamental plus $1500\ \mathrm{Hz}$ harmonic) mixed with a $3500\ \mathrm{Hz}$ interferer is processed by 3-tap and 9-tap moving-average FIR filters normalized to unit gain at $500\ \mathrm{Hz}$ (full frequency-response derivation, 16-bit Pulse-Code Modulation PCM table, and listening WAVs appear in Exercise [E11-13](#e11-13)).

![Figure 42: Trade-off between noise attenuation and target preservation](../figures_en/fig42_selection_audio_tradeoff.png)

*Figure 42: 16-bit PCM read-back evaluation of synthetic 500/1500 Hz dual-tone target and 3500 Hz interferer waveforms processed by 3-tap and 9-tap FIR filters (all four WAVs share export gain $0.8$, aligned by respective group delays of 1 and 4 samples). (a) Per-tone amplitude change relative to reference (dB); (b) 2D trade-off between $3500\ \mathrm{Hz}$ interferer attenuation and $1500\ \mathrm{Hz}$ target retention alongside aligned total NMSE.*

Inspecting both panels of Figure 42 clarifies why deeper noise suppression does not automatically minimize total error:

- **Figure 42(a) Per-frequency amplitude response bars**: At $500\ \mathrm{Hz}$, both solid blue (3-tap) and hatched green (9-tap) bars remain near $0\ \mathrm{dB}$. At the $3500\ \mathrm{Hz}$ interferer, 9 taps suppress to $-34.2\ \mathrm{dB}$ versus $-6.6\ \mathrm{dB}$ for 3 taps—yet at the $1500\ \mathrm{Hz}$ target harmonic, the 9-tap bar plunges $-13.7\ \mathrm{dB}$ while the 3-tap bar dips only $-0.9\ \mathrm{dB}$.
- **Figure 42(b) Suppression vs. fidelity scatter plot**: The 3-tap blue square sits in the upper-left high-fidelity corner ($89.9\%$ retention at $1500\ \mathrm{Hz}$, aligned NMSE $-9.38\ \mathrm{dB}$), whereas the 9-tap green circle pushes right into deep noise suppression at the cost of $20.6\%$ target retention and a worse aligned NMSE of $-5.01\ \mathrm{dB}$.

#### Scoring Protocols for Multi-Speaker Content and Identity

This subsection (Eq. (11-1)), together with Exercises [E11-16](#e11-16) and [E11-17](#e11-17) (Eq. (11-20)), serves as the book's unified authoritative definition of multi-speaker meeting WER (`cpWER`, `ORC-WER`, `sa-WER`, and time-constrained `tcpWER`); [Chapter 8, §8.6](08_speech-separation.md#sec-8-6) and [Chapter 15, §15.7](15_target-extraction-diarization.md#sec-15-7) cross-reference this section directly.

Once selection enters overlapping multi-speaker speech, "what is the WER?" no longer has a single meaning. Preview a four-word picture before the equations: Speaker A says "`spring autumn`" while Speaker B says "`summer winter`"; the recognizer transcribes all four words accurately, yet Segment 2 swaps streams (Slot 1 outputs "`spring winter`", Slot 2 outputs "`summer autumn`").

On those exact four correctly transcribed words, asking only "was every word captured?" gives **$0\%$** (`ORC-WER`); penalizing the mid-session slot swap raises error to **$50\%$** (`cpWER`); binding Slot 1 to A and Slot 2 to B directly keeps `sa-WER` at **$50\%$**, whereas an added pre-meeting voiceprint swap pushes real-name `sa-WER` all the way to **$100\%$**. Three multi-speaker WER definitions must be kept distinct mathematically:

- **Concatenated minimum-Permutation Word Error Rate (cpWER)**: Within a session, concatenate all utterances of each reference speaker chronologically into one reference sequence per speaker, concatenate each anonymous output slot into one hypothesis sequence, and search for one global stream permutation minimizing total edit errors. It penalizes mid-session cross-slot speaker switches without checking real personal names.
- **Optimal Reference Combination Word Error Rate (ORC-WER)**: Keep each reference utterance intact without splitting, while freely assigning utterances (preserving reference order) to any output slot to minimize total edit distance. It checks only whether each utterance's content is captured by *some* slot, not whether one slot tracks the same speaker throughout.
- **Speaker-Attributed Word Error Rate (sa-WER)**: Require explicit real-name speaker labels on output words and align reference and hypothesis strictly by matching speaker label with zero permutation allowed; swapped names turn accurately transcribed words into errors.

Suppose a session has $S$ true speakers whose $U$ chronologically ordered reference utterances $\{u_m\}_{m=1}^U$ concatenate by speaker into reference sequences $\{R_s\}_{s=1}^S$, with total reference words $N_{\mathrm{ref}} = \sum_{s=1}^S |R_s| > 0$.

For a separation-and-ASR system outputting $K$ anonymous streams $\{H_k\}_{k=1}^K$: cpWER pads the shorter side with empty sequences $\varnothing$ up to $M = \max(S, K)$ and minimizes over all $M!$ global permutations $\mathcal{P}_M$; ORC-WER assigns each utterance $u_m$ to a slot $z_m \in \{1,\dots,K\}$ and concatenates utterances assigned to slot $k$ in original order to form $R_k^{\mathrm{orc}}(\vec z)$.

For a system outputting speaker-attributed sequences $\{\hat{H}_s\}$, let $\mathcal{S}_{\mathrm{all}}$ be the union of true and predicted speaker labels. A label found only in the hypothesis has $R_s=\varnothing$, so its words count as insertions. A label found only in the reference has $\hat H_s=\varnothing$, so its words count as deletions. With $\mathcal{D}(\cdot,\cdot)$ denoting word-level Levenshtein edit distance, the minimum number of insertions, deletions, and substitutions, the three metrics are

$$
\begin{aligned}
\mathrm{cpWER} &= \frac{1}{N_{\mathrm{ref}}}
  \min_{\pi \in \mathcal{P}_M}
  \sum_{s=1}^{M} \mathcal{D}\!\left(R_s,\, H_{\pi(s)}\right), \\
\mathrm{ORC\text{-}WER} &= \frac{1}{N_{\mathrm{ref}}}
  \min_{\vec z \in \{1,\dots,K\}^U} \sum_{k=1}^{K}
  \mathcal{D}\!\left(R_k^{\mathrm{orc}}(\vec z),\, H_k\right), \\
\mathrm{sa\text{-}WER} &= \frac{1}{N_{\mathrm{ref}}}
  \sum_{s \in \mathcal{S}_{\mathrm{all}}}
  \mathcal{D}\!\left(R_s,\, \hat{H}_s\right).
\end{aligned}\tag{11-1}
$$

Equation (11-1) shows a nested constraint hierarchy. For $S=K=1$ with a correct label, all three collapse to standard single-speaker WER; for multiple speakers, ORC-WER allows $K^U$ utterance-level assignments, cpWER tightens this to $M!$ global slot permutations, and sa-WER leaves only $1$ fixed identity mapping.

Whenever real-name labels come from a global one-to-one binding to output slots, the exact same transcript therefore satisfies $\mathrm{ORC\text{-}WER} \le \mathrm{cpWER} \le \mathrm{sa\text{-}WER}$. See [Chapter 8, §8.6](08_speech-separation.md#sec-8-6) for streaming CSS stitching and [Chapter 15, §15.7](15_target-extraction-diarization.md#sec-15-7) for `cpWER` double-penalty mechanics and `tcpWER` across cascaded versus joint meeting architectures.

#### Four-Word Hand Calculation: Two Streams Swap in Segment 2

Let us evaluate all three lines of Eq. (11-1) on a minimal four-word example. Treat `spring`, `summer`, `autumn`, and `winter` each as one word token; across segments 1 and 2, Speaker A and Speaker B talk simultaneously. Suppose the front-end CSS separator and ASR recognize all four words accurately, but swap slots in Segment 2:

| Time Segment | Speaker A Reference | Speaker B Reference | Output Stream 1 | Output Stream 2 |
|---|---|---|---|---|
| 1 | spring | summer | spring | summer |
| 2 | autumn | winter | winter | autumn |

**Inputs and scoring setup**: Concatenating by true speaker yields $R_{\mathrm{A}} =$ "`spring autumn`" and $R_{\mathrm{B}} =$ "`summer winter`" ($N_{\mathrm{ref}} = 4$), while the two anonymous output streams are $H_1 =$ "`spring winter`" and $H_2 =$ "`summer autumn`". Below we evaluate `sa-WER` under two cases: **Case A** binds the same output slots directly to real names, and **Case B** adds a pre-meeting voiceprint swap.

**Step-by-step substitution into Eq. (11-1)**:

- **Computing cpWER**: $\mathcal{P}_2$ has two permutations. Pairing Stream 1 with A and Stream 2 with B incurs 2 substitutions in Segment 2 (`autumn` $\rightarrow$ `winter`, `winter` $\rightarrow$ `autumn`); swapping streams incurs 2 substitutions in Segment 1. Hence $\mathrm{cpWER} = \min\{2, 2\}/4 = 50\%$.
- **Computing ORC-WER**: There are $U=4$ single-word utterances. Assigning Segment 1 `spring` to Stream 1, `summer` to Stream 2, Segment 2 `autumn` to Stream 2, and `winter` to Stream 1 matches $H_1$ and $H_2$ with zero edits, so $\mathrm{ORC\text{-}WER} = 0/4 = 0\%$.
- **Computing sa-WER (Case A: direct slot-to-name baseline)**: Bind Slot 1 globally to A and Slot 2 to B ($\hat{H}_{\mathrm{A}} = H_1 =$ "`spring winter`", $\hat{H}_{\mathrm{B}} = H_2 =$ "`summer autumn`"). With permutation forbidden, A and B each incur 1 substitution in Segment 2, yielding $\mathrm{sa\text{-}WER} = (1 + 1)/4 = 50\% = \mathrm{cpWER}$ and verifying $\mathrm{ORC\text{-}WER}\ (0\%) \le \mathrm{cpWER}\ (50\%) \le \mathrm{sa\text{-}WER}\ (50\%)$ on identical outputs.
- **Computing sa-WER (Case B: added voiceprint swap extreme)**: Although downstream voiceprint retrieval tracks each talker's timbre accurately across slots and recovers every word, swapping A's and B's enrolled voiceprints before the meeting causes speaker ID to tag all of A's words as B and all of B's words as A ($\hat{H}_{\mathrm{A}} =$ "`summer winter`", $\hat{H}_{\mathrm{B}} =$ "`spring autumn`"). Aligning $R_{\mathrm{A}}$ with $\hat{H}_{\mathrm{A}}$ and $R_{\mathrm{B}}$ with $\hat{H}_{\mathrm{B}}$ each takes 2 substitutions, giving $\mathrm{sa\text{-}WER} = (2 + 2)/4 = 100\%$.

**Comparing protocols and inputs.** On the same directly bound output, scores follow **ORC-WER = 0%**, **cpWER = 50%**, and **sa-WER = 50%**; adding a voiceprint swap pushes **sa-WER to 100%**. Zero ORC-WER shows no word was dropped; 50% cpWER exposes the mid-session slot swap; 100% sa-WER shows misbound enrollment breaks real-name attribution even when timbre tracking follows every word.

![Figure 161: Multi-talker meeting WER protocols—progressive tightening across ORC-WER, cpWER, and sa-WER](../figures_en/fig161_multitalker_wer_metrics.png)

Figure 161 visualizes how substitutions, one-way double penalties, and metric tightening unfold on a 10-word dual-talker ledger. In Panel (a), Speakers A (`A1–A5`) and B (`B1–B5`) are transcribed word-for-word, yet the second half routes `A4–A5` into Slot 2 and `B3–B5` into Slot 1 (red dashed boxes). In Panel (b), **ORC-WER remains 0%**. Under **cpWER**, the swapped pairs `A4–A5` and `B3–B4` incur **$4$ substitutions** across the two streams, while the unmatched one-way spillover `B5` incurs **$1$ deletion plus $1$ insertion** (only non-overlapping one-way misassignments trigger a per-word double penalty), totaling $4+2=6$ errors for **cpWER = 6/10 (60%)**.

Under full-session real-name profile misbinding (Case B above), **sa-WER rises to 100%**, whereas word-level timing collar mismatches are evaluated separately by `tcpWER` below.

A two-word contrast shows why one-way misassignment doubles the penalty while an in-place swap costs only $1\times$:

- **In-place swap ($1\times$ per word)**: Speaker A says `apple` and B says `orange`, and the output flips them (A = `orange`, B = `apple`). Each stream fixes its wrong word with $1$ substitution, costing $2$ errors across $2$ words ($1\times$ each).
- **One-way misassignment ($2\times$ per word)**: Only B says `banana` while A is silent, yet the output routes `banana` to A (A = `banana`, B = empty). B's stream pays $1$ **deletion** and A's stream pays $1$ **insertion**, costing $2$ errors for $1$ word—the exact double penalty triggered by `B5` in Figure 161.

For reproducible engineering acceptance, freeze utterance segmentation rules, text normalization, and the scoring package version alongside the metric name. For instance, the [MeetEval algorithm documentation](https://github.com/fgnt/meeteval/blob/main/doc/algorithms.md) defines cpWER, ORC-WER, MIMO-WER, and DI-cpWER but does not build in sa-WER; real-name acceptance tests must pin a fixed release tag or script version rather than a moving branch such as `main`.

Moreover, raw CSS reuses a small number of slots across turns. If Speakers A, B, and C speak non-overlapping words `a`, `b`, and `c` ($N_{\mathrm{ref}}=3$) and a two-slot CSS system outputs `a c` on Slot 1 and `b` on Slot 2, utterance assignment yields $\mathrm{ORC\text{-}WER} = 0\%$. Yet cpWER pads to 3 streams with $\varnothing$; because one slot cannot match two speakers at once, every global permutation incurs at least 1 insertion and 1 deletion, giving $\mathrm{cpWER} = 2/3 \approx 66.67\%$.

Thus, ORC-WER with frozen utterance boundaries suffices for full-text search, whereas speaker-attributed meeting minutes require cascading speaker diarization (see [§15.4](15_target-extraction-diarization.md#sec-15-4) for metrics and overlap lower bounds) or voiceprint linking before scoring cpWER or sa-WER. As proved in [Sections 3.2–3.5 of the MeetEval paper](https://arxiv.org/pdf/2307.11394), ORC-WER forbids splitting words within an utterance and preserves utterance chronology, making reference segmentation and equal-start tie-breaking fixed parts of the benchmark.

#### Utterance Boundaries and Timing Also Belong to the Scoring Protocol

Even without changing a single reference word, chopping reference utterances into finer fragments relaxes ORC-WER's constraints by granting extra slot-switching freedom (see the two-word check in Exercise [E11-16](#e11-16)). Reference utterance boundaries must stay frozen to dataset pause and syntax rules rather than adapting to a candidate's chunk boundaries.

Timing-free edit distance has a second pitfall: across long meetings where short replies like "okay" and "yes" repeat constantly, standard dynamic programming matches a word missed at $1\ \mathrm{s}$ against a spurious insertion at $10\ \mathrm{min}$ for zero penalty (see [E11-17](#e11-17)).

To close this loophole, [§4 of the 2023 MeetEval paper (printed pp. 29–30)](https://www.isca-archive.org/chime_2023/neumann23_chime.pdf) introduced Time-Constrained minimum-Permutation Word Error Rate (tcpWER), allowing a match or substitution only when reference and hypothesis word spans overlap within a fixed tolerance (`collar`). Whenever time-constrained metrics are reported, document how word timestamps are generated (manual, forced alignment, or character-proportional interpolation) and whether endpoint-touching counts as overlap.

Public challenge leaderboards also differ in aggregation denominators. In CHiME-8, [Task 1 (DASR, Distant Automatic Speech Recognition)](https://www.chimechallenge.org/challenges/chime8/task1/submission) uses a $5\ \mathrm{s}$ collar via [`chime-utils`](https://github.com/chimechallenge/chime-utils), pooling errors and reference words per scenario before averaging equally across four scenarios; [Task 2 (NOTSOFAR, real meeting-room multi-channel ASR)](https://www.chimechallenge.org/challenges/chime8/task2/rules) also uses a $5\ \mathrm{s}$ collar, yet its [official leaderboard](https://www.chimechallenge.org/challenges/chime8/task2/results) averages per-session tcpWER equally and lists speaker-agnostic tcORC-WER alongside it.

Across editions, [CHiME-9](https://www.chimechallenge.org/challenges/chime9/) moved to Multi-scenario Conversational Recognition (MCoRec) and Everyday Conversational Hearing-aid Enhancement (ECHI) with new datasets, array layouts, and metrics, so numbers from different editions cannot be ranked in one table.

#### Output Slots and Target Conditioning

The table below compares three mainstream multi-speaker front-end architectures across output stream count, participant scalability, online latency, and identity continuity:

| Task Aspect | Single-Stream / Mask Beamformer | Continuous Speech Separation (CSS) | Target Speaker Extraction (TSE) |
|---|---|---|---|
| Required output | One enhanced audio stream | Fixed, small number of output streams; each stream carries at most one talker at any instant, while distinct streams output overlapping talkers simultaneously | One designated speaker specified by enrolled speech, visual cue, or spatial direction |
| Participant count variation | Can track one selected target; not responsible for outputting everyone completely | Total participants may exceed output stream count; stream count is governed by peak simultaneous talkers and system design | Non-target speaker count may vary, provided target conditioning cues remain valid |
| Temporal scope | Frame-by-frame or block-wise online processing | Continuous long recordings; chunk size, context windows, and cross-block stitching must be specified | Full-utterance or streaming; enrollment overhead and first-frame latency must be reported |
| Identity continuity | Supplied by external tracking / diarization module | Separation slots do not represent permanent identities; diarization or voiceprint association is typically needed downstream | Target conditioning provides identity cues, subject to enrollment channel mismatch and spoofing |
| Primary acceptance checks | Target preservation, crosstalk leakage, speech distortion, WER | Overlap omissions, cross-block speaker swaps, cpWER / ORC-WER / sa-WER, latency | Target omission, non-target leakage, wrong-target lock, privacy and data deletion |

Comparing these columns shows that greater architectural complexity does not mean better product fit: if a telephony codec or single-stream wake engine accepts only one audio stream, adding multi-output CSS introduces cross-block permutation jumps and extra compute for no benefit; conversely, if a conference device must transcribe every un-enrolled visitor, TSE fails immediately at the functional entry gate.

When a task genuinely requires conditioning cues or multi-speaker attribution, see [Extended Topic IV](15_target-extraction-diarization.md): dual-state target-absent energy-floor loss in [§15.2](15_target-extraction-diarization.md#sec-15-2), near-field acoustic distance bubbles in [§15.3](15_target-extraction-diarization.md#sec-15-3), audio-visual lip-motion lag and occlusion gating in [§15.6](15_target-extraction-diarization.md#sec-15-6), and modular Target-Speaker VAD plus Guided Source Separation (`TS-VAD + GSS + ASR`) versus joint Serialized Output Training (`SOT / DiCoW`) in [§15.5](15_target-extraction-diarization.md#sec-15-5) and [§15.7](15_target-extraction-diarization.md#sec-15-7).

Beginners arriving straight from Chapter 0, Gate 1A now have the full-book selection map from §11.1–§11.2 and may return to Chapters 1–2 to build acoustics and signal-model foundations first; readers ready for geometric identifiability, hardware specifications, and statistical acceptance gates should continue to §11.3.

<a name="sec-11-3"></a>

### 11.3 Geometry and Algorithm Must Be Selected Together

Array geometry determines which spatial phase differences in the physical sound field are sampled, while signal processing determines how they are combined. Once geometry forfeits identifiability along a spatial dimension, no downstream subspace solver or neural network can recover the lost information:

- **Two-microphone and uniform / quasi-linear arrays**: Measure only the directional cosine projection onto the array axis. In a 3D free field, one axial projection maps to an entire cone of equal-delay directions, leaving a front–back mirror ambiguity even in the horizontal plane. Millimeter-scale staggered styling offsets typically yield low-frequency transverse phase differences smaller than sensor tolerances; linear arrays fit flush wall-mounted layouts or cardioid ports where targets stay in one half-plane.
- **Non-collinear three-microphone and planar arrays**: Span two linearly independent axes in the plane to resolve horizontal azimuth uniquely, yet remain symmetric for free-field plane waves above and below the plane $(+z \leftrightarrow -z)$. Practical designs mount planar arrays on a tabletop or ceiling to break symmetry via a rigid boundary.
- **Uniform circular arrays**: Cover $360^\circ$ azimuth isotropically for conference speakerphones and smart speakers. Element count $M$ and radius $r$ must be co-designed from angular resolution, alias-free frequency limit, and enclosure diameter (see the 4-mic vs. 6-mic check in [E11-05](#e11-05)).
- **Spherical and 3D volumetric arrays**: Provide full-sphere azimuth–elevation resolution and high-order sound-field capture. Usable spherical harmonic order is bounded by spatial sampling, the dimensionless wavenumber–aperture product $\kappa r$ ($\kappa = 2\pi f/c$, equal to sphere circumference $2\pi r$ divided by wavelength $\lambda$), open-sphere Bessel zeros or low-frequency radial noise amplification, and calibration error; see [Chapter 5, §5.8](05_beamforming.md#sec-5-8) and [Extended Topic III, §§14.2–14.4](14_spatial-wearable-arrays.md#sec-14-2) (first-order Ambisonics encoding, $\kappa R=\pi$ open-sphere nulls, and Directional Audio Coding DirAC active-intensity parameterization).
- **Sparse non-uniform arrays**: Form a difference coarray to expand virtual lags in stationary second-order statistics without adding physical channels; under short transient speech, coherent early reflections, or non-stationary interference, every Chapter 3 covariance assumption must be verified explicitly.

Once geometry is fixed, beamformer design trades off White Noise Gain (WNG) against Directivity Index (DI): squeezing an overly narrow mainlobe or sharp adaptive null out of a small low-frequency aperture inflates the filter weight norm, amplifying sensor thermal noise and assembly tolerances. Diagonal loading, explicit WNG floors, and band-dependent fixed/adaptive switching trade modest null relaxation for hardware robustness.

#### Why Planar Mirror Ambiguity Cannot Be Eliminated by Changing Algorithms

A quick 3D coordinate check proves that algorithms cannot rescue geometric unidentifiability. Following Chapter 2's far-field plane-wave convention, place three coplanar microphones at $\vec p_1 = (0,0,0)^\top$, $\vec p_2 = (0.04,0,0)^\top$, and $\vec p_3 = (0,0.04,0)^\top\ \mathrm{m}$, and test two mirror-symmetric unit vectors: $\vec u_+ = (0.6, 0, 0.8)^\top$ (tilted upward-right) and $\vec u_- = (0.6, 0, -0.8)^\top$ (its downward-right mirror, both with $\|\vec u_\pm\|_2 = 1$).

Using Microphone 1 as reference, the remaining path-difference projections evaluate explicitly as $\vec p_2^\top \vec u_\pm = 0.04\times 0.6 + 0 + 0 = 0.024\ \mathrm{m}$ and $\vec p_3^\top \vec u_\pm = 0 + 0.04\times 0 + 0 = 0\ \mathrm{m}$. Because all three microphones have $z = 0$, the vertical component $\pm 0.8$ vanishes in every inner product—so $\vec u_+$ and $\vec u_-$ produce entry-wise identical ideal steering vectors at every frequency $f$. Neither infinite snapshots nor swapping GCC-PHAT for MUSIC, MVDR, or a neural network can tell above from below from these three free-field signals alone.

Adding a fourth non-coplanar microphone at $\vec p_4 = (0, 0, 0.04)^\top\ \mathrm{m}$ immediately splits its inner-product projection into $\vec p_4^\top \vec u_\pm = 0 + 0 + 0.04\times(\pm 0.8) = \pm 0.032\ \mathrm{m}$. At $c = 343\ \mathrm{m/s}$ and $f = 1\ \mathrm{kHz}$, Microphone 4's relative steering phases diverge to $\pm 2\pi f(0.032)/c \approx \pm 0.58619\ \mathrm{rad}$, decoupling the two mirror solutions (for the full-space rank criterion, see Chapter 3, Exercise [E03-14](03_array-geometry.md#e03-14)).

<a name="sec-11-4"></a>

### 11.4 Typical Product Form Factors and Scenario-Driven Derivation

#### Hardware, Mechanical, Power, and Certification Matrix Across Six Product Categories

The table below lists constructed design budgets across six product form factors for comparing interfaces, acoustics, power, and latency ceilings; production limits must still be verified against the exact product, standard edition, and measurement points. Four groups of common hardware and compliance abbreviations appear in the matrix:

- **Processors and silicon**: `SoC` (System-on-Chip, integrating main cores and peripherals), `DSP` (Digital Signal Processor, specialized for low-latency multiply-accumulate filtering), `NPU` (Neural Processing Unit, accelerating on-device speech models), `MCU` (Microcontroller Unit, managing low-power control states), and `ASIC` (Application-Specific Integrated Circuit, common in milliwatt hearing aids).
- **Audio and control buses**: `PDM` (Pulse-Density Modulation, a 1-bit high-clock digital mic interface), `I²S` (Inter-IC Sound, a synchronous two-channel digital audio link), `TDM` (Time-Division Multiplexing, carrying multiple mic channels over one serial data line), `A²B` (Automotive Audio Bus), `Dante` (Ethernet-based low-latency multi-channel audio networking), `USB UAC` (Universal Serial Bus Audio Class), and `SPI / I²C` (Serial Peripheral Interface / Inter-Integrated Circuit, low-speed board-level configuration buses).
- **Sensors, wireless, and ingress protection**: `MEMS` (Micro-Electro-Mechanical Systems) microphones—always check both `SNR` and Acoustic Overload Point (`AOP`, the input sound-pressure ceiling at $10\%$ distortion; see [Chapter 1, §1.1.4](01_problem-definition.md#sec-1-1-4))—alongside Bluetooth Hands-Free Profile (`HFP`), Low Energy Audio (`LE Audio` / `BLE Audio`), Near-Field Magnetic Induction (`NFMI`) for binaural hearing-aid links, `IP67 / IP68` dust/water ingress ratings, and expanded polytetrafluoroethylene (`ePTFE`) waterproof breathable membranes.
- **Compliance and the `AEC-Q100` distinction**: `EMC` (Electromagnetic Compatibility), `SAR` (Specific Absorption Rate, RF exposure safety), `OTC` (Over-the-Counter), `OSPL90` (maximum Output Sound Pressure Level at $90\ \mathrm{dB\ SPL}$ input), and `dB SPL` (Sound Pressure Level referenced to $20\ \mu\mathrm{Pa}$). **Watch out for `AEC-Q100`**: here `AEC` stands for the **Automotive Electronics Council**—a wide-temperature reliability qualification standard for automotive integrated circuits—completely unrelated to Acoustic Echo Cancellation (AEC).

| Product Form Factor | Typical Array & Bus | Structural Acoustics & Environmental Constraints | Compute, Power & Thermal Budget | Latency Redline | Key Certifications & Compliance |
|---|---|---|---|---|---|
| Smart speaker | 2–6 mic circular/linear array (PDM/I²S/TDM) | Speaker cavity vibration isolation, silicone sealing foam against internal acoustic leakage | Multi-core SoC/DSP; total system $1\text{–}5\ \mathrm{W}$, continuous passive cooling | Wake response $<200\text{–}300\ \mathrm{ms}$; voice call $<150\ \mathrm{ms}$ | Far-field false-wake rate (e.g., $\le 0.05\text{–}0.1\ \mathrm{h}^{-1}$; continuous multi-scenario negative exposure with duration audited via the Poisson bound in [E11-15](#e11-15)), EMC |
| Conference video bar & ceiling array | 4–16 mic linear/planar array (TDM/Dante/USB UAC) | Wall-mounted half-space or ceiling rigid baffle; $5\text{–}8\ \mathrm{m}$ strongly reverberant pickup | Mid-to-high-end DSP/SoC + NPU; total system $5\text{–}25\ \mathrm{W}$, passive/fan cooling | Uplink DSP $20\text{–}40\ \mathrm{ms}$; end-to-end $<150\ \mathrm{ms}$ | Microsoft Teams Rooms (G.122 Weighted Terminal Coupling Loss $\mathrm{TCL}_w$, overall device echo attenuation; ETSI TS 103 224 / 3QUEST), Zoom Rooms |
| Smart automotive cabin | 4–16+ mic headliner & headrest distributed array (same A²B clock domain, zero relative SRO while locked) | Tight cabin strong reflections, $65\text{–}80\ \mathrm{dB\ SPL}$ road/wind noise, $-40\text{ to }+85\,^\circ\mathrm{C}$ wide temperature range | Automotive-grade DSP / cockpit SoC; audio subsystem $2\text{–}8\ \mathrm{W}$ | ICC $\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$ (production typically $4\text{–}10\ \mathrm{ms}$); hands-free per P.1110/P.1120 | ITU-T P.1100–P.1150, automotive silicon AEC-Q100 |
| True Wireless Stereo (TWS) earbuds & smart glasses | 2–4 air-conduction mics + in-ear / bone-conduction Voice Pickup Unit (VPU; low-power PDM/I²S) | Ear-canal occlusion effect, dust mesh / waterproof membrane high-frequency phase shift, strong wind turbulence | Ultra-low-power Bluetooth SoC + DSP; $5\text{–}15\ \mathrm{mW}$ per earbud, $20\text{–}60\ \mathrm{mW}$ for glasses, zero active cooling | Equal-gain Hear-Through first notch $\ge 5\ \mathrm{kHz}$ requires $\le 100\ \mu\mathrm{s}$ (see [§14.10](14_spatial-wearable-arrays.md#sec-14-10), Eq. (14-27) & Fig. 114); speech uplink $<30\text{–}60\ \mathrm{ms}$ | Bluetooth HFP / LE Audio, skin temperature rise & SAR |
| Medical & OTC hearing aids | 2–4 mic binaural wireless cooperation (ultra-low-power PDM + NFMI / BLE Audio) | Ultra-small $7\text{–}12\ \mathrm{mm}$ aperture, earmold acoustic feedback howling, IP68 wax-guard membrane | Dedicated hearing-aid ASIC/DSP; total system $1\text{–}3\ \mathrm{mW}$, $16\text{–}24\ \mathrm{h}$ battery life | Candidate local throughput budget $5\text{–}10\ \mathrm{ms}$, evaluated with actual gain, leakage, and hearing conditions | IEC 60601-2-66 medical electrical safety, FDA 21 CFR 800.30 / ANSI/CTA-2051, OSPL90 hard limiting |
| Industrial Internet of Things (IoT) edge acoustic node | 1–4 mics or ultrasonic MEMS (analog / low-rate PDM + SPI/I²C) | Housing acoustic-port Helmholtz resonance, IP67 waterproof membrane attenuation & phase drift, dust & wide temperature | Dual-stage architecture: always-on analog/digital VAD core ($10\text{–}200\ \mu\mathrm{W}$) + sleeping MCU/NPU ($10\text{–}100\ \mathrm{mW}$ awake) | Event wake $50\text{–}200\ \mathrm{ms}$; battery lifetime $1\text{–}5\ \mathrm{years}$ | Industrial EMC (IEC 61000), hazardous-area explosion-proof (ATEX / IECEx) |

When reading this matrix, watch three hardware and regulatory constraints often overlooked in early prototypes:

- **Acoustic-cavity and waterproof-membrane distortion**: Housing ports and front cavities act as miniature Helmholtz resonators—**short straight ports typically resonate around $8\text{–}15\ \mathrm{kHz}$, whereas elongated narrow ducts or silicone boots pull resonance down into $3\text{–}8\ \mathrm{kHz}$**, adding multi-dB gain peaks and steep phase shifts. Adding IP67/IP68 waterproof breathable membranes (ePTFE) introduces high-frequency loss and unit-to-unit tension scatter causing several to over ten degrees of phase drift (full physical model and calculations live centrally in [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2)). Re-measure array manifolds and WNG after full enclosure assembly whenever using superdirective or deep-null beams.
- **Industrial IoT $\mu\mathrm{W}$ always-on wake-up trade-offs**: Coin-cell and multi-year battery nodes typically adopt a dual-stage wake pipeline: the main processor sleeps while a $10\text{–}200\ \mu\mathrm{W}$ analog envelope detector or ultra-light digital VAD monitors acoustic energy, waking the main MCU/NPU within milliseconds upon threshold crossing to run KWS or diagnostics. Tuning threshold $\tau$ balances miss rate $r_{\mathrm{miss}} = N_{\mathrm{miss}}/N_+$ against hourly false-alarm rate $\nu_{\mathrm{FA}} = N_{\mathrm{FA}}/T_-$ over negative exposure duration $T_-$ (audited via Poisson confidence bounds in [E11-15](#e11-15)).
- **Hearing-device regulatory scopes**: The verified 2025 edition of FDA 21 CFR 800.30 governs its defined OTC air-conduction hearing aids, not all medical hearing instruments; output, noise, distortion, and latency must be tested with the prescribed signals and bands. ANSI/CTA-2051 and IEC 60601-2-66 likewise carry distinct scopes. Power and latency numbers in the table are engineering budgets whose exact Hear-Through delay tolerance depends on actual active-to-passive path gains (see [§14.10](14_spatial-wearable-arrays.md#sec-14-10)).

**Selection takeaways and illustrative BOM breakdown across three flagship product classes.** Hardware Bill of Materials (BOM) and physical aperture frequently dictate the winning front end:

- **Smart speaker (4-mic vs. 6-mic UCA)**: On an $8\ \mathrm{cm}$-diameter tabletop speaker ($r=4\ \mathrm{cm}$) targeting $360^\circ$ coverage to $4\ \mathrm{kHz}$, a 4-mic UCA has adjacent chord $5.66\ \mathrm{cm}$ (alias ceiling $3032\ \mathrm{Hz} < 4\ \mathrm{kHz}$) and exact full-manifold directional ambiguity at $4\ \mathrm{kHz}$; upgrading to 6 mics shrinks the chord to $4.0\ \mathrm{cm}$ and lifts the alias ceiling to $4287.5\ \mathrm{Hz} > 4\ \mathrm{kHz}$ (worked proof in [E11-05](#e11-05)) for two extra MEMS mics.
- **Conference video bar**: Wall-backed $180^\circ$ pickup favors a $30\text{–}40\ \mathrm{cm}$ horizontal linear array paired with an NPU/SoC running 8-mic linear AEC, WPE, and adaptive beamforming to meet Teams Rooms $\mathrm{TCL}_w$ and `3QUEST` limits.
- **TWS earbuds**: Constrained to $5\text{–}15\ \mathrm{mW}$ per bud and $1.2\text{–}1.8\ \mathrm{cm}$ aperture, earbuds pair outer air mics with an in-ear mic or bone-conduction VPU for wind robustness while holding Hear-Through latency at sub-millisecond or $100\ \mu\mathrm{s}$ scales (Chapter 14).

The table below gives an **illustrative order-of-magnitude BOM breakdown** (100k-unit consumer volume reference for teaching cost structure, not supplier quotes; non-recurring engineering (NRE), end-of-line (EOL) test fixtures, and lab certification fees are budgeted separately):

| Audio Front-End BOM Item | 6-Mic Smart Speaker | 8-Mic Video Bar | Single 3-Mic TWS Bud | Primary Cost Drivers |
|---|---:|---:|---:|---|
| MEMS mics + bone/in-ear VPU | $\$1.8\text{–}\$3.0$ | $\$3.2\text{–}\$5.6$ | $\$1.5\text{–}\$2.8$ | 66–69 dB high-SNR MEMS and VPU pricing |
| Codec / multi-ch ADC / TDM | $\$1.2\text{–}\$2.2$ | $\$2.5\text{–}\$4.5$ | Integrated in Bluetooth SoC | Channel count, $105+\ \mathrm{dB}$ dynamic range, shared clock |
| Acoustics (FPC flex PCB / foam / ePTFE) | $\$0.6\text{–}\$1.2$ | $\$1.5\text{–}\$3.0$ | $\$0.4\text{–}\$0.9$ | Airtight gaskets, vibration isolation, IP68 mesh |
| DSP / NPU compute allocation | $\$1.5\text{–}\$3.0$ | $\$5.0\text{–}\$12.0$ | $\$2.0\text{–}\$4.0$ (whole SoC) | Neural separation / WPE load and certification margin |
| **Audio Subsystem BOM Est.** | **$\$5.1\text{–}\$9.4$** | **$\$12.2\text{–}\$25.1$** | **$\$3.9\text{–}\$7.7$** | Excludes 5–30 s EOL acoustic box and lab fees |

Before freezing chip BOM and enclosure budgets, listen to [Chapter 10, §10.3.2 Real-Speech Engineering Fault Clinic G09](10_engineering-practice.md#sec-10-3-2) to hear how ADC clipping, $100\ \mathrm{ppm}$ SRO drift, and spectral-subtraction musical noise degrade speech, then open the [Pipeline & Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en) to check window lengths, hop sizes, module toggles, and per-frame compute budgets across these product classes.

#### Scenario Condition Shifts and Smart Automotive Cabin Hard Boundaries

With hardware budgets established, the table below uses four representative acoustic scenarios to illustrate how pipelines adapt as field constraints change:

| Scenario | Condition Shift | How the Architecture Adapts |
|---|---|---|
| Voice terminal with loudspeaker | Wake-up or voice calls required during active media playback | AEC becomes mandatory; digital reference tap must capture actual mixing, equalization, and playback gain. Circular, linear, or planar geometry follows coverage sector and industrial form factor. Do not cascade WPE by default without pronounced late reverberation. |
| Conference room | Infrequent multi-speaker overlap; downstream consumes a single meeting audio stream | Compare multi-beam selection against adaptive beamforming first. Add separation only when overlapping speech causes task failure *and* independent streams are required. Decide WPE via room measurements at far distances and long $T_{60}$. |
| Automotive cabin | Microphones span multiple asynchronous clock domains | Resolve SRO and hardware timestamping before attempting multi-zone beamforming. Playback reference must cover music, navigation prompts, and telephony mixes. Validate across idle, highway cruise, open-window, and HVAC states separately. |
| Earbuds or hearing devices | Monitoring path is acutely sensitive to latency and battery power | Separate signal chains may serve local ear-monitoring vs. uplink telephony. Fixed two-mic beamforming and lightweight NS are candidate baselines; regulatory limits, feedback stability, fit variation, and hearing safety take precedence. See [Extended Topic III, §§14.5–14.10](14_spatial-wearable-arrays.md#sec-14-5) for irregular-frame Binaural Signal Matching and Magnitude Least Squares (BSM/MagLS), interaural coherence preservation, wind-robust cross-modal own-voice fusion, and Hear-Through comb-filter design (two-path derivation and plot in [§14.10](14_spatial-wearable-arrays.md#sec-14-10), Eq. (14-27) & Fig. 114). |

Reading across the table shows how small mounting or tap-point changes alter the design. In conference pickup, a wall-mounted video bar needs only forward $180^\circ$ coverage and fits a horizontal linear array, whereas a table-center speakerphone requires $360^\circ$ azimuthal coverage and naturally moves to a uniform circular array.

Similarly, although a digital AEC reference captures mixing and DSP effects, it never sees downstream analog amplifier clipping or loudspeaker harmonic distortion. Choosing between an amplifier voltage/current sense reference, nonlinear residual echo suppression, or playback-level limiting in wake-word bands must follow BOM limits and enclosure measurements (see Chapter 6 and Chapter 10, Fig. 22).

Among all product classes, **smart automotive cabins** concentrate international standards, bus clocking, near-field arrays, and ultra-low latency into three coupled design dimensions:

- **Aligning with ITU-T P.1100–P.1150**: Map each feature early to the governing International Telecommunication Union Telecommunication Standardization Sector (ITU-T) clause. Hands-free cellular calling corresponds by bandwidth to **ITU-T P.1100** (narrowband, $300\text{–}3400\ \mathrm{Hz}$), **P.1110** (wideband, $100\text{–}7000\ \mathrm{Hz}$), and **P.1120** (super-wideband and fullband), auditing double-talk clipping, send delay, echo loss, and road-noise quality; digital subsystems and short-range links follow **P.1130**.

    Post-crash emergency calling (eCall) is governed by **P.1140**, preserving intelligibility under extreme cabin transients such as airbag deployment or broken windows. Real-time front-to-rear **ICC** is governed by **P.1150**, focusing on closed-loop howling stability margin, listening effort, spatial cues, and reinforcement delay ceilings.

- **A²B timing and clock domains.** Roof and headrest microphones can share an A²B clock domain. While subordinate nodes remain locked to the main clock, they have no relative sampling-rate drift from independent oscillators. Alignment still requires the startup offset and fixed node delays. For the AD2426/7/8 family at $48\ \mathrm{kHz}$, latency from the I²S/TDM interface on one transceiver to the corresponding interface on another is slightly over two sample periods, below $50\ \mu\mathrm{s}$. Microphone, converter, and processor buffering add their own delays. See [the ADI data sheet, p. 4](https://www.analog.com/media/en/technical-documentation/data-sheets/ad2426-ad2427-ad2428.pdf#page=4).

    Once Bluetooth phones, USB accessories, or Ethernet links across Electronic Control Units (ECUs) with independent oscillators enter the chain, relative SRO reaches tens to hundreds of ppm. With fast clock $f_s(1+\varepsilon)$ and slow clock $f_s$, sample index $n$ occurs at physical time $T = n/f_s$ on the slow clock and at $n/[f_s(1+\varepsilon)] = T/(1+\varepsilon)$ on the fast clock. Subtracting gives the exact same-index skew $\Delta t = T - T/(1+\varepsilon) = \varepsilon T/(1+\varepsilon)$ (approximately $\varepsilon T$ at hundred-ppm scales).

    If each re-alignment leaves residual offset $b$ and drift is bounded by $\varepsilon_{\max}$, keeping total skew within $B$ forces period $T \le (B - b)(1+\varepsilon_{\max})/\varepsilon_{\max}$. At $B = 100\ \mu\mathrm{s}$, $b = 20\ \mu\mathrm{s}$, and $\varepsilon_{\max} = 90\ \mathrm{ppm}$, the remaining budget is $B - b = 80\ \mu\mathrm{s}$, so $(80\ \mu\mathrm{s})(1 + 9\times 10^{-5})/(9\times 10^{-5}) \approx 0.89\ \mathrm{s}$—tighter than $1.25\ \mathrm{s}$ under residual-free $80\ \mathrm{ppm}$.

    Uncompensated microsecond drift collapses cross-node MVDR nulls and multi-channel AEC within seconds (see [E11-01](#e11-01), [E11-07](#e11-07), and [E11-21](#e11-21)), making hardware timestamping and online Asynchronous Sample Rate Conversion (ASRC) mandatory upfront.

- **Headrest zone isolation LCR and the ICC $<15\ \mathrm{ms}$ comb-filter constraint**: Multi-zone cabins use near-field headrest differential arrays so occupants can wake the system independently. Let $P_{z\leftarrow z}$ be zone $z$'s output speech power when its own occupant speaks, and $P_{z\leftarrow q}$ be crosstalk leaked from adjacent seat $q\ (q\ne z)$ at equal vocal effort.

    In ICC mode, rear listeners hear two copies of the same voice: airborne direct sound from the front row, plus speaker reinforcement arriving $\Delta_{\mathrm{Rx}} > 0$ (several to tens of milliseconds) later. Across frequency, the two waves alternate between constructive peaks and destructive dips, carving teeth across the spectrum like a comb. Perceptually, the voice turns hollow and muffled as if spoken through a metal pipe, taking on a robotic metallic coloration as delay grows.

    Assuming illustrative relative pressure ratio $0<g<1$ at the ear and factoring out direct-wave phase, the Local-to-Crosstalk Ratio (LCR) and normalized two-path power transfer function $|H_{\mathrm{ICC}}(f)|^2$ are:

$$
\begin{aligned}
\mathrm{LCR}_{z,q} &= 10\log_{10}\!\left(
  \frac{P_{z\leftarrow z}}{P_{z\leftarrow q}}\right), \\
\left|H_{\mathrm{ICC}}(f)\right|^2 &=
  \left|1 + g\,e^{-\mathrm{j}2\pi f\Delta_{\mathrm{Rx}}}\right|^2 \\
&= 1 + g^2 + 2g\cos\!\left(2\pi f\Delta_{\mathrm{Rx}}\right), \\
f_m &= \frac{2m + 1}{2\Delta_{\mathrm{Rx}}},
  \qquad m = 0, 1, 2, \dots
\end{aligned}\tag{11-2}
$$

Equation (11-2) captures three cabin boundaries. First, for comb notches and ripple: setting $\cos(2\pi f\Delta_{\mathrm{Rx}}) = -1$, i.e. $2\pi f\Delta_{\mathrm{Rx}} = (2m+1)\pi$, drops power to valley $(1-g)^2$ at the notch frequencies $f_m = (2m+1)/(2\Delta_{\mathrm{Rx}})$; setting $\cos = +1$ hits peak $(1+g)^2$, giving peak-to-valley ripple $20\log_{10}\frac{1+g}{1-g}$ ($19.1\ \mathrm{dB}$ at $g=0.8$).

Next, for $\mathrm{LCR}_{z,q}$: a headrest sits $15\text{–}25\ \mathrm{cm}$ from its occupant versus $70\text{–}100\ \mathrm{cm}$ from the adjacent occupant with head-shadow occlusion, giving $10\text{–}15\ \mathrm{dB}$ of raw isolation from near-field spreading and a delay-and-sum beamformer (DSB) alone. Distilling the matched-input five-array comparison in [E11-21](#e11-21) (hard limits: $\mathrm{LCR}_{1,2}\ge 25\ \mathrm{dB}$, $\mathrm{WNG}\ge -3\ \mathrm{dB}$, double-talk loss $\le 1\ \mathrm{dB}$) pinpoints why each architecture succeeds or fails:

| Five Cabin Array Candidates | $\mathrm{LCR}_{1,2}$ | WNG | Double-Talk Loss | Elimination Cause or Pass Verdict |
|---|---:|---:|---:|---|
| Overhead center 2-mic DSB | $2.53\ \mathrm{dB}$ | $+2.70\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Too far from mouth; insufficient isolation (Fail) |
| Driver headrest 2-mic DSB | $10.89\ \mathrm{dB}$ | $+2.29\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Near-field spreading alone falls short of $25\ \mathrm{dB}$ (Fail) |
| Driver headrest 2-mic LCMV | $31.07\ \mathrm{dB}$ | $-9.25\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | Deep null on $4\ \mathrm{cm}$ spacing explodes self-noise (Fail) |
| A²B cross-zone (no DT freeze) | $11.24\ \mathrm{dB}$ | $-0.64\ \mathrm{dB}$ | $1.31\ \mathrm{dB}$ | Reverse driver leakage self-cancels speech in DT (Fail) |
| **A²B cross-zone (power-ratio freeze)** | **$36.26\ \mathrm{dB}$** | **$+1.13\ \mathrm{dB}$** | **$0.65\ \mathrm{dB}$** | **Sole architecture passing all hard gates** |

Three physical insights explain the bottom three rows:

1. **Why a deep null across $4\ \mathrm{cm}$ explodes self-noise**: At $1\ \mathrm{kHz}$ ($\lambda \approx 34\ \mathrm{cm}$), passenger waves reach two $4\ \mathrm{cm}$-spaced headrest mics with almost identical phase; canceling them forces huge opposing weights that amplify uncorrelated mic self-noise by nearly $10\ \mathrm{dB}$ ($\mathrm{WNG} = -9.25\ \mathrm{dB}$).
2. **Why A²B cross-zone cancellation stays quiet**: Instead of squeezing a null out of $4\ \mathrm{cm}$, A²B fetches the passenger headrest mic as a high-SNR crosstalk reference; subtracting it with a modest gain ($\approx 0.27$) delivers $36\ \mathrm{dB}$ isolation without inflating thermal noise.
3. **Why double-talk power-ratio freezing is essential**: The passenger mic also picks up weak reverse leakage from the driver. If adaptive weights keep updating during double-talk, the filter subtracts the driver's own speech as residual error; freezing updates whenever driver power dominates preserves near-end voice.

Next, unpack **ICC acoustic path delays and maximum safe reinforcement gain** (full steps in [E11-22](#e11-22)). Let $t_{\mathrm{dir}}$ be direct front-to-rear air delay, $t_{\mathrm{DSP}} = t_{\mathrm{mouth\to mic}} + t_{\mathrm{elec}}$ be front-end processing delay, $t_{\mathrm{spk\to ear}}$ be rear speaker-to-ear delay, $t_{\mathrm{spk\to mic}}$ be cabin return delay, and $|\beta_{\mathrm{fb}}|$ be the broadband return magnitude bound:

- **Forward excess reinforcement delay**: $\Delta_{\mathrm{Rx}}=(t_{\mathrm{DSP}}+t_{\mathrm{spk\to ear}})-t_{\mathrm{dir}}$. With $t_{\mathrm{dir}}=5\ \mathrm{ms}$ and $t_{\mathrm{spk\to ear}}=1\ \mathrm{ms}$, a $12\ \mathrm{ms}$ short FIR yields $\Delta_{\mathrm{Rx}}=8\ \mathrm{ms}<15\ \mathrm{ms}$ (passing **ITU-T P.1150** with $25$ comb notches across $300\text{–}3400\ \mathrm{Hz}$), whereas a $26\ \mathrm{ms}$ lookahead neural chain hits $22\ \mathrm{ms}$ ($68$ notches, $19.1\ \mathrm{dB}$ ripple—eliminated).
- **Closed-loop delay and max safe gain**: Much like holding a karaoke mic too close to a loudspeaker, sound loops around "front mic $\rightarrow$ amplifier $\rightarrow$ rear speaker $\rightarrow$ cabin air $\rightarrow$ front mic"; whenever a frequency returns in phase with round-trip gain $\ge 0\ \mathrm{dB}$, faint noise snowballs into piercing howling. Loop delay is $\tau_{\mathrm{loop}}=t_{\mathrm{elec}}+t_{\mathrm{spk\to mic}}$ ($11+5=16\ \mathrm{ms}$, giving $50$ in-phase potential howling frequencies in band). Reserving $\mathrm{GM}_{\min}\ge 6\ \mathrm{dB}$ caps safe gain at $G_{\mathrm{ICC,\max}}=-20\log_{10}|\beta_{\mathrm{fb}}|-\mathrm{GM}_{\min}$; for $-18\ \mathrm{dB}$ cabin return, maximum safe gain is **$12.0\ \mathrm{dB}$** ($\approx 3.98\times$, distinct from the residual-echo test in P.1150 Annex D).

![Figure 162: Four-dimensional hard-constraint envelope and engineering selection funnel across six product form factors](../figures_en/fig162_product_envelope_funnel.png)

Figure 162 synthesizes §11.4 into one visual overview. Panel (a) maps effective aperture versus latency redline on log-log axes with bubble size encoding power across all six form factors from the §11.4 matrix—hearing aids, TWS earbuds and smart glasses, smart speakers, conference video bars, smart automotive cabins, and industrial IoT edge nodes. Milliwatt hearing aids ($7\text{–}12\ \mathrm{mm}$ aperture, $1\text{–}3\ \mathrm{mW}$) and TWS/smart glasses sit in the compact low-power corner, smart speakers and microwatt always-on industrial IoT nodes occupy relaxed-latency zones, while large-aperture conference video bars and smart cabins ($>100\ \mathrm{cm}$ distributed aperture, $<15\ \mathrm{ms}$ ICC ceiling) anchor the opposite end.

Panel (b) collapses selection into a four-gate funnel: aperture, latency, compute/power/thermal budget, and certifications yield the viable front-end architecture.

<a name="sec-11-5"></a>

### 11.5 Writing Candidate Designs as Verifiable Specifications

<a name="sec-11-5-1"></a>

#### 11.5.1 Write Specifications and Evidence Protocols First

Selection debates cannot stop at verbal adjectives; to compare candidate designs fairly, a specification must lock down nine categories item by item:

| Category | Required Specification Content |
|---|---|
| Task | Inputs, outputs, target source count, whether identity continuity is required |
| Geometry | Sensor coordinates, dimensional tolerances, acoustic ports and occlusions, operating band |
| Scenarios | Distances, angles, room acoustics, noise types, playback levels, and motion states |
| Pipeline | Enabling conditions, tap points, bypass logic, and control signals for every module |
| Resources | RTF on target hardware, measured per-frame runtime bounds, peak memory, average/peak power, and measurement conditions |
| Cost | Target production volume, BOM procurement cost; non-BOM interface/mechanical costs, calibration, and maintenance listed separately without double-counting BOM items; one-time non-recurring engineering (NRE) vs. per-unit recurring cost |
| Latency | Lookahead, buffering, compute, operating-system (OS) scheduling, and decoding along the critical path |
| Metrics | Task metrics, speech distortion, stability margins, confidence intervals, and sample sizes |
| Exception handling | Defined fallback behavior under dead channels, low DOA confidence, network dropouts, and CPU overload |

This table acts as both a project charter and an ablation control matrix. Start with a minimal runnable baseline containing only essential blocks, then introduce one candidate module at a time while logging task gains, near-end speech distortion, latency, power, and new failure cases together.

When two modules interact statistically or nonlinearly (e.g., WPE reshaping covariance for adaptive beamforming, or beam nulls altering residual noise spectra for neural NS), run a full $2\times 2$ factorial ablation (see [E11-12](#e11-12)) instead of greedy single-module additions. Remove any dereverberation block that fails to reduce target-room errors, or any separator that raises Scale-Invariant Signal-to-Distortion Ratio (SI-SDR) while worsening downstream WER via artifacts.

Open-source implementations must likewise be screened by task assumptions—a project name never substitutes for algorithmic preconditions:

- PortAudio handles device audio I/O, not cross-device clock synchronization.
- ONNX Runtime executes model graphs, without prescribing model training objectives.
- `pyroomacoustics` suits room and array prototyping, without proving real-time execution on target embedded hardware.
- WebRTC AEC3 provides a reference real-time echo-control pipeline, whose internal tuning constants are not default values for other hardware products.

When adopting open-source packages, record the canonical repository URL, pinned commit hash or release tag, license, supported platforms, I/O contracts, maintenance status, and minimal regression tests inside the specification (see §10.6.1).

Passing unit tests on a pedagogical baseline verifies mathematical conventions and boundary cases rather than target-device acceptance; production toolchains, peripheral library semantics, and embedded runtimes are covered in [Chapter 10, §10.5](10_engineering-practice.md#sec-10-5), [§10.6.1](10_engineering-practice.md#sec-10-6-1), and [Industrial Deployment Research](../codes/chapters/ch00/research_en/03_industrial_deployment.md), while this chapter formulates falsifiable acceptance gates.

Before reading enterprise conferencing limits, distinguish the physical difference between two European Telecommunications Standards Institute (ETSI) background-noise standards. Legacy **ETSI ES 202 396-1** plays 4.1-channel background noise equalized at a single Head and Torso Simulator (HATS, an acoustic test mannequin with artificial pinnae) binaural point—preserving single-point spectrum and loudness for handsets, but not multi-mic spatial coherence. Modern multi-mic certification uses **ETSI TS 103 224**, jointly equalizing an **8-loudspeaker 3D sound-field ring** across a multi-microphone spatial grid so the **inter-microphone spatial coherence matrix** matches real cafés and offices, preventing beamformers from scoring artificially high on decorrelated lab noise.

Under these reproduced noise fields, **ETSI TS 103 106 (`3QUEST`, 3-fold Quality Evaluation of Speech in Telecommunications)** scores noisy speech along three dimensions: speech quality (`S-MOS`), background noise suppression (`N-MOS`), and overall quality (`G-MOS`).

With spatial noise fields and `3QUEST` defined, commercial conference-terminal thresholds can be interpreted properly by pinning specification edition, device class, Standard vs. Premium tier, and acoustic measurement points. For example, the public [Microsoft Teams Audio Specification v5.0](https://download.microsoft.com/download/1/2/5/125f0389-d733-4951-9117-d36589f3c86c/V5%20Release.zip) sets Standard/Premium shared-speakerphone echo-loss limits at $\mathrm{TCL} > 50 / > 56\ \mathrm{dB}$ (Teams $\mathrm{TCL}$ corresponds to the ITU-T G.122 weighted terminal coupling loss $\mathrm{TCL}_w$ cited in §11.4, with weighting and test points governed by the specification clause) and `3QUEST` `S-MOS` / `N-MOS` minima at $3.5/2.9$ and $3.8/3.2$.

All of these limits apply strictly together with the specification's test signals, volumes, and send/receive endpoints—they must not be flattened into a universal $3.8$ floor or a pure DSP-time budget. In product reviews, measured intervals are screened via the three-state rule in Eq. (11-3) below (illustrated in [E11-22](#e11-22)), while formal certification follows the governing specification and authorized lab procedure.

**Commercial Ecosystem Audio Certification Highlights (CarPlay, Android Auto, Alexa Voice Service [AVS]).** Automotive head units and consumer far-field terminals entering commercial ecosystems should treat ecosystem-level test dimensions as upfront hard constraints (checking exact limits against the governing release):

- **Apple CarPlay**: Combines **ITU-T P.1100 / P.1110** (plus super-wideband extensions) with the **Apple Accessory Interface Specification (AIS)** to audit both hands-free telephony and Siri voice barge-in (interrupting active playback by voice)—constraining send/receive frequency masks, idle noise floor, round-trip delay, double-talk attenuation, and echo loss without clipping ASR capture audio.
- **Android Auto**: Enforces **Google Automotive Audio Certification**, requiring a clean linear AEC path for voice-assistant capture—auditing both Echo Return Loss (ERL, passive hardware acoustic coupling loss) and Echo Return Loss Enhancement (ERLE, additional echo attenuation provided by AEC) without aggressive nonlinear clipping or hard gating that harms ASR—strict microphone-to-head-unit latency bounds, and deterministic mute/ducking timing during navigation and media barge-in.
- **Amazon Alexa Voice Service (AVS, Far-Field Alexa)**: Evaluates loudspeaker-equipped devices across $360^\circ$ azimuths for wake-word false-accept and false-reject rates under $60\text{–}75\ \mathrm{dB\ SPL}$ self-playback barge-in and directional noise, requiring low-latency AEC reference alignment and smooth audio-ducking handover immediately upon trigger.

**Division of Labor Across Speech Front-End Acceptance Metrics.** To prevent mixing listening scores, echo loss, ASR accuracy, and real-time budgets in one review sheet, the table below summarizes each metric family's role, reference requirement, and typical misuse:

| Metric Family | Key Metrics & Standards | Reference Needed? | What It Measures | Common Misuse |
|---|---|---|---|---|
| Speech quality & intelligibility | `PESQ / POLQA / STOI / DNSMOS` ([Chapter 10, §10.5](10_engineering-practice.md#sec-10-5)) | First three need aligned clean speech; `DNSMOS` is reference-free | Target distortion, intelligibility, and single-channel naturalness | Applying synthetic clean references to real recordings; trusting `DNSMOS` while consonants or WER degrade |
| Multi-mic noisy telephony | `ETSI TS 103 224` + `3QUEST` (`S/N/G-MOS`) | Calibrated 8-speaker sound field and HATS setup; no clean waveform | Speech quality, noise suppression, and overall quality in coherent noise | Substituting single-point `ES 202 396-1` for 8-speaker spatial fields; merging all three MOS floors |
| Echo & full-duplex double-talk | `G.122 TCL_w`, `ERL / ERLE`, `ITU-T P.340` | Synchronized far-end playback and near-end test signals | Overall device echo loss, algorithmic echo cancellation, and duplex switching | Confusing passive hardware `ERL` with algorithmic `ERLE`; testing single-talk while skipping double-talk |
| Recognition & speaker attribution | `WER / ORC-WER / cpWER / sa-WER / tcpWER` | Frozen human transcripts, utterance cuts, and word timestamps | Word accuracy, cross-slot continuity, real-name attribution, and timing | Splitting utterances to relax `ORC-WER`; pooling scenes to dilute hard-case word errors |
| Array physics & zone isolation | `WNG`, `DI`, `LCR` | Known steering manifold or per-source powers; no speech reference | Sensor self-noise robustness, diffuse directivity, and multi-zone isolation | Using 3D diffuse `DI` for directional interferers; forcing tiny-aperture nulls that collapse `WNG` |
| Real-time & power budgets | `RTF`, end-to-end `p99`, device power | Common-clock measurement on target silicon; no acoustic reference | Per-frame deadline compliance, tail timeouts, and battery/thermal margin | Replacing deadline checks with mean `RTF < 1`; dropping hung requests from the `p99` denominator |

**Real-recording worked example: Why passing a full-clip average masks local worst-window violations.** Many acceptance disputes occur when a full-file summary passes yet listeners hear glaring distortion during the first two seconds. Let us check real public recording R01 from Chapter 2 (from [DEMAND](https://zenodo.org/records/1227121); see [R01 notes](../codes/chapters/README_EN.md#real-audio-r01)): a $16\ \mathrm{kHz}$, $10\ \mathrm{s}$ synchronous 16-microphone natural river-stream recording archived alongside its zero-delay equal-weight averaged (round-to-nearest-even) mono 16-bit PCM file.

Suppose a simplified model ignores inter-channel noise cross-correlation, predicting that 16-channel averaging reduces noise power to $1/16$ of the single-mic average, and caps deviation above this diagonal prediction at $6\ \mathrm{dB}$. Writing $x_{m,n}$ for raw signed 16-bit PCM integers and $y_n$ for the averaged integer output over any half-open window $\mathcal{I}$, the power ratio depends solely on two integer sums of squares:

- Array-averaged output integer sum $E_y = \sum_{n\in\mathcal{I}} y_n^2$, and 16-channel input integer sum $E_x = \sum_{m=1}^{16}\sum_{n\in\mathcal{I}} x_{m,n}^2$;
- Separating the two factors of $1/16$ in $16^2$: dividing total 16-channel input energy $E_x$ by $16$ gives the **single-microphone mean energy** $E_x / 16$, and averaging 16 uncorrelated noise channels shrinks output power by a second factor of $1/16$, yielding the diagonal prediction $\frac{1}{16}\left(\frac{1}{16} E_x\right) = E_x / 16^2$ (window length and the $32768^2$ scale cancel identically), with deviation $10\log_{10}\!\left(16^2 E_y / E_x\right)$.

Across the full $10\ \mathrm{s}$ clip, $E_y \approx 3.11\times 10^8$ and $E_x \approx 3.02\times 10^{10}$ give $256 E_y / E_x \approx 2.6393$, or $4.2148\ \mathrm{dB}$ (direct floating-point averaging gives $2.6392$ and $4.2147\ \mathrm{dB}$)—comfortably under $6\ \mathrm{dB}$.

Tightening the spec to "every pre-fixed non-overlapping $1\ \mathrm{s}$ window must stay within $6\ \mathrm{dB}$," however, gives $E_y \approx 2.13\times 10^7$ and $E_x \approx 6.25\times 10^8$ in Window 1 $[0, 16000)$—a **$9.4000\ \mathrm{dB}$** violation—followed by $8.9257\ \mathrm{dB}$ and $8.8156\ \mathrm{dB}$ in Windows 2 and 3. Strong low-frequency coherent flow noise during the first $3\ \mathrm{s}$ adds in phase across closely spaced sensors, while only the trailing 7 windows fall below $6\ \mathrm{dB}$; full-clip averaging hid $3\ \mathrm{s}$ of failure inside a $7\ \mathrm{s}$ quiet tail. Verify per-window sums from the repository root via:

```bash
.venv/bin/python -m codes.chapters.ch02.examples.prepare_real_recordings --check
```

<a name="sec-11-5-2"></a>

#### 11.5.2 Complete Decision Walkthrough: Continuous Transcription of Unenrolled Participants

Let us turn §§11.1–11.2 into a hard-constraint screening table. Suppose a conference room hosts 2–6 un-enrolled talkers walking in and out freely, with at most two speaking simultaneously; the front end must stream complete content to ASR with measurable end-to-end latency budgeted for hardware testing:

| Condition or Evidence | Single-Stream Mask Beamformer | Two-Stream CSS | Voiceprint-Enrolled TSE | Decision |
|---|---|---|---|---|
| Must preserve content of both overlapping talkers | Single stream may drop one talker; fails hard constraint | Two streams carry up to two simultaneous talkers by design, matching requirement | Extracts only one pre-designated target at a time; fails "all unknown speakers" constraint | Retain two-stream CSS candidate |
| Total participants vary between 2 and 6 over time | Can steer to current target, but omits full set | Up to 6 speakers time-share two output slots across turns; must verify silent-slot suppression and cross-block stitching | Requires prior target cue per participant, unavailable here | Log CSS participant-to-slot management risks |
| Continuous long recordings | Streamable | Must specify chunk length, left/right context, stitching, and state resets | Streamable if model supports it, but already eliminated functionally | Schedule latency benchmarks for CSS |
| Identity and recognition scoring | Single-target WER ignores discarded talker's words | Score raw slots via ORC-WER under frozen protocol; evaluate cpWER or sa-WER after downstream speaker diarization/attribution | Would require wrong-target and spoofing tests | Accept initially under enrollment-free transcription protocol |
| Resource and quality evidence | Retain as low-cost comparison baseline | Measure p50/p95/p99 latency, RTF, peak memory (RAM), omissions, and WER on target hardware | Eliminated by functional constraint; excluded from performance shootout | Adopt CSS only upon verified net empirical gain |

Three engineering takeaways stand out in this table:

1. **Participant count vs. slot count**: "2–6 total participants" does not conflict with "two CSS output streams"—slot count tracks peak *instantaneous* overlap (2), allowing all 6 speakers to share those two slots across turns.
2. **Keep the baseline until hardware proves net gain**: The table does not crown two-stream CSS before target-silicon tests confirm compute cost, stitching artifacts, and WER gain; the single-stream mask beamformer remains on the bottom row as a zero-permutation baseline.
3. **Hard constraints depend on task definition**: Switching the back end to a single-stream Serialized Output Training (SOT) multi-speaker ASR, or scoping the product to "extract only an enrolled moderator," reshapes the feasible set immediately.

<a name="sec-11-5-3"></a>

#### 11.5.3 Hard Constraints Must Distinguish Pass, Fail, and Undetermined [★★ Advanced]

When auditing quantitative limits, state first whether each redline bounds a deterministic worst-case ceiling or a random quantile / tail probability. "No single frame exceeds the hop period" is deterministic, whereas "heavy-load end-to-end latency p99 $\le 150\ \mathrm{ms}$" is probabilistic: quoting the sample maximum of 20 runs or an average $\mathrm{RTF} < 1$ misses long-tail timeouts.

Freeze timing endpoints and statistical denominators upfront. Treating each triggered request as one trial, any request failing to return valid output before cutoff (timeout or hang) takes latency $+\infty$ and stays in the denominator; computing p99 over returned requests only (see [E11-04](#e11-04)) rewards unreliable systems with artificially low latencies.

By the inverse cumulative distribution function (CDF), population $\mathrm{p99} \le 150\ \mathrm{ms}$ is equivalent to single-request violation probability $p = P(L > 150\ \mathrm{ms}) \le 1\%$. If test instrumentation drops a log file, flag it separately as missing instrumentation and re-run rather than conflating it with algorithm failure.

Use the endpoints $[\ell,u]$ for the three-state decision. A deterministic bound covers the value under its stated physical assumptions. A confidence interval obtained from finite tests carries the coverage guarantee of its prespecified procedure. Apply the rules below to upper limits $v\le b$ such as latency and lower limits $v\ge a$ such as WNG, LCR, $\mathrm{TCL}_w$, and `3QUEST` MOS:

$$
\begin{aligned}
\mathcal{V}_{\le}([\ell, u], b) &= \begin{cases}
\text{pass}, & u \le b, \\
\text{fail}, & \ell > b, \\
\text{undetermined}, & \ell \le b < u \text{ or metric missing},
\end{cases} \\
\mathcal{V}_{\ge}([\ell, u], a) &= \begin{cases}
\text{pass}, & \ell \ge a, \\
\text{fail}, & u < a, \\
\text{undetermined}, & \ell < a \le u \text{ or metric missing}.
\end{cases}
\end{aligned}\tag{11-3}
$$

The logic of Eq. (11-3) is symmetric: for $v \le b$, pass only when the worst upper endpoint $u \le b$ and fail immediately when $\ell > b$; for $v \ge a$, pass only when the worst lower endpoint $\ell \ge a$ and fail when $u < a$. Any interval straddling the threshold—or any unmeasured metric on target hardware (see [E11-14](#e11-14), [E11-20](#e11-20), and [E11-22](#e11-22))—resolves honestly to `undetermined`.

Across $M$ simultaneous hard constraints, a single `fail` eliminates the candidate, all $M$ must `pass` to qualify, and all other cases stay `undetermined`. Likewise, asserting deterministic dominance between interval-uncertain candidates A and B requires every worst-case bound of A to be at least as good as B's best-case bound (see [E11-14](#e11-14)).

How do we compute an upper confidence bound $u$ on an unknown violation rate $p \in [0, 1]$ from $k$ failures in $n$ i.i.d. sessions? Use the two-row selector table below first, then follow the progression from exact $k=0$ to exact general $k$ (Clopper–Pearson) to closed-form Wilson approximation:

| Use Case | Recommended Bound | Key Properties and Boundary |
|---|---|---|
| Formal release gates, multi-scenario Bonferroni guarantees, zero-failure or small $n$ | **Exact binomial ($k=0$ closed form / general-$k$ Clopper–Pearson)** | Strictly guarantees finite-sample coverage $\ge 1-\alpha$; mildly conservative; general $k$ uses Beta quantile |
| Fast dev-time estimates, large-sample dashboards, calculator checks | **Wilson score approximation** | Closed-form radical, strictly positive at $k=0$; coverage is asymptotic and can under-cover at small $n$ |

**Step 1: Exact binomial upper bound for zero failures ($k=0$).** Intuitively, "0 failures in 20 trials" does not prove risk below $1\%$—even if true risk is $10\%$, passing 20 times in a row happens with probability $0.9^{20} \approx 12.2\%$.

Formally, $n$ independent sessions succeed with probability $(1 - p)^n$. Setting the probability of lucky zero failures at true risk $p_{\mathrm{U}}$ equal to significance level $\alpha$ ($\alpha = 0.05$ for one-sided $95\%$) gives $(1 - p_{\mathrm{U}})^n = \alpha$, so $p_{\mathrm{U}} = 1 - \alpha^{1/n}$. Imposing $p_{\mathrm{U}} \le p_0$ yields $\alpha^{1/n} \ge 1 - p_0$; taking logarithms and dividing by $\ln(1 - p_0) < 0$ reverses the inequality:

$$
\begin{aligned}
p_{\mathrm{U}} &= 1 - \alpha^{1/n}, \\
p_{\mathrm{U}} \le p_0 &\Longleftrightarrow
  n \ge \left\lceil \frac{\ln\alpha}{\ln(1 - p_0)} \right\rceil.
\end{aligned}\tag{11-4}
$$

Limit check: $p_{\mathrm{U}}$ is dimensionless and decays smoothly to $0$ as $n \to \infty$. At $n = 20, \alpha = 0.05$, Eq. (11-4) gives $p_{\mathrm{U}} \approx 13.91\%$; certifying $p_0 = 1\%$ requires pre-committing to at least $n \ge \lceil \ln 0.05 / \ln 0.99 \rceil = 299$ zero-failure sessions (see [E11-08](#e11-08)).

**Step 2: Exact Clopper–Pearson upper bound for general failure counts ($k \ge 0$).** Stress testing often produces $k = 1, 2, \dots$ sporadic timeouts. Generalizing "0 failures" to "at most $k$ failures" sets the binomial lower-tail sum equal to $\alpha$ for $0 \le k < n$ (and $p_{\mathrm{U,CP}} = 1$ when $k = n$):

$$
\begin{aligned}
\sum_{i=0}^{k}\binom{n}{i}p_{\mathrm{U,CP}}^i(1 - p_{\mathrm{U,CP}})^{n-i}
  &= 1 - I_{p_{\mathrm{U,CP}}}(k + 1,\, n - k) = \alpha, \\
p_{\mathrm{U,CP}}
  &= \mathrm{Beta}^{-1}(1 - \alpha;\, k + 1,\, n - k).
\end{aligned}\tag{11-5}
$$

Here $I_p(a, b)$ is the regularized incomplete Beta function, evaluated numerically via `scipy.stats.beta.ppf(1 - alpha, k + 1, n - k)`. Repeated integration by parts proves that the discrete binomial sum for "at most $k$ failures" equals the right-tail area $1 - I_p(k+1, n-k)$ of a $\mathrm{Beta}(k+1, n-k)$ distribution; setting it to $\alpha$ therefore reads off a single Beta quantile instead of solving a degree-$n$ polynomial. Check the limit $k = 0$: the sum reduces to $(1 - p_{\mathrm{U,CP}})^n = \alpha$, recovering Eq. (11-4) identically.

As an engineering anchor, observing $k = 1$ timeout in $n = 100$ independent sessions ($\hat{p} = 1\%$, right on $p_0 = 1\%$) gives $p_{\mathrm{U,CP}} \approx 4.66\%$ at $\alpha = 0.05$—well above $1\%$, so Eq. (11-3) returns `undetermined`. Because Bonferroni multi-scenario guarantees require valid finite-sample coverage on each individual scenario, formal joint gates should use exact bounds Eqs. (11-4)–(11-5) (see §11.5.5; practiced in [E11-11](#e11-11)).

**Step 3: Closed-form quick approximation—Wilson score upper bound.** For hand calculations without a Beta quantile solver (see [Appendix C, §18.5.4](18_appendix-advanced-math.md#sec-18-5-4)), avoid the naive Wald normal approximation $\hat{p} + z\sqrt{\hat{p}(1-\hat{p})/n}$ (empirical proportion $+ z \times$ standard error), whose radical vanishes at $k = 0$ to claim zero risk.

Wilson (1927) retained the **unknown true variance** $p(1-p)/n$ in the score denominator, setting empirical proportion $\hat{p} = k/n$ at $z$ true standard deviations below $p$:

$$
\frac{\hat{p} - p}{\sqrt{p(1 - p)/n}} = -z.
$$

Take $z = z_{1-\alpha}$ for a one-sided $1-\alpha$ upper bound ($z_{0.95} \approx 1.6449$ at $95\%$), or $z = z_{1-\alpha/2} \approx 1.9600$ for the upper endpoint of a two-sided $1-\alpha$ interval (as in Chapter 4, §4.2 Fig. 13 and E04-08).

Squaring both sides gives $(\hat{p} - p)^2 = \frac{z^2}{n}p(1 - p)$, which rearranges to the quadratic $\bigl(1 + \frac{z^2}{n}\bigr)p^2 - \bigl(2\hat{p} + \frac{z^2}{n}\bigr)p + \hat{p}^2 = 0$ with discriminant

$$\Delta = \left(2\hat{p} + \frac{z^2}{n}\right)^2 - 4\left(1 + \frac{z^2}{n}\right)\hat{p}^2 = 4z^2\left[\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}\right].$$

Taking the larger quadratic root $\bigl[(2\hat{p} + z^2/n) + \sqrt{\Delta}\bigr] / \bigl[2(1 + z^2/n)\bigr]$, dividing numerator and denominator by $2$, and writing $s_z$ for the radical half-width yields the **Wilson score upper bound** valid for all $0 \le k \le n$:

$$
\begin{aligned}
s_z &= z\sqrt{\frac{\hat{p}(1 - \hat{p})}{n}
  + \frac{z^2}{4n^2}}, \\
p_{\mathrm{U,Wilson}} &=
  \frac{\hat{p} + z^2/(2n) + s_z}{1 + z^2/n}.
\end{aligned}\tag{11-6}
$$

Boundary and anchor checks: at $k = 0$ ($\hat{p} = 0$), Eq. (11-6) reduces to $z^2/(n + z^2) > 0$ (at $n = 200$ and two-sided $z = 1.96$, $3.8416/203.8416 \approx 1.88\%$, matching Chapter 4, §4.8.1 and E04-06/E04-08); at $k = n$ ($\hat{p} = 1$), $s_z = z^2/(2n)$ and the bound equals $1$ identically. At $n = 100, k = 1$ with one-sided $z = 1.6449$ ($z^2 \approx 2.7055$), $z^2/(2n) \approx 0.01353$ and $s_z \approx 0.02123$, giving $p_{\mathrm{U,Wilson}} \approx 4.36\%$—slightly tighter than exact Clopper–Pearson's $4.66\%$.

**Boundary condition**: Wilson coverage is only asymptotic—for $n = 1, p = 0.75$, the nominal $95\%$ one-sided Wilson bound covers with probability just $0.75$, and Bonferroni cannot cure individual under-coverage. Likewise, correlated adjacent short-time Fourier transform (STFT) frames share CPU cache and thermal state and should not be treated as $n$ independent sessions in Eqs. (11-4)–(11-6).

<a name="sec-11-5-4"></a>

#### 11.5.4 Even Among Qualified Candidates, There May Be No Unique Best Choice [★★ Advanced]

Once hard constraints are satisfied, surviving designs trade off recognition error rate, latency, power, and BOM cost across $M$ "lower-is-better" metrics $f_1(x), \dots, f_M(x)$. Candidate A **dominates** candidate C when both inequalities hold ([standard multi-objective definition, p. 7 Eq. (3)](https://ntrs.nasa.gov/api/citations/20170007991/downloads/20170007991.pdf)):

$$
\begin{aligned}
f_j(A) &\le f_j(C), \qquad \forall\, j \in \{1, \dots, M\}, \\
f_k(A) &< f_k(C), \qquad \exists\, k \in \{1, \dots, M\}.
\end{aligned}\tag{11-7}
$$

Equation (11-7) means A is no worse than C on every metric and strictly better on at least one, so pruning C loses nothing. Retaining all non-dominated qualified designs yields the **Pareto frontier**; designs on the frontier trade off strengths against each other with no preference-free "#1."

When a review must collapse metrics into one scalar score, never add quantities with incompatible units or tune weights after seeing results; pre-declare positive scales $s_j > 0$ and non-negative weights $w_j \ge 0$ ($\sum_{j=1}^M w_j = 1$). For $\operatorname{WER}(x)$ and latency $L(x)$, the dimensionless linearly weighted cost is:

$$
\begin{aligned}
J_{\vec w}(x) &= \sum_{j=1}^{M} w_j \frac{f_j(x)}{s_j}, \\
J_w(x) &= w\,\frac{\operatorname{WER}(x)}{s_{\mathrm{WER}}}
  + (1 - w)\,\frac{L(x)}{s_L} \quad (0 \le w \le 1).
\end{aligned}\tag{11-8}
$$

**Supporting faces of linear costs and the weighted Chebyshev criterion.** In normalized coordinates $(u,v)=(\mathrm{WER}/s_{\mathrm{WER}},L/s_L)$, the iso-cost line $wu+(1-w)v=c$ slopes downward for $0<w<1$, is horizontal at $w=0$, and vertical at $w=1$. At the minimum cost it supports the convex hull of the candidates. Suppose the available designs are $(0,1)$, $(1/2,1/2)$, and $(1,0)$. With $w=1/2$ all three cost $1/2$, so the candidate in the middle of the edge also attains the minimum. A nondominated candidate that lies on no such supporting line cannot minimize any of these weighted costs. See [Appendix C, §18.4.2](18_appendix-advanced-math.md#sec-18-4-2).

Check a minimal three-point toy example: $A = (0, 1)$, $B = (3/5, 3/5)$, and $C = (1, 0)$ are mutually non-dominated. Plugging into Eq. (11-8) yields $J_w(A) = 1 - w$, $J_w(B) = 3/5$, and $J_w(C) = w$. For $B$ to minimize $J_w$ (even with ties), both $3/5 \le 1 - w$ ($w \le 2/5$) and $3/5 \le w$ ($w \ge 3/5$) must hold—an empty intersection, so no linear weight $w \in [0, 1]$ can select $B$.

Balanced solutions inside non-convex dents can be reached via an $\varepsilon$-constraint (e.g., minimize Metric 1 subject to Metric 2 $\le 3/5$) or via **Weighted Chebyshev minimax scalarization**. Visually, linear weighting pushes a **tilted straightedge** up from the bottom-left—it hits outer corners $A$ and $C$ while bridging right over dented point $B$. Weighted Chebyshev instead expands a **right-angle box** outward from the ideal origin so its corner probes straight into the dent and touches $B$ first.

Fixing an ideal reference point $\vec z^\star$ (each component $\le \min_{x\in\mathcal F} f_j(x)$), positive scales $s_j > 0$, and positive weights $w_j > 0$, the Weighted Chebyshev objective and optimal choice are:

$$
\begin{aligned}
J_{\mathrm{Cheb}}(x;\, \vec w, \vec z^\star)
  &= \max_{1 \le j \le M} w_j\,\frac{f_j(x) - z_j^\star}{s_j}, \\
x^\star &= \arg\min_{x \in \mathcal{F}}
  \max_{1 \le j \le M} w_j\,\frac{f_j(x) - z_j^\star}{s_j}.
\end{aligned}\tag{11-9}
$$

For already-normalized metrics ($s_j = 1$), Eq. (11-9) reads $\min_{x\in\mathcal F}\max_j w_j\bigl(f_j(x) - z_j^\star\bigr)$. Dimensional/limit check: every term is dimensionless and non-negative, attaining $0$ if and only if $x$ hits $\vec z^\star$ on every dimension. On our toy example with $w_1 = w_2 = 1/2$, $\vec z^\star = (0, 0)$, and $s_1 = s_2 = 1$:

- $J_{\mathrm{Cheb}}(A) = \max\{0,\, 1/2\} = 1/2$;
- $J_{\mathrm{Cheb}}(B) = \max\{3/10,\, 3/10\} = 3/10$;
- $J_{\mathrm{Cheb}}(C) = \max\{1/2,\, 0\} = 1/2$.

Weighted Chebyshev uniquely selects the balanced non-convex point $B$.

![Figure 41: Check hard constraints first, then compare non-dominated candidates](../figures_en/fig41_selection_pareto.png)

*Figure 41: Multi-objective selection across hard redlines, a supporting line for discrete candidates, and a non-convex Chebyshev dent. (a) Four discrete candidates in Exercise [E11-10](#e11-10): latency $L$ (ms) vs. WER (%), power in parentheses, $150\ \mathrm{ms}$ redline, and orange dash-dot Eq. (11-8) supporting line at $w=4/7$; (b) non-convex dent $A(0,1)$, $B(3/5,3/5)$, $C(1,0)$: red dashed linear chord skipping $B$ vs. dark-green L-shaped Eq. (11-9) Chebyshev contour expanding from $\vec z^\star(0,0)$ directly onto $B$.*

Both halves of Figure 41 map directly onto the algebra above:

- **Figure 41(a) Feasible candidates and their supporting line**: The vertical dashed $150\ \mathrm{ms}$ redline eliminates red cross D ($160\ \mathrm{ms}, 8\%, 0.7\ \mathrm{W}$). Inside the feasible zone, green circle C ($90\ \mathrm{ms}, 14\%, 1\ \mathrm{W}$) is dominated by blue square A ($80\ \mathrm{ms}, 12\%, 0.8\ \mathrm{W}$) under Eq. (11-7). Surviving blue squares A and B ($100\ \mathrm{ms}, 10\%, 0.8\ \mathrm{W}$) are the only nondominated feasible designs. The connecting segment is a convex-hull edge; the exercise offers no intermediate design. The orange dash-dot line supports both A and B ($w = 4/7$ in Eq. (11-8)): $w < 4/7$ hits A first, while $w > 4/7$ hits B first (see [E11-10](#e11-10)).
- **Figure 41(b) Non-convex dent and Chebyshev L-contour**: In normalized coordinates around ideal point $\vec z^\star = (0,0)$ (black star), the red dashed linear chord from $A(0,1)$ to $C(1,0)$ skips right past green diamond $B(3/5, 3/5)$. The dark-green right-angle L-contour of Eq. (11-9) (enclosing shaded square $[0, 0.6]\times[0, 0.6]$) expands from the origin and touches $B$ first.

**Boundary condition.** As with linear weighting, fix the scales $s_j$, weights $w_j$, and ideal point $\vec z^\star$ before unblinding scores. If candidates tie on a flat edge of the L-shaped contour, first find the candidates with the minimum Chebyshev cost. Then minimize $\sum_j w_j(f_j-z_j^\star)/s_j$ among those candidates.

<a name="sec-11-5-5"></a>

#### 11.5.5 Freeze Scenario Composition and Check Inter-Module Interactions [★★ Advanced]

Compare systems on the same sessions, reference transcripts, tokenization and scoring protocol. The table deliberately violates the common-session requirement: A and B see different proportions of quiet and noisy words. The aggregate ranking can then reverse even if one candidate wins within every scenario (Simpson’s paradox).

| Candidate & Scenario | Reference Words | Word Errors | Scenario WER | Own Pooled Total WER | Equal-Weight Stratified ($\omega_1=\omega_2=0.5$) |
|---|---:|---:|---:|---:|---:|
| A, Quiet / Noisy | 900 / 100 | 90 / 30 | 10% / 30% | $(90+30)/1000$ $= 12\%$ | $(10\%+30\%)/2$ $= 20\%$ |
| B, Quiet / Noisy | 100 / 900 | 8 / 252 | 8% / 28% | $(8+252)/1000$ $= 26\%$ | $(8\%+28\%)/2$ $= 18\%$ |

Candidate B beats A by $2$ percentage points in both quiet and noisy scenes. Because $90\%$ of B's reference words came from the noisy scene, the pooled WERs are $12\%$ for A and $26\%$ for B. With the same $90\%$ quiet and $10\%$ noisy word mix, A scores $12\%$ and B scores $10\%$. Let $e_j(x)$ be candidate $x$'s score in scenario $j$, with $J$ disjoint scenarios and common weights $\omega_j$ agreed before scoring. The stratified weighted metric is

$$
\begin{aligned}
e_{\mathrm{mix}}(x) &= \sum_{j=1}^{J} \omega_j e_j(x), \\
\omega_j &\ge 0, \qquad \sum_{j=1}^{J} \omega_j = 1.
\end{aligned}\tag{11-10}
$$

For pooled WER, $\omega_j$ is the share of reference words from that scenario in the target distribution. Giving every scenario the same weight produces a scenario macro-average, which in the last column is $18\%$ for B and $20\%$ for A. For example, take one session per scenario, with $10$ and $100$ reference words and WERs of $10\%$ and $30\%$, respectively. The scenario macro-average is $20\%$, while the pooled WER is $(1+30)/(10+100)\approx 28.18\%$.

To give each session equal weight, compute the individual session WERs, average them within each scenario, and weight the scenario means by the share of sessions. Report the scenario scoring method as well as the aggregation weights. See [E11-03](#e11-03) and [E11-18](#e11-18).

Three statistical rules govern the full evaluation:

1. **Deterministic envelopes for missing scores on bounded scales**: When failed clips produce no score, only metrics with strict physical bounds $[a, b]$ (such as 1–5 Mean Opinion Score, MOS) admit a deterministic full-set mean envelope $\bar z_{\min} = [S + (N - m)a]/N$, $\bar z_{\max} = [S + (N - m)b]/N$ by substituting $a$ and $b$ for the $N - m$ missing items. For 8 scored items averaging $3.8$ ($S = 30.4$) out of 10 on $[1, 5]$, the envelope $[3.24, 4.04]$ overlaps a $3.6$ rival—an algebraic worst-case bound, not a confidence interval.
2. **Bonferroni splitting for joint multi-scenario coverage**: To guarantee $J$ scenarios meet their bounds *simultaneously* at level $1-\alpha$, split one-sided tail budget to $\alpha_j = \alpha / J$ upfront using exact binomial bounds (see [E11-11](#e11-11)).
3. **Freeze development tuning and run blind test once**: Lock all hyperparameters and module toggles on the dev set before running the blind test once; repeatedly tuning against test scores invalidates both exact coverage in Eqs. (11-4)–(11-5) and nominal Wilson coverage in Eq. (11-6).

<a name="sec-11-5-6"></a>

#### 11.5.6 Comparing Candidates Under Unknown Deployment Composition [★★ Advanced]

Equation (11-10) uses a fixed set of scenario weights $\vec\omega = (\omega_1, \dots, \omega_J)^\top$. When those weights describe deployment, specify whether the composition counts reference words, sessions, or another unit. Before launch, a team might know only a plausible range $\mathcal{W}$; for two scenarios ($J=2$) with first-scenario share $q \in [q_-, q_+]$ (e.g., $[0.25, 0.75]$ for quiet speech), write the weighted score as $J(x; q) = q e_1(x) + (1-q)e_2(x)$.

Alternatively, a team may cap worst-case error in every single scenario. These two goals lead to **worst-case risk over the composition range** $R(x)$ and **scenario minimax over the full probability simplex** (all non-negative weights summing to $1$) $S(x)$:

$$
\begin{aligned}
R(x) &= \max_{\vec\omega \in \mathcal{W}}
  \sum_{j=1}^{J} \omega_j e_j(x) \\
&\underset{J=2}{=}\;
  \max\!\left\{J(x; q_-),\, J(x; q_+)\right\}, \\
S(x) &= \max_{1 \le j \le J} e_j(x).
\end{aligned}\tag{11-11}
$$

For $J = 2$, because $J(x; q)$ is linear in $q$, its maximum over $[q_-, q_+]$ occurs at endpoint $q_-$ or $q_+$.

In the second line, $S(x)$ widens $\mathcal{W}$ to the full simplex ($q \in [0, 1]$ for $J=2$), guarding against candidates that excel on easy scenes by sacrificing hard ones.

Figure 59 places the 3-tap vs. 9-tap FIR pair from Figure 42 into two scenes—**Single-Tone Scenario S** ($500\ \mathrm{Hz}$) and **Dual-Tone Scenario D** ($500/1500\ \mathrm{Hz}$, both with a $3500\ \mathrm{Hz}$ interferer)—illustrating how Eqs. (11-10) and (11-11) flip rankings as composition changes (full derivation, 16-bit PCM table, aggregation traps, and eight listening WAVs appear in [E11-18](#e11-18)).

![Figure 59: Selecting between identical FIR filters across varying target spectra and scenario compositions](../figures_en/fig59_selection_scenarios.png)

*Figure 59: 16-bit PCM evaluation and cross-scenario selection for the 3-tap vs. 9-tap FIR pair across Single-Tone (S) and Dual-Tone (D) scenes. (a) Log-scale aligned linear NMSE per scene (white diamonds mark analytical theory); (b) Eq. (11-10) weighted cost vs. single-tone weight $q$ and Eq. (11-11) worst-case endpoint comparison across uncertainty band $[0.25, 0.75]$ (gray shading).*

Reading both panels of Figure 59 makes the cross-scenario trade-off immediate:

- **Figure 59(a) Per-scenario log-scale bars**: White analytical diamonds sit flush atop actual PCM bars. In Single-Tone S, 9 taps ($0.000385$) beat 3 taps ($0.220332$) by nearly three orders of magnitude; once the $1500\ \mathrm{Hz}$ harmonic appears in Dual-Tone D, 9 taps jump to $0.315456$, nearly $3\times$ worse than 3 taps ($0.115240$).
- **Figure 59(b) Composition sensitivity and interval endpoints**: Solid blue $J_3(q)$ rises gently while dashed green $J_9(q)$ falls steeply, crossing at rank-reversal point $q \approx 0.4765$ (about $0.48$). Across shaded band $[0.25, 0.75]$, 3-tap's worst endpoint ($q = 0.75$, blue square $\approx 0.194$) stays below 9-tap's worst endpoint ($q = 0.25$, green circle $\approx 0.237$), making 3-tap the robust choice.

> **Scope and Reproduction Note**: Figures 42, 59, and 74 and their companion synthetic WAVs (`codes/chapters/ch11/audio/` and `scenario_audio/`) use fixed-frequency tones and analytical covariances to isolate selection mechanics without random variance; production perceptual and ASR conclusions still require verification on target hardware and real speech. Reproduce all selection calculations from the repository root via `.venv/bin/python -m codes.chapters.ch11.chapter11_experiments`, and run the read-only check on the eight dual-scenario WAVs via `.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio --check` (see the [Exercises and Audio Research Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)).

<a name="sec-11-5-7"></a>

#### 11.5.7 Separate Scoring Events from Numerical Scores

In automated pipelines, an empty hypothesis token list and a crashed run that produced no output are distinct events: the former is a valid hypothesis that misclassified all speech as silence ($W$ deletions for $W$ reference words), whereas the latter is an undelivered system failure. Malformed JSON/text, unreadable references, and scorer exceptions yield no valid edit count and should not be replaced with `errors = 0`.

A disciplined scoring wrapper (see [E11-19](#e11-19)) validates the test plan first (unique session IDs, non-empty references) and logs event states separately from numerical errors. When summarizing WER over scored sessions only, both numerator and denominator sum over that subset alongside **session scoring coverage** and **reference-word scoring coverage** (which diverge whenever long sessions crash).

Because insertions leave WER unbounded above $100\%$, missing sessions cannot be bounded algebraically like the 1–5 MOS scale in §11.5.5; if a benchmark requires $100\%$ session completion, any unscored session renders the submission ineligible for full ranking.

<a name="sec-11-5-8"></a>

#### 11.5.8 Acoustic Noise Gains Versus Device Hard Constraints on the Same Physical Candidate

Finally, we connect array physics back to device sign-off. Comparing candidate beamformers requires fixing the true scene noise covariance $\mathbf{R}_{nn}$, reference sensor, and allowable pointing error, then auditing residual output noise, target complex-response distortion, and WNG together. Unloaded MVDR achieves the lowest nominal point-interferer power on paper, yet at high Signal-to-Noise Ratio (SNR) under non-collinear steering mismatch it can inflate weight norm and self-cancel target speech (exact thresholds depend on array geometry and scene covariance).

Keep three distinct spatial noise models separate as well: WNG evaluates spatially white sensor self-noise $\mathbf{I}$, standard spherical isotropic DI evaluates a 3D diffuse field $\mathbf{\Gamma}$, and the real scene may combine a directional interferer with sensor self-noise in $\mathbf{R}_{nn}$—diffuse DI cannot substitute for actual output noise in a directional scene.

Figure 74 compares fixed DS against diagonally loaded MVDR ($\alpha_{\mathrm{dl}} = 0, 0.1, 1$) on a 3-mic ULA ($d = 4\ \mathrm{cm}$, $1\ \mathrm{kHz}$, nominal $0^\circ$, true target $5^\circ$, interferer $20^\circ$) under three hard gates: $\mathrm{WNG} \ge 0\ \mathrm{dB}$, target error $\varepsilon_H = |\vec w^H\vec a_5 - 1| \le 0.03$, and end-to-end device latency $\le 150\ \mathrm{ms}$ (full closed-form derivation and wideband causal FIR audit appear in [E11-20](#e11-20)).

![Figure 74: Evaluating physical gains, acoustic hard constraints, and device evidence separately](../figures_en/fig74_selection_evidence.png)

*Figure 74: Narrowband acoustic hard-gate screening and diffuse-field DI comparison across four beamformers under true covariance $\mathbf{R}_{nn}$ and $5^\circ$ pointing mismatch. (a) Output noise power (blue bars) vs. total NMSE including $5^\circ$ mismatch (black diamonds); (b) complex target error $|\vec w^H\vec a_{\mathrm{true}} - 1|$ against ceiling $0.03$; (c) White Noise Gain WNG against floor $0\ \mathrm{dB}$; (d) separate-model diffuse DI with Pass/Fail acoustic gate badges.*

Reading all four panels alongside the summary table below shows why minimum noise does not guarantee acceptance:

- **Figure 74(a) Noise suppression vs. self-cancellation**: $\alpha_{\mathrm{dl}}=0$ gives the shortest noise bar ($0.075$), yet its black diamond hovers well above at $0.130$ total NMSE due to $5^\circ$ target self-cancellation; DS and $\alpha_{\mathrm{dl}}=1$ keep diamonds flush with bar tops.
- **Figures 74(b) & (c) Dual acoustic hard gates**: Dashed lines mark $\varepsilon_H \le 0.03$ and $\mathrm{WNG} \ge 0\ \mathrm{dB}$. Both $\alpha_{\mathrm{dl}}=0$ ($0.234$, $-8.43\ \mathrm{dB}$) and $\alpha_{\mathrm{dl}}=0.1$ ($0.134$, $-3.96\ \mathrm{dB}$) fail in red, leaving only green DS ($0.001$, $+4.77\ \mathrm{dB}$) and $\alpha_{\mathrm{dl}}=1$ ($0.028$, $+3.73\ \mathrm{dB}$).
- **Figure 74(d) Diffuse DI and device sign-off**: Bars isolate diffuse-field DI ($\mathbf{\Gamma}$) from Panel (a)'s true-field noise, badge acoustic Pass/Fail status above each candidate, and note beside $\alpha_{\mathrm{dl}}=1$ that its lower NMSE still awaits hardware latency verification.

| Candidate | WNG (dB) | Error $\varepsilon_H$ | Diffuse DI (dB) | Total NMSE | Acoustic / Device Verdict |
|---|---:|---:|---:|---:|---|
| DS | $+4.77$ | $0.001$ | $+0.51$ | $0.962$ | Pass / Undetermined (no latency) |
| MVDR ($\alpha_{\mathrm{dl}}=0$) | $-8.43$ | $0.234$ | $-4.75$ | $0.130$ | Fail / Fail |
| MVDR ($\alpha_{\mathrm{dl}}=0.1$) | $-3.96$ | $0.134$ | $-1.94$ | $0.257$ | Fail / Fail |
| MVDR ($\alpha_{\mathrm{dl}}=1$) | $+3.73$ | $0.028$ | $+0.38$ | $0.768$ | Pass / Undetermined (no latency) |

Between the two narrowband acoustic passes $\{\mathrm{DS},\,\mathrm{MVDR}(\alpha_{\mathrm{dl}}=1)\}$, $\alpha_{\mathrm{dl}} = 1$ achieves lower total NMSE and moves first to wideband causal FIR verification (see [E11-20](#e11-20-wideband); for dead-channel subarray recomputation see Chapter 10 [E10-26](10_engineering-practice.md#e10-26)). Under Eq. (11-3), both remain `undetermined` at the device level until end-to-end latency is measured on target hardware.

<a name="sec-11-5-9"></a>

#### 11.5.9 Tiered Lab-to-Field Acceptance and OTA Regression Gates

Embed these statistical tools into R&D and production via four progressive gates—from controlled unit benches to Over-the-Air (OTA) golden-unit regression—so low-cost simulations never substitute for production sign-off:

| Acceptance Stage | Core Test Dimensions & Coverage Matrix | Sample Size & Statistical Protocol | Exit & Release Gate Action |
|---|---|---|---|
| 1. Bench electrical & algorithm unit tests | Sampling sync & SRO drift, critical-path latency (p50/p95/p99), RTF / memory / peak power, fault injection for dead mic & reference switch | Fixed test vectors & stress session counts; undelivered timeouts kept in denominator | Any hard real-time / latency / memory redline `fail` blocks code merge |
| 2. Hemi-anechoic standard sound-field certification | ETSI TS 103 224 multi-speaker background field + `3QUEST`, G.122 $\mathrm{TCL}_w$ / P.340 (hands-free double-talk & full-duplex class), P.1150 delay & howling margin, OSPL90 hard limiting | Independent intervals per volume step & noise field; avoid pooling that masks max-volume step | Three-state Eq. (11-3) verdict; any core clause straddling threshold (`undetermined`) requires re-test or redesign |
| 3. Field stratified test matrix | Orthogonal matrix over `distance × azimuth × SNR × T60 × double-talk × playback level × temperature/humidity/aging`, freezing true scenario weights $\vec\omega$ | Strict joint coverage via exact binomial bounds Eqs. (11-4)–(11-5) and Bonferroni; Eq. (11-6) is approximate, alongside paired sign test & coverage rates | Matched-input paired comparison vs. baseline; run frozen blind test set exactly once after dev-set freeze |
| 4. Golden-unit OTA regression gate | Fixed reference hardware (Golden Unit) & frozen regression audio suite covering wake miss / false-trigger exposure, main-chain WER, and resource drift | Continuous negative exposure audited via Poisson upper confidence bound; full failure-event ledger retained | Triggered automatically on every firmware/model OTA; any hard-redline regression or scoring coverage $<100\%$ auto-blocks release |

Operating this four-tier gate requires strict permission isolation between the development tuning set and the release blind regression set, while periodically auditing the Golden Unit's own microphone sensitivity and acoustic-seal aging drift so baseline reference shift never fabricates false algorithmic regressions or inflated passes.

**Acceptance Failure Symptoms $\rightarrow$ First Places to Audit.** When any gate fails, use the six-row triage matrix below to trace symptoms back to root causes across earlier chapters:

| Observed Acceptance Failure | First Checks and Diagnostic Actions | Cross-References |
|---|---|---|
| Full-clip average passes, yet the opening seconds sound noisy or clipped | Inspect $1\ \mathrm{s}$ short windows for coherent low-frequency noise and startup transients; verify acoustic gaskets and initial frame alignment | §11.5.1 R01, [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2), [Appendix B, §17.4](17_appendix-guide.md#sec-17-4) |
| High lab scores collapse in real conference rooms or vehicle cabins | Check whether lab noise used 8-speaker `TS 103 224` rather than single-point `ES 202 396-1`; re-measure manifold phase after mounting enclosures and membranes | §11.4, §11.5.1, [Chapter 10, §10.2](10_engineering-practice.md#sec-10-2) |
| Output sounds quieter and `SI-SDR` rises, yet ASR `WER` worsens | Audit aggressive NS or nonlinear RES for weak-consonant and harmonic attenuation; check separator cross-block swaps and artifacts | §11.2 Fig. 42, [Chapter 10, §10.3](10_engineering-practice.md#sec-10-3), [§10.5](10_engineering-practice.md#sec-10-5) |
| Echo rebounds or near-end speech clips during music playback or double-talk | Verify the AEC playback tap covers equalization (EQ) and amplifier clipping, check bulk-delay jitter, and inspect double-talk freeze logic | §11.4, [Chapter 10, §10.2.2](10_engineering-practice.md#sec-10-2-2), [Appendix B, §17.4](17_appendix-guide.md#sec-17-4) |
| Beam nulls or zone isolation collapse after seconds to minutes | Check cross-crystal SRO drift, bus frame-drop phase steps, and whether dead-mic channels trigger subarray recomputation | §11.4, [Chapter 10, §10.2.1](10_engineering-practice.md#sec-10-2-1), [§10.7](10_engineering-practice.md#sec-10-7) |
| Mean `RTF` sits well below 1, yet `p99` timeouts or audio glitches recur | Check for non-preemptive blocking inside audio callbacks, verify quantile definitions, and keep undelivered timeouts in the denominator | §11.5.3, [Chapter 10, §10.1.2](10_engineering-practice.md#sec-10-1-2), [§10.4.3](10_engineering-practice.md#sec-10-4-3) |

<a name="sec-11-6"></a>

### 11.6 Exercises

The 22 exercises below preserve their canonical IDs in order and are indexed into two study tiers for flexible practice. Exercises `E11-10`–`E11-22` share `.venv/bin/python -m codes.chapters.ch11.chapter11_experiments`, while `E11-01`–`E11-09` invoke the cross-chapter scripts noted in each problem; work out intermediate steps by hand before verifying with code.

| Exercise Tier | Exercise IDs | Core Skills Practiced |
|---|---|---|
| **Core Foundations & Selection** | [E11-01](#e11-01)–[E11-10](#e11-10), [E11-12](#e11-12)–[E11-14](#e11-14), [E11-16](#e11-16), [E11-19](#e11-19) | Hard-constraint vetoes, coverage & battery runtime, macro/micro WER, p99 conventions, circular-array aliasing, SRO sync, zero-failure bounds, sign test, Pareto weights, $2\times 2$ interactions, FIR fidelity trade-offs, interval dominance, ORC splitting, missing/crashed events |
| **★ Advanced Gates & System Synthesis** | [E11-11](#e11-11), [E11-15](#e11-15), [E11-17](#e11-17), [E11-18](#e11-18), [E11-20](#e11-20), [E11-21](#e11-21), [E11-22](#e11-22) | Multi-scenario Bonferroni joint acceptance, HPP false-wake duration, tcpWER dynamic programming, dual-scenario minimax & aggregation traps, narrowband + wideband causal MVDR selection, automotive A²B multi-zone beamforming, ICC comb filtering & howling margin |

<a id="e11-01"></a>

#### E11-01: Putting Spatial Bandwidth, Synchronization, and Latency in One Selection Table

A candidate four-microphone ULA has inter-element spacing $d = 4\ \mathrm{cm}$ at sound speed $c = 343\ \mathrm{m/s}$, targeting an upper speech frequency of $4\ \mathrm{kHz}$. Two heterogeneous capture devices exhibit a worst-case relative SRO of $80\ \mathrm{ppm}$; the current design re-aligns every $5\ \mathrm{min}$ against a maximum allowable inter-channel skew of $0.1\ \mathrm{ms}$ (neglecting re-alignment residual under first-order approximation).

Along the online pipeline, capture framing, algorithmic lookahead, feature/enhancement compute, OS scheduling, and back-end decoding take $16$, $8$, $22$, $5$, and $70\ \mathrm{ms}$, respectively; inserting a candidate separator in series adds $48\ \mathrm{ms}$ of lookahead and $18\ \mathrm{ms}$ of compute. Total device end-to-end latency is capped at $150\ \mathrm{ms}$. Assess the feasibility of inter-element spacing, sync interval, baseline pipeline, and cascaded-separator pipeline item by item.

**Key Answer Points**:

1. **Inter-element spacing and spatial aliasing**: Ideal endfire alias-free ceiling $f_{\mathrm{alias}} = c/(2d) = 343/0.08 = 4287.5\ \mathrm{Hz}$ clears the $4\ \mathrm{kHz}$ requirement, though the high-frequency safety margin is only $287.5\ \mathrm{Hz}$, warranting attention to assembly tolerances and anti-aliasing filter transition bands.
2. **Cross-device synchronization period**: Over $300\ \mathrm{s}$, $80\ \mathrm{ppm}$ drifts by $80\times 10^{-6}\times 300 = 0.024\ \mathrm{s} = 24\ \mathrm{ms}$—exceeding the $0.1\ \mathrm{ms}$ limit by $240\times$. Periodic re-alignment must occur at intervals $\le 10^{-4}/(8\times 10^{-5}) = 1.25\ \mathrm{s}$, or be replaced by continuous ASRC.
3. **Baseline pipeline latency**: Critical-path serial sum is $16 + 8 + 22 + 5 + 70 = 121\ \mathrm{ms} \le 150\ \mathrm{ms}$, passing with $29\ \mathrm{ms}$ of jitter headroom.
4. **Cascaded-separator pipeline latency**: Total latency rises to $121 + 48 + 18 = 187\ \mathrm{ms} > 150\ \mathrm{ms}$, violating the hard ceiling; multi-block pipeline parallelism boosts throughput only without shortening the serial lookahead and compute wait experienced by each individual audio frame, disqualifying the separator unless lookahead or back-end latency is reduced.

Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering` to check `alias_boundary_hz=4287.5`, `drift_300s_ms=24`, `maximum_alignment_interval_s=1.25`, and both critical-path latencies under `E11-01`: multi-dimensional hard constraints operate by hard pass/fail disqualification—passing inter-element spacing never offsets a synchronization or latency violation.

<a id="e11-02"></a>

#### E11-02: Scoring Coverage and Battery Budget

A candidate model is scheduled to evaluate 10 test clips; 8 succeed with a subset mean score of $3.8$, while 2 fail to score due to runtime exceptions. May the acceptance report claim "full-test-set mean score $3.8$"? Which statistics must be disclosed alongside?

Furthermore, a portable terminal running this model carries a $3.7\ \mathrm{V}$, $2000\ \mathrm{mAh}$ lithium battery with a combined usable-capacity derating, aging margin, and power-conversion efficiency factor of $0.8$; load power measured at the power-converter output is $0.2\ \mathrm{W}$ in standby ($10\%$ duty cycle) and $1.2\ \mathrm{W}$ during active speech processing ($90\%$ duty cycle). Estimate average load power and expected battery runtime.

**Key Answer Points**: Scoring coverage is $8/10 = 80\%$, so $3.8$ represents solely the conditional mean over the successful subset and must not be labeled a "full-test-set score." The report must disclose planned count 10, succeeded count 8, failed count 2, exception categories, and scenario breakdown of failed clips without filling $0$s or dropping them from the denominator; if the scale has strict bounds $[1,5]$, the deterministic full-set mean envelope $[3.24, 4.04]$ appears in §11.5.5.

For battery runtime, convert capacity to $2\ \mathrm{Ah}$ for nominal energy $3.7\times 2 = 7.4\ \mathrm{Wh}$; multiplying by combined factor $0.8$ delivers $7.4\times 0.8 = 5.92\ \mathrm{Wh}$ at the converter output (if power is measured at the battery terminals upstream of the converter, conversion loss is already inside measured power and should not be multiplied twice).

Duty-cycle-weighted average load power is $0.2\times 0.1 + 1.2\times 0.9 = 1.10\ \mathrm{W}$, giving theoretical runtime $5.92 / 1.10 \approx 5.38\ \mathrm{h}$, subject to chamber checks of cold internal resistance and state-transition transients (verify `E11-02` via the cross-chapter engineering suite).

<a id="e11-03"></a>

#### E11-03: Mean of File Scores Versus Pooled Word Counts

Two successfully scored audio files sharing identical tokenization have reference word counts of 10 and 90, and total edit errors (substitutions + deletions + insertions) of 1 and 45, respectively. Compute per-file WERs, the "equal-file-weight macro-average WER," and the "pooled-word-count micro-average WER," explaining the physical meaning of each.

**Key Answer Points**: Individual file WERs are $1/10 = 10\%$ and $45/90 = 50\%$. Equal-file-weight macro-averaging gives $(10\% + 50\%)/2 = 30\%$, weighting each independent interaction session equally; pooling total error words over total reference words gives $(1 + 45)/(10 + 90) = 46\%$, equivalent to reference-length weighting ($0.1\times 10\% + 0.9\times 50\% = 46\%$), weighting every spoken word equally.

The two conventions serve distinct product priorities (short voice commands care about per-invocation success, whereas long lecture transcription cares about total word error fraction); lock one convention upfront and avoid mixing denominators across models (verify `E11-03` via the cross-chapter engineering suite).

<a id="e11-04"></a>

#### E11-04: Why Reporting p99 Still Requires Specifying the Quantile Formula

An ascending sample of $n = 20$ latencies is $[1, 2, \dots, 19, 100]\ \mathrm{ms}$. Compute p50, p95, and p99 first under the discrete **nearest-rank** definition—selecting the $1$-indexed $\lceil nq \rceil$-th ordered sample for quantile $0 < q \le 1$—and contrast against NumPy's default linear interpolation `method="linear"`.

**Key Answer Points**: Under nearest-rank, $1$-based indices are $\lceil 20\times 0.50 \rceil = 10$, $\lceil 20\times 0.95 \rceil = 19$, and $\lceil 20\times 0.99 \rceil = 20$, reading off $\mathrm{p50} = 10\ \mathrm{ms}$, $\mathrm{p95} = 19\ \mathrm{ms}$, and $\mathrm{p99} = 100\ \mathrm{ms}$.

Under the $0$-based linear interpolation index $q(n-1)$ documented in the [NumPy `quantile` Notes](https://numpy.org/doc/stable/reference/generated/numpy.quantile.html): p50 lands at index $9.5$ ($10.5\ \mathrm{ms}$); p95 lands at index $18.05$ ($19 + 0.05\times 81 = 23.05\ \mathrm{ms}$); and p99 lands at index $18.81$ ($19 + 0.81\times 81 = 84.61\ \mathrm{ms}$).

On the exact same 20 numbers, p99 shifts by over $15\ \mathrm{ms}$ purely from quantile convention. Moreover, 20 trials cannot characterize a true $99\%$ tail; latency quantile reports must always specify the estimator formula, sample size, and timeout inclusion rules (verify `E11-04` via the cross-chapter engineering suite).

<a id="e11-05"></a>

#### E11-05: Omnidirectional Azimuthal Voice Terminal with Playback

A tabletop voice terminal requires $360^\circ$ horizontal azimuthal coverage, wake-word detection and single-talker voice commands during active music playback, and a target upper operating frequency of $4\ \mathrm{kHz}$ (take sound speed $c = 343\ \mathrm{m/s}$). Two uniform circular array geometries of identical radius $r = 4\ \mathrm{cm}$—4 microphones versus 6 microphones—are proposed: perform an initial screen using adjacent inter-element chord length $d_{\mathrm{adjacent}} = 2r\sin(\pi/M)$ and pairwise half-wavelength limit $c/(2d_{\mathrm{adjacent}})$, then specify mandatory front-end modules and two key acoustic control experiments.

**Key Answer Points**: The 4-mic circular array has adjacent chord length $0.08\sin 45^\circ \approx 0.05657\ \mathrm{m}$, corresponding to a pairwise alias-free ceiling of $343/(2\times 0.05657) \approx 3032\ \mathrm{Hz}$ (below $4\ \mathrm{kHz}$); the 6-mic circular array has adjacent chord length $0.08\sin 30^\circ = 0.04\ \mathrm{m}$, giving ceiling $4287.5\ \mathrm{Hz} > 4\ \mathrm{kHz}$. Initial screening therefore eliminates the 4-mic design and retains the 6-mic candidate, subject to full-array 3D manifold and enclosure port verification across wideband beams.

**Full-array manifold verification of exact directional ambiguity on the 4-mic array at $4\ \mathrm{kHz}$**: Place the 4 microphones in the horizontal plane at $(\pm r, 0)$ and $(0, \pm r)$, and construct the pair of unit direction vectors $\vec u_\pm = (v \pm h/2,\,-v \pm h/2)^\top$, where $h = c/(2fr) = 343/(2\times 4000\times 0.04) = 1.071875$ and $v = \sqrt{(1 - h^2/2)/2} \approx 0.461271$.

Expanding squares verifies $\|\vec u_\pm\|_2^2 = (v\pm h/2)^2 + (-v\pm h/2)^2 = 2v^2 + h^2/2 = 1$, with difference vector $\vec u_+ - \vec u_- = (h, h)^\top$. Taking the inner product against every sensor coordinate yields $\pm r h$; multiplying by wavenumber $2\pi f/c$ produces phase difference $\pm \pi$ at every element, so the ratio of complex steering entries equals $e^{\pm\mathrm{j}\pi} = -1$ across all four microphones—after normalizing to Microphone 1, the full-array steering vectors for two distinct azimuths coincide identically.

For pipeline configuration, continuous wake-word standby during music playback mandates AEC tapping the complete post-equalization, post-mix playback signal, paired with azimuthal DOA or multi-beam selection enhancement; near-field domestic settings require neither WPE nor multi-stream separation by default. Essential control experiments include at minimum "wake-rate vs. false-alarm-rate curves under silent standby versus active music playback" and "near-end speech distortion and residual echo comparisons with AEC enabled versus bypassed" (verify `E11-05` in the [cross-chapter engineering suite](../codes/chapters/ch00/cross_chapter/exercises_engineering.py)).

<a id="e11-06"></a>

#### E11-06: Multi-Participant Conference Room

A noticeably reverberant conference room experiences occasional two-party speech overlap, but the downstream telephony codec accepts only a single mono audio input and enforces an end-to-end latency ceiling of $150\ \mathrm{ms}$. Three candidate pipelines—single-stream adaptive beamformer, beamformer cascaded with WPE, and two-stream speech separator—measure end-to-end latencies of $90\ \mathrm{ms}$, $115\ \mathrm{ms}$, and $180\ \mathrm{ms}$, respectively.

On a common 100-reference-word recording under unified tokenization, the two single-stream pipelines incur 25 and 20 word errors; the two-stream separator reports no single-stream WER because no dual-stream merging transcription protocol has been defined. Screen by hard constraints first, then explain what evidence justifies keeping WPE and what requirement shift would bring the separator back into contention.

**Key Answer Points**: The two-stream separator violates both the "single-channel output" interface contract and the $150\ \mathrm{ms}$ latency ceiling ($180\ \mathrm{ms} > 150\ \mathrm{ms}$), exiting in Round 1 hard-constraint screening—never fabricate an undefined single-stream WER just to fill a table cell. The two surviving single-stream candidates achieve matched-protocol WERs of $25/100 = 25\%$ and $20/100 = 20\%$, where cascading WPE lowers WER by 5 percentage points ($20\%$ relative reduction); signing off on WPE still requires verifying paired statistical consistency across multiple independent real-room recordings, checking direct-speech perceptual coloration, and weighing the added $25\ \mathrm{ms}$ latency and compute cost.

Only if product requirements change to "preserve complete spoken content from both overlapping talkers simultaneously"—accompanied by relaxing output stream count and latency budgets and freezing an ORC-WER or cpWER multi-speaker scoring protocol under §11.2 Eq. (11-1)—does the two-stream separator re-enter the candidate pool (verify `E11-06` via the cross-chapter engineering suite).

<a id="e11-07"></a>

#### E11-07: Cross-Clock-Domain Automotive Array

Four automotive cabin microphones span two asynchronous clock domains with an initial fixed buffer offset of $2\ \mathrm{ms}$ and a constant relative Sampling Rate Offset (SRO) of $80\ \mathrm{ppm}$; beamformer phase coherence requires **newly accumulated** clock drift between re-alignments not to exceed $0.1\ \mathrm{ms}$. Using the first-order linear budget $\Delta t \approx \varepsilon T$, compare re-alignment every $10\ \mathrm{s}$ versus every $1\ \mathrm{s}$; explain why tuning beamformer weights directly is futile before synchronization, and list which physical quantities must be measured prior to integration.

**Key Answer Points**: Re-aligning every $10\ \mathrm{s}$ accumulates $80\times 10^{-6}\times 10 = 0.8\ \mathrm{ms}$ of new drift (exceeding the $0.1\ \mathrm{ms}$ hard ceiling); re-aligning every $1\ \mathrm{s}$ limits new drift to $0.08\ \mathrm{ms} \le 0.1\ \mathrm{ms}$, meeting budget, with maximum permissible periodic re-alignment interval $10^{-4} / (8\times 10^{-5}) = 1.25\ \mathrm{s}$. Accounting for exact same-index physical timing skew $\Delta t = \varepsilon T/(1+\varepsilon)$, a $20\ \mu\mathrm{s}$ re-alignment residual, and a $90\ \mathrm{ppm}$ thermal drift ceiling tightens the robust interval further to roughly $0.89\ \mathrm{s}$ (see §11.4).

Even more critical is the engineering integration order: the initial $2\ \mathrm{ms}$ offset is a static buffer delay that must be removed via startup frame alignment rather than folded into SRO slope estimation, while instantaneous phase jumps from bus frame drops cannot be smoothed away by continuous slope compensation either. Tuning beamformer weights across unsynchronized clock domains sees inter-channel relative phases rotate continuously every second, collapsing spatial nulls and mainlobes within seconds.

Integration must therefore follow the sequence: "characterize initial offset, cumulative drift slope, frame-drop step jumps, and hardware timestamp jitter $\rightarrow$ validate online resampling synchronization $\rightarrow$ calibrate element amplitude/phase and optimize beamformer weights" (verify `E11-07` via the cross-chapter engineering suite).

<a id="e11-08"></a>

#### E11-08: How Low a Risk Can Zero Failures Prove?

Taking one independent voice session as a trial unit where any deadline timeout counts as a failure, suppose $n$ pre-fixed independent trials under identical load all observe zero failures (assuming constant true failure probability $p$). Substitute into §11.5.3 Eq. (11-4) to evaluate the one-sided $95\%$ ($\alpha = 0.05$) exact binomial risk upper bound $p_{\mathrm{U}}$ at $n = 20, 100, 1000$, and verify the minimum zero-failure sample size required to prove $p_{\mathrm{U}} \le 1\%$.

**Key Answer Points**: Substitute $\alpha = 0.05$ directly into the first line of Eq. (11-4), $p_{\mathrm{U}} = 1 - \alpha^{1/n}$ (for two-sided background see [NIST Exact Binomial Confidence Intervals](https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm), using $\alpha = 0.05$ for one-sided $95\%$ rather than $\alpha/2 = 0.025$):

- At $n = 20$, $p_{\mathrm{U}} = 1 - 0.05^{1/20} \approx 13.9108\%$;
- At $n = 100$, $p_{\mathrm{U}} = 1 - 0.05^{1/100} \approx 2.9513\%$;
- At $n = 1000$, $p_{\mathrm{U}} = 1 - 0.05^{1/1000} \approx 0.2991\%$.

Although all three runs show an empirical failure rate of $0\%$, the true risk ceilings they certify differ by more than $46\times$. Substituting $p_0 = 0.01$ into the second line of Eq. (11-4) gives $n \ge \lceil \ln(0.05)/\ln(0.99) \rceil = \lceil 298.073 \rceil = 299$: at $n = 298$, the exact upper bound is $1.00024\% > 1\%$; at $n = 299$, it drops to $0.99691\% \le 1\%$.

Remember that "$95\%$ confidence" describes the long-run coverage frequency of a procedure with **pre-committed** sample size $n$—peeking continuously and stopping as soon as 299 consecutive successes appear inflates true miscoverage well above $5\%$. Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.tracking_time_exercises` to check `E11-08` in [the cross-chapter exercise script](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py).

<a id="e11-09"></a>

#### E11-09: Average Errors Dropped—Is the Paired Evidence Statistically Sufficient?

Across 6 mutually independent meeting recordings, Candidates A and B process identical audio inputs under identical reference transcripts and tokenization, with exactly 100 reference words per meeting and $100\%$ scoring completion. Word error counts across the 6 sessions are $[12, 8, 20, 5, 15, 10]$ for A and $[10, 9, 14, 5, 12, 9]$ for B. Compute pooled WERs, absolute percentage-point reduction, and relative reduction; then perform an exact paired Sign Test for the pre-locked one-sided question "among non-tied sessions, is B more likely to win than A?" under the null hypothesis of independent fair-coin outcomes ($1/2$ win probability per non-tied session).

**Key Answer Points**:

1. **Pooled WER and reductions**: Total errors are $12+8+20+5+15+10 = 70$ for A and $10+9+14+5+12+9 = 59$ for B; dividing by $6\times 100 = 600$ total reference words gives $\mathrm{WER}_A = 70/600 \approx 11.6667\%$ and $\mathrm{WER}_B = 59/600 \approx 9.8333\%$. Absolute reduction is $(70 - 59)/600\times 100 \approx 1.8333$ percentage points, and relative reduction is $(70 - 59)/70 \approx 15.7143\%$ (compute ratios from exact integers before rounding).

2. **Exact paired Sign Test**: Per-session error differences $e_A - e_B$ are $[2, -1, 6, 0, 3, 1]$, where positive signs indicate fewer errors for B, yielding **4 wins, 1 loss, and 1 tie**. Following the [NIST Sign Test specification](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm), tied sessions remain in the full log while exiting the directional binomial count; with $n$ non-tied sessions and $w$ wins for B, the one-sided upper-tail $p$-value of observing at least $w$ wins under the null hypothesis is:

    $$
    p_{\mathrm{sign}} = \sum_{k=w}^{n} \binom{n}{k} 2^{-n}. \tag{11-12}
    $$

    Substituting $n = 5$ and $w = 4$, out of $2^5 = 32$ equiprobable sign patterns there are $\binom{5}{4} = 5$ patterns with 4 wins and $\binom{5}{5} = 1$ with all 5 wins, giving $p_{\mathrm{sign}} = (5 + 1)/32 = 0.1875 > 0.05$ by Eq. (11-12). Although B cut 11 cumulative word errors, 5 non-tied sessions cannot rule out chance fluctuation at the $0.05$ level; because the sign test ignores win magnitude, reports should present pooled reductions and paired significance side by side.

    Run `.venv/bin/python -m codes.chapters.ch00.cross_chapter.engineering_boundary_exercises` to verify `E11-09`.

<a id="e11-10"></a>

#### E11-10: After Hard Constraints, Which Candidate Is Better?

Latency, WER, and total device power for four candidates are tabulated below. Hard specification limits require latency $L \le 150\ \mathrm{ms}$ and power $P \le 1\ \mathrm{W}$. Identify the feasible Pareto frontier via §11.5.4 Eq. (11-7), then apply Eq. (11-8) with reference scales $s_{\mathrm{WER}} = 0.20$ and $s_L = 150\ \mathrm{ms}$ to find the break-even preference weight and winners at $w = 0.5$ and $w = 0.8$.

| Candidate | Latency $L$ (ms) | WER | Power (W) |
|---|---:|---:|---:|
| A | 80 | 12% | 0.8 |
| B | 100 | 10% | 0.8 |
| C | 90 | 14% | 1.0 |
| D | 160 | 8% | 0.7 |

**Key Answer Points**: Despite achieving the best WER ($8\%$) and lowest power ($0.7\ \mathrm{W}$) overall, Candidate D violates the latency ceiling ($160\ \mathrm{ms} > 150\ \mathrm{ms}$) and is eliminated first. Within feasible set $\{A, B, C\}$, plugging all three metrics into §11.5.4 Eq. (11-7) shows A strictly beats C on latency ($80 < 90$), WER ($12\% < 14\%$), and power ($0.8 < 1.0$) simultaneously, eliminating C by dominance; A is $20\ \mathrm{ms}$ faster than B while B is $2$ percentage points lower in WER (at identical $0.8\ \mathrm{W}$ power), leaving $\{A, B\}$ as the Pareto frontier (matching Fig. 41(a)).

Substituting A and B into the second line of §11.5.4 Eq. (11-8) (since both pass and tie on power, omitting power from the two-term soft cost changes nothing):

$$
\begin{aligned}
J_w(A) &= w\,\frac{0.12}{0.20} + (1 - w)\,\frac{80}{150} \\
&= \frac{3}{5}w + \frac{8}{15}(1 - w), \\
J_w(B) &= w\,\frac{0.10}{0.20} + (1 - w)\,\frac{100}{150} \\
&= \frac{1}{2}w + \frac{2}{3}(1 - w).
\end{aligned}
$$

Setting $J_w(A) = J_w(B)$ simplifies to $\frac{1}{15}w + \frac{8}{15} = -\frac{1}{6}w + \frac{2}{3}$; collecting terms gives $(\frac{1}{15}+\frac{1}{6})w = \frac{2}{3}-\frac{8}{15}$, or $\frac{7}{30}w = \frac{2}{15}$, yielding break-even crossover $w = 4/7 \approx 0.5714$ (the orange dash-dot tangent line touching both A and B in Fig. 41(a)).

At $w = 0.5 < 4/7$, $J_{0.5}(A) = 17/30 \approx 0.5667 < J_{0.5}(B) = 7/12 \approx 0.5833$, selecting A; at $w = 0.8 > 4/7$, $J_{0.8}(A) = 44/75 \approx 0.5867 > J_{0.8}(B) = 8/15 \approx 0.5333$, selecting B.

<a id="e11-11"></a>

#### E11-11: Passing Three Scenarios Individually Versus Claiming All Three Simultaneously

Three pre-specified test scenarios each execute $n_j = 100$ independent session trials with zero observed violations (each scenario obeys an i.i.d. binomial model internally, while true violation rates may differ across scenarios). First compute the single-scenario upper bound at $\alpha_j = 0.05$ and worst-case joint coverage; then design one-sided upper bounds guaranteeing **simultaneous three-scenario coverage of at least $95\%$**, and find the minimum zero-failure sample size per scenario required to push all three simultaneous upper bounds below $1\%$.

**Key Answer Points**: Let event $A_j$ denote that scenario $j$'s upper confidence bound covers its true violation rate, with individual miscoverage probability $P(A_j^{\mathrm{c}}) \le \alpha_j$. Regardless of inter-scenario independence, Boole's union bound ([NIST Bonferroni Multiple-Comparison Inequality](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm)) guarantees:

$$
\begin{aligned}
P\!\left(\bigcap_{j=1}^{J} A_j\right)
&= 1 - P\!\left(\bigcup_{j=1}^{J} A_j^{\mathrm{c}}\right) \\
&\ge 1 - \sum_{j=1}^{J} P(A_j^{\mathrm{c}}) \\
&\ge 1 - \sum_{j=1}^{J} \alpha_j.
\end{aligned}\tag{11-13}
$$

Applying §11.5.3 Eq. (11-4) to each of the three scenarios at $\alpha_j = 0.05$ gives per-scenario upper bounds $1 - 0.05^{1/100} \approx 2.9513\%$, yet Eq. (11-13) guarantees simultaneous three-scenario coverage of only $1 - 3\times 0.05 = 85\%$. Splitting total tail budget $\alpha$ equally across $J$ scenarios upfront and combining Eqs. (11-4) and (11-13) yields:

$$
\begin{aligned}
\alpha_j &= \frac{\alpha}{J}, \\
p_{\mathrm{U},j} &= 1 - \left(\frac{\alpha}{J}\right)^{1/n_j}.
\end{aligned}\tag{11-14}
$$

At $J = 3$, $\alpha = 0.05$, and $n_j = 100$, each simultaneous upper bound widens to $1 - (0.05/3)^{1/100} \approx 4.0117\%$. Requiring all three simultaneous bounds not to exceed $1\%$ sets $1 - (0.05/3)^{1/n_j} \le 0.01$, giving $n_j \ge \ln(0.05/3)/\ln(0.99) \approx 407.38$, which rounds up to **408** zero-failure trials per scenario ($407$ gives $1.00094\% > 1\%$; $408$ gives $0.99850\% \le 1\%$).

**End-to-end joint acceptance check (keeping undelivered timeouts in the denominator)**: Suppose each session triggers 1 planned response, where returning past $150\ \mathrm{ms}$ or failing to deliver valid audio before the observation cutoff counts as a violation (exact $150\ \mathrm{ms}$ counts as on time), and hard specifications cap true violation rate at $1\%$ in *both* "nominal" and "playback heavy-load stress" scenarios. Test logs for Candidates A and B are:

| Candidate & Scenario | Planned | On-Time | Late | Undelivered |
|---|---:|---:|---:|---:|
| A, Nominal | 600 | 600 (100 ms) | 0 | 0 |
| A, Stress | 20 | 17 (100 ms) | 1 (180 ms) | 2 |
| B, Nominal | 600 | 600 (125 ms) | 0 | 0 |
| B, Stress | 20 | 20 (incl. one 150 ms) | 0 | 0 |

Consider two common flawed reporting practices first: dropping undelivered hangs and computing nearest-rank pooled p99 over returned responses alone gives $100\ \mathrm{ms}$ for A and $125\ \mathrm{ms}$ for B, hiding A's two stress crashes; even restoring undelivered runs to the pooled denominator yields a pooled violation rate of $3/620 \approx 0.484\% < 1\%$ for A, because 600 nominal runs dilute A's $3/20 = 15\%$ stress failure rate (cross-scenario pooling dilution from §11.5.5).

The rigorous analysis evaluates scenario by scenario while splitting $\alpha_b = 0.05 / 8 = 0.00625$ across 8 one-sided tests (upper and lower directions across 2 candidates $\times$ 2 scenarios, guaranteeing $\ge 95\%$ simultaneous coverage via Eq. (11-13) even when candidates share correlated session inputs): in the nominal scenario, both A and B record $0/600$ violations, giving upper bound $1 - 0.00625^{1/600} \approx 0.8423\% \le 1\%$ via Eq. (11-4)—both **pass** nominal.

Under stress, B records $0/20$ violations, whose upper bound $1 - 0.00625^{1/20} \approx 22.4121\% > 1\%$ resolves to **undetermined** under §11.5.3 Eq. (11-3) (more stress trials needed); whereas A suffers 3 stress violations (1 late + 2 undelivered)—if true $p \le 0.01$, the exact binomial upper-tail probability of observing at least 3 violations in 20 independent trials (see [NIST Exact Binomial Confidence Limits](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm)) is at most:

$$\begin{aligned}
\Pr(K \ge 3 \mid p = 0.01)
&= 1 - \binom{20}{0}0.99^{20} - \binom{20}{1}(0.01)0.99^{19}
  - \binom{20}{2}(0.01)^2 0.99^{18} \\
&= 1 - 0.99^{20} - 20(0.01)0.99^{19} - 190(0.01)^2 0.99^{18} \\
&\approx 0.001004 < \alpha_b = 0.00625.
\end{aligned}$$

Because the binomial upper-tail probability $\Pr(K \ge 3 \mid p)$ increases strictly with $p \in (0, 1)$, $\Pr(K \ge 3 \mid p = 0.01) < \alpha_b$ implies that the exact Clopper–Pearson lower confidence bound dual to §11.5.3 Eq. (11-5) satisfies $p_{\mathrm{L,CP}} > 0.01$. Hence A's lower confidence bound under stress strictly exceeds the $1\%$ redline, eliminating A with a definitive **fail** (verify under `deadline_acceptance` of `E11-11` in the Chapter 11 experiment suite).

<a id="e11-12"></a>

#### E11-12: Both Modules Degrade Alone—Why Can Their Combination Improve?

On a fixed 100-reference-word test set, measured word error counts across four module toggle combinations are: Baseline (both off) = 20, Module A only = 22, Module B only = 23, and joint A+B = 10. Compute single-module deltas and the second-order interaction effect, explaining why "testing one module at a time and pruning individually unhelpful modules" can miss the optimal pipeline.

**Key Answer Points**: With 100 reference words, error counts equal percentage WERs directly. Enabling A alone degrades WER by $+2$ percentage points and enabling B alone degrades WER by $+3$ percentage points; under additive linearity, enabling both would degrade WER to $20\% + 2\% + 3\% = 25\%$, whereas actual joint A+B drops sharply to $10\%$. Denoting error rate under toggle state $a, b \in \{0, 1\}$ by $e_{ab}$, the statistical difference-in-differences interaction term is:

$$
\begin{aligned}
I &= (e_{11} - e_{01}) - (e_{10} - e_{00}) \\
&= e_{11} - e_{10} - e_{01} + e_{00}.
\end{aligned}\tag{11-15}
$$

Substituting into Eq. (11-15) gives $I = 10 - 22 - 23 + 20 = -15$ percentage points: turning on A raises WER by $2$ percentage points when B is off, yet *lowers* WER by $13$ percentage points once B is on (for instance, Module B suppresses heavy reverberation or aligns delays first, rescuing adaptive Module A from mismatch-induced target self-cancellation). Whenever upstream–downstream physical coupling exists between modules, selection ablations must evaluate the complete $2\times 2$ factorial grid.

<a id="e11-13"></a>

#### E11-13: More Noise Suppressed, Yet Larger Total Error—Why?

This problem reads and writes synthetic audio waveforms to quantify the physical trade-off between high-frequency noise attenuation and target harmonic preservation in low-pass FIR filtering. At sampling rate $f_s = 16000\ \mathrm{Hz}$ over $32000$ samples ($2\ \mathrm{s}$ duration, $t = n/f_s$) with $20\ \mathrm{ms}$ linear fade-in/out envelope $a(t) = \min\{1,\, t/0.02,\, (2 - t)/0.02\}$, construct a two-tone target ($500\ \mathrm{Hz}$ fundamental plus equal-amplitude $1500\ \mathrm{Hz}$ harmonic) corrupted by an additive $3500\ \mathrm{Hz}$ cosine interferer, all of amplitude $0.2$:

$$
\begin{aligned}
s[n] &= 0.2\,a(t)\cos(2\pi\cdot 500\,t) \\
&\quad + 0.2\,a(t)\cos(2\pi\cdot 1500\,t), \\
v[n] &= 0.2\,a(t)\cos(2\pi\cdot 3500\,t), \\
x[n] &= s[n] + v[n].
\end{aligned}
$$

Two candidate causal moving-average FIR filters ($L = 3$ taps vs. $L = 9$ taps) process $x[n]$ alone, each scaled uniformly so its magnitude response at $500\ \mathrm{Hz}$ equals $1$ exactly (zero initial history causal linear convolution, retaining the first $32000$ output samples).

Carry out the following three steps: (1) derive from a finite geometric series the causal frequency response, group delay, and normalized tap weights of both moving-average FIR filters; (2) within the unit-envelope steady-state window, compute each filter's $1500\ \mathrm{Hz}$ target retention ratio, $3500\ \mathrm{Hz}$ interferer attenuation, and delay-aligned analytical NMSE; and (3) verify the 16-bit PCM WAV read-back results and explain why the 9-tap filter suffers a higher total waveform error despite suppressing over $27.5\ \mathrm{dB}$ more noise.

**Key Answer Points**:

**Step 1: Derive causal frequency response from finite geometric series.** Writing digital angular frequency $\Omega_{\mathrm{d}} = 2\pi f / f_s$, the unscaled $L$-tap moving-average response equals $\frac{1}{L}\sum_{k=0}^{L-1}e^{-\mathrm{j}\Omega_{\mathrm{d}}k} = \frac{1 - e^{-\mathrm{j}L\Omega_{\mathrm{d}}}}{L(1 - e^{-\mathrm{j}\Omega_{\mathrm{d}}})}$.

Factoring half-angle linear phase $e^{-\mathrm{j}\Omega_{\mathrm{d}} d_L}$ (group delay $d_L = (L - 1)/2$ samples) out of numerator and denominator leaves real signed Dirichlet kernel $D_L(f)$, divided by $b_L = |D_L(500)|$ for unit $500\ \mathrm{Hz}$ gain:

$$
\begin{aligned}
D_L(f) &= \frac{\sin(L\Omega_{\mathrm{d}} / 2)}
  {L\sin(\Omega_{\mathrm{d}} / 2)}, \\
H_L^{(0)}(f) &= e^{-\mathrm{j}\Omega_{\mathrm{d}} d_L} D_L(f), \\
b_L &= |D_L(500)|, \\
h_L[k] &= \frac{1}{L b_L}, \qquad k = 0, \dots, L - 1.
\end{aligned}\tag{11-16}
$$

Take the continuous limit $D_L(0) = 1$ at $f = 0$; the normalized complex response is $H_L(f)=e^{-\mathrm{j}\Omega_{\mathrm{d}}d_L}D_L(f)/b_L$. Crucially, $D_L(f)$ is signed: past sidelobe zeros where $D_L(f) < 0$, a $\pi$ phase inversion occurs, so unsigned $|D_L(f)|$ must not replace signed $D_L(f)$ in waveform error formulas.

At $f_s = 16000\ \mathrm{Hz}$ and $f = 500\ \mathrm{Hz}$ ($\Omega_{\mathrm{d}} = \pi/16$): for $L = 3$, $D_3(f) = [1 + 2\cos(\Omega_{\mathrm{d}})]/3$, per-tap weight is $1/[1 + 2\cos(\pi/16)] \approx 0.33765868$, and group delay is $d_3 = 1$ sample ($0.0625\ \mathrm{ms}$); for $L = 9$, per-tap weight is $0.12679924$ with group delay $d_9 = 4$ samples ($0.25\ \mathrm{ms}$).

**Step 2: Analytical steady-state error and noise attenuation.** Let $A_L(f) = D_L(f)/b_L$ be the delay-compensated signed real gain. At $1500\ \mathrm{Hz}$ and $3500\ \mathrm{Hz}$: 3-tap $|A_3|$ equals $0.89916454$ and $0.46940656$; 9-tap $|A_9|$ equals $0.20591080$ and $0.01959116$ ($A_9(3500) \approx -0.01959116$, inverted). While 9 taps strongly suppress the interferer, they strip nearly $80\%$ of the target's $1500\ \mathrm{Hz}$ harmonic.

To exclude the $20\ \mathrm{ms}$ fades and startup transients, score inside unit-envelope steady-state window $\mathcal{I} = [1600, 30400)$ ($28800$ samples $= 1.8\ \mathrm{s}$, spanning exact integer cycles of all three tones so cross-frequency products vanish). Compensating group delay $d_L$ via $e_L[n] = y[n + d_L] - s[n]$ (slicing $[1601, 30401)$ for 3 taps and $[1604, 30404)$ for 9 taps) and writing $a_v = A_L(3500)$, NMSE and interferer attenuation are:

$$
\begin{aligned}
\mathcal{E}_L &= \frac{\sum_{n\in\mathcal{I}} |e_L[n]|^2}
  {\sum_{n\in\mathcal{I}} |s[n]|^2}, \\
\mathcal{E}_{L,\mathrm{dB}} &= 10\log_{10} \mathcal{E}_L, \\
R_{v,L} &= -20\log_{10} |a_v|.
\end{aligned}\tag{11-17}
$$

Because $500\ \mathrm{Hz}$ passes distortionlessly ($A_L(500) = 1$) and the target consists of two equal-power orthogonal cosines (so total target power is $2\times$ a single tone's power), dividing the sum of harmonic distortion $[A_L(1500)-1]^2$ and residual noise $A_L(3500)^2$ by $2$ gives $2\mathcal{E}_L = [A_L(1500) - 1]^2 + A_L(3500)^2$.

Splitting the two terms reveals the mechanism: for 3 taps, target distortion contributes $0.00508$ and residual noise $0.11017$, totaling $\mathcal{E}_3 \approx 0.11525515$ ($-9.38340\ \mathrm{dB}$) with noise attenuation $R_{v,3} \approx 6.56902\ \mathrm{dB}$.

For 9 taps, residual noise plunges to $0.00019$ ($R_{v,9} \approx 34.15880\ \mathrm{dB}$), yet target harmonic distortion swells to $0.31529$, totaling $\mathcal{E}_9 \approx 0.31548074$ ($-5.01027\ \mathrm{dB}$)—despite suppressing over $27.5\ \mathrm{dB}$ more noise, 9 taps suffer $4.37\ \mathrm{dB}$ *worse* total waveform NMSE.

**Step 3: 16-bit PCM WAV read-back verification.** Encoding clean target, noisy mixture, and both filtered outputs into 16-bit PCM WAVs under export gain $0.8$ and reading back directly in integer PCM domain gives:

| Candidate | 1500 Hz Target Amplitude Retention | 3500 Hz Noise Attenuation (dB) | Aligned NMSE (dB) |
|---|---|---|---|
| 3-tap FIR | 0.89923 | 6.56914 | −9.38396 |
| 9-tap FIR | 0.20593 | 34.15796 | −5.01061 |

Read-back values match analytical theory up to 16-bit integer rounding in the last two digits. See Figure 42 in [§11.2](#sec-11-2) for the per-frequency amplitude change and noise-suppression vs. target-preservation trade-off plot.

**Listening comparison and reproduction**: Lower playback volume before listening and compare "Clean Target $\rightarrow$ Noisy Mixture $\rightarrow$ 3-Tap Output $\rightarrow$ 9-Tap Output"—the 9-tap filter removes the piercing $3500\ \mathrm{Hz}$ whistle yet makes the bright two-tone target dull and muffled (generation details in [Section 14.1 of the Exercises and Audio Research Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#141-interference-suppression-vs-high-frequency-target-distortion-main-manifest-4-wavs-e11-13)):

[Clean Target](../codes/chapters/ch11/audio/selection_clean.wav)

[Noisy Mixture](../codes/chapters/ch11/audio/selection_mixture.wav)

[3-Tap Output](../codes/chapters/ch11/audio/selection_fir3.wav)

[9-Tap Output](../codes/chapters/ch11/audio/selection_fir9.wav)

<a id="e11-14"></a>

#### E11-14: Deterministic Interval Dominance Versus Crossing a Hard Threshold

Deterministic rectangular error envelopes on latency and WER (true values may lie anywhere inside each box; both lower-is-better) are tabulated below for three candidates. Derive the necessary and sufficient condition for asserting "A deterministically dominates B" under interval uncertainty, evaluate dominance between A & B and between A & C, and contrast against three-state verdicts under hard ceiling "latency $\le 92\ \mathrm{ms}$" (if any candidate completely lacks a required measurement interval, overall status likewise resolves to `undetermined` under Eq. (11-3)).

| Candidate | Latency Interval (ms) | WER Interval |
|---|---|---|
| A | [80, 90] | [0.10, 0.12] |
| B | [100, 110] | [0.14, 0.16] |
| C | [85, 95] | [0.11, 0.13] |

**Key Answer Points**: Denote Candidate A's closed interval on metric $j$ by $[\ell_{A,j}, u_{A,j}]$ and B's by $[\ell_{B,j}, u_{B,j}]$. Guaranteeing §11.5.4 Eq. (11-7) for *every* pair of realizations inside their respective boxes requires A's worst-case upper bound not to exceed B's best-case lower bound on every metric, with strict inequality on at least one:

$$
\begin{aligned}
u_{A,j} &\le \ell_{B,j}, \qquad \forall\, j, \\
u_{A,k} &< \ell_{B,k}, \qquad \exists\, k.
\end{aligned}\tag{11-18}
$$

By transitivity, $f_j(A) \le u_{A,j} \le \ell_{B,j} \le f_j(B)$ holds everywhere, strictly on $k$. Checking A versus B: worst latency $90 < 100$ and worst WER $0.12 < 0.14$ satisfy Eq. (11-18), so **A deterministically dominates B**.

Between A and C, however, the rectangular boxes overlap, violating Eq. (11-18): realizations $A = (90, 0.12)$ and $C = (85, 0.11)$ make C dominate A, whereas $A = (80, 0.10)$ and $C = (95, 0.13)$ make A dominate C—neither dominates deterministically under current uncertainty. Imposing hard threshold "latency $\le 92\ \mathrm{ms}$" in §11.5.3 Eq. (11-3) yields **pass** for A ($u = 90 \le 92$), **fail** for B ($\ell = 100 > 92$), and **undetermined** for C ($[85, 95]$ straddles $92$)—confirming that "checking against a fixed hard threshold" and "checking pairwise interval dominance" are mathematically distinct judgments.

<a id="e11-15"></a>

#### E11-15: How Low an Hourly False-Alarm Rate Can Two Zero-Trigger Hours Certify?

Over a pre-fixed continuous negative recording of duration $T = 2\ \mathrm{h}$, a wake-word system observes $0$ false triggers. Modeling false triggers as a **Homogeneous Poisson Process (HPP)** of constant intensity $\lambda$ (events/hour)—where counts over disjoint intervals are independent and total count $N$ over duration $T$ follows a Poisson distribution with mean $\lambda T$—derive the one-sided $95\%$ ($\alpha = 0.05$) upper confidence bound $\lambda_{\mathrm{U}}$ on true hourly false-alarm rate, and find the minimum pre-committed zero-trigger test duration required to certify $\lambda_{\mathrm{U}} \le \lambda_0 = 0.1\ \mathrm{h}^{-1}$.

**Key Answer Points**: From the [NIST Poisson Probability Mass Function](https://www.itl.nist.gov/div898/handbook/eda/section3/eda366j.htm), the probability of observing zero events over duration $T$ is $P(N = 0) = e^{-\lambda T}$. Setting this tail probability equal to $\alpha$ and taking natural logarithms (the reciprocal of the Mean Time Between Failures lower bound $T/(-\ln\alpha)$ in [NIST Homogeneous Poisson Zero-Failure Confidence Bounds](https://www.itl.nist.gov/div898/handbook/apr/section4/apr451.htm)) gives:

$$
\begin{aligned}
e^{-\lambda_{\mathrm{U}} T} &= \alpha, \\
\lambda_{\mathrm{U}} &= \frac{-\ln\alpha}{T}, \\
\lambda_{\mathrm{U}} \le \lambda_0 &\Longleftrightarrow
  T \ge \frac{-\ln\alpha}{\lambda_0}.
\end{aligned}\tag{11-19}
$$

Here $-\ln\alpha$ is dimensionless and $T$ is in hours, giving $\lambda_{\mathrm{U}}$ in events/hour. Substituting $-\ln 0.05 \approx 2.99573227355$ and $T = 2\ \mathrm{h}$ yields $\lambda_{\mathrm{U}} \approx 1.49786613678\ \mathrm{h}^{-1}$—passing a $2\ \mathrm{h}$ test falls more than an order of magnitude short of certifying $\le 0.1\ \mathrm{h}^{-1}$.

Plugging $\lambda_0 = 0.1$ into Eq. (11-19) requires pre-committing and passing at least $T \ge 2.99573227355 / 0.1 \approx 29.96\ \mathrm{h}$ with zero false triggers. Keep model boundaries in view: non-stationary TV dialogue often produces clustered bursts of false triggers, while post-trigger cooldown windows break independent increments locally—acceptance protocols must freeze cooldown windows and acoustic exposure mixes jointly.

<a id="e11-16"></a>

#### E11-16: Same Two Words—Why Does Reference Utterance Splitting Alter ORC-WER?

A single talker utters a continuous two-token phrase `a b` ($N_{\mathrm{ref}} = 2$), while a two-slot separation-ASR pipeline outputs `a` on Slot 1 and `b` on Slot 2 (mid-utterance cross-slot fracture). Compare ORC-WER and cpWER via §11.2 Eq. (11-1) under two reference segmentation conventions: (1) keeping `a b` as one intact two-word utterance; (2) splitting the reference artificially into two single-word utterances `a` and `b`.

**Key Answer Points**:

- **ORC-WER under one intact utterance**: By [§§3.3–3.4 (Eqs. (4)–(5), printed p. 29) of the 2023 MeetEval paper](https://www.isca-archive.org/chime_2023/neumann23_chime.pdf), ORC-WER assigns each reference utterance as an indivisible unit to a single slot. Assigning `a b` to Slot 1 forms recombined references `a b` on Slot 1 and $\varnothing$ on Slot 2: Slot 1 misses `b` (1 deletion) and Slot 2 inserts `b` (1 insertion), totaling $2$ errors; assigning `a b` to Slot 2 symmetrically misses `a` on Slot 2 and inserts `a` on Slot 1, again totaling $2$ errors. Thus $\mathrm{ORC\text{-}WER} = 2/2 = 100\%$.
- **ORC-WER after splitting into two utterances**: The assignment space expands from $2^1 = 2$ to $2^2 = 4$ choices; routing Utterance 1 (`a`) to Slot 1 and Utterance 2 (`b`) to Slot 2 matches the system's dual-slot output identically for $0$ errors, collapsing $\mathrm{ORC\text{-}WER}$ to $0\%$. Without changing a single system output token, chopping reference utterances masked a mid-sentence slot-jump defect.
- **Invariance of cpWER**: Concatenating globally by speaker yields the same full reference `a b` (paired with $\varnothing$) regardless of utterance splitting; every global permutation leaves one word deleted on one slot and inserted on the other, holding $\mathrm{cpWER}$ invariant at $2/2 = 100\%$.

<a id="e11-17"></a>

#### E11-17: When the Right Word Appears at the Wrong Time, Can WER Still Be Zero?

A reference sequence contains a single word `"a"` spoken over $[0, 1]\ \mathrm{s}$; the system hypothesis also contains a single word `"a"`, emitted at $[10, 11]\ \mathrm{s}$. Compute timestamp-free unit-cost Levenshtein edit distance first, then set time collar $c = 0$ and enforce strict interval overlap for any match or substitution while keeping unit cost $1$ per insertion or deletion.

**Key Answer Points**: For reference tokens $r_1, \dots, r_m$ and hypothesis tokens $h_1, \dots, h_n$, let $D_{ij}$ denote minimum time-constrained edit cost over prefixes $r_{1:i}$ and $h_{1:j}$ with boundary conditions $D_{i0} = i$ and $D_{0j} = j$. Letting $\chi_{ij} \in \{0, 1\}$ indicate whether $r_i$ and $h_j$ overlap under collar $c$, and writing lexical mismatch $u_{ij} = \mathbf{1}[r_i \ne h_j]$, the dynamic programming recurrence is:

$$
\begin{aligned}
c_{ij} &= \begin{cases}
u_{ij}, & \chi_{ij} = 1, \\
2, & \chi_{ij} = 0,
\end{cases} \\
A_{ij} &= D_{i-1,j} + 1, \\
B_{ij} &= D_{i,j-1} + 1, \\
T_{ij} &= D_{i-1,j-1} + c_{ij}, \\
D_{ij} &= \min\{A_{ij},\, B_{ij},\, T_{ij}\}.
\end{aligned}\tag{11-20}
$$

In Eq. (11-20), $A_{ij}$, $B_{ij}$, and $T_{ij}$ represent cumulative candidate costs for deleting $r_i$, inserting $h_j$, and diagonal pairing: when intervals overlap ($\chi_{ij} = 1$), matching identical words costs $0$ and substituting distinct words costs $1$; when intervals are disjoint ($\chi_{ij} = 0$), diagonal cost becomes $2$ (blocking cheap cross-time substitutions).

For our data: standard edit distance ignores the $9\ \mathrm{s}$ offset and pairs the two `"a"`s for $0$ errors; under Eq. (11-20) at zero collar ($c = 0$), $[0, 1]\ \mathrm{s}$ and $[10, 11]\ \mathrm{s}$ are disjoint ($\chi_{11} = 0$), so $D_{11} = \min\{1+1,\, 1+1,\, 0+2\} = 2$, giving time-constrained WER $2/1 = 200\%$ (insertions can push WER above $100\%$; do not clip WER at $100\%$). Had the hypothesis occurred at $[0.2, 0.8]\ \mathrm{s}$, $\chi_{11} = 1$ and $u_{11} = 0$ would restore $0\%$ WER immediately.

For overlap checks, positive-duration reference interval $[a, b]$ expands bilaterally to $[a - c, b + c]$ against hypothesis $[u, v]$ and requires strict inequalities $a - c < v$ and $b + c > u$ (touching endpoints do not overlap; zero-length timestamp conventions appear in [Scoring Kernel Contracts](../codes/chapters/ch00/research_en/03_industrial_deployment.md#meeting-kernel-contracts)).

Because stretching every hypothesis word's span across the full recording would defeat overlap checks, [§4.1 and Fig. 2 (printed pp. 29–30) of the 2023 MeetEval paper](https://www.isca-archive.org/chime_2023/neumann23_chime.pdf) recommend character-proportional word intervals on the reference side and midpoint collapse on the hypothesis side when only utterance boundaries exist—for a $6\ \mathrm{s}$ utterance containing `a` (1 char) and `bbb` (3 chars, 4 non-space chars total):

| Token | Character Count | Character-Proportional Span (s) | Midpoint (s) |
|---|---|---|---|
| a | 1 | [0, 1.5] | 0.75 |
| bbb | 3 | [1.5, 6] | 3.75 |

<a id="e11-18"></a>

#### E11-18: When Scenario Composition Shifts, Which FIR Candidate Wins?

Reusing the 3-tap and 9-tap FIR coefficients and unit-$500\ \mathrm{Hz}$ normalization of [E11-13](#e11-13), construct two $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ synthetic scenarios ($20\ \mathrm{ms}$ linear fade ramps, zero initial history): **Single-Tone Scenario S** has a pure $500\ \mathrm{Hz}$ cosine target of amplitude $0.2$; **Dual-Tone Scenario D** superimposes $500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$ cosines of amplitude $0.2$ each (identical to [E11-13](#e11-13)); both scenarios add a $3500\ \mathrm{Hz}$ cosine interferer of amplitude $0.2$.

Evaluate both analytical and 16-bit PCM read-back scores per scenario, then compare filter selection under §11.5.5 Eq. (11-10) fixed composition, §11.5.6 Eq. (11-11) interval worst-case composition, and scenario minimax.

**Key Answer Points**:

**Step 1: Verify input SNRs and file-alignment conventions.** Within the unit-envelope steady-state window prior to scaling, target power is $0.2^2/2 = 0.02$ in S and $2\times 0.2^2/2 = 0.04$ in D against interferer power $0.02$; input SNRs are $0\ \mathrm{dB}$ for S and $10\log_{10} 2 \approx 3.0103\ \mathrm{dB}$ for D.

All eight WAVs apply export gain $0.8$ and retain full convolution tails to $32008$ samples (references and mixtures zero-padded by 8 samples, 3-tap keeping 2 true tail samples + 6 zeros, 9-tap keeping all 8 true tail samples). Scoring slices source window $[1600, 30400)$ ($28800$ samples) against $[1601, 30401)$ for 3 taps and $[1604, 30404)$ for 9 taps.

**Step 2: Per-scenario analytical NMSE.** Using signed real gain $A_L(f) = D_L(f)/b_L$ from [E11-13](#e11-13) Eq. (11-16): in Scenario S, the $500\ \mathrm{Hz}$ target passes intact leaving only $3500\ \mathrm{Hz}$ residual noise at equal input power, so linear NMSE equals $A_L(3500)^2$ directly; in Scenario D, incorporating $1500\ \mathrm{Hz}$ harmonic distortion over doubled target power gives linear NMSE $\bigl\{[A_L(1500) - 1]^2 + A_L(3500)^2\bigr\}/2$ (identical to [E11-13](#e11-13)):

| Candidate | Scenario S (Single-Tone) Linear NMSE | Scenario D (Dual-Tone) Linear NMSE |
|---|---:|---:|
| 3-tap FIR | 0.2203425170 | 0.1152551537 |
| 9-tap FIR | 0.0003838135 | 0.3154807375 |

The reversal across columns is pronounced: without high-frequency target harmonics (Scenario S), 9 taps reduce error to $1/574$ of 3 taps; once the $1500\ \mathrm{Hz}$ harmonic enters (Scenario D), 9 taps attenuate the target so severely that their error is nearly $3\times$ worse than 3 taps.

**Step 3: Fixed composition, interval worst-case composition, and scenario minimax.** Let $q \in [0, 1]$ denote Scenario S deployment share and $1 - q$ denote Scenario D share. Writing stratified dimensionless linear NMSE via §11.5.5 Eq. (11-10), interval worst-composition loss $R_L$ over $q \in [q_-, q_+] = [0.25, 0.75]$, and scenario minimax loss $S_L$ via §11.5.6 Eq. (11-11):

$$
\begin{aligned}
J_L(q) &= q\,\mathcal{E}_{L,S} + (1 - q)\,\mathcal{E}_{L,D}, \\
R_L &= \max_{q \in [q_-, q_+]} J_L(q) \\
&= \max\!\left\{J_L(q_-),\, J_L(q_+)\right\}, \\
S_L &= \max\!\left\{\mathcal{E}_{L,S},\, \mathcal{E}_{L,D}\right\}.
\end{aligned}
$$

Equating $J_3(q) = J_9(q)$ solves the linear break-even equation in $q$:

$$
\begin{aligned}
&(0.1152551537 - 0.3154807375) \\
&\quad + q\bigl[(0.2203425170 - 0.1152551537) \\
&\qquad - (0.0003838135 - 0.3154807375)\bigr] = 0, \\
&-0.2002255838 + 0.4201842873\,q = 0,
\end{aligned}
$$

giving crossover share $q^* = 0.2002255838 / 0.4201842873 \approx 0.4765184941$:

- At known $q = 0.25 < q^*$ (dual-tone dominant), $J_3 \approx 0.1415269945 < J_9 \approx 0.2367065065 \implies$ select **3-tap FIR**;
- At known $q = 0.75 > q^*$ (single-tone dominant), $J_3 \approx 0.1940706761 > J_9 \approx 0.0791580445 \implies$ select **9-tap FIR**;
- Under uncertain composition $q \in [0.25, 0.75]$, endpoint maxima give $R_3 = J_3(0.75) \approx 0.1940706761 < R_9 = J_9(0.25) \approx 0.2367065065 \implies$ robust interval criterion selects **3-tap FIR**;
- Under scenario minimax, $S_3 \approx 0.2203425170 < S_9 \approx 0.3154807375 \implies$ likewise selects **3-tap FIR**, with a higher risk bound than the narrowed-interval $R_L$.

See Figure 59 in [§11.5.6](#sec-11-5-6) for the per-scenario aligned NMSE bar chart and composition-weight sensitivity lines (analytical and PCM crossovers sit at $0.4765184941$ and $0.4765204439$, respectively).

**Step 4: Read-back verification across all eight 16-bit PCM files and two aggregation traps.** Denoting aligned-window signed 16-bit integer samples of reference and output by $r_n$ and $o_n$, actual PCM linear NMSE is computed directly from the exact integer sum-of-squares ratio $E/D = \sum_n (o_n - r_n)^2 / \sum_n r_n^2$:

| Scenario & Candidate | Analytical Linear NMSE | Actual PCM Linear NMSE | Actual PCM NMSE (dB) |
|---|---:|---:|---:|
| S, 3-tap FIR | 0.2203425170 | 0.2203318211 | −6.5692 |
| S, 9-tap FIR | 0.0003838135 | 0.0003852689 | −34.1424 |
| D, 3-tap FIR | 0.1152551537 | 0.1152401155 | −9.3840 |
| D, 9-tap FIR | 0.3154807375 | 0.3154562032 | −5.0106 |

Substituting the PCM ratios above yields $0.1415130419$ vs. $0.2366884696$ at $q = 0.25$; $0.1940588947$ vs. $0.0791530025$ at $q = 0.75$; interval worst cases $R_L$ of $0.1940588947$ vs. $0.2366884696$; and scenario minimax $S_L$ of $0.2203318211$ vs. $0.3154562032$.

These read-back results also expose two subtle **post-hoc aggregation-switching traps**:

1. **Normalize-then-average vs. pool-energies-then-divide**: Fix $q = 0.55$. Normalizing dimensionless NMSE per scenario before weighting via Eq. (11-10) gives $0.173041$ (3-tap) versus $0.142167$ (9-tap), selecting **9-tap FIR**; pooling weighted numerator and denominator energies $(q E_{L,S} + (1-q)E_{L,D})/(q D_S + (1-q)D_D)$ flips the result to $0.155103$ versus $0.195944$, selecting **3-tap FIR**. Because dual-tone target energy $D_D$ is roughly double single-tone $D_S$, pooling denominators silently doubles Scenario D's effective weight.
2. **Average-linear-then-dB vs. convert-to-dB-then-average**: Fix $q = 0.25$. Taking $10\log_{10} J_L(0.25)$ gives $-8.4920\ \mathrm{dB}$ (3-tap) vs. $-6.2582\ \mathrm{dB}$ (9-tap), selecting **3-tap FIR**; converting each scenario's NMSE to dB before averaging flips scores to $-8.6803\ \mathrm{dB}$ vs. $-12.2935\ \mathrm{dB}$, selecting **9-tap FIR**. Averaging in dB equals taking a weighted **geometric mean** $\mathcal{E}_{L,S}^{q}\mathcal{E}_{L,D}^{1-q}$, letting 9-tap's $-34.14\ \mathrm{dB}$ in Scenario S drag down the overall average (for the AM–GM geometric-mean proof see [Chapter 0, §0.1.2](00_math-foundations.md#sec-0-1-2), and for block ERLE see [Chapter 6, E06-18](06_aec.md#e06-18)).

**Listening comparison and verification**: Lower volume before listening, and compare "Target $\rightarrow$ Mixture $\rightarrow$ 3-Tap $\rightarrow$ 9-Tap" within Single-Tone S and Dual-Tone D groups respectively. Exact integer energies are recorded in the [dual-scenario audio manifest](../codes/chapters/ch11/scenario_audio/MANIFEST.json), produced and verified by the [selection audio generator script](../codes/chapters/ch11/examples/generate_selection_audio.py):

[S Single-Tone Target](../codes/chapters/ch11/scenario_audio/selection_single_target.wav)

[S Mixture Input](../codes/chapters/ch11/scenario_audio/selection_single_mixture.wav)

[S 3-Tap Output](../codes/chapters/ch11/scenario_audio/selection_single_fir3.wav)

[S 9-Tap Output](../codes/chapters/ch11/scenario_audio/selection_single_fir9.wav)

[D Dual-Tone Target](../codes/chapters/ch11/scenario_audio/selection_dual_target.wav)

[D Mixture Input](../codes/chapters/ch11/scenario_audio/selection_dual_mixture.wav)

[D 3-Tap Output](../codes/chapters/ch11/scenario_audio/selection_dual_fir3.wav)

[D 9-Tap Output](../codes/chapters/ch11/scenario_audio/selection_dual_fir9.wav)

<a id="e11-19"></a>

#### E11-19: Can Empty Outputs, Missing Sessions, and Scorer Crashes All Be Filled with Zeros?

A frozen test plan specifies 5 sessions totaling 10 reference word tokens (each lowercase letter is one token, scored by standard permutation-free unit-cost edit distance). Actual deliverables and scoring callback outcomes for a system under test across the 5 sessions are tabulated below; determine per-session error counts and summarize scored-subset WER, both coverage metrics, and full-test-set ranking eligibility.

| Session | Reference Tokens | Deliverable & Scorer Status | Actual Event |
|---|---|---|---|
| s0 | a b | Hypothesis is `a c` | Scored normally |
| s1 | d e | Valid empty token list `[]` delivered | Empty output, validly scored |
| s2 | f g h | Missing hypothesis field | Missing hypothesis |
| s3 | i | Raw string delivered, violating token-list contract | Malformed format |
| s4 | j k | Valid list delivered; controlled scorer callback raises exception | Scorer runtime exception |

**Key Answer Points.** Session `s0` substitutes `c` for `b`, giving one error for two reference words. Session `s1` returns a valid empty token list `[]`. Both reference words, `d` and `e`, count as deletions. Three sessions have no valid edit count: `s2` lacks an output key, `s3` violates the schema (`ValueError`), and the scorer raises `RuntimeError` for `s4`. Record each missing count as `None` and retain its failure reason.

Writing $N_p, W_p$ for planned sessions and reference words, and $N_s, W_s, E_s$ for validly scored sessions, scored reference words, and cumulative errors, session coverage, word coverage, and scored-subset conditional WER are:

$$
\begin{aligned}
C_s &= \frac{N_s}{N_p}, \qquad C_w = \frac{W_s}{W_p}, \\
\mathrm{WER}_{\mathrm{subset}} &= \frac{E_s}{W_s}.
\end{aligned}
$$

Summarizing numerators and denominators gives:

| Summary Quantity | Numerator & Denominator | Result |
|---|---|---|
| Planned reference words | 2+2+3+1+2 | 10 |
| Scored-subset reference words | 2+2 | 4 |
| Scored-subset word errors | 1+2 | 3 |
| Session scoring coverage | 2/5 | 40% |
| Reference-word scoring coverage | 4/10 | 40% |
| Scored-subset WER | 3/4 | 75% |
| Full-test-set WER | Three sessions lack valid error counts | Undefined |

Here $C_s = 2/5$ and $C_w = 4/10$ happen to match at $40\%$, but diverge across unequal-length sessions. Even if benchmark rules pre-declare penalizing missing hypotheses as empty token lists, that converts `s2` alone into 3 deletions ($C_s = 3/5$, $C_w = 7/10$, $\mathrm{WER}_{\mathrm{subset}} = 6/7$), leaving `s3` and `s4` unscorable.

Whenever unscored sessions exist, neither $3/10 = 30\%$ (crediting 6 untested words as error-free) nor the subset's $75\%$ may be reported as full-test-set WER; on any leaderboard requiring $100\%$ planned-session completion, this submission is ineligible for full ranking (see [Scoring Kernel Contracts](../codes/chapters/ch00/research_en/03_industrial_deployment.md#meeting-kernel-contracts)).

<a id="e11-20"></a>

#### E11-20: Why the Lowest-Noise Beamformer Cannot Directly Pass System Selection

A three-microphone ULA sits along the $x$-axis at $(-0.04, 0, 0)$, $(0, 0, 0)$, and $(0.04, 0, 0)\ \mathrm{m}$, taking the center 2nd microphone as phase and amplitude reference; operating frequency is $f = 1\ \mathrm{kHz}$ at sound speed $c = 343\ \mathrm{m/s}$, measuring azimuth from broadside $+y$ ($0^\circ$) positively toward $+x$.

The nominal design target direction is $0^\circ$, whereas the actual talker stands at $5^\circ$ ($5^\circ$ pointing mismatch), accompanied by a strong directional interferer at $20^\circ$. Compare fixed delay-and-sum (DS) against diagonally loaded MVDR at relative loading factors $\alpha_{\mathrm{dl}} = 0, 0.1, 1$, combining acoustic hard constraints with device latency evidence for a complete three-state selection verdict.

**Key Answer Points**:

**Step 1: Narrowband statistical model with pointing mismatch and loading convention.** Denoting microphone $m$'s $x$-coordinate by $p_m$, far-field plane-wave steering entries are $a_m(\theta) = \exp(\mathrm{j}2\pi f p_m \sin\theta / c)$. Nominal design steering vector is $\vec a_0 = \vec a(0^\circ) = [1, 1, 1]^\top$, true talker steering vector is $\vec a_5 = \vec a(5^\circ)$, and interferer steering vector is $\vec b = \vec a(20^\circ)$.

Target $s$ and interferer $v$ both have unit power $1$, i.i.d. sensor self-noise $\vec e$ has per-channel power $0.01$, all three are mutually uncorrelated, true noise spatial covariance is $\mathbf{R}_{nn}$, and trace-scaled absolute diagonal loading is $\varepsilon$:

$$
\begin{aligned}
\vec x &= \vec a_5 s + \vec b v + \vec e, \\
\mathbf{R}_{nn} &= \vec b\vec b^H + 0.01\mathbf{I}, \\
\varepsilon &= \frac{\alpha_{\mathrm{dl}}}{3}\operatorname{tr}(\mathbf{R}_{nn})
  = 1.01\alpha_{\mathrm{dl}}.
\end{aligned}\tag{11-21}
$$

Equation (11-21) embodies **strict separation of design and evaluation**: when solving MVDR weights, the algorithm sees only nominal $\vec a_0$ and inverts loaded matrix $\mathbf{R}_{nn} + \varepsilon\mathbf{I}$; when scoring physical performance, target speech arrives along $\vec a_5$ and output noise power is evaluated on the **unloaded physical covariance** $\mathbf{R}_{nn}$.

**Step 2: Closed-form weights via rank-one elimination.** Fixed DS weights are $\vec w_{\mathrm{DS}} = \vec a_0 / 3$. For MVDR, write diagonal scalar $q = 0.01 + 1.01\alpha_{\mathrm{dl}} > 0$, giving positive-definite matrix $q\mathbf{I} + \vec b\vec b^H$ ($\|\vec b\|_2^2 = \vec b^H\vec b = 3$).

Defining intermediate vector $\vec z = (q\mathbf{I} + \vec b\vec b^H)^{-1}\vec a_0$, i.e., $q\vec z + \vec b(\vec b^H\vec z) = \vec a_0$, left-multiplying by $\vec b^H$ gives $(q + 3)(\vec b^H\vec z) = \vec b^H\vec a_0$, solving $\vec z$ and normalized MVDR weights in closed form (matching the [Chapter 5 beamforming core](../codes/chapters/ch05/core/beamforming.py)):

$$
\begin{aligned}
\beta &= \vec b^H \vec a_0, \\
\vec z &= \frac{1}{q}\Bigl(\vec a_0
  - \frac{\beta\vec b}{q + 3}\Bigr), \\
\vec w &= \frac{\vec z}{\vec a_0^H \vec z}.
\end{aligned}\tag{11-22}
$$

Each outer sensor is $0.04\ \mathrm{m}$ from the center sensor, and the two outer sensors are $0.08\ \mathrm{m}$ apart. The $20^\circ$ interferer steering phase $\phi_{20}=80\pi\sin 20^\circ / 343 \approx 0.250609\ \mathrm{rad}$ gives real scalar $\beta = 1 + 2\cos(0.250609)$.

At $\alpha_{\mathrm{dl}} = 1$ ($\varepsilon = 1.01$, $q = 1.02$), Eq. (11-22) yields conjugate-symmetric weights $w_1 \approx 0.342249 + 0.212328\mathrm{j}$, $w_2 \approx 0.315503$, and $w_3 \approx 0.342249 - 0.212328\mathrm{j}$, summing identically to $1$ ($\vec w^H\vec a_0 = 1$).

**Step 3: Strictly separate three spatial noise metrics.** Because all four candidates satisfy $\vec w^H\vec a_0 = 1$, nominal target output power is $1$. Write squared weight norm $\nu_w = \vec w^H\vec w$; with dimensionless spacing $d_{mn}=2f|p_m - p_n|/c$, construct the 3D spherically isotropic diffuse coherence matrix $\Gamma_{mn} = \operatorname{sinc}(d_{mn})$ ($\operatorname{sinc}(x) = \sin(\pi x)/(\pi x)$) and $\gamma_w = \vec w^H\mathbf{\Gamma}\vec w$. Nominal White Noise Gain, isotropic Directivity Index, and true-field output noise power are:

$$
\begin{aligned}
\mathrm{WNG}_{\mathrm{dB}} &= -10\log_{10} \nu_w, \\
\mathrm{DI} &= -10\log_{10} \gamma_w, \\
P_{n,\mathrm{out}} &= \vec w^H \mathbf{R}_{nn} \vec w.
\end{aligned}\tag{11-23}
$$

Equation (11-23) keeps three distinct noise covariances apart: Line 1 uses $\mathbf{I}$ (independent sensor self-noise), Line 2 uses $\mathbf{\Gamma}$ (ideal isotropic diffuse reference, reported as "Separate-Model DI" below), and only Line 3 uses the actual scene covariance $\mathbf{R}_{nn}$:

| Candidate | WNG (dB) | Separate-Model DI (dB) | Actual Output Noise Power |
|---|---|---|---|
| DS | 4.771213 | 0.506780 | 0.962116 |
| MVDR, $\alpha_{\mathrm{dl}}=0$ | −8.432492 | −4.754189 | 0.075070 |
| MVDR, $\alpha_{\mathrm{dl}}=0.1$ | −3.955840 | −1.944528 | 0.239407 |
| MVDR, $\alpha_{\mathrm{dl}}=1$ | 3.726580 | 0.380762 | 0.766901 |

**Step 4: Total actual error under $5^\circ$ target pointing mismatch.** Writing complex response at the true $5^\circ$ talker direction as $H = \vec w^H\vec a_5$ and referencing clean target $s$ at the center microphone, output error is $(H - 1)s + \vec w^H(\vec b v + \vec e)$. By orthogonality and unit target power, complex response error magnitude, target distortion power, and actual total NMSE are:

$$
\begin{aligned}
\varepsilon_H &= |H - 1|, \qquad
P_{\mathrm{err,s}} = \varepsilon_H^2, \\
\mathrm{NMSE}_{\mathrm{act}} &=
  \varepsilon_H^2 + P_{n,\mathrm{out}}.
\end{aligned}\tag{11-24}
$$

Note that Eq. (11-24) takes the modulus of **complex difference** $H - 1$, not magnitude difference $||H| - 1|$: a $90^\circ$ phase shift $H = \mathrm{j}$ has $|H| = 1$ yet incurs waveform error $|\mathrm{j} - 1| = \sqrt{2}$. Because this 3-mic array is symmetric around center Mic 2 and both $\vec w$ and $\vec a_5$ are conjugate-symmetric, imaginary parts cancel exactly, making "Actual $H$" purely real in the table below:

| Candidate | Actual $H$ | Complex Response Error $\varepsilon_H$ | Target Error Power | Actual Total NMSE |
|---|---|---|---|---|
| DS | 0.998641 | 0.001359 | 0.000001847 | 0.962118 |
| MVDR, $\alpha_{\mathrm{dl}}=0$ | 0.766431 | 0.233569 | 0.054555 | 0.129625 |
| MVDR, $\alpha_{\mathrm{dl}}=0.1$ | 0.866379 | 0.133621 | 0.017855 | 0.257262 |
| MVDR, $\alpha_{\mathrm{dl}}=1$ | 0.971504 | 0.028496 | 0.000812 | 0.767713 |

**Step 5: Joint three-state acceptance across acoustic hard constraints and device latency evidence.** Specifications enforce three hard constraints: (1) $\mathrm{WNG}_{\mathrm{dB}} \ge 0\ \mathrm{dB}$; (2) $5^\circ$-mismatch target error $\varepsilon_H \le 0.03$; and (3) target-hardware end-to-end latency $\le 150\ \mathrm{ms}$ (unmeasured at this single-frequency design stage). Applying §11.5.3 Eq. (11-3) yields:

| Candidate | Two Acoustic Constraints | Device Latency Evidence | Overall Specification Status |
|---|---|---|---|
| DS | Pass | Unmeasured | Undetermined |
| MVDR, $\alpha_{\mathrm{dl}}=0$ | Fail | Unmeasured | Fail |
| MVDR, $\alpha_{\mathrm{dl}}=0.1$ | Fail | Unmeasured | Fail |
| MVDR, $\alpha_{\mathrm{dl}}=1$ | Pass | Unmeasured | Undetermined |

Although unloaded MVDR ($\alpha_{\mathrm{dl}} = 0$) posts the lowest total NMSE ($0.129625$), it amplifies self-noise by $8.43\ \mathrm{dB}$ and strips over $23\%$ of target amplitude at $5^\circ$, failing Round 1. Between acoustic passes $\{\mathrm{DS},\,\mathrm{MVDR}(\alpha_{\mathrm{dl}}=1)\}$, $\alpha_{\mathrm{dl}} = 1$ achieves lower single-frequency NMSE ($0.767713$ vs. $0.962118$) and proceeds first to the wideband check below, while overall device status stays `undetermined` until latency is measured. See Figure 74 and the summary table in [§11.5.8](#sec-11-5-8) for the visual comparison of output noise power, target mismatch error, WNG, and diffuse-field DI across all four narrowband candidates.

<a id="e11-20-wideband"></a>

**Repeat the selection over a wider band.** Keeping sensor positions, angles, and normalized powers fixed, compute weights on a 4096-point grid at $16\ \mathrm{kHz}$. Because beam output is $\vec w^H\vec x = \sum_m w_m^* x_m$, channel $m$'s linear filter response is the conjugate $w_m^*$. A direct 4096-point inverse FFT of zero-phase weights wraps negative-time taps onto the array tail (non-causal), so shifting time zero right by 64 samples centers the symmetric mainlobe; retaining samples $0\text{–}128$ (129 taps) with a Hamming window yields a 64-sample-delayed ($4\ \mathrm{ms}$) causal linear-phase FIR. Remove that common 64-sample delay and check both limits across all 794 bins in $300\text{–}3400\ \mathrm{Hz}$:

| Candidate | Minimum WNG (dB) | Maximum Complex Target Error $\varepsilon_H$ | Equal-Bin Mean NMSE | Acoustic Verdict |
|---|---:|---:|---:|---|
| DS | 4.771 | 0.01564 | 0.84468 | Pass |
| MVDR, $\alpha_{\mathrm{dl}}=0$ | −13.660 | 0.24141 | 0.11553 | Fail |
| MVDR, $\alpha_{\mathrm{dl}}=0.1$ | −3.955 | 0.21014 | 0.19056 | Fail |
| MVDR, $\alpha_{\mathrm{dl}}=1$ | 2.874 | 0.12971 | 0.50137 | Fail |

Why does $\alpha_{\mathrm{dl}} = 1$ MVDR pass at $1\ \mathrm{kHz}$ ($\varepsilon_H = 0.0285$) yet fail dramatically at $3398\ \mathrm{Hz}$ ($\varepsilon_H = 0.12971 > 0.03$)? Physically, electrical spacing $d/\lambda$ scales linearly with frequency: the inter-element phase mismatch from a $5^\circ$ offset, $\Delta\phi(f) = \frac{2\pi f d}{c}\sin 5^\circ$, grows from $0.064\ \mathrm{rad}$ at $1\ \mathrm{kHz}$ ($d/\lambda \approx 0.117$) to $0.217\ \mathrm{rad}$ at $3398\ \mathrm{Hz}$ ($d/\lambda \approx 0.396$), narrowing the mainlobe by roughly $3.4\times$ and pushing the $5^\circ$ target onto the steep skirt of the $20^\circ$ adaptive null.

Compound this with spectral smoothing and ripple introduced by truncating ideal 4096-point frequency weights into a 129-tap Hamming-windowed causal FIR, and $\alpha_{\mathrm{dl}} = 1$ breaks the $0.03$ fidelity cap near the upper band edge—leaving only DS eligible for the next stage under these limits.

Applying a simultaneous digital impulse to all three inputs places every beamformer's output peak at sample 64 ($4\ \mathrm{ms}$). Auditing the $150\ \mathrm{ms}$ device ceiling still requires common-clock hardware measurements covering capture, buffering, and playback (see [Chapter 10, §10.1](10_engineering-practice.md#sec-10-1)):

```bash
.venv/bin/python -m codes.chapters.ch11.examples.wideband_selection
```

<a id="e11-21"></a>

#### E11-21: Automotive Multi-Zone Bus Synchronization, Headrest Beamforming, and Double-Talk Protection

In the cabin horizontal plane, set the origin at the center console with $+x$ pointing right toward the front passenger and $+y$ pointing forward toward the windshield (so the driver sits on the left at $x<0$ and headrests sit behind the mouths at $y<0$). The driver's mouth sits at $\vec s_{\mathrm{D}}=(-0.35,0)\ \mathrm{m}$ and the front passenger's mouth sits at $\vec s_{\mathrm{P}}=(+0.35,0)\ \mathrm{m}$; operating frequency is $f=1000\ \mathrm{Hz}$ at sound speed $c=343\ \mathrm{m/s}$ with nominal close-talk reference distance $r_{\mathrm{nom}}=0.20\ \mathrm{m}$.

Both talkers emit equal power ($P_{\mathrm{D}}=P_{\mathrm{P}}=1$) against independent sensor self-noise $\sigma_e^2=10^{-3}$ per channel. The spherical-wave transfer coefficient is $h_m=(r_{\mathrm{nom}}/r_m)e^{-\mathrm{j}2\pi fr_m/c}$, with weights solved from Chapter 3's near-field steering vector $\vec a(\vec s)$ normalized to local Mic 0.

Project specifications impose four hard pass/fail constraints on Driver Zone 1: (1) cross-node bus clock-drift phase skew after $60\ \mathrm{s}$ of continuous operation at $4\ \mathrm{kHz}$ shall not exceed $5^\circ$; (2) zone isolation $\mathrm{LCR}_{1,2}\ge 25.0\ \mathrm{dB}$; (3) White Noise Gain $\mathrm{WNG}_{\mathrm{dB}}\ge -3.0\ \mathrm{dB}$; and (4) driver target speech self-cancellation loss during double-talk shall not exceed $1.0\ \mathrm{dB}$. Screen bus clocking options first, then compare five spatial array architectures to finalize selection (source implementation in the [automotive selection core](../codes/chapters/ch11/core/automotive_selection.py)).

**Key Answer Points**:

**Step 1: Cross-node bus clock hard-boundary screen.** Bounding phase skew within $5^\circ$ at $4\ \mathrm{kHz}$ requires physical timing skew $|\Delta t|\le 1/288\,000\ \mathrm{s} = 5/(360\times 4000) \approx 3.472222\ \mu\mathrm{s}$.

Over an uncompensated asynchronous cross-ECU or Bluetooth link ($\varepsilon=50\ \mathrm{ppm}$), $60\ \mathrm{s}$ exact same-index skew $60\varepsilon/(1+\varepsilon)$ reaches **$2999.850007\ \mu\mathrm{s}$** ($4319.784^\circ$ phase rotation), an immediate **fail**; a single-master phase-locked **A²B synchronous audio bus** ($\varepsilon=0\ \mathrm{ppm}$) maintains zero relative drift and **passes**.

**Step 2: Physical bottlenecks of single-zone geometry and narrow-aperture headrest nulling.** On the A²B bus, evaluate three purely local two-microphone delay-and-sum beamformer (DSB) and LCMV candidates (each candidate's WNG is defined relative to its own reference Mic 0):

- **Candidate 1 (Overhead console center 2-mic DSB)**: Sensors at $(-0.03,0.40)$ and $(0.03,0.40)\ \mathrm{m}$ sit at distances $[\sqrt{0.2624},\sqrt{0.3044}]\ \mathrm{m} \approx [0.512250,0.551725]\ \mathrm{m}$ from the driver. Relative amplitude squared $|a_1|^2 = 0.2624/0.3044 = 656/761$ yields $\|\vec a_{\mathrm{D}}\|_2^2 = 1 + 656/761 = 1417/761\approx 1.862024$, $\|\vec w\|_2^2=761/1417\approx 0.537050$, and $\mathrm{WNG}=+2.699852\ \mathrm{dB}$ relative to overhead Mic 0 (whose $0.51\ \mathrm{m}$ distance puts its signal $8.17\ \mathrm{dB}$ weaker than the headrest); driver output power $|h_0|^2 = 0.20^2/0.2624 = 25/164\approx 0.152439$ vs. passenger leakage $0.085220$ yields $\mathrm{LCR}_{1,2} =$ **$2.525559\ \mathrm{dB}$** ($\ll 25\ \mathrm{dB}$), **fail**.
- **Candidate 2a (Driver headrest 2-mic DSB)**: Sensors at $(-0.35,-0.20)$ and $(-0.35,-0.24)\ \mathrm{m}$ ($4\ \mathrm{cm}$ spacing) sit at $[0.20,0.24]\ \mathrm{m}$ from the driver and $[\sqrt{0.53},0.74]\ \mathrm{m} \approx [0.728011,0.74]\ \mathrm{m}$ from the passenger. Amplitude ratio $0.20/0.24 = 5/6$ gives $\|\vec a_{\mathrm{D}}\|_2^2 = 1 + (5/6)^2 = 61/36$, $\|\vec w\|_2^2=36/61\approx 0.590164$, and $\mathrm{WNG}=10\log_{10}(61/36)\approx$ **$+2.290273\ \mathrm{dB}$**. Driver output power is $1.000000$ vs. passenger crosstalk $|y_{\mathrm{P,pri}}|\approx 0.285489$ (power $0.081504$), yielding $\mathrm{LCR}_{1,2}=$ **$10.888202\ \mathrm{dB}$** ($< 25\ \mathrm{dB}$), **fail**.
- **Candidate 2b (Driver headrest 2-mic null-steering LCMV)**: Constraining $\mathbf C=[\vec a_{\mathrm{D}},\vec a_{\mathrm{P}}]$ places a null toward the passenger; even when cabin scattering increases the transfer coefficient from the passenger to the second driver-headrest microphone by $5\%$ ($h_{\mathrm{P},1}\to 1.05\,h_{\mathrm{P},1}$), crosstalk power drops to $7.810873\times 10^{-4}$ for $\mathrm{LCR}_{1,2}=$ **$31.073004\ \mathrm{dB}$** ($\ge 25\ \mathrm{dB}$). Yet separating two same-side near-field sources across a $4\ \mathrm{cm}$ aperture explodes $\|\vec w\|_2^2\approx 8.416997$, plunging WNG to **$-9.251572\ \mathrm{dB}$** ($< -3.0\ \mathrm{dB}$), **fail**.

**Step 3: A²B cross-zone reference cancellation and double-talk protection.** After compensating fixed node delays, tap Passenger Headrest Mic 0 at $(+0.35,-0.20)\ \mathrm{m}$ over A²B as cross-zone reference $x_{\mathrm{ref}}$, where $|h_{\mathrm{P,ref}}|=1.0$ to the passenger and reverse driver leakage is $|h_{\mathrm{D,ref}}|=\sqrt{4/53}\approx 0.274721$. Form $y_1=y_{\mathrm{DSB},1}-g_{12}x_{\mathrm{ref}}$:

- **Candidate 2c (Unprotected online adaptive cancellation)**: Updating scalar Wiener weight $g_{12}$ without double-talk freeze subtracts reverse driver leakage during equal-power double-talk, dropping isolation to **$11.240916\ \mathrm{dB}$** with **$1.312311\ \mathrm{dB}$** of driver self-cancellation loss ($> 1.0\ \mathrm{dB}$; during driver single-talk $P_{\mathrm{P}}=0$, it attenuates the driver's voice by **$37.670015\ \mathrm{dB}$**), **fail**.
- **Candidate 2d (Calibrated cross-zone cancellation with zone power-ratio freeze)**: Locking $g_{12,\mathrm{cal}} = 0.95\,y_{\mathrm{P,pri}}/h_{\mathrm{P,ref}}$ ($|g_{12,\mathrm{cal}}|\approx 0.271215$, reserving $5\%$ scattering margin) during passenger single-talk and freezing when driver-to-passenger power ratio exceeds threshold gives 3-channel $\|\vec w\|_2^2 = 36/61+|g_{12,\mathrm{cal}}|^2\approx 0.663721$. Because reverse leakage changes net driver output power to $P_{D,\mathrm{out}} \approx 0.861713 \ne 1$ (invalidating $-10\log_{10}\|\vec w\|_2^2 \approx +1.7801\ \mathrm{dB}$), compute generalized WNG:

$$\mathrm{WNG}_{\mathrm{dB}} = 10\log_{10}\!\left(\frac{P_{D,\mathrm{out}}}{\|\vec w\|_2^2}\right) = 10\log_{10}\!\left(\frac{0.861713}{0.663721}\right) \approx +1.1338\ \mathrm{dB}.$$

Residual passenger crosstalk drops to $2.037604\times 10^{-4}$; all five candidates compare as follows:

| Cabin Array Candidate | $\mathrm{LCR}_{1,2}$ (dB) | WNG (dB) | Double-Talk Target Loss (dB) | Verdict |
|---|---:|---:|---:|---|
| Overhead center 2-mic DSB | 2.5256 | +2.6999 | 0.0000 | Fail |
| Driver headrest 2-mic DSB | 10.8882 | +2.2903 | 0.0000 | Fail |
| Driver headrest 2-mic LCMV | 31.0730 | −9.2516 | 0.0000 | Fail |
| Cross-zone cancel (no double-talk freeze) | 11.2409 | −0.6385 | 1.3123 | Fail |
| Cross-zone cancel (power-ratio freeze) | 36.2624 | +1.1338 | 0.6464 | Pass |

The bottom row achieves **$36.262429\ \mathrm{dB}$** isolation, **$+1.133769\ \mathrm{dB}$** WNG, and **$0.646372\ \mathrm{dB}$** double-talk target loss (bounded even under worst-case anti-phase scattering at $0.672551\ \mathrm{dB}\le 1.0\ \mathrm{dB}$)—the sole architecture passing all four hard gates.

<a id="e11-22"></a>

#### E11-22: Automotive ICC Reinforcement Delay, Howling Stability Margin, and Product Budgets

In a three-row cabin In-Car Communication (ICC) design, the acoustic path delays and amplitude parameters are specified upfront as follows: direct front-talker-to-rear-ear air delay $t_{\mathrm{dir}}=5.0\ \mathrm{ms}$, rear ceiling loudspeaker-to-ear delay $t_{\mathrm{spk\to ear}}=1.0\ \mathrm{ms}$, nominal front mouth-to-mic air delay $t_{\mathrm{mouth\to mic}}=1.0\ \mathrm{ms}$, and rear loudspeaker-to-front-mic cabin return delay $t_{\mathrm{spk\to mic}}=5.0\ \mathrm{ms}$; reinforced-to-direct pressure ratio at the ear $g=0.8$, core speech band $[300,3400]\ \mathrm{Hz}$, and broadband acoustic return magnitude ceiling $20\log_{10}|\beta_{\mathrm{fb}}|=-18.0\ \mathrm{dB}$.

Let short time-domain FIR Pipeline A and lookahead neural Pipeline B have combined front-end latencies $t_{\mathrm{DSP,A}}=12.0\ \mathrm{ms}$ and $t_{\mathrm{DSP,B}}=26.0\ \mathrm{ms}$ (each already includes $t_{\mathrm{mouth\to mic}}$ plus analog-to-digital / digital-to-analog converter ADC/DAC and amplifier delay, so pure electronic loop latency is $t_{\mathrm{elec}} = t_{\mathrm{DSP}} - t_{\mathrm{mouth\to mic}}$). Using ITU-T P.1150 ($\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$) and §11.4 Eq. (11-2):

1. Compare exact comb-notch counts and peak-to-valley ripple across $[300,3400]\ \mathrm{Hz}$ for Pipelines A and B;
2. Compute Pipeline A's closed-loop feedback delay $\tau_{\mathrm{loop}}$ and derive the maximum safe electronic reinforcement gain guaranteeing $\mathrm{GM}_{\min}=6.0\ \mathrm{dB}$ howling margin;
3. Screen constructed `3QUEST` and $\mathrm{TCL}_w$ intervals for an enterprise conference speakerphone against teaching product budgets via Eq. (11-3) (including its lower-bound mirror $\mathcal{V}_{\ge}$).

**Key Answer Points**:

**Step 1: Excess reinforcement delay and exact comb-notch counts in $[300,3400]\ \mathrm{Hz}$.** Total reinforced arrival is $t_{\mathrm{arr}} = t_{\mathrm{DSP}}+t_{\mathrm{spk\to ear}}$ and net excess delay is $\Delta_{\mathrm{Rx}}=t_{\mathrm{arr}}-t_{\mathrm{dir}}$, with destructive notches at $f_m=(2m+1)/(2\Delta_{\mathrm{Rx}})$ by Eq. (11-2):

- **Pipeline A (Short FIR, $t_{\mathrm{DSP,A}}=12.0\ \mathrm{ms}$)**: Total arrival $t_{\mathrm{arr}}=13.0\ \mathrm{ms}$ gives excess delay $\Delta_{\mathrm{Rx,A}}=13.0-5.0=$ **$8.0\ \mathrm{ms}$** ($<15\ \mathrm{ms}$, **passes** P.1150). Notch spacing is $\Delta f_{\mathrm{A}}=1/0.008 =$ **$125.0\ \mathrm{Hz}$** with $f_m=62.5(2m+1)\ \mathrm{Hz}$; solving $300\le 62.5(2m+1)\le 3400$ gives $4.8\le 2m+1\le 54.4$, i.e., $m\in\{2,3,\dots,26\}$—exactly **25 notches** in band ($312.5\ \mathrm{Hz}$ to $3312.5\ \mathrm{Hz}$).
- **Pipeline B (Lookahead neural enhancer, $t_{\mathrm{DSP,B}}=26.0\ \mathrm{ms}$)**: Total arrival $t_{\mathrm{arr}}=27.0\ \mathrm{ms}$ gives excess delay $\Delta_{\mathrm{Rx,B}}=$ **$22.0\ \mathrm{ms}$** ($\ge 15\ \mathrm{ms}$, **fails** P.1150). Notch spacing shrinks to $\Delta f_{\mathrm{B}}=500/11 \approx$ **$45.454545\ \mathrm{Hz}$**; solving $300\le \frac{250}{11}(2m+1)\le 3400$ gives $13.2\le 2m+1\le 149.6$, i.e., $m\in\{7,8,\dots,74\}$—**68 notches** across the speech band ($340.909\ \mathrm{Hz}$ to $3386.364\ \mathrm{Hz}$, $2.72\times$ denser than Pipeline A).
- **Two-path peak-to-valley ripple**: At $g=0.8$, constructive peak power gain $(1+0.8)^2=3.24$ over destructive valley $(1-0.8)^2=0.04$ spans $20\log_{10}(1.8/0.2)=20\log_{10}9 =$ **$19.084850\ \mathrm{dB}$**.

**Step 2: Closed-loop howling margin and reinforcement gain ceiling.** Let $G_{\mathrm{ICC,dB}}$ denote front-mic-to-rear-speaker wideband electronic gain. Distinguish forward reinforced arrival ($t_{\mathrm{arr}}=13.0\ \mathrm{ms}$) from closed feedback loop delay $\tau_{\mathrm{loop}} = t_{\mathrm{elec}} + t_{\mathrm{spk\to mic}}$: subtracting $t_{\mathrm{mouth\to mic}}=1.0\ \mathrm{ms}$ from $t_{\mathrm{DSP,A}}=12.0\ \mathrm{ms}$ yields electronic delay $t_{\mathrm{elec}}=11.0\ \mathrm{ms}$, and adding cabin return propagation $t_{\mathrm{spk\to mic}}=5.0\ \mathrm{ms}$ gives $\tau_{\mathrm{loop}}=16.0\ \mathrm{ms}$.

Under a pure-delay approximation, loop phase wraps every $1/0.016 = 62.5\ \mathrm{Hz}$, giving in-phase frequencies $f_k = 62.5k$ for integers $k\in\{5,\dots,54\}$ across $[300,3400]\ \mathrm{Hz}$ ($54 - 5 + 1 = 50$ points). For stable electronics and acoustic return, keeping the broadband open-loop magnitude bound $\mathrm{LG}_{\mathrm{dB}}$ strictly below $0\ \mathrm{dB}$ guarantees stability:

$$
\begin{aligned}
\mathrm{LG}_{\mathrm{dB}}
&= G_{\mathrm{ICC,dB}} + 20\log_{10}|\beta_{\mathrm{fb}}|
  < 0\ \mathrm{dB}, \\
G_{\mathrm{ICC,dB}}
&\le -20\log_{10}|\beta_{\mathrm{fb}}| - \mathrm{GM}_{\min}.
\end{aligned}\tag{11-25}
$$

Substituting $20\log_{10}|\beta_{\mathrm{fb}}|=-18.0\ \mathrm{dB}$ and $\mathrm{GM}_{\min}=6.0\ \mathrm{dB}$ into Eq. (11-25) caps safe reinforcement gain at $G_{\mathrm{ICC,\max}}=18.0-6.0 =$ **$12.0\ \mathrm{dB}$** (linear scale $10^{12/20} \approx$ **$3.981072$**).

With a specified minimum margin of zero, the first line of Eq. (11-25) still requires the open-loop magnitude to remain strictly below $0\ \mathrm{dB}$, so the reinforcement gain must be below $18.0\ \mathrm{dB}$. Under the original $6.0\ \mathrm{dB}$ requirement, raising gain to $15.0\ \mathrm{dB}$ leaves only $3.0\ \mathrm{dB}$ margin; at $18.0\ \mathrm{dB}$ the open-loop bound hits $0\ \mathrm{dB}$, requiring full magnitude–phase and closed-loop pole checks.

**Step 3: Constructed product-budget comparison.** This exercise sets illustrative teaching limits (not Microsoft Teams v5 certification clauses): `3QUEST` `S/N/G` each $\ge 3.8$ and nominal/max-volume $\mathrm{TCL}_w \ge 55/46\ \mathrm{dB}$ (checked via lower-bound mirror $\mathcal{V}_{\ge}$ of Eq. (11-3)), plus uplink DSP latency $\le 40\ \mathrm{ms}$ (checked via $\mathcal{V}_{\le}$). Given `S/N/G` $= 4.1/4.3/4.0$, nominal $\mathrm{TCL}_w = 58\ \mathrm{dB}$, max-volume $\mathrm{TCL}_w \in [44.5, 47.0]\ \mathrm{dB}$, and DSP $\in [28, 32]\ \mathrm{ms}$, the other five checks pass while the maximum-volume $\mathrm{TCL}_w$ interval straddles $46\ \mathrm{dB}$; the verdict is **undetermined** (insufficient evidence), and no sign-off is granted.

<a name="sec-11-7"></a>

### 11.7 Further Reading

If your task shifts from extracting speech to localizing and quantifying acoustic radiation across machinery, wind-tunnel models, or vehicle bodies, proceed to [Extended Topic I: Acoustic Imaging](12_acoustic-imaging.md) covering power maps, deconvolution inversion, absolute SPL calibration, and band-integrated quantities.

If your system networks physically separated microphone nodes over wireless links for collaborative enhancement, proceed to [Extended Topic II: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md), verifying Chapter 5 reference channels and Chapter 10 SRO synchronization first (use a centralized pipeline whenever all sensors share one synchronous bus).

If your product moves into Ambisonics, Extended Reality (XR) headsets, smart glasses, hearing aids, or TWS earbuds, proceed to [Extended Topic III: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md), covering First-Order Ambisonics (FOA), DirAC, 3D head-tracked rotation, BSM/MagLS, interaural coherence, cross-modal wind-robust fusion, and active Hear-Through comb filtering.

If the scene involves multiple talkers, co-directional competing speech, or heavy overlap requiring voiceprint, distance, diarization, or lip-motion cues, proceed to [Extended Topic IV: Conditional Target Extraction, Multi-Channel Diarization, and Far-Field Multimodal Front Ends](15_target-extraction-diarization.md), covering Feature-wise Linear Modulation (FiLM), near-field distance bubbles, Diarization Error Rate (DER) overlap lower bounds, TS-VAD + GSS loops, and cascaded vs. end-to-end SOT/DiCoW meeting architectures.

To review individual block derivations, consult Chapters 4–9 alongside [Chapter 10](10_engineering-practice.md) for device budgets and integration; mathematical foundations appear in [Chapter 0](00_math-foundations.md), unified notation in [Appendix A](16_appendix-symbols-math.md), and reading paths, exercise index, and troubleshooting checklists in [Appendix B](17_appendix-guide.md).

---

> 📄 Page Info: 7 Figures | [Back to Overview](00_overview.md)
