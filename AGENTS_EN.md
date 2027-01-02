# AGENTS_EN.md — Long-Term Engineering & Authoring Guidelines

🌐 [简体中文](AGENTS.md) ｜ **English**

> Read this document in full before modifying anything in this repository. It governs technical and pedagogical quality, mathematical and experimental rigor, engineering boundaries, and release verification.
> Whenever rules appear to conflict, resolve them strictly by the priority hierarchy in Section 2.1 rather than applying lower-priority clauses mechanically.

## 1. Project Mission and Repository File Map

### 1.1 Target Audience and Pedagogical Promise

This repository is a bilingual (Chinese & English) open textbook and runnable engineering laboratory, *Microphone Array Signal Processing: From Fundamentals to Industrial Practice*, serving beginners, researchers, and audio systems engineers. Giving equal weight to classical physical array DSP and modern neural, diffusion, flow-matching, and Speech LLM front ends through **2026-12-25**, the book starts from mathematical and signal-analysis foundations (Chapter 0) and physical multi-microphone intuition (Chapter 1), develops six core tasks—sound source localization (`DOA`), beamforming, acoustic echo cancellation (`AEC`), blind dereverberation (`WPE`), speech separation, and source tracking—and bridges directly into real-time systems engineering, **nine industrial terminal blueprints and acceptance criteria in Chapter 11**, a **66-dataset and benchmark encyclopedia in Appendix B**, plus four frontier topics on acoustic imaging, distributed wireless arrays, spatial wearable arrays, and conditioned target extraction.

Every core chapter delivers four items simultaneously:

1. **Exact definitions paired with physical intuition**;
2. **Zero-gap mathematical derivations** that never skip intermediate steps;
3. **Hand-verifiable numerical examples** backed by pure-NumPy code;
4. **Explicit operating assumptions, physical failure boundaries, and engineering selection criteria**.

After the Overview, the 15-minute Quick-Start (`00a_quickstart.md`) builds two-microphone intuition up front; self-contained mathematical derivations and 16 foundational exercises live in Chapter 0 (`00_math-foundations.md`), the master notation canon (`N1–N10`), bilingual glossary, and numerical pitfalls live in Appendix A (`16_appendix-symbols-math.md`), study paths, troubleshooting tables, and capstone exercises live in Appendix B (`17_appendix-guide.md`), and on-demand advanced mathematical tools live in Appendix C (`18_appendix-advanced-math.md`).

The book uses a **four-layer physical architecture** aligned with the **portable three-volume hardcover PDF set** (Vol. 1 Foundations & Core, Vol. 2 Engineering & Special Topics, Vol. 3 Solutions & Cheatsheets): **Layer 1** holds the core textbook backbone (`chapters{,_en}/`), **Layer 2** holds extended derivations and 18 chapter-indexed math first-aid cards (`deep-dives{,_en}/`), **Layer 3** holds standalone solutions and the symptom triage card (`solutions{,_en}/`, with all 36 bilingual chapter solution manuals using isolated `\tag{S{c}-k}` numbering for zero cross-volume collisions) plus **18 pure-NumPy micro-toys** at the repository root (`micro_toys/`, including `_real_audio.py` and 8 real physical WAVs in `micro_toys/real_samples/`), and **Layer 4** holds the quarterly living ecosystem almanac (`ecosystem/`, kept outside print volumes).

### 1.2 Authoritative Sources vs. Generated Artifacts

Before editing any file, confirm whether it is an **authoritative source** or a **generated artifact**. Whenever a generated artifact has a defect, fix its authoritative source or build script and regenerate—never hand-patch PNGs, WAVs, HTML, PDFs, or manifest JSONs.

