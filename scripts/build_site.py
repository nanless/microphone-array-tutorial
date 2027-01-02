#!/usr/bin/env python3
"""把 chapters/ 21 篇及 codes/chapters/ch00/research/ 7 篇 Markdown 建成静态站。

用法（报告根目录）：
    .venv/bin/python scripts/build_site.py

产物：site/index.html（首页）+ site/00a..18_*.html（20 篇正文/专题/附录），
另有 site/research/index.html 和 6 篇独立研究页、主清单 109 个与独立实验合成 WAV，
以及 4 个真实录音/派生 WAV；源码按章保存，发布 URL 保持原样。
左侧边栏 = 首页 + 20 篇 + 每篇的二级及以下小节锚点，顶部面包屑，
文末上一篇/下一篇（首页不输出该盒）。图片直接引用 ../figures/（不复制）。
数学公式使用仓库内置的本地离线 MathJax 3.2.2（`tex-svg.js`），不依赖外部 CDN。
"""
import os
import posixpath
import sys
import re
import tempfile
import hashlib
import json
import shutil
from html import escape, unescape
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote, urlsplit, urlunsplit

try:
    from scripts.build_markdown_helpers import (ALLOWED_LINK_SCHEMES, protect_code,
        restore_code, validate_url_schemes, render_markdown, parsed_markdown_headings,
        map_table_cell_text, shield_math)
    from scripts.code_layout import MAIN_AUDIO_GROUP_CHAPTER, main_audio_manifest_path, main_audio_path
    from scripts.chapter_identity import LEGACY_HTML_ROUTES, inject_exercise_aliases
except ModuleNotFoundError:  # direct ``python scripts/build_site.py``
    from build_markdown_helpers import (ALLOWED_LINK_SCHEMES, protect_code,
        restore_code, validate_url_schemes, render_markdown, parsed_markdown_headings,
        map_table_cell_text, shield_math)
    from code_layout import MAIN_AUDIO_GROUP_CHAPTER, main_audio_manifest_path, main_audio_path
    from chapter_identity import LEGACY_HTML_ROUTES, inject_exercise_aliases

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from codes.chapters.ch00.io_contracts import (
    validate_parent_chain, validate_asset_directory, strict_json_loads,
)
SRC = ROOT / "chapters"
SRC_EN = ROOT / "chapters_en"
OUT = ROOT / "site"
PUBLISHED_PAGES_BASE = "https://nanless.github.io/microphone-array-tutorial/"
CODE_CHAPTERS = ROOT / "codes" / "chapters"
RESEARCH_ROOT = CODE_CHAPTERS / "ch00" / "research"
RESEARCH_EN_ROOT = CODE_CHAPTERS / "ch00" / "research_en"
INLINE_LAYOUT_PATH = ROOT / "scripts" / "inline_layout.js"
REAL_AUDIO_ROOT = CODE_CHAPTERS / "ch02" / "real_audio"
ROOM_AUDIO_ROOT = CODE_CHAPTERS / "appendix_b" / "room_audio"
MOVING_AUDIO_ROOT = CODE_CHAPTERS / "ch09" / "moving_audio"
TRACKING_AUDIO_ROOT = CODE_CHAPTERS / "ch09" / "tracking_audio"
GSS_AUDIO_ROOT = CODE_CHAPTERS / "ch08" / "gss_audio"
BINAURAL_AUDIO_ROOT = CODE_CHAPTERS / "ch01" / "binaural_audio"
SPECTRAL_AUDIO_ROOT = CODE_CHAPTERS / "ch01" / "spectral_audio"
SPECTRAL_AUDIO_WAVS = {'flat_source.wav', 'flat_stereo.wav', 'tilted_source.wav', 'tilted_stereo.wav'}
STFT_AUDIO_ROOT = CODE_CHAPTERS / "ch02" / "stft_audio"
REFLECTION_AUDIO_ROOT = CODE_CHAPTERS / 'ch04' / 'reflection_audio'
REFLECTION_AUDIO_WAVS = {'reflection_reference.wav', 'reflection_direct.wav', 'reflection_component.wav', 'reflection_mixed.wav'}
BASELINE_AUDIO_ROOT = CODE_CHAPTERS / 'ch03' / 'baseline_audio'
BASELINE_AUDIO_WAVS = {'baseline_source.wav', 'baseline_train_px.wav', 'baseline_train_nx.wav',
                       'baseline_train_py.wav', 'baseline_train_pz.wav', 'baseline_heldout.wav'}
SWEEP_AUDIO_ROOT = CODE_CHAPTERS / 'ch02' / 'sweep_audio'
SWEEP_AUDIO_WAVS = {'sweep_source.wav', 'sweep_complete.wav', 'sweep_noisy.wav', 'sweep_cut.wav'}
PHASE_AUDIO_ROOT = CODE_CHAPTERS / "ch05" / "phase_audio"
BINAURAL_BEAMFORMING_ROOT = CODE_CHAPTERS / "ch05" / "binaural_beamforming_audio"
BINAURAL_BEAMFORMING_WAVS = {f"binaural_{r}.wav" for r in ("input", "bmvdr", "blcmv", "null")}
PHASE_AUDIO_WAVS = {"phase_reference.wav", "phase_flip.wav", "phase_quadrature.wav"}
DERIVATIVE_AUDIO_ROOT = CODE_CHAPTERS / "ch05" / "derivative_audio"
APA_AUDIO_ROOT = CODE_CHAPTERS / "ch06" / "apa_audio"
REFERENCE_AUDIO_ROOT = CODE_CHAPTERS / "ch06" / "reference_audio"
REFERENCE_AUDIO_WAVS = {"reference_" + name + ".wav" for name in
                        ("early", "late", "echo", "early_residual",
                         "wrong_gain_residual", "late_residual")}
DELAY_AUDIO_ROOT = CODE_CHAPTERS / "ch07" / "delay_audio"
DELAY_AUDIO_WAVS = {"delay_" + name + ".wav" for name in
                    ("reference", "array", "common_history", "aligned_history",
                     "common_residual", "aligned_residual")}
MINT_AUDIO_ROOT = CODE_CHAPTERS / "ch07" / "mint_audio"
MASK_AUDIO_ROOT = CODE_CHAPTERS / "ch08" / "mask_audio"
CSS_AUDIO_ROOT = CODE_CHAPTERS / "ch08" / "css_audio"
CSS_AUDIO_WAVS = {"css_" + name + ".wav" for name in
                  ("reference", "naive", "polarity", "corrected")}
SCENARIO_AUDIO_ROOT = CODE_CHAPTERS / "ch11" / "scenario_audio"
WEIGHTED_AUDIO_ROOT = CODE_CHAPTERS / "appendix_a" / "weighted_audio"
RESPONSE_AUDIO_ROOT = CODE_CHAPTERS / "appendix_b" / "response_audio"
IMAGING_AUDIO_ROOT = CODE_CHAPTERS / "ch12" / "imaging_audio"
DISTRIBUTED_AUDIO_ROOT = CODE_CHAPTERS / "ch13" / "distributed_audio"
DISTRIBUTED_AUDIO_WAVS = {
    name + ".wav" for name in (
        "reference_node1", "reference_node2", "array_white", "array_correlated",
        "local_node1", "central_white", "compressed_white", "central_correlated",
        "compressed_correlated", "stale_correlated", "central_node2_correlated",
        "remote_scalar_white", "transport_pcm16_white", "clock_misaligned_white",
        "clock_linear_corrected_white", "packet_zerofill_white", "packet_local_fallback_white",
    )
}
WEARABLE_AUDIO_ROOT = CODE_CHAPTERS / "ch14" / "wearable_audio"
WEARABLE_AUDIO_WAVS = {
    "wearable_clean_ref.wav", "wearable_air_wind_2ch.wav",
    "wearable_inear_occluded.wav", "wearable_inear_equalized.wav",
    "wearable_fused_output.wav", "wearable_hearthrough_comb.wav",
}
TSE_AUDIO_ROOT = CODE_CHAPTERS / "ch15" / "tse_audio"
TSE_AUDIO_WAVS = {
    "tse_near_target_ref.wav", "tse_far_interferer_ref.wav",
    "tse_array_3ch.wav", "tse_farfield_dsb.wav",
    "tse_bubble_d10cm.wav", "tse_bubble_d2cm_illcond.wav",
}
IMAGING_AUDIO_WAVS = {"source_1.wav", "source_2_phase_code.wav", "source_2_coherent.wav",
                     "array_phase_code.wav", "array_coherent.wav"}
RESPONSE_AUDIO_WAVS = {"response_" + name + ".wav" for name in
                       ("source", "reflection_a", "reflection_b", "full_a", "full_b")}
WEIGHTED_AUDIO_WAVS = {"weighted_" + name + ".wav" for name in
                       ("target", "array", "ols", "gls", "reversed")}
SCENARIO_AUDIO_WAVS = {f"selection_{scene}_{kind}.wav" for scene in ("single", "dual")
                       for kind in ("target", "mixture", "fir3", "fir9")}
NOISE_AUDIO_ROOT = CODE_CHAPTERS / "ch10" / "noise_audio"
CHANNEL_AUDIO_ROOT = CODE_CHAPTERS / "ch10" / "channel_audio"
CHANNEL_AUDIO_WAVS = {"channel_" + name + ".wav" for name in
                      ("reference", "healthy_array", "faulty_array", "healthy_output",
                       "stale_output", "recomputed_output")}
NOISE_AUDIO_WAVS = {"noise_" + name + ".wav" for name in
                    ("reference", "component", "mixture", "fixed", "polluted", "known_variance")}
MASK_AUDIO_WAVS = {"mask_" + name + ".wav" for name in
                   ("target", "other", "mixture", "bounded_real", "unbounded_real", "complex_oracle")}
MINT_AUDIO_WAVS = {"mint_reference.wav": 1, "mint_well_array.wav": 2,
                   "mint_near_array.wav": 2, "mint_well_exact.wav": 1,
                   "mint_near_exact.wav": 1, "mint_near_regularized.wav": 1}
APA_AUDIO_WAVS = {"apa_" + name + ".wav" for name in ("reference", "true_echo", "microphone", "nlms_residual", "apa2_residual", "apa4_residual")}
DERIVATIVE_AUDIO_WAVS = {"derivative_reference.wav": 1, "derivative_array.wav": 3, "derivative_single.wav": 1, "derivative_constrained.wav": 1}
FOCUS_AUDIO_ROOT = CODE_CHAPTERS / "ch04" / "focus_audio"
FOCUS_AUDIO_WAVS = {"focus_reference.wav": 1, "focus_delayed_source.wav": 1, "focus_array.wav": 4, "focus_known_focused.wav": 4}
GEOMETRY_AUDIO_ROOT = CODE_CHAPTERS / "ch03" / "geometry_audio"
GEOMETRY_AUDIO_WAVS = {"geometry_reference.wav": 1, "geometry_u.wav": 6, "geometry_v.wav": 6}
STFT_AUDIO_WAVS = {"stft_roundtrip.wav", "full_convolution.wav", "framewise_mtf.wav"}


def _preflight_asset_stage(source, destination, members):
    """Inspect the complete source and a new destination before any copying."""
    try:
        validate_asset_directory(source, members, check=True)
    except ValueError as error:
        raise ValueError("媒体源目录必须恰含指定普通WAV、清单及必要许可/状态文件：" + str(error)) from error
    destination = validate_parent_chain(destination)
    if destination.exists():
        raise ValueError("media staging destination already exists")


