"""Tests for Phase 5 PDF publication upgrades (pagination /Artifact, cover SVG, audio anchors, <details> unwrapping)."""

from __future__ import annotations

import io
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream

from scripts import build_pdf, build_pdf_en, build_site, quality_check

ROOT = Path(__file__).resolve().parent.parent


def _extract_pagination_subtypes(page, reader) -> set[str]:
    """Return all /Artifact /Pagination /Subtype names present in a page content stream."""
    found: set[str] = set()
    content = page.get_contents()
    if content is None:
        return found
    for operands, op in ContentStream(content, reader).operations:
        if op == b"BDC" and len(operands) >= 2 and str(operands[0]) == "/Artifact":
            props = operands[1].get_object() if hasattr(operands[1], "get_object") else operands[1]
            if isinstance(props, dict) and str(props.get("/Type")) == "/Pagination":
                subtype = props.get("/Subtype")
                if subtype is not None:
                    found.add(str(subtype))
    return found


def _chapter_ranges_from_outline(reader: PdfReader) -> list[tuple[str, int, int]]:
    """Extract top-level chapter (title, start_page, end_page) 0-based half-open ranges."""
    starts: list[tuple[str, int]] = []
    for item in reader.outline:
        if isinstance(item, list):
            continue
        pno = reader.get_destination_page_number(item)
        if pno is not None:
            starts.append((str(item.title), int(pno)))
    total = len(reader.pages)
    return [
        (title, start, starts[idx + 1][1] if idx + 1 < len(starts) else total)
        for idx, (title, start) in enumerate(starts)
    ]


class DetailsUnwrapTests(unittest.TestCase):
    def test_unwrap_details_expands_nested_and_preserves_code_blocks(self):
        sample = (
            '<details id="d1" open data-track-tier="2" class="extra">'
            '<summary id="s1">展开推导</summary>'
            '<p>外层内容</p>'
            '<details><summary>内层标题</summary><p>内层内容</p></details>'
            '</details>'
            '<pre><code>&lt;details&gt;literal&lt;/details&gt;</code></pre>'
            '<code>&lt;details&gt;inline&lt;/details&gt;</code>'
        )
        unwrapped = build_pdf.unwrap_details_for_pdf(sample)
        self.assertNotRegex(unwrapped, r"<details\b", "no raw <details> should remain")
        self.assertNotRegex(unwrapped, r"</details\s*>", "no </details> should remain")
        self.assertNotRegex(unwrapped, r"<summary\b", "no raw <summary> should remain")
        self.assertIn('id="d1"', unwrapped)
        self.assertIn('data-track-tier="2"', unwrapped)
        self.assertIn('class="pdf-unwrapped-details extra"', unwrapped)
        self.assertNotIn(" open", unwrapped)
        self.assertIn('id="s1"', unwrapped)
        self.assertIn('class="pdf-unwrapped-summary"', unwrapped)
        self.assertIn("外层内容", unwrapped)
        self.assertIn("内层内容", unwrapped)
        self.assertIn("&lt;details&gt;literal&lt;/details&gt;", unwrapped)
        # Guard accepts the unwrapped HTML and rejects raw <details>.
        build_pdf.assert_no_details_in_pdf_html(unwrapped)
        with self.assertRaises(ValueError):
            build_pdf.assert_no_details_in_pdf_html("<div><details><summary>x</summary></details></div>")