| Category | Authoritative Paths & Outputs | Role | Modification & Verification Rule |
|---|---|---|---|
| **Layer 1 core backbone** | `chapters/*.md`, `chapters_en/*.md` | Overview, Quick-Start, 16 main/frontier chapters (Ch 0–15), and 3 appendices (21 parts total; mapped to Vol. 1 & Vol. 2) | Edit ZH & EN atomically; verify cross-chapter links, heading parity, and `\tag` multisets |
| **Layer 2 deep dives & math cards** | `deep-dives/*.md`, `deep-dives_en/*.md` | 18 chapter-indexed math first-aid cards (`math-toolbox.md`) plus 3 long-form manuals (AEC, DOA/beamforming, dereverb/separation/tracking) | Keep ZH & EN synced; link on demand from Layer 1 without bloating main chapters |
| **Layer 3 solutions & micro-toys** | `solutions/`, `solutions_en/`, `micro_toys/` (incl. `_real_audio.py` & `micro_toys/real_samples/`) | All 360 standalone exercise solutions (36 bilingual chapter manuals under isolated `\tag{S{c}-k}` numbering, Vol. 3), symptom troubleshooting cheatsheet, and **18** self-contained pure-NumPy micro-toys (`toy01`–`toy18`, paired with 8 16 kHz PCM16 real physical WAVs / 1.81 MiB; all support real-WAV execution, `--mode`, `--real-wav`, `--break`, `--student`, `--verify`, `--math-check`, `--en`) | Chapters keep problem statements & collapsible hints only; verify micro-toys via `test_micro_toys*.py` (positive-exponent convention, real-WAV runs, examples & zero-CJK `--en`); verify `real_samples/` read-only via `prepare_v3_real_samples.py --check` |
| **Layer 4 living almanac** | `ecosystem/` | Quarterly updates on benchmark challenges, audio chips, seven device BOMs, 2026 standards, and open-source library status (excluded from print volumes) | Route fast-changing ecosystem specs here; maintain bilingual parity and verification dates |
| **Pedagogical code** | `codes/chapters/{ch00..ch15,appendix_a,appendix_b}/` | Shared numerical kernels live once in the chapter where first derived; `ch00/` hosts Ch 0 math, cross-chapter runners & indexes | Edit the single authoritative kernel; sync tests, `COVERAGE*.md` & prose; see [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md) |
| **Shared I/O & bars** | `codes/chapters/ch00/io_contracts.py`, `scripts/language_bars.py` | Regular parent-chain/member validation, strict finite JSON, atomic replace; 74 bilingual `🌐` language bars (37 ZH/EN pairs) | Run `language_bars.py` after adding/renaming paired docs (never hand-edit); `io_contracts.py` edits require refreshing bound manifest digests |
| **Synthetic audio** | `codes/chapters/ch00/audio/MANIFEST.json`, per-chapter `audio/` & 30 standalone `*_audio/` | Main 27 groups / 109 WAVs + 30 standalone suites / 170 WAVs (29 regular suites totaling 152 WAVs + 30th suite of 18 Appendix B room-simulation WAVs, incl. `ch08/gss_audio/STATE.npz`), 279 synthetic WAVs total | One shared export gain per comparison group; never hand-edit WAVs; `--check` strictly read-only; see [`codes/chapters/README_EN.md#audio-inventory`](codes/chapters/README_EN.md#audio-inventory) |
| **Real recordings & hardware logs** | `codes/chapters/ch02/real_audio/`, `ch10/examples/macbook_audio_latency/`, `assets/readme/cases/locata/`, `assets/real_audio_clinic_v3/`, `assets/real_audio_clinic/`, `assets/readme/lab/real_audio/`, `micro_toys/real_samples/`, `scripts/fetch_real_audio_v3.py`, `scripts/fetch_paper_demo_audio.py`, `scripts/prepare_v3_real_samples.py`, `scripts/make_real_audio_clinic_v3.py`, `scripts/fetch_real_audio_sources.py` | DEMAND 10 s excerpt & derivatives (4 WAVs, CC BY-SA 3.0); MacBook Air latency archive; homepage LOCATA 4 WAVs (ODC-By 1.0); **Zero-Oracle Real-Audio Clinic v3**: 16 groups (`G01`–`G15` incl. `G04-DOA`/`G04-BF`), 66 16 kHz PCM16 real WAVs + 66 `1200x510` WebPs (13.02 MiB, 0 Oracle / 0 synthetic / 0 pure tones) sourced from 12 physical datasets (39 assets) & 13 flagship paper demo groups (67 tracks); offline lab real-audio pack (27 WAVs / 23 entries / 8.33 MiB) & micro-toy real-samples pack (8 WAVs / 1.81 MiB); legacy `assets/real_audio_clinic/` (12 groups / 53 WAVs + 53 WebPs from AISHELL-3 / LibriSpeech / OpenSLR SLR28 / SADIE II; 17 used + 3 reserved of 20 cached sources) preserved for compatibility | **`ch02/real_audio/` is locked to exactly 8 regular files**; keep `macbook_audio_latency/` `sha256.txt` bytes untouched; verify `assets/real_audio_clinic_v3/` via `make_real_audio_clinic_v3.py --check` (AST & anti-pure-tone gates); verify `lab/real_audio/` & `micro_toys/real_samples/` via `prepare_v3_real_samples.py --check`; verify legacy `assets/real_audio_clinic/` via `make_real_audio_clinic.py --check`; stage attributions/licenses with site |
| **Room simulation archive** | `codes/chapters/appendix_b/room_audio/` | 18 white-noise room WAVs (counted as the 30th standalone synthetic suite above), `ROOM_RESULTS.png`, `RESULTS.json` & manifest (strictly 21 regular members) | Regenerate only in an isolated `pyroomacoustics==0.10.0` env into a fresh directory; routine checks use read-only `check_room_assets.py` |
| **Upstream lockfiles, research & audits** | `codes/chapters/ch00/{SOURCES,ARCHIVE_SOURCES}.lock.json`, `*STATUS.json`, `source_snapshots/`, `research{,_en}/`, `reports/` | Pinned index of 129 Git + 2 archive upstreams, 7 bilingual research pages (index + 6 manuals) & interface audit reports | Pin official sources & 40-char commit hashes only; write new audits solely to `*_current.json` (**never overwrite historical reports**); see [`research_en/04_source_reproduction.md`](codes/chapters/ch00/research_en/04_source_reproduction.md) |
| **Figure scripts & PNGs** | `scripts/make_figures.py` + 14 `scripts/make_*_figures.py` + `v3_flowcharts_part1..4.py` + `v3_paper_redraws_part1..3.py` + `fetch_ccby_paper_figures.py` (23 figure entrypoints total, backed by `plot_style.py`, `PAPER_FIGURES.lock.json`, `concept_figures_part1..3.py`, `pedagogy_figures_part1..4.py`, `v2_intuition_figures_part1..2.py`), `make_figures_en.py` → `figures/`, `figures_en/`, 35 `figure*.json` | **304 numbered PNGs per language** (`fig01`–`fig87` numerical/experimental, `fig88`–`fig126` conceptual, `fig127`–`fig180` pedagogy, `fig181`–`fig220` v2.0 intuition, `fig221`–`fig262` 42 engineering flowcharts, `fig263`–`fig292` 30 independent paper redraws, and `fig293`–`fig304` 12 CC BY 4.0 official paper figures) + bilingual room plots (`fig_room_results_{zh,en}.png`) & 35 bound JSON reports | Fix plotting scripts and re-render; verify `SourceScriptDigest`, `GeneratorInputs`, and bilingual labels; never hand-edit PNGs; see [`scripts/README_EN.md`](scripts/README_EN.md) |
| **Course home, labs & PDF math** | `scripts/course_home{,_en}/`, `assets/readme/lab/` (incl. `real_audio/`), `scripts/labs/`, `scripts/site_assets/`, `scripts/i18n/{zh,en}.json`, `scripts/inline_layout.js`, `scripts/pdf_math.js`, `scripts/vendor/mathjax-3.2.2/` | Exports `assets/readme/course-intro{,-en}.html` & cover SVGs; **7 offline real-audio interactive browser labs** (incl. `separation-lab.html`, backed by `assets/readme/lab/real_audio/` 27 WAVs / 23 entries / 8.33 MiB and zero-dep multi-channel WAV parser in `lab_dsp.js`, plus 3 starter 4-mic demo WAVs); site frontend assets & bilingual i18n bundles (320 leaf keys each); PDF math layout script & offline MathJax 3.2.2 + SRE 4.0.6 | Run `export_portable.py` after landing-page edits; bundle topic labs via `scripts/labs/build_labs.py` and verify offline real-WAV/zero-external-link checks with `--check`; run `frontend_check.py --ci --require-all` after frontend/`i18n` edits; preserve verbatim bytes and Apache-2.0 licenses in `mathjax-3.2.2/` |
| **Builders & gates** | `scripts/build_{site,pdf}{,_en}.py`, `build_site_data.py`, `serve_site.py`, `fetch_real_audio_v3.py`, `fetch_paper_demo_audio.py`, `prepare_v3_real_samples.py`, `make_real_audio_clinic_v3.py`, `make_real_audio_clinic.py`, `publication_dependencies_en.py`, `quality_check{,_en}.py`, `frontend_check.py`, `style_lint.py`, `run_portable_ci.py`, `heading_aliases.py`, `chapter_identity.py` | Build bilingual static sites & interactive data bundles, serve local HTTP `206` previews, fetch/pack physical datasets & official paper demos, build/verify the 16-group Zero-Oracle clinic v3 (and legacy 12-group clinic), build portable 3-volume hardcover & monograph A4 PDFs, enforce bilingual/frontend gates, style linting, portable CI & anchor aliases | Shared builder changes invalidate both site and PDF input digests; see [`scripts/README_EN.md`](scripts/README_EN.md) |
| **Compiled sites & 3-vol PDFs** | `site/**`, `site_en/**`, `site{,_en}/assets/`, `dist/combined*.html`, `dist/microphone-array-tutorial*.pdf` | 64 static HTMLs per language (21 chapters + 8 legacy routes + 7 research pages + 5 `deep-dives/` + 20 `solutions/` + 1 `micro_toys/` + 2 `ecosystem/`), interactive bundles (`audio_index.json` 35 manifests / 406 tracks, `glossary_{zh,en}.json`, `search_index_{zh,en}.json` & `i18n_{zh,en}.js`), staged audio & bilingual A4 3-volume PDFs | Derived build outputs—never edit directly; each hardcover volume must stay strictly `< 25 MiB` (combined monograph `< 50 MiB`); never hardcode volatile page counts or MiB totals |
| **Repository guides** | `README*.md`, `AGENTS*.md`, `scripts/README*.md`, `codes/chapters/README*.md`, `micro_toys/README*.md`, `COVERAGE*.md`, `THIRD_PARTY*.md`, `upstream/README*.md` | Entrypoints, collaboration rules, coverage matrix, third-party licenses & toolchain guides | Keep shared counts (chapters, figures, labs, micro-toys, lockfiles) and cross-document links synchronized |

> **Chapter Numbering & Legacy PDF Topic IDs**: Quick-Start (`00a_quickstart.md`) follows the Overview; Chapter 0 (`00_math-foundations.md`) uses `E00` and `(0-k)`; Chapters 12–15 are Frontier Topics I–IV (`E12`–`E15`); Chapters 16–18 are Appendices A/B/C (`E16`–`E17`, `(18-k)`). To preserve `ch-0` (Overview) and published PDF named destinations, `scripts/chapter_identity.py` and `chapter_numbering.json` bind stable internal PDF topic IDs (`ch-18` Ch 0 Math, `ch-19` Quick-Start, `ch-20` Appendix C, `ch-14`–`ch-17` Ch 12–15, `ch-12`/`ch-13` Appendices A/B) alongside 8 legacy HTML routes and fragment aliases.

### 1.3 High-Frequency Build & Verification Commands

Run from the repository root using `.venv`:

```bash
# 1. Run Chapter 0 math exercises, pedagogical unit tests, and all 18 micro-toy tests
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --en
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v

# 2. Read-only checks on real audio, room archive, v3/legacy clinics, offline real packs, 7 lab bundles & course-home exports
# (When external caches are present, also run fetch_real_audio_v3.py --check and fetch_paper_demo_audio.py --check)
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py --check

# 3. Re-render figures when plotting scripts change (first 126 EN figs + native bilingual Figs 127–180 + v2.0 Figs 181–220 + v3 flowcharts 221–262 + paper redraws 263–292 + CC BY 4.0 official figures 293–304 & room plots; all 23 scripts listed in scripts/README_EN.md)
.venv/bin/python scripts/make_figures.py
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --lang both
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both
.venv/bin/python scripts/v3_flowcharts_part1.py --lang both    # plus part2..4 (Figs 221–262)
.venv/bin/python scripts/v3_paper_redraws_part1.py --lang both # plus part2..3 (Figs 263–292)
.venv/bin/python scripts/fetch_ccby_paper_figures.py --check   # offline check for CC BY 4.0 Figs 293–304 & PAPER_FIGURES.lock.json

# 4. Build bilingual static sites and portable 3-volume hardcover PDFs (pin --build-date YYYY-MM-DD; supports --volume {1,2,3,all} and single-book monograph)
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
.venv/bin/python scripts/build_pdf.py --volumes && .venv/bin/python scripts/build_pdf_en.py --volumes
.venv/bin/python scripts/build_pdf.py && .venv/bin/python scripts/build_pdf_en.py

# 5. Run bilingual release gates, language-bar/frontend checks, and editorial style linter
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/frontend_check.py --ci --require-all
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py
.venv/bin/python scripts/style_lint.py --strict --layer1-audit
.venv/bin/python scripts/style_lint.py --en --strict --layer1-audit
```

Prose-only edits do not require re-rendering unchanged figures; plotting edits require regenerating and inspecting affected PNGs; chapter, navigation, or builder edits require rebuilding affected HTML and PDF outputs. When Chrome, optional packages, or network access are unavailable on a host, report skipped checks honestly instead of claiming full verification.

## 2. Rule Priority, Authorization, and Scope Control

### 2.1 Rule Priority Hierarchy

Three **non-negotiable hard constraints** must hold simultaneously on every task:

- **Obey system safety and data-integrity boundaries**: Never run unauthorized or destructive commands, and never corrupt user edits or Git history.
- **Obey task scope and authorization boundaries**: Authorization defines permitted actions—never permission to fabricate facts, equations, numbers, or citations.
- **Guarantee factual and mathematical accuracy**: Never write known errors or unverified assertions merely to fill a table or match phrasing.

Once all three hard constraints hold, rank quality objectives strictly as follows:

1. **Primary-source provenance and reproducibility**: Pin claims to assumptions and primary citations; record parameters, conventions, and fixed PRNG seeds for simulations.
2. **Reader comprehension and cohesive textbook narrative**: Weave definitions, intuition, zero-gap derivations, worked examples, and failure boundaries into calm academic prose without bolting repetitive boilerplate disclaimers onto paragraph ends.
3. **Cross-book consistency and artifact synchronization**: Keep terminology, notation, numbering, navigation, and compiled site/PDF outputs aligned.
4. **Typesetting and local polish**: Ensure crisp layouts and balanced paragraphs without altering technical meaning or substituting polish for verification.

### 2.2 Authorization, Uncertainty, and Change Control

- **Workspace & scope**: Inspect `git status` / `git diff` before editing and never overwrite pre-existing user or collaborator changes; log out-of-scope findings by path and line without editing unrelated files; never open external issues/PRs or `git commit` / `git push` unless explicitly asked.
- **Handling uncertainty**: Scratch notes may mark items `TBD`, but published Markdown, HTML, and PDF files must never contain placeholders (`TODO`, `TBD`, `pending`). State bounded conclusions when evidence is incomplete; never delete defect logs or weaken quality gates.
- **Cross-references & deep-link contracts**: After modifying terms, equations, figures, or exercises, verify every consumer by **semantic content** rather than uniform offset shifting. Published `sec-x-y` and `sec-N` anchors are public contracts: record old topic ownership before renumbering, register historical aliases in `scripts/heading_aliases.py`, update visible prose section numbers, and verify unique HTML/PDF `id`s.

## 3. Tiered Workflows and Review Dimensions

### 3.1 Classify by Risk and Blast Radius

Line count alone does not measure blast radius—one sign change in a steering vector affects the entire book.

| Tier | When Applicable | Minimum Workflow |
|---|---|---|
| **Minor Fix** | Typos, punctuation, broken local links with no change to claims, equations, figures, or headings | Read context → minimal edit → check diff & links → rebuild affected pages if needed |
| **Chapter-Level** | Changes to derivations, examples, figures, terminology, or chapter pedagogy | Audit direct consumers → plan & verify primary equations → exclusive file writes → recompute, re-render, rebuild & spot-check |
| **Book-Wide** | Global structure, unified notation/style, toolchain upgrades, or full-book audits | Read-only audit into deduplicated ledger → mutually exclusive parallel writes → single coordinator full build & item-by-item verification |

### 3.2 Defect Severity and Ten Review Dimensions

Log defects as `ID | File & Line/Figure | Category | Severity | Evidence | Proposed Fix | Owner | Status | Verification`. Severities: **P0 (Blocker: build failure, missing core artifact, data-safety risk)**, **P1 (Critical: wrong core equation, number, unit, citation, or conclusion)**, **P2 (Major: skipped derivation step, missing failure boundary, broken deep link)**, **P3 (Minor: local phrasing or formatting)**. Lifecycle states: `Identified / In Scope / Modified / Verified / Deferred / Out of Scope` (zero open P0/P1 in any release; never mark `Verified` before inspecting compiled outputs).

Review across ten dimensions: (1) Completeness, (2) Logical order (zero use-before-definition), (3) Expository depth, (4) Equations & independent recomputation, (5) Worked examples & failure boundaries, (6) Figure & table legibility, (7) Heading/TOC/bookmark navigation, (8) Rendering & deterministic reproducibility, (9) Accessibility (`lang`, `alt`, `<th scope="col">`, `/StructTreeRoot`, `Formula` `ActualText`), and (10) Calm textbook prose style.

## 4. Evidence Tiers, Citations, and Metric Conventions

### 4.1 Four Evidence Tiers

| Tier | Source Type | Valid Support | Usage Rule |
|---|---|---|---|
| **A: Primary** | Standards, original papers, corpus manuals, pinned upstream commits | Equation provenance, standard limits, algorithm definitions, benchmarks, code behavior | Preferred; cite exact section, equation, table, version, or 40-char commit hash |
| **B: Authoritative Exposition** | Classic monographs, peer-reviewed surveys, university lectures | Consensus definitions, historical context, physical intuition, taxonomy | Valid for exposition; never substitutes for primary benchmark tables |
| **C: Project / Vendor Docs** | Repository `README`s, datasheets, application notes | Implementation parameters, APIs, vendor specs, reproduction steps | Supports only claims about that specific project/version and verification date |
| **D: Discovery Leads** | Search snippets, blogs, forum posts | Keyword discovery to trace back to Tier A–C originals | **Never** cite as technical evidence or list in references |

Label preprints explicitly as preprints, and bind challenge references (`CHiME`, `DNS`, `AEC`, `LOCATA`, `DCASE`, `NOTSOFAR`) to exact edition, track, and split. Before adding a recent paper to main sections, pass the **four-part gate**: explain (1) which baseline failure it addresses, (2) which mathematical/architectural step changed, (3) what assumptions it needs, and (4) how to verify or apply it in system selection.

### 4.2 Eight-Point Metric Specification and Measurement Rules

Every performance figure requires eight elements: (1) dataset & real vs. synthetic nature; (2) acoustic setup ($f_s$, mic/channel counts, reference role, SNR/SER/$T_{60}$); (3) algorithm config (window, hop, taps, guard $\Delta$, causality/lookahead); (4) exact metric, unit & direction (distinguish `SI-SDR` from `SI-SDRi`, and percentage points from relative change: `20% → 15%` is **5 percentage points** or **25% relative reduction**); (5) matched baseline; (6) statistical summary (mean/median/CI, trial count $N$, failures, fixed seed); (7) compute/latency context (compute `RTF` strictly against **hop duration $H/f_s$**, never window $N/f_s$ or multiplied by channel count $M$); and (8) exact source pointer.

Multi-scenario selection fixes weights and failure rules upfront; candidates whose confidence intervals straddle a hard threshold or lack hardware measurements are marked **insufficient evidence**. State delay/gain alignment explicitly, separate linear AEC residual from post-NLP output, and separate unlabeled set error (`OSPA`/`GOSPA`) from ID switches (`IDSW`/`MOTA`).

## 5. Equations, Worked Examples, Figures, and Zero-Gap Exposition

### 5.1 Eight-Step Equation Check & Five-Step Deep-Math Protocol

Verify every core equation across eight steps: (1) physical assumptions upfront; (2) explicit sign and coordinate conventions; (3) symbol definition, shape & units on first use; (4) zero skipped non-trivial algebra steps; (5) dimensional, shape, Hermitian PSD & regularization-unit audit; (6) limiting/degenerate cases ($M=1$, noiseless, anechoic, matched steering); (7) independent recomputation on a small hand-calculable example matching `core/` code; and (8) monotonic per-chapter `\tag{c-k}` numbering and semantic cross-reference checks. Keep multi-line display equations outside `>` blockquotes; separate power dB ($10\log_{10}$) from equal-impedance amplitude dB ($20\log_{10}$); preserve reference suffixes (`dB SPL`, `dBFS`, `dBm`).

Unpack every deep or core derivation via the **Five-Step Protocol**: (1) physical/geometric intuition ($\le 80$ words, zero undefined symbols) → (2) minimal 1D/2D hand-calculable toy example → (3) zero-jump `aligned` derivation + dimensional/limit sanity check → (4) visual figure walkthrough → (5) one-sentence falsifiable failure boundary. Use four worked-example tiers: **Anchor Hand Calculation** (complete inputs, substitution, intermediates, rounding, takeaway & failure boundary), **Auxiliary Example**, **Engineering Case**, and **Counterexample / Boundary Case**.

### 5.2 Figure and Table Standards

All numbered figures are generated deterministically by `scripts/make_*_figures.py` with fixed PRNG seeds:

- **Single concept & human-scale digits**: Label all axes with units; display 2–3 significant digits on plots (full precision belongs in `reports/*.json`); never bake boilerplate audit disclaimers into PNG bitmaps.
- **Grayscale & rendered font legibility**: Pair colors with distinct line styles/markers; check effective font sizes at A4 body width (~165 mm, $\ge 7\,\mathrm{pt}$) and web width (~860 px, $\ge 11\,\mathrm{CSS\ px}$).
- **Bilingual purity gates**: Chinese figures (`figures/`) must avoid untranslated English labels, and English figures (`figures_en/`) are enforced by `make_figures_en.py` and `quality_check_en.py` to contain zero residual CJK or fullwidth characters.
- **Block-diagram fidelity & native tables**: Match signal/reference/mask dataflow exactly to code (never omit the AEC loudspeaker-to-mic loop); use native Markdown tables (never `matplotlib.table()` rasters) with explicit units, `missing / N/A / not_run` markers, and A4-safe widths.

## 6. Academic Prose Style, Four-Layer Separation, and Global Notation Canon

### 6.1 Plain, Calm Textbook Prose

Use calm, direct academic prose across chapters, `README`s, and captions (referring to "this book" or "this tutorial," never "this report"), with leading-zero decimals (`0.5`, never `.5`). Apply a three-step edit pass—**deletion** (cut throat-clearing warmups), **referent check** (replace ambiguous "this/it" with exact signals or matrices), and **concretization** (replace vague metaphors or slang with observable conditions and actions).

Eliminate repetitive boilerplate disclaimers and alarmist prohibitions (at most one calm `> **Scope & Reproduction Note**` box per chapter), speedrun jumps ("obviously," "it follows immediately"), mega-paragraphs and nested parentheticals, survey name-dropping walls (convert $\ge 4$-paper prose dumps into comparison tables), and awkward translation calques.

### 6.2 Four-Layer Physical Architecture and Anti-Leakage Routing

| Layer | Physical Paths | Must Contain | Must Exclude |
|---|---|---|---|
| **Layer 1: Core Textbook Backbone** | `chapters/*.md`, `chapters_en/*.md` | Physical intuition, assumptions, zero-gap derivations, worked examples, figure walkthroughs, physical failure boundaries & selection criteria; at most 1 calm scope box per chapter | Raw 40-char Git SHAs, `#sec-u-` hashes, raw Python list matrices, internal research tags, `PCG64`/`STATE.npz`/`test_codes_`, full exercise solutions, volatile chip part numbers & stacked disclaimers |
| **Layer 2: Deep Dives & Source Manuals** | `deep-dives{,_en}/*.md`, `codes/chapters/ch00/research{,_en}/*.md` | 18 chapter-indexed math first-aid cards, 3 extended derivation manuals, plus third-party file/line pointers, tensor axis differences, upstream bug analyses & real-recording CLI workflows | Never leak back into Layer 1 textbook prose |
| **Layer 3: Solutions, Micro-Toys & Machine Contracts** | `solutions{,_en}/`, root `micro_toys/` (18 micro-toys & `real_samples/`), `MANIFEST.json`, `SOURCES.lock.json`, `reports/*.json`, `tests/` | All 360 full exercise solutions (36 bilingual chapter manuals under isolated `\tag{S{c}-k}` numbering, Vol. 3), ear-first symptom triage card, 18 pure-NumPy hands-on micro-toys (with real-WAV execution), plus SHA-256 digests, integer PCM sums & edge-case unit tests | Never leak machine contracts or test internals into textbook prose or figure bitmaps |
| **Layer 4: Living Ecosystem Almanac** | `ecosystem/` | Quarterly updates on benchmark challenges, audio chips, seven device BOMs, 2026 standards, and open-source repo status | Excluded from 3-volume hardcover print PDFs; never mixes with timeless Layer 1 physics |

### 6.3 Global Mathematical Notation Canon (`N1–N10`) & Positive-Exponent Convention

The entire repository uses the forward Fourier kernel $e^{-\mathrm{j}2\pi ft}$, with Mic 1 at $x=0$, Mic 2 along $+x$, broadside $+y$ at $0^\circ$, and positive azimuth $\theta>0^\circ$ clockwise toward Mic 2; thus Mic 2 receives the wavefront earlier ($\tau_{21}=-d\sin\theta/c<0$), and the far-field steering vector uses the **positive exponent** $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}}=e^{+\mathrm{j}2\pi f d(m-1)\sin\theta/c}$ uniformly across `chapters/`, `codes/`, and `micro_toys/`.

