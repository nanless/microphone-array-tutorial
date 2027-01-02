"""Subprocess, real-audio, and physics-contrast tests for v3.0 micro_toys (toy13..toy18)."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import time
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOY_DIR = ROOT / "micro_toys"

CJK_OR_FULLWIDTH = re.compile(
    r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u2014\u2018\u2019\u201c\u201d]"
)
FORBIDDEN_BOILERPLATE = re.compile(r"\b(frexp|ldexp|Fraction)\b")

TOY_V3_SPECS: list[tuple[str, list[str]]] = [
    ("toy13_acoustic_imaging_clean_sc.py", ["no_dr", "wrong_golden_angle"]),
    ("toy14_distributed_danse_sro.py", ["sro_uncompensated", "wrong_cross_conj"]),
    ("toy15_diff_mvdr_wng.py", ["no_wng_cap", "mpdr_mismatch"]),
    ("toy16_upit_graph_pit.py", ["naive_sisdr_silent", "fixed_order"]),
    ("toy17_causal_streaming_cache.py", ["reset_cache", "noncausal_pad"]),
    ("toy18_flow_matching_ode.py", ["reverse_sign", "high_curvature_1step"]),
]


def _run_toy(filename: str, *extra_args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOY_DIR / filename), *extra_args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestRealAudioLoader(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ra = _load_module("micro_toys_real_audio", TOY_DIR / "_real_audio.py")

    def test_list_available_real_clips(self) -> None:
        clips = self.ra.list_available_real_clips()
        self.assertGreater(len(clips), 50)
        sources = {c["source"] for c in clips}
        self.assertIn("locata", sources)
        self.assertIn("ch02_demand", sources)
        self.assertIn("real_audio_clinic", sources)

    def test_load_locata_before_and_demand_nriver_ch01(self) -> None:
        sr_loc, wav_loc, prov_loc = self.ra.load_real_wav("locata/before.wav", target_len=1600, channel=0)
        self.assertEqual(sr_loc, 48000)
        self.assertEqual(wav_loc.shape, (1600,))
        self.assertTrue(np.all(np.isfinite(wav_loc)))
        self.assertGreater(float(np.sqrt(np.mean(wav_loc ** 2))), 1e-4)
        self.assertLessEqual(float(np.max(np.abs(wav_loc))), 1.0 + 1e-9)
        self.assertIn("locata", prov_loc)
        self.assertIn("before.wav", prov_loc)

        sr_dem, wav_dem, prov_dem = self.ra.load_real_wav("demand_nriver_ch01.wav", target_len=1600, channel=0)
        self.assertEqual(sr_dem, 16000)
        self.assertEqual(wav_dem.shape, (1600,))
        self.assertTrue(np.all(np.isfinite(wav_dem)))
        self.assertGreater(float(np.sqrt(np.mean(wav_dem ** 2))), 1e-4)
        self.assertIn("ch02_demand", prov_dem)
        self.assertIn("demand_nriver_ch01_10s.wav", prov_dem)

    def test_multichannel_and_missing_error(self) -> None:
        sr_16, wav_16, prov_16 = self.ra.load_real_wav("demand_nriver_16ch_10s.wav", target_len=320, channel=None)
        self.assertEqual(sr_16, 16000)
        self.assertEqual(wav_16.shape, (16, 320))
        self.assertIn("ch02_demand", prov_16)
        with self.assertRaises(FileNotFoundError):
            self.ra.load_real_wav("nonexistent_sample_xyz.wav")


class TestMicroToysV3(unittest.TestCase):
    def test_line_budget_purity_and_runtime(self) -> None:
        for fname, _ in TOY_V3_SPECS:
            path = TOY_DIR / fname
            self.assertTrue(path.is_file(), f"Missing {fname}")
            text = path.read_text(encoding="utf-8")
            n_lines = len(text.splitlines())
            with self.subTest(toy=fname):
                self.assertGreaterEqual(n_lines, 110, f"{fname} too short: {n_lines}")
                self.assertLessEqual(n_lines, 180, f"{fname} exceeds 180 lines: {n_lines}")
                self.assertIsNone(FORBIDDEN_BOILERPLATE.search(text), f"Forbidden boilerplate in {fname}")
                self.assertNotIn("codes.chapters", text, f"{fname} must remain self-contained")
                self.assertIn("# === CORE ALGORITHM", text, f"{fname} missing CORE ALGORITHM marker")

                t0 = time.perf_counter()
                proc = _run_toy(fname, "--mode", "baseline", "--en")
                dt = time.perf_counter() - t0
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertLess(dt, 1.5, f"{fname} baseline ran too slowly: {dt:.2f}s")

    def test_cli_modes_real_wav_and_en_zero_cjk(self) -> None:
        for fname, faults in TOY_V3_SPECS:
            with self.subTest(toy=fname):
                res_zh = _run_toy(fname, "--mode", "baseline")
                self.assertEqual(res_zh.returncode, 0, res_zh.stderr)
                self.assertTrue(res_zh.stdout.strip())

                res_en = _run_toy(fname, "--mode", "baseline", "--en")
                self.assertEqual(res_en.returncode, 0, res_en.stderr)
                self.assertIsNone(CJK_OR_FULLWIDTH.search(res_en.stdout), res_en.stdout)

                for flag in ("--verify", "--math-check"):
                    p_zh = _run_toy(fname, flag)
                    self.assertEqual(p_zh.returncode, 0, p_zh.stderr)
                    p_en = _run_toy(fname, flag, "--en")
                    self.assertEqual(p_en.returncode, 0, p_en.stderr)
                    self.assertIsNone(CJK_OR_FULLWIDTH.search(p_en.stdout), p_en.stdout)

                stu_zh = _run_toy(fname, "--student")
                self.assertEqual(stu_zh.returncode, 0, stu_zh.stderr)
                self.assertIn("--verify", stu_zh.stdout)
                self.assertRegex(stu_zh.stdout, r"第 \d+-\d+ 行")

                stu_en = _run_toy(fname, "--student", "--en")
                self.assertEqual(stu_en.returncode, 0, stu_en.stderr)
                self.assertIsNone(CJK_OR_FULLWIDTH.search(stu_en.stdout), stu_en.stdout)
                self.assertIn("--verify --en", stu_en.stdout)
                self.assertRegex(stu_en.stdout, r"\[lines \d+-\d+\]")

                for fault in faults:
                    brk_zh = _run_toy(fname, "--break", fault)
                    self.assertEqual(brk_zh.returncode, 0, brk_zh.stderr)
                    self.assertNotEqual(brk_zh.stdout, res_zh.stdout)

                    brk_en = _run_toy(fname, "--break", fault, "--en")
                    self.assertEqual(brk_en.returncode, 0, brk_en.stderr)
                    self.assertIsNone(CJK_OR_FULLWIDTH.search(brk_en.stdout), brk_en.stdout)
                    self.assertNotEqual(brk_en.stdout, res_en.stdout)

                # Verify real-WAV execution with both locata/before.wav and demand_nriver_ch01.wav
                for clip, tag in (("locata/before.wav", "locata:"), ("demand_nriver_ch01.wav", "ch02_demand:")):
                    rw = _run_toy(fname, "--real-wav", clip, "--en")
                    self.assertEqual(rw.returncode, 0, rw.stderr)
                    self.assertIn(tag, rw.stdout)
                    self.assertIsNone(CJK_OR_FULLWIDTH.search(rw.stdout), rw.stdout)

    def test_positive_exponent_convention_and_physics_contrasts(self) -> None:
        # Positive-exponent steering check across array toys (toy13, toy14, toy15)
        t13 = _load_module("toy13", TOY_DIR / "toy13_acoustic_imaging_clean_sc.py")
        t14 = _load_module("toy14", TOY_DIR / "toy14_distributed_danse_sro.py")
        t15 = _load_module("toy15", TOY_DIR / "toy15_diff_mvdr_wng.py")
        self.assertTrue(np.allclose(t13.ula_steering_pos(np.arange(2), 1000.0, 343.0 / 2000.0, 30.0), [1.0, 1j], atol=1e-9))
        self.assertTrue(np.allclose(t14.steer_pos(2, 30.0, f_hz=1000.0, d_m=343.0 / 2000.0), [1.0, 1j], atol=1e-9))
        self.assertTrue(np.allclose(t15.steer_pos(30.0, n_mics=2, f_hz=1000.0, d_m=343.0 / 2000.0), [1.0, 1j], atol=1e-9))

        # Toy 13: DR contrast & Vogel PSLR vs no_dr & wrong_golden_angle
        out_base = _run_toy("toy13_acoustic_imaging_clean_sc.py", "--en").stdout
        out_nodr = _run_toy("toy13_acoustic_imaging_clean_sc.py", "--break", "no_dr", "--en").stdout
        out_ang = _run_toy("toy13_acoustic_imaging_clean_sc.py", "--break", "wrong_golden_angle", "--en").stdout
        c_base = float(re.search(r"Weak Source Contrast \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        c_nodr = float(re.search(r"Weak Source Contrast \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_nodr).group(1))
        p_base = float(re.search(r"Array PSF PSLR \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        p_ang = float(re.search(r"Array PSF PSLR \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_ang).group(1))
        self.assertGreater(c_base - c_nodr, 15.0)
        self.assertGreater(p_base - p_ang, 4.0)

        # Toy 14: DANSE gap ~ 0 dB vs sro_uncompensated & wrong_cross_conj collapse
        out_base = _run_toy("toy14_distributed_danse_sro.py", "--en").stdout
        out_sro = _run_toy("toy14_distributed_danse_sro.py", "--break", "sro_uncompensated", "--en").stdout
        out_conj = _run_toy("toy14_distributed_danse_sro.py", "--break", "wrong_cross_conj", "--en").stdout
        g_base = float(re.search(r"SINR Gap vs Cent \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        g_sro = float(re.search(r"SINR Gap vs Cent \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_sro).group(1))
        g_conj = float(re.search(r"SINR Gap vs Cent \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_conj).group(1))
        self.assertLess(abs(g_base), 0.25)
        self.assertGreater(g_sro, 8.0)
        self.assertGreater(g_conj, 10.0)

        # Toy 15: O(M) WNG = 0.00 dB vs no_wng_cap (< -35 dB) & mpdr_mismatch (< -15 dB)
        out_base = _run_toy("toy15_diff_mvdr_wng.py", "--en").stdout
        out_nocap = _run_toy("toy15_diff_mvdr_wng.py", "--break", "no_wng_cap", "--en").stdout
        out_mpdr = _run_toy("toy15_diff_mvdr_wng.py", "--break", "mpdr_mismatch", "--en").stdout
        wng_base = float(re.search(r"White Noise Gain \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        wng_nocap = float(re.search(r"White Noise Gain \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_nocap).group(1))
        resp_mpdr = float(re.search(r"3-deg Target Gain \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_mpdr).group(1))
        self.assertAlmostEqual(wng_base, 0.0, places=2)
        self.assertLess(wng_nocap, -35.0)
        self.assertLess(resp_mpdr, -15.0)

        # Toy 16: uPIT (+20+ dB) vs fixed_order (<-15 dB) & silence-aware vs naive gradient spike
        out_base = _run_toy("toy16_upit_graph_pit.py", "--en").stdout
        out_fix = _run_toy("toy16_upit_graph_pit.py", "--break", "fixed_order", "--en").stdout
        out_naive = _run_toy("toy16_upit_graph_pit.py", "--break", "naive_sisdr_silent", "--en").stdout
        pit_base = float(re.search(r"3-Spk Avg SI-SDR \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        pit_fix = float(re.search(r"3-Spk Avg SI-SDR \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_fix).group(1))
        grad_base = float(re.search(r"Target-Absent Grad Norm\s*\|\s*(\d+\.\d+)", out_base).group(1))
        grad_naive = float(re.search(r"Target-Absent Grad Norm\s*\|\s*(\d+\.\d+)", out_naive).group(1))
        self.assertGreater(pit_base, 20.0)
        self.assertLess(pit_fix, -15.0)
        self.assertLess(grad_base, 15.0)
        self.assertGreater(grad_naive, 5000.0)

        # Toy 17: stream==batch < 1e-12 vs reset_cache & noncausal_pad future leak
        out_base = _run_toy("toy17_causal_streaming_cache.py", "--en").stdout
        out_rst = _run_toy("toy17_causal_streaming_cache.py", "--break", "reset_cache", "--en").stdout
        out_nc = _run_toy("toy17_causal_streaming_cache.py", "--break", "noncausal_pad", "--en").stdout
        err_base = float(re.search(r"Max \|Stream - Batch\|\s*\|\s*([0-9.eE+-]+)", out_base).group(1))
        err_rst = float(re.search(r"Max \|Stream - Batch\|\s*\|\s*([0-9.eE+-]+)", out_rst).group(1))
        leak_base = float(re.search(r"Future Frame Leakage\s*\|\s*([0-9.]+)", out_base).group(1))
        leak_nc = float(re.search(r"Future Frame Leakage\s*\|\s*([0-9.]+)", out_nc).group(1))
        self.assertLess(err_base, 1e-12)
        self.assertEqual(leak_base, 0.0)
        self.assertGreater(err_rst, 0.15)
        self.assertGreater(leak_nc, 0.05)

        # Toy 18: Straight Rectified Flow 1-NFE ~ 0 vs reverse_sign & high_curvature_1step
        out_base = _run_toy("toy18_flow_matching_ode.py", "--en").stdout
        out_rev = _run_toy("toy18_flow_matching_ode.py", "--break", "reverse_sign", "--en").stdout
        out_curv = _run_toy("toy18_flow_matching_ode.py", "--break", "high_curvature_1step", "--en").stdout
        mse1_base = float(re.search(r"1-NFE Euler\s*\|\s*([0-9.]+)", out_base).group(1))
        mse20_rev = float(re.search(r"20-NFE Euler\s*\|\s*([0-9.]+)", out_rev).group(1))
        mse1_curv = float(re.search(r"1-NFE Euler\s*\|\s*([0-9.]+)", out_curv).group(1))
        mse20_curv = float(re.search(r"20-NFE Euler\s*\|\s*([0-9.]+)", out_curv).group(1))
        self.assertLess(mse1_base, 0.02)
        self.assertGreater(mse20_rev, 20.0)
        self.assertGreater(mse1_curv, 50.0)
        self.assertLess(mse20_curv, 0.30)


if __name__ == "__main__":
    unittest.main()
