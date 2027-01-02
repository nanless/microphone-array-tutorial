#!/usr/bin/env python3
"""Build the English static course site (`site_en/`) from `chapters_en/` and `research_en/`.

Usage (from repository root):
    .venv/bin/python scripts/build_site_en.py

Outputs 36 HTML pages in `site_en/` (`index.html`, 20 chapters/appendices, 8 legacy aliases,
and 7 research pages in `site_en/research/`). Audio links reference `../site/<audio_dir>/*.wav`
so the 283 WAV files are never duplicated in Git, while figures reference `../figures_en/*.png`.
"""
from __future__ import annotations

from collections import Counter
import hashlib
from html import escape, unescape
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import build_site
from scripts.build_markdown_helpers import (
    map_table_cell_text,
    render_markdown,
    validate_url_schemes,
)
from scripts.chapter_identity import LEGACY_HTML_ROUTES, canonical_source, inject_exercise_aliases
from scripts.heading_aliases import has_historical_sequential_aliases, site_heading_aliases

SRC_EN = ROOT / "chapters_en"
SRC_ZH = ROOT / "chapters"
RESEARCH_EN = ROOT / "codes" / "chapters" / "ch00" / "research_en"
RESEARCH_ZH = ROOT / "codes" / "chapters" / "ch00" / "research"
FIGURES_EN = ROOT / "figures_en"
OUT_EN = ROOT / "site_en"
COURSE_HOME_EN_ROOT = ROOT / "scripts" / "course_home_en"
COURSE_HOME_FILES = ("index.html",)
HOME_FNAME = "00_overview.md"

CHAPTERS_EN = [
    ("00a_quickstart.md", "Quick-Start · 15-Minute Hands-On Lab"),
    ("00_math-foundations.md", "Chapter 0 · Mathematical & Signal Analysis Foundations"),
    ("01_problem-definition.md", "Chapter 1 · Problem Formulation & Binaural Cues"),
    ("02_basics-signal-model.md", "Chapter 2 · Acoustic Propagation & Array Signal Model"),
    ("03_array-geometry.md", "Chapter 3 · Microphone Array Geometry"),
    ("04_doa-estimation.md", "Chapter 4 · Sound Source Localization (DOA)"),
    ("05_beamforming.md", "Chapter 5 · Beamforming"),
    ("06_aec.md", "Chapter 6 · Acoustic Echo Cancellation (AEC)"),
    ("07_wpe-dereverberation.md", "Chapter 7 · Dereverberation (WPE)"),
    ("08_speech-separation.md", "Chapter 8 · Multichannel Speech Separation"),
    ("09_source-tracking.md", "Chapter 9 · Sound Source Tracking"),
    ("10_engineering-practice.md", "Chapter 10 · Real-Time Systems, Evaluation & Deployment"),
    ("11_selection-guide.md", "Chapter 11 · System Synthesis & Selection Guide"),
    ("12_acoustic-imaging.md", "Chapter 12 · Acoustic Imaging & Noise Diagnostics"),
    ("13_distributed-enhancement.md", "Chapter 13 · Distributed Wireless Microphone Arrays"),
    ("14_spatial-wearable-arrays.md", "Chapter 14 · Spatial Sound Fields & Wearable Arrays"),
    ("15_target-extraction-diarization.md", "Chapter 15 · Conditioned Target Extraction & Diarization"),
    ("16_appendix-symbols-math.md", "Chapter 16 · Appendix A: Symbols, Glossary & Math Lookup"),
    ("17_appendix-guide.md", "Chapter 17 · Appendix B: Literature Map, Triage & Exercises"),
    ("18_appendix-advanced-math.md", "Chapter 18 · Appendix C: Advanced Math Toolbox"),
]

RESEARCH_EN_PAGES = [
    ("README.md", "Upstream Source Manuals"),
    ("01_spatial_and_tracking.md", "Spatial Processing & Tracking Sources"),
    ("02_aec_wpe_separation.md", "AEC, WPE & Separation Sources"),
    ("03_industrial_deployment.md", "Industrial Audio Deployment Manual"),
    ("04_source_reproduction.md", "Upstream Acquisition & Reproduction"),
    ("05_exercises_and_audio.md", "Chapter Code Exercises & Audio Suites"),
    ("06_frontier_and_verification.md", "Ch. 0 Verification & Ch. 12–15 Frontier Sources"),
]

LABEL_BY_FNAME_EN = {fname: label for fname, label in CHAPTERS_EN}
LABEL_BY_FNAME_EN[HOME_FNAME] = "🏠 Course Overview (Home)"

CSS_EN = build_site.CSS.replace(
    'font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif',
    'font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif',
)

