# Algorithm Implementation, Industrial Deployment, and Source Code Research Manual

🌐 [简体中文](../research/README.md) ｜ **English**

**[← Back to Project Home](../../../../README_EN.md)** · **[Book Overview](../../../../chapters_en/00_overview.md)** · **[Chapter-by-Chapter Teaching Code Index](../../README_EN.md)** · **[Algorithm Coverage Matrix](../COVERAGE_EN.md)** · **[Upstream Version Lockfile](../SOURCES.lock.json)** · **[Third-Party Notices](../THIRD_PARTY_EN.md)**

This manual picks up immediately after the mathematical derivations in the main chapters, dissecting the engineering interface questions that arise when moving from blackboard equations to open-source libraries and embedded firmware: how tensor axes and coordinate frames align, how cross-frame states initialize and freeze, where reference signals tap into the pipeline, which files host upstream entry points, and how minimal controlled checks verify numerical correctness.

This manual comprises this landing page plus the 6 thematic guides below—**7 published research web pages** in total, covering Chapters 0–15 and Appendices A–C. Exact Git revisions and sparse-checkout scopes live in [SOURCES.lock.json](../SOURCES.lock.json). Per-project offline verification states and failure reasons appear in [SOURCE_STATUS.json](../SOURCE_STATUS.json); per-project code, weight, and dataset license boundaries live in [THIRD_PARTY_EN.md](../THIRD_PARTY_EN.md); and executed interface test records live in [Reproducing Upstream Code After Fetching](04_source_reproduction.md).

| Reading Material | Corresponding Chapters | Core Topics Covered |
|---|---|---|
| [Spatial Processing and Source Tracking](01_spatial_and_tracking.md) | Chapters 1–5, 9 | Binaural & HRTF, signal model & STFT, array geometry & coarrays, DOA & SELD, beamforming & post-filtering, tracking & LOCATA |
| [Echo Cancellation, Dereverberation, and Speech Separation](02_aec_wpe_separation.md) | Chapters 6–8 | AEC adaptive control and double-talk gating, online WPE state buffers, blind and neural separation architectures |
| [Industrial Deployment and Evaluation](03_industrial_deployment.md) | Chapters 10–11, Appendix B | Audio device callbacks, clock drift and resampling, embedded fixed-point kernels, inference runtimes, and objective scoring |
| [Reproducing Upstream Code After Fetching](04_source_reproduction.md) | Whole Book | Pinned commit checks, input adaptation, minimal verification runs, executed upstream reports, and result logging |
| [Exercises and Audio Experiments](05_exercises_and_audio.md) | Quick-Start, Chapters 0–15, Appendices A–C | Recomputation entry points for 360 code exercises, 12 pure-NumPy micro-toys, and 32 published audio manifests (283 WAVs), linked with the 53-clip real-audio clinic and 7 browser labs |
| [Numerical Verification Traps and Frontier Topics](06_frontier_and_verification.md) | Chapter 0, Chapters 12–15 | Cross-library math/sign traps, acoustic imaging (`Acoular` / DAMAS), distributed arrays (`DANSE` / `DASF` / `DWACD`), wearable spatial arrays, conditional TSE & diarization |

> **Scope and Reading Note**: Algorithms sharing the same name across libraries often differ in Fourier sign conventions, normalizations, spectral axis orders, and reference channels; always align conventions before comparing arrays. Throughout this manual, executed checks record explicit inputs, versions, and observed outputs, while suggested minimal experiments state pass/fail criteria without pre-filling performance numbers.

## Evidence-Tier Badge Legend

Every thematic guide tags external implementations and checks with one of four uniform badges so readers can gauge verification depth at a glance:

| Badge | Meaning | Supported Scope of Claims |
|---|---|---|
| `[Verified Run]` | Executed the pinned upstream interface or comparison script on explicit deterministic inputs | Supports interface behavior and numerical findings under that fixed version and input; does not substitute for full hardware acceptance |
| `[Static Source Audit]` | Fetched pinned upstream source files and audited entry signatures, axis orders, defaults, and control flow line by line | Establishes source contracts and static discrepancies without claiming compilation, training, or runtime execution |
| `[Paper Index]` | Compiled model assumptions, equations, and reproduction prerequisites from primary papers, standards, or maintainer docs | Clarifies objectives, validity conditions, and trade-offs when upstream source or weights are not locally executed |
| `[External Dataset]` | Involves external corpora, pretrained checkpoints, acoustic recordings, or target embedded hardware measurements | Requires separate data/weight license checks and end-to-end timing and acoustic validation on target hardware |

## Starting from a Concrete Problem

