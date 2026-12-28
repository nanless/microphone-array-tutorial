#!/usr/bin/env python3
"""Bundle interactive acoustic labs into zero-dependency single-file bilingual HTML pages.

Usage (from repository root):
    .venv/bin/python scripts/labs/build_labs.py
    .venv/bin/python scripts/labs/build_labs.py --check
    .venv/bin/python scripts/labs/build_labs.py --lab doa
"""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
LABS_DIR = Path(__file__).resolve().parent
CORE_DIR = LABS_DIR / "core"
OUT_DIR = ROOT / "assets" / "readme" / "lab"
CHAPTERS_DIR = ROOT / "chapters"
CHAPTERS_EN_DIR = ROOT / "chapters_en"
SITE_DIR = ROOT / "site"
SITE_EN_DIR = ROOT / "site_en"

CHAPTER_PAGE_RE = re.compile(r"""chapterPage\s*:\s*["']([^"']+)["']""")
EXTRA_CHAPTERS_BLOCK_RE = re.compile(r"""extraChapters\s*:\s*\[([^\]]*)\]""", re.DOTALL)
EXTRA_CHAPTER_PAGE_RE = re.compile(r"""\bpage\s*:\s*["']([^"']+)["']""")
COURSE_PAGE_RE = re.compile(r"""data-course-page=["']([^"']+)["']""")

LAB_SPECS = [
    {
        "id": "doa",
        "script": "doa_lab.js",
        "output": "doa-lab.html",
        "title_zh": "DOA 声源定位与空间谱沙盒",
        "title_en": "DOA Estimation & Spatial Spectrum Sandbox",
    },
    {
        "id": "aec",
        "script": "aec_lab.js",
        "output": "aec-lab.html",
        "title_zh": "AEC 回声消除、双讲冻结与功放削波",
        "title_en": "AEC Convergence, Double-Talk Freeze & Amplifier Clipping",
    },
    {
        "id": "wpe",
        "script": "wpe_lab.js",
        "output": "wpe-lab.html",
        "title_zh": "WPE 盲去混响与保护间隔 Δ 的物理权衡",
        "title_en": "WPE Dereverberation & Prediction Delay Δ Trade-Off",
    },
    {
        "id": "separation",
        "script": "separation_lab.js",
        "output": "separation-lab.html",
        "title_zh": "盲源分离：ICA 尖塔旋转与 AuxIVA 跨频排列对齐",
        "title_en": "Blind Source Separation: ICA Rotation & AuxIVA Permutation Alignment",
    },
    {
        "id": "tracking",
        "script": "tracking_lab.js",
        "output": "tracking-lab.html",
        "title_zh": "多目标声源追踪、马氏门控与交叉 IDSW 仿真画布",
        "title_en": "Multi-Target Tracking, Mahalanobis Gating & Crossing IDSW Canvas",
    },
    {
        "id": "pipeline",
        "script": "pipeline_lab.js",
        "output": "pipeline-lab.html",
        "title_zh": "端到端多麦语音前端管线实验室",
        "title_en": "End-to-End Multi-Mic Front-End Pipeline Lab",
    },
]


def _safe_inline_js(code: str, source_name: str) -> str:
    if "</script" in code.lower():
        raise ValueError(f"Inline JS {source_name} contains forbidden '</script' sequence")
    return code.rstrip() + "\n"


def _safe_inline_css(code: str, source_name: str) -> str:
    if "</style" in code.lower():
        raise ValueError(f"Inline CSS {source_name} contains forbidden '</style' sequence")
    return code.rstrip() + "\n"


FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg%20xmlns%3D'http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg'%20viewBox%3D'0%200%2032%2032'%3E"
    "%3Crect%20width%3D'32'%20height%3D'32'%20rx%3D'7'%20fill%3D'%231F5A92'%2F%3E"
    "%3Ccircle%20cx%3D'9'%20cy%3D'16'%20r%3D'2.5'%20fill%3D'%23FAF8F3'%2F%3E"
    "%3Ccircle%20cx%3D'16'%20cy%3D'16'%20r%3D'2.5'%20fill%3D'%23FAF8F3'%2F%3E"
    "%3Ccircle%20cx%3D'23'%20cy%3D'16'%20r%3D'2.5'%20fill%3D'%23FAF8F3'%2F%3E"
    "%3Cpath%20d%3D'M9%2010c4-4%2010-4%2014%200M11%2022c3%203%207%203%2010%200'%20fill%3D'none'%20stroke%3D'%23E8B478'%20stroke-width%3D'2'%20stroke-linecap%3D'round'%2F%3E"
    "%3C%2Fsvg%3E"
)


def render_lab_html(spec: dict[str, str], css: str, dsp_js: str, ui_js: str, lab_js: str) -> bytes:
    title_zh = spec["title_zh"]
    title_en_js = json.dumps(spec["title_en"], ensure_ascii=False)
    extra_css_path = LABS_DIR / f"{spec['id']}_lab.css"
    extra_css = ""
    if extra_css_path.is_file():
        extra_css = "\n" + _safe_inline_css(extra_css_path.read_text(encoding="utf-8"), extra_css_path.name)

    html_text = (
        "<!doctype html>\n"
        "<html lang=\"zh-CN\">\n"
        "<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<link rel=\"icon\" type=\"image/svg+xml\" href=\"{FAVICON_DATA_URI}\">\n"
        f"<title>{escape(title_zh)}</title>\n"
        "<script>"
        f"(function(){{if(/[?&]lang=en(?:&|$)/.test(location.search)){{document.documentElement.lang=\"en\";document.title={title_en_js};}}}})();"
        "</script>\n"
        "<style>\n"
        f"{css}{extra_css}"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        f"<div id=\"lab-root\" data-lab-id=\"{escape(spec['id'], quote=True)}\"></div>\n"
        "<noscript><p style=\"padding:1rem;font-family:system-ui,sans-serif\">"
        "此交互实验需要启用 JavaScript。 / This interactive lab requires JavaScript."
        "</p></noscript>\n"
        "<script>\n"
        f"{dsp_js}"
        "</script>\n"
        "<script>\n"
        f"{ui_js}"
        "</script>\n"
        "<script>\n"
        f"{lab_js}"
        "</script>\n"
        "</body>\n"
        "</html>\n"
    )
    return html_text.encode("utf-8")


def _validate_chapter_page(source_label: str, chapter_page: str) -> list[str]:
    errors: list[str] = []
    if not chapter_page.endswith(".html") or "/" in chapter_page or "\\" in chapter_page:
        return [f"INVALID chapterPage in {source_label}: {chapter_page!r}"]
    stem = chapter_page[:-5]
    zh_md = CHAPTERS_DIR / f"{stem}.md"
    en_md = CHAPTERS_EN_DIR / f"{stem}.md"
    if not zh_md.is_file():
        errors.append(f"BROKEN chapterPage in {source_label}: missing {zh_md.relative_to(ROOT)}")
    if not en_md.is_file():
        errors.append(f"BROKEN chapterPage in {source_label}: missing {en_md.relative_to(ROOT)}")
    if SITE_DIR.is_dir():
        zh_html = SITE_DIR / chapter_page
        if not zh_html.is_file():
            errors.append(f"BROKEN chapterPage in {source_label}: missing {zh_html.relative_to(ROOT)}")
    if SITE_EN_DIR.is_dir():
        en_html = SITE_EN_DIR / chapter_page
        if not en_html.is_file():
            errors.append(f"BROKEN chapterPage in {source_label}: missing {en_html.relative_to(ROOT)}")
    return errors


