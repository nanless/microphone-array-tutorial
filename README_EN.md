# Microphone Array Signal Processing · From Fundamentals to Industrial Practice

🌐 [简体中文](README.md) ｜ **English**

An open bilingual textbook and hands-on laboratory for beginners, algorithm researchers, and audio systems engineers. Starting from a two-microphone listening exercise, the book builds through **DOA localization, beamforming, acoustic echo cancellation (AEC), blind dereverberation (WPE), speech separation, and source tracking**. It then covers real-time engineering, system selection, and four frontier topics: **acoustic imaging, distributed wireless arrays, spatial wearable arrays, and conditioned target extraction**.

**[🌐 Interactive Online Course (With Audio)](https://nanless.github.io/microphone-array-tutorial/site_en/)** | **[🚀 15-Minute Two-Mic Boot Camp](chapters_en/00a_quickstart.md)** | **[🧪 7 Interactive Browser Labs](assets/readme/lab/README_EN.md)** | **[📄 Offline Bundles & 3-Volume PDFs (Releases)](https://github.com/nanless/microphone-array-tutorial/releases/latest)**

The course supports interactive web reading and a portable three-volume PDF set (Vol. 1: Foundations & Core; Vol. 2: Engineering & Special Topics; Vol. 3: Solutions & Cheatsheets). The repository holds **16 chapters, 3 appendices, 220 numbered figures, 360 standalone exercise solutions, 340 listenable audio clips, 7 browser labs, and 12 pure-NumPy micro-toys**.

License: [MIT (code)](LICENSE) · [CC BY-NC-SA 4.0 (text & figures)](LICENSE-DOCS) | Offline summary: [Portable Intro Page](assets/readme/course-intro-en.html)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still-en.svg">
  <img alt="Three-stage mechanism of microphone array signal processing: top-left shows arrival-time differences across a 4-mic linear array M1 to M4 for target speaker A (−35°) and interferer B (+30°); bottom-left shows delay-compensated waveforms summed with spatial-frequency weights; right shows a polar beampattern keeping 0 dB gain toward A while placing an adaptive null toward B." src="assets/readme/course-cover-en.svg">
</picture>

---

## Four Zero-Barrier Entry Points

You do not need to finish math prerequisites first. Listen, experiment, and run code through any of these four doors:

| Entry Point | Best First Activity | Prerequisites | Direct Links |
|---|---|---|---|
| **1. 15-Minute Two-Mic Boot Camp** | Run 15 lines of pure NumPy for `+3 dB` denoising and estimate delays with a ruler shortcut | Python and `numpy` only | [Quick-Start (Markdown)](chapters_en/00a_quickstart.md) \| [Read Online](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html) |
| **2. 7 Interactive Browser Labs** | Audition beamforming, DOA, AEC, WPE, separation, tracking, and full chains; trigger failure modes live | Zero install, no mic permission | [Lab Index](assets/readme/lab/README_EN.md) \| [4-Mic Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) |
| **3. 12 Pure-NumPy Micro-Toys** | Short scripts covering core mechanisms with `--break` fault injection, `--student` fill-in, and `--verify` checks | Python and `numpy` only | [Micro-Toy Catalog (`micro_toys/`)](micro_toys/README_EN.md) |
| **4. Real-Audio Clinic + Triage Card** | 12 groups of 53 real-speech A/B clips paired with an ear-first symptom-to-cause lookup sheet | Zero install online listening | [Clinic Directory](assets/real_audio_clinic/) \| [Symptom Triage Card](solutions_en/cheatsheets/symptom_troubleshooting.md) |

### 3-Line Local Launch (NumPy Only, No GPU)

Running the two-mic boot camp and all 12 micro-toys requires only `numpy`. You can skip the plotting and site-build dependencies and run directly from the repository root:

```bash
python3 -m pip install numpy
python3 micro_toys/toy01_two_mic_align.py --en
python3 micro_toys/toy01_two_mic_align.py --en --break wrong_sign
```

Line 2 verifies aligned two-mic averaging: target power stays `1.0000`, independent white noise drops to `0.4972`, and SNR rises by `+3.03 dB`. Line 3 intentionally flips the delay sign to a half-cycle inversion, collapsing target power to `0.0000`. When you are ready for all 360 exercises, cross-chapter baselines, or the local preview server, configure `.venv` via `requirements.txt` as shown in the [Quick-Start](chapters_en/00a_quickstart.md).

---

## Zero-Install Listening: 7 Interactive Browser Labs

Each lab is a standalone HTML file that runs online or offline after cloning. Every page supports in-page language switching and `?lang=en` (details in [`assets/readme/lab/README_EN.md`](assets/readme/lab/README_EN.md)):

| Browser Lab | What You Can Test Live | Online | Local Offline File |
|---|---|---|---|
| **4-Mic Beamforming Lab** | Toggle single mic, target A, and target B; switch B to 250 Hz to hear low-frequency breakdown and $d > \lambda/2$ grating lobes | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | [`array-lab.html`](assets/readme/lab/array-lab.html?lang=en) |
| **DOA Localization Sandbox** | Compare GCC-PHAT, Bartlett/SRP, and MUSIC spectra; trigger coherent-reflection collapse and aliasing ghost peaks | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | [`doa-lab.html`](assets/readme/lab/doa-lab.html?lang=en) |
| **AEC Interactive Lab** | Observe NLMS/IPNLMS convergence, double-talk freeze, amplifier clipping, and circular aliasing in PBFDAF | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | [`aec-lab.html`](assets/readme/lab/aec-lab.html?lang=en) |
| **WPE Dereverberation Lab** | Sweep reverberation time and guard delay $\Delta$; hear target vowel self-cancellation at $\Delta = 0$ | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | [`wpe-lab.html`](assets/readme/lab/wpe-lab.html?lang=en) |
| **Blind Speech Separation Lab** | Rotate mixtures from Gaussian bell curves back to sparse peaks; compare frequency permutation chaos with AuxIVA alignment | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html?lang=en) | [`separation-lab.html`](assets/readme/lab/separation-lab.html?lang=en) |
| **Multi-Source Tracking Sandbox** | Switch CV/Langevin/IMM models and GNN/JPDA association; test particle resampling and $\pm 179^\circ$ seam-averaging bugs | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | [`tracking-lab.html`](assets/readme/lab/tracking-lab.html?lang=en) |
| **End-to-End Pipeline Lab** | Inspect cascade latency and true RTF, watch 4 kHz clock-drift inversion countdowns, and audition hear-through comb filtering | [Open Online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | [`pipeline-lab.html`](assets/readme/lab/pipeline-lab.html?lang=en) |

---

## Real-Audio Listening Clinic & Room Recordings

- **Real-Audio Listening Clinic (12 groups, 53 real-speech clips)**: Built from AISHELL-3, LibriSpeech, OpenSLR SLR28, and SADIE II for synchronized A/B comparisons. Browse local files in [`assets/real_audio_clinic/`](assets/real_audio_clinic/) and licenses in [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt). Online clips: [Quick-Start Alignment](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html#audio-real-audio-clinic) · [AEC Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/06_aec.html#audio-real-audio-clinic) · [WPE Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/07_wpe-dereverberation.html#audio-real-audio-clinic) · [Real-Time Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/10_engineering-practice.html#audio-real-audio-clinic).
- **Ear-First Symptom Triage Card**: Hearing muffled voice, echo howl, thinned vowels, talker swaps, periodic dropouts, or $180^\circ$ jumps? Open the [Symptom Troubleshooting Cheatsheet](solutions_en/cheatsheets/symptom_troubleshooting.md) to trace each audible defect straight to its physical cause and micro-toy.
- **Real Multichannel & Controlled Synthetic Suites**: Includes the [LOCATA 15-mic real-room demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases) (level chart in [`levels-en.svg`](assets/readme/cases/locata/levels-en.svg)), the [DEMAND 16-mic outdoor recording](https://nanless.github.io/microphone-array-tutorial/site_en/02_basics-signal-model.html#audio-real-demand), and 279 controlled boundary clips indexed in the [Overview Audio Catalog](chapters_en/00_overview.md#audio-assets).

---

## Four-Layer Knowledge Architecture

To keep long proofs, exercise answers, and fast-changing hardware specs from blocking newcomers, the book separates content into **four half-life layers** aligned with the three-volume PDF set:

| Knowledge Layer | Entry Point | Contents | Reading Strategy |
|---|---|---|---|
| **Layer 1 · Core Textbook Backbone** | [`chapters_en/`](chapters_en/00_overview.md) | Overview, Quick-Start, on-demand Math Warm-Up (Ch. 0), Chapters 1–15, and Appendices A–C (Vol. 1 Foundations & Core; Vol. 2 Engineering & Special Topics) | Beginners jump from [Quick-Start](chapters_en/00a_quickstart.md) into [Chapter 1](chapters_en/01_problem-definition.md); read [Chapter 11](chapters_en/11_selection-guide.md) as the capstone |
| **Layer 2 · Deep Dives & Math First-Aid** | [`deep-dives_en/README.md`](deep-dives_en/README.md) | 18 chapter-indexed math cards (`math-toolbox.md`) plus long-form manuals for AEC, DOA/beamforming, and separation/tracking | Skip on pass one; click through whenever you need a complete proof or advanced variant |
| **Layer 3 · Standalone Solutions & Triage** | [`solutions/README_EN.md`](solutions/README_EN.md) | All 360 full exercise solutions (Vol. 3) and the [Symptom Troubleshooting Cheatsheet](solutions_en/cheatsheets/symptom_troubleshooting.md) | Chapters keep only problem statements and collapsible hints; attempt problems before checking solutions |
| **Layer 4 · Living Ecosystem Yearbook** | [`ecosystem/README_EN.md`](ecosystem/README_EN.md) | Quarterly updates on benchmark challenges, audio chips, seven device BOMs, 2026 standards, and 129 upstream repos (kept outside print PDFs) | Consult on demand when surveying active benchmarks, hardware parts, or open-source versions |

The book's **single authoritative set of three study routes** (Weekend Intuition Sprint ~6 h, Core Algorithm Engineer ~4 weeks, and Frontier Research & Full Mastery), the 21-document directory, and the 220-figure map live together in the [Course Overview (`chapters_en/00_overview.md`)](chapters_en/00_overview.md).

---

## Extended Resources & Maintainer Guide

- **Code, Micro-Toys & Audio Index**: [`micro_toys/README_EN.md`](micro_toys/README_EN.md) · [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md) · [`codes/chapters/ch00/COVERAGE_EN.md`](codes/chapters/ch00/COVERAGE_EN.md)
- **Source Manuals, Frontiers & Licenses**: [`deep-dives_en/README.md`](deep-dives_en/README.md) · [`solutions/README_EN.md`](solutions/README_EN.md) · [`ecosystem/README_EN.md`](ecosystem/README_EN.md) · [`codes/chapters/ch00/research_en/README.md`](codes/chapters/ch00/research_en/README.md) · [`codes/chapters/ch00/THIRD_PARTY_EN.md`](codes/chapters/ch00/THIRD_PARTY_EN.md)
- **Build Toolchain, Quality Gates & Chinese Edition**: See [`scripts/README_EN.md`](scripts/README_EN.md) for site/PDF builds, [`AGENTS_EN.md`](AGENTS_EN.md) for editorial rules, and [`README.md`](README.md) / [`chapters/00_overview.md`](chapters/00_overview.md) for the Chinese edition.

Original software and scripts in this repository are released under the [MIT License](LICENSE). Original textbook prose, deep-dive manuals, solutions, and pedagogical figures are released under [CC BY-NC-SA 4.0](LICENSE-DOCS). Cited third-party code snippets and public acoustic datasets retain their respective original licenses.
