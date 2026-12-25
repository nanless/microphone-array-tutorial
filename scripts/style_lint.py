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
    .venv/bin/python scripts/style_lint.py chapters/06_aec.md  # scan specific files
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path
import re
import sys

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
EN_SAFE_INNER_PAREN_RE = re.compile(
    r"(?:Eqs?\.|Figs?\.|Figures?|Tables?|Secs?\.)\s*[A-Za-z0-9._-]*\s*\([A-Za-z0-9._-]+\)"
    r"|\b(?:SO|SE|SU|GL|SL|O|U)\(\d+\)"
    r"|\b\d+\(\d+[A-Za-z]?\)"
    r"|\b[A-Za-z_][A-Za-z0-9_]*\([^()\n]{1,20}\)"
    r"|\([a-z0-9]\)"
    r"|\(\d+-\d+\)"
)
EN_NESTED_PAREN_RE = re.compile(r"\([^()\n]*\([^()\n]*\)[^()\n]*\)")
EN_ABBR_RE = re.compile(
    r"\b(?:e\.g\.|i\.e\.|et al\.|Fig\.|Figs\.|Eq\.|Eqs\.|Sec\.|Secs\.|Dr\.|Mr\.|vs\.|No\.|Vol\.)",
    re.IGNORECASE,
)
FOUR_DIGIT_YEAR_RE = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")

