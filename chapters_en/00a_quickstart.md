🌐 [简体中文](../chapters/00a_quickstart.md) ｜ **English**

> Quick-Start · Previous: [Overview](00_overview.md) | Next: [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) | [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## Quick-Start: 15-Minute Hands-On Lab and Study Roadmap

Right after finishing the [Overview](00_overview.md), pause for 15 minutes before opening Chapter 0's derivations. Most newcomers stall on array textbooks not because the algebra is impossible, but because they hit dense complex matrices before ever hearing a real comparison or running a working experiment.

Written for undergraduates, first-year graduate students, and engineers new to audio front ends, this warm-up skips heavy proofs. It walks you through four concrete wins: listening to real recordings and zero-install browser labs, setting up pure NumPy in five minutes, running one command for a two-mic experiment while learning to read the three core plot types, and choosing your study roadmap.

---

### 1. Zero-Install Browser Lab & 5-Minute Local Setup

Before opening a terminal, spend three minutes hearing why multiple microphones beat a single mic. The repository ships six zero-install interactive browser labs that compute audio locally in your browser—no Python setup and no microphone permission needed. Start with the [online four-mic lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) (or open [`array-lab.html`](../assets/readme/lab/array-lab.html) offline; see the [lab guide](../assets/readme/lab/README_EN.md)) and try two quick listening checks:

1. **Hear spatial steering**: Compare single mic `M1` against steering left to source **A** (`1000 / 3000 Hz` tones) and right to source **B** (`3000 / 5000 Hz` taps). When you steer to A, delay alignment and averaging leave less than `0.01%` of B's single-microphone power.
2. **Spot the low-frequency limit**: Keep steering left to A and check *"Switch B on the right to a 250 Hz low tone."* Neither the geometry nor the delays changed, yet B leaks back at `82.1%` power because four mics span under one-fifth of a `250 Hz` cycle—motivating superdirective and adaptive arrays in [Chapter 5](05_beamforming.md).

Next, open the [online DOA & spatial spectrum sandbox](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) (local [`doa-lab.html`](../assets/readme/lab/doa-lab.html)) and drag the source angle slider to watch arrival delays and spectrum peaks track together. As you progress through the book, all six browser labs work both online and offline:

| Interactive Browser Lab | Online & Local Links | Core Behavior to Explore (Chapter) |
|---|---|---|
| 4-Mic Beamforming Lab | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) \| [`array-lab.html`](../assets/readme/lab/array-lab.html) | Delay alignment, steering, and the low-frequency limit ([Chapters 1, 5](05_beamforming.md)) |
| DOA & Spatial Spectrum Sandbox | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) \| [`doa-lab.html`](../assets/readme/lab/doa-lab.html) | Time-delay peak search, mainlobe width, and front–back mirror ([Chapter 4](04_doa-estimation.md)) |
| Acoustic Echo Cancellation Lab | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) \| [`aec-lab.html`](../assets/readme/lab/aec-lab.html) | Far-end echo convergence and double-talk weight freeze ([Chapter 6](06_aec.md)) |
| WPE Blind Dereverberation Lab | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) \| [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html) | Preserving early direct speech while trimming late reverberation tails ([Chapter 7](07_wpe-dereverberation.md)) |
| Multi-Source Tracking Sandbox | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) \| [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html) | Smoothing noisy bearing detections across moving speakers ([Chapter 9](09_source-tracking.md)) |
| End-to-End Front-End Pipeline | [Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) \| [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html) | Cascading AEC, dereverberation, localization, and beamforming ([Chapter 10](10_engineering-practice.md)) |

Synthetic signals isolate one mechanism at a time, whereas real rooms add reverberation and overlapping talkers. The repository includes four 15-mic real-room clips from the public LOCATA dataset (48 kHz, shared export gain 4; see the [dataset notice](../assets/readme/cases/locata/NOTICE.txt) and [level plot](../assets/readme/cases/locata/levels-en.svg)). Lower your volume and compare them in order:

