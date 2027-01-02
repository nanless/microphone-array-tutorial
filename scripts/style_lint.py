#!/usr/bin/env python3
"""Read-only editorial & pedagogical style linter for tutorial Markdown chapters.

Usage (from repository root):
    .venv/bin/python scripts/style_lint.py                     # scan chapters/*.md
    .venv/bin/python scripts/style_lint.py --en                # scan chapters_en/*.md
    .venv/bin/python scripts/style_lint.py --strict            # fail on soft warnings too
    .venv/bin/python scripts/style_lint.py --verbose           # show per-line soft warnings
    .venv/bin/python scripts/style_lint.py --layer1-audit      # audit Layer 2/3 leaks in visible prose
    .venv/bin/python scripts/style_lint.py --max-no-fig-gap 400 # report long figure-free spans
    .venv/bin/python scripts/style_lint.py --figures-audit     # audit figure generator scripts
    .venv/bin/python scripts/style_lint.py --symbol-audit      # audit N1-N10 symbol charter & hardcoded PDF pages
    .venv/bin/python scripts/style_lint.py --citation-audit    # read-only arXiv/DOI/URL-parity citation audit
    .venv/bin/python scripts/style_lint.py --link-audit        # audit bare cross-layer deep links missing #anchor
    .venv/bin/python scripts/style_lint.py chapters/06_aec.md  # scan specific files
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from scripts.build_markdown_helpers import code_block_ranges
except ModuleNotFoundError:
    try:
        from build_markdown_helpers import code_block_ranges
    except ModuleNotFoundError:
        code_block_ranges = None  # type: ignore[assignment]

try:
    from scripts.heading_aliases import site_heading_aliases
except ModuleNotFoundError:
    try:
        from heading_aliases import site_heading_aliases
    except ModuleNotFoundError:
        site_heading_aliases = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Hard-fail patterns (exit code 1 if any match is found)
# ---------------------------------------------------------------------------
URL_RE = re.compile(r"https?://[^\s)>\]\"'`]+")
RAW_GIT_SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")
AUTO_HASH_LINK_RE = re.compile(r"#sec-u-[0-9a-f]+")
RAW_PY_MATRIX_RE = re.compile(r"\[\[\s*-?\d")
INTERNAL_RESEARCH_TAG_RE = re.compile(
    r"\[(?:[^\]\n]*研究[^\]\n]*[NI]\d+|研究 [NI]\d+)\]"
)
LAYER3_HARNESS_RE = re.compile(
    r"\bPCG64\b|STATE\.npz|test_codes_|10\^\{-?2\d\d\}"
)
CALQUE_CONTROL_RE = re.compile(
    r"(?:该|本|双窗|零平滑)控制(?![系器路环率制])"
)
GIT_HISTORY_HEADING_RE = re.compile(r"新练习的实现边界")
EN_CIRCLED_NUM_RE = re.compile(
    r"[\u2460-\u2473\u2474-\u2487\u2488-\u249b\u2776-\u277f\u3220-\u3229]"
)
EN_RESIDUAL_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]+")
EN_LANGUAGE_BAR_SKIP_LINES = 5
DETAILS_TAG_EVENT_RE = re.compile(r"<details\b[^>]*>|</details\s*>", re.IGNORECASE)
LATEX_TAG_RE = re.compile(r"\\tag\{[^}\n]+\}")


# ---------------------------------------------------------------------------
# Soft-warning patterns
# ---------------------------------------------------------------------------
NESTED_PAREN_RE = re.compile(r"（[^（）]*（[^（）]*）[^（）]*）")
SPEEDRUN_JUMP_RE = re.compile(
    r"(?:立得|即得|两行(?:证明|即)|一步(?:即|算出|化简|导出)|显然|易得|当场拆穿)"
)
ALARMIST_PROHIBITION_RE = re.compile(r"(?:绝不能|决不能|严禁|切勿|千万不要)")
EN_SPEEDRUN_JUMP_RE = re.compile(
    r"\b(?:obviously|trivially|it\s+follows\s+immediately)\b"
    r"|(?:^|[.!?]\s+|\n\s*)clearly\b"
    r"|\bclearly\s+(?:follows|implies|yields|shows|gives|holds|reduces|simplifies)\b",
    re.IGNORECASE,
)
EN_ALARMIST_PROHIBITION_RE = re.compile(
    r"\b(?:strictly\s+forbidden|never\s+ever|must\s+never)\b",
    re.IGNORECASE,
)
EN_CHINGLISH_CLICHE_RE = re.compile(
    r"\b(?:"
    r"it\s+is\s+worth\s+noting\s+that"
    r"|it\s+should\s+be\s+noted\s+that"
    r"|as\s+shown\s+in\s+the\s+(?:figure\s+above|above\s+figure|table\s+above)"
    r"|plays?\s+an?\s+(?:important|crucial|vital|key)\s+role"
    r"|with\s+the\s+(?:rapid|continuous)\s+development"
    r"|concretely"
    r"|correspondingly"
    r"|note\s+specifically\s+that"
    r"|aforementioned"
    r")\b",
    re.IGNORECASE,
)
EN_TERM_DRIFT_RE = re.compile(
    r"\b(?:"
    r"protection\s+delay"
    r"|key\s+answer\s+points"
    r"|worked\s+calculation"
    r"|sub-bands?"
    r"|sample\s+rate\s+offsets?"
    r"|cancelers?"
    r")\b",
    re.IGNORECASE,
)
EN_ANSWER_LABEL_RE = re.compile(
    r"(?:^|\n)[ \t]*(?:(?:[-*+]|[0-9]+[.)]|>)[ \t]+)*"
    r"(?:\*\*[ \t]*(Answer|Solution|Key Answer Points|Reference Answer|Key Points|"
    r"Answer Outline|Solution Outline|Model Answer|Worked Calculation|"
    r"Suggested Answer|Sample Answer|Answer Key)[ \t]*[:.]?[ \t]*\*\*"
    r"|<summary>[ \t]*(Answer|Solution|Key Answer Points|Reference Answer|Key Points|"
    r"Answer Outline|Solution Outline|Model Answer|Worked Calculation|"
    r"Suggested Answer|Sample Answer|Answer Key)[ \t]*[:.]?[ \t]*</summary>)",
    re.IGNORECASE,
)
EN_SAFE_INNER_PAREN_RE = re.compile(
    r"(?:Eqs?\.|Figs?\.|Figures?|Tables?|Tabs?\.|Secs?\.|Apps?\.|Chs?\.)\s*[A-Za-z0-9._-]*\s*\([A-Za-z0-9._-]+\)"
    r"|\b(?:SO|SE|SU|GL|SL|O|U)\(\d+\)"
    r"|\b\d+\(\d+[A-Za-z]?\)"
    r"|\b[A-Za-z_][A-Za-z0-9_]*\([^()\n]{1,20}\)"
    r"|\([a-z0-9]\)"
    r"|\(\d+-\d+\)"
)
EN_NESTED_PAREN_RE = re.compile(r"\([^()\n]*\([^()\n]*\)[^()\n]*\)")
EN_ABBR_RE = re.compile(
    r"\b(?:e\.g\.|i\.e\.|et\s+al\.|Eqs?\.|Figs?\.|Secs?\.|Tabs?\.|Apps?\.|Chs?\.|"
    r"approx\.|resp\.|cf\.|vs\.|Dr\.|Mr\.|Ms\.|Prof\.|No\.|Vol\.|pp\.)",
    re.IGNORECASE,
)
EN_DECIMAL_RE = re.compile(r"\b\d+(?:\.\d+)+\b")
FOUR_DIGIT_YEAR_RE = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")

# ---------------------------------------------------------------------------
# Layer 1 leak audit patterns (visible prose, outside fenced code / refs)
# ---------------------------------------------------------------------------
LAYER1_CI_SCRIPT_RE = re.compile(
    r"\b(?:style_lint|run_portable_ci|quality_check(?:_en)?|"
    r"build_(?:site|pdf)(?:_en)?|make_[a-z0-9_]*figures(?:_en)?|"
    r"language_bars|frontend_check)\.py\b"
)
LAYER1_MANIFEST_LOCK_RE = re.compile(
    r"\b(?:MANIFEST\.json|SOURCES\.lock\.json|ARCHIVE_SOURCES\.lock\.json|"
    r"[A-Za-z0-9_.-]*STATUS\.json|chapter_numbering\.json|legacy_sequential_anchors\.json)\b"
)
LAYER1_FIGURE_JSON_RE = re.compile(
    r"\b(?:figure\d+_[A-Za-z0-9_]+\.json|figure_en_translations\.json)\b"
)
LAYER1_CODE_FILENAME_RE = re.compile(
    r"(?<![A-Za-z0-9_/.-])(?:"
    r"test_codes_[A-Za-z0-9_-]*(?:\.py)?"
    r"|test_micro_toys_[A-Za-z0-9_-]*(?:\.py)?"
    r"|(?:test|audit|check)_[A-Za-z0-9_-]+\.py"
    r"|build_(?:site_data|labs|markdown_helpers)[A-Za-z0-9_-]*\.py"
    r"|export_portable\.py"
    r"|make_real_audio_clinic\.py"
    r"|fetch_real_audio_sources\.py"
    r"|prepare_(?:real_recordings|locata)\.py"
    r"|redraw_room_results\.py"
    r"|chapter_(?:anchors|identity)\.py"
    r"|heading_aliases\.py"
    r"|code_layout\.py"
    r"|figure_report_contracts\.py"
    r"|portable_figure_report_checks\.py"
    r"|publication_dependencies_en\.py"
    r"|pdf_input_identity\.py"
    r"|serve_site\.py"
    r"|plot_style\.py"
    r"|(?:concept|pedagogy|v2_intuition)_figures_part\d+\.py"
    r")\b"
)

# ---------------------------------------------------------------------------
# Figure-gap & figure-script audit patterns
# ---------------------------------------------------------------------------
EXERCISE_SECTION_HEADING_RE = re.compile(
    r"^###\s+\d+\.\d+\s+.*(?:练习|习题|\bExercises\b)",
    re.IGNORECASE,
)
FIGURE_MARKDOWN_RE = re.compile(r"!\[[^\]]*\]\([^)]+\)|<(?:img|figure|svg)\b", re.IGNORECASE)
FIG_AUDIT_PCM_RE = re.compile(
    r"实际\s*PCM|实测\s*PCM|未量化总误差|\bE_PCM\b|28800\s*点|题设组成区间"
)
FIG_AUDIT_EXERCISE_RE = re.compile(r"\bE\d{2}-\d{2}\b")
FIG_AUDIT_TITLE_PREFIX_RE = re.compile(r"图\s*\d+")
FIG_AUDIT_MIN_FONTSIZE = 8.5
FIG_AUDIT_PURE_ARROWSTYLE_RE = re.compile(r"^(?:<\|?|-|\[|\])?-+>?\|?$")
FIG_AUDIT_FONTSIZE_FALLBACK_RE = re.compile(r"\bfontsize\s*=\s*(\d+(?:\.\d+)?)")
FIG_AUDIT_POS_EXP_RE = re.compile(
    r"\b(?:np\.|numpy\.|c?math\.)?exp\(\s*(?:\+\s*)?(?:1j\s*\*|(?![-\s])[^)\n]*\*\s*1j\b)"
    r"|e\^\{\s*\+\s*(?:\\mathrm\{j\}|j)\b"
    r"|e\^\{\s*(?:\\mathrm\{j\}|j)\s*(?:\\omega|2\\pi|k|\\phi|\\theta|\\tau)"
)
FIG_AUDIT_NEG_EXP_RE = re.compile(
    r"\b(?:np\.|numpy\.|c?math\.)?exp\(\s*-\s*(?:1j\s*\*|[^)\n]*\*\s*1j\b)"
    r"|e\^\{\s*-\s*(?:\\mathrm\{j\}|j)\b"
)

# ---------------------------------------------------------------------------
# N1-N10 Symbol charter audit patterns (--symbol-audit)
# ---------------------------------------------------------------------------
SYMBOL_BARE_EPSILON_RE = re.compile(r"\\epsilon(?![A-Za-z])")
SYMBOL_MATH_COLOR_RE = re.compile(r"\\(?:text)?color\s*\{[^}\n]*\}")
SYMBOL_MATH_SPAN_RE = re.compile(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$|(?<!\\)\$(?!\$)([^\n$]+?)(?<!\\)\$", re.S)
SYMBOL_STFT_SPLIT_RE = re.compile(
    r"(?<![A-Za-z0-9_\\])"
    r"(?:\\(?:hat|tilde|bar|vec|mathbf|boldsymbol|lambda|Lambda|phi|Phi|psi|Psi)\s*(?:\{[^}\n]+\})?|"
    r"[A-Za-z](?:_[A-Za-z0-9{}]+)?)"
    r"\s*[\(\[]\s*(?:n\s*,\s*f|k\s*,\s*m)\s*[\)\]]"
)
SYMBOL_HARDCODED_PDF_PAGES_RE = re.compile(
    r"(?<!\d)(?:1,?667|1,?889)\s*(?:页|pages?\b)"
    r"|(?<!\d)\d{1,2},\d{3}\s*(?:页|pages?\b)"
    r"|(?:PDF|合订本|全书|monograph)[^。\n.!?]{0,30}\b\d{3,4}\s*(?:页|pages?\b)"
    r"|\b\d{3,4}[-\s]*(?:页|pages?)\s*(?:PDF|合订本|monograph)",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Read-only external citation audit patterns (--citation-audit)
# ---------------------------------------------------------------------------
ARXIV_URL_RE = re.compile(
    r"https?://(?:www\.)?arxiv\.org/(?:abs|pdf|html)/([^\s)\]>\"'`]+)",
    re.IGNORECASE,
)
DOI_URL_OR_TAG_RE = re.compile(
    r"(?:https?://(?:dx\.)?doi\.org/|(?<![A-Za-z0-9_])doi:\s*)([^\s)\]>\"'`]+)",
    re.IGNORECASE,
)
DOI_VALID_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9<>+]+$")
CJK_OR_FULLWIDTH_RE = re.compile(r"[\u3000-\u303f\uff00-\uffef\u4e00-\u9fff]")

# ---------------------------------------------------------------------------
# Cross-layer bare deep-link & anchor verification patterns (--link-audit)
# ---------------------------------------------------------------------------
INLINE_CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.S)
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CROSS_LAYER_DEEP_LINK_RE = re.compile(
    r"(?:^|/)(?:"
    r"deep-dives(?:_en)?/(?:math-toolbox\.md|[^/#?\s]*-advanced[^/#?\s]*\.md)"
    r"|solutions(?:_en)?/exercises/ch\d{2}\.md"
    r")$",
    re.IGNORECASE,
)
CROSS_LAYER_ANCHOR_TARGET_RE = re.compile(
    r"(?:^|/)(?:deep-dives(?:_en)?|ecosystem)/[^/#?\s]+\.md$",
    re.IGNORECASE,
)
HTML_TAG_WITH_ATTRS_RE = re.compile(r"<[A-Za-z][A-Za-z0-9:-]*\b[^>]*>", re.S)
HTML_ANCHOR_ATTR_RE = re.compile(r"""\b(?:id|name)\s*=\s*(?:"([^"]+)"|'([^']+)')""", re.IGNORECASE)
EXERCISE_HINT_LINE_RE = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+)?(?:\*\*)?\s*(?:思考切入点|Starting\s+(?:angle|hint))\s*(?:\*\*)?\s*[:：]\s*(.+?)\s*$",
    re.IGNORECASE,
)
DUPLICATE_HINT_THRESHOLD = 3

