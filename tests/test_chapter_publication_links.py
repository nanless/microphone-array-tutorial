"""A chapter's GitHub anchor, website heading and PDF link must name the same section."""
from pathlib import Path
import shutil
import subprocess
import unittest

from scripts import build_pdf, build_pdf_en, build_site, build_site_en, style_lint
from scripts.build_markdown_helpers import math_punctuation_issues, render_markdown, shield_math
from scripts.chapter_anchors import synchronized

ROOT = Path(__file__).resolve().parents[1]


class ChapterPublicationLinks(unittest.TestCase):
    def test_numbered_headings_anchor_all_three_readers(self):
        text = ('## Chapter\n\n### 4.2 GCC\n\n#### 4.2.1 Delay\n\n'
                '[Local](#sec-4-2-1)\n\n```md\n### 4.5 Code\n```\n')
        updated = synchronized(text)
        self.assertEqual(synchronized(updated), updated)
        self.assertEqual(updated.count('<a name="sec-4-2"></a>'), 1)
        self.assertEqual(updated.count('<a name="sec-4-2-1"></a>'), 1)
        self.assertNotIn('name="sec-4-5"', updated)
        self.assertEqual(render_markdown(text), render_markdown(updated))
        source = "04_doa-estimation.md"
        for folder, render, book in ((build_site.SRC, build_site.render, build_pdf.rewrite_repository_links),
                                     (build_site_en.SRC_EN, build_site_en.render_en, build_pdf_en.rewrite_repository_links_en)):
            file = folder / source
            html, _ = render(updated, file)
            self.assertEqual(html.count('id="sec-4-2-1"'), 1)
            self.assertNotIn('name="sec-4-2', html)
            self.assertIn('href="#ch-4-sec-4-2-1"', book('<a href="#sec-4-2-1">Local</a>', file))
            src = folder / "02_basics-signal-model.md"
            self.assertIn('href="#ch-4-sec-4-2"', book(f'<a href="{source}#sec-4-2">DOA</a>', src))

    def test_numbered_markers_are_updated_without_changing_code_examples(self):
        sample = '<a name="sec-4-2"></a>\n\n### 4.3 New\n\n~~~\n<a name="sec-4-9"></a>\n\n### 4.9 Fake\n~~~\n'
        self.assertEqual(synchronized(sample), sample.replace('name="sec-4-2"', 'name="sec-4-3"'))
        self.assertIn('name="sec-4-9"', render_markdown(sample).replace('&quot;', '"'))
        self.assertEqual(synchronized('### 4.2 Text\r\n'), '<a name="sec-4-2"></a>\r\n\r\n### 4.2 Text\r\n')

    def test_executable_lab_link_preserves_language_query_and_fragment(self):
        link = '<a href="../assets/readme/lab/array-lab.html#mode">Lab</a>'
        for folder, render, book, query in [
            (build_site.SRC, build_site.rewrite_site_links, build_pdf.rewrite_repository_links, ''),
            (build_site_en.SRC_EN, build_site_en.rewrite_site_links_en, build_pdf_en.rewrite_repository_links_en, '?lang=en')
        ]:
            source = folder / '00a_quickstart.md'
            self.assertIn(f'href="../assets/readme/lab/array-lab.html{query}#mode"', render(link, source))
            url = 'https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html'
            self.assertIn(f'href="{url}{query}#mode"', book(link, source))
            explicit = link.replace('.html#mode', '.html?lang=zh#mode')
            self.assertIn('array-lab.html?lang=zh#mode', render(explicit, source))
            self.assertIn('/blob/main/', render(link.replace('array-lab.html', 'README.md'), source))

    def test_inequality_with_a_divisor_cannot_start_an_html_tag(self):
        source = r"$$0 \le r<N/4,\quad x=1 \tag{0-16}$$" + "\n\n" + r"Later $a > b$."
        _, math = shield_math(source)
        self.assertIn(source.splitlines()[0], math)
        self.assertIn(r"$a > b$", math)
        self.assertIn(r"r\lt N/4", render_markdown(source))

    def test_math_punctuation_only_in_published_math(self):
        self.assertEqual(math_punctuation_issues('中文。 `$x。$`\n\n~~~\n$x。$\n~~~\n\n    $x。$'), [])
        self.assertEqual(math_punctuation_issues('正常范围 $1$～$3$。'), [])
        self.assertEqual(len(math_punctuation_issues(r'中文公式 $x\text{。}$。')), 1)
        self.assertEqual(len(math_punctuation_issues('公式\n\n$$x，y$$')), 1)

    def test_cjk_punctuation_forms_and_math_symbols(self):
        for mark in "［］．「」『』︰﹐～":
            with self.subTest(mark=mark):
                self.assertEqual(len(math_punctuation_issues(f"式子 $x{mark}y$。")), 1)
                self.assertEqual(math_punctuation_issues(f"中文{mark}。示例：`$x{mark}y$`"), [])
        # Latin math punctuation, common Unicode math operators, and legitimate
        # Japanese letters aren't evidence of a misplaced Chinese punctuation mark.
        self.assertEqual(math_punctuation_issues('$A[k] · x ⋅ y × z ≤ α ≈ ∑ 高さ$。'), [])



