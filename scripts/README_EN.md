# Scripts: Figure Generation, Course Website, and Three-Volume / Combined PDF Build Toolchain

🌐 [简体中文](README.md) ｜ **English**

**[← Back to Project Home](../README_EN.md)** · **[Full Curriculum Overview](../chapters_en/00_overview.md)** · **[Pedagogical Code & Audio Index](../codes/chapters/README_EN.md)** · **[18 Pure-NumPy Micro-Toys](../micro_toys/README_EN.md)** · **[Three-Volume & Combined PDF](../dist/microphone-array-tutorial-en.pdf)**

This directory contains all **304 numbered pedagogical figure generators** (23 figure script entrypoints, including the native bilingual pedagogical orchestrator `make_pedagogy_figures.py`, the native bilingual intuition/mechanism orchestrator `make_v2_intuition_figures.py`, the 4 engineering flowchart generators `v3_flowcharts_part1..4.py`, the 3 independent paper redraw scripts `v3_paper_redraws_part1..3.py`, the CC BY 4.0 official paper figure fetcher/framer `fetch_ccby_paper_figures.py` with lockfile `PAPER_FIGURES.lock.json`, the shared visual foundation and Gate A–E visual validator `plot_style.py`, the bilingual room-figure redrawer `redraw_room_results.py`, and the English translation pipeline `make_figures_en.py` for Figures 1–126; plus bilingual room figures `fig_room_results_{zh,en}.png`, totaling 305 PNGs per language), the **bilingual interactive static course website and data builders (`build_site.py`, `build_site_en.py`, `build_site_data.py`, `serve_site.py`)**, the **7 offline real-audio browser acoustic labs and 16-group Zero-Oracle real-audio clinic v3 pipelines (`labs/build_labs.py`, `fetch_real_audio_v3.py`, `fetch_paper_demo_audio.py`, `prepare_v3_real_samples.py`, `make_real_audio_clinic_v3.py`, alongside legacy `fetch_real_audio_sources.py` and `make_real_audio_clinic.py`)**, the **bilingual tagged A4 three-volume hardcover and single-volume monograph PDF builders (`build_pdf.py`, `build_pdf_en.py`)**, and the **automated repository-wide quality gates (`quality_check.py`, `quality_check_en.py`, `frontend_check.py`, `style_lint.py`, `run_portable_ci.py`)**. Algorithmic and engineering Python cores live under `codes/`, and the 18 self-contained pure-NumPy beginner and frontier micro-toys live under root `micro_toys/`; execute all Python scripts from the **repository root** using the primary `.venv` virtual environment.

Authoritative single-chapter experiment runners are organized across [Chapters 0–15 and Chapters 16–17 (Appendices A/B)](../codes/chapters/README_EN.md); the shared directory `codes/chapters/ch00/` also hosts Chapter 0's mathematical foundation kernels and 16 exercises, cross-chapter suites, upstream lockfiles, and the main 109-clip audio manifest (legacy `codes.examples` and `codes.array_tutorial` import paths have been removed). Audio generators, the room simulator, and upstream probes bind source paths and SHA-256 digests; whenever a source file changes, regenerate and verify according to its manifest rules. Wall-clock timings depend on CPU, OS, Python/library versions, and load, and should always be reported alongside those conditions.

<a id="audio-regeneration"></a>

## Course Entrypoints

