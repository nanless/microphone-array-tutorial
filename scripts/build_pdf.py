#!/usr/bin/env python3
"""合订本构建脚本：21 篇文档 → 单页 HTML → Chrome 无头打印 A4 PDF。

做的事情（按顺序）：
  1. 读 chapters/ 21 篇 Markdown，用 markdown 库转 HTML（数学段先 shield 再贴回，
     与 build_site.py 同逻辑，保证两端渲染一致）。
  2. 每篇包进 <div class="chap">，篇标题记 id="ch-{i}"；统一标题层级后，
     编号小节使用 ch-{i}-sec-x-y 稳定标识，并保留旧顺序别名。
  3. 跨篇 .md 链改成合订本内部锚点；分章导航块和页脚行删除；图片
     ../figures/ 原样透传（combined.html 与 figures/ 同处仓库根的
     相邻目录，相对关系成立；单发 HTML 给别人会缺图，要分发请发 PDF）。
  4. 在 dist/ 中写临时 HTML 并打印临时 PDF，检查页数、末页、公式文本和打印尺度，
     再写三级书签并校验链接。全部通过后成对替换正式 HTML/PDF；可捕获的发布异常
     会恢复旧文件，不承诺断电时的原子性。

用法（仓库根目录）：
    .venv/bin/python scripts/build_pdf.py                 # 全量：HTML + PDF + 书签
    .venv/bin/python scripts/build_pdf.py --html-only     # 只合 HTML，不调 Chrome
    .venv/bin/python scripts/build_pdf.py --pdf-only      # 只打印（复用现有 HTML）
    .venv/bin/python scripts/build_pdf.py --no-bookmarks  # 跳过书签（调排版时省时间）
    CHROME_BIN=/path/to/chrome .venv/bin/python scripts/build_pdf.py  # 非 macOS

依赖：markdown、pypdf、fontTools（已随主依赖 matplotlib 安装）；Chrome（macOS 默认路径，余者走环境变量
或 which 回退）。PDF 公式使用本地 MathJax 3.2.2 SVG 与 SRE 4.0.6 英文结构说明，构建不联网。

已知边界（诚实写在前面）：
  - PDF 书签与合订本 TOC 包含篇/节/子节三级；第 0～18 章（含附录）的源 h4 作为第三级。
  - Chrome 输出结构标签；克隆页面写书签以保留标签。仍需人工检查公式辅助文本和阅读顺序。
  - 页眉页脚关闭（--no-pdf-header-footer），PDF 内无页码——Chrome 无头打印不支持
    CSS 生成页码，要页码得换 WeasyPrint/Prince 链路。
  - 篇、节、子节书签使用 HTML id 对应的 PDF 命名目标，保留页内定位；
    缺失、越界或歧义目标会拒绝构建，避免目录同名标题误定位。
  - Chrome 153+ 实测写完 PDF 进程常不退出：本脚本看文件大小（稳定 15 秒即收工，
    主动 kill），不傻等进程结束；超时/页数（<100 页）判失败。
"""
import argparse
import datetime
import hashlib
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import unicodedata
from functools import lru_cache
from pathlib import Path

try:
    from scripts import build_site
    from scripts.build_markdown_helpers import (protect_code, restore_code, validate_url_schemes,
                                               shield_math, unshield_math, ensure_details_markdown)
    from scripts.heading_aliases import historical_aliases, has_historical_sequential_aliases
    from scripts.chapter_identity import (pdf_topic_number, canonical_source,
        canonical_exercise, inject_exercise_aliases, LEGACY_HTML_ROUTES,
        exercise_alias_records)
    from scripts.pdf_input_identity import (PDFInputIdentity, html_input_identity,
        verify_canonical_html_input, require_unchanged_pdf_input, verify_pdf_input_metadata)
except ModuleNotFoundError:  # 直接执行脚本时使用同目录模块。
    import build_site
    from build_markdown_helpers import (protect_code, restore_code, validate_url_schemes,
                                       shield_math, unshield_math, ensure_details_markdown)
    from heading_aliases import historical_aliases, has_historical_sequential_aliases
    from chapter_identity import (pdf_topic_number, canonical_source,
        canonical_exercise, inject_exercise_aliases, LEGACY_HTML_ROUTES,
        exercise_alias_records)
    from pdf_input_identity import (PDFInputIdentity, html_input_identity,
        verify_canonical_html_input, require_unchanged_pdf_input, verify_pdf_input_metadata)

ROOT = Path(__file__).parent.parent
SRC = ROOT / "chapters"
OUT = ROOT / "dist"
COVER_SVG_ZH = ROOT / "assets" / "readme" / "course-cover-still.svg"
COVER_SVG_EN = ROOT / "assets" / "readme" / "course-cover-still-en.svg"
MATHJAX_DIR = ROOT / "scripts" / "vendor" / "mathjax-3.2.2"
MATHJAX_SCRIPT = MATHJAX_DIR / "tex-svg.js"
PDF_MATH_SCRIPT = ROOT / "scripts" / "pdf_math.js"
MATHJAX_FONT_DIR = MATHJAX_DIR / "output" / "chtml" / "fonts" / "woff-v2"
MATHJAX_METRICS_FONT = MATHJAX_FONT_DIR / "MathJax_Math-Regular.woff"
MATHJAX_METRICS_FONT_SHA256 = "c01d3321e89b403c4b811aa153c4e618eda3421f92d8a072a02c8d190782a191"
MATHJAX_SCRIPT_SHA256 = "d4295dc33744836935c1399feece5159577b34c5c8ffb9f1c6324cd82e03a882"
MATHJAX_SPEECH_ASSETS = {
    "a11y/sre.js": "a41dc487037b75d6dae75677e36fe2f03d1d2684f232d96f0422a11b35051660",
    "sre/mathmaps/base.json": "83311887b069476a6a4d0c6afe7f8e55075c85b44b029588739c0d835fc912b8",
    "sre/mathmaps/en.json": "19d9b309dc0d25d2bde2d3130bd3772b6d7c3f8316ebbd85306bef55ac89b2a7",
    "SRE-LICENSE": "0d542e0c8804e39aa7f37eb00da5a762149dc682d7829451287e11b938e94594",
}
MATHJAX_BOLDSYMBOL = MATHJAX_DIR / "input" / "tex" / "extensions" / "boldsymbol.js"
MATHJAX_BOLDSYMBOL_SHA256 = "d6771fee0772db2657796c8d0e20e1878bb3237f6d3ed1e828e1834a4ff743ca"


def check_mathjax_assets():
    """Require fixed SVG/speech resources; preserve the legacy CHTML resources."""

    if not MATHJAX_SCRIPT.is_file():
        raise SystemExit(f"缺少本地 MathJax：{MATHJAX_SCRIPT}")
    if hashlib.sha256(MATHJAX_SCRIPT.read_bytes()).hexdigest() != MATHJAX_SCRIPT_SHA256:
        raise SystemExit("本地 MathJax 脚本摘要不符；不能打印 PDF")
    if (not MATHJAX_BOLDSYMBOL.is_file() or
            hashlib.sha256(MATHJAX_BOLDSYMBOL.read_bytes()).hexdigest() != MATHJAX_BOLDSYMBOL_SHA256):
        raise SystemExit("本地 MathJax boldsymbol 扩展缺失或摘要不符；不能打印 PDF")
    for relative, expected in MATHJAX_SPEECH_ASSETS.items():
        path = MATHJAX_DIR / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"本地公式朗读资源缺失或摘要不符：{relative}")
    fonts = sorted(MATHJAX_FONT_DIR.glob("MathJax_*.woff"))
    if len(fonts) != 23 or any(path.stat().st_size == 0 for path in fonts):
        raise SystemExit("本地 MathJax WOFF 字体不完整；不能打印 PDF")
    if hashlib.sha256(MATHJAX_METRICS_FONT.read_bytes()).hexdigest() != MATHJAX_METRICS_FONT_SHA256:
        raise SystemExit("本地 SVG 单位度量字体摘要不符；不能打印 PDF")
    if not (MATHJAX_DIR / "LICENSE").is_file():
        raise SystemExit("本地 MathJax 许可文本缺失；不能打印 PDF")

CHAPTERS = [
    ("00_overview.md", "导读与导航"),
    ("00a_quickstart.md", "入门前哨 · 15 分钟动手上手"),
    ("00_math-foundations.md", "第 0 章 · 全书数学基础与信号分析预备"),
    ("01_problem-definition.md", "第 1 章 · 问题定义与双耳启示"),
    ("02_basics-signal-model.md", "第 2 章 · 声音到达阵列时发生了什么"),
    ("03_array-geometry.md", "第 3 章 · 阵列几何形态"),
    ("04_doa-estimation.md", "第 4 章 · 声源定位（DOA 估计）"),
    ("05_beamforming.md", "第 5 章 · 波束形成"),
    ("06_aec.md", "第 6 章 · 声学回声消除（AEC）"),
    ("07_wpe-dereverberation.md", "第 7 章 · 去混响（WPE）"),
    ("08_speech-separation.md", "第 8 章 · 语音分离"),
    ("09_source-tracking.md", "第 9 章 · 声源追踪"),
    ("10_engineering-practice.md", "第 10 章 · 工程实现、评测与产业实践"),
    ("11_selection-guide.md", "第 11 章 · 总结与选型指南"),
    ("12_acoustic-imaging.md", "第 12 章 · 声学成像与噪声源诊断"),
    ("13_distributed-enhancement.md", "第 13 章 · 分布式麦克风协同增强"),
    ("14_spatial-wearable-arrays.md", "第 14 章 · 空间声场与可穿戴阵列"),
    ("15_target-extraction-diarization.md", "第 15 章 · 条件目标提取与多通道日志"),
    ("16_appendix-symbols-math.md", "第 16 章 · 附录 A：符号术语数学"),
    ("17_appendix-guide.md", "第 17 章 · 附录 B：路径地图与练习"),
    ("18_appendix-advanced-math.md", "第 18 章 · 附录 C：进阶数学工具箱"),
]

MAX_MONOGRAPH_PDF_BYTES = 50 * 1024 * 1024
MAX_VOLUME_PDF_BYTES = 25 * 1024 * 1024
SOLUTIONS_DIR_ZH = ROOT / "solutions" / "exercises"
SOLUTIONS_DIR_EN = ROOT / "solutions_en" / "exercises"

VOLUME_SPECS = {
    1: {
        "id": 1,
        "slug": "vol1",
        "short_zh": "卷一",
        "subtitle_zh": "基础原理与核心任务",
        "title_zh": "麦克风阵列信号处理教程（卷一：基础原理与核心任务）",
        "end_marker_zh": "卷一完",
        "short_en": "Vol. 1",
        "subtitle_en": "Foundations & Core Tasks",
        "title_en": "Microphone Array Signal Processing (Volume 1: Foundations & Core Tasks)",
        "end_marker_en": "End of Volume 1",
        "chapters": (
            "00_overview.md",
            "00a_quickstart.md",
            "00_math-foundations.md",
            "01_problem-definition.md",
            "02_basics-signal-model.md",
            "03_array-geometry.md",
            "04_doa-estimation.md",
            "05_beamforming.md",
            "06_aec.md",
            "07_wpe-dereverberation.md",
            "08_speech-separation.md",
            "09_source-tracking.md",
        ),
        "optional_chapters": frozenset({"00_math-foundations.md"}),
        "include_solutions": False,
    },
    2: {
        "id": 2,
        "slug": "vol2",
        "short_zh": "卷二",
        "subtitle_zh": "实时工程、前沿专题与系统选型",
        "title_zh": "麦克风阵列信号处理教程（卷二：实时工程、前沿专题与系统选型）",
        "end_marker_zh": "卷二完",
        "short_en": "Vol. 2",
        "subtitle_en": "Real-Time Engineering, Topics & Selection",
        "title_en": "Microphone Array Signal Processing (Volume 2: Real-Time Engineering, Topics & Selection)",
        "end_marker_en": "End of Volume 2",
        "chapters": (
            "10_engineering-practice.md",
            "11_selection-guide.md",
            "12_acoustic-imaging.md",
            "13_distributed-enhancement.md",
            "14_spatial-wearable-arrays.md",
            "15_target-extraction-diarization.md",
        ),
        "optional_chapters": frozenset(),
        "include_solutions": False,
    },
    3: {
        "id": 3,
        "slug": "vol3",
        "short_zh": "卷三",
        "subtitle_zh": "独立习题全解与速查手册",
        "title_zh": "麦克风阵列信号处理教程（卷三：独立习题全解与速查手册）",
        "end_marker_zh": "卷三完",
        "short_en": "Vol. 3",
        "subtitle_en": "Solutions & Reference Cheatsheets",
        "title_en": "Microphone Array Signal Processing (Volume 3: Solutions & Reference Cheatsheets)",
        "end_marker_en": "End of Volume 3",
        "chapters": (
            "16_appendix-symbols-math.md",
            "17_appendix-guide.md",
            "18_appendix-advanced-math.md",
        ),
        "optional_chapters": frozenset({"18_appendix-advanced-math.md"}),
        "include_solutions": True,
    },
}

CHAPTER_VOLUME_MAP = {
    fname: vol_num
    for vol_num, spec in VOLUME_SPECS.items()
    for fname in spec["chapters"]
}

CHAPTER_SHORT_LABEL_ZH = {
    "00_overview.md": "导读",
    "00a_quickstart.md": "入门前哨",
    "00_math-foundations.md": "第 0 章",
    "01_problem-definition.md": "第 1 章",
    "02_basics-signal-model.md": "第 2 章",
    "03_array-geometry.md": "第 3 章",
    "04_doa-estimation.md": "第 4 章",
    "05_beamforming.md": "第 5 章",
    "06_aec.md": "第 6 章",
    "07_wpe-dereverberation.md": "第 7 章",
    "08_speech-separation.md": "第 8 章",
    "09_source-tracking.md": "第 9 章",
    "10_engineering-practice.md": "第 10 章",
    "11_selection-guide.md": "第 11 章",
    "12_acoustic-imaging.md": "第 12 章",
    "13_distributed-enhancement.md": "第 13 章",
    "14_spatial-wearable-arrays.md": "第 14 章",
    "15_target-extraction-diarization.md": "第 15 章",
    "16_appendix-symbols-math.md": "附录 A",
    "17_appendix-guide.md": "附录 B",
    "18_appendix-advanced-math.md": "附录 C",
}

CHAPTER_SHORT_LABEL_EN = {
    "00_overview.md": "Overview",
    "00a_quickstart.md": "Quick-Start",
    "00_math-foundations.md": "Ch. 0",
    "01_problem-definition.md": "Ch. 1",
    "02_basics-signal-model.md": "Ch. 2",
    "03_array-geometry.md": "Ch. 3",
    "04_doa-estimation.md": "Ch. 4",
    "05_beamforming.md": "Ch. 5",
    "06_aec.md": "Ch. 6",
    "07_wpe-dereverberation.md": "Ch. 7",
    "08_speech-separation.md": "Ch. 8",
    "09_source-tracking.md": "Ch. 9",
    "10_engineering-practice.md": "Ch. 10",
    "11_selection-guide.md": "Ch. 11",
    "12_acoustic-imaging.md": "Ch. 12",
    "13_distributed-enhancement.md": "Ch. 13",
    "14_spatial-wearable-arrays.md": "Ch. 14",
    "15_target-extraction-diarization.md": "Ch. 15",
    "16_appendix-symbols-math.md": "App. A",
    "17_appendix-guide.md": "App. B",
    "18_appendix-advanced-math.md": "App. C",
}

# 独立算法、工业实验与可直接练习的源 h4 纳入第三级导航。
PDF_THIRD_LEVEL_FILES = {
    "00_math-foundations.md",
    "01_problem-definition.md", "02_basics-signal-model.md", "03_array-geometry.md",
    "04_doa-estimation.md", "05_beamforming.md",
    "06_aec.md", "07_wpe-dereverberation.md", "08_speech-separation.md",
    "09_source-tracking.md", "10_engineering-practice.md",
    "11_selection-guide.md", "16_appendix-symbols-math.md",
    "17_appendix-guide.md", "18_appendix-advanced-math.md",
    "12_acoustic-imaging.md",
    "13_distributed-enhancement.md",
    "14_spatial-wearable-arrays.md",
    "15_target-extraction-diarization.md",
}


def chapter_number(filename):
    """Hidden published identity follows the topic, not its display number."""
    return pdf_topic_number(filename)


PDF_THIRD_LEVEL_CHAPTER_IDS = {
    f"ch-{chapter_number(name)}" for name, _label in CHAPTERS
    if name in PDF_THIRD_LEVEL_FILES
}