- **N1 (Mic indexing)**: Default **1-based** ($m=1,\dots,M$, Mic 1 as reference origin); local **0-based** indexing must explicitly switch symbol to $i=0,\dots,M-1$ and declare it before the equation.
- **N2 (Noise & covariances)**: Continuous signals $x(t)$, discrete sequences $x[n]$, $R[l]$; additive sensor noise always $v_m[n]$ (never `n_m[n]`); spatial covariances use the $\mathbf{R}$ family (sensor floor $\mathbf{R}_{vv}$, total interference+noise $\mathbf{R}_{nn}$, observation $\mathbf{R}_{xx}$, sample $\hat{\mathbf{R}}_{xx}$); reserve $\mathbf{C}$ for LCMV constraint matrices ($\mathbf{C}^H\vec{w}=\vec{f}$).
- **N3 (Matrix products)**: `\odot` globally denotes **Hadamard elementwise product**; `\diamond` globally denotes **column-wise Khatri–Rao product**; `\otimes` denotes Kronecker product.
- **N4 (Residual noise PSD & time-varying variance)**: Residual noise PSD estimate $\hat{\lambda}_d$; local STFT speech variance $\sigma^2_{k,\ell}$.
- **N5 (STFT indices & tensors)**: Exclusively $[k,\ell]$ in math (frequency $k$ first, frame $\ell$ second; never overloading sample index $n$); default code tensor layout `(C, F, T)` documented in Appendix A `§16.1`.
- **N6 (No bare $\varepsilon$; five scoped small quantities)**: Absolute diagonal loading $\varepsilon_{\mathrm{dl}}$ (short $\varepsilon$; MINT $\varepsilon_{\mathrm{MINT}}$), relative loading $\alpha_{\mathrm{dl}}$, NLMS regularization $\varepsilon_{\mathrm{nlms}}$, sampling-rate offset $\rho_{\mathrm{sro}}$, and robust steering-error ball radius $\delta_{\mathrm{err}}$.
- **N7 (Angular frequencies, coherence & particle velocity)**: Continuous frequency $f$ ($\mathrm{Hz}$), analog $\omega=2\pi f$ ($\mathrm{rad/s}$), digital $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$); binaural noise magnitude-squared coherence $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$; 3D acoustic particle velocity phasor $\vec{v}_{\mathrm{p}}$ (decoupled from unit direction $\vec{u}$).
- **N8 (Spherical-harmonic order & objective)**: Maximum spherical-harmonic order $N_{\mathrm{sh}}$ (total $(N_{\mathrm{sh}}+1)^2$ channels; reserve $L$ for loudspeakers, filter taps, or snapshots); optimization cost function $\mathcal{J}$ (decoupled from cylindrical Bessel $J_n$).
- **N9 (Manifold matrix & RTF disambiguation)**: Steering manifold matrix $\mathbf{A}$; real-time factor $\mathrm{RTF}_{\mathrm{cpu}}$ (strictly compute time divided by hop duration $H/f_s$) strictly separated from relative transfer function vector $\vec{h}_{\mathrm{rtf}}$.
- **N10 (Typesetting & NumPy conventions)**: Upright `\mathrm{j}`, real transpose `^\top`, Hermitian `^H`, expectation `\mathbb{E}[\cdot]`, column vectors `\vec a`, matrices `\mathbf R`, upright text subscripts `\mathrm{...}` (never `\rm`). Use `$` / `$$` exclusively (never `\( \)` / `\[ \]`, never backtick-wrapped math), monotonic chapter `\tag{c-k}` starting at `1`, and `A.conj().T` in NumPy.

