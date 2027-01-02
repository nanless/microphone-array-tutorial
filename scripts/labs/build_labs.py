#!/usr/bin/env python3
"""Bundle interactive acoustic labs into zero-dependency single-file bilingual HTML pages.

Usage (from repository root):
    .venv/bin/python scripts/labs/build_labs.py
    .venv/bin/python scripts/labs/build_labs.py --check
    .venv/bin/python scripts/labs/build_labs.py --lab doa
"""
from __future__ import annotations

import argparse
import hashlib
from html import escape
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
LABS_DIR = Path(__file__).resolve().parent
CORE_DIR = LABS_DIR / "core"
OUT_DIR = ROOT / "assets" / "readme" / "lab"
REAL_AUDIO_DIR = OUT_DIR / "real_audio"
REAL_AUDIO_MANIFEST = REAL_AUDIO_DIR / "MANIFEST.json"
CHAPTERS_DIR = ROOT / "chapters"
CHAPTERS_EN_DIR = ROOT / "chapters_en"
SITE_DIR = ROOT / "site"
SITE_EN_DIR = ROOT / "site_en"

CHAPTER_PAGE_RE = re.compile(r"""chapterPage\s*:\s*["']([^"']+)["']""")
EXTRA_CHAPTERS_BLOCK_RE = re.compile(r"""extraChapters\s*:\s*\[([^\]]*)\]""", re.DOTALL)
EXTRA_CHAPTER_PAGE_RE = re.compile(r"""\bpage\s*:\s*["']([^"']+)["']""")
COURSE_PAGE_RE = re.compile(r"""data-course-page=["']([^"']+)["']""")

JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
EXTERNAL_AUDIO_URL_RE = re.compile(
    r"""(?:https?:|)//[^\s'"`<>)]+\.(?:wav|flac|mp3|ogg|opus|m4a|aac|webm)(?:[?#][^\s'"`<>)]*)?""",
    re.IGNORECASE,
)
EXTERNAL_FETCH_CALL_RE = re.compile(
    r"""\b(?:fetch|loadAudioUrl|loadRealMultiChannelWav|loadRealAudioBundle)\s*\(\s*["'`]((?:https?:|)//[^"'`]+)["'`]""",
    re.IGNORECASE,
)
EXTERNAL_MEDIA_SRC_RE = re.compile(
    r"""<(?:audio|source)\b[^>]*\bsrc\s*=\s*["']((?:https?:|)//[^"']+)["']""",
    re.IGNORECASE,
)
EXTERNAL_CDN_HOST_RE = re.compile(
    r"""https?://(?:[^/\s'"`]+\.)?(?:"""
    r"""jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|"""
    r"""fonts\.gstatic\.com|ajax\.googleapis\.com|esm\.sh|skypack\.dev|"""
    r"""cdn\.bootcdn\.net|lib\.baomitu\.com|cdn\.staticfile\.org|"""
    r"""cdn\.tailwindcss\.com|cdn\.plot\.ly"""
    r""")\b""",
    re.IGNORECASE,
)
LOOPBACK_URL_RE = re.compile(
    r"""^https?://(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?(?:/|$)""",
    re.IGNORECASE,
)
FORBIDDEN_SCHEME_RE = re.compile(r"""^(?:https?:|ftp:|file:|data:|blob:|//)""", re.IGNORECASE)
REAL_AUDIO_REF_RE = re.compile(
    r"""["'`](\.?/?real_audio/[A-Za-z0-9._/\-]+)["'`]"""
)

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


def _strip_js_comments(source: str) -> str:
    """Strip JS block and line comments while preserving line count."""
    def _keep_newlines(match: re.Match[str]) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in match.group(0))

    no_block = JS_BLOCK_COMMENT_RE.sub(_keep_newlines, source)
    out_lines: list[str] = []
    for line in no_block.splitlines():
        in_str = ""
        escaped = False
        cut = len(line)
        i = 0
        while i < len(line):
            ch = line[i]
            if in_str:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == in_str:
                    in_str = ""
            else:
                if ch in ("'", '"', "`"):
                    in_str = ch
                elif ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
                    cut = i
                    break
            i += 1
        out_lines.append(line[:cut])
    return "\n".join(out_lines)


def _strict_load_json(path: Path) -> object:
    def _reject_dup(pairs: list[tuple[str, object]]) -> dict[str, object]:
        out: dict[str, object] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key: {k!r}")
            out[k] = v
        return out

    def _finite_float(s: str) -> float:
        val = float(s)
        if not math.isfinite(val):
            raise ValueError(f"non-finite JSON float: {s!r}")
        return val

    def _reject_const(s: str) -> object:
        raise ValueError(f"non-finite JSON constant: {s!r}")

    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_dup,
        parse_float=_finite_float,
        parse_constant=_reject_const,
    )


