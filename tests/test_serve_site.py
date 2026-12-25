"""Unit and live HTTP integration tests for scripts/serve_site.py."""

from __future__ import annotations

import http.client
import os
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from scripts import serve_site

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_WAV_REL = "codes/chapters/ch01/audio/spatial_reference.wav"
SAMPLE_WAV_PATH = REPO_ROOT / SAMPLE_WAV_REL


class ParseByteRangeTests(unittest.TestCase):
    """覆盖 RFC 9110 §14.2 parse_byte_range 的全部合法、钳制、越界与非法语法边界。"""

    def test_valid_closed_ranges(self) -> None:
        self.assertEqual(serve_site.parse_byte_range("bytes=0-0", 100), (0, 0))
        self.assertEqual(serve_site.parse_byte_range("bytes=0-1023", 4096), (0, 1023))
        self.assertEqual(serve_site.parse_byte_range("bytes=50-99", 100), (50, 99))
        # end >= size 时按 RFC 9110 钳制到 size - 1
        self.assertEqual(serve_site.parse_byte_range("bytes=50-9999", 100), (50, 99))
        self.assertEqual(serve_site.parse_byte_range("bytes=0-100", 100), (0, 99))
        # 大小写与空白容错
        self.assertEqual(serve_site.parse_byte_range("  BYTES= 10 - 20  ", 100), (10, 20))

    def test_valid_open_ended_ranges(self) -> None:
        self.assertEqual(serve_site.parse_byte_range("bytes=0-", 100), (0, 99))
        self.assertEqual(serve_site.parse_byte_range("bytes=99-", 100), (99, 99))
        self.assertEqual(serve_site.parse_byte_range("bytes=1024-", 64044), (1024, 64043))

    def test_valid_suffix_ranges(self) -> None:
        self.assertEqual(serve_site.parse_byte_range("bytes=-1", 100), (99, 99))
        self.assertEqual(serve_site.parse_byte_range("bytes=-512", 64044), (63532, 64043))
        # suffix 大于等于文件大小时返回完整文件范围
        self.assertEqual(serve_site.parse_byte_range("bytes=-100", 100), (0, 99))
        self.assertEqual(serve_site.parse_byte_range("bytes=-500", 100), (0, 99))

    def test_unsatisfiable_ranges_raise_416_error(self) -> None:
        for header, size in [
            ("bytes=100-120", 100),
            ("bytes=100-", 100),
            ("bytes=99999999-", 64044),
            ("bytes=0-0", 0),
            ("bytes=0-", 0),
            ("bytes=-10", 0),
            ("bytes=-0", 100),
            ("bytes=-0", 0),
        ]:
            with self.subTest(header=header, size=size):
                with self.assertRaises(serve_site.UnsatisfiableRangeError):
                    serve_site.parse_byte_range(header, size)

    def test_syntactically_invalid_or_unsupported_headers_return_none(self) -> None:
        invalid_headers = [
            "",
            "   ",
            "items=0-10",
            "bytes",
            "bytes=",
            "bytes=-",
            "bytes=10",
            "bytes=1-2-3",
            "bytes=20-10",
            "bytes=0-10, 20-30",
            "bytes=abc-def",
            "bytes=0-abc",
            "bytes=-abc",
            "bytes=+1-5",
            "bytes=--5",
            "bytes=1.5-10",
            "bytes=０-５",  # 非 ASCII 全角数字
            None,
            123,
        ]
        for header in invalid_headers:
            with self.subTest(header=header):
                self.assertIsNone(serve_site.parse_byte_range(header, 100))  # type: ignore[arg-type]

    def test_negative_or_invalid_size_raises_value_error(self) -> None:
        for bad_size in (-1, -100, True, False, 1.5, "100"):
            with self.subTest(bad_size=bad_size):
                with self.assertRaises(ValueError):
                    serve_site.parse_byte_range("bytes=0-10", bad_size)  # type: ignore[arg-type]


