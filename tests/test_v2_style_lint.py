"""Unit tests for v2.0 upgrades in scripts/style_lint.py:
1. English 6 redline gates (en_circled_num, en_residual_cjk, >60-word sentence check
   across prose/lists/blockquotes without elif swallowing, en_chinglish_cliche,
   en_term_drift, en_answer_label_mix, plus summary table columns Sent>60/Cliche/Term).
2. --figures-audit expansion (pedagogy_figures_part*.py, redraw_room_results.py,
   fontsize < 8.5, bare ASCII '->' in plot text, same-function mixed +j/-j exp hint).
3. --symbol-audit (N1-N10: bare \\epsilon, \\color/\\textcolor, STFT subscript split,
   hardcoded PDF page counts).
4. --citation-audit (read-only arXiv ID validity, DOI syntax & CJK attachment,
   ZH/EN paired URL parity ignoring ?lang=en and site_en).
"""
from __future__ import annotations

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import style_lint


class TestEnglishRedlineGates(unittest.TestCase):
    def test_en_circled_num_hard_fail_and_fenced_code_exemption(self):
        bad = (
            "🌐 [简体中文](../chapters/01.md) ｜ **English**\n\n"
            "Follow steps ① and ②, then verify ❶, ⑴, ⒈, and ㈠ in order.\n"
            "```python\n"
            "# Inside code block: ① ② ③ must be ignored\n"
            "```\n"
        )
        rep = style_lint.lint_text(bad, "chapters_en/demo.md", english=True)
        circled = [f for f in rep.hard_fails if f.rule == "en_circled_num"]
        self.assertEqual(len(circled), 6)
        self.assertTrue(all(f.line == 3 for f in circled))

        # Chinese mode should not trigger en_circled_num
        rep_zh = style_lint.lint_text(bad, "chapters/demo.md", english=False)
        self.assertEqual([f for f in rep_zh.hard_fails if f.rule == "en_circled_num"], [])

    def test_en_residual_cjk_hard_fail_skips_lang_bar_code_and_urls(self):
        sample = (
            "# Chapter 1\n"
            "\n"
            "🌐 [简体中文](../chapters/01.md) ｜ **English**\n"
            "\n"
            "---\n"
            "Line 6 leaks 残留汉字 and fullwidth punctuation。Here is clean prose.\n"
            "URL with CJK is masked: https://example.org/路径/中文\n"
            "```text\n"
            "代码块里的中文不应该触发。\n"
            "```\n"
        )
        rep = style_lint.lint_text(sample, "chapters_en/demo.md", english=True)
        cjk_fails = [f for f in rep.hard_fails if f.rule == "en_residual_cjk"]
        self.assertEqual(len(cjk_fails), 2)
        self.assertTrue(all(f.line == 6 for f in cjk_fails))

        # Clean English file with Chinese language bar in lines 1..5 passes with 0 hard fails
        clean = (
            "# Chapter 1\n\n"
            "🌐 [简体中文](../chapters/01.md) ｜ **English**\n\n"
            "---\n"
            "Completely clean English prose with ASCII punctuation only.\n"
        )
        rep_clean = style_lint.lint_text(clean, "chapters_en/clean.md", english=True)
        self.assertEqual(rep_clean.hard_fails, [])

    def test_en_long_sentence_80_word_limit_covers_prose_lists_quotes_and_not_swallowed(self):
        # 80 words exact -> OK; 81 words -> en_long_sentence
        sent_80 = " ".join(["signal"] * 80) + "."
        sent_81 = " ".join(["signal"] * 81) + "."
        rep_80 = style_lint.lint_text(sent_80, "en.md", english=True)
        self.assertEqual(rep_80.soft_counts["en_long_sentence"], 0)

        rep_81 = style_lint.lint_text(sent_81, "en.md", english=True)
        self.assertEqual(rep_81.soft_counts["en_long_sentence"], 1)
        self.assertEqual(rep_81.soft_counts["long_para"], 0)

        # >240-word paragraph with an 85-word sentence MUST emit BOTH long_para and en_long_sentence
        mega_para = (
            " ".join(["array"] * 85)
            + ". "
            + " ".join(["phase"] * 80)
            + ". "
            + " ".join(["gain"] * 80)
            + "."
        )
        rep_mega = style_lint.lint_text(mega_para, "en.md", english=True)
        self.assertEqual(rep_mega.soft_counts["long_para"], 1)
        self.assertEqual(rep_mega.soft_counts["en_long_sentence"], 1)

        # Bullet list item, numbered list item, and blockquote with >80-word sentences MUST be caught
        list_and_quote = (
            "- Short item.\n"
            "- " + " ".join(["beamformer"] * 82) + ".\n"
            "1. " + " ".join(["microphone"] * 83) + ".\n\n"
            "> " + " ".join(["steering"] * 84) + ".\n"
        )
        rep_lq = style_lint.lint_text(list_and_quote, "en.md", english=True)
        long_sents = [w for w in rep_lq.soft_warnings if w.rule == "en_long_sentence"]
        self.assertEqual(rep_lq.soft_counts["en_long_sentence"], 3)
        self.assertEqual([w.line for w in long_sents], [2, 3, 5])

    def test_en_sentence_splitter_protects_abbreviations_and_decimals(self):
        # Long single sentence stuffed with abbreviations and decimals must NOT be falsely split
        # into tiny fragments; it has >80 words and must still be caught as one >80-word sentence.
        prose_with_abbrs = (
            "As derived in Eq. (3-1), Eqs. (3-2), Fig. 4, Figs. 5, Sec. 2, Tab. 1, "
            "App. A, and Ch. 3 by Smith et al. (e.g. narrowband, i.e. 1.5 kHz vs. 3.14 kHz, "
            "approx. 0.05 m spacing, resp. 2.75 ms delay, cf. classic array theory), "
            + " ".join(["wavelength"] * 55)
            + "."
        )
        rep = style_lint.lint_text(prose_with_abbrs, "en.md", english=True)
        self.assertEqual(rep.soft_counts["en_long_sentence"], 1)

        # Two short sentences containing abbreviations and decimals stay well under 80 words
        short_clean = (
            "Compare Eq. (1-1), Fig. 2, Sec. 3, Tab. 4, App. A, and Ch. 5 at 3.14 kHz "
            "(e.g. 0.04 m vs. 0.08 m, approx. 1.5 dB, resp. 2.5 dB). "
            "See Smith et al. and cf. standard results, i.e. broadside gain."
        )
        rep_ok = style_lint.lint_text(short_clean, "en.md", english=True)
        self.assertEqual(rep_ok.soft_counts["en_long_sentence"], 0)

    def test_en_chinglish_cliche_term_drift_and_answer_label_mix(self):
        sample = (
            "It is worth noting that array processing plays an important role here. "
            "As shown in the figure above, with the rapid development of smart speakers, "
            "concretely and correspondingly, note specifically that the aforementioned model drifts.\n\n"
            "Avoid protection delay, sub-band mismatch, sample rate offset, and acoustic echo canceler.\n"
            "Also avoid Key Answer Points and Worked Calculation in English prose.\n\n"
            "- **Answer**: Use a 4 cm spacing.\n"
            "- **Solution**: Verify the phase shift.\n"
        )
        rep = style_lint.lint_text(sample, "chapters_en/sample.md", english=True)
        self.assertEqual(rep.hard_fails, [])
        self.assertEqual(rep.soft_counts["en_cliche"], 8)
        self.assertEqual(rep.soft_counts["en_term_drift"], 6)
        self.assertEqual(rep.soft_counts["en_answer_label_mix"], 1)

        # Clean terminology and uniform answer labels must produce zero warnings
        clean = (
            "Array geometry controls spatial resolution. Use prediction delay, subband processing, "
            "sampling-rate offset estimation, and an acoustic echo canceller.\n\n"
            "- **Hint**: Check the Nyquist spacing first.\n"
            "- **Solution**: Use a 4 cm spacing.\n"
            "- **Solution**: Verify the phase shift.\n"
        )
        rep_clean = style_lint.lint_text(clean, "chapters_en/clean.md", english=True)
        self.assertEqual(rep_clean.soft_counts["en_cliche"], 0)
        self.assertEqual(rep_clean.soft_counts["en_term_drift"], 0)
        self.assertEqual(rep_clean.soft_counts["en_answer_label_mix"], 0)

    def test_summary_table_columns_and_strict_blocks_en_soft_warnings(self):
        with tempfile.TemporaryDirectory(prefix="style_lint_en_") as tmp:
            p = Path(tmp) / "sample.md"
            p.write_text("Avoid protection delay in WPE.\n", encoding="utf-8")

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_normal = style_lint.main(["--en", str(p)])
            out = buf.getvalue()
            self.assertEqual(rc_normal, 0)
            self.assertIn("Sent>80", out)
            self.assertIn("Cliche", out)
            self.assertIn("Term", out)
            self.assertIn("DupH", out)

            buf_strict = io.StringIO()
            with contextlib.redirect_stdout(buf_strict):
                rc_strict = style_lint.main(["--en", "--strict", str(p)])
            self.assertEqual(rc_strict, 1)


