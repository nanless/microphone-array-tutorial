# AGENTS_EN.md — Long-Term Engineering & Authoring Guidelines

🌐 [简体中文](AGENTS.md) ｜ **English**

> Read this document in full before modifying anything in this repository. It governs technical and pedagogical quality, mathematical and experimental rigor, engineering boundaries, and release verification.
> Whenever rules appear to conflict, resolve them strictly by the priority hierarchy in Section 2.1 rather than applying lower-priority clauses mechanically.

## 1. Project Mission and Repository File Map

### 1.1 Target Audience and Pedagogical Promise

This repository is a bilingual (Chinese & English) open textbook and runnable engineering laboratory, *Microphone Array Signal Processing: From Fundamentals to Industrial Practice*, serving beginners, researchers, and audio systems engineers. Starting from mathematical and signal-analysis foundations (Chapter 0) and physical multi-microphone intuition (Chapter 1), the book develops six core tasks—sound source localization (`DOA`), beamforming, acoustic echo cancellation (`AEC`), blind dereverberation (`WPE`), speech separation, and source tracking—then bridges directly into real-time systems engineering, selection and acceptance testing, plus four frontier topics on acoustic imaging, distributed wireless arrays, spatial wearable arrays, and conditioned target extraction.

Every core chapter delivers four items simultaneously:

1. **Exact definitions paired with physical intuition**;
2. **Zero-gap mathematical derivations** that never skip intermediate steps;
3. **Hand-verifiable numerical examples** backed by pure-NumPy code;
4. **Explicit operating assumptions, physical failure boundaries, and engineering selection criteria**.

After the Overview, the 15-minute Quick-Start (`00a_quickstart.md`) builds two-microphone intuition up front; self-contained mathematical derivations and 16 foundational exercises live in Chapter 0 (`00_math-foundations.md`), the master notation table, bilingual glossary, and numerical pitfalls live in Appendix A (`16_appendix-symbols-math.md`), study paths, troubleshooting tables, and capstone exercises live in Appendix B (`17_appendix-guide.md`), and on-demand advanced mathematical tools live in Appendix C (`18_appendix-advanced-math.md`).

### 1.2 Authoritative Sources vs. Generated Artifacts

Before editing any file, confirm whether it is an **authoritative source** or a **generated artifact**. Whenever a generated artifact has a defect, fix its authoritative source or build script and regenerate—never hand-patch PNGs, WAVs, HTML, PDFs, or manifest JSONs.