PROSE_CHAR_LIMIT = 650
EN_PROSE_WORD_LIMIT = 240
EN_SINGLE_SENTENCE_PARA_WORD_LIMIT = 120
EN_SINGLE_SENTENCE_WORD_LIMIT = 80
EN_INLINE_ATOM = re.compile(r"(?<!\\)\$(\$?)(?!\$).*?(?<!\\)\$\1(?!\$)|(`+).*?\2", re.S)
_INLINE_MATH_STRIP_RE = re.compile(
    r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)"
    r"|(?<!\\)\$\$.*?(?<!\\)(?:\\\\)*\$\$"
    r"|(?<!\\)\$(?!\$)(?:\\.|[^$\\])+?(?<!\\)\$",
    re.S,
)
EN_WORD = re.compile(r"[A-Za-z0-9]+(?:[’'-][A-Za-z0-9]+)*")
PAREN_CHAR_LIMIT = 60
SURVEY_WALL_CHAR_LIMIT = 500
SURVEY_WALL_MIN_YEARS = 5

# Reference/bibliography heading matcher (skips reference lists during scan)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
REF_HEADING_RE = re.compile(
    r"(?:延伸阅读|原始资料与延伸阅读|参考文献|核心文献|参考资料|"
    r"Further Reading|Primary References|Bibliography|\bReferences\s*$|"
    r"Signal Processing References)",
    re.IGNORECASE,
)

FENCE_OPEN_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    detail: str


@dataclass
class FileReport:
    path: str
    hard_fails: list[Finding] = field(default_factory=list)
    soft_warnings: list[Finding] = field(default_factory=list)
    soft_counts: dict[str, int] = field(
        default_factory=lambda: {
            "long_para": 0,
            "long_paren": 0,
            "nested_paren": 0,
            "speedrun": 0,
            "alarmist": 0,
            "survey_wall": 0,
            "en_long_sentence": 0,
            "en_cliche": 0,
            "en_term_drift": 0,
            "en_answer_label_mix": 0,
            "duplicate_hint": 0,
        }
    )


@dataclass
class NoFigGapReport:
    path: str
    body_lines: int
    figure_count: int
    max_gap: int
    gap_start_line: int
    gap_end_line: int


@dataclass
class FigureAuditReport:
    path: str
    pcm_findings: list[Finding] = field(default_factory=list)
    exercise_findings: list[Finding] = field(default_factory=list)
    title_prefix_findings: list[Finding] = field(default_factory=list)
    small_fontsize_findings: list[Finding] = field(default_factory=list)
    ascii_arrow_findings: list[Finding] = field(default_factory=list)
    mixed_exp_findings: list[Finding] = field(default_factory=list)


def _fallback_fence_ranges(text: str) -> list[tuple[int, int]]:
    """Fallback fenced code block finder preserving exact byte/char offsets."""
    ranges: list[tuple[int, int]] = []
    pos = 0
    in_fence = False
    fence_char = ""
    fence_len = 0
    block_start = 0

    for line in text.splitlines(keepends=True):
        line_end = pos + len(line)
        stripped = line.rstrip("\r\n")
        if not in_fence:
            m = FENCE_OPEN_RE.match(stripped)
            if m:
                marker = m.group(1)
                if marker[0] == "~" or "`" not in stripped[m.end():]:
                    in_fence = True
                    fence_char = marker[0]
                    fence_len = len(marker)
                    block_start = pos
        else:
            close_re = re.compile(
                rf"^[ \t]{{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*$"
            )
            if close_re.match(stripped):
                ranges.append((block_start, line_end))
                in_fence = False
        pos = line_end

    if in_fence:
        ranges.append((block_start, len(text)))
    return ranges


def mask_fenced_code(text: str) -> str:
    """Replace fenced code blocks with spaces while preserving line numbers."""
    ranges = (
        code_block_ranges(text)
        if code_block_ranges is not None
        else _fallback_fence_ranges(text)
    )
    if not ranges:
        return text
    chars = list(text)
    for start, end in ranges:
        for i in range(start, end):
            if chars[i] not in ("\n", "\r"):
                chars[i] = " "
    return "".join(chars)