class ServeSiteHTTPTests(unittest.TestCase):
    """启动真实随机端口本地服务器线程，端到端验证 Range、重定向、MIME 与安全边界。"""

    @classmethod
    def setUpClass(cls) -> None:
        assert SAMPLE_WAV_PATH.is_file(), f"Missing sample wav: {SAMPLE_WAV_PATH}"
        cls.wav_bytes = SAMPLE_WAV_PATH.read_bytes()
        cls.wav_size = len(cls.wav_bytes)

        cls.server = serve_site.create_server(
            root=REPO_ROOT,
            host="127.0.0.1",
            port=0,
            default_lang="zh",
            quiet=True,
        )
        cls.host, cls.port = cls.server.server_address[:2]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def _request(
        self,
        method: str,
        target: str,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        conn = http.client.HTTPConnection(self.host, self.port, timeout=10)
        try:
            conn.request(method, target, headers=headers or {})
            resp = conn.getresponse()
            body = resp.read()
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, resp_headers, body
        finally:
            conn.close()

    def test_root_redirects_to_zh_site(self) -> None:
        status, headers, body = self._request("GET", "/")
        self.assertEqual(status, 302)
        self.assertEqual(headers.get("location"), "/site/")
        self.assertEqual(body, b"")

        # 保留查询参数且 HEAD 一致返回 302
        status, headers, body = self._request("HEAD", "/?chapter=ch01")
        self.assertEqual(status, 302)
        self.assertEqual(headers.get("location"), "/site/?chapter=ch01")
        self.assertEqual(body, b"")

    def test_root_redirects_to_en_site_when_lang_en(self) -> None:
        en_server = serve_site.create_server(
            root=REPO_ROOT,
            host="127.0.0.1",
            port=0,
            default_lang="en",
            quiet=True,
        )
        en_host, en_port = en_server.server_address[:2]
        en_thread = threading.Thread(target=en_server.serve_forever, daemon=True)
        en_thread.start()
        try:
            conn = http.client.HTTPConnection(en_host, en_port, timeout=10)
            try:
                conn.request("GET", "/")
                resp = conn.getresponse()
                body = resp.read()
                self.assertEqual(resp.status, 302)
                self.assertEqual(resp.getheader("Location"), "/site_en/")
                self.assertEqual(body, b"")
            finally:
                conn.close()
        finally:
            en_server.shutdown()
            en_server.server_close()
            en_thread.join(timeout=5)

    def test_wav_full_get_and_head(self) -> None:
        url = f"/{SAMPLE_WAV_REL}"
        status, headers, body = self._request("GET", url)
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("accept-ranges"), "bytes")
        self.assertEqual(headers.get("content-type"), "audio/wav")
        self.assertEqual(int(headers["content-length"]), self.wav_size)
        self.assertEqual(body, self.wav_bytes)

        head_status, head_headers, head_body = self._request("HEAD", url)
        self.assertEqual(head_status, 200)
        self.assertEqual(head_headers.get("accept-ranges"), "bytes")
        self.assertEqual(head_headers.get("content-type"), "audio/wav")
        self.assertEqual(int(head_headers["content-length"]), self.wav_size)
        self.assertEqual(head_body, b"")

    def test_wav_range_closed_open_suffix_and_head(self) -> None:
        url = f"/{SAMPLE_WAV_REL}"

        # 1. bytes=0-1023 -> 206 且精确 1024 字节匹配源文件
        status, headers, body = self._request("GET", url, {"Range": "bytes=0-1023"})
        self.assertEqual(status, 206)
        self.assertEqual(headers.get("accept-ranges"), "bytes")
        self.assertEqual(headers.get("content-type"), "audio/wav")
        self.assertEqual(headers.get("content-range"), f"bytes 0-1023/{self.wav_size}")
        self.assertEqual(int(headers["content-length"]), 1024)
        self.assertEqual(len(body), 1024)
        self.assertEqual(body, self.wav_bytes[:1024])

        # 2. bytes=1024- -> 206 至末尾
        status, headers, body = self._request("GET", url, {"Range": "bytes=1024-"})
        expected_tail = self.wav_bytes[1024:]
        self.assertEqual(status, 206)
        self.assertEqual(
            headers.get("content-range"), f"bytes 1024-{self.wav_size - 1}/{self.wav_size}"
        )
        self.assertEqual(int(headers["content-length"]), len(expected_tail))
        self.assertEqual(body, expected_tail)

        # 3. bytes=-512 -> 206 末尾 512 字节
        status, headers, body = self._request("GET", url, {"Range": "bytes=-512"})
        expected_suffix = self.wav_bytes[-512:]
        self.assertEqual(status, 206)
        self.assertEqual(
            headers.get("content-range"),
            f"bytes {self.wav_size - 512}-{self.wav_size - 1}/{self.wav_size}",
        )
        self.assertEqual(int(headers["content-length"]), 512)
        self.assertEqual(body, expected_suffix)

        # 4. HEAD 带 Range -> 206 响应头但无正文
        status, headers, body = self._request("HEAD", url, {"Range": "bytes=0-1023"})
        self.assertEqual(status, 206)
        self.assertEqual(headers.get("content-range"), f"bytes 0-1023/{self.wav_size}")
        self.assertEqual(int(headers["content-length"]), 1024)
        self.assertEqual(body, b"")

        # 5. 非法 Range 语法 -> 忽略并返回 200 完整文件
        status, headers, body = self._request("GET", url, {"Range": "items=0-10"})
        self.assertEqual(status, 200)
        self.assertEqual(len(body), self.wav_size)

    def test_wav_range_out_of_bounds_returns_416(self) -> None:
        url = f"/{SAMPLE_WAV_REL}"
        status, headers, body = self._request("GET", url, {"Range": "bytes=99999999-"})
        self.assertEqual(status, 416)
        self.assertEqual(headers.get("content-range"), f"bytes */{self.wav_size}")
        self.assertEqual(headers.get("accept-ranges"), "bytes")
        self.assertEqual(int(headers["content-length"]), 0)
        self.assertEqual(body, b"")

    def test_multi_chunk_streaming_exceeding_64kib(self) -> None:
        # spatial_array.wav 超过 64 KiB，验证多块流式读取与跨块 Range 切片完全逐字节一致
        large_rel = "codes/chapters/ch01/audio/spatial_array.wav"
        large_bytes = (REPO_ROOT / large_rel).read_bytes()
        self.assertGreater(len(large_bytes), serve_site.CHUNK_SIZE)

        status, headers, body = self._request("GET", f"/{large_rel}")
        self.assertEqual(status, 200)
        self.assertEqual(int(headers["content-length"]), len(large_bytes))
        self.assertEqual(body, large_bytes)

        # 跨越 64 KiB 分块边界的 Range 切片
        start, end = 60000, 75000
        status, headers, body = self._request(
            "GET", f"/{large_rel}", {"Range": f"bytes={start}-{end}"}
        )
        self.assertEqual(status, 206)
        self.assertEqual(headers.get("content-range"), f"bytes {start}-{end}/{len(large_bytes)}")
        self.assertEqual(int(headers["content-length"]), end - start + 1)
        self.assertEqual(body, large_bytes[start : end + 1])

    def test_security_boundaries_return_403_or_400(self) -> None:
        forbidden_paths = [
            "/../",
            "/../README.md",
            "/site/../../README.md",
            "/%2e%2e/README.md",
            "/site/%2e%2e/%2e%2e/README.md",
            "/.git/HEAD",
            "/.git",
            "/.venv/pyvenv.cfg",
            "/site/.DS_Store",
            "/scripts/serve_site.py",
            "/scripts/serve_site.py?raw=1",
            # 目录无 index.html 默认禁止列举
            "/scripts/",
            "/codes/chapters/ch01/audio/",
        ]
        for path in forbidden_paths:
            with self.subTest(path=path):
                status, _, _ = self._request("GET", path)
                self.assertEqual(status, 403, f"Expected 403 for {path}, got {status}")

        # 防止 //site 被解析为外部域开放重定向
        status, headers, _ = self._request("GET", "//site")
        self.assertEqual(status, 301)
        self.assertEqual(headers.get("location"), "/site/")

        # NUL 字节返回 400
        status, _, _ = self._request("GET", "/site/index.html%00.png")
        self.assertEqual(status, 400)

    def test_explicit_mime_types_and_site_topology(self) -> None:
        # 真实站点 HTML、JS、MD、PY、JSON 等 MIME 映射
        checks = [
            ("/site/", "text/html; charset=utf-8"),
            ("/site_en/", "text/html; charset=utf-8"),
            ("/scripts/vendor/mathjax-3.2.2/tex-mml-chtml.js", "application/javascript; charset=utf-8"),
            ("/assets/readme/lab/export-lab.mjs", "application/javascript; charset=utf-8"),
            ("/assets/readme/lab/array-lab.html", "text/html; charset=utf-8"),
            ("/README.md", "text/plain; charset=utf-8"),
            ("/scripts/chapter_numbering.json", "application/json; charset=utf-8"),
            ("/scripts/language_bars.py", "text/plain; charset=utf-8"),
        ]
        for path, expected_mime in checks:
            with self.subTest(path=path):
                status, headers, _ = self._request("HEAD", path)
                self.assertEqual(status, 200, f"Expected 200 for {path}, got {status}")
                self.assertEqual(headers.get("content-type"), expected_mime)

        # 验证所有显式 MIME 映射表项均满足要求
        required_mimes = {
            ".html": "text/html; charset=utf-8",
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
        }
        for ext, expected in required_mimes.items():
            self.assertEqual(serve_site.EXPLICIT_MIME_TYPES.get(ext), expected)

    def test_directory_trailing_slash_redirect_and_symlink_escape_blocked(self) -> None:
        # /site 无尾斜杠时 301 到 /site/
        status, headers, _ = self._request("GET", "/site")
        self.assertEqual(status, 301)
        self.assertEqual(headers.get("location"), "/site/")

        # 在隔离临时目录内测试符号链接逃逸和隐藏目标指向拦截
        with tempfile.TemporaryDirectory() as outer_str:
            outer = Path(outer_str)
            serve_root = outer / "root"
            serve_root.mkdir()
            secret = outer / "secret.txt"
            secret.write_text("top-secret", encoding="utf-8")
            (serve_root / "ok.css").write_text("body {}", encoding="utf-8")
            (serve_root / ".hidden.txt").write_text("hidden", encoding="utf-8")
            os.symlink(secret, serve_root / "escape_link.txt")
            os.symlink(serve_root / ".hidden.txt", serve_root / "link_to_hidden.txt")

            srv = serve_site.create_server(
                root=serve_root, host="127.0.0.1", port=0, default_lang="zh", quiet=True
            )
            host, port = srv.server_address[:2]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                for path, expected in [
                    ("/ok.css", 200),
                    ("/escape_link.txt", 403),
                    ("/link_to_hidden.txt", 403),
                    ("/.hidden.txt", 403),
                ]:
                    conn = http.client.HTTPConnection(host, port, timeout=10)
                    try:
                        conn.request("GET", path)
                        resp = conn.getresponse()
                        resp.read()
                        self.assertEqual(resp.status, expected, f"path={path}")
                        if path == "/ok.css":
                            self.assertEqual(resp.getheader("Content-Type"), "text/css; charset=utf-8")
                    finally:
                        conn.close()
            finally:
                srv.shutdown()
                srv.server_close()
                t.join(timeout=5)

    def test_client_disconnect_mid_stream_is_silent(self) -> None:
        # 模拟客户端在接收音频中途突然断开连接，服务器应静默处理并保持存活
        sock = socket.create_connection((self.host, self.port), timeout=5)
        try:
            req = (
                f"GET /{SAMPLE_WAV_REL} HTTP/1.1\r\n"
                f"Host: {self.host}:{self.port}\r\n"
                "Connection: close\r\n\r\n"
            ).encode("ascii")
            sock.sendall(req)
            sock.recv(64)
        finally:
            sock.close()

        # 服务器后续请求依然正常响应
        status, _, _ = self._request("HEAD", f"/{SAMPLE_WAV_REL}")
        self.assertEqual(status, 200)

    def test_create_server_validation_and_cli_defaults(self) -> None:
        with self.assertRaises(ValueError):
            serve_site.create_server(root=REPO_ROOT, host="127.0.0.1", port=0, default_lang="fr")

        with self.assertRaises(FileNotFoundError):
            serve_site.create_server(
                root=REPO_ROOT / "nonexistent_dir_for_test", host="127.0.0.1", port=0
            )

        parser = serve_site.build_arg_parser()
        args = parser.parse_args([])
        self.assertEqual(Path(args.root).resolve(), REPO_ROOT.resolve())
        self.assertEqual(args.bind, "127.0.0.1")
        self.assertEqual(args.port, 8000)
        self.assertEqual(args.lang, "zh")
        self.assertFalse(args.open_browser)

        with mock.patch("scripts.serve_site.webbrowser.open") as mock_open:
            self.assertEqual(
                serve_site._browser_url("127.0.0.1", 8000, "zh"),
                "http://127.0.0.1:8000/site/",
            )
            self.assertEqual(
                serve_site._browser_url("0.0.0.0", 8080, "en"),
                "http://127.0.0.1:8080/site_en/",
            )
            mock_open.assert_not_called()


if __name__ == "__main__":
    unittest.main()