| Listening Order & WAV File | Processing Stage | Audible Result & 300–3400 Hz Interferer-Only Reduction |
|---|---|---|
| 1. [Raw single mic `before.wav`](../assets/readme/cases/locata/before.wav) | Raw channel 7 reference | Target talker A, interferer B, and room reverberation all mixed (`0.00 dB` baseline) |
| 2. [15-mic Delay-and-Sum `after.wav`](../assets/readme/cases/locata/after.wav) | Offline DSB steered to A | A stays clear while the B-only window drops by about `8.96 dB` |
| 3. [15-mic Loaded MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav) | Adaptive minimum-variance beamformer | Places a deeper null toward B, reducing the B-only window by about `16.38 dB` |
| 4. [MVDR + Postfilter `focus.wav`](../assets/readme/cases/locata/focus.wav) | Full-band MVDR with B monitor | Offline geometry-assisted demo; B-only drops about `21.90 dB` with modest target attenuation |

While the 15-mic LOCATA clips demonstrate spatial nulling against a competing talker, the **G01 4-mic Mandarin alignment clinic** isolates why delay alignment must come before averaging. Derived at 16 kHz from public AISHELL-3 male speech and measured room noise using one shared export gain, as documented in the [clinic notice](../assets/real_audio_clinic/NOTICE.txt), these three clips complement LOCATA directly:

| Listening Order & WAV File (G01 · Shared Export Gain) | Measured SNR | 2–6 kHz Target HF Change | Audible Result & Physics |
|---|---:|---:|---|
| 1. [Single-mic raw mix `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB` (ref.) | Real Mandarin male speech mixed with steady room and ambient hiss |
| 2. [Unaligned 4-mic sum `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | Summing $48^\circ$ oblique speech without delay alignment cancels 2–6 kHz highs and sounds muffled |
| 3. [Time-aligned 4-mic sum `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB` (flat) | Delay-aligned averaging preserves crisp highs while lifting overall SNR by `+4.82 dB` |

Toggle between clips 2 and 3 to hear the contrast right away. Unaligned averaging raises the broadband SNR figure yet strips `12.58 dB` from `2–6 kHz` speech clarity, whereas delay-aligned summation keeps natural timbre while cutting background hiss.

Once you clone the repository, four top-level folders tell you where all learning materials live:

| Folder | What Lives Inside | When You Will Open It |
|---|---|---|
| `chapters/` & `chapters_en/` | Bilingual Chinese and English textbook chapters and appendices | Primary reading entry point |
| `codes/chapters/` | Per-chapter pure-NumPy kernels, exercises, and WAV audio | Running starter demos, exercises, and listening |
| `assets/readme/` & `assets/real_audio_clinic/` | Six browser labs, LOCATA clips, and G01 Mandarin clinic audio | Zero-install visual demos or classroom walkthroughs |
| `figures/` & `figures_en/` | High-resolution Chinese and English numbered PNG figures | Zooming into plots or verifying axis scales |

Now spend five minutes setting up Python 3.12 or later. All starter experiments and teaching baselines use pure NumPy and run smoothly on a standard laptop CPU. The root `requirements.txt` pins NumPy, Matplotlib, and documentation tools.

From the repository root on macOS or Linux, first run `python3 --version`. If it reports a version below 3.12, use a newer installed interpreter for the first line, such as `python3.13 -m venv .venv`. Then install the dependencies and run the setup check:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --en
```

In Windows PowerShell, run these four commands:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m codes.chapters.ch00.chapter00_exercises --en
```

On success, the last command prints a summary table for the 16 Chapter 0 foundational math exercises (append `--json` for strict JSON containing `schema_version` and `exercises`) and exits with code `0`, confirming that Python, NumPy, and the tutorial modules work together.

If your first setup hits a snag, check these four quick fixes:

| Symptom | Likely Cause | One-Step Fix |
|---|---|---|
| `python3: command not found` | System binary is named `python` or missing from PATH | Run `python --version` (need `3.12+`) and build `.venv` with `python` |
| `No module named 'codes'` | Command was launched from `chapters/` or `codes/` | `cd` back to the repository root containing `requirements.txt` |
| Slow or timed-out `pip` downloads | Network congestion to default index | Re-run `pip install` with a nearby PyPI mirror via `-i <mirror_url>` |
| Installed package still missing | System global `python` ran instead of `.venv` | Always invoke `.venv/bin/python` (`.\.venv\Scripts\python.exe` on Windows) |

---

### 2. Your First 15-Minute Array Experiment: 2-Mic Delay-and-Sum & GCC-PHAT

With your environment ready, run a virtual two-microphone array that exercises both foundational spatial tasks at once: **estimating source direction** and **aligning channels to reduce noise**. Start with Figure 127 to trace the plane-wave geometry, delay peak, and SNR gain together; on narrow screens, [open Figure 127 full size](../figures_en/fig127_two_mic_quickstart_intuition.png).

![Figure 127: Two-mic plane-wave TDOA, GCC-PHAT peak, and DSB SNR gain](../figures_en/fig127_two_mic_quickstart_intuition.png)

Read Figure 127 from `(a) → (b) → (c)` to tie the geometry directly to the terminal numbers below. Panel `(a)` shows a $+30^\circ$ wave hitting `M2` first and traveling an extra $d\sin\theta = 2.0\ \mathrm{cm}$ to `M1`, yielding $\tau_{12} = +58.3\ \mu\mathrm{s}$. Panel `(b)` contrasts standard cross-correlation with GCC-PHAT, whose whitened peak sharpens at `+58.6 μs`. Panel `(c)` shows single-mic inputs (`5.99` and `5.98 dB`) rising to `8.94 dB` when aligned—approaching the `+3.01 dB` limit and beating the `8.80 dB` unaligned sum. Note the source-spectrum difference: Figure 127 uses a low-frequency-tilted speech-like spectrum to highlight GCC-PHAT's whitening advantage over standard cross-correlation—so broadband SNR differs by only `0.14 dB` (hear the high-frequency dulling of unaligned summation directly in Section 1's G01 clips)—whereas the one-command script below defaults to a flat broadband source, producing the `+6.02 → +9.04 dB` figures in the terminal table.

- **Geometry and sampling**: Two omnidirectional microphones sit symmetrically along the $x$-axis—mic 1 on the left ($x_1 = -2\ \mathrm{cm}$) and mic 2 on the right ($x_2 = +2\ \mathrm{cm}$)—separated by $d = 4\ \mathrm{cm}$ ($0.04\ \mathrm{m}$), at $f_s = 16\ \mathrm{kHz}$ ($62.5\ \mu\mathrm{s}$ per sample) and room-temperature sound speed $c = 343\ \mathrm{m/s}$.
- **Angles and true delays**: Horizontal angle $\theta$ increases clockwise from broadside ($+y$) toward $+x$. A broadside wave ($\theta = 0^\circ$) hits both mics simultaneously ($\tau_{12} = t_1 - t_2 = 0\ \mu\mathrm{s}$); at $\theta = 30^\circ$, the wave hits mic 2 first and travels $d\sin 30^\circ = 2\ \mathrm{cm}$ farther to mic 1.
- **Signal and noise**: A $2\ \mathrm{s}$ ($32000$-sample) broadband zero-mean source is mixed with independent Gaussian white noise on each channel at roughly $6\ \mathrm{dB}$ single-mic **Signal-to-Noise Ratio (SNR)**.

Before running the command, predict both numbers on scratch paper. First, compute the theoretical arrival delay at $\theta = 30^\circ$ (units: $\mathrm{m} / (\mathrm{m/s}) = \mathrm{s}$):

$$
\tau_{12} = \frac{d\sin\theta}{c} = \frac{0.04 \times \sin 30^\circ}{343.0} = \frac{0.02}{343.0} \approx 58.31\ \mu\mathrm{s}.
$$

Second, predict the ideal noise reduction from aligned equal-weight averaging. The aligned target stays at $100\%$ power. Because variance measures mean squared fluctuation, scaling a noise waveform's amplitude by $1/2$ scales its variance by $(1/2)^2 = 1/4$; summing two independent noise channels of variance $\sigma^2$ after scaling cancels cross terms and leaves output noise variance $(1/2)^2\sigma^2 + (1/2)^2\sigma^2 = \frac{1}{2}\sigma^2$, yielding power SNR gain:

$$
G_{\mathrm{DSB}} = 10\log_{10}\!\left(\frac{1}{1/2}\right) = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

Run the built-in one-command starter right from the repository root—no manual file creation needed (in Windows PowerShell, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`):

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
```

The command finishes in roughly `0.4 s` end-to-end on a standard CPU (about `30`–`140 ms` for the core math) and prints a formatted summary table. Pass `--save-dir <dir>` to export shared-gain WAV clips for listening. Under the default settings ($\theta = +30^\circ$, $d = 4\ \mathrm{cm}$, target input SNR `6.0 dB`), the measured output is:

```text
+-----------------------------+----------------------+----------------------+--------------------------------+
| Metric                      | Ground Truth / Input |      Measured Output | Delta / Note                   |
+-----------------------------+----------------------+----------------------+--------------------------------+
| Azimuth Angle               |           +30.00 deg |           +30.16 deg | err +0.16 deg                  |
| Arrival Time Diff (TDOA)    |            +58.31 us |            +58.59 us | err +0.28 us (grid 3.91 us)    |
| Signal-to-Noise Ratio (SNR) |     +6.02 dB (1 mic) | +9.04 dB (2-mic DSB) | gain +3.02 dB (limit +3.01 dB) |
| Target Signal Retention     |   100.00% (0.000 dB) | 100.00% (-0.0001 dB) | aligned target preserved       |
+-----------------------------+----------------------+----------------------+--------------------------------+
```

The snippet below extracts the core logic of `quickstart_two_mic` (omitting synthetic data generation and metric reporting) into 17 lines of pure NumPy. First, **Generalized Cross-Correlation with Phase Transform (GCC-PHAT)** whitens the cross-spectrum so only phase differences drive the delay peak; second, **Delay-and-Sum Beamforming (DSB)** shifts the later mic 1 signal back by $-\hat{\tau}_{12}$ to align with mic 2 before averaging:

```python
import numpy as np

def delay(x, tau, fs=16000):                          # Fractional delay via phase shift
    f = np.fft.rfftfreq(len(x), 1.0 / fs)
    return np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * tau), n=len(x))

