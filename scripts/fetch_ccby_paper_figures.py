#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch, verify, and bilingually frame official CC BY 4.0 arXiv paper figures.

Generates ``figures/fig293_*.png`` through ``figures/fig304_*.png`` and matching
English-framed ``figures_en/fig293_*.png`` through ``figures_en/fig304_*.png``
directly from verified CC BY 4.0 arXiv e-print archives (or official arXiv PDFs
when a figure is compiled natively via LaTeX/TikZ or structured tables).

All downloaded archives, HTML pages, PDFs, and intermediate rasters live strictly
outside the repository under ``/tmp/masp_paper_src_cache_v3/``.

Usage:
    .venv/bin/python scripts/fetch_ccby_paper_figures.py          # fetch & build all 24 PNGs + lock
    .venv/bin/python scripts/fetch_ccby_paper_figures.py --check  # offline read-only verification
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from typing import Any
import urllib.request
import zipfile

from PIL import Image, ImageDraw, ImageFont, ImageOps, PngImagePlugin

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.plot_style import (  # noqa: E402
    AXES_BG,
    BLUE,
    BORDER,
    INK,
    MUTED,
    PAPER_BG,
    TINT_BLUE,
    TINT_NEUTRAL,
)

FIGURES_ZH_DIR = ROOT / "figures"
FIGURES_EN_DIR = ROOT / "figures_en"
LOCK_PATH = ROOT / "scripts" / "PAPER_FIGURES.lock.json"
SCRIPT_REL = "scripts/fetch_ccby_paper_figures.py"
PLOT_STYLE_REL = "scripts/plot_style.py"
LOCK_REL = "scripts/PAPER_FIGURES.lock.json"

CACHE_ROOT = Path("/tmp/masp_paper_src_cache_v3")
EXTRACTED_ROOT = CACHE_ROOT / "extracted"
RENDER_BIN = CACHE_ROOT / "render_pdf"
RENDER_SWIFT = CACHE_ROOT / "render_pdf.swift"

USER_AGENT = (
    "Mozilla/5.0 (compatible; MASP-Tutorial-CCBY-FigureFetcher/1.0; "
    "+https://github.com/nanless/microphone-array-signal-processing)"
)

MAX_PNG_BYTES = 250 * 1024  # 250 KiB hard ceiling per PNG
MIN_WIDTH_PX = 800
MIN_HEIGHT_PX = 300
TARGET_WIDTH_CANDIDATES = (1560, 1480, 1420, 1400)
COLOR_CANDIDATES = (256, 224, 192, 160, 128, 96)
OUTPUT_DPI = 150

CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)

SWIFT_PDF_RENDERER_SOURCE = r"""
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

guard CommandLine.arguments.count >= 5 else {
    fputs("Usage: render_pdf <pdf_path> <page_1based> <dpi> <out_png> [x0 y0 x1 y1]\n", stderr)
    exit(2)
}
let pdfPath = CommandLine.arguments[1]
let pageNum = Int(CommandLine.arguments[2]) ?? 1
let dpi = Double(CommandLine.arguments[3]) ?? 240.0
let outPath = CommandLine.arguments[4]

let url = URL(fileURLWithPath: pdfPath) as CFURL
guard let doc = CGPDFDocument(url), let page = doc.page(at: pageNum) else {
    fputs("Failed to open PDF or page \(pageNum)\n", stderr)
    exit(1)
}
var box = page.getBoxRect(.cropBox)
if CommandLine.arguments.count == 9 {
    let fx0 = Double(CommandLine.arguments[5])!
    let fy0 = Double(CommandLine.arguments[6])!
    let fx1 = Double(CommandLine.arguments[7])!
    let fy1 = Double(CommandLine.arguments[8])!
    let nx = box.origin.x + box.size.width * fx0
    let nw = box.size.width * (fx1 - fx0)
    let ny = box.origin.y + box.size.height * (1.0 - fy1)
    let nh = box.size.height * (fy1 - fy0)
    box = CGRect(x: nx, y: ny, width: nw, height: nh)
}
let scale = dpi / 72.0
let width = max(1, Int(ceil(box.size.width * scale)))
let height = max(1, Int(ceil(box.size.height * scale)))

let colorSpace = CGColorSpaceCreateDeviceRGB()
guard let ctx = CGContext(
    data: nil,
    width: width,
    height: height,
    bitsPerComponent: 8,
    bytesPerRow: 0,
    space: colorSpace,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
) else {
    fputs("Failed to create CGContext\n", stderr)
    exit(1)
}
ctx.setFillColor(red: 1.0, green: 1.0, blue: 1.0, alpha: 1.0)
ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
ctx.interpolationQuality = .high
ctx.setShouldAntialias(true)
ctx.setAllowsAntialiasing(true)
ctx.scaleBy(x: CGFloat(scale), y: CGFloat(scale))
ctx.translateBy(x: -box.origin.x, y: -box.origin.y)
ctx.drawPDFPage(page)

guard let image = ctx.makeImage() else {
    fputs("Failed to make CGImage\n", stderr)
    exit(1)
}
let outURL = URL(fileURLWithPath: outPath) as CFURL
guard let dest = CGImageDestinationCreateWithURL(outURL, UTType.png.identifier as CFString, 1, nil) else {
    fputs("Failed to create PNG destination\n", stderr)
    exit(1)
}
CGImageDestinationAddImage(dest, image, nil)
if !CGImageDestinationFinalize(dest) {
    fputs("Failed to write PNG\n", stderr)
    exit(1)
}
"""


@dataclass(frozen=True)
class SourcePart:
    """One extracted image or PDF page region from a CC BY 4.0 arXiv source."""

    arxiv_id: str
    member: str  # Path inside e-print archive, or "PDF:<arxiv_id>.pdf" for compiled arXiv PDF
    page: int = 1
    crop_frac: tuple[float, float, float, float] | None = None  # (x0, y0, x1, y1) from top-left
    dpi: int = 240
    zh_label: str = ""
    en_label: str = ""
    max_width_frac: float = 1.0


@dataclass(frozen=True)
class PaperFigureSpec:
    """Declarative specification for one bilingually framed CC BY 4.0 figure."""

    filename: str
    primary_arxiv_id: str
    companion_arxiv_ids: tuple[str, ...]
    chapters: str
    paper_short: str
    authors_short: str
    year: str
    zh_title: str
    zh_subtitle: str
    en_title: str
    en_subtitle: str
    zh_attribution: str
    en_attribution: str
    layout: str  # "single", "vstack", "locata_3panel", "aec_1top_2bot"
    parts: tuple[SourcePart, ...]
    preferred_width: int = 1560


