"""Subprocess integration and physics-contrast tests for micro_toys toy07..toy12."""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOY_DIR = ROOT / "micro_toys"

CJK_OR_FULLWIDTH = re.compile(
    r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u2014\u2018\u2019\u201c\u201d]"
)

TOY_SPECS = [
    ("toy07_aec_pbfdaf_doubletalk.py", ["keep_first_half", "no_dtd"]),
    ("toy08_wpe_irls_guard.py", ["delta1", "no_weighting"]),
    ("toy09_ica_kurtosis_perm.py", ["perm_swap", "gaussian_source"]),
    ("toy10_kf_pf_circular.py", ["linear_mean_179", "no_resample"]),
    ("toy11_realtime_three_killers.py", ["sro_100ppm", "bf_before_aec"]),
    ("toy12_spatial_tse_bubble.py", ["farfield_model", "wrong_embedding"]),
]


def run_toy(filename: str, *extra_args: str) -> subprocess.CompletedProcess[str]:
    script = TOY_DIR / filename
    return subprocess.run(
        [sys.executable, str(script), *extra_args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


class TestMicroToysPart2(unittest.TestCase):
    def test_line_count_and_purity(self) -> None:
        forbidden = ("frexp", "ldexp", "Fraction")
        for fname, _ in TOY_SPECS:
            path = TOY_DIR / fname
            self.assertTrue(path.is_file(), f"Missing {fname}")
            text = path.read_text(encoding="utf-8")
            n_lines = len(text.splitlines())
            self.assertGreaterEqual(n_lines, 90, f"{fname} too short: {n_lines}")
            self.assertLessEqual(n_lines, 160, f"{fname} too long: {n_lines}")
            for bad in forbidden:
                self.assertNotIn(bad, text, f"{fname} contains forbidden boilerplate {bad}")
            self.assertIn("# === CORE ALGORITHM", text, f"{fname} missing CORE ALGORITHM fill-in marker")

    def test_cli_modes_and_en_purity(self) -> None:
        for fname, faults in TOY_SPECS:
            with self.subTest(toy=fname):
                # Baseline ZH & EN
                res_zh = run_toy(fname, "--mode", "baseline")
                self.assertEqual(res_zh.returncode, 0, res_zh.stderr)
                self.assertTrue(res_zh.stdout.strip())

                res_en = run_toy(fname, "--mode", "baseline", "--en")
                self.assertEqual(res_en.returncode, 0, res_en.stderr)
                self.assertIsNone(CJK_OR_FULLWIDTH.search(res_en.stdout), res_en.stdout)

                # Verify ZH & EN
                ver_zh = run_toy(fname, "--verify")
                self.assertEqual(ver_zh.returncode, 0, ver_zh.stderr)
                ver_en = run_toy(fname, "--verify", "--en")
                self.assertEqual(ver_en.returncode, 0, ver_en.stderr)
                self.assertIsNone(CJK_OR_FULLWIDTH.search(ver_en.stdout), ver_en.stdout)

                # Student ZH & EN
                stu_zh = run_toy(fname, "--student")
                self.assertEqual(stu_zh.returncode, 0, stu_zh.stderr)
                self.assertIn("--verify", stu_zh.stdout)
                self.assertRegex(stu_zh.stdout, r"第 \d+-\d+ 行")
                stu_en = run_toy(fname, "--student", "--en")
                self.assertEqual(stu_en.returncode, 0, stu_en.stderr)
                self.assertIsNone(CJK_OR_FULLWIDTH.search(stu_en.stdout), stu_en.stdout)
                self.assertIn("--verify --en", stu_en.stdout)
                self.assertRegex(stu_en.stdout, r"\[lines \d+-\d+\]")

                # All --break branches ZH & EN
                for fault in faults:
                    brk_zh = run_toy(fname, "--break", fault)
                    self.assertEqual(brk_zh.returncode, 0, brk_zh.stderr)
                    self.assertNotEqual(brk_zh.stdout, res_zh.stdout)

                    brk_en = run_toy(fname, "--break", fault, "--en")
                    self.assertEqual(brk_en.returncode, 0, brk_en.stderr)
                    self.assertIsNone(CJK_OR_FULLWIDTH.search(brk_en.stdout), brk_en.stdout)
                    self.assertNotEqual(brk_en.stdout, res_en.stdout)

    def test_physics_contrast_toy07(self) -> None:
        base = run_toy("toy07_aec_pbfdaf_doubletalk.py", "--en").stdout
        b1 = run_toy("toy07_aec_pbfdaf_doubletalk.py", "--break", "keep_first_half", "--en").stdout
        b2 = run_toy("toy07_aec_pbfdaf_doubletalk.py", "--break", "no_dtd", "--en").stdout
        self.assertIn("+3.01 dB", base)
        self.assertIn("out=[7.0, 10.0]", base)
        self.assertIn("RMSE=0.000", base)
        self.assertIn("out=[9.0, 4.0]", b1)
        self.assertIn("RMSE=4.472", b1)
        self.assertIn("0.50 -> 0.50", base)
        self.assertIn("0.50 -> 5.50", b2)
        self.assertIn("-20.0 dB", b2)

    def test_physics_contrast_toy08(self) -> None:
        base = run_toy("toy08_wpe_irls_guard.py", "--en").stdout
        b1 = run_toy("toy08_wpe_irls_guard.py", "--break", "no_weighting", "--en").stdout
        b2 = run_toy("toy08_wpe_irls_guard.py", "--break", "delta1", "--en").stdout
        self.assertIn("g_hat=0.50", base)
        self.assertIn("g_hat=5.25", b1)
        m_base = re.search(r"vowel_gain=([+-]\d+\.\d+) dB", base)
        m_brk = re.search(r"vowel_gain=([+-]\d+\.\d+) dB", b2)
        self.assertIsNotNone(m_base)
        self.assertIsNotNone(m_brk)
        self.assertGreater(float(m_base.group(1)) - float(m_brk.group(1)), 10.0)

    def test_physics_contrast_toy09(self) -> None:
        base = run_toy("toy09_ica_kurtosis_perm.py", "--en").stdout
        b1 = run_toy("toy09_ica_kurtosis_perm.py", "--break", "perm_swap", "--en").stdout
        b2 = run_toy("toy09_ica_kurtosis_perm.py", "--break", "gaussian_source", "--en").stdout
        self.assertIn("lock=OK", base)
        self.assertIn("lock=BROKEN", b1)
        m_base = re.search(r"drop=([+-]\d+\.\d+)", base)
        m_gau = re.search(r"drop=([+-]\d+\.\d+)", b2)
        self.assertIsNotNone(m_base)
        self.assertIsNotNone(m_gau)
        self.assertGreater(float(m_base.group(1)), 5.0)
        self.assertLess(abs(float(m_gau.group(1))), 1.0)

    def test_physics_contrast_toy10(self) -> None:
        base = run_toy("toy10_kf_pf_circular.py", "--en").stdout
        b1 = run_toy("toy10_kf_pf_circular.py", "--break", "linear_mean_179", "--en").stdout
        b2 = run_toy("toy10_kf_pf_circular.py", "--break", "no_resample", "--en").stdout
        self.assertIn("est= 180.0 deg", base)
        self.assertIn("est=   0.0 deg", b1)
        self.assertIn("err=180.0 deg", b1)
        m_base = re.search(r"RMSE=(\d+\.\d+) deg", base)
        m_brk = re.search(r"RMSE=(\d+\.\d+) deg", b2)
        self.assertIsNotNone(m_base)
        self.assertIsNotNone(m_brk)
        self.assertGreater(float(m_brk.group(1)) - float(m_base.group(1)), 8.0)

    def test_physics_contrast_toy11(self) -> None:
        base = run_toy("toy11_realtime_three_killers.py", "--en").stdout
        b1 = run_toy("toy11_realtime_three_killers.py", "--break", "sro_100ppm", "--en").stdout
        b2 = run_toy("toy11_realtime_three_killers.py", "--break", "bf_before_aec", "--en").stdout
        self.assertIn("4f=1.0000", base)
        self.assertIn("dphi=180.0 deg", b1)
        self.assertIn("residual=[0.0, 0.0]", base)
        self.assertIn("residual=[-2.0, 1.5]", b2)

    def test_physics_contrast_toy12(self) -> None:
        base = run_toy("toy12_spatial_tse_bubble.py", "--en").stdout
        b1 = run_toy("toy12_spatial_tse_bubble.py", "--break", "farfield_model", "--en").stdout
        b2 = run_toy("toy12_spatial_tse_bubble.py", "--break", "wrong_embedding", "--en").stdout
        m_sir_base = re.search(r"SIR=([+-]\d+\.\d+) dB", base)
        m_sir_far = re.search(r"SIR=([+-]\d+\.\d+) dB", b1)
        self.assertIsNotNone(m_sir_base)
        self.assertIsNotNone(m_sir_far)
        self.assertGreater(float(m_sir_base.group(1)) - float(m_sir_far.group(1)), 30.0)
        m_rat_base = re.search(r"ratio=([+-]\d+\.\d+) dB", base)
        m_rat_bad = re.search(r"ratio=([+-]\d+\.\d+) dB", b2)
        self.assertIsNotNone(m_rat_base)
        self.assertIsNotNone(m_rat_bad)
        self.assertGreater(float(m_rat_base.group(1)), 40.0)
        self.assertLess(float(m_rat_bad.group(1)), -20.0)


if __name__ == "__main__":
    unittest.main()