CSS = """
@page{size:A4;margin:16mm 15mm 18mm}
/* SVG ex dimensions and pre-typesetting width measurements must use the
   same .442em x-height as the fixed TeX font; CJK remains the body font. */
@font-face{font-family:"MASP TeX Metrics";src:url("../scripts/vendor/mathjax-3.2.2/output/chtml/fonts/woff-v2/MathJax_Math-Regular.woff") format("woff");font-weight:normal;font-style:normal}
span[data-pdf-math-id],mjx-container[jax="SVG"]{font-family:"MASP TeX Metrics";font-weight:normal;font-style:normal;font-synthesis:none}
/* Match the A4 content width before printing; the print snapshot must not
   receive thousands of late DOM changes from a different screen layout. */
body{font-family:"STHeiti","Hiragino Sans GB","Microsoft YaHei",sans-serif;font-variant-ligatures:none;font-size:16px;line-height:1.74;color:#1F2328;max-width:180mm;margin:0 auto;padding:0}
p{margin:0 0 1.2em;break-inside:avoid;orphans:2;widows:2}
ul,ol{margin:.5em 0 1.15em;padding-left:1.55em}
li{margin:.4em 0}
li>p{margin:.5em 0}
li:not(:has(p,ul,ol,pre,table,blockquote)){break-inside:avoid;page-break-inside:avoid;orphans:2;widows:2}
p>strong:first-child,li>strong:first-child{color:#14171A}
svg{max-width:100%;height:auto;box-sizing:border-box;break-inside:avoid;page-break-inside:avoid}
p:has(+ p > mjx-container[display="true"]){break-after:avoid;page-break-after:avoid}
p:has(> mjx-container[display="true"]){break-before:avoid;page-break-before:avoid}
img{max-width:100%;height:auto;display:block;margin:16px auto;border:1px solid #DFDAD0;border-radius:4px;padding:3px;background:#fff;box-sizing:border-box}
table{border-collapse:collapse;margin:16px 0;display:table;width:100%;table-layout:auto;overflow-x:visible;max-width:100%;box-sizing:border-box;border-top:1.5px solid #2A2E34;border-bottom:1.5px solid #2A2E34}
th,td{border-top:1px solid #E3DED3;border-bottom:1px solid #E3DED3;border-left:none;border-right:none;padding:6px 9px;font-size:13.5px;text-align:left;line-height:1.55}
th{background:#F5F2EB;color:#1C1E21;border-bottom:1px solid #8A8275}
tbody tr:nth-child(even) td{background:#FCFBF9}
code{font-family:Menlo,Monaco,Consolas,"STHeiti","Hiragino Sans GB","Microsoft YaHei",monospace;font-variant-ligatures:none;background:#F3F0E8;color:#1E3A56;border:1px solid #E0DBD0;padding:1px 5px;border-radius:3px;font-size:13px}
td,th{word-break:normal;overflow-wrap:break-word;hyphens:auto}
td code,th code,td a,th a{overflow-wrap:anywhere;word-break:break-word}
mjx-container{font-size:100%!important;max-width:100%;break-inside:avoid;page-break-inside:avoid}
mjx-container[jax="SVG"][display="true"]{display:inline-block!important;width:100%;padding:5px 0;box-sizing:border-box}
mjx-container[jax="SVG"][display="true"] svg{max-width:100%;height:auto}
mjx-container[jax="SVG"]:not([display="true"]){display:inline-block;padding-block:2px}
mjx-container[jax="SVG"]:not([display="true"]) svg{max-width:100%;height:auto}
td mjx-container[jax="SVG"],th mjx-container[jax="SVG"]{max-width:100%;overflow:visible}
td mjx-container[jax="SVG"] svg,th mjx-container[jax="SVG"] svg{max-width:100%;height:auto}
.pdf-table-header-math{display:inline-block;max-width:100%;height:auto;margin:0;padding:0;border:0;background:none}
pre{font-family:Menlo,Monaco,Consolas,"STHeiti","Hiragino Sans GB","Microsoft YaHei",monospace;font-variant-ligatures:none;background:#F5F3EE;color:#1F2328;border:1px solid #DFDAD0;border-left:3.5px solid #5C564D;padding:11px 14px;margin:14px 0;border-radius:4px;overflow-x:visible;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-width:100%;box-sizing:border-box;font-size:13px;line-height:1.55}
pre code{background:none;border:none;color:inherit;padding:0;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-width:100%;box-sizing:border-box}
blockquote{border-left:3.5px solid #B84A2E;margin:16px 0;padding:9px 14px;background:#F7F5F0;border-radius:0 4px 4px 0;color:#2B2E33}
blockquote p:last-child{margin-bottom:0}
hr{border:none;border-top:1px solid #DDD7CB;margin:24px 0}
a{color:#1F5A92;text-decoration:none}
h1{font-size:25px;color:#14171A;border-top:2.5px solid #1F5A92;border-bottom:1.5px solid #1C1E21;padding:10px 0 8px}
h2{font-size:20px;color:#14171A;border-left:3.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;padding:1px 0 6px 10px;margin:30px 0 13px;line-height:1.35}
h3{font-size:17.2px;color:#1F5A92;margin:24px 0 10px;line-height:1.4}
h4{font-size:15.8px;color:#2C2F33;border-left:2.5px solid #B84A2E;padding:1px 0 1px 8px;margin:18px 0 8px;line-height:1.4}
h3.tutorial-worked-heading{background:#FAF8F3;border-top:1.5px solid #237263;border-bottom:1px solid #E2DDD2;border-left:3.5px solid #237263;color:#1A574B;padding:6px 12px;border-radius:2px;margin:24px 0 12px;font-size:16.8px}
h3.tutorial-exercise-heading,h4.tutorial-exercise-heading{background:#F5F2EB;border-top:1.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;border-left:4px solid #1F5A92;color:#14171A;padding:7px 13px;border-radius:2px;margin:28px 0 12px;font-size:16.5px;line-height:1.45}
p.tutorial-exercise-lead{background:#F5F2EB;border-top:1.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;border-left:4px solid #1F5A92;padding:9px 14px;border-radius:2px;margin:24px 0 12px}
ol>li.tutorial-exercise-item{margin:16px 0}
.tutorial-exercise-card{background:#FAF8F3;border:1px solid #E0DBD0;border-left:3.5px solid #1F5A92;border-radius:3px;padding:10px 14px}
.tutorial-exercise-card>:first-child{margin-top:0}
.tutorial-exercise-card>:last-child{margin-bottom:0}
p.tutorial-solution-lead{background:#F3F6F4;border-left:3.5px solid #237263;padding:7px 12px;border-radius:0 3px 3px 0;margin-top:8px}
p.tutorial-solution-lead>strong:first-child{color:#1D5E51}
p.tutorial-problem-lead{border-left:2.5px solid #1F5A92;padding-left:10px}
p.tutorial-problem-lead>strong:first-child{color:#1F5A92}
.tutorial-exercise-id{white-space:nowrap;overflow-wrap:normal;font-family:Menlo,Monaco,Consolas,monospace;font-size:.9em;color:#B84A2E}
:is(.tutorial-exercise-heading,.tutorial-exercise-lead) .tutorial-exercise-id{color:#B84A2E;margin-right:3px}
.toc .tutorial-exercise-id{color:inherit;font-size:inherit;font-family:inherit}
.cover{padding:10px 0 6px;break-after:page;page-break-after:always}
.cover-banner{background:#F5F1E8;color:#1C1E21;border-top:5px solid #1C1E21;border-bottom:2px solid #B84A2E;padding:24px 26px 20px;text-align:left;margin:0 0 14px}
.cover-kicker{font-size:12px;letter-spacing:.11em;color:#B84A2E;margin:0 0 8px}
.cover h1{font-size:32px;color:#14171A;background:none;border:none;padding:0;margin:0 0 8px;line-height:1.22}
.cover .sub{font-size:15.5px;color:#45423C;margin:0;line-height:1.58}
.cover-art{margin:0 0 14px;text-align:center;break-inside:avoid;page-break-inside:avoid}
.cover-art svg{display:block;margin:0 auto;max-height:66mm;width:auto;max-width:100%;height:auto}
.cover-table{width:100%;border-collapse:collapse;margin:0 0 14px;table-layout:fixed;border-top:1.5px solid #1C1E21;border-bottom:1.5px solid #1C1E21}
.cover-table th{background:#EFEAE0;color:#1C1E21;border-top:none;border-bottom:1px solid #8A8275;padding:8px 12px;font-size:13.6px;text-align:left}
.cover-table td{background:#FAF8F4;border-top:1px solid #E0DBD0;border-bottom:none;padding:10px 12px;vertical-align:top;font-size:12.6px;color:#3B3E42;line-height:1.56}
.cover-table td strong{display:block;font-size:13.2px;color:#1F5A92;margin-bottom:4px}
.cover-stats-table{width:100%;border-collapse:collapse;margin:0 0 14px;table-layout:fixed;border-top:1.5px solid #1F5A92;border-bottom:1.5px solid #1F5A92}
.cover-stats-table th{background:#F5F2EB;color:#14171A;border-top:none;border-bottom:1px solid #D5CFC2;padding:7px 6px 4px;font-size:14.8px;text-align:center}
.cover-stats-table td{background:#FFFFFF;color:#5A554D;border:none;padding:4px 4px 7px;font-size:11.4px;text-align:center}
.cover .meta{font-size:12.5px;color:#4A4640;background:#F6F4EF;border-top:1px solid #D5CFC2;border-bottom:1px solid #D5CFC2;border-left:3.5px solid #B84A2E;padding:10px 14px;line-height:1.6;text-align:left;margin:0}
.pdf-unwrapped-details{margin:10px 0}
.pdf-unwrapped-summary{font-weight:700;color:#14171A;margin:0 0 6px}
.pdf-summary-ref{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px;background:#F7F5F0;border:1px solid #DDD7CB;border-left:3.5px solid #237263;border-radius:3px;padding:6px 11px;margin:10px 0;font-size:13.2px;line-height:1.45;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;word-break:break-word;break-inside:avoid;page-break-inside:avoid}
.pdf-summary-ref-title{font-weight:700;color:#14171A;max-width:100%;min-width:0;overflow-wrap:anywhere}
.pdf-summary-ref-target{color:#237263;font-size:12.2px;max-width:100%;min-width:0;overflow-wrap:anywhere}
.pdf-summary-ref-link{color:#1F5A92;font-size:12.2px;overflow-wrap:anywhere;word-break:break-word}
.math-microcard{max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;word-break:break-word}
.pdf-cross-vol-ref{color:#1F2328}
.pdf-cross-vol-badge{display:inline;font-size:.86em;color:#237263;font-weight:600;margin-left:2px}
.chap{page-break-before:always}
.toc-page>h1{font-size:26px;margin:0 0 14px}
.toc{columns:2;column-gap:26px;padding-left:18px;margin:0}
.toc>li{margin:5px 0;break-inside:auto;font-size:13.5px;color:#14171A}
.toc>li>a{display:inline-block;color:#14171A;break-after:avoid-column;break-after:avoid}
.toc .sec{font-size:12px;color:#3B3E42;padding-left:16px;margin:2px 0 4px}
.toc .sec>li{break-inside:avoid-column}
.toc .sec>li:has(.subsec){break-inside:auto}
.toc .sec>li>a{display:inline-block;break-after:avoid-column;break-after:avoid}
.toc .subsec{font-size:11px;color:#5A554D;padding-left:15px;margin:1px 0 3px}
.toc .subsec>li{break-inside:avoid-column}
.anchor-alias{position:relative;display:inline-block;width:0;height:0;overflow:hidden;pointer-events:none}
.pdf-anchor-references{position:absolute;top:-10000px;left:-10000px;font-size:1px;line-height:1px;color:transparent;pointer-events:none}
.pdf-anchor-references a{color:transparent}
.tutorial-math-tail{display:inline-block;white-space:nowrap;overflow-wrap:normal;vertical-align:baseline;overflow:visible}
.tutorial-math-tail mjx-assistive-mml{max-width:1px!important;min-width:0!important;white-space:normal}
.tutorial-table-label{white-space:nowrap;overflow-wrap:normal}
.book-end{text-align:center;color:#5A554D;margin:32px 0 8px;padding-top:12px;border-top:1px solid #DDD7CB;font-size:13px}
.book-ending{break-inside:avoid;page-break-inside:avoid}
/* MathJax 的 serif 中文回退在部分 macOS 字体中会生成部首码位的 ToUnicode。 */
mjx-mtext>mjx-utext{font-family:MJXZERO,"STHeiti","Hiragino Sans GB","Microsoft YaHei",sans-serif!important}
/* SVG fallback text must use the same tested CJK font as ordinary prose (prevents PingFang radical glitches). */
svg text{font-family:"STHeiti","Heiti SC","Helvetica Neue",Arial,sans-serif!important}
mjx-container[jax="SVG"] svg text{font-family:"STHeiti","Hiragino Sans GB","Microsoft YaHei",sans-serif!important}
body mjx-assistive-mml{width:1px!important;max-width:1px!important;min-width:0!important;height:1px!important;overflow:hidden!important}
@media print{
body{max-width:none;margin:0;padding:0}
.chap{page-break-before:always}
html[lang="zh-CN"] .toc .subsec{line-height:1.70}
pre,pre code{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-width:100%;box-sizing:border-box}
svg,img,table{max-width:100%;box-sizing:border-box}
.pdf-summary-ref,.math-microcard{max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;word-break:break-word}
table{display:table;width:100%;table-layout:auto;max-width:100%;box-sizing:border-box}
thead{display:table-header-group}
tr{break-inside:avoid}
td,th{word-break:normal;overflow-wrap:break-word;hyphens:auto}
td code,th code,td a,th a{overflow-wrap:anywhere;word-break:break-word}
td code,th code{hyphens:none}
/* MathJax 的行内长式与展示式均需留在 A4 正文宽度内。 */
mjx-container{font-size:100%!important;max-width:100%;break-inside:avoid;page-break-inside:avoid}
mjx-container[jax="SVG"][display="true"]{display:inline-block!important;width:100%;padding:5px 0;box-sizing:border-box}
mjx-container[jax="SVG"][display="true"] svg{max-width:100%;height:auto}
mjx-container[jax="SVG"]:not([display="true"]){display:inline-block;padding-block:2px}
mjx-container[jax="SVG"]:not([display="true"]) svg{max-width:100%;height:auto}
td mjx-container[jax="SVG"],th mjx-container[jax="SVG"]{max-width:100%;overflow:visible}
td mjx-container[jax="SVG"] svg,th mjx-container[jax="SVG"] svg{max-width:100%;height:auto}
h1,h2,h3,h4{break-after:avoid;break-inside:avoid;page-break-inside:avoid}
p.tutorial-exercise-lead{break-after:avoid;page-break-after:avoid}
.pdf-imaging-hand-example{break-inside:avoid;page-break-inside:avoid}
.chap p.tutorial-short-lead{break-after:avoid;page-break-after:avoid}
.chap p.tutorial-anchor-only{margin:0;break-after:avoid;page-break-after:avoid}
.chap>span.anchor-alias{display:block;break-after:avoid;page-break-after:avoid}
.chap p.tutorial-anchor-only+.anchor-alias,.chap>span.anchor-alias+.anchor-alias{break-before:avoid;page-break-before:avoid}
/* 第2章的图注和短引导句随其解释对象排版，避免只剩一行或孤立图注。 */
#ch-2 p:has(+ol),#ch-2 p:has(+ul){break-after:avoid;page-break-after:avoid}
#ch-2 p:has(>img[src$="fig03_near_far_field.png"]),#ch-2 p:has(>img[src$="fig05_room_acoustics.png"]){break-after:avoid;page-break-after:avoid}
/* 第5章图15和首段模型口径留在同页，避免读者翻页对照曲线。 */
#ch-5 p:has(>img[src$="fig15_wng_di.png"]){break-after:avoid;page-break-after:avoid}
/* 第6章图34稍收高并连着第一段图解，纸版可在同页读框图与说明。 */
#ch-6 img[src$="fig34_aec_pbfdaf_flow.png"]{max-height:180mm}
#ch-6 p:has(>img[src$="fig34_aec_pbfdaf_flow.png"]){break-after:avoid;page-break-after:avoid}
#ch-2 p:has(>strong:first-child):has(+p+p > mjx-container){break-after:avoid;page-break-after:avoid}
/* 第4章的整段粗体算例标题和进阶引导随下一段排版。 */
#ch-4 p:has(>strong:only-child){break-after:avoid;page-break-after:avoid}
/* 第5章表格题注跟随内容，长推导仍可自然跨页。 */
#ch-5 p:has(+table){break-after:avoid;page-break-after:avoid}
/* 第6章延伸阅读与第10章末尾总结作为一个完整列表，避免末一两条独占下一页。 */
#ch-6-sec-6-17+ol,#ch-10-sec-10-12+ol{break-inside:avoid;page-break-inside:avoid}
/* 第14章延伸阅读紧凑排列，避免最后一条参考文献独占一页。 */
#ch-16 #ch-16-sec-14-12{margin-top:14px;margin-bottom:6px}
#ch-16 #ch-16-sec-14-12~h3{margin-top:8px;margin-bottom:6px}
#ch-16 #ch-16-sec-14-12~p,#ch-16 #ch-16-sec-14-12~ul>li{margin-bottom:.3em;line-height:1.56}
/* 第9章末题 E09-28 保留字号与全部推导，收紧段间与公式外间距，避免末4行孤立占页。 */
#ch-9 p:has(>a#ch-9-e09-28)~h3{margin-bottom:8px}
#ch-9 p:has(>a#ch-9-e09-28)~p{margin-bottom:.42em;line-height:1.6}
#ch-9 p:has(>a#ch-9-e09-28)~p>mjx-container[display="true"]{margin:.5em 0}
/* 第11章的四条试听链接、末题 E11-29 与后续阅读在纸版紧凑排列，保留字号与链接并避免章末短节孤页。 */
#ch-11 p:has(>a:is([href$=".wav"],[href*="#audio-"]):only-child){margin-bottom:0}
#ch-11 p:has(>a#ch-11-e11-29)~h3,#ch-11 #ch-11-sec-11-7{margin-top:12px;margin-bottom:6px}
#ch-11 p:has(>a#ch-11-e11-29)~p,#ch-11 #ch-11-sec-11-7~p{margin-bottom:.4em;line-height:1.58}
#ch-11 p:has(>a#ch-11-e11-29)~ul>li{line-height:1.58}
#ch-11 p:has(>a#ch-11-e11-29)~p>mjx-container[display="true"]{margin:.45em 0}
/* 入门前哨末节保留完整命令块，让速查表、复现说明和后续阅读留在同页。 */
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~p{margin-bottom:.5em;line-height:1.58}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~pre{margin-block:8px;padding-block:7px;line-height:1.45}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~table{margin-block:8px}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~table :is(th,td){padding-block:3px;line-height:1.45}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~table th:first-child{white-space:nowrap}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~ul{margin-block:.35em .6em}
h2:is(#ch-19-sec-u-eb87b35631,#ch-19-sec-u-e928ef2543)~ul>li{margin-block:.2em;line-height:1.58}
h2#ch-19-sec-u-e928ef2543~blockquote{margin-block:12px;padding-block:7px}
html[lang="en"] #ch-19>h2#ch-19-sec-u-e928ef2543~p:has(+ul){break-after:avoid}
h2#ch-19-sec-u-eb87b35631~p{margin-bottom:.55em}
h2#ch-19-sec-u-eb87b35631~table{margin-block:10px}
h2#ch-19-sec-u-eb87b35631~table :is(th,td){padding-block:4px}
h2#ch-19-sec-u-eb87b35631~ul{margin-bottom:.8em}
/* 中文 E07-21 收紧作答区块的外间距，让两条预算结果留在同页。 */
html[lang="zh-CN"] #ch-7 p:has(>a#ch-7-e07-21)~p{margin-bottom:.6em}
html[lang="zh-CN"] #ch-7 p:has(>a#ch-7-e07-21)~ol>li>p{margin-block:.3em}
html[lang="zh-CN"] #ch-7 p:has(>a#ch-7-e07-21)~p>mjx-container[display="true"],
html[lang="zh-CN"] #ch-7 p:has(>a#ch-7-e07-21)~ol>li>p>mjx-container[display="true"]{margin-block:.6em}
/* 中文附录 A 末题收紧公式、表格和段落间距，让复算说明和推导同页。 */
html[lang="zh-CN"] #ch-12 p:has(>a#ch-12-e16-15)~h3{margin-bottom:8px}
html[lang="zh-CN"] #ch-12 p:has(>a#ch-12-e16-15)~p{margin-bottom:.3em;line-height:1.55}
html[lang="zh-CN"] #ch-12 p:has(>a#ch-12-e16-15)~p>mjx-container[display="true"]{margin:.5em 0}
html[lang="zh-CN"] #ch-12 p:has(>a#ch-12-e16-15)~table{margin:6px 0;break-inside:avoid;page-break-inside:avoid}
html[lang="zh-CN"] #ch-12 p:has(>a#ch-12-e16-15)~table :is(th,td){padding:3px 7px}
/* 英文 E05-20 收紧题目和答案的间距，让结论留在对照表与测试说明所在页。 */
html[lang="en"] #ch-5 #ch-5-sec-u-e9259f4c1b{margin-top:13px;margin-bottom:7px}
html[lang="en"] #ch-5 #ch-5-sec-u-e9259f4c1b~p{margin-bottom:.4em}
html[lang="en"] #ch-5 #ch-5-sec-u-e9259f4c1b~:is(ol,ul){margin-top:6px;margin-bottom:6px}
html[lang="en"] #ch-5 #ch-5-sec-u-e9259f4c1b~:is(ol,ul)>li{margin:.16em 0;line-height:1.56}
/* 第13章末题 E13-27 保留字号与全部推导，仅收紧段间与公式外间距，避免章末孤页。 */
#ch-15 p:has(>a#ch-15-e13-27)~h3{margin-bottom:8px}
#ch-15 p:has(>a#ch-15-e13-27)~p{margin-bottom:.42em;line-height:1.6}
#ch-15 p:has(>a#ch-15-e13-27)~p>mjx-container[display="true"]{margin:.5em 0}
#ch-0-sec-u-cc2724a31a+ul{break-inside:avoid;page-break-inside:avoid}
.chap>h1{margin:0 0 3mm;line-height:1.3}
.chap>h2:first-of-type{margin-top:3mm;margin-bottom:2mm;line-height:1.3}
blockquote:not(:has(table)),pre{break-inside:avoid}
/* 7 列及以上宽表在 A4 纸版下收紧内边距与字号，防止整本 PDF 触发额外缩放。 */
table:has(th:nth-child(7)) :is(th,td){padding:4px 5px;font-size:11.5px;overflow-wrap:anywhere}
/* A4 可用高度为 263 mm；紧凑的章/首节标题和图外间距共占约 33 mm。 */
img{max-height:225mm;object-fit:contain}
.cover,.cover *,h1,h2,h3,h4,th,td,code,pre,blockquote,.tutorial-exercise-id,.tutorial-exercise-lead,.tutorial-exercise-card,.tutorial-solution-lead,.pdf-summary-ref,.pdf-cross-vol-badge{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""


def plain_text(html):
    """去标签取纯文本（目录与结构文本用，保留行内公式供 MathJax 渲染）。"""
    t = re.sub(r"<[^>]+>", "", html)
    return re.sub(r"\s+", " ", t).strip()


_BOOKMARK_SUPERSCRIPT = str.maketrans("0123456789+-=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ")
_BOOKMARK_SUBSCRIPT = str.maketrans("0123456789+-", "₀₁₂₃₄₅₆₇₈₉₊₋")
_BOOKMARK_STYLE_CMDS = (
    "mathrm", "mathbf", "mathcal", "mathbb", "mathsf", "mathit", "mathtt",
    "mathfrak", "boldsymbol", "bm", "text", "textrm", "textbf", "textit",
    "operatorname*", "operatorname",
)
_BOOKMARK_OPERATORS = {
    "log", "ln", "exp", "sin", "cos", "tan", "max", "min", "arg", "det",
    "dim", "ker", "lim", "sup", "inf", "Pr", "deg", "gcd", "hom", "mod",
    "sec", "csc", "cot", "sinh", "cosh", "tanh", "arcsin", "arccos", "arctan",
}
_BOOKMARK_GREEK_AND_SYMBOLS = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ",
    "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ", "eta": "η",
    "theta": "θ", "vartheta": "θ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ",
    "pi": "π", "varpi": "π", "rho": "ρ", "varrho": "ρ",
    "sigma": "σ", "varsigma": "σ", "tau": "τ", "upsilon": "υ",
    "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ",
    "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Upsilon": "Υ",
    "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
    "ell": "ℓ", "infty": "∞", "partial": "∂", "nabla": "∇",
    "hbar": "ℏ", "Re": "Re", "Im": "Im", "emptyset": "∅", "varnothing": "∅",
    "forall": "∀", "exists": "∃", "angle": "∠", "degree": "°",
    "sum": "∑", "prod": "∏", "int": "∫",
}
_BOOKMARK_RELATIONS = {
    "times": "×", "cdot": "·", "pm": "±", "mp": "∓", "div": "÷",
    "otimes": "⊗", "odot": "⊙", "oplus": "⊕",
    "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆",
    "supset": "⊃", "supseteq": "⊇", "cup": "∪", "cap": "∩",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "ne": "≠", "neq": "≠", "approx": "≈", "equiv": "≡",
    "sim": "∼", "simeq": "≃", "cong": "≅", "propto": "∝",
    "perp": "⊥", "parallel": "‖", "prec": "≺", "succ": "≻",
    "preceq": "≼", "succeq": "≽",
    "to": "→", "rightarrow": "→", "leftarrow": "←", "leftrightarrow": "↔",
    "Rightarrow": "⇒", "Leftarrow": "⇐", "Leftrightarrow": "⇔", "iff": "⇔",
    "mapsto": "↦", "dots": "…", "ldots": "…", "cdots": "⋯",
    "ast": "*", "star": "★", "dagger": "†", "circ": "∘",
}
_BOOKMARK_DELIMS = {
    "lvert": "|", "rvert": "|", "vert": "|", "mid": "|",
    "lVert": "‖", "rVert": "‖", "Vert": "‖",
    "langle": "⟨", "rangle": "⟩",
    "lceil": "⌈", "rceil": "⌉", "lfloor": "⌊", "rfloor": "⌋",
}


def _read_braced_group(text: str, pos: int):
    if pos >= len(text) or text[pos] != "{":
        return None
    depth = 0
    for idx in range(pos, len(text)):
        if text[idx] == "{":
            depth += 1
        elif text[idx] == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1:idx], idx + 1
    return None


def _replace_tex_command_arg(text: str, cmd: str, transform) -> str:
    token = "\\" + cmd
    out = []
    i = 0
    n = len(text)
    while i < n:
        idx = text.find(token, i)
        if idx < 0:
            out.append(text[i:])
            break
        end_cmd = idx + len(token)
        if not cmd.endswith("*") and end_cmd < n and text[end_cmd].isalpha():
            out.append(text[i:end_cmd])
            i = end_cmd
            continue
        out.append(text[i:idx])
        j = end_cmd
        while j < n and text[j] == " ":
            j += 1
        braced = _read_braced_group(text, j)
        if braced is not None:
            inner, next_pos = braced
            out.append(transform(inner))
            i = next_pos
        elif j < n and (text[j].isalnum() or text[j] in "+-"):
            out.append(transform(text[j]))
            i = j + 1
        else:
            out.append(token)
            i = end_cmd
    return "".join(out)


def _replace_tex_fractions(text: str) -> str:
    for cmd in ("dfrac", "tfrac", "frac"):
        token = "\\" + cmd
        out = []
        i = 0
        n = len(text)
        while i < n:
            idx = text.find(token, i)
            if idx < 0:
                out.append(text[i:])
                break
            end_cmd = idx + len(token)
            if end_cmd < n and text[end_cmd].isalpha():
                out.append(text[i:end_cmd])
                i = end_cmd
                continue
            j = end_cmd
            while j < n and text[j] == " ":
                j += 1
            num = _read_braced_group(text, j)
            if num is None:
                out.append(text[i:end_cmd])
                i = end_cmd
                continue
            k = num[1]
            while k < n and text[k] == " ":
                k += 1
            den = _read_braced_group(text, k)
            if den is None:
                out.append(text[i:end_cmd])
                i = end_cmd
                continue
            out.append(text[i:idx])
            a, b = num[0].strip(), den[0].strip()
            a_fmt = f"({a})" if any(ch in a for ch in "+- ") else a
            b_fmt = f"({b})" if any(ch in b for ch in "+- ") else b
            out.append(f"{a_fmt}/{b_fmt}")
            i = den[1]
        text = "".join(out)
    return text


def _tex_math_to_plain(expr: str) -> str:
    s = expr.strip()
    s = re.sub(
        r"\\(?:left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|big|Big|bigg|Bigg)(?![A-Za-z])",
        "", s,
    )
    s = re.sub(r"\\(?:quad|qquad)(?![A-Za-z])", " ", s)
    s = re.sub(r"\\[,;: ]", " ", s)
    s = s.replace("\\!", "")
    s = s.replace("\\{", "\ue001").replace("\\}", "\ue002")
    s = re.sub(r"\\([%&#_])", r"\1", s)
    for _ in range(4):
        prev = s
        for cmd in _BOOKMARK_STYLE_CMDS:
            s = _replace_tex_command_arg(s, cmd, lambda inner: inner)
        if s == prev:
            break
    s = _replace_tex_fractions(s)
    s = _replace_tex_command_arg(
        s, "sqrt",
        lambda inner: (f"√{inner.strip()}"
                       if re.fullmatch(r"[A-Za-z0-9]+", inner.strip())
                       else f"√({inner.strip()})"),
    )
    for cmd, comb in (("widehat", "\u0302"), ("hat", "\u0302"),
                      ("widetilde", "\u0303"), ("tilde", "\u0303"),
                      ("overline", "\u0304"), ("bar", "\u0304")):
        s = _replace_tex_command_arg(
            s, cmd, lambda inner, c=comb: (inner[0] + c + inner[1:]) if inner else "")
    s = _replace_tex_command_arg(s, "vec", lambda inner: inner)
    s = re.sub(r"\^\s*\{\s*\\circ\s*\}|\^\s*\\circ(?![A-Za-z])", "°", s)
    s = re.sub(r"\^\s*\{\s*\\top\s*\}|\^\s*\\top(?![A-Za-z])", "ᵀ", s)

    def _op_repl(match):
        name = match.group(1)
        before = s[match.start() - 1] if match.start() > 0 else ""
        after = s[match.end()] if match.end() < len(s) else ""
        pre = " " if before and before.isalnum() else ""
        post = " " if after and after.isalnum() else ""
        return pre + name + post

    s = re.sub(
        r"\\(" + "|".join(sorted(_BOOKMARK_OPERATORS, key=len, reverse=True)) + r")(?![A-Za-z])",
        _op_repl, s,
    )
    s = re.sub(
        r"\\(" + "|".join(sorted(_BOOKMARK_RELATIONS, key=len, reverse=True)) + r")(?![A-Za-z])",
        lambda m: _BOOKMARK_RELATIONS[m.group(1)], s,
    )
    s = re.sub(
        r"\\(" + "|".join(sorted(_BOOKMARK_DELIMS, key=len, reverse=True)) + r")(?![A-Za-z])",
        lambda m: _BOOKMARK_DELIMS[m.group(1)], s,
    )
    s = re.sub(
        r"\\(" + "|".join(sorted(_BOOKMARK_GREEK_AND_SYMBOLS, key=len, reverse=True))
        + r")(?![A-Za-z])([ \t]+(?=[A-Za-z0-9(]))?",
        lambda m: _BOOKMARK_GREEK_AND_SYMBOLS[m.group(1)], s,
    )

    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch in ("^", "_") and i + 1 < n:
            j = i + 1
            while j < n and s[j] == " ":
                j += 1
            braced = _read_braced_group(s, j)
            if braced is not None:
                arg, next_pos = braced
                arg = arg.strip()
            elif j < n:
                arg, next_pos = s[j], j + 1
            else:
                out.append(ch)
                i += 1
                continue
            if ch == "^":
                if arg and all(c in "0123456789+-=()ni" for c in arg):
                    out.append(arg.translate(_BOOKMARK_SUPERSCRIPT))
                else:
                    out.append("^" + arg)
            else:
                if arg and all(c in "0123456789+-" for c in arg):
                    out.append(arg.translate(_BOOKMARK_SUBSCRIPT))
                else:
                    out.append("_" + arg)
            i = next_pos
        else:
            out.append(ch)
            i += 1
    s = "".join(out)
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\ue001", "{").replace("\ue002", "}")
    s = re.sub(r"\\([A-Za-z]+)", r"\1", s)
    s = s.replace("\\", "")
    return re.sub(r"\s+", " ", s).strip()


def bookmark_plain_text(html_or_text: str) -> str:
    """将含 HTML 或行内 LaTeX 的标题转为纯净 Unicode 文本，专供 PDF /Outlines 书签使用。"""
    t = re.sub(r"<[^>]+>", "", html_or_text)
    t = html_lib.unescape(t)
    t = re.sub(
        r"\$\$(.+?)\$\$|\$([^$]+?)\$",
        lambda m: _tex_math_to_plain(m.group(1) if m.group(1) is not None else m.group(2)),
        t,
        flags=re.S,
    )
    if "\\" in t:
        t = _tex_math_to_plain(t)
    t = t.replace("$", "")
    return re.sub(r"\s+", " ", t).strip()


def toc_label(title):
    """Keep complete exercise IDs together without changing link destinations.

    Filenames, paths and longer Unicode identifiers are not exercise labels.
    The span is present before MathJax/printing, so print capture stays stable.
    """
    def identifier_char(char):
        return bool(char) and (char == '_' or unicodedata.category(char)[0] in 'LNM')

    def protect(match):
        before = title[match.start() - 1] if match.start() else ''
        after = title[match.end():match.end() + 1]
        suffix = title[match.end() + 1:match.end() + 2]
        if (identifier_char(before) or before in ('/', '\\', '.', '-') or
                identifier_char(after) or after in ('/', '\\', '-') or
                (after == '.' and identifier_char(suffix))):
            return match.group(0)
        return f'<span class="tutorial-exercise-id">{match.group(0)}</span>'

    return re.sub(r'E[0-9]{2}-[0-9]{2}', protect, title)


def source_digest():
    """发布输入的稳定摘要；避免把生成物自身所在提交写回生成物造成循环漂移。"""
    from scripts.figure_report_contracts import FIGURE_REPORTS
    digest = hashlib.sha256()
    # Use the repository's case-sensitive path order on every host.
    path_order = lambda path: path.parts
    paths = sorted(SRC.glob("*.md"), key=path_order)
    paths += [build_site.RESEARCH_ROOT / name for name, _ in build_site.RESEARCH]
    paths += [ROOT / "scripts" / "build_site.py", ROOT / "scripts" / "build_markdown_helpers.py",
              build_site.INLINE_LAYOUT_PATH,
              ROOT / "scripts" / "heading_aliases.py",
              ROOT / "scripts" / "chapter_identity.py",
              ROOT / "scripts" / "chapter_numbering.json",
              ROOT / "scripts" / "legacy_sequential_anchors.json",
              ROOT / "scripts" / "code_layout.py"]
    paths += sorted((path for path in MATHJAX_DIR.rglob("*") if path.is_file()), key=path_order)
    paths += sorted((ROOT / "figures").glob("fig*.png"), key=path_order)
    paths.append(ROOT / "codes/chapters/appendix_b/room_audio/ROOM_RESULTS.png")
    paths.append(COVER_SVG_ZH)
    paths += [Path(__file__), PDF_MATH_SCRIPT,
              ROOT / "scripts" / "plot_style.py",
              ROOT / "scripts" / "make_concept_figures.py",
              ROOT / "scripts" / "concept_figures_part1.py",
              ROOT / "scripts" / "concept_figures_part2.py",
              ROOT / "scripts" / "concept_figures_part3.py",
              ROOT / "scripts" / "make_pedagogy_figures.py",
              ROOT / "scripts" / "pedagogy_figures_part1.py",
              ROOT / "scripts" / "pedagogy_figures_part2.py",
              ROOT / "scripts" / "pedagogy_figures_part3.py",
              ROOT / "scripts" / "pedagogy_figures_part4.py",
              ROOT / "scripts" / "make_math_figures.py",
              ROOT / "scripts" / "make_figures.py",
              ROOT / "scripts" / "make_aec_figures.py",
              ROOT / "scripts" / "make_beamforming_figures.py",
              ROOT / "scripts" / "make_reference_figures.py",
              ROOT / "scripts" / "make_delay_figures.py",
              ROOT / "scripts" / "make_css_figures.py",
              ROOT / "scripts" / "make_tracking_figures.py",
              ROOT / "scripts" / "make_channel_figures.py",
              ROOT / "scripts" / "make_selection_figures.py",
              ROOT / "scripts" / "make_wearable_figures.py",
              ROOT / "scripts" / "make_tse_figures.py",
              ROOT / "requirements.txt"]
    paths.append(ROOT / "codes/chapters/ch00/io_contracts.py")
    paths += [ROOT / entry.report_relative for entry in FIGURE_REPORTS]
    paths += [ROOT / "scripts/figure_report_contracts.py",
              ROOT / "scripts/portable_figure_report_checks.py",
              ROOT / "scripts/pdf_input_identity.py", ROOT / "scripts/quality_check.py"]
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


HTML_TO_CH = {fname.replace(".md", ".html"): chapter_number(fname) for fname, _ in CHAPTERS}
HTML_TO_CH.update({old: HTML_TO_CH[current] for old, current in LEGACY_HTML_ROUTES.items()})
REPOSITORY_BLOB_BASE = "https://github.com/nanless/microphone-array-tutorial/blob/main/"


def heading_anchor(text, fallback_index):
    """与分页站一致：编号标题用 sec-x-y，其余用稳定内容摘要（剥离末尾统一星标以稳住历史锚点）。"""
    label = plain_text(text)
    numbered = re.match(r"^(\d+(?:\.\d+)+)(?=\s|$)", label)
    if numbered:
        return "sec-" + numbered.group(1).replace(".", "-")
    canonical = re.sub(r"\s*\[★{1,3}\s+[^\]]+\]\s*$", "", label).strip()
    if canonical:
        return "sec-u-" + hashlib.sha1(canonical.encode("utf-8")).hexdigest()[:10]
    return f"sec-{fallback_index}"


def is_exercise_anchor(fragment, source_path):
    """仅接受目标源文实际声明的稳定练习 ID，避免把拼错链接带入 PDF。"""
    if not re.fullmatch(r"e\d{2}-\d{2}", fragment):
        return False
    source_path = Path(source_path)
    name = canonical_source(source_path.name)
    fragment = canonical_exercise(name, fragment)
    return bool(re.search(
        rf'<a\s+id=[\"\']{re.escape(fragment)}[\"\']\s*>',
        source_path.with_name(name).read_text(encoding="utf-8")))


def is_explicit_anchor(fragment, source_path):
    """接受目标源文实际声明的显式锚点（如导读中的 audio-assets）。"""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", fragment):
        return False
    source_path = Path(source_path)
    name = canonical_source(source_path.name)
    return bool(re.search(
        rf'<a\s+id=[\"\']{re.escape(fragment)}[\"\']\s*>',
        source_path.with_name(name).read_text(encoding="utf-8")))


def rewrite_book_links(html, *, allowed_chapters=None):
    """把分篇链接改成合订本内部链接，兼容新旧标识。"""
    def repl(m):
        fname, fragment, text = m.group(1), m.group(2), m.group(3)
        idx = HTML_TO_CH.get(fname)
        if idx is None:
            return m.group(0)
        md_name = "00_overview.md" if fname == "index.html" else fname.replace(".html", ".md")
        canon_md = canonical_source(md_name)
        if allowed_chapters is not None and canon_md not in allowed_chapters:
            return m.group(0)
        if not fragment:
            target = f"ch-{idx}"
        elif idx == 0 and fragment == "course-cases":
            target = "ch-0-audio-assets"
        elif re.fullmatch(r"sec-(?:\d+(?:-\d+)*|u-[0-9a-f]{10}(?:-\d+)?)", fragment):
            # sec-1 是分篇页标题；合订时该重复标题被外层 ch-N 标题替代。
            target = f"ch-{idx}" if fragment == "sec-1" else f"ch-{idx}-{fragment}"
        elif is_exercise_anchor(fragment, SRC / md_name):
            canon = canonical_exercise(canon_md, fragment)
            target = f"ch-{idx}-{canon}"
        elif is_explicit_anchor(fragment, SRC / md_name):
            target = f"ch-{idx}-{fragment}"
        else:
            raise ValueError(f"合订本无法映射章节锚点：{fname}#{fragment}")
        return f'<a href="#{target}">{text}</a>'

    return re.sub(
        r'<a href="(?:\./)?([^"#/]+\.html)(?:#([^"]+))?">(.*?)</a>',
        repl, html, flags=re.S)


def inline_cover_svg(svg_path: Path) -> str:
    """Safely inline a static cover SVG into PDF HTML without adding <img> elements."""
    raw = Path(svg_path).read_text(encoding="utf-8")
    raw = re.sub(r"^\s*<\?xml\b[^>]*\?>\s*", "", raw, flags=re.I)
    raw = re.sub(r"^\s*<!DOCTYPE\b[^>]*>\s*", "", raw, flags=re.I).strip()
    if not raw.startswith("<svg") or not raw.endswith("</svg>"):
        raise ValueError(f"封面矢量图格式无效：{svg_path}")
    svg_ids = set(re.findall(r'\bid="([^"]+)"', raw))
    if svg_ids:
        id_map = {old: f"pdf-cover-{old}" for old in svg_ids}

        def _rewrite_id(match):
            return f'id="{id_map.get(match.group(1), match.group(1))}"'

        def _rewrite_labelledby(match):
            tokens = [id_map.get(tok, tok) for tok in match.group(1).split()]
            return f'aria-labelledby="{" ".join(tokens)}"'

        def _rewrite_url_ref(match):
            ref = match.group(1)
            return f"url(#{id_map.get(ref, ref)})"

        raw = re.sub(r'\bid="([^"]+)"', _rewrite_id, raw)
        raw = re.sub(r'\baria-labelledby="([^"]+)"', _rewrite_labelledby, raw)
        raw = re.sub(r"url\(#([^)]+)\)", _rewrite_url_ref, raw)
    return f'<div class="cover-art">{raw}</div>'


_HEAVY_DETAILS_CLASS_KEYWORDS = ("solution", "deep-dive", "t3-proof")
_HTML_ATTR_RE = re.compile(
    r'([a-zA-Z_:][a-zA-Z0-9_.:-]*)(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+)))?'
)
_DETAILS_TAG_TOKEN_RE = re.compile(r"<(/?)details\b([^>]*)>", re.I)


def _parse_html_attrs(attr_str: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for m in _HTML_ATTR_RE.finditer(attr_str):
        key = m.group(1).lower()
        val = m.group(2) if m.group(2) is not None else (
            m.group(3) if m.group(3) is not None else (m.group(4) or "")
        )
        attrs[key] = html_lib.unescape(val)
    return attrs


def _keep_safe_details_attrs(attr_str: str, css_class: str) -> str:
    kept = []
    id_match = re.search(r'\bid=(["\'])([^"\']+)\1', attr_str, flags=re.I)
    if id_match:
        kept.append(f'id="{id_match.group(2)}"')
    cls_match = re.search(r'\bclass=(["\'])([^"\']+)\1', attr_str, flags=re.I)
    if cls_match:
        merged = f"{css_class} {cls_match.group(2)}".strip()
    else:
        merged = css_class
    kept.append(f'class="{merged}"')
    for dm in re.finditer(r'\b(data-[a-z0-9_-]+)=(["\'])([^"\']*)\2', attr_str, flags=re.I):
        kept.append(f'{dm.group(1)}="{dm.group(3)}"')
    return " " + " ".join(kept)


def _extract_direct_summary(inner_html: str) -> tuple[str | None, str, str]:
    """Return (summary_attrs, summary_inner, remaining_html) for a direct <summary> child."""
    token_re = re.compile(r"<(/?)(details|summary)\b([^>]*)>", re.I)
    details_depth = 0
    summary_start = None
    summary_attrs = ""
    summary_content_start = None
    for m in token_re.finditer(inner_html):
        closing = bool(m.group(1))
        tag = m.group(2).lower()
        if tag == "details":
            if not closing:
                details_depth += 1
            elif details_depth > 0:
                details_depth -= 1
            continue
        if details_depth != 0:
            continue
        if not closing and summary_start is None:
            summary_start = m.start()
            summary_attrs = m.group(3) or ""
            summary_content_start = m.end()
        elif closing and summary_start is not None:
            summary_inner = inner_html[summary_content_start:m.start()]
            remaining = inner_html[:summary_start] + inner_html[m.end():]
            return summary_attrs, summary_inner, remaining
    return None, "", inner_html


def _render_summary_ref_bar(details_attr_str: str, details_attrs: dict[str, str],
                            summary_attrs: str | None, summary_inner: str, *, lang: str) -> str:
    """Render a compact 1-line print reference bar for summary-ref / heavy collapsed blocks."""
    cls_lower = details_attrs.get("class", "").lower()
    is_en = str(lang).lower().startswith("en")
    title_html = summary_inner.strip()
    if not title_html:
        title_html = "Extended Derivation / Solution" if is_en else "延伸推导 / 详解"

    sum_id_attr = ""
    if summary_attrs:
        sid_m = re.search(r'\bid=(["\'])([^"\']+)\1', summary_attrs, flags=re.I)
        if sid_m:
            sum_id_attr = f' id="{sid_m.group(2)}"'

    ref = details_attrs.get("data-ref", "").strip()
    ref_label = details_attrs.get("data-ref-label", "").strip()
    if ref:
        escaped_ref = html_lib.escape(ref, quote=True)
        if re.match(r"^https?://", ref, re.I):
            label = html_lib.escape(ref_label or ("在线详解 ↗" if not is_en else "Online reference ↗"))
            ref_html = (
                f'<span class="pdf-summary-ref-target">'
                f'<a class="pdf-summary-ref-link" href="{escaped_ref}">{label}</a>'
                f'</span>'
            )
        elif re.search(r"\.(?:md|html?)(?:#[^#\s]*)?$", ref, re.I):
            label = html_lib.escape(ref_label or ("详见卷三 / 在线版" if not is_en else "See Vol. 3 / Online"))
            ref_html = (
                f'<span class="pdf-summary-ref-target">'
                f'<a class="pdf-summary-ref-link" href="{escaped_ref}">{label}</a>'
                f'</span>'
            )
        else:
            display = f"{ref_label}（{ref}）" if (ref_label and not is_en) else (
                f"{ref_label} ({ref})" if ref_label else f"→ {ref}"
            )
            ref_html = f'<span class="pdf-summary-ref-target">{html_lib.escape(display)}</span>'
    else:
        if "solution" in cls_lower:
            default_hint = (
                "Full solution in Vol. 3 (Solutions & Reference Cheatsheets) or online edition"
                if is_en else "完整解答见卷三《独立习题全解与速查手册》或在线交互版"
            )
        elif "t3-proof" in cls_lower:
            default_hint = (
                "Full formal proof in the online interactive edition (T3 track)"
                if is_en else "完整严格证明见在线交互版（T3 进阶轨道）"
            )
        else:
            default_hint = (
                "Detailed expansion in Vol. 3 or online interactive edition"
                if is_en else "详细展开见卷三或在线交互版"
            )
        ref_html = f'<span class="pdf-summary-ref-target">{html_lib.escape(default_hint)}</span>'

    div_attrs = _keep_safe_details_attrs(details_attr_str, "pdf-summary-ref")
    return (
        f'<div{div_attrs}>'
        f'<span class="pdf-summary-ref-title"{sum_id_attr}>{title_html}</span>'
        f'{ref_html}'
        f'</div>'
    )


def _transform_details_blocks(fragment: str, *, lang: str, expand_heavy_classes: bool) -> str:
    """Recursively process top-level <details>...</details> spans with proper nesting."""
    out: list[str] = []
    pos = 0
    n = len(fragment)
    while pos < n:
        open_m = _DETAILS_TAG_TOKEN_RE.search(fragment, pos)
        if open_m is None:
            out.append(fragment[pos:])
            break
        if open_m.group(1):  # stray </details>
            out.append(fragment[pos:open_m.start()])
            pos = open_m.end()
            continue
        out.append(fragment[pos:open_m.start()])
        depth = 1
        scan = open_m.end()
        close_m = None
        for tok in _DETAILS_TAG_TOKEN_RE.finditer(fragment, scan):
            if tok.group(1):
                depth -= 1
                if depth == 0:
                    close_m = tok
                    break
            else:
                depth += 1
        if close_m is None:
            # Unclosed <details>: degrade safely to expanded div so no raw tag remains.
            inner = _transform_details_blocks(
                fragment[open_m.end():], lang=lang, expand_heavy_classes=expand_heavy_classes
            )
            out.append(f"<div{_keep_safe_details_attrs(open_m.group(2), 'pdf-unwrapped-details')}>{inner}</div>")
            pos = n
            break

        details_attr_str = open_m.group(2)
        inner_html = fragment[open_m.end():close_m.start()]
        attrs = _parse_html_attrs(details_attr_str)
        policy = attrs.get("data-pdf", "").strip().lower()
        cls_lower = attrs.get("class", "").lower()
        is_heavy = any(kw in cls_lower for kw in _HEAVY_DETAILS_CLASS_KEYWORDS)

        if policy == "omit":
            pass
        elif policy == "summary-ref" or (not policy and is_heavy and not expand_heavy_classes):
            sum_attrs, sum_inner, _rest = _extract_direct_summary(inner_html)
            out.append(_render_summary_ref_bar(details_attr_str, attrs, sum_attrs, sum_inner, lang=lang))
        else:
            # Explicit data-pdf="expand", ordinary legacy <details>, or Vol 3 solution expansion.
            sum_attrs, sum_inner, rest = _extract_direct_summary(inner_html)
            expanded_rest = _transform_details_blocks(
                rest, lang=lang, expand_heavy_classes=expand_heavy_classes
            )
            summary_html = (
                f"<div{_keep_safe_details_attrs(sum_attrs, 'pdf-unwrapped-summary')}>{sum_inner}</div>"
                if sum_attrs is not None else ""
            )
            out.append(
                f"<div{_keep_safe_details_attrs(details_attr_str, 'pdf-unwrapped-details')}>"
                f"{summary_html}{expanded_rest}</div>"
            )
        pos = close_m.end()
    return "".join(out)


def unwrap_details_for_pdf(html: str, *, lang: str = "zh", expand_heavy_classes: bool = False) -> str:
    """Process <details>/<summary> blocks for print according to data-pdf policy.

    - data-pdf="expand": expand inline as <div>s (short core hints).
    - data-pdf="summary-ref" (or unannotated heavy class containing solution/deep-dive/t3-proof):
      replace with a compact 1-line print reference bar (<summary> title + data-ref target).
    - data-pdf="omit": completely omit from print output (interactive audio widget help).
    - Unannotated ordinary <details>: expand inline for full backwards compatibility.
    """
    if not re.search(r"<(?:details|summary)\b", html, flags=re.I):
        return html
    protected_spans = []

    def _mask(match):
        token = f"\ue010PDFPROT{len(protected_spans)}\ue011"
        protected_spans.append(match.group(0))
        return token

    masked = re.sub(
        r"<!--.*?-->|<(script|style|pre|code)\b[^>]*>.*?</\1>",
        _mask,
        html,
        flags=re.I | re.S,
    )
    masked = _transform_details_blocks(masked, lang=lang, expand_heavy_classes=expand_heavy_classes)
    # Clean up any stray <summary> tags that existed outside <details>.
    masked = re.sub(
        r"<summary\b([^>]*)>",
        lambda m: f"<div{_keep_safe_details_attrs(m.group(1), 'pdf-unwrapped-summary')}>",
        masked,
        flags=re.I,
    )
    masked = re.sub(r"</summary\s*>", "</div>", masked, flags=re.I)

    for idx, original in enumerate(protected_spans):
        masked = masked.replace(f"\ue010PDFPROT{idx}\ue011", original)
    return masked


def assert_no_details_in_pdf_html(page: str) -> None:
    """Fail fast if any raw <details> element remains before writing combined PDF HTML."""
    stripped = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    if re.search(r"<details\b", stripped, flags=re.I):
        raise ValueError("PDF 合订 HTML 仍残留 <details> 标签，请先解包展开")


def _audio_anchor_slug(group: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-") or "sample"
    return f"audio-{slug}"


def _site_playable_audio_relpath(target: Path, main_audio: dict[Path, str] | None = None) -> str | None:
    """Resolve a local WAV file to the exact site-relative playable path used by build_site.py."""
    if target is None or target.suffix.lower() != ".wav":
        return None
    resolved = target.resolve()
    main_map = main_audio if main_audio is not None else build_site.main_audio_sources()
    if resolved in main_map:
        return "audio/" + main_map[resolved]
    if resolved.parent == build_site.REAL_AUDIO_ROOT.resolve():
        # Preserve the 16-channel raw DEMAND file as a repository download link, matching build_site.py.
        if resolved.name == "demand_nriver_16ch_10s.wav":
            return None
        if resolved.name in build_site.REAL_AUDIO_FILES:
            return "real_audio/" + resolved.name
        return None
    if resolved.parent == build_site.ROOM_AUDIO_ROOT.resolve() and resolved.is_file():
        return "room_audio/" + resolved.name
    folder_rules = (
        (build_site.TRACKING_AUDIO_ROOT, set(build_site.TRACKING_AUDIO_WAVS), "tracking_audio"),
        (build_site.MOVING_AUDIO_ROOT, set(build_site.MOVING_AUDIO_WAVS), "moving_audio"),
        (build_site.GSS_AUDIO_ROOT, set(build_site.GSS_AUDIO_WAVS), "gss_audio"),
        (build_site.BINAURAL_AUDIO_ROOT, set(build_site.BINAURAL_AUDIO_WAVS), "binaural_audio"),
        (build_site.SPECTRAL_AUDIO_ROOT, set(build_site.SPECTRAL_AUDIO_WAVS), "spectral_audio"),
        (build_site.STFT_AUDIO_ROOT, set(build_site.STFT_AUDIO_WAVS), "stft_audio"),
        (build_site.SWEEP_AUDIO_ROOT, set(build_site.SWEEP_AUDIO_WAVS), "sweep_audio"),
        (build_site.BASELINE_AUDIO_ROOT, set(build_site.BASELINE_AUDIO_WAVS), "baseline_audio"),
        (build_site.REFLECTION_AUDIO_ROOT, set(build_site.REFLECTION_AUDIO_WAVS), "reflection_audio"),
        (build_site.BINAURAL_BEAMFORMING_ROOT, set(build_site.BINAURAL_BEAMFORMING_WAVS), "binaural_beamforming_audio"),
        (build_site.PHASE_AUDIO_ROOT, set(build_site.PHASE_AUDIO_WAVS), "phase_audio"),
        (build_site.GEOMETRY_AUDIO_ROOT, set(build_site.GEOMETRY_AUDIO_WAVS), "geometry_audio"),
        (build_site.DERIVATIVE_AUDIO_ROOT, set(build_site.DERIVATIVE_AUDIO_WAVS), "derivative_audio"),
        (build_site.APA_AUDIO_ROOT, set(build_site.APA_AUDIO_WAVS), "apa_audio"),
        (build_site.REFERENCE_AUDIO_ROOT, set(build_site.REFERENCE_AUDIO_WAVS), "reference_audio"),
        (build_site.DELAY_AUDIO_ROOT, set(build_site.DELAY_AUDIO_WAVS), "delay_audio"),
        (build_site.CSS_AUDIO_ROOT, set(build_site.CSS_AUDIO_WAVS), "css_audio"),
        (build_site.MINT_AUDIO_ROOT, set(build_site.MINT_AUDIO_WAVS), "mint_audio"),
        (build_site.SCENARIO_AUDIO_ROOT, set(build_site.SCENARIO_AUDIO_WAVS), "scenario_audio"),
        (build_site.RESPONSE_AUDIO_ROOT, set(build_site.RESPONSE_AUDIO_WAVS), "response_audio"),
        (build_site.DISTRIBUTED_AUDIO_ROOT, set(build_site.DISTRIBUTED_AUDIO_WAVS), "distributed_audio"),
        (build_site.WEARABLE_AUDIO_ROOT, set(build_site.WEARABLE_AUDIO_WAVS), "wearable_audio"),
        (build_site.TSE_AUDIO_ROOT, set(build_site.TSE_AUDIO_WAVS), "tse_audio"),
        (build_site.IMAGING_AUDIO_ROOT, set(build_site.IMAGING_AUDIO_WAVS), "imaging_audio"),
        (build_site.WEIGHTED_AUDIO_ROOT, set(build_site.WEIGHTED_AUDIO_WAVS), "weighted_audio"),
        (build_site.NOISE_AUDIO_ROOT, set(build_site.NOISE_AUDIO_WAVS), "noise_audio"),
        (build_site.CHANNEL_AUDIO_ROOT, set(build_site.CHANNEL_AUDIO_WAVS), "channel_audio"),
        (build_site.MASK_AUDIO_ROOT, set(build_site.MASK_AUDIO_WAVS), "mask_audio"),
        (build_site.FOCUS_AUDIO_ROOT, set(build_site.FOCUS_AUDIO_WAVS), "focus_audio"),
    )
    for root_dir, allowed_names, published_folder in folder_rules:
        if resolved.parent == root_dir.resolve() and resolved.name in allowed_names:
            return f"{published_folder}/{resolved.name}"
    if (resolved.parent == build_site.LOCATA_AUDIO_ROOT.resolve()
            and re.fullmatch(r"[a-z0-9_]+\.wav", resolved.name)
            and resolved.is_file()):
        return "../assets/readme/cases/locata/" + resolved.name
    if (build_site.CLINIC_AUDIO_ROOT.is_dir()
            and resolved.is_relative_to(build_site.CLINIC_AUDIO_ROOT.resolve())
            and resolved.is_file()):
        rel_clinic = resolved.relative_to(build_site.CLINIC_AUDIO_ROOT.resolve()).as_posix()
        return "../assets/real_audio_clinic/" + rel_clinic
    return None


def published_audio_anchor_url(wav_site_path: str, source_name: str, *, english: bool = False,
                               anchor_id: str | None = None, main_groups=None) -> str:
    """Build the interactive online-site anchor URL for a playable WAV asset."""
    canon = canonical_source(source_name)
    page_name = "index.html" if canon == "00_overview.md" else canon.replace(".md", ".html")
    site_dir = "site_en" if english else "site"
    fragment = anchor_id or _audio_anchor_slug(build_site.audio_group_for_path(wav_site_path, main_groups))
    return f"{build_site.PUBLISHED_PAGES_BASE}{site_dir}/{page_name}#{fragment}"


def _resolve_audio_link_anchors(html: str, source_path: Path, *, main_audio=None, main_groups=None) -> list[str | None]:
    """Mirror build_site.annotate_audio_containers() to assign exact per-link #audio-* anchors."""
    from html.parser import HTMLParser

    line_offsets = [0] + [m.end() for m in re.finditer(r"\n", html)]
    void_tags = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
    used_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))
    main_map = main_audio if main_audio is not None else build_site.main_audio_sources()
    groups_map = main_groups if main_groups is not None else build_site.main_audio_groups()

    class _AudioLinkScanner(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.depth = 0
            self.active_container = None
            self.active_depth = -1
            self.containers = []
            self.links = []  # list of (group_or_None, container_ref_or_None)

        def handle_starttag(self, tag, attrs):
            attr_map = dict(attrs)
            if self.active_container is None:
                is_list = tag in ("ul", "ol")
                is_table = tag == "table"
                is_top_p = tag == "p" and self.depth == 0
                if is_list or is_table or is_top_p:
                    line, col = self.getpos()
                    start = line_offsets[line - 1] + col
                    self.active_container = {
                        "kind": "p" if is_top_p else ("table" if is_table else "list"),
                        "start": start,
                        "end": start,
                        "groups": [],
                        "link_indices": [],
                    }
                    self.active_depth = self.depth
            if tag == "a" and "href" in attr_map:
                href = html_lib.unescape(attr_map["href"])
                parsed, target = build_site.local_link_target(href, source_path)
                wav_rel = None
                if (target is not None and not parsed.scheme and not parsed.query
                        and not parsed.fragment):
                    wav_rel = _site_playable_audio_relpath(target, main_map)
                group = build_site.audio_group_for_path(wav_rel, groups_map) if wav_rel else None
                link_idx = len(self.links)
                self.links.append((group, self.active_container))
                if group and self.active_container is not None:
                    self.active_container["groups"].append(group)
                    self.active_container["link_indices"].append(link_idx)
            if tag not in void_tags:
                self.depth += 1

        def handle_endtag(self, tag):
            if self.depth > 0:
                self.depth -= 1
            if self.active_container is not None and self.depth == self.active_depth:
                line, col = self.getpos()
                self.active_container["end"] = line_offsets[line - 1] + col + len(f"</{tag}>")
                self.containers.append(self.active_container)
                self.active_container = None
                self.active_depth = -1

    scanner = _AudioLinkScanner()
    scanner.feed(html)
    scanner.close()

    def _alloc_audio_id(group: str) -> str:
        base = _audio_anchor_slug(group)
        candidate = base
        suffix = 2
        while candidate in used_ids:
            candidate = f"{base}-{suffix}"
            suffix += 1
        used_ids.add(candidate)
        return candidate

    anchors: list[str | None] = [None] * len(scanner.links)
    last_p_end = -1
    last_p_group = None
    last_p_anchor = None

    for item in scanner.containers:
        if not item["groups"]:
            if item["kind"] == "p":
                last_p_end = -1
                last_p_group = None
                last_p_anchor = None
            continue
        group = item["groups"][0]
        if item["kind"] == "p":
            between = html[last_p_end:item["start"]] if last_p_end >= 0 else None
            contiguous = between is not None and not between.strip() and last_p_group == group
            if contiguous and last_p_anchor:
                aid = last_p_anchor
            else:
                aid = _alloc_audio_id(group)
            last_p_end = item["end"]
            last_p_group = group
            last_p_anchor = aid
        else:
            last_p_end = -1
            last_p_group = None
            last_p_anchor = None
            aid = _alloc_audio_id(group)
        for link_idx in item["link_indices"]:
            anchors[link_idx] = aid

    for idx, (group, _container) in enumerate(scanner.links):
        if group and anchors[idx] is None:
            anchors[idx] = _audio_anchor_slug(group)
    return anchors


def format_cross_volume_badge(target_vol: int, target_name: str, fragment: str = "", *,
                              english: bool = False, is_solution: bool = False) -> str:
    """Format a concise print cross-volume locator such as '见卷三 §16.1' or 'See Vol. 3 §16.1'."""
    spec = VOLUME_SPECS[target_vol]
    vol_label = spec["short_en"] if english else spec["short_zh"]
    prefix = "See " if english else "见"

    locator = ""
    frag = (fragment or "").strip()
    if frag:
        sec_m = re.fullmatch(r"sec-(\d+(?:-\d+)+)", frag, re.I)
        ex_m = re.fullmatch(r"(?:sol-)?(e\d{2}-\d{2})", frag, re.I)
        if sec_m:
            locator = "§" + sec_m.group(1).replace("-", ".")
        elif ex_m:
            locator = ex_m.group(1).upper()
    if not locator:
        if is_solution:
            ch_m = re.search(r"ch(\d{2})", target_name, re.I)
            if ch_m:
                num = int(ch_m.group(1))
                locator = f"Ch. {num} Solutions" if english else f"第 {num} 章习题全解"
            else:
                locator = "Solutions" if english else "习题全解"
        else:
            canon = canonical_source(target_name)
            label_map = CHAPTER_SHORT_LABEL_EN if english else CHAPTER_SHORT_LABEL_ZH
            locator = label_map.get(canon, "")
    return f"{prefix}{vol_label} {locator}".strip() if locator else f"{prefix}{vol_label}"


def route_cross_volume_links(
    html: str,
    source_path: Path,
    current_volume: int,
    *,
    english: bool = False,
    src_dir: Path | None = None,
    solutions_dir: Path | None = None,
    file_to_volume: dict[str, int] | None = None,
) -> str:
    """Replace links targeting another volume with non-dead print cross-volume badges."""
    source_path = Path(source_path)
    vol_map = file_to_volume if file_to_volume is not None else CHAPTER_VOLUME_MAP
    chapter_roots = {SRC.resolve(), (ROOT / "chapters_en").resolve()}
    if src_dir is not None:
        chapter_roots.add(Path(src_dir).resolve())
    sol_roots = {SOLUTIONS_DIR_ZH.resolve(), SOLUTIONS_DIR_EN.resolve()}
    if solutions_dir is not None:
        sol_roots.add(Path(solutions_dir).resolve())

    protected = []

    def _mask(match):
        token = f"\ue012XVOLPROT{len(protected)}\ue013"
        protected.append(match.group(0))
        return token

    masked = re.sub(
        r"<!--.*?-->|<(script|style|pre|code)\b[^>]*>.*?</\1>",
        _mask,
        html,
        flags=re.I | re.S,
    )

    def _is_under_solutions(target: Path) -> bool:
        for root in sol_roots:
            if target.is_relative_to(root):
                return True
        posix = target.as_posix()
        return "/solutions/exercises/" in posix or "/solutions_en/exercises/" in posix

    def _replace_link(match):
        attrs_str, inner_html = match.group(1), match.group(2)
        href_m = re.search(r'\bhref=(["\'])([^"\']*)\1', attrs_str, flags=re.I)
        if not href_m:
            return match.group(0)
        href = html_lib.unescape(href_m.group(2)).strip()
        if not href or href.startswith("#"):
            return match.group(0)
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href):
            return match.group(0)

        target_vol = None
        target_name = ""
        fragment = ""
        is_solution = False

        # 1. Check .html chapter links (e.g., 16_appendix-symbols-math.html#sec-16-1 or index.html)
        html_m = re.fullmatch(r'(?:\./)?([^"#/]+\.html)(?:#([^"]+))?', href)
        if html_m and html_m.group(1) in HTML_TO_CH:
            fname = html_m.group(1)
            fragment = html_m.group(2) or ""
            md_name = "00_overview.md" if fname == "index.html" else fname.replace(".html", ".md")
            canon_md = canonical_source(md_name)
            target_vol = vol_map.get(canon_md)
            target_name = canon_md
        else:
            parsed, target = build_site.local_link_target(href, source_path)
            if target is not None and not parsed.query:
                fragment = parsed.fragment or ""
                if target.parent in chapter_roots and target.suffix.lower() in (".md", ".html"):
                    md_name = "00_overview.md" if target.name == "index.html" else target.with_suffix(".md").name
                    canon_md = canonical_source(md_name)
                    target_vol = vol_map.get(canon_md)
                    target_name = canon_md
                elif _is_under_solutions(target) and target.suffix.lower() in (".md", ".html"):
                    target_vol = 3
                    target_name = target.name
                    is_solution = True
            elif not parsed.query:
                rel_ch = re.search(r"(?:^|/)chapters(?:_en)?/([^/#?]+\.(?:md|html))$", parsed.path, re.I)
                if rel_ch:
                    raw_name = rel_ch.group(1)
                    md_name = "00_overview.md" if raw_name == "index.html" else Path(raw_name).with_suffix(".md").name
                    canon_md = canonical_source(md_name)
                    target_vol = vol_map.get(canon_md)
                    target_name = canon_md
                    fragment = parsed.fragment or ""
                else:
                    rel_sol = re.search(r"(?:^|/)solutions(?:_en)?/exercises/([^/#?]+\.(?:md|html))$", parsed.path, re.I)
                    if rel_sol:
                        target_vol = 3
                        target_name = rel_sol.group(1)
                        fragment = parsed.fragment or ""
                        is_solution = True

        if target_vol is None or target_vol == current_volume:
            return match.group(0)

        badge = format_cross_volume_badge(
            target_vol, target_name, fragment, english=english, is_solution=is_solution
        )
        frag_attr = (
            f' data-target-fragment="{html_lib.escape(fragment, quote=True)}"'
            if fragment else ""
        )
        return (
            f'<span class="pdf-cross-vol-ref" data-target-volume="{target_vol}" '
            f'data-target-file="{html_lib.escape(target_name, quote=True)}"{frag_attr}>'
            f'{inner_html}<span class="pdf-cross-vol-badge"> [{html_lib.escape(badge)}]</span>'
            f'</span>'
        )

    masked = re.sub(r"<a\b([^>]*)>(.*?)</a>", _replace_link, masked, flags=re.I | re.S)
    for idx, original in enumerate(protected):
        masked = masked.replace(f"\ue012XVOLPROT{idx}\ue013", original)
    return masked