- **Localization peak points in the opposite direction or shifts by a fixed offset**: Check time-delay sign conventions, array coordinate axes, `atan2` argument order, and steering-vector conjugation before debugging algorithmic resolution; see [Spatial Processing](01_spatial_and_tracking.md#part-4-doa) and the [Chapter 0 Cross-Library Convention Table](06_frontier_and_verification.md#ch00-verification).
- **Works offline but fails on hardware**: Inspect sampling clock drift, reference tap placement, block size and cross-frame state lifetime, and input gain staging first; see [Industrial Deployment](03_industrial_deployment.md).
- **High separation score yet degraded ASR**: Verify output speaker permutation, reference channel scaling, temporal alignment, and scoring `collar` / text normalizer conventions before diagnosing distortion; see [Separation](02_aec_wpe_separation.md) and [Chapter 15 Diarization & Scoring Contracts](06_frontier_and_verification.md#ch15-tse).
- **Linear solver returns finite numbers that violate constraints or disagree with hand math**: Check input dtypes, numerical rank, explicit constraint residuals, and physical objectives separately; see [Appendix A Solver Contracts](04_source_reproduction.md#appendix-solver-contracts) and [Chapter 0 Numerical Traps](06_frontier_and_verification.md#ch00-verification).
- **Evaluating whether to adopt a newer paper method**: Align input channel count, causality and lookahead window, training supervision, and output target (waveform, spatial power map, or transcript) before replacing an existing block.
- **Checking coordinate frames, streaming caches, or network protocols for Chapters 12–15**: Jump directly to [Numerical Verification Traps and Frontier Topics](06_frontier_and_verification.md) (`Acoular`, `DANSE`, `spharpy`, `gtcrn`, `wesep`, `DiCoW`).
- **Recomputing a worked exercise or auditioning delay, reverberation, or clipping artifacts**: Pick a stable exercise ID or audio group in [Exercises and Audio Experiments](05_exercises_and_audio.md) and cross-check parameters in the [Overview Audio Table](../../../../chapters_en/00_overview.md#audio-assets).

## Common Order for Reading Upstream Source Code

1. **Read entry points and configs**: Record input/output tensor shapes, physical units, sampling rate, reference channel, and state lifetime.
2. **Trace four state paths**: Locate initialization, nominal update, silence/dropout freeze, and reset logic.
3. **Map code to the objective**: Match each operation to the textbook objective or recursion; diagonal loading, power floors, and projections are integral parts of the algorithm.
4. **Separate test layers**: When reading maintainer tests, distinguish shape smoke tests, numerical accuracy checks, perceptual checks, and hardware-in-the-loop tests.
5. **Cross-check on a tiny analytical case**: Verify behavior on a hand-calculable input first; running without crashing and producing numerically trustworthy outputs are two distinct conclusions.

## Quick-Start Commands and Documentation Map

Run the following three read-only commands from the repository root to verify our pure-NumPy teaching baselines and cross-chapter conventions before inspecting external repositories:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
```

- **Learning entry points and four-layer architecture**: [Repository Home](../../../../README_EN.md), [Book Overview](../../../../chapters_en/00_overview.md), [Quick-Start](../../../../chapters_en/00a_quickstart.md), and [Chapter 0 Mathematical Foundations](../../../../chapters_en/00_math-foundations.md). The v2.0 edition uses a four-layer physical layout: **Layer 1** holds the 21 main documents (Overview, Quick-Start, Chapters 0–15, and Appendices A–C, including [Appendix C Advanced Math Toolbox](../../../../chapters_en/18_appendix-advanced-math.md)); **Layer 2** holds the [advanced derivation deep-dives and 18 chapter math quick-cards](../../../../deep-dives_en/README.md); **Layer 3** holds the [standalone 360-exercise solution book and symptom cheatsheet](../../../../solutions/README_EN.md) plus [12 root-level pure-NumPy micro-toys](../../../../micro_toys/README_EN.md); and **Layer 4** holds the quarterly-updated [Living Ecosystem Yearbook](../../../../ecosystem/README_EN.md).
- **Code exercises, figures, and audio assets**: The book ships 360 stable code exercises, 220 numbered figures (including 54 pedagogical intuition figures and 40 v2.0 intuition/mechanism figures, plus the bilingual Appendix B room-simulation figure), and 32 published audio manifests (109 main synthetic WAVs, 30 standalone synthetic sets totaling 170 WAVs, and 4 DEMAND real-recording excerpts), alongside the [12-group, 53-clip Real-Audio Clinic](../../../../assets/real_audio_clinic/MANIFEST.json) (together with the 4 LOCATA homepage recordings, the unified site audio index totals 34 manifests and 340 tracks), [7 zero-install browser labs](../../../../assets/readme/lab/README_EN.md), and [12 teaching micro-toys](../../../../micro_toys/README_EN.md), indexed in the [Teaching Code Directory](../../README_EN.md) and [Exercises and Audio Experiments](05_exercises_and_audio.md).
- **Build and publication pipeline**: Bilingual static sites (64 HTML pages per edition) and portable 3-volume hardcover / combined PDF build commands appear in the [Build & Publishing Guide](../../../../scripts/README_EN.md#site-and-pdf-build), verifying authentic generator sources and manifest digests before publication.
- **Fetching pinned upstream sources**: On-demand fetch usage appears in the [Upstream Fetching Guide](../upstream/README_EN.md); fetching checks out pinned source subsets and licenses only without installing dependencies or running third-party code.
- **Licensing and report boundaries**: Upstream source code, weights, and datasets remain governed by their own licenses and are never merged into a relicensed bundle; fresh audit runs write to stdout or designated current paths without overwriting historical logs.
