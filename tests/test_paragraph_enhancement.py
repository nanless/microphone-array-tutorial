"""Render real chapter passages in memory to protect list membership."""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

from scripts import build_site


ROOT = Path(__file__).resolve().parents[1]
from tests.v1_fixtures import v1_source


class ListParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lists = []
        self.open_lists = []
        self.open_items = []
        self.open_paragraphs = []

    def handle_starttag(self, tag, attrs):
        if tag in ("ol", "ul"):
            record = {"tag": tag, "items": [], "depth": len(self.open_lists)}
            self.lists.append(record)
            self.open_lists.append(record)
        elif tag == "li":
            item = {"text": "", "paragraphs": 0, "paragraph_texts": []}
            self.open_lists[-1]["items"].append(item)
            self.open_items.append(item)
        elif tag == "p" and self.open_items:
            item = self.open_items[-1]
            item["paragraphs"] += 1
            item["paragraph_texts"].append("")
            self.open_paragraphs.append(item)

    def handle_endtag(self, tag):
        if tag in ("ol", "ul"):
            self.open_lists.pop()
        elif tag == "li":
            self.open_items.pop()
        elif tag == "p" and self.open_paragraphs:
            self.open_paragraphs.pop()

    def handle_data(self, data):
        for item in self.open_items:
            item["text"] += data
        if self.open_paragraphs:
            self.open_paragraphs[-1]["paragraph_texts"][-1] += data


class ParagraphParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paragraphs = []
        self.in_paragraph = False

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.paragraphs.append("")
            self.in_paragraph = True

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_paragraph = False

    def handle_data(self, data):
        if self.in_paragraph:
            self.paragraphs[-1] += data


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.in_tbody = False
        self.in_row = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tbody" and self.tables:
            self.in_tbody = True
        elif tag == "tr" and self.in_tbody:
            self.tables[-1].append("")
            self.in_row = True

    def handle_endtag(self, tag):
        if tag == "tr" and self.in_row:
            self.in_row = False
        elif tag == "tbody" and self.in_tbody:
            self.in_tbody = False

    def handle_data(self, data):
        if self.in_row:
            self.tables[-1][-1] += data


