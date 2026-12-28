🌐 [简体中文](../chapters/00a_quickstart.md) ｜ **English**

> Quick-Start · Previous: [Course Overview](00_overview.md) | Next: [Chapter 1: Problem Definition & Binaural Inspiration](01_problem-definition.md) | [On-Demand Math Warm-Up (Ch. 0)](00_math-foundations.md)

---

## Quick-Start: 15-Minute Two-Mic Boot Camp

After finishing the [Course Overview](00_overview.md), skip the wall of equations for now. Newcomers rarely stall on array processing because the math is impossible; they stall because they hit pages of complex matrices before ever hearing an array work or running a two-mic script.

In the next 15 minutes you will do three concrete things. First, **hear spatial steering and real-speech comparisons directly in your browser**. Second, **work out two-mic `+3 dB` denoising with a ruler shortcut and an integer coin-flip tally**. Third, **run 15 lines of pure NumPy plus the `toy01` fault test** using `numpy` alone. Afterward, you can bypass Chapter 0 and head straight into [Chapter 1](01_problem-definition.md).

---

### 1. Listen First: 7 Zero-Install Browser Labs & Real Speech

Before opening a terminal, spend three minutes hearing why multiple microphones pick out a direction. The book ships **7 zero-install browser labs** that compute audio locally in real time—no Python install and no microphone permission required. Open the [online 4-mic beamforming lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) (or open [`array-lab.html`](../assets/readme/lab/array-lab.html?lang=en) offline; instructions in [`README_EN.md`](../assets/readme/lab/README_EN.md)):

1. **Hear directional pickup**: Listen to single mic `M1`, then toggle between steering left to **A** (`1000 / 3000 Hz` tones) and right to **B** (`3000 / 5000 Hz` taps). When steered to A, delay alignment and averaging leave under `0.01%` of B's single-mic power.
2. **Hear the low-frequency physical wall**: Keep steering left to A and check *"Switch B to 250 Hz low tone."* Neither mic positions nor delays changed, yet B leaks back at about `82.1%` power. At `250 Hz`, the wavelength spans `1.37 m`, so four closely spaced mics barely see any phase shift—explaining why [Chapter 5](05_beamforming.md) introduces adaptive and superdirective beamformers.

As you move through the book, pair each chapter with its interactive browser lab (all seven run online or offline by double-clicking):

| Interactive Browser Lab | Online & Local Links | Core Phenomenon to Experience (Chapter) |
|---|---|---|
| 4-Mic Beamforming Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) \| [`array-lab.html`](../assets/readme/lab/array-lab.html?lang=en) | Delay alignment, directional pickup, low-frequency limits & grating lobes ([Chapters 1, 3, 5](05_beamforming.md)) |
| DOA Localization Sandbox | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) \| [`doa-lab.html`](../assets/readme/lab/doa-lab.html?lang=en) | Delay peak search, spatial spectra, coherent collapse & aliasing ([Chapter 4](04_doa-estimation.md)) |
| AEC Interactive Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) \| [`aec-lab.html`](../assets/readme/lab/aec-lab.html?lang=en) | Far-end echo convergence, double-talk freeze, clipping & circular aliasing ([Chapter 6](06_aec.md)) |
| WPE Blind Dereverberation Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) \| [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html?lang=en) | Guard delay $\Delta$ and late reverberation tail reduction ([Chapter 7](07_wpe-dereverberation.md)) |
| Blind Speech Separation Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html?lang=en) \| [`separation-lab.html`](../assets/readme/lab/separation-lab.html?lang=en) | Unmixing Gaussian bell curves into sparse peaks & fixing permutation chaos ([Chapter 8](08_speech-separation.md)) |
| Multi-Source Tracking Sandbox | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) \| [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html?lang=en) | Reflection gating, particle resampling & $\pm 179^\circ$ circular averaging ([Chapter 9](09_source-tracking.md)) |
| End-to-End Pipeline Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) \| [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html?lang=en) | Cascade latency, true RTF, clock-drift countdown & hear-through comb filtering ([Chapters 10, 14](10_engineering-practice.md)) |