class TestFiguresAuditUpgrades(unittest.TestCase):
    def test_discover_figure_scripts_includes_pedagogy_and_redraw_room(self):
        scripts = {p.name for p in style_lint.discover_figure_scripts(ROOT)}
        for expected in (
            "make_figures.py",
            "pedagogy_figures_part1.py",
            "pedagogy_figures_part2.py",
            "pedagogy_figures_part3.py",
            "pedagogy_figures_part4.py",
            "redraw_room_results.py",
        ):
            self.assertIn(expected, scripts)

    def test_figures_audit_detects_small_fontsize_ascii_arrow_and_mixed_exp(self):
        fake_script = '''
import numpy as np

def draw_bad_plot(ax) -> None:
    """Docstring arrow input -> output must be ignored."""
    x = np.einsum("ij,jk->ik", np.eye(2), np.eye(2))
    ax.annotate("", xy=(1, 1), xytext=(0, 0), arrowprops=dict(arrowstyle="->"))
    ax.annotate("", xy=(1, 1), xytext=(0, 0), arrowprops={"arrowstyle": "<->"})
    ax.text(0.1, 0.2, "Eigenvalues -> DOA", fontsize=7.0)
    ax.set_title("OK size", fontsize=8.5)
    style = {"fontsize": 8.2}
    # fontsize=6.0 in comment must be ignored
    a_pos = np.exp(1j * np.pi * x)
    a_neg = np.exp(-1j * np.pi * x)
    return a_pos, a_neg, style

def draw_clean_pos(x):
    return np.exp(1j * x)

def draw_clean_neg(x):
    return np.exp(-1j * x)
'''
        rep = style_lint.audit_figure_script_text(fake_script, "scripts/fake_fig.py")
        # fontsize=7.0 and "fontsize": 8.2 caught; fontsize=8.5 and comment ignored
        self.assertEqual(len(rep.small_fontsize_findings), 2)
        # Only "Eigenvalues -> DOA" caught; docstring, einsum, arrowstyle, return annotation ignored
        self.assertEqual(len(rep.ascii_arrow_findings), 1)
        self.assertIn("Eigenvalues -> DOA", rep.ascii_arrow_findings[0].detail)
        # Only draw_bad_plot mixes +j and -j; draw_clean_pos / draw_clean_neg are separate functions
        self.assertEqual(len(rep.mixed_exp_findings), 1)
        self.assertIn("draw_bad_plot", rep.mixed_exp_findings[0].detail)