def mask_reference_sections(text: str) -> str:
    """Replace reference / further-reading sections with spaces, preserving lines."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    ref_level: int | None = None

    for line in lines:
        stripped = line.rstrip("\r\n")
        m = HEADING_RE.match(stripped)
        if m:
            level = len(m.group(1))
            title = m.group(2)
            if ref_level is not None and level <= ref_level:
                ref_level = None
            if ref_level is None and REF_HEADING_RE.search(title):
                ref_level = level
        if ref_level is not None:
            ending = line[len(stripped):]
            out.append(" " * len(stripped) + ending)
        else:
            out.append(line)
    return "".join(out)


def _line_number_at(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _strip_link_targets(text: str) -> str:
    """Keep visible link/image labels while dropping URLs for length metrics."""
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = URL_RE.sub("", text)
    return text


def _strip_inline_math(text: str) -> str:
    """Replace inline ($...$) and display ($$...$$) LaTeX spans with a compact 2-char/1-word token.

    Preserves inline code spans so literal '$' inside backticks cannot pair with real math.
    Uses a neutral non-abbreviation token ('fm') so sentence splitting never confuses it with 'Eq.'.
    """
    def _repl(m: re.Match[str]) -> str:
        if m.group(1) is not None:
            return m.group(0)
        return "fm"

    return _INLINE_MATH_STRIP_RE.sub(_repl, text)


def _is_prose_paragraph(block: str) -> bool:
    """Return True if block is plain prose (not heading/list/table/quote/math/html)."""
    lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
    if not lines:
        return False
    first = lines[0]
    if re.match(r"^(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||```|~~~|\$\$|<|!\[|🌐|---+$|\*\*\*+$)", first):
        return False
    if all(ln.startswith("|") for ln in lines):
        return False
    if len(lines) >= 2 and re.match(r"^\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?$", lines[1]):
        return False
    # Exclude standalone block-math-only paragraphs
    joined = " ".join(lines)
    if joined.startswith("$$") and joined.endswith("$$"):
        return False
    return True


def _iter_blocks(text: str):
    """Yield (start_offset, block_text) for blank-line-separated blocks."""
    pos = 0
    for match in re.finditer(r"(?:\r?\n[ \t]*){2,}", text):
        block = text[pos : match.start()]
        if block.strip():
            yield pos, block
        pos = match.end()
    if pos < len(text) and text[pos:].strip():
        yield pos, text[pos:]


def _iter_fullwidth_parentheticals(block: str):
    """Yield (start_in_block, inner_text) for balanced fullwidth （...） spans."""
    stack: list[int] = []
    for idx, ch in enumerate(block):
        if ch == "（":
            stack.append(idx)
        elif ch == "）" and stack:
            start = stack.pop()
            yield start, block[start + 1 : idx]


def _compact_snippet(text: str, limit: int = 72) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    return clean if len(clean) <= limit else clean[: limit - 1] + "…"


def _mask_preserving_newlines(text: str, pattern: re.Pattern[str]) -> str:
    """Replace regex matches with spaces while keeping exact line numbers."""
    def _repl(m: re.Match[str]) -> str:
        return "".join(ch if ch in ("\n", "\r") else " " for ch in m.group(0))

    return pattern.sub(_repl, text)


def english_paragraph_length(visible: str) -> tuple[int, int]:
    """Count a formula or code span as one reading unit; ignore dots in common abbreviations."""
    prose = _strip_inline_math(visible)
    prose = EN_INLINE_ATOM.sub(" item ", prose)
    words = len(EN_WORD.findall(prose))
    prose = EN_DECIMAL_RE.sub("num", prose)
    prose = EN_ABBR_RE.sub(lambda m: m.group(0).replace(".", ""), prose)
    sentences = sum(bool(part.strip()) for part in re.split(r"[.!?]+(?=\s|$)", prose))
    return words, sentences


def _split_en_sentences(visible: str) -> list[tuple[int, str]]:
    """Split English visible text into (word_count, raw_sentence) pairs, protecting abbreviations and decimals."""
    # Remove standalone display math and replace inline math/code spans with one neutral word
    prose = _strip_inline_math(visible)
    prose = EN_INLINE_ATOM.sub(" item ", prose)
    # Protect decimal numbers (e.g., 3.14, 1.2.3) and academic abbreviations from sentence splitting
    prose = EN_DECIMAL_RE.sub("num", prose)
    prose = EN_ABBR_RE.sub(lambda m: m.group(0).replace(".", ""), prose)
    results: list[tuple[int, str]] = []
    for part in re.split(r"[.!?]+(?=\s|$)", prose):
        part = part.strip()
        if not part:
            continue
        count = len(EN_WORD.findall(part))
        if count > 0:
            results.append((count, part))
    return results


def english_max_sentence_words(visible: str) -> int:
    """Return the maximum word count of any single sentence in an English text unit."""
    sents = _split_en_sentences(visible)
    return max((cnt for cnt, _ in sents), default=0)


_LIST_ITEM_START_RE = re.compile(r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)")
_BLOCKQUOTE_PREFIX_RE = re.compile(r"^[ \t]*>[ \t]?")
_NON_SENTENCE_BLOCK_RE = re.compile(
    r"^(?:#{1,6}\s|\||```|~~~|\$\$|<|!\[|🌐|---+$|\*\*\*+$)"
)


def _iter_en_sentence_units(block: str, block_line: int) -> list[tuple[int, str]]:
    """Yield (line_no, visible_text) units for English sentence-length checks.

    Covers plain prose paragraphs, list items (bulleted & numbered), and blockquotes,
    while skipping headings, tables, standalone block math, HTML tags, and image-only lines.
    """
    raw_lines = block.splitlines()
    non_empty = [(idx, ln) for idx, ln in enumerate(raw_lines) if ln.strip()]
    if not non_empty:
        return []

    first_stripped = non_empty[0][1].strip()
    if _NON_SENTENCE_BLOCK_RE.match(first_stripped):
        return []
    if all(ln.strip().startswith("|") for _, ln in non_empty):
        return []
    if len(non_empty) >= 2 and re.match(
        r"^\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?$", non_empty[1][1].strip()
    ):
        return []

    # Strip blockquote markers if this is a blockquote block
    is_quote = first_stripped.startswith(">")
    if is_quote:
        unquoted_lines: list[tuple[int, str]] = []
        for idx, ln in enumerate(raw_lines):
            cleaned = _BLOCKQUOTE_PREFIX_RE.sub("", ln)
            unquoted_lines.append((idx, cleaned))
        # Filter out pure table/heading/math inside blockquote
        quote_non_empty = [(idx, ln) for idx, ln in unquoted_lines if ln.strip()]
        if not quote_non_empty:
            return []
        q_first = quote_non_empty[0][1].strip()
        if _NON_SENTENCE_BLOCK_RE.match(q_first):
            return []
        lines_to_parse = unquoted_lines
    else:
        lines_to_parse = list(enumerate(raw_lines))

    # Split into individual list items if any line starts a list item
    has_list = any(_LIST_ITEM_START_RE.match(ln) for _, ln in lines_to_parse if ln.strip())
    if has_list:
        units: list[tuple[int, str]] = []
        cur_line: int | None = None
        cur_parts: list[str] = []
        for idx, ln in lines_to_parse:
            if not ln.strip():
                continue
            m = _LIST_ITEM_START_RE.match(ln)
            if m:
                if cur_parts and cur_line is not None:
                    vis = re.sub(r"\s+", " ", _strip_link_targets(" ".join(cur_parts))).strip()
                    if vis and not (vis.startswith("$$") and vis.endswith("$$")):
                        units.append((cur_line, vis))
                cur_line = block_line + idx
                cur_parts = [ln[m.end():].strip()]
            else:
                if cur_line is None:
                    cur_line = block_line + idx
                cur_parts.append(ln.strip())
        if cur_parts and cur_line is not None:
            vis = re.sub(r"\s+", " ", _strip_link_targets(" ".join(cur_parts))).strip()
            if vis and not (vis.startswith("$$") and vis.endswith("$$")):
                units.append((cur_line, vis))
        return units

    joined = " ".join(ln.strip() for _, ln in lines_to_parse if ln.strip())
    if joined.startswith("$$") and joined.endswith("$$"):
        return []
    vis = re.sub(r"\s+", " ", _strip_link_targets(joined)).strip()
    if not vis:
        return []
    start_offset = next((idx for idx, ln in lines_to_parse if ln.strip()), 0)
    return [(block_line + start_offset, vis)]


def audit_details_tag_guard(text: str, display_path: str) -> list[Finding]:
    """Hard-fail gate: forbid numbered \\tag{...} equations inside <details>...</details> blocks."""
    no_fences = mask_fenced_code(text)
    no_comments = _mask_preserving_newlines(no_fences, re.compile(r"<!--.*?-->", re.S))
    masked = _mask_preserving_newlines(no_comments, INLINE_CODE_SPAN_RE)

    spans: list[tuple[int, int]] = []
    depth = 0
    block_start = 0
    for m in DETAILS_TAG_EVENT_RE.finditer(masked):
        if m.group(0).lower().startswith("</"):
            if depth > 0:
                depth -= 1
                if depth == 0:
                    spans.append((block_start, m.start()))
        else:
            if depth == 0:
                block_start = m.end()
            depth += 1
    if depth > 0:
        spans.append((block_start, len(masked)))

    findings: list[Finding] = []
    for span_start, span_end in spans:
        segment = masked[span_start:span_end]
        for tag_m in LATEX_TAG_RE.finditer(segment):
            line_no = _line_number_at(masked, span_start + tag_m.start())
            findings.append(
                Finding(
                    display_path,
                    line_no,
                    "details_tag_guard",
                    f"{tag_m.group(0)} inside <details> block",
                )
            )
    findings.sort(key=lambda item: (item.line, item.detail))
    return findings


def audit_hint_dedup(text: str, display_path: str) -> list[Finding]:
    """Soft warning: flag identical exercise starting hints repeated >= 3 times in one file."""
    no_fences = mask_fenced_code(text)
    hint_lines: dict[str, list[int]] = defaultdict(list)
    for line_no, raw_line in enumerate(no_fences.splitlines(), start=1):
        m = EXERCISE_HINT_LINE_RE.match(raw_line)
        if not m:
            continue
        norm_hint = re.sub(r"\s+", " ", m.group(1)).strip()
        if norm_hint:
            hint_lines[norm_hint].append(line_no)

    findings: list[Finding] = []
    for hint_text, lines in hint_lines.items():
        if len(lines) >= DUPLICATE_HINT_THRESHOLD:
            line_list = ", ".join(str(ln) for ln in lines)
            findings.append(
                Finding(
                    display_path,
                    lines[0],
                    "duplicate_hint",
                    f"repeated {len(lines)}x (lines {line_list}): {_compact_snippet(hint_text, 56)}",
                )
            )
    findings.sort(key=lambda item: (item.line, item.detail))
    return findings


def lint_text(text: str, display_path: str, *, english: bool = False) -> FileReport:
    report = FileReport(path=display_path)
    no_fences = mask_fenced_code(text)
    body = mask_reference_sections(no_fences)

    # ------------------------------------------------------------------
    # Hard-fail checks (run on non-fenced, non-reference content)
    # ------------------------------------------------------------------
    report.hard_fails.extend(audit_details_tag_guard(no_fences, display_path))

    body_no_urls = URL_RE.sub(lambda m: " " * len(m.group(0)), body)
    for m in RAW_GIT_SHA_RE.finditer(body_no_urls):
        report.hard_fails.append(
            Finding(display_path, _line_number_at(body, m.start()), "raw_git_sha", m.group(0))
        )

    hard_patterns = (
        ("auto_hash_link", AUTO_HASH_LINK_RE),
        ("raw_py_matrix", RAW_PY_MATRIX_RE),
        ("internal_research_tag", INTERNAL_RESEARCH_TAG_RE),
        ("layer3_harness_leak", LAYER3_HARNESS_RE),
        ("calque_control", CALQUE_CONTROL_RE),
        ("git_history_heading", GIT_HISTORY_HEADING_RE),
    )
    for rule_name, pattern in hard_patterns:
        for m in pattern.finditer(body):
            line_no = _line_number_at(body, m.start())
            report.hard_fails.append(
                Finding(display_path, line_no, rule_name, _compact_snippet(m.group(0)))
            )

    # English hard-fail gates (run across all non-fenced text, closing false-green blind spots)
    if english:
        raw_lines = text.splitlines()
        for line_no, line in enumerate(no_fences.splitlines(), start=1):
            ctx = _compact_snippet(raw_lines[line_no - 1], 72) if line_no <= len(raw_lines) else ""
            for m in EN_CIRCLED_NUM_RE.finditer(line):
                report.hard_fails.append(
                    Finding(display_path, line_no, "en_circled_num", f"{m.group(0)} | {ctx}")
                )
            if line_no > EN_LANGUAGE_BAR_SKIP_LINES:
                line_no_urls = URL_RE.sub(lambda u: " " * len(u.group(0)), line)
                for m in EN_RESIDUAL_CJK_RE.finditer(line_no_urls):
                    report.hard_fails.append(
                        Finding(display_path, line_no, "en_residual_cjk", f"{m.group(0)} | {ctx}")
                    )

    # ------------------------------------------------------------------
    # Soft-warning metrics (run on non-fenced, non-reference content)
    # ------------------------------------------------------------------
    for block_start, block in _iter_blocks(body):
        block_line = _line_number_at(body, block_start)
        is_prose = _is_prose_paragraph(block)
        visible = re.sub(r"\s+", " ", _strip_link_targets(block)).strip()

        if is_prose:
            visible_no_math = _strip_inline_math(visible)
            if english:
                words, sentences = english_paragraph_length(visible)
                long_paragraph = (
                    words > EN_PROSE_WORD_LIMIT
                    or (words > EN_SINGLE_SENTENCE_PARA_WORD_LIMIT and sentences == 1)
                )
                length_detail = f"{words} words, {sentences} sentence(s)"
            else:
                long_paragraph = len(visible_no_math) > PROSE_CHAR_LIMIT
                length_detail = f"{len(visible_no_math)} chars"
            if long_paragraph:
                report.soft_counts["long_para"] += 1
                report.soft_warnings.append(
                    Finding(
                        display_path,
                        block_line,
                        "long_para",
                        f"{length_detail}: {_compact_snippet(visible, 56)}",
                    )
                )
            years = FOUR_DIGIT_YEAR_RE.findall(visible)
            if len(visible_no_math) > SURVEY_WALL_CHAR_LIMIT and len(years) >= SURVEY_WALL_MIN_YEARS:
                report.soft_counts["survey_wall"] += 1
                report.soft_warnings.append(
                    Finding(
                        display_path,
                        block_line,
                        "survey_wall",
                        f"{len(visible_no_math)} chars, {len(years)} years ({', '.join(years[:5])})",
                    )
                )

        # Independent English single-sentence length gate (> EN_SINGLE_SENTENCE_WORD_LIMIT), covering prose, lists & quotes
        if english:
            for unit_line, unit_vis in _iter_en_sentence_units(block, block_line):
                for sent_words, sent_text in _split_en_sentences(unit_vis):
                    if sent_words > EN_SINGLE_SENTENCE_WORD_LIMIT:
                        report.soft_counts["en_long_sentence"] += 1
                        report.soft_warnings.append(
                            Finding(
                                display_path,
                                unit_line,
                                "en_long_sentence",
                                f"{sent_words} words (>{EN_SINGLE_SENTENCE_WORD_LIMIT}): "
                                f"{_compact_snippet(sent_text, 56)}",
                            )
                        )

        # Balanced fullwidth parentheticals > 60 chars
        for rel_start, inner in _iter_fullwidth_parentheticals(block):
            visible_inner = re.sub(r"\s+", " ", _strip_link_targets(inner)).strip()
            visible_inner_no_math = _strip_inline_math(visible_inner)
            if len(visible_inner_no_math) > PAREN_CHAR_LIMIT:
                report.soft_counts["long_paren"] += 1
                report.soft_warnings.append(
                    Finding(
                        display_path,
                        _line_number_at(body, block_start + rel_start),
                        "long_paren",
                        f"{len(visible_inner_no_math)} chars: （{_compact_snippet(visible_inner, 48)}）",
                    )
                )

        # Nested fullwidth parentheticals
        for m in NESTED_PAREN_RE.finditer(block):
            report.soft_counts["nested_paren"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, block_start + m.start()),
                    "nested_paren",
                    _compact_snippet(m.group(0), 60),
                )
            )

    # Line-level soft warnings on body (with URLs masked)
    for m in SPEEDRUN_JUMP_RE.finditer(body_no_urls):
        report.soft_counts["speedrun"] += 1
        report.soft_warnings.append(
            Finding(
                display_path,
                _line_number_at(body, m.start()),
                "speedrun",
                m.group(0),
            )
        )

    for m in ALARMIST_PROHIBITION_RE.finditer(body_no_urls):
        report.soft_counts["alarmist"] += 1
        report.soft_warnings.append(
            Finding(
                display_path,
                _line_number_at(body, m.start()),
                "alarmist",
                m.group(0),
            )
        )

    # English-specific soft warnings (jumps, prohibitions, cliches, term drift, answer label mix, nested parens)
    if english:
        body_en_prose = _mask_preserving_newlines(body_no_urls, EN_INLINE_ATOM)
        for m in EN_SPEEDRUN_JUMP_RE.finditer(body_en_prose):
            report.soft_counts["speedrun"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, m.start()),
                    "speedrun",
                    _compact_snippet(m.group(0), 40),
                )
            )
        for m in EN_ALARMIST_PROHIBITION_RE.finditer(body_en_prose):
            report.soft_counts["alarmist"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, m.start()),
                    "alarmist",
                    _compact_snippet(m.group(0), 40),
                )
            )
        for m in EN_CHINGLISH_CLICHE_RE.finditer(body_en_prose):
            report.soft_counts["en_cliche"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, m.start()),
                    "en_chinglish_cliche",
                    _compact_snippet(m.group(0), 48),
                )
            )
        for m in EN_TERM_DRIFT_RE.finditer(body_en_prose):
            report.soft_counts["en_term_drift"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, m.start()),
                    "en_term_drift",
                    _compact_snippet(m.group(0), 48),
                )
            )

        # Single-file mixed answer/solution label detection
        answer_label_counts: dict[str, tuple[str, int, int]] = {}
        for m in EN_ANSWER_LABEL_RE.finditer(body):
            raw_label = (m.group(1) or m.group(2) or "").strip()
            norm_key = re.sub(r"\s+", " ", raw_label).lower()
            line_no = _line_number_at(body, m.start() + (1 if m.group(0).startswith("\n") else 0))
            if norm_key not in answer_label_counts:
                answer_label_counts[norm_key] = (raw_label, 1, line_no)
            else:
                disp, cnt, first_ln = answer_label_counts[norm_key]
                answer_label_counts[norm_key] = (disp, cnt + 1, first_ln)
        if len(answer_label_counts) >= 2:
            sorted_labels = sorted(answer_label_counts.values(), key=lambda x: x[2])
            summary_str = ", ".join(f"{lbl} ({cnt})" for lbl, cnt, _ in sorted_labels)
            report.soft_counts["en_answer_label_mix"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    sorted_labels[1][2],
                    "en_answer_label_mix",
                    f"Mixed answer labels in one file: {summary_str}",
                )
            )

        body_en_parens = _mask_preserving_newlines(
            body_en_prose, re.compile(r"!?\[[^\]]*\]\([^)]*\)")
        )
        body_en_parens = _mask_preserving_newlines(body_en_parens, EN_SAFE_INNER_PAREN_RE)
        for m in EN_NESTED_PAREN_RE.finditer(body_en_parens):
            report.soft_counts["nested_paren"] += 1
            report.soft_warnings.append(
                Finding(
                    display_path,
                    _line_number_at(body, m.start()),
                    "nested_paren",
                    _compact_snippet(m.group(0), 60),
                )
            )

    # Per-file exercise hint deduplication audit (identical hint repeated >= 3x)
    dup_hints = audit_hint_dedup(no_fences, display_path)
    report.soft_counts["duplicate_hint"] += len(dup_hints)
    report.soft_warnings.extend(dup_hints)

    report.hard_fails.sort(key=lambda item: (item.line, item.rule))
    report.soft_warnings.sort(key=lambda item: (item.line, item.rule))
    return report


def audit_layer1_leaks(text: str, display_path: str) -> list[Finding]:
    """Scan visible chapter prose (outside fenced code and reference lists) for Layer 2/3 leaks."""
    no_fences = mask_fenced_code(text)
    body = mask_reference_sections(no_fences)
    # Strip markdown link/image URL targets while keeping visible label text and exact line numbers.
    md_target_re = re.compile(r"(\]\()([^)\n]+)(\))")
    visible = md_target_re.sub(
        lambda m: m.group(1) + (" " * len(m.group(2))) + m.group(3),
        body,
    )
    visible = _mask_preserving_newlines(visible, URL_RE)

    findings: list[Finding] = []
    occupied_spans: list[tuple[int, int]] = []

    def _overlaps(start: int, end: int) -> bool:
        return any(not (end <= s or start >= e) for s, e in occupied_spans)

    patterns = (
        ("ci_lint_script", LAYER1_CI_SCRIPT_RE),
        ("manifest_lock", LAYER1_MANIFEST_LOCK_RE),
        ("figure_json", LAYER1_FIGURE_JSON_RE),
        ("code_filename", LAYER1_CODE_FILENAME_RE),
    )
    lines = text.splitlines()
    for category, pattern in patterns:
        for m in pattern.finditer(visible):
            if _overlaps(m.start(), m.end()):
                continue
            occupied_spans.append((m.start(), m.end()))
            line_no = _line_number_at(visible, m.start())
            ctx = _compact_snippet(lines[line_no - 1], 72) if 1 <= line_no <= len(lines) else ""
            findings.append(
                Finding(
                    display_path,
                    line_no,
                    category,
                    f"{m.group(0)} | {ctx}",
                )
            )

    findings.sort(key=lambda item: (item.line, item.rule, item.detail))
    return findings


def measure_no_fig_gap(text: str, display_path: str) -> NoFigGapReport:
    """Measure longest consecutive figure-free line span before the exercises section."""
    lines = text.splitlines()
    body_end = len(lines)
    for idx, line in enumerate(lines):
        if EXERCISE_SECTION_HEADING_RE.match(line):
            body_end = idx
            break
    body_lines = lines[:body_end]
    fig_indices = [idx for idx, line in enumerate(body_lines) if FIGURE_MARKDOWN_RE.search(line)]

    if not body_lines:
        return NoFigGapReport(display_path, 0, 0, 0, 0, 0)
    if not fig_indices:
        return NoFigGapReport(display_path, len(body_lines), 0, len(body_lines), 1, len(body_lines))

    best_gap = -1
    best_start = 1
    best_end = 1
    prev = -1
    for fig_idx in fig_indices:
        gap = fig_idx - prev - 1
        if gap > best_gap:
            best_gap = gap
            best_start = prev + 2
            best_end = fig_idx
        prev = fig_idx
    tail_gap = len(body_lines) - prev - 1
    if tail_gap > best_gap:
        best_gap = tail_gap
        best_start = prev + 2
        best_end = len(body_lines)

    return NoFigGapReport(
        path=display_path,
        body_lines=len(body_lines),
        figure_count=len(fig_indices),
        max_gap=best_gap,
        gap_start_line=best_start,
        gap_end_line=best_end,
    )


def discover_figure_scripts(root: Path | None = None) -> list[Path]:
    """Return all figure generator scripts audited by --figures-audit."""
    base = (root or ROOT) / "scripts"
    found: dict[Path, None] = {}
    for exact_name in ("make_figures.py", "redraw_room_results.py"):
        exact_path = base / exact_name
        if exact_path.is_file():
            found[exact_path] = None
    for pattern in ("make_*_figures.py", "concept_figures_part*.py", "pedagogy_figures_part*.py"):
        for path in sorted(base.glob(pattern)):
            if path.is_file():
                found[path] = None
    return sorted(found.keys())


def _ast_numeric_value(node: ast.AST) -> float | None:
    """Return float value if AST node is a numeric literal (optionally unary +/-)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        inner = _ast_numeric_value(node.operand)
        if inner is not None:
            return inner if isinstance(node.op, ast.UAdd) else -inner
    return None