PAGE_EN = """<!DOCTYPE html><html lang="en" data-lang="en" data-page-id="" data-asset-prefix="assets/"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2032%2032'%3E%3Crect%20width='32'%20height='32'%20rx='7'%20fill='%231F5A92'/%3E%3Cpath%20d='M5%2015c3-6%206-6%209%200s6%206%209%200%204-3%204-3'%20fill='none'%20stroke='%23FAF8F3'%20stroke-width='2.6'%20stroke-linecap='round'/%3E%3Ccircle%20cx='7'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='13'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='19'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='25'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3C/svg%3E">
<title>{title} · Microphone Array Signal Processing</title>
<meta name="source-digest" content="{source_digest}"><style>{css}</style>
<link rel="stylesheet" href="assets/style.css">
<script>
{inline_layout_script}
window.MathJax = {{loader: {{load: ['[tex]/boldsymbol']}}, tex: {{inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$']], packages: {{'[+]': ['boldsymbol']}}}}, svg: {{fontCache: 'local'}}, startup: {{pageReady: () => MathJax.startup.defaultPageReady().then(() => document.fonts.ready).then(() => ArrayTutorialLayout.apply())}}}};
</script>
<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>
</head><body id="top" data-lang="en" data-page-id="" data-asset-prefix="assets/"><a class="skip-link" tabindex="0" href="#main-content">Skip to main content</a>
<header class="topbar"><span><a href="{home_href}">🏠 Home</a> &nbsp;/&nbsp; {crumb}</span><div class="topbar-tools"><button type="button" class="masp-tool-btn" data-masp-search-open="1" aria-label="Search"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg><span>Search</span><kbd>⌘K</kbd></button><div class="masp-track-group" role="group" aria-label="Track"><button type="button" class="masp-track-btn" data-track-mode="core" aria-pressed="false">Core</button><button type="button" class="masp-track-btn" data-track-mode="standard" aria-pressed="false">Standard</button><button type="button" class="masp-track-btn is-active" data-track-mode="full" aria-pressed="true">Full</button></div><button type="button" class="masp-tool-btn" data-masp-conv-toggle="1" aria-label="Conventions"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 2L14 13H2L8 2z"/><path d="M8 6.5v3M8 11.2h.01"/></svg><span>Conventions</span><kbd>Alt+C</kbd></button><a class="lang-switch" tabindex="0" href="{zh_url}" data-lang-peer="{zh_peer}" lang="zh-CN" hreflang="zh-CN">中文</a></div></header>
<div class="wrap"><nav class="side" aria-label="Course contents">{sidebar}</nav>
<main class="main" id="main-content" tabindex="-1">
<details class="toc-mobile"><summary>On this page</summary><nav aria-label="On this page">{toc}</nav></details>
{body}{pn}
<footer class="foot"><a href="index.html">Home</a> · <a href="index.html#course-labs">7 Interactive Labs</a> · <a href="../dist/microphone-array-tutorial-en.pdf">Monograph PDF</a> · <a href="research/index.html">Source Research</a> · <a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub</a> · <a href="https://github.com/nanless/microphone-array-tutorial/blob/main/LICENSE" target="_blank" rel="noopener">License</a></footer>
</main><!--MASP_TOC_RAIL--></div><a class="topbtn" href="#top" title="Back to top" aria-label="Back to top">↑</a>
<script>{site_navigation_script}</script>
<script defer src="assets/i18n_en.js"></script>
<script defer src="assets/app.js"></script>
<script defer src="assets/search.js"></script>
<script defer src="assets/glossary.js"></script>
<script defer src="assets/audio_compare.js"></script>
</body></html>
"""


def source_outputs_en() -> dict[Path, str]:
    outputs = {(SRC_EN / HOME_FNAME).resolve(): "index.html"}
    for fname, _ in CHAPTERS_EN:
        outputs[(SRC_EN / fname).resolve()] = fname.replace(".md", ".html")
    for old, current in LEGACY_HTML_ROUTES.items():
        outputs[(SRC_EN / old.replace(".html", ".md")).resolve()] = old
    for fname, _ in RESEARCH_EN_PAGES:
        html_name = "index.html" if fname == "README.md" else fname.replace(".md", ".html")
        outputs[(RESEARCH_EN / fname).resolve()] = f"research/{html_name}"
    return outputs


def all_site_outputs_en() -> dict[Path, str]:
    return {**source_outputs_en(), **build_site.companion_outputs_en()}


def expected_html_set_en() -> set[str]:
    result = {"index.html"}
    result.update(fname.replace(".md", ".html") for fname, _ in CHAPTERS_EN)
    result.update(LEGACY_HTML_ROUTES.keys())
    for fname, _ in RESEARCH_EN_PAGES:
        html_name = "index.html" if fname == "README.md" else fname.replace(".md", ".html")
        result.add(f"research/{html_name}")
    result.update(build_site.companion_outputs_en().values())
    return result


def source_digest_en() -> str:
    from scripts import publication_dependencies_en as dependencies

    paths = dependencies.site_sources(
        ROOT, SRC_EN, RESEARCH_EN, [name for name, _ in RESEARCH_EN_PAGES])
    paths += [src for src, *_ in build_site.COMPANION_PAGES_EN if src.is_file()]
    paths += [src for src, *_ in build_site.COMPANION_PAGES_ZH if src.is_file()]
    paths += sorted(p for p in build_site.MICRO_TOYS_ROOT.glob("*.py") if p.is_file())
    if build_site.MICRO_TOYS_REAL_SAMPLES_ROOT.is_dir():
        paths += sorted(p for p in build_site.MICRO_TOYS_REAL_SAMPLES_ROOT.rglob("*") if p.is_file())
    if build_site.LAB_REAL_AUDIO_ROOT.is_dir():
        paths += sorted(p for p in build_site.LAB_REAL_AUDIO_ROOT.rglob("*") if p.is_file())
    if build_site.CLINIC_V3_AUDIO_ROOT.is_dir():
        paths += sorted(p for p in build_site.CLINIC_V3_AUDIO_ROOT.rglob("*") if p.is_file())
    paths += [
        p for p in (
            ROOT / "scripts" / "make_v2_intuition_figures.py",
            *sorted((ROOT / "scripts").glob("v2_intuition_figures_part*.py")),
            ROOT / "scripts" / "redraw_room_results.py",
        )
        if p.is_file()
    ]
    return dependencies.source_digest(ROOT, paths)


