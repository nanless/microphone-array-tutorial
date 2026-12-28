"""Independent checks for the nonlinear PCM figure and real appendix lists."""
from pathlib import Path
import re
import unittest

import numpy as np

from scripts import build_site, make_figures
from tests.test_paragraph_enhancement import ListParser, ParagraphParser

ROOT = Path(__file__).resolve().parents[1]


class Round3PublicationTest(unittest.TestCase):
    def test_appendix_following_exercises_are_not_swallowed_by_hints(self):
        # 2.0：综合题以“题干段 + 折叠思路提示 + 卷三深链”成组出现，
        # 后一题的题干必须位于前一题折叠块之外。
        path = ROOT / 'chapters/17_appendix-guide.md'
        source = path.read_text()
        cases = [('**第 4 章（定位）**', '**第 5 章（波束形成）**', 2, '图 12', '在个人副本的'),
                 ('**第 5 章（波束形成）**', '#### 17.6.3', 2, '手算（导向失配与对角加载实战）', '图 15')]
        for start, end, count, first, second in cases:
            with self.subTest(start=start):
                passage = source.split(start, 1)[1].split(end, 1)[0]
                html, _ = build_site.render(passage, path)
                details = re.findall(r'<details\b.*?</details>', html, flags=re.S)
                self.assertEqual(len(details), count)
                outside = re.sub(r'<details\b.*?</details>', '', html, flags=re.S)
                self.assertIn(first, outside)
                self.assertIn(second, outside)
                for block in details:
                    self.assertNotIn(first, block)
                    self.assertNotIn(second, block)
                    self.assertIn('ch17.md#comp-', block)

    def test_nonlinear_figure_pcm_measurements_have_analytic_bounds(self):
        measured, digest = make_figures.nonlinear_echo_measurements()
        self.assertEqual(len(digest), 64)
        for name, amplitudes, power in [('reference', [.4, 0], .08),
                                         ('echo', [.496, .032], .12352),
                                         ('estimate', [.496, 0], .123008),
                                         ('residual', [0, .032], .000512)]:
            with self.subTest(name=name):
                np.testing.assert_allclose(measured[name]['amplitudes'], amplitudes, atol=1/32768, rtol=0)
                # |mean(q^2)-mean(x^2)| <= 2*peak(x)*half_LSB+half_LSB^2.
                half_lsb = .5/32768
                self.assertAlmostEqual(measured[name]['power'], power,
                                       delta=2*sum(amplitudes)*half_lsb+half_lsb**2)


if __name__ == '__main__':
    unittest.main()