From the [GitHub Pages English Course Home](https://nanless.github.io/microphone-array-tutorial/site_en/), learners can explore interactive wavefront diagrams, audition real 15-mic LOCATA room recordings (single mic, delay-and-sum, and MVDR + postfilter), and choose study tracks across Foundations, Core Algorithms, Industrial Practice, and Frontier Topics. The [Industrial Engineering Hub](https://nanless.github.io/microphone-array-tutorial/site_en/#course-engineering) links directly to cascade topology, latency/compute budgeting, and acceptance testing.

Pushing updated website or media files to `main` triggers the [GitHub Pages workflow](../.github/workflows/pages.yml), which runs `run_portable_ci.py` and export verification in the same checkout before uploading `site/`, `site_en/`, figures, audio assets, vendored offline MathJax 3.2.2, and both monograph PDFs. For local development, start the zero-dependency preview server (supporting HTTP `206 Partial Content` byte ranges for audio seeking and Web Audio A/B comparison), or open [`site_en/index.html`](../site_en/index.html) / [`site/index.html`](../site/index.html) directly, or download the offline website ZIP from the [latest release](https://github.com/nanless/microphone-array-tutorial/releases/latest) (bundles offline MathJax 3.2.2 with no external CDN required for equation rendering):

```bash
.venv/bin/python scripts/serve_site.py                   # http://127.0.0.1:8000/ -> /site/
.venv/bin/python scripts/serve_site.py --lang en --open  # Launch English site /site_en/
```

The single-file course introductions include the diagrams, styles, and interactive scripts, which work offline after you download the HTML. The LOCATA room recordings and band-level plot load from the course site and require an internet connection in the single-file edition. To listen offline, serve the repository locally via `serve_site.py` or open `site_en/index.html` / `site/index.html` from a complete checkout while keeping the site's media directories alongside it.

Course landing-page templates reside in [`course_home/`](course_home/) (Chinese) and [`course_home_en/`](course_home_en/) (English), while shared bilingual styles and interactive scripts are unified under [`course_home/shared/`](course_home/shared/) (`home.css`, `home.js`) and read directly by `course_home/export_portable.py`, `course_home_en/export_portable.py`, and `build_site.py`. After editing templates, styles, i18n strings, or scripts, run from the repository root:

```bash
.venv/bin/python scripts/course_home/export_portable.py
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py
.venv/bin/python scripts/course_home_en/export_portable.py --check
.venv/bin/python scripts/build_site.py
.venv/bin/python scripts/build_site_en.py
```

The [LOCATA audio clips and level SVG](../assets/readme/cases/locata/NOTICE.txt) are generated by `scripts.course_home.prepare_locata`: once the six SHA-256-verified raw LOCATA files and `ffmpeg` are present locally, run `.venv/bin/python -m scripts.course_home.prepare_locata /path/to/extracted --check` for read-only replay (omit `--check` when regenerating, then re-verify and rebuild the site). Editing only `course_home/` styling or scripts does not alter PDF content; if shared logic in `build_site.py` changes, rebuild the PDFs as well.

<a id="site-and-pdf-build"></a>

## Full Deterministic Regeneration Sequence

After editing numbered headings, run `.venv/bin/python scripts/chapter_anchors.py --write` from the repository root. Use `--check` for read-only verification. Explicit Markdown anchors support same-page and cross-chapter links on GitHub. The website and monograph put those destinations on the headings. English paragraph review counts each formula or code span as one reading unit. It flags paragraphs over 100 units and single-sentence paragraphs over 75 units for editorial review.

Published assets in a clean checkout can be verified and built directly. To regenerate from source, run the main 109-clip generator and the 29 standalone mathematical synthesis generators first, then render all 304 numbered figures across the 23 figure entrypoints (87 numerical/experimental, 39 concept, 54 pedagogy, 40 v2.0 intuition, 42 engineering flowcharts, 30 independent paper redraws, and 12 CC BY 4.0 official paper figures) plus the bilingual room figures `fig_room_results_{zh,en}.png`, bundle the 6 topic browser labs (7 offline real-audio interactive labs total including `array-lab.html`), build both static websites (64 HTML pages per language; site builds automatically invoke `build_site_data.py` to emit search, glossary, audio, and 320-key `i18n` SSOT bundles) and the three-volume hardcover / single-volume monograph PDFs, and run the full quality gates. (The 30th standalone suite—Appendix B's `pyroomacoustics` room simulation—DEMAND real recordings, the 16-group Zero-Oracle clinic v3, the offline real-audio sample bundles, and the legacy 12-group clinic follow dedicated isolated workflows below.)

```bash
.venv/bin/python -m codes.chapters.ch00.examples.generate_audio_samples  # Main 27 groups, 109 WAVs
.venv/bin/python -m codes.chapters.ch01.examples.generate_binaural_cues  # 5 WAVs: binaural_audio
.venv/bin/python -m codes.chapters.ch01.examples.generate_spectral_cues  # 4 WAVs: spectral_audio
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution  # 3 WAVs: stft_audio
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio  # 4 WAVs: sweep_audio
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio  # 3 WAVs: geometry_audio
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio  # 6 WAVs: baseline_audio
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio  # 4 WAVs: reflection_audio
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio  # 4 WAVs: focus_audio
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio  # 4 WAVs: derivative_audio
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio  # 3 WAVs: phase_audio
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --write  # 4 WAVs: binaural_beamforming_audio
.venv/bin/python -m codes.chapters.ch06.examples.generate_apa_audio  # 6 WAVs: apa_audio
.venv/bin/python -m codes.chapters.ch06.examples.generate_reference_audio  # 6 WAVs: reference_audio
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio  # 6 WAVs: delay_audio
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo  # 6 WAVs: mint_audio
.venv/bin/python -m codes.chapters.ch08.examples.mask_representation_demo  # 6 WAVs: mask_audio
.venv/bin/python -m codes.chapters.ch08.examples.generate_css_audio  # 4 WAVs: css_audio
.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo  # 5 WAVs: gss_audio
.venv/bin/python -m codes.chapters.ch09.examples.moving_source_audio  # 3 WAVs: moving_audio
.venv/bin/python -m codes.chapters.ch09.examples.chapter09_tracking_audio  # 2 WAVs: tracking_audio
.venv/bin/python -m codes.chapters.ch10.examples.generate_noise_mismatch  # 6 WAVs: noise_audio
.venv/bin/python -m codes.chapters.ch10.examples.generate_channel_audio  # 6 WAVs: channel_audio
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio  # 8 WAVs: scenario_audio
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio  # 5 WAVs: imaging_audio
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio  # 17 WAVs: distributed_audio
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio  # 6 WAVs: wearable_audio
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio  # 6 WAVs: tse_audio
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio  # 5 WAVs: weighted_audio
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio  # 5 WAVs: response_audio
.venv/bin/python scripts/make_figures.py  # Figs 1–24, 28–31, 35–67, 75
.venv/bin/python scripts/make_aec_figures.py  # Figs 25–27, 32–34
.venv/bin/python scripts/make_beamforming_figures.py  # Fig 68
.venv/bin/python scripts/make_reference_figures.py  # Fig 69
.venv/bin/python scripts/make_delay_figures.py  # Fig 70
.venv/bin/python scripts/make_css_figures.py  # Fig 71
.venv/bin/python scripts/make_tracking_figures.py  # Fig 72
.venv/bin/python scripts/make_channel_figures.py  # Fig 73
.venv/bin/python scripts/make_selection_figures.py  # Fig 74
.venv/bin/python scripts/make_wearable_figures.py  # Figs 76–79
.venv/bin/python scripts/make_tse_figures.py  # Figs 80–83
.venv/bin/python scripts/make_math_figures.py  # Figs 84–87
.venv/bin/python scripts/make_concept_figures.py  # Figs 88–126 (via concept_figures_part1/2/3.py)
.venv/bin/python scripts/make_pedagogy_figures.py --lang both  # Figs 127–180 (native bilingual via pedagogy_figures_part1..4.py)
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both  # Figs 181–220 (2.0 native bilingual via v2_intuition_figures_part1..2.py)
.venv/bin/python scripts/v3_flowcharts_part1.py --lang both  # Figs 221–231 (engineering flowcharts part 1, native bilingual)
.venv/bin/python scripts/v3_flowcharts_part2.py --lang both  # Figs 232–242 (engineering flowcharts part 2, native bilingual)
.venv/bin/python scripts/v3_flowcharts_part3.py --lang both  # Figs 243–253 (engineering flowcharts part 3, native bilingual)
.venv/bin/python scripts/v3_flowcharts_part4.py --lang both  # Figs 254–262 (engineering flowcharts part 4, native bilingual)
.venv/bin/python scripts/v3_paper_redraws_part1.py --lang both  # Figs 263–272 (Class A3 paper redraws part 1, native bilingual)
.venv/bin/python scripts/v3_paper_redraws_part2.py --lang both  # Figs 273–282 (Class A3 paper redraws part 2, native bilingual)
.venv/bin/python scripts/v3_paper_redraws_part3.py --lang both  # Figs 283–292 (Class A3 paper redraws part 3, native bilingual)
.venv/bin/python scripts/fetch_ccby_paper_figures.py --check  # Figs 293–304 (Class A1 CC BY 4.0 official figures read-only check; omit --check to refetch)
.venv/bin/python scripts/redraw_room_results.py --export-bilingual  # Bilingual room figures fig_room_results_{zh,en}.png
.venv/bin/python scripts/labs/build_labs.py  # Bundle 6 topic interactive lab HTMLs (incl. separation-lab.html) into assets/readme/lab/
.venv/bin/python scripts/build_site.py  # Chinese static site site/ (64 HTML + site/assets/ interactive data)
.venv/bin/python scripts/build_pdf.py --volumes --build-date 2026-10-05  # Chinese 3-volume hardcover PDFs (vol1/vol2/vol3)
.venv/bin/python scripts/build_pdf.py --build-date 2026-10-05  # Chinese single-volume combined monograph PDF
.venv/bin/python scripts/make_figures_en.py  # Figs 1–126 English figures in figures_en/ (304 numbered total with native bilingual Figs 127–304)
.venv/bin/python scripts/build_site_en.py  # English static site site_en/ (64 HTML + site_en/assets/ interactive data)
.venv/bin/python scripts/build_pdf_en.py --volumes --build-date 2026-10-05  # English 3-volume hardcover PDFs (vol1/vol2/vol3)
.venv/bin/python scripts/build_pdf_en.py --build-date 2026-10-05  # English single-volume combined monograph PDF
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py
.venv/bin/python scripts/frontend_check.py --ci --require-all  # 5 frontend, 320-key i18n & HTTP 206 quality gates
.venv/bin/python scripts/labs/build_labs.py --check
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/style_lint.py --strict  # Read-only style & default 4 strict audits (Chinese)
.venv/bin/python scripts/style_lint.py --en --strict  # Read-only style & default 4 strict audits (English)
```

`--build-date` illustrates pinning an explicit cover date (release builds pass the publication date or `SOURCE_DATE_EPOCH`; OS fonts and Chrome versions can still vary PDF bytes across hosts). On Windows, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`. Under `--pdf-only`, the builder reconstructs canonical HTML in memory using the cached HTML's date and checks full byte identity before printing; PDF `/SourceDigest`, `/HTMLInputSHA256`, and `/BuildDate` allow CI gates to verify dated inputs reproducibly and halt publication if sources mutate mid-build.

All 32 tutorial audio manifests (main manifest + 30 standalone suites + DEMAND real recordings) are indexed in the [Audio Inventory](../codes/chapters/README_EN.md#audio-inventory); the **16-group, 66-track Zero-Oracle Real-Audio Clinic v3** lives under `assets/real_audio_clinic_v3/` (13.02 MiB), offline real multi-channel WAV bundles for the 7 browser labs and 18 micro-toys live under `assets/readme/lab/real_audio/` (27 WAVs / 23 entries / 8.33 MiB) and `micro_toys/real_samples/` (8 WAVs / 1.81 MiB), and the legacy 12-group, 53-clip clinic remains preserved under `assets/real_audio_clinic/`. Standard generators all support read-only `--check`; room-simulation, DEMAND, offline real-sample, and clinic read-only checks use:

```bash
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python -m codes.chapters.ch02.examples.prepare_real_recordings --check
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
```

To refetch the 12 physical multi-mic dataset families (39 assets) and 13 flagship paper demo groups (67 paired tracks) into the external cache `/tmp/masp_real_audio_cache_v3/{datasets,paper_demos}/` and rebuild both offline real-sample bundles plus the 16-group Zero-Oracle clinic v3, run in sequence:

```bash
.venv/bin/python scripts/fetch_real_audio_v3.py               # Range-fetch 12 physical datasets (39 assets) to external cache
.venv/bin/python scripts/fetch_real_audio_v3.py --check       # Read-only cache & anti-pure-tone verification for 39 assets
.venv/bin/python scripts/fetch_paper_demo_audio.py            # Fetch 13 official flagship paper demo groups (67 tracks)
.venv/bin/python scripts/fetch_paper_demo_audio.py --check    # Read-only verification of 67 demo tracks, SHA-256 & integrity
.venv/bin/python scripts/prepare_v3_real_samples.py           # Curate lab/real_audio/ (27 WAVs) & micro_toys/real_samples/ (8 WAVs)
.venv/bin/python scripts/prepare_v3_real_samples.py --check   # Read-only SHA-256, size-budget & anti-pure-tone gate
.venv/bin/python scripts/make_real_audio_clinic_v3.py         # Build 16-group, 66-WAV + 66-WebP Zero-Oracle clinic v3
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check # AST anti-cheat + anti-pure-tone + provenance/license gate
```

To rebuild only the backward-compatible legacy `assets/real_audio_clinic/` (12 groups, 53 clips), refetch its 20 curated raw source files into `/tmp/masp_real_audio_cache` (17 used directly; `hrir_060`, `hrir_330`, and `rir_medium_8ch` reserved in the same fetch batch) and run `make_real_audio_clinic.py`:

```bash
.venv/bin/python scripts/fetch_real_audio_sources.py          # Fetch 20 open-licensed sources to external cache
.venv/bin/python scripts/fetch_real_audio_sources.py --check  # Read-only cache & SHA-256 verification
.venv/bin/python scripts/make_real_audio_clinic.py            # Build 12 groups / 53 WAVs + WebP waveform/spectrogram plots
```

### Complete Mapping of 23 Figure Script Entrypoints to All 304 Numbered Figures

All 304 numbered figures are generated by the 23 entrypoints below (covering `fig01`–`fig87` numerical/experimental, `fig88`–`fig126` conceptual, `fig127`–`fig180` pedagogy, `fig181`–`fig220` v2.0 intuition, `fig221`–`fig262` 42 engineering flowcharts, `fig263`–`fig292` 30 Class A3 independent paper redraws, and `fig293`–`fig304` 12 Class A1 CC BY 4.0 official paper figures; sharing the `plot_style.py` warm-paper academic palette, Gate A–E rendered visual validation, deterministic PRNG seeds, and embedded `SourceScript` / `SourceScriptDigest` / `GeneratorInputs` provenance metadata; `redraw_room_results.py --export-bilingual` additionally exports the bilingual room figures `fig_room_results_{zh,en}.png` from sealed `RESULTS.json`, totaling 305 PNGs per language; 35 figures emit companion JSON numerical verification reports under `codes/chapters/**/reports/figure*.json`):

| Figure Script | Assigned Figures (Count) | Target Chapters | Prerequisite Audio Assets | Output PNGs & Companion JSON Reports |
|---|---|---|---|---|
| `make_figures.py` | Figs 1–24, 28–31, 35–67, 75 (62 figs) | Overview, Ch 1–13, Appendices A/B | Main 109 WAVs plus `stft`, `apa`, `mint`, `mask`, `tracking`, `noise`, `scenario`, `imaging`, `distributed`, `weighted`, `response` manifests | `figures/fig01`–`fig24_*.png`, `fig28`–`fig31_*.png`, `fig35`–`fig67_*.png`, `fig75_imaging_objectives.png`; emits 16 JSON reports for Figs 13, 20, 21, 45, 56, 57, 59–67, 75 |
| `make_aec_figures.py` | Figs 25–27, 32–34 (6 figs) | Chapter 6 (AEC) | No external WAVs (fixed-seed internal synthesis) | `figures/fig25`–`fig27_*.png`, `fig32`–`fig34_*.png` |
| `make_beamforming_figures.py` | Fig 68 (1 fig) | Chapter 5 (Beamforming) | `ch05/phase_audio/` (3 WAVs) | `figures/fig68_phase_reference.png`, `ch05/reports/figure68_phase_reference.json` |
| `make_reference_figures.py` | Fig 69 (1 fig) | Chapter 6 (AEC) | `ch06/reference_audio/` (6 WAVs) | `figures/fig69_reference_timing.png`, `ch06/reports/figure69_reference_timing.json` |
| `make_delay_figures.py` | Fig 70 (1 fig) | Chapter 7 (WPE Dereverberation) | `ch07/delay_audio/` (6 WAVs) | `figures/fig70_prediction_delays.png`, `ch07/reports/figure70_prediction_delays.json` |
| `make_css_figures.py` | Fig 71 (1 fig) | Chapter 8 (Speech Separation) | `ch08/css_audio/` (4 WAVs) | `figures/fig71_css_polarity_gain.png`, `ch08/reports/figure71_css_polarity_gain.json` |
| `make_tracking_figures.py` | Fig 72 (1 fig) | Chapter 9 (Source Tracking) | `ch09/tracking_audio/` (2 WAVs) | `figures/fig72_tracking_lifecycle.png`, `ch09/reports/figure72_tracking_lifecycle.json` |
| `make_channel_figures.py` | Fig 73 (1 fig) | Chapter 10 (Engineering Practice) | `ch10/channel_audio/` (6 WAVs) | `figures/fig73_channel_failure.png`, `ch10/reports/figure73_channel_failure.json` |
| `make_selection_figures.py` | Fig 74 (1 fig) | Chapter 11 (System Selection) | No external WAVs (calls Ch 5/11 analytic solvers) | `figures/fig74_selection_evidence.png`, `ch11/reports/figure74_selection_evidence.json` |
| `make_wearable_figures.py` | Figs 76–79 (4 figs) | Chapter 14 (Spatial & Wearable Arrays) | `ch14/wearable_audio/` (6 WAVs) | `figures/fig76`–`fig79_*.png`, `ch14/reports/figure76`–`figure79_*.json` (4 JSONs) |
| `make_tse_figures.py` | Figs 80–83 (4 figs) | Chapter 15 (Target Extraction & Diarization) | `ch15/tse_audio/` (6 WAVs) | `figures/fig80`–`fig83_*.png`, `ch15/reports/figure80`–`figure83_*.json` (4 JSONs) |
| `make_math_figures.py` | Figs 84–87 (4 figs) | Chapter 0 (Math & Signal Foundations), Appendix C | No external WAVs (calls `ch00/core/chapter00_math.py`) | `figures/fig84`–`fig87_*.png`, `ch00/reports/figure84`–`figure87_*.json` (4 JSONs) |
| `make_concept_figures.py` (delegates to `concept_figures_part1.py`, `concept_figures_part2.py`, `concept_figures_part3.py`) | Figs 88–126 (39 figs) | Chapters 0–15, Appendix C (Concept, Geometric & Visual Math Proofs) | No external WAVs (pure geometric/analytic plots, zero import of `make_figures.py`) | `figures/fig88`–`fig126_*.png` (PNGs embed full 4-file `GeneratorInputs` SHA-256 digests) |
| `make_pedagogy_figures.py` (delegates to `pedagogy_figures_part1.py`, `pedagogy_figures_part2.py`, `pedagogy_figures_part3.py`, `pedagogy_figures_part4.py`) | Figs 127–180 (54 figs: part 1 Figs 127–140, part 2 Figs 141–154, part 3 Figs 155–168, part 4 Figs 169–180) | Quick-Start, Chapters 0–15, Appendices A–C (Pedagogical Intuition, Mechanism & Triage Diagrams) | No external WAVs (analytic models & pure-NumPy simulations; supports `--part`, `--only`, `--lang zh\|en\|both`, `--check`, `--list`, `--no-collision-check`, `--no-strict`) | `figures/fig127`–`fig180_*.png` and `figures_en/fig127`–`fig180_*.png` (native bilingual 256-color indexed PNGs with rendered-text collision/bounds self-check and zero-CJK English gate) |
| `make_v2_intuition_figures.py` (delegates to `v2_intuition_figures_part1.py`, `v2_intuition_figures_part2.py`) | Figs 181–220 (40 figs: part 1 Figs 181–200, part 2 Figs 201–220) | Overview, Quick-Start, Chapters 1–15, Appendix B (2.0 Physical Intuition, Mechanism & Failure Counterexample Diagrams) | No external WAVs (analytic models & pure-NumPy simulations; supports `--part`, `--only`, `--lang zh\|en\|both`, `--check`, `--list`, `--no-strict`) | `figures/fig181`–`fig220_*.png` and `figures_en/fig181`–`fig220_*.png` (native bilingual 256-color indexed PNGs enforced by Gate A–E visual validation and zero-CJK English gate) |
| `v3_flowcharts_part1.py` | Figs 221–231 (11 figs) | Chapters 1–5 (Engineering Flowcharts Part 1: MEMS level budget, HRTF/CTF/DTF, ISM/ESS, WOLA/CTF/OAS, MDS calibration, 3-gate factory test, DOA/SELD, MVDR/GSC/neural spatial) | No external WAVs (native bilingual vector flowcharts; supports `--lang zh\|en\|both`, `--only`, `--check`) | `figures/fig221`–`fig231_*.png` and `figures_en/fig221`–`fig231_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_flowcharts_part2.py` | Figs 232–242 (11 figs) | Chapters 6–9 (Engineering Flowcharts Part 2: PBFDAF/PBFDKF, AEC3 state machine, neural AEC, WPE/WPD, diffusion/Stream.FM, AuxIVA/GSS/CSS, multi-target tracking & ODAS) | No external WAVs (native bilingual vector flowcharts; supports `--lang zh\|en\|both`, `--only`, `--check`) | `figures/fig232`–`fig242_*.png` and `figures_en/fig232`–`fig242_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_flowcharts_part3.py` | Figs 243–253 (11 figs) | Chapters 10–11 (Engineering Flowcharts Part 3: DMA/SPSC/SRO, ONNX W8A16, bad-mic self-healing, nine industrial terminal blueprints & six-gate decision tree) | No external WAVs (native bilingual vector flowcharts; supports `--lang zh\|en\|both`, `--only`, `--check`) | `figures/fig243`–`fig253_*.png` and `figures_en/fig243`–`fig253_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_flowcharts_part4.py` | Figs 254–262 (9 figs) | Chapters 12–15, Appendix B (Engineering Flowcharts Part 4: acoustic imaging/ROSI, ultrasonic SSB, DWACD/TI-DANSE/ad-hoc phones, IVAS/MASA/ANC, 4-modality TSE, diarization/SE-DiCoW & dynamic multichannel training sim) | No external WAVs (native bilingual vector flowcharts; supports `--lang zh\|en\|both`, `--only`, `--check`) | `figures/fig254`–`fig262_*.png` and `figures_en/fig254`–`fig262_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_paper_redraws_part1.py` | Figs 263–272 (10 figs) | Chapters 1–5 (Class A3 Independent Paper Redraws Part 1: Kuhn/Woodworth ITD, ESS/CTF, rigid sphere/supernested, SELDnet/CST-Former/IPDnet2, FaSNet-TAC/FT-JNF/SpatialNet/RealMAN) | No external WAVs (pure Matplotlib/NumPy independent redraws; supports `--lang zh\|en\|both`, `--only`, `--check`) | `figures/fig263`–`fig272_*.png` and `figures_en/fig263`–`fig272_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_paper_redraws_part2.py` | Figs 273–282 (10 figs) | Chapters 6–9 (Class A3 Independent Paper Redraws Part 2: NKF-AEC/Meta-AF, DeepVQE, EchoFree, SGMSE+/StoRM, SB-VE/Stream.FM, Conv-TasNet/MossFormer2, TF-Locoformer/TIGER, ArrayDPS, icoDOA/Attn-DPF, ROAM-ASD/RoboHEARD) | No external WAVs (pure Matplotlib/NumPy independent redraws; supports `--lang zh\|en\|both`, `--only`, `--check`, `--list`) | `figures/fig273`–`fig282_*.png` and `figures_en/fig273`–`fig282_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `v3_paper_redraws_part3.py` | Figs 283–292 (10 figs) | Chapters 10, 12–15 (Class A3 Independent Paper Redraws Part 3: GTCRN/FastEnhancer, URGENT 2025 Pareto, DAMAS/FISTA-Net/SAID, VarArray/FlexIO, compressed BSS, BSM-iMagLS/SPARO, EBEN/TRAMBA/VibOmni, Sound Bubbles/Falcon, DiariZen/Sortformer/DiCoW, full-duplex Speech LLM) | No external WAVs (pure Matplotlib/NumPy independent redraws; supports `--lang zh\|en\|both`, `--only`, `--check`, `--list`) | `figures/fig283`–`fig292_*.png` and `figures_en/fig283`–`fig292_*.png` (200 DPI, 256-color indexed PNGs with `GeneratorInputs`, Gate A–E, and zero-CJK English gate) |
| `fetch_ccby_paper_figures.py` (with lockfile `PAPER_FIGURES.lock.json`) | Figs 293–304 (12 groups covering 13 arXiv papers) | Chapters 3–11, 12–15 (Class A1 Official CC BY 4.0 Paper Figures: LOCATA, SAID, MC TF-GridNet, Two-Stage TF-GridNet, DeFT-Mamba, AmbiDrop, Align-ULCNet, AEC 2023, DNS5, URGENT 2024, NOTSOFAR-1, pyannote/Sortformer) | No external WAVs (fetches verified CC BY 4.0 arXiv e-prints/PDFs into external `/tmp/masp_paper_src_cache_v3/`; `--check` runs offline read-only) | `figures/fig293`–`fig304_*.png`, `figures_en/fig293`–`fig304_*.png`, and `scripts/PAPER_FIGURES.lock.json` (retains upstream CC BY 4.0 licenses & bilingual attribution) |

Two additional plotting helpers live alongside the 15 entrypoints:

- `plot_style.py`: Shared warm-paper visual foundation (`#FAF9F6` canvas, 6-color semantic palette, grayscale-safe line styles and markers, title prefix stripping, callout/badge helpers, atomic 256-color indexed PNG writer `save_book_figure` with `PngInfo` provenance metadata, and `check_figure_text_collisions` enforcing **Gate A–E rendered visual gates**: **Gate A** text-in-patch overflow `> 1.5 px`, **Gate B** non-white-backed annotation/legend collisions against lines/arrows/bars/spines, **Gate C** `clip_on=True` axes clipping `> 2 px` and legend–title collisions, **Gate D** font hierarchy & A4 text-width floor $\ge 7.0\,\mathrm{pt}$ / raw $\ge 8.5\,\mathrm{pt}$, and **Gate E** bilingual typography hygiene flagging raw ASCII `->` and double spaces).
- `redraw_room_results.py`: Read-only redrawer for Appendix B's 2×2 room-simulation figure from the sealed `codes/chapters/appendix_b/room_audio/RESULTS.json` without touching the 18 sealed WAVs or requiring `pyroomacoustics`. Supports `--export-bilingual` to export both `figures/fig_room_results_zh.png` and `figures_en/fig_room_results_en.png` (and `--check` for read-only verification), writes to a caller-supplied `--output` path by default (`--lang zh|en`), and only replaces `room_audio/ROOM_RESULTS.png` (updating solely `assets.figure.sha256` in `RESULTS.json`) when `--apply-sealed` is passed explicitly.

### Site, Monograph PDF, Interactive Labs, and Shared Toolchain Modules

| Script or Directory | Role | Output |
|---|---|---|
| `../codes/chapters/ch00/examples/generate_audio_samples.py` | Synthesizes 27 groups / 109 main-manifest WAVs; `--check` verifies existing assets read-only | Per-chapter `audio/*.wav` and `ch00/audio/MANIFEST.json` |
| `../codes/chapters/appendix_b/examples/room_srp_exercise.py` | `--check` verifies geometry & Sabine inputs; `--run` runs `pyroomacoustics==0.10.0` for 6-position RIR, $T_{60}$, DRR & SRP-PHAT (refuses existing paths) | `appendix_b/room_audio/` (18 WAVs, manifest, `ROOM_RESULTS.png`, `RESULTS.json`) |
| `../codes/chapters/ch08/examples/gss_teaching_demo.py`, `../codes/chapters/ch09/examples/moving_source_audio.py` | Generate the controlled GSS sub-chain and continuous free-field moving-source suite (synthetic) | `ch08/gss_audio/` (5 WAVs + `STATE.npz`); `ch09/moving_audio/` (3 WAVs + manifest) |
| `../codes/chapters/ch02/examples/prepare_real_recordings.py` | Offline read-only by default and with `--check`; `--prepare` rebuilds from local cache; `--download` fetches ~99 MB Zenodo archive | `ch02/real_audio/` (4 WAVs, manifest, CC BY-SA 3.0 attribution & license) |
| `fetch_real_audio_v3.py` | Pure-stdlib HTTP Range (ZIP64 / non-solid RAR prefix streaming / Parquet Thrift+Snappy / tar.gz / WAV prefix) physical dataset fetcher and `--check` gate covering **12 dataset families / 39 real physical assets** (LOCATA Tasks 1–5, DEMAND OMEETING/TCAR/DKITCHEN, STARSS23 FOA, LibriWASN 3 async phones with raw SRO, RealMAN 4ch, Vibravox synced air/bone/in-ear, AEC-Challenge DT/STFE, SADIE II HRIR, Denk Hearpiece SOFA/MAT, SLR28+AISHELL-3+LibriSpeech, Pyramic 48ch+FAN-01, DREGON 8ch; supports `--cache-dir`, `--check`), enforcing finite float, RMS, and non-pure-tone spectral spread assertions | External cache `/tmp/masp_real_audio_cache_v3/datasets/` and digest manifest (never committed to Git) |
| `fetch_paper_demo_audio.py` | Official flagship academic paper demo audio crawler and `--check` gate covering **13 paper groups / 67 paired real input/output tracks** (SpatialNet, NBSS/NBC2, NKF-AEC, Align-ULCNet, StoRM, SGMSE+, Stream.FM, ArrayDPS, Uni-ArrayDPS, FlowSep/AudioSep, EBEN, URGENT 2025, FT-JNF/McNet; supports `--cache-dir`, `--check`, `--ffmpeg`, `--force`), saving raw files, standardized 16 kHz PCM16 WAVs, and `paper_demos_manifest.json` with source URLs, SHA-256 digests, and licenses | External cache `/tmp/masp_real_audio_cache_v3/paper_demos/` and `paper_demos_manifest.json` (never committed to Git) |
| `prepare_v3_real_samples.py` | Curates and verifies two zero-synthetic, anti-pure-tone, SHA-256-pinned 16 kHz PCM16 offline real-audio packs from the external v3 cache (supports `--cache-dir`, `--check`): the 7-lab shared pack (`<= 10 MiB` budget, `8.33 MiB` actual) and the 18-micro-toy pack (`<= 3 MiB` budget, `1.81 MiB` actual) | `assets/readme/lab/real_audio/` (27 WAVs / 23 entries + `MANIFEST.json` + `NOTICE.txt`) and `micro_toys/real_samples/` (8 WAVs + `MANIFEST.json` + `NOTICE.txt`) |
| `make_real_audio_clinic_v3.py` | **16-group, 66-track Zero-Oracle Real-Audio Listening Clinic v3** builder and multi-layer verification engine (supports `--check`, `--dry-run`, `--groups`, `--cache-dir`, `--out-dir`, `--refresh-manifest`): enforces an AST anti-cheat gate across all 16 builders (zero Oracle identifiers, zero artificial `np.clip`, zero fake bone conduction or pure-tone synthesis), waveform anti-pure-tone spectral spread assertions, external URL/DOI provenance, and T1/T2 license checks, emitting warm-paper `1200x510` waveform/spectrogram WebPs and shared-gain WAVs | `assets/real_audio_clinic_v3/` (16 groups `G01`–`G15` incl. `G04-DOA`/`G04-BF`, 66 16 kHz PCM16 WAVs + 66 WebPs + `MANIFEST.json` + `NOTICE.txt`, `13.02 MiB` total) |
| `fetch_real_audio_sources.py` | Fetches 20 curated open-licensed raw speech, RIR, noise, and HRIR files from AISHELL-3 (Apache-2.0), LibriSpeech `test-clean` (CC-BY-4.0), OpenSLR SLR28 `RIRS_NOISES` (Apache-2.0), and SADIE II D2/KU100 (Apache-2.0) into an external cache directory (used by the legacy 12-group clinic; default `/tmp/masp_real_audio_cache`; supports `--cache-dir`, `--check`) | External source cache and digest manifest (never committed to Git) |
| `make_real_audio_clinic.py` | Builds and verifies the backward-compatible legacy 12-group, 53-clip real-audio listening clinic (`--check` read-only; `--refresh-manifest` refreshes `MANIFEST.json` and `NOTICE.txt` only after confirming all 53 WAV SHA-256 digests remain unchanged and all 53 WebPs exist), reusing pure-NumPy chapter kernels | `assets/real_audio_clinic/` (53 16 kHz / 16-bit WAVs, 53 `1200x510` WebPs, `MANIFEST.json`, `NOTICE.txt`, and license texts) |
| `labs/build_labs.py`, `labs/core/`, `labs/{doa,aec,wpe,separation,tracking,pipeline}_lab.js` | Bundles `labs/core/{lab_dsp.js,lab_style.css,lab_ui.js}` with 6 topic lab scripts (`doa`, `aec`, `wpe`, `separation`, `tracking`, `pipeline`) into zero-CDN single-file bilingual HTML pages; `lab_dsp.js` implements a zero-dependency multi-channel RIFF/WAV parser (PCM 8/16/24/32 + float32/64 + `WAVE_FORMAT_EXTENSIBLE`), Hann-sinc resampler, and `loadRealMultiChannelWav`/`loadRealAudioBundle` offline relative loaders that reject external URLs and synthetic entries; `build_labs.py --check` enforces byte-identity, offline real-WAV manifest integrity, and zero external links; together with `array-lab.html` (and `export-lab.mjs`), these form all **7 offline real-audio interactive browser labs** | `assets/readme/lab/{doa,aec,wpe,separation,tracking,pipeline}-lab.html` (backed by `assets/readme/lab/real_audio/` 27 WAVs / 23 entries / 8.33 MiB) |
| `build_site.py` | Builds Chinese static site (**64 HTML pages**): 21 Layer 1 core tutorial parts (Overview, Quick-Start, Chapters 0–15, Appendices A–C) + 8 legacy routes + 7 research pages + 5 `deep-dives/` pages (Layer 2 math toolbox & advanced derivations) + 20 `solutions/` pages (Layer 3 landing page, 18 per-chapter solution manuals, and perceptual triage cheatsheet) + 1 `micro_toys/` page + 2 `ecosystem/` pages (Layer 4 living almanac), verifies & stages audio (including `real_audio_clinic_v3/` and `lab/real_audio/`) and `site/assets/` runtime/data bundles, and renders equations offline via vendored MathJax 3.2.2 | `site/` (64 HTML pages), staged media, and `site/assets/` |
| `build_site_en.py` | Builds English static site (**64 English HTML pages**, symmetric with `site/`): compiles `chapters_en/`, `research_en/`, `deep-dives_en/`, `solutions_en/`, `micro_toys/`, and `ecosystem/` into 64 pages, links `../figures_en/`, renders equations offline via vendored MathJax 3.2.2, stages `site_en/assets/`, and reuses `../site/`, `../assets/real_audio_clinic_v3/`, and `../assets/real_audio_clinic/` audio | `site_en/` (64 English HTML pages) and `site_en/assets/` |
| `build_site_data.py` | Pure-stdlib interactive data generator (invoked automatically by `build_site*.py` or run standalone; supports `--dry-run`, `--check`, `--root`, `--out-zh`, `--out-en`), emitting both JSON and CORS-free `.js` bundles for `http://` and `file://`; produces **2,899** search records per language across 6 entity types (`sec` 1,139 / `eq` 474 / `aud` 441 / `ex` 360 / `term` 276 / `fig` 209), 180 glossary terms and 86 symbols (7 categories, 10 `N1–N10` symbol-charter rules), **406 audio entries across 35 manifests** (32 tutorial manifests / 283 clips + 4 LOCATA clips + 53 legacy clinic clips + 66 Zero-Oracle clinic v3 tracks), and 98 top-level `i18n` keys per language (94 flat fallback UI keys + 4 nested namespaces derived from the **320-key `i18n` SSOT**) | `search_index_{zh,en}`, `glossary_{zh,en}`, `audio_index`, and `i18n_{zh,en}.js` in `site/assets/` and `site_en/assets/` (14 JSON/`.js` files across both sites) |
| `serve_site.py` | Zero-dependency multithreaded local static preview server with full RFC 9110 §14.2 HTTP `206 Partial Content`, `416 Range Not Satisfiable`, and `403` path-traversal defense; defaults to `127.0.0.1:8000` at repo root redirecting `/` to `/site/` (`--lang en`, `--bind`, `--port`, `--root`, `--open`, `--allow-dir-listing`, `--quiet`) | Local HTTP preview server |
| `site_assets/` | Shared static-site runtime sources: `style.css` (warm-paper 3-column layout), `app.js` (`MaspSafe`/`MaspSite` core runtime, reading tracks, folding, lightbox), `search.js` (`Cmd+K` search across 6 entity types / 7 filter pills including All), `glossary.js` (first-occurrence term popovers & `Alt+C` conventions drawer), `audio_compare.js` (synchronized Web Audio A/B deck, waveform/spectrogram canvas & single-active playback mutex) | Copied to `site/assets/` and `site_en/assets/` at build time |
| `i18n/zh.json`, `i18n/en.json` | Single-source-of-truth (SSOT) bilingual UI dictionary (`courseHome`, `siteUi`, `conventions`, `labs`; **320 leaf keys** per language) | Consumed by course home, static sites, and interactive widgets |
| `course_home/index.html`, `course_home_en/index.html`, `course_home/shared/`, `course_home/prepare_locata.py`, `course_home/export_portable.py`, `course_home_en/export_portable.py` | Bilingual course-home templates live in `course_home/index.html` and `course_home_en/index.html`, sharing unified styles and scripts under `course_home/shared/{home.css,home.js}`; `course_home/prepare_locata.py` prepares the LOCATA clips and band-level SVG; the exporters emit single-file course introductions with embedded diagrams/styles/scripts and online LOCATA clips (`--check` read-only byte comparison) | `assets/readme/course-intro{,-en}.html`, `assets/readme/course-cover{,-still}.svg` (plus `assets/readme/cases/locata/`) |
| `build_pdf.py` | Builds Chinese tagged A4 three-volume hardcover and combined monograph PDFs: `--volumes` (or `--volume {1,2,3,all}`) builds Vol. 1 (Foundations & Core Tasks), Vol. 2 (Engineering, Topics & Nine Industrial Blueprints), and Vol. 3 (Appendices A–C + 360-exercise Solutions & Cheatsheets, with 18 Chinese chapter manuals under isolated `\tag{S{c}-k}` numbering for zero cross-volume collisions, hard limit `< 25 MiB` per volume); default builds the single-volume monograph (21 parts, `< 50 MiB`); prints via headless Chrome with 3-level bookmarks (`--html-only`, `--pdf-only`, `--no-bookmarks`, `--min-pages`, `--build-date`, `--out-dir`) | `dist/combined*.html` and `dist/microphone-array-tutorial{,-vol1,-vol2,-vol3}.pdf` |
| `build_pdf_en.py` | Builds English tagged A4 three-volume hardcover and combined monograph PDFs: merges `chapters_en/` (plus 18 `solutions_en/` chapter manuals under isolated `\tag{S{c}-k}` numbering in Vol. 3) and `figures_en/` (304 numbered figures + English room figure), supporting `--volumes`, `--volume {1,2,3,all}`, `--out-dir`, and symmetric flags with 3-level bookmarks, `en-US` metadata, and lossless compression (`< 25 MiB` per volume, `< 50 MiB` combined) | `dist/combined*-en.html`, `dist/combined_en.html`, and `dist/microphone-array-tutorial{,-vol1,-vol2,-vol3}-en.pdf` |
| `make_figures_en.py` | Non-destructive English figure pipeline: reruns the first 13 figure scripts with `figure_en_translations.json` (Figs 1–126), identical style for `--scripts` and full runs, zero-CJK verification; pairs with native bilingual Figs 127–304 (`make_pedagogy_figures.py`, `make_v2_intuition_figures.py`, `v3_flowcharts_part1..4.py`, `v3_paper_redraws_part1..3.py`, `fetch_ccby_paper_figures.py`) to produce all **304 numbered English figures** (plus `fig_room_results_en.png` via `redraw_room_results.py --export-bilingual`) | `figures_en/fig01`–`fig126_*.png` (126 English figures) |
| `plot_style.py`, `redraw_room_results.py` | Shared warm-paper plotting foundation (palette, atomic 256-color indexed PNGs, Gate A–E visual validator) and read-only `RESULTS.json` bilingual room-figure exporter (`fig_room_results_{zh,en}.png`) | Imported by plotters; `redraw_room_results.py --export-bilingual` exports both room figures |
| `chapter_anchors.py` | Synchronizes explicit Markdown heading anchors for numbered sections (`--write` updates, `--check` verifies read-only) | In-chapter Markdown anchors |
| `build_markdown_helpers.py` | Shared Markdown math & code-fence shield preserving code/HTML/`\$` semantics and stripping top `🌐` language bars | Imported by builders |
| `publication_dependencies_en.py`, `pdf_input_identity.py` | Explicit English dependency policy plus shared dated source/HTML identity verification for both PDFs | Imported by builders & gates |
| `figure_report_contracts.py`, `portable_figure_report_checks.py` | Fixed 35 figure/report bindings to both PNG editions plus independent formula, PCM integer, and saved-event checks | Read-only error list |
| `code_layout.py`, `heading_aliases.py`, `chapter_identity.py` | Main audio chapter layout, legacy semantic/sequential anchor aliases (`legacy_sequential_anchors.json`), and stable PDF topic IDs (`chapter_numbering.json`) | Path lookup & compatibility anchors |
| `../codes/chapters/ch00/io_contracts.py` | Shared parent-chain, exact directory membership, strict JSON, and atomic report-write primitives | Bound by SHA-256 into manifests/reports |
| `pdf_math.js`, `inline_layout.js` | Monograph/volume MathML→SRE formula verifier plus shared inline-math/exercise-ID line-wrap helper | Embedded in HTML & source digests |
| `quality_check.py` | Chinese & core release gate: audits 21 tutorial parts, 304 numbered figures (Figs 1–304) + bilingual room figure, `\tag` refs, semantic links, PNG script digests & `GeneratorInputs`, 64-page site `nav`, and 909 3-level PDF bookmarks | Pass/fail & review advisories |
| `quality_check_en.py` | English & dual-license gate: audits `LICENSE`/`LICENSE-DOCS`, 74 bilingual language bars (37 pairs), ZH↔EN heading/`\tag` parity, 304 numbered `figures_en/` + English room figure, 64 `site_en/` pages, and three-volume (`< 25 MiB`/vol) / combined (`< 50 MiB`) PDF limits | English & dual-license gate report |
| `frontend_check.py` | 5-part frontend & local-server quality gate (`--ci` default; supports `--require-all`, `--browser`, `--json`): checks `i18n/{zh,en}.json` 320-key/placeholder symmetry & zero-CJK English, `node --check` syntax across all frontend & 6 topic lab JS files, offline/no-inline-`onclick` hygiene on `site_assets/*.js`, `site{,_en}/assets/` index symmetry, and live `serve_site.py` HTTP `206`/`416`/`403` integration (optional `--browser` Playwright zero-JS-error smoke check) | Per-check PASS/FAIL/SKIP report |
| `style_lint.py` | Read-only pedagogical style & hygiene linter: hard-fails on 40-char SHAs, `#sec-u-` links, raw Python matrices, internal research tags, `PCG64`/`STATE.npz`/`test_codes_`, and calqued phrasing; soft-warns on mega-paragraphs, nested parens, and jumps; **enables 4 strict audits by default** (`--layer1-audit` for Layer 2/3 filename/script leaks, `--symbol-audit` for the `N1–N10` symbol charter and hardcoded PDF page bans, `--link-audit` for cross-layer deep links, and `--citation-audit` enabled by default under `--en`), with troubleshooting overrides `--no-layer1-audit`, `--no-symbol-audit`, `--no-link-audit`, `--no-citation-audit`, and `--no-strict-audits`; `--strict` exits non-zero on any soft warning or audit finding (also supports `--verbose`, `--en`, `--figures-audit`, `--max-no-fig-gap N`) | Read-only per-chapter terminal audit |
| `language_bars.py` | Synchronizes top GitHub `🌐` switch bars across all 74 bilingual Markdown documents (37 pairs; `--check` read-only) | 74 bilingual Markdown switch bars |
| `run_portable_ci.py` | Cross-platform CI runner: bilingual gates, 32 audio manifest hashes, 35 figure report checks, 360-exercise catalog, baselines, and environment-selected unit tests | Layered gate & test report |

Portable test selection lives in `run_portable_ci.py::test_selection_reasons` (verified by [`test_review_portable_ci.py`](../tests/test_review_portable_ci.py)): missing `_downloads/` excludes upstream cache tests; non-generation hosts (`Darwin`, `arm64`, `macOS-27.*`, Python `3.13.12`) exclude host full-replay suites; non-Apple-Silicon hosts also exclude float-sensitive experiment modules, while always retaining the three portable fixture suites (`test_review_portable_ci`, `test_review_r4_portable_reports`, `test_review_r4_publication_en`). `--simulate-portable` still updates combined HTML before gating and is not read-only. [CI](../.github/workflows/ci.yml) targets `ubuntu-latest`, `macos-15`, and `windows-latest`, and [Pages](../.github/workflows/pages.yml) uses two `ubuntu-latest` jobs: `build` verifies and packages its checkout, then `deploy` publishes that artifact after the build succeeds; portable mode audits source roles, JSON schemas, PNG bindings, and independent math across all 35 figure reports while leaving zero-ULP waveform replay to generation-host `--check` runs.

## Release & Acceptance Notes

- **Bookmarks & Named Destinations**: Top-level PDF bookmarks cover the Overview, Quick-Start, 16 chapters (Chapters 0–15), and 3 appendices (Appendices A–C; 21 parts total); level 2 maps to sections; level 3 maps to source `h4` headings. Every bookmark and exercise anchor targets an exact PDF named destination derived from HTML `id` (with preserved legacy aliases) and is verified by page number and coordinates to avoid TOC collisions.
- **Offline MathJax SVG & Formula Accessibility**: Combined PDFs render TeX via vendored MathJax 3.2.2 SVG + SRE 4.0.6 English rules ([vendor guide](vendor/mathjax-3.2.2/README_EN.md)), binding every formula instance to its TeX digest, checking connected SVGs, generating non-empty structural `ActualText`, and promoting structure nodes from `Figure` to `Formula` (unknown macros, missing formulas, duplicate IDs, or empty drawings halt publication). The local SRE uses English rules. Chinese labels inside equations are translated for the English spoken description, and an untranslated label stops printing. Notation semantics and page reading order still need a screen-reader check on the finished PDF.
- **Scale, Font Metrics & Anti-Shrink Gate**: PDF body prose is `16 px` with MathJax at `100%` (website MathJax renders at `110%` with horizontal scroll for wide equations). Loading `MathJax_Math-Regular.woff` calibrates `ex` (`0.442em`) with synthetic bold/italic disabled. Post-print checks inspect text transformation matrices (nominal CSS-px-to-PDF-pt scale `0.75`; `< 0.74` aborts the build to catch whole-book shrinking from overflowing tables or formulas), and portrait figures cap at `225 mm`.
- **PDF Accessibility Boundaries**: After headless Chrome exports `/StructTreeRoot` via `--export-tagged-pdf`, `pypdf` clones pages intact and attaches bookmarks, `LBody`, role maps, link descriptions, `/Tabs /S` focus order, and XMP metadata. Untagged spaces receive `Layout` tags only when `fontTools` proves an outline-free advancing space (`CID 0003`, `U+0020`); sparse-page checks (`120`-character heuristic) credit verified `Formula` `ActualText`. Structural tags do not replace screen-reader testing or formal PDF/UA certification.
- **Independent Baselines & Dual-Edition Research Links**: `quality_check.py` audits **21 chapter, 184 section, and 704 subsection bookmarks (909 total)**, **Figures 1–304** (plus bilingual room figures `fig_room_results_{zh,en}.png`), PNG script digests, and page `nav` completeness. `build_site*.py` and `build_pdf*.py` validate inside temporary paths and roll back on catchable errors (`--html-only` must be followed by a PDF build before release). Each volume in the three-volume hardcover edition is capped strictly below `25 MiB` (combined monograph `< 50 MiB`), and documentation avoids hardcoding volatile exact PDF page counts or file sizes. Research manuals publish to `site/research/index.html` and `site_en/research/index.html`, with `.py` and non-site `.md` links resolved to repository URLs alongside all 7 research pages and Layer 2–4 pages across both 64-page sites.
- **Interactive Frontend & Local HTTP 206 Acceptance**: Interactive site features (`Cmd+K` search, term popovers & `Alt+C` conventions drawer, synchronized Web Audio A/B decks, and all **7 browser labs**) are checked by `frontend_check.py --ci --require-all` across its 5 static, 320-key `i18n` symmetry, and live HTTP `206`/`416`/`403` gates. For manual browser verification, serve the checkout via `serve_site.py` so WAV byte-range seeking and Web Audio decoding match deployed behavior.
- **Common Build Pitfalls**: Any edit to `figure_en_translations.json` requires a full `make_figures_en.py` run to refresh `TranslationTableSHA256` across Figs 1–126 (Figs 127–180 are rendered natively in both languages by `make_pedagogy_figures.py --lang both`, Figs 181–220 by `make_v2_intuition_figures.py --lang both`, Figs 221–262 by `v3_flowcharts_part1..4.py --lang both`, Figs 263–292 by `v3_paper_redraws_part1..3.py --lang both`, Figs 293–304 by `fetch_ccby_paper_figures.py`, and the bilingual room figures by `redraw_room_results.py --export-bilingual`; none of these rely on the translation table); terminal chapter `18_appendix-advanced-math.md` (ZH + EN) must end with a plain `<p>` before `---` for the monograph end marker; prose cross-links must not target inline `<span class="anchor-alias">` sequential aliases (which trigger Chrome PDF destination coordinate mismatches); keep `ROOT / 'reviews'` untouched in the 5 SHA-pinned upstream audit scripts.

## Chapter-by-Chapter Experiment, Audio, and Upstream Commands

### Cross-Chapter & Common Runners

All 360 exercises run directly via chapter and cross-chapter modules, for example:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_precision_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.enhancement_step_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.tracking_time_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.enhancement_structure_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.engineering_boundary_exercises
.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise
.venv/bin/python -m codes.chapters.ch10.examples.run_stk_delay_probe --report codes/chapters/ch10/reports/stk_delay_current.json
```

Only the last command requires a local STK checkout and C++ compiler (checking the scalar `DelayL` component); all others rely purely on NumPy and the Python standard library. Figure 36 reads amplitudes from the 4 main-manifest `interpolation` WAVs (generate the main 109 WAVs first); Figure 13 writes `ch04/reports/figure13_gcc_reverb.json` (9 conditions × 150 trials); Figures 39 and 21 read `ch09/tracking_audio/` and emit `ch09/reports/figure21_tracking.json`. Write custom plotting experiments to a copy or separate directory so published PNGs stay intact.

### Chapter 0: Mathematical Foundation Exercises and Figures 84–87

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python scripts/make_math_figures.py
```

The first command verifies `E00-01`–`E00-16` (spherical geometry, $\mathrm{SO}(3)$, phasors/COLA, projections/SVD/Woodbury, Rayleigh/GEV/Khatri–Rao, Wirtinger/NNLS/MM, complex Gaussians/CRLB/Wiener/Kalman, Hungarian assignment, and Bessel/Legendre/spherical harmonics) read-only without generating WAVs; the second reuses `ch00/core/chapter00_math.py` to produce Figures 84–87 and `ch00/reports/figure84`–`figure87_*.json` (see [Chapter 0 exercises](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#math-foundations-exercises)).

### Chapter 1 Exercises on Microphone Averaging, Binaural Cues, and Self-Noise

Run the NumPy exercises below from the repository root. Find `E01-01` through `E01-03` in the cross-chapter JSON output to check your work on the [Chapter 1 core exercises](../chapters_en/01_problem-definition.md#sec-1-3). This command runs offline and uses synthetic inputs.

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
```

For the full JSON output of `E01-04` through `E01-11`, run the following command in the original generation environment recorded in the audio manifests. It recomputes the binaural and spectral audio manifests and compares the WAVs it generates with the published files byte for byte.

```bash
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

If your environment falls outside the test suite's criteria for the original host (Apple Silicon, macOS 27, and Python 3.13.12), run the Chapter 1 unit tests to check numerical results, published WAV checksums, and PCM samples. In that case, the suite skips two checks, one that replays the full exercise catalog and one that launches the script directly.

```bash
.venv/bin/python -m unittest tests.test_codes_chapter01_experiments -v
```

### Chapter 2: Finite-Window Convolution, Digital Sweeps, and Pinned Upstream Audits

```bash
.venv/bin/python -m codes.chapters.ch02.chapter02_experiments
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio --check
.venv/bin/python -m codes.chapters.ch02.examples.audit_upstream_models
```

Command 1 computes `E02-09`–`E02-20`; Command 2 verifies `ch02/stft_audio/` (3 WAVs, 6 bound sources). Regenerating Figure 45 writes `ch02/reports/figure45_stft_convolution.json`. Command 3 replays the 4 digital-sweep WAVs (`32,000`-sample excitation, three `32,160`-sample responses, scoring full `65,536`-point IRs separately from `161`-tap ground-truth support). Command 4 runs bounded `pyroomacoustics`, `acoular`, `doatools`, and `pyfar` probes on `stdout` by default (pass `--report codes/chapters/ch02/reports/upstream_model_contracts.json` without overwriting legacy `upstream_models.json`); see [finite-window convolution](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#finite-window-stft-audio), [sweep deconvolution](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#sweep-deconvolution-audio), and [STFT consistency exercise E02-18](../chapters_en/02_basics-signal-model.md#e02-18).

### Chapter 3: Array Geometry, Baseline Calibration, and Coarray Audits

```bash
.venv/bin/python -m codes.chapters.ch03.chapter03_experiments
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray --report codes/chapters/ch03/reports/upstream_coarray_contracts.json
```

`chapter03_experiments` computes `E03-08`–`E03-18` and reads 4 DMA WAVs. `geometry_audio` (3 `32 kHz` WAVs, `[4800, 59200)` steady-window per-bin phase fit) verifies dual-frequency disambiguation (Figures 46–47); `baseline_audio` (6 WAVs, `27,200`-sample window) recovers a 3D baseline within the $|\tau|<1\text{ ms}$ principal phase bound with independent integer power checks. `audit_upstream_coarray` extracts explicit `doatools` methods and preserves upstream input errors.

### Chapter 4: Wideband Focusing, Coherent Reflections, and Pinned DOA Diagnostics

```bash
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio --check
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio --check
```

`focus_audio` (4 `16 kHz`, `32,024`-sample WAVs) fits real `cos`/`sin` least squares over `[2400, 29600)` and pools `1 kHz` and `3 kHz` equally (Figures 48–49); `reflection_audio` (4 WAVs) demonstrates coherent specular reflection false peaks (`0.1I` noise loading applies solely to the analytic covariance, separate from noise-free PCM). `audit_upstream_doa` requires pinned `pyroomacoustics`/`doatools` checkouts and an isolated `pyroomacoustics==0.10.0` env, whereas `audit_said_compression` inspects the pinned SAID compression file without PyTorch.

### Chapter 5: Derivative-Constrained Audio and Pinned Beamformer Audits

```bash
.venv/bin/python -m codes.chapters.ch05.chapter05_experiments
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --check
```

`derivative_audio` (4 `32,002`-sample WAVs, 8 bound sources) logs analytic expectations, float components, and readback PCM total error separately over `[2400, 29600)` (Figures 50–51). [`audit_upstream_beamformers.py`](../codes/chapters/ch05/examples/audit_upstream_beamformers.py) requires SciPy and a pinned `pb_bss` checkout, extracting 13 upstream functions across 33 bounded inputs (default `stdout`; `--report` writes [`upstream_beamformers_current.json`](../codes/chapters/ch05/reports/upstream_beamformers_current.json) without modifying legacy `upstream_beamformers.json`).

### Chapters 9 & 10: Track Lifecycle, Engineering Baselines, and Industrial Interfaces

- **Chapter 9 (23 exercises)**: `E09-13`, `E09-15`, and `E09-17` emit analytic report `ch09/reports/figure56_tracking_information.json`; `E09-18`–`E09-20` and read-only `tracking_lifecycle_demo` decode stereo PCM to contrast two age-clock protocols (Figure 72 binds 12 sources, manifest, and 2 WAVs). [`audit_upstream_tracking_contracts.py`](../codes/chapters/ch09/examples/audit_upstream_tracking_contracts.py) prints to `stdout` by default, exercising native ODAS C, SAF C `step` with counting stubs, and isolated FilterPy/Stone Soup methods without touching historical reports.
- **Chapter 10 (28 exercises)**: The pure-NumPy engineering baseline lives in `ch10/core/engineering.py` (unit tests: `.venv/bin/python -m unittest tests.test_codes_engineering -v`). `E10-21`–`E10-24` write Figure 57's report; `E10-25` (Figure 58) and `E10-26` (Figure 73) verify their 6-WAV suites via `generate_noise_mismatch --check` and `generate_channel_audio --check` (keeping cumulative telemetry RTF distinct from per-frame service RTF). `ch10.examples.audit_industrial_contracts` runs 5 bounded industrial interfaces on `stdout` by default.

### Chapter 11: System Selection, Figures 41/42/59/74, and Audio Controls

```bash
.venv/bin/python -m codes.chapters.ch11.chapter11_experiments
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio --check
```

`chapter11_experiments.py` computes `E11-10`–`E11-22`: Figure 41 plots the 4-candidate Pareto table; Figure 42 reads back the 4 main-manifest FIR WAVs; Figure 59 reads 8 standalone dual-scenario WAVs (gain `0.8`, 8-sample tail); Figure 74 compares 4 candidates across noise power, 3D diffuse DI, hard screening, and unmeasured hardware latency (see [Chapter 11](../chapters_en/11_selection-guide.md) and [selection audio comparisons](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#selection-audio)).

### Chapter 12 (Topic I): Acoustic Imaging and Stable Chapter Identities

The reading sequence runs Overview → Quick-Start (`00a_quickstart.md`) → Chapter 0 → Chapters 1–11 → Chapters 12–15 (Topics I–IV) → Chapters 16–18 (Appendices A–C, with Appendix C in `18_appendix-advanced-math.md`). Source files, tags, exercise IDs, and Python packages all use current chapter numbers; to preserve published PDF links, `chapter_identity.py` and `chapter_numbering.json` maintain stable internal PDF topic identities (`ch-19` for Quick-Start, `ch-18` for Ch 0, `ch-14` for Ch 12, `ch-15` for Ch 13, `ch-16` for Ch 14, `ch-17` for Ch 15, `ch-12` for Appendix A, `ch-13` for Appendix B, `ch-20` for Appendix C) plus 8 legacy HTML compatibility pages.

```bash
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
.venv/bin/python -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts
```

Chapter 12 runs 18 read-only exercises and 5 `24 kHz` WAVs (full 4-sample tails), feeding Figures 62–64 and Figure 75 (4 JSON reports bound to 4 sources). Author DAMAS verification requires NumPy, SciPy, and `matplotlib` via `python -B -m codes.chapters.ch12.examples.audit_damas_author_contracts` (pass `--report codes/chapters/ch12/reports/damas_author_contracts_current.json` to save; zero-CSM `NameError` and unexecuted MATLAB/MEX are preserved honestly—see [acoustic imaging exercise checks](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#imaging-exercises-audio), [imaging audit](../codes/chapters/ch00/research_en/06_frontier_and_verification.md#ch12-imaging), and [DAMAS source reproduction](../codes/chapters/ch00/research_en/04_source_reproduction.md#imaging-author-source)).

### Chapter 13 (Topic II): Distributed Statistics, 17-WAV Suite, and Upstream Audits

```bash
.venv/bin/python -m codes.chapters.ch13.chapter13_exercises
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
.venv/bin/python -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts
```

21 exercises cover task-specific LMMSE compression, post-broadcast updates, rank-deficient inputs, clock drift, packet-drop gaps, tree passing, and GEVD. The 17 standalone WAVs (gain `1`, 9 bound sources; omit `--check` when regenerating) back Figures 65–67: Figures 65/67 verify integer PCM `E/D`, while Figure 66 separates active post-broadcast weights from earlier solver proposals. Upstream MATLAB is audited statically, and `paderwasn` runs 3 bounded NumPy AST helpers (see [distributed-array exercises and audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#distributed-exercises-audio)).

### Chapters 14–15 (Topics III & IV): Wearable Spatial Arrays and Conditioned Target Extraction

```bash
.venv/bin/python -m codes.chapters.ch14.chapter14_exercises
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check
.venv/bin/python scripts/make_wearable_figures.py
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
.venv/bin/python scripts/make_tse_figures.py
```

Chapter 14's 16 exercises and 6 standalone WAVs (6 bound sources) generate Figures 76–79 + 4 JSONs; Chapter 15's 15 exercises and 6 standalone WAVs (6 bound sources) generate Figures 80–83 + 4 JSONs (see [Chapter 14 audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#wearable-exercises-audio) and [Chapter 15 audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#tse-exercises-audio)).

### Appendix A (Chapter 16): Symbol Baselines, Known-Noise Weighting, and Solver Audits

```bash
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check
.venv/bin/python -B -m codes.chapters.appendix_a.examples.audit_upstream_solver_contracts --report codes/chapters/appendix_a/reports/upstream_solver_contracts_current.json
```

`appendix_a_experiments` computes `E16-06`–`E16-15` (`E16-07` verifies all 20 main-manifest sources before reading 3 impulse WAVs; `E16-14` audits `weighted_audio/` across `28,800` samples and Figure 60 writes `figure60_weighted_noise.json`; `E16-15` solves correlated-noise GLS and simultaneous whitening—see [weighted-noise exercises and audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#weighted-noise-exercises)). `audit_upstream_solver_contracts` executes pinned `pb_bss` directly from verified source bytes (no `.pyc` reads/deletes), logging 4 original cases, 4 complex/batch controls, and 2 NumPy controls, writing in-repo solely to `*_current.json`.

<a id="appendix-b-room-simulation-rerun"></a>

### Appendix B (Chapter 17): Room Simulation Rerun, Equal-DRR Controls, and TAC Audits

```bash
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python -m codes.chapters.appendix_b.examples.audit_tac_contracts
```

`appendix_b_experiments` runs `E17-03`–`E17-13` read-only; `generate_response_audio --check` verifies the 5 equal-DRR WAVs and Figure 61 (see [equal-DRR audio](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#equal-drr-audio)); `check_room_assets` verifies all 21 regular members and 18 PCM WAVs in `room_audio/`; `audit_tac_contracts` checks 10 AST invariants across 4 pinned TAC files with zero PyTorch execution.

To redraw or export only the bilingual 2×2 room figures from the sealed `RESULTS.json` without touching the 18 sealed WAVs or installing `pyroomacoustics`, run `.venv/bin/python scripts/redraw_room_results.py --export-bilingual` (writes `figures/fig_room_results_zh.png` and `figures_en/fig_room_results_en.png`; pass `--check` for read-only verification, or `--lang en --output /tmp/room_results_preview.png` for a single preview). To rerun Capstone Exercise 16's 6-position room simulation from scratch (requires `pyroomacoustics==0.10.0`; see [official PyPI page](https://pypi.org/project/pyroomacoustics/0.10.0/)), write into a fresh directory inside an isolated virtual environment so `.venv` and committed assets stay untouched:

```bash
python3.13 -m venv /tmp/masp-room-pra
/tmp/masp-room-pra/bin/python -m pip install pyroomacoustics==0.10.0 matplotlib
PRA_NUM_THREADS=2 /tmp/masp-room-pra/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --plot /tmp/masp-room-result.png --results /tmp/masp-room-results.json --audio-dir /tmp/masp-room-audio-new
```

Compare the resulting manifest's SHA-256 digests against `codes/chapters/appendix_b/room_audio/MANIFEST.json` and log Python, NumPy, SciPy, `pyroomacoustics`, and thread count (audit `RESULTS.json` numbers and WAV bytes separately from cross-platform PNG font rasterization).

<a id="optional-verification"></a>

## Primary `.venv` vs. Isolated Optional Upstream Verification

The primary `.venv` pins NumPy, matplotlib, Markdown, pypdf, Pillow, and fonttools in the root `requirements.txt`. For a first check, run the Chapter 0 tests with `.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v`. For the cross-platform publication checks, run `.venv/bin/python scripts/run_portable_ci.py --simulate-portable`. It refreshes the combined HTML and selects tests using the portable CI rules.

When you run `unittest discover` directly, upstream and room checks skip when they lack SciPy, `pyroomacoustics==0.10.0`, or compiled single-precision FFTW 3.3.10. Those checks cover 15 methods and account for 10 skip records. Full replays that compare bytes or depend on the host's floating-point behavior have additional environment requirements. Some run only on the original generation host (Apple Silicon, macOS 27, Python 3.13.12). Exit code `0` means the tests that ran passed. Read the skip messages to see which checks ran.

To run all 15 optional upstream/room tests in an isolated Python 3.13 environment (after fetching pinned `_downloads/` sources and with a C toolchain installed):

```bash
python3.13 -m venv /tmp/masp-optional-checks
/tmp/masp-optional-checks/bin/python -m pip install numpy==2.5.3 scipy==1.18.1 matplotlib==3.11.2 pyroomacoustics==0.10.0
/tmp/masp-optional-checks/bin/python -B -m codes.chapters.ch04.examples.reproduce_smpphat_reference --download-fftw --work-dir /tmp/masp-fftw-reference --output /tmp/masp-smpphat-diagnosis.json
```

The third command verifies and builds single-precision FFTW 3.3.10 from its SHA-256-pinned archive and executes the unmodified upstream SMP-PHAT C binary—which deterministically hits its documented `failed_portability` signed-char lookup bug and exits with code `2`. After inspecting `/tmp/masp-smpphat-diagnosis.json`, reuse that verified FFTW prefix to execute all 15 optional methods:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests SMPPHAT_FFTW_PREFIX=/tmp/masp-fftw-reference/fftw-prefix-verified /tmp/masp-optional-checks/bin/python -m unittest test_codes_ch04_upstream_doa.OriginalExecutionTests test_codes_ch05_upstream_beamformers.OriginalExecutionTests test_codes_damas_author_contracts.AuthorOriginalCalls test_codes_room_assets.ActualRoomAssetsTests test_codes_room_srp_exercise.RoomSrpExerciseTest.test_actual_room_direct_component_and_audio_export_when_dependency_available test_codes_smpphat_reference.SMPPHATReferenceTests.test_optional_local_c_rerun -v
```

Passing these tests confirms deterministic reproduction of documented upstream behavior (including unmodified SMP-PHAT's exit code `2`) without removing skip decorators, patching `_downloads/`, or mutating `.venv`; see the [Source Reproduction Manual](../codes/chapters/ch00/research_en/04_source_reproduction.md).