def paired_zh_heading_aliases(source_path: Path) -> list[list[str]]:
    """Return per-heading-index Chinese primary IDs and slugs so all `#sec-u-*` & `#slug` links work."""
    resolved = source_path.resolve()
    if resolved in build_site.companion_outputs_en():
        return []
    is_research = resolved.parent == RESEARCH_EN.resolve()
    zh_path = (RESEARCH_ZH if is_research else SRC_ZH) / source_path.name
    if not zh_path.is_file():
        return []
    zh_md = zh_path.read_text(encoding="utf-8")
    zh_records = build_site.heading_records(build_site.parse_headings(zh_md))
    zh_slugs: Counter[str] = Counter()
    aliases_per_idx: list[list[str]] = []
    for _lvl, zh_text, zh_primary, _zh_legacy in zh_records:
        ids = [zh_primary]
        if is_research:
            slug = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", zh_text.lower()))
            zh_slugs[slug] += 1
            if zh_slugs[slug] > 1:
                slug += f"-{zh_slugs[slug] - 1}"
            if slug and slug not in ids:
                ids.append(slug)
        aliases_per_idx.append(ids)
    return aliases_per_idx


def rewrite_images_en(html: str, source_path: Path, current: str) -> str:
    def replace(match):
        parsed, target = build_site.local_link_target(unescape(match.group(3)), source_path)
        if target == (build_site.ROOM_AUDIO_ROOT / "ROOM_RESULTS.png").resolve():
            output = "../site/room_audio/ROOM_RESULTS.png"
        elif (
            target is not None
            and target.parent in {(FIGURES_EN).resolve(), (ROOT / "figures").resolve()}
            and target.suffix.lower() == ".png"
        ):
            en_name = "fig_room_results_en.png" if target.name == "fig_room_results_zh.png" else target.name
            output = "../figures_en/" + en_name
        elif (
            target is not None
            and build_site.CLINIC_AUDIO_ROOT.is_dir()
            and target.is_relative_to(build_site.CLINIC_AUDIO_ROOT.resolve())
            and target.is_file()
        ):
            rel_clinic = target.relative_to(build_site.CLINIC_AUDIO_ROOT.resolve()).as_posix()
            output = "../assets/real_audio_clinic/" + rel_clinic
        elif target is not None and build_site.is_allowed_clinic_v3_asset(target):
            rel_clinic_v3 = target.relative_to(build_site.CLINIC_V3_AUDIO_ROOT.resolve()).as_posix()
            output = "../assets/real_audio_clinic_v3/" + rel_clinic_v3
        else:
            return match.group(0)
        relative = os.path.relpath(output, Path(current).parent).replace(os.sep, "/")
        value = urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        return match.group(1) + match.group(2) + escape(value, quote=True) + match.group(2)

    return re.sub(r'(<img\b[^>]*?\s+src\s*=\s*)(["\x27])(.*?)\2', replace, html, flags=re.S)


AUDIO_DIR_MAP = [
    (build_site.REAL_AUDIO_ROOT, build_site.REAL_AUDIO_FILES, "real_audio"),
    (build_site.ROOM_AUDIO_ROOT, None, "room_audio"),
    (build_site.TRACKING_AUDIO_ROOT, set(build_site.TRACKING_AUDIO_WAVS) | {"MANIFEST.json"}, "tracking_audio"),
    (build_site.MOVING_AUDIO_ROOT, set(build_site.MOVING_AUDIO_WAVS) | {"MANIFEST.json"}, "moving_audio"),
    (build_site.GSS_AUDIO_ROOT, set(build_site.GSS_AUDIO_WAVS) | {"MANIFEST.json", "STATE.npz"}, "gss_audio"),
    (build_site.BINAURAL_AUDIO_ROOT, build_site.BINAURAL_AUDIO_WAVS | {"MANIFEST.json"}, "binaural_audio"),
    (build_site.SPECTRAL_AUDIO_ROOT, build_site.SPECTRAL_AUDIO_WAVS | {"MANIFEST.json"}, "spectral_audio"),
    (build_site.STFT_AUDIO_ROOT, build_site.STFT_AUDIO_WAVS | {"MANIFEST.json"}, "stft_audio"),
    (build_site.SWEEP_AUDIO_ROOT, build_site.SWEEP_AUDIO_WAVS | {"MANIFEST.json"}, "sweep_audio"),
    (build_site.BASELINE_AUDIO_ROOT, build_site.BASELINE_AUDIO_WAVS | {"MANIFEST.json"}, "baseline_audio"),
    (build_site.REFLECTION_AUDIO_ROOT, build_site.REFLECTION_AUDIO_WAVS | {"MANIFEST.json"}, "reflection_audio"),
    (build_site.BINAURAL_BEAMFORMING_ROOT, build_site.BINAURAL_BEAMFORMING_WAVS | {"MANIFEST.json"}, "binaural_beamforming_audio"),
    (build_site.PHASE_AUDIO_ROOT, build_site.PHASE_AUDIO_WAVS | {"MANIFEST.json"}, "phase_audio"),
    (build_site.GEOMETRY_AUDIO_ROOT, set(build_site.GEOMETRY_AUDIO_WAVS) | {"MANIFEST.json"}, "geometry_audio"),
    (build_site.DERIVATIVE_AUDIO_ROOT, set(build_site.DERIVATIVE_AUDIO_WAVS) | {"MANIFEST.json"}, "derivative_audio"),
    (build_site.APA_AUDIO_ROOT, build_site.APA_AUDIO_WAVS | {"MANIFEST.json"}, "apa_audio"),
    (build_site.REFERENCE_AUDIO_ROOT, build_site.REFERENCE_AUDIO_WAVS | {"MANIFEST.json"}, "reference_audio"),
    (build_site.DELAY_AUDIO_ROOT, build_site.DELAY_AUDIO_WAVS | {"MANIFEST.json"}, "delay_audio"),
    (build_site.CSS_AUDIO_ROOT, build_site.CSS_AUDIO_WAVS | {"MANIFEST.json"}, "css_audio"),
    (build_site.MINT_AUDIO_ROOT, set(build_site.MINT_AUDIO_WAVS) | {"MANIFEST.json"}, "mint_audio"),
    (build_site.SCENARIO_AUDIO_ROOT, build_site.SCENARIO_AUDIO_WAVS | {"MANIFEST.json"}, "scenario_audio"),
    (build_site.RESPONSE_AUDIO_ROOT, build_site.RESPONSE_AUDIO_WAVS | {"MANIFEST.json"}, "response_audio"),
    (build_site.DISTRIBUTED_AUDIO_ROOT, build_site.DISTRIBUTED_AUDIO_WAVS | {"MANIFEST.json"}, "distributed_audio"),
    (build_site.WEARABLE_AUDIO_ROOT, build_site.WEARABLE_AUDIO_WAVS | {"MANIFEST.json"}, "wearable_audio"),
    (build_site.TSE_AUDIO_ROOT, build_site.TSE_AUDIO_WAVS | {"MANIFEST.json"}, "tse_audio"),
    (build_site.IMAGING_AUDIO_ROOT, build_site.IMAGING_AUDIO_WAVS | {"MANIFEST.json"}, "imaging_audio"),
    (build_site.WEIGHTED_AUDIO_ROOT, build_site.WEIGHTED_AUDIO_WAVS | {"MANIFEST.json"}, "weighted_audio"),
    (build_site.NOISE_AUDIO_ROOT, build_site.NOISE_AUDIO_WAVS | {"MANIFEST.json"}, "noise_audio"),
    (build_site.CHANNEL_AUDIO_ROOT, build_site.CHANNEL_AUDIO_WAVS | {"MANIFEST.json"}, "channel_audio"),
    (build_site.MASK_AUDIO_ROOT, build_site.MASK_AUDIO_WAVS | {"MANIFEST.json"}, "mask_audio"),
    (build_site.FOCUS_AUDIO_ROOT, set(build_site.FOCUS_AUDIO_WAVS) | {"MANIFEST.json"}, "focus_audio"),
]