def _collect_ast_subtree_ids(node: ast.AST) -> set[int]:
    return {id(sub) for sub in ast.walk(node)}


def audit_figure_script_text(text: str, display_path: str) -> FigureAuditReport:
    """Audit a single figure generator script for PCM audit terms, exercise IDs, 图N prefixes,
    small font sizes (<8.5), bare ASCII arrows '->' in plot text, and mixed +/-j exp conventions."""
    report = FigureAuditReport(path=display_path)
    lines = text.splitlines()
    for line_no, line in enumerate(lines, start=1):
        snippet = _compact_snippet(line, 76)
        for m in FIG_AUDIT_PCM_RE.finditer(line):
            report.pcm_findings.append(
                Finding(display_path, line_no, "pcm_audit_term", f"{m.group(0)} | {snippet}")
            )
        for m in FIG_AUDIT_EXERCISE_RE.finditer(line):
            report.exercise_findings.append(
                Finding(display_path, line_no, "exercise_id", f"{m.group(0)} | {snippet}")
            )
        for m in FIG_AUDIT_TITLE_PREFIX_RE.finditer(line):
            report.title_prefix_findings.append(
                Finding(display_path, line_no, "fig_title_prefix", f"{m.group(0)} | {snippet}")
            )

    def _line_snippet(ln: int) -> str:
        return _compact_snippet(lines[ln - 1], 76) if 1 <= ln <= len(lines) else ""

    try:
        tree = ast.parse(text, filename=display_path)
    except SyntaxError:
        # Fallback regex scan for small font sizes if the file has syntax issues
        for line_no, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            for m in FIG_AUDIT_FONTSIZE_FALLBACK_RE.finditer(line):
                val = float(m.group(1))
                if val < FIG_AUDIT_MIN_FONTSIZE:
                    report.small_fontsize_findings.append(
                        Finding(
                            display_path,
                            line_no,
                            "small_fontsize",
                            f"fontsize={val:g} (<{FIG_AUDIT_MIN_FONTSIZE}) | {_line_snippet(line_no)}",
                        )
                    )
        return report

    # Collect AST node IDs to ignore for plot-text ASCII arrow checks
    ignored_str_ids: set[int] = set()
    for node in ast.walk(tree):
        # Module / Class / Function docstrings
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                ignored_str_ids.add(id(node.body[0].value))
        # Keyword arguments that are styling/format specs rather than plot prose
        if isinstance(node, ast.keyword) and node.arg in (
            "arrowstyle",
            "connectionstyle",
            "fmt",
            "format",
        ):
            ignored_str_ids.update(_collect_ast_subtree_ids(node.value))
        # Dict styling entries such as {"arrowstyle": "->"}
        if isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if (
                    isinstance(k, ast.Constant)
                    and isinstance(k.value, str)
                    and k.value in ("arrowstyle", "connectionstyle", "fmt", "format")
                    and v is not None
                ):
                    ignored_str_ids.update(_collect_ast_subtree_ids(v))
        # einsum("ij,jk->ik", ...) and re.compile(...) first argument
        if isinstance(node, ast.Call) and node.args:
            func_name = (
                node.func.id
                if isinstance(node.func, ast.Name)
                else (node.func.attr if isinstance(node.func, ast.Attribute) else "")
            )
            if func_name in ("einsum", "compile"):
                ignored_str_ids.update(_collect_ast_subtree_ids(node.args[0]))

    # 1. Hardcoded fontsize < 8.5 & 2. Bare ASCII '->' in plot text
    seen_fs: set[tuple[int, float]] = set()
    seen_arrow: set[tuple[int, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == "fontsize":
            val = _ast_numeric_value(node.value)
            if val is not None and val < FIG_AUDIT_MIN_FONTSIZE:
                ln = getattr(node.value, "lineno", getattr(node, "lineno", 1))
                key = (ln, val)
                if key not in seen_fs:
                    seen_fs.add(key)
                    report.small_fontsize_findings.append(
                        Finding(
                            display_path,
                            ln,
                            "small_fontsize",
                            f"fontsize={val:g} (<{FIG_AUDIT_MIN_FONTSIZE}) | {_line_snippet(ln)}",
                        )
                    )
        elif isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if (
                    isinstance(k, ast.Constant)
                    and k.value == "fontsize"
                    and v is not None
                ):
                    val = _ast_numeric_value(v)
                    if val is not None and val < FIG_AUDIT_MIN_FONTSIZE:
                        ln = getattr(v, "lineno", 1)
                        key = (ln, val)
                        if key not in seen_fs:
                            seen_fs.add(key)
                            report.small_fontsize_findings.append(
                                Finding(
                                    display_path,
                                    ln,
                                    "small_fontsize",
                                    f'"fontsize": {val:g} (<{FIG_AUDIT_MIN_FONTSIZE}) | {_line_snippet(ln)}',
                                )
                            )
        elif isinstance(node, ast.Assign):
            val = _ast_numeric_value(node.value)
            if val is not None and val < FIG_AUDIT_MIN_FONTSIZE:
                for tgt in node.targets:
                    if (
                        isinstance(tgt, ast.Subscript)
                        and isinstance(tgt.slice, ast.Constant)
                        and tgt.slice.value == "font.size"
                    ):
                        ln = getattr(node, "lineno", 1)
                        key = (ln, val)
                        if key not in seen_fs:
                            seen_fs.add(key)
                            report.small_fontsize_findings.append(
                                Finding(
                                    display_path,
                                    ln,
                                    "small_fontsize",
                                    f'font.size={val:g} (<{FIG_AUDIT_MIN_FONTSIZE}) | {_line_snippet(ln)}',
                                )
                            )
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) in ignored_str_ids:
                continue
            s_val = node.value
            if "->" in s_val and not FIG_AUDIT_PURE_ARROWSTYLE_RE.fullmatch(s_val.strip()):
                ln = getattr(node, "lineno", 1)
                compact = _compact_snippet(s_val, 48)
                key = (ln, compact)
                if key not in seen_arrow:
                    seen_arrow.add(key)
                    report.ascii_arrow_findings.append(
                        Finding(
                            display_path,
                            ln,
                            "ascii_arrow",
                            f"{compact!r} | {_line_snippet(ln)}",
                        )
                    )

    # 3. Same-function mixed +j / -j complex exponential convention hint
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        start_ln = node.lineno
        end_ln = getattr(node, "end_lineno", start_ln)
        nested_ranges: list[tuple[int, int]] = []
        for child in ast.walk(node):
            if child is node:
                continue
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nested_ranges.append((child.lineno, getattr(child, "end_lineno", child.lineno)))

        pos_line: int | None = None
        neg_line: int | None = None
        for ln in range(start_ln, min(end_ln, len(lines)) + 1):
            if any(ns <= ln <= ne for ns, ne in nested_ranges):
                continue
            raw_line = lines[ln - 1]
            if raw_line.lstrip().startswith("#"):
                continue
            if pos_line is None and FIG_AUDIT_POS_EXP_RE.search(raw_line):
                pos_line = ln
            if neg_line is None and FIG_AUDIT_NEG_EXP_RE.search(raw_line):
                neg_line = ln
            if pos_line is not None and neg_line is not None:
                break
        if pos_line is not None and neg_line is not None:
            report.mixed_exp_findings.append(
                Finding(
                    display_path,
                    start_ln,
                    "mixed_exp_convention",
                    f"func `{node.name}` mixes +j (L{pos_line}) and -j (L{neg_line}) complex exponentials",
                )
            )

    report.small_fontsize_findings.sort(key=lambda item: (item.line, item.detail))
    report.ascii_arrow_findings.sort(key=lambda item: (item.line, item.detail))
    report.mixed_exp_findings.sort(key=lambda item: (item.line, item.detail))
    return report


def audit_figure_scripts(root: Path | None = None) -> list[FigureAuditReport]:
    """Audit all figure generator scripts under scripts/."""
    base_root = root or ROOT
    reports: list[FigureAuditReport] = []
    for path in discover_figure_scripts(base_root):
        try:
            rel = path.resolve().relative_to(base_root.resolve()).as_posix()
        except ValueError:
            rel = str(path)
        reports.append(audit_figure_script_text(path.read_text(encoding="utf-8"), rel))
    return reports


# ---------------------------------------------------------------------------
# N1-N10 Symbol charter audit (--symbol-audit)
# ---------------------------------------------------------------------------
def audit_symbol_charter(text: str, display_path: str) -> list[Finding]:
    """Audit Markdown text against N1-N10 symbol charter & hardcoded PDF page rules.

    Checks (outside fenced code blocks):
    - bare_epsilon: bare \\epsilon (N6 forbids \\epsilon in favor of \\varepsilon)
    - hardcoded_math_color: \\color{...} or \\textcolor{...} (N9 forbids hardcoded colors)
    - stft_subscript_split: cross-chapter split STFT subscripts like (n,f) or (k,m) inside math
    - hardcoded_pdf_pages: hardcoded compiled PDF page counts like '1,667 页' or '1,889 pages'
    """
    no_fences = mask_fenced_code(text)
    body = mask_reference_sections(no_fences)
    raw_lines = text.splitlines()
    findings: list[Finding] = []

    def _ctx(ln: int) -> str:
        return _compact_snippet(raw_lines[ln - 1], 72) if 1 <= ln <= len(raw_lines) else ""

    for m in SYMBOL_BARE_EPSILON_RE.finditer(no_fences):
        ln = _line_number_at(no_fences, m.start())
        findings.append(
            Finding(display_path, ln, "bare_epsilon", f"{m.group(0)} | {_ctx(ln)}")
        )

    for m in SYMBOL_MATH_COLOR_RE.finditer(no_fences):
        ln = _line_number_at(no_fences, m.start())
        findings.append(
            Finding(display_path, ln, "hardcoded_math_color", f"{m.group(0)} | {_ctx(ln)}")
        )

    for math_m in SYMBOL_MATH_SPAN_RE.finditer(body):
        span_text = math_m.group(0)
        span_start = math_m.start()
        for sub_m in SYMBOL_STFT_SPLIT_RE.finditer(span_text):
            ln = _line_number_at(body, span_start + sub_m.start())
            findings.append(
                Finding(
                    display_path,
                    ln,
                    "stft_subscript_split",
                    f"{sub_m.group(0)} | {_ctx(ln)}",
                )
            )

    for m in SYMBOL_HARDCODED_PDF_PAGES_RE.finditer(body):
        ln = _line_number_at(body, m.start())
        findings.append(
            Finding(
                display_path,
                ln,
                "hardcoded_pdf_pages",
                f"{m.group(0)} | {_ctx(ln)}",
            )
        )

    findings.sort(key=lambda item: (item.line, item.rule, item.detail))
    return findings


# ---------------------------------------------------------------------------
# Read-only external citation audit (--citation-audit)
# ---------------------------------------------------------------------------
def validate_arxiv_identifier(raw_id: str) -> tuple[bool, str]:
    """Validate an arXiv identifier extracted from an arxiv.org URL."""
    if CJK_OR_FULLWIDTH_RE.search(raw_id):
        return False, "CJK/fullwidth character attached"
    # Strip URL fragment (#...) and query (?...)
    cleaned = re.split(r"[#?]", raw_id, maxsplit=1)[0]
    cleaned = cleaned.rstrip(".,;:!?")
    cleaned = re.sub(r"\.pdf$", "", cleaned, flags=re.IGNORECASE)
    cleaned_no_ver = re.sub(r"v\d+$", "", cleaned)

    modern = re.fullmatch(r"(\d{2})(\d{2})\.(\d+)", cleaned_no_ver)
    if modern:
        yy = int(modern.group(1))
        mm = int(modern.group(2))
        seq = modern.group(3)
        if not (1 <= mm <= 12):
            return False, f"invalid month {mm:02d} (must be 01..12)"
        if yy < 7 or (yy == 7 and mm < 4):
            return False, f"modern ID precedes 0704 ({yy:02d}{mm:02d})"
        if yy >= 15 and len(seq) != 5:
            return False, f"YY={yy:02d}>=15 requires 5-digit sequence, got {len(seq)} ({seq})"
        if yy < 15 and len(seq) != 4:
            return False, f"YY={yy:02d}<15 requires 4-digit sequence, got {len(seq)} ({seq})"
        return True, "ok"

    legacy = re.fullmatch(r"[a-z-]+(?:\.[A-Z]{2})?/(\d{2})(\d{2})\d{3}", cleaned_no_ver)
    if legacy:
        mm = int(legacy.group(2))
        if not (1 <= mm <= 12):
            return False, f"legacy ID invalid month {mm:02d} (must be 01..12)"
        return True, "ok"

    return False, f"malformed arXiv ID '{cleaned}'"


def validate_doi_token(raw_doi: str) -> tuple[bool, str]:
    """Validate a DOI token (must match standard 10.xxxx/... with no CJK punctuation attached)."""
    if CJK_OR_FULLWIDTH_RE.search(raw_doi):
        return False, "CJK punctuation or fullwidth character attached"
    trimmed = raw_doi.rstrip(".,;:!?")
    if not trimmed:
        return False, "empty DOI"
    if not DOI_VALID_RE.fullmatch(trimmed):
        return False, f"malformed DOI '{trimmed}'"
    return True, "ok"


def _normalize_parity_url(url: str) -> str:
    """Normalize an external URL for bilingual parity checks (strip ?lang=en and site_en)."""
    u = url.rstrip(".,;:!?")
    # Remove lang=en query parameter cleanly
    u = re.sub(r"\?lang=en&", "?", u, flags=re.IGNORECASE)
    u = re.sub(r"[?&]lang=en(?=#|$)", "", u, flags=re.IGNORECASE)
    u = re.sub(r"&lang=en(?=&)", "", u, flags=re.IGNORECASE)
    # Normalize site_en path segment to site
    u = re.sub(r"(?<=/)site_en(?=/|$|\?|#)", "site", u)
    return u


def audit_citations_text(text: str, display_path: str) -> list[Finding]:
    """Validate arXiv URLs and DOI links/tags in a single Markdown file (read-only)."""
    no_fences = mask_fenced_code(text)
    findings: list[Finding] = []

    for m in ARXIV_URL_RE.finditer(no_fences):
        raw_id = m.group(1)
        ok, reason = validate_arxiv_identifier(raw_id)
        if not ok:
            ln = _line_number_at(no_fences, m.start())
            findings.append(
                Finding(
                    display_path,
                    ln,
                    "invalid_arxiv",
                    f"{m.group(0)} ({reason})",
                )
            )

    for m in DOI_URL_OR_TAG_RE.finditer(no_fences):
        raw_doi = m.group(1)
        ok, reason = validate_doi_token(raw_doi)
        if not ok:
            ln = _line_number_at(no_fences, m.start())
            findings.append(
                Finding(
                    display_path,
                    ln,
                    "invalid_doi",
                    f"{m.group(0)} ({reason})",
                )
            )

    findings.sort(key=lambda item: (item.line, item.rule, item.detail))
    return findings


def audit_url_parity(
    zh_text: str,
    en_text: str,
    display_path: str,
    *,
    zh_label: str = "chapters",
    en_label: str = "chapters_en",
) -> list[Finding]:
    """Compare normalized external URL sets between paired Chinese and English chapters."""
    zh_clean = mask_fenced_code(zh_text)
    en_clean = mask_fenced_code(en_text)

    zh_urls: dict[str, int] = {}
    for m in URL_RE.finditer(zh_clean):
        norm = _normalize_parity_url(m.group(0))
        if norm and norm not in zh_urls:
            zh_urls[norm] = _line_number_at(zh_clean, m.start())

    en_urls: dict[str, int] = {}
    for m in URL_RE.finditer(en_clean):
        norm = _normalize_parity_url(m.group(0))
        if norm and norm not in en_urls:
            en_urls[norm] = _line_number_at(en_clean, m.start())

    findings: list[Finding] = []
    for url in sorted(set(zh_urls) - set(en_urls)):
        findings.append(
            Finding(
                display_path,
                zh_urls[url],
                "url_parity_mismatch",
                f"only in {zh_label}: {url}",
            )
        )
    for url in sorted(set(en_urls) - set(zh_urls)):
        findings.append(
            Finding(
                display_path,
                en_urls[url],
                "url_parity_mismatch",
                f"only in {en_label}: {url}",
            )
        )
    findings.sort(key=lambda item: (item.line, item.detail))
    return findings


_TARGET_ANCHOR_CACHE: dict[tuple[str, int, int], frozenset[str]] = {}


def _companion_heading_slugs(text: str) -> list[str]:
    """Generate GitHub- and site-builder-compatible heading slugs for companion Markdown pages."""
    variants = [re.sub(r"<[^>]+>", "", text).strip()]
    plain = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", variants[0])
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"`([^`]*)`", r"\1", plain)
    plain = re.sub(r"\*\*([^*]+)\*\*|__([^_]+)__", lambda m: m.group(1) or m.group(2), plain)
    plain = plain.strip()
    if plain and plain not in variants:
        variants.append(plain)

    result: list[str] = []
    for variant in variants:
        lower = variant.lower()
        raw = re.sub(r"[^\w\s-]", "", lower).strip()
        candidates = [
            re.sub(r" ", "-", raw),
            re.sub(r"\s+", "-", raw),
            re.sub(
                r" ",
                "-",
                re.sub(
                    r"[^\w\s-]",
                    "",
                    re.sub(r"(?<=[a-z0-9])[、，](?=[a-z0-9])", "-", lower),
                ).strip(),
            ),
        ]
        for slug in candidates:
            if slug and slug not in result:
                result.append(slug)
    return result