## 7. Verification Matrix and Release Gates

| Change Type | Mandatory Verification | Pass Criteria |
|---|---|---|
| Prose, terms & links | Re-read context; run `style_lint.py --strict --layer1-audit` (ZH + EN) & `language_bars.py --check` | Zero hard-gate failures, dead links, or placeholders; ZH↔EN bar/heading/`\tag` parity |
| Equations, calcs & micro-toys | Recompute independently; check units, `+1j`/conjugation, limits & `test_codes*.py` / `test_micro_toys*.py` | Reproducible steps, N1–N10 compliance & agreement with `core/` and `micro_toys/` |
| Plotting scripts | Re-render affected ZH/EN PNGs; inspect at final print/web width | Deterministic output, clean labels, bilingual figure purity & `SourceScriptDigest` pass |
| Sites & 3-vol PDFs | Rebuild `site/`, `site_en/` & portable 3-volume (`--volumes`) / monograph PDFs; run `frontend_check.py --ci --require-all`, `quality_check.py` & `quality_check_en.py` | Zero exit code, symmetric site data bundles, each hardcover volume `< 25 MiB` (monograph `< 50 MiB`) at `0.7500` print scale (`< 0.74` abort), verified bookmarks, formulas, tables & pagination |
| Build scripts & deps | Run affected builders + `unittest discover` / `run_portable_ci.py` | Zero unintended diffs or dependency drift; independent numerical test expectations |