| Category | Authoritative Paths & Outputs | Role | Modification & Verification Rule |
|---|---|---|---|
| **Bilingual chapters** | `chapters/*.md`, `chapters_en/*.md` | Overview, Quick-Start, 16 main/frontier chapters (Ch 0–15), and 3 appendices (21 parts total) | Edit ZH & EN atomically; verify cross-chapter links, heading parity, and `\tag` multisets |
| **Pedagogical code** | `codes/chapters/{ch00..ch15,appendix_a,appendix_b}/` | Shared numerical kernels live once in the chapter where first derived; `ch00/` hosts Ch 0 math, cross-chapter runners & indexes | Edit the single authoritative kernel; sync tests, `COVERAGE*.md` & prose; see [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md) |
| **Shared I/O & bars** | `codes/chapters/ch00/io_contracts.py`, `scripts/language_bars.py` | Regular parent-chain/member validation, strict finite JSON, atomic replace; 74 bilingual `🌐` language bars (37 ZH/EN pairs) | Run `language_bars.py` after adding/renaming paired docs (never hand-edit); `io_contracts.py` edits require refreshing bound manifest digests |
| **Synthetic audio** | `codes/chapters/ch00/audio/MANIFEST.json`, per-chapter `audio/` & 30 standalone `*_audio/` | Main 27 groups / 109 WAVs + 30 standalone suites / 170 WAVs (29 regular suites totaling 152 WAVs + 30th suite of 18 Appendix B room-simulation WAVs, incl. `ch08/gss_audio/STATE.npz`), 279 synthetic WAVs total | One shared export gain per comparison group; never hand-edit WAVs; `--check` strictly read-only; see [`codes/chapters/README_EN.md#audio-inventory`](codes/chapters/README_EN.md#audio-inventory) |
| **Real recordings & hardware logs** | `codes/chapters/ch02/real_audio/`, `ch10/examples/macbook_audio_latency/`, `assets/readme/cases/locata/`, `assets/real_audio_clinic/`, `scripts/fetch_real_audio_sources.py` | DEMAND 10 s excerpt & derivatives (4 WAVs, CC BY-SA 3.0); MacBook Air latency archive; homepage LOCATA 4 WAVs (ODC-By 1.0); Real-Audio Listening Clinic 12 groups / 53 WAVs + 53 WebPs (AISHELL-3 / LibriSpeech / OpenSLR SLR28 / SADIE II; 17 used + 3 reserved out of 20 cached external sources: `hrir_060` / `hrir_330` / `rir_medium_8ch`) | **`ch02/real_audio/` is locked to exactly 8 regular files**; keep `macbook_audio_latency/` `sha256.txt` bytes untouched; verify `assets/real_audio_clinic/` read-only via `make_real_audio_clinic.py --check`; stage attributions/licenses with site |
| **Room simulation archive** | `codes/chapters/appendix_b/room_audio/` | 18 white-noise room WAVs (counted as the 30th standalone synthetic suite above), `ROOM_RESULTS.png`, `RESULTS.json` & manifest (strictly 21 regular members) | Regenerate only in an isolated `pyroomacoustics==0.10.0` env into a fresh directory; routine checks use read-only `check_room_assets.py` |
| **Upstream lockfiles, research & audits** | `codes/chapters/ch00/{SOURCES,ARCHIVE_SOURCES}.lock.json`, `*STATUS.json`, `source_snapshots/`, `research{,_en}/`, `reports/` | Pinned index of 129 Git + 2 archive upstreams, 7 bilingual research pages (index + 6 manuals) & interface audit reports | Pin official sources & 40-char commit hashes only; write new audits solely to `*_current.json` (**never overwrite historical reports**); see [`research_en/04_source_reproduction.md`](codes/chapters/ch00/research_en/04_source_reproduction.md) |
| **Figure scripts & PNGs** | `scripts/make_figures.py` + 13 `scripts/make_*_figures.py` scripts (14 figure entrypoints total, backed by `plot_style.py`, `concept_figures_part1..3.py`, `pedagogy_figures_part1..4.py`), `make_figures_en.py` → `figures/`, `figures_en/`, 35 `figure*.json` | 180 numbered PNGs per language (incl. Figs 88–126 conceptual and Figs 127–180 pedagogy diagrams) + 35 bound JSON reports | Fix plotting scripts and re-render; verify `SourceScriptDigest` and bilingual labels; never hand-edit PNGs; see [`scripts/README_EN.md`](scripts/README_EN.md) |
| **Course home, labs & PDF math** | `scripts/course_home{,_en}/`, `assets/readme/lab/`, `scripts/labs/`, `scripts/site_assets/`, `scripts/i18n/{zh,en}.json`, `scripts/inline_layout.js`, `scripts/pdf_math.js`, `scripts/vendor/mathjax-3.2.2/` | Exports `assets/readme/course-intro{,-en}.html` & cover SVGs; 6 interactive browser acoustic labs (plus 3 standalone demo WAVs); site frontend assets & bilingual i18n bundles (245 leaf keys each); PDF math layout script & offline MathJax 3.2.2 + SRE 4.0.6 | Run `export_portable.py` after landing-page edits; bundle topic labs via `scripts/labs/build_labs.py` and verify with `--check`; run `frontend_check.py --ci --require-all` after frontend/`i18n` edits; preserve verbatim bytes and Apache-2.0 licenses in `mathjax-3.2.2/` |
| **Builders & gates** | `scripts/build_{site,pdf}{,_en}.py`, `build_site_data.py`, `serve_site.py`, `make_real_audio_clinic.py`, `publication_dependencies_en.py`, `quality_check{,_en}.py`, `frontend_check.py`, `style_lint.py`, `run_portable_ci.py`, `heading_aliases.py`, `chapter_identity.py` | Build bilingual static sites & interactive data bundles, serve local HTTP `206` previews, build/verify the real-audio clinic, build tagged A4 PDFs, enforce bilingual/frontend gates, style linting, portable CI & anchor aliases | Shared builder changes invalidate both site and PDF input digests; see [`scripts/README_EN.md`](scripts/README_EN.md) |
| **Compiled sites & PDFs** | `site/**`, `site_en/**`, `site{,_en}/assets/`, `dist/combined*.html`, `dist/microphone-array-tutorial*.pdf` | 36 HTMLs per language (21 chapters + 8 legacy routes + 7 research pages), interactive bundles (`audio_index.json` 34 manifests / 340 tracks, `glossary_{zh,en}.json` 79 symbols + 173 terms, `search_index_{zh,en}.json` 3,039 entries & `i18n_{zh,en}.js`), staged audio & bilingual A4 PDFs | Derived build outputs—never edit directly; both PDFs must remain strictly `< 50 MiB` (ZH `34.82 MiB / 1,667 pages`, EN `35.29 MiB / 1,888 pages`) |
| **Repository guides** | `README*.md`, `AGENTS*.md`, `scripts/README*.md`, `codes/chapters/README*.md`, `COVERAGE*.md`, `THIRD_PARTY*.md`, `upstream/README*.md` | Entrypoints, collaboration rules, coverage matrix, third-party licenses & toolchain guides | Keep shared counts, chapter titles, and cross-document links synchronized |

> **Chapter Numbering & Legacy PDF Topic IDs**: Quick-Start (`00a_quickstart.md`) follows the Overview; Chapter 0 (`00_math-foundations.md`) uses `E00` and `(0-k)`; Chapters 12–15 are Frontier Topics I–IV (`E12`–`E15`); Chapters 16–18 are Appendices A/B/C (`E16`–`E17`, `(18-k)`). To preserve `ch-0` (Overview) and published PDF named destinations, `scripts/chapter_identity.py` and `chapter_numbering.json` bind stable internal PDF topic IDs (`ch-18` Ch 0 Math, `ch-19` Quick-Start, `ch-20` Appendix C, `ch-14`–`ch-17` Ch 12–15, `ch-12`/`ch-13` Appendices A/B) alongside 8 legacy HTML routes and fragment aliases.

### 1.3 High-Frequency Build & Verification Commands

Run from the repository root using `.venv`:

```bash
# 1. Run Chapter 0 math exercises and pedagogical unit tests
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --en
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v

# 2. Read-only checks on real audio, room archive, clinic, lab bundles, and portable course-home exports
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py --check

# 3. Re-render figures when plotting scripts change (first 126 EN figs + native bilingual pedagogy Figs 127–180; all 14 scripts listed in scripts/README_EN.md)
.venv/bin/python scripts/make_figures.py
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --lang both

# 4. Build bilingual static sites and tagged A4 PDFs (pin --build-date YYYY-MM-DD for releases)
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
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

## 6. Academic Prose Style, Three-Tier Routing, and Global Notation

### 6.1 Plain, Calm Textbook Prose

Use calm, direct academic prose across chapters, `README`s, and captions (referring to "this book" or "this tutorial," never "this report"), with leading-zero decimals (`0.5`, never `.5`). Apply a three-step edit pass—**deletion** (cut throat-clearing warmups), **referent check** (replace ambiguous "this/it" with exact signals or matrices), and **concretization** (replace vague metaphors or slang with observable conditions and actions).

Eliminate repetitive boilerplate disclaimers and alarmist prohibitions (at most one calm `> **Scope & Reproduction Note**` box per chapter), speedrun jumps ("obviously," "it follows immediately"), mega-paragraphs and nested parentheticals, survey name-dropping walls (convert $\ge 4$-paper prose dumps into comparison tables), and awkward translation calques.

### 6.2 Three-Tier Information Routing

| Tier | Location | Must Contain | Must Exclude |
|---|---|---|---|
| **Layer 1: Textbook Chapters** | `chapters/*.md`, `chapters_en/*.md` | Physical intuition, assumptions, zero-gap derivations, worked examples, figure walkthroughs, physical failure boundaries & selection criteria; at most 1 calm scope box per chapter | Raw 40-char Git SHAs, `#sec-u-` hashes, raw Python list matrices, internal research tags, `PCG64`/`STATE.npz`/`test_codes_`, extreme `float64` exponent tests & stacked disclaimers |
| **Layer 2: Research Manuals** | `codes/chapters/ch00/research{,_en}/*.md` | Third-party file/line pointers, tensor axis differences, upstream bug analyses, real recording slice specs & full CLI commands | Never leak back into Layer 1 textbook prose |
| **Layer 3: Machine Contracts & Tests** | `MANIFEST.json`, `SOURCES.lock.json`, `reports/*.json`, `tests/` | SHA-256 digests, integer PCM sums, `source_selection_mismatch`, exact member counts, overflow & edge-case unit tests | Never leak into textbook prose or figure bitmaps |

### 6.3 Global Mathematical Notation Canon (`N1–N7`)

- **N1 (Mic indexing)**: Default **1-based** ($m=1,\dots,M$) book-wide; **0-based** ($m=0,\dots,M-1$) permitted only where explicitly stated for geometric series, DFT, UCA, and Ch 3 coordinates/lattices/coarrays.
- **N2 (Noise & covariances)**: Continuous signals $x(t)$, discrete sequences $x[n]$, $R[l]$; additive noise always $v_m[n]$ (never `n_m[n]`); separate sensor floor $\mathbf{R}_{vv}$ from total interference+noise $\mathbf{R}_{nn}$ (finite-snapshot estimate $\hat{\mathbf{R}}_{xx}$), strictly distinct from scalar cross-correlation $R_{x_1x_2}(\tau)$.
- **N3 (Matrix products)**: `\odot` globally denotes **Hadamard elementwise product**; `\diamond` globally denotes **column-wise Khatri–Rao product**.
- **N4 (Residual noise PSD)**: Uniformly $\hat{\lambda}_d$.
- **N5 (STFT indices)**: Always $[k,\ell]$ or $(k,\ell)$ in math (never overloading sample index $n$); code tensor shapes documented in Appendix A `§16.1`.
- **N6 (Diagonal loading)**: Absolute loading $\varepsilon$; relative loading $\alpha_{\mathrm{dl}}$.
- **N7 (Frequency & TeX)**: Continuous frequency $f$ ($\mathrm{Hz}$), analog angular frequency $\omega=2\pi f$ ($\mathrm{rad/s}$), digital angular frequency $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$). Upright `\mathrm{j}`, real transpose `^\top`, Hermitian `^H`, expectation `\mathbb{E}[\cdot]`, column vectors `\vec a`, matrices `\mathbf R`, upright text subscripts `\mathrm{...}` (never `\rm`). Use `$` / `$$` exclusively (never `\( \)` / `\[ \]`, never backtick-wrapped math), with monotonic chapter `\tag{c-k}` starting at `1`.

## 7. Verification Matrix and Release Gates

| Change Type | Mandatory Verification | Pass Criteria |
|---|---|---|
| Prose, terms & links | Re-read context; run `style_lint.py --strict --layer1-audit` (ZH + EN) & `language_bars.py --check` | Zero hard-gate failures, dead links, or placeholders; ZH↔EN bar/heading/`\tag` parity |
| Equations & hand calcs | Recompute independently; check units, signs, limits & unit tests | Reproducible steps, N1–N7 compliance & agreement with `core/` code |
| Plotting scripts | Re-render affected ZH/EN PNGs; inspect at final print/web width | Deterministic output, clean labels, bilingual figure purity & `SourceScriptDigest` pass |
| Sites & monograph PDFs | Rebuild `site/`, `site_en/` & both PDFs; run `frontend_check.py --ci --require-all`, `quality_check.py` & `quality_check_en.py` | Zero exit code, symmetric site data bundles, both PDFs `< 50 MiB` at `0.7500` print scale (`< 0.74` abort), verified bookmarks, formulas, tables & pagination |
| Build scripts & deps | Run affected builders + `unittest discover` / `run_portable_ci.py` | Zero unintended diffs or dependency drift; independent numerical test expectations |

Current full-build baselines pinned explicitly in `scripts/quality_check.py`: **180 numbered PNGs** + **1 Appendix B room plot**, **36 static HTML pages per edition** (21 current chapters + 8 legacy routes + 7 research pages), and **21 chapter-level, 178 section-level, and 861 subsection-level bookmarks (1,060 outline items total)** in each PDF. Bilingual site interactive bundles maintain symmetric counts: **245** leaf keys each in `i18n/{zh,en}.json`, **34 manifests / 340 tracks** in `audio_index.json`, **79 symbols + 173 terms** each in `glossary_{zh,en}.json`, and **3,039** entries (6 entity types / 7 UI filter tabs) each in `search_index_{zh,en}.json`. Both PDFs target a nominal print scale of **`0.7500`** (`< 0.74` aborts the build; measured ~`0.7467` ZH and `0.7500` EN), with published sizes and semantic formula counts of `34.82 MiB / 1,667 pages` (`43,040` formulas) for Chinese and `35.29 MiB / 1,888 pages` (`41,940` formulas) for English. Gates never derive expected values from the artifacts under test; PDF bookmarks must resolve via HTML heading-`id` named destinations with verified page/viewport coordinates, alongside sparse-page, body-scale, and `Formula` `ActualText` checks.

Numerical unit tests must derive expectations from hand math, analytic bounds, or independent implementations—never from the function under test. Real-valued APIs must reject complex inputs before casting and cover overflow scaling, Hermitian PSD vs. loaded PD checks, zero energy, rank deficiency, all-dropout sequences, and boundary angles.

## 8. Engineering Discipline, Licensing, and Asset Contracts

### 8.1 Dual Licensing and Upstream Supply-Chain Rules

- **Dual license**: Original code, scripts, and tests are under the **MIT License** ([`LICENSE`](LICENSE)); original textbook prose, research manuals, and figures are under **CC BY-NC-SA 4.0** ([`LICENSE-DOCS`](LICENSE-DOCS)). Third-party adaptations (`NumpyOnlineWPE011`, vendored `mathjax-3.2.2/`), public datasets (DEMAND CC BY-SA 3.0, LOCATA ODC-By 1.0, plus the Real-Audio Listening Clinic datasets under `assets/real_audio_clinic/`: AISHELL-3 Apache-2.0, LibriSpeech CC BY 4.0, OpenSLR SLR28 Apache-2.0, and SADIE II Apache-2.0), and Git-ignored `_downloads/` checkouts are **never relicensed** and retain their upstream terms.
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
- **Frontend & zero-external-link gates**: After modifying `scripts/i18n/*.json`, `scripts/site_assets/*`, `scripts/build_site_data.py`, `scripts/serve_site.py`, or any of the 6 browser labs, run `frontend_check.py --ci --require-all`, `scripts/labs/build_labs.py --check`, and `node assets/readme/lab/export-lab.mjs --check` to enforce JS syntax, bilingual key parity, and offline zero-external-link compliance.
- **English figure translations & PDF size budget**: Any edit to `scripts/figure_en_translations.json` invalidates `TranslationTableSHA256` across the first 126 EN PNGs (Figs 1–126)—re-run full `make_figures_en.py` (Figs 127–180 are rendered natively in both languages by `make_pedagogy_figures.py --lang both` without that translation table) and keep 256-color quantization on concept and pedagogy figures so both PDFs stay `< 50 MiB`.
- **Atomic structural sync & sandbox boundary**: When changing chapter, heading, or research-page counts, update `chapter_numbering.json`, `heading_aliases.py`, `chapter_anchors.py`, `build_{site,pdf}{,_en}.py`, `build_site_data.py`, `scripts/i18n/{zh,en}.json`, `publication_dependencies_en.py`, `quality_check{,_en}.py`, `AGENTS*.md`, `README*.md`, `.github/workflows/pages.yml`, tests, and `language_bars.py` atomically. Sandboxed agents without host Chrome can finish prose, figures, sites, `build_pdf*.py --html-only`, and `run_portable_ci.py --simulate-portable`, leaving only final Chrome PDF printing and sparse-page inspection to a host shell.

## 9. Completion Handoff Format

Structure completion reports concisely in order (omitting inapplicable sections):

1. **Executive Summary**: 2–3 sentences covering what was completed and any open items;
2. **Key Changes by Theme**: Modified targets, rationale, and impact;
3. **File List**: Clickable paths to authoritative sources and regenerated outputs;
4. **Verification Results**: Exact commands run and pass/fail/not-run outcomes (never a bare "tested");
5. **Unverified Items & Risks**: Missing host tools/conditions and exact follow-up commands;
6. **Primary Sources**: Included only when external papers or standards were consulted.