def _validate_no_external_audio_urls(source_label: str, text: str, *, is_js: bool = True) -> list[str]:
    errors: list[str] = []
    scan_text = _strip_js_comments(text) if is_js else text
    for line_no, line in enumerate(scan_text.splitlines(), start=1):
        for m in EXTERNAL_AUDIO_URL_RE.finditer(line):
            url = m.group(0)
            if not LOOPBACK_URL_RE.match(url):
                errors.append(f"FORBIDDEN external audio URL in {source_label}:{line_no}: {url!r}")
        for m in EXTERNAL_FETCH_CALL_RE.finditer(line):
            url = m.group(1)
            if not LOOPBACK_URL_RE.match(url):
                errors.append(f"FORBIDDEN external fetch URL in {source_label}:{line_no}: {url!r}")
        for m in EXTERNAL_MEDIA_SRC_RE.finditer(line):
            url = m.group(1)
            if not LOOPBACK_URL_RE.match(url):
                errors.append(f"FORBIDDEN external media src in {source_label}:{line_no}: {url!r}")
        for m in EXTERNAL_CDN_HOST_RE.finditer(line):
            errors.append(f"FORBIDDEN external CDN URL in {source_label}:{line_no}: {m.group(0)!r}")
    return errors


def _resolve_real_audio_relpath(raw_path: str, base_dir: Path, out_dir: Path) -> Path | None:
    norm = raw_path.strip()
    if not norm or FORBIDDEN_SCHEME_RE.match(norm):
        return None
    if norm.startswith("./"):
        norm = norm[2:]
    if norm.startswith("real_audio/"):
        candidate = (out_dir / norm).resolve()
    else:
        candidate = (base_dir / norm).resolve()
    try:
        candidate.relative_to(out_dir.resolve())
    except ValueError:
        return None
    return candidate


def _verify_wav_header(wav_path: Path) -> str | None:
    try:
        with wav_path.open("rb") as fh:
            hdr = fh.read(12)
        if len(hdr) < 12 or hdr[:4] != b"RIFF" or hdr[8:12] != b"WAVE":
            return f"invalid RIFF/WAVE header in {wav_path.name}"
        if wav_path.stat().st_size < 44:
            return f"truncated WAV file ({wav_path.stat().st_size} bytes): {wav_path.name}"
    except OSError as exc:
        return f"cannot read WAV {wav_path.name}: {exc}"
    return None