class EnglishParagraphControls(unittest.TestCase):
    def test_geometry_paragraph_and_formula_tokens(self):
        normal = ('A compact array fits into a small enclosure, but its microphones receive low frequencies '
                  'at nearly the same phase. Even after the channels are aligned, a low tone can remain '
                  'strong in the output. Compare the aligned waveform with the input at the same volume, '
                  'and note the aperture, frequency, and noise field before interpreting the result.')
        equation = ' $' + ' + '.join(r'\cos(\theta_k)' for _ in range(45)) + '$'
        references = ' [experiment](https://example.org/an/especially/long/path/to/the/measurement)'
        report = style_lint.lint_text(normal + equation + references, 'en.md', english=True)
        self.assertEqual(report.soft_counts['long_para'], 0)
        self.assertEqual(style_lint.english_paragraph_length(r'Use Fig. 1 for $x + y$. Run `np.sum(x)` now.'), (8, 2))
        self.assertEqual(style_lint.lint_text(normal + equation, 'zh.md').soft_counts['long_para'], 1)

    def test_single_sentence_and_multi_sentence_reading_limits(self):
        for words, trailing, should_warn in [(75, '', False), (76, '', True),
                                             (90, ' Another idea.', False), (101, ' Another idea.', True)]:
            with self.subTest(words=words, trailing=trailing):
                prose = ' '.join(['signal'] * words) + '.' + trailing
                report = style_lint.lint_text(prose, 'sample.md', english=True)
                self.assertEqual(bool(report.soft_counts['long_para']), should_warn)


@unittest.skipUnless(shutil.which("node"), "Node.js is required for the PDF speech rule test")
class PdfEnglishSpeech(unittest.TestCase):
    def test_known_annotations_and_unknown_text(self):
        js = '''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const context = vm.createContext({window: {}});
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const speech = vm.runInContext('englishFormulaSpeech', context);
assert.equal(speech("left parenthesis 对 边 comma 邻 边 right parenthesis", "1"),
             "left parenthesis opposite side comma adjacent side right parenthesis");
assert.equal(speech("Subscript normal 球 normal 头 Baseline", "2"), "Subscript spherical head Baseline");
assert.equal(speech("217 万", "3"), "217 times ten thousand");
assert.equal(speech("StartFraction x Over 2 EndFraction", "4"), "StartFraction x Over 2 EndFraction");
assert.throws(() => speech("x 未 声 明", "5"), /Untranslated.*5/);
'''
        subprocess.run(['node', '-e', js, str(ROOT/'scripts/pdf_math.js')], check=True)