def _collect_target_anchors(target: Path) -> frozenset[str]:
    """Collect explicit HTML anchors (id/name), section IDs, heading slugs, and historical aliases."""
    resolved = target.resolve()
    st = resolved.stat()
    cache_key = (str(resolved), st.st_mtime_ns, st.st_size)
    cached = _TARGET_ANCHOR_CACHE.get(cache_key)
    if cached is not None:
        return cached

    raw_text = resolved.read_text(encoding="utf-8")
    no_fences = mask_fenced_code(raw_text)
    anchors: set[str] = set()

    # 1. Explicit HTML id="..." / name="..." attributes (e.g. <a name="card-m01"> or <div id="...">)
    for tag_m in HTML_TAG_WITH_ATTRS_RE.finditer(no_fences):
        for attr_m in HTML_ANCHOR_ATTR_RE.finditer(tag_m.group(0)):
            val = (attr_m.group(1) or attr_m.group(2) or "").strip()
            if val:
                anchors.add(val)

    # 2. Markdown headings -> sec-x-y, sec-u-<sha1[:10]>, heading_aliases, and GitHub/companion slugs
    seen_primary: Counter[str] = Counter()
    seen_slug: Counter[str] = Counter()
    for line in no_fences.splitlines():
        hm = HEADING_RE.match(line)
        if not hm:
            continue
        heading_text = hm.group(2).strip()
        label = re.sub(r"<[^>]+>", "", heading_text).strip()
        label = re.sub(r"`([^`]*)`", r"\1", label)
        label = re.sub(r"\*\*([^*]+)\*\*", r"\1", label)
        num_m = re.match(r"^(\d+(?:\.\d+)+)(?=\s|$)", label)
        if num_m:
            base_id = "sec-" + num_m.group(1).replace(".", "-")
        else:
            canonical = re.sub(r"\s*\[★{1,3}\s+[^\]]+\]\s*$", "", label).strip()
            base_id = (
                f"sec-u-{hashlib.sha1(canonical.encode('utf-8')).hexdigest()[:10]}"
                if canonical
                else ""
            )
        if base_id:
            seen_primary[base_id] += 1
            primary = base_id if seen_primary[base_id] == 1 else f"{base_id}-{seen_primary[base_id]}"
            anchors.add(primary)
            if site_heading_aliases is not None:
                for alias in site_heading_aliases(resolved.name, primary):
                    if alias:
                        anchors.add(alias)

        for slug in _companion_heading_slugs(heading_text):
            seen_slug[slug] += 1
            cand = slug if seen_slug[slug] == 1 else f"{slug}-{seen_slug[slug] - 1}"
            anchors.add(cand)

    result = frozenset(anchors)
    _TARGET_ANCHOR_CACHE[cache_key] = result
    return result