SPECS: tuple[PaperFigureSpec, ...] = (
    PaperFigureSpec(
        filename="fig293_paper_locata_arrays.png",
        primary_arxiv_id="1909.01008",
        companion_arxiv_ids=(),
        chapters="Ch03/Ch04/Ch09",
        paper_short="LOCATA Challenge",
        authors_short="Evers et al.",
        year="2020",
        zh_title="LOCATA 挑战赛真实硬件阵列几何官方示意图",
        zh_subtitle="12 麦机器人头、15 麦 DICIT 不等距线阵与 4 麦人工头助听器阵列（arXiv:1909.01008 原图）",
        en_title="LOCATA Challenge Real-World Microphone Array Geometries",
        en_subtitle="12-ch robot head, 15-ch DICIT nested linear array, and 4-ch dummy-head hearing aids (arXiv:1909.01008)",
        zh_attribution="原图来源：Evers et al. (2020), IEEE/ACM TASLP / arXiv:1909.01008, Fig. 2 (robot.pdf, dicit.pdf, hearingaids.png) · 许可：CC BY 4.0",
        en_attribution="Source: Evers et al. (2020), IEEE/ACM TASLP / arXiv:1909.01008, Fig. 2 (robot.pdf, dicit.pdf, hearingaids.png) | License: CC BY 4.0",
        layout="locata_3panel",
        parts=(
            SourcePart(
                arxiv_id="1909.01008",
                member="Figures/robot.pdf",
                dpi=240,
                zh_label="(a) 12 麦机器人头四视图（Robot Head）",
                en_label="(a) 12-Mic Robot Head Array (4 Views)",
            ),
            SourcePart(
                arxiv_id="1909.01008",
                member="Figures/dicit.pdf",
                dpi=240,
                zh_label="(b) 15 麦 DICIT 嵌套不等距线性阵列",
                en_label="(b) 15-Mic DICIT Nested Linear Array",
            ),
            SourcePart(
                arxiv_id="1909.01008",
                member="Figures/hearingaids.png",
                zh_label="(c) 4 麦人工头助听器",
                en_label="(c) 4-Mic Hearing Aids",
            ),
        ),
    ),
    PaperFigureSpec(
        filename="fig294_paper_said_architecture.png",
        primary_arxiv_id="2609.31492",
        companion_arxiv_ids=(),
        chapters="Ch04/Ch12",
        paper_short="SAID (DCASE 2026 Task 3 #1)",
        authors_short="Wang et al.",
        year="2026",
        zh_title="SAID 语义声学成像检测器官方总架构（Audio2Sph + Sph2Imaging）",
        zh_subtitle="球面交叉注意力全景特征提取与多尺度槽位掩码声学成像解码器（arXiv:2609.31492 原图）",
        en_title="SAID Semantic Acoustic Imaging Detector Architecture (Audio2Sph + Sph2Imaging)",
        en_subtitle="Spherical cross-attention panoramic encoder and multi-scale slot-mask acoustic imaging decoder (arXiv:2609.31492)",
        zh_attribution="原图来源：Wang et al. (2026), arXiv:2609.31492, Figs. 2–3 (figures/ppt_diagrams.pdf, pp. 2–3) · 许可：CC BY 4.0",
        en_attribution="Source: Wang et al. (2026), arXiv:2609.31492, Figs. 2-3 (figures/ppt_diagrams.pdf, pp. 2-3) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="2609.31492",
                member="figures/ppt_diagrams.pdf",
                page=2,
                crop_frac=(0.0, 0.005, 0.972, 0.680),
                dpi=220,
                zh_label="(a) Audio2Sph：多通道 STFT 经 ConvNeXt 与球面交叉注意力映射至全景网格",
                en_label="(a) Audio2Sph: Multi-Channel STFT to Spherical Panoramic Grid via ConvNeXt & Cross-Attention",
            ),
            SourcePart(
                arxiv_id="2609.31492",
                member="figures/ppt_diagrams.pdf",
                page=3,
                crop_frac=(0.0, 0.008, 1.0, 1.0),
                dpi=220,
                zh_label="(b) Sph2Imaging：多尺度空间特征融合 PaSST 语义输出标注声学成像图",
                en_label="(b) Sph2Imaging: Multi-Scale Spatial Features + PaSST Semantics to Labeled Acoustic Maps",
            ),
        ),
        preferred_width=1420,
    ),
    PaperFigureSpec(
        filename="fig295_paper_mc_tfgridnet.png",
        primary_arxiv_id="2211.12433",
        companion_arxiv_ids=(),
        chapters="Ch05/Ch08",
        paper_short="MC TF-GridNet (TASLP)",
        authors_short="Wang et al.",
        year="2023",
        zh_title="多通道 TF-GridNet 三路径复谱映射官方总架构图",
        zh_subtitle="帧内全频带 + 子带时间 + 跨帧多头自注意力联合空时频建模（arXiv:2211.12433 原图）",
        en_title="Multi-Channel TF-GridNet Three-Path Complex Spectral Mapping Architecture",
        en_subtitle="Intra-frame full-band, sub-band temporal, and cross-frame multi-head self-attention blocks (arXiv:2211.12433)",
        zh_attribution="原图来源：Wang et al. (2023), IEEE/ACM TASLP / arXiv:2211.12433, Fig. 2 (GridNet_overview_combined.pdf) · 许可：CC BY 4.0",
        en_attribution="Source: Wang et al. (2023), IEEE/ACM TASLP / arXiv:2211.12433, Fig. 2 (GridNet_overview_combined.pdf) | License: CC BY 4.0",
        layout="single",
        parts=(
            SourcePart(
                arxiv_id="2211.12433",
                member="GridNet_overview_combined.pdf",
                dpi=240,
            ),
        ),
    ),
    PaperFigureSpec(
        filename="fig296_paper_twostage_tfgridnet.png",
        primary_arxiv_id="2209.03952",
        companion_arxiv_ids=("2211.12433",),
        chapters="Ch05/Ch07",
        paper_short="Two-Stage TF-GridNet",
        authors_short="Wang et al.",
        year="2022/2023",
        zh_title="两阶段神经分离 + 物理多帧维纳滤波（MFWF）与基础 TF-GridNet 框架图",
        zh_subtitle="DNN1 神经初分离 → 物理 MFWF 波束滤波 → DNN2 二次精修，及单级复谱映射核（arXiv:2211.12433 & 2209.03952）",
        en_title="Two-Stage Neural Separation + Physical MFWF & Base TF-GridNet Overview",
        en_subtitle="DNN1 initial separation, physical MFWF filtering, and DNN2 refinement, paired with base TF-GridNet (arXiv:2211.12433 & 2209.03952)",
        zh_attribution="原图来源：Wang et al. (2023/2022), arXiv:2211.12433 Fig. 1 & arXiv:2209.03952 Fig. 1 (system_overview.pdf) · 许可：CC BY 4.0",
        en_attribution="Source: Wang et al. (2023/2022), arXiv:2211.12433 Fig. 1 & arXiv:2209.03952 Fig. 1 (system_overview.pdf) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="2211.12433",
                member="system_overview.pdf",
                dpi=240,
                zh_label="(a) 两阶段神经分离 + 物理多帧维纳滤波闭环框架（DNN1 → MFWF → DNN2，arXiv:2211.12433）",
                en_label="(a) Two-Stage Neural Separation + Physical Multi-Frame Wiener Filter (DNN1 / MFWF / DNN2, arXiv:2211.12433)",
                max_width_frac=0.88,
            ),
            SourcePart(
                arxiv_id="2209.03952",
                member="system_overview.pdf",
                dpi=240,
                zh_label="(b) 基础单级 TF-GridNet 复谱映射骨干架构（arXiv:2209.03952）",
                en_label="(b) Base Single-Stage TF-GridNet Complex Spectral Mapping Backbone (arXiv:2209.03952)",
                max_width_frac=0.76,
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig297_paper_deft_mamba.png",
        primary_arxiv_id="2409.12413",
        companion_arxiv_ids=(),
        chapters="Ch05",
        paper_short="DeFT-Mamba",
        authors_short="Lee & Choi",
        year="2024",
        zh_title="DeFT-Mamba 多通道通用分离与分类官方总架构（GCB + Hybrid Mamba）",
        zh_subtitle="门控卷积块（GCB）、多头 Flash Attention 与双向 Mamba2-FFN 时频交替建模（arXiv:2409.12413 原图）",
        en_title="DeFT-Mamba Multichannel Separation & Classification Architecture (GCB + Hybrid Mamba)",
        en_subtitle="Gated Convolution Block (GCB), Flash Attention MHSA, and Bi-Mamba2 FFN across F/T axes (arXiv:2409.12413)",
        zh_attribution="原图来源：Lee & Choi (2024), IEEE ICASSP / arXiv:2409.12413, Fig. 1 (Figure/Framework.png) · 许可：CC BY 4.0",
        en_attribution="Source: Lee & Choi (2024), IEEE ICASSP / arXiv:2409.12413, Fig. 1 (Figure/Framework.png) | License: CC BY 4.0",
        layout="single",
        parts=(
            SourcePart(
                arxiv_id="2409.12413",
                member="Figure/Framework.png",
            ),
        ),
    ),
    PaperFigureSpec(
        filename="fig298_paper_ambidrop.png",
        primary_arxiv_id="2509.14855",
        companion_arxiv_ids=(),
        chapters="Ch05/Ch14",
        paper_short="AmbiDrop",
        authors_short="Tatarjitzky & Rafaely",
        year="2025",
        zh_title="AmbiDrop 球谐投影与通道随机丢弃（Channel Dropout）阵列无关架构图",
        zh_subtitle="训练阶段 Ambisonics 通道丢弃与推理阶段 ASM 编码，泛化至未见阵列几何（arXiv:2509.14855 原图）",
        en_title="AmbiDrop Ambisonics Projection & Channel-Wise Dropout Array-Agnostic Architecture",
        en_subtitle="Training with channel-wise dropout vs. ASM inference, generalizing across unseen array geometries (arXiv:2509.14855)",
        zh_attribution="原图来源：Tatarjitzky & Rafaely (2025), arXiv:2509.14855, Figs. 1–3 (官方 LaTeX/TikZ PDF pp. 2–3) · 许可：CC BY 4.0",
        en_attribution="Source: Tatarjitzky & Rafaely (2025), arXiv:2509.14855, Figs. 1-3 (official LaTeX/TikZ PDF pp. 2-3) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="2509.14855",
                member="PDF:2509.14855.pdf",
                page=2,
                crop_frac=(0.115, 0.084, 0.888, 0.214),
                dpi=280,
                zh_label="(a) 训练阶段（Ambisonics 通道丢弃）与推理阶段（任意阵列 ASM 编码）流程框图（原论文 Fig. 1）",
                en_label="(a) Training (Input Channel-Wise Dropout) & Inference (Arbitrary-Array ASM Encoding) Pipeline (Fig. 1)",
            ),
            SourcePart(
                arxiv_id="2509.14855",
                member="PDF:2509.14855.pdf",
                page=3,
                crop_frac=(0.095, 0.085, 0.905, 0.336),
                dpi=260,
                zh_label="(b) 6 种训练阵列几何与 6 种未见测试阵列几何对比（原论文 Figs. 2–3）",
                en_label="(b) Six Training Array Geometries vs. Six Unseen Test Array Geometries (Figs. 2-3)",
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig299_paper_align_ulcnet.png",
        primary_arxiv_id="2410.13620",
        companion_arxiv_ids=(),
        chapters="Ch06",
        paper_short="Align-ULCNet",
        authors_short="Shetu et al.",
        year="2024",
        zh_title="Align-ULCNet 潜空间时间对齐与 C-SamFR 低复杂度回声消除架构图",
        zh_subtitle="近端/远端双流 C-SamFR 特征提取 → 潜空间时间对齐块 → 两阶段子带 GRU 净化（arXiv:2410.13620 原图）",
        en_title="Align-ULCNet Latent Time Alignment & C-SamFR Low-Complexity AEC Architecture",
        en_subtitle="Dual-stream C-SamFR encoders, latent Time Alignment block, and two-stage sub-band GRU enhancement (arXiv:2410.13620)",
        zh_attribution="原图来源：Shetu et al. (2024), arXiv:2410.13620, Fig. 1 (C-SamFR.png) · 许可：CC BY 4.0",
        en_attribution="Source: Shetu et al. (2024), arXiv:2410.13620, Fig. 1 (C-SamFR.png) | License: CC BY 4.0",
        layout="single",
        parts=(
            SourcePart(
                arxiv_id="2410.13620",
                member="C-SamFR.png",
            ),
        ),
    ),
    PaperFigureSpec(
        filename="fig300_paper_aec2023_challenge.png",
        primary_arxiv_id="2309.12553",
        companion_arxiv_ids=(),
        chapters="Ch06",
        paper_short="ICASSP 2023 AEC Challenge",
        authors_short="Cutler et al.",
        year="2023",
        zh_title="ICASSP 2023 AEC 挑战赛传输延迟链路与真实盲测声学分布原图",
        zh_subtitle="ITU-T P.831 回声消除测试延迟定义、桌面/移动实测 RT60 分布与近端 P.808 MOS 分布（arXiv:2309.12553）",
        en_title="ICASSP 2023 AEC Challenge Delay Test Setup & Real Blind-Test Distributions",
        en_subtitle="ITU-T P.831 transmission-delay test pipeline, Desktop/Mobile RT60 histograms, and P.808 MOS spread (arXiv:2309.12553)",
        zh_attribution="原图来源：Cutler et al. (2023), IEEE ICASSP / arXiv:2309.12553, Figs. 1, 2, 5 (aec-pipeline.png, T60_ICASSP2022_split.png, p808mos5000.png) · 许可：CC BY 4.0",
        en_attribution="Source: Cutler et al. (2023), IEEE ICASSP / arXiv:2309.12553, Figs. 1, 2, 5 (aec-pipeline.png, T60_ICASSP2022_split.png, p808mos5000.png) | License: CC BY 4.0",
        layout="aec_1top_2bot",
        parts=(
            SourcePart(
                arxiv_id="2309.12553",
                member="figures/aec-pipeline.png",
                zh_label="(a) ITU-T Rec. P.831 传输延迟与回声路径测试链路定义",
                en_label="(a) ITU-T Rec. P.831 Transmission Delay & Echo Path Test Setup",
            ),
            SourcePart(
                arxiv_id="2309.12553",
                member="figures/T60_ICASSP2022_split.png",
                zh_label="(b) 真实盲测集 RT60 分布（左：桌面端；右：移动端）",
                en_label="(b) Blind-Test RT60 Distribution (Left: Desktop; Right: Mobile)",
            ),
            SourcePart(
                arxiv_id="2309.12553",
                member="figures/p808mos5000.png",
                zh_label="(c) 5000 条近端单讲语音 P.808 MOS 排序分布（95% 置信区间）",
                en_label="(c) Sorted Near-End Single-Talk P.808 MOS with 95% CIs (5000 Clips)",
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig301_paper_dns5_challenge.png",
        primary_arxiv_id="2303.11510",
        companion_arxiv_ids=(),
        chapters="Ch10/Ch15",
        paper_short="ICASSP 2023 DNS5 Challenge",
        authors_short="Dubey et al.",
        year="2023",
        zh_title="ICASSP 2023 DNS5 挑战赛 48 kHz 个性化语音增强盲测官方总榜",
        zh_subtitle="Track-1 头戴耳机与 Track-2 扬声器免提赛道个性化 P.835 SIG/BAK/OVRL MOS 与 WAcc 评测（arXiv:2303.11510）",
        en_title="ICASSP 2023 DNS5 Challenge 48 kHz Personalized Enhancement Blind-Test Results",
        en_subtitle="Personalized P.835 SIG/BAK/OVRL MOS, Word Accuracy (WAcc), and overall Score on Track-1 & Track-2 (arXiv:2303.11510)",
        zh_attribution="原图来源：Dubey et al. (2023), IEEE ICASSP / arXiv:2303.11510, Fig. 1 (figs/comb_final_results.png) · 许可：CC BY 4.0",
        en_attribution="Source: Dubey et al. (2023), IEEE ICASSP / arXiv:2303.11510, Fig. 1 (figs/comb_final_results.png) | License: CC BY 4.0",
        layout="single",
        parts=(
            SourcePart(
                arxiv_id="2303.11510",
                member="figs/comb_final_results.png",
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig302_paper_urgent24_benchmark.png",
        primary_arxiv_id="2406.04660",
        companion_arxiv_ids=(),
        chapters="Ch07/Ch11",
        paper_short="URGENT 2024 Challenge",
        authors_short="Zhang et al.",
        year="2024",
        zh_title="URGENT 2024 通用语音增强多退化跨采样率任务与多维基准雷达图",
        zh_subtitle="跨 {8..48} kHz 采样率无关增强（SFI）与 7 类退化联合建模，及 10 维基线对比（arXiv:2406.04660）",
        en_title="URGENT 2024 Universal Cross-Sampling-Rate SE Task & 10-Metric Benchmark Radar",
        en_subtitle="Sampling-frequency-independent (SFI) enhancement over {8..48} kHz distortions and baseline radar (arXiv:2406.04660)",
        zh_attribution="原图来源：Zhang et al. (2024), Interspeech / arXiv:2406.04660, Figs. 1 & 3 (figs/overview.pdf, figs/radar.pdf) · 许可：CC BY 4.0",
        en_attribution="Source: Zhang et al. (2024), Interspeech / arXiv:2406.04660, Figs. 1 & 3 (figs/overview.pdf, figs/radar.pdf) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="2406.04660",
                member="figs/overview.pdf",
                dpi=240,
                zh_label="(a) 通用多退化与跨采样率（8–48 kHz）语音增强任务定义（原论文 Fig. 1）",
                en_label="(a) Universal Multi-Distortion & Cross-Sampling-Rate (8-48 kHz) Task Definition (Fig. 1)",
                max_width_frac=0.96,
            ),
            SourcePart(
                arxiv_id="2406.04660",
                member="figs/radar.pdf",
                dpi=220,
                zh_label="(b) 10 项全维度语音质量与下游 ASR 指标基线雷达对比（原论文 Fig. 3）",
                en_label="(b) 10-Metric Objective, Perceptual & Downstream ASR Baseline Radar Plot (Fig. 3)",
                max_width_frac=0.60,
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig303_paper_notsofar1_pipeline.png",
        primary_arxiv_id="2401.08887",
        companion_arxiv_ids=(),
        chapters="Ch08/Ch13/Ch15",
        paper_short="NOTSOFAR-1 Challenge",
        authors_short="Vinnikov et al.",
        year="2024",
        zh_title="NOTSOFAR-1 真实会议室阵列布置与单/多通道基准规格官方原表",
        zh_subtitle="8 类商用桌面环形 7 麦与房前线阵布置（Table 2）及 315 场真实会议多通道划分（Table 1，arXiv:2401.08887）",
        en_title="NOTSOFAR-1 Real Meeting Room Array Placement & Multi-Channel Dataset Specifications",
        en_subtitle="8 commercial tabletop 7-mic circular / front-of-room linear devices (Table 2) & 315-meeting split (Table 1, arXiv:2401.08887)",
        zh_attribution="原图来源：Vinnikov et al. (2024), arXiv:2401.08887, Tables 1–2 (官方 CC BY 4.0 PDF pp. 3–4) · 许可：CC BY 4.0",
        en_attribution="Source: Vinnikov et al. (2024), arXiv:2401.08887, Tables 1-2 (official CC BY 4.0 PDF pp. 3-4) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="2401.08887",
                member="PDF:2401.08887.pdf",
                page=4,
                crop_frac=(0.088, 0.084, 0.914, 0.402),
                dpi=260,
                zh_label="(a) 真实会议室 8 类录制设备的空间摆放、阵列几何与单/多通道流配置（原论文 Table 2）",
                en_label="(a) Real Meeting Room Recording Devices, Array Geometries & SC/MC Streams (Table 2)",
            ),
            SourcePart(
                arxiv_id="2401.08887",
                member="PDF:2401.08887.pdf",
                page=3,
                crop_frac=(0.088, 0.084, 0.914, 0.386),
                dpi=260,
                zh_label="(b) NOTSOFAR 真实会议数据集训练/开发/盲测集时长、房间与说话人划分（原论文 Table 1）",
                en_label="(b) NOTSOFAR Meeting Dataset Train/Dev/Eval Duration, Rooms & Speakers Split (Table 1)",
            ),
        ),
        preferred_width=1480,
    ),
    PaperFigureSpec(
        filename="fig304_paper_pyannote_sortformer.png",
        primary_arxiv_id="1911.01255",
        companion_arxiv_ids=("2409.06656",),
        chapters="Ch15",
        paper_short="pyannote.audio & Sortformer",
        authors_short="Bredin et al. (2020) & Park et al. (2024)",
        year="2020/2024",
        zh_title="说话人日志演进：pyannote.audio 模块化流水线与 Sortformer",
        zh_subtitle="经典 VAD/重叠加聚类流水线（arXiv:1911.01255）对比到达时间排序混合损失端到端模型（arXiv:2409.06656）",
        en_title="Diarization Evolution: pyannote.audio Pipeline vs. Sortformer",
        en_subtitle="Modular VAD/OSD + clustering pipeline (arXiv:1911.01255) vs. arrival-time Sort-Loss architecture (arXiv:2409.06656)",
        zh_attribution="原图来源：Bredin et al. (2020), arXiv:1911.01255 Fig. 1 (pipeline.pdf) & Park et al. (2024), arXiv:2409.06656 Fig. 2 (sortformer.png) · 许可：CC BY 4.0",
        en_attribution="Source: Bredin et al. (2020), arXiv:1911.01255 Fig. 1 (pipeline.pdf) & Park et al. (2024), arXiv:2409.06656 Fig. 2 (sortformer.png) | License: CC BY 4.0",
        layout="vstack",
        parts=(
            SourcePart(
                arxiv_id="1911.01255",
                member="pipeline.pdf",
                dpi=300,
                zh_label="(a) pyannote.audio：可联合优化的模块化说话人日志流水线（arXiv:1911.01255，Fig. 1）",
                en_label="(a) pyannote.audio: Jointly Optimizable Modular Speaker Diarization Pipeline (arXiv:1911.01255, Fig. 1)",
                max_width_frac=0.96,
            ),
            SourcePart(
                arxiv_id="2409.06656",
                member="figures/sortformer.png",
                zh_label="(b) Sortformer：基于到达时间排序与混合损失的端到端多说话人架构（arXiv:2409.06656，Fig. 2）",
                en_label="(b) Sortformer: End-to-End Arrival-Time Sorted Architecture with Hybrid Loss (arXiv:2409.06656, Fig. 2)",
                max_width_frac=0.58,
            ),
        ),
        preferred_width=1420,
    ),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _load_font(lang: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if lang == "zh":
        candidates = (
            [("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
             ("/System/Library/Fonts/STHeiti Medium.ttc", 1),
             ("/System/Library/Fonts/PingFang.ttc", 2)]
            if bold
            else [("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
                  ("/System/Library/Fonts/STHeiti Light.ttc", 1),
                  ("/System/Library/Fonts/PingFang.ttc", 0)]
        )
    else:
        candidates = (
            [("/System/Library/Fonts/HelveticaNeue.ttc", 1),
             ("/System/Library/Fonts/Helvetica.ttc", 1),
             ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0)]
            if bold
            else [("/System/Library/Fonts/HelveticaNeue.ttc", 0),
                  ("/System/Library/Fonts/Helvetica.ttc", 0),
                  ("/System/Library/Fonts/Supplemental/Arial.ttf", 0)]
        )
    for path_str, idx in candidates:
        if Path(path_str).is_file():
            try:
                return ImageFont.truetype(path_str, size=size, index=idx)
            except OSError:
                continue
    return ImageFont.load_default()


def _download_url(url: str, dest: Path, timeout: int = 60) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    os.replace(tmp, dest)
    time.sleep(0.4)
    return dest


def verify_arxiv_ccby(arxiv_id: str) -> dict[str, str]:
    """Fetch arXiv abs page into external cache and assert CC BY 4.0 license."""
    abs_url = f"https://arxiv.org/abs/{arxiv_id}"
    abs_path = _download_url(abs_url, CACHE_ROOT / f"{arxiv_id}.abs.html", timeout=30)
    html = abs_path.read_text(encoding="utf-8", errors="replace")
    lic_match = re.search(
        r'href="(https?://creativecommons\.org/licenses/by/4\.0/?)"',
        html,
        re.IGNORECASE,
    )
    if not lic_match:
        raise RuntimeError(
            f"arXiv:{arxiv_id} does NOT advertise CC BY 4.0 on {abs_url}!"
        )
    title_m = re.search(
        r'<h1 class="title[^"]*"><span class="descriptor">Title:</span>(.*?)</h1>',
        html,
        re.S,
    )
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else arxiv_id
    authors_m = re.search(
        r'<div class="authors"><span class="descriptor">Authors:</span>(.*?)</div>',
        html,
        re.S,
    )
    authors = (
        re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", authors_m.group(1))).strip()
        if authors_m
        else ""
    )
    return {
        "arxiv_id": arxiv_id,
        "abs_url": abs_url,
        "license_verified_url": lic_match.group(1),
        "paper_title": title,
        "authors": authors,
    }


def ensure_eprint_extracted(arxiv_id: str) -> tuple[str, Path]:
    """Download and safely extract https://arxiv.org/e-print/<id> in external cache."""
    eprint_url = f"https://arxiv.org/e-print/{arxiv_id}"
    eprint_path = _download_url(eprint_url, CACHE_ROOT / f"{arxiv_id}.eprint", timeout=90)
    out_dir = EXTRACTED_ROOT / arxiv_id
    if out_dir.is_dir() and any(out_dir.iterdir()):
        return eprint_url, out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    magic = eprint_path.read_bytes()[:8]
    if magic.startswith(b"%PDF"):
        (out_dir / f"{arxiv_id}.pdf").write_bytes(eprint_path.read_bytes())
    elif tarfile.is_tarfile(eprint_path):
        with tarfile.open(eprint_path, "r:*") as tf:
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                rel = Path(member.name)
                if rel.is_absolute() or ".." in rel.parts:
                    continue
                dest = out_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                extracted = tf.extractfile(member)
                if extracted is not None:
                    dest.write_bytes(extracted.read())
    elif zipfile.is_zipfile(eprint_path):
        with zipfile.ZipFile(eprint_path) as zf:
            for name in zf.namelist():
                rel = Path(name)
                if name.endswith("/") or rel.is_absolute() or ".." in rel.parts:
                    continue
                dest = out_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(name))
    elif magic[:2] == b"\x1f\x8b":
        (out_dir / f"{arxiv_id}.tex").write_bytes(gzip.decompress(eprint_path.read_bytes()))
    else:
        raise RuntimeError(f"Unsupported e-print archive format for arXiv:{arxiv_id}")
    return eprint_url, out_dir


def ensure_arxiv_pdf(arxiv_id: str) -> Path:
    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    return _download_url(pdf_url, CACHE_ROOT / f"{arxiv_id}.pdf", timeout=90)


def ensure_pdf_renderer() -> Path:
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    if RENDER_BIN.is_file() and os.access(RENDER_BIN, os.X_OK):
        return RENDER_BIN
    RENDER_SWIFT.write_text(SWIFT_PDF_RENDERER_SOURCE, encoding="utf-8")
    subprocess.run(
        ["swiftc", "-O", str(RENDER_SWIFT), "-o", str(RENDER_BIN)],
        check=True,
    )
    return RENDER_BIN


def flatten_to_white_rgb(img: Image.Image) -> Image.Image:
    """Composite any transparent PNG/RGBA image onto pure white to prevent black backgrounds."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(white, rgba).convert("RGB")
    return img.convert("RGB")


def trim_white_margins(img: Image.Image, pad: int = 8, thresh: int = 250) -> Image.Image:
    """Trim redundant pure-white outer borders while keeping a clean padding halo."""
    rgb = flatten_to_white_rgb(img)
    gray = rgb.convert("L")
    inv = ImageOps.invert(gray)
    # Pixels darker than thresh become > (255 - thresh)
    mask = inv.point(lambda p: 255 if p > (255 - thresh) else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return rgb
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(rgb.width, bbox[2] + pad)
    y1 = min(rgb.height, bbox[3] + pad)
    return rgb.crop((x0, y0, x1, y1))


def load_source_part(part: SourcePart) -> tuple[Image.Image, str]:
    """Load one official figure part as clean white-backed RGB image and return (img, sha256)."""
    if part.member.startswith("PDF:"):
        pdf_path = ensure_arxiv_pdf(part.arxiv_id)
        src_sha = sha256_file(pdf_path)
        renderer = ensure_pdf_renderer()
        crop_tag = (
            "full"
            if part.crop_frac is None
            else "_".join(f"{v:.4f}" for v in part.crop_frac)
        )
        out_png = CACHE_ROOT / "rasters" / f"{part.arxiv_id}_p{part.page}_{part.dpi}_{crop_tag}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(renderer), str(pdf_path), str(part.page), str(part.dpi), str(out_png)]
        if part.crop_frac is not None:
            cmd.extend(f"{v:.6f}" for v in part.crop_frac)
        subprocess.run(cmd, check=True)
        with Image.open(out_png) as im:
            rgb = trim_white_margins(im, pad=10)
        return rgb, src_sha

    _, ext_dir = ensure_eprint_extracted(part.arxiv_id)
    src_path = ext_dir / part.member
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing extracted member {part.member!r} in {ext_dir}")
    src_sha = sha256_file(src_path)

    if src_path.suffix.lower() == ".pdf":
        renderer = ensure_pdf_renderer()
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", part.member)
        crop_tag = (
            "full"
            if part.crop_frac is None
            else "_".join(f"{v:.4f}" for v in part.crop_frac)
        )
        out_png = CACHE_ROOT / "rasters" / f"{part.arxiv_id}_{safe_name}_p{part.page}_{part.dpi}_{crop_tag}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(renderer), str(src_path), str(part.page), str(part.dpi), str(out_png)]
        if part.crop_frac is not None:
            cmd.extend(f"{v:.6f}" for v in part.crop_frac)
        subprocess.run(cmd, check=True)
        with Image.open(out_png) as im:
            rgb = trim_white_margins(im, pad=10)
        return rgb, src_sha

    with Image.open(src_path) as im:
        rgb = trim_white_margins(im, pad=8)
    return rgb, src_sha


def resize_to_width(img: Image.Image, target_w: int) -> Image.Image:
    if img.width == target_w:
        return img
    scale = target_w / float(img.width)
    target_h = max(1, int(round(img.height * scale)))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def resize_to_height(img: Image.Image, target_h: int) -> Image.Image:
    if img.height == target_h:
        return img
    scale = target_h / float(img.height)
    target_w = max(1, int(round(img.width * scale)))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def _measure_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1])


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    lang: str,
) -> list[str]:
    if _measure_text(draw, text, font)[0] <= max_width:
        return [text]
    if lang == "en":
        words = text.split(" ")
        lines: list[str] = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip() if cur else w
            if _measure_text(draw, cand, font)[0] <= max_width:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines
    # Chinese/mixed character wrap
    lines = []
    cur = ""
    for ch in text:
        cand = cur + ch
        if _measure_text(draw, cand, font)[0] <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def _draw_panel_caption_bar(
    canvas: Image.Image,
    x: int,
    y: int,
    w: int,
    label: str,
    lang: str,
) -> int:
    """Draw a clean tinted sub-panel header bar and return its height."""
    if not label:
        return 0
    draw = ImageDraw.Draw(canvas)
    font = _load_font(lang, size=20 if lang == "zh" else 19, bold=True)
    bar_h = 38
    draw.rounded_rectangle(
        [x, y, x + w, y + bar_h],
        radius=6,
        fill=hex_to_rgb(TINT_BLUE),
        outline=hex_to_rgb(BORDER),
        width=1,
    )
    # Left accent pill
    draw.rectangle([x + 1, y + 6, x + 6, y + bar_h - 6], fill=hex_to_rgb(BLUE))
    _, th = _measure_text(draw, label, font)
    draw.text(
        (x + 18, y + (bar_h - th) // 2 - 2),
        label,
        font=font,
        fill=hex_to_rgb(INK),
    )
    return bar_h


def _compose_body(
    spec: PaperFigureSpec,
    part_images: list[Image.Image],
    inner_w: int,
    lang: str,
) -> Image.Image:
    """Compose the inner white-framed figure body (single or multi-panel)."""
    white = hex_to_rgb(AXES_BG)
    border_rgb = hex_to_rgb(BORDER)
    pad = 16
    content_w = inner_w - 2 * pad

    if spec.layout == "single":
        im = resize_to_width(part_images[0], content_w)
        body = Image.new("RGB", (inner_w, im.height + 2 * pad), white)
        body.paste(im, (pad, pad))
        return body

    if spec.layout == "vstack":
        gap = 20
        rendered_blocks: list[tuple[str, Image.Image]] = []
        for part, raw in zip(spec.parts, part_images):
            lbl = part.zh_label if lang == "zh" else part.en_label
            target_w = int(round(content_w * part.max_width_frac))
            im = resize_to_width(raw, target_w)
            rendered_blocks.append((lbl, im))
        bar_h = 38
        total_h = pad
        for idx, (lbl, im) in enumerate(rendered_blocks):
            if idx > 0:
                total_h += gap
            if lbl:
                total_h += bar_h + 10
            total_h += im.height
        total_h += pad
        body = Image.new("RGB", (inner_w, total_h), white)
        draw = ImageDraw.Draw(body)
        y = pad
        for idx, (lbl, im) in enumerate(rendered_blocks):
            if idx > 0:
                # subtle divider line
                draw.line(
                    [(pad, y - gap // 2), (inner_w - pad, y - gap // 2)],
                    fill=border_rgb,
                    width=1,
                )
            if lbl:
                y += _draw_panel_caption_bar(body, pad, y, content_w, lbl, lang) + 10
            x_off = pad + (content_w - im.width) // 2
            body.paste(im, (x_off, y))
            y += im.height + gap
        return body

    if spec.layout == "locata_3panel":
        # Top full-width: robot head (4 views); Bottom row: DICIT (left ~64%) + Hearing aids (right ~34%)
        gap = 18
        col_gap = 18
        top_im = resize_to_width(part_images[0], content_w)
        left_w = int(round((content_w - col_gap) * 0.66))
        right_w = content_w - col_gap - left_w
        b_left_raw = part_images[1]
        b_right_raw = part_images[2]
        # Match bottom panels to a balanced shared height while respecting column widths
        h_left_at_w = int(round(b_left_raw.height * (left_w / b_left_raw.width)))
        h_right_at_w = int(round(b_right_raw.height * (right_w / b_right_raw.width)))
        shared_bot_h = max(h_left_at_w, min(h_right_at_w, int(h_left_at_w * 1.18)))
        b_left = resize_to_width(b_left_raw, left_w)
        if b_left.height > shared_bot_h:
            b_left = resize_to_height(b_left_raw, shared_bot_h)
        b_right = resize_to_height(b_right_raw, shared_bot_h)
        if b_right.width > right_w:
            b_right = resize_to_width(b_right_raw, right_w)
        bot_row_h = max(b_left.height, b_right.height)

        lbl0 = spec.parts[0].zh_label if lang == "zh" else spec.parts[0].en_label
        lbl1 = spec.parts[1].zh_label if lang == "zh" else spec.parts[1].en_label
        lbl2 = spec.parts[2].zh_label if lang == "zh" else spec.parts[2].en_label

        bar_h = 38
        total_h = pad + bar_h + 10 + top_im.height + gap + bar_h + 10 + bot_row_h + pad
        body = Image.new("RGB", (inner_w, total_h), white)
        draw = ImageDraw.Draw(body)
        y = pad
        y += _draw_panel_caption_bar(body, pad, y, content_w, lbl0, lang) + 10
        body.paste(top_im, (pad, y))
        y += top_im.height + gap
        draw.line([(pad, y - gap // 2), (inner_w - pad, y - gap // 2)], fill=border_rgb, width=1)
        _draw_panel_caption_bar(body, pad, y, left_w, lbl1, lang)
        _draw_panel_caption_bar(body, pad + left_w + col_gap, y, right_w, lbl2, lang)
        y += bar_h + 10
        body.paste(b_left, (pad + (left_w - b_left.width) // 2, y + (bot_row_h - b_left.height) // 2))
        body.paste(
            b_right,
            (pad + left_w + col_gap + (right_w - b_right.width) // 2, y + (bot_row_h - b_right.height) // 2),
        )
        return body

    if spec.layout == "aec_1top_2bot":
        gap = 18
        col_gap = 18
        top_im = resize_to_width(part_images[0], int(round(content_w * 0.96)))
        col_w = (content_w - col_gap) // 2
        b_left = resize_to_width(part_images[1], col_w)
        b_right = resize_to_width(part_images[2], col_w)
        # Align heights cleanly
        target_bot_h = min(b_left.height, b_right.height)
        if b_left.height > target_bot_h:
            b_left = resize_to_height(part_images[1], target_bot_h)
        if b_right.height > target_bot_h:
            b_right = resize_to_height(part_images[2], target_bot_h)
        bot_row_h = max(b_left.height, b_right.height)

        lbl0 = spec.parts[0].zh_label if lang == "zh" else spec.parts[0].en_label
        lbl1 = spec.parts[1].zh_label if lang == "zh" else spec.parts[1].en_label
        lbl2 = spec.parts[2].zh_label if lang == "zh" else spec.parts[2].en_label

        bar_h = 38
        total_h = pad + bar_h + 10 + top_im.height + gap + bar_h + 10 + bot_row_h + pad
        body = Image.new("RGB", (inner_w, total_h), white)
        draw = ImageDraw.Draw(body)
        y = pad
        y += _draw_panel_caption_bar(body, pad, y, content_w, lbl0, lang) + 10
        body.paste(top_im, (pad + (content_w - top_im.width) // 2, y))
        y += top_im.height + gap
        draw.line([(pad, y - gap // 2), (inner_w - pad, y - gap // 2)], fill=border_rgb, width=1)
        _draw_panel_caption_bar(body, pad, y, col_w, lbl1, lang)
        _draw_panel_caption_bar(body, pad + col_w + col_gap, y, col_w, lbl2, lang)
        y += bar_h + 10
        body.paste(b_left, (pad + (col_w - b_left.width) // 2, y + (bot_row_h - b_left.height) // 2))
        body.paste(
            b_right,
            (pad + col_w + col_gap + (col_w - b_right.width) // 2, y + (bot_row_h - b_right.height) // 2),
        )
        return body

    raise ValueError(f"Unsupported layout: {spec.layout!r}")


def render_framed_figure(
    spec: PaperFigureSpec,
    part_images: list[Image.Image],
    canvas_w: int,
    lang: str,
) -> Image.Image:
    """Wrap official figure image(s) in the book's warm-paper (#FAF9F6) publication frame."""
    paper_rgb = hex_to_rgb(PAPER_BG)
    border_rgb = hex_to_rgb(BORDER)
    ink_rgb = hex_to_rgb(INK)
    muted_rgb = hex_to_rgb(MUTED)
    blue_rgb = hex_to_rgb(BLUE)
    footer_bg_rgb = hex_to_rgb(TINT_NEUTRAL)

    outer_pad_x = 28
    outer_pad_top = 24
    outer_pad_bot = 20
    inner_w = canvas_w - 2 * outer_pad_x

    title = spec.zh_title if lang == "zh" else spec.en_title
    subtitle = spec.zh_subtitle if lang == "zh" else spec.en_subtitle
    attribution = spec.zh_attribution if lang == "zh" else spec.en_attribution

    title_font = _load_font(lang, size=27 if lang == "zh" else 26, bold=True)
    sub_font = _load_font(lang, size=18 if lang == "zh" else 17, bold=False)
    attr_font = _load_font(lang, size=16 if lang == "zh" else 15, bold=False)
    badge_font = _load_font("en", size=14, bold=True)

    probe = ImageDraw.Draw(Image.new("RGB", (canvas_w, 200), paper_rgb))
    badge_text = "CC BY 4.0  |  OFFICIAL PAPER FIGURE"
    bw, bh = _measure_text(probe, badge_text, badge_font)
    badge_w = bw + 20
    badge_h = bh + 10

    title_max_w = inner_w - badge_w - 28
    title_lines = _wrap_text(probe, title, title_font, title_max_w, lang)
    sub_lines = _wrap_text(probe, subtitle, sub_font, inner_w - 20, lang)
    attr_lines = _wrap_text(probe, attribution, attr_font, inner_w - 28, lang)

    title_line_h = 36
    sub_line_h = 25
    attr_line_h = 23

    header_h = len(title_lines) * title_line_h + 6 + len(sub_lines) * sub_line_h + 14
    body_img = _compose_body(spec, part_images, inner_w=inner_w, lang=lang)
    footer_h = len(attr_lines) * attr_line_h + 18

    total_h = outer_pad_top + header_h + body_img.height + 14 + footer_h + outer_pad_bot
    canvas = Image.new("RGB", (canvas_w, total_h), paper_rgb)
    draw = ImageDraw.Draw(canvas)

    # Subtle outer warm-paper frame border + top academic-blue hairline
    draw.rectangle([0, 0, canvas_w - 1, total_h - 1], outline=border_rgb, width=1)
    draw.rectangle([0, 0, canvas_w - 1, 4], fill=blue_rgb)

    # Top-right CC BY 4.0 verification pill badge
    bx1 = canvas_w - outer_pad_x
    bx0 = bx1 - badge_w
    by0 = outer_pad_top + 2
    by1 = by0 + badge_h
    draw.rounded_rectangle(
        [bx0, by0, bx1, by1],
        radius=5,
        fill=hex_to_rgb(TINT_BLUE),
        outline=blue_rgb,
        width=1,
    )
    draw.text((bx0 + 10, by0 + 4), badge_text, font=badge_font, fill=blue_rgb)

    # Title & subtitle (left-aligned with blue vertical accent rule)
    y = outer_pad_top
    accent_top = y + 3
    for line in title_lines:
        draw.text((outer_pad_x + 14, y), line, font=title_font, fill=ink_rgb)
        y += title_line_h
    y += 4
    for line in sub_lines:
        draw.text((outer_pad_x + 14, y), line, font=sub_font, fill=muted_rgb)
        y += sub_line_h
    accent_bot = y - 4
    draw.rectangle([outer_pad_x, accent_top, outer_pad_x + 5, accent_bot], fill=blue_rgb)

    # Paste white-framed official figure body
    body_y = outer_pad_top + header_h
    canvas.paste(body_img, (outer_pad_x, body_y))
    draw.rectangle(
        [outer_pad_x, body_y, outer_pad_x + inner_w - 1, body_y + body_img.height - 1],
        outline=border_rgb,
        width=2,
    )

    # Footer CC BY 4.0 attribution bar
    foot_y = body_y + body_img.height + 14
    draw.rounded_rectangle(
        [outer_pad_x, foot_y, outer_pad_x + inner_w - 1, foot_y + footer_h],
        radius=5,
        fill=footer_bg_rgb,
        outline=border_rgb,
        width=1,
    )
    ay = foot_y + 9
    for line in attr_lines:
        draw.text((outer_pad_x + 14, ay), line, font=attr_font, fill=muted_rgb)
        ay += attr_line_h

    return canvas


def build_pnginfo(metadata: dict[str, str]) -> PngImagePlugin.PngInfo:
    info = PngImagePlugin.PngInfo()
    for k, v in metadata.items():
        try:
            k.encode("latin-1")
            v.encode("latin-1")
            info.add_text(k, v)
        except UnicodeEncodeError:
            info.add_itxt(k, v)
    return info


def quantize_and_encode_png(
    img: Image.Image,
    metadata: dict[str, str],
    colors: int = 256,
) -> bytes:
    paletted = img.convert("RGB").quantize(
        colors=colors,
        method=Image.Quantize.FASTOCTREE,
        dither=Image.Dither.NONE,
    )
    buf = io.BytesIO()
    paletted.save(
        buf,
        format="PNG",
        pnginfo=build_pnginfo(metadata),
        dpi=(OUTPUT_DPI, OUTPUT_DPI),
        optimize=True,
        compress_level=9,
    )
    return buf.getvalue()


def atomic_write_bytes(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=str(dest.parent))
    os.close(fd)
    try:
        Path(tmp_name).write_bytes(data)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, dest)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def build_generator_inputs() -> dict[str, str]:
    """Return canonical upstream input file SHA-256 map (compatible with quality_check_en.py)."""
    return {
        SCRIPT_REL: sha256_file(ROOT / SCRIPT_REL),
        PLOT_STYLE_REL: sha256_file(ROOT / PLOT_STYLE_REL),
    }


def build_all() -> int:
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    EXTRACTED_ROOT.mkdir(parents=True, exist_ok=True)

    # 1. Verify CC BY 4.0 license on all unique arXiv IDs
    all_arxiv_ids: list[str] = []
    for spec in SPECS:
        for aid in (spec.primary_arxiv_id, *spec.companion_arxiv_ids):
            if aid not in all_arxiv_ids:
                all_arxiv_ids.append(aid)

    print(f"[1/3] Verifying CC BY 4.0 licenses on {len(all_arxiv_ids)} arXiv papers...")
    verified_papers: dict[str, dict[str, str]] = {}
    for aid in all_arxiv_ids:
        info = verify_arxiv_ccby(aid)
        verified_papers[aid] = info
        print(f"  OK arXiv:{aid} -> {info['license_verified_url']}")

    # 2. Build all 12 bilingual pairs (24 PNGs)
    print(f"[2/3] Extracting & framing {len(SPECS)} official figure pairs (24 PNGs)...")
    script_digest = sha256_file(ROOT / SCRIPT_REL)
    gen_inputs_json = json.dumps(build_generator_inputs(), sort_keys=True)

    lock_entries: list[dict[str, Any]] = []

    for spec in SPECS:
        part_images: list[Image.Image] = []
        member_list: list[str] = []
        part_shas: list[str] = []
        for part in spec.parts:
            im, src_sha = load_source_part(part)
            part_images.append(im)
            member_list.append(f"{part.arxiv_id}:{part.member}" if spec.companion_arxiv_ids else part.member)
            part_shas.append(src_sha)

        extracted_member_str = "; ".join(member_list)
        source_sha = (
            part_shas[0]
            if len(part_shas) == 1
            else sha256_bytes("|".join(part_shas).encode("utf-8"))
        )
        upstream_arxiv = (
            ",".join((spec.primary_arxiv_id, *spec.companion_arxiv_ids))
            if spec.companion_arxiv_ids
            else spec.primary_arxiv_id
        )

        # Select unified width so ZH and EN share identical dimensions and both stay <= 250 KiB
        width_order = [spec.preferred_width] + [
            w for w in TARGET_WIDTH_CANDIDATES if w != spec.preferred_width and w <= spec.preferred_width
        ]
        chosen_zh: bytes | None = None
        chosen_en: bytes | None = None
        chosen_size: tuple[int, int] | None = None
        chosen_colors: int = 256

        for cand_w in width_order:
            zh_canvas = render_framed_figure(spec, part_images, canvas_w=cand_w, lang="zh")
            en_canvas = render_framed_figure(spec, part_images, canvas_w=cand_w, lang="en")
            # Ensure identical dimensions between ZH and EN if wrapping caused a few px difference
            if zh_canvas.height != en_canvas.height:
                max_h = max(zh_canvas.height, en_canvas.height)
                paper_rgb = hex_to_rgb(PAPER_BG)
                border_rgb = hex_to_rgb(BORDER)
                for pair_name, c_img in (("zh", zh_canvas), ("en", en_canvas)):
                    if c_img.height < max_h:
                        padded = Image.new("RGB", (cand_w, max_h), paper_rgb)
                        padded.paste(c_img, (0, 0))
                        ImageDraw.Draw(padded).rectangle(
                            [0, 0, cand_w - 1, max_h - 1], outline=border_rgb, width=1
                        )
                        if pair_name == "zh":
                            zh_canvas = padded
                        else:
                            en_canvas = padded

            base_meta = {
                "SourceScript": SCRIPT_REL,
                "FigureFilename": spec.filename,
                "SourceScriptDigest": script_digest,
                "GeneratorInputs": gen_inputs_json,
                "License": "CC BY 4.0",
                "UpstreamArxiv": upstream_arxiv,
                "LockFile": LOCK_REL,
                "SourceMember": extracted_member_str,
                "SourceSHA256": source_sha,
            }
            for ncols in COLOR_CANDIDATES:
                zh_bytes = quantize_and_encode_png(
                    zh_canvas, {**base_meta, "Language": "zh"}, colors=ncols
                )
                en_bytes = quantize_and_encode_png(
                    en_canvas, {**base_meta, "Language": "en"}, colors=ncols
                )
                if len(zh_bytes) <= MAX_PNG_BYTES and len(en_bytes) <= MAX_PNG_BYTES:
                    chosen_zh = zh_bytes
                    chosen_en = en_bytes
                    chosen_size = zh_canvas.size
                    chosen_colors = ncols
                    break
            if chosen_zh is not None:
                break

        if chosen_zh is None or chosen_en is None or chosen_size is None:
            raise RuntimeError(
                f"Unable to fit {spec.filename} under {MAX_PNG_BYTES // 1024} KiB "
                f"across widths {width_order} and palettes {COLOR_CANDIDATES}"
            )

        zh_path = FIGURES_ZH_DIR / spec.filename
        en_path = FIGURES_EN_DIR / spec.filename
        atomic_write_bytes(zh_path, chosen_zh)
        atomic_write_bytes(en_path, chosen_en)

        pinfo = verified_papers[spec.primary_arxiv_id]
        eprint_url = f"https://arxiv.org/e-print/{spec.primary_arxiv_id}"
        entry: dict[str, Any] = {
            "figure_filename": spec.filename,
            "arxiv_id": upstream_arxiv,
            "primary_arxiv_id": spec.primary_arxiv_id,
            "companion_arxiv_ids": list(spec.companion_arxiv_ids),
            "chapters": spec.chapters,
            "paper_short": spec.paper_short,
            "paper_title": pinfo["paper_title"],
            "authors": spec.authors_short,
            "year": spec.year,
            "license": "CC BY 4.0",
            "license_verified_url": pinfo["license_verified_url"],
            "companion_license_verified_urls": {
                cid: verified_papers[cid]["license_verified_url"]
                for cid in spec.companion_arxiv_ids
            },
            "eprint_url": eprint_url,
            "extracted_member": extracted_member_str,
            "source_sha256": source_sha,
            "part_source_sha256": {
                m: s for m, s in zip(member_list, part_shas)
            },
            "zh_png_sha256": sha256_bytes(chosen_zh),
            "en_png_sha256": sha256_bytes(chosen_en),
            "width": chosen_size[0],
            "height": chosen_size[1],
            "zh_bytes": len(chosen_zh),
            "en_bytes": len(chosen_en),
            "bytes": max(len(chosen_zh), len(chosen_en)),
            "palette_colors": chosen_colors,
            "zh_title": spec.zh_title,
            "en_title": spec.en_title,
            "zh_attribution": spec.zh_attribution,
            "en_attribution": spec.en_attribution,
        }
        lock_entries.append(entry)
        print(
            f"  OK {spec.filename}: {chosen_size[0]}x{chosen_size[1]}, "
            f"ZH={len(chosen_zh)/1024:.1f} KiB, EN={len(chosen_en)/1024:.1f} KiB "
            f"(colors={chosen_colors}, src={extracted_member_str})"
        )

    # 3. Write PAPER_FIGURES.lock.json atomically
    lock_payload = {
        "schema_version": "1.0",
        "license_policy": "CC BY 4.0 verified from https://arxiv.org/abs/<id>",
        "source_script": SCRIPT_REL,
        "source_script_sha256": script_digest,
        "plot_style_sha256": sha256_file(ROOT / PLOT_STYLE_REL),
        "cache_dir_external": str(CACHE_ROOT),
        "figure_count": len(lock_entries),
        "figures": lock_entries,
    }
    lock_bytes = (json.dumps(lock_payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    atomic_write_bytes(LOCK_PATH, lock_bytes)
    print(f"[3/3] Wrote {LOCK_REL} ({len(lock_entries)} figures locked).")
    return 0


def check_offline() -> int:
    """Offline read-only verification of PAPER_FIGURES.lock.json and all 24 PNGs."""
    errors: list[str] = []

    if not LOCK_PATH.is_file():
        print(f"FAIL: Missing lock file {LOCK_PATH}", file=sys.stderr)
        return 1

    try:
        lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"FAIL: Invalid JSON in {LOCK_REL}: {exc}", file=sys.stderr)
        return 1

    expected_script_sha = sha256_file(ROOT / SCRIPT_REL)
    expected_gen_inputs = build_generator_inputs()

    if lock.get("source_script") != SCRIPT_REL:
        errors.append(f"lock.source_script mismatch: {lock.get('source_script')!r}")
    if lock.get("source_script_sha256") != expected_script_sha:
        errors.append("lock.source_script_sha256 stale vs current script")
    if lock.get("plot_style_sha256") != expected_gen_inputs[PLOT_STYLE_REL]:
        errors.append("lock.plot_style_sha256 stale vs current plot_style.py")

    entries = lock.get("figures", [])
    spec_by_name = {s.filename: s for s in SPECS}
    if len(entries) != len(SPECS):
        errors.append(f"lock figure count {len(entries)} != expected {len(SPECS)}")

    seen_names: set[str] = set()
    for entry in entries:
        fname = entry.get("figure_filename", "")
        seen_names.add(fname)
        spec = spec_by_name.get(fname)
        if spec is None:
            errors.append(f"Unexpected lock entry: {fname!r}")
            continue

        # License check
        if entry.get("license") != "CC BY 4.0":
            errors.append(f"{fname}: license is not 'CC BY 4.0'")
        lic_url = str(entry.get("license_verified_url", ""))
        if "creativecommons.org/licenses/by/4.0" not in lic_url.lower():
            errors.append(f"{fname}: invalid license_verified_url={lic_url!r}")
        for cid, curl in (entry.get("companion_license_verified_urls") or {}).items():
            if "creativecommons.org/licenses/by/4.0" not in str(curl).lower():
                errors.append(f"{fname}: companion {cid} license_verified_url invalid: {curl!r}")

        # English text zero-CJK check on declarative spec & lock fields
        en_texts = [
            spec.en_title,
            spec.en_subtitle,
            spec.en_attribution,
            entry.get("en_title", ""),
            entry.get("en_attribution", ""),
            *(p.en_label for p in spec.parts),
        ]
        for txt in en_texts:
            if CJK_OR_FULLWIDTH_RE.search(str(txt)):
                errors.append(f"{fname}: CJK/fullwidth found in English label/title: {txt!r}")

        # Inspect both ZH and EN PNG files
        zh_gen_raw: str | None = None
        for lang, directory, sha_key, bytes_key in (
            ("zh", FIGURES_ZH_DIR, "zh_png_sha256", "zh_bytes"),
            ("en", FIGURES_EN_DIR, "en_png_sha256", "en_bytes"),
        ):
            png_path = directory / fname
            rel_png = f"{directory.name}/{fname}"
            if not png_path.is_file():
                errors.append(f"Missing PNG: {rel_png}")
                continue
            raw_bytes = png_path.read_bytes()
            if len(raw_bytes) > MAX_PNG_BYTES:
                errors.append(
                    f"{rel_png}: size {len(raw_bytes)} B exceeds {MAX_PNG_BYTES} B (250 KiB)"
                )
            if len(raw_bytes) != entry.get(bytes_key):
                errors.append(
                    f"{rel_png}: size {len(raw_bytes)} != lock {bytes_key}={entry.get(bytes_key)}"
                )
            actual_sha = sha256_bytes(raw_bytes)
            if actual_sha != entry.get(sha_key):
                errors.append(f"{rel_png}: sha256 mismatch vs lock {sha_key}")

            try:
                with Image.open(png_path) as im:
                    if im.format != "PNG":
                        errors.append(f"{rel_png}: format {im.format!r} != 'PNG'")
                    im.load()
                    w, h = im.size
                    mode = im.mode
                    meta = dict(im.info)
            except Exception as exc:
                errors.append(f"{rel_png}: failed to decode PNG: {exc}")
                continue

            if mode != "P":
                errors.append(f"{rel_png}: mode {mode!r} != 'P' (256-color indexed PNG)")
            if w < MIN_WIDTH_PX or h < MIN_HEIGHT_PX:
                errors.append(f"{rel_png}: dimensions {w}x{h} below {MIN_WIDTH_PX}x{MIN_HEIGHT_PX}")
            if w != entry.get("width") or h != entry.get("height"):
                errors.append(
                    f"{rel_png}: dimensions {w}x{h} != lock {entry.get('width')}x{entry.get('height')}"
                )

            # Metadata checks
            if meta.get("SourceScript") != SCRIPT_REL:
                errors.append(f"{rel_png}: SourceScript={meta.get('SourceScript')!r}")
            if meta.get("FigureFilename") != fname:
                errors.append(f"{rel_png}: FigureFilename={meta.get('FigureFilename')!r}")
            if meta.get("SourceScriptDigest") != expected_script_sha:
                errors.append(f"{rel_png}: SourceScriptDigest stale")
            if meta.get("License") != "CC BY 4.0":
                errors.append(f"{rel_png}: License={meta.get('License')!r}")
            if meta.get("UpstreamArxiv") != entry.get("arxiv_id"):
                errors.append(f"{rel_png}: UpstreamArxiv mismatch")
            if meta.get("SourceSHA256") != entry.get("source_sha256"):
                errors.append(f"{rel_png}: SourceSHA256 mismatch")
            if meta.get("Language") != lang:
                errors.append(f"{rel_png}: Language={meta.get('Language')!r} != {lang!r}")

            gen_raw = meta.get("GeneratorInputs", "")
            try:
                gen_parsed = json.loads(gen_raw)
            except Exception:
                gen_parsed = None
            if gen_parsed != expected_gen_inputs:
                errors.append(f"{rel_png}: GeneratorInputs stale or invalid")
            if lang == "zh":
                zh_gen_raw = gen_raw
            elif zh_gen_raw is not None and gen_raw != zh_gen_raw:
                errors.append(f"{rel_png}: GeneratorInputs differs from Chinese PNG")

            if lang == "en":
                for mk, mv in meta.items():
                    if isinstance(mv, str) and CJK_OR_FULLWIDTH_RE.search(mv):
                        errors.append(f"{rel_png}: CJK found in English metadata {mk}={mv!r}")

    missing_specs = set(spec_by_name) - seen_names
    if missing_specs:
        errors.append(f"Missing lock entries for: {sorted(missing_specs)}")

    if errors:
        print(f"FAIL: {len(errors)} issue(s) detected:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    total_kb_zh = sum(e["zh_bytes"] for e in entries) / 1024.0
    total_kb_en = sum(e["en_bytes"] for e in entries) / 1024.0
    max_kb = max(e["bytes"] for e in entries) / 1024.0
    print(
        f"PASS: All {len(entries)} CC BY 4.0 paper figure pairs (24 PNGs) verified offline.\n"
        f"  Lock: {LOCK_REL}\n"
        f"  Total size: ZH={total_kb_zh:.1f} KiB, EN={total_kb_en:.1f} KiB, "
        f"Max single PNG={max_kb:.1f} KiB (limit <= 250.0 KiB)\n"
        f"  All SHA-256, 256-color indexed mode, PngInfo provenance, CC BY 4.0 licenses, "
        f"and EN 0-CJK checks GREEN."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch and bilingually frame CC BY 4.0 official arXiv paper figures (fig293–fig304)."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run offline read-only verification against PAPER_FIGURES.lock.json and PNGs.",
    )
    args = parser.parse_args(argv)
    if args.check:
        return check_offline()
    return build_all()


if __name__ == "__main__":
    raise SystemExit(main())
