#!/usr/bin/env python3
"""Build the English A4 Monograph PDF (`dist/microphone-array-tutorial-en.pdf`)
from `chapters_en/` (21 files) and `figures_en/` (126 figures).

Usage (from repository root):
    .venv/bin/python scripts/build_pdf_en.py
    .venv/bin/python scripts/build_pdf_en.py --html-only
    .venv/bin/python scripts/build_pdf_en.py --pdf-only
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import markdown
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject,
    DictionaryObject,
    Fit,
    NameObject,
    TextStringObject,
)

from scripts import build_pdf, build_site, build_site_en
from scripts.build_markdown_helpers import shield_math, unshield_math, validate_url_schemes
from scripts.chapter_identity import (
    LEGACY_HTML_ROUTES,
    canonical_exercise,
    canonical_source,
    exercise_alias_records,
    inject_exercise_aliases,
)
from scripts.heading_aliases import has_historical_sequential_aliases, historical_aliases

SRC_EN = ROOT / "chapters_en"
SRC_ZH = ROOT / "chapters"
FIG_EN = ROOT / "figures_en"
OUT = ROOT / "dist"

CHAPTERS_EN = [
    ("00_overview.md", "Course Overview & Reading Guide"),
    *build_site_en.CHAPTERS_EN,
]

HTML_TO_CH = {fname.replace(".md", ".html"): build_pdf.chapter_number(fname) for fname, _ in CHAPTERS_EN}
HTML_TO_CH.update({old: HTML_TO_CH[current] for old, current in LEGACY_HTML_ROUTES.items()})

CSS_EN = (
    build_pdf.CSS.replace(
        'font-family:"STHeiti","Hiragino Sans GB","Microsoft YaHei",sans-serif',
        'font-family:"Helvetica Neue",Arial,-apple-system,"Segoe UI",sans-serif',
    )
    .replace(
        'font-family:"STHeiti","Heiti SC","Helvetica Neue",Arial,sans-serif!important',
        'font-family:"Helvetica Neue",Arial,-apple-system,"Segoe UI",sans-serif!important',
    )
    .replace(
        'font-family:Menlo,Monaco,Consolas,"STHeiti","Hiragino Sans GB","Microsoft YaHei",monospace',
        'font-family:Menlo,Monaco,Consolas,monospace',
    )
    .replace("line-height:1.74", "line-height:1.66")
    + "\n@media print{"
    "pre,pre code{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-width:100%;box-sizing:border-box}"
    "svg,img,table{max-width:100%;box-sizing:border-box}"
    ".pdf-summary-ref,.math-microcard{max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;word-break:break-word}"
    "}\n"
)


def source_digest_en() -> str:
    from scripts import publication_dependencies_en as dependencies

    paths = dependencies.pdf_sources(
        ROOT, SRC_EN, build_site_en.RESEARCH_EN, [name for name, _ in build_site_en.RESEARCH_EN_PAGES])
    paths.append(build_pdf.COVER_SVG_EN)
    return dependencies.source_digest(ROOT, paths)


def is_exercise_anchor_en(fragment: str, source_path: Path) -> bool:
    if not re.fullmatch(r"e\d{2}-\d{2}", fragment):
        return False
    name = canonical_source(source_path.name)
    canon = canonical_exercise(name, fragment)
    en_file = SRC_EN / name
    return en_file.is_file() and bool(
        re.search(rf'<a\s+id=[\"\']{re.escape(canon)}[\"\']\s*>', en_file.read_text(encoding="utf-8"))
    )


def is_explicit_anchor_en(fragment: str, source_path: Path) -> bool:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", fragment):
        return False
    name = canonical_source(source_path.name)
    en_file = SRC_EN / name
    return en_file.is_file() and bool(
        re.search(rf'<a\s+id=[\"\']{re.escape(fragment)}[\"\']\s*>', en_file.read_text(encoding="utf-8"))
    )


@functools.lru_cache(maxsize=None)
def _chapter_fragment_map(name: str) -> dict[str, str]:
    en_path = SRC_EN / name
    zh_path = SRC_ZH / name
    if not en_path.is_file() or not zh_path.is_file():
        return {}
    en_records = build_site.heading_records(build_site.parse_headings(en_path.read_text(encoding="utf-8")))
    zh_records = build_site.heading_records(build_site.parse_headings(zh_path.read_text(encoding="utf-8")))
    mapping: dict[str, str] = {}
    for idx, (_lvl, _txt, en_primary, en_legacy) in enumerate(en_records):
        target = "sec-1" if idx == 0 else en_primary
        mapping[en_primary] = target
        if not has_historical_sequential_aliases(name):
            mapping.setdefault(en_legacy, target)
        for old in historical_aliases(name, en_primary):
            mapping.setdefault(old, target)
        if idx < len(zh_records):
            zh_primary = zh_records[idx][2]
            mapping.setdefault(zh_primary, target)
            for old in historical_aliases(name, zh_primary):
                mapping.setdefault(old, target)
    return mapping


def _canonical_en_fragment(md_name: str, fragment: str) -> str:
    """Resolve paired Chinese or historical heading fragments to the exact English primary heading ID."""
    mapping = _chapter_fragment_map(canonical_source(md_name))
    return mapping.get(fragment, fragment)


def rewrite_book_links_en(html: str, *, allowed_chapters=None) -> str:
    def repl(m):
        fname, fragment, text = m.group(1), m.group(2), m.group(3)
        idx = HTML_TO_CH.get(fname)
        if idx is None:
            return m.group(0)
        md_name = "00_overview.md" if fname == "index.html" else fname.replace(".html", ".md")
        canon_md = canonical_source(md_name)
        if allowed_chapters is not None and canon_md not in allowed_chapters:
            return m.group(0)
        if fragment:
            fragment = _canonical_en_fragment(md_name, fragment)
        if not fragment or fragment == "sec-1":
            target = f"ch-{idx}"
        elif idx == 0 and fragment == "course-cases":
            target = "ch-0-audio-assets"
        elif re.fullmatch(r"sec-(?:\d+(?:-\d+)*|u-[0-9a-f]{10}(?:-\d+)?)", fragment):
            target = f"ch-{idx}-{fragment}"
        elif is_exercise_anchor_en(fragment, SRC_EN / md_name):
            canon = canonical_exercise(canon_md, fragment)
            target = f"ch-{idx}-{canon}"
        elif is_explicit_anchor_en(fragment, SRC_EN / md_name):
            target = f"ch-{idx}-{fragment}"
        else:
            raise ValueError(f"English PDF cannot map chapter anchor: {fname}#{fragment}")
        return f'<a href="#{target}">{text}</a>'

    return re.sub(r'<a href="(?:\./)?([^"#/]+\.html)(?:#([^"]+))?">(.*?)</a>', repl, html, flags=re.S)


def rewrite_repository_links_en(html: str, source_path: Path, *, allowed_chapters=None,
                                solution_id_map=None, src_dir=None) -> str:
    source_path = Path(source_path)
    active_en = Path(src_dir) if src_dir is not None else SRC_EN
    chapters_en_map = {
        (active_en / name).resolve(): build_pdf.chapter_number(name)
        for name, _ in CHAPTERS_EN
        if allowed_chapters is None or name in allowed_chapters
    }
    chapters_zh_map = {
        (SRC_ZH / name).resolve(): build_pdf.chapter_number(name)
        for name, _ in CHAPTERS_EN
        if allowed_chapters is None or name in allowed_chapters
    }
    sol_map = {Path(p).resolve(): cid for p, cid in (solution_id_map or {}).items()}
    main_audio = build_site.main_audio_sources()
    main_groups = build_site.main_audio_groups()
    link_anchors = build_pdf._resolve_audio_link_anchors(
        html, source_path, main_audio=main_audio, main_groups=main_groups
    )
    link_cursor = [0]

    def transform(href: str) -> str:
        idx_pos = link_cursor[0]
        link_cursor[0] += 1
        parsed, target = build_site.local_link_target(href, source_path)
        if target is not None and target.parent in {active_en.resolve(), SRC_ZH.resolve()}:
            target = (active_en / canonical_source(target.name)).resolve()
        if not parsed.scheme and not parsed.netloc and not parsed.path and not parsed.query and parsed.fragment:
            target = Path(source_path).resolve()
        if target is None:
            return href
        if target in sol_map and not parsed.query:
            sol_cid = sol_map[target]
            fragment = parsed.fragment
            if not fragment or fragment == "sec-1":
                return f"#{sol_cid}"
            return f"#{sol_cid}-{fragment}"
        idx = chapters_en_map.get(target) if target in chapters_en_map else chapters_zh_map.get(target)
        if idx is not None and not parsed.query:
            fragment = _canonical_en_fragment(target.name, parsed.fragment) if parsed.fragment else ""
            if not fragment or fragment == "sec-1":
                return f"#ch-{idx}"
            if idx == 0 and fragment == "course-cases":
                return "#ch-0-audio-assets"
            if re.fullmatch(r"sec-(?:\d+(?:-\d+)*|u-[0-9a-f]{10}(?:-\d+)?)", fragment):
                return f"#ch-{idx}-{fragment}"
            if is_exercise_anchor_en(fragment, active_en / target.name):
                canon = canonical_exercise(target.name, fragment)
                return f"#ch-{idx}-{canon}"
            if is_explicit_anchor_en(fragment, active_en / target.name):
                return f"#ch-{idx}-{fragment}"
            raise ValueError(f"English PDF cannot map chapter anchor: {target.name}#{fragment}")
        if not parsed.query and not parsed.fragment:
            wav_rel = build_pdf._site_playable_audio_relpath(target, main_audio)
            if wav_rel is not None:
                anchor_id = link_anchors[idx_pos] if idx_pos < len(link_anchors) else None
                return build_pdf.published_audio_anchor_url(
                    wav_rel, source_path.name, english=True,
                    anchor_id=anchor_id, main_groups=main_groups,
                )
        lab = build_site.published_lab_url(parsed, target, english=True)
        return lab if lab is not None else build_site.repository_url(parsed, target)

    return build_site.rewrite_href_targets(html, transform)


def remove_page_info_en(html: str) -> str:
    html = re.sub(r"<blockquote>\s*<p>📄.*?</p>\s*</blockquote>", "", html, flags=re.S)
    return re.sub(r"<p>📄\s*(?:Page Info|Document Info|本篇信息).*?</p>", "", html, flags=re.S)


def append_book_end_en(html: str, end_text: str = "End of Monograph", *,
                       allow_block_fallback: bool = False) -> str:
    pattern = r"(<p>(?:(?!<p>).)*?</p>\s*(?:<hr\s*/?>\s*)?)$"
    result, count = re.subn(
        pattern,
        rf'<div class="book-ending">\1<div class="book-end">{end_text}</div></div>',
        html,
        flags=re.S,
    )
    if count != 1:
        if allow_block_fallback:
            return f'{html}<div class="book-ending"><div class="book-end">{end_text}</div></div>'
        raise ValueError("Final chapter must end with a normal paragraph <p>...</p> for End of Monograph")
    return result


def source_digest_volume_en(volume_num: int, *, src_dir: Path | None = None,
                            solutions_dir: Path | None = None) -> str:
    digest = hashlib.sha256()
    digest.update(f"en-vol-{volume_num}\0".encode("utf-8"))
    digest.update(source_digest_en().encode("ascii"))
    digest.update(b"\0")
    entries = build_pdf.resolve_volume_entries(
        volume_num,
        english=True,
        src_dir=src_dir or SRC_EN,
        solutions_dir=solutions_dir or build_pdf.SOLUTIONS_DIR_EN,
        chapter_labels=dict(CHAPTERS_EN),
    )
    for entry in entries:
        digest.update(entry["kind"].encode("ascii"))
        digest.update(b"\0")
        digest.update(entry["name"].encode("utf-8"))
        digest.update(b"\0")
        digest.update(entry["path"].read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


def check_volume_figures_en(volume_num: int, *, src_dir: Path | None = None,
                            solutions_dir: Path | None = None) -> set[str]:
    entries = build_pdf.resolve_volume_entries(
        volume_num,
        english=True,
        src_dir=src_dir or SRC_EN,
        solutions_dir=solutions_dir or build_pdf.SOLUTIONS_DIR_EN,
        chapter_labels=dict(CHAPTERS_EN),
    )
    missing = []
    refs: set[str] = set()
    for entry in entries:
        md = entry["path"].read_text(encoding="utf-8")
        for m in re.finditer(r"(?:\.\./)+figures(?:_en)?/([^\")\s]+)", md):
            refs.add(m.group(1))
            path = FIG_EN / m.group(1)
            if not path.exists() or path.stat().st_size == 0:
                missing.append(f"{entry['name']}: {m.group(1)}")
    if missing:
        raise SystemExit(f"English Volume {volume_num} missing figures:\n" + "\n".join(missing))
    print(f"English Volume {volume_num} figures check passed ({len(entries)} parts, {len(refs)} unique figures)")
    return refs


def build_volume_html_en(
    volume_num: int,
    build_date: str | None = None,
    *,
    src_dir: Path | None = None,
    solutions_dir: Path | None = None,
):
    build_pdf.check_mathjax_assets()
    spec = build_pdf.VOLUME_SPECS[volume_num]
    active_en = Path(src_dir) if src_dir is not None else SRC_EN
    active_sol = Path(solutions_dir) if solutions_dir is not None else build_pdf.SOLUTIONS_DIR_EN
    entries = build_pdf.resolve_volume_entries(
        volume_num,
        english=True,
        src_dir=active_en,
        solutions_dir=active_sol,
        chapter_labels=dict(CHAPTERS_EN),
    )
    input_digest = source_digest_volume_en(volume_num, src_dir=active_en, solutions_dir=active_sol)
    allowed_chapters = {e["name"] for e in entries if e["kind"] == "chapter"}
    solution_id_map = {e["path"].resolve(): e["cid"] for e in entries if e["kind"] == "solution"}

    body_parts = []
    outline = []
    n_imgs = 0
    for position, entry in enumerate(entries):
        fname = entry["name"]
        label = entry["label"]
        cid = entry["cid"]
        is_solution = entry["kind"] == "solution"
        prefix = f"{cid}-"

        en_md = entry["path"].read_text(encoding="utf-8")
        en_records = build_site.heading_records(build_site.parse_headings(en_md))
        zh_records = []
        if not is_solution and (SRC_ZH / fname).is_file():
            zh_records = build_site.heading_records(
                build_site.parse_headings((SRC_ZH / fname).read_text(encoding="utf-8"))
            )
        md, repo = shield_math(build_pdf.ensure_details_markdown(en_md))
        html = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
        html = unshield_math(html, repo)
        html = build_pdf.unwrap_details_for_pdf(html, lang="en", expand_heavy_classes=is_solution)
        validate_url_schemes(html)

        source_heading = [0]
        emitted_chapter_ids: set[str] = set()

        def tag_source_heading(m):
            h_idx = source_heading[0]
            source_heading[0] += 1
            primary = (
                en_records[h_idx][2]
                if h_idx < len(en_records)
                else build_pdf.heading_anchor(m.group(2), source_heading[0])
            )
            emitted_chapter_ids.add(primary)
            legacy = f"sec-{source_heading[0]}"
            alias_candidates = []
            html_anchor = build_pdf.heading_anchor(m.group(2), source_heading[0])
            if html_anchor != primary:
                alias_candidates.append(html_anchor)
            if not is_solution:
                if primary != legacy and not has_historical_sequential_aliases(fname):
                    alias_candidates.append(legacy)
                for old in historical_aliases(fname, primary):
                    if old != primary:
                        alias_candidates.append(old)
                if h_idx < len(zh_records):
                    zh_primary = zh_records[h_idx][2]
                    if zh_primary != primary:
                        alias_candidates.append(zh_primary)
                    for old in historical_aliases(fname, zh_primary):
                        if old != primary:
                            alias_candidates.append(old)
            elif primary != legacy:
                alias_candidates.append(legacy)
            alias_spans = []
            for cand in alias_candidates:
                if cand not in emitted_chapter_ids:
                    emitted_chapter_ids.add(cand)
                    alias_spans.append(f'<span id="{prefix}{cand}" class="anchor-alias"></span>')
            return f'{"".join(alias_spans)}<{m.group(1)} id="{prefix}{primary}">{m.group(2)}</{m.group(1)}>'

        html = re.sub(
            r'(<a\s+id=[\"\'])([a-z0-9][a-z0-9_-]*)([\"\']\s*>)',
            lambda m: f"{m.group(1)}{prefix}{m.group(2)}{m.group(3)}",
            html,
        )
        if not is_solution:
            html = inject_exercise_aliases(html, fname, prefix=prefix)
        html = re.sub(r"<(h[1-5])>(.*?)</\1>", tag_source_heading, html, flags=re.S)
        html = build_pdf.promote_pdf_named_anchors(html, prefix)
        html = build_pdf.route_cross_volume_links(
            html,
            entry["path"],
            volume_num,
            english=True,
            src_dir=active_en,
            solutions_dir=active_sol,
        )
        html = rewrite_repository_links_en(
            html,
            entry["path"],
            allowed_chapters=allowed_chapters,
            solution_id_map=solution_id_map,
            src_dir=active_en,
        )
        html = rewrite_book_links_en(html, allowed_chapters=allowed_chapters)
        html = re.sub(r"^\s*(?:<blockquote>.*?</blockquote>\s*)+(?:<hr\s*/?>\s*)?", "", html, flags=re.S)
        html = remove_page_info_en(html)
        html = build_pdf.strip_terminal_rule(html)
        html = re.sub(
            r'<h[12][^>]*\bid="([^"]+)"[^>]*>.*?</h[12]>',
            r'<span id="\1" class="anchor-alias"></span>',
            html,
            count=1,
            flags=re.S,
        )
        if not is_solution and fname != "00_overview.md":
            html = re.sub(
                r"<h([34])([^>]*)>(.*?)</h\1>",
                lambda m: f"<h{int(m.group(1)) - 1}{m.group(2)}>{m.group(3)}</h{int(m.group(1)) - 1}>",
                html,
                flags=re.S,
            )

        secs = []
        include_third_level = is_solution or (fname in build_pdf.PDF_THIRD_LEVEL_FILES)

        def tag_outline_heading(m):
            level, attrs, inner = int(m.group(1)), m.group(2), m.group(3)
            match = re.search(r'\bid="([^"]+)"', attrs)
            if level == 2:
                fallback = f"{cid}-s{len(secs)}"
            else:
                parent_index = max(0, len(secs) - 1)
                child_index = len(secs[-1][2]) if secs else 0
                fallback = f"{cid}-s{parent_index}-{child_index}"
            section_id = match.group(1) if match else fallback
            if level == 2:
                secs.append((build_pdf.plain_text(inner), section_id, []))
            elif include_third_level and secs:
                secs[-1][2].append((build_pdf.plain_text(inner), section_id))
            if match:
                return f"<h{level}{attrs}>{inner}</h{level}>"
            return f'<h{level} id="{section_id}"{attrs}>{inner}</h{level}>'

        html = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", tag_outline_heading, html, flags=re.S)
        html = re.sub(r'src="(?:\.\./)+figures(?:_en)?/', 'src="../figures_en/', html)
        n_imgs += len(re.findall(r"<img ", html))
        if position == len(entries) - 1:
            html = append_book_end_en(html, end_text=spec["end_marker_en"], allow_block_fallback=True)
        body_parts.append(f'<div class="chap" id="{cid}"><h1>{label}</h1>{html}</div>')
        outline.append((label, cid, secs))

    toc_html = build_pdf.render_toc_html(outline, title="Contents", max_depth=2)
    date_s = build_pdf.resolve_build_date(build_date)
    cover_art = build_pdf.inline_cover_svg(build_pdf.COVER_SVG_EN)

    if volume_num == 1:
        has_ch00 = "00_math-foundations.md" in allowed_chapters
        scope_text = "Overview, Quick-Start & Ch. 0–9" if has_ch00 else "Overview, Quick-Start & Ch. 1–9"
    elif volume_num == 2:
        scope_text = "Ch. 10–15 (Real-Time Engineering, Selection & Frontier Topics)"
    else:
        n_sol = sum(1 for e in entries if e["kind"] == "solution")
        scope_text = (
            f"{n_sol} Exercise Solution Sheets & Reference Appendices"
            if n_sol else "Master Notation, Study Guide & Formula Cheatsheets"
        )

    n_secs = sum(len(s) for _, _, s in outline)
    n_subsecs = sum(len(subsecs) for _, _, secs in outline for _t, _sid, subsecs in secs)
    unique_imgs = len(set(re.findall(r'<img [^>]*src="([^"]+)"', "\n".join(body_parts))))

    cover = (
        '<div class="cover">'
        '<article class="cover-banner">'
        f'<p class="cover-kicker">OPEN TECHNICAL MONOGRAPH · THREE-VOLUME EDITION · VOLUME {volume_num} OF 3</p>'
        f"<h1>Microphone Array Signal Processing · Volume {volume_num}</h1>"
        f'<p class="sub">{spec["subtitle_en"]} ({scope_text})</p>'
        "</article>"
        + cover_art
        + '<table class="cover-stats-table">'
        "<thead><tr>"
        f'<th scope="col">{len(entries)} Included Parts</th>'
        f'<th scope="col">{n_secs} Sections</th>'
        f'<th scope="col">{unique_imgs} Traced Figures</th>'
        '<th scope="col">2-Level Print TOC</th>'
        "</tr></thead>"
        "<tbody><tr>"
        f"<td>{scope_text}</td>"
        f"<td>Full {n_subsecs} 3rd-level sidebar PDF bookmarks</td>"
        "<td>Cross-volume references auto-routed with badges</td>"
        "<td>Heavy collapsible blocks condensed to 1-line refs</td>"
        "</tr></tbody></table>"
        f'<article class="meta"><p style="margin:0">Build date {date_s} · Source sha256 {input_digest}<br/>'
        f'{spec["title_en"]} · A4 Portable Edition (&lt; 25 MiB per volume)</p></article>'
        "</div>"
    )

    real_ids = re.findall(r'<(?:h[1-5]|div|a)\b[^>]*\bid="([^"]+)"', "\n".join(body_parts))
    references = (
        '<div class="pdf-anchor-references" aria-hidden="true">'
        + "".join(f'<a href="#{identity}">.</a>' for identity in real_ids)
        + "</div>"
    )
    page = (
        f'<!DOCTYPE html><html lang="en" data-tutorial-print-layout="a4" '
        f'data-tutorial-volume="{volume_num}"><head><meta charset="utf-8">'
        f'<meta name="tutorial-build-date" content="{date_s}">'
        f'<meta name="tutorial-source-digest" content="{input_digest}">'
        f'<meta name="tutorial-volume" content="vol{volume_num}">'
        f"<title>{spec['title_en']}</title><style>{CSS_EN}</style>"
        "<script>\n"
        + build_site.INLINE_LAYOUT_PATH.read_text(encoding="utf-8")
        + "\n</script><script>"
        + build_pdf.PDF_MATH_SCRIPT.read_text(encoding="utf-8")
        + "</script>"
        '<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>'
        "</head><body>"
        + references
        + cover
        + toc_html
        + "\n".join(body_parts)
        + "</body></html>"
    )
    page = build_pdf.label_pdf_math_sources(page)
    build_pdf.assert_no_details_in_pdf_html(page)
    build_pdf.verify_internal_anchors(page)
    if source_digest_volume_en(volume_num, src_dir=active_en, solutions_dir=active_sol) != input_digest:
        raise ValueError("English volume sources changed while constructing HTML")
    print(
        f"Combined EN Vol {volume_num}: {len(entries)} parts / {n_secs} sections / "
        f"{n_subsecs} subsections / {unique_imgs} unique figures ({n_imgs} refs)"
    )
    return page, outline


def build_html_en(build_date: str | None = None):
    build_pdf.check_mathjax_assets()
    input_digest = source_digest_en()
    body_parts = []
    outline = []
    n_imgs = 0
    for position, (fname, label) in enumerate(CHAPTERS_EN):
        i = build_pdf.chapter_number(fname)
        en_md = (SRC_EN / fname).read_text(encoding="utf-8")
        zh_md = (SRC_ZH / fname).read_text(encoding="utf-8")
        en_records = build_site.heading_records(build_site.parse_headings(en_md))
        zh_records = build_site.heading_records(build_site.parse_headings(zh_md))
        md, repo = shield_math(build_pdf.ensure_details_markdown(en_md))
        html = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
        html = unshield_math(html, repo)
        html = build_pdf.unwrap_details_for_pdf(html, lang="en")
        validate_url_schemes(html)

        source_heading = [0]
        emitted_chapter_ids: set[str] = set()

        def tag_source_heading(m):
            h_idx = source_heading[0]
            source_heading[0] += 1
            primary = en_records[h_idx][2] if h_idx < len(en_records) else build_pdf.heading_anchor(m.group(2), source_heading[0])
            emitted_chapter_ids.add(primary)
            legacy = f"sec-{source_heading[0]}"
            alias_candidates = []
            html_anchor = build_pdf.heading_anchor(m.group(2), source_heading[0])
            if html_anchor != primary:
                alias_candidates.append(html_anchor)
            if primary != legacy and not has_historical_sequential_aliases(fname):
                alias_candidates.append(legacy)
            for old in historical_aliases(fname, primary):
                if old != primary:
                    alias_candidates.append(old)
            if h_idx < len(zh_records):
                zh_primary = zh_records[h_idx][2]
                if zh_primary != primary:
                    alias_candidates.append(zh_primary)
                for old in historical_aliases(fname, zh_primary):
                    if old != primary:
                        alias_candidates.append(old)
            alias_spans = []
            for cand in alias_candidates:
                if cand not in emitted_chapter_ids:
                    emitted_chapter_ids.add(cand)
                    alias_spans.append(f'<span id="ch-{i}-{cand}" class="anchor-alias"></span>')
            return f'{"".join(alias_spans)}<{m.group(1)} id="ch-{i}-{primary}">{m.group(2)}</{m.group(1)}>'

        html = re.sub(
            r'(<a\s+id=[\"\'])([a-z0-9][a-z0-9_-]*)([\"\']\s*>)',
            lambda m: f"{m.group(1)}ch-{i}-{m.group(2)}{m.group(3)}",
            html,
        )
        html = inject_exercise_aliases(html, fname, prefix=f"ch-{i}-")
        html = re.sub(r"<(h[1-5])>(.*?)</\1>", tag_source_heading, html, flags=re.S)
        html = build_pdf.promote_pdf_named_anchors(html, f"ch-{i}-")
        html = rewrite_repository_links_en(html, SRC_EN / fname)
        html = rewrite_book_links_en(html)
        html = re.sub(r"^\s*(?:<blockquote>.*?</blockquote>\s*)+(?:<hr\s*/?>\s*)?", "", html, flags=re.S)
        html = remove_page_info_en(html)
        html = build_pdf.strip_terminal_rule(html)
        html = re.sub(
            r'<h[12][^>]*\bid="([^"]+)"[^>]*>.*?</h[12]>',
            r'<span id="\1" class="anchor-alias"></span>',
            html,
            count=1,
            flags=re.S,
        )
        if fname != "00_overview.md":
            html = re.sub(
                r"<h([34])([^>]*)>(.*?)</h\1>",
                lambda m: f"<h{int(m.group(1)) - 1}{m.group(2)}>{m.group(3)}</h{int(m.group(1)) - 1}>",
                html,
                flags=re.S,
            )

        secs = []

        def tag_outline_heading(m):
            level, attrs, inner = int(m.group(1)), m.group(2), m.group(3)
            match = re.search(r'\bid="([^"]+)"', attrs)
            if level == 2:
                fallback = f"ch-{i}-s{len(secs)}"
            else:
                parent_index = max(0, len(secs) - 1)
                child_index = len(secs[-1][2]) if secs else 0
                fallback = f"ch-{i}-s{parent_index}-{child_index}"
            section_id = match.group(1) if match else fallback
            if level == 2:
                secs.append((build_pdf.plain_text(inner), section_id, []))
            elif fname in build_pdf.PDF_THIRD_LEVEL_FILES and secs:
                secs[-1][2].append((build_pdf.plain_text(inner), section_id))
            if match:
                return f"<h{level}{attrs}>{inner}</h{level}>"
            return f'<h{level} id="{section_id}"{attrs}>{inner}</h{level}>'

        html = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", tag_outline_heading, html, flags=re.S)
        # Ensure figures point to ../figures_en/
        html = html.replace('src="../figures/', 'src="../figures_en/')
        n_imgs += len(re.findall(r"<img ", html))
        if position == len(CHAPTERS_EN) - 1:
            html = append_book_end_en(html)
        body_parts.append(f'<div class="chap" id="ch-{i}"><h1>{label}</h1>{html}</div>')
        outline.append((label, f"ch-{i}", secs))

    toc_html = build_pdf.render_toc_html(outline, title="Contents", max_depth=3)

    date_s = build_pdf.resolve_build_date(build_date)
    cover_art = build_pdf.inline_cover_svg(build_pdf.COVER_SVG_EN)
    cover = (
        '<div class="cover">'
        '<article class="cover-banner">'
        '<p class="cover-kicker">OPEN TECHNICAL MONOGRAPH · THEORY, PURE NUMPY &amp; INDUSTRIAL PRACTICE</p>'
        "<h1>Microphone Array Signal Processing</h1>"
        '<p class="sub">From Mathematical Foundations and Core Algorithms to Real-Time Hardware Selection &amp; Frontier Sound Fields (A4 Monograph)</p>'
        "</article>"
        + cover_art
        + '<table class="cover-table">'
        "<thead><tr>"
        '<th scope="col">Foundations &amp; Six Core Algorithms (Overview, Quick-Start, Ch 0–9)</th>'
        '<th scope="col">Real-Time Deployment, Frontier Arrays &amp; Appendices (Ch 10–18)</th>'
        "</tr></thead>"
        "<tbody>"
        "<tr>"
        "<td><strong>Part I · Mathematical Base &amp; Acoustic Modeling (Overview, Quick-Start, Ch 0–3)</strong>"
        "SO(3) spherical geometry, complex phasor STFT/COLA, subspace projections, and Wirtinger calculus; microsecond wavefront TDOAs, steering vectors, room acoustics, and linear/circular/spherical/nested coarray limits.</td>"
        "<td><strong>Part III · Real-Time Systems &amp; Pareto Selection (Ch 10–11)</strong>"
        "Front-end cascade topology and AEC loopback taps, crystal sampling-rate offset (SRO), channel calibration and dead-mic fallback, fixed-point MACs/power budgets, and testable acceptance contracts.</td>"
        "</tr>"
        "<tr>"
        "<td><strong>Part II · Six Core Array Algorithms (Ch 4–9)</strong>"
        "DOA localization, fixed/adaptive/neural beamforming, full-duplex acoustic echo cancellation (AEC), WPE blind dereverberation, multichannel speech separation, and Bayesian multi-target tracking.</td>"
        "<td><strong>Part IV · Frontier Chapters &amp; Reference Appendices (Ch 12–18)</strong>"
        "Deconvolution acoustic camera imaging, low-bandwidth wireless distributed arrays, Ambisonics &amp; wearable micro-arrays, conditioned target extraction &amp; diarization, plus master notation lookup, triage trees, and the advanced math toolbox.</td>"
        "</tr>"
        "</tbody></table>"
        '<table class="cover-stats-table">'
        "<thead><tr>"
        f'<th scope="col">{len(CHAPTERS_EN)} Chapters &amp; Guides</th>'
        '<th scope="col">360 Runnable Exercises</th>'
        f'<th scope="col">{len(build_pdf._expected_figures())} Traced Figures</th>'
        '<th scope="col">283 Companion WAVs</th>'
        "</tr></thead>"
        "<tbody><tr>"
        "<td>Overview + Quick-Start + 16 Chapters + 3 Appendices</td>"
        "<td>Exact Hand Anchors + Pure NumPy</td>"
        "<td>Script-Generated &amp; Numerically Verified</td>"
        "<td>Real Room Recordings &amp; Controlled Fixtures</td>"
        "</tr></tbody></table>"
        f'<article class="meta"><p style="margin:0">Build date {date_s} · Source sha256 {input_digest}<br/>'
        f"{len(CHAPTERS_EN)} parts in one volume · Full-text searchable with 3-level bookmarks and accessible SRE MathSpeak formula tags</p></article>"
        "</div>"
    )

    real_ids = re.findall(r'<(?:h[1-5]|div|a)\b[^>]*\bid="([^"]+)"', "\n".join(body_parts))
    references = (
        '<div class="pdf-anchor-references" aria-hidden="true">'
        + "".join(f'<a href="#{identity}">.</a>' for identity in real_ids)
        + "</div>"
    )
    page = (
        '<!DOCTYPE html><html lang="en" data-tutorial-print-layout="a4"><head><meta charset="utf-8">'
        f'<meta name="tutorial-build-date" content="{date_s}">'
        f'<meta name="tutorial-source-digest" content="{input_digest}">'
        f"<title>Microphone Array Signal Processing (Full Monograph)</title><style>{CSS_EN}</style>"
        "<script>\n"
        + build_site.INLINE_LAYOUT_PATH.read_text(encoding="utf-8")
        + "\n</script><script>"
        + build_pdf.PDF_MATH_SCRIPT.read_text(encoding="utf-8")
        + "</script>"
        '<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>'
        "</head><body>"
        + references
        + cover
        + toc_html
        + "\n".join(body_parts)
        + "</body></html>"
    )
    page = build_pdf.label_pdf_math_sources(page)
    build_pdf.assert_no_details_in_pdf_html(page)
    n_secs = sum(len(s) for _, _, s in outline)
    n_subsecs = sum(len(subsecs) for _, _, secs in outline for _t, _sid, subsecs in secs)
    unique_imgs = len(set(re.findall(r'<img [^>]*src="([^"]+)"', page)))
    if source_digest_en() != input_digest:
        raise ValueError("English publication sources changed while constructing HTML")
    print(f"Combined EN: {len(CHAPTERS_EN)} parts / {n_secs} sections / {n_subsecs} subsections / {unique_imgs} unique figures ({n_imgs} refs)")
    return page, outline


def pdf_alias_targets_en(chapter_files=None, *, src_dir=None) -> dict[str, str]:
    aliases: dict[str, str] = {}
    active_en = Path(src_dir) if src_dir is not None else SRC_EN
    selected = set(chapter_files) if chapter_files is not None else None

    def bind(alias: str, target: str) -> None:
        if alias == target:
            return
        if alias not in aliases:
            aliases[alias] = target

    for name, _label in CHAPTERS_EN:
        if selected is not None and name not in selected:
            continue
        en_path = active_en / name
        if not en_path.is_file():
            continue
        prefix = f"ch-{build_pdf.chapter_number(name)}-"
        en_records = build_site.heading_records(
            build_site.parse_headings(en_path.read_text(encoding="utf-8"))
        )
        zh_path = SRC_ZH / name
        zh_records = (
            build_site.heading_records(build_site.parse_headings(zh_path.read_text(encoding="utf-8")))
            if zh_path.is_file() else []
        )
        for index, (_level, _title, primary, legacy) in enumerate(en_records):
            target = prefix + primary if index else prefix[:-1]
            bind(prefix + primary, target)
            if not has_historical_sequential_aliases(name):
                bind(prefix + legacy, target)
            for old in historical_aliases(name, primary):
                bind(prefix + old, target)
            if index < len(zh_records):
                zh_primary = zh_records[index][2]
                bind(prefix + zh_primary, target)
                for old in historical_aliases(name, zh_primary):
                    bind(prefix + old, target)
        for current, record in exercise_alias_records(name).items():
            resolved_target = aliases.get(prefix + current, prefix + current)
            for old_id in record.get("legacy_ids", [record["original_id"]]):
                bind(prefix + old_id, resolved_target)
    return aliases


def _verified_contourless_space_font(font_ref) -> bool:
    """Require the shared encoding, Unicode, outline and positive-advance proof."""
    return build_pdf.verified_layout_space_font(font_ref)


def _mark_orphan_layout_span_spaces(writer: PdfWriter) -> int:
    """Mark only proven layout-space shows, retaining their original text advance.

    Parse PDF operators so inherited Tf and saved q/Q state are authoritative.
    Unknown fonts, nested semantic marks and unsupported blocks remain content.
    """
    from pypdf.generic import ContentStream, DecodedStreamObject

    proofs = {}
    fixed_total = 0
    for page in writer.pages:
        if page.get_contents() is None:
            continue
        content = ContentStream(page.get_contents(), writer)
        operations = content.operations
        font, font_stack, marks, replacements = None, [], [], []
        shown_fonts = {}
        balanced = True
        for index, (operands, operation) in enumerate(operations):
            if operation == b"q":
                font_stack.append(font)
            elif operation == b"Q":
                if not font_stack:
                    balanced = False
                    break
                font = font_stack.pop()
            elif operation == b"Tf":
                font = operands[0] if len(operands) == 2 else None
            elif operation == b"gs":
                # ExtGState may set Font independently of Tf. Until that form
                # is proved, keep following inherited shows semantic.
                font = None
            if operation == b"Tj":
                shown_fonts[index] = font
            if operation in (b"BDC", b"BMC"):
                props = operands[1] if operation == b"BDC" and len(operands) == 2 else None
                semantic = (operands[0] == "/Artifact" or
                            isinstance(props, dict) and "/MCID" in props)
                protected = semantic or any(mark[2] for mark in marks)
                marks.append((index, props, protected))
            elif operation == b"EMC":
                if not marks:
                    balanced = False
                    break
                start, props, protected = marks.pop()
                if (protected or operations[start][0][0] != "/Span"
                        or not isinstance(props, dict) or set(props) != {"/ActualText"}
                        or props["/ActualText"] != " "):
                    continue
                block = operations[start + 1:index]
                if block and block[0][1] == b"Tf":
                    block = block[1:]
                if (len(block) != 2 or block[0][1] not in (b"Tm", b"Td")
                        or len(block[0][0]) != (6 if block[0][1] == b"Tm" else 2)
                        or block[1][1] != b"Tj" or len(block[1][0]) != 1
                        or getattr(block[1][0][0], "_original_bytes", None) != b"\x00\x03"):
                    continue
                active_font = shown_fonts.get(index - 1)
                resource = page.get("/Resources", {}).get("/Font", {}).get(active_font)
                if resource is None:
                    continue
                resolved = resource.get_object()
                reference = getattr(resolved, "indirect_reference", None)
                key = ("indirect", reference.idnum) if reference else ("direct", id(resolved))
                if key not in proofs:
                    proofs[key] = _verified_contourless_space_font(resource)
                if proofs[key]:
                    replacements.append(start)
        if not balanced or marks or font_stack or not replacements:
            continue
        for start in replacements:
            operations[start] = ([NameObject("/Artifact"), DictionaryObject({
                NameObject("/Type"): NameObject("/Layout")})], b"BDC")
        content.operations = operations
        stream = DecodedStreamObject()
        stream.set_data(build_pdf.pdf_content_bytes_losslessly(operations, writer))
        page[NameObject("/Contents")] = writer._add_object(stream.flate_encode(9))
        fixed_total += len(replacements)
    return fixed_total


def normalize_pdf_semantics_en(writer: PdfWriter, outline, aliases=None) -> None:
    _mark_orphan_layout_span_spaces(writer)
    tree = writer.root_object.get("/StructTreeRoot")
    if tree is None:
        raise SystemExit("English PDF missing /StructTreeRoot")
    tree = tree.get_object()
    role_map = tree.get("/RoleMap", DictionaryObject()).get_object()
    for role in ("/Strong", "/Em"):
        role_map[NameObject(role)] = NameObject("/Span")
    tree[NameObject("/RoleMap")] = role_map

    def visit(value):
        node = value.get_object() if hasattr(value, "get_object") else value
        if isinstance(node, list):
            for child in node:
                visit(child)
            return
        if not isinstance(node, dict):
            return
        if node.get("/S") == "/LI":
            children = node.get("/K", [])
            children = children if isinstance(children, list) else [children]
            resolved = [item.get_object() if hasattr(item, "get_object") else item for item in children]
            types = [item.get("/S") if isinstance(item, dict) else None for item in resolved]
            if any(kind not in ("/Lbl", "/LBody") for kind in types):
                body_children = [item for item, kind in zip(children, types) if kind != "/Lbl"]
                body = DictionaryObject({
                    NameObject("/Type"): NameObject("/StructElem"),
                    NameObject("/S"): NameObject("/LBody"),
                    NameObject("/P"): node.indirect_reference,
                    NameObject("/K"): ArrayObject(body_children),
                })
                if "/Pg" in node:
                    body[NameObject("/Pg")] = node.raw_get("/Pg")
                body_ref = writer._add_object(body)
                for item in body_children:
                    item.get_object()[NameObject("/P")] = body_ref
                labels = [item for item, kind in zip(children, types) if kind == "/Lbl"]
                node[NameObject("/K")] = ArrayObject(labels + [body_ref])
        if "/K" in node:
            visit(node["/K"])

    visit(tree.get("/K", []))
    real_targets = {str(key).removeprefix("/") for key in writer.named_destinations}
    titles = {
        "ch-0-audio-assets": "Audio Suites and Interactive Cases",
        "ch-0-demo-listening": "Everyday Scenario and Listening Demos",
        "ch-5-locata-estimated-steering": "Steering with the Estimated Direction",
        "ch-7-fig-20": "Figure 20: Single-channel WPE dereverberation spectrogram comparison",
        "ch-7-fig-99": "Figure 99: Offline WPE alternating IRLS loop and time-varying inverse-variance weighting",
        "ch-7-fig-149": "Figure 149: Room impulse response three-zone cut and WPE guard delay / prediction taps mapping",
        "ch-7-fig-150": "Figure 150: Joint dereverberation and beamforming: cascaded WPE to MVDR vs. single-step joint WPD",
        "ch-9-locata-dicit-front-end": "Real-Recording Tracking-to-Beamforming Interface",
        "ch-11-e11-20-wideband": "E11-20 Wideband Three-State Acceptance Comparison",
        "ch-15-clock-recovery-recordings": "Clock Recovery in Phone Recordings with Simulated Packet Loss",
        "ch-17-same-meetings-transcript-scoring": "Scoring transcripts from the same meetings",
    }
    for chapter_title, chapter_id, sections in outline:
        titles[chapter_id] = chapter_title
        for title, identity, subsections in sections:
            titles[identity] = title
            titles.update({sub_id: sub_title for sub_title, sub_id in subsections})
    for alias, target in (aliases or {}).items():
        if target in titles:
            titles[alias] = titles[target]

    for page in writer.pages:
        page[NameObject("/Tabs")] = NameObject("/S")
        for reference in page.get("/Annots", []):
            annotation = reference.get_object()
            if annotation.get("/Subtype") != "/Link" or "/StructParent" not in annotation or annotation.get("/Contents"):
                continue
            action = annotation.get("/A", {})
            if action.get("/S") == "/URI" and action.get("/URI"):
                description = "Open external link: " + str(action["/URI"])
            else:
                target = str(annotation.get("/Dest", "")).removeprefix("/")
                if target not in real_targets:
                    raise SystemExit(f"English PDF internal link target missing: {target}")
                if target in titles:
                    description = "Jump to: " + titles[target]
                elif target.startswith("sol-"):
                    description = "View solution: " + target
                else:
                    exercise = re.search(r"E\d{2}-\d{2}$", (aliases or {}).get(target, target), re.I)
                    description = ("View exercise: " + exercise.group().upper()) if exercise else f"Jump to section: {target}"
            annotation[NameObject("/Contents")] = TextStringObject(description)

    writer.pdf_header = "%PDF-1.7"
    writer.xmp_metadata = (
        '<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF '
        'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:xmp="http://ns.adobe.com/xap/1.0/" '
        'xmp:CreatorTool="scripts/build_pdf_en.py">'
        '<dc:title><rdf:Alt><rdf:li xml:lang="x-default">'
        + xml_escape(str(writer.metadata.get("/Title", "Microphone Array Signal Processing")))
        + "</rdf:li></rdf:Alt></dc:title>"
        "<dc:language><rdf:Bag><rdf:li>en-US</rdf:li></rdf:Bag></dc:language>"
        "</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end=\"w\"?>"
    ).encode("utf-8")
    metadata = writer.root_object["/Metadata"]
    metadata[NameObject("/Type")] = NameObject("/Metadata")
    metadata[NameObject("/Subtype")] = NameObject("/XML")


def print_pdf_en(combined: Path, pdf: Path, timeout_min_pages: int = 100, *, input_identity,
                 end_marker: str = "End of Monograph", digest_fn=None) -> int:
    active_digest = digest_fn or source_digest_en
    build_pdf.require_unchanged_pdf_input(input_identity, combined, active_digest)
    html_bytes = combined.read_bytes()
    if build_pdf.html_input_identity(html_bytes) != input_identity:
        raise ValueError("English print input identity differs")
    chrome = build_pdf.find_chrome()
    if not Path(chrome).exists():
        raise SystemExit(f"Chrome not found: {chrome}")
    fd, tmp_name = tempfile.mkstemp(prefix="printed-en-", suffix=".pdf", dir=pdf.parent)
    os.close(fd)
    tmp_pdf = Path(tmp_name)
    tmp_pdf.unlink()
    completed_by_stability = False
    log_text = ""
    try:
        with tempfile.TemporaryDirectory() as udd, tempfile.TemporaryFile(mode="w+") as log:
            proc = subprocess.Popen(
                [
                    chrome,
                    "--headless",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--allow-file-access-from-files",
                    f"--user-data-dir={udd}",
                    "--timeout=600000",
                    "--virtual-time-budget=60000",
                    "--export-tagged-pdf",
                    f"--print-to-pdf={tmp_pdf}",
                    "--no-pdf-header-footer",
                    combined.as_uri(),
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                text=True,
            )
            deadline, last_size, stable_since = time.time() + 960, -1, None
            while time.time() < deadline:
                if proc.poll() is not None:
                    break
                if tmp_pdf.exists():
                    sz = tmp_pdf.stat().st_size
                    now = time.time()
                    if sz == last_size and sz > 64 * 1024:
                        if stable_since is not None and now - stable_since > 15:
                            completed_by_stability = True
                            break
                    else:
                        last_size, stable_since = sz, now
                time.sleep(5)
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            log.seek(0)
            log_text = log.read()[-1000:]
            if proc.returncode not in (0, None) and not completed_by_stability:
                raise SystemExit(f"Chrome print failed ({proc.returncode})\n{log_text}")
        if not tmp_pdf.exists():
            raise SystemExit(f"English PDF not generated\n{log_text}")
        print("generated raw EN", tmp_pdf, tmp_pdf.stat().st_size // 1024 // 1024, "MiB")
        build_pdf.require_unchanged_pdf_input(input_identity, combined, active_digest)
        raw_reader = PdfReader(str(tmp_pdf))
        early_scales = []
        for pno, pg in enumerate(raw_reader.pages[:35], 1):
            def _early_visit(text, cm, tm, _font, font_size, _pno=pno):
                if (
                    abs(font_size - 16) < 0.01
                    and len(re.findall(r"[A-Za-z]", text)) >= 12
                    and abs(cm[1]) < 1e-6
                    and abs(tm[1]) < 1e-6
                ):
                    early_scales.append((_pno, abs(cm[0] * tm[0])))
            pg.extract_text(visitor_text=_early_visit)
        early_small = [(p, round(s, 4)) for p, s in early_scales if s < 0.74]
        if early_small:
            raise SystemExit(f"English PDF body scaled down (<0.75): {early_small[:5]}")
        writer = PdfWriter(clone_from=raw_reader)
        build_pdf.tag_pdf_formulas(writer, build_pdf.pdf_math_sources(html_bytes.decode("utf-8")))
        writer.add_metadata(input_identity.metadata())
        build_pdf.preserve_pdf_float_values(writer)
        with tmp_pdf.open("wb") as stream:
            writer.write(stream)
        reader = PdfReader(str(tmp_pdf))
        build_pdf.validate_pdf_structure_tags(reader)
        if build_pdf.PDFInputIdentity.from_metadata(reader.metadata or {}) != input_identity:
            raise ValueError("English printed PDF lost its HTML identity")
        npages = len(reader.pages)
        page_texts = []
        scale_samples = []
        for page_number, page in enumerate(reader.pages, 1):
            def _visit_scale(text, cm, tm, _font, font_size, _pno=page_number):
                if (
                    abs(font_size - 16) < 0.01
                    and len(re.findall(r"[A-Za-z]", text)) >= 12
                    and abs(cm[1]) < 1e-6
                    and abs(tm[1]) < 1e-6
                ):
                    scale_samples.append((_pno, abs(cm[0] * tm[0])))
            page_texts.append(page.extract_text(visitor_text=_visit_scale) or "")
        if npages < timeout_min_pages:
            raise SystemExit(f"English PDF page count too small ({npages})")
        if end_marker not in page_texts[-1]:
            raise SystemExit(f"English PDF final page missing '{end_marker}'")
        raw_math_pages = [
            (i + 1, page_text)
            for i, page_text in enumerate(page_texts)
            if build_pdf.contains_unrendered_math(page_text)
        ]
        if raw_math_pages:
            samples = [
                f"p{number}: "
                + " | ".join(line for line in page_text.splitlines() if build_pdf.contains_unrendered_math(line))
                for number, page_text in raw_math_pages[:5]
            ]
            raise SystemExit("English PDF text layer has unrendered TeX:\n" + "\n".join(samples))
        build_pdf.validate_pdf_text_codepoints("\n".join(page_texts))
        if not scale_samples:
            raise SystemExit("English PDF missing 16px body scale samples")
        too_small = [(p, round(s, 4)) for p, s in scale_samples if s < 0.74]
        if too_small:
            raise SystemExit(f"English PDF body scaled down (<0.75): {too_small[:5]}")
        build_pdf.require_unchanged_pdf_input(input_identity, combined, active_digest)
        os.replace(tmp_pdf, pdf)
    finally:
        tmp_pdf.unlink(missing_ok=True)
    return npages


def add_bookmarks_en(pdf_path: Path, outline, aliases=None, *, input_identity, link_aliases=None,
                     title: str = "Microphone Array Signal Processing",
                     subject: str = "From Fundamentals to Industrial Practice",
                     digest_fn=None, max_pdf_bytes: int | None = None):
    active_digest = digest_fn or source_digest_en
    reader = PdfReader(str(pdf_path))
    if (build_pdf.PDFInputIdentity.from_metadata(reader.metadata or {}) != input_identity
            or active_digest() != input_identity.source_digest):
        raise ValueError("English bookmark input identity differs")
    writer = PdfWriter(clone_from=reader)
    writer.add_metadata({
        "/Title": title,
        "/Subject": subject,
        "/Creator": "scripts/build_pdf_en.py",
        **input_identity.metadata(),
    })
    writer._root_object.update({NameObject("/Lang"): TextStringObject("en-US")})
    if aliases is not None:
        build_pdf.add_pdf_named_aliases(reader, writer, aliases)
    normalize_pdf_semantics_en(writer, outline, {**(link_aliases or {}), **(aliases or {})})
    n_ch, n_sec, n_subsec = 0, 0, 0
    chapter_starts = []

    def add_heading(title, heading_id, parent=None):
        destination = build_pdf.heading_destination(reader, heading_id)
        target = destination.dest_array
        page_num = reader.get_destination_page_number(destination)
        return (
            writer.add_outline_item(
                build_pdf.bookmark_plain_text(title),
                page_num,
                parent=parent,
                fit=Fit(str(target[1]), tuple(target[2:])),
            ),
            page_num,
        )

    for label, cid, secs in outline:
        parent, start_page = add_heading(label, cid)
        chapter_starts.append((build_pdf.bookmark_plain_text(label), start_page))
        n_ch += 1
        for title, sid, subsecs in secs:
            section_parent, _ = add_heading(title, sid, parent)
            n_sec += 1
            for subtitle, subid in subsecs:
                add_heading(subtitle, subid, section_parent)
                n_subsec += 1

    total_pages = len(writer.pages)
    chapters_page_ranges = [
        (
            title,
            start_page,
            chapter_starts[idx + 1][1] if idx + 1 < len(chapter_starts) else total_pages,
        )
        for idx, (title, start_page) in enumerate(chapter_starts)
    ]
    pagination_stats = build_pdf.stamp_pdf_pagination_artifacts(writer, chapters_page_ranges, lang="en")

    fd, tmp_name = tempfile.mkstemp(prefix="bookmarked-en-", suffix=".pdf", dir=pdf_path.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        with open(tmp_path, "wb") as f:
            build_pdf.write_pdf_with_object_streams(writer, f)
        tagged = PdfReader(str(tmp_path))
        build_pdf.validate_pdf_structure_tags(tagged)
        if (build_pdf.PDFInputIdentity.from_metadata(tagged.metadata or {}) != input_identity
                or active_digest() != input_identity.source_digest):
            raise ValueError("English PDF input identity changed during bookmarking")
        if aliases is not None:
            build_pdf.validate_pdf_named_aliases(tagged, aliases)
        if max_pdf_bytes is not None and tmp_path.stat().st_size >= max_pdf_bytes:
            sz_mib = tmp_path.stat().st_size / (1024 * 1024)
            lim_mib = max_pdf_bytes / (1024 * 1024)
            raise SystemExit(f"English PDF size exceeded limit: {sz_mib:.2f} MiB >= {lim_mib:.0f} MiB")
        os.replace(tmp_path, pdf_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    print(
        f"Bookmarks EN: {n_ch} parts, {n_sec} sections, {n_subsec} subsections; "
        f"Pagination /Artifact: {pagination_stats['stamped_pages']} pages "
        f"(frontmatter {pagination_stats['frontmatter_pages']} + body {pagination_stats['body_pages']})"
    )
    return n_ch, n_sec, n_subsec


def check_figures_en() -> None:
    from scripts.quality_check_en import check_figures_and_svgs
    errors = []
    check_figures_and_svgs(errors)
    refs = set()
    for fname, _ in CHAPTERS_EN:
        md = (SRC_EN / fname).read_text(encoding="utf-8")
        refs.update(re.findall(r"\.\./figures(?:_en)?/([^\")\s]+)", md))
    from scripts.quality_check import EXPECTED_FIGURES, ROOM_RESULTS_FIGURE_EN
    expected_en = set(EXPECTED_FIGURES) | {ROOM_RESULTS_FIGURE_EN}
    if not refs.issubset(expected_en):
        errors.append(
            f"English chapter figure references include unknown files: {sorted(refs - expected_en)}"
        )
    if errors:
        raise SystemExit("English figures check failed:\n" + "\n".join(errors))
    print(f"English figures check passed ({len(CHAPTERS_EN)} parts, {len(refs)} unique figures)")


def _build_single_volume_en(volume_num: int, args, out_dir: Path) -> None:
    spec = build_pdf.VOLUME_SPECS[volume_num]
    combined = out_dir / f"combined-vol{volume_num}-en.html"
    pdf = out_dir / f"microphone-array-tutorial-vol{volume_num}-en.pdf"
    digest_fn = lambda: source_digest_volume_en(volume_num)
    builder_fn = lambda day: build_volume_html_en(volume_num, day)
    min_pages = args.min_pages if args.min_pages is not None else 10
    outline = None
    tmp_html = None
    tmp_pdf = None
    try:
        if not args.pdf_only:
            check_volume_figures_en(volume_num)
            page, outline = builder_fn(args.build_date)
            build_pdf.assert_no_details_in_pdf_html(page)
            html_bytes = page.encode("utf-8")
            identity = build_pdf.verify_canonical_html_input(html_bytes, builder_fn, digest_fn)
            fd, tmp_name = tempfile.mkstemp(prefix=f"combined-vol{volume_num}-en-", suffix=".html", dir=out_dir)
            os.close(fd)
            tmp_html = Path(tmp_name)
            tmp_html.write_bytes(html_bytes)
        if args.html_only:
            build_pdf.require_unchanged_pdf_input(identity, tmp_html, digest_fn)
            build_site.publish_files([(tmp_html, combined)])
            print("saved", combined, f"(vol{volume_num}-en, html only)")
            return
        if args.pdf_only:
            html_bytes = combined.read_bytes()
            identity = build_pdf.verify_canonical_html_input(html_bytes, builder_fn, digest_fn)
            html = html_bytes.decode("utf-8")
            build_pdf.assert_no_details_in_pdf_html(html)
            outline = build_pdf.outline_from_html(html)
            fd, tmp_name = tempfile.mkstemp(prefix=f"combined-vol{volume_num}-en-", suffix=".html", dir=out_dir)
            os.close(fd)
            tmp_html = Path(tmp_name)
            tmp_html.write_bytes(html_bytes)
        fd, tmp_name = tempfile.mkstemp(prefix=f"validated-vol{volume_num}-en-", suffix=".pdf", dir=out_dir)
        os.close(fd)
        tmp_pdf = Path(tmp_name)
        print_pdf_en(
            tmp_html,
            tmp_pdf,
            min_pages,
            input_identity=identity,
            end_marker=spec["end_marker_en"],
            digest_fn=digest_fn,
        )
        if not args.no_bookmarks:
            vol_entries = build_pdf.resolve_volume_entries(
                volume_num, english=True, chapter_labels=dict(CHAPTERS_EN)
            )
            vol_chapters = {e["name"] for e in vol_entries if e["kind"] == "chapter"}
            add_bookmarks_en(
                tmp_pdf,
                outline,
                pdf_alias_targets_en(vol_chapters),
                input_identity=identity,
                link_aliases=build_pdf.pdf_heading_link_aliases(
                    tmp_html.read_text(encoding="utf-8"), outline
                ),
                title=spec["title_en"],
                subject=spec["subtitle_en"],
                digest_fn=digest_fn,
                max_pdf_bytes=build_pdf.MAX_VOLUME_PDF_BYTES,
            )
        else:
            if tmp_pdf.stat().st_size >= build_pdf.MAX_VOLUME_PDF_BYTES:
                sz_mib = tmp_pdf.stat().st_size / (1024 * 1024)
                raise SystemExit(f"English Vol {volume_num} PDF size exceeded limit: {sz_mib:.2f} MiB >= 25 MiB")
        build_pdf.validate_pdf_links(tmp_pdf)
        verified = build_pdf.verify_pdf_input_metadata(PdfReader(str(tmp_pdf)), builder_fn, digest_fn)
        if verified != identity:
            raise ValueError("English volume PDF differs from captured HTML input")
        build_pdf.require_unchanged_pdf_input(identity, tmp_html, digest_fn)
        if args.pdf_only:
            build_pdf.require_unchanged_pdf_input(identity, combined, digest_fn)
        replacements = [] if args.pdf_only else [(tmp_html, combined)]
        replacements.append((tmp_pdf, pdf))
        build_site.publish_files(replacements)
        os.chmod(pdf, 0o644)
        sz_mib = pdf.stat().st_size / (1024 * 1024)
        print(f"saved {pdf} ({sz_mib:.2f} MiB)")
    finally:
        if tmp_html is not None:
            tmp_html.unlink(missing_ok=True)
        if tmp_pdf is not None:
            tmp_pdf.unlink(missing_ok=True)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(
        description="Build English Monograph & 3-Volume PDF: chapters_en/ -> dist/microphone-array-tutorial*-en.pdf"
    )
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--html-only", action="store_true")
    mode.add_argument("--pdf-only", action="store_true")
    ap.add_argument("--no-bookmarks", action="store_true")
    ap.add_argument("--min-pages", type=int, default=None)
    ap.add_argument("--build-date")
    ap.add_argument("--volumes", action="store_true", help="Enable 3-volume hardcover build mode (vol1/vol2/vol3)")
    ap.add_argument("--volume", choices=("1", "2", "3", "all"), default=None,
                    help="Build a specific volume (1/2/3/all; implies --volumes)")
    ap.add_argument("--out-dir", default=None, help="Output directory override (default: dist/)")
    args = ap.parse_args(argv)

    build_pdf.check_mathjax_assets()
    out_dir = Path(args.out_dir) if args.out_dir else OUT
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.volumes or args.volume is not None:
        selected_volumes = [1, 2, 3] if args.volume in (None, "all") else [int(args.volume)]
        try:
            for vol_num in selected_volumes:
                _build_single_volume_en(vol_num, args, out_dir)
        except (ValueError, TypeError, OSError) as exc:
            raise SystemExit(f"English volume PDF build failed: {exc}") from exc
        return

    min_pages = args.min_pages if args.min_pages is not None else 100
    combined = out_dir / "combined_en.html"
    pdf = out_dir / "microphone-array-tutorial-en.pdf"
    outline = None
    tmp_html = None
    tmp_pdf = None
    try:
        if not args.pdf_only:
            check_figures_en()
            page, outline = build_html_en(args.build_date)
            build_pdf.assert_no_details_in_pdf_html(page)
            identity = build_pdf.verify_canonical_html_input(
                page.encode("utf-8"), build_html_en, source_digest_en)
            fd, tmp_name = tempfile.mkstemp(prefix="combined-en-", suffix=".html", dir=out_dir)
            os.close(fd)
            tmp_html = Path(tmp_name)
            tmp_html.write_bytes(page.encode("utf-8"))
        if args.html_only:
            build_pdf.require_unchanged_pdf_input(identity, tmp_html, source_digest_en)
            build_site.publish_files([(tmp_html, combined)])
            print("saved", combined, "(html only)")
            return
        if args.pdf_only:
            from scripts.quality_check_en import cached_html_issues_en
            html_bytes = combined.read_bytes()
            identity = build_pdf.verify_canonical_html_input(html_bytes, build_html_en, source_digest_en)
            html = html_bytes.decode("utf-8")
            build_pdf.assert_no_details_in_pdf_html(html)
            issues = cached_html_issues_en(html, source_digest_en())
            if issues:
                raise SystemExit("\n".join(issues))
            outline = build_pdf.outline_from_html(html)
            fd, tmp_name = tempfile.mkstemp(prefix="combined-en-", suffix=".html", dir=out_dir)
            os.close(fd)
            tmp_html = Path(tmp_name)
            tmp_html.write_bytes(html_bytes)
        fd, tmp_name = tempfile.mkstemp(prefix="validated-en-", suffix=".pdf", dir=out_dir)
        os.close(fd)
        tmp_pdf = Path(tmp_name)
        print_pdf_en(tmp_html, tmp_pdf, min_pages, input_identity=identity)
        if not args.no_bookmarks:
            add_bookmarks_en(tmp_pdf, outline, pdf_alias_targets_en(), input_identity=identity,
                             link_aliases=build_pdf.pdf_heading_link_aliases(
                                 tmp_html.read_text(encoding="utf-8"), outline),
                             max_pdf_bytes=build_pdf.MAX_MONOGRAPH_PDF_BYTES)
        build_pdf.validate_pdf_links(tmp_pdf)
        verified = build_pdf.verify_pdf_input_metadata(PdfReader(str(tmp_pdf)), build_html_en, source_digest_en)
        if verified != identity:
            raise ValueError("English final PDF differs from the captured HTML input")
        build_pdf.require_unchanged_pdf_input(identity, tmp_html, source_digest_en)
        if args.pdf_only:
            build_pdf.require_unchanged_pdf_input(identity, combined, source_digest_en)
        replacements = [] if args.pdf_only else [(tmp_html, combined)]
        replacements.append((tmp_pdf, pdf))
        build_site.publish_files(replacements)
        os.chmod(pdf, 0o644)
        sz_mib = pdf.stat().st_size / (1024 * 1024)
        print(f"saved {pdf} ({sz_mib:.2f} MiB)")
    except (ValueError, TypeError, OSError) as exc:
        raise SystemExit(f"English PDF build failed: {exc}") from exc
    finally:
        if tmp_html is not None:
            tmp_html.unlink(missing_ok=True)
        if tmp_pdf is not None:
            tmp_pdf.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