The currently published combined-monograph outline baseline is: 21 part-level, 184 section-level, and 704 subsection-level bookmarks, 909 outline items total. Current structural baselines pinned by builders and release gates: **304+304 numbered bilingual PNGs** (`fig01`–`fig87` numerical/experimental, `fig88`–`fig126` conceptual, `fig127`–`fig180` pedagogy, `fig181`–`fig220` v2.0 intuition, `fig221`–`fig262` 42 engineering flowcharts, `fig263`–`fig292` 30 independent paper redraws, and `fig293`–`fig304` 12 CC BY 4.0 official paper figures) + **bilingual room plots** (`fig_room_results_zh.png` / `fig_room_results_en.png`), **7 offline real-audio interactive browser labs** (incl. `separation-lab` and `assets/readme/lab/real_audio/` 27 WAVs / 23 entries / 8.33 MiB), **18 pure-NumPy micro-toys** (`micro_toys/`, incl. `_real_audio.py` & `real_samples/` 8 WAVs / 1.81 MiB), the **16-group, 66-track Zero-Oracle Real-Audio Clinic v3** (`assets/real_audio_clinic_v3/`, 13.02 MiB, alongside legacy `assets/real_audio_clinic/` 12 groups / 53 clips), and **64 static HTML pages per edition** (21 core chapters + 8 legacy routes + 7 research pages + 5 `deep-dives/` + 20 `solutions/` + 1 `micro_toys/` index + 2 `ecosystem/`). Bilingual site interactive bundles maintain symmetric structure: **320** leaf keys each in `i18n/{zh,en}.json`, **35 manifests / 406 tracks** in `audio_index.json`, with `glossary_{zh,en}.json` (including `N1–N10`) and `search_index_{zh,en}.json` regenerated dynamically and audited for parity; all 36 bilingual chapter solution manuals use the isolated `\tag{S{c}-k}` namespace to prevent cross-volume formula tag collisions. Both bilingual PDF sets (portable 3-volume hardcover via `--volumes`: Vol. 1 Foundations & Core, Vol. 2 Engineering & Special Topics, Vol. 3 Solutions & Cheatsheets, strictly `< 25 MiB` per volume; optional single monograph `< 50 MiB`) enforce a nominal print scale of **`0.7500`** (`< 0.74` aborts the build); exact page counts, byte sizes, and semantic formula counts are read from each build log and gate run rather than hardcoded here. Gates never derive expected values from the artifacts under test; PDF bookmarks must resolve via HTML heading-`id` named destinations with verified page/viewport coordinates, alongside sparse-page, body-scale, and `Formula` `ActualText` checks.

