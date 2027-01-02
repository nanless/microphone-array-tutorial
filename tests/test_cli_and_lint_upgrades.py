"""Regression and contract tests for Phase 0 upgrades:
- scripts/style_lint.py (EN rules, --layer1-audit, --max-no-fig-gap, --figures-audit)
- codes/chapters/ch00/quickstart_two_mic.py (GCC-PHAT + DSB zero-setup demo)
- codes/chapters/ch00/cli_summary.py (dual-track human summary & strict JSON CLI)
- scripts/frontend_check.py (i18n, JS syntax, security hygiene, indices, HTTP 206/416/403)
"""
from __future__ import annotations

import contextlib
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import wave
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from codes.chapters.ch00 import cli_summary, quickstart_two_mic
from scripts import frontend_check, style_lint


class TestStyleLintUpgrades(unittest.TestCase):
    def test_en_soft_warnings_without_false_hard_fails(self):
        sample = (
            "Obviously, the steering vector matches the arrival direction. "
            "It follows immediately that the phase aligns trivially. "
            "Clearly, the peak sharpens when bandwidth grows. "
            "You must never ignore clock drift, and it is strictly forbidden to skip calibration. "
            "This clause explains the gain (using an outer note (with an inner prose aside)) cleanly.\n\n"
            "Safe academic references (Eq. (0-6)) and subfigures (Figure 5(b)) or groups (SO(3)) "
            "can see more clearly without triggering false alarms.\n"
        )
        rep = style_lint.lint_text(sample, "chapters_en/sample.md", english=True)
        self.assertEqual(rep.hard_fails, [])
        self.assertGreaterEqual(rep.soft_counts["speedrun"], 4)
        self.assertEqual(rep.soft_counts["alarmist"], 2)
        # Only the genuine prose nested paren should trigger, not Eq. (0-6) / Figure 5(b) / SO(3)
        self.assertEqual(rep.soft_counts["nested_paren"], 1)

    def test_en_long_single_sentence_in_multi_sentence_para_keeps_legacy_long_para_contract(self):
        # Matches legacy test: 90 words + short second sentence => long_para stays 0,
        # while en_long_sentence soft warning catches the overly long single sentence.
        prose = " ".join(["signal"] * 85) + ". Short follow-up."
        rep = style_lint.lint_text(prose, "sample.md", english=True)
        self.assertEqual(rep.soft_counts["long_para"], 0)
        rules = [w.rule for w in rep.soft_warnings]
        self.assertIn("en_long_sentence", rules)

    def test_layer1_audit_detects_leaks_and_ignores_fences_refs_and_url_targets(self):
        sample = (
            "## Chapter Demo\n\n"
            "Legitimate teaching/upstream files `beamforming.py`, `mdf.c`, `mod_ssl.c`, "
            "`webrtc_vad.h`, and `toy01_two_mic_delay.py` are allowed.\n"
            "Internal harness leaks: `test_codes_aec.py`, `audit_links.py`, `check_room_assets.py`, "
            "`MANIFEST.json`, `SOURCES.lock.json`, `figure13_gcc_reverb.json`, "
            "`style_lint.py`, and `run_portable_ci.py`.\n\n"
            "Clean prose with a markdown link [Section Link](codes/chapters/ch02/core/spectral.py) "
            "must not trigger a leak on the hidden URL target.\n\n"
            "```python\n"
            "# Inside fenced code block: ignore style_lint.py and MANIFEST.json\n"
            "```\n\n"
            "### 参考文献\n"
            "Reference mentions `test_ignored_ref.py` and `SOURCES.lock.json`.\n"
        )
        findings = style_lint.audit_layer1_leaks(sample, "chapters/demo.md")
        by_rule: dict[str, list[str]] = {}
        for f in findings:
            by_rule.setdefault(f.rule, []).append(f.detail)

        self.assertEqual(len(by_rule.get("ci_lint_script", [])), 2)
        self.assertEqual(len(by_rule.get("manifest_lock", [])), 2)
        self.assertEqual(len(by_rule.get("figure_json", [])), 1)
        self.assertEqual(len(by_rule.get("code_filename", [])), 3)
        # Ensure allowed files, hidden link target, fenced code, and references were excluded
        joined = "\n".join(f.detail for f in findings)
        for exempt in ("beamforming.py", "mdf.c", "mod_ssl.c", "webrtc_vad.h", "toy01_two_mic_delay.py",
                       "spectral.py", "test_ignored_ref.py"):
            self.assertNotIn(exempt, joined)

    def test_max_no_fig_gap_stops_before_exercises(self):
        lines = ["## Chapter 1"]
        lines += ["body text"] * 10
        lines += ["![Figure 1](../figures/fig01.png)"]
        lines += ["more body text"] * 25
        lines += ["### 1.3 本章练习"]
        lines += ["exercise text"] * 200
        report = style_lint.measure_no_fig_gap("\n".join(lines), "chapters/01_demo.md")
        self.assertEqual(report.figure_count, 1)
        self.assertEqual(report.body_lines, 37)
        self.assertEqual(report.max_gap, 25)
        self.assertEqual((report.gap_start_line, report.gap_end_line), (13, 37))

    def test_figures_audit_detects_pcm_exercise_and_title_prefix(self):
        fake_script = (
            'title = "图 12 实际 PCM 对比（E12-03）"\n'
            'note = "未量化总误差 E_PCM 与 28800 点 题设组成区间"\n'
            'ok_line = "Clean frequency response plot"\n'
        )
        rep = style_lint.audit_figure_script_text(fake_script, "scripts/make_fake_figures.py")
        self.assertEqual(len(rep.pcm_findings), 5)
        self.assertEqual(len(rep.exercise_findings), 1)
        self.assertEqual(len(rep.title_prefix_findings), 1)

    def test_default_style_lint_cli_zero_regression_on_repo(self):
        buf_zh = io.StringIO()
        with contextlib.redirect_stdout(buf_zh):
            rc_zh = style_lint.main([])
        self.assertEqual(rc_zh, 0)
        self.assertIn("TOTAL (21 files)", buf_zh.getvalue())

        buf_en = io.StringIO()
        with contextlib.redirect_stdout(buf_en):
            rc_en = style_lint.main(["--en"])
        self.assertEqual(rc_en, 0)
        self.assertIn("TOTAL (21 files)", buf_en.getvalue())