def rewrite_repository_links(html, source_path=None, *, allowed_chapters=None,
                             solution_id_map=None, src_dir=None):
    """把源码相对链接改为可移植的仓库链接，并将可播放音频改指在线交互站 #audio-* 锚点。"""
    source_path = Path(source_path or SRC / "00_overview.md")
    active_src = Path(src_dir or SRC)
    chapters = {
        (active_src / name).resolve(): chapter_number(name)
        for name, _ in CHAPTERS
        if allowed_chapters is None or name in allowed_chapters
    }
    sol_map = {Path(p).resolve(): cid for p, cid in (solution_id_map or {}).items()}
    main_audio = build_site.main_audio_sources()
    main_groups = build_site.main_audio_groups()
    link_anchors = _resolve_audio_link_anchors(
        html, source_path, main_audio=main_audio, main_groups=main_groups
    )
    link_cursor = [0]

    def transform(href):
        idx_pos = link_cursor[0]
        link_cursor[0] += 1
        parsed, target = build_site.local_link_target(href, source_path)
        if target is not None and target.parent == active_src.resolve():
            target = target.with_name(canonical_source(target.name))
        if (not parsed.scheme and not parsed.netloc and not parsed.path
                and not parsed.query and parsed.fragment):
            # A chapter-local link must receive the same chapter prefix as
            # its heading when many standalone pages become one document.
            target = Path(source_path).resolve()
        if target is None:
            return href
        if target in sol_map and not parsed.query:
            sol_cid = sol_map[target]
            fragment = parsed.fragment
            if not fragment or fragment == "sec-1":
                return f"#{sol_cid}"
            return f"#{sol_cid}-{fragment}"
        if target in chapters and not parsed.query:
            idx = chapters[target]
            fragment = parsed.fragment
            if not fragment or fragment == "sec-1":
                return f"#ch-{idx}"
            if idx == 0 and fragment == "course-cases":
                return "#ch-0-audio-assets"
            if re.fullmatch(r"sec-(?:\d+(?:-\d+)*|u-[0-9a-f]{10}(?:-\d+)?)", fragment):
                return f"#ch-{idx}-{fragment}"
            if is_exercise_anchor(fragment, target):
                canon = canonical_exercise(target.name, fragment)
                return f"#ch-{idx}-{canon}"
            if is_explicit_anchor(fragment, target):
                return f"#ch-{idx}-{fragment}"
            raise ValueError(f"合订本无法映射章节锚点：{target.name}#{fragment}")
        if not parsed.query and not parsed.fragment:
            wav_rel = _site_playable_audio_relpath(target, main_audio)
            if wav_rel is not None:
                anchor_id = link_anchors[idx_pos] if idx_pos < len(link_anchors) else None
                return published_audio_anchor_url(
                    wav_rel, source_path.name, english=False,
                    anchor_id=anchor_id, main_groups=main_groups,
                )
        lab = build_site.published_lab_url(parsed, target)
        return lab if lab is not None else build_site.repository_url(parsed, target)

    return build_site.rewrite_href_targets(html, transform)


