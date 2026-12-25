#!/usr/bin/env python3
"""本地静态预览服务器（零第三方依赖，完整支持 RFC 9110 §14.2 HTTP 206 Range）。

用途：
    为《麦克风阵列信号处理：从入门到工业实践》中英双语静态站点、交互实验与音频试听
    提供零第三方依赖的本地 HTTP 预览服务。默认以仓库根目录作为服务根，使
    `/site/`、`/site_en/`、`/figures/`、`/figures_en/`、`/scripts/vendor/mathjax-3.2.2/`、
    `/assets/readme/lab/` 与 `/codes/chapters/` 的相对路径与 GitHub Pages 拓扑完全一致。

启动方式：
    # 默认监听 127.0.0.1:8000，根路径 `/` 302 跳转至 `/site/`
    .venv/bin/python scripts/serve_site.py

    # 英文站点入口并自动打开浏览器
    .venv/bin/python scripts/serve_site.py --lang en --open

    # 自定义监听地址、端口与根目录
    .venv/bin/python scripts/serve_site.py --bind 127.0.0.1 --port 8080 --root /path/to/repo
"""

from __future__ import annotations

import argparse
import errno
import functools
import os
import posixpath
import stat
import sys
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import BinaryIO

CHUNK_SIZE = 64 * 1024  # 64 KiB 流式分块传输大小
_SCRIPT_PATH = Path(__file__).resolve()
DEFAULT_ROOT = _SCRIPT_PATH.parent.parent

LANG_REDIRECT_TARGETS: dict[str, str] = {
    "zh": "/site/",
    "en": "/site_en/",
}

EXPLICIT_MIME_TYPES: dict[str, str] = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webp": "image/webp",
    ".wav": "audio/wav",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".py": "text/plain; charset=utf-8",
    ".md": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".ico": "image/x-icon",
    ".pdf": "application/pdf",
    ".mp3": "audio/mpeg",
    ".ogg": "audio/ogg",
    ".opus": "audio/opus",
    ".m4a": "audio/mp4",
    ".flac": "audio/flac",
}


class UnsatisfiableRangeError(ValueError):
    """语法合法但无法针对目标文件大小满足的字节范围请求异常（对应 HTTP 416）。"""


class _InvalidPathError(ValueError):
    """请求路径包含非法字符（例如 NUL 字节）时抛出（对应 HTTP 400）。"""


class _PathTraversalError(PermissionError):
    """请求路径触发目录穿越、隐藏路径或受保护文件访问拦截时抛出（对应 HTTP 403）。"""


class _PathResolutionError(OSError):
    """文件系统解析请求路径失败（如符号链接循环）时抛出（对应 HTTP 404）。"""


def _is_same_as_script(candidate: Path) -> bool:
    """判断路径是否指向本服务脚本自身（兼容大小写不敏感文件系统与硬链接）。"""
    if candidate == _SCRIPT_PATH:
        return True
    try:
        return (
            candidate.exists()
            and _SCRIPT_PATH.exists()
            and os.path.samefile(candidate, _SCRIPT_PATH)
        )
    except OSError:
        return False


def parse_byte_range(header: str, size: int) -> tuple[int, int] | None:
    """按 RFC 9110 §14.2 解析单区间 HTTP ``Range`` 头为闭区间 ``(start, end)``。

    支持以下标准字节范围形式：
        - ``bytes=start-end``（闭合区间，``end >= size`` 时自动钳制到 ``size - 1``）
        - ``bytes=start-``（开放后缀区间，直至文件末尾）
        - ``bytes=-suffix``（末尾 ``suffix`` 字节，``suffix >= size`` 时从 ``0`` 开始）

    参数：
        header: HTTP ``Range`` 请求头原始字符串。
        size: 目标文件总字节数（非负整数）。

    返回：
        钳制到 ``[0, size - 1]`` 的闭区间 ``(start, end)``；若请求头语法无效、
        单位不是 ``bytes``、或包含多区间（含逗号），则返回 ``None``（调用方应忽略
        ``Range`` 并按 HTTP 200 返回完整文件）。

    异常：
        ValueError: 当 ``size`` 为负数或非整数时抛出。
        UnsatisfiableRangeError: 当范围语法合法但对当前 ``size`` 不可满足时抛出
            （调用方应返回 HTTP 416 Range Not Satisfiable）。
    """
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError(f"size must be a non-negative integer, got {size!r}")

    if not isinstance(header, str):
        return None

    raw = header.strip()
    if len(raw) < 6 or raw[:6].lower() != "bytes=":
        return None

    spec = raw[6:].strip()
    if not spec or "," in spec or "-" not in spec:
        return None

    start_str, _, end_str = spec.partition("-")
    if "-" in end_str:
        return None

    start_str = start_str.strip()
    end_str = end_str.strip()

    if not start_str and not end_str:
        return None

    if not start_str:
        # 后缀区间：bytes=-suffix
        if not (end_str.isascii() and end_str.isdigit()):
            return None
        suffix = int(end_str)
        if size == 0 or suffix <= 0:
            raise UnsatisfiableRangeError(
                f"Unsatisfiable suffix byte range {header!r} for file size {size}"
            )
        start = max(0, size - suffix)
        end = size - 1
        return start, end

    if not (start_str.isascii() and start_str.isdigit()):
        return None
    start = int(start_str)

    if not end_str:
        # 开放区间：bytes=start-
        if size == 0 or start >= size:
            raise UnsatisfiableRangeError(f"Range start {start} >= file size {size}")
        return start, size - 1

    # 显式闭合区间：bytes=start-end
    if not (end_str.isascii() and end_str.isdigit()):
        return None
    end = int(end_str)
    if end < start:
        return None
    if size == 0 or start >= size:
        raise UnsatisfiableRangeError(f"Range start {start} >= file size {size}")
    if end >= size:
        end = size - 1
    return start, end


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    """支持地址快速复用与守护工作线程的多线程 HTTP 服务器。"""

    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64

    serve_root: Path
    default_lang: str