# ---------------------------------------------------------------------------
# Layer 1 leak audit patterns (visible prose, outside fenced code / refs)
# ---------------------------------------------------------------------------
LAYER1_CI_SCRIPT_RE = re.compile(
    r"\b(?:style_lint|run_portable_ci|quality_check(?:_en)?|"
    r"build_(?:site|pdf)(?:_en)?|make_[a-z_]*figures(?:_en)?|"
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
    r"(?<![A-Za-z0-9_/.-])[A-Za-z0-9_-]*[A-Za-z][A-Za-z0-9_-]*\.(?:py|cc|cpp|cxx|c|h|hpp)\b"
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

PROSE_CHAR_LIMIT = 350
EN_PROSE_WORD_LIMIT = 100
EN_SINGLE_SENTENCE_WORD_LIMIT = 75
EN_INLINE_ATOM = re.compile(r"(?<!\\)\$(\$?)(?!\$).*?(?<!\\)\$\1(?!\$)|(`+).*?\2", re.S)
EN_WORD = re.compile(r"[A-Za-z0-9]+(?:[’'-][A-Za-z0-9]+)*")
PAREN_CHAR_LIMIT = 60
SURVEY_WALL_CHAR_LIMIT = 300
SURVEY_WALL_MIN_YEARS = 4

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
    prose = EN_INLINE_ATOM.sub(" item ", visible)
    words = len(EN_WORD.findall(prose))
    prose = re.sub(r"\b(?:e\.g\.|i\.e\.|et al\.|Fig\.|Eq\.|Dr\.|Mr\.|vs\.)", "abbr", prose,
                   flags=re.IGNORECASE)
    sentences = sum(bool(part.strip()) for part in re.split(r'[.!?]+(?=\s|$)', prose))
    return words, sentences


def english_max_sentence_words(visible: str) -> int:
    """Return the maximum word count of any single sentence in an English paragraph."""
    prose = EN_INLINE_ATOM.sub(" item ", visible)
    prose = EN_ABBR_RE.sub("abbr", prose)
    max_words = 0
    for part in re.split(r"[.!?]+(?=\s|$)", prose):
        part = part.strip()
        if not part:
            continue
        count = len(EN_WORD.findall(part))
        if count > max_words:
            max_words = count
    return max_words


def lint_text(text: str, display_path: str, *, english: bool = False) -> FileReport:
    report = FileReport(path=display_path)
    no_fences = mask_fenced_code(text)
    body = mask_reference_sections(no_fences)

    # ------------------------------------------------------------------
    # Hard-fail checks (run on non-fenced, non-reference content)
    # ------------------------------------------------------------------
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

    # ------------------------------------------------------------------
    # Soft-warning metrics (run on non-fenced, non-reference content)
    # ------------------------------------------------------------------
    for block_start, block in _iter_blocks(body):
        block_line = _line_number_at(body, block_start)
        is_prose = _is_prose_paragraph(block)
        visible = re.sub(r"\s+", " ", _strip_link_targets(block)).strip()

        if is_prose:
            if english:
                words, sentences = english_paragraph_length(visible)
                long_paragraph = (words > EN_PROSE_WORD_LIMIT or
                                  (words > EN_SINGLE_SENTENCE_WORD_LIMIT and sentences == 1))
                length_detail = f"{words} words, {sentences} sentence(s)"
            else:
                long_paragraph = len(visible) > PROSE_CHAR_LIMIT
                length_detail = f"{len(visible)} chars"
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
            elif english:
                max_sent_words = english_max_sentence_words(visible)
                if max_sent_words > EN_SINGLE_SENTENCE_WORD_LIMIT:
                    report.soft_warnings.append(
                        Finding(
                            display_path,
                            block_line,
                            "en_long_sentence",
                            f"{max_sent_words} words in a single sentence: {_compact_snippet(visible, 56)}",
                        )
                    )
            years = FOUR_DIGIT_YEAR_RE.findall(visible)
            if len(visible) > SURVEY_WALL_CHAR_LIMIT and len(years) >= SURVEY_WALL_MIN_YEARS:
                report.soft_counts["survey_wall"] += 1
                report.soft_warnings.append(
                    Finding(
                        display_path,
                        block_line,
                        "survey_wall",
                        f"{len(visible)} chars, {len(years)} years ({', '.join(years[:5])})",
                    )
                )

        # Balanced fullwidth parentheticals > 60 chars
        for rel_start, inner in _iter_fullwidth_parentheticals(block):
            visible_inner = re.sub(r"\s+", " ", _strip_link_targets(inner)).strip()
            if len(visible_inner) > PAREN_CHAR_LIMIT:
                report.soft_counts["long_paren"] += 1
                report.soft_warnings.append(
                    Finding(
                        display_path,
                        _line_number_at(body, block_start + rel_start),
                        "long_paren",
                        f"{len(visible_inner)} chars: （{_compact_snippet(visible_inner, 48)}）",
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

    # English-specific soft warnings (pedagogical jumps, harsh prohibitions, nested ASCII parens)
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
    main_fig = base / "make_figures.py"
    if main_fig.is_file():
        found[main_fig] = None
    for pattern in ("make_*_figures.py", "concept_figures_part*.py"):
        for path in sorted(base.glob(pattern)):
            if path.is_file():
                found[path] = None
    return sorted(found.keys())


def audit_figure_script_text(text: str, display_path: str) -> FigureAuditReport:
    """Audit a single figure generator script for PCM audit terms, exercise IDs, and 图N prefixes."""
    report = FigureAuditReport(path=display_path)
    for line_no, line in enumerate(text.splitlines(), start=1):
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
    header = (
        f"{'File':<44} | {'HARD':>4} | {'LongP':>5} | {'>60()':>5} | "
        f"{'Nest()':>6} | {'Jump':>4} | {'Alarm':>5} | {'Wall':>4}"
    )
    sep = "-" * len(header)
    print("=== STYLE LINT SUMMARY ===")
    print(header)
    print(sep)

    totals = {
        "hard": 0,
        "long_para": 0,
        "long_paren": 0,
        "nested_paren": 0,
        "speedrun": 0,
        "alarmist": 0,
        "survey_wall": 0,
    }
    for rep in reports:
        h = len(rep.hard_fails)
        sc = rep.soft_counts
        totals["hard"] += h
        for key in sc:
            totals[key] += sc[key]
        name = rep.path if len(rep.path) <= 44 else "…" + rep.path[-43:]
        print(
            f"{name:<44} | {h:>4} | {sc['long_para']:>5} | {sc['long_paren']:>5} | "
            f"{sc['nested_paren']:>6} | {sc['speedrun']:>4} | {sc['alarmist']:>5} | "
            f"{sc['survey_wall']:>4}"
        )

    print(sep)
    print(
        f"{'TOTAL (' + str(len(reports)) + ' files)':<44} | {totals['hard']:>4} | "
        f"{totals['long_para']:>5} | {totals['long_paren']:>5} | "
        f"{totals['nested_paren']:>6} | {totals['speedrun']:>4} | "
        f"{totals['alarmist']:>5} | {totals['survey_wall']:>4}"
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

    header = f"{'Figure Script':<44} | {'PCM':>5} | {'ExID':>5} | {'FigNo':>6}"
    sep = "-" * len(header)
    print(f"=== FIGURE SCRIPTS AUDIT ({len(reports)} scripts) ===")
    print(header)
    print(sep)
    for rep in reports:
        name = rep.path if len(rep.path) <= 44 else "…" + rep.path[-43:]
        print(
            f"{name:<44} | {len(rep.pcm_findings):>5} | "
            f"{len(rep.exercise_findings):>5} | {len(rep.title_prefix_findings):>6}"
        )
    print(sep)
    print(
        f"{'TOTAL (' + str(len(reports)) + ' scripts)':<44} | {total_pcm:>5} | "
        f"{total_ex:>5} | {total_prefix:>6}"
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
    if verbose and total_prefix:
        print(f"\n--- Figure Title Prefixes 图N ({total_prefix}) ---")
        for rep in reports:
            for item in rep.title_prefix_findings:
                print(f"  [FIG] {item.path}:{item.line}: {item.detail}")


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
        action="store_true",
        help="Audit visible chapter text for Layer 2/3 filename, manifest, and script leaks.",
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
        help="Audit scripts/make_*_figures.py and concept_figures_part*.py for PCM terms, E##-##, and 图N.",
    )
    args = parser.parse_args(argv)

    audit_mode = bool(args.layer1_audit or args.max_no_fig_gap is not None or args.figures_audit)
    if audit_mode:
        strict_failed = False
        if args.layer1_audit or args.max_no_fig_gap is not None:
            try:
                targets = resolve_input_files(args.files, use_en=args.en)
            except FileNotFoundError as exc:
                print(f"style_lint error: {exc}", file=sys.stderr)
                return 2
            if not targets:
                print("style_lint error: no Markdown files found to scan.", file=sys.stderr)
                return 2
            if args.layer1_audit:
                leaks: list[Finding] = []
                for path in targets:
                    leaks.extend(audit_layer1_leaks(path.read_text(encoding="utf-8"), format_rel(path)))
                print_layer1_audit(leaks, len(targets))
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
        if args.figures_audit:
            fig_reports = audit_figure_scripts(ROOT)
            print_figures_audit(fig_reports, verbose=args.verbose)
            if args.strict and any(r.pcm_findings or r.exercise_findings for r in fig_reports):
                strict_failed = True
        return 1 if strict_failed else 0

    try:
        targets = resolve_input_files(args.files, use_en=args.en)
    except FileNotFoundError as exc:
        print(f"style_lint error: {exc}", file=sys.stderr)
        return 2

    if not targets:
        print("style_lint error: no Markdown files found to scan.", file=sys.stderr)
        return 2

    reports = [
        lint_text(path.read_text(encoding="utf-8"), format_rel(path),
                  english=args.en or path.resolve().parent == ROOT / "chapters_en")
        for path in targets
    ]
    print_summary(reports, verbose=args.verbose)

    hard_total = sum(len(r.hard_fails) for r in reports)
    soft_total = sum(len(r.soft_warnings) for r in reports)
    if hard_total > 0:
        return 1
    if args.strict and soft_total > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