def _validate_real_audio_manifest(
    real_audio_dir: Path = REAL_AUDIO_DIR,
    out_dir: Path = OUT_DIR,
) -> tuple[list[str], set[Path], int]:
    """Validate assets/readme/lab/real_audio/MANIFEST.json when real_audio/ exists."""
    errors: list[str] = []
    manifest_wavs: set[Path] = set()
    known_labs = {s["id"] for s in LAB_SPECS} | {"array"}

    manifest_path = real_audio_dir / "MANIFEST.json"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        return [f"MISSING or invalid real_audio manifest: {manifest_path}"], manifest_wavs, 0

    try:
        raw = _strict_load_json(manifest_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return [f"INVALID real_audio/MANIFEST.json: {exc}"], manifest_wavs, 0

    if not isinstance(raw, dict):
        return ["INVALID real_audio/MANIFEST.json: root must be a JSON object"], manifest_wavs, 0

    entries: list[tuple[str, object]] = []
    labs_obj = raw.get("labs")
    if labs_obj is not None:
        if not isinstance(labs_obj, dict):
            errors.append("INVALID real_audio/MANIFEST.json: 'labs' must be an object")
        else:
            for lab_id, items in labs_obj.items():
                if lab_id not in known_labs:
                    errors.append(f"UNKNOWN lab id in real_audio/MANIFEST.json: {lab_id!r}")
                if not isinstance(items, list):
                    errors.append(f"INVALID real_audio/MANIFEST.json: labs.{lab_id} must be a list")
                    continue
                for idx, item in enumerate(items):
                    entries.append((f"labs.{lab_id}[{idx}]", item))

    for list_key in ("recordings", "items", "clips", "entries", "bundles"):
        flat = raw.get(list_key)
        if isinstance(flat, list):
            for idx, item in enumerate(flat):
                entries.append((f"{list_key}[{idx}]", item))
            break

    if not entries:
        errors.append("EMPTY real_audio/MANIFEST.json: no real audio entries declared")
        return errors, manifest_wavs, 0

    for label, item in entries:
        if not isinstance(item, dict):
            errors.append(f"INVALID entry {label} in real_audio/MANIFEST.json: expected object")
            continue
        if item.get("synthetic") is True or item.get("is_synthetic") is True:
            errors.append(f"FORBIDDEN synthetic entry {label} in real_audio/MANIFEST.json")

        dataset = item.get("dataset") or item.get("source_dataset") or item.get("source")
        license_val = item.get("license") or item.get("spdx_license")
        sample_rate = item.get("sample_rate") or item.get("sampleRate") or item.get("sample_rate_hz")
        num_channels = item.get("num_channels") or item.get("numChannels") or item.get("channels")

        if not isinstance(dataset, str) or not dataset.strip():
            errors.append(f"MISSING dataset provenance in real_audio/MANIFEST.json ({label})")
        if not isinstance(license_val, str) or not license_val.strip():
            errors.append(f"MISSING license in real_audio/MANIFEST.json ({label})")
        if not isinstance(sample_rate, (int, float)) or isinstance(sample_rate, bool) or sample_rate <= 0:
            errors.append(f"INVALID sample_rate in real_audio/MANIFEST.json ({label}): {sample_rate!r}")
        if not isinstance(num_channels, int) or isinstance(num_channels, bool) or num_channels < 1:
            errors.append(f"INVALID num_channels in real_audio/MANIFEST.json ({label}): {num_channels!r}")

        audio_refs: list[tuple[str, str, str | None]] = []
        for key in ("file", "path", "wav", "url"):
            val = item.get(key)
            if isinstance(val, str) and val.strip():
                sha_val = item.get("sha256") if isinstance(item.get("sha256"), str) else None
                audio_refs.append((key, val.strip(), sha_val))
                break

        for map_key in ("files", "tracks", "streams"):
            files_obj = item.get(map_key)
            if isinstance(files_obj, dict):
                for role, val in files_obj.items():
                    if isinstance(val, str) and val.strip():
                        audio_refs.append((f"{map_key}.{role}", val.strip(), None))
                    elif isinstance(val, dict):
                        sub_path = val.get("file") or val.get("path") or val.get("wav") or val.get("url")
                        sub_sha = val.get("sha256") if isinstance(val.get("sha256"), str) else None
                        if isinstance(sub_path, str) and sub_path.strip():
                            audio_refs.append((f"{map_key}.{role}", sub_path.strip(), sub_sha))

        if not audio_refs:
            errors.append(f"MISSING local WAV path in real_audio/MANIFEST.json ({label})")
            continue

        for field_name, rel_path, expected_sha in audio_refs:
            if FORBIDDEN_SCHEME_RE.match(rel_path):
                errors.append(
                    f"FORBIDDEN external/non-relative audio URL in real_audio/MANIFEST.json "
                    f"({label}.{field_name}): {rel_path!r}"
                )
                continue
            resolved = _resolve_real_audio_relpath(rel_path, real_audio_dir, out_dir)
            if resolved is None:
                errors.append(
                    f"INVALID or escaping audio path in real_audio/MANIFEST.json "
                    f"({label}.{field_name}): {rel_path!r}"
                )
                continue
            if not resolved.is_file() or resolved.is_symlink():
                errors.append(
                    f"MISSING or symlinked real WAV in real_audio/MANIFEST.json "
                    f"({label}.{field_name}): {rel_path!r}"
                )
                continue
            if resolved.suffix.lower() != ".wav":
                errors.append(
                    f"NON-WAV asset in real_audio/MANIFEST.json ({label}.{field_name}): {rel_path!r}"
                )
                continue
            hdr_err = _verify_wav_header(resolved)
            if hdr_err:
                errors.append(f"CORRUPT WAV in real_audio/MANIFEST.json ({label}.{field_name}): {hdr_err}")
                continue
            if expected_sha:
                actual_sha = hashlib.sha256(resolved.read_bytes()).hexdigest()
                if actual_sha.lower() != expected_sha.strip().lower():
                    errors.append(
                        f"SHA256 mismatch in real_audio/MANIFEST.json ({label}.{field_name}): "
                        f"expected {expected_sha}, got {actual_sha}"
                    )
            manifest_wavs.add(resolved)

    # Check for dangling symlinks under real_audio/
    for p in sorted(real_audio_dir.rglob("*")):
        if p.is_symlink():
            errors.append(f"FORBIDDEN symlink under real_audio/: {p.relative_to(out_dir)}")

    return errors, manifest_wavs, len(entries)


def _validate_real_audio_assets(
    lab_sources: list[tuple[str, str, bool]],
    *,
    real_audio_dir: Path = REAL_AUDIO_DIR,
    out_dir: Path = OUT_DIR,
) -> tuple[list[str], str]:
    """Validate offline real_audio/ policy across lab sources and real_audio/MANIFEST.json."""
    errors: list[str] = []
    referenced_paths: list[tuple[str, str]] = []

    for source_label, text, is_js in lab_sources:
        errors.extend(_validate_no_external_audio_urls(source_label, text, is_js=is_js))
        # Do not treat the default parameter string inside lab_dsp.js as an active lab reference
        if source_label.endswith("scripts/labs/core/lab_dsp.js"):
            continue
        scan_text = _strip_js_comments(text) if is_js else text
        for m in REAL_AUDIO_REF_RE.finditer(scan_text):
            referenced_paths.append((source_label, m.group(1)))

    if not real_audio_dir.exists():
        for source_label, ref in referenced_paths:
            errors.append(
                f"BROKEN real_audio reference in {source_label}: {ref!r} "
                f"(directory {real_audio_dir} does not exist)"
            )
        return errors, "offline audio policy clean (real_audio/ not populated yet)"

    manifest_errors, manifest_wavs, entry_count = _validate_real_audio_manifest(
        real_audio_dir=real_audio_dir,
        out_dir=out_dir,
    )
    errors.extend(manifest_errors)

    for source_label, ref in referenced_paths:
        resolved = _resolve_real_audio_relpath(ref, real_audio_dir, out_dir)
        if resolved is None or not resolved.is_file():
            errors.append(f"BROKEN real_audio reference in {source_label}: missing {ref!r}")
        elif resolved.suffix.lower() == ".wav" and resolved not in manifest_wavs:
            errors.append(
                f"UNREGISTERED real_audio WAV in {source_label}: {ref!r} not listed in real_audio/MANIFEST.json"
            )

    summary = f"real_audio/MANIFEST.json ({entry_count} entries, {len(manifest_wavs)} WAV files)"
    return errors, summary


def build_or_check(check: bool = False, only_lab: str | None = None) -> int:
    css = _safe_inline_css((CORE_DIR / "lab_style.css").read_text(encoding="utf-8"), "lab_style.css")
    dsp_js = _safe_inline_js((CORE_DIR / "lab_dsp.js").read_text(encoding="utf-8"), "lab_dsp.js")
    ui_js = _safe_inline_js((CORE_DIR / "lab_ui.js").read_text(encoding="utf-8"), "lab_ui.js")

    selected = [s for s in LAB_SPECS if (only_lab is None or s["id"] == only_lab)]
    if only_lab is not None and not selected:
        print(f"Unknown lab id: {only_lab}", file=sys.stderr)
        return 2

    link_errors: list[str] = []
    lab_sources: list[tuple[str, str, bool]] = [
        (str((CORE_DIR / "lab_dsp.js").relative_to(ROOT)), dsp_js, True),
        (str((CORE_DIR / "lab_ui.js").relative_to(ROOT)), ui_js, True),
    ]
    prepared: list[tuple[dict[str, str], bytes, Path]] = []

    for spec in selected:
        script_path = LABS_DIR / spec["script"]
        if not script_path.is_file():
            if only_lab is not None:
                print(f"Lab script not found: {script_path}", file=sys.stderr)
                return 2
            continue

        lab_js = _safe_inline_js(script_path.read_text(encoding="utf-8"), script_path.name)
        lab_sources.append((str(script_path.relative_to(ROOT)), lab_js, True))
        link_errors.extend(_validate_lab_links(script_path, lab_js))
        payload = render_lab_html(spec, css, dsp_js, ui_js, lab_js)
        out_path = OUT_DIR / spec["output"]
        prepared.append((spec, payload, out_path))

    if only_lab is None:
        link_errors.extend(_validate_array_lab_links())
        array_lab = OUT_DIR / "array-lab.html"
        if array_lab.is_file():
            lab_sources.append((str(array_lab.relative_to(ROOT)), array_lab.read_text(encoding="utf-8"), False))

    real_audio_errors, real_audio_summary = _validate_real_audio_assets(lab_sources)
    link_errors.extend(real_audio_errors)

    if link_errors:
        for err in link_errors:
            print(err, file=sys.stderr)
        return 1

    if not prepared:
        print("No lab scripts found under scripts/labs/", file=sys.stderr)
        return 1

    mismatches: list[str] = []
    for _spec, payload, out_path in prepared:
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

    if check:
        if mismatches:
            for item in mismatches:
                print(item, file=sys.stderr)
            print("Run `.venv/bin/python scripts/labs/build_labs.py` to regenerate.", file=sys.stderr)
            return 1
        print(
            f"Verified {len(prepared)} lab HTML bundle(s), chapter links, and {real_audio_summary}: byte-identical."
        )
    else:
        print(f"Validated {real_audio_summary}.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Read-only byte-identity check without writing files.")
    parser.add_argument("--lab", type=str, default=None, help="Optional single lab id (e.g. doa, aec, wpe, separation, tracking, pipeline).")
    args = parser.parse_args()
    return build_or_check(check=args.check, only_lab=args.lab)


if __name__ == "__main__":
    raise SystemExit(main())