def remove_page_info(html):
    """删除分篇页脚信息及其引用块，避免打印出空色条。"""
    html = re.sub(
        r"<blockquote>\s*<p>📄.*?</p>\s*</blockquote>",
        "", html, flags=re.S)
    return re.sub(r"<p>📄 本篇信息.*?</p>", "", html, flags=re.S)


def strip_terminal_rule(html):
    """Omit decorative chapter-end rules before the forced next-page break."""
    return re.sub(r"(?:\s*<hr\s*/?>\s*)+$", "", html, flags=re.I)


def append_book_end(html, end_text="全书完", *, allow_block_fallback=False):
    """Keep the final paragraph and end marker together, not on a marker-only page."""
    pattern = r'(<p>(?:(?!<p>).)*?</p>\s*(?:<hr\s*/?>\s*)?)$'
    result, count = re.subn(
        pattern,
        rf'<div class="book-ending">\1<div class="book-end">{end_text}</div></div>',
        html,
        flags=re.S,
    )
    if count != 1:
        if allow_block_fallback:
            return f'{html}<div class="book-ending"><div class="book-end">{end_text}</div></div>'
        raise ValueError("末章必须以正文段落收尾，才能保持结束标记与正文同页")
    return result


def resolve_build_date(explicit=None):
    """返回可复现的封面日期；显式参数优先，其次 SOURCE_DATE_EPOCH。"""
    if explicit:
        try:
            return datetime.date.fromisoformat(explicit).isoformat()
        except ValueError as exc:
            raise ValueError("--build-date 必须是 YYYY-MM-DD") from exc
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is not None:
        try:
            return datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc).date().isoformat()
        except (ValueError, OverflowError, OSError) as exc:
            raise ValueError("SOURCE_DATE_EPOCH 必须是有效的 Unix 秒数") from exc
    return datetime.date.today().isoformat()


def label_pdf_math_sources(page):
    """Bind each rendered HTML math occurrence to its exact authored TeX bytes.

    Code, attributes and escaped dollars use the shared parser boundaries. TOC
    repetitions have separate identities; the chapter source is never mutated.
    Temporary spans are removed before measuring the print layout.
    """
    from html import escape
    head, body = page.split('<body>', 1)
    protected, repo = shield_math(body)
    sources = []
    def restore(value, index):
        if index in repo.literal:
            return value
        identity = f'{len(sources) + 1:06d}'
        digest = hashlib.sha256(value.encode('utf-8')).hexdigest()
        sources.append({'id': identity, 'sha256': digest, 'tex': value})
        return (f'<span data-pdf-math-id="{identity}" data-pdf-math-sha="{digest}">'
                + value.replace('<', r'\lt ') + '</span>')
    body = repo.substitute(protected, restore)
    data = json.dumps(sources, ensure_ascii=False).replace('<', '\\u003c')
    return head + '<body><script type="application/json" id="pdf-math-sources">' + data + '</script>' + body


def pdf_math_sources(html):
    match = re.search(r'<script type="application/json" id="pdf-math-sources">(.*?)</script>', html, re.S)
    if match is None:
        raise SystemExit('合订HTML缺少公式源身份清单')
    sources = json.loads(match[1])
    if (not isinstance(sources, list) or
            [item.get('id') for item in sources] != [f'{i+1:06d}' for i in range(len(sources))]):
        raise SystemExit('合订HTML公式身份清单不连续或无效')
    for item in sources:
        if hashlib.sha256(item['tex'].encode('utf-8')).hexdigest() != item['sha256']:
            raise SystemExit('合订HTML公式源摘要不符')
    return sources


@lru_cache(maxsize=1)
def _pdf_round_trip_float_type():
    from decimal import Decimal
    from math import isfinite
    from pypdf.generic import FloatObject

    class RoundTripFloat(FloatObject):
        def myrepr(self):
            value = float(self)
            if not isfinite(value):
                raise ValueError('PDF operands must be finite')
            result = format(Decimal(repr(value)), 'f')
            result = result if '.' in result else result + '.0'
            # The paired pypdf reader accepts at most 47 characters here:
            # its next buffered read includes the separating delimiter.
            if len(result) > 47:
                raise ValueError('PDF decimal exceeds the paired reader numeric-token limit')
            return result
    return RoundTripFloat


def pdf_content_bytes_losslessly(operations, pdf):
    """Serialize parsed operators without reducing floating-point precision.

    pypdf's default FloatObject formatting can shorten unrelated coordinates.
    Local numeric wrappers retain round-trip float values without changing the
    library's global precision or resolving indirect references. Wrapped floats
    use ordinary decimal notation within the paired reader's token limit;
    values needing more than 47 characters are rejected before publication.
    """
    from pypdf.generic import ArrayObject, ContentStream, DictionaryObject, FloatObject
    RoundTripFloat = _pdf_round_trip_float_type()

    def preserve(value):
        if isinstance(value, FloatObject):
            return RoundTripFloat(float(value))
        if isinstance(value, ArrayObject):
            return ArrayObject([preserve(item) for item in value])
        if isinstance(value, DictionaryObject):
            return DictionaryObject({key: preserve(item) for key, item in value.items()})
        if isinstance(value, list):
            return [preserve(item) for item in value]
        if isinstance(value, dict):
            return {key: preserve(item) for key, item in value.items()}
        return value

    stream = ContentStream(None, pdf)
    stream.operations = [(preserve(operands), operator) for operands, operator in operations]
    return stream.get_data()


def preserve_pdf_float_values(writer):
    """Preserve writer-owned dictionary/array floats without copying references.

    Page boxes, Form matrices and resource dictionaries are serialized outside
    content streams. Their numeric values need the same precision policy.
    Stream payloads and indirect references are left intact.
    """
    from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, IndirectObject
    RoundTripFloat = _pdf_round_trip_float_type()
    visited, replacements = set(), {}

    def preserve(value):
        if isinstance(value, FloatObject):
            identity = id(value)
            if identity not in replacements:
                replacement = RoundTripFloat(float(value))
                reference = getattr(value, 'indirect_reference', None)
                if reference is not None:
                    replacement.indirect_reference = reference
                replacements[identity] = replacement
            return replacements[identity]
        if isinstance(value, IndirectObject):
            if value.pdf is not writer:
                raise ValueError('PDF references must be cloned into the writer before serialization')
            return value
        if isinstance(value, (ArrayObject, DictionaryObject)):
            identity = id(value)
            if identity in visited:
                return value
            visited.add(identity)
            if isinstance(value, DictionaryObject):
                for key, child in list(value.items()):
                    replacement = preserve(child)
                    if replacement is not child:
                        value[key] = replacement
            else:
                for index, child in enumerate(value):
                    replacement = preserve(child)
                    if replacement is not child:
                        value[index] = replacement
        return value

    for index, value in enumerate(writer._objects):
        writer._objects[index] = preserve(value)
    if getattr(writer, '_ID', None) is not None:
        preserve(writer._ID)


def verified_layout_space_font(font):
    """Prove CID 0003 is a Unicode space with no embedded TrueType outline.

    Only the fixed Chrome Identity-H / CIDFontType2 / bfchar form is handled.
    A font name, an apparently blank screenshot or a Unicode label alone does
    not prove that text has no ink. Unsupported font contracts remain content.
    """
    from io import BytesIO
    from math import isfinite
    from fontTools.ttLib import TTFont, TTLibError
    try:
        font = font.get_object()
        if font.get('/Subtype') != '/Type0' or font.get('/Encoding') != '/Identity-H':
            return False
        descendants = font['/DescendantFonts']
        if len(descendants) != 1:
            return False
        descendant = descendants[0].get_object()
        if (descendant.get('/Subtype') != '/CIDFontType2'
                or descendant.get('/CIDToGIDMap') != '/Identity'):
            return False
        # PDF /W and /DW determine text advance, independently of TrueType hmtx.
        # Handle both standard /W forms and reject ambiguous overlapping ranges.
        default_width = descendant.get('/DW', 1000)
        if (isinstance(default_width, bool) or not isinstance(default_width, (int, float))
                or not isfinite(default_width)):
            return False
        space_width = default_width
        widths = descendant.get('/W', [])
        if not isinstance(widths, list):
            return False
        position, intervals = 0, []
        while position < len(widths):
            first = widths[position]
            if (isinstance(first, bool) or not isinstance(first, int)
                    or not 0 <= first <= 65535 or position + 1 >= len(widths)):
                return False
            next_value = widths[position + 1]
            if isinstance(next_value, list):
                if not next_value:
                    return False
                last = first + len(next_value) - 1
                values = next_value
                position += 2
                if first <= 3 <= last:
                    space_width = values[3 - first]
            else:
                last = next_value
                if (isinstance(last, bool) or not isinstance(last, int)
                        or position + 2 >= len(widths)):
                    return False
                values = [widths[position + 2]]
                position += 3
                if first <= 3 <= last:
                    space_width = values[0]
            if not first <= last <= 65535:
                return False
            if any(not (last < lower or first > upper) for lower, upper in intervals):
                return False
            intervals.append((first, last))
            if any(isinstance(value, bool) or not isinstance(value, (int, float))
                   or not isfinite(value) for value in values):
                return False
        if space_width <= 0:
            return False
        cmap = font['/ToUnicode'].get_data()
        # Chrome also emits ranges for other glyphs in the same font, or folds
        # CID 0003..0005 into <0003> <0005> <0020> when '!' and '"' appear.
        # Validate three-hex non-overlapping ranges and require CID 0003 to map
        # uniquely to U+0020 across both beginbfchar and beginbfrange.
        ranges = re.findall(rb'(\d+)\s+beginbfrange(.*?)endbfrange', cmap, re.S)
        if cmap.count(b'beginbfrange') != len(ranges):
            return False
        parsed_ranges = []
        range_mappings = []
        for count, block in ranges:
            rows = [line.strip() for line in block.splitlines() if line.strip()]
            if len(rows) != int(count):
                return False
            for row in rows:
                bounds = re.fullmatch(
                    rb'<([0-9a-fA-F]{4})>\s*<([0-9a-fA-F]{4})>\s*<([0-9a-fA-F]{4})>', row)
                if bounds is None:
                    return False
                lower, upper, start = (int(value, 16) for value in bounds.groups())
                if lower > upper or start + (upper - lower) > 0xFFFF:
                    return False
                if any(not (upper < prev_lo or lower > prev_hi)
                       for prev_lo, prev_hi in parsed_ranges):
                    return False
                parsed_ranges.append((lower, upper))
                if lower <= 3 <= upper:
                    range_mappings.append(f'{start + (3 - lower):04X}'.encode('ascii'))
        char_mappings = [value.upper()
                         for block in re.findall(rb'\d+\s+beginbfchar(.*?)endbfchar', cmap, re.S)
                         for key, value in re.findall(rb'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>', block)
                         if int(key, 16) == 3]
        if char_mappings + range_mappings != [b'0020']:
            return False
        data = descendant['/FontDescriptor']['/FontFile2'].get_data()
        with TTFont(BytesIO(data)) as embedded:
            glyph = embedded.getGlyphOrder()[3]
            return ('glyf' in embedded and embedded['glyf'][glyph].numberOfContours == 0
                    and embedded['hmtx'][glyph][0] > 0)
    except (KeyError, IndexError, ValueError, TypeError, OSError, TTLibError):
        return False


IMAGING_HAND_HEADING_IDS = {"ch-14-sec-u-3179856767", "ch-14-sec-u-44b11c0f5f"}
IMAGING_HAND_TITLES = ("两个格点的完整手算", "贯穿全章的双麦两格锚点手算")


def keep_imaging_hand_example(page):
    """Keep the actual two-grid inputs, calculation and conclusion together.

    Only the registered headings (v1 and the current chapter-12 title) are
    grouped; escaped code, comments and look-alike ids are never touched.
    A page without the figure is returned unchanged (other volumes).
    """
    from html.parser import HTMLParser
    if ("fig62_imaging_psf.png" not in page
            and not any(identity in page for identity in IMAGING_HAND_HEADING_IDS)):
        return page
    positions, ignored = [], []
    lines = page.splitlines(keepends=True)
    offsets, total = [], 0
    for line in lines:
        offsets.append(total)
        total += len(line)

    class Headers(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag in ('script', 'style', 'pre', 'code'):
                ignored.append(tag)
            if (not ignored and tag == 'h3'
                    and dict(attrs).get('id') in IMAGING_HAND_HEADING_IDS):
                line, column = self.getpos()
                positions.append(offsets[line - 1] + column)

        def handle_endtag(self, tag):
            if ignored and tag == ignored[-1]:
                ignored.pop()

    Headers().feed(page)
    if len(positions) != 1:
        raise ValueError('成像手算标题缺失或重复，须重新核定有限分页组')
    titles = '|'.join(re.escape(title) for title in IMAGING_HAND_TITLES)
    pattern = (r'(<h3 id="(?:' + '|'.join(sorted(IMAGING_HAND_HEADING_IDS)) + r')">(?:' + titles
               + r')</h3>.*?)'
               r'(?=<p><img\b[^>]*src="\.\./figures/fig62_imaging_psf\.png")')
    start = positions[0]
    match = re.match(pattern, page[start:], re.S)
    if match is None or any(match.group(1).count(r'\tag{' + number + '}') != 1
                            for number in ('12-10', '12-11')):
        raise ValueError('成像手算的源结构变化，须重新核定有限分页组')
    return (page[:start] + '<div class="pdf-imaging-hand-example">' + match.group(1)
            + '</div>\n' + page[start + match.end():])


def pdf_formula_paint_locations(node, *, in_table_header=False):
    """Read Chrome's single paint or its repeated header paint references."""
    parent_page, content = node.get('/Pg'), node.get('/K')

    def location(page, mcid):
        resolved = page.get_object() if hasattr(page, 'get_object') else page
        reference = getattr(resolved, 'indirect_reference', None)
        if reference is None or isinstance(mcid, bool) or not isinstance(mcid, int) or mcid < 0:
            raise ValueError('PDF公式缺少有效的页面或MCID')
        return reference.idnum, int(mcid)

    if not isinstance(content, list):
        return [location(parent_page, content)]
    if not in_table_header or len(content) < 2:
        raise ValueError('仅跨页表头公式允许多个绘制位置')
    locations = [location(parent_page, content[0])]
    for child in content[1:]:
        record = child.get_object() if hasattr(child, 'get_object') else child
        if (not isinstance(record, dict) or set(record) != {'/Type', '/Pg', '/MCID'}
                or record['/Type'] != '/MCR'):
            raise ValueError('跨页表头公式含非标准绘制引用')
        locations.append(location(record['/Pg'], record['/MCID']))
    if len({page for page, _ in locations}) != len(locations):
        raise ValueError('跨页表头公式在同一页面重复绘制')
    return locations


def tag_pdf_formulas(writer, sources):
    """Retag only source-labelled SVG paint, preserving its MCID and ParentTree.

    Every authored occurrence has one tagged Figure connected to actual paint.
    Repeated table headers may paint the same formula once per page.
    """
    from pypdf.generic import (ContentStream, DecodedStreamObject, DictionaryObject,
                              NameObject, TextStringObject)
    expected = {item['id']: item for item in sources}
    found = {}
    by_page = {}
    def visit(value, in_table_header=False):
        node = value.get_object() if hasattr(value, 'get_object') else value
        if isinstance(node, list):
            for child in node:
                visit(child, in_table_header)
            return
        if not isinstance(node, dict): return
        in_table_header = in_table_header or node.get('/S') == '/TH'
        alt = str(node.get('/Alt', ''))
        if alt.startswith('MASP-MATH:'):
            match = re.fullmatch(r'MASP-MATH:(\d{6}):([0-9a-f]{64}):(.+)', alt, re.S)
            if match is None or node.get('/S') != '/Figure':
                raise SystemExit('PDF公式源标记无效或角色不符')
            identity, digest, speech = match.groups()
            if re.search(r'[\u3400-\u9fff]', speech):
                raise SystemExit(f'PDF formula {identity}: mixed-language English ActualText')
            if (identity not in expected or identity in found or
                    digest != expected[identity]['sha256'] or not speech.strip()):
                raise SystemExit(f'PDF公式缺失、重复或源摘要不符：{identity}')
            try:
                locations = pdf_formula_paint_locations(node, in_table_header=in_table_header)
            except ValueError as exc:
                raise SystemExit(f'PDF公式绘制引用无效：{identity}，{exc}') from exc
            for page_id, mcid in locations:
                slots = by_page.setdefault(page_id, {})
                if mcid in slots:
                    raise SystemExit('同一PDF页面公式MCID重复')
                slots[mcid] = (identity, speech)
            found[identity] = node
        if '/K' in node:
            visit(node['/K'], in_table_header)
    tree = writer.root_object.get('/StructTreeRoot')
    if tree is None: raise SystemExit('PDF公式缺少结构树')
    visit(tree)
    if set(found) != set(expected):
        missing = sorted(set(expected) - set(found))
        raise SystemExit(f'PDF公式语义未完整就绪：{len(found)}/{len(expected)}；缺少{missing[:8]}')
    page_ids = {page.indirect_reference.idnum for page in writer.pages}
    if set(by_page) - page_ids:
        raise SystemExit('PDF公式指向本书之外的页面')
    def parent_entry(number_tree, key):
        node = number_tree.get_object()
        numbers = node.get('/Nums', [])
        for i in range(0, len(numbers), 2):
            if int(numbers[i]) == key: return numbers[i+1].get_object()
        for child in node.get('/Kids', []):
            result = parent_entry(child, key)
            if result is not None: return result
        return None
    font_proofs, layout_spaces = {}, 0
    for page in writer.pages:
        slots = by_page.get(page.indirect_reference.idnum, {})
        if slots and '/StructParents' not in page:
            raise SystemExit('PDF公式页面缺少真实父树索引')
        parents = (parent_entry(tree.get_object()['/ParentTree'], int(page['/StructParents']))
                   if slots else None)
        for mcid, (identity, _) in slots.items():
            if (not isinstance(parents, list) or mcid < 0 or mcid >= len(parents)
                    or parents[mcid].get_object().indirect_reference != found[identity].indirect_reference):
                raise SystemExit('PDF公式MCID与真实父树不一致')
        content = ContentStream(page.get_contents(), writer)
        stack, entries, paints = [], {}, {}
        font, font_stack, corrected, page_spaces = None, [], [], 0
        for operands, operation in content.operations:
            if operation == b'q': font_stack.append(font)
            elif operation == b'Q':
                if not font_stack: raise SystemExit('PDF图形状态栈不平衡')
                font = font_stack.pop()
            elif operation == b'Tf': font = operands[0]
            elif operation == b'gs':
                # An ExtGState may replace /Font without a Tf operation.
                # Unknown effective fonts remain semantic content.
                font = None
            if operation == b'BDC':
                props = operands[-1]
                mcid = props.get('/MCID') if isinstance(props, dict) else None
                stack.append(mcid)
                if mcid in slots:
                    entries[mcid] = entries.get(mcid, 0) + 1
                    operands[0] = NameObject('/Formula')
                    props[NameObject('/ActualText')] = TextStringObject(slots[mcid][1])
            elif operation == b'BMC': stack.append(None)
            elif operation == b'EMC':
                if not stack: raise SystemExit('PDF公式内容流标记栈不平衡')
                stack.pop()
            elif operation in (b'f', b'f*', b'S', b's', b'B', b'B*', b'b', b'b*', b'Do', b'Tj', b'TJ'):
                for mcid in stack:
                    if mcid in slots: paints[mcid] = paints.get(mcid, 0) + 1
            # These are layout separators left outside any semantic mark by
            # Chrome. Preserve the original Tj and its advance. Never classify
            # visible letters, paths, images or unknown fonts as decoration.
            if (operation == b'Tj' and not stack and len(operands) == 1
                    and getattr(operands[0], '_original_bytes', None) == b'\x00\x03'):
                resource = page.get('/Resources', {}).get('/Font', {}).get(font)
                if resource is not None:
                    resolved = resource.get_object()
                    reference = getattr(resolved, 'indirect_reference', None)
                    key = ('indirect', reference.idnum) if reference else ('direct', id(resolved))
                    if key not in font_proofs:
                        font_proofs[key] = verified_layout_space_font(resource)
                    if font_proofs[key]:
                        corrected.extend([
                            ([NameObject('/Artifact'), DictionaryObject({NameObject('/Type'): NameObject('/Layout')})], b'BDC'),
                            (operands, operation), ([], b'EMC')])
                        page_spaces += 1
                        continue
            corrected.append((operands, operation))
        if stack or any(entries.get(mcid) != 1 or not paints.get(mcid) for mcid in slots):
            raise SystemExit('PDF公式结构没有唯一真实可见绘制内容')
        if font_stack: raise SystemExit('PDF图形状态栈未闭合')
        if not slots and not page_spaces:
            continue
        content.operations = corrected
        layout_spaces += page_spaces
        # Keep serialized bytes, not millions of decoded path operands, in
        # the full-book writer. The only edited operations are the same MCID's
        # BDC role/ActualText; no geometry or paint operation is rewritten.
        serialized = DecodedStreamObject()
        serialized.set_data(pdf_content_bytes_losslessly(content.operations, writer))
        page[NameObject('/Contents')] = writer._add_object(serialized.flate_encode(9))
        for mcid, (identity, speech) in slots.items():
            node = found[identity]
            node[NameObject('/T')] = TextStringObject('pdf-math-' + identity)
            node[NameObject('/S')] = NameObject('/Formula')
            node[NameObject('/Alt')] = TextStringObject(speech)
            node[NameObject('/ActualText')] = TextStringObject(speech)
            node[NameObject('/Lang')] = TextStringObject('en')
    writer.compress_identical_objects(remove_duplicates=False, remove_unreferenced=True)
    print(f'公式语义：{len(found)}/{len(expected)} 个源身份、真实SVG绘制与英文结构说明')
    print(f'已核无轮廓排版空格：{layout_spaces}（仅原Tj加Layout标记，保留位移）')
    return len(found)


def render_toc_html(outline, *, title="目录", max_depth=3):
    """Render visible print TOC HTML; volumes enforce max_depth=2 while keeping 3-level bookmarks."""
    depth_attr = f' data-toc-depth="{max_depth}"' if max_depth != 3 else ""
    toc = [f'<section class="toc-page"{depth_attr}><h1>{title}</h1><ul class="toc">']
    for label, cid, secs in outline:
        toc.append(f'<li><a href="#{cid}">{label}</a>')
        if secs and max_depth >= 2:
            toc.append('<ul class="sec">')
            for sec_title, sid, subsecs in secs:
                toc.append(f'<li><a href="#{sid}">{toc_label(sec_title)}</a>')
                if subsecs and max_depth >= 3:
                    toc.append('<ul class="subsec">')
                    toc.extend(
                        f'<li><a href="#{subid}">{toc_label(subtitle)}</a></li>'
                        for subtitle, subid in subsecs
                    )
                    toc.append("</ul>")
                toc.append("</li>")
            toc.append("</ul>")
        toc.append("</li>")
    toc.append("</ul></section>")
    return "\n".join(toc)


def verify_internal_anchors(page: str, *, allowed_aliases: set[str] | None = None) -> None:
    """Fail fast if any internal #anchor link in PDF HTML has no matching target id."""
    stripped = re.sub(
        r"<!--.*?-->|<(script|style|pre|code)\b[^>]*>.*?</\1>",
        "",
        page,
        flags=re.I | re.S,
    )
    declared = set(re.findall(r'\bid=(["\'])([^"\']+)\1', stripped))
    declared_ids = {val for _q, val in declared}
    if allowed_aliases:
        declared_ids |= set(allowed_aliases)
    missing = []
    for _q, target in re.findall(r'<a\b[^>]*\bhref=(["\'])#([^"\']+)\1', stripped, flags=re.I):
        if target not in declared_ids and target not in missing:
            missing.append(target)
    if missing:
        sample = ", ".join(missing[:10])
        raise ValueError(f"PDF HTML 存在 {len(missing)} 个失效内部锚点链接：{sample}")


def _extract_markdown_title(md_text: str, fallback: str) -> str:
    """Extract the first H1 or H2 heading text from a Markdown file."""
    for line in md_text.splitlines():
        m = re.match(r"^\s*#{1,2}\s+(.+?)\s*$", line)
        if m:
            raw = re.sub(r"[`*_]", "", m.group(1)).strip()
            raw = re.sub(r"\s+#+\s*$", "", raw).strip()
            if raw:
                return raw
    return fallback


def _solution_cid(path: Path) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-") or "sheet"
    return f"sol-{slug}"


def resolve_volume_entries(
    volume_num: int,
    *,
    english: bool = False,
    src_dir: Path | None = None,
    solutions_dir: Path | None = None,
    chapter_labels: dict[str, str] | None = None,
) -> list[dict]:
    """Resolve ordered chapter and solution entries for Volume 1, 2, or 3."""
    if volume_num not in VOLUME_SPECS:
        raise ValueError(f"不支持的卷号：{volume_num}（仅支持 1/2/3）")
    spec = VOLUME_SPECS[volume_num]
    active_src = Path(src_dir) if src_dir is not None else (ROOT / "chapters_en" if english else SRC)
    active_sol = Path(solutions_dir) if solutions_dir is not None else (
        SOLUTIONS_DIR_EN if english else SOLUTIONS_DIR_ZH
    )
    if chapter_labels is None:
        chapter_labels = dict(CHAPTERS)

    entries: list[dict] = []
    if spec["include_solutions"] and active_sol.is_dir():
        sol_files = sorted(
            (p for p in active_sol.glob("*.md") if p.is_file() and p.name.lower() != "readme.md"),
            key=lambda p: p.name.lower(),
        )
        used_cids: set[str] = set()
        for sol_path in sol_files:
            cid = _solution_cid(sol_path)
            if cid in used_cids:
                suffix = 2
                while f"{cid}-{suffix}" in used_cids:
                    suffix += 1
                cid = f"{cid}-{suffix}"
            used_cids.add(cid)
            fallback_label = sol_path.stem.replace("_", " ").replace("-", " ").title()
            label = _extract_markdown_title(sol_path.read_text(encoding="utf-8"), fallback_label)
            entries.append({
                "kind": "solution",
                "path": sol_path,
                "name": sol_path.name,
                "label": label,
                "cid": cid,
                "source_root": active_sol,
            })

    optional = spec["optional_chapters"]
    for fname in spec["chapters"]:
        ch_path = active_src / fname
        if not ch_path.is_file():
            if fname in optional:
                continue
            raise FileNotFoundError(f"卷 {volume_num} 缺少必需章节源：{ch_path}")
        entries.append({
            "kind": "chapter",
            "path": ch_path,
            "name": fname,
            "label": chapter_labels.get(fname, fname),
            "cid": f"ch-{chapter_number(fname)}",
            "source_root": active_src,
        })
    return entries


def source_digest_volume(volume_num: int, *, src_dir: Path | None = None,
                         solutions_dir: Path | None = None) -> str:
    """Stable 12-hex source digest for a Chinese hardcover volume build."""
    digest = hashlib.sha256()
    digest.update(f"zh-vol-{volume_num}\0".encode("utf-8"))
    digest.update(source_digest().encode("ascii"))
    digest.update(b"\0")
    entries = resolve_volume_entries(
        volume_num, english=False, src_dir=src_dir, solutions_dir=solutions_dir
    )
    for entry in entries:
        digest.update(entry["kind"].encode("ascii"))
        digest.update(b"\0")
        digest.update(entry["name"].encode("utf-8"))
        digest.update(b"\0")
        digest.update(entry["path"].read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


def check_volume_figures(volume_num: int, *, src_dir: Path | None = None,
                         solutions_dir: Path | None = None) -> set[str]:
    """Verify every figure referenced in a volume exists and is non-empty."""
    entries = resolve_volume_entries(
        volume_num, english=False, src_dir=src_dir, solutions_dir=solutions_dir
    )
    missing = []
    refs: set[str] = set()
    for entry in entries:
        md = entry["path"].read_text(encoding="utf-8")
        for m in re.finditer(r"(?:\.\./)+figures/([^\")\s]+)", md):
            refs.add(m.group(1))
            path = ROOT / "figures" / m.group(1)
            if not path.exists() or path.stat().st_size == 0:
                missing.append(f"{entry['name']}: {m.group(1)}")
    if missing:
        raise SystemExit(f"卷 {volume_num} 缺图，中止：\n" + "\n".join(missing))
    print(f"卷 {volume_num} 图片检查通过（{len(entries)} 篇、{len(refs)} 张唯一图片）")
    return refs


def promote_pdf_named_anchors(html: str, prefix: str) -> str:
    """Promote `<a name="sec-..."></a>` to prefixed HTML5 `id` when not already taken."""
    used_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))

    def _repl(match: re.Match[str]) -> str:
        raw_name = match.group(2)
        target_id = f"{prefix}{raw_name}"
        if target_id in used_ids:
            return match.group(0)
        used_ids.add(target_id)
        return f'<a id="{target_id}" name="{raw_name}"></a>'

    return re.sub(r'<a\s+name=(["\'])([a-z0-9][a-z0-9_-]*)\1\s*>\s*</a>', _repl, html)


