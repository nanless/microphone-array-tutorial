"""Tests for v2.0 PDF controlled <details> routing and 3-volume hardcover export (ZH & EN)."""

from __future__ import annotations

import re
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import build_pdf, build_pdf_en

ROOT = Path(__file__).resolve().parent.parent


class ControlledDetailsPolicyTests(unittest.TestCase):
    def test_expand_summary_ref_and_omit_policies_zh_and_en(self):
        sample = (
            '<details id="hint-1" data-pdf="expand" class="core-tip">'
            '<summary id="sum-1">核心提示</summary>'
            '<p>短提示正文必须展开。</p>'
            '</details>'
            '<details id="proof-1" data-pdf="summary-ref" data-ref="卷三 §E04-02">'
            '<summary id="sum-2">完整代数推导（含 $x^2$）</summary>'
            '<p>这里是很长的冗长推导正文。</p>'
            '<details><summary>嵌套子块</summary><p>嵌套正文不应出现。</p></details>'
            '</details>'
            '<details id="audio-help" data-pdf="omit" class="audio-widget">'
            '<summary>交互试听说明</summary>'
            '<p>点击按钮试听波形。</p>'
            '<details><summary>快捷键</summary><p>空格键播放。</p></details>'
            '</details>'
            '<pre><code>&lt;details data-pdf="omit"&gt;keep&lt;/details&gt;</code></pre>'
            '<!-- <details data-pdf="omit"><summary>comment</summary></details> -->'
        )
        out = build_pdf.unwrap_details_for_pdf(sample, lang="zh")
        out_no_comments = re.sub(r"<!--.*?-->", "", out, flags=re.S)
        self.assertNotRegex(out_no_comments, r"<details\b")
        self.assertNotRegex(out_no_comments, r"</details\s*>")
        self.assertNotRegex(out_no_comments, r"<summary\b")
        build_pdf.assert_no_details_in_pdf_html(out)

        # expand: kept fully expanded
        self.assertIn('id="hint-1"', out)
        self.assertIn('class="pdf-unwrapped-details core-tip"', out)
        self.assertIn("短提示正文必须展开。", out)

        # summary-ref: collapsed to 1-line ref bar without verbose body or nested details
        self.assertIn('id="proof-1"', out)
        self.assertIn('class="pdf-summary-ref"', out)
        self.assertIn('id="sum-2"', out)
        self.assertIn("完整代数推导（含 $x^2$）", out)
        self.assertIn("→ 卷三 §E04-02", out)
        self.assertNotIn("这里是很长的冗长推导正文。", out)
        self.assertNotIn("嵌套正文不应出现。", out)

        # omit: completely omitted including nested details
        self.assertNotIn("audio-help", out)
        self.assertNotIn("交互试听说明", out)
        self.assertNotIn("点击按钮试听波形。", out)
        self.assertNotIn("空格键播放。", out)

        # protected code and comments preserved
        self.assertIn('&lt;details data-pdf="omit"&gt;keep&lt;/details&gt;', out)
        self.assertIn('<!-- <details data-pdf="omit"><summary>comment</summary></details> -->', out)

    def test_unannotated_heavy_classes_collapse_unless_explicitly_expanded_or_in_vol3(self):
        sample = (
            '<details class="exercise-solution"><summary>参考解答</summary><p>长题解正文</p></details>'
            '<details class="box deep-dive-note"><summary>深度延伸</summary><p>长延伸正文</p></details>'
            '<details class="t3-proof"><summary>定理证明</summary><p>长证明正文</p></details>'
            '<details class="t3-proof" data-pdf="expand"><summary>短证明</summary><p>显式展开正文</p></details>'
            '<details class="ordinary"><summary>普通折叠</summary><p>普通兼容正文</p></details>'
        )
        zh_body = build_pdf.unwrap_details_for_pdf(sample, lang="zh")
        self.assertEqual(len(re.findall(r'<div\b[^>]*\bclass="pdf-summary-ref\b', zh_body)), 3)
        self.assertNotIn("长题解正文", zh_body)
        self.assertNotIn("长延伸正文", zh_body)
        self.assertNotIn("长证明正文", zh_body)
        self.assertIn("显式展开正文", zh_body)
        self.assertIn("普通兼容正文", zh_body)
        self.assertIn("完整解答见卷三", zh_body)
        self.assertIn("T3 进阶轨道", zh_body)

        en_body = build_pdf.unwrap_details_for_pdf(sample, lang="en")
        self.assertEqual(len(re.findall(r'<div\b[^>]*\bclass="pdf-summary-ref\b', en_body)), 3)
        self.assertIn("Full solution in Vol. 3", en_body)
        self.assertIn("T3 track", en_body)

        # In Vol 3 solution files, unannotated heavy classes expand cleanly.
        vol3_out = build_pdf.unwrap_details_for_pdf(sample, lang="zh", expand_heavy_classes=True)
        self.assertNotIn("pdf-summary-ref", vol3_out)
        self.assertIn("长题解正文", vol3_out)
        self.assertIn("长证明正文", vol3_out)

    def test_summary_ref_links_support_urls_and_relative_solution_paths(self):
        sample = (
            '<details data-pdf="summary-ref" '
            'data-ref="../solutions/exercises/ch04_solutions.md#e04-02">'
            '<summary>E04-02 解答</summary><p>省略正文</p></details>'
            '<details data-pdf="summary-ref" '
            'data-ref="https://nanless.github.io/microphone-array-tutorial/site/04_doa-estimation.html#e04-02" '
            'data-ref-label="在线交互详解">'
            '<summary>在线版证明</summary><p>省略正文</p></details>'
        )
        unwrapped = build_pdf.unwrap_details_for_pdf(sample, lang="zh")
        self.assertIn('href="../solutions/exercises/ch04_solutions.md#e04-02"', unwrapped)
        self.assertIn('href="https://nanless.github.io/microphone-array-tutorial/site/04_doa-estimation.html#e04-02"', unwrapped)
        self.assertIn("在线交互详解", unwrapped)
        # When routed inside Volume 1, the relative solution link becomes a clean Vol 3 badge!
        routed = build_pdf.route_cross_volume_links(
            unwrapped,
            build_pdf.SRC / "04_doa-estimation.md",
            current_volume=1,
            english=False,
        )
        self.assertIn("[见卷三 E04-02]", routed)
        self.assertNotIn('href="../solutions/exercises/ch04_solutions.md#e04-02"', routed)
        # External https link remains intact.
        self.assertIn('href="https://nanless.github.io/microphone-array-tutorial/site/04_doa-estimation.html#e04-02"', routed)