Numerical unit tests must derive expectations from hand math, analytic bounds, or independent implementations—never from the function under test. Real-valued APIs must reject complex inputs before casting and cover overflow scaling, Hermitian PSD vs. loaded PD checks, zero energy, rank deficiency, all-dropout sequences, and boundary angles.

## 8. Engineering Discipline, Licensing, and Asset Contracts

### 8.1 Dual Licensing and Upstream Supply-Chain Rules

- **Dual license**: Original code, scripts, and tests are under the **MIT License** ([`LICENSE`](LICENSE)); original textbook prose, research manuals, and original pedagogical figures (`fig01`–`fig292`) are under **CC BY-NC-SA 4.0** ([`LICENSE-DOCS`](LICENSE-DOCS)). Third-party adaptations (`NumpyOnlineWPE011`, vendored `mathjax-3.2.2/`), the 12 CC BY 4.0 official paper figure groups (`fig293`–`fig304`, pinned in `scripts/PAPER_FIGURES.lock.json` and attributed in `THIRD_PARTY_EN.md`), public datasets (DEMAND CC BY-SA 3.0, LOCATA ODC-By 1.0, plus the Real-Audio Listening Clinic datasets under `assets/real_audio_clinic/`: AISHELL-3 Apache-2.0, LibriSpeech CC BY 4.0, OpenSLR SLR28 Apache-2.0, and SADIE II Apache-2.0), and Git-ignored `_downloads/` checkouts are **never relicensed** and retain their upstream terms.
- **Environments & dependencies**: Keep `.venv` pinned to `requirements.txt` (`numpy`, `matplotlib`, `Markdown`, `pypdf`, `pillow`, `fonttools`); install optional packages (`scipy`, `pyroomacoustics==0.10.0`, FFTW) strictly inside isolated `/tmp` virtualenvs. Frontend syntax and lab-export verification require Node.js (pinned to Node 20 in CI for `node --check` inside `frontend_check.py` and `assets/readme/lab/export-lab.mjs --check`). Pin release PDF dates via `--build-date YYYY-MM-DD` or `SOURCE_DATE_EPOCH`.
- **Upstream lockfiles & audit boundaries**: Classify every method in `COVERAGE*.md` into exactly one status (`Runnable Local Baseline / External Reference Implementation / Principle Index / Explicitly Excluded`). Pin Git upstreams in `SOURCES.lock.json` by official HTTPS URL, 40-char commit, and code license (the 32 sparse-checkout exclusion rules are enforced by `fetch_upstreams.py`), and non-Git tarballs/ZIPs separately in `ARCHIVE_SOURCES.lock.json`. Generate status files solely via `--verify --report`, preserving `source_selection_mismatch` and local-modification failures honestly without overwriting `_downloads/`. Scrub outer Git env vars, separate code/weight/data licenses, and write new audits only to `*_current.json` without modifying historical reports.