def build_volume_html(
    volume_num: int,
    build_date=None,
    *,
    src_dir: Path | None = None,
    solutions_dir: Path | None = None,
):
    """Build a single hardcover volume HTML with 2-level visible TOC and full 3-level bookmarks."""
    check_mathjax_assets()
    import markdown

    spec = VOLUME_SPECS[volume_num]
    active_src = Path(src_dir) if src_dir is not None else SRC
    active_sol = Path(solutions_dir) if solutions_dir is not None else SOLUTIONS_DIR_ZH
    entries = resolve_volume_entries(
        volume_num, english=False, src_dir=active_src, solutions_dir=active_sol
    )
    allowed_chapters = {e["name"] for e in entries if e["kind"] == "chapter"}
    solution_id_map = {e["path"].resolve(): e["cid"] for e in entries if e["kind"] == "solution"}

    body_parts = []
    outline = []
    n_imgs = 0
    for position, entry in enumerate(entries):
        fname = entry["name"]
        label = entry["label"]
        cid = entry["cid"]
        is_solution = entry["kind"] == "solution"
        prefix = f"{cid}-"

        md, repo = shield_math(ensure_details_markdown(entry["path"].read_text(encoding="utf-8")))
        html = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
        html = unshield_math(html, repo)
        html = unwrap_details_for_pdf(html, lang="zh", expand_heavy_classes=is_solution)
        validate_url_schemes(html)

        source_heading = [0]
        used_heading_ids = {}

        def tag_source_heading(m):
            source_heading[0] += 1
            base = heading_anchor(m.group(2), source_heading[0])
            used_heading_ids[base] = used_heading_ids.get(base, 0) + 1
            primary = (base if used_heading_ids[base] == 1 else
                       f"{base}-{used_heading_ids[base]}")
            legacy = f"sec-{source_heading[0]}"
            alias = ""
            if not is_solution:
                if primary != legacy and not has_historical_sequential_aliases(fname):
                    alias += f'<span id="{prefix}{legacy}" class="anchor-alias"></span>'
                alias += "".join(
                    f'<span id="{prefix}{old}" class="anchor-alias"></span>'
                    for old in historical_aliases(fname, primary)
                    if old != primary
                )
            elif primary != legacy:
                alias += f'<span id="{prefix}{legacy}" class="anchor-alias"></span>'
            return f'{alias}<{m.group(1)} id="{prefix}{primary}">{m.group(2)}</{m.group(1)}>'

        html = re.sub(
            r'(<a\s+id=[\"\'])([a-z0-9][a-z0-9_-]*)([\"\']\s*>)',
            lambda m: f'{m.group(1)}{prefix}{m.group(2)}{m.group(3)}',
            html,
        )
        if not is_solution:
            html = inject_exercise_aliases(html, fname, prefix=prefix)
        html = re.sub(r"<(h[1-4])>(.*?)</\1>", tag_source_heading, html, flags=re.S)
        html = promote_pdf_named_anchors(html, prefix)
        html = route_cross_volume_links(
            html,
            entry["path"],
            volume_num,
            english=False,
            src_dir=active_src,
            solutions_dir=active_sol,
        )
        html = rewrite_repository_links(
            html,
            entry["path"],
            allowed_chapters=allowed_chapters,
            solution_id_map=solution_id_map,
            src_dir=active_src,
        )
        html = rewrite_book_links(html, allowed_chapters=allowed_chapters)
        if is_solution:
            html = re.sub(r'src="(?:\.\./){2,}figures/', 'src="../figures/', html)
        html = re.sub(
            r"^\s*(?:<blockquote>.*?</blockquote>\s*)+(?:<hr\s*/?>\s*)?",
            "", html, flags=re.S,
        )
        html = remove_page_info(html)
        html = strip_terminal_rule(html)
        html = re.sub(
            r'<h[12][^>]*\bid="([^"]+)"[^>]*>.*?</h[12]>',
            r'<span id="\1" class="anchor-alias"></span>',
            html, count=1, flags=re.S,
        )
        if not is_solution and fname != "00_overview.md":
            html = re.sub(
                r"<h([34])([^>]*)>(.*?)</h\1>",
                lambda m: (f"<h{int(m.group(1)) - 1}{m.group(2)}>{m.group(3)}"
                           f"</h{int(m.group(1)) - 1}>"),
                html, flags=re.S,
            )

        secs = []
        include_third_level = is_solution or (fname in PDF_THIRD_LEVEL_FILES)

        def tag_outline_heading(m):
            level, attrs, inner = int(m.group(1)), m.group(2), m.group(3)
            match = re.search(r'\bid="([^"]+)"', attrs)
            if level == 2:
                fallback = f"{cid}-s{len(secs)}"
            else:
                parent_index = max(0, len(secs) - 1)
                child_index = len(secs[-1][2]) if secs else 0
                fallback = f"{cid}-s{parent_index}-{child_index}"
            section_id = match.group(1) if match else fallback
            if level == 2:
                secs.append((plain_text(inner), section_id, []))
            elif include_third_level and secs:
                secs[-1][2].append((plain_text(inner), section_id))
            if match:
                return f"<h{level}{attrs}>{inner}</h{level}>"
            return f'<h{level} id="{section_id}"{attrs}>{inner}</h{level}>'

        html = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", tag_outline_heading, html, flags=re.S)
        n_imgs += len(re.findall(r"<img ", html))
        if position == len(entries) - 1:
            html = append_book_end(html, end_text=spec["end_marker_zh"], allow_block_fallback=True)
        body_parts.append(f'<div class="chap" id="{cid}"><h1>{label}</h1>{html}</div>')
        outline.append((label, cid, secs))

    # Visible print TOC strictly capped at 2 levels (chapter + section) in volumes mode.
    toc_html = render_toc_html(outline, title="目录", max_depth=2)
    date_s = resolve_build_date(build_date)
    input_digest = source_digest_volume(volume_num, src_dir=active_src, solutions_dir=active_sol)
    cover_art = inline_cover_svg(COVER_SVG_ZH)

    if volume_num == 1:
        has_ch00 = "00_math-foundations.md" in allowed_chapters
        scope_text = "导读、入门前哨与第 0～9 章" if has_ch00 else "导读、入门前哨与第 1～9 章"
    elif volume_num == 2:
        scope_text = "第 10～15 章（实时工程、选型与四篇扩展专题）"
    else:
        n_sol = sum(1 for e in entries if e["kind"] == "solution")
        scope_text = (
            f"{n_sol} 篇独立习题全解与附录速查手册" if n_sol
            else "符号术语、学习路径、排错与公式速查手册"
        )

    n_secs = sum(len(s) for _, _, s in outline)
    n_subsecs = sum(len(subsecs) for _, _, secs in outline for _t, _sid, subsecs in secs)
    unique_imgs = len(set(re.findall(r'<img [^>]*src="([^"]+)"', "\n".join(body_parts))))

    cover = (
        '<div class="cover">'
        '<article class="cover-banner">'
        f'<p class="cover-kicker">OPEN TECHNICAL MONOGRAPH · 三卷精装版 · {spec["short_zh"]}（共三卷）</p>'
        f'<h1>麦克风阵列信号处理教程 · {spec["short_zh"]}</h1>'
        f'<p class="sub">{spec["subtitle_zh"]}（{scope_text}）</p>'
        '</article>'
        + cover_art
        + '<table class="cover-stats-table">'
        '<thead><tr>'
        f'<th scope="col">{len(entries)} 篇收编文档</th>'
        f'<th scope="col">{n_secs} 个二级章节</th>'
        f'<th scope="col">{unique_imgs} 张溯源插图</th>'
        '<th scope="col">二级纸面目录</th>'
        '</tr></thead>'
        '<tbody><tr>'
        f'<td>{scope_text}</td>'
        f'<td>PDF 侧栏保留完整 {n_subsecs} 条三级书签</td>'
        '<td>跨卷引用自动标注卷次与节号</td>'
        '<td>重型折叠块按纸面索引条精简分流</td>'
        '</tr></tbody></table>'
        f'<article class="meta"><p style="margin:0">构建日期 {date_s} · 源文件 sha256 {input_digest}<br/>'
        f'{spec["title_zh"]} · A4 便携精装分册（单卷体积上限 &lt; 25 MiB）</p></article>'
        '</div>'
    )

    real_ids = re.findall(r'<(?:h[1-4]|div|a)\b[^>]*\bid="([^"]+)"', "\n".join(body_parts))
    references = (
        '<div class="pdf-anchor-references" aria-hidden="true">'
        + "".join(f'<a href="#{identity}">.</a>' for identity in real_ids)
        + "</div>"
    )
    page = (
        f'<!DOCTYPE html><html lang="zh-CN" data-tutorial-print-layout="a4" '
        f'data-tutorial-volume="{volume_num}"><head><meta charset="utf-8">'
        f'<meta name="tutorial-build-date" content="{date_s}">'
        f'<meta name="tutorial-source-digest" content="{input_digest}">'
        f'<meta name="tutorial-volume" content="vol{volume_num}">'
        f"<title>{spec['title_zh']}</title><style>{CSS}</style>"
        "<script>\n" + build_site.INLINE_LAYOUT_PATH.read_text(encoding="utf-8") +
        "\n</script><script>" + PDF_MATH_SCRIPT.read_text(encoding="utf-8") + "</script>"
        '<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>'
        "</head><body>" + references + cover + toc_html + "\n".join(body_parts)
        + "</body></html>"
    )
    if "12_acoustic-imaging.md" in allowed_chapters:
        page = keep_imaging_hand_example(page)
    page = label_pdf_math_sources(page)
    assert_no_details_in_pdf_html(page)
    verify_internal_anchors(page)
    print(
        f"卷 {volume_num} 合订：{len(entries)} 篇 / {n_secs} 节 / {n_subsecs} 子节 / "
        f"{unique_imgs} 张唯一图片（{n_imgs} 次引用）"
    )
    return page, outline


def build_html(build_date=None):
    check_mathjax_assets()
    """按阅读顺序合并所有教程源为单页 HTML。返回 (page, outline)，outline 为
    [(章label, 章id, [(节title, 节id, [(子节title, 子节id), ...]), ...]), ...]，
    供印刷目录和书签定位用。"""
    import markdown
    body_parts = []
    outline = []  # 章级
    n_imgs = 0
    identities = [chapter_number(fname) for fname, _label in CHAPTERS]
    if len(identities) != len(set(identities)):
        raise ValueError("chapter source identities must be unique")
    for position, (fname, label) in enumerate(CHAPTERS):
        i = chapter_number(fname)
        md, repo = shield_math(ensure_details_markdown((SRC / fname).read_text(encoding="utf-8")))
        html = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
        html = unshield_math(html, repo)
        html = unwrap_details_for_pdf(html)
        validate_url_schemes(html)
        # 与分页站一致：编号标题用语义标识，旧 sec-N 作别名。
        source_heading = [0]
        used_heading_ids = {}

        def tag_source_heading(m):
            source_heading[0] += 1
            base = heading_anchor(m.group(2), source_heading[0])
            used_heading_ids[base] = used_heading_ids.get(base, 0) + 1
            primary = (base if used_heading_ids[base] == 1 else
                       f"{base}-{used_heading_ids[base]}")
            legacy = f"sec-{source_heading[0]}"
            alias = ("" if primary == legacy or has_historical_sequential_aliases(fname) else
                     f'<span id="ch-{i}-{legacy}" class="anchor-alias"></span>')
            alias += "".join(
                f'<span id="ch-{i}-{old}" class="anchor-alias"></span>'
                for old in historical_aliases(fname, primary)
                if old != primary
            )
            return (f'{alias}<{m.group(1)} id="ch-{i}-{primary}">'
                    f'{m.group(2)}</{m.group(1)}>')

        html = re.sub(
            r'(<a\s+id=[\"\'])([a-z0-9][a-z0-9_-]*)([\"\']\s*>)',
            lambda m: f'{m.group(1)}ch-{i}-{m.group(2)}{m.group(3)}', html)
        html = inject_exercise_aliases(html, fname, prefix=f"ch-{i}-")
        html = re.sub(r"<(h[1-4])>(.*?)</\1>", tag_source_heading, html, flags=re.S)
        html = promote_pdf_named_anchors(html, f"ch-{i}-")
        html = rewrite_repository_links(html, SRC / fname)
        html = rewrite_book_links(html)
        # 每篇开头的引用块都是分篇导航。用位置边界删除，不依赖某一种中文句式。
        html = re.sub(
            r"^\s*(?:<blockquote>.*?</blockquote>\s*)+(?:<hr\s*/?>\s*)?",
            "", html, flags=re.S)
        # 篇末“本篇信息”位于引用块中；整块删除，避免只删段落后留下空色条。
        html = remove_page_info(html)
        # 章末水平线若刚好溢到下一页，会独占一张空白纸；分篇已有新章标题。
        html = strip_terminal_rule(html)
        # 外层已经提供篇标题，删掉源文重复标题。导读以 h2 为节；其余篇章
        # 原文以 h2 作篇标题、h3 作节标题，因此在合订本里提升一级。
        # 外层已提供篇标题；保留原标题 id 作隐藏别名，
        # 避免分页站点中指向篇标题的合法深链在合订本中失效。
        html = re.sub(
            r'<h[12][^>]*\bid="([^"]+)"[^>]*>.*?</h[12]>',
            r'<span id="\1" class="anchor-alias"></span>',
            html, count=1, flags=re.S)
        if fname != "00_overview.md":
            html = re.sub(
                r"<h([34])([^>]*)>(.*?)</h\1>",
                lambda m: (f"<h{int(m.group(1)) - 1}{m.group(2)}>{m.group(3)}"
                           f"</h{int(m.group(1)) - 1}>"),
                html, flags=re.S)

        # h2 进入目录和 PDF 书签；指定章节的 h3 作为其前一 h2 的子节。
        secs = []

        def tag_outline_heading(m):
            level, attrs, inner = int(m.group(1)), m.group(2), m.group(3)
            match = re.search(r'\bid="([^"]+)"', attrs)
            if level == 2:
                fallback = f"ch-{i}-s{len(secs)}"
            else:
                parent_index = max(0, len(secs) - 1)
                child_index = len(secs[-1][2]) if secs else 0
                fallback = f"ch-{i}-s{parent_index}-{child_index}"
            section_id = match.group(1) if match else fallback
            if level == 2:
                secs.append((plain_text(inner), section_id, []))
            elif fname in PDF_THIRD_LEVEL_FILES and secs:
                secs[-1][2].append((plain_text(inner), section_id))
            if match:
                return f"<h{level}{attrs}>{inner}</h{level}>"
            return f'<h{level} id="{section_id}"{attrs}>{inner}</h{level}>'

        html = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", tag_outline_heading,
                      html, flags=re.S)
        n_imgs += len(re.findall(r"<img ", html))
        if position == len(CHAPTERS) - 1:
            html = append_book_end(html)
        body_parts.append(f'<div class="chap" id="ch-{i}"><h1>{label}</h1>{html}</div>')
        outline.append((label, f"ch-{i}", secs))
    # 篇/节目录；指定章节再显示第三级子节。
    toc_html = render_toc_html(outline, title="目录", max_depth=3)
    date_s = resolve_build_date(build_date)
    input_digest = source_digest()
    cover_art = inline_cover_svg(COVER_SVG_ZH)
    cover = (
        '<div class="cover">'
        '<article class="cover-banner">'
        '<p class="cover-kicker">OPEN TECHNICAL MONOGRAPH · 开源中文系统教程与工程实践手册</p>'
        '<h1>麦克风阵列信号处理教程</h1>'
        '<p class="sub">从数学基础、核心算法推演到实时硬件选型与前沿声场专题（A4 合订本）</p>'
        '</article>'
        + cover_art
        + '<table class="cover-table">'
        '<thead><tr>'
        '<th scope="col">基础建模与六大核心算法（导读、入门前哨、第 0～9 章）</th>'
        '<th scope="col">实时硬件落地、前沿专题与工具附录（第 10～18 章）</th>'
        '</tr></thead>'
        '<tbody>'
        '<tr>'
        '<td><strong>第一部分 · 数学底座与声场建模（导读、入门前哨、第 0～3 章）</strong>'
        '球面几何、复相量 STFT/COLA、子空间投影与 Wirtinger 复变微积分；微秒级波达时差、导向矢量、房间混响及线/圆/球/嵌套稀疏阵物理极限。</td>'
        '<td><strong>第三部分 · 实时硬件落地与选型（第 10～11 章）</strong>'
        '前端级联拓扑与回声参考取点、晶振采样率偏移（SRO）、通道标定与坏麦降维容错、定点算力功耗预算及帕累托可执行验收规格书。</td>'
        '</tr>'
        '<tr>'
        '<td><strong>第二部分 · 六大核心阵列算法（第 4～9 章）</strong>'
        'DOA 声源定位、固定/自适应/神经波束形成、全双工声学回声消除（AEC）、WPE 盲去混响、多通道语音分离与贝叶斯多目标追踪。</td>'
        '<td><strong>第四部分 · 前沿专题与工具附录（第 12～18 章）</strong>'
        '工业声学相机反卷积成像、低带宽分布式无线阵列、全景声与可穿戴微阵列、条件目标提取与多通道会议日志，以及全局符号词典、排错树与进阶数学工具箱。</td>'
        '</tr>'
        '</tbody></table>'
        '<table class="cover-stats-table">'
        '<thead><tr>'
        f'<th scope="col">{len(CHAPTERS)} 篇合订文档</th>'
        '<th scope="col">360 道可运行练习</th>'
        f'<th scope="col">{len(_expected_figures())} 张溯源插图</th>'
        '<th scope="col">283 段配套音频</th>'
        '</tr></thead>'
        '<tbody><tr>'
        '<td>导读 + 入门前哨 + 16 章正文 + 3 篇附录</td>'
        '<td>精确手算锚点 + 纯 NumPy 复算</td>'
        '<td>脚本生成摘要与数值核验绑定</td>'
        '<td>真实混响实录与受控合成对照</td>'
        '</tr></tbody></table>'
        f'<article class="meta"><p style="margin:0">构建日期 {date_s} · 源文件 sha256 {input_digest}<br/>'
        f'共 {len(CHAPTERS)} 篇：导读、入门前哨、16 章正文（含第 0 章数学基础与四篇扩展专题）、3 篇附录 · 支持全文检索、三级书签跳转与公式无障碍语义</p></article>'
        '</div>'
    )
    # Chrome emits named destinations for referenced anchors. A transparent,
    # out-of-flow reference strip makes every real heading addressable without
    # adding entries to the visible TOC or affecting pagination. Alias names are
    # then copied from these exact real destinations after printing.
    real_ids = re.findall(r'<(?:h[1-4]|div|a)\b[^>]*\bid="([^"]+)"',
                          "\n".join(body_parts))
    references = ('<div class="pdf-anchor-references" aria-hidden="true">'
                  + ''.join(f'<a href="#{identity}">.</a>' for identity in real_ids)
                  + '</div>')
    page = ("<!DOCTYPE html><html lang=\"zh-CN\" data-tutorial-print-layout=\"a4\"><head><meta charset=\"utf-8\">"
            f'<meta name="tutorial-build-date" content="{date_s}">'
            f'<meta name="tutorial-source-digest" content="{input_digest}">'
            f"<title>麦克风阵列信号处理教程（合订本）</title><style>{CSS}</style>"
            "<script>\n" + build_site.INLINE_LAYOUT_PATH.read_text(encoding="utf-8") +
            "\n</script><script>" + PDF_MATH_SCRIPT.read_text(encoding="utf-8") + "</script>"
            '<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>'
            "</head><body>" + references + cover + toc_html + "\n".join(body_parts)
            + '</body></html>')
    page = keep_imaging_hand_example(page)
    page = label_pdf_math_sources(page)
    assert_no_details_in_pdf_html(page)
    n_secs = sum(len(s) for _, _, s in outline)
    n_subsecs = sum(len(subsecs) for _, _, secs in outline
                    for _title, _sid, subsecs in secs)
    unique_imgs = len(set(re.findall(r'<img [^>]*src="([^"]+)"', page)))
    print(f"合订：{len(CHAPTERS)} 篇 / {n_secs} 节 / {n_subsecs} 子节 / "
          f"{unique_imgs} 张唯一图片（{n_imgs} 次引用）")
    return page, outline


def norm(s):
    # 两步归一：① NFKC 折叠大部分兼容汉字（如双⽿→双耳）；
    # ② CJK 部首扩展区（U+2E80–U+2EFF，如⻅⻨⻛⻚⻆）没有兼容分解，
    #    NFKC 折不动，实测出现一个补一个（Chrome 按页子集化字体所致）。
    import unicodedata
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(str.maketrans({"⻅": "见", "⻨": "麦", "⻛": "风",
                                   "⻚": "页", "⻆": "角"}))
    s = s.replace(" ", "").replace("\n", "").replace("·", "")
    # PDF 提取会把全角/半角标点、弯引号和破折号互换；书签定位只关心
    # 标题的字母、数字与汉字序列，因此统一忽略这些排版标点。
    return re.sub(r'[：:，,。；;、“”‘’「」『』（）()—–\-]', '', s)


def locate(texts, key, start, skip):
    """在 texts[start:] 里找 key 所在页（跳过 skip 集）。
    两轮：先找"标题独占一整行"的页（h2 块级元素换行，正文串文是行内，
    不会被误命中）；找不到再退回子串首次出现。找不到返回 None。"""
    nkey = norm(key)
    for i in range(start, len(texts)):
        if i in skip:
            continue
        for line in texts[i].split("\n"):
            if norm(line) == nkey or norm(line).startswith(nkey):
                return i
    for i in range(start, len(texts)):
        if i in skip:
            continue
        if key in texts[i] or (nkey and nkey in norm(texts[i])):
            return i
    # Chrome 打印后，PDF 文本提取有时会完全丢掉 MathJax 公式，只留下公式
    # 两侧的文字。例如标题 ``7.1.1 $\Delta$ 与 $K$ 的参数换算`` 会变成
    # ``7.1.1  与  的参数换算``。此时用“删去行内公式后的标题”定位；节号与
    # 其余中文仍可避免误命中正文中的普通句子。
    if "$" in key:
        mathless = norm(re.sub(r"\$[^$]*\$", "", key))
        if len(mathless) >= 8:
            for i in range(start, len(texts)):
                if i in skip:
                    continue
                for line in texts[i].split("\n"):
                    nline = norm(line)
                    if nline == mathless or nline.startswith(mathless):
                        return i
    # Chrome/PDF 字体子集化有时会替换破折号或引号，长标题也可能被换行拆开。
    # 节号加标题前缀在同一章内足够唯一；只在完整匹配失败后使用，避免正文
    # 偶然出现标题后半句时抢先命中。
    prefix = nkey[:10]
    if len(prefix) >= 8:
        for i in range(start, len(texts)):
            if i not in skip and prefix in norm(texts[i]):
                return i
    return None


def heading_destination(reader, heading_id):
    """Resolve the exact printed HTML anchor; never infer it from title text."""
    destinations = reader.named_destinations
    matches = [destinations[key] for key in (heading_id, "/" + heading_id)
               if key in destinations]
    if not matches:
        raise SystemExit(f"PDF 缺少标题命名目标：{heading_id}")
    signatures = []
    for destination in matches:
        try:
            page = reader.get_destination_page_number(destination)
        except Exception as exc:
            raise SystemExit(f"PDF 标题命名目标无法解析：{heading_id}") from exc
        if page is None or not 0 <= page < len(reader.pages):
            raise SystemExit(f"PDF 标题命名目标越界：{heading_id}: {page}")
        signatures.append((page, tuple(destination.dest_array[1:])))
    if any(signature != signatures[0] for signature in signatures[1:]):
        raise SystemExit(f"PDF 标题命名目标歧义：{heading_id}")
    return matches[0]


def pdf_alias_targets(chapter_files=None, *, src_dir=None):
    """Bind historical fragments to actual current headings of the same topic."""
    aliases = {}
    active_src = Path(src_dir) if src_dir is not None else SRC
    selected = set(chapter_files) if chapter_files is not None else None

    def bind(alias, target):
        if alias == target:
            return
        if alias in aliases and aliases[alias] != target:
            raise ValueError(f"PDF 历史目标冲突：{alias}")
        aliases[alias] = target

    for name, _label in CHAPTERS:
        if selected is not None and name not in selected:
            continue
        path = active_src / name
        if not path.is_file():
            continue
        prefix = f"ch-{chapter_number(name)}-"
        records = build_site.heading_records(build_site.parse_headings(
            path.read_text(encoding="utf-8")))
        for index, (_level, _title, primary, legacy) in enumerate(records):
            target = prefix + primary if index else prefix[:-1]
            bind(prefix + primary, target)
            if not has_historical_sequential_aliases(name):
                bind(prefix + legacy, target)
            for old in historical_aliases(name, primary):
                bind(prefix + old, target)
        for current, record in exercise_alias_records(name).items():
            # An exercise can begin with a bold block label instead of an h4.
            # Keep its real explicit anchor, including its original offset from
            # the heading, and copy that exact destination to every legacy ID.
            for old_id in record.get("legacy_ids", [record["original_id"]]):
                bind(prefix + old_id, prefix + current)
    # 习题标题并入上级小节后，习题旧 ID 可能指向另一个历史别名；
    # 这里把别名链折叠到真实标题，避免目标本身不是实际 PDF 命名目标。
    for alias in list(aliases):
        seen = {alias}
        target = aliases[alias]
        while target in aliases and target not in seen:
            seen.add(target)
            target = aliases[target]
        aliases[alias] = target
    return aliases


def add_pdf_named_aliases(reader, writer, aliases):
    """Copy an exact destination, including its page coordinates, to each alias."""
    from pypdf.generic import ArrayObject, NameObject
    for alias, target in aliases.items():
        destination = heading_destination(reader, target)
        page = reader.get_destination_page_number(destination)
        existing = [reader.named_destinations[key] for key in (alias, "/" + alias)
                    if key in reader.named_destinations]
        if existing:
            if any((reader.get_destination_page_number(item), tuple(item.dest_array[1:]))
                   != (page, tuple(destination.dest_array[1:])) for item in existing):
                raise SystemExit(f"PDF 历史目标已有不同定位：{alias}")
            continue
        copied = ArrayObject([writer.pages[page].indirect_reference,
                              *[item.clone(writer) for item in destination.dest_array[1:]]])
        if "/Dests" in writer.root_object:
            # Chrome uses the catalog's original /Dests dictionary. Adding a
            # second /Names tree would leave aliases invisible to readers that
            # prefer /Dests; preserve that existing representation and its keys.
            writer.root_object["/Dests"][NameObject("/" + alias)] = copied
        else:
            writer.add_named_destination_array("/" + alias, copied)