class CoverSvgAndCssTests(unittest.TestCase):
    def test_inline_cover_svg_strips_xml_namespaces_ids_and_adds_no_img(self):
        for svg_path in (build_pdf.COVER_SVG_ZH, build_pdf.COVER_SVG_EN):
            with self.subTest(svg=svg_path.name):
                block = build_pdf.inline_cover_svg(svg_path)
                self.assertTrue(block.startswith('<div class="cover-art"><svg'))
                self.assertTrue(block.endswith("</svg></div>"))
                self.assertNotIn("<?xml", block)
                self.assertNotIn("<img", block)
                ids = set(re.findall(r'\bid="([^"]+)"', block))
                self.assertTrue(ids)
                self.assertTrue(all(i.startswith("pdf-cover-") for i in ids))
                for ref in re.findall(r"url\(#([^)]+)\)", block):
                    self.assertIn(ref, ids)
                for lbl in re.findall(r'aria-labelledby="([^"]+)"', block):
                    for tok in lbl.split():
                        self.assertIn(tok, ids)

    def test_css_enforces_stheiti_svg_font_66mm_cap_and_ch11_audio_selector(self):
        self.assertIn(
            'svg text{font-family:"STHeiti","Heiti SC","Helvetica Neue",Arial,sans-serif!important}',
            build_pdf.CSS,
        )
        self.assertIn(
            'svg text{font-family:"Helvetica Neue",Arial,-apple-system,"Segoe UI",sans-serif!important}',
            build_pdf_en.CSS_EN,
        )
        for css in (build_pdf.CSS, build_pdf_en.CSS_EN):
            self.assertIn(".cover-art svg{display:block;margin:0 auto;max-height:66mm;width:auto;max-width:100%;height:auto}", css)
            self.assertIn('#ch-11 p:has(>a:is([href$=".wav"],[href*="#audio-"]):only-child){margin-bottom:0}', css)

    def test_source_digests_bind_cover_svgs(self):
        orig_read_bytes = Path.read_bytes
        for digest_fn, svg_path in (
            (build_pdf.source_digest, build_pdf.COVER_SVG_ZH),
            (build_pdf_en.source_digest_en, build_pdf.COVER_SVG_EN),
        ):
            before = digest_fn()
            with mock.patch.object(
                Path,
                "read_bytes",
                lambda self, _p=svg_path, _orig=orig_read_bytes: _orig(self) + (b" " if self.resolve() == _p.resolve() else b""),
            ):
                after = digest_fn()
            self.assertNotEqual(before, after)


