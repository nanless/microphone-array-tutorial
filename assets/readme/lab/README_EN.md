# Interactive Browser Acoustic Labs

🌐 [简体中文](README.md) ｜ **English**

[English Course Website](https://nanless.github.io/microphone-array-tutorial/site_en/)

This directory hosts **7 zero-install interactive acoustic labs** accompanying *Microphone Array Signal Processing: From Foundations to Industrial Practice*. Every lab is a self-contained single-file HTML page with **zero external audio dependencies, CDNs, or microphone permissions**—run it online or download and open locally. **Six labs include pure front-end synthesized audio audition** (`array`, `aec`, `wpe`, `separation`, and `pipeline` render shared-gain 16-bit WAV audio; `doa` synthesizes Web Audio waveforms), while `tracking-lab` is a pure visual trajectory simulation; only `array-lab.html` also ships with 3 static WAV clips exported from the same kernel (`single.wav`, `left.wav`, `right.wav`).

---

## Where to Listen & Play First (3-Minute Quick Path)

If you are new to microphone arrays, follow these three hands-on steps before reading the derivations:

1. **Step 1 (30 s — Hear why multiple mics can listen selectively)**: open [`array-lab.html`](array-lab.html?lang=en), lower your volume, switch between **Single mic M1 → Steer left to A → Steer right to B**, then toggle the **250 Hz low-tone counterexample** to hear why long wavelengths resist cancellation.
2. **Step 2 (1 min — Try the breakage switches)**:
   - In [`doa-lab.html`](doa-lab.html?lang=en), click **Spatial Aliasing Grating Lobes ($d > \lambda/2$)** to see both Bartlett and super-resolution MUSIC sprout equal-height ghost peaks;
   - In [`aec-lab.html`](aec-lab.html?lang=en), click **Breakage: PBFDAF Circular Aliasing** to hear block-rate wrap-around distortion when forgetting to discard the circular-convolution half-block;
   - In [`wpe-lab.html`](wpe-lab.html?lang=en), click **$\Delta = 0$ Counterexample** to hear direct speech vowels get canceled;
   - In [`separation-lab.html`](separation-lab.html?lang=en), rotate $\theta$ to squeeze a fat Gaussian bell back into a super-Gaussian speech spike, then toggle **Permuted (Male Low + Female High)** versus **AuxIVA Envelope-Aligned** and audition both.
3. **Step 3 (1 min — Inspect deployment traps)**: in [`tracking-lab.html`](tracking-lab.html?lang=en), click **$\pm 179^\circ$ Seam Disaster** to watch arithmetic averaging flip 180° backward while circular averaging stays locked; in [`pipeline-lab.html`](pipeline-lab.html?lang=en), click **False-Green Trap** and drag **Clock Drift SRO (ppm)** to inspect the 4 kHz phase-inversion countdown $t_{\mathrm{null}} = 1/(2f\varepsilon)$.

---

## Overview of the 7 Interactive Labs

| Lab File | Chapters | Key Controls & Breakage Demos | Recommended Phenomena to Observe & Hear |
| --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | [Quick-Start](../../../chapters_en/00a_quickstart.md), [Ch. 3](../../../chapters_en/03_array-geometry.md), [Ch. 5](../../../chapters_en/05_beamforming.md) | 4-mic steering mode (single / left A / right B) and 250 Hz low-tone toggle; continuous sandbox with $M \in [2,8]$, $d \in [1.5,12.0]\,\mathrm{cm}$, $f \in [500,8000]\,\mathrm{Hz}$, $\theta_0 \in [-75^\circ,75^\circ]$, $\alpha_{\mathrm{dl}} \in [0.001,1.0]$, and 3 presets | High-frequency vs. low-frequency rejection in 4-mic delay-and-sum; DSB vs. regularized MVDR trade-off between HPBW and WNG; $0\,\mathrm{dB}$ grating lobes when $d > \lambda/2$ |
| [`doa-lab.html`](doa-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | [Ch. 4: DOA Estimation](../../../chapters_en/04_doa-estimation.md) | Draggable 2D source azimuths $\theta_1,\theta_2 \in [-80^\circ,80^\circ]$, second-source & coherent-reflection toggles, $\mathrm{SNR} \in [-10,30]\,\mathrm{dB}$, $M \in [2,8]$, $\hat{K} \in [1,4]$, adjustable frequency $f_0 \in [1,6]\,\mathrm{kHz}$ and spacing $d \in [2,12]\,\mathrm{cm}$, 5 presets (including **Spatial Aliasing Grating Lobes: $d > \lambda/2$**), and live audition | Broadband GCC-PHAT, Bartlett/SRP, and MUSIC spectra; close-pair super-resolution; MUSIC rank collapse under coherent reflections; simultaneous ghost peaks in Bartlett and MUSIC when $d > \lambda/2$ |
| [`aec-lab.html`](aec-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | [Ch. 6: AEC](../../../chapters_en/06_aec.md) | Adaptive filter (NLMS / IPNLMS), step size $\mu \in [0.05,1.2]$, length $L \in [32,128]$, DTD freeze toggle, speaker clipping distortion, reference delay offsets (`0 / -20 / +20`), **PBFDAF Skip Half-Block Discard (circular aliasing) breakage toggle**, 5 presets, and 4-track shared-gain WAV audition | Faster IPNLMS convergence on sparse RIRs; double-talk divergence without DTD; ERLE ceiling under clipping; non-causal reference failure; audible block-rate circular aliasing when skipping half-block discard |
| [`wpe-lab.html`](wpe-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | [Ch. 7: WPE Dereverberation](../../../chapters_en/07_wpe-dereverberation.md) | Reverberation time $T_{60} \in [0.15,0.90]\,\mathrm{s}$, prediction delay $\Delta \in [0,6]$ frames, taps $K \in [1,10]$, iterations (1–3), WLS toggle, 3 presets ($\Delta=3$ / $\Delta=0$ counterexample / $\Delta=6$), and 3-track shared-gain WAV audition | Speech over-cancellation at $\Delta = 0$; clearing late tails while preserving speech timbre at $\Delta = 3$; reduced dereverberation when $\Delta$ is oversized |
| [`separation-lab.html`](separation-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html?lang=en)<br>Source: [`separation_lab.js`](../../../scripts/labs/separation_lab.js) | [Ch. 8: Speech Separation](../../../chapters_en/08_speech-separation.md) | **Panel A**: unmixing rotation slider $\theta \in [0^\circ,90^\circ]$ + snap to true unmixing angle (`37°`) / fattest mix (`82°`); **Panel B**: one-click toggle between **Cross-Frequency Permutation Swap (male low + female high)** and **AuxIVA Envelope-Aligned Recovery** with 5-track WebAudio audition | Mixing pushes speech histograms toward a fat Gaussian bell; rotating to the true unmixing angle restores a super-Gaussian spike at peak excess kurtosis; audible permutation chimera vs. AuxIVA co-modulated recovery |
| [`tracking-lab.html`](tracking-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | [Ch. 9: Source Tracking](../../../chapters_en/09_source-tracking.md) | Motion model (CV / Langevin / IMM), association (GNN vs. JPDA), noise $\sigma_\theta$, clutter density, Mahalanobis gate $\gamma$, process noise $q$, time probe, click-to-inject outliers, **Particle Filter Resampling toggle**, and **$\pm 179^\circ$ Seam Disaster (Arithmetic vs. Circular Mean)** demo | Crossing identity switches (IDSW) vs. unlabeled OSPA; Mahalanobis outlier rejection; IMM mode switching; particle weight degeneracy and systematic resampling; arithmetic mean flipping 180° across $\pm 180^\circ$ vs. circular mean |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | [Ch. 10](../../../chapters_en/10_engineering-practice.md), [Ch. 11](../../../chapters_en/11_selection-guide.md), [Ch. 14](../../../chapters_en/14_spatial-wearable-arrays.md) | 4 product presets + **False-Green Trap** preset, $f_s / N / H$, module toggles, neural lookahead, compute time, **SRO Clock Drift (`0–300 ppm`) slider with 4 kHz null countdown $t_{\mathrm{null}}=1/(2f\varepsilon)$**; hear-through delay $\tau$, leakage, polarity inversion, head yaw, and WAV audition | Cascade latency waterfall and true hop-based RTF vs. misleading window-based RTF; 4 kHz phase inversion within seconds under clock drift; hear-through comb coloration and inverse head-rotation anchoring |

---

## Classic 4-Mic Listening Demo (`array-lab.html`)

In the upper section of [`array-lab.html`](array-lab.html), four simulated, equally spaced microphones (`M1` to `M4`) sit in a row. Source **A** on the left plays sustained tones (`1000 / 3000 Hz`); source **B** on the right plays paired short taps (`3000 / 5000 Hz`). Turn your volume down first, then compare these three shared-gain mono WAV clips:

1. **[▶ Single mic M1](single.wav?raw=true)**: both rhythms remain at 100% reference power.
2. **[▶ Delay-and-sum · Steer left to A](left.wav?raw=true)**: sustained tone A stays intact (100%); short pairs from B drop below `0.01%` power.
3. **[▶ Delay-and-sum · Steer right to B](right.wav?raw=true)**: short pairs from B stay intact (100%); sustained tone A drops sharply.

At `16 kHz` (`62.5 μs` per sample), the same wavefront peak from A reaches `M1, M2, M3, M4` at samples `0, 2, 4, 6`. Delaying `M1` by 6 samples, `M2` by 4, and `M3` by 2 stacks all four copies of A cleanly at sample `6`:

![The arrivals at M1, M2 and M3 shift to sample 6, where M4 already was.](../delay-and-sum-en.svg)

Averaging the four aligned channels preserves 100% of A while spreading opposite-side B across samples `[12, 8, 4, 0]`, canceling most of its 3 and 5 kHz energy. Switching B to the `250 Hz` low tone demonstrates the low-frequency aperture limit: one period spans `64` samples, so a 12-sample spread covers less than one-fifth of a cycle and leaves **82.1% of B's single-mic power** intact. Scroll down inside `array-lab.html` to explore continuous polar and Cartesian beam patterns across $M, d, f, \theta_0$, and $\alpha_{\mathrm{dl}}$.

---

## Build & Byte-for-Byte Verification

Assets in this directory are verified by two read-only check scripts from the repository root:

1. **4-mic audio kernel & hero stills (`export-lab.mjs` exports and verifies `../listening-room-still.svg`, `../cover/room-still.svg`, and the 3 WAVs)**: both the browser player and the three pre-rendered WAV files (`single.wav`, `left.wav`, `right.wav`) execute the exact `<script id="lab-model">` kernel inside [`array-lab.html`](array-lab.html) with one shared export gain. From the repository root, run:

```bash
# Regenerate both still SVGs and the 3 WAV files
node assets/readme/lab/export-lab.mjs

# Read-only byte-identity check (modifies no files)
node assets/readme/lab/export-lab.mjs --check
```

2. **Bundling & checking the other 6 interactive labs ([`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py))**: `doa-lab.html`, `aec-lab.html`, `wpe-lab.html`, `separation-lab.html`, `tracking-lab.html`, and `pipeline-lab.html` are bundled from `scripts/labs/core/` and their per-lab scripts (`scripts/labs/{doa,aec,wpe,separation,tracking,pipeline}_lab.js`, with `separation-lab.html` built from [`scripts/labs/separation_lab.js`](../../../scripts/labs/separation_lab.js)) into zero-dependency single-file HTML pages. Pass `--lab <id>` to bundle or check a single lab, and every build verifies that all primary and `extraChapters` links across all 7 labs exist:

```bash
# Rebuild all 6 bundled lab HTML files (add --lab <id>, e.g. --lab separation, for a single lab)
.venv/bin/python scripts/labs/build_labs.py

# Read-only byte-identity check (also supports --lab <id>)
.venv/bin/python scripts/labs/build_labs.py --check
```

---

## Integration Reference: URL Parameters & `iframe/postMessage` Protocol

All 7 labs share one query-parameter and cross-frame messaging contract so they work both standalone and embedded inside chapter pages via `<iframe>`:

- **Language (`?lang=zh` / `?lang=en`)**: defaults to Chinese; append `?lang=en` to launch directly in English (for example `separation-lab.html?lang=en`).
- **Top-bar 7-lab switcher & direct chapter links**: in standalone mode (without `?embed=1`), all 7 labs render a consistent compact 7-lab switcher bar in the top navigation (highlighting the active lab with `aria-current="page"`, linking sibling labs via same-directory relative URLs, and preserving `?lang=en` in English mode). Each lab also links back to its source chapters (`array-lab.html` links Chapters 3 and 5; `pipeline-lab.html` links Chapters 10, 11, and 14).
- **Compact embed mode (`?embed=1`)**: hides the standalone navigation bar (including the 7-lab switcher) and footer, tightens padding, and keeps compact language and share-link buttons in the header (for example `doa-lab.html?embed=1&lang=en`).
- **Shareable state**: clicking **Copy link** builds a URL preserving active sliders, switches, and language (stripping `embed=1`).
- **Cross-frame `postMessage` protocol**:
  - `masp:lab:resize`: a `ResizeObserver` reports `{ type: "masp:lab:resize", labId, height }` to the host page for automatic iframe height fitting (`labId` values: `array`, `doa`, `aec`, `wpe`, `separation`, `tracking`, `pipeline`).
  - `masp:audio:play` and `masp:audio:pause`: all **6 audio-enabled labs (`array`, `doa`, `aec`, `wpe`, `separation`, `pipeline`)** notify the host with `{ type: "masp:audio:play", labId }` when playback starts and listen for `{ type: "masp:audio:pause" }` (and hyphenated `masp-audio-pause`) to pause automatically so multiple labs on one page never talk over each other. `tracking-lab` is a pure visual trajectory simulation with no audio playback.
- **Offline mode**: download any `*-lab.html` file and open it locally in a modern browser. Standalone downloads point navigation links to the published website; opening inside the full repository or course ZIP resolves to local course pages.

Continue to [Chapter 5: Beamforming](../../../chapters_en/05_beamforming.md), [Chapter 8: Speech Separation](../../../chapters_en/08_speech-separation.md), or [return to the English README](../../../README_EN.md).