class EnhancementParagraphTest(unittest.TestCase):
    def passage(self, filename, start, end):
        path = ROOT / "chapters" / filename
        source = v1_source(path)
        begin = source.index(start)
        return source[begin:source.index(end, begin)], path

    def render_items(self, source, path, list_tag="ol"):
        html, _ = build_site.render(source, path)
        parser = ListParser()
        parser.feed(html)
        roots = [record for record in parser.lists if record['depth'] == 0]
        self.assertEqual(len(roots), 1, "Expected one contiguous top-level list")
        self.assertEqual(roots[0]["tag"], list_tag)
        return roots[0]["items"]

    def render_root_lists(self, source, path, list_tag="ol"):
        html, _ = build_site.render(source, path)
        parser = ListParser()
        parser.feed(html)
        roots = [record for record in parser.lists if record["depth"] == 0]
        self.assertTrue(all(root["tag"] == list_tag for root in roots))
        return html, roots

    def assert_labels(self, items, labels):
        self.assertEqual(len(items), len(labels))
        for item, label in zip(items, labels):
            self.assertTrue(item["text"].strip().startswith(label), item["text"])

    def test_reviewed_explanations_keep_distinct_paragraphs(self):
        cases = [
            ("06_aec.md", "#### 6.6.2 IPNLMS：", "**两抽头手算。**",
             ((0, "回声路径若只有少数明显非零的主峰抽头"),
              (1, "比例归一化最小均方"),
              (5, "从约束优化视角看"),
              (7, "逐样本实现的计算顺序不可颠倒"),
              (8, "当 $\\kappa=-1$ 时")), 9),
            ("06_aec.md", "第一行描述路径的漂移或突变", "逐行细读式(6-27)",
             ((1, "增大 $\\mathbf Q$ 表示更不信任旧路径估计"), (2, "下式是便于复算")), 4),
            ("08_speech-separation.md", "**AuxIVA（", "设统计帧数为",
             ((1, "AuxIVA 把同一说话人"),
              (2, "这里的包络相关"),
              (3, "在实际工程中"),
              (4, "为什么复线性变换的雅可比行列式带着平方")), 9),
            ("09_source-tracking.md", "#### PHD 强度：人数期望与单帧更新", "#### GM-PHD 随机有限集递推",
             ((0, "会议室同时说话人数"),
              (1, "概率假设密度（PHD）只递推其一阶统计矩"),
              (6, "式(9-36)的物理账本就是"),
              (7, "两格离散手算检查")), 9),
            ("09_source-tracking.md", "#### GM-PHD 随机有限集递推", "#### 9.3.3 可执行基线",
             ((0, "在线性高斯模型"),
              (4, "极简手算：GM-PHD 如何让“1 峰裂变出 2 峰”？"),
              (5, "本帧同时收到两处观测"),
              (7, "读图 156 可把本节的强度递推")), 8),
            ("09_source-tracking.md", "阅读和复用开源追踪库时", "MHT 已有可阅读的受限参考", ((1, "把雷达或平面视觉教程代码迁移到麦克风阵列方向追踪时"),), 2),
        ]
        for filename, start, end, expected_starts, expected_paragraphs in cases:
            with self.subTest(filename=filename, start=start):
                source, path = self.passage(filename, start, end)
                html, _ = build_site.render(source, path)
                parser = ParagraphParser()
                parser.feed(html)
                self.assertEqual(len(parser.paragraphs), expected_paragraphs)
                for index, prefix in expected_starts:
                    for prior in parser.paragraphs[:index]:
                        self.assertNotIn(prefix, prior)
                    self.assertTrue(parser.paragraphs[index].startswith(prefix))

    def test_aec_diagnostics_preserve_separate_topics(self):
        source, path = self.passage("06_aec.md", "#### 6.9.3 故障诊断与常见工程误区", "#### 6.9.4 代码与开源实现指引")
        html, _ = build_site.render(source, path)
        parser = ParagraphParser()
        parser.feed(html)
        starts = ["现场遇到“回声消不干净或双讲吞字”", "采样率偏移（SRO）的累积账本。",
                  "结合 D1～D8，工程联调中最需警惕"]
        self.assertEqual(len(parser.paragraphs), len(starts))
        for paragraph, start in zip(parser.paragraphs, starts):
            self.assertTrue(paragraph.startswith(start), paragraph)
            for other in starts:
                if other != start:
                    self.assertNotIn(other, paragraph)

    def test_device_selection_and_wpe_directions_lists(self):
        cases = [
            ("06_aec.md", "下面逐个子图拆读图26", "#### 6.4.1 自动双讲检测",
             ["图26（a）", "图26（b）", "图26（c）"],
             None),
            ("07_wpe-dereverberation.md", "WPE 的改进主要围绕四个限制展开", "参数设置应先",
             ["分布式阵列", "麦克风很多时", "短块和强噪声下", "系统级方法"],
             "神经网络可以为这些解析结构"),
        ]
        for filename, start, end, labels, continuation in cases:
            with self.subTest(filename=filename):
                source, path = self.passage(filename, start, end)
                items = self.render_items(source, path, list_tag="ul")
                self.assert_labels(items, labels)
                if continuation is not None:
                    self.assertTrue(all(continuation not in item["text"] for item in items))
                    html, _ = build_site.render(source, path)
                    self.assertLess(html.index("</ul>"), html.index(continuation))

    def test_dtd_five_methods_and_their_continuations(self):
        source, path = self.passage("06_aec.md", "**常见 DTD 方法**", "**从二值硬冻结走向连续软步长**")
        items = self.render_items(source, path)
        self.assert_labels(items, ["Geigel 幅度比较", "向量型 Benesty NCC", "频域 NCC", "相干函数法", "双滤波器法"])
        self.assertEqual(items[0]["paragraphs"], 3)
        self.assertIn("经典示例阈值", items[0]["text"])
        self.assertEqual(items[1]["paragraphs"], 9)
        self.assertIn(r"\tag{6-10}", items[1]["paragraph_texts"][6])
        self.assertIn("截断保护", items[1]["paragraph_texts"][7])
        self.assertIn("用单抽头 $L=1$ 反例", items[1]["paragraph_texts"][8])
        self.assertIn("WebRTC AEC3", items[4]["text"])

    def test_wpe_five_steps_preserve_update_order(self):
        source, path = self.passage("07_wpe-dereverberation.md", "每个频点的一轮工程迭代", "边界检查包括")
        items = self.render_items(source, path)
        self.assertEqual(len(items), 5)
        self.assertIn("初始化", items[0]["text"])
        self.assertIn("有效帧集合", items[1]["text"])
        self.assertIn("加载方式（如式(7-9)）求系数", items[2]["text"])
        self.assertIn("由新系数计算残差", items[3]["text"])
        self.assertIn("迭代上限", items[4]["text"])
        self.assertIn("不能自动宣称原似然每轮下降", source)

    def test_three_aec_beamforming_orders(self):
        source, path = self.passage("06_aec.md", "#### 6.7.1 麦克风阵列与 AEC 的三种级联顺序", "**波束切换残差手算。**")
        items = self.render_items(source, path)
        self.assert_labels(items, ["AEC→BF", "BF→AEC", "联合优化"])
        self.assertIn("同频带窄带近似", items[1]["text"])
        self.assertIn(r"H_{\mathrm{eff}}", items[1]["text"])
        self.assertNotIn("联合优化", items[1]["text"])

    def test_gss_three_parts_and_equation_stays_in_first_item(self):
        source, path = self.passage("08_speech-separation.md", "**GSS（导引源分离", "**紧凑实现顺序**")
        items = self.render_items(source, path)
        self.assert_labels(items, ["cACGMM 空间聚类", "导引（Guided）", "级联"])
        paragraphs = items[0]["paragraph_texts"]
        anchors = (
            "cACGMM 空间聚类",
            r"\tag{8-18}",
            "厄米正定形状矩阵",
            "混合模型的后验概率",
            "单源幅相抵消检验",
            "为什么式(8-18)会出现",
            r"\int_0^\infty r^{2M-1}e^{-r^2 q_n}",
            "伽马积分把高斯指数函数化成了",
        )
        positions = [next(i for i, paragraph in enumerate(paragraphs) if anchor in paragraph)
                     for anchor in anchors]
        self.assertEqual(positions, sorted(set(positions)), "The explanation and derivation tasks need distinct ordered paragraphs")
        for math_idx in (positions[1], positions[6]):
            self.assertTrue(paragraphs[math_idx].strip().startswith("$$"), "Each derivation equation needs its own math block")
            self.assertTrue(paragraphs[math_idx].strip().endswith("$$"))
        self.assertIn("其中", paragraphs[positions[2]])
        self.assertIn("软时频掩码", paragraphs[positions[3]])
        for item in items[1:]:
            self.assertNotIn(r"\tag{8-18}", item["text"])
            self.assertNotIn(r"\Gamma(M)", item["text"])

    def test_nine_research_directions_preserve_arraydps(self):
        source, path = self.passage("17_appendix-guide.md", "### 17.3", "#### 专题：神经网络前端")
        headings = re.findall(r"(?m)^#### (研究方向[一二三四五六七八九]：[^\n]+)$", source)
        sections = re.split(r"(?m)^#### 研究方向[一二三四五六七八九]：[^\n]+\n", source)[1:]
        labels = ["预训练模型", "阵列无关", "目标说话人提取", "生成式语音增强",
                  "TF-GridNet", "几何无关前端", "CHiME-9", "扩散先验", "全双工语音大模型"]
        self.assertEqual(len(headings), len(labels))
        self.assertEqual(len(sections), len(labels))
        for heading, label in zip(headings, labels):
            self.assertIn(label, heading)
        html, _ = build_site.render(source, path)
        self.assertEqual(html.count("<h4"), len(labels), "Each independent direction needs a navigation heading")
        table_parser = TableRows()
        table_parser.feed(html)
        self.assertEqual([len(rows) for rows in table_parser.tables], [len(labels)])
        for heading, section in zip(headings, sections):
            with self.subTest(direction=heading):
                bullets = self.render_items(section, path, list_tag="ul")
                self.assert_labels(bullets, ["干什么用", "对应哪章", "适用前提"])
        self.assertIn("FlowSep", sections[3])
        self.assertIn("DiCoW", sections[6])
        self.assertIn("ArrayDPS", sections[7])
        self.assertIn("SonicSieve", sections[2])
        self.assertIn("依赖被动微结构的方向提取需要对应物理壳体", sections[2])
        self.assertIn("混响源像而非干声", sections[7])
        self.assertIn("400 步采样", sections[7])
        self.assertIn("语音分离研究手册", sections[7])
        self.assertIn("Moshi", sections[8])
        self.assertIn("空间线索", sections[8])

    def test_twelve_debugging_cases_and_continuations(self):
        source, path = self.passage("17_appendix-guide.md", "### 17.4", "### 17.5")
        html, roots = self.render_root_lists(source, path, list_tag="ol")
        self.assertNotIn("<pre>", html)

        table_parser = TableRows()
        table_parser.feed(html)
        self.assertEqual([len(rows) for rows in table_parser.tables], [4, 6])
        energy_rows, topic_rows = table_parser.tables
        for row, expected in zip(
            energy_rows,
            ("原始单麦输入", "跳过 AEC", "先修好 20 dB 线性 AEC", "MIMO-WPE"),
        ):
            self.assertIn(expected, row)
        self.assertIn("+12.80", energy_rows[3])
        for row, expected in zip(
            topic_rows,
            ("语音分离", "多声源追踪", "声学成像", "分布式阵列协同增强", "空间采集与可穿戴阵列", "条件目标提取与多人日志"),
        ):
            self.assertIn(expected, row)

        stage_markers = [f"第 {i} 级" for i in range(1, 7)]
        stage_positions = [html.index(marker) for marker in stage_markers]
        self.assertEqual(stage_positions, sorted(set(stage_positions)))

        self.assertEqual([len(root["items"]) for root in roots], [2, 3, 1, 1, 4, 1])
        items = [item for root in roots for item in root["items"]]
        self.assert_labels(items, [
            "PDM / TDM", "MEMS 差分阵",
            "多麦录音", "实时 AEC", "STFT 逆变换后",
            "AEC",
            "去混响后直达语音",
            "MUSIC", "GCC-PHAT", "SRP-PHAT", "仿真很好",
            "波束输出目标失真或超指向底噪暴涨",
        ])
        for cause in ("几何不可辨识", "空间混叠", "多径反射"):
            self.assertIn(cause, items[9]["text"])
        for index, expected_phrases in [
            (5, ("若线性段已收敛", "WebRTC AEC3")),
            (6, ("预测保护延迟", "静音帧")),
            (7, ("再核对源数", "前后向空间平滑")),
            (10, ("位置公差", "物理毫米容差")),
            (11, ("目标语音是否泄漏进噪声协方差", "白噪声增益（WNG）")),
        ]:
            for phrase in expected_phrases:
                self.assertIn(phrase, items[index]["text"])

    def test_missing_indent_cannot_pass_gss_membership_check(self):
        source, path = self.passage("08_speech-separation.md", "**GSS（导引源分离", "**紧凑实现顺序**")
        broken = source.replace("\n    ", "\n   ")
        html, _ = build_site.render(broken, path)
        parser = ListParser()
        parser.feed(html)
        self.assertNotIn(r"\tag{8-18}", parser.lists[0]["items"][0]["text"])


if __name__ == "__main__":
    unittest.main()