class TestQuickstartTwoMic(unittest.TestCase):
    def test_default_30deg_physics_accuracy_and_speed(self):
        t0 = time.perf_counter()
        result = quickstart_two_mic.run_two_mic_demo()
        elapsed = time.perf_counter() - t0
        self.assertLess(elapsed, 2.0)

        m = result["metrics"]
        expected_tau_us = (0.04 * math.sin(math.radians(30.0)) / 343.0) * 1e6
        expected_gain_db = 10.0 * math.log10(2.0)

        self.assertAlmostEqual(m["tau_true_us"], expected_tau_us, places=3)
        self.assertAlmostEqual(m["theoretical_dsb_gain_db"], expected_gain_db, places=3)
        self.assertLess(abs(m["angle_error_deg"]), 0.5)
        self.assertLess(abs(m["tau_error_us"]), 4.0)
        self.assertGreater(m["snr_gain_db"], 2.7)
        self.assertLess(m["snr_gain_db"], 3.3)
        self.assertGreater(m["target_power_retention_pct"], 99.5)
        self.assertNotIn("saved_audio", result)

    def test_broadside_and_custom_params(self):
        res = quickstart_two_mic.run_two_mic_demo(angle_deg=0.0, spacing_cm=8.0, snr_db=0.0)
        m = res["metrics"]
        self.assertEqual(m["tau_true_us"], 0.0)
        self.assertEqual(m["tau_est_us"], 0.0)
        self.assertEqual(m["angle_est_deg"], 0.0)
        self.assertGreater(m["snr_gain_db"], 2.7)

    def test_rejects_invalid_and_complex_inputs(self):
        with self.assertRaises(ValueError):
            quickstart_two_mic.run_two_mic_demo(angle_deg=100.0)
        with self.assertRaises(ValueError):
            quickstart_two_mic.run_two_mic_demo(spacing_cm=0.0)
        with self.assertRaises(ValueError):
            quickstart_two_mic.run_two_mic_demo(snr_db=float("nan"))
        with self.assertRaises(ValueError):
            quickstart_two_mic.run_two_mic_demo(angle_deg=30.0 + 1j)  # type: ignore[arg-type]

    def test_cli_human_en_json_and_optional_save_dir(self):
        # Default Chinese table
        out_zh = io.StringIO()
        with contextlib.redirect_stdout(out_zh):
            rc = quickstart_two_mic.main([])
        self.assertEqual(rc, 0)
        text_zh = out_zh.getvalue()
        self.assertIn("一句话物理结论", text_zh)
        self.assertIn("GCC-PHAT", text_zh)

        # English table
        out_en = io.StringIO()
        with contextlib.redirect_stdout(out_en):
            rc = quickstart_two_mic.main(["--en"])
        self.assertEqual(rc, 0)
        self.assertIn("Physical takeaway", out_en.getvalue())

        # Strict JSON + optional WAV export
        with tempfile.TemporaryDirectory(prefix="qs_two_mic_") as tmp:
            out_json = io.StringIO()
            with contextlib.redirect_stdout(out_json):
                rc = quickstart_two_mic.main(["--json", "--save-dir", tmp])
            self.assertEqual(rc, 0)
            payload = json.loads(out_json.getvalue())
            self.assertEqual(payload["schema_version"], 1)
            mic1_wav = Path(payload["saved_audio"]["mic1_noisy_wav"])
            dsb_wav = Path(payload["saved_audio"]["dsb_aligned_wav"])
            self.assertTrue(mic1_wav.is_file())
            self.assertTrue(dsb_wav.is_file())
            for wav_path in (mic1_wav, dsb_wav):
                with wave.open(str(wav_path), "rb") as wf:
                    self.assertEqual(wf.getnchannels(), 1)
                    self.assertEqual(wf.getsampwidth(), 2)
                    self.assertEqual(wf.getframerate(), 16000)
                    self.assertEqual(wf.getnframes(), 32000)