class TestSymbolCharterAudit(unittest.TestCase):
    def test_symbol_audit_catches_bare_epsilon_color_stft_split_and_pdf_pages(self):
        sample = (
            "Diagonal loading uses $\\epsilon$ instead of $\\varepsilon$ and \\color{red}{highlight}.\n"
            "Also $\\textcolor{blue}{x}$ and WPE spectrum $X(n, f)$ plus AEC $W_p(k,m)$.\n"
            "Compiled PDF currently has 1,667 页 (English edition: 1,889 pages).\n"
            "Clean reference: see Smith (2020), pages 12-24, and $X_m[k, \\ell]$ with $\\varepsilon$.\n"
            "```latex\n"
            "% Code block exemptions: \\epsilon \\color{red}{x} $X(n,f)$ 1,667 页\n"
            "```\n"
        )
        findings = style_lint.audit_symbol_charter(sample, "chapters/demo.md")
        by_rule: dict[str, list[style_lint.Finding]] = {}
        for f in findings:
            by_rule.setdefault(f.rule, []).append(f)

        self.assertEqual(len(by_rule.get("bare_epsilon", [])), 1)
        self.assertEqual(len(by_rule.get("hardcoded_math_color", [])), 2)
        self.assertEqual(len(by_rule.get("stft_subscript_split", [])), 2)
        self.assertEqual(len(by_rule.get("hardcoded_pdf_pages", [])), 2)

    def test_symbol_audit_does_not_affect_default_lint_text(self):
        sample = "Use $\\epsilon$ and $X(n, f)$ with 1,667 页.\n"
        rep = style_lint.lint_text(sample, "chapters/demo.md", english=False)
        self.assertEqual(rep.hard_fails, [])
        self.assertEqual(rep.soft_warnings, [])