class RangeSiteRequestHandler(SimpleHTTPRequestHandler):
    """支持 RFC 9110 §14.2 206 Partial Content 与严格路径隔离的静态文件处理器。"""

    timeout = 30

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        **EXPLICIT_MIME_TYPES,
    }

    allow_dir_listing: bool = False
    default_lang: str = "zh"
    quiet: bool = False

    def __init__(
        self,
        *args,
        directory: str | None = None,
        default_lang: str | None = None,
        allow_dir_listing: bool | None = None,
        quiet: bool | None = None,
        **kwargs,
    ):
        root = Path(directory or DEFAULT_ROOT).resolve()
        lang = self.default_lang if default_lang is None else default_lang
        if lang not in LANG_REDIRECT_TARGETS:
            raise ValueError(
                f"Unsupported default_lang {lang!r}; expected one of {sorted(LANG_REDIRECT_TARGETS)}"
            )
        self._serve_root = root
        self._default_lang = lang
        self._allow_dir_listing = (
            self.allow_dir_listing if allow_dir_listing is None else allow_dir_listing
        )
        self._quiet = self.quiet if quiet is None else quiet
        self._byte_range: tuple[int, int] | None = None
        super().__init__(*args, directory=str(root), **kwargs)

    def log_message(self, format: str, *args) -> None:
        if self._quiet:
            return
        super().log_message(format, *args)

    def guess_type(self, path: str) -> str:
        _, ext = posixpath.splitext(str(path))
        explicit = EXPLICIT_MIME_TYPES.get(ext.lower())
        if explicit is not None:
            return explicit
        return super().guess_type(path)

    def _validate_and_resolve(self, candidate: Path, original_request: str) -> Path:
        try:
            resolved = candidate.resolve()
        except ValueError as exc:
            raise _InvalidPathError(f"Invalid filesystem path: {original_request!r}") from exc
        except (RuntimeError, OSError) as exc:
            if isinstance(exc, OSError) and exc.errno in (errno.EACCES, errno.EPERM):
                raise _PathTraversalError(
                    f"Permission denied resolving path: {original_request!r}"
                ) from exc
            raise _PathResolutionError(
                f"Unable to resolve path: {original_request!r}"
            ) from exc

        if not resolved.is_relative_to(self._serve_root):
            raise _PathTraversalError(f"Path escapes serve root: {original_request!r}")

        rel_parts = resolved.relative_to(self._serve_root).parts
        if any(part.startswith(".") for part in rel_parts):
            raise _PathTraversalError(f"Resolved hidden path is forbidden: {original_request!r}")

        if _is_same_as_script(resolved):
            raise _PathTraversalError(f"Access to server script is forbidden: {original_request!r}")

        return resolved

    def translate_path(self, path: str) -> str:
        if "\x00" in path:
            raise _InvalidPathError(f"NUL byte in request path: {path!r}")

        raw_url_path = path.split("?", 1)[0].split("#", 1)[0]
        decoded_path = urllib.parse.unquote(raw_url_path)
        if "\x00" in raw_url_path or "\x00" in decoded_path:
            raise _InvalidPathError(f"NUL byte in decoded request path: {path!r}")

        segments = decoded_path.replace("\\", "/").split("/")
        if any(seg == ".." for seg in segments):
            raise _PathTraversalError(f"Parent directory traversal segment in path: {path!r}")
        if any(seg.startswith(".") and seg not in (".", "..") for seg in segments):
            raise _PathTraversalError(f"Hidden path segment is forbidden: {path!r}")

        clean_segments = [seg for seg in segments if seg and seg != "."]
        candidate = self._serve_root.joinpath(*clean_segments) if clean_segments else self._serve_root
        resolved = self._validate_and_resolve(candidate, path)
        return str(resolved)

    def _send_range_not_satisfiable(self, file_size: int) -> None:
        self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
        self.send_header("Content-Range", f"bytes */{file_size}")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send_root_redirect(self, query: str) -> None:
        target = LANG_REDIRECT_TARGETS[self._default_lang]
        location = f"{target}?{query}" if query else target
        self.send_response(HTTPStatus.FOUND)
        self.send_header("Location", location)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", "0")
        self.end_headers()

    @staticmethod
    def _split_request_target(target: str) -> tuple[str, str]:
        """提取原始 URL 路径与查询串，避免 ``//host`` 被 ``urlsplit`` 误拆为 netloc。"""
        without_frag = target.split("#", 1)[0]
        raw_path, sep, query = without_frag.partition("?")
        return raw_path, (query if sep else "")

    def send_head(self) -> BinaryIO | None:
        self._byte_range = None

        if "\x00" in self.path:
            self.send_error(HTTPStatus.BAD_REQUEST, "Bad Request")
            return None

        raw_path, query = self._split_request_target(self.path)
        decoded_url_path = urllib.parse.unquote(raw_path)
        if "\x00" in decoded_url_path:
            self.send_error(HTTPStatus.BAD_REQUEST, "Bad Request")
            return None

        if raw_path == "/":
            self._send_root_redirect(query)
            return None

        try:
            path = self.translate_path(self.path)
        except _InvalidPathError:
            self.send_error(HTTPStatus.BAD_REQUEST, "Bad Request")
            return None
        except _PathTraversalError:
            self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
            return None
        except _PathResolutionError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        served_from_dir = False
        if os.path.isdir(path):
            if not raw_path.endswith("/"):
                self.send_response(HTTPStatus.MOVED_PERMANENTLY)
                stripped = raw_path.lstrip("/")
                clean_path = f"/{stripped}/" if stripped else "/"
                new_url = f"{clean_path}?{query}" if query else clean_path
                self.send_header("Location", new_url)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None

            for index_name in ("index.html", "index.htm"):
                try:
                    candidate = self._validate_and_resolve(
                        Path(path, index_name), f"{self.path}{index_name}"
                    )
                except _InvalidPathError:
                    self.send_error(HTTPStatus.BAD_REQUEST, "Bad Request")
                    return None
                except _PathTraversalError:
                    self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                    return None
                except _PathResolutionError:
                    self.send_error(HTTPStatus.NOT_FOUND, "File not found")
                    return None
                if candidate.is_file():
                    path = str(candidate)
                    served_from_dir = True
                    break
            else:
                if self._allow_dir_listing:
                    return self.list_directory(path)
                self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                return None

        if not served_from_dir and raw_path.endswith("/"):
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        ctype = self.guess_type(path)
        try:
            f = open(path, "rb")
        except OSError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        try:
            fs = os.fstat(f.fileno())
            if not stat.S_ISREG(fs.st_mode):
                f.close()
                self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                return None

            file_size = fs.st_size
            range_header = self.headers.get("Range")

            if range_header is not None:
                try:
                    parsed_range = parse_byte_range(range_header, file_size)
                except UnsatisfiableRangeError:
                    f.close()
                    self._send_range_not_satisfiable(file_size)
                    return None

                if parsed_range is not None:
                    start, end = parsed_range
                    content_length = end - start + 1
                    self._byte_range = (start, end)
                    self.send_response(HTTPStatus.PARTIAL_CONTENT)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                    self.send_header("Content-Length", str(content_length))
                    self.send_header("Last-Modified", self.date_time_string(fs.st_mtime))
                    self.end_headers()
                    return f

            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(file_size))
            self.send_header("Last-Modified", self.date_time_string(fs.st_mtime))
            self.end_headers()
            return f
        except Exception:
            f.close()
            raise

    def _stream_file(self, source: BinaryIO) -> None:
        if self._byte_range is not None:
            start, end = self._byte_range
            remaining = end - start + 1
            source.seek(start)
            while remaining > 0:
                chunk = source.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)
            return

        while True:
            chunk = source.read(CHUNK_SIZE)
            if not chunk:
                break
            self.wfile.write(chunk)

    def do_GET(self) -> None:
        f = None
        try:
            f = self.send_head()
            if f is not None:
                self._stream_file(f)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
            return
        except OSError as exc:
            if exc.errno in (errno.EPIPE, errno.ECONNRESET, errno.ECONNABORTED):
                return
            raise
        finally:
            if f is not None:
                f.close()

    def do_HEAD(self) -> None:
        f = None
        try:
            f = self.send_head()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
            return
        except OSError as exc:
            if exc.errno in (errno.EPIPE, errno.ECONNRESET, errno.ECONNABORTED):
                return
            raise
        finally:
            if f is not None:
                f.close()

    def handle(self) -> None:
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
            return
        except OSError as exc:
            if exc.errno in (errno.EPIPE, errno.ECONNRESET, errno.ECONNABORTED):
                return
            raise