def _validate_lab_links(script_path: Path, lab_js: str) -> list[str]:
    source_label = str(script_path.relative_to(ROOT))
    matches = CHAPTER_PAGE_RE.findall(lab_js)
    if not matches:
        return [f"MISSING chapterPage in {source_label}"]
    errors: list[str] = []
    for page in matches:
        errors.extend(_validate_chapter_page(source_label, page))
    for block in EXTRA_CHAPTERS_BLOCK_RE.findall(lab_js):
        extra_pages = EXTRA_CHAPTER_PAGE_RE.findall(block)
        if not extra_pages:
            errors.append(f"EMPTY extraChapters in {source_label}")
            continue
        for page in extra_pages:
            errors.extend(_validate_chapter_page(f"{source_label} (extraChapters)", page))
    return errors


def _validate_array_lab_links() -> list[str]:
    array_lab = OUT_DIR / "array-lab.html"
    if not array_lab.is_file():
        return []
    text = array_lab.read_text(encoding="utf-8")
    errors: list[str] = []
    for page in sorted(set(COURSE_PAGE_RE.findall(text))):
        if page == "index.html":
            continue
        errors.extend(_validate_chapter_page(str(array_lab.relative_to(ROOT)), page))
    return errors


def build_or_check(check: bool = False, only_lab: str | None = None) -> int:
    css = _safe_inline_css((CORE_DIR / "lab_style.css").read_text(encoding="utf-8"), "lab_style.css")
    dsp_js = _safe_inline_js((CORE_DIR / "lab_dsp.js").read_text(encoding="utf-8"), "lab_dsp.js")
    ui_js = _safe_inline_js((CORE_DIR / "lab_ui.js").read_text(encoding="utf-8"), "lab_ui.js")

    selected = [s for s in LAB_SPECS if (only_lab is None or s["id"] == only_lab)]
    if only_lab is not None and not selected:
        print(f"Unknown lab id: {only_lab}", file=sys.stderr)
        return 2

    built_count = 0
    mismatches: list[str] = []
    link_errors: list[str] = []

    for spec in selected:
        script_path = LABS_DIR / spec["script"]
        if not script_path.is_file():
            if only_lab is not None:
                print(f"Lab script not found: {script_path}", file=sys.stderr)
                return 2
            continue

        lab_js = _safe_inline_js(script_path.read_text(encoding="utf-8"), script_path.name)
        link_errors.extend(_validate_lab_links(script_path, lab_js))
        if link_errors:
            continue
        payload = render_lab_html(spec, css, dsp_js, ui_js, lab_js)
        out_path = OUT_DIR / spec["output"]
        built_count += 1

        if check:
            if not out_path.is_file():
                mismatches.append(f"MISSING: {out_path.relative_to(ROOT)}")
            elif out_path.read_bytes() != payload:
                mismatches.append(f"DIFFERS: {out_path.relative_to(ROOT)}")
        else:
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            tmp_path = out_path.with_suffix(".html.tmp")
            tmp_path.write_bytes(payload)
            tmp_path.replace(out_path)
            print(f"Built {out_path.relative_to(ROOT)} ({len(payload):,} bytes)")

    if only_lab is None:
        link_errors.extend(_validate_array_lab_links())

    if link_errors:
        for err in link_errors:
            print(err, file=sys.stderr)
        return 1

    if built_count == 0:
        print("No lab scripts found under scripts/labs/", file=sys.stderr)
        return 1

    if check:
        if mismatches:
            for item in mismatches:
                print(item, file=sys.stderr)
            print("Run `.venv/bin/python scripts/labs/build_labs.py` to regenerate.", file=sys.stderr)
            return 1
        print(f"Verified {built_count} lab HTML bundle(s) and chapter links: byte-identical.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Read-only byte-identity check without writing files.")
    parser.add_argument("--lab", type=str, default=None, help="Optional single lab id (e.g. doa, aec, wpe, separation, tracking, pipeline).")
    args = parser.parse_args()
    return build_or_check(check=args.check, only_lab=args.lab)


if __name__ == "__main__":
    raise SystemExit(main())
