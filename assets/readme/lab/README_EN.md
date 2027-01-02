# Interactive Browser Acoustic Labs

🌐 [简体中文](README.md) ｜ **English**

[English Course Website](https://nanless.github.io/microphone-array-tutorial/site_en/)

This directory hosts **7 offline interactive acoustic labs** (`array-lab.html`, `doa-lab.html`, `aec-lab.html`, `wpe-lab.html`, `separation-lab.html`, `tracking-lab.html`, and `pipeline-lab.html`) accompanying *Microphone Array Signal Processing: From Foundations to Industrial Practice*. Every lab runs locally with **zero external CDN dependencies and zero remote audio URLs**. Both the shared front-end DSP loader ([`scripts/labs/core/lab_dsp.js`](../../../scripts/labs/core/lab_dsp.js)) and the build gate ([`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py)) enforce a strict offline real-audio policy: external audio URLs, external CDNs, and synthetic manifest entries (`synthetic: true`) are rejected, and all 7 labs load real multichannel physical recordings and flagship paper demo pairs locally from `assets/readme/lab/real_audio/` via [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json) (23 lab entries, 27 unique 16 kHz PCM16 WAV files, ~8.27 MiB).

---

## Local HTTP 206 Preview Server

To allow same-origin `fetch()` loading of `real_audio/MANIFEST.json` and multichannel WAV assets -- and to support **HTTP `206 Partial Content`** range requests required for `<audio>` scrubbing -- serve the repository over local HTTP rather than `file://` using the zero-dependency preview server [`scripts/serve_site.py`](../../../scripts/serve_site.py):

```bash
# Default listener on http://127.0.0.1:8000/ (root redirects to /site/)
.venv/bin/python scripts/serve_site.py

# Launch directly into the English site, or customize host and port
.venv/bin/python scripts/serve_site.py --lang en --open
.venv/bin/python scripts/serve_site.py --bind 127.0.0.1 --port 8080
```

Once running, open any lab directly in your browser (append `?lang=en` for English):

- `http://127.0.0.1:8000/assets/readme/lab/array-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/doa-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/aec-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/wpe-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/separation-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/tracking-lab.html?lang=en`
- `http://127.0.0.1:8000/assets/readme/lab/pipeline-lab.html?lang=en`

---

## Real Physical Recording Sources & Licenses Across All 7 Labs

Offline audio assets for all 7 labs live in `assets/readme/lab/real_audio/` (**23 lab entries, 27 unique 16 kHz 16-bit PCM WAV files**), covering 8 open-licensed real physical recording corpora and 3 flagship paper official demo pairs with zero synthetic speech substitutes and zero external CDNs. Upstream acquisition scripts live in [`scripts/fetch_real_audio_v3.py`](../../../scripts/fetch_real_audio_v3.py) and [`scripts/fetch_paper_demo_audio.py`](../../../scripts/fetch_paper_demo_audio.py); per-file SHA-256 digests, channel counts, sample rates, shared export gains, and attributions live in [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json) and [`real_audio/NOTICE.txt`](real_audio/NOTICE.txt), and the master third-party license registry lives in [`codes/chapters/ch00/THIRD_PARTY_EN.md`](../../../codes/chapters/ch00/THIRD_PARTY_EN.md).

| Lab File | Chapters | Offline Real Physical Recordings (`real_audio/`) | Flagship Paper Demo Pairs | Dataset / Demo Licenses | Key Controls & Breakage Demos |
| --- | --- | --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | [Quick-Start](../../../chapters_en/00a_quickstart.md), [Ch. 3](../../../chapters_en/03_array-geometry.md), [Ch. 5](../../../chapters_en/05_beamforming.md) | `locata_t1_4ch.wav` (LOCATA Task 1 4-ch), `realman_static_4ch.wav` (RealMAN in-car Mandarin 4-ch), `demand_omeeting_4ch.wav` & `demand_tcar_4ch.wav` (DEMAND meeting/car 4-ch); plus 3 introductory 4-mic geometry clips (`single.wav`, `left.wav`, `right.wav`) | -- | ODC-By-1.0, CC-BY-4.0 | High- vs. low-frequency rejection in 4-mic delay-and-sum; DSB vs. regularized MVDR HPBW/WNG trade-off; $d > \lambda/2$ grating lobes |
| [`doa-lab.html`](doa-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | [Ch. 4: DOA Estimation](../../../chapters_en/04_doa-estimation.md) | `locata_t1_4ch.wav` (Task 1 single talker), `locata_t2_4ch.wav` (Task 2 dual overlap), `starss23_foa_4ch.wav` (STARSS23 spatial scene FOA 4-ch), `realman_static_4ch.wav` (RealMAN 4-ch) | -- | ODC-By-1.0, MIT, CC-BY-4.0 | Broadband GCC-PHAT, Bartlett/SRP, and MUSIC spectra; coherent-reflection rank collapse; $d > \lambda/2$ spatial aliasing alert |
| [`aec-lab.html`](aec-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | [Ch. 6: AEC](../../../chapters_en/06_aec.md) | Microsoft AEC-Challenge ICASSP 2022 real double-talk pair (`aec_dt_lpb.wav` + `aec_dt_mic.wav`) and far-end single-talk pair (`aec_stfe_lpb.wav` + `aec_stfe_mic.wav`) | **NKF-AEC** (ICASSP 2023; moving double-talk 3-track set: `nkf_aec_lpb.wav` / `nkf_aec_mic.wav` / `nkf_aec_out.wav`) | MIT/AS-IS, Academic Demo Attribution | NLMS vs. IPNLMS convergence; double-talk divergence without DTD; non-causal reference delay; PBFDAF skip-half-block circular aliasing breakage |
| [`wpe-lab.html`](wpe-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | [Ch. 7: WPE Dereverberation](../../../chapters_en/07_wpe-dereverberation.md) | `wpe_slr28_4ch.wav` (OpenSLR SLR28 measured large-room 4-ch RIR x AISHELL-3 Mandarin speech, `B_physical_measured_ir_render`) | **StoRM / SGMSE+** (IEEE/ACM TASLP 2023; matched triplet: `wpe_reverb_real.wav` / `wpe_storm_out.wav` / `wpe_clean_ref.wav`) | Apache-2.0, Academic Demo Attribution | Speech over-cancellation at $\Delta = 0$, clearing late tails while preserving timbre at $\Delta = 3$, and WLS variance weighting |
| [`separation-lab.html`](separation-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html?lang=en)<br>Source: [`separation_lab.js`](../../../scripts/labs/separation_lab.js) | [Ch. 8: Speech Separation](../../../chapters_en/08_speech-separation.md) | `locata_t2_4ch.wav` (LOCATA Task 2 dual-talker overlap 4-ch), `starss23_foa_4ch.wav` (STARSS23 multi-source overlap FOA 4-ch) | **ArrayDPS** (3-ch two-speaker 5-track set: `sep_mix_real.wav` / `sep_iva_s1..2.wav` / `sep_arraydps_s1..2.wav`) | ODC-By-1.0, MIT, Academic Demo Attribution | ICA unmixing rotation and excess kurtosis recovery; cross-frequency permutation swap (male low + female high) vs. AuxIVA envelope alignment |
| [`tracking-lab.html`](tracking-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | [Ch. 9: Source Tracking](../../../chapters_en/09_source-tracking.md) | `locata_t3_moving_4ch.wav` (Task 3 walking talker 4-ch), `locata_t4_crossing_4ch.wav` (Task 4 crossing talkers 4-ch), `locata_t5_robot_4ch.wav` (Task 5 moving robot head self-rotation 4-ch) | -- | ODC-By-1.0 | CV / Langevin / IMM motion models, GNN vs. JPDA crossing IDSW, Mahalanobis gating, particle resampling, and $\pm 179^\circ$ circular vs. arithmetic mean |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[Launch Online (EN) →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | [Ch. 10](../../../chapters_en/10_engineering-practice.md), [Ch. 11](../../../chapters_en/11_selection-guide.md), [Ch. 14](../../../chapters_en/14_spatial-wearable-arrays.md) | `realman_static_4ch.wav` (RealMAN in-car 4-ch), `libriwasn_3phones_3ch.wav` (LibriWASN 3 asynchronous smartphones with raw SRO preserved), `vibravox_air_bone_2ch.wav` (Vibravox synchronized air + forehead bone 2-ch), `demand_tcar_4ch.wav` (DEMAND car cabin 4-ch) | -- | CC-BY-4.0 | Cascade latency waterfall and hop-based RTF vs. False-Green Trap; `0-300 ppm` SRO clock drift with 4 kHz null countdown; hear-through comb coloration and head yaw |

> **Attribution & License References**: Per-file lab provenance, shared export gains, and SHA-256 digests live in [`real_audio/NOTICE.txt`](real_audio/NOTICE.txt) and [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json). Complete in-repo clinic provenance and master third-party licenses live in [`assets/real_audio_clinic/NOTICE.txt`](../../real_audio_clinic/NOTICE.txt) and [`codes/chapters/ch00/THIRD_PARTY_EN.md`](../../../codes/chapters/ch00/THIRD_PARTY_EN.md).

---

## Where to Listen & Play First (3-Minute Quick Path)

If you are new to microphone arrays, follow these three hands-on steps before reading the derivations:

1. **Step 1 (30 s -- Hear why multiple mics can listen selectively)**: open [`array-lab.html`](array-lab.html?lang=en), lower your volume, switch between **Single mic M1 → Steer left to A → Steer right to B**, then toggle the **250 Hz low-tone counterexample** to hear why long wavelengths resist cancellation.
2. **Step 2 (1 min -- Try the breakage switches)**:
   - In [`doa-lab.html`](doa-lab.html?lang=en), click **Spatial Aliasing Grating Lobes ($d > \lambda/2$)** to see both Bartlett and super-resolution MUSIC sprout equal-height ghost peaks;
   - In [`aec-lab.html`](aec-lab.html?lang=en), click **Breakage: PBFDAF Circular Aliasing** to hear block-rate wrap-around distortion and compare against real double-talk and NKF-AEC demo outputs;
   - In [`wpe-lab.html`](wpe-lab.html?lang=en), click **$\Delta = 0$ Counterexample** to hear direct speech vowels get canceled, and compare against StoRM / SGMSE+ dereverberation pairs;
   - In [`separation-lab.html`](separation-lab.html?lang=en), rotate $\theta$ to squeeze a fat Gaussian bell back into a super-Gaussian speech spike, then toggle **Permuted (Male Low + Female High)** versus **AuxIVA Envelope-Aligned** and ArrayDPS outputs.
3. **Step 3 (1 min -- Inspect deployment traps)**: in [`tracking-lab.html`](tracking-lab.html?lang=en), click **$\pm 179^\circ$ Seam Disaster** to watch arithmetic averaging flip 180 deg backward while circular averaging stays locked; in [`pipeline-lab.html`](pipeline-lab.html?lang=en), click **False-Green Trap** and drag **Clock Drift SRO (ppm)** to inspect the 4 kHz phase-inversion countdown $t_{\mathrm{null}} = 1/(2f\varepsilon)$.

---

## Classic 4-Mic Listening Demo (`array-lab.html`)

In the upper section of [`array-lab.html`](array-lab.html), four equally spaced microphones (`M1` to `M4`) sit in a row to isolate pure delay-alignment geometry without background clutter. Source **A** on the left plays sustained tones (`1000 / 3000 Hz`); source **B** on the right plays paired short taps (`3000 / 5000 Hz`). Turn your volume down first, then compare these three shared-gain mono WAV clips:

1. **[▶ Single mic M1](single.wav?raw=true)**: both rhythms remain at 100% reference power.
2. **[▶ Delay-and-sum · Steer left to A](left.wav?raw=true)**: sustained tone A stays intact (100%); short pairs from B drop below `0.01%` power.
3. **[▶ Delay-and-sum · Steer right to B](right.wav?raw=true)**: short pairs from B stay intact (100%); sustained tone A drops sharply.

At `16 kHz` (`62.5 μs` per sample), the same wavefront peak from A reaches `M1, M2, M3, M4` at samples `0, 2, 4, 6`. Delaying `M1` by 6 samples, `M2` by 4, and `M3` by 2 stacks all four copies of A cleanly at sample `6`:

![The arrivals at M1, M2 and M3 shift to sample 6, where M4 already was.](../delay-and-sum-en.svg)

Averaging the four aligned channels preserves 100% of A while spreading opposite-side B across samples `[12, 8, 4, 0]`, canceling most of its 3 and 5 kHz energy. Switching B to the `250 Hz` low tone demonstrates the low-frequency aperture limit: one period spans `64` samples, so a 12-sample spread covers less than one-fifth of a cycle and leaves **82.1% of B's single-mic power** intact. Scroll down inside `array-lab.html` to explore continuous polar and Cartesian beam patterns across $M, d, f, \theta_0$, and $\alpha_{\mathrm{dl}}$.

---

## Build & Byte-for-Byte Verification

Assets in this directory are verified by two read-only check scripts from the repository root:

1. **4-mic geometry kernel & hero stills (`export-lab.mjs`)**: the three introductory WAV files (`single.wav`, `left.wav`, `right.wav`) and both still SVGs (`../listening-room-still.svg`, `../cover/room-still.svg`) execute the exact `<script id="lab-model">` kernel inside [`array-lab.html`](array-lab.html) with one shared export gain. From the repository root, run:

```bash
# Regenerate both still SVGs and the 3 introductory WAV files
node assets/readme/lab/export-lab.mjs

# Read-only byte-identity check (modifies no files)
node assets/readme/lab/export-lab.mjs --check
```

2. **Bundling & offline real-audio gate for the other 6 interactive labs ([`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py))**: `doa-lab.html`, `aec-lab.html`, `wpe-lab.html`, `separation-lab.html`, `tracking-lab.html`, and `pipeline-lab.html` are bundled from `scripts/labs/core/` (including the pure-JS multichannel WAV parser `loadRealMultiChannelWav()` and manifest loader `loadRealAudioBundle()`) and their per-lab scripts into zero-CDN single-file HTML pages. Every build and `--check` validates all primary and `extraChapters` links across all 7 labs, blocks external audio URLs and CDNs, and -- whenever `real_audio/` is populated -- validates `real_audio/MANIFEST.json` RIFF/WAVE headers, SHA-256 digests, channel counts, sample rates, licenses, and zero-synthetic enforcement:

```bash
# Rebuild all 6 bundled lab HTML files (add --lab <id>, e.g. --lab separation, for a single lab)
.venv/bin/python scripts/labs/build_labs.py

# Read-only byte-identity and offline-audio gate check (also supports --lab <id>)
.venv/bin/python scripts/labs/build_labs.py --check
```

---

## Integration Reference: URL Parameters & `iframe/postMessage` Protocol

All 7 labs share one query-parameter and cross-frame messaging contract so they work both standalone and embedded inside chapter pages via `<iframe>`:

- **Language (`?lang=zh` / `?lang=en`)**: defaults to Chinese; append `?lang=en` to launch directly in English (for example `separation-lab.html?lang=en`).
- **Top-bar 7-lab switcher & direct chapter links**: in standalone mode (without `?embed=1`), all 7 labs render a consistent compact 7-lab switcher bar in the top navigation (highlighting the active lab with `aria-current="page"`, linking sibling labs via same-directory relative URLs, and preserving `?lang=en` in English mode). Each lab also links back to its source chapters (`array-lab.html` links Chapters 3 and 5; `pipeline-lab.html` links Chapters 10, 11, and 14).
- **Compact embed mode (`?embed=1`)**: hides the standalone navigation bar and footer, tightens padding, and keeps compact language and share-link buttons in the header (for example `doa-lab.html?embed=1&lang=en`).
- **Shareable state**: clicking **Copy link** builds a URL preserving active sliders, switches, and language (stripping `embed=1`).
- **Cross-frame `postMessage` protocol**:
  - `masp:lab:resize`: a `ResizeObserver` reports `{ type: "masp:lab:resize", labId, height }` to the host page for automatic iframe height fitting (`labId` values: `array`, `doa`, `aec`, `wpe`, `separation`, `tracking`, `pipeline`).
  - `masp:audio:play` and `masp:audio:pause`: audio-enabled labs notify the host with `{ type: "masp:audio:play", labId }` when playback starts and listen for `{ type: "masp:audio:pause" }` (and hyphenated `masp-audio-pause`) to pause automatically so multiple labs on one page never talk over each other.

Continue to [Chapter 5: Beamforming](../../../chapters_en/05_beamforming.md), [Chapter 8: Speech Separation](../../../chapters_en/08_speech-separation.md), or [return to the English README](../../../README_EN.md).
