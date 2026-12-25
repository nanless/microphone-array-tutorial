"""Dual-track CLI helper shared across chapter exercise scripts.

Supports two complementary audiences without breaking existing machine tests:
- Human default mode: distills nested dicts/lists into clean aligned summary tables
  with physical units and concise array bounds (never floods the terminal).
- Machine JSON mode (`--json`): emits strict finite UTF-8 JSON (`allow_nan=False`),
  100% compatible with existing numerical regression tests.
- Listing & targeted execution (`--list`, `--exercise E04-12`).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
import sys
from typing import Any, Callable, Mapping
import unicodedata

try:
    import numpy as _np
except ModuleNotFoundError:  # pragma: no cover - numpy is standard in this repo
    _np = None  # type: ignore[assignment]

# Ordered suffix-to-unit mapping for concise human display
UNIT_SUFFIX_RULES: tuple[tuple[str, str], ...] = (
    ("_db_re_1", "dB re 1"),
    ("_m_s", "m/s"),
    ("_hz", "Hz"),
    ("_khz", "kHz"),
    ("_db", "dB"),
    ("_us", "μs"),
    ("_ms", "ms"),
    ("_deg", "°"),
    ("_rad", "rad"),
    ("_cm", "cm"),
    ("_mm", "mm"),
    ("_pct", "%"),
    ("_percent", "%"),
    ("_samples", "samples"),
    ("_s", "s"),
    ("_m", "m"),
)

# Priority substrings to surface the most informative scalar metrics first
PRIORITY_METRIC_TOKENS: tuple[str, ...] = (
    "gain",
    "snr",
    "sisdr",
    "si_sdr",
    "erle",
    "doa",
    "angle",
    "tau",
    "tdoa",
    "error",
    "err",
    "residual",
    "cond",
    "mse",
    "nmse",
    "rmse",
    "ratio",
    "power",
    "rtf",
    "latency",
    "pass",
    "ok",
)


@dataclass(frozen=True)
class ExerciseEntry:
    exercise_id: str
    title_zh: str
    title_en: str
    runner: Callable[[], Any] | None


def display_width(text: str) -> int:
    """Return monospace terminal column width (CJK wide chars count as 2)."""
    width = 0
    for ch in text:
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def _pad_right(text: str, width: int) -> str:
    return text + (" " * max(0, width - display_width(text)))


def _pad_left(text: str, width: int) -> str:
    return (" " * max(0, width - display_width(text))) + text


def _truncate_display(text: str, max_cols: int) -> str:
    if display_width(text) <= max_cols:
        return text
    if max_cols <= 1:
        return "…"
    out: list[str] = []
    used = 0
    for ch in text:
        w = 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
        if used + w > max_cols - 1:
            break
        out.append(ch)
        used += w
    return "".join(out) + "…"


def serialize_strict_json(value: Any) -> Any:
    """Convert Python/NumPy nested objects into strictly finite JSON-safe primitives."""
    if _np is not None:
        if isinstance(value, _np.ndarray):
            if _np.iscomplexobj(value):
                stacked = _np.stack([value.real, value.imag], axis=-1)
                return serialize_strict_json(stacked.tolist())
            return [serialize_strict_json(v) for v in value.tolist()]
        if isinstance(value, _np.complexfloating):
            r_val, i_val = float(value.real), float(value.imag)
            if not (math.isfinite(r_val) and math.isfinite(i_val)):
                raise ValueError("non-finite complex scalar encountered during JSON serialization")
            return [r_val, i_val]
        if isinstance(value, _np.generic):
            return serialize_strict_json(value.item())

    if isinstance(value, complex):
        r_val, i_val = float(value.real), float(value.imag)
        if not (math.isfinite(r_val) and math.isfinite(i_val)):
            raise ValueError("non-finite complex scalar encountered during JSON serialization")
        return [r_val, i_val]
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non-finite float encountered during JSON serialization: {value!r}")
        return value
    if isinstance(value, Mapping):
        return {str(k): serialize_strict_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [serialize_strict_json(v) for v in value]
    raise TypeError(f"unsupported type for strict JSON serialization: {type(value).__name__}")


def infer_unit(key: str) -> str:
    """Infer a concise physical unit from a metric key name, or return empty string."""
    lower = key.lower()
    for suffix, unit in UNIT_SUFFIX_RULES:
        if lower.endswith(suffix):
            return unit
    return ""


def _fmt_float(val: float) -> str:
    if val == 0.0:
        return "0"
    abs_v = abs(val)
    if abs_v < 1e-3 or abs_v >= 1e5:
        return f"{val:.3e}"
    if abs_v >= 100.0:
        return f"{val:.2f}"
    return f"{val:.4g}"


def _is_numeric(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def summarize_value(value: Any, *, key: str = "", max_len: int = 44) -> str:
    """Produce a compact human-readable representation for a scalar, list, matrix, or dict."""
    unit = infer_unit(key)
    unit_suffix = f" {unit}" if unit and unit != "°" and unit != "%" else unit

    if isinstance(value, bool):
        return "True" if value else "False"
    if value is None:
        return "null"
    if isinstance(value, int):
        return f"{value}{unit_suffix}"
    if isinstance(value, float):
        return f"{_fmt_float(value)}{unit_suffix}"
    if isinstance(value, str):
        clean = " ".join(value.split())
        return _truncate_display(clean, max_len)

    if isinstance(value, list):
        if not value:
            return "[]"
        # Complex pair convention [real, imag] when key indicates complex
        if (
            len(value) == 2
            and all(_is_numeric(x) for x in value)
            and any(tok in key.lower() for tok in ("complex", "real_imag", "phasor"))
        ):
            r_v, i_v = float(value[0]), float(value[1])
            sign = "+" if i_v >= 0 else "-"
            return f"{_fmt_float(r_v)}{sign}{_fmt_float(abs(i_v))}j"

        # 1-D numeric sequence
        if all(_is_numeric(x) for x in value):
            if len(value) <= 4:
                inner = ", ".join(_fmt_float(float(x)) for x in value)
                return f"[{inner}]{unit_suffix}"
            lo = min(float(x) for x in value)
            hi = max(float(x) for x in value)
            return f"[array len={len(value)}, min={_fmt_float(lo)}, max={_fmt_float(hi)}]"

        # 2-D numeric matrix
        if all(isinstance(row, list) and row and all(_is_numeric(x) for x in row) for row in value):
            cols = {len(row) for row in value}
            col_str = str(next(iter(cols))) if len(cols) == 1 else "var"
            flat = [float(x) for row in value for x in row]
            return f"[matrix {len(value)}x{col_str}, min={_fmt_float(min(flat))}, max={_fmt_float(max(flat))}]"

        if len(value) <= 3 and all(isinstance(x, (str, bool, int, float)) for x in value):
            return _truncate_display(
                "[" + ", ".join(summarize_value(x, max_len=14) for x in value) + "]",
                max_len,
            )
        return f"[list len={len(value)}]"

    if isinstance(value, Mapping):
        return f"{{dict keys={len(value)}}}"

    return _truncate_display(str(value), max_len)


def _normalize_exercises_map(exercises_map: Mapping[str, Any]) -> list[ExerciseEntry]:
    entries: list[ExerciseEntry] = []
    for raw_id, spec in exercises_map.items():
        ex_id = str(raw_id)
        title_zh = ""
        title_en = ""
        runner: Callable[[], Any] | None = None

        if callable(spec):
            runner = spec
            title_zh = ex_id
            title_en = ex_id
        elif isinstance(spec, str):
            title_zh = spec
            title_en = spec
        elif isinstance(spec, tuple):
            if len(spec) == 2 and isinstance(spec[0], str) and callable(spec[1]):
                title_zh = spec[0]
                title_en = spec[0]
                runner = spec[1]
            elif len(spec) == 2 and isinstance(spec[0], str) and isinstance(spec[1], str):
                title_zh, title_en = spec
            elif len(spec) == 3 and isinstance(spec[0], str) and isinstance(spec[1], str):
                title_zh, title_en = spec[0], spec[1]
                runner = spec[2] if callable(spec[2]) else None
            else:
                raise ValueError(f"unsupported tuple spec for {ex_id}: {spec!r}")
        elif isinstance(spec, Mapping):
            title_zh = str(spec.get("title_zh") or spec.get("zh") or spec.get("title") or ex_id)
            title_en = str(spec.get("title_en") or spec.get("en") or spec.get("title") or title_zh)
            cand = spec.get("fn") or spec.get("runner") or spec.get("func")
            runner = cand if callable(cand) else None
        else:
            raise ValueError(f"unsupported exercise spec for {ex_id}: {type(spec).__name__}")

        entries.append(ExerciseEntry(ex_id, title_zh, title_en, runner))
    return entries


def _render_table(headers: list[str], rows: list[list[str]], align_right: set[int] | None = None) -> str:
    align_right = align_right or set()
    widths = [display_width(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], display_width(cell))

    def _fmt(cells: list[str]) -> str:
        cols = [
            _pad_left(c, widths[i]) if i in align_right else _pad_right(c, widths[i])
            for i, c in enumerate(cells)
        ]
        return "| " + " | ".join(cols) + " |"

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    lines = [sep, _fmt(headers), sep]
    for row in rows:
        lines.append(_fmt(row))
    lines.append(sep)
    return "\n".join(lines)


def _metric_priority(key: str) -> tuple[int, str]:
    low = key.lower()
    for rank, token in enumerate(PRIORITY_METRIC_TOKENS):
        if token in low:
            return (rank, low)
    return (len(PRIORITY_METRIC_TOKENS), low)


def _extract_highlights(data: Any, max_items: int = 3) -> tuple[str, bool]:
    """Extract concise key-metric highlights and report whether long arrays were truncated."""
    truncated = False
    if not isinstance(data, Mapping):
        text = summarize_value(data, max_len=56)
        if "[array " in text or "[matrix " in text or "[list " in text:
            truncated = True
        return text, truncated

    scalars: list[tuple[str, Any]] = []
    compact_lists: list[tuple[str, Any]] = []
    array_summaries: list[tuple[str, str]] = []

    def _collect(mapping: Mapping[str, Any], prefix: str = "", depth: int = 0) -> None:
        nonlocal truncated
        for k, v in mapping.items():
            full_key = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, (bool, int, float)):
                scalars.append((full_key, v))
            elif isinstance(v, list):
                s = summarize_value(v, key=full_key)
                if "[array " in s or "[matrix " in s or "[list " in s:
                    truncated = True
                    array_summaries.append((full_key, s))
                else:
                    compact_lists.append((full_key, v))
            elif isinstance(v, Mapping) and depth < 1:
                _collect(v, full_key, depth + 1)
            elif isinstance(v, Mapping):
                truncated = True

    _collect(data)
    scalars.sort(key=lambda item: _metric_priority(item[0]))
    chosen: list[str] = []

    for k, v in scalars[:max_items]:
        short_k = k.split(".")[-1]
        chosen.append(f"{short_k}={summarize_value(v, key=k)}")

    if len(chosen) < max_items:
        for k, v in compact_lists[: max_items - len(chosen)]:
            short_k = k.split(".")[-1]
            chosen.append(f"{short_k}={summarize_value(v, key=k)}")

    if not chosen and array_summaries:
        k, s = array_summaries[0]
        chosen.append(f"{k.split('.')[-1]}={s}")

    if not chosen:
        for k, v in list(data.items())[:2]:
            chosen.append(f"{k}={summarize_value(v, key=str(k), max_len=24)}")

    return "; ".join(chosen), truncated


def _unwrap_exercises_payload(payload: Any, known_ids: set[str]) -> dict[str, Any]:
    """Support both wrapped {'exercises': {...}} and flat {exercise_id: ...} outputs."""
    if isinstance(payload, Mapping):
        if isinstance(payload.get("exercises"), Mapping):
            return dict(payload["exercises"])
        matched = {str(k): v for k, v in payload.items() if str(k) in known_ids}
        if matched:
            return matched
        return {str(k): v for k, v in payload.items()}
    return {"result": payload}


def format_exercise_list(
    chapter_label: str,
    entries: list[ExerciseEntry],
    *,
    english: bool = False,
) -> str:
    has_distinct_en = any(e.title_en != e.title_zh for e in entries)
    if has_distinct_en:
        headers = (
            ["ID", "Topic (ZH)", "Topic (EN)"]
            if english
            else ["题号", "中文主题", "英文主题"]
        )
        rows = [
            [e.exercise_id, _truncate_display(e.title_zh, 40), _truncate_display(e.title_en, 42)]
            for e in entries
        ]
    else:
        headers = ["ID", "Topic"] if english else ["题号", "主题摘要"]
        rows = [
            [e.exercise_id, _truncate_display(e.title_en if english else e.title_zh, 66)]
            for e in entries
        ]
    header_line = f"{chapter_label} ({len(entries)} exercises)" if english else f"{chapter_label}（共 {len(entries)} 题）"
    return f"{header_line}\n{_render_table(headers, rows)}"


def format_exercise_summary(
    chapter_label: str,
    entries: list[ExerciseEntry],
    exercises_data: Mapping[str, Any],
    *,
    english: bool = False,
) -> str:
    entry_by_id = {e.exercise_id: e for e in entries}
    ordered_ids = [e.exercise_id for e in entries if e.exercise_id in exercises_data]
    for k in exercises_data:
        if k not in entry_by_id:
            ordered_ids.append(str(k))

    headers = (
        ["ID", "Topic", "Key Metrics"]
        if english
        else ["题号", "主题", "核心指标摘要"]
    )
    rows: list[list[str]] = []
    any_truncated = False
    for ex_id in ordered_ids:
        entry = entry_by_id.get(ex_id)
        topic = (
            (entry.title_en if english else entry.title_zh)
            if entry is not None
            else ex_id
        )
        highlights, truncated = _extract_highlights(exercises_data[ex_id], max_items=3)
        any_truncated = any_truncated or truncated
        rows.append([
            ex_id,
            _truncate_display(topic, 28),
            _truncate_display(highlights, 64),
        ])

    title = (
        f"{chapter_label} — Summary ({len(ordered_ids)} items)"
        if english
        else f"{chapter_label} — 结果摘要（共 {len(ordered_ids)} 项）"
    )
    hint = (
        "Tip: append --json for full raw arrays and full-precision values, or --exercise <ID> for details."
        if english
        else "提示：如需完整原始数组与全精度数值，请追加 --json；查看单题明细请用 --exercise <题号>。"
    )
    if any_truncated and not english:
        hint = "提示：部分长数组已自动折叠为维度与极值范围；追加 --json 可查看完整原始数组，--exercise <题号> 可展开单题。"
    elif any_truncated and english:
        hint = "Tip: long arrays are folded to shape/min/max; pass --json for complete raw arrays or --exercise <ID> for details."
    return f"{title}\n{_render_table(headers, rows)}\n{hint}"


def format_single_exercise(
    chapter_label: str,
    entry: ExerciseEntry | None,
    ex_id: str,
    data: Any,
    *,
    english: bool = False,
) -> str:
    topic = (
        (entry.title_en if english else entry.title_zh)
        if entry is not None
        else ex_id
    )
    headers = ["Field", "Value / Summary"] if english else ["指标项", "数值 / 摘要"]
    rows: list[list[str]] = []
    truncated = False

    if isinstance(data, Mapping):
        for k, v in data.items():
            if isinstance(v, Mapping):
                for sub_k, sub_v in v.items():
                    full_k = f"{k}.{sub_k}"
                    s = summarize_value(sub_v, key=full_k, max_len=56)
                    if "[array " in s or "[matrix " in s or "[list " in s:
                        truncated = True
                    rows.append([_truncate_display(full_k, 38), s])
            else:
                s = summarize_value(v, key=str(k), max_len=56)
                if "[array " in s or "[matrix " in s or "[list " in s:
                    truncated = True
                rows.append([_truncate_display(str(k), 38), s])
    else:
        s = summarize_value(data, max_len=64)
        truncated = "[array " in s or "[matrix " in s
        rows.append(["result", s])

    title = f"{chapter_label} | {ex_id}: {topic}"
    hint = (
        "Tip: pass --json to inspect full raw arrays and exact floating-point values."
        if english
        else "提示：如需完整原始浮点数组与全精度数值，请追加 --json 参数。"
    )
    if truncated and not english:
        hint = "提示：长数组已折叠显示长度与极值；追加 --json 参数可输出完整原始数组。"
    return f"{title}\n{_render_table(headers, rows)}\n{hint}"


def run_chapter_cli(
    chapter_label: str,
    exercises_map: Mapping[str, Any],
    run_all_fn: Callable[[], Any],
    argv: list[str] | None = None,
) -> int:
    """Shared dual-track CLI runner for chapter exercise modules.

    Args:
        chapter_label: Human-readable chapter title shown in table headers.
        exercises_map: Mapping from exercise ID to title/callable/dict spec.
        run_all_fn: Zero-arg callable computing the full chapter payload.
        argv: Optional CLI argument list (defaults to sys.argv[1:]).
    """
    entries = _normalize_exercises_map(exercises_map)
    entry_by_id = {e.exercise_id: e for e in entries}
    id_lookup_ci = {e.exercise_id.upper(): e.exercise_id for e in entries}

    parser = argparse.ArgumentParser(
        description=f"{chapter_label} — dual-track human summary & strict JSON CLI."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List exercise IDs and concise topics for this chapter.",
    )
    parser.add_argument(
        "--exercise",
        type=str,
        default=None,
        metavar="ID",
        help="Run and display a single exercise by ID (e.g., E04-12).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit strict finite UTF-8 JSON (100% compatible with machine regression tests).",
    )
    parser.add_argument(
        "--en",
        action="store_true",
        help="Use English table headings and hints in human summary mode.",
    )
    args = parser.parse_args(argv)

    if args.list:
        if args.json:
            payload = serialize_strict_json(
                {
                    "schema_version": 1,
                    "chapter": chapter_label,
                    "exercise_ids": [e.exercise_id for e in entries],
                    "titles": {e.exercise_id: e.title_zh for e in entries},
                    "titles_en": {e.exercise_id: e.title_en for e in entries},
                }
            )
            print(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            print(format_exercise_list(chapter_label, entries, english=args.en))
        return 0

    if args.exercise is not None:
        canonical = id_lookup_ci.get(args.exercise.strip().upper())
        if canonical is None:
            valid = ", ".join(e.exercise_id for e in entries[:8])
            suffix = ", ..." if len(entries) > 8 else ""
            print(
                f"Unknown exercise ID {args.exercise!r} for {chapter_label}. "
                f"Available: {valid}{suffix}",
                file=sys.stderr,
            )
            return 2

        entry = entry_by_id[canonical]
        if entry.runner is not None:
            single_data = serialize_strict_json(entry.runner())
            json_payload = {
                "schema_version": 1,
                "chapter": chapter_label,
                "exercises": {canonical: single_data},
            }
        else:
            raw_all = serialize_strict_json(run_all_fn())
            unwrapped = _unwrap_exercises_payload(raw_all, set(entry_by_id))
            if canonical not in unwrapped:
                print(
                    f"Exercise ID {canonical!r} was not returned by run_all_fn().",
                    file=sys.stderr,
                )
                return 2
            single_data = unwrapped[canonical]
            if isinstance(raw_all, Mapping) and "exercises" in raw_all:
                json_payload = {k: v for k, v in raw_all.items() if k != "exercises"}
                json_payload["exercises"] = {canonical: single_data}
            else:
                json_payload = {canonical: single_data}

        if args.json:
            print(json.dumps(json_payload, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            print(
                format_single_exercise(
                    chapter_label, entry, canonical, single_data, english=args.en
                )
            )
        return 0

    # Full chapter execution
    raw_all = serialize_strict_json(run_all_fn())
    if args.json:
        print(json.dumps(raw_all, ensure_ascii=False, indent=2, allow_nan=False))
        return 0

    unwrapped = _unwrap_exercises_payload(raw_all, set(entry_by_id))
    print(format_exercise_summary(chapter_label, entries, unwrapped, english=args.en))
    return 0
