🌐 [简体中文](../chapters/00a_quickstart.md) ｜ **English**

> Quick-Start · Previous: [Overview](00_overview.md) | Next: [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) | [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## Quick-Start: 15-Minute Hands-On Lab and Study Roadmap

Right after finishing the [Overview](00_overview.md), pause for 15 minutes before diving into Chapter 0's derivations. Most newcomers stall on array textbooks not because the algebra is impossible, but because they hit dense complex matrices before ever hearing or running a working array.

Written for undergraduates, first-year graduate students, and engineers new to audio front ends, this warm-up skips heavy proofs. It walks you through four quick wins: a zero-install browser demo, a five-minute pure-NumPy setup, a short two-mic experiment, and a tailored study roadmap.

---

### 1. Zero-Install Browser Lab & 5-Minute Local Setup

Before opening a terminal, spend three minutes in the repository's zero-install browser lab. It synthesizes a four-microphone array inside a standalone HTML file—no Python install and no microphone permission required. [Run the four-mic lab online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en). After downloading the repository, you can also open [`array-lab.html`](../assets/readme/lab/array-lab.html) offline. The [lab guide](../assets/readme/lab/README_EN.md) explains the controls.

Once the page loads, try two quick listening checks while watching the sample-alignment animation:

1. **Hear spatial steering**: Compare single mic `M1` against steering left to source **A** (`1000 / 3000 Hz` tones) and right to source **B** (`3000 / 5000 Hz` taps). Simple delay alignment and averaging drops opposite-side high-frequency interference below `0.01%` of single-mic power.
2. **Spot the low-frequency limit**: Keep steering left to A and check *"Switch B on the right to a 250 Hz low tone."* Neither the geometry nor the delays changed, yet B leaks back at `82.1%` power because 12 samples span under one-fifth of a `250 Hz` cycle—motivating superdirective and adaptive arrays in [Chapter 5](05_beamforming.md).

Once you clone the repository, five top-level folders tell you where everything lives:

| Folder | What Lives Inside | When You Will Open It |
|---|---|---|
| `chapters/` & `chapters_en/` | Bilingual Chinese and English textbook chapters and appendices | Primary reading entry point |
| `codes/chapters/` | Per-chapter pure-NumPy kernels, exercises, and WAV audio | Verifying examples, running exercises, listening |
| `assets/readme/lab/` | Zero-install 4-mic interactive browser lab and clips | Instant listening demos or classroom walkthroughs |
| `figures/` & `figures_en/` | High-resolution Chinese and English numbered PNG figures | Zooming into plots or verifying axis scales |
| `scripts/` & `tests/` | Style linter, website/PDF builders, and regression tests | Checking setup health or verifying edits |

Use Python 3.12 or later for this environment. Every educational algorithm here runs in transparent pure NumPy. The root `requirements.txt` installs just six lightweight packages (`numpy`, `matplotlib`, and documentation tools)—no GPU or deep-learning framework needed.

From the repository root, run four commands to create an isolated virtual environment and run a quick health check:

```bash
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
```

On Windows PowerShell, change line 1 to `python -m venv .venv` and replace `.venv/bin/pip` and `.venv/bin/python` with `.venv\Scripts\pip` and `.venv\Scripts\python`. A healthy run exits with code `0`, prints JSON with `schema_version` and `exercises` verifying all 16 Chapter 0 math problems, and modifies no files.

If your first setup hits a snag, check these four quick fixes:

| Symptom | Likely Cause | One-Step Fix |
|---|---|---|
| `python3: command not found` | System binary is named `python` or missing from PATH | Run `python --version` (need `3.12+`) and build `.venv` with `python` |
| `No module named 'codes'` | Command was launched from `chapters/` or `codes/` | `cd` back to the repository root containing `requirements.txt` |
| Slow or timed-out `pip` downloads | Network congestion to default index | Re-run `pip install` with a nearby PyPI mirror via `-i <mirror_url>` |
| Installed package still missing | System global `python` ran instead of `.venv` | Always invoke `.venv/bin/python` (`.venv\Scripts\python` on Windows) |

Once the JSON summary prints cleanly, your local setup is ready for your first hands-on array script.

---

### 2. Your First 15-Minute Array Experiment: 2-Mic Delay-and-Sum & GCC-PHAT

In roughly a short example in pure NumPy, you can build a complete virtual two-microphone array from scratch. The script exercises both foundational spatial tasks at once: **estimating source direction** and **aligning channels to reduce noise**.

Start with the physical geometry so every printed number makes immediate sense:

```text
                      +y (broadside, theta = 0 deg)
                       ^
                       |        /  incoming plane wave, theta = +30 deg
                       |      /    (hits M2 first; extra path d*sin30° = 2 cm to M1)
                       |    /
        M1 (x = 0) ----+---- M2 (x = 4 cm) ---> +x
               |<--- d = 4 cm --->|
```

- **Geometry and sampling**: Two omnidirectional microphones sit $d = 4\ \mathrm{cm}$ ($0.04\ \mathrm{m}$) apart along the $x$-axis at $f_s = 16\ \mathrm{kHz}$ ($62.5\ \mu\mathrm{s}$ per sample) and room-temperature sound speed $c = 343\ \mathrm{m/s}$.
- **Angles and true delays**: Horizontal angle $\theta$ increases clockwise from broadside ($+y$) toward $+x$. A broadside wave ($\theta = 0^\circ$) hits both mics simultaneously ($\tau_{12} = t_1 - t_2 = 0\ \mu\mathrm{s}$); at $\theta = 30^\circ$, the wave hits mic 2 first and travels $d\sin 30^\circ = 2\ \mathrm{cm}$ farther to mic 1.
- **Signal and noise**: We synthesize a $2\ \mathrm{s}$ ($32000$-sample) broadband zero-mean source and add independent Gaussian white noise to each channel at roughly $6\ \mathrm{dB}$ single-mic **Signal-to-Noise Ratio (SNR)**.

Before running the script, predict both numbers on scratch paper. First, compute the theoretical arrival delay at $\theta = 30^\circ$ (units: $\mathrm{m} / (\mathrm{m/s}) = \mathrm{s}$):

$$
\tau_{12} = \frac{d\sin\theta}{c} = \frac{0.04 \times \sin 30^\circ}{343.0} = \frac{0.02}{343.0} \approx 58.31\ \mu\mathrm{s}.
$$

Second, predict the ideal noise reduction from aligned equal-weight averaging. The aligned target stays at $100\%$ power, while two independent noises of variance $\sigma^2$ scaled by $1/2$ sum to variance $(1/2)^2\sigma^2 + (1/2)^2\sigma^2 = \frac{1}{2}\sigma^2$, yielding power SNR gain:

$$
G_{\mathrm{DSB}} = 10\log_{10}\!\left(\frac{1}{1/2}\right) = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

The script runs two classic stages. First, **Generalized Cross-Correlation with Phase Transform (GCC-PHAT)** estimates the delay $\hat{\tau}_{12}$ and bearing $\hat{\theta}$ from the noisy pair. Second, **Delay-and-Sum Beamforming (DSB)** aligns mic 1 by $-\hat{\tau}_{12}$, averages both channels, and reports the SNR gain.

Save the script below as `first_array_lab.py` and run `.venv/bin/python first_array_lab.py` from the repository root:

```python
import numpy as np

fs, n, d, c, up = 16000, 32000, 0.04, 343.0, 16
rng = np.random.default_rng(2026)
freqs = np.fft.rfftfreq(n, 1.0 / fs)

def delay(x, tau):
    ph = np.exp(-2j * np.pi * freqs * tau); ph[-1] = 1.0
    return np.fft.irfft(np.fft.rfft(x) * ph, n)

S = np.fft.rfft(rng.standard_normal(n)); S[0] = S[-1] = 0.0
s = np.fft.irfft(S, n); s /= np.std(s)
v1, v2 = 0.5 * rng.standard_normal(n), 0.5 * rng.standard_normal(n)

for deg in (0.0, 30.0):
    tau = d * np.sin(np.deg2rad(deg)) / c
    s1, s2 = delay(s, tau), s
    x1, x2 = s1 + v1, s2 + v2
    G = np.fft.rfft(x1, 2 * n) * np.fft.rfft(x2, 2 * n).conj()
    cc = np.fft.irfft(G / (np.abs(G) + 1e-12), 2 * n * up)
    k = int(np.floor((d / c) * fs * up))
    lags = np.arange(-k, k + 1)
    tau_hat = lags[np.argmax(cc[lags])] / (fs * up)
    deg_hat = np.rad2deg(np.arcsin(np.clip(c * tau_hat / d, -1.0, 1.0)))
    correction = -tau_hat
    y_sig = 0.5 * (delay(s1, correction) + s2)
    y_noi = 0.5 * (delay(v1, correction) + v2)
    target_db = 10 * np.log10(np.mean(y_sig**2) / np.mean(s2**2))
    snr_in = np.mean(s2**2) / (0.5 * (np.mean(v1**2) + np.mean(v2**2)))
    gain = 10 * np.log10((np.mean(y_sig**2) / np.mean(y_noi**2)) / snr_in)
    print(f"theta={deg:4.1f} deg | true={tau*1e6:5.2f} us | "
          f"GCC-PHAT={tau_hat*1e6:5.2f} us ({deg_hat:4.1f} deg) | "
          f"DSB gain={gain:+.2f} dB | target={target_db:.5f} dB")
```

With these parameters and random seed, the final column shows the change in target power relative to one microphone:

```text
theta= 0.0 deg | true= 0.00 us | GCC-PHAT= 0.00 us ( 0.0 deg) | DSB gain=+2.99 dB | target=0.00000 dB
theta=30.0 deg | true=58.31 us | GCC-PHAT=58.59 us (30.2 deg) | DSB gain=+3.02 dB | target=-0.00007 dB
```

If `rfft` and `irfft` are new to you, these four rows summarize what each block does:

| Code Block | Role | Beginner Reading Tip |
|---|---|---|
| `delay(x, tau)` | Applies an arbitrary fractional delay | Multiplies the one-sided spectrum by linear phase and keeps Nyquist real (`1.0`) |
| `S / s / v1, v2` | Builds broadband signal and white noise | Zeroing DC and Nyquist prevents shift distortion; noise std `0.5` gives ~`6 dB` SNR |
| `G / cc / tau_hat` | Estimates lag and bearing via GCC-PHAT | Zero-padding the inverse FFT by `up = 16` refines the grid from `62.5 us` to `3.91 us` |
| `y_sig / y_noi / gain` | Runs Delay-and-Sum and measures SNR gain | Tracks signal and noise components separately so overall volume scaling cannot fool SNR |

Keep three plain-language takeaways from these two output lines—they explain why arrays work:

Only sampled lags satisfying $|\tau|\le d/c$ enter the search. Both components use the same correction, allowing compensation to be disabled without changing the direction estimate.

1. **Direction lives in arrival delay, and phase whitening sharpens the peak**: The cross-spectrum `G` rotates linearly with frequency as $-2\pi f\tau_{12}$. Dividing by `|G|` keeps pure phase so every frequency adds constructively at the true lag, pinning down both broadside `0.00 us` (`0.0 deg`) and `58.59 us` (`30.2 deg`, the closest grid bin to `58.31 us`).
2. **Aligned averaging preserves speech and halves independent noise for $+3.01\ \mathrm{dB}$**: Exact delay compensation preserves all target power. Using the estimated delay at $30^\circ$ retains about $99.9983\%$ of target power, so the change rounds to $-0.00007$ dB while cutting equal-variance uncorrelated noise power in half. Over $32000$ finite samples, the measured `+2.99 dB` and `+3.02 dB` sit within $\pm 0.02\ \mathrm{dB}$ of the $+3.01\ \mathrm{dB}$ theoretical limit.
3. **Gain relies on accurate alignment and uncorrelated noise**: Start from the original script for each change below and compare the delay estimate and SNR gain.

| One-Line Edit to Try | Verified Output | Acoustic Principle Revealed (Chapter Link) |
|---|---|---|
| Change `correction = -tau_hat` to `correction = 0.0` at $30^\circ$ | Target drops `-2.69 dB`; SNR gain falls to `+0.30 dB` | Unaligned averaging cancels high-frequency speech ([Chapter 1](01_problem-definition.md)) |
| Set `v2 = v1` at $0^\circ$ | SNR gain drops to `+0.00 dB` | Identical correlated noise adds in phase with speech ([Chapter 5](05_beamforming.md)) |
| Change noise std `0.5` to `1.0` (`0 dB` SNR) | Still finds `58.59 us` (`30.2 deg`) and `+3.02 dB` gain | Linear DSB gain depends on mic count and correlation, not input level ([Chapter 1](01_problem-definition.md)) |
| Double spacing `d = 0.04` to `0.08` | True lag doubles to `116.62 us`; peak hits `117.19 us` | Wider aperture sharpens timing cues but risks spatial aliasing ([Chapter 3](03_array-geometry.md)) |

---

### 3. Three Tailored Study Tracks (Four-Gate & Appendix C Navigation)

Now that your first array experiment works, pick a study track instead of reading every math proof upfront. Core prerequisites progress strictly linearly inside [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) (Gates 1A → 1B → 2, with zero forward jumps).

Specialized Gate 3 tools—four-frame coordinates, $\mathrm{SO}(3)$ rotations, $z$-domain polyphase, sparse coarray tensors, convex optimization, EM, and spherical harmonics—sit in [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md). Skip them on your first pass and consult them only when needed.

Here is how the four gates map cleanly to every chapter:

| Math Gate | Location | Core Tools | Chapters Unlocked |
|---|---|---|---|
| **Gate 1A** | [Chapter 0 §0.1](00_math-foundations.md#sec-0-1) | Real vectors, bearings, decibels, elementary variance | [Chapter 1](01_problem-definition.md), [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) |
| **Gate 1B** | [Chapter 0 §0.2](00_math-foundations.md#sec-0-2) | Spherical approximation, phasors, STFT, complex inner products | [Chapter 2](02_basics-signal-model.md), [Chapter 3](03_array-geometry.md) core |
| **Gate 2** | [Chapter 0 §0.3–§0.5](00_math-foundations.md#sec-0-3) | SVD, Woodbury, GEV, Wirtinger derivatives, Bayes | [Chapters 4–11](04_doa-estimation.md) main track |
| **Gate 3** | [Appendix C](18_appendix-advanced-math.md) | Four frames, $\mathrm{SO}(3)$, convex optimization, EM, spherical harmonics | [Chapters 12–15](12_acoustic-imaging.md) & `[★★]` optional sections |

Unsure which track fits you? Match yourself in three quick lines:

- **Only one weekend free, or preparing for an overview interview** → pick the **Weekend Intuition Sprint**.
- **Taking a signal-processing course or shipping an audio front end** → pick the **Core Algorithm Engineer Track**.
- **Reproducing research papers or targeting imaging, distributed, or wearable arrays** → pick the **Research & Complete Mastery Track**.

| Study Track | Time Budget | Exact Reading Path | What You Gain |
|---|---|---|---|
| **Weekend Intuition Sprint** | ~6 hours | This page (`00a`) → [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1) → [Chapter 1](01_problem-definition.md) → [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) | Clear physical intuition for decibels, multi-mic gain, binaural cues, and product requirements without heavy matrices |
| **Core Algorithm Engineer Track** | ~4 weeks | [Chapter 0](00_math-foundations.md) (strictly linear Gates 1A → 1B → 2, no jumps) → [Chapters 1–11](01_problem-definition.md) (read [Chapter 6 AEC](06_aec.md) Core Main Track first; treat `[★★]` sections as optional) | Full command of DOA, beamforming, AEC, WPE, separation, tracking, real-time budgets, and acceptance specs |
| **Research & Complete Mastery Track** | Extended | Core Track + [Appendix C Advanced Math Toolbox](18_appendix-advanced-math.md) (Gate 3 on demand) + [Special Topics Chapters 12–15](12_acoustic-imaging.md) + [Source Research Manuals](../codes/chapters/ch00/research_en/README.md) | Deep mastery of acoustic imaging, distributed arrays, wearables, target extraction, and upstream reproduction |

Whichever track you pick, this calm three-step chapter rhythm keeps momentum high:

- **Read figures and intuition before algebra**: Skim each chapter's opening scene, diagrams, and tiny worked examples first; look up any unfamiliar symbol immediately in [Appendix A](16_appendix-symbols-math.md).
- **Master the core track before branching**: Skip `[★★]` optional subsections and [Appendix C](18_appendix-advanced-math.md) Gate 3 tools on your first pass, returning to them right when a project or special topic demands them.
- **Keep the troubleshooting table close**: When real code or hardware shows divergence, clock drift, or distortion, consult [Appendix B §17.4](17_appendix-guide.md#sec-17-4) to trace symptoms directly to root causes and fixes.

---

### 4. Audio Listening Safety & One-Page Experiment Cheat Sheet

The repository ships 283 companion audio clips and 360 runnable pure-NumPy exercises. Remember one practical rule before listening so later chapters stay focused on physics rather than repeating disclaimers:

> **Scope & Listening Safety Note**: Lower your headphone or speaker volume before opening any companion `.wav` clip, because pure tones, sweeps, and impulses sound louder than casual speech. Within each experiment, synthetic clips share one fixed export gain so level drops stay directly audible; they isolate specific physical mechanisms rather than serving as natural speech or industrial benchmarks. For real-room acoustics, start with the homepage 15-mic LOCATA demo and 16-mic DEMAND outdoor recording in the [Overview Companion Audio Index](00_overview.md#audio-assets).

The cheat sheet below collects the six core runnable entry points. Run every command from the repository root using `.venv/bin/python` (`.venv\Scripts\python` on Windows); all six are read-only and never modify published audio or figures:

| Scope | Runnable Command | What It Verifies |
|---|---|---|
| `ch00` Math Foundations | `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises` | All 16 Chapter 0 foundational math exercises (geometry, phasors, matrices, Bayes) |
| `ch02–05` Spatial Baselines | `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines` | STFT round-trip, GCC-PHAT, Bartlett/Capon/MUSIC, and DSB/MVDR/LCMV/GSC |
| `ch06–09` Enhancement & Tracking | `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines` | AEC convergence, WPE dereverberation, PIT/SI-SDR, and Kalman/particle tracking |
| `ch12–15` Special Topics | `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` | Acoustic imaging exercises; swap `ch12` / `chapter12` for `ch13`–`ch15` for Topics II–IV |
| `style_lint.py` Prose Check | `.venv/bin/python scripts/style_lint.py` | Read-only check for paragraph length, parentheses depth, and clear textbook prose |
| `unittest` Test Suite | `.venv/bin/python -m unittest discover -s tests -v` | Full regression suite covering educational kernels, numerical bounds, and assets |

When running the cross-chapter baselines for the first time, three quick cues decode the printed output:

- `GCC-PHAT tau12 (samples): 3.0` means mic 1 arrives 3 samples after mic 2 ($187.5\ \mu\mathrm{s}$ at $16\ \mathrm{kHz}$).
- `DSB target response` and `MVDR target response` near `1+0j` confirm exact distortionless gain on the target.
- `STFT round-trip maximum error` around $10^{-15}$ confirms perfect analysis–synthesis reconstruction up to double-precision rounding.

For per-exercise entry points across all 360 problems and read-only checks across all 32 audio manifests, open the [Code Directory Guide](../codes/chapters/README_EN.md) and the [Audio & Exercise Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

Your local setup works and your first virtual two-mic array is already running. Follow your chosen track from Section 3 into [Chapter 0 Gate 1A](00_math-foundations.md#sec-0-1)—or jump straight to [Chapter 1: Problem Definition and Binaural Inspiration](01_problem-definition.md).

---

> 📄 Page Info: 0 figures | [Back to Overview](00_overview.md)