def rewrite_site_links_en(html: str, source_path: Path) -> str:
    outputs = all_site_outputs_en()
    zh_companions = build_site.companion_outputs()
    # Map accidental links targeting Chinese chapters/ or research/ to their English equivalents
    zh_to_en = {(SRC_ZH / fname).resolve(): outputs[(SRC_EN / fname).resolve()]
                for fname in [HOME_FNAME, *(f for f, _ in CHAPTERS_EN)]}
    for old, _cur in LEGACY_HTML_ROUTES.items():
        zh_to_en[(SRC_ZH / old.replace(".html", ".md")).resolve()] = old
    for fname, _ in RESEARCH_EN_PAGES:
        zh_to_en[(RESEARCH_ZH / fname).resolve()] = outputs[(RESEARCH_EN / fname).resolve()]

    current = outputs.get(Path(source_path).resolve(), "index.html")
    main_audio = build_site.main_audio_sources()

    def transform(href: str) -> str:
        parsed, target = build_site.local_link_target(href, source_path)
        if target is None:
            return href
        if target.parent == SRC_EN.resolve():
            canon_target = (SRC_EN / canonical_source(target.name)).resolve()
            if canon_target in outputs:
                relative = os.path.relpath(outputs[canon_target], Path(current).parent).replace(os.sep, "/")
                return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        lab = build_site.published_lab_url(parsed, target, page=current, english=True)
        if lab is not None:
            return lab
        if target in outputs:
            relative = os.path.relpath(outputs[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target in zh_companions:
            relative = os.path.relpath("../site/" + zh_companions[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target in zh_to_en:
            relative = os.path.relpath(zh_to_en[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (
            target.parent == build_site.MICRO_TOYS_ROOT.resolve()
            and target.suffix.lower() == ".py"
            and target.is_file()
        ):
            relative = os.path.relpath("../micro_toys/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if build_site.is_allowed_real_audio_extra_asset(target, build_site.MICRO_TOYS_REAL_SAMPLES_ROOT):
            rel_sample = target.relative_to(build_site.MICRO_TOYS_REAL_SAMPLES_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../micro_toys/real_samples/" + rel_sample, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent in {FIGURES_EN.resolve(), (ROOT / "figures").resolve()} and target.suffix.lower() == ".png":
            en_name = "fig_room_results_en.png" if target.name == "fig_room_results_zh.png" else target.name
            relative = os.path.relpath("../figures_en/" + en_name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target in main_audio:
            relative = os.path.relpath("../site/audio/" + main_audio[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        for root_dir, allowed_set, folder_name in AUDIO_DIR_MAP:
            if target.parent == root_dir.resolve() and (allowed_set is None or target.name in allowed_set):
                relative = os.path.relpath(f"../site/{folder_name}/{target.name}", Path(current).parent).replace(os.sep, "/")
                return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (
            target.parent == build_site.LOCATA_AUDIO_ROOT.resolve()
            and re.fullmatch(r"[a-z0-9_]+\.wav", target.name)
            and target.is_file()
        ):
            relative = os.path.relpath("../assets/readme/cases/locata/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (
            build_site.CLINIC_AUDIO_ROOT.is_dir()
            and target.is_relative_to(build_site.CLINIC_AUDIO_ROOT.resolve())
            and target.is_file()
        ):
            rel_clinic = target.relative_to(build_site.CLINIC_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/real_audio_clinic/" + rel_clinic, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if build_site.is_allowed_clinic_v3_asset(target):
            rel_clinic_v3 = target.relative_to(build_site.CLINIC_V3_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/real_audio_clinic_v3/" + rel_clinic_v3, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if build_site.is_allowed_real_audio_extra_asset(target, build_site.LAB_REAL_AUDIO_ROOT):
            rel_lab_audio = target.relative_to(build_site.LAB_REAL_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/readme/lab/real_audio/" + rel_lab_audio, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        return build_site.repository_url(parsed, target)

    html = build_site.rewrite_href_targets(html, transform)
    html = rewrite_images_en(html, source_path, current)

    audio_folders = "|".join(["audio"] + [folder for _, _, folder in AUDIO_DIR_MAP])
    audio_re = re.compile(
        rf"^(?:(?:\.\./)+site/(?:{audio_folders})/[a-z0-9_]+\.wav"
        rf"|(?:\.\./)+assets/readme/cases/locata/[a-z0-9_]+\.wav"
        rf"|(?:\.\./)+assets/real_audio_clinic/(?:[a-z0-9_-]+/)*[a-z0-9_.-]+\.wav"
        rf"|(?:\.\./)+assets/real_audio_clinic_v3/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav"
        rf"|(?:\.\./)+assets/readme/lab/real_audio/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav"
        rf"|(?:\.\./)+micro_toys/real_samples/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav)$"
    )
    main_groups = build_site.main_audio_groups()

    def player(match):
        href, label = unescape(match.group(1)), match.group(2)
        parsed = urlsplit(href)
        if parsed.path.endswith("real_audio/demand_nriver_16ch_10s.wav"):
            return match.group(0)
        if parsed.scheme or parsed.query or parsed.fragment or not audio_re.fullmatch(parsed.path):
            return match.group(0)
        safe_href = escape(href, quote=True)
        safe_label = escape(re.sub(r"<[^>]+>", "", unescape(label)), quote=True)
        group = build_site.audio_group_for_path(parsed.path, main_groups)
        return (
            match.group(0)
            + f'<audio class="audio-sample" controls preload="none" '
            f'data-audio-group="{escape(group, quote=True)}" '
            f'aria-label="{safe_label}" src="{safe_href}">Use the WAV link above to download.</audio>'
        )

    html = re.sub(r'<a href="([^"]+)">(.*?)</a>', player, html, flags=re.S)
    return build_site.annotate_audio_containers(html)


def render_en(md_text: str, source_path: Path) -> tuple[str, int]:
    is_research = source_path.resolve().parent == RESEARCH_EN.resolve()
    is_companion = source_path.resolve() in build_site.companion_outputs_en()
    current_rel = all_site_outputs_en().get(source_path.resolve(), "index.html")
    current_depth = len(Path(current_rel).parent.parts) if Path(current_rel).parent != Path(".") else 0
    records = build_site.heading_records(build_site.parse_headings(md_text))
    zh_aliases = paired_zh_heading_aliases(source_path)
    html = render_markdown(md_text)
    if not is_research and not is_companion:
        html = build_site.anchor_numbered_equations(html)
    validate_url_schemes(html)
    counter = [0]
    research_slugs: Counter[str] = Counter()
    used_ids: set[str] = set(re.findall(r'\bid=["\']([^"\']+)["\']', html)) | {
        primary for _l, _t, primary, _leg in records
    }

    def repl(m):
        idx = counter[0]
        counter[0] += 1
        tag, inner = m.group(1), m.group(2)
        _level, text, primary, legacy = records[idx]
        alias_ids: list[str] = []
        if primary != legacy and not has_historical_sequential_aliases(source_path.name):
            alias_ids.append(legacy)
        for old in site_heading_aliases(source_path.name, primary):
            if old != primary:
                alias_ids.append(old)
        if idx < len(zh_aliases):
            zh_primary = zh_aliases[idx][0]
            for old in site_heading_aliases(source_path.name, zh_primary):
                if old != primary:
                    alias_ids.append(old)
            for zh_id in zh_aliases[idx]:
                if zh_id != primary:
                    alias_ids.append(zh_id)
        if is_research:
            slug = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text.lower()))
            research_slugs[slug] += 1
            if research_slugs[slug] > 1:
                slug += f"-{research_slugs[slug] - 1}"
            if slug and slug != primary:
                alias_ids.append(slug)
        elif is_companion:
            for slug in build_site.companion_heading_slugs(text):
                research_slugs[slug] += 1
                cand = slug if research_slugs[slug] == 1 else f"{slug}-{research_slugs[slug] - 1}"
                if cand and cand != primary:
                    alias_ids.append(cand)

        alias_spans = []
        for aid in alias_ids:
            if aid and aid not in used_ids:
                used_ids.add(aid)
                alias_spans.append(f'<span id="{escape(aid, quote=True)}" class="anchor-alias" aria-hidden="true"></span>')
        return f'{"".join(alias_spans)}<{tag} id="{primary}">{inner}</{tag}>'

    html = re.sub(r"<(h[1-5])>(.*?)</\1>", repl, html, flags=re.S)
    if is_companion:
        html = build_site.promote_named_anchors(html, used_ids)
    if not is_companion:
        html = inject_exercise_aliases(html, source_path.name)
    html = re.sub(r'<th(?=[\s>])(?![^>]*\bscope=)([^>]*)>', r'<th scope="col"\1>', html, flags=re.S)
    if source_path.resolve() == (RESEARCH_EN / "02_aec_wpe_separation.md").resolve():
        html = re.sub(
            r'<a id="(bss|neural|tflocoformer|separation-upstream-audit|mffca)"></a>',
            r'<a id="\1" class="separation-topic-anchor"></a>',
            html,
        )
    if source_path.resolve() == (RESEARCH_EN / "04_source_reproduction.md").resolve():
        html = re.sub(
            r'<a id="(distributed-reproduction|historical-source-bindings)"></a>',
            r'<a id="\1" class="source-reproduction-anchor"></a>',
            html,
        )
    html = build_site.wrap_scrollable_tables(html, english=True)
    html = rewrite_site_links_en(html, source_path)

    def nav_text(m):
        href, text = m.group(1), m.group(2).strip()
        base = href.split("#")[0].split("/")[-1]
        if base == "index.html" and text == HOME_FNAME:
            return f'<a href="{href}">🏠 Course Overview</a>'
        for fname, label in LABEL_BY_FNAME_EN.items():
            if base == fname.replace(".md", ".html") and text == fname:
                return f'<a href="{href}">{label}</a>'
        return m.group(0)

    html = re.sub(r'<code>(<a href="[^"]+">[^<>]+</a>)</code>', r"\1", html)
    html = re.sub(r'<a href="([^"]+)">(?:<code>)?([^<>]*\.md)(?:</code>)?</a>', nav_text, html)
    html = re.sub(
        r'<img ([^>]*?)src="([^"]+)"',
        r'''<img \1src="\2" onerror="this.alt+=' (figure missing)'"''',
        html,
    )

    def bare_link(m):
        pre, fname = m.group(1), m.group(2)
        prefix = "../" * current_depth
        if fname == HOME_FNAME:
            return f'{pre}<a href="{prefix}index.html">{fname}</a>'
        if fname in LABEL_BY_FNAME_EN:
            return f'{pre}<a href="{prefix}{fname.replace(".md", ".html")}">{fname}</a>'
        return m.group(0)

    html = map_table_cell_text(
        html, lambda text: re.sub(r'(^|[\s>(])((?:0\d|1\d)[a-z]?_[^<\s)"]+\.md)', bare_link, text)
    )
    html = build_site.link_numbered_figures(html, "View full-size figure")
    if not is_research and not is_companion:
        html = build_site.tag_track_tiers(html)
    return html, counter[0]


def sidebar_en(current: str | None, heads) -> str:
    parts = []
    if current is None:
        parts.append('<div class="chap cur" aria-current="page">🏠 Course Overview (Home)</div>')
        lst, _ = build_site.sub_list("index.html", heads)
        parts.append(lst)
    else:
        parts.append('<div class="chap"><a href="index.html">🏠 Course Overview (Home)</a></div>')
    for fname, label in CHAPTERS_EN:
        html_name = fname.replace(".md", ".html")
        if fname == current:
            parts.append(f'<div class="chap cur" aria-current="page">{label}</div>')
            lst, _ = build_site.sub_list(html_name, heads, include_level1=True)
            parts.append(lst)
        else:
            parts.append(f'<div class="chap"><a href="{html_name}">{label}</a></div>')
    parts.append('<div class="chap"><a href="solutions/index.html">Standalone Solutions &amp; Cheatsheet</a></div>')
    parts.append('<div class="chap"><a href="deep-dives/index.html">Advanced Deep Dives &amp; Math Toolbox</a></div>')
    parts.append('<div class="chap"><a href="ecosystem/frontiers.html">Living Ecosystem Yearbook</a></div>')
    parts.append('<div class="chap"><a href="micro_toys/index.html">Pure-NumPy Micro-Toys</a></div>')
    parts.append('<div class="chap"><a href="research/index.html">Upstream Source Manuals</a></div>')
    parts.append('<div class="chap"><a href="../dist/microphone-array-tutorial-en.pdf">Monograph PDF</a></div>')
    parts.append('<div class="chap"><a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub</a></div>')
    return "\n".join(parts)


def research_sidebar_en(current: str, heads) -> str:
    parts = ['<div class="chap"><a href="../index.html">🏠 Course Overview (Home)</a></div>']
    for fname, label in RESEARCH_EN_PAGES:
        html_name = "index.html" if fname == "README.md" else fname.replace(".md", ".html")
        if fname == current:
            parts.append(f'<div class="chap cur" aria-current="page">{label}</div>')
            parts.append(build_site.sub_list(html_name, heads)[0])
        else:
            parts.append(f'<div class="chap"><a href="{html_name}">{label}</a></div>')
    parts.append('<div class="chap"><a href="../solutions/index.html">Standalone Solutions &amp; Cheatsheet</a></div>')
    parts.append('<div class="chap"><a href="../deep-dives/index.html">Advanced Deep Dives &amp; Math Toolbox</a></div>')
    parts.append('<div class="chap"><a href="../ecosystem/frontiers.html">Living Ecosystem Yearbook</a></div>')
    parts.append('<div class="chap"><a href="../micro_toys/index.html">Pure-NumPy Micro-Toys</a></div>')
    for fname, label in CHAPTERS_EN:
        parts.append(f'<div class="chap"><a href="../{fname.replace(".md", ".html")}">{label}</a></div>')
    parts.append('<div class="chap"><a href="../../dist/microphone-array-tutorial-en.pdf">Monograph PDF</a></div>')
    parts.append('<div class="chap"><a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub</a></div>')
    return "\n".join(parts)


def with_course_landing_en(page: str) -> str:
    from scripts.course_home_en import export_portable as course_home_en_export

    template, css, script, course_home_i18n = course_home_en_export.load_sources()
    i18n_tag = course_home_en_export.serialize_i18n_tag(course_home_i18n)
    if "</header>\n" not in template or not template.endswith("</div>\n"):
        raise ValueError("English course home template missing </header> or closing </div>")
    template_main = template.replace(
        "</header>\n",
        '</header>\n</div>\n<main id="course-page-main">\n<div class="course">\n',
        1,
    )
    page = re.sub(r'<header class="topbar">.*?</header>\n', "", page, count=1, flags=re.S)
    page = re.sub(r'<aside class="toc-rail\b[^>]*>.*?</aside>', "", page, count=1, flags=re.S)
    page = page.replace("<!--MASP_TOC_RAIL-->", "", 1)
    return (
        page.replace("</head>", "<style>" + css + "</style></head>", 1)
        .replace('<body id="top"', '<body id="top" class="course-page"', 1)
        .replace('href="#main-content">Skip to main content', 'href="#course-title">Skip to course content', 1)
        .replace('<div class="wrap">', template_main + '<div class="wrap">', 1)
        .replace('<main class="main" id="main-content" tabindex="-1">', '<div class="main" id="main-content" tabindex="-1">', 1)
        .replace('</main></div><a class="topbtn"', '</div></div></main><a class="topbtn"', 1)
        .replace("</body>", i18n_tag + "\n<script>" + script + "</script></body>", 1)
    )


def main() -> None:
    names = [f for f, _ in CHAPTERS_EN]
    expected = expected_html_set_en()
    pages_zh_base = build_site.PUBLISHED_PAGES_BASE + "site/"
    with tempfile.TemporaryDirectory(prefix=".site-en-build-", dir=ROOT) as tmp:
        temp_out = Path(tmp)
        build_digest = source_digest_en()
        inline_layout_script = build_site.INLINE_LAYOUT_PATH.read_text(encoding="utf-8")
        home_md = (SRC_EN / HOME_FNAME).read_text(encoding="utf-8")
        home_heads = build_site.parse_headings(home_md)
        home_html, home_n = render_en(home_md, SRC_EN / HOME_FNAME)
        assert home_n == len(home_heads), f"Home anchors {home_n} vs headings {len(home_heads)}"
        toc, _ = build_site.sub_list("index.html", home_heads)
        home_html = re.sub(r"<h1(\b[^>]*>.*?)</h1>", r"<h2\1</h2>", home_html, count=1, flags=re.S)
        home_page = build_site.apply_page_chrome(
            PAGE_EN.format(
                title="From Fundamentals to Industrial Practice",
                css=CSS_EN,
                crumb="Course Overview",
                home_href="index.html",
                zh_url=pages_zh_base + "index.html",
                zh_peer="../site/index.html",
                source_digest=build_digest,
                inline_layout_script=inline_layout_script,
                site_navigation_script=build_site.paired_navigation_script(home_html, home_heads, SRC_ZH / HOME_FNAME, overview=True),
                sidebar=sidebar_en(None, home_heads),
                toc=toc,
                body=home_html,
                pn="",
            ),
            page_id="index",
            meta_description=build_site.build_meta_description(
                home_md, "Course Overview", english=True, is_home=True
            ),
        )
        (temp_out / "index.html").write_text(with_course_landing_en(home_page), encoding="utf-8")

        for i, (fname, label) in enumerate(CHAPTERS_EN):
            md = (SRC_EN / fname).read_text(encoding="utf-8")
            heads = build_site.parse_headings(md)
            html_name = fname.replace(".md", ".html")
            body, n = render_en(md, SRC_EN / fname)
            assert n == len(heads), f"{fname}: anchors {n} vs headings {len(heads)}"
            navigation = build_site.paired_navigation_script(body, heads, SRC_ZH / fname, equations=True)
            body, heads = build_site.promote_content_headings(body, heads)
            toc, _ = build_site.sub_list(html_name, heads, include_level1=True)
            prev = (
                f'<a href="{names[i - 1].replace(".md", ".html")}">← Previous Chapter</a>'
                if i > 0
                else '<a href="index.html">← Course Overview</a>'
            )
            nxt = (
                f'<a href="{names[i + 1].replace(".md", ".html")}">Next Chapter →</a>'
                if i < len(names) - 1
                else '<a href="index.html">Back to Home →</a>'
            )
            pn = f'<div class="pn"><span>{prev}</span><span>{nxt}</span></div>'
            chapter_page = build_site.apply_page_chrome(
                PAGE_EN.format(
                    title=label,
                    css=CSS_EN,
                    crumb=label,
                    home_href="index.html",
                    zh_url=pages_zh_base + html_name,
                    zh_peer="../site/" + html_name,
                    source_digest=build_digest,
                    inline_layout_script=inline_layout_script,
                    site_navigation_script=navigation,
                    sidebar=sidebar_en(fname, heads),
                    toc=toc,
                    body=body,
                    pn=pn,
                ),
                page_id=fname.removesuffix(".md"),
                toc_rail=build_site.build_toc_rail(heads, english=True),
                meta_description=build_site.build_meta_description(md, label, english=True),
            )
            (temp_out / html_name).write_text(chapter_page, encoding="utf-8")

        for old, current in LEGACY_HTML_ROUTES.items():
            legacy = (temp_out / current).read_text(encoding="utf-8")
            canonical_url = build_site.PUBLISHED_PAGES_BASE + "site_en/" + current
            legacy = legacy.replace("<head>", f'<head>\n<link rel="canonical" href="{canonical_url}">', 1)
            (temp_out / old).write_text(legacy, encoding="utf-8")

        (temp_out / "research").mkdir()
        research_htmls = [
            "index.html" if f == "README.md" else f.replace(".md", ".html")
            for f, _ in RESEARCH_EN_PAGES
        ]
        for i, (fname, label) in enumerate(RESEARCH_EN_PAGES):
            source = RESEARCH_EN / fname
            md = source.read_text(encoding="utf-8")
            heads = build_site.parse_headings(md)
            body, n = render_en(md, source)
            assert n == len(heads), f"research_en/{fname}: anchors {n} vs headings {len(heads)}"
            html_name = research_htmls[i]
            prev = (
                f'<a href="{research_htmls[i - 1]}" title="{escape(RESEARCH_EN_PAGES[i - 1][1], quote=True)}">← Previous Manual</a>'
                if i > 0
                else '<a href="../index.html">← Course Home</a>'
            )
            nxt = (
                f'<a href="{research_htmls[i + 1]}" title="{escape(RESEARCH_EN_PAGES[i + 1][1], quote=True)}">Next Manual →</a>'
                if i < len(RESEARCH_EN_PAGES) - 1
                else f'<a href="index.html" title="{escape(RESEARCH_EN_PAGES[0][1], quote=True)}">Research Index →</a>'
            )
            pn = f'<div class="pn"><span>{prev}</span><span>{nxt}</span></div>'
            research_page = build_site.apply_page_chrome(
                PAGE_EN.format(
                    title=label,
                    css=CSS_EN,
                    crumb=label,
                    home_href="../index.html",
                    zh_url=pages_zh_base + "research/" + html_name,
                    zh_peer="../../site/research/" + html_name,
                    source_digest=build_digest,
                    sidebar=research_sidebar_en(fname, heads),
                    inline_layout_script=inline_layout_script,
                    site_navigation_script=build_site.paired_navigation_script(body, heads, RESEARCH_ZH / fname),
                    toc=build_site.sub_list(html_name, heads)[0],
                    body=body,
                    pn=pn,
                ),
                page_id="research/" + html_name.removesuffix(".html"),
                is_research=True,
                toc_rail=build_site.build_toc_rail(heads, english=True),
                meta_description=build_site.build_meta_description(md, label, english=True),
            )
            (temp_out / "research" / html_name).write_text(research_page, encoding="utf-8")

        # Render 2.0 companion pages (solutions, deep-dives, ecosystem, micro_toys).
        companion_entries = [
            (s, r, l, g, p)
            for s, r, l, g, p in build_site.COMPANION_PAGES_EN
            if s.is_file()
        ]
        by_group: dict[str, list[tuple[Path, str, str, str, Path]]] = {}
        for entry in companion_entries:
            by_group.setdefault(entry[3], []).append(entry)
        for group_entries in by_group.values():
            for idx, (src_path, rel_html, label, group, peer_path) in enumerate(group_entries):
                md = src_path.read_text(encoding="utf-8")
                heads = build_site.parse_headings(md)
                body, n = render_en(md, src_path)
                assert n == len(heads), f"en/{rel_html}: anchors {n} vs headings {len(heads)}"
                cur_parent = Path(rel_html).parent
                depth = len(cur_parent.parts)
                home_href = os.path.relpath("index.html", cur_parent).replace(os.sep, "/")
                zh_peer = os.path.relpath("../site/" + rel_html, cur_parent).replace(os.sep, "/")
                prev_href = (
                    os.path.relpath(group_entries[idx - 1][1], cur_parent).replace(os.sep, "/")
                    if idx > 0
                    else home_href
                )
                prev_text = (
                    f'<a href="{prev_href}" title="{escape(group_entries[idx - 1][2], quote=True)}">← Previous</a>'
                    if idx > 0
                    else f'<a href="{home_href}">← Course Home</a>'
                )
                nxt_href = (
                    os.path.relpath(group_entries[idx + 1][1], cur_parent).replace(os.sep, "/")
                    if idx < len(group_entries) - 1
                    else os.path.relpath(group_entries[0][1], cur_parent).replace(os.sep, "/")
                )
                nxt_text = (
                    f'<a href="{nxt_href}" title="{escape(group_entries[idx + 1][2], quote=True)}">Next →</a>'
                    if idx < len(group_entries) - 1
                    else f'<a href="{nxt_href}" title="{escape(group_entries[0][2], quote=True)}">Section Index →</a>'
                )
                pn = f'<div class="pn"><span>{prev_text}</span><span>{nxt_text}</span></div>'
                nav_js = (
                    build_site.paired_navigation_script(body, heads, peer_path)
                    if peer_path.is_file()
                    else build_site.SITE_NAVIGATION_SCRIPT
                )
                comp_page = build_site.apply_page_chrome(
                    PAGE_EN.format(
                        title=label,
                        css=CSS_EN,
                        crumb=label,
                        home_href=home_href,
                        zh_url=pages_zh_base + rel_html,
                        zh_peer=zh_peer,
                        source_digest=build_digest,
                        sidebar=build_site.companion_sidebar(rel_html, group, heads, english=True),
                        inline_layout_script=inline_layout_script,
                        site_navigation_script=nav_js,
                        toc=build_site.sub_list(Path(rel_html).name, heads)[0],
                        body=body,
                        pn=pn,
                    ),
                    page_id=rel_html.removesuffix(".html"),
                    depth=depth,
                    toc_rail=build_site.build_toc_rail(heads, english=True),
                    meta_description=build_site.build_meta_description(md, label, english=True),
                )
                out_file = temp_out / rel_html
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_text(comp_page, encoding="utf-8")

        built = {path.relative_to(temp_out).as_posix() for path in temp_out.rglob("*.html")}
        if built != expected:
            raise SystemExit(f"English site page set mismatch: expected {sorted(expected)}, got {sorted(built)}")

        asset_names = build_site.stage_site_assets(temp_out / "assets", lang="en")
        OUT_EN.mkdir(exist_ok=True)
        (OUT_EN / "research").mkdir(exist_ok=True)
        (OUT_EN / "assets").mkdir(exist_ok=True)
        for subdir in build_site.COMPANION_SUBDIRS:
            (OUT_EN / subdir).mkdir(parents=True, exist_ok=True)
        stale = [path for path in OUT_EN.glob("*.html") if path.name not in expected]
        stale += [
            path
            for path in (OUT_EN / "research").glob("*.html")
            if "research/" + path.name not in expected
        ]
        for subdir in build_site.COMPANION_SUBDIRS:
            stale += [
                path
                for path in (OUT_EN / subdir).glob("*.html")
                if f"{subdir}/{path.name}" not in expected
            ]
        stale += [
            path
            for path in (OUT_EN / "assets").iterdir()
            if path.is_file() and path.name not in asset_names
        ]
        if source_digest_en() != build_digest:
            raise SystemExit("English site inputs changed during the build. The existing site was kept. Re-run the build.")
        build_site.publish_files(
            [(temp_out / name, OUT_EN / name) for name in sorted(expected)]
            + [(temp_out / "assets" / name, OUT_EN / "assets" / name) for name in sorted(asset_names)],
            stale,
            boundary=OUT_EN,
        )
    print("DONE EN", len(expected), "pages")


if __name__ == "__main__":
    main()
