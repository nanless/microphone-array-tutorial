#!/usr/bin/env python3
"""Automated frontend & local-server quality gate for the bilingual tutorial site.

Checks (--ci, default):
1. i18n dictionary symmetry: `scripts/i18n/zh.json` vs `en.json` flattened keys & `{placeholder}`
   sets match 100%, and `en.json` contains zero CJK/fullwidth characters.
2. JavaScript syntax (`node --check`) across `scripts/inline_layout.js`,
   `scripts/site_assets/*.js`, `scripts/course_home/shared/home.js` (plus existing
   `scripts/course_home{,_en}/home.js`), and `scripts/labs/**/*.js`.
3. Static offline/security hygiene on `scripts/site_assets/*.js`: forbids external CDN URLs
   and raw inline `onclick=` handlers.
4. Generated bilingual asset index integrity & symmetry under `site/assets/` and
   `site_en/assets/` (`search_index`, `glossary`, `audio_index`).
5. Local static server HTTP integration check (when `scripts/serve_site.py` exists): spins up
   an ephemeral localhost port and verifies `206 Partial Content`, `416 Range Not Satisfiable`,
   and `403 Forbidden` path-traversal defense.

Optional (--browser):
   Runs headless browser zero-JS-error check when Playwright is installed and `site/index.html`
   is available; clearly reports SKIP otherwise without fabricating a pass.

Usage (from repository root):
    .venv/bin/python scripts/frontend_check.py --ci
    .venv/bin/python scripts/frontend_check.py --ci --require-all
    .venv/bin/python scripts/frontend_check.py --ci --browser
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import http.client
from http.server import ThreadingHTTPServer
import importlib.util
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

CJK_OR_FULLWIDTH_RE = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")
PLACEHOLDER_RE = re.compile(r"(?<!\{)\{([A-Za-z0-9_.-]+)\}(?!\})")
EXTERNAL_URL_RE = re.compile(r"https?://[^\s'\"`<>)]+", re.IGNORECASE)
EXTERNAL_CDN_HOST_RE = re.compile(
    r"https?://(?:[^/\s'\"`]+\.)?(?:"
    r"jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|"
    r"fonts\.gstatic\.com|ajax\.googleapis\.com|esm\.sh|skypack\.dev|"
    r"code\.jquery\.com|stackpath\.bootstrapcdn\.com|maxcdn\.bootstrapcdn\.com|"
    r"cdn\.bootcdn\.net|lib\.baomitu\.com|cdn\.staticfile\.org|"
    r"polyfill\.io|cdn\.tailwindcss\.com|cdn\.plot\.ly"
    r")\b",
    re.IGNORECASE,
)
RAW_ONCLICK_RE = re.compile(r"\bonclick\s*=", re.IGNORECASE)
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
JS_LINE_COMMENT_RE = re.compile(r"(^|[^:\\])//[^\n]*")


@dataclass
class CheckResult:
    name: str
    status: str  # "PASS", "FAIL", "SKIP"
    summary: str
    details: list[str] = field(default_factory=list)


def _strict_load_json(path: Path) -> Any:
    def _reject_dup(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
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

    def _reject_const(s: str) -> Any:
        raise ValueError(f"non-finite JSON constant: {s!r}")

    text = path.read_text(encoding="utf-8")
    return json.loads(
        text,
        object_pairs_hook=_reject_dup,
        parse_float=_finite_float,
        parse_constant=_reject_const,
    )


def _flatten_json(obj: Any, prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(obj, dict):
        if not obj and prefix:
            out[prefix] = obj
        for k, v in obj.items():
            full = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                out.update(_flatten_json(v, full))
            else:
                out[full] = v
    else:
        out[prefix] = obj
    return out


def _extract_placeholders(text: str) -> set[str]:
    return set(PLACEHOLDER_RE.findall(text))


def _strip_js_comments(source: str) -> str:
    """Remove JS block and line comments while preserving newlines for line reporting."""
    def _keep_newlines(match: re.Match[str]) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in match.group(0))

    no_block = JS_BLOCK_COMMENT_RE.sub(_keep_newlines, source)
    out_lines: list[str] = []
    for line in no_block.splitlines():
        # Strip // comments outside string literals (simple state machine)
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


def check_i18n(root: Path = ROOT, *, require_all: bool = False) -> CheckResult:
    i18n_dir = root / "scripts" / "i18n"
    zh_path = i18n_dir / "zh.json"
    en_path = i18n_dir / "en.json"

    if not i18n_dir.exists():
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "i18n_symmetry",
            status,
            "scripts/i18n/ directory not present yet",
        )
    if not zh_path.is_file() or not en_path.is_file():
        missing = [p.name for p in (zh_path, en_path) if not p.is_file()]
        return CheckResult(
            "i18n_symmetry",
            "FAIL",
            f"missing i18n file(s): {', '.join(missing)}",
        )

    errors: list[str] = []
    try:
        zh_raw = _strict_load_json(zh_path)
        en_raw = _strict_load_json(en_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return CheckResult("i18n_symmetry", "FAIL", f"invalid JSON: {exc}")

    if not isinstance(zh_raw, dict) or not isinstance(en_raw, dict):
        return CheckResult("i18n_symmetry", "FAIL", "i18n root must be a JSON object")

    zh_flat = _flatten_json(zh_raw)
    en_flat = _flatten_json(en_raw)

    zh_keys = set(zh_flat)
    en_keys = set(en_flat)
    missing_in_en = sorted(zh_keys - en_keys)
    extra_in_en = sorted(en_keys - zh_keys)
    if missing_in_en:
        errors.append(f"missing keys in en.json ({len(missing_in_en)}): {missing_in_en[:10]}")
    if extra_in_en:
        errors.append(f"extra keys in en.json ({len(extra_in_en)}): {extra_in_en[:10]}")

    for key in sorted(zh_keys & en_keys):
        z_val, e_val = zh_flat[key], en_flat[key]
        if isinstance(z_val, str) and isinstance(e_val, str):
            z_ph = _extract_placeholders(z_val)
            e_ph = _extract_placeholders(e_val)
            if z_ph != e_ph:
                errors.append(
                    f"placeholder mismatch at {key!r}: zh={sorted(z_ph)} vs en={sorted(e_ph)}"
                )
        elif type(z_val) is not type(e_val):
            errors.append(
                f"value type mismatch at {key!r}: zh={type(z_val).__name__} vs en={type(e_val).__name__}"
            )

    for key, val in sorted(en_flat.items()):
        if isinstance(val, str):
            m = CJK_OR_FULLWIDTH_RE.search(val)
            if m:
                errors.append(f"CJK/fullwidth char {m.group(0)!r} found in en.json key {key!r}")

    if errors:
        return CheckResult(
            "i18n_symmetry",
            "FAIL",
            f"{len(errors)} i18n violation(s) across {len(zh_keys)} keys",
            details=errors,
        )
    return CheckResult(
        "i18n_symmetry",
        "PASS",
        f"zh.json and en.json match ({len(zh_keys)} flattened keys, placeholders synced, 0 CJK in en.json)",
    )


def discover_js_files(root: Path = ROOT) -> list[Path]:
    candidates: list[Path] = []
    explicit = [
        root / "scripts" / "inline_layout.js",
        root / "scripts" / "course_home" / "shared" / "home.js",
        root / "scripts" / "course_home" / "home.js",
        root / "scripts" / "course_home_en" / "home.js",
    ]
    for p in explicit:
        if p.is_file():
            candidates.append(p)

    site_assets = root / "scripts" / "site_assets"
    if site_assets.is_dir():
        candidates.extend(sorted(site_assets.glob("*.js")))

    labs_dir = root / "scripts" / "labs"
    if labs_dir.is_dir():
        candidates.extend(sorted(labs_dir.rglob("*.js")))

    # Deduplicate preserving order
    seen: set[Path] = set()
    unique: list[Path] = []
    for p in candidates:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique


def check_js_syntax(root: Path = ROOT) -> CheckResult:
    js_files = discover_js_files(root)
    if not js_files:
        return CheckResult("js_syntax", "SKIP", "no target JS files found")

    node_bin = shutil.which("node")
    if not node_bin:
        return CheckResult("js_syntax", "FAIL", "node executable not found in PATH")

    failures: list[str] = []
    checked: list[str] = []
    for path in js_files:
        try:
            rel = path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            rel = str(path)
        checked.append(rel)
        proc = subprocess.run(
            [node_bin, "--check", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "syntax error").strip().splitlines()
            failures.append(f"{rel}: {' | '.join(err[:3])}")

    if failures:
        return CheckResult(
            "js_syntax",
            "FAIL",
            f"{len(failures)}/{len(js_files)} JS file(s) failed node --check",
            details=failures,
        )
    return CheckResult(
        "js_syntax",
        "PASS",
        f"node --check passed on {len(js_files)} JS file(s)",
        details=checked,
    )


def check_site_assets_security(root: Path = ROOT, *, require_all: bool = False) -> CheckResult:
    assets_dir = root / "scripts" / "site_assets"
    if not assets_dir.is_dir():
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "site_assets_hygiene",
            status,
            "scripts/site_assets/ directory not present yet",
        )

    js_files = sorted(assets_dir.glob("*.js"))
    if not js_files:
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "site_assets_hygiene",
            status,
            "no JS files under scripts/site_assets/",
        )

    violations: list[str] = []
    for path in js_files:
        try:
            rel = path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            rel = str(path)
        stripped = _strip_js_comments(path.read_text(encoding="utf-8"))
        for line_no, line in enumerate(stripped.splitlines(), start=1):
            for m in EXTERNAL_CDN_HOST_RE.finditer(line):
                violations.append(f"{rel}:{line_no}: forbidden external CDN URL {m.group(0)!r}")
            for m in EXTERNAL_URL_RE.finditer(line):
                url = m.group(0)
                if not EXTERNAL_CDN_HOST_RE.match(url):
                    # Also forbid any external http(s) asset loading URL (localhost/127.0.0.1 and own GitHub repo links excluded)
                    if not re.match(
                        r"https?://(?:(?:127\.0\.0\.1|localhost)(?:[:/]|$)|github\.com/nanless/microphone-array-tutorial(?:/|$))",
                        url,
                        re.I,
                    ):
                        violations.append(f"{rel}:{line_no}: external URL in runtime JS {url!r}")
            for m in RAW_ONCLICK_RE.finditer(line):
                violations.append(f"{rel}:{line_no}: forbidden raw inline handler {m.group(0)!r}")

    if violations:
        return CheckResult(
            "site_assets_hygiene",
            "FAIL",
            f"{len(violations)} static hygiene violation(s) in scripts/site_assets/*.js",
            details=violations,
        )
    return CheckResult(
        "site_assets_hygiene",
        "PASS",
        f"checked {len(js_files)} site_assets JS file(s): 0 external CDN/URLs, 0 raw onclick=",
    )


def _index_entry_count(payload: Any) -> int:
    if isinstance(payload, list):
        return len(payload)
    if isinstance(payload, dict):
        for key in ("items", "entries", "terms", "docs", "documents", "pages", "audio", "tracks", "groups"):
            val = payload.get(key)
            if isinstance(val, (list, dict)):
                return len(val)
        return len(payload)
    return 0


def _index_ids(payload: Any) -> set[str] | None:
    items = None
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        for key in ("items", "entries", "terms", "docs", "documents", "pages", "audio", "tracks", "groups"):
            if isinstance(payload.get(key), list):
                items = payload[key]
                break
    if not items or not all(isinstance(x, dict) for x in items):
        return None
    for id_key in ("id", "slug", "term_id", "key", "href", "page"):
        if all(id_key in x and isinstance(x[id_key], str) for x in items):
            normalized = set()
            for x in items:
                val = re.sub(r"#sec-u-[0-9a-f]+(?:-\d+)?$", "#sec-u", x[id_key])
                val = re.sub(r"^(sym|term)-[0-9a-f]+$", r"\1-hash", val)
                normalized.add(val)
            return normalized
    return None


def check_site_indices(root: Path = ROOT, *, require_all: bool = False) -> CheckResult:
    zh_dir = root / "site" / "assets"
    en_dir = root / "site_en" / "assets"

    if not zh_dir.is_dir() and not en_dir.is_dir():
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "site_indices",
            status,
            "site/assets/ and site_en/assets/ not generated yet",
        )
    if not zh_dir.is_dir() or not en_dir.is_dir():
        missing = "site/assets/" if not zh_dir.is_dir() else "site_en/assets/"
        return CheckResult("site_indices", "FAIL", f"asymmetric assets directory: missing {missing}")

    prefixes = ("search_index", "glossary", "audio_index")

    def _canonical_index_key(filename: str) -> str:
        return re.sub(r"_(?:zh|en)(?=\.json$)", "", filename)

    zh_files = {
        _canonical_index_key(p.name): p
        for p in sorted(zh_dir.glob("*.json"))
        if any(p.name.startswith(pref) for pref in prefixes)
    }
    en_files = {
        _canonical_index_key(p.name): p
        for p in sorted(en_dir.glob("*.json"))
        if any(p.name.startswith(pref) for pref in prefixes)
    }

    if not zh_files and not en_files:
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "site_indices",
            status,
            "no search_index/glossary/audio_index JSON files under site{,_en}/assets/",
        )

    errors: list[str] = []
    if set(zh_files) != set(en_files):
        only_zh = sorted(set(zh_files) - set(en_files))
        only_en = sorted(set(en_files) - set(zh_files))
        errors.append(f"index file mismatch: only_zh={only_zh}, only_en={only_en}")

    checked_names: list[str] = []
    for name in sorted(set(zh_files) & set(en_files)):
        try:
            zh_data = _strict_load_json(zh_files[name])
            en_data = _strict_load_json(en_files[name])
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: invalid strict JSON ({exc})")
            continue

        if type(zh_data) is not type(en_data):
            errors.append(
                f"{name}: root type mismatch zh={type(zh_data).__name__} vs en={type(en_data).__name__}"
            )
            continue

        zh_cnt = _index_entry_count(zh_data)
        en_cnt = _index_entry_count(en_data)
        if zh_cnt == 0 or en_cnt == 0:
            errors.append(f"{name}: empty index (zh={zh_cnt}, en={en_cnt})")
        elif zh_cnt != en_cnt:
            errors.append(f"{name}: bilingual count mismatch (zh={zh_cnt}, en={en_cnt})")

        zh_ids = _index_ids(zh_data)
        en_ids = _index_ids(en_data)
        if zh_ids is not None and en_ids is not None and zh_ids != en_ids:
            errors.append(
                f"{name}: bilingual ID set mismatch "
                f"(only_zh={sorted(zh_ids - en_ids)[:5]}, only_en={sorted(en_ids - zh_ids)[:5]})"
            )
        checked_names.append(f"{name} ({zh_cnt} items)")

    if errors:
        return CheckResult(
            "site_indices",
            "FAIL",
            f"{len(errors)} site index violation(s)",
            details=errors,
        )
    return CheckResult(
        "site_indices",
        "PASS",
        f"verified {len(checked_names)} bilingual asset index file(s): {', '.join(checked_names)}",
    )


def _start_serve_site_server(mod: Any, directory: Path) -> ThreadingHTTPServer:
    """Adapt to standard factory or handler exports from scripts/serve_site.py."""
    for factory_name in ("create_server", "make_server", "build_server"):
        factory = getattr(mod, factory_name, None)
        if callable(factory):
            try:
                return factory(directory=directory, host="127.0.0.1", port=0)
            except TypeError:
                try:
                    return factory(str(directory), ("127.0.0.1", 0))
                except TypeError:
                    return factory(directory, "127.0.0.1", 0)

    handler_cls = None
    for cls_name in (
        "RangeHTTPRequestHandler",
        "SiteHTTPRequestHandler",
        "SafeRangeHTTPRequestHandler",
        "Handler",
    ):
        cand = getattr(mod, cls_name, None)
        if isinstance(cand, type):
            handler_cls = cand
            break

    if handler_cls is None:
        raise RuntimeError(
            "scripts/serve_site.py exports neither create_server/make_server nor a known Handler class"
        )

    def _handler(*args: Any, **kwargs: Any) -> Any:
        return handler_cls(*args, directory=str(directory), **kwargs)

    return ThreadingHTTPServer(("127.0.0.1", 0), _handler)


def _raw_http_get(host: str, port: int, target: str, headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
    conn = http.client.HTTPConnection(host, port, timeout=5.0)
    try:
        conn.putrequest("GET", target, skip_accept_encoding=True)
        for k, v in (headers or {}).items():
            conn.putheader(k, v)
        conn.endheaders()
        resp = conn.getresponse()
        body = resp.read()
        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, resp_headers, body
    finally:
        conn.close()


def check_serve_site_http(root: Path = ROOT, *, require_all: bool = False) -> CheckResult:
    serve_path = root / "scripts" / "serve_site.py"
    if not serve_path.is_file():
        status = "FAIL" if require_all else "SKIP"
        return CheckResult(
            "serve_site_http",
            status,
            "scripts/serve_site.py not present yet",
        )

    spec = importlib.util.spec_from_file_location("_frontend_check_serve_site", serve_path)
    if spec is None or spec.loader is None:
        return CheckResult("serve_site_http", "FAIL", f"cannot load module spec from {serve_path}")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:
        return CheckResult("serve_site_http", "FAIL", f"failed importing serve_site.py: {exc}")

    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="frontend_check_srv_") as tmp:
        tmp_path = Path(tmp)
        serve_root = tmp_path / "public"
        serve_root.mkdir()
        payload = bytes(range(256)) * 4  # 1024 bytes
        (serve_root / "sample.bin").write_bytes(payload)
        (tmp_path / "secret.txt").write_text("TOP_SECRET_OUTSIDE_ROOT", encoding="utf-8")

        try:
            server = _start_serve_site_server(mod, serve_root)
        except Exception as exc:
            return CheckResult("serve_site_http", "FAIL", f"failed starting server: {exc}")

        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            host, port = server.server_address[:2]

            # 1. HTTP 206 Partial Content
            st206, hdr206, body206 = _raw_http_get(
                host, port, "/sample.bin", {"Range": "bytes=0-15"}
            )
            if st206 != 206:
                errors.append(f"Range bytes=0-15 expected HTTP 206, got {st206}")
            elif body206 != payload[:16]:
                errors.append(
                    f"Range bytes=0-15 body mismatch (len={len(body206)}, expected 16 exact bytes)"
                )
            content_range = hdr206.get("content-range", "")
            if st206 == 206 and not content_range.startswith(f"bytes 0-15/{len(payload)}"):
                errors.append(
                    f"Range bytes=0-15 unexpected Content-Range: {content_range!r}"
                )

            # 2. HTTP 416 Range Not Satisfiable
            st416, _hdr416, _body416 = _raw_http_get(
                host, port, "/sample.bin", {"Range": "bytes=999999-1000010"}
            )
            if st416 != 416:
                errors.append(f"Out-of-range request expected HTTP 416, got {st416}")

            # 3. HTTP 403 Path traversal defense
            for traversal_target in ("/../secret.txt", "/%2e%2e/secret.txt"):
                st403, _hdr403, body403 = _raw_http_get(host, port, traversal_target)
                if b"TOP_SECRET_OUTSIDE_ROOT" in body403:
                    errors.append(f"CRITICAL: path traversal leaked outside file via {traversal_target}")
                elif st403 != 403:
                    errors.append(
                        f"Path traversal {traversal_target} expected HTTP 403, got {st403}"
                    )
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3.0)

    if errors:
        return CheckResult(
            "serve_site_http",
            "FAIL",
            f"{len(errors)} HTTP server contract failure(s)",
            details=errors,
        )
    return CheckResult(
        "serve_site_http",
        "PASS",
        "verified HTTP 206 Partial Content, 416 Range Not Satisfiable, and 403 path-traversal defense",
    )


def check_browser_smoke(root: Path = ROOT) -> CheckResult:
    """Optional headless browser check verifying zero console/page JS errors."""
    site_index = root / "site" / "index.html"
    if not site_index.is_file():
        return CheckResult("browser_smoke", "SKIP", "site/index.html not built yet")

    try:
        from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]
    except ModuleNotFoundError:
        return CheckResult(
            "browser_smoke",
            "SKIP",
            "playwright is not installed in the active Python environment",
        )

    js_errors: list[str] = []
    urls = [site_index.resolve().as_uri()]
    en_index = root / "site_en" / "index.html"
    if en_index.is_file():
        urls.append(en_index.resolve().as_uri())

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                page.on("pageerror", lambda exc: js_errors.append(f"pageerror: {exc}"))
                page.on(
                    "console",
                    lambda msg: js_errors.append(f"console.error: {msg.text}")
                    if msg.type == "error"
                    else None,
                )
                for url in urls:
                    page.goto(url, wait_until="load", timeout=15000)
            finally:
                browser.close()
    except Exception as exc:
        return CheckResult("browser_smoke", "FAIL", f"headless browser run failed: {exc}")

    if js_errors:
        return CheckResult(
            "browser_smoke",
            "FAIL",
            f"{len(js_errors)} browser JS error(s)",
            details=js_errors,
        )
    return CheckResult(
        "browser_smoke",
        "PASS",
        f"zero JS errors across {len(urls)} local page(s) at 1440x900",
    )


def run_all_checks(
    root: Path = ROOT,
    *,
    run_ci: bool = True,
    run_browser: bool = False,
    require_all: bool = False,
) -> list[CheckResult]:
    results: list[CheckResult] = []
    if run_ci:
        results.append(check_i18n(root, require_all=require_all))
        results.append(check_js_syntax(root))
        results.append(check_site_assets_security(root, require_all=require_all))
        results.append(check_site_indices(root, require_all=require_all))
        results.append(check_serve_site_http(root, require_all=require_all))
    if run_browser:
        results.append(check_browser_smoke(root))
    return results


def print_results(results: list[CheckResult]) -> None:
    print("=== FRONTEND CHECK SUMMARY ===")
    for res in results:
        print(f"  [{res.status:<4}] {res.name:<22} | {res.summary}")
        if res.status == "FAIL":
            for detail in res.details:
                print(f"         - {detail}")
    passed = sum(r.status == "PASS" for r in results)
    skipped = sum(r.status == "SKIP" for r in results)
    failed = sum(r.status == "FAIL" for r in results)
    print(f"TOTAL: {passed} PASS, {skipped} SKIP, {failed} FAIL")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Automated frontend static, asset-index, and HTTP 206 quality gate."
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="Run static checks and HTTP 206/416/403 server checks (default when no mode is set).",
    )
    parser.add_argument(
        "--browser",
        action="store_true",
        help="Also run optional headless browser zero-JS-error smoke check.",
    )
    parser.add_argument(
        "--require-all",
        action="store_true",
        help="Treat not-yet-created optional directories/files as FAIL instead of SKIP.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Repository root directory to check (default: auto-detected repo root).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit strict UTF-8 JSON report.",
    )
    args = parser.parse_args(argv)

    run_ci = args.ci or not args.browser
    results = run_all_checks(
        args.root.resolve(),
        run_ci=run_ci,
        run_browser=args.browser,
        require_all=args.require_all,
    )

    if args.json:
        payload = {
            "schema_version": 1,
            "checks": [
                {
                    "name": r.name,
                    "status": r.status,
                    "summary": r.summary,
                    "details": r.details,
                }
                for r in results
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print_results(results)

    return 1 if any(r.status == "FAIL" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