def validate_pdf_named_aliases(reader, aliases):
    for alias, target in aliases.items():
        actual = heading_destination(reader, alias)
        expected = heading_destination(reader, target)
        if (reader.get_destination_page_number(actual), tuple(actual.dest_array[1:])) != (
                reader.get_destination_page_number(expected), tuple(expected.dest_array[1:])):
            raise SystemExit(f"PDF 历史目标偏离当前主题定位：{alias}")


def pdf_heading_link_aliases(html, outline):
    """Name explicit anchors immediately before an outline heading."""
    headings = {section_id for _, _, sections in outline for _, section_id, _ in sections}
    headings.update(subsection_id for _, _, sections in outline
                    for _, _, subsections in sections for _, subsection_id in subsections)
    pairs = re.findall(
        r'<p>\s*<a id="(ch-\d+-(?!e\d{2}-\d{2}\b)[a-z0-9_-]+)"></a>\s*</p>\s*'
        r'(?:<span\b[^>]*\bclass="anchor-alias"[^>]*></span>\s*)*'
        r'<h[23]\b[^>]*\bid="(ch-\d+-[a-z0-9_-]+)"', html,
    )
    return {alias: heading for alias, heading in pairs if heading in headings}


def normalize_pdf_semantics(writer, outline, aliases=None):
    """Preserve Chrome content while supplying genuine list and link semantics.

    This repairs a bounded set of export omissions, not PDF/UA certification.
    Visible mathematical content is never relabelled as an artifact.
    """
    from pypdf.generic import (ArrayObject, DictionaryObject, NameObject,
                              TextStringObject)
    from xml.sax.saxutils import escape

    tree = writer.root_object.get("/StructTreeRoot")
    if tree is None:
        raise SystemExit("PDF 缺少结构树，不能补充列表和链接语义")
    tree = tree.get_object()
    role_map = tree.get("/RoleMap", DictionaryObject())
    role_map = role_map.get_object()
    for role in ("/Strong", "/Em"):
        if role in role_map and role_map[role] != "/Span":
            raise SystemExit(f"PDF 已有角色映射冲突：{role}")
        role_map[NameObject(role)] = NameObject("/Span")
    tree[NameObject("/RoleMap")] = role_map

    def visit(value):
        node = value.get_object() if hasattr(value, "get_object") else value
        if isinstance(node, list):
            for child in node:
                visit(child)
            return
        if not isinstance(node, dict):
            return
        if node.get("/S") == "/LI":
            children = node.get("/K", [])
            children = children if isinstance(children, list) else [children]
            resolved = [item.get_object() if hasattr(item, "get_object") else item
                        for item in children]
            types = [item.get("/S") if isinstance(item, dict) else None
                     for item in resolved]
            if any(kind not in ("/Lbl", "/LBody") for kind in types):
                # Current Chrome represents every body item by its existing
                # StructElem. Keep those objects and all MCID/ParentTree links.
                if (any(kind is None for kind in types)
                        or "/LBody" in types
                        or types.count("/Lbl") > 1
                        or ("/Lbl" in types and types[0] != "/Lbl")):
                    raise SystemExit("PDF 列表结构超出已核Chrome合同，拒绝猜测MCID归属")
                body_children = [item for item, kind in zip(children, types)
                                 if kind != "/Lbl"]
                body = DictionaryObject({
                    NameObject("/Type"): NameObject("/StructElem"),
                    NameObject("/S"): NameObject("/LBody"),
                    NameObject("/P"): node.indirect_reference,
                    NameObject("/K"): ArrayObject(body_children),
                })
                if "/Pg" in node:
                    body[NameObject("/Pg")] = node.raw_get("/Pg")
                body_ref = writer._add_object(body)
                for item in body_children:
                    item.get_object()[NameObject("/P")] = body_ref
                labels = [item for item, kind in zip(children, types) if kind == "/Lbl"]
                node[NameObject("/K")] = ArrayObject(labels + [body_ref])
        if "/K" in node:
            visit(node["/K"])

    visit(tree.get("/K", []))
    # Chrome catalog /Dests uses PDF NameObject keys ("/ch-0"), whereas a
    # /Names tree can expose plain strings ("ch-0"). The same leading slash
    # is already removed from the annotation's /Dest below.
    real_targets = {str(key).removeprefix("/") for key in writer.named_destinations}
    titles = {
        "ch-0-audio-assets": "音频与交互案例说明",
        "ch-0-demo-listening": "生活场景与试听演示",
        "ch-5-locata-estimated-steering": "把实录估出的方向交给波束",
        "ch-7-fig-20": "图20：单通道 WPE 去混响语谱图对比",
        "ch-7-fig-99": "图99：离线 WPE 交替迭代（IRLS）与时变方差加权机理",
        "ch-7-fig-149": "图149：房间脉冲响应三段切分与 WPE 保护延迟、预测抽头映射",
        "ch-7-fig-150": "图150：联合去混响与波束形成：级联 WPE→MVDR 与单步联合 WPD 对比",
        "ch-9-locata-dicit-front-end": "实录前端追踪与波束接口",
        "ch-10-clinic-g09": "第 10 章真实人声故障听诊室 G09",
        "ch-11-e11-20-wideband": "E11-20 宽带三态验收对照",
        "ch-15-clock-recovery-recordings": "手机实录与模拟丢包下的时钟恢复",
        "ch-17-same-meetings-transcript-scoring": "同一批会议录音的转写对照",
    }
    for chapter_title, chapter_id, sections in outline:
        titles[chapter_id] = chapter_title
        for title, identity, subsections in sections:
            titles[identity] = title
            titles.update({sub_id: sub_title for sub_title, sub_id in subsections})
    for alias, target in (aliases or {}).items():
        if target in titles:
            titles[alias] = titles[target]
    for page in writer.pages:
        page[NameObject("/Tabs")] = NameObject("/S")
        for reference in page.get("/Annots", []):
            annotation = reference.get_object()
            if (annotation.get("/Subtype") != "/Link"
                    or "/StructParent" not in annotation
                    or annotation.get("/Contents")):
                continue
            action = annotation.get("/A", {})
            if action.get("/S") == "/URI" and action.get("/URI"):
                description = "打开外部链接：" + str(action["/URI"])
            else:
                target = str(annotation.get("/Dest", "")).removeprefix("/")
                if target not in real_targets:
                    raise SystemExit(f"PDF 内部链接目标不存在：{target}")
                if target in titles:
                    description = "跳转到：" + titles[target]
                elif target.startswith("sol-"):
                    description = "查看习题解答：" + target
                else:
                    exercise = re.search(r"E\d{2}-\d{2}$", (aliases or {}).get(target, target), re.I)
                    if exercise is None:
                        raise SystemExit(f"PDF 内部链接没有可核说明：{target}")
                    description = "查看练习：" + exercise.group().upper()
            annotation[NameObject("/Contents")] = TextStringObject(description)

    # Tagged structures and their standard roles require a modern PDF header.
    # Metadata describes this document; it deliberately makes no pdfuaid claim.
    writer.pdf_header = "%PDF-1.7"
    writer.xmp_metadata = (
        '<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF '
        'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:xmp="http://ns.adobe.com/xap/1.0/" '
        'xmp:CreatorTool="scripts/build_pdf.py">'
        '<dc:title><rdf:Alt><rdf:li xml:lang="x-default">'
        + escape(str(writer.metadata.get("/Title", "麦克风阵列信号处理教程")))
        + '</rdf:li></rdf:Alt></dc:title>'
        '<dc:language><rdf:Bag><rdf:li>zh-CN</rdf:li></rdf:Bag></dc:language>'
        '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>'
    ).encode("utf-8")
    metadata = writer.root_object["/Metadata"]
    metadata[NameObject("/Type")] = NameObject("/Metadata")
    metadata[NameObject("/Subtype")] = NameObject("/XML")


def _png_up_flate_compress(arr_2d, zlib_module, np_module):
    """Apply lossless PNG Up filter (type 2) per scanline and Flate level 9."""
    height, stride = arr_2d.shape
    up = np_module.empty((height, stride + 1), dtype=np_module.uint8)
    up[:, 0] = 2  # PNG Up filter per scanline
    up[0, 1:] = arr_2d[0]
    if height > 1:
        np_module.subtract(arr_2d[1:], arr_2d[:-1], out=up[1:, 1:], casting="unsafe")
    return zlib_module.compress(up.tobytes(), 9)


def _icc_profile_dedup_key(icc_obj, colors):
    """Build a content-and-metadata key for lossless ICCBased stream deduplication."""
    icc_digest = hashlib.sha256(icc_obj.get_data()).hexdigest()
    extra = []
    for key in sorted(icc_obj.keys()):
        if key in ("/N", "/Length", "/Filter", "/DecodeParms"):
            continue
        val = icc_obj.get(key)
        if hasattr(val, "get_object"):
            val = val.get_object()
        extra.append((str(key), repr(val)))
    return (colors, icc_digest, tuple(extra))


def _resolve_image_colorspace(writer, obj, is_smask_target, icc_dedup):
    """Parse supported image /ColorSpace and deduplicate identical ICCBased streams."""
    from pypdf.generic import ArrayObject, IndirectObject, NameObject, StreamObject

    if "/ColorSpace" not in obj:
        return None
    raw_cs = obj.raw_get("/ColorSpace")
    cs_is_indirect = isinstance(raw_cs, IndirectObject)
    cs = raw_cs.get_object() if cs_is_indirect else raw_cs

    if cs == "/DeviceGray":
        return 1, raw_cs
    if is_smask_target:
        return None
    if cs == "/DeviceRGB":
        return 3, raw_cs

    if isinstance(cs, ArrayObject) and len(cs) == 2:
        cs_name = cs[0].get_object() if isinstance(cs[0], IndirectObject) else cs[0]
        if cs_name != "/ICCBased":
            return None
        icc_entry = cs[1]
        icc_obj = icc_entry.get_object() if isinstance(icc_entry, IndirectObject) else icc_entry
        if not isinstance(icc_obj, StreamObject):
            return None
        n_val = icc_obj.get("/N")
        if isinstance(n_val, IndirectObject):
            n_val = n_val.get_object()
        if isinstance(n_val, bool) or not isinstance(n_val, int) or n_val not in (1, 3):
            return None
        colors = int(n_val)
        icc_key = _icc_profile_dedup_key(icc_obj, colors)
        if isinstance(icc_entry, IndirectObject):
            icc_ref = icc_entry
        elif getattr(icc_obj, "indirect_reference", None) is not None:
            icc_ref = icc_obj.indirect_reference
        else:
            icc_ref = writer._add_object(icc_obj)
        canonical_icc_ref = icc_dedup.setdefault(icc_key, icc_ref)
        if cs_is_indirect:
            if cs[1] != canonical_icc_ref:
                cs[1] = canonical_icc_ref
            base_cs = raw_cs
        else:
            base_cs = ArrayObject([NameObject("/ICCBased"), canonical_icc_ref])
            if cs[1] != canonical_icc_ref:
                obj[NameObject("/ColorSpace")] = base_cs
        return colors, base_cs

    return None


def recompress_pdf_images_losslessly(writer):
    """Losslessly recompress 8-bit Flate images (DeviceRGB/Gray/ICCBased N=1,3) with palette + PNG Up selection."""
    import zlib
    try:
        import numpy as np
    except ImportError:
        return 0, 0
    from pypdf.generic import (ArrayObject, ByteStringObject, DictionaryObject,
                               EncodedStreamObject, IndirectObject, NameObject,
                               NumberObject, StreamObject)

    def _deref(val):
        return val.get_object() if isinstance(val, IndirectObject) else val

    def _png_up_decode_parms(num_colors, columns):
        return DictionaryObject({
            NameObject("/Predictor"): NumberObject(12),
            NameObject("/Colors"): NumberObject(num_colors),
            NameObject("/BitsPerComponent"): NumberObject(8),
            NameObject("/Columns"): NumberObject(columns),
        })

    smask_targets = set()
    for candidate_obj in writer._objects:
        if isinstance(candidate_obj, DictionaryObject) and "/SMask" in candidate_obj:
            smask_ref = candidate_obj.raw_get("/SMask")
            if isinstance(smask_ref, IndirectObject):
                smask_targets.add(smask_ref.idnum)
            elif getattr(smask_ref, "indirect_reference", None) is not None:
                smask_targets.add(smask_ref.indirect_reference.idnum)

    icc_dedup = {}
    saved_bytes = 0
    updated_count = 0
    num_objects = len(writer._objects)
    for idx in range(num_objects):
        obj = writer._objects[idx]
        if not isinstance(obj, StreamObject) or _deref(obj.get("/Subtype")) != "/Image":
            continue
        if (_deref(obj.get("/DecodeParms")) is not None
                or _deref(obj.get("/SMaskInData")) is not None
                or bool(_deref(obj.get("/ImageMask")))):
            continue
        flt = _deref(obj.get("/Filter"))
        if flt not in (None, "/FlateDecode", [NameObject("/FlateDecode")]):
            continue
        bpc = _deref(obj.get("/BitsPerComponent"))
        width = _deref(obj.get("/Width"))
        height = _deref(obj.get("/Height"))
        if (isinstance(bpc, bool) or bpc != 8
                or isinstance(width, bool) or not isinstance(width, int) or width <= 0
                or isinstance(height, bool) or not isinstance(height, int) or height <= 0):
            continue

        obj_idnum = (obj.indirect_reference.idnum
                     if getattr(obj, "indirect_reference", None) is not None
                     else idx + 1)
        is_smask_target = (idx + 1) in smask_targets or obj_idnum in smask_targets

        resolved_cs = _resolve_image_colorspace(writer, obj, is_smask_target, icc_dedup)
        if resolved_cs is None:
            continue
        colors, base_cs = resolved_cs

        raw_pixels = obj.get_data()
        stride = width * colors
        if len(raw_pixels) != stride * height:
            continue
        old_encoded = getattr(obj, "_data", None)
        old_len = (len(old_encoded)
                   if isinstance(old_encoded, (bytes, bytearray)) and flt is not None
                   else len(zlib.compress(raw_pixels, 6)))

        arr = np.frombuffer(raw_pixels, dtype=np.uint8).reshape(height, stride)
        raw9 = zlib.compress(raw_pixels, 9)
        up9 = _png_up_flate_compress(arr, zlib, np)
        candidates = [
            (len(raw9), raw9, None, False),
            (len(up9), up9, _png_up_decode_parms(colors, width), False),
        ]

        indexed_cs = None
        if (colors == 3
                and "/Decode" not in obj
                and "/Mask" not in obj
                and not is_smask_target):
            rgb = arr.reshape(height * width, 3)
            packed = (
                (rgb[:, 0].astype(np.uint32) << 16)
                | (rgb[:, 1].astype(np.uint32) << 8)
                | rgb[:, 2].astype(np.uint32)
            )
            uniq, inv = np.unique(packed, return_inverse=True)
            if 1 <= len(uniq) <= 256:
                pal_arr = np.empty((len(uniq), 3), dtype=np.uint8)
                pal_arr[:, 0] = (uniq >> 16) & 0xFF
                pal_arr[:, 1] = (uniq >> 8) & 0xFF
                pal_arr[:, 2] = uniq & 0xFF
                palette_bytes = pal_arr.tobytes()
                hival = len(uniq) - 1
                idx_arr = inv.astype(np.uint8).reshape(height, width)
                indexed_cs = ArrayObject([
                    NameObject("/Indexed"),
                    base_cs,
                    NumberObject(hival),
                    ByteStringObject(palette_bytes),
                ])
                idx_raw9 = zlib.compress(idx_arr.tobytes(), 9)
                idx_up9 = _png_up_flate_compress(idx_arr, zlib, np)
                pal_len = len(palette_bytes)
                candidates.append((len(idx_raw9) + pal_len, idx_raw9, None, True))
                candidates.append((len(idx_up9) + pal_len, idx_up9, _png_up_decode_parms(1, width), True))

        best_cost, best_data, best_decode_parms, best_is_indexed = min(
            candidates, key=lambda item: item[0]
        )
        if best_cost + 64 < old_len:
            encoded = EncodedStreamObject()
            for k, v in obj.items():
                if k not in ("/Length", "/Filter", "/DecodeParms", "/ColorSpace"):
                    encoded[NameObject(k)] = v
            encoded._data = best_data
            encoded[NameObject("/Filter")] = NameObject("/FlateDecode")
            if best_decode_parms is not None:
                encoded[NameObject("/DecodeParms")] = best_decode_parms
            encoded[NameObject("/ColorSpace")] = indexed_cs if best_is_indexed else base_cs
            encoded[NameObject("/Length")] = NumberObject(len(best_data))
            encoded.indirect_reference = obj.indirect_reference or IndirectObject(idx + 1, 0, writer)
            writer._objects[idx] = encoded
            saved_bytes += old_len - best_cost
            updated_count += 1
    return updated_count, saved_bytes


def deduplicate_pdf_vector_glyphs(writer):
    """Factor complete, contiguous closed painted paths into shared Forms.

    Actual PDF operators delimit paths, so text strings cannot supply geometry.
    Any intervening state/clip/text operator leaves the whole pending path intact.
    A fill-and-stroke B/B* remains one B/B* operation, with inherited state.
    Every new Form bounds the complete visible page under a conservatively
    enclosed axis-aligned content transform. This avoids choosing a user-space
    padding for device-dependent antialiasing or adjusted strokes. Unbounded,
    singular, non-axis-aligned or numerically uncertain transforms stay raw.
    Existing page resource names are never reused for a new Form.
    """
    import collections
    import math
    import zlib
    from fractions import Fraction
    from pypdf.generic import (ArrayObject, BooleanObject, ContentStream, DictionaryObject,
                               EncodedStreamObject, FloatObject, NameObject, NumberObject)

    path_ops = {b'm': 2, b'l': 2, b'c': 6, b'v': 4, b'y': 4, b're': 4, b'h': 0}
    end_ops = {b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*', b'n'}

    def bounds(operations, padding):
        points = []
        for operands, operator in operations:
            if len(operands) != path_ops[operator]:
                return None
            if any(isinstance(value, bool) or not isinstance(value, (int, float))
                   or not math.isfinite(value) for value in operands):
                return None
            values = list(map(float, operands))
            if operator == b're':
                x, y, width, height = values
                points.extend(((x, y), (x + width, y + height)))
            else:
                points.extend(zip(values[0::2], values[1::2]))
        if not points or not all(math.isfinite(v) for point in points for v in point):
            return None
        xs, ys = zip(*points)
        # Bezier curves lie in the convex hull of their control points.
        box = [min(xs) - padding, min(ys) - padding,
               max(xs) + padding, max(ys) + padding]
        return box if all(math.isfinite(value) for value in box) else None

    def finite_number(value, lower):
        return (float(value) if isinstance(value, (int, float))
                and not isinstance(value, bool) and math.isfinite(value)
                and value >= lower else None)

    def serialized(operations):
        return pdf_content_bytes_losslessly(operations, writer)

    def inherited(page, name, default=None):
        node, seen = page, set()
        while isinstance(node, dict):
            if id(node) in seen:
                raise ValueError('cyclic PDF page inheritance')
            seen.add(id(node))
            if name in node:
                value = node[name]
                return value.get_object() if hasattr(value, 'get_object') else value
            node = node.get('/Parent')
            node = node.get_object() if hasattr(node, 'get_object') else node
        return default

    def exact_number(value):
        if (isinstance(value, (int, float)) and not isinstance(value, bool)
                and math.isfinite(value)):
            return Fraction(value)
        return None

    budget = Fraction(2 ** 24)
    relative_rounding = Fraction(1, 2 ** 23)
    subnormal_rounding = Fraction(1, 2 ** 149)

    def enclosed(low, high, translation_scale=0):
        # Conservative content-local binary32/64 rounding enclosure. All
        # supported inputs, products, sums and interval endpoints stay inside
        # 2**24, far below binary32 overflow. Large intermediate transforms
        # cannot regain eligibility by cancelling back to a small final value.
        if max(abs(low), abs(high)) > budget:
            return None
        error = max(abs(low), abs(high), translation_scale) * relative_rounding + subnormal_rounding
        result = low - error, high + error
        if max(map(abs, result)) > budget:
            return None
        # Round interval endpoints outward onto a binary64 grid so repeated
        # compositions do not grow unbounded rational denominators. This only
        # widens bounds; it never changes path operands or their serialization.
        result = (Fraction(math.nextafter(float(result[0]), -math.inf)),
                  Fraction(math.nextafter(float(result[1]), math.inf)))
        return result if max(map(abs, result)) <= budget else None

    def number_interval(value):
        number = exact_number(value)
        if number is None or abs(number) > budget:
            return None
        return (number, number) if number == 0 else enclosed(number, number)

    def multiply(left, right):
        if left is None or right is None:
            return None
        if left == (0, 0) or right == (0, 0):
            return Fraction(0), Fraction(0)
        products = [a * b for a in left for b in right]
        return enclosed(min(products), max(products))

    def translate(product, offset, page_scale):
        if product is None or offset is None:
            return None
        # The initial device matrix may translate/flip by a page dimension.
        # Include that scale even when the local sum happens to be an integer.
        return enclosed(product[0] + offset[0], product[1] + offset[1], page_scale)

    def concatenate_axis_transform(transform, operands, page_scale):
        if transform is None or len(operands) != 6:
            return None
        numbers = [number_interval(value) for value in operands]
        if any(value is None for value in numbers):
            return None
        aa, bb, cc, dd, ee, ff = numbers
        if bb != (0, 0) or cc != (0, 0):
            return None
        a, d, e, f = transform
        result = (multiply(a, aa), multiply(d, dd),
                  translate(multiply(a, ee), e, page_scale),
                  translate(multiply(d, ff), f, page_scale))
        if any(value is None for value in result):
            return None
        if any(low <= 0 <= high for low, high in result[:2]):
            return None
        return result

    def visible_page_bounds(media_box, transform):
        if transform is None or not isinstance(media_box, (list, tuple)) or len(media_box) != 4:
            return None
        values = [number_interval(value) for value in media_box]
        if any(value is None for value in values):
            return None
        left, bottom, right, top = values
        if left[1] >= right[0] or bottom[1] >= top[0]:
            return None
        a, d, e, f = transform
        if any(low <= 0 <= high for low, high in (a, d)):
            return None
        xx = [(x - offset) / scale for x in (left[0], right[1]) for offset in e for scale in a]
        yy = [(y - offset) / scale for y in (bottom[0], top[1]) for offset in f for scale in d]
        # Exact rational endpoint inversion and outward integer rounding enclose
        # the whole page, including the accumulated transform uncertainty.
        box = [math.floor(min(xx)) - 1, math.floor(min(yy)) - 1,
               math.ceil(max(xx)) + 1, math.ceil(max(yy)) + 1]
        return box if max(map(abs, box)) <= 2 ** 24 else None

    counts, boxes, pages, path_operations = collections.Counter(), {}, [], {}
    reserved_names = set()
    for page in writer.pages:
        resources = inherited(page, '/Resources', DictionaryObject())
        if not isinstance(resources, dict):
            continue
        xobjects = resources.get('/XObject', DictionaryObject())
        xobjects = xobjects.get_object() if hasattr(xobjects, 'get_object') else xobjects
        if not isinstance(xobjects, dict):
            continue
        reserved_names.update(map(str, xobjects))
        content = page.get_contents()
        if content is None:
            continue
        tokens, pending, uninterrupted = [], [], True
        width, miter, stroke_adjust, state_stack = 1.0, 10.0, False, []
        transform = ((Fraction(1), Fraction(1)), (Fraction(1), Fraction(1)),
                     (Fraction(0), Fraction(0)), (Fraction(0), Fraction(0)))
        media_box = inherited(page, '/MediaBox')
        media_values = [exact_number(value) for value in media_box] if isinstance(media_box, list) else []
        page_scale = max(map(abs, media_values)) if len(media_values) == 4 and None not in media_values else budget + 1
        if page_scale > budget:
            transform = None
        for operation in ContentStream(content, writer).operations:
            operands, operator = operation
            if operator == b'q':
                state_stack.append((width, miter, stroke_adjust, transform))
            elif operator == b'Q':
                width, miter, stroke_adjust, transform = (state_stack.pop() if state_stack
                                                          else (None, None, None, None))
            elif operator == b'cm':
                transform = concatenate_axis_transform(transform, operands, page_scale)
            elif operator == b'w':
                width = finite_number(operands[0], 0) if len(operands) == 1 else None
            elif operator == b'M':
                miter = finite_number(operands[0], 1) if len(operands) == 1 else None
            elif operator == b'gs':
                states = resources.get('/ExtGState', DictionaryObject()).get_object()
                state = states.get(operands[0]) if isinstance(states, dict) and len(operands) == 1 else None
                state = state.get_object() if state is not None else None
                if not isinstance(state, dict):
                    width, miter, stroke_adjust = None, None, None
                else:
                    if '/LW' in state:
                        width = finite_number(state['/LW'], 0)
                    if '/ML' in state:
                        miter = finite_number(state['/ML'], 1)
                    if '/SA' in state:
                        adjustment = state['/SA']
                        stroke_adjust = adjustment.value if isinstance(adjustment, BooleanObject) else None
            if operator in path_ops:
                pending.append(operation)
            elif pending and operator in end_ops:
                supported_paint = operator in (b'f', b'f*')
                if (operator in (b'B', b'B*') and width is not None and width > 0
                        and miter is not None and stroke_adjust is False):
                    supported_paint = True
                if (operator == b'S' and uninterrupted and width is not None
                        and miter is not None and stroke_adjust in (True, False)):
                    supported_paint = True
                valid_geometry = bounds(pending, 0.0) if uninterrupted and supported_paint else None
                bbox = visible_page_bounds(media_box, transform) if valid_geometry is not None else None
                if (supported_paint and pending[0][1] in (b'm', b're')
                        and pending[-1][1] == b'h' and bbox is not None):
                    geometry = serialized(pending)
                    key = (geometry, operator)
                    path_operations.setdefault(key, pending + [operation])
                    tokens.append(('PATH', key))
                    counts[key] += 1
                    if key in boxes:
                        previous = boxes[key]
                        bbox = [min(previous[0], bbox[0]), min(previous[1], bbox[1]),
                                max(previous[2], bbox[2]), max(previous[3], bbox[3])]
                    boxes[key] = bbox
                else:
                    tokens.extend(('RAW', value) for value in pending)
                    tokens.append(('RAW', operation))
                pending, uninterrupted = [], True
            elif pending:
                pending.append(operation)
                uninterrupted = False
            else:
                tokens.append(('RAW', operation))
        tokens.extend(('RAW', value) for value in pending)
        pages.append((page, resources, xobjects, tokens))

    eligible = sorted((key for key, count in counts.items()
                       if count >= 3 and len(key[0]) * count >= 400),
                      key=lambda key: (-counts[key], key))
    if not eligible:
        return 0
    forms, names, next_name = {}, {}, 1
    for key in eligible:
        while f'/FmM{next_name}' in reserved_names:
            next_name += 1
        name = f'/FmM{next_name}'
        reserved_names.add(name)
        next_name += 1
        geometry, paint = key
        compressed = zlib.compress(geometry + paint + b'\n', 9)
        form = EncodedStreamObject()
        form._data = compressed
        form.update({NameObject('/Type'): NameObject('/XObject'),
                     NameObject('/Subtype'): NameObject('/Form'),
                     NameObject('/FormType'): NumberObject(1),
                     NameObject('/BBox'): ArrayObject([_pdf_round_trip_float_type()(v) for v in boxes[key]]),
                     NameObject('/Resources'): DictionaryObject(),
                     NameObject('/Filter'): NameObject('/FlateDecode'),
                     NameObject('/Length'): NumberObject(len(compressed))})
        forms[key], names[key] = writer._add_object(form), name

    for page, resources, xobjects, tokens in pages:
        operations, used = [], {}
        for kind, *values in tokens:
            if kind == 'RAW':
                operations.append(values[0])
            elif values[0] in forms:
                key = values[0]
                used[NameObject(names[key])] = forms[key]
                operations.append(([NameObject(names[key])], b'Do'))
            else:
                operations.extend(path_operations[values[0]])
        if not used:
            continue
        # New dictionaries keep shared or inherited resources unchanged.
        new_resources, new_xobjects = DictionaryObject(resources), DictionaryObject(xobjects)
        new_xobjects.update(used)
        new_resources[NameObject('/XObject')] = new_xobjects
        page[NameObject('/Resources')] = new_resources
        compressed = zlib.compress(pdf_content_bytes_losslessly(operations, writer), 9)
        encoded = EncodedStreamObject()
        encoded._data = compressed
        encoded[NameObject('/Filter')] = NameObject('/FlateDecode')
        encoded[NameObject('/Length')] = NumberObject(len(compressed))
        page[NameObject('/Contents')] = writer._add_object(encoded)
    return len(forms)


def compress_pdf_page_streams_losslessly(writer):
    """Recompress content bytes without rounding path or text coordinates."""
    import zlib
    from pypdf.generic import EncodedStreamObject, IndirectObject, NameObject, NumberObject, StreamObject

    page_content_ids = set()
    for page in writer.pages:
        if "/Contents" not in page:
            continue
        ref = page.raw_get("/Contents")
        if hasattr(ref, "idnum"):
            page_content_ids.add(ref.idnum)
        elif isinstance(ref, list):
            for item in ref:
                if hasattr(item, "idnum"):
                    page_content_ids.add(item.idnum)

    for idx, obj in enumerate(writer._objects):
        idnum = idx + 1
        if idnum not in page_content_ids or not isinstance(obj, StreamObject):
            continue
        flt = obj.get("/Filter")
        if flt not in (None, "/FlateDecode", [NameObject("/FlateDecode")]) or obj.get("/DecodeParms") is not None:
            continue
        raw = obj.get_data()
        compressed = zlib.compress(raw, 9)
        old_encoded = getattr(obj, "_data", None)
        if not isinstance(old_encoded, (bytes, bytearray)) or flt is None or len(compressed) < len(old_encoded):
            encoded = EncodedStreamObject()
            for k, v in obj.items():
                if k not in ("/Length", "/Filter", "/DecodeParms"):
                    encoded[NameObject(k)] = v
            encoded._data = compressed
            encoded[NameObject("/Filter")] = NameObject("/FlateDecode")
            encoded[NameObject("/Length")] = NumberObject(len(compressed))
            encoded.indirect_reference = obj.indirect_reference or IndirectObject(idnum, 0, writer)
            writer._objects[idx] = encoded


def write_pdf_with_object_streams(writer, out_stream, *, chunk_size=200):
    """Write PdfWriter with ISO 32000-1 lossless compressed /ObjStm and /XRef streams."""
    import io
    import struct
    import zlib
    from pypdf.generic import (ArrayObject, DictionaryObject,
                               EncodedStreamObject, NameObject, NumberObject, StreamObject)

    writer._resolve_links()
    recompress_pdf_images_losslessly(writer)
    deduplicate_pdf_vector_glyphs(writer)
    compress_pdf_page_streams_losslessly(writer)
    # Replaced page streams must not be serialized as unreachable old copies.
    # References through the structure tree (including MCR /Stm) remain live.
    writer.compress_identical_objects(remove_duplicates=False, remove_unreferenced=True)
    preserve_pdf_float_values(writer)

    protected_ids = set()
    root_ref = writer.root_object.indirect_reference
    if root_ref is not None:
        protected_ids.add(root_ref.idnum)
    info_obj = getattr(writer, "_info", None)
    info_ref = getattr(info_obj, "indirect_reference", None) if info_obj is not None else None
    if info_ref is not None:
        protected_ids.add(info_ref.idnum)
    doc_id = getattr(writer, "_ID", None)
    if doc_id is not None and getattr(doc_id, "indirect_reference", None) is not None:
        protected_ids.add(doc_id.indirect_reference.idnum)
    encrypt_entry = getattr(writer, "_encrypt_entry", None)
    if encrypt_entry is not None and getattr(encrypt_entry, "indirect_reference", None) is not None:
        protected_ids.add(encrypt_entry.indirect_reference.idnum)

    # Keep /Catalog, /Pages, /Page, and all StreamObjects top-level; pack StructElem/Annot/etc.
    packable = []
    top_level = []
    for idx, obj in enumerate(writer._objects):
        idnum = idx + 1
        if obj is None:
            continue
        if (idnum in protected_ids
                or isinstance(obj, StreamObject)
                or (isinstance(obj, DictionaryObject)
                    and obj.get("/Type") in ("/Pages", "/Page", "/Catalog"))):
            top_level.append((idnum, obj))
        else:
            packable.append((idnum, obj))

    next_id = len(writer._objects) + 1
    obj_streams = []
    for start in range(0, len(packable), chunk_size):
        batch = packable[start:start + chunk_size]
        header_parts = []
        body_buf = io.BytesIO()
        batch_ids = []
        for idnum, obj in batch:
            offset = body_buf.tell()
            header_parts.append(f"{idnum} {offset} ".encode("ascii"))
            obj.write_to_stream(body_buf)
            body_buf.write(b"\n")
            batch_ids.append(idnum)
        header_bytes = b"".join(header_parts)
        comp_stm = zlib.compress(header_bytes + body_buf.getvalue(), 9)
        ostm = EncodedStreamObject()
        ostm._data = comp_stm
        ostm[NameObject("/Type")] = NameObject("/ObjStm")
        ostm[NameObject("/N")] = NumberObject(len(batch))
        ostm[NameObject("/First")] = NumberObject(len(header_bytes))
        ostm[NameObject("/Filter")] = NameObject("/FlateDecode")
        ostm[NameObject("/Length")] = NumberObject(len(comp_stm))
        ostm_id = next_id
        next_id += 1
        obj_streams.append((ostm_id, ostm, batch_ids))

    xref_id = next_id
    total_size = xref_id + 1
    xref_entries = {0: (0, 0, 65535)}

    pdf_header = getattr(writer, "pdf_header", "%PDF-1.7")
    if not isinstance(pdf_header, str) or pdf_header < "%PDF-1.5":
        pdf_header = "%PDF-1.7"
    out_stream.write(pdf_header.encode("ascii") + b"\n%\xe2\xe3\xcf\xd3\n")

    for idnum, obj in top_level:
        xref_entries[idnum] = (1, out_stream.tell(), 0)
        out_stream.write(f"{idnum} 0 obj\n".encode("ascii"))
        obj.write_to_stream(out_stream)
        out_stream.write(b"\nendobj\n")

    for ostm_id, ostm, batch_ids in obj_streams:
        xref_entries[ostm_id] = (1, out_stream.tell(), 0)
        out_stream.write(f"{ostm_id} 0 obj\n".encode("ascii"))
        ostm.write_to_stream(out_stream)
        out_stream.write(b"\nendobj\n")
        for idx_in_stm, member_id in enumerate(batch_ids):
            xref_entries[member_id] = (2, ostm_id, idx_in_stm)

    xref_offset = out_stream.tell()
    xref_entries[xref_id] = (1, xref_offset, 0)

    xref_raw = bytearray()
    for idnum in range(total_size):
        entry = xref_entries.get(idnum, (0, 0, 65535))
        xref_raw.extend(struct.pack(">BIH", entry[0], entry[1], entry[2]))
    xref_comp = zlib.compress(bytes(xref_raw), 9)

    xref_stm = EncodedStreamObject()
    xref_stm._data = xref_comp
    xref_stm[NameObject("/Type")] = NameObject("/XRef")
    xref_stm[NameObject("/Size")] = NumberObject(total_size)
    xref_stm[NameObject("/W")] = ArrayObject([NumberObject(1), NumberObject(4), NumberObject(2)])
    xref_stm[NameObject("/Root")] = root_ref
    if info_ref is not None:
        xref_stm[NameObject("/Info")] = info_ref
    if doc_id is not None:
        xref_stm[NameObject("/ID")] = doc_id
    xref_stm[NameObject("/Filter")] = NameObject("/FlateDecode")
    xref_stm[NameObject("/Length")] = NumberObject(len(xref_comp))

    out_stream.write(f"{xref_id} 0 obj\n".encode("ascii"))
    xref_stm.write_to_stream(out_stream)
    out_stream.write(f"\nendobj\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii"))


