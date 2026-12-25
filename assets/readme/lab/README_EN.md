# Interactive Browser Acoustic Labs

🌐 [简体中文](README.md) ｜ **English**

[English Course Website](https://nanless.github.io/microphone-array-tutorial/site_en/)

This directory hosts **6 zero-install interactive acoustic labs** and 3 shared-gain reference WAV clips accompanying *Microphone Array Signal Processing: From Foundations to Industrial Practice*. Every lab is packaged as a self-contained HTML file with zero external CDN dependencies and no microphone permission required—open any file online or offline in a modern browser.

---

## Overview of the 6 Interactive Labs

| Lab File | Chapters | Key Adjustable Parameters | Recommended Phenomena to Observe |
| --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | [Quick-Start](../../../chapters_en/00a_quickstart.md), [Ch. 3](../../../chapters_en/03_array-geometry.md), [Ch. 5](../../../chapters_en/05_beamforming.md) | 4-mic steering mode (single / left A / right B) and 250 Hz low-tone toggle; continuous sandbox with element count $M \in [2,8]$, spacing $d \in [1.5,12.0]\,\mathrm{cm}$, frequency $f \in [500,8000]\,\mathrm{Hz}$, steering angle $\theta_0 \in [-75^\circ,75^\circ]$, diagonal loading $\alpha_{\mathrm{dl}} \in [0.001,1.0]$, and 3 presets | High-frequency vs. low-frequency rejection in 4-mic delay-and-sum; DSB vs. regularized MVDR trade-off between $-3\,\mathrm{dB}$ beamwidth (HPBW) and white noise gain (WNG); $0\,\mathrm{dB}$ spatial-aliasing grating lobes when $d > \lambda/2$ |
| [`doa-lab.html`](doa-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | [Ch. 4: DOA Estimation](../../../chapters_en/04_doa-estimation.md) | Draggable 2D source azimuths $\theta_1,\theta_2 \in [-80^\circ,80^\circ]$, second-source toggle, coherent-reflection toggle, $\mathrm{SNR} \in [-10,30]\,\mathrm{dB}$, elements $M \in [2,8]$, estimated source count $\hat{K} \in [1,4]$ | Broadband GCC-PHAT, Bartlett/SRP, and MUSIC spatial spectra; close-pair super-resolution; MUSIC collapse under coherent reflections; spurious peaks or missed sources when $\hat{K}$ is mismatched |
| [`aec-lab.html`](aec-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | [Ch. 6: AEC](../../../chapters_en/06_aec.md) | Adaptive filter (NLMS / IPNLMS), step size $\mu \in [0.05,1.2]$, filter length $L \in [32,128]$, double-talk detector (DTD) toggle, loudspeaker clipping distortion & strength, reference delay offset | Faster IPNLMS convergence on sparse room impulse responses; filter divergence during double-talk when DTD is disabled; ERLE ceiling under nonlinear clipping; breakdown under non-causal reference lead |
| [`wpe-lab.html`](wpe-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | [Ch. 7: WPE Dereverberation](../../../chapters_en/07_wpe-dereverberation.md) | Reverberation time $T_{60} \in [0.15,0.90]\,\mathrm{s}$, prediction delay guard $\Delta \in [0,6]$ frames, prediction taps $K \in [1,10]$, iterations (1 to 3), variance-weighted WLS toggle | Speech over-cancellation when $\Delta = 0$; removing late reverberant tails while preserving speech timbre at $\Delta = 3$; reduced dereverberation when $\Delta$ is too large |
| [`tracking-lab.html`](tracking-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | [Ch. 9: Source Tracking](../../../chapters_en/09_source-tracking.md) | Motion model (CV / Langevin / IMM), measurement noise $\sigma_\theta \in [1^\circ,15^\circ]$, clutter density (`0` to `2.0`), Mahalanobis gate $\gamma \in [1.5,16.0]$, process noise $q \in [2,40]$, time-step probe | Identity switches (IDSW) on crossing trajectories; clutter rejection via Mahalanobis gating; IMM mode-probability switching between dwell and fast turns |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | [Ch. 10](../../../chapters_en/10_engineering-practice.md), [Ch. 11](../../../chapters_en/11_selection-guide.md), [Ch. 14](../../../chapters_en/14_spatial-wearable-arrays.md) | 4 product presets (TWS earbuds / smart speaker / conference soundbar / automotive cabin), sample rate, STFT window $N$ and hop $H$, cascaded module toggles, per-frame compute time; hear-through delay $\tau \in [0.05,8.00]\,\mathrm{ms}$, acoustic leakage, head yaw | Cascade latency waterfall and true RTF normalized by hop duration $H/f_s$ (contrasted with misleading formulas); hear-through comb-filtering notches and inverse head-rotation anchoring |

---

## Shared URL Parameters & Embedding Protocol

All 6 labs follow one consistent query-parameter and cross-frame messaging contract so they work both standalone and embedded inside chapter pages via `<iframe>`:

- **Language (`?lang=zh` / `?lang=en`)**: defaults to Chinese; append `?lang=en` to launch directly in English (for example `array-lab.html?lang=en`).
- **Compact embed mode (`?embed=1`)**: hides the standalone navigation bar and footer, tightens padding, and keeps compact language and share-link buttons in the header (for example `doa-lab.html?embed=1&lang=en`).
- **Shareable state**: clicking **Copy link** builds a URL preserving the active sliders, switches, and language (stripping `embed=1`).
- **Cross-frame `postMessage` protocol**:
  - `masp:lab:resize`: a `ResizeObserver` reports `{ type: "masp:lab:resize", labId, height }` to the host page for automatic iframe height fitting (`labId` values: `array`, `doa`, `aec`, `wpe`, `tracking`, `pipeline`).
  - `masp:audio:play` and `masp:audio:pause`: starting playback notifies the host with `{ type: "masp:audio:play", labId }`, and listening for `{ type: "masp:audio:pause" }` automatically pauses audio so multiple labs on one page never talk over each other.
- **Offline mode**: download any `*-lab.html` file and open it locally in a modern browser. Standalone downloads point navigation links to the published website; opening inside the full repository or course ZIP resolves to local course pages.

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

1. **4-mic audio kernel & hero stills (`export-lab.mjs`)**: both the browser player and the three pre-rendered WAV files (`single.wav`, `left.wav`, `right.wav`) execute the exact `<script id="lab-model">` kernel inside [`array-lab.html`](array-lab.html) with one shared export gain. Verify byte-for-byte with:

```bash
node assets/readme/lab/export-lab.mjs --check
```

2. **Bundling & checking the other 5 interactive labs (`scripts/labs/build_labs.py`)**: `doa-lab.html`, `aec-lab.html`, `wpe-lab.html`, `tracking-lab.html`, and `pipeline-lab.html` are bundled from `scripts/labs/` into zero-dependency single-file HTML pages. Rebuild or verify byte-for-byte with:

```bash
# Rebuild all 5 bundled lab HTML files
.venv/bin/python scripts/labs/build_labs.py

# Read-only byte-identity check
.venv/bin/python scripts/labs/build_labs.py --check
```

Continue to [Chapter 5: Beamforming](../../../chapters_en/05_beamforming.md) or [return to the English README](../../../README_EN.md).