def _read_asset_manifest(path, *, per_channel_rms=False):
    """Strict JSON with explicit structural numeric types, not model scoring."""
    validate_parent_chain(path)
    manifest = strict_json_loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("音频清单根必须为对象")
    integer_fields = {"schema_version", "sample_rate_hz", "channels",
                      "samples_per_channel", "sample_width_bytes"}
    numeric_fields = {"common_export_gain", "peak", "rms", "duration_s",
                      "quantization_max_abs_error", "quantization_max_abs_error_bound"}
    def types(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in integer_fields and type(item) is not int:
                    raise ValueError(f"音频元数据字段必须为整数：{key}")
                if key in numeric_fields:
                    if key == "rms" and per_channel_rms:
                        if (not isinstance(item, list) or not item
                                or type(value.get("channels")) is not int
                                or len(item) != value["channels"]):
                            raise ValueError("每通道RMS须与该WAV通道数一致")
                        numbers = item
                    else:
                        numbers = [item]
                    if any(type(number) not in (int, float) for number in numbers):
                        raise ValueError(f"音频元数据字段必须为真实数值：{key}")
                types(item)
        elif isinstance(value, list):
            for item in value:
                types(item)
    types(manifest)
    return manifest


def main_audio_sources():
    """Map only declared chapter-owned WAVs to their stable published names."""
    manifest = _read_asset_manifest(main_audio_manifest_path(CODE_CHAPTERS))
    result = {}
    for record in manifest["files"]:
        chapter = MAIN_AUDIO_GROUP_CHAPTER[record["group"]]
        if record.get("chapter") != chapter:
            raise ValueError(f"音频章节归属不符：{record['file']}")
        path = validate_parent_chain(main_audio_path(CODE_CHAPTERS, record["group"], record["file"]))
        if not path.is_file() or path.resolve() in result:
            raise ValueError("主音频文件缺失或重复")
        result[path.resolve()] = record["file"]
    return result

CHAPTERS = [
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
HOME_FNAME = "00_overview.md"
COURSE_HOME_ROOT = ROOT / "scripts" / "course_home"
COURSE_HOME_SHARED_ROOT = COURSE_HOME_ROOT / "shared"
COURSE_HOME_FILES = ("index.html",)
SITE_ASSETS_ROOT = ROOT / "scripts" / "site_assets"
SITE_ASSET_FILES = ("style.css", "app.js", "search.js", "glossary.js", "audio_compare.js")
LAB_ROOT = ROOT / "assets" / "readme" / "lab"
LAB_REAL_AUDIO_ROOT = LAB_ROOT / "real_audio"
LOCATA_AUDIO_ROOT = ROOT / "assets" / "readme" / "cases" / "locata"
CLINIC_AUDIO_ROOT = ROOT / "assets" / "real_audio_clinic"
CLINIC_V3_AUDIO_ROOT = ROOT / "assets" / "real_audio_clinic_v3"
SOLUTIONS_ROOT = ROOT / "solutions"
SOLUTIONS_EN_ROOT = ROOT / "solutions_en"
DEEP_DIVES_ROOT = ROOT / "deep-dives"
DEEP_DIVES_EN_ROOT = ROOT / "deep-dives_en"
ECOSYSTEM_ROOT = ROOT / "ecosystem"
MICRO_TOYS_ROOT = ROOT / "micro_toys"
MICRO_TOYS_REAL_SAMPLES_ROOT = MICRO_TOYS_ROOT / "real_samples"
CLINIC_V3_ALLOWED_SUFFIXES = {".wav", ".webp"}
CLINIC_V3_ALLOWED_FILES = {"MANIFEST.json", "NOTICE.txt"}
REAL_AUDIO_EXTRA_ALLOWED_SUFFIXES = {".wav"}
REAL_AUDIO_EXTRA_ALLOWED_FILES = {"MANIFEST.json", "NOTICE.txt"}


def is_allowed_clinic_v3_asset(target: Path) -> bool:
    """Allow WAV/WebP/MANIFEST.json/NOTICE.txt (and LICENSE*.txt) under assets/real_audio_clinic_v3/."""
    if not CLINIC_V3_AUDIO_ROOT.is_dir():
        return False
    root_resolved = CLINIC_V3_AUDIO_ROOT.resolve()
    return (
        target.is_relative_to(root_resolved)
        and target.is_file()
        and (
            target.suffix.lower() in CLINIC_V3_ALLOWED_SUFFIXES
            or target.name in CLINIC_V3_ALLOWED_FILES
            or (target.name.startswith("LICENSE") and target.suffix.lower() == ".txt")
        )
    )


def is_allowed_real_audio_extra_asset(target: Path, root_dir: Path) -> bool:
    """Allow WAV/MANIFEST.json/NOTICE.txt (and LICENSE*.txt) under lab/real_audio or micro_toys/real_samples."""
    if not root_dir.is_dir():
        return False
    root_resolved = root_dir.resolve()
    return (
        target.is_relative_to(root_resolved)
        and target.is_file()
        and (
            target.suffix.lower() in REAL_AUDIO_EXTRA_ALLOWED_SUFFIXES
            or target.name in REAL_AUDIO_EXTRA_ALLOWED_FILES
            or (target.name.startswith("LICENSE") and target.suffix.lower() == ".txt")
        )
    )
RESEARCH = [
    ("README.md", "源码研究导读"),
    ("01_spatial_and_tracking.md", "空间处理与追踪源码研究"),
    ("02_aec_wpe_separation.md", "AEC、WPE 与分离源码研究"),
    ("03_industrial_deployment.md", "工业音频实现研究"),
    ("04_source_reproduction.md", "源码获取与独立复现记录"),
    ("05_exercises_and_audio.md", "章节代码练习与音频实验"),
    ("06_frontier_and_verification.md", "第 0 章核验与第 12–15 章前沿源码"),
]
SOLUTIONS_EXERCISE_LABELS_ZH = [
    ("ch00", "第 0 章 · 数学基础习题全解"),
    ("ch01", "第 1 章 · 问题定义习题全解"),
    ("ch02", "第 2 章 · 信号模型习题全解"),
    ("ch03", "第 3 章 · 阵列几何习题全解"),
    ("ch04", "第 4 章 · 声源定位习题全解"),
    ("ch05", "第 5 章 · 波束形成习题全解"),
    ("ch06", "第 6 章 · 回声消除习题全解"),
    ("ch07", "第 7 章 · 去混响习题全解"),
    ("ch08", "第 8 章 · 语音分离习题全解"),
    ("ch09", "第 9 章 · 声源追踪习题全解"),
    ("ch10", "第 10 章 · 工程实践习题全解"),
    ("ch11", "第 11 章 · 系统选型习题全解"),
    ("ch12", "第 12 章 · 声学成像习题全解"),
    ("ch13", "第 13 章 · 分布式阵列习题全解"),
    ("ch14", "第 14 章 · 空间可穿戴习题全解"),
    ("ch15", "第 15 章 · 目标提取与日志习题全解"),
    ("ch16", "第 16 章 · 附录 A 习题全解"),
    ("ch17", "第 17 章 · 附录 B 习题全解"),
]
SOLUTIONS_EXERCISE_LABELS_EN = [
    ("ch00", "Chapter 0 · Math Foundations Solutions"),
    ("ch01", "Chapter 1 · Problem Definition Solutions"),
    ("ch02", "Chapter 2 · Signal Model Solutions"),
    ("ch03", "Chapter 3 · Array Geometry Solutions"),
    ("ch04", "Chapter 4 · DOA Estimation Solutions"),
    ("ch05", "Chapter 5 · Beamforming Solutions"),
    ("ch06", "Chapter 6 · AEC Solutions"),
    ("ch07", "Chapter 7 · WPE Dereverberation Solutions"),
    ("ch08", "Chapter 8 · Speech Separation Solutions"),
    ("ch09", "Chapter 9 · Source Tracking Solutions"),
    ("ch10", "Chapter 10 · Engineering Practice Solutions"),
    ("ch11", "Chapter 11 · Selection Guide Solutions"),
    ("ch12", "Chapter 12 · Acoustic Imaging Solutions"),
    ("ch13", "Chapter 13 · Distributed Arrays Solutions"),
    ("ch14", "Chapter 14 · Spatial & Wearable Solutions"),
    ("ch15", "Chapter 15 · Target Extraction & Diarization Solutions"),
    ("ch16", "Chapter 16 · Appendix A Solutions"),
    ("ch17", "Chapter 17 · Appendix B Solutions"),
]
COMPANION_PAGES_ZH = [
    (SOLUTIONS_ROOT / "README.md", "solutions/index.html", "独立题解卷与听感排错速查库", "solutions", SOLUTIONS_ROOT / "README_EN.md"),
    (SOLUTIONS_ROOT / "cheatsheets" / "symptom_troubleshooting.md", "solutions/cheatsheets/symptom_troubleshooting.html", "听感排错速查卡", "solutions", SOLUTIONS_EN_ROOT / "cheatsheets" / "symptom_troubleshooting.md"),
    *[
        (SOLUTIONS_ROOT / "exercises" / f"{code}.md", f"solutions/exercises/{code}.html", label, "solutions", SOLUTIONS_EN_ROOT / "exercises" / f"{code}.md")
        for code, label in SOLUTIONS_EXERCISE_LABELS_ZH
    ],
    (DEEP_DIVES_ROOT / "README.md", "deep-dives/index.html", "进阶深度与数学急救手册总览", "deep-dives", DEEP_DIVES_EN_ROOT / "README.md"),
    (DEEP_DIVES_ROOT / "math-toolbox.md", "deep-dives/math-toolbox.html", "统一数学急救工具箱", "deep-dives", DEEP_DIVES_EN_ROOT / "math-toolbox.md"),
    (DEEP_DIVES_ROOT / "aec-advanced-filters.md", "deep-dives/aec-advanced-filters.html", "声学回声消除进阶", "deep-dives", DEEP_DIVES_EN_ROOT / "aec-advanced-filters.md"),
    (DEEP_DIVES_ROOT / "doa-bf-advanced.md", "deep-dives/doa-bf-advanced.html", "协同阵、宽带/稀疏 DOA、CRLB 与鲁棒波束", "deep-dives", DEEP_DIVES_EN_ROOT / "doa-bf-advanced.md"),
    (DEEP_DIVES_ROOT / "separation-tracking-advanced.md", "deep-dives/separation-tracking-advanced.html", "去混响、分离与声源追踪进阶", "deep-dives", DEEP_DIVES_EN_ROOT / "separation-tracking-advanced.md"),
    (ECOSYSTEM_ROOT / "README.md", "ecosystem/index.html", "活体生态年鉴目录", "ecosystem", ECOSYSTEM_ROOT / "README_EN.md"),
    (ECOSYSTEM_ROOT / "frontiers.md", "ecosystem/frontiers.html", "活体生态年鉴：前沿、硬件 BOM 与标准", "ecosystem", ECOSYSTEM_ROOT / "frontiers_EN.md"),
    (MICRO_TOYS_ROOT / "README.md", "micro_toys/index.html", "麦克风阵列微玩具（Micro-Toys）", "micro_toys", MICRO_TOYS_ROOT / "README_EN.md"),
]
COMPANION_PAGES_EN = [
    (SOLUTIONS_ROOT / "README_EN.md", "solutions/index.html", "Standalone Solutions & Troubleshooting Library", "solutions", SOLUTIONS_ROOT / "README.md"),
    (SOLUTIONS_EN_ROOT / "cheatsheets" / "symptom_troubleshooting.md", "solutions/cheatsheets/symptom_troubleshooting.html", "Audio Symptom Troubleshooting Cheatsheet", "solutions", SOLUTIONS_ROOT / "cheatsheets" / "symptom_troubleshooting.md"),
    *[
        (SOLUTIONS_EN_ROOT / "exercises" / f"{code}.md", f"solutions/exercises/{code}.html", label, "solutions", SOLUTIONS_ROOT / "exercises" / f"{code}.md")
        for code, label in SOLUTIONS_EXERCISE_LABELS_EN
    ],
    (DEEP_DIVES_EN_ROOT / "README.md", "deep-dives/index.html", "Advanced Deep Dives & Math Toolbox Index", "deep-dives", DEEP_DIVES_ROOT / "README.md"),
    (DEEP_DIVES_EN_ROOT / "math-toolbox.md", "deep-dives/math-toolbox.html", "Unified Mathematical Toolbox", "deep-dives", DEEP_DIVES_ROOT / "math-toolbox.md"),
    (DEEP_DIVES_EN_ROOT / "aec-advanced-filters.md", "deep-dives/aec-advanced-filters.html", "Advanced AEC & PBFDKF", "deep-dives", DEEP_DIVES_ROOT / "aec-advanced-filters.md"),
    (DEEP_DIVES_EN_ROOT / "doa-bf-advanced.md", "deep-dives/doa-bf-advanced.html", "Coarrays, Wideband/Sparse DOA, CRLB & Robust BF", "deep-dives", DEEP_DIVES_ROOT / "doa-bf-advanced.md"),
    (DEEP_DIVES_EN_ROOT / "separation-tracking-advanced.md", "deep-dives/separation-tracking-advanced.html", "Advanced Dereverberation, Separation & Tracking", "deep-dives", DEEP_DIVES_ROOT / "separation-tracking-advanced.md"),
    (ECOSYSTEM_ROOT / "README_EN.md", "ecosystem/index.html", "Living Ecosystem Yearbook Index", "ecosystem", ECOSYSTEM_ROOT / "README.md"),
    (ECOSYSTEM_ROOT / "frontiers_EN.md", "ecosystem/frontiers.html", "Living Ecosystem Yearbook: Frontiers, BOM & Standards", "ecosystem", ECOSYSTEM_ROOT / "frontiers.md"),
    (MICRO_TOYS_ROOT / "README_EN.md", "micro_toys/index.html", "Microphone Array Micro-Toys", "micro_toys", MICRO_TOYS_ROOT / "README.md"),
]
COMPANION_SUBDIRS = (
    "solutions",
    "solutions/exercises",
    "solutions/cheatsheets",
    "deep-dives",
    "ecosystem",
    "micro_toys",
)
REPOSITORY_BLOB_BASE = "https://github.com/nanless/microphone-array-tutorial/blob/main/"
LABEL_BY_FNAME = {f: l for f, l in CHAPTERS}
LABEL_BY_FNAME[HOME_FNAME] = "🏠 导读与导航（首页）"

# Exact source/header contracts, not table positions. Budgets apply only on
# narrow screens; print tables retain the existing A4 column layout.
NARROW_TABLE_POLICIES = {
    SRC / "00_overview.md": {
        ("编号", "文件", "配图", "难度", "建议学习单元"): (60, {1: 3, 4: 6}),
        ("图", "文件", "所在文档", "类型", "内容"): (60, {1: 5, 4: 6}),
    },
    SRC / "00_math-foundations.md": {
        ("章节", "核心声学与信号处理算法", "依赖的本章数学预备节与核心公式", "常见数学误区与数值陷阱"): (68, {1: 8, 2: 18, 3: 22, 4: 20}),
    },
    SRC / "01_problem-definition.md": {
        ("处理方式", "输出目标功率", "输出噪声功率", "输出 SNR（线性比）", "相对单麦 SNR 改善"): (54, {1: 10, 2: 10, 3: 10, 4: 12, 5: 12}),
        ("物理方位描述", r"本书水平角 $\theta$", r"SOFA 球坐标 $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$", r"球谐余纬角 $\vartheta$", r"SOFA 笛卡尔 $(x, y, z)\ [\mathrm{m}]$"): (66, {1: 10, 2: 10, 3: 18, 4: 12, 5: 16}),
        ("截取窗口", r"逐样本乘积 $v_1[n]v_2[n]$", r"$P_1, P_2$", r"交叉项 $C_{12}$", "等权平均序列", "平均输出均方"): (64, {1: 9, 2: 13, 3: 9, 4: 10, 5: 12, 6: 11}),
        ("双声道试听样本（左声道在前、右声道在后）", r"左路延迟 $d_L$", r"增益 $g_L, g_R$", "解析 ITD", "解析 ILD"): (58, {1: 22, 2: 8, 3: 10, 4: 9, 5: 9}),
        (r"频率 $f$", r"左功率增益 $\lvert H_L(f)\rvert^2$", r"右功率增益 $\lvert H_R(f)\rvert^2$", "解析逐频 ILD", "解析逐频 IPD（右减左）"): (58, {1: 8, 2: 13, 3: 13, 4: 11, 5: 13}),
        ("输入源谱", r"左 PCM 整数平方和 $E_L$", r"右 PCM 整数平方和 $E_R$", "左 PCM 均方", "右 PCM 均方", "全带 PCM ILD"): (64, {1: 10, 2: 12, 3: 12, 4: 10, 5: 10, 6: 10}),
    },
    SRC / "02_basics-signal-model.md": {
        ("参与平均的通道", "仅对角项预测功率", "保留交叉项的实际平均功率", "实际导出 WAV 相对仅对角预测的偏差（dB）"): (54, {1: 12, 2: 12, 3: 14, 4: 16}),
        ("输入序列与操作", r"原长度 $L$", r"FFT 长度 $N$", "加权模方和", r"原样本均方值 $P_x$"): (52, {1: 14, 2: 8, 3: 8, 4: 11, 5: 11}),
        ("频率（Hz）", r"$\Gamma_{\mathrm{3D}}$ ／ $\Gamma_{\mathrm{2D}}$", "三维预测 DI（dB）", "二维实测 DI（dB）", "二维漏噪增量（dB）", "二维最优 DI（dB）"): (64, {1: 8, 2: 12, 3: 11, 4: 11, 5: 11, 6: 11}),
        ("频率（kHz）", "线性插值 DSB（dB）", "线性插值阻塞残差（dB）", "8 抽头 sinc DSB（dB）", "8 抽头 sinc 阻塞残差（dB）"): (56, {1: 8, 2: 12, 3: 12, 4: 12, 5: 12}),
    },
    SRC / "03_array-geometry.md": {
        ("失配类型", "示例量级", "首先受影响的量", "按该示例计算", "可采取的措施"): (70, {1: 7, 2: 9, 3: 9, 4: 18, 5: 16}),
    },
    SRC / "04_doa-estimation.md": {
        ("路线", "输入怎样形成", "输出是什么", "使用前要检查什么"): (44, {1: 8, 2: 12, 3: 10, 4: 14}),
        ("方法", "主要输入与输出", "是否预先给源数", "主要模型条件", "典型失败模式", "主要计算项"): (66, {1: 9, 2: 11, 3: 8, 4: 12, 5: 12, 6: 14}),
    },
    SRC / "05_beamforming.md": {
        ("权重", "权重总和", "正支持数", r"有效样本量 $N_{\mathrm{eff}}$", "输出矩阵"): (54, {1: 8, 2: 12, 3: 9, 4: 12, 5: 13}),
        ("参考麦", r"参考目标传递 $b_r$", r"Souden 权重 $\vec w_{S,r}$", r"输出目标响应 $\vec w^H\vec b$", "输出噪声功率"): (64, {1: 8, 2: 12, 3: 19, 4: 13, 5: 12}),
        ("权重", "线性 WNG", "WNG／dB", "复响应误差上界", "可保证的响应幅度下界"): (54, {1: 8, 2: 10, 3: 10, 4: 12, 5: 14}),
        (r"绝对加载 $\varepsilon$", r"相对加载 $\alpha=\varepsilon/11$", "线性 WNG", r"干扰功率增益 $|\vec w^H\vec b|^2$", "原协方差输出噪声功率"): (63, {1: 9, 2: 13, 3: 11, 4: 13, 5: 17}),
        (r"绝对加载 $\varepsilon$", r"相对加载 $\alpha=\varepsilon/11$", "线性 WNG", r"干扰功率增益 $\lvert\vec w^H\vec b\rvert^2$", "原协方差输出噪声功率"): (63, {1: 9, 2: 13, 3: 11, 4: 13, 5: 17}),
        ("", "Frost（1972）", "GSC"): (46, {1: 8, 2: 19, 3: 19}),
        ("设计变化", "可能获得的能力", "同时增加的风险", "必须固定的比较条件"): (52, {1: 8, 2: 14, 3: 15, 4: 15}),
        (r"$\alpha$ 取值", "加载相对平均特征值的大小", "白噪声增益", "指向性/零陷深度", "稳健性", "适用场合"): (71, {1: 9, 2: 13, 3: 10, 4: 12, 5: 13, 6: 14}),
        ("现象", "主要误差来源", "首选", "备选/联合", "验证重点"): (76, {1: 15, 2: 10, 3: 18, 4: 16, 5: 17}),
        ("方法", "优化目标或固定规则", "需要的统计量/先验", "目标保持条件", "主要失败模式", "主要计算"): (85, {1: 10, 2: 15, 3: 16, 4: 14, 5: 16, 6: 14}),
    },
    SRC / "06_aec.md": {
        ("#", "征兆", "量测", "工具/信号", "判断依据"): (70, {1: 3, 2: 9, 3: 10, 4: 20, 5: 18}),
        ("算法", "每样本主要计算", "收敛受什么影响", "双讲更新控制", "适用条件"): (48, {1: 8, 2: 13, 3: 10, 4: 9, 5: 8}),
        ("路线", "代表方案", "可检查的内部量", "主要风险", "资源验证"): (52, {1: 8, 2: 11, 3: 13, 4: 11, 5: 9}),
        ("模型", "结构", "可辨识性", "资源关系", "适用条件"): (50, {1: 9, 2: 15, 3: 10, 4: 8, 5: 8}),
        ("抽头点", "位置", "抽头之后的变换", "主要风险", "检查方法"): (48, {1: 7, 2: 8, 3: 13, 4: 9, 5: 11}),
        ("抽头点", "位置", "后续未包含变换", "主要风险与检查"): (48, {1: 9, 2: 8, 3: 15, 4: 16}),
        ("#", "测试项", "核心条件与记录", "阈值来源"): (54, {1: 5, 2: 14, 3: 24, 4: 11}),
        ("#", "测试项", "条件", "记录结果", "阈值来源"): (54, {1: 3, 2: 12, 3: 13, 4: 12, 5: 14}),
        ("处理输出", "脉冲测得固定延迟", "[2,3) s 回声功率／对齐后总输出功率", r"[3,4) s $g_\Delta$", r"[3,4) s $E_\Delta$"): (54, {1: 10, 2: 10, 3: 16, 4: 9, 5: 9}),
        ("文件分量", "切换窗 $E$", "稳定窗 $E$", "尾窗 $E$"): (52, {1: 8, 2: 15, 3: 15, 4: 14}),
    },
    SRC / "10_engineering-practice.md": {
        ("类别", "含义", "常见来源"): (40, {1: 8, 2: 16, 3: 16}),
        ("模块", "启用条件", "主要输入", "主要输出", "首要检查"): (64, {1: 10, 2: 12, 3: 14, 4: 14, 5: 14}),
        ("方法", "基本思想", "主要风险"): (46, {1: 18, 2: 14, 3: 14}),
        ("状态", "AEC 自适应", "NS 噪声估计", "波束/空间统计", "WPE 更新", "ASR/KWS"): (70, {1: 8, 2: 12, 3: 15, 4: 13, 5: 10, 6: 12}),
        ("模块", "配置与输入尺寸", "MAC/s 或分析复杂度", "最坏帧耗时", "RTF", "峰值内存", "平均/峰值功率"): (83, {1: 10, 2: 16, 3: 16, 4: 11, 5: 8, 6: 11, 7: 11}),
        ("场景", "先确认的约束", "可能启用的模块", "必测状态"): (56, {1: 10, 2: 17, 3: 17, 4: 12}),
        ("对照支路", "目标响应", "归一噪声功率", "目标损伤"): (36, {1: 10, 2: 8, 3: 10, 4: 8}),
        ("对照支路", "目标损伤功率", "残余噪声功率", "总误差功率", "解析NMSE"): (46, {1: 10, 2: 9, 3: 9, 4: 9, 5: 9}),
        ("对照支路", r"PCM误差整数能量 $E$", "实际PCM MSE", "实际PCM NMSE"): (48, {1: 10, 2: 14, 3: 12, 4: 12}),
        ("对照支路", "有效通道权重 $(w_0,w_1,w_2)$", "目标增益 $g$", "目标损伤功率", "残余噪声功率", "实际 PCM MSE / NMSE"): (64, {1: 10, 2: 14, 3: 8, 4: 10, 5: 10, 6: 12}),
    },
    SRC / "07_wpe-dereverberation.md": {
        ("nara-wpe 0.0.11 接口", "实际读取的旧帧", "当前观测减去预测值", "缓冲取点差异根源"): (52, {1: 12, 2: 12, 3: 13, 4: 15}),
        (r"阶数分配方案（$M=8$，$F=257$，complex128）", "频带与阶数配置", r"全频带 $\mathbf R(f)$ 驻留内存", r"$\sum_f D(f)^3$ 分解规模代理"): (56, {1: 14, 2: 14, 3: 14, 4: 14}),
        ("求解器路径", "实际分解与诊断的矩阵", "双精度数值秩", "二范数条件数", "求得系数"): (56, {1: 10, 2: 14, 3: 9, 4: 10, 5: 13}),
        (r"接收帧 $t$", r"参考源时刻 $t-3$", r"参考当前目标 $y_t$", r"统一延迟历史 $s[t-3]$", r"修正延迟历史 $s[t-6]$"): (54, {1: 8, 2: 11, 3: 11, 4: 12, 5: 12}),
    },
    SRC / "08_speech-separation.md": {
        ("后窗输出", "每声道整数误差", "实际 PCM MSE", "实际 PCM 相对平方误差"): (44, {1: 8, 2: 13, 3: 11, 4: 12}),
        ("盲分离测试输入类型", r"混合输入两路 SI-SDR（$\mathrm{dB}$）", r"盲分离输出两路 SI-SDR（$\mathrm{dB}$）", r"平均 SI-SDRi（$\mathrm{dB}$）", "回投影后对参考麦源图像的均方根（RMS）比"): (64, {1: 12, 2: 13, 3: 13, 4: 11, 5: 15}),
    },
    SRC / "12_acoustic-imaging.md": {
        ("求解方案", r"最优非负源强 $\vec q$", r"扫描平方残差 $S(\vec q)$", r"完整 CSM 平方残差 $F(\vec q)$"): (50, {1: 12, 2: 14, 3: 12, 4: 12}),
        ("去对角求解方案", r"最优非负源强 $\vec q$", "补偿后扫描平方残差", "去对角 CSM 平方残差"): (50, {1: 12, 2: 14, 3: 12, 4: 12}),
    },
    SRC / "14_spatial-wearable-arrays.md": {
        ("应用形态", "典型传感器配置", "期望输出目标", "核心物理与工程瓶颈"): (56, {1: 10, 2: 14, 3: 14, 4: 18}),
    },
    SRC / "15_target-extraction-diarization.md": {
        ("线索模态", "物理可观测量", "典型应用场景", "核心失效条件"): (52, {1: 10, 2: 14, 3: 14, 4: 14}),
        ("评估维度", "级联链路（TS-VAD → GSS → ASR）", "序列化联合识别（SOT）", "日志条件化大模型（DiCoW）"): (56, {1: 10, 2: 16, 3: 15, 4: 15}),
        ("音频样本（试听与下载）", "声道、信号构成与稳窗指标核对"): (46, {1: 22, 2: 24}),
    },
    SRC / "09_source-tracking.md": {
        ("t（s）", "观测与真标签", "分配至 A/B", "错配数", "硬关联角误差 A/B（度）", "真值关联角误差 A/B（度）", "A 角度方差（度²）"): (63, {1: 5, 2: 11, 3: 8, 4: 6, 5: 12, 6: 12, 7: 9}),
        ("追踪输出字段", "含义与单位", "消费方必须检查"): (52, {1: 14, 2: 18, 3: 20}),
        ("状态时刻（s）", "模式1概率", "模式2概率", "均值（度）", "方差（平方度）"): (53, {1: 8, 2: 11, 3: 11, 4: 11, 5: 12}),
    },
    SRC / "13_distributed-enhancement.md": {
        ("音频分组", "对应 WAV 文件", "听感与数值对照重点"): (48, {1: 8, 2: 22, 3: 18}),
    },
    SRC / "11_selection-guide.md": {
        ("词元", "字符数", "按字符比例分配的区间（s）", "中心点（s）"): (38, {1: 6, 2: 6, 3: 18, 4: 8}),
        ("会话", "参考词元", "交付与评分情况", "实际事件"): (48, {1: 6, 2: 8, 3: 23, 4: 11}),
        ("汇总量", "分子与分母", "结果"): (36, {1: 12, 2: 15, 3: 9}),
        ("候选", "WNG（dB）", "另模型DI（dB）", "实际输出噪声功率"): (46, {1: 10, 2: 10, 3: 12, 4: 14}),
        ("候选", "实际H", r"复响应误差 $\varepsilon_H$", "目标误差功率", "实际总NMSE"): (50, {1: 11, 2: 9, 3: 9, 4: 11, 5: 10}),
        ("候选", "声学两条件", "设备延迟证据", "完整规格状态"): (42, {1: 12, 2: 10, 3: 10, 4: 10}),
        ("场景", "条件变化", "方案怎样变化"): (36, {1: 6}),
        ("项目", "应写内容"): (30, {1: 6}),
        ("候选", "1500 Hz目标幅度保留", "3500 Hz噪声衰减（dB）", "对齐NMSE（dB）"): (44, {1: 6}),
        ("场景与候选", "目标整数能量D", "误差整数能量E", "实际PCM线性NMSE"): (50, {1: 8}),
        ("候选", "实测噪声功率", r"目标响应偏差 $\varepsilon_H$", "WNG（dB）", "弥散场 DI（dB）", "三态评审结论"): (64, {1: 10, 2: 10, 3: 12, 4: 10, 5: 10, 6: 12}),
        ("候选波束", "WNG（dB）", r"误差 $\varepsilon_H$", "扩散场 DI（dB）", "总 NMSE", "声学 / 整机三态判定"): (64, {1: 10, 2: 9, 3: 10, 4: 11, 5: 10, 6: 14}),
    },
    SRC / "16_appendix-symbols-math.md": {
        ("符号", "含义"): (34, {1: 8}),
        ("术语", "解释"): (32, {1: 8}),
        ("权重", "误差均方的逐项计算", "解析 MSE", "解析 NMSE（除以 $0.02$）"): (52, {1: 6}),
        ("输出", "实际整数误差平方和 $E_I$", "实际 PCM MSE", "实际 PCM NMSE"): (50, {1: 6}),
        ("权重方案", "误差均方逐项分解", "解析 MSE", "实际 PCM MSE", "解析 NMSE", "实际 PCM NMSE"): (66, {1: 8, 2: 18, 3: 10, 4: 10, 5: 10, 6: 10}),
    },
    SRC / "17_appendix-guide.md": {
        ("声源位置", "距离 (m)", "真方位 (°)", "$T_{20}$ 外推 $T_{60}$ (s)", "DRR (dB)", "SRP 方位 (°)", "绝对误差 (°)"): (64, {1: 8}),
        ("声源位置", "距离 (m)", "真方位 (°)", "$T_{20}$ 法混响时间 (s)", "DRR (dB)", "SRP 方位 (°)", "绝对误差 (°)"): (64, {1: 8}),
        ("声源位置", "完整 WAV 帧数", "前 1 秒 SRP 方位", "整段 SRP 方位", "后者减前者"): (60, {1: 8}),
        ("完整输出", "整数误差平方和 $E$", "实际PCM MSE", "实际PCM NMSE"): (48, {1: 6}),
        ("反射信道类型", r"$2000\ \mathrm{Hz}$ / $4000\ \mathrm{Hz}$ 反射增益平方", "解析 MSE", "实际 PCM MSE", "解析 NMSE", "实际 PCM NMSE"): (66, {1: 10, 2: 16, 3: 10, 4: 10, 5: 10, 6: 10}),
        ("排障阶段", r"残余回声 $P_{\mathrm{echo}}$", r"残余混响 $P_{\mathrm{rev}}$", "传感器噪声 $P_v$", r"总干扰 $P_{\mathrm{dist}}$", "输出 SINR（dB）"): (58, {1: 12}),
    },
    RESEARCH_ROOT / "01_spatial_and_tracking.md": {
        ("固定原来源", "实际选集", "文件许可及边界"): (48, {1: 10, 2: 15, 3: 23}),
        ("原始路线", "输入与额外前提", "求解目标和关键改变", "本书当前证据"): (54, {1: 8, 2: 15, 3: 16, 4: 15}),
        ("路线", "处理的对象", "新增的模型条件", "本书实际范围"): (54, {1: 10, 2: 12, 3: 17, 4: 15}),
        ("源码入口", "实际操作", "与本章的关系及限制"): (64, {1: 32, 2: 18, 3: 22}),
        ("人工输入 [左, 右]", "独立计算的预期", "实际调用结果", "可以支持什么"): (52, {1: 8, 2: 16, 3: 16, 4: 12}),
        ("延迟值的存储方式与查询", "独立数学预期：左右IR／延迟值", "原函数实际结果", "解释"): (50, {1: 16, 2: 12, 3: 12, 4: 12}),
    },
    RESEARCH_ROOT / "02_aec_wpe_separation.md": {
        ("要核的条件", "固定源码静态事实", "不能推出的判断"): (48, {1: 8, 2: 24, 3: 16}),
    },
    RESEARCH_ROOT / "05_exercises_and_audio.md": {
        ("候选", "1500 Hz 幅度保留，浮点 / PCM", "3500 Hz 衰减，浮点 / PCM（dB）"): (44, {1: 8, 2: 18, 3: 18}),
        ("候选", "对齐后整体 NMSE，浮点（dB）", "对齐后整体 NMSE，PCM（dB）"): (44, {1: 8, 2: 18, 3: 18}),
        ("方案", "目标增益", "目标损伤功率", "残余噪声功率", "解析 NMSE", "实际 PCM NMSE"): (72, {1: 12, 2: 10, 3: 13, 4: 13, 5: 12, 6: 12}),
        ("控制", "目标增益", "目标损伤功率", "残余噪声功率", "总误差功率", "解析NMSE"): (72, {1: 12, 2: 10, 3: 13, 4: 13, 5: 13, 6: 11}),
        ("输出", "PCM误差整数能量E", "实际PCM MSE", "实际PCM NMSE"): (54, {1: 10, 2: 17, 3: 14, 4: 13}),
        ("协议", "首次确认事件可用时刻（s）", "退役帧与可用时刻", "再次确认可用时刻（s）", "已确认发布帧数/总帧数"): (66, {1: 12, 2: 14, 3: 14, 4: 14, 5: 12}),
        ("文件", "取点或输出", "查看重点"): (60, {1: 20, 2: 18, 3: 22}),
        ("取点或输出", "切换窗整数E", "稳定窗整数E", "尾窗整数E"): (52, {1: 16, 2: 12, 3: 12, 4: 12}),
        ("文件", "输出整数能量E_y", "误差整数能量E_e", "实际PCM功率E_y/D", "实际PCM总MSE E_e/D", "实际PCM NMSE"): (72, {1: 8, 2: 13, 3: 13, 4: 13, 5: 13, 6: 12}),
        ("实际文件/通道", "整数能量E", "每通道分母D", "实际PCM均方"): (50, {1: 14, 2: 11, 3: 13, 4: 12}),
        ("条件", "单声道源", "双通道人工响应输出"): (46, {1: 6}),
        ("题号", "独立核验要点", "关键数值与边界"): (44, {1: 6}),
        ("题号", "输入和计算", "能支持的结论"): (36, {1: 6}),
        ("输出", "解析MSE", "实际PCM误差整数平方和$E$", "实际PCM MSE", "实际PCM NMSE"): (60, {1: 6}),
        ("完整输出", "解析稳态MSE", "实际PCM整数误差平方和 $E$", "实际PCM MSE", "实际PCM NMSE"): (60, {1: 6}),
    },
}

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.75;color:#1F2328;background:#F6F4EF}
.topbar{position:sticky;top:0;z-index:10;background:#1E2227;color:#F3F0E8;padding:10px 20px;font-size:15px;border-bottom:1px solid #343941;display:flex;align-items:center;justify-content:space-between;gap:12px}
.topbar a{color:#9AC0E6;text-decoration:none}.topbar a:hover{text-decoration:underline}
.topbar .lang-switch{color:#FAF8F3;background:#2C333B;border:1px solid #4A525D;padding:2px 10px;border-radius:999px;font-size:13px;font-weight:650;white-space:nowrap}.topbar .lang-switch:hover{background:#1F5A92;border-color:#689CD0;text-decoration:none}
h1,h2,h3,h4,.equation-anchor,#main-content{scroll-margin-top:max(60px,var(--site-anchor-clearance,0px))}
@media screen{.main a:is([id],[name]):not([href]){scroll-margin-top:max(60px,var(--site-anchor-clearance,0px))}}
@media screen{.main a[id^="e"],.main .exercise-alias{scroll-margin-top:max(80px,var(--site-anchor-clearance,0px))}}
@media screen{.main .exercise-alias{top:0}}
@media screen{.main a[id="e05-20"],.main a[id^="e06-"],.main a[id^="e07-"],.main a[id^="e08-"],.main a[id^="e11-"],.main .separation-topic-anchor,.main .source-reproduction-anchor{scroll-margin-top:max(60px,var(--site-anchor-clearance,0px))}}
@media screen{.main a[id="e17-11"],.main a[id="e17-12"],.main a[id="e17-13"],.main a[id="e17-14"],.main a[id="e17-15"]{scroll-margin-top:max(140px,var(--site-anchor-clearance,0px))}}
@media screen{.main .exercise-alias[id="e13-11"],.main .exercise-alias[id="e13-12"],.main .exercise-alias[id="e13-13"],.main .exercise-alias[id="e13-14"],.main .exercise-alias[id="e13-15"],.main .exercise-alias[id="e15-11"]:has(~ a[id="e17-11"]),.main .exercise-alias[id="e15-12"]:has(~ a[id="e17-12"]),.main .exercise-alias[id="e15-13"]:has(~ a[id="e17-13"]),.main .exercise-alias[id="e15-14"]:has(~ a[id="e17-14"]),.main .exercise-alias[id="e15-15"]:has(~ a[id="e17-15"]){scroll-margin-top:max(140px,var(--site-anchor-clearance,0px))}}
a:focus-visible,summary:focus-visible{outline:2.5px solid #B84A2E;outline-offset:3px}
.topbar a:focus-visible{outline-color:#F3F0E8}
#main-content:focus{outline:none}
.skip-link{position:absolute;left:10px;top:-60px;z-index:30;background:#fff;color:#1C1E21;padding:8px 12px;border:2px solid #B84A2E}
.skip-link:focus{top:8px}
.wrap{display:flex;max-width:1280px;margin:0 auto;border-left:1px solid #E3DED3;border-right:1px solid #E3DED3}
.side{width:300px;flex-shrink:0;padding:20px 15px;position:sticky;top:47px;height:calc(100vh - 47px);overflow-y:auto;background:#FAF8F3;border-right:1px solid #DDD7CB;font-size:13.5px}
.side a{color:#1F5A92;text-decoration:none}.side a:hover{text-decoration:underline}
.side .chap{margin:10px 0 2px;font-weight:700;color:#26292E}.side .chap.cur{color:#B84A2E}
.side ul{margin:2px 0 6px;padding-left:16px;color:#5A554D}.side li{margin:2px 0}
.main{flex:1;min-width:0;padding:32px 40px;background:#fff;overflow-wrap:anywhere}
.main a{color:#1F5A92;text-underline-offset:.2em}
.main p{margin:0 0 1.2em}.main ul,.main ol{margin:.55em 0 1.2em;padding-left:1.55em}.main li{margin:.42em 0}.main li>p{margin:.5em 0}
.main p>strong:first-child,.main li>strong:first-child{color:#14171A}
.main img{max-width:100%;height:auto;display:block;margin:18px auto;border:1px solid #DFDAD0;border-radius:5px;padding:4px;min-height:40px;background:#fff}
.figure-original{display:block}
.figure-original img{margin-bottom:6px}
.figure-original-label{display:block;text-align:center;margin-bottom:18px;font-size:.9em;text-decoration:underline}
.audio-sample{display:block;width:min(100%,460px);margin:8px 0 18px}.audio-sample:focus-visible{outline:2.5px solid #B84A2E}
/* Keep native audio controls usable on narrow tables; allow horizontal scroll on mobile. */
td .audio-sample{width:280px;min-width:280px}
table:has(td .audio-sample) td:last-child{min-width:180px}
table{border-collapse:collapse;margin:18px 0;max-width:100%;border-top:1.5px solid #2A2E34;border-bottom:1.5px solid #2A2E34}
.table-scroll{max-width:100%;overflow-x:auto}
.table-scroll:focus-visible{outline:2.5px solid #B84A2E;outline-offset:2px}
th,td{border-top:1px solid #E3DED3;border-bottom:1px solid #E3DED3;border-left:none;border-right:none;padding:8px 11px;font-size:14px;text-align:left;line-height:1.58}
th{background:#F5F2EB;color:#1C1E21;border-bottom:1px solid #8A8275;font-weight:700}
tbody tr:nth-child(even) td{background:#FCFBF9}
code{background:#F3F0E8;color:#1E3A56;border:1px solid #E0DBD0;padding:1px 5px;border-radius:4px;font-size:13.5px}
pre{background:#F5F3EE;color:#1F2328;border:1px solid #DFDAD0;border-left:3.5px solid #5C564D;padding:14px 16px;border-radius:8px;overflow-x:auto}
pre code{background:none;border:none;color:inherit;padding:0}
blockquote{border-left:3.5px solid #B84A2E;margin:18px 0;padding:10px 16px;background:#F7F5F0;border-radius:0 4px 4px 0;color:#2B2E33}
blockquote p:last-child{margin-bottom:0}
hr{border:none;border-top:1px solid #DDD7CB;margin:26px 0}
mjx-container[jax="CHTML"],mjx-container[jax="SVG"]{font-size:108%!important;overflow-x:auto;overflow-y:hidden;max-width:100%;min-width:0!important}
mjx-container[jax="SVG"][display="true"]{display:block;margin:1em 0;text-align:center}
mjx-container[jax="SVG"]:not([display="true"]){display:inline-block;vertical-align:middle}
mjx-container[jax="SVG"] svg{max-width:100%;height:auto}
body mjx-assistive-mml{width:1px!important;max-width:1px!important;min-width:0!important;height:1px!important;overflow:hidden!important}
pre,.table-scroll,mjx-container[jax="CHTML"],mjx-container[jax="SVG"]{overflow-wrap:normal}
.pn{display:flex;justify-content:space-between;margin:36px 0 12px;padding-top:16px;border-top:1px solid #DDD7CB;font-weight:650}
.pn a{color:#1F5A92;text-decoration:none}.pn .off{color:#9C9588}
.foot{color:#6E695F;font-size:13px;margin:20px 0 40px}
.main h1{font-size:27px;color:#14171A;border-top:2.5px solid #1F5A92;border-bottom:1.5px solid #1C1E21;padding:12px 0 10px;margin:0 0 24px;line-height:1.3}
.main h2{font-size:21px;color:#14171A;border-left:3.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;padding:1px 0 7px 11px;margin:36px 0 15px;line-height:1.35}
.main h3{font-size:18px;color:#1F5A92;margin:26px 0 11px;line-height:1.4}
.main h4{font-size:16px;color:#2C2F33;border-left:2.5px solid #B84A2E;padding:1px 0 1px 9px;margin:20px 0 9px;line-height:1.4}
.main h3.tutorial-worked-heading{background:#FAF8F3;border-top:1.5px solid #237263;border-bottom:1px solid #E2DDD2;border-left:3.5px solid #237263;color:#1A574B;padding:7px 13px;border-radius:2px;margin:28px 0 13px;font-size:17.2px}
.main h3.tutorial-exercise-heading,.main h4.tutorial-exercise-heading{background:#F5F2EB;border-top:1.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;border-left:4px solid #1F5A92;color:#14171A;padding:8px 14px;border-radius:2px;margin:30px 0 13px;font-size:17px;line-height:1.45}
.main p.tutorial-exercise-lead{background:#F5F2EB;border-top:1.5px solid #1F5A92;border-bottom:1px solid #DDD7CB;border-left:4px solid #1F5A92;padding:10px 15px;border-radius:2px;margin:28px 0 13px}
.main ol>li.tutorial-exercise-item{margin:18px 0}
.main .tutorial-exercise-card{background:#FAF8F3;border:1px solid #E0DBD0;border-left:3.5px solid #1F5A92;border-radius:4px;padding:12px 16px}
.main .tutorial-exercise-card>:first-child{margin-top:0}
.main .tutorial-exercise-card>:last-child{margin-bottom:0}
.main p.tutorial-solution-lead{background:#F3F6F4;border-left:3.5px solid #237263;padding:8px 13px;border-radius:0 3px 3px 0;margin-top:9px}
.main p.tutorial-solution-lead>strong:first-child{color:#1D5E51}
.main p.tutorial-problem-lead{border-left:2.5px solid #1F5A92;padding-left:11px}
.main p.tutorial-problem-lead>strong:first-child{color:#1F5A92}
.toc-mobile{display:none;margin:0 0 16px;border:1px solid #DDD7CB;border-radius:6px;padding:10px 14px;background:#FAF8F3;font-size:14px}
.toc-mobile summary{cursor:pointer;font-weight:700;color:#1C1E21}
.toc-mobile ul{padding-left:18px;margin:8px 0 2px}.toc-mobile a{color:#1F5A92;text-decoration:none}
.topbtn{display:block;margin:20px auto;background:#24282E;color:#FAF8F3;border-radius:50%;width:42px;height:42px;text-align:center;line-height:42px;text-decoration:none;font-size:18px}
.anchor-alias{display:block;position:relative;top:calc(-1 * max(60px,var(--site-anchor-clearance,0px)));visibility:hidden}
.tutorial-math-tail{display:inline-block;white-space:nowrap;overflow-wrap:normal;vertical-align:baseline;overflow:visible}
.tutorial-math-tail mjx-assistive-mml{max-width:1px!important;min-width:0!important;white-space:normal}
.tutorial-exercise-id{white-space:nowrap;overflow-wrap:normal;font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:.88em;background:#F3EFE6;color:#B84A2E;border:1px solid #DDD5C7;padding:0 5px;border-radius:3px;font-weight:700}
:is(.tutorial-exercise-heading,.tutorial-exercise-lead) .tutorial-exercise-id{background:#1F5A92;color:#fff;border-color:#1F5A92;padding:1px 7px;margin-right:5px;font-size:.84em}
.tutorial-table-label{white-space:nowrap;overflow-wrap:normal}
@media(max-width:900px){.selection-readable-table{min-width:760px}.selection-readable-table th,.selection-readable-table td{min-width:10em}.selection-readable-table th:first-child,.selection-readable-table td:first-child{min-width:6em}}
@media(max-width:900px){.side{display:none}.main{padding:20px}.toc-mobile{display:block}.topbar{font-size:14px}mjx-container[jax="CHTML"]:not([display="true"]){display:inline-block;vertical-align:middle}.aec-readable-table th,.aec-readable-table td,.wpe-readable-table th,.wpe-readable-table td,.separation-readable-table th,.separation-readable-table td{min-width:8em}.tracking-readable-table th,.tracking-readable-table td{min-width:8em}.industrial-readable-table th,.industrial-readable-table td{min-width:8em}}
@media(max-width:900px){.noise-readable-table th:first-child,.noise-readable-table td:first-child{min-width:6em}}
@media screen and (max-width:900px){.source-contract-readable-table th,.source-contract-readable-table td{min-width:10em}}
@media screen and (max-width:900px){.tutorial-budget-table{min-width:var(--tutorial-table-width)}.tutorial-budget-table .tutorial-short-column{min-width:var(--tutorial-column-width);overflow-wrap:normal}}
@media print{.topbar,.side,.pn,.topbtn,.toc-mobile{display:none}.main{padding:0}.table-scroll{overflow:visible}table{display:table}a{color:#000;text-decoration:none}pre{white-space:pre-wrap;background:#fff;color:#000;border:1px solid #ccc}}
"""

SITE_NAVIGATION_SCRIPT = r"""(() => {
  const peerFragments = new Map(/* page fragments */ []);
  for (const el of document.querySelectorAll('[data-track-tier="2"],[data-track-tier="3"]')) {
    el.dataset.trackTierNum = el.dataset.trackTier;
    el.dataset.trackTier = el.dataset.trackTier === '3' ? 'deep' : 'advanced';
  }
  for (const btn of document.querySelectorAll('[data-masp-search-open]')) {
    btn.addEventListener('click', () => window.dispatchEvent(new CustomEvent('masp:open-search')));
  }
  for (const btn of document.querySelectorAll('[data-masp-conv-toggle]')) {
    btn.addEventListener('click', () => window.dispatchEvent(new CustomEvent('masp:toggle-conventions')));
  }
  for (const btn of document.querySelectorAll('.masp-track-btn[data-track-mode]')) {
    btn.addEventListener('click', () => window.MaspSite?.setTrackMode?.(btn.dataset.trackMode));
  }
  const namedMarker = 'a[name]:not([href])';
  function fragmentTarget() {
    let fragment = location.hash.slice(1);
    try {
      fragment = decodeURIComponent(fragment);
    } catch {
      // A literal percent sign is also valid in an element ID.
    }
    return document.getElementById(fragment) ||
      Array.from(document.getElementsByName(fragment)).find(element => element.matches(namedMarker));
  }
  function canonicalTarget(target) {
    const legacyName = target && !target.id && target.matches(namedMarker);
    if (legacyName) {
      // Markdown wraps a standalone name marker in an empty paragraph.
      const parent = target.parentElement;
      const standalone = parent?.matches('p') && parent.childElementCount === 1 && !parent.textContent.trim();
      target = (standalone ? parent : target).nextElementSibling;
    }
    // Every generated alias sits immediately before its heading or exercise anchor.
    while (target?.classList.contains('anchor-alias')) target = target.nextElementSibling;
    if (legacyName && !target?.matches('h1[id],h2[id],h3[id],h4[id]')) return null;
    return target;
  }
  const topbar = document.querySelector('.topbar');
  const mobileToc = document.querySelector('details.toc-mobile');
  if (mobileToc) {
    for (const link of mobileToc.querySelectorAll('a[href]')) {
      if (!link.hasAttribute('tabindex')) link.tabIndex = 0;
    }
    mobileToc.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || !mobileToc.open) return;
      mobileToc.open = false;
      mobileToc.querySelector('summary').focus();
    });
    mobileToc.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey ||
          event.ctrlKey || event.shiftKey || event.altKey) return;
      if (event.target.closest?.('a[href*="#"]')) mobileToc.open = false;
    });
  }
  if (topbar) {
    const updateClearance = () => {
      const clearance = Math.ceil(topbar.getBoundingClientRect().height) + 8;
      document.documentElement.style.setProperty('--site-anchor-clearance', clearance + 'px');
    };
    let pageWidth = document.documentElement.clientWidth;
    let atFragment = false;
    function trackReadingPosition() {
      if (pageWidth !== document.documentElement.clientWidth) return;
      const anchor = fragmentTarget();
      atFragment = false;
      if (!anchor) return;
      const top = anchor.getBoundingClientRect().top;
      const scrollMargin = parseFloat(getComputedStyle(anchor).scrollMarginTop) || 0;
      atFragment = Math.abs(top - scrollMargin) <= 20;
    }
    updateClearance();
    new ResizeObserver(updateClearance).observe(topbar);
    window.addEventListener('load', trackReadingPosition);
    window.addEventListener('hashchange', trackReadingPosition);
    window.addEventListener('scroll', trackReadingPosition, {passive: true});
    window.addEventListener('resize', () => {
      const nextWidth = document.documentElement.clientWidth;
      if (pageWidth === nextWidth) return;
      pageWidth = nextWidth;
      updateClearance();
      if (atFragment) fragmentTarget()?.scrollIntoView({block: 'start'});
      trackReadingPosition();
    });
    const localFile = location.protocol === 'file:';
    if (localFile || /^https?:$/.test(location.protocol)) {
      function readingFragment() {
        const marker = fragmentTarget();
        const reference = canonicalTarget(marker);
        const heading = reference?.matches('h1[id],h2[id],h3[id],h4[id]');
        const figureOrExercise = reference?.matches('a[id]:not([href])') && /^(?:fig-\d+|e\d{2}-\d{2})$/.test(reference.id);
        return heading || figureOrExercise ? {marker, reference} : null;
      }
      let activeEntryKey;
      let legacyEntryId;
      function writeLegacyState(fields) {
        try {
          history.replaceState({...history.state, ...fields}, '');
        } catch (error) {
          if (error.name !== 'SecurityError') throw error;
        }
      }
      function trackHeadingEntry() {
        const entry = window.navigation?.currentEntry;
        activeEntryKey = entry?.url === location.href ? entry?.key : '';
        legacyEntryId = undefined;
        if (activeEntryKey || !readingFragment()) return;
        // Establish ownership before pagehide, when the browser may already expose its destination.
        legacyEntryId = history.state?.siteReadingEntry;
        if (!legacyEntryId) {
          legacyEntryId = Math.random().toString(36).slice(2);
          writeLegacyState({siteReadingEntry: legacyEntryId});
        }
      }
      trackHeadingEntry();
      window.addEventListener('hashchange', trackHeadingEntry);
      function headingStorageKey() {
        return activeEntryKey ? 'tutorial-heading:' + activeEntryKey : '';
      }
      function unpackPosition(saved) {
        if (typeof saved === 'string') return {hash: saved};
        return Number.isFinite(saved?.top) && Number.isFinite(saved?.width) ? saved : null;
      }
      function rememberedHeading() {
        const key = headingStorageKey();
        if (key) {
          try {
            const saved = sessionStorage.getItem(key);
            if (!saved) return null;
            return unpackPosition(saved.startsWith('#') ? saved : JSON.parse(saved));
          } catch (error) {
            if (error.name === 'SyntaxError') return null;
            if (error.name !== 'SecurityError') throw error;
          }
        }
        return unpackPosition(history.state?.siteHeadingAnchor);
      }
      // Recreated pages may restore scroll before the formulas finish changing the layout.
      window.addEventListener('pagehide', () => {
        const target = readingFragment();
        if (!target) return;
        const gap = parseFloat(getComputedStyle(target.marker).scrollMarginTop) || 0;
        const onAnchor = Math.abs(target.marker.getBoundingClientRect().top - gap) <= 2;
        const position = onAnchor ? location.hash : {
          hash: location.hash,
          top: target.reference.getBoundingClientRect().top,
          width: document.documentElement.clientWidth,
        };
        // WebKit can lose history.state and expose the destination entry before pagehide.
        const key = headingStorageKey();
        if (key) {
          try {
            const text = onAnchor ? position : JSON.stringify(position);
            sessionStorage.setItem(key, text);
            return;
          } catch (error) {
            if (error.name !== 'SecurityError' && error.name !== 'QuotaExceededError') throw error;
          }
          if (window.navigation?.currentEntry?.key !== activeEntryKey) return;
        } else if (!legacyEntryId || history.state?.siteReadingEntry !== legacyEntryId) {
          return;
        }
        if (history.state?.siteHeadingAnchor !== position) writeLegacyState({siteHeadingAnchor: position});
      });
      window.addEventListener('pageshow', event => {
        trackHeadingEntry();
        const hash = location.hash;
        const restore = event.persisted ? localFile : performance.getEntriesByType('navigation')[0]?.type === 'back_forward';
        if (!hash || !restore) return;
        const position = rememberedHeading();
        const entryKey = activeEntryKey;
        const legacyEntry = legacyEntryId;
        if (position?.hash !== hash) return;

        const pending = new AbortController();
        const options = {passive: true, signal: pending.signal};
        const cancel = () => pending.abort();
        for (const type of ['wheel', 'pointerdown', 'touchmove', 'hashchange', 'pagehide']) {
          window.addEventListener(type, cancel, options);
        }
        window.addEventListener('keydown', event => {
          if (['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', ' '].includes(event.key)) cancel();
        }, options);
        function restoreReadingPosition() {
          if (pending.signal.aborted) return;
          cancel();
          if (location.hash !== hash || (entryKey && window.navigation?.currentEntry?.key !== entryKey)) return;
          if (legacyEntry && history.state?.siteReadingEntry !== legacyEntry) return;
          const target = readingFragment();
          if (!target) return;
          const top = target.reference.getBoundingClientRect().top;
          if (position.width !== undefined) {
            const drift = top - position.top;
            if (document.documentElement.clientWidth === position.width && Math.abs(drift) > 2) {
              window.scrollBy(0, drift);
            }
          } else if (top < topbar.getBoundingClientRect().bottom) {
            target.marker.scrollIntoView({block: 'start', inline: 'nearest'});
          }
        }
        const afterLayout = () => requestAnimationFrame(() => requestAnimationFrame(restoreReadingPosition));
        Promise.resolve(window.MathJax?.startup?.promise).then(afterLayout, afterLayout);
      });
    }
  }
  for (const link of document.querySelectorAll('a[data-lang-peer]')) {
    const isCourseLink = link.classList.contains('course-lang');
    const peer = link.dataset.langPeer;
    link.href = peer;
    if (!isCourseLink && !link.classList.contains('lang-switch')) continue;
    const keepSharedPosition = () => {
      const target = canonicalTarget(fragmentTarget());
      const sharedAnchor = target?.id === 'main-content' || (isCourseLink && target?.closest('.course'));
      const translated = peerFragments.get(target?.id) || (sharedAnchor ? target.id : '');
      link.href = peer + (translated ? '#' + encodeURIComponent(translated) : '');
    };
    keepSharedPosition();
    window.addEventListener('hashchange', keepSharedPosition);
  }
})();"""


PAGE = """<!DOCTYPE html><html lang="zh-CN" data-lang="zh" data-page-id="" data-asset-prefix="assets/"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2032%2032'%3E%3Crect%20width='32'%20height='32'%20rx='7'%20fill='%231F5A92'/%3E%3Cpath%20d='M5%2015c3-6%206-6%209%200s6%206%209%200%204-3%204-3'%20fill='none'%20stroke='%23FAF8F3'%20stroke-width='2.6'%20stroke-linecap='round'/%3E%3Ccircle%20cx='7'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='13'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='19'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3Ccircle%20cx='25'%20cy='24'%20r='2'%20fill='%23FAF8F3'/%3E%3C/svg%3E">
<title>{title} · 麦克风阵列信号处理教程</title>
<meta name="source-digest" content="{source_digest}"><style>{css}</style>
<link rel="stylesheet" href="assets/style.css">
<script>
{inline_layout_script}
window.MathJax = {{loader: {{load: ['[tex]/boldsymbol']}}, tex: {{inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$']], packages: {{'[+]': ['boldsymbol']}}}}, svg: {{fontCache: 'local'}}, startup: {{pageReady: () => MathJax.startup.defaultPageReady().then(() => document.fonts.ready).then(() => ArrayTutorialLayout.apply())}}}};
</script>
<script defer src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"></script>
</head><body id="top" data-lang="zh" data-page-id="" data-asset-prefix="assets/"><a class="skip-link" tabindex="0" href="#main-content">跳到正文</a>
<header class="topbar"><span><a href="{home_href}">🏠 首页</a> &nbsp;/&nbsp; {crumb}</span><div class="topbar-tools"><button type="button" class="masp-tool-btn" data-masp-search-open="1" aria-label="全站检索"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg><span>检索</span><kbd>⌘K</kbd></button><div class="masp-track-group" role="group" aria-label="阅读轨道"><button type="button" class="masp-track-btn" data-track-mode="core" aria-pressed="false">精读</button><button type="button" class="masp-track-btn" data-track-mode="standard" aria-pressed="false">标准</button><button type="button" class="masp-track-btn is-active" data-track-mode="full" aria-pressed="true">完整</button></div><button type="button" class="masp-tool-btn" data-masp-conv-toggle="1" aria-label="符号约定"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 2L14 13H2L8 2z"/><path d="M8 6.5v3M8 11.2h.01"/></svg><span>符号约定</span><kbd>Alt+C</kbd></button><a class="lang-switch" tabindex="0" href="{en_url}" data-lang-peer="{en_peer}" lang="en" hreflang="en">English</a></div></header>
<div class="wrap"><nav class="side" aria-label="全书目录">{sidebar}</nav>
<main class="main" id="main-content" tabindex="-1">
<details class="toc-mobile"><summary>本页目录</summary><nav aria-label="本页目录">{toc}</nav></details>
{body}{pn}
<footer class="foot"><a href="index.html">首页</a> · <a href="index.html#course-labs">7 大互动实验室</a> · <a href="../dist/microphone-array-tutorial.pdf">合订本 PDF</a> · <a href="research/index.html">源码研究</a> · <a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub 仓库</a> · <a href="https://github.com/nanless/microphone-array-tutorial/blob/main/LICENSE" target="_blank" rel="noopener">开源许可</a></footer>
</main><!--MASP_TOC_RAIL--></div><a class="topbtn" href="#top" title="回顶部" aria-label="回到页面顶部">↑</a>
<script>{site_navigation_script}</script>
<script defer src="assets/i18n_zh.js"></script>
<script defer src="assets/app.js"></script>
<script defer src="assets/search.js"></script>
<script defer src="assets/glossary.js"></script>
<script defer src="assets/audio_compare.js"></script>
</body></html>
"""


REAL_AUDIO_WAVS = {
    "demand_nriver_16ch_10s.wav", "demand_nriver_ch01_10s.wav",
    "demand_nriver_mean02_10s.wav", "demand_nriver_mean16_10s.wav",
}
REAL_AUDIO_FILES = REAL_AUDIO_WAVS | {"MANIFEST.json", "ATTRIBUTION.txt", "LICENSE.txt", "README.md"}
REAL_AUDIO_SOURCE_LINKS = {
    "../core/real_recordings.py": REPOSITORY_BLOB_BASE + "codes/chapters/ch02/core/real_recordings.py",
    "../examples/prepare_real_recordings.py": REPOSITORY_BLOB_BASE + "codes/chapters/ch02/examples/prepare_real_recordings.py",
}
ROOM_AUDIO_EXTRA = {"MANIFEST.json", "ROOM_RESULTS.png", "RESULTS.json"}
TRACKING_AUDIO_WAVS = {"source.wav": 1, "array_noisy.wav": 2}
MOVING_AUDIO_WAVS = {"source.wav": 1, "static_array.wav": 2, "moving_array.wav": 2}
GSS_AUDIO_WAVS = {"source_1.wav": 1, "source_2.wav": 1, "mixture.wav": 2,
                  "enhanced_correct.wav": 1, "enhanced_missed.wav": 1}
BINAURAL_AUDIO_WAVS = {"reference.wav", "itd_only.wav", "ild_only.wav",
                       "consistent.wav", "conflicting.wav"}


def publish_real_audio_readme(source_text, destination):
    """Retain local media links while making chapter code links work on the site."""
    import markdown

    published = source_text
    for local, remote in REAL_AUDIO_SOURCE_LINKS.items():
        token = f"]({local})"
        if published.count(token) != 1:
            raise ValueError(f"真实录音说明缺少唯一的源码链接：{local}")
        published = published.replace(token, f"]({remote})")

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.hrefs = []

        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.hrefs.extend(value for key, value in attrs if key == "href")

    links = Links()
    links.feed(markdown.markdown(published, extensions=["tables"]))
    for href in links.hrefs:
        parsed = urlsplit(href)
        if parsed.netloc and not parsed.scheme:
            raise ValueError(f"真实录音发布说明含无协议外部链接：{href}")
        if parsed.scheme:
            if parsed.scheme not in ALLOWED_LINK_SCHEMES:
                raise ValueError(f"真实录音发布说明含不安全链接：{href}")
            continue
        if not parsed.path:
            continue
        target = (destination / unquote(parsed.path)).resolve()
        if (parsed.path.startswith("/") or
                not target.is_relative_to(destination.parent.resolve()) or
                not target.is_file()):
            raise ValueError(f"真实录音发布说明含失效的本地链接：{href}")
    return published


def stage_real_audio(source, destination):
    """Stage a fixed data release with attribution, separate from synthetic audio."""
    _preflight_asset_stage(source, destination, REAL_AUDIO_FILES)
    manifest = _read_asset_manifest(source / "MANIFEST.json", per_channel_rms=True)
    records = manifest["files"]
    if len(records) != 4 or {r["file"] for r in records} != REAL_AUDIO_WAVS:
        raise ValueError("真实录音清单必须匹配四个独立发布文件")
    if {p.name for p in source.iterdir() if p.is_file()} != REAL_AUDIO_FILES:
        raise ValueError("真实录音文件或许可集合不符")
    for record in records:
        path = source / record["file"]
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError("真实录音摘要不符")
    for name in ("ATTRIBUTION.txt", "LICENSE.txt"):
        if not (source / name).read_text(encoding="utf-8").strip():
            raise ValueError("真实录音署名或许可为空")
    destination.mkdir()
    for name in sorted(REAL_AUDIO_FILES):
        if (source / name).is_symlink():
            raise ValueError("真实录音发布文件不能为符号链接")
        if name != "README.md":
            shutil.copy2(source / name, destination / name)
    published_readme = publish_real_audio_readme(
        (source / "README.md").read_text(encoding="utf-8"), destination)
    (destination / "README.md").write_text(published_readme, encoding="utf-8")
    return REAL_AUDIO_FILES.copy()


def stage_room_audio(source, destination):
    """Stage the separately generated, fixed-room synthetic experiment."""
    from codes.chapters.appendix_b.examples.check_room_assets import check_assets
    from codes.chapters.appendix_b.examples.room_srp_exercise import ordinary_path
    ordinary_path(destination, directory=True)
    if destination.exists():
        raise ValueError("room staging destination already exists")
    check_assets(source)
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    records = manifest["files"]
    names = [record["file"] for record in records]
    if (len(records) != 18 or len(names) != len(set(names)) or
            any(not re.fullmatch(r"[a-z0-9_]+\.wav", name) for name in names)):
        raise ValueError("房间音频清单必须列出18个安全且不重复的WAV文件")
    roles = {(record["case"], record["role"]) for record in records}
    cases = {record["case"] for record in records}
    if len(cases) != 6 or roles != {(case, role) for case in cases
                                     for role in ("source", "direct", "full")}:
        raise ValueError("房间音频必须为六组源/直达/完整三联样本")
    names = set(names) | ROOM_AUDIO_EXTRA
    if {path.name for path in source.iterdir() if path.is_file()} != names:
        raise ValueError("房间音频目录文件集合与清单不符")
    if not (source / "ROOM_RESULTS.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("房间结果图不是 PNG")
    report = json.loads((source / "RESULTS.json").read_text(encoding="utf-8"))
    if (report.get("schema_version") != 1 or
            report.get("status") != "pyroomacoustics_simulation_executed" or
            report.get("actual_max_order") != manifest.get("max_order") or
            report.get("generator", {}).get("path") != "codes/chapters/appendix_b/examples/room_srp_exercise.py" or
            report["generator"].get("sha256") != hashlib.sha256(
                (ROOT / "codes/chapters/appendix_b/examples/room_srp_exercise.py").read_bytes()).hexdigest() or
            report.get("assets", {}).get("figure", {}).get("sha256") != hashlib.sha256(
                (source / "ROOM_RESULTS.png").read_bytes()).hexdigest() or
            report["assets"].get("audio_manifest", {}).get("sha256") != hashlib.sha256(
                (source / "MANIFEST.json").read_bytes()).hexdigest() or
            len(report.get("results", [])) != 6):
        raise ValueError("房间结果报告与生成源、结果图或音频清单不符")
    for record in records:
        path = source / record["file"]
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"房间音频摘要不符：{path.name}")
    destination.mkdir()
    for name in sorted(names):
        if (source / name).is_symlink():
            raise ValueError("房间样本发布文件不能为符号链接")
        shutil.copy2(source / name, destination / name)
    return names


def stage_moving_audio(source, destination):
    """按独立清单核对连续运动合成 PCM，避免发布缺失或错配样本。"""
    import wave
    expected = set(MOVING_AUDIO_WAVS) | {"MANIFEST.json"}
    _check_tracking_members(source, expected)
    manifest = _read_tracking_manifest(source / "MANIFEST.json")
    records = manifest["files"]
    if set(records) != set(MOVING_AUDIO_WAVS):
        raise ValueError("移动声源清单文件集合不符")
    if {path.name for path in source.iterdir() if path.is_file()} != expected:
        raise ValueError("移动声源目录文件集合不符")
    if (manifest["sample_rate_hz"] != 16000
            or manifest["model"].find("free field") < 0):
        raise ValueError("移动声源采样率或模型说明不符")
    source_paths = {"codes/chapters/ch09/examples/moving_source_audio.py",
                    "codes/chapters/ch09/core/moving_source.py",
                    "codes/chapters/ch00/core/audio_samples.py",
                    "codes/chapters/ch00/io_contracts.py",
                    "codes/chapters/ch02/core/conventions.py"}
    if set(manifest.get("source_sha256", {})) != source_paths:
        raise ValueError("移动声源生成源码清单不完整")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"移动声源生成源码已变化：{name}")
    for name, channels in MOVING_AUDIO_WAVS.items():
        path = source / name
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != records[name]["sha256"]:
            raise ValueError(f"移动声源音频摘要不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (
                        16000, channels, 2, records[name]["samples_per_channel"], "NONE"):
                raise ValueError(f"移动声源 PCM 格式不符：{name}")
    from codes.chapters.ch09.examples.moving_source_audio import generate, _validate_directory
    generate(source, check=True)
    _validate_directory(destination, expected, check=False)
    _validate_publish_targets([destination / name for name in expected], boundary=destination.parent)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected



def stage_binaural_audio(source, destination):
    """Publish five independent time/level cue fixtures with complete tails."""
    _preflight_asset_stage(source, destination, BINAURAL_AUDIO_WAVS | {"MANIFEST.json"})
    import wave
    expected = BINAURAL_AUDIO_WAVS | {"MANIFEST.json"}
    if (source.is_symlink() or {p.name for p in source.iterdir()} != expected
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError("双耳线索目录必须恰含五份普通WAV及独立清单")
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    if (set(manifest["files"]) != BINAURAL_AUDIO_WAVS
            or manifest["sample_rate_hz"] != 16000
            or manifest["common_export_gain"] != 1):
        raise ValueError("双耳线索清单集合、采样率或共同增益不符")
    required_sources = {"codes/chapters/ch01/core/binaural_cues.py",
                        "codes/chapters/ch01/examples/generate_binaural_cues.py",
                        "codes/chapters/ch00/core/audio_samples.py",
                        'codes/chapters/ch00/io_contracts.py'}
    if set(manifest["source_sha256"]) != required_sources:
        raise ValueError("双耳线索必须记录真实生成源与PCM编码源")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"双耳线索生成源摘要过期：{name}")
    for name in BINAURAL_AUDIO_WAVS:
        path, record = source / name, manifest["files"][name]
        if (record["channels"] != 2 or record["samples_per_channel"] != 32008
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"双耳线索摘要或参数不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (16000, 2, 2, 32008, "NONE"):
                raise ValueError(f"双耳线索PCM格式不符：{name}")
            if len(wav.readframes(32008)) != 32008 * 2 * 2:
                raise ValueError(f"双耳线索PCM数据截断：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_spectral_audio(source, destination):
    """Publish four complete known-FIR/source-spectrum controls after read-only replay."""
    expected = SPECTRAL_AUDIO_WAVS | {'MANIFEST.json'}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch01.examples.generate_spectral_cues import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_sweep_audio(source, destination):
    """Publish four digital excitation/response controls after current-source replay."""
    expected = SWEEP_AUDIO_WAVS | {'MANIFEST.json'}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch02.examples.generate_sweep_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_baseline_audio(source, destination):
    """Publish six known-direction geometry/time controls after full source replay."""
    expected = BASELINE_AUDIO_WAVS | {'MANIFEST.json'}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch03.examples.generate_baseline_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_reflection_audio(source, destination):
    """Publish four coherent-reflection controls after full source replay."""
    expected = REFLECTION_AUDIO_WAVS | {'MANIFEST.json'}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch04.examples.generate_reflection_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_binaural_beamforming_audio(source, destination):
    """Copy only verified, deterministically replayable stereo controls."""
    from codes.chapters.ch05.examples.binaural_beamforming_demo import check_assets
    expected = BINAURAL_BEAMFORMING_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    check_assets(source)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_phase_audio(source, destination):
    """Publish the exact known-component phase controls after read-only replay."""
    _preflight_asset_stage(source, destination, PHASE_AUDIO_WAVS | {'MANIFEST.json'})
    from codes.chapters.ch05.examples.generate_phase_audio import check_assets
    check_assets(source)
    expected = PHASE_AUDIO_WAVS | {'MANIFEST.json'}
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_stft_audio(source, destination):
    """Publish three independent finite-window convolution fixtures with complete tails."""
    _preflight_asset_stage(source, destination, STFT_AUDIO_WAVS | {"MANIFEST.json"})
    import wave
    expected = STFT_AUDIO_WAVS | {"MANIFEST.json"}
    if (source.is_symlink() or {p.name for p in source.iterdir()} != expected
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError("STFT卷积目录必须恰含三份普通WAV及独立清单")
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    if (set(manifest["files"]) != STFT_AUDIO_WAVS
            or manifest["sample_rate_hz"] != 16000
            or manifest["common_export_gain"] != 1):
        raise ValueError("STFT卷积清单集合、采样率或共同增益不符")
    required_sources = {"codes/chapters/ch02/core/stft_convolution.py",
                        "codes/chapters/ch02/examples/generate_stft_convolution.py",
                        "codes/chapters/ch02/core/spectral.py",
                        "codes/chapters/ch02/core/conventions.py",
                        "codes/chapters/ch00/core/audio_samples.py",
                        'codes/chapters/ch00/io_contracts.py'}
    if set(manifest["source_sha256"]) != required_sources:
        raise ValueError("STFT卷积必须记录真实生成源与PCM编码源")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"STFT卷积生成源摘要过期：{name}")
    for name in STFT_AUDIO_WAVS:
        path, record = source / name, manifest["files"][name]
        if (record["channels"] != 1 or record["samples_per_channel"] != 32320
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"STFT卷积摘要或参数不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (16000, 1, 2, 32320, "NONE"):
                raise ValueError(f"STFT卷积PCM格式不符：{name}")
            if len(wav.readframes(32320)) != 32320 * 1 * 2:
                raise ValueError(f"STFT卷积PCM数据截断：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_geometry_audio(source, destination):
    """Publish three multichannel geometry fixtures with full propagation envelopes."""
    _preflight_asset_stage(source, destination, set(GEOMETRY_AUDIO_WAVS) | {"MANIFEST.json"})
    import wave
    expected = set(GEOMETRY_AUDIO_WAVS) | {"MANIFEST.json"}
    if (source.is_symlink() or {p.name for p in source.iterdir()} != expected
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError("多频几何目录必须恰含三份普通WAV及独立清单")
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    if (set(manifest["files"]) != set(GEOMETRY_AUDIO_WAVS)
            or manifest["sample_rate_hz"] != 32000
            or manifest["common_export_gain"] != 1):
        raise ValueError("多频几何清单集合、采样率或共同增益不符")
    required_sources = {"codes/chapters/ch03/core/geometry_audio.py",
                        "codes/chapters/ch03/examples/generate_geometry_audio.py",
                        "codes/chapters/ch03/core/geometry.py",
                        "codes/chapters/ch02/core/conventions.py",
                        "codes/chapters/ch00/core/audio_samples.py",
                        'codes/chapters/ch00/io_contracts.py'}
    if set(manifest["source_sha256"]) != required_sources:
        raise ValueError("多频几何必须记录真实生成源与PCM编码源")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"多频几何生成源摘要过期：{name}")
    for name in set(GEOMETRY_AUDIO_WAVS):
        path, record = source / name, manifest["files"][name]
        if (record["channels"] != GEOMETRY_AUDIO_WAVS[name] or record["samples_per_channel"] != 64000
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"多频几何摘要或参数不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (32000, GEOMETRY_AUDIO_WAVS[name], 2, 64000, "NONE"):
                raise ValueError(f"多频几何PCM格式不符：{name}")
            if len(wav.readframes(64000)) != 64000 * GEOMETRY_AUDIO_WAVS[name] * 2:
                raise ValueError(f"多频几何PCM数据截断：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_focus_audio(source, destination):
    """Publish four known-unitary focusing fixtures with complete propagation tails."""
    _preflight_asset_stage(source, destination, set(FOCUS_AUDIO_WAVS) | {"MANIFEST.json"})
    import wave
    expected = set(FOCUS_AUDIO_WAVS) | {"MANIFEST.json"}
    if (source.is_symlink() or {p.name for p in source.iterdir()} != expected
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError("已知酉聚焦目录必须恰含四份普通WAV及独立清单")
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    if (set(manifest["files"]) != set(FOCUS_AUDIO_WAVS)
            or manifest["sample_rate_hz"] != 16000
            or manifest["common_export_gain"] != 1):
        raise ValueError("已知酉聚焦清单集合、采样率或共同增益不符")
    required_sources = {"codes/chapters/ch04/core/focus_audio.py",
                        "codes/chapters/ch04/examples/generate_focus_audio.py",
                        "codes/chapters/ch03/core/geometry.py",
                        "codes/chapters/ch02/core/conventions.py",
                        "codes/chapters/ch00/core/audio_samples.py",
                        'codes/chapters/ch00/io_contracts.py'}
    if set(manifest["source_sha256"]) != required_sources:
        raise ValueError("已知酉聚焦必须记录真实生成源与PCM编码源")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"已知酉聚焦生成源摘要过期：{name}")
    for name in set(FOCUS_AUDIO_WAVS):
        path, record = source / name, manifest["files"][name]
        if (record["channels"] != FOCUS_AUDIO_WAVS[name] or record["samples_per_channel"] != 32024
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"已知酉聚焦摘要或参数不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (16000, FOCUS_AUDIO_WAVS[name], 2, 32024, "NONE"):
                raise ValueError(f"已知酉聚焦PCM格式不符：{name}")
            if len(wav.readframes(32024)) != 32024 * FOCUS_AUDIO_WAVS[name] * 2:
                raise ValueError(f"已知酉聚焦PCM数据截断：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_derivative_audio(source, destination):
    """Validate and copy E05-14 derivative-constraint assets; numerical scores are checked by the generator."""
    _preflight_asset_stage(source, destination, set(DERIVATIVE_AUDIO_WAVS) | {"MANIFEST.json"})
    import wave
    expected = set(DERIVATIVE_AUDIO_WAVS) | {"MANIFEST.json"}
    if (source.is_symlink() or {p.name for p in source.iterdir()} != expected
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError("导数约束目录必须恰含四份普通WAV及独立清单")
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    if (set(manifest["files"]) != set(DERIVATIVE_AUDIO_WAVS)
            or manifest["sample_rate_hz"] != 16000 or manifest["samples_per_channel"] != 32002
            or manifest["common_export_gain"] != 1):
        raise ValueError("导数约束清单集合、采样率、完整长度或共同增益不符")
    required_sources = {"codes/chapters/ch05/core/derivative_audio.py",
                        "codes/chapters/ch05/examples/generate_derivative_audio.py",
                        "codes/chapters/ch05/core/beamforming.py",
                        "codes/chapters/ch04/core/covariance.py",
                        "codes/chapters/ch03/core/geometry.py",
                        "codes/chapters/ch02/core/conventions.py",
                        "codes/chapters/ch00/core/audio_samples.py",
                        'codes/chapters/ch00/io_contracts.py'}
    if set(manifest["source_sha256"]) != required_sources:
        raise ValueError("导数约束必须记录七个真实生成源")
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"导数约束生成源摘要过期：{name}")
    for name, channels in DERIVATIVE_AUDIO_WAVS.items():
        path, record = source / name, manifest["files"][name]
        if (record["sample_rate_hz"] != 16000 or record["channels"] != channels
                or record["samples_per_channel"] != 32002
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"导数约束摘要或参数不符：{name}")
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (16000, channels, 2, 32002, "NONE"):
                raise ValueError(f"导数约束PCM格式不符：{name}")
            if len(wav.readframes(32002)) != 32002*channels*2:
                raise ValueError(f"导数约束PCM数据截断：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_apa_audio(source, destination):
    """Read and validate six real PCM files before atomic publication."""
    _preflight_asset_stage(source, destination, APA_AUDIO_WAVS | {"MANIFEST.json"})
    import sys
    if str(ROOT.resolve()) not in sys.path:
        sys.path.insert(0, str(ROOT.resolve()))
    from codes.chapters.ch06.examples.generate_apa_audio import check_assets
    check_assets(source, replay=True)
    expected = APA_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_reference_audio(source, destination):
    """Publish six known playback-gain/tail controls after complete read-only replay."""
    expected = REFERENCE_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch06.examples.generate_reference_audio import check_assets
    check_assets(source)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_delay_audio(source, destination):
    """Publish known source-time controls after complete read-only replay."""
    expected = DELAY_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch07.examples.generate_delay_audio import check_assets
    check_assets(source)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_css_audio(source, destination):
    """Publish fixed-slot polarity/gain controls after complete read-only replay."""
    expected = CSS_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch08.examples.generate_css_audio import check_assets
    check_assets(source)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_mint_audio(source, destination):
    """Validate independent known-path inverse PCM before publication."""
    _preflight_asset_stage(source, destination, set(MINT_AUDIO_WAVS) | {"MANIFEST.json"})
    import sys
    if str(ROOT.resolve()) not in sys.path:
        sys.path.insert(0, str(ROOT.resolve()))
    from codes.chapters.ch07.examples.mint_teaching_demo import check_assets
    # Actual PCM scoring is followed by pure in-memory replay so all published
    # float decomposition and numerical metadata bind to the current sources.
    check_assets(source, replay=True)
    expected = set(MINT_AUDIO_WAVS) | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_mask_audio(source, destination):
    """Validate actual PCM and replay the fixed FFT representation experiment."""
    _preflight_asset_stage(source, destination, MASK_AUDIO_WAVS | {"MANIFEST.json"})
    import sys
    if str(ROOT.resolve()) not in sys.path:
        sys.path.insert(0, str(ROOT.resolve()))
    from codes.chapters.ch08.examples.mask_representation_demo import check_assets
    check_assets(source, replay=True)
    expected = MASK_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_noise_audio(source, destination):
    """Publish only the fully replayed six-file noise-mismatch experiment."""
    _preflight_asset_stage(source, destination, NOISE_AUDIO_WAVS | {"MANIFEST.json"})
    from codes.chapters.ch10.examples.generate_noise_mismatch import check_assets, validate_asset_directory
    check_assets(source)
    validate_asset_directory(destination, check=False)
    expected = NOISE_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_channel_audio(source, destination):
    """Publish the six known-channel-failure PCM controls after full replay."""
    expected = CHANNEL_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch10.examples.generate_channel_audio import check_assets
    check_assets(source)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    check_assets(destination)
    return expected


def stage_scenario_audio(source, destination):
    """Publish the replayed eight-WAV chapter-11 scenario comparison."""
    _preflight_asset_stage(source, destination, SCENARIO_AUDIO_WAVS | {"MANIFEST.json"})
    from codes.chapters.ch11.examples.generate_selection_audio import check_assets, validate_asset_directory
    check_assets(source)
    validate_asset_directory(destination, check=False)
    expected = SCENARIO_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_weighted_audio(source, destination):
    """Publish only the replayed known-noise, five-WAV Appendix-A fixture."""
    _preflight_asset_stage(source, destination, WEIGHTED_AUDIO_WAVS | {"MANIFEST.json"})
    from codes.chapters.appendix_a.examples.generate_weighted_audio import (
        check_assets, validate_asset_directory,
    )
    check_assets(source)
    validate_asset_directory(destination, check=False)
    expected = WEIGHTED_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_response_audio(source, destination):
    """Publish the replayed five-WAV, equal-RIR-DRR Appendix-B fixture."""
    _preflight_asset_stage(source, destination, RESPONSE_AUDIO_WAVS | {"MANIFEST.json"})
    from codes.chapters.appendix_b.examples.generate_response_audio import (
        check_assets, validate_asset_directory,
    )
    check_assets(source)
    validate_asset_directory(destination, check=False)
    expected = RESPONSE_AUDIO_WAVS | {"MANIFEST.json"}
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_imaging_audio(source, destination):
    """Publish the five complete, replayed imaging snapshot fixtures."""
    expected = IMAGING_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch12.examples.generate_imaging_audio import check_assets
    check_assets(source)
    from codes.chapters.ch00.io_contracts import validate_asset_directory as validate_imaging
    validate_imaging(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_distributed_audio(source, destination):
    """Publish seventeen fully replayed covariance/transport teaching WAVs."""
    expected = DISTRIBUTED_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch13.examples.generate_distributed_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_wearable_audio(source, destination):
    """Publish six fully replayed wearable/spatial teaching WAVs."""
    expected = WEARABLE_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch14.examples.generate_wearable_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def stage_tse_audio(source, destination):
    """Publish six fully replayed near-field bubble / TSE teaching WAVs."""
    expected = TSE_AUDIO_WAVS | {"MANIFEST.json"}
    _preflight_asset_stage(source, destination, expected)
    from codes.chapters.ch15.examples.generate_tse_audio import check_assets
    check_assets(source)
    validate_asset_directory(destination, expected, check=False)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def _check_tracking_members(folder, expected):
    """Reject unexpected directories as well as linked or special members."""
    if (folder.is_symlink() or not folder.is_dir()
            or {p.name for p in folder.iterdir()} != set(expected)
            or any(p.is_symlink() or not p.is_file() for p in folder.iterdir())):
        raise ValueError(f"移动/追踪音频目录文件集合或普通文件类型不符：{folder}")


def _read_tracking_manifest(path):
    """Strict JSON: reject duplicate fields, non-finite values and overflow."""
    import math

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"音频清单重复字段：{key}")
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f"音频清单含非有限数：{value}")

    def finite(value):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("音频清单数值溢出或非有限")
        if isinstance(value, dict):
            for item in value.values():
                finite(item)
        elif isinstance(value, list):
            for item in value:
                finite(item)

    result = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs,
                        parse_constant=constant)
    if not isinstance(result, dict):
        raise ValueError("音频清单根必须为对象")
    finite(result)
    return result


def stage_tracking_audio(source, destination):
    """Validate the independent PCM-to-observation experiment before publishing."""
    import wave
    expected = set(TRACKING_AUDIO_WAVS) | {"MANIFEST.json"}
    _check_tracking_members(source, expected)
    manifest = _read_tracking_manifest(source/"MANIFEST.json")
    if set(manifest["files"]) != set(TRACKING_AUDIO_WAVS) or manifest["sample_rate_hz"] != 16000:
        raise ValueError("追踪音频清单集合或采样率不符")
    for name, channels in TRACKING_AUDIO_WAVS.items():
        path, record = source/name, manifest["files"][name]
        if (record["channels"] != channels or record["samples_per_channel"] != 32000
                or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"追踪音频摘要或参数不符：{name}")
        with wave.open(str(path),"rb") as wav:
            if (wav.getframerate(),wav.getnchannels(),wav.getsampwidth(),
                    wav.getnframes(),wav.getcomptype()) != (16000,channels,2,32000,"NONE"):
                raise ValueError(f"追踪音频PCM格式不符：{name}")
    from codes.chapters.ch09.examples.chapter09_tracking_audio import generate, _validate_directory
    generate(source, check=True)
    _validate_directory(destination, expected, check=False)
    _validate_publish_targets([destination / name for name in expected], boundary=destination.parent)
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source/name,destination/name)
    return expected

def stage_gss_audio(source, destination):
    """核对受控 GSS 教学链的五路 PCM 与可复算中间状态。"""
    _preflight_asset_stage(source, destination, set(GSS_AUDIO_WAVS) | {"STATE.npz", "MANIFEST.json"})
    import sys
    if str(ROOT.resolve()) not in sys.path:
        sys.path.insert(0, str(ROOT.resolve()))
    from codes.chapters.ch08.examples.gss_teaching_demo import generate
    generate(source, check=True)
    import wave
    import zipfile
    manifest = _read_asset_manifest(source / "MANIFEST.json")
    records = manifest["files"]
    expected = set(GSS_AUDIO_WAVS) | {"STATE.npz", "MANIFEST.json"}
    if (set(records) != expected - {"MANIFEST.json"}
            or {p.name for p in source.iterdir() if p.is_file()} - {"README.md"} != expected
            or manifest["sample_rate_hz"] != 16000):
        raise ValueError("GSS 独立清单、文件集合或采样率不符")
    source_paths = {"codes/chapters/ch08/examples/gss_teaching_demo.py",
                    "codes/chapters/ch08/core/gss_teaching.py",
                    "codes/chapters/ch08/core/separation.py",
                    "codes/chapters/ch02/core/spectral.py",
                    "codes/chapters/ch02/core/conventions.py",
                    "codes/chapters/ch00/core/audio_samples.py",
                    "codes/chapters/ch07/core/dereverberation.py",
                    'codes/chapters/ch00/io_contracts.py'}
    if set(manifest.get("generator_inputs", {})) != source_paths:
        raise ValueError("GSS 生成源码清单不完整")
    for name, digest in manifest["generator_inputs"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"GSS 生成源码已变化：{name}")
    for name in expected - {"MANIFEST.json"}:
        path = source / name
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != records[name]["sha256"]:
            raise ValueError(f"GSS 资产摘要不符：{name}")
        if name == "STATE.npz":
            if not zipfile.is_zipfile(path):
                raise ValueError("GSS 中间状态不是 NPZ")
            continue
        with wave.open(str(path), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (
                        16000, GSS_AUDIO_WAVS[name], 2,
                        records[name]["samples_per_channel"], "NONE"):
                raise ValueError(f"GSS PCM 格式不符：{name}")
    destination.mkdir()
    for name in sorted(expected):
        shutil.copy2(source / name, destination / name)
    return expected


def clean_label(text):
    protected, repo = shield_math(text)
    protected = re.sub(r"!\[.*?\]\(.*?\)", "", protected)
    protected = re.sub(r"[`*_~]", "", protected)
    protected = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", protected)
    restored = repo.substitute(protected)
    return re.sub(r"\s+", " ", restored).strip()


def source_digest():
    """站点正文与构建器的稳定摘要，用于拒绝陈旧生成物。"""
    from scripts.figure_report_contracts import FIGURE_REPORTS
    digest = hashlib.sha256()
    # Use the repository's case-sensitive path order on every host.
    path_order = lambda path: path.parts
    paths = sorted(SRC.glob("*.md"), key=path_order)
    paths += [RESEARCH_ROOT / name for name, _ in RESEARCH]
    paths += [SRC_EN / HOME_FNAME] + [SRC_EN / name for name, _ in CHAPTERS]
    paths += [RESEARCH_EN_ROOT / name for name, _ in RESEARCH]
    paths += [src for src, *_ in COMPANION_PAGES_ZH if src.is_file()]
    paths += [src for src, *_ in COMPANION_PAGES_EN if src.is_file()]
    paths += sorted((p for p in MICRO_TOYS_ROOT.glob("*.py") if p.is_file()), key=path_order)
    if MICRO_TOYS_REAL_SAMPLES_ROOT.is_dir():
        paths += sorted((p for p in MICRO_TOYS_REAL_SAMPLES_ROOT.rglob("*") if p.is_file()), key=path_order)
    paths += [main_audio_manifest_path(CODE_CHAPTERS)]
    paths += sorted(main_audio_sources(), key=path_order)
    for asset_root in (REAL_AUDIO_ROOT, ROOM_AUDIO_ROOT, MOVING_AUDIO_ROOT,
                       TRACKING_AUDIO_ROOT, GSS_AUDIO_ROOT, BINAURAL_AUDIO_ROOT, SPECTRAL_AUDIO_ROOT, STFT_AUDIO_ROOT, SWEEP_AUDIO_ROOT, BASELINE_AUDIO_ROOT, REFLECTION_AUDIO_ROOT, PHASE_AUDIO_ROOT, BINAURAL_BEAMFORMING_ROOT, GEOMETRY_AUDIO_ROOT, FOCUS_AUDIO_ROOT, DERIVATIVE_AUDIO_ROOT, APA_AUDIO_ROOT, REFERENCE_AUDIO_ROOT, DELAY_AUDIO_ROOT, CSS_AUDIO_ROOT, MINT_AUDIO_ROOT, MASK_AUDIO_ROOT, NOISE_AUDIO_ROOT, CHANNEL_AUDIO_ROOT, SCENARIO_AUDIO_ROOT, WEIGHTED_AUDIO_ROOT, RESPONSE_AUDIO_ROOT, IMAGING_AUDIO_ROOT, DISTRIBUTED_AUDIO_ROOT, WEARABLE_AUDIO_ROOT, TSE_AUDIO_ROOT):
        paths += sorted(asset_root.glob("*"), key=path_order)
    paths += sorted((ROOT / "figures").glob("fig*.png"), key=path_order)
    paths += [p for p in (COURSE_HOME_ROOT / name for name in COURSE_HOME_FILES) if p.is_file()]
    paths += sorted((p for p in COURSE_HOME_SHARED_ROOT.glob("*") if p.is_file()), key=path_order)
    paths += [COURSE_HOME_ROOT / "export_portable.py"]
    paths += sorted((p for p in SITE_ASSETS_ROOT.glob("*") if p.is_file()), key=path_order)
    paths += sorted((p for p in (ROOT / "scripts" / "i18n").glob("*.json") if p.is_file()), key=path_order)
    paths += sorted((p for p in LAB_ROOT.glob("*-lab.html") if p.is_file()), key=path_order)
    paths += [LAB_ROOT / name for name in ("single.wav", "left.wav", "right.wav") if (LAB_ROOT / name).is_file()]
    if LAB_REAL_AUDIO_ROOT.is_dir():
        paths += sorted((p for p in LAB_REAL_AUDIO_ROOT.rglob("*") if p.is_file()), key=path_order)
    paths += [LOCATA_AUDIO_ROOT / name for name in
              ("MANIFEST.json", "NOTICE.txt", "before.wav", "after.wav", "mvdr.wav", "focus.wav", "levels.svg")]
    if CLINIC_AUDIO_ROOT.is_dir():
        paths += sorted((p for p in CLINIC_AUDIO_ROOT.rglob("*") if p.is_file()), key=path_order)
    if CLINIC_V3_AUDIO_ROOT.is_dir():
        paths += sorted((p for p in CLINIC_V3_AUDIO_ROOT.rglob("*") if p.is_file()), key=path_order)
    paths += [Path(__file__), ROOT / "scripts" / "build_site_data.py",
              ROOT / "scripts" / "build_markdown_helpers.py",
              INLINE_LAYOUT_PATH,
              ROOT / "scripts" / "heading_aliases.py",
              ROOT / "scripts" / "chapter_identity.py",
              ROOT / "scripts" / "chapter_numbering.json",
              ROOT / "scripts" / "legacy_sequential_anchors.json",
              ROOT / "scripts" / "code_layout.py",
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
              ROOT / "scripts" / "make_v2_intuition_figures.py",
              *sorted((ROOT / "scripts").glob("v2_intuition_figures_part*.py"), key=path_order),
              *sorted((ROOT / "scripts").glob("v3_flowcharts_part*.py"), key=path_order),
              *sorted((ROOT / "scripts").glob("v3_paper_redraws_part*.py"), key=path_order),
              ROOT / "scripts" / "fetch_ccby_paper_figures.py",
              ROOT / "scripts" / "PAPER_FIGURES.lock.json",
              ROOT / "scripts" / "redraw_room_results.py",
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


def parse_headings(md):
    """Use the pinned Markdown grammar while retaining our label/anchor policy."""
    return [(level, clean_label(label)) for level, label in parsed_markdown_headings(md)
            if level <= 5]


def heading_anchor(text, fallback_index):
    """编号标题使用 sec-x-y；无编号标题使用内容摘要（剥离末尾统一星标以稳住历史锚点）。"""
    label = clean_label(re.sub(r"<[^>]+>", "", text))
    numbered = re.match(r"^(\d+(?:\.\d+)+)(?=\s|$)", label)
    if numbered:
        return "sec-" + numbered.group(1).replace(".", "-")
    canonical = re.sub(r"\s*\[★{1,3}\s+[^\]]+\]\s*$", "", label).strip()
    if canonical:
        token = hashlib.sha1(canonical.encode("utf-8")).hexdigest()[:10]
        return f"sec-u-{token}"
    return f"sec-{fallback_index}"


def heading_records(heads):
    """返回 (level, text, primary_id, legacy_id)，稳定处理重名标题。"""
    seen = Counter()
    records = []
    for index, (level, text) in enumerate(heads, 1):
        base = heading_anchor(text, index)
        seen[base] += 1
        primary = base if seen[base] == 1 else f"{base}-{seen[base]}"
        records.append((level, text, primary, f"sec-{index}"))
    return records


def canonical_fragment_ids(html):
    """Collect element IDs while excluding generated compatibility aliases."""
    class FragmentParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids = set()

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            classes = (attrs.get("class") or "").split()
            if attrs.get("id") and not {"anchor-alias", "exercise-alias"}.intersection(classes):
                self.ids.add(attrs["id"])

    parser = FragmentParser()
    parser.feed(html)
    parser.close()
    return parser.ids


def paired_navigation_script(body, heads, peer_source, *, equations=False, overview=False):
    """Package the fragment map at build time so it also works from file URLs."""
    peer_md = peer_source.read_text(encoding="utf-8")
    peer_html = render_markdown(peer_md)
    if equations:
        peer_html = anchor_numbered_equations(peer_html)
    current_ids = canonical_fragment_ids(body)
    peer_ids = canonical_fragment_ids(peer_html)
    current_headings = heading_records(heads)
    peer_headings = heading_records(parse_headings(peer_md))
    numbered = re.compile(r"sec-\d+(?:-\d+)+")
    peer_ids.update(
        fragment for _, _, fragment, _ in peer_headings if numbered.fullmatch(fragment)
    )
    fragments = {fragment: fragment for fragment in current_ids & peer_ids}

    # Overview headings use section numbers, chapter numbers, and route letters as
    # stable keys even when their visible titles are translated.
    def overview_key(level, title):
        if level == 1:
            return "title"
        marker = re.match(
            r"(?P<section>\d+)\.\s|(?:路径|Route)\s*(?P<route>[A-Z])\s*[:：]"
            r"|(?P<chapter>\d{2}[a-z]?)\s+·\s", title
        )
        if marker:
            return (marker.lastgroup, marker[marker.lastgroup])
        if title.startswith(("配套音频", "Companion Audio")):
            return "audio"
        if title.startswith(("附录", "Appendix")):
            return "appendix"
        return None

    def outline(records):
        if overview:
            keys = [(level, overview_key(level, title)) for level, title, _, _ in records]
            return keys if all(key is not None for _, key in keys) and len(set(keys)) == len(keys) else None
        return [(level, fragment if numbered.fullmatch(fragment) else None)
                for level, _, fragment, _ in records]

    current_outline = outline(current_headings)
    if current_outline is not None and current_outline == outline(peer_headings):
        for (_, _, current, _), (_, _, peer, _) in zip(current_headings, peer_headings):
            if current.startswith("sec-u-") and peer.startswith("sec-u-") and current in current_ids:
                fragments[current] = peer
    serialized = json.dumps(sorted(fragments.items()), separators=(",", ":")).replace("<", r"\u003c")
    return SITE_NAVIGATION_SCRIPT.replace("/* page fragments */ []", serialized, 1)


def source_outputs():
    """显式发布清单：未发布的源码不能仅按后缀猜成 HTML。"""
    return {
        **{(SRC / name).resolve(): name.replace(".md", ".html")
           for name, _ in CHAPTERS},
        (SRC / HOME_FNAME).resolve(): "index.html",
        **{(SRC / old.replace(".html", ".md")).resolve(): old
           for old in LEGACY_HTML_ROUTES},
        **{(RESEARCH_ROOT / name).resolve():
           "research/" + ("index.html" if name == "README.md" else name.replace(".md", ".html"))
           for name, _ in RESEARCH},
    }


def companion_outputs():
    """2.0 配套层（独立题解、排错速查卡、进阶深度手册、活体生态年鉴与微玩具说明）发布清单。"""
    return {
        source.resolve(): rel_html
        for source, rel_html, *_ in COMPANION_PAGES_ZH
        if source.is_file()
    }


def companion_outputs_en():
    """英文版 2.0 配套层发布清单，供跨语言顶栏与英文站点复用。"""
    return {
        source.resolve(): rel_html
        for source, rel_html, *_ in COMPANION_PAGES_EN
        if source.is_file()
    }


def all_site_outputs():
    """完整中文站点 HTML 产物映射（既有 36 页 + 2.0 配套页面）。"""
    return {**source_outputs(), **companion_outputs()}


def companion_heading_slugs(text: str) -> list[str]:
    """为 2.0 配套页生成 GitHub 兼容标题锚点（含双连字符、压缩空白与顿号拉丁词变体）。"""
    lower = text.lower()
    raw = re.sub(r"[^\w\s-]", "", lower).strip()
    candidates = [
        re.sub(r" ", "-", raw),
        re.sub(r"\s+", "-", raw),
        re.sub(
            r" ",
            "-",
            re.sub(r"[^\w\s-]", "", re.sub(r"(?<=[a-z0-9])[、，](?=[a-z0-9])", "-", lower)).strip(),
        ),
    ]
    result: list[str] = []
    for slug in candidates:
        if slug and slug not in result:
            result.append(slug)
    return result


def promote_named_anchors(html: str, used_ids: set[str]) -> str:
    """将配套页中的 `<a name="card-m01"></a>` 同步补全 `id="..."` 以便 HTML5 与门禁识别。"""
    def repl(match: re.Match[str]) -> str:
        name = unescape(match.group(2))
        if not name or name in used_ids:
            return match.group(0)
        used_ids.add(name)
        return f'<a id="{escape(name, quote=True)}" name="{escape(name, quote=True)}"></a>'

    return re.sub(r'<a\s+name=(["\'])([^"\']+)\1\s*>\s*</a>', repl, html)


def local_link_target(href, source_path):
    """返回 URI 与仓库内绝对目标；外部 URI、页内锚点和越界路径不解析。"""
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return parsed, None
    target = (Path(source_path).parent / unquote(parsed.path)).resolve()
    if not target.is_relative_to(ROOT.resolve()):
        return parsed, None
    return parsed, target


def published_lab_url(parsed, target, *, page=None, english=False):
    """Browser labs (`assets/readme/lab/*-lab.html`) are executable Pages assets shared by both editions."""
    if (target.parent != LAB_ROOT.resolve()
            or not re.fullmatch(r"[a-z0-9_-]+-lab\.html", target.name)
            or not target.is_file()):
        return None
    asset = "assets/readme/lab/" + target.name
    query = parsed.query
    if english and not any(key == "lang" for key, _ in parse_qsl(query, keep_blank_values=True)):
        trimmed = query.rstrip("&")
        query = f"{trimmed}&lang=en" if trimmed else "lang=en"
    if page is None:
        return urlunsplit(("https", "nanless.github.io", "/microphone-array-tutorial/" + asset,
                           query, parsed.fragment))
    relative = os.path.relpath("../" + asset, Path(page).parent).replace(os.sep, "/")
    return urlunsplit(("", "", relative, query, parsed.fragment))


def main_audio_groups():
    """Map main audio WAV filenames to their canonical group slugs."""
    manifest = _read_asset_manifest(main_audio_manifest_path(CODE_CHAPTERS))
    return {record["file"]: record["group"] for record in manifest["files"]}


AUDIO_FOLDER_GROUP = {
    "real_audio": "real_demand",
    "tracking_audio": "tracking_obs",
    "binaural_beamforming_audio": "binaural_beamforming",
}


def audio_group_for_path(wav_path, main_groups=None):
    """Resolve a published WAV path to its canonical audio group key."""
    clean = wav_path.split("#")[0].split("?")[0]
    if "assets/readme/cases/locata/" in clean:
        return "locata"
    if "assets/real_audio_clinic_v3/" in clean:
        rel = clean.split("assets/real_audio_clinic_v3/", 1)[1]
        parts = [p for p in rel.split("/") if p]
        if len(parts) >= 2 and parts[0] != "audio":
            return re.sub(r"[^a-z0-9_]+", "_", parts[0].lower()).strip("_") or "real_audio_clinic_v3"
        return "real_audio_clinic_v3"
    if "assets/real_audio_clinic/" in clean:
        rel = clean.split("assets/real_audio_clinic/", 1)[1]
        parts = [p for p in rel.split("/") if p]
        if len(parts) >= 2 and parts[0] != "audio":
            return re.sub(r"[^a-z0-9_]+", "_", parts[0].lower()).strip("_") or "real_audio_clinic"
        return "real_audio_clinic"
    if "assets/readme/lab/real_audio/" in clean:
        return "lab_real_audio"
    if "micro_toys/real_samples/" in clean:
        return "micro_toys_real_samples"
    clean = re.sub(r"^(?:\.\./)+site/", "", clean)
    clean = re.sub(r"^(?:\.\./)+", "", clean)
    parts = clean.split("/")
    if len(parts) >= 2:
        folder, fname = parts[-2], parts[-1]
        if folder == "audio":
            groups = main_groups if main_groups is not None else main_audio_groups()
            if fname in groups:
                return groups[fname]
        if folder in AUDIO_FOLDER_GROUP:
            return AUDIO_FOLDER_GROUP[folder]
        if folder.endswith("_audio"):
            return folder[:-len("_audio")]
        return folder
    return "audio"


TRACK_TIER3_RE = re.compile(
    r"\[★★★\s*(?:专题深化|进阶深化|进阶按需|进阶选读|进阶推导|按需进阶|Specialized|Advanced|Deep|Stage\s*3|Optional)",
    re.I,
)
TRACK_TIER2_RE = re.compile(
    r"\[★★\s*(?:进阶选读|进阶推导|进阶直觉|进阶|专题深化|Advanced|Intermediate\s+Optional|Optional|Specialized)",
    re.I,
)


def _classify_track_tier(text: str, *, lead_only: bool = False) -> str | None:
    stripped = text.strip()
    if not stripped:
        return None
    if lead_only:
        if TRACK_TIER3_RE.match(stripped):
            return "3"
        if TRACK_TIER2_RE.match(stripped):
            return "2"
        return None
    if TRACK_TIER3_RE.search(stripped):
        return "3"
    if TRACK_TIER2_RE.search(stripped):
        return "2"
    return None


def tag_track_tiers(html: str) -> str:
    """Annotate tier-2/3 headings and callout blocks with `data-track-tier=\"2\"|\"3\"`."""
    line_offsets = [0] + [m.end() for m in re.finditer(r"\n", html)]
    void_tags = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    class BlockCollector(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.depth = 0
            self.current = None
            self.blocks = []

        def handle_starttag(self, tag, attrs):
            if self.depth == 0:
                line, col = self.getpos()
                start = line_offsets[line - 1] + col
                raw = self.get_starttag_text() or ""
                attr_map = dict(attrs)
                self.current = {
                    "tag": tag,
                    "start": start,
                    "raw": raw,
                    "has_tier": "data-track-tier" in attr_map,
                    "text_parts": [],
                    "has_non_anchor_child": False,
                    "has_exercise_anchor": False,
                    "has_audio": False,
                }
                if tag in void_tags:
                    self.blocks.append(self.current)
                    self.current = None
                    return
            elif self.current is not None:
                attr_map = dict(attrs)
                if tag == "a" and "href" not in attr_map and re.fullmatch(r"e\d{2}-\d{2}", attr_map.get("id") or "", re.I):
                    self.current["has_exercise_anchor"] = True
                if tag == "audio":
                    self.current["has_audio"] = True
                if not (tag == "a" and "href" not in attr_map) and not (
                    tag == "span" and "anchor-alias" in (attr_map.get("class") or "").split()
                ):
                    self.current["has_non_anchor_child"] = True
            if tag not in void_tags:
                self.depth += 1

        def handle_startendtag(self, tag, attrs):
            if self.depth == 0:
                line, col = self.getpos()
                start = line_offsets[line - 1] + col
                self.blocks.append({
                    "tag": tag, "start": start, "raw": self.get_starttag_text() or "",
                    "has_tier": False, "text_parts": [], "has_non_anchor_child": False,
                    "has_exercise_anchor": False, "has_audio": False,
                })

        def handle_endtag(self, tag):
            if self.depth > 0:
                self.depth -= 1
            if self.depth == 0 and self.current is not None:
                self.blocks.append(self.current)
                self.current = None

        def handle_data(self, data):
            if self.current is not None:
                self.current["text_parts"].append(data)

        def handle_entityref(self, name):
            if self.current is not None:
                self.current["text_parts"].append(unescape(f"&{name};"))

        def handle_charref(self, name):
            if self.current is not None:
                self.current["text_parts"].append(unescape(f"&#{name};"))

    parser = BlockCollector()
    parser.feed(html)
    parser.close()

    blocks = parser.blocks
    for block in blocks:
        block["text"] = "".join(block["text_parts"]).strip()

    def is_anchor_or_empty(blk):
        if blk["tag"] == "span" and "anchor-alias" in blk["raw"]:
            return True
        return blk["tag"] == "p" and not blk["text"] and not blk["has_non_anchor_child"]

    def is_flow_boundary(index):
        blk = blocks[index]
        btag = blk["tag"]
        if btag in ("h1", "h2", "h3", "h4", "hr", "footer"):
            return True
        if blk["has_tier"] or blk["has_exercise_anchor"] or blk["has_audio"]:
            return True
        if btag == "span" and ("anchor-alias" in blk["raw"] or "exercise-alias" in blk["raw"]):
            k = index + 1
            while k < len(blocks) and blocks[k]["tag"] == "span" and (
                "anchor-alias" in blocks[k]["raw"] or "exercise-alias" in blocks[k]["raw"]
            ):
                k += 1
            if k >= len(blocks) or blocks[k]["tag"] in ("h1", "h2", "h3", "h4") or blocks[k]["has_exercise_anchor"]:
                return True
        if btag in ("p", "blockquote"):
            if _classify_track_tier(blk["text"], lead_only=True) is not None:
                return True
            if re.match(r"^\[★(?!★)", blk["text"]):
                return True
        return False

    insertions: list[tuple[int, str, str, str | None]] = []  # (start, raw, tier, group_id)
    consumed: set[int] = set()
    group_seq = 0

    for idx, blk in enumerate(blocks):
        if idx in consumed or blk["has_tier"]:
            continue
        tag = blk["tag"]
        if tag in ("h2", "h3", "h4"):
            tier = _classify_track_tier(blk["text"], lead_only=False)
            if tier is None:
                j = idx + 1
                while j < len(blocks) and is_anchor_or_empty(blocks[j]):
                    j += 1
                if j < len(blocks) and blocks[j]["tag"] in ("blockquote", "p"):
                    lead_tier = _classify_track_tier(blocks[j]["text"], lead_only=True)
                    if lead_tier is not None:
                        tier = lead_tier
                        consumed.add(j)
            if tier is not None:
                insertions.append((blk["start"], blk["raw"], tier, None))
        elif tag == "blockquote":
            tier = _classify_track_tier(blk["text"], lead_only=True)
            if tier is not None:
                insertions.append((blk["start"], blk["raw"], tier, None))
        elif tag == "p":
            tier = _classify_track_tier(blk["text"], lead_only=True)
            if tier is not None:
                group_seq += 1
                gid = f"tgrp-{group_seq}"
                insertions.append((blk["start"], blk["raw"], tier, gid))
                consumed.add(idx)
                j = idx + 1
                while j < len(blocks):
                    if j in consumed or is_flow_boundary(j):
                        break
                    insertions.append((blocks[j]["start"], blocks[j]["raw"], tier, gid))
                    consumed.add(j)
                    j += 1

    if not insertions:
        return html
    out = html
    for start, raw, tier, gid in sorted(insertions, key=lambda item: item[0], reverse=True):
        if raw.endswith(">") and not raw.endswith("/>"):
            extra = f' data-track-tier="{tier}"' + (f' data-track-group="{gid}"' if gid else "")
            updated = raw[:-1] + extra + ">"
            out = out[:start] + updated + out[start + len(raw):]
    return out


def annotate_audio_containers(html: str) -> str:
    """Attach stable unique `id=\"audio-<slug>\"` and `data-audio-group` to each audio group container."""
    line_offsets = [0] + [m.end() for m in re.finditer(r"\n", html)]
    void_tags = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
    used_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))

    class AudioContainerParser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.depth = 0
            self.active_container = None
            self.active_depth = -1
            self.containers = []

        def handle_starttag(self, tag, attrs):
            attr_map = dict(attrs)
            classes = set((attr_map.get("class") or "").split())
            if self.active_container is None:
                is_list = tag in ("ul", "ol")
                is_table_scroll = tag == "div" and "table-scroll" in classes
                is_top_p = tag == "p" and self.depth == 0
                if is_list or is_table_scroll or is_top_p:
                    line, col = self.getpos()
                    start = line_offsets[line - 1] + col
                    raw = self.get_starttag_text() or ""
                    self.active_container = {
                        "kind": "p" if is_top_p else ("table" if is_table_scroll else "list"),
                        "tag": tag,
                        "start": start,
                        "raw": raw,
                        "end": start + len(raw),
                        "has_id": "id" in attr_map,
                        "has_group": "data-audio-group" in attr_map,
                        "groups": [],
                    }
                    self.active_depth = self.depth
            if tag == "audio" and "audio-sample" in classes and self.active_container is not None:
                grp = attr_map.get("data-audio-group") or audio_group_for_path(attr_map.get("src") or "")
                if grp:
                    self.active_container["groups"].append(grp)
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

    parser = AudioContainerParser()
    parser.feed(html)
    parser.close()

    def alloc_audio_id(group: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-") or "sample"
        base = f"audio-{slug}"
        candidate = base
        suffix = 2
        while candidate in used_ids:
            candidate = f"{base}-{suffix}"
            suffix += 1
        used_ids.add(candidate)
        return candidate

    edits: list[tuple[int, str, str, str]] = []  # (start, raw, audio_id, group)
    last_p_end = -1
    last_p_group = None

    for item in parser.containers:
        if not item["groups"]:
            if item["kind"] == "p":
                last_p_end = -1
                last_p_group = None
            continue
        group = item["groups"][0]
        if item["kind"] == "p":
            between = html[last_p_end:item["start"]] if last_p_end >= 0 else None
            contiguous = between is not None and not between.strip() and last_p_group == group
            last_p_end = item["end"]
            last_p_group = group
            if contiguous:
                continue
        else:
            last_p_end = -1
            last_p_group = None
        if item["has_id"] and item["has_group"]:
            continue
        aid = "" if item["has_id"] else alloc_audio_id(group)
        edits.append((item["start"], item["raw"], aid, "" if item["has_group"] else group))

    if not edits:
        return html
    out = html
    for start, raw, aid, grp in sorted(edits, key=lambda e: e[0], reverse=True):
        if raw.endswith(">") and not raw.endswith("/>"):
            add = ""
            if aid:
                add += f' id="{escape(aid, quote=True)}"'
            if grp:
                add += f' data-audio-group="{escape(grp, quote=True)}"'
            out = out[:start] + raw[:-1] + add + ">" + out[start + len(raw):]
    return out


def build_toc_rail(heads, *, english=False):
    """Build static right-hand `<aside class=\"toc-rail toc-right\">` skeleton (no <nav>, no h1-h6, no <img>)."""
    items = []
    for lvl, text, primary, _legacy in heading_records(heads):
        if lvl not in (2, 3):
            continue
        if re.match(r"^E\d{2}-\d{2}\b", text):
            continue
        items.append((lvl, text, primary))
    if len(items) < 2:
        return ""
    title = "On this page" if english else "本页目录"
    rows = []
    for index, (lvl, text, primary) in enumerate(items):
        item_cls = "toc-right-item is-h3" if lvl == 3 else "toc-right-item"
        link_cls = "toc-right-link is-active" if index == 0 else "toc-right-link"
        current_attr = ' aria-current="location"' if index == 0 else ""
        rows.append(
            f'<li class="{item_cls}"><a class="{link_cls}"{current_attr} '
            f'href="#{escape(primary, quote=True)}">{escape(text)}</a></li>'
        )
    return (
        f'<aside class="toc-rail toc-right" aria-label="{escape(title, quote=True)}">'
        f'<div class="toc-right-head"><span>{escape(title)}</span>'
        f'<span class="toc-right-pct">0%</span></div>'
        f'<ul class="toc-right-list">{"".join(rows)}</ul></aside>'
    )


def build_meta_description(
    md_text: str, label: str, *, english: bool = False, is_home: bool = False
) -> str:
    """Build a concise plain-text `<meta name=\"description\">` string from page Markdown."""
    if is_home:
        if english:
            return (
                "Open bilingual textbook on Microphone Array Signal Processing: "
                "DOA localization, beamforming, AEC, WPE dereverberation, speech separation, "
                "source tracking, and real-time deployment, with 7 interactive browser labs, "
                "340 audio clips, 304 figures, and pure-NumPy code."
            )
        return (
            "麦克风阵列信号处理开源系统教材：涵盖声源定位（DOA）、波束形成、声学回声消除（AEC）、"
            "去混响（WPE）、语音分离、声源追踪与实时工程实践，含 7 大浏览器互动实验室、"
            "340 段配套音频、304 张编号图与纯 NumPy 复算代码。"
        )

    in_fence = False
    in_math = False
    buf: list[str] = []
    paras: list[str] = []
    for raw in md_text.splitlines():
        s = raw.strip()
        if s.startswith("```") or s.startswith("~~~"):
            in_fence = not in_fence
            if buf:
                paras.append(" ".join(buf))
                buf = []
            continue
        if in_fence:
            continue
        if s.startswith("$$"):
            if s.count("$$") == 1:
                in_math = not in_math
            if buf:
                paras.append(" ".join(buf))
                buf = []
            continue
        if in_math:
            continue
        if not s:
            if buf:
                paras.append(" ".join(buf))
                buf = []
            continue
        if (
            s.startswith(("#", ">", "---", "***", "|", "- ", "* ", "+ ", "![", "🌐", "←", "**[←"))
            or re.match(r"^\d+\.\s", s)
            or re.fullmatch(r"(?:<[^>]+>\s*)+", s)
        ):
            if buf:
                paras.append(" ".join(buf))
                buf = []
            continue
        buf.append(s)
    if buf:
        paras.append(" ".join(buf))

    def _clean_math(match: re.Match[str]) -> str:
        inner = match.group(1)
        inner = re.sub(
            r"\\(?:mathrm|mathbf|mathcal|mathbb|text|vec|hat|bar|tilde)\{([^}]*)\}",
            r"\1",
            inner,
        )
        inner = (
            inner.replace(r"\,", " ")
            .replace(r"\ ", " ")
            .replace(r"\;", " ")
            .replace(r"\times", "×")
            .replace(r"\le", "≤")
            .replace(r"\ge", "≥")
            .replace(r"\approx", "≈")
            .replace(r"\cdot", "·")
            .replace(r"\circ", "°")
        )
        inner = re.sub(r"\\([a-zA-Z]+)", r"\1", inner)
        return inner.replace("{", "").replace("}", "").replace("^", "").replace("_", "").strip()

    def _clean_prose(text: str) -> str:
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"\$\$[^$]+\$\$", "", text)
        text = re.sub(r"\$([^$]+)\$", _clean_math, text)
        text = re.sub(r"[`*_]", "", text)
        return re.sub(r"\s+", " ", text).strip()

    snippet = ""
    min_len = 40 if english else 20
    for para in paras:
        cleaned = _clean_prose(para)
        if len(cleaned) >= min_len and not cleaned.startswith(("←", "→")):
            snippet = cleaned
            break

    base = (
        f"{label}: {snippet}"
        if (english and snippet)
        else (f"{label}：{snippet}" if snippet else label)
    )
    limit = 160 if english else 120
    if len(base) > limit:
        cut = base[: limit - 1]
        if english:
            if " " in cut:
                cut = cut.rsplit(" ", 1)[0]
            cut = cut.rstrip(".,;:—–- ") + "…"
        else:
            cut = cut.rstrip("，。；：、 ") + "…"
        base = cut
    return base


def apply_page_chrome(
    page_html: str,
    *,
    page_id: str,
    is_research: bool = False,
    depth: int | None = None,
    toc_rail: str = "",
    meta_description: str = "",
) -> str:
    """Bind per-page `data-page-id`, meta description, depth-relative asset/footer/MathJax URLs, and optional right TOC rail."""
    out = page_html.replace('data-page-id=""', f'data-page-id="{escape(page_id, quote=True)}"')
    if meta_description:
        out = out.replace(
            '<meta name="description" content="">',
            f'<meta name="description" content="{escape(meta_description, quote=True)}">',
            1,
        )
    effective_depth = depth if depth is not None else (1 if is_research else 0)
    if effective_depth > 0:
        up = "../" * effective_depth
        out = out.replace('data-asset-prefix="assets/"', f'data-asset-prefix="{up}assets/"')
        out = out.replace('href="assets/style.css"', f'href="{up}assets/style.css"', 1)
        out = out.replace('src="assets/', f'src="{up}assets/')
        out = out.replace(
            'src="../scripts/vendor/mathjax-3.2.2/tex-svg.js"',
            f'src="{up}../scripts/vendor/mathjax-3.2.2/tex-svg.js"',
            1,
        )

        def _rewrite_nested_footer(match: re.Match[str]) -> str:
            footer = match.group(0)
            footer = footer.replace('href="index.html#course-labs"', f'href="{up}index.html#course-labs"')
            footer = footer.replace('href="index.html"', f'href="{up}index.html"')
            footer = footer.replace(
                'href="../dist/microphone-array-tutorial.pdf"',
                f'href="{up}../dist/microphone-array-tutorial.pdf"',
            )
            footer = footer.replace(
                'href="../dist/microphone-array-tutorial-en.pdf"',
                f'href="{up}../dist/microphone-array-tutorial-en.pdf"',
            )
            if is_research:
                footer = footer.replace('href="research/index.html"', 'href="index.html"')
            else:
                footer = footer.replace('href="research/index.html"', f'href="{up}research/index.html"')
            return footer

        out = re.sub(r'<footer class="foot">.*?</footer>', _rewrite_nested_footer, out, count=1, flags=re.S)
    return out.replace("<!--MASP_TOC_RAIL-->", toc_rail, 1)


def stage_site_assets(destination: Path, *, lang: str) -> set[str]:
    """Copy static runtime CSS/JS and export language-scoped search/glossary/audio/i18n bundles."""
    if lang not in ("zh", "en"):
        raise ValueError(f"Unsupported site asset language: {lang}")
    destination = validate_parent_chain(destination)
    if destination.exists():
        raise ValueError("site assets staging destination already exists")
    for name in SITE_ASSET_FILES:
        src = validate_parent_chain(SITE_ASSETS_ROOT / name)
        if src.is_symlink() or not src.is_file():
            raise ValueError(f"站点前端资产缺失或非常规文件：{src}")
    destination.mkdir()
    names: set[str] = set()
    for name in SITE_ASSET_FILES:
        shutil.copy2(SITE_ASSETS_ROOT / name, destination / name)
        names.add(name)
    try:
        from scripts import build_site_data
    except ModuleNotFoundError:
        import build_site_data
    with tempfile.TemporaryDirectory(prefix=".site-data-unused-", dir=destination.parent) as unused:
        if lang == "zh":
            build_site_data.build_all_site_data(ROOT, out_zh=destination, out_en=Path(unused))
        else:
            build_site_data.build_all_site_data(ROOT, out_zh=Path(unused), out_en=destination)
    for child in destination.iterdir():
        if child.is_symlink() or not child.is_file():
            raise ValueError(f"站点数据资产非法成员：{child}")
        names.add(child.name)
    return names


def repository_url(parsed, target):
    path = quote(target.relative_to(ROOT.resolve()).as_posix(), safe="/")
    base = urlsplit(REPOSITORY_BLOB_BASE)
    return urlunsplit((base.scheme, base.netloc, base.path + path,
                      parsed.query, parsed.fragment))


def rewrite_href_targets(html, transform):
    """仅改真正链接的 href，不改外部网址、文本或代码中的 .md。"""
    def replace(match):
        value = transform(unescape(match.group(3)))
        return match.group(1) + match.group(2) + escape(value, quote=True) + match.group(2)
    return re.sub(r'(<a\b[^>]*?\bhref=)([\"\'])(.*?)\2', replace, html, flags=re.S)


def rewrite_room_image_src(html, source_path, current):
    """Map actual image sources to published room assets or repository figures."""
    def replace(match):
        parsed, target = local_link_target(unescape(match.group(3)), source_path)
        if target == (ROOM_AUDIO_ROOT / "ROOM_RESULTS.png").resolve():
            output = "room_audio/ROOM_RESULTS.png"
        elif (target is not None and target.parent == (ROOT / "figures").resolve()
              and target.suffix.lower() == ".png" and target.is_file()):
            output = "../figures/" + target.name
        elif (target is not None and CLINIC_AUDIO_ROOT.is_dir()
              and target.is_relative_to(CLINIC_AUDIO_ROOT.resolve())
              and target.is_file()):
            rel_clinic = target.relative_to(CLINIC_AUDIO_ROOT.resolve()).as_posix()
            output = "../assets/real_audio_clinic/" + rel_clinic
        elif target is not None and is_allowed_clinic_v3_asset(target):
            rel_clinic_v3 = target.relative_to(CLINIC_V3_AUDIO_ROOT.resolve()).as_posix()
            output = "../assets/real_audio_clinic_v3/" + rel_clinic_v3
        else:
            return match.group(0)
        relative = os.path.relpath(output, Path(current).parent).replace(os.sep, "/")
        value = urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        return match.group(1) + match.group(2) + escape(value, quote=True) + match.group(2)
    return re.sub(r'(<img\b[^>]*?\s+src\s*=\s*)(["\x27])(.*?)\2', replace, html, flags=re.S)


def link_numbered_figures(html, label):
    """Give unlinked local numbered PNGs a native link to their original image."""
    def figure_path(url):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return None
        path = posixpath.normpath(unquote(parsed.path))
        if re.fullmatch(r"(?:\.\./)*figures(?:_en)?/fig(?:[0-9]+|_room_results_(?:zh|en))(?:_[^/]+)?\.png", path):
            return path
        return None

    class FigureParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.in_anchor = False
            self.linked_figures = set()
            self.images = []
            self.line_offsets = [0] + [newline.end() for newline in re.finditer(r"\n", html)]

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "a":
                self.in_anchor = True
                destination = figure_path(attrs.get("href") or "")
                if destination:
                    self.linked_figures.add(destination)
            if tag == "img" and not self.in_anchor:
                src = attrs.get("src") or ""
                path = figure_path(src)
                if path:
                    line, column = self.getpos()
                    start = self.line_offsets[line - 1] + column
                    self.images.append((start, self.get_starttag_text(), src, path))

        def handle_endtag(self, tag):
            if tag == "a":
                self.in_anchor = False

    parser = FigureParser()
    parser.feed(html)
    parser.close()
    parts = []
    cursor = 0
    label = escape(label)
    for start, image, src, path in parser.images:
        if path in parser.linked_figures:
            continue
        href = escape(src, quote=True)
        parts.extend((html[cursor:start],
                      f'<a class="figure-original" tabindex="0" href="{href}">{image}'
                      f'<span class="figure-original-label">{label}</span></a>'))
        cursor = start + len(image)
    parts.append(html[cursor:])
    return "".join(parts)


def rewrite_site_links(html, source_path):
    outputs = all_site_outputs()
    en_companions = companion_outputs_en()
    en_chapters = {
        (SRC_EN / HOME_FNAME).resolve(): "index.html",
        **{(SRC_EN / name).resolve(): name.replace(".md", ".html") for name, _ in CHAPTERS},
        **{(RESEARCH_EN_ROOT / name).resolve():
           "research/" + ("index.html" if name == "README.md" else name.replace(".md", ".html"))
           for name, _ in RESEARCH},
    }
    current = outputs.get(Path(source_path).resolve(), "index.html")

    def transform(href):
        parsed, target = local_link_target(href, source_path)
        if target is None:
            return href
        lab = published_lab_url(parsed, target, page=current)
        if lab is not None:
            return lab
        if target in outputs:
            relative = os.path.relpath(outputs[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target in en_companions:
            relative = os.path.relpath("../site_en/" + en_companions[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target in en_chapters:
            relative = os.path.relpath("../site_en/" + en_chapters[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (target.parent == MICRO_TOYS_ROOT.resolve()
                and target.suffix.lower() == ".py" and target.is_file()):
            relative = os.path.relpath("../micro_toys/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if is_allowed_real_audio_extra_asset(target, MICRO_TOYS_REAL_SAMPLES_ROOT):
            rel_sample = target.relative_to(MICRO_TOYS_REAL_SAMPLES_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../micro_toys/real_samples/" + rel_sample, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == (ROOT / "figures").resolve() and target.suffix.lower() == ".png" and target.is_file():
            relative = os.path.relpath("../figures/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        main_audio = main_audio_sources()
        if target in main_audio:
            relative = os.path.relpath("audio/" + main_audio[target], Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == REAL_AUDIO_ROOT.resolve() and target.name in REAL_AUDIO_FILES:
            relative = os.path.relpath("real_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == ROOM_AUDIO_ROOT.resolve():
            relative = os.path.relpath("room_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == TRACKING_AUDIO_ROOT.resolve() and target.name in (set(TRACKING_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("tracking_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == MOVING_AUDIO_ROOT.resolve() and target.name in (set(MOVING_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("moving_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == GSS_AUDIO_ROOT.resolve() and target.name in (set(GSS_AUDIO_WAVS) | {"MANIFEST.json", "STATE.npz"}):
            relative = os.path.relpath("gss_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == BINAURAL_AUDIO_ROOT.resolve() and target.name in (BINAURAL_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("binaural_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == SPECTRAL_AUDIO_ROOT.resolve() and target.name in (SPECTRAL_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("spectral_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == STFT_AUDIO_ROOT.resolve() and target.name in (STFT_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("stft_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == SWEEP_AUDIO_ROOT.resolve() and target.name in (SWEEP_AUDIO_WAVS | {'MANIFEST.json'}):
            relative = os.path.relpath('sweep_audio/' + target.name, Path(current).parent).replace(os.sep, '/')
            return urlunsplit(('', '', relative, parsed.query, parsed.fragment))
        if target.parent == BASELINE_AUDIO_ROOT.resolve() and target.name in (BASELINE_AUDIO_WAVS | {'MANIFEST.json'}):
            relative = os.path.relpath('baseline_audio/' + target.name, Path(current).parent).replace(os.sep, '/')
            return urlunsplit(('', '', relative, parsed.query, parsed.fragment))
        if target.parent == REFLECTION_AUDIO_ROOT.resolve() and target.name in (REFLECTION_AUDIO_WAVS | {'MANIFEST.json'}):
            relative = os.path.relpath('reflection_audio/' + target.name, Path(current).parent).replace(os.sep, '/')
            return urlunsplit(('', '', relative, parsed.query, parsed.fragment))
        if target.parent == BINAURAL_BEAMFORMING_ROOT.resolve() and target.name in (BINAURAL_BEAMFORMING_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("binaural_beamforming_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == PHASE_AUDIO_ROOT.resolve() and target.name in (PHASE_AUDIO_WAVS | {'MANIFEST.json'}):
            relative = os.path.relpath('phase_audio/' + target.name, Path(current).parent).replace(os.sep, '/')
            return urlunsplit(('', '', relative, parsed.query, parsed.fragment))
        if target.parent == GEOMETRY_AUDIO_ROOT.resolve() and target.name in (set(GEOMETRY_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("geometry_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == DERIVATIVE_AUDIO_ROOT.resolve() and target.name in (set(DERIVATIVE_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("derivative_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == APA_AUDIO_ROOT.resolve() and target.name in (APA_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("apa_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == REFERENCE_AUDIO_ROOT.resolve() and target.name in (REFERENCE_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("reference_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == DELAY_AUDIO_ROOT.resolve() and target.name in (DELAY_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("delay_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == CSS_AUDIO_ROOT.resolve() and target.name in (CSS_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("css_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == MINT_AUDIO_ROOT.resolve() and target.name in (set(MINT_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("mint_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == SCENARIO_AUDIO_ROOT.resolve() and target.name in (SCENARIO_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("scenario_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == RESPONSE_AUDIO_ROOT.resolve() and target.name in (RESPONSE_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("response_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == DISTRIBUTED_AUDIO_ROOT.resolve() and target.name in (DISTRIBUTED_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("distributed_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == WEARABLE_AUDIO_ROOT.resolve() and target.name in (WEARABLE_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("wearable_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == TSE_AUDIO_ROOT.resolve() and target.name in (TSE_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("tse_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == IMAGING_AUDIO_ROOT.resolve() and target.name in (IMAGING_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("imaging_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == WEIGHTED_AUDIO_ROOT.resolve() and target.name in (WEIGHTED_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("weighted_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == NOISE_AUDIO_ROOT.resolve() and target.name in (NOISE_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("noise_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == CHANNEL_AUDIO_ROOT.resolve() and target.name in (CHANNEL_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("channel_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == MASK_AUDIO_ROOT.resolve() and target.name in (MASK_AUDIO_WAVS | {"MANIFEST.json"}):
            relative = os.path.relpath("mask_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if target.parent == FOCUS_AUDIO_ROOT.resolve() and target.name in (set(FOCUS_AUDIO_WAVS) | {"MANIFEST.json"}):
            relative = os.path.relpath("focus_audio/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (target.parent == LOCATA_AUDIO_ROOT.resolve()
                and re.fullmatch(r"[a-z0-9_]+\.wav", target.name)
                and target.is_file()):
            relative = os.path.relpath("../assets/readme/cases/locata/" + target.name, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if (CLINIC_AUDIO_ROOT.is_dir()
                and target.is_relative_to(CLINIC_AUDIO_ROOT.resolve())
                and target.is_file()):
            rel_clinic = target.relative_to(CLINIC_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/real_audio_clinic/" + rel_clinic, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if is_allowed_clinic_v3_asset(target):
            rel_clinic_v3 = target.relative_to(CLINIC_V3_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/real_audio_clinic_v3/" + rel_clinic_v3, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        if is_allowed_real_audio_extra_asset(target, LAB_REAL_AUDIO_ROOT):
            rel_lab_audio = target.relative_to(LAB_REAL_AUDIO_ROOT.resolve()).as_posix()
            relative = os.path.relpath("../assets/readme/lab/real_audio/" + rel_lab_audio, Path(current).parent).replace(os.sep, "/")
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
        return repository_url(parsed, target)

    html = rewrite_href_targets(html, transform)
    html = rewrite_room_image_src(html, source_path, current)
    main_groups = main_audio_groups()
    # Only generated local WAV links gain controls; no autoplay and no remote media.
    def player(match):
        href, label = unescape(match.group(1)), match.group(2)
        parsed = urlsplit(href)
        # Browsers may reject or downmix 16 channels. Preserve the analysis
        # input as a download link; only the explicit mono derivatives play.
        if parsed.path.endswith("real_audio/demand_nriver_16ch_10s.wav"):
            return match.group(0)
        allowed_wav = bool(
            re.fullmatch(
                r"(?:\.\./)*(?:audio|real_audio|room_audio|moving_audio|tracking_audio|gss_audio|binaural_audio|spectral_audio|stft_audio|sweep_audio|baseline_audio|reflection_audio|phase_audio|binaural_beamforming_audio|geometry_audio|focus_audio|derivative_audio|apa_audio|reference_audio|delay_audio|css_audio|mint_audio|mask_audio|noise_audio|channel_audio|scenario_audio|weighted_audio|response_audio|imaging_audio|distributed_audio|wearable_audio|tse_audio)/[a-z0-9_]+\.wav",
                parsed.path,
            )
            or re.fullmatch(r"(?:\.\./)+assets/readme/cases/locata/[a-z0-9_]+\.wav", parsed.path)
            or re.fullmatch(r"(?:\.\./)+assets/real_audio_clinic/(?:[a-z0-9_-]+/)*[a-z0-9_.-]+\.wav", parsed.path)
            or re.fullmatch(r"(?:\.\./)+assets/real_audio_clinic_v3/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav", parsed.path)
            or re.fullmatch(r"(?:\.\./)+assets/readme/lab/real_audio/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav", parsed.path)
            or re.fullmatch(r"(?:\.\./)+micro_toys/real_samples/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.wav", parsed.path)
        )
        if parsed.scheme or parsed.query or parsed.fragment or not allowed_wav:
            return match.group(0)
        safe_href = escape(href, quote=True)
        safe_label = escape(re.sub(r'<[^>]+>', '', unescape(label)), quote=True)
        group = audio_group_for_path(parsed.path, main_groups)
        return (match.group(0) + f'<audio class="audio-sample" controls preload="none" '
                f'data-audio-group="{escape(group, quote=True)}" '
                f'aria-label="{safe_label}" src="{safe_href}">请使用上方 WAV 链接下载。</audio>')
    html = re.sub(r'<a href="([^"]+)">(.*?)</a>', player, html, flags=re.S)
    return annotate_audio_containers(html)


def anchor_numbered_equations(html: str) -> str:
    """Give each numbered display equation a stable fragment on chapter pages."""
    def anchor(match):
        formula = match[1]
        number = re.search(r"\\tag\{(\d+-\d+)\}", formula)
        if number is None:
            return match[0]
        return f'<p id="eq-{number[1]}" class="equation-anchor">{formula}</p>'

    return re.sub(r"<p>(\s*\$\$[^<]*?\$\$\s*)</p>", anchor, html)


def wrap_scrollable_tables(html, *, english=False):
    """Name each keyboard-scrollable table region without changing the native table."""
    table_name = "Table" if english else "表格"
    description = "Scrollable horizontally" if english else "可横向滚动"
    ordinal = 0
    heading = ""

    def plain_label(markup):
        text = unescape(re.sub(r"<[^>]+>", "", markup))
        # Region labels are plain text, so MathJax cannot typeset them.
        text = re.sub(r"(?<!\\)\$[^$]+(?<!\\)\$", "", text)
        return " ".join(text.split())

    def wrap(match):
        nonlocal ordinal, heading
        if match["heading"] is not None:
            heading = plain_label(match["heading"])
            return match[0]

        ordinal += 1
        table = match[0]
        caption = re.search(r"<caption\b[^>]*>(.*?)</caption>", table, flags=re.S)
        context = plain_label(caption[1]) if caption else ""
        if not context:
            row = re.search(r"<tr\b[^>]*>(.*?)</tr>", table, flags=re.S)
            headers = re.findall(r"<th\b[^>]*>(.*?)</th>", row[1], flags=re.S) if row else []
            labels = list(filter(None, map(plain_label, headers)))
            context = " / ".join(labels[:2]) or heading

        name = f"{table_name} {ordinal}"
        if context:
            name = f"{name} ({context})" if english else f"{name}（{context}）"
        return (f'<div class="table-scroll" tabindex="0" role="region" '
                f'aria-label="{escape(name, quote=True)}" aria-description="{description}">'
                f'{table}</div>')

    return re.sub(r"<h(?P<level>[1-6])\b[^>]*>(?P<heading>.*?)</h(?P=level)>"
                  r"|<table\b[^>]*>.*?</table>", wrap, html, flags=re.S)


def render(md_text, source_path=None):
    """返回 (html, 标题数)；主标识稳定，并保留旧 sec-N 别名。"""
    import markdown
    source_path = Path(source_path) if source_path is not None else SRC / HOME_FNAME
    try:
        from scripts.heading_aliases import has_historical_sequential_aliases, site_heading_aliases
    except ModuleNotFoundError:
        from heading_aliases import has_historical_sequential_aliases, site_heading_aliases
    is_research = source_path.resolve().parent == RESEARCH_ROOT.resolve()
    is_companion = source_path.resolve() in companion_outputs()
    current_rel = all_site_outputs().get(source_path.resolve(), "index.html")
    current_depth = len(Path(current_rel).parent.parts) if Path(current_rel).parent != Path(".") else 0
    records = heading_records(parse_headings(md_text))
    html = render_markdown(md_text)
    if not is_research and not is_companion:
        html = anchor_numbered_equations(html)
    validate_url_schemes(html)
    counter = [0]
    research_slugs = Counter()
    used_ids: set[str] = set(re.findall(r'\bid=["\']([^"\']+)["\']', html)) | {
        primary for _l, _t, primary, _leg in records
    }

    def repl(m):
        counter[0] += 1
        tag, inner = m.group(1), m.group(2)
        _level, _text, primary, legacy = records[counter[0] - 1]
        alias_ids: list[str] = []
        if primary != legacy and not has_historical_sequential_aliases(source_path.name):
            alias_ids.append(legacy)
        for old in site_heading_aliases(source_path.name, primary):
            if old != primary:
                alias_ids.append(old)
        if is_research:
            # 保留 Markdown/GitHub 风格的研究页深链，同时沿用站点目录标识。
            slug = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", _text.lower()))
            research_slugs[slug] += 1
            if research_slugs[slug] > 1:
                slug += f"-{research_slugs[slug] - 1}"
            if slug and slug != primary:
                alias_ids.append(slug)
        elif is_companion:
            for slug in companion_heading_slugs(_text):
                research_slugs[slug] += 1
                cand = slug if research_slugs[slug] == 1 else f"{slug}-{research_slugs[slug] - 1}"
                if cand and cand != primary:
                    alias_ids.append(cand)
        alias_parts = []
        for aid in alias_ids:
            if aid and aid not in used_ids:
                used_ids.add(aid)
                alias_parts.append(f'<span id="{escape(aid, quote=True)}" class="anchor-alias" aria-hidden="true"></span>')
        return f'{"".join(alias_parts)}<{tag} id="{primary}">{inner}</{tag}>'

    html = re.sub(r"<(h[1-5])>(.*?)</\1>", repl, html, flags=re.S)
    if is_companion:
        html = promote_named_anchors(html, used_ids)
    if not is_companion:
        html = inject_exercise_aliases(html, source_path.name)
    html = re.sub(r'<th(?=[\s>])(?![^>]*\bscope=)([^>]*)>',
                  r'<th scope="col"\1>', html, flags=re.S)
    # These engineering tables need phrases rather than single-character
    # columns on phones. Keep the change local to chapter 6 and screen CSS.
    if source_path.name == "06_aec.md":
        def aec_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = {unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers}
            readable = bool(labels & {"训练参考", "仍需实测的资源", "它实际解决什么"})
            return '<table'+(' class="aec-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', aec_table, html, flags=re.S)
    if source_path.name == "07_wpe-dereverberation.md":
        def wpe_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("实现", "主要源码", "与教学基线的差别", "最小核对实验"),
                ("开源实现", "核心源码入口", "相对本章教学基线的扩展", "移植前最小核验实验"),
            }
            return '<table'+(' class="wpe-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', wpe_table, html, flags=re.S)
    if source_path.name == "08_speech-separation.md":
        def separation_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("路线", "代表", "思想", "局限"),
                ("分离路线", "典型代表方法", "核心建模机制", "主要适用前提与边界"),
                ("结构", "代表", "主要结构", "结果复现要求", "优点与限制"),
                ("架构流派", "代表模型", "核心网络结构", "复现核查要件", "工程优势与部署限制"),
                ("固定时轴输出", "解析MSE", "PCM误差整数能量 $E$", "实际PCM MSE", "实际PCM相对平方误差"),
                ("固定时轴输出", "解析 MSE", "PCM 误差整数能量 $E$", "实际 PCM MSE", "实际 PCM 相对平方误差 $E/D$"),
            }
            return '<table'+(' class="separation-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', separation_table, html, flags=re.S)
    if source_path.name == "09_source-tracking.md":
        def tracking_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("方法", "原理", "优点", "缺点", "适用"),
                ("方法族", "代表", "思想", "声学表现"),
            }
            return '<table'+(' class="tracking-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', tracking_table, html, flags=re.S)
    if source_path.name == "10_engineering-practice.md":
        def noise_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("输出", "阶跃前浮点 MSE", "阶跃前 PCM MSE", "阶跃后浮点 MSE", "阶跃后 PCM MSE"),
                ("输出", "阶跃前 $P_d$ / $P_v$", "阶跃前总 MSE", "阶跃后 $P_d$ / $P_v$", "阶跃后总 MSE"),
                ("支路", "噪声功率来源", "能检查的问题"),
            }
            return '<table'+(' class="noise-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', noise_table, html, flags=re.S)
    if source_path.name == "11_selection-guide.md":
        def selection_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("决策对象", "适合先尝试的方案", "何时换方案", "同时检查的风险"),
                ("任务条件", "一路波束/掩码波束", "连续语音分离（CSS）", "目标说话人提取（TSE）"),
                ("条件或证据", "一路掩码波束", "两路 CSS", "注册声纹 TSE", "决定"),
            }
            return '<table'+(' class="selection-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', selection_table, html, flags=re.S)
    # 保留 table 原生语义；横向滚动由可聚焦的外层区域承担，键盘用户也能操作宽表。
    if source_path == RESEARCH_ROOT / "03_industrial_deployment.md":
        def industrial_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("对照", "输出总帧数", "六个脉冲相对参考时间的峰值采样点偏移（帧）", "1～9 s 偏移增量（帧）", "部分消费调用", "输入取尽后补出帧数"),
                ("接口", "需要核对的对象", "不能省略的条件"),
                ("阅读位置", "要核对的变量/步骤", "独立判据"),
                ("固定对象", "实际执行与输入", "独立核对结果", "代替项和未执行范围"),
            }
            return '<table'+(' class="industrial-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', industrial_table, html, flags=re.S)
    if source_path == RESEARCH_ROOT / "04_source_reproduction.md":
        def source_contract_table(match):
            inner = match.group(1)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            readable = labels in {
                ("核查对象", "固定源中实际结构", "证据所能支持的范围"),
                ("原文件与入口", "在算法中做什么", "复现时必须分清什么"),
            }
            return '<table'+(' class="source-contract-readable-table"' if readable else '')+'>'+inner+'</table>'
        html = re.sub(r'<table>(.*?)</table>', source_contract_table, html, flags=re.S)
    if source_path.resolve() == (RESEARCH_ROOT / "02_aec_wpe_separation.md").resolve():
        # Empty explicit anchors precede topic headings; leave a readable
        # landing below the sticky screen header, preserving published IDs.
        html = re.sub(r'<a id="(bss|neural|tflocoformer|separation-upstream-audit|mffca)"></a>',
                      r'<a id="\1" class="separation-topic-anchor"></a>', html)
    if source_path.resolve() == (RESEARCH_ROOT / "04_source_reproduction.md").resolve():
        html = re.sub(r'<a id="(distributed-reproduction|historical-source-bindings)"></a>',
                      r'<a id="\1" class="source-reproduction-anchor"></a>', html)
    policies = NARROW_TABLE_POLICIES.get(source_path.resolve(), {})
    imaging_audio_page = source_path.resolve() in {
        (SRC / "12_acoustic-imaging.md").resolve(),
        (RESEARCH_ROOT / "05_exercises_and_audio.md").resolve(),
    }
    if policies or imaging_audio_page:
        def budget_table(match):
            attrs, inner = match.group(1), match.group(2)
            headers = re.findall(r'<th\b[^>]*>(.*?)</th>', inner, flags=re.S)
            labels = tuple(unescape(re.sub(r'<[^>]+>', '', value)).strip() for value in headers)
            policy = policies.get(labels)
            if imaging_audio_page and "imaging_audio/" in inner:
                if labels == ("文件", "通道", "内容"):
                    # Keep the native player, narrow channel count and explanatory
                    # column readable together; only this chapter's five WAVs.
                    policy = (44, {1: 22, 2: 3, 3: 18})
                elif labels == ("文件", "用途"):
                    policy = (42, {1: 22, 2: 20})
            if policy is None:
                return match.group(0)
            width, columns = policy
            def layout_attrs(original, class_name, variable):
                # Raw HTML can already carry class/style; never emit duplicate
                # attributes or discard its existing presentation contract.
                for name, addition, separator in (("class", class_name, " "), ("style", variable, ";")):
                    pattern = rf'\b{name}\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))'
                    existing = re.search(pattern, original)
                    if existing:
                        value = next(value for value in existing.groups() if value is not None)
                        value = value.rstrip(";") + separator + addition
                        original = (original[:existing.start()] +
                                    f'{name}="{escape(unescape(value), quote=True)}"' + original[existing.end():])
                    else:
                        original += f' {name}="{addition}"'
                return original
            # Preserve native table roles, header scope, text, links and TeX.
            attrs = layout_attrs(attrs, "tutorial-budget-table", f"--tutorial-table-width:{width}em")
            def budget_row(row):
                column = 0
                def budget_cell(cell):
                    nonlocal column
                    column += 1
                    if column not in columns:
                        return cell.group(0)
                    tag, cell_attrs, content = cell.group(1), cell.group(2), cell.group(3)
                    cell_attrs = layout_attrs(cell_attrs, "tutorial-short-column", f"--tutorial-column-width:{columns[column]}em")
                    return f'<{tag}{cell_attrs}>{content}</{tag}>'
                return re.sub(r'<(th|td)(\b[^>]*)>(.*?)</\1>', budget_cell, row.group(0), flags=re.S)
            inner = re.sub(r'<tr\b[^>]*>.*?</tr>', budget_row, inner, flags=re.S)
            return f'<table{attrs}>{inner}</table>'
        html = re.sub(r'<table([^>]*)>(.*?)</table>', budget_table, html, flags=re.S)
    html = wrap_scrollable_tables(html)
    html = rewrite_site_links(html, source_path)

    # 导航链文 guilty .md 后缀 → 篇名（F21）
    def nav_text(m):
        href, text = m.group(1), m.group(2).strip()
        base = href.split("#")[0].split("/")[-1]
        if base == "index.html" and text == HOME_FNAME:
            return f'<a href="{href}">🏠 导读与导航</a>'
        for fname, label in LABEL_BY_FNAME.items():
            if base == fname.replace(".md", ".html") and text == fname:
                return f'<a href="{href}">{label}</a>'
        return m.group(0)

    html = re.sub(r'<code>(<a href="[^"]+">[^<>]+</a>)</code>', r'\1', html)
    html = re.sub(r'<a href="([^"]+)">(?:<code>)?([^<>]*\.md)(?:</code>)?</a>', nav_text, html)
    # 图片加载失败占位
    html = re.sub(r'<img ([^>]*?)src="([^"]+)"',
                  r'''<img \1src="\2" onerror="this.alt+='（图缺失）'"''', html)
    # 表格里的裸文件名（01_xxx.md）也改成可点链接
    def bare_link(m):
        pre, fname = m.group(1), m.group(2)
        prefix = "../" * current_depth
        if fname == HOME_FNAME:
            return f'{pre}<a href="{prefix}index.html">{fname}</a>'
        if fname in LABEL_BY_FNAME:
            return f'{pre}<a href="{prefix}{fname.replace(".md", ".html")}">{fname}</a>'
        return m.group(0)

    html = map_table_cell_text(html, lambda text: re.sub(
        r'(^|[\s>(])((?:0\d|1\d)[a-z]?_[^<\s)"]+\.md)', bare_link, text))
    html = link_numbered_figures(html, "查看原尺寸图")
    if not is_research and not is_companion:
        html = tag_track_tiers(html)
    return html, counter[0]


def promote_content_headings(html, heads):
    """内容页源文件以 h2 写篇名；站点中提升一级，得到唯一 h1 和连续层级。"""
    for old, new in (("h2", "h1"), ("h3", "h2"), ("h4", "h3"), ("h5", "h4")):
        html = re.sub(fr"<{old}([^>]*)>(.*?)</{old}>",
                      fr"<{new}\1>\2</{new}>", html, flags=re.S)
    promoted = [(max(1, level - 1), text) for level, text in heads]
    return html, promoted


def sub_list(html_name, heads, start_idx=1, include_level1=False):
    """当前页的小节目录，返回 (html, 下一起始编号)。编号与 render 同序。"""
    parts = ["<ul>"]
    idx = start_idx
    for lvl, text, primary, _legacy in heading_records(heads):
        if lvl >= 2 or (include_level1 and lvl == 1):
            pad = ("" if lvl <= 2 else
                   ("&nbsp;&nbsp;" if lvl == 3 else "&nbsp;&nbsp;&nbsp;&nbsp;— "))
            parts.append(f'<li>{pad}<a href="{html_name}#{primary}">{text}</a></li>')
        idx += 1
    parts.append("</ul>")
    return "\n".join(parts), idx


def sidebar_with_anchors(current, heads):
    """current: None=首页。首页展开自己的目录（修首页零锚点bug）。"""
    parts = []
    if current is None:
        parts.append('<div class="chap cur" aria-current="page">🏠 导读与导航（首页）</div>')
        lst, _ = sub_list("index.html", heads)
        parts.append(lst)
    else:
        parts.append('<div class="chap"><a href="index.html">🏠 导读与导航（首页）</a></div>')
    for fname, label in CHAPTERS:
        html_name = fname.replace(".md", ".html")
        if fname == current:
            parts.append(f'<div class="chap cur" aria-current="page">{label}</div>')
            # 内容页的源 h2 会提升为 h1，但仍是源导航基线的一部分。
            lst, _ = sub_list(html_name, heads, include_level1=True)
            parts.append(lst)
        else:
            parts.append(f'<div class="chap"><a href="{html_name}">{label}</a></div>')
    parts.append('<div class="chap"><a href="solutions/index.html">独立题解与排错库</a></div>')
    parts.append('<div class="chap"><a href="deep-dives/index.html">进阶深度与数学急救手册</a></div>')
    parts.append('<div class="chap"><a href="ecosystem/frontiers.html">活体生态年鉴</a></div>')
    parts.append('<div class="chap"><a href="micro_toys/index.html">纯 NumPy 微玩具</a></div>')
    parts.append('<div class="chap"><a href="research/index.html">源码研究</a></div>')
    parts.append('<div class="chap"><a href="../dist/microphone-array-tutorial.pdf">合订本 PDF</a></div>')
    parts.append('<div class="chap"><a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub 仓库</a></div>')
    return "\n".join(parts)


def research_sidebar(current, heads):
    parts = ['<div class="chap"><a href="../index.html">🏠 导读与导航（首页）</a></div>']
    for fname, label in RESEARCH:
        html_name = "index.html" if fname == "README.md" else fname.replace(".md", ".html")
        if fname == current:
            parts.append(f'<div class="chap cur" aria-current="page">{label}</div>')
            parts.append(sub_list(html_name, heads)[0])
        else:
            parts.append(f'<div class="chap"><a href="{html_name}">{label}</a></div>')
    parts.append('<div class="chap"><a href="../solutions/index.html">独立题解与排错库</a></div>')
    parts.append('<div class="chap"><a href="../deep-dives/index.html">进阶深度与数学急救手册</a></div>')
    parts.append('<div class="chap"><a href="../ecosystem/frontiers.html">活体生态年鉴</a></div>')
    parts.append('<div class="chap"><a href="../micro_toys/index.html">纯 NumPy 微玩具</a></div>')
    for fname, label in CHAPTERS:
        parts.append(f'<div class="chap"><a href="../{fname.replace(".md", ".html")}">{label}</a></div>')
    parts.append('<div class="chap"><a href="../../dist/microphone-array-tutorial.pdf">合订本 PDF</a></div>')
    parts.append('<div class="chap"><a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">GitHub 仓库</a></div>')
    return "\n".join(parts)


def companion_sidebar(current_rel: str, current_group: str, heads, *, english: bool = False) -> str:
    """Build sidebar for 2.0 companion pages (solutions, deep-dives, ecosystem, micro_toys)."""
    cur_parent = Path(current_rel).parent
    def rel(target: str) -> str:
        return os.path.relpath(target, cur_parent).replace(os.sep, "/")

    pages = COMPANION_PAGES_EN if english else COMPANION_PAGES_ZH
    home_label = "🏠 Course Overview (Home)" if english else "🏠 导读与导航（首页）"
    parts = [f'<div class="chap"><a href="{rel("index.html")}">{home_label}</a></div>']
    for _src, target_rel, label, group, _peer in pages:
        if group != current_group:
            continue
        if target_rel == current_rel:
            parts.append(f'<div class="chap cur" aria-current="page">{label}</div>')
            parts.append(sub_list(Path(current_rel).name, heads)[0])
        else:
            parts.append(f'<div class="chap"><a href="{rel(target_rel)}">{label}</a></div>')

    hubs = (
        [
            ("solutions", "solutions/index.html", "Standalone Solutions & Cheatsheet"),
            ("deep-dives", "deep-dives/index.html", "Advanced Deep Dives & Math Toolbox"),
            ("ecosystem", "ecosystem/frontiers.html", "Living Ecosystem Yearbook"),
            ("micro_toys", "micro_toys/index.html", "Pure-NumPy Micro-Toys"),
            ("research", "research/index.html", "Upstream Source Manuals"),
        ]
        if english
        else [
            ("solutions", "solutions/index.html", "独立题解与排错库"),
            ("deep-dives", "deep-dives/index.html", "进阶深度与数学急救手册"),
            ("ecosystem", "ecosystem/frontiers.html", "活体生态年鉴"),
            ("micro_toys", "micro_toys/index.html", "纯 NumPy 微玩具"),
            ("research", "research/index.html", "源码研究"),
        ]
    )
    for grp, target_rel, label in hubs:
        if grp != current_group:
            parts.append(f'<div class="chap"><a href="{rel(target_rel)}">{label}</a></div>')

    ch_list = (
        [(f, l) for f, l in __import__("scripts.build_site_en", fromlist=["CHAPTERS_EN"]).CHAPTERS_EN]
        if english
        else CHAPTERS
    )
    for fname, label in ch_list:
        parts.append(f'<div class="chap"><a href="{rel(fname.replace(".md", ".html"))}">{label}</a></div>')
    pdf_target = "../dist/microphone-array-tutorial-en.pdf" if english else "../dist/microphone-array-tutorial.pdf"
    pdf_label = "Monograph PDF" if english else "合订本 PDF"
    gh_label = "GitHub" if english else "GitHub 仓库"
    parts.append(f'<div class="chap"><a href="{rel(pdf_target)}">{pdf_label}</a></div>')
    parts.append(f'<div class="chap"><a href="https://github.com/nanless/microphone-array-tutorial" target="_blank" rel="noopener">{gh_label}</a></div>')
    return "\n".join(parts)


def _validate_publish_targets(targets, boundary=None):
    """Preflight links before backups, replacement or stale-file removal."""
    for target in map(Path, targets):
        base = Path(boundary) if boundary is not None else target.parent
        if not target.parent.is_relative_to(base):
            raise ValueError('发布目标越出指定目录')
        for parent in (target.parent, *target.parent.parents):
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError('发布目录必须为普通目录：'+str(parent))
            if parent == base:
                break
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise ValueError('发布目标必须为普通文件：'+str(target))


def _validate_site_output(directory):
    """Reject linked destination directories before creating or scanning them."""
    directory = Path(directory)
    from codes.chapters.ch10.examples.generate_noise_mismatch import validate_asset_directory
    validate_asset_directory(directory / "noise_audio", check=False)
    from codes.chapters.ch00.io_contracts import validate_asset_directory as validate_channel
    validate_channel(directory / "channel_audio", CHANNEL_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    from codes.chapters.ch11.examples.generate_selection_audio import validate_asset_directory as validate_scenario
    validate_scenario(directory / "scenario_audio", check=False)
    from codes.chapters.appendix_a.examples.generate_weighted_audio import validate_asset_directory as validate_weighted
    validate_weighted(directory / "weighted_audio", check=False)
    from codes.chapters.appendix_b.examples.generate_response_audio import validate_asset_directory as validate_response
    validate_response(directory / "response_audio", check=False)
    from codes.chapters.ch00.io_contracts import validate_asset_directory as validate_imaging
    validate_imaging(directory / "imaging_audio", IMAGING_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    validate_imaging(directory / "distributed_audio", DISTRIBUTED_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    validate_imaging(directory / "wearable_audio", WEARABLE_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    validate_imaging(directory / "tse_audio", TSE_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    validate_imaging(directory / "spectral_audio", SPECTRAL_AUDIO_WAVS | {"MANIFEST.json"}, check=False)
    validate_imaging(directory / 'sweep_audio', SWEEP_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'baseline_audio', BASELINE_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'reflection_audio', REFLECTION_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'binaural_beamforming_audio', BINAURAL_BEAMFORMING_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'phase_audio', PHASE_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'reference_audio', REFERENCE_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'delay_audio', DELAY_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    validate_imaging(directory / 'css_audio', CSS_AUDIO_WAVS | {'MANIFEST.json'}, check=False)
    subdirectories = ('assets', 'research', *COMPANION_SUBDIRS, 'audio', 'real_audio', 'room_audio', 'moving_audio',
                      'tracking_audio', 'gss_audio', 'binaural_audio', 'spectral_audio', 'stft_audio', 'sweep_audio', 'baseline_audio', 'reflection_audio', 'phase_audio', 'binaural_beamforming_audio',
                      'geometry_audio', 'focus_audio', 'derivative_audio', 'apa_audio', 'reference_audio', 'delay_audio', 'css_audio',
                      'mint_audio', 'mask_audio', 'noise_audio', 'channel_audio', 'scenario_audio', 'weighted_audio', 'response_audio', 'imaging_audio', 'distributed_audio', 'wearable_audio', 'tse_audio')
    for folder in (directory, *(directory/name for name in subdirectories)):
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            raise ValueError('站点目标必须为普通目录：'+str(folder))
        if folder.is_dir() and any(p.is_symlink() for p in folder.iterdir()):
            raise ValueError('站点目标不能包含符号链接：'+str(folder))


def publish_files(replacements, removals=(), *, boundary=None):
    """替换失败时恢复整批旧文件；不承诺断电或进程强杀时的原子性。"""
    replacements = [(Path(source), Path(target)) for source, target in replacements]
    targets = [target for _, target in replacements] + [Path(path) for path in removals]
    if not targets:
        return
    if len(set(targets)) != len(targets):
        raise ValueError("发布目标重复")
    _validate_publish_targets(targets, boundary)
    backup_dir = Path(tempfile.mkdtemp(prefix=".publish-backup-", dir=targets[0].parent))
    snapshots = []
    preserve_backup = False
    try:
        for index, target in enumerate(targets):
            backup = backup_dir / str(index) if target.exists() else None
            if backup is not None:
                shutil.copy2(target, backup)
            snapshots.append((target, backup))
        try:
            for source, target in replacements:
                os.replace(source, target)
            for target in removals:
                Path(target).unlink()
        except BaseException:
            failures = []
            for target, backup in snapshots:
                try:
                    if backup is None:
                        target.unlink(missing_ok=True)
                    else:
                        shutil.copy2(backup, target)
                except OSError as error:
                    failures.append(f"{target}: {error}")
            if failures:
                preserve_backup = True
                raise RuntimeError(f"发布恢复失败，备份保留在 {backup_dir}：{failures}")
            raise
    finally:
        if not preserve_backup:
            shutil.rmtree(backup_dir)


def with_course_landing(page):
    """Put the course before the guide with top-level <header> and a single <main>."""
    try:
        from scripts.course_home import export_portable as course_home_export
    except ModuleNotFoundError:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "course_home_export", COURSE_HOME_ROOT / "export_portable.py")
        course_home_export = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(course_home_export)
    template, css, script, course_home_i18n = course_home_export.load_sources()
    i18n_tag = course_home_export.serialize_i18n_tag(course_home_i18n)
    if "</header>\n" not in template or not template.endswith("</div>\n"):
        raise ValueError("课程主页模板缺少顶栏闭合标签或外层容器结尾")
    template_main = template.replace(
        "</header>\n",
        "</header>\n</div>\n<main id=\"course-page-main\">\n<div class=\"course\">\n",
        1,
    )
    page = re.sub(r'<header class="topbar">.*?</header>\n', '', page, count=1, flags=re.S)
    page = re.sub(r'<aside class="toc-rail\b[^>]*>.*?</aside>', '', page, count=1, flags=re.S)
    page = page.replace('<!--MASP_TOC_RAIL-->', '', 1)
    return (page.replace('</head>', '<style>' + css + '</style></head>', 1)
            .replace('<body id="top"', '<body id="top" class="course-page"', 1)
            .replace('href="#main-content">跳到正文', 'href="#course-title">跳到课程正文', 1)
            .replace('<div class="wrap">', template_main + '<div class="wrap">', 1)
            .replace('<main class="main" id="main-content" tabindex="-1">', '<div class="main" id="main-content" tabindex="-1">', 1)
            .replace('</main></div><a class="topbtn"', '</div></div></main><a class="topbtn"', 1)
            .replace('</body>', i18n_tag + '\n<script>' + script + '</script></body>', 1))


def main():
    names = [f for f, _ in CHAPTERS]
    expected = set(all_site_outputs().values())
    _validate_site_output(OUT)
    with tempfile.TemporaryDirectory(prefix=".site-build-", dir=ROOT) as tmp:
        temp_out = Path(tmp)
        build_digest = source_digest()
        inline_layout_script = INLINE_LAYOUT_PATH.read_text(encoding="utf-8")
        home_md = (SRC / HOME_FNAME).read_text(encoding="utf-8")
        home_heads = parse_headings(home_md)
        home_html, home_n = render(home_md, SRC / HOME_FNAME)
        assert home_n == len(home_heads), f"首页锚点 {home_n} vs 标题 {len(home_heads)}"
        toc, _ = sub_list("index.html", home_heads)
        home_html = re.sub(r"<h1(\b[^>]*>.*?)</h1>", r"<h2\1</h2>", home_html, count=1, flags=re.S)
        pages_en_base = PUBLISHED_PAGES_BASE + "site_en/"
        home_page = apply_page_chrome(
            PAGE.format(
                title="从入门到工业实践", css=CSS, crumb="导读与导航",
                home_href="index.html",
                en_url=pages_en_base + "index.html",
                en_peer="../site_en/index.html",
                source_digest=build_digest,
                inline_layout_script=inline_layout_script,
                site_navigation_script=paired_navigation_script(home_html, home_heads, SRC_EN / HOME_FNAME, overview=True),
                sidebar=sidebar_with_anchors(None, home_heads), toc=toc,
                body=home_html, pn=""),
            page_id="index",
            meta_description=build_meta_description(home_md, "导读与导航", english=False, is_home=True),
        )
        (temp_out / "index.html").write_text(with_course_landing(home_page), encoding="utf-8")
        for i, (fname, label) in enumerate(CHAPTERS):
            md = (SRC / fname).read_text(encoding="utf-8")
            heads = parse_headings(md)
            html_name = fname.replace(".md", ".html")
            body, n = render(md, SRC / fname)
            assert n == len(heads), f"{fname}: 锚点 {n} vs 标题 {len(heads)}"
            navigation = paired_navigation_script(body, heads, SRC_EN / fname, equations=True)
            body, heads = promote_content_headings(body, heads)
            toc, _ = sub_list(html_name, heads, include_level1=True)
            prev = (f'<a href="{names[i-1].replace(".md", ".html")}">← 上一篇</a>'
                    if i > 0 else '<a href="index.html">← 导读</a>')
            nxt = (f'<a href="{names[i+1].replace(".md", ".html")}">下一篇 →</a>'
                   if i < len(names) - 1 else '<a href="index.html">回首页 →</a>')
            pn = f'<div class="pn"><span>{prev}</span><span>{nxt}</span></div>'
            chapter_page = apply_page_chrome(
                PAGE.format(
                    title=label, css=CSS, crumb=label,
                    home_href="index.html",
                    en_url=pages_en_base + html_name,
                    en_peer="../site_en/" + html_name,
                    source_digest=build_digest,
                    inline_layout_script=inline_layout_script,
                    site_navigation_script=navigation,
                    sidebar=sidebar_with_anchors(fname, heads), toc=toc,
                    body=body, pn=pn),
                page_id=fname.removesuffix(".md"),
                toc_rail=build_toc_rail(heads, english=False),
                meta_description=build_meta_description(md, label, english=False),
            )
            (temp_out / html_name).write_text(chapter_page, encoding="utf-8")
        # Old routes render the current topic with its current navigation. The
        # complete page and topic-local aliases work without JavaScript.
        for old, current in LEGACY_HTML_ROUTES.items():
            legacy = (temp_out / current).read_text(encoding="utf-8")
            canonical_url = PUBLISHED_PAGES_BASE + "site/" + current
            legacy = legacy.replace("<head>",
                f'<head>\n<link rel="canonical" href="{canonical_url}">', 1)
            (temp_out / old).write_text(legacy, encoding="utf-8")
        (temp_out / "research").mkdir()
        research_htmls = [
            "index.html" if f == "README.md" else f.replace(".md", ".html")
            for f, _ in RESEARCH
        ]
        for i, (fname, label) in enumerate(RESEARCH):
            source = RESEARCH_ROOT / fname
            md = source.read_text(encoding="utf-8")
            heads = parse_headings(md)
            body, n = render(md, source)
            assert n == len(heads), f"{fname}: 锚点 {n} vs 标题 {len(heads)}"
            html_name = research_htmls[i]
            prev = (
                f'<a href="{research_htmls[i - 1]}" title="{escape(RESEARCH[i - 1][1], quote=True)}">← 上一篇</a>'
                if i > 0
                else '<a href="../index.html">← 教程首页</a>'
            )
            nxt = (
                f'<a href="{research_htmls[i + 1]}" title="{escape(RESEARCH[i + 1][1], quote=True)}">下一篇 →</a>'
                if i < len(RESEARCH) - 1
                else f'<a href="index.html" title="{escape(RESEARCH[0][1], quote=True)}">研究总索引 →</a>'
            )
            pn = f'<div class="pn"><span>{prev}</span><span>{nxt}</span></div>'
            research_page = apply_page_chrome(
                PAGE.format(
                    title=label, css=CSS, crumb=label, home_href="../index.html",
                    en_url=pages_en_base + "research/" + html_name,
                    en_peer="../../site_en/research/" + html_name,
                    source_digest=build_digest, sidebar=research_sidebar(fname, heads),
                    inline_layout_script=inline_layout_script,
                    site_navigation_script=paired_navigation_script(body, heads, RESEARCH_EN_ROOT / fname),
                    toc=sub_list(html_name, heads)[0], body=body, pn=pn),
                page_id="research/" + html_name.removesuffix(".html"),
                is_research=True,
                toc_rail=build_toc_rail(heads, english=False),
                meta_description=build_meta_description(md, label, english=False),
            )
            (temp_out / "research" / html_name).write_text(research_page, encoding="utf-8")
        # Render 2.0 companion pages (solutions, deep-dives, ecosystem, micro_toys).
        companion_entries = [(s, r, l, g, p) for s, r, l, g, p in COMPANION_PAGES_ZH if s.is_file()]
        by_group: dict[str, list[tuple[Path, str, str, str, Path]]] = {}
        for entry in companion_entries:
            by_group.setdefault(entry[3], []).append(entry)
        for group_entries in by_group.values():
            for idx, (src_path, rel_html, label, group, peer_path) in enumerate(group_entries):
                md = src_path.read_text(encoding="utf-8")
                heads = parse_headings(md)
                body, n = render(md, src_path)
                assert n == len(heads), f"{rel_html}: 锚点 {n} vs 标题 {len(heads)}"
                cur_parent = Path(rel_html).parent
                depth = len(cur_parent.parts)
                home_href = os.path.relpath("index.html", cur_parent).replace(os.sep, "/")
                en_peer = os.path.relpath("../site_en/" + rel_html, cur_parent).replace(os.sep, "/")
                prev_href = (
                    os.path.relpath(group_entries[idx - 1][1], cur_parent).replace(os.sep, "/")
                    if idx > 0
                    else home_href
                )
                prev_text = (
                    f'<a href="{prev_href}" title="{escape(group_entries[idx - 1][2], quote=True)}">← 上一篇</a>'
                    if idx > 0
                    else f'<a href="{home_href}">← 教程首页</a>'
                )
                nxt_href = (
                    os.path.relpath(group_entries[idx + 1][1], cur_parent).replace(os.sep, "/")
                    if idx < len(group_entries) - 1
                    else os.path.relpath(group_entries[0][1], cur_parent).replace(os.sep, "/")
                )
                nxt_text = (
                    f'<a href="{nxt_href}" title="{escape(group_entries[idx + 1][2], quote=True)}">下一篇 →</a>'
                    if idx < len(group_entries) - 1
                    else f'<a href="{nxt_href}" title="{escape(group_entries[0][2], quote=True)}">返回目录 →</a>'
                )
                pn = f'<div class="pn"><span>{prev_text}</span><span>{nxt_text}</span></div>'
                nav_js = (
                    paired_navigation_script(body, heads, peer_path)
                    if peer_path.is_file()
                    else SITE_NAVIGATION_SCRIPT
                )
                comp_page = apply_page_chrome(
                    PAGE.format(
                        title=label, css=CSS, crumb=label, home_href=home_href,
                        en_url=pages_en_base + rel_html,
                        en_peer=en_peer,
                        source_digest=build_digest,
                        sidebar=companion_sidebar(rel_html, group, heads, english=False),
                        inline_layout_script=inline_layout_script,
                        site_navigation_script=nav_js,
                        toc=sub_list(Path(rel_html).name, heads)[0],
                        body=body, pn=pn,
                    ),
                    page_id=rel_html.removesuffix(".html"),
                    depth=depth,
                    toc_rail=build_toc_rail(heads, english=False),
                    meta_description=build_meta_description(md, label, english=False),
                )
                out_file = temp_out / rel_html
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_text(comp_page, encoding="utf-8")
        built = {path.relative_to(temp_out).as_posix() for path in temp_out.rglob("*.html")}
        if built != expected:
            raise SystemExit(f"站点产物集合异常：期望 {sorted(expected)}，实际 {sorted(built)}")
        OUT.mkdir(exist_ok=True)
        (OUT / "research").mkdir(exist_ok=True)
        for subdir in COMPANION_SUBDIRS:
            (OUT / subdir).mkdir(parents=True, exist_ok=True)
        stale = [path for path in OUT.glob("*.html") if path.name not in expected]
        stale += [path for path in (OUT / "research").glob("*.html")
                  if "research/" + path.name not in expected]
        for subdir in COMPANION_SUBDIRS:
            stale += [
                path for path in (OUT / subdir).glob("*.html")
                if f"{subdir}/{path.name}" not in expected
            ]
        manifest = json.loads(main_audio_manifest_path(CODE_CHAPTERS).read_text(encoding="utf-8"))
        audio_names = [record["file"] for record in manifest["files"]]
        if len(audio_names) != len(set(audio_names)) or any(not re.fullmatch(r"[a-z0-9_]+\.wav", name) for name in audio_names):
            raise ValueError("音频清单含重复或不安全路径")
        (temp_out / "audio").mkdir()
        (OUT / "audio").mkdir(exist_ok=True)
        for record in manifest["files"]:
            chapter = MAIN_AUDIO_GROUP_CHAPTER[record["group"]]
            if record.get("chapter") != chapter:
                raise ValueError(f"音频章节归属不符：{record['file']}")
            source = main_audio_path(CODE_CHAPTERS, record["group"], record["file"])
            if hashlib.sha256(source.read_bytes()).hexdigest() != record["sha256"]:
                raise ValueError(f"音频校验失败：{source.name}")
            shutil.copy2(source, temp_out / "audio" / source.name)
        stale += [path for path in (OUT / "audio").glob("*.wav") if path.name not in audio_names]
        real_names = stage_real_audio(REAL_AUDIO_ROOT, temp_out / "real_audio")
        (OUT / "real_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "real_audio").iterdir()
                  if path.is_file() and path.name not in real_names]
        room_names = stage_room_audio(ROOM_AUDIO_ROOT, temp_out / "room_audio")
        (OUT / "room_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "room_audio").iterdir()
                  if path.is_file() and path.name not in room_names]
        moving_names = stage_moving_audio(MOVING_AUDIO_ROOT, temp_out / "moving_audio")
        (OUT / "moving_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "moving_audio").iterdir()
                  if path.is_file() and path.name not in moving_names]
        tracking_names = stage_tracking_audio(TRACKING_AUDIO_ROOT, temp_out / "tracking_audio")
        (OUT / "tracking_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "tracking_audio").iterdir()
                  if path.is_file() and path.name not in tracking_names]
        gss_names = stage_gss_audio(GSS_AUDIO_ROOT, temp_out / "gss_audio")
        (OUT / "gss_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "gss_audio").iterdir()
                  if path.is_file() and path.name not in gss_names]
        binaural_names = stage_binaural_audio(BINAURAL_AUDIO_ROOT, temp_out / "binaural_audio")
        (OUT / "binaural_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "binaural_audio").iterdir()
                  if path.is_file() and path.name not in binaural_names]
        stft_names = stage_stft_audio(STFT_AUDIO_ROOT, temp_out / "stft_audio")
        (OUT / "stft_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "stft_audio").iterdir()
                  if path.is_file() and path.name not in stft_names]
        geometry_names = stage_geometry_audio(GEOMETRY_AUDIO_ROOT, temp_out / "geometry_audio")
        (OUT / "geometry_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "geometry_audio").iterdir()
                  if path.is_file() and path.name not in geometry_names]
        focus_names = stage_focus_audio(FOCUS_AUDIO_ROOT, temp_out / "focus_audio")
        (OUT / "focus_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "focus_audio").iterdir()
                  if path.is_file() and path.name not in focus_names]
        derivative_names = stage_derivative_audio(DERIVATIVE_AUDIO_ROOT, temp_out / "derivative_audio")
        (OUT / "derivative_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "derivative_audio").iterdir()
                  if path.is_file() and path.name not in derivative_names]
        apa_names = stage_apa_audio(APA_AUDIO_ROOT, temp_out / "apa_audio")
        (OUT / "apa_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "apa_audio").iterdir()
                  if path.is_file() and path.name not in apa_names]
        reference_names = stage_reference_audio(REFERENCE_AUDIO_ROOT, temp_out / "reference_audio")
        (OUT / "reference_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "reference_audio").iterdir()
                  if path.is_file() and path.name not in reference_names]
        delay_names = stage_delay_audio(DELAY_AUDIO_ROOT, temp_out / "delay_audio")
        (OUT / "delay_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "delay_audio").iterdir()
                  if path.is_file() and path.name not in delay_names]
        css_names = stage_css_audio(CSS_AUDIO_ROOT, temp_out / "css_audio")
        (OUT / "css_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "css_audio").iterdir()
                  if path.is_file() and path.name not in css_names]
        mint_names = stage_mint_audio(MINT_AUDIO_ROOT, temp_out / "mint_audio")
        (OUT / "mint_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "mint_audio").iterdir()
                  if path.is_file() and path.name not in mint_names]
        mask_names = stage_mask_audio(MASK_AUDIO_ROOT, temp_out / "mask_audio")
        (OUT / "mask_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "mask_audio").iterdir()
                  if path.is_file() and path.name not in mask_names]
        noise_names = stage_noise_audio(NOISE_AUDIO_ROOT, temp_out / "noise_audio")
        (OUT / "noise_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "noise_audio").iterdir()
                  if path.is_file() and path.name not in noise_names]
        channel_names = stage_channel_audio(CHANNEL_AUDIO_ROOT, temp_out / "channel_audio")
        (OUT / "channel_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "channel_audio").iterdir()
                  if path.is_file() and path.name not in channel_names]
        scenario_names = stage_scenario_audio(SCENARIO_AUDIO_ROOT, temp_out / "scenario_audio")
        (OUT / "scenario_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "scenario_audio").iterdir()
                  if path.is_file() and path.name not in scenario_names]
        weighted_names = stage_weighted_audio(WEIGHTED_AUDIO_ROOT, temp_out / "weighted_audio")
        (OUT / "weighted_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "weighted_audio").iterdir()
                  if path.is_file() and path.name not in weighted_names]
        response_names = stage_response_audio(RESPONSE_AUDIO_ROOT, temp_out / "response_audio")
        (OUT / "response_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "response_audio").iterdir()
                  if path.is_file() and path.name not in response_names]
        imaging_names = stage_imaging_audio(IMAGING_AUDIO_ROOT, temp_out / "imaging_audio")
        (OUT / "imaging_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "imaging_audio").iterdir()
                  if path.is_file() and path.name not in imaging_names]
        distributed_names = stage_distributed_audio(DISTRIBUTED_AUDIO_ROOT, temp_out / "distributed_audio")
        (OUT / "distributed_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "distributed_audio").iterdir()
                  if path.is_file() and path.name not in distributed_names]
        wearable_names = stage_wearable_audio(WEARABLE_AUDIO_ROOT, temp_out / "wearable_audio")
        (OUT / "wearable_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "wearable_audio").iterdir()
                  if path.is_file() and path.name not in wearable_names]
        tse_names = stage_tse_audio(TSE_AUDIO_ROOT, temp_out / "tse_audio")
        (OUT / "tse_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "tse_audio").iterdir()
                  if path.is_file() and path.name not in tse_names]
        spectral_names = stage_spectral_audio(SPECTRAL_AUDIO_ROOT, temp_out / "spectral_audio")
        (OUT / "spectral_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "spectral_audio").iterdir()
                  if path.is_file() and path.name not in spectral_names]
        sweep_names = stage_sweep_audio(SWEEP_AUDIO_ROOT, temp_out / 'sweep_audio')
        (OUT / 'sweep_audio').mkdir(exist_ok=True)
        stale += [path for path in (OUT / "sweep_audio").iterdir()
                  if path.is_file() and path.name not in sweep_names]
        baseline_names = stage_baseline_audio(BASELINE_AUDIO_ROOT, temp_out / 'baseline_audio')
        (OUT / 'baseline_audio').mkdir(exist_ok=True)
        stale += [path for path in (OUT / "baseline_audio").iterdir()
                  if path.is_file() and path.name not in baseline_names]
        reflection_names = stage_reflection_audio(REFLECTION_AUDIO_ROOT, temp_out / 'reflection_audio')
        (OUT / 'reflection_audio').mkdir(exist_ok=True)
        stale += [path for path in (OUT / "reflection_audio").iterdir()
                  if path.is_file() and path.name not in reflection_names]
        binaural_beamforming_names = stage_binaural_beamforming_audio(
            BINAURAL_BEAMFORMING_ROOT, temp_out / "binaural_beamforming_audio")
        (OUT / "binaural_beamforming_audio").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "binaural_beamforming_audio").iterdir()
                  if path.is_file() and path.name not in binaural_beamforming_names]
        phase_names = stage_phase_audio(PHASE_AUDIO_ROOT, temp_out / 'phase_audio')
        (OUT / 'phase_audio').mkdir(exist_ok=True)
        stale += [path for path in (OUT / "phase_audio").iterdir()
                  if path.is_file() and path.name not in phase_names]
        asset_names = stage_site_assets(temp_out / "assets", lang="zh")
        (OUT / "assets").mkdir(exist_ok=True)
        stale += [path for path in (OUT / "assets").iterdir()
                  if path.is_file() and path.name not in asset_names]
        if source_digest() != build_digest:
            raise SystemExit("中文站点构建期间发布输入发生变化。现有站点已保留，请重新构建。")
        publish_files([(temp_out / name, OUT / name) for name in sorted(expected)] +
                      [(temp_out / "assets" / name, OUT / "assets" / name)
                       for name in sorted(asset_names)] +
                      [(temp_out / "audio" / name, OUT / "audio" / name) for name in audio_names] +
                      [(temp_out / "real_audio" / name, OUT / "real_audio" / name)
                       for name in sorted(real_names)] +
                      [(temp_out / "room_audio" / name, OUT / "room_audio" / name)
                       for name in sorted(room_names)] +
                      [(temp_out / "moving_audio" / name, OUT / "moving_audio" / name)
                       for name in sorted(moving_names)] +
                      [(temp_out / "tracking_audio" / name, OUT / "tracking_audio" / name)
                       for name in sorted(tracking_names)] +
                      [(temp_out / "gss_audio" / name, OUT / "gss_audio" / name)
                       for name in sorted(gss_names)] +
                      [(temp_out / "binaural_audio" / name, OUT / "binaural_audio" / name)
                       for name in sorted(binaural_names)] +
                      [(temp_out / "stft_audio" / name, OUT / "stft_audio" / name)
                       for name in sorted(stft_names)] +
                      [(temp_out / "geometry_audio" / name, OUT / "geometry_audio" / name)
                       for name in sorted(geometry_names)] +
                      [(temp_out / "focus_audio" / name, OUT / "focus_audio" / name)
                       for name in sorted(focus_names)] +
                      [(temp_out / "derivative_audio" / name, OUT / "derivative_audio" / name)
                       for name in sorted(derivative_names)] +
                      [(temp_out / "apa_audio" / name, OUT / "apa_audio" / name)
                       for name in sorted(apa_names)] +
                      [(temp_out / "reference_audio" / name, OUT / "reference_audio" / name)
                       for name in sorted(reference_names)] +
                      [(temp_out / "delay_audio" / name, OUT / "delay_audio" / name)
                       for name in sorted(delay_names)] +
                      [(temp_out / "css_audio" / name, OUT / "css_audio" / name)
                       for name in sorted(css_names)] +
                      [(temp_out / "mint_audio" / name, OUT / "mint_audio" / name)
                       for name in sorted(mint_names)] +
                      [(temp_out / "mask_audio" / name, OUT / "mask_audio" / name)
                       for name in sorted(mask_names)] +
                      [(temp_out / "noise_audio" / name, OUT / "noise_audio" / name)
                       for name in sorted(noise_names)] +
                      [(temp_out / "channel_audio" / name, OUT / "channel_audio" / name)
                       for name in sorted(channel_names)] +
                      [(temp_out / "scenario_audio" / name, OUT / "scenario_audio" / name)
                       for name in sorted(scenario_names)] +
                      [(temp_out / "weighted_audio" / name, OUT / "weighted_audio" / name)
                       for name in sorted(weighted_names)] +
                      [(temp_out / "response_audio" / name, OUT / "response_audio" / name)
                       for name in sorted(response_names)] +
                      [(temp_out / "imaging_audio" / name, OUT / "imaging_audio" / name)
                       for name in sorted(imaging_names)] +
                      [(temp_out / "distributed_audio" / name, OUT / "distributed_audio" / name)
                       for name in sorted(distributed_names)] +
                      [(temp_out / "wearable_audio" / name, OUT / "wearable_audio" / name)
                       for name in sorted(wearable_names)] +
                      [(temp_out / "tse_audio" / name, OUT / "tse_audio" / name)
                       for name in sorted(tse_names)] +
                      [(temp_out / "spectral_audio" / name, OUT / "spectral_audio" / name)
                       for name in sorted(spectral_names)] +
                      [(temp_out / 'sweep_audio' / name, OUT / 'sweep_audio' / name)
                       for name in sorted(sweep_names)] +
                      [(temp_out / 'baseline_audio' / name, OUT / 'baseline_audio' / name)
                       for name in sorted(baseline_names)] +
                      [(temp_out / 'reflection_audio' / name, OUT / 'reflection_audio' / name)
                       for name in sorted(reflection_names)] +
                      [(temp_out / 'phase_audio' / name, OUT / 'phase_audio' / name)
                       for name in sorted(phase_names)] +
                      [(temp_out / "binaural_beamforming_audio" / name, OUT / "binaural_beamforming_audio" / name)
                       for name in sorted(binaural_beamforming_names)], stale, boundary=OUT)
    print("DONE", len(expected), "pages")


if __name__ == "__main__":
    main()
