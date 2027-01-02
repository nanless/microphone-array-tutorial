🌐 [简体中文](../chapters/00a_quickstart.md) ｜ **English**

> Quick-Start · Previous: [Course Overview](00_overview.md) | Next: [Chapter 1: Problem Definition & Binaural Inspiration](01_problem-definition.md) | [Core Math Warm-Up (Ch. 0)](00_math-foundations.md)

---

## Quick-Start: 15-Minute Two-Mic Boot Camp

After reading the [Course Overview](00_overview.md), the fastest way into array signal processing is to hear a genuine multi-microphone room recording before and after alignment, then reproduce the mechanism in a few lines of code. Rather than duplicating the MEMS hardware chain, full decibel theory, or binaural physics of [Chapter 1](01_problem-definition.md), this 15-minute boot camp stays strictly hands-on:

1. **Real 4-mic clinic**: Audition **G01** from the genuine LOCATA Task 1 DICIT 4-mic room recording (with waveform and spectrogram plots) and test the 7 offline real-audio browser labs.
2. **Two-mic mental math**: Grasp fractional-sample alignment and `+3.01 dB` uncorrelated-noise halving with one physical ruler (`3.4 cm ≈ 100 μs`) and a four-line integer ledger.
3. **Real-WAV terminal run**: Execute a 15-line pure-NumPy script, `toy01 --mode real` on physical recordings, and blind GCC-PHAT localization.

---

### 1. Listen First: LOCATA 4-Mic Recording G01 & 7 Offline Real-Audio Labs

#### Physical 4-Mic Clinic (Group G01 · LOCATA Task 1 DICIT Recording)

Lower your headphone volume first. These three 16 kHz, 3.23 s clips come from **G01** of the zero-Oracle Real-Audio Listening Clinic—a genuine 4-channel physical capture from the LOCATA Task 1 DICIT array exported under one shared gain (`22.39`, ODC-By-1.0, zero synthetic waveforms, zero oracle priors; full checksums and metrics live in the [Metric Manifest](../assets/real_audio_clinic_v3/MANIFEST.json) and [Provenance Notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

| Listening Order & Clip (G01 · LOCATA Task 1 Real 4-Mic) | RMS / Peak (dBFS) | 2–6 kHz vs. Mic 0 | Audible Result & Blind Processing |
|---|---:|---:|---|
| 1. [Single-mic physical recording `g01_single_mic.wav`](../assets/real_audio_clinic_v3/audio/g01_single_mic.wav) | `-15.77 / -1.00` | `0.00 dB` (ref.) | Raw DICIT reference channel containing true direct speech, room reverberation, and ambient floor (SRMR `13.85 dB`) |
| 2. [Unaligned 4-mic direct sum `g01_unaligned_4mic.wav`](../assets/real_audio_clinic_v3/audio/g01_unaligned_4mic.wav) | `-17.87 / -3.67` | **`-3.69 dB`** | Summing 4 physical channels without delay alignment causes destructive 2–6 kHz comb attenuation and muffled sibilants |
| 3. [Blind GCC-PHAT aligned 4-mic sum `g01_aligned_4mic.wav`](../assets/real_audio_clinic_v3/audio/g01_aligned_4mic.wav) | `-17.56 / -2.32` | **`-1.20 dB`** | Blind GCC-PHAT estimates delays **`[0.0, 13.19, 26.86, 32.92]` samples** and aligns with a 31-tap windowed sinc, recovering `+2.49 dB` in 2–6 kHz |

Inspect the three paired waveform and spectrogram plots below, tracking the `2–6 kHz` harmonics: naive summation dims the upper band (`-3.69 dB`), while blind fractional-sample GCC-PHAT alignment restores crisp consonant energy (`-1.20 dB`):

![G01 single-mic physical recording waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g01_single_mic.webp)

![G01 unaligned 4-mic direct sum waveform and spectrogram (-3.69 dB in 2-6 kHz)](../assets/real_audio_clinic_v3/plots/g01_unaligned_4mic.webp)

![G01 blind GCC-PHAT aligned 4-mic sum waveform and spectrogram (-1.20 dB in 2-6 kHz)](../assets/real_audio_clinic_v3/plots/g01_aligned_4mic.webp)

**One-step launch for the offline real-audio browser labs**: All **7 offline browser labs** run locally with zero external CDNs, bundling 23 real scenes and 27 genuine 16 kHz multichannel WAV files plus flagship paper demos (details in [`README_EN.md`](../assets/readme/lab/README_EN.md)). Start the local HTTP `206` preview server from the repository root and open `array-lab.html`: you can compare high-frequency rejection (`1000 / 3000 / 5000 Hz`) against the `250 Hz` low-frequency leak (`82.1%` residual power), then switch the input directly to real 4-mic captures (`LOCATA Task 1`, `RealMAN`, or `DEMAND`) and sweep the steering angle live:

```bash
.venv/bin/python scripts/serve_site.py --lang en --open
# Open http://127.0.0.1:8000/assets/readme/lab/array-lab.html?lang=en
```

| Interactive Browser Lab | Online & Local Links | Real Multichannel Audio & Core Experience (Chapter) |
|---|---|---|
| 4-Mic Beamforming Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) \| [`array-lab.html`](../assets/readme/lab/array-lab.html?lang=en) | LOCATA/RealMAN/DEMAND 4-mic alignment, low-frequency limits & grating lobes ([Chapters 1, 3, 5](05_beamforming.md)) |
| DOA Localization Sandbox | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) \| [`doa-lab.html`](../assets/readme/lab/doa-lab.html?lang=en) | LOCATA/STARSS23/RealMAN spatial spectra, coherent collapse & aliasing ([Chapter 4](04_doa-estimation.md)) |
| AEC Interactive Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) \| [`aec-lab.html`](../assets/readme/lab/aec-lab.html?lang=en) | AEC-Challenge real double-talk, NKF-AEC demo, double-talk freeze & circular aliasing ([Chapter 6](06_aec.md)) |
| WPE Blind Dereverberation Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) \| [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html?lang=en) | SLR28 measured RIR, StoRM/SGMSE+ demo & guard-delay $\Delta$ limits ([Chapter 7](07_wpe-dereverberation.md)) |
| Blind Speech Separation Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html?lang=en) \| [`separation-lab.html`](../assets/readme/lab/separation-lab.html?lang=en) | LOCATA/STARSS23 overlap, ArrayDPS demo, kurtosis unmixing & permutation repair ([Chapter 8](08_speech-separation.md)) |
| Multi-Source Tracking Sandbox | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) \| [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html?lang=en) | LOCATA Tasks 3/4/5 walking, crossing & robot motion, resampling & circular mean ([Chapter 9](09_source-tracking.md)) |
| End-to-End Pipeline Lab | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) \| [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html?lang=en) | LibriWASN async SRO, Vibravox air+bone, true RTF & hear-through comb filter ([Chapters 10, 14](10_engineering-practice.md)) |

