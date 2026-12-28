"""End-to-end subprocess verification for micro_toys part 1 (toy01 - toy06)."""
from __future__ import annotations

from pathlib import Path
import importlib.util
import re
import subprocess
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MICRO_TOYS = ROOT / "micro_toys"

CJK_OR_FULLWIDTH_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
FORBIDDEN_BOILERPLATE_RE = re.compile(r"\b(frexp|ldexp|Fraction)\b")

TOY_SPECS: list[tuple[str, list[str]]] = [
    ("toy01_two_mic_align.py", ["wrong_sign", "correlated_noise"]),
    ("toy02_steering_conjugate.py", ["drop_conj", "phase_warp"]),
    ("toy03_spatial_aliasing.py", ["wide_spacing"]),
    ("toy04_gcc_phat_vs_cc.py", ["no_phat", "noisy_deadband"]),
    ("toy05_music_spatial_smooth.py", ["coherent_sources", "wrong_order"]),
    ("toy06_mvdr_self_cancel.py", ["mpdr_3deg", "zero_loading"]),
]


def _run_toy(script_name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(MICRO_TOYS / script_name), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=15,
    )


class MicroToysPart1Test(unittest.TestCase):
    def test_line_budget_and_no_defensive_boilerplate(self):
        for script_name, _ in TOY_SPECS:
            path = MICRO_TOYS / script_name
            self.assertTrue(path.is_file(), f"Missing script: {path}")
            text = path.read_text(encoding="utf-8")
            line_count = len(text.splitlines())
            with self.subTest(script=script_name):
                self.assertGreaterEqual(line_count, 90, f"{script_name} too short: {line_count}")
                self.assertLessEqual(line_count, 160, f"{script_name} exceeds 160 lines: {line_count}")
                self.assertIsNone(FORBIDDEN_BOILERPLATE_RE.search(text), f"Forbidden boilerplate in {script_name}")
                self.assertNotIn("codes.chapters", text, f"{script_name} must be self-contained")

    def test_readme_pair_present_and_lists_all_12_toys(self):
        zh = (MICRO_TOYS / "README.md").read_text(encoding="utf-8")
        en = (MICRO_TOYS / "README_EN.md").read_text(encoding="utf-8")
        self.assertIn("🌐 **简体中文** ｜ [English](README_EN.md)", zh)
        self.assertIn("🌐 [简体中文](README.md) ｜ **English**", en)
        en_body = en.split("\n", 4)[-1]
        self.assertIsNone(CJK_OR_FULLWIDTH_RE.search(en_body), "README_EN.md body must contain zero CJK/full-width chars")
        for idx in range(1, 13):
            prefix = f"toy{idx:02d}_"
            self.assertIn(prefix, zh)
            self.assertIn(prefix, en)
        self.assertIn("test_micro_toys*.py", zh)
        self.assertIn("test_micro_toys*.py", en)

    def test_all_cli_modes_and_en_zero_cjk(self):
        for script_name, faults in TOY_SPECS:
            for en_flag in ([], ["--en"]):
                cases = [
                    ["--mode", "baseline", *en_flag],
                    ["--verify", *en_flag],
                    ["--student", *en_flag],
                    *([["--break", f, *en_flag] for f in faults]),
                ]
                for cli_args in cases:
                    with self.subTest(script=script_name, args=cli_args):
                        proc = _run_toy(script_name, *cli_args)
                        self.assertEqual(proc.returncode, 0, f"Non-zero exit: {proc.stderr}\n{proc.stdout}")
                        self.assertTrue(proc.stdout.strip(), "Expected non-empty stdout")
                        if "--en" in cli_args:
                            self.assertIsNone(
                                CJK_OR_FULLWIDTH_RE.search(proc.stdout),
                                f"CJK/full-width leaked in --en output of {script_name} {cli_args}:\n{proc.stdout}",
                            )

    def test_physical_contrasts_baseline_vs_break(self):
        # Toy 01: baseline ~ +3.01 dB vs wrong_sign target collapse & correlated_noise ~ 0 dB
        out_base = _run_toy("toy01_two_mic_align.py", "--mode", "baseline", "--en").stdout
        out_sign = _run_toy("toy01_two_mic_align.py", "--break", "wrong_sign", "--en").stdout
        out_corr = _run_toy("toy01_two_mic_align.py", "--break", "correlated_noise", "--en").stdout
        gain_base = float(re.search(r"SNR Gain \(dB\)\s*\|\s*0\.00\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        gain_sign = float(re.search(r"SNR Gain \(dB\)\s*\|\s*0\.00\s*\|\s*([+-]?\d+\.\d+)", out_sign).group(1))
        gain_corr = float(re.search(r"SNR Gain \(dB\)\s*\|\s*0\.00\s*\|\s*([+-]?\d+\.\d+)", out_corr).group(1))
        self.assertGreater(gain_base, 2.7)
        self.assertLess(gain_sign, -20.0)
        self.assertLess(gain_corr, 0.3)

        # Toy 02: w^H a = 1.0000 vs drop_conj = 0.0000 & phase_warp high NMSE
        out_base = _run_toy("toy02_steering_conjugate.py", "--mode", "baseline", "--en").stdout
        out_conj = _run_toy("toy02_steering_conjugate.py", "--break", "drop_conj", "--en").stdout
        out_warp = _run_toy("toy02_steering_conjugate.py", "--break", "phase_warp", "--en").stdout
        self.assertIn("1.0000", out_base)
        self.assertIn("0.0000", out_conj)
        nmse_base = float(re.search(r"Broadband Error NMSE \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_base).group(1))
        nmse_warp = float(re.search(r"Broadband Error NMSE \(dB\)\s*\|\s*([+-]?\d+\.\d+)", out_warp).group(1))
        self.assertLess(nmse_base, -60.0)
        self.assertGreater(nmse_warp, -10.0)

        # Toy 03: safe margin > 10 dB vs wide_spacing 0.00 dB ghost debunked by 3-freq
        out_base = _run_toy("toy03_spatial_aliasing.py", "--mode", "baseline", "--en").stdout
        out_wide = _run_toy("toy03_spatial_aliasing.py", "--break", "wide_spacing", "--en").stdout
        m_safe = float(re.search(r"Safe d=4cm @4kHz.*\|\s*([+-]?\d+\.\d+)dB$", out_base, re.M).group(1))
        m_wide_nb = float(re.search(r"Wide d=12cm @4kHz.*\|\s*([+-]?\d+\.\d+)dB$", out_wide, re.M).group(1))
        m_wide_bb = float(re.search(r"Wide d=12cm 3-Freq.*\|\s*([+-]?\d+\.\d+)dB$", out_wide, re.M).group(1))
        self.assertGreater(m_safe, 10.0)
        self.assertLess(m_wide_nb, 0.1)
        self.assertGreater(m_wide_bb, 3.5)

        # Toy 04: PHAT needle (FWHM <= 2, err = 0) vs CC wide loaf (FWHM >= 15) & deadband error
        out_base = _run_toy("toy04_gcc_phat_vs_cc.py", "--mode", "baseline", "--en").stdout
        out_noph = _run_toy("toy04_gcc_phat_vs_cc.py", "--break", "no_phat", "--en").stdout
        out_dead = _run_toy("toy04_gcc_phat_vs_cc.py", "--break", "noisy_deadband", "--en").stdout
        m_phat = re.search(r"GCC-PHAT \(baseline\)\s*\|\s*([+-]?\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)", out_base)
        m_cc = re.search(r"Plain CC \(no PHAT\)\s*\|\s*([+-]?\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)", out_noph)
        m_dead_full = re.search(r"Full-band PHAT\s*\|\s*([+-]?\d+)\s*\|\s*(\d+)", out_dead)
        m_dead_band = re.search(r"Band-masked PHAT\s*\|\s*([+-]?\d+)\s*\|\s*(\d+)", out_dead)
        self.assertEqual(int(m_phat.group(2)), 0)
        self.assertLessEqual(int(m_phat.group(3)), 2)
        self.assertGreaterEqual(int(m_cc.group(3)), 15)
        self.assertGreaterEqual(int(m_dead_full.group(2)), 2)
        self.assertEqual(int(m_dead_band.group(2)), 0)

        # Toy 05: FSS locks onto -20 & +25 (no sign flip) vs coherent collapse & wrong_order deep nulls
        out_base = _run_toy("toy05_music_spatial_smooth.py", "--mode", "baseline", "--en").stdout
        out_coh = _run_toy("toy05_music_spatial_smooth.py", "--break", "coherent_sources", "--en").stdout
        out_ord = _run_toy("toy05_music_spatial_smooth.py", "--break", "wrong_order", "--en").stdout
        self.assertIn("-20.0 deg", out_base)
        self.assertIn("+25.0 deg", out_base)
        t_base = [float(x) for x in re.findall(r"([+-]\d+\.\d+) dB \([-+]2[05] deg\)", out_base)]
        t_coh = [float(x) for x in re.findall(r"([+-]\d+\.\d+) dB \([-+]2[05] deg\)", out_coh)]
        t_ord = [float(x) for x in re.findall(r"([+-]\d+\.\d+) dB \([-+]2[05] deg\)", out_ord)]
        self.assertGreater(min(t_base), -3.0)
        self.assertLess(max(t_coh), -5.0)
        self.assertLess(max(t_ord), -25.0)

        # Toy 06: MVDR -0.03 dB vs MPDR -23.25 dB collapse & zero_loading WNG collapse
        out_base = _run_toy("toy06_mvdr_self_cancel.py", "--mode", "baseline", "--en").stdout
        out_mpdr = _run_toy("toy06_mvdr_self_cancel.py", "--break", "mpdr_3deg", "--en").stdout
        out_zero = _run_toy("toy06_mvdr_self_cancel.py", "--break", "zero_loading", "--en").stdout
        self.assertIn("-0.03", out_base)
        self.assertIn("-23.25", out_mpdr)
        self.assertIn("-22.22", out_zero)

    def test_positive_exponent_steering_convention(self):
        def _load(name: str):
            spec = importlib.util.spec_from_file_location(name, MICRO_TOYS / f"{name}.py")
            mod = importlib.util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(mod)
            return mod

        # Toy 02: tau_21 < 0 for theta > 0 => narrowband a = [1, +1j]
        t02 = _load("toy02_steering_conjugate")
        self.assertLess(t02.TAU_21, 0.0)
        a_nb = np.array([1.0, np.exp(-1j * 2.0 * np.pi * t02.F_HALF_WAVE * t02.TAU_21)], dtype=complex)
        self.assertTrue(np.allclose(a_nb, [1.0, 1j], atol=1e-9), f"Toy 02 a_nb mismatch: {a_nb}")

        # Toy 03: steering manifold uses positive +1j exponent
        t03_src = (MICRO_TOYS / "toy03_spatial_aliasing.py").read_text(encoding="utf-8")
        self.assertIn("np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S", t03_src)
        self.assertNotIn("np.exp(-1j * 2.0 * np.pi * f * d_m / C_M_S", t03_src)

        # Toy 05: steer(2, +30 deg) == [1, +1j] and MUSIC finds (-20.0, +25.0)
        t05 = _load("toy05_music_spatial_smooth")
        self.assertTrue(np.allclose(t05.steer(2, 30.0), [1.0, 1j], atol=1e-9))
        _, spec_db = t05.music_spectrum_db(t05.make_coherent_cov(), smooth=True, wrong_order=False)
        peaks, _, _ = t05.top_peaks(spec_db)
        found = sorted(deg for deg, _ in peaks)
        self.assertEqual(found, [-20.0, 25.0])


if __name__ == "__main__":
    unittest.main()
