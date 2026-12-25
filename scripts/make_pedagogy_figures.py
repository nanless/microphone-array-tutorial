# -*- coding: utf-8 -*-
"""Unified orchestrator for Phase 3 bilingual pedagogical figures (fig127..fig180).

Usage (from repository root):
    .venv/bin/python scripts/make_pedagogy_figures.py --part 4 --lang both
    .venv/bin/python scripts/make_pedagogy_figures.py --part 1,2,3,4 --lang zh
    .venv/bin/python scripts/make_pedagogy_figures.py --only fig169,fig170 --lang both
    .venv/bin/python scripts/make_pedagogy_figures.py --part 4 --check
    .venv/bin/python scripts/make_pedagogy_figures.py --list

Design & Provenance Contract:
- Lazy per-part imports: ``scripts/pedagogy_figures_part{1..4}.py`` are imported
  only when requested, so ``--part 4`` works cleanly even if parts 1..3 are still
  being developed in parallel.
- Native bilingual builders: each figure builder accepts ``lang="zh"|"en"`` and
  returns a Matplotlib ``Figure`` (without saving or closing). Chinese outputs
  go to ``figures/`` and English outputs go to ``figures_en/``.
- Strict quality gates baked into every generation run:
    1. Clean titles (strips any leading ``图XX`` / ``Fig. XX`` prefix).
    2. Canvas width capped at ``<= 9.5 in`` and rendered at ``dpi=150``.
    3. Automated rendered-text collision & bounds self-check via
       ``plot_style.check_figure_text_collisions(fig)`` (0 overlaps, 0 clipping).
    4. English text purity check (0 CJK or fullwidth characters in ``lang="en"``).
    5. Deterministic 256-color indexed ``'P'`` PNG output via
       ``plot_style.save_book_figure(..., quantize=True)`` with full ``PngInfo``
       provenance metadata (``FigureFilename``, ``SourceScript``,
       ``SourceScriptDigest``, ``GeneratorInputs``).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure
import matplotlib.pyplot as plt
import matplotlib.text as mtext
from PIL import Image

try:
    from scripts.plot_style import (
        DEFAULT_DPI,
        MAX_FIGURE_WIDTH,
        PAPER_BG,
        apply_book_style,
        check_figure_text_collisions,
        save_book_figure,
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        DEFAULT_DPI,
        MAX_FIGURE_WIDTH,
        PAPER_BG,
        apply_book_style,
        check_figure_text_collisions,
        save_book_figure,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Output directories & part registry
# ---------------------------------------------------------------------------
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

PART_MODULE_NAMES: dict[int, str] = {
    1: "pedagogy_figures_part1",
    2: "pedagogy_figures_part2",
    3: "pedagogy_figures_part3",
    4: "pedagogy_figures_part4",
}

PART4_FILENAMES: tuple[str, ...] = (
    "fig169_danse_update_convergence.png",
    "fig170_wasn_topology_comm_latency.png",
    "fig171_tetrahedron_foa_open_rigid_eq.png",
    "fig172_ambisonic_head_tracking_rt.png",
    "fig173_wearable_bsm_phase_collapse.png",
    "fig174_binaural_mvdr_collapse_beta.png",
    "fig175_tse_concat_film_crossattn.png",
    "fig176_der_overlap_eend_attractors.png",
    "fig177_stft_tensor_numpy_traps.png",
    "fig178_upstream_first_troubleshooting.png",
    "fig179_matrix_products_schur.png",
    "fig180_is_div_heavy_tail_hungarian.png",
)

# CJK Unified Ideographs, CJK punctuation, fullwidth ASCII/punctuation
_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)
_FIG_NUM_TOKEN_RE = re.compile(r"^fig\d+$")
# Math segments delimited by $...$
_MATH_SPAN_RE = re.compile(r"\$[^$]*\$")
# Bare TeX-like sub/superscript or braces outside $...$ (e.g., r_F, z_v, A^-1, {e_t})
_BARE_SUB_SUP_RE = re.compile(
    r"(?:[A-Za-z\u0370-\u03ff0-9]_(?:\{[^}]+\}|[A-Za-z0-9]+)"
    r"|[A-Za-z\u0370-\u03ff0-9\)]\^(?:\{[^}]+\}|-?[A-Za-z0-9]+)"
    r"|\{[A-Za-z0-9_]+\})"
)
_ZH_MATH_SIM_RANGE_RE = re.compile(r"\d\s*\\sim\s*\d")

DPI = DEFAULT_DPI
TARGET_WARN_KIB = 180.0


# ---------------------------------------------------------------------------
# CLI argument parsing helpers
# ---------------------------------------------------------------------------
def _parse_parts_arg(raw_parts: list[str] | None) -> tuple[int, ...]:
    """Parse ``--part 1,2,3,4`` or ``--part 4`` into a sorted unique tuple."""
    if not raw_parts:
        # Auto-discover whichever part modules exist on disk (or all 1..4).
        found = tuple(
            p
            for p, stem in sorted(PART_MODULE_NAMES.items())
            if (ROOT / "scripts" / f"{stem}.py").is_file()
        )
        return found if found else (1, 2, 3, 4)

    result: list[int] = []
    for item in raw_parts:
        for tok in str(item).split(","):
            tok = tok.strip()
            if not tok:
                continue
            try:
                val = int(tok)
            except ValueError as exc:
                raise ValueError(f"Invalid --part token {tok!r}; expected 1..4.") from exc
            if val not in PART_MODULE_NAMES:
                raise ValueError(f"Unsupported part {val}; expected one of 1, 2, 3, 4.")
            if val not in result:
                result.append(val)
    return tuple(sorted(result))


def _parse_langs_arg(raw_lang: str) -> tuple[str, ...]:
    norm = raw_lang.strip().lower()
    if norm == "both":
        return ("zh", "en")
    if norm in ("zh", "en"):
        return (norm,)
    raise ValueError(f"Unsupported --lang={raw_lang!r}; expected 'zh', 'en', or 'both'.")


def _normalize_only_filters(only_filters: list[str] | str | None) -> list[str] | None:
    if not only_filters:
        return None
    raw_items = [only_filters] if isinstance(only_filters, str) else list(only_filters)
    tokens: list[str] = []
    for item in raw_items:
        for part in str(item).split(","):
            tok = part.strip()
            if tok:
                tokens.append(tok)
    return tokens or None


def _matches_filter(filename: str, only_filters: list[str] | None) -> bool:
    tokens = _normalize_only_filters(only_filters)
    if not tokens:
        return True
    stem = Path(filename).stem
    for tok in tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
        if not _FIG_NUM_TOKEN_RE.match(tok) and filename.startswith(tok):
            return True
    return False


# ---------------------------------------------------------------------------
# Lazy part loading & flexible contract extraction
# ---------------------------------------------------------------------------
def _import_part(part_no: int):
    stem = PART_MODULE_NAMES[part_no]
    try:
        return importlib.import_module(f"scripts.{stem}")
    except ModuleNotFoundError as exc:
        if exc.name not in ("scripts", f"scripts.{stem}"):
            raise
        return importlib.import_module(stem)


def _extract_part_registry(module) -> list[tuple[str, Callable[..., matplotlib.figure.Figure]]]:
    """Extract ``[(filename, builder_fn), ...]`` from a part module.

    Supports:
    - ``FIGURE_BUILDERS`` or ``FIGURE_FUNCS`` as a list/tuple of ``(filename, fn)``
      or dict ``{filename: fn}``
    - ``FIGURES`` / ``BUILDERS`` dict or list of pairs as fallback aliases
    """
    for attr in ("FIGURE_BUILDERS", "FIGURE_FUNCS", "FIGURES", "BUILDERS"):
        if hasattr(module, attr):
            raw = getattr(module, attr)
            if isinstance(raw, dict):
                return [(Path(k).name, v) for k, v in raw.items()]
            return [(Path(fn).name, fn_obj) for fn, fn_obj in raw]
    raise AttributeError(
        f"{module.__name__} must expose FIGURE_BUILDERS or FIGURE_FUNCS."
    )


def _part_quantize_flag(module, filename: str) -> bool:
    """Honor optional per-figure ``QUANTIZE_MAP`` on part modules (default True)."""
    qmap = getattr(module, "QUANTIZE_MAP", None)
    if isinstance(qmap, dict):
        name = Path(filename).name
        if name in qmap:
            return bool(qmap[name])
    return True


def _invoke_builder(
    builder: Callable[..., matplotlib.figure.Figure],
    lang: str,
) -> matplotlib.figure.Figure:
    """Invoke a bilingual builder with ``lang`` cleanly regardless of signature style."""
    sig = inspect.signature(builder)
    params = list(sig.parameters.values())
    if not params:
        return builder()
    if "lang" in sig.parameters:
        return builder(lang=lang)
    return builder(lang)


# ---------------------------------------------------------------------------
# Provenance, title cleanup, English purity & collision validation
# ---------------------------------------------------------------------------
def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_pedagogy_metadata(
    filename: str,
    part_no: int,
    lang: str,
) -> dict[str, str]:
    """Build deterministic PNG provenance metadata for a pedagogy figure."""
    orchestrator_path = Path(__file__).resolve()
    part_rel = f"scripts/{PART_MODULE_NAMES[part_no]}.py"
    part_path = ROOT / part_rel
    plot_style_path = ROOT / "scripts/plot_style.py"

    inputs: dict[str, str] = {
        "scripts/make_pedagogy_figures.py": _sha256_file(orchestrator_path),
        "scripts/plot_style.py": _sha256_file(plot_style_path),
    }
    if part_path.is_file():
        inputs[part_rel] = _sha256_file(part_path)

    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": "scripts/make_pedagogy_figures.py",
        "SourceScriptDigest": _sha256_file(orchestrator_path),
        "PartModule": part_rel,
        "Language": lang,
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def _strip_all_figure_prefixes(fig: matplotlib.figure.Figure) -> None:
    suptitle_obj = getattr(fig, "_suptitle", None)
    if suptitle_obj is not None and suptitle_obj.get_text():
        cleaned = strip_figure_prefix(suptitle_obj.get_text())
        if cleaned != suptitle_obj.get_text():
            suptitle_obj.set_text(cleaned)
    for ftxt in getattr(fig, "texts", ()):
        raw = ftxt.get_text()
        if raw:
            cleaned = strip_figure_prefix(raw)
            if cleaned != raw:
                ftxt.set_text(cleaned)


def check_english_text_purity(fig: matplotlib.figure.Figure) -> list[str]:
    """Return a list of offending strings containing CJK/fullwidth chars in ``fig``."""
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen:
            continue
        seen.add(id(artist))
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if not txt or not txt.strip():
            continue
        if _CJK_OR_FULLWIDTH_RE.search(txt):
            offenders.append(" ".join(txt.split()))
    return offenders


def check_text_markup_hygiene(
    fig: matplotlib.figure.Figure,
    lang: str,
) -> list[str]:
    """Read-only hygiene gate on rendered text artists.

    Detects:
      1. Bare TeX-style subscripts, superscripts, or braced math tokens outside
         ``$...$`` (e.g. ``r_F``, ``z_v``, ``A^-1``, ``{e_t}``).
      2. ASCII tilde ``~`` (or numeric ``\\sim`` ranges) in Chinese figures,
         where fullwidth ``～`` or ``≈``/``约`` must be used.
    """
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen:
            continue
        seen.add(id(artist))
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if not txt or not txt.strip():
            continue
        plain = _MATH_SPAN_RE.sub(" ", txt)
        compact = " ".join(txt.split())
        bare_hits = _BARE_SUB_SUP_RE.findall(plain)
        if bare_hits:
            offenders.append(f"bare sub/sup {bare_hits} in {compact!r}")
        if lang == "zh":
            if "~" in plain:
                offenders.append(f"ASCII '~' in zh text {compact!r}")
            elif _ZH_MATH_SIM_RANGE_RE.search(txt):
                offenders.append(f"numeric '\\sim' range in zh text {compact!r}")
    return offenders


def _cap_figure_width(fig: matplotlib.figure.Figure) -> None:
    w, h = fig.get_size_inches()
    if w > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, h * MAX_FIGURE_WIDTH / w)


# ---------------------------------------------------------------------------
# Generation & read-only verification
# ---------------------------------------------------------------------------
def generate_figures(
    *,
    parts: tuple[int, ...],
    langs: tuple[str, ...],
    only_filters: list[str] | None = None,
    check_collisions: bool = True,
    strict: bool = True,
) -> dict[str, Any]:
    """Generate requested bilingual pedagogy figures and return summary stats."""
    generated: list[dict[str, Any]] = []
    collision_failures: list[dict[str, Any]] = []
    cjk_failures: list[dict[str, Any]] = []
    hygiene_failures: list[dict[str, Any]] = []

    for part_no in parts:
        module = _import_part(part_no)
        registry = _extract_part_registry(module)

        for lang in langs:
            apply_book_style(lang=lang)
            out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
            out_dir.mkdir(parents=True, exist_ok=True)

            for filename, builder in registry:
                name = Path(filename).name
                if not _matches_filter(name, only_filters):
                    continue

                fig = _invoke_builder(builder, lang)
                if fig is None:
                    raise RuntimeError(
                        f"Part {part_no} builder for {name} (lang={lang}) returned None."
                    )

                _cap_figure_width(fig)
                _strip_all_figure_prefixes(fig)
                fig.patch.set_facecolor(PAPER_BG)

                # 1. Automated text collision & bounds check
                issues: list[dict[str, Any]] = []
                if check_collisions:
                    issues = check_figure_text_collisions(fig)
                    if issues:
                        collision_failures.append(
                            {
                                "file": f"{out_dir.name}/{name}",
                                "lang": lang,
                                "count": len(issues),
                                "issues": issues,
                            }
                        )

                # 2. English CJK / fullwidth purity check
                if lang == "en":
                    cjk_hits = check_english_text_purity(fig)
                    if cjk_hits:
                        cjk_failures.append(
                            {
                                "file": f"{out_dir.name}/{name}",
                                "offenders": cjk_hits,
                            }
                        )

                # 2b. Text markup hygiene check (bare sub/sup outside $...$ & zh ASCII '~')
                hygiene_hits = check_text_markup_hygiene(fig, lang)
                if hygiene_hits:
                    hygiene_failures.append(
                        {
                            "file": f"{out_dir.name}/{name}",
                            "offenders": hygiene_hits,
                        }
                    )

                # 3. Save PNG (256-color indexed by default) with provenance metadata
                meta = build_pedagogy_metadata(name, part_no, lang)
                dest = out_dir / name
                quantize_flag = _part_quantize_flag(module, name)
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=quantize_flag,
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=0.12,
                    facecolor=PAPER_BG,
                    close=True,
                )
                os.chmod(dest, 0o644)

                size_kib = dest.stat().st_size / 1024.0
                with Image.open(dest) as img:
                    mode = img.mode
                    px_w, px_h = img.size

                status_tags: list[str] = []
                if issues:
                    status_tags.append(f"COLLISIONS={len(issues)}")
                if lang == "en" and cjk_failures and cjk_failures[-1]["file"] == f"{out_dir.name}/{name}":
                    status_tags.append("CJK_LEAK")
                if hygiene_failures and hygiene_failures[-1]["file"] == f"{out_dir.name}/{name}":
                    status_tags.append(f"HYGIENE={len(hygiene_failures[-1]['offenders'])}")
                if size_kib > TARGET_WARN_KIB:
                    status_tags.append(f">{TARGET_WARN_KIB:.0f}KiB")
                tag_str = f"  [{', '.join(status_tags)}]" if status_tags else "  [OK]"

                rel_path = dest.relative_to(ROOT).as_posix()
                print(
                    f"{rel_path:54s} {size_kib:6.1f} KiB  {mode:3s}  {px_w}x{px_h}{tag_str}"
                )
                generated.append(
                    {
                        "path": rel_path,
                        "part": part_no,
                        "lang": lang,
                        "size_bytes": dest.stat().st_size,
                        "size_kib": round(size_kib, 2),
                        "mode": mode,
                        "width_px": px_w,
                        "height_px": px_h,
                        "collisions": len(issues),
                    }
                )

    summary = {
        "generated_count": len(generated),
        "generated": generated,
        "collision_failures": collision_failures,
        "cjk_failures": cjk_failures,
        "hygiene_failures": hygiene_failures,
    }

    if collision_failures:
        print("\n[COLLISION / BOUNDS FAILURES]")
        for entry in collision_failures:
            print(f"  - {entry['file']} ({entry['count']} issue(s)):")
            for item in entry["issues"]:
                print(f"      * {item['detail']}")

    if cjk_failures:
        print("\n[ENGLISH CJK PURITY FAILURES]")
        for entry in cjk_failures:
            print(f"  - {entry['file']}: {entry['offenders']}")

    if hygiene_failures:
        print("\n[TEXT MARKUP HYGIENE FAILURES]")
        for entry in hygiene_failures:
            print(f"  - {entry['file']}:")
            for off in entry["offenders"]:
                print(f"      * {off}")

    if strict and (collision_failures or cjk_failures or hygiene_failures):
        raise SystemExit(1)

    return summary


def verify_existing_figures(
    *,
    parts: tuple[int, ...],
    langs: tuple[str, ...],
    only_filters: list[str] | None = None,
) -> int:
    """Read-only verification of already-generated pedagogy PNG files."""
    expected_sha = _sha256_file(Path(__file__).resolve())
    checked = 0
    errors: list[str] = []
    total_bytes = 0

    for part_no in parts:
        module = _import_part(part_no)
        registry = _extract_part_registry(module)
        part_rel = f"scripts/{PART_MODULE_NAMES[part_no]}.py"
        part_sha = _sha256_file(ROOT / part_rel)

        for lang in langs:
            out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
            for filename, _ in registry:
                name = Path(filename).name
                if not _matches_filter(name, only_filters):
                    continue
                dest = out_dir / name
                rel = dest.relative_to(ROOT).as_posix()
                checked += 1

                if not dest.is_file():
                    errors.append(f"{rel}: missing file")
                    continue

                fsize = dest.stat().st_size
                total_bytes += fsize
                if fsize == 0:
                    errors.append(f"{rel}: empty file")
                    continue

                with Image.open(dest) as img:
                    mode = img.mode
                    px_w, px_h = img.size
                    info = dict(img.info)
                    dpi_val = info.get("dpi")

                expect_quantize = _part_quantize_flag(module, name)
                if expect_quantize and mode != "P":
                    errors.append(f"{rel}: expected mode 'P' (256-color), got {mode!r}")
                elif not expect_quantize and mode not in ("RGB", "RGBA", "P"):
                    errors.append(f"{rel}: unexpected image mode {mode!r}")

                if dpi_val:
                    dx = float(dpi_val[0])
                    if abs(dx - DPI) > 1.0:
                        errors.append(f"{rel}: expected DPI~{DPI}, got {dpi_val}")
                    width_in = px_w / dx
                    if width_in > MAX_FIGURE_WIDTH + 0.35:
                        errors.append(
                            f"{rel}: rendered width {width_in:.2f} in exceeds limit"
                        )

                if info.get("FigureFilename") != name:
                    errors.append(
                        f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})"
                    )
                if info.get("SourceScript") != "scripts/make_pedagogy_figures.py":
                    errors.append(
                        f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})"
                    )
                if info.get("SourceScriptDigest") != expected_sha:
                    errors.append(f"{rel}: SourceScriptDigest stale or missing")

                gen_inputs_raw = info.get("GeneratorInputs")
                if not gen_inputs_raw:
                    errors.append(f"{rel}: GeneratorInputs missing")
                else:
                    try:
                        gen_inputs = json.loads(gen_inputs_raw)
                        if gen_inputs.get(part_rel) != part_sha:
                            errors.append(f"{rel}: GeneratorInputs[{part_rel}] stale")
                    except json.JSONDecodeError:
                        errors.append(f"{rel}: GeneratorInputs invalid JSON")

    print(
        f"[check] Verified {checked} PNG(s), total {total_bytes / 1024.0:.1f} KiB, "
        f"errors={len(errors)}."
    )
    if errors:
        for err in errors:
            print(f"  FAIL: {err}")
        return 1
    return 0


def list_figures(parts: tuple[int, ...]) -> int:
    """List canonical filenames exposed by the selected part modules."""
    total = 0
    for part_no in parts:
        part_path = ROOT / "scripts" / f"{PART_MODULE_NAMES[part_no]}.py"
        if not part_path.is_file():
            print(f"[part {part_no}] (not present yet: {part_path.name})")
            continue
        module = _import_part(part_no)
        registry = _extract_part_registry(module)
        for filename, _ in registry:
            total += 1
            print(f"[part {part_no}]  {Path(filename).name}")
    print(f"[list] Total listed: {total}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate and verify Phase 3 native bilingual pedagogical figures."
    )
    parser.add_argument(
        "--part",
        nargs="+",
        default=None,
        help="Part number(s) to run, space- or comma-separated (e.g. --part 4 or --part 1,2,3,4).",
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language variant(s) to generate or check (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter by figure prefix or filename (e.g. --only fig169,fig170).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification of existing PNG mode, DPI, width, and metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all registered figures in the selected parts and exit.",
    )
    parser.add_argument(
        "--no-collision-check",
        action="store_true",
        help="Skip automated text collision & bounds checking during generation.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Do not exit non-zero when collision/CJK checks report issues.",
    )
    args = parser.parse_args(argv)

    parts = _parse_parts_arg(args.part)
    langs = _parse_langs_arg(args.lang)
    only_tokens = _normalize_only_filters(args.only)

    if args.list:
        return list_figures(parts)

    if args.check:
        return verify_existing_figures(
            parts=parts,
            langs=langs,
            only_filters=only_tokens,
        )

    summary = generate_figures(
        parts=parts,
        langs=langs,
        only_filters=only_tokens,
        check_collisions=not args.no_collision_check,
        strict=not args.no_strict,
    )
    total_kib = sum(item["size_bytes"] for item in summary["generated"]) / 1024.0
    total_collisions = sum(item["count"] for item in summary["collision_failures"])
    total_cjk = len(summary["cjk_failures"])
    total_hygiene = sum(len(item["offenders"]) for item in summary["hygiene_failures"])
    print(
        f"\n[make_pedagogy_figures] Generated {summary['generated_count']} PNG(s), "
        f"total {total_kib:.1f} KiB, collisions={total_collisions}, "
        f"cjk_leaks={total_cjk}, hygiene_issues={total_hygiene}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