class TestCliSummary(unittest.TestCase):
    def setUp(self) -> None:
        self.ex_map = {
            "E04-01": (
                "GCC-PHAT 时延估计",
                "GCC-PHAT TDOA Estimation",
                lambda: {
                    "tau_est_us": 58.59,
                    "doa_error_deg": 0.16,
                    "spectrum_samples": np.linspace(-1.0, 1.0, 64),
                    "steering_complex": 0.5 + 0.866j,
                },
            ),
            "E04-12": (
                "MUSIC 谱峰分辨",
                "MUSIC Peak Resolution",
                lambda: {
                    "snr_db": 10.0,
                    "doa_deg": [15.0, 30.0],
                    "covariance_matrix": np.eye(4),
                    "passed": True,
                },
            ),
        }

        def _run_all():
            return {
                "schema_version": 1,
                "scope": "mock ch04",
                "exercises": {k: v[2]() for k, v in self.ex_map.items()},
            }

        self.run_all = _run_all

    def test_list_mode_human_and_json(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli_summary.run_chapter_cli("第 4 章", self.ex_map, self.run_all, ["--list"])
        self.assertEqual(rc, 0)
        txt = out.getvalue()
        self.assertIn("E04-01", txt)
        self.assertIn("E04-12", txt)
        self.assertIn("GCC-PHAT", txt)

        out_j = io.StringIO()
        with contextlib.redirect_stdout(out_j):
            rc = cli_summary.run_chapter_cli("第 4 章", self.ex_map, self.run_all, ["--list", "--json"])
        self.assertEqual(rc, 0)
        parsed = json.loads(out_j.getvalue())
        self.assertEqual(parsed["exercise_ids"], ["E04-01", "E04-12"])

    def test_single_exercise_and_invalid_id(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli_summary.run_chapter_cli(
                "第 4 章", self.ex_map, self.run_all, ["--exercise", "E04-01"]
            )
        self.assertEqual(rc, 0)
        txt = out.getvalue()
        self.assertIn("58.59 μs", txt)
        self.assertIn("[array len=64", txt)
        self.assertIn("--json", txt)

        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = cli_summary.run_chapter_cli(
                "第 4 章", self.ex_map, self.run_all, ["--exercise", "E04-99"]
            )
        self.assertEqual(rc, 2)
        self.assertIn("Unknown exercise ID", err.getvalue())

    def test_human_summary_vs_strict_json(self):
        out_human = io.StringIO()
        with contextlib.redirect_stdout(out_human):
            rc = cli_summary.run_chapter_cli("第 4 章", self.ex_map, self.run_all, [])
        self.assertEqual(rc, 0)
        h_txt = out_human.getvalue()
        self.assertIn("E04-01", h_txt)
        self.assertIn("E04-12", h_txt)
        self.assertIn("μs", h_txt)
        self.assertIn("dB", h_txt)
        self.assertIn("--json", h_txt)

        out_json = io.StringIO()
        with contextlib.redirect_stdout(out_json):
            rc = cli_summary.run_chapter_cli("第 4 章", self.ex_map, self.run_all, ["--json"])
        self.assertEqual(rc, 0)
        data = json.loads(out_json.getvalue())
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(len(data["exercises"]["E04-01"]["spectrum_samples"]), 64)
        self.assertEqual(len(data["exercises"]["E04-01"]["steering_complex"]), 2)

    def test_rejects_nonfinite_in_strict_json(self):
        with self.assertRaises(ValueError):
            cli_summary.serialize_strict_json({"bad": float("nan")})
        with self.assertRaises(ValueError):
            cli_summary.serialize_strict_json({"bad_c": complex(1.0, float("inf"))})

    def test_en_list_and_summary_have_zero_cjk_with_chapter_label_en(self):
        import re

        cjk_re = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
        out_list = io.StringIO()
        with contextlib.redirect_stdout(out_list):
            rc = cli_summary.run_chapter_cli(
                "第 4 章（声源定位）",
                self.ex_map,
                self.run_all,
                ["--list", "--en"],
                chapter_label_en="Chapter 4 (DOA)",
            )
        self.assertEqual(rc, 0)
        list_txt = out_list.getvalue()
        self.assertIn("Chapter 4 (DOA)", list_txt)
        self.assertNotIn("Topic (ZH)", list_txt)
        self.assertIsNone(cjk_re.search(list_txt), msg=f"CJK leaked in --list --en:\n{list_txt}")

        out_sum = io.StringIO()
        with contextlib.redirect_stdout(out_sum):
            rc = cli_summary.run_chapter_cli(
                "第 4 章（声源定位）",
                self.ex_map,
                self.run_all,
                ["--en"],
                chapter_label_en="Chapter 4 (DOA)",
            )
        self.assertEqual(rc, 0)
        sum_txt = out_sum.getvalue()
        self.assertIn("Chapter 4 (DOA)", sum_txt)
        self.assertIsNone(cjk_re.search(sum_txt), msg=f"CJK leaked in --en:\n{sum_txt}")

    def test_extract_highlights_disambiguates_demotes_metadata_and_drills_list_of_dicts(self):
        # 1. Duplicate leaf names keep parent.leaf disambiguation
        dup_data = {
            "single_source": {"completed_iterations": 20},
            "two_source": {"completed_iterations": 2},
        }
        hi_dup, _ = cli_summary._extract_highlights(dup_data, max_items=2)
        self.assertIn("single_source.completed_iterations=20", hi_dup)
        self.assertIn("two_source.completed_iterations=2", hi_dup)

        # 2. Low-value metadata keys are demoted below physical metrics
        meta_data = {
            "common_export_gain": 1.0,
            "hop_length": 128,
            "n_fft": 512,
            "pcm_scale_divisor": 32768,
            "schema_version": 1,
            "audio_group_is_independent_of_main_109_WAVs": True,
            "erle_db": 18.5,
            "rmse_deg": 0.42,
        }
        hi_meta, _ = cli_summary._extract_highlights(meta_data, max_items=2)
        self.assertIn("erle_db=18.5 dB", hi_meta)
        self.assertIn("rmse_deg=0.42°", hi_meta)
        self.assertNotIn("common_export_gain", hi_meta)
        self.assertNotIn("hop_length", hi_meta)

        # 3. Top-level list-of-dicts drills into first element instead of raw [list len=N]
        list_only = {
            "seeded_positions": [
                {"name": "seeded_1", "distance_m": 1.1, "absolute_doa_error_deg": 1.24},
                {"name": "seeded_2", "distance_m": 1.97, "absolute_doa_error_deg": 0.60},
            ]
        }
        hi_list, truncated = cli_summary._extract_highlights(list_only, max_items=2)
        self.assertTrue(truncated)
        self.assertNotIn("[list len=", hi_list)
        self.assertIn("absolute_doa_error_deg=1.24°", hi_list)

    def test_representative_chapter_clis_zero_cjk_and_ch01_ch06_non_tty_summary(self):
        import re
        from scripts.run_portable_ci import is_original_generation_host

        cjk_re = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
        exact_host = is_original_generation_host()
        representative = (
            "codes.chapters.ch00.chapter00_exercises",
            "codes.chapters.ch01.chapter01_experiments",
            "codes.chapters.ch04.chapter04_experiments",
            "codes.chapters.ch06.aec_advanced_exercises",
            "codes.chapters.ch06.chapter06_experiments",
            "codes.chapters.ch12.chapter12_exercises",
            "codes.chapters.ch15.chapter15_exercises",
            "codes.chapters.appendix_a.appendix_a_experiments",
            "codes.chapters.appendix_b.appendix_b_experiments",
            "codes.chapters.ch00.cross_chapter.exercises_spatial",
        )
        # These 4 modules include an exercise that replays host-pinned audio manifests
        # (matching exact platform/Python version), so full-run mode only runs on the
        # original generation host; portable CI verifies --list --en and analytic
        # single-exercise --en invocations where supported lazily.
        host_pinned_full_run = {
            "codes.chapters.ch01.chapter01_experiments": "E01-04",
            "codes.chapters.ch04.chapter04_experiments": "E04-12",
            "codes.chapters.appendix_a.appendix_a_experiments": None,
            "codes.chapters.appendix_b.appendix_b_experiments": None,
        }
        for mod in representative:
            with self.subTest(module=mod, mode="--list --en"):
                proc = subprocess.run(
                    [sys.executable, "-m", mod, "--list", "--en"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                    check=True,
                )
                self.assertIsNone(cjk_re.search(proc.stdout), msg=f"CJK in {mod} --list --en")
            if mod not in host_pinned_full_run or exact_host:
                with self.subTest(module=mod, mode="--en"):
                    proc = subprocess.run(
                        [sys.executable, "-m", mod, "--en"],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        timeout=60,
                        check=True,
                    )
                    self.assertIsNone(cjk_re.search(proc.stdout), msg=f"CJK in {mod} --en")
            elif host_pinned_full_run[mod] is not None:
                ex_id = host_pinned_full_run[mod]
                with self.subTest(module=mod, mode=f"--exercise {ex_id} --en"):
                    proc = subprocess.run(
                        [sys.executable, "-m", mod, "--exercise", ex_id, "--en"],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        timeout=30,
                        check=True,
                    )
                    self.assertIsNone(
                        cjk_re.search(proc.stdout),
                        msg=f"CJK in {mod} --exercise {ex_id} --en",
                    )

        # Verify ch01 and ch06 default non-TTY mode prints concise summary table, not raw JSON
        non_tty_cases = [
            ("codes.chapters.ch01.chapter01_experiments", [] if exact_host else ["--exercise", "E01-04"]),
            ("codes.chapters.ch06.aec_advanced_exercises", []),
        ]
        for mod, extra_args in non_tty_cases:
            with self.subTest(module=mod, mode="default non-TTY"):
                proc = subprocess.run(
                    [sys.executable, "-m", mod, *extra_args],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                    check=True,
                )
                self.assertLess(len(proc.stdout.splitlines()), 40)
                self.assertIn("--json", proc.stdout)
                with self.assertRaises(json.JSONDecodeError):
                    json.loads(proc.stdout)

    def test_chapter12_help_succeeds_without_percent_formatting_error(self):
        proc = subprocess.run(
            [sys.executable, "-m", "codes.chapters.ch12.chapter12_exercises", "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("--json", proc.stdout)

    def test_cross_chapter_baselines_support_json_and_reject_invalid_args(self):
        for mod in (
            "codes.chapters.ch00.cross_chapter.ch02_05_baselines",
            "codes.chapters.ch00.cross_chapter.ch06_09_baselines",
        ):
            with self.subTest(module=mod):
                p_text = subprocess.run(
                    [sys.executable, "-m", mod],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                    check=True,
                )
                self.assertTrue(p_text.stdout.strip())
                p_json = subprocess.run(
                    [sys.executable, "-m", mod, "--json"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                    check=True,
                )
                data = json.loads(p_json.stdout)
                self.assertEqual(data["schema_version"], 1)
                p_bad = subprocess.run(
                    [sys.executable, "-m", mod, "--bogus-arg"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=30,
                )
                self.assertNotEqual(p_bad.returncode, 0)


MOCK_GOOD_SERVE_SITE = '''
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from urllib.parse import unquote

RANGE_RE = re.compile(r"^bytes=(\\d*)-(\\d*)$")

class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _safe_target(self):
        raw_path = unquote(self.path.split("?", 1)[0].split("#", 1)[0])
        parts = [p for p in raw_path.split("/") if p]
        if ".." in parts:
            return None
        root = Path(self.directory).resolve()
        candidate = (root / "/".join(parts)).resolve()
        if candidate != root and root not in candidate.parents:
            return None
        return candidate

    def do_GET(self):
        target = self._safe_target()
        if target is None:
            self.send_error(403, "Forbidden")
            return
        if not target.is_file():
            self.send_error(404, "Not Found")
            return
        data = target.read_bytes()
        total = len(data)
        range_hdr = self.headers.get("Range")
        if range_hdr:
            m = RANGE_RE.match(range_hdr.strip())
            if not m:
                self.send_error(416, "Range Not Satisfiable")
                return
            s_str, e_str = m.groups()
            start = int(s_str) if s_str else 0
            end = int(e_str) if e_str else total - 1
            if start >= total or end < start:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{total}")
                self.end_headers()
                return
            end = min(end, total - 1)
            chunk = data[start:end + 1]
            self.send_response(206)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
            self.send_header("Content-Length", str(len(chunk)))
            self.end_headers()
            self.wfile.write(chunk)
            return
        self.send_response(200)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(total))
        self.end_headers()
        self.wfile.write(data)

def create_server(directory, host="127.0.0.1", port=0):
    def _factory(*args, **kwargs):
        return RangeHTTPRequestHandler(*args, directory=str(directory), **kwargs)
    return ThreadingHTTPServer((host, port), _factory)
'''

MOCK_BAD_SERVE_SITE = '''
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def create_server(directory, host="127.0.0.1", port=0):
    def _factory(*args, **kwargs):
        return RangeHTTPRequestHandler(*args, directory=str(directory), **kwargs)
    return ThreadingHTTPServer((host, port), _factory)
'''


class TestFrontendCheck(unittest.TestCase):
    def test_i18n_pass_and_failure_modes(self):
        with tempfile.TemporaryDirectory(prefix="fe_i18n_") as tmp:
            root = Path(tmp)
            i18n = root / "scripts" / "i18n"
            i18n.mkdir(parents=True)
            (i18n / "zh.json").write_text(
                json.dumps({"nav": {"title": "第 {n} 章", "home": "首页"}}, ensure_ascii=False),
                encoding="utf-8",
            )
            (i18n / "en.json").write_text(
                json.dumps({"nav": {"title": "Chapter {n}", "home": "Home"}}),
                encoding="utf-8",
            )
            self.assertEqual(frontend_check.check_i18n(root, require_all=True).status, "PASS")

            # Placeholder mismatch
            (i18n / "en.json").write_text(
                json.dumps({"nav": {"title": "Chapter {num}", "home": "Home"}}),
                encoding="utf-8",
            )
            res_ph = frontend_check.check_i18n(root, require_all=True)
            self.assertEqual(res_ph.status, "FAIL")
            self.assertTrue(any("placeholder mismatch" in d for d in res_ph.details))

            # CJK leak in en.json
            (i18n / "en.json").write_text(
                json.dumps({"nav": {"title": "Chapter {n} 中文", "home": "Home"}}, ensure_ascii=False),
                encoding="utf-8",
            )
            res_cjk = frontend_check.check_i18n(root, require_all=True)
            self.assertEqual(res_cjk.status, "FAIL")
            self.assertTrue(any("CJK" in d for d in res_cjk.details))

            # Missing key in en.json
            (i18n / "en.json").write_text(
                json.dumps({"nav": {"title": "Chapter {n}"}}),
                encoding="utf-8",
            )
            res_key = frontend_check.check_i18n(root, require_all=True)
            self.assertEqual(res_key.status, "FAIL")
            self.assertTrue(any("missing keys" in d for d in res_key.details))

    @unittest.skipUnless(shutil.which("node"), "Node.js required for JS syntax check")
    def test_js_syntax_and_site_assets_security(self):
        with tempfile.TemporaryDirectory(prefix="fe_js_") as tmp:
            root = Path(tmp)
            assets = root / "scripts" / "site_assets"
            assets.mkdir(parents=True)
            (assets / "app.js").write_text(
                "// Docs comment mentioning https://cdn.jsdelivr.net is ignored\n"
                "export function init(btn) { btn.addEventListener('click', () => 1); }\n",
                encoding="utf-8",
            )
            self.assertEqual(frontend_check.check_js_syntax(root).status, "PASS")
            self.assertEqual(
                frontend_check.check_site_assets_security(root, require_all=True).status, "PASS"
            )

            # Inject forbidden CDN URL and raw onclick=
            (assets / "bad.js").write_text(
                "const cdn = 'https://cdn.jsdelivr.net/npm/foo.js';\n"
                "const html = '<button onclick=\"go()\">Run</button>';\n",
                encoding="utf-8",
            )
            sec = frontend_check.check_site_assets_security(root, require_all=True)
            self.assertEqual(sec.status, "FAIL")
            self.assertTrue(any("CDN" in d for d in sec.details))
            self.assertTrue(any("onclick" in d for d in sec.details))

            # Inject JS syntax error
            (assets / "broken.js").write_text("function broken( { return 1; }\n", encoding="utf-8")
            syn = frontend_check.check_js_syntax(root)
            self.assertEqual(syn.status, "FAIL")

    def test_site_indices_symmetry(self):
        with tempfile.TemporaryDirectory(prefix="fe_idx_") as tmp:
            root = Path(tmp)
            zh_a = root / "site" / "assets"
            en_a = root / "site_en" / "assets"
            zh_a.mkdir(parents=True)
            en_a.mkdir(parents=True)
            (zh_a / "glossary.json").write_text(
                json.dumps({"terms": [{"id": "doa", "name": "波达方向"}]}),
                encoding="utf-8",
            )
            (en_a / "glossary.json").write_text(
                json.dumps({"terms": [{"id": "doa", "name": "DOA"}]}),
                encoding="utf-8",
            )
            self.assertEqual(frontend_check.check_site_indices(root, require_all=True).status, "PASS")

            # Break symmetry
            (en_a / "glossary.json").write_text(
                json.dumps({"terms": [{"id": "beam", "name": "Beam"}]}),
                encoding="utf-8",
            )
            res = frontend_check.check_site_indices(root, require_all=True)
            self.assertEqual(res.status, "FAIL")

    def test_serve_site_http_206_416_403(self):
        with tempfile.TemporaryDirectory(prefix="fe_srv_") as tmp:
            root = Path(tmp)
            scripts_dir = root / "scripts"
            scripts_dir.mkdir(parents=True)
            (scripts_dir / "serve_site.py").write_text(MOCK_GOOD_SERVE_SITE, encoding="utf-8")
            res_ok = frontend_check.check_serve_site_http(root, require_all=True)
            self.assertEqual(res_ok.status, "PASS", msg=str(res_ok.details))

            (scripts_dir / "serve_site.py").write_text(MOCK_BAD_SERVE_SITE, encoding="utf-8")
            res_bad = frontend_check.check_serve_site_http(root, require_all=True)
            self.assertEqual(res_bad.status, "FAIL")

    def test_frontend_check_cli_on_current_repo(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = frontend_check.main(["--ci", "--require-all"])
        self.assertEqual(rc, 0, msg=out.getvalue())
        self.assertIn("js_syntax", out.getvalue())


if __name__ == "__main__":
    unittest.main()