Synthetic tones isolate individual laws, while real speech tests your ears immediately. Lower your headphone volume and audition **G01: 4-Mic Mandarin Alignment** from the Real-Audio Listening Clinic (16 kHz, built from public AISHELL-3 speech and real room noise under one shared export gain; licenses in [`NOTICE.txt`](../assets/real_audio_clinic/NOTICE.txt)):

| Listening Order & Clip (G01 · Shared Export Gain) | Measured SNR | 2–6 kHz HF Change | Audible Effect & Physics |
|---|---:|---:|---|
| 1. [Single-mic raw mix `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB` (ref.) | Mandarin male voice mixed with room and broadband hiss |
| 2. [Unaligned 4-mic sum `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | Ignoring $48^\circ$ oblique delays cancels 2–6 kHz sibilants and muffles speech |
| 3. [Time-aligned 4-mic sum `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB` (flat) | Aligning delays first keeps crisp highs and lifts SNR by `+4.82 dB` |

To hear 15 microphones suppress a competing talker in a real reverberant room, audition the bundled **LOCATA 15-mic demo** next (48 kHz, shared gain 4; details in [`NOTICE.txt`](../assets/readme/cases/locata/NOTICE.txt) and [`levels-en.svg`](../assets/readme/cases/locata/levels-en.svg)): [single mic `before.wav`](../assets/readme/cases/locata/before.wav) → [delay-and-sum `after.wav`](../assets/readme/cases/locata/after.wav) (`8.96 dB` interferer drop) → [loaded MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav) (`16.38 dB` drop) → [MVDR + postfilter `focus.wav`](../assets/readme/cases/locata/focus.wav) (`21.90 dB` drop).

---

### 2. Ruler Mental Math & The Integer Coin-Flip Ledger

Now that you have heard the effect, Figure 183 unpacks why aligning and averaging two mics lowers noise in three comic panels (on narrow screens, [open Figure 183 full size](../figures_en/fig183_two_mic_align_comic.png)):

![Figure 183: Three-step comic of two-mic delay alignment—aligning speech while canceling noise](../figures_en/fig183_two_mic_align_comic.png)

Read Figure 183 from left to right. In Panel 1, the two waveforms are offset by `0.25 ms` (4 samples), so naive averaging weakens speech peaks. In Panel 2, advancing the lagging mic 2 by `0.25 ms` snaps speech peaks into lockstep while both independent noise floors stay uncorrelated. In Panel 3, averaging preserves speech completely while halving independent noise power, boosting SNR by roughly `+3 dB`.

#### Ruler Mental-Math Shortcut: `3.4 cm ≈ 100 μs` vs. `62.5 μs` Per Sample

Skip memorizing formulas by keeping one physical ruler in mind. At room temperature, sound travels at roughly $c = 343\ \mathrm{m/s}$, meaning **sound covers $3.43\ \mathrm{cm}$ in exactly $100\ \mu\mathrm{s}$**:

$$
3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}.
$$

Compare that ruler against one sample interval at standard $16\ \mathrm{kHz}$ speech sampling. At $16000$ samples per second, adjacent samples sit $1 / 16000 = 62.5\ \mu\mathrm{s}$ apart (a travel distance of $2.14\ \mathrm{cm}$).

Plug in our starter two-mic array: two mics sit $d = 4\ \mathrm{cm}$ apart, and a wave arrives from $\theta = +30^\circ$ on the right. Sound hits right mic $M_2$ first, then travels an extra horizontal projection $d\sin 30^\circ = 4 \times 0.5 = 2.0\ \mathrm{cm}$ to reach left mic $M_1$. By our "$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$" rule, $2.0\ \mathrm{cm}$ is just over half of $3.4\ \mathrm{cm}$, giving about $58\ \mu\mathrm{s}$ (exact value: $\tau_{12} = 0.02 / 343 \approx 58.31\ \mu\mathrm{s}$).

Notice a striking engineering consequence: **$58.31\ \mu\mathrm{s}$ is shorter than one $16\ \mathrm{kHz}$ sample interval ($62.5\ \mu\mathrm{s}$)!** Real arrays therefore cannot align channels merely by shifting array indices by integer steps; they require **fractional-sample (subsample)** shifts via frequency-domain phase rotation or interpolation.

#### Grade-School Integer Ledger: Why Averaging Halves Independent Noise (`+3.01 dB`)

Instead of quoting $\operatorname{Var}(\frac{v_1+v_2}{2}) = \frac{1}{2}\sigma^2$, verify it with four integer outcomes. Suppose that after alignment both mics capture target speech amplitude **`+2`**, plus independent white noise taking **`+2`** or **`-2`** with equal probability (single-mic noise energy $(\pm 2)^2 = 4$). Average the two channels via $y = (\text{mic}_1 + \text{mic}_2) / 2$:

- **Aligned speech stays in phase**: $(2 + 2) / 2 = 2$, so speech amplitude stays `2` and energy remains $2^2 = 4$ ($100\%$ intact).
- **Independent noise has four equally likely pairs**:
  - `(+2, +2)` → average `+2`, output noise energy $2^2 = 4$;
  - `(-2, -2)` → average `-2`, output noise energy $(-2)^2 = 4$;
  - `(+2, -2)` → average `0`, output noise energy $0$;
  - `(-2, +2)` → average `0`, output noise energy $0$.

Averaging across all four equally likely outcomes gives output noise energy $(4 + 4 + 0 + 0) / 4 = 2$—**exactly half** of the single-mic noise energy `4`. Target power holds steady while noise power halves, doubling SNR:

$$
G_{\mathrm{DSB}} = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

This tiny ledger also exposes both failure modes immediately. If both mics see identical in-phase noise (only `(+2,+2)` and `(-2,-2)`—**correlated noise**), average noise energy stays `4` and the `+3.01 dB` gain vanishes. If speech is misaligned or inverted (`+2` against `-2`), averaging wipes out the voice instead.

Figure 127 brings the full three-stage chain—geometry delay, GCC-PHAT peak search, and wideband alignment gain—into one view (on narrow screens, [open Figure 127 full size](../figures_en/fig127_two_mic_quickstart_intuition.png)):

![Figure 127: Two-mic plane-wave TDOA, GCC-PHAT peak search, and delay-and-sum denoising](../figures_en/fig127_two_mic_quickstart_intuition.png)

Check every panel of Figure 127 from `(a) → (b) → (c)`:

- **Left panel `(a)` Geometry & TDOA**: Shows the $d = 4\ \mathrm{cm}$ array, the extra path $d\sin\theta = 2.0\ \mathrm{cm}$ at $+30^\circ$, and $\tau_{12} = +58.3\ \mu\mathrm{s}$.
- **Top-right `(b)` GCC-PHAT peak**: Whitening cross-spectrum magnitudes (solid blue) produces a far sharper peak at `+58.6 μs` than ordinary cross-correlation (dashed gray).
- **Bottom-right `(c)` Wideband SNR gain**: Both single-mic inputs sit at `6.02 dB`. Unaligned averaging reaches only `6.32 dB` due to high-frequency cancellation, whereas delay-and-sum (DSB) climbs to `9.04 dB` (`+3.02 dB` net gain, matching the `+3.01 dB` theoretical dashed line).

---

### 3. Zero-Friction Hands-On: 15-Line NumPy Script & `toy01` Fault Tests

You do not need the full plotting or website build stack for this boot camp. Installing `numpy` alone lets you run the two-mic experiment and all 12 micro-toys in under a minute:

```bash
python3 -m pip install numpy
```

#### Step 1: Copy and Run 15 Self-Contained Lines of NumPy

These 15 lines are completely self-contained. Paste them into a `python3` shell or save them as a `.py` file to verify `58.31 μs` subsample alignment and `+3 dB` SNR gain:

```python
import numpy as np

rng = np.random.default_rng(7)
fs, c, d, theta = 16000, 343.0, 0.04, np.deg2rad(30.0)
tau = d * np.sin(theta) / c                          # True TDOA +58.31 us
s = rng.standard_normal(32000)                       # 2 s wideband target
f = np.fft.rfftfreq(len(s), 1.0 / fs)
shift = lambda x, dt: np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * dt), n=len(x))
v1, v2 = 0.5 * rng.standard_normal(len(s)), 0.5 * rng.standard_normal(len(s))  # ~6 dB SNR
x1, x2 = shift(s, tau) + v1, s + v2                  # Mic 1 lags by tau; mic 2 leads
y = 0.5 * (shift(x1, -tau) + x2)                     # Advance mic 1 by -tau and average
snr = lambda sig, noi: 10 * np.log10(np.mean(sig**2) / np.mean(noi**2))
snr_in = snr(shift(s, tau), v1)
snr_out = snr(s, 0.5 * (shift(v1, -tau) + v2))
print(f"tau={tau*1e6:.2f} us | 1-mic={snr_in:.2f} dB -> aligned={snr_out:.2f} dB (gain +{snr_out-snr_in:.2f} dB)")
```

The script immediately prints:

```text
tau=58.31 us | 1-mic=5.98 dB -> aligned=9.02 dB (gain +3.04 dB)
```

Only line 8 (`shift`) looks subtle at first glance. Because `58.31 μs` is less than one sample, you cannot shift array indices by an integer. Calling `rfft` splits the waveform into sinusoids, multiplying by the pure phase factor `np.exp(-2j * np.pi * f * dt)` rotates each frequency by its exact fractional delay, and `irfft` reassembles the time-domain wave cleanly.

#### Step 2: Intentionally Break the Array with `toy01`

Running the happy path is only half the lesson—you truly learn physical boundaries by **breaking them on purpose**. From the repository root, run the first of the book's 12 micro-toys, [`micro_toys/toy01_two_mic_align.py`](../micro_toys/toy01_two_mic_align.py):

```bash
python3 micro_toys/toy01_two_mic_align.py
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign
python3 micro_toys/toy01_two_mic_align.py --break correlated_noise
```

All three runs directly confirm our integer ledger and Figure 183:

| Run Mode | Target Power | Noise Power | Net SNR Gain | Physical Diagnosis |
|---|---:|---:|---:|---|
| Baseline (`--mode baseline`) | `1.0000` | `0.4972` | **`+3.03 dB`** | Advancing mic 2 by 4 samples aligns speech (`1×`) and halves independent white noise |
| Sign flip (`--break wrong_sign`) | **`0.0000`** | `0.4997` | **`-116.99 dB`** | Reversing the delay sign doubles the offset to 8 samples ($180^\circ$ anti-phase), wiping out speech |
| Correlated noise (`--break correlated_noise`) | `1.0000` | `0.9851` | **`+0.07 dB`** | Low-frequency hum arrives nearly in phase at both mics, so averaging yields no `+3 dB` gain |

To test your own grasp of those two alignment lines, run the fill-in exercise and self-check (browse all 12 scripts in [`micro_toys/README_EN.md`](../micro_toys/README_EN.md)):

```bash
python3 micro_toys/toy01_two_mic_align.py --student
python3 micro_toys/toy01_two_mic_align.py --verify
```

#### Step 3: Run Automatic GCC-PHAT Localization + Alignment in One Command

Our 15-line script assumed the delay `tau` was known. In real systems, the array estimates the delay automatically using **GCC-PHAT** before aligning channels. Run the built-in module from the repository root (also `numpy`-only):

```bash
python3 -m codes.chapters.ch00.quickstart_two_mic --en
```

Under default settings ($\theta = +30^\circ$, $d = 4\ \mathrm{cm}$, single-mic SNR `6.0 dB`), the terminal table matches Figure 127 exactly:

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

Without editing code, append four parameter flags to explore core physical boundaries right from the shell:

| Flag Appended to `quickstart_two_mic --en` | Measured Output | Physical Law Revealed (Chapter) |
|---|---|---|
| `--angle 0` | `0.00 us` (`+0.00 deg`), SNR gain `+2.99 dB` | Broadside waves need zero shift; averaging halves independent white-noise power ([Chapter 1](01_problem-definition.md)) |
| `--angle 80` | `113.28 us` (`+76.26 deg`, err `-3.74 deg`), gain `+3.03 dB` | Near endfire, $\sin\theta$ flattens so $\arcsin$ magnifies tiny lag errors ([Chapter 4](04_doa-estimation.md)) |
| `--spacing-cm 8` | True lag doubles to `116.62 us`; peak `117.19 us` (`+30.16 deg`) | Wider spacing amplifies timing cues while lowering the spatial-aliasing ceiling ([Chapter 3](03_array-geometry.md)) |
| `--snr-db 0` | Input `+0.02 dB` → output `+3.04 dB`; angle `+30.16 deg` | With aligned targets and independent noise, `+3.01 dB` gain holds even at `0 dB` ([Chapter 1](01_problem-definition.md)) |

Why does `--angle 80` suddenly lose angular precision? Picture the two-mic axis as a horizontal ruler and the sound direction as a clock hand. Near 12 o'clock (broadside, $0^\circ$), each $1^\circ$ tilt shifts the horizontal projection $d\sin\theta$ rapidly. Near 3 or 9 o'clock (endfire, $\pm 90^\circ$), the hand lies nearly flat, so tilting several degrees barely changes the projection. Inverting that flat projection with $\arcsin$ magnifies small lag errors, and because $\sin 60^\circ = \sin 120^\circ$, a two-mic line also cannot tell front from back.

---

### 4. Where to Go Next & Optional Full `.venv` Setup

The book's single master roadmap (Weekend Intuition Sprint ~6 h, Core Algorithm Engineer ~4 weeks, and Frontier Research & Full Mastery) lives in [Overview Section 5](00_overview.md). Now that your two-mic script works and you have seen polarity cancellation firsthand, **skip the queue at Chapter 0** and open [Chapter 1: Problem Definition & Binaural Inspiration](01_problem-definition.md). Whenever a decibel, phasor, or matrix identity pops up, jump back on demand to [Chapter 0](00_math-foundations.md) or the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01).

> **Scope & Listening Safety Note**: Lower headphone or speaker volume before playing any `.wav` clip, because pure tones and pulses sound louder than speech. Synthetic and clinic clips share a fixed export gain within each group so level drops stay honest instead of being masked by loudness normalization. Browse all clips in the [Overview Audio Index](00_overview.md#audio-assets) and diagnose weird artifacts via the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md).

<details class="tutorial-details" data-pdf="summary-ref" data-ref="Full virtual environment setup for 360 exercises and local site preview">
<summary>Expand on demand: Full Python virtual environment setup for 360 exercises, cross-chapter baselines & local site preview</summary>

When you want to run cross-chapter baselines, regenerate all 220 figures, or launch the local preview server with HTTP `206` audio seeking, create a Python 3.12+ virtual environment at the repository root. On Windows PowerShell, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

Quick fixes: if you see `No module named 'codes'`, `cd` back to the repository root containing `requirements.txt`. If downloads time out, append a mirror such as `-i https://pypi.tuna.tsinghua.edu.cn/simple` to `pip install`. Browse all 38 exercise CLIs in [`codes/chapters/README_EN.md`](../codes/chapters/README_EN.md).
</details>

---

> 📄 Page Info: 2 figures (Figs. 127, 183) | [Back to Overview](00_overview.md) | [Next: Chapter 1 Problem Definition](01_problem-definition.md) | [On-Demand Math Warm-Up (Ch. 0)](00_math-foundations.md)