**Baseline Comparison / Compatibility Tracks**: For controlled-SNR Mandarin 4-mic reference tracks (16 kHz, shared gain; [compatibility notice](../assets/real_audio_clinic/NOTICE.txt)), you can also audition [single-mic raw mix `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav) (`+2.50 dB`) → [unaligned 4-mic sum `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) (`-12.58 dB` in 2–6 kHz) → [time-aligned 4-mic sum `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) (`+7.32 dB`). Pair that with the bundled 48 kHz **LOCATA 15-mic two-talker demo** ([`NOTICE.txt`](../assets/readme/cases/locata/NOTICE.txt) · [`levels-en.svg`](../assets/readme/cases/locata/levels-en.svg)): [single mic `before.wav`](../assets/readme/cases/locata/before.wav) → [delay-and-sum `after.wav`](../assets/readme/cases/locata/after.wav) (`8.96 dB` drop) → [loaded MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav) (`16.38 dB` drop) → [MVDR + postfilter `focus.wav`](../assets/readme/cases/locata/focus.wav) (`21.90 dB` drop).

---

### 2. Ruler Mental Math & Integer-Ledger Intuition

With real 4-mic speech fresh in your ears, Figure 183 shows in three comic panels why aligning before averaging keeps consonants intact while cutting background noise (on narrow screens, [open Figure 183 full size](../figures_en/fig183_two_mic_align_comic.png)):

![Figure 183: Three-step comic of two-mic delay alignment—aligning speech while canceling noise](../figures_en/fig183_two_mic_align_comic.png)

In Panel 1, the two waveforms lag by `0.25 ms` (4 samples), so direct averaging smears high-frequency peaks. In Panel 2, shifting the lagging channel forward by `0.25 ms` locks speech peaks together while independent noise stays uncorrelated. In Panel 3, averaging keeps speech untouched and halves independent noise power (`+3 dB` SNR gain).

#### One Physical Ruler: `3.4 cm ≈ 100 μs` vs. `62.5 μs` Per Sample

At room temperature ($c = 343\ \mathrm{m/s}$), sound travels $3.43\ \mathrm{cm}$ in $100\ \mu\mathrm{s}$:

$$
3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}.
$$

At standard $16\ \mathrm{kHz}$ sampling, one sample period spans $1/16000 = 62.5\ \mu\mathrm{s}$. For two mics spaced $d = 4\ \mathrm{cm}$ apart with a wave arriving at $\theta = +30^\circ$, sound reaches right mic $M_2$ first and covers an extra $d\sin 30^\circ = 2.0\ \mathrm{cm}$ to reach $M_1$, yielding $\tau_{12} = 0.02/343 \approx 58.31\ \mu\mathrm{s}$—**shorter than one sample period!** That is why real arrays (just like the `[0.0, 13.19, 26.86, 32.92]`-sample delays estimated in G01) require **fractional-sample alignment** via phase rotation or windowed-sinc interpolation rather than integer array shifts.

#### Four-Line Integer Ledger: Why Averaging Halves Uncorrelated Noise (`+3.01 dB`)

Suppose aligned speech equals `+2` at both mics, while independent white noise equals `+2` or `-2` with equal odds (single-mic noise energy `4`). Taking $y = (\text{mic}_1 + \text{mic}_2)/2$:

- **In-phase speech**: $(2+2)/2 = 2$, keeping energy $2^2 = 4$ intact.
- **Four equally likely noise pairs**: `(+2,+2)` and `(-2,-2)` keep energy `4`, while `(+2,-2)` and `(-2,+2)` cancel to `0`, giving average output noise energy $(4+4+0+0)/4 = 2$—exact halving.

Steady signal over halved noise doubles SNR to $G_{\mathrm{DSB}} = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}$. Correlated noise (same sign at both mics) removes the gain, while an inverted alignment sign cancels the speech itself. Full decibel and multi-mic derivations follow in [Chapter 1](01_problem-definition.md) and [Chapter 0 §0.1](00_math-foundations.md#sec-0-1). Figure 127 links geometry, GCC-PHAT peak search, and wideband alignment gain in one view (on narrow screens, [open Figure 127 full size](../figures_en/fig127_two_mic_quickstart_intuition.png)):

![Figure 127: Two-mic plane-wave TDOA, GCC-PHAT peak search, and delay-and-sum denoising](../figures_en/fig127_two_mic_quickstart_intuition.png)

- **Left panel `(a)`**: $d = 4\ \mathrm{cm}$ two-mic geometry with $+30^\circ$ arrival path difference $2.0\ \mathrm{cm}$ ($\tau_{12} = +58.3\ \mu\mathrm{s}$).
- **Top-right `(b)`**: Phase whitening in GCC-PHAT (solid blue) sharpens the lag peak at `+58.6 μs` compared with plain cross-correlation (dashed gray).
- **Bottom-right `(c)`**: Single-mic inputs sit at `6.02 dB`, unaligned averaging reaches only `6.32 dB`, and aligned DSB jumps to `9.04 dB` (`+3.02 dB` gain against the `+3.01 dB` theoretical dashed line).

---

### 3. Zero-Friction Hands-On: 15-Line NumPy Script & `toy01` Real-WAV Run

These terminal exercises require only Python 3 and `numpy` (enough to run all 18 pure-NumPy micro-toys):

```bash
python3 -m pip install numpy
```

#### Step 1: 15 Self-Contained Lines for Fractional-Sample Alignment

Paste into `python3` to verify `58.31 μs` subsample shifting and `+3 dB` gain:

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

The terminal prints `tau=58.31 us | 1-mic=5.98 dB -> aligned=9.02 dB (gain +3.04 dB)`. Line 8 (`shift`) splits the signal into sinusoids via `rfft`, applies exact fractional-delay phase rotation `np.exp(-2j * np.pi * f * dt)`, and returns to the time domain via `irfft`.

#### Step 2: Run `toy01` on Real Physical WAV Audio and Trigger Faults

From the repository root, run [`micro_toys/toy01_two_mic_align.py`](../micro_toys/toy01_two_mic_align.py) in real-audio mode and with fault injection:

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise --en
```

Passing `--mode real` automatically locates genuine 16 kHz PCM16 audio inside `micro_toys/real_samples/`. Here are all four measured outcomes:

| Run Mode | Target Power | Noise Power | Net SNR Gain | Physical Diagnosis |
|---|---:|---:|---:|---|
| Real WAV (`--mode real`) | `1.0012` | `0.4972` | **`+3.04 dB`** | Loads real speech from `micro_toys/real_samples/`; preserves speech and halves white noise (wrong-sign contrast drops target power to `0.5973`, gain `+0.77 dB`) |
| Baseline (`--mode baseline`) | `1.0000` | `0.4972` | **`+3.03 dB`** | Advancing mic 2 by 4 samples aligns speech (`1×`) and halves independent white noise |
| Sign flip (`--break wrong_sign`) | **`0.0000`** | `0.4997` | **`-116.99 dB`** | Reversing the delay sign doubles the lag to 8 samples ($180^\circ$ anti-phase), canceling the tone |
| Correlated noise (`--break correlated_noise`) | `1.0000` | `0.9851` | **`+0.07 dB`** | In-phase low-frequency hum survives averaging, erasing the `+3 dB` array gain |

To practice rewriting the alignment kernel and run automated physics assertions, use `--student` and `--verify` (all **18 pure-NumPy micro-toys** support real WAV inputs; browse [`micro_toys/README_EN.md`](../micro_toys/README_EN.md)):

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --student --en
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify --en
```

#### Step 3: Run Blind GCC-PHAT Localization + Alignment in One Command

Real devices rarely know the talker's angle ahead of time, so they estimate lag blindly via **GCC-PHAT** first. Run the built-in module (also `numpy`-only) to reproduce every number in Figure 127:

```bash
python3 -m codes.chapters.ch00.quickstart_two_mic --en
```

Under defaults ($\theta = +30^\circ$, $d = 4\ \mathrm{cm}$, single-mic `6.0 dB`), it estimates `+58.59 μs` (true `+58.31 μs`), `+30.16 deg`, and `+9.04 dB` output SNR (`+3.02 dB` net gain). Append four flags to probe geometric limits directly:

| Flag Appended to `quickstart_two_mic --en` | Measured Output | Physical Law Revealed (Chapter) |
|---|---|---|
| `--angle 0` | `0.00 us` (`+0.00 deg`), SNR gain `+2.99 dB` | Broadside waves need zero shift; averaging halves independent white-noise power ([Chapter 1](01_problem-definition.md)) |
| `--angle 80` | `113.28 us` (`+76.26 deg`, err `-3.74 deg`), gain `+3.03 dB` | Near endfire, $\sin\theta$ flattens so $\arcsin$ magnifies tiny lag errors ([Chapter 4](04_doa-estimation.md)) |
| `--spacing-cm 8` | True lag doubles to `116.62 us`; peak `117.19 us` (`+30.16 deg`) | Wider spacing amplifies timing cues while lowering the spatial-aliasing ceiling ([Chapter 3](03_array-geometry.md)) |
| `--snr-db 0` | Input `+0.02 dB` → output `+3.04 dB`; angle `+30.16 deg` | With aligned targets and independent noise, `+3.01 dB` gain holds even at `0 dB` ([Chapter 1](01_problem-definition.md)) |

---

### 4. Bridge to Chapter 1 & Optional Full `.venv` Setup

In 15 minutes you have heard and verified the core two-mic laws firsthand: **alignment preserves speech, sign errors cancel it, correlated noise resists averaging, and fractional-sample shifts matter**. Moving into [Chapter 1: Problem Definition & Binaural Inspiration](01_problem-definition.md) extends this intuition to physical hardware and human hearing—tracing sound through the MEMS microphone acoustic–electrical–digital chain, deriving the full 4-mic `+6 dB` gain and its limits, and connecting human binaural ITD, ILD, and head-shadow (HRTF) physics to array signal processing.

Whenever phasors, conjugate inner products, Hermitian covariances, or STFT identities appear, open [Chapter 0 Core Math Warm-Up](00_math-foundations.md) or the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) on demand. All three tailored study tracks live in [Overview Section 5](00_overview.md).

> **Scope & Listening Safety Note**: Lower headphone or speaker volume before playing any `.wav` clip. Every comparison group in the Real-Audio Clinic and interactive labs shares one fixed export gain so true attenuation and distortion stay audible rather than hidden by loudness normalization. Browse all clips in the [Overview Audio Index](00_overview.md#audio-assets) and diagnose artifacts via the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md).

<details class="tutorial-details" data-pdf="summary-ref" data-ref="Full virtual environment setup for 360 exercises and local site preview">
<summary>Expand on demand: Full Python virtual environment setup for 360 exercises, cross-chapter baselines & local HTTP 206 preview</summary>

When you want to run cross-chapter baselines, test all 18 micro-toys, regenerate all 220 figures, or launch the local HTTP `206` preview server for offline browser labs and audio scrubbing, create a Python 3.12+ virtual environment at the repository root. On Windows PowerShell, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

Quick fixes: if you see `No module named 'codes'`, `cd` back to the repository root containing `requirements.txt`. If downloads time out, append a mirror such as `-i https://pypi.tuna.tsinghua.edu.cn/simple` to `pip install`. Browse all 38 exercise CLIs in [`codes/chapters/README_EN.md`](../codes/chapters/README_EN.md).
</details>

---

> 📄 Page Info: 2 figures (Figs. 127, 183) plus 3 G01 real-recording plots | [Back to Overview](00_overview.md) | [Next: Chapter 1 Problem Definition](01_problem-definition.md) | [Core Math Warm-Up (Ch. 0)](00_math-foundations.md)
