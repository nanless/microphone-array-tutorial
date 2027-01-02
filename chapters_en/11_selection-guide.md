🌐 [简体中文](../chapters/11_selection-guide.md) ｜ **English**

> **Chapter 11 · Capstone System Selection and Acceptance Guide** | [Overview](00_overview.md) | Previous: [Chapter 10](10_engineering-practice.md) | Next: [Chapter 12](12_acoustic-imaging.md)

---

## 11. Capstone Guide to Full-Scenario Array Selection and Acceptance

> **Chapter Navigation**
>
> - **Skip-to-Delta**: **Beginners** should follow the running **Conference Bar #1** project straight through Track 1 (`§11.1→§11.4`, `§11.5.1–§11.5.2`, and `§11.5.7–§11.5.9`), auditioning the [G09 / G14 / G15 Real-Audio Clinic](#clinic-ch11-v3) along the way while skipping `[★★ Advanced]` `§11.5.3–§11.5.6` on a first pass. **System architects and product leads** can jump straight to [§11.2](#sec-11-2) (Figure 220 cascade law and bookwide capstone decision tree), [§11.4](#sec-11-4) (nine industrial five-part blueprints, cross-terminal matrix, and G09/G14/G15 field audio), and [§11.5](#sec-11-5) (8-speaker `TS 103 224`, P.835/MUSHRA blind listening, and four-tier OTA gates).
> - **Three time budgets**: Skim **60 min** (six intake questions, capstone decision tree, nine-terminal matrix, and G09/G14/G15 listening) | Deep read **3.5 h** (all nine five-part industrial blueprints, statistical bounds, and Pareto/Chebyshev trade-offs) | Hands-on **5.5 h** (pair `pipeline-lab.html`, `toy11`/`toy13`/`toy17`, `chapter11_experiments`, and all 22 exercises).
> - **Cross-chapter handoff**: Integrating all physical models, algorithms, real-time budgets, and evaluation standards from [Chapters 1–10](10_engineering-practice.md), this chapter consolidates the core curriculum into nine falsifiable industrial system blueprints, statistical gating, and joint objective-subjective sign-off while aligning architecturally with the upcoming [Special Topics I–IV (Chapters 12–15)](12_acoustic-imaging.md) on acoustic imaging, distributed wireless arrays, spatial wearables, and conditioned target extraction. Following Volume 2 in chapter order establishes the system-level specification before diving into Chapters 12–15 on demand, or you may revisit this chapter as a capstone after completing those special topics.

**A 30-second field failure: why did the strongest denoiser erase the wake word?** One consumer audio team placed a single-channel neural denoiser ahead of a four-mic linear Acoustic Echo Canceller (AEC) and beamformer. In a quiet room, the audio sounded studio-clean and non-intrusive quality scores soared. On real hardware playing music, most near-end wake words vanished. Time-varying nonlinear masking distorted each channel's amplitude and phase frame by frame. That broke the linear echo convolution model, scrambled inter-microphone phase cues, and caused both AEC divergence and target self-cancellation.

Identical microphone hardware faces very different acoustic boundaries and latency limits across smart speakers, conference bars, smartphones, and vehicle cabins. To keep every decision concrete, this chapter follows one end-to-end running project: **Conference Bar #1**. We trace it from six project questions, cascade order, geometry sizing, and form-factor screening through objective and human blind-listening sign-off.

> **Two-Track Reading Guide**:
>
> - **Track 1 · Core Architecture and Acceptance Spine (First Pass)**: Read `§11.1` → `§11.2` → `§11.3` → `§11.4` → `§11.5.1–§11.5.2` → `§11.5.7–§11.5.9`. This path covers the six intake questions, cascade order law, capstone decision tree, nine industrial five-part blueprints, G09/G14/G15 real-audio clinic, and joint objective-subjective acceptance.
> - **Track 2 · `[★★ Advanced]` (Optional on First Pass)**: Read `§11.5.3–§11.5.6` when drafting formal statistical release gates. These sections prove binomial/Wilson upper bounds, Pareto and Chebyshev trade-offs, and worst-case risk under unknown deployment mixtures.

The table below locks this chapter's core acronyms and `N1–N10` notation conventions (see [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1) for the master symbol charter):

| Symbol / Acronym | Physical Meaning and Chapter Scope |
|---|---|
| DOA | Direction of Arrival: incoming source angle relative to the array coordinate frame |
| AEC / RES | Acoustic Echo Cancellation / Residual Echo Suppression: linear loudspeaker-echo removal followed by nonlinear residual suppression |
| WPE / NS / VAD | Weighted Prediction Error dereverberation / Noise Suppression / Voice Activity Detection |
| $\mathrm{RTF}_{\mathrm{cpu}}$ vs. $\vec h_{\mathrm{rtf}}$ | Real-Time Factor $\mathrm{RTF}_{\mathrm{cpu}}$ (processing time divided by hop duration $H/f_s$) vs. Relative Transfer Function vector $\vec h_{\mathrm{rtf}}$ |
| $\rho_{\mathrm{sro}}$ (SRO) | Sampling Rate Offset $(f_d-f_s)/f_s$ (typically in ppm), kept distinct from absolute diagonal loading $\varepsilon$ and relative loading $\alpha_{\mathrm{dl}}$ |
| CSS / TSE | Continuous Speech Separation (chunked separation with cross-chunk stitching) / Target Speaker Extraction (single-target extraction via voiceprint, lip motion, or spatial cues) |
| ASR / WER / KWS | Automatic Speech Recognition / Word Error Rate / Keyword Spotting |
| NMSE / SNR / ICC | Normalized Mean Square Error / Signal-to-Noise Ratio / In-Car Communication |
| OA / MSC / CSM | Observation Addition fidelity floor / Magnitude-Squared Coherence (for blind dead-mic screening) / Cross-Spectral Matrix (acoustic imaging core) |
| VPU / NFMI | Bone-conduction Voice Pickup Unit (accelerometer) / Near-Field Magnetic Induction (low-power cross-head binaural hearing-aid link) |

<a name="sec-11-1"></a>

### 11.1 Answer Six Questions First

Before sketching a block diagram, write quantitative answers to six questions into the project specification. Each clear answer immediately eliminates physically mismatched geometries and unnecessary front-end blocks:

1. **What output must the system deliver?** Does the downstream consumer need a single bearing, continuous trajectories, one enhanced audio stream, separate multi-talker streams, one target-extracted stream, or speaker-attributed transcripts? Fixed lectern pickup needs no live DOA search. Driving a direction LED ring needs no beamformer or denoiser.
2. **What are the pickup coverage region and source distance?** A linear array senses only axial projection delays, leaving cone-of-confusion ambiguity in 3D space. Wall mounting turns a room wall into a baffle that eliminates rear-half-space ambiguity. Full $360^\circ$ horizontal coverage favors a circular array. Tabletop or ceiling planar arrays use rigid boundaries to remove top-bottom mirroring, while full elevation sensing requires 3D or spherical geometry.
3. **What angular resolution and upper operating frequency are required?** Total aperture controls mainlobe width and low-frequency resolution. Adjacent element spacing sets the spatial aliasing ceiling. Wider aperture sharpens low frequencies, while tighter spacing raises the high-frequency limit. When channel counts are tight, dual subarrays or non-uniform layouts balance both band edges.
4. **Which physical interferences actually exist on site?** Enable AEC only when local loudspeaker playback couples into the microphones. Pay the latency of WPE only when late reverberation measurably hurts the target task. Evaluate multi-stream separation only when overlapping talkers must all be preserved. Analytic Wiener filtering often suppresses stationary HVAC noise cleanly, whereas nonstationary transients require checking neural NS generalization and speech fidelity.
5. **Do sources move, and does the active talker count change?** One slow-moving talker needs only first-order smoothing or a single-target Kalman filter. Crossing trajectories, short pauses, and occlusions motivate gated multi-target tracking (Chapter 9). Random Finite Set (PHD/LMB) trackers do not win automatically just because multiple people speak; weigh miss rates, identity continuity, and compute together.
6. **Where are the hard hardware, production-cost, and privacy boundaries?** Specify sample rate, channel count, clock topology, measured on-target $\mathrm{RTF}_{\mathrm{cpu}}$, peak memory, system power, critical-path latency, and mandatory certifications. Separate BOM cost, factory acoustic calibration, and test-fixture amortization in production budgets. Document informed consent and deletion workflows whenever voiceprints or cloud audio are stored (see [Chapter 10 §10.6](10_engineering-practice.md#sec-10-6)).

**Running Case Intake: Conference Bar #1 Requirements Card.** This table sets the quantitative baseline for **Conference Bar #1**, an all-in-one video bar mounted beneath a medium conference-room display. Every architectural step below links back to this card:

| Intake Question | Conference Bar #1 Quantitative Spec | Immediately Eliminated Options |
|---|---|---|
| 1. Delivered output | One $48\ \mathrm{kHz}$ uplink voice stream plus live talker azimuth for camera steering; no multi-track split | Drops multi-stream CSS stitching complexity and multi-fold compute |
| 2. Coverage & distance | Wall-mounted below display; front $180^\circ$ half-space at $1$–$5\ \mathrm{m}$ pickup range | Horizontal linear array suffices; no 3D spherical array needed |
| 3. Resolution & band | $500\ \mathrm{Hz}$–$7\ \mathrm{kHz}$ wideband voice; $\le 25^\circ$ horizontal resolution at $1\ \mathrm{kHz}$ | Drives a $36\ \mathrm{cm}$ wide aperture plus tight-spacing or dual-subarray layout |
| 4. Physical interference | Loud dual local loudspeakers, glass-wall $T_{60}\approx 0.7\ \mathrm{s}$, and steady projector fan noise | Requires multichannel linear AEC, ablated WPE check, and light post-NS |
| 5. Motion & count | 2–8 turn-taking talkers, occasional whiteboard walks, and brief double-talk interruptions | Single/dual-target Kalman smoothing suffices; no high-order RFS needed |
| 6. Hardware & certs | $15\ \mathrm{W}$ thermal envelope, uplink DSP $\le 35\ \mathrm{ms}$, enterprise room echo and noise certification | Eliminates high-lookahead noncausal separators and asynchronous split audio interfaces |

<a name="sec-11-2"></a>

### 11.2 Cascade Order Law and Condition-Based Module Selection

#### The Classic Cascade Order Law and Three Miswiring Disasters

Picking good individual blocks is not enough. **Wiring modules in the right order often matters more than squeezing an extra 2 dB from any single algorithm.** Every microphone-array speech front-end obeys one golden boundary: **complete the strictly linear, phase-preserving multichannel stages first, and apply single-channel nonlinear processing only at the very end.**

![Figure 220: Front-end cascade order law (Sync -> AEC -> WPE -> BF -> NS) and three miswiring disasters](../figures_en/fig220_cascade_order_disaster.png)

*Figure 220: (a) Five-stage cascade law for classic microphone-array front-ends: Stages 01–04 form the linear, phase-preserving multichannel zone, and Stage 05 provides single-channel nonlinear cleanup. (b) Three recurring field disasters caused by reversing module order.*

Walking left to right across Figure 220(a), physics locks every stage in place:

1. **Stage 01 · Sync / ASRC (Eliminate Clock Drift)**: Every multichannel block (linear AEC, WPE, DOA, beamforming) assumes constant inter-channel time delays. Whenever channels span independent crystal domains with offset $\rho_{\mathrm{sro}}$, align the time base first via a shared hardware master clock or Asynchronous Sample Rate Conversion (ASRC).
2. **Stage 02 · Multichannel Linear AEC (Strip Reference Echo First)**: Local loudspeaker echo often exceeds far-field speech by $10$–$20\ \mathrm{dB}$. Because the enclosure is rigid, each loudspeaker-to-microphone path is nearly linear and time-invariant. Running linear AEC independently per mic removes the bulk of the echo cleanly without corrupting inter-microphone phase.
3. **Stage 03 · Multichannel WPE (Trim Late Reverberation Tail)**: WPE is a linear multichannel prediction filter that preserves direct speech and useful early reflections while suppressing diffuse late tails. Placing it after linear AEC and before DOA/beamforming keeps loudspeaker echo out of the dereverberation covariance while restoring low-rank spatial structure for downstream beamformers.
4. **Stage 04 · DOA / Beamforming (Spatial Selection)**: With strong echo and late tails removed, estimate source bearings and apply linear spatial filtering (DSB, MVDR, or mask-guided beamforming). This collapses the multichannel stream cleanly into one target stream (or multiple streams when required).
5. **Stage 05 · RES / Neural NS (Single-Channel Nonlinear Cleanup)**: Residual Echo Suppression (RES), nonlinear spectral masks, neural denoisers, and Comfort Noise Generation (CNG) apply rapidly varying nonlinear gains. Keep them strictly after the linear multichannel zone to clean up loudspeaker nonlinear distortion and remaining nonstationary noise.

Figure 220(b) illustrates the three field failures triggered when teams violate this order:

- **Disaster A (NS Before AEC / BF)**: This caused our opening wake-word failure. Single-channel neural NS multiplies each channel by a time-varying nonlinear mask. That breaks linear echo convolution so AEC diverges, and destroys inter-mic phase differences so beamformer nulls collapse.
- **Disaster B (Beamformer Before Single-Channel AEC)**: Replacing $M$ AECs with one post-beamformer AEC looks attractive on paper, yet fails in dynamic rooms. Whenever a talker turns or walks, adaptive weights $\vec w(t)$ shift in real time. The effective echo path $h_{\mathrm{eff}}(t)=\vec w^H(t)\vec h$ jumps abruptly, forcing repeated AEC reconvergence and echo bursts. Post-beamformer AEC is viable only as a low-compute baseline when beam weights stay completely frozen.
- **Disaster C (Missing Sync Before AEC / BF)**: With $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}$ drift between asynchronous domains, a $4\ \mathrm{kHz}$ tone accumulates a $180^\circ$ half-wavelength inversion in just $1.25\ \mathrm{s}$ ($100\times 10^{-6}\times 4000\times 1.25 = 0.5$ cycles). Adaptive filters cannot chase continuously sliding phase, causing periodic cancellation and high-frequency drop-out.

> **Conference Bar #1 Decision (Step 1)**: Lock the five-stage Figure 220 cascade. Use board-level unified TDM clocking → 8-channel parallel linear PBFDAF-AEC → bypassable MIMO-WPE under ablation → wideband tracking MVDR beamformer → single-channel light RES, NS, and CNG.

#### Three Physical Checks and Four Hardware Starting Points

Once cascade order is locked, use the three physical checks in Figure 108 to decide which optional stages belong in the pipeline. Then match the hardware starting point at the bottom of the figure to your form factor.

![Figure 108: Condition-based module selection and four hardware starting points](../figures_en/fig108_architecture_decision_tree.png)

*Figure 108: Fix coverage, power, and latency budgets first, then check local playback echo, late reverberation, and overlapping talkers independently (combinations stack). The four device families at the bottom anchor hardware starting points and design floors.*

Each check maps to a falsifiable ablation test:

- **Check 1 · Local Playback Echo**: When full-duplex playback leaks into the microphones, start with linear AEC fed by a synchronized digital playback reference. Add post-stage nonlinear RES only if residual echo still fails limits, and inspect double-talk near-end distortion separately. Skip AEC entirely if no local playback exists.
- **Check 2 · Late Reverberation**: Never enable WPE by default. Compare WPE bypassed versus enabled on identical inputs using the end-task metric (WER for ASR, intelligibility for calls), while logging speech distortion and added latency.
- **Check 3 · Overlapping Talkers**: Add CSS only when speech overlap actually breaks the task and downstream consumers require separate streams (use GSS when activity boundaries exist, or TSE when target cues exist). If downstream accepts only one talker stream, benchmark single-stream beam selection or mask-guided beamforming first.

The table below summarizes analytic starting baselines, upgrade triggers, and paired risks across eight front-end design decisions:

| Decision Area | Analytic Starting Baseline | When to Upgrade | Paired Risks to Monitor |
|---|---|---|---|
| Single-source DOA | GCC-PHAT or SRP-PHAT | Try MUSIC/ESPRIT for finer angular resolution with high SNR and sufficient snapshots; test neural DOA in heavy reverb | Geometric mirror ambiguity, reverberation false peaks, silence false alarms |
| Fixed-direction enhancement | Delay-and-Sum (DS) or fixed superdirective | Try MVDR or LCMV when interferer bearings move and noise covariance is estimable | Low-frequency WNG collapse, steering mismatch, mic gain/phase tolerances |
| Adaptive beamforming | Trace-relative loaded ($\alpha_{\mathrm{dl}}$) MVDR / LCMV | Try mask-guided beamforming when geometric steering or $\vec h_{\mathrm{rtf}}$ is hard to model | Rank-deficient covariance, over-loading back to DS, target leakage self-cancellation |
| Late reverberation | Bypassed (WPE off) passthrough | Run matched-input WPE ablation when long tails measurably degrade task metrics | Too-short prediction delay $\Delta$ eroding direct speech; inversion latency |
| Local echo | Synchronized digital reference + multichannel linear AEC | Add final-stage nonlinear RES if linear residuals remain high; check stereo decorrelation | Reference missing EQ/effects, block-delay jitter, double-talk clipping |
| Overlapping speech | Multi-beam selection when downstream takes one stream | Use CSS to preserve all overlapping talkers; use TSE to extract one conditioned talker ([Chapter 15](15_target-extraction-diarization.md)) | Max concurrent talkers, cross-chunk slot swaps, hallucinations, compute peaks |
| Trajectory smoothing | $\alpha$-$\beta$ filter or single-target Kalman | Upgrade to gated multi-target tracking under crossing walks, misses, and clutter | $\pm 180^\circ$ wrap jumps, asynchronous timestamps, track fragmentation and ID swaps |
| Residual noise | Wiener or MMSE spectral gain | Test light neural NS under highly nonstationary noise (keyboards, clatter) where analytic trackers lag | Weak consonant attenuation, out-of-domain drift, cleaner sound with worse WER |

Two rules govern every row above. First, **build a physically transparent minimal baseline to locate the true bottleneck before upgrading any stage.** Second, shared algorithm names do not imply transferable parameters: WPE prediction delay, MVDR loading $\alpha_{\mathrm{dl}}$, and AEC tail length must all be calibrated on the target hardware and room.

The final row warns that quieter audio can still harm target speech. Figure 42 demonstrates this mechanism using a reproducible Finite Impulse Response (FIR) low-pass pair. The target combines equal-amplitude $500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$ tones, while a $3500\ \mathrm{Hz}$ tone acts as interference. Both 3-tap and 9-tap moving-average FIR filters are normalized for unity gain at $500\ \mathrm{Hz}$ (full derivation and WAV checks in [E11-13](#e11-13)).

![Figure 42: Trade-off between noise attenuation and target preservation](../figures_en/fig42_selection_audio_tradeoff.png)

*Figure 42: 16-bit PCM read-back scores for 3-tap and 9-tap FIR filters on a 500/1500 Hz dual-tone target plus 3500 Hz interferer (aligned by 1-sample and 4-sample group delays). (a) Magnitude response at the three frequencies. (b) Noise suppression vs. target retention and aligned total NMSE.*

Figure 42 shows why deeper noise reduction does not guarantee lower total error. The 9-tap filter crushes the $3500\ \mathrm{Hz}$ interferer by $-34.2\ \mathrm{dB}$ (versus $-6.6\ \mathrm{dB}$ for 3 taps), yet cuts the $1500\ \mathrm{Hz}$ target harmonic by $-13.7\ \mathrm{dB}$ (leaving only $20.6\%$ amplitude). Its total NMSE worsens to $-5.0\ \mathrm{dB}$. Meanwhile, the 3-tap filter retains $89.9\%$ of the target harmonic and achieves a cleaner $-9.4\ \mathrm{dB}$ total NMSE.

<a id="sec-11-2-tree"></a>

#### Bookwide Capstone Selection Decision Tree and Module Quick Reference

The master decision tree below distills the six intake questions, the cascade order law, and terminal physical boundaries into one top-down screening flow. Walk through the branches during architecture review to lock the primary algorithm recipe and target terminal blueprint:

```text
[Intake: Coverage / Sample Rate / Latency Cap / Power / Interference]
                          |
                          v
   (1) Asynchronous cross-crystal capture? --Yes--> [Sync Bus or DWACD+ASRC]
            | No (Unified I2S/TDM/A2B/Dante)                |
            +-----------------------------------------------+
                          |
                          v
   (2) Non-speech ultrasonic or industrial acoustic imaging?
       |--Yes--> [64-128 Spiral + FPGA CSM(DR) + CLEAN-SC/SSB] --> Plan 7
       |--No (Voice interaction / calling / hearing / meeting)
                          |
                          v
   (3) End-to-end group delay cap <= 5-8 ms? (vent / open leakage)
       |--Yes--> [Short WOLA/AFC + BLCMV/BMWF-IC + WDRC] --------> Plan 6
       |         (Earbud bone+air voice -> EBEN/TRAMBA fusion) --> Plan 4
       |--No (Standard 15-40 ms real-time voice front-end)
                          |
                          v
   (4) Strong local loudspeaker echo coupling?
       |--Yes--> [Multichannel Linear PBFDAF/AEC3 First (Sync Ref)]
       |          |--Full-duplex Speech LLM front-end?
       |          |    +--> [AEC3 + TEN-VAD + EchoGuard + OA] ---> Plan 9
       |          |--Robot/drone ego-noise (-15 to -25 dB)?
       |          |    +--> [IMU Rotate + TV-SCM MVDR + AV-TSE] -> Plan 8
       |          |--Vehicle multi-zone / ICC (<15 ms split)?
       |          |    +--> [A2B Sync + GSC/LCR + Short ICC] ----> Plan 3
       |          |--Smart speaker KWS / open-speaker glasses?
       |          |    +--> [Sector BF+KWS / Bubble+Light SE] ---> Plan 1/5
       |--No (Or post-AEC far-field room enhancement)
                          |
                          v
   (5) Room T60 > 0.5 s AND matched ablation proves WPE gain?
       |--Yes--> [Online Multichannel RLS-WPE (24-32 ms delay)]
       |--No---> [Bypass WPE to save latency and compute]
                          |
                          v
   (6) Multi-talker? |--Separate all--> [GSS / CSS + DiariZen] --> Plan 2
                     |--One target----> [Voice/Lip/Bubble TSE] --> Plan 5/8
                     |--Single main---> [Loaded MVDR + Light NS]-> Plan 1/2
```

![Figure 253: Master six-gate physical selection decision tree for nine industrial terminals](../figures_en/fig253_nine_schemes_master_decision_tree.png)

Figure 253 distills the book's capstone selection workflow into six sequential physical gates—spanning cross-crystal sync, ultrasonic imaging, sub-5 ms group delay, strong playback echo, reverberation, and multi-talker separation—mapping directly to the nine blueprints and their certification boundaries.

Before freezing any branch on hardware, pair three hands-on checks: audit window overlap, DMA double-buffering, and jitter budgets in the [End-to-End Pipeline Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en); run [`toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) to inspect buffer drops, SRO drift, and lock stalls; and verify exact offline-versus-streaming cache parity with [`toy17_causal_streaming_cache.py`](../micro_toys/toy17_causal_streaming_cache.py) whenever adding causal convolutional or recurrent blocks.

#### Multi-Talker Content and Identity Scoring Protocols (Selection Case & `tcpWER`)

The book's canonical mathematical definitions of `cpWER`, `ORC-WER`, and `sa-WER` are locked in [Chapter 10 §10.5 Eq. (10-21)](10_engineering-practice.md#sec-10-5) (also referenced directly by [Chapter 8 §8.6](08_speech-separation.md#sec-8-6) and [Chapter 15 §15.7](15_target-extraction-diarization.md#sec-15-7)). Rather than duplicating that definition here, this subsection applies [Chapter 10 Eq. (10-21)](10_engineering-practice.md#sec-10-5) directly to selection decisions and long-recording `tcpWER`.

By [Chapter 10 Eq. (10-21)](10_engineering-practice.md#sec-10-5), whenever speaker names bind one-to-one with output slots, the same system output always satisfies the strict ordering $\mathrm{ORC\text{-}WER}\le\mathrm{cpWER}\le\mathrm{sa\text{-}WER}$. Two tiny examples capture the scoring mechanics:

- **Simultaneous swap (1x penalty per word)**: Speaker A says "apple" while Speaker B says "orange." Swapping them gives A = "orange" and B = "apple," incurring one substitution on each stream (2 errors total, or 1x per word).
- **One-way misattribution (2x penalty per word)**: Only Speaker B says "banana" while Speaker A stays silent. Assigning "banana" to A causes one deletion on B and one insertion on A—a double penalty for one word.

![Figure 161: Multi-talker meeting scoring metrics—progressive constraints across ORC-WER, cpWER, and sa-WER](../figures_en/fig161_multitalker_wer_metrics.png)

The 10-word ledger in Figure 161 makes this progression concrete. Speaker A speaks `A1–A5` and Speaker B speaks `B1–B5`. Every word is recognized accurately, yet the trailing words `A4–A5` and `B3–B5` swap slots. Allowing per-utterance reassignment yields **ORC-WER = 0% (0/10)**. Locking one session-wide permutation for **cpWER** incurs 4 substitutions on the swapped pairs (`A4–A5`, `B3–B4`) plus 1 deletion and 1 insertion on the lone misassigned `B5`, totaling **6/10 (60%)**. Binding wrong pre-enrolled speaker profiles (`A` $\leftrightarrow$ `B`) without permutation search drives **sa-WER to 100%**.

Reference utterance boundaries must remain frozen by corpus rules; splitting utterances artificially relaxes `ORC-WER` (see [E11-16](#e11-16)). On long recordings, **Time-Constrained Minimum-Permutation WER (`tcpWER`)** prevents matching a missed word at second 1 against a stray insertion at minute 10. A match or substitution is permitted only when reference and hypothesis timestamps overlap within a fixed collar (dynamic-programming recursion in [E11-17](#e11-17) and [Volume 3 Solutions](../solutions_en/exercises/ch11.md#e11-17)). Challenge-specific scoring rules and leaderboard evolutions (such as CHiME) live in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#1-20242027-research-frontiers-and-challenge-schedules).

#### Output Slots and Target Conditioning

The table below contrasts the three main multi-talker front-end architectures:

| Task Condition | Single-Stream / Mask Beamformer | Continuous Speech Separation (CSS) | Target Speaker Extraction (TSE) |
|---|---|---|---|
| Delivered output | One enhanced audio stream | Small slot bank (at most one active talker per slot; splits overlaps) | Single target stream conditioned on voiceprint, vision, or direction |
| Variable talker count | Follows selected primary talker; drops others | Total talkers may exceed slots; slot count tracks peak concurrency | Interferer count may vary, but target enrollment cues must remain valid |
| Latency & identity | Frame-by-frame streaming; identity from tracker/diarizer | Requires chunk buffering and stitching; slots are not permanent IDs | Must report enrollment and first-frame latency; vulnerable to spoofing and channel mismatch |
| Primary acceptance | Target retention, crosstalk, distortion, WER | Overlap misses, cross-chunk swaps, ORC/cp/sa-WER, latency | Target misses, non-target leakage, wrong-target lock, privacy compliance |

Higher architectural complexity is not automatically better. Because **Conference Bar #1** feeds a single uplink call channel, adding multi-slot CSS would only introduce chunk-boundary swaps and compute spikes. We therefore select a single-stream adaptive beamformer with talker azimuth tracking, reserving multi-slot CSS for meeting transcribers requiring full multi-speaker minutes (see [Chapter 15](15_target-extraction-diarization.md)).

<a name="sec-11-3"></a>

### 11.3 Geometry and Algorithm Must Be Selected Together

Array geometry determines which spatial phase differences enter the digital pipeline. Once geometry discards observability along an axis, no subspace solver or neural network can recover it downstream:

- **Two-mic and uniform linear arrays**: Sense only the cosine projection along the array axis, creating cone-of-confusion ambiguity in 3D and front-back mirroring in the horizontal plane. Wall mounting or baffled enclosures naturally restrict pickup to the front $180^\circ$ half-space.
- **Non-collinear three-mic and planar arrays**: Resolve horizontal azimuth uniquely, yet remain symmetric across the array plane ($+z \leftrightarrow -z$) in free space. Tabletop or ceiling mounting uses a rigid boundary to break top-bottom symmetry.
- **Uniform circular arrays**: Deliver isotropic $360^\circ$ horizontal coverage suited to smart speakers and conference pucks. Jointly size element count $M$ and radius $r$ from the aliasing ceiling and angular resolution target (see [E11-05](#e11-05)); no universal mic count exists independent of bandwidth.
- **Spherical and 3D volumetric arrays**: Resolve full azimuth and elevation and support higher-order spatial capture. Usable spherical harmonic order $N_{\mathrm{sh}}$ is capped by spatial sampling, $\kappa R$, and low-frequency white-noise amplification (see [Chapter 5 §5.8](05_beamforming.md#sec-5-8) and [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)).
- **Sparse non-uniform arrays**: Extend virtual lags in the second-order difference coarray without adding live physical channels. Always verify Chapter 3 stationarity and uncorrelated-source assumptions on short speech frames or strong coherent reflections.

Once geometry is set, beamformer tuning trades White Noise Gain (WNG) against Directivity Index (DI). Forcing a sharp mainlobe or deep null at low frequencies on a compact aperture inflates weight norms, magnifying self-noise and manufacturing tolerances. Relative diagonal loading $\alpha_{\mathrm{dl}}$ and WNG lower bounds deliberately relax null depth to preserve hardware robustness.

**Why planar mirror ambiguity resists any algorithm (3D hand check).** Place three coplanar mics in the $xy$-plane at $\vec p_1=(0,0,0)^\top$, $\vec p_2=(0.04,0,0)^\top$, and $\vec p_3=(0,0.04,0)^\top\ \mathrm{m}$. Compare top and bottom mirror directions $\vec u_+=(0.6,0,0.8)^\top$ and $\vec u_-=(0.6,0,-0.8)^\top$. Because every mic has $z=0$, path-length projections $\vec p_2^\top\vec u_\pm=0.024\ \mathrm{m}$ and $\vec p_3^\top\vec u_\pm=0$ match identically for both directions. Ideal steering vectors are elementwise equal at every frequency, making top and bottom indistinguishable to any algorithm.

Adding one out-of-plane mic at $\vec p_4=(0,0,0.04)^\top\ \mathrm{m}$ immediately splits the projection into $\pm 0.032\ \mathrm{m}$. At $f=1\ \mathrm{kHz}$ ($c=343\ \mathrm{m/s}$), that yields a $\pm 0.586\ \mathrm{rad}$ phase gap and breaks the mirror symmetry (full rank criterion in [E03-14](03_array-geometry.md#e03-14)).

> **Conference Bar #1 Decision (Step 2)**: Mounting beneath a wall display supplies a rear baffle, eliminating any need for a 3D sphere. To meet $\le 25^\circ$ resolution at $1\ \mathrm{kHz}$ while avoiding aliasing up to $7\ \mathrm{kHz}$, we specify an **8-mic horizontal non-uniform/dual-subarray linear layout**: about $36\ \mathrm{cm}$ total aperture for low-frequency directivity, with four central mics spaced at roughly $2.4\ \mathrm{cm}$ for high-frequency headroom.

<a name="sec-11-4"></a>

### 11.4 Nine Complete Industrial Terminal Blueprints and Scenario Boundaries

<a id="sec-11-4-matrix"></a>

#### Quantitative Comparison Matrix Across Nine Industrial Terminals

Real industrial terminals operate under sharply different aperture, bus, thermal, and regulatory ceilings. Key hardware acronyms below include `SoC` (System-on-Chip), `DSP` (Digital Signal Processor), `NPU` (Neural Processing Unit), `ASIC` (Application-Specific Integrated Circuit), `PDM / I2S / TDM / A2B / Dante / UAC2` (digital audio buses), `AOP` (Acoustic Overload Point), `ePTFE` (waterproof acoustic membrane), and `OSPL90` (maximum output SPL at $90\ \mathrm{dB\ SPL}$ input). Automotive `AEC-Q100` is an Automotive Electronics Council silicon reliability grade unrelated to Acoustic Echo Cancellation (AEC).

The matrix below compares all **nine representative industrial terminals** side by side across channel count, aperture, end-to-end latency ceiling, compute/memory/power budget, primary algorithm stack, mandatory certifications, and top field failure mode:

| Industrial Terminal Plan | Channels & Aperture | End-to-End Latency Cap | Compute / RAM / Front-End Power | Primary Algorithm Stack | Mandatory Certifications | Top Field Failure Mode |
|---|---|---|---|---|---|---|
| **1. Smart Speaker Wake Terminal** | 4–6 mic UCA (radius 32–42 mm + center mic) | Front-end 16–36 ms; wake <200 ms | 80–150 MMAC/s; 1–4 MiB; 0.3–1.5 W | Sync PBFDAF/AEC3 + NKF + 6-sector fixed beams + parallel KWS + tracking MVDR | Poisson FAR/FRR bounds, ITU-T P.340/P.835, music barge-in | Enclosure solid-borne precursor wave breaks linear AEC; UAC2 cross-crystal SRO unlock |
| **2. Conference Bar & Room Puck** | 6–16 mic nested linear/ring (30–36 cm); ceiling >100 mics | Local front-end 15–35 ms (p99 <= 29 ms) | 1–5 GMAC/s; 20–128 MiB; 7–25 W (PoE+) | Per-channel stereo AEC + online WPE + DOA camera steer + GSS/CSS | Microsoft Teams Rooms v5.0+, Zoom Rooms, ETSI TS 103 224 | Automixing before single-channel AEC causes echo bursts; glass reflections bounce camera |
| **3. Automotive Multi-Zone Cabin** | 4–8 mic headliner/headrest (>100 cm span) | **ICC <15 ms**; voice front-end 20–40 ms | 0.5–1 GMAC/s; 3.5–8 MiB; 2–5 W | A2B sync + reduced-ref AEC + cross-zone GSC/LCR BSS + isolated short-frame ICC | ITU-T P.1100/1110 (TCLw >= 46 dB), **P.1150 ICC**, CarPlay/AA | Highway open-window wind fools LCR arbitration; missing nav audio in AEC ref |
| **4. TWS & Open-Ear Earbuds** | 2–3 mics/ear (10–14 mm) + bone VPU | **ANC/hear-through <0.1 ms**; 4–8 ms call hop (<30 ms uplink) | 30–100 MMAC/s; 0.6–4 MiB; **5–20 mW** | Hardwired hybrid ANC + endfire diff + air-bone fusion (EBEN/TRAMBA) + wind gate | 3GPP Bluetooth hands-free, LE Audio LC3, ITU-T P.835 wind call | Loose fit collapses in-ear response; chewing/footsteps false-trigger pure VPU-VAD |
| **5. AR / AI Smart Glasses** | 3–5 mic asymmetric nose-bridge + temple array | Voice front-end 15–30 ms; vision sync <50 ms | 35–120 MMAC/s; 1–4 MiB; **20–60 mW** | Nose-bridge primary + strong-coupling nonlinear AEC (ERL -5 dB) + bubble + GTCRN/FastEnhancer | Bluetooth LE Audio, open-speaker barge-in AECMOS, thermal & SAR | Open temple speaker 2–4 cm from mic clips diaphragm; hinge FPC flex breaks mic |
| **6. Medical Binaural Hearing Aid** | 2–3 mics/ear (7–12 mm), 4–6 mics binaural via NFMI | **Group delay <= 5 ms** (Clarity); ECHI <= 20 ms | 38–63 MMAC/s; ~300 KiB; **1–3 mW** | Oversampled short WOLA + fast AFC + BLCMV/BMWF-IC spatial preservation + WDRC | **Clarity CEC (HASPI/HASQI v2)**, **CHiME-9 ECHI**, IEC 60118 / ANSI S3.22 | >5 ms delay plus vent leakage creates metallic comb; earwax ruins endfire null |
| **7. Acoustic Camera & Ultrasonic IoT** | 64–128 mic Vogel/Underbrink spiral (15–30 cm) | SoundMap 25–60 fps (<40 ms); IoT event wake | FPGA PL parallel CSM + ARM PS; 1–4 GiB; 5–15 W (IoT 10–200 uW) | FPGA diagonal-removal CSM + CLEAN-SC / Functional / ROSI + 40 kHz Hilbert-SSB | IP54/IP67, cm-scale localization, absolute SPL, BTU/FAN-01 | Inverter EMI injects common-mode center ghost spot; oil mist attenuates 40 kHz |
| **8. Humanoid Robot & Drone Head** | 6–8 mic head sphere/ring (or 4-mic 20–80 mm array) | Front-end 15–30 ms; inertial-acoustic DOA <50 ms | Coprocessor 1 MiB + host <250 MMAC/s; front-end 1–3 W | XU316 sync AEC + PTP IMU/joint sync + time-varying SCM (-15 to -25 dB) + AV-TSE | DREGON / RoboHEARD ego-noise benchmarks, turning DOA MAE, zero SLAM drop | Footstep shock and fan whine swamp speech; missing IMU rotation breaks tracking |
| **9. Full-Duplex Speech LLM Front-End** | 4–6 mic desk/speaker ring or bar (22–36 ms front-end) | **Mouth-to-mouth TTFA 200–350 ms**; local stop <20 ms | Edge <100 MiB (VAD 306 KiB); front-end 0.3–1.5 W (cloud GPU separate) | Hardware-loop AEC3 + OA floor (0.10–0.16) + TEN-VAD + Echo Guard + Smart Turn | **Full-Duplex-Bench v1/v1.5** (Stop Latency, Yield/Keep), AECMOS, P.340 | Model laughter leaks back into self-barge-in loop; hard NS destroys neural codec tokens |

> **Part Numbers, USD BOM, and Standard Revisions**: Exact silicon part numbers, 100k-unit USD BOM breakdowns, FDA OTC rulings, and commercial certification revisions change quickly. All volatile ecosystem specifics live in the **[Living Ecosystem Yearbook (`ecosystem/frontiers_EN.md`)](../ecosystem/frontiers_EN.md#2-reference-hardware-part-numbers-buses-and-usd-bom-budgets)**. The nine blueprints below pair verified architectural bands with durable acoustic physics.

<a id="sec-11-4-schemes"></a>

#### End-to-End Five-Part Engineering Blueprints for Nine Industrial Terminals

Each terminal blueprint below delivers the exact same **five-part engineering specification**: (1) acoustic pain points and quantitative limits, (2) array geometry, silicon, compute, and typical BOM band, (3) end-to-end signal-flow diagram, (4) classical plus neural algorithm recipe and key hyperparameters, and (5) mandatory certifications and production failure modes.

<a id="scheme-1-smart-speaker"></a>

##### Plan 1: Smart Speaker Far-Field Wake Terminal

1. **Acoustic pain points and quantitative limits**: The woofer and top microphone PCB share one rigid enclosure. Longitudinal wave speed inside plastic or aluminum reaches $1500$–$5000\ \mathrm{m/s}$, delivering structure-borne vibrations $0.3$–$0.8\ \mathrm{ms}$ ahead of airborne sound and breaking causal linear AEC. Maximum playback reaches $115$–$120\ \mathrm{dB\ SPL}$ near the ports, creating $-5$ to $0\ \mathrm{dB}$ barge-in SNR with severe cone harmonics. Hard limits: front-end latency $16$–$36\ \mathrm{ms}$, full wake latency $<200\ \mathrm{ms}$, false-wake rate $\le 1\text{ per }24\ \mathrm{h}$, and linear $\mathrm{ERLE}\ge 20$–$25\ \mathrm{dB}$.
2. **Array geometry, silicon, compute, and BOM band**: Standard designs use a 4–6 mic top Uniform Circular Array (radius $r=32$–$42\ \mathrm{mm}$, adjacent chord $32$–$56\ \mathrm{mm}$, aliasing ceiling $3.0$–$5.4\ \mathrm{kHz}$, plus optional center mic and internal woofer calibration mic). The top board requires full-perimeter soft silicone isolation and $>30\ \mathrm{dB}$ acoustic gasket sealing, using high-overload MEMS ($\mathrm{AOP}\ge 130\ \mathrm{dB\ SPL}$, such as Infineon IM73A135 or Knowles SPM0687). Compute runs on a deterministic coprocessor like XMOS XU316 (16 logical cores, 1 MiB on-chip SRAM) or a quad Cortex-A + DSP at $80$–$150\ \mathrm{MMAC/s}$, $1$–$4\ \mathrm{MiB}$ RAM, and $0.3$–$1.5\ \mathrm{W}$ front-end power. Incremental audio front-end BOM at 100k volume sits around $\$4$–$\$12$.
3. **End-to-end signal-flow diagram**:

```text
[Master Clock 24.576MHz] --Sync--> [6+1 MEMS Array] & [Class-D + I/V Ref]
                                        |                   |
                                        +-------->+---------+ (TDM8)
                                                  v
                           [6-Ch Parallel PBFDAF / AEC3 + Light NKF]
                                  |                         |
                  (Wake branch)   |                         | (ASR branch)
                                  v                         v
                      [6 Fixed Superdirective]      [Tracking MVDR (theta)]
                                  |                         |
                                  v                         v
                      [6 Parallel Light KWS] -th->  [Light RES + GTCRN/OA]
                                                            |
                                                            v
                                                    [DT-VAD -> Cloud ASR]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Decouple wake-word detection from ASR tracking. Run $16\ \mathrm{kHz}$ audio at $10\ \mathrm{ms}$ hop and $32\ \mathrm{ms}$ Hann window (512-point FFT). Apply 6-channel parallel PBFDAF or AEC3 ($128$–$256\ \mathrm{ms}$ tail, 8–16 partitions), optionally pairing Neural Kalman Filtering (NKF) or light RES under heavy amplifier distortion. The wake branch runs six fixed $60^\circ$ superdirective beams into parallel Stage-1 DS-CNN KWS engines for zero-divergence stability, handing coarse azimuth $\theta_{\mathrm{wake}}$ to a tracking MVDR ($\alpha_{\mathrm{dl}}=0.1$–$0.3$). Finish with ultra-light streaming NS (such as GTCRN at $48.2\mathrm{K}$ parameters / `arXiv:2308.15165`, $70.5\ \mathrm{KiB}$ state) plus gentle observation addition to protect wake-word tails.
5. **Mandatory certifications and production failure modes**: Verify 3 m / 5 m quiet and music-barge-in wake rates (Poisson bounds in [E11-15](#e11-15)), ITU-T P.340 double-talk attenuation, and ITU-T P.835 listening. Top field failures: (a) $60$–$120\ \mathrm{Hz}$ bass excites enclosure rattle harmonics into $1$–$3\ \mathrm{kHz}$, breaking AEC and spiking false wakes (fix with silicone suspension plus a $65\ \mathrm{Hz}$ protective high-pass); (b) corner placement makes wall reflections rival direct speech and steal fixed beam selection (fix with direct-path dominance onset weighting); (c) split UAC2 host clocks drift at $30$–$100\ \mathrm{ppm}$ and unlock AEC within 2 seconds (enforce unified clocking or closed-loop ASRC).

<a id="scheme-2-conference-bar"></a>

##### Plan 2: Conference Room Video Bar and Tabletop Speakerphone

1. **Acoustic pain points and quantitative limits**: Medium-to-large conference rooms require $3$–$9\ \mathrm{m}$ pickup where direct-to-reverberant ratio drops below $-3\ \mathrm{dB}$ ($T_{60}=0.5$–$1.0\ \mathrm{s}$), compounded by stereo playback non-uniqueness, overlapping talkers, and glass-wall reflections. Hard limits: local uplink DSP `p99` $\le 29$–$35\ \mathrm{ms}$, double-talk attenuation $A_{H,S,\mathrm{dt}}\le 3\ \mathrm{dB}$ (ITU-T P.340 Cat 1), wideband/super-wideband $\mathrm{TCL}_w\ge 46\ \mathrm{dB}$, uniform $3$–$5\ \mathrm{m}$ pickup, and stable acoustic camera framing.
2. **Array geometry, silicon, compute, and BOM band**: Video bars use 6–12 mic non-uniform nested linear arrays (such as 8 mics spanning $30$–$36\ \mathrm{cm}$, with 4 central elements spaced $21$–$24\ \mathrm{mm}$ for $7$–$8\ \mathrm{kHz}$ clarity and outer pairs spaced $48$–$60\ \mathrm{mm}$ for low-band directivity, isolated from end speakers by milled chassis slots). Tabletop pucks use 6–8 mic rings ($8$–$12\ \mathrm{cm}$ diameter), while ceiling arrays (such as Shure MXA920) integrate over 100 digital MEMS synchronized via PoE+ and Dante/AES67 with sub-microsecond PTPv2 clocks. Silicon spans ADI SHARC+, HiFi 5 SoCs, or FPGA+DSP at $1$–$5\ \mathrm{GMAC/s}$, $20$–$128\ \mathrm{MiB}$ RAM, and $7$–$25\ \mathrm{W}$. Incremental audio hardware BOM runs $\$18$–$\$65$ for bars (networked ceiling systems higher).
3. **End-to-end signal-flow diagram**:

```text
[48kHz TDM/Dante 8-16 Mics] + [2-Ch Stereo Ref (Light TV-APF Decorr)]
              |                                  |
              +---------------->+----------------+
                                v
      [Per-Channel Stereo PBFDAF-AEC (Strictly Before Automixer!)]
                                |
                                v
      [Online Multichannel RLS-WPE (Prediction Delay 24-32 ms)]
                  |                                |
                  v                                v
      [Wideband DOA + Face Gate]       [Multi-Lobe MVDR/Automix or GSS/CSS]
                  |                                |
                  v                                v
        [PTZ Camera XYZ Steer]         [DeepVQE-S/RES + CNG + LUFS AGC]
                                                   |
                                                   v
                                   [USB UAC2(ASRC) / Dante -> Room Host]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: One architectural rule is non-negotiable: **run per-channel stereo AEC before the automixer**, because lobe switching abruptly alters the effective echo path and triggers echo bursts in post-mix AEC. Apply light time-varying all-pass decorrelation ($\alpha\le 0.15$) to stereo playback to break dual-speaker null-space non-uniqueness. Follow 8-mic × 2-ref PBFDAF ($256\ \mathrm{ms}$ tail) with online multichannel RLS-WPE ($K=10$ taps, $\Delta=3$ frames, forgetting factor $0.995$). Deliver single-stream calls via 8-lobe automixing or loaded MVDR ($\alpha_{\mathrm{dl}}=0.3$) plus neural RES/NS (such as DeepVQE-S `arXiv:2306.03177` or DeepFilterNet3 `arXiv:2305.08227`). For multi-speaker minutes with heavy overlap, branch into GSS, CSS, and diarization ([Chapter 15](15_target-extraction-diarization.md)).
5. **Mandatory certifications and production failure modes**: Certify against **Microsoft Teams Rooms Audio Spec v5.0+** (HEAD acoustics / TUV testing spanning ITU-T P.340, P.863 POLQA, ETSI TS 103 224 8-speaker `3QUEST`, and bidirectional hardware mute telemetry) and **Zoom Rooms** bundled mic-DSP-speaker approval. Top field failures: (a) glass walls make DOA bounce PTZ cameras between talkers and reflections (add onset direct-path gating plus visual face lock with $1.5\ \mathrm{s}$ hysteresis); (b) missing USB HID/UAC2 hardware-AEC flags trigger double AEC on the host PC and chop double-talk; (c) post-automixer AEC causes echo surges at every talker turn.

![Figure 246: Dual architecture comparison of Plan 1 smart speaker and Plan 2 full-duplex conference bar](../figures_en/fig246_scheme1_2_speaker_confbar_arch.png)

Figure 246 compares the five-part architectures of Plan 1 (smart speaker) and Plan 2 (conference video bar) side by side. Plan 1 pairs a 4–6 mic circular ring with six fixed wake sectors for low-power barge-in, whereas Plan 2 uses a nested linear array, pre-automixer stereo AEC, online WPE, and camera steering for far-field conferencing certification.

<a id="scheme-3-automotive-cabin"></a>

##### Plan 3: Automotive Cabin Multi-Zone Hands-Free and ICC Terminal

1. **Acoustic pain points and quantitative limits**: Compact cabins mix hard reflective glass with $65$–$80\ \mathrm{dB\ SPL}$ highway road, tire, wind, and HVAC noise concentrated at $50$–$800\ \mathrm{Hz}$, alongside 12–24 immersive audio loudspeakers. Hard limits: 4/6-zone isolation $\mathrm{LCR}\ge 25\ \mathrm{dB}$ with cross-seat false wake $<1\%$; hands-free wideband $\mathrm{TCL}_w\ge 46$–$50\ \mathrm{dB}$; and front-to-rear **In-Car Communication (ICC) added delay $\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$** (target $4$–$12\ \mathrm{ms}$) with $\ge 6\ \mathrm{dB}$ howling margin and $\mathrm{MOS}_{\mathrm{LE}}\ge 1.75$.
2. **Array geometry, silicon, compute, and BOM band**: Distribute 4–8 automotive-grade wide-temperature ($-40$ to $+105\,^\circ\mathrm{C}$) MEMS mics across headliner, overhead console, and headrests, daisy-chained over **ADI A2B** (single unshielded twisted pair, 50 Mbps carrying 32 up + 32 down 24-bit/48 kHz PCM, deterministic $50$–$62\ \mu\mathrm{s}/\text{hop}$, node spans $15$–$30\ \mathrm{m}$). Compute runs on ADI SHARC+ (ADSP-21569) or cockpit SoCs (Qualcomm SA8295P dual Hexagon inside a hard real-time QNX Hypervisor domain) using $0.5$–$1\ \mathrm{GMAC/s}$, $3.5$–$8\ \mathrm{MiB}$ SRAM, and $2$–$5\ \mathrm{W}$. Incremental BOM for automotive mics and A2B nodes ranges from $\$25$ to $\$80$.
3. **End-to-end signal-flow diagram**:

```text
[Cabin 4-8 Mics] ----ADI A2B (50us/hop Sync)----> [QNX / SHARC+ RT Core]
[12-24 Ch Amp Mix] --Reduced 2-4 Zone Ref------->           |
                                           +----------------+--------------+
          (Track A: ICC Direct <12ms)      |                               |
                                           v                               v
                [2-4ms Short AFC + FreqShift]      (Track B: Multi-Zone ASR)
                                           |       [6-Mic x 4-Ref PBFDAF]
                                           v                               |
                [Speed EQ + Howling Limiter]                               v
                                           |       [Cross-Zone GSC/BSS+LCR]
                                           v                               |
                [A2B Direct to Rear Speakers]                              v
                                                   [Car NS -> KWS/BT ASRC]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Split the hard real-time core into two isolated paths. **Track A (ICC)** uses $2$–$4\ \mathrm{ms}$ short frames (128-point WOLA or short time-domain FIR) with adaptive feedback cancellation (AFC), $2$–$5\ \mathrm{Hz}$ frequency shifting, and notch protection to hold total acoustic delay at $7$–$12\ \mathrm{ms}$. **Track B (multi-zone ASR and hands-free)** avoids an intractable $24\times 6$ echo matrix by down-mixing all post-amp streams (media, nav, chimes) into 2–4 zone references before $128\ \mathrm{ms}$ linear PBFDAF-AEC. Cross-zone GSC or Blind Source Separation (BSS) nulls adjacent seats, guarded by $300$–$3400\ \mathrm{Hz}$ band-limited LCR arbitration and power-ratio double-talk freezing (quantified in Eq. (11-1) and [E11-21](#e11-21)), while Bluetooth hands-free links cross an online ASRC boundary.
5. **Mandatory certifications and production failure modes**: Certify to **ITU-T P.1100 / P.1110 / P.1120** (parked and $60/100/120\ \mathrm{km/h}$ road noise), **P.1140** (eCall), **P.1150** (ICC delay and howling), CarPlay / Android Auto voice compliance, and OEM multi-zone isolation gates. Top field failures: (a) an open driver window at $100\ \mathrm{km/h}$ adds $20\ \mathrm{dB}$ of $20$–$250\ \mathrm{Hz}$ wind buffeting that fools LCR and locks out the passenger (restrict LCR to $300$–$3400\ \mathrm{Hz}$ with incoherent low-band wind detection); (b) omitting navigation prompts from the post-amp AEC reference makes guidance self-trigger voice commands; (c) routing ICC through standard Android audio stacks pushes delay past $20\ \mathrm{ms}$ and adds hollow comb echo.

![Figure 247: Plan 3 automotive multi-zone A2B bus, low-latency ICC, and reduced-reference AEC architecture](../figures_en/fig247_scheme3_automotive_multizone_arch.png)

Figure 247 illustrates Plan 3's dual-track cabin audio architecture over a synchronized ADI A2B daisy-chain bus. Inside the real-time core, an isolated short-hop track guarantees `<15 ms` howling-safe ICC reinforcement while the main track runs reduced-reference AEC and cross-zone LCR arbitration.

<a id="scheme-4-tws-earbuds"></a>

##### Plan 4: TWS True Wireless and Open-Ear Bluetooth Earbuds

1. **Acoustic pain points and quantitative limits**: Earbuds pack microphones inside a tiny shell with $10$–$14\ \mathrm{mm}$ outer spacing, yielding weak endfire directivity below $1\ \mathrm{kHz}$ under $3$–$6\ \mathrm{m/s}$ wind turbulence. In-ear designs suffer ear-canal occlusion, whereas open-ear buds face close-coupled speaker leakage and minimal passive isolation. Hard limits: hardware hybrid ANC and hear-through delay $<50$–$100\ \mu\mathrm{s}$ (preventing audible comb notches against direct leakage), call-processing hops of $4$–$8\ \mathrm{ms}$ (total Bluetooth uplink $<30\ \mathrm{ms}$), per-ear call power **$5$–$20\ \mathrm{mW}$**, and $0.6$–$4\ \mathrm{MiB}$ on-chip SRAM.
2. **Array geometry, silicon, compute, and BOM band**: Each earbud integrates 2 outer air-conduction MEMS (feedforward FF + beamforming mic spaced $10$–$14\ \mathrm{mm}$), 1 inward-facing feedback mic (FB), and 1 **bone-conduction accelerometer VPU** (immune to external wind, bandwidth capped around $100\ \mathrm{Hz}$–$1.5\ \mathrm{kHz}$ by soft-tissue damping). Silicon centers on Apple H2, Qualcomm S5/S7 Pro (Micro NPU), or Bestechnic BES2700/BES2800 (6 nm, dual Cortex-M55 + dual BECO NPU) at $30$–$100\ \mathrm{MMAC/s}$. Dual-ear audio sensing and NPU BOM sits around $\$6$–$\$18$.
3. **End-to-end signal-flow diagram**:

```text
[Outer 2 Mics FF+BF (10-14mm)] --> [Low-Band Wind Gate + Endfire Diff]
                                                 |
[In-Ear FB Mic] --(Hard <50us)--> [Hybrid ANC]   |
        |                                        v
        +--(In-Ear Voice)------> [Air-Bone Fusion NPU: EBEN/TRAMBA/VibOmni]
        |                                        ^
[Bone VPU (0.1-1.5kHz)] -------> [Pitch Harmonic Check + Windproof VAD]
                                                 |
                                                 v
                                 [LE Audio LC3 / HFP SWB Uplink Encode]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Isolate the high-rate hardware ANC engine ($192$–$768\ \mathrm{kHz}$) from the $16/32\ \mathrm{kHz}$ call DSP/NPU ($4$–$10\ \mathrm{ms}$ hops). Detect wind whenever low-band inter-mic coherence drops below $0.2$, shifting VAD and $<800\ \mathrm{Hz}$ voice energy to the bone VPU and in-ear mic while an ultra-light cross-modal neural core restores high-band fricatives—represented by PQMF bandwidth extender **EBEN** (`arXiv:2303.10008`), compact **TRAMBA** (`arXiv:2405.01242`), and COTS-IMU fusion **VibOmni** (`arXiv:2512.02515`), quantized to W8A16 or INT8 ($50\mathrm{K}$–$100\mathrm{K}$ parameters, $<300\ \mathrm{KiB}$). Open-ear designs additionally insert short-tail nonlinear AEC for close speaker coupling.
5. **Mandatory certifications and production failure modes**: Certify to 3GPP TS 26.131/132 headset calling, Bluetooth SIG HFP SWB / LE Audio LC3 interoperability, ITU-T P.835, and ETSI TS 103 224 $3$–$6\ \mathrm{m/s}$ wind-tunnel speech tests. Top field failures: (a) jogging footsteps and chewing trigger jaw impulses on the VPU, fooling pure VPU-VAD into opening noise gates (add pitch-harmonic periodicity verification); (b) slight fit loosening drops $100$–$800\ \mathrm{Hz}$ in-ear occlusion gain by $10\ \mathrm{dB}$ (recalibrate seal online via driver feedback); (c) binaural wireless sync drift exceeding $64\ \mu\mathrm{s}$ degrades high-band binaural beamforming.

<a id="scheme-5-ai-glasses"></a>

##### Plan 5: AR / AI Smart Glasses

1. **Acoustic pain points and quantitative limits**: Smart glasses lack both large apertures and sealed ear canals, placing 3–5 mics across asymmetric curved frames and folding temples. Directional open-ear microspeakers sit just $2$–$4\ \mathrm{cm}$ from temple mics, driving physical echo coupling down to **$\mathrm{ERL}\approx -5\ \mathrm{dB}$** during AI playback. Front-ends must capture the wearer's nearby mouth cleanly in noisy streets while enforcing a tight privacy acoustic bubble that rejects bystanders $1\ \mathrm{m}$ away. Hard limits: voice front-end latency $15$–$30\ \mathrm{ms}$, audio subsystem power **$20$–$60\ \mathrm{mW}$**, and strict temple skin-temperature caps.
2. **Array geometry, silicon, compute, and BOM band**: Reference 5-mic asymmetric layouts combine 1 brow mic, **1 recessed nose-bridge primary mouth mic**, and 1–2 mics per temple routed through ultra-thin hinge FPC cables, paired with $\mathrm{AOP}\ge 130$–$135\ \mathrm{dB\ SPL}$ MEMS. Compute runs on BES2800 or Qualcomm AR1 + HiFi 5 at $35$–$120\ \mathrm{MMAC/s}$ and $1$–$4\ \mathrm{MiB}$ SRAM. Incremental audio BOM sits around $\$10$–$\$28$.
3. **End-to-end signal-flow diagram**:

```text
[Nose-Bridge Mic] + [Brow/Temple 2-4 Mics (Hinge FPC)] + [Open Spk Ref]
                        |                                      |
                        +------------------>+<-----------------+
                                            v
     [Blind MSC Health Check (Hinge Fault)] -> [Nonlinear AEC (ERL=-5dB)]
                                            |
                                            v
     [Measured Head-ATF Beam + Near-Field Wearer Privacy Bubble (0.2-1m)]
                                            |
                                            v
     [Ultra-Light On-Device SE: GTCRN (48K) / FastEnhancer-Tiny (22K)]
                                            |
                                            v
                 [Local KWS / First-Person Spatial Audio / BLE -> LLM]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Because head diffraction breaks free-field plane-wave assumptions, measure worn-state 3D relative transfer functions (ATFs) on a HATS dummy to calibrate near-field mouth steering. Anchor on the wind-shielded nose-bridge mic, apply $64$–$128\ \mathrm{ms}$ linear PBFDAF-AEC plus light nonlinear RES (Align-ULCNet `arXiv:2410.13620` or EchoFree 278K `arXiv:2508.06271`) to tame $-5\ \mathrm{dB}$ open-speaker playback, and exploit near-field spherical level/phase curvature to carve a wearer privacy bubble. Finish with SRAM-resident neural enhancement such as **GTCRN** ($48.2\mathrm{K}$ parameters, $33\ \mathrm{MMAC/s}$, $70.5\ \mathrm{KiB}$ state, `arXiv:2308.15165`) or **FastEnhancer-Tiny/Base** ($22\mathrm{K}$–$91\mathrm{K}$ parameters, `arXiv:2509.21867`).
5. **Mandatory certifications and production failure modes**: Verify Bluetooth LE Audio/HFP, loud open-speaker barge-in (AECMOS + WER), street wind and bystander rejection, thermal comfort, and SAR. Top field failures: (a) thousands of temple folds fatigue a hinge FPC trace into intermittent open-circuit noise that breaks the 5-mic beamformer (guard with framewise blind MSC fallback to the nose-bridge mic; see [Clinic G09](#clinic-g09)); (b) loud open playback clips temple mic diaphragms without $135\ \mathrm{dB\ SPL}$ AOP parts and linked limiter references; (c) a $5\ \mathrm{mm}$ nose-pad slip detunes near-field steering unless diagonal loading $\alpha_{\mathrm{dl}}$ and slow ATF tracking are enabled.

![Figure 248: Dual wearable architectures for Plan 4 TWS air-bone fusion earbuds and Plan 5 AI smart glasses](../figures_en/fig248_scheme4_5_tws_aiglasses_arch.png)

Figure 248 contrasts two ultra-low-power wearable architectures. The upper band depicts Plan 4 TWS earbuds fusing outer mics, in-ear feedback, and a bone-conduction VPU for wind-robust calls, while the lower band shows Plan 5 AR/AI smart glasses combining a nose-bridge primary mic, hinge-fault detection, strong-coupling nonlinear AEC, and a near-field privacy bubble.

<a id="scheme-6-hearing-aid"></a>

##### Plan 6: Medical Binaural Hearing Aid

1. **Acoustic pain points and quantitative limits**: Hearing aids combine extreme limits in group delay, power, and spatial fidelity. Semi-open earmolds include vents to relieve low-frequency occlusion, letting direct ambient sound mix with receiver output at the eardrum. Whenever total group delay exceeds $5\ \mathrm{ms}$, the first comb notch falls at $100\ \mathrm{Hz}$ with notches every $200\ \mathrm{Hz}$, causing harsh metallic echoes. Meanwhile, $7$–$12\ \mathrm{mm}$ mic spacing under $20$–$60\ \mathrm{dB}$ high-band gain invites acoustic feedback howling. Hard limits: **total group delay $\le 5\ \mathrm{ms}$** (Clarity prescription floor; occluded multi-party listening such as CHiME-9 ECHI allows $\le 20\ \mathrm{ms}$), **system power $1$–$3\ \mathrm{mW}$** ($16$–$24\ \mathrm{h}$ battery life), and strict preservation of binaural ITD, ILD, and interaural coherence (IC) for safe street localization.
2. **Array geometry, silicon, compute, and BOM band**: Behind-the-ear (BTE/RIC) shells mount 2–3 matched ultra-low-power MEMS per ear ($7$–$12\ \mathrm{mm}$ endfire spacing; 4–6 mics total). Because $2.4\ \mathrm{GHz}$ radio loses $40$–$60\ \mathrm{dB}$ across the head, binaural synchronization uses **$10.6$–$10.7\ \mathrm{MHz}$ Near-Field Magnetic Induction (NFMI)** for sub-millisecond cross-head exchange, alongside BLE Audio (LC3 / Auracast) for phone and venue streaming. Dedicated hearing ASIC/DSPs integrate oversampled WOLA accelerators within $256$–$512\ \mathrm{KiB}$ SRAM, $38$–$63\ \mathrm{MMAC/s}$, and $\approx 1.5\ \mathrm{mW}$ per ear. Core hardware BOM runs $\$35$–$\$120$ (excluding clinical certification and fitting channels).
3. **End-to-end signal-flow diagram**:

```text
[Left 2-3 Mics (7-12mm)] <-NFMI 10.6MHz (<0.6ms)-> [Right 2-3 Mics (7-12mm)]
           |                                                   |
           v (16-32kHz, 1-1.5ms short blocks)                  v
 [Oversampled Asymmetric WOLA (<= 1.8ms)] <------> [Mirror Right Chain]
           |
           v
 [Adaptive Feedback Canceller AFC + Notch/Shift] <--------+
           |                                              | (Receiver Ref)
           v                                              |
 [Binaural Cue-Preserving BF: BLCMV / BMWF-IC]            |
           |                                              |
           v                                              |
 [Short-Frame Neural Subband Gain + WDRC + OSPL90]        |
           |                                              |
           v                                              |
 [Short WOLA Synthesis -> Receiver (Total 2-5ms)] --------+
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Replace $20$–$32\ \mathrm{ms}$ STFT with oversampled asymmetric short-synthesis WOLA or uniform polyphase filterbanks ($\le 1.8\ \mathrm{ms}$ analysis-synthesis delay). Stabilize feedback with fast AFC plus $2$–$4\ \mathrm{Hz}$ frequency shifting and transient notch guards. Perform spatial filtering with **Binaural LCMV (BLCMV)** or **Binaural MWF with Interaural Coherence preservation (BMWF-IC, partial noise mixing $\beta=0.15$–$0.25$)** so background noise never collapses inside the head. For neural gain estimation, follow 5 ms causal Clarity CEC2 distillation principles (`arXiv:2302.07928`) under prescription caps, or **CHiME-9 ECHI** 20 ms causal multichannel extraction (`arXiv:2609.26306`) for assistive glasses-plus-earbud links. Finish with audiogram-prescribed multiband WDRC (NAL-NL2) and hard OSPL90 ceilings.
5. **Mandatory certifications and production failure modes**: Benchmark algorithmically on **Clarity CEC1–3** ($\le 5\ \mathrm{ms}$, HASPI v2 / HASQI v2 / MBSTOI) and **CHiME-9 Task 2 ECHI** ($\le 20\ \mathrm{ms}$ restaurant conversations), and certify electrically to **ANSI S3.22 / IEC 60118-0**, IEC 60601-2-66, and medical/OTC regulations. Top field failures: (a) earwax or sweat partially blocks one port, scrambling the tiny $10.5^\circ$ phase difference at $1\ \mathrm{kHz}$ across $10\ \mathrm{mm}$ spacing and boosting low-band self-noise by $15\ \mathrm{dB}$ (use hydrophobic wax guards plus background diffuse-noise self-calibration); (b) hats or telephone handsets jump reflection gain by $15\ \mathrm{dB}$ in $20\ \mathrm{ms}$ and trigger howling (engage fast transient notches within $10\ \mathrm{ms}$ while AFC reconverges).

![Figure 249: Plan 6 medical binaural hearing aid architecture with short-window WOLA, AFC, and 10.6 MHz NFMI link](../figures_en/fig249_scheme6_hearing_aid_nfmi_arch.png)

Figure 249 maps Plan 6's ultra-low-latency, milliwatt-class binaural hearing-aid pipeline. Left and right shells synchronize across the head via `10.6 MHz` NFMI, cascading oversampled short-window WOLA, fast AFC howling control, binaural cue-preserving beamforming, and multiband WDRC within the `<= 5 ms` group-delay cap.

<a id="scheme-7-acoustic-camera"></a>

##### Plan 7: Industrial Acoustic Camera and Ultrasonic Leak Detector

1. **Acoustic pain points and quantitative limits**: Industrial compressed-air leaks peak at $25$–$60\ \mathrm{kHz}$ (centered around $35$–$45\ \mathrm{kHz}$), while high-voltage partial discharge spans $30$–$80\ \mathrm{kHz}$ with $100/120\ \mathrm{Hz}$ mains-harmonic pulse envelopes, all buried beneath loud $<10\ \mathrm{kHz}$ plant machinery. At $40\ \mathrm{kHz}$, wavelength shrinks to $8.58\ \mathrm{mm}$, so regular grids suffer full-height grating-lobe ghosts; rotating fan blades add severe Doppler shifts. Hard limits: synchronized $192$–$250\ \mathrm{kHz}$ capture (clock skew $<5\ \mathrm{ns}$), $25$–$60\ \mathrm{fps}$ acoustic-optical overlay ($<40\ \mathrm{ms}$), $\ge 15$–$25\ \mathrm{dB}$ sidelobe dynamic range, $\le \pm 1.5\ \mathrm{dB}$ absolute SPL calibration, and IP54/IP67 ruggedization.
2. **Array geometry, silicon, compute, and BOM band**: Handheld imagers deploy **64–128 ultrasonic MEMS in non-redundant planar spirals** (Vogel golden-angle spiral $r_m=R_{\max}(m/M)^{H/2}, \theta_m=m\cdot 137.508^\circ$ or Underbrink log-spirals across $15$–$30\ \mathrm{cm}$ with a coaxial center camera) to scatter inter-element spacings and crush grating lobes. Hundreds of Mbps of parallel PDM exceed standard DSPs, making **Xilinx Zynq SoC-FPGA** the industry backbone: programmable logic (PL) fans out a low-skew star clock, runs parallel CIC/STFT, and accumulates the $64\times 64$ Cross-Spectral Matrix (CSM), while ARM cores (PS) run deconvolution, optical projection, and heterodyne audio. Power spans $5$–$15\ \mathrm{W}$ with $1$–$4\ \mathrm{GiB}$ DDR and $\$350$–$\$1800$ hardware BOM (battery ultrasonic IoT nodes scale down to 1–4 mics plus $10$–$200\ \mu\mathrm{W}$ always-on wake at $\$8$–$\$30$).
3. **End-to-end signal-flow diagram**:

```text
[Star Clock Tree <5ns] --> [64-128 Mic Vogel Spiral (fs=192-250kHz)]
                                     | (Parallel Sync PDM)
                                     v
  [FPGA PL: Parallel CIC + Band STFT (35-45kHz) + CSM (Diagonal Removal)]
           |                                             |
           v (AXI-Stream Zero-Copy)                      v (Hotspot Focus)
  [ARM PS: CLEAN-SC / Functional BF / ROSI]        [Focus Beam on p*]
           |                                             |
           v                                             v
  [Optical Projection -> 25-60fps SoundMap]        [BPF + Hilbert-SSB Mix]
                                                         |
                                                         v
                                                   [16/48kHz -> Headphones]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Accumulate Hermitian CSM $\hat{\mathbf R}(f)$ in FPGA PL with mandatory **Diagonal Removal (DR)** to strip sensor self-noise and wind floors. On the PS cores, run **Functional Beamforming** ($\nu=10$–$20$) or **CLEAN-SC** (damping $\gamma=0.6$–$0.8$; explore hands-on in [`toy13_acoustic_imaging_clean_sc.py`](../micro_toys/toy13_acoustic_imaging_clean_sc.py)), switching to Virtual Rotating Array (VRA) or time-domain **ROSI** de-Dopplerization on rotating fans ([Chapter 12](12_acoustic-imaging.md)). For operator headphone listening at hotspot $\vec p^\star$, focus the beam, band-pass $36$–$44\ \mathrm{kHz}$, and down-convert via **Hilbert analytic single-sideband (SSB) heterodyning** ($f_{\mathrm{LO}}\approx 37.5\ \mathrm{kHz}$) so ultrasonic hiss and $100/120\ \mathrm{Hz}$ corona crackles land cleanly in the audible band with zero image-sideband aliasing.
5. **Mandatory certifications and production failure modes**: Verify IP54/IP67 sealing, cm-scale localization accuracy at 1 m, absolute SPL calibration, and public array benchmarks (BTU/DLR/NASA Array Benchmark, MIRACLE, FAN-01). Top field failures: (a) substation or inverter EMI couples common-mode interference into long PDM traces, painting a bright false hotspot dead center on screen (use shielded differential/buried traces, EMI mesh, and common-mode null diagnostics); (b) factory oil mist coats IP67 membranes and attenuates $40\ \mathrm{kHz}$ by $4$–$8\ \mathrm{dB}$, underestimating leak rates (include a built-in $40\ \mathrm{kHz}$ self-test emitter on startup).

![Figure 250: Plan 7 industrial acoustic camera architecture with 64-128 mic spiral, Zynq FPGA CSM, CLEAN-SC, and SSB listening](../figures_en/fig250_scheme7_acoustic_camera_fpga_arch.png)

Figure 250 outlines Plan 7's heterogeneous FPGA-plus-ARM architecture for industrial ultrasonic imaging. Programmable logic handles synchronized 64–128 channel PDM decimation and diagonal-removed cross-spectral matrix accumulation, while ARM cores run CLEAN-SC/ROSI mapping and 40 kHz Hilbert single-sideband heterodyne headphone monitoring.

<a id="scheme-8-embodied-robot"></a>

##### Plan 8: Embodied Humanoid Robot and Drone Head Array

1. **Acoustic pain points and quantitative limits**: Robot and drone heads face the harshest acoustic environment in this book across four stacked extremes. First, servo motors, harmonic drives, cooling fans, footstep impacts, and rotors only $3$–$10\ \mathrm{cm}$ away generate severe nonstationary ego-noise down to **$-15$ to $-25\ \mathrm{dB}$ SNR**. Second, curved metal or composite skulls scatter sound and invalidate free-field steering. Third, rapid head yaw and pitch (up to $90^\circ/\mathrm{s}$) rotate the array frame continuously. Fourth, host compute is saturated by Vision-Language-Action (VLA) and SLAM stacks. Hard limits: pure audio front-end latency $15$–$30\ \mathrm{ms}$, inertial-acoustic DOA $<50\ \mathrm{ms}$, world-frame DOA MAE $\le 5^\circ$–$8^\circ$ during turns, and isolated front-end power $<3\ \mathrm{W}$.
2. **Array geometry, silicon, compute, and BOM band**: Commercial humanoid heads use 4–6 mic curved/ring arrays (such as 4 front + 2 rear mics at $20$–$40\ \mathrm{mm}$ spacing to break front-back ambiguity), while drones mount 6–8 mic 3D cubes/spheres (as in DREGON). Double-layer soft silicone suspension and flexible cables must decouple metallic bone-conducted shocks, paired with $\mathrm{AOP}\ge 130$–$135\ \mathrm{dB\ SPL}$ MEMS placed away from fan exhausts. Hardware splits across a **deterministic coprocessor (XMOS XU316)** and a **host SoC (NVIDIA Jetson Orin / x86 running isolated ROS 2 real-time cores)** locked via PTPv2 or hardware PPS to **$\pm 0.1\ \mathrm{ms}$** across audio, `/imu/data` quaternions, `/joint_states`, and stereo cameras. Front-end compute stays $<250\ \mathrm{MMAC/s}$ at $1.8$–$2.6\ \mathrm{W}$ and $\$18$–$\$55$ incremental BOM.
3. **End-to-end signal-flow diagram**:

```text
[Head 6-8 Mic Curved Array (Silicone Mount)] + [Body TTS Sync Ref]
             |                                       |
             v (PTPv2 +/-0.1ms Timestamp)            v
       [XMOS XU316 Coprocessor: 6-8 Ch Sync + Local TTS Linear AEC]
                               | (UAC2 / Ethernet)
                               v
[Joints/Fan PWM] -> [ROS 2 RT Core: Ego-Aware Time-Varying SCM (Clinic G14)]
                               |
[IMU Quaternion] -> [ODAS 3-State DOA -> Rotate Array Frame to World Frame]
                               |
[Stereo Lip ROI] -> [Active Head Turn: Tracking MVDR / Falcon AV-TSE + NS]
                               |
                               v
                     [Clean Speech + World DOA -> Edge/Cloud LLM]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Calibrate curved-head diffraction in an anechoic chamber via **Generalized Head-Related Transfer Functions (GHRTF)** (`arXiv:2401.03286`). Inside the isolated ROS 2 node, close a three-stage loop. First, apply ego-aware and blind time-varying noise suppression, combining joint-velocity/fan-PWM covariance lookup with framewise blind SPP MVDR tracking (smoothing $\alpha=0.92$, diagonal loading $0.03$, plus open-set ego-noise separation principles `arXiv:2609.07440` for unseen mechanical transients); static frozen covariance collapses as rotor harmonics drift (verified in **[Clinic G14](#clinic-g14)**). Second, apply IMU quaternion rotation to transform array-frame bearings into the world frame before tracking (`arXiv:2401.02386`) so self-rotation never looks like source motion. Third, run active audiovisual lock by steering cameras toward DOA and fusing lightweight causal AV-TSE (such as Falcon 0.5M `arXiv:2610.32749`) with light streaming NS.
5. **Mandatory certifications and production failure modes**: Validate on real drone hover **DREGON** ($-15$ to $-25\ \mathrm{dB}$ SNR), AIRA, and real service-robot multi-talker benchmarks, checking walking 3 m wake/WER, turning world-frame DOA MAE, and zero SLAM frame drops. Top field failures: (a) bipedal heel strikes conduct plosive-like transients up metal legs into head mics and trigger false wakes (gate $\pm 15\ \mathrm{ms}$ windows around IMU Z-axis impact peaks); (b) thermal fans ramp to 8000 RPM after 5 minutes of VLA load, raising the floor by $18\ \mathrm{dB}$ (subscribe to fan PWM for harmonic notching and fan-SCM nulling); (c) omitting IMU rotation breaks tracks every time the head turns.

![Figure 251: Plan 8 humanoid robot and drone head array architecture with ego-noise suppression and IMU-stabilized active hearing](../figures_en/fig251_scheme8_humanoid_robot_head_arch.png)

Figure 251 details Plan 8's multimodal active-hearing loop for humanoid robots and drones. An XU316 coprocessor aligns microphone channels and cancels local TTS echo, while an isolated real-time host core combines joint/fan PWM telemetry, IMU quaternion rotation, and visual lip ROI to suppress `-20 dB` ego-noise.

<a id="scheme-9-fullduplex-llm"></a>

##### Plan 9: Full-Duplex Native Speech LLM Real-Time Front-End

1. **Acoustic pain points and quantitative limits**: Native full-duplex speech models (Moshi `arXiv:2410.00037`, Qwen3-Omni `arXiv:2509.17765`, Freeze-Omni `arXiv:2411.00774`, StepAudio 3 `arXiv:2609.14005`) slash mouth-to-mouth latency to **$200$–$350\ \mathrm{ms}$** while supporting natural mid-sentence interruptions. Two counterintuitive traps dominate this regime: (1) even $100\ \mathrm{ms}$ of leaked nonlinear playback echo triggers an endless self-barge-in loop; (2) aggressive single-channel spectral subtraction or hard noise gates erase breath, soft word onsets, and paralinguistic cues, corrupting neural audio codec discrete tokens (such as Mimi 80 ms frames). Hard limits: edge audio front-end latency **$22$–$36\ \mathrm{ms}$**, local playback halt **$<20\ \mathrm{ms}$** upon confirmed interruption, end-to-end TTFA $200$–$350\ \mathrm{ms}$, and zero self-interruptions over 1 hour of continuous playback.
2. **Array geometry, silicon, compute, and BOM band**: Desktop and speaker hubs use 4–6 mic rings (radius $32$–$42\ \mathrm{mm}$) or linear bars ($12$–$24\ \mathrm{cm}$) with sealed speaker cavities and silicone isolation (target $\mathrm{ERL}\ge 6$–$15\ \mathrm{dB}$, $\mathrm{AOP}\ge 130\ \mathrm{dB\ SPL}$ MEMS). Edge front-end processing fits in $<100\ \mathrm{MiB}$ RAM (core acoustic VAD takes just $306\ \mathrm{KiB}$) at $0.3$–$1.5\ \mathrm{W}$ ($100$–$250\ \mathrm{mW}$ mobile) and $\$5$–$\$18$ incremental hardware BOM (cloud/edge LLM GPU separate). Transport should use **WebRTC (UDP + 20 ms Opus + PLC/FEC)** to avoid TCP head-of-line latency spikes.
3. **End-to-end signal-flow diagram**:

```text
[Edge 4-6 Mics (High AOP)] + [Hardware-Loop Speaker Ref (Zero OS Drift)]
            |                                    |
            +----------------->+<----------------+
                               v
  [Level 1: Sync AEC3 (4ms) + Sector/Bubble BF + OA Floor (0.10-0.16)]
            |                             | (Far-End Flag + Residual)
            v                             v
[Level 2: TEN-VAD (306KiB)] -> [Level 3: Echo Guard + Smart Turn]
                                      |                   |
                             (Keep: Backchannel)    (Yield: Barge-In)
                                      |                   |
                                      v                   v
                            [Continue Playback]   [<20ms Flush RingBuf
                                                   + response.cancel]
                                                          |
                                                          v
                 [WebRTC UDP (20ms Opus) <-> Cloud/Edge Speech LLM]
```

4. **Classical plus neural algorithm recipe and key hyperparameters**: Prioritize waveform and codec-token fidelity over maximum noise crushing. Level 1 runs hardware-synchronized WebRTC AEC3 ($4\ \mathrm{ms}$ internal blocks, $10\ \mathrm{ms}$ hop, $160\ \mathrm{ms}$ tail) with linear spatial beamforming and light fidelity-preserving RES (Align-ULCNet or EchoFree), enforcing an **Observation Addition (OA) floor of $\alpha=0.10$–$0.16$** with generous hangover (10 frames) so soft onsets and laughter survive intact (measured side by side in **[Clinic G15](#clinic-g15)**). Level 2 runs ultra-light **TEN-VAD** ($306\ \mathrm{KiB}$, $\mathrm{RTF}_{\mathrm{cpu}}<0.015$). Level 3 combines **Echo Guard** (raising barge-in thresholds dynamically during playback using residual echo power and spatial lock) with a lightweight semantic turn detector (such as Pipecat Smart Turn ONNX) to separate backchannels like "uh-huh" (Keep) from true interruptions (Yield: flush local playback RingBuffer in $<20\ \mathrm{ms}$ and send `response.cancel`).
5. **Mandatory certifications and production failure modes**: Evaluate on **Full-Duplex-Bench v1 / v1.5** (`arXiv:2503.04721`, `arXiv:2507.23159`: Stop Latency, TTFA, Yield/Keep accuracy, and overlap semantics), AECMOS (double-talk echo and degradation), and ITU-T P.340 Cat 1. Top field failures: (a) expressive model laughter produces nonstationary speaker harmonics that bypass linear AEC3 and trap the system in a self-barge-in loop (require Echo Guard spatial lock plus $120$–$200\ \mathrm{ms}$ acoustic-semantic confirmation); (b) living-room TVs or bystanders $3\ \mathrm{m}$ away hijack the conversation (add a $1.0$–$1.5\ \mathrm{m}$ near-field distance bubble or voiceprint filter); (c) legacy telephony hard gates ($0.02$ floor) slash active barge-in retention and corrupt discrete codec tokens.

![Figure 252: Plan 9 full-duplex native Speech LLM three-level real-time front-end with observation addition and fast barge-in](../figures_en/fig252_scheme9_fullduplex_speech_llm_arch.png)

Figure 252 maps Plan 9's three-level real-time front end for native full-duplex Speech LLMs. Level 1 combines hardware-loop AEC3 with an observation-addition floor to protect neural codec tokens, while Levels 2 and 3 cascade TEN-VAD, Echo Guard, and semantic turn arbitration to block self-barge-in and halt local playback within `<20 ms`.

#### Dedicated Analysis: Smartphone Multi-Mic Form Factor

Smartphones are the most widespread multi-microphone devices on earth, yet standard ULA/UCA textbooks rarely treat them directly. Four physical traits prevent copying conference-room pipelines onto a handset:

1. **Wide non-uniform spacing and near-field ILD dominance**: Bottom primary and top secondary mics sit $14$–$16\ \mathrm{cm}$ apart, exceeding the half-wavelength aliasing limit above $1.1\ \mathrm{kHz}$. During handheld near-talk, the mouth sits $3$–$5\ \mathrm{cm}$ from the bottom mic versus $16$–$18\ \mathrm{cm}$ from the top mic. That creates a stable **Inter-Channel Level Difference (ILD)** exceeding $10\ \mathrm{dB}$, whereas far-field background noise arrives at nearly equal levels. Handset noise suppression therefore relies on low-frequency two-mic phase beamforming paired with mid/high-frequency ILD spatial masking and light neural NS, rather than full-band plane-wave MVDR.
2. **Instant mode switching across three acoustic regimes**: The same 3–4 mics must serve **handheld near-talk calls** (primary mic fidelity plus secondary noise estimation), **tabletop speakerphone** ($0.5$–$1\ \mathrm{m}$ pickup with intense thin-chassis microspeaker nonlinear AEC), and **landscape video Audio Zoom** (preserving stereo image while narrowing forward directivity with camera zoom). Each mode requires isolated reference taps, AGC curves, and beam weights.
3. **Random palm occlusion and single-mic fallback**: Users routinely block bottom or side ports while gripping a phone for calls or landscape video. Occlusion drops high-frequency energy by $15$–$25\ \mathrm{dB}$ and twists phase unpredictably. Production front-ends must monitor per-channel high-band energy and cross-correlation continuously, smoothly down-weighting or bypassing an occluded mic before adaptive beamforming self-cancels speech.
4. **Waterproof membranes and acoustic ducts**: Flagship handsets use IP68 ePTFE membranes and bent splash-guard ducts. Duct Helmholtz resonances often fall inside the $3$–$8\ \mathrm{kHz}$ voice band and add several to over ten degrees of phase shift (see [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)). Every phase-sensitive multi-mic algorithm must be calibrated against measured in-enclosure transfer functions.

#### Scenario Condition Shifts and Automotive Cabin Hard Boundaries

Across complex multi-standard scenarios, hardware synchronization and physical boundaries always outrank algorithmic complexity:

- **Voice terminals with local playback**: On an $8\ \mathrm{cm}$ diameter smart speaker, a 4-mic circle has $5.7\ \mathrm{cm}$ chord spacing, capping aliasing-free operation at $3.0\ \mathrm{kHz}$. Upgrading to 6 mics trims chord length to $4.0\ \mathrm{cm}$ and lifts the limit to $4.3\ \mathrm{kHz}$ (see [E11-05](#e11-05)). Digital playback references must tap downstream of mixing, EQ, and digital limiters. Because they still miss amplifier clipping and cone harmonics, balance nonlinear RES depth against maximum playback loudness via hardware tests.
- **Wearables and hearing aids**: Hear-through monitoring and uplink calls usually split into separate pipelines prioritizing regulatory ceilings, ear-canal leakage, and occlusion (see [Chapter 14 §14.5–§14.10](14_spatial-wearable-arrays.md#sec-14-5) for BSM/MagLS, binaural coherence, bone-conduction wind fusion, and hear-through comb filtering).
- **Automotive multi-zone voice and In-Car Communication (ICC)**: This domain couples overlapping standards, clock domains, and strict low-latency physics:
  1. **Standards division**: Hands-free calling follows **ITU-T P.1100 / P.1110 / P.1120** by bandwidth, subsystem testing follows **P.1130**, emergency eCall follows **P.1140**, and front-to-rear **ICC** follows **P.1150** (requiring added reinforcement delay $\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$ plus closed-loop howling margin).
  2. **Clock-domain boundaries**: Nodes on one synchronous A2B bus share a single master clock with zero crystal-induced relative SRO and sub-$50\ \mu\mathrm{s}$ link latency (datasheet references in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#21-reference-electroacoustic-parts-buses-and-dsp-runtimes)). Adding asynchronous Bluetooth, USB, or cross-ECU streams reintroduces offset $\rho_{\mathrm{sro}}$. Given initial alignment residual $b$ and maximum offset $\rho_{\max}$, keeping total drift within budget $B$ requires realignment period $T\le (B-b)(1+\rho_{\max})/\rho_{\max}$. For $B=100\ \mu\mathrm{s}$, $b=20\ \mu\mathrm{s}$, and $\rho_{\max}=90\ \mathrm{ppm}$, $T$ drops to just $0.89\ \mathrm{s}$, demanding hardware timestamps and live ASRC.
  3. **Zone isolation (LCR) and ICC comb filtering**: Let $P_{z\leftarrow z}$ and $P_{z\leftarrow q}$ be zone-$z$ output powers from the target seat and adjacent seat $q$. During ICC, rear passengers hear direct airborne speech mixed with overhead speaker audio delayed by $\Delta_{\mathrm{Rx}}>0$ at relative gain $0<g<1$. Two-path interference carves periodic spectral notches that sound hollow. Zone isolation and normalized two-path power gain satisfy:

$$
\begin{aligned}
\mathrm{LCR}_{z,q} &= 10\log_{10}\!\left(
  \frac{P_{z\leftarrow z}}{P_{z\leftarrow q}}\right), \\
\left|H_{\mathrm{ICC}}(f)\right|^2 &=
  \left|1 + g\,e^{-\mathrm{j}2\pi f\Delta_{\mathrm{Rx}}}\right|^2 \\
&= 1 + g^2 + 2g\cos\!\left(2\pi f\Delta_{\mathrm{Rx}}\right), \\
f_m &= \frac{2m + 1}{2\Delta_{\mathrm{Rx}}},
  \qquad m = 0, 1, 2, \dots
\end{aligned}\tag{11-1}
$$

Peak-to-notch ripple in Eq. (11-1) reaches $20\log_{10}\frac{1+g}{1-g}$ ($19.1\ \mathrm{dB}$ at $g=0.8$). Under hard gates $\mathrm{LCR}_{1,2}\ge 25\ \mathrm{dB}$, $\mathrm{WNG}\ge -3\ \mathrm{dB}$, and double-talk target loss $\le 1\ \mathrm{dB}$, the five-architecture cabin benchmark in [E11-21](#e11-21) exposes a clear physical lesson:

| Five Cabin Candidate Architectures | $\mathrm{LCR}_{1,2}$ | WNG | Double-Talk Loss | Verdict & Physical Cause |
|---|---:|---:|---:|---|
| Center headliner 2-mic DSB | $2.5\ \mathrm{dB}$ | $+2.7\ \mathrm{dB}$ | $0.0\ \mathrm{dB}$ | Too far from mouth; poor isolation (fail) |
| Driver headrest 2-mic DSB | $10.9\ \mathrm{dB}$ | $+2.3\ \mathrm{dB}$ | $0.0\ \mathrm{dB}$ | Near-field decay alone misses $25\ \mathrm{dB}$ (fail) |
| Driver headrest 2-mic LCMV | $31.1\ \mathrm{dB}$ | $-9.3\ \mathrm{dB}$ | $0.0\ \mathrm{dB}$ | Deep null across $4\ \mathrm{cm}$ explodes self-noise (fail) |
| A2B cross-zone cancel (no DT freeze) | $11.2\ \mathrm{dB}$ | $-0.6\ \mathrm{dB}$ | $1.3\ \mathrm{dB}$ | Reverse leakage during double-talk self-cancels driver (fail) |
| **A2B cross-zone cancel (power-ratio freeze)** | **$36.3\ \mathrm{dB}$** | **$+1.1\ \mathrm{dB}$** | **$0.65\ \mathrm{dB}$** | **Only design passing all three hard constraints** |

Forcing a deep $1\ \mathrm{kHz}$ null across a $4\ \mathrm{cm}$ headrest pair inevitably blows up sensor self-noise. Pulling the passenger headrest mic across the synchronous A2B bus as a high-SNR crosstalk reference—and gating adaptation via a power-ratio double-talk detector—delivers high isolation, positive WNG, and clean near-end speech simultaneously.

In the ICC acoustic path ([E11-22](#e11-22)), forward added delay equals $\Delta_{\mathrm{Rx}}=(t_{\mathrm{DSP}}+t_{\mathrm{spk\to ear}})-t_{\mathrm{dir}}$. A $12\ \mathrm{ms}$ short-FIR chain yields $\Delta_{\mathrm{Rx}}=8\ \mathrm{ms}<15\ \mathrm{ms}$, while a $26\ \mathrm{ms}$ lookahead neural chain hits $22\ \mathrm{ms}$ and fails. With $-18\ \mathrm{dB}$ feedback attenuation and a $6\ \mathrm{dB}$ stability margin, maximum safe reinforcement gain is $12.0\ \mathrm{dB}$.

![Figure 162: Four-dimensional hard-constraint envelope and engineering selection funnel across seven hardware form factors](../figures_en/fig162_product_envelope_funnel.png)

Figure 162 maps aperture, latency ceiling, and power across seven hardware form factors, with bubble area scaling monotonically with power. Hearing aids ($\approx 2\ \mathrm{mW}$) and TWS/smart glasses ($\approx 25\ \mathrm{mW}$) sit at the bottom left, while IoT nodes and smart speakers ($\approx 3\ \mathrm{W}$) occupy the upper middle. Multi-mic smartphones ($\approx 15\ \mathrm{cm}$ aperture, $40\ \mathrm{ms}$ uplink latency, $\approx 120\ \mathrm{mW}$, 3GPP VoNR) bridge the center-right toward conference bars ($\approx 15\ \mathrm{W}$) and automotive cabins ($>100\ \mathrm{cm}$, $\approx 5\ \mathrm{W}$, **ITU-T P.1150**). Panel (b) screens candidates sequentially by aperture, latency, power, and certification.

> **Conference Bar #1 Decision (Step 3)**: Lands in the right-middle zone of Figure 162: $36\ \mathrm{cm}$ aperture, $30\ \mathrm{ms}$ uplink DSP, $15\ \mathrm{W}$ passive cooling, and enterprise room certification. Before freezing the architecture, audition real multi-degradation, dead-mic healing, extreme ego-noise, and full-duplex barge-in boundaries in the **G09 / G14 / G15 Real-Audio Clinic** below, and verify the critical path in the [End-to-End Pipeline Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en).

<a id="clinic-ch11-v3"></a>

#### Capstone Real-Audio Clinic: Dead-Mic Healing, Extreme Ego-Noise, and Full-Duplex Barge-In (G09 / G14 / G15)

Every architecture blueprint must ultimately pass human listening on real physical recordings. This section embeds three zero-synthetic, zero-oracle **16 kHz capstone listening groups** (10 real WAV tracks plus 10 aligned waveform-spectrogram plots) covering the three toughest industrial failure regimes: multi-degradation and dead-mic faults (**G09**), drone/robot ego-noise (**G14**), and full-duplex Speech LLM self-barge-in versus OA fidelity (**G15**). Full hashes, upstream URLs, and licenses are recorded in the [measured metrics index](../assets/real_audio_clinic_v3/MANIFEST.json) and [attribution notice](../assets/real_audio_clinic_v3/NOTICE.txt). Lower headphone volume first; clips inside each group share one common export gain for fair loudness comparison.

<a id="clinic-g09"></a>

##### Listening Group G09: Real Multi-Degradation and Blind MSC Dead-Mic Self-Healing (4 Tracks)

This group pairs authentic real-device composite degradation (INTERSPEECH 2025 URGENT Challenge official demo input and enhanced output, `3.98 s`) with a physical 4-mic open-circuit fault (RealMAN moving office speech plus DEMAND meeting noise with Ch0 zeroed, `3.45 s`, group gain `1.52`):

| Listening Track (G09, 16 kHz) | Measured SRMR / Level (RMS / Peak) | Blind Diagnostic & Audible Evidence |
|---|---|---|
| 1. [URGENT 2025 Official Real Degraded Input](../assets/real_audio_clinic_v3/audio/g09_urgent25_degraded_in.wav) | **`13.91 dB`** (`-15.00 / -2.39 dBFS`) | Authentic composite degradation (noise, bandwidth limit, distortion) with muffled speech |
| 2. [URGENT 2025 Official Enhanced Output](../assets/real_audio_clinic_v3/audio/g09_urgent25_enhanced_out.wav) | **`18.88 dB`** (`-18.12 / -1.00 dBFS`) | Paired universal enhancement output lifting SRMR clarity by `+4.97 dB` and restoring intelligibility |
| 3. [Dead Ch0 Mic Under Stale 4-Mic MVDR Weights](../assets/real_audio_clinic_v3/audio/g09_bad_mic_stale_mvdr.wav) | **`10.89 dB`** (`-18.40 / -2.39 dBFS`) | Open-circuit Ch0 breaks the distortionless constraint under stale weights, hurting speech and raising residual noise |
| 4. [Blind MSC Bad-Mic Rejection -> 3-Mic Self-Healing](../assets/real_audio_clinic_v3/audio/g09_bad_mic_msc_healed.wav) | **`11.20 dB`** (`-19.34 / -3.13 dBFS`) | Blind per-channel mean MSC `[0.000, 0.175, 0.208, 0.179]` drops Ch0 and recomputes healthy `[1, 2, 3]` MVDR |

![G09 URGENT 2025 real degraded input waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g09_urgent25_degraded_in.webp)

![G09 URGENT 2025 official enhanced output waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g09_urgent25_enhanced_out.webp)

![G09 dead Ch0 mic under stale MVDR weights waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g09_bad_mic_stale_mvdr.webp)

![G09 blind MSC bad-mic rejection healthy 3-mic self-healing waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g09_bad_mic_msc_healed.webp)

<a id="clinic-g14"></a>

##### Listening Group G14: Embodied Robot and Drone Extreme Ego-Noise (3 Tracks, Plan 8)

Drawn directly from the Inria **DREGON** onboard 8-mic quadrotor free-flight hover corpus (`room1`, downsampled from 44.1 kHz to 16 kHz, `4.50 s`, group gain `8.14`), these tracks prove why static frozen covariance fails under drifting rotor harmonics in Plan 8:

| Listening Track (G14, 16 kHz) | RMS Delta vs. Raw / Level | SRMR Clarity & Physical Breakdown |
|---|---|---|
| 1. [DREGON 8-Mic Drone Hover Raw Reference Mic](../assets/real_audio_clinic_v3/audio/g14_dregon_8ch_raw.wav) | `0.00 dB` baseline (`-19.83 / -1.00 dBFS`) | `15.81 dB`; intense drifting rotor harmonics and broadband wash dominate the extreme low-SNR capture |
| 2. [Static Noise-Covariance MVDR (Initial 0.5 s Freeze)](../assets/real_audio_clinic_v3/audio/g14_dregon_static_mvdr.wav) | **`-0.05 dB`** (`-19.88 / -1.15 dBFS`) | `16.02 dB`; tiny RPM fluctuations slide rotor harmonics out of frozen nulls, leaving static MVDR ineffective |
| 3. [Blind Time-Varying Covariance MVDR (SPP Tracking)](../assets/real_audio_clinic_v3/audio/g14_dregon_timevarying_mvdr.wav) | **`-0.95 dB`** (`-20.78 / -2.64 dBFS`) | `15.16 dB`; framewise blind SPP tracking (`alpha=0.92`, `diag_load=0.03`) follows drifting rotor spatial structure and suppresses ego-noise |

![G14 DREGON 8-mic drone hover raw reference mic waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_8ch_raw.webp)

![G14 static noise-covariance MVDR drifting rotor leakage waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_static_mvdr.webp)

![G14 blind time-varying covariance MVDR tracking rotor ego-noise waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g14_dregon_timevarying_mvdr.webp)

<a id="clinic-g15"></a>

##### Listening Group G15: Full-Duplex Speech LLM Anti-Self-Barge-In and OA Fidelity (3 Tracks, Plan 9)

Sourced from Microsoft **AEC-Challenge** real-device dense double-talk recordings (paired near-end mic and far-end loopback, `6.00 s`, far-end active ratio `30.0%`, group gain `1.40`), this group contrasts raw self-triggering, blind AEC plus OA-protected gating, and over-aggressive gating in Plan 9:

| Listening Track (G15, 16 kHz) | Blind Linear ERLE / Active Retention | Level & Full-Duplex Audible Breakdown |
|---|---|---|
| 1. [Raw Mic Without AEC (Self-Barge-In Risk)](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav) | Unprocessed baseline | `-19.76 / -1.00 dBFS`; uncancelled playback feeds downstream VAD directly, risking self-barge-in loops |
| 2. [Blind 160 ms AEC + Anti-Self-Barge-In Gate + OA (0.16)](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav) | **`+2.56 dB`** / **`56.3%`** retained | `-21.38 / -3.12 dBFS`; 20-partition linear blind AEC (`44.5%` DT throttle) plus energy/flatness gate, `0.16` OA floor, and 10-frame hangover blocks self-triggers while preserving onsets |
| 3. [Over-Aggressive Hard Gate (0.02 Floor / 2-Frame Hangover)](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav) | **`+2.56 dB`** / drops to **`37.4%`** | `-21.96 / -3.12 dBFS`; same linear AEC followed by a harsh hard gate silences noise but chops nearly a fifth of active barge-in frames, onsets, and paralinguistics |

![G15 raw mic without AEC self-barge-in risk waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_fullduplex_raw_mic.webp)

![G15 blind 160 ms AEC plus 0.16 OA anti-self-barge-in gate waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_aec_plus_oa_bargein_gate.webp)

![G15 over-aggressive hard gate clipping onsets and paralinguistics waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_over_aggressive_gate_hurt.webp)

> **Hands-On Follow-Up**: After auditioning all three clinics, open the [End-to-End Pipeline Latency Lab](../assets/readme/lab/pipeline-lab.html?lang=en) to budget Plan 9 full-duplex stages, and run [`toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) alongside [`toy17_causal_streaming_cache.py`](../micro_toys/toy17_causal_streaming_cache.py) to test xruns, SRO drift, and streaming cache parity.

<a name="sec-11-5"></a>

### 11.5 Turning Candidate Designs into Verifiable Specifications and Joint Acceptance

<a name="sec-11-5-1"></a>

#### 11.5.1 Specification Checklist, Objective Sound Fields, and Subjective Blind Listening

To compare candidate architectures fairly at one review table, lock nine falsifiable specification items up front:

| Specification Item | Quantitative Details Required |
|---|---|
| Task | I/O format, target source count, and whether session-long identity continuity is required |
| Geometry | Mic coordinates, mechanical tolerances, port-occlusion profile, and operating frequency band |
| Acoustic scene | Distance, azimuth/elevation, $T_{60}$, noise spectrum, playback level, and motion profile |
| Signal chain | Module cascade order, reference tap points, bypass switches, and double-talk control signals |
| Resources | On-target $\mathrm{RTF}_{\mathrm{cpu}}$, frame-time distribution, peak memory, and average/peak power |
| Cost | Target-volume BOM, factory calibration time, fixture amortization, and certification fees listed separately |
| Latency | Five critical-path terms: lookahead, buffering, compute, scheduling, and decoding |
| Metrics | Objective task metrics, subjective blind-listening protocol, confidence intervals, and sample size |
| Fallbacks | Degradation policies for mic failure/occlusion, low-confidence DOA, network loss, and CPU overload |

Build and screen modules incrementally: validate a minimal runnable baseline first, then add one module at a time under matched-input ablation. For statistically coupled pairs such as WPE and MVDR, run a full $2\times 2$ toggle matrix (see [E11-12](#e11-12)). Remember that library names never certify product readiness. PortAudio handles capture, not cross-device synchronization; ONNX Runtime executes inference, not training objectives; `pyroomacoustics` prototypes rooms, not real-time embedded latency; and WebRTC AEC3 parameters are not universal defaults (see [Chapter 10 §10.6.1](10_engineering-practice.md#sec-10-6-1)).

**Objective lab sound-field playback: why four-speaker single-point equalization breaks multi-mic testing.** Two ETSI standards serve fundamentally different purposes. **ETSI ES 202 396-1** equalizes power spectra at one point (the two ears of a Head and Torso Simulator, HATS). That reproduces single-mic loudness and spectral tilt, yet destroys the spatial coherence matrix that multi-mic arrays rely on.

Modern multi-mic conference certification therefore uses **ETSI TS 103 224**, which equalizes an 8-loudspeaker 3D sound-field ring jointly across a spatial microphone grid to preserve realistic diffuse coherence. Scoring then follows **ETSI TS 103 106** (`3QUEST`) to report three separate MOS dimensions (`S-MOS`, `N-MOS`, and `G-MOS`). Specific commercial thresholds for Teams, CarPlay, Android Auto, and wake-word programs are tracked in the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions).

**Closing the loop: subjective blind listening (ITU-T P.835 / MUSHRA / ABX) with objective metrics.** Objective scores (`SI-SDR`, `STOI`, `POLQA`, `DNSMOS`, `WER`) excel at daily automated regression. Yet neural artifacts, muffled consonants, double-talk dropouts, and noise-floor pumping often create a gap where objective scores rise while human listeners cringe. Before production freeze, run formal double-blind listening tests where neither listeners nor test operators know system labels and clip orders are randomized:

| Blind-Listening Paradigm | Core Procedure & Scale | Best Decision Use Case | Quality-Control Floor |
|---|---|---|---|
| **ITU-T P.835** (3D speech-enhancement focus) | Listeners audition each clip **three separate times** on 1–5 scales for speech distortion (`SIG`), background intrusiveness (`BAK`), and overall quality (`OVRL`) | Comparing NS, dereverberation, and AEC post-filters; catches aggressive denoisers that muffle speech | Include clean and unprocessed anchors; typically $\ge 24$ qualified listeners per condition |
| **MUSHRA** (ITU-R BS.1534) | 0–100 continuous sliders comparing candidate systems side by side with an **explicit reference**, a **hidden reference**, and a $3.5\ \mathrm{kHz}$ low-pass anchor | High-resolution timbre comparisons among top-tier beamformers or spatial renderers | Exclude listeners who rate the hidden reference below 90 per protocol |
| **ABX / Forced-Choice Blind Test** | Present clips A, B, and X (randomly drawn from A or B); listeners identify X or pick the cleaner clip | Verifying whether WPE or bit-width quantization creates audible differences, or breaking two-system ties | Compute exact binomial $p$-values to avoid small-sample luck |

**Four rules for joint objective-subjective acceptance**: (1) Use automated objective metrics (`WER`, `ERLE`, `3QUEST`, `DNSMOS`, $\mathrm{RTF}_{\mathrm{cpu}}$) for daily engineering screening. (2) Once candidates narrow to 2–3 finalists, run double-blind **ITU-T P.835** or **MUSHRA** testing; veto any candidate whose `DNSMOS` rises while human `SIG` drops or `WER` worsens. (3) Span quiet near-talk, reverberant far-talk, double-talk barge-in, and nonstationary transients rather than cherry-picking pleasant clips. (4) Check the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#3-itu-t-and-industry-acoustic-standards-tracker-2026-editions) for current editions of `P.835`, `P.863 POLQA`, `P.808`, and `P.340`.

The table below aligns all major textbook acceptance metrics by reference requirement and common pitfalls:

| Metric Family | Representative Metrics & Standards | Reference Required? | Core Question Tested | Common Misuse |
|---|---|---|---|---|
| Quality & intelligibility | `POLQA / STOI / DNSMOS` ([§10.5](10_engineering-practice.md#sec-10-5)) | First two need aligned clean reference; `DNSMOS` is reference-free | Speech distortion, intelligibility, single-stream feel | Treating `DNSMOS` as human truth; ignoring consonant loss that raises WER |
| Human blind listening | `ITU-T P.835`, `MUSHRA`, `ABX` | P.835 needs no clean reference; MUSHRA uses explicit/hidden references | Naturalness, artifacts, double-talk smoothness, fine timbre | Unblinded team listening, missing hidden-ref screening, underpowered pools |
| Multi-mic noisy calling | `ETSI TS 103 224` + `3QUEST` (`S/N/G-MOS`) | Needs calibrated 8-speaker field & HATS; no clean wave | Combined speech & noise behavior in spatially coherent fields | Substituting single-point `ES 202 396-1`; collapsing three MOS scores |
| Echo & full-duplex | `G.122 TCL_w`, `ERL / ERLE`, `ITU-T P.340` | Needs synchronized far-end drive and near-end test clips | Enclosure coupling loss, algorithm attenuation, double-talk class | Mixing hardware `ERL` with algorithm `ERLE`; testing single-talk only |
| ASR & multi-talker ID | `WER / ORC-WER / cpWER / sa-WER / tcpWER` | Needs frozen transcripts, utterance bounds, and word timestamps | Word accuracy, slot continuity, speaker attribution | Splitting references to soften `ORC-WER`; pooling scenes to hide failures |
| Array physics & real-time | `WNG / DI / LCR`; $\mathrm{RTF}_{\mathrm{cpu}}$, end-to-end `p99` | Known manifold or synchronized hardware logs | Self-noise margin, zone isolation, frame deadlines, tail latency | Using mean $\mathrm{RTF}_{\mathrm{cpu}}<1$ for frame deadlines; dropping timeouts from denominator |

**Real-recording check: how a passing full-clip average hides local failures.** Examine real public recording R01 from Chapter 2—a $16\ \mathrm{kHz}$, $10\ \mathrm{s}$, 16-mic synchronous stream-noise clip from the [DEMAND dataset](https://zenodo.org/records/1227121) (see [R01 notes](../codes/chapters/ch02/real_audio/README.md)). Under independent noise across 16 channels, equal-weight averaging should reduce output power to $1/16$ of the per-mic average. Letting $E_y$ be the integer sum of squares of the array mean over window $\mathcal I$ and $E_x$ be the 16-channel raw sum of squares, the measured excess over the independent prediction is $10\log_{10}(16^2 E_y/E_x)$.

Suppose a specification caps this excess at $6\ \mathrm{dB}$. Pooled over the full $10\ \mathrm{s}$ clip, $256 E_y/E_x\approx 2.64$, giving **$4.21\ \mathrm{dB}$**—an apparent pass. Splitting the clip into ten non-overlapping $1\ \mathrm{s}$ windows tells another story: Window 1 hits **$9.40\ \mathrm{dB}$**, followed by $8.93\ \mathrm{dB}$ and $8.82\ \mathrm{dB}$ in Windows 2 and 3. Strong low-frequency spatial coherence in the opening $3\ \mathrm{s}$ caused noise to sum in phase, only to be averaged away by the trailing $7\ \mathrm{s}$. Reproduce this check with:

```bash
.venv/bin/python -m codes.chapters.ch02.examples.prepare_real_recordings --check
```

<a name="sec-11-5-2"></a>

#### 11.5.2 Complete Decision Walkthrough: Continuous Transcription of Unenrolled Talkers

Here is how qualitative design principles become a strict row-by-row screening sheet. A conference room hosts 2–6 unenrolled talkers entering and leaving freely, with at most 2 simultaneous speakers. Downstream ASR must transcribe all spoken content continuously without dropping overlapping talkers:

| Constraint or Evidence | Single Mask Beamformer | Two-Slot CSS | Enrolled-Voiceprint TSE | Stage Decision |
|---|---|---|---|---|
| Preserve both overlapping talkers | Single stream drops one talker (fail) | Two slots carry up to two concurrent voices (pass) | Extracts one target only (fail) | Retain two-slot CSS |
| Dynamic 2–6 total talkers | Cannot preserve full set | Talkers time-share two slots; must audit chunk swaps | No enrollment profiles available (eliminated) | Log CSS slot-management risk |
| Long streaming & latency | Frame-by-frame streaming | Must report chunk size, lookahead, stitching, and resets | Eliminated by task constraint | Add CSS latency & stitching tests |
| ASR & resource evidence | Keep as low-cost zero-swap control baseline | Score raw slots with ORC-WER; require on-target p99, $\mathrm{RTF}_{\mathrm{cpu}}$, and net gain | Excluded from performance comparison | Adopt CSS only if measured net gain passes |

Three insights stand out. First, slot count is set by **peak concurrent talkers (2)**, not total room headcount (6). Second, keep the single-stream beamformer as a control baseline even though it fails overlap coverage, so you can measure CSS's true latency and artifact overhead. Third, if downstream switches to single-stream Serialized Output Training (SOT), the feasible architecture set changes completely.

<a name="sec-11-5-3"></a>

#### 11.5.3 Hard Constraints Must Separate Pass, Fail, and Undetermined [★★ Advanced]

Quantitative verification separates deterministic worst-case ceilings from probabilistic quantile bounds. For example, $\mathrm{p99}\le 150\ \mathrm{ms}$ means per-session violation probability $p=P(L>150\ \mathrm{ms})\le 1\%$. Timed-out or stalled requests count as $+\infty$ latency and remain in the denominator (see [E11-04](#e11-04)). Corrupted instrumentation logs must be flagged as missing and retested.

Given a metric interval $[\ell,u]$ (calibration envelope or confidence interval), upper-bound ($v\le b$) and lower-bound ($v\ge a$) constraints both use three-state grading:

$$
\begin{aligned}
\mathcal{V}_{\le}([\ell, u], b) &= \begin{cases}
\text{Pass}, & u \le b, \\
\text{Fail}, & \ell > b, \\
\text{Undetermined}, & \ell \le b < u \text{ or missing},
\end{cases} \\
\mathcal{V}_{\ge}([\ell, u], a) &= \begin{cases}
\text{Pass}, & \ell \ge a, \\
\text{Fail}, & u < a, \\
\text{Undetermined}, & \ell < a \le u \text{ or missing}.
\end{cases}
\end{aligned}\tag{11-2}
$$

Eq. (11-2) is uncompromising: an upper limit passes only when the worst upper endpoint satisfies $u\le b$, and fails once even the best endpoint exceeds $\ell>b$. Lower limits mirror this rule. Any straddling interval or missing hardware test stays honestly marked "Undetermined." Under multiple hard constraints, one Fail eliminates the candidate, and every gate must read Pass to ship.

For $k$ violations across $n$ independent, identically distributed (i.i.d.) sessions under a binomial model, use **exact binomial upper bounds** for release gates (and Bonferroni joint coverage), and the **Wilson score bound** for quick daily estimates:

1. **Exact binomial bound for zero failures ($k=0$)**: Setting the zero-failure probability $(1-p_{\mathrm U})^n=\alpha$ ($\alpha=0.05$ for one-sided $95\%$ confidence) yields the upper bound and minimum trial count to certify $p_{\mathrm U}\le p_0$:

$$
\begin{aligned}
p_{\mathrm{U}} &= 1 - \alpha^{1/n}, \\
p_{\mathrm{U}} \le p_0 &\Longleftrightarrow
  n \ge \left\lceil \frac{\ln\alpha}{\ln(1 - p_0)} \right\rceil.
\end{aligned}\tag{11-3}
$$

Twenty zero-failure runs still leave a $13.9\%$ one-sided $95\%$ risk upper bound. Proving $p_{\mathrm U}\le 1\%$ requires at least $n=299$ independent zero-failure sessions (see [E11-08](#e11-08)).

2. **Exact Clopper–Pearson bound for general failures ($0\le k<n$)**: Linking the binomial lower tail to the Beta quantile gives the exact one-sided upper bound ($1$ when $k=n$):

$$
\begin{aligned}
\sum_{i=0}^{k}\binom{n}{i}p_{\mathrm{U,CP}}^i(1 - p_{\mathrm{U,CP}})^{n-i}
  &= 1 - I_{p_{\mathrm{U,CP}}}(k + 1,\, n - k) = \alpha, \\
p_{\mathrm{U,CP}}
  &= \mathrm{Beta}^{-1}(1 - \alpha;\, k + 1,\, n - k).
\end{aligned}\tag{11-4}
$$

At $n=100, k=1$ (exactly $1\%$ empirical rate), $\alpha=0.05$ yields $p_{\mathrm{U,CP}}\approx 4.66\%$, which still grades as "Undetermined" against a $1\%$ limit under Eq. (11-2).

3. **Closed-form approximation: Wilson score upper bound**: Solving $(\hat p-p)/\sqrt{p(1-p)/n}=-z$ while keeping the unknown true variance ($z\approx 1.64$ for one-sided $95\%$; $z\approx 1.96$ for two-sided $95\%$) gives the upper root:

$$
\begin{aligned}
s_z &= z\sqrt{\frac{\hat{p}(1 - \hat{p})}{n}
  + \frac{z^2}{4n^2}}, \\
p_{\mathrm{U,Wilson}} &=
  \frac{\hat{p} + z^2/(2n) + s_z}{1 + z^2/n}.
\end{aligned}\tag{11-5}
$$

When $k=0$, Eq. (11-5) stays strictly positive at $z^2/(n+z^2)$ (about $1.88\%$ for $n=200$, two-sided $z=1.96$), avoiding the zero-width collapse of naive Wald intervals. For $n=100, k=1$, one-sided Wilson gives about $4.36\%$, slightly looser than the exact $4.66\%$. Because Wilson coverage is asymptotic, reserve exact binomial bounds for small-sample Bonferroni release gates. Never treat 1,000 correlated consecutive audio frames from one clip as 1,000 independent sessions.

<a name="sec-11-5-4"></a>

#### 11.5.4 Qualified Candidates Still Rarely Have One Unique Winner [★★ Advanced]

After passing all hard constraints, surviving designs usually trade WER against latency and power. Converting all $M$ metrics to "lower is better," candidate **A dominates C** when:

$$
\begin{aligned}
f_j(A) &\le f_j(C), \qquad \forall\, j \in \{1, \dots, M\}, \\
f_k(A) &< f_k(C), \qquad \exists\, k \in \{1, \dots, M\}.
\end{aligned}\tag{11-6}
$$

Removing all dominated designs leaves the **Pareto non-dominated frontier**. To collapse the frontier into one scalar score, freeze reference scales $s_j>0$ and weights $w_j\ge 0$ ($\sum w_j=1$) *before* viewing test results, forming a dimensionless linear weighted cost:

$$
\begin{aligned}
J_{\vec w}(x) &= \sum_{j=1}^{M} w_j \frac{f_j(x)}{s_j}, \\
J_w(x) &= w\,\frac{\operatorname{WER}(x)}{s_{\mathrm{WER}}}
  + (1 - w)\,\frac{L(x)}{s_L} \quad (0 \le w \le 1).
\end{aligned}\tag{11-7}
$$

Geometrically, linear weighting sweeps a straight line toward the candidate hull, so it skips balanced designs tucked inside non-convex pockets. On normalized points $A(0,1)$, $B(3/5,3/5)$, and $C(1,0)$, no weight $w\in[0,1]$ can ever select $B$. Expanding an L-shaped box outward from an ideal point $\vec z^\star$—the **weighted Chebyshev worst-term criterion**—reaches every non-convex Pareto point cleanly:

$$
\begin{aligned}
J_{\mathrm{Cheb}}(x;\, \vec w, \vec z^\star)
  &= \max_{1 \le j \le M} w_j\,\frac{f_j(x) - z_j^\star}{s_j}, \\
x^\star &= \arg\min_{x \in \mathcal{F}}
  \max_{1 \le j \le M} w_j\,\frac{f_j(x) - z_j^\star}{s_j}.
\end{aligned}\tag{11-8}
$$

With equal weights $w_1=w_2=1/2$, $\vec z^\star=(0,0)$, and $s_j=1$, candidate $B$ scores $J_{\mathrm{Cheb}}(B)=0.30$, strictly beating $0.50$ for both $A$ and $C$.

![Figure 41: Check hard constraints first, then compare non-dominated candidates](../figures_en/fig41_selection_pareto.png)

*Figure 41: (a) Hard-gate elimination and discrete Pareto frontier for [E11-10](#e11-10): high-latency D ($160\ \mathrm{ms}$) fails the red limit, C is dominated by A, and the orange dash-dot line ($w=4/7$) ties surviving A and B. (b) Non-convex pocket $B(3/5,3/5)$ is bridged over by the red dashed linear tangent yet hit first by the dark-green Chebyshev L-shaped contour.*

<a name="sec-11-5-5"></a>

#### 11.5.5 Freeze Evaluation Composition and Check Module Interactions [★★ Advanced]

Fair comparisons require identical audio, transcripts, and tokenization across candidates. Changing quiet-versus-noisy word proportions between candidates triggers **Simpson's reversal**. Below, candidate B beats A by 2 percentage points in *every* scene, yet pooling shows a misleading $26\% > 12\%$ because $90\%$ of B's words came from noisy scenes:

| Candidate & Scene | Ref Words | Errors | Scene WER | Pooled Overall WER | Equal-Weight Stratified ($\omega_1=\omega_2=0.5$) |
|---|---:|---:|---:|---:|---:|
| A, quiet / noisy | 900 / 100 | 90 / 30 | 10% / 30% | $12\%$ | $20\%$ |
| B, quiet / noisy | 100 / 900 | 8 / 252 | 8% / 28% | $26\%$ | $18\%$ |

Therefore, aggregate stratified metrics across all candidates using one pre-locked weight vector $\vec\omega$:

$$
\begin{aligned}
e_{\mathrm{mix}}(x) &= \sum_{j=1}^{J} \omega_j e_j(x), \\
\omega_j &\ge 0, \qquad \sum_{j=1}^{J} \omega_j = 1.
\end{aligned}\tag{11-9}
$$

Word-pooled micro-averaging sets $\omega_j$ to each scene's reference-word share, while macro-averaging uses equal weights; always state which convention you report (see [E11-03](#e11-03)). Follow three additional statistical safeguards: (1) On bounded scales $[a,b]$ (such as 1–5 MOS), impute missing scores only with endpoints $a,b$ to bound deterministic extremes. (2) Guarantee joint confidence $1-\alpha$ across $J$ scenes via Bonferroni splitting $\alpha_j=\alpha/J$ paired with exact binomial bounds (see [E11-11](#e11-11)). (3) Freeze development tuning before running the blind test set once for sign-off.

<a name="sec-11-5-6"></a>

#### 11.5.6 Comparing Candidates When Deployment Mix Is Unknown [★★ Advanced]

Before shipping a new product, exact field scene shares are often unknown and bounded only by a range $\mathcal W$ (for two scenes, share $q\in[q_-,q_+]$ gives $J(x;q)=qe_1(x)+(1-q)e_2(x)$). Guard against composition shifts via **bounded worst-case risk $R(x)$** or **per-scene minimax risk $S(x)$**:

$$
\begin{aligned}
R(x) &= \max_{\vec\omega \in \mathcal{W}}
  \sum_{j=1}^{J} \omega_j e_j(x) \\
&\underset{J=2}{=}\;
  \max\!\left\{J(x; q_-),\, J(x; q_+)\right\}, \\
S(x) &= \max_{1 \le j \le J} e_j(x).
\end{aligned}\tag{11-10}
$$

Figure 59 tests our 3-tap and 9-tap FIR filters across single-tone (S) and dual-tone (D) scenes to illustrate ranking reversal (full derivation and WAV checks in [E11-18](#e11-18)). In Scene S, the 9-tap aligned NMSE ($\approx 3.9\times 10^{-4}$) crushes 3-tap ($0.220$). In Scene D, 9-tap jumps to $0.315$ while 3-tap stays at $0.115$. The two lines cross at $q\approx 0.48$. Across the uncertainty band $q\in[0.25, 0.75]$, 3-tap caps worst-case risk at $0.194$ versus $0.237$ for 9-tap, making 3-tap the robust winner.

![Figure 59: Ranking reversal of the same FIR filters across target spectra and scene mixtures](../figures_en/fig59_selection_scenarios.png)

*Figure 59: (a) Aligned linear PCM NMSE of 3-tap and 9-tap FIR filters across Scenes S and D (white diamonds show exact analytic values). (b) Weighted score versus Scene-S share $q$, comparing worst-case endpoints across the shaded uncertainty band $[0.25,0.75]$.*

> **Scope and Reproducibility Note**: Figures 42, 59, and 74 use deterministic waveforms to isolate selection-rule math from random variance; validate real product choices on target hardware and speech corpora. Reproduce all chapter experiments via `.venv/bin/python -m codes.chapters.ch11.chapter11_experiments`, and check audio manifests in the [Exercises and Audio Research Guide](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

<a name="sec-11-5-7"></a>

#### 11.5.7 Store Scoring Events and Numerical Scores Separately

Automated harnesses must separate a **valid empty hypothesis** (the pipeline ran normally, detected silence, and incurred deletion errors on every reference word) from a **crash, malformed payload, or scorer exception** (no valid count was produced; never write `errors = 0` in an exception handler). Log event status and error counts in distinct fields (see [E11-19](#e11-19)). Whenever reporting WER over the scored subset, disclose both **session coverage** and **reference-word coverage** alongside it. If the protocol requires full coverage, any missing session disqualifies the candidate from full-set ranking.

<a name="sec-11-5-8"></a>

#### 11.5.8 Separating Acoustic Noise Gains from Hardware Hard Constraints

When benchmarking beamformers, lock both the true noise covariance $\mathbf R_{nn}$ and the allowed steering error. Keep three physical noise models separate: WNG measures spatially white self-noise $\mathbf I$, diffuse DI measures a 3D isotropic field $\mathbf\Gamma$, and real rooms mix directional interferers with modest self-noise in $\mathbf R_{nn}$.

Figure 74 evaluates a 3-mic ULA ($d=4\ \mathrm{cm}, f=1\ \mathrm{kHz}$) steered nominally to $0^\circ$ while the true talker sits at $5^\circ$ and a strong interferer sits at $20^\circ$. It compares DS against MVDR at relative loadings $\alpha_{\mathrm{dl}}=0, 0.1, 1$ under three hard gates: $\mathrm{WNG}\ge 0\ \mathrm{dB}$, target response deviation $\delta_H=|\vec w^H\vec a_5-1|\le 0.03$, and system latency $\le 150\ \mathrm{ms}$ (full derivation and wideband FIR check in [E11-20](#e11-20)).

![Figure 74: Judging physical gains, acoustic hard gates, and device evidence separately](../figures_en/fig74_selection_evidence.png)

*Figure 74: Acoustic hard-gate screening and diffuse DI for four narrowband beamformers under $5^\circ$ steering mismatch. (a) Output noise power and mismatched total NMSE. (b) Complex target deviation $\delta_H$ vs. the $0.03$ limit. (c) WNG vs. the $0\ \mathrm{dB}$ floor. (d) Diffuse DI and three-state device verdict.*

| Candidate Beamformer | WNG (dB) | Deviation $\delta_H$ | Diffuse DI (dB) | Total NMSE | Acoustic / Device Verdict |
|---|---:|---:|---:|---:|---|
| DS | $+4.77$ | $0.001$ | $+0.51$ | $0.962$ | Pass / Undetermined (no latency) |
| MVDR ($\alpha_{\mathrm{dl}}=0$) | $-8.43$ | $0.234$ | $-4.75$ | $0.130$ | Fail / Fail |
| MVDR ($\alpha_{\mathrm{dl}}=0.1$) | $-3.96$ | $0.134$ | $-1.94$ | $0.257$ | Fail / Fail |
| MVDR ($\alpha_{\mathrm{dl}}=1$) | $+3.73$ | $0.028$ | $+0.38$ | $0.768$ | Pass / Undetermined (no latency) |

Unloaded MVDR ($\alpha_{\mathrm{dl}}=0$) achieves the lowest output noise power yet fails both acoustic gates under $5^\circ$ mismatch ($\delta_H=0.234$, WNG $=-8.43\ \mathrm{dB}$). Only DS and $\alpha_{\mathrm{dl}}=1$ pass acoustic screening, with $\alpha_{\mathrm{dl}}=1$ delivering lower total NMSE to advance into wideband testing (for broken-mic subarray recalculation, see [E10-26](10_engineering-practice.md#e10-26)). Both remain "Undetermined" at the device level until end-to-end latency is measured on hardware.

<a name="sec-11-5-9"></a>

#### 11.5.9 Four-Tier OTA Regression Gates and Conference Bar #1 Final Sign-Off

Operationalize these tools across four release gates, keeping development-tuning sets strictly isolated from frozen blind release sets:

| Acceptance Tier | Core Test Matrix & Coverage | Statistical & Evidence Protocol | Gate Action |
|---|---|---|---|
| 1. Bench electrical & unit tests | Clock sync & $\rho_{\mathrm{sro}}$, critical-path p50/p95/p99, $\mathrm{RTF}_{\mathrm{cpu}}$/RAM/power, single-mic fault injection | Fixed stress corpus; keep timeouts in denominator | Block merge on any real-time, latency, or memory failure |
| 2. Hemi-anechoic sound-field cert | ETSI TS 103 224 8-speaker field + `3QUEST`, G.122 $\mathrm{TCL}_w$ / P.340, P.1150 delay & howling margin | Report intervals per volume step; never pool away max volume | Grade by Eq. (11-2); straddling intervals trigger retest or rework |
| 3. Field stratification & blind listening | `Distance × Azimuth × SNR × T60 × Double-Talk × Volume` matrix; one-shot blind test + **P.835 / MUSHRA** | Exact binomial + Bonferroni for joint coverage; paired sign test + human `SIG/BAK/OVRL` | Veto on objective regression or significant human `SIG` drop |
| 4. Golden-unit OTA regression | Fixed golden hardware + frozen regression audio covering false wakes, core WER, and resource drift | Poisson confidence bounds for hourly rates; preserve failure logs | Auto-trigger on every firmware/model OTA; $<100\%$ coverage blocks release |

> **Conference Bar #1 Final Sign-Off (Step 4)**: After clearing all four tiers, the shipping baseline locks as an **8-mic $36\ \mathrm{cm}$ wall-mounted dual-subarray linear bar + unified TDM sync + 8-channel PBFDAF-AEC + ablated light MIMO-WPE (prediction delay $\Delta=3$ frames) + trace-relative loaded ($\alpha_{\mathrm{dl}}=0.3$) wideband MVDR + single-channel light RES/NS/CNG**. Bench uplink DSP `p99` settles at $29\ \mathrm{ms}$ (under the $35\ \mathrm{ms}$ ceiling). Eight-speaker hemi-anechoic and double-talk certifications pass. Field blind-set WER drops substantially versus single-mic pickup, and **ITU-T P.835** blind listening clears `SIG`, `BAK`, and `OVRL` targets—closing the loop from six intake questions to production sign-off.

**Common Acceptance Failure → First Triage Target** (for audible-symptom lookup, see [Appendix B §17.4](17_appendix-guide.md#sec-17-4) and the [Audio Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md#1-reverse-lookup-table-by-audible-symptom)):

| Acceptance Failure | First Triage Target & Verification Step | Reference |
|---|---|---|
| Full-clip average passes, but opening seconds are noisy or pop | Inspect $1\ \mathrm{s}$ short windows for coherent low-band noise, startup transients, and gasket leaks | §11.5.1 R01, [§10.2](10_engineering-practice.md#sec-10-2) |
| High lab score collapses in real rooms | Verify 8-speaker `TS 103 224` lab setup; re-measure enclosed membrane manifold | §11.4, §11.5.1, [§10.2](10_engineering-practice.md#sec-10-2) |
| Quieter sound and higher `SI-SDR`, yet worse `WER` | Check aggressive NS/RES eroding weak consonants; confirm with P.835 `SIG` blind test | §11.2 Fig. 42, §11.5.1, [§10.5](10_engineering-practice.md#sec-10-5) |
| Echo bursts or clipped speech during playback/double-talk | Audit Figure 220 cascade order, AEC reference tap, amplifier clipping, and double-talk freeze | §11.2 Fig. 220, §11.4, [§17.4](17_appendix-guide.md#sec-17-4) |
| Nulls or zone isolation collapse after seconds/minutes | Check cross-crystal $\rho_{\mathrm{sro}}$ drift, driver `xrun` drops, and faulty-mic subarray fallback | §11.2 Fig. 220, §11.4, [§10.2.1](10_engineering-practice.md#sec-10-2-1) |
| Mean $\mathrm{RTF}_{\mathrm{cpu}}<1$ yet frequent `p99` misses | Audit non-preemptive callback stalls; verify timeouts stay in denominator and check quantile formula | §11.5.3, [§10.1.2](10_engineering-practice.md#sec-10-1-2) |

<a name="sec-11-6"></a>

### 11.6 Exercises

These 22 exercises preserve their canonical numbering and split into foundational and advanced tiers. Reproduce `E11-10`–`E11-22` via `.venv/bin/python -m codes.chapters.ch11.chapter11_experiments`; `E11-01`–`E11-09` use the cross-chapter scripts noted inside each solution. Work intermediate steps by hand before checking code outputs.

| Exercise Tier | Exercise IDs | Core Training Topics |
|---|---|---|
| **Foundational Selection** | [E11-01](#e11-01)–[E11-10](#e11-10), [E11-12](#e11-12)–[E11-14](#e11-14), [E11-16](#e11-16), [E11-19](#e11-19) | Hard-gate veto, coverage & battery, macro/micro WER, p99 rules, circular aliasing, SRO sync, zero-failure bounds, sign tests, Pareto weights, $2\times 2$ interactions, FIR trade-off, interval dominance, ORC splitting, event logging |
| **★ Advanced Gates & Systems** | [E11-11](#e11-11), [E11-15](#e11-15), [E11-17](#e11-17), [E11-18](#e11-18), [E11-20](#e11-20), [E11-21](#e11-21), [E11-22](#e11-22) | Multi-scene Bonferroni gates, Poisson false-wake hours, tcpWER DP, cross-scene minimax, narrowband/wideband causal MVDR, automotive A2B multi-zone beamforming, ICC comb filtering & howling margin |

<a id="e11-01"></a>

#### E11-01: Putting Spatial Bandwidth, Synchronization, and Latency in One Selection Table

A candidate four-mic uniform linear array has spacing $d = 4\ \mathrm{cm}$ at sound speed $c = 343\ \mathrm{m/s}$ and upper voice-band target $4\ \mathrm{kHz}$. Two heterogeneous capture devices exhibit a worst-case relative SRO of $80\ \mathrm{ppm}$. The current design realigns every $5\ \mathrm{min}$, while the array tolerates at most $0.1\ \mathrm{ms}$ of inter-channel drift (ignore residual alignment error under a first-order approximation).

In the online pipeline, framing, algorithmic lookahead, feature/enhancement compute, OS scheduling, and backend decoding take $16$, $8$, $22$, $5$, and $70\ \mathrm{ms}$, respectively. Inserting a candidate speech separator in series adds $48\ \mathrm{ms}$ of lookahead and $18\ \mathrm{ms}$ of compute. The hard end-to-end latency ceiling is $150\ \mathrm{ms}$. Evaluate the feasibility of the element spacing, sync period, baseline chain, and separator-augmented chain.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-01">
<summary>Hint and Full Solution (Vol. 3 · E11-01)</summary>

- **Starting hint**: Check three hard gates independently: half-wavelength aliasing limit $c/(2d)$ against $4\ \mathrm{kHz}$, cumulative drift $\rho_{\mathrm{sro}}T$ over $5\ \mathrm{min}$ against $0.1\ \mathrm{ms}$, and summed baseline vs. separator chain latencies against $150\ \mathrm{ms}$.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-01](../solutions_en/exercises/ch11.md#e11-01)
</details>

<a id="e11-02"></a>

#### E11-02: Scoring Coverage and Battery Budget

An evaluation plan covers 10 test clips. Eight clips produce valid scores averaging $3.8$, while two fail due to runtime exceptions. Can the report claim a "full-test-set mean of $3.8$"? Which statistics must be disclosed alongside it?

In addition, the portable host runs on a $3.7\ \mathrm{V}$, $2000\ \mathrm{mAh}$ lithium cell with a combined usable-capacity, aging, and converter-efficiency derating factor of $0.8$. Measured converter output load is $0.2\ \mathrm{W}$ in standby ($10\%$ duty) and $1.2\ \mathrm{W}$ during voice processing ($90\%$ duty). Estimate average load power and expected runtime.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-02">
<summary>Hint and Full Solution (Vol. 3 · E11-02)</summary>

- **Starting hint**: Separate scored-subset mean from full-set coverage ($8/10$) and failure disclosure first, then divide usable energy ($3.7\,\mathrm{V}\times 2\,\mathrm{Ah}\times 0.8$) by duty-cycle-weighted average load power.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-02](../solutions_en/exercises/ch11.md#e11-02)
</details>

<a id="e11-03"></a>

#### E11-03: Mean of File Scores Versus Pooled Word Counts

Two scored clips sharing one tokenization protocol contain 10 and 90 reference words, with 1 and 45 total edit errors (substitutions, deletions, and insertions), respectively. Compute each file's WER, the equal-weight macro-average across files, and the pooled-word micro-average, then explain what each average measures.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-03">
<summary>Hint and Full Solution (Vol. 3 · E11-03)</summary>

- **Starting hint**: Compare equal per-file weighting against reference-word-share weighting using Eq. (11-9).
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-03](../solutions_en/exercises/ch11.md#e11-03)
</details>

<a id="e11-04"></a>

#### E11-04: Why Reporting p99 Still Requires Specifying the Quantile Formula

A sorted sample of $n = 20$ latencies reads $[1, 2, \dots, 19, 100]\ \mathrm{ms}$. Compute p50, p95, and p99 under the discrete **nearest-rank** rule—taking the 1-based $\lceil nq \rceil$-th sorted value for quantile $0 < q \le 1$—and compare against NumPy's default linear interpolation (`method="linear"`).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-04">
<summary>Hint and Full Solution (Vol. 3 · E11-04)</summary>

- **Starting hint**: Evaluate the exact rank index for both nearest-rank ceiling and linear interpolation between adjacent order statistics.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-04](../solutions_en/exercises/ch11.md#e11-04)
</details>

<a id="e11-05"></a>

#### E11-05: Omnidirectional Azimuthal Voice Terminal with Playback

A tabletop voice terminal requires $360^\circ$ horizontal coverage, barge-in wake-word detection during music playback, and single-talker voice commands up to $4\ \mathrm{kHz}$ ($c = 343\ \mathrm{m/s}$). Two circular arrays of radius $r = 4\ \mathrm{cm}$ are proposed with $M = 4$ and $M = 6$ microphones. Screen both geometries using adjacent chord length $d_{\mathrm{adjacent}} = 2r\sin(\pi/M)$ and the pair half-wavelength bound $c/(2d_{\mathrm{adjacent}})$, then list mandatory front-end blocks and two essential acoustic ablations.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-05">
<summary>Hint and Full Solution (Vol. 3 · E11-05)</summary>

- **Starting hint**: Compute adjacent chord lengths first, then pair the chosen geometry with linear AEC and playback-reference verification.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-05](../solutions_en/exercises/ch11.md#e11-05)
</details>

<a id="e11-06"></a>

#### E11-06: Multi-Participant Conference Room

A reverberant conference room experiences occasional two-talker overlaps, but the downstream call client accepts only a single audio stream and caps end-to-end latency at $150\ \mathrm{ms}$. Three candidates are tested: a single-stream adaptive beamformer ($90\ \mathrm{ms}$), beamformer + WPE ($115\ \mathrm{ms}$), and a two-stream separator ($180\ \mathrm{ms}$). On a shared 100-word recording, the first two chains incur 25 and 20 word errors, respectively; the separator has no single-stream WER because no merge protocol is defined. Screen by hard constraints first, then state when WPE pays off and what requirement shift would bring separation back into scope.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-06">
<summary>Hint and Full Solution (Vol. 3 · E11-06)</summary>

- **Starting hint**: Check interface compatibility and the $150\ \mathrm{ms}$ latency ceiling before comparing WER across surviving single-stream chains.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-06](../solutions_en/exercises/ch11.md#e11-06)
</details>

<a id="e11-07"></a>

#### E11-07: Cross-Clock-Domain Automotive Array

Four automotive microphones span two asynchronous clock domains with a $2\ \mathrm{ms}$ fixed startup offset and a constant $80\ \mathrm{ppm}$ relative SRO. Beamformer phase coherence caps **additional** clock drift between realignments at $0.1\ \mathrm{ms}$. Using $\Delta t \approx \rho_{\mathrm{sro}} T$, compare realigning every $10\ \mathrm{s}$ versus every $1\ \mathrm{s}$. Explain why beamformer weights must not be tuned yet and which physical quantities to measure first.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-07">
<summary>Hint and Full Solution (Vol. 3 · E11-07)</summary>

- **Starting hint**: Separate the fixed $2\ \mathrm{ms}$ startup offset from linear drift $\Delta t\approx\rho_{\mathrm{sro}}T$, check $T=10\ \mathrm{s}$ vs. $1\ \mathrm{s}$ against the $0.1\ \mathrm{ms}$ cap, and verify clock alignment before tuning beamformer weights.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-07](../solutions_en/exercises/ch11.md#e11-07)
</details>

<a id="e11-08"></a>

#### E11-08: How Low a Risk Can Zero Failures Prove?

Define one independent voice session as one trial, counting any deadline miss as failure. Under identical load, run $n$ pre-fixed independent trials with constant true failure probability $p$ and observe zero failures. Using §11.5.3 Eq. (11-3), compute the one-sided $95\%$ ($\alpha = 0.05$) exact binomial upper bound $p_{\mathrm{U}}$ at $n = 20, 100, 1000$, and verify the minimum zero-failure count needed for $p_{\mathrm{U}} \le 1\%$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-08">
<summary>Hint and Full Solution (Vol. 3 · E11-08)</summary>

- **Starting hint**: Substitute $\alpha=0.05$ into $p_{\mathrm{U}}=1-\alpha^{1/n}$ and solve the ceiling inequality for $p_0=0.01$.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-08](../solutions_en/exercises/ch11.md#e11-08)
</details>

<a id="e11-09"></a>

#### E11-09: Average Errors Dropped—Is the Paired Evidence Statistically Sufficient?

Across 6 independent meeting recordings (100 reference words each, identical audio and scoring rules, 100% scored), Candidate A logs $[12, 8, 20, 5, 15, 10]$ word errors while Candidate B logs $[10, 9, 14, 5, 12, 9]$. Compute both pooled WERs, absolute percentage-point reduction, and relative reduction. Then run an exact one-sided paired sign test for the pre-locked hypothesis that B beats A on non-tied sessions (assuming $1/2$ win probability per independent non-tied session under the null).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-09">
<summary>Hint and Full Solution (Vol. 3 · E11-09)</summary>

- **Starting hint**: Discard tied sessions first, count B's wins among remaining pairs, and evaluate the exact binomial tail probability.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-09](../solutions_en/exercises/ch11.md#e11-09)
</details>

<a id="e11-10"></a>

#### E11-10: After Hard Constraints, Which Candidate Is Better?

The table below lists latency, WER, and system power for four candidates under hard limits $L \le 150\ \mathrm{ms}$ and $P \le 1\ \mathrm{W}$. Find the feasible Pareto frontier via §11.5.4 Eq. (11-6). Then use Eq. (11-7) with reference scales $s_{\mathrm{WER}} = 0.20$ and $s_L = 150\ \mathrm{ms}$ to find the tie-breaking weight between surviving designs and the winner at $w = 0.5$ and $w = 0.8$.

| Candidate | Latency $L$ (ms) | WER | Power (W) |
|---|---:|---:|---:|
| A | 80 | 12% | 0.8 |
| B | 100 | 10% | 0.8 |
| C | 90 | 14% | 1.0 |
| D | 160 | 8% | 0.7 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-10">
<summary>Hint and Full Solution (Vol. 3 · E11-10)</summary>

- **Starting hint**: Screen hard specification gates and missing evidence first, then compare feasible candidates across normalized Pareto weights.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-10](../solutions_en/exercises/ch11.md#e11-10)
</details>

<a id="e11-11"></a>

#### E11-11: Passing Three Scenarios Individually Versus Claiming All Three Simultaneously

Three pre-specified scenarios each run $n_j = 100$ independent sessions with zero failures (each scenario is i.i.d. binomial, with possibly distinct true failure probabilities). Compute each per-scenario upper bound at $\alpha_j = 0.05$ and the worst-case joint coverage. Then design one-sided bounds guaranteeing **at least $95\%$ simultaneous coverage across all three scenarios**, and find the minimum per-scenario zero-failure trials needed to push all three joint bounds to $\le 1\%$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-11">
<summary>Hint and Full Solution (Vol. 3 · E11-11)</summary>

- **Starting hint**: Apply Bonferroni splitting $\alpha_j=\alpha/3$ to Eq. (11-3) and check the union bound on joint failure probability.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-11](../solutions_en/exercises/ch11.md#e11-11)
</details>

<a id="e11-12"></a>

#### E11-12: Both Modules Degrade Alone—Why Can Their Combination Improve?

On a shared 100-word test set, four module-toggle configurations yield the following word error counts: baseline (both off) = 20, Module A only = 22, Module B only = 23, and A+B together = 10. Compute both single-module deltas and the second-order interaction term, then explain why pruning modules via one-at-a-time ablations can miss the optimum.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-12">
<summary>Hint and Full Solution (Vol. 3 · E11-12)</summary>

- **Starting hint**: Compute $(E_{AB}-E_A)-(E_B-E_0)$ to isolate the strong negative synergy between A and B.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-12](../solutions_en/exercises/ch11.md#e11-12)
</details>

<a id="e11-13"></a>

#### E11-13: More Noise Suppressed, Yet Larger Total Error—Why?

This exercise uses real synthetic WAV read-back to quantify the low-pass FIR trade-off between high-frequency noise suppression and target harmonic fidelity. Set $f_s = 16000\ \mathrm{Hz}$ and length $32000$ samples ($2\ \mathrm{s}$), with $t = n/f_s$ and a $20\ \mathrm{ms}$ linear taper $a(t) = \min\{1,\, t/0.02,\, (2 - t)/0.02\}$ at both ends. The target sums equal-amplitude $500\ \mathrm{Hz}$ and $1500\ \mathrm{Hz}$ cosines, while interference is a $3500\ \mathrm{Hz}$ cosine (each amplitude $0.2$):

$$
\begin{aligned}
s[n] &= 0.2\,a(t)\cos(2\pi\cdot 500\,t) \\
&\quad + 0.2\,a(t)\cos(2\pi\cdot 1500\,t), \\
v[n] &= 0.2\,a(t)\cos(2\pi\cdot 3500\,t), \\
x[n] &= s[n] + v[n].
\end{aligned}
$$

Two candidate filters receive only $x[n]$: an $L = 3$-tap and an $L = 9$-tap uniform moving-average FIR, each scaled for exact unity gain at $500\ \mathrm{Hz}$ (causal zero-initial-state convolution, keeping the leading $32000$ output samples).

Complete three steps: (1) Use the finite geometric series to derive each filter's complex frequency response, group delay, and normalized taps. (2) Inside the flat-envelope steady window, compute $1500\ \mathrm{Hz}$ target retention, $3500\ \mathrm{Hz}$ interference attenuation, and group-delay-aligned analytic NMSE. (3) Verify 16-bit PCM WAV read-back and explain why the 9-tap filter yields higher total waveform error despite suppressing noise $27.5\ \mathrm{dB}$ more deeply.

**Listening comparison** (lower playback volume first; compare "Clean Target → Noisy Mixture → 3-Tap Output → 9-Tap Output"):

- [Clean Target](../codes/chapters/ch11/audio/selection_clean.wav)
- [Noisy Mixture](../codes/chapters/ch11/audio/selection_mixture.wav)
- [3-Tap Output](../codes/chapters/ch11/audio/selection_fir3.wav)
- [9-Tap Output](../codes/chapters/ch11/audio/selection_fir9.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-13">
<summary>Hint and Full Solution (Vol. 3 · E11-13)</summary>

- **Starting hint**: Evaluate the Dirichlet-kernel magnitude at $500$, $1500$, and $3500\ \mathrm{Hz}$, then align outputs by $(L-1)/2$ samples before computing NMSE.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-13](../solutions_en/exercises/ch11.md#e11-13)
</details>

<a id="e11-14"></a>

#### E11-14: Deterministic Interval Dominance Versus Crossing a Hard Threshold

The table below gives deterministic rectangular uncertainty boxes for latency and WER (true values may lie anywhere inside each box; lower is better). Derive the necessary and sufficient condition for "A strictly dominates B across all realizations," test dominance for (A vs. B) and (A vs. C), and grade all three against the hard limit $L\le 92\ \mathrm{ms}$ (any missing measurement interval also grades as "Undetermined" under Eq. (11-2)).

| Candidate | Latency Range (ms) | WER Range |
|---|---|---|
| A | [80, 90] | [0.10, 0.12] |
| B | [100, 110] | [0.14, 0.16] |
| C | [85, 95] | [0.11, 0.13] |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-14">
<summary>Hint and Full Solution (Vol. 3 · E11-14)</summary>

- **Starting hint**: Compare A's worst upper corners against the rival's best lower corners, then apply Eq. (11-2) to the $92\ \mathrm{ms}$ threshold.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-14](../solutions_en/exercises/ch11.md#e11-14)
</details>

<a id="e11-15"></a>

#### E11-15: How Low an Hourly False-Alarm Rate Can Two Zero-Trigger Hours Certify?

A wake-word engine logs $0$ false triggers over a pre-fixed $T = 2\ \mathrm{h}$ negative-audio test. Assume false triggers follow a **Homogeneous Poisson Process (HPP)** with constant rate $\lambda$ (triggers/hour)—disjoint intervals have independent counts, and total triggers $N$ over length $T$ follow $\mathrm{Poisson}(\lambda T)$. Derive the one-sided $95\%$ ($\alpha = 0.05$) upper bound $\lambda_{\mathrm{U}}$, and find the shortest pre-fixed test duration required to certify $\lambda_{\mathrm{U}} \le \lambda_0 = 0.1\ \mathrm{h}^{-1}$ with zero false wakes.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-15">
<summary>Hint and Full Solution (Vol. 3 · E11-15)</summary>

- **Starting hint**: Set $P(N=0)=e^{-\lambda_{\mathrm{U}}T}=\alpha$ and solve for $\lambda_{\mathrm{U}}$ and minimum duration $T$.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-15](../solutions_en/exercises/ch11.md#e11-15)
</details>

<a id="e11-16"></a>

#### E11-16: Same Two Words—Why Does Reference Utterance Splitting Alter ORC-WER?

One talker speaks a single continuous two-word phrase `a b` ($N_{\mathrm{ref}} = 2$). A two-slot separator splits it mid-phrase, outputting `a` in Slot 1 and `b` in Slot 2. Using [Chapter 10 §10.5 Eq. (10-21)](10_engineering-practice.md#sec-10-5) and §11.2, compare ORC-WER and cpWER under two reference segmentations: (1) keeping `a b` as one two-word reference utterance, and (2) artificially splitting it into two one-word utterances `a` and `b`.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-16">
<summary>Hint and Full Solution (Vol. 3 · E11-16)</summary>

- **Starting hint**: Check which slot assignments are legal per utterance under ORC-WER while noting that cpWER concatenates all utterances per speaker.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-16](../solutions_en/exercises/ch11.md#e11-16)
</details>

<a id="e11-17"></a>

#### E11-17: When the Right Word Appears at the Wrong Time, Can WER Still Be Zero?

The reference contains one word `"a"` spoken during $[0, 1]\ \mathrm{s}$. The system also emits `"a"`, but during $[10, 11]\ \mathrm{s}$. Compute standard timestamp-free unit-cost edit distance first. Then set time collar $c = 0$, allowing matches or substitutions only when reference and hypothesis intervals strictly overlap, with unit cost 1 for every insertion or deletion.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-17">
<summary>Hint and Full Solution (Vol. 3 · E11-17)</summary>

- **Starting hint**: Because $[0,1]$ and $[10,11]$ do not overlap under $c=0$, the DP table forbids diagonal match/substitution transitions.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-17](../solutions_en/exercises/ch11.md#e11-17)
</details>

<a id="e11-18"></a>

#### E11-18: When Scenario Composition Shifts, Which FIR Candidate Wins?

Keep the 3-tap and 9-tap coefficients and $500\ \mathrm{Hz}$ unity-gain normalization from [E11-13](#e11-13). Build two $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ synthetic scenes ($20\ \mathrm{ms}$ end tapers, zero initial state): **Single-Tone Scene S** has only a $0.2$-amplitude $500\ \mathrm{Hz}$ target cosine; **Dual-Tone Scene D** matches [E11-13](#e11-13) ($500\ \mathrm{Hz}$ plus $1500\ \mathrm{Hz}$, amplitude $0.2$ each). Both add a $0.2$-amplitude $3500\ \mathrm{Hz}$ interferer.

Compute analytic and 16-bit PCM read-back scores in both scenes. Then compare candidate rankings under §11.5.5 Eq. (11-9) fixed mix, §11.5.6 Eq. (11-10) bounded worst-case mix, and per-scene minimax.

**Dual-scene listening comparison** (lower volume first; compare "Target → Mixture → 3-Tap → 9-Tap" within Scenes S and D; full integer energies in the [dual-scenario audio manifest](../codes/chapters/ch11/scenario_audio/MANIFEST.json)):

- [S Single-Tone Target](../codes/chapters/ch11/scenario_audio/selection_single_target.wav) | [S Mixture Input](../codes/chapters/ch11/scenario_audio/selection_single_mixture.wav) | [S 3-Tap Output](../codes/chapters/ch11/scenario_audio/selection_single_fir3.wav) | [S 9-Tap Output](../codes/chapters/ch11/scenario_audio/selection_single_fir9.wav)
- [D Dual-Tone Target](../codes/chapters/ch11/scenario_audio/selection_dual_target.wav) | [D Mixture Input](../codes/chapters/ch11/scenario_audio/selection_dual_mixture.wav) | [D 3-Tap Output](../codes/chapters/ch11/scenario_audio/selection_dual_fir3.wav) | [D 9-Tap Output](../codes/chapters/ch11/scenario_audio/selection_dual_fir9.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-18">
<summary>Hint and Full Solution (Vol. 3 · E11-18)</summary>

- **Starting hint**: Find the crossover share $q^\star$ where both linear risk curves intersect, then evaluate both endpoints of $[0.25, 0.75]$.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-18](../solutions_en/exercises/ch11.md#e11-18)
</details>

<a id="e11-19"></a>

#### E11-19: Can Empty Outputs, Missing Sessions, and Scorer Crashes All Be Filled with Zeros?

A frozen test plan specifies 5 sessions totaling 10 reference tokens (each lowercase letter is one token, scored with standard non-permuted unit-cost edit distance). Given the observed delivery and scorer outcomes below, determine each session's error count, scored-subset WER, both coverage ratios, and full-set ranking eligibility.

| Session | Reference Tokens | Delivery & Scorer Outcome | Actual Event |
|---|---|---|---|
| s0 | a b | Hypothesis is `a c` | Scored normally |
| s1 | d e | Valid empty token list delivered | Empty but scorable |
| s2 | f g h | Hypothesis field missing | Missing hypothesis |
| s3 | i | Raw string violates token-list schema | Schema error |
| s4 | j k | Valid list; controlled scorer throws exception | Scorer exception |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-19">
<summary>Hint and Full Solution (Vol. 3 · E11-19)</summary>

- **Starting hint**: Count `s1` as a valid scored session with full deletions, while excluding `s2–s4` from the scored subset and logging coverage drops.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-19](../solutions_en/exercises/ch11.md#e11-19)
</details>

<a id="e11-20"></a>

#### E11-20: Why the Lowest-Noise Beamformer Cannot Directly Pass System Selection

Three microphones form a ULA along the $x$-axis at $(-0.04, 0, 0)$, $(0, 0, 0)$, and $(0.04, 0, 0)\ \mathrm{m}$, referenced to center mic 2. Set $f = 1\ \mathrm{kHz}$ and $c = 343\ \mathrm{m/s}$, measuring azimuth clockwise from broadside ($+y$) toward $+x$.

The nominal look direction is $0^\circ$, while the actual talker stands at $5^\circ$ ($5^\circ$ steering mismatch) with a strong directional interferer at $20^\circ$. Compare fixed Delay-and-Sum (DS) against MVDR at relative loadings $\alpha_{\mathrm{dl}} = 0, 0.1, 1$, combining acoustic hard gates with device latency evidence into three-state verdicts.

<a id="e11-20-wideband"></a>

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-20">
<summary>Hint and Full Solution (Vol. 3 · E11-20)</summary>

- **Starting hint**: Screen hard specification gates (WNG and $\delta_H$) and missing device latency separately before comparing total NMSE.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-20](../solutions_en/exercises/ch11.md#e11-20)
</details>

<a id="e11-21"></a>

#### E11-21: Automotive Multi-Zone Bus Synchronization, Headrest Beamforming, and Double-Talk Protection

In a horizontal cabin slice centered on the console ($+x$ right toward passenger, $+y$ forward toward windshield), the driver's mouth sits at $\vec s_{\mathrm{D}}=(-0.35,0)\ \mathrm{m}$ and the passenger's mouth at $\vec s_{\mathrm{P}}=(+0.35,0)\ \mathrm{m}$. Set $f=1000\ \mathrm{Hz}$, $c=343\ \mathrm{m/s}$, and near-talk reference distance $r_{\mathrm{nom}}=0.20\ \mathrm{m}$.

Both occupants speak at unit power ($P_{\mathrm{D}}=P_{\mathrm{P}}=1$) with independent self-noise $\sigma_e^2=10^{-3}$ per mic. Each spherical transfer gain is $h_m=(r_{\mathrm{nom}}/r_m)e^{-\mathrm{j}2\pi fr_m/c}$, and beam weights use Chapter 3 near-field steering vectors normalized to local mic 0.

Driver Zone 1 enforces four hard veto gates: (1) cross-node clock drift phase error $\le 5^\circ$ at $4\ \mathrm{kHz}$ over $60\ \mathrm{s}$; (2) zone isolation $\mathrm{LCR}_{1,2}\ge 25.0\ \mathrm{dB}$; (3) $\mathrm{WNG}_{\mathrm{dB}}\ge -3.0\ \mathrm{dB}$; and (4) double-talk driver self-cancellation $\le 1.0\ \mathrm{dB}$. Screen clock buses first, then compare all five spatial architectures (verification kernel in the [automotive selection reproduction script](../codes/chapters/ch11/core/automotive_selection.py)).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-21">
<summary>Hint and Full Solution (Vol. 3 · E11-21)</summary>

- **Starting hint**: Check $60\ \mathrm{s}$ phase drift at $4\ \mathrm{kHz}$ first, then trade WNG against $\mathrm{LCR}_{1,2}$ across local vs. cross-zone arrays.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-21](../solutions_en/exercises/ch11.md#e11-21)
</details>

<a id="e11-22"></a>

#### E11-22: Automotive ICC Reinforcement Delay, Howling Stability Margin, and Product Budgets

In a three-row vehicle In-Car Communication (ICC) layout, four acoustic propagation delays are given: front talker to rear ears $t_{\mathrm{dir}}=5.0\ \mathrm{ms}$, rear roof speaker to rear ears $t_{\mathrm{spk\to ear}}=1.0\ \mathrm{ms}$, front mouth to front pickup mic $t_{\mathrm{mouth\to mic}}=1.0\ \mathrm{ms}$, and rear speaker feedback to front mic $t_{\mathrm{spk\to mic}}=5.0\ \mathrm{ms}$.

Reinforced-to-direct ear amplitude ratio is $g=0.8$, core speech spans $[300,3400]\ \mathrm{Hz}$, and worst-case acoustic feedback gain is $20\log_{10}|\beta_{\mathrm{fb}}|=-18.0\ \mathrm{dB}$.

Short-FIR Chain A and lookahead neural Chain B have total front-end delays $t_{\mathrm{DSP,A}}=12.0\ \mathrm{ms}$ and $t_{\mathrm{DSP,B}}=26.0\ \mathrm{ms}$. Both include $t_{\mathrm{mouth\to mic}}$, ADC/DAC, and amplifier latency, so pure electronic delay is $t_{\mathrm{elec}} = t_{\mathrm{DSP}} - t_{\mathrm{mouth\to mic}}$. Using ITU-T P.1150 ($\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$) and §11.4 Eq. (11-1):

1. Compare exact comb-notch counts inside $[300,3400]\ \mathrm{Hz}$ and peak-to-notch ripple for Chains A and B.
2. Compute Chain A's closed-loop feedback delay $\tau_{\mathrm{loop}}$ and maximum safe reinforcement gain with $\mathrm{GM}_{\min}=6.0\ \mathrm{dB}$ howling margin.
3. Grade synthetic enterprise `3QUEST` and $\mathrm{TCL}_w$ intervals against the instructional product budget via Eq. (11-2) (including lower-bound mirror $\mathcal{V}_{\ge}$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch11.md#e11-22">
<summary>Hint and Full Solution (Vol. 3 · E11-22)</summary>

- **Starting hint**: Compute $\Delta_{\mathrm{Rx}}$ from direct vs. reinforced paths first, then count odd half-cycle notches inside $[300, 3400]\ \mathrm{Hz}$.
- **Full derivation and check**: See [solutions_en/exercises/ch11.md#e11-22](../solutions_en/exercises/ch11.md#e11-22)
</details>

<a name="sec-11-7"></a>

### 11.7 Further Reading

When the goal shifts from speech enhancement to localizing and quantifying radiated noise on machinery, wind tunnels, or vehicles, continue to [Special Topic I: Acoustic Imaging](12_acoustic-imaging.md). Focus on separating dirty power maps, deconvolved source strength, absolute SPL calibration, and band-integrated power.

When physically separated microphone nodes collaborate over bandwidth-limited wireless links, move to [Special Topic II: Distributed Microphone Arrays](13_distributed-enhancement.md). Review Chapter 5 reference channels and Chapter 10 sampling-rate synchronization first (if all mics already share one synchronous bus into a single processor, a centralized chain suffices).

For Ambisonics capture, XR headsets, smart glasses, digital hearing aids, or TWS earbuds, read [Special Topic III: Spatial Capture and Wearable Arrays](14_spatial-wearable-arrays.md). It covers FOA spherical encoding, DirAC intensity parameterization, 3D head-tracked rotation, BSM/MagLS binaural matching, binaural coherence preservation, wind-noise self-voice fusion, and hear-through comb filtering.

When multiple talkers overlap or share nearby directions and require voiceprint, near-field distance, diarization, or lip-motion conditioning, study [Special Topic IV: Target Extraction, Diarization, and Multimodal Front-Ends](15_target-extraction-diarization.md). It spans FiLM conditioning, acoustic distance bubbles, DER overlap floors, spatio-spectral TS-VAD with exclusive-mask GSS, and cascaded vs. end-to-end SOT/DiCoW meeting pipelines.

For individual algorithm derivations and code, revisit Chapters 4–9 alongside [Chapter 10](10_engineering-practice.md). Prerequisite derivations live in [Chapter 0](00_math-foundations.md), master symbols and glossary in [Appendix A](16_appendix-symbols-math.md), and study guides plus troubleshooting in [Appendix B](17_appendix-guide.md).

> **End-of-Chapter Handoff**: With this chapter, the core Volume 1–2 curriculum (Chapters 1–11) closes a complete loop from acoustic physics and geometry through DOA, beamforming, AEC, WPE, separation, tracking, real-time systems, and product acceptance. For specialized form factors and frontier pipelines, jump directly to any of the four self-contained Special Topics: [Chapter 12](12_acoustic-imaging.md) for industrial acoustic imaging and deconvolution, [Chapter 13](13_distributed-enhancement.md) for wireless distributed arrays, [Chapter 14](14_spatial-wearable-arrays.md) for Ambisonics and wearables, and [Chapter 15](15_target-extraction-diarization.md) for conditioned target extraction and meeting transcription.

---

> 📄 Page Info: 8 numbered figures + 10 real-audio clinic plots | [Back to Overview](00_overview.md)