def audit_cross_layer_links(
    text: str,
    display_path: str,
    *,
    source_path: Path | None = None,
) -> list[Finding]:
    """Audit cross-layer file links for missing #anchors and broken target anchors.

    1. Bare deep links missing #anchor (bare_deep_link):
       - deep-dives{,_en}/math-toolbox.md
       - deep-dives{,_en}/*-advanced*.md
       - solutions{,_en}/exercises/chXX.md
    2. Cross-layer anchor verification (broken_cross_layer_anchor):
       - ../deep-dives{,_en}/*.md#anchor and ../ecosystem/*.md#anchor when target file exists.
    """
    no_fences = mask_fenced_code(text)
    masked = _mask_preserving_newlines(no_fences, INLINE_CODE_SPAN_RE)
    findings: list[Finding] = []

    lines = masked.splitlines()
    for m in MD_LINK_RE.finditer(masked):
        ln = _line_number_at(masked, m.start())
        if 1 <= ln <= len(lines) and lines[ln - 1].lstrip().startswith("🌐"):
            continue
        label = m.group(1)
        raw_href = m.group(2).strip()
        if raw_href.startswith("<") and raw_href.endswith(">"):
            raw_href = raw_href[1:-1]
        lower_href = raw_href.lower()
        if lower_href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path_part, sep, frag = raw_href.partition("#")
        path_no_query = path_part.split("?", 1)[0]
        if CROSS_LAYER_DEEP_LINK_RE.search(path_no_query):
            if not sep or not frag.strip():
                findings.append(
                    Finding(
                        display_path,
                        ln,
                        "bare_deep_link",
                        f"[{_compact_snippet(label, 36)}]({raw_href}) — missing #anchor",
                    )
                )
                continue
        if sep and frag.strip() and CROSS_LAYER_ANCHOR_TARGET_RE.search(path_no_query):
            resolved_src = source_path if source_path is not None else (ROOT / display_path)
            target = (resolved_src.parent / unquote(path_no_query)).resolve()
            if target.is_file():
                valid_anchors = _collect_target_anchors(target)
                raw_frag = frag.strip()
                decoded_frag = unquote(raw_frag)
                if raw_frag not in valid_anchors and decoded_frag not in valid_anchors:
                    findings.append(
                        Finding(
                            display_path,
                            ln,
                            "broken_cross_layer_anchor",
                            f"[{_compact_snippet(label, 36)}]({raw_href}) — anchor '#{decoded_frag}' not found in {path_no_query}",
                        )
                    )

    findings.sort(key=lambda item: (item.line, item.rule, item.detail))
    return findings