_ROMAN_NUMERALS = (
    (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
    (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
    (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
)

# Approximate Helvetica glyph widths (per 1000 em) for crisp centering/right-alignment.
_HELVETICA_CHAR_WIDTHS = {
    " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667, "'": 191,
    "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333, ".": 278, "/": 278,
    "0": 556, "1": 556, "2": 556, "3": 556, "4": 556, "5": 556, "6": 556, "7": 556,
    "8": 556, "9": 556, ":": 278, ";": 278, "<": 584, "=": 584, ">": 584, "?": 556,
    "@": 1015, "A": 667, "B": 667, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 500, "K": 667, "L": 556, "M": 833, "N": 722, "O": 778,
    "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722, "V": 667, "W": 944,
    "X": 667, "Y": 667, "Z": 611, "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556,
    "`": 333, "a": 556, "b": 556, "c": 500, "d": 556, "e": 556, "f": 278, "g": 556,
    "h": 556, "i": 222, "j": 222, "k": 500, "l": 222, "m": 833, "n": 556, "o": 556,
    "p": 556, "q": 556, "r": 333, "s": 500, "t": 278, "u": 556, "v": 500, "w": 722,
    "x": 500, "y": 500, "z": 500, "{": 334, "|": 260, "}": 334, "~": 584,
    "\u00b7": 278, "\u2013": 556, "\u2014": 1000, "\u2026": 1000, "\u2018": 222,
    "\u2019": 222, "\u201c": 333, "\u201d": 333,
}


def _to_roman(value: int) -> str:
    if value <= 0:
        raise ValueError(f"Roman numeral requires positive integer, got {value}")
    out = []
    remaining = int(value)
    for num, sym in _ROMAN_NUMERALS:
        while remaining >= num:
            out.append(sym)
            remaining -= num
    return "".join(out)


def _is_cjk_radical_codepoint(codepoint: int) -> bool:
    return (0x2E80 <= codepoint <= 0x2EFF) or (0x2F00 <= codepoint <= 0x2FDF)


def _parse_tounicode_char_to_cid(cmap_bytes: bytes) -> dict[str, int]:
    """Build a reverse Unicode-char -> CID map from a Type0 /ToUnicode CMap."""
    char_to_cid: dict[str, int] = {}
    for block in re.findall(rb"\d+\s+beginbfchar(.*?)endbfchar", cmap_bytes, re.S):
        for cid_hex, uni_hex in re.findall(rb"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>", block):
            if len(uni_hex) != 4:
                continue
            codepoint = int(uni_hex, 16)
            if codepoint < 0x20 or _is_cjk_radical_codepoint(codepoint):
                continue
            char_to_cid.setdefault(chr(codepoint), int(cid_hex, 16))
    for block in re.findall(rb"\d+\s+beginbfrange(.*?)endbfrange", cmap_bytes, re.S):
        for raw_line in block.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            m = re.fullmatch(
                rb"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>", line
            )
            if m:
                lo, hi, start = int(m.group(1), 16), int(m.group(2), 16), int(m.group(3), 16)
                for offset in range(hi - lo + 1):
                    cp = start + offset
                    if cp < 0x20 or cp > 0xFFFF or _is_cjk_radical_codepoint(cp):
                        continue
                    char_to_cid.setdefault(chr(cp), lo + offset)
                continue
            m2 = re.fullmatch(rb"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*\[(.*)\]", line)
            if m2:
                lo = int(m2.group(1), 16)
                for offset, uni_hex in enumerate(re.findall(rb"<([0-9a-fA-F]+)>", m2.group(3))):
                    if len(uni_hex) != 4:
                        continue
                    cp = int(uni_hex, 16)
                    if cp < 0x20 or _is_cjk_radical_codepoint(cp):
                        continue
                    char_to_cid.setdefault(chr(cp), lo + offset)
    return char_to_cid


def _parse_cid_widths(font_obj) -> tuple[float, dict[int, float]]:
    """Read /DW and /W from a Type0 font's descendant CIDFont."""
    default_width = 1000.0
    widths: dict[int, float] = {}
    descendants = font_obj.get("/DescendantFonts")
    if not descendants:
        return default_width, widths
    if hasattr(descendants, "get_object"):
        descendants = descendants.get_object()
    if not isinstance(descendants, list) or not descendants:
        return default_width, widths
    desc = descendants[0].get_object() if hasattr(descendants[0], "get_object") else descendants[0]
    if not isinstance(desc, dict):
        return default_width, widths
    dw = desc.get("/DW")
    if isinstance(dw, (int, float)) and not isinstance(dw, bool):
        default_width = float(dw)
    w_arr = desc.get("/W")
    if hasattr(w_arr, "get_object"):
        w_arr = w_arr.get_object()
    if not isinstance(w_arr, list):
        return default_width, widths
    pos = 0
    while pos < len(w_arr):
        first = w_arr[pos]
        if isinstance(first, bool) or not isinstance(first, int) or pos + 1 >= len(w_arr):
            break
        nxt = w_arr[pos + 1]
        if hasattr(nxt, "get_object"):
            nxt = nxt.get_object()
        if isinstance(nxt, list):
            for offset, val in enumerate(nxt):
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    widths[first + offset] = float(val)
            pos += 2
        elif isinstance(nxt, int) and not isinstance(nxt, bool) and pos + 2 < len(w_arr):
            val = w_arr[pos + 2]
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                for cid in range(first, nxt + 1):
                    widths[cid] = float(val)
            pos += 3
        else:
            break
    return default_width, widths


def _build_embedded_cjk_font_atlas(writer, needed_chars: set[str]):
    """Reuse existing embedded STHeiti Type0 fonts without embedding any new font bytes."""
    from pypdf.generic import IndirectObject

    candidates: dict[int, tuple[int, IndirectObject, dict[str, int], float, dict[int, float]]] = {}

    def _scan_pages(page_indices):
        for pno in page_indices:
            res = writer.pages[pno].get("/Resources")
            if res is None:
                continue
            res = res.get_object() if hasattr(res, "get_object") else res
            if not isinstance(res, dict):
                continue
            fdict = res.get("/Font")
            if fdict is None:
                continue
            fdict = fdict.get_object() if hasattr(fdict, "get_object") else fdict
            if not isinstance(fdict, dict):
                continue
            for _fname, fref in fdict.items():
                if not isinstance(fref, IndirectObject):
                    continue
                if fref.idnum in candidates:
                    continue
                fobj = fref.get_object()
                if (not isinstance(fobj, dict)
                        or fobj.get("/Subtype") != "/Type0"
                        or fobj.get("/Encoding") != "/Identity-H"
                        or "/ToUnicode" not in fobj):
                    continue
                base_font = str(fobj.get("/BaseFont", ""))
                priority = 0 if "STHeiti" in base_font else 1
                try:
                    cmap_bytes = fobj["/ToUnicode"].get_data()
                except Exception:
                    continue
                c2c = _parse_tounicode_char_to_cid(cmap_bytes)
                if not c2c:
                    continue
                dw, widths = _parse_cid_widths(fobj)
                candidates[fref.idnum] = (priority, fref, c2c, dw, widths)

    total_pages = len(writer.pages)
    first_window = range(min(40, total_pages))
    _scan_pages(first_window)
    covered_fast = set().union(*(item[2].keys() for item in candidates.values() if item[0] == 0)) if candidates else set()
    if needed_chars - covered_fast and total_pages > 40:
        _scan_pages(range(40, total_pages))

    selected_refs = []
    char_map: dict[str, tuple[int, int, float]] = {}  # ch -> (slot_idx, cid, width_1000)
    remaining = set(needed_chars)
    for target_priority in (0, 1):
        pool = [item for item in candidates.values() if item[0] == target_priority]
        while remaining and pool:
            best = max(pool, key=lambda item: (len(remaining & item[2].keys()), len(item[2])))
            hits = remaining & best[2].keys()
            if not hits:
                break
            slot_idx = len(selected_refs)
            selected_refs.append(best[1])
            _, _ref, c2c, dw, widths = best
            for ch in hits:
                cid = c2c[ch]
                char_map[ch] = (slot_idx, cid, widths.get(cid, dw))
            remaining -= hits
            pool = [item for item in pool if item is not best]
    return selected_refs, char_map


def _make_standard_helvetica_font(writer):
    """Create one shared PDF Standard-14 /Helvetica font dictionary (zero embedded font bytes)."""
    from pypdf.generic import DictionaryObject, NameObject

    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
        NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
    })
    return writer._add_object(font)


def _encode_winansi_pdf_literal(text: str) -> tuple[bytes, float]:
    """Encode text to a WinAnsi PDF literal string (...) and return (token_bytes, width_1000)."""
    out = bytearray(b"(")
    width_1000 = 0.0
    for ch in text:
        try:
            raw = ch.encode("cp1252")
            w = _HELVETICA_CHAR_WIDTHS.get(ch, 556.0)
        except UnicodeEncodeError:
            fallback = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii")
            if not fallback:
                continue
            raw = fallback.encode("cp1252", "ignore")
            w = sum(_HELVETICA_CHAR_WIDTHS.get(c, 556.0) for c in fallback)
        width_1000 += w
        for b in raw:
            if b in (0x28, 0x29, 0x5C):  # ( ) \
                out.append(0x5C)
                out.append(b)
            elif 0x20 <= b <= 0x7E:
                out.append(b)
            else:
                out.extend(f"\\{b:03o}".encode("ascii"))
    out.append(0x29)  # )
    return bytes(out), width_1000


def _ensure_page_font_resource(page, font_ref, prefix: str = "/FMaspPag") -> str:
    """Attach font_ref to page /Resources /Font (cloning shared dicts) and return its resource name."""
    from pypdf.generic import DictionaryObject, IndirectObject, NameObject

    def _inherited(node, key):
        cur, seen = node, set()
        while isinstance(cur, dict) and id(cur) not in seen:
            seen.add(id(cur))
            if key in cur:
                val = cur[key]
                return val.get_object() if hasattr(val, "get_object") else val
            parent = cur.get("/Parent")
            cur = parent.get_object() if hasattr(parent, "get_object") else parent
        return None

    res = _inherited(page, "/Resources")
    res_dict = DictionaryObject(res) if isinstance(res, dict) else DictionaryObject()
    fonts_raw = res_dict.get("/Font")
    fonts_obj = fonts_raw.get_object() if hasattr(fonts_raw, "get_object") else fonts_raw
    fonts_dict = DictionaryObject(fonts_obj) if isinstance(fonts_obj, dict) else DictionaryObject()

    target_id = getattr(font_ref, "idnum", None)
    if target_id is not None:
        for existing_name, existing_ref in fonts_dict.items():
            if isinstance(existing_ref, IndirectObject) and existing_ref.idnum == target_id:
                return str(existing_name)

    idx = 0
    while f"{prefix}{idx}" in fonts_dict:
        idx += 1
    chosen = f"{prefix}{idx}"
    fonts_dict[NameObject(chosen)] = font_ref
    res_dict[NameObject("/Font")] = fonts_dict
    page[NameObject("/Resources")] = res_dict
    return chosen


def _encode_pagination_runs(text: str, font_size: float, *, cjk_char_map=None,
                            cjk_font_refs=None, helv_ref=None):
    """Split text into [(font_ref, pdf_token_bytes), ...] and total width in pt."""
    runs: list[tuple[object, bytes]] = []
    total_w_1000 = 0.0
    cur_ref = None
    cur_is_cid = False
    buf = bytearray()

    def _flush():
        nonlocal cur_ref, cur_is_cid, buf
        if cur_ref is None or not buf:
            return
        if cur_is_cid:
            runs.append((cur_ref, b"<" + bytes(buf).hex().upper().encode("ascii") + b">"))
        else:
            token, _ = _encode_winansi_pdf_literal(buf.decode("utf-8"))
            runs.append((cur_ref, token))
        buf = bytearray()

    for ch in text:
        if cjk_char_map and cjk_font_refs and ch in cjk_char_map:
            slot_idx, cid, w_1000 = cjk_char_map[ch]
            ref = cjk_font_refs[slot_idx]
            if cur_ref is not ref or not cur_is_cid:
                _flush()
                cur_ref = ref
                cur_is_cid = True
            buf.extend(cid.to_bytes(2, "big"))
            total_w_1000 += w_1000
        elif helv_ref is not None:
            if cur_ref is not helv_ref or cur_is_cid:
                _flush()
                cur_ref = helv_ref
                cur_is_cid = False
            try:
                ch.encode("cp1252")
                w_1000 = _HELVETICA_CHAR_WIDTHS.get(ch, 556.0)
                buf.extend(ch.encode("utf-8"))
                total_w_1000 += w_1000
            except UnicodeEncodeError:
                fb = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii")
                if fb:
                    buf.extend(fb.encode("utf-8"))
                    total_w_1000 += sum(_HELVETICA_CHAR_WIDTHS.get(c, 556.0) for c in fb)
    _flush()
    return runs, total_w_1000 * font_size / 1000.0


def _fit_header_text(text: str, max_width_pt: float, font_size: float, *,
                     cjk_char_map=None, cjk_font_refs=None, helv_ref=None):
    """Ensure header text fits within max_width_pt, truncating with an ellipsis if needed."""
    runs, width_pt = _encode_pagination_runs(
        text, font_size, cjk_char_map=cjk_char_map, cjk_font_refs=cjk_font_refs, helv_ref=helv_ref
    )
    if width_pt <= max_width_pt or len(text) <= 4:
        return runs, width_pt
    ellipsis = "…" if (cjk_char_map and "…" in cjk_char_map) or not cjk_char_map else "..."
    trimmed = text
    while len(trimmed) > 4:
        trimmed = trimmed[:-1].rstrip()
        runs, width_pt = _encode_pagination_runs(
            trimmed + ellipsis, font_size,
            cjk_char_map=cjk_char_map, cjk_font_refs=cjk_font_refs, helv_ref=helv_ref,
        )
        if width_pt <= max_width_pt:
            return runs, width_pt
    return runs, width_pt


def stamp_pdf_pagination_artifacts(writer, chapters_page_ranges, *, lang: str = "zh") -> dict[str, int]:
    """Overlay PDF/UA-compliant /Artifact Pagination headers & page numbers with zero font bloat.

    - Page 1 (index 0, cover): untouched (no header, no page number).
    - Frontmatter/TOC pages (1 <= idx < first_body_page): centered lowercase Roman footer.
    - Body pages (idx >= first_body_page): centered Arabic footer + right-aligned chapter
      running header with a subtle top rule.
    - Every drawn graphic and text operator is wrapped in standard
      ``/Artifact <</Type /Pagination /Subtype /Header|Footer>> BDC ... EMC``.
    """
    import zlib
    from pypdf.generic import (ArrayObject, EncodedStreamObject, IndirectObject,
                               NameObject, NumberObject)

    total_pages = len(writer.pages)
    if total_pages == 0 or not chapters_page_ranges:
        return {"stamped_pages": 0, "frontmatter_pages": 0, "body_pages": 0, "reused_fonts": 0}

    normalized_ranges: list[tuple[str, int, int]] = []
    for title, start_idx, end_idx in chapters_page_ranges:
        s = max(0, int(start_idx))
        e = min(total_pages, int(end_idx))
        if s < e:
            normalized_ranges.append((bookmark_plain_text(str(title)), s, e))
    if not normalized_ranges:
        return {"stamped_pages": 0, "frontmatter_pages": 0, "body_pages": 0, "reused_fonts": 0}
    normalized_ranges.sort(key=lambda item: item[1])

    first_body_page = normalized_ranges[0][1]
    page_chapter_title: dict[int, str] = {}
    for title, start_idx, end_idx in normalized_ranges:
        for pno in range(start_idx, end_idx):
            page_chapter_title[pno] = title

    cjk_font_refs = []
    cjk_char_map = {}
    helv_ref = None
    if lang == "zh":
        needed_chars = set("0123456789ivxlcdm …")
        for title, _, _ in normalized_ranges:
            needed_chars.update(title)
        cjk_font_refs, cjk_char_map = _build_embedded_cjk_font_atlas(writer, needed_chars)
        if not cjk_font_refs or (needed_chars - set(cjk_char_map)):
            helv_ref = _make_standard_helvetica_font(writer)
    else:
        helv_ref = _make_standard_helvetica_font(writer)

    # One shared 2-byte "q\n" prefix stream isolates Chrome's top-level bare CTM from our overlay.
    q_comp = zlib.compress(b"q\n", 9)
    q_stream = EncodedStreamObject()
    q_stream._data = q_comp
    q_stream[NameObject("/Filter")] = NameObject("/FlateDecode")
    q_stream[NameObject("/Length")] = NumberObject(len(q_comp))
    q_stream_ref = writer._add_object(q_stream)

    header_size = 8.5
    footer_size = 9.0
    margin_x = 42.52  # 15 mm

    frontmatter_count = 0
    body_count = 0
    for page_idx in range(1, total_pages):
        page = writer.pages[page_idx]
        box = page.mediabox
        page_w = float(box.width)
        page_h = float(box.height)
        x_left = min(margin_x, page_w * 0.15)
        x_right = max(x_left + 40.0, page_w - x_left)
        y_header = page_h - 26.0
        y_rule = page_h - 32.0
        y_footer = 24.0

        ops = bytearray()
        has_existing_contents = page.get_contents() is not None
        if has_existing_contents:
            ops.extend(b"Q\n")
        ops.extend(b"q\n")

        if page_idx < first_body_page:
            footer_text = _to_roman(page_idx)
            header_text = ""
            frontmatter_count += 1
        else:
            footer_text = str(page_idx - first_body_page + 1)
            header_text = page_chapter_title.get(page_idx, "")
            body_count += 1

        if header_text:
            header_runs, header_w = _fit_header_text(
                header_text, x_right - x_left, header_size,
                cjk_char_map=cjk_char_map, cjk_font_refs=cjk_font_refs, helv_ref=helv_ref,
            )
            if header_runs:
                hx = max(x_left, x_right - header_w)
                ops.extend(b"/Artifact <</Type /Pagination /Subtype /Header>> BDC\n")
                ops.extend(b"0.835 0.812 0.761 RG\n0.4 w\n")
                ops.extend(f"{x_left:.2f} {y_rule:.2f} m {x_right:.2f} {y_rule:.2f} l S\n".encode("ascii"))
                ops.extend(b"0.431 0.412 0.373 rg\nBT\n")
                ops.extend(f"1 0 0 1 {hx:.2f} {y_header:.2f} Tm\n".encode("ascii"))
                for ref, token in header_runs:
                    fname = _ensure_page_font_resource(page, ref)
                    ops.extend(f"{fname} {header_size:.1f} Tf\n".encode("ascii"))
                    ops.extend(token + b" Tj\n")
                ops.extend(b"ET\nEMC\n")

        footer_runs, footer_w = _encode_pagination_runs(
            footer_text, footer_size,
            cjk_char_map=cjk_char_map, cjk_font_refs=cjk_font_refs, helv_ref=helv_ref,
        )
        if footer_runs:
            fx = max(x_left, (page_w - footer_w) / 2.0)
            ops.extend(b"/Artifact <</Type /Pagination /Subtype /Footer>> BDC\n")
            ops.extend(b"0.353 0.333 0.302 rg\nBT\n")
            ops.extend(f"1 0 0 1 {fx:.2f} {y_footer:.2f} Tm\n".encode("ascii"))
            for ref, token in footer_runs:
                fname = _ensure_page_font_resource(page, ref)
                ops.extend(f"{fname} {footer_size:.1f} Tf\n".encode("ascii"))
                ops.extend(token + b" Tj\n")
            ops.extend(b"ET\nEMC\n")

        ops.extend(b"Q\n")
        stamp_comp = zlib.compress(bytes(ops), 9)
        stamp_stream = EncodedStreamObject()
        stamp_stream._data = stamp_comp
        stamp_stream[NameObject("/Filter")] = NameObject("/FlateDecode")
        stamp_stream[NameObject("/Length")] = NumberObject(len(stamp_comp))
        stamp_ref = writer._add_object(stamp_stream)

        if has_existing_contents:
            raw_contents = page.raw_get("/Contents")
            resolved = raw_contents.get_object() if isinstance(raw_contents, IndirectObject) else raw_contents
            if isinstance(resolved, ArrayObject):
                orig_refs = list(resolved)
            elif isinstance(raw_contents, IndirectObject):
                orig_refs = [raw_contents]
            else:
                orig_refs = [writer._add_object(raw_contents)]
            page[NameObject("/Contents")] = ArrayObject([q_stream_ref, *orig_refs, stamp_ref])
        else:
            page[NameObject("/Contents")] = stamp_ref

    reused_count = len(cjk_font_refs) + (1 if helv_ref is not None else 0)
    return {
        "stamped_pages": frontmatter_count + body_count,
        "frontmatter_pages": frontmatter_count,
        "body_pages": body_count,
        "reused_fonts": reused_count,
    }


def add_bookmarks(pdf_path, outline, aliases=None, *, input_identity, link_aliases=None,
                  title="麦克风阵列信号处理教程", subject="从入门到工业实践",
                  digest_fn=None, max_pdf_bytes=None):
    """按 outline 写三级大纲（篇 + 节 + 指定子节）并叠加 /Artifact 页眉页码，校验后原子替换 PDF。"""
    active_digest = digest_fn or source_digest
    if not isinstance(input_identity, PDFInputIdentity):
        raise TypeError('bookmarks require a captured PDFInputIdentity')
    if active_digest() != input_identity.source_digest:
        raise ValueError('publication sources changed before PDF post-processing')
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as e:
        raise SystemExit("缺少 pypdf，无法写入并校验书签") from e
    reader = PdfReader(str(pdf_path))
    if PDFInputIdentity.from_metadata(reader.metadata or {}) != input_identity:
        raise ValueError('bookmarks cannot relabel a PDF from another HTML input')
    # Chrome 的 PDF 页面含结构标签；append(reader) 会丢掉文档根的
    # StructTreeRoot 和每页的 StructParents。完整克隆后再追加书签。
    writer = PdfWriter(clone_from=reader)
    writer.add_metadata({
        "/Title": title,
        "/Subject": subject,
        "/Creator": "scripts/build_pdf.py",
        **input_identity.metadata(),
    })
    from pypdf.generic import NameObject, TextStringObject
    writer._root_object.update({NameObject("/Lang"): TextStringObject("zh-CN")})
    if aliases is not None:
        add_pdf_named_aliases(reader, writer, aliases)
    normalize_pdf_semantics(writer, outline, {**(link_aliases or {}), **(aliases or {})})
    n_ch, n_sec, n_subsec = 0, 0, 0
    chapter_starts = []

    def add_heading(title, heading_id, parent=None):
        from pypdf.generic import Fit
        destination = heading_destination(reader, heading_id)
        target = destination.dest_array
        page_num = reader.get_destination_page_number(destination)
        return (
            writer.add_outline_item(
                bookmark_plain_text(title), page_num,
                parent=parent, fit=Fit(str(target[1]), tuple(target[2:]))),
            page_num,
        )

    for label, cid, secs in outline:
        parent, start_page = add_heading(label, cid)
        chapter_starts.append((bookmark_plain_text(label), start_page))
        n_ch += 1
        for title, sid, subsecs in secs:
            section_parent, _ = add_heading(title, sid, parent)
            n_sec += 1
            for subtitle, subid in subsecs:
                add_heading(subtitle, subid, section_parent)
                n_subsec += 1
    expected_secs = sum(len(secs) for _, _, secs in outline)
    expected_subsecs = sum(len(subsecs) for _, _, secs in outline
                           for _title, _sid, subsecs in secs)
    if (n_ch != len(outline) or n_sec != expected_secs
            or n_subsec != expected_subsecs):
        raise SystemExit(
            f"书签不完整：篇 {n_ch}/{len(outline)}，节 {n_sec}/{expected_secs}，"
            f"子节 {n_subsec}/{expected_subsecs}")
    total_pages = len(writer.pages)
    chapters_page_ranges = [
        (
            title,
            start_page,
            chapter_starts[idx + 1][1] if idx + 1 < len(chapter_starts) else total_pages,
        )
        for idx, (title, start_page) in enumerate(chapter_starts)
    ]
    pagination_stats = stamp_pdf_pagination_artifacts(writer, chapters_page_ranges, lang="zh")
    fd, tmp_name = tempfile.mkstemp(prefix="bookmarked-", suffix=".pdf", dir=pdf_path.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        with open(tmp_path, "wb") as f:
            write_pdf_with_object_streams(writer, f)
        tagged = PdfReader(str(tmp_path))
        validate_pdf_structure_tags(tagged)
        if PDFInputIdentity.from_metadata(tagged.metadata or {}) != input_identity:
            raise SystemExit('PDF 后处理未保留实际 HTML 输入身份')
        if aliases is not None:
            validate_pdf_named_aliases(tagged, aliases)
        if active_digest() != input_identity.source_digest:
            raise ValueError('publication sources changed during PDF post-processing')
        if max_pdf_bytes is not None and tmp_path.stat().st_size >= max_pdf_bytes:
            sz_mib = tmp_path.stat().st_size / (1024 * 1024)
            lim_mib = max_pdf_bytes / (1024 * 1024)
            raise SystemExit(f"PDF 体积超限：{sz_mib:.2f} MiB >= {lim_mib:.0f} MiB")
        os.replace(tmp_path, pdf_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    print(
        f"书签写入：{n_ch}/{len(outline)} 篇，{n_sec} 节，{n_subsec} 子节；"
        f"页眉页码 /Artifact：{pagination_stats['stamped_pages']} 页"
        f"（目录 {pagination_stats['frontmatter_pages']} + 正文 {pagination_stats['body_pages']}）"
    )
    return n_ch, n_sec, n_subsec


def find_chrome():
    default = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    chrome = os.environ.get("CHROME_BIN", default)
    if not Path(chrome).exists():
        found = (shutil.which("google-chrome") or shutil.which("chromium")
                 or shutil.which("chrome"))
        if found:
            chrome = found
    return chrome


def contains_unrendered_math(text):
    """检测 PDF 文本层里常见的未渲染 TeX 痕迹。"""
    return bool(
        "$" in text
        or "MathJax" in text
        or re.search(
            r"\\(?:begin|end|left|right|tag|text|quad|qquad|frac|dfrac|tfrac|"
            r"sqrt|mathbf|mathrm|mathbb|mathcal|operatorname|sum|prod|int|"
            r"cdot|times|leq|geq|alpha|beta|gamma|theta|lambda|mu|sigma|omega|"
            r"varepsilon)(?![A-Za-z])",
            text,
        )
    )


def pdf_marked_true(reader):
    """Require a parsed PDF boolean true, rather than Python object truthiness."""
    from pypdf.generic import BooleanObject, DictionaryObject
    mark_info = reader.trailer['/Root'].get('/MarkInfo')
    if mark_info is None or not hasattr(mark_info, 'get_object'):
        return False
    mark_info = mark_info.get_object()
    if not isinstance(mark_info, DictionaryObject):
        return False
    marked = mark_info.get('/Marked')
    if marked is not None and hasattr(marked, 'get_object'):
        marked = marked.get_object()
    return isinstance(marked, BooleanObject) and marked.value is True


def validate_pdf_structure_tags(reader):
    """确认 Chrome 结构树在加书签前后均存在；不等同 PDF/UA 验证。"""
    root = reader.trailer["/Root"]
    if not pdf_marked_true(reader):
        raise SystemExit("PDF 缺少 /MarkInfo /Marked；不能验收结构标签")
    tree = root.get("/StructTreeRoot")
    if not tree:
        raise SystemExit("PDF 缺少 /StructTreeRoot；不能验收结构标签")
    structure = tree.get_object()
    if not structure.get("/K") or not structure.get("/ParentTree"):
        raise SystemExit("PDF 结构树缺少内容或父树；不能验收标签关系")
    if not any("/StructParents" in page for page in reader.pages):
        raise SystemExit("PDF 页面缺少 /StructParents；结构树未连接到页面")


def validate_pdf_text_codepoints(text):
    """与发布门禁相同地拒绝 CJK 部首错误映射，不修改提取文本或 PDF。"""
    radicals = re.findall(r"[\u2e80-\u2eff\u2f00-\u2fdf]", text)
    if radicals:
        codes = sorted({f"U+{ord(character):04X}" for character in radicals})
        raise SystemExit(f"PDF 文本层含部首类错误码位：{codes}；请检查字体回退与 ToUnicode")


def validate_pdf_math_example(text, type3_glyph_counts):
    """Reject a print with missing MathJax glyph fonts on the AEC hand example.

    Chrome embeds CHTML WOFF glyphs as Type3 fonts without usable ToUnicode,
    so successful formulas may *not* appear in extracted text. The canary page
    must instead contain both populated math font subsets. We also separately
    reject raw TeX and inspect the rendered page during release QA.
    """

    start = text.find("不提前舍入时，上例的精确分数")
    end = text.find("分区块频域卡尔曼滤波", start)
    if start < 0 or end < 0:
        raise SystemExit("PDF 数学字形探针的正文边界缺失；不能验收公式")
    if len(type3_glyph_counts) < 2 or sum(type3_glyph_counts) < 150:
        raise SystemExit(
            f"PDF 数学字形探针的字形子集不完整：{type3_glyph_counts}；"
            "疑似 MathJax 字体尚未就绪，保留原发布件"
        )


def _collect_body_scale_samples(reader):
    samples = []
    for page_number, page in enumerate(reader.pages, 1):
        def inspect(text, cm, tm, _font, font_size):
            # 长中文正文排除数学上下标、图像、旋转标签及其他字号。
            if (abs(font_size - 16) < 0.01 and
                    len(re.findall(r"[\u4e00-\u9fff]", text)) >= 8 and
                    abs(cm[1]) < 1e-6 and abs(tm[1]) < 1e-6):
                samples.append((page_number, abs(cm[0] * tm[0])))
        page.extract_text(visitor_text=inspect)
    return samples


def validate_pdf_body_scale(reader, samples=None):
    """拒绝 Chrome 因过宽内容而缩小整书；CSS 正文固定为 16 px。"""
    if samples is None:
        samples = _collect_body_scale_samples(reader)
    if not samples:
        raise SystemExit("PDF 缺少可检查缩放比例的 16 px 中文正文，不能确认打印尺度")
    # CSS 96 px/in 到 PDF 72 pt/in 正常为 0.75；仅为浮点取整留少量余地。
    too_small = [(page, round(scale, 4)) for page, scale in samples if scale < 0.74]
    if too_small:
        raise SystemExit(f"PDF 正文被额外缩小（正常 px→pt 比例为 0.75）：{too_small[:5]}；请检查过宽公式或表格")


def print_pdf(combined, pdf, timeout_min_pages=100, *, input_identity,
              end_marker="全书完", check_aec_math_probe=True, digest_fn=None):
    active_digest = digest_fn or source_digest
    if not isinstance(input_identity, PDFInputIdentity):
        raise TypeError('printing requires a captured PDFInputIdentity')
    require_unchanged_pdf_input(input_identity, combined, active_digest)
    captured_html = combined.read_bytes()
    chrome = find_chrome()
    if not Path(chrome).exists():
        raise SystemExit(f"找不到 Chrome：{chrome}")
    fd, tmp_name = tempfile.mkstemp(prefix="printed-", suffix=".pdf", dir=pdf.parent)
    os.close(fd)
    tmp_pdf = Path(tmp_name)
    tmp_pdf.unlink()
    completed_by_stability = False
    log_text = ""
    try:
        with tempfile.TemporaryDirectory() as udd, tempfile.TemporaryFile(mode="w+") as log:
            proc = subprocess.Popen(
                [chrome, "--headless", "--disable-gpu", "--no-sandbox",
                 "--allow-file-access-from-files",
                 f"--user-data-dir={udd}", "--timeout=600000",
                 "--virtual-time-budget=60000",
                 "--export-tagged-pdf", f"--print-to-pdf={tmp_pdf}",
                 "--no-pdf-header-footer",
                 combined.as_uri()], stdout=log, stderr=subprocess.STDOUT, text=True)
            deadline, last_size, stable_since = time.time() + 900, -1, None
            while time.time() < deadline:
                if proc.poll() is not None:
                    break
                if tmp_pdf.exists():
                    sz = tmp_pdf.stat().st_size
                    now = time.time()
                    if sz == last_size and sz > 64 * 1024:
                        if stable_since is not None and now - stable_since > 15:
                            completed_by_stability = True
                            break
                    else:
                        last_size, stable_since = sz, now
                time.sleep(5)
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            log.seek(0)
            log_text = log.read()[-1000:]
            if proc.returncode not in (0, None) and not completed_by_stability:
                raise SystemExit(f"Chrome 打印失败（退出码 {proc.returncode}）\n{log_text}")
        if not tmp_pdf.exists():
            raise SystemExit(f"PDF 生成失败\n{log_text}")
        print(log_text)
        print("generated", tmp_pdf, tmp_pdf.stat().st_size // 1024 // 1024, "MB")
        try:
            from pypdf import PdfReader, PdfWriter
            raw_reader = PdfReader(str(tmp_pdf))
            # Fast-fail on Chrome whole-document shrink-to-fit before 40k-formula semantic tagging.
            validate_pdf_body_scale(raw_reader)
            writer = PdfWriter(clone_from=raw_reader)
            require_unchanged_pdf_input(input_identity, combined, active_digest)
            tag_pdf_formulas(writer, pdf_math_sources(captured_html.decode('utf-8')))
            writer.add_metadata(input_identity.metadata())
            writer._resolve_links()
            preserve_pdf_float_values(writer)
            with tmp_pdf.open("wb") as stream:
                writer.write(stream)
            reader = PdfReader(str(tmp_pdf))
            validate_pdf_structure_tags(reader)
            if PDFInputIdentity.from_metadata(reader.metadata or {}) != input_identity:
                raise ValueError('PDF 打印后丢失实际 HTML 输入身份')
            npages = len(reader.pages)
            page_texts = []
            scale_samples = []
            for page_number, page in enumerate(reader.pages, 1):
                def _visit_scale(text, cm, tm, _font, font_size, _pno=page_number):
                    if (abs(font_size - 16) < 0.01 and
                            len(re.findall(r"[\u4e00-\u9fff]", text)) >= 8 and
                            abs(cm[1]) < 1e-6 and abs(tm[1]) < 1e-6):
                        scale_samples.append((_pno, abs(cm[0] * tm[0])))
                page_texts.append(page.extract_text(visitor_text=_visit_scale) or "")
            last_text = page_texts[-1]
        except Exception as e:
            raise SystemExit(f"PDF 校验失败（可能被截断）：{e}")
        print("pages:", npages)
        if npages < timeout_min_pages:
            raise SystemExit(f"PDF 页数异常（{npages} 页），疑似截断")
        if end_marker not in last_text:
            raise SystemExit(f"PDF 末页未检测到固定结束标记（{end_marker}），疑似截断")
        raw_math_pages = [(i + 1, page_text) for i, page_text in enumerate(page_texts)
                          if contains_unrendered_math(page_text)]
        if raw_math_pages:
            samples = [f"p{number}: " + " | ".join(
                line for line in page_text.splitlines() if contains_unrendered_math(line))
                for number, page_text in raw_math_pages[:5]]
            raise SystemExit("PDF 文本层含未渲染的公式源码；保留原发布件\n" + "\n".join(samples))
        if check_aec_math_probe:
            # 2.0 卷一与合订本正文探针边界（同时兼容 1.0 历史边界）
            probe_pairs = [
                ("算例 6-1：两抽头 NLMS 四步收敛口算", "分区块频域自适应滤波"),
                ("不提前舍入时，上例的精确分数", "分区块频域卡尔曼滤波"),
            ]
            all_text = "\n".join(page_texts)
            probe_ok = False
            for start_marker, stop_marker in probe_pairs:
                start = all_text.find(start_marker)
                if start >= 0 and all_text.find(stop_marker, start) >= 0:
                    probe_ok = True
                    break
            if not probe_ok:
                raise SystemExit("PDF 数学字形探针的正文边界缺失；不能验收公式")
        validate_pdf_text_codepoints("\n".join(page_texts))
        validate_pdf_body_scale(reader, samples=scale_samples)
        require_unchanged_pdf_input(input_identity, combined, active_digest)
        os.replace(tmp_pdf, pdf)
    finally:
        tmp_pdf.unlink(missing_ok=True)
    print("saved", pdf, pdf.stat().st_size // 1024 // 1024, "MB")
    return npages


def _expected_figures():
    """Load the explicit published figure catalog dynamically."""
    try:
        from scripts.quality_check import EXPECTED_FIGURES
    except ModuleNotFoundError:
        from quality_check import EXPECTED_FIGURES
    return EXPECTED_FIGURES


def _expected_figure_catalog():
    """Load the explicit published Chinese figure catalog and room-results figure."""
    try:
        from scripts.quality_check import EXPECTED_FIGURES, ROOM_RESULTS_FIGURE_ZH
    except ModuleNotFoundError:
        from quality_check import EXPECTED_FIGURES, ROOM_RESULTS_FIGURE_ZH
    return EXPECTED_FIGURES, ROOM_RESULTS_FIGURE_ZH


def check_figures():
    """合订前检查：正文与四层文档引用的图必须存在、非空，且全盘覆盖全部编号图与房间图。"""
    expected_figures, room_fig = _expected_figure_catalog()
    expected_all = set(expected_figures) | {room_fig}
    missing = []
    refs = set()
    for fname, _ in CHAPTERS:
        md = (SRC / fname).read_text(encoding="utf-8")
        for m in re.finditer(r"\.\./figures/([^\")\s#]+)", md):
            fig_name = m.group(1)
            refs.add(fig_name)
            path = ROOT / "figures" / fig_name
            if not path.exists() or path.stat().st_size == 0:
                missing.append(f"{fname}: {fig_name}")
    if not refs.issubset(expected_all):
        unknown = sorted(refs - expected_all)
        raise SystemExit(f"正文引用了未登记图片：{unknown}")

    all_refs = set(refs)
    for rel_dir in ("deep-dives", "solutions", "micro_toys", "ecosystem"):
        base_dir = ROOT / rel_dir
        if not base_dir.is_dir():
            continue
        for md_path in sorted(base_dir.rglob("*.md")):
            md = md_path.read_text(encoding="utf-8")
            rel_md = md_path.relative_to(ROOT).as_posix()
            for m in re.finditer(r"(?:(?:\.\./)+|\./)?figures/([^\")\s#]+)", md):
                fig_name = m.group(1)
                all_refs.add(fig_name)
                path = ROOT / "figures" / fig_name
                if not path.exists() or path.stat().st_size == 0:
                    missing.append(f"{rel_md}: {fig_name}")

    for fig_name in sorted(expected_all):
        path = ROOT / "figures" / fig_name
        if not path.exists() or path.stat().st_size == 0:
            missing.append(f"figures/{fig_name}")

    if missing:
        raise SystemExit("缺图，中止：\n" + "\n".join(sorted(set(missing))))
    if not all_refs.issubset(expected_all):
        unknown_all = sorted(all_refs - expected_all)
        raise SystemExit(f"跨层文档引用了未登记图片：{unknown_all}")
    uncovered = sorted(expected_all - all_refs)
    if uncovered:
        raise SystemExit(f"存在未被任何层引用的出版图片（{len(uncovered)} 张）：{uncovered}")
    print(
        f"图片检查通过（正文 {len(CHAPTERS)} 篇引用 {len(refs)} 张，"
        f"全书四层共覆盖 {len(all_refs)} 张，含 {len(expected_figures)} 张编号图 + 房间图）"
    )


def outline_from_html(html):
    """从合订 HTML 还原篇、节与指定子节，供 --pdf-only 使用。"""
    outline = []
    blocks = re.findall(
        r'<div class="chap" id="(ch-\d+|sol-[a-z0-9_-]+)"><h1>(.*?)</h1>(.*?)(?=<div class="chap"|</body>)',
        html, flags=re.S)
    for cid, label, body in blocks:
        secs = []
        include_third = cid in PDF_THIRD_LEVEL_CHAPTER_IDS or cid.startswith("sol-")
        for match in re.finditer(r'<h([23])([^>]*)>(.*?)</h\1>', body, flags=re.S):
            level, attrs, title = int(match.group(1)), match.group(2), match.group(3)
            id_match = re.search(r'\bid="([^"]+)"', attrs)
            if not id_match:
                continue
            heading_id = id_match.group(1)
            if level == 2:
                secs.append((plain_text(title), heading_id, []))
            elif include_third and secs:
                secs[-1][2].append((plain_text(title), heading_id))
        outline.append((plain_text(label), cid, secs))
    return outline


def digest_from_html(html):
    match = re.search(r"源文件 sha256 ([0-9a-f]{12})", html)
    return match.group(1) if match else None


def validate_pdf_links(pdf_path):
    """发布件不得含构建机本地路径。"""
    from pypdf import PdfReader
    bad = []
    for page_no, page in enumerate(PdfReader(str(pdf_path)).pages, 1):
        for ref in page.get("/Annots", []):
            obj = ref.get_object()
            action = obj.get("/A")
            uri = str(action.get("/URI")) if action and action.get("/URI") else ""
            if uri.startswith("file:"):
                bad.append((page_no, uri))
    if bad:
        sample = "\n".join(f"p{p}: {u}" for p, u in bad[:5])
        raise SystemExit(f"PDF 含 {len(bad)} 个本地 file:// 链接：\n{sample}")


def _build_single_volume(volume_num: int, args, out_dir: Path) -> None:
    spec = VOLUME_SPECS[volume_num]
    combined = out_dir / f"combined-vol{volume_num}.html"
    pdf = out_dir / f"microphone-array-tutorial-vol{volume_num}.pdf"
    digest_fn = lambda: source_digest_volume(volume_num)
    builder_fn = lambda day: build_volume_html(volume_num, day)
    min_pages = args.min_pages if args.min_pages is not None else 10
    outline = None
    tmp_html = None
    tmp_pdf = None
    try:
        before = digest_fn()
        if not args.pdf_only:
            check_volume_figures(volume_num)
            page, outline = builder_fn(args.build_date)
            assert_no_details_in_pdf_html(page)
            html_bytes = page.encode("utf-8")
        else:
            html_bytes = combined.read_bytes()
            assert_no_details_in_pdf_html(html_bytes.decode("utf-8"))
        identity = verify_canonical_html_input(html_bytes, builder_fn, digest_fn)
        if before != identity.source_digest:
            raise ValueError("publication sources changed while collecting volume HTML")
        fd, tmp_name = tempfile.mkstemp(prefix=f"combined-vol{volume_num}-", suffix=".html", dir=out_dir)
        os.close(fd)
        tmp_html = Path(tmp_name)
        tmp_html.write_bytes(html_bytes)
        require_unchanged_pdf_input(identity, tmp_html, digest_fn)
        if args.html_only:
            build_site.publish_files([(tmp_html, combined)])
            print("saved", combined, f"(vol{volume_num}, html only)")
            return
        if args.pdf_only:
            html = html_bytes.decode("utf-8")
            outline = outline_from_html(html)
        fd, tmp_name = tempfile.mkstemp(prefix=f"validated-vol{volume_num}-", suffix=".pdf", dir=out_dir)
        os.close(fd)
        tmp_pdf = Path(tmp_name)
        print_pdf(
            tmp_html,
            tmp_pdf,
            min_pages,
            input_identity=identity,
            end_marker=spec["end_marker_zh"],
            check_aec_math_probe=(volume_num == 1),
            digest_fn=digest_fn,
        )
        require_unchanged_pdf_input(identity, tmp_html, digest_fn)
        if not args.no_bookmarks:
            vol_entries = resolve_volume_entries(volume_num, english=False)
            vol_chapters = {e["name"] for e in vol_entries if e["kind"] == "chapter"}
            add_bookmarks(
                tmp_pdf,
                outline,
                pdf_alias_targets(vol_chapters),
                input_identity=identity,
                link_aliases=pdf_heading_link_aliases(html_bytes.decode("utf-8"), outline),
                title=spec["title_zh"],
                subject=spec["subtitle_zh"],
                digest_fn=digest_fn,
                max_pdf_bytes=MAX_VOLUME_PDF_BYTES,
            )
        else:
            if tmp_pdf.stat().st_size >= MAX_VOLUME_PDF_BYTES:
                sz_mib = tmp_pdf.stat().st_size / (1024 * 1024)
                raise SystemExit(f"卷 {volume_num} PDF 体积超限：{sz_mib:.2f} MiB >= 25 MiB")
        require_unchanged_pdf_input(identity, tmp_html, digest_fn)
        if args.pdf_only and combined.read_bytes() != html_bytes:
            raise ValueError("volume combined HTML changed after capture")
        validate_pdf_links(tmp_pdf)
        from pypdf import PdfReader
        if PDFInputIdentity.from_metadata(PdfReader(tmp_pdf).metadata or {}) != identity:
            raise ValueError("Volume PDF lost the identity of its actual HTML input")
        replacements = [] if args.pdf_only else [(tmp_html, combined)]
        replacements.append((tmp_pdf, pdf))
        build_site.publish_files(replacements)
        os.chmod(pdf, 0o644)
        print("saved", pdf, f"({pdf.stat().st_size / (1024 * 1024):.2f} MiB)")
    finally:
        if tmp_html is not None:
            tmp_html.unlink(missing_ok=True)
        if tmp_pdf is not None:
            tmp_pdf.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="合订本与三卷精装构建：chapters/ → dist HTML → dist PDF")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--html-only", action="store_true", help="只合 HTML，不调 Chrome")
    mode.add_argument("--pdf-only", action="store_true", help="只打印（复用现有 HTML）+ 写书签")
    ap.add_argument("--no-bookmarks", action="store_true", help="跳过书签写入")
    ap.add_argument("--min-pages", type=int, default=None, help="PDF 页数下限（合订本默认 100，分卷默认 10）")
    ap.add_argument("--build-date", help="封面构建日期 YYYY-MM-DD；也可设置 SOURCE_DATE_EPOCH")
    ap.add_argument("--volumes", action="store_true", help="启用三卷精装出版模式（vol1/vol2/vol3）")
    ap.add_argument("--volume", choices=("1", "2", "3", "all"), default=None,
                    help="指定分卷构建（1/2/3/all；指定此参数时自动启用分卷模式）")
    ap.add_argument("--out-dir", default=None, help="输出目录（默认 dist/）")
    args = ap.parse_args(argv)
    check_mathjax_assets()
    out_dir = Path(args.out_dir) if args.out_dir else OUT
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.volumes or args.volume is not None:
        selected_volumes = [1, 2, 3] if args.volume in (None, "all") else [int(args.volume)]
        try:
            for vol_num in selected_volumes:
                _build_single_volume(vol_num, args, out_dir)
        except (ValueError, TypeError, OSError) as error:
            raise SystemExit(f"分卷 PDF 输入或发布核验失败：{error}") from error
        return

    min_pages = args.min_pages if args.min_pages is not None else 100
    combined = out_dir / "combined.html"
    pdf = out_dir / "microphone-array-tutorial.pdf"
    outline = None
    tmp_html = None
    tmp_pdf = None
    try:
        before = source_digest()
        if not args.pdf_only:
            check_figures()
            page, outline = build_html(args.build_date)
            assert_no_details_in_pdf_html(page)
            html_bytes = page.encode('utf-8')
        else:
            html_bytes = combined.read_bytes()
            assert_no_details_in_pdf_html(html_bytes.decode('utf-8'))
        identity = verify_canonical_html_input(html_bytes, build_html, source_digest)
        if before != identity.source_digest:
            raise ValueError('publication sources changed while collecting HTML')
        fd, tmp_name = tempfile.mkstemp(prefix="combined-", suffix=".html", dir=out_dir)
        os.close(fd)
        tmp_html = Path(tmp_name)
        tmp_html.write_bytes(html_bytes)
        require_unchanged_pdf_input(identity, tmp_html, source_digest)
        if args.html_only:
            build_site.publish_files([(tmp_html, combined)])
            print("saved", combined, "html only, skip printing")
            return
        if args.pdf_only:
            html = html_bytes.decode('utf-8')
            outline = outline_from_html(html)
            subsec_count = sum(len(subsecs) for _, _, secs in outline
                               for _title, _sid, subsecs in secs)
            print(f"--pdf-only：从 HTML 反推 {len(outline)} 篇、"
                  f"{sum(len(s) for _, _, s in outline)} 节、{subsec_count} 子节")
        fd, tmp_name = tempfile.mkstemp(prefix="validated-", suffix=".pdf", dir=out_dir)
        os.close(fd)
        tmp_pdf = Path(tmp_name)
        # 临时 HTML 与正式 HTML 同目录，图片相对路径保持一致。
        print_pdf(tmp_html, tmp_pdf, min_pages, input_identity=identity)
        require_unchanged_pdf_input(identity, tmp_html, source_digest)
        if not args.no_bookmarks:
            add_bookmarks(tmp_pdf, outline, pdf_alias_targets(), input_identity=identity,
                          link_aliases=pdf_heading_link_aliases(html_bytes.decode("utf-8"), outline),
                          max_pdf_bytes=MAX_MONOGRAPH_PDF_BYTES)
        require_unchanged_pdf_input(identity, tmp_html, source_digest)
        if args.pdf_only and combined.read_bytes() != html_bytes:
            raise ValueError('combined.html changed after the private print snapshot was captured')
        validate_pdf_links(tmp_pdf)
        from pypdf import PdfReader
        if PDFInputIdentity.from_metadata(PdfReader(tmp_pdf).metadata or {}) != identity:
            raise ValueError('PDF lost the identity of its actual HTML input')
        replacements = [] if args.pdf_only else [(tmp_html, combined)]
        replacements.append((tmp_pdf, pdf))
        require_unchanged_pdf_input(identity, tmp_html, source_digest)
        if args.pdf_only and combined.read_bytes() != html_bytes:
            raise ValueError('combined.html changed during final PDF validation')
        build_site.publish_files(replacements)
        os.chmod(pdf, 0o644)
        print("saved", pdf)
    except (ValueError, TypeError, OSError) as error:
        raise SystemExit(f'PDF 输入或发布核验失败：{error}') from error
    finally:
        if tmp_html is not None:
            tmp_html.unlink(missing_ok=True)
        if tmp_pdf is not None:
            tmp_pdf.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