class AudioAnchorRewriteTests(unittest.TestCase):
    def test_ch11_audio_links_point_to_online_site_anchors_zh_and_en(self):
        ch11_zh = build_pdf.SRC / "11_selection-guide.md"
        ch11_en = build_pdf_en.SRC_EN / "11_selection-guide.md"
        snippet = (
            '<p><a href="../codes/chapters/ch11/audio/selection_clean.wav">Clean</a></p>\n'
            '<p><a href="../codes/chapters/ch11/audio/selection_mixture.wav">Mix</a></p>\n'
            '<p><a href="../codes/chapters/ch11/scenario_audio/selection_single_target.wav">Scenario</a></p>\n'
            '<p><a href="../codes/chapters/ch11/scenario_audio/MANIFEST.json">Manifest</a></p>'
        )
        zh_out = build_pdf.rewrite_repository_links(snippet, ch11_zh)
        en_out = build_pdf_en.rewrite_repository_links_en(snippet, ch11_en)
        self.assertIn(
            'href="https://nanless.github.io/microphone-array-tutorial/site/11_selection-guide.html#audio-selection-tradeoff"',
            zh_out,
        )
        self.assertIn(
            'href="https://nanless.github.io/microphone-array-tutorial/site/11_selection-guide.html#audio-scenario"',
            zh_out,
        )
        self.assertIn(
            'href="https://nanless.github.io/microphone-array-tutorial/site_en/11_selection-guide.html#audio-selection-tradeoff"',
            en_out,
        )
        self.assertIn(
            'href="https://nanless.github.io/microphone-array-tutorial/site_en/11_selection-guide.html#audio-scenario"',
            en_out,
        )
        # Non-WAV manifest must stay on GitHub blob URL.
        self.assertIn("/blob/main/codes/chapters/ch11/scenario_audio/MANIFEST.json", zh_out)
        self.assertIn("/blob/main/codes/chapters/ch11/scenario_audio/MANIFEST.json", en_out)

    def test_duplicate_audio_group_containers_and_raw_16ch_download_match_site_rules(self):
        ch01 = build_pdf.SRC / "01_problem-definition.md"
        html = (
            '<table><tr><td><a href="../assets/real_audio_clinic/audio/g01_single_mic.wav">A</a></td></tr></table>\n'
            '<p>sep</p>\n'
            '<table><tr><td><a href="../assets/real_audio_clinic/audio/g01_aligned_4mic.wav">B</a></td></tr></table>'
        )
        out = build_pdf.rewrite_repository_links(html, ch01)
        self.assertIn("site/01_problem-definition.html#audio-real-audio-clinic\"", out)
        self.assertIn("site/01_problem-definition.html#audio-real-audio-clinic-2\"", out)

        ch02 = build_pdf.SRC / "02_basics-signal-model.md"
        demand_html = (
            '<ul>'
            '<li><a href="../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav">ch1</a></li>'
            '<li><a href="../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav">raw16</a></li>'
            '</ul>'
        )
        demand_out = build_pdf.rewrite_repository_links(demand_html, ch02)
        self.assertIn("site/02_basics-signal-model.html#audio-real-demand\"", demand_out)
        self.assertIn("/blob/main/codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav\"", demand_out)

    def test_combined_html_zh_and_en_invariants(self):
        zh_html, _ = build_pdf.build_html(build_date="2026-12-25")
        en_html = None
        for _attempt in range(3):
            try:
                en_html, _ = build_pdf_en.build_html_en(build_date="2026-12-25")
                break
            except ValueError as exc:
                if "changed while constructing HTML" not in str(exc):
                    raise
        self.assertIsNotNone(en_html)
        for label, html, site_subdir in (
            ("zh", zh_html, "site"),
            ("en", en_html, "site_en"),
        ):
            with self.subTest(lang=label):
                self.assertIn('<div class="cover-art"><svg', html)
                self.assertNotRegex(html, r"<details\b")
                # Cover block itself must not introduce any <img>.
                cover_match = re.search(r'<div class="cover">.*?<section class="toc-page">', html, re.S)
                self.assertIsNotNone(cover_match)
                self.assertNotIn("<img", cover_match.group(0))
                # No duplicate HTML IDs across combined document (including inlined cover SVG).
                ids = re.findall(r'\bid=["\']([^"\']+)["\']', html)
                self.assertEqual(len(ids), len(set(ids)))
                # Interactive online audio links present; no playable GitHub blob .wav links remain.
                self.assertIn(f"{build_site.PUBLISHED_PAGES_BASE}{site_subdir}/11_selection-guide.html#audio-selection-tradeoff", html)
                github_wavs = re.findall(r'href="(https://github\.com/[^"]+\.wav)"', html)
                self.assertTrue(
                    all(url.endswith("demand_nriver_16ch_10s.wav") for url in github_wavs),
                    f"Unexpected raw GitHub WAV links in {label} PDF HTML: {github_wavs[:5]}",
                )