class CrossVolumeLinkRouterTests(unittest.TestCase):
    def test_cross_volume_routing_zh_and_en_avoids_dead_anchors(self):
        snippet = (
            '<p>'
            '<a href="05_beamforming.md#sec-5-2">同卷波束</a> '
            '<a href="10_engineering-practice.md#sec-10-3">跨卷工程</a> '
            '<a href="16_appendix-symbols-math.html#sec-16-1">跨卷符号表</a> '
            '<a href="12_appendix-symbols-math.md#sec-16-2">旧路径附录A</a> '
            '<a href="../solutions/exercises/ch04_solutions.md#e04-02">习题全解</a> '
            '<a href="#sec-4-1">本节锚点</a> '
            '<a href="https://example.com/paper">外链</a>'
            '</p>'
            '<pre><code><a href="16_appendix-symbols-math.md">code literal</a></code></pre>'
        )
        zh_routed = build_pdf.route_cross_volume_links(
            snippet,
            build_pdf.SRC / "04_doa-estimation.md",
            current_volume=1,
            english=False,
        )
        # Same-volume, local anchor, external link, and code block remain untouched.
        self.assertIn('<a href="05_beamforming.md#sec-5-2">同卷波束</a>', zh_routed)
        self.assertIn('<a href="#sec-4-1">本节锚点</a>', zh_routed)
        self.assertIn('<a href="https://example.com/paper">外链</a>', zh_routed)
        self.assertIn('<code><a href="16_appendix-symbols-math.md">code literal</a></code>', zh_routed)
        # Cross-volume links replaced with styled non-anchor print badges.
        self.assertIn("[见卷二 §10.3]", zh_routed)
        self.assertIn("[见卷三 §16.1]", zh_routed)
        self.assertIn("[见卷三 §16.2]", zh_routed)
        self.assertIn("[见卷三 E04-02]", zh_routed)
        self.assertNotIn('href="10_engineering-practice.md#sec-10-3"', zh_routed)
        self.assertNotIn('href="16_appendix-symbols-math.html#sec-16-1"', zh_routed)
        self.assertNotIn('href="../solutions/exercises/ch04_solutions.md#e04-02"', zh_routed)

        en_routed = build_pdf.route_cross_volume_links(
            snippet,
            build_pdf_en.SRC_EN / "04_doa-estimation.md",
            current_volume=1,
            english=True,
        )
        self.assertIn("[See Vol. 2 §10.3]", en_routed)
        self.assertIn("[See Vol. 3 §16.1]", en_routed)
        self.assertIn("[See Vol. 3 §16.2]", en_routed)
        self.assertIn("[See Vol. 3 E04-02]", en_routed)

    def test_verify_internal_anchors_rejects_broken_fragment(self):
        good = '<html><body><h2 id="ch-1-sec-1-1">A</h2><a href="#ch-1-sec-1-1">go</a></body></html>'
        build_pdf.verify_internal_anchors(good)
        bad = '<html><body><h2 id="ch-1-sec-1-1">A</h2><a href="#ch-99-missing">dead</a></body></html>'
        with self.assertRaises(ValueError):
            build_pdf.verify_internal_anchors(bad)