### 8.2 Exercises, Audio, Tracking, and TeX Source Hygiene

- **360 stable exercise IDs & 38 dual-track CLIs**: Never move, delete, or rename `E00-01`–`E17-13` (tier exercises in-place); new exercises never inflate the 388-row algorithm tally, and importing modules must never trigger runs, disk writes, or network access. Stateful exercises specify time units, block sizes, update instants, and freeze semantics; WER scorers require explicit ordered token lists. All **38** five-mode dual-track exercise CLIs (35 via `run_chapter_cli` / `cli_summary` + 3 extended-argument entrypoints: `ch00.chapter00_exercises`, `ch04.doa_resolution_trials`, `ch15.chapter15_exercises`), together with `ch00.quickstart_two_mic` (**39** `--en` bilingual entrypoints total), must emit zero CJK or fullwidth characters under `--en` and `--list --en`, serialize strict finite JSON under `--json`, and default to concise summary tables on non-TTY stdout (`ch02_05_baselines` / `ch06_09_baselines` also support `--json`).
- **Audio assets & hardware archives**: All 283 published WAVs apply one shared export gain per comparison group (no per-file peak normalization), report analytic, float, and readback `PCM16` integer metrics (`E`, `D`, `E/D`) separately, keep every `--check` strictly read-only, and default HTML `<audio>` to non-autoplay with volume-down guidance. Preserve the exact 8 regular members of `codes/chapters/ch02/real_audio/` and every byte verified by `codes/chapters/ch10/examples/macbook_audio_latency/sha256.txt`.
- **Tracking clocks & circular statistics**: Log `state_time`, `measurement_time`, and frame-end data availability time separately to prevent double extrapolation; wrap circular innovations to $[-180^\circ, 180^\circ)$, flag undefined circular means at zero resultant length, preserve exact zero-prior support in particle shifts, retain between-mode mean spread in mixture variances, and distinguish PHD intensity mass, cardinality, and existence probability.
- **TeX & Markdown source hygiene**: Guard replacements against backslash escapes (`\a`, `\t`, `\r`, `\b`) corrupting `\approx`, `\tau`, `\rho`, `\beta`; reject raw C0/DEL control bytes outside `\n`, `\r`, `\t`; never indent prose by 4 spaces after an unindented `$$` display block (otherwise Markdown parses it as `<pre><code>` and skips MathJax); keep fenced code blocks and display equations flush-left so `#` comments inside list-indented fences never escape as fake `<h1>` headings; insert a space after `\\` before `(` in LaTeX matrices or multiline equations (`\\ (`) to avoid triggering the `\(` delimiter check; await layout, webfonts, and paint after each scroll during browser visual QA.