def create_server(
    root: str | os.PathLike[str] = DEFAULT_ROOT,
    host: str = "127.0.0.1",
    port: int = 8000,
    default_lang: str = "zh",
    *,
    allow_dir_listing: bool = False,
    quiet: bool = False,
) -> ReusableThreadingHTTPServer:
    """创建并绑定本地静态预览服务器实例。

    参数：
        root: 静态文件根目录，默认仓库根目录。
        host: 监听主机地址，默认 ``127.0.0.1``。
        port: 监听端口，传 ``0`` 由操作系统分配空闲端口。
        default_lang: 根路径 ``/`` 重定向目标语言，仅支持 ``"zh"``（``/site/``）或
            ``"en"``（``/site_en/``）。
        allow_dir_listing: 目录下无 ``index.html`` 时是否允许目录列举，默认禁止（403）。
        quiet: 是否静默请求访问日志，默认输出。

    返回：
        已绑定地址的 ``ReusableThreadingHTTPServer`` 实例。
    """
    if default_lang not in LANG_REDIRECT_TARGETS:
        raise ValueError(
            f"Unsupported default_lang {default_lang!r}; expected one of {sorted(LANG_REDIRECT_TARGETS)}"
        )

    serve_root = Path(root).resolve()
    if not serve_root.is_dir():
        raise FileNotFoundError(f"Serve root directory does not exist: {serve_root}")

    handler_cls = functools.partial(
        RangeSiteRequestHandler,
        directory=str(serve_root),
        default_lang=default_lang,
        allow_dir_listing=allow_dir_listing,
        quiet=quiet,
    )
    httpd = ReusableThreadingHTTPServer((host, port), handler_cls)
    httpd.serve_root = serve_root
    httpd.default_lang = default_lang
    return httpd


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "本地多线程静态站点预览服务器（支持 RFC 9110 §14.2 HTTP 206 Partial Content）。"
        )
    )
    parser.add_argument(
        "--root",
        "-d",
        "--directory",
        dest="root",
        default=str(DEFAULT_ROOT),
        help=f"静态文件根目录（默认仓库根目录：{DEFAULT_ROOT}）",
    )
    parser.add_argument(
        "--bind",
        "--host",
        dest="bind",
        default="127.0.0.1",
        help="绑定监听地址（默认：127.0.0.1）",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="监听端口（默认：8000，设为 0 自动分配随机空闲端口）",
    )
    parser.add_argument(
        "--lang",
        choices=tuple(LANG_REDIRECT_TARGETS.keys()),
        default="zh",
        help="根路径 / 的 302 默认跳转语言：zh -> /site/，en -> /site_en/（默认：zh）",
    )
    parser.add_argument(
        "--open",
        dest="open_browser",
        action="store_true",
        default=False,
        help="启动后自动在系统默认浏览器中打开预览地址",
    )
    parser.add_argument(
        "--allow-dir-listing",
        action="store_true",
        default=False,
        help="目录下缺少 index.html/index.htm 时允许目录列举（默认关闭，返回 403）",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        default=False,
        help="静默请求访问日志",
    )
    return parser


def _browser_url(host: str, port: int, default_lang: str) -> str:
    display_host = "127.0.0.1" if host in ("0.0.0.0", "", "::") else host
    if ":" in display_host and not display_host.startswith("["):
        display_host = f"[{display_host}]"
    target = LANG_REDIRECT_TARGETS[default_lang]
    return f"http://{display_host}:{port}{target}"


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    try:
        httpd = create_server(
            root=args.root,
            host=args.bind,
            port=args.port,
            default_lang=args.lang,
            allow_dir_listing=args.allow_dir_listing,
            quiet=args.quiet,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    with httpd:
        host, port = httpd.server_address[:2]
        target = LANG_REDIRECT_TARGETS[args.lang]
        root_url = f"http://{host}:{port}/"
        preview_url = _browser_url(host, port, args.lang)
        print(
            f"Serving {httpd.serve_root} at {root_url} "
            f"(302 -> {target}, HTTP 206 Range enabled)",
            flush=True,
        )
        if args.open_browser:
            try:
                webbrowser.open(preview_url)
            except Exception as exc:
                print(f"Warning: failed to open browser for {preview_url}: {exc}", file=sys.stderr)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