class TocDepthAndVolumeAdaptationTests(unittest.TestCase):
    def test_toc_depth_strictly_two_levels_in_volumes_and_three_in_monograph(self):
        outline = [
            ("第 1 章", "ch-1", [
                ("1.1 节", "ch-1-sec-1-1", [("1.1.1 子节", "ch-1-sec-1-1-1")]),
            ]),
        ]
        toc2 = build_pdf.render_toc_html(outline, title="目录", max_depth=2)
        self.assertIn('data-toc-depth="2"', toc2)
        self.assertIn('<ul class="sec">', toc2)
        self.assertIn("#ch-1-sec-1-1", toc2)
        self.assertNotIn('<ul class="subsec">', toc2)
        self.assertNotIn("#ch-1-sec-1-1-1", toc2)

        toc3 = build_pdf.render_toc_html(outline, title="目录", max_depth=3)
        self.assertNotIn("data-toc-depth", toc3)
        self.assertIn('<ul class="subsec">', toc3)
        self.assertIn("#ch-1-sec-1-1-1", toc3)

    def test_vol1_adapts_when_ch00_math_foundations_is_removed(self):
        with tempfile.TemporaryDirectory(prefix="v2-vol1-noch00-") as tmpdir:
            tmp_chapters = Path(tmpdir) / "chapters"
            tmp_chapters.mkdir()
            for fname in build_pdf.VOLUME_SPECS[1]["chapters"]:
                if fname == "00_math-foundations.md":
                    continue
                shutil.copy2(build_pdf.SRC / fname, tmp_chapters / fname)
            entries = build_pdf.resolve_volume_entries(1, english=False, src_dir=tmp_chapters)
            names = [e["name"] for e in entries]
            self.assertNotIn("00_math-foundations.md", names)
            self.assertEqual(names[0], "00_overview.md")
            self.assertEqual(names[1], "00a_quickstart.md")
            self.assertEqual(names[2], "01_problem-definition.md")
            self.assertEqual(names[-1], "09_source-tracking.md")

    def test_vol3_auto_assembles_solutions_exercises_when_present(self):
        with tempfile.TemporaryDirectory(prefix="v2-vol3-sols-") as tmpdir:
            tmp_sol = Path(tmpdir) / "solutions" / "exercises"
            tmp_sol.mkdir(parents=True)
            (tmp_sol / "ch01_solutions.md").write_text(
                "# 第 1 章习题全解\n\n"
                "<a id=\"e01-01\"></a>\n\n"
                "## 1.1 题目 E01-01 解答\n\n"
                "参考正见 [第 1 章](../../chapters/01_problem-definition.md#sec-1-1)。\n\n"
                "<details class=\"exercise-solution\"><summary>详细步骤</summary>\n\n"
                "这里在卷三应该完整展开：$x = 1 + 1 = 2$。\n\n"
                "</details>\n",
                encoding="utf-8",
            )
            page, outline = build_pdf.build_volume_html(
                3, build_date="2026-12-27", solutions_dir=tmp_sol
            )
            self.assertEqual(outline[0][1], "sol-ch01-solutions")
            self.assertEqual(outline[0][0], "第 1 章习题全解")
            self.assertIn("这里在卷三应该完整展开", page)
            self.assertIn("[见卷一 §1.1]", page)
            self.assertIn('id="sol-ch01-solutions-e01-01"', page)
            self.assertIn('data-toc-depth="2"', page)
            self.assertNotIn('<ul class="subsec">', page)
            self.assertIn("卷三完", page)
            build_pdf.assert_no_details_in_pdf_html(page)
            build_pdf.verify_internal_anchors(page)