class TestCitationAudit(unittest.TestCase):
    def test_arxiv_and_doi_validation_positive_and_negative_cases(self):
        sample = (
            "Valid modern 5-digit: https://arxiv.org/abs/2203.14409v1\n"
            "Valid html fragment: https://arxiv.org/html/2110.03010v3#S4.SS1\n"
            "Valid pre-2015 4-digit: https://arxiv.org/abs/1412.6980\n"
            "Valid legacy: https://arxiv.org/abs/cs/0601001\n"
            "Invalid month 13: https://arxiv.org/abs/2313.12345\n"
            "Invalid month 00: https://arxiv.org/abs/2200.12345\n"
            "Invalid YY>=15 4-digit: https://arxiv.org/pdf/2005.1234.pdf\n"
            "Invalid 6-digit: https://arxiv.org/abs/2401.123456\n"
            "Valid DOI URL: https://doi.org/10.1109/PROC.1978.10837.\n"
            "Valid DOI tag: doi:10.1121/1.4871181\n"
            "Invalid DOI with CJK punct: https://doi.org/10.1109/TASLP.2020.1234567。\n"
            "Invalid DOI syntax: https://doi.org/11.9999/not-a-doi\n"
            "```text\n"
            "https://arxiv.org/abs/2399.1234 https://doi.org/10.1109/bad。\n"
            "```\n"
        )
        findings = style_lint.audit_citations_text(sample, "chapters/demo.md")
        bad_arxiv = [f for f in findings if f.rule == "invalid_arxiv"]
        bad_doi = [f for f in findings if f.rule == "invalid_doi"]
        self.assertEqual(len(bad_arxiv), 4)
        self.assertEqual([f.line for f in bad_arxiv], [5, 6, 7, 8])
        self.assertEqual(len(bad_doi), 2)
        self.assertEqual([f.line for f in bad_doi], [11, 12])

    def test_bilingual_url_parity_strips_lang_en_and_site_en(self):
        zh = (
            "Docs: https://example.org/site/ch01.html and https://example.org/api\n"
            "Shared paper: https://arxiv.org/abs/2203.14409\n"
            "Mirror only in ZH: https://pypi.tuna.tsinghua.edu.cn/simple\n"
        )
        en = (
            "Docs: https://example.org/site_en/ch01.html and https://example.org/api?lang=en\n"
            "Shared paper: https://arxiv.org/abs/2203.14409\n"
            "Extra in EN: https://example.org/en-only\n"
        )
        findings = style_lint.audit_url_parity(zh, en, "chapters{,_en}/demo.md")
        self.assertEqual(len(findings), 2)
        details = [f.detail for f in findings]
        self.assertTrue(any("only in chapters: https://pypi.tuna.tsinghua.edu.cn/simple" in d for d in details))
        self.assertTrue(any("only in chapters_en: https://example.org/en-only" in d for d in details))

    def test_cli_combined_en_citation_and_symbol_audit(self):
        with tempfile.TemporaryDirectory(prefix="style_lint_combo_") as tmp:
            root = Path(tmp)
            (root / "chapters").mkdir()
            (root / "chapters_en").mkdir()
            (root / "chapters" / "01_demo.md").write_text(
                "Paper: https://arxiv.org/abs/2203.14409\n", encoding="utf-8"
            )
            en_file = root / "chapters_en" / "01_demo.md"
            en_file.write_text(
                "Paper: https://arxiv.org/abs/2313.1234\nUse $\\epsilon$ here.\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_info = style_lint.main(["--en", "--citation-audit", "--symbol-audit", str(en_file)])
            out = buf.getvalue()
            self.assertEqual(rc_info, 0)
            self.assertIn("SYMBOL CHARTER AUDIT", out)
            self.assertIn("bare_epsilon", out)
            self.assertIn("EXTERNAL CITATION AUDIT", out)
            self.assertIn("invalid_arxiv", out)
            self.assertIn("url_parity_mismatch", out)

            buf_strict = io.StringIO()
            with contextlib.redirect_stdout(buf_strict):
                rc_strict = style_lint.main(
                    ["--en", "--citation-audit", "--symbol-audit", "--strict", str(en_file)]
                )
            self.assertEqual(rc_strict, 1)


class TestDefaultStrictAuditsGate(unittest.TestCase):
    def test_default_strict_runs_layer1_symbol_link_in_zh_and_all_four_in_en(self):
        with tempfile.TemporaryDirectory(prefix="style_lint_defaults_") as tmp:
            root = Path(tmp)
            (root / "chapters").mkdir()
            (root / "chapters_en").mkdir()

            zh_leak = root / "chapters" / "01_demo.md"
            zh_leak.write_text(
                "详见 `quality_check.py` 与 $\\epsilon$，以及 [急救卡](../deep-dives/math-toolbox.md)。\n"
                "参考 https://arxiv.org/abs/2203.14409。\n",
                encoding="utf-8",
            )
            en_file = root / "chapters_en" / "01_demo.md"
            en_file.write_text(
                "See https://arxiv.org/abs/2313.1234 and clean prose.\n",
                encoding="utf-8",
            )

            # ZH default --strict (no extra audit flags): runs layer1 + symbol + link, skips citation
            buf_zh = io.StringIO()
            with contextlib.redirect_stdout(buf_zh):
                rc_zh = style_lint.main(["--strict", str(zh_leak)])
            out_zh = buf_zh.getvalue()
            self.assertEqual(rc_zh, 1)
            self.assertIn("STYLE LINT SUMMARY", out_zh)
            self.assertIn("LAYER 1 LEAK AUDIT", out_zh)
            self.assertIn("SYMBOL CHARTER AUDIT", out_zh)
            self.assertIn("CROSS-LAYER DEEP-LINK AUDIT", out_zh)
            self.assertNotIn("EXTERNAL CITATION AUDIT", out_zh)

            # Disable all three default ZH audits via --no-* flags -> passes cleanly
            buf_zh_off = io.StringIO()
            with contextlib.redirect_stdout(buf_zh_off):
                rc_zh_off = style_lint.main(
                    [
                        "--strict",
                        "--no-layer1-audit",
                        "--no-symbol-audit",
                        "--no-link-audit",
                        str(zh_leak),
                    ]
                )
            self.assertEqual(rc_zh_off, 0)

            # EN default --strict (no extra audit flags): runs all 4 strict audits including citation
            buf_en = io.StringIO()
            with contextlib.redirect_stdout(buf_en):
                rc_en = style_lint.main(["--en", "--strict", str(en_file)])
            out_en = buf_en.getvalue()
            self.assertEqual(rc_en, 1)
            self.assertIn("LAYER 1 LEAK AUDIT", out_en)
            self.assertIn("SYMBOL CHARTER AUDIT", out_en)
            self.assertIn("EXTERNAL CITATION AUDIT", out_en)
            self.assertIn("CROSS-LAYER DEEP-LINK AUDIT", out_en)
            self.assertIn("invalid_arxiv", out_en)

            # --no-citation-audit disables citation audit in --en mode; --no-strict-audits disables all
            buf_en_nocit = io.StringIO()
            with contextlib.redirect_stdout(buf_en_nocit):
                rc_en_nocit = style_lint.main(["--en", "--strict", "--no-citation-audit", str(en_file)])
            self.assertEqual(rc_en_nocit, 0)
            self.assertNotIn("EXTERNAL CITATION AUDIT", buf_en_nocit.getvalue())

            buf_en_all_off = io.StringIO()
            with contextlib.redirect_stdout(buf_en_all_off):
                rc_en_all_off = style_lint.main(["--en", "--strict", "--no-strict-audits", str(en_file)])
            self.assertEqual(rc_en_all_off, 0)
            self.assertNotIn("LAYER 1 LEAK AUDIT", buf_en_all_off.getvalue())
            self.assertNotIn("SYMBOL CHARTER AUDIT", buf_en_all_off.getvalue())
            self.assertNotIn("EXTERNAL CITATION AUDIT", buf_en_all_off.getvalue())
            self.assertNotIn("CROSS-LAYER DEEP-LINK AUDIT", buf_en_all_off.getvalue())

    def test_layer1_audit_skips_non_layer1_paths_without_false_positive(self):
        with tempfile.TemporaryDirectory(prefix="style_lint_non_l1_") as tmp:
            root = Path(tmp)
            sol_dir = root / "solutions" / "exercises"
            sol_dir.mkdir(parents=True)
            sol_file = sol_dir / "ch01.md"
            # Contains script/filename mentions that are completely legal outside Layer 1
            sol_file.write_text(
                "运行 `quality_check.py` 与 `MANIFEST.json` 核对结果。\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = style_lint.main(["--strict", str(sol_file)])
            self.assertEqual(rc, 0, msg=buf.getvalue())
            self.assertNotIn("LAYER 1 LEAK AUDIT", buf.getvalue())


class TestWave0LintReforms(unittest.TestCase):
    def test_strip_inline_math_and_relaxed_thresholds(self):
        self.assertEqual(style_lint.PROSE_CHAR_LIMIT, 650)
        self.assertEqual(style_lint.EN_PROSE_WORD_LIMIT, 240)
        self.assertEqual(style_lint.EN_SINGLE_SENTENCE_PARA_WORD_LIMIT, 120)
        self.assertEqual(style_lint.EN_SINGLE_SENTENCE_WORD_LIMIT, 80)
        self.assertEqual(style_lint.SURVEY_WALL_CHAR_LIMIT, 500)
        self.assertEqual(style_lint.SURVEY_WALL_MIN_YEARS, 5)

        # Inline & display math collapse to compact 2-char token, preserving inline code and escaped \$
        raw = r"设 $\mathbf R_{xx} = \mathbb{E}[\vec x\vec x^H]$ 且 $$w=\mathbf R^{-1}\vec a$$，代码 `$10` 与 \$20 不受影响。"
        stripped = style_lint._strip_inline_math(raw)
        self.assertEqual(stripped, r"设 fm 且 fm，代码 `$10` 与 \$20 不受影响。")

        # Math-dense Chinese derivation paragraph (~180 visible CJK chars + >600 raw LaTeX chars) must NOT warn
        heavy_math = " $" + " + ".join(r"\mathbf R_{xx}^{-1}\vec a(\theta_k)" for _ in range(30)) + "$ "
        zh_para = "这是一段公式密集的阵列推导正文，" * 10 + heavy_math + "结论清晰且不超过可见字数上限。"
        self.assertGreater(len(zh_para), 700)
        rep_zh = style_lint.lint_text(zh_para, "chapters/math_dense.md", english=False)
        self.assertEqual(rep_zh.soft_counts["long_para"], 0)

        # Truly long Chinese prose (>650 visible chars without math) still warns
        zh_long = "阵元间距与波束主瓣宽度密切相关。" * 45
        rep_zh_long = style_lint.lint_text(zh_long, "chapters/too_long.md", english=False)
        self.assertEqual(rep_zh_long.soft_counts["long_para"], 1)

        # Survey wall now requires >500 visible chars AND >=5 years
        wall_4y = "经典文献综述涵盖 2018、2019、2020 与 2021 的阵列进展。" + ("补充背景叙述。" * 75)
        self.assertEqual(style_lint.lint_text(wall_4y, "chapters/wall4.md").soft_counts["survey_wall"], 0)
        wall_5y = "早期研究涵盖 2018、2019、2020、2021 与 2022 的多通道方法。" + ("补充背景叙述。" * 75)
        self.assertEqual(style_lint.lint_text(wall_5y, "chapters/wall5.md").soft_counts["survey_wall"], 1)

    def test_layer1_narrowed_allows_upstream_and_micro_toys_but_blocks_internal_scripts(self):
        sample = (
            "## Industrial Implementations\n\n"
            "WebRTC AEC3 implements `Subtractor` (`subtractor.cc`, `webrtc_vad.h`), "
            "SpeexDSP implements MDF in `mdf.c`, ODAS implements SSL in `mod_ssl.c`, "
            "and our beginner script `toy01_two_mic_delay.py` demonstrates TDOA.\n\n"
            "Forbidden internal files: `test_codes_aec.py`, `test_micro_toys_part1.py`, "
            "`audit_links.py`, `check_room_assets.py`, `run_portable_ci.py`, "
            "`quality_check_en.py`, `style_lint.py`, `build_site.py`, `build_pdf_en.py`, "
            "`make_v2_intuition_figures.py`, `MANIFEST.json`, `SOURCES.lock.json`.\n"
        )
        findings = style_lint.audit_layer1_leaks(sample, "chapters/06_aec.md")
        joined = "\n".join(f.detail for f in findings)
        for allowed in ("subtractor.cc", "webrtc_vad.h", "mdf.c", "mod_ssl.c", "toy01_two_mic_delay.py"):
            self.assertNotIn(allowed, joined)
        for blocked in (
            "test_codes_aec.py",
            "test_micro_toys_part1.py",
            "audit_links.py",
            "check_room_assets.py",
            "run_portable_ci.py",
            "quality_check_en.py",
            "style_lint.py",
            "build_site.py",
            "build_pdf_en.py",
            "make_v2_intuition_figures.py",
            "MANIFEST.json",
            "SOURCES.lock.json",
        ):
            self.assertIn(blocked, joined)

    def test_details_tag_guard_hard_fail(self):
        sample = (
            "Normal top-level numbered equation is fine:\n\n"
            "$$y = x.\\tag{9-1}$$\n\n"
            "<details class=\"tutorial-details\">\n"
            "<summary>Deep dive</summary>\n\n"
            "Inline code `\\tag{9-99}` is ignored, but real math tag fails:\n\n"
            "$$r^+ = \\frac{r(1-p_D)}{1-rp_D}.\\tag{9-21}$$\n"
            "</details>\n\n"
            "```markdown\n"
            "<details><summary>Code sample</summary>$$a=b\\tag{9-88}$$</details>\n"
            "```\n"
        )
        rep = style_lint.lint_text(sample, "chapters/09_demo.md", english=False)
        guard_fails = [f for f in rep.hard_fails if f.rule == "details_tag_guard"]
        self.assertEqual(len(guard_fails), 1)
        self.assertEqual(guard_fails[0].line, 10)
        self.assertIn(r"\tag{9-21}", guard_fails[0].detail)

        # CLI must return non-zero even without --strict
        with tempfile.TemporaryDirectory(prefix="style_lint_details_tag_") as tmp:
            p = Path(tmp) / "bad.md"
            p.write_text(sample, encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = style_lint.main(["--no-strict-audits", str(p)])
            self.assertEqual(rc, 1)
            self.assertIn("details_tag_guard", buf.getvalue())

    def test_hint_dedup_audit_soft_warning(self):
        sample_zh = (
            "- **思考切入点**：先写出协方差矩阵，再做特征分解。\n"
            "- **思考切入点**：先写出协方差矩阵，再做特征分解。\n"
            "- **思考切入点**：先写出协方差矩阵，再做特征分解。\n"
            "- **思考切入点**：只重复两次不应告警。\n"
            "- **思考切入点**：只重复两次不应告警。\n"
        )
        rep_zh = style_lint.lint_text(sample_zh, "chapters/demo.md", english=False)
        self.assertEqual(rep_zh.hard_fails, [])
        self.assertEqual(rep_zh.soft_counts["duplicate_hint"], 1)
        dup_w = [w for w in rep_zh.soft_warnings if w.rule == "duplicate_hint"]
        self.assertEqual(len(dup_w), 1)
        self.assertIn("repeated 3x", dup_w[0].detail)
        self.assertIn("1, 2, 3", dup_w[0].detail)

        sample_en = (
            "- **Starting angle**: Compute the steering vector first.\n"
            "- **Starting angle**: Compute the steering vector first.\n"
            "- **Starting angle**: Compute the steering vector first.\n"
            "- **Starting hint**: Check spatial cutoff before MagLS.\n"
            "- **Starting hint**: Check spatial cutoff before MagLS.\n"
            "- **Starting hint**: Check spatial cutoff before MagLS.\n"
        )
        rep_en = style_lint.lint_text(sample_en, "chapters_en/demo.md", english=True)
        self.assertEqual(rep_en.soft_counts["duplicate_hint"], 2)

    def test_cross_layer_anchor_verify_in_link_audit(self):
        with tempfile.TemporaryDirectory(prefix="style_lint_xanchor_") as tmp:
            root = Path(tmp)
            (root / "chapters").mkdir()
            (root / "deep-dives").mkdir()
            (root / "ecosystem").mkdir()

            (root / "deep-dives" / "math-toolbox.md").write_text(
                '# 统一数学工具箱\n\n<a name="card-m01"></a>\n\n## M-01 复内积\n',
                encoding="utf-8",
            )
            (root / "deep-dives" / "aec-advanced-filters.md").write_text(
                "# AEC 进阶\n\n## 一、六代线性自适应滤波演进全景\n\n### 2.1 互补掩膜算子\n",
                encoding="utf-8",
            )
            (root / "ecosystem" / "frontiers.md").write_text(
                "# 生态年鉴\n\n## 三、ITU-T 与行业声学评测标准 2026 版次追踪\n\n### 1.1 赛历\n",
                encoding="utf-8",
            )
            ch = root / "chapters" / "06_aec.md"
            ch.write_text(
                "Valid HTML anchor: [M-01](../deep-dives/math-toolbox.md#card-m01)\n"
                "Valid sec-x-y: [2.1](../deep-dives/aec-advanced-filters.md#sec-2-1)\n"
                "Valid ZH slug: [一](../deep-dives/aec-advanced-filters.md#一六代线性自适应滤波演进全景)\n"
                "Valid ecosystem slug: [标准](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)\n"
                "Valid ecosystem sec: [1.1](../ecosystem/frontiers.md#sec-1-1)\n"
                "Broken HTML anchor: [M-99](../deep-dives/math-toolbox.md#card-m99)\n"
                "Broken deep-dive slug: [Bad](../deep-dives/aec-advanced-filters.md#does-not-exist)\n"
                "Broken ecosystem anchor: [BadEco](../ecosystem/frontiers.md#sec-9-9)\n"
                "Nonexistent file skipped gracefully: [Future](../deep-dives/not-created-yet.md#foo)\n",
                encoding="utf-8",
            )

            findings = style_lint.audit_cross_layer_links(
                ch.read_text(encoding="utf-8"),
                "chapters/06_aec.md",
                source_path=ch,
            )
            broken = [f for f in findings if f.rule == "broken_cross_layer_anchor"]
            self.assertEqual(len(broken), 3)
            self.assertEqual([f.line for f in broken], [6, 7, 8])

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = style_lint.main(
                    ["--strict", "--no-layer1-audit", "--no-symbol-audit", "--link-audit", str(ch)]
                )
            self.assertEqual(rc, 1)
            self.assertIn("broken_cross_layer_anchor", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