class PaginationArtifactStampingTests(unittest.TestCase):
    def test_synthetic_pdf_pagination_artifacts_and_body_text_isolation(self):
        writer = PdfWriter()
        for _ in range(6):
            writer.add_blank_page(595.28, 841.89)
        ranges = [
            ("Chapter 1 · Foundations", 3, 5),
            ("Chapter 2 · Beamforming", 5, 6),
        ]
        stats = build_pdf.stamp_pdf_pagination_artifacts(writer, ranges, lang="en")
        self.assertEqual(stats["frontmatter_pages"], 2)
        self.assertEqual(stats["body_pages"], 3)
        self.assertEqual(stats["stamped_pages"], 5)

        buf = io.BytesIO()
        build_pdf.write_pdf_with_object_streams(writer, buf)
        buf.seek(0)
        reader = PdfReader(buf)

        # Cover (p1): untouched.
        self.assertEqual(_extract_pagination_subtypes(reader.pages[0], reader), set())
        self.assertEqual((reader.pages[0].extract_text() or "").strip(), "")

        # TOC pages (p2, p3): Footer only with lowercase Roman numerals i, ii.
        for idx, expected_roman in ((1, "i"), (2, "ii")):
            page = reader.pages[idx]
            self.assertEqual(_extract_pagination_subtypes(page, reader), {"/Footer"})
            self.assertIn(expected_roman, page.extract_text() or "")
            self.assertEqual(quality_check.extract_pdf_body_text(page).strip(), "")

        # Body pages (p4, p5, p6): Header + Footer, Arabic 1..3, body extraction remains clean.
        for idx, expected_num, expected_hdr in (
            (3, "1", "Chapter 1"),
            (4, "2", "Chapter 1"),
            (5, "3", "Chapter 2"),
        ):
            page = reader.pages[idx]
            self.assertEqual(_extract_pagination_subtypes(page, reader), {"/Header", "/Footer"})
            raw = page.extract_text() or ""
            self.assertIn(expected_num, raw)
            self.assertIn(expected_hdr, raw)
            self.assertEqual(quality_check.extract_pdf_body_text(page).strip(), "")

    def test_real_zh_pdf_copy_stamping_and_quality_check_compatibility(self):
        src_pdf = ROOT / "dist" / "microphone-array-tutorial.pdf"
        if not src_pdf.is_file():
            self.skipTest("dist/microphone-array-tutorial.pdf not present")

        with tempfile.TemporaryDirectory(prefix="pdf-pub-zh-") as tmpdir:
            copy_pdf = Path(tmpdir) / "zh_copy.pdf"
            stamped_pdf = Path(tmpdir) / "zh_stamped.pdf"
            shutil.copy2(src_pdf, copy_pdf)

            orig_reader = PdfReader(str(copy_pdf))
            ranges = _chapter_ranges_from_outline(orig_reader)
            self.assertEqual(len(ranges), 21)
            first_body = ranges[0][1]
            self.assertGreater(first_body, 1)

            sample_indices = sorted({0, 1, first_body - 1, first_body, first_body + 10, ranges[5][1] + 1, len(orig_reader.pages) - 1})
            before_body_texts = {
                idx: quality_check.extract_pdf_body_text(orig_reader.pages[idx])
                for idx in sample_indices
            }

            writer = PdfWriter(clone_from=orig_reader)
            before_obj_count = len(writer._objects)
            stats = build_pdf.stamp_pdf_pagination_artifacts(writer, ranges, lang="zh")
            self.assertEqual(stats["frontmatter_pages"], first_body - 1)
            self.assertEqual(stats["body_pages"], len(orig_reader.pages) - first_body)
            self.assertEqual(stats["stamped_pages"], len(orig_reader.pages) - 1)
            # Zero new embedded CJK fonts: reuses existing STHeiti Type0 font object(s).
            self.assertGreaterEqual(stats["reused_fonts"], 1)
            self.assertLessEqual(stats["reused_fonts"], 3)
            new_objects = writer._objects[before_obj_count:]
            new_stream_bytes = sum(
                len(getattr(obj, "_data", b"") or b"")
                for obj in new_objects
                if hasattr(obj, "_data")
            )
            self.assertLess(new_stream_bytes, 1024 * 1024, f"Pagination overlay too large: {new_stream_bytes} B")
            # Zero new FontFile/FontDescriptor streams added.
            self.assertFalse(
                any(isinstance(obj, dict) and obj.get("/Type") == "/FontDescriptor" for obj in new_objects)
            )

            with stamped_pdf.open("wb") as handle:
                writer.write(handle)

            after_reader = PdfReader(str(stamped_pdf))
            build_pdf.validate_pdf_structure_tags(after_reader)
            self.assertEqual(len(after_reader.pages), len(orig_reader.pages))

            # Cover untouched.
            self.assertEqual(_extract_pagination_subtypes(after_reader.pages[0], after_reader), set())

            # TOC page 2: Footer only, Roman "i", body text unchanged.
            self.assertEqual(_extract_pagination_subtypes(after_reader.pages[1], after_reader), {"/Footer"})
            self.assertIn("i", after_reader.pages[1].extract_text() or "")

            # Body pages: Header + Footer present, chapter title & Arabic page number readable, zero radical glitches.
            for idx in (first_body, first_body + 10, ranges[5][1] + 1, len(after_reader.pages) - 1):
                page = after_reader.pages[idx]
                self.assertEqual(_extract_pagination_subtypes(page, after_reader), {"/Header", "/Footer"})
                raw_text = page.extract_text() or ""
                expected_page_num = str(idx - first_body + 1)
                self.assertIn(expected_page_num, raw_text)
                build_pdf.validate_pdf_text_codepoints(raw_text)

            # Specific check on ch03 (ranges[5]) body page containing Chinese chapter title without missing glyphs.
            ch_title, ch_start, _ch_end = ranges[5]
            ch_raw = after_reader.pages[ch_start + 1].extract_text() or ""
            self.assertIn(quality_check.norm(ch_title), quality_check.norm(ch_raw))

            # Crucial compatibility check: quality_check.extract_pdf_body_text() strips pagination artifacts completely.
            for idx in sample_indices:
                after_body = quality_check.extract_pdf_body_text(after_reader.pages[idx])
                self.assertEqual(
                    quality_check.norm(after_body),
                    quality_check.norm(before_body_texts[idx]),
                    f"Body text polluted by pagination artifacts on page {idx + 1}",
                )
            self.assertIn("全书完", quality_check.extract_pdf_body_text(after_reader.pages[-1]))

    def test_real_en_pdf_copy_stamping_and_quality_check_compatibility(self):
        src_pdf = ROOT / "dist" / "microphone-array-tutorial-en.pdf"
        if not src_pdf.is_file():
            self.skipTest("dist/microphone-array-tutorial-en.pdf not present")

        with tempfile.TemporaryDirectory(prefix="pdf-pub-en-") as tmpdir:
            copy_pdf = Path(tmpdir) / "en_copy.pdf"
            stamped_pdf = Path(tmpdir) / "en_stamped.pdf"
            shutil.copy2(src_pdf, copy_pdf)

            orig_reader = PdfReader(str(copy_pdf))
            ranges = _chapter_ranges_from_outline(orig_reader)
            self.assertEqual(len(ranges), 21)
            first_body = ranges[0][1]
            sample_indices = sorted({0, 1, first_body, ranges[5][1] + 1, len(orig_reader.pages) - 1})
            before_body_texts = {
                idx: quality_check.extract_pdf_body_text(orig_reader.pages[idx])
                for idx in sample_indices
            }

            writer = PdfWriter(clone_from=orig_reader)
            before_obj_count = len(writer._objects)
            stats = build_pdf.stamp_pdf_pagination_artifacts(writer, ranges, lang="en")
            self.assertEqual(stats["stamped_pages"], len(orig_reader.pages) - 1)
            self.assertEqual(stats["reused_fonts"], 1)
            new_objects = writer._objects[before_obj_count:]
            new_stream_bytes = sum(
                len(getattr(obj, "_data", b"") or b"")
                for obj in new_objects
                if hasattr(obj, "_data")
            )
            self.assertLess(new_stream_bytes, 1024 * 1024, f"English pagination overlay too large: {new_stream_bytes} B")

            with stamped_pdf.open("wb") as handle:
                writer.write(handle)

            after_reader = PdfReader(str(stamped_pdf))
            build_pdf.validate_pdf_structure_tags(after_reader)
            self.assertEqual(_extract_pagination_subtypes(after_reader.pages[0], after_reader), set())
            self.assertEqual(_extract_pagination_subtypes(after_reader.pages[1], after_reader), {"/Footer"})
            self.assertEqual(_extract_pagination_subtypes(after_reader.pages[first_body], after_reader), {"/Header", "/Footer"})
            self.assertIn("End of Monograph", quality_check.extract_pdf_body_text(after_reader.pages[-1]))
            for idx in sample_indices:
                after_body = quality_check.extract_pdf_body_text(after_reader.pages[idx])
                self.assertEqual(
                    quality_check.norm(after_body),
                    quality_check.norm(before_body_texts[idx]),
                    f"English body text polluted on page {idx + 1}",
                )


if __name__ == "__main__":
    unittest.main()
