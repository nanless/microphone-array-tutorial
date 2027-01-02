#!/usr/bin/env python3
"""Build static site interactive data payloads (search, glossary, audio, i18n).

Pure Python standard-library pipeline emitting both JSON and CORS-free `.js`
bundles (compatible with `file://` as well as `http://`) for `site/assets/`
and `site_en/assets/`.

Usage:
    .venv/bin/python scripts/build_site_data.py              # write site/assets & site_en/assets
    .venv/bin/python scripts/build_site_data.py --dry-run    # compute & print counts only
    .venv/bin/python scripts/build_site_data.py --check      # verify existing assets match source
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


CHAPTERS_ZH: list[tuple[str, str]] = [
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

CHAPTERS_EN: list[tuple[str, str]] = [
    ("00a_quickstart.md", "Quick-Start · 15-Minute Hands-On Lab"),
    ("00_math-foundations.md", "Chapter 0 · Mathematical & Signal Analysis Foundations"),
    ("01_problem-definition.md", "Chapter 1 · Problem Formulation & Binaural Cues"),
    ("02_basics-signal-model.md", "Chapter 2 · Acoustic Propagation & Array Signal Model"),
    ("03_array-geometry.md", "Chapter 3 · Microphone Array Geometry"),
    ("04_doa-estimation.md", "Chapter 4 · Sound Source Localization (DOA)"),
    ("05_beamforming.md", "Chapter 5 · Beamforming"),
    ("06_aec.md", "Chapter 6 · Acoustic Echo Cancellation (AEC)"),
    ("07_wpe-dereverberation.md", "Chapter 7 · Dereverberation (WPE)"),
    ("08_speech-separation.md", "Chapter 8 · Multichannel Speech Separation"),
    ("09_source-tracking.md", "Chapter 9 · Sound Source Tracking"),
    ("10_engineering-practice.md", "Chapter 10 · Real-Time Systems, Evaluation & Deployment"),
    ("11_selection-guide.md", "Chapter 11 · System Synthesis & Selection Guide"),
    ("12_acoustic-imaging.md", "Chapter 12 · Acoustic Imaging & Noise Diagnostics"),
    ("13_distributed-enhancement.md", "Chapter 13 · Distributed Wireless Microphone Arrays"),
    ("14_spatial-wearable-arrays.md", "Chapter 14 · Spatial Sound Fields & Wearable Arrays"),
    ("15_target-extraction-diarization.md", "Chapter 15 · Conditioned Target Extraction & Diarization"),
    ("16_appendix-symbols-math.md", "Chapter 16 · Appendix A: Symbols, Glossary & Math Lookup"),
    ("17_appendix-guide.md", "Chapter 17 · Appendix B: Literature Map, Triage & Exercises"),
    ("18_appendix-advanced-math.md", "Chapter 18 · Appendix C: Advanced Math Toolbox"),
]

RESEARCH_ZH: list[tuple[str, str]] = [
    ("README.md", "源码研究导读"),
    ("01_spatial_and_tracking.md", "空间处理与追踪源码研究"),
    ("02_aec_wpe_separation.md", "AEC、WPE 与分离源码研究"),
    ("03_industrial_deployment.md", "工业音频实现研究"),
    ("04_source_reproduction.md", "源码获取与独立复现记录"),
    ("05_exercises_and_audio.md", "章节代码练习与音频实验"),
    ("06_frontier_and_verification.md", "第 0 章核验与第 12–15 章前沿源码"),
]

RESEARCH_EN: list[tuple[str, str]] = [
    ("README.md", "Upstream Source Manuals"),
    ("01_spatial_and_tracking.md", "Spatial Processing & Tracking Sources"),
    ("02_aec_wpe_separation.md", "AEC, WPE & Separation Sources"),
    ("03_industrial_deployment.md", "Industrial Audio Deployment Manual"),
    ("04_source_reproduction.md", "Upstream Acquisition & Reproduction"),
    ("05_exercises_and_audio.md", "Chapter Code Exercises & Audio Suites"),
    ("06_frontier_and_verification.md", "Ch. 0 Verification & Ch. 12–15 Frontier Sources"),
]

HOME_FNAME = "00_overview.md"

MAIN_AUDIO_GROUP_CHAPTER: dict[str, str] = {
    "spatial": "ch01",
    "alignment_error": "ch02",
    "interpolation": "ch02",
    "dma_calibration": "ch03",
    "polarity": "ch03",
    "fractional_array": "ch04",
    "doa_ambiguity": "ch04",
    "gsc_gate": "ch05",
    "correlation": "ch05",
    "aec": "ch06",
    "aec_methods": "ch06",
    "aec_subband": "ch06",
    "aec_dropout": "ch06",
    "nonlinear": "ch06",
    "wpe": "ch07",
    "wpe_predictable": "ch07",
    "room_decay": "ch07",
    "separation": "ch08",
    "css_overlap": "ch08",
    "tracking": "ch09",
    "engineering": "ch10",
    "clock_drift": "ch10",
    "spectral_subtraction": "ch10",
    "agc_blocks": "ch10",
    "selection_tradeoff": "ch11",
    "conditioning": "appendix_a",
    "math_block": "appendix_a",
}

# (source_dir_relative_to_root, site_url_prefix, chapter_code, default_group)
AUDIO_MANIFEST_SPECS: list[tuple[str, str, str, str]] = [
    ("codes/chapters/ch00/audio", "audio", "ch00", "main"),
    ("codes/chapters/ch01/binaural_audio", "binaural_audio", "ch01", "binaural"),
    ("codes/chapters/ch01/spectral_audio", "spectral_audio", "ch01", "spectral"),
    ("codes/chapters/ch02/real_audio", "real_audio", "ch02", "real_demand"),
    ("codes/chapters/ch02/stft_audio", "stft_audio", "ch02", "stft"),
    ("codes/chapters/ch02/sweep_audio", "sweep_audio", "ch02", "sweep"),
    ("codes/chapters/ch03/baseline_audio", "baseline_audio", "ch03", "baseline"),
    ("codes/chapters/ch03/geometry_audio", "geometry_audio", "ch03", "geometry"),
    ("codes/chapters/ch04/focus_audio", "focus_audio", "ch04", "focus"),
    ("codes/chapters/ch04/reflection_audio", "reflection_audio", "ch04", "reflection"),
    ("codes/chapters/ch05/binaural_beamforming_audio", "binaural_beamforming_audio", "ch05", "binaural_beamforming"),
    ("codes/chapters/ch05/derivative_audio", "derivative_audio", "ch05", "derivative"),
    ("codes/chapters/ch05/phase_audio", "phase_audio", "ch05", "phase"),
    ("codes/chapters/ch06/apa_audio", "apa_audio", "ch06", "apa"),
    ("codes/chapters/ch06/reference_audio", "reference_audio", "ch06", "reference"),
    ("codes/chapters/ch07/delay_audio", "delay_audio", "ch07", "delay"),
    ("codes/chapters/ch07/mint_audio", "mint_audio", "ch07", "mint"),
    ("codes/chapters/ch08/css_audio", "css_audio", "ch08", "css"),
    ("codes/chapters/ch08/gss_audio", "gss_audio", "ch08", "gss"),
    ("codes/chapters/ch08/mask_audio", "mask_audio", "ch08", "mask"),
    ("codes/chapters/ch09/moving_audio", "moving_audio", "ch09", "moving"),
    ("codes/chapters/ch09/tracking_audio", "tracking_audio", "ch09", "tracking_obs"),
    ("codes/chapters/ch10/channel_audio", "channel_audio", "ch10", "channel"),
    ("codes/chapters/ch10/noise_audio", "noise_audio", "ch10", "noise"),
    ("codes/chapters/ch11/scenario_audio", "scenario_audio", "ch11", "scenario"),
    ("codes/chapters/ch12/imaging_audio", "imaging_audio", "ch12", "imaging"),
    ("codes/chapters/ch13/distributed_audio", "distributed_audio", "ch13", "distributed"),
    ("codes/chapters/ch14/wearable_audio", "wearable_audio", "ch14", "wearable"),
    ("codes/chapters/ch15/tse_audio", "tse_audio", "ch15", "tse"),
    ("codes/chapters/appendix_a/weighted_audio", "weighted_audio", "appendix_a", "weighted"),
    ("codes/chapters/appendix_b/response_audio", "response_audio", "appendix_b", "response"),
    ("codes/chapters/appendix_b/room_audio", "room_audio", "appendix_b", "room"),
    ("assets/readme/cases/locata", "../assets/readme/cases/locata", "home", "locata"),
    ("assets/real_audio_clinic", "../assets/real_audio_clinic", "clinic", "real_audio_clinic"),
    ("assets/real_audio_clinic_v3", "../assets/real_audio_clinic_v3", "clinic_v3", "real_audio_clinic_v3"),
]


# Single Source of Truth (SSOT) mapping: flat runtime keys consumed by
# `scripts/site_assets/*.js` are derived directly from nested paths in
# `scripts/i18n/{zh,en}.json` — zero duplicate hardcoded prose in Python.
RUNTIME_I18N_KEY_MAP: dict[str, str] = {
    "search.open": "siteUi.search.openBtn",
    "search.placeholder": "siteUi.search.placeholder",
    "search.empty": "siteUi.search.quickEmpty",
    "search.no_results": "siteUi.search.noResultsShort",
    "search.loading": "siteUi.search.loading",
    "search.error": "siteUi.search.loadErrorShort",
    "search.count": "siteUi.search.matchCount",
    "search.hint": "siteUi.search.hintLine",
    "search.cat.all": "siteUi.search.catShort.all",
    "search.cat.sec": "siteUi.search.catShort.sec",
    "search.cat.eq": "siteUi.search.catShort.eq",
    "search.cat.term": "siteUi.search.catShort.term",
    "search.cat.fig": "siteUi.search.catShort.fig",
    "search.cat.aud": "siteUi.search.catShort.aud",
    "search.cat.ex": "siteUi.search.catShort.ex",
    "toc.title": "siteUi.rightRail.tocTitle",
    "toc.progress": "siteUi.rightRail.progressShort",
    "track.label": "siteUi.readingTrack.label",
    "track.core": "siteUi.readingTrack.modes.core",
    "track.standard": "siteUi.readingTrack.modes.standard",
    "track.full": "siteUi.readingTrack.modes.full",
    "track.stub.advanced": "siteUi.readingTrack.stubAdvanced",
    "track.stub.deep": "siteUi.readingTrack.stubDeep",
    "track.stub.collapse": "siteUi.readingTrack.stubCollapse",
    "conv.btn": "siteUi.topbar.conventionsBtn",
    "conv.title": "siteUi.conventionsDrawer.title",
    "sidebar.hide": "siteUi.topbar.sidebarHide",
    "sidebar.show": "siteUi.topbar.sidebarShow",
    "sidebar.vol.foundations": "siteUi.sidebarVolumes.foundations",
    "sidebar.vol.core": "siteUi.sidebarVolumes.core",
    "sidebar.vol.engineering": "siteUi.sidebarVolumes.engineering",
    "sidebar.vol.appendices": "siteUi.sidebarVolumes.appendices",
    "sidebar.vol.resources": "siteUi.sidebarVolumes.resources",
    "conv.filter": "siteUi.conventionsDrawer.filterPlaceholder",
    "conv.tab.polarity": "siteUi.conventionsDrawer.runtimeTabs.polarity",
    "conv.tab.rules": "siteUi.conventionsDrawer.runtimeTabs.rules",
    "conv.tab.tensors": "siteUi.conventionsDrawer.runtimeTabs.tensors",
    "conv.tab.pitfalls": "siteUi.conventionsDrawer.runtimeTabs.pitfalls",
    "conv.goto_appendix": "siteUi.conventionsDrawer.appendixLink",
    "glossary.goto_appendix": "siteUi.glossaryCard.gotoAppendix",
    "glossary.aliases": "siteUi.glossaryCard.aliasesLabel",
    "ex.show_solution": "siteUi.exercises.showAnswer",
    "ex.hide_solution": "siteUi.exercises.hideAnswer",
    "ex.expand_all": "siteUi.exercises.expandAll",
    "ex.collapse_all": "siteUi.exercises.collapseAll",
    "ex.progress": "siteUi.exercises.progressBar",
    "ex.mark_done": "siteUi.exercises.markMastered",
    "ex.marked_done": "siteUi.exercises.markedMastered",
    "code.copy": "siteUi.codeBlock.copyShort",
    "code.copied": "siteUi.codeBlock.copied",
    "code.copy_fail": "siteUi.codeBlock.copyUnavailable",
    "code.view_source": "siteUi.codeBlock.viewSource",
    "source.title": "siteUi.sourceViewer.title",
    "source.loading": "siteUi.sourceViewer.loading",
    "source.open_github": "siteUi.sourceViewer.openGithub",
    "source.file_fallback": "siteUi.sourceViewer.fileFallback",
    "source.fetch_fail": "siteUi.sourceViewer.fetchFail",
    "lightbox.close": "siteUi.lightbox.close",
    "lightbox.prev": "siteUi.lightbox.prevFigure",
    "lightbox.next": "siteUi.lightbox.nextFigure",
    "lightbox.zoom_in": "siteUi.lightbox.zoomIn",
    "lightbox.zoom_out": "siteUi.lightbox.zoomOut",
    "lightbox.reset": "siteUi.lightbox.resetZoom",
    "lightbox.open_raw": "siteUi.lightbox.openRawArrow",
    "lab.expand": "siteUi.labCard.expand",
    "lab.collapse": "siteUi.labCard.collapse",
    "lab.open_tab": "siteUi.labCard.openTab",
    "audio.deck_title": "siteUi.audioStage.deckTitle",
    "audio.play": "siteUi.audioStage.play",
    "audio.pause": "siteUi.audioStage.pause",
    "audio.stop": "siteUi.audioStage.stop",
    "audio.loading": "siteUi.audioStage.loadingDeck",
    "audio.view_wave": "siteUi.audioStage.viewWaveform",
    "audio.view_spec": "siteUi.audioStage.viewSpectrogram",
    "audio.view_both": "siteUi.audioStage.viewBoth",
    "audio.view_plot": "siteUi.audioStage.viewPlot",
    "audio.blind_on": "siteUi.audioStage.blindMode",
    "audio.blind_reveal": "siteUi.audioStage.blindRevealBtn",
    "audio.blind_exit": "siteUi.audioStage.blindExit",
    "audio.blind_pick": "siteUi.audioStage.blindPick",
    "audio.blind_picked": "siteUi.audioStage.blindPicked",
    "audio.loop_off": "siteUi.audioStage.loopOff",
    "audio.loop_on": "siteUi.audioStage.loopOn",
    "audio.loop_clear": "siteUi.audioStage.loopClear",
    "audio.ch_all": "siteUi.audioStage.chAll",
    "audio.ch_mono": "siteUi.audioStage.chMono",
    "audio.ch_n": "siteUi.audioStage.chN",
    "audio.gain_badge": "siteUi.audioStage.gainBadge",
    "audio.raw_toggle": "siteUi.audioStage.rawToggle",
    "audio.file_fallback": "siteUi.audioStage.fileFallback",
    "audio.shortcut_hint": "siteUi.audioStage.shortcutHint",
    "audio.canvas_placeholder": "siteUi.audioStage.canvasPlaceholder",
    "audio.blind_banner": "siteUi.audioStage.blindBanner",
    "audio.blind_revealed": "siteUi.audioStage.blindRevealed",
}


# ---------------------------------------------------------------------------
# Pure-stdlib Markdown / Heading / Text Utilities (matching build_site.py)
# ---------------------------------------------------------------------------

def _shield_math_simple(text: str) -> tuple[str, list[str]]:
    tokens: list[str] = []

    def hold(match: re.Match[str]) -> str:
        tokens.append(match.group(0))
        return f"\u0000M{len(tokens) - 1}\u0000"

    protected = re.sub(r"\$\$[\s\S]*?\$\$|(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)(?<!\\)\$", hold, text)
    return protected, tokens


def _restore_math_simple(text: str, tokens: list[str]) -> str:
    return re.sub(r"\u0000M(\d+)\u0000", lambda m: tokens[int(m.group(1))], text)


def clean_label(text: str) -> str:
    """Match build_site.clean_label without requiring third-party packages."""
    try:
        from scripts.build_site import clean_label as site_clean_label
        return site_clean_label(text)
    except Exception:
        protected, tokens = _shield_math_simple(text)
        protected = re.sub(r"!\[.*?\]\(.*?\)", "", protected)
        protected = re.sub(r"[`*_~]", "", protected)
        protected = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", protected)
        restored = _restore_math_simple(protected, tokens)
        return re.sub(r"\s+", " ", restored).strip()


def parse_headings_stdlib(md: str) -> list[tuple[int, str]]:
    """Fallback ATX heading parser skipping fenced code blocks."""
    try:
        from scripts.build_site import parse_headings as site_parse_headings
        return site_parse_headings(md)
    except Exception:
        pass
    heads: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in md.splitlines():
        stripped = line.lstrip()
        if not in_fence:
            fm = re.match(r"^(`{3,}|~{3,})", stripped)
            if fm:
                in_fence = True
                fence_char = fm.group(1)[0]
                fence_len = len(fm.group(1))
                continue
            hm = re.match(r"^(#{1,4})\s+(.+?)\s*#*\s*$", stripped)
            if hm:
                heads.append((len(hm.group(1)), clean_label(hm.group(2))))
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip() == fence_char * len(stripped.strip()):
                in_fence = False
    return heads


def heading_anchor(text: str, fallback_index: int) -> str:
    label = clean_label(re.sub(r"<[^>]+>", "", text))
    numbered = re.match(r"^(\d+(?:\.\d+)+)(?=\s|$)", label)
    if numbered:
        return "sec-" + numbered.group(1).replace(".", "-")
    if label:
        token = hashlib.sha1(label.encode("utf-8")).hexdigest()[:10]
        return f"sec-u-{token}"
    return f"sec-{fallback_index}"


def heading_records(heads: list[tuple[int, str]]) -> list[tuple[int, str, str, str]]:
    seen: Counter[str] = Counter()
    records: list[tuple[int, str, str, str]] = []
    for index, (level, text) in enumerate(heads, 1):
        base = heading_anchor(text, index)
        seen[base] += 1
        primary = base if seen[base] == 1 else f"{base}-{seen[base]}"
        records.append((level, text, primary, f"sec-{index}"))
    return records


_TEX_GREEK: dict[str, str] = {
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
}

_TEX_SYMBOLS: dict[str, str] = {
    **_TEX_GREEK,
    "ell": "ℓ", "infty": "∞", "partial": "∂", "nabla": "∇",
    "circ": "°", "deg": "deg",
    "pm": "±", "mp": "∓", "times": "×", "cdot": "·", "cdots": "⋯",
    "ldots": "…", "dots": "…", "div": "÷",
    "odot": "⊙", "otimes": "⊗", "oplus": "⊕", "diamond": "◇",
    "star": "⋆", "ast": "*", "dagger": "†", "top": "ᵀ", "perp": "⊥",
    "angle": "∠", "propto": "∝", "approx": "≈", "sim": "~",
    "simeq": "≃", "cong": "≅", "equiv": "≡",
    "ne": "≠", "neq": "≠", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "ll": "≪", "gg": "≫", "succ": "≻", "succeq": "⪰", "prec": "≺", "preceq": "⪯",
    "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆",
    "cup": "∪", "cap": "∩", "forall": "∀", "exists": "∃",
    "to": "→", "rightarrow": "→", "leftarrow": "←", "leftrightarrow": "↔",
    "Rightarrow": "⇒", "implies": "⇒", "Leftrightarrow": "⇔", "iff": "⇔", "mapsto": "↦",
    "sum": "Σ", "prod": "Π", "int": "∫",
    "lvert": "|", "rvert": "|", "vert": "|", "mid": "|",
    "lVert": "‖", "rVert": "‖",
    "langle": "⟨", "rangle": "⟩",
    "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉",
    "arg": "arg", "max": "max", "min": "min", "sup": "sup", "inf": "inf",
    "log": "log", "ln": "ln", "exp": "exp",
    "sin": "sin", "cos": "cos", "tan": "tan",
    "arcsin": "arcsin", "arccos": "arccos", "arctan": "arctan",
    "sinh": "sinh", "cosh": "cosh", "tanh": "tanh",
    "det": "det", "dim": "dim", "ker": "ker", "lim": "lim",
    "Re": "Re", "Im": "Im", "sinc": "sinc",
    "quad": " ", "qquad": " ",
}

_BLACKBOARD_MAP: dict[str, str] = {
    "R": "ℝ", "C": "ℂ", "Z": "ℤ", "N": "ℕ", "E": "𝔼", "Q": "ℚ",
}

_SUPERSCRIPT_MAP: dict[str, str] = {
    "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
    "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
    "+": "⁺", "-": "⁻", "=": "⁼", "(": "⁽", ")": "⁾",
    "n": "ⁿ", "i": "ⁱ", "H": "ᴴ", "T": "ᵀ", "ᵀ": "ᵀ",
    "°": "°", "*": "*",
}

_TEX_UNWRAP_CMDS = (
    "mathrm", "mathbf", "boldsymbol", "bm", "mathit", "mathcal", "mathfrak",
    "mathsf", "mathtt", "text", "textrm", "textbf", "textit",
    "operatorname*", "operatorname", "vec", "boldsymbol", "mathbin", "mathrel",
)

_TEX_DROP_CMDS = (
    "left", "right", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr",
    "big", "Big", "bigg", "Bigg", "displaystyle", "textstyle", "scriptstyle",
    "limits", "nolimits", "phantom", "strut",
)


def _read_tex_arg(s: str, pos: int) -> tuple[str, int] | None:
    """Read one TeX argument at `pos`: either `{...}` (balanced) or a single token."""
    n = len(s)
    while pos < n and s[pos].isspace():
        pos += 1
    if pos >= n:
        return None
    if s[pos] == "{":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            ch = s[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return s[start:i], i + 1
            i += 1
        return s[start:], n
    if s[pos] == "\\":
        m = re.match(r"\\[a-zA-Z]+\*?|\\.", s[pos:])
        if m:
            return m.group(0), pos + len(m.group(0))
    return s[pos], pos + 1


def _replace_tex_unary(s: str, cmd: str, transform) -> str:
    """Replace all occurrences of `\\cmd{arg}` or `\\cmd token` using balanced braces."""
    pat = re.compile(r"\\" + re.escape(cmd) + r"(?![a-zA-Z])")
    out: list[str] = []
    pos = 0
    while True:
        m = pat.search(s, pos)
        if not m:
            out.append(s[pos:])
            break
        out.append(s[pos:m.start()])
        parsed = _read_tex_arg(s, m.end())
        if parsed is None:
            pos = m.end()
            continue
        arg, next_pos = parsed
        res = transform(arg)
        if res and res[0].isalpha() and out and re.search(r"\\[a-zA-Z]+$", out[-1]):
            out.append(" ")
        out.append(res)
        pos = next_pos
    return "".join(out)


def _replace_tex_binary(s: str, cmd: str, transform) -> str:
    """Replace all occurrences of `\\cmd{a}{b}` using balanced braces."""
    pat = re.compile(r"\\" + re.escape(cmd) + r"(?![a-zA-Z])")
    out: list[str] = []
    pos = 0
    while True:
        m = pat.search(s, pos)
        if not m:
            out.append(s[pos:])
            break
        out.append(s[pos:m.start()])
        first = _read_tex_arg(s, m.end())
        if first is None:
            pos = m.end()
            continue
        a, p1 = first
        second = _read_tex_arg(s, p1)
        if second is None:
            out.append(a)
            pos = p1
            continue
        b, p2 = second
        res = transform(a, b)
        if res and res[0].isalpha() and out and re.search(r"\\[a-zA-Z]+$", out[-1]):
            out.append(" ")
        out.append(res)
        pos = p2
    return "".join(out)


def _tex_fragment_to_unicode(expr: str) -> str:
    """Convert an inline/display TeX math fragment into clean human-readable Unicode."""
    s = expr.strip()
    if not s:
        return ""
    s = re.sub(r"\\tag\{[^}]*\}", "", s)
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    s = re.sub(r"\\begin\{[a-zA-Z*]+\}(?:\[[^\]]*\])?", " ", s)
    s = re.sub(r"\\end\{[a-zA-Z*]+\}", " ", s)
    s = s.replace(r"\\", ", ").replace("&", " ")

    # Drop sizing/layout commands
    drop_pat = re.compile(r"\\(?:" + "|".join(_TEX_DROP_CMDS) + r")(?![a-zA-Z])")
    s = drop_pat.sub("", s)

    # Escaped punctuation / spacing commands
    s = s.replace(r"\|", "‖").replace(r"\{", "{").replace(r"\}", "}").replace(r"\%", "%")
    s = re.sub(r"\\[,;:!\s]", " ", s)

    # Recursive passes to unwrap nested structures cleanly
    for _ in range(4):
        prev = s
        s = _replace_tex_unary(
            s, "mathbb", lambda a: "".join(_BLACKBOARD_MAP.get(ch, ch) for ch in a.strip())
        )
        for cmd in _TEX_UNWRAP_CMDS:
            if "\\" + cmd in s:
                s = _replace_tex_unary(s, cmd, lambda a: a)

        def _fmt_accent(ch_comb: str):
            def _fn(a: str) -> str:
                inner = _tex_fragment_to_unicode(a).strip()
                if len(inner) == 1:
                    return inner + ch_comb
                return inner
            return _fn

        for cmd, comb in (
            ("widehat", "\u0302"), ("hat", "\u0302"),
            ("widetilde", "\u0303"), ("tilde", "\u0303"),
            ("overline", "\u0304"), ("bar", "\u0304"),
            ("dot", "\u0307"),
        ):
            if "\\" + cmd in s:
                s = _replace_tex_unary(s, cmd, _fmt_accent(comb))

        def _fmt_frac(num: str, den: str) -> str:
            na = _tex_fragment_to_unicode(num).strip()
            nb = _tex_fragment_to_unicode(den).strip()
            if re.search(r"[+\-\s]", na) and not (na.startswith("(") and na.endswith(")")):
                na = f"({na})"
            if re.search(r"[+\-\s/]", nb) and not (nb.startswith("(") and nb.endswith(")")):
                nb = f"({nb})"
            return f"{na}/{nb}"

        for cmd in ("dfrac", "tfrac", "frac"):
            if "\\" + cmd in s:
                s = _replace_tex_binary(s, cmd, _fmt_frac)

        if r"\sqrt" in s:
            s = re.sub(r"\\sqrt\[([^\]]+)\]", r"^\1\\sqrt", s)
            def _fmt_sqrt(arg: str) -> str:
                inner = _tex_fragment_to_unicode(arg).strip()
                if len(inner) <= 2 and not re.search(r"[+\-\s/]", inner):
                    return f"√{inner}"
                return f"√({inner})"
            s = _replace_tex_unary(s, "sqrt", _fmt_sqrt)

        if s == prev:
            break

    # Map named symbols and Greek letters
    def _sub_cmd(m: re.Match[str]) -> str:
        name = m.group(1)
        if name in _TEX_SYMBOLS:
            return _TEX_SYMBOLS[name]
        return name

    s = re.sub(r"\\([a-zA-Z]+)", _sub_cmd, s)

    # Normalize common superscripts (e.g. ^\circ -> °, ^2 -> ², ^\top -> ᵀ, ^H -> ᴴ, ^{-1} -> ⁻¹)
    def _fmt_sup(raw_sup: str) -> str:
        cleaned = raw_sup.strip().replace(" ", "")
        if not cleaned:
            return ""
        if cleaned == "°":
            return "°"
        if all(ch in _SUPERSCRIPT_MAP for ch in cleaned):
            return "".join(_SUPERSCRIPT_MAP[ch] for ch in cleaned)
        return f"^{cleaned}" if len(cleaned) == 1 else f"^({cleaned})"

    # Handle ^{...} and ^x
    pos = 0
    sup_out: list[str] = []
    while pos < len(s):
        if s[pos] == "^":
            parsed = _read_tex_arg(s, pos + 1)
            if parsed is not None:
                arg, next_pos = parsed
                sup_out.append(_fmt_sup(arg))
                pos = next_pos
                continue
        sup_out.append(s[pos])
        pos += 1
    s = "".join(sup_out)

    # Normalize subscripts: unwrap simple _{...} -> _...
    pos = 0
    sub_out: list[str] = []
    while pos < len(s):
        if s[pos] == "_":
            parsed = _read_tex_arg(s, pos + 1)
            if parsed is not None:
                arg, next_pos = parsed
                inner = arg.strip()
                if inner:
                    if re.fullmatch(r"[A-Za-z0-9α-ωΑ-ΩℓεφθμτσκρξηλνπγδβΩΔ,]+", inner):
                        sub_out.append("_" + inner)
                    else:
                        sub_out.append("_(" + inner + ")")
                pos = next_pos
                continue
        sub_out.append(s[pos])
        pos += 1
    s = "".join(sub_out)

    # Clean leftover TeX grouping braces while preserving set-notation braces when non-empty with commas/pipes
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s*([°ᵀᴴ⁰¹²³⁴⁵⁶⁷⁸⁹])\b", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    # Tighten spacing around parentheses/brackets inside math
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\[\s+", "[", s)
    s = re.sub(r"\s+\]", "]", s)
    s = re.sub(r"\s+,", ",", s)
    return s


def clean_math_preview(text: str) -> str:
    """Convert inline/display TeX in preview titles & summaries into readable Unicode with 0 raw `$`."""
    if not text:
        return ""
    # Protect escaped currency dollar signs `\$`
    currency_sentinel = "\u0000CUR\u0000"
    s = text.replace(r"\$", currency_sentinel)

    # Convert display $$...$$ and inline $...$
    s = re.sub(
        r"\$\$([\s\S]*?)\$\$",
        lambda m: " " + _tex_fragment_to_unicode(m.group(1)) + " ",
        s,
    )
    s = re.sub(
        r"\$([^$\n]+?)\$",
        lambda m: _tex_fragment_to_unicode(m.group(1)),
        s,
    )

    # If any stray/unpaired `$` or raw TeX command remains (e.g. from broken excerpts), clean it too
    if "$" in s:
        s = s.replace("$", "")
    if "\\" in s:
        s = _tex_fragment_to_unicode(s)

    s = s.replace(currency_sentinel, "$")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def plain_excerpt(text: str, max_len: int = 160) -> str:
    """Strip Markdown links/markup and convert math into clean Unicode before truncating."""
    s = re.sub(r"<[^>]+>", " ", text)
    s = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    # Strip Markdown bold/italic/code fences outside math while preserving snake_case underscores
    protected, tokens = _shield_math_simple(s)
    protected = re.sub(r"[`*~]", "", protected)
    protected = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", protected)
    s = _restore_math_simple(protected, tokens)
    s = clean_math_preview(s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + "…"
    return s


def _clean_audio_label(text: str) -> str:
    """Clean Markdown link text for audio entries while preserving snake_case filenames."""
    protected, tokens = _shield_math_simple(text)
    protected = re.sub(r"!\[.*?\]\(.*?\)", "", protected)
    protected = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", protected)
    protected = re.sub(r"[`*~]", "", protected)
    protected = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", protected)
    restored = _restore_math_simple(protected, tokens)
    return re.sub(r"\s+", " ", restored).strip()


def strip_tex_for_search(tex: str) -> str:
    """Turn LaTeX expressions into searchable plain keywords (keeping Greek Latin names & symbols)."""
    s = re.sub(r"\\tag\{[^}]*\}", " ", tex)
    s = re.sub(r"\\(?:begin|end)\{[^}]*\}", " ", s)
    s = re.sub(r"\\(?:mathrm|mathbf|boldsymbol|vec|hat|bar|tilde|operatorname|text|mathcal|mathbb)\{([^}]*)\}", r"\1", s)
    # Keep Greek/operator command names (e.g. \beta -> beta, \theta -> theta) for ASCII recall
    s = re.sub(r"\\([a-zA-Z]+)", lambda m: " " + m.group(1) + " " if m.group(1) in _TEX_GREEK or m.group(1) in ("sinc", "vec", "det", "sin", "cos", "log", "ln", "exp", "max", "min") else " ", s)
    s = re.sub(r"[${}\[\]\\&^_~]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _safe_js_json(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (
        raw.replace("<", r"\u003c")
        .replace("\u2028", r"\u2028")
        .replace("\u2029", r"\u2029")
    )


def _pretty_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def _clean_finite(val: object) -> object:
    if isinstance(val, float):
        return round(val, 6) if math.isfinite(val) else None
    if isinstance(val, dict):
        return {k: _clean_finite(v) for k, v in val.items()}
    if isinstance(val, list):
        return [_clean_finite(v) for v in val]
    return val


# ---------------------------------------------------------------------------
# 1. Audio Index Builder (32+ manifests)
# ---------------------------------------------------------------------------

def _probe_wav_header(path: Path) -> dict[str, object]:
    if not path.is_file():
        return {}
    try:
        with wave.open(str(path), "rb") as w:
            fs = w.getframerate()
            ch = w.getnchannels()
            frames = w.getnframes()
            dur = round(frames / fs, 6) if fs > 0 else 0.0
            return {
                "fs": fs,
                "channels": ch,
                "samples": frames,
                "duration_s": dur,
            }
    except Exception:
        return {}


def _extract_windows(obj: object, fs: int) -> list[dict[str, object]]:
    """Extract named analysis/score windows from a manifest or group dict."""
    windows: list[dict[str, object]] = []
    if not isinstance(obj, dict) or fs <= 0:
        return windows

    seen: set[tuple[str, float, float]] = set()

    def add_win(
        label: str,
        start_s: float,
        end_s: float,
        *,
        label_zh: str | None = None,
        label_en: str | None = None,
    ) -> None:
        s0 = round(float(start_s), 4)
        s1 = round(float(end_s), 4)
        if not (math.isfinite(s0) and math.isfinite(s1)) or s1 <= s0:
            return
        key = (label, s0, s1)
        if key not in seen:
            seen.add(key)
            win_entry: dict[str, object] = {"label": label, "start_s": s0, "end_s": s1}
            if label_zh:
                win_entry["label_zh"] = label_zh
            if label_en:
                win_entry["label_en"] = label_en
            windows.append(win_entry)

    def scan_dict(d: dict[str, object], prefix: str = "") -> None:
        for k, v in d.items():
            kl = k.lower()
            if isinstance(v, dict):
                if "score_window" in kl or "windows_samples" in kl or kl == "windows":
                    for wk, wv in v.items():
                        if isinstance(wv, list) and len(wv) == 2 and all(isinstance(x, (int, float)) for x in wv):
                            if "sample" in kl or wv[1] > 30:
                                add_win(wk, wv[0] / fs, wv[1] / fs)
                            else:
                                add_win(wk, wv[0], wv[1])
                elif kl in ("parameters", "pcm_analysis"):
                    scan_dict(v, prefix)
            elif isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
                if any(tok in kl for tok in ("window_samples", "interval_samples", "overlap_half_open_samples", "steady_samples")):
                    name = re.sub(r"_(?:half_open_)?samples$", "", k)
                    add_win(name, v[0] / fs, v[1] / fs)
                elif any(tok in kl for tok in ("window_s", "interval_s", "window_sec")):
                    name = re.sub(r"_(?:s|sec)$", "", k)
                    add_win(name, v[0], v[1])
            elif isinstance(v, list) and v and all(isinstance(item, dict) and "start_s" in item and "end_s" in item for item in v):
                for item in v:
                    lbl_zh = str(item.get("label_zh") or "").strip() or None
                    lbl_en = str(item.get("label_en") or "").strip() or None
                    lbl = str(item.get("label") or lbl_en or lbl_zh or k)
                    add_win(lbl, float(item["start_s"]), float(item["end_s"]), label_zh=lbl_zh, label_en=lbl_en)

    scan_dict(obj)
    return windows


def _extract_compact_metrics(record: dict[str, object], extra_metrics: dict[str, object] | None = None) -> dict[str, object]:
    """Keep scalar metrics compact so audio_index stays fast and readable."""
    out: dict[str, object] = {}
    skip = {
        "file", "sha256", "sample_rate_hz", "channels", "samples", "samples_per_channel",
        "frames", "duration_s", "common_export_gain", "sample_width_bytes", "compression",
        "group", "chapter", "rms", "peak", "peak_after_gain", "peak_before_gain",
        "quantization_max_abs_error", "quantization_max_abs_error_bound",
    }
    for src in (record, extra_metrics or {}):
        if not isinstance(src, dict):
            continue
        for k, v in src.items():
            if k in skip or k in out:
                continue
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                if math.isfinite(float(v)):
                    out[k] = round(float(v), 5) if isinstance(v, float) else v
            elif isinstance(v, str) and len(v) <= 64:
                out[k] = v
            elif isinstance(v, list) and 1 <= len(v) <= 4 and all(isinstance(x, (int, float)) for x in v):
                out[k] = [round(float(x), 4) if isinstance(x, float) else x for x in v]
    return out


def build_audio_index(root: Path) -> dict[str, object]:
    """Scan all 32+ audio MANIFEST.json files and emit normalized site-path metadata."""
    entries: dict[str, dict[str, object]] = {}
    manifests_scanned = 0

    for rel_dir, site_prefix, chapter, default_group in AUDIO_MANIFEST_SPECS:
        folder = root / rel_dir
        manifest_path = folder / "MANIFEST.json"
        if not manifest_path.is_file():
            continue
        manifests_scanned += 1
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        top_fs = data.get("sample_rate_hz") or data.get("sample_rate") or 0
        top_gain = (
            data.get("common_export_gain")
            if data.get("common_export_gain") is not None
            else (
                data.get("common_gain")
                if data.get("common_gain") is not None
                else data.get("export_gain")
            )
        )
        top_origin = data.get("origin") or data.get("provenance") or ""
        top_limits = data.get("limits") or ""
        top_plot_meta = data.get("plot_meta") or data.get("level_plot")

        # Build lookup of auxiliary per-file metrics if present
        aux_samples: dict[str, dict[str, object]] = {}
        if isinstance(data.get("samples"), dict):
            for sk, sv in data["samples"].items():
                if isinstance(sv, dict):
                    fname = sv.get("file") or (f"{sk}.wav" if not sk.endswith(".wav") else sk)
                    aux_samples[str(fname)] = sv

        def register_file(
            filename: str,
            rec: dict[str, object],
            *,
            group: str,
            ch_code: str,
            wav_disk_path: Path,
            chapters: list[str] | None = None,
            group_obj: dict[str, object] | None = None,
            origin_override: str | None = None,
            is_real: bool = False,
        ) -> None:
            if not filename.endswith(".wav"):
                return
            site_path = f"{site_prefix}/{filename}"
            fs = rec.get("sample_rate_hz") or rec.get("sample_rate") or rec.get("fs") or top_fs or 0
            channels = rec.get("channels")
            samples = rec.get("samples") or rec.get("samples_per_channel") or rec.get("frames") or data.get("samples_per_channel") or data.get("samples")
            duration_s = rec.get("duration_s")
            if not (fs and channels and samples):
                probed = _probe_wav_header(wav_disk_path)
                fs = fs or probed.get("fs", 0)
                channels = channels or probed.get("channels", 1)
                samples = samples or probed.get("samples", 0)
                duration_s = duration_s or probed.get("duration_s", 0.0)
            if not duration_s and fs and samples:
                duration_s = round(float(samples) / float(fs), 6)

            gain = rec.get("common_export_gain")
            if gain is None and isinstance(group_obj, dict):
                gain = group_obj.get("common_export_gain")
            if gain is None:
                gain = top_gain

            rms = rec.get("rms")
            peak = rec.get("peak") if rec.get("peak") is not None else rec.get("peak_after_gain")
            win_source = group_obj if isinstance(group_obj, dict) else data
            windows = _extract_windows(win_source, int(fs or 0))
            if not windows and isinstance(rec.get("windows"), list):
                windows = _extract_windows({"windows": rec["windows"]}, int(fs or 0))
            if not windows and isinstance(rec.get("highlights"), list):
                for hl in rec["highlights"]:
                    if isinstance(hl, dict) and "start_s" in hl and "end_s" in hl:
                        s0 = round(float(hl["start_s"]), 4)
                        s1 = round(float(hl["end_s"]), 4)
                        if math.isfinite(s0) and math.isfinite(s1) and s1 > s0:
                            lbl_zh = str(hl.get("label_zh") or "").strip()
                            lbl_en = str(hl.get("label_en") or "").strip()
                            lbl = str(hl.get("label") or lbl_en or lbl_zh or "Highlight").strip()
                            win_obj: dict[str, object] = {"label": lbl, "start_s": s0, "end_s": s1}
                            if lbl_zh:
                                win_obj["label_zh"] = lbl_zh
                            if lbl_en:
                                win_obj["label_en"] = lbl_en
                            windows.append(win_obj)

            extra_m = aux_samples.get(filename)
            if isinstance(rec.get("metrics"), dict):
                extra_m = {**(extra_m or {}), **rec["metrics"]}
            if isinstance(group_obj, dict):
                stem = Path(filename).stem
                for score_key in ("pcm_to_pcm_reference_scores", "float_truth_scores"):
                    sc = group_obj.get("parameters", {}).get(score_key) if isinstance(group_obj.get("parameters"), dict) else None
                    if isinstance(sc, dict) and isinstance(sc.get("files"), dict) and stem in sc["files"]:
                        extra_m = {**(extra_m or {}), **sc["files"][stem]}
                        break

            metrics = _extract_compact_metrics(rec, extra_m)
            # Drop non-metric descriptive fields if present in real_audio_clinic(_v3) records
            for drop_k in (
                "id", "image", "plot_file", "audio_file", "image_sha256",
                "wav_bytes", "image_bytes", "fs", "title_zh", "title_en",
                "listen_note_zh", "listen_note_en", "provenance", "source_tier",
            ):
                metrics.pop(drop_k, None)

            plot_meta = rec.get("plot_meta")
            if plot_meta is None and isinstance(top_plot_meta, dict):
                plot_meta = top_plot_meta
            if site_prefix == "../assets/readme/cases/locata" and isinstance(plot_meta, dict):
                # Normalize locata SVG path relative to site root
                plot_meta = {
                    **plot_meta,
                    "image": "../assets/readme/cases/locata/levels.svg",
                    "image_en": "../assets/readme/cases/locata/levels-en.svg",
                }
            elif site_prefix in ("../assets/real_audio_clinic", "../assets/real_audio_clinic_v3"):
                img_rel = str(rec.get("image") or rec.get("plot_file") or "").lstrip("/")
                if isinstance(plot_meta, dict):
                    x0_pct = float(plot_meta.get("plot_x0_pct", 0.0))
                    x1_pct = float(plot_meta.get("plot_x1_pct", 100.0))
                    plot_meta = {
                        **plot_meta,
                        "image": f"{site_prefix}/{img_rel}" if img_rel else "",
                        "plot_box": [round(x0_pct / 100.0, 5), round(x1_pct / 100.0, 5)],
                        "t_min": 0.0,
                        "t_max": round(float(duration_s or 0.0), 4),
                        "per_track": True,
                    }
                elif img_rel:
                    plot_meta = {
                        "image": f"{site_prefix}/{img_rel}",
                        "plot_box": [0.0, 1.0],
                        "t_min": 0.0,
                        "t_max": round(float(duration_s or 0.0), 4),
                        "per_track": True,
                    }

            limits_txt = (group_obj.get("limits") if isinstance(group_obj, dict) else None) or top_limits
            origin_txt = origin_override if origin_override is not None else top_origin
            real_flag = bool(
                is_real
                or site_prefix in (
                    "../assets/real_audio_clinic",
                    "../assets/real_audio_clinic_v3",
                    "../assets/readme/cases/locata",
                    "real_audio",
                )
            )
            ch_list_out = list(chapters) if chapters else ([ch_code] if ch_code else [])
            entry_obj: dict[str, object] = {
                "path": site_path,
                "folder": site_prefix,
                "file": filename,
                "group": group,
                "chapter": ch_code,
                "chapters": ch_list_out,
                "fs": int(fs or 0),
                "channels": int(channels or 1),
                "samples": int(samples or 0),
                "duration_s": round(float(duration_s or 0.0), 4),
                "gain": gain,
                "rms": rms,
                "peak": peak,
                "windows": windows,
                "metrics": metrics,
                "plot_meta": plot_meta,
                "is_real": real_flag,
                "origin": str(origin_txt)[:200] if origin_txt else "",
                "limits": str(limits_txt)[:280] if limits_txt else "",
            }
            if rec.get("provenance") is not None:
                entry_obj["provenance"] = rec["provenance"]
            source_tier = rec.get("source_tier")
            if not source_tier and isinstance(rec.get("provenance"), dict):
                source_tier = rec["provenance"].get("source_tier")
            if isinstance(source_tier, str) and source_tier.strip():
                entry_obj["source_tier"] = source_tier.strip()
            for tkey in ("title_zh", "title_en"):
                tval = rec.get(tkey)
                if isinstance(tval, str) and tval.strip():
                    cleaned_title = clean_math_preview(tval.strip())
                    cleaned_title = re.sub(r"(\d+(?:\.\d+)?)\s*\u2218", r"\1°", cleaned_title)
                    entry_obj[tkey] = cleaned_title
            entries[site_path] = _clean_finite(entry_obj)

        files_field = data.get("files")
        if isinstance(files_field, list):
            groups_map = data.get("groups") if isinstance(data.get("groups"), dict) else {}
            for rec in files_field:
                if not isinstance(rec, dict) or not rec.get("file"):
                    continue
                fname = str(rec["file"])
                grp = str(rec.get("group") or rec.get("case") or default_group)
                ch_code = str(rec.get("chapter") or MAIN_AUDIO_GROUP_CHAPTER.get(grp, chapter))
                if site_prefix == "audio":
                    wav_disk = root / "codes" / "chapters" / ch_code / "audio" / fname
                else:
                    wav_disk = folder / fname
                grp_obj = groups_map.get(grp) if isinstance(groups_map, dict) else None
                register_file(fname, rec, group=grp, ch_code=ch_code, wav_disk_path=wav_disk, group_obj=grp_obj)
        elif isinstance(files_field, dict):
            for fname, rec in files_field.items():
                if not isinstance(rec, dict):
                    continue
                register_file(str(fname), rec, group=default_group, ch_code=chapter, wav_disk_path=folder / str(fname))
        elif isinstance(data.get("measurements"), dict):
            # e.g. ch05/binaural_beamforming_audio/MANIFEST.json
            for mk, rec in data["measurements"].items():
                if isinstance(rec, dict) and rec.get("file"):
                    fname = str(rec["file"])
                    register_file(fname, rec, group=default_group, ch_code=chapter, wav_disk_path=folder / fname)
        elif isinstance(data.get("files_sha256"), dict):
            # e.g. assets/readme/cases/locata/MANIFEST.json
            for fname in data["files_sha256"]:
                if str(fname).endswith(".wav"):
                    register_file(str(fname), {}, group=default_group, ch_code=chapter, wav_disk_path=folder / str(fname), is_real=True)
        elif isinstance(data.get("clips"), list) or (
            isinstance(data.get("groups"), list)
            and any(isinstance(g, dict) and isinstance(g.get("clips"), list) for g in data["groups"])
        ):
            # assets/real_audio_clinic/MANIFEST.json (v2) & assets/real_audio_clinic_v3/MANIFEST.json (v3)
            groups_by_id: dict[str, dict[str, object]] = {}
            if isinstance(data.get("groups"), list):
                for gobj in data["groups"]:
                    if isinstance(gobj, dict):
                        gid_key = gobj.get("group") or gobj.get("id")
                        if gid_key:
                            groups_by_id[str(gid_key)] = gobj
            sources_map: dict[str, object] = {}
            if isinstance(data.get("sources"), dict):
                sources_map.update(data["sources"])
            if isinstance(data.get("upstream_registry"), dict):
                for rk, rv in data["upstream_registry"].items():
                    sources_map.setdefault(str(rk), rv)

            clip_records: list[tuple[dict[str, object], dict[str, object] | None, str]] = []
            if isinstance(data.get("clips"), list):
                for clip in data["clips"]:
                    if isinstance(clip, dict):
                        grp = str(clip.get("group") or default_group)
                        clip_records.append((clip, groups_by_id.get(grp), grp))
            elif isinstance(data.get("groups"), list):
                for gobj in data["groups"]:
                    if not isinstance(gobj, dict) or not isinstance(gobj.get("clips"), list):
                        continue
                    grp = str(gobj.get("group") or gobj.get("id") or default_group)
                    for clip in gobj["clips"]:
                        if isinstance(clip, dict):
                            clip_records.append((clip, gobj, grp))

            for clip, gobj, grp in clip_records:
                fname = str(clip.get("file") or clip.get("audio_file") or "").lstrip("/")
                if not fname:
                    continue
                ch_list = clip.get("chapters")
                if not (isinstance(ch_list, list) and ch_list) and isinstance(gobj, dict):
                    ch_list = gobj.get("chapters")
                if isinstance(ch_list, list) and ch_list:
                    norm_chapters = [
                        str(c) if str(c).startswith(("ch", "appendix", "home")) else f"ch{c}"
                        for c in ch_list
                    ]
                    ch_code = norm_chapters[0]
                else:
                    norm_chapters = [chapter]
                    ch_code = chapter

                origin_parts: list[str] = []

                def _add_origin(val: object) -> None:
                    if isinstance(val, str):
                        s = val.strip()
                        if s and s not in origin_parts:
                            origin_parts.append(s)

                if isinstance(gobj, dict) and isinstance(gobj.get("source_keys"), list):
                    for sk in gobj["source_keys"]:
                        sinfo = sources_map.get(str(sk))
                        if isinstance(sinfo, dict):
                            _add_origin(sinfo.get("dataset") or sinfo.get("name") or sinfo.get("title") or str(sk))
                prov = clip.get("provenance")
                if isinstance(prov, dict):
                    if isinstance(prov.get("upstream_sources"), list):
                        for us in prov["upstream_sources"]:
                            if isinstance(us, dict):
                                _add_origin(us.get("dataset") or us.get("source_key") or us.get("name") or us.get("id"))
                            elif isinstance(us, str):
                                _add_origin(us)
                    _add_origin(prov.get("dataset") or prov.get("source"))
                elif isinstance(prov, str):
                    _add_origin(prov)
                origin_str = "; ".join(origin_parts)
                register_file(
                    fname,
                    clip,
                    group=grp,
                    ch_code=ch_code,
                    chapters=norm_chapters,
                    wav_disk_path=folder / fname,
                    group_obj=gobj,
                    origin_override=origin_str,
                    is_real=True,
                )
        elif isinstance(data.get("cases"), list):
            # Future extensibility: case-grouped manifests
            for case in data["cases"]:
                if not isinstance(case, dict):
                    continue
                grp = str(case.get("id") or case.get("group") or default_group)
                for rec in case.get("tracks", case.get("files", [])):
                    if isinstance(rec, dict) and rec.get("file"):
                        fname = str(rec["file"])
                        register_file(fname, rec, group=grp, ch_code=chapter, wav_disk_path=folder / fname, group_obj=case)

    return {
        "version": 1,
        "manifest_count": manifests_scanned,
        "count": len(entries),
        "items": entries,
    }


# ---------------------------------------------------------------------------
# 2. Glossary & Conventions Parser (Appendix A §16.1–§16.3)
# ---------------------------------------------------------------------------

def _split_md_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped `|` while preserving `\\|` inside math."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: list[str] = []
    buf: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] == "|":
            buf.append(r"\|")
            i += 2
            continue
        if ch == "|":
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _parse_md_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = _split_md_row(s)
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c != ""):
            continue
        rows.append(cells)
    return rows


def _extract_aliases(term_raw: str, lang: str) -> list[str]:
    """Extract clean canonical terms and acronyms for matching and search."""
    aliases: list[str] = []
    seen: set[str] = set()

    def add(tok: str) -> None:
        t = re.sub(r"\s+", " ", tok).strip(" ,，；;：:()（）`")
        if not t or len(t) < 2:
            return
        # Skip raw LaTeX-only tokens
        if t.startswith("$") and t.endswith("$"):
            return
        key = t.lower()
        if key not in seen:
            seen.add(key)
            aliases.append(t)

    cleaned = re.sub(r"\$[^$]*\$", "", term_raw).strip()
    # Extract parenthetical acronyms or full names
    for m in re.finditer(r"[（(]([^）)]+)[）)]", cleaned):
        inner = m.group(1)
        for part in re.split(r"[,，、/]|(?:\s+and\s+)|(?:与)", inner):
            p = part.strip()
            if p:
                add(p)
    outside = re.sub(r"[（(][^）)]*[）)]", "", cleaned).strip()
    for part in re.split(r"\s*/\s*|\s+与\s+|\s+and\s+|、", outside):
        p = part.strip()
        if p:
            add(p)
    # Also scan uppercase / mixed technical acronyms inside raw text
    for m in re.finditer(r"\b(?:[A-Z]{2,}[0-9A-Za-z-]*|[a-z]{1,3}[A-Z]{2,}[A-Za-z-]*)\b", term_raw):
        ac = m.group(0)
        if ac not in {"II", "III", "IV", "Hz", "Pa"}:
            add(ac)
    return aliases


def _extract_md_links(text: str) -> list[dict[str, str]]:
    links: list[dict[str, str]] = []
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
        label, href = m.group(1), m.group(2)
        if href.startswith("http"):
            continue
        href = re.sub(r"\.md(#|$)", r".html\1", href)
        links.append({"label": clean_label(label), "href": href})
    return links


def build_glossary(root: Path, lang: str) -> dict[str, object]:
    """Parse Appendix A (16_appendix-symbols-math.md) for rules, symbols, terms, and conventions."""
    src_dir = root / ("chapters" if lang == "zh" else "chapters_en")
    app_path = src_dir / "16_appendix-symbols-math.md"
    md = app_path.read_text(encoding="utf-8")

    sec_16_1_start = md.index("### 16.1")
    sec_16_2_start = md.index("### 16.2")
    sec_16_3_start = md.index("### 16.3")
    sec_16_4_start = md.index("### 16.4")

    s161 = md[sec_16_1_start:sec_16_2_start]
    s162 = md[sec_16_2_start:sec_16_3_start]
    s163 = md[sec_16_3_start:sec_16_4_start]

    # Parse tables in §16.1: [0] N1-N10 rules, [1] STFT tensor axes, [2] Symbols table
    def split_tables(block: str) -> list[list[list[str]]]:
        tables: list[list[list[str]]] = []
        buf: list[str] = []
        for line in block.splitlines():
            if line.strip().startswith("|"):
                buf.append(line)
            else:
                if buf:
                    parsed = _parse_md_table(buf)
                    if len(parsed) >= 2:
                        tables.append(parsed)
                    buf = []
        if buf:
            parsed = _parse_md_table(buf)
            if len(parsed) >= 2:
                tables.append(parsed)
        return tables

    s161_tables = split_tables(s161)

    rules: list[dict[str, str]] = []
    tensors: list[dict[str, str]] = []
    symbols: list[dict[str, str]] = []

    for tbl in s161_tables:
        hdr = " ".join(tbl[0]).lower()
        body = tbl[1:]
        if len(tbl[0]) == 3 and ("规范" in hdr or "rule" in hdr):
            for row in body:
                if len(row) >= 3:
                    rid_m = re.search(r"(N\d+)", row[0])
                    rid = rid_m.group(1) if rid_m else clean_label(row[0])
                    rules.append({
                        "id": rid,
                        "title": clean_label(row[0]),
                        "rule": row[1],
                        "note": row[2],
                        "anchor": "16_appendix-symbols-math.html#sec-16-1",
                    })
        elif len(tbl[0]) == 4 and "stft" in hdr:
            for row in body:
                if len(row) >= 4:
                    tensors.append({
                        "notation": row[0],
                        "math_order": row[1],
                        "code_shape": row[2],
                        "scope": row[3],
                    })
        elif len(tbl[0]) == 2 and ("符号" in hdr or "symbol" in hdr):
            for row in body:
                if len(row) >= 2:
                    symbols.append({
                        "symbol": row[0],
                        "plain": strip_tex_for_search(clean_label(row[0])),
                        "meaning": row[1],
                        "summary": plain_excerpt(row[1], 140),
                        "anchor": "16_appendix-symbols-math.html#sec-16-1",
                    })

    # Parse §16.2 seven-category glossary
    terms: list[dict[str, object]] = []
    categories: list[str] = []
    cur_cat = ""
    cat_blocks = re.split(r"(?m)^####\s+(.+)$", s162)
    # cat_blocks: [intro, cat1, body1, cat2, body2, ...]
    term_idx = 0
    for i in range(1, len(cat_blocks), 2):
        cur_cat = clean_label(cat_blocks[i])
        categories.append(cur_cat)
        body_text = cat_blocks[i + 1] if i + 1 < len(cat_blocks) else ""
        for tbl in split_tables(body_text):
            for row in tbl[1:]:
                if len(row) < 2:
                    continue
                term_idx += 1
                raw_term, raw_desc = row[0], row[1]
                aliases = _extract_aliases(raw_term, lang)
                # Ensure concise display title
                display = clean_label(raw_term)
                terms.append({
                    "id": f"term-{term_idx:03d}",
                    "term": display,
                    "raw_term": raw_term,
                    "aliases": aliases,
                    "category": cur_cat,
                    "summary": plain_excerpt(raw_desc, 160),
                    "full": raw_desc,
                    "links": _extract_md_links(raw_desc)[:4],
                    "anchor": "16_appendix-symbols-math.html#sec-16-2",
                })

    # Supplement key cross-chapter acronyms from Appendix A §16.1 so hover popovers cover every core term
    existing_alias_upper = {
        str(a).upper()
        for item in terms
        for a in (item.get("aliases") or [])
    }
    for item in terms:
        raw_up = str(item.get("raw_term", "")).upper()
        if "FOA" in raw_up and "HOA" not in existing_alias_upper:
            item["aliases"].append("HOA")  # type: ignore[union-attr]
            existing_alias_upper.add("HOA")

    supplement_defs = (
        [
            ("GSC（广义旁瓣相消器）", ["GSC", "广义旁瓣相消器"], categories[3] if len(categories) > 3 else "", "将线性约束波束分解为固定无失真支路与阻塞矩阵 B 引导的自适应旁瓣相消支路，满足 B^H a(θ_0) = 0（§5.6、§16.1）。", "05_beamforming.html#sec-5-6"),
            ("LCMV（线性约束最小方差波束形成器）", ["LCMV", "线性约束最小方差"], categories[3] if len(categories) > 3 else "", "在多组线性约束 C^H w = f 下最小化输出噪声方差的自适应波束形成器；约束自由度消耗与共轭口径见 §5.5、§16.1。", "05_beamforming.html#sec-5-5"),
            ("BSS（盲源分离）", ["BSS", "盲源分离"], categories[2] if len(categories) > 2 else "", "在未知混合信道与源信号先验条件下，从多通道混合观测中分离各独立声源的方法族（含 ICA、IVA、AuxIVA、ILRMA、MNMF，见 §8.1～§8.3）。", "08_speech-separation.html#sec-8-1"),
        ]
        if lang == "zh"
        else [
            ("GSC (Generalized Sidelobe Canceller)", ["GSC", "Generalized Sidelobe Canceller"], categories[3] if len(categories) > 3 else "", "Decomposes linearly constrained beamforming into a fixed distortionless branch and an adaptive sidelobe-cancelling branch behind blocking matrix B with B^H a(θ_0) = 0 (§5.6, §16.1).", "05_beamforming.html#sec-5-6"),
            ("LCMV (Linearly Constrained Minimum Variance)", ["LCMV", "Linearly Constrained Minimum Variance"], categories[3] if len(categories) > 3 else "", "Adaptive beamformer minimizing output noise variance subject to linear constraints C^H w = f; see §5.5 and §16.1 for conjugation and DOF limits.", "05_beamforming.html#sec-5-5"),
            ("BSS (Blind Source Separation)", ["BSS", "Blind Source Separation"], categories[2] if len(categories) > 2 else "", "Family of methods recovering individual sources from multichannel mixtures without known mixing channels (ICA, IVA, AuxIVA, ILRMA, MNMF; §8.1–§8.3).", "08_speech-separation.html#sec-8-1"),
        ]
    )
    for display_name, sup_aliases, sup_cat, sup_desc, sup_anchor in supplement_defs:
        if any(a.upper() in existing_alias_upper for a in sup_aliases[:1]):
            continue
        term_idx += 1
        terms.append({
            "id": f"term-{term_idx:03d}",
            "term": display_name,
            "raw_term": display_name,
            "aliases": sup_aliases,
            "category": sup_cat,
            "summary": sup_desc,
            "full": sup_desc,
            "links": [{"label": "§16.1", "href": "16_appendix-symbols-math.html#sec-16-1"}],
            "anchor": sup_anchor,
        })
        for a in sup_aliases:
            existing_alias_upper.add(a.upper())

    # Parse §16.3.4 NumPy/SciPy numerical pitfalls table
    pitfalls: list[dict[str, str]] = []
    s163_tables = split_tables(s163)
    if s163_tables:
        for row in s163_tables[-1][1:]:
            if len(row) >= 3:
                pitfalls.append({
                    "api": row[0],
                    "trap": row[1],
                    "fix": row[2],
                    "ref": row[3] if len(row) > 3 else "",
                })

    # Polarity & coordinate frame cards for the Conventions Guard Drawer (Tab 1)
    if lang == "zh":
        polarity_cards = [
            {
                "title": "傅里叶核与时延相位极性",
                "formula": "e^{-j 2π f t}  ⇒  x(t - τ) ↔ X(f) · e^{-j 2π f τ}",
                "detail": "全书统一前向傅里叶核 e^{-j2πft}；远场导向分量 a_m = e^{-j2πfτ_{m1}} = e^{+j2πf(r_m-r_1)^T u / c}。符号反了会导致 DOA 镜像翻转或波束背向指向。",
                "anchor": "16_appendix-symbols-math.html#sec-16-1",
            },
            {
                "title": "平面阵坐标系（默认参考系）",
                "formula": "麦1=(0,0), 麦2∈+x, 0°=+y(正横), +θ 顺时针朝 +x",
                "detail": "单位向量 u 指向声源，波传播方向为 -u；端射方向为 ±90°。与球谐坐标换算：α = π/2 - θ，余纬 ϑ = π/2 - φ_el。",
                "anchor": "01_problem-definition.html#sec-1-2",
            },
            {
                "title": "AmbiX / FOA 坐标系与 ACN 序",
                "formula": "+x 正前, +y 正左, +z 正上; ACN = [W, Y, Z, X]^T",
                "detail": "水平方位角从 +x 逆时针转向 +y（与本书平面阵顺时针方向相反），仰角朝 +z 为正；注意区分直觉序 WXYZ 与标准 ACN 序 WYZX。",
                "anchor": "14_spatial-wearable-arrays.html#sec-14-2",
            },
            {
                "title": "TDOA / ITD / ILD 正负号口径",
                "formula": "τ_{ij} = t_i - t_j; ITD = t_L - t_R; ILD = L_R - L_L (dB)",
                "detail": "右偏声源（+θ）先到右耳后到左耳，故 ITD > 0 且 ILD > 0。互相关 R_{12}[q] = Σ x_1[n] x_2^*[n-q] 对第二路取共轭，第 1 路晚到时主峰在正滞后 +q。",
                "anchor": "16_appendix-symbols-math.html#sec-16-3-2",
            },
            {
                "title": "LCMV 共轭约束与对角加载",
                "formula": "C^H w = f (f_k = g_k^*);  R + ε I  vs  R + α_dl (tr R / M) I",
                "detail": "期望响应 g_k = w^H c_k 须取共轭填入 f_k = g_k^*；相对加载 α_dl 无量纲且缩放不变，绝对加载 ε 与协方差同量纲。",
                "anchor": "16_appendix-symbols-math.html#sec-16-3-2",
            },
        ]
    else:
        polarity_cards = [
            {
                "title": "Fourier Kernel & Delay Phase Sign",
                "formula": "e^{-j 2π f t}  ⇒  x(t - τ) ↔ X(f) · e^{-j 2π f τ}",
                "detail": "Forward kernel is e^{-j2πft} globally; far-field steering a_m = e^{-j2πfτ_{m1}} = e^{+j2πf(r_m-r_1)^T u / c}. Flipping this sign mirrors DOA estimates.",
                "anchor": "16_appendix-symbols-math.html#sec-16-1",
            },
            {
                "title": "Default Planar Array Frame",
                "formula": "Mic 1=(0,0), Mic 2∈+x, 0°=+y (broadside), +θ CW toward +x",
                "detail": "Unit vector u points toward the source; wave propagates along -u; endfire is ±90°. Convert to spherical harmonics via α = π/2 - θ, ϑ = π/2 - φ_el.",
                "anchor": "01_problem-definition.html#sec-1-2",
            },
            {
                "title": "AmbiX / FOA Frame & ACN Order",
                "formula": "+x front, +y left, +z up; ACN = [W, Y, Z, X]^T",
                "detail": "Azimuth runs counterclockwise from +x to +y (opposite to the planar frame), elevation positive upward. Never mix WXYZ order with standard ACN WYZX.",
                "anchor": "14_spatial-wearable-arrays.html#sec-14-2",
            },
            {
                "title": "TDOA / ITD / ILD Sign Conventions",
                "formula": "τ_{ij} = t_i - t_j; ITD = t_L - t_R; ILD = L_R - L_L (dB)",
                "detail": "A right-side source (+θ) reaches the right ear first: ITD > 0 and ILD > 0. Cross-correlation R_{12}[q] = Σ x_1[n] x_2^*[n-q] conjugates the second channel.",
                "anchor": "16_appendix-symbols-math.html#sec-16-3-2",
            },
            {
                "title": "LCMV Conjugation & Diagonal Loading",
                "formula": "C^H w = f (f_k = g_k^*);  R + ε I  vs  R + α_dl (tr R / M) I",
                "detail": "Desired response g_k = w^H c_k enters as f_k = g_k^*. Relative loading α_dl is dimensionless and scale-invariant; absolute loading ε carries covariance units.",
                "anchor": "16_appendix-symbols-math.html#sec-16-3-2",
            },
        ]

    return {
        "lang": lang,
        "version": 1,
        "categories": categories,
        "rules": rules,
        "symbols": symbols,
        "terms": terms,
        "conventions": {
            "polarity": polarity_cards,
            "rules": rules,
            "tensors": tensors,
            "pitfalls": pitfalls,
        },
    }


# ---------------------------------------------------------------------------
# 3. Search Index Builder (6 entity types: sec, eq, term, fig, aud, ex)
# ---------------------------------------------------------------------------

def _iter_pages(root: Path, lang: str) -> list[tuple[Path, str, str, bool]]:
    """Return list of (md_path, site_rel_html, chapter_label, is_research)."""
    src_dir = root / ("chapters" if lang == "zh" else "chapters_en")
    res_dir = root / "codes" / "chapters" / "ch00" / ("research" if lang == "zh" else "research_en")
    chapters = CHAPTERS_ZH if lang == "zh" else CHAPTERS_EN
    research = RESEARCH_ZH if lang == "zh" else RESEARCH_EN
    home_label = "导读与导航（首页）" if lang == "zh" else "Course Overview (Home)"

    pages: list[tuple[Path, str, str, bool]] = [
        (src_dir / HOME_FNAME, "index.html", home_label, False)
    ]
    for fname, label in chapters:
        pages.append((src_dir / fname, fname.replace(".md", ".html"), label, False))
    for fname, label in research:
        html_name = "research/index.html" if fname == "README.md" else "research/" + fname.replace(".md", ".html")
        pages.append((res_dir / fname, html_name, label, True))
    return pages


def _nearest_heading(pos: int, heading_spans: list[tuple[int, str, str]]) -> tuple[str, str]:
    best_id, best_title = "", ""
    for hpos, hid, htitle in heading_spans:
        if hpos <= pos:
            best_id, best_title = hid, htitle
        else:
            break
    return best_id, best_title


def _locate_headings_in_md(md: str, records: list[tuple[int, str, str, str]]) -> list[tuple[int, str, str]]:
    """Map each parsed heading record to its character offset in Markdown."""
    spans: list[tuple[int, str, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    rec_idx = 0
    offset = 0
    for line in md.splitlines(keepends=True):
        stripped = line.lstrip()
        if not in_fence:
            fm = re.match(r"^(`{3,}|~{3,})", stripped)
            if fm:
                in_fence = True
                fence_char = fm.group(1)[0]
                fence_len = len(fm.group(1))
            elif re.match(r"^#{1,4}\s+", stripped) and rec_idx < len(records):
                _lvl, text, primary, _legacy = records[rec_idx]
                spans.append((offset, primary, text))
                rec_idx += 1
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip() == fence_char * len(stripped.strip()):
                in_fence = False
        offset += len(line)
    return spans


def _normalize_md_audio_href(href: str) -> str | None:
    """Resolve Markdown audio link to normalized site path matching audio_index."""
    path = href.split("#")[0].split("?")[0]
    if not path.endswith(".wav"):
        return None
    name = Path(path).name
    if name == "demand_nriver_16ch_10s.wav":
        return "real_audio/" + name
    # Match ../codes/chapters/<ch>/<folder>/<file>.wav
    m = re.search(r"codes/chapters/[^/]+/([^/]+)/([a-z0-9_]+\.wav)$", path)
    if m:
        folder, fname = m.group(1), m.group(2)
        if folder == "audio":
            return f"audio/{fname}"
        return f"{folder}/{fname}"
    m2 = re.search(r"assets/readme/cases/locata/([a-z0-9_]+\.wav)$", path)
    if m2:
        return f"../assets/readme/cases/locata/{m2.group(1)}"
    m3 = re.search(r"assets/real_audio_clinic/([a-z0-9_./-]+\.wav)$", path)
    if m3:
        return f"../assets/real_audio_clinic/{m3.group(1)}"
    m4 = re.search(r"assets/real_audio_clinic_v3/([A-Za-z0-9_./-]+\.wav)$", path)
    if m4:
        return f"../assets/real_audio_clinic_v3/{m4.group(1)}"
    m5 = re.search(r"assets/readme/lab/real_audio/([A-Za-z0-9_./-]+\.wav)$", path)
    if m5:
        return f"../assets/readme/lab/real_audio/{m5.group(1)}"
    m6 = re.search(r"micro_toys/real_samples/([A-Za-z0-9_./-]+\.wav)$", path)
    if m6:
        return f"../micro_toys/real_samples/{m6.group(1)}"
    return None


def build_search_index(
    root: Path,
    lang: str,
    glossary: dict[str, object],
    audio_index: dict[str, object],
) -> dict[str, object]:
    items: list[dict[str, object]] = []
    seen_figs: set[tuple[str, str]] = set()
    seen_auds: set[tuple[str, str]] = set()
    audio_lookup: dict[str, dict[str, object]] = audio_index.get("items", {})  # type: ignore[assignment]
    pages = _iter_pages(root, lang)

    for md_path, html_url, ch_label, is_research in pages:
        if not md_path.is_file():
            continue
        md = md_path.read_text(encoding="utf-8")
        heads = parse_headings_stdlib(md)
        records = heading_records(heads)
        h_spans = _locate_headings_in_md(md, records)

        # 1. Sections (sec)
        for lvl, text, primary, _legacy in records:
            items.append({
                "t": "sec",
                "id": f"{html_url}#{primary}",
                "title": clean_math_preview(text),
                "sub": ch_label,
                "url": f"{html_url}#{primary}",
                "kw": f"h{lvl} {strip_tex_for_search(text)}",
                "ch": ch_label,
            })

        # 2. Numbered display equations (eq) - chapter pages only (matches build_site.py)
        if not is_research:
            for m in re.finditer(r"\$\$([\s\S]*?)\$\$", md):
                formula = m.group(1)
                tag_m = re.search(r"\\tag\{(\d+-\d+)\}", formula)
                if not tag_m:
                    continue
                eq_num = tag_m.group(1)
                hid, htitle = _nearest_heading(m.start(), h_spans)
                clean_htitle = clean_math_preview(htitle) if htitle else ""
                # Preceding context paragraph: slice from full line start so inline TeX is never split mid-token
                slice_start = max(0, m.start() - 480)
                if slice_start > 0:
                    nl_pos = md.rfind("\n", 0, slice_start)
                    slice_start = nl_pos + 1 if nl_pos != -1 else 0
                before = md[slice_start: m.start()].strip().splitlines()
                ctx = ""
                for line in reversed(before):
                    ls = line.strip()
                    if ls and not ls.startswith(("#", "<a ", "|", "```", "$$")):
                        ctx = plain_excerpt(ls, 110)
                        break
                eq_label = f"式 ({eq_num})" if lang == "zh" else f"Eq. ({eq_num})"
                title = f"{eq_label} · {clean_htitle}" if clean_htitle else eq_label
                items.append({
                    "t": "eq",
                    "id": f"eq-{eq_num}",
                    "title": title,
                    "sub": ctx or clean_math_preview(formula)[:120],
                    "url": f"{html_url}#eq-{eq_num}",
                    "kw": f"{eq_num} ({eq_num}) eq-{eq_num} {strip_tex_for_search(formula)[:160]}",
                    "ch": ch_label,
                })

        # 3. Figures (fig)
        for m in re.finditer(r"!\[([^\]]+)\]\(([^)]+\.png)\)", md):
            alt_raw, src = clean_label(m.group(1)), m.group(2)
            alt = clean_math_preview(alt_raw)
            fname = Path(src.split("?")[0]).name
            key = (html_url, fname)
            if key in seen_figs:
                continue
            seen_figs.add(key)
            hid, htitle = _nearest_heading(m.start(), h_spans)
            clean_htitle = clean_math_preview(htitle) if htitle else ""
            fig_m = re.search(r"fig(\d+)", fname, re.I)
            fig_num = fig_m.group(1) if fig_m else ""
            canonical_fname = re.sub(r"_(?:zh|en)(?=\.png$)", "", fname, flags=re.I)
            url = f"{html_url}#{hid}" if hid else html_url
            fig_kw_extra = f" 图{fig_num}" if lang == "zh" else ""
            items.append({
                "t": "fig",
                "id": f"fig-{fig_num}" if fig_num else canonical_fname,
                "title": alt,
                "sub": f"{clean_htitle} · {fname}" if clean_htitle else fname,
                "url": url,
                "kw": f"{fname} fig{fig_num}{fig_kw_extra} figure {fig_num} {strip_tex_for_search(alt_raw)}".strip(),
                "ch": ch_label,
            })

        # 4. Audio samples linked in pages (aud)
        for m in re.finditer(r"\[([^\]]+)\]\(([^)]+\.wav)\)", md):
            label_raw, href = _clean_audio_label(m.group(1)), m.group(2)
            label = clean_math_preview(label_raw)
            norm = _normalize_md_audio_href(href)
            if not norm:
                continue
            key = (html_url, norm)
            if key in seen_auds:
                continue
            seen_auds.add(key)
            hid, htitle = _nearest_heading(m.start(), h_spans)
            clean_htitle = clean_math_preview(htitle) if htitle else ""
            meta = audio_lookup.get(norm, {})
            fs = meta.get("fs")
            ch_n = meta.get("channels")
            dur = meta.get("duration_s")
            grp = meta.get("group", "")
            spec_bits = []
            if fs:
                spec_bits.append(f"{fs} Hz")
            if ch_n:
                spec_bits.append(f"{ch_n}ch")
            if dur:
                spec_bits.append(f"{dur:.2f}s")
            spec = " · ".join(spec_bits)
            sub_parts = [p for p in (clean_htitle, Path(norm).name, spec) if p]
            aud_kw_extra = " 音频" if lang == "zh" else ""
            items.append({
                "t": "aud",
                "id": norm,
                "title": label or Path(norm).name,
                "sub": " · ".join(sub_parts),
                "url": f"{html_url}#{hid}" if hid else html_url,
                "kw": f"{norm} {Path(norm).name} {grp} wav audio{aud_kw_extra} {strip_tex_for_search(label_raw)}".strip(),
                "ch": ch_label,
            })

        # 5. Exercises (ex) - all 360 anchored exercises <a id="eXX-YY">
        if not is_research:
            for m in re.finditer(r'<a\s+id="(e\d{2}-\d{2})"[^>]*>\s*</a>', md):
                ex_anchor = m.group(1)
                ex_code = ex_anchor.upper()
                tail = md[m.end(): m.end() + 900]
                lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
                title_raw = ""
                first_sent = ""
                for ln in lines:
                    if ln.startswith("<a ") or ln.startswith("<!--"):
                        continue
                    if not title_raw:
                        title_raw = clean_label(re.sub(r"^#{1,6}\s+", "", ln))
                    else:
                        if ln.startswith(("#", "```", "|")):
                            continue
                        first_sent = plain_excerpt(ln, 130)
                        break
                title_line = clean_math_preview(title_raw)
                if ex_code not in title_line.upper():
                    title_line = f"{ex_code} · {title_line}" if title_line else ex_code
                items.append({
                    "t": "ex",
                    "id": ex_anchor,
                    "title": title_line,
                    "sub": first_sent or ch_label,
                    "url": f"{html_url}#{ex_anchor}",
                    "kw": f"{ex_code} {ex_anchor} {strip_tex_for_search(title_raw)}",
                    "ch": ch_label,
                })

    # Also ensure any audio files in audio_index not linked on chapter pages (e.g. LOCATA on home) are searchable
    linked_norms = {it["id"] for it in items if it["t"] == "aud"}
    for norm, meta in audio_lookup.items():
        if norm in linked_norms:
            continue
        ch_code = str(meta.get("chapter") or "")
        url = "index.html#demo-listening" if ch_code == "home" else "research/05_exercises_and_audio.html"
        items.append({
            "t": "aud",
            "id": norm,
            "title": str(meta.get("file", norm)),
            "sub": f"{meta.get('group', '')} · {meta.get('fs', '')} Hz · {meta.get('channels', '')}ch · {meta.get('duration_s', '')}s",
            "url": url,
            "kw": f"{norm} {meta.get('group', '')} wav audio",
            "ch": ch_code,
        })

    # 6. Terms, Symbols & Rules from Appendix A (term)
    app_ch = CHAPTERS_ZH[17][1] if lang == "zh" else CHAPTERS_EN[17][1]
    for rule in glossary.get("rules", []):  # type: ignore[union-attr]
        items.append({
            "t": "term",
            "id": f"rule-{rule['id']}",
            "title": clean_math_preview(rule["title"]),
            "sub": plain_excerpt(rule["rule"], 130),
            "url": rule["anchor"],
            "kw": f"{rule['id']} {strip_tex_for_search(rule['rule'])}",
            "ch": app_ch,
        })
    for sym in glossary.get("symbols", []):  # type: ignore[union-attr]
        items.append({
            "t": "term",
            "id": f"sym-{hashlib.sha1(sym['symbol'].encode('utf-8')).hexdigest()[:8]}",
            "title": clean_math_preview(clean_label(sym["symbol"])),
            "sub": clean_math_preview(sym["summary"]),
            "url": sym["anchor"],
            "kw": f"{sym['plain']} {strip_tex_for_search(sym['meaning'])[:80]}",
            "ch": app_ch,
        })
    for term in glossary.get("terms", []):  # type: ignore[union-attr]
        aliases = term.get("aliases") or []
        items.append({
            "t": "term",
            "id": term["id"],
            "title": clean_math_preview(term["term"]),
            "sub": clean_math_preview(term["summary"]),
            "url": term["anchor"],
            "kw": " ".join(aliases) + " " + str(term.get("category", "")),
            "ch": app_ch,
        })

    counts = dict(Counter(item["t"] for item in items))
    return {
        "lang": lang,
        "version": 1,
        "counts": counts,
        "total": len(items),
        "items": items,
    }


# ---------------------------------------------------------------------------
# 4. i18n Loader & Bundler (SSOT: scripts/i18n/{zh,en}.json)
# ---------------------------------------------------------------------------

def _lookup_dotted_str(data: dict[str, object], dotted_path: str) -> str:
    cur: object = data
    for part in dotted_path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise KeyError(f"missing i18n SSOT key path: {dotted_path!r}")
        cur = cur[part]
    if not isinstance(cur, str):
        raise TypeError(f"i18n SSOT key path {dotted_path!r} must resolve to str, got {type(cur).__name__}")
    return cur


def load_i18n(root: Path, lang: str) -> dict[str, object]:
    """Load scripts/i18n/{lang}.json as the single source of truth and derive flat runtime keys."""
    if lang not in ("zh", "en"):
        raise ValueError(f"unsupported i18n language: {lang!r}")
    i18n_path = Path(root) / "scripts" / "i18n" / f"{lang}.json"
    if not i18n_path.is_file():
        raise FileNotFoundError(f"i18n SSOT file not found: {i18n_path}")
    source = json.loads(i18n_path.read_text(encoding="utf-8"))
    if not isinstance(source, dict):
        raise ValueError(f"i18n SSOT root must be a JSON object: {i18n_path}")

    merged: dict[str, object] = {}
    for flat_key, nested_path in RUNTIME_I18N_KEY_MAP.items():
        merged[flat_key] = _lookup_dotted_str(source, nested_path)
    for top_key, val in source.items():
        merged[top_key] = val
    return merged


# ---------------------------------------------------------------------------
# Public Orchestrator
# ---------------------------------------------------------------------------

def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def build_all_site_data(
    root: Path | str = ROOT,
    *,
    out_zh: Path | None = None,
    out_en: Path | None = None,
    dry_run: bool = False,
    check: bool = False,
) -> dict[str, object]:
    """Generate all 4 data outputs for Chinese and English static sites.

    Returns a summary dictionary with entity counts and generated file paths.
    """
    root = Path(root).resolve()
    dest_zh = Path(out_zh) if out_zh is not None else root / "site" / "assets"
    dest_en = Path(out_en) if out_en is not None else root / "site_en" / "assets"

    audio_idx = build_audio_index(root)
    glossary_zh = build_glossary(root, "zh")
    glossary_en = build_glossary(root, "en")
    search_zh = build_search_index(root, "zh", glossary_zh, audio_idx)
    search_en = build_search_index(root, "en", glossary_en, audio_idx)
    i18n_zh = load_i18n(root, "zh")
    i18n_en = load_i18n(root, "en")

    audio_json = _pretty_json(audio_idx)
    audio_js = f"window.__MASP_AUDIO_INDEX__={_safe_js_json(audio_idx)};\n"

    payloads: dict[Path, str] = {
        dest_zh / "search_index_zh.json": _pretty_json(search_zh),
        dest_zh / "search_index_zh.js": f"window.__MASP_SEARCH_INDEX__={_safe_js_json(search_zh)};\n",
        dest_zh / "glossary_zh.json": _pretty_json(glossary_zh),
        dest_zh / "glossary_zh.js": f"window.__MASP_GLOSSARY__={_safe_js_json(glossary_zh)};\n",
        dest_zh / "audio_index.json": audio_json,
        dest_zh / "audio_index.js": audio_js,
        dest_zh / "i18n_zh.js": f"window.__MASP_I18N__={_safe_js_json(i18n_zh)};\n",
        dest_en / "search_index_en.json": _pretty_json(search_en),
        dest_en / "search_index_en.js": f"window.__MASP_SEARCH_INDEX__={_safe_js_json(search_en)};\n",
        dest_en / "glossary_en.json": _pretty_json(glossary_en),
        dest_en / "glossary_en.js": f"window.__MASP_GLOSSARY__={_safe_js_json(glossary_en)};\n",
        dest_en / "audio_index.json": audio_json,
        dest_en / "audio_index.js": audio_js,
        dest_en / "i18n_en.js": f"window.__MASP_I18N__={_safe_js_json(i18n_en)};\n",
    }

    mismatches: list[str] = []
    if check:
        for path, expected_content in payloads.items():
            if not path.is_file():
                mismatches.append(f"missing: {path}")
            elif path.read_text(encoding="utf-8") != expected_content:
                mismatches.append(f"stale: {path}")
        if mismatches:
            raise ValueError("站点数据资产与当前源不一致：\n" + "\n".join(mismatches))
    elif not dry_run:
        for path, content in payloads.items():
            _atomic_write(path, content)

    return {
        "dry_run": dry_run,
        "check": check,
        "audio": {
            "manifests": audio_idx["manifest_count"],
            "tracks": audio_idx["count"],
        },
        "glossary": {
            "zh": {
                "categories": len(glossary_zh["categories"]),  # type: ignore[arg-type]
                "rules": len(glossary_zh["rules"]),  # type: ignore[arg-type]
                "symbols": len(glossary_zh["symbols"]),  # type: ignore[arg-type]
                "terms": len(glossary_zh["terms"]),  # type: ignore[arg-type]
            },
            "en": {
                "categories": len(glossary_en["categories"]),  # type: ignore[arg-type]
                "rules": len(glossary_en["rules"]),  # type: ignore[arg-type]
                "symbols": len(glossary_en["symbols"]),  # type: ignore[arg-type]
                "terms": len(glossary_en["terms"]),  # type: ignore[arg-type]
            },
        },
        "search": {
            "zh": {"total": search_zh["total"], "counts": search_zh["counts"]},
            "en": {"total": search_en["total"], "counts": search_en["counts"]},
        },
        "i18n": {"zh_keys": len(i18n_zh), "en_keys": len(i18n_en)},
        "files_count": len(payloads),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build interactive static-site data payloads.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root directory")
    parser.add_argument("--out-zh", type=Path, default=None, help="Override ZH assets output dir")
    parser.add_argument("--out-en", type=Path, default=None, help="Override EN assets output dir")
    parser.add_argument("--dry-run", action="store_true", help="Compute data and print stats without writing files")
    parser.add_argument("--check", action="store_true", help="Verify existing generated files match current sources")
    args = parser.parse_args(argv)

    summary = build_all_site_data(
        args.root,
        out_zh=args.out_zh,
        out_en=args.out_en,
        dry_run=args.dry_run,
        check=args.check,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