### 8.3 Handoff Guardrails for New Agents

- **Pedagogical bar & multi-round convergence**: Write for undergrads and first-year grad students (assuming only calculus, real linear algebra, and basic probability) with smooth progression—the deeper the math (especially complex analysis onward), the fuller the refresher, geometry, zero-skip steps, hand check, and failure boundary in natural textbook prose (no mechanical 4-label rubrics). Any chapter- or book-wide change requires independent read-only adversarial QA rounds until **`0 P0 / 0 P1`**, followed by `style_lint.py --strict --layer1-audit` (ZH + EN), `frontend_check.py --ci --require-all`, and `run_portable_ci.py --simulate-portable`.
- **Keep `ROOT / 'reviews'` untouched in the 5 SHA-pinned audit scripts**: Although `reviews/` was deleted, `ch12/examples/audit_{upstream_imaging,damas_author}_contracts.py`, `ch13/examples/audit_upstream_distributed_contracts.py`, `appendix_a/examples/audit_upstream_solver_contracts.py`, and `appendix_b/examples/audit_tac_contracts.py` bind their script SHA-256 into committed `*_current.json` reports; never edit their `forbidden_roots`.
- **PDF terminal `<p>`, no prose links to legacy aliases & non-heading anchor `titles` registry**: Terminal chapter `18_appendix-advanced-math.md` (ZH + EN) must end with a plain `<p>` before `---` and footer (`append_book_end`). Never point prose links at legacy sequential aliases rendered as inline `<span class="anchor-alias">` (e.g., `00_overview.md#sec-6`), which causes PDF named-destination coordinate mismatches in Chrome. Whenever prose links to an internal anchor that is neither a heading nor an exercise ID (such as a figure anchor or custom card anchor), register it identically in the `titles` dictionary of both `scripts/build_pdf.py` and `scripts/build_pdf_en.py`, matching the source figure `alt` or target title verbatim.
- **PDF `0.7500` print scale & `pdf_math.js` guardrails**: Split overwide single-line display equations into multiline `aligned` blocks; `build_pdf.py` applies compact styling to tables with `>= 7` columns and aborts when print scale drops below `< 0.74` (nominal baseline `0.7500`); in `scripts/pdf_math.js`, keep `repeatTableHeaderMath` ahead of wide-table detection, force-set `min-width: 0 !important` (overriding MathJax's default minimum width) and shrink font size with `!important` on overwide `\tag`ged equations, and constrain `<pre>` block widths so wide lines never collapse global page scale.
- **Frontend & zero-external-link gates**: After modifying `scripts/i18n/*.json`, `scripts/site_assets/*`, `scripts/build_site_data.py`, `scripts/serve_site.py`, or any of the 7 browser labs (incl. `separation-lab`), run `frontend_check.py --ci --require-all`, `scripts/labs/build_labs.py --check`, and `node assets/readme/lab/export-lab.mjs --check` to enforce JS syntax, bilingual key parity, and offline zero-external-link compliance.
- **English figure translations & PDF size budget**: Any edit to `scripts/figure_en_translations.json` invalidates `TranslationTableSHA256` across the first 126 EN PNGs (Figs 1–126)—re-run full `make_figures_en.py` (Figs 127–180 are rendered natively in both languages by `make_pedagogy_figures.py --lang both`, Figs 181–220 by `make_v2_intuition_figures.py --lang both`, Figs 221–262 by `v3_flowcharts_part1..4.py --lang both`, Figs 263–292 by `v3_paper_redraws_part1..3.py --lang both`, Figs 293–304 by `fetch_ccby_paper_figures.py`, and bilingual room plots `fig_room_results_{zh,en}.png` by `redraw_room_results.py --export-bilingual`, none relying on that translation table) and keep 256-color quantization on concept, pedagogy, and v3 figures so each hardcover volume stays `< 25 MiB` and any single monograph stays `< 50 MiB`.
- **Atomic structural sync & sandbox boundary**: When changing chapter, heading, or research-page counts, update `chapter_numbering.json`, `heading_aliases.py`, `chapter_anchors.py`, `build_{site,pdf}{,_en}.py`, `build_site_data.py`, `scripts/i18n/{zh,en}.json`, `publication_dependencies_en.py`, `quality_check{,_en}.py`, `AGENTS*.md`, `README*.md`, `.github/workflows/pages.yml`, tests, and `language_bars.py` atomically. Sandboxed agents without host Chrome can finish prose, figures, sites, `build_pdf*.py --html-only`, and `run_portable_ci.py --simulate-portable`, leaving only final Chrome PDF printing and sparse-page inspection to a host shell.

## 9. Completion Handoff Format

Structure completion reports concisely in order (omitting inapplicable sections):

1. **Executive Summary**: 2–3 sentences covering what was completed and any open items;
2. **Key Changes by Theme**: Modified targets, rationale, and impact;
3. **File List**: Clickable paths to authoritative sources and regenerated outputs;
4. **Verification Results**: Exact commands run and pass/fail/not-run outcomes (never a bare "tested");
5. **Unverified Items & Risks**: Missing host tools/conditions and exact follow-up commands;
6. **Primary Sources**: Included only when external papers or standards were consulted.