def _is_layer1_chapter_path(path: Path) -> bool:
    """Return True if `path` belongs directly to Layer 1 (`chapters/` or `chapters_en/`)."""
    return path.resolve().parent.name in ("chapters", "chapters_en")


def _find_bilingual_pair(path: Path) -> tuple[Path, Path] | None:
    """Return (zh_path, en_path) if `path` belongs to chapters/ or chapters_en/ with an existing twin."""
    resolved = path.resolve()
    parent_name = resolved.parent.name
    root_dir = resolved.parent.parent
    if parent_name == "chapters":
        twin = root_dir / "chapters_en" / resolved.name
        if twin.is_file():
            return resolved, twin
    elif parent_name == "chapters_en":
        twin = root_dir / "chapters" / resolved.name
        if twin.is_file():
            return twin, resolved
    return None


def resolve_input_files(raw_paths: list[str], use_en: bool = False) -> list[Path]:
    if not raw_paths:
        target_dir = ROOT / ("chapters_en" if use_en else "chapters")
        return sorted(target_dir.glob("*.md"))
    files: list[Path] = []
    for raw in raw_paths:
        p = Path(raw)
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        if p.is_dir():
            files.extend(sorted(p.glob("*.md")))
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(f"Input path not found: {raw}")
    return files


def format_rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def print_summary(reports: list[FileReport], *, verbose: bool = False) -> None:
    hard_total = sum(len(r.hard_fails) for r in reports)
    soft_total = sum(len(r.soft_warnings) for r in reports)

    # 1. Hard-fail details
    if hard_total:
        print(f"=== HARD-FAIL VIOLATIONS ({hard_total}) ===")
        for rep in reports:
            for item in rep.hard_fails:
                print(f"  [FAIL] {item.path}:{item.line}: ({item.rule}) {item.detail}")
        print()

    # 2. Optional per-line soft warnings
    if verbose and soft_total:
        print(f"=== SOFT-WARNING DETAILS ({soft_total}) ===")
        for rep in reports:
            for item in rep.soft_warnings:
                print(f"  [WARN] {item.path}:{item.line}: ({item.rule}) {item.detail}")
        print()

    # 3. Clean per-file summary table
    sent_col = f"Sent>{EN_SINGLE_SENTENCE_WORD_LIMIT}"
    header = (
        f"{'File':<44} | {'HARD':>4} | {'LongP':>5} | {sent_col:>7} | "
        f"{'Cliche':>6} | {'Term':>4} | {'Mix':>3} | {'>60()':>5} | "
        f"{'Nest()':>6} | {'Jump':>4} | {'Alarm':>5} | {'Wall':>4} | {'DupH':>4}"
    )
    sep = "-" * len(header)
    print("=== STYLE LINT SUMMARY ===")
    print(header)
    print(sep)

    totals = {
        "hard": 0,
        "long_para": 0,
        "en_long_sentence": 0,
        "en_cliche": 0,
        "en_term_drift": 0,
        "en_answer_label_mix": 0,
        "long_paren": 0,
        "nested_paren": 0,
        "speedrun": 0,
        "alarmist": 0,
        "survey_wall": 0,
        "duplicate_hint": 0,
    }
    for rep in reports:
        h = len(rep.hard_fails)
        sc = rep.soft_counts
        totals["hard"] += h
        for key in totals:
            if key != "hard":
                totals[key] += sc.get(key, 0)
        name = rep.path if len(rep.path) <= 44 else "…" + rep.path[-43:]
        print(
            f"{name:<44} | {h:>4} | {sc['long_para']:>5} | {sc.get('en_long_sentence', 0):>7} | "
            f"{sc.get('en_cliche', 0):>6} | {sc.get('en_term_drift', 0):>4} | "
            f"{sc.get('en_answer_label_mix', 0):>3} | {sc['long_paren']:>5} | "
            f"{sc['nested_paren']:>6} | {sc['speedrun']:>4} | {sc['alarmist']:>5} | "
            f"{sc['survey_wall']:>4} | {sc.get('duplicate_hint', 0):>4}"
        )

    print(sep)
    print(
        f"{'TOTAL (' + str(len(reports)) + ' files)':<44} | {totals['hard']:>4} | "
        f"{totals['long_para']:>5} | {totals['en_long_sentence']:>7} | "
        f"{totals['en_cliche']:>6} | {totals['en_term_drift']:>4} | "
        f"{totals['en_answer_label_mix']:>3} | {totals['long_paren']:>5} | "
        f"{totals['nested_paren']:>6} | {totals['speedrun']:>4} | "
        f"{totals['alarmist']:>5} | {totals['survey_wall']:>4} | "
        f"{totals['duplicate_hint']:>4}"
    )

    # Hard-fail breakdown by rule
    if hard_total:
        rule_counts: dict[str, int] = {}
        for rep in reports:
            for item in rep.hard_fails:
                rule_counts[item.rule] = rule_counts.get(item.rule, 0) + 1
        breakdown = ", ".join(f"{k}={v}" for k, v in sorted(rule_counts.items()))
        print(f"Hard-fail breakdown: {breakdown}")


def print_layer1_audit(all_findings: list[Finding], file_count: int) -> None:
    print(f"=== LAYER 1 LEAK AUDIT ({len(all_findings)} findings across {file_count} files) ===")
    by_cat: dict[str, int] = {}
    by_file: dict[str, int] = {}
    for item in all_findings:
        by_cat[item.rule] = by_cat.get(item.rule, 0) + 1
        by_file[item.path] = by_file.get(item.path, 0) + 1
        print(f"  [LEAK] {item.path}:{item.line}: ({item.rule}) {item.detail}")
    if all_findings:
        print()
    print("--- Category Breakdown ---")
    if by_cat:
        for cat, cnt in sorted(by_cat.items()):
            print(f"  {cat:<20}: {cnt}")
    else:
        print("  (none)")
    print("--- File Breakdown ---")
    if by_file:
        for path, cnt in sorted(by_file.items()):
            print(f"  {path:<44}: {cnt}")
    else:
        print("  (none)")


def print_no_fig_gap_report(reports: list[NoFigGapReport], threshold: int) -> list[NoFigGapReport]:
    exceeded = [r for r in reports if r.max_gap > threshold]
    header = (
        f"{'File':<44} | {'BodyLn':>6} | {'Figs':>4} | {'MaxGap':>6} | {'Span':<15} | {'Status'}"
    )
    sep = "-" * len(header)
    print(f"=== MAX NO-FIGURE GAP AUDIT (threshold={threshold} lines, exceeded={len(exceeded)}) ===")
    print(header)
    print(sep)
    for rep in reports:
        name = rep.path if len(rep.path) <= 44 else "…" + rep.path[-43:]
        span = f"L{rep.gap_start_line}-L{rep.gap_end_line}" if rep.max_gap > 0 else "-"
        status = "EXCEED" if rep.max_gap > threshold else "OK"
        print(
            f"{name:<44} | {rep.body_lines:>6} | {rep.figure_count:>4} | "
            f"{rep.max_gap:>6} | {span:<15} | {status}"
        )
    print(sep)
    if exceeded:
        print("Exceeded chapters:")
        for rep in exceeded:
            print(
                f"  - {rep.path}: {rep.max_gap} lines (L{rep.gap_start_line}-L{rep.gap_end_line}, "
                f"total before exercises={rep.body_lines}, figs={rep.figure_count})"
            )
    return exceeded


def print_figures_audit(reports: list[FigureAuditReport], *, verbose: bool = False) -> None:
    total_pcm = sum(len(r.pcm_findings) for r in reports)
    total_ex = sum(len(r.exercise_findings) for r in reports)
    total_prefix = sum(len(r.title_prefix_findings) for r in reports)
    total_fs = sum(len(r.small_fontsize_findings) for r in reports)
    total_arrow = sum(len(r.ascii_arrow_findings) for r in reports)
    total_exp = sum(len(r.mixed_exp_findings) for r in reports)

    header = (
        f"{'Figure Script':<44} | {'PCM':>5} | {'ExID':>5} | {'FigNo':>6} | "
        f"{'FS<8.5':>6} | {'ASCII->':>7} | {'MixExp':>6}"
    )
    sep = "-" * len(header)
    print(f"=== FIGURE SCRIPTS AUDIT ({len(reports)} scripts) ===")
    print(header)
    print(sep)
    for rep in reports:
        name = rep.path if len(rep.path) <= 44 else "…" + rep.path[-43:]
        print(
            f"{name:<44} | {len(rep.pcm_findings):>5} | "
            f"{len(rep.exercise_findings):>5} | {len(rep.title_prefix_findings):>6} | "
            f"{len(rep.small_fontsize_findings):>6} | {len(rep.ascii_arrow_findings):>7} | "
            f"{len(rep.mixed_exp_findings):>6}"
        )
    print(sep)
    print(
        f"{'TOTAL (' + str(len(reports)) + ' scripts)':<44} | {total_pcm:>5} | "
        f"{total_ex:>5} | {total_prefix:>6} | "
        f"{total_fs:>6} | {total_arrow:>7} | {total_exp:>6}"
    )

    if total_pcm:
        print(f"\n--- Layer 3 PCM Audit Terms ({total_pcm}) ---")
        for rep in reports:
            for item in rep.pcm_findings:
                print(f"  [PCM] {item.path}:{item.line}: {item.detail}")
    if total_ex:
        print(f"\n--- Hardcoded Exercise IDs ({total_ex}) ---")
        for rep in reports:
            for item in rep.exercise_findings:
                print(f"  [EX ] {item.path}:{item.line}: {item.detail}")
    if total_arrow:
        print(f"\n--- Bare ASCII '->' in Plot Text ({total_arrow}) ---")
        for rep in reports:
            for item in rep.ascii_arrow_findings:
                print(f"  [ARR] {item.path}:{item.line}: {item.detail}")
    if total_exp:
        print(f"\n--- Mixed +j/-j Complex Exponential Convention Hints ({total_exp}) ---")
        for rep in reports:
            for item in rep.mixed_exp_findings:
                print(f"  [EXP] {item.path}:{item.line}: {item.detail}")
    if verbose and total_fs:
        print(f"\n--- Hardcoded fontsize < {FIG_AUDIT_MIN_FONTSIZE} ({total_fs}) ---")
        for rep in reports:
            for item in rep.small_fontsize_findings:
                print(f"  [FS ] {item.path}:{item.line}: {item.detail}")
    if verbose and total_prefix:
        print(f"\n--- Figure Title Prefixes 图N ({total_prefix}) ---")
        for rep in reports:
            for item in rep.title_prefix_findings:
                print(f"  [FIG] {item.path}:{item.line}: {item.detail}")