# 1) GCC-PHAT: whiten cross-spectrum magnitude and zero-pad IFFT to locate delay peak
n_fft, up = 2 * len(x1), 16
G = np.fft.rfft(x1, n_fft) * np.fft.rfft(x2, n_fft).conj()
cc = np.fft.irfft(G / (np.abs(G) + 1e-12), n_fft * up)
k = int(np.floor((d / c) * fs * up))                  # Search only physical lags |tau| <= d/c
lags = np.arange(-k, k + 1)
tau_hat = lags[np.argmax(cc[lags])] / (fs * up)       # Negative indices wrap to IFFT tail
theta_hat = np.rad2deg(np.arcsin(np.clip(c * tau_hat / d, -1.0, 1.0)))

# 2) Delay-and-Sum (DSB): advance the later mic 1 by -tau_hat and average both channels
y = 0.5 * (delay(x1, -tau_hat, fs) + x2)
```

If four lines in this snippet look mysterious on first sight, here is what each one does in plain English:

1. **Why `delay` uses FFT phase rotation for a $58.31\ \mu\mathrm{s}$ shift**: At $16\ \mathrm{kHz}$, adjacent samples sit $62.5\ \mu\mathrm{s}$ apart, so $58.31\ \mu\mathrm{s}$ is less than one sample and cannot be done by shifting array indices. Splitting the signal into sinusoids with `rfft`, rotating each frequency $f$ by the phase factor `np.exp(-2j * np.pi * f * tau)`, and reassembling with `irfft` shifts the wave by any fractional delay cleanly.
2. **Why `G / (np.abs(G) + 1e-12)` leaves only phase differences**: The raw cross-spectrum `G` mixes frequency-dependent signal loudness with inter-mic phase offset. Dividing by its magnitude `np.abs(G)` (with `1e-12` preventing division by zero in silent bins) flattens all frequencies to unit amplitude so only pure arrival-time phase drives a sharp peak.
3. **Where `grid 3.91 us` in the table comes from**: The native sample step is $62.5\ \mu\mathrm{s}$. Requesting `n_fft * up` points with `up = 16` zero-pads the spectrum before `irfft`, interpolating the correlation curve onto a $16\times$ finer lag grid of $62.5 / 16 \approx 3.91\ \mu\mathrm{s}$.
4. **Why negative `lags` work directly in `cc[lags]`**: An inverse FFT produces a circular buffer where non-negative lags $0, +1, \dots$ sit at the front and negative lags $-1, -2, \dots$ sit at the tail (derived in Chapter 0 §0.2.3). Because NumPy counts negative indices backward from the end of an array, `cc[lags]` automatically gathers the full symmetric window from `-k` through `+k`.

Those 17 lines omit even-length Nyquist symmetry handling; the full reproducible implementation lives in `codes.chapters.ch00.quickstart_two_mic`, with interpolation boundaries explained in [Chapter 4 §4.2](04_doa-estimation.md#sec-4-2) and fractional delays in [Exercise E02-20](02_basics-signal-model.md#e02-20).

Check the sign right away: at $30^\circ$, mic 2 receives the sound first, so $\hat{\tau}_{12}$ is positive. Because the offline demo holds the whole clip, it advances the later mic 1 signal; a real-time system instead holds back the earlier mic 2 signal by the same duration before summing.

Now look at a geometric boundary that often surprises newcomers: **why is bearing estimation sharp near broadside, yet much noisier near endfire?**

Think of a clock hand of fixed length $d$, measuring angle $\theta$ from **12 o'clock** and watching the tip's horizontal projection $d\sin\theta$ along the horizontal axis. Passing near **12 o'clock** (broadside, $\theta = 0^\circ$), the hand stands nearly vertical, so each $1^\circ$ tilt shifts the tip's horizontal coordinate the fastest. Approaching **3 o'clock or 9 o'clock** (endfire, $\theta = \pm 90^\circ$), the hand lies nearly horizontal: tilting a few more degrees barely moves the projection, which stalls near the limit $\pm d$. Inferring the angle from that horizontal projection alone therefore magnifies a tiny measurement error near 3 or 9 o'clock into several degrees of angular error.

A two-mic array obeys the exact same sine projection law: arrival delay $\tau_{12} = (d/c)\sin\theta$ is the sound wave's horizontal projection onto the array axis. Near broadside ($\theta = 0^\circ$), $\sin\theta$ changes steeply, so a tiny lag quantization step maps to a tiny angle error. Approaching endfire ($|\theta| \to 90^\circ$), $\sin\theta$ flattens out and the slope of $\hat{\theta} = \arcsin(c\hat{\tau}_{12}/d)$, namely $1/\sqrt{1-\sin^2\theta}$, grows rapidly.

Passing `--angle 80` confirms this directly: the true lag `114.85 us` snaps to the outermost admissible grid point `113.28 us`—a lag error of just `-1.57 us`—yet the estimated angle drops to `76.26 deg` (`-3.74 deg` error). Because $\arcsin$ only spans the front half-plane $[-90^\circ, +90^\circ]$, angles such as $60^\circ$ and $120^\circ$ share the same sine; [Chapter 3 §3.1](03_array-geometry.md#sec-3-1) explains this front–back ambiguity.

Without editing any code, try four CLI sweeps with `quickstart_two_mic --en` to observe each physical principle firsthand:

| CLI Flag Added to `quickstart_two_mic --en` | Verified Output | Acoustic Principle Revealed (Chapter) |
|---|---|---|
| `--angle 0` | `0.00 us` (`+0.00 deg`), SNR gain `+2.99 dB` | Broadside waves align naturally; averaging halves independent noise power ([Chapter 1 §1.1.6](01_problem-definition.md#sec-1-1-6)) |
| `--angle 80` | `113.28 us` (`+76.26 deg`, err `-3.74 deg`), gain `+3.03 dB` | Endfire $\arcsin$ stretches lag errors into angle errors, yet noise averaging still holds ([Chapter 4 §4.2](04_doa-estimation.md#sec-4-2)) |
| `--spacing-cm 8` | True lag doubles to `116.62 us`; peak reads `117.19 us` (`+30.16 deg`) | Wider spacing amplifies timing cues while lowering the spatial aliasing frequency ([Chapter 3 §3.2.3](03_array-geometry.md#sec-3-2-3) and Fig 93) |
| `--snr-db 0` | Input `+0.02 dB` → output `+3.04 dB`; angle `+30.16 deg` | With aligned targets and uniform noise scaling, theoretical gain stays at `+3.01 dB` ([Chapter 1 §1.1.6](01_problem-definition.md#sec-1-1-6)) |

Remember that the `+3.01 dB` gain relies on two assumptions—accurate alignment and uncorrelated noise. Averaging at $30^\circ$ without delay alignment causes phase cancellation at higher frequencies (heard directly in Section 1's G01 clips and quantified in [E01-05](01_problem-definition.md#e01-05)), while identical or coherent directional interference survives simple averaging and calls for adaptive nulling in [Chapter 5 §5.4](05_beamforming.md#sec-5-4).

**Cross-checking your terminal table and Figure 127**: The three-step definitions of waveforms, spectrograms, and beampatterns are already given in [Overview Section 1](00_overview.md#demo-listening)—keeping that quick checklist handy makes all 180 numbered figures immediately approachable. Practice right away on the run you just completed: confirm that the sharp GCC-PHAT peak in Figure 127 `(b)` aligns with `+58.59 us` in the terminal table, compare the bar heights in Figure 127 `(c)` with the `+6.02 → +9.04 dB` aligned gain (recalling the spectral note above), and then inspect the envelopes in [Overview Figure 29](00_overview.md#demo-listening) alongside the live spatial spectrum in the [DOA sandbox](../assets/readme/lab/doa-lab.html).

---

### 3. Three Tailored Study Tracks (Four-Gate & Appendix C Navigation)

Now that your first array experiment works, pick a study track instead of reading every math proof upfront. Core prerequisites progress strictly linearly inside [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) (Gates 1A → 1B → 2A → 2B → 2C, with zero forward jumps).

Specialized Gate 3 tools—four-frame coordinates, $\mathrm{SO}(3)$ rotations, $z$-domain polyphase, sparse coarray tensors, convex optimization, EM, and spherical harmonics—sit in [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md). Skip them on your first pass and consult them only when needed.

Figure 128 maps all four math gates to four reader profiles; on narrow screens, [open Figure 128 full size](../figures_en/fig128_book_roadmap_tracks.png).

![Figure 128: Four-gate math dependencies and four reader study tracks](../figures_en/fig128_book_roadmap_tracks.png)

Compare the top and bottom halves of Figure 128 column by column. Across the top, solid boxes show Chapter 0's linear prerequisites—`1A` basics, `1B` phasors and STFT, and the `2A / 2B / 2C` core engine—while the dashed `03` box separates Appendix C for on-demand lookup. Along the bottom, four reader tracks align under the gates they need, and the two tables below map them to exact chapters and three actionable study paths.

Here is how every math gate maps cleanly to the book's chapters (matching the five-station interleaved roadmap in [Overview Section 4](00_overview.md)):

| Math Gate | Location | Core Tools | Chapters Unlocked |
|---|---|---|---|
| **Gate 1A** | [Chapter 0 §0.1](00_math-foundations.md#sec-0-1) | Real vectors, bearings, decibels, elementary variance | [Chapter 1](01_problem-definition.md), [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) |
| **Gate 1B** | [Chapter 0 §0.2](00_math-foundations.md#sec-0-2) | Spherical approximation, phasors, STFT, complex inner products | [Chapter 2](02_basics-signal-model.md), [Chapter 3](03_array-geometry.md) core |
| **Gate 2A** | [Chapter 0 §0.3](00_math-foundations.md#sec-0-3) | Projections, pre-whitening, SVD, Woodbury, GEV | [Chapter 4 (DOA Estimation)](04_doa-estimation.md) |
| **Gate 2B** | [Chapter 0 §0.4](00_math-foundations.md#sec-0-4) | Wirtinger gradients, MVDR/LCMV/Frost, GN–LM | [Chapter 5 (Beamforming)](05_beamforming.md), [Chapter 6 (AEC Core)](06_aec.md) |
| **Gate 2C** | [Chapter 0 §0.5](00_math-foundations.md#sec-0-5) | Complex Gaussians, CRLB, Wiener–Kalman, diffuse field | [Chapters 7–11](07_wpe-dereverberation.md) main track |
| **Gate 3** | [Appendix C](18_appendix-advanced-math.md) | Four frames, $\mathrm{SO}(3)$, convex optimization, EM, spherical harmonics | [Chapters 12–15](12_acoustic-imaging.md) & `[★★★ Specialized]` sections |

Unsure which track fits you? Match yourself in three quick lines:

- **Only one weekend free, or preparing for an overview interview** → pick the **Weekend Intuition Sprint**.
- **Taking a signal-processing course or shipping an audio front end** → pick the **Core Algorithm Engineer Track**.
- **Reproducing research papers or targeting imaging, distributed, or wearable arrays** → pick the **Research & Complete Mastery Track**.

| Study Track | Time Budget | Exact Reading Path | What You Gain |
|---|---|---|---|
| **Weekend Intuition Sprint** | ~6 hours | This page (`00a`) → [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1) → [Chapter 1](01_problem-definition.md) → [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) | Clear physical intuition for decibels, multi-mic gain, binaural cues, and product requirements without heavy matrices |
| **Core Algorithm Engineer Track** | ~4 weeks | [Gate 1A](00_math-foundations.md#sec-0-1) → [Chapter 1](01_problem-definition.md) → [Gate 1B](00_math-foundations.md#sec-0-2) → [Chapters 2–3](02_basics-signal-model.md) → [Gate 2A](00_math-foundations.md#sec-0-3) → [Chapter 4](04_doa-estimation.md) → [Gate 2B](00_math-foundations.md#sec-0-4) → [Chapters 5–6](05_beamforming.md) → [Gate 2C](00_math-foundations.md#sec-0-5) → [Chapters 7–11](07_wpe-dereverberation.md). In Chapter 6, start with the [core track](06_aec.md#sec-6-1) and return to [the advanced track](06_aec.md#sec-6-6) as needed. | Full command of DOA, beamforming, AEC, WPE, separation, tracking, real-time budgets, and acceptance specs |
| **Research & Complete Mastery Track** | Extended | Core Track + [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md) (Gate 3 on demand) + [Special Topics Chapters 12–15](12_acoustic-imaging.md) + [Source Research Manuals](../codes/chapters/ch00/research_en/README.md) | Deep mastery of acoustic imaging, distributed arrays, wearables, target extraction, and upstream reproduction |

Whichever track you pick, this calm three-step chapter rhythm keeps momentum high:

- **Read figures and intuition before algebra**: Skim each chapter's opening scene, browser lab, diagrams, and tiny worked examples first; look up any unfamiliar symbol immediately in [Appendix A](16_appendix-symbols-math.md).
- **Master the core track before branching**: Skip `[★★]` optional subsections and [Appendix C](18_appendix-advanced-math.md) Gate 3 tools on your first pass, returning to them right when a project or special topic demands them.
- **Keep the troubleshooting table close**: When real code or hardware shows divergence, clock drift, or distortion, consult [Appendix B §17.4](17_appendix-guide.md#sec-17-4) to trace symptoms directly to root causes and fixes.

---

### 4. Audio Listening Safety & One-Page Experiment Cheat Sheet

The repository ships 283 teaching synthetic and DEMAND ambient clips (279 synthetic + 4 DEMAND), supplemented by 4 LOCATA real-room recordings and 53 real-speech clinic WAVs across 12 groups (340 WAV clips total), alongside 360 runnable pure-NumPy exercises. Remember one practical rule before listening so later chapters stay focused on physics rather than repeating disclaimers:

> **Scope & Listening Safety Note**: Lower your headphone or speaker volume before opening any companion `.wav` clip, because pure tones, sweeps, and impulses sound louder than casual speech. Within each experiment, synthetic clips share one fixed export gain so level drops stay directly audible; they isolate specific physical mechanisms rather than serving as natural speech or industrial benchmarks. For real-room two-talker beamforming, listen to the 15-mic LOCATA clips in Section 1; for outdoor multi-mic averaging, try the 16-mic DEMAND riverside clips listed in the [overview audio index](00_overview.md#audio-assets).

Once your environment is ready, copy any of the five learner commands below and run them from the repository root to verify each module as you study. In Windows PowerShell, put each command on one line and replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`.

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --en
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises --en
```

| Command Order | Scope | What It Verifies for Learners |
|---:|---|---|
| 1 | `ch00` 2-Mic Starter | Reproduces 2-mic GCC-PHAT localization and DSB denoising with CLI parameter sweeps and WAV export |
| 2 | `ch00` Math Foundations | All 16 Chapter 0 foundational math exercises (geometry, phasors, matrices, Bayes) |
| 3 | `ch02–05` Spatial Baselines | STFT round-trip, GCC-PHAT, Bartlett/Capon/MUSIC, and DSB/MVDR/LCMV/GSC |
| 4 | `ch06–09` Enhancement & Tracking | AEC convergence, WPE dereverberation, PIT/SI-SDR, and Kalman/particle tracking |
| 5 | `ch12–15` Special Topics | Acoustic imaging exercises; swap `ch12` / `chapter12` for `ch13`–`ch15` for Topics II–IV |

These outputs show what to look for on your first run of the cross-chapter baselines:

- `GCC-PHAT tau12 (samples): 3.0` means mic 1 arrives 3 samples after mic 2 ($187.5\ \mu\mathrm{s}$ at $16\ \mathrm{kHz}$).
- `DSB target response` and `MVDR target response` near the complex number `1+0j` (real part $1$, imaginary part $0$—meaning unit amplitude gain and $0^\circ$ phase shift) confirm exact distortionless gain on the target.
- `STFT round-trip maximum error` around $10^{-15}$ confirms perfect analysis–synthesis reconstruction up to double-precision rounding.

For per-exercise entry points across all 360 problems and audio verification commands, open the [Code Directory Guide](../codes/chapters/README_EN.md) and the [Audio & Exercise Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md). For offline reading or the full interactive web edition, visit the [Repository Entry](../README_EN.md), download the [English PDF Handbook](../dist/microphone-array-tutorial-en.pdf) (or [GitHub Releases](https://github.com/nanless/microphone-array-tutorial/releases/latest)), or launch the local preview site with `.venv/bin/python scripts/serve_site.py --lang en --open`.

Your local setup works and your first virtual two-mic array is already running. Follow your chosen track from Section 3 into [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1)—or jump straight to [Chapter 1: Problem Definition and Binaural Inspiration](01_problem-definition.md).

---

> 📄 Page Info: 2 figures | [Back to Overview](00_overview.md) | [Repository Entry](../README_EN.md) | [PDF Handbook](../dist/microphone-array-tutorial-en.pdf)