class VolumesHtmlOnlySmokeTests(unittest.TestCase):
    def test_cli_volumes_html_only_smoke_build_zh_and_en(self):
        with tempfile.TemporaryDirectory(prefix="v2-pdf-smoke-") as tmpdir:
            out_dir = Path(tmpdir)

            def _run_retry(fn, argv):
                for _attempt in range(3):
                    try:
                        fn(argv)
                        return
                    except SystemExit as exc:
                        msg = str(exc)
                        if "changed" not in msg and "is stale" not in msg:
                            raise
                fn(argv)

            # Build all 3 ZH volumes via CLI (--volumes --html-only)
            _run_retry(build_pdf.main, ["--volumes", "--html-only", "--build-date", "2026-12-27", "--out-dir", str(out_dir)])
            # Build all 3 EN volumes via CLI (--volumes --html-only)
            _run_retry(build_pdf_en.main, ["--volumes", "--html-only", "--build-date", "2026-12-27", "--out-dir", str(out_dir)])

            for vol_num, zh_end, en_end in (
                (1, "卷一完", "End of Volume 1"),
                (2, "卷二完", "End of Volume 2"),
                (3, "卷三完", "End of Volume 3"),
            ):
                for lang, fname, end_marker in (
                    ("zh", f"combined-vol{vol_num}.html", zh_end),
                    ("en", f"combined-vol{vol_num}-en.html", en_end),
                ):
                    with self.subTest(lang=lang, volume=vol_num):
                        html_path = out_dir / fname
                        self.assertTrue(html_path.is_file(), f"Missing {html_path}")
                        html = html_path.read_text(encoding="utf-8")
                        build_pdf.assert_no_details_in_pdf_html(html)
                        build_pdf.verify_internal_anchors(html)
                        # Strict 2-level visible print TOC
                        self.assertIn('data-toc-depth="2"', html)
                        self.assertIn('<ul class="sec">', html)
                        self.assertNotIn('<ul class="subsec">', html)
                        # Complete 3-level sidebar bookmark outline still preserved in HTML headings
                        outline = build_pdf.outline_from_html(html)
                        self.assertGreater(len(outline), 0)
                        n_subsecs = sum(len(subs) for _, _, secs in outline for _, _, subs in secs)
                        self.assertGreater(n_subsecs, 0, f"Volume {vol_num} ({lang}) lost 3rd-level outline headings")
                        # Cross-volume reference badges present and non-empty
                        self.assertIn('class="pdf-cross-vol-badge"', html)
                        self.assertIn(end_marker, html)
                        # Unique HTML IDs
                        ids = re.findall(r'\bid=["\']([^"\']+)["\']', html)
                        self.assertEqual(len(ids), len(set(ids)))

            # Verify single-volume selector (--volume 2 --html-only) works standalone
            single_dir = out_dir / "single"
            _run_retry(build_pdf.main, ["--volume", "2", "--html-only", "--build-date", "2026-12-27", "--out-dir", str(single_dir)])
            self.assertTrue((single_dir / "combined-vol2.html").is_file())
            self.assertFalse((single_dir / "combined-vol1.html").is_file())
            self.assertFalse((single_dir / "combined-vol3.html").is_file())

    def test_volume_and_monograph_size_limits_and_css_guards(self):
        self.assertEqual(build_pdf.MAX_VOLUME_PDF_BYTES, 25 * 1024 * 1024)
        self.assertEqual(build_pdf.MAX_MONOGRAPH_PDF_BYTES, 50 * 1024 * 1024)
        for css in (build_pdf.CSS, build_pdf_en.CSS_EN):
            self.assertIn(".pdf-summary-ref{", css)
            self.assertIn(".pdf-cross-vol-badge{", css)


if __name__ == "__main__":
    unittest.main()