def print_symbol_audit(all_findings: list[Finding], file_count: int, *, verbose: bool = False) -> None:
    print(f"=== SYMBOL CHARTER AUDIT (N1-N10) ({len(all_findings)} findings across {file_count} files) ===")
    by_rule: dict[str, int] = {}
    by_file: dict[str, int] = {}
    for item in all_findings:
        by_rule[item.rule] = by_rule.get(item.rule, 0) + 1
        by_file[item.path] = by_file.get(item.path, 0) + 1
        if verbose:
            print(f"  [SYM] {item.path}:{item.line}: ({item.rule}) {item.detail}")
    if verbose and all_findings:
        print()
    print("--- Rule Breakdown ---")
    if by_rule:
        for rule, cnt in sorted(by_rule.items()):
            print(f"  {rule:<24}: {cnt}")
    else:
        print("  (none)")
    print("--- File Breakdown ---")
    if by_file:
        for path, cnt in sorted(by_file.items()):
            print(f"  {path:<44}: {cnt}")
    else:
        print("  (none)")


def print_citation_audit(
    all_findings: list[Finding], file_count: int, pair_count: int, *, verbose: bool = False
) -> None:
    print(
        f"=== EXTERNAL CITATION AUDIT ({len(all_findings)} findings across "
        f"{file_count} files, {pair_count} bilingual pairs) ==="
    )
    by_rule: dict[str, int] = {}
    by_file: dict[str, int] = {}
    for item in all_findings:
        by_rule[item.rule] = by_rule.get(item.rule, 0) + 1
        by_file[item.path] = by_file.get(item.path, 0) + 1
        print(f"  [CIT] {item.path}:{item.line}: ({item.rule}) {item.detail}")
    if all_findings:
        print()
    print("--- Rule Breakdown ---")
    if by_rule:
        for rule, cnt in sorted(by_rule.items()):
            print(f"  {rule:<24}: {cnt}")
    else:
        print("  (none)")
    if verbose and by_file:
        print("--- File Breakdown ---")
        for path, cnt in sorted(by_file.items()):
            print(f"  {path:<44}: {cnt}")


def print_link_audit(all_findings: list[Finding], file_count: int, *, verbose: bool = False) -> None:
    print(
        f"=== CROSS-LAYER DEEP-LINK AUDIT ({len(all_findings)} findings across {file_count} files) ==="
    )
    by_file: dict[str, int] = {}
    for item in all_findings:
        by_file[item.path] = by_file.get(item.path, 0) + 1
        print(f"  [LINK] {item.path}:{item.line}: ({item.rule}) {item.detail}")
    if all_findings:
        print()
    print("--- File Breakdown ---")
    if by_file:
        for path, cnt in sorted(by_file.items()):
            print(f"  {path:<44}: {cnt}")
    else:
        print("  (none)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only editorial & pedagogical style linter for tutorial chapters."
    )
    parser.add_argument(
        "files",
        nargs="*",
        help="Markdown files or directories to scan (default: chapters/*.md).",
    )
    parser.add_argument(
        "--en",
        action="store_true",
        help="Apply English paragraph & pedagogical style rules and default to chapters_en/*.md.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any soft-warning or audit violation is non-zero.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print every individual soft-warning or audit file:line entry.",
    )
    parser.add_argument(
        "--layer1-audit",
        dest="layer1_audit",
        action="store_true",
        default=None,
        help="Audit visible Layer 1 chapter text for Layer 2/3 filename, manifest, and script leaks (enabled by default).",
    )
    parser.add_argument(
        "--no-layer1-audit",
        dest="layer1_audit",
        action="store_false",
        help="Disable the default Layer 1 leak audit.",
    )
    parser.add_argument(
        "--max-no-fig-gap",
        type=int,
        default=None,
        metavar="N",
        help="Report longest consecutive figure-free line span (before exercises) exceeding N.",
    )
    parser.add_argument(
        "--figures-audit",
        action="store_true",
        help=(
            "Audit all figure generator scripts (including pedagogy_figures_part*.py and "
            "redraw_room_results.py) for PCM terms, E##-##, 图N, fontsize<8.5, ASCII '->', and mixed +/-j exp."
        ),
    )
    parser.add_argument(
        "--symbol-audit",
        dest="symbol_audit",
        action="store_true",
        default=None,
        help="Audit N1-N10 symbol charter (bare \\epsilon, \\color, STFT subscripts, hardcoded PDF pages; enabled by default).",
    )
    parser.add_argument(
        "--no-symbol-audit",
        dest="symbol_audit",
        action="store_false",
        help="Disable the default N1-N10 symbol charter audit.",
    )
    parser.add_argument(
        "--citation-audit",
        dest="citation_audit",
        action="store_true",
        default=None,
        help="Read-only external citation audit (enabled by default under --en, or when passed explicitly).",
    )
    parser.add_argument(
        "--no-citation-audit",
        dest="citation_audit",
        action="store_false",
        help="Disable the external citation audit.",
    )
    parser.add_argument(
        "--link-audit",
        dest="link_audit",
        action="store_true",
        default=None,
        help=(
            "Audit bare cross-layer file links (deep-dives{,_en}/math-toolbox.md, "
            "deep-dives{,_en}/*-advanced*.md, solutions{,_en}/exercises/chXX.md) missing #anchor (enabled by default)."
        ),
    )
    parser.add_argument(
        "--no-link-audit",
        dest="link_audit",
        action="store_false",
        help="Disable the default cross-layer deep-link audit.",
    )
    parser.add_argument(
        "--no-strict-audits",
        action="store_true",
        help="Disable all default strict audits (layer1, symbol, citation, link).",
    )
    args = parser.parse_args(argv)

    default_on = not args.no_strict_audits
    run_layer1 = default_on if args.layer1_audit is None else args.layer1_audit
    run_symbol = default_on if args.symbol_audit is None else args.symbol_audit
    run_link = default_on if args.link_audit is None else args.link_audit
    if args.citation_audit is not None:
        run_citation = args.citation_audit
    else:
        run_citation = bool(default_on and args.en)

    explicit_md_audit = bool(
        args.layer1_audit is True
        or args.symbol_audit is True
        or args.citation_audit is True
        or args.link_audit is True
        or args.max_no_fig_gap is not None
    )
    figures_only = bool(args.figures_audit and not args.files and not explicit_md_audit)

    hard_total = 0
    soft_total = 0
    strict_failed = False

    if not figures_only:
        try:
            targets = resolve_input_files(args.files, use_en=args.en)
        except FileNotFoundError as exc:
            print(f"style_lint error: {exc}", file=sys.stderr)
            return 2

        if not targets:
            print("style_lint error: no Markdown files found to scan.", file=sys.stderr)
            return 2

        reports = [
            lint_text(
                path.read_text(encoding="utf-8"),
                format_rel(path),
                english=args.en or path.resolve().parent == ROOT / "chapters_en",
            )
            for path in targets
        ]
        print_summary(reports, verbose=args.verbose)
        hard_total = sum(len(r.hard_fails) for r in reports)
        soft_total = sum(len(r.soft_warnings) for r in reports)

        if run_layer1:
            layer1_targets = [p for p in targets if _is_layer1_chapter_path(p)]
            if layer1_targets or args.layer1_audit is True:
                leaks: list[Finding] = []
                for path in layer1_targets:
                    leaks.extend(audit_layer1_leaks(path.read_text(encoding="utf-8"), format_rel(path)))
                print_layer1_audit(leaks, len(layer1_targets))
                if args.strict and leaks:
                    strict_failed = True

        if args.max_no_fig_gap is not None:
            if args.max_no_fig_gap < 0:
                print("style_lint error: --max-no-fig-gap must be >= 0.", file=sys.stderr)
                return 2
            gap_reports = [
                measure_no_fig_gap(path.read_text(encoding="utf-8"), format_rel(path))
                for path in targets
            ]
            exceeded = print_no_fig_gap_report(gap_reports, args.max_no_fig_gap)
            if args.strict and exceeded:
                strict_failed = True

        if run_symbol:
            sym_findings: list[Finding] = []
            for path in targets:
                sym_findings.extend(
                    audit_symbol_charter(path.read_text(encoding="utf-8"), format_rel(path))
                )
            print_symbol_audit(sym_findings, len(targets), verbose=args.verbose)
            if args.strict and sym_findings:
                strict_failed = True

        if run_citation:
            cit_findings: list[Finding] = []
            seen_pairs: set[tuple[Path, Path]] = set()
            for path in targets:
                cit_findings.extend(
                    audit_citations_text(path.read_text(encoding="utf-8"), format_rel(path))
                )
                pair = _find_bilingual_pair(path)
                if pair is not None and pair not in seen_pairs:
                    seen_pairs.add(pair)
                    zh_p, en_p = pair
                    cit_findings.extend(
                        audit_url_parity(
                            zh_p.read_text(encoding="utf-8"),
                            en_p.read_text(encoding="utf-8"),
                            f"chapters{{,_en}}/{zh_p.name}",
                        )
                    )
            print_citation_audit(
                cit_findings, len(targets), len(seen_pairs), verbose=args.verbose
            )
            if args.strict and cit_findings:
                strict_failed = True

        if run_link:
            link_findings: list[Finding] = []
            for path in targets:
                link_findings.extend(
                    audit_cross_layer_links(
                        path.read_text(encoding="utf-8"),
                        format_rel(path),
                        source_path=path,
                    )
                )
            print_link_audit(link_findings, len(targets), verbose=args.verbose)
            if args.strict and link_findings:
                strict_failed = True

    if args.figures_audit:
        fig_reports = audit_figure_scripts(ROOT)
        print_figures_audit(fig_reports, verbose=args.verbose)
        if args.strict and any(
            r.pcm_findings
            or r.exercise_findings
            or r.small_fontsize_findings
            or r.ascii_arrow_findings
            for r in fig_reports
        ):
            strict_failed = True

    if hard_total > 0:
        return 1
    if args.strict and (soft_total > 0 or strict_failed):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
